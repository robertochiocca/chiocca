"""O cálculo de poder do teste confirmatório (pedido de Roberto de 30/11/2026, só plano), com dados sintéticos: as
datas das janelas, o erro agrupado de uma soma contra a conta à mão, a DR nos decis igual à do US-EXP-005, as três
medidas, a simulação, a proposta de desenho e o bloco gerado da seção 10 em PT e EN."""

from __future__ import annotations

import json
import math
from datetime import date

import numpy as np
import pytest

from chiocca.laboratorio import registro, saida
from chiocca.laboratorio.eua import poder as p
from chiocca.laboratorio.eua import us_exp_005 as e5
from tests.test_laboratorio_us_exp_005 import _base
from tests.test_v2_docs import numeros


def test_datas_das_janelas_pelas_regras_registradas() -> None:
    assert [p.fecha_janela(a) for a in (2025, 2026, 2027)] == [date(2027, 4, 30), date(2028, 4, 30), date(2029, 4, 30)]
    assert p.blocos((2018, 2019, 2020), 2) == [(2018, 2019), (2019, 2020)]


def test_erro_de_soma_contra_a_conta_a_mao() -> None:
    # somas por grupo 1, 1 e 0: média 2/3, desvios ao quadrado 2/9 + 4/9; com c/(c−1) = 3/2, a variância é 1
    assert math.isclose(p.erro_de_soma(np.array([1.0, 0.0, 1.0, 0.0]), np.array([0, 0, 1, 2])), 1.0)
    assert math.isnan(p.erro_de_soma(np.array([1.0]), np.array([0])))


def test_dr_nos_decis_igual_a_do_us_exp_005() -> None:
    rng = np.random.default_rng(5)
    dec = rng.integers(-1, 10, size=400)
    alerta = rng.uniform(size=400) < 0.2
    y = rng.uniform(size=400) < 0.1
    est, erro = p.dr_nos_decis(dec, alerta, y, np.arange(400) % 50)
    assert math.isclose(est, e5.dr_nos_decis(dec, alerta, y)[0](np.arange(400)))
    assert erro > 0


def test_medidas_e_simulacao_com_dados_sinteticos() -> None:
    pop = p.populacao(_base(n_por_ano=60))
    assert set(pop.exercicio) == set(p.ANOS_DA_MEDIDA)
    res = p.medidas(pop, pop.cd_cvm.to_numpy())
    assert set(res) == set(p.MEDIDAS) and all(math.isfinite(x) for par in res.values() for x in par)
    sim = p.simula(pop, 2, 8, 1)
    for m in p.MEDIDAS:
        assert 0 <= sim[m]["poder"] <= 1 and sim[m]["replicas_validas"] <= 8
        assert math.isclose(sim[m]["efeito_minimo_80"], (p.Z95 + p.Z80) * sim[m]["desvio_da_estimativa"])
    assert sim["empresa_anos_media"] > 0


def _resultado(poderes: dict[str, list[float]]) -> dict[str, object]:
    desenhos = []
    for i, (k, anos) in enumerate(p.DESENHOS.items()):
        cel: dict[str, object] = {
            "exercicios": list(anos),
            "ultima_janela_fecha": p.fecha_janela(anos[-1]).isoformat(),
            "companhias": 3924,
            "empresa_anos_media": 2413.0 * k,
            "positivas_media": 44.0 * k,
        }
        for m in p.MEDIDAS:
            cel[m] = {
                "poder": poderes[m][i],
                "efeito_minimo_80": 0.03 / k,
                "limite_superior_tipico_sem_efeito": 0.02 / k,
            }
        desenhos.append(cel)
    efeitos = [{"medida": m, "companhias": 3924, "efeito": 0.02, "erro_agrupado": 0.01, "limite_inferior": 0.0}
               for m in p.MEDIDAS]  # fmt: skip
    return {
        "id": p.ID,
        "rotulo": dict(registro.ROTULO),
        "populacao": {"exercicios": [2018, 2024], "empresa_anos": 16894, "companhias": 3924, "positivas": 309},
        "efeitos": {"celulas": efeitos, "celulas_em_outros": 0, "celulas_suprimidas": 0},
        "conferencia_da_linearizacao": {
            "precisao": {"linearizacao": -0.007, "bootstrap": -0.0071},
            "dr_decis": {"linearizacao": 0.012, "bootstrap": 0.0124},
        },
        "desenhos": {"celulas": desenhos, "celulas_em_outros": 0, "celulas_suprimidas": 0},
        "replicas": 2000,
        "semente": p.SEMENTE,
    }


def test_proposta_de_desenho() -> None:
    r = _resultado({"precisao": [0.1, 0.2, 0.3], "dr_decis": [0.5, 0.82, 0.9], "logistica": [0.4, 0.85, 0.95]})
    assert p.conclusao(r) == {"alcanca": True, "medida": "logistica", "desenho": 1}  # empate: o maior poder
    r = _resultado({"precisao": [0.1, 0.2, 0.3], "dr_decis": [0.5, 0.6, 0.7], "logistica": [0.4, 0.5, 0.75]})
    assert p.conclusao(r) == {"alcanca": False, "medida": "logistica", "desenho": 2}


def test_bloco_em_pt_e_en_com_os_mesmos_numeros_e_as_marcas() -> None:
    r = _resultado({"precisao": [0.1, 0.2, 0.3], "dr_decis": [0.5, 0.82, 0.9], "logistica": [0.4, 0.6, 0.7]})
    assert saida.problemas(r) == []
    pt, en = p.bloco(r, "pt"), p.bloco(r, "en")
    assert pt.startswith(p.INICIO) and pt.endswith(p.FIM) and "exploratório, não registrado" in pt
    assert "2025 e 2026" in pt and "2025 a 2027" in pt and "2025 and 2026" in en
    assert numeros(pt, "pt") == numeros(en, "en")
    assert set(p.SECOES.values()) == set(saida.PROPOSTAS)


def test_resultado_real_com_o_bloco_igual_ao_gerado() -> None:
    if not p.DESTINO.exists():
        pytest.skip("o cálculo de poder ainda não rodou")
    res = json.loads(p.DESTINO.read_text(encoding="utf-8"))
    assert saida.problemas(res) == [] and res["rotulo"] == registro.ROTULO
    for lang, caminho in p.SECOES.items():
        texto = caminho.read_text(encoding="utf-8")
        assert p.bloco(res, lang) in texto
