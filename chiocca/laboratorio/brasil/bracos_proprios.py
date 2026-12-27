"""Quantas listas lacradas até um teste dos dois braços próprios dizer alguma coisa: os números da proposta de
docs/laboratorio/brasil/proposta-dos-bracos.md, pedida por Roberto em 26/12/2026. Exploratório, não registrado.

Nenhum arquivo de demonstrações de 2024 em diante é aberto, e nada é cruzado com correções. As listas e as correções são
sorteadas, pelo desenho das simulações do BR-EXP-006 (`simulacao_v2`), sem mudar nenhuma conta: as mesmas três condições
e os cortes mais duros dele, porque são dois braços. De verdade, só as companhias avaliadas no estudo 1 com a
alavancagem delas, que fazem o papel das futuras, e contagens já publicadas. O exercício de 2022 faz o papel de uma
lista, os de 2020 a 2022, o de três, e os de 2018 a 2022, o de cinco. A chance sorteada para cada braço é a que ele
teve no BR-EXP-006, pelas contagens publicadas, e, ao lado, nenhuma ligação.

Uso: python -m chiocca.laboratorio.brasil.bracos_proprios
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
from chiocca.laboratorio.brasil import simulacao_dados_novos as v1
from chiocca.laboratorio.brasil import simulacao_v2 as v2

DO_008 = ficha_br.RESULTADOS / "BR-EXP-008-v1.json"
DO_006 = ficha_br.RESULTADOS / "BR-EXP-006-v2.json"
DESTINO = ficha_br.PASTA / "simulacoes" / "bracos-proprios.json"
LISTAS = (1, 3, 5)
BRACOS = {"demora": ("conduta", "demora"), "indice": ("indice", "indice")}  # a candidata e a regra no BR-EXP-006
CONDICOES = ("ligacao", "acima_da_regra_boba", "acima_do_historico")
JANELA = e3.MEDIDA[1] - e3.MEDIDA[0] + 1
SEMENTE = 20261227


def publicados() -> dict[str, Any]:
    """As contagens já publicadas de que a conta parte."""
    r = json.loads(DO_008.read_text(encoding="utf-8"))["aprendizado"]["paises"]["brasil"]
    r6 = json.loads(DO_006.read_text(encoding="utf-8"))
    ultimo, corte = r6["universo"]["por_exercicio"][-1], r6["candidatas"]["indice"]["medida"]
    return {
        "acontecimentos": r["acontecimentos"],
        "empresa_anos": r["com_a_medida"],
        "taxa": r["acontecimentos"] / r["com_a_medida"],
        "cobertura": r["com_a_medida"] / r["empresa_anos"],
        "avaliadas_por_exercicio": ultimo["avaliadas"],
        "na_lista_por_exercicio": ultimo["orcamento"],
        "de_que_exercicio": ultimo["exercicio"],
        "corte_de_z": corte["corte_de_z"],
        "percentil": corte["percentil"],
        "bracos": {
            k: _do_braco(r6["candidatas"][c]["medida"]["medidas"]["celulas"], v) for k, (c, v) in BRACOS.items()
        },
    }


def _do_braco(celulas: Sequence[Mapping[str, Any]], regra: str) -> dict[str, Any]:
    """O que o braço acertou no BR-EXP-006, e quantas vezes a chance dos outros a lista dele teve."""
    (c,) = [x for x in celulas if x["regra"] == regra]
    acertos, em_alerta = c["eventos_em_alerta"], c["em_alerta"]
    fora = (c["eventos"] - acertos) / (c["empresa_anos"] - em_alerta)
    return {
        "acertos": acertos,
        "em_alerta": em_alerta,
        "acontecimentos": c["eventos"],
        "empresa_anos": c["empresa_anos"],
        "um_sorteio_acertaria": round(em_alerta * c["eventos"] / c["empresa_anos"], 1),
        "vezes_a_chance_dos_outros": round(acertos / em_alerta / fora, 2),
    }


def tabela(p: Mapping[str, Any], listas: Sequence[int] = LISTAS) -> list[dict[str, Any]]:
    """O que se espera com cada número de listas, com o tamanho do último exercício avaliado no estudo 1."""
    return [
        {
            "listas": q,
            "avaliadas": q * p["avaliadas_por_exercicio"],
            "na_lista": q * p["na_lista_por_exercicio"],
            "correcoes_esperadas": round(q * p["avaliadas_por_exercicio"] * p["taxa"]),
            "um_sorteio_acertaria": round(q * p["na_lista_por_exercicio"] * p["taxa"], 1),
        }
        for q in listas
    ]


def outras(dados: Mapping[str, Any], taxa: float) -> float:
    """O que só entra no histórico: toda reapresentação e toda republicação anual, menos as correções que contam."""
    t = dados["itr"]["com_a_republicacao_anual"]["todas"]
    qualquer = t["reapresentou_o_itr"] + t["republicou_o_ano"] - t["tambem_republicou_o_ano"]
    return float(qualquer / t["empresa_anos"] - taxa)


def estrutura(estudo_1: pd.DataFrame, cobertura: Mapping[int, float], listas: int, rng: np.random.Generator) -> Any:
    """Como `simulacao_dados_novos.estrutura`, com os últimos `listas` exercícios no lugar da medida: o ano é só um
    rótulo, e a conta mede os que caem na janela do BR-EXP-003."""
    e = v1.estrutura(estudo_1, cobertura, rng)
    return e.assign(exercicio=e.exercicio - (JANELA - listas))


def _um_lote(x: tuple[pd.DataFrame, v2.Caso, v1.Taxas, int, int, np.random.SeedSequence]) -> np.ndarray:
    return v2.condicoes_do_lote(*x)[:, 0]


def simula(
    estudo_1: pd.DataFrame,
    taxas: Mapping[str, float],
    cobertura: Mapping[int, float],
    cortes: tuple[float, float],
    persistencias: Sequence[float],
    efeitos: Sequence[float],
    listas: Sequence[int] = LISTAS,
    simulacoes: int = e3.SIMULACOES,
    reamostragens: int = e3.REAMOSTRAGENS_DA_SIMULACAO,
    semente: int = SEMENTE,
    processos: int = 1,
) -> list[dict[str, Any]]:
    """A chance de um braço cumprir cada uma das três condições do BR-EXP-006, e as três juntas, com os `cortes` (o de z
    e o percentil) de quando são dois. O outro braço não entra na conta: cada um tem a própria leitura. O resultado não
    depende do número de processos."""
    casos = [(q, p, f) for q in listas for p in persistencias for f in efeitos]
    lotes = [min(e3.LOTE, simulacoes - i) for i in range(0, simulacoes, e3.LOTE)]
    sementes = iter(np.random.SeedSequence(semente).spawn(2 * len(casos) * len(lotes)))
    por_ano = {a: dict(taxas) for a in range(min(cobertura) - JANELA, max(cobertura) + 1)}  # o rótulo pode recuar
    pedidos = []
    for q, p, f in casos:
        for k in lotes:
            e = estrutura(estudo_1, cobertura, q, np.random.default_rng(next(sementes)))
            pedidos.append((e, v2.Caso((v1.SORTEADA,), (f,), p, *cortes), por_ano, k, reamostragens, next(sementes)))
    if processos == 1:
        feitos = [_um_lote(x) for x in pedidos]
    else:
        with ProcessPoolExecutor(processos, mp_context=get_context("spawn")) as ex:
            feitos = list(ex.map(_um_lote, pedidos))
    out = []
    for i, (q, p, f) in enumerate(casos):
        cumpre = np.concatenate(feitos[i * len(lotes) : (i + 1) * len(lotes)])[:, : len(CONDICOES)]
        chances = {c: round(float(cumpre[:, j].mean()), 3) for j, c in enumerate(CONDICOES)}
        vence = round(float(cumpre.all(axis=1).mean()), 3)
        out.append({"listas": q, "persistencia": round(p, 2), "efeito": f, **chances, e3.VENCE: vence})
    return out


def grava() -> Path:
    p = publicados()
    entradas = {"sinais_do_estudo_1": ficha_br.sha_registrado("sinais_do_estudo_1")}
    if problemas := reserva_br.confere_entradas(entradas):
        raise SystemExit(f"a entrada local não tem o SHA-256 registrado; nada é lido: {problemas}")
    dados = json.loads(v1.CONTAGEM.read_text(encoding="utf-8"))
    cobertura = {int(a): p["cobertura"] for a in dados["universo"]["por_exercicio"]}
    taxas = {e3.QUEDA: p["taxa"], "outras": outras(dados, p["taxa"])}
    persistencias = (v1.persistencia_anual(), v1.OUTRA_PERSISTENCIA)
    efeitos = (1.0, *(b["vezes_a_chance_dos_outros"] for b in p["bracos"].values()))
    linhas = simula(reserva_br.le_sinais_do_estudo_1(), taxas, cobertura, (p["corte_de_z"], p["percentil"]),
                    persistencias, efeitos, processos=os.cpu_count() or 1)  # fmt: skip
    resultado = {
        "gerado_por": "python -m chiocca.laboratorio.brasil.bracos_proprios",
        "o_que_e": "quantas listas lacradas até um teste do índice de pesos iguais e da demora dizer alguma coisa, com "
        "listas e correções sorteadas e contagens já publicadas; nenhum arquivo de demonstrações de 2024 em diante é "
        "aberto, e nada é cruzado com correções",
        "publicados": p,
        "tabela": tabela(p),
        "simulacoes": e3.SIMULACOES,
        "reamostragens": e3.REAMOSTRAGENS_DA_SIMULACAO,
        "semente": SEMENTE,
        "taxas": {k: round(v, 5) for k, v in taxas.items()},
        "quem_ja_teve_tem_quantas_vezes_a_chance": [round(x, 2) for x in persistencias],
        "linhas": linhas,
        "entradas": entradas,
    }
    return saida.grava(resultado, DESTINO)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        print(__doc__)
    else:
        print(grava().relative_to(RAIZ))
