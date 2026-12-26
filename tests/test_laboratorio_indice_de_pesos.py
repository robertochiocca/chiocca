"""O índice de pesos aprendidos (BR-EXP-008): os seis ingredientes, o tratamento, o ajuste sem peso negativo, as dobras,
a escolha e a porta, só com dados inventados."""

from __future__ import annotations

import itertools
import math
from fractions import Fraction
from typing import Any

import numpy as np
import pytest

from chiocca.laboratorio.brasil import br_exp_003 as e3
from chiocca.laboratorio.brasil import indice_de_pesos as ip

CONTAS = (
    "ativo_total",
    "caixa_equivalentes",
    "aplicacoes_financeiras",
    "contas_a_receber",
    "estoques",
    "fornecedores",
    "emprestimos_cp",
    "emprestimos_lp",
    "receita_liquida",
    "custo_vendas",
    "receitas_financeiras",
    "despesas_financeiras",
    "lucro_liquido",
    "caixa_operacional",
)


def _contas(**x: float | None) -> dict[str, float | None]:
    base: dict[str, float | None] = dict.fromkeys(CONTAS, 0.0)
    base.update(ativo_total=1000.0, receita_liquida=100.0, custo_vendas=-100.0)
    return {**base, **x}


# ----------------------------------------------------------------------------------------------------------------------
# Os ingredientes, contra contas feitas à mão


def test_os_seis_ingredientes_a_mao() -> None:
    """Custo e receita crescem 10%. J: 50 de despesa − 10% × 200 de dívida média = 30. F: (150 − 100) − 100 × 10% = 40.
    R: (90 − 50) − 50 × 10% = 35. Estoque bruto: (170 − 100) − 100 × 10% = 60; o ingrediente, 60 − 40 = 20. Resto do
    lucro: 80 − 10 + 40 − 35 − 60 = 15. Caixa que não rende: 10% × média de (300 e 500) − 25 = 15. Ativo médio: 1.000.
    """
    t1 = _contas(ativo_total=900.0, fornecedores=100.0, contas_a_receber=50.0, estoques=100.0, emprestimos_cp=100.0,
                 emprestimos_lp=50.0, caixa_equivalentes=200.0, aplicacoes_financeiras=100.0)  # fmt: skip
    t = _contas(ativo_total=1100.0, fornecedores=150.0, contas_a_receber=90.0, estoques=170.0, emprestimos_cp=150.0,
                emprestimos_lp=100.0, caixa_equivalentes=100.0, aplicacoes_financeiras=400.0, receita_liquida=110.0,
                custo_vendas=-110.0, receitas_financeiras=25.0, despesas_financeiras=-50.0, lucro_liquido=80.0,
                caixa_operacional=10.0)  # fmt: skip
    x = ip.ingredientes(t, t1, 0.10)
    assert x is not None
    esperado = {"juros": 30, "fornecedores": 40, "recebiveis": 35, "estoques": 20, "resto_do_lucro": 15, "caixa": 15}
    assert {k: round(1000 * v, 9) for k, v in x.items()} == esperado
    partes = e3.partes_da_d1(t, t1, 0.10)
    assert partes is not None and (partes["J"], partes["F"], partes["R"]) == (30.0, 40.0, 35.0)


def test_o_valor_negativo_conta_zero_em_cada_passo() -> None:
    """O estoque bruto negativo conta zero antes de tirar o F e no resto do lucro."""
    t1 = _contas(estoques=100.0, fornecedores=10.0)
    t = _contas(estoques=50.0, fornecedores=40.0, lucro_liquido=5.0, caixa_operacional=100.0)
    x = ip.ingredientes(t, t1, 0.10)
    assert x == {"juros": 0, "fornecedores": 0.03, "recebiveis": 0, "estoques": 0, "resto_do_lucro": 0, "caixa": 0}
    y = ip.ingredientes({**t, "lucro_liquido": 90.0}, t1, 0.10)
    assert y is not None and y["resto_do_lucro"] == pytest.approx(0.02)  # 90 − 100 + 30 − 0 − 0


def test_a_conta_que_falta_so_zera_o_ingrediente_dela() -> None:
    t1 = _contas(ativo_total=1000.0, fornecedores=100.0, contas_a_receber=50.0, estoques=100.0)
    t = _contas(fornecedores=150.0, contas_a_receber=90.0, estoques=170.0, lucro_liquido=80.0, caixa_operacional=10.0,
                despesas_financeiras=-50.0, receita_liquida=100.0)  # fmt: skip
    cheio = ip.ingredientes(t, t1, 0.10)
    assert cheio is not None
    assert ip.faltas(t, t1, 0.10) == dict.fromkeys(ip.INGREDIENTES, False)
    for conta, qual in (("estoques", "estoques"), ("contas_a_receber", "recebiveis"), ("emprestimos_lp", "juros"),
                        ("receitas_financeiras", "caixa"), ("aplicacoes_financeiras", "caixa")):  # fmt: skip
        sem = ip.ingredientes({**t, conta: None}, t1, 0.10)
        assert sem is not None and sem[qual] == 0
        assert [k for k, v in ip.faltas({**t, conta: None}, t1, 0.10).items() if v] == [qual]
    # o custo de t−1 igual a zero é divisor: some o crescimento, e com ele o F e o estoque bruto
    zerado = ip.ingredientes(t, {**t1, "custo_vendas": 0.0}, 0.10)
    assert zerado is not None and zerado["fornecedores"] == zerado["estoques"] == 0
    assert zerado["resto_do_lucro"] == pytest.approx((80 - 10 - 40) / 1000)
    assert ip.faltas(t, {**t1, "custo_vendas": 0.0}, 0.10) == {
        **dict.fromkeys(ip.INGREDIENTES, False), "fornecedores": True, "estoques": True}  # fmt: skip
    assert ip.faltas(t, t1, None) == {**dict.fromkeys(ip.INGREDIENTES, False), "juros": True, "caixa": True}


def test_sem_lucro_caixa_operacional_ou_ativo_nao_ha_valor() -> None:
    t, t1 = _contas(), _contas()
    assert ip.ingredientes(t, t1, 0.1) is not None
    for conta in ("lucro_liquido", "caixa_operacional", "ativo_total"):
        assert ip.ingredientes({**t, conta: None}, t1, 0.1) is None
    assert ip.ingredientes(t, {**t1, "ativo_total": None}, 0.1) is None
    assert ip.ingredientes({**t, "ativo_total": 0.0}, {**t1, "ativo_total": 0.0}, 0.1) is None


def test_o_setimo_item_e_o_menor_entre_caixa_e_divida() -> None:
    t = _contas(caixa_equivalentes=300.0, aplicacoes_financeiras=100.0, emprestimos_cp=50.0, emprestimos_lp=200.0)
    assert ip.setimo(t, _contas()) == pytest.approx(0.25)
    assert ip.setimo({**t, "caixa_equivalentes": 0.0}, _contas()) == pytest.approx(0.10)
    assert ip.setimo({**t, "emprestimos_cp": None}, _contas()) == 0


# ----------------------------------------------------------------------------------------------------------------------
# O tratamento


def test_o_tratamento_limita_no_percentil_99_e_divide_pelo_desvio() -> None:
    x = np.column_stack([np.arange(101.0), np.zeros(101)])
    c = ip.constantes(x)
    assert c["percentil_99"].tolist() == [99.0, 0.0]
    limitado = np.minimum(np.arange(101.0), 99.0)
    assert c["desvio"][0] == pytest.approx(limitado.std()) and c["desvio"][1] == 0
    z = ip.trata(np.array([[50.0, 0.0], [1000.0, 3.0], [math.nan, math.nan]]), c)
    assert z[0].tolist() == pytest.approx([50 / limitado.std(), 0]) and z[1].tolist() == pytest.approx(
        [99 / limitado.std(), 0]
    )
    assert np.isnan(z[2]).all()  # sem valor continua sem valor


# ----------------------------------------------------------------------------------------------------------------------
# O ajuste: contra a busca em todos os conjuntos de pesos livres


def _dados(semente: int, n: int = 900) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    rng = np.random.default_rng(semente)
    x = np.maximum(0.0, rng.normal(size=(n, 6)))
    celula, decil = rng.integers(0, 4, n), rng.integers(0, 10, n)
    verdade = np.array([0.8, 0.5, -0.6, 0.0, 0.3, -0.2])
    eta = -2.2 + 0.4 * celula + 0.05 * decil + x @ verdade
    y = rng.random(n) < 1 / (1 + np.exp(-eta))
    return x, ip.controles(celula, decil), y, rng.uniform(0.3, 2.0, n)


def _objetivo(teta: np.ndarray, xx: np.ndarray, y: np.ndarray, w: np.ndarray, lam: float, k: int) -> float:
    eta = xx @ teta
    return float(w @ (np.logaddexp(0.0, eta) - y * eta) + lam / 2 * (teta[:k] ** 2).sum())


@pytest.mark.parametrize("lam", [0.01, 10.0, 100.0])
@pytest.mark.parametrize("semente", [1, 2])
def test_o_ajuste_e_o_melhor_entre_todos_os_conjuntos_de_pesos(semente: int, lam: float) -> None:
    """O problema é convexo: o mínimo com pesos não negativos é o melhor dos mínimos livres que só usam alguns pesos e
    saem todos positivos."""
    x, c, y, w = _dados(semente)
    a = ip.ajusta(x, c, y, w, lam)
    assert a["pesos"].min() >= 0 and a["violacao"] < 1e-6
    xx = np.column_stack([x, c])
    achado = _objetivo(np.r_[a["pesos"], a["controles"]], xx, y, w, lam, 6)
    melhores = []
    for livres in itertools.chain.from_iterable(itertools.combinations(range(6), k) for k in range(7)):
        teta = ip._newton(np.column_stack([x[:, list(livres)], c]), y, w, lam, len(livres), None)
        if (teta[: len(livres)] >= 0).all():
            cheio = np.zeros(6)
            cheio[list(livres)] = teta[: len(livres)]
            melhores.append(_objetivo(np.r_[cheio, teta[len(livres) :]], xx, y, w, lam, 6))
    assert achado == pytest.approx(min(melhores), rel=1e-10)
    assert a["pesos"][2] == 0  # o ingrediente que liga ao contrário fica com peso zero, não negativo


def test_a_penalidade_so_vale_para_os_pesos() -> None:
    x, c, y, w = _dados(3)
    forte, fraca = ip.ajusta(x, c, y, w, 1e9), ip.ajusta(x, c, y, w, 0.01)
    assert forte["pesos"].max() < 1e-4 < fraca["pesos"].max()
    p = 1 / (1 + np.exp(-(c @ forte["controles"])))
    for j in range(c.shape[1]):  # sem os ingredientes, a média prevista de cada controle é a observada
        assert (w * c[:, j]) @ p == pytest.approx((w * c[:, j]) @ y, rel=1e-4)


def test_os_controles_sao_a_celula_e_o_decil_sem_o_primeiro() -> None:
    c = ip.controles(np.array([0, 0, 1, 2]), np.array([0, 3, 9, 1]))
    assert c.shape == (4, 3 + 9) and c.sum(axis=1).tolist() == [1, 2, 2, 2]
    with pytest.raises(ValueError, match="decil"):
        ip.controles(np.array([0]), np.array([-1]))


def test_celula_sem_acontecimento_para_o_ajuste() -> None:
    """Sem acontecimento numa célula, o controle dela não tem valor finito: melhor parar do que inventar."""
    x, c, y, w = _dados(4)
    y = y & (c[:, 0] == 0)
    with pytest.raises(ValueError, match="sem acontecimento"):
        ip.ajusta(x, c, y, w, 1.0)


# ----------------------------------------------------------------------------------------------------------------------
# As dobras, os pesos dos países e a escolha


def _paises(semente: int = 5, n: int = 500) -> dict[str, dict[str, np.ndarray]]:
    rng = np.random.default_rng(semente)
    out = {}
    for pais, taxa in (("brasil", 1.0), ("eua", 1.6)):
        codigo = np.repeat(np.arange(n // 5) + 1, 5)
        ex = np.tile(np.arange(2012, 2017), n // 5)
        x = np.maximum(0.0, rng.normal(size=(n, 6)))
        x[rng.random(n) < 0.02] = np.nan
        if pais == "eua":
            x[:, 5] = np.where(np.isnan(x[:, 5]), np.nan, 0.0)
        alav = rng.uniform(0.1, 1.5, n)
        eta = -2.0 * taxa + 1.1 * np.nan_to_num(x[:, 0]) + 0.6 * np.nan_to_num(x[:, 1])
        out[pais] = {
            "codigo": codigo, "exercicio": ex, "x": x, "alavancagem": alav,
            "com_a_medida": rng.random(n) < 0.9, "y": rng.random(n) < 1 / (1 + np.exp(-eta)),
        }  # fmt: skip
    return out


def test_cada_pais_tem_o_mesmo_peso_total_e_cada_companhia_uma_dobra_so() -> None:
    d = ip.junta(_paises(), 20261225)
    usa = d["usa"]
    for p in (0, 1):
        assert d["peso"][usa & (d["pais"] == p)].sum() == pytest.approx(usa.sum() / 2)
    assert not usa[np.isnan(d["z"]).any(axis=1)].any()
    for p in (0, 1):
        m = d["pais"] == p
        por = {c: set(d["dobra"][m & (d["codigo"] == c)].tolist()) for c in np.unique(d["codigo"][m]).tolist()}
        assert all(len(v) == 1 for v in por.values())
        tamanhos = np.bincount([next(iter(v)) for v in por.values()], minlength=5)
        assert tamanhos.max() - tamanhos.min() <= 1


def test_a_perda_fora_da_dobra_usa_so_as_outras_dobras() -> None:
    """Trocar os acontecimentos de uma dobra não muda os pesos com que ela é julgada."""
    paises = _paises()
    d = ip.junta(paises, 20261225)
    fora = ip.fora_da_dobra(d, 1.0)
    trocado = {**d, "y": np.where(d["dobra"] == 2, ~d["y"], d["y"])}
    outra = ip.fora_da_dobra(trocado, 1.0)
    assert np.array_equal(fora["pesos"][2], outra["pesos"][2]) and not np.array_equal(
        fora["pesos"][1], outra["pesos"][1]
    )
    na_dobra = d["dobra"] == 2
    assert np.array_equal(fora["nota"][na_dobra], outra["nota"][na_dobra], equal_nan=True)
    assert np.isnan(fora["nota"]).sum() == np.isnan(d["z"]).any(axis=1).sum()


def test_o_lambda_e_o_da_menor_perda_fora_da_dobra() -> None:
    d = ip.junta(_paises(), 20261225)
    r = ip.aprende(d)
    assert [x["lambda"] for x in r["validacao"]] == [0.01, 0.1, 1.0, 10.0, 100.0]
    assert r["lambda"] == min(r["validacao"], key=lambda x: x["perda_media"])["lambda"]
    assert r["pesos"].min() >= 0 and r["pesos"][0] == max(r["pesos"])
    so_br = ip.ajusta(
        d["z"][d["usa"]], ip._controles_de(d)[d["usa"]], d["y"][d["usa"]], d["peso"][d["usa"]], r["lambda"]
    )
    assert np.allclose(r["pesos"], so_br["pesos"])


def test_a_nota_e_a_soma_e_a_versao_simples_tem_pesos_iguais() -> None:
    z = np.array([[1.0, 2, 3, 4, 5, 6], [math.nan] * 6])
    assert ip.nota(z, np.array([1.0, 0, 0, 0, 0, 2]))[0] == 13
    assert ip.nota(z, ip.PESOS_IGUAIS)[0] == 21 and math.isnan(ip.nota(z, ip.PESOS_IGUAIS)[1])


@pytest.mark.parametrize(
    ("aprendida", "simples", "boba", "base", "segue", "passa"),
    [
        (Fraction(12, 100), Fraction(9, 100), Fraction(8, 100), Fraction(5, 100), "aprendida", True),
        (Fraction(9, 100), Fraction(9, 100), Fraction(8, 100), Fraction(5, 100), "simples", True),
        (Fraction(9, 100), Fraction(7, 100), Fraction(9, 100), Fraction(5, 100), "aprendida", False),
        (Fraction(5, 100), Fraction(3, 100), Fraction(2, 100), Fraction(5, 100), "aprendida", False),
    ],
)
def test_a_escolha_e_a_porta(
    aprendida: Fraction, simples: Fraction, boba: Fraction, base: Fraction, segue: str, passa: bool
) -> None:
    """A de maior precisão segue; no empate, a simples. A porta pede mais que o sorteio e mais que a regra boba."""
    r = ip.porta({"aprendida": aprendida, "simples": simples}, boba, base)
    assert (r["segue"], r["passa"]) == (segue, passa)
    assert r["acima_do_sorteio"] == ({"aprendida": aprendida, "simples": simples}[segue] > base)


def test_o_setimo_item_entra_so_na_descricao() -> None:
    paises: dict[str, dict[str, Any]] = _paises()
    for d in paises.values():
        d["x"] = np.column_stack([d["x"], np.where(np.isnan(d["x"][:, 0]), np.nan, 0.5)])
    d = ip.junta(paises, 20261225)
    assert d["z"].shape[1] == 7 and len(ip.aprende(d)["pesos"]) == 7
