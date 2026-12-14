"""Os textos do documento gerado do US-EXP-010 (PT e EN) e, depois do resultado, o do relatório curto."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from chiocca.laboratorio.eua import us_exp_005 as e5

MECANICAS = ("despesa", "receita", "margem")
TAMANHOS = (0.01, 0.02, 0.05, 0.10)
SINAIS = ("v1", "mscore", "dpo", "juro", "C1", "R2a", "R2b", "R4")
MENOS_DE_5 = "menos de 5"

NOMES: dict[str, dict[str, str]] = {
    "pt": {
        "despesa": "despesa pelo passivo circulante",
        "receita": "receita pelos recebíveis",
        "margem": "margem",
        "v1": "v1 (alerta)",
        "mscore": "M-score (parte do v1)",
        "dpo": "salto do DPO (parte do v1)",
        "juro": "juro implícito (parte do v1)",
        "C1": "C1 (decil superior)",
        "R2a": "R2a",
        "R2b": "R2b",
        "R4": "R4",
        "sensivel": "sensível",
        "sem_diferenca_distinguivel": "sem diferença distinguível",
        "na_direcao_contraria": "na direção contrária",
        "todas": "todas as elegíveis",
        "tag_estreita": "só com a tag estreita de fornecedores",
        "ativo_anterior_ausente_ou_nao_positivo": "ativo total em t−1 ausente ou não positivo",
        "passivo_circulante_ausente": "passivo circulante ausente",
        "passivo_circulante_abaixo_de_10": "passivo circulante abaixo de 10% do ativo em t−1",
        "fornecedores_abaixo_de_10": "fornecedores (tag larga) abaixo de 10% do ativo em t−1",
        "receita_ausente": "receita ausente",
        "recebiveis_ausentes": "contas a receber ausentes",
        "custo_ausente": "custo das vendas ausente",
        "fornecedores_ausentes": "fornecedores ausentes",
        "sem_margem_mediana": "menos de 3 outros exercícios com a margem",
        "margem_mediana_nao_positiva": "margem mediana não positiva",
    },
    "en": {
        "despesa": "expense through current liabilities",
        "receita": "revenue through receivables",
        "margem": "margin",
        "v1": "v1 (alert)",
        "mscore": "M-score (part of v1)",
        "dpo": "DPO jump (part of v1)",
        "juro": "implied interest rate (part of v1)",
        "C1": "C1 (top decile)",
        "R2a": "R2a",
        "R2b": "R2b",
        "R4": "R4",
        "sensivel": "sensitive",
        "sem_diferenca_distinguivel": "no distinguishable difference",
        "na_direcao_contraria": "in the opposite direction",
        "todas": "all eligible company-years",
        "tag_estreita": "only with the narrow payables tag",
        "ativo_anterior_ausente_ou_nao_positivo": "total assets at t−1 missing or not positive",
        "passivo_circulante_ausente": "current liabilities missing",
        "passivo_circulante_abaixo_de_10": "current liabilities below 10% of assets at t−1",
        "fornecedores_abaixo_de_10": "payables (broad tag) below 10% of assets at t−1",
        "receita_ausente": "revenue missing",
        "recebiveis_ausentes": "receivables missing",
        "custo_ausente": "cost of sales missing",
        "fornecedores_ausentes": "payables missing",
        "sem_margem_mediana": "fewer than 3 other fiscal years with the margin",
        "margem_mediana_nao_positiva": "median margin not positive",
    },
}

ROTULOS: dict[str, dict[str, Any]] = {
    "pt": {
        "titulo": "Resultado do US-EXP-010: a injeção sintética de manipulação conhecida",
        "aviso": "**Exploratório, não registrado.** Gerado de `docs/laboratorio/resultados/{id}-v{v}.json` (ficha "
        "{id}, versão {v}, aprovada por Roberto em 14/12/2026 com três ajustes). Mede sensibilidade, não eficácia: a "
        "mecânica é escolhida por nós, e o resultado diz quanto cada alerta responde a esta manipulação, não quanto "
        "ele encontra manipulação de verdade. Não usa o desfecho; exercícios de 2011 a 2024. Roda antes do "
        "congelamento da confirmação e não escolhe, não descarta nem reordena sinal; não muda a confirmação nem as "
        "secundárias. Um alerta não é acusação.",
        "universo": "Universo: {e} empresa-anos de {c} companhias, as avaliadas pelo v1.",
        "conferencias": "Conferências antes de medir",
        "conferencias_lista": [
            "O universo e a taxa de alerta do v1 de cada exercício batem com o resultado registrado "
            "(`docs/eua_resultado.json`, sem ler o desfecho).",
            "A execução limpa reproduz os sinais e os alertas do v1 da tabela do estudo dos EUA, o R2a, o R2b e o R4 "
            "da tabela intermediária do US-EXP-006 v2 e a C1 de `us_exp_008.c1`.",
            "A injeção de 0% reproduz cada sinal e cada alerta: {despesa} empresa-anos na despesa, {receita} na "
            "receita e {margem} na margem.",
        ],
        "controles": "Os controles negativos exatos: em cada tamanho, nenhum alerta muda; os valores só mudam pelo "
        "arredondamento (o maior desvio relativo ao lado).",
        "mecanica": "Mecânica",
        "sinal": "Sinal",
        "onde": "Onde",
        "empresa_anos": "Empresa-anos",
        "companhias": "Companhias",
        "alertas_que_mudam": "Alertas que mudam",
        "desvio": "Maior desvio relativo",
        "elegibilidade": "Quem recebe cada injeção",
        "elegibilidade_nota": "A elegibilidade é julgada no maior tamanho (10%), então as mesmas empresa-anos "
        "recebem os quatro tamanhos. Os motivos são contados na ordem da ficha (o primeiro que falta).",
        "elegiveis": "Elegíveis",
        "motivo": "Não elegíveis, por motivo",
        "principais": "As medidas principais",
        "principais_nota": "Em cada mecânica, tamanho e sinal: a taxa de alerta antes e depois da injeção nas mesmas "
        "empresa-anos, a diferença (depois − antes) com o intervalo de 95% (diferença ± 1,96 × erro do bootstrap por "
        "companhia, 10.000 reamostragens) e a largura dele, e as frações das que não estavam em alerta e entram e das "
        "que estavam e saem. A leitura é a escrita antes, na ficha; a marca † aponta um par que só muda pelo ativo do "
        'denominador e deu "sensível".',
        "tamanho": "Tamanho",
        "antes": "Antes",
        "depois": "Depois",
        "diferenca": "Diferença",
        "intervalo": "Intervalo de 95%",
        "largura": "Largura",
        "entram": "Entram",
        "saem": "Saem",
        "leitura": "Leitura",
        "recorte": "A margem no recorte G ≤ receita em t (recorte)",
        "recorte_nota": "Ao lado da medida principal da margem, sem teto para G (a do livro), as mesmas medidas e a "
        "mesma leitura nas elegíveis da margem com a receita fictícia G no máximo igual à receita entregue em t, "
        "julgado em cada tamanho. É um recorte: não substitui a medida principal.",
        "recorte_contagem": "Quantas elegíveis da margem ficam no recorte, por exercício (no recorte / elegíveis):",
        "exercicio": "Exercício",
        "intersecao": "As três mecânicas nas mesmas empresa-anos (interseção)",
        "intersecao_nota": "As elegíveis das três mecânicas: {e} empresa-anos de {c} companhias. Para cada sinal e "
        "tamanho, só as medidas nas três; a diferença (depois − antes) e o intervalo de 95% de cada mecânica.",
        "por_exercicio": "A diferença do v1 por exercício",
        "por_exercicio_nota": "Só descrição: a menor e a maior diferença do alerta do v1 entre os exercícios, em cada "
        "mecânica e tamanho (exercícios com pelo menos 5 companhias).",
        "menor": "Menor",
        "maior": "Maior",
        "fora": "Fora da medida",
        "fora_nota": "Para cada sinal, as elegíveis sem o sinal antes da injeção e as que saem da medida porque o "
        "sinal (ou, no v1 e na C1, uma das partes) muda de calculável para não calculável, ou o contrário, depois.",
        "nao_calculavel_antes": "Sem o sinal antes",
        "saem_depois": "Saem depois ({t})",
        "mudanca": "O tamanho da mudança em cada sinal",
        "mudanca_nota": "A mediana e os percentis 10 e 90 da variação do valor (depois − antes), na unidade de cada "
        "sinal; na C1, a variação do percentil (0 a 100).",
        "valor": "Valor",
        "mediana": "Mediana",
        "nomes_dos_valores": {"mscore": "M-score", "dpo": "salto do DPO (dias)", "C1": "percentil da C1",
                              "R2a": "R2a", "R2b": "R2b", "R4": "R4"},  # fmt: skip
        "g": "O tamanho da receita fictícia G na margem",
        "g_nota": "G = X ÷ m, com X = tamanho × ativo total em t−1 e m a margem mediana da companhia nos outros "
        "exercícios; sem teto na medida principal.",
        "g_ativo": "G ÷ ativo em t−1",
        "g_receita": "G ÷ receita em t",
        "limites": "Sensibilidade, não eficácia: só accruals, com a DFC fechada e o caixa intocado; uma de cada vez, "
        "com os limites limpos; só o exercício t, sem imposto e sem a volta em t+1; as linhas da despesa e do custo da "
        "margem são escolhas nossas; muitas medidas sem correção para comparações múltiplas (os intervalos são "
        "descrição); companhias dos EUA, sem valer automaticamente para o Brasil.",
    },
    "en": {
        "titulo": "US-EXP-010 result: synthetic injection of known manipulation",
        "aviso": "**Exploratory, not registered.** Generated from `docs/laboratorio/resultados/{id}-v{v}.json` (card "
        "{id}, version {v}, approved by Roberto on 2026-12-14 with three adjustments). It measures sensitivity, not "
        "effectiveness: the mechanics are chosen by us, and the result says how much each alert responds to this "
        "manipulation, not how much real manipulation it finds. It does not use the outcome; fiscal years 2011 to "
        "2024. It runs before the confirmation freeze and does not choose, discard or reorder any signal; it does not "
        "change the confirmation or the secondary questions. An alert is not an accusation.",
        "universo": "Universe: {e} company-years of {c} companies, those evaluated by v1.",
        "conferencias": "Checks before measuring",
        "conferencias_lista": [
            "The universe and v1's alert rate in each fiscal year match the registered result "
            "(`docs/eua_resultado.json`, without reading the outcome).",
            "The clean run reproduces v1's signals and alerts from the US study table, R2a, R2b and R4 from the "
            "US-EXP-006 v2 intermediate table, and C1 from `us_exp_008.c1`.",
            "The 0% injection reproduces each signal and each alert: {despesa} company-years under expense, {receita} "
            "under revenue and {margem} under margin.",
        ],
        "controles": "The exact negative controls: at each size, no alert changes; values change only by rounding "
        "(the largest relative deviation beside them).",
        "mecanica": "Mechanic",
        "sinal": "Signal",
        "onde": "Where",
        "empresa_anos": "Company-years",
        "companhias": "Companies",
        "alertas_que_mudam": "Alerts that change",
        "desvio": "Largest relative deviation",
        "elegibilidade": "Who receives each injection",
        "elegibilidade_nota": "Eligibility is judged at the largest size (10%), so the same company-years receive the "
        "four sizes. The reasons are counted in the card's order (the first one that fails).",
        "elegiveis": "Eligible",
        "motivo": "Not eligible, by reason",
        "principais": "The main measures",
        "principais_nota": "For each mechanic, size and signal: the alert rate before and after the injection in the "
        "same company-years, the difference (after − before) with the 95% interval (difference ± 1.96 × error from "
        "the bootstrap by company, 10,000 resamples) and its width, and the shares of those not in alert that enter "
        "and of those in alert that leave. The reading is the one written beforehand, in the card; the mark † points "
        'to a pair that changes only through the assets in the denominator and gave "sensitive".',
        "tamanho": "Size",
        "antes": "Before",
        "depois": "After",
        "diferenca": "Difference",
        "intervalo": "95% interval",
        "largura": "Width",
        "entram": "Enter",
        "saem": "Leave",
        "leitura": "Reading",
        "recorte": "Margin in the subset G ≤ revenue at t (subset)",
        "recorte_nota": "Beside the main margin measure, with no cap on G (the book's), the same measures and the same "
        "reading in the margin-eligible company-years whose fictitious revenue G is at most the revenue filed at t, "
        "judged at each size. It is a subset: it does not replace the main measure.",
        "recorte_contagem": "How many margin-eligible company-years fall in the subset, by fiscal year (in the subset "
        "/ eligible):",
        "exercicio": "Fiscal year",
        "intersecao": "The three mechanics on the same company-years (intersection)",
        "intersecao_nota": "The company-years eligible for the three mechanics: {e} company-years of {c} companies. "
        "For each signal and size, only those measured in all three; the difference (after − before) and the 95% "
        "interval of each mechanic.",
        "por_exercicio": "v1's difference by fiscal year",
        "por_exercicio_nota": "Description only: the smallest and the largest difference in v1's alert across fiscal "
        "years, for each mechanic and size (fiscal years with at least 5 companies).",
        "menor": "Smallest",
        "maior": "Largest",
        "fora": "Out of the measure",
        "fora_nota": "For each signal, the eligible company-years without the signal before the injection and those "
        "that leave the measure because the signal (or, for v1 and C1, one of its parts) goes from computable to not "
        "computable, or the reverse, after it.",
        "nao_calculavel_antes": "No signal before",
        "saem_depois": "Leave after ({t})",
        "mudanca": "The size of the change in each signal",
        "mudanca_nota": "The median and the 10th and 90th percentiles of the change in the value (after − before), in "
        "each signal's unit; for C1, the change in the percentile (0 to 100).",
        "valor": "Value",
        "mediana": "Median",
        "nomes_dos_valores": {"mscore": "M-score", "dpo": "DPO jump (days)", "C1": "C1 percentile", "R2a": "R2a",
                              "R2b": "R2b", "R4": "R4"},  # fmt: skip
        "g": "The size of the fictitious revenue G under margin",
        "g_nota": "G = X ÷ m, with X = size × total assets at t−1 and m the company's median margin in its other "
        "fiscal years; no cap in the main measure.",
        "g_ativo": "G ÷ assets at t−1",
        "g_receita": "G ÷ revenue at t",
        "limites": "Sensitivity, not effectiveness: accruals only, with the cash flow statement closed and cash "
        "untouched; one at a time, with the clean thresholds; only fiscal year t, no tax and no reversal in t+1; the "
        "expense lines and the margin's cost lines are our choices; many measures with no correction for multiple "
        "comparisons (the intervals are description); US companies, not automatically valid for Brazil.",
    },
}

# O relatório curto é escrito depois do resultado, com os números do JSON (como no US-EXP-009); até lá, não há texto.
TEXTO_DO_RELATORIO: dict[str, str] | None = None


def _t(p: float) -> str:
    return f"{100 * p:.0f}%"


def _n(x: Any, lang: str) -> str:
    return ("menos de 5" if lang == "pt" else "fewer than 5") if x == MENOS_DE_5 else e5._n(int(x), lang)


def _num(x: float | None, lang: str, casas: int = 4) -> str:
    if x is None:
        return "—"
    s = f"{x:.{casas}f}"
    return s.replace(".", ",") if lang == "pt" else s


def _intervalo(x: Sequence[float] | None, lang: str) -> str:
    return "—" if x is None else f"[{e5._pp(x[0], lang)}; {e5._pp(x[1], lang)}]"


def _linha(celulas: Sequence[Any]) -> str:
    return "| " + " | ".join(str(c) for c in celulas) + " |"


def _cabecalho(nomes: Sequence[str]) -> list[str]:
    return [_linha(nomes), _linha(["---"] * len(nomes))]


def _medidas(celulas: Sequence[Mapping[str, Any]], mecanica: str, lang: str) -> list[str]:
    r, nomes = ROTULOS[lang], NOMES[lang]
    out = _cabecalho([r[k] for k in ("sinal", "tamanho", "empresa_anos", "companhias", "antes", "depois", "diferenca",
                                     "intervalo", "largura", "entram", "saem", "leitura")])  # fmt: skip
    por = {(c["sinal"], c["tamanho"]): c for c in celulas if c["mecanica"] == mecanica}
    for k in SINAIS:
        for p in TAMANHOS:
            if (c := por.get((k, p))) is None:
                continue
            marca = " †" if c.get("marcado") else ""
            out.append(_linha([nomes[k], _t(p), e5._n(c["empresa_anos"], lang), e5._n(c["companhias"], lang),
                               e5._pct(c["taxa_antes"], lang), e5._pct(c["taxa_depois"], lang),
                               e5._pp(c["diferenca"], lang), _intervalo(c["intervalo_95"], lang),
                               e5._pp(c["largura_do_intervalo"], lang).lstrip("+"), e5._pct(c["entram"], lang),
                               e5._pct(c["saem"], lang), nomes[c["leitura"]] + marca]))  # fmt: skip
    return out


def _diferenca(c: Mapping[str, Any] | None, lang: str) -> str:
    """A diferença e o intervalo de 95% de uma célula, ou um travessão sem ela."""
    if c is None:
        return "—"
    return f"{e5._pp(c['diferenca'], lang)} {_intervalo(c['intervalo_95'], lang)}"


def documento(res: Mapping[str, Any], lang: str) -> str:
    r, nomes = ROTULOS[lang], NOMES[lang]
    u, conf = res["universo"], res["conferencias"]
    linhas = [
        f"# {r['titulo']}",
        "",
        "> " + r["aviso"].format(id=res["id"], v=res["versao_da_ficha"]),
        "",
        r["universo"].format(e=e5._n(u["empresa_anos"], lang), c=e5._n(u["companhias"], lang)),
        "",
        f"## {r['conferencias']}",
        "",
    ]
    zero = {k: e5._n(v, lang) for k, v in conf["injecao_de_zero"].items()}
    linhas += [f"- {x.format(**zero)}" for x in r["conferencias_lista"]]
    linhas += ["", r["controles"], ""]
    linhas += _cabecalho([r[k] for k in ("mecanica", "sinal", "onde", "tamanho", "empresa_anos", "alertas_que_mudam",
                                         "desvio")])  # fmt: skip
    for c in conf["controles_negativos"]:
        linhas.append(_linha([nomes[c["mecanica"]], nomes[c["sinal"]], nomes[c["onde"]], _t(c["tamanho"]),
                              e5._n(c["empresa_anos"], lang), e5._n(c["alertas_que_mudam"], lang),
                              f"{c['maior_desvio_relativo']:.1e}"]))  # fmt: skip
    linhas += ["", f"## {r['elegibilidade']}", "", r["elegibilidade_nota"], ""]
    linhas += _cabecalho([r["mecanica"], r["elegiveis"], r["companhias"], r["motivo"]])
    for mec in MECANICAS:
        el = res["elegibilidade"][mec]
        motivos = "; ".join(f"{nomes[m]}: {_n(n, lang)}" for m, n in el["nao_elegiveis"].items())
        linhas.append(_linha([nomes[mec], e5._n(el["empresa_anos"], lang), e5._n(el["companhias"], lang), motivos]))
    linhas += ["", f"## {r['principais']}", "", r["principais_nota"]]
    for mec in MECANICAS:
        linhas += ["", f"### {nomes[mec][0].upper()}{nomes[mec][1:]}", ""]
        linhas += _medidas(res["medidas"]["celulas"], mec, lang)
    rec = res["recorte_da_margem"]
    linhas += ["", f"## {r['recorte']}", "", r["recorte_nota"], ""]
    linhas += _medidas(rec["medidas"]["celulas"], "margem", lang)
    linhas += ["", r["recorte_contagem"], ""]
    linhas += _cabecalho([r["exercicio"], *(_t(p) for p in TAMANHOS)])
    cont = {(c["exercicio"], c["tamanho"]): c for c in rec["contagem"]["celulas"]}
    for a in sorted({c["exercicio"] for c in rec["contagem"]["celulas"]}):
        linhas.append(_linha([a, *(f"{e5._n(c['no_recorte'], lang)} / {e5._n(c['elegiveis'], lang)}"
                                   if (c := cont.get((a, p))) else "—" for p in TAMANHOS)]))  # fmt: skip
    inter = res["intersecao"]
    linhas += ["", f"## {r['intersecao']}", "",
               r["intersecao_nota"].format(e=e5._n(inter["empresa_anos"], lang), c=e5._n(inter["companhias"], lang)),
               ""]  # fmt: skip
    linhas += _cabecalho([r["sinal"], r["tamanho"], *(nomes[m] for m in MECANICAS)])
    por_i = {(c["mecanica"], c["sinal"], c["tamanho"]): c for c in inter["medidas"]["celulas"]}
    for k in SINAIS:
        for p in TAMANHOS:
            cel = [por_i.get((m, k, p)) for m in MECANICAS]
            if not any(cel):
                continue
            linhas.append(_linha([nomes[k], _t(p), *(_diferenca(c, lang) for c in cel)]))
    linhas += ["", f"## {r['por_exercicio']}", "", r["por_exercicio_nota"], ""]
    linhas += _cabecalho([r["mecanica"], r["tamanho"], r["menor"], r["maior"]])
    ext = res["v1_por_exercicio"]["extremos"]
    for mec in MECANICAS:
        for p in TAMANHOS:
            if (x := ext.get(f"{mec}_{p:.2f}")) is None:
                continue
            linhas.append(_linha([nomes[mec], _t(p),
                                  f"{e5._pp(x['menor']['diferenca'], lang)} ({x['menor']['exercicio']})",
                                  f"{e5._pp(x['maior']['diferenca'], lang)} ({x['maior']['exercicio']})"]))  # fmt: skip
    linhas += ["", f"## {r['fora']}", "", r["fora_nota"], ""]
    linhas += _cabecalho([r["mecanica"], r["sinal"], r["nao_calculavel_antes"],
                          *(r["saem_depois"].format(t=_t(p)) for p in TAMANHOS)])  # fmt: skip
    for mec in MECANICAS:
        for k in SINAIS:
            f = res["fora_da_medida"][mec][k]
            linhas.append(_linha([nomes[mec], nomes[k], _n(f["nao_calculavel_antes"], lang),
                                  *(_n(f["saem_depois"][f"{p:.2f}"], lang) for p in TAMANHOS)]))  # fmt: skip
    linhas += ["", f"## {r['mudanca']}", "", r["mudanca_nota"], ""]
    linhas += _cabecalho([r["mecanica"], r["tamanho"], r["valor"], r["empresa_anos"], r["mediana"], "P10", "P90"])
    for c in res["tamanho_da_mudanca"]["celulas"]:
        linhas.append(_linha([nomes[c["mecanica"]], _t(c["tamanho"]), r["nomes_dos_valores"][c["valor"]],
                              e5._n(c["empresa_anos"], lang),
                              *(_num(c[q], lang) for q in ("mediana", "p10", "p90"))]))  # fmt: skip
    linhas += ["", f"## {r['g']}", "", r["g_nota"], ""]
    linhas += _cabecalho([r["tamanho"], r["empresa_anos"], *(f"{r[g]}: {q}" for g in ("g_ativo", "g_receita")
                                                             for q in (r["mediana"], "P90", "P99"))])  # fmt: skip
    for c in res["tamanho_de_g"]["celulas"]:
        linhas.append(_linha([_t(c["tamanho"]), e5._n(c["empresa_anos"], lang),
                              *(_num(c[f"{g}_{q}"], lang, 2) for g in ("g_sobre_ativo", "g_sobre_receita")
                                for q in ("mediana", "p90", "p99"))]))  # fmt: skip
    linhas += ["", r["limites"], ""]
    return "\n".join(linhas)


def premissas_da_leitura(res: Mapping[str, Any]) -> list[str]:
    """O que a leitura do relatório curto afirma além dos números, conferido no resultado (escrito depois dele)."""
    return [] if TEXTO_DO_RELATORIO is not None else ["o relatório curto ainda não foi escrito"]


def relatorio(res: Mapping[str, Any], lang: str) -> str:
    if TEXTO_DO_RELATORIO is None:
        raise ValueError("o relatório curto é escrito depois do resultado")
    return TEXTO_DO_RELATORIO[lang]
