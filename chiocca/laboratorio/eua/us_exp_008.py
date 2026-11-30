"""US-EXP-008 v1: o M-score com cobertura ampliada (ficha docs/laboratorio/experimentos/US-EXP-008-v1.json, aprovada
por Roberto em 30/11/2026 com ajustes). Exploratório, não registrado; usa o desfecho.

Passos, pela ficha:
0. Confere as contagens registradas do EUA-03 (as não financeiras e o M-score calculável), o M-score refeito das
   contas do mapa congelado contra o da tabela, empresa-ano por empresa-ano, e, com o desfecho, o universo e as DR
   registradas (como o US-EXP-005) e a C1 refeita contra o resultado do US-EXP-005; se algo não bater, para.
1. Parte 1 (sem o desfecho): a cobertura do M-score congelado e das variantes (a), (b), (c) e (d). Se alguma variante
   não acrescentar nenhuma empresa-ano com o M-score, grava só a parte 1 e para (decisão de Roberto).
2. Parte 2 (com o desfecho, 2011 a 2024, só descrição): a DR do alerta (M > −1,78) do congelado e de cada variante, sem
   estratificar e dentro dos decis de alavancagem, a mesma DR só nas empresa-anos que cada variante acrescenta e a DR
   do histórico de 4.02 nos decis.
3. Parte 3: a escolha entre as variantes em 2011 a 2016 (a regra do US-EXP-005), 2017 de intervalo e a medida única em
   2018 a 2024, contra a alavancagem, com o congelado, o v1, a C1 e o histórico de 4.02 (desempatado pela alavancagem)
   como descrição.
Só agregados vão para `docs/laboratorio/resultados/`; a tabela por empresa-ano fica em `resultados/laboratorio/`.

Uso: python -m chiocca.laboratorio.eua US-EXP-008 --rodar
     python -m chiocca.laboratorio.eua.us_exp_008 --documentos
"""

from __future__ import annotations

import json
import math
import platform
import sys
from collections.abc import Mapping
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from chiocca.base import RAIZ
from chiocca.eua import mapa
from chiocca.laboratorio import procedencia, registro, reserva, saida
from chiocca.laboratorio.eua import eua_03
from chiocca.laboratorio.eua import us_exp_005 as e5
from chiocca.sinais import mscore
from chiocca.sinais_amostra import CORTE_M
from chiocca.v2.estudo2 import secundaria

ID, VERSAO = "US-EXP-008", 1
NF = "nao_financeira"
VARIANTES = ("a", "b", "c", "d")
TODAS = ("congelado", *VARIANTES)
COM_ZERO_DE_DIVIDA = frozenset({"b", "d"})
COM_NEUTROS = frozenset({"c", "d"})
NEUTRO = 1.0
# Os valores neutros do artigo (Beneish 1999, p. 28, na leitura de Roberto): o AQI quando não é definido; o DEPI e o
# SGAI quando falta um elemento do cálculo. O teste de robustez do estudo 1 (chiocca/robustez.py) também usa o
# denominador zero no DEPI e no SGAI: a parte 1 conta essa diferença à parte, só como descrição.
NEUTRO_QUANDO: dict[str, tuple[str, ...]] = {
    "AQI": ("conta_ausente", "divisao_por_zero"),
    "DEPI": ("conta_ausente",),
    "SGAI": ("conta_ausente",),
}
NEUTRO_DA_ROBUSTEZ: dict[str, tuple[str, ...]] = {c: ("conta_ausente", "divisao_por_zero") for c in NEUTRO_QUANDO}
TAGS_DE_DIVIDA = tuple(dict.fromkeys((*mapa.SALDO["emprestimos_lp"], *eua_03.CANDIDATAS_DIVIDA)))
CANDIDATAS = frozenset((*eua_03.CANDIDATAS_DIVIDA, eua_03.GA, *eua_03.VENDAS))
TAGS = tuple(sorted(mapa.TAGS_DO_MAPA | CANDIDATAS))
REGISTRADO_EUA03 = {k: eua_03.REGISTRADO[k] for k in ("nao_financeiras", "mscore_calculavel")}
RESULTADO_005 = registro.RESULTADOS / "US-EXP-005-v1.json"
COLUNAS_SEM_DESFECHO = list(
    dict.fromkeys(["sic", "versao", "periodo", "data_anterior", *(c for c in e5.COLUNAS if c != "positiva")])
)
INTERMEDIARIA = f"{ID}-v{VERSAO}_empresa_anos.csv"
DOCUMENTOS = {
    "pt": registro.RESULTADOS / f"{ID}-v{VERSAO}.md",
    "en": RAIZ / "docs" / "en" / "lab" / "results" / f"{ID}-v{VERSAO}.md",
}
COMPONENTES = tuple(mscore.COEFICIENTES)

Valores = Mapping[tuple[str, str, str], float]
Contas = dict[str, float | None]


# ---- as variantes numa empresa-ano, testadas com dados sintéticos ----


def completa_a(c: Mapping[str, float | None], vc: Valores, data: str | None) -> tuple[Contas, dict[str, bool]]:
    """A variante (a) numa data, só onde a conta do mapa falta: a dívida de longo prazo pela dívida total menos a
    parcela corrente (ou zero quando a total é zero; diferença negativa continua ausente) e a SG&A pela G&A mais a
    primeira tag de vendas (o grupo 1 do EUA-03)."""
    out: Contas = dict(c)
    marcas = {"lp": False, "sga": False, "lp_negativa": False}
    if data is None:
        return out, marcas
    if out["emprestimos_lp"] is None:
        total = eua_03._primeiro(vc, eua_03.TOTAL_DIVIDA, data, False)
        corrente = eua_03._primeiro(vc, eua_03.CORRENTE_DIVIDA, data, False)
        if total is not None and total == 0:
            out["emprestimos_lp"], marcas["lp"] = 0.0, True
        elif total is not None and corrente is not None:
            if total - corrente >= 0:
                out["emprestimos_lp"], marcas["lp"] = total - corrente, True
            else:
                marcas["lp_negativa"] = True
    if out["despesas_vendas"] is None:
        ga = eua_03._v(vc, eua_03.GA, data, True)
        vendas = eua_03._primeiro(vc, eua_03.VENDAS, data, True)
        if ga is not None and vendas is not None:
            out["despesas_vendas"], out["despesas_gerais_adm"], marcas["sga"] = -(ga + vendas), 0.0, True
    return out, marcas


def sem_divida_nem_juros(v: Valores, data: str | None) -> bool:
    """Nenhuma tag de dívida (as do mapa e as candidatas do EUA-03) e nenhuma tag de juros do mapa na data."""
    if data is None:
        return False
    divida = any(eua_03._v(v, t, data, False) is not None for t in TAGS_DE_DIVIDA)
    juros = any(eua_03._v(v, t, data, True) is not None for t in mapa.JUROS)
    return not divida and not juros


def m_com_neutros(
    t: Mapping[str, float | None], t1: Mapping[str, float | None], regra: Mapping[str, tuple[str, ...]]
) -> tuple[float | None, list[str], list[str]]:
    """O M-score pelos componentes congelados, com o valor neutro onde a regra manda: o M (ou None), os componentes que
    usaram o neutro e os que continuam faltando."""
    r = mscore.calcula(t, t1)
    valores: dict[str, float | None] = {}
    neutros = []
    for nome, res in r.componentes.items():
        v = res.valor
        if v is None and (res.motivo or "").split(":")[0] in regra.get(nome, ()):
            v = NEUTRO
            neutros.append(nome)
        valores[nome] = v
    faltam = [n for n, v in valores.items() if v is None]
    if faltam:
        return None, neutros, faltam
    return (
        mscore.INTERCEPTO + sum(mscore.COEFICIENTES[n] * float(v) for n, v in valores.items() if v is not None),
        [*neutros],
        [],
    )


def variantes(vm: Valores, vc: Valores, t: str | None, t1: str | None) -> dict[str, Any]:
    """O M-score do congelado e das quatro variantes numa empresa-ano, com as marcas do que foi completado."""
    c_t, c_t1 = mapa.contas(vm, t)[0], mapa.contas(vm, t1)[0]
    m0 = mscore.calcula(c_t, c_t1)
    a_t, ma = completa_a(c_t, vc, t)
    a_t1, ma1 = completa_a(c_t1, vc, t1)
    juntos = {**vm, **vc}
    zero = t1 is not None and sem_divida_nem_juros(juntos, t) and sem_divida_nem_juros(juntos, t1)
    b_t, b_t1 = dict(a_t), dict(a_t1)
    if zero:
        for c in (b_t, b_t1):
            if c["emprestimos_lp"] is None:
                c["emprestimos_lp"] = 0.0
    linha: dict[str, Any] = {
        "ativo": c_t["ativo_total"],
        "m_congelado": m0.m.valor,
        "faltam_congelado": ",".join(n for n, r in m0.componentes.items() if r.valor is None),
        "comp_lp_t": ma["lp"],
        "comp_lp_t1": ma1["lp"],
        "comp_sga_t": ma["sga"],
        "comp_sga_t1": ma1["sga"],
        "lp_negativa": ma["lp_negativa"] or ma1["lp_negativa"],
        "zero_de_divida": zero,
    }
    for v, (ct, ct1) in {"a": (a_t, a_t1), "b": (b_t, b_t1), "c": (a_t, a_t1), "d": (b_t, b_t1)}.items():
        regra = NEUTRO_QUANDO if v in COM_NEUTROS else {}
        m, neutros, faltam = m_com_neutros(ct, ct1, regra)
        linha[f"m_{v}"] = m
        linha[f"faltam_{v}"] = ",".join(faltam)
        if v in COM_NEUTROS:
            for comp in NEUTRO_QUANDO:
                linha[f"neutro_{v}_{comp}"] = comp in neutros
            linha[f"robustez_{v}"] = m is None and m_com_neutros(ct, ct1, NEUTRO_DA_ROBUSTEZ)[0] is not None
    return linha


def calcula_variantes(nf: pd.DataFrame, v_mapa: Mapping[str, Valores], v_cand: Mapping[str, Valores]) -> pd.DataFrame:
    """Uma linha por empresa-ano não financeira, na ordem de `nf`, com o M-score de cada variante e as marcas."""
    linhas = []
    for r in nf.itertuples(index=False):
        vm, vc = v_mapa.get(r.versao, {}), v_cand.get(r.versao, {})
        linhas.append(variantes(vm, vc, eua_03._data(r.periodo), eua_03._data(r.data_anterior)))
    return pd.DataFrame(linhas, index=nf.index)


def confere_congelado(nf: pd.DataFrame, calc: pd.DataFrame) -> list[str]:
    """O M-score refeito das contas do mapa, sem completar nada, igual ao da tabela em cada empresa-ano."""
    a, b = nf.mscore.to_numpy(float), calc.m_congelado.to_numpy(float)
    iguais = (np.isnan(a) & np.isnan(b)) | np.isclose(a, b, rtol=1e-12, atol=1e-12)
    out = []
    if not iguais.all():
        out.append(f"o M-score refeito difere do da tabela em {int((~iguais).sum())} empresa-anos")
    obtido = {"nao_financeiras": len(nf), "mscore_calculavel": int(np.isfinite(b).sum())}
    if obtido != REGISTRADO_EUA03:
        out.append(f"contagens do EUA-03: esperado {REGISTRADO_EUA03}, obtido {obtido}")
    return out


# ---- a parte 1: a cobertura, sem o desfecho ----


def _setor(sic: Any) -> str | None:
    return None if pd.isna(sic) else str(int(float(sic))).zfill(4)[:2]


def _quintis(ativo: pd.Series, exercicio: pd.Series) -> pd.Series:
    q = pd.Series("sem_ativo", index=ativo.index, dtype=object)
    ok = ativo.notna()
    for _, g in ativo[ok].groupby(exercicio[ok]):
        q[g.index] = (pd.qcut(g.rank(method="first"), 5, labels=False) + 1).astype(str)
    return q


def _calculaveis(v: str) -> saida.Medida:
    return lambda g: int(g[f"m_{v}"].notna().sum())


def _soma(col: str) -> saida.Medida:
    return lambda g: int(g[col].astype(bool).sum())


def cobertura(linhas: pd.DataFrame) -> dict[str, Any]:
    """As tabelas da parte 1: o total (nas não financeiras e nas avaliadas pelo v1), por quintil, por setor e por
    exercício; o que foi completado; e os componentes que continuam faltando em cada uma."""
    medidas = {"empresa_anos": len, **{v: _calculaveis(v) for v in TODAS}}
    universos = pd.concat(
        [linhas.assign(universo="nao_financeiras"), linhas[linhas.avaliada].assign(universo="avaliadas_pelo_v1")]
    )
    completadas = {
        "lp_em_t": _soma("comp_lp_t"),
        "lp_em_t1": _soma("comp_lp_t1"),
        "sga_em_t": _soma("comp_sga_t"),
        "sga_em_t1": _soma("comp_sga_t1"),
        "lp_negativa": _soma("lp_negativa"),
        "zero_de_divida": _soma("zero_de_divida"),
        **{f"neutro_{v}_{c}": _soma(f"neutro_{v}_{c}") for v in sorted(COM_NEUTROS) for c in NEUTRO_QUANDO},
        **{f"robustez_{v}": _soma(f"robustez_{v}") for v in sorted(COM_NEUTROS)},
    }
    faltam = []
    for v in TODAS:
        sem = linhas[linhas[f"m_{v}"].isna()]
        lista = sem[f"faltam_{v}"].fillna("").str.split(",")
        cel: dict[str, Any] = {
            "variante": v,
            "companhias": int(sem.cik.nunique()),
            "sem_mscore": len(sem),
        }
        cel.update({c: int(lista.map(lambda x, c=c: c in x).sum()) for c in COMPONENTES})
        faltam.append(cel)
    acrescentadas = {
        f"{v}_acrescenta": (lambda g, v=v: int((g.m_congelado.isna() & g[f"m_{v}"].notna()).sum())) for v in VARIANTES
    }
    return {
        "total": saida.tabela(universos, ["universo"], {**medidas, **acrescentadas}),
        "por_quintil": saida.tabela(linhas, ["quintil"], medidas),
        "por_setor": saida.tabela(linhas, ["setor"], medidas, setor="setor"),
        "por_exercicio": saida.tabela(linhas, ["exercicio"], medidas),
        "completadas": saida.tabela(linhas.assign(todas="nao_financeiras"), ["todas"], completadas),
        "componentes_que_faltam": {
            "celulas": [c for c in faltam if c["companhias"] >= saida.MINIMO_DE_COMPANHIAS],
            "celulas_em_outros": 0,
            "celulas_suprimidas": sum(c["companhias"] < saida.MINIMO_DE_COMPANHIAS for c in faltam),
        },
    }


def sem_cobertura_nova(parte_1: Mapping[str, Any]) -> list[str]:
    """As variantes que não acrescentam nenhuma empresa-ano com o M-score nas não financeiras."""
    nf = next(c for c in parte_1["total"]["celulas"] if c["universo"] == "nao_financeiras")
    return [v for v in VARIANTES if nf[f"{v}_acrescenta"] == 0]


# ---- as partes 2 e 3, com o desfecho ----


def ordem_historico(sub: pd.DataFrame, hist: np.ndarray) -> np.ndarray:
    """Primeiro quem já tem 8-K com o item 4.02 antes do corte, das mais endividadas para as menos; depois as outras,
    também pela alavancagem; sem alavancagem no fim de cada grupo; desempate pelo CIK e exercício."""
    chave = pd.DataFrame(
        {
            "sem_h": ~hist.astype(bool),
            "sem_a": sub.alavancagem.isna().to_numpy(),
            "a": -sub.alavancagem.fillna(0.0).to_numpy(float),
            "cd": sub.cd_cvm.astype(int).to_numpy(),
            "ex": sub.exercicio.astype(int).to_numpy(),
        }
    )
    ordem = chave.sort_values(["sem_h", "sem_a", "a", "cd", "ex"], kind="stable").index.to_numpy()
    pos = np.empty(len(sub), dtype=np.int64)
    pos[ordem] = np.arange(len(sub))
    return pos


def c1(s: pd.DataFrame) -> np.ndarray:
    """A candidata C1 do US-EXP-005: o maior percentil, dentro do exercício, entre o TATA, o DSRI e o salto do DPO."""
    pct = [e5.percentis(s, e5.SINAIS[n][1]) for n in ("TATA", "DSRI", "dpo")]
    out: np.ndarray = np.fmax.reduce(np.vstack(pct), axis=0)
    return out


def alertas_do_m(m: Mapping[str, np.ndarray]) -> dict[str, np.ndarray]:
    return {v: np.nan_to_num(x, nan=-np.inf) > CORTE_M for v, x in m.items()}


def escolhe(candidatas: list[dict[str, Any]]) -> dict[str, Any]:
    """A maior precisão nos 5% do topo; empate pela ordem (a), (b), (c), (d)."""
    return sorted(candidatas, key=lambda c: (-c["precisao_5"], VARIANTES.index(c["variante"])))[0]


def so_as_acrescentadas(
    s: pd.DataFrame, dec: np.ndarray, m: Mapping[str, np.ndarray], r: int, semente: int
) -> dict[str, Any]:
    """A DR do alerta de cada variante só nas empresa-anos que ela acrescenta (sem o M-score congelado, com o dela)."""
    celulas, suprimidas = [], 0
    alertas = alertas_do_m(m)
    for v in VARIANTES:
        idx = np.flatnonzero(np.isnan(m["congelado"]) & ~np.isnan(m[v]))
        sub = s.iloc[idx].reset_index(drop=True)
        if sub.cd_cvm.nunique() < saida.MINIMO_DE_COMPANHIAS:
            suprimidas += 1
            continue
        cel = e5.parte_a(sub, dec[idx], {v: alertas[v][idx]}, r, semente)["regras_e_sinais"]["celulas"][0]
        celulas.append({"variante": v, **{k: x for k, x in cel.items() if k != "regra"}})
    return {"celulas": celulas, "celulas_em_outros": 0, "celulas_suprimidas": suprimidas}


def parte_2(
    s: pd.DataFrame, dec: np.ndarray, m: Mapping[str, np.ndarray], hist: np.ndarray, r: int, semente: int
) -> dict[str, Any]:
    alertas = {**alertas_do_m(m), "historico_402": hist.astype(bool)}
    a = e5.parte_a(s, dec, alertas, r, semente)
    return {**a, "so_as_acrescentadas": so_as_acrescentadas(s, dec, m, r, semente)}


def _cel_da_medida(nome: str, pos: np.ndarray, ym: np.ndarray, comp: int) -> dict[str, Any]:
    rk = e5.ranking(pos, ym)
    return {
        "ordenacao": nome,
        "companhias": comp,
        "empresa_anos": len(ym),
        "positivas": int(ym.sum()),
        **{f"{t}_{q}": rk[q][t] for q in rk for t in ("precisao", "lift", "ndcg")},
    }


def parte_3(
    s: pd.DataFrame,
    dec: np.ndarray,
    m: Mapping[str, np.ndarray],
    c1_valor: np.ndarray,
    hist: np.ndarray,
    r: int,
    semente: int,
) -> dict[str, Any]:
    y = s.positiva.to_numpy(bool)
    alertas = alertas_do_m(m)
    ic = np.flatnonzero(s.exercicio.isin(list(e5.ESCOLHA)).to_numpy())
    im = np.flatnonzero(s.exercicio.isin(list(e5.MEDIDA)).to_numpy())
    c, med = s.iloc[ic].reset_index(drop=True), s.iloc[im].reset_index(drop=True)
    yc, ym = y[ic], y[im]
    # passo 1: a DR dentro dos decis do alerta de cada variante em 2011 a 2016
    estat = {v: e5.dr_nos_decis(dec[ic], alertas[v][ic], yc)[0] for v in VARIANTES}
    pontual = {k: f(np.arange(len(c))) for k, f in estat.items()}
    b1 = secundaria.bootstrap_por_companhia(c.cd_cvm.to_numpy(str), estat, r, semente)
    comp_c = int(c.cd_cvm.nunique())
    passo_1 = []
    for v in VARIANTES:
        lim = e5._lim(b1[v])
        prec = e5.ranking(e5.posicoes(m[v][ic], c), yc)["5%"]["precisao"]
        passo_1.append(
            {
                "variante": v,
                "companhias": comp_c,
                "dr_decis": pontual[v],
                "dr_decis_limite_inferior": lim,
                "entrou": bool((lim or 0.0) > 0),
                "precisao_5": prec,
            }
        )
    entraram = [x for x in passo_1 if x["entrou"]]
    escolhida = escolhe(entraram)["variante"] if entraram else None
    # a medida única em 2018 a 2024
    ordens: dict[str, np.ndarray] = {}
    if escolhida is not None:
        ordens["escolhida"] = e5.posicoes(m[escolhida][im], med)
    ordens |= {
        "congelado": e5.posicoes(m["congelado"][im], med),
        "v1": secundaria.ordem_do_motor(med),
        "c1": e5.posicoes(c1_valor[im], med),
        "alavancagem": secundaria.ordem_da_regra_boba(med),
        "historico_402": ordem_historico(med, hist[im]),
    }
    k5 = secundaria.topo(e5.DECIDE, len(med))
    estat = {}
    for nome, pos in ordens.items():
        estat[f"prec_{nome}"] = e5.precisao_no_topo(pos, ym, e5.DECIDE)
        if nome != "alavancagem":
            estat[f"decis_{nome}"] = e5.dr_nos_decis(dec[im], pos < k5, ym)[0]
    pontual = {k: f(np.arange(len(med))) for k, f in estat.items()}
    b2 = secundaria.bootstrap_por_companhia(med.cd_cvm.to_numpy(str), estat, r, semente)
    comp_m = int(med.cd_cvm.nunique())
    medida = []
    for nome, pos in ordens.items():
        cel = _cel_da_medida(nome, pos, ym, comp_m)
        if nome != "alavancagem":
            cel["dif_precisao_5_contra_alavancagem"] = pontual[f"prec_{nome}"] - pontual["prec_alavancagem"]
            cel["dif_precisao_5_limite_inferior"] = e5._lim(b2[f"prec_{nome}"] - b2["prec_alavancagem"])
            cel["dr_decis_topo_5"] = pontual[f"decis_{nome}"]
            cel["dr_decis_topo_5_limite_inferior"] = e5._lim(b2[f"decis_{nome}"])
        medida.append(cel)
    taxa = float(ym.mean())
    medida.append(
        {
            "ordenacao": "sorteio",
            "companhias": comp_m,
            "empresa_anos": len(med),
            "positivas": int(ym.sum()),
            **{f"{t}_{round(p * 100)}%": x for p in e5.TOPOS for t, x in (("precisao", taxa), ("lift", 1.0))},
        }
    )
    esc = next((x for x in medida if x["ordenacao"] == "escolhida"), None)
    acrescenta = esc is not None and (
        e5._positivo(esc["dr_decis_topo_5_limite_inferior"]) and e5._positivo(esc["dif_precisao_5_limite_inferior"])
    )
    return {
        "escolha": {
            "exercicios": [e5.ESCOLHA.start, e5.ESCOLHA.stop - 1],
            "empresa_anos": len(c),
            "companhias": comp_c,
            "positivas": int(yc.sum()),
        },
        "intervalo": {"exercicio": e5.INTERVALO, "empresa_anos": int((s.exercicio == e5.INTERVALO).sum())},
        "medida_periodo": {
            "exercicios": [e5.MEDIDA.start, e5.MEDIDA.stop - 1],
            "empresa_anos": len(med),
            "companhias": comp_m,
            "positivas": int(ym.sum()),
        },
        "passo_1": e5._tabela(passo_1),
        "escolhida": escolhida,
        "medida": e5._tabela(medida),
        "criterio": {
            "dr_decis_topo_5_limite_inferior": None if esc is None else esc["dr_decis_topo_5_limite_inferior"],
            "dif_precisao_5_limite_inferior": None if esc is None else esc["dif_precisao_5_limite_inferior"],
            "acrescenta": bool(acrescenta),
            "nenhuma_entrou": escolhida is None,
        },
    }


def confere_c1(parte_3_: Mapping[str, Any], resultado_005: Mapping[str, Any]) -> list[str]:
    """A C1 refeita tem, em 2018 a 2024, as mesmas precisões da escolhida do US-EXP-005."""
    nova = next(x for x in parte_3_["medida"]["celulas"] if x["ordenacao"] == "c1")
    antiga = next(x for x in resultado_005["parte_b"]["medida"]["celulas"] if x["ordenacao"] == "escolhida")
    return [
        f"a C1 refeita difere do US-EXP-005 em {k}"
        for k in ("precisao_1%", "precisao_5%", "precisao_10%")
        if not math.isclose(nova[k], antiga[k], rel_tol=0, abs_tol=1e-15)
    ]


# ---- a execução ----


def no_universo(t: pd.DataFrame) -> pd.DataFrame:
    """O universo do US-EXP-005 com a linha da tabela de origem (coluna `linha`), que identifica a empresa-ano: o par
    CIK e exercício não basta, porque uma companhia pode ter duas empresa-anos no mesmo exercício."""
    return e5.universo(t.assign(linha=t.index))


def valores_no_universo(s: pd.DataFrame, linhas: pd.DataFrame) -> dict[str, np.ndarray]:
    """O M-score do congelado e de cada variante nas empresa-anos do universo, pela linha da tabela de origem."""
    return {v: linhas.loc[s.linha.to_numpy(), f"m_{v}"].to_numpy(float) for v in TODAS}


def _execucao(inicio: str, semente: int, r: int, entradas: Mapping[str, Any]) -> dict[str, Any]:
    return {
        "commit": e5._git("rev-parse", "HEAD"),
        "python": platform.python_version(),
        "lock_sha256": procedencia.sha256(registro.LOCK),
        "inicio": inicio,
        "semente": semente,
        "reamostragens": r,
        "fim": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "entradas": dict(entradas),
    }


def rodar(caminho_ficha: Path) -> int:
    ficha = registro.le(caminho_ficha)
    r, semente = int(ficha["reamostragens"]), int(ficha["semente"])
    inicio = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    origem = procedencia.arquivo("tabela_eua")
    entradas: dict[str, Any] = {
        "tabela_eua": {"sha256": origem.sha256, "origem": origem.origem},
        "fsds": {
            "sha256": procedencia.sha_registrado("fsds"),
            "origem": "local",
            "trimestres": len(reserva.TRIMESTRES),
        },
    }
    # 0 e 1: sem o desfecho
    t = reserva.le_tabela(COLUNAS_SEM_DESFECHO, usa_desfecho=False, caminho=origem.caminho)
    nf = t[t.amostra == NF]
    num = reserva.le_tags(TAGS, entregas=set(nf.versao.dropna()))
    calc = calcula_variantes(nf, mapa.valores_do_mapa(num), eua_03.valores_das_tags(num, CANDIDATAS))
    if problemas := confere_congelado(nf, calc):
        print(f"{ID}: o M-score congelado não foi refeito; nada mais é contado: {problemas}")
        return 1
    print(f"{ID}: o M-score congelado refeito bate com a tabela em todas as {len(nf)} não financeiras")
    universo_v1 = no_universo(t.assign(positiva=False))
    linhas = calc.assign(
        cik=nf.cd_cvm.astype(int),
        exercicio=nf.exercicio.astype(int),
        setor=nf.sic.map(_setor),
        quintil=_quintis(calc.ativo, nf.exercicio),
        avaliada=nf.index.isin(universo_v1.linha),
    )
    parte_1 = cobertura(linhas)
    resultado: dict[str, Any] = {
        "id": ID,
        "versao_da_ficha": VERSAO,
        "rotulo": ficha["rotulo"],
        "usa_desfecho": True,
        "conferencia_do_congelado": {"registrado": REGISTRADO_EUA03, "igual": True},
        "parte_1": parte_1,
    }
    if faltam := sem_cobertura_nova(parte_1):
        resultado["parou_na_cobertura"] = {"variantes_sem_cobertura_nova": faltam}
        resultado["execucao"] = _execucao(inicio, semente, r, entradas)
        saida.grava_intermediario(linhas, INTERMEDIARIA)
        destino = saida.grava(resultado, registro.resultado_de(ficha))
        gera_documentos()
        print(f"{ID}: variantes sem cobertura nova {faltam}; só a parte 1, em {destino.relative_to(RAIZ)}")
        return 0
    print(f"{ID}: parte 1 pronta; todas as variantes acrescentam empresa-anos")
    # 2 e 3: com o desfecho
    td = reserva.le_tabela([*COLUNAS_SEM_DESFECHO, "positiva"], usa_desfecho=True, caminho=origem.caminho)
    if not td.drop(columns="positiva").equals(t):
        print(f"{ID}: a segunda leitura da tabela não é igual à primeira; nada é medido")
        return 1
    s = no_universo(td)
    if problemas := e5.confere_registrado(s):
        print(f"{ID}: o universo ou as DR não batem com o resultado registrado; nada é medido: {problemas}")
        return 1
    m = valores_no_universo(s, linhas)
    if not (alertas_do_m(m)["congelado"] == s.alerta_mscore.to_numpy(bool)).all():
        print(f"{ID}: o alerta do M-score congelado refeito difere do da tabela; nada é medido")
        return 1
    sub = procedencia.arquivo("submissions")
    entradas["submissions"] = {"sha256": sub.sha256, "origem": sub.origem}
    hist = e5.historico_402(s, reserva.datas_dos_8k_com_4_02(sub.caminho))
    dec = e5.decis(s, "alavancagem")
    resultado["parte_2"] = parte_2(s, dec, m, hist, r, semente)
    print(f"{ID}: parte 2 pronta")
    resultado["parte_3"] = parte_3(s, dec, m, c1(s), hist, r, semente)
    if problemas := confere_c1(resultado["parte_3"], json.loads(RESULTADO_005.read_text(encoding="utf-8"))):
        print(f"{ID}: {problemas}; nada é gravado")
        return 1
    resultado["divisao_no_tempo"] = {
        "escolha": [e5.ESCOLHA.start, e5.ESCOLHA.stop - 1],
        "intervalo": e5.INTERVALO,
        "medida": [e5.MEDIDA.start, e5.MEDIDA.stop - 1],
    }
    resultado["execucao"] = _execucao(inicio, semente, r, entradas)
    saida.grava_intermediario(
        linhas.assign(historico_402=pd.Series(hist, index=s.linha.to_numpy()).reindex(linhas.index).to_numpy()),
        INTERMEDIARIA,
    )
    destino = saida.grava(resultado, registro.resultado_de(ficha))
    gera_documentos()
    print(f"{ID}: resultado gravado em {destino.relative_to(RAIZ)}")
    return 0


# ---- o documento gerado do resultado (PT e EN) ----


def _nome(x: str | None, lang: str) -> str:
    from chiocca.laboratorio.eua.us_exp_008_textos import NOMES

    return "—" if x is None else NOMES[lang].get(x, x)


def _n_pct(n: int, total: int, lang: str) -> str:
    return f"{e5._n(n, lang)} ({e5._pct(n / total, lang)})" if total else e5._n(n, lang)


def _tabela_de_cobertura(tab: Mapping[str, Any], chave: str, rotulo: str, lang: str) -> list[str]:
    r = _rotulos(lang)
    cab = f"| {rotulo} | {r['ea']} | {r['comp']} | " + " | ".join(_nome(v, lang) for v in TODAS) + " |"
    linhas = [cab, "| --- | ---: | ---: | " + " | ".join("---:" for _ in TODAS) + " |"]
    for c in tab["celulas"]:
        valor = _nome(str(c[chave]), lang) if chave in ("universo", "quintil", "setor") else str(c[chave])
        linhas.append(
            f"| {valor} | {e5._n(c['empresa_anos'], lang)} | {e5._n(c['companhias'], lang)} | "
            + " | ".join(_n_pct(c[v], c["empresa_anos"], lang) for v in TODAS)
            + " |"
        )
    nota = r["outros"].format(o=tab["celulas_em_outros"], s=tab["celulas_suprimidas"])
    return [*linhas, "", nota]


def _rotulos(lang: str) -> dict[str, str]:
    from chiocca.laboratorio.eua.us_exp_008_textos import ROTULOS

    return ROTULOS[lang]


def documento(res: Mapping[str, Any], lang: str) -> str:
    r = _rotulos(lang)
    n, pp, pct = (lambda x: e5._n(x, lang)), (lambda x: e5._pp(x, lang)), (lambda x: e5._pct(x, lang))
    p1, registrado = res["parte_1"], res["conferencia_do_congelado"]["registrado"]
    nf = next(c for c in p1["total"]["celulas"] if c["universo"] == "nao_financeiras")
    linhas = [
        f"# {r['titulo']}",
        "",
        "> " + r["aviso"].format(id=res["id"], v=res["versao_da_ficha"]),
        "",
        r["conferencia"].format(nf=n(registrado["nao_financeiras"]), m=n(registrado["mscore_calculavel"])),
        "",
        f"## {r['parte_1']}",
        "",
        *_tabela_de_cobertura(p1["total"], "universo", r["universo"], lang),
        "",
        f"| {r['universo']} | " + " | ".join(_nome(v, lang) for v in VARIANTES) + " |",
        "| --- | " + " | ".join("---:" for _ in VARIANTES) + " |",
        *[
            f"| {_nome(c['universo'], lang)} | " + " | ".join(n(c[f"{v}_acrescenta"]) for v in VARIANTES) + " |"
            for c in p1["total"]["celulas"]
        ],
        "",
        r["acrescenta_nota"],
        "",
        f"### {r['por_quintil']}",
        "",
        *_tabela_de_cobertura(p1["por_quintil"], "quintil", r["quintil"], lang),
        "",
        f"### {r['por_exercicio']}",
        "",
        *_tabela_de_cobertura(p1["por_exercicio"], "exercicio", r["exercicio"], lang),
        "",
        f"### {r['por_setor']}",
        "",
        *_tabela_de_cobertura(p1["por_setor"], "setor", r["setor"], lang),
        "",
        f"### {r['completadas']}",
        "",
        f"| {r['o_que']} | {r['ea']} |",
        "| --- | ---: |",
    ]
    comp = p1["completadas"]["celulas"][0]
    linhas += [f"| {r['comp_' + k]} | {n(comp[k])} |" for k in r["ordem_completadas"].split()]
    linhas += [
        "",
        r["completadas_nota"].format(t=n(nf["empresa_anos"])),
        "",
        f"### {r['faltam']}",
        "",
        f"| {r['variante']} | {r['sem_m']} | " + " | ".join(COMPONENTES) + " |",
        "| --- | ---: | " + " | ".join("---:" for _ in COMPONENTES) + " |",
        *[
            f"| {_nome(c['variante'], lang)} | {n(c['sem_mscore'])} | "
            + " | ".join(n(c[k]) for k in COMPONENTES)
            + " |"
            for c in p1["componentes_que_faltam"]["celulas"]
        ],
        "",
        r["faltam_nota"],
        "",
    ]
    if "parou_na_cobertura" in res:
        lista = ", ".join(_nome(v, lang) for v in res["parou_na_cobertura"]["variantes_sem_cobertura_nova"])
        return "\n".join([*linhas, r["parou"].format(v=lista), ""])
    p2, p3 = res["parte_2"], res["parte_3"]
    linhas += [
        f"## {r['parte_2']}",
        "",
        r["parte_2_nota"].format(p=n(p2["positivas"]), s=n(p2["sem_alavancagem"])),
        "",
        f"| {r['alerta']} | {r['em_alerta']} | {r['dr']} | {r['lim']} | {r['dr_decis']} | {r['lim']} | {r['fora']} |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
        *[
            f"| {_nome(x['regra'], lang)} | {n(x['em_alerta'])} | {pp(x['dr'])} | {pp(x['dr_limite_inferior'])} | "
            f"{pp(x['dr_decis'])} | {pp(x['dr_decis_limite_inferior'])} | {x['decis_fora']} |"
            for x in p2["regras_e_sinais"]["celulas"]
        ],
        "",
        f"### {r['acrescentadas']}",
        "",
        f"| {r['variante']} | {r['ea']} | {r['comp']} | {r['em_alerta']} | {r['dr']} | {r['lim']} | "
        f"{r['dr_decis']} | {r['lim']} |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        *[
            f"| {_nome(x['variante'], lang)} | {n(x['empresa_anos'])} | {n(x['companhias'])} | {n(x['em_alerta'])} | "
            f"{pp(x['dr'])} | {pp(x['dr_limite_inferior'])} | {pp(x['dr_decis'])} | "
            f"{pp(x['dr_decis_limite_inferior'])} |"
            for x in p2["so_as_acrescentadas"]["celulas"]
        ],
        "",
        r["outros"].format(o=0, s=p2["so_as_acrescentadas"]["celulas_suprimidas"]),
        "",
        f"## {r['parte_3']}",
        "",
        f"### {r['passo_1']}",
        "",
        f"| {r['variante']} | {r['dr_decis']} | {r['lim']} | {r['entrou']} | {r['prec5']} |",
        "| --- | ---: | ---: | --- | ---: |",
        *[
            f"| {_nome(x['variante'], lang)} | {pp(x['dr_decis'])} | {pp(x['dr_decis_limite_inferior'])} | "
            f"{r['sim'] if x['entrou'] else r['nao']} | {pct(x['precisao_5'])} |"
            for x in p3["passo_1"]["celulas"]
        ],
        "",
        (r["escolhida"].format(v=_nome(p3["escolhida"], lang)) if p3["escolhida"] else r["nenhuma"]),
        "",
        f"### {r['medida']}",
        "",
    ]
    mp = p3["medida_periodo"]
    linhas += [
        r["medida_nota"].format(n=n(mp["empresa_anos"]), c=n(mp["companhias"]), p=n(mp["positivas"])),
        "",
        f"| {r['ordenacao']} | {r['prec']} 1% | {r['prec']} 5% | {r['prec']} 10% | {r['lift']} 5% | {r['dif5']} | "
        f"{r['lim']} | {r['dr_decis5']} | {r['lim']} |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for x in p3["medida"]["celulas"]:
        linhas.append(
            f"| {_nome(x['ordenacao'], lang)} | {pct(x['precisao_1%'])} | {pct(x['precisao_5%'])} | "
            f"{pct(x['precisao_10%'])} | {e5._f(x['lift_5%'], lang, 2)} | "
            f"{pp(x.get('dif_precisao_5_contra_alavancagem'))} | {pp(x.get('dif_precisao_5_limite_inferior'))} | "
            f"{pp(x.get('dr_decis_topo_5'))} | {pp(x.get('dr_decis_topo_5_limite_inferior'))} |"
        )
    cr = p3["criterio"]
    if cr["nenhuma_entrou"]:
        criterio = r["criterio_nenhuma"]
    else:
        criterio = (r["acrescenta"] if cr["acrescenta"] else r["nao_acrescenta"]).format(
            a=pp(cr["dr_decis_topo_5_limite_inferior"]), b=pp(cr["dif_precisao_5_limite_inferior"])
        )
    linhas += ["", f"### {r['criterio']}", "", criterio, ""]
    return "\n".join(linhas)


# ---- o relatório curto (PT e EN), gerado do resultado ----

RELATORIOS = {"pt": registro.RELATORIOS / f"{ID}-v{VERSAO}.md", "en": registro.RELATORIOS_EN / f"{ID}-v{VERSAO}.md"}


def _cel(tab: Mapping[str, Any], chave: str, valor: Any) -> Mapping[str, Any]:
    return next(c for c in tab["celulas"] if c[chave] == valor)


def premissas_da_leitura(res: Mapping[str, Any]) -> list[str]:
    """As afirmações do relatório curto que não são só números, conferidas no resultado. A leitura foi escrita para
    este resultado: se uma premissa falhar, o relatório não é gerado."""
    if "parou_na_cobertura" in res:
        return ["a execução parou na cobertura"]
    p1, p2, p3 = res["parte_1"], res["parte_2"], res["parte_3"]
    nf = _cel(p1["total"], "universo", "nao_financeiras")
    q1 = _cel(p1["por_quintil"], "quintil", "1")
    comp = p1["completadas"]["celulas"][0]
    alerta = {x["regra"]: x for x in p2["regras_e_sinais"]["celulas"]}
    passo = {x["variante"]: x for x in p3["passo_1"]["celulas"]}
    med = {x["ordenacao"]: x for x in p3["medida"]["celulas"]}
    cr = p3["criterio"]
    d = _cel(p1["componentes_que_faltam"], "variante", "d")
    cond = {
        "a (a) acrescenta menos que a (b)": nf["a_acrescenta"] < nf["b_acrescenta"],
        "a dívida quase nunca se completa (menos de um décimo da SG&A)": comp["lp_em_t"] < comp["sga_em_t"] / 10,
        "no quintil menor, a (b) cobre mais que a (a)": q1["b"] > q1["a"] > q1["congelado"],
        "depois da (d), faltam mais o LVGI, o GMI e o DSRI": sorted(COMPONENTES, key=lambda k: -d[k])[:3]
        == ["LVGI", "GMI", "DSRI"],
        "o congelado sem DR nos decis acima de zero": not e5._positivo(alerta["congelado"]["dr_decis_limite_inferior"]),
        "cada variante com DR nos decis acima de zero": all(
            e5._positivo(alerta[v]["dr_decis_limite_inferior"]) for v in VARIANTES
        ),
        "as quatro entraram no passo 1": all(passo[v]["entrou"] for v in VARIANTES),
        "a (b) e a (d) empatam, e a ordem escolhe a (b)": res["parte_3"]["escolhida"] == "b"
        and passo["b"]["precisao_5"] == passo["d"]["precisao_5"]
        and passo["b"]["precisao_5"] >= max(passo[v]["precisao_5"] for v in VARIANTES),
        "não acrescenta: passa a DR e falha a precisão": not cr["acrescenta"]
        and e5._positivo(cr["dr_decis_topo_5_limite_inferior"])
        and not e5._positivo(cr["dif_precisao_5_limite_inferior"]),
        "a escolhida abaixo da C1": med["escolhida"]["precisao_5%"] < med["c1"]["precisao_5%"],
        "o histórico com a precisão da alavancagem e topos diferentes": med["historico_402"]["precisao_5%"]
        == med["alavancagem"]["precisao_5%"]
        and (med["historico_402"]["dif_precisao_5_limite_inferior"] or 0) < 0,
    }
    return [k for k, ok in cond.items() if not ok]


def relatorio(res: Mapping[str, Any], lang: str) -> str:
    """O relatório curto do US-EXP-008, com os números do JSON do resultado."""
    from chiocca.laboratorio.eua.us_exp_008_textos import TEXTO_DO_RELATORIO

    if falhas := premissas_da_leitura(res):
        raise ValueError("a leitura do relatório não vale para este resultado: " + "; ".join(falhas))
    n, pp, pct = (lambda x: e5._n(x, lang)), (lambda x: e5._pp(x, lang)), (lambda x: e5._pct(x, lang))
    p1, p2, p3 = res["parte_1"], res["parte_2"], res["parte_3"]
    nf = _cel(p1["total"], "universo", "nao_financeiras")
    ev = _cel(p1["total"], "universo", "avaliadas_pelo_v1")
    q1 = _cel(p1["por_quintil"], "quintil", "1")
    comp = p1["completadas"]["celulas"][0]
    d = _cel(p1["componentes_que_faltam"], "variante", "d")
    alerta = {x["regra"]: x for x in p2["regras_e_sinais"]["celulas"]}
    acr = [x["dr_decis"] for x in p2["so_as_acrescentadas"]["celulas"]]
    med = {x["ordenacao"]: x for x in p3["medida"]["celulas"]}
    passo = {x["variante"]: x for x in p3["passo_1"]["celulas"]}
    mp, cr = p3["medida_periodo"], p3["criterio"]
    f = {
        "nf": n(nf["empresa_anos"]),
        "ev": n(ev["empresa_anos"]),
        "m0": n(nf["congelado"]),
        "p0": pct(nf["congelado"] / nf["empresa_anos"]),
        "ma": n(nf["a"]),
        "mb": n(nf["b"]),
        "mc": n(nf["c"]),
        "md": n(nf["d"]),
        "pd": pct(nf["d"] / nf["empresa_anos"]),
        "e0": pct(ev["congelado"] / ev["empresa_anos"]),
        "ed": pct(ev["d"] / ev["empresa_anos"]),
        "lp": n(comp["lp_em_t"]),
        "sga": n(comp["sga_em_t"]),
        "zero": n(comp["zero_de_divida"]),
        "nsgai": n(comp["neutro_c_SGAI"]),
        "ndepi": n(comp["neutro_c_DEPI"]),
        "naqi": n(comp["neutro_c_AQI"]),
        "q0": pct(q1["congelado"] / q1["empresa_anos"]),
        "qa": pct(q1["a"] / q1["empresa_anos"]),
        "qb": pct(q1["b"] / q1["empresa_anos"]),
        "lvgi": n(d["LVGI"]),
        "gmi": n(d["GMI"]),
        "dsri": n(d["DSRI"]),
        "dc": pp(alerta["congelado"]["dr_decis"]),
        "dcl": pp(alerta["congelado"]["dr_decis_limite_inferior"]),
        **{f"d{k}": pp(alerta[v]["dr_decis"]) for k, v in (("a", "a"), ("b", "b"), ("cc", "c"), ("d", "d"))},
        **{
            f"d{k}l": pp(alerta[v]["dr_decis_limite_inferior"])
            for k, v in (("a", "a"), ("b", "b"), ("cc", "c"), ("d", "d"))
        },
        "amin": pp(min(acr)),
        "amax": pp(max(acr)),
        "dh": pp(alerta["historico_402"]["dr_decis"]),
        "dhl": pp(alerta["historico_402"]["dr_decis_limite_inferior"]),
        "prec": pct(passo["b"]["precisao_5"]),
        "ea": n(mp["empresa_anos"]),
        "pos": n(mp["positivas"]),
        "pb": pct(med["escolhida"]["precisao_5%"]),
        "pa": pct(med["alavancagem"]["precisao_5%"]),
        "dif": pp(med["escolhida"]["dif_precisao_5_contra_alavancagem"]),
        "difl": pp(cr["dif_precisao_5_limite_inferior"]),
        "drd": pp(med["escolhida"]["dr_decis_topo_5"]),
        "drdl": pp(cr["dr_decis_topo_5_limite_inferior"]),
        "pc1": pct(med["c1"]["precisao_5%"]),
        "pv1": pct(med["v1"]["precisao_5%"]),
        "pm0": pct(med["congelado"]["precisao_5%"]),
        "ph": pct(med["historico_402"]["precisao_5%"]),
        "hl": pp(med["historico_402"]["dif_precisao_5_limite_inferior"]),
    }
    return TEXTO_DO_RELATORIO[lang].format(**f)


def gera_documentos(resultado: Path | None = None) -> list[Path]:
    caminho = resultado or registro.RESULTADOS / f"{ID}-v{VERSAO}.json"
    res = json.loads(caminho.read_text(encoding="utf-8"))
    feitos = [saida.grava_documento(documento(res, lang), destino) for lang, destino in DOCUMENTOS.items()]
    if "parou_na_cobertura" in res:
        return feitos
    return feitos + [saida.grava_documento(relatorio(res, lang), destino) for lang, destino in RELATORIOS.items()]


if __name__ == "__main__":
    if sys.argv[1:] == ["--documentos"]:
        for p in gera_documentos():
            print(p.relative_to(RAIZ))
    else:
        print(__doc__)
