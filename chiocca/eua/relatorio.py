"""Relatório do estudo dos EUA, gerado do resultado do cálculo único (`docs/eua_resultado.json`), em PT e EN.

Escrito antes do cálculo único (pedido de 25/11/2026, sétima rodada), com os critérios de cada previsão da seção 9 do
pré-registro fixados antes de qualquer resultado; o relatório só mostra o que o cálculo gravou, sem reinterpretar. Só
agregados: nenhuma lista ou ordem de companhias por alerta. Um teste confere que os documentos são a saída deste módulo.

Critérios das previsões (seção 9 do pré-registro dos EUA), conferidos no resultado como saiu:
- cada faixa é conferida no número arredondado (meio para cima) à precisão em que a previsão foi escrita: as taxas de
  alerta do v1 e as dos AAERs em porcentagem inteira; a do v2 e a do desfecho com uma casa; as razões de taxas com uma
  casa. O valor sem arredondar aparece ao lado;
- 1: a taxa de alerta do v1 (entre as não financeiras avaliadas pelo v1) de cada exercício de 2011 a 2024 entre 25% e
  45%; confirmada só se todos os exercícios ficam na faixa;
- 2: a taxa de alerta do v2 (entre as avaliadas pelo v2) de cada exercício entre 10,0% e 11,0%; idem;
- 3: a taxa do desfecho nas empresa-anos avaliadas pelo v1, com todos os exercícios juntos, entre 1,5% e 4,0%;
- 4: a DR do v1 positiva, a razão de taxas entre 1,1 e 1,5 e o resultado "associação positiva" (a previsão dizia "mais
  provável que não"; o resultado observado é a terceira parte); confirmada só com as três;
- 5: a DR do v2 positiva, a razão de taxas entre 1,2 e 2,0 e "associação positiva"; confirmada só com as três;
- 6: a diferença pareada do v2 menos o v1 positiva, com o limite inferior acima de zero;
- 7: o v2 contra a regra boba "sem vencedor declarado";
- 8: dos 25 casos de AAER (o número do texto registrado, o denominador), entre 30% e 60% em alerta no v1 e entre 10% e
  30% no v2; confirmada só com as duas. O número de casos com empresa-ano calculada aparece ao lado.

Uso: python -m chiocca.eua.relatorio
"""

from __future__ import annotations

import json
from decimal import ROUND_HALF_UP, Decimal
from typing import Any

from chiocca.base import RAIZ
from chiocca.formato import data, decimal, inteiro

RESULTADO = RAIZ / "docs" / "eua_resultado.json"
DOCS = {"pt": RAIZ / "docs" / "eua-resultado.md", "en": RAIZ / "docs" / "en" / "us-results.md"}
COMMIT_DO_CONGELAMENTO = "dd9b662e1f2d52355722b6fe102d7e5515782115"
CASOS_DE_AAER = 25  # seção 9, previsão 8: "dos 25 casos"
EXCLUSOES = (("(1) fora_sem_versao_publica", 1), ("(2) fora_financeira", 2), ("(3) fora_spac", 3),
             ("(4) fora_sem_receita", 4), ("(5) sem_nenhum_sinal", 5))  # fmt: skip
BRACOS = ("v1", "v2", "boba")
COMPARACOES = ("v1_menos_regra_boba", "v2_menos_regra_boba", "v2_menos_v1")

T: dict[str, dict[str, Any]] = {
    "pt": {
        "titulo": "# Resultado do estudo dos EUA",
        "abertura": "> Cálculo único de {dia}, autorizado por Roberto depois do PR #18 e da release `eua-congelado`, com o código congelado no commit `{congelamento}`, conferido pelo registro de SHA-256 antes de ler qualquer dado, e rodado no commit `{commit}`. Os números saem de [`docs/eua_resultado.json`](eua_resultado.json), cujo SHA-256 é registrado e carimbado num commit à parte. Alerta, não acusação: um 8-K com o item 4.02 declara que demonstrações publicadas não devem mais ser usadas. Só agregados: nenhuma lista ou ordem de companhias por alerta, e nada aqui é recomendação de investimento.",
        "s_amostra": "## 1. A amostra e as exclusões, na ordem (seção 4)",
        "cab_amostra": "| Etapa | Empresa-anos | Restam |",
        "universo": "10-K originais com data de referência de 2011 a 2024",
        "exclusao": {
            1: "sem versão pública com XBRL até o corte",
            2: "financeiras (SIC de 6000 a 6999, exceto 6770)",
            3: "SPACs (SIC 6770)",
            4: "sem receita",
            5: "sem nenhum sinal calculável (nem o v1 nem o v2)",
        },
        "restam": "Das que restam, {v1} empresa-anos de {companhias} companhias são avaliadas pelo v1, a base das medidas (seção 6), e {so_v2} só pelo v2, contadas à parte.",
        "s_desfecho": "## 2. O desfecho: episódios de 8-K com o item 4.02 (seção 5)",
        "desfecho": "Episódios abertos até 30/04/2026, a partir dos 8-K desde 2004 (regra (x) das [notas de procedimento](eua-notas-de-procedimento.md)): {total}; {na_amostra} caíram na janela de uma empresa-ano da amostra e {fora} ficaram fora de todas, só na descrição. Taxa do desfecho nas empresa-anos avaliadas pelo v1, com todos os exercícios juntos: {taxa} ({positivas} de {n}).",
        "cab_episodios": "| Ano de abertura | Episódios |",
        "s_exercicios": "## 3. As taxas de alerta e do desfecho, por exercício",
        "cab_exercicios": "| Exercício | Avaliadas pelo v1 | Alerta do v1 | Avaliadas pelo v2 | Alerta do v2 | Desfecho (avaliadas pelo v1) |",
        "s_medida": "## 4. A medida principal: a diferença de risco (seção 6)",
        "medida": "Nas {n} empresa-anos avaliadas pelo v1, de {companhias} companhias, com todos os exercícios juntos. DR = taxa do desfecho em alerta menos fora de alerta; RR = a razão das duas. O limite inferior é o do intervalo unilateral de 95% pelo bootstrap por companhia ({reamostragens} reamostragens, semente {semente}, o mesmo sorteio para os três); reamostragens sem DR definida: v1 {sem_v1}, v2 {sem_v2}, regra boba {sem_boba}. O alerta do v2 vem de todas as empresa-anos que o v2 avalia.",
        "cab_medida": "| Regra | Em alerta: empresa-anos | Em alerta: positivas | Em alerta: taxa | Fora: empresa-anos | Fora: positivas | Fora: taxa | DR | Limite inferior da DR | RR | Limite inferior da RR | Resultado |",
        "braco": {"v1": "v1", "v2": "v2", "boba": "Regra boba"},
        "s_pareadas": "## 5. As comparações pareadas (seção 6)",
        "cab_pareadas": "| Comparação | Diferença da DR | Limite inferior | Resultado |",
        "comparacao": {
            "v1_menos_regra_boba": "v1 menos regra boba",
            "v2_menos_regra_boba": "v2 menos regra boba",
            "v2_menos_v1": "v2 menos v1",
        },
        "s_descritivas": "## 6. As descritivas registradas (seção 6)",
        "s_ranking": "### 6.1 As métricas de ranking",
        "ranking": "Precisão e lift no topo e NDCG@k, nas mesmas empresa-anos, pelas ordens do estudo 2: a do v1 (sinais disparados, depois o M-score), a do v2 (o escore) e a da regra boba (a alavancagem). Valor e limite inferior do mesmo bootstrap.",
        "cab_ranking": "| Topo | k | Métrica | v1 | v2 | Regra boba |",
        "metrica": {"precisao": "precisão", "lift": "lift", "ndcg": "NDCG@k"},
        "s_por_ano": "### 6.2 A diferença de risco de cada exercício",
        "cab_por_ano": "| Exercício | DR do v1 | DR do v2 | DR da regra boba |",
        "so_v2": "As empresa-anos que só o v2 avalia (sem nenhum sinal do v1): {n}, das quais {alerta} em alerta do v2; taxa do desfecho {taxa}.",
        "s_aaers": "### 6.3 Os AAERs de 2009 a 2014 (seção 8)",
        "aaers": "Casos de Bao et al. com anos afetados de 2009 a 2014: {casos}; com uma empresa-ano calculada: {calculados}; com uma não financeira avaliada pelo v1: {avaliados}. Em alerta em pelo menos um exercício afetado, com a versão pública no corte: v1 {v1}, v2 {v2}, regra boba {boba}. Só contagens, sem teste e sem lista.",
        "s_previsoes": "## 7. As previsões escritas antes dos dados (seção 9)",
        "previsoes": "Os critérios estão em `chiocca/eua/relatorio.py`, escritos antes do cálculo único: cada faixa é conferida no número arredondado à precisão em que a previsão foi escrita, com o valor sem arredondar ao lado; uma previsão de várias partes só é confirmada com todas.",
        "confirmada": "confirmada",
        "nao_confirmada": "não confirmada",
        "sim": "sim",
        "nao": "não",
        "cab_previsoes": "| Previsão | Parte | Observado | Na faixa |",
        "previsao": {
            1: "1. Taxa de alerta do v1 entre 25% e 45% em cada exercício",
            2: "2. Taxa de alerta do v2 entre 10,0% e 11,0% em cada exercício",
            3: "3. Taxa do desfecho entre 1,5% e 4,0% das avaliadas",
            4: "4. DR do v1 positiva, RR entre 1,1 e 1,5 e associação positiva",
            5: "5. DR do v2 positiva, RR entre 1,2 e 2,0 e associação positiva",
            6: "6. O v2 separa melhor que o v1",
            7: "7. O v2 contra a regra boba: sem vencedor declarado",
            8: "8. AAERs: entre 30% e 60% em alerta no v1 e entre 10% e 30% no v2",
        },
        "parte": {
            "exercicios": "exercícios na faixa",
            "taxa": "taxa",
            "dr": "DR positiva",
            "rr": "RR na faixa",
            "associacao": "resultado",
            "diferenca": "diferença positiva",
            "limite": "limite inferior acima de zero",
            "vencedor": "resultado",
            "aaer_v1": "v1 (de 25 casos)",
            "aaer_v2": "v2 (de 25 casos)",
        },
        "s_execucao": "## 8. A execução",
        "execucao": "Commit `{commit}`; Python {python}; início {inicio} e fim {fim} (UTC); código sem alteração local: {limpo}. Os SHA-256 dos {n} arquivos lidos (os trimestres dos Financial Statement Data Sets e o histórico de entregas do EDGAR, baixados de novo no dia, o arquivo do era-py e a série DFF) estão no JSON e no manifesto dos EUA. A tabela por empresa-ano fica em `resultados/eua/`, fora do Git.",
        "s_depois": "## 9. Depois do resultado, não pré-registrado",
        "depois": "Nenhuma análise fora do registrado foi feita.",
        "pp": " p.p.",
    },
    "en": {
        "titulo": "# US study results",
        "abertura": "> Single computation of {dia}, authorized by Roberto after PR #18 and the `eua-congelado` release, with the code frozen in commit `{congelamento}`, checked against the SHA-256 registry before reading any data, and run at commit `{commit}`. The numbers come from [`docs/eua_resultado.json`](../eua_resultado.json), whose SHA-256 is recorded and timestamped in a separate commit. A flag, not an accusation: an 8-K with Item 4.02 states that published financial statements should no longer be relied upon. Aggregates only: no list or ranking of companies by alert, and nothing here is investment advice.",
        "s_amostra": "## 1. The sample and the exclusions, in order (section 4)",
        "cab_amostra": "| Step | Company-years | Remaining |",
        "universo": "Original 10-Ks with a report date from 2011 to 2024",
        "exclusao": {
            1: "no public XBRL version by the cut-off",
            2: "financial companies (SIC 6000 to 6999, except 6770)",
            3: "SPACs (SIC 6770)",
            4: "no revenue",
            5: "no computable signal (neither v1 nor v2)",
        },
        "restam": "Of those remaining, {v1} company-years of {companhias} companies are evaluated by v1, the base of the measures (section 6), and {so_v2} only by v2, counted apart.",
        "s_desfecho": "## 2. The outcome: 8-K Item 4.02 episodes (section 5)",
        "desfecho": "Episodes opened by 2026-04-30, from the 8-Ks since 2004 (rule (x) of the [procedure notes](us-procedure-notes.md)): {total}; {na_amostra} fell in the window of a sample company-year and {fora} fell outside all of them, description only. Outcome rate among the company-years evaluated by v1, all fiscal years together: {taxa} ({positivas} of {n}).",
        "cab_episodios": "| Opening year | Episodes |",
        "s_exercicios": "## 3. Alert and outcome rates, by fiscal year",
        "cab_exercicios": "| Fiscal year | Evaluated by v1 | v1 alert | Evaluated by v2 | v2 alert | Outcome (evaluated by v1) |",
        "s_medida": "## 4. The main measure: the risk difference (section 6)",
        "medida": "On the {n} company-years evaluated by v1, from {companhias} companies, all fiscal years together. RD = outcome rate in alert minus out of alert; RR = the ratio of the two. The lower bound is that of the one-sided 95% interval from the company bootstrap ({reamostragens} resamples, seed {semente}, the same draws for all three); resamples with an undefined RD: v1 {sem_v1}, v2 {sem_v2}, naive rule {sem_boba}. The v2 alert comes from all company-years v2 evaluates.",
        "cab_medida": "| Rule | In alert: company-years | In alert: positives | In alert: rate | Out: company-years | Out: positives | Out: rate | RD | RD lower bound | RR | RR lower bound | Result |",
        "braco": {"v1": "v1", "v2": "v2", "boba": "Naive rule"},
        "s_pareadas": "## 5. The paired comparisons (section 6)",
        "cab_pareadas": "| Comparison | RD difference | Lower bound | Result |",
        "comparacao": {
            "v1_menos_regra_boba": "v1 minus naive rule",
            "v2_menos_regra_boba": "v2 minus naive rule",
            "v2_menos_v1": "v2 minus v1",
        },
        "s_descritivas": "## 6. The registered descriptives (section 6)",
        "s_ranking": "### 6.1 The ranking metrics",
        "ranking": "Precision and lift at the top and NDCG@k, on the same company-years, by the study 2 orders: v1 (signals fired, then the M-score), v2 (the score) and the naive rule (leverage). Value and lower bound from the same bootstrap.",
        "cab_ranking": "| Top | k | Metric | v1 | v2 | Naive rule |",
        "metrica": {"precisao": "precision", "lift": "lift", "ndcg": "NDCG@k"},
        "s_por_ano": "### 6.2 The risk difference of each fiscal year",
        "cab_por_ano": "| Fiscal year | v1 RD | v2 RD | Naive-rule RD |",
        "so_v2": "Company-years only v2 evaluates (no v1 signal): {n}, of which {alerta} in v2 alert; outcome rate {taxa}.",
        "s_aaers": "### 6.3 The 2009 to 2014 AAERs (section 8)",
        "aaers": "Bao et al. cases with affected years from 2009 to 2014: {casos}; with a computed company-year: {calculados}; with a non-financial company-year evaluated by v1: {avaliados}. In alert in at least one affected fiscal year, with the public version at the cut-off: v1 {v1}, v2 {v2}, naive rule {boba}. Counts only, no test and no list.",
        "s_previsoes": "## 7. The predictions written before the data (section 9)",
        "previsoes": "The criteria are in `chiocca/eua/relatorio.py`, written before the single computation: each range is checked on the number rounded to the precision in which the prediction was written, with the unrounded value alongside; a prediction with several parts is confirmed only with all of them.",
        "confirmada": "confirmed",
        "nao_confirmada": "not confirmed",
        "sim": "yes",
        "nao": "no",
        "cab_previsoes": "| Prediction | Part | Observed | In range |",
        "previsao": {
            1: "1. v1 alert rate between 25% and 45% in each fiscal year",
            2: "2. v2 alert rate between 10.0% and 11.0% in each fiscal year",
            3: "3. Outcome rate between 1.5% and 4.0% of those evaluated",
            4: "4. v1 RD positive, RR between 1.1 and 1.5 and positive association",
            5: "5. v2 RD positive, RR between 1.2 and 2.0 and positive association",
            6: "6. v2 separates better than v1",
            7: "7. v2 against the naive rule: no declared winner",
            8: "8. AAERs: between 30% and 60% flagged by v1 and between 10% and 30% by v2",
        },
        "parte": {
            "exercicios": "fiscal years in range",
            "taxa": "rate",
            "dr": "positive RD",
            "rr": "RR in range",
            "associacao": "result",
            "diferenca": "positive difference",
            "limite": "lower bound above zero",
            "vencedor": "result",
            "aaer_v1": "v1 (of 25 cases)",
            "aaer_v2": "v2 (of 25 cases)",
        },
        "s_execucao": "## 8. The run",
        "execucao": "Commit `{commit}`; Python {python}; start {inicio} and end {fim} (UTC); code without local changes: {limpo}. The SHA-256 of the {n} files read (the Financial Statement Data Sets quarters and the EDGAR filing history, downloaded again on the day, the era-py file and the DFF series) are in the JSON and in the US manifest. The company-year table stays in `resultados/eua/`, outside Git.",
        "s_depois": "## 9. After the result, not pre-registered",
        "depois": "No analysis outside what was registered was done.",
        "pp": " pp",
    },
}

# Os textos dos resultados registrados (seção 6), traduzidos só na saída.
RESULTADOS_EN = {
    "associação positiva": "positive association",
    "sem evidência de associação": "no evidence of association",
    "sem vencedor declarado": "no declared winner",
    "o v1 separa melhor que a regra boba": "v1 separates better than the naive rule",
    "o v2 separa melhor que a regra boba": "v2 separates better than the naive rule",
    "o v2 separa melhor que o v1": "v2 separates better than v1",
}


def arred(x: float, casas: int) -> Decimal:
    """Arredondamento meio para cima, no número decimal escrito (o critério das previsões)."""
    return Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-casas), rounding=ROUND_HALF_UP)


def _na_faixa(x: float | None, de: float, ate: float, casas: int) -> bool:
    return x is not None and Decimal(str(de)) <= arred(x, casas) <= Decimal(str(ate))


def previsoes(r: dict[str, Any]) -> list[dict[str, Any]]:
    """Cada previsão da seção 9, com as partes (o valor observado e se fica na faixa) e se foi confirmada."""
    m, pe, a = r["medidas"], r["por_exercicio"], r["aaers_2009_2014"]
    anos = sorted(pe)
    v1 = {k: pe[k]["taxa_de_alerta_v1"] for k in anos}
    v2 = {k: pe[k]["taxa_de_alerta_v2"] for k in anos}
    ok1 = [k for k in anos if v1[k] is not None and _na_faixa(100 * v1[k], 25, 45, 0)]
    ok2 = [k for k in anos if v2[k] is not None and _na_faixa(100 * v2[k], 10.0, 11.0, 1)]
    positivas = m["v1"]["em_alerta"]["republicacoes"] + m["v1"]["fora_de_alerta"]["republicacoes"]
    taxa = positivas / m["empresa_anos"] if m["empresa_anos"] else None
    out: list[dict[str, Any]] = [
        {"n": 1, "partes": [("exercicios", ("contagem", len(ok1), len(anos)), len(ok1) == len(anos))]},
        {"n": 2, "partes": [("exercicios", ("contagem", len(ok2), len(anos)), len(ok2) == len(anos))]},
        {"n": 3, "partes": [("taxa", ("pct", taxa, 1), _na_faixa(None if taxa is None else 100 * taxa, 1.5, 4.0, 1))]},
    ]
    for n, braco, de, ate in ((4, "v1", 1.1, 1.5), (5, "v2", 1.2, 2.0)):
        b = m[braco]
        out.append({"n": n, "partes": [
            ("dr", ("pp", b["dr"]), b["dr"] is not None and b["dr"] > 0),
            ("rr", ("decimal", b["rr"], 2), _na_faixa(b["rr"], de, ate, 1)),
            ("associacao", ("texto", b["resultado"]), b["resultado"] == "associação positiva")]})  # fmt: skip
    d = m["v2_menos_v1"]
    out.append({"n": 6, "partes": [
        ("diferenca", ("pp", d["diferenca_dr"]), d["diferenca_dr"] is not None and d["diferenca_dr"] > 0),
        ("limite", ("pp", d["limite_inferior_95"]), d["limite_inferior_95"] is not None and d["limite_inferior_95"] > 0)]})  # fmt: skip
    vb = m["v2_menos_regra_boba"]
    out.append(
        {"n": 7, "partes": [("vencedor", ("texto", vb["resultado"]), vb["resultado"] == "sem vencedor declarado")]}
    )
    c1, c2 = a["casos_em_alerta_v1"] / CASOS_DE_AAER, a["casos_em_alerta_v2"] / CASOS_DE_AAER
    out.append({"n": 8, "partes": [
        ("aaer_v1", ("casos", a["casos_em_alerta_v1"], c1), _na_faixa(100 * c1, 30, 60, 0)),
        ("aaer_v2", ("casos", a["casos_em_alerta_v2"], c2), _na_faixa(100 * c2, 10, 30, 0))]})  # fmt: skip
    for p in out:
        p["confirmada"] = all(ok for _, _, ok in p["partes"])
    return out


def _fmt(lang: str) -> dict[str, Any]:
    t = T[lang]

    def pct(x: float | None, casas: int = 1) -> str:
        return "—" if x is None else decimal(float(arred(100 * x, casas)), lang, casas) + "%"

    def pp(x: float | None, casas: int = 2) -> str:
        return "—" if x is None else decimal(float(arred(100 * x, casas)), lang, casas) + t["pp"]

    def dec(x: float | None, casas: int = 2) -> str:
        return "—" if x is None else decimal(float(arred(x, casas)), lang, casas)

    def res(texto: str | None) -> str:
        return "—" if texto is None else (texto if lang == "pt" else RESULTADOS_EN.get(texto, texto))

    return {"pct": pct, "pp": pp, "dec": dec, "res": res, "i": lambda n: inteiro(int(n), lang)}


def _observado(v: tuple[Any, ...], lang: str) -> str:
    f = _fmt(lang)
    tipo = v[0]
    if tipo == "contagem":
        return f"{f['i'](v[1])} / {f['i'](v[2])}"
    if tipo == "pct":
        return f"{f['pct'](v[1], v[2])} ({f['pct'](v[1], 4)})"
    if tipo == "pp":
        return f["pp"](v[1])
    if tipo == "decimal":
        return f"{f['dec'](v[1], 1)} ({f['dec'](v[1], 4)})"
    if tipo == "casos":
        return f"{f['i'](v[1])} ({f['pct'](v[2], 0)})"
    return f["res"](v[1])


def render(r: dict[str, Any], lang: str) -> str:
    t, f = T[lang], _fmt(lang)
    i, pct, pp, dec, res = f["i"], f["pct"], f["pp"], f["dec"], f["res"]
    e, m, ex, ep = r["execucao"], r["medidas"], r["exclusoes"], r["episodios"]
    linhas = [t["titulo"], "", t["abertura"].format(dia=data(e["inicio_utc"][:10], lang), congelamento=COMMIT_DO_CONGELAMENTO,
                                                    commit=e["commit"]), ""]  # fmt: skip
    # 1. amostra
    restam = ex["empresa_anos"]
    linhas += [t["s_amostra"], "", t["cab_amostra"], "| --- | ---: | ---: |",
               f"| {t['universo']} | {i(restam)} | {i(restam)} |"]  # fmt: skip
    for chave, k in EXCLUSOES:
        restam -= ex[chave]
        linhas.append(f"| ({k}) {t['exclusao'][k]} | {i(ex[chave])} | {i(restam)} |")
    linhas += ["", t["restam"].format(v1=i(ex["nao_financeiras_avaliadas_v1"]), companhias=i(m.get("companhias", 0)),
                                      so_v2=i(ex["so_o_v2_avalia"])), ""]  # fmt: skip
    # 2. desfecho
    positivas = m["v1"]["em_alerta"]["republicacoes"] + m["v1"]["fora_de_alerta"]["republicacoes"] if "v1" in m else 0
    total = next(v for k, v in ep.items() if k.startswith("total_ate_"))
    linhas += [t["s_desfecho"], "", t["desfecho"].format(
        total=i(total), na_amostra=i(ep["em_empresa_ano_da_amostra"]), fora=i(ep["fora_de_qualquer_empresa_ano_da_amostra"]),
        taxa=pct(positivas / m["empresa_anos"] if m["empresa_anos"] else None, 2), positivas=i(positivas),
        n=i(m["empresa_anos"])), "", t["cab_episodios"], "| --- | ---: |"]  # fmt: skip
    linhas += [f"| {a} | {i(n)} |" for a, n in sorted(ep["por_ano_de_abertura"].items())]
    # 3. por exercício
    linhas += ["", t["s_exercicios"], "", t["cab_exercicios"], "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for a, x in sorted(r["por_exercicio"].items()):
        linhas.append(f"| {a} | {i(x['avaliadas_v1'])} | {pct(x['taxa_de_alerta_v1'])} | {i(x['avaliadas_v2'])} | "
                      f"{pct(x['taxa_de_alerta_v2'], 2)} | {pct(x['taxa_do_desfecho'], 2)} |")  # fmt: skip
    # 4. medida principal
    sem = m["reamostragens_sem_dr"]
    linhas += ["", t["s_medida"], "", t["medida"].format(
        n=i(m["empresa_anos"]), companhias=i(m["companhias"]), reamostragens=i(m["reamostragens"]), semente=m["semente"],
        sem_v1=i(sem["v1"]), sem_v2=i(sem["v2"]), sem_boba=i(sem["boba"])), "", t["cab_medida"],
        "| --- |" + " ---: |" * 10 + " --- |"]  # fmt: skip
    for b in BRACOS:
        x = m[b]
        dentro, fora = x["em_alerta"], x["fora_de_alerta"]
        linhas.append(f"| {t['braco'][b]} | {i(dentro['empresa_anos'])} | {i(dentro['republicacoes'])} | "
                      f"{pct(dentro['taxa'], 2)} | {i(fora['empresa_anos'])} | {i(fora['republicacoes'])} | "
                      f"{pct(fora['taxa'], 2)} | {pp(x['dr'])} | {pp(x['dr_limite_inferior_95'])} | {dec(x['rr'])} | "
                      f"{dec(x['rr_limite_inferior_95'])} | {res(x['resultado'])} |")  # fmt: skip
    # 5. pareadas
    linhas += ["", t["s_pareadas"], "", t["cab_pareadas"], "| --- | ---: | ---: | --- |"]
    for c in COMPARACOES:
        x = m[c]
        linhas.append(f"| {t['comparacao'][c]} | {pp(x['diferenca_dr'])} | {pp(x['limite_inferior_95'])} | "
                      f"{res(x['resultado'])} |")  # fmt: skip
    # 6. descritivas
    linhas += ["", t["s_descritivas"], "", t["s_ranking"], "", t["ranking"], "", t["cab_ranking"],
               "| --- | ---: | --- | ---: | ---: | ---: |"]  # fmt: skip
    for topo, x in m["ranking"].items():
        for met in ("precisao", "lift", "ndcg"):
            casas = 3 if met == "ndcg" else 2
            fmt = (lambda v: pct(v, 2)) if met == "precisao" else (lambda v: dec(v, casas))  # noqa: E731
            celulas = [f"{fmt(x[met][b]['valor'])} ({fmt(x[met][b]['limite_inferior_95'])})" for b in BRACOS]
            topo_txt = topo if lang == "en" else topo.replace(".", ",")
            linhas.append(f"| {topo_txt} | {i(x['k'])} | {t['metrica'][met]} | " + " | ".join(celulas) + " |")
    linhas += ["", t["s_por_ano"], "", t["cab_por_ano"], "| --- | ---: | ---: | ---: |"]
    for a, x in sorted(r["por_exercicio"].items()):
        linhas.append(f"| {a} | {pp(x['v1']['dr'])} | {pp(x['v2']['dr'])} | {pp(x['boba']['dr'])} |")
    so = r["so_o_v2_avalia"]
    n_so = so["em_alerta"]["empresa_anos"] + so["fora_de_alerta"]["empresa_anos"]
    p_so = so["em_alerta"]["republicacoes"] + so["fora_de_alerta"]["republicacoes"]
    linhas += ["", t["so_v2"].format(n=i(n_so), alerta=i(so["em_alerta"]["empresa_anos"]),
                                     taxa=pct(p_so / n_so if n_so else None, 2))]  # fmt: skip
    a = r["aaers_2009_2014"]
    linhas += ["", t["s_aaers"], "", t["aaers"].format(
        casos=i(a["casos_com_anos_afetados"]), calculados=i(a["casos_com_empresa_ano_calculada"]),
        avaliados=i(a["casos_com_nao_financeira_avaliada_pelo_v1"]), v1=i(a["casos_em_alerta_v1"]),
        v2=i(a["casos_em_alerta_v2"]), boba=i(a["casos_em_alerta_regra_boba"])), ""]  # fmt: skip
    # 7. previsões
    linhas += [t["s_previsoes"], "", t["previsoes"], "", t["cab_previsoes"], "| --- | --- | ---: | --- |"]
    for p in previsoes(r):
        marca = t["confirmada"] if p["confirmada"] else t["nao_confirmada"]
        for j, (parte, valor, ok) in enumerate(p["partes"]):
            nome = f"{t['previsao'][p['n']]}: **{marca}**" if j == 0 else ""
            linhas.append(
                f"| {nome} | {t['parte'][parte]} | {_observado(valor, lang)} | {t['sim'] if ok else t['nao']} |"
            )
    # 8. execução e 9. depois do resultado
    linhas += ["", t["s_execucao"], "", t["execucao"].format(
        commit=e["commit"], python=e["python"], inicio=e["inicio_utc"].replace("+00:00", ""),
        fim=e["fim_utc"].replace("+00:00", ""), limpo=t["sim"] if e["codigo_sem_alteracao_local"] else t["nao"],
        n=i(len(e["arquivos"]))), "", t["s_depois"], "", t["depois"], ""]  # fmt: skip
    return "\n".join(linhas)


def main() -> None:
    r = json.loads(RESULTADO.read_text(encoding="utf-8"))
    for lang, caminho in DOCS.items():
        caminho.write_text(render(r, lang), encoding="utf-8")
    print("gravado:", ", ".join(str(c.relative_to(RAIZ)) for c in DOCS.values()))


if __name__ == "__main__":
    main()
