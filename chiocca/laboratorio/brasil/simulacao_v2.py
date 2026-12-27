"""A chance de cada leitura das fichas BR-EXP-007 e BR-EXP-006 na versão 2, calculada antes de rodar, com as contagens
de depois da regra dos motivos (docs/acontecimentos_numeros.json). Exploratório, não registrado.

O desenho é o da versão 1 (`simulacao_dados_novos`): nenhum sinal e nenhum acontecimento de verdade entram. Para o
BR-EXP-007, a conta de cada simulação é a do BR-EXP-003 (`br_exp_003._lote`), sem mudar nada. O BR-EXP-006 pode medir
duas candidatas na mesma execução, com cortes mais duros: `leituras_do_lote` faz a mesma conta para quantas candidatas a
ficha tiver e com os cortes dela; com uma candidata e os cortes do BR-EXP-003, o resultado é o dele (há teste).

Uso: python -m chiocca.laboratorio.brasil.simulacao_v2 BR-EXP-006 | BR-EXP-007
"""

from __future__ import annotations

import json
import math
import os
import sys
from collections.abc import Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from multiprocessing import get_context
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from chiocca.base import RAIZ
from chiocca.laboratorio import ficha_br, reserva_br, saida
from chiocca.laboratorio.brasil import br_exp_003 as e3
from chiocca.laboratorio.brasil import br_exp_006 as e6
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
    """A taxa do acontecimento em cada exercício, depois da regra dos motivos, pela média da janela dele, como na versão
    1 (2010 a 2016, 2017 e 2018 a 2022), e a parte das avaliadas em que dá para medir. A contagem escondida pela máscara
    difere da de antes em menos de 5: ali vale a de antes."""
    d = contagem[desfecho]
    janela = {a: next((nome for nome, anos in v1.JANELAS.items() if a in anos), "") for a in range(2010, 2023)}
    somas: dict[str, tuple[int, int]] = {}
    for nome, p in d["periodos"].items():
        n = p["acontecimentos"] if isinstance(p["acontecimentos"], int) else p["antes"]
        eventos, empresa_anos = somas.get(janela[_exercicios(nome)[0]], (0, 0))
        somas[janela[_exercicios(nome)[0]]] = (eventos + n, empresa_anos + p["empresa_anos"])
    por, cobertura = {}, {}
    for a in (a for nome in d["periodos"] for a in _exercicios(nome)):
        eventos, empresa_anos = somas[janela[a]]
        por[a] = {e3.QUEDA: eventos / empresa_anos, "outras": outras}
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


@dataclass(frozen=True)
class Sorteio:
    """Um lote sorteado: em cada empresa-ano e em cada simulação, o acontecimento, se a companhia já tinha tido algum e
    se ela está na lista do histórico."""

    evento: np.ndarray
    antes: np.ndarray
    historico: np.ndarray


def sorteia_o_lote(e: pd.DataFrame, c: Caso, taxas_: v1.Taxas, k: int, rng: np.random.Generator) -> Sorteio:
    listas = [e[q].to_numpy(bool) for q in c.candidatas]
    fator = np.prod([np.where(x, f, 1.0) for x, f in zip(listas, c.efeitos, strict=True)], axis=0)
    evento, antes = sorteia(e, fator, taxas_, c.persistencia, k, rng)
    return Sorteio(evento, antes, e3.alerta_do_historico(e, antes))


@dataclass(frozen=True)
class Medidas:
    """O que decide as três condições de uma candidata, em cada simulação: o z da DR dentro dos decis e, em cada
    percentil pedido (uma linha por percentil), a precisão dela menos a da regra boba e menos a do histórico."""

    z: np.ndarray
    contra_a_regra_boba: np.ndarray
    contra_o_historico: np.ndarray


def medidas_do_lote(
    e: pd.DataFrame,
    candidatas: Sequence[str],
    s: Sorteio,
    linhas_da_medida: np.ndarray,
    percentis: Sequence[float],
    reamostragens: int,
    rng: np.random.Generator,
) -> list[Medidas]:
    """As medidas de cada candidata nas empresa-anos pedidas, com o mesmo sorteio de companhias para todas."""
    m = linhas_da_medida
    ex, alav, codigo = e3._colunas(e.iloc[m])
    _, cia = np.unique(codigo, return_inverse=True)
    n, companhias = len(m), int(cia.max()) + 1
    y, h = s.evento[m].astype(float), s.historico[m].astype(float)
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
    out = []
    for q in candidatas:
        x = e[q].to_numpy(bool)[m]
        pesos = np.stack([e3.pesos_da_dr(dec, x[linhas], linhas, n) for linhas, dec in sorteios])
        dr = e3.pesos_da_dr(inteira[1], x[inteira[0]], inteira[0], n) @ y
        dela = precisao_de(x.astype(float))
        out.append(
            Medidas(
                dr / np.nanstd(pesos @ y, axis=0, ddof=1),
                np.percentile(dela - da_boba, percentis, axis=0),
                np.percentile(dela - do_historico, percentis, axis=0),
            )
        )
    return out


def condicoes_do_lote(
    e: pd.DataFrame, c: Caso, taxas_: v1.Taxas, k: int, reamostragens: int, semente: np.random.SeedSequence
) -> np.ndarray:
    """As condições de cada candidata em cada uma de k simulações, na ordem em que `br_exp_003.leitura` as pede, com as
    candidatas medidas no mesmo sorteio de acontecimentos e de companhias. A última, só entre as companhias novas, é
    calculada quando decide a leitura; nos outros casos, fica falsa."""
    rng = np.random.default_rng(semente)
    s = sorteia_o_lote(e, c, taxas_, k, rng)
    m = np.flatnonzero((e.exercicio.between(*e3.MEDIDA) & e.comparavel).to_numpy(bool))
    medidas = medidas_do_lote(e, c.candidatas, s, m, (c.percentil,), reamostragens, rng)
    ex, alav, cia = e3._colunas(e.iloc[m])
    out = np.zeros((k, len(c.candidatas), 4), dtype=bool)
    for j, (q, x) in enumerate(zip(c.candidatas, medidas, strict=True)):
        dentro, acima_da_boba = x.z >= c.z, x.contra_a_regra_boba[0] > 0
        acima_do_historico = x.contra_o_historico[0] > 0
        out[:, j, :3] = np.stack([dentro, acima_da_boba, acima_do_historico], axis=1)
        for i in np.flatnonzero(dentro & acima_da_boba & ~acima_do_historico):
            novas = np.flatnonzero(~s.antes[m, i])
            na_lista, y = e[q].to_numpy(bool)[m][novas], s.evento[m[novas], i].astype(float)
            out[i, j, 3] = _so_entre_as_novas(ex[novas], alav[novas], cia[novas], na_lista, y, c.z, reamostragens, rng)
    return out


def leituras_do_lote(
    e: pd.DataFrame, c: Caso, taxas_: v1.Taxas, k: int, reamostragens: int, semente: np.random.SeedSequence
) -> np.ndarray:
    """A leitura (o índice dela em `br_exp_003.LEITURAS`) de cada candidata em cada uma de k simulações."""
    condicoes = condicoes_do_lote(e, c, taxas_, k, reamostragens, semente)
    return np.array([[e3.LEITURAS.index(e3.leitura(*map(bool, uma))) for uma in s] for s in condicoes])


@dataclass(frozen=True)
class Cortes:
    """Quantas candidatas são medidas juntas e os cortes de cada uma."""

    quantas: int  # 1 ou 2
    z: float
    percentil: float


def _um_lote(x: tuple[pd.DataFrame, Caso, v1.Taxas, int, int, np.random.SeedSequence]) -> np.ndarray:
    return leituras_do_lote(*x)


def simula(
    estudo_1: pd.DataFrame,
    taxas_: v1.Taxas,
    cobertura: Mapping[int, float],
    persistencias: Sequence[float],
    cortes: Cortes,
    efeitos: Sequence[float] = e3.EFEITOS,
    simulacoes: int = e3.SIMULACOES,
    reamostragens: int = e3.REAMOSTRAGENS_DA_SIMULACAO,
    semente: int = SEMENTE,
    processos: int = 1,
) -> list[dict[str, Any]]:
    """A chance de cada leitura em cada caso, com o mesmo efeito para todas as candidatas. Com duas, as listas são
    sorteadas em separado, e a chance é a média das duas; ao lado, a de alguma vencer. Com uma e os cortes da versão 1,
    o resultado é o de `simulacao_dados_novos.simula` (há teste), e não depende do número de processos."""
    candidatas = (v1.SORTEADA, SEGUNDA)[: cortes.quantas]
    casos = [(p, f) for p in persistencias for f in efeitos]
    lotes = [min(e3.LOTE, simulacoes - i) for i in range(0, simulacoes, e3.LOTE)]
    sementes = iter(np.random.SeedSequence(semente).spawn(2 * len(casos) * len(lotes)))
    da_segunda = iter(np.random.SeedSequence((semente, 2)).spawn(len(casos) * len(lotes)))
    pedidos = []
    for p, f in casos:
        for k in lotes:
            e = v1.estrutura(estudo_1, cobertura, np.random.default_rng(next(sementes)))
            outra = next(da_segunda)
            if cortes.quantas == 2:
                e[SEGUNDA] = v1.estrutura(estudo_1, cobertura, np.random.default_rng(outra))[v1.SORTEADA]
            caso = Caso(candidatas, (f,) * cortes.quantas, p, cortes.z, cortes.percentil)
            pedidos.append((e, caso, taxas_, k, reamostragens, next(sementes)))
    if processos == 1:
        feitos = [_um_lote(x) for x in pedidos]
    else:
        with ProcessPoolExecutor(processos, mp_context=get_context("spawn")) as ex:
            feitos = list(ex.map(_um_lote, pedidos))
    out = []
    for i, (p, f) in enumerate(casos):
        lidas = np.concatenate(feitos[i * len(lotes) : (i + 1) * len(lotes)])
        chances = {q: round(float((lidas == j).mean()), 3) for j, q in enumerate(e3.LEITURAS)}
        alguma = round(float((lidas == e3.LEITURAS.index(e3.VENCE)).any(axis=1).mean()), 3)
        out.append({"persistencia": round(p, 2), "efeito": f, **chances, "alguma_vence": alguma})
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


def cortes_do_006(passou: bool) -> Cortes:
    """Os da ficha: com o índice, duas candidatas e o corte mais duro para cada uma; sem ele, os da versão 1."""
    p = e6.plano(com_o_indice=passou)
    return Cortes(2 if passou else 1, p.z, p.percentil)


def do_006(
    contagem: Mapping[str, Any], avaliadas: Mapping[str, int], dados_novos: Mapping[str, Any]
) -> tuple[v1.Taxas, dict[int, float]]:
    """O histórico do BR-EXP-006 conta toda reapresentação e toda republicação anual, também as que a regra dos motivos
    tirou do acontecimento: é o que sobra depois das que contam."""
    periodos = contagem["trimestre_para_menos"]["periodos"].values()
    contam = sum(p["acontecimentos"] if isinstance(p["acontecimentos"], int) else p["antes"] for p in periodos)
    t = dados_novos["itr"]["com_a_republicacao_anual"]["todas"]
    qualquer = t["reapresentou_o_itr"] + t["republicou_o_ano"] - t["tambem_republicou_o_ano"]
    return taxas(contagem, avaliadas, "trimestre_para_menos", outras=(qualquer - contam) / t["empresa_anos"])


def grava_006() -> Path:
    ficha = "BR-EXP-006"
    entradas = _entradas(ficha)
    dados_novos = json.loads(v1.CONTAGEM.read_text(encoding="utf-8"))
    avaliadas = dados_novos["universo"]["por_exercicio"]
    taxas_, cobertura = do_006(json.loads(CONTAGEM.read_text(encoding="utf-8")), avaliadas, dados_novos)
    cortes = cortes_do_006(bool(reserva_br.le_indice_congelado()["passou_pela_porta"]))
    persistencias = (v1.persistencia_anual(), v1.OUTRA_PERSISTENCIA)
    linhas = simula(reserva_br.le_sinais_do_estudo_1(), taxas_, cobertura, persistencias, cortes,
                    processos=os.cpu_count() or 1)  # fmt: skip
    vezes = [round(p, 2) for p in persistencias]
    return saida.grava(
        _resultado(ficha, taxas_, cobertura, candidatas_medidas_juntas=cortes.quantas, corte_de_z=cortes.z,
                   percentil=cortes.percentil, quem_ja_teve_tem_quantas_vezes_a_chance=vezes, linhas=linhas,
                   entradas=entradas), destino(ficha))  # fmt: skip


GRAVA = {"BR-EXP-006": grava_006, "BR-EXP-007": grava_007}

if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] in GRAVA:
        print(GRAVA[sys.argv[1]]().relative_to(RAIZ))
    else:
        print(__doc__)
