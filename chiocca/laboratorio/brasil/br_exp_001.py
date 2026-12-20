"""BR-EXP-001: a injeção sintética de manipulação conhecida no Brasil (ficha docs/laboratorio/brasil/BR-EXP-001-v1.json,
aprovada por Roberto em 14/12/2026 com dois ajustes). Exploratório, não registrado; não usa o desfecho nem o gabarito,
não abre as listas lacradas do estudo 2 e não lê nada de 2024 em diante.

Cada empresa-ano não financeira avaliada pelo v1 de 2010 a 2023 e elegível para a mecânica recebe, sozinha, só no
exercício t, uma despesa omitida pelo passivo circulante, uma receita fictícia pelos recebíveis ou uma receita fictícia
com o custo dela, que vai para fornecedores pela proporção da própria companhia (a margem), de 1%, 2%, 5% e 10% do ativo
total em t−1 (`injeta`). Os sinais são refeitos pelas funções congeladas do v1, sem mudar nenhuma linha delas
(`mscore.calcula`, `dpo.variacao`, `juro_implicito.juro` e `juro_implicito.spread_pp` com `cdi.medio`, sobre as leituras
de `variaveis.le_ordem`), e os alertas, pelos limites da população limpa (`sinais_amostra.alertas`).

A base só é lida pela reserva do Brasil (`reserva_br`, com o lacre do produto: exercícios até 2023, versões entregues
até 31/12/2024). Antes de medir: os SHA-256 das entradas da ficha, com as trocas da emenda de 15/12/2026
(`ficha_br.entradas_vigentes`); a execução limpa, pelas funções congeladas (`sinais_amostra.sinais_nao_financeira` e
`sinais_amostra.alertas`), contra o resultado registrado do estudo 1 (docs/resultados_numeros.json, taxa.nf, por
exercício) e, pela emenda, contra o resultado do estudo 1 empresa-ano por empresa-ano
(`resultados/sinais_empresa_ano.csv`, lido pela reserva; sem ele, nada roda; pela emenda 2 de 15/12/2026, o regerado
pela conferência de reprodução do estudo 1, com o SHA-256 da emenda, conferido antes de tudo), em cada sinal e em cada
alerta; os
sinais refeitos por este módulo contra os da execução limpa; a injeção de 0%, que tem de reproduzir cada sinal e cada
alerta; e os controles negativos exatos. Se algum não bater, nada é medido. Pela emenda, na margem, quando a variação
do salto do DPO depois da injeção fica abaixo de 1e-9 dia, vale o valor limpo, também no alerta
(`com_a_emenda_do_dpo`); uma variação maior faz o controle negativo falhar.

Uso: python -m chiocca.laboratorio.brasil BR-EXP-001 --rodar
     python -m chiocca.laboratorio.brasil.br_exp_001 --documentos
"""

from __future__ import annotations

import json
import math
import platform
import sys
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from statistics import NormalDist
from typing import Any

import numpy as np
import pandas as pd

from chiocca import cdi, grupos, sinais_amostra, variaveis
from chiocca.base import RAIZ
from chiocca.laboratorio import ficha_br, procedencia, registro, reserva_br, saida
from chiocca.sinais import dpo, juro_implicito, mscore

ID, VERSAO = "BR-EXP-001", 1
NF = sinais_amostra.AMOSTRA_NF
MECANICAS = ("despesa", "receita", "margem")
TAMANHOS = (0.01, 0.02, 0.05, 0.10)
ZERO = 0.0  # a injeção de 0%, só para a conferência
MAIOR = max(TAMANHOS)  # a elegibilidade é julgada no maior tamanho
PARTES_DO_V1 = ("mscore", "dpo", "juro")
SINAIS = ("v1", *PARTES_DO_V1)
COMPONENTES = tuple(mscore.COEFICIENTES)  # os oito componentes do M-score
VALORES = ("mscore", *COMPONENTES, "dpo", "juro")
MINIMO_DE_EXERCICIOS = 3  # para a margem mediana da companhia
CORTE_M, SPREAD_PP = sinais_amostra.CORTE_M, sinais_amostra.SPREAD_PP
Z_95 = NormalDist().inv_cdf(0.975)
TOLERANCIA_DO_DPO_NA_MARGEM = 1e-9  # dia (ficha: igual pela proporção, a menos do arredondamento; emenda de 15/12/2026)
# Os controles negativos exatos da ficha: (mecânica, valor). O juro implícito nas três; o salto do DPO na despesa e na
# receita (e, na margem, pela proporção, com a tolerância acima); na despesa, seis dos oito componentes; o DEPI nas
# três.
CONTROLES_EXATOS = (
    *(("despesa", k) for k in ("juro", "dpo", "DSRI", "GMI", "AQI", "SGI", "DEPI", "SGAI")),
    *(("receita", k) for k in ("juro", "dpo", "DEPI")),
    *(("margem", k) for k in ("juro", "dpo", "DEPI")),
)
LEITURAS = ("sensivel", "sem_diferenca_distinguivel", "na_direcao_contraria")
# os subtotais do resultado do mapa (3.05, 3.09 e 3.11; o 3.07 não está no mapa) e o patrimônio líquido, que sobem X
RESULTADO_E_PL = ("ebit", "lucro_operacoes_continuadas", "lucro_liquido", "patrimonio_liquido")
MINIMO = saida.MINIMO_DE_COMPANHIAS
MENOS_DE_5 = "menos de 5"
REGISTRADO = RAIZ / "docs" / "resultados_numeros.json"
INTERMEDIARIA = f"{ID}-v{VERSAO}_empresa_anos.csv"
DOCUMENTOS = {
    "pt": ficha_br.RESULTADOS / f"{ID}-v{VERSAO}.md",
    "en": ficha_br.RESULTADOS_EN / f"{ID}-v{VERSAO}.md",
}
RELATORIOS = {"pt": ficha_br.RELATORIOS / f"{ID}-v{VERSAO}.md", "en": ficha_br.RELATORIOS_EN / f"{ID}-v{VERSAO}.md"}

Contas = Mapping[str, float | None]


# ---- a injeção e a elegibilidade, testadas com dados sintéticos ----


def proporcao_de_fornecedores(t: Contas) -> float | None:
    """p = fornecedores (2.01.02) ÷ |custo das vendas (3.02)| em t, como entregue; None sem as duas contas ou com custo
    zero."""
    f, c = t.get("fornecedores"), t.get("custo_vendas")
    return None if f is None or c is None or c == 0 else f / abs(c)


def injeta(mecanica: str, t: Contas, x: float, g: float | None = None) -> dict[str, float | None]:
    """Uma cópia das contas de t com a manipulação de X (e, na margem, a receita fictícia G = X ÷ m): o balanço fecha (o
    ativo total muda o mesmo que o passivo circulante mais o patrimônio líquido), o caixa e o caixa operacional não
    mudam, e uma conta ausente continua ausente. A coluna de t−1 não muda."""
    d: dict[str, float | None] = dict(t)

    def soma(conta: str, delta: float) -> None:
        if (atual := d.get(conta)) is not None:
            d[conta] = atual + delta

    if mecanica == "despesa":  # a despesa omitida sai do passivo circulante, fora de fornecedores e de empréstimos
        soma("passivo_circulante", -x)
        for conta in RESULTADO_E_PL:
            soma(conta, x)
    elif mecanica == "receita":
        for conta in ("receita_liquida", "contas_a_receber", "ativo_circulante", "ativo_total", "resultado_bruto",
                      *RESULTADO_E_PL):  # fmt: skip
            soma(conta, x)
    elif mecanica == "margem":
        p = proporcao_de_fornecedores(t)
        if g is None or p is None:
            raise ValueError("a margem precisa da receita fictícia G e da proporção de fornecedores")
        custo = g - x
        for conta in ("receita_liquida", "contas_a_receber", "ativo_circulante", "ativo_total"):
            soma(conta, g)
        c = d["custo_vendas"]
        if c is None:
            raise ValueError("a margem precisa do custo das vendas")
        d["custo_vendas"] = c - custo if c < 0 else c + custo  # sobe G − X em valor absoluto
        soma("fornecedores", p * custo)
        soma("passivo_circulante", custo)
        for conta in ("resultado_bruto", *RESULTADO_E_PL):
            soma(conta, x)
    else:
        raise ValueError(f"mecânica desconhecida: {mecanica}")
    return d


# Os saldos do balanço que a regra do universo da ficha protege: nenhum que a mecânica reduz fica negativo no maior
# tamanho (emenda 3 de 15/12/2026). O custo das vendas vem com o sinal da entrega e é conferido à parte: não troca de
# sinal. O resultado não entra: as três mecânicas só o aumentam, e ele pode ser negativo antes.
SALDOS = ("ativo_total", "ativo_circulante", "caixa_equivalentes", "aplicacoes_financeiras", "contas_a_receber",
          "estoques", "ativo_nao_circulante", "investimentos", "imobilizado", "intangivel", "passivo_circulante",
          "fornecedores", "ir_csll_a_pagar", "emprestimos_cp", "passivo_nao_circulante", "emprestimos_lp",
          "patrimonio_liquido")  # fmt: skip


def saldos_que_ficam_negativos(antes: Contas, depois: Contas) -> list[str]:
    """Os saldos que a injeção reduz e que ficam negativos, e o custo das vendas se ele troca de sinal (a regra do
    universo da ficha)."""
    out = [k for k in SALDOS
           if (a := antes.get(k)) is not None and (d := depois.get(k)) is not None and d < a and d < 0]  # fmt: skip
    c0, c1 = antes.get("custo_vendas"), depois.get("custo_vendas")
    if c0 is not None and c1 is not None and c0 * c1 < 0:
        out.append("custo_vendas")
    return out


def motivo(mecanica: str, t: Contas, t1: Contas, m: float) -> str | None:
    """Por que a empresa-ano não recebe a mecânica (None se recebe), julgado no maior tamanho: as regras da decisão
    sobre a elegibilidade, na ordem da ficha, com a da emenda 3 na margem (m < 1), e por último a regra do universo,
    depois da injeção no maior tamanho (nenhum saldo reduzido fica negativo, e o custo das vendas não troca de sinal).
    """
    if mecanica not in MECANICAS:
        raise ValueError(f"mecânica desconhecida: {mecanica}")
    a1 = t1.get("ativo_total")
    if a1 is None or a1 <= 0:
        return "ativo_anterior_ausente_ou_nao_positivo"
    x = MAIOR * a1
    g: float | None = None
    if mecanica == "despesa":
        pc = t.get("passivo_circulante")
        if pc is None:
            return "passivo_circulante_ausente"
        fora = pc - (t.get("fornecedores") or 0.0) - (t.get("emprestimos_cp") or 0.0)
        if fora < x:
            return "passivo_fora_de_fornecedores_e_emprestimos_abaixo_de_10"
    else:
        if t.get("receita_liquida") is None:
            return "receita_ausente"
        if t.get("contas_a_receber") is None:
            return "recebiveis_ausentes"
    if mecanica == "margem":
        if t.get("custo_vendas") is None or t.get("custo_vendas") == 0:
            return "custo_ausente_ou_zero"
        if t.get("fornecedores") is None:
            return "fornecedores_ausentes"
        p = proporcao_de_fornecedores(t)
        if p is None or not 0 <= p <= 1:
            return "proporcao_de_fornecedores_fora_de_0_a_1"
        if math.isnan(m):
            return "sem_margem_mediana"
        if m <= 0:
            return "margem_mediana_nao_positiva"
        if m >= 1:  # emenda 3: o custo da receita fictícia, G − X, só é positivo com m < 1
            return "margem_mediana_de_1_ou_mais"
        g = x / m
    if saldos_que_ficam_negativos(t, injeta(mecanica, t, x, g)):
        return "saldo_reduzido_ficaria_negativo"
    return None


MOTIVOS = {
    "despesa": ("ativo_anterior_ausente_ou_nao_positivo", "passivo_circulante_ausente",
                "passivo_fora_de_fornecedores_e_emprestimos_abaixo_de_10", "saldo_reduzido_ficaria_negativo"),
    "receita": ("ativo_anterior_ausente_ou_nao_positivo", "receita_ausente", "recebiveis_ausentes",
                "saldo_reduzido_ficaria_negativo"),
    "margem": ("ativo_anterior_ausente_ou_nao_positivo", "receita_ausente", "recebiveis_ausentes",
               "custo_ausente_ou_zero", "fornecedores_ausentes", "proporcao_de_fornecedores_fora_de_0_a_1",
               "sem_margem_mediana", "margem_mediana_nao_positiva", "margem_mediana_de_1_ou_mais",
               "saldo_reduzido_ficaria_negativo"),
}  # fmt: skip


def universo_da_ficha(s: pd.DataFrame) -> np.ndarray:
    """A primeira regra de elegibilidade da ficha, comum às três mecânicas: as empresa-anos não financeiras avaliadas
    pelo v1 (as financeiras e as sem receita já ficam fora da execução limpa, como no estudo 1)."""
    return np.flatnonzero(((s.amostra == NF) & s.avaliada.astype(bool)).to_numpy(bool))


def margens_medianas(cd: np.ndarray, ex: np.ndarray, lucro: np.ndarray, receita: np.ndarray) -> np.ndarray:
    """m de cada empresa-ano: a mediana do lucro líquido ÷ receita (receita > 0) nas empresa-anos da mesma companhia em
    outros exercícios do universo, com pelo menos 3; NaN sem isso (como no US-EXP-010)."""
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


def valores(t: Contas, t1: Contas, taxa_cdi: float | None) -> dict[str, float]:
    """Os valores dos sinais do v1 de uma empresa-ano, pelas funções congeladas, como em
    `sinais_amostra.sinais_nao_financeira`: o M-score e os oito componentes, o salto do DPO e o juro implícito em
    pontos percentuais acima do CDI médio do ano."""
    m = mscore.calcula(t, t1)
    out: dict[str, float | None] = {k: r.valor for k, r in m.componentes.items()}
    out["mscore"] = m.m.valor
    out["dpo"] = dpo.variacao(t, t1).valor
    j = juro_implicito.juro(t, t1)
    out["juro"] = None if j.valor is None or taxa_cdi is None else juro_implicito.spread_pp(j.valor, taxa_cdi)
    return {k: math.nan if (x := out[k]) is None else float(x) for k in VALORES}


# ---- os alertas com os limites limpos ----


def alertas_do_v1(
    v: Mapping[str, np.ndarray], ex: np.ndarray, limite_dpo: Mapping[int, float | None]
) -> dict[str, np.ndarray]:
    """As três partes do v1 e o alerta dele, com os limites fixos da população limpa (sinais_amostra.alertas): M acima
    de −1,78, o salto do DPO no percentil 90 limpo do exercício ou acima e o juro implícito acima de 10 p.p.; sem
    valor, sem alerta."""
    lim = np.array([np.nan if limite_dpo.get(int(e)) is None else limite_dpo[int(e)] for e in ex], dtype=float)
    out = {
        "mscore": np.nan_to_num(np.asarray(v["mscore"], dtype=float), nan=-np.inf) > CORTE_M,
        "dpo": np.isfinite(v["dpo"]) & (np.nan_to_num(np.asarray(v["dpo"], dtype=float), nan=-np.inf) >= lim),
        "juro": np.nan_to_num(np.asarray(v["juro"], dtype=float), nan=-np.inf) > SPREAD_PP,
    }
    out["v1"] = out["mscore"] | out["dpo"] | out["juro"]
    return out


def medidas_validas(
    antes: Mapping[str, np.ndarray], depois: Mapping[str, np.ndarray]
) -> tuple[dict[str, np.ndarray], dict[str, np.ndarray]]:
    """Para cada sinal: as empresa-anos medidas (cada parte calculável antes e depois; no v1, as três partes com a mesma
    calculabilidade antes e depois) e as calculáveis antes (para contar as que saem da medida depois)."""
    tem_a = {k: np.isfinite(antes[k]) for k in PARTES_DO_V1}
    tem_d = {k: np.isfinite(depois[k]) for k in PARTES_DO_V1}
    n = len(antes["mscore"])
    medida = {"v1": np.logical_and.reduce([tem_a[k] == tem_d[k] for k in PARTES_DO_V1])}
    calculavel = {"v1": np.ones(n, dtype=bool)}
    for k in PARTES_DO_V1:
        medida[k] = tem_a[k] & tem_d[k]
        calculavel[k] = tem_a[k]
    return medida, calculavel


# ---- as medidas e o bootstrap por companhia ----


def bootstrap(
    cd: np.ndarray, d: np.ndarray, entram: np.ndarray, fora: np.ndarray, reamostragens: int, semente: int
) -> tuple[np.ndarray, np.ndarray]:
    """A diferença média e a fração das que não estavam em alerta e entram, nas mesmas reamostragens de um bootstrap por
    companhia (as companhias em ordem, sorteadas com reposição, cada uma com todas as suas empresa-anos, como no
    US-EXP-010): cada uma pelas somas por companhia. Sem nenhuma fora do alerta na reamostragem, a fração fica NaN."""
    codigos, inv = np.unique(np.asarray(cd).astype(str), return_inverse=True)
    soma_d = np.bincount(inv, weights=np.asarray(d, dtype=float))
    soma_e = np.bincount(inv, weights=np.asarray(entram, dtype=float))
    soma_f = np.bincount(inv, weights=np.asarray(fora, dtype=float))
    n = np.bincount(inv).astype(float)
    rng = np.random.default_rng(semente)
    k = len(codigos)
    dif, fracao = np.empty(reamostragens), np.empty(reamostragens)
    for b in range(reamostragens):
        sorteio = rng.integers(0, k, size=k)
        dif[b] = soma_d[sorteio].sum() / n[sorteio].sum()
        base = soma_f[sorteio].sum()
        fracao[b] = soma_e[sorteio].sum() / base if base > 0 else np.nan
    return dif, fracao


def leitura(intervalo: Sequence[float]) -> str:
    """A leitura escrita antes (ficha): sensível acima de zero, na direção contrária abaixo, senão sem diferença."""
    if intervalo[0] > 0:
        return "sensivel"
    return "na_direcao_contraria" if intervalo[1] < 0 else "sem_diferenca_distinguivel"


def mede(antes: np.ndarray, depois: np.ndarray, cd: np.ndarray, reamostragens: int, semente: int) -> dict[str, Any]:
    """A taxa de alerta antes e depois nas mesmas empresa-anos, a diferença com o erro do bootstrap por companhia e o
    intervalo diferença ± 1,96 × erro, com a leitura; ao lado, a fração das que não estavam em alerta e entram, com o
    erro e o intervalo do mesmo bootstrap, sem leitura própria (ajuste 1 da aprovação de 14/12/2026); e a fração das que
    estavam e saem."""
    antes, depois = np.asarray(antes, dtype=bool), np.asarray(depois, dtype=bool)
    ta, td = float(antes.mean()), float(depois.mean())
    dif = td - ta
    fora = ~antes
    entram = fora & depois
    dist_dif, dist_fracao = bootstrap(cd, depois.astype(float) - antes.astype(float), entram, fora, reamostragens,
                                      semente)  # fmt: skip
    erro = float(np.std(dist_dif, ddof=1))
    intervalo = [dif - Z_95 * erro, dif + Z_95 * erro]
    n_fora, n_dentro = int(fora.sum()), int(antes.sum())
    fracao = float(entram.sum() / n_fora) if n_fora else None
    validas = dist_fracao[np.isfinite(dist_fracao)]
    erro_f = float(np.std(validas, ddof=1)) if fracao is not None and len(validas) > 1 else None
    intervalo_f = None if fracao is None or erro_f is None else [fracao - Z_95 * erro_f, fracao + Z_95 * erro_f]
    return {
        "empresa_anos": len(antes),
        "companhias": int(len(np.unique(np.asarray(cd).astype(str)))),
        "taxa_antes": ta,
        "taxa_depois": td,
        "diferenca": dif,
        "erro": erro,
        "intervalo_95": intervalo,
        "largura_do_intervalo": 2 * Z_95 * erro,
        "leitura": leitura(intervalo),
        "entram": fracao,
        "erro_de_entram": erro_f,
        "intervalo_95_de_entram": intervalo_f,
        "largura_do_intervalo_de_entram": None if erro_f is None else 2 * Z_95 * erro_f,
        "reamostragens_sem_base_de_entram": int((~np.isfinite(dist_fracao)).sum()),
        "saem": float((antes & ~depois).sum() / n_dentro) if n_dentro else None,
    }


def conta(n: int | np.integer) -> int | str:
    """A contagem publicada: de 1 a 4 aparece como "menos de 5"; o zero fica 0."""
    return int(n) if n == 0 or n >= MINIMO else MENOS_DE_5


def _quantis(x: np.ndarray, qs: Mapping[str, float]) -> dict[str, float | None]:
    x = np.asarray(x, dtype=float)
    x = x[np.isfinite(x)]
    return {k: (float(np.quantile(x, q)) if len(x) else None) for k, q in qs.items()}


def _tabela(celulas: list[dict[str, Any]]) -> dict[str, Any]:
    """Uma tabela publicada: as células com menos de 5 companhias saem e são contadas."""
    boas = [c for c in celulas if c["companhias"] >= MINIMO]
    return {"celulas": boas, "celulas_em_outros": 0, "celulas_suprimidas": len(celulas) - len(boas)}


# ---- a execução limpa, só pela reserva do Brasil ----


@dataclass
class EmpresaAno:
    """As leituras de t e t−1 de uma empresa-ano não financeira do plano não financeiro e o CDI médio do ano."""

    t: dict[str, float | None]
    t1: dict[str, float | None]
    taxa_cdi: float | None


LerContas = Callable[[int, pd.DataFrame], pd.DataFrame]


def execucao_limpa(
    meta: pd.DataFrame, ler_contas: LerContas = reserva_br.le_contas, anos: range = reserva_br.EXERCICIOS
) -> tuple[pd.DataFrame, list[EmpresaAno | None]]:
    """As não financeiras, como em `sinais_amostra.calcula`, com os sinais pela função congelada
    (`sinais_amostra.sinais_nao_financeira`), e as leituras de t e t−1 de cada uma (None fora do plano não
    financeiro). A tabela vem de `reserva_br.le_empresa_ano`, e as contas, de `reserva_br.le_contas`: nada da base é
    lido por outro caminho."""
    linhas: list[dict[str, Any]] = []
    leituras: list[EmpresaAno | None] = []
    for ano in anos:
        m = meta[meta.exercicio == ano]
        sem_receita = m.sem_receita.map(bool).astype(bool)  # como `bool(e.sem_receita)` em sinais_amostra.calcula
        nf = m[(m.status == "ok") & (m.grupo != grupos.FINANCEIRA) & ~sem_receita]
        if nf.empty:
            continue
        por_empresa = {k: g for k, g in ler_contas(ano, nf).groupby(["cd_cvm", "dt_refer"])}
        for e in nf.itertuples(index=False):
            linha: dict[str, Any] = {"exercicio": ano, "cd_cvm": e.cd_cvm, "dt_refer": e.dt_refer, "plano": e.plano,
                                     "amostra": NF}  # fmt: skip
            if e.plano == "nao_financeiro":
                c = por_empresa[(e.cd_cvm, e.dt_refer)]
                linha.update(sinais_amostra.sinais_nao_financeira(c, e.dt_refer))
                leituras.append(
                    EmpresaAno(
                        variaveis.le_ordem(c, variaveis.ULTIMO).valores,
                        variaveis.le_ordem(c, variaveis.PENULTIMO).valores,
                        cdi.medio(e.dt_refer),
                    )
                )
            else:
                for nome in VALORES:
                    linha[nome] = None
                leituras.append(None)
            linhas.append(linha)
    s = pd.DataFrame(linhas)
    for nome in VALORES:
        s[nome] = s[nome].astype(float)
    return s.assign(peso_nao_recorrente=np.nan, alavancagem=np.nan), leituras


def taxa_por_exercicio(s: pd.DataFrame) -> dict[str, dict[str, int]]:
    """As não financeiras, as avaliadas e as em alerta pelo v1 em cada exercício, como `metricas.taxa_por_ano`."""
    out = {}
    for ano, a in s[s.amostra == NF].groupby("exercicio"):
        out[str(int(ano))] = {
            "amostra": int(a.cd_cvm.nunique()),
            "avaliadas": int(a[a.avaliada.astype(bool)].cd_cvm.nunique()),
            "em_alerta": int(a[a.em_alerta.astype(bool)].cd_cvm.nunique()),
        }
    return out


def confere_estudo_1(s: pd.DataFrame, registrado: Mapping[str, Mapping[str, int]]) -> list[str]:
    """A execução limpa contra o resultado registrado do estudo 1 (taxa.nf): as não financeiras, as avaliadas e as em
    alerta pelo v1 em cada exercício (um exercício sem nenhuma conta como zero, como em `metricas.taxa_por_ano`)."""
    refeito = taxa_por_exercicio(s)
    zero = {"amostra": 0, "avaliadas": 0, "em_alerta": 0}
    out = []
    for ano in sorted(set(registrado) | set(refeito)):
        if (r := refeito.get(ano, zero)) != (g := dict(registrado.get(ano, zero))):
            out.append(f"{ano}: {r} contra o registrado {g}")
    return out


CHAVE = ["exercicio", "cd_cvm", "dt_refer"]
ALERTAS_DO_ESTUDO_1 = ("avaliada", "alerta_mscore", "alerta_dpo", "alerta_juro", "em_alerta")


def _alerta(x: pd.Series) -> np.ndarray:
    """Um alerta como texto: verdadeiro, falso ou sem alerta (não calculável)."""
    b = x.astype("boolean")
    out: np.ndarray = np.where(b.isna(), "sem", np.where(b.fillna(False), "sim", "nao"))
    return out


def confere_empresa_a_empresa(s: pd.DataFrame, estudo_1: pd.DataFrame) -> list[str]:
    """Emenda de 15/12/2026: a execução limpa contra o resultado do estudo 1 (`resultados/sinais_empresa_ano.csv`),
    empresa-ano por empresa-ano entre as não financeiras: as mesmas empresa-anos, cada sinal e componente igual
    (exatamente; não calculável com não calculável) e cada alerta igual (sim, não ou sem alerta)."""
    if faltam := sorted(set(CHAVE + ["amostra"] + list(VALORES + ALERTAS_DO_ESTUDO_1)) - set(estudo_1.columns)):
        return [f"o resultado do estudo 1 não tem as colunas {faltam}"]
    lados = []
    for t in (s, estudo_1):
        t = t[t.amostra == NF]
        lados.append(
            t.assign(exercicio=t.exercicio.astype(int), cd_cvm=t.cd_cvm.astype(str), dt_refer=t.dt_refer.astype(str))
        )
    limpa, e1 = lados
    if limpa.duplicated(CHAVE).any() or e1.duplicated(CHAVE).any():
        return ["empresa-ano repetida na execução limpa ou no estudo 1"]
    out = []
    juntos = limpa.merge(e1, on=CHAVE, how="outer", suffixes=("", "_e1"), indicator=True)
    so_limpa, so_e1 = int((juntos["_merge"] == "left_only").sum()), int((juntos["_merge"] == "right_only").sum())
    if so_limpa or so_e1:
        out.append(f"{so_limpa} empresa-anos só na execução limpa e {so_e1} só no estudo 1")
    j = juntos[juntos["_merge"] == "both"]
    for k in VALORES:
        if (dif := ~_iguais(j[k].to_numpy(float), j[f"{k}_e1"].to_numpy(float))).any():
            out.append(f"o {k} difere do estudo 1 em {int(dif.sum())} empresa-anos")
    for k in ALERTAS_DO_ESTUDO_1:
        if (dif := _alerta(j[k]) != _alerta(j[f"{k}_e1"])).any():
            out.append(f"o {k} difere do estudo 1 em {int(dif.sum())} empresa-anos")
    return out


def limites_do_dpo(limiares: pd.DataFrame) -> dict[int, float | None]:
    """O percentil 90 do salto do DPO de cada exercício entre as não financeiras, da execução limpa
    (`sinais_amostra.alertas`)."""
    q = limiares[(limiares.grupo == NF) & (limiares.sinal == "dpo")]
    return {int(r.exercicio): (None if pd.isna(r.limite_p90) else float(r.limite_p90)) for r in q.itertuples()}


def _iguais(a: np.ndarray, b: np.ndarray, atol: float = 0.0) -> np.ndarray:
    """Iguais (NaN com NaN), exatamente ou a menos de `atol`."""
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    ambos = np.isfinite(a) & np.isfinite(b)
    out: np.ndarray = (np.isnan(a) & np.isnan(b)) | (ambos & (np.abs(np.where(ambos, a - b, 0.0)) <= atol))
    return out


def confere_limpo(
    u: pd.DataFrame, refeitos: Mapping[str, np.ndarray], limite_dpo: Mapping[int, float | None]
) -> list[str]:
    """Os sinais refeitos por este módulo (`valores`, sobre as leituras sem injeção) contra os da execução limpa, e os
    alertas pelos limites contra os de `sinais_amostra.alertas`, exatamente."""
    out = []
    for k in VALORES:
        if (dif := ~_iguais(refeitos[k], u[k].to_numpy(float))).any():
            out.append(f"o {k} refeito difere do da execução limpa em {int(dif.sum())} empresa-anos")
    alertas = alertas_do_v1(refeitos, u.exercicio.to_numpy(int), limite_dpo)
    colunas = {"mscore": "alerta_mscore", "dpo": "alerta_dpo", "juro": "alerta_juro", "v1": "em_alerta"}
    for parte, col in colunas.items():
        limpo = u[col].astype("boolean").fillna(False).to_numpy(bool)
        if (dif := alertas[parte] != limpo).any():
            out.append(f"o alerta {parte} refeito difere do da execução limpa em {int(dif.sum())} empresa-anos")
    return out


def confere_zero(
    limpos: Mapping[str, np.ndarray], alertas_limpos: Mapping[str, np.ndarray], ex: np.ndarray,
    novos: Mapping[str, np.ndarray], limite_dpo: Mapping[int, float | None], mecanica: str,
) -> list[str]:  # fmt: skip
    """A injeção de 0% reproduz cada valor e cada alerta da execução limpa, exatamente."""
    out = []
    for k in VALORES:
        if (dif := ~_iguais(novos[k], limpos[k])).any():
            out.append(f"{mecanica} a 0%: o {k} difere do limpo em {int(dif.sum())} empresa-anos")
    alertas = alertas_do_v1(novos, ex, limite_dpo)
    for k in SINAIS:
        if (dif := alertas[k] != alertas_limpos[k]).any():
            out.append(f"{mecanica} a 0%: o alerta {k} difere do limpo em {int(dif.sum())} empresa-anos")
    return out


def confere_controle(
    limpos: Mapping[str, np.ndarray], alertas_limpos: Mapping[str, np.ndarray], ex: np.ndarray,
    novos: Mapping[str, np.ndarray], limite_dpo: Mapping[int, float | None], mecanica: str, tamanho: float,
) -> tuple[list[str], list[dict[str, Any]]]:  # fmt: skip
    """Os controles negativos exatos da mecânica num tamanho: os valores iguais (exatamente; na margem, o salto do DPO
    pela emenda de 15/12/2026, `com_a_emenda_do_dpo`) e, no salto do DPO e no juro, os alertas iguais em todas as
    empresa-anos (diferença zero). O maior desvio absoluto é o dos valores injetados, antes da emenda."""
    ajustados = com_a_emenda_do_dpo(mecanica, novos, limpos)
    alertas = alertas_do_v1(ajustados, ex, limite_dpo)
    problemas, feitos = [], []
    for mec, k in CONTROLES_EXATOS:
        if mec != mecanica:
            continue
        diferentes = int((~_iguais(ajustados[k], limpos[k])).sum())
        a, b = np.asarray(novos[k], dtype=float), np.asarray(limpos[k], dtype=float)
        ok = np.isfinite(a) & np.isfinite(b)
        desvio = float(np.max(np.abs(a[ok] - b[ok]))) if ok.any() else 0.0
        mudam = int((alertas[k] != alertas_limpos[k]).sum()) if k in PARTES_DO_V1 else 0
        if diferentes or mudam:
            problemas.append(f"controle negativo falhou: {k} na {mecanica} a {tamanho:.0%} ({diferentes} valores e "
                             f"{mudam} alertas mudam)")  # fmt: skip
        feitos.append({"mecanica": mecanica, "tamanho": tamanho, "valor": k, "empresa_anos": len(a),
                       "valores_que_mudam": diferentes, "alertas_que_mudam": mudam if k in PARTES_DO_V1 else None,
                       "maior_desvio_absoluto": desvio})  # fmt: skip
    return problemas, feitos


def dpo_da_margem(novo: np.ndarray, limpo: np.ndarray) -> np.ndarray:
    """Emenda de 15/12/2026: quando a variação do salto do DPO depois da injeção fica abaixo de 1e-9 dia (o
    arredondamento da proporção de fornecedores), vale o valor limpo; uma variação maior fica como está."""
    a, b = np.asarray(novo, dtype=float), np.asarray(limpo, dtype=float)
    ambos = np.isfinite(a) & np.isfinite(b)
    perto = ambos & (np.abs(np.where(ambos, a - b, 0.0)) < TOLERANCIA_DO_DPO_NA_MARGEM)
    out: np.ndarray = np.where(perto, b, a)
    return out


def com_a_emenda_do_dpo(
    mecanica: str, novos: Mapping[str, np.ndarray], limpos: Mapping[str, np.ndarray]
) -> dict[str, np.ndarray]:
    """Os valores depois da injeção com a emenda do DPO na margem (`dpo_da_margem`); nas outras mecânicas, como estão
    (lá o salto do DPO tem de ser igual, exatamente)."""
    if mecanica != "margem":
        return dict(novos)
    return {**novos, "dpo": dpo_da_margem(novos["dpo"], limpos["dpo"])}


def injetadas(
    eas: Sequence[EmpresaAno], mecanica: str, i: np.ndarray, tamanho: float, m: np.ndarray
) -> dict[str, np.ndarray]:
    """Os valores dos sinais das empresa-anos i com a injeção de um tamanho (cada uma sozinha)."""
    linhas = []
    for k in i:
        e = eas[k]
        a1 = e.t1.get("ativo_total")
        x = tamanho * (a1 if a1 is not None else math.nan)
        linhas.append(valores(injeta(mecanica, e.t, x, x / m[k] if mecanica == "margem" else None), e.t1, e.taxa_cdi))
    d = pd.DataFrame(linhas, columns=list(VALORES))
    return {k: d[k].to_numpy(float) for k in VALORES}


# ---- as medidas, depois das conferências ----


def _por_mecanica(motivos: np.ndarray, ex: np.ndarray, cd: np.ndarray, mecanica: str) -> dict[str, Any]:
    ok = motivos == ""
    por_ano = [
        {"exercicio": int(a), "companhias": int(len(np.unique(cd[ok & (ex == a)]))),
         "elegiveis": int((ok & (ex == a)).sum()),
         "nao_elegiveis": {m: conta(((motivos == m) & (ex == a)).sum()) for m in MOTIVOS[mecanica]}}
        for a in np.unique(ex)
    ]  # fmt: skip
    return {
        "empresa_anos": int(ok.sum()),
        "companhias": int(len(np.unique(cd[ok]))),
        "nao_elegiveis": {m: conta((motivos == m).sum()) for m in MOTIVOS[mecanica]},
        "por_exercicio": _tabela(por_ano),
    }


Q_G = {"mediana": 0.5, "p90": 0.9, "p99": 0.99}
Q_P = {"mediana": 0.5, "p10": 0.1, "p90": 0.9}


def mede_tudo(
    cd: np.ndarray,
    ex: np.ndarray,
    limpos: Mapping[str, np.ndarray],
    alertas_limpos: Mapping[str, np.ndarray],
    limite_dpo: Mapping[int, float | None],
    elegiveis: Mapping[str, np.ndarray],
    depois: Mapping[tuple[str, float], Mapping[str, np.ndarray]],
    receita: np.ndarray,
    ativo_anterior: np.ndarray,
    m: np.ndarray,
    p_fornecedores: np.ndarray,
    reamostragens: int,
    semente: int,
) -> dict[str, Any]:
    """Todas as medidas da ficha: as principais, o recorte da margem, a interseção, a diferença do v1 por exercício, a
    saída da medida, o tamanho da mudança, o de G e a proporção de fornecedores (todas as séries no universo)."""
    validas: dict[tuple[str, float], dict[str, np.ndarray]] = {}
    alertas_depois: dict[tuple[str, float], dict[str, np.ndarray]] = {}
    saem: dict[str, dict[str, Any]] = {}
    for mec in MECANICAS:
        i = elegiveis[mec]
        antes = {k: limpos[k][i] for k in PARTES_DO_V1}
        saem[mec] = {}
        for p in TAMANHOS:
            validas[mec, p], calculavel = medidas_validas(antes, depois[mec, p])
            alertas_depois[mec, p] = alertas_do_v1(depois[mec, p], ex[i], limite_dpo)
            for k in SINAIS:
                q = saem[mec].setdefault(k, {"nao_calculavel_antes": conta((~calculavel[k]).sum()), "saem_depois": {}})
                q["saem_depois"][f"{p:.2f}"] = conta((calculavel[k] & ~validas[mec, p][k]).sum())

    def celula(mec: str, p: float, k: str, pos: np.ndarray, **extra: Any) -> dict[str, Any]:
        i = elegiveis[mec]
        med = mede(alertas_limpos[k][i][pos], alertas_depois[mec, p][k][pos], cd[i][pos], reamostragens, semente)
        return {"mecanica": mec, "tamanho": p, "sinal": k, **extra, **med}

    principais = [
        celula(mec, p, k, np.flatnonzero(validas[mec, p][k]))
        for mec in MECANICAS
        for p in TAMANHOS
        for k in SINAIS
        if validas[mec, p][k].any()
    ]
    print(f"{ID}: medidas principais prontas")
    im = elegiveis["margem"]
    g = {p: p * ativo_anterior[im] / m[im] for p in TAMANHOS}
    recorte, contagem = [], []
    for p in TAMANHOS:
        no_recorte = g[p] <= receita[im]
        recorte += [celula("margem", p, k, np.flatnonzero(validas["margem", p][k] & no_recorte), recorte=True)
                    for k in SINAIS if (validas["margem", p][k] & no_recorte).any()]  # fmt: skip
        for a in np.unique(ex[im]):
            na = ex[im] == a
            companhias = int(len(np.unique(cd[im][na & no_recorte])))
            contagem.append({"exercicio": int(a), "tamanho": p, "companhias": companhias, "elegiveis": int(na.sum()),
                             "no_recorte": int((na & no_recorte).sum())})  # fmt: skip
    print(f"{ID}: recorte da margem pronto")
    comuns = np.intersect1d(np.intersect1d(elegiveis["despesa"], elegiveis["receita"]), elegiveis["margem"])
    inter = []
    for p in TAMANHOS:
        for k in SINAIS:
            em_todas = np.ones(len(comuns), dtype=bool)
            for mec in MECANICAS:
                em_todas &= validas[mec, p][k][np.searchsorted(elegiveis[mec], comuns)]
            if em_todas.any():
                inter += [celula(mec, p, k, np.searchsorted(elegiveis[mec], comuns[em_todas])) for mec in MECANICAS]
    print(f"{ID}: interseção pronta")
    por_ano, extremos = [], {}
    for mec in MECANICAS:
        i = elegiveis[mec]
        for p in TAMANHOS:
            sel = validas[mec, p]["v1"]
            difs = []
            for a in np.unique(ex[i][sel]):
                na = sel & (ex[i] == a)
                d = float(alertas_depois[mec, p]["v1"][na].mean() - alertas_limpos["v1"][i][na].mean())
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
            for k in ("mscore", *COMPONENTES):
                antes_k, depois_k = limpos[k][i], np.asarray(depois[mec, p][k], dtype=float)
                sel = np.isfinite(antes_k) & np.isfinite(depois_k)
                mudanca.append({"mecanica": mec, "tamanho": p, "valor": k, "empresa_anos": int(sel.sum()),
                                "companhias": int(len(np.unique(cd[i][sel]))),
                                **_quantis(depois_k[sel] - antes_k[sel], Q_P)})  # fmt: skip
    tamanho_g = []
    rec = receita[im]
    for p in TAMANHOS:
        por_receita = np.where(np.isfinite(rec) & (rec > 0), g[p] / np.where(rec > 0, rec, 1.0), np.nan)
        tamanho_g.append({"tamanho": p, "empresa_anos": len(im), "companhias": int(len(np.unique(cd[im]))),
                          **{f"g_sobre_ativo_{k}": v for k, v in _quantis(g[p] / ativo_anterior[im], Q_G).items()},
                          **{f"g_sobre_receita_{k}": v for k, v in _quantis(por_receita, Q_G).items()}})  # fmt: skip
    proporcao = {"empresa_anos": len(im), "companhias": int(len(np.unique(cd[im]))),
                 **_quantis(p_fornecedores[im], Q_P)}  # fmt: skip
    return {
        "medidas": _tabela(principais),
        "recorte_da_margem": {"medidas": _tabela(recorte), "contagem": _tabela(contagem)},
        "intersecao": {"empresa_anos": len(comuns), "companhias": int(len(np.unique(cd[comuns]))),
                       "medidas": _tabela(inter)},  # fmt: skip
        "v1_por_exercicio": {"por_exercicio": _tabela(por_ano), "extremos": extremos},
        "fora_da_medida": saem,
        "tamanho_da_mudanca": _tabela(mudanca),
        "tamanho_de_g": _tabela(tamanho_g),
        "proporcao_de_fornecedores": _tabela([proporcao]),
    }


# ---- a execução ----


def _execucao(inicio: str, semente: int, r: int, entradas: Mapping[str, Any]) -> dict[str, Any]:
    return {
        "commit": registro._git(["rev-parse", "HEAD"])[1].strip(),
        "python": platform.python_version(),
        "lock_sha256": procedencia.sha256(registro.LOCK),
        "inicio": inicio,
        "semente": semente,
        "reamostragens": r,
        "fim": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "entradas": dict(entradas),
    }


def _serie(eas: Sequence[EmpresaAno | None], u: np.ndarray, conta_: str, de: str = "t") -> np.ndarray:
    out = []
    for k in u:
        e = eas[k]
        v = None if e is None else getattr(e, de).get(conta_)
        out.append(np.nan if v is None else v)
    return np.array(out, dtype=float)


def experimento(
    meta: pd.DataFrame,
    ler_contas: LerContas,
    registrado: Mapping[str, Mapping[str, int]],
    estudo_1: pd.DataFrame,
    reamostragens: int,
    semente: int,
) -> tuple[list[str], dict[str, Any], pd.DataFrame]:
    """O experimento inteiro sobre a tabela das empresa-anos e as contas lidas pela reserva: as conferências na ordem da
    ficha e da emenda de 15/12/2026 (a execução limpa contra o estudo 1, por exercício e empresa-ano por empresa-ano;
    os sinais refeitos; a injeção de 0%; e os controles negativos exatos) e, só se todas baterem, as medidas. Devolve
    os problemas (vazio: tudo bateu), o resultado agregado e a tabela intermediária por empresa-ano (fora do Git)."""
    s, eas_todas = execucao_limpa(meta, ler_contas)
    s, limiares = sinais_amostra.alertas(s)
    if problemas := confere_estudo_1(s, registrado):
        return ["a execução limpa não reproduz o resultado registrado do estudo 1: " + "; ".join(problemas)], {}, s
    print(f"{ID}: a execução limpa reproduz o estudo 1 (não financeiras, avaliadas e em alerta em cada exercício)")
    if problemas := confere_empresa_a_empresa(s, estudo_1):
        return ["a execução limpa não é igual ao estudo 1 empresa-ano por empresa-ano: " + "; ".join(problemas)], {}, s
    print(f"{ID}: a execução limpa é igual ao estudo 1 empresa-ano por empresa-ano, em cada sinal e em cada alerta")
    limite_dpo = limites_do_dpo(limiares)
    universo = universo_da_ficha(s)
    u = s.iloc[universo].reset_index(drop=True)
    eas_u = [eas_todas[k] for k in universo]
    eas: list[EmpresaAno] = [e for e in eas_u if e is not None]
    if len(eas) != len(eas_u):
        return ["uma empresa-ano avaliada sem as leituras do plano não financeiro"], {}, u
    cd, ex = u.cd_cvm.to_numpy(str), u.exercicio.to_numpy(int)
    refeitos = pd.DataFrame([valores(e.t, e.t1, e.taxa_cdi) for e in eas], columns=list(VALORES))
    limpos = {k: refeitos[k].to_numpy(float) for k in VALORES}
    if problemas := confere_limpo(u, limpos, limite_dpo):
        return ["os sinais refeitos não reproduzem a execução limpa: " + "; ".join(problemas)], {}, u
    alertas_limpos = alertas_do_v1(limpos, ex, limite_dpo)
    idx = np.arange(len(eas))
    lucro, receita = _serie(eas_u, idx, "lucro_liquido"), _serie(eas_u, idx, "receita_liquida")
    a1 = _serie(eas_u, idx, "ativo_total", "t1")
    m = margens_medianas(cd, ex, lucro, receita)
    p_forn = np.array([np.nan if (q := proporcao_de_fornecedores(e.t)) is None else q for e in eas], dtype=float)
    motivos = {mec: np.array([motivo(mec, e.t, e.t1, m[k]) or "" for k, e in enumerate(eas)], dtype=object)
               for mec in MECANICAS}  # fmt: skip
    elegiveis = {mec: np.flatnonzero(motivos[mec] == "") for mec in MECANICAS}
    problemas, controles, depois = [], [], {}
    for mec in MECANICAS:
        i = elegiveis[mec]
        lp_i = {k: limpos[k][i] for k in VALORES}
        al_i = {k: alertas_limpos[k][i] for k in SINAIS}
        problemas += confere_zero(lp_i, al_i, ex[i], injetadas(eas, mec, i, ZERO, m), limite_dpo, mec)
        for p in TAMANHOS:
            novos = injetadas(eas, mec, i, p, m)
            prob, feitos = confere_controle(lp_i, al_i, ex[i], novos, limite_dpo, mec, p)
            depois[mec, p] = com_a_emenda_do_dpo(mec, novos, lp_i)  # as medidas, com a emenda do DPO na margem
            problemas += prob
            controles += feitos
        print(f"{ID}: {mec} injetada")
    intermediaria = pd.DataFrame(
        {
            "cd_cvm": cd,
            "dt_refer": u.dt_refer.to_numpy(str),
            "exercicio": ex,
            **{k: limpos[k] for k in VALORES},
            "m": m,
            "p_fornecedores": p_forn,
            **{f"motivo_{mec}": motivos[mec] for mec in MECANICAS},
        }
    )
    if problemas:
        return ["a injeção de 0% ou um controle negativo exato falhou: " + "; ".join(problemas)], {}, intermediaria
    print(f"{ID}: a injeção de 0% e os controles negativos exatos conferidos; medindo")
    taxa = taxa_por_exercicio(s)
    resultado: dict[str, Any] = {
        "usa_desfecho": False,
        "exercicios": [int(ex.min()), int(ex.max())],
        "universo": {"empresa_anos": len(u), "companhias": int(len(np.unique(cd))),
                     "em_alerta_pelo_v1": int(alertas_limpos["v1"].sum()),
                     "taxa_de_alerta_do_v1": float(alertas_limpos["v1"].mean())},  # fmt: skip
        "conferencias": {
            "entradas": "bate",
            "execucao_limpa_contra_o_estudo_1": {
                "resultado": "bate",
                "avaliadas": sum(x["avaliadas"] for x in taxa.values()),
                "em_alerta": sum(x["em_alerta"] for x in taxa.values()),
            },
            "execucao_limpa_empresa_a_empresa": {"resultado": "bate", "empresa_anos": int((s.amostra == NF).sum())},
            "sinais_refeitos": "bate",
            "injecao_de_zero": {mec: int(len(elegiveis[mec])) for mec in MECANICAS},
            "controles_negativos": controles,
        },
        "elegibilidade": {mec: _por_mecanica(motivos[mec], ex, cd, mec) for mec in MECANICAS},
        **mede_tudo(cd, ex, limpos, alertas_limpos, limite_dpo, elegiveis, depois, receita, a1, m, p_forn,
                    reamostragens, semente),  # fmt: skip
    }
    return [], resultado, intermediaria


def rodar(caminho_ficha: Path) -> int:
    ficha = registro.le(caminho_ficha)
    r, semente = int(ficha["reamostragens"]), int(ficha["semente"])
    inicio = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    if not reserva_br.SINAIS_DO_ESTUDO_1.exists():  # emenda de 15/12/2026: sem ele, nada roda, e vai a Roberto
        falta = f"resultados/{reserva_br.SINAIS_DO_ESTUDO_1.name}"
        print(f"{ID}: falta {falta} (o resultado do estudo 1, para a conferência empresa-ano por empresa-ano da emenda "
              "de 15/12/2026); nada roda")  # fmt: skip
        return 1
    fixado = ficha_br.resultado_do_estudo_1(ficha)  # emenda 2 de 15/12/2026: o resultado regerado, pelo SHA-256
    if fixado is not None and procedencia.sha256(reserva_br.SINAIS_DO_ESTUDO_1) != fixado["sha256"]:
        nome = reserva_br.SINAIS_DO_ESTUDO_1.name
        print(f"{ID}: resultados/{nome} não tem o SHA-256 da emenda de {fixado['emenda']} (o resultado regerado "
              "pela conferência de reprodução do estudo 1); nada roda")  # fmt: skip
        return 1
    entradas_vigentes = ficha_br.entradas_vigentes(ficha)
    if problemas := reserva_br.confere_entradas(entradas_vigentes):
        print(f"{ID}: as entradas locais não têm os SHA-256 da ficha e das emendas; nada é lido da base: {problemas}")
        return 1
    meta = reserva_br.le_empresa_ano()
    registrado = json.loads(REGISTRADO.read_text(encoding="utf-8"))["taxa"]["nf"]
    estudo_1 = reserva_br.le_sinais_do_estudo_1()
    problemas, medidas, intermediaria = experimento(meta, reserva_br.le_contas, registrado, estudo_1, r, semente)
    if problemas:
        print(f"{ID}: uma conferência não bateu; nada é medido: {problemas}")
        return 1
    resultado: dict[str, Any] = {"id": ID, "versao_da_ficha": VERSAO, "rotulo": ficha["rotulo"], **medidas}
    trocadas = {k: e["data"] for e in ficha.get("emendas", []) for k in e["entradas"]}
    entradas: dict[str, Any] = {
        k: {"sha256": v, "origem": "local", **({"emenda": trocadas[k]} if k in trocadas else {})}
        for k, v in entradas_vigentes.items()
    }
    entradas["base"] = {"comando": "python -m chiocca.montar_base_ate_2023", "sha256": reserva_br.sha_da_base()}
    if fixado is not None:
        entradas["resultado_do_estudo_1"] = {"arquivo": fixado["arquivo"], "sha256": fixado["sha256"],
                                             "emenda": fixado["emenda"]}  # fmt: skip
    resultado["execucao"] = _execucao(inicio, semente, r, entradas)
    saida.grava_intermediario(intermediaria, INTERMEDIARIA)
    destino = saida.grava(resultado, ficha_br.resultado_de(ficha))
    gera_documentos(relatorio_curto=False)
    print(f"{ID}: resultado gravado em {destino.relative_to(RAIZ)}")
    return 0


# ---- os documentos gerados do resultado (PT e EN) ----


def documento(res: Mapping[str, Any], lang: str) -> str:
    from chiocca.laboratorio.brasil import br_exp_001_textos as textos

    return textos.documento(res, lang)


def relatorio(res: Mapping[str, Any], lang: str) -> str:
    """O relatório curto, escrito depois do resultado, com os números do JSON; as afirmações que não são só números são
    conferidas no resultado (`premissas_da_leitura`)."""
    from chiocca.laboratorio.brasil import br_exp_001_textos as textos

    if falhas := textos.premissas_da_leitura(res):
        raise ValueError("a leitura do relatório não vale para este resultado: " + "; ".join(falhas))
    return textos.relatorio(res, lang)


def gera_documentos(resultado: Path | None = None, relatorio_curto: bool = True) -> list[Path]:
    caminho = resultado or ficha_br.RESULTADOS / f"{ID}-v{VERSAO}.json"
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
