"""Os textos do BR-EXP-009 (PT e EN): os do documento gerado, escritos antes de rodar para cada resultado possível da
porta, e os do relatório curto, escritos depois do resultado."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from chiocca.formato import pct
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


# ---- o relatório curto, escrito depois do resultado ----


def _por_regra(res: Mapping[str, Any]) -> dict[str, dict[str, Mapping[str, Any]]]:
    return {p: {c["regra"]: c for c in res["paises"][p]["medidas"]["celulas"]} for p in ip.PAISES}


def _acertos(por: Mapping[str, Mapping[str, Mapping[str, Any]]], regra: str) -> list[int]:
    return [int(por[p][regra]["acertos"]) for p in ip.PAISES]


def premissas_da_leitura(res: Mapping[str, Any], sim: Mapping[str, Any]) -> list[str]:
    """As afirmações do relatório curto que não são só números; a lista das que não valem no resultado."""
    por, porta, (br, eua) = _por_regra(res), res["porta"], ip.PAISES
    v1, boba, setor, alav, fila, tres = (_acertos(por, r) for r in (
        v2.VERSAO_1, v2.BOBA, v2.SETOR, v2.COM_ALAVANCAGEM, v2.FILA, v2.AS_TRES))  # fmt: skip
    naos = [(p, c) for p in ip.PAISES for c in CONDICOES if not porta[p][c]]
    comum = {p: sim["listas"][p]["em_comum_com_a_versao_1"] for p in ip.PAISES}
    metade = {p: sim["listas"][p]["na_lista"] / 2 for p in ip.PAISES}
    outras = [_acertos(por, r)[0] for r in (v2.VERSAO_1, v2.BOBA, v2.SETOR, v2.COM_ALAVANCAGEM, v2.FILA)]
    provas = {
        "a escolhida é a do setor e só falta acertar mais que a versão 1 no Brasil, onde as duas empatam": (
            res["escolha"]["escolhida"] == v2.SETOR and naos == [(br, CONDICOES[0])] and setor[0] == v1[0]
        ),
        "a escolhida acertou mais que a versão 1 nos EUA": setor[1] > v1[1],
        "a alavancagem na soma acerta o mesmo no Brasil e pouco mais nos EUA": (
            alav[0] == v1[0] and 0 < alav[1] - v1[1] < setor[1] - v1[1]
        ),
        "o setor e a alavancagem mudam pouco a lista, e a fila troca mais da metade dela": (
            all(comum[p][r] > 1.6 * metade[p] for p in ip.PAISES for r in (v2.SETOR, v2.COM_ALAVANCAGEM))
            and all(comum[p][v2.FILA] < metade[p] for p in ip.PAISES)
        ),
        "a posição na fila acerta menos nos dois países, e só nos EUA o intervalo não inclui o zero": (
            fila[0] < v1[0] and fila[1] < v1[1] and por[eua][v2.FILA]["dif_ate"] < 0 < por[br][v2.FILA]["dif_ate"]
        ),
        "nos EUA, a fila e as três juntas acertam menos que a regra boba": max(fila[1], tres[1]) < boba[1],
        "as três juntas têm o maior número do Brasil": tres[0] > max(outras),
        "nada foi congelado": res["formula_congelada"] is None and not porta["passa"],
    }
    return [k for k, vale in provas.items() if not vale]


def relatorio(res: Mapping[str, Any], sim: Mapping[str, Any], lang: str) -> str:
    """O relatório curto, com os números do resultado e os da simulação feita antes."""
    por, x, (br, eua), r = _por_regra(res), res["execucao"], ip.PAISES, RELATORIO[lang]
    medias, listas = res["escolha"]["media_de_vezes_o_sorteio"], sim["listas"][br]
    passa = {f: [li["escolhida_e_passa"] for li in sim["linhas"] if li["fator"] == f] for f in (1.25, 1.5)}
    na_fila = por[eua][v2.FILA]
    siglas = {"v1": v2.VERSAO_1, "boba": v2.BOBA, "setor": v2.SETOR, "alav": v2.COM_ALAVANCAGEM, "fila": v2.FILA,
              "tres": v2.AS_TRES}  # fmt: skip
    n = {
        "id": res["id"], "v": res["versao_da_ficha"], "commit": f"`{x['commit'][:7]}`",
        "br_n": _i(res["paises"][br]["com_a_medida"], lang), "br_e": _i(res["paises"][br]["acontecimentos"], lang),
        "eua_n": _i(res["paises"][eua]["com_a_medida"], lang), "eua_e": _i(res["paises"][eua]["acontecimentos"], lang),
        **{f"{k}_{onde}": _i(por[p][regra]["acertos"], lang)
           for k, regra in siglas.items() for onde, p in (("br", br), ("eua", eua))},
        "media": _num(medias[v2.SETOR], lang, 2),
        "lista": _i(listas["na_lista"], lang),
        "comum_setor": _i(listas["em_comum_com_a_versao_1"][v2.SETOR], lang),
        "comum_alav": _i(listas["em_comum_com_a_versao_1"][v2.COM_ALAVANCAGEM], lang),
        "a_mais": _i(por[eua][v2.COM_ALAVANCAGEM]["acertos"] - por[eua][v2.VERSAO_1]["acertos"], lang),
        "queda": _pp(na_fila["dif_da_versao_1"], lang), "de": _pp(na_fila["dif_de"], lang),
        "ate": _pp(na_fila["dif_ate"], lang),
        **{f"{k}_{ponta}": pct(f(passa[fator]), lang, 1)
           for k, fator in (("um_quarto", 1.25), ("metade", 1.5)) for ponta, f in (("de", min), ("ate", max))},
        "sorte": pct(sim["nenhuma_melhor"]["passa"], lang, 1),
    }  # fmt: skip
    tabela = [
        [NOMES[lang][v], *(celula for p in ip.PAISES for celula in (
            r["em"].format(a=_i(por[p][v]["acertos"], lang), n=_i(por[p][v]["em_alerta"], lang)),
            _num(por[p][v]["vezes_o_sorteio"], lang, 2))), _num(medias[v], lang, 2) if v in medias else "—"]
        for v in (v2.VERSAO_1, v2.BOBA, *v2.VARIANTES)
    ]  # fmt: skip
    return "\n".join([f"# {r['titulo'].format(**n)}", "", "> " + r["aviso"].format(**n), "",
                      *("- " + p.format(**n) for p in r["pontos"]), "",
                      f"## {r['tabela']}", "", *_tabela(r["colunas"], tabela), ""])  # fmt: skip


RELATORIO: dict[str, dict[str, Any]] = {
    "pt": {
        "titulo": "Relatório curto do {id}, versão {v}",
        "aviso": "**exploratório, não registrado.** Gerado por `python -m chiocca.laboratorio.brasil.br_exp_009 "
        "--documentos` a partir do resultado ([`BR-EXP-009-v1.json`](../resultados/BR-EXP-009-v1.json); "
        "[documento](../resultados/BR-EXP-009-v1.md)), pela [ficha](../BR-EXP-009-v1.md) aprovada por Roberto em "
        "27/12/2026. Não muda o v1, o v2, o estudo 2, a confirmação dos EUA, a política de sinais nem o produto. Só "
        "agregados, sem nenhuma lista de companhias. Um alerta não é acusação.",
        "pontos": [
            "**A pergunta:** três mudanças fazem o índice de pesos iguais achar mais correções que a versão 1? As "
            "mudanças são comparar cada ingrediente com o das companhias do mesmo setor, somar a alavancagem à nota e "
            "trocar o valor de cada ingrediente pela posição dele na fila do exercício. Cada uma foi medida sozinha, e "
            "depois as três juntas, em 2010 a 2016 no Brasil e em 2011 a 2016 nos EUA. É uma escolha com dados "
            "antigos, e não uma prova.",
            "**Conferências antes de medir** (execução no commit {commit}): as entradas têm os SHA-256 da ficha; as "
            "avaliadas do Brasil e a alavancagem delas são as do estudo 1; os acontecimentos dos dois países são os já "
            "publicados; os ingredientes e as constantes são os do BR-EXP-008; e, no Brasil, a versão 1 e a regra boba "
            "acertaram o que ele publicou. Dá para ver o acontecimento em {br_n} empresa-anos do Brasil, com {br_e} "
            "correções para menos, e em {eua_n} dos EUA, com {eua_e}.",
            "**A resposta: a escolhida não passou pela porta, e a versão 2 para aqui.** A escolhida é a (a), comparada "
            "com o setor, que teve a maior média dos dois países: {media} vez o sorteio. Nos EUA, ela acertou "
            "{setor_eua}, e a versão 1, {v1_eua}. No Brasil, as duas acertaram {setor_br}, e a porta pedia mais. Pela "
            "regra escrita antes, nenhuma outra variante entra no lugar dela.",
            "**O setor e a alavancagem quase não mudam nada.** Das {lista} empresa-anos da lista do Brasil, "
            "{comum_setor} são as mesmas da versão 1 quando se compara com o setor, e {comum_alav} quando a "
            "alavancagem entra na soma. A hipótese escrita antes dizia que a alavancagem era a que mais ajudaria, e "
            "isso não se confirmou: foram {alav_br} acertos no Brasil, os mesmos, e {alav_eua} nos EUA, {a_mais} a "
            "mais.",
            "**A posição na fila piora o índice.** Ela troca mais da metade da lista e acerta menos: {fila_br} no "
            "Brasil e {fila_eua} nos EUA, abaixo até da regra boba ({boba_eua}). No Brasil, a diferença pode ser só "
            "sorte. Nos EUA, a precisão muda {queda} em relação à versão 1, com intervalo de 95% de {de} a {ate}, que "
            "não inclui o zero.",
            "**As três juntas** tiveram o maior número do Brasil, {tres_br} acertos, mas nos EUA acertaram {tres_eua}, "
            "também abaixo da regra boba. Ficar com elas só no Brasil, depois de ver os números, seria escolher a "
            "sorte.",
            "**Dava para ver um ganho?** Um ganho grande, sim. Na simulação feita antes, uma variante que acertasse "
            "1,25 vez o que a versão 1 acerta seria a escolhida e passaria pela porta em {um_quarto_de} a "
            "{um_quarto_ate} das vezes; com 1,5 vez, em {metade_de} a {metade_ate}. Um ganho menor pode existir e não "
            "ter aparecido. E a porta era fácil: mesmo sem nenhum ganho, ela deixaria passar em {sorte} das vezes.",
            "**O que acontece agora:** nada foi congelado nem medido depois. O índice continua na versão 1, a que já "
            "foi medida uma vez no Brasil e uma vez nos EUA, e a [proposta dos dois braços](../proposta-dos-bracos.md) "
            "não muda. A prova que a ficha previa para a versão 2 não se aplica mais.",
            "**O que isto não diz:** corrigir um número não prova irregularidade. O acontecimento dos EUA não é o do "
            "Brasil, e a média trata os dois como iguais. A versão 1 foi escolhida nestes mesmos exercícios do Brasil, "
            "e isso pode favorecê-la na comparação.",
            "**A execução:** rodou uma vez, sem desvio da ficha. Antes, o programa só tinha sido testado com dados "
            "inventados.",
        ],
        "tabela": "As quatro variantes nos dois países",
        "colunas": ["Lista", "Brasil: acertos", "Brasil: vezes o sorteio", "EUA: acertos", "EUA: vezes o sorteio",
                    "Média dos dois"],
        "em": "{a} em {n}",
    },
    "en": {
        "titulo": "Short report of {id}, version {v}",
        "aviso": "**exploratory, not registered.** Generated by `python -m chiocca.laboratorio.brasil.br_exp_009 "
        "--documentos` from the result "
        "([`BR-EXP-009-v1.json`](../../../../laboratorio/brasil/resultados/BR-EXP-009-v1.json); "
        "[document](../results/BR-EXP-009-v1.md)), under the [card](../BR-EXP-009-v1.md) approved by Roberto on "
        "2026-12-27. It does not change v1, v2, study 2, the US confirmation, the signal policy or the product. Only "
        "aggregates, with no list of companies. An alert is not an accusation.",
        "pontos": [
            "**The question:** do three changes make the equal-weights index find more corrections than version 1? The "
            "changes are comparing each ingredient with that of the companies of the same sector, adding leverage to "
            "the score, and replacing the value of each ingredient with its place in the fiscal year's queue. Each one "
            "was measured alone, and then the three together, in 2010 to 2016 in Brazil and in 2011 to 2016 in the US. "
            "It is a choice with old data, not a proof.",
            "**Checks before measuring** (run at commit {commit}): the inputs have the card's SHA-256; those evaluated "
            "in Brazil and their leverage are those of study 1; the events of the two countries are the ones already "
            "published; the ingredients and the constants are those of BR-EXP-008; and, in Brazil, version 1 and the "
            "naive rule hit what it published. The event can be seen in {br_n} company-years of Brazil, with {br_e} "
            "downward corrections, and in {eua_n} of the US, with {eua_e}.",
            "**The answer: the chosen one did not pass the gate, and version 2 stops here.** The chosen one is (a), "
            "compared with the sector, which had the highest average of the two countries: {media} times the draw. In "
            "the US, it hit {setor_eua}, and version 1, {v1_eua}. In Brazil, both hit {setor_br}, and the gate asked "
            "for more. By the rule written beforehand, no other variant takes its place.",
            "**The sector and leverage change almost nothing.** Of the {lista} company-years on Brazil's list, "
            "{comum_setor} are the same as version 1's when the comparison is with the sector, and {comum_alav} when "
            "leverage enters the sum. The hypothesis written beforehand said that leverage would help most, and that "
            "was not confirmed: there were {alav_br} hits in Brazil, the same, and {alav_eua} in the US, {a_mais} "
            "more.",
            "**The place in the queue makes the index worse.** It replaces more than half of the list and hits less: "
            "{fila_br} in Brazil and {fila_eua} in the US, below even the naive rule ({boba_eua}). In Brazil, the "
            "difference may be just luck. In the US, the precision changes by {queda} against version 1, with a 95% "
            "interval from {de} to {ate}, which does not include zero.",
            "**The three together** had the highest number in Brazil, {tres_br} hits, but in the US they hit "
            "{tres_eua}, also below the naive rule. Keeping them only in Brazil, after seeing the numbers, would be "
            "choosing luck.",
            "**Could a gain be seen?** A large one, yes. In the simulation made beforehand, a variant that hit 1.25 "
            "times what version 1 hits would be the chosen one and pass the gate {um_quarto_de} to {um_quarto_ate} of "
            "the time; with 1.5 times, {metade_de} to {metade_ate}. A smaller gain may exist and not have shown up. "
            "And the gate was easy: even with no gain at all, it would let one through {sorte} of the time.",
            "**What happens now:** nothing was frozen or measured afterwards. The index stays at version 1, the one "
            "already measured once in Brazil and once in the US, and the [two-arms proposal](../own-arms-proposal.md) "
            "does not change. The proof the card planned for version 2 no longer applies.",
            "**What this does not say:** correcting a number does not prove an irregularity. The US event is not "
            "Brazil's, and the average treats the two as equal. Version 1 was chosen in these same fiscal years of "
            "Brazil, and this may favor it in the comparison.",
            "**The run:** it ran once, with no deviation from the card. Before that, the program had only been tested "
            "with invented data.",
        ],
        "tabela": "The four variants in the two countries",
        "colunas": ["List", "Brazil: hits", "Brazil: times the draw", "US: hits", "US: times the draw",
                    "Average of the two"],
        "em": "{a} in {n}",
    },
}  # fmt: skip
