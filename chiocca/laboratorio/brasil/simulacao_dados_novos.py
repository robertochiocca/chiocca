"""A chance de cada leitura das fichas dos dados novos, BR-EXP-006 e BR-EXP-007, calculada antes de Roberto decidir se
elas rodam. Exploratório, não registrado.

Nenhum sinal e nenhum acontecimento de verdade entram: a lista de 10% da candidata, o que dá para medir e os
acontecimentos são sorteados. De verdade, só a lista das empresa-anos avaliadas pelo v1 e a alavancagem delas (o
resultado do estudo 1) e as contagens já publicadas (docs/dados_novos_numeros.json), pela média de cada janela. Metade
do valor sorteado da candidata é da companhia e metade é do ano, para a mesma companhia voltar à lista em vários anos.

A conta de cada simulação é a do BR-EXP-003 (`br_exp_003._lote`), sem mudar nenhuma linha dela: as mesmas três
condições, a leitura "acrescenta" (a escolhida não venceu o histórico de republicações), a mesma janela da medida e a
mesma semente. Quem já teve o acontecimento tem mais chance de ter de novo; quantas vezes mais, nos dados novos, não foi
contado: são usados dois valores, o das republicações anuais, já publicado, e 4. Com 5, e 3 vezes de efeito, a chance de
quem já teve o problema no documento passaria de 100%.

Uso: python -m chiocca.laboratorio.brasil.simulacao_dados_novos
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

from chiocca.base import RAIZ
from chiocca.laboratorio import ficha_br, reserva_br, saida
from chiocca.laboratorio.brasil import br_exp_003 as e3

CONTAGEM = RAIZ / "docs" / "dados_novos_numeros.json"
FICHAS = {"BR-EXP-006": "trimestre_para_menos", "BR-EXP-007": "problema_no_documento"}
VERSAO = 1
SORTEADA = "sorteada"
JANELAS = {"2010-2016": range(2010, 2017), "2018-2022": range(2018, 2023)}
OUTRA_PERSISTENCIA = 4.0
Taxas = dict[int, dict[str, float]]


def destino(ficha: str) -> Path:
    return ficha_br.PASTA / "simulacoes" / f"{ficha}-v{VERSAO}.json"


def taxas(numeros: Mapping[str, Any], ficha: str) -> tuple[Taxas, dict[int, float]]:
    """Das contagens publicadas: a taxa do acontecimento e a do que só entra no histórico, pela média da janela de cada
    exercício, e a parte das avaliadas em que dá para medir."""
    d = numeros["desfechos_novos"][FICHAS[ficha]]
    n = {nome: (j["acontecimentos"], j["empresa_anos"]) for nome, j in d["janelas"].items()}
    do_meio = tuple(n["todos"][i] - sum(n[j][i] for j in JANELAS) for i in (0, 1))  # 2017
    outras = 0.0
    if ficha == "BR-EXP-006":  # toda reapresentação e toda republicação anual contam no histórico, e não só as quedas
        t = numeros["itr"]["com_a_republicacao_anual"]["todas"]
        qualquer = t["reapresentou_o_itr"] + t["republicou_o_ano"] - t["tambem_republicou_o_ano"]
        outras = (qualquer - n["todos"][0]) / t["empresa_anos"]
    por, cobertura = {}, {}
    for ano, cobertas in d["cobertura_por_exercicio"].items():
        if not cobertas:
            continue
        a = int(ano)
        eventos, empresa_anos = next((n[nome] for nome, anos in JANELAS.items() if a in anos), do_meio)
        por[a] = {e3.QUEDA: eventos / empresa_anos, "outras": outras}
        cobertura[a] = cobertas / numeros["universo"]["por_exercicio"][ano]
    return por, cobertura


def estrutura(estudo_1: pd.DataFrame, cobertura: Mapping[int, float], rng: np.random.Generator) -> pd.DataFrame:
    """As empresa-anos de uma rodada, na ordem da companhia e da data: a alavancagem e a lista da regra boba, de
    verdade; a lista de 10% da candidata e o que dá para medir, sorteados."""
    s = estudo_1[estudo_1.amostra.eq("nao_financeira") & estudo_1.avaliada.astype(bool)]
    s = s[s.exercicio.isin(list(cobertura))].assign(codigo=lambda t: t.cd_cvm.astype(int))
    s = s.sort_values(["codigo", "dt_refer"], kind="stable").reset_index(drop=True)
    ex, alav, codigo = e3._colunas(s)
    companhias, cia = np.unique(codigo, return_inverse=True)
    valor = rng.standard_normal(len(companhias))[cia] + rng.standard_normal(len(s))
    chance = np.array([cobertura[a] for a in ex.tolist()])
    return pd.DataFrame({"exercicio": ex, "codigo": codigo, "alavancagem": alav,
                         "comparavel": (rng.random(len(s)) < chance) & ~np.isnan(alav),  # sem ela, não há decil
                         SORTEADA: e3.no_orcamento(ex, valor, alav, codigo),
                         e3.BOBA: e3.no_orcamento(ex, alav, alav, codigo)})  # fmt: skip


def simula(
    estudo_1: pd.DataFrame,
    taxas_: Taxas,
    cobertura: Mapping[int, float],
    persistencias: Sequence[float],
    efeitos: Sequence[float] = e3.EFEITOS,
    simulacoes: int = e3.SIMULACOES,
    reamostragens: int = e3.REAMOSTRAGENS_DA_SIMULACAO,
    semente: int = 20261225,
    processos: int = 1,
) -> list[dict[str, Any]]:
    """A chance de cada leitura em cada caso. O resultado não depende do número de processos."""
    casos = [(p, f) for p in persistencias for f in efeitos]
    lotes = [min(e3.LOTE, simulacoes - i) for i in range(0, simulacoes, e3.LOTE)]
    sementes = iter(np.random.SeedSequence(semente).spawn(2 * len(casos) * len(lotes)))
    pedidos: list[Any] = []
    for p, f in casos:
        for k in lotes:
            e = estrutura(estudo_1, cobertura, np.random.default_rng(next(sementes)))
            pedidos.append((e, SORTEADA, f, taxas_, p, k, reamostragens, next(sementes)))
    if processos == 1:
        feitos = [e3._lote(x) for x in pedidos]
    else:
        with ProcessPoolExecutor(processos, mp_context=get_context("spawn")) as ex:
            feitos = list(ex.map(e3._lote, pedidos))
    out = []
    for i, (p, f) in enumerate(casos):
        n = np.sum(feitos[i * len(lotes) : (i + 1) * len(lotes)], axis=0)
        chances = {q: round(int(v) / simulacoes, 3) for q, v in zip(e3.LEITURAS, n, strict=True)}
        out.append({"persistencia": round(p, 2), "efeito": f, **chances})
    return out


def persistencia_anual() -> float:
    """Quantas vezes mais republica o ano quem republicou o anterior, pela contagem publicada."""
    p = json.loads(e3.CONTAGEM.read_text(encoding="utf-8"))["contagem"]["persistencia"]
    return float(p["taxa_se_republicada_antes"] / p["taxa_se_nao_republicada_antes"])


def grava(ficha: str) -> Path:
    numeros = json.loads(CONTAGEM.read_text(encoding="utf-8"))
    entradas = {"sinais_do_estudo_1": ficha_br.sha_registrado("sinais_do_estudo_1")}
    if problemas := reserva_br.confere_entradas(entradas):
        raise SystemExit(f"{ficha}: a entrada local não tem o SHA-256 registrado; nada é lido: {problemas}")
    taxas_, cobertura = taxas(numeros, ficha)
    persistencias = (persistencia_anual(), OUTRA_PERSISTENCIA)
    linhas = simula(reserva_br.le_sinais_do_estudo_1(), taxas_, cobertura, persistencias,
                    processos=os.cpu_count() or 1)  # fmt: skip
    resultado = {
        "id": ficha,
        "versao_da_ficha": VERSAO,
        "gerado_por": "python -m chiocca.laboratorio.brasil.simulacao_dados_novos",
        "o_que_e": f"a chance de cada leitura do {ficha} com a lista da candidata e os acontecimentos sorteados por "
        "nós; nenhum sinal e nenhum acontecimento de verdade são lidos",
        "simulacoes": e3.SIMULACOES,
        "reamostragens": e3.REAMOSTRAGENS_DA_SIMULACAO,
        "semente": 20261225,
        "taxas": {str(a): {k: round(v, 5) for k, v in t.items()} for a, t in taxas_.items()},
        "cobertura": {str(a): round(c, 5) for a, c in cobertura.items()},
        "quem_ja_teve_tem_quantas_vezes_a_chance": [round(p, 2) for p in persistencias],
        "linhas": linhas,
        "entradas": entradas,
    }
    return saida.grava(resultado, destino(ficha))


if __name__ == "__main__":
    for f in sys.argv[1:] or FICHAS:
        print(grava(f).relative_to(RAIZ))
