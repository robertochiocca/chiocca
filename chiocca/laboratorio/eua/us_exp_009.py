"""US-EXP-009: o R2a e a C1 dentro dos decis de ROA e de crescimento das vendas (ficha
docs/laboratorio/experimentos/US-EXP-009-v1.json, aprovada por Roberto em 13/12/2026 com os ajustes da leitura de
artefato e da barreira). Exploratório, não registrado; usa o desfecho; só descrição, em 2011 a 2024, sem escolha de
candidata.

As definições do ROA e do crescimento das vendas são as da confirmação, pelas mesmas funções, sem cópia
(`calculo.roa` e `calculo.crescimento_das_vendas`, as únicas importadas da confirmação, pela exceção estreita da
barreira em tests/test_eua_fase0.py). O R2a é o do US-EXP-006 v2 (`us_exp_006_v2.r2a`), o alerta dele o da confirmação
(`poder_r2a.alerta_r2a`), a C1 a do US-EXP-005 (`us_exp_008.c1`) e a logística dela a da secundária
(`poder_r2a.logistica_c1`); a DR dentro dos decis é a conta de `calculo.dr_nos_decis`, refeita pelas funções do
laboratório que ela chama (`us_exp_005.decis`, `us_exp_005.dr_nos_decis` e `poder_alerta.erro_bootstrap`). Antes de
medir: o universo e as DR registradas (`us_exp_005.confere_registrado`), o R2a refeito contra a tabela intermediária do
US-EXP-006 v2 e a C1 contra o resultado do US-EXP-005 (`us_exp_008.confere_c1`); se algum não bater, nada é medido.

Uso: python -m chiocca.laboratorio.eua US-EXP-009 --rodar
     python -m chiocca.laboratorio.eua.us_exp_009 --documentos
"""

from __future__ import annotations

import json
import math
import sys
from collections.abc import Callable, Mapping
from datetime import datetime, timezone
from pathlib import Path
from statistics import NormalDist
from typing import Any

import numpy as np
import pandas as pd

from chiocca.base import RAIZ
from chiocca.confirmacao_eua.calculo import crescimento_das_vendas, roa
from chiocca.eua import mapa
from chiocca.laboratorio import procedencia, registro, reserva, saida
from chiocca.laboratorio.eua import eua_03, poder_r2a
from chiocca.laboratorio.eua import poder_alerta as pa
from chiocca.laboratorio.eua import us_exp_005 as e5
from chiocca.laboratorio.eua import us_exp_006_v2 as v2
from chiocca.laboratorio.eua import us_exp_008 as e8
from chiocca.v2.estudo2 import secundaria

ID, VERSAO = "US-EXP-009", 1
NF = "nao_financeira"
DESEMPENHO: dict[str, Callable[[Mapping[str, float | None], Mapping[str, float | None]], float | None]] = {
    "roa": roa,
    "crescimento_das_vendas": crescimento_das_vendas,
}
VARIAVEIS = ("alavancagem", *DESEMPENHO)  # a alavancagem é a comparação, na mesma amostra
SINAIS = ("r2a", "c1")
ORCAMENTOS = (0.05, 0.10)
Z_95 = NormalDist().inv_cdf(0.975)
METADE = 0.5  # a condição (2) da leitura de artefato (aprovação de Roberto de 13/12/2026)
MINIMO = saida.MINIMO_DE_COMPANHIAS
MENOS_DE_5 = "menos de 5"
MOTIVOS = {
    "roa": ("conta_ausente", "ativo_medio_nao_positivo"),
    "crescimento_das_vendas": ("conta_ausente", "receita_anterior_nao_positiva"),
}
LEITURAS = ("ligado", "artefato", "inconclusivo_por_poder", "nao_distingue", "abaixo_de_zero", "sem_estimativa")
TAGS = tuple(sorted(mapa.TAGS_DO_MAPA))
COLUNAS = v2.COLUNAS
INTERMEDIARIA = f"{ID}-v{VERSAO}_empresa_anos.csv"
DOCUMENTOS = {
    "pt": registro.RESULTADOS / f"{ID}-v{VERSAO}.md",
    "en": RAIZ / "docs" / "en" / "lab" / "results" / f"{ID}-v{VERSAO}.md",
}
RELATORIOS = {"pt": registro.RELATORIOS / f"{ID}-v{VERSAO}.md", "en": registro.RELATORIOS_EN / f"{ID}-v{VERSAO}.md"}

Contas = Mapping[str, float | None]


# ---- as peças, testadas com dados sintéticos ----


def conta(n: int | np.integer) -> int | str:
    """A contagem publicada: de 1 a 4 aparece como "menos de 5"; o zero fica 0."""
    return int(n) if n == 0 or n >= MINIMO else MENOS_DE_5


def _f(x: float) -> float | None:
    return float(x) if math.isfinite(x) else None


def motivo(nome: str, c: Contas, c1: Contas) -> str | None:
    """Por que o ROA ou o crescimento das vendas não é calculável (None se é), na ordem das funções da confirmação: a
    conta ausente, o ativo médio ≤ 0 ou a receita em t−1 ≤ 0."""
    if nome == "roa":
        lucro, a, a1 = c["lucro_liquido"], c["ativo_total"], c1["ativo_total"]
        if lucro is None or a is None or a1 is None:
            return "conta_ausente"
        return "ativo_medio_nao_positivo" if a + a1 <= 0 else None
    r, r1 = c["receita_liquida"], c1["receita_liquida"]
    if r is None or r1 is None:
        return "conta_ausente"
    return "receita_anterior_nao_positiva" if r1 <= 0 else None


def calcula(nf: pd.DataFrame, v_mapa: Mapping[str, Any]) -> pd.DataFrame:
    """Uma linha por empresa-ano não financeira, na ordem de `nf`: o R2a, o ROA, o crescimento das vendas e o motivo
    de cada um dos dois faltar, com as contas do mapa congelado em t e em t−1 da versão usada (como no US-EXP-006 v2).
    """
    linhas = []
    for r in nf.itertuples(index=False):
        vm = v_mapa.get(r.versao, {})
        c, c1 = mapa.contas(vm, eua_03._data(r.periodo))[0], mapa.contas(vm, eua_03._data(r.data_anterior))[0]
        linhas.append(
            {
                "cik": int(r.cd_cvm),
                "exercicio": int(r.exercicio),
                "R2a": v2.r2a(c, c1),
                **{n: f(c, c1) for n, f in DESEMPENHO.items()},
                **{f"motivo_{n}": motivo(n, c, c1) for n in DESEMPENHO},
            }
        )
    colunas = ["cik", "exercicio", "R2a", *DESEMPENHO, *[f"motivo_{n}" for n in DESEMPENHO]]
    out = pd.DataFrame(linhas, index=nf.index, columns=colunas)
    return out.astype({k: float for k in ("R2a", *DESEMPENHO)})


def blocos(cd: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """O início e o tamanho do bloco de linhas de cada companhia, que têm de estar juntas (a ordem do estudo); o mesmo
    que `calculo.grupos`, que a barreira não deixa importar (o teste confere)."""
    cd = np.asarray(cd)
    if len(cd) == 0:
        return np.array([], dtype=np.int64), np.array([], dtype=np.int64)
    inicio = np.flatnonzero(np.r_[True, cd[1:] != cd[:-1]])
    if len(set(cd[inicio].tolist())) != len(inicio):
        raise ValueError("as empresa-anos de uma companhia não estão juntas")
    return inicio, np.diff(np.r_[inicio, len(cd)])


def _medida(estimativa: float, erro: float) -> dict[str, Any]:
    ok = math.isfinite(estimativa) and math.isfinite(erro) and erro > 0
    return {
        "estimativa": _f(estimativa),
        "erro": _f(erro),
        "z": _f(estimativa / erro) if ok else None,
        "intervalo_95": [estimativa - Z_95 * erro, estimativa + Z_95 * erro] if ok else None,
        "largura_do_intervalo": 2 * Z_95 * erro if ok else None,
    }


def dr_nos_decis(u: pd.DataFrame, alerta: np.ndarray, valor: str, reamostragens: int, semente: int) -> dict[str, Any]:
    """A DR do alerta dentro dos decis de `valor` de cada exercício: a conta de `calculo.dr_nos_decis`, refeita pelas
    mesmas funções do laboratório que ela chama (`us_exp_005.decis` e `us_exp_005.dr_nos_decis`; o erro pelo bootstrap
    por companhia que refaz os decis, `poder_alerta.erro_bootstrap`, com a semente), z = DR ÷ erro e o intervalo DR ±
    1,96 × erro. Sem reamostragens, só a DR."""
    y = u.positiva.to_numpy(bool)
    x = np.asarray(alerta, dtype=bool)
    dec = e5.decis(u, valor)
    erro = math.nan
    if reamostragens:
        inicio, tamanho = blocos(u.cd_cvm.to_numpy())
        rng = np.random.default_rng(semente)
        ex, val = u.exercicio.to_numpy(np.int64), u[valor].to_numpy(float)
        erro = pa.erro_bootstrap(ex, val, {"a": x}, y, inicio, tamanho, reamostragens, rng)["a"]
    f, fora = e5.dr_nos_decis(dec, x, y)
    return {
        "em_alerta": conta(int(x.sum())),
        "positivas_em_alerta": conta(int((x & y).sum())),
        "sem_valor_para_os_decis": conta(int((dec < 0).sum())),
        "decis_fora": int(fora()),
        **_medida(f(np.arange(len(u))), erro),
    }


def logistica(u: pd.DataFrame, valor: str) -> dict[str, Any]:
    """O coeficiente do percentil da C1 numa logística com as dummies dos decis de `valor` e o erro agrupado por
    companhia pela linearização (`poder_r2a.logistica_c1`, a conta da secundária da C1, trocando só a variável dos
    decis), z e o intervalo coeficiente ± 1,96 × erro."""
    beta, erro = poder_r2a.logistica_c1(
        u.exercicio.to_numpy(np.int64),
        u[valor].to_numpy(float),
        u[poder_r2a.COLUNAS_C1].to_numpy(float),
        u.positiva.to_numpy(bool),
        u.cd_cvm.to_numpy(),
    )
    return _medida(beta, erro)


def leitura(var: Mapping[str, Any], alav: Mapping[str, Any]) -> str:
    """A leitura escrita antes (ficha, com os ajustes da aprovação de Roberto de 13/12/2026), para uma medida dentro
    dos decis de ROA ou de crescimento das vendas (`var`) contra a mesma medida dentro dos decis de alavancagem na
    mesma amostra (`alav`): "ligado" com o intervalo de 95% acima de zero; com ele incluindo o zero, "nao_distingue" se
    o da alavancagem também não ficar acima de zero; senão, "artefato" se a estimativa central for no máximo a metade
    da de dentro dos decis de alavancagem e "inconclusivo_por_poder" se não for; "abaixo_de_zero" com o intervalo todo
    abaixo de zero; "sem_estimativa" sem intervalo."""
    iv, ia = var["intervalo_95"], alav["intervalo_95"]
    if iv is None or ia is None:
        return "sem_estimativa"
    if iv[0] > 0:
        return "ligado"
    if iv[1] < 0:
        return "abaixo_de_zero"
    if ia[0] <= 0:
        return "nao_distingue"
    return "artefato" if var["estimativa"] <= METADE * alav["estimativa"] else "inconclusivo_por_poder"


def _tabela(celulas: list[dict[str, Any]]) -> dict[str, Any]:
    """Uma tabela publicada; a célula com menos de 5 companhias é suprimida e contada."""
    ok = [c for c in celulas if c["companhias"] >= MINIMO]
    return {"celulas": ok, "celulas_em_outros": 0, "celulas_suprimidas": len(celulas) - len(ok)}


def _amostra(u: pd.DataFrame) -> dict[str, Any]:
    return {
        "empresa_anos": int(len(u)),
        "companhias": int(u.cd_cvm.nunique()),
        "positivas": conta(int(u.positiva.sum())),
    }


def parte_a(u: pd.DataFrame, alerta: np.ndarray, reamostragens: int, semente: int,
            variaveis: tuple[str, ...] = VARIAVEIS) -> dict[str, Any]:  # fmt: skip
    """Na amostra `u`: para o R2a, a DR sem estratificar e a DR dentro dos decis de cada variável; para a C1, o
    coeficiente dentro dos decis de cada variável; e a leitura escrita antes para o ROA e o crescimento das vendas,
    contra a alavancagem na mesma amostra."""
    y = u.positiva.to_numpy(bool)
    x = np.asarray(alerta, dtype=bool)
    comp = int(u.cd_cvm.nunique())
    medidas: dict[tuple[str, str], dict[str, Any]] = {}
    for v in variaveis:
        medidas["r2a", v] = dr_nos_decis(u, x, v, reamostragens, semente)
        medidas["c1", v] = logistica(u, v)
    celulas = [{"sinal": s, "variavel": v, "companhias": comp, **m} for (s, v), m in medidas.items()]
    leituras = [
        {"sinal": s, "variavel": v, "companhias": comp, "leitura": leitura(medidas[s, v], medidas[s, "alavancagem"])}
        for s in SINAIS
        for v in variaveis
        if v != "alavancagem"
    ]
    return {
        **_amostra(u),
        "r2a_sem_estratificar": {
            "em_alerta": conta(int(x.sum())),
            "positivas_em_alerta": conta(int((x & y).sum())),
            "dr": _f(secundaria.dr(x, y)),
        },
        "medidas": _tabela(celulas),
        "leituras": _tabela(leituras),
    }


def _q(p: float) -> str:
    return f"{round(p * 100)}%"


def precisao(u: pd.DataFrame, r2a: np.ndarray, c1: np.ndarray, reamostragens: int, semente: int) -> dict[str, Any]:
    """Na amostra `u`, a lista inteira de 2011 a 2024: a precisão e o lift nos orçamentos de 5% e 10% (k = ⌈p × n⌉)
    das ordenações do R2a e da C1 (o maior primeiro, sem valor no fim, `us_exp_005.posicoes`) e da alavancagem
    (`secundaria.ordem_da_regra_boba`), com a taxa de base ao lado (o sorteio); e a diferença pareada de precisão do R2a
    e da C1 contra a alavancagem, com o bootstrap por companhia e o limite inferior unilateral de 95%."""
    y = u.positiva.to_numpy(bool)
    ordens = {
        "r2a": e5.posicoes(np.asarray(r2a, dtype=float), u),
        "c1": e5.posicoes(np.asarray(c1, dtype=float), u),
        "alavancagem": secundaria.ordem_da_regra_boba(u),
    }
    estat = {f"{n}_{_q(p)}": e5.precisao_no_topo(pos, y, p) for n, pos in ordens.items() for p in ORCAMENTOS}
    pontual = {k: f(np.arange(len(u))) for k, f in estat.items()}
    b = secundaria.bootstrap_por_companhia(u.cd_cvm.to_numpy(str), estat, reamostragens, semente)
    taxa = float(y.mean())
    comp = int(u.cd_cvm.nunique())
    celulas = []
    for n in ordens:
        cel: dict[str, Any] = {"ordenacao": n, "companhias": comp}
        for p in ORCAMENTOS:
            q = _q(p)
            cel[f"precisao_{q}"] = pontual[f"{n}_{q}"]
            cel[f"lift_{q}"] = pontual[f"{n}_{q}"] / taxa if taxa else None
            if n != "alavancagem":
                cel[f"dif_{q}_contra_alavancagem"] = pontual[f"{n}_{q}"] - pontual[f"alavancagem_{q}"]
                cel[f"dif_{q}_limite_inferior"] = e5._lim(b[f"{n}_{q}"] - b[f"alavancagem_{q}"])
        celulas.append(cel)
    celulas.append(
        {"ordenacao": "sorteio", "companhias": comp, **{f"{t}_{_q(p)}": v for p in ORCAMENTOS
                                                        for t, v in (("precisao", taxa), ("lift", 1.0))}}
    )  # fmt: skip
    return {**_amostra(u), "taxa_de_base": taxa, "ordenacoes": _tabela(celulas)}


def topo_nas_celulas(u: pd.DataFrame, valor: np.ndarray, dec: np.ndarray, p: float) -> np.ndarray:
    """O topo de p dentro de cada célula de exercício × decil (k = ⌈p × n⌉ da célula, `secundaria.topo`), pela posição
    do valor (o maior primeiro, sem valor no fim, `us_exp_005.posicoes`); a empresa-ano sem decil fica fora."""
    out = np.zeros(len(u), dtype=bool)
    ex = u.exercicio.to_numpy(np.int64)
    for a in np.unique(ex):
        for d in range(10):
            i = np.flatnonzero((ex == a) & (dec == d))
            if len(i) == 0:
                continue
            k = secundaria.topo(p, len(i))
            out[i[e5.posicoes(np.asarray(valor, dtype=float)[i], u.iloc[i]) < k]] = True
    return out


def precisao_nas_celulas(u: pd.DataFrame, valores: Mapping[str, np.ndarray]) -> dict[str, Any]:
    """Na amostra `u`: o topo de 5% e de 10% de cada sinal escolhido dentro de cada célula de exercício × decil de cada
    variável (`topo_nas_celulas`), juntado em 2011 a 2024, e a precisão desse topo, com o lift sobre a taxa de base."""
    y = u.positiva.to_numpy(bool)
    taxa = float(y.mean())
    cd = u.cd_cvm.to_numpy()
    celulas = []
    for v in VARIAVEIS:
        dec = e5.decis(u, v)
        for s in SINAIS:
            for p in ORCAMENTOS:
                topo = topo_nas_celulas(u, valores[s], dec, p)
                prec = float(y[topo].mean()) if topo.any() else math.nan
                celulas.append(
                    {
                        "sinal": s,
                        "variavel": v,
                        "orcamento": _q(p),
                        "companhias": int(len(set(cd[topo].tolist()))),
                        "no_topo": conta(int(topo.sum())),
                        "positivas_no_topo": conta(int((topo & y).sum())),
                        "precisao": _f(prec),
                        "lift": _f(prec / taxa) if taxa else None,
                    }
                )
    return {**_amostra(u), "taxa_de_base": taxa, "topos": _tabela(celulas)}


def _por_exercicio(s: pd.DataFrame, comum: np.ndarray) -> dict[str, Any]:
    celulas = []
    for a in sorted(s.exercicio.astype(int).unique()):
        m = (s.exercicio.astype(int) == a).to_numpy()
        g = s[m]
        celula: dict[str, Any] = {
            "exercicio": int(a),
            "companhias": int(g.cd_cvm.nunique()),
            "empresa_anos": int(m.sum()),
            "com_roa": conta(int(g.roa.notna().sum())),
            "com_crescimento_das_vendas": conta(int(g.crescimento_das_vendas.notna().sum())),
            "com_os_dois": conta(int((g.roa.notna() & g.crescimento_das_vendas.notna()).sum())),
            "sem_alavancagem": conta(int(g.alavancagem.isna().sum())),
            "na_amostra_comum": conta(int(comum[m].sum())),
        }
        for n, motivos in MOTIVOS.items():
            for x in motivos:
                celula[f"{n}_{x}"] = conta(int((g[f"motivo_{n}"] == x).sum()))
        celulas.append(celula)
    return _tabela(celulas)


def _por_decil(u: pd.DataFrame, alerta: np.ndarray, c1: np.ndarray) -> dict[str, Any]:
    celulas = []
    cd = u.cd_cvm.to_numpy()
    for v in DESEMPENHO:
        dec = e5.decis(u, v)
        for d in range(10):
            m = dec == d
            celulas.append(
                {
                    "variavel": v,
                    "decil": d + 1,
                    "companhias": int(len(set(cd[m].tolist()))),
                    "empresa_anos": conta(int(m.sum())),
                    "fracao_em_alerta_r2a": _f(float(alerta[m].mean())) if m.any() else None,
                    "percentil_medio_c1": _f(float(np.nanmean(c1[m]))) if (m & ~np.isnan(c1)).any() else None,
                }
            )
    return _tabela(celulas)


def spearman(x: np.ndarray, z: np.ndarray) -> float:
    """A correlação de Spearman: a de Pearson entre as posições (a média das posições nos empates); nan se uma das
    duas não varia."""
    rx, rz = pd.Series(x).rank().to_numpy(float), pd.Series(z).rank().to_numpy(float)
    if len(rx) < 2 or rx.std() == 0 or rz.std() == 0:
        return math.nan
    return float(np.corrcoef(rx, rz)[0, 1])


def _spearman(u: pd.DataFrame, valores: Mapping[str, np.ndarray]) -> dict[str, Any]:
    ex = u.exercicio.to_numpy(np.int64)
    celulas = []
    for s in SINAIS:
        for v in DESEMPENHO:
            x, z = np.asarray(valores[s], dtype=float), u[v].to_numpy(float)
            rhos = []
            for a in np.unique(ex):
                m = (ex == a) & ~np.isnan(x) & ~np.isnan(z)
                if m.sum() >= 3:
                    rhos.append(spearman(x[m], z[m]))
            rhos = [r for r in rhos if math.isfinite(r)]
            ok = ~np.isnan(x) & ~np.isnan(z)
            celulas.append(
                {
                    "sinal": s,
                    "variavel": v,
                    "companhias": int(u.cd_cvm[ok].nunique()),
                    "exercicios": len(rhos),
                    "mediana": float(np.median(rhos)) if rhos else None,
                    "menor": min(rhos) if rhos else None,
                    "maior": max(rhos) if rhos else None,
                }
            )
    return _tabela(celulas)


def descricao(s: pd.DataFrame, comum: np.ndarray, alerta: np.ndarray, c1: np.ndarray) -> dict[str, Any]:
    """Sem o desfecho, salvo as positivas fora da amostra comum, como agregado: por exercício, quantas empresa-anos do
    universo têm o ROA, o crescimento das vendas e os dois, por que faltam e quantas ficam na amostra comum; na
    amostra comum, a fração do alerta do R2a e o percentil médio da C1 em cada decil de ROA e de crescimento das
    vendas; e a correlação de Spearman, dentro de cada exercício, do R2a e da C1 com o ROA e com o crescimento das
    vendas (a mediana entre os exercícios, com a menor e a maior)."""
    u = s[comum].reset_index(drop=True)
    fora = ~comum
    return {
        "por_exercicio": _por_exercicio(s, comum),
        "fora_da_amostra_comum": {
            "empresa_anos": conta(int(fora.sum())),
            "positivas": conta(int((fora & s.positiva.to_numpy(bool)).sum())),
        },
        "por_decil": _por_decil(u, np.asarray(alerta, dtype=bool)[comum], np.asarray(c1, dtype=float)[comum]),
        "spearman": _spearman(u, {"r2a": u.r2a.to_numpy(float), "c1": np.asarray(c1, dtype=float)[comum]}),
    }


# ---- as conferências antes de medir ----


def confere_r2a(valores: pd.DataFrame, s: pd.DataFrame, inter6: pd.DataFrame) -> list[str]:
    """O R2a refeito igual ao da tabela intermediária do US-EXP-006 v2, empresa-ano a empresa-ano do universo, pela
    linha da tabela de origem (com o CIK e o exercício casados)."""
    antigo = inter6.set_index("linha")
    linhas = s.linha.to_numpy()
    if not np.isin(linhas, antigo.index.to_numpy()).all() or not (
        (antigo.loc[linhas, "cik"].to_numpy(np.int64) == s.cd_cvm.to_numpy(np.int64)).all()
        and (antigo.loc[linhas, "exercicio"].to_numpy(np.int64) == s.exercicio.to_numpy(np.int64)).all()
    ):
        return ["a tabela intermediária do US-EXP-006 v2 não casa com o universo"]
    novo, velho = v2.no_universo(valores, s, "R2a"), v2.no_universo(antigo, s, "R2a")
    if not np.allclose(novo, velho, rtol=1e-12, atol=0.0, equal_nan=True):
        return ["o R2a refeito difere do da tabela intermediária do US-EXP-006 v2"]
    return []


def confere_c1(s: pd.DataFrame, resultado_005: Mapping[str, Any]) -> list[str]:
    """A C1 refeita com as mesmas precisões, em 2018 a 2024, que a escolhida do US-EXP-005 (`us_exp_008.confere_c1`)."""
    im = np.flatnonzero(s.exercicio.isin(list(e5.MEDIDA)).to_numpy())
    m = s.iloc[im].reset_index(drop=True)
    rk = e5.ranking(e5.posicoes(e8.c1(s)[im], m), m.positiva.to_numpy(bool))
    nova = {"ordenacao": "c1", **{f"precisao_{q}": rk[q]["precisao"] for q in rk}}
    return e8.confere_c1({"medida": {"celulas": [nova]}}, resultado_005)


# ---- a execução ----


def no_universo(valores: pd.DataFrame, s: pd.DataFrame) -> pd.DataFrame:
    """O universo com o R2a, o ROA, o crescimento das vendas e os motivos, pela linha da tabela de origem, e o alerta
    do R2a (calculado uma vez, no universo inteiro)."""
    v = valores.loc[s.linha.to_numpy()]
    out = s.assign(
        r2a=v.R2a.to_numpy(float),
        **{n: v[n].to_numpy(float) for n in DESEMPENHO},
        **{f"motivo_{n}": v[f"motivo_{n}"].to_numpy(object) for n in DESEMPENHO},
    )
    return out.assign(alerta_r2a=poder_r2a.alerta_r2a(out, out.r2a.to_numpy(float)))


def amostra_comum(s: pd.DataFrame) -> np.ndarray:
    """As empresa-anos com o ROA, o crescimento das vendas e a alavancagem."""
    out: np.ndarray = s[list(VARIAVEIS)].notna().all(axis=1).to_numpy(bool)
    return out


def mede(s: pd.DataFrame, reamostragens: int, semente: int) -> dict[str, Any]:
    """Tudo o que a ficha mede, a partir do universo com os valores (`no_universo`)."""
    comum = amostra_comum(s)
    u = s[comum].reset_index(drop=True)
    c1 = e8.c1(s)  # o percentil do universo, dentro do exercício
    alerta = s.alerta_r2a.to_numpy(bool)
    return {
        "universo": _amostra(s),
        "amostra_comum": _amostra(u),
        "parte_a": parte_a(u, alerta[comum], reamostragens, semente),
        "ponte": parte_a(s, alerta, reamostragens, semente, ("alavancagem",)),
        "precisao": {
            "universo": precisao(s, s.r2a.to_numpy(float), c1, reamostragens, semente),
            "amostra_comum": precisao(u, u.r2a.to_numpy(float), c1[comum], reamostragens, semente),
        },
        "precisao_nas_celulas": precisao_nas_celulas(u, {"r2a": u.r2a.to_numpy(float), "c1": c1[comum]}),
        "descricao": descricao(s, comum, alerta, c1),
    }


def rodar(caminho_ficha: Path) -> int:
    ficha = registro.le(caminho_ficha)
    r, semente = int(ficha["reamostragens"]), int(ficha["semente"])
    inicio = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    origem = procedencia.arquivo("tabela_eua")
    t = reserva.le_tabela(COLUNAS, usa_desfecho=True, caminho=origem.caminho)
    s = e8.no_universo(t)
    if problemas := e5.confere_registrado(s):
        print(f"{ID}: o universo ou as DR não batem com o resultado registrado; nada é medido: {problemas}")
        return 1
    inter6, sha6 = reserva.le_intermediario(v2.INTERMEDIARIA)
    nf = t[t.amostra == NF]
    num = reserva.le_tags(TAGS, entregas=set(nf.versao.dropna()))
    print(f"{ID}: 10-K lidos")
    valores = calcula(nf, mapa.valores_do_mapa(num))
    resultado_005 = json.loads(e8.RESULTADO_005.read_text(encoding="utf-8"))
    if problemas := confere_r2a(valores, s, inter6) + confere_c1(s, resultado_005):
        print(f"{ID}: {problemas}; nada é medido")
        return 1
    print(f"{ID}: universo, DR registradas, R2a do US-EXP-006 v2 e C1 do US-EXP-005 conferidos")
    resultado: dict[str, Any] = {
        "id": ID,
        "versao_da_ficha": VERSAO,
        "rotulo": ficha["rotulo"],
        "usa_desfecho": True,
        "exercicios": [int(s.exercicio.min()), int(s.exercicio.max())],
        **mede(no_universo(valores, s), r, semente),
    }
    entradas = {
        "tabela_eua": {"sha256": origem.sha256, "origem": origem.origem},
        "fsds": {
            "sha256": procedencia.sha_registrado("fsds"),
            "origem": "local",
            "trimestres": len(reserva.TRIMESTRES),
        },
        "intermediaria_us_exp_006_v2": {"sha256": sha6, "origem": "local"},
    }
    resultado["execucao"] = e8._execucao(inicio, semente, r, entradas)
    saida.grava_intermediario(valores.assign(linha=valores.index), INTERMEDIARIA)
    destino = saida.grava(resultado, registro.resultado_de(ficha))
    gera_documentos(relatorio_curto=False)
    print(f"{ID}: resultado gravado em {destino.relative_to(RAIZ)}")
    return 0


# ---- o documento gerado do resultado (PT e EN) ----


def _intervalo(x: list[float] | None, fmt: Callable[[float | None], str]) -> str:
    return "—" if x is None else f"[{fmt(x[0])}; {fmt(x[1])}]"


def documento(res: Mapping[str, Any], lang: str) -> str:
    from chiocca.laboratorio.eua.us_exp_009_textos import NOMES, ROTULOS

    r, nome = ROTULOS[lang], (lambda x: str(NOMES[lang].get(x, x)))
    medida = lambda x: str(r["medidas"][x])  # noqa: E731
    n = lambda x: r["menos_de_5"] if x == MENOS_DE_5 else e5._n(int(x), lang)  # noqa: E731
    pp, pct = (lambda x: e5._pp(x, lang)), (lambda x: e5._pct(x, lang))
    coef = lambda x: e5._f(x, lang)  # noqa: E731
    u, c = res["universo"], res["amostra_comum"]
    a = res["parte_a"]
    linhas = [
        f"# {r['titulo']}",
        "",
        "> " + r["aviso"].format(id=res["id"], v=res["versao_da_ficha"]),
        "",
        r["amostras"].format(
            ue=n(u["empresa_anos"]), uc=n(u["companhias"]), up=n(u["positivas"]),
            ce=n(c["empresa_anos"]), cc=n(c["companhias"]), cp=n(c["positivas"]),
        ),
        "",
        f"## {r['parte_a']}",
        "",
        r["parte_a_nota"].format(dr=pp(a["r2a_sem_estratificar"]["dr"]), ea=n(a["r2a_sem_estratificar"]["em_alerta"])),
        "",
        f"| {r['sinal']} | {r['decis_de']} | {r['estimativa']} | {r['erro']} | z | {r['intervalo']} | "
        f"{r['largura']} |",
        "| --- | --- | ---: | ---: | ---: | --- | ---: |",
    ]  # fmt: skip
    for cel in a["medidas"]["celulas"]:
        fmt = pp if cel["sinal"] == "r2a" else coef
        linhas.append(
            f"| {medida(cel['sinal'])} | {nome(cel['variavel'])} | {fmt(cel['estimativa'])} | "
            f"{fmt(cel['erro']).lstrip('+')} | "
            f"{e5._f(cel['z'], lang, 2)} | {_intervalo(cel['intervalo_95'], fmt)} | "
            f"{fmt(cel['largura_do_intervalo']).lstrip('+')} |"
        )
    linhas += [
        "",
        r["leituras_nota"],
        "",
        f"| {r['sinal']} | {r['decis_de']} | {r['leitura']} |",
        "| --- | --- | --- |",
    ]
    linhas += [
        f"| {medida(x['sinal'])} | {nome(x['variavel'])} | {r['leituras'][x['leitura']]} |"
        for x in a["leituras"]["celulas"]
    ]
    pr = {x["sinal"]: x for x in res["ponte"]["medidas"]["celulas"]}
    linhas += [
        "",
        f"## {r['ponte']}",
        "",
        r["ponte_nota"].format(
            ea=n(res["ponte"]["empresa_anos"]), r2a=pp(pr["r2a"]["estimativa"]),
            r2ai=_intervalo(pr["r2a"]["intervalo_95"], pp), c1=coef(pr["c1"]["estimativa"]),
            c1i=_intervalo(pr["c1"]["intervalo_95"], coef),
        ),
        "",
        f"## {r['precisao']}",
        "",
    ]  # fmt: skip
    for amostra in ("universo", "amostra_comum"):
        b = res["precisao"][amostra]
        linhas += [
            r["precisao_nota"].format(amostra=r[amostra], ea=n(b["empresa_anos"]), taxa=pct(b["taxa_de_base"])),
            "",
            f"| {r['ordenacao']} | {r['precisao_de']} 5% | {r['lift']} 5% | {r['dif']} 5% | {r['li']} | "
            f"{r['precisao_de']} 10% | {r['lift']} 10% | {r['dif']} 10% | {r['li']} |",
            "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
        for x in b["ordenacoes"]["celulas"]:
            linhas.append(
                f"| {nome(x['ordenacao'])} | {pct(x['precisao_5%'])} | {e5._f(x['lift_5%'], lang, 2)} | "
                f"{pp(x.get('dif_5%_contra_alavancagem'))} | {pp(x.get('dif_5%_limite_inferior'))} | "
                f"{pct(x['precisao_10%'])} | {e5._f(x['lift_10%'], lang, 2)} | "
                f"{pp(x.get('dif_10%_contra_alavancagem'))} | {pp(x.get('dif_10%_limite_inferior'))} |"
            )
        linhas.append("")
    pc = res["precisao_nas_celulas"]
    linhas += [
        r["celulas_nota"].format(taxa=pct(pc["taxa_de_base"])),
        "",
        f"| {r['sinal']} | {r['celula']} | {r['orcamento']} | {r['no_topo']} | {r['precisao_de']} | {r['lift']} |",
        "| --- | --- | ---: | ---: | ---: | ---: |",
    ]
    linhas += [
        f"| {nome(x['sinal'])} | {nome(x['variavel'])} | {x['orcamento']} | {n(x['no_topo'])} | "
        f"{pct(x['precisao'])} | {e5._f(x['lift'], lang, 2)} |"
        for x in pc["topos"]["celulas"]
    ]
    d = res["descricao"]
    fora = d["fora_da_amostra_comum"]
    linhas += [
        "",
        f"## {r['descricao']}",
        "",
        r["fora_nota"].format(ea=n(fora["empresa_anos"]), p=n(fora["positivas"])),
        "",
        f"| {r['exercicio']} | {r['empresa_anos']} | {r['com_roa']} | {r['com_crescimento']} | {r['com_os_dois']} | "
        f"{r['na_amostra_comum']} | {r['roa_conta']} | {r['roa_ativo']} | {r['cresc_conta']} | {r['cresc_receita']} | "
        f"{r['sem_alavancagem']} |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]  # fmt: skip
    for x in d["por_exercicio"]["celulas"]:
        linhas.append(
            f"| {x['exercicio']} | {n(x['empresa_anos'])} | {n(x['com_roa'])} | {n(x['com_crescimento_das_vendas'])} | "
            f"{n(x['com_os_dois'])} | {n(x['na_amostra_comum'])} | {n(x['roa_conta_ausente'])} | "
            f"{n(x['roa_ativo_medio_nao_positivo'])} | {n(x['crescimento_das_vendas_conta_ausente'])} | "
            f"{n(x['crescimento_das_vendas_receita_anterior_nao_positiva'])} | {n(x['sem_alavancagem'])} |"
        )
    linhas += [
        "",
        r["decil_nota"],
        "",
        f"| {r['decis_de']} | {r['decil']} | {r['empresa_anos']} | {r['fracao_alerta']} | {r['percentil_c1']} |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    linhas += [
        f"| {nome(x['variavel'])} | {x['decil']} | {n(x['empresa_anos'])} | {pct(x['fracao_em_alerta_r2a'])} | "
        f"{e5._f(x['percentil_medio_c1'], lang, 1)} |"
        for x in d["por_decil"]["celulas"]
    ]
    linhas += [
        "",
        r["spearman_nota"],
        "",
        f"| {r['sinal']} | {r['com']} | {r['exercicios']} | {r['mediana']} | {r['menor']} | {r['maior']} |",
        "| --- | --- | ---: | ---: | ---: | ---: |",
    ]
    linhas += [
        f"| {nome(x['sinal'])} | {nome(x['variavel'])} | {x['exercicios']} | {e5._f(x['mediana'], lang, 2)} | "
        f"{e5._f(x['menor'], lang, 2)} | {e5._f(x['maior'], lang, 2)} |"
        for x in d["spearman"]["celulas"]
    ]
    linhas += ["", r["limites"], ""]
    return "\n".join(linhas)


def relatorio(res: Mapping[str, Any], lang: str) -> str:
    """O relatório curto, escrito depois do resultado (`us_exp_009_textos.TEXTO_DO_RELATORIO`), com os números do
    JSON; as afirmações que não são só números são conferidas no resultado (`premissas_da_leitura`)."""
    from chiocca.laboratorio.eua import us_exp_009_textos as textos

    if falhas := textos.premissas_da_leitura(res):
        raise ValueError("a leitura do relatório não vale para este resultado: " + "; ".join(falhas))
    return textos.relatorio(res, lang)


def gera_documentos(resultado: Path | None = None, relatorio_curto: bool = True) -> list[Path]:
    caminho = resultado or registro.RESULTADOS / f"{ID}-v{VERSAO}.json"
    res = json.loads(caminho.read_text(encoding="utf-8"))
    feitos = [saida.grava_documento(documento(res, lang), destino) for lang, destino in DOCUMENTOS.items()]
    if relatorio_curto:
        feitos += [saida.grava_documento(relatorio(res, lang), destino) for lang, destino in RELATORIOS.items()]
    return feitos


if __name__ == "__main__":
    if sys.argv[1:] == ["--documentos"]:
        for p in gera_documentos():
            print(p.relative_to(RAIZ))
    else:
        print(__doc__)
