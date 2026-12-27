"""A chance de cada leitura do US-EXP-011, calculada antes de rodar (desenho aprovado por Roberto em 26/12/2026).
Exploratório, não registrado.

De verdade são só as características: as empresa-anos avaliadas de 2018 a 2024, a nota do índice, a cobertura dos
ingredientes, a alavancagem e, por elas, as duas listas e os decis. A coluna do desfecho nem é lida. O desfecho é
sorteado por nós, com as taxas já publicadas: a de cada exercício (PODER-ALERTA-v2) e a de cada decil de alavancagem. No
decil mais alto vale a precisão da alavancagem nos 10% do topo em 2018 a 2024 (US-EXP-006 v2); nos outros nove, as taxas
de 2011 a 2024 (US-EXP-005), ajustadas para o total fechar.

`efeito` é quantas vezes a taxa de quem está na lista do índice é a dos outros do mesmo exercício e decil. `repeticao` é
quantas vezes a taxa média tem a companhia que já teve o desfecho: 1 é sem repetição; a outra é a razão publicada do
histórico de 4.02 nos 5% do topo (US-EXP-006 v2), que já traz junto a força da alavancagem e, por isso, é o máximo. A
repetição entra por um fator de cada companhia, sorteado de uma gama de média 1 e variância `repeticao` − 1.

A conta é a do experimento. Com as companhias sorteadas, a diferença de precisão e a DR são somas do desfecho com pesos
fixos: `pesos_das_reamostragens` acha esses pesos uma vez, e eles servem a todas as simulações (o teste confere que o
resultado é o de `us_exp_011.da_lista`).

Uso: python -m chiocca.laboratorio.eua.us_exp_011_simulacao
"""

from __future__ import annotations

import json
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from chiocca.base import RAIZ
from chiocca.laboratorio import procedencia, registro, reserva, saida
from chiocca.laboratorio.eua import para_o_br_exp_008 as contas
from chiocca.laboratorio.eua import us_exp_005 as e5
from chiocca.laboratorio.eua import us_exp_008 as e8
from chiocca.laboratorio.eua import us_exp_011 as e11
from chiocca.v2.estudo2 import secundaria

EFEITOS = (1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0)
SIMULACOES, REAMOSTRAGENS, LOTE = 2000, 1000, 250
SEMENTE = 20261226
DESTINO = RAIZ / "docs" / "laboratorio" / "simulacoes" / f"{e11.ID}-v{e11.VERSAO}.json"
RESULTADO_005 = registro.RESULTADOS / "US-EXP-005-v1.json"


# ---- as taxas publicadas ----


def taxas() -> dict[str, Any]:
    """A taxa de cada exercício, a de cada decil de alavancagem ÷ a taxa de base e a razão do histórico de 4.02."""
    por = contas.publicado(e5.MEDIDA)
    celulas = json.loads(e11.RESULTADO_006.read_text(encoding="utf-8"))["parte_b"]["medida"]["celulas"]
    medida = {c["ordenacao"]: c for c in celulas}
    decis = json.loads(RESULTADO_005.read_text(encoding="utf-8"))["parte_a"]["decis"]["celulas"]
    base = medida["alavancagem"]["positivas"] / medida["alavancagem"]["empresa_anos"]
    fator = np.array([d["positivas"] / d["empresa_anos"] for d in decis]) / base
    fator[-1] = medida["alavancagem"]["precisao_10%"] / base
    fator[:-1] *= (len(fator) - fator[-1]) / fator[:-1].sum()
    return {
        "exercicio": {a: x["positivas"] / x["empresa_anos"] for a, x in por.items()},
        "decil": fator,
        "repeticao": medida["historico_402"]["lift_5%"],
    }


# ---- a conta ----


def chances(ex: np.ndarray, dec: np.ndarray, na_lista: np.ndarray, t: Mapping[str, Any], efeito: float) -> np.ndarray:
    """A chance do desfecho de cada empresa-ano. A média de cada exercício é a taxa publicada dele; a empresa-ano sem
    alavancagem tem o fator 1."""
    fator = np.where(dec >= 0, np.asarray(t["decil"])[dec], 1.0) * np.where(na_lista, efeito, 1.0)
    out = np.empty(len(ex))
    for a in np.unique(ex):
        i = ex == a
        out[i] = fator[i] / fator[i].mean() * t["exercicio"][str(a)]
    if out.max() > 1:
        raise ValueError("o efeito pedido passa de 100% de chance")
    return out


def _pesos_da_dr(dec: np.ndarray, na_lista: np.ndarray, vezes: np.ndarray) -> np.ndarray:
    """A DR dentro dos decis como uma soma do desfecho: +parte do decil ÷ em alerta e −parte do decil ÷ fora de alerta,
    pelas vezes em que a linha saiu. O decil sem alerta, ou só com alertas, fica de fora."""
    com = dec >= 0
    em = np.bincount(dec[com], weights=vezes[com] * na_lista[com], minlength=10)
    fora = np.bincount(dec[com], weights=vezes[com] * ~na_lista[com], minlength=10)
    ok = (em > 0) & (fora > 0)
    parte = np.where(ok, em + fora, 0.0) / (em + fora)[ok].sum()
    por_alerta = np.divide(parte, em, out=np.zeros(10), where=ok)
    por_fora = np.divide(parte, fora, out=np.zeros(10), where=ok)
    out = np.zeros(len(dec))
    out[com] = vezes[com] * np.where(na_lista[com], por_alerta[dec[com]], -por_fora[dec[com]])
    return out


def pesos_das_reamostragens(
    companhia: np.ndarray, ex: np.ndarray, o: e11.Ordens, dec: np.ndarray, reamostragens: int, semente: int
) -> tuple[np.ndarray, np.ndarray]:
    """O peso de cada empresa-ano na diferença de precisão e na DR, uma linha por reamostragem, com o mesmo sorteio de
    `secundaria.bootstrap_por_companhia`."""
    n, na_lista = len(ex), e11.lista(o[e11.INDICE], ex)
    dif, dr = (np.zeros((reamostragens, n), dtype=np.float32) for _ in range(2))
    b = iter(range(reamostragens))

    def guarda(idx: np.ndarray) -> float:
        i = next(b)
        for sinal, qual in ((1, e11.INDICE), (-1, e11.ALAVANCAGEM)):
            linhas = e11.escolhidas(o[qual], ex, idx)
            dif[i] += sinal * np.bincount(linhas, minlength=n) / len(linhas)
        dr[i] = _pesos_da_dr(dec, na_lista, np.bincount(idx, minlength=n))
        return 0.0

    secundaria.bootstrap_por_companhia(companhia, {"pesos": guarda}, reamostragens, semente)
    return dif, dr


def simula(
    m: pd.DataFrame,
    t: Mapping[str, Any],
    repeticoes: Sequence[float],
    efeitos: Sequence[float] = EFEITOS,
    simulacoes: int = SIMULACOES,
    reamostragens: int = REAMOSTRAGENS,
    semente: int = SEMENTE,
) -> list[dict[str, Any]]:
    """Em cada caso, a chance de cada limite inferior ficar acima de zero, a de cada leitura e quantos acertos as duas
    listas têm, em média."""
    ex, o = m.exercicio.to_numpy(np.int64), e11.ordens(m)
    dec, listas = e5.decis(m, e11.ALAVANCAGEM), {n: e11.lista(pos, ex) for n, pos in o.items()}
    dif, dr = pesos_das_reamostragens(m.cd_cvm.to_numpy(str), ex, o, dec, reamostragens, semente)
    _, cia = np.unique(m.cd_cvm.to_numpy(np.int64), return_inverse=True)
    out = []
    for i, repeticao in enumerate(repeticoes):
        for j, efeito in enumerate(efeitos):
            rng = np.random.default_rng((semente, i, j))
            p, acima, acertos = chances(ex, dec, listas[e11.INDICE], t, efeito), [], []
            for inicio in range(0, simulacoes, LOTE):
                k = min(LOTE, simulacoes - inicio)
                fator = np.ones((cia.max() + 1, k))
                if repeticao > 1:
                    fator = rng.gamma(1 / (repeticao - 1), repeticao - 1, size=fator.shape)
                y = (rng.random((len(m), k)) < p[:, None] * fator[cia]).astype(np.float32)
                acima.append([np.percentile(w @ y, secundaria.PERCENTIL_INFERIOR, axis=0) > 0 for w in (dif, dr)])
                acertos.append([listas[n].astype(np.float32) @ y for n in (e11.INDICE, e11.ALAVANCAGEM)])
            na_precisao, na_dr = np.concatenate(acima, axis=1)
            do_indice, da_alavancagem = np.concatenate(acertos, axis=1).mean(axis=1)
            ambos = float((na_precisao & na_dr).mean())
            out.append(
                {
                    "repeticao": round(repeticao, 2),
                    "efeito": efeito,
                    "precisao_acima_de_zero": round(float(na_precisao.mean()), 3),
                    "dr_acima_de_zero": round(float(na_dr.mean()), 3),
                    e11.ACRESCENTA: round(ambos, 3),
                    e11.NAO_ACRESCENTA: round(1 - ambos, 3),
                    "acertos_do_indice": round(float(do_indice), 1),
                    "acertos_da_alavancagem": round(float(da_alavancagem), 1),
                }
            )
    return out


# ---- a leitura das características, sem o desfecho ----


def caracteristicas() -> pd.DataFrame:
    """As empresa-anos de 2018 a 2024 com a nota do índice, sem a coluna do desfecho, conferidas com as contagens já
    publicadas (as empresa-anos e as que têm o R2a em cada exercício)."""
    colunas = [c for c in contas.COLUNAS if c not in reserva.COLUNAS_DO_DESFECHO]
    t = reserva.le_tabela(colunas, usa_desfecho=False, caminho=contas.origem_da_tabela())
    m = e11.da_medida(e8.no_universo(t.assign(positiva=False))).drop(columns="positiva")
    m = e11.com_valores(m, e11.le_os_numeros(m), e11.congelado())
    if problemas := e11.confere_universo(m):
        raise SystemExit(f"{e11.ID}: {problemas}; nada é simulado")
    return m


def main() -> int:
    if DESTINO.exists():
        raise SystemExit(f"{e11.ID}: a simulação já existe; ela é feita uma vez, antes da ficha")
    t, m = taxas(), caracteristicas()
    na_lista = e11.lista(e11.ordens(m)[e11.INDICE], m.exercicio.to_numpy(np.int64))
    destino = saida.grava(
        {
            "id": e11.ID,
            "versao_da_ficha": e11.VERSAO,
            "gerado_por": "python -m chiocca.laboratorio.eua.us_exp_011_simulacao",
            "o_que_e": f"a chance de cada leitura do {e11.ID} com as listas de verdade e o desfecho sorteado por nós, "
            "pelas taxas já publicadas; a coluna do desfecho não é lida",
            "simulacoes": SIMULACOES,
            "reamostragens": REAMOSTRAGENS,
            "semente": SEMENTE,
            "empresa_anos": len(m),
            "companhias": int(m.cd_cvm.nunique()),
            "na_lista": int(na_lista.sum()),
            "cobertura": e11.cobertura(m),
            "taxa_por_exercicio": {a: round(x, 5) for a, x in t["exercicio"].items()},
            "vezes_a_taxa_de_base_em_cada_decil_de_alavancagem": [round(float(x), 3) for x in t["decil"]],
            "linhas": simula(m, t, (1.0, t["repeticao"])),
            "entradas": {
                "tabela_eua": procedencia.sha_registrado("tabela_eua"),
                "fsds": procedencia.sha_registrado("fsds"),
                "indice_congelado": e11.INDICE_SHA256,
            },
        },
        DESTINO,
    )
    print(destino.relative_to(RAIZ))
    return 0


if __name__ == "__main__":
    if len(sys.argv) == 1:
        sys.exit(main())
    print(Path(__file__).name + "\n" + (__doc__ or ""))
