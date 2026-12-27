"""O documento dos dados novos, PT e EN, gerado dos JSON da contagem (item 5 da decisão de Roberto de 25/12/2026).

Lê `docs/dados_novos_numeros.json` (de `python -m chiocca.v2.dados_novos`) e `docs/dados_novos_notas.json` (de
`python -m chiocca.v2.dados_novos_notas`) e escreve `docs/dados-novos.md` e `docs/en/new-data.md`. Nenhum número é
escrito à mão: um teste confere que os documentos são exatamente os que saem daqui.

    python -m chiocca.v2.dados_novos_textos
"""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from chiocca.base import RAIZ
from chiocca.formato import data, decimal, inteiro, pct
from chiocca.v2 import dados_novos as dn
from chiocca.v2 import dados_novos_notas as notas

DESTINOS = {"pt": RAIZ / "docs" / "dados-novos.md", "en": RAIZ / "docs" / "en" / "new-data.md"}
DIA = "2026-12-25"
NOVO, ANUAL = "itr_reapresentado_para_menos", "republicacao_anual_para_menos"
DEPOIS = {
    "itr_reapresentado_para_menos": ("ITR reapresentado para menos", "Quarterly report restated downward"),
    "itr_reapresentado": ("ITR reapresentado, para menos ou para mais", "Quarterly report restated, down or up"),
    "itr_reapresentado_sem_republicacao_anual": (
        "ITR reapresentado, sem republicação anual do mesmo exercício",
        "Quarterly report restated, with no annual restatement of the same fiscal year",
    ),
    "dfp_reentregue": ("DFP entregue de novo", "Annual statements filed again"),
    "itr_reentregue": ("ITR entregue de novo", "Quarterly report filed again"),
    "dfp_seguinte_atrasada": ("A DFP seguinte atrasada", "The next annual statements late"),
    "itr_seguinte_atrasado": ("Um ITR do exercício seguinte atrasado", "A quarterly report of the next year late"),
    "troca_de_firma": ("Troca da firma de auditoria", "Change of audit firm"),
    "troca_de_firma_antes_do_rodizio": (
        "Troca da firma de auditoria antes do rodízio",
        "Change of audit firm before the mandatory rotation",
    ),
    "aviso_de_refazimento": ("Aviso de refazimento das demonstrações", "Notice of a restatement"),
    "aviso_de_adiamento": ("Aviso de adiamento da entrega", "Notice of a delayed filing"),
    "aviso_de_mudanca_de_data": ("Aviso de mudança da data", "Notice of a changed date"),
    "aviso_de_troca_de_auditor": ("Aviso de troca de auditor", "Notice of an auditor change"),
}
ATE = {
    "atraso": ("DFP ou ITR do exercício atrasado", "Annual or quarterly report of the year late"),
    "reentrega": ("DFP ou ITR do exercício entregue de novo", "Annual or quarterly report of the year filed again"),
    **{k: DEPOIS[k] for k in ("troca_de_firma", "troca_de_firma_antes_do_rodizio", "aviso_de_refazimento",
                              "aviso_de_adiamento", "aviso_de_mudanca_de_data", "aviso_de_troca_de_auditor")},
}  # fmt: skip
COMPARAR = {
    "republicacao_anual_para_menos": (
        "Para comparar: a republicação anual para menos, já usada",
        "For comparison: the annual restatement downward, already used",
    )
}
MASCARAS = {dn.MENOS_DE_5: ("menos de 5", "fewer than 5"), dn.OCULTO: ("oculto", "hidden")}
DESFECHOS = {
    "trimestre_para_menos": ("Trimestre reapresentado para menos", "Quarter restated downward"),
    "problema_no_documento": ("Problema no documento", "Problem in the filing"),
}
PARTES = {
    "dfp_reentregue": ("a DFP entregue de novo", "the DFP filed again"),
    "dfp_seguinte_atrasada": ("a DFP seguinte com atraso", "the next DFP late"),
    "itr_seguinte_atrasado": ("um ITR do exercício seguinte com atraso", "an ITR of the next fiscal year late"),
    "aviso_de_refazimento": ("um aviso de refazimento", "a notice of a restatement"),
    "aviso_de_adiamento": ("um aviso de adiamento", "a notice of a delay"),
}
LEITURA = {  # as linhas da tabela das notas explicativas
    "guardadas": ("Notas baixadas do site da CVM", "Notes downloaded from the CVM website"),
    "lidas": ("Com o texto lido", "With the text read"),
    "com_a_nota_de_partes_relacionadas": (
        "Com a nota de partes relacionadas encontrada",
        "With the related-party note found",
    ),
    "com_mencao_a_risco_sacado": ("Com menção a risco sacado", "With a mention of supplier finance"),
}
COBERTURA = {  # a coluna da cobertura e de que contagem ela sai
    "itr_reapresentado": ("Com trimestre comparável", "With a comparable quarter"),
    "dfp_seguinte_atrasada": ("Com a DFP seguinte", "With the next annual statements"),
    "itr_seguinte_atrasado": ("Com ITR do exercício seguinte", "With quarterly reports of the next year"),
    "troca_de_firma": ("Com a firma de auditoria nos dois anos", "With the audit firm in both years"),
}
POR_ANO = {  # as colunas da tabela dos acontecimentos por exercício
    "itr_reapresentado_para_menos": ("ITR para menos", "Quarterly, downward"),
    "dfp_reentregue": ("DFP de novo", "Annual, again"),
    "dfp_seguinte_atrasada": ("DFP seguinte atrasada", "Next annual late"),
    "itr_seguinte_atrasado": ("ITR seguinte atrasado", "Next quarterly late"),
    "troca_de_firma_antes_do_rodizio": ("Troca de firma antes do rodízio", "Firm change before rotation"),
    "aviso_de_refazimento": ("Aviso de refazimento", "Notice: restatement"),
    "aviso_de_adiamento": ("Aviso de adiamento", "Notice: delayed"),
}

TEXTOS = {
    "pt": {
        "titulo": "# Dados novos: o que mais há nos registros da CVM",
        "aviso": "> Só contagem, feita em {dia}. Nenhum alerta, sinal ou candidata do Chiocca foi cruzado com nada "
        "daqui, e nenhuma companhia ou pessoa é citada. Contagens de 1 a 4 acontecimentos aparecem como \"menos de "
        "5\"; \"oculto\" é um número de 5 ou mais escondido para o de 1 a 4 não sair pela diferença.",
        "abre": "Os testes do Chiocca já usaram muito o balanço anual. Por decisão de Roberto de {dia}, esta página "
        "conta o que há em fontes da CVM que ele ainda não usa: quantos acontecimentos cada uma tem, em que "
        "exercícios, e de que tamanho um efeito teria de ser para um teste conseguir vê-lo.",
        "universo": "A conta é feita nas {n} empresa-anos (uma companhia num exercício) das {c} companhias não "
        "financeiras avaliadas no estudo 1, de 2010 a 2022. Nenhum arquivo de demonstrações de 2024 em diante foi "
        "aberto, e só entrou o que foi entregue até 31/12/2024. DFP são as demonstrações anuais; ITR, as de cada "
        "trimestre; FCA, o cadastro que a companhia entrega todo ano, com a firma de auditoria.",
        "resumo": "**Em resumo:** o acontecimento novo mais útil para um teste é o trimestre reapresentado para menos, "
        "porque é uma correção de números. São {q} empresa-anos, contra {a} da republicação anual, e a maior parte não "
        "é a mesma. Em 2018 a 2022, um teste com ele veria uma diferença de {x} vezes; com a republicação anual, de "
        "{y}.",
        "t1": "## 1. O que aconteceu depois do corte",
        "p1": "O corte é o dia em que o alerta seria dado, quatro meses depois do fim do exercício: 30 de abril, para "
        "quem fecha em dezembro. A tabela conta o que aconteceu nos 12 meses seguintes. É o que poderia servir para "
        "medir se um alerta acerta.",
        "c1": ["Acontecimento", "Empresa-anos com o dado", "2010 a 2022", "2010 a 2016", "2018 a 2022",
               "Menor diferença visível em 2018 a 2022"],
        "l1": "A última coluna supõe 10% das companhias em alerta. \"{x} vezes\" quer dizer: a frequência do "
        "acontecimento entre as companhias em alerta teria de ser {x} vezes a das outras para o teste do laboratório "
        "ver a ligação 8 vezes em 10. Quanto menor o número, melhor o dado para um teste. A conta trata cada "
        "empresa-ano como independente; como a mesma companhia aparece em vários anos, a diferença necessária é um "
        "pouco maior.",
        "vezes": "{x} vezes",
        "t2": "## 2. As reapresentações dos trimestres",
        "p2": "Cada ITR traz, ao lado do trimestre, o mesmo trimestre do ano anterior. Se esse número não é o que a "
        "companhia tinha entregado um ano antes, ela o reapresentou. Vale a mesma regra das republicações anuais: "
        "diferença acima de R$ 1.000 e de 1% do ativo total no lucro ou no patrimônio.",
        "p2b": "Foram {pares} trimestres com o ITR do ano seguinte. Em {comparado} deu para comparar: {duas} com o "
        "lucro e o patrimônio, {lucro} só com o lucro e {patrimonio} só com o patrimônio. Ficaram fora {posterior}, "
        "porque a única versão guardada pela CVM é posterior ao ITR do ano seguinte, e {sem}, sem conta comparável.",
        "p2c": "Nas empresa-anos com algum trimestre reapresentado, {queda} tiveram queda do lucro ou do patrimônio, "
        "{aumento} só aumento e {escala} erro de escala (tudo mudou exatamente mil vezes).",
        "p2d": "**Repetem as republicações anuais? Não.** Nas {n} empresa-anos em que dá para ver as duas, {itr} "
        "reapresentaram algum trimestre, {ano} republicaram o ano e {dois} fizeram as duas coisas: {parte} das "
        "primeiras e {parte_ano} das segundas. A regra escrita antes de contar chamava de \"quase as mesmas\" a partir "
        "de {limite}. Só com as quedas, são {itr_q}, {ano_q} e {dois_q}: {parte_q} e {parte_ano_q}. Então o ITR é um "
        "acontecimento novo, que ainda não foi usado em nenhum teste.",
        "t3": "## 3. Por exercício",
        "p3": "Primeiro, em quantas empresa-anos dá para ver cada dado. Os outros dados (as entregas da própria DFP e "
        "os avisos) existem para todas. Não há ITR de 2010 nos arquivos da CVM.",
        "ano": "Exercício",
        "todas": "Avaliadas",
        "p3b": "Depois, quantas tiveram o acontecimento nos 12 meses seguintes ao corte.",
        "t4": "## 4. O que já se sabia no dia do corte",
        "p4": "Os mesmos dados também existem antes do corte. É o que poderia servir de sinal, sem usar nada "
        "posterior. A troca de firma só conta aqui se o FCA que a mostra foi entregue até o corte.",
        "c4": ["Até o corte", "Empresa-anos com o dado", "2010 a 2022", "2010 a 2016", "2018 a 2022"],
        "p4b": "Em todas as companhias, e não só nas avaliadas, o FCA mostra {trocas} trocas de firma, {cedo} delas "
        "antes do rodízio (menos de {casa} anos de casa). Nos avisos ao mercado, pelo assunto: {refazimento} de "
        "refazimento ({refazimento_c} companhias), {adiamento} de adiamento ({adiamento_c}), {mudanca_de_data} de "
        "mudança de data ({mudanca_de_data_c}) e {troca_de_auditor} de troca de auditor ({troca_de_auditor_c}).",
        "t5": "## 5. Dois desfechos novos",
        "p5": "Um desfecho é o que se usa para medir se um alerta acerta. Cada um serve para uma medida só: depois "
        "dela, está gasto. Destes dados saem dois. Quando a conta foi feita, em 25/12/2026, nenhum dos dois tinha sido "
        "medido contra nada. O problema no documento foi medido em 26/12/2026 "
        "([BR-EXP-007](laboratorio/brasil/relatorios/BR-EXP-007-v2.md)): o de 2018 a 2022 está gasto. O trimestre "
        "reapresentado para menos foi medido no mesmo dia "
        "([BR-EXP-006](laboratorio/brasil/relatorios/BR-EXP-006-v2.md)), e o de 2018 a 2022 também está gasto.",
        "p5a": "- **O trimestre reapresentado para menos:** algum trimestre do exercício tem o lucro ou o patrimônio "
        "diminuído no ITR do ano seguinte.\n- **O problema no documento:** nos 12 meses depois do corte, qualquer uma "
        "de cinco coisas: {partes}. O ITR entregue de novo fica fora, porque a CVM só guarda a última versão dele, e "
        "um sinal feito com o ITR não teria o número da época.",
        "p5b": "Nos dois, quem republicou o ano inteiro sai da conta, porque a republicação anual já foi usada "
        "(decisão de Roberto de {dia}).",
        "p5c": "Os dois são diferentes: nas {n} empresa-anos em que dá para ver ambos, {t} têm o trimestre para menos, "
        "{d} têm o problema no documento e {b} têm os dois.",
        "t6": "## 6. As notas explicativas: quanto o Chiocca consegue ler",
        "p6": "As notas trazem o que os quadros do balanço não mostram, como os negócios com partes relacionadas (os "
        "donos, os administradores e as outras empresas do grupo) e o risco sacado, o financiamento de compras por "
        "bancos. Antes de usá-las num teste, é preciso saber quanto o leitor do Chiocca consegue ler. Foram sorteadas "
        "{n} das {populacao} DFPs avaliadas, com a regra e a semente do sorteio enviadas antes dele. Nenhuma foi "
        "trocada depois.",
        "c6": ["O que se conseguiu", "DFPs da amostra", "Parte", "Em todas as avaliadas, deve ficar entre"],
        "c6b": ["Exercícios", "DFPs da amostra", "Com o texto lido", "Com a nota de partes relacionadas encontrada"],
        "p6b": "A última coluna é o intervalo de 95%: a parte de verdade, em todas as {populacao}, deve estar ali. A "
        "conta mede quanto o leitor alcança, e não se ele acerta: ninguém conferiu à mão o que ele achou. A menção a "
        "risco sacado conta também quem só escreve que não o usa ({negada}).",
        "p6c": "Das {lidas} lidas, {sem} ficaram sem a nota de partes relacionadas. Em {expressao} delas o texto fala "
        "em partes relacionadas: a nota deve existir, e o leitor não a reconheceu. Em {ilegivel}, o arquivo troca as "
        "letras, o texto sai ilegível, e o leitor não percebe. Nas outras, a expressão não aparece.",
        "p6d": "Nas {com} com a nota, o leitor acha trechos sobre o valor das operações em {montante}, sobre os saldos "
        "em {saldos}, sobre prazos, juros e outras condições em {termos_e_condicoes} e sobre garantias em {garantias}. "
        "Ele entrega o trecho, e não um número pronto para a conta de um sinal.",
        "p6e": "Se as notas das {empresa_anos} empresa-anos de 2018 a 2022 do desfecho do trimestre (seção 5) fossem "
        "todas baixadas e lidas na mesma proporção, sobrariam cerca de {k} acontecimentos, e um teste veria uma "
        "diferença de {x} vezes. Sem as notas, vê uma de {y}. Baixar mais notas para um sinal dependia do resultado "
        "das fichas (decisão de Roberto de 25/12/2026). Em 26/12/2026, depois dele, Roberto decidiu não baixar mais "
        "notas.",
        "t7": "## 7. Cuidados",
        "cuidados": [
            "Nada disso prova irregularidade. Uma companhia reapresenta, atrasa ou troca de auditor por muitos "
            "motivos, e uma regra contábil nova também muda o comparativo.",
            "A CVM guarda só a última versão de cada ITR. Uma correção feita por uma versão nova do próprio ITR não "
            "aparece na reapresentação: ela é contada na reentrega.",
            "A correção de um trimestre pode já estar na DFP daquele ano, entregue antes do corte.",
            "O arquivo do ITR de 2018 não traz o patrimônio do ano anterior em parte das companhias. Por isso a "
            "comparação com as duas contas cai para {p2017} nos trimestres de 2017 e {p2018} nos de 2018; nos outros "
            "anos, vai de {pmin} a {pmax}.",
            "{r2022} companhias entregaram de novo a DFP de 2022 depois do corte, mais que em qualquer outro "
            "exercício. Não sabemos por quê.",
            "O atraso segue os prazos da CVM, com os adiamentos de 2020 e {folga} dias de folga. Um trimestre que "
            "venceu antes de a companhia se registrar não conta como atraso.",
            "O rodízio é a troca da firma de auditoria que a CVM obriga, em geral a cada cinco anos. O tempo de casa "
            "sai da data de início que a companhia declara no FCA.",
            "Do FCA de cada ano, a CVM também guarda só a última versão. Se ela é posterior ao corte, a troca que ela "
            "mostra não conta como já sabida, mesmo que uma versão anterior a mostrasse.",
            "O aviso é classificado pelo assunto, sem ler o texto. Um assunto vago fica fora.",
            "O parecer do auditor ficou fora, por decisão de Roberto (achado BR-21).",
        ],
        "t8": "## 8. Como refazer",
        "refaz": "`python -m chiocca.v2.dados_novos --privados PASTA` conta e grava "
        "[`dados_novos_numeros.json`]({r}dados_novos_numeros.json); `python -m chiocca.v2.dados_novos_notas contar "
        "--privados PASTA` lê as notas guardadas e grava [`dados_novos_notas.json`]({r}dados_novos_notas.json), com a "
        "lista das DFPs sorteadas; `python -m chiocca.v2.dados_novos_textos` escreve esta página. As regras estão no "
        "começo de `chiocca/v2/dados_novos.py` e de `chiocca/v2/dados_novos_notas.py`. O ITR, a DFP e as datas de "
        "entrega estão, sem nomes de pessoas, no ramo `dados-brutos`. A firma de auditoria, os avisos e as notas ficam "
        "só no repositório privado, porque os arquivos trazem nomes: essa parte só se refaz com eles.",
    },
    "en": {
        "titulo": "# New data: what else the CVM's records hold",
        "aviso": "> Counts only, made on {dia}. No Chiocca alert, signal or candidate was crossed with anything here, "
        "and no company or person is named. Counts of 1 to 4 events appear as \"fewer than 5\"; \"hidden\" is a number "
        "of 5 or more hidden so that the one from 1 to 4 cannot be worked out by subtraction.",
        "abre": "Chiocca's tests have already used the annual statements a lot. By Roberto's decision of {dia}, this "
        "page counts what there is in CVM sources it does not use yet: how many events each one has, in which fiscal "
        "years, and how large an effect would have to be for a test to see it.",
        "universo": "The count covers the {n} company-years (one company in one fiscal year) of the {c} non-financial "
        "companies evaluated in study 1, from 2010 to 2022. No statements file from 2024 on was opened, and only what "
        "was filed by 2024-12-31 was used. DFP are the annual statements; ITR, those of each quarter; FCA, the "
        "registration form each company files every year, with its audit firm.",
        "resumo": "**In short:** the new event most useful for a test is the quarter restated downward, because it is "
        "a correction of numbers. There are {q} company-years, against {a} for the annual restatement, and most are "
        "not the same ones. In 2018 to 2022, a test with it would see a difference of {x} times; with the annual "
        "restatement, of {y}.",
        "t1": "## 1. What happened after the cutoff",
        "p1": "The cutoff is the day the alert would be given, four months after the fiscal year-end: April 30 for "
        "those that close in December. The table counts what happened in the following 12 months. It is what could be "
        "used to measure whether an alert is right.",
        "c1": ["Event", "Company-years with the data", "2010 to 2022", "2010 to 2016", "2018 to 2022",
               "Smallest visible difference in 2018 to 2022"],
        "l1": "The last column assumes 10% of the companies in alert. \"{x} times\" means: the event would have to be "
        "{x} times as frequent among the companies in alert as among the others for the lab's test to see the link 8 "
        "times in 10. The smaller the number, the better the data for a test. The calculation treats each company-year "
        "as independent; since the same company appears in several years, the difference needed is somewhat larger.",
        "vezes": "{x} times",
        "t2": "## 2. The restated quarters",
        "p2": "Each quarterly report (ITR) shows, beside the quarter, the same quarter of the year before. If that "
        "number is not the one the company had filed a year earlier, the company restated it. The rule is the one used "
        "for the annual restatements: a difference above R$1,000 and 1% of total assets in net income or in equity.",
        "p2b": "There were {pares} quarters with the next year's ITR. In {comparado} the comparison was possible: "
        "{duas} with net income and equity, {lucro} with net income only and {patrimonio} with equity only. Left out "
        "were {posterior}, because the only version the CVM keeps is later than the next year's ITR, and {sem}, with "
        "no comparable account.",
        "p2c": "Among the company-years with some quarter restated, {queda} had net income or equity fall, {aumento} "
        "only rise and {escala} a scale error (everything changed exactly a thousand times).",
        "p2d": "**Do they repeat the annual restatements? No.** In the {n} company-years where both can be seen, {itr} "
        "restated some quarter, {ano} restated the year and {dois} did both: {parte} of the former and {parte_ano} of "
        "the latter. The rule written before counting called them \"almost the same\" from {limite} on. With falls "
        "only, they are {itr_q}, {ano_q} and {dois_q}: {parte_q} and {parte_ano_q}. So the ITR is a new event, not yet "
        "used in any test.",
        "t3": "## 3. By fiscal year",
        "p3": "First, in how many company-years each piece of data can be seen. The others (the filings of the annual "
        "statements themselves and the notices) exist for all. There is no 2010 ITR in the CVM's files.",
        "ano": "Fiscal year",
        "todas": "Evaluated",
        "p3b": "Then, how many had the event in the 12 months after the cutoff.",
        "t4": "## 4. What was already known on the cutoff day",
        "p4": "The same data also exist before the cutoff. It is what could be used as a signal, without anything "
        "later. A change of audit firm counts here only if the FCA that shows it was filed by the cutoff.",
        "c4": ["Up to the cutoff", "Company-years with the data", "2010 to 2022", "2010 to 2016", "2018 to 2022"],
        "p4b": "Across all companies, not only those evaluated, the FCA shows {trocas} changes of audit firm, {cedo} "
        "of them before the mandatory rotation (less than {casa} years in the job). In the market notices, by subject: "
        "{refazimento} about a restatement ({refazimento_c} companies), {adiamento} about a delay "
        "({adiamento_c}), {mudanca_de_data} about a changed date ({mudanca_de_data_c}) and {troca_de_auditor} about an "
        "auditor change ({troca_de_auditor_c}).",
        "t5": "## 5. Two new outcomes",
        "p5": "An outcome is what is used to measure whether an alert is right. Each one serves for a single "
        "measurement: after it, it is spent. Two come out of these data. When the count was made, on 2026-12-25, "
        "neither had been measured against anything. The problem in the filing was measured on 2026-12-26 "
        "([BR-EXP-007](lab/brazil/reports/BR-EXP-007-v2.md)): that of 2018 to 2022 is spent. The quarter restated "
        "downward was measured on the same day ([BR-EXP-006](lab/brazil/reports/BR-EXP-006-v2.md)), and that of 2018 "
        "to 2022 is spent too.",
        "p5a": "- **The quarter restated downward:** some quarter of the fiscal year has its net income or equity "
        "reduced in the next year's ITR.\n- **The problem in the filing:** in the 12 months after the cutoff, any of "
        "five things: {partes}. The ITR filed again is left out, because the CVM keeps only its last version, and a "
        "signal made with the ITR would not have the number of the time.",
        "p5b": "In both, whoever restated the whole year leaves the count, because the annual restatement has already "
        "been used (Roberto's decision of {dia}).",
        "p5c": "The two are different: in the {n} company-years where both can be seen, {t} have the quarter "
        "downward, {d} have the problem in the filing and {b} have both.",
        "t6": "## 6. The notes to the statements: how much Chiocca can read",
        "p6": "The notes carry what the statement tables do not show, such as business with related parties (the "
        "owners, the managers and the other companies of the group) and supplier finance, the financing of purchases "
        "by banks. Before using them in a test, one has to know how much Chiocca's reader can read. {n} of the "
        "{populacao} evaluated annual filings were drawn, with the rule and the seed of the draw sent before it. None "
        "was replaced afterwards.",
        "c6": ["What was achieved", "Filings in the sample", "Share", "Across all evaluated, likely between"],
        "c6b": ["Fiscal years", "Filings in the sample", "With the text read", "With the related-party note found"],
        "p6b": "The last column is the 95% interval: the true share, across all {populacao}, is likely to be in it. "
        "The count measures how far the reader reaches, not whether it is right: nobody checked by hand what it "
        "found. The mention of supplier finance also counts those that only write that they do not use it ({negada}).",
        "p6c": "Of the {lidas} read, {sem} were left without the related-party note. In {expressao} of them the text "
        "mentions related parties: the note probably exists, and the reader did not recognize it. In {ilegivel}, the "
        "file scrambles the letters, the text comes out unreadable, and the reader does not notice. In the others, the "
        "expression does not appear.",
        "p6d": "In the {com} with the note, the reader finds passages about the amount of the transactions in "
        "{montante}, about the balances in {saldos}, about terms, interest and other conditions in "
        "{termos_e_condicoes} and about guarantees in {garantias}. It returns the passage, not a number ready for the "
        "calculation of a signal.",
        "p6e": "If the notes of the {empresa_anos} company-years from 2018 to 2022 of the quarter outcome (section 5) "
        "were all downloaded and read in the same proportion, about {k} events would be left, and a test would see a "
        "difference of {x} times. Without the notes, it sees one of {y}. Downloading more notes for a signal "
        "depended on the result of the cards (Roberto's decision of 2026-12-25). On 2026-12-26, after it, Roberto "
        "decided to download no more notes.",
        "t7": "## 7. Cautions",
        "cuidados": [
            "None of this proves an irregularity. A company restates, files late or changes auditor for many reasons, "
            "and a new accounting rule also changes the comparative figures.",
            "The CVM keeps only the last version of each ITR. A correction made through a new version of the ITR "
            "itself does not show up as a restatement: it is counted as a new filing.",
            "The correction of a quarter may already be in that year's DFP, filed before the cutoff.",
            "The 2018 ITR file lacks the previous year's equity for part of the companies. So the comparison with both "
            "accounts drops to {p2017} for the quarters of 2017 and {p2018} for those of 2018; in the other years it "
            "ranges from {pmin} to {pmax}.",
            "{r2022} companies filed the 2022 DFP again after the cutoff, more than in any other fiscal year. We do "
            "not know why.",
            "Lateness follows the CVM's deadlines, with the 2020 extensions and {folga} days of slack. A quarter that "
            "fell due before the company was registered does not count as late.",
            "The rotation is the change of audit firm the CVM requires, as a rule every five years. The time in the "
            "job comes from the start date the company declares in the FCA.",
            "Of each year's FCA, too, the CVM keeps only the last version. If it is later than the cutoff, the change "
            "it shows does not count as already known, even if an earlier version showed it.",
            "Notices are classified by their subject line, without reading the text. A vague subject is left out.",
            "The auditor's report was left out, by Roberto's decision (finding BR-21).",
        ],
        "t8": "## 8. How to redo it",
        "refaz": "`python -m chiocca.v2.dados_novos --privados FOLDER` counts and writes "
        "[`dados_novos_numeros.json`]({r}dados_novos_numeros.json); `python -m chiocca.v2.dados_novos_notas contar "
        "--privados FOLDER` reads the stored notes and writes [`dados_novos_notas.json`]({r}dados_novos_notas.json), "
        "with the list of the filings drawn; `python -m chiocca.v2.dados_novos_textos` writes this page. The rules are "
        "at the top of `chiocca/v2/dados_novos.py` and of `chiocca/v2/dados_novos_notas.py`. The ITR, the annual "
        "statements and the filing dates are, without people's names, in the `dados-brutos` branch. The audit firm, "
        "the notices and the notes stay only in the private repository, because those files carry names: that part can "
        "only be redone with them.",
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


def _visivel(j: Mapping[str, Any], lang: str) -> str:
    r = j["menor_razao_que_o_teste_veria"]
    return "–" if r is None else TEXTOS[lang]["vezes"].format(x=decimal(r, lang))  # type: ignore[attr-defined]


def _janelas(rotulo: str, r: Mapping[str, Any], lang: str, com_a_razao: bool) -> list[str]:
    j = r["janelas"]
    linha = [rotulo, inteiro(j["todos"]["empresa_anos"], lang), *(valor(j[k]["acontecimentos"], lang) for k in j)]
    return [*linha, _visivel(j["2018-2022"], lang)] if com_a_razao else linha


def _reapresentacoes(d: Mapping[str, Any], lang: str) -> list[str]:
    t, itr = TEXTOS[lang], d["itr"]
    tr, g = itr["trimestres"], itr["grupos_na_empresa_ano"]
    todas, queda = itr["com_a_republicacao_anual"]["todas"], itr["com_a_republicacao_anual"]["queda"]
    campos = {"itr": "reapresentou_o_itr", "ano": "republicou_o_ano", "dois": "tambem_republicou_o_ano"}
    partes = {"parte": "parte_do_itr_que_repete", "parte_ano": "parte_do_ano_que_repete"}
    numeros = {k: inteiro(todas[v], lang) for k, v in campos.items()}
    numeros |= {k + "_q": inteiro(queda[v], lang) for k, v in campos.items()}
    numeros |= {k: pct(todas[v], lang) for k, v in partes.items()}
    numeros |= {k + "_q": pct(queda[v], lang) for k, v in partes.items()}
    return [
        str(t["p2"]),
        str(t["p2b"]).format(
            pares=inteiro(tr["pares"], lang), comparado=inteiro(tr[dn.COMPARADO], lang),
            duas=inteiro(tr["contas"]["as_duas"], lang), lucro=inteiro(tr["contas"]["lucro"], lang),
            patrimonio=inteiro(tr["contas"]["patrimonio"], lang), posterior=inteiro(tr[dn.VERSAO_POSTERIOR], lang),
            sem=inteiro(tr[dn.SEM_CONTA], lang)),
        str(t["p2c"]).format(queda=inteiro(g[dn.QUEDA], lang), aumento=inteiro(g[dn.SO_AUMENTO], lang),
                             escala=inteiro(g[dn.ESCALA], lang)),
        str(t["p2d"]).format(n=inteiro(todas["empresa_anos"], lang), limite=pct(dn.QUASE_AS_MESMAS, lang, 0),
                             **numeros),
    ]  # fmt: skip


def _por_exercicio(d: Mapping[str, Any], lang: str) -> list[str]:
    t, i, depois = TEXTOS[lang], _i(lang), d["depois_do_corte"]
    anos = list(d["universo"]["por_exercicio"])
    cobertura = [
        [a, inteiro(d["universo"]["por_exercicio"][a], lang),
         *(inteiro(depois[k]["cobertura_por_exercicio"][a], lang) for k in COBERTURA)] for a in anos
    ]  # fmt: skip
    acontecimentos = [
        [a, *(valor(depois[k]["acontecimentos_por_exercicio"][a], lang)
              if depois[k]["cobertura_por_exercicio"][a] else "–" for k in POR_ANO)] for a in anos
    ]  # fmt: skip
    return [
        str(t["p3"]), _tabela([str(t["ano"]), str(t["todas"]), *(r[i] for r in COBERTURA.values())], cobertura),
        str(t["p3b"]), _tabela([str(t["ano"]), *(r[i] for r in POR_ANO.values())], acontecimentos),
    ]  # fmt: skip


def _desfechos_novos(d: Mapping[str, Any], lang: str) -> list[str]:
    t, i, novos = TEXTOS[lang], _i(lang), d["desfechos_novos"]
    juntos, ligacao = novos["os_dois_juntos"], (" ou ", " or ")[i]
    nomes = [f"{r[i]} ({valor(novos['partes_do_problema'][k], lang)})" for k, r in PARTES.items()]
    return [
        str(t["p5"]), str(t["p5a"]).format(partes=", ".join(nomes[:-1]) + ligacao + nomes[-1]),
        str(t["p5b"]).format(dia=data(DIA, lang)),
        _tabela(t["c1"], [_janelas(r[i], novos[k], lang, True) for k, r in DESFECHOS.items()]),
        str(t["p5c"]).format(n=inteiro(juntos["empresa_anos"], lang), t=valor(juntos["trimestre_para_menos"], lang),
                             d=valor(juntos["problema_no_documento"], lang), b=valor(juntos["os_dois"], lang)),
    ]  # fmt: skip


def _notas(d: Mapping[str, Any], j: Mapping[str, Any], lang: str) -> list[str]:
    """A amostra das notas: quanto se baixou e se leu, com o intervalo de 95%, o mesmo por período, e o que isso deixa
    para um teste."""
    t, i, c = TEXTOS[lang], _i(lang), j["contagem"]
    total, populacao = c["documentos"], inteiro(j["populacao"], lang)
    lidas, com = c["lidas"]["n"], c["com_a_nota_de_partes_relacionadas"]["n"]
    alcance = {
        "lidas": lidas, "sem": lidas - com, "expressao": c["sem_a_nota_mas_com_a_expressao_no_texto"],
        "ilegivel": c["lidas_com_o_texto_ilegivel"],
    }  # fmt: skip
    campos = {k: valor(c["campos_do_item_18"][k], lang) for k in ("montante", "saldos", "termos_e_condicoes",
                                                                  "garantias")}  # fmt: skip
    trimestre = d["desfechos_novos"]["trimestre_para_menos"]["janelas"]["2018-2022"]
    anos, sobram = (round(trimestre[x] * lidas / total) for x in ("empresa_anos", "acontecimentos"))
    veria = dn.menor_razao(anos, sobram)
    if veria is None:
        raise ValueError("com as notas, nenhum tamanho de efeito seria visível: reescreva o texto")
    contas = {
        "guardadas": notas.mascara(c["situacoes"]["guardada"]), "lidas": notas.mascara(c["lidas"]["n"]),
        "com_a_nota_de_partes_relacionadas": notas.mascara(c["com_a_nota_de_partes_relacionadas"]["n"]),
        "com_mencao_a_risco_sacado": c["risco_sacado"]["com_mencao"],
    }  # fmt: skip
    linhas = []
    for k, rotulo in LEITURA.items():
        n = contas[k]
        parte = faixa = "–"
        if isinstance(n, int):
            baixo, alto = notas.intervalo(n, total)
            parte, faixa = pct(n / total, lang, 0), f"{pct(baixo, lang, 0)} {('e', 'and')[i]} {pct(alto, lang, 0)}"
        linhas.append([rotulo[i], valor(n, lang), parte, faixa])
    periodos = [
        [nome.replace("-", (" a ", " to ")[i]), inteiro(p["documentos"], lang),
         *(valor(notas.mascara(p[k]), lang) for k in ("lidas", "com_a_nota_de_partes_relacionadas"))]
        for nome, p in c["por_periodo"].items()
    ]  # fmt: skip
    return [
        str(t["p6"]).format(n=inteiro(total, lang), populacao=populacao),
        _tabela(t["c6"], linhas),
        str(t["p6b"]).format(populacao=populacao, negada=valor(c["risco_sacado"]["so_negada"], lang)),
        _tabela(t["c6b"], periodos),
        str(t["p6c"]).format(**{x: inteiro(v, lang) for x, v in alcance.items()}),
        str(t["p6d"]).format(com=inteiro(com, lang), **campos),
        str(t["p6e"]).format(empresa_anos=inteiro(trimestre["empresa_anos"], lang), k=inteiro(sobram, lang),
                             x=decimal(veria, lang), y=decimal(trimestre["menor_razao_que_o_teste_veria"], lang)),
    ]  # fmt: skip


def _cuidados(d: Mapping[str, Any], lang: str) -> str:
    partes = d["itr"]["parte_com_as_duas_contas_por_ano"]
    outros = [v for a, v in partes.items() if a not in ("2017", "2018")]
    reentregas = d["depois_do_corte"]["dfp_reentregue"]["acontecimentos_por_exercicio"]
    numeros = {
        "p2017": pct(partes["2017"], lang), "p2018": pct(partes["2018"], lang), "pmin": pct(min(outros), lang),
        "pmax": pct(max(outros), lang), "r2022": valor(reentregas["2022"], lang), "folga": str(dn.FOLGA),
    }  # fmt: skip
    return "\n".join(f"- {str(x).format(**numeros)}" for x in TEXTOS[lang]["cuidados"])


def confere(d: Mapping[str, Any], j: Mapping[str, Any]) -> None:
    """O que o texto fixo afirma tem de valer nos números: se uma contagem nova o desmentir, a página não sai."""
    repete = d["itr"]["com_a_republicacao_anual"]
    novo, anual = d["depois_do_corte"][NOVO]["janelas"], d["para_comparar"][ANUAL]["janelas"]
    razao = "menor_razao_que_o_teste_veria"
    reentregas = d["depois_do_corte"]["dfp_reentregue"]["acontecimentos_por_exercicio"]
    partes, c = d["itr"]["parte_com_as_duas_contas_por_ano"], j["contagem"]
    sem_a_nota = c["lidas"]["n"] - c["com_a_nota_de_partes_relacionadas"]["n"]
    explicadas = c["sem_a_nota_mas_com_a_expressao_no_texto"] + c["lidas_com_o_texto_ilegivel"]
    vale = {
        "não são quase as mesmas": not any(repete[k]["quase_as_mesmas"] for k in ("todas", "queda")),
        "a maior parte das quedas não é a mesma": repete["queda"]["parte_do_itr_que_repete"] < 0.5,
        "o trimestre tem mais acontecimentos": novo["todos"]["acontecimentos"] > anual["todos"]["acontecimentos"],
        "o trimestre vê uma diferença menor": novo["2018-2022"][razao] < anual["2018-2022"][razao],
        "a DFP de 2022 é a mais reentregue": all(
            isinstance(v, int) and v < reentregas["2022"] for a, v in reentregas.items() if a != "2022"
        ),
        "2017 e 2018 têm menos trimestres com as duas contas": max(partes["2017"], partes["2018"])
        < min(v for a, v in partes.items() if a not in ("2017", "2018")),
        "há notas lidas, com a expressão, ilegíveis e outras": 0 < c["lidas_com_o_texto_ilegivel"] < explicadas
        and explicadas < sem_a_nota,
        "a amostra das notas é a mesma nos períodos": sum(p["documentos"] for p in c["por_periodo"].values())
        == c["documentos"]
        == len(j["amostra"]),
    }
    falsas = [k for k, v in vale.items() if not v]
    if falsas:
        raise ValueError(f"o texto da página não vale para estes números: {falsas}")


def documento(d: Mapping[str, Any], notas_lidas: Mapping[str, Any], lang: str) -> str:
    """A página num idioma."""
    confere(d, notas_lidas)
    t, i = TEXTOS[lang], _i(lang)
    depois, ate, comparar, geral = (d[k] for k in ("depois_do_corte", "ate_o_corte", "para_comparar",
                                                   "todas_as_companhias"))  # fmt: skip
    dia, u = data(DIA, lang), d["universo"]
    novo, anual = depois[NOVO]["janelas"], comparar[ANUAL]["janelas"]
    x, y = (decimal(j["2018-2022"]["menor_razao_que_o_teste_veria"], lang) for j in (novo, anual))
    primeira = [_janelas(r[i], depois[k], lang, True) for k, r in DEPOIS.items()]
    primeira += [_janelas(r[i], comparar[k], lang, True) for k, r in COMPARAR.items()]
    avisos = {a: inteiro(v["avisos"], lang) for a, v in geral["avisos"].items()}
    avisos |= {f"{a}_c": inteiro(v["companhias"], lang) for a, v in geral["avisos"].items()}
    blocos = [
        str(t["titulo"]), str(t["aviso"]).format(dia=dia), str(t["abre"]).format(dia=dia),
        str(t["universo"]).format(n=inteiro(u["empresa_anos"], lang), c=inteiro(u["companhias"], lang)),
        str(t["resumo"]).format(q=valor(novo["todos"]["acontecimentos"], lang), x=x, y=y,
                                a=valor(anual["todos"]["acontecimentos"], lang)),
        str(t["t1"]), str(t["p1"]), _tabela(t["c1"], primeira), str(t["l1"]).format(x=x),
        str(t["t2"]), *_reapresentacoes(d, lang),
        str(t["t3"]), *_por_exercicio(d, lang),
        str(t["t4"]), str(t["p4"]), _tabela(t["c4"], [_janelas(r[i], ate[k], lang, False) for k, r in ATE.items()]),
        str(t["p4b"]).format(trocas=inteiro(geral["trocas_de_firma"], lang), casa=decimal(dn.ANOS_DO_RODIZIO, lang),
                             cedo=inteiro(geral["trocas_antes_do_rodizio"], lang), **avisos),
        str(t["t5"]), *_desfechos_novos(d, lang),
        str(t["t6"]), *_notas(d, notas_lidas, lang),
        str(t["t7"]), _cuidados(d, lang),
        str(t["t8"]), str(t["refaz"]).format(r="" if lang == "pt" else "../"),
    ]  # fmt: skip
    return "\n\n".join(blocos) + "\n"


def documentos() -> dict[Path, str]:
    d, j = (json.loads(p.read_text(encoding="utf-8")) for p in (dn.DESTINO, notas.DESTINO))
    return {p: documento(d, j, lang) for lang, p in DESTINOS.items()}


def main() -> int:
    for caminho, texto in documentos().items():
        caminho.write_text(texto, encoding="utf-8")
        print(f"gravado: {caminho.relative_to(RAIZ)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
