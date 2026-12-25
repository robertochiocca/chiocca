"""Os textos do documento gerado do BR-EXP-007 (PT e EN), escritos antes de rodar para cada leitura possível. Toda frase
que usa a leitura "acrescenta" diz, nela mesma, que a escolhida não venceu o histórico de problemas."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from chiocca.laboratorio.brasil import medida_unica_textos as mt
from chiocca.laboratorio.brasil.br_exp_001_textos import _i

PALAVRAS = {
    "pt": mt.Palavras(
        regras={"divida_liquida": "a dívida que some", "fornecedores": "os fornecedores que incham",
                "contas_a_receber": "as contas a receber que incham", "regra_boba": "regra boba",
                "historico": "histórico de problemas"},
        ligada="ligada ao problema no documento", historico="histórico de problemas", em_alerta="Problemas em alerta",
        do_periodo="Dos problemas do período", acontecimentos="os problemas no documento", sem="sem problema",
        com="com problema", nunca="nunca tinham tido o problema",
    ),
    "en": mt.Palavras(
        regras={"divida_liquida": "the debt that vanishes", "fornecedores": "the payables that swell",
                "contas_a_receber": "the receivables that swell", "regra_boba": "naive rule",
                "historico": "history of problems"},
        ligada="linked to the problem in the filing", historico="history of problems", em_alerta="Problems in alert",
        do_periodo="Of the period's problems", acontecimentos="the problems in the filing", sem="without a problem",
        com="with a problem", nunca="had never had the problem",
    ),
}  # fmt: skip

LEITURAS: dict[str, dict[str, str]] = {
    "pt": {
        "vence": "**A escolhida venceu.** Em 2018 a 2022, a candidata “{nome}” cumpriu as três condições escritas "
        "antes: ficou ligada ao problema no documento entre companhias do mesmo exercício e do mesmo decil de "
        "alavancagem, acertou mais que a regra boba e acertou mais que o histórico de problemas. Pela leitura escrita "
        "antes, ela é a candidata a sinal do v3, a confirmar em exercícios novos.",
        "acrescenta": "**A escolhida só acrescenta: ela não venceu o histórico de problemas.** Em 2018 a 2022, a "
        "candidata “{nome}” cumpriu as condições (1) e (2) e também a (1) só entre as companhias que nunca tinham tido "
        "o problema. Isso não é vitória.",
        "nenhuma": "**A escolhida não venceu nem cumpriu a leitura intermediária.** Em 2018 a 2022, a candidata "
        "“{nome}” não cumpriu as condições escritas antes; a tabela diz quais. Pela leitura escrita antes, o v3 não "
        "parte dela.",
    },
    "en": {
        "vence": "**The chosen candidate won.** In 2018 to 2022, the candidate “{nome}” met the three conditions "
        "written beforehand: it was linked to the problem in the filing among companies of the same fiscal year and "
        "the same leverage decile, it hit more than the naive rule and it hit more than the history of problems. By "
        "the reading written beforehand, it is the candidate signal for v3, to be confirmed in new fiscal years.",
        "acrescenta": "**The chosen candidate only adds: it did not beat the history of problems.** In 2018 to 2022, "
        "the candidate “{nome}” met conditions (1) and (2) and also (1) only among the companies that had never had "
        "the problem. This is not a win.",
        "nenhuma": "**The chosen candidate neither won nor met the intermediate reading.** In 2018 to 2022, the "
        "candidate “{nome}” did not meet the conditions written beforehand; the table says which. By the reading "
        "written beforehand, v3 does not start from it.",
    },
}

ROTULOS: dict[str, dict[str, Any]] = {
    "pt": {
        "titulo": "Resultado do BR-EXP-007: a virada do ano que os trimestres mostram, com 10% de alertas por exercício"
        "",
        "aviso": "**Exploratório, não registrado.** Gerado de `docs/laboratorio/brasil/resultados/{id}-v{v}.json` "
        "([ficha {id}, versão {v}](../{id}-v{v}.md), aprovada por Roberto em 25/12/2026). A pergunta: com 10% das "
        "empresa-anos em alerta em cada exercício, quem mais arruma o balanço só para a foto do fim do ano tem mais "
        "problema no documento depois? O problema é a DFP entregue de novo, um atraso ou um aviso, nos 12 meses depois "
        "do corte. A DFP entregue de novo só por forma não conta ([regra](../../../regra-dos-motivos.md)). Tudo dentro "
        "do lacre do produto (versões entregues até 31/12/2024). Um problema no documento não prova irregularidade, e "
        "um alerta não é acusação. O resultado não muda o v1, o v2, o estudo 2, a política de sinais nem o produto.",
        "resposta": "A resposta",
        "escolha": "A escolha, em 2012 a 2016",
        "escolha_nota": "A escolhida é a de maior precisão: “{nome}”. Escolher a melhor de três favorece quem teve "
        "sorte nesses exercícios, e por isso esta tabela não é evidência a favor dela.",
        "unica": "A medida única, em 2018 a 2022",
        "unica_nota": "Só a escolhida e as duas regras a vencer foram medidas aqui, uma vez. Quem republicou o ano "
        "fica fora da conta, dos dois lados.",
        "novas": "Só entre as companhias que nunca tinham tido o problema",
        "quem": "Quem entrou",
        "quem_nota": "O alerta é dado entre todas as avaliadas do exercício. Sem valor, e por isso nunca em alerta: "
        "{divida_liquida} na dívida, {fornecedores} nos fornecedores e {contas_a_receber} nas contas a receber; falta "
        "algum dos seis trimestres, alguma das contas ou a DFP do ano anterior. A virada passou do tamanho do ativo em "
        "{m_divida_liquida}, {m_fornecedores} e {m_contas_a_receber} casos, o que costuma ser erro de escala no "
        "documento; o número entra como foi entregue.",
        "conferencias": "Conferências antes de medir",
        "conferencias_lista": [
            "As entradas têm os SHA-256 da ficha.",
            "As avaliadas e a alavancagem delas, refeita das contas lidas, são as do estudo 1.",
            "Os acontecimentos, antes e depois da regra dos motivos, são os das contagens públicas "
            "(`docs/acontecimentos_numeros.json`).",
            "Os decis e o erro da condição (1) são os das funções da confirmação dos EUA, no mesmo sorteio.",
        ],
        "limites": "O que este resultado não diz",
        "limites_nota": "Os limites estão na ficha. Um atraso ou uma entrega de novo tem muitos motivos, e uma compra, "
        "uma captação ou uma venda grande perto do fim do ano também aparece como virada. São poucos acontecimentos, e "
        "só um efeito grande apareceria. Os exercícios de 2018 a 2022 já tinham sido usados com outros desfechos: nada "
        "aqui é confirmação. Depois desta medida, o problema no documento de 2018 a 2022 está gasto. Companhias "
        "abertas brasileiras não financeiras; não vale automaticamente para os EUA.",
        "execucao": "Execução",
    },
    "en": {
        "titulo": "Result of BR-EXP-007: the year-end turn that the quarters show, with 10% of alerts per fiscal year",
        "aviso": "**Exploratory, not registered.** Generated from `docs/laboratorio/brasil/resultados/{id}-v{v}.json` "
        "([card {id}, version {v}](../{id}-v{v}.md), approved by Roberto on 2026-12-25). The question: with 10% of the "
        "company-years in alert in each fiscal year, do those that tidy the balance sheet most only for the year-end "
        "picture have more problems in the filing afterwards? The problem is the DFP filed again, a delay or a notice, "
        "in the 12 months after the cutoff. A DFP filed again only for form does not count "
        "([rule](../../../reasons-rule.md)). Everything within the product seal (versions delivered by 2024-12-31). A "
        "problem in the filing does not prove an irregularity, and an alert is not an accusation. The result does not "
        "change v1, v2, study 2, the signal policy or the product.",
        "resposta": "The answer",
        "escolha": "The choice, in 2012 to 2016",
        "escolha_nota": "The chosen one is the one with the highest precision: “{nome}”. Picking the best of three "
        "favors whoever was lucky in those fiscal years, and so this table is not evidence in its favor.",
        "unica": "The single measurement, in 2018 to 2022",
        "unica_nota": "Only the chosen candidate and the two rules to beat were measured here, once. Whoever restated "
        "the year is out of the count, on both sides.",
        "novas": "Only among the companies that had never had the problem",
        "quem": "Who entered",
        "quem_nota": "The alert is given among all those evaluated in the fiscal year. Without a value, and so never "
        "in alert: {divida_liquida} for debt, {fornecedores} for payables and {contas_a_receber} for receivables; one "
        "of the six quarters, one of the accounts or the previous year's DFP is missing. The turn exceeded the size of "
        "total assets in {m_divida_liquida}, {m_fornecedores} and {m_contas_a_receber} cases, which is usually a scale "
        "error in the filing; the number enters as it was delivered.",
        "conferencias": "Checks before measuring",
        "conferencias_lista": [
            "The inputs have the card's SHA-256.",
            "Those evaluated and their leverage, redone from the accounts read, are those of study 1.",
            "The events, before and after the reasons rule, are those of the public counts "
            "(`docs/acontecimentos_numeros.json`).",
            "The deciles and the error of condition (1) are those of the US confirmation's functions, in the same draw."
            "",
        ],
        "limites": "What this result does not say",
        "limites_nota": "The limits are in the card. A delay or a new filing has many reasons, and an acquisition, a "
        "borrowing or a large sale near the year-end also shows up as a turn. There are few events, and only a large "
        "effect would show. Fiscal years 2018 to 2022 had already been used with other outcomes: nothing here is "
        "confirmation. After this measurement, the problem in the filing of 2018 to 2022 is spent. Brazilian "
        "non-financial listed companies; it does not automatically hold for the US.",
        "execucao": "Run",
    },
}


def documento(res: Mapping[str, Any], lang: str) -> str:
    r, p, u = ROTULOS[lang], PALAVRAS[lang], res["universo"]
    nome = p.regras[res["escolha"]["escolhida"]]
    contas = {c: _i(n, lang) for c, n in u["sem_valor"].items()}
    contas |= {f"m_{c}": _i(n, lang) for c, n in u["maiores_que_o_ativo"].items()}
    linhas = [
        f"# {r['titulo']}", "",
        "> " + r["aviso"].format(id=res["id"], v=res["versao_da_ficha"]), "",
        f"## {r['resposta']}", "",
        LEITURAS[lang][res["leitura"]].format(nome=nome), "",
        *mt.condicoes(res, p, lang), "",
        mt.nota_das_condicoes(res, res["execucao"], p, lang), "",
        f"## {r['escolha']}", "",
        r["escolha_nota"].format(nome=nome), "",
        *mt.regras(res["escolha"]["medidas"]["celulas"], p, lang), "",
        f"## {r['unica']}", "",
        r["unica_nota"], "",
        *mt.regras(res["medida"]["medidas"]["celulas"], p, lang), "",
        f"## {r['novas']}", "",
        mt.novas(res, lang), "",
        f"## {r['quem']}", "",
        r["quem_nota"].format(**contas), "",
        *mt.quem_entrou(u["por_exercicio"], lang), "",
        f"## {r['conferencias']}", "",
        *(f"- {c}" for c in r["conferencias_lista"]), "",
        f"## {r['limites']}", "",
        r["limites_nota"], "",
        f"## {r['execucao']}", "",
        mt.execucao(res["execucao"], lang), "",
    ]  # fmt: skip
    return "\n".join(linhas)
