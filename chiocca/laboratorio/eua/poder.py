"""O poder do teste confirmatório nos dados reservados, por simulação (pedido de Roberto de 30/11/2026: só plano, antes
de 26/02/2027). Exploratório, não registrado; nenhum dado novo: usa só a medida de 2018 a 2024 do US-EXP-005.

O que simula: um teste confirmatório da candidata C1 (o maior percentil, dentro do exercício, entre o TATA, o DSRI e o
salto do DPO) contra a alavancagem em 1, 2 ou 3 exercícios novos (2025; 2025 e 2026; 2025 a 2027). Cada réplica
escolhe ao acaso um bloco de K exercícios seguidos de 2018 a 2024 e sorteia, com reposição, as companhias presentes no
bloco, cada uma com todas as suas empresa-anos nele (bootstrap por companhia, que guarda a persistência real das
companhias de um ano para o outro). O efeito verdadeiro de cada réplica é, assim, o de 2018 a 2024: o efeito observado.

As três medidas, cada uma com o teste unilateral de 5% (o limite inferior de 95% acima de zero), com o erro agrupado
por companhia por linearização (no lugar das 10.000 reamostragens do bootstrap, que tornariam a simulação inviável):
(i) a diferença de precisão nos 5% do topo, C1 menos alavancagem (k = ⌈0,05 × n⌉, os topos fixos);
(ii) a DR dentro dos decis de alavancagem, com o topo de 5% da C1 como alerta (a média das DR dos decis, ponderada);
(iii) o coeficiente do percentil da C1 (÷ 100) numa logística com as dummies dos decis de alavancagem (a ordenação
inteira).
A linearização é conferida contra o bootstrap congelado, na medida inteira de 2018 a 2024.

Uso: python -m chiocca.laboratorio.eua.poder --rodar        (grava docs/laboratorio/resultados/PODER-v1.json)
     python -m chiocca.laboratorio.eua.poder --documentos   (regera o bloco gerado da seção 10, PT e EN)
"""

from __future__ import annotations

import json
import math
import platform
import sys
from collections.abc import Mapping, Sequence
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from chiocca.base import RAIZ
from chiocca.corte import data_corte
from chiocca.eua import estudo
from chiocca.laboratorio import procedencia, registro, reserva, saida
from chiocca.laboratorio.eua import us_exp_005 as e5
from chiocca.laboratorio.eua import us_exp_008 as e8
from chiocca.v2.estudo2 import secundaria

ID, VERSAO = "PODER", 2  # a versão 2 estende a 4 e 5 exercícios (decisão de Roberto de 01/12/2026)
ANOS_DA_MEDIDA = tuple(e5.MEDIDA)
DESENHOS: dict[int, tuple[int, ...]] = {k: tuple(range(2025, 2025 + k)) for k in range(1, 6)}
MEDIDAS = ("precisao", "dr_decis", "logistica")
REPLICAS = 2000
REPLICAS_NULAS = 1000
REPLICAS_NO_ANO = 300
TAMANHO_ACEITO = 0.07  # a taxa de rejeição sem efeito tolerada: 5% e a margem do Monte Carlo
RAZAO_ACEITA = 1.15  # o desvio dentro do exercício até 15% acima do erro agrupado médio
SEMENTE = 20270430
Z95 = 1.6448536269514722  # o quantil de 95% da normal: o teste unilateral de 5%
Z80 = 0.8416212335729143  # o de 80%: o poder de 80%
META = 0.80
DESTINO = registro.RESULTADOS / f"{ID}-v{VERSAO}.json"
ANTERIOR = registro.RESULTADOS / f"{ID}-v1.json"  # os desenhos de 1 a 3 exercícios, que a versão 2 repete
SECOES = {"pt": RAIZ / "docs" / "laboratorio-eua.md", "en": RAIZ / "docs" / "en" / "us-lab.md"}
INICIO, FIM = "<!-- poder: inicio do bloco gerado -->", "<!-- poder: fim do bloco gerado -->"
COLUNAS = ["cd_cvm", "amostra", "avaliada", "alavancagem", "TATA", "DSRI", "dpo", "data_corte", "positiva",
           "em_alerta", "em_alerta_v2", "alerta_regra_boba", "alerta_mscore", "alerta_dpo", "alerta_juro"]  # fmt: skip


def fecha_janela(ano: int) -> date:
    """O dia em que fecha a última janela do exercício `ano` terminado em 31/12, pelas regras registradas."""
    return estudo.fim_da_janela(data_corte(date(ano, 12, 31)))


# ---- as três medidas numa amostra, com o erro agrupado por linearização ----


def erro_de_soma(d: np.ndarray, grupo: np.ndarray) -> float:
    """O erro padrão agrupado de uma soma (as somas por grupo como observações independentes)."""
    soma = pd.Series(d).groupby(grupo).sum().to_numpy(float)
    c = len(soma)
    return math.sqrt(c / (c - 1) * float(((soma - soma.mean()) ** 2).sum())) if c > 1 else math.nan


def dr_nos_decis(dec: np.ndarray, alerta: np.ndarray, y: np.ndarray, grupo: np.ndarray) -> tuple[float, float]:
    """A DR dentro dos decis (a média das DR dos decis, ponderada pelo tamanho; decil sem alerta ou sem ninguém fora
    fica de fora, como em us_exp_005.dr_nos_decis) e o erro agrupado pela função de influência."""
    inf = np.zeros(len(y))
    drs, pesos = [], []
    for k in range(10):
        m = dec == k
        a1, a0 = m & alerta, m & ~alerta
        n1, n0 = int(a1.sum()), int(a0.sum())
        if n1 == 0 or n0 == 0:
            continue
        p1, p0 = float(y[a1].mean()), float(y[a0].mean())
        drs.append(p1 - p0)
        pesos.append(n1 + n0)
        inf[a1] += (n1 + n0) * (y[a1] - p1) / n1
        inf[a0] -= (n1 + n0) * (y[a0] - p0) / n0
    if not pesos:
        return math.nan, math.nan
    total = float(sum(pesos))
    est = float(np.dot(drs, pesos) / total)
    return est, erro_de_soma(inf / total, grupo)


def medidas(sub: pd.DataFrame, grupo: np.ndarray) -> dict[str, tuple[float, float]]:
    """(estimativa, erro agrupado) das três medidas numa amostra de empresa-anos, com os percentis da C1 e os decis de
    alavancagem refeitos dentro de cada exercício da amostra."""
    y = sub.positiva.to_numpy(float)
    c1 = e8.c1(sub)
    dec = e5.decis(sub, "alavancagem")
    k = secundaria.topo(e5.DECIDE, len(sub))
    topo_c1 = e5.posicoes(c1, sub) < k
    topo_alav = secundaria.ordem_da_regra_boba(sub) < k
    d = y * (topo_c1.astype(float) - topo_alav.astype(float))
    x, ok = e5.matriz(dec, [c1])
    ajuste = e5.logistica(x[ok], y[ok], grupo[ok])
    return {
        "precisao": (float(d.sum() / k), erro_de_soma(d, grupo) / k),
        "dr_decis": dr_nos_decis(dec, topo_c1, y.astype(bool), grupo),
        "logistica": (float(ajuste["beta"][-1]), float(ajuste["erro"][-1])),
    }


# ---- a simulação ----


def blocos(anos: tuple[int, ...], k: int) -> list[tuple[int, ...]]:
    return [anos[i : i + k] for i in range(len(anos) - k + 1)]


def sem_efeito(sub: pd.DataFrame, rng: np.random.Generator) -> pd.DataFrame:
    """A mesma amostra com o desfecho sorteado de novo dentro de cada exercício e decil de alavancagem: guarda a relação
    do desfecho com o endividamento e tira a da C1 além dele (a hipótese nula do teste)."""
    dec = e5.decis(sub, "alavancagem")
    y = np.array(sub.positiva.to_numpy(bool))
    chave = sub.exercicio.to_numpy(int) * 100 + dec
    for c in np.unique(chave):
        i = np.flatnonzero(chave == c)
        y[i] = y[rng.permutation(i)]
    return sub.assign(positiva=y)


def _grupos(pop: pd.DataFrame, anos: tuple[int, ...]) -> list[np.ndarray]:
    linhas = np.flatnonzero(pop.exercicio.isin(anos).to_numpy())
    return pd.Series(linhas).groupby(pop.cd_cvm.to_numpy()[linhas]).apply(lambda s: s.to_numpy()).tolist()


def _replicas(
    pop: pd.DataFrame, por_bloco: list[list[np.ndarray]], replicas: int, rng: np.random.Generator, nulo: bool
) -> tuple[dict[str, np.ndarray], dict[str, np.ndarray], np.ndarray, np.ndarray]:
    est = {m: np.empty(replicas) for m in MEDIDAS}
    erro = {m: np.empty(replicas) for m in MEDIDAS}
    n_ea, n_pos = np.empty(replicas), np.empty(replicas)
    for r in range(replicas):
        grupos = por_bloco[rng.integers(len(por_bloco))]
        sorteio = rng.integers(len(grupos), size=len(grupos))
        idx = np.concatenate([grupos[j] for j in sorteio])
        grupo = np.repeat(np.arange(len(sorteio)), [len(grupos[j]) for j in sorteio])
        sub = pop.iloc[idx].reset_index(drop=True)
        if nulo:
            sub = sem_efeito(sub, rng)
        res = medidas(sub, grupo)
        for m in MEDIDAS:
            est[m][r], erro[m][r] = res[m]
        n_ea[r], n_pos[r] = len(sub), float(sub.positiva.sum())
    return est, erro, n_ea, n_pos


def _rejeita(est: np.ndarray, erro: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    ok = np.isfinite(est) & np.isfinite(erro)
    return (est[ok] - Z95 * erro[ok]) > 0, ok


def simula(pop: pd.DataFrame, k: int, replicas: int, semente: int, replicas_nulas: int = 0) -> dict[str, Any]:
    """`replicas` testes de K exercícios: um bloco de K exercícios seguidos ao acaso e as companhias do bloco sorteadas
    com reposição, cada uma com todas as suas empresa-anos nele; com `replicas_nulas`, também a taxa de rejeição sem
    efeito (o desfecho sorteado de novo dentro de cada exercício e decil de alavancagem)."""
    rng = np.random.default_rng(semente + k)
    por_bloco = [_grupos(pop, b) for b in blocos(ANOS_DA_MEDIDA, k)]
    est, erro, n_ea, n_pos = _replicas(pop, por_bloco, replicas, rng, nulo=False)
    nulas = _replicas(pop, por_bloco, replicas_nulas, rng, nulo=True) if replicas_nulas else None
    saida_: dict[str, Any] = {"empresa_anos_media": float(n_ea.mean()), "positivas_media": float(n_pos.mean())}
    for m in MEDIDAS:
        rejeita, ok = _rejeita(est[m], erro[m])
        desvio = float(np.std(est[m][ok], ddof=1))
        saida_[m] = {
            "poder": float(rejeita.mean()),
            "erro_de_monte_carlo": float(math.sqrt(rejeita.mean() * (1 - rejeita.mean()) / ok.sum())),
            "replicas_validas": int(ok.sum()),
            "media_da_estimativa": float(est[m][ok].mean()),
            "desvio_da_estimativa": desvio,
            "media_do_erro_agrupado": float(erro[m][ok].mean()),
            "efeito_minimo_80": (Z95 + Z80) * desvio,
            "limite_superior_tipico_sem_efeito": Z95 * desvio,
        }
        if nulas is not None:
            rej0, ok0 = _rejeita(nulas[0][m], nulas[1][m])
            saida_[m]["tamanho_sem_efeito"] = float(rej0.mean())
            saida_[m]["replicas_nulas_validas"] = int(ok0.sum())
    return saida_


def calibracao_no_ano(pop: pd.DataFrame, replicas: int, semente: int) -> dict[str, Any]:
    """Num mesmo exercício (só o sorteio das companhias, sem a variação de um ano para outro): o desvio das estimativas
    entre réplicas e a média do erro agrupado de cada medida. Razão perto de 1: o erro está calibrado."""
    rng = np.random.default_rng(semente)
    celulas = []
    for ano in ANOS_DA_MEDIDA:
        est, erro, n_ea, _ = _replicas(pop, [_grupos(pop, (ano,))], replicas, rng, nulo=False)
        cel: dict[str, Any] = {
            "exercicio": ano,
            "companhias": int(pop.cd_cvm[pop.exercicio == ano].nunique()),
            "empresa_anos": int((pop.exercicio == ano).sum()),
        }
        for m in MEDIDAS:
            ok = np.isfinite(est[m]) & np.isfinite(erro[m])
            cel[f"{m}_desvio"] = float(np.std(est[m][ok], ddof=1))
            cel[f"{m}_erro_medio"] = float(erro[m][ok].mean())
        celulas.append(cel)
    razao = {m: float(np.mean([c[f"{m}_desvio"] / c[f"{m}_erro_medio"] for c in celulas])) for m in MEDIDAS}
    return {"celulas": celulas, "celulas_em_outros": 0, "celulas_suprimidas": 0, "razao_media": razao}


def efeitos_por_exercicio(pop: pd.DataFrame) -> dict[str, Any]:
    """O efeito de cada medida em cada exercício de 2018 a 2024 (a variação de um ano para outro)."""
    celulas = []
    for ano in ANOS_DA_MEDIDA:
        sub = pop[pop.exercicio == ano].reset_index(drop=True)
        res = medidas(sub, sub.cd_cvm.to_numpy())
        celulas.append(
            {
                "exercicio": ano,
                "companhias": int(sub.cd_cvm.nunique()),
                "empresa_anos": len(sub),
                "positivas": int(sub.positiva.sum()),
                **{m: res[m][0] for m in MEDIDAS},
            }
        )
    return {"celulas": celulas, "celulas_em_outros": 0, "celulas_suprimidas": 0}


def entre_blocos(pop: pd.DataFrame, k: int) -> dict[str, Any]:
    """O efeito de cada medida em cada bloco de K exercícios seguidos de 2018 a 2024, na população inteira do bloco (sem
    sorteio): a variação do efeito entre exercícios que um desenho de K exercícios enfrenta."""
    est: dict[str, list[float]] = {m: [] for m in MEDIDAS}
    for b in blocos(ANOS_DA_MEDIDA, k):
        sub = pop[pop.exercicio.isin(list(b))].reset_index(drop=True)
        res = medidas(sub, sub.cd_cvm.to_numpy())
        for m in MEDIDAS:
            est[m].append(res[m][0])
    return {m: resumo_dos_blocos(v) for m, v in est.items()}


def resumo_dos_blocos(v: list[float]) -> dict[str, Any]:
    x = np.array(v, dtype=float)
    return {
        "blocos": len(v),
        "minimo": float(np.nanmin(x)),
        "maximo": float(np.nanmax(x)),
        "desvio": float(np.nanstd(x, ddof=1)) if np.isfinite(x).sum() > 1 else math.nan,
    }


def repete(novos: Sequence[Mapping[str, Any]], anteriores: Sequence[Mapping[str, Any]]) -> bool:
    """Se os desenhos da versão anterior (os primeiros) saíram iguais na nova, campo a campo, com a mesma semente."""
    if len(novos) < len(anteriores):
        return False
    return all(
        json.loads(json.dumps({k: n[k] for k in a if k in n})) == a for n, a in zip(novos, anteriores, strict=False)
    )


def arvore_limpa() -> str | None:
    """O commit da execução, gravado no início, ou None se houver mudança local (o commit não descreveria o código)."""
    return None if e5._git("status", "--porcelain") else e5._git("rev-parse", "HEAD")


def populacao(t: pd.DataFrame) -> pd.DataFrame:
    s = e5.universo(t)
    return s[s.exercicio.isin(list(ANOS_DA_MEDIDA))].reset_index(drop=True)


def efeitos(pop: pd.DataFrame) -> dict[str, Any]:
    """As três medidas em 2018 a 2024 (o efeito observado), com o limite inferior pela linearização."""
    res = medidas(pop, pop.cd_cvm.to_numpy())
    return {m: {"efeito": e, "erro_agrupado": se, "limite_inferior": e - Z95 * se} for m, (e, se) in res.items()}


def confere_com_o_005(ef: Mapping[str, Any], r5: Mapping[str, Any]) -> list[str]:
    """Os efeitos (i) e (ii) iguais aos do US-EXP-005 (a escolhida, que é a C1)."""
    esc = next(x for x in r5["parte_b"]["medida"]["celulas"] if x["ordenacao"] == "escolhida")
    pares = (("precisao", "dif_precisao_5_contra_alavancagem"), ("dr_decis", "dr_decis_topo_5"))
    return [f"{m} difere do US-EXP-005" for m, k in pares if not math.isclose(ef[m]["efeito"], esc[k], abs_tol=1e-12)]


def rodar(replicas: int = REPLICAS) -> int:
    inicio = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    if (commit := arvore_limpa()) is None:
        print(f"{ID}: há mudança local; nada é simulado")
        return 1
    origem = procedencia.arquivo("tabela_eua")
    pop = populacao(reserva.le_tabela(COLUNAS, usa_desfecho=True, caminho=origem.caminho))
    r5 = json.loads(e8.RESULTADO_005.read_text(encoding="utf-8"))
    ef = efeitos(pop)
    if problemas := confere_com_o_005(ef, r5):
        print(f"{ID}: {problemas}; nada é simulado")
        return 1
    esc = next(x for x in r5["parte_b"]["medida"]["celulas"] if x["ordenacao"] == "escolhida")
    resultado: dict[str, Any] = {
        "id": ID,
        "versao": VERSAO,
        "rotulo": dict(registro.ROTULO),
        "usa_desfecho": True,
        "candidata": "c1",
        "populacao": {
            "exercicios": [ANOS_DA_MEDIDA[0], ANOS_DA_MEDIDA[-1]],
            "empresa_anos": len(pop),
            "companhias": int(pop.cd_cvm.nunique()),
            "positivas": int(pop.positiva.sum()),
        },
        "efeitos": {
            "celulas": [{"medida": m, "companhias": int(pop.cd_cvm.nunique()), **ef[m]} for m in MEDIDAS],
            "celulas_em_outros": 0,
            "celulas_suprimidas": 0,
        },
        "conferencia_da_linearizacao": {
            "precisao": {
                "linearizacao": ef["precisao"]["limite_inferior"],
                "bootstrap": esc["dif_precisao_5_limite_inferior"],
            },
            "dr_decis": {
                "linearizacao": ef["dr_decis"]["limite_inferior"],
                "bootstrap": esc["dr_decis_topo_5_limite_inferior"],
            },
        },
        "desenhos": {
            "celulas": [
                {
                    "exercicios": list(anos),
                    "ultima_janela_fecha": fecha_janela(anos[-1]).isoformat(),
                    "companhias": int(pop.cd_cvm.nunique()),
                    **simula(pop, k, replicas, SEMENTE, REPLICAS_NULAS),
                    "entre_blocos": entre_blocos(pop, k),
                }
                for k, anos in DESENHOS.items()
            ],
            "celulas_em_outros": 0,
            "celulas_suprimidas": 0,
        },
        "calibracao_no_ano": calibracao_no_ano(pop, REPLICAS_NO_ANO, SEMENTE),
        "efeitos_por_exercicio": efeitos_por_exercicio(pop),
        "replicas": replicas,
        "replicas_nulas": REPLICAS_NULAS,
        "replicas_no_ano": REPLICAS_NO_ANO,
        "semente": SEMENTE,
        "execucao": {
            "commit": commit,
            "python": platform.python_version(),
            "lock_sha256": procedencia.sha256(registro.LOCK),
            "inicio": inicio,
            "fim": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
            "entradas": {"tabela_eua": {"sha256": origem.sha256, "origem": origem.origem}},
        },
    }
    if ANTERIOR.exists():
        v1 = json.loads(ANTERIOR.read_text(encoding="utf-8"))
        resultado["conferencia_com_a_v1"] = {
            "desenhos_iguais": repete(resultado["desenhos"]["celulas"], v1["desenhos"]["celulas"]),
            "calibracao_igual": repete([resultado["calibracao_no_ano"]], [v1["calibracao_no_ano"]]),
        }
    destino = saida.grava(resultado, DESTINO)
    print(f"{ID}: resultado gravado em {destino.relative_to(RAIZ)}")
    return 0


# ---- o bloco gerado da seção 10 (PT e EN) ----


def _desenho(c: Mapping[str, Any], lang: str) -> str:
    from chiocca.laboratorio.eua.poder_textos import TEXTOS

    anos = c["exercicios"]
    if len(anos) == 1:
        return str(anos[0])
    sep = TEXTOS[lang]["e"] if len(anos) == 2 else TEXTOS[lang]["a"]
    return f"{anos[0]}{sep}{anos[-1]}"


def _data(iso: str, lang: str) -> str:
    return iso if lang == "en" else f"{iso[8:10]}/{iso[5:7]}/{iso[:4]}"


def _valor(m: str, x: float | None, lang: str) -> str:
    """A diferença e a DR em pontos percentuais; o coeficiente da logística com duas casas."""
    return e5._pp(x, lang) if m != "logistica" else e5._f(x, lang, 2) if x is None else _coef(x, lang)


def _coef(x: float, lang: str) -> str:
    s = f"{x:+.2f}"
    return s.replace(".", ",") if lang == "pt" else s


def _poder(x: float, lang: str) -> str:
    return f"{round(100 * x)}%"


def _taxa(x: float, lang: str) -> str:
    s = f"{100 * x:.1f}%"
    return s.replace(".", ",") if lang == "pt" else s


def _razao(x: float, lang: str) -> str:
    s = f"{x:.2f}"
    return s.replace(".", ",") if lang == "pt" else s


def repetiu(res: Mapping[str, Any]) -> bool:
    """Se a execução conferiu que os desenhos e a calibração da versão 1 saíram iguais."""
    c: Mapping[str, bool] = res.get("conferencia_com_a_v1") or {}
    return bool(c) and all(c.values())


def calibradas(res: Mapping[str, Any]) -> list[str]:
    """As medidas com o teste calibrado: a razão média dentro do exercício até 1,15 e a taxa de rejeição sem efeito até
    7% em todos os desenhos."""
    razao = res["calibracao_no_ano"]["razao_media"]
    return [
        m
        for m in MEDIDAS
        if razao[m] <= RAZAO_ACEITA
        and all(c[m]["tamanho_sem_efeito"] <= TAMANHO_ACEITO for c in res["desenhos"]["celulas"])
    ]


def _lista(nomes: list[str], lang: str) -> str:
    if len(nomes) < 2:
        return "".join(nomes)
    return ", ".join(nomes[:-1]) + (" e " if lang == "pt" else " and ") + nomes[-1]


def bloco(res: Mapping[str, Any], lang: str) -> str:
    from chiocca.laboratorio.eua.poder_textos import TEXTOS

    t = TEXTOS[lang]
    n = lambda x: e5._n(x, lang)  # noqa: E731
    ef = {c["medida"]: c for c in res["efeitos"]["celulas"]}
    lin = res["conferencia_da_linearizacao"]
    desenhos = res["desenhos"]["celulas"]
    pop = res["populacao"]
    de, ate = pop["exercicios"]
    razao = res["calibracao_no_ano"]["razao_media"]
    por_ano = res["efeitos_por_exercicio"]["celulas"]
    linhas = [
        INICIO,
        f"### {t['titulo']}",
        "",
        "> "
        + t["aviso"].format(
            ea=n(pop["empresa_anos"]),
            c=n(pop["companhias"]),
            p=n(pop["positivas"]),
            de=de,
            ate=ate,
            v=res.get("versao", VERSAO),
        ),
        "",
        "- "
        + t["como"].format(
            r=n(res["replicas"]),
            s=res["semente"],
            de=de,
            ate=ate,
            kmax=len(desenhos),
            rep=t["repete"] if repetiu(res) else t["nao_repete"],
        ),
        "- "
        + t["efeitos"].format(
            e1=_valor("precisao", ef["precisao"]["efeito"], lang),
            e2=_valor("dr_decis", ef["dr_decis"]["efeito"], lang),
            e3=_valor("logistica", ef["logistica"]["efeito"], lang),
            s3=e5._f(ef["logistica"]["erro_agrupado"], lang, 2),
            de=de,
            ate=ate,
        ),
        "- "
        + t["linearizacao"].format(
            l1=e5._pp(lin["precisao"]["linearizacao"], lang),
            b1=e5._pp(lin["precisao"]["bootstrap"], lang),
            l2=e5._pp(lin["dr_decis"]["linearizacao"], lang),
            b2=e5._pp(lin["dr_decis"]["bootstrap"], lang),
        ),
        "- " + t["primeira"],
        "- "
        + t["calibracao"].format(
            rn=n(res["replicas_no_ano"]),
            rz=n(res["replicas_nulas"]),
            **{f"r{i}": _razao(razao[m], lang) for i, m in enumerate(MEDIDAS, 1)},
            **{
                f"z{i}a": _taxa(min(c[m]["tamanho_sem_efeito"] for c in desenhos), lang)
                for i, m in enumerate(MEDIDAS, 1)
            },
            **{
                f"z{i}b": _taxa(max(c[m]["tamanho_sem_efeito"] for c in desenhos), lang)
                for i, m in enumerate(MEDIDAS, 1)
            },
            lista=_lista([t["medida_" + m] for m in calibradas(res)], lang) or t["nenhuma"],
        ),
        "- "
        + t["por_ano"].format(
            de=de,
            ate=ate,
            **{f"a{i}": _valor(m, min(c[m] for c in por_ano), lang) for i, m in enumerate(MEDIDAS, 1)},
            **{f"b{i}": _valor(m, max(c[m] for c in por_ano), lang) for i, m in enumerate(MEDIDAS, 1)},
        ),
        "",
        f"| {t['desenho']} | {t['janela']} | {t['ea']} | {t['positivas']} | {t['poder']} (i) | {t['poder']} (ii) | "
        f"{t['poder']} (iii) |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for c in desenhos:
        linhas.append(
            f"| {_desenho(c, lang)} | {_data(c['ultima_janela_fecha'], lang)} | {n(round(c['empresa_anos_media']))} | "
            f"{n(round(c['positivas_media']))} | " + " | ".join(_poder(c[m]["poder"], lang) for m in MEDIDAS) + " |"
        )
    linhas += [
        "",
        f"| {t['desenho']} | {t['sem_efeito']} (i) | {t['sem_efeito']} (ii) | {t['sem_efeito']} (iii) |",
        "| --- | ---: | ---: | ---: |",
        *[
            f"| {_desenho(c, lang)} | " + " | ".join(_taxa(c[m]["tamanho_sem_efeito"], lang) for m in MEDIDAS) + " |"
            for c in desenhos
        ],
    ]
    linhas += [
        "",
        f"| {t['desenho']} | {t['minimo']} (i) | {t['minimo']} (ii) | {t['minimo']} (iii) |",
        "| --- | ---: | ---: | ---: |",
        f"| {t['observado']} | " + " | ".join(_valor(m, ef[m]["efeito"], lang) for m in MEDIDAS) + " |",
    ]
    for c in desenhos:
        linhas.append(
            f"| {_desenho(c, lang)} | " + " | ".join(_valor(m, c[m]["efeito_minimo_80"], lang) for m in MEDIDAS) + " |"
        )
    um, ult = desenhos[0], desenhos[-1]
    linhas += [
        "",
        "- " + t["entre_titulo"].format(de=de, ate=ate),
        "",
        f"| {t['desenho']} | {t['blocos']} | {t['entre']} | {t['desvio_entre']} | {t['razao_entre']} |",
        "| --- | ---: | --- | ---: | ---: |",
    ]
    for c in desenhos:
        b = c["entre_blocos"]["logistica"]
        lg = c["logistica"]
        linhas.append(
            f"| {_desenho(c, lang)} | {b['blocos']} | "
            + t["de_a"].format(a=_coef(b["minimo"], lang), b=_coef(b["maximo"], lang))
            + f" | {_razao(b['desvio'], lang) if math.isfinite(b['desvio']) else '—'} | "
            f"{_razao(lg['desvio_da_estimativa'] / lg['media_do_erro_agrupado'], lang)} |"
        )
    linhas += [
        "",
        "- "
        + t["secundaria"].format(
            calibrada=t["calibrada"] if "logistica" in calibradas(res) else t["nao_calibrada"],
            p1=_poder(um["logistica"]["poder"], lang),
            pk=_poder(ult["logistica"]["poder"], lang),
            kk=_desenho(ult, lang),
        ),
        "- "
        + t["so_2025"].format(
            m1=_valor("precisao", um["precisao"]["efeito_minimo_80"], lang),
            m2=_valor("dr_decis", um["dr_decis"]["efeito_minimo_80"], lang),
            m3=_valor("logistica", um["logistica"]["efeito_minimo_80"], lang),
            u1=_valor("precisao", um["precisao"]["limite_superior_tipico_sem_efeito"], lang),
            u2=_valor("dr_decis", um["dr_decis"]["limite_superior_tipico_sem_efeito"], lang),
            u3=_valor("logistica", um["logistica"]["limite_superior_tipico_sem_efeito"], lang),
        ),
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
