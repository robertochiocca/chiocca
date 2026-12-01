"""US-EXP-005 v1: além do endividamento (ficha docs/laboratorio/experimentos/US-EXP-005-v1.json, aprovada por Roberto
em 30/11/2026 com três ajustes). Exploratório, não registrado; usa o desfecho.

Passos, pela ficha:
0. Confere o universo e as DR registradas do v1, do v2 e da regra boba (`docs/eua_resultado.json`); se não
   baterem, para.
1. Parte A (todos os exercícios, só descrição): a DR de cada regra e de cada sinal isolado, sem estratificar e dentro
   dos decis de alavancagem de cada exercício (média ponderada pelo tamanho do decil), com o bootstrap congelado.
2. Parte B, com divisão no tempo: escolhas e ajuste só em 2011 a 2016; 2017 de intervalo; uma única medida em 2018 a
   2024, contra a alavancagem, nos orçamentos de 1%, 5% e 10%, com o v1 e o v2 como descrição.
Só agregados vão para `docs/laboratorio/resultados/`; a tabela por empresa-ano fica em `resultados/laboratorio/`.

Uso: python -m chiocca.laboratorio.eua US-EXP-005 --rodar
     python -m chiocca.laboratorio.eua.us_exp_005 --documentos
     python -m chiocca.laboratorio.eua.us_exp_005 --nota-historico   (a nota posterior do histórico de 4.02)
"""

from __future__ import annotations

import json
import math
import platform
import subprocess
import sys
from collections.abc import Callable, Mapping
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from chiocca.base import RAIZ
from chiocca.corte import data_corte
from chiocca.eua import estudo
from chiocca.laboratorio import procedencia, registro, reserva, saida
from chiocca.v2.estudo2 import secundaria
from chiocca.v2.motor_v2 import escore

ID, VERSAO = "US-EXP-005", 1
NF = "nao_financeira"
TODOS, ESCOLHA, INTERVALO, MEDIDA = range(2011, 2025), range(2011, 2017), 2017, range(2018, 2025)
PRIMEIRO_CORTE_DA_MEDIDA = data_corte(date(MEDIDA.start, 1, 1))  # 2018-05-31
ULTIMA_JANELA_DA_ESCOLHA = estudo.fim_da_janela(data_corte(date(ESCOLHA.stop - 1, 12, 31)))  # 2018-04-30
PRIMEIRA_JANELA_DO_INTERVALO = estudo.fim_da_janela(data_corte(date(INTERVALO, 1, 1)))  # 2018-05-31
TOPOS = (0.01, 0.05, 0.10)
DECIDE = 0.05
REGISTRADO = RAIZ / "docs" / "eua_resultado.json"
COLUNAS = [
    "cd_cvm",
    "amostra",
    "avaliada",
    "em_alerta",
    "em_alerta_v2",
    "alerta_regra_boba",
    "alerta_mscore",
    "alerta_dpo",
    "alerta_juro",
    "mscore",
    "TATA",
    "DSRI",
    "dpo",
    "juro",
    "desvio_benford",
    "escore",
    "n_sinais",
    "alavancagem",
    "data_corte",
    "positiva",
]
# Cada sinal isolado: a coluna do alerta do v1 (ou None: decil superior do exercício) e a do valor contínuo. A direção é
# fixada pelo mecanismo: o valor maior é o mais incomum, para todos.
SINAIS: dict[str, tuple[str | None, str]] = {
    "mscore": ("alerta_mscore", "mscore"),
    "TATA": (None, "TATA"),
    "DSRI": (None, "DSRI"),
    "dpo": ("alerta_dpo", "dpo"),
    "juro": ("alerta_juro", "juro"),
    "benford": (None, "desvio_benford"),
}
SINAIS_DAS_REGRAS = {"v1": 3, "v2": 4}  # para o desempate pela quantidade de sinais
INTERMEDIARIA = f"{ID}-v{VERSAO}_empresa_anos.csv"
DOCUMENTOS = {
    "pt": registro.RESULTADOS / f"{ID}-v{VERSAO}.md",
    "en": RAIZ / "docs" / "en" / "lab" / "results" / f"{ID}-v{VERSAO}.md",
}

Estatistica = Callable[[np.ndarray], float]


# ---- as peças, testadas com dados sintéticos ----


def universo(t: pd.DataFrame) -> pd.DataFrame:
    """As não financeiras avaliadas pelo v1 de 2011 a 2024, como as medidas do estudo dos EUA."""
    s = t[(t.amostra == NF) & t.avaliada.astype(bool) & t.exercicio.isin(list(TODOS))].reset_index(drop=True)
    for c in (
        "em_alerta",
        "em_alerta_v2",
        "alerta_regra_boba",
        "alerta_mscore",
        "alerta_dpo",
        "alerta_juro",
        "positiva",
    ):
        s[c] = s[c].astype("boolean").fillna(False).astype(bool)
    return s


def decis(s: pd.DataFrame, coluna: str) -> np.ndarray:
    """O decil (0 a 9) de cada empresa-ano dentro do exercício, por qcut sobre rank(method="first"); -1 sem valor."""
    out = np.full(len(s), -1, dtype=np.int64)
    for _, g in s[s[coluna].notna()].groupby("exercicio"):
        out[g.index.to_numpy()] = pd.qcut(g[coluna].rank(method="first"), 10, labels=False).to_numpy()
    return out


def percentis(s: pd.DataFrame, coluna: str) -> np.ndarray:
    """O percentil (0 a 100) de cada empresa-ano dentro do exercício; NaN sem valor."""
    out = np.full(len(s), np.nan)
    for _, g in s[s[coluna].notna()].groupby("exercicio"):
        out[g.index.to_numpy()] = g[coluna].rank(pct=True).to_numpy() * 100
    return out


def alertas_isolados(s: pd.DataFrame) -> dict[str, np.ndarray]:
    """O alerta de cada sinal: o do v1, se existe; senão, o decil superior do exercício entre as avaliadas pelo v1."""
    return {nome: (s[col].to_numpy(bool) if col else decis(s, valor) == 9) for nome, (col, valor) in SINAIS.items()}


def dr_nos_decis(dec: np.ndarray, alerta: np.ndarray, y: np.ndarray) -> tuple[Estatistica, Callable[[], int]]:
    """A DR dentro dos decis (média das DR dos decis, ponderada pelo tamanho de cada decil; decil sem alerta ou sem
    ninguém fora de alerta fica de fora), como função dos índices de uma reamostragem, e quantos decis ficam de fora."""

    def contagens(idx: np.ndarray) -> np.ndarray:
        d = dec[idx]
        m = d >= 0
        cod = d[m] * 4 + alerta[idx][m].astype(np.int64) * 2 + y[idx][m].astype(np.int64)
        return np.bincount(cod, minlength=40).reshape(10, 4)

    def f(idx: np.ndarray) -> float:
        c = contagens(idx)
        n0, n1 = c[:, 0] + c[:, 1], c[:, 2] + c[:, 3]
        ok = (n0 > 0) & (n1 > 0)
        if not ok.any():
            return math.nan
        dr = c[ok, 3] / n1[ok] - c[ok, 1] / n0[ok]
        w = (n0 + n1)[ok]
        return float((dr * w).sum() / w.sum())

    def fora() -> int:
        c = contagens(np.arange(len(dec)))
        return int((~(((c[:, 0] + c[:, 1]) > 0) & ((c[:, 2] + c[:, 3]) > 0))).sum())

    return f, fora


def dr_simples(alerta: np.ndarray, y: np.ndarray) -> Estatistica:
    return lambda idx: secundaria.dr(alerta[idx], y[idx])


def posicoes(valor: np.ndarray, s: pd.DataFrame) -> np.ndarray:
    """Posição de cada linha (0 = topo) pelo valor decrescente; sem valor no fim; desempate pelo CIK e exercício."""
    chave = pd.DataFrame(
        {
            "sem": np.isnan(valor),
            "v": -np.nan_to_num(valor, nan=0.0),
            "cd": s.cd_cvm.astype(int).to_numpy(),
            "ex": s.exercicio.astype(int).to_numpy(),
        }
    )
    ordem = chave.sort_values(["sem", "v", "cd", "ex"], kind="stable").index.to_numpy()
    pos = np.empty(len(s), dtype=np.int64)
    pos[ordem] = np.arange(len(s))
    return pos


def precisao_no_topo(pos: np.ndarray, y: np.ndarray, p: float) -> Estatistica:
    """A precisão nos p% do topo numa reamostragem (k = ⌈p × n⌉ das linhas sorteadas, pela posição na lista toda)."""

    def f(idx: np.ndarray) -> float:
        k = secundaria.topo(p, len(idx))
        topo = np.argpartition(pos[idx], k - 1)[:k] if k < len(idx) else np.arange(len(idx))
        return float(y[idx][topo].mean())

    return f


def ranking(pos: np.ndarray, y: np.ndarray) -> dict[str, dict[str, float]]:
    """Precisão, lift e NDCG@k nos três orçamentos (a função congelada do estudo 2)."""
    rel = y[np.argsort(pos, kind="stable")]
    return {f"{round(p * 100)}%": secundaria.ranking(rel, p) for p in TOPOS}


def historico_402(s: pd.DataFrame, datas: Mapping[str, list[str]]) -> np.ndarray:
    """Se a companhia tem algum 8-K ou 8-K/A com o item 4.02 entregue antes da data de corte da empresa-ano."""
    primeiro = {cik: min(ds) for cik, ds in datas.items() if ds}
    return np.array(
        [primeiro.get(str(int(c)), "9999") < str(d)[:10] for c, d in zip(s.cd_cvm, s.data_corte, strict=True)]
    )


def logistica(
    x: np.ndarray, y: np.ndarray, grupos: np.ndarray, iteracoes: int = 100, tolerancia: float = 1e-10
) -> dict[str, Any]:
    """Regressão logística por mínimos quadrados reponderados, com o erro agrupado por companhia (sanduíche, CR0)."""
    beta = np.zeros(x.shape[1])
    for _ in range(iteracoes):
        p = 1.0 / (1.0 + np.exp(-(x @ beta)))
        w = np.clip(p * (1 - p), 1e-12, None)
        novo = np.linalg.solve(x.T @ (x * w[:, None]), x.T @ (w * (x @ beta) + (y - p)))
        if np.max(np.abs(novo - beta)) < tolerancia:
            beta = novo
            break
        beta = novo
    p = 1.0 / (1.0 + np.exp(-(x @ beta)))
    pao = np.linalg.inv(x.T @ (x * (p * (1 - p))[:, None]))
    u = (y - p)[:, None] * x
    soma = pd.DataFrame(u).groupby(grupos).sum().to_numpy()
    v = pao @ (soma.T @ soma) @ pao
    return {"beta": beta, "erro": np.sqrt(np.diag(v)), "n": int(len(y)), "grupos": int(len(set(grupos.tolist())))}


def matriz(dec: np.ndarray, pct: list[np.ndarray]) -> tuple[np.ndarray, np.ndarray]:
    """As colunas da logística (constante, dummies dos decis 1 a 9 e os percentis ÷ 100) e as linhas completas."""
    ok = (dec >= 0) & np.all([~np.isnan(p) for p in pct], axis=0) if pct else dec >= 0
    dummies = np.stack([(dec == k).astype(float) for k in range(1, 10)], axis=1)
    x = np.column_stack([np.ones(len(dec)), dummies, *[np.nan_to_num(p) / 100 for p in pct]])
    return x, ok


def escolhe(candidatas: list[dict[str, Any]]) -> dict[str, Any]:
    """A maior precisão nos 5% do topo; empate: menos sinais e, depois, a ordem alfabética do nome."""
    return sorted(candidatas, key=lambda c: (-c["precisao_5"], c["sinais"], c["candidata"]))[0]


# ---- a execução ----


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=RAIZ, capture_output=True, text=True, check=True).stdout.strip()


def confere_registrado(s: pd.DataFrame) -> list[str]:
    """O universo e as DR pontuais do v1, do v2 e da regra boba contra o resultado registrado."""
    reg = json.loads(REGISTRADO.read_text(encoding="utf-8"))["medidas"]
    y = s.positiva.to_numpy(bool)
    out = []
    if (len(s), int(s.cd_cvm.nunique())) != (reg["empresa_anos"], reg["companhias"]):
        out.append(f"universo {len(s)} / {s.cd_cvm.nunique()} contra {reg['empresa_anos']} / {reg['companhias']}")
    for braco, col in (("v1", "em_alerta"), ("v2", "em_alerta_v2"), ("boba", "alerta_regra_boba")):
        if not math.isclose(secundaria.dr(s[col].to_numpy(bool), y), reg[braco]["dr"], rel_tol=1e-12, abs_tol=1e-15):
            out.append(f"DR do {braco} diferente da registrada")
    return out


def _lim(v: np.ndarray) -> float | None:
    return secundaria.limite_inferior(v)


def _tabela(celulas: list[dict[str, Any]]) -> dict[str, Any]:
    return {"celulas": celulas, "celulas_em_outros": 0, "celulas_suprimidas": 0}


def parte_a(
    s: pd.DataFrame, dec: np.ndarray, alertas: Mapping[str, np.ndarray], r: int, semente: int
) -> dict[str, Any]:
    y = s.positiva.to_numpy(bool)
    estat: dict[str, Estatistica] = {}
    fora: dict[str, int] = {}
    for nome, a in alertas.items():
        estat[f"dr_{nome}"] = dr_simples(a, y)
        estat[f"decis_{nome}"], fn = dr_nos_decis(dec, a, y)
        fora[nome] = fn()
    todos = np.arange(len(s))
    pontual = {k: f(todos) for k, f in estat.items()}
    b = secundaria.bootstrap_por_companhia(s.cd_cvm.to_numpy(str), estat, r, semente)
    comp = int(s.cd_cvm.nunique())
    celulas = [
        {
            "regra": nome,
            "companhias": comp,
            "empresa_anos": len(s),
            "em_alerta": int(a.sum()),
            "positivas_em_alerta": int((a & y).sum()),
            "dr": pontual[f"dr_{nome}"],
            "dr_limite_inferior": _lim(b[f"dr_{nome}"]),
            "dr_decis": pontual[f"decis_{nome}"],
            "dr_decis_limite_inferior": _lim(b[f"decis_{nome}"]),
            "decis_fora": fora[nome],
        }
        for nome, a in alertas.items()
    ]
    decis_tab = []
    for k in range(10):
        m = dec == k
        decis_tab.append(
            {
                "decil": k + 1,
                "companhias": int(s.cd_cvm[m].nunique()),
                "empresa_anos": int(m.sum()),
                "positivas": int(y[m].sum()),
            }
        )
    return {
        "regras_e_sinais": _tabela(celulas),
        "decis": _tabela(decis_tab),
        "sem_alavancagem": int((dec < 0).sum()),
        "positivas": int(y.sum()),
    }


def _positivo(v: Any) -> bool:
    return v is not None and not math.isnan(float(v)) and float(v) > 0


def _por_valor(valor: np.ndarray) -> Callable[[pd.DataFrame, np.ndarray], np.ndarray]:
    """A regra de ordenação pelo valor (de toda a amostra), aplicada às linhas `idx`."""
    return lambda sub, idx: posicoes(valor[idx], sub)


def _valores(s: pd.DataFrame, nome: str) -> np.ndarray:
    return s[SINAIS[nome][1]].to_numpy(dtype=float)


def parte_b(
    s: pd.DataFrame, dec: np.ndarray, alertas: Mapping[str, np.ndarray], hist: np.ndarray, r: int, semente: int
) -> tuple[dict[str, Any], pd.DataFrame]:
    y = s.positiva.to_numpy(bool)
    pct = {nome: percentis(s, SINAIS[nome][1]) for nome in SINAIS}
    em_c, em_m = s.exercicio.isin(list(ESCOLHA)).to_numpy(), s.exercicio.isin(list(MEDIDA)).to_numpy()
    ic, im = np.flatnonzero(em_c), np.flatnonzero(em_m)
    c, m = s.iloc[ic].reset_index(drop=True), s.iloc[im].reset_index(drop=True)
    yc, ym = y[ic], y[im]
    # passo 1: a DR dentro dos decis de cada sinal em 2011 a 2016
    estat = {}
    for nome in SINAIS:
        estat[nome], _ = dr_nos_decis(dec[ic], alertas[nome][ic], yc)
    pontual = {k: f(np.arange(len(c))) for k, f in estat.items()}
    b1 = secundaria.bootstrap_por_companhia(c.cd_cvm.to_numpy(str), estat, r, semente)
    passo_1 = [
        {
            "sinal": n,
            "companhias": int(c.cd_cvm.nunique()),
            "dr_decis": pontual[n],
            "dr_decis_limite_inferior": _lim(b1[n]),
            "entrou": bool((_lim(b1[n]) or 0.0) > 0),
        }
        for n in SINAIS
    ]
    entraram = [str(x["sinal"]) for x in passo_1 if x["entrou"]]

    # passo 2: as candidatas, com a ordenação em 2011 a 2016 e a regra para 2018 a 2024
    def ordem_v1(sub: pd.DataFrame, idx: np.ndarray) -> np.ndarray:
        return secundaria.ordem_do_motor(sub)

    def ordem_v2(sub: pd.DataFrame, idx: np.ndarray) -> np.ndarray:
        return escore.posicoes_no_ranking(sub)

    regras: dict[str, tuple[int, Callable[[pd.DataFrame, np.ndarray], np.ndarray]]] = {
        "v1": (SINAIS_DAS_REGRAS["v1"], ordem_v1),
        "v2": (SINAIS_DAS_REGRAS["v2"], ordem_v2),
    }
    for n in entraram:
        regras[f"sinal_{n}"] = (1, _por_valor(_valores(s, n)))
    logit: dict[str, Any] | None = None
    if entraram:
        maximo = np.nanmax(np.vstack([pct[n] for n in entraram]), axis=0) if len(entraram) > 1 else pct[entraram[0]]
        regras["maior_percentil"] = (len(entraram), _por_valor(maximo))
        x, ok = matriz(dec, [pct[n] for n in entraram])
        ajuste = ic[ok[ic]]
        logit = logistica(x[ajuste], y[ajuste].astype(float), s.cd_cvm.to_numpy()[ajuste])
        prob = np.where(ok, x @ logit["beta"], np.nan)
        regras["logistica"] = (len(entraram), _por_valor(prob))
    candidatas = []
    for nome, (n_sinais, regra) in regras.items():
        candidatas.append(
            {"candidata": nome, "sinais": n_sinais, "precisao_5": ranking(regra(c, ic), yc)["5%"]["precisao"]}
        )
    escolhida = escolhe(candidatas)
    # a medida única em 2018 a 2024
    ordens = {
        "escolhida": regras[escolhida["candidata"]][1](m, im),
        "v1": ordem_v1(m, im),
        "v2": ordem_v2(m, im),
        "alavancagem": secundaria.ordem_da_regra_boba(m),
        "historico_402": posicoes(hist[im].astype(float), m),
    }
    k5 = secundaria.topo(DECIDE, len(m))
    estat = {}
    for nome, pos in ordens.items():
        estat[f"prec_{nome}"] = precisao_no_topo(pos, ym, DECIDE)
        if nome in ("escolhida", "v1", "v2"):
            estat[f"decis_{nome}"], _ = dr_nos_decis(dec[im], pos < k5, ym)
    pontual = {k: f(np.arange(len(m))) for k, f in estat.items()}
    b2 = secundaria.bootstrap_por_companhia(m.cd_cvm.to_numpy(str), estat, r, semente)
    comp_m = int(m.cd_cvm.nunique())
    medida = []
    for nome, pos in ordens.items():
        rk = ranking(pos, ym)
        cel = {
            "ordenacao": nome,
            "companhias": comp_m,
            "empresa_anos": len(m),
            "positivas": int(ym.sum()),
            **{f"{t}_{q}": rk[q][t] for q in rk for t in ("precisao", "lift", "ndcg")},
        }
        if nome != "alavancagem":
            cel["dif_precisao_5_contra_alavancagem"] = pontual[f"prec_{nome}"] - pontual["prec_alavancagem"]
            cel["dif_precisao_5_limite_inferior"] = _lim(b2[f"prec_{nome}"] - b2["prec_alavancagem"])
        if f"decis_{nome}" in estat:
            cel["dr_decis_topo_5"] = pontual[f"decis_{nome}"]
            cel["dr_decis_topo_5_limite_inferior"] = _lim(b2[f"decis_{nome}"])
        medida.append(cel)
    taxa = float(ym.mean())
    medida.append(
        {
            "ordenacao": "sorteio",
            "companhias": comp_m,
            "empresa_anos": len(m),
            "positivas": int(ym.sum()),
            **{f"{t}_{round(p * 100)}%": v for p in TOPOS for t, v in (("precisao", taxa), ("lift", 1.0))},
        }
    )
    esc = next(x for x in medida if x["ordenacao"] == "escolhida")
    acrescenta = _positivo(esc["dr_decis_topo_5_limite_inferior"]) and _positivo(esc["dif_precisao_5_limite_inferior"])
    resultado: dict[str, Any] = {
        "escolha": {
            "exercicios": [ESCOLHA.start, ESCOLHA.stop - 1],
            "empresa_anos": len(c),
            "companhias": int(c.cd_cvm.nunique()),
            "positivas": int(yc.sum()),
        },
        "intervalo": {"exercicio": INTERVALO, "empresa_anos": int((s.exercicio == INTERVALO).sum())},
        "medida_periodo": {
            "exercicios": [MEDIDA.start, MEDIDA.stop - 1],
            "empresa_anos": len(m),
            "companhias": comp_m,
            "positivas": int(ym.sum()),
        },
        "passo_1": _tabela(passo_1),
        "entraram": entraram,
        "candidatas": _tabela([{**x, "companhias": int(c.cd_cvm.nunique())} for x in candidatas]),
        "escolhida": escolhida["candidata"],
        "logistica": (
            None
            if logit is None
            else {
                "variaveis": [
                    "constante",
                    *[f"decil_{k}" for k in range(2, 11)],
                    *[f"percentil_{n}" for n in entraram],
                ],
                "coeficientes": [float(v) for v in logit["beta"]],
                "erros_agrupados": [float(v) for v in logit["erro"]],
                "empresa_anos": logit["n"],
                "companhias_no_ajuste": logit["grupos"],
            }
        ),
        "medida": _tabela(medida),
        "criterio": {
            "dr_decis_topo_5_limite_inferior": esc["dr_decis_topo_5_limite_inferior"],
            "dif_precisao_5_limite_inferior": esc["dif_precisao_5_limite_inferior"],
            "acrescenta": acrescenta,
        },
    }
    linhas = pd.DataFrame(
        {
            "cik": s.cd_cvm,
            "exercicio": s.exercicio,
            "decil_alavancagem": dec + 1,
            "positiva": y,
            "historico_402": hist,
            **{f"alerta_{n}": a for n, a in alertas.items()},
        }
    )
    return resultado, linhas


def rodar(caminho_ficha: Path) -> int:
    ficha = registro.le(caminho_ficha)
    r, semente = int(ficha["reamostragens"]), int(ficha["semente"])
    inicio = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    origem = procedencia.arquivo("tabela_eua")
    s = universo(reserva.le_tabela(COLUNAS, usa_desfecho=True, caminho=origem.caminho))
    if problemas := confere_registrado(s):
        print(f"{ID}: o universo ou as DR não batem com o resultado registrado; nada é medido: {problemas}")
        return 1
    print(f"{ID}: universo e DR registradas conferidos ({len(s)} empresa-anos, {s.cd_cvm.nunique()} companhias)")
    sub = procedencia.arquivo("submissions")
    hist = historico_402(s, reserva.datas_dos_8k_com_4_02(sub.caminho))
    dec = decis(s, "alavancagem")
    alertas = {"v1": s.em_alerta.to_numpy(bool), "v2": s.em_alerta_v2.to_numpy(bool), **alertas_isolados(s)}
    a = parte_a(s, dec, alertas, r, semente)
    print(f"{ID}: parte A pronta")
    b, linhas = parte_b(s, dec, {k: v for k, v in alertas.items() if k in SINAIS}, hist, r, semente)
    saida.grava_intermediario(linhas, INTERMEDIARIA)
    resultado = {
        "id": ID,
        "versao_da_ficha": VERSAO,
        "rotulo": ficha["rotulo"],
        "usa_desfecho": True,
        "divisao_no_tempo": {
            "escolha": [ESCOLHA.start, ESCOLHA.stop - 1],
            "intervalo": INTERVALO,
            "medida": [MEDIDA.start, MEDIDA.stop - 1],
            "primeiro_corte_da_medida": PRIMEIRO_CORTE_DA_MEDIDA.isoformat(),
            "ultima_janela_da_escolha": ULTIMA_JANELA_DA_ESCOLHA.isoformat(),
            "primeira_janela_do_intervalo": PRIMEIRA_JANELA_DO_INTERVALO.isoformat(),
        },
        "conferencia_com_o_registrado": {"empresa_anos": len(s), "companhias": int(s.cd_cvm.nunique()), "igual": True},
        "parte_a": a,
        "parte_b": b,
        "execucao": {
            "commit": _git("rev-parse", "HEAD"),
            "python": platform.python_version(),
            "lock_sha256": procedencia.sha256(registro.LOCK),
            "inicio": inicio,
            "semente": semente,
            "reamostragens": r,
            "fim": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
            "entradas": {
                "tabela_eua": {"sha256": origem.sha256, "origem": origem.origem},
                "submissions": {"sha256": sub.sha256, "origem": sub.origem},
            },
        },
    }
    destino = saida.grava(resultado, registro.resultado_de(ficha))
    gera_documentos()
    print(f"{ID}: resultado gravado em {destino.relative_to(RAIZ)}")
    return 0


# ---- o documento gerado do resultado (PT e EN) ----


def _n(x: int, lang: str) -> str:
    return f"{x:,}".replace(",", "." if lang == "pt" else ",")


def _f(x: float | None, lang: str, casas: int = 4) -> str:
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "—"
    s = f"{x:+.{casas}f}" if casas == 4 else f"{x:.{casas}f}"
    return s.replace(".", ",") if lang == "pt" else s


def _pp(x: float | None, lang: str) -> str:
    """Uma diferença de taxas em pontos percentuais, com duas casas."""
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "—"
    s = f"{100 * x:+.2f} p.p." if lang == "pt" else f"{100 * x:+.2f} pp"
    return s.replace(".", ",", 1) if lang == "pt" else s


def _pct(x: float | None, lang: str) -> str:
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "—"
    s = f"{100 * x:.2f}%"
    return s.replace(".", ",") if lang == "pt" else s


NOMES = {
    "pt": {
        "v1": "v1",
        "v2": "v2",
        "mscore": "M-score",
        "TATA": "TATA",
        "DSRI": "DSRI",
        "dpo": "salto do DPO",
        "juro": "juro implícito",
        "benford": "desvio de Benford",
        "escolhida": "escolhida",
        "alavancagem": "alavancagem",
        "historico_402": "histórico de 4.02",
        "sorteio": "sorteio",
        "maior_percentil": "maior percentil",
        "logistica": "logística",
    },
    "en": {
        "v1": "v1",
        "v2": "v2",
        "mscore": "M-score",
        "TATA": "TATA",
        "DSRI": "DSRI",
        "dpo": "DPO jump",
        "juro": "implicit interest",
        "benford": "Benford deviation",
        "escolhida": "chosen",
        "alavancagem": "leverage",
        "historico_402": "4.02 history",
        "sorteio": "random draw",
        "maior_percentil": "largest percentile",
        "logistica": "logistic",
    },
}


def _nome(x: str, lang: str) -> str:
    if x.startswith("sinal_"):
        return NOMES[lang][x[6:]] + (" (sozinho)" if lang == "pt" else " (alone)")
    return NOMES[lang].get(x, x)


def documento(res: Mapping[str, Any], lang: str) -> str:
    from chiocca.laboratorio.eua.us_exp_005_textos import ROTULOS

    r = ROTULOS[lang]
    a, b, d = res["parte_a"], res["parte_b"], res["divisao_no_tempo"]

    def data(x: str) -> str:
        return x if lang == "en" else f"{x[8:10]}/{x[5:7]}/{x[:4]}"

    linhas = [
        f"# {r['titulo']}",
        "",
        "> " + r["aviso"].format(id=res["id"], v=res["versao_da_ficha"]),
        "",
        r["divisao"].format(
            e0=d["escolha"][0],
            e1=d["escolha"][1],
            i=d["intervalo"],
            m0=d["medida"][0],
            m1=d["medida"][1],
            c=data(d["primeiro_corte_da_medida"]),
            j=data(d["ultima_janela_da_escolha"]),
            ji=data(d["primeira_janela_do_intervalo"]),
        ),
        "",
        r["conferencia"].format(
            n=_n(res["conferencia_com_o_registrado"]["empresa_anos"], lang),
            c=_n(res["conferencia_com_o_registrado"]["companhias"], lang),
        ),
        "",
        f"## {r['parte_a']}",
        "",
        r["parte_a_nota"].format(p=_n(a["positivas"], lang), s=_n(a["sem_alavancagem"], lang)),
        "",
        f"| {r['regra']} | {r['em_alerta']} | {r['dr']} | {r['lim']} | {r['dr_decis']} | {r['lim']} | {r['fora']} |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for x in a["regras_e_sinais"]["celulas"]:
        linhas.append(
            f"| {_nome(x['regra'], lang)} | {_n(x['em_alerta'], lang)} | {_pp(x['dr'], lang)} | "
            f"{_pp(x['dr_limite_inferior'], lang)} | {_pp(x['dr_decis'], lang)} | "
            f"{_pp(x['dr_decis_limite_inferior'], lang)} | {x['decis_fora']} |"
        )
    linhas += [
        "",
        f"### {r['decis']}",
        "",
        f"| {r['decil']} | {r['ea']} | {r['comp']} | {r['positivas']} |",
        "| ---: | ---: | ---: | ---: |",
    ]
    linhas += [
        f"| {x['decil']} | {_n(x['empresa_anos'], lang)} | {_n(x['companhias'], lang)} | "
        f"{_n(x['positivas'], lang)} |"
        for x in a["decis"]["celulas"]
    ]
    linhas += [
        "",
        f"## {r['parte_b']}",
        "",
        f"### {r['passo_1']}",
        "",
        f"| {r['sinal']} | {r['dr_decis']} | {r['lim']} | {r['entrou']} |",
        "| --- | ---: | ---: | --- |",
    ]
    linhas += [
        f"| {_nome(x['sinal'], lang)} | {_pp(x['dr_decis'], lang)} | {_pp(x['dr_decis_limite_inferior'], lang)} | "
        f"{r['sim'] if x['entrou'] else r['nao']} |"
        for x in b["passo_1"]["celulas"]
    ]
    linhas += [
        "",
        f"### {r['candidatas']}",
        "",
        f"| {r['candidata']} | {r['n_sinais']} | {r['prec5']} |",
        "| --- | ---: | ---: |",
    ]
    linhas += [
        f"| {_nome(x['candidata'], lang)} | {x['sinais']} | {_pct(x['precisao_5'], lang)} |"
        for x in b["candidatas"]["celulas"]
    ]
    linhas += ["", r["escolhida"].format(nome=_nome(b["escolhida"], lang))]
    if b["logistica"]:
        lg = b["logistica"]
        linhas += [
            "",
            r["logistica"].format(n=_n(lg["empresa_anos"], lang), c=_n(lg["companhias_no_ajuste"], lang)),
            "",
            f"| {r['variavel']} | {r['coef']} | {r['erro']} |",
            "| --- | ---: | ---: |",
        ]
        linhas += [
            f"| `{v}` | {_f(c, lang)} | {_f(e, lang, 3)} |"
            for v, c, e in zip(lg["variaveis"], lg["coeficientes"], lg["erros_agrupados"], strict=True)
        ]
    mp = b["medida_periodo"]
    linhas += [
        "",
        f"### {r['medida']}",
        "",
        r["medida_nota"].format(
            n=_n(mp["empresa_anos"], lang), c=_n(mp["companhias"], lang), p=_n(mp["positivas"], lang)
        ),
        "",
        f"| {r['ordenacao']} | {r['prec']} 1% | {r['prec']} 5% | {r['prec']} 10% | {r['lift']} 5% | "
        f"{r['dif5']} | {r['lim']} | {r['dr_decis5']} | {r['lim']} |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for x in b["medida"]["celulas"]:
        linhas.append(
            f"| {_nome(x['ordenacao'], lang)} | {_pct(x['precisao_1%'], lang)} | {_pct(x['precisao_5%'], lang)} | "
            f"{_pct(x['precisao_10%'], lang)} | {_f(x['lift_5%'], lang, 2)} | "
            f"{_pp(x.get('dif_precisao_5_contra_alavancagem'), lang)} | "
            f"{_pp(x.get('dif_precisao_5_limite_inferior'), lang)} | {_pp(x.get('dr_decis_topo_5'), lang)} | "
            f"{_pp(x.get('dr_decis_topo_5_limite_inferior'), lang)} |"
        )
    cr = b["criterio"]
    linhas += [
        "",
        f"### {r['criterio']}",
        "",
        (r["acrescenta"] if cr["acrescenta"] else r["nao_acrescenta"]).format(
            a=_pp(cr["dr_decis_topo_5_limite_inferior"], lang), b=_pp(cr["dif_precisao_5_limite_inferior"], lang)
        ),
        "",
    ]
    return "\n".join(linhas)


# ---- o relatório curto (PT e EN), gerado do resultado ----

RELATORIOS = {"pt": registro.RELATORIOS / f"{ID}-v{VERSAO}.md", "en": registro.RELATORIOS_EN / f"{ID}-v{VERSAO}.md"}


def _lista(nomes: list[str], lang: str) -> str:
    if len(nomes) < 2:
        return "".join(nomes)
    return ", ".join(nomes[:-1]) + (" e " if lang == "pt" else " and ") + nomes[-1]


def premissas_da_leitura(res: Mapping[str, Any]) -> list[str]:
    """As afirmações do relatório curto que não são só números, conferidas no resultado. A leitura foi escrita para
    este resultado: se uma premissa falhar, o relatório não é gerado (um resultado diferente pede outra leitura)."""
    a, b = res["parte_a"], res["parte_b"]
    regra = {x["regra"]: x for x in a["regras_e_sinais"]["celulas"]}
    med = {x["ordenacao"]: x for x in b["medida"]["celulas"]}
    lg = b["logistica"] or {"variaveis": [], "coeficientes": [], "erros_agrupados": []}
    v1 = regra["v1"]
    cond = {
        "a conferência com o registrado bate": res["conferencia_com_o_registrado"]["igual"],
        "a escolhida é o maior percentil": b["escolhida"] == "maior_percentil",
        "a escolhida não acrescenta": not b["criterio"]["acrescenta"],
        "passa a DR nos decis e falha a precisão": b["criterio"]["dr_decis_topo_5_limite_inferior"]
        > 0
        >= b["criterio"]["dif_precisao_5_limite_inferior"],
        "nenhuma ordenação supera a alavancagem com limite acima de zero": all(
            x.get("dif_precisao_5_limite_inferior", -1) <= 0 for x in b["medida"]["celulas"]
        ),
        "a DR do v1 quase não encolhe nos decis (menos de um quarto)": v1["dr_decis_limite_inferior"] > 0
        and v1["dr"] - v1["dr_decis"] < v1["dr"] / 4,
        "a DR do v2 cai nos decis": regra["v2"]["dr_decis"] < regra["v2"]["dr"],
        "o v1 e o v2 abaixo da alavancagem nos 5%": max(med["v1"]["precisao_5%"], med["v2"]["precisao_5%"])
        < med["alavancagem"]["precisao_5%"],
        "nenhum coeficiente de percentil passa de duas vezes o erro": all(
            abs(c) < 2 * e
            for v, c, e in zip(lg["variaveis"], lg["coeficientes"], lg["erros_agrupados"], strict=True)
            if v.startswith("percentil_")
        ),
        "a escolhida é a de maior precisão nos 5% na escolha": max(
            b["candidatas"]["celulas"], key=lambda x: x["precisao_5"]
        )["candidata"]
        == b["escolhida"],
    }
    return [k for k, ok in cond.items() if not ok]


def relatorio(res: Mapping[str, Any], lang: str, nota: Mapping[str, Any] | None = None) -> str:
    """O relatório curto do US-EXP-005, com os números do JSON do resultado e, se houver, as notas posteriores (com os
    números do JSON da nota)."""
    from chiocca.laboratorio.eua.us_exp_005_textos import TEXTO_DAS_NOTAS, TEXTO_DO_RELATORIO

    falhas = premissas_da_leitura(res)
    if falhas:
        raise ValueError("a leitura do relatório não vale para este resultado: " + "; ".join(falhas))
    a, b = res["parte_a"], res["parte_b"]
    n, pp, pct = (lambda x: _n(x, lang)), (lambda x: _pp(x, lang)), (lambda x: _pct(x, lang))
    regra = {x["regra"]: x for x in a["regras_e_sinais"]["celulas"]}
    med = {x["ordenacao"]: x for x in b["medida"]["celulas"]}
    cand = {x["candidata"]: x for x in b["candidatas"]["celulas"]}
    sinais = [x for x in a["regras_e_sinais"]["celulas"] if x["regra"] in SINAIS]
    sim = [_nome(x["regra"], lang) for x in sinais if x["dr_decis_limite_inferior"] > 0]
    nao = [_nome(x["regra"], lang) for x in sinais if not x["dr_decis_limite_inferior"] > 0]
    outras = [x for x in b["candidatas"]["celulas"] if x["candidata"] != b["escolhida"]]
    seg = max(outras, key=lambda x: (x["precisao_5"], x["candidata"]))
    esc, me, mp, esco = med["escolhida"], b["medida_periodo"], b["medida_periodo"]["exercicios"], b["escolha"]
    f = {
        "n": n(res["conferencia_com_o_registrado"]["empresa_anos"]),
        "c": n(res["conferencia_com_o_registrado"]["companhias"]),
        "t0": TODOS.start,
        "t1": TODOS.stop - 1,
        "v1": pp(regra["v1"]["dr"]),
        "v1d": pp(regra["v1"]["dr_decis"]),
        "v1dl": pp(regra["v1"]["dr_decis_limite_inferior"]),
        "v2": pp(regra["v2"]["dr"]),
        "v2d": pp(regra["v2"]["dr_decis"]),
        "v2dl": pp(regra["v2"]["dr_decis_limite_inferior"]),
        "sinais_sim": _lista(sim, lang),
        "sinais_nao": _lista(nao, lang),
        "ms": n(regra["mscore"]["em_alerta"]),
        "e0": esco["exercicios"][0],
        "e1": esco["exercicios"][1],
        "ea_e": n(esco["empresa_anos"]),
        "pos_e": n(esco["positivas"]),
        "entraram": _lista([_nome(x, lang) for x in b["entraram"]], lang),
        "prec_e": pct(cand[b["escolhida"]]["precisao_5"]),
        "seg": _nome(seg["candidata"], lang),
        "prec_seg": pct(seg["precisao_5"]),
        "prec_log": pct(cand["logistica"]["precisao_5"]),
        "m0": mp[0],
        "m1": mp[1],
        "ea_m": n(me["empresa_anos"]),
        "c_m": n(me["companhias"]),
        "p_m": n(me["positivas"]),
        "taxa": pct(med["sorteio"]["precisao_5%"]),
        "prec5": pct(esc["precisao_5%"]),
        "prec5_alav": pct(med["alavancagem"]["precisao_5%"]),
        "dif": pp(esc["dif_precisao_5_contra_alavancagem"]),
        "difl": pp(esc["dif_precisao_5_limite_inferior"]),
        "drd5": pp(esc["dr_decis_topo_5"]),
        "drd5l": pp(esc["dr_decis_topo_5_limite_inferior"]),
        "v1p5": pct(med["v1"]["precisao_5%"]),
        "v2p5": pct(med["v2"]["precisao_5%"]),
    }
    texto = TEXTO_DO_RELATORIO[lang].format(**f)
    if nota is None:
        return texto
    h = nota["historico_402_na_medida"]["celulas"][0]
    k = {p: math.ceil(p * h["empresa_anos_no_periodo"]) for p in (0.05, 0.10)}
    if not max(k.values()) < h["empresa_anos"]:
        raise ValueError("a nota diz que o topo fica dentro das empresa-anos com histórico, e isso não vale")
    data = nota["data"] if lang == "en" else f"{nota['data'][8:10]}/{nota['data'][5:7]}/{nota['data'][:4]}"
    return texto + TEXTO_DAS_NOTAS[lang].format(
        d=data,
        m0=h["de"],
        m1=h["ate"],
        ea=n(h["empresa_anos"]),
        n=n(h["empresa_anos_no_periodo"]),
        c=n(h["companhias"]),
        cmd=nota["comando"],
        sha=nota["fonte"]["sha256"][:12],
        arq=NOTA_HISTORICO.name,
        k5=n(k[0.05]),
        k10=n(k[0.10]),
    )


# ---- as notas posteriores ao relatório curto (decisões de Roberto de 30/11/2026, depois do resultado) ----

NOTA_HISTORICO = registro.RESULTADOS / f"{ID}-v{VERSAO}-nota-historico.json"
COMANDO_DA_NOTA = "python -m chiocca.laboratorio.eua.us_exp_005 --nota-historico"


def nota_do_historico(tabela: pd.DataFrame, sha: str, dia: str) -> dict[str, Any]:
    """A contagem das empresa-anos com histórico de 4.02 no corte no período de medida, tirada da tabela por empresa-ano
    (fora do Git) depois do relatório curto: só agregados, com o SHA-256 da tabela e o comando."""
    m = tabela[tabela.exercicio.between(MEDIDA.start, MEDIDA.stop - 1)]
    h = m[m.historico_402.astype(bool)]
    return {
        "id": ID,
        "versao_da_ficha": VERSAO,
        "rotulo": dict(registro.ROTULO),
        "nota": "contagem posterior ao relatório curto, fora do JSON do resultado",
        "data": dia,
        "comando": COMANDO_DA_NOTA,
        "fonte": {"arquivo": f"resultados/laboratorio/{INTERMEDIARIA}", "sha256": sha},
        "historico_402_na_medida": {
            "por": ["de", "ate"],
            "celulas": [
                {
                    "de": MEDIDA.start,
                    "ate": MEDIDA.stop - 1,
                    "companhias": int(h.cik.nunique()),
                    "empresa_anos": len(h),
                    "empresa_anos_no_periodo": len(m),
                }
            ],
            "celulas_em_outros": 0,
            "celulas_suprimidas": 0,
        },
    }


def le_nota() -> dict[str, Any] | None:
    return json.loads(NOTA_HISTORICO.read_text(encoding="utf-8")) if NOTA_HISTORICO.exists() else None


def gera_documentos(resultado: Path | None = None) -> list[Path]:
    caminho = resultado or registro.RESULTADOS / f"{ID}-v{VERSAO}.json"
    res = json.loads(caminho.read_text(encoding="utf-8"))
    feitos = [saida.grava_documento(documento(res, lang), destino) for lang, destino in DOCUMENTOS.items()]
    nota = le_nota()
    return feitos + [saida.grava_documento(relatorio(res, lang, nota), destino) for lang, destino in RELATORIOS.items()]


if __name__ == "__main__":
    if sys.argv[1:] == ["--documentos"]:
        for p in gera_documentos():
            print(p.relative_to(RAIZ))
    elif sys.argv[1:] == ["--nota-historico"]:
        tabela, sha = reserva.le_intermediario(INTERMEDIARIA)
        nota = nota_do_historico(tabela, sha, datetime.now(timezone.utc).date().isoformat())
        print(saida.grava(nota, NOTA_HISTORICO).relative_to(RAIZ))
    else:
        print(__doc__)
