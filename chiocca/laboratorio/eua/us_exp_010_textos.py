"""Os textos do documento gerado do US-EXP-010 (PT e EN) e, depois do resultado, o do relatório curto."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from chiocca.laboratorio.eua import us_exp_005 as e5

MECANICAS = ("despesa", "receita", "margem")
TAMANHOS = (0.01, 0.02, 0.05, 0.10)
SINAIS = ("v1", "mscore", "dpo", "juro", "C1", "R2a", "R2b", "R4")
MENOS_DE_5 = "menos de 5"

NOMES: dict[str, dict[str, str]] = {
    "pt": {
        "despesa": "despesa pelo passivo circulante",
        "receita": "receita pelos recebíveis",
        "margem": "margem",
        "v1": "v1 (alerta)",
        "mscore": "M-score (parte do v1)",
        "dpo": "salto do DPO (parte do v1)",
        "juro": "juro implícito (parte do v1)",
        "C1": "C1 (decil superior)",
        "R2a": "R2a",
        "R2b": "R2b",
        "R4": "R4",
        "sensivel": "sensível",
        "sem_diferenca_distinguivel": "sem diferença distinguível",
        "na_direcao_contraria": "na direção contrária",
        "todas": "todas as elegíveis",
        "tag_estreita": "só com a tag estreita de fornecedores",
        "ativo_anterior_ausente_ou_nao_positivo": "ativo total em t−1 ausente ou não positivo",
        "passivo_circulante_ausente": "passivo circulante ausente",
        "passivo_circulante_abaixo_de_10": "passivo circulante abaixo de 10% do ativo em t−1",
        "fornecedores_abaixo_de_10": "fornecedores (tag larga) abaixo de 10% do ativo em t−1",
        "receita_ausente": "receita ausente",
        "recebiveis_ausentes": "contas a receber ausentes",
        "custo_ausente": "custo das vendas ausente",
        "fornecedores_ausentes": "fornecedores ausentes",
        "sem_margem_mediana": "menos de 3 outros exercícios com a margem",
        "margem_mediana_nao_positiva": "margem mediana não positiva",
    },
    "en": {
        "despesa": "expense through current liabilities",
        "receita": "revenue through receivables",
        "margem": "margin",
        "v1": "v1 (alert)",
        "mscore": "M-score (part of v1)",
        "dpo": "DPO jump (part of v1)",
        "juro": "implied interest rate (part of v1)",
        "C1": "C1 (top decile)",
        "R2a": "R2a",
        "R2b": "R2b",
        "R4": "R4",
        "sensivel": "sensitive",
        "sem_diferenca_distinguivel": "no distinguishable difference",
        "na_direcao_contraria": "in the opposite direction",
        "todas": "all eligible company-years",
        "tag_estreita": "only with the narrow payables tag",
        "ativo_anterior_ausente_ou_nao_positivo": "total assets at t−1 missing or not positive",
        "passivo_circulante_ausente": "current liabilities missing",
        "passivo_circulante_abaixo_de_10": "current liabilities below 10% of assets at t−1",
        "fornecedores_abaixo_de_10": "payables (broad tag) below 10% of assets at t−1",
        "receita_ausente": "revenue missing",
        "recebiveis_ausentes": "receivables missing",
        "custo_ausente": "cost of sales missing",
        "fornecedores_ausentes": "payables missing",
        "sem_margem_mediana": "fewer than 3 other fiscal years with the margin",
        "margem_mediana_nao_positiva": "median margin not positive",
    },
}

ROTULOS: dict[str, dict[str, Any]] = {
    "pt": {
        "titulo": "Resultado do US-EXP-010: a injeção sintética de manipulação conhecida",
        "aviso": "**Exploratório, não registrado.** Gerado de `docs/laboratorio/resultados/{id}-v{v}.json` (ficha "
        "{id}, versão {v}, aprovada por Roberto em 14/12/2026 com três ajustes). Mede sensibilidade, não eficácia: a "
        "mecânica é escolhida por nós, e o resultado diz quanto cada alerta responde a esta manipulação, não quanto "
        "ele encontra manipulação de verdade. Não usa o desfecho; exercícios de 2011 a 2024. Roda antes do "
        "congelamento da confirmação e não escolhe, não descarta nem reordena sinal; não muda a confirmação nem as "
        "secundárias. Um alerta não é acusação.",
        "universo": "Universo: {e} empresa-anos de {c} companhias, as avaliadas pelo v1.",
        "conferencias": "Conferências antes de medir",
        "conferencias_lista": [
            "O universo e a taxa de alerta do v1 de cada exercício batem com o resultado registrado "
            "(`docs/eua_resultado.json`, sem ler o desfecho).",
            "A execução limpa reproduz os sinais e os alertas do v1 da tabela do estudo dos EUA, o R2a, o R2b e o R4 "
            "da tabela intermediária do US-EXP-006 v2 e a C1 de `us_exp_008.c1`.",
            "A injeção de 0% reproduz cada sinal e cada alerta: {despesa} empresa-anos na despesa, {receita} na "
            "receita e {margem} na margem.",
        ],
        "controles": "Os controles negativos exatos: em cada tamanho, nenhum alerta muda; os valores só mudam pelo "
        "arredondamento (o maior desvio relativo ao lado).",
        "mecanica": "Mecânica",
        "sinal": "Sinal",
        "onde": "Onde",
        "empresa_anos": "Empresa-anos",
        "companhias": "Companhias",
        "alertas_que_mudam": "Alertas que mudam",
        "desvio": "Maior desvio relativo",
        "elegibilidade": "Quem recebe cada injeção",
        "elegibilidade_nota": "A elegibilidade é julgada no maior tamanho (10%), então as mesmas empresa-anos "
        "recebem os quatro tamanhos. Os motivos são contados na ordem da ficha (o primeiro que falta).",
        "elegiveis": "Elegíveis",
        "motivo": "Não elegíveis, por motivo",
        "principais": "As medidas principais",
        "principais_nota": "Em cada mecânica, tamanho e sinal: a taxa de alerta antes e depois da injeção nas mesmas "
        "empresa-anos, a diferença (depois − antes) com o intervalo de 95% (diferença ± 1,96 × erro do bootstrap por "
        "companhia, 10.000 reamostragens) e a largura dele, e as frações das que não estavam em alerta e entram e das "
        "que estavam e saem. A leitura é a escrita antes, na ficha; a marca † aponta um par que só muda pelo ativo do "
        'denominador e deu "sensível".',
        "tamanho": "Tamanho",
        "antes": "Antes",
        "depois": "Depois",
        "diferenca": "Diferença",
        "intervalo": "Intervalo de 95%",
        "largura": "Largura",
        "entram": "Entram",
        "saem": "Saem",
        "leitura": "Leitura",
        "recorte": "A margem no recorte G ≤ receita em t (recorte)",
        "recorte_nota": "Ao lado da medida principal da margem, sem teto para G (a do livro), as mesmas medidas e a "
        "mesma leitura nas elegíveis da margem com a receita fictícia G no máximo igual à receita entregue em t, "
        "julgado em cada tamanho. É um recorte: não substitui a medida principal.",
        "recorte_contagem": "Quantas elegíveis da margem ficam no recorte, por exercício (no recorte / elegíveis):",
        "exercicio": "Exercício",
        "intersecao": "As três mecânicas nas mesmas empresa-anos (interseção)",
        "intersecao_nota": "As elegíveis das três mecânicas: {e} empresa-anos de {c} companhias. Para cada sinal e "
        "tamanho, só as medidas nas três; a diferença (depois − antes) e o intervalo de 95% de cada mecânica.",
        "por_exercicio": "A diferença do v1 por exercício",
        "por_exercicio_nota": "Só descrição: a menor e a maior diferença do alerta do v1 entre os exercícios, em cada "
        "mecânica e tamanho (exercícios com pelo menos 5 companhias).",
        "menor": "Menor",
        "maior": "Maior",
        "fora": "Fora da medida",
        "fora_nota": "Para cada sinal, as elegíveis sem o sinal antes da injeção e as que saem da medida porque o "
        "sinal (ou, no v1 e na C1, uma das partes) muda de calculável para não calculável, ou o contrário, depois.",
        "nao_calculavel_antes": "Sem o sinal antes",
        "saem_depois": "Saem depois ({t})",
        "mudanca": "O tamanho da mudança em cada sinal",
        "mudanca_nota": "A mediana e os percentis 10 e 90 da variação do valor (depois − antes), na unidade de cada "
        "sinal; na C1, a variação do percentil (0 a 100).",
        "valor": "Valor",
        "mediana": "Mediana",
        "nomes_dos_valores": {"mscore": "M-score", "dpo": "salto do DPO (dias)", "C1": "percentil da C1",
                              "R2a": "R2a", "R2b": "R2b", "R4": "R4"},  # fmt: skip
        "g": "O tamanho da receita fictícia G na margem",
        "g_nota": "G = X ÷ m, com X = tamanho × ativo total em t−1 e m a margem mediana da companhia nos outros "
        "exercícios; sem teto na medida principal.",
        "g_ativo": "G ÷ ativo em t−1",
        "g_receita": "G ÷ receita em t",
        "limites": "Sensibilidade, não eficácia: só accruals, com a DFC fechada e o caixa intocado; uma de cada vez, "
        "com os limites limpos; só o exercício t, sem imposto e sem a volta em t+1; as linhas da despesa e do custo da "
        "margem são escolhas nossas; muitas medidas sem correção para comparações múltiplas (os intervalos são "
        "descrição); companhias dos EUA, sem valer automaticamente para o Brasil.",
    },
    "en": {
        "titulo": "US-EXP-010 result: synthetic injection of known manipulation",
        "aviso": "**Exploratory, not registered.** Generated from `docs/laboratorio/resultados/{id}-v{v}.json` (card "
        "{id}, version {v}, approved by Roberto on 2026-12-14 with three adjustments). It measures sensitivity, not "
        "effectiveness: the mechanics are chosen by us, and the result says how much each alert responds to this "
        "manipulation, not how much real manipulation it finds. It does not use the outcome; fiscal years 2011 to "
        "2024. It runs before the confirmation freeze and does not choose, discard or reorder any signal; it does not "
        "change the confirmation or the secondary questions. An alert is not an accusation.",
        "universo": "Universe: {e} company-years of {c} companies, those evaluated by v1.",
        "conferencias": "Checks before measuring",
        "conferencias_lista": [
            "The universe and v1's alert rate in each fiscal year match the registered result "
            "(`docs/eua_resultado.json`, without reading the outcome).",
            "The clean run reproduces v1's signals and alerts from the US study table, R2a, R2b and R4 from the "
            "US-EXP-006 v2 intermediate table, and C1 from `us_exp_008.c1`.",
            "The 0% injection reproduces each signal and each alert: {despesa} company-years under expense, {receita} "
            "under revenue and {margem} under margin.",
        ],
        "controles": "The exact negative controls: at each size, no alert changes; values change only by rounding "
        "(the largest relative deviation beside them).",
        "mecanica": "Mechanic",
        "sinal": "Signal",
        "onde": "Where",
        "empresa_anos": "Company-years",
        "companhias": "Companies",
        "alertas_que_mudam": "Alerts that change",
        "desvio": "Largest relative deviation",
        "elegibilidade": "Who receives each injection",
        "elegibilidade_nota": "Eligibility is judged at the largest size (10%), so the same company-years receive the "
        "four sizes. The reasons are counted in the card's order (the first one that fails).",
        "elegiveis": "Eligible",
        "motivo": "Not eligible, by reason",
        "principais": "The main measures",
        "principais_nota": "For each mechanic, size and signal: the alert rate before and after the injection in the "
        "same company-years, the difference (after − before) with the 95% interval (difference ± 1.96 × error from "
        "the bootstrap by company, 10,000 resamples) and its width, and the shares of those not in alert that enter "
        "and of those in alert that leave. The reading is the one written beforehand, in the card; the mark † points "
        'to a pair that changes only through the assets in the denominator and gave "sensitive".',
        "tamanho": "Size",
        "antes": "Before",
        "depois": "After",
        "diferenca": "Difference",
        "intervalo": "95% interval",
        "largura": "Width",
        "entram": "Enter",
        "saem": "Leave",
        "leitura": "Reading",
        "recorte": "Margin in the subset G ≤ revenue at t (subset)",
        "recorte_nota": "Beside the main margin measure, with no cap on G (the book's), the same measures and the same "
        "reading in the margin-eligible company-years whose fictitious revenue G is at most the revenue filed at t, "
        "judged at each size. It is a subset: it does not replace the main measure.",
        "recorte_contagem": "How many margin-eligible company-years fall in the subset, by fiscal year (in the subset "
        "/ eligible):",
        "exercicio": "Fiscal year",
        "intersecao": "The three mechanics on the same company-years (intersection)",
        "intersecao_nota": "The company-years eligible for the three mechanics: {e} company-years of {c} companies. "
        "For each signal and size, only those measured in all three; the difference (after − before) and the 95% "
        "interval of each mechanic.",
        "por_exercicio": "v1's difference by fiscal year",
        "por_exercicio_nota": "Description only: the smallest and the largest difference in v1's alert across fiscal "
        "years, for each mechanic and size (fiscal years with at least 5 companies).",
        "menor": "Smallest",
        "maior": "Largest",
        "fora": "Out of the measure",
        "fora_nota": "For each signal, the eligible company-years without the signal before the injection and those "
        "that leave the measure because the signal (or, for v1 and C1, one of its parts) goes from computable to not "
        "computable, or the reverse, after it.",
        "nao_calculavel_antes": "No signal before",
        "saem_depois": "Leave after ({t})",
        "mudanca": "The size of the change in each signal",
        "mudanca_nota": "The median and the 10th and 90th percentiles of the change in the value (after − before), in "
        "each signal's unit; for C1, the change in the percentile (0 to 100).",
        "valor": "Value",
        "mediana": "Median",
        "nomes_dos_valores": {"mscore": "M-score", "dpo": "DPO jump (days)", "C1": "C1 percentile", "R2a": "R2a",
                              "R2b": "R2b", "R4": "R4"},  # fmt: skip
        "g": "The size of the fictitious revenue G under margin",
        "g_nota": "G = X ÷ m, with X = size × total assets at t−1 and m the company's median margin in its other "
        "fiscal years; no cap in the main measure.",
        "g_ativo": "G ÷ assets at t−1",
        "g_receita": "G ÷ revenue at t",
        "limites": "Sensitivity, not effectiveness: accruals only, with the cash flow statement closed and cash "
        "untouched; one at a time, with the clean thresholds; only fiscal year t, no tax and no reversal in t+1; the "
        "expense lines and the margin's cost lines are our choices; many measures with no correction for multiple "
        "comparisons (the intervals are description); US companies, not automatically valid for Brazil.",
    },
}

# O relatório curto (PT e EN), escrito depois do resultado de 14/12/2026, com os campos que `relatorio` preenche do
# JSON; `premissas_da_leitura` confere, no resultado, cada afirmação que não é só um número.
TEXTO_DO_RELATORIO: dict[str, str] | None = {
    "pt": """# Relatório curto do US-EXP-010, versão 1

> **exploratório, não registrado.** Gerado por `python -m chiocca.laboratorio.eua.us_exp_010 --documentos` a partir do resultado ([`US-EXP-010-v1.json`](../resultados/US-EXP-010-v1.json); [documento](../resultados/US-EXP-010-v1.md)), pela [ficha](../experimentos/US-EXP-010-v1.md) aprovada por Roberto em 14/12/2026 com três ajustes. Não usa o desfecho; exercícios de 2011 a 2024. Mede sensibilidade, não eficácia: a mecânica é escolhida por nós, e o resultado diz quanto cada alerta responde a esta manipulação, não quanto ele encontra manipulação de verdade. Rodou antes do congelamento da confirmação, por decisão de Roberto de 14/12/2026, e, pela regra escrita antes, não escolhe, não descarta nem reordena sinal, e não muda a confirmação nem as secundárias. Só agregados, sem nenhuma lista de companhias; nada disto vale automaticamente para o Brasil. Um alerta não é acusação.

- **Conferências antes de medir:** o universo ({ue} empresa-anos, {uc} companhias) e a taxa de alerta do v1 de cada exercício bateram com o resultado registrado; a execução limpa reproduziu os sinais e os alertas do v1 da tabela do estudo dos EUA, o R2a, o R2b e o R4 da tabela intermediária do US-EXP-006 v2 e a C1; a injeção de 0% reproduziu cada sinal e cada alerta ({z_d} empresa-anos na despesa, {z_r} na receita e {z_m} na margem); e, nos {nc} controles negativos exatos, nenhum alerta mudou, com os valores iguais a menos do arredondamento (o maior desvio relativo fica abaixo de 10⁻¹⁵). Só então algo foi medido.
- **Quem recebe:** {e_d} empresa-anos de {c_d} companhias na despesa, {e_r} de {c_r} na receita e {e_m} de {c_m} na margem. O maior motivo de ficar de fora é, na despesa, o passivo circulante abaixo de 10% do ativo em t−1 ({d_pc}); na receita, as contas a receber ausentes ({r_rec}); e, na margem, a margem mediana não positiva ({m_neg}). Depois da injeção, nenhum sinal sai da medida em mais de 4 empresa-anos.
- **Despesa pelo passivo circulante:** o alerta do v1 quase não se move até 5% ({d_v1_1}, {d_v1_2} e {d_v1_5}; em 2%, na direção contrária) e chega a {d_v1_10} em 10%, sobre uma taxa antes de {d_a}. A parte do M-score responde desde 1% ({d_m_1} em 1%, {d_m_10} em 10%), mas só é calculável em {d_mn} das {e_d} elegíveis. O salto do DPO e o R2a vão na direção contrária em todos os tamanhos ({d_dpo_10} e {d_r2a_10} em 10%), porque, nas {d_l} com a tag larga de fornecedores, a despesa omitida sai também de fornecedores. A C1 responde desde 1% ({d_c1_1} em 1%, {d_c1_10} em 10%), pelo TATA. O R2b, o R4 e o juro implícito não mudam.
- **Receita pelos recebíveis:** o alerta do v1 responde desde 1% ({r_v1_1} em 1%, {r_v1_10} em 10%, sobre uma taxa antes de {r_a}), pela parte do M-score ({r_m_1} em 1%, {r_m_10} em 10%, calculável em {r_mn} das {e_r}); a C1, {r_c1_1} em 1% e {r_c1_10} em 10%. O salto do DPO e o juro implícito não mudam. O R2b vai na direção contrária em todos os tamanhos ({r_r2b_1} em 1%, {r_r2b_10} em 10%), como escrito antes: a direção fixada em 01/12/2026 é a oposta da de recebíveis inflados. O R2a e o R4 só mudam pelo ativo do denominador e caem pouco ({r_r2a_10} e {r_r4_10} em 10%, na direção contrária); nenhum par que só muda pelo denominador deu "sensível".
- **Margem:** a resposta é grande já em 1%: o alerta do v1 vai de {m_a} para {m_v1d_1} ({m_v1_1}), e o da C1, de {m_c1a} para {m_c1d_1}; o salto do DPO e o R2a também respondem ({m_dpo_1} e {m_r2a_1} em 1%). Duas escolhas da mecânica pesam nisso. Com a margem mediana da companhia pequena, a receita fictícia é grande: em 1%, G ÷ ativo em t−1 é {g_1} na mediana e {g99_1} no percentil 99, e G é, na mediana, {gx} vezes o lucro injetado. E o custo dela vai todo para fornecedores, o que sobe o salto do DPO em {m_dpod_1} dias na mediana, em 1%. No recorte G ≤ receita em t, a leitura é a mesma em cada sinal e tamanho: o v1 depois fica em {mr_v1d_1} em 1% ({mr_n_1} empresa-anos) e em {mr_v1d_10} em 10% ({mr_n_10}). O R2b e o R4 vão na direção contrária ({m_r2b_1} e {m_r4_1} em 1%).
- **As três nas mesmas empresa-anos:** nas {ie} empresa-anos de {ic} companhias elegíveis para as três mecânicas, a diferença do v1 em 10% é {i_d10} na despesa, {i_r10} na receita e {i_m10} na margem; em cada tamanho, a diferença do v1 e a da C1 crescem da despesa para a receita e da receita para a margem.
- **A hipótese escrita antes:** (1) vale em parte: a resposta do v1 e da C1 cresce com o tamanho na receita e na margem, mas a do v1 na despesa não (na direção contrária em 2%); e as taxas depois ficam abaixo de 50% em 1%, 2% e 5% na despesa e na receita (a maior, no v1 e na C1, {h1}), mas não na margem, nem no recorte. (2) Confirma-se: na interseção, a receita e a margem movem o v1 e a C1 mais que a despesa, em todos os tamanhos. (3) Confirma-se: na margem, o salto do DPO e o R2a respondem em todos os tamanhos. (4) Confirma-se: o R2b vai na direção contrária na receita e na margem, em todos os tamanhos, também no recorte. (5) Não se confirma como escrita: o R4 não responde à despesa, mas, na receita e na margem, vai na direção contrária ({r_r4_10} e {m_r4_10} em 10%), só pelo ativo, que cresce com a injeção e divide o R4. A leitura escrita antes previa essa saída para esses pares, e nenhum deu "sensível".
- **A frase do livro citada na ficha:** só como descrição, porque os testes do livro são modelos de accruals discricionários por companhia, não os nossos alertas: na despesa e na receita, como no livro, as taxas depois em 1%, 2% e 5% ficam abaixo de 50%; na margem, não.
- **Leitura:** nestes dados, o v1 e a C1 respondem à receita fictícia desde 1%, e à despesa omitida de modo mais fraco: a C1 desde 1%, pelo TATA, e o v1 só em 10%, porque a parte dele que responde, o M-score, só é calculável em cerca de um quarto das elegíveis, e a do DPO vai na direção contrária com a tag larga. Na margem, a resposta diz mais sobre a mecânica que sobre os sinais: a receita fictícia é várias vezes o lucro injetado, e o custo todo em fornecedores move o salto do DPO e o R2a por construção. O R2b e o R4 não respondem a estas mecânicas na direção do alerta: o R2b, pela direção fixada, vai contra recebíveis inflados, e o R4 só vê o que não fecha na DFC, que aqui fecha. Nada disto escolhe, descarta nem reordena sinal.
- **O que isto não diz:** as mecânicas são nossas: só accruals, com a DFC fechada e o caixa intocado, uma empresa-ano de cada vez, só em t, sem imposto e sem a volta em t+1. Uma manipulação real escolhe as contas, mistura linhas e se espalha por vários exercícios, e o R4 procura justamente o que não fecha. As linhas da despesa e do custo da margem são escolhas nossas, sem teste de sensibilidade. Os números limpos são os entregues, e a taxa antes não é a das companhias honestas. São muitas medidas, sem correção para comparações múltiplas: os intervalos são descrição.
- **Para Roberto:** nenhuma conferência nem controle negativo falhou; pela regra escrita antes, nada volta para correção no código da confirmação, e o resultado não muda a confirmação nem as secundárias. A decisão sobre este resultado é de Roberto.

## Depois do relatório

- **Decisão de Roberto de 14/12/2026:** o resultado aceito como está; pela regra escrita antes, ele não escolhe, não descarta nem reordena sinal, e não muda a confirmação nem as secundárias.
- **A margem:** os números dela medem a mecânica, não a sensibilidade dos sinais. O custo inteiro em fornecedores sobe o salto do DPO em {m_dpod_1} dias na mediana em 1%, e a receita fictícia é, na mediana, {gx} vezes o lucro injetado. O recorte G ≤ receita em t não mudou a leitura porque não toca nessa alocação. Os números da margem não podem ser citados como sensibilidade do v1, da C1 ou do R2a à manipulação de margem. Sem versão 2 agora: uma margem com a parte do custo em fornecedores pela própria proporção fornecedores ÷ custo da companhia fica na fila, sem ficha, para depois do congelamento, se Roberto pedir.
- **O R2b:** na receita pelos recebíveis, ele não só vai na direção contrária, como tira do alerta {r_r2b_saem_10} das empresa-anos que estavam nele em 10%. Qualquer uso futuro do R2b tem de dizer isso.
""",
    "en": """# US-EXP-010 short report, version 1

> **exploratory, not registered.** Generated by `python -m chiocca.laboratorio.eua.us_exp_010 --documentos` from the result ([`US-EXP-010-v1.json`](../../../laboratorio/resultados/US-EXP-010-v1.json); [document](../results/US-EXP-010-v1.md)), under the [card](../experiments/US-EXP-010-v1.md) approved by Roberto on 2026-12-14 with three adjustments. It does not use the outcome; fiscal years 2011 to 2024. It measures sensitivity, not effectiveness: the mechanics are chosen by us, and the result says how much each alert responds to this manipulation, not how much real manipulation it finds. It ran before the confirmation freeze, by Roberto's decision of 2026-12-14, and, by the rule written beforehand, it neither chooses, discards nor reorders any signal, and it does not change the confirmation or the secondary questions. Aggregates only, with no list of companies; none of this automatically carries over to Brazil. An alert is not an accusation.

- **Checks before measuring:** the universe ({ue} company-years, {uc} companies) and v1's alert rate in each fiscal year matched the registered result; the clean run reproduced v1's signals and alerts from the US study table, R2a, R2b and R4 from the US-EXP-006 v2 intermediate table, and C1; the 0% injection reproduced each signal and each alert ({z_d} company-years under expense, {z_r} under revenue and {z_m} under margin); and, in the {nc} exact negative controls, no alert changed, with the values equal up to rounding (the largest relative deviation is below 10⁻¹⁵). Only then was anything measured.
- **Who receives it:** {e_d} company-years of {c_d} companies under expense, {e_r} of {c_r} under revenue and {e_m} of {c_m} under margin. The largest reason for staying out is, under expense, current liabilities below 10% of assets at t−1 ({d_pc}); under revenue, missing receivables ({r_rec}); and, under margin, a non-positive median margin ({m_neg}). After the injection, no signal leaves the measure in more than 4 company-years.
- **Expense through current liabilities:** v1's alert barely moves up to 5% ({d_v1_1}, {d_v1_2} and {d_v1_5}; at 2%, in the opposite direction) and reaches {d_v1_10} at 10%, on a rate before of {d_a}. The M-score part responds from 1% ({d_m_1} at 1%, {d_m_10} at 10%), but it is computable in only {d_mn} of the {e_d} eligible. The DPO jump and R2a go in the opposite direction at every size ({d_dpo_10} and {d_r2a_10} at 10%), because, in the {d_l} with the broad payables tag, the omitted expense also comes out of payables. C1 responds from 1% ({d_c1_1} at 1%, {d_c1_10} at 10%), through TATA. R2b, R4 and the implied interest rate do not change.
- **Revenue through receivables:** v1's alert responds from 1% ({r_v1_1} at 1%, {r_v1_10} at 10%, on a rate before of {r_a}), through the M-score part ({r_m_1} at 1%, {r_m_10} at 10%, computable in {r_mn} of the {e_r}); C1, {r_c1_1} at 1% and {r_c1_10} at 10%. The DPO jump and the implied interest rate do not change. R2b goes in the opposite direction at every size ({r_r2b_1} at 1%, {r_r2b_10} at 10%), as written beforehand: the direction fixed on 2026-12-01 is the opposite of inflated receivables. R2a and R4 change only through the assets in the denominator and fall a little ({r_r2a_10} and {r_r4_10} at 10%, in the opposite direction); no pair that changes only through the denominator gave "sensitive".
- **Margin:** the response is large already at 1%: v1's alert goes from {m_a} to {m_v1d_1} ({m_v1_1}), and C1's from {m_c1a} to {m_c1d_1}; the DPO jump and R2a also respond ({m_dpo_1} and {m_r2a_1} at 1%). Two choices in the mechanics weigh on this. With a small median margin for the company, the fictitious revenue is large: at 1%, G ÷ assets at t−1 is {g_1} at the median and {g99_1} at the 99th percentile, and G is, at the median, {gx} times the injected earnings. And its cost goes entirely to payables, which raises the DPO jump by {m_dpod_1} days at the median, at 1%. In the subset G ≤ revenue at t, the reading is the same for each signal and size: v1 after stands at {mr_v1d_1} at 1% ({mr_n_1} company-years) and at {mr_v1d_10} at 10% ({mr_n_10}). R2b and R4 go in the opposite direction ({m_r2b_1} and {m_r4_1} at 1%).
- **The three on the same company-years:** in the {ie} company-years of {ic} companies eligible for all three mechanics, v1's difference at 10% is {i_d10} under expense, {i_r10} under revenue and {i_m10} under margin; at each size, v1's difference and C1's grow from expense to revenue and from revenue to margin.
- **The hypothesis written beforehand:** (1) holds in part: v1's and C1's response grows with size under revenue and margin, but v1's under expense does not (in the opposite direction at 2%); and the rates after stay below 50% at 1%, 2% and 5% under expense and revenue (the largest, in v1 and C1, {h1}), but not under margin, nor in the subset. (2) Confirmed: in the intersection, revenue and margin move v1 and C1 more than expense, at every size. (3) Confirmed: under margin, the DPO jump and R2a respond at every size. (4) Confirmed: R2b goes in the opposite direction under revenue and margin, at every size, also in the subset. (5) Not confirmed as written: R4 does not respond to expense, but, under revenue and margin, it goes in the opposite direction ({r_r4_10} and {m_r4_10} at 10%), only through the assets, which grow with the injection and divide R4. The reading written beforehand foresaw this outcome for these pairs, and none gave "sensitive".
- **The book's sentence quoted in the card:** only as description, because the book's tests are discretionary accrual models by company, not our alerts: under expense and revenue, as in the book, the rates after at 1%, 2% and 5% stay below 50%; under margin, they do not.
- **Reading:** in these data, v1 and C1 respond to fictitious revenue from 1%, and more weakly to the omitted expense: C1 from 1%, through TATA, and v1 only at 10%, because the part of it that responds, the M-score, is computable in only about a quarter of the eligible, and the DPO part goes in the opposite direction with the broad tag. Under margin, the response says more about the mechanics than about the signals: the fictitious revenue is several times the injected earnings, and the whole cost in payables moves the DPO jump and R2a by construction. R2b and R4 do not respond to these mechanics in the alert's direction: R2b, by its fixed direction, goes against inflated receivables, and R4 only sees what does not close in the cash flow statement, which here closes. None of this chooses, discards or reorders any signal.
- **What this does not say:** the mechanics are ours: accruals only, with the cash flow statement closed and cash untouched, one company-year at a time, only in t, no tax and no reversal in t+1. A real manipulation chooses its accounts, mixes lines and spreads over several fiscal years, and R4 looks precisely for what does not close. The expense lines and the margin's cost lines are our choices, with no sensitivity test. The clean numbers are the filed ones, and the rate before is not that of honest companies. There are many measures, with no correction for multiple comparisons: the intervals are description.
- **For Roberto:** no check or negative control failed; by the rule written beforehand, nothing goes back for a correction in the confirmation's code, and the result does not change the confirmation or the secondary questions. The decision on this result is Roberto's.

## After the report

- **Roberto's decision of 2026-12-14:** the result accepted as it stands; by the rule written beforehand, it does not choose, discard or reorder any signal, and does not change the confirmation or the secondary questions.
- **Margin:** its numbers measure the mechanics, not the signals' sensitivity. The whole cost in payables raises the DPO jump by {m_dpod_1} days at the median at 1%, and the fictitious revenue is, at the median, {gx} times the injected earnings. The subset G ≤ revenue at t did not change the reading because it does not touch this allocation. The margin numbers cannot be cited as the sensitivity of v1, C1 or R2a to margin manipulation. No version 2 now: a margin with the part of the cost in payables by the company's own payables ÷ cost ratio stays in the queue, with no card, for after the freeze, if Roberto asks.
- **R2b:** under revenue through receivables, it not only goes in the opposite direction, but takes out of the alert {r_r2b_saem_10} of the company-years that were in it at 10%. Any future use of R2b has to say so.
""",
}


def _t(p: float) -> str:
    return f"{100 * p:.0f}%"


def _n(x: Any, lang: str) -> str:
    return ("menos de 5" if lang == "pt" else "fewer than 5") if x == MENOS_DE_5 else e5._n(int(x), lang)


def _num(x: float | None, lang: str, casas: int = 4) -> str:
    if x is None:
        return "—"
    s = f"{x:.{casas}f}"
    return s.replace(".", ",") if lang == "pt" else s


def _intervalo(x: Sequence[float] | None, lang: str) -> str:
    return "—" if x is None else f"[{e5._pp(x[0], lang)}; {e5._pp(x[1], lang)}]"


def _linha(celulas: Sequence[Any]) -> str:
    return "| " + " | ".join(str(c) for c in celulas) + " |"


def _cabecalho(nomes: Sequence[str]) -> list[str]:
    return [_linha(nomes), _linha(["---"] * len(nomes))]


def _medidas(celulas: Sequence[Mapping[str, Any]], mecanica: str, lang: str) -> list[str]:
    r, nomes = ROTULOS[lang], NOMES[lang]
    out = _cabecalho([r[k] for k in ("sinal", "tamanho", "empresa_anos", "companhias", "antes", "depois", "diferenca",
                                     "intervalo", "largura", "entram", "saem", "leitura")])  # fmt: skip
    por = {(c["sinal"], c["tamanho"]): c for c in celulas if c["mecanica"] == mecanica}
    for k in SINAIS:
        for p in TAMANHOS:
            if (c := por.get((k, p))) is None:
                continue
            marca = " †" if c.get("marcado") else ""
            out.append(_linha([nomes[k], _t(p), e5._n(c["empresa_anos"], lang), e5._n(c["companhias"], lang),
                               e5._pct(c["taxa_antes"], lang), e5._pct(c["taxa_depois"], lang),
                               e5._pp(c["diferenca"], lang), _intervalo(c["intervalo_95"], lang),
                               e5._pp(c["largura_do_intervalo"], lang).lstrip("+"), e5._pct(c["entram"], lang),
                               e5._pct(c["saem"], lang), nomes[c["leitura"]] + marca]))  # fmt: skip
    return out


def _diferenca(c: Mapping[str, Any] | None, lang: str) -> str:
    """A diferença e o intervalo de 95% de uma célula, ou um travessão sem ela."""
    if c is None:
        return "—"
    return f"{e5._pp(c['diferenca'], lang)} {_intervalo(c['intervalo_95'], lang)}"


def documento(res: Mapping[str, Any], lang: str) -> str:
    r, nomes = ROTULOS[lang], NOMES[lang]
    u, conf = res["universo"], res["conferencias"]
    linhas = [
        f"# {r['titulo']}",
        "",
        "> " + r["aviso"].format(id=res["id"], v=res["versao_da_ficha"]),
        "",
        r["universo"].format(e=e5._n(u["empresa_anos"], lang), c=e5._n(u["companhias"], lang)),
        "",
        f"## {r['conferencias']}",
        "",
    ]
    zero = {k: e5._n(v, lang) for k, v in conf["injecao_de_zero"].items()}
    linhas += [f"- {x.format(**zero)}" for x in r["conferencias_lista"]]
    linhas += ["", r["controles"], ""]
    linhas += _cabecalho([r[k] for k in ("mecanica", "sinal", "onde", "tamanho", "empresa_anos", "alertas_que_mudam",
                                         "desvio")])  # fmt: skip
    for c in conf["controles_negativos"]:
        linhas.append(_linha([nomes[c["mecanica"]], nomes[c["sinal"]], nomes[c["onde"]], _t(c["tamanho"]),
                              e5._n(c["empresa_anos"], lang), e5._n(c["alertas_que_mudam"], lang),
                              f"{c['maior_desvio_relativo']:.1e}"]))  # fmt: skip
    linhas += ["", f"## {r['elegibilidade']}", "", r["elegibilidade_nota"], ""]
    linhas += _cabecalho([r["mecanica"], r["elegiveis"], r["companhias"], r["motivo"]])
    for mec in MECANICAS:
        el = res["elegibilidade"][mec]
        motivos = "; ".join(f"{nomes[m]}: {_n(n, lang)}" for m, n in el["nao_elegiveis"].items())
        linhas.append(_linha([nomes[mec], e5._n(el["empresa_anos"], lang), e5._n(el["companhias"], lang), motivos]))
    linhas += ["", f"## {r['principais']}", "", r["principais_nota"]]
    for mec in MECANICAS:
        linhas += ["", f"### {nomes[mec][0].upper()}{nomes[mec][1:]}", ""]
        linhas += _medidas(res["medidas"]["celulas"], mec, lang)
    rec = res["recorte_da_margem"]
    linhas += ["", f"## {r['recorte']}", "", r["recorte_nota"], ""]
    linhas += _medidas(rec["medidas"]["celulas"], "margem", lang)
    linhas += ["", r["recorte_contagem"], ""]
    linhas += _cabecalho([r["exercicio"], *(_t(p) for p in TAMANHOS)])
    cont = {(c["exercicio"], c["tamanho"]): c for c in rec["contagem"]["celulas"]}
    for a in sorted({c["exercicio"] for c in rec["contagem"]["celulas"]}):
        linhas.append(_linha([a, *(f"{e5._n(c['no_recorte'], lang)} / {e5._n(c['elegiveis'], lang)}"
                                   if (c := cont.get((a, p))) else "—" for p in TAMANHOS)]))  # fmt: skip
    inter = res["intersecao"]
    linhas += ["", f"## {r['intersecao']}", "",
               r["intersecao_nota"].format(e=e5._n(inter["empresa_anos"], lang), c=e5._n(inter["companhias"], lang)),
               ""]  # fmt: skip
    linhas += _cabecalho([r["sinal"], r["tamanho"], *(nomes[m] for m in MECANICAS)])
    por_i = {(c["mecanica"], c["sinal"], c["tamanho"]): c for c in inter["medidas"]["celulas"]}
    for k in SINAIS:
        for p in TAMANHOS:
            cel = [por_i.get((m, k, p)) for m in MECANICAS]
            if not any(cel):
                continue
            linhas.append(_linha([nomes[k], _t(p), *(_diferenca(c, lang) for c in cel)]))
    linhas += ["", f"## {r['por_exercicio']}", "", r["por_exercicio_nota"], ""]
    linhas += _cabecalho([r["mecanica"], r["tamanho"], r["menor"], r["maior"]])
    ext = res["v1_por_exercicio"]["extremos"]
    for mec in MECANICAS:
        for p in TAMANHOS:
            if (x := ext.get(f"{mec}_{p:.2f}")) is None:
                continue
            linhas.append(_linha([nomes[mec], _t(p),
                                  f"{e5._pp(x['menor']['diferenca'], lang)} ({x['menor']['exercicio']})",
                                  f"{e5._pp(x['maior']['diferenca'], lang)} ({x['maior']['exercicio']})"]))  # fmt: skip
    linhas += ["", f"## {r['fora']}", "", r["fora_nota"], ""]
    linhas += _cabecalho([r["mecanica"], r["sinal"], r["nao_calculavel_antes"],
                          *(r["saem_depois"].format(t=_t(p)) for p in TAMANHOS)])  # fmt: skip
    for mec in MECANICAS:
        for k in SINAIS:
            f = res["fora_da_medida"][mec][k]
            linhas.append(_linha([nomes[mec], nomes[k], _n(f["nao_calculavel_antes"], lang),
                                  *(_n(f["saem_depois"][f"{p:.2f}"], lang) for p in TAMANHOS)]))  # fmt: skip
    linhas += ["", f"## {r['mudanca']}", "", r["mudanca_nota"], ""]
    linhas += _cabecalho([r["mecanica"], r["tamanho"], r["valor"], r["empresa_anos"], r["mediana"], "P10", "P90"])
    for c in res["tamanho_da_mudanca"]["celulas"]:
        linhas.append(_linha([nomes[c["mecanica"]], _t(c["tamanho"]), r["nomes_dos_valores"][c["valor"]],
                              e5._n(c["empresa_anos"], lang),
                              *(_num(c[q], lang) for q in ("mediana", "p10", "p90"))]))  # fmt: skip
    linhas += ["", f"## {r['g']}", "", r["g_nota"], ""]
    linhas += _cabecalho([r["tamanho"], r["empresa_anos"], *(f"{r[g]}: {q}" for g in ("g_ativo", "g_receita")
                                                             for q in (r["mediana"], "P90", "P99"))])  # fmt: skip
    for c in res["tamanho_de_g"]["celulas"]:
        linhas.append(_linha([_t(c["tamanho"]), e5._n(c["empresa_anos"], lang),
                              *(_num(c[f"{g}_{q}"], lang, 2) for g in ("g_sobre_ativo", "g_sobre_receita")
                                for q in ("mediana", "p90", "p99"))]))  # fmt: skip
    linhas += ["", r["limites"], ""]
    return "\n".join(linhas)


S, Z, C = "sensivel", "sem_diferenca_distinguivel", "na_direcao_contraria"
# Os maiores motivos de ficar de fora, citados no relatório curto.
MAIOR_MOTIVO = {
    "despesa": "passivo_circulante_abaixo_de_10",
    "receita": "recebiveis_ausentes",
    "margem": "margem_mediana_nao_positiva",
}


def _partes(res: Mapping[str, Any]) -> dict[str, dict[Any, Any]]:
    """O resultado em dicionários, pelas chaves de cada tabela."""
    return {
        "med": {(c["mecanica"], c["sinal"], c["tamanho"]): c for c in res["medidas"]["celulas"]},
        "rec": {(c["sinal"], c["tamanho"]): c for c in res["recorte_da_margem"]["medidas"]["celulas"]},
        "inter": {(c["mecanica"], c["sinal"], c["tamanho"]): c for c in res["intersecao"]["medidas"]["celulas"]},
        "mud": {(c["mecanica"], c["valor"], c["tamanho"]): c for c in res["tamanho_da_mudanca"]["celulas"]},
        "g": {c["tamanho"]: c for c in res["tamanho_de_g"]["celulas"]},
    }


def _inteiro(x: Any) -> int:
    return x if isinstance(x, int) else 0


def _tag_larga(res: Mapping[str, Any]) -> int:
    """As elegíveis da despesa com a tag larga de fornecedores: as que ficam fora do controle do R2a."""
    estreita = {c["empresa_anos"] for c in res["conferencias"]["controles_negativos"] if c["onde"] == "tag_estreita"}
    if len(estreita) != 1:
        return 0  # sem um controle só, a premissa da tag larga falha
    return int(res["elegibilidade"]["despesa"]["empresa_anos"]) - estreita.pop()


def premissas_da_leitura(res: Mapping[str, Any]) -> list[str]:
    """As afirmações do relatório curto que não são só números, conferidas no resultado. O relatório foi escrito
    depois do resultado: se uma premissa falhar, ele não é gerado."""
    if TEXTO_DO_RELATORIO is None:
        return ["o relatório curto ainda não foi escrito"]
    try:
        return _premissas(res)
    except (KeyError, ValueError):
        return ["o resultado não tem as células que o relatório cita"]


def _premissas(res: Mapping[str, Any]) -> list[str]:
    p = _partes(res)
    med, rec, inter = p["med"], p["rec"], p["inter"]
    conf, el = res["conferencias"], res["elegibilidade"]
    controles = conf["controles_negativos"]

    def lei(mec: str, s: str) -> list[str]:
        return [med[(mec, s, t)]["leitura"] for t in TAMANHOS]

    def dif(mec: str, s: str) -> list[float]:
        return [med[(mec, s, t)]["diferenca"] for t in TAMANHOS]

    def cresce(xs: Sequence[float]) -> bool:
        return all(a < b for a, b in zip(xs, xs[1:]))

    margem = {(s, t): c for (m, s, t), c in med.items() if m == "margem"}
    cedo = [med[(m, s, t)]["taxa_depois"] for m in ("despesa", "receita") for s in ("v1", "C1") for t in TAMANHOS[:3]]
    saem = [v for m in res["fora_da_medida"].values() for q in m.values() for v in q["saem_depois"].values()]
    cond = {
        "as conferências bateram e nenhum alerta mudou nos controles exatos": conf["universo_e_taxa_do_v1"] == "bate"
        and conf["execucao_limpa"] == "bate"
        and len(controles) == 24
        and all(c["alertas_que_mudam"] == 0 for c in controles),
        "o maior desvio relativo dos controles abaixo de 10⁻¹⁵": max(c["maior_desvio_relativo"] for c in controles)
        < 1e-15,
        "o maior motivo de ficar de fora em cada mecânica": all(
            max(el[m]["nao_elegiveis"], key=lambda k: _inteiro(el[m]["nao_elegiveis"][k])) == k
            for m, k in MAIOR_MOTIVO.items()
        ),
        "nenhum sinal sai da medida em mais de 4 empresa-anos": all(v in (0, MENOS_DE_5) for v in saem),
        "despesa: o v1 sem diferença, contrário em 2% e sensível só em 10%": lei("despesa", "v1") == [Z, C, Z, S],
        "despesa: o M-score e a C1 sensíveis, o DPO e o R2a contrários em todos os tamanhos": lei("despesa", "mscore")
        == lei("despesa", "C1")
        == [S] * 4
        and lei("despesa", "dpo") == lei("despesa", "R2a") == [C] * 4,
        "despesa: o R2b, o R4 e o juro não mudam": all(
            d == 0 for s in ("R2b", "R4", "juro") for d in dif("despesa", s)
        ),
        "despesa: o M-score calculável em cerca de um quarto das elegíveis": 0.2
        < med[("despesa", "mscore", 0.01)]["empresa_anos"] / el["despesa"]["empresa_anos"]
        < 0.3,
        "despesa: há elegíveis com a tag larga de fornecedores": _tag_larga(res) > 0,
        "receita: o v1, o M-score e a C1 sensíveis em todos os tamanhos": all(
            lei("receita", s) == [S] * 4 for s in ("v1", "mscore", "C1")
        ),
        "receita: o DPO e o juro não mudam": all(d == 0 for s in ("dpo", "juro") for d in dif("receita", s)),
        "receita: o R2b, o R2a e o R4 contrários em todos os tamanhos": all(
            lei("receita", s) == [C] * 4 for s in ("R2b", "R2a", "R4")
        ),
        "receita: o M-score calculável em cerca de um quarto das elegíveis": 0.2
        < med[("receita", "mscore", 0.01)]["empresa_anos"] / el["receita"]["empresa_anos"]
        < 0.3,
        "nenhum par marcado": not any(c["marcado"] for c in (*med.values(), *rec.values())),
        "margem: o v1, o M-score, o DPO, a C1 e o R2a sensíveis em todos os tamanhos": all(
            lei("margem", s) == [S] * 4 for s in ("v1", "mscore", "dpo", "C1", "R2a")
        ),
        "margem: o juro não muda, o R2b e o R4 contrários": all(d == 0 for d in dif("margem", "juro"))
        and lei("margem", "R2b") == lei("margem", "R4") == [C] * 4,
        "margem: a resposta grande em 1% (o v1 depois acima de 80%), também no recorte": med[("margem", "v1", 0.01)][
            "taxa_depois"
        ]
        > 0.8
        and rec[("v1", 0.01)]["taxa_depois"] > 0.8,
        "margem: a leitura do recorte é a mesma em cada sinal e tamanho": set(rec) == set(margem)
        and all(rec[k]["leitura"] == margem[k]["leitura"] for k in rec),
        "interseção: o v1 e a C1 crescem da despesa para a receita e para a margem": all(
            inter[("despesa", s, t)]["diferenca"]
            < inter[("receita", s, t)]["diferenca"]
            < inter[("margem", s, t)]["diferenca"]
            for s in ("v1", "C1")
            for t in TAMANHOS
        ),
        "hipótese (1): a resposta do v1 e da C1 cresce na receita e na margem, e a do v1 na despesa não": all(
            cresce(dif(m, s)) for m in ("receita", "margem") for s in ("v1", "C1")
        )
        and not cresce(dif("despesa", "v1")),
        "hipótese (1): as taxas depois abaixo de 50% em 1%, 2% e 5% na despesa e na receita": max(cedo) < 0.5,
        "hipótese (1): na margem, acima de 50% em 1%, também no recorte": med[("margem", "v1", 0.01)]["taxa_depois"]
        > 0.5
        and rec[("v1", 0.01)]["taxa_depois"] > 0.5,
    }
    return [k for k, ok in cond.items() if not ok]


def relatorio(res: Mapping[str, Any], lang: str) -> str:
    """O relatório curto do US-EXP-010, com os números do JSON do resultado."""
    if TEXTO_DO_RELATORIO is None:
        raise ValueError("o relatório curto é escrito depois do resultado")
    if falhas := premissas_da_leitura(res):
        raise ValueError("a leitura do relatório não vale para este resultado: " + "; ".join(falhas))
    n, pp, pct = (lambda x: e5._n(int(x), lang)), (lambda x: e5._pp(x, lang)), (lambda x: e5._pct(x, lang))
    f1, f2 = (lambda x: e5._f(x, lang, 1)), (lambda x: e5._f(x, lang, 2))
    p = _partes(res)
    med, rec, inter, mud, g = p["med"], p["rec"], p["inter"], p["mud"], p["g"]
    el, zero = res["elegibilidade"], res["conferencias"]["injecao_de_zero"]

    def d(mec: str, s: str, t: float) -> str:
        return pp(med[(mec, s, t)]["diferenca"])

    f: dict[str, str] = {
        "ue": n(res["universo"]["empresa_anos"]),
        "uc": n(res["universo"]["companhias"]),
        "nc": n(len(res["conferencias"]["controles_negativos"])),
        "d_pc": n(el["despesa"]["nao_elegiveis"][MAIOR_MOTIVO["despesa"]]),
        "r_rec": n(el["receita"]["nao_elegiveis"][MAIOR_MOTIVO["receita"]]),
        "m_neg": n(el["margem"]["nao_elegiveis"][MAIOR_MOTIVO["margem"]]),
        "d_l": n(_tag_larga(res)),
    }
    for m, k in (("despesa", "d"), ("receita", "r"), ("margem", "m")):
        f[f"z_{k}"] = n(zero[m])
        f[f"e_{k}"], f[f"c_{k}"] = n(el[m]["empresa_anos"]), n(el[m]["companhias"])
    f |= {f"d_v1_{round(100 * t)}": d("despesa", "v1", t) for t in TAMANHOS}
    f |= {
        "d_a": pct(med[("despesa", "v1", 0.10)]["taxa_antes"]),
        "d_m_1": d("despesa", "mscore", 0.01),
        "d_m_10": d("despesa", "mscore", 0.10),
        "d_mn": n(med[("despesa", "mscore", 0.01)]["empresa_anos"]),
        "d_dpo_10": d("despesa", "dpo", 0.10),
        "d_r2a_10": d("despesa", "R2a", 0.10),
        "d_c1_1": d("despesa", "C1", 0.01),
        "d_c1_10": d("despesa", "C1", 0.10),
        "r_v1_1": d("receita", "v1", 0.01),
        "r_v1_10": d("receita", "v1", 0.10),
        "r_a": pct(med[("receita", "v1", 0.10)]["taxa_antes"]),
        "r_m_1": d("receita", "mscore", 0.01),
        "r_m_10": d("receita", "mscore", 0.10),
        "r_mn": n(med[("receita", "mscore", 0.01)]["empresa_anos"]),
        "r_c1_1": d("receita", "C1", 0.01),
        "r_c1_10": d("receita", "C1", 0.10),
        "r_r2b_1": d("receita", "R2b", 0.01),
        "r_r2b_10": d("receita", "R2b", 0.10),
        "r_r2a_10": d("receita", "R2a", 0.10),
        "r_r4_10": d("receita", "R4", 0.10),
        "r_r2b_saem_10": pct(med[("receita", "R2b", 0.10)]["saem"]),
        "m_a": pct(med[("margem", "v1", 0.01)]["taxa_antes"]),
        "m_v1d_1": pct(med[("margem", "v1", 0.01)]["taxa_depois"]),
        "m_v1_1": d("margem", "v1", 0.01),
        "m_c1a": pct(med[("margem", "C1", 0.01)]["taxa_antes"]),
        "m_c1d_1": pct(med[("margem", "C1", 0.01)]["taxa_depois"]),
        "m_dpo_1": d("margem", "dpo", 0.01),
        "m_r2a_1": d("margem", "R2a", 0.01),
        "g_1": f2(g[0.01]["g_sobre_ativo_mediana"]),
        "g99_1": f2(g[0.01]["g_sobre_ativo_p99"]),
        "gx": f1(g[0.01]["g_sobre_ativo_mediana"] / 0.01),
        "m_dpod_1": f1(mud[("margem", "dpo", 0.01)]["mediana"]),
        "mr_v1d_1": pct(rec[("v1", 0.01)]["taxa_depois"]),
        "mr_n_1": n(rec[("v1", 0.01)]["empresa_anos"]),
        "mr_v1d_10": pct(rec[("v1", 0.10)]["taxa_depois"]),
        "mr_n_10": n(rec[("v1", 0.10)]["empresa_anos"]),
        "m_r2b_1": d("margem", "R2b", 0.01),
        "m_r4_1": d("margem", "R4", 0.01),
        "m_r4_10": d("margem", "R4", 0.10),
        "ie": n(res["intersecao"]["empresa_anos"]),
        "ic": n(res["intersecao"]["companhias"]),
        "i_d10": pp(inter[("despesa", "v1", 0.10)]["diferenca"]),
        "i_r10": pp(inter[("receita", "v1", 0.10)]["diferenca"]),
        "i_m10": pp(inter[("margem", "v1", 0.10)]["diferenca"]),
        "h1": pct(
            max(
                med[(m, s, t)]["taxa_depois"]
                for m in ("despesa", "receita")
                for s in ("v1", "C1")
                for t in TAMANHOS[:3]
            )
        ),
    }
    return TEXTO_DO_RELATORIO[lang].format(**f)
