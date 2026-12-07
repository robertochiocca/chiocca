"""O desenho sequencial em grupo da pergunta principal (decisão de Roberto de 01/12/2026, só plano), com dados
sintéticos: as fronteiras de O'Brien-Fleming e de Pocock pelo gasto de Lan-DeMets contra valores conhecidos, a
probabilidade conjunta das duas análises, a subamostra da intermediária, a simulação e o bloco gerado em PT e EN."""

from __future__ import annotations

import json
import math

import numpy as np
import pytest

from chiocca.laboratorio import registro, saida
from chiocca.laboratorio.eua import poder_alerta as pa
from chiocca.laboratorio.eua import poder_sequencial as ps
from tests.test_laboratorio_poder_alerta import _pop
from tests.test_v2_docs import numeros


def test_fronteiras_contra_os_valores_conhecidos_e_o_alfa_total() -> None:
    # duas análises, metade da informação, α = 2,5% unilateral (valores de referência do gasto de Lan-DeMets)
    of = ps.fronteiras(0.5, 0.025, "obrien_fleming")
    assert math.isclose(of["c1"], 2.9626, abs_tol=5e-4) and math.isclose(of["c2"], 1.9686, abs_tol=5e-4)
    po = ps.fronteiras(0.5, 0.025, "pocock")
    assert math.isclose(po["c1"], 2.1570, abs_tol=5e-4) and math.isclose(po["c2"], 2.2010, abs_tol=5e-4)
    for tipo in ps.TIPOS:
        f = ps.fronteiras(0.6, 0.05, tipo)
        total = f["gasto_intermediaria"] + ps.continua_e_rejeita(f["c1"], f["c2"], math.sqrt(0.6))
        assert math.isclose(total, 0.05, abs_tol=1e-6)
    assert math.isclose(ps.gasto(1.0, 0.05, "obrien_fleming"), 0.05) and math.isclose(
        ps.gasto(1.0, 0.05, "pocock"), 0.05
    )
    with pytest.raises(ValueError):
        ps.gasto(0.5, 0.05, "outra")


def test_probabilidade_conjunta_sem_correlacao_e_o_produto() -> None:
    p = ps.continua_e_rejeita(1.0, 1.5, 0.0)
    assert math.isclose(p, ps.N.cdf(1.0) * (1 - ps.N.cdf(1.5)), abs_tol=1e-6)


def test_subamostra_da_intermediaria() -> None:
    ex = np.array([2011, 2012, 2014, 2014, 2015, 2011, 2013])
    inicio, tamanho = np.array([0, 2, 5]), np.array([2, 3, 2])  # três companhias sorteadas
    linhas, ini, tam = ps.subamostra(ex, inicio, tamanho, (2011, 2012, 2013))
    assert list(linhas) == [0, 1, 5, 6] and list(tam) == [2, 2] and list(ini) == [0, 2]  # a do meio sai


def test_simulacao_decisoes_e_fracao() -> None:
    pop = pa.Populacao(_pop())
    t1 = ps.fracao_planejada(pop)
    assert 0.5 < t1 < 0.7  # 3 de 5 exercícios, com o mesmo número por ano
    sim = ps.simula(pop, 6, False, 5, 1)
    nulo = ps.simula(pop, 6, True, 5, 1)
    fr = {tipo: ps.fronteiras(t1, ps.ALFA, tipo) for tipo in ps.TIPOS}
    r = ps.resumo(sim, fr)
    for tipo in ps.TIPOS:
        d = r["por_fronteira"][tipo]
        assert 0 <= d["parar_na_intermediaria"] <= d["rejeitar_no_total"] <= 1
        assert ps.INTERMEDIARIA <= d["exercicios_esperados"] <= ps.FINAL
    assert np.all(sim["empresa_anos1"] < sim["empresa_anos2"]) and saida.problemas(ps.resumo(nulo, fr)) == []


def _resultado() -> dict[str, object]:
    fr = {tipo: ps.fronteiras(0.6, 0.05, tipo) for tipo in ps.TIPOS}
    um = {"parar_na_intermediaria": 0.4, "rejeitar_na_final": 0.4, "rejeitar_no_total": 0.8,
          "exercicios_esperados": 4.2, "replicas_validas": 100}  # fmt: skip
    zero = um | {"parar_na_intermediaria": 0.01, "rejeitar_na_final": 0.03, "rejeitar_no_total": 0.04}
    ce = {"por_fronteira": {t: um for t in ps.TIPOS}, "fixo_3": 0.71, "fixo_5": 0.84, "correlacao_z1_z2": 0.8,
          "fracao_pela_variancia": 0.58, "empresa_anos_media": {"intermediaria": 7500.0, "final": 12500.0}}  # fmt: skip
    se = ce | {"por_fronteira": {t: zero for t in ps.TIPOS}, "fixo_5": 0.04}
    bl = {"blocos": 10, "minimo": 0.005, "maximo": 0.02, "desvio": 0.004}
    return {
        "id": ps.ID,
        "versao": 1,
        "rotulo": dict(registro.ROTULO),
        "populacao": {"exercicios": [2011, 2024], "empresa_anos": 34984, "companhias": 5959, "positivas": 676},
        "desenho": {"intermediaria": [2025, 2026, 2027], "final": [2025, 2026, 2027, 2028, 2029],
                    "janela_intermediaria_fecha": "2029-04-30", "janela_final_fecha": "2031-04-30",
                    "alfa_unilateral": 0.05, "so_eficacia": True},  # fmt: skip
        "fracao_de_informacao_planejada": 0.6,
        "fronteiras": fr,
        "efeito_de_referencia": 0.0145,
        "blocos": {
            "quantos": 10,
            "primeiro": list(range(2011, 2016)),
            "ultimo": list(range(2020, 2025)),
            "efeito_intermediaria": bl,
            "efeito_final": bl,
        },
        "com_efeito": ce,
        "sem_efeito": se,
        "replicas": 2000,
        "replicas_nulas": 2000,
        "internas": 100,
        "semente": ps.SEMENTE,
    }


def test_bloco_em_pt_e_en() -> None:
    r = _resultado()
    assert saida.problemas(r) == []
    pt, en = ps.bloco(r, "pt"), ps.bloco(r, "en")
    assert pt.startswith(ps.INICIO) and pt.endswith(ps.FIM) and "exploratório, não registrado" in pt
    assert "30/04/2029" in pt and "2031-04-30" in en and "O'Brien-Fleming (Lan-DeMets)" in pt
    assert "só descritivas" in pt and "only tested at the final analysis" in en
    assert numeros(pt, "pt") == numeros(en, "en")
    from tests.test_laboratorio_poder_alerta import _resultado as _alerta

    com = ps.bloco(r, "pt", _alerta([0.34, 0.59, 0.71, 0.77, 0.84]))
    assert "abaixo dos 71% do desenho fixo de 3 exercícios" in com and "de 2011–2013 a 2020–2022" in com
    assert numeros(com, "pt") == numeros(ps.bloco(r, "en", _alerta([0.34, 0.59, 0.71, 0.77, 0.84])), "en")


def test_resultado_real_com_o_bloco_igual_ao_gerado() -> None:
    if not ps.DESTINO.exists():
        pytest.skip("o desenho sequencial ainda não rodou")
    res = json.loads(ps.DESTINO.read_text(encoding="utf-8"))
    alerta = json.loads(pa.DESTINO.read_text(encoding="utf-8"))
    assert saida.problemas(res) == [] and res["rotulo"] == registro.ROTULO
    for lang, caminho in ps.SECOES.items():
        assert ps.bloco(res, lang, alerta) in caminho.read_text(encoding="utf-8")
