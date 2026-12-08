"""A calibração do erro do desenho sequencial (pedido de Roberto de 07/12/2026, só plano), com dados sintéticos: as
reamostragens encaixadas (as primeiras iguais às de uma execução menor), a razão contra valores conhecidos, a regra do
diagnóstico escrita antes, a simulação e o resumo, e o bloco gerado em PT e EN."""

from __future__ import annotations

import json
import math

import numpy as np
import pytest

from chiocca.laboratorio import registro, saida
from chiocca.laboratorio.eua import poder_alerta as pa
from chiocca.laboratorio.eua import poder_calibracao as pc
from chiocca.laboratorio.eua import poder_sequencial as ps
from tests.test_laboratorio_poder_alerta import _pop
from tests.test_v2_docs import numeros


def _amostra() -> tuple[np.ndarray, ...]:
    s = _pop()
    pop = pa.Populacao(s)
    idx, inicio, tamanho = pop.amostra(pop.grupos(tuple(range(2011, 2016))), np.random.default_rng(3))
    return pop.ex[idx], pop.alav[idx], pop.alertas["v1"][idx], pop.y[idx], inicio, tamanho


def test_as_primeiras_reamostragens_sao_as_de_uma_execucao_menor() -> None:
    ex, alav, alerta, y, inicio, tamanho = _amostra()
    longa = pc.estimativas(ex, alav, alerta, y, inicio, tamanho, 12, np.random.default_rng(5))
    curta = pc.estimativas(ex, alav, alerta, y, inicio, tamanho, 4, np.random.default_rng(5))
    assert len(longa) == 12 and np.array_equal(longa[:4], curta, equal_nan=True)
    # e o desvio das primeiras é o do bootstrap de poder_alerta com o mesmo sorteio
    boot = pa.erro_bootstrap(ex, alav, {"v1": alerta}, y, inicio, tamanho, 4, np.random.default_rng(5))["v1"]
    assert math.isclose(pc._desvio(curta), boot, rel_tol=1e-12)


def test_razao_dentro_dos_blocos_com_valores_conhecidos() -> None:
    # dois blocos com médias diferentes e o mesmo desvio: a diferença entre os blocos não entra
    efeito = np.array([1.0, 3.0, 11.0, 13.0, np.nan])
    erro = np.array([2.0, 2.0, 2.0, 2.0, 2.0])
    bloco = np.array([0.0, 0.0, 1.0, 1.0, 1.0])
    r = pc.razao(efeito, erro, bloco)
    assert r["graus_de_liberdade"] == 2
    assert math.isclose(r["razao"], math.sqrt(4.0 / 2) / 2.0)
    assert math.isclose(r["inferior"], r["razao"] * (1 - pc.Z975 / 2)) and r["superior"] > r["razao"]
    assert math.isnan(pc.razao(efeito[:2], erro[:2], bloco[:2])["razao"])  # graus de liberdade de menos


def test_regra_do_diagnostico_escrita_antes() -> None:
    abaixo = {"razao": 0.9, "inferior": 0.85, "superior": 0.95}
    com_um = {"razao": 0.98, "inferior": 0.93, "superior": 1.03}
    acima = {"razao": 1.1, "inferior": 1.05, "superior": 1.15}
    assert pc.diagnostico(abaixo, abaixo) == "teste"
    assert pc.diagnostico(abaixo, com_um) == "nulo"
    assert pc.diagnostico(abaixo, acima) == "nulo"
    assert pc.diagnostico(com_um, abaixo) == "sem_conservadorismo"
    assert pc.diagnostico(acima, com_um) == "anticonservador"
    assert set(pc.DIAGNOSTICOS) == {"teste", "nulo", "sem_conservadorismo", "anticonservador"}


def test_simulacao_e_resumo() -> None:
    pop = pa.Populacao(_pop())
    nulas = pc.simula(pop, 8, True, 6, 3, 1)
    com = pc.simula(pop, 8, False, 6, 3, 1)
    assert set(nulas) >= {"efeito1", "efeito2", "erro1", "erro2", "erro1_primeiras", "erro2_primeiras", "bloco"}
    assert len(nulas["bloco"]) == 8 and np.all(np.isin(nulas["bloco"], range(10)))
    res = pc.resumo(nulas, com, ps.fracao_planejada(pop))
    assert res["diagnostico"] in pc.DIAGNOSTICOS and saida.problemas(res) == []
    for grupo in (res["sem_efeito"]["com_1000"], res["sem_efeito"]["com_100"], res["com_efeito"]["calibrado"]):
        assert 0 <= grupo["obrien_fleming_intermediaria"]["taxa"] <= grupo["obrien_fleming"]["taxa"] <= 1
    f = res["fronteiras_obrien_fleming"]
    assert math.isclose(f["c2"], ps.fronteiras(res["fracao_de_informacao_planejada"], 0.05, "obrien_fleming")["c2"])


def _taxas(fixo: float, obf: float, inter: float) -> dict[str, object]:
    def t(p: float) -> dict[str, float]:
        return {"taxa": p, "erro_de_monte_carlo": math.sqrt(p * (1 - p) / 500)}

    return {
        "fixo_5": t(fixo),
        "obrien_fleming": t(obf),
        "obrien_fleming_intermediaria": t(inter),
        "replicas_validas": 500,
    }


def _resultado(diag: str) -> dict[str, object]:
    raz = {"razao": 0.91, "inferior": 0.86, "superior": 0.97, "graus_de_liberdade": 490}
    m = {"media": 0.02, "desvio": 0.93}
    return {
        "id": pc.ID,
        "versao": 1,
        "rotulo": dict(registro.ROTULO),
        "usa_desfecho": True,
        "populacao": {"exercicios": [2011, 2024], "empresa_anos": 34984, "companhias": 5959, "positivas": 676},
        "anterior": {"fixo_5_sem_efeito": 0.0395, "obrien_fleming_sem_efeito": 0.0355, "fixo_5_poder": 0.846,
                     "obrien_fleming_poder": 0.8425, "replicas_nulas": 2000},  # fmt: skip
        "fronteiras_obrien_fleming": ps.fronteiras(0.6, 0.05, "obrien_fleming"),
        "fracao_de_informacao_planejada": 0.6,
        "sem_efeito": {
            "com_1000": _taxas(0.036, 0.032, 0.006),
            "com_100": _taxas(0.04, 0.034, 0.008),
            "z_final": {"com_1000": m, "com_100": m | {"desvio": 0.95}},
            "z_intermediaria": {"com_1000": m, "com_100": m},
            "correlacao_z1_z2": 0.77,
            "erro_100_sobre_1000": {"intermediaria": 0.99, "final": 0.995},
            "razao_final": raz,
            "razao_intermediaria": raz | {"razao": 0.92},
        },
        "com_efeito": {
            "sem_calibrar": _taxas(0.84, 0.83, 0.46),
            "calibrado": _taxas(0.88, 0.87, 0.52),
            "razao_final": raz | {"razao": 0.94, "inferior": 0.88, "superior": 0.99},
            "razao_intermediaria": raz,
        },
        "escala_da_calibracao": {"intermediaria": 0.92, "final": 0.93},
        "sem_efeito_calibrado": _taxas(0.05, 0.05, 0.01),
        "diagnostico": diag,
        "replicas": 500,
        "replicas_nulas": 500,
        "internas": 1000,
        "primeiras": 100,
        "semente": ps.SEMENTE,
    }


def test_bloco_em_pt_e_en() -> None:
    for diag in pc.DIAGNOSTICOS:
        r = _resultado(diag)
        assert saida.problemas(r) == []
        pt, en = pc.bloco(r, "pt", None), pc.bloco(r, "en", None)
        assert pt.startswith(pc.INICIO) and pt.endswith(pc.FIM) and "exploratório, não registrado" in pt
        assert "exploratory, not registered" in en and "26/02/2027" in pt and "2027-02-26" in en
        assert numeros(pt, "pt") == numeros(en, "en")
        assert ("O poder com o teste calibrado" in pt) == (diag == "teste")
        assert ("Power with the calibrated test" in en) == (diag == "teste")
    pt = pc.bloco(_resultado("teste"), "pt", None)
    assert "88,0%" in pt and "0,910" in pt and "1.000 reamostragens" in pt
    assert "precisa de outra calibração" not in pt + pc.bloco(_resultado("anticonservador"), "pt", None)


def test_bloco_com_a_correcao_decidida() -> None:
    """A decisão de 07/12/2026: o poder com a correção é o do desenho escolhido, o sem correção fica como comparação, e
    os fatores decididos têm de ser os desvios de z sem efeito do resultado, arredondados a duas casas."""
    assert (pc.DECISAO["intermediaria"], pc.DECISAO["final"]) == (1.08, 1.06)
    r = _resultado("anticonservador") | {"escala_da_calibracao": {"intermediaria": 1.0784, "final": 1.0615}}
    pt, en = pc.bloco(r, "pt"), pc.bloco(r, "en")
    assert numeros(pt, "pt") == numeros(en, "en")
    assert "dividida por 1,08 na intermediária e por 1,06 na final" in pt
    assert "divided by 1.08 at the interim and by 1.06 at the final" in en
    assert pt.index("O poder do desenho escolhido, com a correção:** 87,0%") < pt.index("sem a correção:** 83,0%")
    assert "31/03/2027" in pt and "2027-03-31" in en and "26/02/2027" not in pt
    assert "anticonservador, no limite" in pt and "0,8600" in pt
    with pytest.raises(SystemExit):
        pc.bloco(_resultado("anticonservador"), "pt")


def test_resultado_real_com_o_bloco_igual_ao_gerado() -> None:
    if not pc.DESTINO.exists():
        pytest.skip("a calibração ainda não rodou")
    res = json.loads(pc.DESTINO.read_text(encoding="utf-8"))
    assert saida.problemas(res) == [] and res["rotulo"] == registro.ROTULO
    for lang, caminho in pc.SECOES.items():
        assert pc.bloco(res, lang) in caminho.read_text(encoding="utf-8")


def test_rascunho_do_pre_registro_com_os_numeros_do_resultado() -> None:
    """A correção de escala no rascunho do pré-registro (seção 10, PT e EN): os fatores decididos, o motivo e o custo
    com os números do resultado."""
    if not pc.DESTINO.exists():
        pytest.skip("a calibração ainda não rodou")
    res = json.loads(pc.DESTINO.read_text(encoding="utf-8"))
    r0, esc = res["sem_efeito"]["razao_final"], res["escala_da_calibracao"]
    inicio = {
        "pt": "**a correção de escala do erro (decisão de Roberto de 07/12/2026",
        "en": "**the scale correction of the error (Roberto's decision of 2026-12-07",
    }
    for lang, caminho in pc.SECOES.items():
        texto = caminho.read_text(encoding="utf-8")
        assert texto.count(inicio[lang]) == 1
        linha = texto[texto.index(inicio[lang]) :].split("\n", 1)[0]
        esperados = [
            pc._r(pc.DECISAO["intermediaria"], lang, 2),
            pc._r(pc.DECISAO["final"], lang, 2),
            pc._r(esc["intermediaria"], lang, 4),
            pc._r(esc["final"], lang, 4),
            pc._r(r0["razao"], lang),
            pc._r(r0["inferior"], lang, 4),
            pc._r(r0["superior"], lang),
            pc._pct(res["com_efeito"]["calibrado"]["obrien_fleming"]["taxa"], lang),
            pc._pct(res["com_efeito"]["sem_calibrar"]["obrien_fleming"]["taxa"], lang),
        ]
        assert all(e in linha for e in esperados), (lang, [e for e in esperados if e not in linha])
