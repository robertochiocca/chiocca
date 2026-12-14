"""US-EXP-010: a injeção sintética de manipulação conhecida (ficha docs/laboratorio/experimentos/US-EXP-010-v1.json,
aprovada por Roberto em 14/12/2026 com três ajustes). Exploratório, não registrado; não usa o desfecho. Roda antes do
congelamento da confirmação, por decisão de Roberto de 14/12/2026, e não importa nada da confirmação: o resultado não
escolhe, não descarta nem reordena sinal, e não muda a confirmação nem as secundárias.

Cada empresa-ano avaliada pelo v1 em 2011 a 2024 e elegível para a mecânica recebe, sozinha, só no exercício t, uma
despesa omitida pelo passivo circulante, uma receita fictícia pelos recebíveis ou uma receita fictícia com o custo dela
(a margem), de 1%, 2%, 5% e 10% do ativo total em t−1 (`injeta`). Os sinais são refeitos pelas funções congeladas e do
laboratório, sem cópia (`estudo.sinais`, `us_exp_006_v2.r2a`, `us_exp_006_v2.r2b` e `us_exp_006_v2.r4`); a empresa-ano
injetada é posta na sua célula limpa com só o valor dela trocado (`Populacao`), com os limites da população limpa.

Antes de medir: o universo e a taxa de alerta do v1 por exercício contra o resultado registrado; os valores e os alertas
limpos refeitos contra a tabela do estudo dos EUA, a tabela intermediária do US-EXP-006 v2 e a C1 de us_exp_008.c1; a
injeção de 0%, que tem de reproduzir cada sinal e cada alerta; e os controles negativos exatos. Se algum não bater, nada
é medido.

Uso: python -m chiocca.laboratorio.eua US-EXP-010 --rodar
     python -m chiocca.laboratorio.eua.us_exp_010 --documentos
"""

from __future__ import annotations

import json
import math
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
from statistics import NormalDist
from typing import Any

import numpy as np
import pandas as pd

from chiocca import sinais_amostra
from chiocca.base import RAIZ
from chiocca.eua import estudo, mapa
from chiocca.laboratorio import procedencia, registro, reserva, saida
from chiocca.laboratorio.eua import eua_03
from chiocca.laboratorio.eua import us_exp_005 as e5
from chiocca.laboratorio.eua import us_exp_006 as v1
from chiocca.laboratorio.eua import us_exp_006_v2 as v2
from chiocca.laboratorio.eua import us_exp_008 as e8

ID, VERSAO = "US-EXP-010", 1
NF = "nao_financeira"
MECANICAS = ("despesa", "receita", "margem")
TAMANHOS = (0.01, 0.02, 0.05, 0.10)
ZERO = 0.0  # a injeção de 0%, só para a conferência
MAIOR = max(TAMANHOS)  # a elegibilidade é julgada no maior tamanho
PARTES_DO_V1 = ("mscore", "dpo", "juro")
SINAIS = ("v1", *PARTES_DO_V1, "C1", "R2a", "R2b", "R4")
DO_RASTRO = ("R2a", "R2b", "R4")
COMPONENTES_DA_C1 = ("TATA", "DSRI", "dpo")
VALORES = ("mscore", "TATA", "DSRI", "dpo", "juro", "R2a", "R2b", "R4")
MUDANCAS = ("mscore", "dpo", "C1", "R2a", "R2b", "R4")  # o tamanho da mudança, na unidade de cada sinal
MINIMO_DE_EXERCICIOS = 3  # para a margem mediana da companhia
CORTE_M, SPREAD_PP = sinais_amostra.CORTE_M, sinais_amostra.SPREAD_PP
Z_95 = NormalDist().inv_cdf(0.975)
TOLERANCIA = 1e-12  # valores refeitos contra os registrados, como no US-EXP-008
TOLERANCIA_DO_CONTROLE = 1e-9  # um controle exato só pode mudar pelo arredondamento (o R4 na despesa com a tag larga)
# Os controles negativos exatos (mecânica, sinal, em quais empresa-anos): têm de dar diferença zero (ficha).
CONTROLES_EXATOS = (
    ("despesa", "R2b", "todas"),
    ("despesa", "R4", "todas"),
    ("despesa", "R2a", "tag_estreita"),
    *((m, "juro", "todas") for m in MECANICAS),
)
SO_PELO_DENOMINADOR = frozenset({("receita", "R4"), ("margem", "R4"), ("receita", "R2a")})
LEITURAS = ("sensivel", "sem_diferenca_distinguivel", "na_direcao_contraria")
FLUXOS = {"recebiveis": v1.FLUXOS["recebiveis"][0], "fornecedores": v1.FLUXOS["fornecedores"][0]}
SEM_O_DESFECHO = [c for c in e5.COLUNAS if c != "positiva"]
COLUNAS = list(dict.fromkeys(["sic", "versao", "periodo", "data_anterior", "dt_refer", *SEM_O_DESFECHO]))
TAGS = v2.TAGS
MINIMO = saida.MINIMO_DE_COMPANHIAS
MENOS_DE_5 = "menos de 5"
REGISTRADO = RAIZ / "docs" / "eua_resultado.json"
INTERMEDIARIA = f"{ID}-v{VERSAO}_empresa_anos.csv"
DOCUMENTOS = {
    "pt": registro.RESULTADOS / f"{ID}-v{VERSAO}.md",
    "en": RAIZ / "docs" / "en" / "lab" / "results" / f"{ID}-v{VERSAO}.md",
}
RELATORIOS = {"pt": registro.RELATORIOS / f"{ID}-v{VERSAO}.md", "en": registro.RELATORIOS_EN / f"{ID}-v{VERSAO}.md"}

Contas = Mapping[str, float | None]
Valores = Mapping[tuple[str, str, str], float]


# ---- a injeção e a elegibilidade, testadas com dados sintéticos ----


def injeta(
    mecanica: str, c: Contas, vn: Valores, t: str | None, x: float, g: float | None = None, largo: bool = False
) -> tuple[dict[str, float | None], Valores]:
    """Cópias das contas de t e das tags novas com a manipulação de X (e, na margem, a receita fictícia G = X ÷ m): o
    balanço fecha, o caixa e o caixa operacional não mudam, e a linha de variação da DFC que o R4 lê muda o mesmo que o
    saldo. Uma conta ausente continua ausente."""
    d: dict[str, float | None] = dict(c)
    novos: dict[tuple[str, str, str], float] = {}

    def soma(conta: str, delta: float) -> None:
        if (atual := d[conta]) is not None:
            d[conta] = atual + delta

    def fluxo(nome: str, delta: float) -> None:
        if t is not None and (chave := (FLUXOS[nome], t, "4")) in vn:
            novos[chave] = vn[chave] + delta

    if mecanica == "despesa":
        for conta in ("passivo_circulante", "passivo_total"):
            soma(conta, -x)
        for conta in ("patrimonio_liquido", "lucro_operacoes_continuadas", "lucro_liquido"):
            soma(conta, x)
        if largo:  # a tag larga de fornecedores inclui as despesas a pagar
            soma("fornecedores", -x)
            fluxo("fornecedores", -x)
    elif mecanica == "receita":
        for conta in ("receita_liquida", "contas_a_receber", "ativo_circulante", "ativo_total", "resultado_bruto",
                      "lucro_operacoes_continuadas", "lucro_liquido", "patrimonio_liquido"):  # fmt: skip
            soma(conta, x)
        fluxo("recebiveis", x)
    elif mecanica == "margem":
        if g is None:
            raise ValueError("a margem precisa da receita fictícia G")
        custo = g - x
        for conta in ("receita_liquida", "contas_a_receber", "ativo_circulante", "ativo_total"):
            soma(conta, g)
        soma("custo_vendas", -custo)  # o custo vem negativo do mapa
        for conta in ("fornecedores", "passivo_circulante", "passivo_total"):
            soma(conta, custo)
        for conta in ("resultado_bruto", "lucro_operacoes_continuadas", "lucro_liquido", "patrimonio_liquido"):
            soma(conta, x)
        fluxo("recebiveis", g)
        fluxo("fornecedores", custo)
    else:
        raise ValueError(f"mecânica desconhecida: {mecanica}")
    return d, ({**vn, **novos} if novos else vn)


def motivo(mecanica: str, c: Contas, c1: Contas, largo: bool, m: float) -> str | None:
    """Por que a empresa-ano não recebe a mecânica (None se recebe), julgado no maior tamanho, na ordem da ficha."""
    a1 = c1["ativo_total"]
    if a1 is None or a1 <= 0:
        return "ativo_anterior_ausente_ou_nao_positivo"
    x = MAIOR * a1
    if mecanica == "despesa":
        pc, fornecedores = c["passivo_circulante"], c["fornecedores"]
        if pc is None:
            return "passivo_circulante_ausente"
        if pc < x:
            return "passivo_circulante_abaixo_de_10"
        if largo and (fornecedores is None or fornecedores < x):
            return "fornecedores_abaixo_de_10"
        return None
    if c["receita_liquida"] is None:
        return "receita_ausente"
    if c["contas_a_receber"] is None:
        return "recebiveis_ausentes"
    if mecanica == "receita":
        return None
    if c["custo_vendas"] is None:
        return "custo_ausente"
    if c["fornecedores"] is None:
        return "fornecedores_ausentes"
    if math.isnan(m):
        return "sem_margem_mediana"
    return "margem_mediana_nao_positiva" if m <= 0 else None


MOTIVOS = {
    "despesa": ("ativo_anterior_ausente_ou_nao_positivo", "passivo_circulante_ausente",
                "passivo_circulante_abaixo_de_10", "fornecedores_abaixo_de_10"),
    "receita": ("ativo_anterior_ausente_ou_nao_positivo", "receita_ausente", "recebiveis_ausentes"),
    "margem": ("ativo_anterior_ausente_ou_nao_positivo", "receita_ausente", "recebiveis_ausentes", "custo_ausente",
               "fornecedores_ausentes", "sem_margem_mediana", "margem_mediana_nao_positiva"),
}  # fmt: skip


def margens_medianas(cd: np.ndarray, ex: np.ndarray, lucro: np.ndarray, receita: np.ndarray) -> np.ndarray:
    """m de cada empresa-ano: a mediana do lucro líquido ÷ receita (receita > 0) nas empresa-anos da mesma companhia em
    outros exercícios, com pelo menos 3; NaN sem isso."""
    lucro, receita = np.asarray(lucro, dtype=float), np.asarray(receita, dtype=float)
    ok = np.isfinite(lucro) & np.isfinite(receita) & (receita > 0)
    r = np.where(ok, lucro / np.where(ok, receita, 1.0), np.nan)
    out = np.full(len(cd), np.nan)
    for idx in pd.Series(np.arange(len(cd))).groupby(np.asarray(cd)).indices.values():
        for i in idx:
            outros = r[idx[(ex[idx] != ex[i]) & np.isfinite(r[idx])]]
            if len(outros) >= MINIMO_DE_EXERCICIOS:
                out[i] = float(np.median(outros))
    return out


def valores(c: Contas, c1: Contas, vn: Valores, t: str | None, t1: str | None, dias: int | None,
            dt_refer: str) -> dict[str, float]:  # fmt: skip
    """Os valores dos sinais de uma empresa-ano, pelas funções congeladas e do laboratório, sem cópia: o M-score, o
    TATA, o DSRI, o salto do DPO e o juro implícito por estudo.sinais; o R2a, o R2b e o R4 pelo US-EXP-006 v2."""
    s = estudo.sinais(c, c1, dt_refer)
    r4, _ = v2.r4(c, c1, vn, t, t1, dias)
    out = {k: s[k] for k in ("mscore", "TATA", "DSRI", "dpo", "juro")} | {
        "R2a": v2.r2a(c, c1),
        "R2b": v2.r2b(c, c1),
        "R4": r4,
    }
    return {k: math.nan if x is None else float(x) for k, x in out.items()}


# ---- a posição na população limpa, testada com dados sintéticos ----


@lru_cache(maxsize=None)
def _bordas(n: int) -> np.ndarray:
    """As bordas internas dos decis de n postos, como poder_alerta.decis (igual a us_exp_005.decis)."""
    out: np.ndarray = np.quantile(np.arange(1, n + 1, dtype=float), np.linspace(0, 1, 11))[1:-1]
    return out


class Populacao:
    """Os valores limpos de cada grupo (a célula ou o exercício) entre os membros (grupo ≥ 0, com valor), para pôr uma
    empresa-ano no seu grupo com só o valor dela trocado: as outras ficam como estão, e o desempate é pela posição."""

    def __init__(self, grupo: np.ndarray, valor: np.ndarray) -> None:
        self.grupo = np.asarray(grupo, dtype=np.int64)
        self.valor = np.asarray(valor, dtype=float)
        if ((self.grupo >= 0) & ~np.isfinite(self.valor)).any():
            raise ValueError("membro sem valor")
        self.ordenados: dict[int, tuple[np.ndarray, np.ndarray]] = {}
        for g in np.unique(self.grupo[self.grupo >= 0]):
            idx = np.flatnonzero(self.grupo == g)
            o = np.lexsort((idx, self.valor[idx]))
            self.ordenados[int(g)] = (self.valor[idx][o], idx[o])

    def _contagens(self, i: np.ndarray, novo: np.ndarray) -> tuple[np.ndarray, ...]:
        """Para cada empresa-ano i com o valor novo: as outras do grupo com valor menor, com valor igual e com valor
        igual e posição anterior, e o tamanho do grupo."""
        i, novo = np.asarray(i, dtype=np.int64), np.asarray(novo, dtype=float)
        gi = self.grupo[i]
        if (gi < 0).any() or not np.isfinite(novo).all():
            raise ValueError("só uma empresa-ano do grupo, com valor, é posta nele")
        menores, iguais, antes, n = (np.zeros(len(i), dtype=np.int64) for _ in range(4))
        for g in np.unique(gi):
            sel = np.flatnonzero(gi == g)
            vals, pos = self.ordenados[int(g)]
            v, quem = novo[sel], i[sel]
            velho = self.valor[quem]
            lo, hi = np.searchsorted(vals, v, "left"), np.searchsorted(vals, v, "right")
            menores[sel] = lo - (velho < v)
            iguais[sel] = hi - lo - (velho == v)
            for k in np.flatnonzero(hi > lo):  # empates: as de posição anterior (a própria não conta)
                antes[sel[k]] = np.searchsorted(pos[lo[k] : hi[k]], quem[k], "left")
            n[sel] = len(vals)
        return menores, iguais, antes, n

    def decil(self, i: np.ndarray, novo: np.ndarray) -> np.ndarray:
        """O decil (0 a 9) pelo posto, com desempate pela posição, como us_exp_005.decis e
        us_exp_006_v2.decis_na_celula."""
        menores, _, antes, n = self._contagens(i, novo)
        posto = menores + antes + 1
        out = np.empty(len(posto), dtype=np.int64)
        for k in np.unique(n):
            sel = n == k
            out[sel] = np.clip(np.searchsorted(_bordas(int(k)), posto[sel], side="left"), 0, 9)
        return out

    def percentil(self, i: np.ndarray, novo: np.ndarray) -> np.ndarray:
        """O percentil (0 a 100) pelo posto médio, como us_exp_005.percentis."""
        menores, iguais, _, n = self._contagens(i, novo)
        out: np.ndarray = (menores + (iguais + 2) / 2) / n * 100
        return out


def codigos(rotulos: np.ndarray) -> np.ndarray:
    """Um código inteiro por rótulo de célula (−1 sem célula), como us_exp_006_v2._por_celula."""
    mapa_ = {k: i for i, k in enumerate(sorted({c for c in rotulos if c}))}
    return np.array([mapa_[c] if c else -1 for c in rotulos], dtype=np.int64)


def alertas_do_v1(
    v: Mapping[str, np.ndarray], ex: np.ndarray, limite_dpo: Mapping[int, float]
) -> dict[str, np.ndarray]:
    """As três partes do v1 e o alerta dele, com os limites fixos: M > −1,78, o salto do DPO ≥ o percentil 90 limpo do
    exercício e o juro implícito > 10 p.p. acima da taxa média; sem valor, sem alerta (sinais_amostra.alertas)."""
    lim = np.array([limite_dpo.get(int(e), np.nan) for e in ex], dtype=float)
    out = {
        "mscore": np.nan_to_num(v["mscore"], nan=-np.inf) > CORTE_M,
        "dpo": np.isfinite(v["dpo"]) & (np.nan_to_num(v["dpo"], nan=-np.inf) >= lim),
        "juro": np.nan_to_num(v["juro"], nan=-np.inf) > SPREAD_PP,
    }
    out["v1"] = out["mscore"] | out["dpo"] | out["juro"]
    return out


@dataclass
class Limpo:
    """A população limpa (o universo, na ordem dele): os valores, os grupos e os alertas de cada sinal."""

    ex: np.ndarray
    valores: dict[str, np.ndarray]
    limite_dpo: dict[int, float]
    componentes: dict[str, Populacao]
    c1: np.ndarray
    pop_c1: Populacao
    rastro: dict[str, Populacao]
    alertas: dict[str, np.ndarray]


def limpo(s: pd.DataFrame, vals: Mapping[str, np.ndarray], limite_dpo: Mapping[int, float]) -> Limpo:
    """Os alertas limpos: os do v1 pelos limites, o decil superior da C1 no exercício (us_exp_008.c1 e
    us_exp_005.decis) e o do R2a, do R2b e do R4 em exercício × setor (us_exp_006_v2.celulas e decis_na_celula)."""
    ex, cd = s.exercicio.to_numpy(int), s.cd_cvm.to_numpy(int)
    v = {k: np.asarray(vals[k], dtype=float) for k in VALORES}
    alertas = alertas_do_v1(v, ex, limite_dpo)
    componentes = {k: Populacao(np.where(np.isfinite(v[k]), ex, -1), np.nan_to_num(v[k])) for k in COMPONENTES_DA_C1}
    c1 = e8.c1(s.assign(**{k: v[k] for k in COMPONENTES_DA_C1}))
    alertas["C1"] = e5.decis(s.assign(c1=c1), "c1") == 9
    setores = s.sic.map(v2.setor).to_numpy(object)
    rastro = {}
    for k in DO_RASTRO:
        cel = v2.celulas(ex, setores, cd, np.isfinite(v[k]))
        rastro[k] = Populacao(codigos(cel), np.nan_to_num(v[k]))
        alertas[k] = v2.decis_na_celula(cel, v[k]) == 9
    pop_c1 = Populacao(np.where(np.isfinite(c1), ex, -1), np.nan_to_num(c1))
    return Limpo(ex, v, dict(limite_dpo), componentes, c1, pop_c1, rastro, alertas)


def posiciona(lp: Limpo, i: np.ndarray, novos: Mapping[str, np.ndarray]) -> tuple[dict[str, np.ndarray], np.ndarray]:
    """Os alertas das empresa-anos i com os valores novos, cada uma sozinha na população limpa, e o percentil novo da
    C1. Um sinal sem valor antes ou depois fica sem alerta aqui (e fora da medida, por `medidas_validas`)."""
    i = np.asarray(i, dtype=np.int64)
    v = {k: np.asarray(novos[k], dtype=float) for k in VALORES}
    out = alertas_do_v1(v, lp.ex[i], lp.limite_dpo)
    pct = []
    for k in COMPONENTES_DA_C1:
        p = np.full(len(i), np.nan)
        ok = np.isfinite(v[k]) & np.isfinite(lp.valores[k][i])
        p[ok] = lp.componentes[k].percentil(i[ok], v[k][ok])
        pct.append(p)
    c1 = np.fmax.reduce(np.vstack(pct), axis=0)
    ok = np.isfinite(c1) & np.isfinite(lp.c1[i])
    out["C1"] = np.zeros(len(i), dtype=bool)
    out["C1"][ok] = lp.pop_c1.decil(i[ok], c1[ok]) == 9
    for k in DO_RASTRO:
        ok = np.isfinite(v[k]) & np.isfinite(lp.valores[k][i])
        out[k] = np.zeros(len(i), dtype=bool)
        out[k][ok] = lp.rastro[k].decil(i[ok], v[k][ok]) == 9
    return out, c1


def medidas_validas(antes: Mapping[str, np.ndarray], depois: Mapping[str, np.ndarray],
                    c1_antes: np.ndarray) -> tuple[dict[str, np.ndarray], dict[str, np.ndarray]]:  # fmt: skip
    """Para cada sinal: as empresa-anos medidas (o sinal calculável antes e, nos compostos, cada parte com a mesma
    calculabilidade depois) e as calculáveis antes (para contar as que saem da medida depois)."""
    tem_a = {k: np.isfinite(antes[k]) for k in VALORES}
    tem_d = {k: np.isfinite(depois[k]) for k in VALORES}
    igual = {k: tem_a[k] == tem_d[k] for k in VALORES}
    n = len(c1_antes)
    calculavel = {"v1": np.ones(n, dtype=bool), "C1": np.isfinite(c1_antes)}
    medida = {
        "v1": np.logical_and.reduce([igual[k] for k in PARTES_DO_V1]),
        "C1": calculavel["C1"] & np.logical_and.reduce([igual[k] for k in COMPONENTES_DA_C1]),
    }
    for k in (*PARTES_DO_V1, *DO_RASTRO):
        calculavel[k] = tem_a[k]
        medida[k] = tem_a[k] & tem_d[k]
    return medida, calculavel


# ---- as medidas e o bootstrap por companhia ----


def bootstrap(cd: np.ndarray, d: np.ndarray, reamostragens: int, semente: int) -> np.ndarray:
    """A diferença média num bootstrap por companhia, com o sorteio de secundaria.bootstrap_por_companhia (as
    companhias em ordem, sorteadas com reposição, cada uma com todas as suas empresa-anos, a mesma semente a cada
    medida); a média de cada reamostragem pelas somas por companhia, que dão o mesmo número."""
    codigos_, inv = np.unique(np.asarray(cd).astype(np.int64), return_inverse=True)
    soma = np.bincount(inv, weights=np.asarray(d, dtype=float))
    n = np.bincount(inv).astype(float)
    rng = np.random.default_rng(semente)
    k = len(codigos_)
    out = np.empty(reamostragens)
    for b in range(reamostragens):
        sorteio = rng.integers(0, k, size=k)
        out[b] = soma[sorteio].sum() / n[sorteio].sum()
    return out


def leitura(intervalo: Sequence[float]) -> str:
    """A leitura escrita antes (ficha): sensível acima de zero, na direção contrária abaixo, senão sem diferença."""
    if intervalo[0] > 0:
        return "sensivel"
    return "na_direcao_contraria" if intervalo[1] < 0 else "sem_diferenca_distinguivel"


def mede(antes: np.ndarray, depois: np.ndarray, cd: np.ndarray, reamostragens: int, semente: int) -> dict[str, Any]:
    """A taxa de alerta antes e depois nas mesmas empresa-anos, a diferença com o erro do bootstrap por companhia e o
    intervalo diferença ± 1,96 × erro, e as frações que entram e que saem do alerta."""
    antes, depois = np.asarray(antes, dtype=bool), np.asarray(depois, dtype=bool)
    ta, td = float(antes.mean()), float(depois.mean())
    dif = td - ta
    erro = float(np.std(bootstrap(cd, depois.astype(float) - antes.astype(float), reamostragens, semente), ddof=1))
    intervalo = [dif - Z_95 * erro, dif + Z_95 * erro]
    fora, dentro = int((~antes).sum()), int(antes.sum())
    return {
        "empresa_anos": len(antes),
        "companhias": int(len(np.unique(cd))),
        "taxa_antes": ta,
        "taxa_depois": td,
        "diferenca": dif,
        "erro": erro,
        "intervalo_95": intervalo,
        "largura_do_intervalo": 2 * Z_95 * erro,
        "entram": float((~antes & depois).sum() / fora) if fora else None,
        "saem": float((antes & ~depois).sum() / dentro) if dentro else None,
        "leitura": leitura(intervalo),
    }


def conta(n: int | np.integer) -> int | str:
    """A contagem publicada: de 1 a 4 aparece como "menos de 5"; o zero fica 0."""
    return int(n) if n == 0 or n >= MINIMO else MENOS_DE_5


def _quantis(x: np.ndarray, qs: Mapping[str, float]) -> dict[str, float | None]:
    x = x[np.isfinite(x)]
    return {k: (float(np.quantile(x, q)) if len(x) else None) for k, q in qs.items()}


def _tabela(celulas: list[dict[str, Any]]) -> dict[str, Any]:
    """Uma tabela publicada: as células com menos de 5 companhias saem e são contadas."""
    boas = [c for c in celulas if c["companhias"] >= MINIMO]
    return {"celulas": boas, "celulas_em_outros": 0, "celulas_suprimidas": len(celulas) - len(boas)}


# ---- a conferência antes de medir ----


def _iguais(a: np.ndarray, b: np.ndarray, rtol: float = TOLERANCIA) -> np.ndarray:
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    out: np.ndarray = (np.isnan(a) & np.isnan(b)) | np.isclose(a, b, rtol=rtol, atol=rtol)
    return out


def confere_universo(s: pd.DataFrame, registrado: Mapping[str, Any]) -> list[str]:
    """O universo (empresa-anos e companhias) e a taxa de alerta do v1 de cada exercício contra o resultado registrado,
    sem ler o desfecho."""
    med = registrado["medidas"]
    out = []
    if (len(s), int(s.cd_cvm.nunique())) != (med["empresa_anos"], med["companhias"]):
        out.append(f"universo {len(s)} / {s.cd_cvm.nunique()} contra {med['empresa_anos']} / {med['companhias']}")
    for ano, g in s.groupby("exercicio"):
        reg = registrado["por_exercicio"][str(int(ano))]
        if len(g) != reg["avaliadas_v1"] or not math.isclose(
            float(g.em_alerta.mean()), reg["taxa_de_alerta_v1"], rel_tol=TOLERANCIA, abs_tol=1e-15
        ):
            out.append(f"a taxa de alerta do v1 de {int(ano)} difere da registrada")
    return out


def limites_do_dpo(t: pd.DataFrame) -> dict[int, float]:
    """O percentil 90 do salto do DPO de cada exercício entre as não financeiras, pela função congelada."""
    out = {}
    for ano, g in t[t.amostra == NF].groupby("exercicio"):
        limite = sinais_amostra.decil_superior(g.dpo.astype(float))[1]
        if limite is not None:
            out[int(ano)] = limite
    return out


def confere_limpo(s: pd.DataFrame, lp: Limpo, inter6: pd.DataFrame) -> list[str]:
    """Os valores e os alertas limpos refeitos: os do v1 contra a tabela do estudo dos EUA, o R2a, o R2b e o R4 contra a
    tabela intermediária do US-EXP-006 v2 (pela linha da tabela) e a C1 contra us_exp_008.c1 na tabela."""
    out = []
    for k in ("mscore", "TATA", "DSRI", "dpo", "juro"):
        if not (dif := ~_iguais(lp.valores[k], s[k].to_numpy(float))).any():
            continue
        out.append(f"o {k} refeito difere do da tabela em {int(dif.sum())} empresa-anos")
    alertas_da_tabela = {"mscore": "alerta_mscore", "dpo": "alerta_dpo", "juro": "alerta_juro", "v1": "em_alerta"}
    for parte, col in alertas_da_tabela.items():
        if (lp.alertas[parte] != s[col].to_numpy(bool)).any():
            out.append(f"o alerta {parte} refeito difere do da tabela")
    i6 = inter6.set_index("linha")
    ex, cd = s.exercicio.to_numpy(int), s.cd_cvm.to_numpy(int)
    setores = s.sic.map(v2.setor).to_numpy(object)
    for k in DO_RASTRO:
        registrado = i6.loc[s.linha.to_numpy(), k].to_numpy(float)
        if (dif := ~_iguais(lp.valores[k], registrado)).any():
            out.append(f"o {k} refeito difere do da tabela intermediária do US-EXP-006 v2 em {int(dif.sum())}")
        alerta = v2.decis_na_celula(v2.celulas(ex, setores, cd, np.isfinite(registrado)), registrado) == 9
        if (alerta != lp.alertas[k]).any():
            out.append(f"o alerta do {k} refeito difere do da tabela intermediária do US-EXP-006 v2")
    c1_tabela = e8.c1(s)
    if not _iguais(lp.c1, c1_tabela).all():
        out.append("a C1 refeita difere da de us_exp_008.c1 na tabela")
    if ((e5.decis(s.assign(c1=c1_tabela), "c1") == 9) != lp.alertas["C1"]).any():
        out.append("o decil superior da C1 refeita difere do da tabela")
    return out


def confere_zero(lp: Limpo, i: np.ndarray, novos: Mapping[str, np.ndarray], mecanica: str) -> list[str]:
    """A injeção de 0% reproduz cada valor, cada alerta e o percentil da C1 da execução limpa."""
    out = []
    for k in VALORES:
        if (dif := ~_iguais(novos[k], lp.valores[k][i])).any():
            out.append(f"{mecanica} a 0%: o {k} difere do limpo em {int(dif.sum())} empresa-anos")
    alertas, c1 = posiciona(lp, i, novos)
    for k in SINAIS:
        if (dif := alertas[k] != lp.alertas[k][i]).any():
            out.append(f"{mecanica} a 0%: o alerta {k} difere do limpo em {int(dif.sum())} empresa-anos")
    if not _iguais(c1, lp.c1[i], rtol=0.0).all():
        out.append(f"{mecanica} a 0%: o percentil da C1 difere do limpo")
    return out


def confere_controle(
    lp: Limpo, i: np.ndarray, novos: Mapping[str, np.ndarray], largo: np.ndarray, mecanica: str, tamanho: float
) -> tuple[list[str], list[dict[str, Any]]]:
    """Os controles negativos exatos da mecânica num tamanho: os alertas iguais em todas as empresa-anos (diferença
    zero) e os valores iguais, a menos do arredondamento; devolve os problemas e o registro de cada controle."""
    alertas, _ = posiciona(lp, i, novos)
    problemas, feitos = [], []
    for mec, sinal, onde in CONTROLES_EXATOS:
        if mec != mecanica:
            continue
        sel = ~largo if onde == "tag_estreita" else np.ones(len(i), dtype=bool)
        a, b = np.asarray(novos[sinal])[sel], lp.valores[sinal][i][sel]
        ok = np.isfinite(a) & np.isfinite(b)
        desvio = float(np.max(np.abs(a[ok] - b[ok]) / np.maximum(np.abs(b[ok]), 1.0))) if ok.any() else 0.0
        mudam = int((alertas[sinal][sel] != lp.alertas[sinal][i][sel]).sum())
        valores_ok = bool(_iguais(a, b, rtol=TOLERANCIA_DO_CONTROLE).all())
        if mudam or not valores_ok:
            problemas.append(f"controle negativo falhou: {sinal} na {mecanica} a {tamanho:.0%} ({mudam} alertas mudam)")
        feitos.append(
            {
                "mecanica": mecanica,
                "tamanho": tamanho,
                "sinal": sinal,
                "onde": onde,
                "empresa_anos": int(sel.sum()),
                "alertas_que_mudam": mudam,
                "maior_desvio_relativo": desvio,
            }
        )
    return problemas, feitos


# ---- a execução ----


@dataclass
class EmpresaAno:
    c: dict[str, float | None]
    c1: dict[str, float | None]
    vn: Valores
    t: str | None
    t1: str | None
    dias: int | None
    dt_refer: str
    largo: bool


def empresa_anos(s: pd.DataFrame, v_mapa: Mapping[str, Valores], v_novo: Mapping[str, Valores]) -> list[EmpresaAno]:
    """As contas de t e de t−1 de cada empresa-ano do universo (mapa congelado), as tags novas e a marca da tag larga de
    fornecedores em t, como em us_exp_006_v2.calcula."""
    out = []
    for r in s.itertuples(index=False):
        vm = v_mapa.get(r.versao, {})
        t, t1 = eua_03._data(r.periodo), eua_03._data(r.data_anterior)
        c, _, marcas = mapa.contas(vm, t)
        dias = None if t is None or t1 is None else (v1._dia(t) - v1._dia(t1)).days
        out.append(EmpresaAno(c, mapa.contas(vm, t1)[0], v_novo.get(r.versao, {}), t, t1, dias, str(r.dt_refer),
                              mapa.MARCA_FORNECEDORES in marcas))  # fmt: skip
    return out


def injetadas(
    eas: Sequence[EmpresaAno], mecanica: str, i: np.ndarray, tamanho: float, m: np.ndarray
) -> dict[str, np.ndarray]:
    """Os valores dos sinais das empresa-anos i com a injeção de um tamanho (cada uma sozinha)."""
    linhas = []
    for k in i:
        e = eas[k]
        a1 = e.c1["ativo_total"]
        x = tamanho * (a1 if a1 is not None else math.nan)
        c, vn = injeta(mecanica, e.c, e.vn, e.t, x, x / m[k] if mecanica == "margem" else None, e.largo)
        linhas.append(valores(c, e.c1, vn, e.t, e.t1, e.dias, e.dt_refer))
    d = pd.DataFrame(linhas, columns=list(VALORES))
    return {k: d[k].to_numpy(float) for k in VALORES}


def _por_mecanica(motivos: np.ndarray, s: pd.DataFrame, mecanica: str) -> dict[str, Any]:
    ok = motivos == ""
    por_ano = [
        {"exercicio": int(a), "companhias": int(g.cd_cvm[ok[g.index]].nunique()), "elegiveis": int(ok[g.index].sum()),
         "nao_elegiveis": {m: conta((motivos[g.index] == m).sum()) for m in MOTIVOS[mecanica]}}
        for a, g in s.groupby("exercicio")
    ]  # fmt: skip
    return {
        "empresa_anos": int(ok.sum()),
        "companhias": int(s.cd_cvm[ok].nunique()),
        "nao_elegiveis": {m: conta((motivos == m).sum()) for m in MOTIVOS[mecanica]},
        "por_exercicio": _tabela(por_ano),
    }


def _celula(base: Mapping[str, Any], m: Mapping[str, Any]) -> dict[str, Any]:
    c = {**base, **m}
    c["marcado"] = (base["mecanica"], base["sinal"]) in SO_PELO_DENOMINADOR and m["leitura"] == "sensivel"
    return c


def mede_tudo(
    s: pd.DataFrame,
    lp: Limpo,
    elegiveis: Mapping[str, np.ndarray],
    depois: Mapping[tuple[str, float], Mapping[str, np.ndarray]],
    g_da_margem: Mapping[float, np.ndarray],
    receita: np.ndarray,
    ativo_anterior: np.ndarray,
    reamostragens: int,
    semente: int,
) -> dict[str, Any]:
    """Todas as medidas da ficha, depois das conferências: as principais, o recorte da margem, a interseção, a
    diferença do v1 por exercício, a saída da medida, o tamanho da mudança e o de G (`g_da_margem` e
    `ativo_anterior` nas elegíveis da margem, na ordem delas; `receita` no universo)."""
    cd, ex = s.cd_cvm.to_numpy(int), s.exercicio.to_numpy(int)
    validas: dict[tuple[str, float], dict[str, np.ndarray]] = {}
    alertas_depois: dict[tuple[str, float], dict[str, np.ndarray]] = {}
    c1_depois: dict[tuple[str, float], np.ndarray] = {}
    saem: dict[str, dict[str, Any]] = {}
    for mec in MECANICAS:
        i = elegiveis[mec]
        antes = {k: lp.valores[k][i] for k in VALORES}
        saem[mec] = {}
        for p in TAMANHOS:
            validas[mec, p], calculavel = medidas_validas(antes, depois[mec, p], lp.c1[i])
            alertas_depois[mec, p], c1_depois[mec, p] = posiciona(lp, i, depois[mec, p])
            for k in SINAIS:
                q = saem[mec].setdefault(k, {"nao_calculavel_antes": conta((~calculavel[k]).sum()), "saem_depois": {}})
                q["saem_depois"][f"{p:.2f}"] = conta((calculavel[k] & ~validas[mec, p][k]).sum())

    def celulas(onde: Mapping[str, np.ndarray], mecs: Sequence[str], tamanhos: Sequence[float]) -> list[dict[str, Any]]:
        out = []
        for mec in mecs:
            i = elegiveis[mec]
            for p in tamanhos:
                for k in SINAIS:
                    sel = validas[mec, p][k] & onde[mec]
                    if not sel.any():
                        continue
                    m = mede(lp.alertas[k][i][sel], alertas_depois[mec, p][k][sel], cd[i][sel], reamostragens, semente)
                    out.append(_celula({"mecanica": mec, "tamanho": p, "sinal": k}, m))
        return out

    todas = {mec: np.ones(len(elegiveis[mec]), dtype=bool) for mec in MECANICAS}
    principais = celulas(todas, MECANICAS, TAMANHOS)
    print(f"{ID}: medidas principais prontas")
    im = elegiveis["margem"]
    recorte_cel, contagem = [], []
    for p in TAMANHOS:
        no_recorte = g_da_margem[p] <= receita[im]
        recorte_cel += [{**c, "recorte": True} for c in celulas({"margem": no_recorte}, ["margem"], [p])]
        for a in np.unique(ex[im]):
            na = ex[im] == a
            contagem.append(
                {
                    "exercicio": int(a),
                    "tamanho": p,
                    "companhias": int(len(np.unique(cd[im][na & no_recorte]))),
                    "elegiveis": int(na.sum()),
                    "no_recorte": int((na & no_recorte).sum()),
                }
            )
    print(f"{ID}: recorte da margem pronto")
    comuns = np.intersect1d(np.intersect1d(elegiveis["despesa"], elegiveis["receita"]), elegiveis["margem"])
    inter = []
    for p in TAMANHOS:
        for k in SINAIS:
            em_todas = np.ones(len(comuns), dtype=bool)
            for mec in MECANICAS:
                pos = np.searchsorted(elegiveis[mec], comuns)
                em_todas &= validas[mec, p][k][pos]
            for mec in MECANICAS:
                i = elegiveis[mec]
                pos = np.searchsorted(i, comuns[em_todas])
                if not len(pos):
                    continue
                m = mede(lp.alertas[k][i][pos], alertas_depois[mec, p][k][pos], cd[i][pos], reamostragens, semente)
                inter.append(_celula({"mecanica": mec, "tamanho": p, "sinal": k}, m))
    print(f"{ID}: interseção pronta")
    por_ano, extremos = [], {}
    for mec in MECANICAS:
        i = elegiveis[mec]
        for p in TAMANHOS:
            sel = validas[mec, p]["v1"]
            difs = []
            for a in np.unique(ex[i][sel]):
                na = sel & (ex[i] == a)
                d = float(alertas_depois[mec, p]["v1"][na].mean() - lp.alertas["v1"][i][na].mean())
                comp = int(len(np.unique(cd[i][na])))
                por_ano.append({"mecanica": mec, "tamanho": p, "exercicio": int(a), "companhias": comp,
                                "empresa_anos": int(na.sum()), "diferenca": d})  # fmt: skip
                if comp >= MINIMO:
                    difs.append((d, int(a)))
            if difs:
                (dmin, amin), (dmax, amax) = min(difs), max(difs)
                extremos[f"{mec}_{p:.2f}"] = {"menor": {"exercicio": amin, "diferenca": dmin},
                                              "maior": {"exercicio": amax, "diferenca": dmax}}  # fmt: skip
    mudanca = []
    for mec in MECANICAS:
        i = elegiveis[mec]
        for p in TAMANHOS:
            for k in MUDANCAS:
                sel = validas[mec, p][k]
                if k == "C1":
                    d = c1_depois[mec, p][sel] - lp.c1[i][sel]
                else:
                    d = np.asarray(depois[mec, p][k])[sel] - lp.valores[k][i][sel]
                mudanca.append({"mecanica": mec, "tamanho": p, "valor": k, "empresa_anos": int(sel.sum()),
                                "companhias": int(len(np.unique(cd[i][sel]))),
                                **_quantis(d, {"mediana": 0.5, "p10": 0.1, "p90": 0.9})})  # fmt: skip
    tamanho_g = []
    rec = receita[im]
    for p in TAMANHOS:
        g = g_da_margem[p]
        por_receita = np.where(np.isfinite(rec) & (rec > 0), g / np.where(rec > 0, rec, 1.0), np.nan)
        tamanho_g.append({"tamanho": p, "empresa_anos": len(im), "companhias": int(len(np.unique(cd[im]))),
                          **{f"g_sobre_ativo_{k}": v for k, v in _quantis(g / ativo_anterior, Q_G).items()},
                          **{f"g_sobre_receita_{k}": v for k, v in _quantis(por_receita, Q_G).items()}})  # fmt: skip
    return {
        "medidas": _tabela(principais),
        "recorte_da_margem": {"medidas": _tabela(recorte_cel), "contagem": _tabela(contagem)},
        "intersecao": {"empresa_anos": len(comuns), "companhias": int(len(np.unique(cd[comuns]))),
                       "medidas": _tabela(inter)},  # fmt: skip
        "v1_por_exercicio": {"por_exercicio": _tabela(por_ano), "extremos": extremos},
        "fora_da_medida": saem,
        "tamanho_da_mudanca": _tabela(mudanca),
        "tamanho_de_g": _tabela(tamanho_g),
    }


Q_G = {"mediana": 0.5, "p90": 0.9, "p99": 0.99}


def rodar(caminho_ficha: Path) -> int:
    ficha = registro.le(caminho_ficha)
    r, semente = int(ficha["reamostragens"]), int(ficha["semente"])
    inicio = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    origem = procedencia.arquivo("tabela_eua")
    t = reserva.le_tabela(COLUNAS, usa_desfecho=False, caminho=origem.caminho)
    s = e8.no_universo(t.assign(positiva=False))  # o universo sem o desfecho, como no US-EXP-008
    registrado = json.loads(REGISTRADO.read_text(encoding="utf-8"))
    if problemas := confere_universo(s, registrado):
        print(f"{ID}: o universo ou a taxa do v1 não batem com o resultado registrado; nada é medido: {problemas}")
        return 1
    inter6, sha6 = reserva.le_intermediario(v2.INTERMEDIARIA)
    nf = t[t.amostra == NF]
    num = reserva.le_tags(TAGS, entregas=set(nf.versao.dropna()))
    print(f"{ID}: 10-K lidos")
    eas = empresa_anos(s, mapa.valores_do_mapa(num), eua_03.valores_das_tags(num, v2.NOVAS))
    del num
    vals = pd.DataFrame([valores(e.c, e.c1, e.vn, e.t, e.t1, e.dias, e.dt_refer) for e in eas], columns=list(VALORES))
    lp = limpo(s, {k: vals[k].to_numpy(float) for k in VALORES}, limites_do_dpo(t))
    if problemas := confere_limpo(s, lp, inter6):
        print(f"{ID}: a execução limpa não reproduz o registrado; nada é medido: {problemas}")
        return 1
    print(f"{ID}: universo, taxa do v1 por exercício, sinais limpos, R2a/R2b/R4 do US-EXP-006 v2 e C1 conferidos")
    cd, ex = s.cd_cvm.to_numpy(int), s.exercicio.to_numpy(int)
    m = margens_medianas(cd, ex, np.array([e.c["lucro_liquido"] if e.c["lucro_liquido"] is not None else np.nan
                                           for e in eas]),
                         np.array([e.c["receita_liquida"] if e.c["receita_liquida"] is not None else np.nan
                                   for e in eas]))  # fmt: skip
    motivos = {mec: np.array([motivo(mec, e.c, e.c1, e.largo, m[k]) or "" for k, e in enumerate(eas)], dtype=object)
               for mec in MECANICAS}  # fmt: skip
    elegiveis = {mec: np.flatnonzero(motivos[mec] == "") for mec in MECANICAS}
    largo = np.array([e.largo for e in eas])
    problemas, controles, depois = [], [], {}
    for mec in MECANICAS:
        i = elegiveis[mec]
        problemas += confere_zero(lp, i, injetadas(eas, mec, i, ZERO, m), mec)
        for p in TAMANHOS:
            depois[mec, p] = injetadas(eas, mec, i, p, m)
            prob, feitos = confere_controle(lp, i, depois[mec, p], largo[i], mec, p)
            problemas += prob
            controles += feitos
        print(f"{ID}: {mec} injetada")
    if problemas:
        print(f"{ID}: uma conferência ou um controle negativo falhou; nada é medido: {problemas}")
        return 1
    print(f"{ID}: a injeção de 0% e os controles negativos exatos conferidos; medindo")
    receita = np.array([e.c["receita_liquida"] if e.c["receita_liquida"] is not None else np.nan for e in eas])
    a1 = np.array([e.c1["ativo_total"] if e.c1["ativo_total"] is not None else np.nan for e in eas])
    im = elegiveis["margem"]
    g_da_margem = {p: p * a1[im] / m[im] for p in TAMANHOS}
    resultado: dict[str, Any] = {
        "id": ID,
        "versao_da_ficha": VERSAO,
        "rotulo": ficha["rotulo"],
        "usa_desfecho": False,
        "exercicios": [int(ex.min()), int(ex.max())],
        "universo": {"empresa_anos": len(s), "companhias": int(s.cd_cvm.nunique())},
        "conferencias": {
            "universo_e_taxa_do_v1": "bate",
            "execucao_limpa": "bate",
            "injecao_de_zero": {mec: int(len(elegiveis[mec])) for mec in MECANICAS},
            "controles_negativos": controles,
        },
        "elegibilidade": {mec: _por_mecanica(motivos[mec], s, mec) for mec in MECANICAS},
        **mede_tudo(s, lp, elegiveis, depois, g_da_margem, receita, a1[im], r, semente),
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
    intermediaria = pd.DataFrame(
        {
            "linha": s.linha.to_numpy(),
            "exercicio": ex,
            **{k: lp.valores[k] for k in VALORES},
            "c1": lp.c1,
            "m": m,
            **{f"motivo_{mec}": motivos[mec] for mec in MECANICAS},
        }
    )
    saida.grava_intermediario(intermediaria, INTERMEDIARIA)
    destino = saida.grava(resultado, registro.resultado_de(ficha))
    gera_documentos(relatorio_curto=False)
    print(f"{ID}: resultado gravado em {destino.relative_to(RAIZ)}")
    return 0


# ---- os documentos gerados do resultado (PT e EN) ----


def documento(res: Mapping[str, Any], lang: str) -> str:
    from chiocca.laboratorio.eua import us_exp_010_textos as textos

    return textos.documento(res, lang)


def relatorio(res: Mapping[str, Any], lang: str) -> str:
    """O relatório curto, escrito depois do resultado (`us_exp_010_textos.TEXTO_DO_RELATORIO`), com os números do JSON;
    as afirmações que não são só números são conferidas no resultado (`premissas_da_leitura`)."""
    from chiocca.laboratorio.eua import us_exp_010_textos as textos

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
