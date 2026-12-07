"""O R2a como secundária candidata do teste confirmatório, por simulação (pedido de Roberto de 07/12/2026; seção 10 de
docs/laboratorio-eua.md, só plano; Roberto escolhe as secundárias até 26/02/2027). Exploratório, não registrado; nenhum
dado novo: usa só os exercícios de 2011 a 2024 da tabela do cálculo único e as tabelas intermediárias do US-EXP-008 (o
M-score da variante (d)) e do US-EXP-006 v2 (o R2a).

Três partes:
1. o poder do R2a sozinho, de 1 a 5 exercícios: o alerta do R2a (o decil superior dentro de exercício × setor, como no
   US-EXP-006 v2) dentro dos decis de alavancagem, pela DR dentro dos decis com o erro do bootstrap por companhia que
   refaz os decis, como a (d) no PODER-ALERTA; o alerta é o da população (fixo por empresa-ano), sem refazer as células
   em cada réplica;
2. a sobreposição sem o desfecho, de 2011 a 2024: a fração do topo de 5% do R2a, dentro de cada exercício, que também
   está no topo de 5% da C1, por exercício e no total;
3. o poder das secundárias com a correção de Holm a 5% em três famílias, {C1, R2a}, {C1, (d)} e {C1, R2a, (d)}, nas
   mesmas réplicas; a C1 pela medida (iii) do PODER v2 (o coeficiente do percentil da C1 numa logística com os decis
   de alavancagem, com o erro agrupado por linearização), refeita dentro de cada réplica.

Duas molduras, com as mesmas regras: blocos de exercícios seguidos de 2011 a 2024 (a do PODER-ALERTA e do desenho
sequencial) e de 2018 a 2024 (a do PODER v2, sem os exercícios em que as três candidatas foram escolhidas). Na final do
desenho sequencial, as secundárias são testadas com os 5 exercícios: o poder lá é o do desenho de 5 exercícios.

Uso: python -m chiocca.laboratorio.eua.poder_r2a --rodar        (grava PODER-R2A-v1.json)
     python -m chiocca.laboratorio.eua.poder_r2a --documentos   (regera o bloco gerado da seção 10, PT e EN)
"""

from __future__ import annotations

import json
import math
import platform
import sys
from collections.abc import Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from chiocca.base import RAIZ
from chiocca.laboratorio import procedencia, registro, reserva, saida
from chiocca.laboratorio.eua import poder
from chiocca.laboratorio.eua import poder_alerta as pa
from chiocca.laboratorio.eua import us_exp_005 as e5
from chiocca.laboratorio.eua import us_exp_006_v2 as v2
from chiocca.laboratorio.eua import us_exp_008 as e8
from chiocca.v2.estudo2 import secundaria

ID, VERSAO = "PODER-R2A", 1
MOLDURAS: dict[str, tuple[int, ...]] = {"2011_2024": pa.ANOS, "2018_2024": poder.ANOS_DA_MEDIDA}
DESENHOS = poder.DESENHOS
PERGUNTAS = ("c1", "r2a", "d")
FAMILIAS: dict[str, tuple[str, ...]] = {"c1_r2a": ("c1", "r2a"), "c1_d": ("c1", "d"), "c1_r2a_d": ("c1", "r2a", "d")}
REPLICAS = 2000
REPLICAS_NULAS = 1000
INTERNAS = pa.INTERNAS
SEMENTE = 20270430
PROCESSOS = 4
ALFA = 0.05
COLUNAS = list(dict.fromkeys([*e5.COLUNAS, "sic"]))
COLUNAS_C1 = [e5.SINAIS[n][1] for n in ("TATA", "DSRI", "dpo")]
DESTINO = registro.RESULTADOS / f"{ID}-v{VERSAO}.json"
SECOES = poder.SECOES
INICIO, FIM = "<!-- poder-r2a: inicio do bloco gerado -->", "<!-- poder-r2a: fim do bloco gerado -->"


# ---- as peças, testadas com dados sintéticos ----


def holm(p: Sequence[float], alfa: float = ALFA) -> list[bool]:
    """A correção de Holm para k perguntas: a j-ésima menor (j = 0, 1, ...) rejeita com alfa/(k − j), só se as
    anteriores rejeitaram; com algum p-valor ausente, nada rejeita (como poder_alerta.holm)."""
    if any(math.isnan(x) for x in p):
        return [False] * len(p)
    rejeita = [False] * len(p)
    for j, i in enumerate(sorted(range(len(p)), key=lambda i: p[i])):
        if p[i] > alfa / (len(p) - j):
            break
        rejeita[i] = True
    return rejeita


def alerta_r2a(s: pd.DataFrame, r2a: np.ndarray) -> np.ndarray:
    """O alerta do R2a do US-EXP-006 v2: o decil superior dentro de exercício × setor, entre as que têm o R2a."""
    ex, cd = s.exercicio.to_numpy(int), s.cd_cvm.to_numpy(int)
    cel = v2.celulas(ex, s.sic.map(v2.setor).to_numpy(object), cd, ~np.isnan(r2a))
    out: np.ndarray = v2.decis_na_celula(cel, r2a) == 9
    return out


def logistica_c1(
    ex: np.ndarray, alav: np.ndarray, sinais: np.ndarray, y: np.ndarray, grupo: np.ndarray
) -> tuple[float, float]:
    """A medida (iii) do PODER v2: o coeficiente do percentil da C1 (refeito dentro de cada exercício da amostra) numa
    logística com as dummies dos decis de alavancagem, e o erro agrupado por linearização (sanduíche)."""
    c1 = e8.c1(pd.DataFrame(sinais, columns=COLUNAS_C1).assign(exercicio=ex))
    x, ok = e5.matriz(pa.decis(ex, alav), [c1])
    if ok.sum() <= x.shape[1] or not 0 < y[ok].sum() < ok.sum():
        return math.nan, math.nan
    try:
        ajuste = e5.logistica(x[ok], y[ok].astype(float), grupo[ok])
    except np.linalg.LinAlgError:
        return math.nan, math.nan
    return float(ajuste["beta"][-1]), float(ajuste["erro"][-1])


class Populacao(pa.Populacao):
    """A população do PODER-ALERTA com o alerta do R2a e os três sinais da C1."""

    def __init__(self, s: pd.DataFrame) -> None:
        super().__init__(s)
        self.alertas["r2a"] = s.alerta_r2a.to_numpy(bool)
        self.sinais_c1 = s[COLUNAS_C1].to_numpy(float)


def replica(pop: Populacao, grupos: list[np.ndarray], rng: np.random.Generator, nulo: bool, internas: int) -> dict:
    """Uma réplica: as estimativas e os erros das três perguntas nas mesmas companhias sorteadas."""
    idx, inicio, tamanho = pop.amostra(grupos, rng)
    ex, alav, y = pop.ex[idx], pop.alav[idx], pop.y[idx]
    if nulo:
        y = pa.sem_efeito(ex, alav, y, rng)
    alertas = {a: pop.alertas[a][idx] for a in ("r2a", "d")}
    m = pa.medidas(ex, alav, alertas, y, inicio, tamanho, internas, rng)
    b, e = logistica_c1(ex, alav, pop.sinais_c1[idx], y, np.repeat(np.arange(len(inicio)), tamanho))
    return {
        "c1": (b, e),
        "r2a": (m["r2a"]["efeito"], m["r2a"]["erro_bootstrap"]),
        "d": (m["d"]["efeito"], m["d"]["erro_bootstrap"]),
        "empresa_anos": len(idx),
        "positivas": int(y.sum()),
    }


def _taxa(x: np.ndarray) -> float:
    return float(np.mean(x)) if len(x) else math.nan


def agrega(linhas: list[dict], nulas: list[dict]) -> dict[str, Any]:
    """O poder de cada pergunta sozinha, o de cada uma com Holm em cada família e a chance de alguma rejeitar, com e sem
    efeito; as correlações entre as estatísticas z com efeito."""

    def pv(ls: list[dict]) -> dict[str, np.ndarray]:
        return {q: np.array([pa.p_unilateral(*x[q]) for x in ls]) for q in PERGUNTAS}

    p1, p0 = pv(linhas), pv(nulas)
    z = {q: np.array([pa._divide(*x[q]) for x in linhas]) for q in PERGUNTAS}

    def familia(p: Mapping[str, np.ndarray], qs: tuple[str, ...]) -> tuple[dict[str, float], float]:
        rej = np.array([holm([float(p[q][i]) for q in qs]) for i in range(len(p[qs[0]]))], dtype=bool)
        rej = rej.reshape(len(p[qs[0]]), len(qs))
        return {q: _taxa(rej[:, j]) for j, q in enumerate(qs)}, _taxa(rej.any(axis=1))

    familias = {}
    for nome, qs in FAMILIAS.items():
        com, alguma = familia(p1, qs)
        _, alguma0 = familia(p0, qs)
        familias[nome] = {"poder": com, "alguma": alguma, "alguma_sem_efeito": alguma0}

    def corr(a: str, b: str) -> float:
        ok = np.isfinite(z[a]) & np.isfinite(z[b])
        return float(np.corrcoef(z[a][ok], z[b][ok])[0, 1]) if ok.sum() > 2 else math.nan

    return {
        "poder": {q: _taxa(p1[q] <= ALFA) for q in PERGUNTAS},
        "sem_efeito": {q: _taxa(p0[q] <= ALFA) for q in PERGUNTAS},
        "replicas_validas": {q: int(np.isfinite(p1[q]).sum()) for q in PERGUNTAS},
        "familias": familias,
        "correlacoes": {"c1_r2a": corr("c1", "r2a"), "c1_d": corr("c1", "d"), "r2a_d": corr("r2a", "d")},
        "empresa_anos_media": float(np.mean([x["empresa_anos"] for x in linhas])) if linhas else math.nan,
        "positivas_media": float(np.mean([x["positivas"] for x in linhas])) if linhas else math.nan,
    }


def simula(
    pop: Populacao, anos: tuple[int, ...], k: int, replicas: int, nulas: int, internas: int, semente: int
) -> dict:
    """Um desenho de K exercícios numa moldura: os blocos de K exercícios seguidos de `anos`, cada réplica com um bloco
    ao acaso e as companhias do bloco sorteadas com reposição."""
    rng = np.random.default_rng(semente)
    por_bloco = [pop.grupos(b) for b in poder.blocos(anos, k)]
    com = [replica(pop, por_bloco[rng.integers(len(por_bloco))], rng, False, internas) for _ in range(replicas)]
    sem = [replica(pop, por_bloco[rng.integers(len(por_bloco))], rng, True, internas) for _ in range(nulas)]
    return agrega(com, sem)


def sobreposicao(s: pd.DataFrame, r2a: np.ndarray, c1: np.ndarray) -> dict[str, Any]:
    """Sem o desfecho: dentro de cada exercício, a fração do topo de 5% do R2a (o maior primeiro, sem valor no fim) que
    também está no topo de 5% da C1, com k = ⌈0,05 × n⌉ e o desempate das funções congeladas; e o total."""
    celulas, nos_dois, topo = [], 0, 0
    for ano in sorted(s.exercicio.unique()):
        i = np.flatnonzero(s.exercicio.to_numpy() == ano)
        sub = s.iloc[i]
        k = secundaria.topo(e5.DECIDE, len(i))
        a = e5.posicoes(r2a[i], sub) < k
        b = e5.posicoes(c1[i], sub) < k
        celulas.append(
            {
                "exercicio": int(ano),
                "companhias": int(sub.cd_cvm[a].nunique()),
                "topo": int(k),
                "fracao": float((a & b).sum() / k),
            }
        )
        nos_dois, topo = nos_dois + int((a & b).sum()), topo + int(k)
    return {"celulas": celulas, "celulas_em_outros": 0, "celulas_suprimidas": 0, "total": nos_dois / topo}


def efeitos(pop: Populacao, s: pd.DataFrame, anos: tuple[int, ...]) -> dict[str, Any]:
    """As três medidas na população da moldura (o efeito verdadeiro das réplicas com efeito)."""
    i = np.flatnonzero(np.isin(pop.ex, anos))
    dec = pa.decis(pop.ex[i], pop.alav[i])
    b, e = logistica_c1(pop.ex[i], pop.alav[i], pop.sinais_c1[i], pop.y[i], pop.cd[i])
    return {
        "companhias": int(len(set(pop.cd[i].tolist()))),
        "empresa_anos": int(len(i)),
        "positivas": int(pop.y[i].sum()),
        "r2a": pa.dr_decis(dec, pop.alertas["r2a"][i], pop.y[i]),
        "d": pa.dr_decis(dec, pop.alertas["d"][i], pop.y[i]),
        "c1": b,
        "c1_erro": e,
    }


# ---- a execução ----


def populacao(t: pd.DataFrame, inter8: pd.DataFrame, inter6: pd.DataFrame) -> pd.DataFrame:
    """O universo do US-EXP-005 com o M-score da (d) (casado como no US-EXP-006 v2) e o R2a da tabela intermediária
    do US-EXP-006 v2 (pela linha da tabela de origem), com o alerta do R2a."""
    s = e8.no_universo(t.assign(m_d=v2.m_da_variante_d(t, inter8)))
    valores = inter6.set_index("linha")
    linhas = s.linha.to_numpy()
    if not np.isin(linhas, valores.index.to_numpy()).all() or not (
        (valores.loc[linhas, "cik"].to_numpy(np.int64) == s.cd_cvm.to_numpy(np.int64)).all()
        and (valores.loc[linhas, "exercicio"].to_numpy(np.int64) == s.exercicio.to_numpy(np.int64)).all()
    ):
        raise SystemExit(f"{ID}: a tabela intermediária do US-EXP-006 v2 não casa com o universo")
    r2a = v2.no_universo(valores, s, "R2a")
    return s.assign(r2a=r2a, alerta_r2a=alerta_r2a(s, r2a))


def confere(
    pop: Populacao, s: pd.DataFrame, ef: Mapping[str, Mapping[str, Any]], registrados: Mapping[str, Any]
) -> list[str]:
    """O v1 e a (d) iguais aos registrados (poder_alerta.confere_efeitos), a DR do alerta do R2a de 2011 a 2024 igual à
    da parte A do US-EXP-006 v2 e o coeficiente da C1 de 2018 a 2024 igual ao do PODER v2."""
    out = pa.confere_efeitos(pop, registrados["r5"], registrados["r8"], s)
    a = {c["regra"]: c for c in registrados["r6"]["parte_a"]["alavancagem"]["celulas"]}
    if not math.isclose(ef["2011_2024"]["r2a"], a["R2a"]["dr_decis"], abs_tol=1e-12):
        out.append("a DR do alerta do R2a difere da do US-EXP-006 v2")
    c1 = next(c for c in registrados["poder"]["efeitos"]["celulas"] if c["medida"] == "logistica")
    if not math.isclose(ef["2018_2024"]["c1"], c1["efeito"], abs_tol=1e-9):
        out.append("o coeficiente da C1 difere do PODER v2")
    return out


def _simula(args: tuple[Populacao, tuple[int, ...], int, int, int, int, int]) -> dict:
    return simula(*args)


def rodar() -> int:
    inicio = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    if (commit := poder.arvore_limpa()) is None:
        print(f"{ID}: há mudança local; nada é simulado")
        return 1
    origem = procedencia.arquivo("tabela_eua")
    t = reserva.le_tabela(COLUNAS, usa_desfecho=True, caminho=origem.caminho)
    inter8, sha8 = reserva.le_intermediario(e8.INTERMEDIARIA)
    inter6, sha6 = reserva.le_intermediario(v2.INTERMEDIARIA)
    s = populacao(t, inter8, inter6)
    pop = Populacao(s)
    ler = lambda nome: json.loads((registro.RESULTADOS / f"{nome}.json").read_text(encoding="utf-8"))  # noqa: E731
    registrados = {
        "r5": json.loads(e8.RESULTADO_005.read_text(encoding="utf-8")),
        "r8": ler(f"{e8.ID}-v{e8.VERSAO}"),
        "r6": ler(f"{v2.ID}-v{v2.VERSAO}"),
        "poder": ler(f"{poder.ID}-v{poder.VERSAO}"),
    }
    ef = {m: efeitos(pop, s, anos) for m, anos in MOLDURAS.items()}
    if problemas := confere(pop, s, ef, registrados):
        print(f"{ID}: {problemas}; nada é simulado")
        return 1
    print(f"{ID}: universo, DR registradas e coeficiente da C1 conferidos ({len(s)} empresa-anos)")
    trabalhos = [
        (m, k, (pop, anos, k, REPLICAS, REPLICAS_NULAS, INTERNAS, SEMENTE + 100 * j + k))
        for j, (m, anos) in enumerate(MOLDURAS.items())
        for k in DESENHOS
    ]
    with ProcessPoolExecutor(max_workers=PROCESSOS) as ex:
        feitos = list(ex.map(_simula, [a for _, _, a in trabalhos]))
    desenhos = [
        {
            "moldura": m,
            "exercicios": list(DESENHOS[k]),
            "companhias": ef[m]["companhias"],
            "janela_fecha": poder.fecha_janela(DESENHOS[k][-1]).isoformat(),
            **r,
        }
        for (m, k, _), r in zip(trabalhos, feitos, strict=True)
    ]
    resultado: dict[str, Any] = {
        "id": ID,
        "versao": VERSAO,
        "rotulo": dict(registro.ROTULO),
        "usa_desfecho": True,
        "populacao": {
            "exercicios": [pa.ANOS[0], pa.ANOS[-1]],
            "empresa_anos": len(s),
            "companhias": int(s.cd_cvm.nunique()),
            "positivas": int(pop.y.sum()),
            "com_r2a": int((~np.isnan(s.r2a.to_numpy(float))).sum()),
            "alerta_r2a": int(pop.alertas["r2a"].sum()),
        },
        "efeitos": {
            "celulas": [{"moldura": m, **e} for m, e in ef.items()],
            "celulas_em_outros": 0,
            "celulas_suprimidas": 0,
        },
        "sobreposicao": sobreposicao(s, s.r2a.to_numpy(float), e8.c1(s)),
        "desenhos": {"celulas": desenhos, "celulas_em_outros": 0, "celulas_suprimidas": 0},
        "replicas": REPLICAS,
        "replicas_nulas": REPLICAS_NULAS,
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
                "intermediaria_us_exp_008": {"sha256": sha8, "origem": "local"},
                "intermediaria_us_exp_006_v2": {"sha256": sha6, "origem": "local"},
            },
        },
    }
    destino = saida.grava(resultado, DESTINO)
    print(f"{ID}: resultado gravado em {destino.relative_to(RAIZ)}")
    return 0


# ---- o bloco gerado da seção 10 (PT e EN) ----


def _fr(x: float) -> str:
    return f"{round(100 * x)}%"


def bloco(res: Mapping[str, Any], lang: str) -> str:
    from chiocca.laboratorio.eua.poder_r2a_textos import TEXTOS

    t = TEXTOS[lang]
    n = lambda x: e5._n(int(x), lang)  # noqa: E731
    pp = lambda x: e5._pp(x, lang)  # noqa: E731
    pc = lambda x: poder._poder(x, lang)  # noqa: E731
    tx = lambda x: poder._taxa(x, lang)  # noqa: E731
    ef = {c["moldura"]: c for c in res["efeitos"]["celulas"]}
    des = {(c["moldura"], len(c["exercicios"])): c for c in res["desenhos"]["celulas"]}
    sob = res["sobreposicao"]
    fr = [c["fracao"] for c in sob["celulas"]]
    pop = res["populacao"]
    f = {
        "v": res["versao"],
        "ea": n(pop["empresa_anos"]),
        "c": n(pop["companhias"]),
        "p": n(pop["positivas"]),
        "cr": n(pop["com_r2a"]),
        "ar": n(pop["alerta_r2a"]),
        "r": n(res["replicas"]),
        "rn": n(res["replicas_nulas"]),
        "i": n(res["internas"]),
        "s": res["semente"],
        "ra": pp(ef["2011_2024"]["r2a"]),
        "rb": pp(ef["2018_2024"]["r2a"]),
        "da": pp(ef["2011_2024"]["d"]),
        "db": pp(ef["2018_2024"]["d"]),
        "ca": poder._coef(ef["2011_2024"]["c1"], lang),
        "cb": poder._coef(ef["2018_2024"]["c1"], lang),
        "st": _fr(sob["total"]),
        "smin": _fr(min(fr)),
        "smax": _fr(max(fr)),
    }
    linhas = [
        INICIO,
        f"### {t['titulo']}",
        "",
        "> " + t["aviso"].format(**f),
        "",
        "- " + t["pergunta"].format(**f),
        "- " + t["como"].format(**f),
        "- " + t["efeitos"].format(**f),
        "- " + t["sobreposicao"].format(**f),
        "",
        f"| {t['desenho']} | {t['fecha']} | "
        + " | ".join(t[f"col_{q}_{m}"] for m in MOLDURAS for q in PERGUNTAS)
        + " |",
        "| --- | --- | " + " | ".join("---:" for _ in range(len(MOLDURAS) * len(PERGUNTAS))) + " |",
    ]
    for k in DESENHOS:
        c = des[("2011_2024", k)]
        celulas = [pc(des[(m, k)]["poder"][q]) for m in MOLDURAS for q in PERGUNTAS]
        linhas.append(f"| {poder._desenho(c, lang)} | {poder._data(c['janela_fecha'], lang)} | {' | '.join(celulas)} |")
    sem = {q: [des[(m, k)]["sem_efeito"][q] for m in MOLDURAS for k in DESENHOS] for q in PERGUNTAS}
    linhas += [
        "",
        "- " + t["sem_efeito"].format(**{f"{q}{j}": tx(g(v)) for q, v in sem.items() for j, g in ((0, min), (1, max))}),
        "",
        f"| {t['familia']} | {t['moldura']} | {t['h_c1']} | {t['h_r2a']} | {t['h_d']} | {t['alguma']} | "
        f"{t['alguma0']} |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    final = max(DESENHOS)
    for nome in FAMILIAS:
        for m in MOLDURAS:
            fa = des[(m, final)]["familias"][nome]
            cel = [pc(fa["poder"][q]) if q in fa["poder"] else "—" for q in PERGUNTAS]
            linhas.append(
                f"| {t[f'fam_{nome}']} | {t[f'mol_{m}']} | {' | '.join(cel)} | {pc(fa['alguma'])} | "
                f"{tx(fa['alguma_sem_efeito'])} |"
            )
    co = des[("2011_2024", final)]["correlacoes"]
    linhas += [
        "",
        "- " + t["correlacoes"].format(a=_r(co["c1_r2a"], lang), b=_r(co["c1_d"], lang), c=_r(co["r2a_d"], lang)),
        "- " + t["final"],
        "- " + t["ressalva"],
        "- " + t["escolha"],
        FIM,
    ]
    return "\n".join(linhas)


def _r(x: float, lang: str) -> str:
    s = f"{x:.2f}"
    return s.replace(".", ",") if lang == "pt" else s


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
