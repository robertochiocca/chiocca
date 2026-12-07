"""US-EXP-007 v1: a linha de base no estilo Bao, um logit nos itens brutos (ficha
docs/laboratorio/experimentos/US-EXP-007-v1.json, aprovada por Roberto em 07/12/2026 com o ajuste da escolha da
penalidade). Exploratório, não registrado; usa o desfecho.

Os 27 itens de Bao e outros (2020), sem o preço de fechamento, lidos pelo mapa congelado e pelas tags da ficha, com o
sinal do XBRL; o log com sinal item a item, o ausente em zero com um indicador de ausência por item e a padronização
pela média e pelo desvio do treino; um logit com penalidade L2 (o intercepto sem penalidade), por Newton em numpy. A
penalidade é escolhida em 2011 a 2016 por validação cruzada com 5 dobras por companhia, pela menor perda logarítmica
média fora da dobra (empate: o λ maior); o modelo final é reestimado em todo o período de 2011 a 2016 e aplicado uma
única vez a 2018 a 2024, contra a alavancagem, pelo método do US-EXP-005, com o R2a, a C1, a (d), o v1, o histórico de
4.02 e o sorteio como descrição.

Detalhes de implementação, que a ficha não fixa e que ficam declarados no documento do resultado:
- o objetivo do logit é −Σ log-verossimilhança + (λ ÷ 2) × ‖β‖², sem o intercepto na penalidade; o Newton para quando
  nenhum coeficiente muda mais de 10⁻¹⁰ (no máximo 100 passos);
- o item ausente vale zero depois do log com sinal, e as 54 colunas (27 itens e 27 indicadores) são padronizadas pela
  média e pelo desvio (populacional) de todas as linhas do treino; uma coluna constante no treino só é centrada;
- as dobras: os CIK em ordem crescente, permutados com a semente da ficha, e a dobra é a posição na permutação módulo 5;
- o empate na perda é uma diferença relativa de no máximo 10⁻¹²;
- a precisão nos 5% do topo das dobras (descrição) soma as positivas do topo de cada dobra de validação (k = ⌈0,05 × n⌉
  da dobra, com o desempate pelo CIK e pelo exercício) e divide pela soma dos k.

Uso: python -m chiocca.laboratorio.eua US-EXP-007 --rodar
     python -m chiocca.laboratorio.eua.us_exp_007 --documentos
"""

from __future__ import annotations

import json
import math
import sys
from collections.abc import Mapping
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from chiocca.base import RAIZ
from chiocca.eua import estudo, mapa
from chiocca.laboratorio import procedencia, registro, reserva, saida
from chiocca.laboratorio.eua import eua_03
from chiocca.laboratorio.eua import us_exp_005 as e5
from chiocca.laboratorio.eua import us_exp_006_v2 as v2
from chiocca.laboratorio.eua import us_exp_008 as e8
from chiocca.v2.estudo2 import secundaria

ID, VERSAO = "US-EXP-007", 1
NF = "nao_financeira"
# Os itens, pelo mnemônico do Compustat, na ordem alfabética da ficha
ITENS: tuple[str, ...] = (
    "act",
    "ap",
    "at",
    "ceq",
    "che",
    "cogs",
    "csho",
    "dlc",
    "dltis",
    "dltt",
    "dp",
    "ib",
    "invt",
    "ivao",
    "ivst",
    "lct",
    "lt",
    "ni",
    "ppegt",
    "pstk",
    "re",
    "rect",
    "sale",
    "sstk",
    "txp",
    "txt",
    "xint",
)
DO_MAPA: dict[str, str] = {
    "act": "ativo_circulante",
    "ap": "fornecedores",
    "at": "ativo_total",
    "ceq": "patrimonio_liquido",
    "dlc": "emprestimos_cp",
    "dltt": "emprestimos_lp",
    "dp": "depreciacao",
    "lct": "passivo_circulante",
    "lt": "passivo_total",
    "ni": "lucro_liquido",
    "rect": "contas_a_receber",
    "sale": "receita_liquida",
}
# As contas que o mapa guarda com o sinal da DFP (negativas) e que voltam ao sinal do XBRL
SINAL_DO_XBRL: dict[str, str] = {"cogs": "custo_vendas", "xint": "despesas_financeiras"}
# As outras, pelas tags na ordem de preferência; True: conta de fluxo (qtrs 4), False: saldo (qtrs 0)
DAS_TAGS: dict[str, tuple[tuple[str, ...], bool]] = {
    "che": (("CashCashEquivalentsAndShortTermInvestments", "CashAndCashEquivalentsAtCarryingValue"), False),
    "dltis": (("ProceedsFromIssuanceOfLongTermDebt",), True),
    "invt": (("InventoryNet",), False),
    "ivao": (("LongTermInvestments",), False),
    "ivst": (("ShortTermInvestments", "MarketableSecuritiesCurrent"), False),
    "ppegt": (("PropertyPlantAndEquipmentGross",), False),
    "pstk": (("PreferredStockValue",), False),
    "re": (("RetainedEarningsAccumulatedDeficit",), False),
    "sstk": (("ProceedsFromIssuanceOfCommonStock",), True),
    "txp": (("AccruedIncomeTaxesCurrent",), False),
    "txt": (("IncomeTaxExpenseBenefit",), True),
}
ACOES = "CommonStockSharesOutstanding"  # o csho, em ações (uom "shares")
NOVAS = frozenset(t for ts, _ in DAS_TAGS.values() for t in ts)
TAGS = tuple(sorted(mapa.TAGS_DO_MAPA | NOVAS | {ACOES}))
COLUNAS = list(dict.fromkeys([*e5.COLUNAS, "versao", "periodo"]))
COLUNAS_DO_MODELO = tuple([f"s_{i}" for i in ITENS] + [f"ausente_{i}" for i in ITENS])
ESCALA = 1000.0  # s(x) = sinal(x) × ln(1 + |x| ÷ 1.000)
GRADE: tuple[float, ...] = (0.01, 0.1, 1.0, 10.0, 100.0)
DOBRAS = 5
EMPATE = 1e-12
ITERACOES, TOLERANCIA = 100, 1e-10
NDCG = (0.01, 0.02, 0.03)
ORDENACOES = ("logit", "alavancagem", "r2a", "c1", "d", "v1", "historico_402")
# A ordenação de cada linha de base nesta medida e a mesma ordenação no resultado do US-EXP-006 v2
NO_006_V2 = {"r2a": "escolhida", "c1": "c1", "d": "d", "v1": "v1", "alavancagem": "alavancagem",
             "historico_402": "historico_402"}  # fmt: skip
RESULTADO_006_V2 = registro.RESULTADOS / "US-EXP-006-v2.json"
INTERMEDIARIA = f"{ID}-v{VERSAO}_empresa_anos.csv"
DOCUMENTOS = {
    "pt": registro.RESULTADOS / f"{ID}-v{VERSAO}.md",
    "en": RAIZ / "docs" / "en" / "lab" / "results" / f"{ID}-v{VERSAO}.md",
}

Valores = Mapping[tuple[str, str, str], float]


# ---- os itens de cada empresa-ano, testados com dados sintéticos ----


def valores_em_acoes(num: pd.DataFrame) -> dict[str, dict[tuple[str, str, str], float]]:
    """`eua_03.valores_das_tags` para o csho, que vem em ações, não em dólar: as linhas da própria companhia, us-gaap,
    o primeiro valor de cada (tag, data, qtrs)."""
    f = mapa.proprios(num)
    f = f[f.version.str.startswith("us-gaap") & (f.uom == "shares") & (f.tag == ACOES)]
    f = f.drop_duplicates(["adsh", "tag", "ddate", "qtrs"], keep="first")
    out: dict[str, dict[tuple[str, str, str], float]] = {}
    for a, t, d, q, v in zip(f.adsh, f.tag, f.ddate, f.qtrs, f.v, strict=True):
        out.setdefault(a, {})[(t, d, q)] = float(v)
    return out


def ib(vm: Valores, t: str, lucro: float | None) -> float | None:
    """O ib: IncomeLossFromContinuingOperations; senão o lucro líquido do mapa, só quando não há
    IncomeLossFromDiscontinuedOperationsNetOfTax; senão ausente."""
    if (x := eua_03._v(vm, mapa.CONTINUADAS, t, True)) is not None:
        return x
    if lucro is not None and eua_03._v(vm, mapa.DESCONTINUADAS, t, True) is None:
        return lucro
    return None


def itens(vm: Valores, vn: Valores, va: Valores, t: str | None) -> dict[str, float | None]:
    """Os 27 itens de uma entrega na data do exercício, com o sinal do XBRL (None: ausente)."""
    if t is None:
        return dict.fromkeys(ITENS)
    c = mapa.contas(vm, t)[0]
    out: dict[str, float | None] = {k: c[v] for k, v in DO_MAPA.items()}
    for k, conta in SINAL_DO_XBRL.items():
        x = c[conta]
        out[k] = None if x is None else -x
    for k, (tags, fluxo) in DAS_TAGS.items():
        out[k] = eua_03._primeiro(vn, tags, t, fluxo)
    out["csho"] = eua_03._v(va, ACOES, t, False)
    out["ib"] = ib(vm, t, c["lucro_liquido"])
    return {k: out[k] for k in ITENS}


def calcula(
    nf: pd.DataFrame, v_mapa: Mapping[str, Valores], v_novo: Mapping[str, Valores], v_acoes: Mapping[str, Valores]
) -> pd.DataFrame:
    """Uma linha por empresa-ano não financeira, na ordem e com o índice de `nf`: o CIK, o exercício e os 27 itens."""
    linhas = []
    for r in nf.itertuples(index=False):
        x = itens(
            v_mapa.get(r.versao, {}), v_novo.get(r.versao, {}), v_acoes.get(r.versao, {}), eua_03._data(r.periodo)
        )
        linhas.append({"cik": int(r.cd_cvm), "exercicio": int(r.exercicio), **x})
    return pd.DataFrame(linhas, index=nf.index, columns=["cik", "exercicio", *ITENS]).astype(
        dict.fromkeys(ITENS, float)
    )


# ---- o modelo: a transformação, a padronização, o logit com L2 e a validação cruzada ----


def log_com_sinal(x: np.ndarray) -> np.ndarray:
    out: np.ndarray = np.sign(x) * np.log1p(np.abs(x) / ESCALA)
    return out


def matriz(valores: np.ndarray) -> np.ndarray:
    """As 54 colunas do modelo: o log com sinal de cada item (zero se ausente) e o indicador de ausência de cada
    item."""
    ausente = np.isnan(valores)
    return np.column_stack([np.where(ausente, 0.0, log_com_sinal(np.nan_to_num(valores))), ausente.astype(float)])


def constantes(treino: np.ndarray) -> np.ndarray:
    """As colunas constantes no treino (desvio zero), que a padronização só centra."""
    out: np.ndarray = treino.std(axis=0) == 0
    return out


def padronizacao(treino: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """A média e o desvio (populacional) de cada coluna no treino; o desvio de uma coluna constante vira 1."""
    return treino.mean(axis=0), np.where(constantes(treino), 1.0, treino.std(axis=0))


def _preditor(x: np.ndarray, beta: np.ndarray) -> np.ndarray:
    out: np.ndarray = beta[0] + x @ beta[1:]
    return out


def logit_l2(x: np.ndarray, y: np.ndarray, lam: float) -> dict[str, Any]:
    """O logit com penalidade L2, o intercepto sem penalidade: minimiza −Σ log-verossimilhança + (λ ÷ 2) × ‖β‖² por
    Newton, até nenhum coeficiente mudar mais que a tolerância. `beta[0]` é o intercepto."""
    xx = np.column_stack([np.ones(len(x)), x])
    pen = np.full(xx.shape[1], float(lam))
    pen[0] = 0.0
    beta = np.zeros(xx.shape[1])
    yf = y.astype(float)
    for i in range(1, ITERACOES + 1):
        eta = xx @ beta
        p = np.exp(-np.logaddexp(0.0, -eta))
        w = p * (1.0 - p)
        passo = np.linalg.solve(xx.T @ (xx * w[:, None]) + np.diag(pen), xx.T @ (yf - p) - pen * beta)
        beta = beta + passo
        if np.max(np.abs(passo)) < TOLERANCIA:
            return {"beta": beta, "iteracoes": i, "convergiu": True}
    return {"beta": beta, "iteracoes": ITERACOES, "convergiu": False}


def perda(eta: np.ndarray, y: np.ndarray) -> float:
    """A soma da perda logarítmica, −Σ [y log p + (1 − y) log(1 − p)], pelo preditor linear (sem cortar p)."""
    return float(np.sum(np.logaddexp(0.0, eta) - y.astype(float) * eta))


def ajusta_e_pontua(xt: np.ndarray, yt: np.ndarray, xa: np.ndarray, lam: float) -> tuple[np.ndarray, dict[str, Any]]:
    """Padroniza pelo treino, ajusta o logit no treino e devolve o preditor linear das linhas `xa` e o ajuste."""
    media, desvio = padronizacao(xt)
    ajuste = logit_l2((xt - media) / desvio, yt, lam)
    return _preditor((xa - media) / desvio, ajuste["beta"]), ajuste | {"constantes": constantes(xt)}


def dobras(cd: np.ndarray, semente: int, k: int = DOBRAS) -> np.ndarray:
    """A dobra de cada linha: todas as empresa-anos de uma companhia na mesma dobra; os CIK em ordem crescente,
    permutados com a semente, e a dobra é a posição na permutação módulo k."""
    codigos = np.array(sorted({int(c) for c in cd.tolist()}))
    ordem = codigos[np.random.default_rng(semente).permutation(len(codigos))]
    dobra_de = {int(c): i % k for i, c in enumerate(ordem.tolist())}
    return np.array([dobra_de[int(c)] for c in cd.tolist()], dtype=np.int64)


def validacao(x: np.ndarray, y: np.ndarray, s: pd.DataFrame, semente: int) -> list[dict[str, Any]]:
    """Para cada λ da grade: a perda logarítmica média fora da dobra, a deviance somada nas dobras e, como descrição, a
    precisão nos 5% do topo das dobras de validação."""
    dobra = dobras(s.cd_cvm.to_numpy(), semente)
    out = []
    for lam in GRADE:
        soma, acertos, topos, iteracoes, convergiu = 0.0, 0, 0, 0, True
        for d in range(DOBRAS):
            v, t = dobra == d, dobra != d
            eta, ajuste = ajusta_e_pontua(x[t], y[t], x[v], lam)
            soma += perda(eta, y[v])
            pos = e5.posicoes(eta, s[v].reset_index(drop=True))
            k = secundaria.topo(e5.DECIDE, int(v.sum()))
            acertos += int(y[v][pos < k].sum())
            topos += k
            iteracoes, convergiu = max(iteracoes, ajuste["iteracoes"]), convergiu and ajuste["convergiu"]
        out.append(
            {
                "lambda": lam,
                "perda_media": soma / len(y),
                "deviance": 2.0 * soma,
                "precisao_5": acertos / topos,
                "positivas_no_topo": acertos,
                "topo": topos,
                "iteracoes_max": iteracoes,
                "convergiu": convergiu,
            }
        )
    return out


def escolhe_lambda(perdas: Mapping[float, float]) -> float:
    """O λ da menor perda média; empate (diferença relativa até 10⁻¹²): o λ maior."""
    menor = min(perdas.values())
    return max(lam for lam, p in perdas.items() if p <= menor * (1.0 + EMPATE))


def treino(s: pd.DataFrame) -> np.ndarray:
    """As linhas da escolha (2011 a 2016) cujo rótulo entra no treino: a janela fechou antes do primeiro corte do
    período de medida."""
    fim = np.array([estudo.fim_da_janela(date.fromisoformat(str(d)[:10])) for d in s.data_corte])
    return s.exercicio.isin(list(e5.ESCOLHA)).to_numpy() & (fim < e5.PRIMEIRO_CORTE_DA_MEDIDA)


# ---- a medida única em 2018 a 2024 e as descrições ----


def _rot(p: float) -> str:
    return f"{round(p * 100)}%"


def _cel(nome: str, pos: np.ndarray, y: np.ndarray, comp: int) -> dict[str, Any]:
    rel = y[np.argsort(pos, kind="stable")]
    rk = {p: secundaria.ranking(rel, p) for p in (*e5.TOPOS, *NDCG)}
    return {
        "ordenacao": nome,
        "companhias": comp,
        "empresa_anos": len(y),
        "positivas": int(y.sum()),
        **{f"precisao_{_rot(p)}": rk[p]["precisao"] for p in e5.TOPOS},
        **{f"lift_{_rot(p)}": rk[p]["lift"] for p in e5.TOPOS},
        **{f"ndcg_{_rot(p)}": rk[p]["ndcg"] for p in NDCG},
    }


def ndcg_do_sorteio(n: int, positivas: int, p: float) -> float:
    """O NDCG@k esperado de uma ordem sorteada: a taxa × a soma dos descontos até k ÷ a soma até min(k, positivas)."""
    k = min(secundaria.topo(p, n), n)
    d = 1.0 / np.log2(np.arange(2, k + 2))
    return float((positivas / n) * d.sum() / d[: min(k, positivas)].sum()) if positivas else math.nan


def medida(
    med: pd.DataFrame,
    ym: np.ndarray,
    dec: np.ndarray,
    dec_z: np.ndarray,
    valores: Mapping[str, np.ndarray],
    hist: np.ndarray,
    r: int,
    semente: int,
) -> dict[str, Any]:
    """A medida única em 2018 a 2024: as ordenações, a diferença pareada de precisão contra a alavancagem e a DR dentro
    dos decis de alavancagem do topo de 5% (bootstrap por companhia), a DR nos decis do Z'' do logit e o critério."""
    ordens = {
        "logit": e5.posicoes(valores["logit"], med),
        "alavancagem": secundaria.ordem_da_regra_boba(med),
        "r2a": e5.posicoes(valores["r2a"], med),
        "c1": e5.posicoes(valores["c1"], med),
        "d": e5.posicoes(valores["d"], med),
        "v1": secundaria.ordem_do_motor(med),
        "historico_402": e8.ordem_historico(med, hist.astype(bool)),
    }
    k5 = secundaria.topo(e5.DECIDE, len(med))
    est = {}
    for nome, pos in ordens.items():
        est[f"prec_{nome}"] = e5.precisao_no_topo(pos, ym, e5.DECIDE)
        if nome != "alavancagem":
            est[f"decis_{nome}"] = e5.dr_nos_decis(dec, pos < k5, ym)[0]
    est["zdecis_logit"] = e5.dr_nos_decis(dec_z, ordens["logit"] < k5, ym)[0]
    pont = {k: f(np.arange(len(med))) for k, f in est.items()}
    b = secundaria.bootstrap_por_companhia(med.cd_cvm.to_numpy(str), est, r, semente)
    comp = int(med.cd_cvm.nunique())
    celulas = []
    for nome, pos in ordens.items():
        cel = _cel(nome, pos, ym, comp)
        if nome != "alavancagem":
            cel["dif_precisao_5_contra_alavancagem"] = pont[f"prec_{nome}"] - pont["prec_alavancagem"]
            cel["dif_precisao_5_limite_inferior"] = e5._lim(b[f"prec_{nome}"] - b["prec_alavancagem"])
            cel["dr_decis_topo_5"] = pont[f"decis_{nome}"]
            cel["dr_decis_topo_5_limite_inferior"] = e5._lim(b[f"decis_{nome}"])
        if nome == "logit":
            cel["dr_decis_z2_topo_5"] = pont["zdecis_logit"]
            cel["dr_decis_z2_topo_5_limite_inferior"] = e5._lim(b["zdecis_logit"])
        celulas.append(cel)
    taxa, pos_m = float(ym.mean()), int(ym.sum())
    celulas.append(
        {
            "ordenacao": "sorteio",
            "companhias": comp,
            "empresa_anos": len(med),
            "positivas": pos_m,
            **{f"precisao_{_rot(p)}": taxa for p in e5.TOPOS},
            **{f"lift_{_rot(p)}": 1.0 for p in e5.TOPOS},
            **{f"ndcg_{_rot(p)}": ndcg_do_sorteio(len(med), pos_m, p) for p in NDCG},
        }
    )
    lg = celulas[0]
    topo_logit = ordens["logit"] < k5
    return {
        "medida": e5._tabela(celulas),
        "criterio": {
            "dr_decis_topo_5_limite_inferior": lg["dr_decis_topo_5_limite_inferior"],
            "dif_precisao_5_limite_inferior": lg["dif_precisao_5_limite_inferior"],
            "acrescenta": bool(
                e5._positivo(lg["dr_decis_topo_5_limite_inferior"])
                and e5._positivo(lg["dif_precisao_5_limite_inferior"])
            ),
        },
        "sobreposicao": e5._tabela(
            [
                {
                    "com": nome,
                    "companhias": int(med.cd_cvm[topo_logit].nunique()),
                    "topo": k5,
                    "fracao": float((ordens[nome][topo_logit] < k5).mean()),
                }
                for nome in ("c1", "r2a")
            ]
        ),
    }


def coeficientes(beta: np.ndarray, constante: np.ndarray) -> dict[str, Any]:
    """Os coeficientes padronizados do modelo final (agregados, sem nenhum valor por companhia)."""
    n = len(ITENS)
    return {
        "intercepto": float(beta[0]),
        "itens": [
            {
                "item": item,
                "log_com_sinal": float(beta[1 + i]),
                "ausencia": float(beta[1 + n + i]),
                "ausencia_constante_no_treino": bool(constante[n + i]),
            }
            for i, item in enumerate(ITENS)
        ],
    }


def cobertura(s: pd.DataFrame, valores: np.ndarray) -> dict[str, Any]:
    """A fração de empresa-anos com cada item, por exercício, no universo (sem o desfecho)."""
    celulas = []
    for ano in sorted(set(s.exercicio.astype(int).tolist())):
        m = (s.exercicio == ano).to_numpy()
        celulas.append(
            {
                "exercicio": ano,
                "companhias": int(s.cd_cvm[m].nunique()),
                "empresa_anos": int(m.sum()),
                **{item: float((~np.isnan(valores[m, i])).mean()) for i, item in enumerate(ITENS)},
            }
        )
    return e5._tabela(celulas)


# ---- a execução ----


def confere_linhas_de_base(med: Mapping[str, Any], res6: Mapping[str, Any]) -> list[str]:
    """As linhas de base refeitas têm, em 2018 a 2024, as mesmas precisões das ordenações do US-EXP-006 v2."""
    nova = {c["ordenacao"]: c for c in med["celulas"]}
    antiga = {c["ordenacao"]: c for c in res6["parte_b"]["medida"]["celulas"]}
    return [
        f"a ordenação {n} refeita difere do US-EXP-006 v2 em {k}"
        for n, o in NO_006_V2.items()
        for k in ("precisao_1%", "precisao_5%", "precisao_10%")
        if not math.isclose(nova[n][k], antiga[o][k], rel_tol=0, abs_tol=1e-15)
    ]


def r2a_do_006_v2(inter6: pd.DataFrame, s: pd.DataFrame) -> np.ndarray:
    """O R2a e o Z'' do US-EXP-006 v2 nas empresa-anos do universo, pela linha da tabela de origem; recusa se o CIK ou
    o exercício não casarem."""
    valores = inter6.set_index("linha")
    linhas = s.linha.to_numpy()
    if not np.isin(linhas, valores.index.to_numpy()).all() or not (
        (valores.loc[linhas, "cik"].to_numpy(np.int64) == s.cd_cvm.to_numpy(np.int64)).all()
        and (valores.loc[linhas, "exercicio"].to_numpy(np.int64) == s.exercicio.to_numpy(np.int64)).all()
    ):
        raise SystemExit(f"{ID}: a tabela intermediária do US-EXP-006 v2 não casa com o universo")
    return np.column_stack([v2.no_universo(valores, s, "R2a"), v2.no_universo(valores, s, "z2")])


def avalia(
    s: pd.DataFrame,
    valores: np.ndarray,
    r2a_z2: np.ndarray,
    m_d: np.ndarray,
    hist: np.ndarray,
    r: int,
    semente: int,
) -> tuple[dict[str, Any], np.ndarray]:
    """Do universo (com os 27 itens brutos em `valores`, o R2a e o Z'' do US-EXP-006 v2, o M-score da (d) e o histórico
    de 4.02 em cada empresa-ano) ao resultado agregado: o treino, a validação cruzada e a escolha de λ em 2011 a 2016, o
    modelo final, a medida única em 2018 a 2024 e as descrições. Devolve também o preditor linear do modelo final em
    todas as empresa-anos do universo (para a tabela intermediária, fora do Git)."""
    x, y = matriz(valores), s.positiva.to_numpy(bool)
    it = treino(s)
    ic = s.exercicio.isin(list(e5.ESCOLHA)).to_numpy()
    st = s[it].reset_index(drop=True)
    linhas_lambda = validacao(x[it], y[it], st, semente)
    lam = escolhe_lambda({c["lambda"]: c["perda_media"] for c in linhas_lambda})
    eta, final = ajusta_e_pontua(x[it], y[it], x, lam)
    im = s.exercicio.isin(list(e5.MEDIDA)).to_numpy()
    med = s[im].reset_index(drop=True)
    m = medida(
        med,
        y[im],
        e5.decis(s, "alavancagem")[im],
        e5.decis(s.assign(z2=r2a_z2[:, 1]), "z2")[im],
        {"logit": eta[im], "r2a": r2a_z2[im, 0], "c1": e8.c1(s)[im], "d": m_d[im]},
        hist[im],
        r,
        semente,
    )
    comp_t = int(st.cd_cvm.nunique())
    campos: dict[str, Any] = {
        "universo": {"empresa_anos": len(s), "companhias": int(s.cd_cvm.nunique()), "positivas": int(y.sum())},
        "itens": list(ITENS),
        "escolha": {
            "exercicios": [e5.ESCOLHA.start, e5.ESCOLHA.stop - 1],
            "empresa_anos": int(it.sum()),
            "companhias": comp_t,
            "positivas": int(y[it].sum()),
            "fora_do_treino_pela_janela": int((ic & ~it).sum()),
            "ultima_janela_da_escolha": e5.ULTIMA_JANELA_DA_ESCOLHA.isoformat(),
            "primeiro_corte_da_medida": e5.PRIMEIRO_CORTE_DA_MEDIDA.isoformat(),
            "dobras": DOBRAS,
        },
        "validacao": e5._tabela([{"companhias": comp_t} | c for c in linhas_lambda]),
        "lambda_escolhido": lam,
        "modelo_final": {
            "iteracoes": final["iteracoes"],
            "convergiu": final["convergiu"],
            "colunas_constantes_no_treino": [
                c for c, k in zip(COLUNAS_DO_MODELO, final["constantes"], strict=True) if k
            ],
        },
        "medida_periodo": {
            "exercicios": [e5.MEDIDA.start, e5.MEDIDA.stop - 1],
            "empresa_anos": int(im.sum()),
            "companhias": int(med.cd_cvm.nunique()),
            "positivas": int(y[im].sum()),
        },
        **m,
        "coeficientes": coeficientes(final["beta"], final["constantes"]),
        "cobertura": cobertura(s, valores),
        "divisao_no_tempo": {
            "escolha": [e5.ESCOLHA.start, e5.ESCOLHA.stop - 1],
            "intervalo": e5.INTERVALO,
            "medida": [e5.MEDIDA.start, e5.MEDIDA.stop - 1],
        },
    }
    return campos, eta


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
    brutos = calcula(nf, mapa.valores_do_mapa(num), eua_03.valores_das_tags(num, NOVAS), valores_em_acoes(num))
    del num
    inter8, sha8 = reserva.le_intermediario(e8.INTERMEDIARIA)
    inter6, sha6 = reserva.le_intermediario(v2.INTERMEDIARIA)
    campos, eta = avalia(
        s,
        brutos.loc[s.linha.to_numpy(), list(ITENS)].to_numpy(float),
        r2a_do_006_v2(inter6, s),
        v2.m_da_variante_d(t, inter8)[s.linha.to_numpy()],
        e5.historico_402(s, reserva.datas_dos_8k_com_4_02(sub.caminho)),
        r,
        semente,
    )
    res6 = json.loads(RESULTADO_006_V2.read_text(encoding="utf-8"))
    r005 = json.loads(e8.RESULTADO_005.read_text(encoding="utf-8"))
    if problemas := confere_linhas_de_base(campos["medida"], res6) + e8.confere_c1(campos, r005):
        print(f"{ID}: {problemas}; nada é gravado")
        return 1
    resultado: dict[str, Any] = {
        "id": ID,
        "versao_da_ficha": VERSAO,
        "rotulo": ficha["rotulo"],
        "usa_desfecho": True,
        **campos,
    }
    entradas = {
        "tabela_eua": {"sha256": origem.sha256, "origem": origem.origem},
        "submissions": {"sha256": sub.sha256, "origem": sub.origem},
        "fsds": {
            "sha256": procedencia.sha_registrado("fsds"),
            "origem": "local",
            "trimestres": len(reserva.TRIMESTRES),
        },
        "intermediaria_us_exp_008": {"sha256": sha8, "origem": "local"},
        "intermediaria_us_exp_006_v2": {"sha256": sha6, "origem": "local"},
    }
    resultado["execucao"] = e8._execucao(inicio, semente, r, entradas)
    pontos = pd.Series(np.nan, index=brutos.index)
    pontos.loc[s.linha.to_numpy()] = eta
    saida.grava_intermediario(brutos.assign(linha=brutos.index, pontuacao=pontos.to_numpy()), INTERMEDIARIA)
    destino = saida.grava(resultado, registro.resultado_de(ficha))
    gera_documentos()
    print(f"{ID}: resultado gravado em {destino.relative_to(RAIZ)}")
    return 0


# ---- o documento gerado do resultado (PT e EN) ----


def _lam(x: float, lang: str) -> str:
    s = f"{x:g}"
    return s.replace(".", ",") if lang == "pt" else s


def _dev(x: float, lang: str) -> str:
    s = f"{x:,.1f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".") if lang == "pt" else s


def _sim(x: bool, r: Mapping[str, str]) -> str:
    return r["sim"] if x else r["nao"]


def documento(res: Mapping[str, Any], lang: str) -> str:
    from chiocca.laboratorio.eua.us_exp_007_textos import NOMES, ROTULOS

    r, nomes = ROTULOS[lang], NOMES[lang]
    n, pct, pp = (lambda x: e5._n(x, lang)), (lambda x: e5._pct(x, lang)), (lambda x: e5._pp(x, lang))
    nome = lambda x: str(nomes.get(x, x))  # noqa: E731
    u, e, mp = res["universo"], res["escolha"], res["medida_periodo"]
    data = (lambda d: f"{d[8:10]}/{d[5:7]}/{d[:4]}") if lang == "pt" else (lambda d: d)  # noqa: E731
    lam = res["lambda_escolhido"]
    linhas = [
        f"# {r['titulo']}",
        "",
        "> " + r["aviso"].format(id=res["id"], v=res["versao_da_ficha"]),
        "",
        r["universo"].format(ea=n(u["empresa_anos"]), c=n(u["companhias"]), p=n(u["positivas"]), i=len(res["itens"])),
        "",
        f"## {r['escolha']}",
        "",
        r["escolha_nota"].format(
            ea=n(e["empresa_anos"]),
            c=n(e["companhias"]),
            p=n(e["positivas"]),
            j=data(e["ultima_janela_da_escolha"]),
            m=data(e["primeiro_corte_da_medida"]),
            f=n(e["fora_do_treino_pela_janela"]),
            k=e["dobras"],
        ),
        "",
        f"| λ | {r['perda']} | {r['deviance']} | {r['precisao_dobras']} | {r['escolhido']} |",
        "| ---: | ---: | ---: | ---: | --- |",
    ]
    for c in res["validacao"]["celulas"]:
        linhas.append(
            f"| {_lam(c['lambda'], lang)} | {e5._f(c['perda_media'], lang, 5)} | {_dev(c['deviance'], lang)} | "
            f"{pct(c['precisao_5'])} ({n(c['positivas_no_topo'])} {r['de']} {n(c['topo'])}) | "
            f"{_sim(c['lambda'] == lam, r)} |"
        )
    mf = res["modelo_final"]
    cons = ", ".join(f"`{c}`" for c in mf["colunas_constantes_no_treino"]) or r["nenhuma"]
    convergiu = mf["convergiu"] and all(c["convergiu"] for c in res["validacao"]["celulas"])
    final = r["final"].format(lam=_lam(lam, lang), i=mf["iteracoes"], cons=cons)
    linhas += [
        "",
        final if convergiu else f"{final} {r['sem_convergir']}",
        "",
        f"## {r['medida']}",
        "",
        r["medida_nota"].format(ea=n(mp["empresa_anos"]), c=n(mp["companhias"]), p=n(mp["positivas"])),
        "",
        f"| {r['ordenacao']} | {r['precisao']} 1% | {r['precisao']} 5% | {r['precisao']} 10% | {r['lift']} 5% | "
        f"{r['dif']} | {r['li']} | {r['dr_decis_topo']} | {r['li']} |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    cels = res["medida"]["celulas"]
    for c in cels:
        linhas.append(
            f"| {nome(c['ordenacao'])} | {pct(c['precisao_1%'])} | {pct(c['precisao_5%'])} | "
            f"{pct(c['precisao_10%'])} | {e5._f(c['lift_5%'], lang, 2)} | "
            f"{pp(c.get('dif_precisao_5_contra_alavancagem'))} | {pp(c.get('dif_precisao_5_limite_inferior'))} | "
            f"{pp(c.get('dr_decis_topo_5'))} | {pp(c.get('dr_decis_topo_5_limite_inferior'))} |"
        )
    lg = next(c for c in cels if c["ordenacao"] == "logit")
    linhas += [
        "",
        r["z2"].format(d=pp(lg["dr_decis_z2_topo_5"]), l=pp(lg["dr_decis_z2_topo_5_limite_inferior"])),
        "",
        r["acrescenta"] if res["criterio"]["acrescenta"] else r["nao_acrescenta"],
        "",
        f"## {r['descricoes']}",
        "",
        r["ndcg_nota"],
        "",
        f"| {r['ordenacao']} | NDCG@1% | NDCG@2% | NDCG@3% |",
        "| --- | ---: | ---: | ---: |",
    ]
    linhas += [
        f"| {nome(c['ordenacao'])} | {e5._f(c['ndcg_1%'], lang, 3)} | {e5._f(c['ndcg_2%'], lang, 3)} | "
        f"{e5._f(c['ndcg_3%'], lang, 3)} |"
        for c in cels
    ]
    sob = {c["com"]: c for c in res["sobreposicao"]["celulas"]}
    linhas += [
        "",
        r["sobreposicao"].format(k=n(sob["c1"]["topo"]), c1=pct(sob["c1"]["fracao"]), r2a=pct(sob["r2a"]["fracao"])),
        "",
        r["coef_nota"].format(b0=e5._f(res["coeficientes"]["intercepto"], lang, 3), lam=_lam(lam, lang)),
        "",
        f"| {r['item']} | {r['coef_log']} | {r['coef_ausencia']} |",
        "| --- | ---: | ---: |",
    ]
    for c in res["coeficientes"]["itens"]:
        aus = "—" if c["ausencia_constante_no_treino"] else e5._f(c["ausencia"], lang, 3)
        linhas.append(f"| `{c['item']}` | {e5._f(c['log_com_sinal'], lang, 3)} | {aus} |")
    cob = res["cobertura"]["celulas"]
    linhas += [
        "",
        r["cobertura_nota"],
        "",
        f"| {r['item']} | " + " | ".join(str(c["exercicio"]) for c in cob) + " |",
        "| --- | " + " | ".join("---:" for _ in cob) + " |",
    ]
    for item in res["itens"]:
        linhas.append(f"| `{item}` | " + " | ".join(f"{round(100 * c[item])}%" for c in cob) + " |")
    linhas += [
        f"| {r['ea']} | " + " | ".join(n(c["empresa_anos"]) for c in cob) + " |",
        "",
        r["detalhes"],
        "",
    ]
    return "\n".join(linhas)


# ---- o relatório curto (PT e EN), gerado do resultado ----

RELATORIOS = {"pt": registro.RELATORIOS / f"{ID}-v{VERSAO}.md", "en": registro.RELATORIOS_EN / f"{ID}-v{VERSAO}.md"}


def _cob(x: float) -> str:
    """A cobertura como no documento: a fração em porcento inteiro."""
    return f"{100 * x:.0f}%"


def premissas_da_leitura(res: Mapping[str, Any]) -> list[str]:
    """As afirmações do relatório curto que não são só números, conferidas no resultado. A leitura foi escrita para
    este resultado: se uma premissa falhar, o relatório não é gerado."""
    val = res["validacao"]["celulas"]
    perdas = [c["perda_media"] for c in val]
    prec = {c["lambda"]: c["precisao_5"] for c in val}
    med = {c["ordenacao"]: c for c in res["medida"]["celulas"]}
    lg, cr = med["logit"], res["criterio"]
    reais = [k for k in med if k != "sorteio"]
    p1 = sorted(reais, key=lambda k: -med[k]["precisao_1%"])
    sob = [c["fracao"] for c in res["sobreposicao"]["celulas"]]
    cob = res["cobertura"]["celulas"]
    cond = {
        "o λ escolhido é o maior da grade, com a perda caindo a cada λ": res["lambda_escolhido"] == max(GRADE)
        and [c["lambda"] for c in val] == list(GRADE)
        and all(a > b for a, b in zip(perdas, perdas[1:], strict=False)),
        "a precisão das dobras é a maior no λ escolhido": all(
            prec[res["lambda_escolhido"]] > v for k, v in prec.items() if k != res["lambda_escolhido"]
        ),
        "todos os ajustes convergiram": all(c["convergiu"] for c in val) and res["modelo_final"]["convergiu"],
        "falha a precisão e passa a DR": not cr["acrescenta"]
        and not e5._positivo(cr["dif_precisao_5_limite_inferior"])
        and e5._positivo(cr["dr_decis_topo_5_limite_inferior"]),
        "no 1%, o logit atrás só do R2a e acima da alavancagem": p1[:2] == ["r2a", "logit"]
        and lg["precisao_1%"] > med["alavancagem"]["precisao_1%"],
        "nos 5%, o logit abaixo da alavancagem, do R2a, da C1 e da (d) e acima do v1": med["r2a"]["precisao_5%"]
        > med["c1"]["precisao_5%"]
        > med["d"]["precisao_5%"]
        > med["alavancagem"]["precisao_5%"]
        > lg["precisao_5%"]
        > med["v1"]["precisao_5%"],
        "o histórico de 4.02 empata com a alavancagem nos 5%": med["historico_402"]["precisao_5%"]
        == med["alavancagem"]["precisao_5%"],
        "a DR do topo abaixo da do R2a, da C1 e da (d)": med["r2a"]["dr_decis_topo_5"]
        > med["c1"]["dr_decis_topo_5"]
        > med["d"]["dr_decis_topo_5"]
        > lg["dr_decis_topo_5"],
        "a DR nos decis do Z'' sem limite inferior acima de zero": not e5._positivo(
            lg["dr_decis_z2_topo_5_limite_inferior"]
        ),
        "o NDCG@1% do logit à frente de todas; em 2% e 3%, atrás do R2a e da (d)": all(
            lg["ndcg_1%"] > med[k]["ndcg_1%"] for k in reais if k != "logit"
        )
        and all(lg[f"ndcg_{q}"] < min(med["r2a"][f"ndcg_{q}"], med["d"][f"ndcg_{q}"]) for q in ("2%", "3%")),
        "a sobreposição com a C1 e com o R2a entre 15% e 30%": all(0.15 < f < 0.30 for f in sob),
        "o ivao abaixo de 10% e o ppegt caindo de mais de 15% para menos de 10%": max(c["ivao"] for c in cob) < 0.10
        and cob[0]["ppegt"] > 0.15
        and cob[-1]["ppegt"] < 0.10,
    }
    return [k for k, ok in cond.items() if not ok]


def relatorio(res: Mapping[str, Any], lang: str) -> str:
    """O relatório curto do US-EXP-007, com os números do JSON do resultado."""
    from chiocca.laboratorio.eua.us_exp_007_textos import TEXTO_DO_RELATORIO

    if falhas := premissas_da_leitura(res):
        raise ValueError("a leitura do relatório não vale para este resultado: " + "; ".join(falhas))
    n, pp, pct = (lambda x: e5._n(x, lang)), (lambda x: e5._pp(x, lang)), (lambda x: e5._pct(x, lang))
    u = res["universo"]
    val = {c["lambda"]: c for c in res["validacao"]["celulas"]}
    lam = res["lambda_escolhido"]
    med = {c["ordenacao"]: c for c in res["medida"]["celulas"]}
    lg = med["logit"]
    sob = {c["com"]: c for c in res["sobreposicao"]["celulas"]}
    cob = res["cobertura"]["celulas"]
    ivao = [c["ivao"] for c in cob]
    f = {
        "ea": n(u["empresa_anos"]),
        "c": n(u["companhias"]),
        "p": n(u["positivas"]),
        "l0": _lam(min(GRADE), lang),
        "perda0": e5._f(val[min(GRADE)]["perda_media"], lang, 5),
        "perda1": e5._f(val[lam]["perda_media"], lang, 5),
        "lam": _lam(lam, lang),
        "pdob": pct(val[lam]["precisao_5"]),
        "it": n(res["modelo_final"]["iteracoes"]),
        "p5": pct(lg["precisao_5%"]),
        "pa": pct(med["alavancagem"]["precisao_5%"]),
        "dif": pp(lg["dif_precisao_5_contra_alavancagem"]),
        "difl": pp(lg["dif_precisao_5_limite_inferior"]),
        "drd": pp(lg["dr_decis_topo_5"]),
        "drdl": pp(lg["dr_decis_topo_5_limite_inferior"]),
        "p1": pct(lg["precisao_1%"]),
        "pa1": pct(med["alavancagem"]["precisao_1%"]),
        "pr1": pct(med["r2a"]["precisao_1%"]),
        "pr": pct(med["r2a"]["precisao_5%"]),
        "pc": pct(med["c1"]["precisao_5%"]),
        "pd": pct(med["d"]["precisao_5%"]),
        "pv": pct(med["v1"]["precisao_5%"]),
        "ph": pct(med["historico_402"]["precisao_5%"]),
        "dr": pp(med["r2a"]["dr_decis_topo_5"]),
        "dc": pp(med["c1"]["dr_decis_topo_5"]),
        "dd": pp(med["d"]["dr_decis_topo_5"]),
        "z": pp(lg["dr_decis_z2_topo_5"]),
        "zl": pp(lg["dr_decis_z2_topo_5_limite_inferior"]),
        "n1": e5._f(lg["ndcg_1%"], lang, 3),
        "nr1": e5._f(med["r2a"]["ndcg_1%"], lang, 3),
        "k": n(sob["c1"]["topo"]),
        "sc": pct(sob["c1"]["fracao"]),
        "sr": pct(sob["r2a"]["fracao"]),
        "iv0": _cob(min(ivao)),
        "iv1": _cob(max(ivao)),
        "pp0": _cob(cob[0]["ppegt"]),
        "a0": str(cob[0]["exercicio"]),
        "pp1": _cob(cob[-1]["ppegt"]),
        "a1": str(cob[-1]["exercicio"]),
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
