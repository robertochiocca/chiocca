"""A conta da medida única das fichas BR-EXP-006 e BR-EXP-007: com os cortes do BR-EXP-003, dá exatamente o que ele
deu; e o que muda (os desempates, os cortes mais duros, o desfecho e o histórico) é o que a ficha diz. Só dados
sintéticos."""

from __future__ import annotations

import itertools
from dataclasses import replace

import numpy as np
import pandas as pd
import pytest

from chiocca.laboratorio import saida
from chiocca.laboratorio.brasil import br_exp_003 as e3
from chiocca.laboratorio.brasil import medida_unica as x
from tests.test_laboratorio_br_exp_003 import _u

PLANO = x.Plano("caiu", "comparavel", e3.CANDIDATAS, e3.ESCOLHA, e3.MEDIDA)
DOIS = replace(PLANO, z=1.96, percentil=2.5)


def _tabela(quem: str) -> pd.DataFrame:
    u = _u(quem)
    ok = u.situacao == "ok"
    return u.assign(comparavel=ok, caiu=ok & (u.grupo == e3.QUEDA), **{x.JA_TEVE: u.ja_republicou})


@pytest.fixture(scope="module")
def tabelas() -> dict[str, pd.DataFrame]:
    return {q: _tabela(q) for q in ("d1", "historico", "nada")}


def test_as_listas_e_a_escolha_sao_as_do_br_exp_003(tabelas: dict[str, pd.DataFrame]) -> None:
    for u in tabelas.values():
        minhas, dele = x.listas(u, PLANO), e3.listas(u)
        assert set(minhas) == set(dele) and all(np.array_equal(minhas[r], dele[r]) for r in dele)
        escolhida, feito = x.faz_a_escolha(u, minhas, PLANO)
        outra, esperado = e3.faz_a_escolha(u, dele)
        assert escolhida == outra and feito["exercicios"] == esperado["exercicios"]
        quedas = [c for c in esperado["medidas"]["celulas"] if c["desfecho"] == e3.QUEDA]
        assert [{**c, "desfecho": e3.QUEDA} for c in feito["medidas"]["celulas"]] == quedas


@pytest.mark.parametrize("quem", ["d1", "historico", "nada"])
def test_a_medida_com_os_cortes_do_br_exp_003_e_a_dele(tabelas: dict[str, pd.DataFrame], quem: str) -> None:
    u = tabelas[quem]
    alertas = x.listas(u, PLANO)
    escolhida, _ = x.faz_a_escolha(u, alertas, PLANO)
    so_dela = {r: alertas[r] for r in (escolhida, *x.A_VENCER)}
    problemas, minha = x.mede(u, so_dela, escolhida, PLANO, 200, 7)
    outros, dele = e3.mede(u, so_dela, escolhida, 200, 7)
    assert problemas == outros == [] and minha["leitura"] == dele["leitura"]
    assert list(minha["condicoes"].values()) == list(dele["condicoes"].values())
    for k in ("exercicios", "dentro_dos_decis", "contra"):
        assert minha["medida"][k] == dele["medida"][k], k
    novas = {k: v for k, v in dele["medida"]["so_as_que_nunca_republicaram"].items() if k != "desfecho"}
    assert {k: v for k, v in minha["medida"]["so_as_que_nunca_tiveram"].items() if k != "desfecho"} == novas
    assert saida.problemas(minha) == []


def test_com_duas_candidatas_os_cortes_sao_mais_duros(tabelas: dict[str, pd.DataFrame]) -> None:
    """z de 1,96 e o percentil 2,5, também na conta da leitura "acrescenta"; a DR, o erro e z não mudam."""
    u = tabelas["historico"]
    alertas = x.listas(u, PLANO)
    so_dela = {r: alertas[r] for r in (e3.D1, *x.A_VENCER)}
    _, um = x.mede(u, so_dela, e3.D1, PLANO, 200, 7)
    _, dois = x.mede(u, so_dela, e3.D1, DOIS, 200, 7)
    a = x.amostra(u, so_dela, x.linhas_de(u, PLANO, PLANO.medida), PLANO)
    dist = e3.precisoes_reamostradas(a, "caiu", 200, 7)
    for r in x.A_VENCER:
        antes, depois = um["medida"]["contra"][r], dois["medida"]["contra"][r]
        assert depois["limite_inferior"] == float(np.nanpercentile(dist[e3.D1] - dist[r], 2.5))
        assert depois["limite_inferior"] < antes["limite_inferior"] and depois["diferenca"] == antes["diferenca"]
    antes, depois = um["medida"]["dentro_dos_decis"], dois["medida"]["dentro_dos_decis"]
    assert {c: v for c, v in depois.items() if c != "passa"} == {c: v for c, v in antes.items() if c != "passa"}
    assert antes["passa"] == (antes["z"] >= 1.645) and depois["passa"] == (depois["z"] >= 1.96)


def test_o_corte_mais_duro_vale_tambem_na_conta_da_leitura_acrescenta(
    tabelas: dict[str, pd.DataFrame], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Com z de 1,8 nas duas contas da condição (1), o corte de 1,645 passa e o de 1,96 não, também só entre as que
    nunca tiveram o acontecimento."""
    u = tabelas["historico"]
    alertas = x.listas(u, PLANO)
    so_dela = {r: alertas[r] for r in (e3.D1, *x.A_VENCER)}
    medida = {"dr": 0.1, "erro": None, "z": 1.8, "decis_fora": 0, "passa": True}
    monkeypatch.setattr(x.e3, "nos_decis", lambda *a: dict(medida))
    for p, passa in ((PLANO, True), (DOIS, False)):
        c = x.mede(u, so_dela, e3.D1, p, 50, 7)[1]["condicoes"]
        assert (c["1_dentro_dos_decis"], c["a_1_so_entre_as_que_nunca_tiveram"]) == (passa, passa)


def test_o_z_entre_os_dois_cortes_so_passa_no_mais_leve() -> None:
    for z, leve, duro in ((1.7, True, False), (1.96, True, True), (1.6, False, False), (None, False, False)):
        medida = {"dr": 0.1, "erro": 0.05, "z": z, "decis_fora": 0, "passa": None}
        assert (x.no_corte(medida, PLANO)["passa"], x.no_corte(medida, DOIS)["passa"]) == (leve, duro)


def test_o_desempate_da_ficha_vem_antes_da_alavancagem() -> None:
    """Dez empresa-anos, uma vaga: três com o mesmo valor. Sem desempate próprio, a de maior alavancagem; com ele, a de
    maior demora; e, no empate dos dois, a alavancagem e o menor código."""
    u = pd.DataFrame({"exercicio": 2018, "codigo": range(1, 11), "alavancagem": np.linspace(0.1, 0.9, 10),
                      "novas": [2.0, 2.0, 2.0, *[0.0] * 7], "demora": [90.0, 80.0, 85.0, *[99.0] * 7],
                      x.JA_TEVE: False})  # fmt: skip
    p = x.Plano("caiu", "comparavel", ("novas",), (2017, 2017), (2018, 2018))
    assert np.flatnonzero(x.listas(u, p)["novas"]).tolist() == [2]
    com = replace(p, desempates={"novas": ("demora",)})
    assert np.flatnonzero(x.listas(u, com)["novas"]).tolist() == [0]
    u["demora"] = [90.0, 90.0, 85.0, *[99.0] * 7]
    assert np.flatnonzero(x.listas(u, com)["novas"]).tolist() == [1]
    u["alavancagem"] = 0.5
    assert np.flatnonzero(x.listas(u, com)["novas"]).tolist() == [0]
    u["novas"] = np.nan
    assert not x.listas(u, com)["novas"].any()  # sem valor, nunca


def test_a_medida_so_recebe_a_candidata_e_as_duas_regras(tabelas: dict[str, pd.DataFrame]) -> None:
    u = tabelas["nada"]
    alertas = x.listas(u, PLANO)
    with pytest.raises(ValueError, match="só recebe"):
        x.mede(u, alertas, e3.D1, PLANO, 10, 1)


def test_o_total_que_a_publicacao_esconde_nao_sai(tabelas: dict[str, pd.DataFrame]) -> None:
    u = tabelas["d1"]
    alertas = x.listas(u, PLANO)
    so_dela = {r: alertas[r] for r in (e3.D1, *x.A_VENCER)}
    _, m = x.mede(u, so_dela, e3.D1, PLANO, 50, 1, total_visivel=False)
    assert all(c["eventos"] is None and c["taxa_de_base"] is None for c in m["medida"]["medidas"]["celulas"])
    assert m["medida"]["dentro_dos_decis"]["dr"] is None and m["medida"]["dentro_dos_decis"]["passa"] is not None


def test_as_leituras_sao_as_do_br_exp_003() -> None:
    assert x.LEITURAS == e3.LEITURAS and x.A_VENCER == e3.A_VENCER
    for c in itertools.product((False, True), repeat=4):
        assert x.leitura(*c) == e3.leitura(*c)


def test_o_plano_recusa_o_que_nao_faz_sentido() -> None:
    for errado in ({"candidatas": ()}, {"medida": (2016, 2022)}, {"candidatas": ("c1", "c1")}):
        with pytest.raises(ValueError, match="plano"):
            replace(PLANO, **errado)  # type: ignore[arg-type]
