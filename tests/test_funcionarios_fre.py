"""Verificação do número de empregados nos dados abertos da CVM (pedido de Roberto de 14/12/2026, item 5)."""

from __future__ import annotations

import json
import re
import zipfile
from pathlib import Path
from typing import Any

import pytest

from chiocca import base
from chiocca.v2 import funcionarios_fre as ff

DOC = {"pt": base.RAIZ / "docs" / "funcionarios-nos-dados-da-cvm.md",
       "en": base.RAIZ / "docs" / "en" / "employees-in-cvm-data.md"}  # fmt: skip
INDICE = "CNPJ_CIA;DT_REFER;VERSAO;DENOM_CIA;CD_CVM;CATEG_DOC;ID_DOC;DT_RECEB;LINK_DOC"
COMUM = "CNPJ_Companhia;Data_Referencia;Versao;ID_Documento;Nome_Companhia"


def _c(n: int) -> str:
    return f"00.000.000/0001-{n:02d}"


def _zip(caminho: Path, arquivos: dict[str, str]) -> None:
    with zipfile.ZipFile(caminho, "w") as z:
        for nome, texto in arquivos.items():
            z.writestr(nome, texto.encode("latin1"))


def _indice(versoes: list[tuple[int, int, str, str, str]]) -> str:
    return "\n".join([INDICE] + [f"{_c(c)};{refer};{v};Companhia {c};{c};FRE WEB;{i};{receb} 10:00:00;"
                                 for c, v, receb, refer, i in versoes]) + "\n"  # fmt: skip


def _fre(
    brutos: Path,
    ano: int,
    versoes: list[tuple[int, int, str, str, str]],
    totais: dict[str, int],
    excecoes: dict[tuple[str, str], int] | None = None,
    pcd: tuple[str, ...] = (),
) -> None:
    """Formulário sintético: cada documento com total em `totais` ganha, em cada tabela, a linha "Liderança" com o total
    e a linha "Não-liderança" com zero; `excecoes` troca o total de um documento numa tabela."""
    arquivos = {f"fre_cia_aberta_{ano}.csv": _indice(versoes)}
    for tab in ff.TABELAS:
        cat = "Local" if tab.startswith("local") else "Posicao"
        linhas = [f"{COMUM};{cat};Quantidade_X;Quantidade_Y"]
        for c, v, _receb, refer, i in versoes:
            if i not in totais or (tab == "PCD" and i not in pcd):
                continue
            total = (excecoes or {}).get((i, tab), totais[i])
            linhas += [f"{_c(c)};{refer};{v};{i};Companhia {c};Liderança;{total};0",
                       f"{_c(c)};{refer};{v};{i};Companhia {c};Não-liderança;0;0"]  # fmt: skip
        arquivos[f"fre_cia_aberta_empregado_{tab}_{ano}.csv"] = "\n".join(linhas) + "\n"
    _zip(brutos / f"fre_cia_aberta_{ano}.zip", arquivos)


def _fca(brutos: Path, ano: int, cats: list[tuple[int, int, str, str]]) -> None:
    geral = ["CNPJ_Companhia;Data_Referencia;Versao;ID_Documento;Categoria_Registro_CVM"]
    versoes = []
    for c, v, receb, categoria in cats:
        i = f"fca{c}v{v}"
        versoes.append((c, v, receb, f"{ano}-01-01", i))
        geral.append(f"{_c(c)};{ano}-01-01;{v};{i};{categoria}")
    arquivos = {f"fca_cia_aberta_{ano}.csv": _indice(versoes)}
    arquivos[f"fca_cia_aberta_geral_{ano}.csv"] = "\n".join(geral) + "\n"
    _zip(brutos / f"fca_cia_aberta_{ano}.zip", arquivos)


@pytest.fixture
def brutos(tmp_path: Path) -> Path:
    maio = "2024-05-15"
    v24 = [(1, 1, "2024-05-10", "2024-12-31", "d1a"), (1, 2, "2025-04-30", "2024-12-31", "d1b"),
           (2, 1, "2024-05-02", "2024-12-31", "d2a"), (2, 2, "2024-06-01", "2024-12-31", "d2b"),
           (3, 1, "2023-08-20", "2024-03-31", "d3"), (13, 1, "2025-05-02", "2024-12-31", "d13")]  # fmt: skip
    v24 += [(c, 1, maio, "2024-12-31", f"d{c}") for c in range(4, 13)]
    totais = {"d1b": 999999, "d2a": 10, "d2b": 20, "d3": 7, "d13": 999999} | {f"d{c}": 5 for c in range(4, 8)}
    totais |= {f"d{c}": 0 for c in range(8, 13)}
    _fre(tmp_path, 2024, v24, totais, excecoes={("d7", "local_faixa_etaria"): 6}, pcd=("d2b",))
    _fre(tmp_path, 2023, [(c, 1, "2023-05-20", "2023-12-31", f"e{c}") for c in range(2, 7)],
         {f"e{c}": 3 for c in range(2, 7)})  # fmt: skip
    _zip(tmp_path / "fre_cia_aberta_2022.zip", {"fre_cia_aberta_2022.csv": _indice([])})
    _fca(
        tmp_path,
        2024,
        [(c, 1, "2024-05-01", "Categoria A") for c in range(1, 8)]
        + [(c, 1, "2024-05-01", "Categoria B") for c in range(8, 13)]
        + [(2, 2, "2025-02-01", "Categoria B")],
    )
    _fca(tmp_path, 2023, [(c, 1, "2023-05-01", "Categoria A") for c in range(2, 7)])
    _zip(
        tmp_path / "dfp_cia_aberta_2023.zip",
        {"dfp_cia_aberta_2023.csv": INDICE + "\n", "dfp_cia_aberta_DVA_con_2023.csv": "CNPJ_CIA;Numero_Empregados\n"},
    )
    for nome in ("fre_cia_aberta_2025.zip", "fca_cia_aberta_2025.zip"):  # lacrado: se fosse lido, quebraria
        (tmp_path / nome).write_bytes(b"nao e zip")
    return tmp_path


def test_mascara() -> None:
    assert [ff.mascara(n) for n in (0, 1, 4, 5, 492)] == [0, ff.MENOS_DE_5, ff.MENOS_DE_5, 5, 492]


def test_contagens_a_mao(brutos: Path) -> None:
    r = ff.contar(brutos)
    assert r["anos_sem_tabela"] == [2022] and r["anos_com_tabela"] == [2023, 2024]
    assert [a["ano"] for a in r["arquivos"]] == [2022, 2023, 2024] and len(r["tabelas"]) == 8
    e = r["por_exercicio"]["2023"]
    m5 = ff.MENOS_DE_5
    assert (e["formulario"], e["exercicio"], e["companhias"], e["companhias_no_indice"]) == (2024, 2023, 12, 13)
    # d1b e d13 foram entregues depois de 31/12/2024: as linhas deles (999999) não entram em nenhuma conta.
    depois = (e["versoes_depois_da_data"], e["ultima_versao_depois_da_data"], e["ultima_depois_com_linhas_ate_a_data"])
    assert depois == (2, m5, 0)
    sete = (e["com_linhas"], e["com_o_numero"], e["com_as_sete_tabelas"], e["totais_iguais_nas_sete"])
    assert sete == (11, 6, 11, 10)
    assert e["por_tabela"]["posicao_local"] == {"companhias": 11, "total_positivo": 6}
    assert e["por_tabela"]["PCD"] == {"companhias": m5, "total_positivo": m5}
    assert e["primeira_versao_em_maio"] == 11  # C3 começou em 2023 e C13 em 2025
    assert (e["documentos"], e["documentos_com_data_31_12"], e["fora_de_dezembro"]) == (12, 11, m5)
    assert e["fora_de_dezembro_primeira_versao_no_ano_anterior"] == m5
    # A versão do FCA de C2 entregue em 2025 (categoria B) não conta: C2 fica na categoria A.
    assert e["por_categoria"] == {"A": {"companhias": 7, "com_o_numero": 6}, "B": {"companhias": 5, "com_o_numero": 0},
                                  "sem_fca": {"companhias": 0, "com_o_numero": 0}}  # fmt: skip
    assert e["colunas"] == ["Quantidade_X", "Quantidade_Y"] and e["posicoes"] == ["Liderança", "Não-liderança"]
    d = r["por_exercicio"]["2022"]
    assert (d["companhias"], d["com_o_numero"], d["por_categoria"]["A"]) == (5, 5, {"companhias": 5, "com_o_numero": 5})
    assert r["com_o_numero_nos_dois_exercicios"] == 5
    assert r["outros_conjuntos"] == {"dfp": {"arquivos": 1, "com_alguma_palavra": 1},
                                     "fca": {"arquivos": 2, "com_alguma_palavra": 0},
                                     "ipe": {"arquivos": 0, "com_alguma_palavra": 0}}  # fmt: skip


def test_total_pela_maior_versao_entregue_ate_a_data(brutos: Path) -> None:
    with zipfile.ZipFile(brutos / "fre_cia_aberta_2024.zip") as z:
        t = ff.totais(z, 2024, "posicao_local", {"d1a", "d2a", "d2b", "d3"})
    assert t.to_dict() == {_c(2): 20, _c(3): 7}


def _fmt(v: Any, lang: str) -> str:
    if isinstance(v, str):
        return {"pt": "menos de 5", "en": "fewer than 5"}[lang]
    return f"{v:,}".replace(",", "." if lang == "pt" else ",")


@pytest.mark.parametrize("lang", ["pt", "en"])
def test_documento_bate_com_o_json(lang: str) -> None:
    r = json.loads(ff.NUMEROS.read_text(encoding="utf-8"))
    doc = DOC[lang].read_text(encoding="utf-8")
    a, b = r["por_exercicio"]["2022"], r["por_exercicio"]["2023"]

    def f(v: Any) -> str:
        return _fmt(v, lang)

    o = r["outros_conjuntos"]
    assert sum(x["com_alguma_palavra"] for x in o.values()) == 0  # o documento diz 0
    for x in (a, b):
        assert x["com_linhas"] == x["com_as_sete_tabelas"] == x["totais_iguais_nas_sete"]  # "todas as companhias"
        assert x["ultima_depois_com_linhas_ate_a_data"] == 0  # "nenhuma delas"
    assert a["fora_de_dezembro"] == 0
    sem, com = r["anos_sem_tabela"], r["anos_com_tabela"]
    assert sem == list(range(2010, com[0])) and com == [2023, 2024]
    m = {"pt": "Com", "en": "With"}[lang]
    cat = {k: (f(a["por_categoria"][k]["companhias"]), f(a["por_categoria"][k]["com_o_numero"]),
               f(b["por_categoria"][k]["companhias"]), f(b["por_categoria"][k]["com_o_numero"]))
           for k in ("A", "B", "sem_fca")}  # fmt: skip
    esperado = {
        "pt": [
            f"{f(a['com_o_numero'])} no exercício de 2022 e {f(b['com_o_numero'])} no de 2023; "
            f"{f(r['com_o_numero_nos_dois_exercicios'])} têm o número nos dois exercícios",
            f"(0 em {o['dfp']['arquivos']}, {o['fca']['arquivos']}, {o['ipe']['arquivos']} e {o['cad']['arquivos']} "
            "arquivos)",
            f"do formulário de {com[0]} em diante, isto é, do exercício de {com[0] - 1}",
            f"formulário de {sem[0]} a {sem[-1]} ({len(sem)} anos)",
            f"com {len(r['tabelas'])} tabelas",
            f"{f(a['totais_iguais_nas_sete'])} de {f(a['com_as_sete_tabelas'])} no exercício de 2022 e "
            f"{f(b['totais_iguais_nas_sete'])} de {f(b['com_as_sete_tabelas'])} no de 2023",
            f"{f(a['por_tabela']['PCD']['companhias'])} companhias no exercício de 2022 e "
            f"{f(b['por_tabela']['PCD']['companhias'])} no de 2023",
            f"| Companhias com alguma versão entregue até 31/12/2024 | {f(a['companhias'])} | {f(b['companhias'])} |",
            f"| Delas, com a última versão entregue depois de 31/12/2024 | {f(a['ultima_versao_depois_da_data'])} | "
            f"{f(b['ultima_versao_depois_da_data'])} |",
            f"| {m} as tabelas de empregados numa versão entregue até 31/12/2024 | {f(a['com_linhas'])} | "
            f"{f(b['com_linhas'])} |",
            f"| {m} o número (total maior que zero) | {f(a['com_o_numero'])} | {f(b['com_o_numero'])} |",
            "| Categoria A: companhias / com o número | {} / {} | {} / {} |".format(*cat["A"]),
            "| Categoria B: companhias / com o número | {} / {} | {} / {} |".format(*cat["B"]),
            "| Sem formulário cadastral do ano até a data: companhias / com o número | {} / {} | {} / {} |".format(
                *cat["sem_fca"]
            ),
            f"o de 2024 recebeu {f(b['versoes_depois_da_data'])} versões depois de 31/12/2024, e o de 2023, "
            f"{f(a['versoes_depois_da_data'])}.",
            f"No formulário de 2024, {f(b['ultima_versao_depois_da_data'])} companhias",
            f"No formulário de 2023, isso atinge {f(a['ultima_versao_depois_da_data'])} companhias",
            f"maio de 2023 para {f(a['primeira_versao_em_maio'])} de {f(a['companhias_no_indice'])} companhias no "
            f"formulário de 2023, e em maio de 2024 para {f(b['primeira_versao_em_maio'])} de "
            f"{f(b['companhias_no_indice'])} no de 2024",
            f"em {f(a['documentos_com_data_31_12'])} de {f(a['documentos'])} documentos no exercício de 2022 e em "
            f"{f(b['documentos_com_data_31_12'])} de {f(b['documentos'])} no de 2023",
            f"As {f(b['fora_de_dezembro'])} companhias com exercício fora de dezembro entregaram a primeira versão no "
            f"ano anterior ({f(b['fora_de_dezembro_primeira_versao_no_ano_anterior'])} de {f(b['fora_de_dezembro'])})",
            f"só há o par 2022 e 2023, com {f(r['com_o_numero_nos_dois_exercicios'])} companhias",
        ],
        "en": [
            f"{f(a['com_o_numero'])} in fiscal year 2022 and {f(b['com_o_numero'])} in 2023; "
            f"{f(r['com_o_numero_nos_dois_exercicios'])} have the number in both fiscal years",
            f"(0 in {o['dfp']['arquivos']}, {o['fca']['arquivos']}, {o['ipe']['arquivos']} and {o['cad']['arquivos']} "
            "files)",
            f"from the {com[0]} form on, that is, from fiscal year {com[0] - 1}",
            f"form files from {sem[0]} to {sem[-1]} ({len(sem)} years)",
            f"with {len(r['tabelas'])} tables",
            f"{f(a['totais_iguais_nas_sete'])} of {f(a['com_as_sete_tabelas'])} in fiscal year 2022 and "
            f"{f(b['totais_iguais_nas_sete'])} of {f(b['com_as_sete_tabelas'])} in 2023",
            f"{f(a['por_tabela']['PCD']['companhias'])} companies in fiscal year 2022 and "
            f"{f(b['por_tabela']['PCD']['companhias'])} in 2023",
            f"| Companies with some version delivered by 2024-12-31 | {f(a['companhias'])} | {f(b['companhias'])} |",
            f"| Of these, with the last version delivered after 2024-12-31 | {f(a['ultima_versao_depois_da_data'])} | "
            f"{f(b['ultima_versao_depois_da_data'])} |",
            f"| {m} the employee tables in a version delivered by 2024-12-31 | {f(a['com_linhas'])} | "
            f"{f(b['com_linhas'])} |",
            f"| {m} the number (total above zero) | {f(a['com_o_numero'])} | {f(b['com_o_numero'])} |",
            "| Category A: companies / with the number | {} / {} | {} / {} |".format(*cat["A"]),
            "| Category B: companies / with the number | {} / {} | {} / {} |".format(*cat["B"]),
            "| Without a registration form (FCA) for the year by that date: companies / with the number | {} / {} | "
            "{} / {} |".format(*cat["sem_fca"]),
            f"the 2024 form received {f(b['versoes_depois_da_data'])} versions after 2024-12-31, and the 2023 form, "
            f"{f(a['versoes_depois_da_data'])}.",
            f"In the 2024 form, {f(b['ultima_versao_depois_da_data'])} companies",
            f"In the 2023 form, this affects {f(a['ultima_versao_depois_da_data'])} companies",
            f"May 2023 for {f(a['primeira_versao_em_maio'])} of {f(a['companhias_no_indice'])} companies in the 2023 "
            f"form, and in May 2024 for {f(b['primeira_versao_em_maio'])} of {f(b['companhias_no_indice'])} in the "
            "2024 form",
            f"in {f(a['documentos_com_data_31_12'])} of {f(a['documentos'])} documents in fiscal year 2022 and in "
            f"{f(b['documentos_com_data_31_12'])} of {f(b['documentos'])} in 2023",
            f"The {f(b['fora_de_dezembro'])} companies whose fiscal year does not end in December delivered their "
            f"first version in the year before ({f(b['fora_de_dezembro_primeira_versao_no_ano_anterior'])} of "
            f"{f(b['fora_de_dezembro'])})",
            f"there is only the 2022 and 2023 pair, with {f(r['com_o_numero_nos_dois_exercicios'])} companies",
        ],
    }[lang]
    for frase in esperado:
        assert frase in doc, frase
    for col in a["colunas"]:
        assert f"`{col}`" in doc
    for pos in a["posicoes"]:
        assert f'"{pos}"' in doc
    assert r["principal"] in doc and "`python -m chiocca.v2.funcionarios_fre`" in doc


@pytest.mark.parametrize("lang", ["pt", "en"])
def test_documento_sem_palavras_proibidas_e_com_links_que_existem(lang: str) -> None:
    doc = DOC[lang].read_text(encoding="utf-8")
    assert not re.search(r"fraud|Estados Unidos|United States", doc, re.IGNORECASE)
    assert not re.search(r"\b(EUA|US|SEC)\b", doc)
    for alvo in re.findall(r"\]\(([^)]+)\)", doc):
        assert (DOC[lang].parent / alvo).resolve().exists(), alvo
    assert {"pt": "Nada foi calculado com receita", "en": "Nothing was computed with revenue"}[lang] in doc


FILA = {"pt": base.RAIZ / "docs" / "laboratorio-brasil.md", "en": base.RAIZ / "docs" / "en" / "brazil-lab.md"}


@pytest.mark.parametrize("lang", ["pt", "en"])
def test_o_sinal_de_empregados_fica_parado(lang: str) -> None:
    """Decisão de Roberto de 14/12/2026 (item 2): parado, sem ficha, no documento e na fila do laboratório do Brasil."""
    r = json.loads(ff.NUMEROS.read_text(encoding="utf-8"))
    n = _fmt(r["com_o_numero_nos_dois_exercicios"], lang)
    doc, fila = DOC[lang].read_text(encoding="utf-8"), FILA[lang].read_text(encoding="utf-8")
    if lang == "pt":
        decisao = "**Decisão de Roberto de 14/12/2026:** o sinal de receita contra empregados fica parado, sem ficha."
        assert decisao in doc
        assert f"pela regra dos dados, só {n} companhias têm dois exercícios seguidos" in doc
        assert f"pela regra dos dados, só {n} companhias têm o número em dois exercícios seguidos" in fila
        assert "**Decisão de Roberto de 14/12/2026:** o sinal fica parado, sem ficha" in fila
        volta = ("quando a regra dos dados permitir pelo menos três exercícios seguidos com o número e a data da "
                 "contagem tiver sido conferida nos próprios formulários")  # fmt: skip
    else:
        decisao = "**Roberto's decision of 2026-12-14:** the revenue-against-employees signal is parked, without a card"
        assert decisao in doc
        assert f"under the data rule, only {n} companies have two consecutive fiscal years" in doc
        assert f"under the data rule, only {n} companies have the number in two consecutive fiscal years" in fila
        assert "**Roberto's decision of 2026-12-14:** the signal is parked, without a card" in fila
        volta = ("only when the data rule allows at least three consecutive fiscal years with the number and the date "
                 "of the count has been checked in the forms themselves")  # fmt: skip
    assert volta in doc and volta in fila
    assert not re.search(r"fraud", fila, re.IGNORECASE)
    for alvo in re.findall(r"\]\(([^)]+)\)", fila):
        assert (FILA[lang].parent / alvo).resolve().exists(), alvo
