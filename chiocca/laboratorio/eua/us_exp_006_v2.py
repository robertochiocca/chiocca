"""US-EXP-006 v2: a avaliação do rastro do dinheiro (ficha docs/laboratorio/experimentos/US-EXP-006-v2.json, aprovada
por Roberto em 01/12/2026 com duas correções). Exploratório, não registrado; usa o desfecho.

Os sinais R2a, R2b, R3, R4 (tolerância estrita), R5 e R6 (o R1 só como descrição), com a direção fixada pelo mecanismo
(o valor maior é o mais incomum). O alerta de cada sinal é o decil superior dentro de exercício × setor (SIC de 2
dígitos, com os setores de menos de 5 companhias com o componente juntados em "outros" dentro do exercício), entre as
avaliadas pelo v1; o R3 só conta com o crescimento da receita abaixo da mediana do exercício × setor. A escolha é com
os exercícios de 2011 a 2016, 2017 fica de intervalo e há uma única medida em 2018 a 2024, pelo método do US-EXP-005 e
do US-EXP-008, contra a alavancagem, o histórico de 4.02, o v1, a C1 e a variante (d) do M-score. Como descrição
escrita antes: a DR dentro dos decis do Z'' de Altman (a fórmula do produto) e a taxa do desfecho nas empresa-anos que
saem do R4 porque o caixa não bate na tolerância estrita.

Uso: python -m chiocca.laboratorio.eua US-EXP-006 --versao 2 --rodar
     python -m chiocca.laboratorio.eua.us_exp_006_v2 --documentos
"""

from __future__ import annotations

import json
import math
import sys
from collections.abc import Mapping, Sequence
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from chiocca.base import RAIZ
from chiocca.eua import mapa
from chiocca.laboratorio import procedencia, registro, reserva, saida
from chiocca.laboratorio.eua import eua_03
from chiocca.laboratorio.eua import poder_alerta as pa
from chiocca.laboratorio.eua import us_exp_005 as e5
from chiocca.laboratorio.eua import us_exp_006 as v1
from chiocca.laboratorio.eua import us_exp_008 as e8
from chiocca.v2.contexto import COEF_Z2
from chiocca.v2.estudo2 import secundaria

ID, VERSAO = "US-EXP-006", 2
NF = "nao_financeira"
SINAIS = ("R2a", "R2b", "R3", "R4", "R5", "R6")
RETIDOS, EBIT, IMPOSTO = "RetainedEarningsAccumulatedDeficit", "OperatingIncomeLoss", "IncomeTaxExpenseBenefit"
NOVAS = frozenset(v1.NOVAS | {RETIDOS, EBIT, IMPOSTO})
TAGS = tuple(sorted(mapa.TAGS_DO_MAPA | NOVAS))
TAGS_10Q = tuple(dict.fromkeys((*mapa.RECEITA, v1.CAIXA)))
COLUNAS = list(dict.fromkeys([*e5.COLUNAS, "sic", "versao", "periodo", "data_anterior"]))
MINIMO_SETOR = saida.MINIMO_DE_COMPANHIAS
MINIMO_HISTORICO, HISTORICO = v1.MINIMO_HISTORICO, v1.HISTORICO
EXPLICADORES_COM_VALOR = tuple(t for v in v1.EXPLICADORES.values() for t, fluxo in v if fluxo)
VENDA_DE_IMOBILIZADO = "ProceedsFromSaleOfPropertyPlantAndEquipment"
EMISSAO, AMORTIZACAO = "ProceedsFromIssuanceOfLongTermDebt", "RepaymentsOfLongTermDebt"
# O R1, só descrição: as linhas de fontes e de usos do caixa (o caixa operacional é fonte se positivo, senão uso)
FONTES = {
    "emissao_de_divida": EMISSAO,
    "emissao_de_acoes": "ProceedsFromIssuanceOfCommonStock",
    "venda_de_imobilizado": VENDA_DE_IMOBILIZADO,
    "venda_de_negocio": "ProceedsFromDivestitureOfBusinessesNetOfCashDivested",
}
USOS = {
    "imobilizado": v1.CAPEX,
    "software": v1.SOFTWARE,
    "aquisicao_de_negocio": "PaymentsToAcquireBusinessesNetOfCashAcquired",
    "dividendos": "PaymentsOfDividends",
    "recompra_de_acoes": "PaymentsForRepurchaseOfCommonStock",
    "amortizacao_de_divida": AMORTIZACAO,
}
INTERMEDIARIA = f"{ID}-v{VERSAO}_empresa_anos.csv"
DOCUMENTOS = {
    "pt": registro.RESULTADOS / f"{ID}-v{VERSAO}.md",
    "en": RAIZ / "docs" / "en" / "lab" / "results" / f"{ID}-v{VERSAO}.md",
}

Valores = Mapping[tuple[str, str, str], float]
Contas = Mapping[str, float | None]


# ---- os componentes de cada empresa-ano, testados com dados sintéticos ----


def _v(v: Valores, tag: str, data: str | None, fluxo: bool) -> float | None:
    return v1._v(v, tag, data, fluxo)


def _cresce(x: float | None, x1: float | None) -> float | None:
    """O crescimento de t−1 para t pelo valor absoluto (o custo vem com sinal negativo do mapa)."""
    if x is None or x1 is None or x1 == 0:
        return None
    return (abs(x) - abs(x1)) / abs(x1)


def _medio(c: Contas, c1: Contas) -> float | None:
    a, a1 = c["ativo_total"], c1["ativo_total"]
    return None if a is None or a1 is None or a + a1 == 0 else (a + a1) / 2


def r2a(c: Contas, c1: Contas) -> float | None:
    """[(fornecedores em t − em t−1) − fornecedores em t−1 × crescimento do custo] ÷ ativo médio."""
    f, f1, g, m = c["fornecedores"], c1["fornecedores"], _cresce(c["custo_vendas"], c1["custo_vendas"]), _medio(c, c1)
    return None if f is None or f1 is None or g is None or m is None else ((f - f1) - f1 * g) / m


def r2b(c: Contas, c1: Contas) -> float | None:
    """[recebíveis em t−1 × crescimento da receita − (recebíveis em t − em t−1)] ÷ ativo médio."""
    r, r1 = c["contas_a_receber"], c1["contas_a_receber"]
    g, m = _cresce(c["receita_liquida"], c1["receita_liquida"]), _medio(c, c1)
    return None if r is None or r1 is None or g is None or m is None else (r1 * g - (r - r1)) / m


def razao_r3(c: Contas, vn: Valores, t: str | None) -> float | None:
    """O investimento (imobilizado mais software desenvolvido, quando existe) ÷ a receita, num exercício."""
    capex, receita = _v(vn, v1.CAPEX, t, True), c["receita_liquida"]
    if capex is None or receita is None or receita == 0:
        return None
    return (capex + (_v(vn, v1.SOFTWARE, t, True) or 0.0)) / receita


def acima_do_historico(valores: Mapping[int, float], exercicio: int) -> float | None:
    """O valor do exercício menos a média dos exercícios anteriores disponíveis, com pelo menos 2 dos 3."""
    if exercicio not in valores:
        return None
    antes = [valores[exercicio - k] for k in range(1, HISTORICO + 1) if exercicio - k in valores]
    return valores[exercicio] - float(np.mean(antes)) if len(antes) >= MINIMO_HISTORICO else None


def r4(c: Contas, c1: Contas, vn: Valores, t: str | None, t1: str | None, dias: int | None) -> tuple[float | None, str]:
    """O resíduo da conferência balanço × DFC e a situação: soma dos resíduos absolutos das contas disponíveis (pelo
    menos 4 das 6) menos os explicadores com valor, no total (aproximação declarada), com piso em zero, ÷ ativo."""
    if dias is None or not v1.DIAS_DE_UM_EXERCICIO[0] <= dias <= v1.DIAS_DE_UM_EXERCICIO[1]:
        return None, "mudanca_de_exercicio"
    cx = v1.caixa(vn, t, t1, c["ativo_total"])["estrita"]
    if cx in ("nao_bate", "falta"):
        return None, f"caixa_{cx}"
    res: list[float] = []

    def conta(s: float | None, s1: float | None, fluxo: float | None) -> None:
        if s is not None and s1 is not None and fluxo is not None:
            res.append((s - s1) - fluxo)

    conta(c["contas_a_receber"], c1["contas_a_receber"], v1._alguma(vn, v1.FLUXOS["recebiveis"], t, True))
    conta(_v(vn, v1.ESTOQUES, t, False), _v(vn, v1.ESTOQUES, t1, False), v1._alguma(vn, v1.FLUXOS["estoques"], t, True))
    conta(c["fornecedores"], c1["fornecedores"], v1._alguma(vn, v1.FLUXOS["fornecedores"], t, True))
    capex, dep = _v(vn, v1.CAPEX, t, True), c["depreciacao"]
    venda = _v(vn, VENDA_DE_IMOBILIZADO, t, True) or 0.0
    conta(c["imobilizado"], c1["imobilizado"], None if capex is None or dep is None else capex - dep - venda)
    emissao, amortizacao = _v(vn, EMISSAO, t, True), _v(vn, AMORTIZACAO, t, True)
    fluxo_divida = None if emissao is None and amortizacao is None else (emissao or 0.0) - (amortizacao or 0.0)
    conta(v1.divida_lp(c, vn, t), v1.divida_lp(c1, vn, t1), fluxo_divida)
    tag = v1.CAIXA if cx == "bate" else v1.CAIXA_RESTRITO
    conta(_v(vn, tag, t, False), _v(vn, tag, t1, False), v1._alguma(vn, v1.VARIACAO_CAIXA, t, True))
    if len(res) < v1.MINIMO_R4:
        return None, "contas_insuficientes"
    ativo = c["ativo_total"]
    if not ativo:
        return None, "sem_ativo"
    explicado = math.fsum(abs(x) for tg in EXPLICADORES_COM_VALOR if (x := _v(vn, tg, t, True)) is not None)
    return max(0.0, math.fsum(abs(x) for x in res) - explicado) / abs(ativo), "ok"


def r6(c_original: Contas, c_seguinte: Contas) -> float | None:
    """A soma das revisões absolutas nas contas do mapa presentes nas duas versões de t−1 (pelo menos 5), ÷ o ativo do
    10-K original de t−1."""
    comuns = [k for k, x in c_original.items() if x is not None and c_seguinte.get(k) is not None]
    ativo = c_original.get("ativo_total")
    if len(comuns) < v1.MINIMO_R6 or not ativo:
        return None
    return math.fsum(abs(float(c_seguinte[k]) - float(c_original[k])) for k in comuns) / abs(ativo)  # type: ignore[arg-type]


def z2(c: Contas, vn: Valores, t: str | None) -> float | None:
    """O Z'' de Altman, Hartzell e Peck (1995) pela fórmula do produto (chiocca.v2.contexto.COEF_Z2), com as contas do
    mapa congelado, os lucros retidos e o EBIT pela receita operacional ou, sem ela, pelo lucro líquido mais os juros
    mais o imposto (aprovado por Roberto em 01/12/2026)."""
    at, ac, pc = c["ativo_total"], c["ativo_circulante"], c["passivo_circulante"]
    pl, pt = c["patrimonio_liquido"], c.get("passivo_total")
    retidos, ebit = _v(vn, RETIDOS, t, False), _v(vn, EBIT, t, True)
    if ebit is None:
        lucro, desp, imposto = c["lucro_liquido"], c["despesas_financeiras"], _v(vn, IMPOSTO, t, True)
        ebit = None if lucro is None or desp is None or imposto is None else lucro - desp + imposto
    if None in (at, ac, pc, pl, pt, retidos, ebit) or not at or not pt:
        return None
    x = {"X1": (ac - pc) / at, "X2": retidos / at, "X3": ebit / at, "X4": pl / pt}  # type: ignore[operator]
    return math.fsum(COEF_Z2[k] * x[k] for k in COEF_Z2)


def r1(c: Contas, vn: Valores, t: str | None) -> dict[str, float] | None:
    """O R1, só descrição: a participação de cada linha nas fontes e nos usos do caixa do exercício (linha ausente conta
    zero), quando há o caixa operacional e pelo menos uma linha de investimento e uma de financiamento."""
    co = c["caixa_operacional"]
    if co is None or v1._alguma(vn, v1.INVESTIMENTO, t, True) is None:
        return None
    if v1._alguma(vn, v1.FINANCIAMENTO, t, True) is None:
        return None
    fontes = {k: max(0.0, _v(vn, tg, t, True) or 0.0) for k, tg in FONTES.items()} | {"caixa_operacional": max(0.0, co)}
    usos = {k: max(0.0, _v(vn, tg, t, True) or 0.0) for k, tg in USOS.items()} | {"caixa_operacional": max(0.0, -co)}
    tf, tu = math.fsum(fontes.values()), math.fsum(usos.values())
    if tf <= 0 or tu <= 0:
        return None
    return {f"fonte_{k}": x / tf for k, x in fontes.items()} | {f"uso_{k}": x / tu for k, x in usos.items()}


# ---- os trimestres do R5 ----


def _receita_do_10q(num_q: pd.DataFrame) -> dict[tuple[str, str], float]:
    """A receita de cada 10-Q por (adsh, qtrs) na data do 10-Q, pela primeira tag da lista do mapa que tiver valor."""
    out: dict[tuple[str, str], float] = {}
    r = num_q[num_q.tag.isin(mapa.RECEITA)]
    r = r.assign(value=pd.to_numeric(r.value, errors="coerce")).dropna(subset=["value"])  # o num.txt vem como texto
    ordem = {t: i for i, t in enumerate(mapa.RECEITA)}
    for (a, q), g in r.groupby(["adsh", "qtrs"]):
        g = g.assign(o=g.tag.map(ordem)).sort_values("o")
        out[(str(a), str(q))] = float(g.value.iloc[0])
    return out


def trimestres(indice_q: pd.DataFrame, num_q: pd.DataFrame) -> dict[tuple[str, str], dict[str, Any]]:
    """Para cada (CIK, fim do exercício): a receita acumulada até o Q3 (o Q3 com 3 trimestres; senão a soma dos três
    trimestres; senão o Q2 acumulado mais o Q3) e o caixa nos fechamentos do Q1, do Q2 e do Q3."""
    datas = dict(zip(indice_q.adsh, indice_q.period, strict=True))
    nq = num_q[[datas.get(a) == d for a, d in zip(num_q.adsh, num_q.ddate, strict=True)]]
    rec = _receita_do_10q(nq)
    caixa_q = nq[(nq.tag == v1.CAIXA) & (nq.qtrs.astype(str) == "0")]
    caixa_q = caixa_q.assign(value=pd.to_numeric(caixa_q.value, errors="coerce")).dropna(subset=["value"])
    cx = {str(a): float(v) for a, v in zip(caixa_q.adsh, caixa_q.value, strict=True)}
    out: dict[tuple[str, str], dict[str, Any]] = {}
    for (cik, fim), g in indice_q.groupby(["cik", "fim_do_exercicio"]):
        por_fp = {str(fp): str(a) for fp, a in zip(g.fp, g.adsh, strict=True)}
        q1, q2, q3 = (por_fp.get(f) for f in ("Q1", "Q2", "Q3"))
        ytd = None
        if q3 and (q3, "3") in rec:
            ytd = rec[(q3, "3")]
        elif q1 and q2 and q3 and all((x, "1") in rec for x in (q1, q2, q3)):
            ytd = rec[(q1, "1")] + rec[(q2, "1")] + rec[(q3, "1")]
        elif q2 and q3 and (q2, "2") in rec and (q3, "1") in rec:
            ytd = rec[(q2, "2")] + rec[(q3, "1")]
        caixas = [cx.get(x) if x else None for x in (q1, q2, q3)]
        out[(str(cik), str(fim))] = {"receita_ate_q3": ytd, "caixa_trimestres": caixas}
    return out


def _do_exercicio(
    por: Mapping[tuple[str, str], dict[str, Any]], cik: str, periodo: str | None
) -> dict[str, Any] | None:
    """O exercício de 10-Q da companhia com o fim a até 10 dias da data de referência da empresa-ano."""
    d = v1._dia(periodo)
    if d is None:
        return None
    melhor = None
    for (c, fim), x in por.items():
        if c == cik and abs((v1._dia(fim) - d).days) <= reserva.FOLGA_DO_FIM_DO_EXERCICIO:
            melhor = x
    return melhor


def peso_do_q4(receita: float | None, ate_q3: float | None) -> float | None:
    return None if receita is None or ate_q3 is None or receita <= 0 else (receita - ate_q3) / receita


def caixa_no_fechamento(caixa: float | None, trimestrais: Sequence[float | None], medio: float | None) -> float | None:
    """(Caixa do balanço no fechamento − a média do caixa nos fechamentos do Q1, do Q2 e do Q3) ÷ ativo médio."""
    if caixa is None or medio is None or any(x is None for x in trimestrais) or len(trimestrais) != 3:
        return None
    return (caixa - float(np.mean([float(x) for x in trimestrais if x is not None]))) / medio


# ---- os valores de todas as não financeiras ----


def calcula(
    nf: pd.DataFrame, v_mapa: Mapping[str, Valores], v_novo: Mapping[str, Valores], tri: Mapping[tuple[str, str], Any]
) -> pd.DataFrame:
    """Uma linha por empresa-ano não financeira, na ordem de `nf`: os valores brutos dos componentes, a situação do R4,
    o Z'' e o R1. O R3 e o R5 (i) acima do histórico da própria companhia vêm depois, entre as empresa-anos."""
    anterior: dict[tuple[int, int], tuple[str, str | None]] = {}
    for r in nf.itertuples(index=False):
        anterior.setdefault((int(r.cd_cvm), int(r.exercicio)), (r.versao, eua_03._data(r.periodo)))
    linhas = []
    for r in nf.itertuples(index=False):
        vm, vn = v_mapa.get(r.versao, {}), v_novo.get(r.versao, {})
        t, t1 = eua_03._data(r.periodo), eua_03._data(r.data_anterior)
        c, c1 = mapa.contas(vm, t)[0], mapa.contas(vm, t1)[0]
        dias = None if t is None or t1 is None else (v1._dia(t) - v1._dia(t1)).days
        valor_r4, situacao = r4(c, c1, vn, t, t1, dias)
        orig = anterior.get((int(r.cd_cvm), int(r.exercicio) - 1))
        valor_r6 = None
        if int(r.exercicio) >= v1.PRIMEIRO_R6 and orig is not None and orig[1] is not None and t1 is not None:
            valor_r6 = r6(mapa.contas(v_mapa.get(orig[0], {}), orig[1])[0], c1)
        q = _do_exercicio(tri, str(int(r.cd_cvm)), t)
        linhas.append(
            {
                "cik": int(r.cd_cvm),
                "exercicio": int(r.exercicio),
                "R2a": r2a(c, c1),
                "R2b": r2b(c, c1),
                "razao_r3": razao_r3(c, vn, t),
                "crescimento_receita": _cresce(c["receita_liquida"], c1["receita_liquida"]),
                "R4": valor_r4,
                "situacao_r4": situacao,
                "peso_q4": peso_do_q4(c["receita_liquida"], None if q is None else q["receita_ate_q3"]),
                "R5_ii": (
                    None
                    if q is None
                    else caixa_no_fechamento(_v(vn, v1.CAIXA, t, False), q["caixa_trimestres"], _medio(c, c1))
                ),
                "R6": valor_r6,
                "z2": z2(c, vn, t),
                **(r1(c, vn, t) or {}),
            }
        )
    out = pd.DataFrame(linhas, index=nf.index)
    for col, nome in (("razao_r3", "R3_bruto"), ("peso_q4", "R5_i")):
        hist = {cik: dict(zip(g.exercicio, g[col], strict=True)) for cik, g in out[out[col].notna()].groupby("cik")}
        out[nome] = [acima_do_historico(hist.get(c, {}), e) for c, e in zip(out.cik, out.exercicio, strict=True)]
    return out.astype({k: float for k in ("R2a", "R2b", "R4", "R5_ii", "R6", "z2", "R3_bruto", "R5_i")})


# ---- as células de exercício × setor, os percentis e os alertas ----


def setor(sic: Any) -> str:
    return "sem_setor" if sic is None or pd.isna(sic) else str(int(float(sic))).zfill(4)[:2]


def celulas(ex: np.ndarray, setores: np.ndarray, cd: np.ndarray, tem: np.ndarray) -> np.ndarray:
    """A célula (exercício × setor) de cada empresa-ano com o componente; dentro de cada exercício, os setores com
    menos de 5 companhias distintas com o componente vão para "outros"; sem o componente, vazio."""
    out = np.full(len(ex), "", dtype=object)
    d = pd.DataFrame({"ex": ex, "s": setores, "cd": cd})[tem]
    n = d.groupby(["ex", "s"]).cd.nunique()
    pequenos = set(n[n < MINIMO_SETOR].index)
    for i, e, s in zip(d.index, d.ex, d.s, strict=True):
        out[i] = f"{e}|{'outros' if (e, s) in pequenos else s}"
    return out


def _por_celula(cel: np.ndarray) -> np.ndarray:
    codigos = {k: i for i, k in enumerate(sorted({c for c in cel if c}))}
    return np.array([codigos[c] if c else -1 for c in cel], dtype=np.int64)


def decis_na_celula(cel: np.ndarray, valor: np.ndarray) -> np.ndarray:
    """O decil (0 a 9) dentro da célula, como us_exp_005.decis dentro do exercício; −1 sem célula ou sem valor."""
    grupo = _por_celula(cel)
    v = np.where(grupo >= 0, valor, np.nan)
    out: np.ndarray = pa.decis(np.where(grupo >= 0, grupo, -1), v)
    out[grupo < 0] = -1
    return out


def percentis_na_celula(cel: np.ndarray, valor: np.ndarray) -> np.ndarray:
    """O percentil (0 a 100) dentro da célula, como us_exp_005.percentis dentro do exercício; NaN sem célula."""
    s = pd.Series(np.where(cel != "", valor, np.nan))
    out: np.ndarray = np.array(s.groupby(pd.Series(cel)).rank(pct=True) * 100, dtype=float)
    out[cel == ""] = np.nan
    return out


def receita_parada(ex: np.ndarray, setores: np.ndarray, cd: np.ndarray, crescimento: np.ndarray) -> np.ndarray:
    """O crescimento da receita abaixo da mediana do exercício × setor (a receita parada da correção de 01/12/2026)."""
    tem = ~np.isnan(crescimento)
    cel = celulas(ex, setores, cd, tem)
    med = pd.Series(crescimento).groupby(pd.Series(cel)).transform("median").to_numpy(float)
    return tem & (crescimento < med)


def sinais(s: pd.DataFrame, valores: Mapping[str, np.ndarray]) -> dict[str, dict[str, np.ndarray]]:
    """Para cada sinal: o valor usado, a célula, o percentil e o alerta (o decil superior da célula). O R3 só vale com
    a receita parada; o R5 é o maior percentil entre as suas duas partes, e o alerta, o decil superior desse valor."""
    ex, cd = s.exercicio.to_numpy(int), s.cd_cvm.to_numpy(int)
    setores = s.sic.map(setor).to_numpy(object)
    parada = receita_parada(ex, setores, cd, valores["crescimento_receita"])
    out: dict[str, dict[str, np.ndarray]] = {}
    brutos = {
        "R2a": valores["R2a"],
        "R2b": valores["R2b"],
        "R3": np.where(parada, valores["R3_bruto"], np.nan),
        "R4": valores["R4"],
        "R6": valores["R6"],
    }
    for nome in ("R2a", "R2b", "R3", "R4", "R6"):
        v = brutos[nome]
        cel = celulas(ex, setores, cd, ~np.isnan(v))
        out[nome] = {
            "valor": v,
            "celula": cel,
            "percentil": percentis_na_celula(cel, v),
            "alerta": decis_na_celula(cel, v) == 9,
        }
    partes = []
    for parte in ("R5_i", "R5_ii"):
        v = valores[parte]
        partes.append(percentis_na_celula(celulas(ex, setores, cd, ~np.isnan(v)), v))
    i = partes[0]
    v5 = np.where(np.isnan(i), np.nan, np.fmax(i, partes[1]))  # sem a (i), sem o R5; sem a (ii), o percentil da (i)
    cel5 = celulas(ex, setores, cd, ~np.isnan(v5))
    out["R5"] = {
        "valor": v5,
        "celula": cel5,
        "percentil": percentis_na_celula(cel5, v5),
        "alerta": decis_na_celula(cel5, v5) == 9,
    }
    return out


# ---- a escolha em 2011 a 2016 e a medida única em 2018 a 2024 ----


def candidatas(sn: Mapping[str, Mapping[str, np.ndarray]], entraram: Sequence[str]) -> dict[str, dict[str, Any]]:
    """Cada componente que entrou, sozinho, e, com pelo menos dois, a contagem no decil superior (desempatada pelo
    maior percentil) e o maior percentil entre eles."""
    out = {n: {"valor": sn[n]["valor"], "componentes": 1} for n in entraram}
    if len(entraram) >= 2:
        pct = np.vstack([sn[n]["percentil"] for n in entraram])
        alerta = np.vstack([sn[n]["alerta"] for n in entraram]).sum(axis=0)
        sem = np.all(np.isnan(pct), axis=0)
        maior = np.where(sem, np.nan, np.nanmax(np.where(np.isnan(pct), -np.inf, pct), axis=0))
        out["contagem"] = {"valor": np.where(sem, np.nan, alerta * 1000 + maior), "componentes": len(entraram)}
        out["maior_percentil"] = {"valor": maior, "componentes": len(entraram)}
    return out


def escolhe(precisoes: Mapping[str, tuple[float, int]]) -> str | None:
    """A maior precisão nos 5% do topo em 2011 a 2016; empate: a de menos componentes e, depois, o nome."""
    if not precisoes:
        return None
    return sorted(precisoes, key=lambda n: (-precisoes[n][0], precisoes[n][1], n))[0]


def parte_b(
    s: pd.DataFrame,
    dec: np.ndarray,
    dec_z: np.ndarray,
    sn: Mapping[str, Mapping[str, np.ndarray]],
    hist: np.ndarray,
    c1_valor: np.ndarray,
    m_d: np.ndarray,
    r: int,
    semente: int,
) -> dict[str, Any]:
    """O passo 1 (a DR dentro dos decis de alavancagem do alerta de cada componente em 2011 a 2016), as candidatas, a
    escolhida e a medida única em 2018 a 2024 contra as linhas de base, como a parte 3 do US-EXP-008."""
    y = s.positiva.to_numpy(bool)
    ic = np.flatnonzero(s.exercicio.isin(list(e5.ESCOLHA)).to_numpy())
    im = np.flatnonzero(s.exercicio.isin(list(e5.MEDIDA)).to_numpy())
    c, med = s.iloc[ic].reset_index(drop=True), s.iloc[im].reset_index(drop=True)
    yc, ym = y[ic], y[im]
    estat = {n: e5.dr_nos_decis(dec[ic], sn[n]["alerta"][ic], yc)[0] for n in SINAIS}
    pontual = {k: f(np.arange(len(c))) for k, f in estat.items()}
    b1 = secundaria.bootstrap_por_companhia(c.cd_cvm.to_numpy(str), estat, r, semente)
    comp_c = int(c.cd_cvm.nunique())
    passo_1: list[dict[str, Any]] = []
    for n in SINAIS:
        lim = e5._lim(b1[n])
        passo_1.append(
            {
                "componente": n,
                "companhias": comp_c,
                "em_alerta": int(sn[n]["alerta"][ic].sum()),
                "dr_decis": pontual[n],
                "dr_decis_limite_inferior": lim,
                "entrou": bool((lim or 0.0) > 0),
            }
        )
    entraram = [x["componente"] for x in passo_1 if x["entrou"]]
    cand = candidatas(sn, entraram)
    precisoes = {
        n: (e5.ranking(e5.posicoes(x["valor"][ic], c), yc)["5%"]["precisao"], x["componentes"]) for n, x in cand.items()
    }
    escolhida = escolhe(precisoes)
    ordens: dict[str, np.ndarray] = {}
    if escolhida is not None:
        ordens["escolhida"] = e5.posicoes(cand[escolhida]["valor"][im], med)
    ordens |= {
        "v1": secundaria.ordem_do_motor(med),
        "c1": e5.posicoes(c1_valor[im], med),
        "d": e5.posicoes(m_d[im], med),
        "alavancagem": secundaria.ordem_da_regra_boba(med),
        "historico_402": e8.ordem_historico(med, hist[im].astype(bool)),
    }
    k5 = secundaria.topo(e5.DECIDE, len(med))
    est2 = {}
    for nome, pos in ordens.items():
        est2[f"prec_{nome}"] = e5.precisao_no_topo(pos, ym, e5.DECIDE)
        if nome != "alavancagem":
            est2[f"decis_{nome}"] = e5.dr_nos_decis(dec[im], pos < k5, ym)[0]
    if escolhida is not None:
        est2["zdecis_escolhida"] = e5.dr_nos_decis(dec_z[im], ordens["escolhida"] < k5, ym)[0]
    pont2 = {k: f(np.arange(len(med))) for k, f in est2.items()}
    b2 = secundaria.bootstrap_por_companhia(med.cd_cvm.to_numpy(str), est2, r, semente)
    comp_m = int(med.cd_cvm.nunique())
    medida = []
    for nome, pos in ordens.items():
        cel = e8._cel_da_medida(nome, pos, ym, comp_m)
        if nome != "alavancagem":
            cel["dif_precisao_5_contra_alavancagem"] = pont2[f"prec_{nome}"] - pont2["prec_alavancagem"]
            cel["dif_precisao_5_limite_inferior"] = e5._lim(b2[f"prec_{nome}"] - b2["prec_alavancagem"])
            cel["dr_decis_topo_5"] = pont2[f"decis_{nome}"]
            cel["dr_decis_topo_5_limite_inferior"] = e5._lim(b2[f"decis_{nome}"])
        if nome == "escolhida":
            cel["dr_decis_z2_topo_5"] = pont2["zdecis_escolhida"]
            cel["dr_decis_z2_topo_5_limite_inferior"] = e5._lim(b2["zdecis_escolhida"])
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
        "medida_periodo": {
            "exercicios": [e5.MEDIDA.start, e5.MEDIDA.stop - 1],
            "empresa_anos": len(med),
            "companhias": comp_m,
            "positivas": int(ym.sum()),
        },
        "passo_1": e5._tabela(passo_1),
        "candidatas": e5._tabela(
            [
                {"candidata": n, "companhias": comp_c, "componentes": precisoes[n][1], "precisao_5": precisoes[n][0]}
                for n in cand
            ]
        ),
        "escolhida": escolhida,
        "medida": e5._tabela(medida),
        "criterio": {
            "dr_decis_topo_5_limite_inferior": None if esc is None else esc["dr_decis_topo_5_limite_inferior"],
            "dif_precisao_5_limite_inferior": None if esc is None else esc["dif_precisao_5_limite_inferior"],
            "acrescenta": bool(acrescenta),
            "nenhum_entrou": escolhida is None,
        },
    }


# ---- as descrições escritas antes ----


def excluidas_pelo_caixa(s: pd.DataFrame, situacao: np.ndarray) -> dict[str, Any]:
    """As empresa-anos que saem do R4 porque o caixa não bate na tolerância estrita, contadas à parte: quantas, de
    quantas companhias, e a taxa do desfecho nelas e nas demais avaliadas, em 2011 a 2024 e em 2018 a 2024."""
    y = s.positiva.to_numpy(bool)
    celulas, suprimidas = [], 0
    for janela, anos in (("2011_2024", list(e5.TODOS)), ("2018_2024", list(e5.MEDIDA))):
        no = s.exercicio.isin(anos).to_numpy()
        fora = no & (situacao == "caixa_nao_bate")
        resto = no & ~fora
        comp = int(s.cd_cvm[fora].nunique())
        if comp < MINIMO_SETOR:
            suprimidas += 1
            continue
        celulas.append(
            {
                "exercicios": janela,
                "companhias": comp,
                "empresa_anos": int(fora.sum()),
                "positivas": int((fora & y).sum()),
                "taxa": float(y[fora].mean()),
                "taxa_das_demais": float(y[resto].mean()),
                "empresa_anos_das_demais": int(resto.sum()),
            }
        )
    return {"celulas": celulas, "celulas_em_outros": 0, "celulas_suprimidas": suprimidas}


def descricao_r1(s: pd.DataFrame, partes: pd.DataFrame) -> dict[str, Any]:
    """O R1: a participação média de cada linha nas fontes e nos usos, com e sem o desfecho, em 2011 a 2024."""
    y = s.positiva.to_numpy(bool)
    tem = partes.notna().any(axis=1).to_numpy()
    celulas: list[dict[str, Any]] = []
    for grupo, m in (("com_o_desfecho", tem & y), ("sem_o_desfecho", tem & ~y)):
        celulas.append(
            {
                "grupo": grupo,
                "companhias": int(s.cd_cvm[m].nunique()),
                "empresa_anos": int(m.sum()),
                **{c: float(partes[c].to_numpy(float)[m].mean()) for c in partes.columns},
            }
        )
    ok = [c for c in celulas if c["companhias"] >= MINIMO_SETOR]
    return {"celulas": ok, "celulas_em_outros": 0, "celulas_suprimidas": len(celulas) - len(ok)}


def cobertura(s: pd.DataFrame, sn: Mapping[str, Mapping[str, np.ndarray]], r5_ii: np.ndarray) -> dict[str, Any]:
    """Quantas avaliadas têm cada componente e quantas estão em alerta, por exercício; as células em "outros"; e quantas
    têm a segunda parte do R5 (o caixa dos 10-Q)."""
    celulas = []
    for ano, g in s.groupby("exercicio"):
        i = g.index.to_numpy()
        cel: dict[str, Any] = {"exercicio": int(ano), "companhias": int(g.cd_cvm.nunique()), "empresa_anos": len(g)}
        for n in SINAIS:
            cel[n] = int((~np.isnan(sn[n]["valor"][i])).sum())
            cel[f"{n}_alerta"] = int(sn[n]["alerta"][i].sum())
        cel["R5_ii"] = int((~np.isnan(r5_ii[i])).sum())
        celulas.append(cel)
    outros = {}
    for n in SINAIS:
        c = sn[n]["celula"]
        em = np.array([x.endswith("|outros") for x in c])
        outros[n] = {"empresa_anos_em_outros": int(em.sum()), "quantas_celulas": int(len({x for x in c if x}))}
    return {"por_exercicio": {"celulas": celulas, "celulas_em_outros": 0, "celulas_suprimidas": 0}, "outros": outros}


# ---- a execução ----


def m_da_variante_d(t: pd.DataFrame, inter: pd.DataFrame) -> np.ndarray:
    """O M-score da variante (d) do US-EXP-008 em cada linha da tabela, casado pela ordem das não financeiras (a mesma
    em que o US-EXP-008 gravou a tabela intermediária); recusa se o CIK ou o exercício não casarem."""
    nf = (t.amostra == NF).to_numpy()
    if len(inter) != int(nf.sum()) or not (
        (inter.cik.to_numpy(np.int64) == t.cd_cvm[nf].to_numpy(np.int64)).all()
        and (inter.exercicio.to_numpy(np.int64) == t.exercicio[nf].to_numpy(np.int64)).all()
    ):
        raise SystemExit(f"{ID}: a tabela intermediária do US-EXP-008 não casa com as não financeiras da tabela")
    out = np.full(len(t), np.nan)
    out[nf] = inter.m_d.to_numpy(float)
    return out


def no_universo(valores: pd.DataFrame, s: pd.DataFrame, coluna: str) -> np.ndarray:
    """Uma coluna dos valores (indexados pela linha da tabela) nas empresa-anos do universo, pela linha de origem."""
    return valores.loc[s.linha.to_numpy(), coluna].to_numpy(float)


def rodar(caminho_ficha: Path) -> int:
    ficha = registro.le(caminho_ficha)
    r, semente = int(ficha["reamostragens"]), int(ficha["semente"])
    inicio = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    origem = procedencia.arquivo("tabela_eua")
    sub = procedencia.arquivo("submissions")
    t = reserva.le_tabela(COLUNAS, usa_desfecho=True, caminho=origem.caminho)
    s = e8.no_universo(t)
    if problemas := e5.confere_registrado(s):
        print(f"{ID}: o universo ou as DR não batem com o resultado registrado; nada é medido: {problemas}")
        return 1
    nf = t[t.amostra == NF]
    num = reserva.le_tags(TAGS, entregas=set(nf.versao.dropna()))
    print(f"{ID}: 10-K lidos")
    tabela: dict[str, list[str]] = {}
    for cik, periodo in zip(nf.cd_cvm, nf.periodo, strict=True):
        if (d := eua_03._data(periodo)) is not None:
            tabela.setdefault(str(int(cik)), []).append(d)
    num_q, indice_q = reserva.le_tags_10q(TAGS_10Q, tabela)
    print(f"{ID}: 10-Q lidos")
    valores = calcula(nf, mapa.valores_do_mapa(num), eua_03.valores_das_tags(num, NOVAS), trimestres(indice_q, num_q))
    inter, sha_d = reserva.le_intermediario(e8.INTERMEDIARIA)
    m_d = m_da_variante_d(t, inter)[s.linha.to_numpy()]
    cols = ("R2a", "R2b", "R3_bruto", "crescimento_receita", "R4", "R5_i", "R5_ii", "R6", "z2")
    v = {c: no_universo(valores, s, c) for c in cols}
    situacao = valores.loc[s.linha.to_numpy(), "situacao_r4"].to_numpy(object)
    sn = sinais(s, v)
    dec = e5.decis(s, "alavancagem")
    dec_z = e5.decis(s.assign(z2=v["z2"]), "z2")
    hist = e5.historico_402(s, reserva.datas_dos_8k_com_4_02(sub.caminho))
    alertas = {n: sn[n]["alerta"] for n in SINAIS} | {"v1": s.em_alerta.to_numpy(bool)}
    parte_a = e5.parte_a(s, dec, alertas, r, semente)
    parte_a_z = e5.parte_a(s, dec_z, alertas, r, semente)
    print(f"{ID}: parte A pronta")
    b = parte_b(s, dec, dec_z, sn, hist, e8.c1(s), m_d, r, semente)
    if problemas := e8.confere_c1({"medida": b["medida"]}, json.loads(e8.RESULTADO_005.read_text(encoding="utf-8"))):
        print(f"{ID}: {problemas}; nada é gravado")
        return 1
    partes_r1 = valores.loc[s.linha.to_numpy(), [c for c in valores.columns if c.startswith(("fonte_", "uso_"))]]
    resultado: dict[str, Any] = {
        "id": ID,
        "versao_da_ficha": VERSAO,
        "rotulo": ficha["rotulo"],
        "usa_desfecho": True,
        "universo": {"empresa_anos": len(s), "companhias": int(s.cd_cvm.nunique()), "positivas": int(s.positiva.sum())},
        "cobertura": cobertura(s, sn, v["R5_ii"]),
        "parte_a": {
            "alavancagem": parte_a["regras_e_sinais"],
            "z2": {
                "celulas": [
                    {k: c[k] for k in ("regra", "companhias", "dr_decis", "dr_decis_limite_inferior", "decis_fora")}
                    for c in parte_a_z["regras_e_sinais"]["celulas"]
                ],
                "celulas_em_outros": 0,
                "celulas_suprimidas": 0,
            },
            "z2_calculavel": int((~np.isnan(v["z2"])).sum()),
        },
        "parte_b": b,
        "excluidas_pelo_caixa": excluidas_pelo_caixa(s, situacao),
        "r1": descricao_r1(s, partes_r1.reset_index(drop=True)),
        "situacao_r4": {k: int((situacao == k).sum()) for k in sorted(set(situacao.tolist()))},
        "divisao_no_tempo": {
            "escolha": [e5.ESCOLHA.start, e5.ESCOLHA.stop - 1],
            "intervalo": e5.INTERVALO,
            "medida": [e5.MEDIDA.start, e5.MEDIDA.stop - 1],
        },
    }
    entradas = {
        "tabela_eua": {"sha256": origem.sha256, "origem": origem.origem},
        "submissions": {"sha256": sub.sha256, "origem": sub.origem},
        "fsds": {
            "sha256": procedencia.sha_registrado("fsds"),
            "origem": "local",
            "trimestres": len(reserva.TRIMESTRES),
        },
        "intermediaria_us_exp_008": {"sha256": sha_d, "origem": "local"},
    }
    resultado["execucao"] = e8._execucao(inicio, semente, r, entradas)
    saida.grava_intermediario(valores.assign(linha=valores.index), INTERMEDIARIA)
    destino = saida.grava(resultado, registro.resultado_de(ficha))
    gera_documentos()
    print(f"{ID}: resultado gravado em {destino.relative_to(RAIZ)}")
    return 0


# ---- o documento gerado do resultado (PT e EN) ----


def _sim(x: bool, r: Mapping[str, str]) -> str:
    return r["sim"] if x else r["nao"]


def documento(res: Mapping[str, Any], lang: str) -> str:
    from chiocca.laboratorio.eua.us_exp_006_v2_textos import NOMES, ROTULOS

    r, nomes = ROTULOS[lang], NOMES[lang]
    n, pct, pp = (lambda x: e5._n(x, lang)), (lambda x: e5._pct(x, lang)), (lambda x: e5._pp(x, lang))
    nome = lambda x: str(nomes.get(x, x))  # noqa: E731
    u, a, b = res["universo"], res["parte_a"], res["parte_b"]
    linhas = [
        f"# {r['titulo']}",
        "",
        "> " + r["aviso"].format(id=res["id"], v=res["versao_da_ficha"]),
        "",
        r["universo"].format(ea=n(u["empresa_anos"]), c=n(u["companhias"]), p=n(u["positivas"])),
        "",
        f"## {r['parte_a']}",
        "",
        r["parte_a_nota"].format(z=n(a["z2_calculavel"])),
        "",
        f"| {r['regra']} | {r['em_alerta']} | {r['dr']} | {r['li']} | {r['dr_decis']} | {r['li']} | {r['dr_z2']} | "
        f"{r['li']} |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    z = {c["regra"]: c for c in a["z2"]["celulas"]}
    for c in a["alavancagem"]["celulas"]:
        cz = z[c["regra"]]
        linhas.append(
            f"| {nome(c['regra'])} | {n(c['em_alerta'])} | {pp(c['dr'])} | {pp(c['dr_limite_inferior'])} | "
            f"{pp(c['dr_decis'])} | {pp(c['dr_decis_limite_inferior'])} | {pp(cz['dr_decis'])} | "
            f"{pp(cz['dr_decis_limite_inferior'])} |"
        )
    e, m = b["escolha"], b["medida_periodo"]
    linhas += [
        "",
        f"## {r['parte_b']}",
        "",
        r["escolha_nota"].format(ea=n(e["empresa_anos"]), c=n(e["companhias"]), p=n(e["positivas"])),
        "",
        f"| {r['componente']} | {r['em_alerta']} | {r['dr_decis']} | {r['li']} | {r['entrou']} |",
        "| --- | ---: | ---: | ---: | --- |",
    ]
    for c in b["passo_1"]["celulas"]:
        linhas.append(
            f"| {nome(c['componente'])} | {n(c['em_alerta'])} | {pp(c['dr_decis'])} | "
            f"{pp(c['dr_decis_limite_inferior'])} | {_sim(c['entrou'], r)} |"
        )
    linhas += ["", f"| {r['candidata']} | {r['componentes']} | {r['precisao_5']} |", "| --- | ---: | ---: |"]
    linhas += [
        f"| {nome(c['candidata'])} | {c['componentes']} | {pct(c['precisao_5'])} |" for c in b["candidatas"]["celulas"]
    ]
    if not b["candidatas"]["celulas"]:
        linhas.append(f"| {r['nenhuma']} | — | — |")
    esc = b["escolhida"]
    linhas += [
        "",
        r["escolhida"].format(x=nome(esc)) if esc else r["nenhum_entrou"],
        "",
        r["medida_nota"].format(ea=n(m["empresa_anos"]), c=n(m["companhias"]), p=n(m["positivas"])),
        "",
        f"| {r['ordenacao']} | {r['precisao']} 1% | {r['precisao']} 5% | {r['precisao']} 10% | {r['lift']} 5% | "
        f"{r['dif']} | {r['li']} | {r['dr_decis_topo']} | {r['li']} |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for c in b["medida"]["celulas"]:
        linhas.append(
            f"| {nome(c['ordenacao'])} | {pct(c['precisao_1%'])} | {pct(c['precisao_5%'])} | "
            f"{pct(c['precisao_10%'])} | {e5._f(c['lift_5%'], lang, 2)} | "
            f"{pp(c.get('dif_precisao_5_contra_alavancagem'))} | {pp(c.get('dif_precisao_5_limite_inferior'))} | "
            f"{pp(c.get('dr_decis_topo_5'))} | {pp(c.get('dr_decis_topo_5_limite_inferior'))} |"
        )
    escc = next((c for c in b["medida"]["celulas"] if c["ordenacao"] == "escolhida"), None)
    if escc is not None:
        linhas += [
            "",
            r["z2_escolhida"].format(
                d=pp(escc["dr_decis_z2_topo_5"]), l=pp(escc["dr_decis_z2_topo_5_limite_inferior"])
            ),
        ]
    cr = b["criterio"]
    linhas += ["", r["acrescenta"] if cr["acrescenta"] else r["nao_acrescenta"], "", f"## {r['descricoes']}", ""]
    linhas += [
        r["caixa_nota"],
        "",
        f"| {r['periodo']} | {r['ea']} | {r['comp']} | {r['taxa']} | {r['taxa_demais']} |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for c in res["excluidas_pelo_caixa"]["celulas"]:
        linhas.append(
            f"| {nome(c['exercicios'])} | {n(c['empresa_anos'])} | {n(c['companhias'])} | {pct(c['taxa'])} | "
            f"{pct(c['taxa_das_demais'])} |"
        )
    sit = res["situacao_r4"]
    linhas += ["", r["situacao_r4"] + " " + "; ".join(f"{nome(k)}: {n(x)}" for k, x in sit.items()) + "."]
    linhas += [
        "",
        r["r1_nota"],
        "",
        f"| {r['linha']} | " + " | ".join(nome(c["grupo"]) for c in res["r1"]["celulas"]) + " |",
        "| --- | " + " | ".join("---:" for _ in res["r1"]["celulas"]) + " |",
    ]
    if res["r1"]["celulas"]:
        for k in [x for x in res["r1"]["celulas"][0] if x.startswith(("fonte_", "uso_"))]:
            linhas.append(f"| {nome(k)} | " + " | ".join(pct(c[k]) for c in res["r1"]["celulas"]) + " |")
    cob = res["cobertura"]
    linhas += [
        "",
        r["cobertura_nota"],
        "",
        f"| {r['exercicio']} | {r['ea']} | " + " | ".join(nome(x) for x in SINAIS) + f" | {r['r5_ii']} |",
        "| --- | ---: | " + " | ".join("---:" for _ in SINAIS) + " | ---: |",
    ]
    for c in cob["por_exercicio"]["celulas"]:
        linhas.append(
            f"| {c['exercicio']} | {n(c['empresa_anos'])} | "
            + " | ".join(f"{n(c[x])} ({n(c[x + '_alerta'])})" for x in SINAIS)
            + f" | {n(c['R5_ii'])} |"
        )
    linhas += [
        "",
        r["outros_nota"]
        + " "
        + "; ".join(
            f"{nome(x)}: {n(o['empresa_anos_em_outros'])} {r['de']} {n(o['quantas_celulas'])} {r['celulas']}"
            for x, o in cob["outros"].items()
        )
        + ".",
        "",
    ]
    return "\n".join(linhas)


# ---- o relatório curto (PT e EN), gerado do resultado ----

RELATORIOS = {"pt": registro.RELATORIOS / f"{ID}-v{VERSAO}.md", "en": registro.RELATORIOS_EN / f"{ID}-v{VERSAO}.md"}
DR_REGISTRADA_DO_V1 = 0.01446388114171934  # a DR dentro dos decis do v1 em 2011 a 2024 (US-EXP-005)
ORDEM_DA_PARTE_A = ["R2a", "R6", "R4", "R2b"]


def premissas_da_leitura(res: Mapping[str, Any]) -> list[str]:
    """As afirmações do relatório curto que não são só números, conferidas no resultado. A leitura foi escrita para
    este resultado: se uma premissa falhar, o relatório não é gerado."""
    a = {c["regra"]: c for c in res["parte_a"]["alavancagem"]["celulas"]}
    z = {c["regra"]: c for c in res["parte_a"]["z2"]["celulas"]}
    b = res["parte_b"]
    med = {c["ordenacao"]: c for c in b["medida"]["celulas"]}
    passo = {c["componente"]: c for c in b["passo_1"]["celulas"]}
    r1 = {c["grupo"]: c for c in res["r1"]["celulas"]}
    com, sem = r1.get("com_o_desfecho", {}), r1.get("sem_o_desfecho", {})
    positivos = [n for n in SINAIS if e5._positivo(a[n]["dr_decis_limite_inferior"])]
    cond = {
        "quatro acima de zero, na ordem R2a, R6, R4, R2b": sorted(positivos, key=lambda n: -a[n]["dr_decis"])
        == ORDEM_DA_PARTE_A,
        "o R3 e o R5 abaixo de zero": a["R3"]["dr_decis"] < 0 and a["R5"]["dr_decis"] < 0,
        "nos decis do Z'', a mesma ordem e valores menores": sorted(positivos, key=lambda n: -z[n]["dr_decis"])
        == ORDEM_DA_PARTE_A
        and all(z[n]["dr_decis"] < a[n]["dr_decis"] for n in positivos),
        "só o R2a entrou, o R2b por pouco": [n for n in SINAIS if passo[n]["entrou"]] == ["R2a"]
        and -0.001 < (passo["R2b"]["dr_decis_limite_inferior"] or 0.0) <= 0,
        "a escolhida é o R2a, sem combinação": b["escolhida"] == "R2a" and len(b["candidatas"]["celulas"]) == 1,
        "falha a precisão e passa a DR": not b["criterio"]["acrescenta"]
        and not e5._positivo(b["criterio"]["dif_precisao_5_limite_inferior"])
        and e5._positivo(b["criterio"]["dr_decis_topo_5_limite_inferior"]),
        "o R2a acima da C1, da (d), do histórico e do v1": med["escolhida"]["precisao_5%"]
        > med["c1"]["precisao_5%"]
        > med["d"]["precisao_5%"]
        > med["historico_402"]["precisao_5%"]
        > med["v1"]["precisao_5%"],
        "a DR do topo parecida com a da C1": abs(med["escolhida"]["dr_decis_topo_5"] - med["c1"]["dr_decis_topo_5"])
        < 0.01,
        "as excluídas pelo caixa parecidas com as demais": all(
            abs(c["taxa"] - c["taxa_das_demais"]) < 0.01 for c in res["excluidas_pelo_caixa"]["celulas"]
        ),
        "o R1 nas direções descritas": bool(com and sem)
        and com["fonte_emissao_de_acoes"] > sem["fonte_emissao_de_acoes"]
        and com["fonte_caixa_operacional"] < sem["fonte_caixa_operacional"]
        and com["uso_caixa_operacional"] > sem["uso_caixa_operacional"]
        and com["uso_recompra_de_acoes"] < sem["uso_recompra_de_acoes"],
        "o v1 igual ao registrado": abs(a["v1"]["dr_decis"] - DR_REGISTRADA_DO_V1) < 1e-12,
    }
    return [k for k, ok in cond.items() if not ok]


def relatorio(res: Mapping[str, Any], lang: str) -> str:
    """O relatório curto do US-EXP-006 v2, com os números do JSON do resultado."""
    from chiocca.laboratorio.eua.us_exp_006_v2_textos import TEXTO_DO_RELATORIO

    if falhas := premissas_da_leitura(res):
        raise ValueError("a leitura do relatório não vale para este resultado: " + "; ".join(falhas))
    n, pp, pct = (lambda x: e5._n(x, lang)), (lambda x: e5._pp(x, lang)), (lambda x: e5._pct(x, lang))
    u = res["universo"]
    a = {c["regra"]: c for c in res["parte_a"]["alavancagem"]["celulas"]}
    z = {c["regra"]: c for c in res["parte_a"]["z2"]["celulas"]}
    b = res["parte_b"]
    med = {c["ordenacao"]: c for c in b["medida"]["celulas"]}
    passo = {c["componente"]: c for c in b["passo_1"]["celulas"]}
    ex = {c["exercicios"]: c for c in res["excluidas_pelo_caixa"]["celulas"]}
    r1 = {c["grupo"]: c for c in res["r1"]["celulas"]}
    com, sem = r1["com_o_desfecho"], r1["sem_o_desfecho"]
    cob = {k: sum(c[k] for c in res["cobertura"]["por_exercicio"]["celulas"]) for k in ("R3", "R5")}
    esc = med["escolhida"]
    rotulos = {"2a": "R2a", "6": "R6", "4": "R4", "2b": "R2b", "3": "R3", "5": "R5"}
    f = {
        "ea": n(u["empresa_anos"]),
        "c": n(u["companhias"]),
        "p": n(u["positivas"]),
        "v1": pp(a["v1"]["dr_decis"]),
        "v1l": pp(a["v1"]["dr_decis_limite_inferior"]),
        **{f"a{k}": pp(a[x]["dr_decis"]) for k, x in rotulos.items()},
        **{f"l{k}": pp(a[x]["dr_decis_limite_inferior"]) for k, x in rotulos.items()},
        "z2a": pp(z["R2a"]["dr_decis"]),
        "zl2a": pp(z["R2a"]["dr_decis_limite_inferior"]),
        "e2a": pp(passo["R2a"]["dr_decis"]),
        "el2a": pp(passo["R2a"]["dr_decis_limite_inferior"]),
        "el2b": pp(passo["R2b"]["dr_decis_limite_inferior"]),
        "p5": pct(esc["precisao_5%"]),
        "pa": pct(med["alavancagem"]["precisao_5%"]),
        "dif": pp(esc["dif_precisao_5_contra_alavancagem"]),
        "difl": pp(esc["dif_precisao_5_limite_inferior"]),
        "drd": pp(esc["dr_decis_topo_5"]),
        "drdl": pp(esc["dr_decis_topo_5_limite_inferior"]),
        "pc1": pct(med["c1"]["precisao_5%"]),
        "pd": pct(med["d"]["precisao_5%"]),
        "ph": pct(med["historico_402"]["precisao_5%"]),
        "pv1": pct(med["v1"]["precisao_5%"]),
        "c1d": pp(med["c1"]["dr_decis_topo_5"]),
        "c1l": pp(med["c1"]["dr_decis_topo_5_limite_inferior"]),
        "z": pp(esc["dr_decis_z2_topo_5"]),
        "zl": pp(esc["dr_decis_z2_topo_5_limite_inferior"]),
        "x": n(ex["2011_2024"]["empresa_anos"]),
        "xc": n(ex["2011_2024"]["companhias"]),
        "xt": pct(ex["2011_2024"]["taxa"]),
        "xd": pct(ex["2011_2024"]["taxa_das_demais"]),
        "xp": n(ex["2011_2024"]["positivas"]),
        "yt": pct(ex["2018_2024"]["taxa"]),
        "yd": pct(ex["2018_2024"]["taxa_das_demais"]),
        "f1": pct(com["fonte_emissao_de_acoes"]),
        "f0": pct(sem["fonte_emissao_de_acoes"]),
        "o1": pct(com["fonte_caixa_operacional"]),
        "o0": pct(sem["fonte_caixa_operacional"]),
        "n1": pct(com["uso_caixa_operacional"]),
        "n0": pct(sem["uso_caixa_operacional"]),
        "r1": pct(com["uso_recompra_de_acoes"]),
        "r0": pct(sem["uso_recompra_de_acoes"]),
        "r5": n(cob["R5"]),
        "r3": n(cob["R3"]),
    }
    return TEXTO_DO_RELATORIO[lang].format(**f)


def gera_documentos(resultado: Path | None = None) -> list[Path]:
    caminho = resultado or registro.RESULTADOS / f"{ID}-v{VERSAO}.json"
    res = json.loads(caminho.read_text(encoding="utf-8"))
    feitos = [saida.grava_documento(documento(res, lang), destino) for lang, destino in DOCUMENTOS.items()]
    return feitos + [saida.grava_documento(relatorio(res, lang), destino) for lang, destino in RELATORIOS.items()]


if __name__ == "__main__":
    if sys.argv[1:] == ["--documentos"]:
        for p in gera_documentos():
            print(p.relative_to(RAIZ))
    else:
        print(__doc__)
