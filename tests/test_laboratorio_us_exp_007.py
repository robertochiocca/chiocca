"""O experimento US-EXP-007 do laboratório (a linha de base no estilo Bao, um logit nos itens brutos; ficha aprovada
por Roberto em 07/12/2026 com o ajuste da escolha da penalidade), com dados sintéticos: os itens com o sinal do XBRL e
as preferências de tags, o csho em ações, o log com sinal e os ausentes, a padronização, o logit com L2 contra o sem
penalidade e as condições de ótimo, as dobras por companhia, a escolha de λ com o empate, a regra da janela do treino,
o NDCG do sorteio, a avaliação de ponta a ponta e o documento em PT e EN."""

from __future__ import annotations

import json
import math
from typing import Any

import numpy as np
import pandas as pd
import pytest

from chiocca.laboratorio import registro, saida
from chiocca.laboratorio.eua import us_exp_005 as e5
from chiocca.laboratorio.eua import us_exp_007 as e
from tests.test_laboratorio_us_exp_005 import _base
from tests.test_v2_docs import numeros

T = "20201231"


def _vm(**extra: float) -> dict[tuple[str, str, str], float]:
    v = {
        ("Assets", T, "0"): 1000.0,
        ("AssetsCurrent", T, "0"): 400.0,
        ("AccountsPayableCurrent", T, "0"): 60.0,
        ("StockholdersEquity", T, "0"): 500.0,
        ("CostOfRevenue", T, "4"): 300.0,
        ("DebtCurrent", T, "0"): 30.0,
        ("LongTermDebtNoncurrent", T, "0"): 200.0,
        ("DepreciationDepletionAndAmortization", T, "4"): 25.0,
        ("LiabilitiesCurrent", T, "0"): 150.0,
        ("Liabilities", T, "0"): 500.0,
        ("NetIncomeLoss", T, "4"): 50.0,
        ("AccountsReceivableNetCurrent", T, "0"): 80.0,
        ("Revenues", T, "4"): 900.0,
        ("InterestExpense", T, "4"): 20.0,
    }
    return v | {(k, T, "4" if k.startswith("IncomeLoss") else "0"): x for k, x in extra.items()}


def test_itens_com_o_sinal_do_xbrl_e_as_preferencias_de_tags() -> None:
    vn = {
        ("CashAndCashEquivalentsAtCarryingValue", T, "0"): 70.0,
        ("MarketableSecuritiesCurrent", T, "0"): 5.0,
        ("IncomeTaxExpenseBenefit", T, "4"): -3.0,
        ("ProceedsFromIssuanceOfCommonStock", T, "4"): 12.0,
        ("InventoryNet", T, "4"): 99.0,  # saldo com qtrs 4 não conta
    }
    va = {(e.ACOES, T, "0"): 1e6}
    x = e.itens(_vm(), vn, va, T)
    assert list(x) == list(e.ITENS) and len(e.ITENS) == 27
    assert (x["cogs"], x["xint"]) == (300.0, 20.0)  # o mapa guarda negativo; voltam ao sinal do XBRL
    assert (x["at"], x["act"], x["ap"], x["ceq"], x["dlc"], x["dltt"]) == (1000.0, 400.0, 60.0, 500.0, 30.0, 200.0)
    assert (x["dp"], x["lct"], x["lt"], x["ni"], x["rect"], x["sale"]) == (25.0, 150.0, 500.0, 50.0, 80.0, 900.0)
    assert (x["che"], x["ivst"], x["txt"], x["sstk"], x["csho"]) == (70.0, 5.0, -3.0, 12.0, 1e6)
    assert x["ib"] == 50.0  # sem continuadas e sem descontinuadas: o lucro líquido
    assert all(x[k] is None for k in ("invt", "ivao", "ppegt", "pstk", "re", "txp", "dltis"))
    vn[("CashCashEquivalentsAndShortTermInvestments", T, "0")] = 75.0
    vn[("ShortTermInvestments", T, "0")] = 6.0
    x = e.itens(_vm(), vn, va, T)
    assert (x["che"], x["ivst"]) == (75.0, 6.0)  # a primeira tag da preferência
    assert e.itens(_vm(IncomeLossFromContinuingOperations=45.0), vn, va, T)["ib"] == 45.0
    assert e.itens(_vm(IncomeLossFromDiscontinuedOperationsNetOfTax=-5.0), vn, va, T)["ib"] is None
    assert e.itens(_vm(), vn, va, None) == dict.fromkeys(e.ITENS)


def test_csho_so_em_acoes_e_da_propria_companhia() -> None:
    linhas = [
        ("a1", e.ACOES, "us-gaap/2020", T, "0", "USD", "", "", "5"),
        ("a1", e.ACOES, "us-gaap/2020", T, "0", "shares", "", "", "1000"),
        ("a1", e.ACOES, "us-gaap/2020", "20191231", "0", "shares", "Classe=A", "", "7"),
        ("a2", e.ACOES, "dei/2020", T, "0", "shares", "", "", "8"),
    ]
    num = pd.DataFrame(linhas, columns=["adsh", "tag", "version", "ddate", "qtrs", "uom", "segments", "coreg", "value"])
    assert e.valores_em_acoes(num) == {"a1": {(e.ACOES, T, "0"): 1000.0}}


def test_log_com_sinal_matriz_e_padronizacao() -> None:
    assert np.allclose(e.log_com_sinal(np.array([0.0, 1000.0, -1000.0])), [0.0, math.log(2), -math.log(2)])
    v = np.full((3, 27), 2000.0)
    v[0, 4], v[1, :] = np.nan, np.nan
    x = e.matriz(v)
    assert x.shape == (3, 54) and x[0, 4] == 0.0 and x[0, 27 + 4] == 1.0 and x[2, 27 + 4] == 0.0
    assert np.allclose(x[2, :27], math.log(3)) and (x[1, :27] == 0).all() and (x[1, 27:] == 1).all()
    media, desvio = e.padronizacao(x)
    constante = e.constantes(x)
    assert not constante.any()  # a linha 1 ausente em todos os itens não deixa nenhuma coluna constante
    z = np.column_stack([np.ones(4), np.arange(4.0)])
    m, d = e.padronizacao(z)
    assert list(e.constantes(z)) == [True, False] and d[0] == 1.0 and math.isclose(d[1], np.arange(4.0).std())
    assert np.allclose(((z - m) / d)[:, 0], 0.0) and media.shape == desvio.shape == (54,)


def _dados(n: int = 3000, semente: int = 1) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(semente)
    x = rng.normal(size=(n, 3))
    y = rng.uniform(size=n) < 1 / (1 + np.exp(-(-2.0 + x @ np.array([0.8, -0.5, 0.0]))))
    return x, y


def test_logit_l2_contra_o_sem_penalidade_e_as_condicoes_de_otimo() -> None:
    x, y = _dados()
    quase_sem = e.logit_l2(x, y, 1e-9)
    referencia = e5.logistica(np.column_stack([np.ones(len(x)), x]), y.astype(float), np.arange(len(x)))["beta"]
    assert quase_sem["convergiu"] and np.allclose(quase_sem["beta"], referencia, atol=1e-6)
    for lam in (0.5, 50.0):
        b = e.logit_l2(x, y, lam)["beta"]
        p = 1 / (1 + np.exp(-(b[0] + x @ b[1:])))
        assert abs(np.sum(y - p)) < 1e-8  # o intercepto sem penalidade
        assert np.allclose(x.T @ (y - p), lam * b[1:], atol=1e-8)  # gradiente zero com a penalidade
    forte = e.logit_l2(x, y, 1e9)["beta"]
    assert np.allclose(forte[1:], 0.0, atol=1e-5) and math.isclose(
        forte[0], math.log(y.mean() / (1 - y.mean())), rel_tol=1e-6
    )
    eta = forte[0] + x @ forte[1:]
    pr = 1 / (1 + np.exp(-eta))
    assert math.isclose(e.perda(eta, y), -np.sum(y * np.log(pr) + (1 - y) * np.log(1 - pr)), rel_tol=1e-12)


def test_dobras_por_companhia_com_a_semente() -> None:
    cd = np.repeat(np.arange(101, 154), 3)
    d = e.dobras(cd, 20270430)
    assert all(len(set(d[cd == c])) == 1 for c in set(cd.tolist()))
    por_dobra = np.bincount(d[::3], minlength=5)
    assert por_dobra.max() - por_dobra.min() <= 1 and set(d.tolist()) == set(range(5))
    assert np.array_equal(d, e.dobras(cd[::-1], 20270430)[::-1])  # não depende da ordem das linhas
    assert not np.array_equal(d, e.dobras(cd, 1))


def test_escolha_de_lambda_pela_menor_perda_com_empate_no_maior() -> None:
    assert e.escolhe_lambda({0.01: 0.30, 0.1: 0.25, 1.0: 0.26}) == 0.1
    assert e.escolhe_lambda({0.01: 0.2, 0.1: 0.19, 1.0: 0.19, 10.0: 0.21}) == 1.0
    assert e.escolhe_lambda({0.1: 0.19, 1.0: 0.19 * (1 + 1e-13), 10.0: 0.19 * (1 + 1e-9)}) == 1.0


def test_treino_so_com_a_janela_fechada_antes_da_medida() -> None:
    s = pd.DataFrame(
        {
            "exercicio": [2011, 2016, 2016, 2017, 2018],
            "data_corte": ["2012-04-30", "2017-04-30", "2017-06-30", "2018-04-30", "2019-04-30"],
        }
    )
    assert list(e.treino(s)) == [True, True, False, False, False]  # a de corte em 30/06/2017 fecha em 30/06/2018


def test_ndcg_do_sorteio() -> None:
    assert math.isclose(e.ndcg_do_sorteio(1000, 50, 0.01), 0.05)  # positivas ≥ k: a taxa
    d = 1 / np.log2(np.arange(2, 32))
    assert math.isclose(e.ndcg_do_sorteio(1000, 5, 0.03), 0.005 * d.sum() / d[:5].sum())
    assert math.isnan(e.ndcg_do_sorteio(1000, 0, 0.01))
    rng = np.random.default_rng(3)
    rel = np.zeros(1000)
    rel[:5] = 1
    sim = np.mean([e.secundaria.ranking(rng.permutation(rel), 0.03)["ndcg"] for _ in range(4000)])
    assert abs(sim - e.ndcg_do_sorteio(1000, 5, 0.03)) < 0.003


def _avaliacao(r: int = 30) -> tuple[pd.DataFrame, dict[str, Any], np.ndarray]:
    s = e5.universo(_base(n_por_ano=80)).assign(linha=lambda d: d.index)
    rng = np.random.default_rng(5)
    n = len(s)
    valores = rng.lognormal(10, 2, size=(n, 27)) * rng.choice([1.0, -1.0], p=[0.9, 0.1], size=(n, 27))
    valores[:, 0] *= np.exp(2 * s.positiva.to_numpy(float))  # um item ligado ao desfecho
    valores[rng.uniform(size=(n, 27)) < 0.15] = np.nan
    valores[:, 2] = np.abs(valores[:, 2])
    valores[:, 2][np.isnan(valores[:, 2])] = 1.0  # o at sem ausentes: o indicador fica constante
    r2a_z2 = np.column_stack([rng.normal(0, 0.05, n), rng.normal(2, 1, n)])
    m_d = np.where(rng.uniform(size=n) < 0.7, rng.normal(-1.5, 1, n), np.nan)
    hist = rng.uniform(size=n) < 0.1
    campos, eta = e.avalia(s, valores, r2a_z2, m_d, hist, r, 9)
    return s, campos, eta


def _resultado(campos: dict[str, Any]) -> dict[str, Any]:
    return {"id": e.ID, "versao_da_ficha": 1, "rotulo": dict(registro.ROTULO), "usa_desfecho": True, **campos}


def test_avaliacao_de_ponta_a_ponta_e_documento_em_pt_e_en() -> None:
    s, campos, eta = _avaliacao()
    res = _resultado(campos)
    assert saida.problemas(res) == [] and len(eta) == len(s)
    val = res["validacao"]["celulas"]
    assert [c["lambda"] for c in val] == list(e.GRADE) and all(c["convergiu"] for c in val)
    assert res["lambda_escolhido"] == e.escolhe_lambda({c["lambda"]: c["perda_media"] for c in val})
    assert res["escolha"]["fora_do_treino_pela_janela"] == 0
    assert res["modelo_final"]["colunas_constantes_no_treino"] == ["ausente_at"]
    coef = {c["item"]: c for c in res["coeficientes"]["itens"]}
    assert coef["at"]["ausencia_constante_no_treino"] and coef["at"]["ausencia"] == 0.0
    assert coef["act"]["log_com_sinal"] > 0  # o item ligado ao desfecho
    cels = {c["ordenacao"]: c for c in res["medida"]["celulas"]}
    assert list(cels) == [*e.ORDENACOES, "sorteio"]
    assert "dif_precisao_5_contra_alavancagem" not in cels["alavancagem"] and "dr_decis_z2_topo_5" in cels["logit"]
    assert all(f"ndcg_{p}%" in c for c in cels.values() for p in (1, 2, 3))
    crit = res["criterio"]
    assert crit["acrescenta"] == (
        e5._positivo(crit["dr_decis_topo_5_limite_inferior"]) and e5._positivo(crit["dif_precisao_5_limite_inferior"])
    )
    assert {c["com"] for c in res["sobreposicao"]["celulas"]} == {"c1", "r2a"}
    assert len(res["cobertura"]["celulas"]) == 14
    pt, en = e.documento(res, "pt"), e.documento(res, "en")
    assert "**exploratório, não registrado.**" in pt and "**exploratory, not registered.**" in en
    assert "nunca entra no produto" in pt and "never enters the product" in en and "fraude" not in pt
    assert numeros(pt, "pt") == numeros(en, "en")
    assert pt.count("| sim |") == 1 and en.count("| yes |") == 1  # um único λ escolhido


def test_r2a_do_006_v2_casado_pela_linha_ou_recusa() -> None:
    s = pd.DataFrame({"linha": [3, 5], "cd_cvm": [10, 11], "exercicio": [2020, 2021]})
    inter = pd.DataFrame({"linha": [5, 3, 9], "cik": [11, 10, 12], "exercicio": [2021, 2020, 2020],
                          "R2a": [0.2, 0.1, 0.3], "z2": [1.0, 2.0, 3.0]})  # fmt: skip
    assert np.allclose(e.r2a_do_006_v2(inter, s), [[0.1, 2.0], [0.2, 1.0]])
    with pytest.raises(SystemExit, match="não casa"):
        e.r2a_do_006_v2(inter.assign(cik=inter.cik + 1), s)


def test_linhas_de_base_conferidas_com_o_006_v2() -> None:
    cel = {"precisao_1%": 0.01, "precisao_5%": 0.03, "precisao_10%": 0.02}
    antiga = {"parte_b": {"medida": {"celulas": [{"ordenacao": o} | cel for o in e.NO_006_V2.values()]}}}
    nova = {"celulas": [{"ordenacao": n} | cel for n in e.NO_006_V2]}
    assert e.confere_linhas_de_base(nova, antiga) == []
    nova["celulas"][0] = nova["celulas"][0] | {"precisao_5%": 0.04}
    assert e.confere_linhas_de_base(nova, antiga) == ["a ordenação r2a refeita difere do US-EXP-006 v2 em precisao_5%"]


def test_resultado_real_com_documentos_e_relatorio_iguais_aos_gerados() -> None:
    caminho = registro.RESULTADOS / f"{e.ID}-v1.json"
    if not caminho.exists():
        pytest.skip("o US-EXP-007 ainda não rodou")
    res = json.loads(caminho.read_text(encoding="utf-8"))
    assert saida.problemas(res) == [] and res["rotulo"] == registro.ROTULO and res["usa_desfecho"] is True
    for lang, destino in e.DOCUMENTOS.items():
        assert destino.read_text(encoding="utf-8") == e.documento(res, lang)
    assert numeros(e.documento(res, "pt"), "pt") == numeros(e.documento(res, "en"), "en")
    assert e.premissas_da_leitura(res) == []
    for lang, destino in e.RELATORIOS.items():
        assert destino.read_text(encoding="utf-8") == e.relatorio(res, lang)
    pt, en = e.relatorio(res, "pt"), e.relatorio(res, "en")
    assert numeros(pt, "pt") == numeros(en, "en") and "p.p.." not in pt
    # um resultado que mudasse a leitura não gera o relatório
    res["criterio"]["acrescenta"] = True
    with pytest.raises(ValueError, match="não vale para este resultado"):
        e.relatorio(res, "pt")
