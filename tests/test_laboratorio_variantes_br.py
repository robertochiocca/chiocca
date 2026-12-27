"""Ao lado de cada resultado, a página do laboratório do Brasil diz quantas variantes foram testadas (item 10a da
decisão de Roberto de 25/12/2026). Os números saem do JSON de cada resultado, em PT e EN."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from typing import Any

import pytest

from chiocca.base import RAIZ

RESULTADOS = RAIZ / "docs" / "laboratorio" / "brasil" / "resultados"
FILA = {"pt": RAIZ / "docs" / "laboratorio-brasil.md", "en": RAIZ / "docs" / "en" / "brazil-lab.md"}
ROTULO = {"pt": "  - **Variantes testadas:** ", "en": "  - **Variants tested:** "}


def _valores(celulas: list[dict[str, Any]], *campos: str) -> int:
    return len({tuple(c.get(k) for k in campos) for c in celulas})


def _001(r: dict[str, Any]) -> dict[str, str]:
    c = r["medidas"]["celulas"]
    n, m, t, s = (_valores(c, *k) for k in (("mecanica", "tamanho"), ("mecanica",), ("tamanho",), ("sinal",)))
    assert n == m * t and len(c) == n * s
    return {"pt": f"{n} injeções ({m} mecânicas × {t} tamanhos), cada uma lida em {s} sinais.",
            "en": f"{n} injections ({m} mechanics × {t} sizes), each read in {s} signals."}  # fmt: skip


def _002(r: dict[str, Any]) -> dict[str, str]:
    f = r["formas_da_principal"]
    n, regras = _valores(f, "forma"), _valores(f, "regra")
    assert regras == 1 and len(f) == n
    return {"pt": f"{regras} sinal, contado de {n} formas.", "en": f"{regras} signal, counted in {n} ways."}


HISTORICO = {
    "BR-EXP-003": {"pt": "histórico de republicações", "en": "restatement history"},
    "BR-EXP-007": {"pt": "histórico de problemas", "en": "history of problems"},
}


def _escolha_e_medida(r: dict[str, Any]) -> dict[str, str]:
    rivais, h = {"regra_boba", "historico"}, HISTORICO[r["id"]]
    escolha, medida = ({c["regra"] for c in r[k]["medidas"]["celulas"]} for k in ("escolha", "medida"))
    assert rivais <= escolha and rivais <= medida and medida - rivais == {r["escolha"]["escolhida"]}
    n, m, v = len(escolha - rivais), len(medida - rivais), len(rivais)
    return {"pt": f"{n} candidatas na escolha e {m} na medida, ao lado de {v} rivais (a regra boba e o {h['pt']}).",
            "en": f"{n} candidates in the choice and {m} in the measurement, beside {v} rivals (the naive rule and the "
                  f"{h['en']})."}  # fmt: skip


def _004(r: dict[str, Any]) -> dict[str, str]:
    c = r["medidas"]["celulas"]
    forma = ("mecanica", "destino", "anos")
    n, f, t, s = (_valores(c, *k) for k in ((*forma, "tamanho"), forma, ("mecanica", "tamanho"), ("sinal",)))
    assert t % 2 == 0 and n == f * t // 2 and len(c) == n * s  # cada mecânica tem a sua lista de tamanhos
    return {"pt": f"{n} injeções ({f} formas × {t // 2} tamanhos), cada uma lida em {s} sinais.",
            "en": f"{n} injections ({f} forms × {t // 2} sizes), each read in {s} signals."}  # fmt: skip


def _008(r: dict[str, Any]) -> dict[str, str]:
    c, penalidades = r["fora_da_dobra"]["medidas"]["celulas"], r["aprendizado"]["validacao"]
    versoes = {x["regra"] for x in c} - {"regra_boba"}
    n, k, s = len(versoes), _valores(penalidades, "lambda"), len(r["setimo_item"]["medidas"]["celulas"])
    assert versoes == {"aprendida", "simples"} and len(c) == n + 1 and len(penalidades) == k
    return {"pt": f"{n} versões do índice (pesos aprendidos e pesos iguais), ao lado da regra boba; {k} penalidades na "
                  f"escolha dos pesos; e {s} modelo com um sétimo item, só como descrição.",
            "en": f"{n} versions of the index (learned weights and equal weights), beside the naive rule; {k} "
                  f"penalties in the choice of the weights; and {s} model with a seventh item, only as a "
                  "description."}  # fmt: skip


def _006(r: dict[str, Any]) -> dict[str, str]:
    rivais = {"regra_boba", "historico"}
    escolha = {c["regra"] for c in r["escolha"]["medidas"]["celulas"]}
    medidas = {k: {c["regra"] for c in x["medida"]["medidas"]["celulas"]} for k, x in r["candidatas"].items()}
    assert rivais <= escolha and all(rivais <= m and len(m - rivais) == 1 for m in medidas.values())
    assert medidas["conduta"] - rivais == {r["escolha"]["escolhida"]} and ("indice" in medidas) == r["indice"]["entra"]
    n, m, v = len(escolha - rivais), len(medidas), len(rivais)
    na_medida = {
        "pt": f"{m} na medida (a escolhida e o índice)" if m > 1 else f"{m} na medida",
        "en": f"{m} in the measurement (the chosen one and the index)" if m > 1 else f"{m} in the measurement",
    }
    return {"pt": f"{n} candidatas de conduta na escolha e {na_medida['pt']}, ao lado de {v} rivais (a regra boba e o "
                  "histórico de republicações).",
            "en": f"{n} conduct candidates in the choice and {na_medida['en']}, beside {v} rivals (the naive rule and "
                  "the restatement history)."}  # fmt: skip


def _009(r: dict[str, Any]) -> dict[str, str]:
    listas = [{c["regra"] for c in d["medidas"]["celulas"]} for d in r["paises"].values()]
    variantes = listas[0] - {"versao_1", "regra_boba"}
    assert all(x == listas[0] for x in listas) and set(r["escolha"]["media_de_vezes_o_sorteio"]) == variantes
    n, m = len(variantes), len(variantes - {"as_tres"})
    assert m == n - 1 == 3
    return {"pt": f"{n} variantes do índice ({m} mudanças, cada uma sozinha, e as três juntas), ao lado da versão 1 e "
                  "da regra boba.",
            "en": f"{n} variants of the index ({m} changes, each one alone, and the three together), beside version 1 "
                  "and the naive rule."}  # fmt: skip


FRASES: dict[str, Callable[[dict[str, Any]], dict[str, str]]] = {
    "BR-EXP-001-v1": _001,
    "BR-EXP-002-v1": _002,
    "BR-EXP-003-v2": _escolha_e_medida,
    "BR-EXP-004-v1": _004,
    "BR-EXP-006-v2": _006,
    "BR-EXP-007-v2": _escolha_e_medida,
    "BR-EXP-008-v1": _008,
    "BR-EXP-009-v1": _009,
}


def _bloco(texto: str, ficha: str) -> str:
    assert texto.count(f"\n- **{ficha} · ") == 1, ficha
    return re.split(r"\n(?=- |\n|#)", texto.split(f"\n- **{ficha} · ")[1])[0]


def test_todo_resultado_guardado_tem_a_sua_contagem() -> None:
    assert {p.stem for p in RESULTADOS.glob("BR-EXP-*.json")} == set(FRASES)


@pytest.mark.parametrize("lang", ["pt", "en"])
def test_ao_lado_de_cada_resultado_quantas_variantes_foram_testadas(lang: str) -> None:
    texto = FILA[lang].read_text(encoding="utf-8")
    for nome, conta in FRASES.items():
        frase = conta(json.loads((RESULTADOS / f"{nome}.json").read_text(encoding="utf-8")))[lang]
        assert f"\n{ROTULO[lang]}{frase}\n" in _bloco(texto, nome.rsplit("-", 1)[0]) + "\n", nome
    assert texto.count(f"\n{ROTULO[lang]}") == len(FRASES)
