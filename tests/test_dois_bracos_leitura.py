"""O programa da leitura dos dois braços (rascunho do pré-registro, seções 5 a 7, 10 e 11), só com companhias e
correções inventadas."""

from __future__ import annotations

import json
from collections.abc import Iterator, Sequence
from datetime import date
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest

from chiocca.dois_bracos import abertura, leitura, lista, registro
from chiocca.laboratorio.brasil import medida_unica as mu
from chiocca.v2 import motivos
from tests import fixtures_cvm as fx
from tests import fixtures_dois_bracos as fd
from tests.test_dois_bracos_lista import COMPANHIAS, SECURITIZADORA, _serie_do_cdi

HOJE = date(2030, 5, 6)
DIAS = {2026: date(2027, 5, 4), 2027: date(2028, 5, 8), 2028: date(2029, 5, 8)}  # o de cada lista
# todo ano igual ao anterior: sem as trocas de baixo, ninguém corrige nada
CONSTANTES: dict[str, Any] = {n: (v, v) for n, (v, _) in fd.CONTAS_PADRAO.items()}

# (exercício da DFP, companhia) -> as contas trocadas nela; a segunda de cada par é a do ano anterior, refeita
DFPS: dict[tuple[int, str], dict[str, Any]] = {
    (2027, "100"): {"lucro_liquido": (70, 40)},  # corrige o lucro de 2026 para menos
    (2027, "101"): {"lucro_liquido": (70, 100)},  # para mais
    (2027, "106"): {"lucro_liquido": (70, 65)},  # para menos, mas menos de 1% do ativo
    (2027, "107"): {"lucro_liquido": (70, 0.07), "patrimonio_liquido": (500, 0.5)},  # o erro de escala
    (2026, "108"): {"lucro_liquido": (70, 40)},  # a correção de 2025, antes de tudo
    (2028, "110"): {"patrimonio_liquido": (500, 480)},  # a de 2027
}
# (fim do trimestre, companhia) -> o lucro do ano anterior que o ITR mostra; o de todos é 35
ITRS = {("2027-06-30", "102"): 15.0, ("2027-03-31", "103"): 15.0, ("2026-09-30", "109"): 15.0}


def _setor(ano: int, cd: str) -> str:
    """Duas do setor financeiro em todos os exercícios, e a 111 só a partir de 2027; as outras, do comércio."""
    do_setor = {"106": SECURITIZADORA, "107": "Emp. Adm. Part. - Intermediação Financeira"}
    return "Factoring" if cd == "111" and ano >= 2027 else do_setor.get(cd, "Comércio")


def _num(ano: int, trimestre: int, cd: str) -> int:
    return ano * 10_000 + trimestre * 1_000 + int(cd)


def _dfp(g: fd.Guardados, ano: int, dia: str, mais: Sequence[tuple[str, int, str]] = ()) -> None:
    """Uma cópia da DFP do ano; em `mais`, o que a CVM só passou a listar depois: companhia, versão e entrega."""
    fim, docs, partes = f"{ano}-12-31", [], []
    ultima = {cd: versao for cd, versao, _ in mais}
    for k, cd in enumerate(COMPANHIAS):
        if cd == "104" and ano >= 2027:  # some depois de 2026
            continue
        docs.append(fx.doc(cd, fim, 1, f"{ano + 1}-03-{10 + k}", _num(ano, 0, cd)))
        partes.append(fd.contas(cd, fim, ultima.get(cd, 1), **(CONSTANTES | DFPS.get((ano, cd), {}))))
    docs += [fx.doc(cd, fim, versao, entrega, _num(ano, 0, cd)) for cd, versao, entrega in mais]
    fx.escreve_dfp(g.pasta("dfp", dia), ano, docs, fd.junta(*partes))
    g.anota("dfp", dia, f"dfp_cia_aberta_{ano}.zip", dia)


def _itr(g: fd.Guardados, ano: int, dia: str, de_novo: bool = False) -> None:
    """Os três ITRs do ano. Em `de_novo`, a 103 já entregou outra vez o do primeiro trimestre, com o lucro corrigido."""
    docs, partes = [], []
    for t, (mes, entrega) in enumerate((("03-31", "05-10"), ("06-30", "08-10"), ("09-30", "11-10")), 1):
        for cd in COMPANHIAS:
            if (cd == "104" and ano >= 2027) or cd == "105":  # a 105 não entrega ITR
                continue
            fim, num = f"{ano}-{mes}", _num(ano, t, cd)
            cedo = cd == "103" and fim == "2027-03-31"  # o que mostra a correção sai antes de a lista ser gravada
            docs.append(fx.doc(cd, fim, 1, "2027-05-03" if cedo else f"{ano}-{entrega}", num))
            versao, lucro = 1, 35.0
            if de_novo and cd == "103" and t == 1:
                docs.append(fx.doc(cd, fim, 2, f"{ano + 1}-06-10", num + 500))
                versao, lucro = 2, 15.0
            partes.append(fd.itr(cd, fim, versao, 1000, 500, lucro, 500, ITRS.get((fim, cd), 35.0)))
    fd.escreve_itr(g.pasta("itr", dia), ano, docs, fd.junta(*partes))
    g.anota("itr", dia, f"itr_cia_aberta_{ano}.zip", dia)


@pytest.fixture(scope="module")
def copias_guardadas(tmp_path_factory: pytest.TempPathFactory) -> fd.Guardados:
    """As cópias de 2025 a 2029 inventadas, cada uma guardada logo depois do corte dela, e outra do ITR de 2026, de um
    ano depois, já com o ITR entregue de novo."""
    g = fd.Guardados(tmp_path_factory.mktemp("guardados"))
    for ano in range(2025, 2030):
        dia = f"{ano + 1}-05-02"
        _dfp(g, ano, dia)
        _itr(g, ano, dia)
        fx.escreve_fca(g.pasta("fca", dia), ano, [(cd, 1, f"{ano}-05-20", _setor(ano, cd)) for cd in COMPANHIAS])
        g.anota("fca", dia, f"fca_cia_aberta_{ano}.zip")
        fx.escreve_cadastro(g.pasta("cadastro", dia), [(cd, "ATIVO", "Comércio") for cd in COMPANHIAS])
        g.anota("cadastro", dia, "cad_cia_aberta.csv")
    _itr(g, 2026, "2028-05-07", de_novo=True)
    serie = _serie_do_cdi(g.dados_brutos.parent / "cdi_sgs4389.csv", ate="2030-04-30")
    g.no_dados_brutos("bcb/sgs-4389/2027-05-03/cdi_sgs4389.csv", serie.read_bytes())
    return g


@pytest.fixture(autouse=True)
def historico_curto(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(leitura, "PRIMEIRA_DFP", 2025)
    monkeypatch.setattr(leitura, "PRIMEIRO_ITR", 2025)


def _universo(exercicios: range = range(2026, 2029)) -> pd.DataFrame:
    """As avaliadas de cada lista, só com a identificação."""
    return pd.DataFrame([
        {"exercicio": a, "cd_cvm": cd, "dt_refer": f"{a}-12-31", "data_corte": f"{a + 1}-04-30", "versao": 1}
        for a in exercicios for cd in COMPANHIAS if cd != "104" or a == 2026
    ])  # fmt: skip


@pytest.fixture(scope="module")
def tabela(copias_guardadas: fd.Guardados) -> pd.DataFrame:
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(leitura, "PRIMEIRA_DFP", 2025)
        mp.setattr(leitura, "PRIMEIRO_ITR", 2025)
        t, pendentes = leitura.monta(_universo(), copias_guardadas.dados_brutos, copias_guardadas.privados, HOJE, DIAS)
    assert pendentes == []
    return t


def _quais(t: pd.DataFrame, exercicio: int, coluna: str) -> set[str]:
    s = t[t.exercicio == exercicio]
    return set(s.cd_cvm[s[coluna].astype(bool)])


# ---- os acontecimentos ----


def test_a_correcao_do_ano_so_conta_para_menos_e_acima_de_um_por_cento_do_ativo(tabela: pd.DataFrame) -> None:
    assert _quais(tabela, 2026, leitura.DO_ANO) == {"100"}
    assert _quais(tabela, 2027, leitura.DO_ANO) == {"110"} and _quais(tabela, 2028, leitura.DO_ANO) == set()


def test_a_do_trimestre_usa_a_versao_de_cada_corte(tabela: pd.DataFrame) -> None:
    """A 103 entregou o mesmo ITR de novo depois do corte: com a última versão, a correção dela não apareceria."""
    assert _quais(tabela, 2026, leitura.DE_UM_TRIMESTRE) == {"102", "103"}
    assert _quais(tabela, 2027, leitura.DE_UM_TRIMESTRE) == set()


def test_quem_nao_da_para_ver_sai_da_conta(tabela: pd.DataFrame) -> None:
    assert _quais(tabela, 2026, leitura.DA_PARA_VER) == set(COMPANHIAS) - {"104"}  # sem a DFP e sem ITR de 2027
    assert _quais(tabela, 2026, "so_o_ano") == {"105"}  # sem ITR: só a correção do ano aparece


def test_o_historico_conta_para_mais_e_para_menos_so_o_que_era_visivel_no_corte(tabela: pd.DataFrame) -> None:
    de_antes = {"108", "109"}
    assert _quais(tabela, 2026, mu.JA_TEVE) == de_antes
    assert _quais(tabela, 2027, mu.JA_TEVE) == de_antes | {"100", "101", "102", "103", "107"}  # a 106 não chegou a 1%
    assert _quais(tabela, 2028, mu.JA_TEVE) == de_antes | {"100", "101", "102", "103", "107", "110"}


def test_a_correcao_que_ja_podia_ser_publica_no_dia_da_lista(tabela: pd.DataFrame) -> None:
    """O ITR da 103 que mostra a correção saiu em 03/05/2027, e a lista foi gravada em 04/05/2027."""
    ja = leitura.ja_publica(tabela, DIAS)
    assert set(tabela.cd_cvm[ja]) == {"103"} and not leitura.ja_publica(tabela, DIAS | {2026: date(2027, 5, 2)}).any()


def test_a_versao_da_leitura_tem_de_ser_a_da_lista(copias_guardadas: fd.Guardados) -> None:
    outra = _universo().assign(versao=2)
    with pytest.raises(SystemExit, match="versão"):
        leitura.monta(outra, copias_guardadas.dados_brutos, copias_guardadas.privados, HOJE, DIAS)


def test_sem_copia_refeita_depois_do_ultimo_corte_nao_ha_leitura(copias_guardadas: fd.Guardados) -> None:
    with pytest.raises(SystemExit, match="refeita depois do corte"):
        leitura.monta(_universo(), copias_guardadas.dados_brutos, copias_guardadas.privados, date(2030, 5, 1), DIAS)


# ---- os motivos ----


def test_os_casos_apontam_o_documento_que_mostra_a_correcao(tabela: pd.DataFrame) -> None:
    c = leitura.casos(tabela)
    assert list(c.columns) == motivos.COLUNAS_DOS_CASOS
    assert sorted(map(tuple, c.to_numpy().tolist())) == sorted([
        (leitura.DO_ANO, "100", 2026, str(_num(2027, 0, "100"))),
        (leitura.DO_ANO, "110", 2027, str(_num(2028, 0, "110"))),
        (leitura.DE_UM_TRIMESTRE, "102", 2026, str(_num(2027, 2, "102"))),
        (leitura.DE_UM_TRIMESTRE, "103", 2026, str(_num(2027, 1, "103"))),
    ])  # fmt: skip


def _lidas(tabela: pd.DataFrame, **classe: str | None) -> pd.DataFrame:
    c = leitura.casos(tabela)
    classes = [classe.get(f"c{cd}", motivos.ERRO) for cd in c.cd_cvm]
    return c.assign(classe=classes, pagina="", trecho="", por_palavras="")


def test_a_norma_nova_sai_se_os_motivos_foram_lidos(tabela: pd.DataFrame) -> None:
    lidas = _lidas(tabela, c100=motivos.NORMA, c102=motivos.OUTRO)
    correcao, serve = leitura.com_os_motivos(tabela, lidas)
    assert serve is True and set(tabela.cd_cvm[correcao]) == {"102", "103", "110"}


def test_quem_tem_as_duas_so_sai_se_as_duas_forem_norma_nova(tabela: pd.DataFrame) -> None:
    t = tabela.copy()
    t.loc[(t.exercicio == 2026) & (t.cd_cvm == "102"), [leitura.DO_ANO, "num_doc_do_ano"]] = [True, "77"]
    lidas = _lidas(t).assign(classe=motivos.NORMA)
    correcao, _ = leitura.com_os_motivos(t, lidas)
    assert not correcao.any()
    lidas.loc[lidas.num_doc == "77", "classe"] = motivos.ERRO
    correcao, _ = leitura.com_os_motivos(t, lidas)
    assert set(t.cd_cvm[correcao]) == {"102"}


def test_com_menos_de_oitenta_por_cento_lidos_em_um_dos_conjuntos_nenhum_sai(tabela: pd.DataFrame) -> None:
    correcao, serve = leitura.com_os_motivos(tabela, _lidas(tabela, c100=motivos.NORMA, c110=None))
    assert serve is False and set(tabela.cd_cvm[correcao]) == {"100", "102", "103", "110"}


def test_os_motivos_tem_de_ser_os_dos_casos(tabela: pd.DataFrame) -> None:
    with pytest.raises(SystemExit, match="não são os dos casos"):
        leitura.com_os_motivos(tabela, _lidas(tabela).iloc[1:])


# ---- a medida ----


def _para_medir(com_ligacao: bool, exercicios: range = range(2026, 2029), n: int = 240) -> pd.DataFrame:
    """Companhias sorteadas, com a correção mais comum (ou não) entre as que demoram mais."""
    r = np.random.default_rng(7)
    partes = []
    for a in exercicios:
        demora = r.normal(80, 15, n).round()
        chance = np.where(demora >= np.sort(demora)[-24], 0.6 if com_ligacao else 0.05, 0.05)
        partes.append(pd.DataFrame({
            "exercicio": a, "cd_cvm": [str(1000 + k) for k in range(n)], "dt_refer": f"{a}-12-31",
            "alavancagem": r.uniform(0.1, 1.2, n), "demora": demora, "indice": r.normal(0, 1, n),
            leitura.CORRECAO: r.random(n) < chance, leitura.DA_PARA_VER: r.random(n) < 0.95,
            mu.JA_TEVE: r.random(n) < 0.1,
        }))  # fmt: skip
    t = pd.concat(partes, ignore_index=True).assign(codigo=lambda x: x.cd_cvm.astype(int))
    t = t.sort_values(["codigo", "dt_refer"], ignore_index=True)
    return t.assign(**{f"lista_{b}": x for b, x in mu.listas(t, lista.PLANO, lista.BRACOS).items()})


@pytest.fixture
def poucos_sorteios(monkeypatch: pytest.MonkeyPatch) -> None:
    assert (leitura.REAMOSTRAGENS, leitura.SEMENTE) == (10_000, 20300430)
    monkeypatch.setattr(leitura, "REAMOSTRAGENS", 300)


def test_a_ligacao_plantada_aparece_so_no_braco_dela(poucos_sorteios: None) -> None:
    r = leitura.mede(_para_medir(True), range(2026, 2029))
    assert r["demora"]["nome"] == leitura.VENCEU and r["demora"]["condicoes"]["1_dentro_dos_decis"] is True
    assert r["indice"]["nome"] == leitura.NAO_APARECEU
    assert r["demora"]["medida"]["corte_de_z"] == 2.16 and r["demora"]["medida"]["percentil"] == 1.5
    assert "a_1_so_entre_as_que_nunca_tiveram" not in r["demora"]["condicoes"]  # o texto não prevê essa conta
    assert "so_as_que_nunca_tiveram" not in r["demora"]["medida"]


def test_sem_ligacao_o_nome_e_nao_apareceu(poucos_sorteios: None) -> None:
    assert {b["nome"] for b in leitura.mede(_para_medir(False), range(2026, 2029)).values()} == {leitura.NAO_APARECEU}


def test_os_nomes_seguem_as_tres_condicoes() -> None:
    def nome(*c: bool) -> str:
        return leitura.nome_de(dict(zip(leitura.CONDICOES, c, strict=True)))

    assert nome(True, True, True) == leitura.VENCEU
    assert {nome(True, True, False), nome(True, False, True), nome(True, False, False)} == {leitura.APARECEU}
    assert {nome(False, True, True), nome(False, False, False)} == {leitura.NAO_APARECEU}


def test_a_segunda_leitura_so_pode_melhorar_o_nome() -> None:
    n, a, v = leitura.NAO_APARECEU, leitura.APARECEU, leitura.VENCEU
    assert leitura.nome_final(n) == n and leitura.nome_final(a, n) == a  # o que a primeira deu, a segunda não desfaz
    assert leitura.nome_final(n, a) == a and leitura.nome_final(a, v) == v and leitura.nome_final(v, a) == v


def test_a_lista_da_medida_e_a_registrada(poucos_sorteios: None) -> None:
    t = _para_medir(True)
    t.loc[0, "lista_demora"] = not t.lista_demora[0]
    with pytest.raises(SystemExit, match="não é a do arquivo"):
        leitura.mede(t, range(2026, 2029))


# ---- a mesma conta sem o setor financeiro, só como descrição ----


def _com_o_setor_em_cima() -> pd.DataFrame:
    """Três exercícios de 200 companhias, com o valor de cada uma igual em todos. As 40 de maior alavancagem são do
    setor financeiro, não corrigem nada e enchem a lista da regra boba. Sem elas, essa lista acerta tanto quanto a da
    demora."""
    k = np.arange(200)
    um = pd.DataFrame({
        "cd_cvm": [str(1000 + i) for i in k], "alavancagem": 0.5 + k / 400, leitura.DO_SETOR: k >= 160,
        "demora": np.where(k < 20, 200.0 - k, 50.0 - k / 10), "indice": np.where((k >= 20) & (k < 40), 300.0 - k, -k),
        leitura.CORRECAO: (k < 10) | ((k >= 150) & (k < 160)), leitura.DA_PARA_VER: True,
        mu.JA_TEVE: (k >= 100) & (k < 120),
    })  # fmt: skip
    t = pd.concat([um.assign(exercicio=a, dt_refer=f"{a}-12-31") for a in range(2026, 2029)], ignore_index=True)
    t = t.assign(codigo=t.cd_cvm.astype(int)).sort_values(["codigo", "dt_refer"], ignore_index=True)
    return t.assign(**{f"lista_{b}": x for b, x in mu.listas(t, lista.PLANO, lista.BRACOS).items()})


def _celulas(r: dict[str, Any], braco: str) -> dict[str, dict[str, Any]]:
    return {c["regra"]: c for c in r["bracos"][braco]["medida"]["medidas"]["celulas"]}


def test_sem_o_setor_financeiro_cada_lista_volta_a_ter_dez_por_cento_das_que_ficam(poucos_sorteios: None) -> None:
    t = _com_o_setor_em_cima()
    r = leitura.sem_o_setor_financeiro(t, range(2026, 2029))
    assert (r["avaliadas"], r["do_setor_financeiro"]) == (600, 120)
    assert r["lugares"] == {"demora": {"na_lista": 60, "do_setor_financeiro": 0},
                            "indice": {"na_lista": 60, "do_setor_financeiro": 0},
                            mu.BOBA: {"na_lista": 60, "do_setor_financeiro": 60},
                            mu.HISTORICO: {"na_lista": 60, "do_setor_financeiro": 0}}  # fmt: skip
    demora = _celulas(r, "demora")
    assert {k: (c["empresa_anos"], c["em_alerta"], c["eventos_em_alerta"]) for k, c in demora.items()} == {
        "demora": (480, 48, 30), mu.BOBA: (480, 48, 30), mu.HISTORICO: (480, 48, 0)}  # fmt: skip
    # com o grupo, a demora passa pela regra boba; sem ele, não: é o que a descrição tem de mostrar
    com_o_grupo = leitura.mede(t, range(2026, 2029))
    assert com_o_grupo["demora"]["condicoes"][leitura.CONDICOES[1]] is True
    assert r["bracos"]["demora"]["condicoes"][leitura.CONDICOES[1]] is False
    assert r["bracos"]["demora"]["medida"]["contra"][mu.BOBA]["diferenca"] == 0


def test_a_descricao_nao_da_nome_a_nenhum_braco(poucos_sorteios: None) -> None:
    r = leitura.sem_o_setor_financeiro(_com_o_setor_em_cima(), range(2026, 2029))
    assert set(r["bracos"]) == set(lista.BRACOS) and "nome" not in json.dumps(r)
    assert not set(leitura.NOMES) & set(json.dumps(r).replace('"', " ").split())


def test_o_que_daria_de_1_a_4_casos_pela_diferenca_nao_sai(poucos_sorteios: None) -> None:
    """Duas do setor financeiro corrigiram: o total das duas contas, lado a lado, mostraria as duas."""
    t = _com_o_setor_em_cima()
    t.loc[(t.exercicio == 2026) & t.cd_cvm.isin(["1160", "1161"]), leitura.CORRECAO] = True
    r = leitura.sem_o_setor_financeiro(t, range(2026, 2029))
    for b in lista.BRACOS:
        m = r["bracos"][b]["medida"]
        for c in _celulas(r, b).values():
            assert {k for k, v in c.items() if v is not None} == {"regra", "desfecho"}
        for conta in (m["dentro_dos_decis"], *m["contra"].values()):
            assert conta["passa"] in (True, False)
            assert {k for k, v in conta.items() if v is not None} <= {"passa", "decis_fora"}


def test_de_1_a_4_lugares_do_setor_financeiro_aparecem_com_a_mascara(poucos_sorteios: None) -> None:
    t = _com_o_setor_em_cima()
    t.loc[(t.exercicio == 2026) & t.cd_cvm.isin(["1000", "1001"]), leitura.DO_SETOR] = True
    r = leitura.sem_o_setor_financeiro(t, range(2026, 2029))
    assert r["lugares"]["demora"] == {"na_lista": 60, "do_setor_financeiro": "menos de 5"}


def test_sem_ninguem_do_setor_financeiro_nao_ha_descricao(poucos_sorteios: None) -> None:
    t = _com_o_setor_em_cima().assign(**{leitura.DO_SETOR: False})
    assert leitura.sem_o_setor_financeiro(t, range(2026, 2029)) == {}


# ---- os comandos, na ordem do texto ----


@pytest.fixture
def pronto(copias_guardadas: fd.Guardados, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> fd.Guardados:
    """As três listas inventadas já gravadas, o registro aceito e o relógio em 06/05/2030."""
    monkeypatch.setattr(registro, "confere_o_congelamento", lambda: {"python": registro.versao_do_python()})
    monkeypatch.setattr(lista, "REGISTRO_DAS_LISTAS", tmp_path / "dois_bracos_listas.json")
    monkeypatch.setattr(lista, "_commit_limpo", lambda: "c" * 40)
    for ano, dia in ((2026, 4), (2027, 8), (2028, 8)):
        monkeypatch.setattr(lista, "_hoje", lambda ano=ano, dia=dia: date(ano + 1, 5, dia))
        onde = ["--dados-brutos", str(copias_guardadas.dados_brutos), "--privados", str(copias_guardadas.privados)]
        assert lista.main([str(ano), *onde, "--saida", str(tmp_path / f"lista_{ano}.csv")]) == 0
    monkeypatch.setattr(lista, "_hoje", lambda: HOJE)
    monkeypatch.setattr(leitura, "REGISTRO_DAS_LEITURAS", tmp_path / "dois_bracos_leituras.json")
    monkeypatch.setattr(leitura, "SAIDA", tmp_path / "resultados")
    monkeypatch.setattr(lista, "sem_mudanca_local", lambda *p: None)
    monkeypatch.setattr(leitura, "REAMOSTRAGENS", 100)
    return copias_guardadas


@pytest.fixture
def do_laboratorio() -> Iterator[set[str]]:
    """Os arquivos do laboratório com alguma função chamada durante o teste."""
    with fd.o_que_roda_do_laboratorio() as arquivos:
        yield arquivos


def _roda(g: fd.Guardados, *a: str) -> int:
    return leitura.main([*a, "--dados-brutos", str(g.dados_brutos), "--privados", str(g.privados)])


def test_a_leitura_inteira_na_ordem_do_texto(
    pronto: fd.Guardados, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
    do_laboratorio: set[str],
) -> None:  # fmt: skip
    pasta = tmp_path / "resultados"
    assert _roda(pronto, "primeira", "casos") == 0
    c = pd.read_csv(pasta / "casos_primeira.csv", dtype=str)
    assert len(c) == 4 and (pasta / "notas_primeira.txt").read_text(encoding="utf-8").split() == c.num_doc.tolist()
    fora = capsys.readouterr().out
    assert "do ano: menos de 5" in fora and not {f"lista_{b}" for b in lista.BRACOS} & set(c.columns)

    # medir antes de registrar os motivos é recusado
    with pytest.raises(SystemExit, match="motivos"):
        _roda(pronto, "primeira", "medir", "--motivos", str(pasta / "motivos_primeira.csv"))

    paginas = {n: ["capa", "Correção de erro de exercícios anteriores: o lucro foi reapresentado."] for n in c.num_doc}
    monkeypatch.setattr(motivos, "paginas_das_notas", lambda privados, numeros: {n: paginas[n] for n in numeros})
    escolhas = c.assign(classe=motivos.ERRO, pagina="2", trecho="Correção de erro de exercícios anteriores")
    escolhas[["num_doc", "classe", "pagina", "trecho"]].to_csv(tmp_path / "escolhas.csv", index=False)
    assert _roda(pronto, "primeira", "registrar", "--escolhas", str(tmp_path / "escolhas.csv")) == 0
    r = json.loads(leitura.REGISTRO_DAS_LEITURAS.read_text(encoding="utf-8"))["primeira"]
    assert r["motivos"]["casos"] == {leitura.DO_ANO: "menos de 5", leitura.DE_UM_TRIMESTRE: "menos de 5"}
    assert r["motivos"]["servem"] is True and "bracos" not in r
    with pytest.raises(SystemExit, match="já foram registrados"):
        _roda(pronto, "primeira", "registrar", "--escolhas", str(tmp_path / "escolhas.csv"))

    lidos = pasta / "motivos_primeira.csv"
    trocado = tmp_path / "outros.csv"
    trocado.write_bytes(lidos.read_bytes().replace(b"correcao_de_erro", b"outro_motivo", 1))
    with pytest.raises(SystemExit, match="não é o registrado"):
        _roda(pronto, "primeira", "medir", "--motivos", str(trocado))
    assert _roda(pronto, "primeira", "medir", "--motivos", str(lidos)) == 0
    publico = json.loads(leitura.REGISTRO_DAS_LEITURAS.read_text(encoding="utf-8"))["primeira"]
    assert publico["exercicios"] == [2026, 2027, 2028] and publico["sem_lista"] == []
    assert set(publico["bracos"]) == {"demora", "indice"}
    assert all(b["nome"] == b["nome_final"] for b in publico["bracos"].values())
    assert publico["contagens"]["avaliadas"] == 12 + 11 + 11 and publico["contagens"]["correcoes"] == "menos de 5"
    assert publico["contagens"]["so_a_do_ano_da_para_ver"] == "menos de 5"
    assert publico["contagens"]["ja_publicas_no_dia_da_lista"] == "menos de 5" and "sem_as_ja_publicas" in publico
    sem = publico["sem_o_setor_financeiro"]
    assert (sem["avaliadas"], sem["do_setor_financeiro"]) == (34, 8) and set(sem["bracos"]) == set(publico["bracos"])
    por_companhia = pd.read_csv(pasta / "leitura_primeira.csv", dtype={"cd_cvm": str})
    assert len(por_companhia) == 34 and publico["por_companhia"]["sha256"] == leitura.copias.sha256(
        pasta / "leitura_primeira.csv"
    )
    # o arquivo de cada lista fica fechado até a segunda leitura: a tabela não diz quem está nelas, nem os valores
    assert not (set(lista.COLUNAS) - {*leitura.CHAVE, "data_corte"}) & set(por_companhia.columns)
    texto = json.dumps(publico)
    assert "cd_cvm" not in texto and not any(f'"{cd}"' in texto for cd in COMPANHIAS)
    with pytest.raises(SystemExit, match="já foi feita"):
        _roda(pronto, "primeira", "medir", "--motivos", str(lidos))
    # do laboratório, a conta só roda os arquivos que entram no registro (decisão de Roberto de 29/12/2026)
    assert do_laboratorio == set(registro.DO_LABORATORIO)


def test_a_segunda_leitura_nao_muda_a_classe_do_que_a_primeira_leu(tabela: pd.DataFrame) -> None:
    antes = _lidas(tabela)
    leitura.confere_com_a_primeira(antes, antes)
    with pytest.raises(SystemExit, match="outra classe"):
        leitura.confere_com_a_primeira(antes.assign(classe=motivos.NORMA), antes)


def test_o_exercicio_sem_lista_sai_dos_dois_bracos_e_e_dito(pronto: fd.Guardados) -> None:
    r = json.loads(lista.REGISTRO_DAS_LISTAS.read_text(encoding="utf-8"))
    del r["2027"]
    lista.REGISTRO_DAS_LISTAS.write_text(json.dumps(r), encoding="utf-8")
    u, sem = leitura.das_listas(range(2026, 2029), pronto.dados_brutos, pronto.privados, HOJE)
    assert sem == [2027] and sorted(u.exercicio.unique()) == [2026, 2028]


def test_cada_avaliada_vem_com_o_setor_que_a_lista_leu_no_corte(pronto: fd.Guardados) -> None:
    """Só na hora de medir: os dois primeiros passos só veem quem são as avaliadas."""
    u, _ = leitura.das_listas(range(2026, 2029), pronto.dados_brutos, pronto.privados, HOJE)
    do_setor = {a: set(g.cd_cvm[g[leitura.DO_SETOR]]) for a, g in u.groupby("exercicio")}
    assert do_setor == {2026: {"106", "107"}, 2027: {"106", "107", "111"}, 2028: {"106", "107", "111"}}
    assert leitura.DO_SETOR not in leitura.IDENTIFICACAO


def test_uma_data_que_a_cvm_muda_depois_nao_troca_a_versao_da_lista(pronto: fd.Guardados, tmp_path: Path) -> None:
    """Em 2029, a DFP de 2026 da 100 ganhou uma segunda data, de depois do corte, e a da 101, uma versão 2 de antes
    dele que nenhuma cópia mostrava. A leitura usa as cópias da lista: os casos são os mesmos, e nada para."""
    assert _roda(pronto, "primeira", "casos") == 0
    antes = (tmp_path / "resultados" / "casos_primeira.csv").read_bytes()
    g = pronto.copia(tmp_path / "anos-depois")
    _dfp(g, 2026, "2029-06-10", mais=[("100", 1, "2027-06-01"), ("101", 2, "2027-04-20")])
    assert _roda(g, "primeira", "casos") == 0
    assert (tmp_path / "resultados" / "casos_primeira.csv").read_bytes() == antes


def test_uma_lista_que_nao_se_refaz_para_a_leitura(pronto: fd.Guardados) -> None:
    r = json.loads(lista.REGISTRO_DAS_LISTAS.read_text(encoding="utf-8"))
    r["2028"]["sha256"] = "0" * 64
    lista.REGISTRO_DAS_LISTAS.write_text(json.dumps(r), encoding="utf-8")
    with pytest.raises(SystemExit, match="nada é cruzado"):
        _roda(pronto, "primeira", "casos")


# ---- o lacre ----


def test_a_leitura_so_abre_registrada_e_depois_da_data(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def proibida(*a: object, **k: object) -> None:
        raise AssertionError("abriu antes do lacre")

    monkeypatch.setattr(leitura, "das_listas", proibida)
    onde = ["--dados-brutos", str(tmp_path), "--privados", str(tmp_path)]
    with pytest.raises(SystemExit, match="ainda não estão registrados"):
        leitura.main(["primeira", "casos", *onde])
    monkeypatch.setattr(registro, "confere_o_congelamento", lambda: {})
    for nome, dia in (("primeira", date(2030, 4, 30)), ("segunda", date(2032, 4, 30))):
        monkeypatch.setattr(lista, "_hoje", lambda dia=dia: dia)
        with pytest.raises(SystemExit, match="só depois de"):
            leitura.main([nome, "casos", *onde])
    assert abertura.LEITURAS["segunda"][1] == range(2026, 2031)
