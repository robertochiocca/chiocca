"""A conta do índice de pesos iguais, versão 2 (BR-EXP-009): os ingredientes antes de o negativo virar zero, as três
mudanças, a escolha e a porta. Só dados inventados."""

from __future__ import annotations

import math
from fractions import Fraction
from typing import Any

import numpy as np
import pandas as pd
import pytest

from chiocca.laboratorio.brasil import br_exp_003 as e3
from chiocca.laboratorio.brasil import indice_de_pesos as ip
from chiocca.laboratorio.brasil import indice_v2 as v2

CONTAS = ("ativo_total", "caixa_equivalentes", "aplicacoes_financeiras", "contas_a_receber", "estoques", "fornecedores",
          "emprestimos_cp", "emprestimos_lp", "receita_liquida", "custo_vendas", "receitas_financeiras",
          "despesas_financeiras", "lucro_liquido", "caixa_operacional")  # fmt: skip


# ---- os ingredientes antes de o negativo virar zero ----


def _sorteadas(g: np.random.Generator) -> dict[str, float | None]:
    return {c: None if g.random() < 0.08 else float(g.integers(1, 500)) for c in CONTAS}


@pytest.mark.parametrize("com_caixa", [True, False])
def test_zerar_o_negativo_da_o_ingrediente_da_versao_1(com_caixa: bool) -> None:
    g, negativos, vazios = np.random.default_rng(1), 0, 0
    for _ in range(3000):
        t, t1, taxa = _sorteadas(g), _sorteadas(g), None if g.random() < 0.05 else 0.1
        antes, da_1 = v2.com_sinal(t, t1, taxa, com_caixa), ip.ingredientes(t, t1, taxa, com_caixa)
        assert (antes is None) == (da_1 is None)
        if antes is None or da_1 is None:
            continue
        assert tuple(antes) == ip.INGREDIENTES
        assert {k: 0.0 if v is None else max(0.0, v) for k, v in antes.items()} == da_1
        falta = ip.faltas(t, t1, taxa, com_caixa)
        for k, v in antes.items():
            # sem a conta não há valor; nos EUA, o caixa que não rende nunca tem
            assert (v is None) == (falta[k] or (k == ip.CAIXA and not com_caixa)), k
            negativos += v is not None and v < 0
            vazios += v is None
    assert negativos > 1000 and vazios > 200


def test_o_valor_negativo_aparece_com_o_tamanho_dele() -> None:
    base: dict[str, float | None] = dict.fromkeys(CONTAS, 100.0)
    antes = v2.com_sinal({**base, "fornecedores": 60.0}, base, 0.1)
    assert antes is not None and antes[ip.FORNECEDORES] == -0.4  # caíram 40 com o custo parado, sobre o ativo de 100


# ---- a) o setor ----


def _quadro(n: int, ex: int = 2012) -> dict[str, np.ndarray]:
    return {"ex": np.full(n, ex), "codigo": np.arange(n) + 1}


def test_a_mediana_do_grupo_sai_antes_de_o_negativo_virar_zero() -> None:
    q = _quadro(22)
    setor = np.array(["A"] * 11 + ["B"] * 11, dtype=object)
    x = np.r_[np.arange(11) - 8.0, np.arange(11) + 10.0][:, None]  # A de −8 a 2, com a mediana −3; B de 10 a 20
    y = v2.tira_a_mediana(x, q["ex"], setor, q["codigo"])
    assert y[:11, 0].tolist() == [0, 0, 0, 0, 0, 0, 1, 2, 3, 4, 5]  # −8 − (−3) = −5 vira zero; 2 − (−3) = 5
    assert y[11:, 0].tolist() == [0, 0, 0, 0, 0, 0, 1, 2, 3, 4, 5]


def test_o_grupo_pequeno_ou_sem_setor_compara_com_todas_do_exercicio() -> None:
    q = _quadro(20)
    setor = np.array(["A"] * 10 + ["B"] * 9 + [None], dtype=object)
    x = np.r_[np.arange(10.0), np.arange(9.0) + 100, 50.0][:, None]
    y = v2.tira_a_mediana(x, q["ex"], setor, q["codigo"])[:, 0]
    todas = float(np.median(x))
    assert y[:10].tolist() == np.maximum(np.arange(10) - 4.5, 0).tolist()  # 10 companhias: o grupo vale
    assert y[10:19].tolist() == (np.arange(9.0) + 100 - todas).tolist()  # 9: a mediana de todas
    assert y[19] == 50 - todas


def test_o_minimo_conta_companhias_com_o_ingrediente_e_quem_nao_tem_a_conta_fica_com_zero() -> None:
    q = _quadro(11)
    x = np.r_[np.arange(10.0), np.nan][:, None]
    y = v2.tira_a_mediana(x, q["ex"], np.array(["A"] * 11, dtype=object), q["codigo"])[:, 0]
    assert y[10] == 0 and y[9] == 9 - 4.5  # fora da mediana, e zero, como na versão 1
    sem = np.r_[np.arange(9.0), np.nan, np.nan][:, None]  # 11 no setor, só 9 com a conta: a de todas, que é a mesma
    outro = np.r_[sem[:, 0], 1000.0, 1000.0][:, None]
    q, setor = _quadro(13), np.array(["A"] * 11 + ["B"] * 2, dtype=object)
    y = v2.tira_a_mediana(outro, q["ex"], setor, q["codigo"])[:, 0]
    assert y[8] == 8 - float(np.nanmedian(outro))
    # duas demonstrações da mesma companhia no exercício contam como uma companhia
    q = {"ex": np.full(12, 2012), "codigo": np.array([1, 1, 2, 3, 4, 5, 6, 7, 8, 9, 20, 21])}
    x = np.r_[np.arange(10.0), 500.0, 500.0][:, None]
    y = v2.tira_a_mediana(x, q["ex"], np.array(["A"] * 10 + ["B"] * 2, dtype=object), q["codigo"])[:, 0]
    assert y[9] == 9 - float(np.median(x))


def test_cada_exercicio_tem_a_propria_mediana() -> None:
    a, b = _quadro(10, 2012), _quadro(10, 2013)
    x = np.r_[np.arange(10.0), np.arange(10.0) * 10][:, None]
    y = v2.tira_a_mediana(x, np.r_[a["ex"], b["ex"]], np.full(20, "A", dtype=object), np.r_[a["codigo"], b["codigo"]])
    assert y[9, 0] == 4.5 and y[19, 0] == 45


# ---- c) a posição na fila ----


def test_a_posicao_na_fila_e_a_parte_menor_mais_metade_das_iguais() -> None:
    ex = np.array([2012] * 5 + [2013] * 2)
    p = v2.posicao_na_fila(np.array([0.0, 0.0, 0.0, 7.0, 9.0, 1.0, np.nan]), ex)
    assert p[:5].tolist() == [0.3, 0.3, 0.3, 0.7, 0.9]  # (0 + 3/2)/5, (3 + 1/2)/5 e (4 + 1/2)/5
    assert p[5] == 0.5 and math.isnan(p[6])  # quem não tem o valor fica fora da fila


def test_o_ingrediente_igual_para_todos_nao_muda_a_ordem_da_fila() -> None:
    assert set(v2.posicao_na_fila(np.zeros(7), np.full(7, 2012)).tolist()) == {0.5}


# ---- as notas das quatro variantes ----


def _pais(n: int = 420, semente: int = 3, eua: bool = False) -> pd.DataFrame:
    g = np.random.default_rng(semente)
    anos = np.arange(2011 if eua else 2010, 2017)
    k = n // len(anos)
    n = k * len(anos)
    d: dict[str, Any] = {"exercicio": np.tile(anos, k), "codigo": np.repeat(np.arange(k) + 1, len(anos))}
    d["alavancagem"] = np.where(g.random(n) < 0.02, np.nan, g.uniform(0.1, 1.5, n))
    d["setor"] = np.array(["A", "B", "C", None], dtype=object)[np.repeat(g.integers(0, 4, k), len(anos))]
    antes = g.normal(size=(n, 6)) + np.array([{"A": 1.0, "B": -0.7}.get(s, 0.0) for s in d["setor"]])[:, None]
    antes[g.random((n, 6)) < 0.05] = np.nan
    antes[:, 4] = np.nan_to_num(antes[:, 4])
    if eua:
        antes[:, 5] = np.nan
    x = np.nan_to_num(np.maximum(antes, 0))
    sem = g.random(n) < 0.03
    x[sem], antes[sem] = np.nan, np.nan
    for i, nome in enumerate(ip.INGREDIENTES):
        d |= {nome: x[:, i], v2.ANTES[i]: antes[:, i]}
    return pd.DataFrame(d)


def _indice(t: pd.DataFrame, pais: str = "brasil") -> dict[str, Any]:
    c = ip.constantes(t[list(ip.INGREDIENTES)].to_numpy(float))
    constantes = {pais: {k: dict(zip(ip.INGREDIENTES, v.tolist(), strict=True)) for k, v in c.items()}}
    return {"ingredientes": list(ip.INGREDIENTES), "segue": ip.SIMPLES, "constantes": constantes,
            "pesos": {ip.SIMPLES: dict.fromkeys(ip.INGREDIENTES, 1.0)}}  # fmt: skip


@pytest.mark.parametrize("eua", [False, True])
def test_a_nota_de_cada_variante_e_a_da_ficha(eua: bool) -> None:
    t = _pais(eua=eua)
    indice = _indice(t)
    n = v2.notas(t, indice, "brasil")
    assert tuple(n) == (v2.VERSAO_1, *v2.VARIANTES)
    x, antes = t[list(ip.INGREDIENTES)].to_numpy(float), t[list(v2.ANTES)].to_numpy(float)
    ex, codigo, setor = t.exercicio.to_numpy(), t.codigo.to_numpy(), t.setor.to_numpy(object)
    com = ~np.isnan(x).any(axis=1)
    alav = np.where(com, t.alavancagem.to_numpy(float), np.nan)
    assert np.array_equal(n[v2.VERSAO_1], ip.nota_congelada(x, indice, "brasil"), equal_nan=True)
    do_setor = np.where(com[:, None], v2.tira_a_mediana(antes, ex, setor, codigo), np.nan)
    a = ip.trata(do_setor, ip.constantes(do_setor)).sum(axis=1)
    assert np.allclose(n[v2.SETOR], a, equal_nan=True)
    c = ip.constantes(alav[~np.isnan(alav)][:, None])
    parcela = np.nan_to_num(ip.trata(alav[:, None], c)[:, 0])
    b = ip.trata(x, ip.constantes(x)).sum(axis=1) + parcela
    assert np.allclose(n[v2.COM_ALAVANCAGEM], b, equal_nan=True)
    fila = sum(v2.posicao_na_fila(x[:, j], ex) for j in range(6))
    assert np.allclose(n[v2.FILA], fila, equal_nan=True)
    tres = sum(v2.posicao_na_fila(do_setor[:, j], ex) for j in range(6))
    tres = tres + np.where(com, np.nan_to_num(v2.posicao_na_fila(alav, ex)), np.nan)
    assert np.allclose(n[v2.AS_TRES], tres, equal_nan=True)
    for nome, valores in n.items():
        assert np.array_equal(np.isnan(valores), ~com), nome  # sem lucro, caixa operacional ou ativo, não há nota


def test_a_nota_de_um_pais_nao_usa_o_acontecimento_nem_o_outro_pais() -> None:
    t = _pais()
    a, b = v2.notas(t, _indice(t), "brasil"), v2.notas(t.assign(acontecimento=True), _indice(t), "brasil")
    assert all(np.array_equal(a[k], b[k], equal_nan=True) for k in a)


def test_as_listas_sao_de_10_por_cento_de_todas_as_avaliadas_com_o_desempate_da_ficha() -> None:
    t = _pais()
    listas = v2.listas(t, v2.notas(t, _indice(t), "brasil"))
    assert tuple(listas) == (v2.VERSAO_1, v2.BOBA, *v2.VARIANTES)
    for nome, lista in listas.items():
        por = t.assign(lista=lista).groupby("exercicio")
        assert (por.lista.sum() == por.lista.size().map(e3.orcamento)).all(), nome
    # todas com a mesma nota: vale a maior alavancagem e, depois, o menor código
    q = pd.DataFrame({"exercicio": 2012, "codigo": np.arange(20) + 1, "alavancagem": [0.5] * 18 + [0.9, np.nan]})
    lista = v2.listas(q, {v2.VERSAO_1: np.zeros(20)})[v2.VERSAO_1]
    assert q.codigo[lista].tolist() == [1, 19]


# ---- a medida, a escolha e a porta ----


def test_o_sorteio_soma_a_lista_de_cada_exercicio_vezes_a_taxa_dele_so_com_o_que_da_para_ver() -> None:
    ex = np.array([2012] * 10 + [2013] * 5)
    visivel = np.array([True] * 9 + [False] + [True] * 5)
    y = np.zeros(15, dtype=bool)
    y[[0, 1, 2, 10]] = True
    lista = np.zeros(15, dtype=bool)
    lista[[0, 3, 9, 10, 11]] = True  # a 10ª linha de 2012 está na lista e não deixa ver o acontecimento
    m = v2.mede(lista, y, visivel, ex)
    assert (m.acertos, m.em_alerta) == (2, 4)
    assert m.sorteio == Fraction(2 * 3, 9) + Fraction(2 * 1, 5) and m.vezes == 2 / m.sorteio
    assert m.precisao == Fraction(1, 2)


def _m(acertos: int, sorteio: Fraction | int = 10, em_alerta: int = 100) -> v2.Medida:
    return v2.Medida(acertos=acertos, em_alerta=em_alerta, sorteio=Fraction(sorteio))


def _medidas(br: tuple[int, ...], eua: tuple[int, ...]) -> dict[str, dict[str, v2.Medida]]:
    nomes = (v2.VERSAO_1, v2.BOBA, *v2.VARIANTES)
    return {p: dict(zip(nomes, map(_m, v), strict=True)) for p, v in zip(ip.PAISES, (br, eua), strict=True)}


def test_a_escolhida_tem_a_maior_media_dos_dois_paises() -> None:
    m = _medidas((20, 10, 30, 21, 20, 20), (20, 10, 10, 22, 20, 20))  # médias de 2, 2,15, 2 e 2 vezes
    assert v2.escolhe(m) == v2.COM_ALAVANCAGEM
    # no empate, a que muda menos coisas e, depois, a ordem (a), (b), (c)
    assert v2.escolhe(_medidas((9, 9, 20, 20, 20, 20), (9, 9, 20, 20, 20, 20))) == v2.SETOR
    assert v2.escolhe(_medidas((9, 9, 10, 10, 20, 20), (9, 9, 10, 10, 20, 20))) == v2.FILA
    assert v2.VARIANTES[-1] == v2.AS_TRES


@pytest.mark.parametrize(
    ("br", "eua", "passa"),
    [
        ((20, 10, 21, 0, 0, 0), (20, 10, 21, 0, 0, 0), True),
        ((20, 10, 20, 0, 0, 0), (20, 10, 90, 0, 0, 0), False),  # no Brasil, só empata com a versão 1
        ((20, 25, 25, 0, 0, 0), (20, 10, 90, 0, 0, 0), False),  # no Brasil, só empata com a regra boba
        ((5, 5, 10, 0, 0, 0), (20, 10, 90, 0, 0, 0), False),  # no Brasil, só empata com o sorteio
        ((20, 10, 90, 0, 0, 0), (20, 10, 19, 0, 0, 0), False),  # nos EUA, perde da versão 1
    ],
)
def test_a_porta_pede_mais_acertos_que_as_tres_nos_dois_paises(
    br: tuple[int, ...], eua: tuple[int, ...], passa: bool
) -> None:
    m = _medidas(br, eua)
    assert v2.escolhe(m) == v2.SETOR
    p = v2.porta(m, v2.SETOR)
    assert p["passa"] is passa and set(p) == {"passa", *ip.PAISES}
    assert all(p[ip.PAISES[0]].values()) == (passa or eua[2] == 19)


def test_nenhuma_outra_variante_entra_no_lugar_da_escolhida() -> None:
    # a (a) tem a maior média e perde nos EUA; a (b) passaria, e não entra no lugar dela
    m = _medidas((20, 10, 60, 21, 0, 0), (20, 10, 19, 21, 0, 0))
    escolhida = v2.escolhe(m)
    assert escolhida == v2.SETOR and not v2.porta(m, escolhida)["passa"]
    assert v2.porta(m, v2.COM_ALAVANCAGEM)["passa"]


# ---- a fórmula congelada ----


@pytest.mark.parametrize("variante", v2.VARIANTES)
def test_a_formula_congelada_refaz_a_nota(variante: str) -> None:
    t = _pais()
    n = v2.notas(t, _indice(t), "brasil")
    f = v2.formula(variante, {"brasil": t})
    assert f["variante"] == variante and f["minimo_do_grupo"] == 10
    usa_constantes = variante in (v2.SETOR, v2.COM_ALAVANCAGEM)
    assert (f["constantes"] is not None) == usa_constantes
    assert np.allclose(v2.nota_da_formula(t, f, "brasil"), n[variante], equal_nan=True)
