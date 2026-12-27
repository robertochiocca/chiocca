"""O índice de pesos aprendidos (BR-EXP-008, desenho aprovado por Roberto em 25/12/2026): a conta, sem ler nenhum dado.

Os seis ingredientes, em reais ÷ ativo médio, com o valor negativo contando zero (`ingredientes`). J, F e R são as
partes da D1 do BR-EXP-003 (`br_exp_003.partes_da_d1`), sem mudar nenhuma linha. Cada ingrediente é limitado ao
percentil 99 e dividido pelo desvio-padrão dos anos de aprendizado do próprio país (`constantes`, `trata`).

O modelo (`ajusta`) é uma regressão logística com seis pesos, nenhum negativo, e controles que não entram na nota: país
× exercício e decil de alavancagem. O objetivo é o do US-EXP-007 (`us_exp_007.logit_l2`): −Σ peso × log-verossimilhança
+ (λ ÷ 2) × ‖pesos do índice‖², sem penalidade nos controles, como lá no intercepto. O mínimo é achado por Newton com um
conjunto ativo: os pesos entram um a um, e o que ficaria negativo volta a zero. `violacao` mede o quanto falta para as
condições de ótimo.

A escolha (`aprende`) usa as dobras por companhia do US-EXP-007, em cada país, e o λ de menor perda fora da dobra. A
nota de cada companhia fora da dobra sai dos pesos aprendidos sem ela.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from fractions import Fraction
from typing import Any

import numpy as np
import pandas as pd

from chiocca.laboratorio.brasil import br_exp_003 as e3
from chiocca.laboratorio.eua import us_exp_005 as e5
from chiocca.laboratorio.eua import us_exp_006_v2 as e6
from chiocca.laboratorio.eua import us_exp_007 as e7

JUROS, FORNECEDORES, RECEBIVEIS, ESTOQUES = "juros", "fornecedores", "recebiveis", "estoques"
RESTO, CAIXA = "resto_do_lucro", "caixa"
INGREDIENTES = (JUROS, FORNECEDORES, RECEBIVEIS, ESTOQUES, RESTO, CAIXA)
SETIMO = "menor_entre_caixa_e_divida"  # só na descrição
PAISES = ("brasil", "eua")
PERCENTIL = 99
PESOS_IGUAIS = np.ones(len(INGREDIENTES))
APRENDIDA, SIMPLES = "aprendida", "simples"
DECIS = 10
ITERACOES, TOLERANCIA = 200, 1e-10

Contas = Mapping[str, float | None]
Dados = dict[str, Any]


# ----------------------------------------------------------------------------------------------------------------------
# Os ingredientes de uma empresa-ano


def _disponivel(c: Contas) -> float | None:
    caixa, aplicacoes = c.get("caixa_equivalentes"), c.get("aplicacoes_financeiras")
    return None if caixa is None or aplicacoes is None else caixa + aplicacoes


def _estoque_bruto(t: Contas, t1: Contas) -> float | None:
    return e3._alem(t.get("estoques"), t1.get("estoques"), t["custo_vendas"], t1["custo_vendas"])


def _que_nao_rende(t: Contas, t1: Contas, taxa: float | None) -> float | None:
    """A taxa do ano × a média do caixa com as aplicações, menos as receitas financeiras."""
    agora, antes, receita = _disponivel(t), _disponivel(t1), t.get("receitas_financeiras")
    if taxa is None or agora is None or antes is None or receita is None:
        return None
    return taxa * (agora + antes) / 2 - receita


def ingredientes(t: Contas, t1: Contas, taxa: float | None, com_caixa: bool = True) -> dict[str, float] | None:
    """Os seis, ÷ ativo médio de t e t−1. A conta que falta, ou o divisor igual a zero, faz o ingrediente contar zero;
    sem lucro líquido, caixa operacional ou ativo, a empresa-ano não tem valor (None). Sem `com_caixa` (os EUA), o sexto
    conta zero."""
    partes, medio = e3.partes_da_d1(t, t1, taxa), e6._medio(t, t1)
    lucro, operacional = t["lucro_liquido"], t["caixa_operacional"]
    if partes is None or medio is None or lucro is None or operacional is None:
        return None
    f, r, bruto = partes["F"], partes["R"], e3._acima(_estoque_bruto(t, t1))
    em_reais = {
        JUROS: partes["J"],
        FORNECEDORES: f,
        RECEBIVEIS: r,
        ESTOQUES: e3._acima(bruto - f),
        RESTO: e3._acima(lucro - operacional + f - r - bruto),
        CAIXA: e3._acima(_que_nao_rende(t, t1, taxa)) if com_caixa else 0.0,
    }
    return {k: v / medio for k, v in em_reais.items()}


def faltas(t: Contas, t1: Contas, taxa: float | None, com_caixa: bool = True) -> dict[str, bool]:
    """Os ingredientes que contam zero porque falta uma conta ou porque o divisor é zero. O resto do lucro sempre tem
    valor: nele, a parte que falta conta zero."""
    juros = t["despesas_financeiras"] is None or taxa is None or e3._divida(t) is None or e3._divida(t1) is None

    def sem(conta: str, fluxo: str) -> bool:
        return e3._alem(t.get(conta), t1.get(conta), t[fluxo], t1[fluxo]) is None

    return {
        JUROS: juros,
        FORNECEDORES: sem("fornecedores", "custo_vendas"),
        RECEBIVEIS: sem("contas_a_receber", "receita_liquida"),
        ESTOQUES: sem("estoques", "custo_vendas"),
        RESTO: False,
        CAIXA: com_caixa and _que_nao_rende(t, t1, taxa) is None,
    }


def setimo(t: Contas, t1: Contas) -> float | None:
    """Só na descrição: o menor valor entre o caixa (com as aplicações) e a dívida, ÷ ativo médio."""
    medio, caixa, divida = e6._medio(t, t1), _disponivel(t), e3._divida(t)
    if medio is None:
        return None
    return 0.0 if caixa is None or divida is None else e3._acima(min(caixa, divida)) / medio


# ----------------------------------------------------------------------------------------------------------------------
# O tratamento


def constantes(x: np.ndarray) -> dict[str, np.ndarray]:
    """O percentil 99 e o desvio-padrão (populacional, depois do limite) de cada ingrediente, nas linhas com valor."""
    com = x[~np.isnan(x).any(axis=1)]
    p = np.percentile(com, PERCENTIL, axis=0)
    return {"percentil_99": p, "desvio": np.minimum(com, p).std(axis=0)}


def trata(x: np.ndarray, c: Mapping[str, np.ndarray]) -> np.ndarray:
    """O valor limitado ÷ o desvio. O ingrediente que é zero para todos fica zero; sem valor continua sem valor."""
    limitado = np.minimum(x, c["percentil_99"])
    desvio = np.asarray(c["desvio"], dtype=float)
    return np.divide(limitado, desvio, out=np.where(np.isnan(x), np.nan, 0.0), where=(desvio > 0) & ~np.isnan(x))


def nota(z: np.ndarray, pesos: np.ndarray) -> np.ndarray:
    """A soma dos ingredientes tratados, cada um com o seu peso; os controles não entram."""
    out: np.ndarray = z @ pesos
    return out


def nota_congelada(x: np.ndarray, indice: Mapping[str, Any], pais: str = PAISES[0]) -> np.ndarray:
    """A nota da versão que segue, com os pesos e as constantes do país no arquivo congelado: as do Brasil
    (BR-EXP-006 v2), salvo se for pedido outro (os EUA, no US-EXP-011)."""
    if tuple(indice["ingredientes"]) != INGREDIENTES:
        raise ValueError("o índice congelado não tem os seis ingredientes, na ordem do código")

    def valores(d: Mapping[str, float]) -> np.ndarray:
        return np.array([d[k] for k in INGREDIENTES], dtype=float)

    c = {k: valores(v) for k, v in indice["constantes"][pais].items()}
    return nota(trata(x, c), valores(indice["pesos"][indice["segue"]]))


# ----------------------------------------------------------------------------------------------------------------------
# O ajuste


def controles(celula: np.ndarray, decil: np.ndarray) -> np.ndarray:
    """Uma coluna por célula de país × exercício e uma por decil de alavancagem, menos o primeiro."""
    if ((decil < 0) | (decil >= DECIS)).any():
        raise ValueError("empresa-ano sem decil de alavancagem no aprendizado")
    return np.column_stack([*(celula == c for c in np.unique(celula)), *(decil == k for k in range(1, DECIS))]).astype(
        float
    )


def _probabilidade(eta: np.ndarray) -> np.ndarray:
    out: np.ndarray = np.exp(-np.logaddexp(0.0, -eta))
    return out


def _valor(teta: np.ndarray, xx: np.ndarray, y: np.ndarray, w: np.ndarray, lam: float, k: int) -> float:
    eta = xx @ teta
    return float(w @ (np.logaddexp(0.0, eta) - y * eta) + lam / 2 * (teta[:k] @ teta[:k]))


def _newton(xx: np.ndarray, y: np.ndarray, w: np.ndarray, lam: float, k: int, inicio: np.ndarray | None) -> np.ndarray:
    """O mínimo livre, com a penalidade só nas `k` primeiras colunas. Se o passo inteiro não diminui o objetivo, metade
    dele, e assim por diante."""
    pen = np.r_[np.full(k, float(lam)), np.zeros(xx.shape[1] - k)]
    teta = np.zeros(xx.shape[1]) if inicio is None else np.array(inicio, dtype=float)
    yf = y.astype(float)
    aqui = _valor(teta, xx, yf, w, lam, k)
    for _ in range(ITERACOES):
        p = _probabilidade(xx @ teta)
        curva = xx.T @ (xx * (w * p * (1.0 - p))[:, None]) + np.diag(pen)
        passo = np.linalg.solve(curva, xx.T @ (w * (yf - p)) - pen * teta)
        if np.abs(passo).max() < TOLERANCIA:
            return teta + passo
        while (novo := _valor(teta + passo, xx, yf, w, lam, k)) > aqui + 1e-12 * abs(aqui):
            passo = passo / 2
            if np.abs(passo).max() < TOLERANCIA:
                break
        teta, aqui = teta + passo, novo
    raise ValueError("o ajuste não convergiu")


def ajusta(x: np.ndarray, c: np.ndarray, y: np.ndarray, w: np.ndarray, lam: float) -> dict[str, Any]:
    """Os pesos (nenhum negativo) e os coeficientes dos controles que minimizam o objetivo, e a maior violação das
    condições de ótimo: o gradiente zero nos pesos positivos e nos controles, e não negativo nos pesos zerados."""
    eventos, linhas = c.T @ y.astype(float), c.sum(axis=0)
    if ((eventos == 0) | (eventos == linhas)).any():
        raise ValueError("um controle sem acontecimento (ou só com acontecimentos) não tem coeficiente finito")
    k = x.shape[1]
    teta = np.r_[np.zeros(k), _newton(c, y, w, lam, 0, None)]
    livres: list[int] = []

    def gradiente() -> np.ndarray:
        p = _probabilidade(x @ teta[:k] + c @ teta[k:])
        g: np.ndarray = np.r_[x.T @ (w * (p - y)) + lam * teta[:k], c.T @ (w * (p - y))]
        return g

    folga = 1e-9 * float(w.sum())
    while True:
        g = gradiente()
        fora = [j for j in range(k) if j not in livres and g[j] < -folga]
        if not fora:
            break
        livres.append(min(fora, key=lambda j: g[j]))
        while True:
            colunas = [*livres, *range(k, len(teta))]
            alvo = np.array(teta)
            alvo[colunas] = _newton(np.column_stack([x[:, livres], c]), y, w, lam, len(livres), teta[colunas])
            negativos = [j for j in livres if alvo[j] <= 0]
            if not negativos:
                teta = alvo
                break
            passo = min(teta[j] / (teta[j] - alvo[j]) for j in negativos)
            teta = teta + passo * (alvo - teta)
            saem = [j for j in negativos if teta[j] <= 1e-15 or teta[j] / max(1.0, abs(alvo[j])) <= 1e-12]
            for j in saem:
                teta[j] = 0.0
                livres.remove(j)
    g = gradiente()
    presos = [j for j in range(k) if j not in livres]
    violacao = max([float(abs(g[j])) for j in (*livres, *range(k, len(g)))] + [float(-g[j]) for j in presos] + [0.0])
    return {"pesos": np.array(teta[:k]), "controles": np.array(teta[k:]), "violacao": violacao}


# ----------------------------------------------------------------------------------------------------------------------
# Os dois países juntos, as dobras e a escolha do λ


def junta(paises: Mapping[str, Mapping[str, np.ndarray]], semente: int) -> Dados:
    """As empresa-anos dos dois países, com o ingrediente tratado, o decil de alavancagem no exercício e no país, a
    dobra da companhia e o peso. Entram no aprendizado (`usa`) as que têm valor, alavancagem e o acontecimento visível;
    os dois países têm o mesmo peso total, e o peso médio é 1."""
    partes: list[Dados] = []
    todas = {}
    for i, pais in enumerate(PAISES):
        d = paises[pais]
        x = np.asarray(d["x"], dtype=float)
        todas[pais] = c = constantes(x)
        quadro = pd.DataFrame({"exercicio": d["exercicio"], "alavancagem": d["alavancagem"]})
        partes.append(
            {
                "pais": np.full(len(x), i),
                "codigo": np.asarray(d["codigo"], dtype=np.int64),
                "exercicio": np.asarray(d["exercicio"], dtype=np.int64),
                "alavancagem": np.asarray(d["alavancagem"], dtype=float),
                "z": trata(x, c),
                "decil": e5.decis(quadro, "alavancagem"),
                "dobra": e7.dobras(np.asarray(d["codigo"]), semente),
                "com_a_medida": np.asarray(d["com_a_medida"], dtype=bool),
                "y": np.asarray(d["y"], dtype=bool),
            }
        )
    out: Dados = {k: np.concatenate([p[k] for p in partes]) for k in partes[0]}
    out["usa"] = out["com_a_medida"] & (out["decil"] >= 0) & ~np.isnan(out["z"]).any(axis=1)
    n = np.array([(out["usa"] & (out["pais"] == i)).sum() for i in range(len(PAISES))])
    out["peso"] = np.where(out["usa"], n.sum() / (len(PAISES) * n[out["pais"]]), 0.0)
    out["celula"] = out["pais"] * 10_000 + out["exercicio"]
    out["constantes"] = todas
    return out


def _controles_de(d: Dados) -> np.ndarray:
    """Os controles de todas as linhas, com as mesmas colunas em qualquer dobra; a linha sem decil não é usada."""
    return controles(d["celula"], np.maximum(d["decil"], 0))


def fora_da_dobra(d: Dados, lam: float) -> dict[str, Any]:
    """Cada dobra julgada pelos pesos das outras quatro: a perda logarítmica média das linhas do aprendizado, com o peso
    de cada país, e a nota de todas as empresa-anos com valor."""
    c, notas, pesos, soma = _controles_de(d), np.full(len(d["y"]), np.nan), [], 0.0
    for k in range(e7.DOBRAS):
        treino, teste = d["usa"] & (d["dobra"] != k), d["dobra"] == k
        a = ajusta(d["z"][treino], c[treino], d["y"][treino], d["peso"][treino], lam)
        notas[teste] = nota(d["z"][teste], a["pesos"])
        julga = teste & d["usa"]
        eta = nota(d["z"][julga], a["pesos"]) + c[julga] @ a["controles"]
        soma += float(d["peso"][julga] @ (np.logaddexp(0.0, eta) - d["y"][julga] * eta))
        pesos.append(a["pesos"])
    return {"perda_media": soma / float(d["peso"].sum()), "nota": notas, "pesos": pesos}


def aprende(d: Dados) -> dict[str, Any]:
    """O λ de menor perda fora da dobra (no empate, o maior), os pesos finais com todas as linhas e a nota fora da dobra
    com esse λ."""
    por = {lam: fora_da_dobra(d, lam) for lam in e7.GRADE}
    lam = e7.escolhe_lambda({k: v["perda_media"] for k, v in por.items()})
    u = d["usa"]
    final = ajusta(d["z"][u], _controles_de(d)[u], d["y"][u], d["peso"][u], lam)
    return {
        "validacao": [{"lambda": k, "perda_media": v["perda_media"]} for k, v in por.items()],
        "lambda": lam,
        "pesos": final["pesos"],
        "violacao": final["violacao"],
        "nota_fora_da_dobra": por[lam]["nota"],
        "pesos_por_dobra": por[lam]["pesos"],
    }


def porta(precisoes: Mapping[str, Fraction], boba: Fraction, base: Fraction) -> dict[str, Any]:
    """Segue a versão de maior precisão fora da dobra no Brasil; no empate, a simples. Ela só passa se acertar mais que
    o sorteio (a taxa de base) e mais que a regra boba."""
    segue = APRENDIDA if precisoes[APRENDIDA] > precisoes[SIMPLES] else SIMPLES
    p = precisoes[segue]
    return {"segue": segue, "acima_do_sorteio": p > base, "acima_da_regra_boba": p > boba, "passa": p > max(base, boba)}


def lista(valores: Sequence[float] | np.ndarray) -> list[float | None]:
    return [float(v) if math.isfinite(v) else None for v in np.asarray(valores, dtype=float).tolist()]
