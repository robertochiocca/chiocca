"""Contagens da auditoria do estudo dos EUA depois do resultado, em dados sintéticos (o script fica fora dos registros)."""

from __future__ import annotations

import json

import pandas as pd

from chiocca.base import RAIZ
from chiocca.eua import contagens_depois as c


def _num(*linhas: tuple[str, ...]) -> pd.DataFrame:
    return pd.DataFrame(list(linhas), columns=["adsh", "tag", "version", "ddate", "qtrs", "uom", "segments", "coreg",
                                               "value"])  # fmt: skip


def test_regra_do_passivo_minoritarios_e_repetidas() -> None:
    g = "us-gaap/2022"
    num = _num(
        ("a", "Liabilities", g, "20221231", "0", "USD", "", "", "10"),
        ("b", "LiabilitiesAndStockholdersEquity", g, "20221231", "0", "USD", "", "", "100"),
        ("b", "StockholdersEquity", g, "20221231", "0", "USD", "", "", "40"),
        ("b", "MinorityInterest", g, "20221231", "0", "USD", "", "", "5"),
        ("c", "LiabilitiesAndStockholdersEquity", g, "20221231", "0", "USD", "", "", "100"),
        ("c", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest", g, "20221231", "0", "USD", "", "",
         "45"),
        ("c", "Assets", g, "20221231", "0", "USD", "", "", "100"),
        ("c", "Assets", "us-gaap/2021", "20221231", "0", "USD", "", "", "101"),  # repetida com outro valor
        ("d", "Revenues", g, "20221231", "4", "USD", "", "", "9"),
    )  # fmt: skip
    versoes = pd.DataFrame(
        {"versao": ["a", "b", "c", "d"], "periodo": ["20221231"] * 4, "data_anterior": ["20211231"] * 4}
    )
    r = c.passivo_e_repetidas(num, versoes).set_index("versao")
    assert r.regra_passivo.to_dict() == {"a": "Liabilities", "b": "diferenca_sem_minoritarios",
                                         "c": "diferenca_com_minoritarios", "d": "nao_calculavel"}  # fmt: skip
    assert r.minoritarios_em_t.to_dict() == {"a": False, "b": True, "c": False, "d": False}
    assert r.tags_repetidas.to_dict() == {"a": "", "b": "", "c": "Assets", "d": ""}
    assert r.tags_minoritarios_em_t.to_dict() == {"a": "", "b": "MinorityInterest", "c": "", "d": ""}
    t = pd.DataFrame({"versao": ["a", "b", "c", "d"], "exercicio": ["2022"] * 4, "amostra": ["nao_financeira"] * 4})
    s = c.resumo_passivo_e_repetidas(r.reset_index(), t)
    assert s["reserva_sem_minoritarios"] == 1 and s["reserva_sem_minoritarios_com_minoritarios_em_outra_tag"] == 1
    assert s["com_tag_do_mapa_repetida_com_valores_diferentes"] == 1


def test_transicao_sic_e_8k_de_varias_companhias() -> None:
    sub = pd.DataFrame({"adsh": ["1", "2", "3", "4"], "cik": ["10", "10", "20", "30"],
                        "form": ["10-K", "10-KT", "10-KT", "10-KT/A"],
                        "period": ["20221231", "20221231", "20220930", "20090630"]})  # fmt: skip
    assert c.transicao([sub]) == {"entregas_10kt": 2, "empresa_anos_com_10kt": 2, "empresa_anos_so_com_10kt": 1}
    t = pd.DataFrame({"cd_cvm": ["1", "2", "3"], "periodo": ["20221231"] * 3, "exercicio": ["2022", "2022", "2010"],
                      "amostra": ["nao_financeira", "fora_sem_receita", "nao_financeira"], "versao": ["x", "y", "z"],
                      "sic": ["", "3571", "A1"], "data_anterior": [""] * 3})  # fmt: skip
    assert c.sic_nao_numerica(t) == {"empresa_anos_com_versao": 2, "na_amostra_2011_2024": 1,
                                     "nao_financeiras_na_amostra": 1}  # fmt: skip
    linhas = [{"cik": 1, "adsh": "a1", "form": "8-K", "itens": "4.02"}, {"cik": 2, "adsh": "a1", "form": "8-K", "itens": "4.02"},
              {"cik": 3, "adsh": "a2", "form": "8-K/A", "itens": "4.02,9.01"}, {"cik": 4, "adsh": "a3", "form": "8-K", "itens": "5.02"}]  # fmt: skip
    assert c.oito_k_de_varias_companhias(linhas) == {"entregas_com_o_item": 2, "entregas_de_mais_de_um_cik": 1,
                                                    "linhas_companhia_entrega_nessas": 2}  # fmt: skip


def test_divisao_dos_minoritarios_por_tag() -> None:
    assert set(c.MINORITARIOS_NO_PATRIMONIO) | set(c.MINORITARIOS_TEMPORARIOS) == set(c.TAGS_MINORITARIOS)
    assert not set(c.MINORITARIOS_NO_PATRIMONIO) & set(c.MINORITARIOS_TEMPORARIOS)
    assert all(t.startswith("Redeemable") for t in c.MINORITARIOS_TEMPORARIOS)
    r = pd.DataFrame({"versao": ["a", "b", "c", "d", "e"],
                      "regra_passivo": ["diferenca_sem_minoritarios"] * 3 + ["Liabilities", "diferenca_sem_minoritarios"],
                      "minoritarios_em_t": [True, True, True, True, False],
                      "tags_minoritarios_em_t": ["MinorityInterest", "RedeemableNoncontrollingInterestEquityCarryingAmount",
                                                 "MinorityInterest;RedeemableNoncontrollingInterestEquityCarryingAmount",
                                                 "MinorityInterest", ""]})  # fmt: skip
    t = pd.DataFrame({"versao": list("abcde"), "exercicio": ["2015"] * 5, "amostra": ["nao_financeira"] * 5})
    d = c.divisao_minoritarios(r, t)
    assert d["reserva_com_minoritarios_em_outra_tag"] == 3
    assert d["com_minoritario_no_patrimonio_liquido"] == 2 and d["so_patrimonio_temporario"] == 1
    assert (
        d["por_tag"]["MinorityInterest"] == 2
        and d["por_tag"]["RedeemableNoncontrollingInterestEquityCarryingAmount"] == 2
    )


def test_composicao_do_v1_e_brasil() -> None:
    t = pd.DataFrame({"amostra": ["nao_financeira"] * 6 + ["financeira"], "exercicio": [2011, 2012, 2013, 2014, 2015, 2010, 2016],
                      "mscore": [-1.0, -2.5, None, None, None, -1.0, -1.0],
                      "LVGI_motivo": [None, None, "conta_ausente:emprestimos_lp", None, "conta_ausente:emprestimos_lp", None, None],
                      "SGAI_motivo": [None, None, None, "conta_ausente:despesas_vendas", None, None, None],
                      "alerta_mscore": ["True", "False", None, None, None, "True", "True"],
                      "alerta_dpo": ["True", "False", "True", "False", None, "True", "True"],
                      "alerta_juro": ["False", "True", "False", "False", None, "True", "True"],
                      "avaliada": [True, True, True, True, False, True, True], "em_alerta": [True, True, True, False, False, True, True]})  # fmt: skip
    assert c.composicao_do_v1(t) == {"nao_financeiras": 5, "mscore_calculavel": 2, "sem_emprestimos_lp": 2,
                                     "sem_despesas_vendas": 1, "mscore_acima_de_menos_1_78": 1, "avaliadas_v1": 4,
                                     "em_alerta_v1": 3, "so_dpo": 1, "so_juro": 1, "so_mscore": 0, "mais_de_um": 1,
                                     "sem_regra": 0}  # fmt: skip
    br = c.cobertura_brasil()
    assert br == {"nao_financeiras": 6938, "mscore_calculavel": 5390}  # docs/motor-v2-descricoes.md


def test_fora_dos_registros_e_sem_desfecho() -> None:
    registro = json.loads((RAIZ / "docs" / "eua_codigo_congelado.json").read_text(encoding="utf-8"))
    assert "chiocca/eua/contagens_depois.py" not in registro["codigo"]
    assert "positiva" not in c.COLUNAS_TABELA and not any("alerta" in x for x in c.COLUNAS_TABELA)
    assert "positiva" not in c.COLUNAS_V1
