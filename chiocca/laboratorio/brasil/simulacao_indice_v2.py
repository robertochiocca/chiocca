"""A simulação do BR-EXP-009, feita antes de rodar: em quantas vezes a melhor das quatro variantes passaria pela porta
só por sorte e, no acréscimo pedido por Roberto em 27/12/2026, em quantas uma variante melhor de verdade seria a
escolhida e passaria, se acertasse 1,25 e 1,5 vez o que a versão 1 acerta. Exploratório, não registrado.

Nenhum acontecimento de verdade é lido. De verdade são as seis listas dos dois países, feitas só com as contas (a versão
1, a regra boba e as quatro variantes): o quanto elas se repetem muda muito a resposta. Os acontecimentos são sorteados.
A chance de cada empresa-ano sai de um ajuste que dá, em média, os acontecimentos de cada exercício e os acertos que o
caso supõe para cada lista (`chances`): fora isso, a empresa-ano não tem nada de especial.

O que se supõe de cada lista:
- no Brasil, a versão 1 e a regra boba acertam, em média, o que o BR-EXP-008 publicou para estas mesmas listas;
- nos EUA, o que elas acertam em 2011 a 2016 não está publicado, e vale a proporção sobre o sorteio de 2018 a 2024
  (US-EXP-011);
- cada variante acerta o mesmo que a versão 1, menos a que o caso supõe melhor, nos dois países.
As empresa-anos em que não dá para ver o acontecimento contam como sem ele, e cada acontecimento é sorteado sozinho: de
verdade, a mesma companhia às vezes repete. Se a lista de uma variante repete quase toda a da versão 1, ela não tem como
acertar tão mais que ela: o caso sai sem número.

Uso: python -m chiocca.laboratorio.brasil.simulacao_indice_v2
"""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from chiocca.base import RAIZ
from chiocca.laboratorio import ficha_br, registro, reserva_br, saida
from chiocca.laboratorio.brasil import br_exp_001 as e1
from chiocca.laboratorio.brasil import br_exp_008 as b8
from chiocca.laboratorio.brasil import br_exp_009 as x
from chiocca.laboratorio.brasil import indice_de_pesos as ip
from chiocca.laboratorio.brasil import indice_v2 as v2
from chiocca.laboratorio.eua import para_o_br_exp_008 as eua_008

FICHA = ficha_br.PASTA / f"{x.ID}-v{x.VERSAO}.json"
DESTINO = ficha_br.PASTA / "simulacoes" / f"{x.ID}-v{x.VERSAO}.json"
US_EXP_011 = RAIZ / "docs" / "laboratorio" / "resultados" / "US-EXP-011-v1.json"
REGRAS = (v2.VERSAO_1, v2.BOBA, *v2.VARIANTES)
PRIMEIRA = len(REGRAS) - len(v2.VARIANTES)  # a coluna da primeira variante
FATORES = (1.25, 1.5)
SIMULACOES, SEMENTE = 20_000, 20261227
PASSOS, TOLERANCIA = 200, 1e-8
BRASIL, EUA = ip.PAISES


class Impossivel(ValueError):
    """As listas se repetem tanto que nenhuma chance dá os acertos pedidos."""


@dataclass(frozen=True)
class Celulas:
    """As avaliadas de um país, juntas pelo exercício e pelas listas em que estão: só isto entra na conta."""

    exercicio: np.ndarray
    nas_listas: np.ndarray  # células × as seis listas, 0 ou 1
    n: np.ndarray

    @property
    def anos(self) -> list[int]:
        return [int(a) for a in np.unique(self.exercicio)]

    def do_ano(self, a: int) -> np.ndarray:
        out: np.ndarray = self.exercicio == a
        return out


@dataclass(frozen=True)
class Premissas:
    """Por país: os acontecimentos de cada exercício e os acertos esperados da versão 1 e da regra boba."""

    eventos: Mapping[str, Mapping[int, float]]
    versao_1: Mapping[str, float]
    boba: Mapping[str, float]


def celulas(t: pd.DataFrame, listas: Mapping[str, np.ndarray]) -> Celulas:
    q = pd.DataFrame({"ex": t.exercicio.to_numpy(), **{r: listas[r].astype(int) for r in REGRAS}})
    g = q.groupby(["ex", *REGRAS]).size().reset_index(name="n")
    return Celulas(g.ex.to_numpy(), g[list(REGRAS)].to_numpy(float), g.n.to_numpy())


def chances(c: Celulas, eventos: Mapping[int, float], acertos: np.ndarray) -> np.ndarray:
    """A chance do acontecimento em cada célula, com a soma pedida em cada exercício e em cada lista. É a menos
    comprometida que dá essas somas: uma parcela por exercício e uma por lista, no logaritmo da razão de chances
    (Newton)."""
    x_ = np.column_stack([*(c.do_ano(a) for a in c.anos), c.nas_listas]).astype(float)
    alvo = np.r_[[eventos[a] for a in c.anos], acertos]
    taxa = np.array([eventos[a] / c.n[c.do_ano(a)].sum() for a in c.anos])
    b = np.r_[np.log(taxa / (1 - taxa)), np.zeros(c.nas_listas.shape[1])]

    def perda(b_: np.ndarray) -> float:
        return float(c.n @ np.logaddexp(0, x_ @ b_) - alvo @ b_)

    for _ in range(PASSOS):
        p: np.ndarray = 1 / (1 + np.exp(-np.clip(x_ @ b, -500, 500)))
        falta = alvo - (c.n * p) @ x_
        if np.abs(falta).max() < TOLERANCIA:
            return p
        curva = (x_ * (c.n * p * (1 - p))[:, None]).T @ x_
        passo, t = np.linalg.lstsq(curva, falta, rcond=None)[0], 1.0
        while t > 1e-6 and not perda(b + t * passo) <= perda(b):
            t /= 2
        b = b + t * passo
    raise Impossivel("simulação: as listas não permitem os acertos pedidos")


def escolhe_e_passa(
    acertos: Mapping[str, np.ndarray], sorteio: Mapping[str, np.ndarray]
) -> tuple[np.ndarray, np.ndarray]:
    """`indice_v2.escolhe` e `indice_v2.porta` em muitas simulações de uma vez (simulações × as seis listas): a posição
    da escolhida em `VARIANTES` e se ela passa. A média é arredondada na 10ª casa para o empate ser empate."""
    media = np.sum([acertos[p][:, PRIMEIRA:] / sorteio[p][:, PRIMEIRA:] for p in ip.PAISES], axis=0)
    escolhida: np.ndarray = np.round(media, 10).argmax(axis=1)  # no empate, a primeira: a ordem de `VARIANTES`
    i, passa = np.arange(len(escolhida)), np.ones(len(escolhida), dtype=bool)
    for p in ip.PAISES:
        dela = acertos[p][i, PRIMEIRA + escolhida]
        passa &= (dela > acertos[p][:, 0]) & (dela > acertos[p][:, 1]) & (dela > sorteio[p][i, PRIMEIRA + escolhida])
    return escolhida, passa


def _sorteia(c: Celulas, p: np.ndarray, n: int, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    """Os acertos de cada lista e os que um sorteio teria, em cada simulação."""
    eventos = rng.binomial(c.n, p, size=(n, len(c.n)))
    dos_anos = np.column_stack([c.do_ano(a) for a in c.anos]).astype(float)
    parte = np.array([(c.n * c.do_ano(a)) @ c.nas_listas / c.n[c.do_ano(a)].sum() for a in c.anos])
    return np.rint(eventos @ c.nas_listas).astype(int), eventos @ dos_anos @ parte


def _caso(
    c: Mapping[str, Celulas], q: Premissas, melhor: str | None, fator: float, n: int, semente: np.random.SeedSequence
) -> tuple[np.ndarray, np.ndarray, float]:
    """A escolhida e se ela passa em cada simulação, e a maior chance que o caso dá a uma empresa-ano."""
    acertos, sorteio, maior = {}, {}, 0.0
    for p, s in zip(ip.PAISES, semente.spawn(len(ip.PAISES)), strict=True):
        das_variantes = [q.versao_1[p] * (fator if v == melhor else 1) for v in v2.VARIANTES]
        chance = chances(c[p], q.eventos[p], np.array([q.versao_1[p], q.boba[p], *das_variantes]))
        acertos[p], sorteio[p] = _sorteia(c[p], chance, n, np.random.default_rng(s))
        maior = max(maior, float(chance.max()))
    return (*escolhe_e_passa(acertos, sorteio), maior)


def simula(
    c: Mapping[str, Celulas], q: Premissas, simulacoes: int, semente: int, fatores: Sequence[float] = FATORES
) -> dict[str, Any]:
    """Os casos: nenhuma variante melhor que a versão 1 (passar é só sorte), e cada uma melhor, com cada fator. O que as
    listas não permitem sai sem número."""
    casos = [(v, f) for v in v2.VARIANTES for f in fatores]
    da_sorte, *sementes = np.random.SeedSequence(semente).spawn(1 + len(casos))
    escolhida, passa, _ = _caso(c, q, None, 1, simulacoes, da_sorte)
    linhas = []
    for (v, f), s in zip(casos, sementes, strict=True):
        linha: dict[str, Any] = {"variante": v, "fator": f}
        try:
            e, ok, maior = _caso(c, q, v, f, simulacoes, s)
        except Impossivel:
            linhas.append({**linha, "escolhida": None, "escolhida_e_passa": None, "maior_chance": None})
            continue
        dela = e == v2.VARIANTES.index(v)
        linha |= {"escolhida": round(float(dela.mean()), 4), "escolhida_e_passa": round(float((dela & ok).mean()), 4)}
        linhas.append({**linha, "maior_chance": round(maior, 3)})
    sorte = {v: round(float((escolhida == i).mean()), 4) for i, v in enumerate(v2.VARIANTES)}
    return {"nenhuma_melhor": {"passa": round(float(passa.mean()), 4), "escolhida": sorte}, "linhas": linhas}


def premissas(na_lista: Mapping[str, Mapping[int, int]], avaliadas: Mapping[str, Mapping[int, int]]) -> Premissas:
    """As premissas de cada país, só dos resultados já publicados; o tamanho das listas e o das avaliadas de cada
    exercício servem para a conta do sorteio."""
    do_008 = x.publicado_no_008()
    por = {c["regra"]: c for c in do_008["fora_da_dobra"]["medidas"]["celulas"]}
    com = {int(a["exercicio"]): int(a["com_a_medida"]) for a in do_008["aprendizado"]["por_exercicio_no_brasil"]}
    taxa = por[ip.SIMPLES]["eventos"] / sum(com.values())
    positivas = {int(a): float(v["positivas"]) for a, v in eua_008.publicado().items()}
    sorteio = sum(positivas[a] * na_lista[EUA][a] / avaliadas[EUA][a] for a in positivas)
    lista = json.loads(US_EXP_011.read_text(encoding="utf-8"))["lista"]
    vezes = {c["ordenacao"]: c["acertos"] / lista["sorteio_acertaria"] for c in lista["ordenacoes"]["celulas"]}
    return Premissas(
        eventos={BRASIL: {a: n * taxa for a, n in com.items()}, EUA: positivas},
        versao_1={BRASIL: float(por[ip.SIMPLES]["eventos_em_alerta"]), EUA: sorteio * vezes["indice"]},
        boba={BRASIL: float(por[v2.BOBA]["eventos_em_alerta"]), EUA: sorteio * vezes["alavancagem"]},
    )


def _por_ano(t: pd.DataFrame, quais: np.ndarray | None = None) -> dict[int, int]:
    ex = t.exercicio if quais is None else t.exercicio[quais]
    return {int(a): int(n) for a, n in ex.value_counts().sort_index().items()}


def grava(simulacoes: int = SIMULACOES) -> Path:
    entradas = ficha_br.entradas_vigentes(registro.le(FICHA))
    if problemas := b8.confere_entradas(entradas):
        raise SystemExit(f"{x.ID}: as entradas locais não têm os SHA-256 da ficha; nada é lido: {problemas}")
    indice = reserva_br.le_indice_congelado()
    paises = {BRASIL: x.do_brasil(com_acontecimento=False), EUA: x.dos_eua(com_desfecho=False)}
    x._para(b8.confere_a_conferencia(registro.le(b8.CONFERENCIA), paises[BRASIL], paises[EUA]))
    x._para(x.confere_as_constantes(paises, indice))
    listas = {p: v2.listas(t, v2.notas(t, indice, p)) for p, t in paises.items()}
    da_1 = {p: d[v2.VERSAO_1] for p, d in listas.items()}
    q = premissas({p: _por_ano(t, da_1[p]) for p, t in paises.items()}, {p: _por_ano(t) for p, t in paises.items()})
    feito = simula({p: celulas(t, listas[p]) for p, t in paises.items()}, q, simulacoes, SEMENTE)
    return saida.grava({
        "id": x.ID, "versao_da_ficha": x.VERSAO, "gerado_por": f"python -m {__spec__.name}", "usa_desfecho": False,
        "o_que_e": "em quantas simulações a melhor das quatro variantes passa pela porta sem nenhuma ser melhor que a "
        "versão 1, e em quantas uma melhor de verdade é a escolhida e passa; as listas são as de verdade, e os "
        "acontecimentos são sorteados",
        "simulacoes": simulacoes, "semente": SEMENTE,
        "premissas": {
            "acontecimentos_por_exercicio": {p: {str(a): round(n, 2) for a, n in d.items()}
                                             for p, d in q.eventos.items()},
            "acertos_esperados": {v2.VERSAO_1: {p: round(v, 2) for p, v in q.versao_1.items()},
                                  v2.BOBA: {p: round(v, 2) for p, v in q.boba.items()}},
        },
        "listas": {p: {"avaliadas": len(paises[p]), "na_lista": int(da_1[p].sum()),
                       "em_comum_com_a_versao_1": {r: e1.conta(int((d[r] & da_1[p]).sum())) for r in REGRAS[1:]}}
                   for p, d in listas.items()},
        **feito, "entradas": entradas,
    }, DESTINO)  # fmt: skip


if __name__ == "__main__":
    print(grava().relative_to(RAIZ))
