"""O documento dos motivos, PT e EN, gerado dos JSON das contagens (decisões de Roberto de 25/12/2026).

Lê `docs/motivos_numeros.json` (de `python -m chiocca.v2.motivos contar`) e `docs/acontecimentos_numeros.json` (de
`python -m chiocca.v2.acontecimentos`) e escreve `docs/motivos.md` e `docs/en/reasons.md`. Nenhum número é escrito à
mão: um teste confere que os documentos são exatamente os que saem daqui. As frases mudam com o que a leitura achou.

    python -m chiocca.v2.motivos_textos
"""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from chiocca.base import RAIZ
from chiocca.formato import data, inteiro, pct
from chiocca.v2 import acontecimentos as ac
from chiocca.v2 import motivos as m

DESTINOS = {"pt": RAIZ / "docs" / "motivos.md", "en": RAIZ / "docs" / "en" / "reasons.md"}
LIDOS_EM = ("2026-12-25", "2026-12-26")
CVM = "https://conteudo.cvm.gov.br/export/sites/cvm/legislacao/deliberacoes/anexos/0600/deli{n}.pdf"
NORMAS = (  # as quatro que a CVM mandou usar nos exercícios iniciados a partir de 1º de janeiro de 2013
    (695, "CPC 33 (R1)", ("benefícios a empregados", "employee benefits")),
    (694, "CPC 19 (R2)", ("negócios em conjunto", "joint arrangements")),
    (698, "CPC 36 (R3)", ("demonstrações consolidadas", "consolidated statements")),
    (696, "CPC 18 (R2)", ("investimento em coligada, em controlada e em empreendimento controlado em conjunto",
                          "investments in associates, subsidiaries and joint ventures")),
)  # fmt: skip
CONJUNTOS = {
    m.ANUAL: ("A queda na republicação anual, exercícios de 2010 a 2016",
              "The fall in the annual restatement, fiscal years 2010 to 2016"),
    m.TRIMESTRE_ANTES: ("O trimestre reapresentado para menos, exercícios de 2011 a 2016",
                        "The quarter restated downward, fiscal years 2011 to 2016"),
    m.TRIMESTRE_DEPOIS: ("O trimestre reapresentado para menos, exercícios de 2018 a 2022",
                         "The quarter restated downward, fiscal years 2018 to 2022"),
}  # fmt: skip
DESFECHOS = {
    ac.PROBLEMA: ("Problema no documento (BR-EXP-007)", "Problem in the filing (BR-EXP-007)"),
    ac.TRIMESTRE: ("Trimestre reapresentado para menos (BR-EXP-006)", "Quarter restated downward (BR-EXP-006)"),
    ac.APRENDIZADO: ("Queda anual ou trimestre para menos (BR-EXP-008)",
                     "Annual fall or quarter downward (BR-EXP-008)"),
}  # fmt: skip
MASCARAS = {m.MENOS_DE_5: ("menos de 5", "fewer than 5"), m.OCULTO: ("oculto", "hidden")}

TEXTOS: dict[str, dict[str, Any]] = {
    "pt": {
        "titulo": "# Por que os números mudaram",
        "nota": "> Gerado por `python -m chiocca.v2.motivos_textos` a partir de "
        "[motivos_numeros.json]({r}motivos_numeros"
        ".json) e [acontecimentos_numeros.json]({r}acontecimentos_numeros.json). Os motivos foram lidos em {dias}, "
        "pela "
        "[regra dos motivos](regra-dos-motivos.md), escrita e enviada antes de ler qualquer caso.",
        "abre": "Um número entregue à CVM pode mudar por um problema de verdade, por uma norma contábil nova ou só por "
        "causa da forma do documento. Esta página conta os motivos que as próprias companhias escreveram, em dois "
        'lugares: o campo "Motivo de Reapresentação" da DFP entregue de novo e as notas explicativas do documento que '
        "trouxe o número corrigido. Nenhum sinal, alerta ou ingrediente dessas companhias entrou na leitura.",
        "mascara": 'Só saem contagens. De 1 a 4 casos, aparece "menos de 5". "Oculto" é um número de 5 ou mais que, à '
        "vista, deixaria deduzir um desses.",
        "t1": "## A DFP entregue de novo",
        "p1": "São {casos} casos, com {documentos} documentos. Um caso é uma companhia avaliada num exercício, de "
        "2012 a "
        "2022, que entregou de novo a DFP desse exercício nos 12 meses depois do corte. O corte é quatro meses depois "
        "do "
        "fim do exercício.",
        "exercicio": "Exercício",
        "casos": "Casos",
        "total": "Total",
        "lidos": "O motivo pôde ser lido e classificado em {x} dos casos{declarado}.",
        "mais_de_80": "mais de 80%",
        "menos_de_80": "menos de 80%",
        "declarado": " e estava declarado em {x}",
        "serve_dfp": 'Como passou dos 80% da regra, a classe "só forma" deixa de contar como problema no documento. '
        '"Motivo não declarado" e o que não foi lido continuam contando.',
        "nao_serve_dfp": "Como ficou abaixo dos 80% da regra, a DFP entregue de novo sai inteira do desfecho, nos dois "
        "períodos.",
        "duas": "Um programa classificou os mesmos textos só por palavras, para comparar. As duas leituras "
        "{concorda}; em "
        "{n} casos, a diferença mudaria se o caso conta. Vale a leitura do agente.",
        "concorda": "concordaram em {x} dos casos lidos",
        "discorda": "deram classes diferentes em {n} casos",
        "t1b": "### O que explicou as DFPs de 2022 entregues de novo",
        "causa_maior": "**A maior parte dos casos de 2022 tem a mesma causa:** a DFP voltou por causa do relatório "
        "anual "
        "resumido do comitê de auditoria, que faltava ou foi trocado. O motivo não fala de mudança em número nenhum.",
        "causa_menor": "**Uma causa se repete em 2022, mas não chega à maior parte dos casos:** a DFP voltou por "
        "causa do "
        "relatório anual resumido do comitê de auditoria, que faltava ou foi trocado. O motivo não fala de mudança em "
        "número nenhum.",
        "citam": 'Dos casos "só forma" de 2022, {x}.',
        "citam_verbo": ("citam esse relatório no motivo", "não citam", "cita esse relatório no motivo"),
        "da_bolsa": "Dos que o citam, {x}.",
        "da_bolsa_verbo": ("citam também a B3, a bolsa", "não a citam", "cita também a B3, a bolsa"),
        "quando": "Essas DFPs voltaram {x}.",
        "quando_verbo": ("de agosto a novembro de 2023", "em outros meses"),
        "todos": ("todos {a}", "todas {a}"),
        "quase_todos": ("todos {a}, menos uns poucos (menos de 5)", "todas {a}, menos umas poucas (menos de 5)"),
        "uns_poucos": ("uns poucos (menos de 5) {a}", "umas poucas (menos de 5) {a}"),
        "nenhum": ("nenhum {a}", "nenhuma {a}"),
        "partes": "{x} {a} e {y} {b}",
        "sem_dizer": ("uns {a}, e outros {b}", "umas {a}, e outras {b}"),
        "todas_quando": "todas {a}",
        "quase_todas_quando": "{a}, menos umas poucas (menos de 5)",
        "partes_quando": "{x} {a} e {y} {b}",
        "indice": "No índice público da CVM, contando todas as companhias com exercício terminado em dezembro, {x} "
        "das {y} "
        "entregas novas da DFP de 2022, nos 12 meses depois do corte, caíram de agosto a novembro de 2023.",
        "fonte_b3": "**A fonte da exigência** é o Regulamento do Novo Mercado, da B3, em vigor desde {dia} (art. 22, "
        '§ 1º): "A companhia deve divulgar, anualmente, relatório resumido do comitê de auditoria contemplando as '
        "reuniões realizadas e os principais assuntos discutidos, e destacando as recomendações feitas pelo comitê ao "
        'conselho de administração da companhia."',
        "t2": "## O número corrigido",
        "p2": "São três conjuntos de casos. Em cada caso, foi lida a nota explicativa do documento que trouxe o número "
        "corrigido: a DFP do exercício seguinte ou o ITR do mesmo trimestre do ano seguinte.",
        "c2": ("Conjunto", "Casos", "Lidos e classificados", "Com o motivo declarado", "As duas leituras concordam",
               "A diferença mudaria se o caso conta"),
        "serve_correcoes": "Nos três conjuntos, a leitura passou dos 80% da regra. Por isso a classe \"norma ou "
        "política "
        'contábil nova" deixa de contar como acontecimento, no aprendizado, na escolha e na medida. "Outro motivo", '
        '"não '
        'declarado" e o que não foi lido continuam contando.',
        "nao_serve_correcoes": "Em pelo menos um dos três conjuntos, a leitura ficou abaixo dos 80% da regra. Por "
        "isso a "
        "classificação não é usada em nenhum: o exercício de 2012 sai inteiro do aprendizado e da escolha, e a medida "
        "fica como estava.",
        "t2b": "### O que explicou o exercício de 2012",
        "de_2012": "As quedas anuais de 2012 foram: {anual}. Os trimestres de 2012 reapresentados para menos foram: "
        "{trimestre}.",
        "5_ou_mais": "5 ou mais",
        "classes_curtas": {m.NORMA: "por norma ou política contábil nova", m.ERRO: "por correção de erro",
                           m.OUTRO: "por outro motivo", m.NAO_DECLARADO: "sem o motivo declarado",
                           m.NAO_LIDO: "sem leitura"},
        "norma_33": "Das quedas anuais de 2012 por norma nova, {anual}. Dos trimestres por norma nova, {trimestre}.",
        "norma_33_verbo": ("citam na nota a norma de benefícios a empregados, o CPC 33 (R1)", "não a citam",
                           "cita na nota a norma de benefícios a empregados, o CPC 33 (R1)"),
        "norma_4": "Contando as quatro normas da lista abaixo: das quedas, {anual}; dos trimestres, {trimestre}.",
        "norma_4_verbo": ("citam pelo menos uma", "não citam nenhuma", "cita uma delas"),
        "normas": "**A causa mais comum de 2012** são as normas que a CVM mandou usar nos exercícios iniciados a "
        "partir de "
        "{dia}:",
        "norma": "- {cpc}, {tema}: [Deliberação CVM {n}, de 2012]({url})",
        "retrospectiva": 'O item 173 do CPC 33 (R1) manda usá-lo "de forma retrospectiva". Por isso as companhias '
        "refizeram os números de 2012, para comparar com os de 2013. Refazer o ano anterior por uma norma nova não é "
        "erro "
        "nem manipulação.",
        "t3": "## O que muda nas contagens",
        "p3": "Os acontecimentos que cada ficha usa, antes e depois da regra. A empresa-ano que deixa de contar "
        "continua "
        "na conta, sem o acontecimento.",
        "c3": ("Acontecimento", "Exercícios", "Empresa-anos", "Antes", "Deixaram de contar", "Depois"),
        "p3b": "Por exercício, depois da regra:",
        "t4": "## Cuidados",
        "cuidados": (
            "O motivo é o que a companhia escreveu. Ninguém conferiu se ele é verdadeiro.",
            '"Correção de erro" é um erro que a própria companhia diz ter corrigido. Um erro corrigido não prova '
            "manipulação.",
            "A leitura vê um documento por caso. Um motivo explicado em outro documento aparece como não declarado.",
            "Se mais de um trimestre do exercício caiu, só o primeiro foi lido.",
            "Quem lê é o agente de IA. Ele só põe o caso numa das classes da regra e guarda o trecho literal, a "
            "página e "
            "o número do documento. Esses trechos ficam no repositório privado, porque podem trazer nomes de pessoas.",
        ),
        "t5": "## Como refazer",
        "refaz": "Com o repositório privado ao lado: `python -m chiocca.v2.motivos contar`, `python -m "
        "chiocca.v2.acontecimentos` e `python -m chiocca.v2.motivos_textos`.",
    },
    "en": {
        "titulo": "# Why the numbers changed",
        "nota": "> Generated by `python -m chiocca.v2.motivos_textos` from "
        "[motivos_numeros.json]({r}motivos_numeros.json) "
        "and [acontecimentos_numeros.json]({r}acontecimentos_numeros.json). The reasons were read on {dias}, under the "
        "[reasons rule](reasons-rule.md), written and pushed before reading any case.",
        "abre": "A number filed with the CVM can change because of a real problem, because of a new accounting "
        "standard or "
        "only because of the form of the document. This page counts the reasons the companies themselves wrote, in two "
        'places: the field "Motivo de Reapresentação" (reason for refiling) of the annual statements (DFP) filed '
        'again, '
        "and the notes of the document that brought the corrected number. No signal, alert or ingredient of these "
        "companies entered the reading.",
        "mascara": 'Only counts come out. From 1 to 4 cases, "fewer than 5" appears. "Hidden" is a number of 5 or more '
        "that, in plain sight, would let one of those be worked out.",
        "t1": "## The annual statements filed again",
        "p1": "There are {casos} cases, with {documentos} documents. A case is a company evaluated in a fiscal year, "
        "from "
        "2012 to 2022, that filed that year's DFP again in the 12 months after the cutoff. The cutoff is four months "
        "after "
        "the fiscal year-end.",
        "exercicio": "Fiscal year",
        "casos": "Cases",
        "total": "Total",
        "lidos": "The reason could be read and classified in {x} of the cases{declarado}.",
        "mais_de_80": "more than 80%",
        "menos_de_80": "fewer than 80%",
        "declarado": " and was stated in {x}",
        "serve_dfp": 'As this is above the 80% of the rule, the class "form only" stops counting as a problem in the '
        'filing. "Reason not stated" and what was not read keep counting.',
        "nao_serve_dfp": "As this is below the 80% of the rule, the DFP filed again leaves the outcome entirely, in "
        "both "
        "periods.",
        "duas": "A program classified the same texts by words alone, for comparison. The two readings {concorda}; in "
        "{n} "
        "cases, the difference would change whether the case counts. The agent's reading is the one that holds.",
        "concorda": "agreed in {x} of the cases read",
        "discorda": "gave different classes in {n} cases",
        "t1b": "### What explained the 2022 DFPs filed again",
        "causa_maior": "**Most of the 2022 cases have the same cause:** the DFP came back because of the audit "
        "committee's "
        "summarized annual report, which was missing or was replaced. The reason mentions no change in any number.",
        "causa_menor": "**One cause repeats itself in 2022, but does not reach most of the cases:** the DFP came back "
        "because of the audit committee's summarized annual report, which was missing or was replaced. The reason "
        "mentions "
        "no change in any number.",
        "citam": 'Of the 2022 "form only" cases, {x}.',
        "citam_verbo": ("mention that report in the reason", "do not", "mentions that report in the reason"),
        "da_bolsa": "Of those that mention it, {x}.",
        "da_bolsa_verbo": ("also mention B3, the stock exchange", "do not", "also mentions B3, the stock exchange"),
        "quando": "These DFPs came back {x}.",
        "quando_verbo": ("from August to November 2023", "in other months"),
        "todos": ("all {a}",) * 2,
        "quase_todos": ("all {a}, except a few (fewer than 5)",) * 2,
        "uns_poucos": ("a few (fewer than 5) {a}",) * 2,
        "nenhum": ("none {a}",) * 2,
        "partes": "{x} {a} and {y} {b}",
        "sem_dizer": ("some {a}, and some {b}",) * 2,
        "todas_quando": "all {a}",
        "quase_todas_quando": "{a}, except a few (fewer than 5)",
        "partes_quando": "{x} {a} and {y} {b}",
        "indice": "In the CVM's public index, counting every company with a December year-end, {x} of the {y} new "
        "filings "
        "of the 2022 DFP, in the 12 months after the cutoff, fell from August to November 2023.",
        "fonte_b3": "**The source of the requirement** is the Novo Mercado listing rules, by B3, in force since {dia} "
        '(article 22, paragraph 1): "The company must disclose, every year, a summarized report of the audit '
        'committee, '
        "covering the meetings held and the main subjects discussed, and highlighting the recommendations made by the "
        "committee to the company's board of directors.\" (Our translation from the Portuguese.)",
        "t2": "## The corrected number",
        "p2": "There are three sets of cases. In each case, the note to the statements of the document that brought "
        "the "
        "corrected number was read: the next fiscal year's DFP or the ITR of the same quarter of the next year.",
        "c2": ("Set", "Cases", "Read and classified", "With the reason stated", "The two readings agree",
               "The difference would change whether the case counts"),
        "serve_correcoes": 'In all three sets, the reading was above the 80% of the rule. So the class "new accounting '
        'standard or policy" stops counting as an event, in the learning, in the choice and in the measurement. '
        '"Another '
        'reason", "not stated" and what was not read keep counting.',
        "nao_serve_correcoes": "In at least one of the three sets, the reading was below the 80% of the rule. So the "
        "classification is used in none of them: fiscal year 2012 leaves the learning and the choice entirely, and the "
        "measurement stays as it was.",
        "t2b": "### What explained fiscal year 2012",
        "de_2012": "The 2012 annual falls were: {anual}. The 2012 quarters restated downward were: {trimestre}.",
        "5_ou_mais": "5 or more",
        "classes_curtas": {m.NORMA: "because of a new accounting standard or policy", m.ERRO: "to correct an error",
                           m.OUTRO: "for another reason", m.NAO_DECLARADO: "with no stated reason",
                           m.NAO_LIDO: "not read"},
        "norma_33": "Of the 2012 annual falls caused by a new standard, {anual}. Of the quarters caused by a new "
        "standard, "
        "{trimestre}.",
        "norma_33_verbo": ("mention in the note the employee-benefits standard, CPC 33 (R1)", "do not",
                           "mentions in the note the employee-benefits standard, CPC 33 (R1)"),
        "norma_4": "Counting the four standards listed below: of the falls, {anual}; of the quarters, {trimestre}.",
        "norma_4_verbo": ("mention at least one", "mention none", "mentions one of them"),
        "normas": "**The most common cause of 2012** is the standards the CVM ordered to be used in fiscal years "
        "beginning "
        "on or after {dia}:",
        "norma": "- {cpc}, {tema}: [CVM Deliberation {n}, of 2012]({url})",
        "retrospectiva": 'Item 173 of CPC 33 (R1) orders it to be used "retrospectively". So the companies redid the '
        '2012 '
        "numbers, to compare them with those of 2013. Redoing the prior year because of a new standard is neither an "
        "error "
        "nor manipulation.",
        "t3": "## What changes in the counts",
        "p3": "The events each card uses, before and after the rule. The company-year that stops counting stays in the "
        "count, without the event.",
        "c3": ("Event", "Fiscal years", "Company-years", "Before", "No longer count", "After"),
        "p3b": "By fiscal year, after the rule:",
        "t4": "## Cautions",
        "cuidados": (
            "The reason is what the company wrote. No one checked whether it is true.",
            '"Error correction" is an error the company itself says it corrected. A corrected error does not prove '
            "manipulation.",
            "The reading sees one document per case. A reason explained in another document appears as not stated.",
            "If more than one quarter of the fiscal year fell, only the first was read.",
            "The reader is the AI agent. It only puts the case in one of the classes of the rule and keeps the literal "
            "excerpt, the page and the document number. These excerpts stay in the private repository, because they "
            "may "
            "carry people's names.",
        ),
        "t5": "## How to redo it",
        "refaz": "With the private repository alongside: `python -m chiocca.v2.motivos contar`, `python -m "
        "chiocca.v2.acontecimentos` and `python -m chiocca.v2.motivos_textos`.",
    },
}  # fmt: skip


def _i(lang: str) -> int:
    return ("pt", "en").index(lang)


def valor(v: int | str, lang: str) -> str:
    """Um número ou a máscara dele, no idioma."""
    return MASCARAS[v][_i(lang)] if isinstance(v, str) else inteiro(v, lang)


def _tabela(cabecalho: Sequence[str], linhas: Sequence[Sequence[str]]) -> str:
    out = ["| " + " | ".join(cabecalho) + " |", "|" + "---|" * len(cabecalho)]
    return "\n".join([*out, *("| " + " | ".join(x) + " |" for x in linhas)])


def _por_exercicio(d: Mapping[str, Any], lang: str) -> str:
    """A tabela das classes: um exercício por linha, com os casos dele, e a dos totais no fim. "Não lido" só aparece se
    houve algum."""
    t, tabela, casos = TEXTOS[lang], d["por_exercicio"], {**d["casos_por_exercicio"], m.TOTAL: d["casos"]}
    colunas = [c for c in tabela[m.TOTAL] if c != m.NAO_LIDO or tabela[m.TOTAL][c] != 0]
    linhas = [[t["total"] if a == m.TOTAL else a, valor(casos[a], lang), *(valor(v[c], lang) for c in colunas)]
              for a, v in tabela.items()]  # fmt: skip
    return _tabela([t["exercicio"], t["casos"], *(m.NOMES[lang][c] for c in colunas)], linhas)


def _em_duas(partes: Mapping[str, int | str], verbos: Sequence[str], lang: str, feminino: bool = False) -> str:
    """Um total partido em dois, dito sem mostrar o que a máscara esconde: "todos citam, menos uns poucos". Os verbos
    são o dos que citam, o dos que não citam e o de um só."""
    t, (x, y), (a, b, um) = TEXTOS[lang], partes.values(), verbos
    if y == 0:
        return str(t["todos"][feminino]).format(a=a)
    if x == 0:
        return str(t["nenhum"][feminino]).format(a=um)
    if y == m.MENOS_DE_5 and x != m.MENOS_DE_5:
        return str(t["quase_todos"][feminino]).format(a=a)
    if x == m.MENOS_DE_5:
        return str(t["uns_poucos"][feminino]).format(a=a)
    if m.OCULTO in (x, y):
        return str(t["sem_dizer"][feminino]).format(a=a, b=b)
    return str(t["partes"]).format(x=valor(x, lang), y=valor(y, lang), a=a, b=b)


def _lidos(d: Mapping[str, Any], serve: bool, lang: str) -> str:
    """Quanto foi lido e quanto estava declarado; com um dos dois escondido, só de que lado dos 80% ficou."""
    t = TEXTOS[lang]
    parte, declarado = d["parte_lida"], d["parte_com_motivo_declarado"]
    x = pct(parte, lang) if parte is not None else str(t["mais_de_80" if serve else "menos_de_80"])
    fim = "" if declarado is None else str(t["declarado"]).format(x=pct(declarado, lang))
    return str(t["lidos"]).format(x=x, declarado=fim)


def _duas_leituras(d: Mapping[str, Any], lang: str) -> str:
    t, x = TEXTOS[lang], d["duas_leituras"]
    if x["parte_que_concorda"] is None:
        dito = str(t["discorda"]).format(n=valor(x["discordam"], lang))
    else:
        dito = str(t["concorda"]).format(x=pct(x["parte_que_concorda"], lang, 0))
    return str(t["duas"]).format(concorda=dito, n=valor(x["discordam_sobre_contar"], lang))


def _de_2022(d: Mapping[str, Any], lang: str) -> list[str]:
    """A causa comum das reentregas de 2022, com a fonte da exigência."""
    t = TEXTOS[lang]
    indice = d["indice_publico"]
    partes = [_em_duas(d["so_forma"], t["citam_verbo"], lang), _em_duas(d["dos_que_citam"], t["da_bolsa_verbo"], lang)]
    ditas = [str(t["citam"]).format(x=partes[0]), str(t["da_bolsa"]).format(x=partes[1])]
    return [
        str(t["t1b"]),
        str(t["causa_maior" if d["maior_parte_dos_casos"] else "causa_menor"]),
        " ".join([*ditas, _quando(d["entregas_dos_que_citam"], lang)]),
        str(t["indice"]).format(x=inteiro(indice["de_agosto_a_novembro_de_2023"], lang),
                                y=inteiro(indice["entregas_novas"], lang)),
        str(t["fonte_b3"]).format(dia=data("2018-01-02", lang)),
    ]  # fmt: skip


def _quando(partes: Mapping[str, int | str], lang: str) -> str:
    """Quando voltaram as DFPs que citam o comitê."""
    t, (x, y), (a, b) = TEXTOS[lang], partes.values(), TEXTOS[lang]["quando_verbo"]
    if y == 0:
        dito = str(t["todas_quando"]).format(a=a)
    elif y == m.MENOS_DE_5:
        dito = str(t["quase_todas_quando"]).format(a=a)
    elif isinstance(x, int) and isinstance(y, int):
        dito = str(t["partes_quando"]).format(x=inteiro(x, lang), y=inteiro(y, lang), a=a, b=b)
    else:
        dito = str(t["sem_dizer"][True]).format(a=a, b=b)
    return str(t["quando"]).format(x=dito)


def _classes_do_ano(linha: Mapping[str, int | str], lang: str) -> str:
    """As classes de um exercício numa frase; ali, o número oculto é dito pelo que se sabe dele: 5 ou mais."""
    curtas, oculto = TEXTOS[lang]["classes_curtas"], str(TEXTOS[lang]["5_ou_mais"])
    ditas = [f"{oculto if n == m.OCULTO else valor(n, lang)} {curtas[c]}" for c, n in linha.items() if n != 0]
    e = " e " if lang == "pt" else " and "
    return e.join([", ".join(ditas[:-1]), ditas[-1]]) if len(ditas) > 1 else ditas[0]


def _de_2012(d: Mapping[str, Any], lang: str) -> list[str]:
    """A causa comum de 2012, com as normas e a fonte de cada uma."""
    t, causa = TEXTOS[lang], d["causa_de_2012"]
    linhas = {c: d["numero_corrigido"]["conjuntos"][c]["por_exercicio"][str(m.REFEITO)]
              for c in (m.ANUAL, m.TRIMESTRE_ANTES)}  # fmt: skip
    ditas = [
        str(t[frase]).format(**{nome: _em_duas(causa[c][conta], t[frase + "_verbo"], lang, c == m.ANUAL)
                                for nome, c in (("anual", m.ANUAL), ("trimestre", m.TRIMESTRE_ANTES))})
        for frase, conta in (("norma_33", "citam_a_de_beneficios_a_empregados"), ("norma_4", "citam_uma_das_quatro"))
    ]  # fmt: skip
    return [
        str(t["t2b"]),
        str(t["de_2012"]).format(anual=_classes_do_ano(linhas[m.ANUAL], lang),
                                 trimestre=_classes_do_ano(linhas[m.TRIMESTRE_ANTES], lang)),
        " ".join(ditas),
        str(t["normas"]).format(dia=data("2013-01-01", lang)),
        "\n".join(str(t["norma"]).format(cpc=cpc, tema=tema[_i(lang)], n=n, url=CVM.format(n=n))
                  for n, cpc, tema in NORMAS),
        str(t["retrospectiva"]),
    ]  # fmt: skip


def _correcoes(d: Mapping[str, Any], lang: str) -> list[str]:
    t, e = TEXTOS[lang], d["numero_corrigido"]
    resumo = []
    for c, r in e["conjuntos"].items():
        x = r["duas_leituras"]
        lida = str(t["mais_de_80"]) if r["parte_lida"] is None else pct(r["parte_lida"], lang)
        resumo.append([
            CONJUNTOS[c][_i(lang)], inteiro(r["casos"], lang), lida, _parte(r["parte_com_motivo_declarado"], lang),
            _parte(x["parte_que_concorda"], lang, 0), valor(x["discordam_sobre_contar"], lang),
        ])  # fmt: skip
    tabelas = [b for c, r in e["conjuntos"].items()
               for b in (f"### {CONJUNTOS[c][_i(lang)]}", _por_exercicio(r, lang))]  # fmt: skip
    return [str(t["t2"]), str(t["p2"]), _tabela(t["c2"], resumo),
            str(t["serve_correcoes" if e["serve"] else "nao_serve_correcoes"]), *tabelas]  # fmt: skip


def _parte(x: float | None, lang: str, casas: int = 1) -> str:
    return MASCARAS[m.OCULTO][_i(lang)] if x is None else pct(x, lang, casas)


def _contagens(a: Mapping[str, Any], lang: str) -> list[str]:
    """Os acontecimentos de cada ficha, antes e depois da regra, por período e por exercício."""
    t = TEXTOS[lang]
    linhas = [[nome[_i(lang)], p.replace("-", " a " if lang == "pt" else " to "), inteiro(x["empresa_anos"], lang),
               valor(x["antes"], lang), valor(x["sairam"], lang), valor(x["acontecimentos"], lang)]
              for d, nome in DESFECHOS.items() for p, x in a[d]["periodos"].items()]  # fmt: skip
    com_serie = {
        d: nome for d, nome in {**DESFECHOS, ac.ANUAL: _QUEDA}.items() if "acontecimentos_por_exercicio" in a[d]
    }
    anos = sorted({k for d in com_serie for k in a[d]["acontecimentos_por_exercicio"]})
    serie = [[k, *(valor(a[d]["acontecimentos_por_exercicio"].get(k, "–"), lang) if k in
                   a[d]["acontecimentos_por_exercicio"] else "–" for d in com_serie)] for k in anos]  # fmt: skip
    return [str(t["t3"]), str(t["p3"]), _tabela(t["c3"], linhas), str(t["p3b"]),
            _tabela([t["exercicio"], *(n[_i(lang)] for n in com_serie.values())], serie)]  # fmt: skip


_QUEDA = ("Queda na republicação anual", "Fall in the annual restatement")


def confere(d: Mapping[str, Any], a: Mapping[str, Any]) -> None:
    """Os dois JSON têm de vir das mesmas leituras e da mesma decisão dos 80%."""
    for qual, onde in (("dfp", "dfp_entregue_de_novo"), ("correcoes", "numero_corrigido")):
        if d["leituras"][qual]["sha256"] != a["leituras"][qual]["sha256"]:
            raise ValueError(f"motivos: os dois JSON não vêm da mesma leitura ({qual})")
        if d[onde]["serve"] != a["leituras"][qual]["serve"]:
            raise ValueError(f"motivos: os dois JSON não dizem o mesmo sobre os 80% ({qual})")
    for c in (m.ANUAL, m.TRIMESTRE_ANTES):
        linha = d["numero_corrigido"]["conjuntos"][c]["por_exercicio"][str(m.REFEITO)]
        norma = linha[m.NORMA]
        if not isinstance(norma, int) or any(isinstance(n, int) and n > norma for n in linha.values()):
            raise ValueError(f"motivos: a norma nova não é a causa mais comum de 2012 ({c}), e o texto diz que é")


def documento(d: Mapping[str, Any], a: Mapping[str, Any], lang: str) -> str:
    confere(d, a)
    t, dfp = TEXTOS[lang], d["dfp_entregue_de_novo"]
    dias = (" e " if lang == "pt" else " and ").join(data(x, lang) for x in LIDOS_EM)
    blocos = [
        str(t["titulo"]), str(t["nota"]).format(r="" if lang == "pt" else "../", dias=dias), str(t["abre"]),
        str(t["mascara"]),
        str(t["t1"]),
        str(t["p1"]).format(casos=inteiro(dfp["casos"], lang), documentos=inteiro(dfp["documentos"], lang)),
        _por_exercicio(dfp, lang),
        " ".join([_lidos(dfp, dfp["serve"], lang), str(t["serve_dfp" if dfp["serve"] else "nao_serve_dfp"])]),
        _duas_leituras(dfp, lang), *_de_2022(d["causa_de_2022"], lang),
        *_correcoes(d, lang), *_de_2012(d, lang), *_contagens(a, lang),
        str(t["t4"]), "\n".join(f"- {x}" for x in t["cuidados"]), str(t["t5"]), str(t["refaz"]),
    ]  # fmt: skip
    return "\n\n".join(blocos) + "\n"


def documentos() -> dict[Path, str]:
    d, a = (json.loads(p.read_text(encoding="utf-8")) for p in (m.DESTINO, ac.DESTINO))
    return {p: documento(d, a, lang) for lang, p in DESTINOS.items()}


def main() -> int:
    for caminho, texto in documentos().items():
        caminho.write_text(texto, encoding="utf-8")
        print(f"gravado: {caminho.relative_to(RAIZ)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
