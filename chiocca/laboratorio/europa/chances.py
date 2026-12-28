"""A chance de a versão 1 do índice, medida uma vez só nos dados da Europa, mostrar ligação e vencer a alavancagem (item
3e da mensagem de Roberto de 28/12/2026). Exploratório, não registrado. Só simulação: nenhum relatório é aberto, e
nenhuma correção é lida.

De verdade é só quem tem dois exercícios seguidos, pelo índice do filings.xbrl.org (`chiocca.europa.pares`): a lista é a
do primeiro exercício, e a correção apareceria no relatório do segundo. A alavancagem, a nota do índice e as correções
são sorteadas por nós:

- a parte das duas listas em comum é a que o BR-EXP-009 já publicou para a versão 1 e a regra boba, a do Brasil e a dos
  EUA; quanto a mesma companhia volta às listas é ajustado às companhias por lugar que o US-EXP-011 publicou;
- a companhia que já se corrigiu tem mais chance que as outras: as duas razões das simulações do Brasil;
- a taxa de correções e quantas vezes o sorteio cada lista acerta são as que Roberto pediu.

Nem todo relatório teria nota: a amostra diz em quantos existem as contas que ela pede. Por isso há uma segunda tabela,
só com essa parte das empresa-anos, tirada ao acaso.

A medida é a do US-EXP-011, sem mudar nenhuma linha: os 10% de cada exercício, a DR da lista dentro dos decis de
alavancagem ("aparece ligação") e a precisão da lista menos a da alavancagem; "vence" pede as duas. O corte é o de um
braço e uma leitura só: o limite inferior de 95%, de um lado, acima de zero.

Uso: python -m chiocca.laboratorio.europa.chances PASTA (a mesma de chiocca.europa)
"""

from __future__ import annotations

import json
import os
import sys
from collections.abc import Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from chiocca import europa
from chiocca.base import RAIZ
from chiocca.laboratorio import ficha_br, registro, saida
from chiocca.laboratorio.brasil import br_exp_003 as e3
from chiocca.laboratorio.brasil import simulacao_dados_novos as v1
from chiocca.laboratorio.brasil import simulacao_v2 as v2
from chiocca.laboratorio.eua import us_exp_005 as e5
from chiocca.laboratorio.eua import us_exp_011 as e11
from chiocca.laboratorio.eua import us_exp_011_simulacao as s11
from chiocca.v2.estudo2 import secundaria

TAXAS = (0.02, 0.04, 0.06)
DO_INDICE, DA_ALAVANCAGEM = (1.5, 2.0), (1.2, 1.4)  # vezes o sorteio, como Roberto pediu
SEM_LIGACAO = None  # a lista do índice só acerta mais pelo que tem em comum com a da alavancagem
LISTAS, SIMULACOES, REAMOSTRAGENS = 4, 500, 1000  # listas sorteadas por caso e simulações com cada uma
SEMENTE = 20261228
VOLTA_DA_ALAVANCAGEM, VOLTA_DO_INDICE = 0.77, 0.35  # a parte da nota que é da companhia (ver `volta_as_listas`)
DESTINO = RAIZ / "docs" / "laboratorio" / "europa" / "chances.json"
DO_009 = ficha_br.PASTA / "simulacoes" / "BR-EXP-009-v1.json"
DO_US_011 = registro.RESULTADOS / "US-EXP-011-v1.json"
LISTA_I, LISTA_A = e11.INDICE, e11.ALAVANCAGEM


def em_comum() -> dict[str, float]:
    """A parte da lista da versão 1 que também está na da regra boba, em cada país (BR-EXP-009)."""
    listas = json.loads(DO_009.read_text(encoding="utf-8"))["listas"]
    return {p: d["em_comum_com_a_versao_1"]["regra_boba"] / d["na_lista"] for p, d in listas.items()}


def painel(pares: Sequence[tuple[str, int]]) -> pd.DataFrame:
    """As empresa-anos em que a lista é feita (o primeiro dos dois exercícios), com a companhia como um número."""
    codigos = {lei: i for i, lei in enumerate(sorted({lei for lei, _ in pares}), 1)}
    m = pd.DataFrame({"codigo": [codigos[lei] for lei, _ in pares], "exercicio": [ano - 1 for _, ano in pares]})
    return m.sort_values(["codigo", "exercicio"], ignore_index=True)


def parte_com_nota(m: pd.DataFrame, parte: float, semente: int = SEMENTE) -> pd.DataFrame:
    """Só `parte` das empresa-anos, tirada ao acaso."""
    return m.sample(frac=parte, random_state=semente).sort_values(["codigo", "exercicio"], ignore_index=True)


def _correlacao(parte: float, quantas: int = 400_000) -> float:
    """A correlação das duas notas que põe `parte` da lista de uma também na da outra (10% cada), por bissecção."""
    x, y = np.random.default_rng(0).standard_normal((2, quantas))
    baixo, alto = 0.0, 1.0
    for _ in range(25):
        r = (baixo + alto) / 2
        outra = r * x + np.sqrt(1 - r * r) * y
        juntas = ((x > np.quantile(x, 0.9)) & (outra > np.quantile(outra, 0.9))).sum() / (quantas / 10)
        baixo, alto = (r, alto) if juntas < parte else (baixo, r)
    return (baixo + alto) / 2


def notas(m: pd.DataFrame, r: float, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    """A alavancagem e a nota do índice de cada empresa-ano: duas normais com a correlação `r`, cada uma com uma parte
    da companhia, que não muda de um ano para o outro."""
    cia = m.codigo.to_numpy(np.int64) - 1

    def normal(da_companhia: float) -> np.ndarray:
        fixa = rng.standard_normal(cia.max() + 1)[cia]
        out: np.ndarray = np.sqrt(da_companhia) * fixa + np.sqrt(1 - da_companhia) * rng.standard_normal(len(cia))
        return out

    alavancagem = normal(VOLTA_DA_ALAVANCAGEM)
    # a parte própria do índice volta menos, para o índice inteiro voltar VOLTA_DO_INDICE
    propria = max(0.0, (VOLTA_DO_INDICE - r * r * VOLTA_DA_ALAVANCAGEM) / (1 - r * r))
    return alavancagem, r * alavancagem + np.sqrt(1 - r * r) * normal(propria)


def ordens(m: pd.DataFrame, alavancagem: np.ndarray, indice: np.ndarray) -> dict[str, np.ndarray]:
    cia = m.codigo.to_numpy(np.int64)
    return {LISTA_I: e11.posicoes(indice, alavancagem, cia), LISTA_A: e11.posicoes(alavancagem, alavancagem, cia)}


def fatores(
    no_indice: np.ndarray, na_alavancagem: np.ndarray, do_indice: float | None, da_alavancagem: float
) -> np.ndarray:
    """Quantas vezes a taxa média é a chance de cada empresa-ano, para a lista do índice ter `do_indice` vezes a taxa e
    a da alavancagem, `da_alavancagem` vezes. Quem está nas duas tem o produto dos dois efeitos. Sem `do_indice`, estar
    na lista do índice não muda nada."""
    n, k, j = len(no_indice), int(no_indice.sum()), int(na_alavancagem.sum())
    ambas = int((no_indice & na_alavancagem).sum())
    x, y, base = 1.0, da_alavancagem, 1.0
    for _ in range(500):
        if do_indice is not None:
            x = do_indice * k / (base * (ambas * y + k - ambas))
        y = da_alavancagem * j / (base * (ambas * x + j - ambas))
        base = n / (ambas * x * y + (k - ambas) * x + (j - ambas) * y + n - k - j + ambas)
    out: np.ndarray = base * np.where(no_indice, x, 1.0) * np.where(na_alavancagem, y, 1.0)
    return out


def _um_lote(caso: tuple[pd.DataFrame, float, int, tuple[float, ...], int, int, int]) -> list[dict[str, Any]]:
    """Uma lista sorteada de cada nota e, com ela, todos os casos."""
    m, parte, qual, persistencias, simulacoes, reamostragens, semente = caso
    rng = np.random.default_rng((semente, round(1000 * parte), qual))
    ex = m.exercicio.to_numpy(np.int64)
    alavancagem, indice = notas(m, _correlacao(parte), rng)
    o, dec = ordens(m, alavancagem, indice), e5.decis(m.assign(alavancagem=alavancagem), "alavancagem")
    listas = {k: e11.lista(pos, ex) for k, pos in o.items()}
    dif, dr = s11.pesos_das_reamostragens(m.codigo.to_numpy(str), ex, o, dec, reamostragens, semente + qual)
    estrutura = m.assign(comparavel=True)
    out = []
    for taxa in TAXAS:
        do_ano = {int(a): {e3.QUEDA: taxa, "outras": 0.0} for a in np.unique(ex)}
        for do_indice in (*DO_INDICE, SEM_LIGACAO):
            for da_alavancagem in DA_ALAVANCAGEM:
                fator = fatores(listas[LISTA_I], listas[LISTA_A], do_indice, da_alavancagem)
                for persistencia in persistencias:
                    y = v2.sorteia(estrutura, fator, do_ano, persistencia, simulacoes, rng)[0].astype(np.float32)
                    acima = [np.percentile(w @ y, secundaria.PERCENTIL_INFERIOR, axis=0) > 0 for w in (dif, dr)]
                    out.append(
                        {
                            "taxa": taxa,
                            "indice": do_indice or 0.0,
                            "alavancagem": da_alavancagem,
                            "persistencia": round(persistencia, 2),
                            "em_comum": round(parte, 3),
                            "ligacao": float(acima[1].mean()),
                            "acima": float(acima[0].mean()),
                            "vence": float((acima[0] & acima[1]).mean()),
                            **{f"acertos_{k}": float(y[x].sum(axis=0).mean()) for k, x in listas.items()},
                            "correcoes": float(y.sum(axis=0).mean()),
                        }
                    )
    return out


def simula(
    m: pd.DataFrame,
    partes: Sequence[float],
    persistencias: Sequence[float],
    listas: int = LISTAS,
    simulacoes: int = SIMULACOES,
    reamostragens: int = REAMOSTRAGENS,
    semente: int = SEMENTE,
    processos: int = 1,
) -> list[dict[str, Any]]:
    """Em cada taxa e força, a menor e a maior chance entre as duas partes em comum e as duas persistências, cada uma a
    média de `listas` × `simulacoes`."""
    lotes = [(m, p, q, tuple(persistencias), simulacoes, reamostragens, semente) for p in partes for q in range(listas)]
    if processos > 1:
        with ProcessPoolExecutor(processos, mp_context=get_context("spawn")) as e:
            linhas = [x for lote in e.map(_um_lote, lotes) for x in lote]
    else:
        linhas = [x for lote in map(_um_lote, lotes) for x in lote]
    t, out = pd.DataFrame(linhas), []
    for (taxa, do_indice, da_alavancagem), g in t.groupby(["taxa", "indice", "alavancagem"], sort=False):
        casos = g.groupby(["em_comum", "persistencia"])[["ligacao", "acima", "vence"]].mean()
        out.append(
            {
                "correcoes_em_cada_100": round(100 * float(taxa)),
                "indice_vezes_o_sorteio": float(do_indice) or None,
                "alavancagem_vezes_o_sorteio": float(da_alavancagem),
                **{c: [round(float(casos[c].min()), 3), round(float(casos[c].max()), 3)] for c in casos},
                "correcoes_esperadas": round(float(g.correcoes.mean())),
                "acertos_do_indice": round(float(g[f"acertos_{LISTA_I}"].mean()), 1),
                "acertos_da_alavancagem": round(float(g[f"acertos_{LISTA_A}"].mean()), 1),
            }
        )
    return out


def volta_as_listas(m: pd.DataFrame, parte: float, semente: int = SEMENTE) -> dict[str, float]:
    """Os lugares em cada lista por companhia que aparece nela: quanto a mesma companhia volta."""
    ex = m.exercicio.to_numpy(np.int64)
    o = ordens(m, *notas(m, _correlacao(parte), np.random.default_rng(semente)))
    listas = {k: e11.lista(pos, ex) for k, pos in o.items()}
    return {k: float(x.sum() / m.codigo[x].nunique()) for k, x in listas.items()}


def publicado_do_us_exp_011() -> dict[str, float]:
    """Os lugares por companhia nas duas listas do US-EXP-011."""
    c = json.loads(DO_US_011.read_text(encoding="utf-8"))["lista"]["ordenacoes"]["celulas"]
    return {x["ordenacao"]: x["empresa_anos"] / x["companhias"] for x in c if x["ordenacao"] in (LISTA_I, LISTA_A)}


def main(argv: Sequence[str] | None = None) -> int:
    pasta = Path((argv if argv is not None else sys.argv[1:])[0])
    if DESTINO.exists():
        raise SystemExit("europa: a simulação das chances já existe; ela é feita uma vez")
    caminho, linha = europa.guardado(pasta, europa.INDICE)
    dois = europa.pares(europa.sem_a_ucrania(europa.sem_repetidos(europa.le_o_indice(caminho)[0])))
    m, partes = painel(dois), em_comum()
    persistencias = (v1.persistencia_anual(), v1.OUTRA_PERSISTENCIA)
    amostra = json.loads((RAIZ / europa.JSON).read_text(encoding="utf-8"))["amostra"]
    so_com_nota = parte_com_nota(m, amostra["com_nota"] / amostra["relatorios"])
    tabelas = [simula(x, list(partes.values()), persistencias, processos=os.cpu_count() or 1) for x in (m, so_com_nota)]
    destino = saida.grava(resultado(m, so_com_nota, linha, partes, persistencias, tabelas), DESTINO)
    print(destino.relative_to(RAIZ))
    return 0


def resultado(
    m: pd.DataFrame,
    so_com_nota: pd.DataFrame,
    linha: Mapping[str, str],
    partes: Mapping[str, float],
    persistencias: Sequence[float],
    tabelas: Sequence[Sequence[Mapping[str, Any]]],
) -> dict[str, Any]:
    def tabela(x: pd.DataFrame, linhas: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
        return {
            "empresa_anos": len(x),
            "companhias_distintas": int(x.codigo.nunique()),
            "na_lista": sum(e11.orcamento(int(n)) for n in x.groupby("exercicio").size()),
            "linhas": [r for r in linhas if r["indice_vezes_o_sorteio"] is not SEM_LIGACAO],
            "sem_ligacao": [r for r in linhas if r["indice_vezes_o_sorteio"] is SEM_LIGACAO],
        }

    return {
        "id": "chances-da-europa",
        "gerado_por": "python -m chiocca.laboratorio.europa.chances",
        "o_que_e": "a chance de a versão 1 do índice mostrar ligação e vencer a alavancagem na Europa, só com "
        "simulação: as notas, a alavancagem e as correções são sorteadas; nenhum relatório é aberto",
        "indice_do_site_sha256": linha["sha256"],
        "simulacoes_por_caso": LISTAS * SIMULACOES,
        "reamostragens": REAMOSTRAGENS,
        "semente": SEMENTE,
        "corte": f"o percentil {secundaria.PERCENTIL_INFERIOR:g} das reamostragens acima de zero",
        "parte_das_listas_em_comum": {p: round(x, 3) for p, x in partes.items()},
        "quem_ja_se_corrigiu_tem_quantas_vezes_a_chance": [round(x, 2) for x in persistencias],
        "todas": tabela(m, tabelas[0]),
        "so_com_nota": tabela(so_com_nota, tabelas[1]),
    }


if __name__ == "__main__":
    sys.exit(main())
