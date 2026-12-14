"""Os textos do documento gerado do US-EXP-009 (PT e EN) e, depois do resultado, o do relatório curto."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from chiocca.laboratorio.eua import us_exp_005 as e5

SINAIS = ("r2a", "c1")
DESEMPENHO = ("roa", "crescimento_das_vendas")
VARIAVEIS = {"alavancagem": "al", "roa": "roa", "crescimento_das_vendas": "cr"}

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


# O relatório curto (PT e EN), escrito depois do resultado, com os campos que `relatorio` preenche do JSON;
# `premissas_da_leitura` confere, no resultado, cada afirmação que não é só um número.
TEXTO_DO_RELATORIO = {
    "pt": """# Relatório curto do US-EXP-009, versão 1

> **exploratório, não registrado.** Gerado por `python -m chiocca.laboratorio.eua.us_exp_009 --documentos` a partir do resultado ([`US-EXP-009-v1.json`](../resultados/US-EXP-009-v1.json); [documento](../resultados/US-EXP-009-v1.md)), pela [ficha](../experimentos/US-EXP-009-v1.md) aprovada por Roberto em 13/12/2026 com os ajustes da leitura de artefato e da barreira. Usa o desfecho (o 8-K com o item 4.02 nos 12 meses depois do corte), só como descrição, nos exercícios de 2011 a 2024, já vistos: não é teste e não escolhe nem descarta candidata. Só agregados, sem nenhuma lista de companhias. O mapa congelado, o resultado registrado do estudo dos EUA e o rascunho da confirmação não mudam; nada disto vale para o Brasil. Um alerta não é acusação.

- **Conferência antes de medir:** o universo ({ue} empresa-anos, {uc} companhias, {up} positivas) e as DR registradas bateram, e também o R2a refeito contra a tabela intermediária do US-EXP-006 v2 e a C1 contra o resultado do US-EXP-005; só então algo foi medido. O ROA e o crescimento das vendas saem das funções da confirmação (`calculo.roa` e `calculo.crescimento_das_vendas`), as únicas importadas dela.
- **A amostra comum:** {ce} empresa-anos de {cc} companhias, com {cp} positivas ({fc} das empresa-anos do universo). Ficam fora {fe} empresa-anos, com {fp} positivas; {rc} delas não têm uma conta do ROA (de {rc0} em 2011 a {rc1} em 2024), e nenhuma sai por ativo médio ≤ 0.
- **A pergunta (parte A, na amostra comum):** a DR do alerta do R2a, {dr} sem estratificar, fica em {r_al} dentro dos decis de alavancagem (intervalo de 95% {r_al_i}, largura {r_al_w}), {r_roa} dentro dos de ROA ({r_roa_i}, largura {r_roa_w}) e {r_cr} dentro dos de crescimento das vendas ({r_cr_i}, largura {r_cr_w}). O coeficiente do percentil da C1 fica em {c_al} dentro dos decis de alavancagem ({c_al_i}, largura {c_al_w}), {c_roa} dentro dos de ROA ({c_roa_i}, largura {c_roa_w}) e {c_cr} dentro dos de crescimento ({c_cr_i}, largura {c_cr_w}). Os quatro intervalos dentro dos decis de ROA e de crescimento ficam acima de zero, como os dois da alavancagem: pela leitura escrita antes, as quatro leituras são "ligado". A leitura de artefato pede, primeiro, o intervalo incluindo o zero, o que não acontece em nenhuma delas.
- **A hipótese escrita antes:** sobre o R2a, confirma-se que a DR dentro dos decis de crescimento das vendas fica acima de zero; quanto a ficar perto da de alavancagem, o que a hipótese não quantificou, ela é {q_cr} dessa DR, e dentro dos decis de ROA, que a hipótese não tratava, {q_roa}. Sobre a C1, não se confirma: o coeficiente não cai dentro dos decis de ROA, sobe ({c_roa} contra {c_al}), e dentro dos de crescimento cai pouco ({c_cr}); a correlação de Spearman da C1 com o ROA, dentro de cada exercício, fica perto de zero (mediana {s_c_roa}). A ficha não mede a diferença entre as colunas, que usam as mesmas empresa-anos: cada intervalo é o de uma medida e não diz se a queda do R2a passa do acaso.
- **Ponte para a confirmação:** no universo inteiro ({ue} empresa-anos), dentro dos decis de alavancagem, a DR do R2a é {p_r} (intervalo {p_ri}) e o coeficiente da C1 {p_c} (intervalo {p_ci}); a restrição à amostra comum muda cada estimativa em menos de um décimo da largura do intervalo.
- **A precisão (parte B, lista de 2011 a 2024):** nos 5% do topo, no universo, o R2a acerta {u_r} e a C1 {u_c}, contra {u_a} da alavancagem e a taxa de base de {u_t}; as duas diferenças contra a alavancagem têm o limite inferior acima de zero ({u_rl} e {u_cl}). Na amostra comum, o limite do R2a não fica acima de zero ({c_rl}), e o da C1 fica ({c_cl}). Nos 10% do topo, nenhum limite fica acima de zero: o do R2a é {u_rl10} no universo e {c_rl10} na amostra comum, e o da C1 {u_cl10} e {c_cl10}, nessa ordem.
- **Dentro das células, para quem não pode escolher pelo ROA nem pelo crescimento:** com o topo de 5% escolhido dentro de cada célula de exercício × decil, na amostra comum, o R2a acerta {t_r_al} nas células de alavancagem, {t_r_roa} nas de ROA e {t_r_cr} nas de crescimento; a C1, {t_c_al}, {t_c_roa} e {t_c_cr}. Nas células de ROA e de crescimento, o R2a fica abaixo da ordenação simples pela alavancagem na mesma amostra ({c_a}), e a C1 fica acima; todos ficam acima da taxa de base ({c_t}).
- **Sem o desfecho:** o alerta do R2a se concentra nos decis mais baixos, em U: {a_roa1} das empresa-anos do primeiro decil de ROA estão em alerta, contra um mínimo de {a_roa_min} nos decis do meio e {a_roa10} no décimo; no crescimento das vendas, {a_cr1}, {a_cr_min} e {a_cr10}. O percentil médio da C1 sobe do quinto ao décimo decil de ROA (de {c1_roa5} para {c1_roa10}) e, no crescimento, é o mais alto no primeiro decil ({c1_cr1}) e o mais baixo no décimo ({c1_cr10}). A correlação de Spearman do R2a com o crescimento das vendas é negativa em todos os {ex} exercícios (mediana {s_r_cr}, de {s_r_cr0} a {s_r_cr1}); as outras três têm mediana menor que 0,1 em módulo (o R2a com o ROA, {s_r_roa}; a C1 com o ROA, {s_c_roa}; a C1 com o crescimento, {s_c_cr}).
- **Leitura:** nestes dados, e pela leitura escrita antes, a ligação do R2a com o desfecho não é artefato de crescimento nem de ROA, e a da C1 também não: dentro dos decis das duas variáveis, as quatro medidas ficam acima de zero. O alerta do R2a anda com o desempenho, concentrado nas empresa-anos de ROA e de crescimento mais baixos, mas, dentro dos decis, a DR dele fica cerca de um quinto abaixo da de dentro dos decis de alavancagem e não some. A precisão mostra outra coisa: escolhido dentro das células de ROA ou de crescimento, o topo do R2a acerta menos que a ordenação pela alavancagem, e o da C1 acerta mais. É descrição em exercícios já vistos, não teste.
- **O que isto não diz:** dez decis são um controle grosso, e dentro de cada decil o ROA e o crescimento ainda variam: a ligação que sobra não prova que os sinais independem do desempenho. Os exercícios de 2011 a 2024 já foram vistos, e só a confirmação, com os exercícios de 2025 em diante, testa. As definições são as da confirmação, sem teste de sensibilidade (o ROA com o lucro líquido inteiro; o crescimento das vendas com as aquisições). São muitas medidas, sem correção para comparações múltiplas. Sobre as {fe} empresa-anos fora da amostra comum, o resultado não diz nada. A DR descreve associação, não causa, e a ausência do desfecho não prova ausência de problema.
- **Para Roberto:** a decisão sobre este resultado é de Roberto. Nada nele muda a confirmação por si: as secundárias só reabrem com um motivo novo e escrito, por decisão de Roberto, antes do congelamento (31/03/2027). Depois da decisão, a ficha da injeção sintética, pelo plano de Roberto de 09/12/2026.

## Depois do relatório

- **Decisão de Roberto de 14/12/2026:** o resultado aceito como está (as quatro leituras são "ligado"), e as secundárias da confirmação (a C1 e o R2a) não reabrem. Ressalva, sem mudar nenhum número: o topo escolhido dentro das células de ROA ou de crescimento não se compara de igual para igual com a ordenação livre pela alavancagem. A alavancagem escolhe à vontade entre as empresa-anos de desempenho baixo, onde o desfecho se concentra; o topo dentro das células é obrigado a se espalhar por todos os decis. A ficha não mediu a alavancagem dentro das mesmas células, e isso não será medido agora. Por isso, o resultado não mostra que o R2a acerta menos que a alavancagem.
""",
    "en": """# US-EXP-009 short report, version 1

> **exploratory, not registered.** Generated by `python -m chiocca.laboratorio.eua.us_exp_009 --documentos` from the result ([`US-EXP-009-v1.json`](../../../laboratorio/resultados/US-EXP-009-v1.json); [document](../results/US-EXP-009-v1.md)), under the [card](../experiments/US-EXP-009-v1.md) approved by Roberto on 2026-12-13 with the adjustments to the artifact reading and to the barrier. It uses the outcome (the 8-K with item 4.02 within 12 months after the cutoff), only as description, in the fiscal years 2011 to 2024, already seen: it is not a test and neither chooses nor discards a candidate. Aggregates only, with no list of companies. The frozen map, the registered result of the US study and the confirmation draft do not change; none of this carries over to Brazil. An alert is not an accusation.

- **Check before measuring:** the universe ({ue} company-years, {uc} companies, {up} positives) and the registered RDs matched, and so did R2a recomputed against the US-EXP-006 v2 intermediate table and C1 against the US-EXP-005 result; only then was anything measured. ROA and sales growth come from the confirmation's functions (`calculo.roa` and `calculo.crescimento_das_vendas`), the only ones imported from it.
- **The common sample:** {ce} company-years of {cc} companies, with {cp} positives ({fc} of the universe's company-years). Left out are {fe} company-years, with {fp} positives; {rc} of them lack an account for ROA (from {rc0} in 2011 to {rc1} in 2024), and none is left out for average assets ≤ 0.
- **The question (part A, in the common sample):** R2a's alert RD, {dr} unstratified, is {r_al} within the leverage deciles (95% interval {r_al_i}, width {r_al_w}), {r_roa} within the ROA deciles ({r_roa_i}, width {r_roa_w}) and {r_cr} within the sales-growth deciles ({r_cr_i}, width {r_cr_w}). C1's percentile coefficient is {c_al} within the leverage deciles ({c_al_i}, width {c_al_w}), {c_roa} within the ROA deciles ({c_roa_i}, width {c_roa_w}) and {c_cr} within the growth deciles ({c_cr_i}, width {c_cr_w}). The four intervals within the ROA and growth deciles lie above zero, as do the two for leverage: by the reading written beforehand, all four readings are "linked". The artifact reading first requires the interval to include zero, which happens in none of them.
- **The hypothesis written beforehand:** on R2a, it is confirmed that the RD within the sales-growth deciles stays above zero; as for staying close to the leverage one, which the hypothesis did not quantify, it is {q_cr} of that RD, and within the ROA deciles, which the hypothesis did not address, {q_roa}. On C1, it is not confirmed: the coefficient does not fall within the ROA deciles, it rises ({c_roa} against {c_al}), and within the growth deciles it falls little ({c_cr}); C1's Spearman correlation with ROA, within each fiscal year, is close to zero (median {s_c_roa}). The card does not measure the difference between the columns, which use the same company-years: each interval belongs to one measure and does not say whether R2a's drop exceeds chance.
- **Bridge to the confirmation:** in the whole universe ({ue} company-years), within the leverage deciles, R2a's RD is {p_r} (interval {p_ri}) and C1's coefficient {p_c} (interval {p_ci}); restricting to the common sample changes each estimate by less than a tenth of the interval's width.
- **Precision (part B, list from 2011 to 2024):** in the top 5%, in the universe, R2a hits {u_r} and C1 {u_c}, against {u_a} for leverage and the base rate of {u_t}; both differences against leverage have a lower bound above zero ({u_rl} and {u_cl}). In the common sample, R2a's lower bound is not above zero ({c_rl}), and C1's is ({c_cl}). In the top 10%, no lower bound is above zero: R2a's is {u_rl10} in the universe and {c_rl10} in the common sample, and C1's {u_cl10} and {c_cl10}, in that order.
- **Within the cells, for someone who cannot choose by ROA or by growth:** with the top 5% chosen within each fiscal year × decile cell, in the common sample, R2a hits {t_r_al} in the leverage cells, {t_r_roa} in the ROA cells and {t_r_cr} in the growth cells; C1, {t_c_al}, {t_c_roa} and {t_c_cr}. In the ROA and growth cells, R2a stays below the plain leverage ranking in the same sample ({c_a}), and C1 stays above it; all stay above the base rate ({c_t}).
- **Without the outcome:** R2a's alert concentrates in the lowest deciles, in a U: {a_roa1} of the company-years in the first ROA decile are in alert, against a minimum of {a_roa_min} in the middle deciles and {a_roa10} in the tenth; in sales growth, {a_cr1}, {a_cr_min} and {a_cr10}. C1's mean percentile rises from the fifth to the tenth ROA decile (from {c1_roa5} to {c1_roa10}) and, in growth, is highest in the first decile ({c1_cr1}) and lowest in the tenth ({c1_cr10}). R2a's Spearman correlation with sales growth is negative in all {ex} fiscal years (median {s_r_cr}, from {s_r_cr0} to {s_r_cr1}); the other three have a median below 0.1 in absolute value (R2a with ROA, {s_r_roa}; C1 with ROA, {s_c_roa}; C1 with growth, {s_c_cr}).
- **Reading:** in these data, and by the reading written beforehand, R2a's link with the outcome is not an artifact of growth or of ROA, and neither is C1's: within the deciles of both variables, all four measures stay above zero. R2a's alert moves with performance, concentrated in the company-years with the lowest ROA and growth, but, within the deciles, its RD stays about a fifth below the one within the leverage deciles and does not vanish. Precision shows something else: chosen within the ROA or growth cells, R2a's top hits less than the leverage ranking, and C1's hits more. It is description in fiscal years already seen, not a test.
- **What this does not say:** ten deciles are a coarse control, and within each decile ROA and growth still vary: the link that remains does not prove that the signals are independent of performance. The fiscal years 2011 to 2024 have already been seen, and only the confirmation, with the fiscal years from 2025 on, tests. The definitions are the confirmation's, with no sensitivity test (ROA with the whole net income; sales growth including acquisitions). There are many measures, with no correction for multiple comparisons. On the {fe} company-years outside the common sample, the result says nothing. The RD describes association, not cause, and the absence of the outcome does not prove the absence of a problem.
- **For Roberto:** the decision on this result is Roberto's. Nothing in it changes the confirmation by itself: the secondary questions only reopen with a new, written reason, by Roberto's decision, before the freeze (2027-03-31). After the decision, the synthetic-injection card, under Roberto's plan of 2026-12-09.

## After the report

- **Roberto's decision of 2026-12-14:** the result accepted as it stands (the four readings are "linked"), and the confirmation's secondary questions (C1 and R2a) do not reopen. Caveat, with no number changed: the top chosen within the ROA or growth cells does not compare like for like with the free ranking by leverage. Leverage chooses at will among the low-performance company-years, where the outcome concentrates; the top within the cells is forced to spread across all deciles. The card did not measure leverage within the same cells, and this will not be measured now. Therefore, the result does not show that R2a hits less than leverage.
""",
}


def _partes(res: Mapping[str, Any]) -> dict[str, Any]:
    """O resultado em dicionários, pelas chaves de cada tabela."""
    a, d = res["parte_a"], res["descricao"]
    return {
        "med": {(x["sinal"], x["variavel"]): x for x in a["medidas"]["celulas"]},
        "lei": {(x["sinal"], x["variavel"]): x["leitura"] for x in a["leituras"]["celulas"]},
        "ponte": {x["sinal"]: x for x in res["ponte"]["medidas"]["celulas"]},
        "prec": {
            am: {x["ordenacao"]: x for x in res["precisao"][am]["ordenacoes"]["celulas"]}
            for am in ("universo", "amostra_comum")
        },
        "topo": {
            (x["sinal"], x["variavel"], x["orcamento"]): x for x in res["precisao_nas_celulas"]["topos"]["celulas"]
        },
        "alerta": {v: [x["fracao_em_alerta_r2a"] for x in _decis(d, v)] for v in DESEMPENHO},
        "pc1": {v: [x["percentil_medio_c1"] for x in _decis(d, v)] for v in DESEMPENHO},
        "sp": {(x["sinal"], x["variavel"]): x for x in d["spearman"]["celulas"]},
        "ex": sorted(d["por_exercicio"]["celulas"], key=lambda x: x["exercicio"]),
    }


def _decis(d: Mapping[str, Any], v: str) -> list[dict[str, Any]]:
    linhas = sorted((x for x in d["por_decil"]["celulas"] if x["variavel"] == v), key=lambda x: x["decil"])
    if [x["decil"] for x in linhas] != list(range(1, 11)):
        raise ValueError(f"os decis de {v} não são os 10")
    return linhas


def premissas_da_leitura(res: Mapping[str, Any]) -> list[str]:
    """As afirmações do relatório curto que não são só números, conferidas no resultado. O relatório foi escrito
    depois do resultado: se uma premissa falhar, ele não é gerado."""
    p = _partes(res)
    med, prec, topo, sp = p["med"], p["prec"], p["topo"], p["sp"]
    est = lambda s, v: med[(s, v)]["estimativa"]  # noqa: E731
    cr, al5 = "crescimento_das_vendas", prec["amostra_comum"]["alavancagem"]["precisao_5%"]
    alerta, pc1 = p["alerta"], p["pc1"]
    cond = {
        "as quatro leituras são ligado": sorted(p["lei"]) == sorted((s, v) for s in SINAIS for v in DESEMPENHO)
        and set(p["lei"].values()) == {"ligado"},
        "os intervalos da alavancagem acima de zero": all(
            med[(s, "alavancagem")]["intervalo_95"][0] > 0 for s in SINAIS
        ),
        "a DR do R2a cai cerca de um quinto (fica entre 75% e 85% da de alavancagem)": all(
            0.75 < est("r2a", v) / est("r2a", "alavancagem") < 0.85 for v in DESEMPENHO
        ),
        "a C1 sobe dentro de ROA e cai menos de um décimo dentro de crescimento": est("c1", "roa")
        > est("c1", "alavancagem")
        > est("c1", cr)
        > 0.9 * est("c1", "alavancagem"),
        "a ponte muda cada estimativa em menos de um décimo da largura": all(
            abs(p["ponte"][s]["estimativa"] - est(s, "alavancagem"))
            < med[(s, "alavancagem")]["largura_do_intervalo"] / 10
            for s in SINAIS
        ),
        "nos 5%, no universo, os dois limites acima de zero": all(
            e5._positivo(prec["universo"][s]["dif_5%_limite_inferior"]) for s in SINAIS
        ),
        "nos 5%, na amostra comum, o R2a não fica acima de zero e a C1 fica": not e5._positivo(
            prec["amostra_comum"]["r2a"]["dif_5%_limite_inferior"]
        )
        and e5._positivo(prec["amostra_comum"]["c1"]["dif_5%_limite_inferior"]),
        "nos 10%, nenhum limite acima de zero": not any(
            e5._positivo(prec[am][s]["dif_10%_limite_inferior"]) for am in prec for s in SINAIS
        ),
        "nas células de ROA e de crescimento, o R2a abaixo da alavancagem e a C1 acima": all(
            topo[("r2a", v, "5%")]["precisao"] < al5 < topo[("c1", v, "5%")]["precisao"] for v in DESEMPENHO
        ),
        "todos os topos nas células acima da taxa de base": all(
            x["precisao"] > res["precisao_nas_celulas"]["taxa_de_base"] for x in topo.values()
        ),
        "o alerta do R2a em U, com o máximo no primeiro decil": all(
            f[0] == max(f) and min(f) == min(f[1:9]) < f[9] for f in alerta.values()
        ),
        "o percentil da C1 sobe do quinto ao décimo decil de ROA": all(
            a < b for a, b in zip(pc1["roa"][4:], pc1["roa"][5:])
        ),
        "o percentil da C1 no crescimento: o máximo no primeiro decil e o mínimo no décimo": pc1[cr][0] == max(pc1[cr])
        and pc1[cr][9] == min(pc1[cr]),
        "o Spearman do R2a com o crescimento negativo em todos os exercícios": sp[("r2a", cr)]["maior"] < 0,
        "os outros três Spearman com mediana menor que 0,1 em módulo": len(sp) == 4
        and all(abs(x["mediana"]) < 0.1 for k, x in sp.items() if k != ("r2a", cr)),
        "o Spearman da C1 com o ROA perto de zero": abs(sp[("c1", "roa")]["mediana"]) < 0.05,
        "a conta do ROA ausente contada exata e nenhuma por ativo médio ≤ 0": all(
            isinstance(x["roa_conta_ausente"], int) and x["roa_ativo_medio_nao_positivo"] == 0 for x in p["ex"]
        ),
    }
    return [k for k, ok in cond.items() if not ok]


def relatorio(res: Mapping[str, Any], lang: str) -> str:
    """O relatório curto do US-EXP-009, com os números do JSON do resultado."""
    if falhas := premissas_da_leitura(res):
        raise ValueError("a leitura do relatório não vale para este resultado: " + "; ".join(falhas))
    n, pp, pct = (lambda x: e5._n(int(x), lang)), (lambda x: e5._pp(x, lang)), (lambda x: e5._pct(x, lang))
    coef, f1, f2 = (lambda x: e5._f(x, lang)), (lambda x: e5._f(x, lang, 1)), (lambda x: e5._f(x, lang, 2))
    p = _partes(res)
    med, prec, topo, sp, ex = p["med"], p["prec"], p["topo"], p["sp"], p["ex"]
    u, c, fora = res["universo"], res["amostra_comum"], res["descricao"]["fora_da_amostra_comum"]
    cr = "crescimento_das_vendas"
    intervalo = lambda x, fmt: f"[{fmt(x[0])}; {fmt(x[1])}]"  # noqa: E731
    f: dict[str, str] = {
        "ue": n(u["empresa_anos"]),
        "uc": n(u["companhias"]),
        "up": n(u["positivas"]),
        "ce": n(c["empresa_anos"]),
        "cc": n(c["companhias"]),
        "cp": n(c["positivas"]),
        "fc": pct(c["empresa_anos"] / u["empresa_anos"]),
        "fe": n(fora["empresa_anos"]),
        "fp": n(fora["positivas"]),
        "rc": n(sum(x["roa_conta_ausente"] for x in ex)),
        "rc0": n(ex[0]["roa_conta_ausente"]),
        "rc1": n(ex[-1]["roa_conta_ausente"]),
        "dr": pp(res["parte_a"]["r2a_sem_estratificar"]["dr"]),
    }
    for s, fmt in (("r2a", pp), ("c1", coef)):
        for v, w in VARIAVEIS.items():
            k, x = f"{s[0]}_{w}", med[(s, v)]
            f[k], f[k + "_i"] = fmt(x["estimativa"]), intervalo(x["intervalo_95"], fmt)
            f[k + "_w"] = fmt(x["largura_do_intervalo"]).lstrip("+")
    for v, w in (("roa", "roa"), (cr, "cr")):
        f[f"q_{w}"] = pct(med[("r2a", v)]["estimativa"] / med[("r2a", "alavancagem")]["estimativa"])
    for s, fmt in (("r2a", pp), ("c1", coef)):
        x = p["ponte"][s]
        f[f"p_{s[0]}"], f[f"p_{s[0]}i"] = fmt(x["estimativa"]), intervalo(x["intervalo_95"], fmt)
    for am in ("u", "c"):
        b = prec["universo" if am == "u" else "amostra_comum"]
        for s in SINAIS:
            f[f"{am}_{s[0]}"] = pct(b[s]["precisao_5%"])
            f[f"{am}_{s[0]}l"] = pp(b[s]["dif_5%_limite_inferior"])
            f[f"{am}_{s[0]}l10"] = pp(b[s]["dif_10%_limite_inferior"])
        f[f"{am}_a"], f[f"{am}_t"] = pct(b["alavancagem"]["precisao_5%"]), pct(b["sorteio"]["precisao_5%"])
    for s in SINAIS:
        for v, w in VARIAVEIS.items():
            f[f"t_{s[0]}_{w}"] = pct(topo[(s, v, "5%")]["precisao"])
    for v, w in (("roa", "roa"), (cr, "cr")):
        a = p["alerta"][v]
        f[f"a_{w}1"], f[f"a_{w}_min"], f[f"a_{w}10"] = pct(a[0]), pct(min(a)), pct(a[9])
    pc1 = p["pc1"]
    f |= {
        "c1_roa5": f1(pc1["roa"][4]),
        "c1_roa10": f1(pc1["roa"][9]),
        "c1_cr1": f1(pc1[cr][0]),
        "c1_cr10": f1(pc1[cr][9]),
    }
    rcr = sp[("r2a", cr)]
    f |= {
        "ex": str(rcr["exercicios"]),
        "s_r_cr": f2(rcr["mediana"]),
        "s_r_cr0": f2(rcr["menor"]),
        "s_r_cr1": f2(rcr["maior"]),
        "s_r_roa": f2(sp[("r2a", "roa")]["mediana"]),
        "s_c_roa": f2(sp[("c1", "roa")]["mediana"]),
        "s_c_cr": f2(sp[("c1", cr)]["mediana"]),
    }
    return TEXTO_DO_RELATORIO[lang].format(**f)
