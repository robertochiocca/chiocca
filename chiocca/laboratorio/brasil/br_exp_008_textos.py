"""Os textos do documento gerado do BR-EXP-008 (PT e EN), escritos antes de rodar para cada resultado possível da
porta. O nome é "índice de pesos aprendidos" (decisão de Roberto de 25/12/2026, item 3)."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from chiocca.laboratorio.brasil import indice_de_pesos as ip
from chiocca.laboratorio.brasil import medida_unica_textos as mt
from chiocca.laboratorio.brasil.br_exp_001_textos import _cabecalho, _i, _linha, _num

NOMES: dict[str, dict[str, str]] = {
    "pt": {
        ip.JUROS: "juros acima do CDI", ip.FORNECEDORES: "fornecedores que crescem mais que o custo",
        ip.RECEBIVEIS: "contas a receber que crescem mais que a receita",
        ip.ESTOQUES: "estoques que crescem mais que o custo, sem os fornecedores",
        ip.RESTO: "resto do lucro que não virou caixa", ip.CAIXA: "caixa que não rende",
        ip.SETIMO: "o menor valor entre caixa e dívida",
    },
    "en": {
        ip.JUROS: "interest above the CDI rate", ip.FORNECEDORES: "payables that grow more than cost",
        ip.RECEBIVEIS: "receivables that grow more than revenue",
        ip.ESTOQUES: "inventories that grow more than cost, without the payables",
        ip.RESTO: "the rest of the income that did not become cash", ip.CAIXA: "cash that does not earn",
        ip.SETIMO: "the smaller of cash and debt",
    },
}  # fmt: skip

PALAVRAS = {
    "pt": mt.Palavras(
        regras={ip.APRENDIDA: "índice, com os pesos aprendidos", ip.SIMPLES: "índice, com pesos iguais",
                "regra_boba": "regra boba",
                "aprendida_com_o_setimo": "índice, com os pesos aprendidos e o sétimo item"},
        ligada="", historico="", em_alerta="Correções em alerta", do_periodo="Das correções do período",
        acontecimentos="os casos de correção para menos", sem="sem correção", com="com correção", nunca="",
    ),
    "en": mt.Palavras(
        regras={ip.APRENDIDA: "index, with the learned weights", ip.SIMPLES: "index, with equal weights",
                "regra_boba": "naive rule",
                "aprendida_com_o_setimo": "index, with the learned weights and a seventh item"},
        ligada="", historico="", em_alerta="Corrections in alert", do_periodo="Of the period's corrections",
        acontecimentos="the cases of downward correction", sem="without a correction", com="with a correction",
        nunca="",
    ),
}  # fmt: skip

SEGUE = {
    "pt": {ip.APRENDIDA: "a dos pesos aprendidos", ip.SIMPLES: "a dos pesos iguais"},
    "en": {ip.APRENDIDA: "the one with the learned weights", ip.SIMPLES: "the one with equal weights"},
}

PORTA: dict[str, dict[str, str]] = {
    "pt": {
        "passa": "**O índice passou pela porta.** A versão que segue é {segue}. No Brasil, em companhias que não "
        "entraram no aprendizado dos pesos que as julgaram, ela acertou mais que o sorteio e mais que a regra boba. "
        "Pela regra escrita antes, ela vai para a medida única do BR-EXP-006, já congelada. Isso ainda não é um teste: "
        "os exercícios são os mesmos do aprendizado.",
        "os_dois": "**O índice não passou pela porta e para aqui.** A melhor das duas versões é {segue}. No Brasil, em "
        "companhias que não entraram no aprendizado dos pesos que as julgaram, ela não acertou mais que o sorteio nem "
        "mais que a regra boba. Pela regra escrita antes, o índice não vai para a medida única do BR-EXP-006.",
        "sorteio": "**O índice não passou pela porta e para aqui.** A melhor das duas versões é {segue}. No Brasil, em "
        "companhias que não entraram no aprendizado dos pesos que as julgaram, ela acertou mais que a regra boba, mas "
        "não mais que o sorteio. Pela regra escrita antes, o índice não vai para a medida única do BR-EXP-006.",
        "regra_boba": "**O índice não passou pela porta e para aqui.** A melhor das duas versões é {segue}. No Brasil, "
        "em companhias que não entraram no aprendizado dos pesos que as julgaram, ela acertou mais que o sorteio, mas "
        "não mais que a regra boba. Pela regra escrita antes, o índice não vai para a medida única do BR-EXP-006.",
    },
    "en": {
        "passa": "**The index passed the gate.** The version that goes on is {segue}. In Brazil, in companies that did "
        "not enter the learning of the weights that judged them, it hit more than a draw and more than the naive rule. "
        "By the rule written beforehand, it goes to the single measurement of BR-EXP-006, already frozen. This is not "
        "a test yet: the fiscal years are the same as those of the learning.",
        "os_dois": "**The index did not pass the gate and stops here.** The better of the two versions is {segue}. In "
        "Brazil, in companies that did not enter the learning of the weights that judged them, it hit neither more "
        "than a draw nor more than the naive rule. By the rule written beforehand, the index does not go to the single "
        "measurement of BR-EXP-006.",
        "sorteio": "**The index did not pass the gate and stops here.** The better of the two versions is {segue}. In "
        "Brazil, in companies that did not enter the learning of the weights that judged them, it hit more than the "
        "naive rule, but not more than a draw. By the rule written beforehand, the index does not go to the single "
        "measurement of BR-EXP-006.",
        "regra_boba": "**The index did not pass the gate and stops here.** The better of the two versions is {segue}. "
        "In Brazil, in companies that did not enter the learning of the weights that judged them, it hit more than a "
        "draw, but not more than the naive rule. By the rule written beforehand, the index does not go to the single "
        "measurement of BR-EXP-006.",
    },
}

ROTULOS: dict[str, dict[str, Any]] = {
    "pt": {
        "titulo": "Resultado do BR-EXP-008: o índice de pesos aprendidos (só aprende, não mede)",
        "aviso": "**Exploratório, não registrado.** Gerado de `docs/laboratorio/brasil/resultados/{id}-v{v}.json` "
        "([ficha {id}, versão {v}](../{id}-v{v}.md), aprovada por Roberto em 25/12/2026). A pergunta: uma soma de seis "
        "ingredientes do balanço, com pesos aprendidos no Brasil e nos EUA, acha as correções para menos melhor que o "
        "sorteio e que a regra boba, em companhias que não entraram no aprendizado? A correção para menos é a queda do "
        "patrimônio ou do lucro na DFP seguinte, ou no mesmo trimestre do ano seguinte. {motivos} Exercícios de 2010 a "
        "2016 no Brasil e de 2011 a 2016 nos EUA; nenhum exercício de 2017 em diante foi lido com o acontecimento. "
        "Corrigir um número não prova irregularidade, e um alerta não é acusação. O resultado não muda o v1, o v2, o "
        "estudo 2, a confirmação dos EUA, a política de sinais nem o produto.",
        "com_motivos": "A correção só por norma ou política contábil nova não conta "
        "([regra](../../../regra-dos-motivos.md)).",
        "sem_2012": "A leitura dos motivos não alcançou os 80% ([regra](../../../regra-dos-motivos.md)): ela não é "
        "usada, e o exercício de 2012 sai inteiro.",
        "resposta": "A resposta",
        "fora": "A comparação, em companhias fora do aprendizado",
        "fora_nota": "As companhias do Brasil foram divididas em 5 partes. Cada parte foi julgada pelos pesos "
        "aprendidos com as outras 4 e com os EUA. Em cada exercício, 10% das avaliadas ficam em alerta. Os pesos "
        "iguais e a regra boba (a maior alavancagem) não aprendem nada.",
        "pesos": "Os seis pesos",
        "pesos_nota": "O peso diz quanto a nota sobe quando o ingrediente sobe um desvio-padrão; nenhum pode ser "
        "negativo. A coluna das dobras mostra o menor e o maior peso nas 5 partes. O percentil 99 e o desvio-padrão "
        "são do Brasil, em parte do ativo médio. O peso do caixa que não rende sai só do Brasil.",
        "pesos_colunas": ["Ingrediente", "Peso aprendido", "Nas 5 dobras", "Percentil 99", "Desvio-padrão",
                          "Acima de zero", "Zero por falta de conta"],
        "a": "{a} a {b}",
        "penalidade": "A penalidade",
        "penalidade_nota": "A penalidade segura o tamanho dos pesos. A escolhida é a de menor perda fora da dobra, "
        "nos dois países juntos: {lam}. A perda mede o erro das chances que o modelo dá; menor é melhor.",
        "penalidade_colunas": ["Penalidade (λ)", "Perda média fora da dobra"],
        "setimo": "Um sétimo item, só como descrição",
        "setimo_nota": "O item é o menor valor entre caixa e dívida, em parte do ativo médio. Com ele, a perda fora da "
        "dobra vai de {sem} para {com}, e o peso dele é {peso}. Ele não vai para a medida.",
        "quem": "Quem entrou",
        "quem_colunas": ["País", "Exercícios", "Avaliadas", "Companhias", "Com a medida", "No aprendizado",
                         "Com correção", "Peso de cada uma"],
        "brasil": "Brasil", "eua": "EUA",
        "quem_nota": "Os dois países têm o mesmo peso total. Fica fora do aprendizado quem não deixa ver o "
        "acontecimento, não tem lucro, caixa operacional ou ativo, ou não tem alavancagem. Nos EUA, o acontecimento é "
        "o desfecho do estudo americano.",
        "ano_colunas": ["Exercício no Brasil", "Avaliadas", "Alertas de cada regra", "Com a medida"],
        "conferencias": "Conferências antes de aprender",
        "conferencias_lista": [
            "As entradas têm os SHA-256 da ficha.",
            "As avaliadas e a alavancagem delas, refeita das contas lidas, são as do estudo 1.",
            "Os acontecimentos do Brasil são os das contagens públicas (`docs/acontecimentos_numeros.json`).",
            "As empresa-anos dos EUA, as com o desfecho e as que têm o R2a são as já publicadas em cada exercício.",
            "Os ingredientes são os da conferência gravada antes da ficha "
            "(`docs/laboratorio/brasil/conferencias/{id}-v{v}.json`).",
        ],
        "congelado": "O índice congelado",
        "congelado_nota": "Os pesos e as constantes estão em `{arquivo}`, SHA-256 `{sha}`.",
        "limites": "O que este resultado não diz",
        "limites_nota": "Os limites estão na ficha. A comparação usa os mesmos exercícios do aprendizado: passar pela "
        "porta não é prova de que o índice funcione, e a única medida dele, se houver, é a do BR-EXP-006. Escolher a "
        "melhor de duas versões favorece quem teve sorte. O desfecho dos EUA não é o do Brasil. Companhias não "
        "financeiras.",
        "execucao": "Execução",
    },
    "en": {
        "titulo": "Result of BR-EXP-008: the learned-weights index (it only learns, it does not measure)",
        "aviso": "**Exploratory, not registered.** Generated from `docs/laboratorio/brasil/resultados/{id}-v{v}.json` "
        "([card {id}, version {v}](../{id}-v{v}.md), approved by Roberto on 2026-12-25). The question: does a sum of "
        "six balance-sheet ingredients, with weights learned in Brazil and in the US, find the downward corrections "
        "better than a draw and than the naive rule, in companies that did not enter the learning? A downward "
        "correction is the fall in equity or income in the next DFP, or in the same quarter of the next year. "
        "{motivos} Fiscal years 2010 to 2016 in Brazil and 2011 to 2016 in the US; no fiscal year from 2017 on was "
        "read with the event. Correcting a number does not prove an irregularity, and an alert is not an accusation. "
        "The result does not change v1, v2, study 2, the US confirmation, the signal policy or the product.",
        "com_motivos": "A correction only for a new accounting standard or policy does not count "
        "([rule](../../../reasons-rule.md)).",
        "sem_2012": "The reading of the reasons did not reach the 80% ([rule](../../../reasons-rule.md)): it is not "
        "used, and fiscal year 2012 leaves entirely.",
        "resposta": "The answer",
        "fora": "The comparison, in companies outside the learning",
        "fora_nota": "The companies of Brazil were divided into 5 parts. Each part was judged by the weights learned "
        "with the other 4 and with the US. In each fiscal year, 10% of those evaluated are in alert. The equal weights "
        "and the naive rule (the highest leverage) learn nothing.",
        "pesos": "The six weights",
        "pesos_nota": "The weight says how much the score rises when the ingredient rises one standard deviation; none "
        "can be negative. The folds column shows the smallest and the largest weight in the 5 parts. Percentile "
        "99 and the standard deviation are those of Brazil, as a share of average assets. The weight of the "
        "cash that does not earn comes only from Brazil.",
        "pesos_colunas": ["Ingredient", "Learned weight", "In the 5 folds", "Percentile 99", "Standard deviation",
                          "Above zero", "Zero for a missing account"],
        "a": "{a} to {b}",
        "penalidade": "The penalty",
        "penalidade_nota": "The penalty holds back the size of the weights. The chosen one has the smallest loss "
        "outside the fold, in the two countries together: {lam}. The loss measures the error of the chances the model "
        "gives; smaller is better.",
        "penalidade_colunas": ["Penalty (λ)", "Average loss outside the fold"],
        "setimo": "A seventh item, only as a description",
        "setimo_nota": "The item is the smaller of cash and debt, as a share of average assets. With it, the loss "
        "outside the fold goes from {sem} to {com}, and its weight is {peso}. It does not go to the measurement.",
        "quem": "Who entered",
        "quem_colunas": ["Country", "Fiscal years", "Evaluated", "Companies", "With the measure", "In the learning",
                         "With a correction", "Weight of each one"],
        "brasil": "Brazil", "eua": "US",
        "quem_nota": "The two countries have the same total weight. Out of the learning are those in which the event "
        "cannot be seen, those without income, operating cash flow or assets, and those without leverage. In the US, "
        "the event is the outcome of the US study.",
        "ano_colunas": ["Fiscal year in Brazil", "Evaluated", "Alerts of each rule", "With the measure"],
        "conferencias": "Checks before learning",
        "conferencias_lista": [
            "The inputs have the card's SHA-256.",
            "Those evaluated and their leverage, redone from the accounts read, are those of study 1.",
            "The events of Brazil are those of the public counts (`docs/acontecimentos_numeros.json`).",
            "The US company-years, those with the outcome and those with the R2a are those already published in each "
            "fiscal year.",
            "The ingredients are those of the check recorded before the card "
            "(`docs/laboratorio/brasil/conferencias/{id}-v{v}.json`).",
        ],
        "congelado": "The frozen index",
        "congelado_nota": "The weights and the constants are in `{arquivo}`, SHA-256 `{sha}`.",
        "limites": "What this result does not say",
        "limites_nota": "The limits are in the card. The comparison uses the same fiscal years as the learning: "
        "passing the gate is no proof that the index works, and its only measurement, if any, is that of BR-EXP-006. "
        "Picking the better of two versions favors whoever was lucky. The US outcome is not Brazil's. Non-financial "
        "companies.",
        "execucao": "Run",
    },
}  # fmt: skip


def da_porta(porta: Mapping[str, Any]) -> str:
    if porta["passa"]:
        return "passa"
    if porta["acima_da_regra_boba"]:
        return "sorteio"
    return "regra_boba" if porta["acima_do_sorteio"] else "os_dois"


def _tabela(titulos: Sequence[str], linhas: Sequence[Sequence[Any]]) -> list[str]:
    return [*_cabecalho(titulos), *(_linha(x) for x in linhas)]


def pesos(ap: Mapping[str, Any], lang: str) -> list[str]:
    r, c, falta = ROTULOS[lang], ap["constantes"]["brasil"], ap["ingredientes"]["brasil"]["por_ingrediente"]
    linhas = []
    for k in ip.INGREDIENTES:
        nas_dobras = [p[k] for p in ap["pesos_por_dobra"]]
        linhas.append([
            NOMES[lang][k], _num(ap["pesos"][ip.APRENDIDA][k], lang, 3),
            r["a"].format(a=_num(min(nas_dobras), lang, 3), b=_num(max(nas_dobras), lang, 3)),
            _num(c["percentil_99"][k], lang, 3), _num(c["desvio"][k], lang, 3),
            _i(falta[k]["acima_de_zero"], lang), _i(falta[k]["zero_por_falta"], lang),
        ])  # fmt: skip
    return _tabela(r["pesos_colunas"], linhas)


def _lambda(x: float, lang: str) -> str:
    return _num(x, lang, 0 if float(x).is_integer() else (1 if round(x, 1) == x else 2))


def quem_entrou(ap: Mapping[str, Any], lang: str) -> list[str]:
    r = ROTULOS[lang]
    linhas = [
        [r[p], r["a"].format(a=x["exercicios"][0], b=x["exercicios"][1]), _i(x["empresa_anos"], lang),
         _i(x["companhias"], lang), _i(x["com_a_medida"], lang), _i(x["no_aprendizado"], lang),
         mt.ou_traco(x["acontecimentos"], lang), _num(x["peso_de_cada_uma"], lang, 3)]
        for p, x in ap["paises"].items()
    ]  # fmt: skip
    por_ano = [
        [e["exercicio"], *(_i(e[k], lang) for k in ("avaliadas", "orcamento", "com_a_medida"))]
        for e in ap["por_exercicio_no_brasil"]
    ]
    return [*_tabela(r["quem_colunas"], linhas), "", *_tabela(r["ano_colunas"], por_ano), "",
            mt.ROTULOS[lang]["mascara"]]  # fmt: skip


def documento(res: Mapping[str, Any], lang: str) -> str:
    r, p, ap, sete = ROTULOS[lang], PALAVRAS[lang], res["aprendizado"], res["setimo_item"]
    quem, congelado = {"id": res["id"], "v": res["versao_da_ficha"]}, res["indice_congelado"]
    motivos = r["sem_2012" if res["sem_2012"] else "com_motivos"]
    linhas = [
        f"# {r['titulo']}", "",
        "> " + r["aviso"].format(**quem, motivos=motivos), "",
        f"## {r['resposta']}", "",
        PORTA[lang][da_porta(res["porta"])].format(segue=SEGUE[lang][res["porta"]["segue"]]), "",
        f"## {r['fora']}", "",
        r["fora_nota"], "",
        *mt.regras(res["fora_da_dobra"]["medidas"]["celulas"], p, lang), "",
        f"## {r['pesos']}", "",
        r["pesos_nota"], "",
        *pesos(ap, lang), "",
        f"## {r['penalidade']}", "",
        r["penalidade_nota"].format(lam=_lambda(ap["lambda"], lang)), "",
        *_tabela(r["penalidade_colunas"], [[_lambda(v["lambda"], lang), _num(v["perda_media"], lang, 5)]
                                           for v in ap["validacao"]]), "",
        f"## {r['setimo']}", "",
        r["setimo_nota"].format(sem=_num(sete["perda_media_sem"], lang, 5), com=_num(sete["perda_media_com"], lang, 5),
                                peso=_num(sete["pesos"][ip.SETIMO], lang, 3)), "",
        *mt.regras(sete["medidas"]["celulas"], p, lang)[:3], "",
        f"## {r['quem']}", "",
        r["quem_nota"], "",
        *quem_entrou(ap, lang), "",
        f"## {r['conferencias']}", "",
        *(f"- {c.format(**quem)}" for c in r["conferencias_lista"]), "",
        f"## {r['congelado']}", "",
        r["congelado_nota"].format(arquivo=congelado["arquivo"], sha=congelado["sha256"]), "",
        f"## {r['limites']}", "",
        r["limites_nota"], "",
        f"## {r['execucao']}", "",
        mt.execucao(res["execucao"], lang), "",
    ]  # fmt: skip
    return "\n".join(linhas)
