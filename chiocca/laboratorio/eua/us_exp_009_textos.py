"""Os textos do documento gerado do US-EXP-009 (PT e EN) e, depois do resultado, o do relatório curto."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

NOMES: dict[str, dict[str, str]] = {
    "pt": {
        "r2a": "R2a",
        "c1": "C1",
        "alavancagem": "alavancagem",
        "roa": "ROA",
        "crescimento_das_vendas": "crescimento das vendas",
        "sorteio": "sorteio (taxa de base)",
    },
    "en": {
        "r2a": "R2a",
        "c1": "C1",
        "alavancagem": "leverage",
        "roa": "ROA",
        "crescimento_das_vendas": "sales growth",
        "sorteio": "random draw (base rate)",
    },
}

ROTULOS: dict[str, dict[str, Any]] = {
    "pt": {
        "titulo": "Resultado do US-EXP-009: o R2a e a C1 dentro dos decis de ROA e de crescimento das vendas",
        "aviso": "**Exploratório, não registrado.** Gerado de `docs/laboratorio/resultados/{id}-v{v}.json` (ficha "
        "{id}, versão {v}, aprovada por Roberto em 13/12/2026 com os ajustes da leitura de artefato e da barreira). "
        "Só descrição, nos exercícios de 2011 a 2024, já vistos: não é teste e não escolhe nem descarta candidata. Um "
        "alerta não é acusação.",
        "amostras": "Universo: {ue} empresa-anos de {uc} companhias, {up} positivas. Amostra comum (com o ROA, o "
        "crescimento das vendas e a alavancagem): {ce} empresa-anos de {cc} companhias, {cp} positivas.",
        "parte_a": "Parte A: a pergunta, na amostra comum",
        "parte_a_nota": "A DR do alerta do R2a sem estratificar: {dr} ({ea} em alerta). Abaixo, a DR dentro dos decis "
        "de cada variável (o erro pelo bootstrap por companhia que refaz os decis) e o coeficiente do percentil da C1 "
        "na logística com as dummies dos decis (o erro agrupado por companhia), com o intervalo de 95% (estimativa ± "
        "1,96 × erro) e a largura dele.",
        "sinal": "Sinal",
        "medidas": {"r2a": "R2a (DR do alerta)", "c1": "C1 (coeficiente do percentil)"},
        "decis_de": "Decis de",
        "estimativa": "Estimativa",
        "erro": "Erro",
        "intervalo": "Intervalo de 95%",
        "largura": "Largura",
        "leituras_nota": "A leitura escrita antes (ficha): ligado, com o intervalo acima de zero; artefato, com o "
        "intervalo incluindo o zero e a estimativa no máximo a metade da de dentro dos decis de alavancagem; "
        "inconclusivo por poder, com o intervalo incluindo o zero e a estimativa acima dessa metade; a amostra não "
        "distingue, com o intervalo da alavancagem também não acima de zero.",
        "leitura": "Leitura",
        "leituras": {
            "ligado": "ligado",
            "artefato": "artefato",
            "inconclusivo_por_poder": "inconclusivo por poder",
            "nao_distingue": "a amostra não distingue",
            "abaixo_de_zero": "intervalo abaixo de zero",
            "sem_estimativa": "sem estimativa",
        },
        "ponte": "Ponte para a confirmação: o universo inteiro, dentro dos decis de alavancagem",
        "ponte_nota": "Em {ea} empresa-anos: a DR do alerta do R2a {r2a}, intervalo {r2ai}; o coeficiente da C1 {c1}, "
        "intervalo {c1i}.",
        "precisao": "Parte B: a precisão",
        "precisao_nota": "Lista inteira de 2011 a 2024, {amostra} ({ea} empresa-anos), taxa de base {taxa}; a "
        "diferença contra a alavancagem com o limite inferior unilateral de 95% do bootstrap por companhia.",
        "universo": "no universo inteiro",
        "amostra_comum": "na amostra comum",
        "ordenacao": "Ordenação",
        "precisao_de": "Precisão",
        "lift": "Lift",
        "dif": "Dif. contra a alavancagem",
        "li": "Limite inferior",
        "celulas_nota": "O topo escolhido dentro de cada célula de exercício × decil, juntado em 2011 a 2024, na "
        "amostra comum (taxa de base {taxa}): a precisão de quem não pode escolher pelo ROA nem pelo crescimento.",
        "celula": "Decis de",
        "orcamento": "Orçamento",
        "no_topo": "No topo",
        "descricao": "Descrição sem o desfecho",
        "fora_nota": "Fora da amostra comum: {ea} empresa-anos do universo, com {p} positivas, como agregado. Por "
        "exercício, no universo, com os motivos (que não se excluem):",
        "exercicio": "Exercício",
        "empresa_anos": "Empresa-anos",
        "com_roa": "Com o ROA",
        "com_crescimento": "Com o crescimento",
        "com_os_dois": "Com os dois",
        "na_amostra_comum": "Na amostra comum",
        "roa_conta": "ROA: conta ausente",
        "roa_ativo": "ROA: ativo médio ≤ 0",
        "cresc_conta": "Crescimento: conta ausente",
        "cresc_receita": "Crescimento: receita em t−1 ≤ 0",
        "sem_alavancagem": "Sem alavancagem",
        "decil_nota": "Na amostra comum, em cada decil (do menor para o maior, dentro de cada exercício), a fração em "
        "alerta do R2a e o percentil médio da C1:",
        "decil": "Decil",
        "fracao_alerta": "Em alerta do R2a",
        "percentil_c1": "Percentil médio da C1",
        "spearman_nota": "Na amostra comum, a correlação de Spearman dentro de cada exercício (a mediana entre os "
        "exercícios, com a menor e a maior):",
        "com": "Com",
        "exercicios": "Exercícios",
        "mediana": "Mediana",
        "menor": "Menor",
        "maior": "Maior",
        "limites": "Limites (da ficha): os exercícios já foram vistos; dez decis são um controle grosso; as definições "
        "são as da confirmação, sem teste de sensibilidade; são muitas medidas, sem correção para comparações "
        "múltiplas; a amostra comum deixa de fora as empresa-anos sem t−1, com a receita em t−1 ausente ou ≤ 0 e com o "
        "ativo médio ≤ 0. A DR descreve associação, não causa, e a ausência do desfecho não prova ausência de "
        "problema.",
        "menos_de_5": "menos de 5",
    },
    "en": {
        "titulo": "Result of US-EXP-009: R2a and C1 within ROA and sales-growth deciles",
        "aviso": "**Exploratory, not registered.** Generated from `docs/laboratorio/resultados/{id}-v{v}.json` (card "
        "{id}, version {v}, approved by Roberto on 2026-12-13 with the adjustments to the artifact reading and to the "
        "barrier). Description only, in fiscal years 2011 to 2024, already seen: it is not a test and neither chooses "
        "nor discards a candidate. An alert is not an accusation.",
        "amostras": "Universe: {ue} company-years of {uc} companies, {up} positives. Common sample (with ROA, sales "
        "growth and leverage): {ce} company-years of {cc} companies, {cp} positives.",
        "parte_a": "Part A: the question, in the common sample",
        "parte_a_nota": "R2a's alert RD, unstratified: {dr} ({ea} in alert). Below, the RD within the deciles of each "
        "variable (the error from the bootstrap by company that redoes the deciles) and the coefficient of C1's "
        "percentile in the logistic regression with the decile dummies (the error clustered by company), with the 95% "
        "interval (estimate ± 1.96 × error) and its width.",
        "sinal": "Signal",
        "medidas": {"r2a": "R2a (alert RD)", "c1": "C1 (percentile coefficient)"},
        "decis_de": "Deciles of",
        "estimativa": "Estimate",
        "erro": "Error",
        "intervalo": "95% interval",
        "largura": "Width",
        "leituras_nota": "The reading written beforehand (card): linked, with the interval above zero; artifact, with "
        "the interval including zero and the estimate at most half of the one within the leverage deciles; "
        "inconclusive for power, with the interval including zero and the estimate above that half; the sample does "
        "not distinguish, with the leverage interval also not above zero.",
        "leitura": "Reading",
        "leituras": {
            "ligado": "linked",
            "artefato": "artifact",
            "inconclusivo_por_poder": "inconclusive for power",
            "nao_distingue": "the sample does not distinguish",
            "abaixo_de_zero": "interval below zero",
            "sem_estimativa": "no estimate",
        },
        "ponte": "Bridge to the confirmation: the whole universe, within the leverage deciles",
        "ponte_nota": "In {ea} company-years: R2a's alert RD {r2a}, interval {r2ai}; C1's coefficient {c1}, interval "
        "{c1i}.",
        "precisao": "Part B: the precision",
        "precisao_nota": "Whole list from 2011 to 2024, {amostra} ({ea} company-years), base rate {taxa}; the "
        "difference against leverage with the one-sided 95% lower bound of the bootstrap by company.",
        "universo": "in the whole universe",
        "amostra_comum": "in the common sample",
        "ordenacao": "Ranking",
        "precisao_de": "Precision",
        "lift": "Lift",
        "dif": "Diff. against leverage",
        "li": "Lower bound",
        "celulas_nota": "The top chosen within each fiscal year × decile cell, pooled over 2011 to 2024, in the "
        "common sample (base rate {taxa}): the precision of someone who cannot choose by ROA or by growth.",
        "celula": "Deciles of",
        "orcamento": "Budget",
        "no_topo": "In the top",
        "descricao": "Description without the outcome",
        "fora_nota": "Outside the common sample: {ea} company-years of the universe, with {p} positives, as an "
        "aggregate. By fiscal year, in the universe, with the reasons (which do not exclude each other):",
        "exercicio": "Fiscal year",
        "empresa_anos": "Company-years",
        "com_roa": "With ROA",
        "com_crescimento": "With growth",
        "com_os_dois": "With both",
        "na_amostra_comum": "In the common sample",
        "roa_conta": "ROA: missing account",
        "roa_ativo": "ROA: average assets ≤ 0",
        "cresc_conta": "Growth: missing account",
        "cresc_receita": "Growth: revenue at t−1 ≤ 0",
        "sem_alavancagem": "No leverage",
        "decil_nota": "In the common sample, in each decile (from lowest to highest, within each fiscal year), the "
        "fraction in R2a's alert and C1's mean percentile:",
        "decil": "Decile",
        "fracao_alerta": "In R2a's alert",
        "percentil_c1": "C1's mean percentile",
        "spearman_nota": "In the common sample, the Spearman correlation within each fiscal year (the median across "
        "fiscal years, with the smallest and the largest):",
        "com": "With",
        "exercicios": "Fiscal years",
        "mediana": "Median",
        "menor": "Smallest",
        "maior": "Largest",
        "limites": "Limits (from the card): the fiscal years have already been seen; ten deciles are a coarse "
        "control; the definitions are the confirmation's, with no sensitivity test; there are many measures, with no "
        "correction for multiple comparisons; the common sample leaves out the company-years without t−1, with "
        "revenue at t−1 missing or ≤ 0 and with average assets ≤ 0. The RD describes association, not cause, and the "
        "absence of the outcome does not prove the absence of a problem.",
        "menos_de_5": "fewer than 5",
    },
}


def premissas_da_leitura(res: Mapping[str, Any]) -> list[str]:
    """As afirmações do relatório curto que não são só números, conferidas no resultado; o relatório só é escrito
    depois do resultado."""
    return ["o relatório curto ainda não foi escrito"]


def relatorio(res: Mapping[str, Any], lang: str) -> str:
    raise ValueError("o relatório curto ainda não foi escrito")
