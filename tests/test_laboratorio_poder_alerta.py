"""O poder da pergunta principal do teste confirmatório (decisão de Roberto de 30/11/2026, só plano), com dados
sintéticos: os decis iguais aos do US-EXP-005, o sorteio dos grupos, a correção de Holm, a nula, as medidas com o erro
do bootstrap, a simulação, a calibração, a variação entre os blocos de exercícios, o casamento com a tabela do
US-EXP-008 e o bloco gerado em PT e EN (versão 2: de 1 a 5 exercícios, uma principal só e duas secundárias)."""

from __future__ import annotations

import json
import math

import numpy as np
import pandas as pd
import pytest

from chiocca.laboratorio import registro, saida
from chiocca.laboratorio.eua import poder
from chiocca.laboratorio.eua import poder_alerta as pa
from chiocca.laboratorio.eua import us_exp_005 as e5
from tests.test_laboratorio_poder import _resultado as _resultado_c1
from tests.test_laboratorio_us_exp_005 import _base
from tests.test_v2_docs import numeros


def test_decis_iguais_aos_do_us_exp_005_com_empates_e_sem_valor() -> None:
    rng = np.random.default_rng(1)
    s = pd.DataFrame(
        {"exercicio": np.repeat([2011, 2012, 2013], [37, 50, 23]), "v": rng.integers(0, 15, 110).astype(float)}
    )
    s.loc[[3, 40, 90], "v"] = np.nan
    assert (pa.decis(s.exercicio.to_numpy(), s.v.to_numpy()) == e5.decis(s, "v")).all()


def test_indices_de_grupos_contiguos() -> None:
    inicio, tamanho = np.array([0, 2, 5]), np.array([2, 3, 1])
    assert list(pa.indices(inicio, tamanho, np.array([2, 0, 0]))) == [5, 0, 1, 0, 1]


def test_holm_para_duas_perguntas() -> None:
    assert pa.holm(0.01, 0.04) == (True, True)
    assert pa.holm(0.03, 0.04) == (False, False)  # a menor precisa de 2,5%
    assert pa.holm(0.04, 0.02) == (True, True)
    assert pa.holm(0.20, 0.02) == (False, True)
    assert pa.holm(math.nan, 0.01) == (False, False)
    assert math.isclose(pa.p_unilateral(1.6448536269514722, 1.0), 0.05, rel_tol=1e-9)
    assert math.isnan(pa.p_unilateral(1.0, 0.0))


def _pop(n_por_ano: int = 60) -> pd.DataFrame:
    b = _base(n_por_ano=n_por_ano)
    rng = np.random.default_rng(4)
    return e5.universo(b.assign(m_d=np.where(rng.uniform(size=len(b)) < 0.5, rng.normal(-1.5, 1, len(b)), np.nan)))


def test_sem_efeito_guarda_as_positivas_de_cada_exercicio_e_decil() -> None:
    s = _pop()
    ex, alav, y = s.exercicio.to_numpy(), s.alavancagem.to_numpy(float), s.positiva.to_numpy(bool)
    nulo = pa.sem_efeito(ex, alav, y, np.random.default_rng(2))
    dec = pa.decis(ex, alav)
    assert pd.Series(y).groupby([ex, dec]).sum().equals(pd.Series(nulo).groupby([ex, dec]).sum())


def test_medidas_simulacao_calibracao_e_efeitos() -> None:
    pop = pa.Populacao(_pop())
    grupos = pop.grupos((2018, 2019))
    m, ea, pos = pa._replica(pop, grupos, np.random.default_rng(3), False, 10)
    assert set(m) == set(pa.ALERTAS) and ea > 0 and pos >= 0
    assert all(m[a]["erro_bootstrap"] > 0 and m[a]["erro_linearizacao"] > 0 for a in pa.ALERTAS)
    sim = pa.simula(pop, 2, 4, 3, 5, 1)
    for k in ("v1", "d", "v1_holm", "d_holm", "alguma_holm"):
        assert 0 <= sim["poder"][k] <= 1 and 0 <= sim["sem_efeito"][k] <= 1
    assert sim["poder"]["v1_holm"] <= sim["poder"]["v1"] + 1e-12  # Holm nunca rejeita mais que a pergunta sozinha
    cal = pa.calibracao_no_ano(pop, 3, 4, 1)
    assert [c["exercicio"] for c in cal["celulas"]] == list(pa.ANOS) and saida.problemas(cal) == []
    assert saida.problemas(pa.efeitos_por_exercicio(pop)) == []
    entre = pa.entre_blocos(pop, 5)
    assert set(entre) == set(pa.ALERTAS) and all(x["blocos"] == len(pa.ANOS) - 4 for x in entre.values())
    por_ano = pa.efeitos_por_exercicio(pop)["celulas"]
    um = pa.entre_blocos(pop, 1)["v1"]
    assert math.isclose(um["maximo"], max(c["v1"] for c in por_ano))  # blocos de 1 = cada exercício


def test_populacao_casa_com_a_tabela_do_us_exp_008_ou_recusa() -> None:
    t = _base(n_por_ano=10)
    t["amostra"] = ["nao_financeira", "financeira"] * (len(t) // 2)
    nf = t[t.amostra == "nao_financeira"]
    inter = pd.DataFrame({"cik": nf.cd_cvm.to_numpy(), "exercicio": nf.exercicio.to_numpy(), "m_d": 1.0})
    s = pa.populacao(t, inter)
    assert len(s) == len(e5.universo(t)) and (s.m_d == 1.0).all()
    with pytest.raises(SystemExit, match="não casa"):
        pa.populacao(t, inter.iloc[::-1].reset_index(drop=True))


def _resultado(poder_v1: list[float]) -> dict[str, object]:
    desenhos = []
    for i, (k, anos) in enumerate(pa.DESENHOS.items()):
        p = {"v1": poder_v1[i], "d": 0.5, "v1_holm": poder_v1[i] - 0.05, "d_holm": 0.4, "alguma_holm": 0.9}
        p |= {"v1_desvio_da_estimativa": 0.018, "v1_media_do_erro_bootstrap": 0.012}
        p |= {"d_desvio_da_estimativa": 0.03, "d_media_do_erro_bootstrap": 0.02}
        bl = {a: {"blocos": 15 - k, "minimo": -0.004, "maximo": 0.05, "desvio": 0.01} for a in pa.ALERTAS}
        desenhos.append(
            {
                "exercicios": list(anos),
                "ultima_janela_fecha": f"{2026 + k}-04-30",
                "companhias": 5959,
                "empresa_anos_media": 2500.0 * k,
                "positivas_media": 48.0 * k,
                "poder": p,
                "sem_efeito": {"v1": 0.05, "d": 0.04, "v1_holm": 0.03, "d_holm": 0.02, "alguma_holm": 0.05},
                "entre_blocos": bl,
            }
        )
    return {
        "id": pa.ID,
        "versao": pa.VERSAO,
        "rotulo": dict(registro.ROTULO),
        "conferencia_com_a_v1": {"desenhos_iguais": True, "calibracao_igual": True, "efeitos_iguais": True},
        "populacao": {"exercicios": [2011, 2024], "empresa_anos": 34984, "companhias": 5959, "positivas": 676},
        "efeitos": {"celulas": [{"alerta": a, "companhias": 5959, "efeito": 0.0145} for a in pa.ALERTAS],
                    "celulas_em_outros": 0, "celulas_suprimidas": 0},  # fmt: skip
        "efeitos_por_exercicio": {
            "celulas": [{"exercicio": a, "companhias": 400, "v1": 0.001 * (a - 2015), "d": 0.002} for a in pa.ANOS],
            "celulas_em_outros": 0,
            "celulas_suprimidas": 0,
        },
        "calibracao_no_ano": {"celulas": [], "celulas_em_outros": 0, "celulas_suprimidas": 0,
                              "razao_media": {"v1_bootstrap": 1.01, "v1_linearizacao": 1.2, "d_bootstrap": 0.98,
                                              "d_linearizacao": 1.3}},  # fmt: skip
        "desenhos": {"celulas": desenhos, "celulas_em_outros": 0, "celulas_suprimidas": 0},
        "replicas": 1000,
        "replicas_nulas": 500,
        "replicas_no_ano": 100,
        "internas": 100,
        "semente": pa.SEMENTE,
    }


def test_conclusao_e_bloco_em_pt_e_en() -> None:
    c1 = _resultado_c1({m: [0.26, 0.47, 0.6, 0.7, 0.75] for m in ("precisao", "dr_decis", "logistica")})
    r = _resultado([0.34, 0.59, 0.71, 0.82, 0.88])
    assert pa.conclusao(r) == 3 and pa.conclusao(_resultado([0.3, 0.4, 0.5, 0.6, 0.7])) is None
    assert saida.problemas(r) == []
    pt, en = pa.bloco(r, "pt", c1), pa.bloco(r, "en", c1)
    assert pt.startswith(pa.INICIO) and pt.endswith(pa.FIM) and "exploratório, não registrado" in pt
    assert numeros(pt, "pt") == numeros(en, "en")
    assert "2025 a 2029" in pt and "30/04/2031" in pt and "2031-04-30" in en
    assert "tem os exercícios 2025 a 2028: 82%" in pt and "Holm" not in pt  # uma principal só, sem Holm
    assert "um nulo aparece em 66% das vezes" in pt  # 1 − 34%, com 2025 sozinho
    assert "+4,48 p.p. ou mais" in pt and "abaixo de +1,97 p.p." in pt  # (1,645 + 0,842) × 0,018 e 1,645 × 0,012
    assert "| 2025 a 2029 | 10 | -0,40 p.p. a +5,00 p.p. | 1,00 p.p. | 1,50 |" in pt  # blocos, desvio, razão
    nenhum = pa.bloco(_resultado([0.3, 0.4, 0.5, 0.6, 0.7]), "pt", c1)
    assert "nenhum desenho de 1 a 5 exercícios chega a 80%" in nenhum and "o maior é o de 2025 a 2029, 70%" in nenhum
    assert "| 75% |" in pt and "| — |" in pa.bloco(r, "pt")  # sem o resultado da C1, a coluna fica vazia


def test_resultado_real_com_o_bloco_igual_ao_gerado() -> None:
    if not pa.DESTINO.exists():
        pytest.skip("o cálculo de poder da pergunta principal ainda não rodou")
    res = json.loads(pa.DESTINO.read_text(encoding="utf-8"))
    c1 = json.loads(poder.DESTINO.read_text(encoding="utf-8"))
    assert saida.problemas(res) == [] and res["rotulo"] == registro.ROTULO
    assert poder.repetiu(res) and poder.repetiu(c1)  # os desenhos de 1 a 3 exercícios iguais aos da versão 1
    for lang, caminho in pa.SECOES.items():
        assert pa.bloco(res, lang, c1) in caminho.read_text(encoding="utf-8")
