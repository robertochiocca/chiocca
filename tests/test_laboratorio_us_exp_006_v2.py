"""O experimento US-EXP-006 v2 do laboratório (a avaliação do rastro do dinheiro, ficha aprovada por Roberto em
01/12/2026 com duas correções), com dados sintéticos: cada componente contra a conta à mão, o Z'' pela fórmula do
produto, as células de exercício × setor, a receita parada do R3, o R5, as candidatas e a escolha, a parte B de ponta a
ponta, as descrições e o documento em PT e EN."""

from __future__ import annotations

import math

import numpy as np
import pandas as pd
import pytest

from chiocca.laboratorio import registro, saida
from chiocca.laboratorio.eua import us_exp_005 as e5
from chiocca.laboratorio.eua import us_exp_006 as v1
from chiocca.laboratorio.eua import us_exp_006_v2 as e
from tests.test_laboratorio_us_exp_005 import _base
from tests.test_v2_docs import numeros

T, T1 = "20201231", "20191231"


def _contas(**x: float | None) -> dict[str, float | None]:
    base: dict[str, float | None] = {
        k: None
        for k in ("ativo_total", "ativo_circulante", "passivo_circulante", "patrimonio_liquido", "passivo_total",
                  "fornecedores", "custo_vendas", "contas_a_receber", "receita_liquida", "imobilizado",
                  "depreciacao", "emprestimos_lp", "caixa_operacional", "lucro_liquido", "despesas_financeiras")
    }  # fmt: skip
    return base | x


def test_r2a_e_r2b_contra_a_conta_a_mao() -> None:
    c = _contas(
        ativo_total=1100.0, fornecedores=130.0, custo_vendas=-550.0, contas_a_receber=200.0, receita_liquida=1100.0
    )
    c1 = _contas(
        ativo_total=900.0, fornecedores=100.0, custo_vendas=-500.0, contas_a_receber=190.0, receita_liquida=1000.0
    )
    # R2a: [(130 − 100) − 100 × 10%] ÷ 1000 = 0,02; R2b: [190 × 10% − (200 − 190)] ÷ 1000 = 0,009
    assert math.isclose(e.r2a(c, c1) or 0, 0.02) and math.isclose(e.r2b(c, c1) or 0, 0.009)
    assert e.r2a(c, c1 | {"custo_vendas": 0.0}) is None and e.r2b(c, c1 | {"contas_a_receber": None}) is None


def test_r3_razao_historico_e_receita_parada() -> None:
    vn = {(v1.CAPEX, T, "4"): 80.0, (v1.SOFTWARE, T, "4"): 20.0}
    assert math.isclose(e.razao_r3(_contas(receita_liquida=1000.0), vn, T) or 0, 0.1)
    assert e.acima_do_historico({2017: 0.05, 2019: 0.07, 2020: 0.1}, 2020) == pytest.approx(0.04)
    assert e.acima_do_historico({2019: 0.07, 2020: 0.1}, 2020) is None  # só 1 dos 3 anteriores
    ex = np.array([2020] * 6)
    setores = np.array(["28"] * 6, dtype=object)
    cd = np.arange(6)
    g = np.array([0.01, 0.02, 0.03, 0.04, 0.05, np.nan])
    assert list(e.receita_parada(ex, setores, cd, g)) == [True, True, False, False, False, False]  # mediana 0,03


def _vn_r4(variacao_caixa: float = 50.0) -> dict[tuple[str, str, str], float]:
    return {
        ("IncreaseDecreaseInAccountsReceivable", T, "4"): 8.0,
        (v1.ESTOQUES, T, "0"): 60.0, (v1.ESTOQUES, T1, "0"): 50.0, ("IncreaseDecreaseInInventories", T, "4"): 10.0,
        ("IncreaseDecreaseInAccountsPayable", T, "4"): 5.0,
        (v1.CAPEX, T, "4"): 40.0,
        (v1.CAIXA, T, "0"): 150.0, (v1.CAIXA, T1, "0"): 100.0, (v1.VARIACAO_CAIXA[1], T, "4"): variacao_caixa,
        ("PaymentsToAcquireBusinessesNetOfCashAcquired", T, "4"): 1.0,
    }  # fmt: skip


def test_r4_resíduo_explicadores_e_situacoes() -> None:
    c = _contas(ativo_total=1000.0, contas_a_receber=110.0, fornecedores=70.0, imobilizado=230.0, depreciacao=15.0)
    c1 = _contas(ativo_total=900.0, contas_a_receber=100.0, fornecedores=60.0, imobilizado=200.0)
    # resíduos: recebíveis (10 − 8) = 2; estoques (10 − 10) = 0; fornecedores (10 − 5) = 5; imobilizado 30 − (40 − 15)
    # = 5; caixa (50 − 50) = 0; soma 12, menos o explicador 1, ÷ 1.000
    valor, situacao = e.r4(c, c1, _vn_r4(), T, T1, 366)
    assert situacao == "ok" and math.isclose(valor or 0, 0.011)
    assert e.r4(c, c1, _vn_r4(), T, T1, 300) == (None, "mudanca_de_exercicio")
    assert e.r4(c, c1, _vn_r4(5050.0), T, T1, 366) == (None, "caixa_nao_bate")  # a estrita tem piso de US$ 1 mil
    pouco = {
        k: x for k, x in _vn_r4().items() if k[0] not in (v1.ESTOQUES, "IncreaseDecreaseInAccountsPayable", v1.CAPEX)
    }
    assert e.r4(c, c1, pouco, T, T1, 366) == (None, "contas_insuficientes")  # só recebíveis e caixa


def test_r6_z2_e_r1() -> None:
    orig = _contas(ativo_total=1000.0, receita_liquida=500.0, lucro_liquido=50.0, fornecedores=80.0, imobilizado=300.0)
    seg = orig | {"receita_liquida": 480.0, "imobilizado": 310.0}
    assert math.isclose(e.r6(orig, seg) or 0, 0.03)  # (20 + 10) ÷ 1.000
    assert e.r6(orig | {"imobilizado": None}, seg) is None  # 4 contas comuns
    c = _contas(ativo_total=1000.0, ativo_circulante=400.0, passivo_circulante=250.0, patrimonio_liquido=300.0,
                passivo_total=700.0, lucro_liquido=40.0, despesas_financeiras=-10.0)  # fmt: skip
    vn = {(e.RETIDOS, T, "0"): 200.0, (e.IMPOSTO, T, "4"): 15.0}
    x = {"X1": 0.15, "X2": 0.2, "X3": 0.065, "X4": 300 / 700}  # EBIT = 40 + 10 + 15
    assert math.isclose(e.z2(c, vn, T) or 0, sum(e.COEF_Z2[k] * x[k] for k in x))
    assert math.isclose(
        e.z2(c, vn | {(e.EBIT, T, "4"): 100.0}, T) or 0, sum(e.COEF_Z2[k] * (x | {"X3": 0.1})[k] for k in x)
    )
    assert e.z2(c, {}, T) is None
    co = _contas(caixa_operacional=100.0)
    fluxos = {(v1.CAPEX, T, "4"): 60.0, ("PaymentsOfDividends", T, "4"): 40.0, (e.EMISSAO, T, "4"): 25.0}
    partes = e.r1(co, fluxos, T)
    assert partes is not None and math.isclose(partes["fonte_caixa_operacional"], 0.8)
    assert math.isclose(sum(x for k, x in partes.items() if k.startswith("uso_")), 1.0)
    assert e.r1(co, {(v1.CAPEX, T, "4"): 60.0}, T) is None  # sem linha de financiamento


def test_trimestres_do_r5() -> None:
    indice = pd.DataFrame({"adsh": ["a", "b", "c"], "cik": ["7"] * 3, "period": ["20200331", "20200630", "20200930"],
                           "fp": ["Q1", "Q2", "Q3"], "fim_do_exercicio": ["20201231"] * 3})  # fmt: skip
    num = pd.DataFrame(
        {
            "adsh": ["a", "b", "c", "a", "b", "c"],
            "tag": ["Revenues"] * 3 + [v1.CAIXA] * 3,
            "ddate": ["20200331", "20200630", "20200930"] * 2,
            "qtrs": ["1", "1", "1", "0", "0", "0"],
            "value": [100.0, 110.0, 120.0, 50.0, 60.0, 70.0],
        }
    )
    q = e.trimestres(indice, num)[("7", "20201231")]
    assert q["receita_ate_q3"] == 330.0 and q["caixa_trimestres"] == [50.0, 60.0, 70.0]
    assert math.isclose(e.peso_do_q4(500.0, 330.0) or 0, 0.34)
    assert math.isclose(e.caixa_no_fechamento(100.0, [50.0, 60.0, 70.0], 1000.0) or 0, 0.04)
    assert e.caixa_no_fechamento(100.0, [50.0, None, 70.0], 1000.0) is None
    assert e._do_exercicio({("7", "20201231"): q}, "7", "20210102") is q  # 52/53 semanas
    # como no num.txt, os valores chegam como texto, e um vazio vira ausente (a primeira execução parou nisso)
    texto = num.assign(value=["100", "110", "", "50", "60", ""])
    qt = e.trimestres(indice, texto)[("7", "20201231")]
    assert qt["receita_ate_q3"] is None and qt["caixa_trimestres"] == [50.0, 60.0, None]


def test_celulas_decis_e_percentis_dentro_de_exercicio_e_setor() -> None:
    ex = np.array([2020] * 8 + [2021] * 4)
    setores = np.array(["28"] * 6 + ["73"] * 2 + ["28"] * 4, dtype=object)
    cd = np.array([1, 2, 3, 4, 5, 6, 7, 8, 1, 2, 3, 4])
    tem = np.ones(12, dtype=bool)
    cel = e.celulas(ex, setores, cd, tem)
    assert cel[0] == "2020|28" and cel[6] == "2020|outros" and cel[8] == "2021|outros"  # 4 companhias em 2021
    s = _base(n_por_ano=30)
    s = e5.universo(s)
    so_ano = np.array([f"{x}|todos" for x in s.exercicio], dtype=object)
    v = s.TATA.to_numpy(float)
    assert (e.decis_na_celula(so_ano, v) == e5.decis(s, "TATA")).all()
    assert np.allclose(e.percentis_na_celula(so_ano, v), e5.percentis(s, "TATA"))


def _valores_sinteticos(s: pd.DataFrame) -> dict[str, np.ndarray]:
    rng = np.random.default_rng(3)
    n = len(s)
    v = {k: rng.normal(size=n) for k in ("R2a", "R2b", "R3_bruto", "R4", "R5_i", "R5_ii", "R6", "z2")}
    v["crescimento_receita"] = rng.normal(0.05, 0.1, n)
    v["R5_ii"][::3] = np.nan
    v["R6"][::7] = np.nan
    return v


def test_sinais_r3_so_com_receita_parada_e_r5_pelo_maior_percentil() -> None:
    s = e5.universo(_base(n_por_ano=30)).assign(sic=2834.0)
    v = _valores_sinteticos(s)
    sn = e.sinais(s, v)
    um_setor = np.array(["28"] * len(s), dtype=object)
    parada = e.receita_parada(s.exercicio.to_numpy(int), um_setor, s.cd_cvm.to_numpy(int), v["crescimento_receita"])
    assert np.isnan(sn["R3"]["valor"][~parada]).all() and not sn["R3"]["alerta"][~parada].any()
    sem_ii = np.isnan(v["R5_ii"])
    pct_i = e.percentis_na_celula(e.celulas(s.exercicio.to_numpy(int), np.array(["28"] * len(s), dtype=object),
                                            s.cd_cvm.to_numpy(int), np.ones(len(s), bool)), v["R5_i"])  # fmt: skip
    assert np.allclose(sn["R5"]["valor"][sem_ii], pct_i[sem_ii])
    for n in e.SINAIS:
        assert sn[n]["alerta"].sum() > 0


def test_candidatas_e_escolha_com_desempates() -> None:
    sn = {n: {"valor": np.array([1.0, 2.0, np.nan]), "percentil": np.array([50.0, 100.0, np.nan]),
              "alerta": np.array([False, True, False])} for n in ("R2a", "R4")}  # fmt: skip
    c = e.candidatas(sn, ["R2a", "R4"])
    assert set(c) == {"R2a", "R4", "contagem", "maior_percentil"}
    assert np.isnan(c["contagem"]["valor"][2]) and c["contagem"]["valor"][1] == 2 * 1000 + 100
    assert set(e.candidatas(sn, ["R4"])) == {"R4"}
    assert (
        e.escolhe({"contagem": (0.1, 2), "R4": (0.1, 1), "R2a": (0.1, 1)}) == "R2a"
    )  # menos componentes, depois o nome
    assert e.escolhe({"contagem": (0.2, 2), "R4": (0.1, 1)}) == "contagem" and e.escolhe({}) is None


def _resultado() -> dict[str, object]:
    s = e8_universo()
    v = _valores_sinteticos(s)
    sn = e.sinais(s, v)
    dec = e5.decis(s, "alavancagem")
    dec_z = e5.decis(s.assign(z2=v["z2"]), "z2")
    hist = np.zeros(len(s), dtype=bool)
    hist[::11] = True
    alertas = {n: sn[n]["alerta"] for n in e.SINAIS} | {"v1": s.em_alerta.to_numpy(bool)}
    a = e5.parte_a(s, dec, alertas, 20, 1)
    az = e5.parte_a(s, dec_z, alertas, 20, 1)
    b = e.parte_b(s, dec, dec_z, sn, hist, s.TATA.to_numpy(float), v["z2"], 20, 1)
    situacao = np.array(["ok", "caixa_nao_bate", "caixa_falta"] * (len(s) // 3) + ["ok"] * (len(s) % 3), dtype=object)
    partes = pd.DataFrame({"fonte_caixa_operacional": np.full(len(s), 0.7), "uso_imobilizado": np.full(len(s), 0.5)})
    return {
        "id": e.ID,
        "versao_da_ficha": 2,
        "rotulo": dict(registro.ROTULO),
        "usa_desfecho": True,
        "universo": {"empresa_anos": len(s), "companhias": int(s.cd_cvm.nunique()), "positivas": int(s.positiva.sum())},
        "cobertura": e.cobertura(s, sn, v["R5_ii"]),
        "parte_a": {
            "alavancagem": a["regras_e_sinais"],
            "z2": {"celulas": [{k: c[k] for k in ("regra", "companhias", "dr_decis", "dr_decis_limite_inferior",
                                                  "decis_fora")} for c in az["regras_e_sinais"]["celulas"]],
                   "celulas_em_outros": 0, "celulas_suprimidas": 0},  # fmt: skip
            "z2_calculavel": len(s),
        },
        "parte_b": b,
        "excluidas_pelo_caixa": e.excluidas_pelo_caixa(s, situacao),
        "r1": e.descricao_r1(s, partes),
        "situacao_r4": {k: int((situacao == k).sum()) for k in sorted(set(situacao.tolist()))},
    }


def e8_universo() -> pd.DataFrame:
    return e5.universo(_base(n_por_ano=40)).assign(sic=np.tile([2834.0, 7372.0], 280))


def test_parte_b_descricoes_e_documento_em_pt_e_en() -> None:
    res = _resultado()
    assert saida.problemas(res) == []
    b = res["parte_b"]
    assert [c["componente"] for c in b["passo_1"]["celulas"]] == list(e.SINAIS)  # type: ignore[index]
    ordens = {c["ordenacao"] for c in b["medida"]["celulas"]}  # type: ignore[index]
    assert {"v1", "c1", "d", "alavancagem", "historico_402", "sorteio"} <= ordens
    pt, en = e.documento(res, "pt"), e.documento(res, "en")
    assert "**exploratório, não registrado.**" in pt and "**exploratory, not registered.**" in en
    assert "exercício × setor" in pt and "fiscal year × sector" in en
    assert numeros(pt, "pt") == numeros(en, "en")


def test_variante_d_casada_pela_ordem_ou_recusa() -> None:
    t = pd.DataFrame({"cd_cvm": [1, 2, 3], "exercicio": [2020, 2020, 2021], "amostra": [e.NF, "financeira", e.NF]})
    inter = pd.DataFrame({"cik": [1, 3], "exercicio": [2020, 2021], "m_d": [-1.0, -2.5]})
    out = e.m_da_variante_d(t, inter)
    assert out[0] == -1.0 and np.isnan(out[1]) and out[2] == -2.5
    with pytest.raises(SystemExit, match="não casa"):
        e.m_da_variante_d(t, inter.iloc[::-1].reset_index(drop=True))


def test_resultado_real_com_documentos_e_relatorio_iguais_aos_gerados() -> None:
    import json

    caminho = registro.RESULTADOS / f"{e.ID}-v2.json"
    if not caminho.exists():
        pytest.skip("a avaliação do rastro ainda não rodou")
    res = json.loads(caminho.read_text(encoding="utf-8"))
    assert saida.problemas(res) == [] and res["rotulo"] == registro.ROTULO and res["usa_desfecho"] is True
    for lang, destino in e.DOCUMENTOS.items():
        assert destino.read_text(encoding="utf-8") == e.documento(res, lang)
    assert e.premissas_da_leitura(res) == []
    for lang, destino in e.RELATORIOS.items():
        assert destino.read_text(encoding="utf-8") == e.relatorio(res, lang)
    pt, en = e.relatorio(res, "pt"), e.relatorio(res, "en")
    assert numeros(pt, "pt") == numeros(en, "en") and "p.p.." not in pt
    assert numeros(e.documento(res, "pt"), "pt") == numeros(e.documento(res, "en"), "en")
    # um resultado que mudasse a leitura não gera o relatório
    res["parte_b"]["criterio"]["acrescenta"] = True
    with pytest.raises(ValueError, match="não vale para este resultado"):
        e.relatorio(res, "pt")
