"""O relatório de cada análise da confirmação dos EUA, em PT e EN, gerado do JSON da análise (rascunho do
pré-registro, seção 9.2, item 5; seção 6: a intermediária, a final e as leituras anuais são publicadas nas duas
línguas, positivas ou nulas, fora do README e do produto até decisão de Roberto).

Todo número sai do JSON da análise ou do registro de desvios; nada é recalculado aqui, e o teste confere as duas
línguas. Só agregados: nenhuma lista nem ordem de companhias por alerta. Alerta, não acusação.
"""

from __future__ import annotations

import json
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
from typing import Any

from chiocca.base import RAIZ
from chiocca.confirmacao_eua import analises, reserva
from chiocca.confirmacao_eua import registro as congelamento

LINGUAS = ("pt", "en")
# Seção 6 do rascunho (decisão de 08/12/2026): os relatórios e os JSON de cada análise em docs/confirmacao-eua/ (PT, e
# os JSON) e docs/en/us-confirmation/ (EN); o registro de desvios em docs/confirmacao-eua/desvios.json, criado vazio no
# congelamento. Nenhum desses arquivos é criado antes do congelamento, e o ensaio nunca escreve neles.
PASTAS = {"pt": RAIZ / "docs" / "confirmacao-eua", "en": RAIZ / "docs" / "en" / "us-confirmation"}
DESVIOS = PASTAS["pt"] / "desvios.json"
MENOS_DE_5 = "menos de 5"
EXCLUSOES = ("fora_sem_versao_publica", "fora_financeira", "fora_spac", "fora_sem_receita")
LIMITACOES = (
    "nao_financeiras",
    "passivo_pela_alternativa",
    "mscore_calculavel",
    "avaliadas_v1",
    "em_alerta_v1",
    "so_mscore",
    "so_dpo",
    "so_juro",
    "mais_de_um",
)
EMENDA_PARCIAL = ("versao_usada_e_emenda", "original_depois_do_corte", "sem_conta_do_original")
MUDANCAS = (("exclusao_4", "sairia"), ("exclusao_4", "entraria"), ("exclusao_5", "sairia"), ("exclusao_5", "entraria"))
MUDANCAS_V1 = (("avaliada_v1", "sairia"), ("avaliada_v1", "entraria"))  # a amostra das três perguntas (Roberto, 14/12)

T: dict[str, dict[str, str]] = {
    "pt": {
        "titulo": "# Confirmação dos EUA: {nome}",
        "ensaio": (
            "**Ensaio do código, com os exercícios de 2018 a 2022 no lugar dos de 2025 a 2029 (tudo deslocado 7 anos). "
            "Esses dados já foram vistos no laboratório e no resultado registrado: os números não são evidência e só "
            "conferem o código.**"
        ),
        "registrada": "**Análise da confirmação registrada, pelo calendário do pré-registro.**",
        "regras": (
            "Só agregados: nenhuma lista nem ordem de companhias por alerta; contagem de 1 a 4 empresa-anos aparece "
            'como "menos de 5", e o zero, como 0. Alerta, não acusação.'
        ),
        "resumo": "## Resumo",
        "analise": (
            "- **Análise:** {papel}; exercícios de {ini} a {fim}; 8-K até {ultima}; trimestres de {t0} a {t1}; data do "
            "cálculo pela tabela: {data}."
        ),
        "data_real": "- **Data real do cálculo:** {data}.",
        "observadas": "- **Empresa-anos avaliadas pelo v1 (contadas antes do desfecho):** {n}.",
        "fracao": "- **Cobertura:** {obs} observadas ÷ {plan} planejadas = {t}; esperada: {esp}.",
        "fracao_menor": "Com cobertura menor que a esperada, um nulo diz menos.",
        "fronteira_i": "- **Fronteira da intermediária:** t₁ = {t1}; c₁ = {c1}, com alfa gasto de {gasto}.",
        "borda": (
            "- **Fronteira da intermediária:** t₁ = {t1}, igual ou acima de 0,95: pela regra de borda, a intermediária "
            "só descreve, e a final usa a fronteira de 1,645."
        ),
        "fronteira_f": "- **Fronteira da final:** t₁′ = {obs_i} ÷ {obs} = {t1l}; c₂ = {c2}.",
        "parou": "- **A principal parou na intermediária:** na final, a DR dela só é descrita.",
        "principal_linha": (
            "- **Pergunta principal (o alerta do v1 dentro dos decis de alavancagem):** DR = {dr}, erro do bootstrap = "
            "{erro}, z = {z}."
        ),
        "decisao": "- **Decisão:** z corrigida = {z} ÷ {fator} = {zc}, contra a fronteira {fr}: {res}.",
        "rejeita": "rejeita a hipótese nula (DR ≤ 0)",
        "nao_rejeita": "não rejeita a hipótese nula",
        "so_descreve": "só descrição, sem teste",
        "holm": "- **Secundárias, {regra}:** C1 com p = {p1} ({r1}); R2a com p = {p2} ({r2}).",
        "regra_holm": "Holm a 5%",
        "regra_bonferroni": "uma não calculada, a outra a 0,025 (Bonferroni para a família de 2)",
        "regra_nenhuma": "nenhuma calculada",
        "rej": "rejeita",
        "nao_rej": "não rejeita",
        "sem_teste": "sem teste",
        "nao_calculada": "não calculada",
        "quedas_resumo": (
            "- **Cobertura das contas do mapa abaixo de metade da média de 2020 a 2024 (limite declarado, nenhuma tag "
            "trocada):** {lista}."
        ),
        "principal": "## A pergunta principal",
        "secundarias": "## As secundárias (só na final, sem fator de escala)",
        "c1": "### C1: a C1 supera a alavancagem",
        "r2a": "### R2a: o alerta do R2a dentro dos decis de alavancagem",
        "descricoes": "## As descrições (sem teste)",
        "jackknife": "### A DR da principal sem cada exercício (jackknife por exercício)",
        "jackknife_nota": (
            "A DR dentro dos decis de alavancagem refeita tirando um exercício de cada vez, para mostrar se um único "
            "exercício carrega o resultado. Só descrição: não decide nada e não muda as fronteiras."
        ),
        "tirado": "Exercício tirado",
        "dr_decis": "DR dentro dos decis",
        "variante_d": "### A variante (d) do M-score dentro dos decis de alavancagem",
        "z2": "### O alerta do v1 dentro dos decis do Z''",
        "roa": "### O alerta do v1 dentro dos decis de ROA",
        "crescimento_das_vendas": "### O alerta do v1 dentro dos decis de crescimento das vendas",
        "partes_do_v1": "### O alerta de cada parte do v1 sozinha dentro dos decis de alavancagem",
        "partes_do_v1_nota": (
            "Cada parte pelo corte congelado, pela mesma função da principal, sem reamostragens; a do M-score só nas "
            "empresa-anos em que ele é calculável, com os decis de cada exercício refeitos nelas. Mede quanto da DR "
            "da principal vem de cada parte, em vez de supor (seção 7, item (b), do rascunho). Só descrição: sem "
            "teste, fora do Holm; não decide nada e não muda as fronteiras."
        ),
        "parte_mscore": "#### O M-score (só nas empresa-anos com o M-score calculável)",
        "parte_dpo": "#### O salto do DPO",
        "parte_juro": "#### O juro implícito",
        "secundarias_desempenho": "### As secundárias dentro dos decis de ROA e de crescimento das vendas",
        "secundarias_desempenho_nota": (
            "Na final, ao lado do v1: o R2a pela DR do alerta, pela mesma função da principal, sem reamostragens; a C1 "
            "pelo coeficiente do percentil na logística com as dummies desses decis, com o erro pela linearização. Só "
            "descrição: sem teste, fora do Holm; não decide nada e não muda as fronteiras."
        ),
        "r2a_roa": "#### O alerta do R2a dentro dos decis de ROA",
        "r2a_crescimento_das_vendas": "#### O alerta do R2a dentro dos decis de crescimento das vendas",
        "c1_roa": "#### A C1 dentro dos decis de ROA",
        "c1_crescimento_das_vendas": "#### A C1 dentro dos decis de crescimento das vendas",
        "intervalo_c1": "Coeficiente ± 1,96 × erro (descrição)",
        "sem_entrega": "### Empresa-anos cuja companhia não entregou nenhum 10-K, 10-Q ou 8-K depois do corte",
        "limitacoes": "## As limitações herdadas, por exercício (só descrição, sem o desfecho)",
        "emenda_parcial": "## A 10-K/A como versão usada, por exercício (EUA-19; só descrição, sem o desfecho)",
        "emenda_parcial_nota": (
            "A regra das versões é a do estudo registrado: a última entrega até o corte entre o 10-K original e os "
            "10-K/A com pelo menos um valor de uma tag do mapa na data de referência. Aqui, as empresa-anos cuja "
            "versão usada é uma 10-K/A, comparadas com a versão original, o último 10-K entregue até o corte. "
            '"Sairia" está na exclusão pela versão usada e não estaria pela original; "entraria", o contrário. '
            "(4): sem receita; (5): sem nenhum sinal calculável. Na avaliação do v1, a amostra das três perguntas, "
            '"sairia" é avaliada pelo v1 pela versão usada e não seria pela original; "entraria", o contrário. Essa '
            "mudança pode não estar na (4) nem na (5): a empresa-ano avaliada pelo v1 por uma versão pode ser "
            "avaliada só pelo Benford pela outra."
        ),
        "versao_usada_e_emenda": "Versão usada: 10-K/A",
        "original_depois_do_corte": "10-K original depois do corte",
        "sem_conta_do_original": "Sem alguma conta do original",
        "exclusao_4_sairia": "Sairia da (4)",
        "exclusao_4_entraria": "Entraria na (4)",
        "exclusao_5_sairia": "Sairia da (5)",
        "exclusao_5_entraria": "Entraria na (5)",
        "muda_4_ou_5": "Muda na (4) ou na (5)",
        "avaliada_v1_sairia": "Sairia da avaliação do v1",
        "avaliada_v1_entraria": "Entraria na avaliação do v1",
        "muda_4_5_ou_v1": "Muda na (4), na (5) ou na avaliação do v1",
        "total": "Total",
        "emenda_por_conta": "### As contas do original que faltam na versão usada",
        "sem_contas_faltando": "Nenhuma conta do original falta na versão usada.",
        "cobertura": "## A cobertura das contas do mapa, por exercício",
        "sem_referencia": "A referência de 2020 a 2024 não foi dada a esta análise.",
        "sem_quedas": "Nenhuma conta abaixo de metade da referência.",
        "quedas": "Abaixo de metade da referência: {lista}.",
        "leitura": "## A leitura anual de {ano} (descrição)",
        "v1_nos_decis": "### O alerta do v1 dentro dos decis de alavancagem, só neste exercício",
        "episodios": "## O desfecho",
        "desvios": "## Desvios",
        "sem_desvios": "Nenhum desvio registrado nesta análise.",
        "medida": "Medida",
        "valor": "Valor",
        "exercicio": "Exercício",
        "conta": "Conta",
        "referencia": "Média de 2020 a 2024",
        "quando": "Quando",
        "o_que": "O quê",
        "por_que": "Por quê",
        "efeito": "Efeito esperado",
        "commit": "Commit",
        "empresa_anos": "Empresa-anos",
        "companhias": "Companhias",
        "em_alerta": "Em alerta",
        "positivas": "Positivas",
        "positivas_em_alerta": "Positivas em alerta",
        "sem_valor_para_os_decis": "Sem valor para os decis (fora da estatística)",
        "decis_fora": "Decis sem alerta ou sem ninguém fora de alerta (fora da média)",
        "dr": "DR dentro dos decis",
        "erro": "Erro do bootstrap por companhia",
        "z": "z",
        "intervalo_95": "DR ± 1,96 × erro (descrição)",
        "ate": "a",
        "coeficiente": "Coeficiente do percentil da C1",
        "erro_c1": "Erro pela linearização, agrupado por companhia",
        "p": "p unilateral",
        "decisao_holm": "Decisão na família",
        "r2a_com_valor": "Empresa-anos com o R2a",
        "nao_financeiras": "Não financeiras",
        "passivo_pela_alternativa": "Passivo pela alternativa (EUA-06e)",
        "mscore_calculavel": "M-score calculável",
        "avaliadas_v1": "Avaliadas pelo v1",
        "em_alerta_v1": "Em alerta do v1",
        "so_mscore": "Só M-score",
        "so_dpo": "Só DPO",
        "so_juro": "Só juro implícito",
        "mais_de_um": "Mais de um",
        "fora_sem_versao_publica": "Fora: sem versão pública no corte",
        "fora_financeira": "Fora: financeiras",
        "fora_spac": "Fora: SPAC",
        "fora_sem_receita": "Fora: sem receita",
        "nao_avaliadas_v1": "Não avaliadas pelo v1",
        "taxa_de_alerta_v1": "Taxa de alerta do v1",
        "taxa_do_desfecho": "Taxa do desfecho",
        "abertos_depois_do_primeiro_corte": "Episódios de 8-K com o item 4.02 abertos depois do primeiro corte",
        "em_empresa_ano_da_analise": "Episódios na janela de alguma empresa-ano da análise",
        "pp": "p.p.",
        "ausente": "—",
        "nenhuma": "nenhuma",
        "menos_de_5": "menos de 5",
    },
    "en": {
        "titulo": "# US confirmation: {nome}",
        "ensaio": (
            "**Code rehearsal, with fiscal years 2018 to 2022 in place of 2025 to 2029 (everything shifted 7 years). "
            "These data were already seen in the lab and in the registered result: the numbers are not evidence and "
            "only check the code.**"
        ),
        "registrada": "**Analysis of the registered confirmation, on the preregistration calendar.**",
        "regras": (
            "Aggregates only: no list or ranking of companies by alert; a count from 1 to 4 company-years appears as "
            '"fewer than 5", and zero as 0. Alert, not accusation.'
        ),
        "resumo": "## Summary",
        "analise": (
            "- **Analysis:** {papel}; fiscal years {ini} to {fim}; 8-Ks up to {ultima}; quarters {t0} to {t1}; "
            "calculation date per the table: {data}."
        ),
        "data_real": "- **Actual calculation date:** {data}.",
        "observadas": "- **Company-years evaluated by v1 (counted before the outcome):** {n}.",
        "fracao": "- **Coverage:** {obs} observed ÷ {plan} planned = {t}; expected: {esp}.",
        "fracao_menor": "With lower coverage than expected, a null result says less.",
        "fronteira_i": "- **Interim boundary:** t₁ = {t1}; c₁ = {c1}, with alpha spent of {gasto}.",
        "borda": (
            "- **Interim boundary:** t₁ = {t1}, at or above 0.95: by the edge rule, the interim only describes, and "
            "the final uses the boundary of 1.645."
        ),
        "fronteira_f": "- **Final boundary:** t₁′ = {obs_i} ÷ {obs} = {t1l}; c₂ = {c2}.",
        "parou": "- **The main question stopped at the interim:** at the final, its DR is only described.",
        "principal_linha": (
            "- **Main question (the v1 alert within leverage deciles):** DR = {dr}, bootstrap error = {erro}, z = {z}."
        ),
        "decisao": "- **Decision:** corrected z = {z} ÷ {fator} = {zc}, against the boundary {fr}: {res}.",
        "rejeita": "rejects the null hypothesis (DR ≤ 0)",
        "nao_rejeita": "does not reject the null hypothesis",
        "so_descreve": "description only, no test",
        "holm": "- **Secondary questions, {regra}:** C1 with p = {p1} ({r1}); R2a with p = {p2} ({r2}).",
        "regra_holm": "Holm at 5%",
        "regra_bonferroni": "one not calculated, the other at 0.025 (Bonferroni for the family of 2)",
        "regra_nenhuma": "none calculated",
        "rej": "rejects",
        "nao_rej": "does not reject",
        "sem_teste": "no test",
        "nao_calculada": "not calculated",
        "quedas_resumo": (
            "- **Coverage of map accounts below half of the 2020 to 2024 mean (declared limit, no tag replaced):** "
            "{lista}."
        ),
        "principal": "## The main question",
        "secundarias": "## The secondary questions (final only, no scale factor)",
        "c1": "### C1: C1 beyond leverage",
        "r2a": "### R2a: the R2a alert within leverage deciles",
        "descricoes": "## The descriptions (no test)",
        "jackknife": "### The main RD without each fiscal year (jackknife by fiscal year)",
        "jackknife_nota": (
            "The RD within leverage deciles recomputed leaving out one fiscal year at a time, to show whether a single "
            "fiscal year carries the result. Description only: it decides nothing and does not change the boundaries."
        ),
        "tirado": "Fiscal year left out",
        "dr_decis": "RD within deciles",
        "variante_d": "### The M-score variant (d) within leverage deciles",
        "z2": "### The v1 alert within Z'' deciles",
        "roa": "### The v1 alert within ROA deciles",
        "crescimento_das_vendas": "### The v1 alert within sales-growth deciles",
        "partes_do_v1": "### The alert of each v1 part alone within leverage deciles",
        "partes_do_v1_nota": (
            "Each part by the frozen cut-off, by the same function as the main question, with no resamples; the "
            "M-score's only in the company-years in which it is computable, with each fiscal year's deciles redone "
            "in them. It measures how much of the main question's RD comes from each part, instead of assuming it "
            "(section 7, item (b), of the draft). Description only: no test, outside Holm; it decides nothing and "
            "does not change the boundaries."
        ),
        "parte_mscore": "#### The M-score (only in the company-years with a computable M-score)",
        "parte_dpo": "#### The DPO jump",
        "parte_juro": "#### The implied interest rate",
        "secundarias_desempenho": "### The secondary questions within ROA and sales-growth deciles",
        "secundarias_desempenho_nota": (
            "In the final, beside v1: R2a by the RD of the alert, by the same function as the main question, with no "
            "resamples; C1 by the coefficient of the percentile in the logistic regression with the dummies of these "
            "deciles, with the error by linearization. Description only: no test, outside Holm; it decides nothing "
            "and does not change the boundaries."
        ),
        "r2a_roa": "#### The R2a alert within ROA deciles",
        "r2a_crescimento_das_vendas": "#### The R2a alert within sales-growth deciles",
        "c1_roa": "#### C1 within ROA deciles",
        "c1_crescimento_das_vendas": "#### C1 within sales-growth deciles",
        "intervalo_c1": "Coefficient ± 1.96 × error (description)",
        "sem_entrega": "### Company-years whose company filed no 10-K, 10-Q or 8-K after the cut-off",
        "limitacoes": "## The inherited limitations, by fiscal year (description only, without the outcome)",
        "emenda_parcial": (
            "## The 10-K/A as the version used, by fiscal year (EUA-19; description only, without the outcome)"
        ),
        "emenda_parcial_nota": (
            "The version rule is the registered study's: the last filing by the cut-off between the original 10-K and "
            "the 10-K/As with at least one value of a map tag on the reference date. Here, the company-years whose "
            "version used is a 10-K/A, compared with the original version, the last 10-K filed by the cut-off. "
            '"Would leave" is in the exclusion under the version used and would not be under the original; "would '
            'enter", the opposite. (4): no revenue; (5): no computable signal. In the v1 evaluation, the sample of the '
            'three questions, "would leave" is evaluated by v1 under the version used and would not be under the '
            'original; "would enter", the opposite. This change may be in neither (4) nor (5): a company-year '
            "evaluated by v1 under one version may be evaluated only by Benford under the other."
        ),
        "versao_usada_e_emenda": "Version used: 10-K/A",
        "original_depois_do_corte": "Original 10-K after the cut-off",
        "sem_conta_do_original": "Missing some account of the original",
        "exclusao_4_sairia": "Would leave (4)",
        "exclusao_4_entraria": "Would enter (4)",
        "exclusao_5_sairia": "Would leave (5)",
        "exclusao_5_entraria": "Would enter (5)",
        "muda_4_ou_5": "Changes in (4) or (5)",
        "avaliada_v1_sairia": "Would leave the v1 evaluation",
        "avaliada_v1_entraria": "Would enter the v1 evaluation",
        "muda_4_5_ou_v1": "Changes in (4), (5) or the v1 evaluation",
        "total": "Total",
        "emenda_por_conta": "### The original's accounts missing from the version used",
        "sem_contas_faltando": "No account of the original is missing from the version used.",
        "cobertura": "## The coverage of the map accounts, by fiscal year",
        "sem_referencia": "The 2020 to 2024 reference was not given to this analysis.",
        "sem_quedas": "No account below half of the reference.",
        "quedas": "Below half of the reference: {lista}.",
        "leitura": "## The annual reading of {ano} (description)",
        "v1_nos_decis": "### The v1 alert within leverage deciles, this fiscal year only",
        "episodios": "## The outcome",
        "desvios": "## Deviations",
        "sem_desvios": "No deviation recorded in this analysis.",
        "medida": "Measure",
        "valor": "Value",
        "exercicio": "Fiscal year",
        "conta": "Account",
        "referencia": "2020 to 2024 mean",
        "quando": "When",
        "o_que": "What",
        "por_que": "Why",
        "efeito": "Expected effect",
        "commit": "Commit",
        "empresa_anos": "Company-years",
        "companhias": "Companies",
        "em_alerta": "In alert",
        "positivas": "Positives",
        "positivas_em_alerta": "Positives in alert",
        "sem_valor_para_os_decis": "No value for the deciles (outside the statistic)",
        "decis_fora": "Deciles with no alert or no one out of alert (outside the mean)",
        "dr": "DR within deciles",
        "erro": "Company bootstrap error",
        "z": "z",
        "intervalo_95": "DR ± 1.96 × error (description)",
        "ate": "to",
        "coeficiente": "Coefficient of the C1 percentile",
        "erro_c1": "Linearization error, clustered by company",
        "p": "One-sided p",
        "decisao_holm": "Decision in the family",
        "r2a_com_valor": "Company-years with R2a",
        "nao_financeiras": "Non-financial",
        "passivo_pela_alternativa": "Liabilities by the alternative (EUA-06e)",
        "mscore_calculavel": "M-score computable",
        "avaliadas_v1": "Evaluated by v1",
        "em_alerta_v1": "In v1 alert",
        "so_mscore": "M-score only",
        "so_dpo": "DPO only",
        "so_juro": "Implied interest only",
        "mais_de_um": "More than one",
        "fora_sem_versao_publica": "Out: no public version at the cut-off",
        "fora_financeira": "Out: financials",
        "fora_spac": "Out: SPAC",
        "fora_sem_receita": "Out: no revenue",
        "nao_avaliadas_v1": "Not evaluated by v1",
        "taxa_de_alerta_v1": "v1 alert rate",
        "taxa_do_desfecho": "Outcome rate",
        "abertos_depois_do_primeiro_corte": "8-K item 4.02 episodes opened after the first cut-off",
        "em_empresa_ano_da_analise": "Episodes in the window of some company-year of the analysis",
        "pp": "pp",
        "ausente": "—",
        "nenhuma": "none",
        "menos_de_5": "fewer than 5",
    },
}
PAPEIS = {
    "pt": {
        analises.DESCRICAO: "leitura anual (descrição)",
        analises.INTERMEDIARIA: "intermediária",
        analises.FINAL: "final",
    },
    "en": {
        analises.DESCRICAO: "annual reading (description)",
        analises.INTERMEDIARIA: "interim",
        analises.FINAL: "final",
    },
}


# ---- os números, nas convenções de cada língua ----


def numero(x: float | None, casas: int, lang: str) -> str:
    """Um número com as casas dadas: 12.084 e 1,08 em PT; 12,084 e 1.08 em EN; o ausente vira um travessão."""
    if x is None:
        return T[lang]["ausente"]
    s = f"{x:,.{casas}f}"
    return s.translate(str.maketrans(",.", ".,")) if lang == "pt" else s


def contagem(x: int | str | None, lang: str) -> str:
    """Uma contagem do JSON; a mascarada ("menos de 5") vira "fewer than 5" em EN."""
    if x is None:
        return T[lang]["ausente"]
    if x == MENOS_DE_5:
        return T[lang]["menos_de_5"]
    return numero(float(x), 0, lang)


def contagem_no_texto(x: int | str | None, lang: str) -> str:
    """Uma contagem numa frase: o zero vira "nenhuma" ("none" em EN); o resto como em `contagem` (seção 0)."""
    return T[lang]["nenhuma"] if x == 0 and not isinstance(x, bool) else contagem(x, lang)


def pontos(x: float | None, lang: str) -> str:
    """Uma diferença de taxas em pontos percentuais, com duas casas."""
    return T[lang]["ausente"] if x is None else f"{numero(100 * x, 2, lang)} {T[lang]['pp']}"


def porcento(x: float | None, lang: str) -> str:
    """Uma taxa em porcentagem, com uma casa."""
    return T[lang]["ausente"] if x is None else f"{numero(100 * x, 1, lang)}%"


def _tabela(cabecalho: Sequence[str], linhas: Sequence[Sequence[str]]) -> list[str]:
    def linha(xs: Sequence[str]) -> str:
        return "| " + " | ".join(xs) + " |"

    return [linha(cabecalho), linha(["---"] * len(cabecalho))] + [linha(x) for x in linhas]


def _resultado(rejeita: bool | None, lang: str) -> str:
    t = T[lang]
    return t["so_descreve"] if rejeita is None else t["rejeita"] if rejeita else t["nao_rejeita"]


def _curto(rejeita: bool | None, lang: str, calculada: bool = True) -> str:
    t = T[lang]
    if not calculada:
        return t["nao_calculada"]
    return t["sem_teste"] if rejeita is None else t["rej"] if rejeita else t["nao_rej"]


def _secundaria(s: Mapping[str, Any], lang: str) -> str:
    """A decisão de uma secundária; a de p ausente é relatada como não calculada (decisão de Roberto de 08/12/2026)."""
    return _curto(s["rejeita"], lang, s.get("calculada", True))


def _medidas(m: Mapping[str, Any], lang: str) -> list[list[str]]:
    """As linhas de uma DR dentro dos decis (a principal, o R2a, a variante (d), os decis do Z'', de ROA e de
    crescimento das vendas, as partes do v1, a leitura anual)."""
    t = T[lang]
    linhas = [[t[k], contagem(m[k], lang)] for k in ("empresa_anos", "companhias", "em_alerta", "positivas")]
    linhas += [[t[k], contagem(m[k], lang)] for k in ("positivas_em_alerta", "sem_valor_para_os_decis")]
    linhas.append([t["decis_fora"], str(m["decis_fora"])])  # de 0 a 10 decis, não empresa-anos
    linhas += [[t["dr"], pontos(m["dr"], lang)], [t["erro"], pontos(m["erro"], lang)]]
    linhas.append([t["z"], numero(m["z"], 3, lang)])
    if m.get("intervalo_95"):
        a, b = m["intervalo_95"]
        linhas.append([t["intervalo_95"], f"{pontos(a, lang)} {t['ate']} {pontos(b, lang)}"])
    return linhas


def _quedas(quedas: Sequence[Mapping[str, Any]]) -> str:
    return "; ".join(f"`{q['conta']}` ({q['exercicio']})" for q in quedas)


# ---- as partes do relatório ----


def _resumo(r: Mapping[str, Any], lang: str) -> list[str]:
    t = T[lang]
    ex, tri = r["exercicios"], r["trimestres"]
    out = [t["resumo"], ""]
    out.append(
        t["analise"].format(
            papel=PAPEIS[lang][r["papel"]],
            ini=ex[0],
            fim=ex[-1],
            ultima=r["ultima_data_8k"],
            t0=tri[0],
            t1=tri[1],
            data=r["data_do_calculo"],
        )
    )
    if r.get("data_real_do_calculo"):
        out.append(t["data_real"].format(data=r["data_real_do_calculo"]))
    out.append(t["observadas"].format(n=contagem_no_texto(r["observadas"], lang)))
    f = r.get("fracao")
    if f:
        linha = t["fracao"].format(
            obs=contagem(f["observadas"], lang),
            plan=contagem(f["planejadas"], lang),
            t=numero(f["observada"], 3, lang),
            esp=numero(f["esperada"], 3, lang),
        )
        out.append(linha + (" " + t["fracao_menor"] if f["observada"] < f["esperada"] else ""))
    dec = r.get("decisao")
    if dec and r["papel"] == analises.INTERMEDIARIA:
        fr = dec["fronteira"]
        if fr["testa"]:
            c1, gasto = numero(fr["c1"], 3, lang), numero(fr["gasto"], 4, lang)
            out.append(t["fronteira_i"].format(t1=numero(fr["t1"], 3, lang), c1=c1, gasto=gasto))
        else:
            out.append(t["borda"].format(t1=numero(fr["t1"], 3, lang)))
    if dec and r["papel"] == analises.FINAL:
        if dec["parou_na_intermediaria"]:
            out.append(t["parou"])
        else:
            out.append(
                t["fronteira_f"].format(
                    obs_i=contagem(dec["observadas_da_intermediaria"], lang),
                    obs=contagem(dec["observadas"], lang),
                    t1l=numero(dec["t1_linha"], 3, lang),
                    c2=numero(dec["principal"]["fronteira"], 3, lang),
                )
            )
    p = r["principal"]
    dr, erro, z = pontos(p["dr"], lang), pontos(p["erro"], lang), numero(p["z"], 3, lang)
    out.append(t["principal_linha"].format(dr=dr, erro=erro, z=z))
    if dec:
        d = dec["principal"]
        out.append(
            t["decisao"].format(
                z=numero(d["z"], 3, lang),
                fator=numero(d["fator_de_escala"], 2, lang),
                zc=numero(d["z_corrigida"], 3, lang),
                fr=numero(d["fronteira"], 3, lang),
                res=_resultado(d["rejeita"], lang),
            )
        )
    if dec and r["papel"] == analises.FINAL:
        s = dec["secundarias"]
        regra = {"holm": "regra_holm", "bonferroni": "regra_bonferroni"}.get(
            s["C1"].get("regra", "holm"), "regra_nenhuma"
        )
        out.append(
            t["holm"].format(
                regra=t[regra],
                p1=numero(s["C1"]["p"], 4, lang),
                r1=_secundaria(s["C1"], lang),
                p2=numero(s["R2a"]["p"], 4, lang),
                r2=_secundaria(s["R2a"], lang),
            )
        )
    quedas = r["cobertura"].get("abaixo_de_metade")
    if quedas:  # seção 5, item 2: no resumo, ao lado do resultado
        out.append(t["quedas_resumo"].format(lista=_quedas(quedas)))
    return out


def _secundarias(r: Mapping[str, Any], lang: str) -> list[str]:
    t = T[lang]
    s, sec = r["decisao"]["secundarias"], r["secundarias"]
    c1 = sec["C1"]
    linhas_c1 = [
        [t["coeficiente"], numero(c1["coeficiente"], 4, lang)],
        [t["erro_c1"], numero(c1["erro"], 4, lang)],
        [t["z"], numero(c1["z"], 3, lang)],
        [t["p"], numero(s["C1"]["p"], 4, lang)],
        [t["decisao_holm"], _secundaria(s["C1"], lang)],
    ]
    linhas_r2a = _medidas(sec["R2a"], lang) + [
        [t["r2a_com_valor"], contagem(sec["r2a_com_valor"], lang)],
        [t["p"], numero(s["R2a"]["p"], 4, lang)],
        [t["decisao_holm"], _secundaria(s["R2a"], lang)],
    ]
    cab = [t["medida"], t["valor"]]
    out = ["", t["secundarias"], "", t["c1"], ""] + _tabela(cab, linhas_c1)
    return out + ["", t["r2a"], ""] + _tabela(cab, linhas_r2a)


def _c1_descricao(m: Mapping[str, Any], lang: str) -> list[list[str]]:
    """As linhas da C1 dentro dos decis de ROA ou de crescimento das vendas: só descrição, sem z nem p."""
    t = T[lang]
    linhas = [[t[k], contagem(m[k], lang)] for k in ("empresa_anos", "sem_valor_para_os_decis")]
    linhas += [[t["coeficiente"], numero(m["coeficiente"], 4, lang)], [t["erro_c1"], numero(m["erro"], 4, lang)]]
    if m.get("intervalo_95"):
        a, b = m["intervalo_95"]
        linhas.append([t["intervalo_c1"], f"{numero(a, 4, lang)} {t['ate']} {numero(b, 4, lang)}"])
    return linhas


def _descricoes(d: Mapping[str, Any], lang: str) -> list[str]:
    t = T[lang]
    if not d:
        return []
    cab = [t["medida"], t["valor"]]
    out = ["", t["descricoes"]]
    if "jackknife_por_exercicio" in d:
        linhas = [[k.removeprefix("sem_"), pontos(v, lang)] for k, v in d["jackknife_por_exercicio"].items()]
        out += ["", t["jackknife"], "", t["jackknife_nota"], ""] + _tabela([t["tirado"], t["dr_decis"]], linhas)
    if "variante_d" in d:
        out += ["", t["variante_d"], ""] + _tabela(cab, _medidas(d["variante_d"], lang))
    if "v1_nos_decis_do_z2" in d:
        out += ["", t["z2"], ""] + _tabela(cab, _medidas(d["v1_nos_decis_do_z2"], lang))
    for nome in ("roa", "crescimento_das_vendas"):
        if f"v1_nos_decis_de_{nome}" in d:
            out += ["", t[nome], ""] + _tabela(cab, _medidas(d[f"v1_nos_decis_de_{nome}"], lang))
    if "partes_do_v1" in d:
        out += ["", t["partes_do_v1"], "", t["partes_do_v1_nota"]]
        for nome, m in d["partes_do_v1"].items():
            out += ["", t[f"parte_{nome}"], ""] + _tabela(cab, _medidas(m, lang))
    if any(k.startswith(("r2a_nos_decis_de_", "c1_nos_decis_de_")) for k in d):
        out += ["", t["secundarias_desempenho"], "", t["secundarias_desempenho_nota"]]
        for nome in ("roa", "crescimento_das_vendas"):
            if f"r2a_nos_decis_de_{nome}" in d:
                out += ["", t[f"r2a_{nome}"], ""] + _tabela(cab, _medidas(d[f"r2a_nos_decis_de_{nome}"], lang))
            if f"c1_nos_decis_de_{nome}" in d:
                out += ["", t[f"c1_{nome}"], ""] + _tabela(cab, _c1_descricao(d[f"c1_nos_decis_de_{nome}"], lang))
    if "sem_entrega_depois_do_corte" in d:
        linhas = [[a, contagem(v, lang)] for a, v in d["sem_entrega_depois_do_corte"].items()]
        out += ["", t["sem_entrega"], ""] + _tabela([t["exercicio"], t["empresa_anos"]], linhas)
    return out


def _limitacoes(lim: Mapping[str, Mapping[str, Any]], lang: str) -> list[str]:
    t = T[lang]
    linhas = [[a] + [contagem(v[c], lang) for c in LIMITACOES] for a, v in lim.items()]
    return ["", t["limitacoes"], ""] + _tabela([t["exercicio"]] + [t[c] for c in LIMITACOES], linhas)


def _emenda_parcial(ep: Mapping[str, Any], lang: str) -> list[str]:
    """A contagem da emenda parcial (EUA-19): por exercício e no total, e as contas do original que faltam na versão
    usada, só as que faltam em alguma empresa-ano."""
    t = T[lang]
    blocos = {**ep["por_exercicio"], t["total"]: ep["total"]}
    cab = [t["exercicio"], *(t[c] for c in EMENDA_PARCIAL), *(t[f"{e}_{x}"] for e, x in MUDANCAS), t["muda_4_ou_5"],
           *(t[f"{e}_{x}"] for e, x in MUDANCAS_V1), t["muda_4_5_ou_v1"]]  # fmt: skip
    linhas = [
        [a]
        + [contagem(v[c], lang) for c in EMENDA_PARCIAL]
        + [contagem(v[e][x], lang) for e, x in MUDANCAS]
        + [contagem(v["muda_4_ou_5"], lang)]
        + [contagem(v[e][x], lang) for e, x in MUDANCAS_V1]
        + [contagem(v["muda_4_5_ou_v1"], lang)]
        for a, v in blocos.items()
    ]
    out = ["", t["emenda_parcial"], "", t["emenda_parcial_nota"], ""] + _tabela(cab, linhas)
    contas = [c for c in ep["total"]["por_conta"] if any(v["por_conta"][c] != 0 for v in blocos.values())]
    if not contas:
        return out + ["", t["sem_contas_faltando"]]
    linhas = [[f"`{c}`"] + [contagem(v["por_conta"][c], lang) for v in blocos.values()] for c in contas]
    return out + ["", t["emenda_por_conta"], ""] + _tabela([t["conta"], *blocos], linhas)


def _cobertura(cob: Mapping[str, Any], lang: str) -> list[str]:
    t = T[lang]
    por, ref = cob["por_exercicio"], cob.get("referencia") or {}
    anos = list(por)
    contas = sorted({k for v in por.values() for k in v})
    linhas = [[f"`{c}`"] + [porcento(por[a].get(c), lang) for a in anos] + [porcento(ref.get(c), lang)] for c in contas]
    out = ["", t["cobertura"], ""] + _tabela([t["conta"], *anos, t["referencia"]], linhas) + [""]
    if not ref:
        out.append(t["sem_referencia"])
    elif cob.get("abaixo_de_metade"):
        out.append(t["quedas"].format(lista=_quedas(cob["abaixo_de_metade"])))
    else:
        out.append(t["sem_quedas"])
    return out


def _leitura(la: Mapping[str, Any], lang: str) -> list[str]:
    t = T[lang]
    chaves = ["empresa_anos", *EXCLUSOES, "nao_financeiras", "avaliadas_v1", "nao_avaliadas_v1"]
    linhas = [[t[k], contagem(la[k], lang)] for k in chaves]
    linhas += [[t[k], porcento(la[k], lang)] for k in ("taxa_de_alerta_v1", "taxa_do_desfecho")]
    cab = [t["medida"], t["valor"]]
    out = ["", t["leitura"].format(ano=la["exercicio"]), ""] + _tabela(cab, linhas)
    return out + ["", t["v1_nos_decis"], ""] + _tabela(cab, _medidas(la["v1"], lang))


def _episodios(ep: Mapping[str, Any], lang: str) -> list[str]:
    t = T[lang]
    linhas = [[t[k], contagem(v, lang)] for k, v in ep.items()]
    return ["", t["episodios"], ""] + _tabela([t["medida"], t["valor"]], linhas)


def _desvios(desvios: Sequence[Mapping[str, Any]], lang: str) -> list[str]:
    """Seção 6: cada desvio com o quê, por quê, quando, o efeito esperado e o commit, do registro em JSON."""
    t = T[lang]
    if not desvios:
        return ["", t["desvios"], "", t["sem_desvios"]]
    linhas = [
        [x["quando"], x[lang]["o_que"], x[lang]["por_que"], x[lang]["efeito"], f"`{x['commit']}`"] for x in desvios
    ]
    cab = [t["quando"], t["o_que"], t["por_que"], t["efeito"], t["commit"]]
    return ["", t["desvios"], ""] + _tabela(cab, linhas)


def documento(r: Mapping[str, Any], lang: str, desvios: Sequence[Mapping[str, Any]] = ()) -> str:
    """O relatório de uma análise numa língua, só com os números do JSON da análise e do registro de desvios (cada
    desvio com `analise`, `quando`, `commit` e, por língua, `o_que`, `por_que` e `efeito`)."""
    if lang not in LINGUAS:
        raise ValueError(f"língua desconhecida: {lang}")
    t = T[lang]
    out = [t["titulo"].format(nome=r["analise"]), "", t["ensaio"] if r["ensaio"] else t["registrada"], ""]
    out += [t["regras"], ""] + _resumo(r, lang)
    out += ["", t["principal"], ""] + _tabela([t["medida"], t["valor"]], _medidas(r["principal"], lang))
    if r["papel"] == analises.FINAL and r.get("decisao"):
        out += _secundarias(r, lang)
    out += _descricoes(r.get("descricoes", {}), lang)
    out += _limitacoes(r["limitacoes"], lang)
    if r.get("emenda_parcial"):
        out += _emenda_parcial(r["emenda_parcial"], lang)
    out += _cobertura(r["cobertura"], lang)
    out += _leitura(r["leitura_anual"], lang)
    out += _episodios(r["episodios"], lang)
    out += _desvios([x for x in desvios if x["analise"] == r["analise"]], lang)
    return "\n".join(out) + "\n"


def caminhos(a: analises.Analise) -> dict[str, Path]:
    """Onde ficam o JSON e os relatórios de uma análise de verdade (seção 6 do rascunho)."""
    return {
        "json": PASTAS["pt"] / f"{a.nome}.json",
        "pt": PASTAS["pt"] / f"{a.nome}.md",
        "en": PASTAS["en"] / f"{a.nome}.md",
    }


def confere_destinos(destinos: Iterable[Path], ensaio: bool, registro: Path = reserva.REGISTRO) -> None:
    """Nada é escrito nas pastas da confirmação antes do congelamento (o registro com o carimbo, conferidos por
    `registro.confere_congelamento`), e o ensaio, que não é resultado, nunca escreve nelas (as saídas dele ficam
    fora, rotuladas "ensaio do código, não é resultado")."""
    pastas = [p.resolve() for p in PASTAS.values()]
    dentro = [d for d in destinos if any(Path(d).resolve().is_relative_to(p) for p in pastas)]
    if not dentro:
        return
    if ensaio:
        raise SystemExit(f"confirmação: o ensaio não escreve nas pastas da confirmação: {dentro[0]}")
    if not congelamento.congelado(registro):
        raise SystemExit(f"confirmação: nada é escrito nas pastas da confirmação antes do congelamento: {dentro[0]}")
    congelamento.confere_congelamento(registro)


def gera(
    resultado: Path, destinos: Mapping[str, Path], desvios: Path | None = None, registro: Path = reserva.REGISTRO
) -> None:
    """Os relatórios de uma análise, do JSON dela (e do registro de desvios, se houver), nas duas línguas juntas."""
    if set(destinos) != set(LINGUAS):
        raise ValueError("o relatório sai nas duas línguas, PT e EN, juntas")
    r = json.loads(resultado.read_text(encoding="utf-8"))
    confere_destinos(destinos.values(), bool(r["ensaio"]), registro)
    lista = json.loads(desvios.read_text(encoding="utf-8")) if desvios else []
    for lang, destino in destinos.items():
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(documento(r, lang, lista), encoding="utf-8")
