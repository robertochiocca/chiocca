"""Os textos do documento gerado do BR-EXP-003 (PT e EN), escritos antes de rodar para cada leitura possível.

Toda frase que usa a leitura "acrescenta" diz, nela mesma, que a escolhida não venceu o histórico de republicações
(pedido de Roberto de 25/12/2026, item 3c)."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from chiocca.laboratorio.brasil.br_exp_001_textos import _cabecalho, _data, _i, _linha, _num, _pct, _pp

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
