"""O cálculo de cada análise da confirmação dos EUA (rascunho do pré-registro, seções 1, 2, 3, 5 e 7; seção 9.2,
item 5): a amostra, a fração de informação e a fronteira antes do desfecho, o desfecho, a estatística da principal e a
decisão, as secundárias na final, as descrições e as contagens das limitações herdadas, entre elas a da emenda parcial
como versão usada (achado EUA-19, `chiocca.eua.emenda_parcial`; decisão de Roberto de 13/12/2026).

As funções recebem a tabela das empresa-anos já lida pela reserva e passada pelas funções congeladas
(`estudo.empresa_anos` e `estudo.motores`), e chamam as do estudo e as do laboratório sem mudar nenhuma linha. A
leitura dos 8-K só é chamada depois de a fração e a fronteira ficarem guardadas. Só agregados: nenhuma lista nem ordem
de companhias por alerta; contagem de 1 a 4 empresa-anos aparece como "menos de 5", e o zero, como 0 (seção 0).
Alerta, não acusação.
"""

from __future__ import annotations

import json
import math
from collections.abc import Callable, Iterable, Mapping
from datetime import date
from pathlib import Path
from statistics import NormalDist
from typing import Any

import numpy as np
import pandas as pd

from chiocca.base import RAIZ
from chiocca.confirmacao_eua import analises, baixar, decisao, reserva
from chiocca.confirmacao_eua.analises import Analise
from chiocca.eua import emenda_parcial, estudo, fsds, mapa, sec
from chiocca.laboratorio.eua import eua_03, poder_alerta, poder_r2a
from chiocca.laboratorio.eua import us_exp_005 as e5
from chiocca.laboratorio.eua import us_exp_006_v2 as v2
from chiocca.laboratorio.eua import us_exp_008 as e8
from chiocca.sinais_amostra import CORTE_M

REAMOSTRAGENS = estudo.REAMOSTRAGENS  # 10.000
SEMENTE = estudo.SEMENTE  # 20270430
MINIMO = 5
REFERENCIA = RAIZ / "docs" / "confirmacao_eua_referencia_cobertura.json"  # gravada pelo ensaio, versionada
MENOS_DE_5 = "menos de 5"
Z_95 = NormalDist().inv_cdf(0.975)
ORIGEM_ALTERNATIVA = f"{mapa.PASSIVO_E_PL} - {mapa.EQUITY_COM_MINORITARIOS[1]}"  # a alternativa do EUA-06e
EXCLUSOES = (estudo.FORA_SEM_VERSAO, estudo.FORA_FINANCEIRA, estudo.FORA_SPAC, estudo.FORA_SEM_RECEITA)
SINAIS_DO_V1 = ("alerta_mscore", "alerta_dpo", "alerta_juro")
TAGS_DO_Z2 = frozenset({v2.RETIDOS, v2.EBIT, v2.IMPOSTO})
TAGS_DAS_DESCRICOES = frozenset(e8.TAGS) | TAGS_DO_Z2
METADE = 0.5  # seção 5, item 2: conta abaixo de metade da cobertura de 2020 a 2024

Datas8K = Mapping[str, Iterable[str]]


# ---- as peças, testadas com dados sintéticos ----


def _sim(x: Any) -> np.ndarray:
    out: np.ndarray = pd.Series(x).astype("boolean").fillna(False).to_numpy(bool)
    return out


def _f(x: float) -> float | None:
    return float(x) if math.isfinite(x) else None


def conta(n: int | np.integer) -> int | str:
    """A contagem publicada: "menos de 5" de 1 a 4 empresa-anos; o zero fica 0, porque não identifica nenhuma companhia
    (seção 0; decisão de Roberto de 08/12/2026)."""
    return int(n) if n == 0 or n >= MINIMO else MENOS_DE_5


def taxa(numerador: int | np.integer, denominador: int) -> float | None:
    """A taxa publicada; ausente sem denominador ou quando o numerador aparece como "menos de 5" (de 1 a 4); com
    numerador 0, a taxa é 0 (seção 0; decisão de Roberto de 08/12/2026)."""
    return None if denominador == 0 or 0 < numerador < MINIMO else float(numerador) / denominador


def universo(s: pd.DataFrame, a: Analise, exercicios: Iterable[int] | None = None) -> pd.DataFrame:
    """As não financeiras avaliadas pelo v1, com a versão pública no corte, nos exercícios da análise (ou nos dados),
    na ordem do estudo (CIK e data de referência), com o índice de 0 a n − 1 e os alertas como booleanos."""
    anos = list(a.exercicios if exercicios is None else exercicios)
    m = (s.amostra == estudo.AMOSTRA_NF).to_numpy() & _sim(s.avaliada) & s.exercicio.astype(int).isin(anos).to_numpy()
    u = s[m].reset_index(drop=True)
    for c in ("em_alerta", *SINAIS_DO_V1):
        u[c] = _sim(u[c])
    return u


def grupos(cd: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """O início e o tamanho do bloco de linhas de cada companhia, que têm de estar juntas (a ordem do estudo)."""
    cd = np.asarray(cd)
    if len(cd) == 0:
        return np.array([], dtype=np.int64), np.array([], dtype=np.int64)
    inicio = np.flatnonzero(np.r_[True, cd[1:] != cd[:-1]])
    if len(set(cd[inicio].tolist())) != len(inicio):
        raise ValueError("as empresa-anos de uma companhia não estão juntas")
    return inicio, np.diff(np.r_[inicio, len(cd)])


def com_desfecho(s: pd.DataFrame, a: Analise, datas: Datas8K) -> tuple[pd.DataFrame, dict[str, Any]]:
    """O desfecho (seção 2): os episódios de 8-K com o item 4.02 até a última data da análise (`estudo.episodios`) e
    a empresa-ano positiva se um episódio se abre depois do corte e até 12 meses depois (`estudo.desfecho`), entre as
    não financeiras dos exercícios da análise, como no estudo registrado. Recusa se alguma janela fechar depois da
    última data da análise."""
    nf = s[(s.amostra == estudo.AMOSTRA_NF) & s.exercicio.astype(int).isin(list(a.exercicios))]
    cortes = [date.fromisoformat(str(c)) for c in nf.data_corte]
    if cortes and estudo.fim_da_janela(max(cortes)).isoformat() > a.ultima_data_8k:
        raise SystemExit(f"confirmação: uma janela de {a.nome} fecha depois de {a.ultima_data_8k}")
    positiva, ep = estudo.desfecho(nf, estudo.episodios(datas, ultima=a.ultima_data_8k))
    out = s.copy()
    out["positiva"] = False
    out.loc[positiva.index, "positiva"] = positiva.to_numpy(bool)
    depois = ep[ep.abertura > min(cortes)] if cortes else ep.iloc[:0]
    return out, {
        "abertos_depois_do_primeiro_corte": conta(len(depois)),
        "em_empresa_ano_da_analise": conta(int(ep.empresa_ano.notna().sum())),
    }


def dr_nos_decis(
    u: pd.DataFrame,
    alertas: Mapping[str, np.ndarray],
    valor: str = "alavancagem",
    reamostragens: int = REAMOSTRAGENS,
    semente: int = SEMENTE,
) -> dict[str, dict[str, Any]]:
    """Para cada alerta, a DR dentro dos decis de `valor` (`us_exp_005.decis` e `dr_nos_decis`) e o erro do bootstrap
    por companhia que refaz os decis (`poder_alerta.erro_bootstrap`, todas no mesmo sorteio, com a semente), z = DR ÷
    erro e, como descrição, DR ± 1,96 × erro. Sem reamostragens, só a DR."""
    y = u.positiva.to_numpy(bool)
    dec = e5.decis(u, valor)
    erro: dict[str, float] = {}
    if reamostragens:
        inicio, tamanho = grupos(u.cd_cvm.to_numpy())
        rng = np.random.default_rng(semente)
        ex, val = u.exercicio.to_numpy(np.int64), u[valor].to_numpy(float)
        erro = poder_alerta.erro_bootstrap(ex, val, alertas, y, inicio, tamanho, reamostragens, rng)
    out = {}
    for nome, x in alertas.items():
        x = np.asarray(x, dtype=bool)
        f, fora = e5.dr_nos_decis(dec, x, y)
        dr, e = f(np.arange(len(u))), erro.get(nome, math.nan)
        ok = math.isfinite(dr) and math.isfinite(e) and e > 0
        out[nome] = {
            "empresa_anos": conta(len(u)),
            "companhias": conta(u.cd_cvm.nunique()),
            "em_alerta": conta(int(x.sum())),
            "positivas": conta(int(y.sum())),
            "positivas_em_alerta": conta(int((x & y).sum())),
            "sem_valor_para_os_decis": conta(int((dec < 0).sum())),
            "decis_fora": int(fora()),
            "dr": _f(dr),
            "erro": _f(e),
            "z": _f(dr / e) if ok else None,
            "intervalo_95": [dr - Z_95 * e, dr + Z_95 * e] if ok else None,
        }
    return out


def jackknife_por_exercicio(u: pd.DataFrame, alerta: np.ndarray, valor: str = "alavancagem") -> dict[str, float | None]:
    """A DR do alerta dentro dos decis de `valor` refeita tirando um exercício de cada vez (seção 1.3; decisão de
    Roberto de 08/12/2026), pela mesma função da principal (`us_exp_005.dr_nos_decis`): a chave diz o exercício tirado
    ("sem_2025"). Os decis são os de cada exercício (`us_exp_005.decis`), que não mudam quando outro exercício sai. Só
    descrição, para mostrar se um único exercício carrega o resultado: não decide nada e não muda as fronteiras."""
    y = u.positiva.to_numpy(bool)
    x = np.asarray(alerta, dtype=bool)
    dec = e5.decis(u, valor)
    ex = u.exercicio.astype(int).to_numpy()
    out: dict[str, float | None] = {}
    for a in sorted(set(ex.tolist())):
        fica = ex != a
        f, _ = e5.dr_nos_decis(dec[fica], x[fica], y[fica])
        out[f"sem_{a}"] = _f(f(np.arange(int(fica.sum()))))
    return out


def valores_r2a(u: pd.DataFrame, detalhe: Mapping[tuple[str, str], Mapping[str, Any]]) -> np.ndarray:
    """O R2a de cada empresa-ano (`us_exp_006_v2.r2a`) com as contas do mapa congelado em t e t−1 que o estudo já
    devolve (`EmpresaAnos.detalhe`); sem valor, nan."""
    out = []
    for cd, dt in zip(u.cd_cvm, u.dt_refer, strict=True):
        d = detalhe.get((str(cd), str(dt)))
        v = None if d is None else v2.r2a(d["contas_t"], d["contas_t1"])
        out.append(math.nan if v is None else v)
    return np.array(out, dtype=float)


def teste_c1(u: pd.DataFrame, valor: str = "alavancagem") -> dict[str, Any]:
    """A C1 (seção 1.2): o coeficiente do percentil da C1 numa logística com as dummies dos decis de `valor` (na
    secundária, a alavancagem) e o erro agrupado por companhia pela linearização (`poder_r2a.logistica_c1`);
    z = coeficiente ÷ erro."""
    beta, erro = poder_r2a.logistica_c1(
        u.exercicio.to_numpy(np.int64),
        u[valor].to_numpy(float),
        u[poder_r2a.COLUNAS_C1].to_numpy(float),
        u.positiva.to_numpy(bool),
        u.cd_cvm.to_numpy(),
    )
    ok = math.isfinite(beta) and math.isfinite(erro) and erro > 0
    return {"coeficiente": _f(beta), "erro": _f(erro), "z": _f(beta / erro) if ok else None}


def valores_z2(
    u: pd.DataFrame, detalhe: Mapping[tuple[str, str], Mapping[str, Any]], v_novas: Mapping[str, Any]
) -> np.ndarray:
    """O Z'' de cada empresa-ano (`us_exp_006_v2.z2`), com as contas do mapa em t e os lucros retidos, o EBIT e o
    imposto lidos à parte; sem valor, nan."""
    out = []
    for cd, dt, versao, periodo in zip(u.cd_cvm, u.dt_refer, u.versao, u.periodo, strict=True):
        d = detalhe.get((str(cd), str(dt)))
        v = None if d is None else v2.z2(d["contas_t"], v_novas.get(versao, {}), eua_03._data(periodo))
        out.append(math.nan if v is None else v)
    return np.array(out, dtype=float)


def roa(c: Mapping[str, float | None], c1: Mapping[str, float | None]) -> float | None:
    """O ROA (seção 1.3; plano de Roberto de 09/12/2026): lucro líquido em t ÷ ativo médio [(ativo total em t + ativo
    total em t−1) ÷ 2], com as contas do mapa congelado (`lucro_liquido` e `ativo_total`); sem conta, ou com o ativo
    médio ≤ 0, não calculável (None)."""
    lucro, a, a1 = c["lucro_liquido"], c["ativo_total"], c1["ativo_total"]
    if lucro is None or a is None or a1 is None or a + a1 <= 0:
        return None
    return lucro / ((a + a1) / 2)


def crescimento_das_vendas(c: Mapping[str, float | None], c1: Mapping[str, float | None]) -> float | None:
    """O crescimento das vendas (seção 1.3; plano de Roberto de 09/12/2026): (receita em t − receita em t−1) ÷ receita
    em t−1, com a conta do mapa congelado (`receita_liquida`); sem conta, ou com a receita em t−1 ≤ 0, não calculável
    (None)."""
    r, r1 = c["receita_liquida"], c1["receita_liquida"]
    if r is None or r1 is None or r1 <= 0:
        return None
    return (r - r1) / r1


DESEMPENHO: dict[str, Callable[[Mapping[str, float | None], Mapping[str, float | None]], float | None]] = {
    "roa": roa,
    "crescimento_das_vendas": crescimento_das_vendas,
}


def valores_das_contas(
    u: pd.DataFrame,
    detalhe: Mapping[tuple[str, str], Mapping[str, Any]],
    f: Callable[[Mapping[str, float | None], Mapping[str, float | None]], float | None],
) -> np.ndarray:
    """`f` de cada empresa-ano com as contas do mapa congelado em t e t−1 (do mesmo 10-K) que o estudo já devolve
    (`EmpresaAnos.detalhe`); sem valor, nan."""
    out = []
    for cd, dt in zip(u.cd_cvm, u.dt_refer, strict=True):
        d = detalhe.get((str(cd), str(dt)))
        v = None if d is None else f(d["contas_t"], d["contas_t1"])
        out.append(math.nan if v is None else v)
    return np.array(out, dtype=float)


def nos_decis_de_desempenho(
    u: pd.DataFrame, detalhe: Mapping[tuple[str, str], Mapping[str, Any]], alerta: np.ndarray
) -> dict[str, dict[str, Any]]:
    """A DR do alerta dentro dos decis de ROA e, à parte, dentro dos decis de crescimento das vendas (seção 1.3; plano
    de Roberto de 09/12/2026; Kothari, Leone e Wasley, 2005; Collins, Pungaliya e Vijh, 2017), pela mesma função da
    principal, sem reamostragens, com o decil de cada exercício (`us_exp_005.decis`). Só descrição: não decide nada e
    não muda as fronteiras."""
    out = {}
    for nome, f in DESEMPENHO.items():
        v = valores_das_contas(u, detalhe, f)
        out[f"v1_nos_decis_de_{nome}"] = dr_nos_decis(u.assign(**{nome: v}), {"v1": alerta}, nome, 0)["v1"]
    return out


PARTES_DO_V1 = {"mscore": "alerta_mscore", "dpo": "alerta_dpo", "juro": "alerta_juro"}


def partes_do_v1(u: pd.DataFrame) -> dict[str, dict[str, Any]]:
    """A DR do alerta de cada parte do v1 sozinha (o M-score, o salto do DPO e o juro implícito, cada uma pelo corte
    congelado: as colunas `alerta_mscore`, `alerta_dpo` e `alerta_juro` da tabela do estudo) dentro dos decis de
    alavancagem, pela mesma função da principal, sem reamostragens (seção 1.3; decisão de Roberto de 14/12/2026). A do
    M-score só nas empresa-anos em que ele é calculável (`mscore` com valor), com os decis de cada exercício refeitos
    nelas; a contagem delas é a `empresa_anos` da própria medida. Troca a suposição do item (b) da seção 7 (a DR da
    principal mede sobretudo o DPO e o juro implícito) por uma medida. Só descrição: sem teste, fora do Holm; não
    decide nada e não muda as fronteiras."""
    calculavel = u.mscore.notna().to_numpy(bool)
    out: dict[str, dict[str, Any]] = {}
    for nome, coluna in PARTES_DO_V1.items():
        un = u[calculavel].reset_index(drop=True) if nome == "mscore" else u
        out[nome] = dr_nos_decis(un, {nome: un[coluna].to_numpy(bool)}, "alavancagem", 0)[nome]
    return out


def secundarias_nos_decis_de_desempenho(
    u: pd.DataFrame, detalhe: Mapping[tuple[str, str], Mapping[str, Any]], alerta_r2a: np.ndarray
) -> dict[str, dict[str, Any]]:
    """As duas secundárias dentro dos decis de ROA e, à parte, dentro dos decis de crescimento das vendas, na final, ao
    lado das descrições do v1 (seção 1.3; decisão de Roberto de 14/12/2026), com as definições e os decis de cada
    exercício de `nos_decis_de_desempenho`: o R2a pela DR do alerta, pela mesma função da principal, sem reamostragens;
    a C1 pelo coeficiente do percentil na logística com as dummies desses decis, com o erro pela linearização
    (`teste_c1`, trocando só a variável dos decis), e o coeficiente ± 1,96 × erro como descrição. Só descrição: sem
    teste e sem z, fora do Holm; não decide nada e não muda as fronteiras."""
    out: dict[str, dict[str, Any]] = {}
    for nome, f in DESEMPENHO.items():
        v = valores_das_contas(u, detalhe, f)
        ud = u.assign(**{nome: v})
        out[f"r2a_nos_decis_de_{nome}"] = dr_nos_decis(ud, {"r2a": alerta_r2a}, nome, 0)["r2a"]
        c1 = teste_c1(ud, nome)
        b, e = c1["coeficiente"], c1["erro"]
        out[f"c1_nos_decis_de_{nome}"] = {
            "empresa_anos": conta(len(u)),
            "sem_valor_para_os_decis": conta(int(np.isnan(v).sum())),
            "coeficiente": b,
            "erro": e,
            "intervalo_95": [b - Z_95 * e, b + Z_95 * e] if c1["z"] is not None else None,
        }
    return out


def valores_m_d(u: pd.DataFrame, v_mapa: Mapping[str, Any], v_cand: Mapping[str, Any]) -> np.ndarray:
    """O M-score da variante (d) do US-EXP-008 (`us_exp_008.calcula_variantes`)."""
    if u.empty:
        return np.array([], dtype=float)
    out: np.ndarray = e8.calcula_variantes(u, v_mapa, v_cand)["m_d"].to_numpy(float)
    return out


def alerta_d(m_d: np.ndarray) -> np.ndarray:
    """O alerta da variante (d): M > −1,78, como no PODER-ALERTA."""
    out: np.ndarray = np.nan_to_num(m_d, nan=-np.inf) > CORTE_M
    return out


def limitacoes(s: pd.DataFrame, detalhe: Mapping[tuple[str, str], Mapping[str, Any]], a: Analise) -> dict[str, Any]:
    """As contagens da seção 7, por exercício, entre as não financeiras, sem o desfecho: (a) a alternativa do passivo
    total, pela origem que o mapa congelado devolve; (b) o M-score calculável e os alertas do v1 por sinal (só o
    M-score, só o DPO, só o juro implícito, mais de um), como em `chiocca.eua.contagens_depois.composicao_do_v1`."""
    out = {}
    for ano in a.exercicios:
        nf = s[(s.amostra == estudo.AMOSTRA_NF) & (s.exercicio.astype(int) == ano)]
        origens = [
            detalhe.get((str(cd), str(dt)), {}).get("origem_t", {}).get("passivo_total")
            for cd, dt in zip(nf.cd_cvm, nf.dt_refer, strict=True)
        ]
        al = nf[_sim(nf.em_alerta)]
        m, d, j = (_sim(al[c]) for c in SINAIS_DO_V1)
        n = m.astype(int) + d.astype(int) + j.astype(int)
        out[str(ano)] = {
            "nao_financeiras": conta(len(nf)),
            "passivo_pela_alternativa": conta(sum(o == ORIGEM_ALTERNATIVA for o in origens)),
            "mscore_calculavel": conta(int(nf.mscore.notna().sum())),
            "avaliadas_v1": conta(int(_sim(nf.avaliada).sum())),
            "em_alerta_v1": conta(len(al)),
            "so_mscore": conta(int(((n == 1) & m).sum())),
            "so_dpo": conta(int(((n == 1) & d).sum())),
            "so_juro": conta(int(((n == 1) & j).sum())),
            "mais_de_um": conta(int((n > 1).sum())),
        }
    return out


def cobertura(
    s: pd.DataFrame, detalhe: Mapping[tuple[str, str], Mapping[str, Any]], exercicios: Iterable[int]
) -> dict[str, dict[str, float | None]]:
    """A cobertura de cada conta do mapa em t (a fração das não financeiras com a conta), por exercício (seção 5,
    itens 1 e 2). Só descrição: nenhuma tag é trocada."""
    out: dict[str, dict[str, float | None]] = {}
    for ano in exercicios:
        nf = s[(s.amostra == estudo.AMOSTRA_NF) & (s.exercicio.astype(int) == ano)]
        pares = zip(nf.cd_cvm, nf.dt_refer, strict=True)
        contas = [detalhe.get((str(cd), str(dt)), {}).get("contas_t", {}) for cd, dt in pares]
        nomes = sorted({k for c in contas for k in c})
        out[str(ano)] = {
            k: (sum(c.get(k) is not None for c in contas) / len(contas)) if contas else None for k in nomes
        }
    return out


def quedas(cob: Mapping[str, Mapping[str, float | None]], referencia: Mapping[str, float]) -> list[dict[str, Any]]:
    """As contas abaixo de metade da cobertura de referência (a média de 2020 a 2024) em algum exercício, para o
    resumo do relatório (seção 5, item 2). Uma conta da referência fora do mapa é recusada: ela nunca teria cobertura e
    pareceria uma queda."""
    contas_do_mapa = {k for contas in cob.values() for k in contas}
    if contas_do_mapa and set(referencia) - contas_do_mapa:
        raise ValueError(f"contas da referência fora do mapa: {sorted(set(referencia) - contas_do_mapa)}")
    out = []
    for ano, contas in cob.items():
        for nome, ref in referencia.items():
            v = contas.get(nome)
            if ref and (v is None or v < METADE * ref):
                out.append({"exercicio": int(ano), "conta": nome, "cobertura": v, "referencia": ref})
    return out


def sem_entrega_depois_do_corte(u: pd.DataFrame, ultimas: Mapping[str, str]) -> dict[str, int | str]:
    """Por exercício, as empresa-anos da amostra cuja companhia não entregou nenhum 10-K, 10-Q ou 8-K depois do corte
    (seção 5, item 4). Elas continuam na amostra; só um episódio de 8-K 4.02 na janela faz delas positivas."""
    sem = np.array([ultimas.get(str(cd), "") <= str(c) for cd, c in zip(u.cd_cvm, u.data_corte, strict=True)])
    anos = u.exercicio.astype(int).to_numpy()
    return {str(a): conta(int(sem[anos == a].sum())) for a in sorted(set(anos.tolist()))}


def leitura_anual(
    s: pd.DataFrame, a: Analise, ano: int, reamostragens: int = REAMOSTRAGENS, semente: int = SEMENTE
) -> dict[str, Any]:
    """A leitura anual de um exercício (seção 1.3; só descrição, não decide nada): as contagens da amostra e das
    exclusões, a taxa de alerta do v1, a taxa do desfecho e a DR do v1 dentro dos decis de alavancagem, com o erro do
    bootstrap e o intervalo como descrição."""
    g = s[s.exercicio.astype(int) == ano]
    u = universo(s, a, [ano])
    nf = int((g.amostra == estudo.AMOSTRA_NF).sum())
    return {
        "exercicio": ano,
        "empresa_anos": conta(len(g)),
        **{k: conta(int((g.amostra == k).sum())) for k in EXCLUSOES},
        "nao_financeiras": conta(nf),
        "avaliadas_v1": conta(len(u)),
        "nao_avaliadas_v1": conta(nf - len(u)),
        "taxa_de_alerta_v1": taxa(int(u.em_alerta.sum()), len(u)),
        "taxa_do_desfecho": taxa(int(_sim(u.positiva).sum()), len(u)),
        "v1": dr_nos_decis(u, {"v1": u.em_alerta.to_numpy(bool)}, "alavancagem", reamostragens, semente)["v1"],
    }


def intermediaria_de(a: Analise) -> Analise:
    """A intermediária do mesmo desenho (a do ensaio, no ensaio)."""
    return analises.ENSAIO["ensaio_intermediaria"] if a.ensaio else analises.ANALISES["intermediaria"]


# ---- uma análise inteira, com a tabela já lida ----


def analisa(
    a: Analise,
    s: pd.DataFrame,
    detalhe: Mapping[tuple[str, str], Mapping[str, Any]],
    le_datas_8k: Callable[[], Datas8K],
    *,
    planejadas: int | None = None,
    intermediaria: decisao.Intermediaria | None = None,
    parou: bool = False,
    le_ultimas: Callable[[], Mapping[str, str]] | None = None,
    le_num: Callable[[frozenset[str], set[str]], pd.DataFrame] | None = None,
    referencia_cobertura: Mapping[str, float] | None = None,
    emendas: pd.DataFrame | None = None,
    reamostragens: int = REAMOSTRAGENS,
    semente: int = SEMENTE,
) -> dict[str, Any]:
    """Uma análise do calendário: (1) sem o desfecho, a amostra, as contagens das limitações (com a da emenda parcial,
    de `emendas`, a saída de `emenda_parcial.compara`), a cobertura e, na intermediária e na final, a fração e a
    fronteira, guardadas antes de qualquer leitura dos 8-K; (2) só então os 8-K
    e o desfecho; (3) a principal (DR dentro dos decis, erro do bootstrap, z) e a decisão; na final, as secundárias com
    Holm; as descrições e a leitura anual do último exercício."""
    if "positiva" in s.columns:
        raise SystemExit("confirmação: a tabela já traz o desfecho antes da fração de informação")
    if a.papel != analises.DESCRICAO and planejadas is None:
        raise ValueError("a intermediária e a final precisam das empresa-anos planejadas")
    if a.papel == analises.FINAL and intermediaria is None:
        raise ValueError("a final precisa da fronteira guardada na intermediária")
    out: dict[str, Any] = {
        "analise": a.nome,
        "papel": a.papel,
        "ensaio": a.ensaio,
        "exercicios": list(a.exercicios),
        "trimestres": [a.primeiro_trimestre, a.ultimo_trimestre],
        "ultima_data_8k": a.ultima_data_8k,
        "data_do_calculo": a.data_do_calculo.isoformat(),
    }
    # (1) sem o desfecho
    u0 = universo(s, a)
    out["observadas"] = len(u0)
    out["limitacoes"] = limitacoes(s, detalhe, a)
    out["emenda_parcial"] = None if emendas is None else emenda_parcial.resumo(emendas, a.exercicios, conta)
    cob = cobertura(s, detalhe, a.exercicios)
    out["cobertura"] = {"por_exercicio": cob, "referencia": dict(referencia_cobertura or {})}
    out["cobertura"]["abaixo_de_metade"] = quedas(cob, referencia_cobertura) if referencia_cobertura else None
    guardada: dict[str, Any] = {}
    if a.papel == analises.INTERMEDIARIA:
        assert planejadas is not None
        f = decisao.fronteira_intermediaria(decisao.fracao(len(u0), planejadas))
        guardada = {"planejadas": planejadas, "fronteira": f.para_json()}
    elif a.papel == analises.FINAL:
        assert intermediaria is not None
        obs_inter = int(u0.exercicio.astype(int).isin(list(intermediaria_de(a).exercicios)).sum())
        c2 = None if parou else decisao.fronteira_final(intermediaria, decisao.fracao(obs_inter, len(u0)))
        guardada = {"observadas_da_intermediaria": obs_inter, "c2": c2, "parou_na_intermediaria": parou}
    out["guardado_antes_do_desfecho"] = guardada
    if planejadas is not None and a.papel != analises.DESCRICAO:
        out["fracao"] = {
            "observadas": len(u0),
            "planejadas": planejadas,
            "observada": decisao.fracao(len(u0), planejadas),
            "esperada": decisao.fracao_esperada(a.papel),
        }
    # (2) só agora, os 8-K
    s_pos, out["episodios"] = com_desfecho(s, a, le_datas_8k())
    u = universo(s_pos, a)
    if len(u) != len(u0):
        raise SystemExit("confirmação: a amostra mudou depois do desfecho")
    alertas: dict[str, np.ndarray] = {"v1": u.em_alerta.to_numpy(bool)}
    valores_extra = None
    if le_num is not None and a.papel != analises.DESCRICAO:
        num = le_num(TAGS_DAS_DESCRICOES, set(u.versao.dropna()))
        valores_extra = (
            mapa.valores_do_mapa(num),
            eua_03.valores_das_tags(num, e8.CANDIDATAS),
            eua_03.valores_das_tags(num, TAGS_DO_Z2),
        )
    if a.papel == analises.FINAL:
        r2a = valores_r2a(u, detalhe)
        alertas["r2a"] = poder_r2a.alerta_r2a(u, r2a)
        if valores_extra is not None:
            alertas["d"] = alerta_d(valores_m_d(u, valores_extra[0], valores_extra[1]))
    # (3) as estatísticas
    medidas = dr_nos_decis(u, alertas, "alavancagem", reamostragens, semente)
    z = medidas["v1"]["z"]
    out["principal"] = medidas["v1"]
    zf = math.nan if z is None else z
    if a.papel == analises.INTERMEDIARIA:
        f = decisao.Intermediaria.de_json(guardada["fronteira"])
        out["decisao"] = {
            "observadas": len(u),
            "planejadas": planejadas,
            "fronteira": f.para_json(),
            "principal": decisao.decide_principal(zf, analises.INTERMEDIARIA, f.c1, f.testa),
        }
    elif a.papel == analises.FINAL:
        assert intermediaria is not None
        c1 = teste_c1(u)
        z_r2a = medidas["r2a"]["z"]
        out["secundarias"] = {"C1": c1, "R2a": medidas["r2a"], "r2a_com_valor": conta(int(np.isfinite(r2a).sum()))}
        out["decisao"] = decisao.final(
            intermediaria,
            parou,
            zf,
            guardada["observadas_da_intermediaria"],
            len(u),
            math.nan if c1["z"] is None else c1["z"],
            math.nan if z_r2a is None else z_r2a,
        )
        if not parou and out["decisao"]["principal"]["fronteira"] != guardada["c2"]:
            raise SystemExit("confirmação: a fronteira da final difere da guardada antes do desfecho")
    descricoes: dict[str, Any] = {}
    if a.papel != analises.DESCRICAO:
        descricoes["jackknife_por_exercicio"] = jackknife_por_exercicio(u, alertas["v1"])
        descricoes |= nos_decis_de_desempenho(u, detalhe, alertas["v1"])
        descricoes["partes_do_v1"] = partes_do_v1(u)  # decisão de Roberto de 14/12/2026
    if a.papel == analises.FINAL:  # as secundárias também, só como descrição (decisão de Roberto de 14/12/2026)
        descricoes |= secundarias_nos_decis_de_desempenho(u, detalhe, alertas["r2a"])
    if valores_extra is not None:
        z2 = valores_z2(u, detalhe, valores_extra[2])
        descricoes["v1_nos_decis_do_z2"] = dr_nos_decis(u.assign(z2=z2), {"v1": alertas["v1"]}, "z2", 0)["v1"]
        if "d" in alertas:
            descricoes["variante_d"] = medidas["d"]
    if le_ultimas is not None:
        descricoes["sem_entrega_depois_do_corte"] = sem_entrega_depois_do_corte(u, le_ultimas())
    out["descricoes"] = descricoes
    out["leitura_anual"] = leitura_anual(s_pos, a, max(a.exercicios), reamostragens, semente)
    return out


def le_referencia(caminho: Path = REFERENCIA) -> dict[str, float]:
    """A referência de cobertura (a média de 2020 a 2024 de cada conta, do ensaio), como `analisa` a recebe."""
    return {k: float(v) for k, v in json.loads(caminho.read_text(encoding="utf-8"))["media"].items()}


def calcula(
    a: Analise,
    hoje: date,
    submissions: Path,
    taxa: Path,
    pasta: Path = fsds.PASTA,
    manifesto: Path = sec.MANIFESTO,
    registro: Path = reserva.REGISTRO,
    confirmacao: Path = reserva.MANIFESTO_DA_CONFIRMACAO,
    **opcoes: Any,
) -> dict[str, Any]:
    """Uma análise lida pela reserva: os trimestres dela (`reserva.le_fsds`), as empresa-anos e os motores pelas
    funções congeladas (com a série DFF `taxa`) e `analisa`, que só chama a leitura dos 8-K, das últimas entregas e
    das tags das descrições depois de guardar a fração e a fronteira; a contagem da emenda parcial (EUA-19) sai das
    mesmas entregas, antes do desfecho. A reserva recusa antes de abrir qualquer
    arquivo, se a análise tocar os dados reservados antes do registro, do carimbo e da data do cálculo, ou com um
    arquivo, o Python ou o carimbo diferentes do registro. Depois, em toda
    análise, o SHA-256 dos 68 trimestres até 2025q4 é conferido contra o manifesto do estudo. Numa análise
    de verdade, depois da reserva, o `submissions.zip` e a DFF têm de ser os baixados hoje para ela, os trimestres novos
    têm de estar no manifesto da confirmação, e a conferência de formato tem de passar (`baixar.confere_do_dia`)."""
    reserva.autoriza(a, hoje, registro)
    reserva.confere_trimestres_do_estudo(pasta, manifesto)  # a trava dos 68 trimestres, em toda análise
    if not a.ensaio:
        baixar.confere_do_dia(a, hoje, submissions, taxa, confirmacao, pasta)
    e = reserva.le_fsds(a, hoje, pasta, manifesto, registro, confirmacao)
    ea = estudo.empresa_anos(e, taxa)
    s, _ = estudo.motores(ea)
    emendas = emenda_parcial.compara(e, taxa, a.exercicios)  # a emenda parcial (EUA-19), sem o desfecho

    def le_num(tags: frozenset[str], versoes: set[str]) -> pd.DataFrame:
        return reserva.le_tags(a, hoje, tags, versoes, pasta, manifesto, registro, confirmacao=confirmacao)

    r = analisa(
        a,
        s,
        ea.detalhe,
        lambda: reserva.datas_8k(a, hoje, submissions, registro),
        le_ultimas=lambda: reserva.ultimas_entregas(a, hoje, submissions, registro),
        le_num=le_num,
        emendas=emendas,
        **opcoes,
    )
    r["data_real_do_calculo"] = hoje.isoformat()  # seção 5, item 5: a data real, se a janela não fechou na data
    return r
