"""Os textos do documento gerado do BR-EXP-007 (PT e EN), escritos antes de rodar para cada leitura possível, e o
relatório curto, escrito depois do resultado. Toda frase que usa a leitura "acrescenta" diz, nela mesma, que a escolhida
não venceu o histórico de problemas."""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from typing import Any

from chiocca.base import RAIZ
from chiocca.laboratorio.brasil import medida_unica_textos as mt
from chiocca.laboratorio.brasil import nota_dos_motivos
from chiocca.laboratorio.brasil.br_exp_001_textos import _i, _num, _pct, _pp
from chiocca.laboratorio.brasil.br_exp_003_textos import acertos_esperados

ACONTECIMENTOS = RAIZ / "docs" / "acontecimentos_numeros.json"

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
        "{m_divida_liquida}, {m_fornecedores} e {m_contas_a_receber} casos, em parte por número entregue na escala "
        "errada; o número entra como foi entregue.",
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
        "total assets in {m_divida_liquida}, {m_fornecedores} and {m_contas_a_receber} cases, in part because of a "
        "number delivered on the wrong scale; the number enters as it was delivered.",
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


# ---- o relatório curto, escrito depois do resultado ----


def _por_regra(res: Mapping[str, Any], parte: str) -> dict[str, Mapping[str, Any]]:
    return {c["regra"]: c for c in res[parte]["medidas"]["celulas"]}


def sem_a_emenda() -> int:
    """Quantos problemas a medida teria se a DFP entregue de novo só por forma contasse."""
    numeros = json.loads(ACONTECIMENTOS.read_text(encoding="utf-8"))
    return int(numeros["problema_no_documento"]["periodos"]["2018-2022"]["antes"])


def premissas_da_leitura(res: Mapping[str, Any]) -> list[str]:
    """As afirmações do relatório curto que não são só números; a lista das que não valem no resultado."""
    antes, depois, m = _por_regra(res, "escolha"), _por_regra(res, "medida"), res["medida"]
    escolhida, boba, historico = (depois[r] for r in ("divida_liquida", "regra_boba", "historico"))
    em_alerta, base = escolhida["em_alerta"], escolhida["taxa_de_base"]
    dobro = acertos_esperados(escolhida["empresa_anos"], em_alerta, escolhida["eventos"], 2)
    provas = {
        "a escolhida é a da dívida": res["escolha"]["escolhida"] == "divida_liquida",
        "nenhuma leitura, com só a condição (1) cumprida": res["leitura"] == "nenhuma"
        and list(res["condicoes"].values()) == [True, False, False, False],
        "na escolha, as duas regras a vencer acertaram mais que as três candidatas": min(
            antes[r]["precisao"] for r in ("regra_boba", "historico")
        )
        > max(antes[r]["precisao"] for r in ("divida_liquida", "fornecedores", "contas_a_receber")),
        "as vantagens sobre as duas regras são positivas, com o limite inferior abaixo de zero": all(
            c["diferenca"] > 0 > c["limite_inferior"] for c in m["contra"].values()
        ),
        "os acertos ficam entre o sorteio e o dobro da chance": em_alerta * base
        < escolhida["eventos_em_alerta"]
        < dobro,
        "o histórico passou do dobro do sorteio na escolha e ficou entre ele e o dobro na medida": antes["historico"][
            "precisao"
        ]
        / antes["historico"]["taxa_de_base"]
        > 2
        > historico["precisao"] / base
        > 1,
        "a regra boba ficou perto do sorteio na medida": abs(boba["precisao"] - base) < 0.0025,
        "a emenda tirou acontecimentos da medida": sem_a_emenda() > escolhida["eventos"],
    }
    return [k for k, vale in provas.items() if not vale]


def relatorio(res: Mapping[str, Any], simulacao: Sequence[Mapping[str, Any]], lang: str) -> str:
    """O relatório curto, com os números do resultado e, da simulação da ficha, a chance de vencer com a escolhida em 2
    e em 3 vezes."""
    antes, depois, m, x = _por_regra(res, "escolha"), _por_regra(res, "medida"), res["medida"], res["execucao"]
    d, b, h = (depois[r] for r in ("divida_liquida", "regra_boba", "historico"))
    vence = {e: sorted(c["vence"] for c in simulacao if c["efeito"] == e) for e in (2.0, 3.0)}
    n = {
        "id": res["id"], "v": res["versao_da_ficha"], "commit": f"`{x['commit'][:7]}`",
        "avaliadas": _i(res["universo"]["empresa_anos"], lang), "com": _i(res["universo"]["com_a_medida"], lang),
        **{f"{k}_{c}": _i(antes[r][campo], lang)
           for k, r in (("d", "divida_liquida"), ("f", "fornecedores"), ("r", "contas_a_receber"),
                        ("b", "regra_boba"), ("h", "historico"))
           for c, campo in (("n", "em_alerta"), ("q", "eventos_em_alerta"))},
        "d_p": _pct(antes["divida_liquida"]["precisao"], lang),
        "sorteio_antes": _pct(antes["divida_liquida"]["taxa_de_base"], lang),
        "h_total": _i(antes["historico"]["eventos"], lang), "h_p": _pct(antes["historico"]["precisao"], lang),
        "h_vezes": _num(antes["historico"]["precisao"] / antes["historico"]["taxa_de_base"], lang, 1),
        "alertas": _i(d["em_alerta"], lang), "acertos": _i(d["eventos_em_alerta"], lang),
        "problemas": _i(d["eventos"], lang), "p": _pct(d["precisao"], lang), "sorteio": _pct(d["taxa_de_base"], lang),
        "z": _num(m["dentro_dos_decis"]["z"], lang, 2), "z_pedido": _num(m["corte_de_z"], lang, 3),
        "z_novas": _num(m["so_as_que_nunca_tiveram"]["z"], lang, 2),
        "dif_b": _pp(m["contra"]["regra_boba"]["diferenca"], lang),
        "dif_h": _pp(m["contra"]["historico"]["diferenca"], lang),
        **{f"e{k}": _num(acertos_esperados(d["empresa_anos"], d["em_alerta"], d["eventos"], k), lang, 1)
           for k in (1, 2, 3)},
        "h2_q": _i(h["eventos_em_alerta"], lang), "h2_n": _i(h["em_alerta"], lang), "h2_p": _pct(h["precisao"], lang),
        "h2_vezes": _num(h["precisao"] / h["taxa_de_base"], lang, 1),
        "b2_q": _i(b["eventos_em_alerta"], lang), "b2_n": _i(b["em_alerta"], lang), "b2_p": _pct(b["precisao"], lang),
        **{f"v{int(e)}{k}": f"{_num(100 * v, lang, 1)}%" for e, vs in vence.items()
           for k, v in (("a", vs[0]), ("b", vs[-1]))},
        "sem_a_emenda": _i(sem_a_emenda(), lang),
        "m_divida": _i(res["universo"]["maiores_que_o_ativo"]["divida_liquida"], lang),
    }  # fmt: skip
    r = RELATORIO[lang]
    return "\n".join([f"# {r['titulo'].format(**n)}", "", "> " + r["aviso"].format(**n), "",
                      *("- " + p.format(**n) for p in r["pontos"]),
                      "- " + nota_dos_motivos.nota(res["id"], lang), ""])  # fmt: skip


RELATORIO: dict[str, dict[str, Any]] = {
    "pt": {
        "titulo": "Relatório curto do {id}, versão {v}",
        "aviso": "**exploratório, não registrado.** Gerado por `python -m chiocca.laboratorio.brasil.br_exp_007 "
        "--documentos` a partir do resultado ([`BR-EXP-007-v2.json`](../resultados/BR-EXP-007-v2.json); "
        "[documento](../resultados/BR-EXP-007-v2.md)), pela [ficha](../BR-EXP-007-v2.md) aprovada por Roberto em "
        "25/12/2026. Não muda o v1, o v2, o estudo 2, a política de sinais nem o produto. Só agregados, sem nenhuma "
        "lista de companhias. Um alerta não é acusação.",
        "pontos": [
            "**A pergunta:** com 10% das empresa-anos em alerta em cada exercício, quem mais arruma o balanço só para "
            "a foto do fim do ano tem mais problema no documento depois? O problema é a DFP entregue de novo, um "
            "atraso ou um aviso, nos 12 meses depois do corte.",
            "**Conferências antes de medir** (execução no commit {commit}): as entradas têm os SHA-256 da ficha; as "
            "{avaliadas} empresa-anos avaliadas e a alavancagem delas são as do estudo 1; os acontecimentos são os das "
            "contagens públicas; e os decis e o erro são os das funções da confirmação dos EUA. {com} empresa-anos "
            "entram na conta; as outras republicaram o ano ou não têm a DFP seguinte comparável.",
            "**A escolha, em 2012 a 2016:** “a dívida que some” ficou na frente das três, com {d_q} problemas em {d_n} "
            "alertas ({d_p}). “Os fornecedores que incham” tiveram {f_q} em {f_n}, e “as contas a receber que incham”, "
            "{r_q} em {r_n}. Um sorteio com o mesmo orçamento acertaria {sorteio_antes}. As duas regras a vencer "
            "acertaram mais que as três: a regra boba, {b_q} em {b_n}, e o histórico de problemas, {h_q} em {h_n}.",
            "**A resposta: “a dívida que some” não venceu nem cumpriu a leitura intermediária.** Medida uma vez só, em "
            "2018 a 2022, ela pôs {alertas} empresa-anos em alerta e acertou {acertos} dos {problemas} problemas "
            "({p}). Um sorteio acertaria {sorteio}.",
            "**Ela cumpriu uma das quatro condições, e as outras três não.** Dentro dos decis de alavancagem, as em "
            "alerta tiveram mais problemas que as outras (z de {z}, contra o {z_pedido} pedido). Mas a vantagem sobre "
            "a regra boba ({dif_b}) e sobre o histórico de problemas ({dif_h}) pode ser só sorte, e entre as "
            "companhias que nunca tinham tido o problema o z foi de {z_novas}. Cumprir só uma não é vitória.",
            "**O tamanho disso:** um sorteio com os mesmos {alertas} alertas acertaria, em média, {e1} problemas. Se "
            "quem está em alerta tivesse o dobro da chance das outras, o esperado seria {e2}; com o triplo, {e3}. Os "
            "{acertos} acertos ficam entre o sorteio e o dobro. Esta conta foi escrita depois do resultado, só para "
            "ajudar a ler o número.",
            "**O que o histórico de problemas acertou sozinho:** em 2012 a 2016, {h_q} dos {h_total} problemas. É "
            "{h_p} de acerto, {h_vezes} vezes o do sorteio. Em 2018 a 2022, {h2_q} dos {problemas}, com {h2_n} "
            "alertas: {h2_p}, {h2_vezes} vez o do sorteio. O que funcionou no começo perdeu força.",
            "**A regra boba** acertou {b2_q} em {b2_n} alertas ({b2_p}), quase o mesmo que o sorteio ({sorteio}).",
            "**O teste tinha pouca força, e isso estava escrito antes:** pela simulação da ficha, com a escolhida em "
            "duas vezes a chance das outras, a chance de vencer era de {v2a} a {v2b}; com três vezes, de {v3a} a "
            "{v3b}. Não vencer não prova que a ligação não existe.",
            "**A emenda:** por decisão de Roberto de 25/12/2026, a DFP entregue de novo só por causa da forma não "
            "conta como problema. A medida ficou com {problemas} problemas, em vez de {sem_a_emenda}. A conta com os "
            "{sem_a_emenda} não foi feita.",
            "**Um cuidado com a lista:** em {m_divida} empresa-anos a virada da dívida passa do tamanho do ativo, em "
            "parte por número entregue na escala errada. A ficha mandava usar o número como foi entregue, e parte "
            "desses casos ocupa lugar na lista.",
            "**Leitura:** pela leitura escrita antes, o v3 não parte dela.",
            "**O problema no documento de 2018 a 2022 está gasto,** como a ficha dizia: nenhum outro sinal será medido "
            "contra ele.",
            "**O que isto não diz:** um problema no documento não prova irregularidade, e uma compra, uma captação ou "
            "uma venda grande perto do fim do ano também aparece como virada. Os fornecedores e as contas a receber "
            "não foram medidos em 2018 a 2022, e nada aqui fala deles nesses exercícios.",
            "**A execução:** rodou uma vez, sem desvio da ficha. Antes, o programa só tinha sido testado com dados "
            "inventados.",
        ],
    },
    "en": {
        "titulo": "Short report of {id}, version {v}",
        "aviso": "**exploratory, not registered.** Generated by `python -m chiocca.laboratorio.brasil.br_exp_007 "
        "--documentos` from the result "
        "([`BR-EXP-007-v2.json`](../../../../laboratorio/brasil/resultados/BR-EXP-007-v2.json); "
        "[document](../results/BR-EXP-007-v2.md)), under the [card](../BR-EXP-007-v2.md) approved by Roberto on "
        "2026-12-25. It does not change v1, v2, study 2, the signal policy or the product. Only aggregates, with no "
        "list of companies. An alert is not an accusation.",
        "pontos": [
            "**The question:** with 10% of the company-years in alert in each fiscal year, do those that tidy the "
            "balance sheet most only for the year-end picture have more problems in the filing afterwards? The problem "
            "is the DFP filed again, a delay or a notice, in the 12 months after the cutoff.",
            "**Checks before measuring** (run at commit {commit}): the inputs have the card's SHA-256; the {avaliadas} "
            "company-years evaluated and their leverage are those of study 1; the events are those of the public "
            "counts; and the deciles and the error are those of the US confirmation's functions. {com} company-years "
            "enter the count; the others restated the year or have no comparable next DFP.",
            "**The choice, in 2012 to 2016:** “the debt that vanishes” came first of the three, with {d_q} problems in "
            "{d_n} alerts ({d_p}). “The payables that swell” had {f_q} in {f_n}, and “the receivables that swell”, "
            "{r_q} in {r_n}. A draw on the same budget would hit {sorteio_antes}. The two rules to beat hit more than "
            "the three: the naive rule, {b_q} in {b_n}, and the history of problems, {h_q} in {h_n}.",
            "**The answer: “the debt that vanishes” neither won nor met the intermediate reading.** Measured only "
            "once, in 2018 to 2022, it put {alertas} company-years in alert and hit {acertos} of the {problemas} "
            "problems ({p}). A draw would hit {sorteio}.",
            "**It met one of the four conditions, and not the other three.** Within the leverage deciles, those in "
            "alert had more problems than the others (z of {z}, against the {z_pedido} asked). But the advantage over "
            "the naive rule ({dif_b}) and over the history of problems ({dif_h}) may be just luck, and among the "
            "companies that had never had the problem z was {z_novas}. Meeting only one is not a win.",
            "**The size of this:** a draw with the same {alertas} alerts would hit, on average, {e1} problems. If "
            "those in alert had twice the others' chance, {e2} would be expected; with three times, {e3}. The "
            "{acertos} hits are between the draw and twice. This calculation was written after the result, only to "
            "help read the number.",
            "**What the history of problems got right on its own:** in 2012 to 2016, {h_q} of the {h_total} problems. "
            "That is {h_p} of hits, {h_vezes} times the draw's. In 2018 to 2022, {h2_q} of the {problemas}, with "
            "{h2_n} alerts: {h2_p}, {h2_vezes} times the draw's. What worked at the start lost strength.",
            "**The naive rule** hit {b2_q} in {b2_n} alerts ({b2_p}), almost the same as the draw ({sorteio}).",
            "**The test had little power, and that was written beforehand:** by the card's simulation, with the chosen "
            "one at twice the others' chance, the chance of winning was {v2a} to {v2b}; at three times, {v3a} to "
            "{v3b}. Not winning does not prove that the link does not exist.",
            "**The amendment:** by Roberto's decision of 2026-12-25, a DFP filed again only because of its form does "
            "not count as a problem. The measurement was left with {problemas} problems, instead of {sem_a_emenda}. "
            "The calculation with the {sem_a_emenda} was not made.",
            "**A caution about the list:** in {m_divida} company-years the turn of the debt exceeds the size of total "
            "assets, in part because of a number delivered on the wrong scale. The card said to use the number as "
            "delivered, and part of these cases takes places on the list.",
            "**Reading:** by the reading written beforehand, v3 does not start from it.",
            "**The problem in the filing of 2018 to 2022 is spent,** as the card said: no other signal will be "
            "measured against it.",
            "**What this does not say:** a problem in the filing does not prove an irregularity, and an acquisition, a "
            "borrowing or a large sale near the year-end also shows up as a turn. The payables and the receivables "
            "were not measured in 2018 to 2022, and nothing here speaks of them in those fiscal years.",
            "**The run:** it ran once, with no deviation from the card. Before that, the program had only been tested "
            "with invented data.",
        ],
    },
}
