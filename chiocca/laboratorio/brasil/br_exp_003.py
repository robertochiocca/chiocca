"""BR-EXP-003, versão 2: três candidatas para o v3, com 10% de alertas em cada exercício
(docs/laboratorio/brasil/BR-EXP-003-v2.json, aprovada por Roberto em 25/12/2026). Exploratório, não registrado.

As fórmulas, os 10% e a escolha em 2010 a 2016 são os da versão 1, escrita antes de o BR-EXP-002 rodar. A C1 e o R2a são
as funções do laboratório dos EUA (`us_exp_008.c1` e `us_exp_006_v2.r2a`), sem mudar nenhuma linha delas, sobre as
contas do mapa congelado; a D1 é `partes_da_d1`.

A ordem de `experimento`:
1. as conferências: as entradas pelo SHA-256, a execução limpa contra o estudo 1 (de 2010 a 2022) e as contagens de
   docs/republicacoes_numeros.json;
2. as listas de alerta das cinco regras, dadas entre todas as avaliadas de cada exercício, sem ler nenhuma queda do
   próprio exercício (o histórico só usa republicação de exercício anterior);
3. a escolha: a maior precisão nas quedas de 2010 a 2016;
4. a medida única, em 2018 a 2022: só a lista da escolhida e as das duas regras a vencer chegam a `mede`.

As leituras (`leitura`): "vence" com as três condições; "acrescenta" (a escolhida não venceu o histórico de
republicações) com a (1), a (2) e a (1) refeita só com as companhias que nunca republicaram antes; senão, nenhuma.

`--simular` calcula, antes de rodar, a chance de cada leitura com republicações sorteadas por nós. Ele não lê nenhuma
republicação: usa as listas de alerta das candidatas, a alavancagem e as contagens já publicadas.

Uso: python -m chiocca.laboratorio.brasil BR-EXP-003 --versao 2 --rodar
     python -m chiocca.laboratorio.brasil.br_exp_003 --simular      (grava a simulação que vai para a ficha)
     python -m chiocca.laboratorio.brasil.br_exp_003 --documentos
"""

from __future__ import annotations

import json
import math
import os
import sys
from collections.abc import Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from fractions import Fraction
from multiprocessing import get_context
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from chiocca import sinais_amostra
from chiocca.base import RAIZ
from chiocca.laboratorio import ficha_br, registro, reserva_br, saida
from chiocca.laboratorio.brasil import br_exp_001 as e1
from chiocca.laboratorio.brasil import br_exp_002 as e2
from chiocca.laboratorio.eua import poder_alerta as pa
from chiocca.laboratorio.eua import us_exp_005 as e5
from chiocca.laboratorio.eua import us_exp_006_v2 as e6
from chiocca.laboratorio.eua import us_exp_008 as e8
from chiocca.v2 import republicacoes

ID, VERSAO = "BR-EXP-003", 2
EXERCICIOS = range(2010, 2023)
ESCOLHA, INTERVALO, MEDIDA = (2010, 2016), 2017, (2018, 2022)
C1, R2A, D1 = "c1", "r2a", "d1"
CANDIDATAS = (R2A, C1, D1)  # na ordem do desempate: primeiro a que junta menos sinais
BOBA, HISTORICO = "regra_boba", "historico"
A_VENCER = (BOBA, HISTORICO)
PARTES = ("J", "F", "R", "L")
QUEDA, SO_AUMENTO, JUNTOS = e2.QUEDA, e2.SO_AUMENTO, e2.JUNTOS
DESFECHOS = (QUEDA, JUNTOS, SO_AUMENTO)
VENCE, ACRESCENTA, NENHUMA = "vence", "acrescenta", "nenhuma"
LEITURAS = (VENCE, ACRESCENTA, NENHUMA)
LIMITE_DE_Z = 1.645  # DR ÷ erro, como a ficha escreve
PERCENTIL_INFERIOR = republicacoes.PERCENTIL_INFERIOR  # o limite inferior unilateral de 95%
CHAVE = e1.CHAVE
CONTAGEM = e2.CONTAGEM
INTERMEDIARIA = f"{ID}-v{VERSAO}_empresa_anos.csv"
DOCUMENTOS = {
    "pt": ficha_br.RESULTADOS / f"{ID}-v{VERSAO}.md",
    "en": ficha_br.RESULTADOS_EN / f"{ID}-v{VERSAO}.md",
}
RELATORIOS = {"pt": ficha_br.RELATORIOS / f"{ID}-v{VERSAO}.md", "en": ficha_br.RELATORIOS_EN / f"{ID}-v{VERSAO}.md"}

# A simulação que vai para a ficha
SIMULACAO = ficha_br.PASTA / "simulacoes" / f"{ID}-v{VERSAO}.json"
EFEITOS = (1.0, 2.0, 2.5, 3.0)
SIMULACOES, REAMOSTRAGENS_DA_SIMULACAO, LOTE = 2000, 1000, 250


# ---- as candidatas, testadas com dados sintéticos ----


def _acima(x: float | None) -> float:
    """O valor negativo, ou o que não dá para calcular, conta como zero."""
    return 0.0 if x is None else max(0.0, x)


def _alem(saldo: float | None, saldo1: float | None, fluxo: float | None, fluxo1: float | None) -> float | None:
    """Em reais: (saldo em t − em t−1) − saldo em t−1 × crescimento do fluxo. É a conta do F e a do R."""
    g = e6._cresce(fluxo, fluxo1)
    return None if saldo is None or saldo1 is None or g is None else (saldo - saldo1) - saldo1 * g


def _divida(c: e1.Contas) -> float | None:
    cp, lp = c["emprestimos_cp"], c["emprestimos_lp"]
    return None if cp is None or lp is None else cp + lp


def partes_da_d1(t: e1.Contas, t1: e1.Contas, taxa_cdi: float | None) -> dict[str, float] | None:
    """J, F, R e L em reais, com o valor negativo como zero; None sem o lucro líquido ou o caixa operacional."""
    lucro, caixa, despesa = t["lucro_liquido"], t["caixa_operacional"], t["despesas_financeiras"]
    if lucro is None or caixa is None:
        return None
    d, d1_ = _divida(t), _divida(t1)
    falta = despesa is None or taxa_cdi is None or d is None or d1_ is None
    j = _acima(None if falta else abs(despesa) - taxa_cdi * (d + d1_) / 2)  # type: ignore[arg-type,operator]
    f = _acima(_alem(t["fornecedores"], t1["fornecedores"], t["custo_vendas"], t1["custo_vendas"]))
    r = _acima(_alem(t["contas_a_receber"], t1["contas_a_receber"], t["receita_liquida"], t1["receita_liquida"]))
    return {"J": j, "F": f, "R": r, "L": _acima(lucro - caixa + f - r)}


def _numero(x: float | None) -> float:
    return math.nan if x is None else float(x)


def linha_das_contas(e: e1.EmpresaAno) -> dict[str, float]:
    """O R2a, a D1 e as quatro partes dela (em reais) de uma empresa-ano; NaN sem valor."""
    partes, medio = partes_da_d1(e.t, e.t1, e.taxa_cdi), e6._medio(e.t, e.t1)
    d1 = None if partes is None or medio is None else sum(partes.values()) / medio
    return {R2A: _numero(e6.r2a(e.t, e.t1)), D1: _numero(d1),
            **{p: math.nan if partes is None else partes[p] for p in PARTES}}  # fmt: skip


# ---- o orçamento, o histórico e as listas ----


def orcamento(n: int) -> int:
    """⌈10% × n⌉, em inteiros."""
    return -(-n // 10)


def no_orcamento(ex: np.ndarray, valor: np.ndarray, alav: np.ndarray, codigo: np.ndarray) -> np.ndarray:
    """Em alerta, em cada exercício, as ⌈10% × n⌉ primeiras: o maior valor, depois a maior alavancagem, depois o menor
    código da CVM; sem valor, nunca."""
    out = np.zeros(len(ex), dtype=bool)
    desempate = -np.nan_to_num(np.asarray(alav, dtype=float), nan=-np.inf)
    for a in np.unique(ex):
        i = np.flatnonzero(ex == a)
        com = i[~np.isnan(valor[i])]
        ordem = np.lexsort((codigo[com], desempate[com], -valor[com]))
        out[com[ordem[: orcamento(len(i))]]] = True
    return out


def historico(ex: np.ndarray, codigo: np.ndarray, republicada: np.ndarray) -> np.ndarray:
    """A companhia já republicou algum exercício anterior da janela? A republicação de t−1 aparece no comparativo da DFP
    de t, na versão pública no corte de t: a do próprio exercício nunca conta."""
    primeira: dict[int, int] = {}
    for a, c in zip(ex[republicada].tolist(), codigo[republicada].tolist(), strict=True):
        primeira[c] = min(a, primeira.get(c, a))
    return np.array([primeira.get(c, a) < a for a, c in zip(ex.tolist(), codigo.tolist(), strict=True)], dtype=bool)


def _colunas(u: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    return u.exercicio.to_numpy(np.int64), u.alavancagem.to_numpy(float), u.codigo.to_numpy(np.int64)


def listas(u: pd.DataFrame, regras: Sequence[str] = (*CANDIDATAS, *A_VENCER)) -> dict[str, np.ndarray]:
    """O alerta de cada regra entre todas as avaliadas do exercício. O histórico põe primeiro quem já republicou, e o
    desempate pela alavancagem ordena cada parte."""
    ex, alav, codigo = _colunas(u)
    valor = {BOBA: alav}
    if HISTORICO in regras:
        valor[HISTORICO] = u.ja_republicou.to_numpy(float)
    return {r: no_orcamento(ex, valor[r] if r in valor else u[r].to_numpy(float), alav, codigo) for r in regras}


# ---- a escolha e a medida ----


def precisao(alerta: np.ndarray, y: np.ndarray) -> Fraction | None:
    """Os eventos em alerta ÷ as empresa-anos em alerta, exata, para o empate ser empate."""
    n = int(alerta.sum())
    return Fraction(int((alerta & y).sum()), n) if n else None


def escolhe(precisoes: Mapping[str, Fraction | None]) -> str:
    """A de maior precisão; no empate, a que junta menos sinais (a ordem de `CANDIDATAS`)."""
    valores = {c: Fraction(-1) if (p := precisoes[c]) is None else p for c in CANDIDATAS}
    return max(CANDIDATAS, key=lambda c: (valores[c], -CANDIDATAS.index(c)))


def leitura(dentro: bool, acima_da_boba: bool, acima_do_historico: bool, dentro_so_novas: bool) -> str:
    """As leituras da ficha, pelas três condições e pela (1) refeita só com as companhias que nunca republicaram
    antes."""
    if dentro and acima_da_boba and acima_do_historico:
        return VENCE
    if dentro and acima_da_boba and dentro_so_novas:
        return ACRESCENTA
    return NENHUMA


def amostra(u: pd.DataFrame, regras: Mapping[str, np.ndarray], linhas: np.ndarray) -> e2.Amostra:
    """As empresa-anos pedidas (já na ordem da companhia e da data), com as regras e os desfechos."""
    s = u.iloc[linhas]
    cd = s.codigo.to_numpy(np.int64)
    inicio = np.flatnonzero(np.r_[True, cd[1:] != cd[:-1]])
    if len(set(cd[inicio].tolist())) != len(inicio):
        raise ValueError("as empresa-anos de uma companhia não estão juntas")
    grupo = s.grupo.fillna("").to_numpy(str)
    y = {QUEDA: grupo == QUEDA, SO_AUMENTO: grupo == SO_AUMENTO}
    return e2.Amostra(
        ex=s.exercicio.to_numpy(np.int64),
        alav=s.alavancagem.to_numpy(float),
        regras={r: x[linhas] for r, x in regras.items()},
        desfechos={**y, JUNTOS: y[QUEDA] | y[SO_AUMENTO]},
        inicio=inicio,
        tamanho=np.diff(np.r_[inicio, len(cd)]),
    )


def nos_decis(a: e2.Amostra, regra: str, desfecho: str, reamostragens: int, semente: int) -> dict[str, Any]:
    """A condição (1): a DR dentro dos decis de alavancagem, com o erro do bootstrap por companhia que refaz os decis, e
    z = DR ÷ erro contra 1,645, sem fator de escala. É a conta da confirmação dos EUA, a mesma do BR-EXP-002."""
    conta = [(regra, desfecho, e2.DECIS)]
    dr, fora, _ = e2.medidas(a, conta, np.arange(len(a.ex)))
    dist, _ = e2.reamostra(a, conta, reamostragens, semente)
    erro = float(np.nanstd(dist[:, 0], ddof=1)) if np.isfinite(dist[:, 0]).sum() > 1 else math.nan
    ok = math.isfinite(dr[0]) and math.isfinite(erro) and erro > 0
    z = float(dr[0]) / erro if ok else None
    return {"dr": float(dr[0]) if ok else None, "erro": erro if ok else None, "z": z,
            "decis_fora": int(fora[0]), "passa": z is not None and z >= LIMITE_DE_Z}  # fmt: skip


def precisoes_reamostradas(a: e2.Amostra, desfecho: str, reamostragens: int, semente: int) -> dict[str, np.ndarray]:
    """A precisão de cada regra em cada reamostragem, no mesmo sorteio de companhias para todas (e o mesmo da DR)."""
    pesos = republicacoes.pesos_do_sorteio(np.random.default_rng(semente), len(a.inicio), reamostragens)
    y, out = a.desfechos[desfecho], {}
    for r, x in a.regras.items():
        n = pesos @ np.add.reduceat(x.astype(float), a.inicio)
        certos = pesos @ np.add.reduceat((x & y).astype(float), a.inicio)
        out[r] = np.divide(certos, n, out=np.full(reamostragens, math.nan), where=n > 0)
    return out


def contra(a: e2.Amostra, escolhida: str, desfecho: str, reamostragens: int, semente: int) -> dict[str, dict[str, Any]]:
    """As condições (2) e (3): a precisão da escolhida menos a de cada regra a vencer e o limite inferior unilateral de
    95% dela (o percentil 5 das reamostragens)."""
    dist, y = precisoes_reamostradas(a, desfecho, reamostragens, semente), a.desfechos[desfecho]
    minha, out = precisao(a.regras[escolhida], y), {}
    for r in A_VENCER:
        dela = precisao(a.regras[r], y)
        limite = float(np.nanpercentile(dist[escolhida] - dist[r], PERCENTIL_INFERIOR))
        ok = minha is not None and dela is not None and math.isfinite(limite)
        out[r] = {"diferenca": float(minha - dela) if ok else None,  # type: ignore[operator]
                  "limite_inferior": limite if ok else None, "passa": ok and limite > 0}  # fmt: skip
    return out


# ---- as contagens, com a máscara ----


def _companhias(a: e2.Amostra) -> int:
    return len(a.inicio)


def celula(a: e2.Amostra, regra: str, desfecho: str, total_visivel: bool = True) -> dict[str, Any]:
    """As contagens de uma regra num período: a precisão, os alarmes por acerto, a parte dos eventos em alerta e a taxa
    de base. De 1 a 4 eventos aparecem como "menos de 5", e o que os revelaria fica ausente."""
    c = e2._contagens(a, (regra, desfecho, e2.DECIS), _companhias(a))
    x, y = a.regras[regra], a.desfechos[desfecho]
    certos, em_alerta, eventos = int((x & y).sum()), int(x.sum()), int(y.sum())
    visivel = c["taxa_em_alerta"] is not None
    return {
        "regra": regra,
        "desfecho": desfecho,
        "companhias": c["companhias"],
        "empresa_anos": c["empresa_anos"],
        "em_alerta": c["em_alerta"],
        "eventos": c["eventos"] if total_visivel else None,
        "eventos_em_alerta": c["eventos_em_alerta"],
        "precisao": c["taxa_em_alerta"],
        "alarmes_por_acerto": (em_alerta - certos) / certos if visivel and certos else None,
        "parte_dos_eventos": certos / eventos if visivel and total_visivel and eventos else None,
        "taxa_de_base": eventos / len(y) if total_visivel and e2._visivel(eventos) else None,
    }


def totais_visiveis(u: pd.DataFrame) -> dict[tuple[int, int], dict[str, bool]]:
    """Que totais podem sair, em cada período. O docs/republicacoes_numeros.json já publica as republicações de cada
    exercício e cada grupo em 2010 a 2022: com ele, os totais dos dois períodos dão os de 2017 e os erros de escala. Se
    alguma dessas nove contagens for de 1 a 4, o total dos aumentos não sai; e o das quedas não sai se ela ou o resto
    das republicações do período, ou de 2017, for."""
    ok = u[u.situacao == "ok"]
    n = {p: {g: int((ok[ok.exercicio.between(*p)].grupo == g).sum()) for g in (QUEDA, SO_AUMENTO, e2.ESCALA)}
         for p in (ESCOLHA, (INTERVALO, INTERVALO), MEDIDA)}  # fmt: skip
    quedas = {p: e2._visivel(c[QUEDA]) and e2._visivel(c[SO_AUMENTO] + c[e2.ESCALA]) for p, c in n.items()}
    todas = all(e2._visivel(x) for c in n.values() for x in c.values())
    do_intervalo = quedas[INTERVALO, INTERVALO]
    return {p: {QUEDA: quedas[p] and (do_intervalo or p == MEDIDA), SO_AUMENTO: todas, JUNTOS: todas}
            for p in (ESCOLHA, MEDIDA)}  # fmt: skip


def _tabela(celulas: list[dict[str, Any]]) -> dict[str, Any]:
    return {"celulas": celulas, "celulas_em_outros": 0, "celulas_suprimidas": 0}


# ---- a escolha e a medida única ----


def linhas_de(u: pd.DataFrame, periodo: tuple[int, int]) -> np.ndarray:
    """As empresa-anos do período com a DFP seguinte comparável: as que entram na medida."""
    return np.flatnonzero((u.exercicio.between(*periodo) & (u.situacao == "ok")).to_numpy(bool))


def faz_a_escolha(u: pd.DataFrame, alertas: Mapping[str, np.ndarray]) -> tuple[str, dict[str, Any]]:
    """A escolhida, pela precisão nas quedas de 2010 a 2016, e a tabela das cinco regras nesse período."""
    a = amostra(u, alertas, linhas_de(u, ESCOLHA))
    escolhida = escolhe({c: precisao(a.regras[c], a.desfechos[QUEDA]) for c in CANDIDATAS})
    visiveis = totais_visiveis(u)[ESCOLHA]
    celulas = [celula(a, r, d, visiveis[d]) for d in DESFECHOS for r in (*CANDIDATAS, *A_VENCER)]
    return escolhida, {"exercicios": list(ESCOLHA), "escolhida": escolhida, "medidas": _tabela(celulas)}


def confere_a_medida(u: pd.DataFrame, a: e2.Amostra, regra: str, erro: float, reamostragens: int,
                     semente: int) -> list[str]:  # fmt: skip
    """Os decis e o erro da condição (1) são os das funções da confirmação dos EUA, na mesma amostra e no mesmo
    sorteio."""
    out = []
    if not np.array_equal(pa.decis(a.ex, a.alav), e5.decis(u, "alavancagem")):
        out.append("os decis não são os de us_exp_005.decis")
    esperado = pa.erro_bootstrap(a.ex, a.alav, {regra: a.regras[regra]}, a.desfechos[QUEDA], a.inicio, a.tamanho,
                                 reamostragens, np.random.default_rng(semente))[regra]  # fmt: skip
    if not math.isclose(erro, esperado, rel_tol=1e-12):
        out.append("o erro não é o de poder_alerta.erro_bootstrap")
    return out


def mede(
    u: pd.DataFrame, alertas: Mapping[str, np.ndarray], escolhida: str, reamostragens: int, semente: int
) -> tuple[list[str], dict[str, Any]]:
    """A medida única em 2018 a 2022: só a escolhida e as duas regras a vencer. Uma lista de outra candidata é recusada
    antes de qualquer conta."""
    if set(alertas) != {escolhida, *A_VENCER}:
        raise ValueError("a medida única só recebe a escolhida e as duas regras a vencer")
    linhas = linhas_de(u, MEDIDA)
    a = amostra(u, alertas, linhas)
    dentro = nos_decis(a, escolhida, QUEDA, reamostragens, semente)
    if dentro["erro"] is not None:
        s = u.iloc[linhas].reset_index(drop=True)
        if problemas := confere_a_medida(s, a, escolhida, dentro["erro"], reamostragens, semente):
            return problemas, {}
    diferencas = contra(a, escolhida, QUEDA, reamostragens, semente)
    novas = amostra(u, alertas, linhas[~u.ja_republicou.to_numpy(bool)[linhas]])
    so_novas = nos_decis(novas, escolhida, QUEDA, reamostragens, semente)
    condicoes = {
        "1_dentro_dos_decis": dentro["passa"],
        "2_acima_da_regra_boba": diferencas[BOBA]["passa"],
        "3_acima_do_historico": diferencas[HISTORICO]["passa"],
        "a_1_so_entre_as_que_nunca_republicaram": so_novas["passa"],
    }
    visiveis = totais_visiveis(u)[MEDIDA]
    celulas = [celula(a, r, d, visiveis[d]) for d in DESFECHOS for r in (escolhida, *A_VENCER)]
    por = {(c["regra"], c["desfecho"]): c for c in celulas}
    principal = por[escolhida, QUEDA]
    descricao = {
        d: {
            "dentro_dos_decis": sem_o_que_revela(
                nos_decis(a, escolhida, d, reamostragens, semente), por[escolhida, d]
            ),
            "contra": {r: sem_o_que_revela(m, por[escolhida, d], por[r, d])
                       for r, m in contra(a, escolhida, d, reamostragens, semente).items()},
        }
        for d in (JUNTOS, SO_AUMENTO)
    }  # fmt: skip
    return [], {
        "leitura": leitura(*condicoes.values()),
        "condicoes": condicoes,
        "medida": {
            "exercicios": list(MEDIDA),
            "dentro_dos_decis": sem_o_que_revela(dentro, principal),
            "contra": {r: sem_o_que_revela(d, principal, por[r, QUEDA]) for r, d in diferencas.items()},
            "so_as_que_nunca_republicaram": _so_as_novas(novas, escolhida, so_novas, a),
            "como_descricao": descricao,
            "medidas": _tabela(celulas),
        },
    }


def sem_o_que_revela(medida: Mapping[str, Any], *celulas: Mapping[str, Any]) -> dict[str, Any]:
    """A medida sem os números que dariam de volta uma contagem escondida; se passa ou não, fica."""
    if all(c["precisao"] is not None and c["eventos"] is not None for c in celulas):
        return dict(medida)
    return {k: v if k in ("passa", "decis_fora") else None for k, v in medida.items()}


def _so_as_novas(novas: e2.Amostra, escolhida: str, medida: Mapping[str, Any], todas: e2.Amostra) -> dict[str, Any]:
    """A escolhida só entre as companhias que nunca republicaram antes: as contagens e a condição (1). Sai sem o que,
    por diferença com a medida principal, revelaria de 1 a 4 empresa-anos ou quedas."""
    c = celula(novas, escolhida, QUEDA)
    x, y = todas.regras[escolhida], todas.desfechos[QUEDA]
    dela, dela_y = novas.regras[escolhida], novas.desfechos[QUEDA]
    restos = (
        int(x.sum() - dela.sum()),
        int((~x).sum() - (~dela).sum()),
        int((x & y).sum() - (dela & dela_y).sum()),
        int((~x & y).sum() - (~dela & dela_y).sum()),
    )
    if not all(e2._visivel(n) for n in restos):
        c |= dict.fromkeys(("em_alerta", "eventos", "eventos_em_alerta", "precisao", "alarmes_por_acerto",
                            "parte_dos_eventos", "taxa_de_base"))  # fmt: skip
    return {**c, **sem_o_que_revela(medida, c)}


# ---- a tabela e as conferências ----


LerContas = e1.LerContas


def execucao_limpa(
    meta: pd.DataFrame, ler_contas: LerContas, registrado: Mapping[str, Mapping[str, int]], estudo_1: pd.DataFrame
) -> tuple[list[str], pd.DataFrame]:
    """Os sinais do v1 e as contas de t e de t−1 de cada empresa-ano, de 2010 a 2022, conferidos contra o estudo 1 por
    exercício e empresa-ano por empresa-ano, e o R2a, a D1 e as partes dela nas avaliadas."""
    s, leituras = e1.execucao_limpa(meta, ler_contas, EXERCICIOS)
    s, _ = sinais_amostra.alertas(s)
    do_periodo = {a: n for a, n in registrado.items() if int(a) in EXERCICIOS}
    problemas = e1.confere_estudo_1(s, do_periodo)
    problemas += e1.confere_empresa_a_empresa(s, estudo_1[estudo_1.exercicio.isin(list(EXERCICIOS))])
    if problemas:
        return [f"a execução limpa contra o estudo 1: {p}" for p in problemas], pd.DataFrame()
    universo = e1.universo_da_ficha(s)
    eas = [leituras[k] for k in universo]
    if any(e is None for e in eas):
        return ["uma empresa-ano avaliada sem as leituras do plano não financeiro"], pd.DataFrame()
    u = s.iloc[universo][[*CHAVE, "TATA", "DSRI", "dpo"]].reset_index(drop=True)
    contas = pd.DataFrame([linha_das_contas(e) for e in eas if e is not None])
    return [], pd.concat([u, contas], axis=1)


def tabela(limpa: pd.DataFrame, estudo_1: pd.DataFrame) -> pd.DataFrame:
    """Uma linha por empresa-ano avaliada, na ordem da companhia e da data: as três candidatas e a alavancagem do
    estudo 1. Nenhum desfecho entra aqui."""
    alav = estudo_1[[*CHAVE, "alavancagem"]]
    t = limpa.merge(alav, on=CHAVE, how="left", validate="one_to_one", indicator=True)
    if (t["_merge"] != "both").any():
        raise SystemExit(f"{ID}: empresa-ano avaliada fora do resultado do estudo 1")
    t = t.assign(**{C1: e8.c1(t)}, codigo=t.cd_cvm.astype(int)).drop(columns="_merge")
    return t.sort_values(["codigo", "dt_refer"], kind="stable").reset_index(drop=True)


def com_as_republicacoes(t: pd.DataFrame, rep: pd.DataFrame) -> pd.DataFrame:
    """A tabela com a situação da DFP seguinte, o grupo da republicação e se a companhia já tinha republicado."""
    u = t.merge(rep[[*CHAVE, "situacao", "republicada", "grupo"]], on=CHAVE, how="left", validate="one_to_one")
    if u.situacao.isna().any():
        raise SystemExit(f"{ID}: empresa-ano avaliada sem a situação da DFP seguinte")
    sim = (u.situacao == "ok").to_numpy(bool) & u.republicada.astype("boolean").fillna(False).to_numpy(bool)
    ex, _, codigo = _colunas(u)
    return u.assign(ja_republicou=historico(ex, codigo, sim))


def experimento(
    limpa: pd.DataFrame,
    estudo_1: pd.DataFrame,
    rep: pd.DataFrame,
    contagem: Mapping[str, Any],
    reamostragens: int,
    semente: int,
) -> tuple[list[str], dict[str, Any], pd.DataFrame]:
    """As listas, a escolha e a medida única. Devolve os problemas (vazio: tudo bateu), o resultado agregado e a tabela
    por empresa-ano, sem a republicação do próprio exercício (fora do Git)."""
    if problemas := e2.confere_contagem(rep, contagem):
        return problemas, {}, pd.DataFrame()
    t = tabela(limpa, estudo_1)
    u = com_as_republicacoes(t, rep)
    alertas = listas(u)
    escolhida, escolha = faz_a_escolha(u, alertas)
    print(f"{ID}: a escolhida em {ESCOLHA[0]} a {ESCOLHA[1]} é {escolhida}; a medida única, só dela")
    so_dela = {r: alertas[r] for r in (escolhida, *A_VENCER)}
    problemas, medido = mede(u, so_dela, escolhida, reamostragens, semente)
    if problemas:
        return problemas, {}, pd.DataFrame()
    ok = u.situacao == "ok"
    universo = [{"exercicio": int(a), "avaliadas": len(g), "orcamento": orcamento(len(g)),
                 "com_a_medida": int(ok[g.index].sum()), "ja_republicaram": e1.conta(int(g.ja_republicou.sum()))}
                for a, g in u.groupby("exercicio")]  # fmt: skip
    partes = {p: e1.conta(int((u[p] > 0).sum())) for p in PARTES}
    resultado = {
        "usa_desfecho": True,
        "exercicios": [EXERCICIOS.start, EXERCICIOS.stop - 1],
        "universo": {
            "empresa_anos": len(u),
            "companhias": int(u.codigo.nunique()),
            "com_a_medida": int(ok.sum()),
            "sem_alavancagem": e1.conta(int(u.alavancagem.isna().sum())),
            "por_exercicio": universo,
            "sem_valor": {c: e1.conta(int(u[c].isna().sum())) for c in CANDIDATAS},
            "partes_da_d1_acima_de_zero": partes,
        },
        "conferencias": {k: "bate" for k in ("entradas", "estudo_1", "contagem_das_republicacoes",
                                             "decis_e_erro_da_confirmacao_dos_eua")},
        "escolha": escolha,
        **medido,
    }  # fmt: skip
    colunas = [*CHAVE, "alavancagem", *CANDIDATAS, *PARTES, "ja_republicou"]
    guardada = u[colunas].assign(**{f"alerta_{r}": x for r, x in alertas.items()})
    return [], resultado, guardada


def _entradas_da_ficha(caminho: Path) -> tuple[dict[str, Any], dict[str, str]]:
    ficha = registro.le(caminho)
    entradas = ficha_br.entradas_vigentes(ficha)
    if problemas := reserva_br.confere_entradas(entradas):
        raise SystemExit(f"{ID}: as entradas locais não têm os SHA-256 da ficha; nada é lido: {problemas}")
    return ficha, entradas


def _limpa() -> tuple[pd.DataFrame, pd.DataFrame]:
    """A execução limpa sobre a base, só pela reserva do Brasil, e o resultado do estudo 1."""
    estudo_1 = reserva_br.le_sinais_do_estudo_1()
    registrado = json.loads(e1.REGISTRADO.read_text(encoding="utf-8"))["taxa"]["nf"]
    problemas, limpa = execucao_limpa(reserva_br.le_empresa_ano(), reserva_br.le_contas, registrado, estudo_1)
    if problemas:
        raise SystemExit(f"{ID}: uma conferência não bateu; nada é medido: {'; '.join(problemas)}")
    return limpa, estudo_1


def rodar(caminho_ficha: Path) -> int:
    inicio = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    ficha, entradas = _entradas_da_ficha(caminho_ficha)
    r, semente = int(ficha["reamostragens"]), int(ficha["semente"])
    limpa, estudo_1 = _limpa()
    rep = reserva_br.le_republicacoes(limpa[CHAVE])
    contagem = json.loads(CONTAGEM.read_text(encoding="utf-8"))["contagem"]
    problemas, medido, por_empresa_ano = experimento(limpa, estudo_1, rep, contagem, r, semente)
    if problemas:
        print(f"{ID}: uma conferência não bateu; nada é medido: {'; '.join(problemas)}")
        return 1
    resultado: dict[str, Any] = {"id": ID, "versao_da_ficha": VERSAO, "rotulo": ficha["rotulo"], **medido}
    resultado["execucao"] = e1._execucao(inicio, semente, r, {k: {"sha256": v} for k, v in entradas.items()})
    saida.grava_intermediario(por_empresa_ano, INTERMEDIARIA)
    destino = saida.grava(resultado, ficha_br.resultado_de(ficha))
    gera_documentos(relatorio_curto=False)
    print(f"{ID}: resultado gravado em {destino.relative_to(RAIZ)}")
    return 0


# ---- a simulação de antes de rodar: a chance de cada leitura ----


def taxas_da_simulacao(contagem: Mapping[str, Any]) -> tuple[dict[int, dict[str, float]], float]:
    """Das contagens já publicadas: a taxa de quedas e a das outras republicações em cada exercício (as republicações do
    exercício, com a parte das quedas em 2010 a 2012 e em 2013 a 2022) e quantas vezes mais republica quem republicou o
    exercício anterior."""
    todas, depois = contagem["de_2010_a_2022"], contagem["de_2013_a_2022"]
    parte_depois = depois["grupos"][QUEDA] / depois["republicacoes"]
    parte_antes = (todas["grupos"][QUEDA] - depois["grupos"][QUEDA]) / (
        todas["republicacoes"] - depois["republicacoes"]
    )
    taxas = {}
    for a, n in contagem["por_exercicio"].items():
        taxa = n["republicacoes"] / n["comparadas"]
        parte = parte_depois if int(a) >= depois["exercicios"][0] else parte_antes
        taxas[int(a)] = {QUEDA: taxa * parte, "outras": taxa * (1 - parte)}
    p = contagem["persistencia"]
    return taxas, p["taxa_se_republicada_antes"] / p["taxa_se_nao_republicada_antes"]


COLUNAS_DA_ESTRUTURA = ("exercicio", "codigo", "alavancagem", "comparavel", *CANDIDATAS, BOBA)


def estrutura(t: pd.DataFrame, comparaveis: pd.DataFrame) -> pd.DataFrame:
    """As empresa-anos da simulação, na ordem da companhia e da data: a alavancagem, se há a DFP seguinte comparável e
    os alertas das três candidatas e da regra boba. Nenhuma republicação entra aqui."""
    if set(comparaveis.columns) != set(CHAVE) or {"republicada", "grupo", "ja_republicou"} & set(t.columns):
        raise ValueError("a estrutura da simulação não recebe nenhuma republicação")
    alertas = listas(t, (*CANDIDATAS, BOBA))
    chaves = pd.MultiIndex.from_frame(comparaveis[CHAVE].astype(str))
    ha = pd.MultiIndex.from_frame(t[CHAVE].astype(str)).isin(chaves)
    e = pd.DataFrame({"exercicio": t.exercicio, "codigo": t.codigo, "alavancagem": t.alavancagem, "comparavel": ha})
    return e.assign(**alertas)[list(COLUNAS_DA_ESTRUTURA)]


def sorteia(
    e: pd.DataFrame,
    alerta: np.ndarray,
    efeito: float,
    taxas: Mapping[int, Mapping[str, float]],
    razao: float,
    k: int,
    rng: np.random.Generator,
) -> tuple[np.ndarray, np.ndarray]:
    """As quedas e o histórico de k simulações (uma por coluna). Exercício por exercício, a chance é `razao` vezes maior
    para quem já republicou na simulação e, na queda, `efeito` vezes maior para quem está em alerta; a média do
    exercício é a taxa publicada."""
    ex, comparavel = e.exercicio.to_numpy(np.int64), e.comparavel.to_numpy(bool)
    companhias, cia = np.unique(e.codigo.to_numpy(np.int64), return_inverse=True)
    ja = np.zeros((len(companhias), k), dtype=bool)
    quedas, antes = np.zeros((len(e), k), dtype=bool), np.zeros((len(e), k), dtype=bool)
    for a in np.unique(ex):
        i = np.flatnonzero(ex == a)
        antes[i] = ja[cia[i]]
        com = i[comparavel[i]]
        peso = np.where(antes[com], razao, 1.0)
        queda = peso * np.where(alerta[com], efeito, 1.0)[:, None]
        queda *= taxas[int(a)][QUEDA] / queda.mean(axis=0)
        outra = peso * taxas[int(a)]["outras"] / peso.mean(axis=0)
        if (queda + outra).max() > 1:
            raise ValueError("o efeito pedido passa de 100% de chance")
        u = rng.random((len(com), k))
        quedas[com] = u < queda
        linha, coluna = np.nonzero(u < queda + outra)
        ja[cia[com[linha]], coluna] = True
    return quedas, antes


def alerta_do_historico(e: pd.DataFrame, antes: np.ndarray) -> np.ndarray:
    """A lista do histórico em cada simulação, como `listas`: em cada exercício, primeiro quem já republicou e, em cada
    parte, a maior alavancagem."""
    ex, alav, codigo = _colunas(e)
    out = np.zeros(antes.shape, dtype=bool)
    for a in np.unique(ex):
        i = np.flatnonzero(ex == a)
        i = i[np.lexsort((codigo[i], -np.nan_to_num(alav[i], nan=-np.inf)))]
        k, h = orcamento(len(i)), antes[i]
        out[i] = np.where(h, np.cumsum(h, axis=0) <= k, np.cumsum(~h, axis=0) + h.sum(axis=0) <= k)
    return out


class Decis:
    """Os decis de cada reamostragem de companhias, como `poder_alerta.decis`, com as empresa-anos já ordenadas pela
    alavancagem dentro do exercício: só os tamanhos mudam (um teste confere que a DR é a mesma)."""

    def __init__(self, ex: np.ndarray, alav: np.ndarray, cia: np.ndarray) -> None:
        self.linhas = np.lexsort((alav, ex))
        if np.isnan(alav).any():
            raise ValueError("a simulação só recebe empresa-anos com a alavancagem")
        self.cia = cia[self.linhas]
        anos = ex[self.linhas]
        self.blocos = np.flatnonzero(np.r_[True, anos[1:] != anos[:-1]])
        self.do_tamanho: dict[int, np.ndarray] = {}

    def _decis(self, n: int) -> np.ndarray:
        if n not in self.do_tamanho:
            self.do_tamanho[n] = pa.decis(np.zeros(n, dtype=np.int64), np.arange(n, dtype=float))
        return self.do_tamanho[n]

    def reamostra(self, vezes: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """As linhas (com repetição) e o decil de cada uma, para quantas vezes cada companhia saiu."""
        w = vezes[self.cia]
        tamanhos = np.add.reduceat(w, self.blocos)
        return np.repeat(self.linhas, w), np.concatenate([self._decis(int(n)) for n in tamanhos if n])


def pesos_da_dr(dec: np.ndarray, alerta: np.ndarray, linhas: np.ndarray, n: int) -> np.ndarray:
    """Quanto cada empresa-ano pesa na DR dentro dos decis: a DR é a soma dos pesos das que têm queda."""
    c = np.bincount(dec * 2 + alerta, minlength=20).reshape(10, 2)
    ok = (c > 0).all(axis=1)
    if not ok.any():
        return np.full(n, math.nan)
    peso = np.where(ok, c.sum(axis=1), 0) / c[ok].sum()
    cada = np.divide(peso[:, None], c, out=np.zeros((10, 2)), where=c > 0) * np.array([-1.0, 1.0])
    return np.bincount(linhas, weights=cada[dec, alerta.astype(np.int64)], minlength=n)


def _so_entre_as_novas(ex: np.ndarray, alav: np.ndarray, cia: np.ndarray, x: np.ndarray, y: np.ndarray,
                       reamostragens: int, rng: np.random.Generator) -> bool:  # fmt: skip
    """A condição (1) numa simulação, só com as empresa-anos de quem nunca tinha republicado."""
    _, cia = np.unique(cia, return_inverse=True)
    n, companhias = len(ex), int(cia.max()) + 1
    d = Decis(ex, alav, cia)
    linhas, dec = d.reamostra(np.ones(companhias, dtype=np.int64))
    dr = float(pesos_da_dr(dec, x[linhas], linhas, n) @ y)
    dist = np.empty(reamostragens)
    for b in range(reamostragens):
        linhas, dec = d.reamostra(np.bincount(rng.integers(companhias, size=companhias), minlength=companhias))
        dist[b] = pesos_da_dr(dec, x[linhas], linhas, n) @ y
    erro = float(np.nanstd(dist, ddof=1))
    return math.isfinite(dr) and erro > 0 and dr / erro >= LIMITE_DE_Z


def _lote(args: tuple[pd.DataFrame, str, float, Mapping[int, Mapping[str, float]], float, int, int, Any]) -> np.ndarray:
    """Quantas de k simulações dão cada leitura, com as funções da medida única escritas para muitas de uma vez."""
    e, candidata, efeito, taxas, razao, k, reamostragens, semente = args
    rng = np.random.default_rng(semente)
    x_todas = e[candidata].to_numpy(bool)
    y_todas, antes_todas = sorteia(e, x_todas, efeito, taxas, razao, k, rng)
    h_todas = alerta_do_historico(e, antes_todas)
    m = np.flatnonzero((e.exercicio.between(*MEDIDA) & e.comparavel).to_numpy(bool))
    ex, alav, codigo = _colunas(e.iloc[m])
    _, cia = np.unique(codigo, return_inverse=True)
    n, companhias = len(m), int(cia.max()) + 1
    x, boba = x_todas[m], e[BOBA].to_numpy(bool)[m]
    y, h, antes = y_todas[m].astype(float), h_todas[m].astype(float), antes_todas[m]
    vezes = republicacoes.pesos_do_sorteio(rng, companhias, reamostragens).astype(np.int64)
    d = Decis(ex, alav, cia)
    pesos = np.empty((reamostragens, n))
    for b in range(reamostragens):
        linhas, dec = d.reamostra(vezes[b])
        pesos[b] = pesos_da_dr(dec, x[linhas], linhas, n)
    linhas, dec = d.reamostra(np.ones(companhias, dtype=np.int64))
    dr = pesos_da_dr(dec, x[linhas], linhas, n) @ y
    dentro = dr / np.nanstd(pesos @ y, axis=0, ddof=1) >= LIMITE_DE_Z
    w = vezes[:, cia].astype(float)

    def precisao_de(lista: np.ndarray) -> np.ndarray:
        out: np.ndarray = (w * lista @ y) / (w @ lista)[:, None]
        return out

    dela = precisao_de(x.astype(float))
    acima_da_boba = np.percentile(dela - precisao_de(boba.astype(float)), PERCENTIL_INFERIOR, axis=0) > 0
    do_historico = (w @ (h * y)) / (w @ h)
    acima_do_historico = np.percentile(dela - do_historico, PERCENTIL_INFERIOR, axis=0) > 0
    out = dict.fromkeys(LEITURAS, 0)
    for s in range(k):
        novas = False
        if dentro[s] and acima_da_boba[s] and not acima_do_historico[s]:
            i = np.flatnonzero(~antes[:, s])
            novas = _so_entre_as_novas(ex[i], alav[i], cia[i], x[i], y[i, s], reamostragens, rng)
        out[leitura(bool(dentro[s]), bool(acima_da_boba[s]), bool(acima_do_historico[s]), novas)] += 1
    return np.array([out[q] for q in LEITURAS])


def simula(
    e: pd.DataFrame,
    contagem: Mapping[str, Any],
    simulacoes: int = SIMULACOES,
    reamostragens: int = REAMOSTRAGENS_DA_SIMULACAO,
    semente: int = republicacoes.SEMENTE,
    processos: int = 1,
    candidatas: Sequence[str] = CANDIDATAS,
    efeitos: Sequence[float] = EFEITOS,
) -> list[dict[str, Any]]:
    """A chance de cada leitura, para cada candidata se ela for a escolhida, com um sinal sem efeito e com sinais de 2,
    2,5 e 3 vezes. O resultado não depende do número de processos."""
    taxas, razao = taxas_da_simulacao(contagem)
    casos = [(c, efeito) for c in candidatas for efeito in efeitos]
    lotes = [min(LOTE, simulacoes - i) for i in range(0, simulacoes, LOTE)]
    sementes = np.random.SeedSequence(semente).spawn(len(casos) * len(lotes))
    pedidos = [(e, c, f, taxas, razao, k, reamostragens, sementes[i * len(lotes) + j])
               for i, (c, f) in enumerate(casos) for j, k in enumerate(lotes)]  # fmt: skip
    if processos == 1:
        feitos = [_lote(p) for p in pedidos]
    else:
        with ProcessPoolExecutor(processos, mp_context=get_context("spawn")) as ex:
            feitos = list(ex.map(_lote, pedidos))
    out = []
    for i, (c, f) in enumerate(casos):
        n = np.sum(feitos[i * len(lotes) : (i + 1) * len(lotes)], axis=0)
        chances = {q: round(int(v) / simulacoes, 3) for q, v in zip(LEITURAS, n, strict=True)}
        out.append({"candidata": c, "efeito": f, **chances})
    return out


def simular() -> Path:
    """A simulação da ficha: as listas de alerta das candidatas na base e republicações só sorteadas."""
    _, entradas = _entradas_da_ficha(ficha_br.PASTA / f"{ID}-v{VERSAO}.json")
    limpa, estudo_1 = _limpa()
    t = tabela(limpa, estudo_1)
    comparaveis = republicacoes._comparaveis(t[CHAVE], reserva_br.le_empresa_ano())
    e = estrutura(t, comparaveis)
    contagem = json.loads(CONTAGEM.read_text(encoding="utf-8"))["contagem"]
    taxas, razao = taxas_da_simulacao(contagem)
    na_medida = e[e.exercicio.between(*MEDIDA) & e.comparavel]
    linhas = simula(e, contagem, processos=os.cpu_count() or 1)
    quedas = sum(taxas[a][QUEDA] * contagem["por_exercicio"][str(a)]["comparadas"] for a in range(*MEDIDA)) + (
        taxas[MEDIDA[1]][QUEDA] * contagem["por_exercicio"][str(MEDIDA[1])]["comparadas"]
    )
    return saida.grava(
        {
            "id": ID,
            "versao_da_ficha": VERSAO,
            "gerado_por": "python -m chiocca.laboratorio.brasil.br_exp_003 --simular",
            "o_que_e": "a chance de cada leitura do BR-EXP-003 com republicações sorteadas por nós; nenhuma "
            "republicação de verdade é lida",
            "simulacoes": SIMULACOES,
            "reamostragens": REAMOSTRAGENS_DA_SIMULACAO,
            "semente": republicacoes.SEMENTE,
            "empresa_anos_na_medida": len(na_medida),
            "quedas_esperadas_na_medida": round(quedas, 1),
            "razao_de_quem_ja_republicou": round(razao, 2),
            "em_alerta_na_medida": {c: int(na_medida[c].sum()) for c in (*CANDIDATAS, BOBA)},
            "linhas": linhas,
            "entradas": entradas,
        },
        SIMULACAO,
    )


# ---- os documentos gerados do resultado (PT e EN) ----


def documento(res: Mapping[str, Any], lang: str) -> str:
    from chiocca.laboratorio.brasil import br_exp_003_textos as textos

    return textos.documento(res, lang)


def relatorio(res: Mapping[str, Any], lang: str) -> str:
    """O relatório curto, escrito depois do resultado, com os números do JSON e os da simulação da ficha; as afirmações
    que não são só números são conferidas no resultado (`premissas_da_leitura`)."""
    from chiocca.laboratorio.brasil import br_exp_003_textos as textos

    if falhas := textos.premissas_da_leitura(res):
        raise ValueError("a leitura do relatório não vale para este resultado: " + "; ".join(falhas))
    simulacao = json.loads(SIMULACAO.read_text(encoding="utf-8"))
    return textos.relatorio(res, simulacao["linhas"], lang)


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
    elif sys.argv[1:] == ["--simular"]:
        print(simular().relative_to(RAIZ))
    else:
        print(__doc__)
