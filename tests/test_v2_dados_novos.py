"""Os dados novos (item 5 da decisão de Roberto de 25/12/2026): as regras de contagem, com dados sintéticos, e os
números publicados. Nenhum teste lê os arquivos por companhia."""

from __future__ import annotations

import ast
import copy
import json
import re
from datetime import date
from pathlib import Path
from typing import Any

import pandas as pd
import pytest

from chiocca.v2 import dados_novos as dn
from chiocca.v2 import dados_novos_notas as notas
from chiocca.v2 import dados_novos_textos as textos
from chiocca.v2 import republicacoes

# ----------------------------------------------------------------------------------------------------------------------
# O ITR: a reapresentação vista no comparativo do ano seguinte


def _doc(**k: object) -> dict[str, object]:
    base = {"cd_cvm": "1", "tipo": "con", "dt_refer": "2015-06-30", "receb": "2015-08-10", "ativo": 1e8,
            "pl": 4e7, "pl_dmpl": 4e7, "lucro": 3e6, "ini": "2015-01-01",
            "pl_ant": 3.8e7, "pl_ant_fim": "2014-06-30", "lucro_ant": 2e6, "ini_ant": "2014-01-01",
            "fim_ant": "2014-06-30"}  # fmt: skip
    return base | k


def _par(antes: dict[str, object], depois: dict[str, object]) -> dict[str, object]:
    r = dn.compara_trimestres(pd.DataFrame([antes]), pd.DataFrame([depois]))
    assert len(r) == 1
    return {str(k): v for k, v in r.iloc[0].to_dict().items()}


def _seguinte(**k: object) -> dict[str, object]:
    return _doc(dt_refer="2016-06-30", receb="2016-08-10", ini="2016-01-01", pl_ant=4e7, pl_ant_fim="2015-06-30",
                lucro_ant=3e6, ini_ant="2015-01-01", fim_ant="2015-06-30", **k) if not k else {
                **_seguinte(), **k}  # fmt: skip


def test_o_trimestre_igual_no_ano_seguinte_nao_e_reapresentacao() -> None:
    r = _par(_doc(), _seguinte())
    assert (r["situacao"], r["contas"], r["grupo"], r["acima_da_tolerancia"]) == ("comparado", "as_duas", None, False)


@pytest.mark.parametrize(
    ("muda", "grupo", "acima"),
    [
        ({"lucro_ant": 3e6 + 900}, None, False),  # até R$ 1.000: a tolerância da regra anual
        ({"lucro_ant": 2.5e6}, None, True),  # passa da tolerância, mas não de 1% do ativo
        ({"lucro_ant": 1.9e6}, "queda", True),  # 1,1% do ativo a menos
        ({"lucro_ant": 4.1e6}, "so_aumento", True),
        ({"pl_ant": 3.8e7}, "queda", True),
        ({"pl_ant": 4.2e7, "lucro_ant": 1.9e6}, "queda", True),  # uma sobe e a outra cai: queda
        ({"pl_ant": 4e10, "lucro_ant": 3e9}, "erro_de_escala", True),
        ({"pl_ant": 4e10, "lucro_ant": 3e6}, "so_aumento", True),  # só uma conta mudou mil vezes
    ],
)
def test_os_grupos_sao_os_da_regra_anual(muda: dict[str, object], grupo: str | None, acima: bool) -> None:
    r = _par(_doc(), _seguinte(**muda))
    assert (r["grupo"], r["acima_da_tolerancia"]) == (grupo, acima)


def test_o_que_nao_da_para_comparar_fica_fora() -> None:
    # a versão guardada do trimestre foi entregue depois do comparativo: já traz o número corrigido
    assert _par(_doc(receb="2016-09-01"), _seguinte())["situacao"] == "versao_posterior"
    # o lucro só entra com o mesmo período nos dois lados; o patrimônio, com a DMPL igual ao balanço nos dois
    so_pl = _par(_doc(), _seguinte(ini_ant="2015-04-01", lucro_ant=1e6))
    assert (so_pl["situacao"], so_pl["contas"], so_pl["grupo"]) == ("comparado", "patrimonio", None)
    so_lucro = _par(_doc(pl_dmpl=0.0), _seguinte(pl_ant=1e7))
    assert (so_lucro["situacao"], so_lucro["contas"], so_lucro["grupo"]) == ("comparado", "lucro", None)
    assert _par(_doc(pl_dmpl=0.0), _seguinte(pl_ant=1e7, lucro_ant=0.0))["situacao"] == "sem_conta_comparavel"
    assert _par(_doc(ativo=0.0), _seguinte())["situacao"] == "sem_conta_comparavel"
    # sem o trimestre do ano seguinte do mesmo tipo, não há par
    assert dn.compara_trimestres(pd.DataFrame([_doc()]), pd.DataFrame([_seguinte(tipo="ind")])).empty


def test_o_tipo_e_o_consolidado_quando_existe() -> None:
    a = pd.DataFrame([_doc(), _doc(tipo="ind", lucro=9e6)])
    b = pd.DataFrame([_seguinte(), _seguinte(tipo="ind")])
    r = dn.compara_trimestres(a, b)
    assert r.tipo.tolist() == ["con"] and r.grupo.tolist() == [None]


def test_a_empresa_ano_junta_os_tres_trimestres_do_exercicio() -> None:
    assert dn.trimestres("2015-12-31") == ["2015-03-31", "2015-06-30", "2015-09-30"]
    assert dn.trimestres("2016-03-31") == ["2015-06-30", "2015-09-30", "2015-12-31"]
    assert dn.trimestres("2016-02-29") == ["2015-05-31", "2015-08-31", "2015-11-30"]
    universo = pd.DataFrame({"cd_cvm": ["1", "2"], "exercicio": 2015, "dt_refer": "2015-12-31"})
    pares = pd.DataFrame(
        [
            ("1", "2015-03-31", "comparado", "so_aumento", True),
            ("1", "2015-06-30", "comparado", "queda", True),
            ("1", "2015-09-30", "versao_posterior", None, False),
        ],
        columns=["cd_cvm", "dt_refer", "situacao", "grupo", "acima_da_tolerancia"],
    )
    r = dn.por_empresa_ano(universo, pares).set_index("cd_cvm")
    assert r.loc["1", ["trimestres_comparados", "grupo"]].tolist() == [2, "queda"]
    assert r.loc["2", "trimestres_comparados"] == 0 and r.loc["2", "grupo"] is None


# ----------------------------------------------------------------------------------------------------------------------
# As entregas


@pytest.mark.parametrize(
    ("documento", "fim", "trimestre", "prazo"),
    [
        ("dfp", "2015-12-31", 0, date(2016, 3, 31)),
        ("dfp", "2015-11-30", 0, date(2016, 2, 29)),
        ("dfp", "2019-12-31", 0, date(2020, 5, 31)),  # Deliberações CVM 849 e 852: mais dois meses
        ("dfp", "2020-03-31", 0, date(2020, 8, 31)),
        ("dfp", "2020-06-30", 0, date(2020, 9, 30)),  # só para o exercício findo até 31/03/2020
        ("dfp", "2020-12-31", 0, date(2021, 3, 31)),
        ("itr", "2011-03-31", 1, date(2011, 5, 15)),  # 45 dias também em 2011 (art. 65 da Instrução CVM 480)
        ("itr", "2020-03-31", 1, date(2020, 6, 29)),  # Deliberações CVM 849 e 852: mais 45 dias no primeiro
        ("itr", "2020-03-31", 3, date(2020, 6, 29)),  # e no terceiro, de quem fecha o exercício em junho
        ("itr", "2020-03-31", 2, date(2020, 5, 15)),  # no segundo, de quem fecha em setembro, não
        ("itr", "2020-06-30", 2, date(2020, 8, 29)),  # Deliberação CVM 862: mais 15 dias no segundo
        ("itr", "2020-06-30", 1, date(2020, 9, 28)),  # o primeiro, de quem fecha em março: 45 dias
        ("itr", "2020-06-30", 3, date(2020, 8, 14)),
        ("itr", "2020-09-30", 3, date(2020, 11, 14)),
    ],
)
def test_o_prazo_de_entrega(documento: str, fim: str, trimestre: int, prazo: date) -> None:
    assert dn.prazo(documento, fim, trimestre) == prazo


def test_atraso_so_depois_da_folga_do_fim_de_semana() -> None:
    assert not dn.atrasou("itr", "2011-03-31", 1, "2011-05-16")  # o prazo caiu num domingo
    assert not dn.atrasou("dfp", "2015-12-31", 0, "2016-04-05")
    assert dn.atrasou("dfp", "2015-12-31", 0, "2016-04-06")


def _entregas(*linhas: tuple[str, int, str]) -> pd.DataFrame:
    return pd.DataFrame([("1", *x) for x in linhas], columns=["cd_cvm", "dt_refer", "versao", "receb"])


def _universo(*exercicios: int) -> pd.DataFrame:
    """A companhia 1, com o exercício em dezembro e o corte em 30 de abril."""
    return pd.DataFrame(
        [{"cd_cvm": "1", "exercicio": a, "dt_refer": f"{a}-12-31", "data_corte": f"{a + 1}-04-30"} for a in exercicios]
    )


def test_as_entregas_de_uma_empresa_ano_antes_e_depois_do_corte() -> None:
    universo = _universo(2015)
    dfp = _entregas(("2015-12-31", 1, "2016-03-30"), ("2015-12-31", 2, "2016-06-01"), ("2016-12-31", 1, "2017-04-20"))
    itr = _entregas(("2015-06-30", 1, "2015-09-30"), ("2015-06-30", 2, "2017-05-02"), ("2016-03-31", 1, "2016-05-10"))
    r = dn.entregas_por_empresa_ano(universo, dfp, itr, {"1": "2005-01-01"}).iloc[0]
    assert bool(r.dfp_reentregue_depois) and not bool(r.itr_reentregue_depois)  # o ITR voltou depois da janela
    assert bool(r.atraso_ate_o_corte)  # um ITR de 2015 atrasou
    assert bool(r.dfp_seguinte_atrasada) and bool(r.tem_dfp_seguinte)
    assert not bool(r.itr_seguinte_atrasado) and bool(r.tem_itr_seguinte)
    # quem abriu o capital depois do prazo entrega os trimestres que já passaram: não é atraso
    novata = dn.entregas_por_empresa_ano(universo, dfp, itr, {"1": "2015-09-15"}).iloc[0]
    assert not bool(novata.atraso_ate_o_corte) and bool(novata.dfp_seguinte_atrasada)
    sem = dn.entregas_por_empresa_ano(universo, dfp[dfp.dt_refer < "2016-12-31"], itr.head(0), {}).iloc[0]
    assert not bool(sem.tem_dfp_seguinte) and not bool(sem.tem_itr_seguinte)


# ----------------------------------------------------------------------------------------------------------------------
# O FCA e o IPE


def test_a_troca_de_firma_e_so_a_da_firma() -> None:
    f = pd.DataFrame(
        [
            (2012, "11111111", "KPMG AUDITORES", "2012-01-01", "2012-05-30"),
            (2013, "11111111", "KPMG AUDITORES", "2012-01-01", "2013-05-30"),
            (2014, "99999999", "KPMG ASSURANCE", "2014-05-02", "2014-05-30"),  # outro CNPJ da mesma firma
            (2015, "22222222", "OUTRA FIRMA", "2015-06-10", "2015-06-15"),
            (2015, "11111111", "KPMG AUDITORES", "2012-01-01", "2015-06-15"),  # a que saiu também está no FCA do ano
            (2021, "33333333", "TERCEIRA", "2021-02-01", "2021-11-20"),
        ],
        columns=["ano", "raiz", "nome", "inicio", "receb"],
    ).assign(cd_cvm="1")
    t = dn.trocas_de_firma(f)
    assert t.data.tolist() == ["2015-06-10", "2021-02-01"]
    assert t.antes_do_rodizio.tolist() == [True, False]  # três anos de casa; cinco anos e meio
    assert t.publica_em.tolist() == ["2015-06-15", "2021-11-20"]  # o dia da entrega do FCA que mostra a firma nova
    assert dn.anos_com_firma(f) == {("1", 2012), ("1", 2013), ("1", 2014), ("1", 2015), ("1", 2021)}


def test_ate_o_corte_so_conta_a_troca_que_ja_estava_num_fca_entregue() -> None:
    """A firma nova começou antes do corte, mas o FCA que a mostra foi entregue depois: ninguém podia saber no dia."""
    universo = pd.DataFrame([{"cd_cvm": c, "data_corte": "2016-04-30"} for c in ("1", "2", "3")])
    trocas = pd.DataFrame(
        [("1", "2016-02-01", "2016-04-30"), ("2", "2016-02-01", "2016-05-31"), ("3", "2016-06-01", "2016-12-31")],
        columns=["cd_cvm", "data", "publica_em"],
    )
    assert dn.na_janela(universo, trocas, depois=False).tolist() == [True, False, False]
    # depois do corte vale o dia em que a firma começou: é o que aconteceu, e não o que se sabia
    assert dn.na_janela(universo, trocas).tolist() == [False, False, True]
    # o aviso ao mercado é público no dia da entrega dele
    assert dn.na_janela(universo, trocas.drop(columns="publica_em"), depois=False).tolist() == [True, True, False]


@pytest.mark.parametrize(
    ("tipo", "assunto", "esperado"),
    [
        ("", "Reapresentação das Demonstrações Financeiras de 2014", {"refazimento"}),
        ("", "CVM: determinação do REFAZIMENTO das DFs de 2011 e dos ITRs", {"refazimento"}),
        ("", "Demonstrações Financeiras Reapresentadas", {"refazimento"}),
        ("", "Reapresentação do Calendário de Divulgação 1T23", set()),
        ("", "Retificação da Carta Financeira 1T12", set()),
        ("", "Reapresentação da Proposta da Administração", set()),
        ("", "Adiamento da divulgação das Demonstrações Financeiras", {"adiamento"}),
        ("", "Postergação da Divulgação dos Resultados do 2T15", {"adiamento"}),
        ("", "Atraso ITR 3TRI24", {"adiamento"}),
        ("", "Alteração da data de divulgação dos resultados do 1T17", {"mudanca_de_data"}),
        ("", "Prorrogação do prazo da oferta de debêntures", set()),
        ("", "Adiamento do pagamento de dividendos", set()),
        ("Mudança de Auditor (art. 28, Instr. CVM nº308/99)", "", {"troca_de_auditor"}),
        ("", "Substituição dos Auditores Independentes", {"troca_de_auditor"}),
        ("", "Contratação de nova auditoria independente", {"troca_de_auditor"}),
        ("", "Eleição do Comitê de Auditoria", set()),
        ("", "", set()),
    ],
)
def test_o_assunto_do_aviso(tipo: str, assunto: str, esperado: set[str]) -> None:
    assert dn.assuntos(tipo, assunto) == esperado


def test_o_aviso_conta_para_a_empresa_ano_em_que_saiu_nos_12_meses_depois_do_corte() -> None:
    universo = _universo(2014, 2015)
    eventos = pd.DataFrame({"cd_cvm": ["1", "1", "2"], "data": ["2016-04-30", "2015-04-30", "2015-06-01"]})
    assert dn.na_janela(universo, eventos).tolist() == [True, False]  # o dia do corte ainda é "até o corte"


# ----------------------------------------------------------------------------------------------------------------------
# O tamanho de efeito e a máscara


def test_a_menor_razao_que_um_teste_veria() -> None:
    """A conta exata bate com a simulação do mesmo teste, cai com mais eventos e não existe com quase nenhum."""
    import numpy as np

    r = dn.menor_razao(2455, 53)
    assert r is not None and 2.5 < r < 4.5
    assert dn.poder(2455, 53, r) >= 0.8 > dn.poder(2455, 53, round(r - 0.1, 1))
    rng = np.random.default_rng(1)
    n1, n0 = 246, 2209
    p0 = (53 / 2455) / (0.1002 * r + 0.8998)
    x1, x0 = rng.binomial(n1, r * p0, 40000) / n1, rng.binomial(n0, p0, 40000) / n0
    erro = np.sqrt(x1 * (1 - x1) / n1 + x0 * (1 - x0) / n0)
    assert dn.poder(2455, 53, r) == pytest.approx(float(np.mean(x1 - x0 >= 1.645 * erro)), abs=0.01)
    muitos = dn.menor_razao(2455, 400)
    assert muitos is not None and muitos < r
    assert dn.menor_razao(2455, 0) is None and dn.menor_razao(100, 1) is None


def test_a_mascara_nao_deixa_deduzir_o_que_esconde() -> None:
    assert dn.mascara_da_serie({"2011": 7, "2012": 0, "2013": 9}) == {"2011": 7, "2012": 0, "2013": 9}
    # um só escondido sai pela diferença do total: o menor dos outros também é escondido
    assert dn.mascara_da_serie({"2011": 7, "2012": 3, "2013": 9}) == {
        "2011": "oculto",
        "2012": "menos de 5",
        "2013": 9,
    }
    dois = dn.mascara_da_serie({"2011": 1, "2012": 3, "2013": 9})
    assert dois == {"2011": "menos de 5", "2012": "menos de 5", "2013": 9}
    # dois escondidos que só podem ser 4 e 4
    assert dn.mascara_da_serie({"2011": 4, "2012": 4, "2013": 9, "2014": 12})["2013"] == "oculto"


def test_as_janelas_tambem_nao_deixam_deduzir() -> None:
    """O total de cada janela é publicado: um ano escondido sozinho numa janela sairia pela diferença. E, se 2017 (fora
    das duas janelas) for pequeno, o total de todos os exercícios é que fica escondido."""
    anos = list(dn.EXERCICIOS)
    eventos = {a: 6 for a in anos}

    def resume(e: dict[int, int]) -> dict[str, Any]:
        u = pd.DataFrame([{"cd_cvm": str(i), "exercicio": a} for a in anos for i in range(20)])
        ordem = u.groupby("exercicio").cumcount()
        return dn.resume(u, pd.Series(True, index=u.index), ordem < u.exercicio.map(e))

    r = resume(eventos | {2012: 3})
    assert r["acontecimentos_por_exercicio"]["2012"] == "menos de 5"
    assert list(r["acontecimentos_por_exercicio"].values()).count("oculto") == 1
    assert r["janelas"]["2010-2016"]["acontecimentos"] == 39 and r["janelas"]["todos"]["acontecimentos"] == 75
    r = resume(eventos | {2017: 2})
    assert r["acontecimentos_por_exercicio"]["2017"] == "menos de 5"
    assert r["janelas"]["todos"] | {"empresa_anos": 0, "companhias": 0} == {
        "empresa_anos": 0,
        "companhias": 0,
        "acontecimentos": "oculto",
        "taxa": None,
        "menor_razao_que_o_teste_veria": None,
    }


# ----------------------------------------------------------------------------------------------------------------------
# O que o módulo não faz


def test_nenhum_alerta_sinal_ou_candidata_e_cruzado() -> None:
    """A ordem é só contar. O módulo não importa motor, sinal nem laboratório, e do estudo 1 lê só quais empresa-anos
    foram avaliadas. O único cruzamento é o pedido no item 5e: a reapresentação do ITR com a republicação anual."""
    fonte = Path(dn.__file__).read_text(encoding="utf-8")
    importados = set()
    for no in ast.walk(ast.parse(fonte)):
        if isinstance(no, ast.ImportFrom):
            importados |= {f"{no.module}.{a.name}" for a in no.names}
        elif isinstance(no, ast.Import):
            importados |= {a.name for a in no.names}
    do_projeto = {x for x in importados if x.startswith("chiocca")}
    assert do_projeto <= {"chiocca.base", "chiocca.v2.comparativo", "chiocca.v2.ipe", "chiocca.v2.lacre",
                          "chiocca.v2.republicacoes", "chiocca.v2.tabelas_cvm"}  # fmt: skip
    assert not re.search(r"alerta_regra|em_alerta|mscore|fscore|laboratorio|motor_v2|sinais_brutos", fonte)


def test_duas_demonstracoes_no_mesmo_exercicio_nao_contam_em_dobro() -> None:
    # a companhia que muda a data do balanço tem duas empresa-anos no mesmo exercício
    chaves = {"cd_cvm": ["1", "1"], "exercicio": [2015, 2015], "dt_refer": ["2015-06-30", "2015-12-31"]}
    itr = pd.DataFrame({**chaves, "trimestres_comparados": [2, 3], "grupo": ["queda", None]})
    anual = pd.DataFrame({**chaves, "situacao": "ok", "grupo": [None, "queda"]})
    c = dn.cruza_com_o_ano(itr, anual, True)
    assert (c["empresa_anos"], c["reapresentou_o_itr"], c["republicou_o_ano"]) == (2, 1, 1)
    assert c["tambem_republicou_o_ano"] == 0


def test_o_problema_no_documento_e_qualquer_uma_das_partes() -> None:
    nada = pd.DataFrame({"dfp_reentregue_depois": [False] * 6, "dfp_seguinte_atrasada": False,
                         "itr_seguinte_atrasado": False, "itr_reentregue_depois": False})  # fmt: skip
    e = nada.copy()
    e.loc[0, "dfp_reentregue_depois"] = e.loc[1, "dfp_seguinte_atrasada"] = e.loc[2, "itr_seguinte_atrasado"] = True
    e.loc[5, "itr_reentregue_depois"] = True  # a versão nova do ITR não entra: o zip só guarda a última
    refazimento, adiamento = pd.Series([i == 3 for i in range(6)]), pd.Series([i == 4 for i in range(6)])
    partes = dn.partes_do_problema(e, refazimento, adiamento)
    assert list(partes) == list(dn.PARTES_DO_PROBLEMA)
    assert dn.problema_no_documento(partes).tolist() == [True] * 5 + [False]


def test_quem_republicou_o_ano_sai_dos_dois_lados_dos_desfechos_novos() -> None:
    # a republicação anual está gasta (decisão de Roberto de 25/12/2026, item 4d)
    ano = pd.DataFrame({"situacao": ["ok", "ok", "ok", "ok", "sem_dfp_seguinte"],
                        "grupo": [None, "queda", "so_aumento", "erro_de_escala", None]})  # fmt: skip
    assert dn.sem_a_anual(ano).tolist() == [True, False, False, False, False]


def test_a_regra_de_quase_as_mesmas_foi_escrita_antes() -> None:
    assert dn.QUASE_AS_MESMAS == 0.80
    assert dn.repetem({"reapresentou_o_itr": 100, "tambem_republicou_o_ano": 79}) is False
    assert dn.repetem({"reapresentou_o_itr": 100, "tambem_republicou_o_ano": 80}) is True


# ----------------------------------------------------------------------------------------------------------------------
# A contagem publicada

J = json.loads(dn.DESTINO.read_text(encoding="utf-8"))
NOTAS = json.loads(notas.DESTINO.read_text(encoding="utf-8"))
SERIES = [(b, k, r) for b in ("depois_do_corte", "para_comparar", "ate_o_corte") for k, r in J[b].items()]


def test_a_contagem_publicada_e_a_do_estudo_1_e_a_das_republicacoes() -> None:
    """As empresa-anos são as avaliadas pelo v1, e a republicação anual ao lado é a que já estava contada."""
    r = json.loads(republicacoes.DESTINO.read_text(encoding="utf-8"))["contagem"]
    assert J["universo"]["empresa_anos"] == r["avaliadas_pelo_v1"] == sum(J["universo"]["por_exercicio"].values())
    anual = J["para_comparar"]["republicacao_anual_para_menos"]
    assert anual["janelas"]["todos"]["acontecimentos"] == r["de_2010_a_2022"]["grupos"]["queda"]
    assert anual["cobertura_por_exercicio"] == {a: x["comparadas"] for a, x in r["por_exercicio"].items()}
    tr = J["itr"]["trimestres"]
    assert tr["pares"] == sum(tr[s] for s in dn.SITUACOES) and tr[dn.COMPARADO] == sum(tr["contas"].values())
    assert list(J["itr"]["arquivos"]) == [f"itr_cia_aberta_{a}.zip" for a in range(2011, 2024)]  # nada de 2024


@pytest.mark.parametrize(("bloco", "nome", "r"), SERIES)
def test_a_cobertura_os_acontecimentos_e_a_mascara(bloco: str, nome: str, r: dict[str, Any]) -> None:
    for janela, anos in {"todos": dn.EXERCICIOS, **dn.JANELAS}.items():
        j = r["janelas"][janela]
        cobertas = [r["cobertura_por_exercicio"][str(a)] for a in anos]
        assert j["empresa_anos"] == sum(cobertas)
        por_ano = [r["acontecimentos_por_exercicio"][str(a)] for a in anos]
        assert all(isinstance(v, str) or v == 0 or v >= 5 for v in [*por_ano, j["acontecimentos"]])
        escondidos = [v for v in por_ano if isinstance(v, str)]
        if isinstance(j["acontecimentos"], int):
            falta = j["acontecimentos"] - sum(v for v in por_ano if isinstance(v, int))
            assert falta == 0 if not escondidos else len(escondidos) > 1 and falta >= len(escondidos)
            visto = j["acontecimentos"] / j["empresa_anos"]
            assert j["taxa"] == round(visto, 4)
            assert j["menor_razao_que_o_teste_veria"] == dn.menor_razao(j["empresa_anos"], j["acontecimentos"])


def test_os_documentos_sao_os_gerados_do_json() -> None:
    for caminho, texto in textos.documentos().items():
        assert caminho.read_text(encoding="utf-8") == texto, caminho


def test_o_texto_fixo_so_sai_se_valer_nos_numeros() -> None:
    textos.confere(J, NOTAS)
    outro = copy.deepcopy(J)
    outro["itr"]["com_a_republicacao_anual"]["todas"]["quase_as_mesmas"] = True
    outro["depois_do_corte"]["dfp_reentregue"]["acontecimentos_por_exercicio"]["2010"] = 99
    with pytest.raises(ValueError, match="quase as mesmas.*2022 é a mais reentregue"):
        textos.documento(outro, NOTAS, "pt")
    outras = copy.deepcopy(NOTAS)
    outras["contagem"]["lidas_com_o_texto_ilegivel"] = 0
    with pytest.raises(ValueError, match="ilegíveis"):
        textos.documento(J, outras, "en")


def test_a_pagina_traz_a_amostra_das_notas() -> None:
    """Quanto se baixou, leu e achou, com o intervalo de 95%; o que fica por explicar; e o que sobra para um teste."""
    c = NOTAS["contagem"]
    assert (NOTAS["semente"], c["documentos"], NOTAS["populacao"]) == (20261225, 100, J["universo"]["empresa_anos"])
    pt, en = (p.read_text(encoding="utf-8") for p in textos.DESTINOS.values())
    parte_pt = pt[pt.index("## 6. As notas") : pt.index("## 7. Cuidados")]
    parte_en = en[en.index("## 6. The notes") : en.index("## 7. Cautions")]
    for chave in ("lidas", "com_a_nota_de_partes_relacionadas"):
        rotulo_pt, rotulo_en = textos.LEITURA[chave]
        n, (baixo, alto) = c[chave]["n"], c[chave]["intervalo_95"]
        assert f"| {rotulo_pt} | {n} | {n}% | {baixo:.0%} e {alto:.0%} |" in parte_pt
        assert f"| {rotulo_en} | {n} | {n}% | {baixo:.0%} and {alto:.0%} |" in parte_en
    risco = c["risco_sacado"]["com_mencao"]
    assert f"| Com menção a risco sacado | {risco} |" in parte_pt
    lidas, com = c["lidas"]["n"], c["com_a_nota_de_partes_relacionadas"]["n"]
    assert f"Das {lidas} lidas, {lidas - com} ficaram sem a nota" in parte_pt
    t = J["desfechos_novos"]["trimestre_para_menos"]["janelas"]["2018-2022"]
    n, k = round(t["empresa_anos"] * lidas / 100), round(t["acontecimentos"] * lidas / 100)
    veria = str(dn.menor_razao(n, k))
    assert f"about {k} events would be left, and a test would see a difference of {veria} times" in parte_en
    assert "num_doc" not in pt and not any(f" {x['num_doc']} " in parte_pt for x in NOTAS["amostra"])


def test_a_amostra_das_notas_e_a_sorteada_e_esta_guardada() -> None:
    """A lista está na ordem do SHA-256 da semente com o documento, e cada PDF tem a sua linha no manifesto do ENET."""
    numeros = [x["num_doc"] for x in NOTAS["amostra"]]
    assert numeros == sorted(numeros, key=notas.chave) and len(set(numeros)) == 100
    assert {x["situacao"] for x in NOTAS["amostra"]} == {"guardada"} and NOTAS["ja_guardadas_antes"] == 0
    assert all(2010 <= x["exercicio"] <= 2022 for x in NOTAS["amostra"])
    manifesto = pd.read_csv(dn.RAIZ / "data" / "enet_manifesto.csv", dtype=str)
    guardadas = manifesto[(manifesto.conteudo == "notas") & manifesto.baixado_em_utc.str.startswith("2026-12-25")]
    assert set(guardadas.num_doc) == set(numeros) and set(guardadas.onde) == {"chiocca-dados-privados"}
