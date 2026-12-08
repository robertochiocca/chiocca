"""A calibração do erro do desenho sequencial da pergunta principal (pedido de Roberto de 07/12/2026, antes do
pré-registro; seção 10 de docs/laboratorio-eua.md, só plano). Exploratório, não registrado; nenhum dado novo: usa só os
exercícios de 2011 a 2024 da tabela do cálculo único.

A pergunta: sem efeito, o PODER-SEQUENCIAL rejeitou 3,5% a 4,0% das réplicas num teste de 5%, com o erro de um
bootstrap por companhia de 100 reamostragens. O conservadorismo vem da simulação ou do teste? Aqui, o mesmo desenho
(intermediária com os 3 primeiros exercícios de cada bloco de 5 e final com os 5, O'Brien-Fleming pelo gasto de
Lan-DeMets) com 1.000 reamostragens internas em cada réplica, em 500 réplicas sem efeito e 500 com efeito. As primeiras
100 reamostragens de cada réplica refazem o erro do PODER-SEQUENCIAL nas mesmas réplicas, o que separa o ruído das 100
reamostragens do resto.

A regra do diagnóstico, escrita antes de rodar, na análise final (a que decide o fixo de 5 e quase todo o alfa do
O'Brien-Fleming): a razão entre o desvio das estimativas e a média do erro de 1.000 reamostragens, dentro de cada bloco
de exercícios, sem efeito (r0) e com efeito (r1), cada uma com o intervalo de 95% pela aproximação normal do desvio.
- r0 e r1 com o intervalo inteiro abaixo de 1: vem do teste (o erro do bootstrap é maior que a variação real, com e
  sem efeito); o poder é mostrado também com o teste calibrado (z dividido pelo desvio de z sem efeito);
- só r0 com o intervalo abaixo de 1: vem da simulação, pelo mecanismo do nulo (o desfecho sorteado de novo dentro de
  cada exercício e decil varia menos que o erro, que está calibrado com efeito);
- r0 com 1 dentro do intervalo: com 1.000 reamostragens, o teste não é conservador; os 3,5% a 4,0% vieram do ruído da
  simulação (as 100 reamostragens ou o número de réplicas);
- r0 com o intervalo inteiro acima de 1: o teste é anticonservador.

O resultado deu "anticonservador", no limite. Decisão de Roberto de 07/12/2026 (opção (a)): o rascunho do pré-registro
fixa agora a correção de escala, z dividido por 1,08 na intermediária e por 1,06 na final (os desvios de z sem efeito
desta simulação, arredondados a duas casas, sem nova estimação); o bloco mostra o poder com a correção como o do
desenho escolhido e o sem correção como comparação.

Uso: python -m chiocca.laboratorio.eua.poder_calibracao --rodar        (grava PODER-CALIBRACAO-v1.json)
     python -m chiocca.laboratorio.eua.poder_calibracao --documentos   (regera o bloco gerado da seção 10, PT e EN)
"""

from __future__ import annotations

import json
import math
import platform
import sys
from collections.abc import Mapping
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from statistics import NormalDist
from typing import Any

import numpy as np

from chiocca.base import RAIZ
from chiocca.laboratorio import procedencia, registro, reserva, saida
from chiocca.laboratorio.eua import poder
from chiocca.laboratorio.eua import poder_alerta as pa
from chiocca.laboratorio.eua import poder_sequencial as ps
from chiocca.laboratorio.eua import us_exp_005 as e5
from chiocca.laboratorio.eua import us_exp_008 as e8

ID, VERSAO = "PODER-CALIBRACAO", 1
REPLICAS_NULAS = 500
REPLICAS = 500
INTERNAS = 1000
PRIMEIRAS = ps.INTERNAS  # as 100 reamostragens do PODER-SEQUENCIAL, refeitas com as primeiras de cada réplica
SEMENTE = ps.SEMENTE
DESTINO = registro.RESULTADOS / f"{ID}-v{VERSAO}.json"
SECOES = poder.SECOES
INICIO, FIM = "<!-- poder-calibracao: inicio do bloco gerado -->", "<!-- poder-calibracao: fim do bloco gerado -->"
Z975 = NormalDist().inv_cdf(0.975)
DIAGNOSTICOS = ("teste", "nulo", "sem_conservadorismo", "anticonservador")
# A decisão de Roberto de 07/12/2026 (opção (a)): os fatores da correção de escala, fixados no rascunho do pré-registro.
DECISAO: dict[str, Any] = {"data": {"pt": "07/12/2026", "en": "2026-12-07"}, "intermediaria": 1.08, "final": 1.06}


# ---- as peças, testadas com dados sintéticos ----


def estimativas(
    ex: np.ndarray,
    alav: np.ndarray,
    alerta: np.ndarray,
    y: np.ndarray,
    inicio: np.ndarray,
    tamanho: np.ndarray,
    internas: int,
    rng: np.random.Generator,
) -> np.ndarray:
    """A DR nos decis em cada reamostragem do bootstrap por companhia que refaz os decis (o de poder_alerta)."""
    est = np.empty(internas)
    for b in range(internas):
        i = pa.indices(inicio, tamanho, rng.integers(len(inicio), size=len(inicio)))
        est[b] = pa.dr_decis(pa.decis(ex[i], alav[i]), alerta[i], y[i])
    return est


def _desvio(est: np.ndarray) -> float:
    return float(np.nanstd(est, ddof=1)) if np.isfinite(est).sum() > 1 else math.nan


def replica(
    pop: pa.Populacao,
    grupos: list[np.ndarray],
    anos3: tuple[int, ...],
    rng: np.random.Generator,
    nulo: bool,
    internas: int,
    primeiras: int,
) -> dict[str, float]:
    """Uma réplica do desenho sequencial: a final (5 exercícios) e a intermediária (os 3 primeiros), cada uma com o erro
    de todas as reamostragens e o das `primeiras`."""
    idx, inicio, tamanho = pop.amostra(grupos, rng)
    ex, alav, y = pop.ex[idx], pop.alav[idx], pop.y[idx]
    if nulo:
        y = pa.sem_efeito(ex, alav, y, rng)
    alerta = pop.alertas["v1"][idx]
    e2 = pa.dr_decis(pa.decis(ex, alav), alerta, y)
    b2 = estimativas(ex, alav, alerta, y, inicio, tamanho, internas, rng)
    linhas, ini3, tam3 = ps.subamostra(ex, inicio, tamanho, anos3)
    ex3, alav3, alerta3, y3 = ex[linhas], alav[linhas], alerta[linhas], y[linhas]
    e1 = pa.dr_decis(pa.decis(ex3, alav3), alerta3, y3)
    b1 = estimativas(ex3, alav3, alerta3, y3, ini3, tam3, internas, rng)
    return {
        "efeito1": e1,
        "efeito2": e2,
        "erro1": _desvio(b1),
        "erro2": _desvio(b2),
        "erro1_primeiras": _desvio(b1[:primeiras]),
        "erro2_primeiras": _desvio(b2[:primeiras]),
    }


def simula(
    pop: pa.Populacao, replicas: int, nulo: bool, internas: int, primeiras: int, semente: int
) -> dict[str, np.ndarray]:
    """As réplicas do desenho de 5 exercícios com a intermediária nos 3 primeiros, com o bloco sorteado de cada uma."""
    rng = np.random.default_rng(semente + (1 if nulo else 0))
    blocos = poder.blocos(ps.ANOS, ps.FINAL)
    por_bloco = [pop.grupos(b) for b in blocos]
    sorteio = rng.integers(len(blocos), size=replicas)
    linhas = [
        replica(pop, por_bloco[i], blocos[i][: ps.INTERMEDIARIA], rng, nulo, internas, primeiras) for i in sorteio
    ]
    out = {k: np.array([r[k] for r in linhas], dtype=float) for k in linhas[0]} if linhas else {}
    out["bloco"] = sorteio.astype(float)
    return out


def razao(efeito: np.ndarray, erro: np.ndarray, bloco: np.ndarray) -> dict[str, float]:
    """O desvio das estimativas dentro de cada bloco (agrupado entre os blocos) sobre a média do erro, com o intervalo
    de 95% pela aproximação normal do desvio (o desvio relativo de um desvio com g graus de liberdade é 1/√(2g))."""
    ok = np.isfinite(efeito) & np.isfinite(erro)
    e, b = efeito[ok], bloco[ok]
    blocos = np.unique(b)
    soma = float(sum(((e[b == x] - e[b == x].mean()) ** 2).sum() for x in blocos))
    gl = int(ok.sum()) - len(blocos)
    if gl < 2:
        return {"razao": math.nan, "inferior": math.nan, "superior": math.nan, "graus_de_liberdade": gl}
    r = math.sqrt(soma / gl) / float(erro[ok].mean())
    m = Z975 / math.sqrt(2 * gl)
    return {"razao": r, "inferior": r * (1 - m), "superior": r * (1 + m), "graus_de_liberdade": gl}


def diagnostico(r0: Mapping[str, float], r1: Mapping[str, float]) -> str:
    """A regra escrita antes de rodar (ver o topo do módulo)."""
    if r0["superior"] < 1:
        return "teste" if r1["superior"] < 1 else "nulo"
    if r0["inferior"] > 1:
        return "anticonservador"
    return "sem_conservadorismo"


def _z(sim: Mapping[str, np.ndarray], sufixo: str = "") -> dict[str, np.ndarray]:
    return {
        "z1": np.array([pa._divide(a, b) for a, b in zip(sim["efeito1"], sim[f"erro1{sufixo}"], strict=True)]),
        "z2": np.array([pa._divide(a, b) for a, b in zip(sim["efeito2"], sim[f"erro2{sufixo}"], strict=True)]),
    }


def _taxa(x: np.ndarray) -> dict[str, float]:
    p = float(x.mean()) if len(x) else math.nan
    return {"taxa": p, "erro_de_monte_carlo": math.sqrt(p * (1 - p) / len(x)) if len(x) else math.nan}


def rejeicoes(z: Mapping[str, np.ndarray], f: Mapping[str, float], escala: tuple[float, float] = (1.0, 1.0)) -> dict:
    """O fixo de 5 exercícios (z da final contra 1,645) e o O'Brien-Fleming (as fronteiras f), com z dividido pela
    `escala` (1 sem calibrar; o desvio de z sem efeito no teste calibrado)."""
    z1, z2 = z["z1"] / escala[0], z["z2"] / escala[1]
    ok = np.isfinite(z1) & np.isfinite(z2)
    d = ps.decisoes({"z1": z1, "z2": z2}, f)
    para = z1[ok] >= f["c1"]
    return {
        "fixo_5": _taxa(z2[ok] >= poder.Z95),
        "obrien_fleming": _taxa(para | (z2[ok] >= f["c2"])),
        "obrien_fleming_intermediaria": _taxa(para),
        "replicas_validas": d["replicas_validas"],
    }


def _momentos(z: np.ndarray) -> dict[str, float]:
    ok = np.isfinite(z)
    return {"media": float(z[ok].mean()), "desvio": float(z[ok].std(ddof=1))}


def resumo(nulas: Mapping[str, np.ndarray], com: Mapping[str, np.ndarray], t1: float) -> dict[str, Any]:
    """Os agregados das duas simulações: as taxas sem efeito com 100 e 1.000 reamostragens, as razões, o diagnóstico e o
    poder sem calibrar e calibrado (este só é lido se o diagnóstico for "teste")."""
    f = ps.fronteiras(t1, ps.ALFA, "obrien_fleming")
    z0, z0p, z1_ = _z(nulas), _z(nulas, "_primeiras"), _z(com)
    escala = (_momentos(z0["z1"])["desvio"], _momentos(z0["z2"])["desvio"])
    r0 = razao(nulas["efeito2"], nulas["erro2"], nulas["bloco"])
    r1 = razao(com["efeito2"], com["erro2"], com["bloco"])

    def media_das_razoes(sim: Mapping[str, np.ndarray], k: str) -> float:
        ok = np.isfinite(sim[f"{k}_primeiras"]) & np.isfinite(sim[k])
        return float(sim[f"{k}_primeiras"][ok].mean() / sim[k][ok].mean())

    return {
        "fronteiras_obrien_fleming": f,
        "fracao_de_informacao_planejada": t1,
        "sem_efeito": {
            "com_1000": rejeicoes(z0, f),
            "com_100": rejeicoes(z0p, f),
            "z_final": {"com_1000": _momentos(z0["z2"]), "com_100": _momentos(z0p["z2"])},
            "z_intermediaria": {"com_1000": _momentos(z0["z1"]), "com_100": _momentos(z0p["z1"])},
            "correlacao_z1_z2": float(np.corrcoef(z0["z1"], z0["z2"])[0, 1]),
            "erro_100_sobre_1000": {
                "intermediaria": media_das_razoes(nulas, "erro1"),
                "final": media_das_razoes(nulas, "erro2"),
            },
            "razao_final": r0,
            "razao_intermediaria": razao(nulas["efeito1"], nulas["erro1"], nulas["bloco"]),
        },
        "com_efeito": {
            "sem_calibrar": rejeicoes(z1_, f),
            "calibrado": rejeicoes(z1_, f, escala),
            "razao_final": r1,
            "razao_intermediaria": razao(com["efeito1"], com["erro1"], com["bloco"]),
        },
        "escala_da_calibracao": {"intermediaria": escala[0], "final": escala[1]},
        "sem_efeito_calibrado": rejeicoes(z0, f, escala),
        "diagnostico": diagnostico(r0, r1),
    }


# ---- a execução ----


def _simula(args: tuple[pa.Populacao, int, bool, int, int, int]) -> dict[str, np.ndarray]:
    return simula(*args)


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
    t1 = ps.fracao_planejada(pop)
    with ProcessPoolExecutor(max_workers=2) as ex:
        nulas, com = ex.map(
            _simula,
            [
                (pop, REPLICAS_NULAS, True, INTERNAS, PRIMEIRAS, SEMENTE),
                (pop, REPLICAS, False, INTERNAS, PRIMEIRAS, SEMENTE),
            ],
        )
    resultado: dict[str, Any] = {
        "id": ID,
        "versao": VERSAO,
        "rotulo": dict(registro.ROTULO),
        "usa_desfecho": True,
        "populacao": {
            "exercicios": [ps.ANOS[0], ps.ANOS[-1]],
            "empresa_anos": len(s),
            "companhias": int(s.cd_cvm.nunique()),
            "positivas": int(pop.y.sum()),
        },
        "anterior": _anterior(),
        **resumo(nulas, com, t1),
        "replicas": REPLICAS,
        "replicas_nulas": REPLICAS_NULAS,
        "internas": INTERNAS,
        "primeiras": PRIMEIRAS,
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


def _anterior() -> dict[str, float]:
    """As taxas sem efeito e o poder do PODER-SEQUENCIAL-v1 (100 reamostragens, 2.000 réplicas), para comparar."""
    r = json.loads(ps.DESTINO.read_text(encoding="utf-8"))
    return {
        "fixo_5_sem_efeito": r["sem_efeito"]["fixo_5"],
        "obrien_fleming_sem_efeito": r["sem_efeito"]["por_fronteira"]["obrien_fleming"]["rejeitar_no_total"],
        "fixo_5_poder": r["com_efeito"]["fixo_5"],
        "obrien_fleming_poder": r["com_efeito"]["por_fronteira"]["obrien_fleming"]["rejeitar_no_total"],
        "replicas_nulas": r["replicas_nulas"],
    }


# ---- o bloco gerado da seção 10 (PT e EN) ----


def _r(x: float, lang: str, casas: int = 3) -> str:
    s = f"{x:.{casas}f}"
    return s.replace(".", ",") if lang == "pt" else s


def _pct(x: float, lang: str) -> str:
    s = f"{100 * x:.1f}%"
    return s.replace(".", ",") if lang == "pt" else s


def _mc(x: float, lang: str) -> str:
    s = f"{100 * x:.1f}"
    return f"{s.replace('.', ',')} p.p." if lang == "pt" else f"{s} pp"


def campos(res: Mapping[str, Any], lang: str) -> dict[str, str]:
    """Os números do bloco, já escritos em PT ou EN; cada texto usa os que precisa."""
    n = lambda x: e5._n(int(x), lang)  # noqa: E731
    se, ce, an = res["sem_efeito"], res["com_efeito"], res["anterior"]
    r0, r1, ri = se["razao_final"], ce["razao_final"], se["razao_intermediaria"]
    sc, ca, s0 = ce["sem_calibrar"], ce["calibrado"], res["sem_efeito_calibrado"]
    esc = res["escala_da_calibracao"]
    mc = math.sqrt(0.05 * 0.95 / res["replicas_nulas"])
    return {
        "v": str(res["versao"]),
        "ea": n(res["populacao"]["empresa_anos"]),
        "c": n(res["populacao"]["companhias"]),
        "p": n(res["populacao"]["positivas"]),
        "rn": n(res["replicas_nulas"]),
        "r": n(res["replicas"]),
        "i": n(res["internas"]),
        "pr": n(res["primeiras"]),
        "s": str(res["semente"]),
        "b": n(len(poder.blocos(ps.ANOS, ps.FINAL))),
        "ra": n(an["replicas_nulas"]),
        "a0": _pct(an["fixo_5_sem_efeito"], lang),
        "a1": _pct(an["obrien_fleming_sem_efeito"], lang),
        "fa": _pct(an["fixo_5_poder"], lang),
        "oa": _pct(an["obrien_fleming_poder"], lang),
        "mc": _mc(mc, lang),
        "mc2": _mc(2 * mc, lang),
        "r0": _r(r0["razao"], lang),
        "l0": _r(r0["inferior"], lang),
        "u0": _r(r0["superior"], lang),
        "r1": _r(r1["razao"], lang),
        "l1": _r(r1["inferior"], lang),
        "u1": _r(r1["superior"], lang),
        "ri": _r(ri["razao"], lang),
        "q": _r(se["erro_100_sobre_1000"]["final"], lang),
        "e1": _r(esc["intermediaria"], lang),
        "e2": _r(esc["final"], lang),
        "pf": _pct(ca["fixo_5"]["taxa"], lang),
        "po": _pct(ca["obrien_fleming"]["taxa"], lang),
        "pi": _pct(ca["obrien_fleming_intermediaria"]["taxa"], lang),
        "f0": _pct(sc["fixo_5"]["taxa"], lang),
        "o0": _pct(sc["obrien_fleming"]["taxa"], lang),
        "t0": _pct(s0["fixo_5"]["taxa"], lang),
        "t1": _pct(s0["obrien_fleming"]["taxa"], lang),
        "l04": _r(r0["inferior"], lang, 4),
    }


def confere_decisao(res: Mapping[str, Any], decisao: Mapping[str, Any]) -> None:
    """Os fatores decididos são os desvios de z sem efeito do resultado, arredondados a duas casas."""
    esc = res["escala_da_calibracao"]
    if any(round(esc[k], 2) != decisao[k] for k in ("intermediaria", "final")):
        raise SystemExit(f"{ID}: os fatores decididos não são os do resultado arredondados")


def bloco(res: Mapping[str, Any], lang: str, decisao: Mapping[str, Any] | None = DECISAO) -> str:
    """O bloco da seção 10. Com a decisão, o poder com a correção de escala decidida é o do desenho escolhido e o sem
    correção fica como comparação; sem ela (a regra escrita antes), o poder calibrado só aparece se o diagnóstico for
    "teste"."""
    from chiocca.laboratorio.eua.poder_calibracao_textos import TEXTOS

    t, f = TEXTOS[lang], campos(res, lang)
    if decisao is not None:
        confere_decisao(res, decisao)
        f |= {
            "dd": decisao["data"][lang],
            "d1": _r(decisao["intermediaria"], lang, 2),
            "d2": _r(decisao["final"], lang, 2),
        }
    se = res["sem_efeito"]
    linhas = [
        INICIO,
        f"### {t['titulo'].format(**f)}",
        "",
        "> " + t["aviso"].format(**f),
        "",
        "- " + t["como"].format(**f),
        "",
        f"| {t['sem_efeito']} | {t['fixo_5']} | {t['obf']} | {t['obf_inter']} | {t['media_z']} | {t['desvio_z']} |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for k in ("com_100", "com_1000"):
        rj, zf = se[k], se["z_final"][k]
        linhas.append(
            f"| {t[k].format(**f)} | {_pct(rj['fixo_5']['taxa'], lang)} | {_pct(rj['obrien_fleming']['taxa'], lang)} | "
            f"{_pct(rj['obrien_fleming_intermediaria']['taxa'], lang)} | {_r(zf['media'], lang)} | "
            f"{_r(zf['desvio'], lang)} |"
        )
    linhas += [
        "",
        "- " + t["monte_carlo"].format(**f),
        "- " + t["razoes"].format(**f),
        "- " + t["diagnostico"][res["diagnostico"]].format(**f),
    ]
    if decisao is None:
        calibrado = t["calibrado"] if res["diagnostico"] == "teste" else t["sem_calibrar"]
        linhas += ["- " + calibrado.format(**f), "- " + t["ressalva"].format(**f)]
    else:
        linhas += ["- " + t[k].format(**f) for k in ("decisao", "escolhido", "comparacao", "ressalva_decidida")]
    return "\n".join([*linhas, FIM])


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
