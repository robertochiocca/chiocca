"""A simulação das chances da Europa (chiocca.laboratorio.europa.chances), só com um painel inventado: as listas acertam
o que foi pedido, voltam tanto quanto as do US-EXP-011 e têm em comum o que o BR-EXP-009 publicou; e a chance cresce com
a força e com as correções."""

from __future__ import annotations

import json
from typing import Any

import numpy as np
import pandas as pd
import pytest

from chiocca.laboratorio import saida
from chiocca.laboratorio.eua import us_exp_011 as e11
from chiocca.laboratorio.europa import chances as c


def _pares(companhias: int, anos: int, media: float, semente: int = 1) -> list[tuple[str, int]]:
    rng, out = np.random.default_rng(semente), []
    for i in range(companhias):
        k = max(1, int(rng.binomial(anos, media / anos)))
        inicio = 2019 + int(rng.integers(0, anos - k + 1))
        out += [(f"CIA{i:017d}", inicio + j) for j in range(k)]
    return out


@pytest.fixture(scope="module")
def m() -> pd.DataFrame:
    """Do tamanho dos EUA no US-EXP-011: 3.924 companhias e perto de 16.894 empresa-anos em sete exercícios."""
    return c.painel(_pares(3924, 7, 4.305))


@pytest.fixture(scope="module")
def linhas() -> list[dict[str, Any]]:
    pequeno = c.painel(_pares(900, 4, 3.0))
    return c.simula(pequeno, list(c.em_comum().values()), (2.73, 4.0), listas=1, simulacoes=60, reamostragens=100)


def test_a_lista_e_a_do_primeiro_dos_dois_exercicios() -> None:
    p = c.painel([("b" * 20, 2022), ("a" * 20, 2023), ("a" * 20, 2022)])
    assert p.to_dict("list") == {"codigo": [1, 1, 2], "exercicio": [2021, 2022, 2021]}


def test_as_listas_tem_a_parte_em_comum_e_a_volta_ja_publicadas(m: pd.DataFrame) -> None:
    assert c.em_comum() == {"brasil": 89 / 305, "eua": 586 / 1566}
    publicado, ex = c.publicado_do_us_exp_011(), m.exercicio.to_numpy(np.int64)
    for parte in c.em_comum().values():
        medido = c.volta_as_listas(m, parte)
        assert all(abs(medido[k] / publicado[k] - 1) < 0.05 for k in publicado), (medido, publicado)
        o = c.ordens(m, *c.notas(m, c._correlacao(parte), np.random.default_rng(5)))
        indice, alavancagem = (e11.lista(o[k], ex) for k in (c.LISTA_I, c.LISTA_A))
        assert abs((indice & alavancagem).sum() / indice.sum() - parte) < 0.04


def test_cada_lista_acerta_quantas_vezes_o_sorteio_foi_pedido() -> None:
    rng = np.random.default_rng(2)
    indice, alavancagem = rng.random(5000) < 0.1, rng.random(5000) < 0.1
    alavancagem |= indice & (rng.random(5000) < 0.3)
    for i in c.DO_INDICE:
        for a in c.DA_ALAVANCAGEM:
            f = c.fatores(indice, alavancagem, i, a)
            assert np.allclose([f.mean(), f[indice].mean(), f[alavancagem].mean()], [1.0, i, a]) and f.min() > 0
    f = c.fatores(indice, alavancagem, c.SEM_LIGACAO, 1.4)
    so_na_alavancagem, fora = f[alavancagem & ~indice], f[indice & ~alavancagem]
    assert np.allclose(f[alavancagem].mean(), 1.4) and np.allclose(fora, f[~indice & ~alavancagem][0])
    assert np.allclose(so_na_alavancagem, f[alavancagem & indice][0])


def test_a_chance_cresce_com_a_forca_e_com_as_correcoes(linhas: list[dict[str, Any]]) -> None:
    casos = {(x["correcoes_em_cada_100"], x["indice_vezes_o_sorteio"], x["alavancagem_vezes_o_sorteio"]): x
             for x in linhas}  # fmt: skip
    assert len(casos) == len(linhas) == 3 * 3 * 2
    for (taxa, i, a), x in casos.items():
        assert all(0 <= x[k][0] <= x[k][1] <= 1 for k in ("ligacao", "acima", "vence"))
        assert x["vence"][1] <= min(x["ligacao"][1], x["acima"][1]) + 1e-9
        if i == 2.0:
            assert x["ligacao"][0] >= casos[taxa, 1.5, a]["ligacao"][0]
            assert x["acertos_do_indice"] > x["acertos_da_alavancagem"]
        if i is None:
            assert x["ligacao"][1] <= 0.15
    assert casos[6, 2.0, 1.2]["ligacao"][0] > casos[2, 2.0, 1.2]["ligacao"][0]


def test_o_resultado_pode_ser_publicado_e_nao_tem_companhia(linhas: list[dict[str, Any]]) -> None:
    pares = _pares(900, 4, 3.0)
    m = c.painel(pares)
    menor = c.parte_com_nota(m, 0.8)
    assert len(menor) == round(0.8 * len(m)) and len(menor.merge(m)) == len(menor)
    r = c.resultado(m, menor, {"sha256": "0" * 64}, c.em_comum(), (2.7316, 4.0), [linhas, linhas])
    assert saida.problemas(r) == [] and r["corte"].startswith("o percentil 5 ")
    assert [len(r[k][x]) for k in ("todas", "so_com_nota") for x in ("linhas", "sem_ligacao")] == [12, 6, 12, 6]
    assert r["todas"]["empresa_anos"] == len(pares) and pares[0][0] not in json.dumps(r)
