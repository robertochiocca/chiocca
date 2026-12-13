"""Contagens do BR-14 e do BR-15 (decisão de Roberto de 09/12/2026): a leitura do código congelado, conferida com dados
sintéticos, e as contagens agregadas, com a máscara. Só dados sintéticos; o JSON versionado é conferido com o
registro de achados."""

from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path

import pandas as pd
import pytest

from chiocca.v2 import comparativo
from chiocca.v2 import motor_v2_br14_br15 as a
from chiocca.v2.motor_v2 import benford, dva

RAIZ = Path(__file__).resolve().parents[1]
REGISTROS = {"pt": RAIZ / "docs/auditoria/registro-de-achados.md", "en": RAIZ / "docs/en/audit/findings-register.md"}
DT = "2020-12-31"


def _dva(*linhas: tuple[str, str, str, str, str, float]) -> pd.DataFrame:
    """(cd_cvm, tipo, ordem, cd_conta, ds_conta, valor), todas da mesma data e versão 1, na ordem do arquivo."""
    return pd.DataFrame(
        [{"cd_cvm": cd, "dt_refer": DT, "tipo": t, "versao": 1, "ordem": o, "cd_conta": c, "ds_conta": d, "valor": v}
         for cd, t, o, c, d, v in linhas]  # fmt: skip
    )


LINHAS_DVA = _dva(
    ("1", "con", "ÚLTIMO", "7.04.01", "Depreciação", -10.0),  # repetida, valores iguais
    ("1", "con", "ÚLTIMO", "7.04.01", "Depreciação", -10.0),
    ("2", "con", "ÚLTIMO", "7.04.01", "Depreciação, amortização e exaustão", -10.0),  # valores diferentes
    ("2", "con", "ÚLTIMO", "7.04.01", "Depreciação, amortização e exaustão", -12.0),
    ("3", "con", "ÚLTIMO", "7.04.01", "Depreciação", -5.0),  # a 7.04.01 é a escolhida; a repetição está na 7.07.01
    ("3", "con", "ÚLTIMO", "7.07.01", "Depreciação", -3.0),
    ("3", "con", "ÚLTIMO", "7.07.01", "Depreciação", -4.0),
    ("4", "con", "ÚLTIMO", "7.04.01", "Depreciação", -5.0),  # colunas diferentes: não é repetição
    ("4", "con", "PENÚLTIMO", "7.04.01", "Depreciação", -5.0),
    ("5", "con", "ÚLTIMO", "7.04.01", "Outras retenções", -1.0),  # sem "deprecia": o v2 não lê
    ("5", "con", "ÚLTIMO", "7.04.01", "Outras retenções", -2.0),
    ("5", "con", "ÚLTIMO", "7.05.01", "Depreciação", -1.0),
    ("6", "con", "ÚLTIMO", "7.04.01", "Depreciação", -1.0),  # tipos diferentes: não é repetição
    ("6", "ind", "ÚLTIMO", "7.04.01", "Depreciação", -2.0),
)


def test_a_dva_do_v2_fica_com_a_primeira_linha_da_conta_repetida() -> None:
    d = dva.depreciacao(LINHAS_DVA).set_index(["cd_cvm", "tipo"])
    assert d.loc[("2", "con"), "depreciacao_dva_t"] == 10.0  # nem a soma (22), nem a última (12), nem erro
    assert d.loc[("1", "con"), "depreciacao_dva_t"] == 10.0  # nem a soma (20)
    trocada = dva.depreciacao(LINHAS_DVA.iloc[[3, 2]]).set_index(["cd_cvm", "tipo"])
    assert trocada.loc[("2", "con"), "depreciacao_dva_t"] == 12.0  # com a ordem do arquivo trocada, vale a outra


def test_contagem_do_br14() -> None:
    assert a.contar_br14(LINHAS_DVA) == {
        "empresas_anos_com_a_dva_lida": 6,
        "com_repeticao_so_de_valores_iguais": 1,
        "com_repeticao_de_valores_diferentes": 2,
        "com_valores_diferentes_na_conta_escolhida": 1,
    }
    assert a.contar_br14(LINHAS_DVA.iloc[:0]) == dict.fromkeys(a.contar_br14(LINHAS_DVA), 0)


def _contas(*linhas: tuple[str, str, str, float]) -> pd.DataFrame:
    """(demonstracao, ordem, cd_conta, valor) de uma empresa-ano, na ordem em que `cvm.Fontes` junta os arquivos."""
    return pd.DataFrame(
        [{"cd_cvm": "1", "dt_refer": DT, "versao": 1, "tipo": "con", "demonstracao": dem, "ordem": o, "cd_conta": c,
          "ds_conta": "x", "valor": v} for dem, o, c, v in linhas]  # fmt: skip
    )


def test_as_duas_dfcs_o_comparativo_fica_com_a_primeira_e_o_benford_conta_as_duas() -> None:
    contas = _contas(("DFC_MI", "ÚLTIMO", "6.01", 100.0), ("DFC_MD", "ÚLTIMO", "6.01", 200.0))
    c = comparativo._coluna(contas, "ÚLTIMO")
    assert c.loc[("DFC", "6.01"), "valor"] == 100.0  # a primeira linha (a DFC_MI, lida antes); nem soma, nem erro
    assert benford.contagens(contas).n_numeros_benford.tolist() == [2]  # os números das duas DFCs entram


def test_contagem_do_br15() -> None:
    contas = {
        ("1", DT, "con"): _contas(("DFC_MI", "ÚLTIMO", "6.01", 1.0), ("DFC_MD", "ÚLTIMO", "6.01", 1.0)),
        ("2", DT, "con"): _contas(("DFC_MI", "ÚLTIMO", "6.01", 1.0)),
        ("3", DT, "ind"): _contas(("DFC_MI", "ÚLTIMO", "6.01", 1.0), ("DFC_MD", "ÚLTIMO", "6.02", 1.0)),
    }
    assert a.contar_br15(contas) == {"empresas_anos_com_as_duas_dfcs": 2, "com_a_mesma_conta_nas_duas": 1}


def test_so_versoes_entregues_ate_a_data_maxima_como_no_armazem() -> None:
    indice = pd.DataFrame(
        [{"cd_cvm": "1", "DT_REFER": DT, "versao": 1, "dt_receb": date(2024, 12, 31)},
         {"cd_cvm": "2", "DT_REFER": DT, "versao": 1, "dt_receb": date(2025, 1, 2)}]  # fmt: skip
    )
    validas = a.entregues_ate(indice)
    assert validas == {("1", DT, 1)}
    assert a._dentro([("1", DT, 1), ("2", DT, 1), ("3", DT, 1)], validas, indice) == [True, False, True]


def test_mascara() -> None:
    assert [a.mascara(n) for n in (0, 1, 4, 5)] == [0, "menos de 5", "menos de 5", 5]


def test_json_da_contagem_so_com_agregados_e_dentro_do_lacre() -> None:
    c = json.loads(a.SAIDA.read_text(encoding="utf-8"))
    assert c["data_maxima_das_versoes"] == "2024-12-31"
    anos = {(x["exercicio"], x["fonte"]) for x in c["linhas"]}
    assert anos == {
        *((y, "bytes_do_lacre_br03") for y in range(2010, 2022)),
        *((y, f) for y in (2022, 2023) for f in ("copias_de_23_11_2026", "copias_de_08_12_2026")),
    }
    texto = a.SAIDA.read_text(encoding="utf-8")
    assert "fraud" not in texto.lower()

    def chaves(o: object) -> list[str]:
        if isinstance(o, dict):
            return [*o, *(k for v in o.values() for k in chaves(v))]
        return [k for v in o for k in chaves(v)] if isinstance(o, list) else []

    assert not [k for k in chaves(c) if re.search("cd_cvm|cnpj|denom|nome|cd_conta", k.lower())]  # nenhum identificador
    for x in c["linhas"]:
        for v in [*x["br14"].values(), *x["br15"].values()]:
            assert v == "menos de 5" or v == 0 or v >= 5  # nenhuma contagem de 1 a 4 aparece


def test_conferencia_do_br15_no_armazem(tmp_path: Path) -> None:
    def linha(cd: str, origem: str, dem: str, conta: str | None, versao: int = 1) -> dict[str, object]:
        return {"cd_cvm": cd, "dt_refer": DT, "versao": versao, "tipo": "con", "demonstracao": dem, "cd_conta": conta,
                "exercicio": 2020, "origem": origem}  # fmt: skip

    pd.DataFrame(
        [linha("1", "dados_abertos", "DFC_MI", "6.01"), linha("1", "dados_abertos", "DFC_MD", "6.01"),  # mesma conta
         linha("2", "dados_abertos", "DFC_MI", "6.01"), linha("2", "dados_abertos", "DFC_MD", "6.02"),  # as duas
         linha("3", "dados_abertos", "DFC_MI", "6.01"), linha("3", "dados_abertos", "DFC_MD", "6.01", versao=2),
         linha("4", "dados_abertos", "BPA", "1"), linha("5", "enet", "DFC", "6.01"),
         linha("6", "so_metadados", "DFC_MI", None), linha("6", "so_metadados", "DFC_MD", None)]  # fmt: skip
    ).to_parquet(tmp_path / "contas.parquet")
    c = a.conferencia_no_armazem(tmp_path)
    campos = ("empresas_anos_com_dfc", "empresas_anos_com_as_duas_dfcs", "com_a_mesma_conta_nas_duas")
    # versões diferentes não contam; as versões só com metadados não têm contas
    assert c["por_origem"] == {"dados_abertos": dict(zip(campos, (3, 2, 1))), "enet": dict(zip(campos, (1, 0, 0)))}
    assert c["exercicios"] == [2020, 2020] and len(c["sha256"]) == 64


@pytest.mark.parametrize("idioma", ["pt", "en"])
def test_numeros_do_registro_de_achados_iguais_ao_json(idioma: str) -> None:
    c = json.loads(a.SAIDA.read_text(encoding="utf-8"))
    texto = REGISTROS[idioma].read_text(encoding="utf-8")
    secao = texto[texto.index("### BR-14 ") : texto.index("### BR-06 ")]
    assert [x for x in secao.splitlines() if re.match(r"\| 20\d\d \|", x)] == a.linhas_da_tabela_br14(c, idioma)
    # BR-14: o que o texto diz do resultado
    br14 = {x["exercicio"]: x["br14"] for x in c["linhas"]}
    assert all(x["br14"]["com_repeticao_de_valores_diferentes"] == 0 for x in c["linhas"])
    assert all(x["br14"]["com_valores_diferentes_na_conta_escolhida"] == 0 for x in c["linhas"])
    iguais = {ano: b["com_repeticao_so_de_valores_iguais"] for ano, b in br14.items()}
    assert min(ano for ano, v in iguais.items() if v != 0) == 2021 and iguais[2021] == "menos de 5"
    assert isinstance(iguais[2022], int) and isinstance(iguais[2023], int) and 5 <= iguais[2022] < iguais[2023]
    # BR-15: nenhuma empresa-ano com as duas DFCs, em cada exercício e cópia e no armazém
    assert all(v == 0 for x in c["linhas"] for v in x["br15"].values())
    po = c["br15_no_armazem"]["por_origem"]
    assert set(po) == {"dados_abertos", "enet"} and c["br15_no_armazem"]["exercicios"] == [2010, 2023]
    assert all(x["empresas_anos_com_as_duas_dfcs"] == 0 == x["com_a_mesma_conta_nas_duas"] for x in po.values())
    n1, n2 = (a.celula(po[o]["empresas_anos_com_dfc"], idioma) for o in ("dados_abertos", "enet"))
    frase = {
        "pt": f"das {n1} empresa-anos com DFC nos dados abertos e das {n2} com DFC do ENET, nenhuma tem as duas DFCs",
        "en": f"of the {n1} company-years with a DFC in the open data and the {n2} with an ENET DFC, none has both",
    }
    assert frase[idioma] in secao
