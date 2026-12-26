"""Os acontecimentos por empresa-ano antes e depois da regra dos motivos (decisões de Roberto de 25/12/2026), o que se
sabia até o corte e as contagens públicas. Só dados inventados; nenhum teste lê os arquivos por companhia."""

from __future__ import annotations

import ast
import re
from collections.abc import Sequence
from pathlib import Path

import pandas as pd
import pytest

from chiocca.v2 import acontecimentos as x
from chiocca.v2 import dados_novos as dn
from chiocca.v2 import motivos as m

PARTES = list(dn.PARTES_DO_PROBLEMA)


def _t(linhas: list[dict[str, object]]) -> pd.DataFrame:
    """A tabela de antes, com o que não for dito em falso."""
    base = {"sem_anual": True, "com_o_trimestre": True, "trimestre_para_menos": False, "anual_comparavel": True,
            "queda_anual": False, **dict.fromkeys(PARTES, False)}  # fmt: skip
    t = pd.DataFrame([{**base, **i} for i in linhas])
    t["dt_refer"] = [f"{a}-12-31" for a in t.exercicio]
    t["data_corte"] = [f"{a + 1}-04-30" for a in t.exercicio]
    return t


def _dfp(linhas: Sequence[tuple[str, int, str, str | None]]) -> pd.DataFrame:
    return pd.DataFrame([(m.DFP, cd, a, n, c, "", "", None) for cd, a, n, c in linhas], columns=m.COLUNAS_DAS_LEITURAS)


def _correcoes(linhas: Sequence[tuple[str, str, int, str | None]]) -> pd.DataFrame:
    return pd.DataFrame(
        [(conj, cd, a, str(i), c, "", "", None) for i, (conj, cd, a, c) in enumerate(linhas)],
        columns=m.COLUNAS_DAS_LEITURAS,
    )


# ---- a regra aplicada ----


def test_so_a_classe_so_forma_sai_do_problema_e_as_outras_partes_ficam() -> None:
    t = _t([
        {"cd_cvm": "1", "exercicio": 2012, "dfp_reentregue": True},  # só forma: deixa de contar
        {"cd_cvm": "2", "exercicio": 2012, "dfp_reentregue": True, "itr_seguinte_atrasado": True},  # só forma, e atraso
        {"cd_cvm": "3", "exercicio": 2022, "dfp_reentregue": True},  # muda número
        {"cd_cvm": "4", "exercicio": 2022, "dfp_reentregue": True},  # motivo não declarado
        {"cd_cvm": "5", "exercicio": 2010, "dfp_reentregue": True},  # antes de 2012: o motivo não é lido
        {"cd_cvm": "6", "exercicio": 2015},
    ])  # fmt: skip
    lidas = _dfp([("1", 2012, "a", m.SO_FORMA), ("2", 2012, "b", m.SO_FORMA), ("2", 2012, "c", m.SO_FORMA),
                  ("3", 2022, "d", m.MUDA), ("4", 2022, "e", m.NAO_DECLARADO)])  # fmt: skip
    r, serve = x.com_os_motivos(t, lidas, None)
    assert serve == {"dfp": True}
    assert r.dfp_reentregue.tolist() == [False, False, True, True, True, False]
    assert r[x.PROBLEMA].tolist() == [False, True, True, True, True, False]
    assert r[x.PROBLEMA + x.ANTES].tolist() == [True, True, True, True, True, False]
    # sem a leitura das correções, a coluna de depois nem existe: ninguém a usa por engano
    assert x.TRIMESTRE + x.ANTES in r and x.TRIMESTRE not in r and x.ANUAL not in r


def test_abaixo_dos_oitenta_por_cento_a_dfp_reentregue_sai_inteira() -> None:
    t = _t([{"cd_cvm": str(i), "exercicio": 2012, "dfp_reentregue": True} for i in range(4)]
           + [{"cd_cvm": "9", "exercicio": 2010, "dfp_reentregue": True, "aviso_de_adiamento": True}])  # fmt: skip
    r, serve = x.com_os_motivos(
        t, _dfp([(str(i), 2012, str(i), m.MUDA if i else None) for i in range(4)]), None
    )  # 75% lidos
    assert serve == {"dfp": False} and not r.dfp_reentregue.any()
    assert r[x.PROBLEMA].tolist() == [False] * 4 + [True]  # o aviso continua contando


def test_a_leitura_tem_de_ser_a_dos_casos_da_tabela() -> None:
    t = _t([{"cd_cvm": "1", "exercicio": 2012, "dfp_reentregue": True}, {"cd_cvm": "2", "exercicio": 2013}])
    for lidas in (_dfp([]), _dfp([("1", 2012, "a", m.MUDA), ("2", 2013, "b", m.MUDA)])):
        with pytest.raises(ValueError, match="casos"):
            x.com_os_motivos(t, lidas, None)


def test_so_a_norma_nova_deixa_de_contar_nos_tres_conjuntos() -> None:
    t = _t([
        {"cd_cvm": "1", "exercicio": 2012, "trimestre_para_menos": True, "queda_anual": True, "sem_anual": False},
        {"cd_cvm": "2", "exercicio": 2012, "queda_anual": True, "sem_anual": False},
        {"cd_cvm": "3", "exercicio": 2020, "trimestre_para_menos": True},
        {"cd_cvm": "4", "exercicio": 2021, "trimestre_para_menos": True},
        {"cd_cvm": "5", "exercicio": 2017, "trimestre_para_menos": True},  # 2017 não é de nenhum conjunto
    ])  # fmt: skip
    lidas = _correcoes([(m.TRIMESTRE_ANTES, "1", 2012, m.NORMA), (m.ANUAL, "1", 2012, m.ERRO),
                        (m.ANUAL, "2", 2012, m.NORMA), (m.TRIMESTRE_DEPOIS, "3", 2020, m.NORMA),
                        (m.TRIMESTRE_DEPOIS, "4", 2021, m.NAO_DECLARADO)])  # fmt: skip
    r, serve = x.com_os_motivos(t, None, lidas)
    assert serve == {"correcoes": True}
    assert r[x.TRIMESTRE].tolist() == [False, False, False, True, True]
    assert r[x.ANUAL].tolist() == [True, False, False, False, False]
    assert x.PROBLEMA not in r
    # um conjunto abaixo dos 80%: a classificação não é usada em nenhum dos três
    lidas.loc[lidas.cd_cvm.eq("4"), "classe"] = None
    r, serve = x.com_os_motivos(t, None, lidas)
    assert serve == {"correcoes": False}
    assert r[x.TRIMESTRE].equals(r[x.TRIMESTRE + x.ANTES]) and r[x.ANUAL].equals(r[x.ANUAL + x.ANTES])


# ---- o aprendizado do BR-EXP-008: um dos dois, de 2010 a 2016 ----


def test_o_aprendizado_conta_quem_teve_um_dos_dois() -> None:
    """A empresa-ano com os dois só deixa de contar se os dois forem por norma nova; quem republicou o ano entra."""
    t = _t([
        {"cd_cvm": "1", "exercicio": 2012, "trimestre_para_menos": True, "queda_anual": True, "sem_anual": False},
        {"cd_cvm": "2", "exercicio": 2012, "trimestre_para_menos": True, "queda_anual": True, "sem_anual": False},
        {"cd_cvm": "3", "exercicio": 2010, "queda_anual": True, "sem_anual": False, "com_o_trimestre": False},
        {"cd_cvm": "4", "exercicio": 2014, "trimestre_para_menos": True, "anual_comparavel": False},
        {"cd_cvm": "5", "exercicio": 2014, "anual_comparavel": False, "com_o_trimestre": False},
        {"cd_cvm": "6", "exercicio": 2015},
        {"cd_cvm": "7", "exercicio": 2018, "trimestre_para_menos": True},  # depois do aprendizado
    ])  # fmt: skip
    lidas = _correcoes([(m.TRIMESTRE_ANTES, "1", 2012, m.NORMA), (m.ANUAL, "1", 2012, m.NORMA),
                        (m.TRIMESTRE_ANTES, "2", 2012, m.NORMA), (m.ANUAL, "2", 2012, m.OUTRO),
                        (m.ANUAL, "3", 2010, m.ERRO), (m.TRIMESTRE_ANTES, "4", 2014, m.NAO_DECLARADO),
                        (m.TRIMESTRE_DEPOIS, "7", 2018, m.ERRO)])  # fmt: skip
    r, serve = x.com_os_motivos(t, None, lidas)
    assert serve == {"correcoes": True}
    assert r[x.APRENDIZADO + x.ANTES].tolist() == [True, True, True, True, False, False, False]
    assert r[x.APRENDIZADO].tolist() == [False, True, True, True, False, False, False]
    assert r[x.COM_UM_DOS_DOIS].tolist() == [True, True, True, True, False, True, False]
    # abaixo dos 80% em algum conjunto: 2012 sai inteiro do aprendizado
    lidas.loc[lidas.cd_cvm.isin(["1", "2"]), "classe"] = None
    r, serve = x.com_os_motivos(t, None, lidas)
    assert serve == {"correcoes": False}
    assert r[x.COM_UM_DOS_DOIS].tolist() == [False, False, True, True, False, True, False]
    assert r[x.APRENDIZADO].tolist() == [False, False, True, True, False, False, False]
    so_a_dfp = _t([{"cd_cvm": "1", "exercicio": 2012, "dfp_reentregue": True}])
    assert x.APRENDIZADO not in x.com_os_motivos(so_a_dfp, _dfp([("1", 2012, "a", m.MUDA)]), None)[0]


def test_o_total_do_aprendizado_nao_deixa_deduzir_uma_contagem_pequena() -> None:
    """As quedas do ano e os trimestres de quem não republicou o ano já saem em separado: a diferença não pode mostrar
    de 1 a 4 empresa-anos."""

    def total(os_dois: int, republicou: int) -> object:
        do_ano: list[dict[str, object]] = [
            {"queda_anual": True, "sem_anual": False, "trimestre_para_menos": i < os_dois} for i in range(20)
        ]
        do_trimestre: list[dict[str, object]] = [
            {"trimestre_para_menos": True, "sem_anual": i >= republicou} for i in range(30)
        ]
        sem: list[dict[str, object]] = [{} for _ in range(50)]
        linhas = [*do_ano, *do_trimestre, *sem]
        t = _t([{"cd_cvm": str(i), "exercicio": 2012, **c} for i, c in enumerate(linhas)])
        casos = [(conj, str(c.cd_cvm), 2012, m.ERRO) for conj, evento in ((m.ANUAL, "queda_anual"),
                 (m.TRIMESTRE_ANTES, "trimestre_para_menos")) for c in t[t[evento]].itertuples()]  # fmt: skip
        lidas = _correcoes([*casos, (m.TRIMESTRE_DEPOIS, "x", 2018, m.ERRO)])
        t = pd.concat([t, _t([{"cd_cvm": "x", "exercicio": 2018, "trimestre_para_menos": True}])], ignore_index=True)
        c = x.conta_o_desfecho(x.com_os_motivos(t, None, lidas)[0], x.APRENDIZADO)
        assert c["empresa_anos_por_exercicio"]["2012"] == 100 and "acontecimentos_por_exercicio" not in c
        return c["periodos"]["2010-2016"]["acontecimentos"]

    assert total(0, 0) == total(5, 0) == total(8, 9) == 50
    assert total(3, 0) == total(0, 2) == total(8, 4) == x.OCULTO


def test_a_leitura_do_aprendizado_para_em_2016(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Nada de 2017 em diante é lido com o acontecimento: nem as DFPs, nem os trimestres, nem os casos lidos."""
    anos_do_itr: list[int] = []
    pedidos: list[object] = []
    avaliadas = pd.DataFrame({"exercicio": [2010, 2016, 2017, 2022], "cd_cvm": "1",
                              "dt_refer": [f"{a}-12-31" for a in (2010, 2016, 2017, 2022)]})  # fmt: skip
    tabela = avaliadas.assign(data_corte=[f"{a + 1}-04-30" for a in avaliadas.exercicio], ativo_total=1.0,
                              tipo="con", status="ok")  # fmt: skip

    def le_itr(ano: int, pasta: Path) -> pd.DataFrame:
        anos_do_itr.append(ano)
        return pd.DataFrame({"cd_cvm": ["1"], "ano": [ano]})

    def compara(t: pd.DataFrame, seguinte: pd.DataFrame) -> pd.DataFrame:
        a = int(t.ano.iloc[0])
        assert int(seguinte.ano.iloc[0]) == a + 1
        linha = ("1", f"{a}-03-31", dn.COMPARADO, dn.QUEDA if a == 2016 else None, False)
        return pd.DataFrame([linha], columns=["cd_cvm", "dt_refer", "situacao", "grupo", "acima_da_tolerancia"])

    def anuais(a: pd.DataFrame, t: pd.DataFrame, exercicios: range) -> pd.DataFrame:
        pedidos.append((sorted(a.exercicio), exercicios))
        return a.assign(situacao="ok", grupo=["queda", None])

    monkeypatch.setattr(x.republicacoes, "confere_entradas", lambda _: None)
    monkeypatch.setattr(x.republicacoes, "entradas_guardadas", dict)
    monkeypatch.setattr(x.republicacoes, "le_avaliadas", lambda: avaliadas)
    monkeypatch.setattr(x.republicacoes, "le_empresa_ano", lambda: tabela)
    monkeypatch.setattr(x.republicacoes, "empresa_anos", anuais)
    monkeypatch.setattr(dn, "le_itr", le_itr)
    monkeypatch.setattr(dn, "_todos", lambda f, anos, pasta: [f(a, pasta) for a in anos])
    monkeypatch.setattr(dn, "compara_trimestres", compara)
    monkeypatch.setattr(dn, "UNIVERSO", ["exercicio", "cd_cvm", "dt_refer", "data_corte"])
    caminho = tmp_path / "correcoes.csv"
    _correcoes([(m.ANUAL, "1", 2010, m.NORMA), (m.TRIMESTRE_ANTES, "1", 2016, m.ERRO),
                (m.TRIMESTRE_DEPOIS, "1", 2022, m.ERRO)]).to_csv(caminho, index=False)  # fmt: skip
    t = x.monta_o_aprendizado(tmp_path, caminho, serve=True)
    assert t.exercicio.tolist() == [2010, 2016] and t[x.APRENDIZADO].tolist() == [False, True]
    assert t[x.APRENDIZADO + x.ANTES].tolist() == [True, True] and t[x.COM_UM_DOS_DOIS].all()
    assert anos_do_itr == list(range(2011, 2018)) and pedidos == [([2010, 2016], range(2010, 2017))]
    sem = x.monta_o_aprendizado(tmp_path, caminho, serve=False)  # a leitura não serve: tudo conta, e 2012 sai
    assert sem[x.APRENDIZADO].tolist() == [True, True]


# ---- o que se sabia até o corte ----


def _universo() -> pd.DataFrame:
    return pd.DataFrame(
        [("1", 2012, "2012-12-31", "2013-04-30"), ("1", 2013, "2013-12-31", "2014-04-30"),
         ("2", 2013, "2013-12-31", "2014-04-30")],
        columns=["cd_cvm", "exercicio", "dt_refer", "data_corte"],
    )  # fmt: skip


def test_a_demora_e_as_versoes_novas_ate_o_corte() -> None:
    dfp = pd.DataFrame(
        [("1", "2012-12-31", 1, "2013-03-28"), ("1", "2012-12-31", 2, "2013-04-30"),
         ("1", "2012-12-31", 3, "2013-05-02"),  # depois do corte: não se sabia
         ("1", "2013-12-31", 1, "2014-04-20"), ("2", "2013-12-31", 1, "2014-02-01")],
        columns=["cd_cvm", "dt_refer", "versao", "receb"],
    )  # fmt: skip
    itr = pd.DataFrame(
        [("1", "2012-03-31", 1, "2012-05-10"), ("1", "2012-03-31", 2, "2012-07-01"),
         ("1", "2012-03-31", 3, "2012-08-01"),
         ("1", "2013-03-31", 1, "2013-05-10"), ("2", "2013-09-30", 1, "2013-11-10")],
        columns=["cd_cvm", "dt_refer", "versao", "receb"],
    )  # fmt: skip
    r = x.demora_e_reentregas(_universo(), dfp, itr)
    assert r.demora.tolist() == [87, 110, 32]
    assert r.reentregas.tolist() == [3, 0, 0]


def test_as_marcas_somam_de_zero_a_quatro() -> None:
    s = pd.Series
    r = x.marcas(atraso=s([True, False]), reentregas=s([2, 0]), troca=s([True, False]), adiamento=s([True, False]))
    assert r.tolist() == [4, 0]


def test_o_historico_do_corte_so_ve_o_que_ja_era_publico() -> None:
    """Os trimestres de t−1 aparecem no ITR de t, que só vale se foi entregue até o corte de t; o exercício t−1, na DFP
    de t."""
    u = pd.DataFrame(
        [(c, a, f"{a}-12-31", f"{a + 1}-04-30") for c in "123" for a in (2012, 2013, 2014)],
        columns=["cd_cvm", "exercicio", "dt_refer", "data_corte"],
    )
    republicou = pd.Series([False, False, False, True, False, False, False, False, False])  # a 2, em 2012
    vistos = pd.DataFrame(
        [("1", "2012-06-30", "2013-08-10"),  # visto no ITR de 2013, antes do corte de 2013
         ("3", "2013-03-31", "2015-06-30")],  # o ITR guardado de 2014 só foi entregue depois do corte de 2014
        columns=["cd_cvm", "dt_refer", "visto_em"],
    )  # fmt: skip
    r = x.ja_tinha_republicado(u, republicou, vistos)
    assert r.tolist() == [False, True, True, False, True, True, False, False, False]
    # o trimestre do próprio exercício nunca conta, nem se o ITR seguinte sair antes do corte
    proprio = pd.DataFrame([("1", "2014-03-31", "2015-04-20")], columns=["cd_cvm", "dt_refer", "visto_em"])
    nada = pd.Series([False] * 9)
    assert not x.ja_tinha_republicado(u, nada, proprio).any()


def test_quando_cada_trimestre_reapresentado_ficou_visivel() -> None:
    pares = pd.DataFrame(
        [("1", "2012-06-30", "queda"), ("1", "2012-09-30", None), ("2", "2012-03-31", "so_aumento")],
        columns=["cd_cvm", "dt_refer", "grupo"],
    )
    seguinte = pd.DataFrame(
        [("1", "2013-06-30", "2013-08-10"), ("1", "2013-06-30", "2013-08-10"), ("2", "2013-03-31", "2013-05-12")],
        columns=["cd_cvm", "dt_refer", "receb"],
    )  # o ITR do ano seguinte tem uma linha por tipo
    r = x.quando_ficou_visivel(pares, seguinte)
    assert r.values.tolist() == [["1", "2012-06-30", "2013-08-10"], ["2", "2012-03-31", "2013-05-12"]]


def test_da_republicacao_anual_gasta_so_sai_quem_republicou() -> None:
    """A de 2018 a 2022 está gasta (Roberto, 25/12/2026): quem republicou o ano fica fora da conta e entra no histórico,
    mas se o número caiu ou subiu só sai de 2010 a 2016."""
    anual = pd.DataFrame(
        [("1", a, f"{a}-12-31", "ok", "queda") for a in (2010, 2016, 2017, 2018, 2022)]
        + [("2", 2016, "2016-12-31", "ok", "so_aumento"), ("2", 2018, "2018-12-31", "ok", None),
           ("3", 2016, "2016-12-31", "sem_documento", None)],
        columns=["cd_cvm", "exercicio", "dt_refer", "situacao", "grupo"],
    )  # fmt: skip
    universo = anual[["cd_cvm", "exercicio", "dt_refer"]]
    r = x.do_ano(universo, anual.sample(frac=1, random_state=1))
    assert r.queda_anual.tolist() == [True, True, False, False, False, False, False, False]
    assert r.anual_comparavel.tolist() == [True, True, False, False, False, True, False, False]
    assert r.republicou.tolist() == [True] * 6 + [False, False]
    assert r.sem_anual.tolist() == [False] * 6 + [True, False]
    assert set(r.columns) == {"sem_anual", "anual_comparavel", "queda_anual", "republicou"}


# ---- as contagens públicas ----


def test_a_contagem_de_depois_nao_deixa_deduzir_quantos_sairam() -> None:
    """Os números de antes já são públicos: a diferença entre os dois não pode mostrar de 1 a 4."""
    antes = {"2012": 20, "2013": 30, "2014": 12, "2015": 9}
    assert x.depois_publico(antes, {"2012": 20, "2013": 20, "2014": 12, "2015": 2}) == {
        "2012": 20,
        "2013": 20,
        "2014": 12,
        "2015": m.MENOS_DE_5,
    }  # saíram 0, 10, 0 e 7
    r = x.depois_publico(antes, {"2012": 18, "2013": 20, "2014": 12, "2015": 9})  # saíram 2, 10, 0 e 0
    assert r["2012"] == x.OCULTO and r["2013"] == x.OCULTO  # um só escondido sairia pelo total
    assert r["2014"] == 12 and r["2015"] == 9
    r = x.depois_publico(antes, {"2012": 18, "2013": 29, "2014": 9, "2015": 9})  # saíram 2, 1, 3 e 0
    assert [r[k] for k in antes] == [x.OCULTO] * 3 + [9]
    with pytest.raises(ValueError, match="mais acontecimentos"):
        x.depois_publico({"2012": 1}, {"2012": 2})


def test_o_total_do_periodo_so_sai_se_a_diferenca_puder_sair() -> None:
    t = _t([{"cd_cvm": str(i), "exercicio": 2012, "dfp_reentregue": i < 20} for i in range(40)]
           + [{"cd_cvm": str(i), "exercicio": 2018, "dfp_reentregue": i < 20} for i in range(40)])  # fmt: skip
    classes = {i: m.SO_FORMA if i < 8 else m.MUDA for i in range(20)}
    lidas = _dfp([(str(i), 2012, f"a{i}", classes[i]) for i in range(20)]
                 + [(str(i), 2018, f"b{i}", m.SO_FORMA if i < 3 else m.MUDA) for i in range(20)])  # fmt: skip
    r, _ = x.com_os_motivos(t, lidas, None)
    c = x.conta_o_desfecho(r, x.PROBLEMA)
    antes, depois = c["periodos"]["2012-2016"], c["periodos"]["2018-2022"]
    assert (antes["empresa_anos"], antes["antes"], antes["acontecimentos"], antes["sairam"]) == (40, 20, 12, 8)
    assert antes["taxa"] == 0.3 and antes["menor_razao_que_o_teste_veria"] is not None
    assert (depois["antes"], depois["acontecimentos"], depois["sairam"]) == (20, x.OCULTO, m.MENOS_DE_5)
    assert depois["taxa"] is None and depois["menor_razao_que_o_teste_veria"] is None


def test_quem_republicou_o_ano_fica_fora_da_conta_dos_desfechos_novos() -> None:
    t = _t([{"cd_cvm": str(i), "exercicio": 2018, "dfp_reentregue": True, "sem_anual": i > 9} for i in range(20)])
    r, _ = x.com_os_motivos(t, _dfp([(str(i), 2018, str(i), m.MUDA) for i in range(20)]), None)
    assert x.conta_o_desfecho(r, x.PROBLEMA)["periodos"]["2018-2022"]["empresa_anos"] == 10


def test_nenhum_alerta_ou_sinal_entra() -> None:
    fonte = Path(x.__file__).read_text(encoding="utf-8")
    importados = set()
    for no in ast.walk(ast.parse(fonte)):
        if isinstance(no, ast.ImportFrom):
            importados |= {f"{no.module}.{a.name}" for a in no.names}
        elif isinstance(no, ast.Import):
            importados |= {a.name for a in no.names}
    assert {i for i in importados if i.startswith("chiocca")} == {
        "chiocca.base", "chiocca.v2.dados_novos", "chiocca.v2.ipe", "chiocca.v2.lacre", "chiocca.v2.motivos",
        "chiocca.v2.republicacoes"}  # fmt: skip
    assert not re.search(r"alerta_regra|em_alerta|mscore|fscore|laboratorio|motor_v2|sinais_brutos", fonte)
