"""O cálculo de poder do teste confirmatório (pedido de Roberto de 30/11/2026, só plano), com dados sintéticos: as
datas das janelas, o erro agrupado de uma soma contra a conta à mão, a DR nos decis igual à do US-EXP-005, as três
medidas, a simulação, a variação entre os blocos de exercícios, a conferência com a versão 1 e o bloco gerado da seção
10 em PT e EN (versão 2, de 1 a 5 exercícios, com a C1 como secundária)."""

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
    assert p.DESENHOS[5] == (2025, 2026, 2027, 2028, 2029) and p.fecha_janela(2029) == date(2031, 4, 30)
    assert len(p.blocos(p.ANOS_DA_MEDIDA, 4)) == 4 and len(p.blocos(p.ANOS_DA_MEDIDA, 5)) == 3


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
    sim = p.simula(pop, 2, 8, 1, replicas_nulas=6)
    for m in p.MEDIDAS:
        assert 0 <= sim[m]["poder"] <= 1 and sim[m]["replicas_validas"] <= 8
        assert 0 <= sim[m]["tamanho_sem_efeito"] <= 1 and sim[m]["replicas_nulas_validas"] <= 6
        assert math.isclose(sim[m]["efeito_minimo_80"], (p.Z95 + p.Z80) * sim[m]["desvio_da_estimativa"])
    assert sim["empresa_anos_media"] > 0


def test_sem_efeito_guarda_as_positivas_de_cada_exercicio_e_decil() -> None:
    pop = p.populacao(_base(n_por_ano=60))
    nula = p.sem_efeito(pop, np.random.default_rng(3))
    dec = e5.decis(pop, "alavancagem")
    antes = pop.positiva.groupby([pop.exercicio, dec]).sum()
    assert antes.equals(nula.positiva.groupby([nula.exercicio, dec]).sum())
    assert (nula.drop(columns="positiva") == pop.drop(columns="positiva")).all().all()


def test_calibracao_e_efeitos_por_exercicio() -> None:
    pop = p.populacao(_base(n_por_ano=60))
    cal = p.calibracao_no_ano(pop, 5, 1)
    assert [c["exercicio"] for c in cal["celulas"]] == list(p.ANOS_DA_MEDIDA)
    assert set(cal["razao_media"]) == set(p.MEDIDAS)
    por_ano = p.efeitos_por_exercicio(pop)
    assert saida.problemas(cal) == [] and saida.problemas(por_ano) == []
    assert all(set(p.MEDIDAS) <= set(c) for c in por_ano["celulas"])
    entre = p.entre_blocos(pop, 5)
    assert set(entre) == set(p.MEDIDAS) and all(x["blocos"] == 3 for x in entre.values())
    assert all(x["minimo"] <= x["maximo"] for x in entre.values()) and saida.problemas(entre) == []
    um = p.entre_blocos(pop, 1)["logistica"]
    assert um["blocos"] == len(p.ANOS_DA_MEDIDA)
    assert math.isclose(um["maximo"], max(c["logistica"] for c in por_ano["celulas"]))  # blocos de 1 = cada exercício


def test_resumo_dos_blocos_e_conferencia_com_a_versao_anterior() -> None:
    r = p.resumo_dos_blocos([0.01, 0.03, 0.02])
    assert r["blocos"] == 3 and r["minimo"] == 0.01 and r["maximo"] == 0.03 and math.isclose(r["desvio"], 0.01)
    assert math.isnan(p.resumo_dos_blocos([0.02])["desvio"])
    antigos = [{"poder": 0.25, "x": [1, 2]}]
    assert p.repete([{"poder": 0.25, "x": [1, 2], "novo": 3}, {"poder": 0.5}], antigos)
    assert not p.repete([{"poder": 0.26, "x": [1, 2]}], antigos)
    assert not p.repete([], antigos)
    assert p.repetiu({"conferencia_com_a_v1": {"a": True, "b": True}})
    assert not p.repetiu({"conferencia_com_a_v1": {"a": True, "b": False}}) and not p.repetiu({})


def _resultado(
    poderes: dict[str, list[float]], razao: dict[str, float] | None = None, tamanho: float = 0.05
) -> dict[str, object]:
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
                "tamanho_sem_efeito": tamanho,
                "desvio_da_estimativa": 0.4 / k,
                "media_do_erro_agrupado": 0.3 / k,
            }
        cel["entre_blocos"] = {
            m: {"blocos": 8 - k, "minimo": -0.2, "maximo": 1.5, "desvio": 0.5 if k < 7 else math.nan} for m in p.MEDIDAS
        }
        desenhos.append(cel)
    efeitos = [{"medida": m, "companhias": 3924, "efeito": 0.02, "erro_agrupado": 0.01, "limite_inferior": 0.0}
               for m in p.MEDIDAS]  # fmt: skip
    return {
        "id": p.ID,
        "versao": p.VERSAO,
        "rotulo": dict(registro.ROTULO),
        "conferencia_com_a_v1": {"desenhos_iguais": True, "calibracao_igual": True},
        "populacao": {"exercicios": [2018, 2024], "empresa_anos": 16894, "companhias": 3924, "positivas": 309},
        "efeitos": {"celulas": efeitos, "celulas_em_outros": 0, "celulas_suprimidas": 0},
        "conferencia_da_linearizacao": {
            "precisao": {"linearizacao": -0.007, "bootstrap": -0.0071},
            "dr_decis": {"linearizacao": 0.012, "bootstrap": 0.0124},
        },
        "desenhos": {"celulas": desenhos, "celulas_em_outros": 0, "celulas_suprimidas": 0},
        "calibracao_no_ano": {
            "celulas": [],
            "celulas_em_outros": 0,
            "celulas_suprimidas": 0,
            "razao_media": razao or {m: 1.0 for m in p.MEDIDAS},
        },
        "efeitos_por_exercicio": {
            "celulas": [
                {"exercicio": a, "companhias": 500, **{m: 0.01 * (a - 2020) for m in p.MEDIDAS}}
                for a in p.ANOS_DA_MEDIDA
            ],
            "celulas_em_outros": 0,
            "celulas_suprimidas": 0,
        },
        "replicas": 2000,
        "replicas_nulas": 1000,
        "replicas_no_ano": 300,
        "semente": p.SEMENTE,
    }


def test_medidas_com_o_teste_calibrado() -> None:
    poderes = {m: [0.1, 0.2, 0.3, 0.4, 0.5] for m in p.MEDIDAS}
    r = _resultado(poderes, razao={"precisao": 1.0, "dr_decis": 1.5, "logistica": 1.05})
    assert p.calibradas(r) == ["precisao", "logistica"]
    assert p.calibradas(_resultado(poderes, tamanho=0.09)) == []


def test_bloco_em_pt_e_en_com_os_mesmos_numeros_e_as_marcas() -> None:
    r = _resultado({m: [0.1, 0.2, 0.3, 0.4, 0.5] for m in p.MEDIDAS} | {"logistica": [0.26, 0.47, 0.6, 0.7, 0.75]})
    assert saida.problemas(r) == []
    pt, en = p.bloco(r, "pt"), p.bloco(r, "en")
    assert pt.startswith(p.INICIO) and pt.endswith(p.FIM) and "exploratório, não registrado" in pt
    assert "2025 e 2026" in pt and "2025 a 2029" in pt and "2025 and 2026" in en and "2025 to 2029" in en
    assert "o poder dela vai de 26% com 2025 a 75% com 2025 a 2029" in pt and "repetem exatamente" in pt
    assert "PODER-v2.json" in pt and "Proposta de desenho" not in pt
    sem = dict(r, conferencia_com_a_v1={"desenhos_iguais": False, "calibracao_igual": True})
    assert "não repetiram" in p.bloco(sem, "pt")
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
