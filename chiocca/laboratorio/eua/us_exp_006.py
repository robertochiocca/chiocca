"""US-EXP-006 v1: a cobertura do rastro do dinheiro (ficha docs/laboratorio/experimentos/US-EXP-006-v1.json,
aprovada por Roberto em 30/11/2026 com ajustes). Exploratório, não registrado; não usa o desfecho.

Conta, para cada componente do rastro (docs/rastro-do-dinheiro.md, seção 2), em quantas empresa-anos não financeiras de
2011 a 2024 ele é calculável, no total, por exercício e por setor; a conferência do caixa da DFC com o do balanço, com
duas tolerâncias e as diferenças explicadas pelo caixa restrito; os explicadores; e, entre as que não têm o componente,
a conta que falta. Nenhum valor de componente é publicado, só contagens. Os 10-Q do R5 passam pela reserva estendida
(`reserva.le_tags_10q`).

Uso: python -m chiocca.laboratorio.eua US-EXP-006 --rodar
     python -m chiocca.laboratorio.eua.us_exp_006 --documentos
"""

from __future__ import annotations

import json
import platform
import sys
from collections.abc import Mapping
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

from chiocca.base import RAIZ
from chiocca.eua import mapa
from chiocca.laboratorio import procedencia, registro, reserva, saida
from chiocca.laboratorio.eua import eua_03
from chiocca.laboratorio.eua import us_exp_005 as e5

ID, VERSAO = "US-EXP-006", 1
NF = "nao_financeira"
COMPONENTES = ("R1", "R2a", "R2b", "R3", "R4", "R5", "R6")
PRIMEIRO_R6 = 2012
HISTORICO, MINIMO_HISTORICO = 3, 2  # 2 dos 3 exercícios anteriores
MINIMO_R4, MINIMO_R6 = 4, 5
MILHAR, ESTRITA, LARGA = 1_000.0, 0.001, 0.01
CAIXA, CAIXA_RESTRITO = (
    "CashAndCashEquivalentsAtCarryingValue",
    "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents",
)
VARIACAO_CAIXA = (
    "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalentsPeriodIncreaseDecreaseIncludingExchangeRateEffect",
    "CashAndCashEquivalentsPeriodIncreaseDecrease",
)
ESTOQUES = "InventoryNet"
FLUXOS = {
    "recebiveis": ("IncreaseDecreaseInAccountsReceivable",),
    "estoques": ("IncreaseDecreaseInInventories",),
    "fornecedores": ("IncreaseDecreaseInAccountsPayable",),
    "imobilizado": ("PaymentsToAcquirePropertyPlantAndEquipment",),
    "divida": ("ProceedsFromIssuanceOfLongTermDebt", "RepaymentsOfLongTermDebt"),
}
CAPEX, SOFTWARE = "PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToDevelopSoftware"
INVESTIMENTO = (
    CAPEX,
    SOFTWARE,
    "ProceedsFromSaleOfPropertyPlantAndEquipment",
    "PaymentsToAcquireBusinessesNetOfCashAcquired",
)
FINANCIAMENTO = (
    "ProceedsFromIssuanceOfLongTermDebt",
    "RepaymentsOfLongTermDebt",
    "ProceedsFromIssuanceOfCommonStock",
    "PaymentsOfDividends",
    "PaymentsForRepurchaseOfCommonStock",
)
# Os explicadores (seção 3 do desenho), com a lista final escrita antes de contar.
EXPLICADORES: dict[str, tuple[tuple[str, bool], ...]] = {
    "aquisicao_ou_venda": (
        ("PaymentsToAcquireBusinessesNetOfCashAcquired", True),
        ("ProceedsFromDivestitureOfBusinessesNetOfCashDivested", True),
    ),
    "cambio": (
        ("EffectOfExchangeRateOnCashAndCashEquivalents", True),
        ("EffectOfExchangeRateOnCashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents", True),
    ),
    "descontinuadas": (
        ("CashProvidedByUsedInOperatingActivitiesDiscontinuedOperations", True),
        ("CashProvidedByUsedInInvestingActivitiesDiscontinuedOperations", True),
        ("CashProvidedByUsedInFinancingActivitiesDiscontinuedOperations", True),
        ("AssetsOfDisposalGroupIncludingDiscontinuedOperation", False),
        ("LiabilitiesOfDisposalGroupIncludingDiscontinuedOperation", False),
    ),
    "nao_caixa": (
        ("DebtConversionConvertedInstrumentAmount1", True),
        ("StockIssued1", True),
        ("NoncashOrPartNoncashAcquisitionValueOfAssetsAcquired1", True),
    ),
    "juros_capitalizados": (("InterestPaidCapitalized", True),),
}
ANOS_DE_ADOCAO = (2018, 2019)  # caixa restrito na DFC (2018) e ASC 842 (2019)
DIAS_DE_UM_EXERCICIO = (350, 380)
NOVAS = frozenset(
    {
        CAIXA,
        CAIXA_RESTRITO,
        ESTOQUES,
        *VARIACAO_CAIXA,
        *(t for v in FLUXOS.values() for t in v),
        *INVESTIMENTO,
        *FINANCIAMENTO,
        *eua_03.TOTAL_DIVIDA,
        *eua_03.CORRENTE_DIVIDA,
        *(t for v in EXPLICADORES.values() for t, _ in v),
    }
)
TAGS = tuple(sorted(mapa.TAGS_DO_MAPA | NOVAS))
RECEITA_10Q = mapa.RECEITA
COLUNAS = ["cd_cvm", "amostra", "avaliada", "sic", "versao", "periodo", "data_anterior", "mscore"]
INTERMEDIARIA = f"{ID}-v{VERSAO}_empresa_anos.csv"
DOCUMENTOS = {
    "pt": registro.RESULTADOS / f"{ID}-v{VERSAO}.md",
    "en": RAIZ / "docs" / "en" / "lab" / "results" / f"{ID}-v{VERSAO}.md",
}

Valores = Mapping[tuple[str, str, str], float]


# ---- as peças, testadas com dados sintéticos ----


def _v(v: Valores, tag: str, data: str | None, fluxo: bool) -> float | None:
    return None if data is None else v.get((tag, data, "4" if fluxo else "0"))


def _alguma(v: Valores, tags: tuple[str, ...], data: str | None, fluxo: bool) -> float | None:
    return next((x for t in tags if (x := _v(v, t, data, fluxo)) is not None), None)


def tolerancia(ativo: float, tipo: str) -> float:
    """A tolerância do caixa: estrita, o maior entre US$ 1 mil e 0,1% do ativo; larga, 1% do ativo."""
    return max(MILHAR, ESTRITA * abs(ativo)) if tipo == "estrita" else LARGA * abs(ativo)


def caixa(v: Valores, t: str | None, t1: str | None, ativo: float | None) -> dict[str, str]:
    """A conferência do caixa nas duas tolerâncias: o caixa final da DFC (o inicial mais a variação do período) contra o
    caixa do balanço sem o restrito; se não bate, contra o caixa com o restrito (a definição que muda em 2018)."""
    restrito = _v(v, CAIXA_RESTRITO, t, False) is not None and _v(v, CAIXA_RESTRITO, t1, False) is not None
    inicio = _v(v, CAIXA_RESTRITO if restrito else CAIXA, t1, False)
    variacao = _alguma(v, VARIACAO_CAIXA, t, True)
    sem, com = _v(v, CAIXA, t, False), _v(v, CAIXA_RESTRITO, t, False)
    out = {}
    for tipo in ("estrita", "larga"):
        if inicio is None or variacao is None or ativo is None or (sem is None and com is None):
            out[tipo] = "falta"
            continue
        fim, tol = inicio + variacao, tolerancia(ativo, tipo)
        if sem is not None and abs(fim - sem) <= tol:
            out[tipo] = "bate"
        elif com is not None and abs(fim - com) <= tol:
            out[tipo] = "explicada_pelo_restrito"
        else:
            out[tipo] = "nao_bate"
    return out


def divida_lp(c: Mapping[str, float | None], vn: Valores, data: str | None) -> float | None:
    """A dívida de longo prazo do mapa ou, se faltar, a do grupo 1 do EUA-03 (a total menos a corrente)."""
    if c["emprestimos_lp"] is not None:
        return c["emprestimos_lp"]
    if data is None:
        return None
    total = eua_03._primeiro(vn, eua_03.TOTAL_DIVIDA, data, False)
    corrente = eua_03._primeiro(vn, eua_03.CORRENTE_DIVIDA, data, False)
    return 0.0 if total == 0 else (total - corrente if total is not None and corrente is not None else None)


def contas_do_r4(
    c_t: Mapping[str, float | None], c_t1: Mapping[str, float | None], vn: Valores, t: str | None, t1: str | None
) -> dict[str, bool]:
    """Para cada uma das seis contas do R4, se há o saldo em t e t−1 e o fluxo da DFC em t."""
    saldo = {
        "recebiveis": (c_t["contas_a_receber"], c_t1["contas_a_receber"]),
        "estoques": (_v(vn, ESTOQUES, t, False), _v(vn, ESTOQUES, t1, False)),
        "fornecedores": (c_t["fornecedores"], c_t1["fornecedores"]),
        "imobilizado": (c_t["imobilizado"], c_t1["imobilizado"]),
        "divida": (divida_lp(c_t, vn, t), divida_lp(c_t1, vn, t1)),
        "caixa": (_v(vn, CAIXA, t, False), _v(vn, CAIXA, t1, False)),
    }
    fluxo = {k: _alguma(vn, tags, t, True) is not None for k, tags in FLUXOS.items()}
    fluxo["caixa"] = _alguma(vn, VARIACAO_CAIXA, t, True) is not None
    return {k: a is not None and b is not None and fluxo[k] for k, (a, b) in saldo.items()}


def componentes_do_ano(
    vm: Valores, vn: Valores, t: str | None, t1: str | None
) -> tuple[dict[str, bool], dict[str, list[str]], dict[str, str], dict[str, bool]]:
    """Os componentes que só dependem do 10-K de t (R1, R2a, R2b e R4) e o que falta em cada um; a conferência do caixa;
    e, para o R3 e o R5, se o ano tem o investimento e a receita."""
    c_t, c_t1 = mapa.contas(vm, t)[0], mapa.contas(vm, t1)[0]
    falta: dict[str, list[str]] = {}

    def precisa(nome: str, contas: dict[str, Any]) -> bool:
        faltam = [k for k, x in contas.items() if x is None or x is False]
        falta[nome] = faltam
        return not faltam

    ok = {
        "R1": precisa(
            "R1",
            {
                "caixa_operacional": c_t["caixa_operacional"],
                "investimento": _alguma(vn, INVESTIMENTO, t, True),
                "financiamento": _alguma(vn, FINANCIAMENTO, t, True),
            },
        ),
        "R2a": precisa(
            "R2a",
            {
                "fornecedores_t": c_t["fornecedores"],
                "fornecedores_t1": c_t1["fornecedores"],
                "custo_t": c_t["custo_vendas"],
                "custo_t1": c_t1["custo_vendas"],
                "ativo_t": c_t["ativo_total"],
                "ativo_t1": c_t1["ativo_total"],
            },
        ),
        "R2b": precisa(
            "R2b",
            {
                "recebiveis_t": c_t["contas_a_receber"],
                "recebiveis_t1": c_t1["contas_a_receber"],
                "receita_t": c_t["receita_liquida"],
                "receita_t1": c_t1["receita_liquida"],
                "ativo_t": c_t["ativo_total"],
                "ativo_t1": c_t1["ativo_total"],
            },
        ),
    }
    cx = caixa(vn, t, t1, c_t["ativo_total"])
    r4 = contas_do_r4(c_t, c_t1, vn, t, t1)
    for tipo in ("estrita", "larga"):
        conferido = cx[tipo] in ("bate", "explicada_pelo_restrito")
        ok[f"R4_{tipo}"] = conferido and sum(r4.values()) >= MINIMO_R4
    falta["R4"] = [k for k, x in r4.items() if not x] + (
        [] if cx["larga"] in ("bate", "explicada_pelo_restrito") else ["caixa_conferido"]
    )
    base = {"investimento_e_receita": _v(vn, CAPEX, t, True) is not None and c_t["receita_liquida"] is not None}
    return ok, falta, cx, base


def explicadores(vn: Valores, t: str | None, exercicio: int, dias: int | None) -> dict[str, bool]:
    """Os explicadores presentes na empresa-ano (a lista da ficha, escrita antes de contar)."""
    out = {k: any(_v(vn, tag, t, fluxo) is not None for tag, fluxo in tags) for k, tags in EXPLICADORES.items()}
    out["ano_de_adocao"] = exercicio in ANOS_DE_ADOCAO
    out["mudanca_de_exercicio"] = dias is not None and not (DIAS_DE_UM_EXERCICIO[0] <= dias <= DIAS_DE_UM_EXERCICIO[1])
    return out


def contas_comuns_r6(c_original: Mapping[str, float | None], c_seguinte: Mapping[str, float | None]) -> int:
    """Quantas contas do mapa aparecem nas duas versões de t−1: no 10-K original de t−1 e na coluna de t−1 do 10-K de
    t."""
    return sum(1 for k, x in c_original.items() if x is not None and c_seguinte.get(k) is not None)


def tem_historico(anos_com: set[int], exercicio: int) -> bool:
    """Pelo menos 2 dos 3 exercícios anteriores com o que o componente pede."""
    return sum((exercicio - k) in anos_com for k in range(1, HISTORICO + 1)) >= MINIMO_HISTORICO


def trimestres_do_ano(indice_10q: pd.DataFrame, num_10q: pd.DataFrame) -> dict[tuple[str, str], bool]:
    """Para cada (CIK, fim do exercício), se há os 10-Q do Q1, do Q2 e do Q3, todos com a receita no próprio trimestre
    (qtrs 1) ou acumulada (qtrs 2 ou 3) na data do 10-Q."""
    com_receita = set()
    datas = dict(zip(indice_10q.adsh, indice_10q.period, strict=True))
    r = num_10q[num_10q.tag.isin(RECEITA_10Q) & num_10q.qtrs.isin(["1", "2", "3"])]
    for a, d in zip(r.adsh, r.ddate, strict=True):
        if datas.get(a) == d:
            com_receita.add(a)
    out: dict[tuple[str, str], set[str]] = {}
    for a, cik, fp, fim in zip(
        indice_10q.adsh, indice_10q.cik, indice_10q.fp, indice_10q.fim_do_exercicio, strict=True
    ):
        if a in com_receita:
            out.setdefault((str(cik), str(fim)), set()).add(str(fp))
    return {k: {"Q1", "Q2", "Q3"} <= v for k, v in out.items()}


def _dia(x: str | None) -> Any:
    from datetime import date

    return None if x is None else date(int(x[:4]), int(x[4:6]), int(x[6:8]))


def trimestres_por_empresa_ano(nf: pd.DataFrame, ok: Mapping[tuple[str, str], bool]) -> list[bool]:
    """Para cada empresa-ano, se há um exercício de 10-Q completo (Q1 a Q3 com a receita) da mesma companhia com o fim a
    até 10 dias da data de referência."""
    por_cik: dict[str, list[tuple[Any, bool]]] = {}
    for (cik, fim), v in ok.items():
        por_cik.setdefault(cik, []).append((_dia(fim), v))
    out = []
    for cik, periodo in zip(nf.cd_cvm, nf.periodo, strict=True):
        d = _dia(eua_03._data(periodo))
        cand = por_cik.get(str(int(cik)), [])
        out.append(d is not None and any(v and abs((f - d).days) <= reserva.FOLGA_DO_FIM_DO_EXERCICIO for f, v in cand))
    return out


def calcula(
    nf: pd.DataFrame, v_mapa: Mapping[str, Valores], v_novo: Mapping[str, Valores], trimestres: list[bool]
) -> pd.DataFrame:
    """Uma linha por empresa-ano não financeira, na ordem de `nf`, com cada componente calculável ou não, o que falta,
    a conferência do caixa e os explicadores."""
    linhas = []
    for r, q in zip(nf.itertuples(index=False), trimestres, strict=True):
        vm, vn = v_mapa.get(r.versao, {}), v_novo.get(r.versao, {})
        t, t1 = eua_03._data(r.periodo), eua_03._data(r.data_anterior)
        ok, falta, cx, base = componentes_do_ano(vm, vn, t, t1)
        dias = None if t is None or t1 is None else (_dia(t) - _dia(t1)).days
        c_t = mapa.contas(vm, t)[0]
        linhas.append(
            {
                "cik": int(r.cd_cvm),
                "exercicio": int(r.exercicio),
                "setor": None if pd.isna(r.sic) else str(int(float(r.sic))).zfill(4)[:2],
                "avaliada": bool(r.avaliada) if not pd.isna(r.avaliada) else False,
                "mscore": not pd.isna(r.mscore),
                **ok,
                "ano_r3": base["investimento_e_receita"],
                "ano_r5": bool(q) and c_t["receita_liquida"] is not None,
                "caixa_estrita": cx["estrita"],
                "caixa_larga": cx["larga"],
                **{f"exp_{k}": v for k, v in explicadores(vn, t, int(r.exercicio), dias).items()},
                **{f"falta_{k}": ",".join(v) for k, v in falta.items()},
            }
        )
    out = pd.DataFrame(linhas, index=nf.index)
    for comp, ano in (("R3", "ano_r3"), ("R5", "ano_r5")):
        com = out[out[ano]].groupby("cik").exercicio.apply(set).to_dict()
        hist = [tem_historico(com.get(c, set()), e) for c, e in zip(out.cik, out.exercicio, strict=True)]
        out[comp] = out[ano] & pd.Series(hist, index=out.index)
        out[f"falta_{comp}"] = [
            ",".join(([] if a else [f"{ano}_em_t"]) + ([] if h else ["historico"]))
            for a, h in zip(out[ano], hist, strict=True)
        ]
    out["R6"], out["falta_R6"] = r6(nf, v_mapa)
    return out


def r6(nf: pd.DataFrame, v_mapa: Mapping[str, Valores]) -> tuple[list[bool], list[str]]:
    """O R6 de cada empresa-ano (de 2012 em diante): o 10-K original de t−1 (a versão da empresa-ano anterior da mesma
    companhia na tabela, pública no corte dela) e a coluna de t−1 do 10-K de t, com pelo menos 5 contas do mapa nas
    duas."""
    anterior: dict[tuple[int, int], tuple[str, str | None]] = {}
    for r in nf.itertuples(index=False):
        anterior.setdefault((int(r.cd_cvm), int(r.exercicio)), (r.versao, eua_03._data(r.periodo)))
    ok, falta = [], []
    for r in nf.itertuples(index=False):
        if int(r.exercicio) < PRIMEIRO_R6:
            ok.append(False)
            falta.append("antes_de_2012")
            continue
        orig = anterior.get((int(r.cd_cvm), int(r.exercicio) - 1))
        t1 = eua_03._data(r.data_anterior)
        if orig is None or orig[1] is None:
            ok.append(False)
            falta.append("sem_10k_original")
            continue
        if t1 is None:
            ok.append(False)
            falta.append("sem_coluna_t1")
            continue
        n = contas_comuns_r6(
            mapa.contas(v_mapa.get(orig[0], {}), orig[1])[0], mapa.contas(v_mapa.get(r.versao, {}), t1)[0]
        )
        ok.append(n >= MINIMO_R6)
        falta.append("" if n >= MINIMO_R6 else "menos_de_5_contas")
    return ok, falta


# ---- as tabelas do resultado (só contagens) ----

LISTA = ("R1", "R2a", "R2b", "R3", "R4_estrita", "R4_larga", "R5", "R6")


def _conta(col: str) -> saida.Medida:
    return lambda g: int(g[col].astype(bool).sum())


def cobertura(linhas: pd.DataFrame) -> dict[str, Any]:
    medidas = {"empresa_anos": len, "mscore": _conta("mscore"), **{c: _conta(c) for c in LISTA}}
    universos = pd.concat(
        [linhas.assign(universo="nao_financeiras"), linhas[linhas.avaliada].assign(universo="avaliadas_pelo_v1")]
    )
    caixa_ = []
    for tipo in ("estrita", "larga"):
        col = f"caixa_{tipo}"
        caixa_.append(
            {
                "tolerancia": tipo,
                "companhias": int(linhas.cik.nunique()),
                **{k: int((linhas[col] == k).sum()) for k in ("bate", "nao_bate", "explicada_pelo_restrito", "falta")},
                "companhias_que_nao_batem": int(linhas.cik[linhas[col] == "nao_bate"].nunique()),
            }
        )
    expl = [c for c in linhas if c.startswith("exp_")]
    faltas: list[dict[str, Any]] = []
    for comp in ("R1", "R2a", "R2b", "R3", "R4", "R5", "R6"):
        col = "R4_larga" if comp == "R4" else comp
        sem = linhas[~linhas[col].astype(bool)]
        partes = sem[f"falta_{comp}"].fillna("").str.split(",")
        nomes = sorted({x for p in partes for x in p if x})
        faltas.append(
            {
                "componente": comp,
                "companhias": int(sem.cik.nunique()),
                "sem_o_componente": len(sem),
                "contas": {n: int(partes.map(lambda p, n=n: n in p).sum()) for n in nomes},
            }
        )
    return {
        "total": saida.tabela(universos, ["universo"], medidas),
        "por_exercicio": saida.tabela(linhas, ["exercicio"], medidas),
        "por_setor": saida.tabela(linhas, ["setor"], medidas, setor="setor"),
        "caixa": {"celulas": caixa_, "celulas_em_outros": 0, "celulas_suprimidas": 0},
        "explicadores": saida.tabela(
            linhas.assign(todas="nao_financeiras"), ["todas"], {c[4:]: _conta(c) for c in expl}
        ),
        "o_que_falta": {
            "celulas": [f for f in faltas if f["companhias"] >= saida.MINIMO_DE_COMPANHIAS],
            "celulas_em_outros": 0,
            "celulas_suprimidas": sum(f["companhias"] < saida.MINIMO_DE_COMPANHIAS for f in faltas),
        },
        "r6_a_partir_de": PRIMEIRO_R6,
    }


# ---- a execução ----


def rodar(caminho_ficha: Path) -> int:
    ficha = registro.le(caminho_ficha)
    inicio = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    origem = procedencia.arquivo("tabela_eua")
    t = reserva.le_tabela([*COLUNAS], usa_desfecho=False, caminho=origem.caminho)
    nf = t[t.amostra == NF]
    if (len(nf), int(nf.mscore.notna().sum())) != (
        eua_03.REGISTRADO["nao_financeiras"],
        eua_03.REGISTRADO["mscore_calculavel"],
    ):
        print(f"{ID}: as contagens registradas do EUA-03 não bateram; nada é contado")
        return 1
    num = reserva.le_tags(TAGS, entregas=set(nf.versao.dropna()))
    print(f"{ID}: 10-K lidos")
    tabela: dict[str, list[str]] = {}
    for cik, periodo in zip(nf.cd_cvm, nf.periodo, strict=True):
        if (p := eua_03._data(periodo)) is not None:
            tabela.setdefault(str(int(cik)), []).append(p)
    num_q, indice_q = reserva.le_tags_10q(RECEITA_10Q, tabela)
    print(f"{ID}: 10-Q lidos")
    q = trimestres_por_empresa_ano(nf, trimestres_do_ano(indice_q, num_q))
    linhas = calcula(nf, mapa.valores_do_mapa(num), eua_03.valores_das_tags(num, NOVAS), q)
    resultado = {
        "id": ID,
        "versao_da_ficha": VERSAO,
        "rotulo": ficha["rotulo"],
        "usa_desfecho": False,
        "conferencia": {
            "registrado": {k: eua_03.REGISTRADO[k] for k in ("nao_financeiras", "mscore_calculavel")},
            "igual": True,
        },
        "dez_q": {
            "celulas": [
                {
                    "lidos": len(indice_q),
                    "companhias": int(indice_q.cik.nunique()) if len(indice_q) else 0,
                    "exercicios_completos": int(sum(q)),
                    "exercicio_mais_recente": (
                        max(int(str(x)[:4]) for x in indice_q.fim_do_exercicio) if len(indice_q) else None
                    ),
                }
            ],
            "celulas_em_outros": 0,
            "celulas_suprimidas": 0,
        },
        "cobertura": cobertura(linhas),
        "execucao": {
            "commit": e5._git("rev-parse", "HEAD"),
            "python": platform.python_version(),
            "lock_sha256": procedencia.sha256(registro.LOCK),
            "inicio": inicio,
            "fim": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
            "entradas": {
                "tabela_eua": {"sha256": origem.sha256, "origem": origem.origem},
                "fsds": {
                    "sha256": procedencia.sha_registrado("fsds"),
                    "origem": "local",
                    "trimestres": len(reserva.TRIMESTRES),
                },
            },
        },
    }
    saida.grava_intermediario(linhas, INTERMEDIARIA)
    destino = saida.grava(resultado, registro.resultado_de(ficha))
    gera_documentos()
    print(f"{ID}: resultado gravado em {destino.relative_to(RAIZ)}")
    return 0


# ---- o documento gerado do resultado (PT e EN) ----


def documento(res: Mapping[str, Any], lang: str) -> str:
    from chiocca.laboratorio.eua.us_exp_006_textos import NOMES, ROTULOS

    r, nomes = ROTULOS[lang], NOMES[lang]
    n, pct = (lambda x: e5._n(x, lang)), (lambda x: e5._pct(x, lang))
    cob = res["cobertura"]
    reg = res["conferencia"]["registrado"]
    linhas = [
        f"# {r['titulo']}",
        "",
        "> " + r["aviso"].format(id=res["id"], v=res["versao_da_ficha"]),
        "",
        r["conferencia"].format(nf=n(reg["nao_financeiras"]), m=n(reg["mscore_calculavel"])),
        "",
        f"## {r['componentes']}",
        "",
    ]

    def tabela(tab: Mapping[str, Any], chave: str, rotulo: str) -> list[str]:
        cab = f"| {rotulo} | {r['ea']} | {r['comp']} | {r['mscore']} | " + " | ".join(nomes[c] for c in LISTA) + " |"
        out = [cab, "| --- | ---: | ---: | ---: | " + " | ".join("---:" for _ in LISTA) + " |"]
        for c in tab["celulas"]:
            valor = nomes.get(str(c[chave]), str(c[chave]))
            out.append(
                f"| {valor} | {n(c['empresa_anos'])} | {n(c['companhias'])} | {n(c['mscore'])} | "
                + " | ".join(f"{n(c[k])} ({pct(c[k] / c['empresa_anos'])})" for k in LISTA)
                + " |"
            )
        return [*out, "", r["outros"].format(o=tab["celulas_em_outros"], s=tab["celulas_suprimidas"])]

    linhas += tabela(cob["total"], "universo", r["universo"])
    linhas += ["", r["nota_r6"].format(a=cob["r6_a_partir_de"]), "", f"### {r['por_exercicio']}", ""]
    linhas += tabela(cob["por_exercicio"], "exercicio", r["exercicio"])
    linhas += ["", f"### {r['por_setor']}", ""]
    linhas += tabela(cob["por_setor"], "setor", r["setor"])
    linhas += [
        "",
        f"## {r['caixa']}",
        "",
        r["caixa_nota"],
        "",
        f"| {r['tolerancia']} | {r['bate']} | {r['explicada']} | {r['nao_bate']} | {r['falta']} | "
        f"{r['comp_nao_batem']} |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for c in cob["caixa"]["celulas"]:
        linhas.append(
            f"| {nomes[c['tolerancia']]} | {n(c['bate'])} | {n(c['explicada_pelo_restrito'])} | {n(c['nao_bate'])} | "
            f"{n(c['falta'])} | {n(c['companhias_que_nao_batem'])} |"
        )
    ex = cob["explicadores"]["celulas"][0]
    linhas += ["", f"## {r['explicadores']}", "", f"| {r['explicador']} | {r['ea']} |", "| --- | ---: |"]
    linhas += [f"| {nomes[k]} | {n(v)} |" for k, v in ex.items() if k not in ("todas", "companhias")]
    linhas += ["", f"## {r['o_que_falta']}", "", r["falta_nota"], ""]
    for c in cob["o_que_falta"]["celulas"]:
        contas = "; ".join(f"{nomes.get(k, k)}: {n(v)}" for k, v in sorted(c["contas"].items(), key=lambda x: -x[1]))
        linhas.append(f"- **{nomes[c['componente']]}** ({n(c['sem_o_componente'])} {r['sem']}): {contas}.")
    dq = res["dez_q"]["celulas"][0]
    linhas += [
        "",
        f"## {r['dez_q']}",
        "",
        r["dez_q_nota"].format(
            l=n(dq["lidos"]), c=n(dq["companhias"]), e=n(dq["exercicios_completos"]), m=dq["exercicio_mais_recente"]
        ),
        "",
    ]
    return "\n".join(linhas)


# ---- o relatório curto (PT e EN), gerado do resultado ----

RELATORIOS = {"pt": registro.RELATORIOS / f"{ID}-v{VERSAO}.md", "en": registro.RELATORIOS_EN / f"{ID}-v{VERSAO}.md"}
SETOR_MINIMO = 100  # empresa-anos, para a variação entre setores
POUCO_R2A = 0.20
TRANSPORTE = {str(k) for k in range(40, 48)}  # SIC 40 a 47


def _cel(tab: Mapping[str, Any], chave: str, valor: Any) -> Mapping[str, Any]:
    return next(c for c in tab["celulas"] if c[chave] == valor)


def _fracao(c: Mapping[str, Any], k: str) -> float:
    return float(c[k]) / float(c["empresa_anos"])


def _setores(cob: Mapping[str, Any]) -> list[Mapping[str, Any]]:
    return [c for c in cob["por_setor"]["celulas"] if c["setor"] != "outros" and c["empresa_anos"] >= SETOR_MINIMO]


def _amplitude(setores: list[Mapping[str, Any]], k: str) -> float:
    v = [_fracao(c, k) for c in setores]
    return max(v) - min(v)


def premissas_da_leitura(res: Mapping[str, Any]) -> list[str]:
    """As afirmações do relatório curto que não são só números, conferidas no resultado. A leitura foi escrita para
    este resultado: se uma premissa falhar, o relatório não é gerado."""
    cob = res["cobertura"]
    nf, ev = _cel(cob["total"], "universo", "nao_financeiras"), _cel(cob["total"], "universo", "avaliadas_pelo_v1")
    ano = {c["exercicio"]: c for c in cob["por_exercicio"]["celulas"]}
    cx = {c["tolerancia"]: c for c in cob["caixa"]["celulas"]}
    falta = {c["componente"]: c for c in cob["o_que_falta"]["celulas"]}
    setores = _setores(cob)
    pouco = [c["setor"] for c in setores if _fracao(c, "R2a") < POUCO_R2A]
    estrita = cx["estrita"]
    com_os_dois = estrita["bate"] + estrita["explicada_pelo_restrito"] + estrita["nao_bate"]
    topo = {k: max(v["contas"].items(), key=lambda kv: int(kv[1]))[0] for k, v in falta.items()}
    r6 = falta["R6"]["contas"]
    entre_r6 = nf["R6"] / (nf["R6"] + r6.get("menos_de_5_contas", 0) + r6.get("sem_coluna_t1", 0))
    cond = {
        "o R1, o R2a e o R2b na maior parte": all(_fracao(nf, k) > 0.5 for k in ("R1", "R2a", "R2b")),
        "o R4 abaixo do R1, do R2a e do R2b": nf["R4_larga"] < min(nf["R1"], nf["R2a"], nf["R2b"]),
        "o R6 o mais coberto": nf["R6"] == max(nf[k] for k in LISTA),
        "o R4 o menos coberto, abaixo do R3 e do R5": nf["R4_estrita"] == min(nf[k] for k in LISTA)
        and nf["R4_larga"] < nf["R3"] < nf["R5"],
        "o R6 em quase todas com o 10-K original": entre_r6 > 0.99,
        "o caixa bate na grande maioria, mesmo na estrita sem o restrito": estrita["bate"] / com_os_dois > 0.8
        and estrita["nao_bate"] / com_os_dois < 0.05,
        "nas avaliadas, todos mais cobertos": all(_fracao(ev, k) > _fracao(nf, k) for k in LISTA),
        "todos acima do M-score congelado": all(nf[k] > nf["mscore"] for k in LISTA),
        "o R3 e o R5 começam em 2013": all(ano[a][k] == 0 for a in (2011, 2012) for k in ("R3", "R5"))
        and all(ano[2013][k] > 0 for k in ("R3", "R5")),
        "o R5 sobe e o R4 cai": ano[2024]["R5"] / ano[2024]["empresa_anos"]
        > ano[2014]["R5"] / ano[2014]["empresa_anos"]
        and _fracao(ano[2024], "R4_estrita") < _fracao(ano[2011], "R4_estrita"),
        "o R2a o que mais varia entre setores": _amplitude(setores, "R2a")
        == max(_amplitude(setores, k) for k in LISTA),
        "os setores com pouco R2a, a maior parte de transporte": len(pouco) > 0
        and sum(x in TRANSPORTE for x in pouco) > len(pouco) / 2,
        "o que mais falta em cada componente": topo
        == {
            "R1": "financiamento",
            "R2a": "custo_t1",
            "R2b": "recebiveis_t1",
            "R3": "historico",
            "R4": "divida",
            "R5": "historico",
            "R6": "sem_10k_original",
        },
        "os 10-Q só até 2024": (res["dez_q"]["celulas"][0]["exercicio_mais_recente"] or 0) <= 2024,
    }
    return [k for k, ok in cond.items() if not ok]


def relatorio(res: Mapping[str, Any], lang: str) -> str:
    """O relatório curto do US-EXP-006, com os números do JSON do resultado."""
    from chiocca.laboratorio.eua.us_exp_006_textos import NOMES, TEXTO_DO_RELATORIO

    if falhas := premissas_da_leitura(res):
        raise ValueError("a leitura do relatório não vale para este resultado: " + "; ".join(falhas))
    n, pct = (lambda x: e5._n(x, lang)), (lambda x: e5._pct(x, lang))
    cob, reg = res["cobertura"], res["conferencia"]["registrado"]
    nf, ev = _cel(cob["total"], "universo", "nao_financeiras"), _cel(cob["total"], "universo", "avaliadas_pelo_v1")
    ano = {c["exercicio"]: c for c in cob["por_exercicio"]["celulas"]}
    cx = {c["tolerancia"]: c for c in cob["caixa"]["celulas"]}
    falta = {c["componente"]: c for c in cob["o_que_falta"]["celulas"]}
    setores = _setores(cob)
    r2a = sorted(setores, key=lambda c: (_fracao(c, "R2a"), c["setor"]))
    pouco = sorted(c["setor"] for c in setores if _fracao(c, "R2a") < POUCO_R2A)
    ev_ord = sorted(LISTA, key=lambda k: _fracao(ev, k))
    dq = res["dez_q"]["celulas"][0]
    r6 = falta["R6"]["contas"]
    f: dict[str, str] = {
        "nf": n(reg["nao_financeiras"]),
        "m": n(reg["mscore_calculavel"]),
        "pm": pct(_fracao(nf, "mscore")),
        "ea": n(nf["empresa_anos"]),
        **{k.lower(): pct(_fracao(nf, k)) for k in LISTA},
        "ev": n(ev["empresa_anos"]),
        "evmin": pct(_fracao(ev, ev_ord[0])),
        "evmin_n": NOMES[lang][ev_ord[0]],
        "evmax": pct(_fracao(ev, ev_ord[-1])),
        "evmax_n": NOMES[lang][ev_ord[-1]],
        "r5a": pct(_fracao(ano[2014], "R5")),
        "r5b": pct(_fracao(ano[2024], "R5")),
        "r4a": pct(_fracao(ano[2011], "R4_estrita")),
        "r4b": pct(_fracao(ano[2024], "R4_estrita")),
        "smin": pct(_fracao(r2a[0], "R2a")),
        "smin_s": r2a[0]["setor"],
        "smax": pct(_fracao(r2a[-1], "R2a")),
        "smax_s": r2a[-1]["setor"],
        "k": n(len(pouco)),
        "lista": ", ".join(pouco),
        "f": n(cx["estrita"]["falta"]),
        "r6c": pct(nf["R6"] / (nf["R6"] + r6.get("menos_de_5_contas", 0) + r6.get("sem_coluna_t1", 0))),
        "ql": n(dq["lidos"]),
        "qc": n(dq["companhias"]),
        "qm": str(dq["exercicio_mais_recente"]),
        "qe": n(dq["exercicios_completos"]),
        "a6": n(r6.get("antes_de_2012", 0)),
        "m6": n(r6.get("menos_de_5_contas", 0)),
    }
    for tipo, s in (("estrita", "e"), ("larga", "l")):
        c = cx[tipo]
        dois = c["bate"] + c["explicada_pelo_restrito"] + c["nao_bate"]
        f["cx"] = n(dois)
        f |= {f"b{s}": n(c["bate"]), f"pb{s}": pct(c["bate"] / dois)}
        f |= {f"x{s}": n(c["explicada_pelo_restrito"]), f"px{s}": pct(c["explicada_pelo_restrito"] / dois)}
        f |= {f"n{s}": n(c["nao_bate"]), f"pn{s}": pct(c["nao_bate"] / dois), f"c{s}": n(c["companhias_que_nao_batem"])}
    for comp, conta, chave in (
        ("R1", "financiamento", "1"),
        ("R2a", "custo_t1", "2a"),
        ("R2b", "recebiveis_t1", "2b"),
        ("R3", "historico", "3"),
        ("R4", "divida", "4"),
        ("R5", "historico", "5"),
        ("R6", "sem_10k_original", "6"),
    ):
        f[f"f{chave}"] = n(falta[comp]["contas"][conta])
        f[f"s{chave}"] = n(falta[comp]["sem_o_componente"])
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
