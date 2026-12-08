"""O R2a como secundária candidata (pedido de Roberto de 07/12/2026, só plano), com dados sintéticos: a correção de
Holm para k perguntas, o alerta do R2a por exercício × setor, a logística da C1 igual à do PODER v2, o casamento com as
tabelas intermediárias, a simulação com as famílias, a sobreposição sem o desfecho e o bloco gerado em PT e EN."""

from __future__ import annotations

import json
import math

import numpy as np
import pandas as pd
import pytest

from chiocca.laboratorio import registro, saida
from chiocca.laboratorio.eua import poder
from chiocca.laboratorio.eua import poder_alerta as pa
from chiocca.laboratorio.eua import poder_r2a as pr
from chiocca.laboratorio.eua import us_exp_005 as e5
from tests.test_laboratorio_us_exp_005 import _base
from tests.test_v2_docs import numeros


def test_holm_para_k_perguntas_igual_ao_de_duas() -> None:
    for p in [(0.01, 0.04), (0.03, 0.04), (0.04, 0.02), (0.20, 0.02), (math.nan, 0.01)]:
        assert tuple(pr.holm(list(p))) == pa.holm(*p)
    assert pr.holm([0.01, 0.02, 0.04]) == [True, True, True]
    assert pr.holm([0.02, 0.01, 0.2]) == [True, True, False]
    assert pr.holm([0.02, 0.03, 0.04]) == [False, False, False]  # a menor precisa de 5%/3
    assert pr.holm([0.01, math.nan, 0.01]) == [False, False, False]


def _s(n_por_ano: int = 100) -> pd.DataFrame:
    b = _base(n_por_ano=n_por_ano)
    rng = np.random.default_rng(11)
    b = b.assign(
        sic=rng.choice([2834, 3674, 7372, 1311, 9999], size=len(b)).astype(float),
        m_d=np.where(rng.uniform(size=len(b)) < 0.5, rng.normal(-1.5, 1, len(b)), np.nan),
        r2a=np.where(rng.uniform(size=len(b)) < 0.9, rng.normal(0, 0.05, len(b)), np.nan),
    )
    s = e5.universo(b)
    return s.assign(alerta_r2a=pr.alerta_r2a(s, s.r2a.to_numpy(float)))


def test_alerta_do_r2a_e_o_decil_superior_de_cada_celula() -> None:
    s = _s()
    a, r2a = s.alerta_r2a.to_numpy(bool), s.r2a.to_numpy(float)
    assert not a[np.isnan(r2a)].any()
    for _, g in s[~np.isnan(r2a)].groupby(["exercicio", s.sic.map(lambda x: str(int(x))[:2])]):
        if g.cd_cvm.nunique() >= 5:
            topo = g.alerta_r2a.to_numpy(bool)
            assert topo.sum() >= 1 and g.r2a[topo].min() >= g.r2a[~topo].max()


def test_logistica_da_c1_igual_a_do_poder_v2() -> None:
    s = _s()
    grupo = s.cd_cvm.to_numpy()
    esperado = poder.medidas(s, grupo)["logistica"]
    obtido = pr.logistica_c1(
        s.exercicio.to_numpy(int),
        s.alavancagem.to_numpy(float),
        s[pr.COLUNAS_C1].to_numpy(float),
        s.positiva.to_numpy(bool),
        grupo,
    )
    assert np.allclose(obtido, esperado, rtol=1e-9)
    assert all(
        math.isnan(x)
        for x in pr.logistica_c1(
            s.exercicio.to_numpy(int)[:5],
            s.alavancagem.to_numpy(float)[:5],
            s[pr.COLUNAS_C1].to_numpy(float)[:5],
            np.zeros(5, bool),
            grupo[:5],
        )
    )


def test_populacao_casa_as_tabelas_intermediarias_e_recusa_o_que_nao_casa() -> None:
    t = _base(n_por_ano=20).assign(sic=2834.0)
    t.loc[t.index[:7], "amostra"] = "financeira"
    nf = t[t.amostra == "nao_financeira"]
    inter8 = pd.DataFrame({"cik": nf.cd_cvm, "exercicio": nf.exercicio, "m_d": -2.0}).reset_index(drop=True)
    inter6 = pd.DataFrame({"linha": nf.index, "cik": nf.cd_cvm, "exercicio": nf.exercicio, "R2a": nf.TATA})
    s = pr.populacao(t, inter8, inter6)
    assert len(s) == len(e5.universo(t)) and np.allclose(s.r2a, t.loc[s.linha, "TATA"].to_numpy())
    assert s.alerta_r2a.dtype == bool and (s.m_d == -2.0).all()
    with pytest.raises(SystemExit):
        pr.populacao(t, inter8, inter6.assign(cik=inter6.cik + 1))


def test_simulacao_com_as_familias() -> None:
    pop = pr.Populacao(_s(60))
    r = pr.simula(pop, pa.ANOS, 2, 8, 5, 4, 1)
    assert set(r["poder"]) == set(pr.PERGUNTAS) == set(r["sem_efeito"])
    for nome, qs in pr.FAMILIAS.items():
        f = r["familias"][nome]
        assert set(f["poder"]) == set(qs)
        assert all(f["poder"][q] <= f["alguma"] <= 1 for q in qs) and 0 <= f["alguma_sem_efeito"] <= 1
        assert all(f["poder"][q] <= r["poder"][q] + 1e-12 for q in qs)  # Holm nunca rejeita mais que sozinha
    assert set(r["correlacoes"]) == {"c1_r2a", "c1_d", "r2a_d"} and r["empresa_anos_media"] > 0


def test_sobreposicao_sem_o_desfecho() -> None:
    s = _s()
    r2a = s.r2a.to_numpy(float)
    igual = pr.sobreposicao(s, r2a, r2a)
    assert igual["total"] == 1.0 and saida.problemas(igual) == []
    oposto = pr.sobreposicao(s, r2a, -r2a)
    assert oposto["total"] < 0.2 and all(c["topo"] == math.ceil(0.05 * 100) for c in oposto["celulas"])


def _desenho(m: str, k: int) -> dict[str, object]:
    fam = {
        n: {"poder": {q: 0.3 + 0.01 * k for q in qs}, "alguma": 0.6, "alguma_sem_efeito": 0.04}
        for n, qs in pr.FAMILIAS.items()
    }
    return {
        "moldura": m,
        "exercicios": list(poder.DESENHOS[k]),
        "companhias": 4000,
        "janela_fecha": poder.fecha_janela(poder.DESENHOS[k][-1]).isoformat(),
        "poder": {"c1": 0.2 + 0.1 * k, "r2a": 0.15 + 0.1 * k, "d": 0.1 + 0.1 * k},
        "sem_efeito": {"c1": 0.03, "r2a": 0.02 + 0.001 * k, "d": 0.01},
        "replicas_validas": dict.fromkeys(pr.PERGUNTAS, 2000),
        "familias": fam,
        "correlacoes": {"c1_r2a": 0.31, "c1_d": 0.12, "r2a_d": 0.05},
        "empresa_anos_media": 2500.0 * k,
        "positivas_media": 49.0 * k,
    }


def _resultado() -> dict[str, object]:
    return {
        "id": pr.ID,
        "versao": 1,
        "rotulo": dict(registro.ROTULO),
        "usa_desfecho": True,
        "populacao": {
            "exercicios": [2011, 2024],
            "empresa_anos": 34984,
            "companhias": 5959,
            "positivas": 676,
            "com_r2a": 30000,
            "alerta_r2a": 3100,
        },
        "efeitos": {
            "celulas": [
                {
                    "moldura": "2011_2024",
                    "companhias": 5959,
                    "empresa_anos": 34984,
                    "positivas": 676,
                    "r2a": 0.0165,
                    "d": 0.0209,
                    "c1": 0.55,
                    "c1_erro": 0.2,
                },
                {
                    "moldura": "2018_2024",
                    "companhias": 3924,
                    "empresa_anos": 16894,
                    "positivas": 309,
                    "r2a": 0.012,
                    "d": 0.015,
                    "c1": 0.8014,
                    "c1_erro": 0.33,
                },
            ],
            "celulas_em_outros": 0,
            "celulas_suprimidas": 0,
        },
        "sobreposicao": {
            "celulas": [
                {"exercicio": a, "companhias": 120, "topo": 125, "fracao": 0.1 + 0.01 * (a - 2011)}
                for a in range(2011, 2025)
            ],
            "celulas_em_outros": 0,
            "celulas_suprimidas": 0,
            "total": 0.17,
        },
        "desenhos": {
            "celulas": [_desenho(m, k) for m in pr.MOLDURAS for k in poder.DESENHOS],
            "celulas_em_outros": 0,
            "celulas_suprimidas": 0,
        },
        "replicas": 2000,
        "replicas_nulas": 1000,
        "internas": 100,
        "semente": pr.SEMENTE,
    }


def test_bloco_em_pt_e_en() -> None:
    r = _resultado()
    assert saida.problemas(r) == []
    pt, en = pr.bloco(r, "pt"), pr.bloco(r, "en")
    assert pt.startswith(pr.INICIO) and pt.endswith(pr.FIM) and "exploratório, não registrado" in pt
    assert "exploratory, not registered" in en and "31/03/2027" in pt and "2027-03-31" in en
    assert numeros(pt, "pt") == numeros(en, "en")
    assert "as secundárias são {C1, R2a}, com Holm a 5%" in pt and "the secondary questions are {C1, R2a}" in en
    assert "{C1, R2a, (d)}" in pt and "+1,65 p.p." in pt and "+0.80" in en and "17%" in pt
    assert pt.count("\n| 2025") == 5 and "| 2025 a 2029 |" in pt  # uma linha por desenho


def test_resultado_real_com_o_bloco_igual_ao_gerado() -> None:
    if not pr.DESTINO.exists():
        pytest.skip("o poder do R2a ainda não rodou")
    res = json.loads(pr.DESTINO.read_text(encoding="utf-8"))
    assert saida.problemas(res) == [] and res["rotulo"] == registro.ROTULO
    for lang, caminho in pr.SECOES.items():
        assert pr.bloco(res, lang) in caminho.read_text(encoding="utf-8")


def test_rascunho_das_secundarias_com_os_numeros_do_resultado() -> None:
    """As secundárias {C1, R2a} no rascunho do pré-registro (seção 10, PT e EN): o poder da família com 5 exercícios, as
    taxas sem efeito e a correlação, com os números do resultado; e a decisão de Roberto de 07/12/2026 de nenhum fator
    de escala nas secundárias, com o motivo em uma frase e as taxas da família sem efeito."""
    if not pr.DESTINO.exists():
        pytest.skip("o poder do R2a ainda não rodou")
    res = json.loads(pr.DESTINO.read_text(encoding="utf-8"))
    cel = {(c["moldura"], len(c["exercicios"])): c for c in res["desenhos"]["celulas"]}
    inicio = {
        "pt": "**as secundárias (decisão de Roberto de 07/12/2026): a família {C1, R2a}, com Holm a 5%.**",
        "en": "**the secondary questions (Roberto's decision of 2026-12-07): the family {C1, R2a}, with Holm at 5%.**",
    }
    fim = {
        "pt": "**a correção de escala nas secundárias (decisão de Roberto de 07/12/2026): nenhum fator.**",
        "en": "**the scale correction in the secondary questions (Roberto's decision of 2026-12-07): no factor.**",
    }
    motivo = {
        "pt": (
            "Motivo: os fatores foram estimados para a estatística da principal, e a família {C1, R2a} rejeitou em ",
            " e ",
            " das réplicas sem efeito.",
        ),
        "en": (
            "Reason: the factors were estimated for the statistic of the main question, and the family {C1, R2a} "
            "rejected in ",
            " and ",
            " of the replicates without an effect.",
        ),
    }
    for lang, caminho in pr.SECOES.items():
        texto = caminho.read_text(encoding="utf-8")
        assert texto.count(inicio[lang]) == 1 and texto.count(fim[lang]) == 1
        trecho = texto[texto.index(inicio[lang]) : texto.index("\n", texto.index(fim[lang]))]
        esperados = []
        for m in pr.MOLDURAS:
            f = cel[(m, 5)]["familias"]["c1_r2a"]
            esperados += [poder._poder(f["poder"]["r2a"], lang), poder._poder(f["poder"]["c1"], lang)]
            esperados += [poder._poder(f["alguma"], lang), poder._taxa(f["alguma_sem_efeito"], lang)]
        esperados.append(pr._r(cel[("2011_2024", 5)]["correlacoes"]["c1_r2a"], lang))
        assert all(e in trecho for e in esperados), (lang, [e for e in esperados if e not in trecho])
        assert "`c8e40fe`" in trecho and "US-EXP-006-v2.md" in trecho
        sem = [poder._taxa(cel[(m, 5)]["familias"]["c1_r2a"]["alguma_sem_efeito"], lang) for m in pr.MOLDURAS]
        a, e, b = motivo[lang]
        assert a + sem[0] + e + sem[1] + b in trecho.split(fim[lang])[1]
