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

Uso: python -m chiocca.laboratorio.eua.poder_alerta --rodar        (grava PODER-ALERTA-v1.json)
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

ID, VERSAO = "PODER-ALERTA", 1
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
    resultado = {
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
            "commit": e5._git("rev-parse", "HEAD"),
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
    destino = saida.grava(resultado, DESTINO)
    print(f"{ID}: resultado gravado em {destino.relative_to(RAIZ)}")
    return 0


# ---- o bloco gerado da seção 10 (PT e EN) ----


def conclusao(res: Mapping[str, Any]) -> dict[str, Any]:
    """O menor desenho com poder de pelo menos 80% na pergunta principal: sozinha e com a (d) pela correção de Holm."""
    d = res["desenhos"]["celulas"]
    so = next((i for i, c in enumerate(d) if c["poder"]["v1"] >= META), None)
    com_holm = next((i for i, c in enumerate(d) if c["poder"]["v1_holm"] >= META), None)
    return {"so_v1": so, "com_holm": com_holm}


def bloco(res: Mapping[str, Any], lang: str) -> str:
    from chiocca.laboratorio.eua.poder_alerta_textos import TEXTOS

    t = TEXTOS[lang]
    n = lambda x: e5._n(x, lang)  # noqa: E731
    pp = lambda x: e5._pp(x, lang)  # noqa: E731
    pc = lambda x: poder._poder(x, lang)  # noqa: E731
    tx = lambda x: poder._taxa(x, lang)  # noqa: E731
    rz = lambda x: poder._razao(x, lang)  # noqa: E731
    pop, ef = res["populacao"], {c["alerta"]: c["efeito"] for c in res["efeitos"]["celulas"]}
    por_ano = res["efeitos_por_exercicio"]["celulas"]
    razao = res["calibracao_no_ano"]["razao_media"]
    desenhos = res["desenhos"]["celulas"]
    # entre as réplicas de cada desenho: o desvio das estimativas sobre o erro médio do bootstrap
    entre = {
        a: [
            _divide(c["poder"][f"{a}_desvio_da_estimativa"], c["poder"][f"{a}_media_do_erro_bootstrap"])
            for c in desenhos
        ]
        for a in ALERTAS
    }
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
        ),
        "",
        "- " + t["perguntas"],
        "- " + t["como"].format(r=n(res["replicas"]), i=n(res["internas"]), s=res["semente"]),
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
            lv=rz(razao["v1_linearizacao"]),
            bd=rz(razao["d_bootstrap"]),
            ld=rz(razao["d_linearizacao"]),
            rz=n(res["replicas_nulas"]),
            z1a=tx(min(c["sem_efeito"]["v1"] for c in desenhos)),
            z1b=tx(max(c["sem_efeito"]["v1"] for c in desenhos)),
            zha=tx(min(c["sem_efeito"]["alguma_holm"] for c in desenhos)),
            zhb=tx(max(c["sem_efeito"]["alguma_holm"] for c in desenhos)),
            xa=rz(min(entre["v1"])),
            xb=rz(max(entre["v1"])),
            ya=rz(min(entre["d"])),
            yb=rz(max(entre["d"])),
        ),
        "",
        f"| {t['desenho']} | {t['janela']} | {t['ea']} | {t['positivas']} | {t['so_v1']} | {t['so_d']} | "
        f"{t['v1_holm']} | {t['d_holm']} | {t['alguma_holm']} |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for c in desenhos:
        p = c["poder"]
        linhas.append(
            f"| {poder._desenho(c, lang)} | {poder._data(c['ultima_janela_fecha'], lang)} | "
            f"{n(round(c['empresa_anos_media']))} | {n(round(c['positivas_media']))} | {pc(p['v1'])} | {pc(p['d'])} | "
            f"{pc(p['v1_holm'])} | {pc(p['d_holm'])} | {pc(p['alguma_holm'])} |"
        )
    cz = conclusao(res)
    if cz["so_v1"] is not None:
        c = desenhos[cz["so_v1"]]
        proposta = t["proposta"].format(
            k=poder._desenho(c, lang), p=pc(c["poder"]["v1"]), j=poder._data(c["ultima_janela_fecha"], lang)
        )
        if cz["com_holm"] is not None:
            h = desenhos[cz["com_holm"]]
            proposta += " " + t["com_holm"].format(k=poder._desenho(h, lang), p=pc(h["poder"]["v1_holm"]))
        else:
            proposta += " " + t["sem_holm"].format(p=pc(desenhos[-1]["poder"]["v1_holm"]))
        if len(c["exercicios"]) > 1:
            proposta += " " + t["intermediarias"]
    else:
        ult = desenhos[-1]["poder"]
        proposta = t["nenhum"].format(
            p=pc(ult["v1"]), ph=pc(ult["v1_holm"]), pd=pc(ult["d_holm"]), pa=pc(ult["alguma_holm"])
        )
    linhas += [
        "",
        f"- **{t['proposta_titulo']}** {proposta}",
        "- " + t["secundaria"],
        "- " + t["datas"],
        "- " + t["limites"],
        FIM,
    ]
    return "\n".join(linhas)


def gera_documentos() -> list[Path]:
    res = json.loads(DESTINO.read_text(encoding="utf-8"))
    return [saida.grava_bloco(bloco(res, lang), caminho, INICIO, FIM) for lang, caminho in SECOES.items()]


if __name__ == "__main__":
    if sys.argv[1:] == ["--rodar"]:
        raise SystemExit(rodar())
    if sys.argv[1:] == ["--documentos"]:
        for p in gera_documentos():
            print(p.relative_to(RAIZ))
    else:
        print(__doc__)
