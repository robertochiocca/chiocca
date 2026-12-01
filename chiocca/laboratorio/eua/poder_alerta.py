"""O poder da pergunta principal do teste confirmatório, por simulação (decisão de Roberto de 30/11/2026: a confirmação
passa a ter duas perguntas; seção 10 de docs/laboratorio-eua.md, só plano). Exploratório, não registrado; nenhum dado
novo: usa só os exercícios de 2011 a 2024 da tabela do cálculo único e o M-score da variante (d) do US-EXP-008.

A pergunta principal: o alerta do v1 (congelado) se liga às republicações dentro dos decis de alavancagem? A medida é
a DR dentro dos decis (a de us_exp_005), com o erro calibrado: o desvio de um bootstrap por companhia que refaz os decis
em cada reamostragem. A linearização, que fixa os decis (e que subestimou o erro da medida (ii) do primeiro cálculo),
fica relatada ao lado, para mostrar a correção. A possível segunda pergunta principal: o alerta da variante (d) do
M-score (M > −1,78), com a correção de Holm se as duas entrarem.

Os efeitos são os de cada exercício de 2011 a 2024: cada réplica escolhe ao acaso um bloco de 1, 2 ou 3 exercícios
seguidos de 2011 a 2024 e sorteia, com reposição, as companhias do bloco, cada uma com todas as suas empresa-anos nele.
O erro de cada réplica sai do bootstrap por companhia dentro dela (o sorteio dos exercícios não entra no erro: com 1 a
3 exercícios, não há como sorteá-los). A calibração é conferida dentro de um mesmo exercício e sem efeito (o desfecho
sorteado de novo dentro de cada exercício e decil de alavancagem).

Versão 2 (desenho provisório de Roberto de 01/12/2026): uma pergunta principal só, o alerta do v1, sem Holm; a (d) e a
C1 como secundárias; os desenhos de 1 a 5 exercícios, com a mesma semente (os de 1 a 3 repetem a versão 1, conferido
na execução) e a variação do efeito entre os blocos de exercícios de cada desenho.

Uso: python -m chiocca.laboratorio.eua.poder_alerta --rodar        (grava PODER-ALERTA-v2.json)
     python -m chiocca.laboratorio.eua.poder_alerta --documentos   (regera o bloco gerado da seção 10, PT e EN)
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
from chiocca.laboratorio import procedencia, registro, reserva, saida
from chiocca.laboratorio.eua import poder
from chiocca.laboratorio.eua import us_exp_005 as e5
from chiocca.laboratorio.eua import us_exp_008 as e8
from chiocca.sinais_amostra import CORTE_M

ID, VERSAO = "PODER-ALERTA", 2
ANOS = tuple(range(2011, 2025))
DESENHOS = poder.DESENHOS
ALERTAS = ("v1", "d")
REPLICAS = 2000
REPLICAS_NULAS = 1000
REPLICAS_NO_ANO = 200
INTERNAS = 100  # as reamostragens do bootstrap por companhia dentro de cada réplica
SEMENTE = 20270430
Z95 = poder.Z95
META = poder.META
DESTINO = registro.RESULTADOS / f"{ID}-v{VERSAO}.json"
ANTERIOR = registro.RESULTADOS / f"{ID}-v1.json"  # os desenhos de 1 a 3 exercícios, que a versão 2 repete
SECOES = poder.SECOES
INICIO, FIM = "<!-- poder-alerta: inicio do bloco gerado -->", "<!-- poder-alerta: fim do bloco gerado -->"
COLUNAS = [*e5.COLUNAS]


# ---- as peças, testadas com dados sintéticos ----


def decis(exercicio: np.ndarray, valor: np.ndarray) -> np.ndarray:
    """O decil (0 a 9) dentro de cada exercício, igual a us_exp_005.decis (qcut sobre rank(method="first")), sem o
    pandas: o rank estável e as bordas pelos quantis lineares dos ranks; -1 sem valor."""
    out = np.full(len(valor), -1, dtype=np.int64)
    for a in np.unique(exercicio):
        i = np.flatnonzero((exercicio == a) & ~np.isnan(valor))
        n = len(i)
        if n == 0:
            continue
        r = np.empty(n)
        r[np.argsort(valor[i], kind="stable")] = np.arange(1, n + 1)
        bordas = np.quantile(np.arange(1, n + 1, dtype=float), np.linspace(0, 1, 11))
        out[i] = np.clip(np.searchsorted(bordas[1:-1], r, side="left"), 0, 9)
    return out


def dr_decis(dec: np.ndarray, alerta: np.ndarray, y: np.ndarray) -> float:
    """A DR dentro dos decis, a mesma de us_exp_005.dr_nos_decis, numa amostra inteira."""
    return float(e5.dr_nos_decis(dec, alerta, y)[0](np.arange(len(dec))))


def indices(inicio: np.ndarray, tamanho: np.ndarray, sorteio: np.ndarray) -> np.ndarray:
    """As linhas de um sorteio de grupos contíguos (cada grupo com o início e o tamanho dados), na ordem do sorteio."""
    t = tamanho[sorteio]
    deslocamento = np.repeat(inicio[sorteio] - np.concatenate([[0], np.cumsum(t)[:-1]]), t)
    out: np.ndarray = deslocamento + np.arange(int(t.sum()))
    return out


def erro_bootstrap(
    ex: np.ndarray,
    alav: np.ndarray,
    alertas: Mapping[str, np.ndarray],
    y: np.ndarray,
    inicio: np.ndarray,
    tamanho: np.ndarray,
    internas: int,
    rng: np.random.Generator,
) -> dict[str, float]:
    """O desvio da DR nos decis num bootstrap por companhia (os grupos contíguos) que refaz os decis a cada vez."""
    est = {a: np.empty(internas) for a in alertas}
    for b in range(internas):
        i = indices(inicio, tamanho, rng.integers(len(inicio), size=len(inicio)))
        dec = decis(ex[i], alav[i])
        for a, x in alertas.items():
            est[a][b] = dr_decis(dec, x[i], y[i])
    return {a: float(np.nanstd(v, ddof=1)) for a, v in est.items()}


def medidas(
    ex: np.ndarray,
    alav: np.ndarray,
    alertas: Mapping[str, np.ndarray],
    y: np.ndarray,
    inicio: np.ndarray,
    tamanho: np.ndarray,
    internas: int,
    rng: np.random.Generator,
) -> dict[str, dict[str, float]]:
    """Para cada alerta: a DR nos decis, o erro do bootstrap por companhia (calibrado) e o da linearização."""
    dec = decis(ex, alav)
    grupo = np.repeat(np.arange(len(inicio)), tamanho)
    boot = erro_bootstrap(ex, alav, alertas, y, inicio, tamanho, internas, rng)
    out = {}
    for a, x in alertas.items():
        est, lin = poder.dr_nos_decis(dec, x.astype(bool), y.astype(bool), grupo)
        out[a] = {"efeito": dr_decis(dec, x, y), "erro_bootstrap": boot[a], "erro_linearizacao": lin}
        ambos_vazios = math.isnan(est) and math.isnan(out[a]["efeito"])
        if not ambos_vazios and not math.isclose(est, out[a]["efeito"], abs_tol=1e-12):
            raise SystemExit("poder_alerta: a DR da linearização difere da DR nos decis")
    return out


def p_unilateral(efeito: float, erro: float) -> float:
    """O p-valor unilateral (efeito maior que zero) pela normal."""
    if not (math.isfinite(efeito) and math.isfinite(erro)) or erro <= 0:
        return math.nan
    return 0.5 * math.erfc(efeito / erro / math.sqrt(2))


def holm(p1: float, p2: float, alfa: float = 0.05) -> tuple[bool, bool]:
    """A correção de Holm para duas perguntas: a de menor p-valor com alfa/2; a outra, com alfa, só se a primeira
    rejeitou."""
    if math.isnan(p1) or math.isnan(p2):
        return False, False
    menor, maior = (p1, p2) if p1 <= p2 else (p2, p1)
    r_menor = menor <= alfa / 2
    r_maior = r_menor and maior <= alfa
    return (r_menor, r_maior) if p1 <= p2 else (r_maior, r_menor)


def sem_efeito(ex: np.ndarray, alav: np.ndarray, y: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """O desfecho sorteado de novo dentro de cada exercício e decil de alavancagem (a hipótese nula)."""
    dec = decis(ex, alav)
    out = np.array(y)
    chave = ex.astype(np.int64) * 100 + dec
    for c in np.unique(chave):
        i = np.flatnonzero(chave == c)
        out[i] = y[rng.permutation(i)]
    return out


# ---- a simulação ----


class Populacao:
    """As colunas da população como arrays, com as linhas de cada companhia em cada exercício."""

    def __init__(self, s: pd.DataFrame) -> None:
        self.ex = s.exercicio.to_numpy(np.int64)
        self.cd = s.cd_cvm.to_numpy()
        self.alav = s.alavancagem.to_numpy(float)
        self.y = s.positiva.to_numpy(bool)
        self.alertas = {
            "v1": s.em_alerta.to_numpy(bool),
            "d": np.nan_to_num(s.m_d.to_numpy(float), nan=-np.inf) > CORTE_M,
        }

    def grupos(self, anos: tuple[int, ...]) -> list[np.ndarray]:
        linhas = np.flatnonzero(np.isin(self.ex, anos))
        return pd.Series(linhas).groupby(self.cd[linhas]).apply(lambda s: s.to_numpy()).tolist()

    def amostra(self, grupos: list[np.ndarray], rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """As linhas de um sorteio de companhias com reposição e o início e o tamanho de cada uma na amostra."""
        sorteio = rng.integers(len(grupos), size=len(grupos))
        partes = [grupos[j] for j in sorteio]
        tamanho = np.array([len(x) for x in partes])
        inicio = np.concatenate([[0], np.cumsum(tamanho)[:-1]])
        return np.concatenate(partes), inicio, tamanho


def _replica(
    pop: Populacao, grupos: list[np.ndarray], rng: np.random.Generator, nulo: bool, internas: int
) -> tuple[dict[str, dict[str, float]], int, int]:
    idx, inicio, tamanho = pop.amostra(grupos, rng)
    ex, alav, y = pop.ex[idx], pop.alav[idx], pop.y[idx]
    if nulo:
        y = sem_efeito(ex, alav, y, rng)
    alertas = {a: x[idx] for a, x in pop.alertas.items()}
    return medidas(ex, alav, alertas, y, inicio, tamanho, internas, rng), len(idx), int(y.sum())


def simula(pop: Populacao, k: int, replicas: int, nulas: int, internas: int, semente: int) -> dict[str, Any]:
    """O poder de cada pergunta (sozinha e com Holm) num desenho de K exercícios e a taxa de rejeição sem efeito."""
    rng = np.random.default_rng(semente + k)
    por_bloco = [pop.grupos(b) for b in poder.blocos(ANOS, k)]

    def roda(n: int, nulo: bool) -> dict[str, Any]:
        rej: dict[str, list[bool]] = {"v1": [], "d": [], "v1_holm": [], "d_holm": [], "alguma_holm": []}
        est: dict[str, list[float]] = {a: [] for a in ALERTAS}
        eb: dict[str, list[float]] = {a: [] for a in ALERTAS}
        el: dict[str, list[float]] = {a: [] for a in ALERTAS}
        n_ea: list[int] = []
        n_pos: list[int] = []
        for _ in range(n):
            m, ea, pos = _replica(pop, por_bloco[rng.integers(len(por_bloco))], rng, nulo, internas)
            p = {a: p_unilateral(m[a]["efeito"], m[a]["erro_bootstrap"]) for a in ALERTAS}
            h1, h2 = holm(p["v1"], p["d"])
            rej["v1"].append(p["v1"] <= 0.05)
            rej["d"].append(p["d"] <= 0.05)
            rej["v1_holm"].append(h1)
            rej["d_holm"].append(h2)
            rej["alguma_holm"].append(h1 or h2)
            for a in ALERTAS:
                est[a].append(m[a]["efeito"])
                eb[a].append(m[a]["erro_bootstrap"])
                el[a].append(m[a]["erro_linearizacao"])
            n_ea.append(ea)
            n_pos.append(pos)
        saida_: dict[str, Any] = {k_: float(np.mean(v)) for k_, v in rej.items()}
        saida_["empresa_anos_media"], saida_["positivas_media"] = float(np.mean(n_ea)), float(np.mean(n_pos))
        for a in ALERTAS:
            saida_[f"{a}_desvio_da_estimativa"] = float(np.nanstd(est[a], ddof=1))
            saida_[f"{a}_media_do_erro_bootstrap"] = float(np.nanmean(eb[a]))
            saida_[f"{a}_media_do_erro_linearizacao"] = float(np.nanmean(el[a]))
        return saida_

    com_efeito, sem = roda(replicas, False), roda(nulas, True)
    return {
        "poder": com_efeito,
        "sem_efeito": {k_: sem[k_] for k_ in ("v1", "d", "v1_holm", "d_holm", "alguma_holm")},
        "empresa_anos_media": com_efeito["empresa_anos_media"],
        "positivas_media": com_efeito["positivas_media"],
    }


def calibracao_no_ano(pop: Populacao, replicas: int, internas: int, semente: int) -> dict[str, Any]:
    """Num mesmo exercício (só o sorteio das companhias): o desvio das estimativas entre réplicas contra a média de cada
    erro, para cada alerta. Razão perto de 1: o erro está calibrado."""
    rng = np.random.default_rng(semente)
    celulas = []
    for ano in ANOS:
        grupos = pop.grupos((ano,))
        est: dict[str, list[float]] = {a: [] for a in ALERTAS}
        eb: dict[str, list[float]] = {a: [] for a in ALERTAS}
        el: dict[str, list[float]] = {a: [] for a in ALERTAS}
        for _ in range(replicas):
            m, _, _ = _replica(pop, grupos, rng, False, internas)
            for a in ALERTAS:
                est[a].append(m[a]["efeito"])
                eb[a].append(m[a]["erro_bootstrap"])
                el[a].append(m[a]["erro_linearizacao"])
        cel: dict[str, Any] = {"exercicio": ano, "companhias": len(grupos)}
        for a in ALERTAS:
            d = float(np.nanstd(est[a], ddof=1))
            cel[f"{a}_razao_bootstrap"] = _divide(d, float(np.nanmean(eb[a])))
            cel[f"{a}_razao_linearizacao"] = _divide(d, float(np.nanmean(el[a])))
        celulas.append(cel)
    razao = {
        f"{a}_{tipo}": float(np.nanmean([c[f"{a}_razao_{tipo}"] for c in celulas]))
        for a in ALERTAS
        for tipo in ("bootstrap", "linearizacao")
    }
    return {"celulas": celulas, "celulas_em_outros": 0, "celulas_suprimidas": 0, "razao_media": razao}


def _divide(a: float, b: float) -> float:
    return a / b if math.isfinite(b) and b > 0 else math.nan


def efeitos_por_exercicio(pop: Populacao) -> dict[str, Any]:
    celulas = []
    for ano in ANOS:
        i = np.flatnonzero(pop.ex == ano)
        dec = decis(pop.ex[i], pop.alav[i])
        celulas.append(
            {
                "exercicio": ano,
                "companhias": int(len(set(pop.cd[i].tolist()))),
                "empresa_anos": int(len(i)),
                "positivas": int(pop.y[i].sum()),
                **{a: dr_decis(dec, pop.alertas[a][i], pop.y[i]) for a in ALERTAS},
            }
        )
    return {"celulas": celulas, "celulas_em_outros": 0, "celulas_suprimidas": 0}


def entre_blocos(pop: Populacao, k: int) -> dict[str, Any]:
    """A DR nos decis de cada alerta em cada bloco de K exercícios seguidos de 2011 a 2024, na população inteira do
    bloco (sem sorteio): a variação do efeito entre exercícios que um desenho de K exercícios enfrenta."""
    est: dict[str, list[float]] = {a: [] for a in ALERTAS}
    for b in poder.blocos(ANOS, k):
        i = np.flatnonzero(np.isin(pop.ex, b))
        dec = decis(pop.ex[i], pop.alav[i])
        for a in ALERTAS:
            est[a].append(dr_decis(dec, pop.alertas[a][i], pop.y[i]))
    return {a: poder.resumo_dos_blocos(v) for a, v in est.items()}


# ---- a execução ----


def populacao(t: pd.DataFrame, intermediaria: pd.DataFrame) -> pd.DataFrame:
    """O universo do US-EXP-005 (as avaliadas pelo v1 de 2011 a 2024) com o M-score da (d) do US-EXP-008, casado pela
    ordem das não financeiras da tabela (a mesma em que o US-EXP-008 gravou a tabela intermediária)."""
    nf = t.amostra == e8.NF
    if len(intermediaria) != int(nf.sum()) or not (
        (intermediaria.cik.to_numpy(np.int64) == t.cd_cvm[nf].to_numpy(np.int64)).all()
        and (intermediaria.exercicio.to_numpy(np.int64) == t.exercicio[nf].to_numpy(np.int64)).all()
    ):
        raise SystemExit("poder_alerta: a tabela intermediária do US-EXP-008 não casa com as não financeiras da tabela")
    m_d = np.full(len(t), np.nan)
    m_d[nf.to_numpy()] = intermediaria.m_d.to_numpy(float)
    return e5.universo(t.assign(m_d=m_d))


def confere_efeitos(pop: Populacao, r5: Mapping[str, Any], r8: Mapping[str, Any], s: pd.DataFrame) -> list[str]:
    """As DR nos decis de 2011 a 2024 iguais às registradas no US-EXP-005 (v1) e no US-EXP-008 (d), e os decis iguais
    aos de us_exp_005.decis."""
    dec = decis(pop.ex, pop.alav)
    out = []
    if not (dec == e5.decis(s, "alavancagem")).all():
        out.append("os decis diferem dos de us_exp_005.decis")
    v1 = next(x for x in r5["parte_a"]["regras_e_sinais"]["celulas"] if x["regra"] == "v1")["dr_decis"]
    d = next(x for x in r8["parte_2"]["regras_e_sinais"]["celulas"] if x["regra"] == "d")["dr_decis"]
    for nome, esperado in (("v1", v1), ("d", d)):
        if not math.isclose(dr_decis(dec, pop.alertas[nome], pop.y), esperado, abs_tol=1e-12):
            out.append(f"a DR nos decis do {nome} difere da registrada")
    return out


def rodar() -> int:
    inicio = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    if (commit := poder.arvore_limpa()) is None:
        print(f"{ID}: há mudança local; nada é simulado")
        return 1
    origem = procedencia.arquivo("tabela_eua")
    t = reserva.le_tabela(COLUNAS, usa_desfecho=True, caminho=origem.caminho)
    inter, sha = reserva.le_intermediario(e8.INTERMEDIARIA)
    s = populacao(t, inter)
    pop = Populacao(s)
    r5 = json.loads(e8.RESULTADO_005.read_text(encoding="utf-8"))
    r8 = json.loads((registro.RESULTADOS / f"{e8.ID}-v{e8.VERSAO}.json").read_text(encoding="utf-8"))
    if problemas := confere_efeitos(pop, r5, r8, s):
        print(f"{ID}: {problemas}; nada é simulado")
        return 1
    dec = decis(pop.ex, pop.alav)
    print(f"{ID}: universo e DR registradas conferidos ({len(s)} empresa-anos)")
    resultado: dict[str, Any] = {
        "id": ID,
        "versao": VERSAO,
        "rotulo": dict(registro.ROTULO),
        "usa_desfecho": True,
        "populacao": {
            "exercicios": [ANOS[0], ANOS[-1]],
            "empresa_anos": len(s),
            "companhias": int(s.cd_cvm.nunique()),
            "positivas": int(pop.y.sum()),
        },
        "efeitos": {
            "celulas": [
                {"alerta": a, "companhias": int(s.cd_cvm.nunique()), "efeito": dr_decis(dec, pop.alertas[a], pop.y)}
                for a in ALERTAS
            ],
            "celulas_em_outros": 0,
            "celulas_suprimidas": 0,
        },
        "efeitos_por_exercicio": efeitos_por_exercicio(pop),
        "calibracao_no_ano": calibracao_no_ano(pop, REPLICAS_NO_ANO, INTERNAS, SEMENTE),
    }
    print(f"{ID}: calibração pronta")
    resultado["desenhos"] = {
        "celulas": [
            {
                "exercicios": list(anos),
                "ultima_janela_fecha": poder.fecha_janela(anos[-1]).isoformat(),
                "companhias": int(s.cd_cvm.nunique()),
                **simula(pop, k, REPLICAS, REPLICAS_NULAS, INTERNAS, SEMENTE),
                "entre_blocos": entre_blocos(pop, k),
            }
            for k, anos in DESENHOS.items()
        ],
        "celulas_em_outros": 0,
        "celulas_suprimidas": 0,
    }
    resultado |= {
        "replicas": REPLICAS,
        "replicas_nulas": REPLICAS_NULAS,
        "replicas_no_ano": REPLICAS_NO_ANO,
        "internas": INTERNAS,
        "semente": SEMENTE,
        "execucao": {
            "commit": commit,
            "python": platform.python_version(),
            "lock_sha256": procedencia.sha256(registro.LOCK),
            "inicio": inicio,
            "fim": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
            "entradas": {
                "tabela_eua": {"sha256": origem.sha256, "origem": origem.origem},
                "intermediaria_us_exp_008": {"sha256": sha, "origem": "local"},
            },
        },
    }
    if ANTERIOR.exists():
        v1 = json.loads(ANTERIOR.read_text(encoding="utf-8"))
        resultado["conferencia_com_a_v1"] = {
            "desenhos_iguais": poder.repete(resultado["desenhos"]["celulas"], v1["desenhos"]["celulas"]),
            "calibracao_igual": poder.repete([resultado["calibracao_no_ano"]], [v1["calibracao_no_ano"]]),
            "efeitos_iguais": poder.repete(
                [resultado["efeitos"], resultado["efeitos_por_exercicio"]], [v1["efeitos"], v1["efeitos_por_exercicio"]]
            ),
        }
    destino = saida.grava(resultado, DESTINO)
    print(f"{ID}: resultado gravado em {destino.relative_to(RAIZ)}")
    return 0


# ---- o bloco gerado da seção 10 (PT e EN) ----


def conclusao(res: Mapping[str, Any]) -> int | None:
    """O menor desenho com poder de pelo menos 80% na pergunta principal (o v1 sozinho, sem Holm), ou None."""
    return next((i for i, c in enumerate(res["desenhos"]["celulas"]) if c["poder"]["v1"] >= META), None)


def _pp_sem_sinal(x: float, lang: str) -> str:
    """Um desvio em pontos percentuais, sem sinal."""
    if not math.isfinite(x):
        return "—"
    v = f"{100 * x:.2f}"
    return f"{v.replace('.', ',')} p.p." if lang == "pt" else f"{v} pp"


def _poder_c1(c1: Mapping[str, Any] | None, anos: list[int]) -> float | None:
    if c1 is None:
        return None
    cel = next((c for c in c1["desenhos"]["celulas"] if c["exercicios"] == anos), None)
    return None if cel is None else float(cel["logistica"]["poder"])


def bloco(res: Mapping[str, Any], lang: str, c1: Mapping[str, Any] | None = None) -> str:
    """O bloco da seção 10: a pergunta principal e as duas secundárias, de 1 a 5 exercícios; a C1 vem de PODER-v2."""
    from chiocca.laboratorio.eua.poder_alerta_textos import TEXTOS

    t = TEXTOS[lang]
    n = lambda x: e5._n(x, lang)  # noqa: E731
    pp = lambda x: e5._pp(x, lang)  # noqa: E731
    pc = lambda x: "—" if x is None else poder._poder(x, lang)  # noqa: E731
    tx = lambda x: poder._taxa(x, lang)  # noqa: E731
    rz = lambda x: poder._razao(x, lang) if math.isfinite(x) else "—"  # noqa: E731
    pop, ef = res["populacao"], {c["alerta"]: c["efeito"] for c in res["efeitos"]["celulas"]}
    por_ano = res["efeitos_por_exercicio"]["celulas"]
    razao = res["calibracao_no_ano"]["razao_media"]
    desenhos = res["desenhos"]["celulas"]
    k = lambda c: poder._desenho(c, lang)  # noqa: E731
    linhas = [
        INICIO,
        f"### {t['titulo']}",
        "",
        "> "
        + t["aviso"].format(
            de=pop["exercicios"][0],
            ate=pop["exercicios"][1],
            ea=n(pop["empresa_anos"]),
            c=n(pop["companhias"]),
            p=n(pop["positivas"]),
            v=res.get("versao", VERSAO),
            v1=c1.get("versao", poder.VERSAO) if c1 else poder.VERSAO,
        ),
        "",
        "- " + t["perguntas"],
        "- "
        + t["como"].format(
            r=n(res["replicas"]),
            i=n(res["internas"]),
            s=res["semente"],
            kmax=len(desenhos),
            rep=t["repete"] if poder.repetiu(res) else t["nao_repete"],
        ),
        "- "
        + t["efeitos"].format(
            v1=pp(ef["v1"]),
            d=pp(ef["d"]),
            a1=pp(min(c["v1"] for c in por_ano)),
            b1=pp(max(c["v1"] for c in por_ano)),
            a2=pp(min(c["d"] for c in por_ano)),
            b2=pp(max(c["d"] for c in por_ano)),
        ),
        "- "
        + t["calibracao"].format(
            rn=n(res["replicas_no_ano"]),
            bv=rz(razao["v1_bootstrap"]),
            bd=rz(razao["d_bootstrap"]),
            rz=n(res["replicas_nulas"]),
            z1a=tx(min(c["sem_efeito"]["v1"] for c in desenhos)),
            z1b=tx(max(c["sem_efeito"]["v1"] for c in desenhos)),
            z2a=tx(min(c["sem_efeito"]["d"] for c in desenhos)),
            z2b=tx(max(c["sem_efeito"]["d"] for c in desenhos)),
        ),
        "",
        f"| {t['desenho']} | {t['janela']} | {t['ea']} | {t['positivas']} | {t['p_v1']} | {t['p_d']} | {t['p_c1']} |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for c in desenhos:
        p = c["poder"]
        linhas.append(
            f"| {k(c)} | {poder._data(c['ultima_janela_fecha'], lang)} | {n(round(c['empresa_anos_media']))} | "
            f"{n(round(c['positivas_media']))} | {pc(p['v1'])} | {pc(p['d'])} | {pc(_poder_c1(c1, c['exercicios']))} |"
        )
    linhas += [
        "",
        "- " + t["entre_titulo"],
        "",
        f"| {t['desenho']} | {t['blocos']} | {t['v1_de_a']} | {t['v1_desvio']} | {t['v1_razao']} | {t['d_de_a']} | "
        f"{t['d_desvio']} | {t['d_razao']} |",
        "| --- | ---: | --- | ---: | ---: | --- | ---: | ---: |",
    ]
    for c in desenhos:
        b, p = c["entre_blocos"], c["poder"]
        celulas = [k(c), str(b["v1"]["blocos"])]
        for a in ALERTAS:
            celulas += [
                t["de_a"].format(a=pp(b[a]["minimo"]), b=pp(b[a]["maximo"])),
                _pp_sem_sinal(b[a]["desvio"], lang),
                rz(_divide(p[f"{a}_desvio_da_estimativa"], p[f"{a}_media_do_erro_bootstrap"])),
            ]
        linhas.append("| " + " | ".join(celulas) + " |")
    linhas += ["", "- " + t["nulo_titulo"]]
    for c in desenhos:
        p = c["poder"]
        linhas.append(
            "  - "
            + t["nulo"].format(
                k=k(c),
                j=poder._data(c["ultima_janela_fecha"], lang),
                mde=pp((Z95 + poder.Z80) * p["v1_desvio_da_estimativa"]),
                ub=pp(Z95 * p["v1_media_do_erro_bootstrap"]),
                ref=pp(ef["v1"]),
                falha=pc(1 - p["v1"]),
            )
        )
    linhas.append("  - " + t["nulo_geral"])
    cz = conclusao(res)
    if cz is not None:
        c = desenhos[cz]
        escolha = t["alcanca"].format(k=k(c), p=pc(c["poder"]["v1"]), j=poder._data(c["ultima_janela_fecha"], lang))
    else:
        c = max(desenhos, key=lambda x: x["poder"]["v1"])
        escolha = t["nao_alcanca"].format(kmax=len(desenhos), k=k(c), p=pc(c["poder"]["v1"]))
    b4, b5 = (desenhos[i]["entre_blocos"]["v1"]["blocos"] for i in (3, 4))
    c4, c5 = (
        (
            (
                next(x for x in c1["desenhos"]["celulas"] if len(x["exercicios"]) == i)["entre_blocos"]["logistica"][
                    "blocos"
                ]
            )
            if c1
            else "—"
        )
        for i in (4, 5)
    )
    linhas += [
        f"- **{t['escolha_titulo']}** {escolha}",
        "- " + t["datas"],
        "- " + t["limites"].format(b4=b4, b5=b5, c4=c4, c5=c5),
        FIM,
    ]
    return "\n".join(linhas)


def gera_documentos() -> list[Path]:
    res = json.loads(DESTINO.read_text(encoding="utf-8"))
    c1 = json.loads(poder.DESTINO.read_text(encoding="utf-8"))
    return [saida.grava_bloco(bloco(res, lang, c1), caminho, INICIO, FIM) for lang, caminho in SECOES.items()]


if __name__ == "__main__":
    if sys.argv[1:] == ["--rodar"]:
        raise SystemExit(rodar())
    if sys.argv[1:] == ["--documentos"]:
        for p in gera_documentos():
            print(p.relative_to(RAIZ))
    else:
        print(__doc__)
