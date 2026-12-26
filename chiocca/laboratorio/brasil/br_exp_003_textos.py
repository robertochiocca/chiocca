"""Os textos do documento gerado do BR-EXP-003 (PT e EN), escritos antes de rodar para cada leitura possível, e o
relatório curto, escrito depois do resultado.

Toda frase que usa a leitura "acrescenta" diz, nela mesma, que a escolhida não venceu o histórico de republicações
(pedido de Roberto de 25/12/2026, item 3c).

As limitações achadas depois do resultado (decisões de Roberto de 25/12/2026) entram só no relatório curto: a ficha
aprovada e o resultado não mudam."""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from typing import Any

from chiocca.base import RAIZ
from chiocca.laboratorio.brasil.br_exp_001_textos import _cabecalho, _data, _i, _linha, _num, _pct, _pp

REPUBLICACOES = RAIZ / "docs" / "republicacoes_numeros.json"
MOTIVOS = RAIZ / "docs" / "motivos_numeros.json"
EXERCICIO_CONCENTRADO = "2012"

NOMES: dict[str, dict[str, str]] = {
    "pt": {
        "c1": "C1",
        "r2a": "R2a",
        "d1": "D1 (a medida em dinheiro)",
        "regra_boba": "regra boba",
        "historico": "histórico de republicações",
        "queda": "quedas",
        "so_aumento": "só aumentos",
        "queda_ou_aumento": "quedas e aumentos juntos",
    },
    "en": {
        "c1": "C1",
        "r2a": "R2a",
        "d1": "D1 (the money measure)",
        "regra_boba": "naive rule",
        "historico": "restatement history",
        "queda": "falls",
        "so_aumento": "only increases",
        "queda_ou_aumento": "falls and increases together",
    },
}

LEITURAS: dict[str, dict[str, str]] = {
    "pt": {
        "vence": "**A escolhida venceu.** Nas quedas de 2018 a 2022, a {nome} cumpriu as três condições escritas "
        "antes: ficou ligada às quedas entre companhias do mesmo exercício e do mesmo decil de alavancagem, acertou "
        "mais que a regra boba e acertou mais que o histórico de republicações. Pela leitura escrita antes, ela é a "
        "candidata a sinal do v3, a confirmar em exercícios novos.",
        "acrescenta": "**A escolhida só acrescenta: ela não venceu o histórico de republicações.** Nas quedas de 2018 "
        "a 2022, a {nome} cumpriu as condições (1) e (2) e também a (1) só entre as companhias que nunca republicaram "
        "antes. Isso não é vitória.",
        "nenhuma": "**A escolhida não venceu nem cumpriu a leitura intermediária.** Nas quedas de 2018 a 2022, a "
        "{nome} não cumpriu as condições escritas antes; a tabela diz quais. Pela leitura escrita antes, o v3 não "
        "parte dela.",
    },
    "en": {
        "vence": "**The chosen candidate won.** On the falls of 2018 to 2022, {nome} met the three conditions written "
        "beforehand: it was linked to the falls among companies of the same fiscal year and the same leverage decile, "
        "it hit more than the naive rule and it hit more than the restatement history. By the reading written "
        "beforehand, it is the candidate signal for v3, to be confirmed in new fiscal years.",
        "acrescenta": "**The chosen candidate only adds: it did not beat the restatement history.** On the falls of "
        "2018 to 2022, {nome} met conditions (1) and (2) and also (1) only among the companies that had never restated "
        "before. This is not a win.",
        "nenhuma": "**The chosen candidate neither won nor met the intermediate reading.** On the falls of 2018 to "
        "2022, {nome} did not meet the conditions written beforehand; the table says which. By the reading written "
        "beforehand, v3 does not start from it.",
    },
}

ROTULOS: dict[str, dict[str, Any]] = {
    "pt": {
        "titulo": "Resultado do BR-EXP-003: três candidatas para o v3, com 10% de alertas por exercício",
        "aviso": "**Exploratório, não registrado.** Gerado de `docs/laboratorio/brasil/resultados/{id}-v{v}.json` "
        "([ficha {id}, versão {v}](../{id}-v{v}.md), aprovada por Roberto em 25/12/2026). A pergunta: com 10% das "
        "empresa-anos em alerta em cada exercício, alguma das três candidatas acha as quedas melhor que a regra boba e "
        "que o histórico de republicações? A queda é a republicação que diminui o patrimônio ou o lucro na DFP "
        "seguinte. Exercícios de 2010 a 2022, com a DFP seguinte até a de 2023, dentro do lacre do produto (versões "
        "entregues até 31/12/2024). Republicar não prova irregularidade, e um alerta não é acusação. O resultado não "
        "muda o v1, o v2, o estudo 2, a política de sinais nem o produto.",
        "resposta": "A resposta",
        "condicao": "Condição",
        "medida": "Medida",
        "pedido": "O que se pedia",
        "cumpriu": "Cumpriu",
        "sim": "sim",
        "nao": "não",
        "condicoes": {
            "1_dentro_dos_decis": "(1) ligada às quedas dentro dos decis de alavancagem",
            "2_acima_da_regra_boba": "(2) precisão acima da regra boba",
            "3_acima_do_historico": "(3) precisão acima do histórico de republicações",
            "a_1_so_entre_as_que_nunca_republicaram": "a (1), só entre as que nunca republicaram antes",
        },
        "z_medido": "DR de {dr}, z de {z}",
        "z_pedido": "z de {z} ou mais",
        "dif_medida": "{d}, limite inferior de {l}",
        "dif_pedida": "limite inferior acima de zero",
        "condicoes_nota": "A DR é a taxa de quedas das em alerta menos a das outras, dentro de cada decil de "
        "alavancagem do exercício, ponderada pelo tamanho do decil; z é a DR dividida pelo erro. A precisão é a parte "
        "das em alerta que teve queda. O erro e o limite inferior unilateral de 95% são os de {r} reamostragens de "
        "companhias (semente {s}), com o mesmo sorteio para as duas regras de cada diferença. A última linha só decide "
        "quando a (1) e a (2) valem e a (3) não.",
        "escolha": "A escolha, em 2010 a 2016",
        "escolha_nota": "A escolhida é a de maior precisão nas quedas: a {nome}. Escolher a melhor de três favorece "
        "quem teve sorte nesses exercícios, e por isso esta tabela não é evidência a favor dela.",
        "unica": "A medida única, em 2018 a 2022",
        "unica_nota": "Só a escolhida e as duas regras a vencer foram medidas aqui, uma vez. Nenhuma companhia sai "
        "desta medida.",
        "regra": "Regra",
        "em_alerta": "Em alerta",
        "eventos_em_alerta": "Quedas em alerta",
        "republicacoes_em_alerta": "Republicações em alerta",
        "precisao": "Precisão",
        "alarmes": "Alarmes por acerto",
        "parte": "Das quedas do período",
        "sorteio": "sorteio com o mesmo orçamento",
        "sorteio_nota": "O sorteio acerta, em média, a taxa de base: as quedas divididas pelas empresa-anos ({q} em "
        "{n}). Alarmes por acerto são as em alerta sem queda divididas pelas com queda.",
        "sem_total": "O total de quedas deste período não aparece: comparado com o que já está publicado, deixaria "
        "deduzir uma contagem de 1 a 4.",
        "novas": "Só entre as companhias que nunca republicaram antes",
        "novas_nota": "São {n} empresa-anos de {c} companhias, com {q} quedas. A {nome} pôs {a} delas em alerta e "
        "acertou {k}. A diferença dentro dos decis é de {dr}, com z de {z}.",
        "novas_sem": "São {n} empresa-anos de {c} companhias. As outras contagens não aparecem: comparadas com as da "
        "medida única, deixariam deduzir uma contagem de 1 a 4. Se cumpriu ou não, está na primeira tabela.",
        "descricao": "Como descrição, sem decidir nada",
        "descricao_nota": "As mesmas medidas nos outros desfechos, em 2018 a 2022, para a {nome}.",
        "desfecho": "Republicação",
        "dr": "DR nos decis",
        "z": "z",
        "contra_boba": "Precisão menos a da regra boba",
        "contra_historico": "Precisão menos a do histórico",
        "com_limite": "{d} (limite {l})",
        "partes": "Partes da D1 acima de zero, entre as {n} avaliadas: J (juro) em {J}, F (fornecedores) em {F}, R "
        "(recebíveis) em {R} e L (lucro que não virou caixa) em {L}.",
        "quem": "Quem entrou",
        "quem_nota": "O alerta é dado entre todas as avaliadas do exercício; a medida usa as que têm a DFP seguinte "
        "comparável. Sem valor, e por isso nunca em alerta: {r2a} no R2a, {c1} na C1 e {d1} na D1.",
        "exercicio": "Exercício",
        "avaliadas": "Avaliadas",
        "orcamento": "Alertas de cada regra",
        "com_a_medida": "Com a DFP seguinte",
        "ja_republicaram": "Já tinham republicado",
        "mascara": 'As contagens de 1 a 4 aparecem como "menos de 5", e — marca o número que as revelaria.',
        "conferencias": "Conferências antes de medir",
        "conferencias_lista": [
            "As entradas têm os SHA-256 da ficha.",
            "A execução limpa é a do estudo 1, em cada exercício de 2010 a 2022 e empresa-ano por empresa-ano: cada "
            "sinal e cada alerta do v1.",
            "A contagem das republicações é a de `docs/republicacoes_numeros.json`.",
            "Os decis e o erro da condição (1) são os das funções da confirmação dos EUA, no mesmo sorteio.",
        ],
        "limites": "O que este resultado não diz",
        "limites_nota": "Os limites estão na ficha. São poucos eventos, e só um efeito grande apareceria. Quem inflou "
        "o resultado e nunca corrigiu conta como alarme falso. Os exercícios de 2018 a 2022 já tinham sido usados com "
        "o v1, o v2 e a regra boba: nada aqui é confirmação. Depois desta medida, a republicação anual de 2018 a 2022 "
        "está gasta. Companhias abertas brasileiras não financeiras; não vale automaticamente para os EUA.",
        "execucao": "Execução",
        "execucao_nota": "Commit `{commit}`, Python `{python}`, lock `{lock}`; de {inicio} a {fim}. As entradas e os "
        "SHA-256 estão no JSON.",
    },
    "en": {
        "titulo": "Result of BR-EXP-003: three candidates for v3, with 10% of alerts per fiscal year",
        "aviso": "**Exploratory, not registered.** Generated from `docs/laboratorio/brasil/resultados/{id}-v{v}.json` "
        "([card {id}, version {v}](../{id}-v{v}.md), approved by Roberto on 2026-12-25). The question: with 10% of the "
        "company-years in alert in each fiscal year, does any of the three candidates find the falls better than the "
        "naive rule and than the restatement history? The fall is the restatement that reduces equity or net income in "
        "the next DFP. Fiscal years 2010 to 2022, with the next DFP up to that of 2023, within the product seal "
        "(versions delivered by 2024-12-31). A restatement does not prove an irregularity, and an alert is not an "
        "accusation. The result does not change v1, v2, study 2, the signal policy or the product.",
        "resposta": "The answer",
        "condicao": "Condition",
        "medida": "Measure",
        "pedido": "What was required",
        "cumpriu": "Met",
        "sim": "yes",
        "nao": "no",
        "condicoes": {
            "1_dentro_dos_decis": "(1) linked to the falls within the leverage deciles",
            "2_acima_da_regra_boba": "(2) precision above the naive rule",
            "3_acima_do_historico": "(3) precision above the restatement history",
            "a_1_so_entre_as_que_nunca_republicaram": "(1), only among those that had never restated before",
        },
        "z_medido": "DR of {dr}, z of {z}",
        "z_pedido": "z of {z} or more",
        "dif_medida": "{d}, lower limit of {l}",
        "dif_pedida": "lower limit above zero",
        "condicoes_nota": "The DR is the rate of falls of those in alert minus that of the others, within each "
        "leverage decile of the fiscal year, weighted by the size of the decile; z is the DR divided by the error. "
        "Precision is the share of those in alert that had a fall. The error and the one-sided 95% lower limit are "
        "those of {r} company resamples (seed {s}), with the same draw for the two rules of each difference. The last "
        "row only decides when (1) and (2) hold and (3) does not.",
        "escolha": "The choice, in 2010 to 2016",
        "escolha_nota": "The chosen one is the one with the highest precision on the falls: {nome}. Picking the best "
        "of three favors whoever was lucky in those fiscal years, and so this table is not evidence in its favor.",
        "unica": "The single measurement, in 2018 to 2022",
        "unica_nota": "Only the chosen candidate and the two rules to beat were measured here, once. No company leaves "
        "this measure.",
        "regra": "Rule",
        "em_alerta": "In alert",
        "eventos_em_alerta": "Falls in alert",
        "republicacoes_em_alerta": "Restatements in alert",
        "precisao": "Precision",
        "alarmes": "Alarms per hit",
        "parte": "Of the period's falls",
        "sorteio": "draw on the same budget",
        "sorteio_nota": "The draw hits, on average, the base rate: the falls divided by the company-years ({q} in "
        "{n}). Alarms per hit are those in alert without a fall divided by those with a fall.",
        "sem_total": "The total of falls of this period does not appear: compared with what is already published, it "
        "would let one deduce a count of 1 to 4.",
        "novas": "Only among the companies that had never restated before",
        "novas_nota": "They are {n} company-years of {c} companies, with {q} falls. {nome} put {a} of them in alert "
        "and hit {k}. The difference within the deciles is {dr}, with z of {z}.",
        "novas_sem": "They are {n} company-years of {c} companies. The other counts do not appear: compared with those "
        "of the single measurement, they would let one deduce a count of 1 to 4. Whether it was met is in the first "
        "table.",
        "descricao": "As description, deciding nothing",
        "descricao_nota": "The same measures on the other outcomes, in 2018 to 2022, for {nome}.",
        "desfecho": "Restatement",
        "dr": "DR within deciles",
        "z": "z",
        "contra_boba": "Precision minus the naive rule's",
        "contra_historico": "Precision minus the history's",
        "com_limite": "{d} (limit {l})",
        "partes": "Parts of D1 above zero, among the {n} evaluated: J (interest) in {J}, F (payables) in {F}, R "
        "(receivables) in {R} and L (profit that did not become cash) in {L}.",
        "quem": "Who entered",
        "quem_nota": "The alert is given among all those evaluated in the fiscal year; the measure uses those with a "
        "comparable next DFP. Without a value, and so never in alert: {r2a} in R2a, {c1} in C1 and {d1} in D1.",
        "exercicio": "Fiscal year",
        "avaliadas": "Evaluated",
        "orcamento": "Alerts of each rule",
        "com_a_medida": "With the next DFP",
        "ja_republicaram": "Had already restated",
        "mascara": 'Counts of 1 to 4 appear as "fewer than 5", and — marks a number that would reveal them.',
        "conferencias": "Checks before measuring",
        "conferencias_lista": [
            "The inputs have the card's SHA-256.",
            "The clean run is that of study 1, in each fiscal year from 2010 to 2022 and company-year by company-year: "
            "each signal and each alert of v1.",
            "The restatement count is that of `docs/republicacoes_numeros.json`.",
            "The deciles and the error of condition (1) are those of the US confirmation's functions, in the same draw."
            "",
        ],
        "limites": "What this result does not say",
        "limites_nota": "The limits are in the card. There are few events, and only a large effect would show. Whoever "
        "inflated earnings and never corrected them counts as a false alarm. Fiscal years 2018 to 2022 had already "
        "been used with v1, v2 and the naive rule: nothing here is confirmation. After this measurement, the annual "
        "restatement of 2018 to 2022 is spent. Brazilian non-financial listed companies; it does not automatically "
        "hold for the US.",
        "execucao": "Run",
        "execucao_nota": "Commit `{commit}`, Python `{python}`, lock `{lock}`; from {inicio} to {fim}. The inputs and "
        "their SHA-256 are in the JSON.",
    },
}


def _ou_traco(x: Any, lang: str) -> str:
    return "—" if x is None else _i(x, lang)


def _condicoes(res: Mapping[str, Any], lang: str) -> list[str]:
    r, m, sim = ROTULOS[lang], res["medida"], res["condicoes"]

    def pela_dr(d: Mapping[str, Any]) -> tuple[str, str]:
        medido = r["z_medido"].format(dr=_pp(d["dr"], lang), z=_num(d["z"], lang, 2))
        return ("—" if d["z"] is None else medido), r["z_pedido"].format(z=_num(1.645, lang, 3))

    def pela_diferenca(d: Mapping[str, Any]) -> tuple[str, str]:
        medido = r["dif_medida"].format(d=_pp(d["diferenca"], lang), l=_pp(d["limite_inferior"], lang))
        return ("—" if d["diferenca"] is None else medido), r["dif_pedida"]

    medidas = (
        pela_dr(m["dentro_dos_decis"]),
        pela_diferenca(m["contra"]["regra_boba"]),
        pela_diferenca(m["contra"]["historico"]),
        pela_dr(m["so_as_que_nunca_republicaram"]),
    )
    return _cabecalho([r[k] for k in ("condicao", "medida", "pedido", "cumpriu")]) + [
        _linha([r["condicoes"][k], *medida, r["sim" if sim[k] else "nao"]])
        for k, medida in zip(r["condicoes"], medidas, strict=True)
    ]


def _regras(celulas: Sequence[Mapping[str, Any]], lang: str) -> list[str]:
    """A tabela das regras nas quedas de um período, com o sorteio na última linha."""
    r, nomes = ROTULOS[lang], NOMES[lang]
    quedas = [c for c in celulas if c["desfecho"] == "queda"]
    colunas = ("regra", "em_alerta", "eventos_em_alerta", "precisao", "alarmes", "parte")
    linhas = [
        _linha([nomes[c["regra"]], _i(c["em_alerta"], lang), _i(c["eventos_em_alerta"], lang),
                _pct(c["precisao"], lang), _num(c["alarmes_por_acerto"], lang, 1), _pct(c["parte_dos_eventos"], lang)])
        for c in quedas
    ]  # fmt: skip
    base = quedas[0]["taxa_de_base"]
    alarmes = None if not base else (1 - base) / base
    sorteio = _linha([r["sorteio"], "—", "—", _pct(base, lang), _num(alarmes, lang, 1), "—"])
    nota = r["sem_total"]
    if base is not None:
        nota = r["sorteio_nota"].format(q=_i(quedas[0]["eventos"], lang), n=_i(quedas[0]["empresa_anos"], lang))
    return [*_cabecalho([r[k] for k in colunas]), *linhas, sorteio, "", nota]


def _novas(res: Mapping[str, Any], nome: str, lang: str) -> str:
    r, d = ROTULOS[lang], res["medida"]["so_as_que_nunca_republicaram"]
    n, c = _i(d["empresa_anos"], lang), _i(d["companhias"], lang)
    if d["em_alerta"] is None:
        return str(r["novas_sem"].format(n=n, c=c))
    return str(r["novas_nota"].format(n=n, c=c, q=_ou_traco(d["eventos"], lang), a=_i(d["em_alerta"], lang), nome=nome,
                                      k=_ou_traco(d["eventos_em_alerta"], lang), dr=_pp(d["dr"], lang),
                                      z=_num(d["z"], lang, 2)))  # fmt: skip


def _descricao(res: Mapping[str, Any], lang: str) -> list[str]:
    r, nomes = ROTULOS[lang], NOMES[lang]
    por = {(c["regra"], c["desfecho"]): c for c in res["medida"]["medidas"]["celulas"]}
    escolhida = res["escolha"]["escolhida"]
    colunas = ("desfecho", "em_alerta", "republicacoes_em_alerta", "precisao", "dr", "z", "contra_boba",
               "contra_historico")  # fmt: skip

    def limite(d: Mapping[str, Any]) -> str:
        if d["diferenca"] is None:
            return "—"
        return str(r["com_limite"].format(d=_pp(d["diferenca"], lang), l=_pp(d["limite_inferior"], lang)))

    linhas = _cabecalho([r[k] for k in colunas])
    for desfecho, m in res["medida"]["como_descricao"].items():
        c, dentro = por[escolhida, desfecho], m["dentro_dos_decis"]
        linhas.append(_linha([nomes[desfecho], _i(c["em_alerta"], lang), _ou_traco(c["eventos_em_alerta"], lang),
                              _pct(c["precisao"], lang), _pp(dentro["dr"], lang), _num(dentro["z"], lang, 2),
                              limite(m["contra"]["regra_boba"]), limite(m["contra"]["historico"])]))  # fmt: skip
    return linhas


def documento(res: Mapping[str, Any], lang: str) -> str:
    r, u, x = ROTULOS[lang], res["universo"], res["execucao"]
    nome = NOMES[lang][res["escolha"]["escolhida"]]
    colunas = ("exercicio", "avaliadas", "orcamento", "com_a_medida", "ja_republicaram")
    linhas = [
        f"# {r['titulo']}",
        "",
        "> " + r["aviso"].format(id=res["id"], v=res["versao_da_ficha"]),
        "",
        f"## {r['resposta']}",
        "",
        LEITURAS[lang][res["leitura"]].format(nome=nome),
        "",
        *_condicoes(res, lang),
        "",
        r["condicoes_nota"].format(r=_i(x["reamostragens"], lang), s=f"`{x['semente']}`"),
        "",
        f"## {r['escolha']}",
        "",
        r["escolha_nota"].format(nome=nome),
        "",
        *_regras(res["escolha"]["medidas"]["celulas"], lang),
        "",
        f"## {r['unica']}",
        "",
        r["unica_nota"],
        "",
        *_regras(res["medida"]["medidas"]["celulas"], lang),
        "",
        f"## {r['novas']}",
        "",
        _novas(res, nome, lang),
        "",
        f"## {r['descricao']}",
        "",
        r["descricao_nota"].format(nome=nome),
        "",
        *_descricao(res, lang),
        "",
        r["partes"].format(n=_i(u["empresa_anos"], lang),
                           **{p: _i(n, lang) for p, n in u["partes_da_d1_acima_de_zero"].items()}),
        "",
        f"## {r['quem']}",
        "",
        r["quem_nota"].format(**{c: _i(n, lang) for c, n in u["sem_valor"].items()}),
        "",
        *_cabecalho([r[k] for k in colunas]),
        *(_linha([p["exercicio"], *(_i(p[k], lang) for k in colunas[1:])]) for p in u["por_exercicio"]),
        "",
        r["mascara"],
        "",
        f"## {r['conferencias']}",
        "",
        *(f"- {c}" for c in r["conferencias_lista"]),
        "",
        f"## {r['limites']}",
        "",
        r["limites_nota"],
        "",
        f"## {r['execucao']}",
        "",
        r["execucao_nota"].format(commit=x["commit"], python=x["python"], lock=x["lock_sha256"],
                                  inicio=_data(x["inicio"], lang), fim=_data(x["fim"], lang)),
        "",
    ]  # fmt: skip
    return "\n".join(linhas)


# ---- o relatório curto, escrito depois do resultado ----


def acertos_esperados(empresa_anos: int, em_alerta: int, eventos: int, vezes: float) -> float:
    """Quantos eventos cairiam em alerta, em média, se quem está em alerta tivesse `vezes` a chance das outras. Com 1,
    é o sorteio."""
    parte = em_alerta / empresa_anos
    return eventos * vezes * parte / (vezes * parte + 1 - parte)


def _quedas(celulas: Sequence[Mapping[str, Any]]) -> dict[str, Mapping[str, Any]]:
    return {c["regra"]: c for c in celulas if c["desfecho"] == "queda"}


def premissas_da_leitura(res: Mapping[str, Any]) -> list[str]:
    """As afirmações do relatório curto que não são só números; a lista das que não valem no resultado."""
    antes, depois = _quedas(res["escolha"]["medidas"]["celulas"]), _quedas(res["medida"]["medidas"]["celulas"])
    historico, boba = depois["historico"], depois["regra_boba"]
    exercicios = [p for p in res["universo"]["por_exercicio"] if p["exercicio"] >= res["medida"]["exercicios"][0]]
    provas = {
        "a escolhida é a R2a": res["escolha"]["escolhida"] == "r2a",
        "nenhuma leitura, com as quatro contas sem cumprir": res["leitura"] == "nenhuma"
        and not any(res["condicoes"].values()),
        "a escolhida acertou menos de 5": depois["r2a"]["eventos_em_alerta"] == "menos de 5",
        "em 2010 a 2016 o histórico acertou mais que as três candidatas e que o sorteio": antes["historico"]["precisao"]
        > max(antes[c]["precisao"] for c in ("r2a", "c1", "d1", "regra_boba"))
        and antes["historico"]["precisao"] > antes["historico"]["taxa_de_base"],
        "em 2018 a 2022 o histórico acertou menos que o sorteio": historico["precisao"] < historico["taxa_de_base"],
        "em 2018 a 2022 a regra boba acertou mais que o sorteio": boba["precisao"] > boba["taxa_de_base"],
        "em cada exercício da medida havia mais companhias com histórico do que lugares na lista": all(
            p["ja_republicaram"] > p["orcamento"] for p in exercicios
        ),
    }
    return [k for k, vale in provas.items() if not vale]


def estoque_a_prazo() -> dict[str, float]:
    """As quatro partes da D1, pela conta da ficha, num exemplo inventado: R$ 100 a mais de estoque, com R$ 100 a mais
    de fornecedores, e o mesmo lucro, caixa e custo das vendas."""
    from chiocca.laboratorio.brasil.br_exp_003 import partes_da_d1

    antes: dict[str, float | None] = {
        "lucro_liquido": 50.0, "caixa_operacional": 50.0, "despesas_financeiras": 0.0, "emprestimos_cp": 0.0,
        "emprestimos_lp": 0.0, "fornecedores": 200.0, "custo_vendas": 1000.0, "contas_a_receber": 300.0,
        "receita_liquida": 1500.0, "estoques": 400.0,
    }  # fmt: skip
    partes = partes_da_d1(antes | {"estoques": 500.0, "fornecedores": 300.0}, antes, 0.0)
    assert partes is not None
    return partes


def republicacoes_de_2012() -> dict[str, int]:
    """Quantas das republicações são do exercício de 2012, e o menor e o maior número dos outros exercícios."""
    por = json.loads(REPUBLICACOES.read_text(encoding="utf-8"))["contagem"]["por_exercicio"]
    n = {a: int(v["republicacoes"]) for a, v in por.items()}
    outros = [v for a, v in n.items() if a != EXERCICIO_CONCENTRADO]
    return {"de_2012": n[EXERCICIO_CONCENTRADO], "todas": sum(n.values()), "menor": min(outros), "maior": max(outros)}


def quedas_de_2012() -> dict[str, int]:
    """As quedas de 2012 e em quantas a única razão escrita na nota explicativa é uma norma ou política contábil nova
    (a leitura está em docs/motivos.md)."""
    d = json.loads(MOTIVOS.read_text(encoding="utf-8"))
    anual = d["numero_corrigido"]["conjuntos"]["anual_2010_2016"]
    if d["causa_de_2012"]["anual_2010_2016"]["citam_uma_das_quatro"]["nao_citam"] not in (0, "menos de 5"):
        raise ValueError("BR-EXP-003: nem quase todas citam as normas de 2013, e o texto diz que sim")
    return {"quedas": int(anual["casos_por_exercicio"][EXERCICIO_CONCENTRADO]),
            "por_norma": int(anual["por_exercicio"][EXERCICIO_CONCENTRADO]["norma_ou_politica_nova"])}  # fmt: skip


def relatorio(res: Mapping[str, Any], simulacao: Sequence[Mapping[str, Any]], lang: str) -> str:
    """O relatório curto, com os números do resultado e, da simulação da ficha, a chance de cada leitura com a escolhida
    em 3 vezes."""
    escolhida = res["escolha"]["escolhida"]
    [chance] = [c for c in simulacao if c["candidata"] == escolhida and c["efeito"] == 3.0]
    x, m = res["execucao"], res["medida"]["medidas"]["celulas"]
    antes, depois = _quedas(res["escolha"]["medidas"]["celulas"]), _quedas(m)
    exercicios = [p for p in res["universo"]["por_exercicio"] if p["exercicio"] >= res["medida"]["exercicios"][0]]
    r2a, base = depois["r2a"], depois["r2a"]["taxa_de_base"]
    esperado = {k: acertos_esperados(r2a["empresa_anos"], r2a["em_alerta"], r2a["eventos"], k) for k in (1, 2, 3)}
    ja, lugares = [p["ja_republicaram"] for p in exercicios], [p["orcamento"] for p in exercicios]
    prazo, em_2012, quedas_em_2012 = estoque_a_prazo(), republicacoes_de_2012(), quedas_de_2012()
    n = {
        "id": res["id"], "v": res["versao_da_ficha"], "commit": f"`{x['commit'][:7]}`",
        "avaliadas": _i(res["universo"]["empresa_anos"], lang), "com": _i(res["universo"]["com_a_medida"], lang),
        **{f"{r}_{k}": _i(antes[r][c], lang) for r in ("r2a", "c1", "d1", "historico")
           for k, c in (("n", "em_alerta"), ("q", "eventos_em_alerta"))},
        "r2a_p": _pct(antes["r2a"]["precisao"], lang), "sorteio_antes": _pct(antes["r2a"]["taxa_de_base"], lang),
        "h_p": _pct(antes["historico"]["precisao"], lang), "h_total": _i(antes["historico"]["eventos"], lang),
        "h_vezes": _num(antes["historico"]["precisao"] / antes["historico"]["taxa_de_base"], lang, 1),
        "h_falsos": _num(antes["historico"]["alarmes_por_acerto"], lang, 1),
        "s_falsos": _num((1 - antes["historico"]["taxa_de_base"]) / antes["historico"]["taxa_de_base"], lang, 1),
        "quedas": _i(r2a["eventos"], lang), "alertas": _i(r2a["em_alerta"], lang), "sorteio": _pct(base, lang),
        "e1": _num(esperado[1], lang, 1), "e2": _num(esperado[2], lang, 1), "e3": _num(esperado[3], lang, 1),
        "h2_n": _i(depois["historico"]["em_alerta"], lang), "h2_q": _i(depois["historico"]["eventos_em_alerta"], lang),
        "h2_p": _pct(depois["historico"]["precisao"], lang),
        "h2_falsos": _num(depois["historico"]["alarmes_por_acerto"], lang, 1),
        "s2_falsos": _num((1 - base) / base, lang, 1),
        "ja_menor": _i(min(ja), lang), "ja_maior": _i(max(ja), lang),
        "lugares_menor": _i(min(lugares), lang), "lugares_maior": _i(max(lugares), lang),
        "b_n": _i(depois["regra_boba"]["em_alerta"], lang), "b_q": _i(depois["regra_boba"]["eventos_em_alerta"], lang),
        "b_p": _pct(depois["regra_boba"]["precisao"], lang),
        **{f"sim_{q}": f"{_num(100 * chance[q], lang, 1)}%" for q in ("vence", "acrescenta", "nenhuma")},
        "prazo_f": _i(prazo["F"], lang), "prazo_l": _i(prazo["L"], lang), "prazo": _i(sum(prazo.values()), lang),
        "r2012": _i(em_2012["de_2012"], lang), "r_todas": _i(em_2012["todas"], lang),
        "r_menor": _i(em_2012["menor"], lang), "r_maior": _i(em_2012["maior"], lang),
        "q2012": _i(quedas_em_2012["quedas"], lang), "q_norma": _i(quedas_em_2012["por_norma"], lang),
    }  # fmt: skip
    r = RELATORIO[lang]
    return "\n".join([f"# {r['titulo'].format(**n)}", "", "> " + r["aviso"].format(**n), "",
                      *("- " + p.format(**n) for p in r["pontos"]), ""])  # fmt: skip


RELATORIO: dict[str, dict[str, Any]] = {
    "pt": {
        "titulo": "Relatório curto do {id}, versão {v}",
        "aviso": "**exploratório, não registrado.** Gerado por `python -m chiocca.laboratorio.brasil.br_exp_003 "
        "--documentos` a partir do resultado ([`BR-EXP-003-v2.json`](../resultados/BR-EXP-003-v2.json); "
        "[documento](../resultados/BR-EXP-003-v2.md)), pela [ficha](../BR-EXP-003-v2.md) aprovada por Roberto em "
        "25/12/2026. Não muda o v1, o v2, o estudo 2, a política de sinais nem o produto. Só agregados, sem nenhuma "
        "lista de companhias. Um alerta não é acusação.",
        "pontos": [
            "**A pergunta:** com 10% das empresa-anos em alerta em cada exercício, alguma das três candidatas acha as "
            "quedas melhor que a regra boba e que o histórico de republicações? A queda é a republicação que diminui o "
            "patrimônio ou o lucro.",
            "**Conferências antes de medir** (execução no commit {commit}): as entradas têm os SHA-256 da ficha; cada "
            "sinal e cada alerta do v1 são os do estudo 1, nas {avaliadas} empresa-anos; a contagem das republicações "
            "é a de `docs/republicacoes_numeros.json`; e os decis e o erro são os das funções da confirmação dos EUA. "
            "{com} empresa-anos têm a DFP seguinte comparável.",
            "**A escolha, em 2010 a 2016:** a R2a ficou na frente, com {r2a_q} quedas em {r2a_n} alertas ({r2a_p}). A "
            "C1 teve {c1_q} em {c1_n}, e a D1, {d1_q} em {d1_n}. Um sorteio com o mesmo orçamento acertaria "
            "{sorteio_antes}.",
            "**A resposta: a R2a não venceu nem cumpriu a leitura intermediária.** Medida uma vez só, em 2018 a 2022, "
            "ela pôs {alertas} empresa-anos em alerta e acertou menos de 5 das {quedas} quedas. Não apareceu ligação "
            "dentro dos decis de alavancagem, e a precisão não passou a da regra boba nem a do histórico.",
            "**O tamanho disso:** um sorteio com os mesmos {alertas} alertas acertaria, em média, {e1} quedas. Se quem "
            "está em alerta tivesse o dobro da chance das outras, o esperado seria {e2}; com o triplo, {e3}. Menos de "
            "5 fica longe das duas. Esta conta foi escrita depois do resultado, só para ajudar a ler o número.",
            "**O que o histórico de republicações acertou sozinho:** em 2010 a 2016, {historico_q} das {h_total} "
            "quedas, com {historico_n} alertas. É {h_p} de acerto, {h_vezes} vezes o do sorteio: {h_falsos} alarmes "
            "falsos por acerto, contra {s_falsos}. Em 2018 a 2022, {h2_q} das {quedas}, com {h2_n} alertas: {h2_p}, "
            "abaixo dos {sorteio} do sorteio, com {h2_falsos} alarmes falsos por acerto, contra {s2_falsos}. O que "
            "funcionou no começo não se repetiu.",
            "**Um motivo possível, que não foi testado:** em 2018 a 2022, de {ja_menor} a {ja_maior} companhias por "
            "exercício já tinham republicado, para {lugares_menor} a {lugares_maior} lugares na lista. Pela ficha, "
            "entram as mais endividadas delas.",
            "**A regra boba** acertou {b_q} em {b_n} alertas ({b_p}), contra {sorteio} do sorteio. São poucos acertos, "
            "e a ficha não pediu o erro dessa conta.",
            "**O teste tinha pouca força, e isso estava escrito antes:** pela simulação da ficha, com a R2a em três "
            "vezes, a chance de vencer era de {sim_vence}, a de só acrescentar (quando a escolhida não venceu o "
            "histórico de republicações), de {sim_acrescenta}, e a de nenhuma das duas, de {sim_nenhuma}.",
            "**Leitura:** pela leitura escrita antes, o v3 não parte da R2a. Por decisão de Roberto de 25/12/2026, o "
            "v3 espera os dados novos.",
            "**A republicação anual de 2018 a 2022 está gasta** (decisão de Roberto de 25/12/2026). O v1, o v2, a "
            "regra boba, o histórico e a R2a já foram medidos contra ela. Nenhum outro sinal será.",
            "**O que isto não diz:** republicar não prova irregularidade, e quem inflou o resultado e nunca corrigiu "
            "conta como alarme falso. A C1 e a D1 não foram medidas em 2018 a 2022, e nada aqui fala delas nesses "
            "exercícios. A R2a é uma das secundárias da confirmação dos EUA, e este resultado não muda aquela conta.",
            "**A execução:** rodou uma vez, sem desvio da ficha. Antes, o programa foi ensaiado com as listas de "
            "verdade e republicações sorteadas, sem ler nenhuma republicação de verdade.",
            "**Limitação achada depois do resultado: a D1 conta duas vezes o estoque comprado a prazo.** A ficha diz "
            "que cada real entra uma vez só, e aqui isso não vale. Exemplo inventado: uma companhia aumenta o estoque "
            "em R$ 100 e fica devendo os mesmos R$ 100 a mais aos fornecedores, sem mudar o lucro, o caixa nem o "
            "custo das vendas. A conta dá F = {prazo_f} e L = {prazo_l}, ou seja, {prazo}. A ficha aprovada não muda, "
            "e o teste não é refeito.",
            "**Limitação achada depois do resultado: o exercício de 2012 pesa mais que os outros.** O exercício de "
            "2012 tem {r2012} das {r_todas} republicações; os outros têm de {r_menor} a {r_maior}. Pelas [notas "
            "explicativas](../../../motivos.md), das {q2012} quedas desse exercício, {q_norma} têm como única razão "
            "uma norma ou política contábil nova, quase sempre as normas adotadas em 2013, com 2012 refeito para "
            "comparação. Isso não é erro nem manipulação. Este teste contou essas republicações como as outras, e "
            "não é refeito.",
        ],
    },
    "en": {
        "titulo": "Short report of {id}, version {v}",
        "aviso": "**exploratory, not registered.** Generated by `python -m chiocca.laboratorio.brasil.br_exp_003 "
        "--documentos` from the result "
        "([`BR-EXP-003-v2.json`](../../../../laboratorio/brasil/resultados/BR-EXP-003-v2.json); "
        "[document](../results/BR-EXP-003-v2.md)), under the [card](../BR-EXP-003-v2.md) approved by Roberto on "
        "2026-12-25. It does not change v1, v2, study 2, the signal policy or the product. Only aggregates, with no "
        "list of companies. An alert is not an accusation.",
        "pontos": [
            "**The question:** with 10% of the company-years in alert in each fiscal year, does any of the three "
            "candidates find the falls better than the naive rule and than the restatement history? The fall is the "
            "restatement that reduces equity or net income.",
            "**Checks before measuring** (run at commit {commit}): the inputs have the card's SHA-256; each signal and "
            "each alert of v1 are those of study 1, in the {avaliadas} company-years; the restatement count is that of "
            "`docs/republicacoes_numeros.json`; and the deciles and the error are those of the US confirmation's "
            "functions. {com} company-years have a comparable next DFP.",
            "**The choice, in 2010 to 2016:** R2a came first, with {r2a_q} falls in {r2a_n} alerts ({r2a_p}). C1 had "
            "{c1_q} in {c1_n}, and D1, {d1_q} in {d1_n}. A draw on the same budget would hit {sorteio_antes}.",
            "**The answer: R2a neither won nor met the intermediate reading.** Measured only once, in 2018 to 2022, it "
            "put {alertas} company-years in alert and hit fewer than 5 of the {quedas} falls. No link appeared within "
            "the leverage deciles, and its precision did not pass the naive rule's or the history's.",
            "**The size of this:** a draw with the same {alertas} alerts would hit, on average, {e1} falls. If those "
            "in alert had twice the others' chance, {e2} would be expected; with three times, {e3}. Fewer than 5 is "
            "far from both. This calculation was written after the result, only to help read the number.",
            "**What the restatement history got right on its own:** in 2010 to 2016, {historico_q} of the {h_total} "
            "falls, with {historico_n} alerts. That is {h_p} of hits, {h_vezes} times the draw's: {h_falsos} false "
            "alarms per hit, against {s_falsos}. In 2018 to 2022, {h2_q} of the {quedas}, with {h2_n} alerts: {h2_p}, "
            "below the draw's {sorteio}, with {h2_falsos} false alarms per hit, against {s2_falsos}. What worked at "
            "the start did not repeat.",
            "**A possible reason, not tested:** in 2018 to 2022, {ja_menor} to {ja_maior} companies per fiscal year "
            "had already restated, for {lugares_menor} to {lugares_maior} places on the list. Under the card, the most "
            "indebted of them get in.",
            "**The naive rule** hit {b_q} in {b_n} alerts ({b_p}), against the draw's {sorteio}. The hits are few, and "
            "the card did not ask for the error of this calculation.",
            "**The test had little power, and that was written beforehand:** by the card's simulation, with R2a at "
            "three times, the chance of winning was {sim_vence}, that of only adding (when the chosen one did not beat "
            "the restatement history), {sim_acrescenta}, and that of neither, {sim_nenhuma}.",
            "**Reading:** by the reading written beforehand, v3 does not start from R2a. By Roberto's decision of "
            "2026-12-25, v3 waits for the new data.",
            "**The annual restatement of 2018 to 2022 is spent** (Roberto's decision of 2026-12-25). v1, v2, the naive "
            "rule, the history and R2a have already been measured against it. No other signal will be.",
            "**What this does not say:** a restatement does not prove an irregularity, and whoever inflated earnings "
            "and never corrected them counts as a false alarm. C1 and D1 were not measured in 2018 to 2022, and "
            "nothing here speaks of them in those fiscal years. R2a is one of the secondary measures of the US "
            "confirmation, and this result does not change that one.",
            "**The run:** it ran once, with no deviation from the card. Before that, the program was rehearsed with "
            "the real lists and drawn restatements, without reading any real restatement.",
            "**Limitation found after the result: D1 counts twice the inventory bought on credit.** The card says that "
            "each real enters only once, and here that does not hold. An invented example: a company raises its "
            "inventory by R$ 100 and owes its suppliers the same R$ 100 more, with no change in net income, cash or "
            "cost of sales. The calculation gives F = {prazo_f} and L = {prazo_l}, that is, {prazo}. The approved card "
            "does not change, and the test is not redone.",
            "**Limitation found after the result: fiscal year 2012 weighs more than the others.** Fiscal year 2012 has "
            "{r2012} of the {r_todas} restatements; the others have {r_menor} to {r_maior}. According to the "
            "[explanatory notes](../../../reasons.md), of that fiscal year's {q2012} falls, {q_norma} have a new "
            "accounting standard or policy as the only reason, almost always the standards adopted in 2013, with 2012 "
            "redone for comparison. That is neither an error nor manipulation. This test counted those restatements "
            "like the others, and it is not redone.",
        ],
    },
}
