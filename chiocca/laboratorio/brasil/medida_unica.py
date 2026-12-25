"""A conta da medida única com 10% de alertas em cada exercício, para as fichas BR-EXP-006 e BR-EXP-007 (aprovadas por
Roberto em 25/12/2026). É a do BR-EXP-003 (`br_exp_003`), com as mesmas funções: as listas entre todas as avaliadas, a
escolha pela maior precisão, a DR dentro dos decis com o bootstrap por companhia, a diferença pareada contra as duas
regras a vencer, as leituras e a máscara. A ficha diz, num `Plano`, o que muda: o acontecimento, o histórico dele, os
períodos, os desempates e os cortes. Com os cortes do BR-EXP-003, o resultado é o dele (há teste).

Nada é lido aqui: a tabela por empresa-ano chega pronta do experimento.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

import numpy as np
import pandas as pd

from chiocca.laboratorio.brasil import br_exp_002 as e2
from chiocca.laboratorio.brasil import br_exp_003 as e3
from chiocca.laboratorio.eua import poder_alerta as pa
from chiocca.laboratorio.eua import us_exp_005 as e5

BOBA, HISTORICO, A_VENCER = e3.BOBA, e3.HISTORICO, e3.A_VENCER
VENCE, ACRESCENTA, NENHUMA, LEITURAS = e3.VENCE, e3.ACRESCENTA, e3.NENHUMA, e3.LEITURAS
leitura = e3.leitura
JA_TEVE = "ja_teve"  # a coluna: a companhia já tinha tido o acontecimento, pelo que era visível no corte


@dataclass(frozen=True)
class Plano:
    """O que a ficha fixa antes de rodar; os nomes são os das colunas da tabela do experimento."""

    desfecho: str  # o acontecimento
    com_a_medida: str  # as empresa-anos em que dá para ver o acontecimento
    candidatas: tuple[str, ...]  # as que disputam a escolha, na ordem do desempate dela
    escolha: tuple[int, int]
    medida: tuple[int, int]
    z: float = e3.LIMITE_DE_Z
    percentil: float = e3.PERCENTIL_INFERIOR
    desempates: Mapping[str, tuple[str, ...]] = field(default_factory=dict)  # antes da alavancagem, por candidata

    def __post_init__(self) -> None:
        if not self.candidatas or len(set(self.candidatas)) < len(self.candidatas):
            raise ValueError("plano sem candidata ou com candidata repetida")
        if not self.escolha[0] <= self.escolha[1] < self.medida[0] <= self.medida[1]:
            raise ValueError("plano com a medida antes do fim da escolha")


# ---- as listas ----


def no_orcamento(ex: np.ndarray, chaves: Sequence[np.ndarray], codigo: np.ndarray) -> np.ndarray:
    """Como `br_exp_003.no_orcamento`, com quantos desempates a ficha pedir: em cada exercício, as ⌈10% × n⌉ de maior
    valor na primeira chave; no empate, na segunda, e assim por diante; no fim, o menor código da CVM. Sem a primeira,
    nunca em alerta."""
    out = np.zeros(len(ex), dtype=bool)
    ordenaveis = [-np.nan_to_num(np.asarray(k, dtype=float), nan=-np.inf) for k in chaves]
    com_valor = ~np.isnan(np.asarray(chaves[0], dtype=float))
    for a in np.unique(ex):
        i = np.flatnonzero(ex == a)
        com = i[com_valor[i]]
        ordem = np.lexsort((codigo[com], *(k[com] for k in reversed(ordenaveis))))
        out[com[ordem[: e3.orcamento(len(i))]]] = True
    return out


def listas(u: pd.DataFrame, p: Plano, regras: Sequence[str] | None = None) -> dict[str, np.ndarray]:
    """O alerta de cada regra entre todas as avaliadas do exercício: as candidatas do plano, a regra boba e o
    histórico."""
    ex, alav, codigo = e3._colunas(u)
    out = {}
    for r in regras or (*p.candidatas, *A_VENCER):
        if r == BOBA:
            chaves = [alav]
        elif r == HISTORICO:
            chaves = [u[JA_TEVE].to_numpy(float), alav]
        else:
            chaves = [*(u[c].to_numpy(float) for c in (r, *p.desempates.get(r, ()))), alav]
        out[r] = no_orcamento(ex, chaves, codigo)
    return out


# ---- a escolha e a medida ----


def linhas_de(u: pd.DataFrame, p: Plano, periodo: tuple[int, int]) -> np.ndarray:
    return np.flatnonzero((u.exercicio.between(*periodo) & u[p.com_a_medida].astype(bool)).to_numpy(bool))


def amostra(u: pd.DataFrame, alertas: Mapping[str, np.ndarray], linhas: np.ndarray, p: Plano) -> e2.Amostra:
    """As empresa-anos pedidas (já na ordem da companhia e da data), com as regras e o acontecimento."""
    s = u.iloc[linhas]
    cd = s.codigo.to_numpy(np.int64)
    inicio = np.flatnonzero(np.r_[True, cd[1:] != cd[:-1]])
    if len(set(cd[inicio].tolist())) != len(inicio):
        raise ValueError("as empresa-anos de uma companhia não estão juntas")
    return e2.Amostra(
        ex=s.exercicio.to_numpy(np.int64), alav=s.alavancagem.to_numpy(float),
        regras={r: x[linhas] for r, x in alertas.items()}, desfechos={p.desfecho: s[p.desfecho].to_numpy(bool)},
        inicio=inicio, tamanho=np.diff(np.r_[inicio, len(cd)]),
    )  # fmt: skip


def faz_a_escolha(
    u: pd.DataFrame, alertas: Mapping[str, np.ndarray], p: Plano, total_visivel: bool = True
) -> tuple[str, dict[str, Any]]:
    """A candidata de maior precisão nos exercícios da escolha (no empate, a primeira do plano), e a tabela de todas as
    regras nesse período."""
    a = amostra(u, alertas, linhas_de(u, p, p.escolha), p)
    precisoes = {c: e3.precisao(a.regras[c], a.desfechos[p.desfecho]) for c in p.candidatas}
    escolhida = max(p.candidatas, key=lambda c: (-1 if (v := precisoes[c]) is None else v, -p.candidatas.index(c)))
    celulas = [e3.celula(a, r, p.desfecho, total_visivel) for r in (*p.candidatas, *A_VENCER)]
    return escolhida, {"exercicios": list(p.escolha), "escolhida": escolhida, "medidas": e3._tabela(celulas)}


def no_corte(medida: Mapping[str, Any], p: Plano) -> dict[str, Any]:
    """A condição (1) com o corte de z da ficha."""
    return {**medida, "passa": medida["z"] is not None and medida["z"] >= p.z}


def contra(
    a: e2.Amostra, candidata: str, p: Plano, reamostragens: int, semente: int
) -> dict[str, dict[str, Any]]:  # fmt: skip
    """As condições (2) e (3), como em `br_exp_003.contra`, com o percentil da ficha."""
    y = a.desfechos[p.desfecho]
    dist, out = e3.precisoes_reamostradas(a, p.desfecho, reamostragens, semente), {}
    minha = e3.precisao(a.regras[candidata], y)
    for r in A_VENCER:
        dela = e3.precisao(a.regras[r], y)
        limite = float(np.nanpercentile(dist[candidata] - dist[r], p.percentil))
        ok = minha is not None and dela is not None and math.isfinite(limite)
        out[r] = {"diferenca": float(minha - dela) if ok else None,  # type: ignore[operator]
                  "limite_inferior": limite if ok else None, "passa": ok and limite > 0}  # fmt: skip
    return out


def confere_a_medida(u: pd.DataFrame, a: e2.Amostra, regra: str, erro: float, p: Plano, reamostragens: int,
                     semente: int) -> list[str]:  # fmt: skip
    """Os decis e o erro da condição (1) são os das funções da confirmação dos EUA, na mesma amostra e no mesmo
    sorteio."""
    out = []
    if not np.array_equal(pa.decis(a.ex, a.alav), e5.decis(u, "alavancagem")):
        out.append("os decis não são os de us_exp_005.decis")
    esperado = pa.erro_bootstrap(a.ex, a.alav, {regra: a.regras[regra]}, a.desfechos[p.desfecho], a.inicio, a.tamanho,
                                 reamostragens, np.random.default_rng(semente))[regra]  # fmt: skip
    if not math.isclose(erro, esperado, rel_tol=1e-12):
        out.append("o erro não é o de poder_alerta.erro_bootstrap")
    return out


def _so_as_novas(
    novas: e2.Amostra, candidata: str, medida: Mapping[str, Any], todas: e2.Amostra, p: Plano
) -> dict[str, Any]:
    """A candidata só entre as companhias que nunca tinham tido o acontecimento, sem o que, por diferença com a medida
    principal, revelaria de 1 a 4 empresa-anos ou acontecimentos."""
    c = e3.celula(novas, candidata, p.desfecho)
    x, y = todas.regras[candidata], todas.desfechos[p.desfecho]
    dela, dela_y = novas.regras[candidata], novas.desfechos[p.desfecho]
    restos = (
        int(x.sum() - dela.sum()),
        int((~x).sum() - (~dela).sum()),
        int((x & y).sum() - (dela & dela_y).sum()),
        int((~x & y).sum() - (~dela & dela_y).sum()),
    )
    if not all(e2._visivel(n) for n in restos):
        c |= dict.fromkeys(("em_alerta", "eventos", "eventos_em_alerta", "precisao", "alarmes_por_acerto",
                            "parte_dos_eventos", "taxa_de_base"))  # fmt: skip
    return {**c, **e3.sem_o_que_revela(medida, c)}


def mede(
    u: pd.DataFrame, alertas: Mapping[str, np.ndarray], candidata: str, p: Plano, reamostragens: int, semente: int,
    total_visivel: bool = True,
) -> tuple[list[str], dict[str, Any]]:  # fmt: skip
    """A medida única de uma candidata, contra as duas regras a vencer. Uma lista de outra candidata é recusada antes de
    qualquer conta."""
    if set(alertas) != {candidata, *A_VENCER}:
        raise ValueError("a medida única só recebe a candidata e as duas regras a vencer")
    linhas = linhas_de(u, p, p.medida)
    a = amostra(u, alertas, linhas, p)
    dentro = no_corte(e3.nos_decis(a, candidata, p.desfecho, reamostragens, semente), p)
    if dentro["erro"] is not None:
        s = u.iloc[linhas].reset_index(drop=True)
        if problemas := confere_a_medida(s, a, candidata, dentro["erro"], p, reamostragens, semente):
            return problemas, {}
    diferencas = contra(a, candidata, p, reamostragens, semente)
    novas = amostra(u, alertas, linhas[~u[JA_TEVE].to_numpy(bool)[linhas]], p)
    so_novas = no_corte(e3.nos_decis(novas, candidata, p.desfecho, reamostragens, semente), p)
    condicoes = {
        "1_dentro_dos_decis": dentro["passa"], "2_acima_da_regra_boba": diferencas[BOBA]["passa"],
        "3_acima_do_historico": diferencas[HISTORICO]["passa"],
        "a_1_so_entre_as_que_nunca_tiveram": so_novas["passa"],
    }  # fmt: skip
    celulas = [e3.celula(a, r, p.desfecho, total_visivel) for r in (candidata, *A_VENCER)]
    por = {c["regra"]: c for c in celulas}
    return [], {
        "leitura": leitura(*condicoes.values()), "condicoes": condicoes,
        "medida": {
            "exercicios": list(p.medida), "corte_de_z": p.z, "percentil": p.percentil,
            "dentro_dos_decis": e3.sem_o_que_revela(dentro, por[candidata]),
            "contra": {r: e3.sem_o_que_revela(d, por[candidata], por[r]) for r, d in diferencas.items()},
            "so_as_que_nunca_tiveram": _so_as_novas(novas, candidata, so_novas, a, p),
            "medidas": e3._tabela(celulas),
        },
    }  # fmt: skip
