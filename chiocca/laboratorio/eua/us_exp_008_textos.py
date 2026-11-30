"""Os textos do documento do resultado do US-EXP-008 (PT e EN), com os campos que `us_exp_008.documento` preenche."""

_COMPLETADAS = (
    "lp_em_t lp_em_t1 sga_em_t sga_em_t1 lp_negativa zero_de_divida neutro_c_AQI neutro_c_DEPI neutro_c_SGAI "
    "neutro_d_AQI neutro_d_DEPI neutro_d_SGAI robustez_c robustez_d"
)

ROTULOS = {
    "pt": {
        "titulo": "Resultado do US-EXP-008, versão 1: o M-score com cobertura ampliada",
        "aviso": "**exploratório, não registrado.** Gerado por `python -m chiocca.laboratorio.eua.us_exp_008 --documentos` a partir de `{id}-v{v}.json`. A parte 1 não usa o desfecho; as partes 2 e 3 usam (o 8-K com o item 4.02 nos 12 meses depois do corte). O mapa congelado e o resultado registrado do estudo dos EUA não mudam; nada disto vale para o Brasil. Nada é chamado de fraude.",
        "conferencia": "**Conferência:** o M-score refeito das contas do mapa congelado, sem completar nada, bate com o da tabela em cada empresa-ano, e as contagens registradas do EUA-03 ({nf} não financeiras, {m} com o M-score calculável) também; com o desfecho, o universo e as DR registradas do v1, do v2 e da regra boba batem com `docs/eua_resultado.json`, e a C1 refeita tem as precisões do US-EXP-005.",
        "parte_1": "Parte 1: a cobertura do M-score, sem o desfecho (2011 a 2024)",
        "universo": "Universo",
        "ea": "empresa-anos",
        "comp": "companhias",
        "outros": 'Células em "outros": {o}; células suprimidas (menos de 5 companhias): {s}.',
        "acrescenta_nota": "Empresa-anos sem o M-score congelado que passam a ter o M-score em cada variante.",
        "por_quintil": "Por quintil de tamanho (ativo total, dentro do exercício)",
        "quintil": "Quintil",
        "por_exercicio": "Por exercício",
        "exercicio": "Exercício",
        "por_setor": "Por setor (SIC de 2 dígitos)",
        "setor": "Setor",
        "completadas": "O que foi completado",
        "o_que": "O que",
        "ordem_completadas": _COMPLETADAS,
        "comp_lp_em_t": "(a) dívida de longo prazo completada em t",
        "comp_lp_em_t1": "(a) dívida de longo prazo completada em t−1",
        "comp_sga_em_t": "(a) SG&A completada em t",
        "comp_sga_em_t1": "(a) SG&A completada em t−1",
        "comp_lp_negativa": "(a) dívida total menor que a parcela corrente (continua ausente)",
        "comp_zero_de_divida": "(b) dívida igual a zero: sem tag de dívida e sem juros em t e em t−1",
        "comp_neutro_c_AQI": "(c) AQI com o valor neutro",
        "comp_neutro_c_DEPI": "(c) DEPI com o valor neutro",
        "comp_neutro_c_SGAI": "(c) SGAI com o valor neutro",
        "comp_neutro_d_AQI": "(d) AQI com o valor neutro",
        "comp_neutro_d_DEPI": "(d) DEPI com o valor neutro",
        "comp_neutro_d_SGAI": "(d) SGAI com o valor neutro",
        "comp_robustez_c": "(c) sem M-score que o teriam com a regra do teste de robustez do estudo 1",
        "comp_robustez_d": "(d) sem M-score que o teriam com a regra do teste de robustez do estudo 1",
        "completadas_nota": "Contagens de empresa-anos entre as {t} não financeiras; a regra do teste de robustez (chiocca/robustez.py) também neutraliza o DEPI e o SGAI com denominador zero e fica só como descrição.",
        "faltam": "Os componentes que continuam faltando",
        "variante": "Variante",
        "sem_m": "sem M-score",
        "faltam_nota": "Entre as não financeiras que continuam sem o M-score em cada variante, quantas não têm cada componente (uma empresa-ano pode faltar em mais de um).",
        "parou": "**A execução parou depois da parte 1:** as variantes {v} não acrescentam nenhuma empresa-ano com o M-score. Pela decisão de Roberto, nada mais é medido antes de voltar a ele.",
        "parte_2": "Parte 2: o alerta de cada variante, sem estratificar e dentro dos decis de alavancagem (2011 a 2024, só descrição)",
        "parte_2_nota": "Nas avaliadas pelo v1. Alerta: M > −1,78. DR em pontos percentuais, com o limite inferior unilateral de 95% do bootstrap por companhia (10.000 reamostragens, semente 20270430). Positivas: {p}; empresa-anos sem alavancagem, fora dos decis: {s}. O histórico de 4.02 entra como descrição.",
        "alerta": "Alerta",
        "em_alerta": "em alerta",
        "dr": "DR",
        "lim": "lim. inf.",
        "dr_decis": "DR nos decis",
        "fora": "decis fora",
        "acrescentadas": "Só nas empresa-anos que cada variante acrescenta",
        "parte_3": "Parte 3: a escolha em 2011 a 2016 e a medida única em 2018 a 2024",
        "passo_1": "Passo 1: as variantes com a DR do alerta nos decis acima de zero em 2011 a 2016",
        "entrou": "entrou",
        "prec5": "precisão nos 5% do topo",
        "sim": "sim",
        "nao": "não",
        "escolhida": "**Escolhida:** {v}.",
        "nenhuma": "**Nenhuma variante entrou no passo 1:** em 2018 a 2024, só a descrição.",
        "medida": "A medida única em 2018 a 2024",
        "medida_nota": "{n} empresa-anos, {c} companhias, {p} positivas. Diferença de precisão contra a alavancagem e DR nos decis do topo de 5%, com o limite inferior do bootstrap por companhia; o congelado, o v1, a C1 e o histórico de 4.02 (desempatado pela alavancagem) são descrição.",
        "ordenacao": "Ordenação",
        "prec": "precisão",
        "lift": "lift",
        "dif5": "dif. nos 5% contra a alavancagem",
        "dr_decis5": "DR nos decis do topo de 5%",
        "criterio": "Critério escrito antes",
        "criterio_nenhuma": "Como nenhuma variante entrou no passo 1, o M-score com cobertura ampliada **não acrescenta** informação além do endividamento em 2018 a 2024.",
        "acrescenta": "A variante escolhida **acrescenta** informação além do endividamento em 2018 a 2024: o limite inferior da DR nos decis do topo de 5% é {a}, e o da diferença de precisão nos 5% contra a alavancagem é {b}, os dois acima de zero.",
        "nao_acrescenta": "A variante escolhida **não acrescenta** informação além do endividamento em 2018 a 2024: o limite inferior da DR nos decis do topo de 5% é {a}, e o da diferença de precisão nos 5% contra a alavancagem é {b}; o critério pede os dois acima de zero.",
    },
    "en": {
        "titulo": "US-EXP-008 result, version 1: the M-score with extended coverage",
        "aviso": "**exploratory, not registered.** Generated by `python -m chiocca.laboratorio.eua.us_exp_008 --documentos` from `{id}-v{v}.json`. Part 1 does not use the outcome; parts 2 and 3 do (the 8-K with item 4.02 within 12 months after the cutoff). The frozen map and the registered result of the US study do not change; none of this carries over to Brazil. Nothing is called fraud.",
        "conferencia": "**Check:** the M-score recomputed from the accounts of the frozen map, completing nothing, matches the table's in each company-year, and so do the registered EUA-03 counts ({nf} non-financial, {m} with a computable M-score); with the outcome, the universe and the registered RDs of v1, v2 and the naive rule match `docs/eua_resultado.json`, and the recomputed C1 has the precisions of US-EXP-005.",
        "parte_1": "Part 1: M-score coverage, without the outcome (2011 to 2024)",
        "universo": "Universe",
        "ea": "company-years",
        "comp": "companies",
        "outros": 'Cells in "other": {o}; suppressed cells (fewer than 5 companies): {s}.',
        "acrescenta_nota": "Company-years without the frozen M-score that get an M-score in each variant.",
        "por_quintil": "By size quintile (total assets, within the fiscal year)",
        "quintil": "Quintile",
        "por_exercicio": "By fiscal year",
        "exercicio": "Fiscal year",
        "por_setor": "By sector (2-digit SIC)",
        "setor": "Sector",
        "completadas": "What was completed",
        "o_que": "What",
        "ordem_completadas": _COMPLETADAS,
        "comp_lp_em_t": "(a) long-term debt completed at t",
        "comp_lp_em_t1": "(a) long-term debt completed at t−1",
        "comp_sga_em_t": "(a) SG&A completed at t",
        "comp_sga_em_t1": "(a) SG&A completed at t−1",
        "comp_lp_negativa": "(a) total debt below the current portion (stays missing)",
        "comp_zero_de_divida": "(b) debt equal to zero: no debt tag and no interest at t and at t−1",
        "comp_neutro_c_AQI": "(c) AQI with the neutral value",
        "comp_neutro_c_DEPI": "(c) DEPI with the neutral value",
        "comp_neutro_c_SGAI": "(c) SGAI with the neutral value",
        "comp_neutro_d_AQI": "(d) AQI with the neutral value",
        "comp_neutro_d_DEPI": "(d) DEPI with the neutral value",
        "comp_neutro_d_SGAI": "(d) SGAI with the neutral value",
        "comp_robustez_c": "(c) without an M-score that would have one under study 1's robustness rule",
        "comp_robustez_d": "(d) without an M-score that would have one under study 1's robustness rule",
        "completadas_nota": "Counts of company-years among the {t} non-financial ones; the robustness test rule (chiocca/robustez.py) also neutralizes DEPI and SGAI with a zero denominator and stays as description only.",
        "faltam": "The components still missing",
        "variante": "Variant",
        "sem_m": "without M-score",
        "faltam_nota": "Among the non-financial company-years still without the M-score in each variant, how many lack each component (a company-year may lack more than one).",
        "parou": "**The run stopped after part 1:** variants {v} add no company-year with an M-score. By Roberto's decision, nothing else is measured before going back to him.",
        "parte_2": "Part 2: each variant's alert, unstratified and within the leverage deciles (2011 to 2024, description only)",
        "parte_2_nota": "Among those evaluated by v1. Alert: M > −1.78. RD in percentage points, with the one-sided 95% lower bound of the bootstrap by company (10,000 resamples, seed 20270430). Positives: {p}; company-years without leverage, outside the deciles: {s}. The 4.02 history enters as description.",
        "alerta": "Alert",
        "em_alerta": "in alert",
        "dr": "RD",
        "lim": "lower bound",
        "dr_decis": "RD in deciles",
        "fora": "deciles out",
        "acrescentadas": "Only in the company-years each variant adds",
        "parte_3": "Part 3: the choice in 2011 to 2016 and the single measure in 2018 to 2024",
        "passo_1": "Step 1: the variants with the alert's within-decile RD above zero in 2011 to 2016",
        "entrou": "entered",
        "prec5": "precision in the top 5%",
        "sim": "yes",
        "nao": "no",
        "escolhida": "**Chosen:** {v}.",
        "nenhuma": "**No variant entered at step 1:** in 2018 to 2024, description only.",
        "medida": "The single measure in 2018 to 2024",
        "medida_nota": "{n} company-years, {c} companies, {p} positives. Precision difference against leverage and the within-decile RD of the top 5%, with the lower bound of the bootstrap by company; the frozen M-score, v1, C1 and the 4.02 history (tie-broken by leverage) are description.",
        "ordenacao": "Ranking",
        "prec": "precision",
        "lift": "lift",
        "dif5": "diff. in the top 5% against leverage",
        "dr_decis5": "within-decile RD of the top 5%",
        "criterio": "Criterion written beforehand",
        "criterio_nenhuma": "Since no variant entered at step 1, the M-score with extended coverage **does not add** information beyond leverage in 2018 to 2024.",
        "acrescenta": "The chosen variant **adds** information beyond leverage in 2018 to 2024: the lower bound of the within-decile RD of the top 5% is {a}, and that of the precision difference in the top 5% against leverage is {b}, both above zero.",
        "nao_acrescenta": "The chosen variant **does not add** information beyond leverage in 2018 to 2024: the lower bound of the within-decile RD of the top 5% is {a}, and that of the precision difference in the top 5% against leverage is {b}; the criterion requires both above zero.",
    },
}

NOMES = {
    "pt": {
        "congelado": "M-score congelado",
        "a": "(a) mesmo conceito",
        "b": "(b) e dívida zero",
        "c": "(c) e valores neutros",
        "d": "(d) (b) e (c)",
        "historico_402": "histórico de 4.02",
        "escolhida": "escolhida",
        "v1": "v1",
        "c1": "C1 (US-EXP-005)",
        "alavancagem": "alavancagem",
        "sorteio": "sorteio",
        "nao_financeiras": "não financeiras",
        "avaliadas_pelo_v1": "avaliadas pelo v1",
        "sem_ativo": "sem ativo",
        "outros": "outros",
    },
    "en": {
        "congelado": "frozen M-score",
        "a": "(a) same concept",
        "b": "(b) and zero debt",
        "c": "(c) and neutral values",
        "d": "(d) (b) and (c)",
        "historico_402": "4.02 history",
        "escolhida": "chosen",
        "v1": "v1",
        "c1": "C1 (US-EXP-005)",
        "alavancagem": "leverage",
        "sorteio": "random draw",
        "nao_financeiras": "non-financial",
        "avaliadas_pelo_v1": "evaluated by v1",
        "sem_ativo": "no assets",
        "outros": "other",
    },
}

# O relatório curto (PT e EN), com os campos que `us_exp_008.relatorio` preenche do resultado. A leitura foi escrita
# para este resultado; `us_exp_008.premissas_da_leitura` confere, no JSON, cada afirmação que não é só um número.
TEXTO_DO_RELATORIO = {
    "pt": """# Relatório curto do US-EXP-008, versão 1

> **exploratório, não registrado.** Gerado por `python -m chiocca.laboratorio.eua.us_exp_008 --documentos` a partir do resultado ([`US-EXP-008-v1.json`](../resultados/US-EXP-008-v1.json); [documento](../resultados/US-EXP-008-v1.md)), pela [ficha](../experimentos/US-EXP-008-v1.md) aprovada por Roberto em 30/11/2026. A parte 1 não usa o desfecho; as partes 2 e 3 usam (o 8-K com o item 4.02 nos 12 meses depois do corte). O mapa congelado e o resultado registrado do estudo dos EUA não mudam; nada disto vale para o Brasil. Nada é chamado de fraude.

- **Conferência:** o M-score refeito das contas do mapa congelado bateu com o da tabela nas {nf} não financeiras, e as contagens do EUA-03, o universo, as DR registradas e a C1 do US-EXP-005 também. A primeira execução parou depois da parte 1, sem medir nada com o desfecho, por um erro no casamento das empresa-anos (corrigido no commit ed70cc4, de onde esta rodou).
- **Cobertura (parte 1, sem o desfecho):** entre as {nf} não financeiras, o M-score calculável vai de {m0} ({p0}) no congelado a {ma} em (a), {mb} em (b), {mc} em (c) e {md} ({pd}) em (d); entre as {ev} avaliadas pelo v1, de {e0} a {ed}. A (a) completou a dívida de longo prazo em só {lp} empresa-anos (em t) e a SG&A em {sga}; a (b) pôs dívida zero em {zero}; a (c) usou o valor neutro no SGAI em {nsgai}, no DEPI em {ndepi} e no AQI em {naqi}. No quintil menor, a cobertura vai de {q0} no congelado a {qa} em (a) e {qb} em (b). Depois da (d), o que mais falta é o LVGI ({lvgi}), o GMI ({gmi}) e o DSRI ({dsri}).
- **O alerta, de 2011 a 2024 (parte 2, só descrição):** o do M-score congelado não tem a DR nos decis com limite inferior acima de zero ({dc}, lim. inf. {dcl}); o de cada variante tem: (a) {da} ({dal}), (b) {db} ({dbl}), (c) {dcc} ({dccl}) e (d) {dd} ({ddl}). Só nas empresa-anos que cada variante acrescenta, a DR nos decis fica entre {amin} e {amax}; a do histórico de 4.02, como descrição, é {dh} ({dhl}).
- **Escolha (2011 a 2016):** as quatro variantes entraram no passo 1; a (b) e a (d) empataram na precisão nos 5% do topo ({prec}), e a ordem das variantes escolheu a (b).
- **Medida única (2018 a 2024; {ea} empresa-anos, {pos} positivas):** nos 5% do topo, a (b) acerta {pb} contra {pa} da alavancagem; a diferença, {dif}, tem limite inferior {difl}, abaixo de zero; a DR nos decis do topo de 5% é {drd}, com limite inferior {drdl}, acima de zero. Como descrição: a C1 acerta {pc1}, o v1 {pv1} e o M-score congelado {pm0}; o histórico de 4.02, desempatado pela alavancagem, acerta {ph}, a mesma precisão da alavancagem, mas o limite inferior da diferença ({hl}) mostra que os dois topos não são os mesmos.
- **Critério escrito antes:** a (b) **não acrescenta** informação além do endividamento em 2018 a 2024. Passa a condição da DR dentro dos decis, mas não a da precisão contra a alavancagem, e o critério pede as duas.
- **Leitura, contra a hipótese escrita antes:** confirma-se. A (a) recupera pouco, porque a dívida de longo prazo quase nunca se completa pelo mesmo conceito, e a (b) recupera mais, sobretudo no quintil menor. Com a cobertura ampliada, o alerta do M-score passa a ter associação com o desfecho além da alavancagem de 2011 a 2024, o que o congelado não tinha; mas, na medida única, a variante escolhida não supera a alavancagem com segurança e fica abaixo da C1.
- **O que isto não diz:** a dívida zero da (b) e os valores neutros da (c) são suposições, que erram em companhias que não etiquetam a dívida ou têm um componente incomum; a parte 2 faz muitas comparações sem correção, e a DR descreve associação, não causa; 2018 a 2024 já entrou no resultado registrado como agregado, e só o teste nos dados reservados confirma; o desfecho é a declaração de não confiabilidade, e a ausência dele não prova ausência de problema.
- **Para a confirmação:** pelo critério da ficha, a variante escolhida não acrescenta. A escolha dos candidatos do laboratório é de Roberto, até 26/02/2027; a C1 do US-EXP-005 continua a anotada.
- **Próximo:** a ficha do US-EXP-006 (a cobertura do rastro do dinheiro), para a aprovação de Roberto.
""",
    "en": """# US-EXP-008 short report, version 1

> **exploratory, not registered.** Generated by `python -m chiocca.laboratorio.eua.us_exp_008 --documentos` from the result ([`US-EXP-008-v1.json`](../../../laboratorio/resultados/US-EXP-008-v1.json); [document](../results/US-EXP-008-v1.md)), under the [card](../experiments/US-EXP-008-v1.md) approved by Roberto on 2026-11-30. Part 1 does not use the outcome; parts 2 and 3 do (the 8-K with item 4.02 within 12 months after the cutoff). The frozen map and the registered result of the US study do not change; none of this carries over to Brazil. Nothing is called fraud.

- **Check:** the M-score recomputed from the accounts of the frozen map matched the table's in the {nf} non-financial company-years, and so did the EUA-03 counts, the universe, the registered RDs and US-EXP-005's C1. The first run stopped after part 1, without measuring anything with the outcome, because of an error matching the company-years (fixed in commit ed70cc4, from which this one ran).
- **Coverage (part 1, without the outcome):** among the {nf} non-financial company-years, the computable M-score goes from {m0} ({p0}) in the frozen one to {ma} in (a), {mb} in (b), {mc} in (c) and {md} ({pd}) in (d); among the {ev} evaluated by v1, from {e0} to {ed}. (a) completed long-term debt in only {lp} company-years (at t) and SG&A in {sga}; (b) set debt to zero in {zero}; (c) used the neutral value in SGAI in {nsgai}, in DEPI in {ndepi} and in AQI in {naqi}. In the smallest quintile, coverage goes from {q0} in the frozen one to {qa} in (a) and {qb} in (b). After (d), what is missing most is LVGI ({lvgi}), GMI ({gmi}) and DSRI ({dsri}).
- **The alert, from 2011 to 2024 (part 2, description only):** the frozen M-score's has no within-decile RD with a lower bound above zero ({dc}, lower bound {dcl}); each variant's has: (a) {da} ({dal}), (b) {db} ({dbl}), (c) {dcc} ({dccl}) and (d) {dd} ({ddl}). Only in the company-years each variant adds, the within-decile RD lies between {amin} and {amax}; that of the 4.02 history, as description, is {dh} ({dhl}).
- **Choice (2011 to 2016):** all four variants entered at step 1; (b) and (d) tied on precision in the top 5% ({prec}), and the order of the variants chose (b).
- **Single measure (2018 to 2024; {ea} company-years, {pos} positives):** in the top 5%, (b) hits {pb} against {pa} for leverage; the difference, {dif}, has a lower bound of {difl}, below zero; the within-decile RD of the top 5% is {drd}, with a lower bound of {drdl}, above zero. As description: C1 hits {pc1}, v1 {pv1} and the frozen M-score {pm0}; the 4.02 history, tie-broken by leverage, hits {ph}, the same precision as leverage, but the lower bound of the difference ({hl}) shows the two tops are not the same.
- **Criterion written beforehand:** (b) **does not add** information beyond leverage in 2018 to 2024. It passes the within-decile RD condition but not the precision-against-leverage condition, and the criterion requires both.
- **Reading, against the hypothesis written beforehand:** confirmed. (a) recovers little, because long-term debt is almost never completed by the same concept, and (b) recovers more, above all in the smallest quintile. With the extended coverage, the M-score alert becomes associated with the outcome beyond leverage from 2011 to 2024, which the frozen one was not; but, in the single measure, the chosen variant does not beat leverage with confidence and stays below C1.
- **What this does not say:** the zero debt of (b) and the neutral values of (c) are assumptions, which fail for companies that do not tag their debt or have an unusual component; part 2 makes many comparisons without correction, and the RD describes association, not cause; 2018 to 2024 already entered the registered result as an aggregate, and only the test on the reserved data confirms; the outcome is the non-reliance statement, and its absence does not prove the absence of a problem.
- **For the confirmation:** by the card's criterion, the chosen variant does not add. The choice of the laboratory candidates is Roberto's, by 2027-02-26; US-EXP-005's C1 remains the one noted.
- **Next:** the US-EXP-006 card (the money-trail coverage), for Roberto's approval.
""",
}
