"""O poder da pergunta principal do teste confirmatório (decisão de Roberto de 30/11/2026, só plano), com dados
sintéticos: os decis iguais aos do US-EXP-005, o sorteio dos grupos, a correção de Holm, a nula, as medidas com o erro
do bootstrap, a simulação, a calibração, o casamento com a tabela do US-EXP-008 e o bloco gerado em PT e EN."""

from __future__ import annotations

import json
import math

import numpy as np
import pandas as pd
import pytest

from chiocca.laboratorio import registro, saida
from chiocca.laboratorio.eua import poder_alerta as pa
from chiocca.laboratorio.eua import us_exp_005 as e5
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


def test_populacao_casa_com_a_tabela_do_us_exp_008_ou_recusa() -> None:
    t = _base(n_por_ano=10)
    t["amostra"] = ["nao_financeira", "financeira"] * (len(t) // 2)
    nf = t[t.amostra == "nao_financeira"]
    inter = pd.DataFrame({"cik": nf.cd_cvm.to_numpy(), "exercicio": nf.exercicio.to_numpy(), "m_d": 1.0})
    s = pa.populacao(t, inter)
    assert len(s) == len(e5.universo(t)) and (s.m_d == 1.0).all()
    with pytest.raises(SystemExit, match="não casa"):
        pa.populacao(t, inter.iloc[::-1].reset_index(drop=True))


def _resultado(poder_v1: list[float], poder_v1_holm: list[float]) -> dict[str, object]:
    desenhos = []
    for i, (k, anos) in enumerate(pa.DESENHOS.items()):
        p = {"v1": poder_v1[i], "d": 0.5, "v1_holm": poder_v1_holm[i], "d_holm": 0.4, "alguma_holm": 0.9}
        p |= {"v1_desvio_da_estimativa": 0.018, "v1_media_do_erro_bootstrap": 0.012}
        p |= {"d_desvio_da_estimativa": 0.03, "d_media_do_erro_bootstrap": 0.02}
        desenhos.append(
            {
                "exercicios": list(anos),
                "ultima_janela_fecha": f"{2026 + k}-04-30",
                "companhias": 5959,
                "empresa_anos_media": 2500.0 * k,
                "positivas_media": 48.0 * k,
                "poder": p,
                "sem_efeito": {"v1": 0.05, "d": 0.04, "v1_holm": 0.03, "d_holm": 0.02, "alguma_holm": 0.05},
            }
        )
    return {
        "id": pa.ID,
        "rotulo": dict(registro.ROTULO),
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
    r = _resultado([0.5, 0.82, 0.9], [0.4, 0.7, 0.85])
    assert pa.conclusao(r) == {"so_v1": 1, "com_holm": 2}
    assert pa.conclusao(_resultado([0.5, 0.6, 0.7], [0.4, 0.5, 0.6])) == {"so_v1": None, "com_holm": None}
    assert saida.problemas(r) == []
    pt, en = pa.bloco(r, "pt"), pa.bloco(r, "en")
    assert pt.startswith(pa.INICIO) and pt.endswith(pa.FIM) and "exploratório, não registrado" in pt
    assert "só descrevem e não decidem nada" in pt and "only describe and decide nothing" in en
    assert numeros(pt, "pt") == numeros(en, "en")
    assert "1,50 a 1,50 vezes o erro médio do bootstrap no v1" in pt  # 0,018 ÷ 0,012, entre as réplicas
    nenhum = pa.bloco(_resultado([0.5, 0.6, 0.7], [0.4, 0.5, 0.6]), "pt")
    assert "acima de três" in nenhum and "60% ao v1, 40% à (d) e 90% a pelo menos uma" in nenhum
    um = pa.bloco(_resultado([0.85, 0.9, 0.95], [0.81, 0.9, 0.95]), "pt")
    assert "só descrevem" not in um  # com um exercício só, não há leitura intermediária


def test_resultado_real_com_o_bloco_igual_ao_gerado() -> None:
    if not pa.DESTINO.exists():
        pytest.skip("o cálculo de poder da pergunta principal ainda não rodou")
    res = json.loads(pa.DESTINO.read_text(encoding="utf-8"))
    assert saida.problemas(res) == [] and res["rotulo"] == registro.ROTULO
    for lang, caminho in pa.SECOES.items():
        assert pa.bloco(res, lang) in caminho.read_text(encoding="utf-8")
