"""Os textos do documento gerado do BR-EXP-006 (PT e EN), escritos antes de rodar para cada leitura possível de cada uma
das duas candidatas, e para o índice que não passou pela porta. Toda frase que usa a leitura "acrescenta" diz, nela
mesma, que a candidata não venceu o histórico de republicações."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import replace
from typing import Any

from chiocca.laboratorio.brasil import indice_de_pesos as ip
from chiocca.laboratorio.brasil import medida_unica_textos as mt
from chiocca.laboratorio.brasil.br_exp_001_textos import _i

INDICE = {
    "pt": {ip.APRENDIDA: "o índice, com os pesos aprendidos", ip.SIMPLES: "o índice, com pesos iguais"},
    "en": {ip.APRENDIDA: "the index, with the learned weights", ip.SIMPLES: "the index, with equal weights"},
}

PALAVRAS = {
    "pt": mt.Palavras(
        regras={"demora": "a demora", "reentregas": "a reentrega", "marcas": "as marcas juntas",
                "regra_boba": "regra boba", "historico": "histórico de republicações"},
        ligada="ligada ao trimestre reapresentado para menos", historico="histórico de republicações",
        em_alerta="Trimestres para menos em alerta", do_periodo="Dos trimestres para menos do período",
        acontecimentos="os casos de trimestre reapresentado para menos", sem="sem trimestre para menos",
        com="com trimestre para menos", nunca="nunca tinham republicado",
    ),
    "en": mt.Palavras(
        regras={"demora": "the delay", "reentregas": "the refiling", "marcas": "the marks together",
                "regra_boba": "naive rule", "historico": "restatement history"},
        ligada="linked to the quarter restated downward", historico="restatement history",
        em_alerta="Downward quarters in alert", do_periodo="Of the period's downward quarters",
        acontecimentos="the cases of a quarter restated downward", sem="without a downward quarter",
        com="with a downward quarter", nunca="had never restated",
    ),
}  # fmt: skip

QUEM = {
    "pt": {"conduta": ("A conduta", "ela"), "indice": ("O índice", "ele")},
    "en": {"conduta": ("The conduct candidate", "it"), "indice": ("The index", "it")},
}

LEITURAS: dict[str, dict[str, str]] = {
    "pt": {
        "vence": "**{quem} venceu.** Em 2018 a 2022, a candidata “{nome}” cumpriu as três condições escritas antes: "
        "ficou ligada ao trimestre reapresentado para menos entre companhias do mesmo exercício e do mesmo decil de "
        "alavancagem, acertou mais que a regra boba e acertou mais que o histórico de republicações. Pela leitura "
        "escrita antes, ela é candidata a sinal do v3, a confirmar em exercícios novos.",
        "acrescenta": "**{quem} só acrescenta: {ele} não venceu o histórico de republicações.** Em 2018 a 2022, a "
        "candidata “{nome}” cumpriu as condições (1) e (2) e também a (1) só entre as companhias que nunca tinham "
        "republicado. Isso não é vitória.",
        "nenhuma": "**{quem} não venceu nem cumpriu a leitura intermediária.** Em 2018 a 2022, a candidata “{nome}” "
        "não cumpriu as condições escritas antes; a tabela diz quais. Pela leitura escrita antes, o v3 não parte dela.",
    },
    "en": {
        "vence": "**{quem} won.** In 2018 to 2022, the candidate “{nome}” met the three conditions written beforehand: "
        "it was linked to the quarter restated downward among companies of the same fiscal year and the same leverage "
        "decile, it hit more than the naive rule and it hit more than the restatement history. By the reading written "
        "beforehand, it is a candidate signal for v3, to be confirmed in new fiscal years.",
        "acrescenta": "**{quem} only adds: {ele} did not beat the restatement history.** In 2018 to 2022, the "
        "candidate “{nome}” met conditions (1) and (2) and also (1) only among the companies that had never restated. "
        "This is not a win.",
        "nenhuma": "**{quem} neither won nor met the intermediate reading.** In 2018 to 2022, the candidate “{nome}” "
        "did not meet the conditions written beforehand; the table says which. By the reading written beforehand, v3 "
        "does not start from it.",
    },
}

ROTULOS: dict[str, dict[str, Any]] = {
    "pt": {
        "titulo": "Resultado do BR-EXP-006: a conduta e o índice, medidos juntos, com 10% de alertas por exercício",
        "titulo_sozinha": "Resultado do BR-EXP-006: a conduta da companhia antes do corte, com 10% de alertas por "
        "exercício",
        "aviso": "**Exploratório, não registrado.** Gerado de `docs/laboratorio/brasil/resultados/{id}-v{v}.json` "
        "([ficha {id}, versão {v}](../{id}-v{v}.md), aprovada por Roberto em 25/12/2026). A pergunta: com 10% das "
        "empresa-anos em alerta em cada exercício, a conduta da companhia até o corte{ou_o_indice} "
        "acha os trimestres reapresentados para menos melhor que a regra boba e que o histórico de republicações? O "
        "trimestre para menos é o que o ITR do ano seguinte mostra com o lucro ou o patrimônio menor. {motivos} Tudo "
        "dentro do lacre do produto (versões entregues até 31/12/2024). Corrigir um número não prova irregularidade, e "
        "um alerta não é acusação. O resultado não muda o v1, o v2, o estudo 2, a política de sinais nem o produto.",
        "ou_o_indice": " ou o índice de pesos aprendidos",
        "com_motivos": "A correção só por norma ou política contábil nova não conta "
        "([regra](../../../regra-dos-motivos.md)).",
        "sem_2012": "A leitura dos motivos não alcançou os 80% ([regra](../../../regra-dos-motivos.md)): ela não é "
        "usada, e o exercício de 2012 sai inteiro da escolha.",
        "resposta": "A resposta",
        "juntas": "As duas passaram, e elas não são juntadas: pela regra escrita antes, o agente só relata, e Roberto "
        "decide.",
        "sozinha": "O índice de pesos aprendidos não passou pela porta do [BR-EXP-008](BR-EXP-008-v1.md) e não foi "
        "medido aqui. A conduta foi medida sozinha, com os cortes da versão 1 da ficha.",
        "cortes": "Como são duas medidas na mesma execução, o corte é mais duro para cada uma.",
        "gasto": "Depois desta medida, o trimestre reapresentado para menos de 2018 a 2022 está gasto: nenhum outro "
        "sinal é medido contra ele.",
        "da_conduta": "As condições da conduta: {nome}",
        "do_indice": "As condições do índice: {nome}",
        "escolha": "A escolha da conduta, em 2011 a 2016",
        "escolha_nota": "A escolhida é a de maior precisão: “{nome}”. Escolher a melhor de três favorece quem teve "
        "sorte nesses exercícios, e por isso esta tabela não é evidência a favor dela.",
        "unica": "A medida única, em 2018 a 2022",
        "unica_nota": "Só as candidatas e as duas regras a vencer foram medidas aqui, uma vez, no mesmo dado. Quem "
        "republicou o ano fica fora da conta, dos dois lados.",
        "novas": "Só entre as companhias que nunca tinham republicado",
        "quem": "Quem entrou",
        "quem_nota": "O alerta é dado entre todas as avaliadas do exercício. Sem valor, e por isso nunca em alerta: "
        "{demora} na demora, {reentregas} na reentrega e {marcas} nas marcas juntas.",
        "quem_indice": "No índice, de 2018 a 2022, são {indice}: falta o lucro, o caixa operacional ou o ativo.",
        "ja_republicaram": "Já tinham republicado",
        "empate": "No empate da reentrega e das marcas juntas, vale a maior demora e, depois, a maior alavancagem.",
        "conferencias": "Conferências antes de medir",
        "conferencias_lista": [
            "As entradas têm os SHA-256 da ficha.",
            "As avaliadas são as do estudo 1.",
            "Os acontecimentos, antes e depois da regra dos motivos, e as marcas até o corte são os das contagens "
            "públicas (`docs/acontecimentos_numeros.json`).",
            "O índice congelado tem o SHA-256 do resultado do BR-EXP-008.",
            "Os decis e o erro da condição (1) são os das funções da confirmação dos EUA, no mesmo sorteio.",
        ],
        "limites": "O que este resultado não diz",
        "limites_nota": "Os limites estão na ficha. A CVM só guarda a última versão de cada ITR: quem corrigiu o "
        "trimestre entregando o próprio ITR de novo não aparece aqui. São poucos acontecimentos, e só um efeito grande "
        "apareceria. Os exercícios de 2018 a 2022 já tinham sido usados com outros desfechos: nada aqui é confirmação. "
        "Companhias abertas brasileiras não financeiras; não vale automaticamente para os EUA.",
        "execucao": "Execução",
    },
    "en": {
        "titulo": "Result of BR-EXP-006: the conduct and the index, measured together, with 10% of alerts per fiscal "
        "year",
        "titulo_sozinha": "Result of BR-EXP-006: the company's conduct before the cutoff, with 10% of alerts per "
        "fiscal year",
        "aviso": "**Exploratory, not registered.** Generated from `docs/laboratorio/brasil/resultados/{id}-v{v}.json` "
        "([card {id}, version {v}](../{id}-v{v}.md), approved by Roberto on 2026-12-25). The question: with 10% of the "
        "company-years in alert in each fiscal year, does the company's conduct up to the cutoff{ou_o_indice} "
        "find the quarters restated downward better than the naive rule and than the restatement "
        "history? A downward quarter is one that the next year's ITR shows with a smaller net income or equity. "
        "{motivos} Everything within the product seal (versions delivered by 2024-12-31). Correcting a number does not "
        "prove an irregularity, and an alert is not an accusation. The result does not change v1, v2, study 2, the "
        "signal policy or the product.",
        "ou_o_indice": " or the learned-weights index",
        "com_motivos": "A correction only for a new accounting standard or policy does not count "
        "([rule](../../../reasons-rule.md)).",
        "sem_2012": "The reading of the reasons did not reach the 80% ([rule](../../../reasons-rule.md)): it is not "
        "used, and fiscal year 2012 leaves the choice entirely.",
        "resposta": "The answer",
        "juntas": "Both passed, and they are not joined: by the rule written beforehand, the agent only reports, and "
        "Roberto decides.",
        "sozinha": "The learned-weights index did not pass the gate of [BR-EXP-008](BR-EXP-008-v1.md) and was not "
        "measured here. The conduct was measured alone, with the cuts of the card's version 1.",
        "cortes": "As there are two measurements in the same run, the cut is harder for each one.",
        "gasto": "After this measurement, the quarter restated downward of 2018 to 2022 is spent: no other signal is "
        "measured against it.",
        "da_conduta": "The conditions of the conduct: {nome}",
        "do_indice": "The conditions of the index: {nome}",
        "escolha": "The choice of the conduct, in 2011 to 2016",
        "escolha_nota": "The chosen one is the one with the highest precision: “{nome}”. Picking the best of three "
        "favors whoever was lucky in those fiscal years, and so this table is not evidence in its favor.",
        "unica": "The single measurement, in 2018 to 2022",
        "unica_nota": "Only the candidates and the two rules to beat were measured here, once, on the same data. "
        "Whoever restated the year is out of the count, on both sides.",
        "novas": "Only among the companies that had never restated",
        "quem": "Who entered",
        "quem_nota": "The alert is given among all those evaluated in the fiscal year. Without a value, and so never "
        "in alert: {demora} for the delay, {reentregas} for the refiling and {marcas} for the marks together.",
        "quem_indice": "For the index, from 2018 to 2022, they are {indice}: net income, operating cash flow or total "
        "assets are missing.",
        "ja_republicaram": "Had already restated",
        "empate": "In a tie of the refiling and of the marks together, the longest delay comes first and then the "
        "highest leverage.",
        "conferencias": "Checks before measuring",
        "conferencias_lista": [
            "The inputs have the card's SHA-256.",
            "Those evaluated are those of study 1.",
            "The events, before and after the reasons rule, and the marks up to the cutoff are those of the public "
            "counts (`docs/acontecimentos_numeros.json`).",
            "The frozen index has the SHA-256 of BR-EXP-008's result.",
            "The deciles and the error of condition (1) are those of the US confirmation's functions, in the same draw."
            "",
        ],
        "limites": "What this result does not say",
        "limites_nota": "The limits are in the card. The CVM keeps only the last version of each ITR: whoever "
        "corrected the quarter by filing the ITR itself again does not appear here. There are few events, and only a "
        "large effect would show. Fiscal years 2018 to 2022 had already been used with other outcomes: nothing here is "
        "confirmation. Brazilian non-financial listed companies; it does not automatically hold for the US.",
        "execucao": "Run",
    },
}


def resposta(res: Mapping[str, Any], p: mt.Palavras, lang: str) -> list[str]:
    """Um parágrafo por candidata, com a leitura dela, e o que se faz com as duas."""
    r, feitas = ROTULOS[lang], res["candidatas"]
    linhas: list[str] = []
    for k, c in feitas.items():
        quem, ele = QUEM[lang][k]
        linhas += [LEITURAS[lang][c["leitura"]].format(quem=quem, ele=ele, nome=p.regras[c["candidata"]]), ""]
    if len(feitas) == 1:
        linhas += [r["sozinha"], ""]
    elif all(c["leitura"] != "nenhuma" for c in feitas.values()):
        linhas += [r["juntas"], ""]
    return [*linhas, r["gasto"], ""]


def documento(res: Mapping[str, Any], lang: str) -> str:
    r, u, feitas = ROTULOS[lang], res["universo"], res["candidatas"]
    p = PALAVRAS[lang]
    p = replace(p, regras={**p.regras, "indice": INDICE[lang][res["indice"]["versao"]]})
    nome = p.regras[res["escolha"]["escolhida"]]
    quem = {"id": res["id"], "v": res["versao_da_ficha"]}
    motivos = r["sem_2012" if res["sem_2012"] else "com_motivos"]
    titulo_geral, ou_o_indice = (r["titulo"], r["ou_o_indice"]) if len(feitas) == 2 else (r["titulo_sozinha"], "")
    condicoes: list[str] = []
    for k, c in feitas.items():
        titulo = r["da_conduta" if k == "conduta" else "do_indice"].format(nome=p.regras[c["candidata"]])
        condicoes += [f"## {titulo}", "", *mt.condicoes(c, p, lang), ""]
    primeira, *outras = feitas.values()
    juntas = [*(c["medida"]["medidas"]["celulas"][0] for c in (primeira, *outras)),
              *primeira["medida"]["medidas"]["celulas"][1:]]  # fmt: skip
    novas: list[str] = []
    for c in feitas.values():
        antes = f"“{p.regras[c['candidata']]}”: " if outras else ""
        novas += [antes + mt.novas(c, lang), ""]
    sem_valor = {c: _i(n, lang) for c, n in u["sem_valor"].items()}
    linhas = [
        f"# {titulo_geral}", "",
        "> " + r["aviso"].format(**quem, motivos=motivos, ou_o_indice=ou_o_indice), "",
        f"## {r['resposta']}", "",
        *resposta(res, p, lang),
        *condicoes,
        *([r["cortes"], ""] if outras else []),
        mt.nota_das_condicoes(primeira, res["execucao"], p, lang), "",
        f"## {r['escolha']}", "",
        r["escolha_nota"].format(nome=nome), "",
        *mt.regras(res["escolha"]["medidas"]["celulas"], p, lang), "",
        f"## {r['unica']}", "",
        r["unica_nota"], "",
        *mt.regras(juntas, p, lang), "",
        f"## {r['novas']}", "",
        *novas,
        f"## {r['quem']}", "",
        " ".join([r["quem_nota"].format(**sem_valor), *([r["quem_indice"].format(**sem_valor)] if outras else []),
                  r["empate"]]), "",
        *mt.quem_entrou(u["por_exercicio"], lang, r["ja_republicaram"]), "",
        f"## {r['conferencias']}", "",
        *(f"- {c}" for c in r["conferencias_lista"]), "",
        f"## {r['limites']}", "",
        r["limites_nota"], "",
        f"## {r['execucao']}", "",
        mt.execucao(res["execucao"], lang), "",
    ]  # fmt: skip
    return "\n".join(linhas)
