"""BR-EXP-002: o alerta do v1 contra as republicações de 2010 a 2022 (docs/laboratorio/brasil/BR-EXP-002-v1.json, com o
desenho aprovado por Roberto em 25/12/2026). Exploratório, não registrado.

A pergunta: dentro do mesmo exercício e do mesmo decil de alavancagem, as companhias em alerta do v1 republicam mais?
A medida principal é a da confirmação dos EUA (a função `dr_nos_decis` do código dela), nas quedas: a DR dentro dos
decis de alavancagem, com o erro de um bootstrap por companhia que refaz os decis, e z = DR ÷ erro contra 1,645.

O desenho deixou escolhas em aberto (item 6c da mesma decisão). Nenhuma é feita aqui: cada uma é calculada das formas
possíveis, e a leitura só vale se for a mesma em todas. Se não for, nenhum número sai, nem para o agente: o programa só
diz quais das escolhas mudam a leitura, e elas são de Roberto.
- O fator que divide z: na confirmação dos EUA, a principal divide z por até 1,08, estimado com dados dos EUA, e as
  secundárias não dividem. Aqui, o desvio de z sem efeito é medido na amostra brasileira, antes do cruzamento, e a
  leitura tem de valer do menor ao maior dos três.
- O erro de escala conta como sem queda ou fica fora da amostra; ele é a mudança de exatamente mil vezes ou a com folga
  de 0,5%; e o decil é o do exercício, com os exercícios juntos, ou cada par de exercício e decil é uma célula.

Nada é cruzado antes das conferências: as entradas pelo SHA-256, as avaliadas e as em alerta do estudo 1, os totais do
v2, a contagem das republicações e o erro igual ao da função da confirmação. Nenhum sinal sozinho, nenhuma candidata do
BR-EXP-003 e nenhum recorte por exercício são medidos.

Uso: python -m chiocca.laboratorio.brasil BR-EXP-002 --rodar
     python -m chiocca.laboratorio.brasil.br_exp_002 --documentos
"""

from __future__ import annotations

import json
import math
import os
import sys
from collections.abc import Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from datetime import datetime, timezone
from multiprocessing import get_context
from pathlib import Path
from statistics import NormalDist
from typing import Any

import numpy as np
import pandas as pd

from chiocca.base import RAIZ
from chiocca.laboratorio import ficha_br, registro, reserva_br, saida
from chiocca.laboratorio.brasil import br_exp_001 as e1
from chiocca.laboratorio.eua import poder_alerta as pa
from chiocca.laboratorio.eua import poder_calibracao as pc
from chiocca.laboratorio.eua import us_exp_005 as e5

ID, VERSAO = "BR-EXP-002", 1
EXERCICIOS = (2010, 2022)
QUEDA, SO_AUMENTO, ESCALA = "queda", "so_aumento", "erro_de_escala"  # os grupos de docs/republicacoes_numeros.json
JUNTOS, COM_FOLGA = "queda_ou_aumento", "queda_com_folga"
V1, V2, BOBA = "v1", "v2", "regra_boba"
DECIS, JUNTAS, NO_EXERCICIO, CELULAS = "nos_decis", "todas_juntas", "no_exercicio", "exercicio_e_decil"
SEM_OS_DECIS = (JUNTAS, NO_EXERCICIO)
FORMAS = ("como_nos_eua", "sem_os_erros_de_escala", "com_folga_de_0,5%", "exercicio_e_decil")
Z95, Z80 = pa.Z95, NormalDist().inv_cdf(0.80)
Z_95 = NormalDist().inv_cdf(0.975)
FATOR_DOS_EUA = max(float(pc.DECISAO["intermediaria"]), float(pc.DECISAO["final"]))
REPLICAS, INTERNAS = 500, 1000  # as da calibração dos EUA
LIGADO, NAO_LIGADO, NO_LIMITE = "ligado", "nao_ligado", "no_limite"
# Os pontos que o desenho deixou em aberto, na ordem da ficha ("O que o desenho não diz")
EM_ABERTO = (
    "o fator que divide z",
    "o que fazer com o erro de escala",
    "os decis com os exercícios juntos ou cada exercício e decil como uma célula",
    "a conta sem os decis com tudo junto ou dentro de cada exercício",
)
FALTA = "falta no desenho uma escolha que muda a leitura (item 6c)"
MINIMO = saida.MINIMO_DE_COMPANHIAS
CHAVE = ["exercicio", "cd_cvm", "dt_refer"]
CONTAGEM = RAIZ / "docs" / "republicacoes_numeros.json"
V2_REGISTRADO = RAIZ / "docs" / "motor_v2_dentro_da_amostra.json"
INTERMEDIARIA = f"{ID}-v{VERSAO}_empresa_anos.csv"
DOCUMENTOS = {
    "pt": ficha_br.RESULTADOS / f"{ID}-v{VERSAO}.md",
    "en": ficha_br.RESULTADOS_EN / f"{ID}-v{VERSAO}.md",
}
RELATORIOS = {"pt": ficha_br.RELATORIOS / f"{ID}-v{VERSAO}.md", "en": ficha_br.RELATORIOS_EN / f"{ID}-v{VERSAO}.md"}

Conta = tuple[str, str, str]  # a regra que alerta, o desfecho e a comparação
PRINCIPAL: Conta = (V1, QUEDA, DECIS)
CONTROLE: Conta = (V1, SO_AUMENTO, DECIS)
TABELA: tuple[Conta, ...] = (
    *((r, d, c) for r in (V1, V2) for d in (QUEDA, SO_AUMENTO, JUNTOS) for c in (DECIS, *SEM_OS_DECIS)),
    *((BOBA, d, c) for d in (QUEDA, SO_AUMENTO, JUNTOS) for c in SEM_OS_DECIS),
)  # a regra boba é o decil mais endividado: dentro dos decis ela quase não varia
SO_FORMAS: tuple[Conta, ...] = ((V1, COM_FOLGA, DECIS), (V1, QUEDA, CELULAS))


# ---- a medida, testada com dados sintéticos ----


@dataclass(frozen=True)
class Amostra:
    """As empresa-anos comparadas, na ordem da companhia e da data, com o bloco de linhas de cada companhia."""

    ex: np.ndarray
    alav: np.ndarray
    regras: Mapping[str, np.ndarray]
    desfechos: Mapping[str, np.ndarray]
    inicio: np.ndarray
    tamanho: np.ndarray


def amostra(u: pd.DataFrame) -> Amostra:
    cd = u.cd_cvm.to_numpy(str)
    inicio = np.flatnonzero(np.r_[True, cd[1:] != cd[:-1]])
    if len(set(cd[inicio].tolist())) != len(inicio):
        raise ValueError("as empresa-anos de uma companhia não estão juntas")
    grupo = u.grupo.fillna("").to_numpy(str)
    escala_com_folga = u.escala_com_folga.to_numpy(bool)
    desfechos = {
        QUEDA: grupo == QUEDA,
        SO_AUMENTO: grupo == SO_AUMENTO,
        JUNTOS: (grupo == QUEDA) | (grupo == SO_AUMENTO),
        COM_FOLGA: (grupo == QUEDA) & ~escala_com_folga,
    }
    return Amostra(
        ex=u.exercicio.to_numpy(np.int64),
        alav=u.alavancagem.to_numpy(float),
        regras={r: u[r].to_numpy(bool) for r in (V1, V2, BOBA)},
        desfechos=desfechos,
        inicio=inicio,
        tamanho=np.diff(np.r_[inicio, len(cd)]),
    )


def dr_nos_estratos(estrato: np.ndarray, k: int, alerta: np.ndarray, y: np.ndarray) -> tuple[float, int]:
    """A média das DR dos k estratos, ponderada pelas empresa-anos de cada um, e quantos ficam de fora por não terem
    alguém em alerta e alguém fora; -1 é sem estrato. Com os decis, é a conta de `us_exp_005.dr_nos_decis`."""
    m = estrato >= 0
    c = np.bincount(estrato[m] * 4 + alerta[m] * np.int64(2) + y[m], minlength=4 * k).reshape(k, 4)
    n0, n1 = c[:, 0] + c[:, 1], c[:, 2] + c[:, 3]
    ok = (n0 > 0) & (n1 > 0)
    if not ok.any():
        return math.nan, int(k)
    dr = c[ok, 3] / n1[ok] - c[ok, 1] / n0[ok]
    w = (n0 + n1)[ok]
    return float((dr * w).sum() / w.sum()), int((~ok & (n0 + n1 > 0)).sum())


def _estratos(ex: np.ndarray, alav: np.ndarray, de: int, ate: int) -> dict[str, tuple[np.ndarray, int]]:
    dec, k = pa.decis(ex, alav), ate - de + 1
    return {
        DECIS: (dec, 10),
        JUNTAS: (np.zeros(len(ex), dtype=np.int64), 1),
        NO_EXERCICIO: (ex - de, k),
        CELULAS: (np.where(dec >= 0, (ex - de) * 10 + dec, -1), 10 * k),
    }


def medidas(a: Amostra, contas: Sequence[Conta], i: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Nas linhas `i`: a DR de cada conta, quantos estratos ficam de fora e a taxa de cada desfecho, entre as que têm
    decil."""
    estratos = _estratos(a.ex[i], a.alav[i], *EXERCICIOS)
    dr, fora = np.empty(len(contas)), np.empty(len(contas), dtype=np.int64)
    for j, (regra, desfecho, comparacao) in enumerate(contas):
        e, k = estratos[comparacao]
        dr[j], fora[j] = dr_nos_estratos(e, k, a.regras[regra][i], a.desfechos[desfecho][i])
    com_decil = estratos[DECIS][0] >= 0
    taxa = np.array([y[i][com_decil].mean() for y in a.desfechos.values()])
    return dr, fora, taxa


def reamostra(a: Amostra, contas: Sequence[Conta], reamostragens: int, semente: int) -> tuple[np.ndarray, np.ndarray]:
    """As DR e as taxas em cada reamostragem de companhias, no mesmo sorteio de `poder_alerta.erro_bootstrap`: os decis
    são refeitos a cada vez, e todas as contas usam as mesmas companhias."""
    rng = np.random.default_rng(semente)
    n = len(a.inicio)
    dr, taxa = np.empty((reamostragens, len(contas))), np.empty((reamostragens, len(a.desfechos)))
    for b in range(reamostragens):
        i = pa.indices(a.inicio, a.tamanho, rng.integers(n, size=n))
        dr[b], _, taxa[b] = medidas(a, contas, i)
    return dr, taxa


def _replicas_sem_efeito(args: tuple[Amostra, int, list[np.random.SeedSequence]]) -> list[tuple[float, float]]:
    """A DR e o erro da principal em réplicas sem efeito: sorteia companhias e, depois, sorteia de novo as quedas dentro
    de cada exercício e decil (`poder_alerta.sem_efeito`), como na calibração dos EUA."""
    a, internas, sementes = args
    alerta, y0 = a.regras[V1], a.desfechos[QUEDA]
    out = []
    for s in sementes:
        rng = np.random.default_rng(s)
        sorteio = rng.integers(len(a.inicio), size=len(a.inicio))
        i = pa.indices(a.inicio, a.tamanho, sorteio)
        tamanho = a.tamanho[sorteio]
        inicio = np.r_[0, np.cumsum(tamanho)[:-1]]
        ex, alav, x = a.ex[i], a.alav[i], alerta[i]
        y = pa.sem_efeito(ex, alav, y0[i], rng)
        est = pc.estimativas(ex, alav, x, y, inicio, tamanho, internas, rng)
        out.append((pa.dr_decis(pa.decis(ex, alav), x, y), float(np.nanstd(est, ddof=1))))
    return out


def calibra(a: Amostra, replicas: int, internas: int, semente: int, processos: int = 1) -> dict[str, Any]:
    """O desvio de z sem efeito na amostra brasileira e os fatores que dividem z na leitura: o menor (1, sem fator, ou o
    desvio medido, se for menor) e o maior (o dos EUA ou o desvio medido, se for maior). Medido antes do cruzamento: o
    desfecho é sorteado de novo, e nenhuma DR verdadeira é calculada. O resultado não depende do número de processos."""
    sementes = np.random.SeedSequence(semente).spawn(replicas)
    partes = [(a, internas, sementes[k::processos]) for k in range(processos)]
    if processos == 1:
        feitas = [_replicas_sem_efeito(partes[0])]
    else:
        with ProcessPoolExecutor(processos, mp_context=get_context("spawn")) as ex:
            feitas = list(ex.map(_replicas_sem_efeito, partes))
    pares = np.empty((replicas, 2))
    for k, parte in enumerate(feitas):
        pares[k::processos] = parte
    dr, z = pares[:, 0], pares[:, 0] / pares[:, 1]
    if not np.isfinite(z).all():
        raise SystemExit(f"{ID}: réplica sem efeito sem z")
    desvio = float(z.std(ddof=1))
    fatores = {"menor": min(1.0, desvio), "maior": max(FATOR_DOS_EUA, desvio)}
    return {
        "replicas": replicas,
        "reamostragens_em_cada": internas,
        "media_de_z": float(z.mean()),
        "desvio_de_z": desvio,
        "fator_dos_eua": FATOR_DOS_EUA,
        "fatores": fatores,
        "rejeicao_de_5%": {"sem_fator": float((z >= Z95).mean()),
                           "com_o_maior_fator": float((z / fatores["maior"] >= Z95).mean())},
        "desvio_da_dr": float(dr.std(ddof=1)),
    }  # fmt: skip


def efeito_visivel(a: Amostra, calibracao: Mapping[str, Any]) -> dict[str, float]:
    """O menor efeito nas quedas que a conta vê em 8 de 10 vezes, com o maior fator: a DR e quantas vezes a taxa em
    alerta passa a de fora, pela taxa de quedas e pela parte em alerta desta amostra."""
    dr = (Z95 * calibracao["fatores"]["maior"] + Z80) * calibracao["desvio_da_dr"]
    fora = float(a.desfechos[QUEDA].mean()) - float(a.regras[V1].mean()) * dr
    return {"dr": dr, "razao": (fora + dr) / fora}


# ---- a leitura, escrita antes ----


def estado(z: float | None, fatores: Mapping[str, float]) -> str:
    """Ligado se z passa de 1,645 até com o maior fator; não ligado se não passa nem com o menor; senão, no limite."""
    if z is None or not math.isfinite(z) or z / fatores["menor"] < Z95:
        return NAO_LIGADO
    return LIGADO if z / fatores["maior"] >= Z95 else NO_LIMITE


def leitura_principal(dentro: Sequence[str], fora: Sequence[str]) -> str:
    """A leitura da ficha pelos estados das quatro formas dentro dos decis e das duas contas sem os decis."""
    if set(dentro) == {LIGADO}:
        return "ligado_dentro_dos_decis"
    if set(dentro) == {NAO_LIGADO} and set(fora) == {LIGADO}:
        return "ligado_so_sem_os_decis"
    if set(dentro) == {NAO_LIGADO} and set(fora) == {NAO_LIGADO}:
        return NAO_LIGADO
    return NO_LIMITE


def escolhas_que_faltam(dentro: Sequence[str], fora: Sequence[str]) -> list[str]:
    """Quais dos pontos em aberto mudam a leitura, sem número nenhum; vazia quando uma das três leituras vale."""
    if leitura_principal(dentro, fora) != NO_LIMITE:
        return []
    como_nos_eua, sem_escala, com_folga, celulas = dentro
    mudam = (
        NO_LIMITE in dentro or (set(dentro) == {NAO_LIGADO} and NO_LIMITE in fora),
        len({como_nos_eua, sem_escala, com_folga}) > 1,
        como_nos_eua != celulas,
        set(dentro) == {NAO_LIGADO} and len(set(fora)) > 1,
    )
    return [nome for nome, muda in zip(EM_ABERTO, mudam, strict=True) if muda]


def leitura_do_controle(quedas: str, aumentos: str, relativo: Mapping[str, float], diferenca: str) -> str:
    """O alerta se liga aos só aumentos tanto quanto às quedas? O tamanho de cada ligação é a DR dividida pela taxa do
    próprio desfecho, porque há menos aumentos que quedas."""
    if aumentos == LIGADO and relativo[SO_AUMENTO] >= relativo[QUEDA]:
        return "instabilidade"
    return "mais_as_quedas" if quedas == LIGADO and diferenca == LIGADO else "nao_decide"


# ---- a tabela e as conferências ----


def junta(estudo_1: pd.DataFrame, v2: pd.DataFrame, rep: pd.DataFrame) -> pd.DataFrame:
    """Uma linha por empresa-ano comparada, na ordem da companhia e da data: a alavancagem e os alertas do estudo 1, o
    alerta do v2 e o grupo da republicação."""
    comparadas = rep[rep.situacao == "ok"]
    s = estudo_1.assign(**{V1: _sim(estudo_1.em_alerta), BOBA: _sim(estudo_1.alerta_regra_boba)})
    t = comparadas.merge(s[[*CHAVE, "alavancagem", V1, BOBA]], on=CHAVE, how="left", validate="one_to_one")
    d = v2.assign(**{V2: _sim(v2.em_alerta), "avaliada_v2": _sim(v2.avaliada)})
    t = t.merge(d[[*CHAVE, V2, "avaliada_v2"]], on=CHAVE, how="left", validate="one_to_one")
    if t[[V1, BOBA, V2]].isna().any().any() or not t.avaliada_v2.all():
        raise SystemExit(f"{ID}: empresa-ano comparada sem o alerta do v1, da regra boba ou do v2")
    t = t.assign(codigo=t.cd_cvm.astype(int), **{r: t[r].astype(bool) for r in (V1, V2, BOBA)})
    t = t.assign(escala_com_folga=t.escala_com_folga.fillna(False).astype(bool))
    t = t.sort_values(["codigo", "dt_refer"], kind="stable").reset_index(drop=True)
    return t[[*CHAVE, "alavancagem", V1, V2, BOBA, "grupo", "escala_com_folga"]]


def _sim(x: pd.Series) -> np.ndarray:
    out: np.ndarray = x.astype("boolean").fillna(False).to_numpy(bool)
    return out


def avaliadas(estudo_1: pd.DataFrame) -> pd.DataFrame:
    """As não financeiras avaliadas pelo v1 de 2010 a 2022: o universo, antes de saber se há a DFP seguinte."""
    s = estudo_1[(estudo_1.amostra == e1.NF) & estudo_1.exercicio.between(*EXERCICIOS) & _sim(estudo_1.avaliada)]
    return s[CHAVE].reset_index(drop=True)


def confere_v2(v2: pd.DataFrame, registrado: Mapping[str, Mapping[str, int]]) -> list[str]:
    """As avaliadas e as em alerta do v2 em cada exercício contra as registradas (dentro da amostra)."""
    n = v2[v2.amostra == e1.NF]
    out = []
    for ano, r in registrado.items():
        g = n[n.exercicio == int(ano)]
        feito = {"avaliadas": int(_sim(g.avaliada).sum()), "em_alerta": int(_sim(g.em_alerta).sum())}
        if feito != {k: r[k] for k in feito}:
            out.append(f"v2 em {ano}: {feito} contra o registrado")
    return out


def confere_contagem(rep: pd.DataFrame, registrada: Mapping[str, Any]) -> list[str]:
    """As avaliadas, as comparadas, as republicações e os grupos contra docs/republicacoes_numeros.json."""
    ok = rep[rep.situacao == "ok"]
    sim = ok[ok.republicada.astype(bool)]
    por = {str(a): {"comparadas": len(g), "republicacoes": int(g.republicada.astype(bool).sum())}
           for a, g in ok.groupby("exercicio")}  # fmt: skip
    folga, cai = sim.escala_com_folga.astype(bool), sim.cai.astype(bool)
    feito = {
        "avaliadas_pelo_v1": len(rep),
        "companhias": int(ok.cd_cvm.nunique()),
        "por_exercicio": por,
        "grupos": {g: int((sim.grupo == g).sum()) for g in (ESCALA, QUEDA, SO_AUMENTO)},
        "com_folga": {ESCALA: int(folga.sum()), QUEDA: int((~folga & cai).sum()),
                      SO_AUMENTO: int((~folga & ~cai).sum())},
    }  # fmt: skip
    outras = registrada["outras_leituras_do_erro_de_escala"]
    esperado = {
        **{k: registrada[k] for k in ("avaliadas_pelo_v1", "companhias", "por_exercicio")},
        "grupos": registrada["de_2010_a_2022"]["grupos"],
        "com_folga": outras["patrimonio_e_lucro_com_folga_de_0,5%"],
    }
    return [f"republicações: {k} diferente de {CONTAGEM.name}" for k in esperado if feito[k] != esperado[k]]


def confere_a_medida(u: pd.DataFrame, a: Amostra, dist: np.ndarray, semente: int) -> list[str]:
    """Os decis e o erro da principal são os das funções da confirmação dos EUA, na mesma amostra e no mesmo sorteio."""
    out = []
    if not np.array_equal(pa.decis(a.ex, a.alav), e5.decis(u, "alavancagem")):
        out.append("os decis não são os de us_exp_005.decis")
    rng = np.random.default_rng(semente)
    y, alertas = a.desfechos[QUEDA], {V1: a.regras[V1]}
    erro = pa.erro_bootstrap(a.ex, a.alav, alertas, y, a.inicio, a.tamanho, len(dist), rng)[V1]
    if not math.isclose(erro, float(np.nanstd(dist, ddof=1)), rel_tol=1e-12):
        out.append("o erro da principal não é o de poder_alerta.erro_bootstrap")
    return out


# ---- o experimento ----


def _resumo(dr: float, dist: np.ndarray, fatores: Mapping[str, float]) -> dict[str, Any]:
    erro = float(np.nanstd(dist, ddof=1))
    ok = math.isfinite(dr) and math.isfinite(erro) and erro > 0
    z = dr / erro if ok else None
    return {
        "dr": dr if math.isfinite(dr) else None,
        "erro": erro if ok else None,
        "z": z,
        "intervalo_95": [dr - Z_95 * erro, dr + Z_95 * erro] if ok else None,
        "estado": estado(z, fatores),
    }


def _contagens(a: Amostra, conta: Conta, companhias: int) -> dict[str, Any]:
    """As contagens de uma conta, com a máscara: de 1 a 4 eventos em alerta (ou fora) aparecem como "menos de 5", e a
    taxa que os revelaria fica ausente. Nas quedas e aumentos juntos, a contagem também fica ausente se a de uma das
    partes estiver mascarada: a subtração a revelaria."""
    x, y = a.regras[conta[0]], a.desfechos[conta[1]]
    dentro, fora = int((x & y).sum()), int((~x & y).sum())
    partes = (QUEDA, SO_AUMENTO) if conta[1] == JUNTOS else (conta[1],)
    visivel = all(_visivel(int((x & a.desfechos[p]).sum())) and _visivel(int((~x & a.desfechos[p]).sum()))
                  for p in partes)  # fmt: skip
    return {
        "empresa_anos": len(x),
        "companhias": companhias,
        "em_alerta": e1.conta(int(x.sum())),
        "eventos": e1.conta(int(y.sum())),
        "eventos_em_alerta": e1.conta(dentro) if visivel or conta[1] != JUNTOS else None,
        "taxa_em_alerta": dentro / int(x.sum()) if visivel and x.any() else None,
        "taxa_fora_de_alerta": fora / int((~x).sum()) if visivel and not x.all() else None,
    }


def _visivel(n: int) -> bool:
    return n == 0 or n >= MINIMO


# Com o total de eventos e de empresa-anos, a DR (ou o z e o erro) dá de volta uma contagem mascarada, também quando a
# conta é feita dentro dos estratos: onde a contagem não sai, estes não saem.
DEDUZEM = ("dr", "erro", "z", "intervalo_95")


def _sem_a_diferenca(forma: Mapping[str, Any], principal: Mapping[str, Any]) -> dict[str, Any]:
    """Uma forma sem a contagem que, menos a da principal, revelaria de 1 a 4 empresa-anos, e sem as taxas e a DR que a
    dariam de volta."""
    out = dict(forma)
    for total, parte in (("empresa_anos", "em_alerta"), ("eventos", "eventos_em_alerta")):
        if not all(isinstance(c[k], int) for c in (forma, principal) for k in (total, parte)):
            continue
        dentro = abs(principal[parte] - forma[parte])
        fora = abs((principal[total] - principal[parte]) - (forma[total] - forma[parte]))
        if not (_visivel(dentro) and _visivel(fora)):
            out |= dict.fromkeys((parte, "taxa_em_alerta", "taxa_fora_de_alerta", *DEDUZEM))
    return out


def _diferenca(valor: float, dist: np.ndarray, fatores: Mapping[str, float], visivel: bool = True) -> dict[str, Any]:
    r = _resumo(valor, dist, fatores)
    return {"diferenca" if k == "dr" else k: v if visivel or k == "estado" else None for k, v in r.items()}


def mede(u: pd.DataFrame, reamostragens: int, semente: int, fatores: Mapping[str, float]) -> tuple[list[str], dict]:
    """O cruzamento: a tabela das contas, as quatro formas da principal, o controle e a leitura. Nada sai se os decis ou
    o erro não forem os das funções da confirmação dos EUA, nem se uma escolha em aberto mudar a leitura (item 6c)."""
    a, contas = amostra(u), (*TABELA, *SO_FORMAS)
    todas = np.arange(len(u))
    dr, fora, taxa = medidas(a, contas, todas)
    dist, dist_taxa = reamostra(a, contas, reamostragens, semente)
    j = {c: k for k, c in enumerate(contas)}
    if problemas := confere_a_medida(u, a, dist[:, j[PRINCIPAL]], semente):
        return problemas, {}

    def celula(am: Amostra, c: Conta, valor: float, d: np.ndarray, de_fora: int) -> dict[str, Any]:
        contagens, resumo = _contagens(am, c, len(am.inicio)), _resumo(valor, d, fatores)
        if contagens["taxa_em_alerta"] is None:
            resumo |= dict.fromkeys(DEDUZEM)
        return {"regra": c[0], "desfecho": c[1], "comparacao": c[2], **contagens, "estratos_fora": int(de_fora),
                **resumo}  # fmt: skip

    tabela = [celula(a, c, dr[j[c]], dist[:, j[c]], fora[j[c]]) for c in TABELA]
    sem_escala = amostra(u[u.grupo.fillna("") != ESCALA].reset_index(drop=True))
    dr_se, fora_se, _ = medidas(sem_escala, [PRINCIPAL], np.arange(len(sem_escala.ex)))
    dist_se, _ = reamostra(sem_escala, [PRINCIPAL], reamostragens, semente)
    formas = [
        celula(a, PRINCIPAL, dr[j[PRINCIPAL]], dist[:, j[PRINCIPAL]], fora[j[PRINCIPAL]]),
        celula(sem_escala, PRINCIPAL, dr_se[0], dist_se[:, 0], fora_se[0]),
        *(celula(a, c, dr[j[c]], dist[:, j[c]], fora[j[c]]) for c in SO_FORMAS),
    ]
    por = {(c["regra"], c["desfecho"], c["comparacao"]): c for c in tabela}
    t = {d: k for k, d in enumerate(a.desfechos)}
    relativo = {d: float(dr[j[V1, d, DECIS]] / taxa[t[d]]) for d in (QUEDA, SO_AUMENTO)}
    with np.errstate(divide="ignore", invalid="ignore"):
        dist_relativa = {d: dist[:, j[V1, d, DECIS]] / dist_taxa[:, t[d]] for d in (QUEDA, SO_AUMENTO)}
    diferenca = _diferenca(relativo[QUEDA] - relativo[SO_AUMENTO],
                           dist_relativa[QUEDA] - dist_relativa[SO_AUMENTO], fatores)  # fmt: skip
    duas = [(r, QUEDA, JUNTAS) for r in (V1, BOBA)]
    contra = _diferenca(float(dr[j[duas[0]]] - dr[j[duas[1]]]), dist[:, j[duas[0]]] - dist[:, j[duas[1]]], fatores,
                        visivel=all(por[c]["dr"] is not None for c in duas))  # fmt: skip
    dentro, sem = [f["estado"] for f in formas], [por[V1, QUEDA, c]["estado"] for c in SEM_OS_DECIS]
    if faltam := escolhas_que_faltam(dentro, sem):
        return [f"{FALTA}: " + "; ".join(faltam)], {}
    controle = leitura_do_controle(por[PRINCIPAL]["estado"], por[CONTROLE]["estado"], relativo, diferenca["estado"])
    return [], {
        "leitura": {"principal": leitura_principal(dentro, sem), "controle": controle},
        "formas_da_principal": [
            {"forma": n, **_sem_a_diferenca(c, formas[0])} for n, c in zip(FORMAS, formas, strict=True)
        ],
        "controle": {"tamanho_relativo": relativo, "quedas_menos_aumentos": diferenca},
        "v1_menos_regra_boba_nas_quedas_sem_os_decis": contra,
        "medidas": {"celulas": tabela, "celulas_em_outros": 0, "celulas_suprimidas": 0},
    }


def experimento(
    estudo_1: pd.DataFrame,
    v2: pd.DataFrame,
    rep: pd.DataFrame,
    registrados: Mapping[str, Any],
    reamostragens: int,
    semente: int,
    replicas: int = REPLICAS,
    internas: int = INTERNAS,
    processos: int = 1,
) -> tuple[list[str], dict[str, Any], pd.DataFrame]:
    """O experimento inteiro, na ordem da ficha: as conferências, a calibração sem efeito e só então o cruzamento.
    Devolve os problemas (vazio: tudo bateu), o resultado agregado e a tabela por empresa-ano (fora do Git)."""
    problemas = [f"estudo 1: {p}" for p in e1.confere_estudo_1(estudo_1, registrados["estudo_1"])]
    problemas += confere_v2(v2, registrados["v2"]) + confere_contagem(rep, registrados["contagem"])
    if problemas:
        return problemas, {}, pd.DataFrame()
    u = junta(estudo_1, v2, rep)
    a = amostra(u)
    print(f"{ID}: as conferências batem; medindo o desvio de z sem efeito em {replicas} réplicas")
    calibracao = calibra(a, replicas, internas, semente, processos)
    print(f"{ID}: desvio de z sem efeito medido; cruzando o alerta com as republicações")
    problemas, medido = mede(u, reamostragens, semente, calibracao["fatores"])
    if problemas:
        return problemas, {}, pd.DataFrame()
    grupos = {g: int((u.grupo == g).sum()) for g in (QUEDA, SO_AUMENTO, ESCALA)}
    resultado = {
        "usa_desfecho": True,
        "exercicios": list(EXERCICIOS),
        "universo": {
            "avaliadas_pelo_v1": len(rep),
            "sem_a_dfp_seguinte_comparavel": int((rep.situacao != "ok").sum()),
            "empresa_anos": len(u),
            "companhias": len(a.inicio),
            "sem_alavancagem": e1.conta(int(np.isnan(a.alav).sum())),
            "em_alerta": {r: int(x.sum()) for r, x in a.regras.items()},
            "grupos": grupos,
        },
        "conferencias": {k: "bate" for k in ("entradas", "estudo_1_por_exercicio", "v2_por_exercicio",
                                             "contagem_das_republicacoes", "decis_e_erro_da_confirmacao_dos_eua")},
        "calibracao_sem_efeito": {**calibracao, "menor_efeito_visto_em_8_de_10": efeito_visivel(a, calibracao)},
        **medido,
    }  # fmt: skip
    return [], resultado, u.assign(decil=pa.decis(a.ex, a.alav))


def rodar(caminho_ficha: Path) -> int:
    ficha = registro.le(caminho_ficha)
    r, semente = int(ficha["reamostragens"]), int(ficha["semente"])
    inicio = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    entradas = ficha_br.entradas_vigentes(ficha)
    if problemas := reserva_br.confere_entradas(entradas):
        print(f"{ID}: as entradas locais não têm os SHA-256 da ficha; nada é lido: {problemas}")
        return 1
    estudo_1 = reserva_br.le_sinais_do_estudo_1()
    registrados = {
        "estudo_1": json.loads(e1.REGISTRADO.read_text(encoding="utf-8"))["taxa"]["nf"],
        "v2": json.loads(V2_REGISTRADO.read_text(encoding="utf-8"))["taxas"][e1.NF]["por_ano"],
        "contagem": json.loads(CONTAGEM.read_text(encoding="utf-8"))["contagem"],
    }
    rep = reserva_br.le_republicacoes(avaliadas(estudo_1))
    problemas, medido, por_empresa_ano = experimento(estudo_1, reserva_br.le_alertas_do_v2(), rep, registrados, r,
                                                     semente, processos=os.cpu_count() or 1)  # fmt: skip
    if problemas:
        print(f"{ID}: nenhum número sai: " + "; ".join(problemas))
        return 1
    resultado: dict[str, Any] = {"id": ID, "versao_da_ficha": VERSAO, "rotulo": ficha["rotulo"], **medido}
    resultado["execucao"] = e1._execucao(inicio, semente, r, {k: {"sha256": v} for k, v in entradas.items()})
    saida.grava_intermediario(por_empresa_ano, INTERMEDIARIA)
    destino = saida.grava(resultado, ficha_br.resultado_de(ficha))
    gera_documentos(relatorio_curto=False)
    print(f"{ID}: resultado gravado em {destino.relative_to(RAIZ)}")
    return 0


# ---- os documentos gerados do resultado (PT e EN) ----


def documento(res: Mapping[str, Any], lang: str) -> str:
    from chiocca.laboratorio.brasil import br_exp_002_textos as textos

    return textos.documento(res, lang)


def relatorio(res: Mapping[str, Any], lang: str) -> str:
    """O relatório curto, escrito depois do resultado, com os números do JSON; as afirmações que não são só números são
    conferidas no resultado (`premissas_da_leitura`)."""
    from chiocca.laboratorio.brasil import br_exp_002_textos as textos

    if falhas := textos.premissas_da_leitura(res):
        raise ValueError("a leitura do relatório não vale para este resultado: " + "; ".join(falhas))
    return textos.relatorio(res, lang)


def gera_documentos(resultado: Path | None = None, relatorio_curto: bool = True) -> list[Path]:
    caminho = resultado or ficha_br.RESULTADOS / f"{ID}-v{VERSAO}.json"
    res = json.loads(caminho.read_text(encoding="utf-8"))
    feitos = [saida.grava_documento(documento(res, lang), destino) for lang, destino in DOCUMENTOS.items()]
    if relatorio_curto:
        feitos += [saida.grava_documento(relatorio(res, lang), destino) for lang, destino in RELATORIOS.items()]
    return feitos


if __name__ == "__main__":
    if sys.argv[1:] == ["--documentos"]:
        for p in gera_documentos():
            print(p.relative_to(RAIZ))
    else:
        print(__doc__)
