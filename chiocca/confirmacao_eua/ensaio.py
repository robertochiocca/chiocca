"""O ensaio do código da confirmação dos EUA (rascunho do pré-registro, seção 9.3) e a referência de cobertura de 2020
a 2024 (seção 5, itens 1 e 2). Ensaio do código, não é resultado.

O ensaio roda o pipeline inteiro (`calculo.calcula`) nas análises do calendário deslocadas 7 anos para trás: as
leituras anuais de 2018 a 2022, a intermediária com 2018 a 2020 e a final com 2018 a 2022, com as planejadas pela média
de 2013 a 2017 vezes 5, só com os arquivos já baixados (os 68 trimestres até 2025q4, o `submissions.zip` do cálculo
único e a DFF do estudo). Os dados de 2018 a 2022 já foram vistos no laboratório e no resultado registrado: os números
do ensaio não são evidência e só conferem o código. As saídas inteiras ficam fora do Git, na pasta dada (o scratchpad);
no Git, só o resumo agregado da comparação e o relatório curto gerado dele, em PT e EN, com o rótulo.

A comparação (seção 9.3): por exercício, as contagens da leitura anual do ensaio contra as do resultado registrado
(`docs/eua_resultado.json`, `por_exercicio`); a DR simples do v1, refeita das contagens, contra a registrada; e a DR do
v1 dentro dos decis de alavancagem contra a do US-EXP-005, refeita, com as mesmas funções, da tabela por empresa-ano que
ele gravou fora do Git (`US-EXP-005-v1_empresa_anos.csv`, lida pela reserva do laboratório), conferida antes contra a
DR de 2011 a 2024 publicada no JSON dele. Na intermediária e na final, as mesmas contagens somadas e a DR dentro dos
decis com os exercícios juntos. Só agregados, com "menos de 5" de 1 a 4 empresa-anos e o zero como 0 (seção 0 do
rascunho); nenhuma lista nem ordem de companhias. Alerta, não acusação.

A referência de cobertura é a média, de 2020 a 2024, da fração das não financeiras com cada conta do mapa congelado
(`calculo.cobertura`), lida pela reserva da confirmação com os exercícios até 2024 e os trimestres até 2025q2; vai
versionada em `docs/confirmacao_eua_referencia_cobertura.json` e é dada a cada análise.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import pickle
import subprocess
from collections import Counter
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from chiocca.base import RAIZ
from chiocca.confirmacao_eua import analises, calculo, decisao, relatorio, reserva
from chiocca.confirmacao_eua.analises import Analise
from chiocca.eua import estudo, fsds, itens, sec
from chiocca.eua import taxa as dff

ROTULO = {"pt": "Ensaio do código, não é resultado.", "en": "Code rehearsal, not a result."}
REFERENCIA = RAIZ / "docs" / "confirmacao_eua_referencia_cobertura.json"
RESUMO = RAIZ / "docs" / "confirmacao_eua_ensaio.json"
RELATORIOS = {
    "pt": RAIZ / "docs" / "confirmacao-eua-ensaio.md",
    "en": RAIZ / "docs" / "en" / "us-confirmation-rehearsal.md",
}
RESULTADO_DO_005 = RAIZ / "docs" / "laboratorio" / "resultados" / "US-EXP-005-v1.json"
TABELA_DO_005 = "US-EXP-005-v1_empresa_anos.csv"
ANALISE_DA_REFERENCIA = Analise("referencia_cobertura", analises.DESCRICAO, tuple(analises.PLANEJADAS))
EXERCICIOS = tuple(x - analises.DESLOCAMENTO_DO_ENSAIO for x in analises.EXERCICIOS)  # 2018 a 2022
CONTAGENS = (
    "empresa_anos",
    *relatorio.EXCLUSOES,
    "nao_financeiras",
    "avaliadas_v1",
    "em_alerta_v1",
    "positivas",
    "positivas_em_alerta",
)
DO_LABORATORIO = ("avaliadas_v1", "em_alerta_v1", "positivas", "positivas_em_alerta")
TOLERANCIA = 1e-12  # as DR são refeitas pelas mesmas operações; só o arredondamento da soma pode mudar


# ---- a referência de cobertura ----


def media_da_cobertura(cob: Mapping[str, Mapping[str, float | None]]) -> dict[str, float]:
    """A média, entre os exercícios, da cobertura de cada conta; a conta ausente num exercício conta como 0 nele."""
    if not cob:
        return {}
    contas = sorted({k for c in cob.values() for k in c})
    return {k: sum(c.get(k) or 0.0 for c in cob.values()) / len(cob) for k in contas}


def referencia(
    hoje: date, taxa: Path = dff.ARQUIVO, pasta: Path = fsds.PASTA, manifesto: Path = sec.MANIFESTO
) -> dict[str, Any]:
    """A referência de cobertura de 2020 a 2024, pela reserva da confirmação (que recusa qualquer dado reservado) e
    pelas funções congeladas do estudo; só a cobertura de cada conta, sem desfecho."""
    a = ANALISE_DA_REFERENCIA
    if reserva.toca_a_reserva(a):
        raise SystemExit("confirmação: a referência de cobertura não pode tocar dados reservados")
    reserva.confere_trimestres_do_estudo(pasta, manifesto)
    e = reserva.le_fsds(a, hoje, pasta, manifesto)
    ea = estudo.empresa_anos(e, taxa)
    s, _ = estudo.motores(ea)
    cob = calculo.cobertura(s, ea.detalhe, a.exercicios)
    nf = s[s.amostra == estudo.AMOSTRA_NF].exercicio.astype(int)
    return {
        "exercicios": list(a.exercicios),
        "trimestres": [a.primeiro_trimestre, a.ultimo_trimestre],
        "nao_financeiras": {str(x): calculo.conta(int((nf == x).sum())) for x in a.exercicios},
        "por_exercicio": cob,
        "media": media_da_cobertura(cob),
    }


def le_referencia(caminho: Path = REFERENCIA) -> dict[str, float]:
    """A média de 2020 a 2024 de cada conta, como `calculo.analisa` a recebe."""
    return {k: float(v) for k, v in json.loads(caminho.read_text(encoding="utf-8"))["media"].items()}


# ---- o ensaio ----


def roda(
    hoje: date,
    saida: Path,
    submissions: Path = itens.ARQUIVO,
    taxa: Path = dff.ARQUIVO,
    referencia_cobertura: Mapping[str, float] | None = None,
    calcula: Callable[..., dict[str, Any]] = calculo.calcula,
    **opcoes: Any,
) -> dict[str, dict[str, Any]]:
    """As sete análises do ensaio, na ordem do calendário: as leituras anuais de 2018 a 2022, a intermediária e a
    final (com a fronteira guardada na intermediária e a parada dela). Cada uma é gravada em `saida` assim que termina
    (o JSON e os relatórios em PT e EN, rotulados como ensaio), e nunca nas pastas da confirmação."""
    relatorio.confere_destinos([saida], ensaio=True)
    saida.mkdir(parents=True, exist_ok=True)
    comum = {"referencia_cobertura": dict(referencia_cobertura or {}), **opcoes}
    out: dict[str, dict[str, Any]] = {}

    def uma(a: Analise, **extra: Any) -> dict[str, Any]:
        r = calcula(a, hoje, submissions, taxa, **comum, **extra)
        (saida / f"{a.nome}.pickle").write_bytes(pickle.dumps(r))
        caminho = saida / f"{a.nome}.json"
        caminho.write_text(json.dumps(r, ensure_ascii=False, indent=1, allow_nan=False) + "\n", encoding="utf-8")
        relatorio.gera(caminho, {"pt": saida / f"{a.nome}.md", "en": saida / "en" / f"{a.nome}.md"})
        out[a.nome] = r
        return r

    for ano in EXERCICIOS:
        uma(analises.ENSAIO[f"ensaio_leitura_{ano}"])
    inter = analises.ENSAIO["ensaio_intermediaria"]
    planejadas = decisao.planejadas_da(inter)
    r1 = uma(inter, planejadas=planejadas)
    fronteira = decisao.Intermediaria.de_json(r1["decisao"]["fronteira"])
    parou = r1["decisao"]["principal"]["rejeita"] is True
    uma(analises.ENSAIO["ensaio_final"], planejadas=planejadas, intermediaria=fronteira, parou=parou)
    return out


# ---- a comparação ----


def _int(x: Any) -> int | None:
    return x if isinstance(x, int) and not isinstance(x, bool) else None


def dr_simples(c: Mapping[str, Any]) -> float | None:
    """A DR simples do v1 refeita das contagens (taxa em alerta − taxa fora de alerta); ausente se alguma contagem
    aparecer como "menos de 5" ou se faltar alguém num dos lados."""
    n, a, p, pa = (_int(c.get(k)) for k in DO_LABORATORIO)
    if None in (n, a, p, pa):
        return None
    assert n is not None and a is not None and p is not None and pa is not None
    if a == 0 or n == a:
        return None
    return pa / a - (p - pa) / (n - a)


def do_registrado(p: Mapping[str, Any]) -> dict[str, Any]:
    """As contagens e a DR simples de um exercício do resultado registrado, com a máscara de "menos de 5"."""
    v1 = p["v1"]
    em, fora = v1["em_alerta"], v1["fora_de_alerta"]
    bruto = {k: p[k] for k in CONTAGENS[:-3]}
    bruto |= {
        "em_alerta_v1": em["empresa_anos"],
        "positivas": em["republicacoes"] + fora["republicacoes"],
        "positivas_em_alerta": em["republicacoes"],
    }
    return {**{k: calculo.conta(int(v)) for k, v in bruto.items()}, "dr_simples": v1["dr"], "_bruto": bruto}


def do_ensaio(la: Mapping[str, Any]) -> dict[str, Any]:
    """As contagens, a DR simples refeita e a DR dentro dos decis de uma leitura anual ou de uma análise do ensaio."""
    v1 = la["v1"]
    c = {k: la[k] for k in CONTAGENS[:-3]}
    c |= {
        "em_alerta_v1": v1["em_alerta"],
        "positivas": v1["positivas"],
        "positivas_em_alerta": v1["positivas_em_alerta"],
    }
    return {**c, "dr_simples": dr_simples(c), "dr_decis": v1["dr"], "decis_fora": v1["decis_fora"]}


def do_laboratorio(t: pd.DataFrame, anos: Iterable[int]) -> dict[str, Any]:
    """As contagens e a DR do v1 dentro dos decis de alavancagem da tabela do US-EXP-005 nos exercícios dados, pelas
    mesmas funções do laboratório (`us_exp_005.dr_nos_decis`, com os decis que ele gravou). A tabela grava o decil mais
    1 (0 sem alavancagem, 1 a 10 os decis; `us_exp_005.py`); aqui ele volta a −1 e 0 a 9, como `us_exp_005.decis`."""
    g = t[t.exercicio.astype(int).isin(list(anos))].reset_index(drop=True)
    x = (g.alerta_mscore | g.alerta_dpo | g.alerta_juro).to_numpy(bool)
    y = g.positiva.to_numpy(bool)
    dec = g.decil_alavancagem.to_numpy(np.int64) - 1
    if len(dec) and (dec.min() < -1 or dec.max() > 9):
        raise ValueError("decil da tabela do US-EXP-005 fora de 0 a 10")
    f, fora = calculo.e5.dr_nos_decis(dec, x, y)
    bruto = {
        "avaliadas_v1": len(g),
        "em_alerta_v1": int(x.sum()),
        "positivas": int(y.sum()),
        "positivas_em_alerta": int((x & y).sum()),
    }
    return {**{k: calculo.conta(v) for k, v in bruto.items()}, "dr_decis": f(np.arange(len(g))), "decis_fora": fora()}


def _mesma_dr(a: float | None, b: float | None) -> bool | None:
    if a is None or b is None:
        return None
    return math.isclose(a, b, rel_tol=0.0, abs_tol=TOLERANCIA)


def confere(ensaio: Mapping[str, Any], outro: Mapping[str, Any], contagens: Sequence[str], drs: Sequence[str]) -> dict:
    """Campo a campo: as contagens iguais (com a mesma máscara) e as DR iguais até 1e-12; None quando a DR simples não
    pode ser refeita (contagem abaixo de 5)."""
    out: dict[str, bool | None] = {k: ensaio[k] == outro[k] for k in contagens}
    out |= {k: _mesma_dr(ensaio.get(k), outro.get(k)) for k in drs}
    return out


def soma_registrada(por: Mapping[str, Any], anos: Iterable[int]) -> dict[str, Any]:
    """As contagens do resultado registrado somadas nos exercícios dados (sem a máscara antes da soma)."""
    brutos = [do_registrado(por[str(a)])["_bruto"] for a in anos]
    return {k: calculo.conta(sum(int(b[k]) for b in brutos)) for k in DO_LABORATORIO}


def compara(
    resultados: Mapping[str, Mapping[str, Any]],
    registrado: Mapping[str, Any],
    tabela: pd.DataFrame,
    dr_do_005: float,
    explicacoes: Mapping[str, Mapping[str, Any]] | None = None,
) -> dict[str, Any]:
    """A comparação do ensaio com o resultado registrado e com o US-EXP-005 (seção 9.3), só com agregados; com o
    diagnóstico dos trimestres de cada exercício (`explica`), cada diferença diz se está explicada."""
    por = registrado["por_exercicio"]
    inteiro = do_laboratorio(tabela, sorted(set(tabela.exercicio.astype(int))))
    out: dict[str, Any] = {
        "us_exp_005_de_2011_a_2024": {
            "dr_decis_publicada": dr_do_005,
            "dr_decis_da_tabela": inteiro["dr_decis"],
            "bate": _mesma_dr(inteiro["dr_decis"], dr_do_005),
        },
        "por_exercicio": {},
        "juntos": {},
    }
    for ano in EXERCICIOS:
        e = do_ensaio(resultados[f"ensaio_leitura_{ano}"]["leitura_anual"])
        reg = {k: v for k, v in do_registrado(por[str(ano)]).items() if k != "_bruto"}
        lab = do_laboratorio(tabela, [ano])
        out["por_exercicio"][str(ano)] = {
            "ensaio": e,
            "registrado": reg,
            "us_exp_005": lab,
            "bate_com_o_registrado": confere(e, reg, CONTAGENS, ["dr_simples"]),
            "bate_com_o_us_exp_005": confere(e, lab, DO_LABORATORIO, ["dr_decis"]),
        }
    for nome in ("ensaio_intermediaria", "ensaio_final"):
        r = resultados[nome]
        anos = r["exercicios"]
        p = r["principal"]
        e = {
            "avaliadas_v1": p["empresa_anos"],
            "em_alerta_v1": p["em_alerta"],
            "positivas": p["positivas"],
            "positivas_em_alerta": p["positivas_em_alerta"],
            "dr_decis": p["dr"],
            "decis_fora": p["decis_fora"],
        }
        reg = soma_registrada(por, anos)
        lab = do_laboratorio(tabela, anos)
        out["juntos"][nome] = {
            "exercicios": anos,
            "ensaio": e,
            "registrado": reg,
            "us_exp_005": lab,
            "bate_com_o_registrado": confere(e, reg, DO_LABORATORIO, []),
            "bate_com_o_us_exp_005": confere(e, lab, DO_LABORATORIO, ["dr_decis"]),
        }
    out["explicacoes"] = {str(k): dict(v) for k, v in (explicacoes or {}).items()}
    out["diferencas"] = diferencas(out)
    ok = bool(out["us_exp_005_de_2011_a_2024"]["bate"])
    out["tudo_bate"] = not out["diferencas"] and ok
    out["toda_diferenca_explicada"] = ok and all(d["explicada"] for d in out["diferencas"])
    return out


def diferencas(c: Mapping[str, Any]) -> list[dict[str, Any]]:
    """Cada campo que não bate (False), com onde e contra quê e se o diagnóstico dos trimestres o explica; None (DR
    simples não refeita) não é diferença."""
    out = []
    for grupo in ("por_exercicio", "juntos"):
        for onde, x in c[grupo].items():
            for contra in ("registrado", "us_exp_005"):
                for campo, ok in x[f"bate_com_o_{contra}"].items():
                    if ok is False:
                        d = {"onde": onde, "contra": contra, "campo": campo}
                        out.append(d | {"explicada": explicada(d, x, c.get("explicacoes") or {})})
    return out


EXPLICAVEIS = ("empresa_anos", estudo.FORA_SEM_VERSAO)


def explicada(d: Mapping[str, str], x: Mapping[str, Any], explicacoes: Mapping[str, Mapping[str, Any]]) -> bool:
    """Uma diferença contra o registrado nas empresa-anos ou nas sem versão pública de um exercício é explicada pelo
    diagnóstico quando as empresa-anos que só aparecem nos trimestres depois dos da leitura anual são todas sem versão
    pública, o resto é igual e a soma fecha: o ensaio mais essas empresa-anos dá o registrado."""
    ex = explicacoes.get(d["onde"])
    if ex is None or d["contra"] != "registrado" or d["campo"] not in EXPLICAVEIS:
        return False
    n, e, r = _int(ex["so_depois_da_leitura_anual"]), _int(x["ensaio"][d["campo"]]), _int(x["registrado"][d["campo"]])
    return bool(ex["explica"]) and n is not None and e is not None and r is not None and e + n == r


# ---- o diagnóstico dos trimestres ----

COLUNAS_DO_DIAGNOSTICO = (
    "avaliada",
    "em_alerta",
    "alerta_mscore",
    "alerta_dpo",
    "alerta_juro",
    "mscore",
    "alavancagem",
    "versao",
    "data_corte",
)
BOOLEANAS = frozenset({"avaliada", "em_alerta", "alerta_mscore", "alerta_dpo", "alerta_juro"})
NUMERICAS = frozenset({"mscore", "alavancagem"})


@dataclass(frozen=True)
class AteOFimDoEstudo(Analise):
    """Um exercício lido com todos os trimestres até 2025q4, como no estudo registrado: só para o diagnóstico, pela
    reserva da confirmação (que confere o SHA-256 de cada trimestre e recusa qualquer dado reservado)."""

    @property
    def ultimo_trimestre(self) -> str:
        return reserva.ULTIMO_TRIMESTRE_LIDO


def _iguais(a: pd.Series, b: pd.Series, coluna: str) -> np.ndarray:
    """Valor a valor: booleanos com o ausente como falso; números com dois ausentes iguais; o resto como texto."""
    if coluna in BOOLEANAS:
        out: np.ndarray = calculo._sim(a) == calculo._sim(b)
        return out
    if coluna in NUMERICAS:
        x, y = a.astype(float).to_numpy(), b.astype(float).to_numpy()
        out = (x == y) | (np.isnan(x) & np.isnan(y))
        return out
    out = a.astype(str).to_numpy() == b.astype(str).to_numpy()
    return out


def diferenca_de_trimestres(curta: pd.DataFrame, longa: pd.DataFrame, ano: int) -> dict[str, Any]:
    """As empresa-anos de um exercício na leitura anual do ensaio (`curta`) contra as da leitura com todos os
    trimestres até 2025q4 (`longa`), pela empresa-ano (companhia e data de referência), só com agregados: quantas só
    aparecem depois e em que exclusão caem; se a exclusão é a mesma nas comuns; e se, nas não financeiras comuns, as
    colunas do v1 (avaliada, alerta e sinais, M-score, alavancagem, versão e corte) são iguais."""
    k = ["cd_cvm", "dt_refer"]
    c = curta[curta.exercicio.astype(int) == ano].set_index(k)
    lo = longa[longa.exercicio.astype(int) == ano].set_index(k)
    so_depois, so_antes = lo.index.difference(c.index), c.index.difference(lo.index)
    comuns = c.index.intersection(lo.index)
    amostra_igual = bool((c.loc[comuns, "amostra"].to_numpy() == lo.loc[comuns, "amostra"].to_numpy()).all())
    nf = comuns[(c.loc[comuns, "amostra"] == estudo.AMOSTRA_NF).to_numpy()]
    diferentes = [x for x in COLUNAS_DO_DIAGNOSTICO if not _iguais(c.loc[nf, x], lo.loc[nf, x], x).all()]
    versao = ~_iguais(c.loc[comuns, "versao"], lo.loc[comuns, "versao"], "versao")
    amostras = Counter(lo.loc[so_depois, "amostra"].tolist())
    return {
        "exercicio": ano,
        "empresa_anos_na_leitura_anual": calculo.conta(len(c)),
        "empresa_anos_ate_2025q4": calculo.conta(len(lo)),
        "so_depois_da_leitura_anual": calculo.conta(len(so_depois)),
        "exclusao_das_que_so_aparecem_depois": {str(a): calculo.conta(n) for a, n in sorted(amostras.items())},
        "so_na_leitura_anual": calculo.conta(len(so_antes)),
        "exclusao_igual_nas_comuns": amostra_igual,
        "nao_financeiras_comuns": calculo.conta(len(nf)),
        "colunas_diferentes_nas_nao_financeiras": diferentes,
        "versao_diferente_por_exclusao": {
            str(a): calculo.conta(n) for a, n in sorted(Counter(c.loc[comuns[versao], "amostra"].tolist()).items())
        },
        "explica": not len(so_antes) and set(amostras) <= {estudo.FORA_SEM_VERSAO} and amostra_igual and not diferentes,
    }


def explica(
    ano: int, hoje: date, taxa: Path = dff.ARQUIVO, pasta: Path = fsds.PASTA, manifesto: Path = sec.MANIFESTO
) -> dict[str, Any]:
    """O diagnóstico de um exercício do ensaio: a leitura anual (os trimestres dela) contra a leitura com todos os
    trimestres até 2025q4, as duas pela reserva da confirmação e pelas funções congeladas do estudo, sem desfecho."""
    curta = analises.ENSAIO[f"ensaio_leitura_{ano}"]
    longa = AteOFimDoEstudo(f"diagnostico_{ano}", analises.DESCRICAO, (ano,), ensaio=True)

    def tabela(a: Analise) -> pd.DataFrame:
        s, _ = estudo.motores(estudo.empresa_anos(reserva.le_fsds(a, hoje, pasta, manifesto), taxa))
        return s

    d = diferenca_de_trimestres(tabela(curta), tabela(longa), ano)
    d["trimestres"] = {
        "leitura_anual": [curta.primeiro_trimestre, curta.ultimo_trimestre],
        "ate_o_fim_do_estudo": [longa.primeiro_trimestre, longa.ultimo_trimestre],
    }
    return d


def a_explicar(resultados: Mapping[str, Mapping[str, Any]], registrado: Mapping[str, Any]) -> list[int]:
    """Os exercícios em que as empresa-anos ou as sem versão pública da leitura anual diferem das do registrado."""
    out = []
    for ano in EXERCICIOS:
        e = do_ensaio(resultados[f"ensaio_leitura_{ano}"]["leitura_anual"])
        reg = do_registrado(registrado["por_exercicio"][str(ano)])
        if any(e[k] != reg[k] for k in EXPLICAVEIS):
            out.append(ano)
    return out


def calendario(resultados: Mapping[str, Mapping[str, Any]]) -> dict[str, Any]:
    """O que cada análise do ensaio abriu e o que guardou antes do desfecho (a fração e as fronteiras); as estatísticas
    e a decisão da final ficam só nas saídas inteiras, fora do Git. O que a final guarda antes do desfecho dela inclui
    se a intermediária parou (o c2 só existe quando ela não parou)."""
    out: dict[str, Any] = {}
    for nome, r in resultados.items():
        x: dict[str, Any] = {
            k: r[k] for k in ("papel", "exercicios", "trimestres", "ultima_data_8k", "data_do_calculo")
        }
        x["observadas"] = r["observadas"]
        x["guardado_antes_do_desfecho"] = r["guardado_antes_do_desfecho"]
        if "fracao" in r:
            x["fracao"] = r["fracao"]
        x["chegou_a_decisao"] = "decisao" in r if r["papel"] != analises.DESCRICAO else None
        x["contas_abaixo_de_metade"] = len(r["cobertura"]["abaixo_de_metade"] or [])
        out[nome] = x
    return out


def sha256(caminho: Path) -> str:
    h = hashlib.sha256()
    with caminho.open("rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def commit() -> str:
    return subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=RAIZ, capture_output=True, text=True, check=True
    ).stdout.strip()


def resumo(
    resultados: Mapping[str, Mapping[str, Any]],
    comparacao: Mapping[str, Any],
    execucao: Mapping[str, Any],
) -> dict[str, Any]:
    """O resumo versionado: o rótulo, a execução, o calendário do ensaio, as planejadas e a comparação."""
    return {
        "rotulo": ROTULO,
        "secao": "9.3",
        "execucao": dict(execucao),
        "planejadas": decisao.planejadas_da(analises.ENSAIO["ensaio_intermediaria"]),
        "anos_das_planejadas": [analises.PLANEJADAS_DO_ENSAIO.start, analises.PLANEJADAS_DO_ENSAIO.stop - 1],
        "analises": calendario(resultados),
        "comparacao": dict(comparacao),
    }


# ---- o relatório curto, gerado do resumo ----

T: dict[str, dict[str, Any]] = {
    "pt": {
        "titulo": "# Ensaio do código da confirmação dos EUA",
        "intro": (
            "O pipeline inteiro da confirmação (rascunho do pré-registro, seção 9.3) rodou nos exercícios de 2018 a "
            "2022, no lugar dos de 2025 a 2029, com tudo deslocado 7 anos e só com os arquivos já baixados. Esses "
            "dados já foram vistos no laboratório e no resultado registrado: os números abaixo não são evidência e só "
            "conferem o código. As saídas inteiras de cada análise ficaram fora do Git; aqui, só os agregados da "
            "comparação, gerados de [`confirmacao_eua_ensaio.json`](confirmacao_eua_ensaio.json). Contagem de 1 a 4 "
            'empresa-anos aparece como "menos de 5", e o zero, como 0. Alerta, não acusação.'
        ),
        "execucao": "## Execução",
        "commit": "Commit do código",
        "commit_comparacao": "Commit da comparação e do diagnóstico",
        "regeneracao": (
            "Regenerado sem nova execução em {data}, das saídas guardadas e do diagnóstico de `{diag}`, com a máscara "
            "nova (o zero como 0; decisão de Roberto de 08/12/2026); o código é o do commit que versiona este "
            "relatório, sobre `{base}`"
        ),
        "data": "Data do ensaio",
        "reamostragens": "Reamostragens e semente",
        "entradas": "Entradas (SHA-256)",
        "calendario": "## O calendário do ensaio",
        "analise": "Análise",
        "exercicios": "Exercícios",
        "trimestres": "Trimestres",
        "ultima_8k": "8-K até",
        "observadas": "Observadas",
        "decisao": "Chegou à decisão",
        "quedas": "Contas abaixo de metade",
        "sim": "sim",
        "nao": "não",
        "na": "—",
        "fracao": (
            "Planejadas: {planejadas}, a média das avaliadas pelo v1 de {a0} a {a1} vezes 5. Na intermediária, fração "
            "observada {t1} (esperada {esperada}), fronteira c1 = {c1}, guardada antes do desfecho; na final, t1′ = "
            "{t1l} e c2 = {c2}, também guardada antes do desfecho."
        ),
        "fracao_sem_teste": (
            "Planejadas: {planejadas}, a média das avaliadas pelo v1 de {a0} a {a1} vezes 5. Na intermediária, fração "
            "observada {t1}: pela regra de borda, só descreve."
        ),
        "comparacao": "## A comparação (seção 9.3)",
        "us005": (
            "A tabela por empresa-ano do US-EXP-005 reproduz a DR do v1 dentro dos decis de 2011 a 2024 publicada no "
            "JSON dele: {publicada} publicada, {refeita} refeita da tabela."
        ),
        "us005_nao": (
            "A tabela por empresa-ano do US-EXP-005 não reproduz a DR do v1 dentro dos decis de 2011 a 2024 publicada "
            "no JSON dele: {publicada} publicada, {refeita} refeita da tabela."
        ),
        "por_exercicio": "### Por exercício: contagens contra o resultado registrado",
        "mascara": (
            'Quando as duas contagens aparecem como "menos de 5", "sim" quer dizer que as duas vão de 1 a 4; '
            "a DR simples só é refeita das contagens quando nenhuma delas está mascarada."
        ),
        "drs": "### Por exercício: as DR",
        "juntos": "### A intermediária e a final, com os exercícios juntos",
        "exercicio": "Exercício",
        "fonte": "Fonte",
        "ensaio": "Ensaio",
        "registrado": "Registrado",
        "us_exp_005": "US-EXP-005",
        "bate": "Bate",
        "dr_simples": "DR simples",
        "dr_decis": "DR nos decis",
        "colunas": {
            "empresa_anos": "Empresa-anos",
            "fora_sem_versao_publica": "Sem versão",
            "fora_financeira": "Financeiras",
            "fora_spac": "SPAC",
            "fora_sem_receita": "Sem receita",
            "nao_financeiras": "Não financeiras",
            "avaliadas_v1": "Avaliadas v1",
            "em_alerta_v1": "Em alerta",
            "positivas": "Positivas",
            "positivas_em_alerta": "Positivas em alerta",
        },
        "nao_refeita": "não refeita (contagem abaixo de 5)",
        "tudo_bate": "Todas as contagens e todas as DR do ensaio batem com as do resultado registrado e do US-EXP-005.",
        "diferencas": "### As diferenças",
        "diferenca": "- {onde}, {campo}, contra o {contra}: {estado}.",
        "explicada": "explicada abaixo",
        "sem_explicacao": "sem explicação, a explicar antes do congelamento",
        "contra": {"registrado": "registrado", "us_exp_005": "US-EXP-005"},
        "toda_explicada": (
            "Todas as diferenças estão explicadas, e todas as outras contagens e DR batem com as do resultado "
            "registrado e do US-EXP-005."
        ),
        "explicacao": (
            "- **{ano}:** a leitura anual abre os trimestres de {c0} a {c1}; o estudo registrado abriu todos até {l1}. "
            "{n} empresa-anos do exercício só aparecem nos trimestres depois de {c1} (a entrega veio depois), e todas "
            'caem na exclusão "sem versão pública no corte"; nenhuma aparece só na leitura anual. Nas outras, a '
            "exclusão é a mesma, e nas {nf} não financeiras comuns a avaliação do v1, o alerta e os sinais, o M-score, "
            "a alavancagem, a versão e o corte são iguais. A amostra avaliada não muda."
        ),
        "nao_explica": "- **{ano}:** o diagnóstico dos trimestres não explica a diferença.",
    },
    "en": {
        "titulo": "# US confirmation code rehearsal",
        "intro": (
            "The whole confirmation pipeline (preregistration draft, section 9.3) ran on fiscal years 2018 to 2022, in "
            "place of 2025 to 2029, with everything shifted 7 years and only with the files already downloaded. These "
            "data were already seen in the lab and in the registered result: the numbers below are not evidence and "
            "only check the code. Each analysis's full outputs stayed outside Git; here, only the comparison's "
            "aggregates, generated from [`confirmacao_eua_ensaio.json`](../confirmacao_eua_ensaio.json). A count of 1 "
            'to 4 firm-years appears as "fewer than 5", and zero as 0. An alert, not an accusation.'
        ),
        "execucao": "## Run",
        "commit": "Code commit",
        "commit_comparacao": "Comparison and diagnosis commit",
        "regeneracao": (
            "Regenerated without a new run on {data}, from the stored outputs and the diagnosis of `{diag}`, with the "
            "new mask (zero as 0; Roberto's decision of 2026-12-08); the code is that of the commit that versions this "
            "report, on top of `{base}`"
        ),
        "data": "Rehearsal date",
        "reamostragens": "Resamples and seed",
        "entradas": "Inputs (SHA-256)",
        "calendario": "## The rehearsal calendar",
        "analise": "Analysis",
        "exercicios": "Fiscal years",
        "trimestres": "Quarters",
        "ultima_8k": "8-Ks up to",
        "observadas": "Observed",
        "decisao": "Reached the decision",
        "quedas": "Accounts below half",
        "sim": "yes",
        "nao": "no",
        "na": "—",
        "fracao": (
            "Planned: {planejadas}, the mean of firm-years assessed by v1 from {a0} to {a1} times 5. At the interim, "
            "observed fraction {t1} (expected {esperada}), boundary c1 = {c1}, stored before the outcome; at the "
            "final, t1′ = {t1l} and c2 = {c2}, also stored before the outcome."
        ),
        "fracao_sem_teste": (
            "Planned: {planejadas}, the mean of firm-years assessed by v1 from {a0} to {a1} times 5. At the interim, "
            "observed fraction {t1}: under the edge rule, it only describes."
        ),
        "comparacao": "## The comparison (section 9.3)",
        "us005": (
            "The US-EXP-005 firm-year table reproduces the v1 DR within deciles for 2011 to 2024 published in its "
            "JSON: {publicada} published, {refeita} recomputed from the table."
        ),
        "us005_nao": (
            "The US-EXP-005 firm-year table does not reproduce the v1 DR within deciles for 2011 to 2024 published in "
            "its JSON: {publicada} published, {refeita} recomputed from the table."
        ),
        "por_exercicio": "### By fiscal year: counts against the registered result",
        "mascara": (
            'When both counts appear as "fewer than 5", "yes" means that both are from 1 to 4; the simple DR is only '
            "recomputed from the counts when none of them is masked."
        ),
        "drs": "### By fiscal year: the DRs",
        "juntos": "### The interim and the final, with the fiscal years pooled",
        "exercicio": "Fiscal year",
        "fonte": "Source",
        "ensaio": "Rehearsal",
        "registrado": "Registered",
        "us_exp_005": "US-EXP-005",
        "bate": "Matches",
        "dr_simples": "Simple DR",
        "dr_decis": "DR within deciles",
        "colunas": {
            "empresa_anos": "Firm-years",
            "fora_sem_versao_publica": "No version",
            "fora_financeira": "Financials",
            "fora_spac": "SPAC",
            "fora_sem_receita": "No revenue",
            "nao_financeiras": "Non-financials",
            "avaliadas_v1": "Assessed v1",
            "em_alerta_v1": "On alert",
            "positivas": "Positives",
            "positivas_em_alerta": "Positives on alert",
        },
        "nao_refeita": "not recomputed (count below 5)",
        "tudo_bate": "All the rehearsal's counts and DRs match those of the registered result and of US-EXP-005.",
        "diferencas": "### The differences",
        "diferenca": "- {onde}, {campo}, against the {contra}: {estado}.",
        "explicada": "explained below",
        "sem_explicacao": "not explained, to be explained before the freeze",
        "contra": {"registrado": "registered result", "us_exp_005": "US-EXP-005"},
        "toda_explicada": (
            "All the differences are explained, and all the other counts and DRs match those of the registered result "
            "and of US-EXP-005."
        ),
        "explicacao": (
            "- **{ano}:** the annual reading opens the quarters from {c0} to {c1}; the registered study opened all "
            "of them up to {l1}. {n} firm-years of the fiscal year only appear in the quarters after {c1} (the filing "
            'came later), and all of them fall into the "no public version at the cutoff" exclusion; none appears '
            "only in the annual reading. In the others, the exclusion is the same, and in the {nf} common "
            "non-financials the v1 assessment, the alert and the signals, the M-score, the leverage, the version and "
            "the cutoff are equal. "
            "The assessed sample does not change."
        ),
        "nao_explica": "- **{ano}:** the quarter diagnosis does not explain the difference.",
    },
}


def _n(x: Any, lang: str) -> str:
    return relatorio.contagem(x, lang)


def _pp(x: float | None, lang: str) -> str:
    return relatorio.pontos(x, lang)


def _num(x: float | None, casas: int, lang: str) -> str:
    return relatorio.numero(x, casas, lang)


def _data(iso: str, lang: str) -> str:
    """Uma data AAAA-MM-DD do JSON: DD/MM/AAAA em PT, como está em EN."""
    return f"{iso[8:10]}/{iso[5:7]}/{iso[:4]}" if lang == "pt" else iso


def _ok(x: bool | None, lang: str) -> str:
    t = T[lang]
    return t["na"] if x is None else t["sim"] if x else t["nao"]


def documento_curto(r: Mapping[str, Any], lang: str) -> str:
    """O relatório curto numa língua, só com os números do resumo."""
    t = T[lang]
    ex, c = r["execucao"], r["comparacao"]
    out = [t["titulo"], "", f"**{ROTULO[lang]}**", "", t["intro"], "", t["execucao"], ""]
    out += [f"- {t['commit']}: `{ex['commit'][:7]}`"]
    if "commit_da_comparacao" in ex:
        out.append(f"- {t['commit_comparacao']}: `{ex['commit_da_comparacao'][:7]}`")
    if "regeneracao" in ex:
        g = ex["regeneracao"]
        diag = ex["commit_da_comparacao"][:7]
        out.append("- " + t["regeneracao"].format(data=_data(g["data"], lang), diag=diag, base=g["base"][:7]))
    out.append(f"- {t['data']}: {_data(ex['data_do_ensaio'], lang)}")
    out += [f"- {t['reamostragens']}: {_n(ex['reamostragens'], lang)}; `{ex['semente']}`", f"- {t['entradas']}:"]
    out += [f"  - `{nome}`: `{sha}`" for nome, sha in ex["entradas"].items()]
    out += ["", t["calendario"], ""]
    linhas = []
    for nome, a in r["analises"].items():
        anos = a["exercicios"]
        linhas.append(
            [
                f"`{nome}`",
                f"{anos[0]}–{anos[-1]}" if len(anos) > 1 else str(anos[0]),
                f"{a['trimestres'][0]}–{a['trimestres'][1]}",
                _data(a["ultima_data_8k"], lang),
                _n(a["observadas"], lang),
                _ok(a["chegou_a_decisao"], lang),
                _n(a["contas_abaixo_de_metade"], lang),
            ]
        )
    cab = [t["analise"], t["exercicios"], t["trimestres"], t["ultima_8k"], t["observadas"], t["decisao"], t["quedas"]]
    out += relatorio._tabela(cab, linhas) + [""]
    inter, final = r["analises"]["ensaio_intermediaria"], r["analises"]["ensaio_final"]
    fr = inter["guardado_antes_do_desfecho"]["fronteira"]
    a0, a1 = r["anos_das_planejadas"]
    gf = final["guardado_antes_do_desfecho"]
    t1_linha = gf["observadas_da_intermediaria"] / final["observadas"]
    if fr["testa"]:
        out.append(
            t["fracao"].format(
                planejadas=_n(r["planejadas"], lang),
                a0=a0,
                a1=a1,
                t1=_num(fr["t1"], 3, lang),
                esperada=_num(inter["fracao"]["esperada"], 3, lang),
                c1=_num(fr["c1"], 3, lang),
                t1l=_num(t1_linha, 3, lang),
                c2=_num(gf["c2"], 3, lang),
            )
        )
    else:
        out.append(
            t["fracao_sem_teste"].format(planejadas=_n(r["planejadas"], lang), a0=a0, a1=a1, t1=_num(fr["t1"], 3, lang))
        )
    out += ["", t["comparacao"], ""]
    u = c["us_exp_005_de_2011_a_2024"]
    chave = "us005" if u["bate"] else "us005_nao"
    out += [
        t[chave].format(publicada=_pp(u["dr_decis_publicada"], lang), refeita=_pp(u["dr_decis_da_tabela"], lang)),
        "",
    ]
    col = t["colunas"]
    out += [t["por_exercicio"], "", t["mascara"], ""]
    linhas = []
    for ano, x in c["por_exercicio"].items():
        for fonte in ("ensaio", "registrado"):
            linhas.append([ano, t[fonte], *(_n(x[fonte][k], lang) for k in CONTAGENS)])
        b = x["bate_com_o_registrado"]
        linhas.append([ano, t["bate"], *(_ok(b[k], lang) for k in CONTAGENS)])
    out += relatorio._tabela([t["exercicio"], t["fonte"], *(col[k] for k in CONTAGENS)], linhas) + [""]
    out += [t["drs"], ""]
    linhas = []
    for ano, x in c["por_exercicio"].items():
        e, reg, lab = x["ensaio"], x["registrado"], x["us_exp_005"]
        br, bl = x["bate_com_o_registrado"]["dr_simples"], x["bate_com_o_us_exp_005"]["dr_decis"]
        simples = _pp(e["dr_simples"], lang) if e["dr_simples"] is not None else t["nao_refeita"]
        linhas.append(
            [
                ano,
                simples,
                _pp(reg["dr_simples"], lang),
                _ok(br, lang),
                _pp(e["dr_decis"], lang),
                _pp(lab["dr_decis"], lang),
                _ok(bl, lang),
            ]
        )
    cab = [
        t["exercicio"],
        f"{t['dr_simples']}, {t['ensaio'].lower()}",
        f"{t['dr_simples']}, {t['registrado'].lower()}",
        t["bate"],
        f"{t['dr_decis']}, {t['ensaio'].lower()}",
        f"{t['dr_decis']}, {t['us_exp_005']}",
        t["bate"],
    ]
    out += relatorio._tabela(cab, linhas) + [""]
    out += [t["juntos"], ""]
    linhas = []
    for nome, x in c["juntos"].items():
        for fonte in ("ensaio", "registrado", "us_exp_005"):
            dr = _pp(x[fonte]["dr_decis"], lang) if "dr_decis" in x[fonte] else t["na"]
            linhas.append([f"`{nome}`", t[fonte], *(_n(x[fonte][k], lang) for k in DO_LABORATORIO), dr])
    cab = [t["analise"], t["fonte"], *(col[k] for k in DO_LABORATORIO), t["dr_decis"]]
    out += relatorio._tabela(cab, linhas) + [""]
    if c["tudo_bate"]:
        out.append(t["tudo_bate"])
        return "\n".join(out) + "\n"
    out += [t["diferencas"], ""]
    for d in c["diferencas"]:
        estado = t["explicada"] if d["explicada"] else t["sem_explicacao"]
        campo = col.get(d["campo"], d["campo"])
        out.append(t["diferenca"].format(onde=d["onde"], campo=campo, contra=t["contra"][d["contra"]], estado=estado))
    out.append("")
    for ano, ex in c.get("explicacoes", {}).items():
        if not ex["explica"]:
            out.append(t["nao_explica"].format(ano=ano))
            continue
        tr = ex["trimestres"]
        n, nf = _n(ex["so_depois_da_leitura_anual"], lang), _n(ex["nao_financeiras_comuns"], lang)
        c0, c1 = tr["leitura_anual"]
        out.append(t["explicacao"].format(ano=ano, c0=c0, c1=c1, l1=tr["ate_o_fim_do_estudo"][1], n=n, nf=nf))
    if c.get("explicacoes"):
        out.append("")
    if c.get("toda_diferenca_explicada"):
        out.append(t["toda_explicada"])
    return "\n".join(out) + "\n"


def escreve_relatorios(r: Mapping[str, Any], destinos: Mapping[str, Path] = RELATORIOS) -> None:
    for lang, destino in destinos.items():
        destino.write_text(documento_curto(r, lang), encoding="utf-8")


# ---- a linha de comando ----


def _json(caminho: Path, valor: Any) -> None:
    caminho.write_text(json.dumps(valor, ensure_ascii=False, indent=1, allow_nan=False) + "\n", encoding="utf-8")


NOMES = tuple(f"ensaio_leitura_{a}" for a in EXERCICIOS) + ("ensaio_intermediaria", "ensaio_final")


def le_saidas(saida: Path) -> dict[str, dict[str, Any]]:
    """As sete análises gravadas pelo ensaio, na ordem do calendário."""
    return {n: json.loads((saida / f"{n}.json").read_text(encoding="utf-8")) for n in NOMES}


def compara_e_escreve(
    saida: Path, hoje: date, resumo_destino: Path, destinos: Mapping[str, Path], referencia_usada: Path
) -> dict[str, Any]:
    """A comparação em cima das análises gravadas em `saida` (com a execução delas, `execucao.json`), o diagnóstico
    dos trimestres nos exercícios com diferença nas empresa-anos, o resumo e os relatórios curtos."""
    resultados = le_saidas(saida)
    ens = json.loads((saida / "execucao.json").read_text(encoding="utf-8"))
    registrado = json.loads(decisao.RESULTADO.read_text(encoding="utf-8"))
    explicacoes = {str(a): explica(a, hoje) for a in a_explicar(resultados, registrado)}
    tabela, sha_tabela = _tabela_do_005()
    comparacao = compara(resultados, registrado, tabela, _dr_publicada_do_005(), explicacoes)
    execucao = ens | {
        "commit_da_comparacao": commit(),
        "data_da_comparacao": hoje.isoformat(),
        "entradas": {
            "submissions.zip": sha256(itens.ARQUIVO),
            "eua_dff.csv": sha256(dff.ARQUIVO),
            TABELA_DO_005: sha_tabela,
            referencia_usada.name: sha256(referencia_usada),
        },
    }
    r = resumo(resultados, comparacao, execucao)
    _json(resumo_destino, r)
    escreve_relatorios(r, destinos)
    return r


# ---- a regeneração com a máscara nova, sem nova execução ----


def mascaradas(valor: Any, onde: str = "") -> list[str]:
    """Onde aparece "menos de 5" num JSON."""
    if isinstance(valor, Mapping):
        return [x for k, v in valor.items() for x in mascaradas(v, f"{onde}/{k}")]
    if isinstance(valor, list):
        return [x for i, v in enumerate(valor) for x in mascaradas(v, f"{onde}/{i}")]
    return [onde] if valor == calculo.MENOS_DE_5 else []


def explicacao_na_mascara_nova(ex: Mapping[str, Any]) -> dict[str, Any]:
    """Uma explicação guardada com a máscara antiga (de 0 a 4 como "menos de 5") na máscara nova (o zero como 0; seção
    0 do rascunho). Só "so_na_leitura_anual" volta a 0, e só quando o diagnóstico explica, porque explicar exige que ela
    seja zero (`diferenca_de_trimestres`); qualquer outro "menos de 5" pode ser 0 ou de 1 a 4, e aí só um novo
    diagnóstico diria: a regeneração para."""
    out = dict(ex)
    if ex.get("explica") is True and ex.get("so_na_leitura_anual") == calculo.MENOS_DE_5:
        out["so_na_leitura_anual"] = 0
    if resto := mascaradas(out):
        raise SystemExit(f"ensaio: contagem mascarada na explicação guardada, sem como saber se é 0: {resto}")
    return out


def regenera(
    saida: Path,
    anterior: Path,
    hoje: date,
    resumo_destino: Path,
    destinos: Mapping[str, Path],
    registrado: Mapping[str, Any] | None = None,
    tabela: tuple[pd.DataFrame, str] | None = None,
    dr_do_005: float | None = None,
) -> dict[str, Any]:
    """O resumo e os relatórios curtos refeitos só das saídas já calculadas (`saida`) e do diagnóstico guardado no
    resumo anterior, com a máscara nova (decisão de Roberto de 08/12/2026), sem nova execução e sem abrir nenhum dado.
    Para se alguma saída guardada tiver "menos de 5" (gravada com a máscara antiga, pode ser 0), se os exercícios a
    explicar mudarem ou se a tabela do US-EXP-005 não for a da comparação anterior."""
    resultados = le_saidas(saida)
    if resto := mascaradas(resultados):
        raise SystemExit(f"ensaio: contagem mascarada nas saídas guardadas, sem como saber se é 0: {resto[:5]}")
    ant = json.loads(anterior.read_text(encoding="utf-8"))
    ens = json.loads((saida / "execucao.json").read_text(encoding="utf-8"))
    execucao = dict(ant["execucao"])
    if any(execucao.get(k) != v for k, v in ens.items()):
        raise SystemExit("ensaio: o resumo anterior não é o destas saídas")
    registrado = registrado if registrado is not None else json.loads(decisao.RESULTADO.read_text(encoding="utf-8"))
    explicacoes = {a: explicacao_na_mascara_nova(x) for a, x in ant["comparacao"].get("explicacoes", {}).items()}
    if sorted(explicacoes) != [str(a) for a in a_explicar(resultados, registrado)]:
        raise SystemExit("ensaio: os exercícios a explicar mudaram; só um novo diagnóstico os explicaria")
    t, sha_tabela = tabela if tabela is not None else _tabela_do_005()
    if execucao["entradas"].get(TABELA_DO_005) != sha_tabela:
        raise SystemExit("ensaio: a tabela do US-EXP-005 não é a da comparação anterior")
    dr = dr_do_005 if dr_do_005 is not None else _dr_publicada_do_005()
    comparacao = compara(resultados, registrado, t, dr, explicacoes)
    execucao["regeneracao"] = {
        "data": hoje.isoformat(),
        "base": commit(),
        "resumo_anterior": sha256(anterior),
        "motivo": "a máscara nova: o zero como 0 (decisão de Roberto de 08/12/2026)",
    }
    r = resumo(resultados, comparacao, execucao)
    _json(resumo_destino, r)
    escreve_relatorios(r, destinos)
    return r


def main(argv: Sequence[str] | None = None) -> None:
    p = argparse.ArgumentParser(prog="python -m chiocca.confirmacao_eua.ensaio", description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="comando", required=True)
    ref = sub.add_parser("referencia", help="a referência de cobertura de 2020 a 2024")
    ref.add_argument("--destino", type=Path, default=REFERENCIA)
    for nome, ajuda in (("ensaio", "as sete análises do ensaio e a comparação"), ("compara", "só a comparação")):
        x = sub.add_parser(nome, help=ajuda)
        x.add_argument("--saida", type=Path, required=True, help="a pasta das saídas inteiras, fora do Git")
        x.add_argument("--resumo", type=Path, default=RESUMO)
        x.add_argument("--pt", type=Path, default=RELATORIOS["pt"])
        x.add_argument("--en", type=Path, default=RELATORIOS["en"])
        x.add_argument("--referencia", type=Path, default=REFERENCIA)
    g = sub.add_parser("regenera", help="o resumo e os relatórios refeitos das saídas guardadas, sem nova execução")
    g.add_argument("--saida", type=Path, required=True, help="a pasta das saídas inteiras, fora do Git")
    g.add_argument("--anterior", type=Path, required=True, help="o resumo anterior, com o diagnóstico guardado")
    g.add_argument("--resumo", type=Path, default=RESUMO)
    g.add_argument("--pt", type=Path, default=RELATORIOS["pt"])
    g.add_argument("--en", type=Path, default=RELATORIOS["en"])
    a = p.parse_args(argv)
    hoje = date.today()
    if a.comando == "referencia":
        r = {"execucao": {"commit": commit(), "data": hoje.isoformat(), "dff": sha256(dff.ARQUIVO)}, **referencia(hoje)}
        _json(a.destino, r)
        return
    if a.comando == "regenera":
        regenera(a.saida, a.anterior, hoje, a.resumo, {"pt": a.pt, "en": a.en})
        return
    if a.comando == "ensaio":
        inicio = datetime.now(timezone.utc).isoformat(timespec="seconds")
        roda(hoje, a.saida, referencia_cobertura=le_referencia(a.referencia))
        execucao = {
            "commit": commit(),
            "data_do_ensaio": hoje.isoformat(),
            "inicio": inicio,
            "fim": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "reamostragens": calculo.REAMOSTRAGENS,
            "semente": calculo.SEMENTE,
        }
        _json(a.saida / "execucao.json", execucao)
    compara_e_escreve(a.saida, hoje, a.resumo, {"pt": a.pt, "en": a.en}, a.referencia)


def _tabela_do_005() -> tuple[pd.DataFrame, str]:
    from chiocca.laboratorio import reserva as reserva_do_laboratorio

    return reserva_do_laboratorio.le_intermediario(TABELA_DO_005)


def _dr_publicada_do_005(caminho: Path = RESULTADO_DO_005) -> float:
    celulas = json.loads(caminho.read_text(encoding="utf-8"))["parte_a"]["regras_e_sinais"]["celulas"]
    return float(next(x for x in celulas if x["regra"] == "v1")["dr_decis"])


if __name__ == "__main__":
    main()
