"""Os textos do US-EXP-011 em PT e EN: o documento gerado do resultado e o relatório curto, escritos antes de rodar, com
a frase de cada leitura possível. Os números vêm do JSON do resultado e do da simulação."""

from __future__ import annotations

import json
from collections.abc import Mapping
from typing import Any

from chiocca.laboratorio.brasil import indice_de_pesos as ip
from chiocca.laboratorio.eua import us_exp_005 as e5
from chiocca.v2.dados_novos_textos import MASCARAS

SIMULACAO = "../simulacoes/US-EXP-011-v1.json"

NOMES: dict[str, dict[str, str]] = {
    "pt": {
        "indice": "índice de pesos iguais",
        "sem_fornecedores": "índice sem os fornecedores",
        "r2a": "R2a",
        "c1": "C1",
        "v1": "v1",
        "alavancagem": "alavancagem",
        "roa": "ROA",
        "crescimento_das_vendas": "crescimento das vendas",
        ip.JUROS: "juros acima da taxa",
        ip.FORNECEDORES: "fornecedores",
        ip.RECEBIVEIS: "recebíveis",
        ip.ESTOQUES: "estoques",
        ip.RESTO: "resto do lucro",
        ip.CAIXA: "caixa que não rende",
        "acrescenta": "acrescenta",
        "nao_acrescenta": "não acrescenta",
    },
    "en": {
        "indice": "equal-weights index",
        "sem_fornecedores": "index without payables",
        "r2a": "R2a",
        "c1": "C1",
        "v1": "v1",
        "alavancagem": "leverage",
        "roa": "ROA",
        "crescimento_das_vendas": "sales growth",
        ip.JUROS: "interest above the rate",
        ip.FORNECEDORES: "payables",
        ip.RECEBIVEIS: "receivables",
        ip.ESTOQUES: "inventories",
        ip.RESTO: "rest of earnings",
        ip.CAIXA: "cash that yields nothing",
        "acrescenta": "adds",
        "nao_acrescenta": "does not add",
    },
}

T: dict[str, dict[str, str]] = {
    "pt": {
        "titulo": "Resultado do US-EXP-011: o índice de pesos iguais nos EUA",
        "aviso": "**Exploratório, não registrado.** Gerado de `docs/laboratorio/resultados/US-EXP-011-v1.json` "
        "([ficha](../experimentos/US-EXP-011-v1.md) aprovada por Roberto em 26/12/2026). Usa o desfecho do estudo dos "
        "EUA nos exercícios de 2018 a 2024, já vistos: só os de 2025 em diante podem confirmar. Só agregados, sem "
        "nenhuma lista de companhias. Um alerta não é acusação.",
        "amostra": "{ea} empresa-anos avaliadas de {c} companhias, nos exercícios de {de} a {ate}, com {p} positivas "
        "({taxa}). Sem nota: {sem}. Sem alavancagem: {sal}.",
        "o_indice": "O índice é o congelado pelo BR-EXP-008 (SHA-256 `{sha}…`), na versão de pesos iguais, com as "
        "constantes dos EUA que já estavam no arquivo.",
        "h_leitura": "A leitura",
        "leitura": "**Pela leitura escrita antes, o índice {leitura}.** As duas condições: a precisão da lista do "
        "índice menos a da alavancagem tem o limite inferior em {d}; a DR da lista dentro dos decis de alavancagem tem "
        "o limite inferior em {r}. Só com os dois acima de zero a leitura seria “acrescenta”.",
        "h_lista": "A lista: os 10% de cada exercício com a maior nota",
        "lista_nota": "Todas as listas têm o mesmo tamanho, {k} empresa-anos. Um sorteio com esse tamanho "
        "acertaria {s} em média ({taxa}). Só a primeira linha decide; as outras são descrição.",
        "ordenacao": "Ordenação",
        "acertos": "Com o desfecho",
        "precisao": "Precisão",
        "lift": "Vezes a taxa de base",
        "dif": "Menos a da alavancagem",
        "li": "Limite inferior",
        "h_decis": "A lista do índice dentro dos decis",
        "decis_nota": "A DR compara, dentro de cada decil do exercício, a taxa de quem está na lista com a de quem não "
        "está. Só a dos decis de alavancagem decide.",
        "decis_de": "Decis de",
        "empresa_anos": "Empresa-anos",
        "na_lista": "Na lista",
        "dr": "DR",
        "h_topo": "Os 5% do topo do período inteiro, só como descrição",
        "topo_nota": "A mesma medida do US-EXP-005 e do US-EXP-006 v2: {k} empresa-anos no topo da lista de 2018 a "
        "2024. As linhas do R2a, da C1, do v1 e da alavancagem são as já publicadas pelo US-EXP-006 v2, conferidas "
        "antes de medir o índice.",
        "dr_topo": "DR nos decis de alavancagem",
        "h_cobertura": "A cobertura de cada ingrediente",
        "cobertura_nota": "Entre as {n} empresa-anos com nota. Um ingrediente conta zero quando falta uma conta dele, "
        "e a empresa-ano continua na medida. O caixa que não rende conta zero para todas nos EUA, por desenho.",
        "ingrediente": "Ingrediente",
        "acima": "Acima de zero",
        "falta": "Zero por falta de conta",
        "resto": "Zero com as contas",
        "h_exercicio": "Por exercício",
        "exercicio_nota": "Sem os acertos de cada exercício: são poucos, e a soma os revelaria.",
        "exercicio": "Exercício",
        "companhias": "Companhias",
        "positivas": "Positivas",
        "h_limites": "O que isto não diz",
        "limites": "O R2a, o TATA e o DSRI já foram medidos nestes exercícios, e o índice tem ingredientes parecidos. "
        "Por isso o resultado é exploratório. A DR descreve associação, não causa. O desfecho é a companhia avisar que "
        "um balanço publicado não vale mais: a falta dele não prova que não houve problema. Nada disto vale para o "
        "Brasil.",
    },
    "en": {
        "titulo": "Result of US-EXP-011: the equal-weights index in the US",
        "aviso": "**Exploratory, not registered.** Generated from `docs/laboratorio/resultados/US-EXP-011-v1.json` "
        "([card](../experiments/US-EXP-011-v1.md) approved by Roberto on 2026-12-26). It uses the outcome of the US "
        "study in fiscal years 2018 to 2024, already seen: only those from 2025 on can confirm. Aggregates only, with "
        "no list of companies. An alert is not an accusation.",
        "amostra": "{ea} evaluated company-years of {c} companies, in fiscal years {de} to {ate}, with {p} positives "
        "({taxa}). Without a score: {sem}. Without leverage: {sal}.",
        "o_indice": "The index is the one frozen by BR-EXP-008 (SHA-256 `{sha}…`), in the equal-weights version, with "
        "the US constants that were already in the file.",
        "h_leitura": "The reading",
        "leitura": "**By the reading written beforehand, the index {leitura}.** The two conditions: the precision of "
        "the index's list minus that of leverage has its lower bound at {d}; the RD of the list within the leverage "
        "deciles has its lower bound at {r}. Only with both above zero would the reading be “adds”.",
        "h_lista": "The list: the 10% of each fiscal year with the highest score",
        "lista_nota": "Each ranking puts the same number of company-years on the list, {k}. A random draw of this size "
        "would hit {s} on average ({taxa}). Only the first row decides; the others are description.",
        "ordenacao": "Ranking",
        "acertos": "With the outcome",
        "precisao": "Precision",
        "lift": "Times the base rate",
        "dif": "Minus that of leverage",
        "li": "Lower bound",
        "h_decis": "The index's list within the deciles",
        "decis_nota": "The RD compares, within each decile of the fiscal year, the rate of those on the list with that "
        "of those off it. Only the one within the leverage deciles decides.",
        "decis_de": "Deciles of",
        "empresa_anos": "Company-years",
        "na_lista": "On the list",
        "dr": "RD",
        "h_topo": "The top 5% of the whole period, as description only",
        "topo_nota": "The same measure as US-EXP-005 and US-EXP-006 v2: {k} company-years at the top of the 2018 to "
        "2024 list. The rows of R2a, C1, v1 and leverage are those already published by US-EXP-006 v2, checked before "
        "measuring the index.",
        "dr_topo": "RD within the leverage deciles",
        "h_cobertura": "The coverage of each ingredient",
        "cobertura_nota": "Among the {n} company-years with a score. An ingredient counts zero when one of its "
        "accounts is missing, and the company-year stays in the measure. Cash that yields nothing counts zero for all "
        "in the US, by design.",
        "ingrediente": "Ingredient",
        "acima": "Above zero",
        "falta": "Zero for lack of an account",
        "resto": "Zero with the accounts",
        "h_exercicio": "By fiscal year",
        "exercicio_nota": "Without the hits of each fiscal year: they are few, and the sum would reveal them.",
        "exercicio": "Fiscal year",
        "companhias": "Companies",
        "positivas": "Positives",
        "h_limites": "What this does not say",
        "limites": "R2a, TATA and DSRI were already measured in these fiscal years, and the index has similar "
        "ingredients. That is why the result is exploratory. The RD describes association, not cause. The outcome is "
        "the company saying that a published balance sheet is no longer reliable: its absence does not prove there was "
        "no problem. None of this carries over to Brazil.",
    },
}


def _n(x: int | str, lang: str) -> str:
    return MASCARAS[x][lang == "en"] if isinstance(x, str) else e5._n(x, lang)


def _junta(linhas: list[str]) -> str:
    """O texto inteiro; no fim de uma frase, "p.p." já traz o ponto final."""
    return "\n".join(linhas).replace("p.p..", "p.p.")


def documento(res: Mapping[str, Any], lang: str) -> str:
    t, nome = T[lang], NOMES[lang]
    pp, pct, vezes = (lambda x: e5._pp(x, lang)), (lambda x: e5._pct(x, lang)), (lambda x: e5._f(x, lang, 2))
    u, li, c, cob = res["universo"], res["lista"], res["criterio"], res["cobertura"]
    decis = res["dentro_dos_decis"]["celulas"]
    linhas = [
        f"# {t['titulo']}",
        "",
        f"> {t['aviso']}",
        "",
        t["amostra"].format(
            ea=_n(u["empresa_anos"], lang), c=_n(u["companhias"], lang), de=u["exercicios"][0], ate=u["exercicios"][1],
            p=_n(u["positivas"], lang), taxa=pct(li["taxa_de_base"]), sem=_n(cob["sem_nota"], lang),
            sal=_n(decis[0]["sem_valor"], lang),
        ),
        "",
        t["o_indice"].format(sha=res["indice"]["sha256"][:12]),
        "",
        f"## {t['h_leitura']}",
        "",
        t["leitura"].format(leitura=nome[c["leitura"]], d=pp(c["dif_limite_inferior"]), r=pp(c["dr_limite_inferior"])),
        "",
        f"## {t['h_lista']}",
        "",
        t["lista_nota"].format(k=_n(li["empresa_anos"], lang), s=e5._f(li["sorteio_acertaria"], lang, 1),
                               taxa=pct(li["sorteio_acertaria"] / li["empresa_anos"])),
        "",
        f"| {t['ordenacao']} | {t['acertos']} | {t['precisao']} | {t['lift']} | {t['dif']} | {t['li']} |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]  # fmt: skip
    linhas += [
        f"| {nome[x['ordenacao']]} | {_n(x['acertos'], lang)} | {pct(x['precisao'])} | {vezes(x['lift'])} | "
        f"{pp(x.get('dif_contra_alavancagem'))} | {pp(x.get('dif_limite_inferior'))} |"
        for x in li["ordenacoes"]["celulas"]
    ]
    linhas += [
        "",
        f"## {t['h_decis']}",
        "",
        t["decis_nota"],
        "",
        f"| {t['decis_de']} | {t['empresa_anos']} | {t['na_lista']} | {t['dr']} | {t['li']} |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    linhas += [
        f"| {nome[x['variavel']]} | {_n(x['empresa_anos'], lang)} | {_n(x['na_lista'], lang)} | {pp(x['dr'])} | "
        f"{pp(x['dr_limite_inferior'])} |"
        for x in decis
    ]
    topo = res["topo_5_do_periodo"]
    linhas += [
        "",
        f"## {t['h_topo']}",
        "",
        t["topo_nota"].format(k=_n(topo["k"], lang)),
        "",
        f"| {t['ordenacao']} | {t['precisao']} | {t['lift']} | {t['dif']} | {t['li']} | {t['dr_topo']} | {t['li']} |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    linhas += [
        f"| {nome[x['ordenacao']]} | {pct(x['precisao_5%'])} | {vezes(x['lift_5%'])} | "
        f"{pp(x.get('dif_precisao_5_contra_alavancagem'))} | {pp(x.get('dif_precisao_5_limite_inferior'))} | "
        f"{pp(x.get('dr_decis_topo_5'))} | {pp(x.get('dr_decis_topo_5_limite_inferior'))} |"
        for x in topo["ordenacoes"]["celulas"]
    ]
    linhas += [
        "",
        f"## {t['h_cobertura']}",
        "",
        t["cobertura_nota"].format(n=_n(cob["com_nota"], lang)),
        "",
        f"| {t['ingrediente']} | {t['acima']} | {t['resto']} | {t['falta']} |",
        "| --- | ---: | ---: | ---: |",
    ]
    linhas += [
        f"| {nome[k]} | {_n(x['acima_de_zero'], lang)} | {_n(x['zero_com_as_contas'], lang)} | "
        f"{_n(x['zero_por_falta'], lang)} |"
        for k, x in cob["por_ingrediente"].items()
    ]
    linhas += [
        "",
        f"## {t['h_exercicio']}",
        "",
        t["exercicio_nota"],
        "",
        f"| {t['exercicio']} | {t['companhias']} | {t['empresa_anos']} | {t['positivas']} | {t['na_lista']} |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    linhas += [
        f"| {x['exercicio']} | {_n(x['companhias'], lang)} | {_n(x['empresa_anos'], lang)} | "
        f"{_n(x['positivas'], lang)} | {_n(x['na_lista'], lang)} |"
        for x in res["por_exercicio"]["celulas"]
    ]
    linhas += ["", f"## {t['h_limites']}", "", t["limites"], ""]
    return _junta(linhas)


# ---- o relatório curto ----

R: dict[str, dict[str, Any]] = {
    "pt": {
        "titulo": "# Relatório curto do US-EXP-011, versão 1",
        "aviso": "> **exploratório, não registrado.** Gerado por `python -m chiocca.laboratorio.eua.us_exp_011 "
        "--documentos` a partir do resultado ([`US-EXP-011-v1.json`](../resultados/US-EXP-011-v1.json); "
        "[documento](../resultados/US-EXP-011-v1.md)), pela [ficha](../experimentos/US-EXP-011-v1.md) aprovada por "
        "Roberto em 26/12/2026. Só agregados, sem nenhuma lista de companhias. Nada muda no estudo dos EUA nem na "
        "confirmação dele. Um alerta não é acusação.",
        "linhas": [
            "- **A pergunta:** o índice de pesos iguais, congelado pelo BR-EXP-008, acha melhor que o endividamento as "
            "companhias que depois avisam que um balanço publicado não vale mais?",
            "- **Conferências antes de medir** (execução no commit `{commit}`): o índice é o congelado, sem nenhum "
            "ajuste; as {ea} empresa-anos e as {p} positivas são as já publicadas, exercício por exercício; e a medida "
            "dos 5% do topo do R2a, da C1, do v1 e da alavancagem, refeita aqui, saiu igual à do US-EXP-006 v2, também "
            "nos limites inferiores.",
            "- **A resposta: {leitura}.** Com os 10% de cada exercício, a lista do índice tem {k} empresa-anos e "
            "acertou {ai} ({pi}); a da alavancagem, com o mesmo tamanho, acertou {aa} ({pa}). Um sorteio acertaria "
            "{s}.",
            "- **Condição 1, {c1}:** a precisão do índice menos a da alavancagem é {d}, com o limite inferior em {dl}.",
            "- **Condição 2, {c2}:** entre companhias com alavancagem parecida, a taxa de quem está na lista menos a "
            "de quem não está é {dr}, com o limite inferior em {drl}.",
            "- **O que os outros sinais acertaram com a mesma lista, só como descrição:** o R2a, {r2a}; a C1, {c1s}; o "
            "v1, {v1}. Sem o ingrediente dos fornecedores, o índice acertou {sf}.",
            "- **Os 5% do topo do período inteiro, para comparar com o US-EXP-005 e o US-EXP-006:** o índice acerta "
            "{t5}, contra {t5a} da alavancagem, {t5r} do R2a, {t5c} da C1 e {t5v} do v1. Contra a alavancagem, a "
            "diferença do índice tem o limite inferior em {t5l}.",
            "- **A mesma comparação entre companhias com desempenho parecido, só como descrição:** {roa} com o ROA "
            "(limite inferior {roal}) e {cre} com o crescimento das vendas (limite inferior {crel}).",
            "- **A força do teste, calculada antes** ([simulação]({sim})): se quem está na lista do índice tivesse o "
            "dobro da taxa dos outros, a leitura “acrescenta” sairia em {f2} das vezes; com o triplo, em {f3}; sem "
            "nenhuma ligação, em {f1}. Não acrescentar não prova que a ligação não existe.",
            "- **O que isto não diz:** o R2a, o TATA e o DSRI já foram medidos nestes exercícios, e o índice tem "
            "ingredientes parecidos. Por isso o resultado é exploratório, e só os exercícios de 2025 em diante podem "
            "confirmar. Nada disto vale para o Brasil.",
            "- **O que acontece agora:** {depois}",
            "- **A execução:** rodou uma vez. Antes, o código foi testado com dados inventados, e os dados de verdade "
            "só passaram por ele sem o desfecho, num ensaio e na simulação.",
        ],
        "cumprida": {True: "cumprida", False: "não cumprida"},
        "respostas": {"acrescenta": "o índice acrescenta", "nao_acrescenta": "o índice não acrescenta"},
        "depois": {
            "acrescenta": "uma proposta curta, à parte, diz como o índice entraria no rascunho da confirmação. O "
            "rascunho não muda, e Roberto decide até 26/02/2027. Nada muda no Brasil, no README, no site nem na API.",
            "nao_acrescenta": "pela regra escrita antes, o índice não entra na confirmação dos EUA. Nada muda no "
            "Brasil, no README, no site nem na API.",
        },
        "entre": "{a} a {b}",
    },
    "en": {
        "titulo": "# Short report of US-EXP-011, version 1",
        "aviso": "> **exploratory, not registered.** Generated by `python -m chiocca.laboratorio.eua.us_exp_011 "
        "--documentos` from the result ([`US-EXP-011-v1.json`](../../../laboratorio/resultados/US-EXP-011-v1.json); "
        "[document](../results/US-EXP-011-v1.md)), under the [card](../experiments/US-EXP-011-v1.md) approved by "
        "Roberto on 2026-12-26. Aggregates only, with no list of companies. Nothing changes in the US study or in its "
        "confirmation. An alert is not an accusation.",
        "linhas": [
            "- **The question:** does the equal-weights index, frozen by BR-EXP-008, find better than leverage the "
            "companies that later say a published balance sheet is no longer reliable?",
            "- **Checks before measuring** (run at commit `{commit}`): the index is the frozen one, with no "
            "adjustment; the {ea} company-years and the {p} positives are those already published, fiscal year by "
            "fiscal year; and the top 5% measure of R2a, C1, v1 and leverage, redone here, came out equal to that of "
            "US-EXP-006 v2, also in the lower bounds.",
            "- **The answer: {leitura}.** With the 10% of each fiscal year, the index's list has {k} company-years and "
            "hit {ai} ({pi}); that of leverage, with the same size, hit {aa} ({pa}). A random draw would hit {s}.",
            "- **Condition 1, {c1}:** the index's precision minus that of leverage is {d}, with the lower bound at "
            "{dl}.",
            "- **Condition 2, {c2}:** among companies with similar leverage, the rate of those on the list minus that "
            "of those off it is {dr}, with the lower bound at {drl}.",
            "- **What the other signals hit with the same list, as description only:** R2a, {r2a}; C1, {c1s}; v1, "
            "{v1}. Without the payables ingredient, the index hit {sf}.",
            "- **The top 5% of the whole period, to compare with US-EXP-005 and US-EXP-006:** the index hits {t5}, "
            "against {t5a} for leverage, {t5r} for R2a, {t5c} for C1 and {t5v} for v1. Against leverage, the index's "
            "difference has its lower bound at {t5l}.",
            "- **The same comparison among companies with similar performance, as description only:** {roa} with ROA "
            "(lower bound {roal}) and {cre} with sales growth (lower bound {crel}).",
            "- **The strength of the test, computed beforehand** ([simulation]({sim})): if those on the index's list "
            "had twice the rate of the others, the reading “adds” would come out in {f2} of the runs; with three "
            "times, in {f3}; with no link at all, in {f1}. Not adding does not prove that there is no link.",
            "- **What this does not say:** R2a, TATA and DSRI were already measured in these fiscal years, and the "
            "index has similar ingredients. That is why the result is exploratory, and only fiscal years from 2025 on "
            "can confirm. None of this carries over to Brazil.",
            "- **What happens now:** {depois}",
            "- **The run:** it ran once. Before that, the code was tested with invented data, and the real data only "
            "went through it without the outcome, in a rehearsal and in the simulation.",
        ],
        "cumprida": {True: "met", False: "not met"},
        "respostas": {"acrescenta": "the index adds", "nao_acrescenta": "the index does not add"},
        "depois": {
            "acrescenta": "a short, separate proposal says how the index would enter the confirmation draft. The draft "
            "does not change, and Roberto decides by 2027-02-26. Nothing changes in Brazil, the README, the site or "
            "the API.",
            "nao_acrescenta": "by the rule written beforehand, the index does not enter the US confirmation. Nothing "
            "changes in Brazil, the README, the site or the API.",
        },
        "entre": "{a} to {b}",
    },
}


def forca(simulacao: Mapping[str, Any], efeito: float, lang: str) -> str:
    """A chance de "acrescenta" nas duas variantes da simulação, da menor para a maior."""
    x = sorted(li["acrescenta"] for li in simulacao["linhas"] if li["efeito"] == efeito)
    menor, maior = (f"{e5._f(100 * v, lang, 1)}%" for v in (x[0], x[-1]))
    return menor if menor == maior else str(R[lang]["entre"]).format(a=menor, b=maior)


def relatorio(res: Mapping[str, Any], lang: str) -> str:
    from chiocca.laboratorio.eua import us_exp_011_simulacao as simulacao

    r = R[lang]
    pp, pct = (lambda x: e5._pp(x, lang)), (lambda x: e5._pct(x, lang))
    sim = json.loads(simulacao.DESTINO.read_text(encoding="utf-8"))
    lista = {x["ordenacao"]: x for x in res["lista"]["ordenacoes"]["celulas"]}
    decis = {x["variavel"]: x for x in res["dentro_dos_decis"]["celulas"]}
    topo = {x["ordenacao"]: x for x in res["topo_5_do_periodo"]["ordenacoes"]["celulas"]}
    c, i, a = res["criterio"], lista["indice"], lista["alavancagem"]

    def acertou(n: str) -> str:
        return f"{_n(lista[n]['acertos'], lang)} ({pct(lista[n]['precisao'])})"

    v = {
        "commit": res["execucao"]["commit"][:7],
        "ea": _n(res["universo"]["empresa_anos"], lang),
        "p": _n(res["universo"]["positivas"], lang),
        "leitura": r["respostas"][c["leitura"]],
        "k": _n(res["lista"]["empresa_anos"], lang),
        "ai": _n(i["acertos"], lang), "pi": pct(i["precisao"]), "aa": _n(a["acertos"], lang), "pa": pct(a["precisao"]),
        "s": e5._f(res["lista"]["sorteio_acertaria"], lang, 1),
        "c1": r["cumprida"][e5._positivo(c["dif_limite_inferior"])],
        "c2": r["cumprida"][e5._positivo(c["dr_limite_inferior"])],
        "d": pp(i["dif_contra_alavancagem"]), "dl": pp(c["dif_limite_inferior"]),
        "dr": pp(decis["alavancagem"]["dr"]), "drl": pp(c["dr_limite_inferior"]),
        "r2a": acertou("r2a"), "c1s": acertou("c1"), "v1": acertou("v1"), "sf": acertou("sem_fornecedores"),
        **{f"t5{s}": pct(topo[n]["precisao_5%"])
           for s, n in (("", "indice"), ("a", "alavancagem"), ("r", "r2a"), ("c", "c1"), ("v", "v1"))},
        "t5l": pp(topo["indice"]["dif_precisao_5_limite_inferior"]),
        "roa": pp(decis["roa"]["dr"]), "roal": pp(decis["roa"]["dr_limite_inferior"]),
        "cre": pp(decis["crescimento_das_vendas"]["dr"]),
        "crel": pp(decis["crescimento_das_vendas"]["dr_limite_inferior"]),
        "f1": forca(sim, 1.0, lang), "f2": forca(sim, 2.0, lang), "f3": forca(sim, 3.0, lang),
        "sim": SIMULACAO if lang == "pt" else "../../../laboratorio/simulacoes/US-EXP-011-v1.json",
        "depois": r["depois"][c["leitura"]],
    }  # fmt: skip
    return _junta([r["titulo"], "", r["aviso"], "", *(x.format(**v) for x in r["linhas"]), ""])
