"""O desenho sequencial em grupo da pergunta principal do teste confirmatório, por simulação (decisão de Roberto de
01/12/2026; seção 10 de docs/laboratorio-eua.md, só plano). Exploratório, não registrado; nenhum dado novo: usa só os
exercícios de 2011 a 2024 da tabela do cálculo único.

A pergunta principal: o alerta do v1 (congelado) se liga às republicações dentro dos decis de alavancagem? A medida é a
DR dentro dos decis, com o erro calibrado do PODER-ALERTA (o bootstrap por companhia que refaz os decis). Duas análises:
a intermediária com 3 exercícios (2025 a 2027, depois de a janela de 2027 fechar) e a final com 5 (2025 a 2029). O teste
é unilateral de 5%, com as fronteiras de O'Brien-Fleming pelo gasto de alfa de Lan-DeMets; as de Pocock (também pelo
gasto de Lan-DeMets) vão ao lado, para comparar. Só se para por eficácia (nenhuma fronteira de futilidade). As
perguntas secundárias (a C1 e a variante (d)) só são testadas na análise final; na intermediária, só descrevem. As
leituras anuais continuam só descritivas.

A simulação: cada réplica escolhe ao acaso um bloco de 5 exercícios seguidos de 2011 a 2024 e sorteia, com reposição, as
companhias do bloco, cada uma com todas as suas empresa-anos nele; a análise intermediária usa as empresa-anos das
mesmas companhias sorteadas nos 3 primeiros exercícios do bloco, a final, as dos 5. Sem efeito, o desfecho é sorteado
de novo dentro de cada exercício e decil de alavancagem, e as duas análises usam o mesmo sorteio. A fração de
informação planejada é a média, entre os blocos, das empresa-anos dos 3 primeiros exercícios sobre as dos 5.

Uso: python -m chiocca.laboratorio.eua.poder_sequencial --rodar        (grava PODER-SEQUENCIAL-v1.json)
     python -m chiocca.laboratorio.eua.poder_sequencial --documentos   (regera o bloco gerado da seção 10, PT e EN)
"""

from __future__ import annotations

import json
import math
import platform
import sys
from collections.abc import Mapping
from datetime import datetime, timezone
from pathlib import Path
from statistics import NormalDist
from typing import Any

import numpy as np

from chiocca.base import RAIZ
from chiocca.laboratorio import procedencia, registro, reserva, saida
from chiocca.laboratorio.eua import poder
from chiocca.laboratorio.eua import poder_alerta as pa
from chiocca.laboratorio.eua import us_exp_005 as e5
from chiocca.laboratorio.eua import us_exp_008 as e8

ID, VERSAO = "PODER-SEQUENCIAL", 1
ANOS = pa.ANOS
INTERMEDIARIA, FINAL = 3, 5
DESENHO = {"intermediaria": tuple(range(2025, 2025 + INTERMEDIARIA)), "final": tuple(range(2025, 2025 + FINAL))}
ALFA = 0.05
TIPOS = ("obrien_fleming", "pocock")
REPLICAS = 2000
REPLICAS_NULAS = 2000
INTERNAS = pa.INTERNAS
SEMENTE = 20270430
DESTINO = registro.RESULTADOS / f"{ID}-v{VERSAO}.json"
SECOES = poder.SECOES
INICIO, FIM = "<!-- poder-sequencial: inicio do bloco gerado -->", "<!-- poder-sequencial: fim do bloco gerado -->"
N = NormalDist()


# ---- as fronteiras pelo gasto de alfa de Lan-DeMets (unilateral) ----


def gasto(t: float, alfa: float, tipo: str) -> float:
    """O alfa gasto até a fração de informação t: O'Brien-Fleming, 2 − 2Φ(z(1 − α/2)/√t); Pocock, α·ln(1 + (e − 1)t)."""
    if tipo == "obrien_fleming":
        return 2 - 2 * N.cdf(N.inv_cdf(1 - alfa / 2) / math.sqrt(t))
    if tipo == "pocock":
        return alfa * math.log(1 + (math.e - 1) * t)
    raise ValueError(tipo)


def continua_e_rejeita(c1: float, c2: float, rho: float, pontos: int = 40001) -> float:
    """P(Z1 < c1 e Z2 ≥ c2) para (Z1, Z2) normal padrão bivariada com correlação rho, por integração numérica."""
    z = np.linspace(-10.0, c1, pontos)
    phi = np.exp(-(z**2) / 2) / math.sqrt(2 * math.pi)
    x = (c2 - rho * z) / math.sqrt(1 - rho**2)
    cauda = 0.5 * np.array([math.erfc(v / math.sqrt(2)) for v in x])
    f = phi * cauda
    return float(np.sum((f[1:] + f[:-1]) / 2 * np.diff(z)))


def fronteiras(t1: float, alfa: float, tipo: str) -> dict[str, float]:
    """As fronteiras das duas análises: c1 gasta o alfa até t1; c2 gasta o resto, dado que a primeira não parou, com a
    correlação √t1 entre as duas estatísticas (a distribuição canônica)."""
    a1 = gasto(t1, alfa, tipo)
    c1 = N.inv_cdf(1 - a1)
    rho = math.sqrt(t1)
    lo, hi = 0.0, 8.0
    for _ in range(80):
        meio = (lo + hi) / 2
        lo, hi = (meio, hi) if continua_e_rejeita(c1, meio, rho) > alfa - a1 else (lo, meio)
    c2 = (lo + hi) / 2
    return {"gasto_intermediaria": a1, "c1": c1, "c2": c2, "p_nominal_1": 1 - N.cdf(c1), "p_nominal_2": 1 - N.cdf(c2)}


# ---- a simulação ----


def subamostra(
    ex: np.ndarray, inicio: np.ndarray, tamanho: np.ndarray, anos: tuple[int, ...]
) -> tuple[np.ndarray, ...]:
    """As linhas de uma amostra de companhias que caem nos exercícios `anos`, com o início e o tamanho de cada companhia
    na subamostra (as companhias sem nenhuma linha neles saem)."""
    dentro = np.isin(ex, anos)
    linhas = np.flatnonzero(dentro)
    conta = np.add.reduceat(dentro.astype(np.int64), inicio) if len(inicio) else np.array([], dtype=np.int64)
    tam = conta[conta > 0]
    ini = np.concatenate([[0], np.cumsum(tam)[:-1]]) if len(tam) else np.array([], dtype=np.int64)
    return linhas, ini, tam


def replica(
    pop: pa.Populacao,
    grupos: list[np.ndarray],
    anos3: tuple[int, ...],
    rng: np.random.Generator,
    nulo: bool,
    internas: int,
) -> dict[str, float]:
    """Uma réplica: as companhias sorteadas uma vez; a estatística z da análise final (5 exercícios) e da intermediária
    (os 3 primeiros), cada uma com o seu bootstrap por companhia."""
    idx, inicio, tamanho = pop.amostra(grupos, rng)
    ex, alav, y = pop.ex[idx], pop.alav[idx], pop.y[idx]
    if nulo:
        y = pa.sem_efeito(ex, alav, y, rng)
    alerta = pop.alertas["v1"][idx]
    m5 = pa.medidas(ex, alav, {"v1": alerta}, y, inicio, tamanho, internas, rng)["v1"]
    linhas, ini3, tam3 = subamostra(ex, inicio, tamanho, anos3)
    m3 = pa.medidas(ex[linhas], alav[linhas], {"v1": alerta[linhas]}, y[linhas], ini3, tam3, internas, rng)["v1"]
    return {
        "z1": pa._divide(m3["efeito"], m3["erro_bootstrap"]),
        "z2": pa._divide(m5["efeito"], m5["erro_bootstrap"]),
        "efeito1": m3["efeito"],
        "efeito2": m5["efeito"],
        "erro1": m3["erro_bootstrap"],
        "erro2": m5["erro_bootstrap"],
        "empresa_anos1": float(len(linhas)),
        "empresa_anos2": float(len(idx)),
    }


def simula(pop: pa.Populacao, replicas: int, nulo: bool, internas: int, semente: int) -> dict[str, np.ndarray]:
    """As réplicas de um desenho de 5 exercícios com a intermediária nos 3 primeiros, com ou sem efeito."""
    rng = np.random.default_rng(semente + (1 if nulo else 0))
    blocos = poder.blocos(ANOS, FINAL)
    por_bloco = [pop.grupos(b) for b in blocos]
    sorteio = rng.integers(len(blocos), size=replicas)
    linhas = [replica(pop, por_bloco[i], blocos[i][:INTERMEDIARIA], rng, nulo, internas) for i in sorteio]
    return {k: np.array([r[k] for r in linhas], dtype=float) for k in linhas[0]} if linhas else {}


def decisoes(sim: Mapping[str, np.ndarray], f: Mapping[str, float]) -> dict[str, float]:
    """Com as fronteiras f: a chance de parar na intermediária, a de rejeitar só na final e a total."""
    ok = np.isfinite(sim["z1"]) & np.isfinite(sim["z2"])
    z1, z2 = sim["z1"][ok], sim["z2"][ok]
    para = z1 >= f["c1"]
    final = ~para & (z2 >= f["c2"])
    return {
        "parar_na_intermediaria": float(para.mean()),
        "rejeitar_na_final": float(final.mean()),
        "rejeitar_no_total": float((para | final).mean()),
        "exercicios_esperados": float(INTERMEDIARIA * para.mean() + FINAL * (1 - para.mean())),
        "replicas_validas": int(ok.sum()),
    }


def fracao_planejada(pop: pa.Populacao) -> float:
    """A média, entre os blocos de 5 exercícios de 2011 a 2024, das empresa-anos dos 3 primeiros sobre as dos 5."""
    fr = [np.isin(pop.ex, b[:INTERMEDIARIA]).sum() / np.isin(pop.ex, b).sum() for b in poder.blocos(ANOS, FINAL)]
    return float(np.mean(fr))


def resumo(sim: Mapping[str, np.ndarray], fr: Mapping[str, Mapping[str, float]]) -> dict[str, Any]:
    ok = np.isfinite(sim["z1"]) & np.isfinite(sim["z2"])
    return {
        "por_fronteira": {tipo: decisoes(sim, fr[tipo]) for tipo in TIPOS},
        "fixo_3": float((sim["z1"][ok] >= poder.Z95).mean()),
        "fixo_5": float((sim["z2"][ok] >= poder.Z95).mean()),
        "correlacao_z1_z2": float(np.corrcoef(sim["z1"][ok], sim["z2"][ok])[0, 1]),
        "fracao_pela_variancia": float(np.mean(sim["erro2"][ok] ** 2) / np.mean(sim["erro1"][ok] ** 2)),
        "empresa_anos_media": {
            "intermediaria": float(sim["empresa_anos1"].mean()),
            "final": float(sim["empresa_anos2"].mean()),
        },
    }


# ---- a execução ----


def efeito_de_referencia() -> float:
    """A DR dentro dos decis do alerta do v1 em 2011 a 2024, a do PODER-ALERTA-v2 (a mesma do US-EXP-005)."""
    alerta = json.loads(pa.DESTINO.read_text(encoding="utf-8"))
    return float(next(c["efeito"] for c in alerta["efeitos"]["celulas"] if c["alerta"] == "v1"))


def rodar() -> int:
    inicio = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    if (commit := poder.arvore_limpa()) is None:
        print(f"{ID}: há mudança local; nada é simulado")
        return 1
    origem = procedencia.arquivo("tabela_eua")
    t = reserva.le_tabela(pa.COLUNAS, usa_desfecho=True, caminho=origem.caminho)
    inter, sha = reserva.le_intermediario(e8.INTERMEDIARIA)
    s = pa.populacao(t, inter)
    pop = pa.Populacao(s)
    r5 = json.loads(e8.RESULTADO_005.read_text(encoding="utf-8"))
    r8 = json.loads((registro.RESULTADOS / f"{e8.ID}-v{e8.VERSAO}.json").read_text(encoding="utf-8"))
    if problemas := pa.confere_efeitos(pop, r5, r8, s):
        print(f"{ID}: {problemas}; nada é simulado")
        return 1
    print(f"{ID}: universo e DR registradas conferidos ({len(s)} empresa-anos)")
    t1 = fracao_planejada(pop)
    fr = {tipo: fronteiras(t1, ALFA, tipo) for tipo in TIPOS}
    com_efeito = simula(pop, REPLICAS, False, INTERNAS, SEMENTE)
    print(f"{ID}: réplicas com efeito prontas")
    sem = simula(pop, REPLICAS_NULAS, True, INTERNAS, SEMENTE)
    blocos5 = poder.blocos(ANOS, FINAL)
    efeito_dos_blocos = []
    for b in blocos5:
        i = np.flatnonzero(np.isin(pop.ex, b[:INTERMEDIARIA]))
        j = np.flatnonzero(np.isin(pop.ex, b))
        efeito_dos_blocos.append(
            (
                pa.dr_decis(pa.decis(pop.ex[i], pop.alav[i]), pop.alertas["v1"][i], pop.y[i]),
                pa.dr_decis(pa.decis(pop.ex[j], pop.alav[j]), pop.alertas["v1"][j], pop.y[j]),
            )
        )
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
        "desenho": {
            "intermediaria": list(DESENHO["intermediaria"]),
            "final": list(DESENHO["final"]),
            "janela_intermediaria_fecha": poder.fecha_janela(DESENHO["intermediaria"][-1]).isoformat(),
            "janela_final_fecha": poder.fecha_janela(DESENHO["final"][-1]).isoformat(),
            "alfa_unilateral": ALFA,
            "so_eficacia": True,
        },
        "fracao_de_informacao_planejada": t1,
        "fronteiras": fr,
        "efeito_de_referencia": efeito_de_referencia(),
        "blocos": {
            "quantos": len(blocos5),
            "primeiro": list(blocos5[0]),
            "ultimo": list(blocos5[-1]),
            "efeito_intermediaria": poder.resumo_dos_blocos([a for a, _ in efeito_dos_blocos]),
            "efeito_final": poder.resumo_dos_blocos([b for _, b in efeito_dos_blocos]),
        },
        "com_efeito": resumo(com_efeito, fr),
        "sem_efeito": resumo(sem, fr),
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
                "intermediaria_us_exp_008": {"sha256": sha, "origem": "local"},
            },
        },
    }
    destino = saida.grava(resultado, DESTINO)
    print(f"{ID}: resultado gravado em {destino.relative_to(RAIZ)}")
    return 0


# ---- o bloco gerado da seção 10 (PT e EN) ----


def _z(x: float, lang: str) -> str:
    s = f"{x:.3f}"
    return s.replace(".", ",") if lang == "pt" else s


def _p(x: float, lang: str) -> str:
    s = f"{100 * x:.2f}%"
    return s.replace(".", ",") if lang == "pt" else s


def bloco(res: Mapping[str, Any], lang: str, alerta: Mapping[str, Any] | None = None) -> str:
    """O bloco da seção 10; com o PODER-ALERTA-v2 (`alerta`), o poder das secundárias na análise final."""
    from chiocca.laboratorio.eua.poder_sequencial_textos import TEXTOS

    t = TEXTOS[lang]
    n = lambda x: e5._n(int(x), lang)  # noqa: E731
    pp = lambda x: e5._pp(x, lang)  # noqa: E731
    pc = lambda x: poder._poder(x, lang)  # noqa: E731
    tx = lambda x: poder._taxa(x, lang)  # noqa: E731
    d, fr, ce, se = res["desenho"], res["fronteiras"], res["com_efeito"], res["sem_efeito"]
    bl = res["blocos"]
    linhas = [
        INICIO,
        f"### {t['titulo']}",
        "",
        "> "
        + t["aviso"].format(
            v=res["versao"],
            ea=n(res["populacao"]["empresa_anos"]),
            c=n(res["populacao"]["companhias"]),
            p=n(res["populacao"]["positivas"]),
        ),
        "",
        "- "
        + t["desenho"].format(
            j1=poder._data(d["janela_intermediaria_fecha"], lang),
            j2=poder._data(d["janela_final_fecha"], lang),
            t1=_z(res["fracao_de_informacao_planejada"], lang),
            tv=_z(ce["fracao_pela_variancia"], lang),
        ),
        "- "
        + t["como"].format(
            r=n(res["replicas"]), rn=n(res["replicas_nulas"]), i=n(res["internas"]), s=res["semente"], b=bl["quantos"]
        ),
        "",
        f"| {t['fronteira']} | {t['gasto']} | {t['c1']} | {t['p1']} | {t['c2']} | {t['p2']} |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for tipo in TIPOS:
        f = fr[tipo]
        linhas.append(
            f"| {t[tipo]} | {_p(f['gasto_intermediaria'], lang)} | {_z(f['c1'], lang)} | "
            f"{_p(f['p_nominal_1'], lang)} | {_z(f['c2'], lang)} | {_p(f['p_nominal_2'], lang)} |"
        )
    linhas += [
        "",
        f"| {t['fronteira']} | {t['poder_total']} | {t['parar']} | {t['so_final']} | {t['esperados']} | "
        f"{t['erro_total']} | {t['erro_inter']} |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for tipo in TIPOS:
        a, b = ce["por_fronteira"][tipo], se["por_fronteira"][tipo]
        linhas.append(
            f"| {t[tipo]} | {pc(a['rejeitar_no_total'])} | {pc(a['parar_na_intermediaria'])} | "
            f"{pc(a['rejeitar_na_final'])} | {_z(a['exercicios_esperados'], lang)} | {tx(b['rejeitar_no_total'])} | "
            f"{tx(b['parar_na_intermediaria'])} |"
        )
    linhas.append(
        f"| {t['fixo_5']} | {pc(ce['fixo_5'])} | — | {pc(ce['fixo_5'])} | {_z(float(FINAL), lang)} | "
        f"{tx(se['fixo_5'])} | — |"
    )
    sec, tres = "", ""
    if alerta is not None:
        cinco = next(c for c in alerta["desenhos"]["celulas"] if len(c["exercicios"]) == FINAL)
        sec = t["secundarias_numeros"].format(pd=pc(cinco["poder"]["d"]))
        fixo3 = next(c for c in alerta["desenhos"]["celulas"] if len(c["exercicios"]) == INTERMEDIARIA)
        tres = t["tres"].format(
            p3=pc(fixo3["poder"]["v1"]),
            a=f"{bl['primeiro'][0]}–{bl['primeiro'][INTERMEDIARIA - 1]}",
            b=f"{bl['ultimo'][0]}–{bl['ultimo'][INTERMEDIARIA - 1]}",
        )
    linhas += [
        "",
        "- "
        + t["leitura"].format(
            ref=pp(res["efeito_de_referencia"]),
            po=pc(ce["por_fronteira"]["obrien_fleming"]["rejeitar_no_total"]),
            pi=pc(ce["por_fronteira"]["obrien_fleming"]["parar_na_intermediaria"]),
            pq=pc(ce["por_fronteira"]["pocock"]["rejeitar_no_total"]),
            qi=pc(ce["por_fronteira"]["pocock"]["parar_na_intermediaria"]),
            f5=pc(ce["fixo_5"]),
            f3=pc(ce["fixo_3"]),
            tres=tres,
        ),
        "- "
        + t["correlacao"].format(
            r0=_z(se["correlacao_z1_z2"], lang),
            r1=_z(ce["correlacao_z1_z2"], lang),
            rc=_z(math.sqrt(res["fracao_de_informacao_planejada"]), lang),
        ),
        "- " + t["secundarias"] + sec,
        "- " + t["leituras"],
        "- "
        + t["blocos"].format(
            b=bl["quantos"],
            p=f"{bl['primeiro'][0]}–{bl['primeiro'][-1]}",
            u=f"{bl['ultimo'][0]}–{bl['ultimo'][-1]}",
            a1=pp(bl["efeito_intermediaria"]["minimo"]),
            b1=pp(bl["efeito_intermediaria"]["maximo"]),
            a2=pp(bl["efeito_final"]["minimo"]),
            b2=pp(bl["efeito_final"]["maximo"]),
        ),
        "- " + t["escolha"],
        FIM,
    ]
    return "\n".join(linhas)


def gera_documentos() -> list[Path]:
    res = json.loads(DESTINO.read_text(encoding="utf-8"))
    alerta = json.loads(pa.DESTINO.read_text(encoding="utf-8"))
    return [saida.grava_bloco(bloco(res, lang, alerta), caminho, INICIO, FIM) for lang, caminho in SECOES.items()]


if __name__ == "__main__":
    if sys.argv[1:] == ["--rodar"]:
        raise SystemExit(rodar())
    if sys.argv[1:] == ["--documentos"]:
        for p in gera_documentos():
            print(p.relative_to(RAIZ))
    else:
        print(__doc__)
