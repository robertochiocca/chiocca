"""Os textos do documento gerado do BR-EXP-009 (PT e EN), escritos antes de rodar para cada resultado possível da
porta."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from chiocca.laboratorio.brasil import indice_de_pesos as ip
from chiocca.laboratorio.brasil import indice_v2 as v2
from chiocca.laboratorio.brasil import medida_unica_textos as mt
from chiocca.laboratorio.brasil.br_exp_001_textos import _cabecalho, _i, _linha, _num, _pct, _pp

CONDICOES = ("mais_que_a_versao_1", "mais_que_a_regra_boba", "mais_que_o_sorteio")

NOMES: dict[str, dict[str, str]] = {
    "pt": {
        v2.VERSAO_1: "versão 1", v2.BOBA: "regra boba (a maior alavancagem)", v2.SETOR: "(a) comparada com o setor",
        v2.COM_ALAVANCAGEM: "(b) com a alavancagem na soma", v2.FILA: "(c) pela posição na fila",
        v2.AS_TRES: "as três juntas",
    },
    "en": {
        v2.VERSAO_1: "version 1", v2.BOBA: "naive rule (the highest leverage)", v2.SETOR: "(a) compared with the "
        "sector",
        v2.COM_ALAVANCAGEM: "(b) with leverage in the sum", v2.FILA: "(c) by the place in the queue",
        v2.AS_TRES: "the three together",
    },
}  # fmt: skip

ROTULOS: dict[str, dict[str, Any]] = {
    "pt": {
        "titulo": "Resultado do BR-EXP-009: o índice de pesos iguais, versão 2 (só escolhe, não prova)",
        "aviso": "**Exploratório, não registrado.** Gerado de `docs/laboratorio/brasil/resultados/{id}-v{v}.json` "
        "([ficha {id}, versão {v}](../{id}-v{v}.md), aprovada por Roberto em 27/12/2026, com dois acréscimos). A "
        "pergunta: três mudanças, cada uma sozinha e as três juntas, fazem o índice de pesos iguais achar mais "
        "correções? No Brasil, o acontecimento é a correção para menos do ano ou de um trimestre; nos EUA, é o "
        "desfecho do estudo americano. Exercícios de 2010 a 2016 no Brasil e de 2011 a 2016 nos EUA; nenhum "
        "exercício de 2017 em diante foi lido com o acontecimento. Corrigir um número não prova irregularidade, e "
        "um alerta não é acusação. O resultado não muda o v1, o v2, o estudo 2, a confirmação dos EUA, a política "
        "de sinais nem o produto.",
        "resposta": "A resposta",
        "passa": "**A escolhida passou pela porta.** A escolhida é a variante “{nome}”, com {media} vezes o sorteio "
        "na média dos dois países. No Brasil e nos EUA, ela acertou mais que a versão 1, mais que a regra boba e "
        "mais que o sorteio. A fórmula foi congelada, e nada foi medido depois. Isto não prova que ela funcione: os "
        "exercícios são os mesmos em que a versão 1 foi escolhida, e a melhor de quatro parece melhor do que é.",
        "nao_passa": "**A escolhida não passou pela porta, e a versão 2 para aqui.** A escolhida é a variante "
        "“{nome}”, com {media} vezes o sorteio na média dos dois países. {falhas} Pela regra escrita antes, nenhuma "
        "outra variante entra no lugar dela.",
        "falha": "{onde}, ela não acertou {o_que}.", "nem": " nem ",
        "onde": {ip.PAISES[0]: "No Brasil", ip.PAISES[1]: "Nos EUA"},
        "o_que": dict(zip(CONDICOES, ("mais que a versão 1", "mais que a regra boba", "mais que o sorteio"),
                          strict=True)),
        "listas": "As quatro variantes nos dois países",
        "listas_nota": "Em cada exercício, 10% das avaliadas ficam na lista. Os acertos são as empresa-anos da "
        "lista com o acontecimento, entre as que deixam vê-lo. “Um sorteio acertaria” é a conta exata para uma "
        "lista do mesmo tamanho em cada exercício. A última coluna é a precisão menos a da versão 1, com o "
        "intervalo de 95% de {r} reamostragens de companhias (semente {s}); ela é só descrição e não entra na "
        "escolha nem na porta.",
        "listas_colunas": ["Lista", "Acertos", "Na lista", "Precisão", "Um sorteio acertaria", "Vezes o sorteio",
                           "Precisão menos a da versão 1"],
        "ate": "{d} ({a} a {b})",
        "paises": {ip.PAISES[0]: "Brasil", ip.PAISES[1]: "EUA"},
        "escolha": "A escolha",
        "escolha_nota": "Vale a maior média de vezes o sorteio nos dois países. No empate, a que muda menos coisas e, "
        "depois, a ordem (a), (b), (c).",
        "escolha_colunas": ["Variante", "Brasil", "EUA", "Média"],
        "porta": "A porta",
        "porta_nota": "A escolhida só segue com sim nas seis respostas. Ela acertou…",
        "porta_colunas": ["País", "mais que a versão 1?", "mais que a regra boba?", "mais que o sorteio?"],
        "sim": "sim", "nao": "não",
        "mudancas": "O que muda em cada variante",
        "mudancas_lista": [
            "**(a) O setor.** De cada ingrediente sai a mediana das avaliadas do mesmo setor e exercício, e só "
            "depois o negativo vira zero. Com menos de {k} companhias com o ingrediente no grupo, ou sem setor, a "
            "comparação é com todas as avaliadas do exercício no país.",
            "**(b) A alavancagem.** Ela entra na soma como um sétimo item, com o peso de um ingrediente.",
            "**(c) A posição na fila.** No lugar do valor de cada ingrediente entra a posição dele entre as "
            "avaliadas do exercício no país, de 0 a 1.",
            "**As três juntas.** Primeiro o setor, depois a posição na fila; a alavancagem entra pela posição dela.",
        ],
        "quem": "Quem entrou",
        "quem_colunas": ["País", "Exercícios", "Avaliadas", "Companhias", "Dá para ver o acontecimento",
                         "Com o acontecimento", "Sem nota", "Sem setor"],
        "a": "{a} a {b}",
        "ano_colunas": ["País", "Exercício", "Avaliadas", "Em cada lista", "Dá para ver o acontecimento"],
        "conferencias": "Conferências antes de medir",
        "conferencias_lista": [
            "As entradas têm os SHA-256 da ficha, e o índice congelado tem o do resultado do BR-EXP-008.",
            "As avaliadas do Brasil e a alavancagem delas, refeita das contas lidas, são as do estudo 1.",
            "Os acontecimentos do Brasil são os das contagens públicas, e as contagens dos EUA são as já publicadas em "
            "cada exercício.",
            "Os ingredientes são os da conferência do BR-EXP-008, e o percentil 99 e o desvio-padrão, refeitos, são os "
            "congelados.",
            "No Brasil, a versão 1 e a regra boba acertaram o que o BR-EXP-008 publicou.",
        ],
        "formula": "A fórmula",
        "formula_sim": "A fórmula da escolhida está em `{arquivo}`, SHA-256 `{sha}`.",
        "formula_nao": "Nenhuma fórmula foi congelada, porque a escolhida não passou.",
        "limites": "O que este resultado não diz",
        "limites_nota": "Os limites estão na ficha. A escolha não é prova: os exercícios são os mesmos em que a "
        "versão 1 foi escolhida. O acontecimento não é o mesmo nos dois países, e a média trata os dois como "
        "iguais. No Brasil os acontecimentos são poucos, e alguns acertos a mais ou a menos trocariam a escolhida. "
        "Companhias não financeiras.",
        "execucao": "Execução",
    },
    "en": {
        "titulo": "Result of BR-EXP-009: the equal-weights index, version 2 (it only chooses, it proves nothing)",
        "aviso": "**Exploratory, not registered.** Generated from "
        "`docs/laboratorio/brasil/resultados/{id}-v{v}.json` ([card {id}, version {v}](../{id}-v{v}.md), approved "
        "by Roberto on 2026-12-27, with two additions). The question: do three changes, each one alone and the "
        "three together, make the equal-weights index find more corrections? In Brazil, the event is the downward "
        "correction of the year or of a quarter; in the US, it is the outcome of the US study. Fiscal years 2010 to "
        "2016 in Brazil and 2011 to 2016 in the US; no fiscal year from 2017 on was read with the event. Correcting "
        "a number does not prove an irregularity, and an alert is not an accusation. The result does not change v1, "
        "v2, study 2, the US confirmation, the signal policy or the product.",
        "resposta": "The answer",
        "passa": "**The chosen one passed the gate.** The chosen one is the variant “{nome}”, with {media} times "
        "the draw on the average of the two countries. In Brazil and in the US, it hit more than version 1, more "
        "than the naive rule and more than the draw. The formula was frozen, and nothing was measured afterwards. "
        "This does not prove that it works: the fiscal years are the same in which version 1 was chosen, and the "
        "best of four looks better than it is.",
        "nao_passa": "**The chosen one did not pass the gate, and version 2 stops here.** The chosen one is the "
        "variant “{nome}”, with {media} times the draw on the average of the two countries. {falhas} By the rule "
        "written beforehand, no other variant takes its place.",
        "falha": "{onde}, it did not hit {o_que}.", "nem": " nor ",
        "onde": {ip.PAISES[0]: "In Brazil", ip.PAISES[1]: "In the US"},
        "o_que": dict(zip(CONDICOES, ("more than version 1", "more than the naive rule", "more than the draw"),
                          strict=True)),
        "listas": "The four variants in the two countries",
        "listas_nota": "In each fiscal year, 10% of those evaluated are in the list. The hits are the company-years "
        "of the list with the event, among those in which it can be seen. “A draw would hit” is the exact figure "
        "for a list of the same size in each fiscal year. The last column is the precision minus that of version 1, "
        "with the 95% interval of {r} company resamples (seed {s}); it is only a description and enters neither the "
        "choice nor the gate.",
        "listas_colunas": ["List", "Hits", "In the list", "Precision", "A draw would hit", "Times the draw",
                           "Precision minus that of version 1"],
        "ate": "{d} ({a} to {b})",
        "paises": {ip.PAISES[0]: "Brazil", ip.PAISES[1]: "US"},
        "escolha": "The choice",
        "escolha_nota": "The highest average of times the draw in the two countries wins. In a tie, the one that "
        "changes fewer things and, then, the order (a), (b), (c).",
        "escolha_colunas": ["Variant", "Brazil", "US", "Average"],
        "porta": "The gate",
        "porta_nota": "The chosen one goes on only with yes in the six answers. It hit…",
        "porta_colunas": ["Country", "more than version 1?", "more than the naive rule?", "more than the draw?"],
        "sim": "yes", "nao": "no",
        "mudancas": "What changes in each variant",
        "mudancas_lista": [
            "**(a) The sector.** The median of those evaluated in the same sector and fiscal year is taken out of "
            "each ingredient, and only then does the negative become zero. With fewer than {k} companies with the "
            "ingredient in the group, or without a sector, the comparison is with all those evaluated in the fiscal "
            "year in the country.",
            "**(b) Leverage.** It enters the sum as a seventh item, with the weight of one ingredient.",
            "**(c) The place in the queue.** The value of each ingredient gives way to its place among those evaluated "
            "in the fiscal year in the country, from 0 to 1.",
            "**The three together.** First the sector, then the place in the queue; leverage enters by its own place.",
        ],
        "quem": "Who entered",
        "quem_colunas": ["Country", "Fiscal years", "Evaluated", "Companies", "The event can be seen", "With the event",
                         "Without a score", "Without a sector"],
        "a": "{a} to {b}",
        "ano_colunas": ["Country", "Fiscal year", "Evaluated", "In each list", "The event can be seen"],
        "conferencias": "Checks before measuring",
        "conferencias_lista": [
            "The inputs have the card's SHA-256, and the frozen index has that of the BR-EXP-008 result.",
            "Those evaluated in Brazil and their leverage, redone from the accounts read, are those of study 1.",
            "The events of Brazil are those of the public counts, and the US counts are those already published in "
            "each fiscal year.",
            "The ingredients are those of the BR-EXP-008 check, and percentile 99 and the standard deviation, redone, "
            "are the frozen ones.",
            "In Brazil, version 1 and the naive rule hit what BR-EXP-008 published.",
        ],
        "formula": "The formula",
        "formula_sim": "The formula of the chosen one is in `{arquivo}`, SHA-256 `{sha}`.",
        "formula_nao": "No formula was frozen, because the chosen one did not pass.",
        "limites": "What this result does not say",
        "limites_nota": "The limits are in the card. The choice is no proof: the fiscal years are the same in which "
        "version 1 was chosen. The event is not the same in the two countries, and the average treats them as "
        "equal. In Brazil the events are few, and some hits more or less would change the chosen one. Non-financial "
        "companies.",
        "execucao": "Run",
    },
}  # fmt: skip


def _tabela(titulos: Sequence[str], linhas: Sequence[Sequence[Any]]) -> list[str]:
    return [*_cabecalho(titulos), *(_linha(x) for x in linhas)]


def a_resposta(res: Mapping[str, Any], lang: str) -> str:
    r, porta, escolhida = ROTULOS[lang], res["porta"], res["escolha"]["escolhida"]
    quem = {"nome": NOMES[lang][escolhida],
            "media": _num(res["escolha"]["media_de_vezes_o_sorteio"][escolhida], lang, 2)}  # fmt: skip
    if porta["passa"]:
        return str(r["passa"].format(**quem))
    falhas = []
    for p in ip.PAISES:
        if nao := [r["o_que"][c] for c in CONDICOES if not porta[p][c]]:
            falhas.append(r["falha"].format(onde=r["onde"][p], o_que=r["nem"].join(nao)))
    return str(r["nao_passa"].format(**quem, falhas=" ".join(falhas)))


def tabela_do_pais(d: Mapping[str, Any], lang: str) -> list[str]:
    r = ROTULOS[lang]
    linhas = []
    for c in d["medidas"]["celulas"]:
        dif = "—"
        if c.get("dif_da_versao_1") is not None:
            dif = r["ate"].format(
                d=_pp(c["dif_da_versao_1"], lang), a=_pp(c["dif_de"], lang), b=_pp(c["dif_ate"], lang)
            )
        linhas.append([NOMES[lang][c["regra"]], _i(c["acertos"], lang), _i(c["em_alerta"], lang),
                       _pct(c["precisao"], lang), _num(c["sorteio_acertaria"], lang, 1),
                       _num(c["vezes_o_sorteio"], lang, 2), dif])  # fmt: skip
    return _tabela(r["listas_colunas"], linhas)


def tabela_da_escolha(res: Mapping[str, Any], lang: str) -> list[str]:
    por = {p: {c["regra"]: c for c in res["paises"][p]["medidas"]["celulas"]} for p in ip.PAISES}
    medias = res["escolha"]["media_de_vezes_o_sorteio"]
    linhas = [
        [NOMES[lang][v], *(_num(por[p][v]["vezes_o_sorteio"], lang, 2) for p in ip.PAISES), _num(medias[v], lang, 2)]
        for v in v2.VARIANTES
    ]
    return _tabela(ROTULOS[lang]["escolha_colunas"], linhas)


def documento(res: Mapping[str, Any], lang: str) -> str:
    r, x, formula = ROTULOS[lang], res["execucao"], res["formula_congelada"]
    quem = {"id": res["id"], "v": res["versao_da_ficha"]}
    porta = [[r["paises"][p], *(r["sim" if res["porta"][p][c] else "nao"] for c in CONDICOES)] for p in ip.PAISES]
    entrou = [
        [r["paises"][p], r["a"].format(a=d["exercicios"][0], b=d["exercicios"][1]),
         *(_i(d[k], lang) for k in ("empresa_anos", "companhias", "com_a_medida", "acontecimentos", "sem_nota",
                                    "sem_setor"))]
        for p, d in res["paises"].items()
    ]  # fmt: skip
    por_ano = [
        [r["paises"][p], a["exercicio"], *(_i(a[k], lang) for k in ("avaliadas", "orcamento", "com_a_medida"))]
        for p, d in res["paises"].items()
        for a in d["por_exercicio"]
    ]
    da_formula = r["formula_nao"]
    if formula:
        da_formula = r["formula_sim"].format(arquivo=formula["arquivo"], sha=formula["sha256"])
    tabelas: list[str] = []
    for p, d in res["paises"].items():
        tabelas += [f"### {r['paises'][p]}", "", *tabela_do_pais(d, lang), ""]
    linhas = [
        f"# {r['titulo']}", "",
        "> " + r["aviso"].format(**quem), "",
        f"## {r['resposta']}", "",
        a_resposta(res, lang), "",
        f"## {r['listas']}", "",
        r["listas_nota"].format(r=_i(x["reamostragens"], lang), s=x["semente"]), "",
        *tabelas,
        mt.ROTULOS[lang]["mascara"], "",
        f"## {r['escolha']}", "",
        r["escolha_nota"], "",
        *tabela_da_escolha(res, lang), "",
        f"## {r['porta']}", "",
        r["porta_nota"], "",
        *_tabela(r["porta_colunas"], porta), "",
        f"## {r['mudancas']}", "",
        *(f"- {m.format(k=v2.MINIMO_DO_GRUPO)}" for m in r["mudancas_lista"]), "",
        f"## {r['quem']}", "",
        *_tabela(r["quem_colunas"], entrou), "",
        *_tabela(r["ano_colunas"], por_ano), "",
        f"## {r['conferencias']}", "",
        *(f"- {c}" for c in r["conferencias_lista"]), "",
        f"## {r['formula']}", "",
        da_formula, "",
        f"## {r['limites']}", "",
        r["limites_nota"], "",
        f"## {r['execucao']}", "",
        mt.execucao(x, lang), "",
    ]  # fmt: skip
    return "\n".join(linhas)
