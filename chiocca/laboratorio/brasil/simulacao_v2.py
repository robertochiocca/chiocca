"""A chance de cada leitura das fichas BR-EXP-007 e BR-EXP-006 na versão 2, calculada antes de rodar, com as contagens
de depois da regra dos motivos (docs/acontecimentos_numeros.json). Exploratório, não registrado.

O desenho é o da versão 1 (`simulacao_dados_novos`): nenhum sinal e nenhum acontecimento de verdade entram. Para o
BR-EXP-007, a conta de cada simulação é a do BR-EXP-003 (`br_exp_003._lote`), sem mudar nada. O BR-EXP-006 pode medir
duas candidatas na mesma execução, com cortes mais duros: `leituras_do_lote` faz a mesma conta para quantas candidatas a
ficha tiver e com os cortes dela; com uma candidata e os cortes do BR-EXP-003, o resultado é o dele (há teste).

Uso: python -m chiocca.laboratorio.brasil.simulacao_v2 BR-EXP-007
"""

from __future__ import annotations

import json
import math
import os
import sys
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from chiocca.base import RAIZ
from chiocca.laboratorio import ficha_br, reserva_br, saida
from chiocca.laboratorio.brasil import br_exp_003 as e3
from chiocca.laboratorio.brasil import simulacao_dados_novos as v1

CONTAGEM = RAIZ / "docs" / "acontecimentos_numeros.json"
VERSAO = 2
SEGUNDA = "segunda_sorteada"
SEMENTE = 20261225


def destino(ficha: str) -> Path:
    return ficha_br.PASTA / "simulacoes" / f"{ficha}-v{VERSAO}.json"


def _exercicios(periodo: str) -> range:
    de, _, ate = periodo.partition("-")
    return range(int(de), int(ate or de) + 1)


def taxas(
    contagem: Mapping[str, Any], avaliadas: Mapping[str, int], desfecho: str, outras: float
) -> tuple[v1.Taxas, dict[int, float]]:
    """A taxa do acontecimento em cada período, depois da regra dos motivos, e a parte das avaliadas em que dá para
    medir. A contagem escondida pela máscara difere da de antes em menos de 5: ali vale a de antes."""
    d = contagem[desfecho]
    por, cobertura = {}, {}
    for nome, p in d["periodos"].items():
        n = p["acontecimentos"] if isinstance(p["acontecimentos"], int) else p["antes"]
        for a in _exercicios(nome):
            por[a] = {e3.QUEDA: n / p["empresa_anos"], "outras": outras}
            cobertura[a] = d["empresa_anos_por_exercicio"][str(a)] / avaliadas[str(a)]
    return por, cobertura


# ---- a mesma conta para mais de uma candidata e com os cortes da ficha ----


@dataclass(frozen=True)
class Caso:
    """As candidatas (as colunas com a lista de cada uma), quantas vezes a chance de quem está em alerta de cada uma, a
    de quem já teve o acontecimento e os cortes da ficha."""

    candidatas: tuple[str, ...]
    efeitos: tuple[float, ...]
    persistencia: float
    z: float
    percentil: float


def sorteia(
    e: pd.DataFrame, fator: np.ndarray, taxas_: v1.Taxas, persistencia: float, k: int, rng: np.random.Generator
) -> tuple[np.ndarray, np.ndarray]:
    """Como `br_exp_003.sorteia`, com a chance de cada empresa-ano multiplicada pelo `fator` dela."""
    ex, comparavel = e.exercicio.to_numpy(np.int64), e.comparavel.to_numpy(bool)
    companhias, cia = np.unique(e.codigo.to_numpy(np.int64), return_inverse=True)
    ja = np.zeros((len(companhias), k), dtype=bool)
    eventos, antes = np.zeros((len(e), k), dtype=bool), np.zeros((len(e), k), dtype=bool)
    for a in np.unique(ex):
        i = np.flatnonzero(ex == a)
        antes[i] = ja[cia[i]]
        com = i[comparavel[i]]
        peso = np.where(antes[com], persistencia, 1.0)
        evento = peso * fator[com][:, None]
        evento *= taxas_[int(a)][e3.QUEDA] / evento.mean(axis=0)
        outra = peso * taxas_[int(a)]["outras"] / peso.mean(axis=0)
        if (evento + outra).max() > 1:
            raise ValueError("o efeito pedido passa de 100% de chance")
        u = rng.random((len(com), k))
        eventos[com] = u < evento
        linha, coluna = np.nonzero(u < evento + outra)
        ja[cia[com[linha]], coluna] = True
    return eventos, antes


def _so_entre_as_novas(ex: np.ndarray, alav: np.ndarray, cia: np.ndarray, x: np.ndarray, y: np.ndarray, z: float,
                       reamostragens: int, rng: np.random.Generator) -> bool:  # fmt: skip
    """Como `br_exp_003._so_entre_as_novas`, com o corte de z da ficha."""
    _, cia = np.unique(cia, return_inverse=True)
    n, companhias = len(ex), int(cia.max()) + 1
    d = e3.Decis(ex, alav, cia)
    linhas, dec = d.reamostra(np.ones(companhias, dtype=np.int64))
    dr = float(e3.pesos_da_dr(dec, x[linhas], linhas, n) @ y)
    dist = np.empty(reamostragens)
    for b in range(reamostragens):
        linhas, dec = d.reamostra(np.bincount(rng.integers(companhias, size=companhias), minlength=companhias))
        dist[b] = e3.pesos_da_dr(dec, x[linhas], linhas, n) @ y
    erro = float(np.nanstd(dist, ddof=1))
    return math.isfinite(dr) and erro > 0 and dr / erro >= z


def leituras_do_lote(
    e: pd.DataFrame, c: Caso, taxas_: v1.Taxas, k: int, reamostragens: int, semente: np.random.SeedSequence
) -> np.ndarray:
    """A leitura (o índice dela em `br_exp_003.LEITURAS`) de cada candidata em cada uma de k simulações, com as
    candidatas medidas no mesmo sorteio de acontecimentos e de companhias."""
    rng = np.random.default_rng(semente)
    listas = {q: e[q].to_numpy(bool) for q in c.candidatas}
    fator = np.prod([np.where(listas[q], f, 1.0) for q, f in zip(c.candidatas, c.efeitos, strict=True)], axis=0)
    y_todas, antes_todas = sorteia(e, fator, taxas_, c.persistencia, k, rng)
    h_todas = e3.alerta_do_historico(e, antes_todas)
    m = np.flatnonzero((e.exercicio.between(*e3.MEDIDA) & e.comparavel).to_numpy(bool))
    ex, alav, codigo = e3._colunas(e.iloc[m])
    _, cia = np.unique(codigo, return_inverse=True)
    n, companhias = len(m), int(cia.max()) + 1
    y, h, antes = y_todas[m].astype(float), h_todas[m].astype(float), antes_todas[m]
    vezes = e3.republicacoes.pesos_do_sorteio(rng, companhias, reamostragens).astype(np.int64)
    d = e3.Decis(ex, alav, cia)
    sorteios = [d.reamostra(v) for v in vezes]
    inteira = d.reamostra(np.ones(companhias, dtype=np.int64))
    w = vezes[:, cia].astype(float)

    def precisao_de(lista: np.ndarray) -> np.ndarray:
        out: np.ndarray = (w * lista @ y) / (w @ lista)[:, None]
        return out

    da_boba = precisao_de(e[e3.BOBA].to_numpy(bool)[m].astype(float))
    do_historico = (w @ (h * y)) / (w @ h)
    out = np.empty((k, len(c.candidatas)), dtype=np.int64)
    for j, q in enumerate(c.candidatas):
        x = listas[q][m]
        pesos = np.stack([e3.pesos_da_dr(dec, x[linhas], linhas, n) for linhas, dec in sorteios])
        dr = e3.pesos_da_dr(inteira[1], x[inteira[0]], inteira[0], n) @ y
        dentro = dr / np.nanstd(pesos @ y, axis=0, ddof=1) >= c.z
        dela = precisao_de(x.astype(float))
        acima_da_boba = np.percentile(dela - da_boba, c.percentil, axis=0) > 0
        acima_do_historico = np.percentile(dela - do_historico, c.percentil, axis=0) > 0
        for s in range(k):
            novas = False
            if dentro[s] and acima_da_boba[s] and not acima_do_historico[s]:
                i = np.flatnonzero(~antes[:, s])
                novas = _so_entre_as_novas(ex[i], alav[i], cia[i], x[i], y[i, s], c.z, reamostragens, rng)
            lida = e3.leitura(bool(dentro[s]), bool(acima_da_boba[s]), bool(acima_do_historico[s]), novas)
            out[s, j] = e3.LEITURAS.index(lida)
    return out


# ---- o que vai para cada ficha ----


def _entradas(ficha: str) -> dict[str, str]:
    entradas = {"sinais_do_estudo_1": ficha_br.sha_registrado("sinais_do_estudo_1")}
    if problemas := reserva_br.confere_entradas(entradas):
        raise SystemExit(f"{ficha}: a entrada local não tem o SHA-256 registrado; nada é lido: {problemas}")
    return entradas


def _resultado(ficha: str, taxas_: v1.Taxas, cobertura: Mapping[int, float], **resto: Any) -> dict[str, Any]:
    return {
        "id": ficha,
        "versao_da_ficha": VERSAO,
        "gerado_por": f"python -m chiocca.laboratorio.brasil.simulacao_v2 {ficha}",
        "o_que_e": f"a chance de cada leitura do {ficha} com as listas das candidatas e os acontecimentos sorteados "
        "por nós, com as contagens de depois da regra dos motivos; nenhum sinal e nenhum acontecimento de verdade são "
        "lidos",
        "simulacoes": e3.SIMULACOES,
        "reamostragens": e3.REAMOSTRAGENS_DA_SIMULACAO,
        "semente": SEMENTE,
        "taxas": {str(a): {k: round(v, 5) for k, v in t.items()} for a, t in taxas_.items()},
        "cobertura": {str(a): round(c, 5) for a, c in cobertura.items()},
        **resto,
    }


def do_007(contagem: Mapping[str, Any], avaliadas: Mapping[str, int]) -> tuple[v1.Taxas, dict[int, float]]:
    """O histórico do BR-EXP-007 é só o do próprio acontecimento: nada mais entra nele."""
    return taxas(contagem, avaliadas, "problema_no_documento", outras=0.0)


def grava_007() -> Path:
    ficha = "BR-EXP-007"
    entradas = _entradas(ficha)
    avaliadas = json.loads(v1.CONTAGEM.read_text(encoding="utf-8"))["universo"]["por_exercicio"]
    taxas_, cobertura = do_007(json.loads(CONTAGEM.read_text(encoding="utf-8")), avaliadas)
    persistencias = (v1.persistencia_anual(), v1.OUTRA_PERSISTENCIA)
    linhas = v1.simula(reserva_br.le_sinais_do_estudo_1(), taxas_, cobertura, persistencias, semente=SEMENTE,
                       processos=os.cpu_count() or 1)  # fmt: skip
    vezes = [round(p, 2) for p in persistencias]
    return saida.grava(_resultado(ficha, taxas_, cobertura, quem_ja_teve_tem_quantas_vezes_a_chance=vezes,
                                  linhas=linhas, entradas=entradas), destino(ficha))  # fmt: skip


if __name__ == "__main__":
    if sys.argv[1:] == ["BR-EXP-007"]:
        print(grava_007().relative_to(RAIZ))
    else:
        print(__doc__)
