"""A simulação das fichas dos dados novos (BR-EXP-006 e BR-EXP-007), feita antes da aprovação: tudo é sorteado, menos a
alavancagem e a lista das avaliadas; nenhum acontecimento e nenhum sinal de verdade são lidos."""

from __future__ import annotations

import ast
import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest

from chiocca.base import RAIZ
from chiocca.laboratorio.brasil import br_exp_003 as e3
from chiocca.laboratorio.brasil import simulacao_dados_novos as x

NUMEROS = json.loads(x.CONTAGEM.read_text(encoding="utf-8"))


def _estudo_1(companhias: int = 60) -> pd.DataFrame:
    rng = np.random.default_rng(5)
    linhas = [
        {"exercicio": a, "cd_cvm": str(c), "dt_refer": f"{a}-12-31", "amostra": "nao_financeira", "avaliada": True,
         "alavancagem": float(rng.random())}
        for c in range(1, companhias + 1) for a in range(2010, 2024)
    ]  # fmt: skip
    linhas += [
        {**linhas[0], "cd_cvm": "900", "amostra": "financeira"},
        {**linhas[0], "cd_cvm": "901", "avaliada": False},
    ]
    return pd.DataFrame(linhas)


def test_a_estrutura_so_tem_as_avaliadas_e_as_listas_sorteadas() -> None:
    e = x.estrutura(_estudo_1(), {a: 0.9 for a in range(2012, 2023)}, np.random.default_rng(1))
    assert set(e.exercicio) == set(range(2012, 2023))  # só os exercícios com o dado
    assert len(e) == 60 * 11 and not {900, 901} & set(e.codigo)
    assert e.groupby("exercicio")[x.SORTEADA].sum().eq(6).all() and e.groupby("exercicio")[e3.BOBA].sum().eq(6).all()
    assert 0.8 < e.comparavel.mean() < 0.97
    pd.testing.assert_frame_equal(e, e.sort_values(["codigo", "exercicio"], kind="stable"))
    # sem a alavancagem não há decil: a empresa-ano gasta o orçamento, mas não entra na medida
    sem = _estudo_1()
    sem.loc[sem.cd_cvm.eq("7"), "alavancagem"] = np.nan
    f = x.estrutura(sem, {a: 1.0 for a in range(2012, 2023)}, np.random.default_rng(1))
    assert not f[f.codigo.eq(7)].comparavel.any() and f[f.codigo.ne(7)].comparavel.all()
    # a mesma companhia volta à lista: em dois exercícios seguidos, bem mais que os 10% de um sorteio solto
    g = x.estrutura(_estudo_1(400), {a: 1.0 for a in range(2012, 2023)}, np.random.default_rng(2))
    antes = g.groupby("codigo")[x.SORTEADA].shift(fill_value=False)
    assert g[antes][x.SORTEADA].mean() > 0.25


@pytest.mark.parametrize("ficha", list(x.FICHAS))
def test_as_taxas_sao_as_da_contagem_publicada(ficha: str) -> None:
    taxas, cobertura = x.taxas(NUMEROS, ficha)
    d = NUMEROS["desfechos_novos"][x.FICHAS[ficha]]
    medida = d["janelas"]["2018-2022"]
    esperados = sum(taxas[a][e3.QUEDA] * d["cobertura_por_exercicio"][str(a)] for a in range(2018, 2023))
    assert round(esperados) == medida["acontecimentos"]
    assert set(taxas) == set(cobertura) == {int(a) for a, n in d["cobertura_por_exercicio"].items() if n}
    assert all(0 < c <= 1 for c in cobertura.values())
    assert all(v["outras"] >= 0 and v[e3.QUEDA] + v["outras"] < 0.5 for v in taxas.values())


def test_sem_efeito_quase_nunca_ha_leitura_e_com_um_efeito_enorme_quase_sempre() -> None:
    estudo_1 = _estudo_1(150)
    taxas = {a: {e3.QUEDA: 0.08, "outras": 0.02} for a in range(2012, 2023)}
    cobertura = {a: 0.95 for a in taxas}
    casos: dict[str, Any] = {"simulacoes": 60, "reamostragens": 150, "semente": 9}
    linhas = x.simula(estudo_1, taxas, cobertura, efeitos=(1.0, 8.0), persistencias=(2.7,), **casos)
    sem, com = linhas
    assert sem["nenhuma"] > 0.85 and com["nenhuma"] < 0.4
    assert [round(sum(i[q] for q in e3.LEITURAS), 6) for i in linhas] == [1.0, 1.0]
    assert linhas == x.simula(estudo_1, taxas, cobertura, efeitos=(1.0, 8.0), persistencias=(2.7,), **casos)


def test_nenhum_dado_novo_e_lido() -> None:
    arvore = ast.parse(Path(x.__file__).read_text(encoding="utf-8"))
    importados = {a.name for n in ast.walk(arvore) if isinstance(n, ast.ImportFrom | ast.Import) for a in n.names}
    assert not importados & {"dados_novos", "zipfile", "tabelas_cvm", "ipe", "republicacoes_por_empresa_ano"}
    lidos = {n.attr for n in ast.walk(arvore) if isinstance(n, ast.Attribute) and n.attr.startswith("le_")}
    assert lidos == {"le_sinais_do_estudo_1"}


@pytest.mark.parametrize("ficha", list(x.FICHAS))
def test_a_simulacao_guardada_e_a_dos_numeros_de_hoje(ficha: str) -> None:
    s = json.loads(x.destino(ficha).read_text(encoding="utf-8"))
    taxas, cobertura = x.taxas(NUMEROS, ficha)
    assert s["taxas"] == {str(a): {k: round(v, 5) for k, v in t.items()} for a, t in taxas.items()}
    assert s["cobertura"] == {str(a): round(c, 5) for a, c in cobertura.items()}
    assert (s["id"], s["semente"]) == (ficha, 20261225)
    assert (s["simulacoes"], s["reamostragens"]) == (e3.SIMULACOES, e3.REAMOSTRAGENS_DA_SIMULACAO)
    casos = [(p, f) for p in s["quem_ja_teve_tem_quantas_vezes_a_chance"] for f in e3.EFEITOS]
    assert [(i["persistencia"], i["efeito"]) for i in s["linhas"]] == casos
    assert all(abs(sum(i[q] for q in e3.LEITURAS) - 1) < 0.0021 for i in s["linhas"])
    assert x.destino(ficha).is_relative_to(RAIZ / "docs" / "laboratorio")
