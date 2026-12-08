"""Os textos do documento do resultado do US-EXP-007 (PT e EN), com os campos que `us_exp_007.documento` preenche."""

ROTULOS = {
    "pt": {
        "titulo": "Resultado do US-EXP-007, versão 1: a linha de base no estilo Bao, um logit nos itens brutos",
        "aviso": "**exploratório, não registrado.** Gerado por `python -m chiocca.laboratorio.eua.us_exp_007 --documentos` a partir de `{id}-v{v}.json`. Só agregados, sem nenhuma lista de companhias; os coeficientes são do modelo, não de uma companhia. O modelo é caixa-preta para quem lê o alerta e nunca entra no produto nem mexe nos motores. O mapa congelado e o resultado registrado do estudo dos EUA não mudam; nada disto vale para o Brasil. O desfecho é a republicação declarada (8-K, item 4.02); um alerta não é acusação. Não é comparável com os números de Bao e outros (2020): outro desfecho, outro período, outra fonte, sem o preço e outro modelo.",
        "universo": "**Universo:** as avaliadas pelo v1 de 2011 a 2024 ({ea} empresa-anos, {c} companhias, {p} positivas), com {i} itens de Bao e outros (2020), sem o preço de fechamento, da versão pública no corte de cada empresa-ano, pelo mapa congelado e pelas tags da ficha, com o sinal do XBRL. O log com sinal item a item, o item ausente em zero com um indicador de ausência por item e a padronização pelo treino; um logit com penalidade L2, o intercepto sem penalidade.",
        "escolha": "A escolha da penalidade (2011 a 2016)",
        "escolha_nota": "**Treino e escolha (2011 a 2016; {ea} empresa-anos, {c} companhias, {p} positivas).** Um rótulo só entra no treino se a janela dele fechou antes do primeiro corte do período de medida: a última janela da escolha fecha em {j} e o primeiro corte da medida é {m}; {f} empresa-anos de 2011 a 2016 ficaram fora do treino por essa regra. A validação cruzada usa {k} dobras por companhia (todas as empresa-anos de uma companhia na mesma dobra). A menor perda logarítmica média fora da dobra escolhe; o empate fica com o λ maior. A precisão nos 5% do topo das dobras é só descrição (ajuste de Roberto de 07/12/2026).",
        "perda": "perda logarítmica média fora da dobra",
        "deviance": "deviance somada nas dobras",
        "precisao_dobras": "precisão nos 5% do topo das dobras (descrição)",
        "escolhido": "escolhido",
        "de": "de",
        "sim": "sim",
        "nao": "não",
        "nenhuma": "nenhuma",
        "final": "**O modelo final:** reestimado com λ = {lam} em todas as empresa-anos do treino, em {i} passos de Newton, e aplicado uma única vez a 2018 a 2024; não há ajuste depois da medida. Colunas constantes no treino, que só são centradas: {cons}.",
        "sem_convergir": "**Atenção: pelo menos um ajuste não convergiu em 100 passos.**",
        "medida": "A medida única (2018 a 2024)",
        "medida_nota": "**Medida única (2018 a 2024; {ea} empresa-anos, {c} companhias, {p} positivas).** Bootstrap por companhia, limite inferior unilateral de 95%. As linhas de base são descrição; o sorteio é o esperado (a taxa do desfecho no período), sem semente.",
        "ordenacao": "Ordenação",
        "precisao": "precisão",
        "lift": "lift",
        "dif": "diferença de precisão nos 5% contra a alavancagem",
        "li": "limite inferior",
        "dr_decis_topo": "DR nos decis de alavancagem do topo de 5%",
        "z2": "Como descrição escrita antes, a DR dentro dos decis do Z'' de Altman do topo de 5% do logit em 2018 a 2024 é {d} (limite inferior {l}).",
        "acrescenta": "**Pelo critério escrito antes, a ordenação do logit acrescenta informação além do endividamento.**",
        "nao_acrescenta": "**Pelo critério escrito antes, a ordenação do logit não acrescenta informação além do endividamento.**",
        "descricoes": "Descrições",
        "ndcg_nota": "**O NDCG@k** (relevância 0 ou 1 e desconto 1 ÷ log2(posição + 1), a função congelada do estudo 2), como em Bao e outros e na nota de Gow; não entra em nenhuma decisão. O do sorteio é o esperado.",
        "sobreposicao": "**A sobreposição, sem o desfecho:** das {k} empresa-anos do topo de 5% do logit em 2018 a 2024, {c1} também estão no topo de 5% da C1 e {r2a} no do R2a.",
        "coef_nota": "**Os coeficientes padronizados do modelo final** (λ = {lam}; o intercepto é {b0}): o do log com sinal de cada item e o do indicador de ausência, nas colunas padronizadas pelo treino. Descrevem o modelo, não uma companhia, e não dizem qual item importa para uma companhia; com itens correlacionados e a penalidade, o sinal de um coeficiente isolado não tem leitura causal.",
        "item": "Item",
        "coef_log": "log com sinal",
        "coef_ausencia": "indicador de ausência",
        "cobertura_nota": "**A cobertura de cada item no universo, por exercício** (a fração das empresa-anos com o item; sem o desfecho). A tag não prova o mesmo conceito do Compustat.",
        "ea": "empresa-anos",
        "detalhes": "**Detalhes de implementação, que a ficha não fixa:** o objetivo do logit é −Σ log-verossimilhança + (λ ÷ 2) × ‖β‖², sem o intercepto na penalidade, e o Newton para quando nenhum coeficiente muda mais de 10⁻¹⁰ (no máximo 100 passos); o item ausente vale zero depois do log com sinal, e as colunas (itens e indicadores) são padronizadas pela média e pelo desvio populacional de todas as linhas do treino (o da dobra, na validação); as dobras sorteiam os CIK em ordem crescente com a semente da ficha, e a dobra é a posição na permutação módulo 5; o empate na perda é uma diferença relativa de no máximo 10⁻¹²; a precisão das dobras soma as positivas do topo de 5% de cada dobra de validação (com o desempate pelo CIK e pelo exercício) e divide pela soma dos topos.",
    },
    "en": {
        "titulo": "Result of US-EXP-007, version 1: the Bao-style baseline, a logit on the raw items",
        "aviso": "**exploratory, not registered.** Generated by `python -m chiocca.laboratorio.eua.us_exp_007 --documentos` from `{id}-v{v}.json`. Aggregates only, with no list of companies; the coefficients are the model's, not a company's. The model is a black box for whoever reads the alert and never enters the product or touches the engines. The frozen map and the registered result of the US study do not change; none of this carries over to Brazil. The outcome is the declared restatement (8-K, item 4.02); an alert is not an accusation. It is not comparable with the figures of Bao et al. (2020): another outcome, another period, another source, no price and another model.",
        "universo": "**Universe:** the company-years evaluated by v1 from 2011 to 2024 ({ea} company-years, {c} companies, {p} positives), with {i} items from Bao et al. (2020), without the closing price, from the public version at each company-year's cutoff, through the frozen map and the card's tags, with the XBRL sign. The signed log item by item, a missing item set to zero with one missingness indicator per item, and standardization by the training data; a logit with an L2 penalty, the intercept unpenalized.",
        "escolha": "The choice of the penalty (2011 to 2016)",
        "escolha_nota": "**Training and choice (2011 to 2016; {ea} company-years, {c} companies, {p} positives).** A label only enters training if its window closed before the first cutoff of the measurement period: the last window of the choice closes on {j} and the first cutoff of the measurement is {m}; {f} company-years from 2011 to 2016 were left out of training by this rule. The cross-validation uses {k} folds by company (all company-years of a company in the same fold). The smallest mean out-of-fold log loss chooses; a tie goes to the larger λ. The precision in the top 5% of the folds is description only (Roberto's adjustment of 2026-12-07).",
        "perda": "mean out-of-fold log loss",
        "deviance": "deviance summed over the folds",
        "precisao_dobras": "precision in the top 5% of the folds (description)",
        "escolhido": "chosen",
        "de": "of",
        "sim": "yes",
        "nao": "no",
        "nenhuma": "none",
        "final": "**The final model:** re-estimated with λ = {lam} on all training company-years, in {i} Newton steps, and applied once to 2018 to 2024; there is no adjustment after the measurement. Columns constant in training, which are only centered: {cons}.",
        "sem_convergir": "**Warning: at least one fit did not converge in 100 steps.**",
        "medida": "The single measurement (2018 to 2024)",
        "medida_nota": "**Single measure (2018 to 2024; {ea} company-years, {c} companies, {p} positives).** Bootstrap by company, one-sided 95% lower bound. The baselines are description; the draw is the expected one (the outcome rate in the period), with no seed.",
        "ordenacao": "Ranking",
        "precisao": "precision",
        "lift": "lift",
        "dif": "precision difference in the top 5% against leverage",
        "li": "lower bound",
        "dr_decis_topo": "RD within leverage deciles of the top 5%",
        "z2": "As description written beforehand, the RD within the Altman Z'' deciles of the logit's top 5% in 2018 to 2024 is {d} (lower bound {l}).",
        "acrescenta": "**By the criterion written beforehand, the logit's ranking adds information beyond leverage.**",
        "nao_acrescenta": "**By the criterion written beforehand, the logit's ranking does not add information beyond leverage.**",
        "descricoes": "Descriptions",
        "ndcg_nota": "**NDCG@k** (relevance 0 or 1 and discount 1 ÷ log2(position + 1), study 2's frozen function), as in Bao et al. and in Gow's note; it enters no decision. The draw's is the expected one.",
        "sobreposicao": "**The overlap, without the outcome:** of the {k} company-years in the logit's top 5% in 2018 to 2024, {c1} are also in C1's top 5% and {r2a} in R2a's.",
        "coef_nota": "**The standardized coefficients of the final model** (λ = {lam}; the intercept is {b0}): that of each item's signed log and that of the missingness indicator, on the columns standardized by the training data. They describe the model, not a company, and do not say which item matters for a company; with correlated items and the penalty, the sign of a single coefficient has no causal reading.",
        "item": "Item",
        "coef_log": "signed log",
        "coef_ausencia": "missingness indicator",
        "cobertura_nota": "**The coverage of each item in the universe, by fiscal year** (the fraction of company-years with the item; without the outcome). The tag does not prove the same concept as Compustat.",
        "ea": "company-years",
        "detalhes": "**Implementation details the card does not fix:** the logit's objective is −Σ log-likelihood + (λ ÷ 2) × ‖β‖², without the intercept in the penalty, and Newton's method stops when no coefficient changes by more than 10⁻¹⁰ (at most 100 steps); a missing item is set to zero after the signed log, and the columns (items and indicators) are standardized by the mean and the population standard deviation of all training rows (the fold's, in validation); the folds shuffle the CIKs in ascending order with the card's seed, and the fold is the position in the permutation modulo 5; a tie in the loss is a relative difference of at most 10⁻¹²; the folds' precision sums the positives in the top 5% of each validation fold (with the CIK and fiscal-year tie-break) and divides by the sum of the tops.",
    },
}

NOMES = {
    "pt": {
        "logit": "logit nos itens brutos",
        "alavancagem": "alavancagem",
        "r2a": "R2a (US-EXP-006 v2)",
        "c1": "C1 (US-EXP-005)",
        "d": "variante (d) do M-score (US-EXP-008)",
        "v1": "v1",
        "historico_402": "histórico de 4.02",
        "sorteio": "sorteio (esperado)",
    },
    "en": {
        "logit": "logit on the raw items",
        "alavancagem": "leverage",
        "r2a": "R2a (US-EXP-006 v2)",
        "c1": "C1 (US-EXP-005)",
        "d": "M-score variant (d) (US-EXP-008)",
        "v1": "v1",
        "historico_402": "4.02 history",
        "sorteio": "draw (expected)",
    },
}

TEXTO_DO_RELATORIO = {
    "pt": """# Relatório curto do US-EXP-007, versão 1

> **exploratório, não registrado.** Gerado por `python -m chiocca.laboratorio.eua.us_exp_007 --documentos` a partir do resultado ([`US-EXP-007-v1.json`](../resultados/US-EXP-007-v1.json); [documento](../resultados/US-EXP-007-v1.md)). Só agregados, sem nenhuma lista de companhias. O modelo é caixa-preta: nunca entra no produto e não mexe nos motores. O mapa congelado e o resultado registrado do estudo dos EUA não mudam; nada disto vale para o Brasil. O desfecho é a republicação declarada; um alerta não é acusação. Não é comparável com os números de Bao e outros (2020).

- **Linha de base:** o universo e as DR registradas bateram ({ea} empresa-anos, {c} companhias, {p} positivas); as linhas de base refeitas têm as mesmas precisões do US-EXP-006 v2, e a C1 é igual à do US-EXP-005.
- **A escolha da penalidade (2011 a 2016):** a perda logarítmica média fora da dobra cai a cada λ da grade, de {perda0} (λ = {l0}) a {perda1} (λ = {lam}), e o escolhido é λ = {lam}, o maior da grade; a precisão nos 5% do topo das dobras, só descrição, também é a maior nesse λ ({pdob}). O modelo final convergiu em {it} passos de Newton, e todos os ajustes da validação convergiram.
- **Medida única (2018 a 2024):** a precisão do logit nos 5% do topo é {p5}, contra {pa} da alavancagem: a diferença é {dif}, com limite inferior {difl}, e essa condição falha; a DR dentro dos decis de alavancagem do seu topo de 5% é {drd}, com limite inferior {drdl}, e essa passa. **Pelo critério escrito antes, o logit nos itens brutos não acrescenta informação além do endividamento.**
- **Comparação, como descrição:** no 1% do topo, o logit fica acima da alavancagem ({p1} contra {pa1}) e atrás só do R2a ({pr1}); nos 5%, fica abaixo do R2a ({pr}), da C1 ({pc}) e da variante (d) ({pd}) e acima do v1 ({pv}), e o histórico de 4.02 empata com a alavancagem ({ph}). A DR dentro dos decis do topo de 5% do logit é menor que a do R2a ({dr}), a da C1 ({dc}) e a da (d) ({dd}). Dentro dos decis do Z'', a DR do logit é {z} (limite inferior {zl}).
- **NDCG@k, só descrição:** no NDCG@1%, o logit fica à frente de todas as ordenações ({n1}, contra {nr1} do R2a); em 2% e 3%, fica atrás do R2a e da (d).
- **A sobreposição, sem o desfecho:** das {k} empresa-anos do topo de 5% do logit, {sc} também estão no topo de 5% da C1 e {sr} no do R2a: o logit escolhe, em boa parte, outras empresa-anos.
- **Leitura:** a régua de cima, um algoritmo sem teoria nos mesmos números, não passa a régua de baixo nos 5% do topo e, nesses mesmos 5%, mesmo com a penalidade mais forte da grade, fica abaixo das ordenações com o mecanismo escrito antes (o R2a, a C1 e a variante (d)). A DR que o logit mostra dentro dos decis de alavancagem não fica de pé dentro dos decis do Z'', o que sugere que ela vem da saúde financeira que o Z'' mede, e não de um sinal próprio de republicação. Como no US-EXP-005, no US-EXP-008 e no US-EXP-006 v2, nenhuma ordenação passa o critério de "acrescenta".
- **O que isto não diz:** o λ escolhido ficou na borda da grade, com a perda ainda caindo, e um λ maior poderia dar uma perda menor; a ficha fixou a grade, e nada foi rodado de novo. O logit é linear no log com sinal de cada item e não vê interações, que um conjunto de árvores como o RUSBoost poderia ver. 2018 a 2024 já entrou no resultado registrado como agregado. A tag não prova o mesmo conceito do Compustat, e alguns itens têm pouca cobertura (o `ivao`, de {iv0} a {iv1} das empresa-anos; o `ppegt` cai de {pp0} em {a0} para {pp1} em {a1}), de modo que os indicadores de ausência levam parte do que o modelo vê. Os coeficientes descrevem o modelo, não uma companhia.
- **Para Roberto:** o RUSBoost, que traria uma dependência nova restrita ao laboratório, fica para a decisão dele, agora que o resultado do logit saiu. Pela ficha, o logit nunca entra no produto, e o US-EXP-007 não traz candidata nova ao teste confirmatório.
""",
    "en": """# US-EXP-007 short report, version 1

> **exploratory, not registered.** Generated by `python -m chiocca.laboratorio.eua.us_exp_007 --documentos` from the result ([`US-EXP-007-v1.json`](../../../laboratorio/resultados/US-EXP-007-v1.json); [document](../results/US-EXP-007-v1.md)). Aggregates only, with no list of companies. The model is a black box: it never enters the product and does not touch the engines. The frozen map and the registered result of the US study do not change; none of this carries over to Brazil. The outcome is the declared restatement; an alert is not an accusation. It is not comparable with the figures of Bao et al. (2020).

- **Baseline:** the universe and the registered RDs matched ({ea} company-years, {c} companies, {p} positives); the redone baselines have the same precisions as in US-EXP-006 v2, and C1 is equal to that of US-EXP-005.
- **The choice of the penalty (2011 to 2016):** the mean out-of-fold log loss falls at each λ of the grid, from {perda0} (λ = {l0}) to {perda1} (λ = {lam}), and the chosen one is λ = {lam}, the largest of the grid; the precision in the top 5% of the folds, description only, is also the highest at this λ ({pdob}). The final model converged in {it} Newton steps, and all validation fits converged.
- **Single measure (2018 to 2024):** the logit's precision in the top 5% is {p5}, against {pa} for leverage: the difference is {dif}, with a lower bound of {difl}, and this condition fails; the RD within the leverage deciles of its top 5% is {drd}, with a lower bound of {drdl}, and this one passes. **By the criterion written beforehand, the logit on the raw items does not add information beyond leverage.**
- **Comparison, as description:** in the top 1%, the logit is above leverage ({p1} against {pa1}) and behind only R2a ({pr1}); in the top 5%, it is below R2a ({pr}), C1 ({pc}) and variant (d) ({pd}) and above v1 ({pv}), and the 4.02 history ties with leverage ({ph}). The RD within the deciles of the logit's top 5% is smaller than that of R2a ({dr}), that of C1 ({dc}) and that of (d) ({dd}). Within the Z'' deciles, the logit's RD is {z} (lower bound {zl}).
- **NDCG@k, description only:** in NDCG@1%, the logit is ahead of all rankings ({n1}, against {nr1} for R2a); at 2% and 3%, it is behind R2a and (d).
- **The overlap, without the outcome:** of the {k} company-years in the logit's top 5%, {sc} are also in C1's top 5% and {sr} in R2a's: the logit picks, to a large extent, other company-years.
- **Reading:** the upper yardstick, an algorithm with no theory on the same numbers, does not beat the lower yardstick in the top 5% and, in that same 5%, even with the strongest penalty of the grid, it is below the rankings with a mechanism written beforehand (R2a, C1 and variant (d)). The RD the logit shows within the leverage deciles does not hold up within the Z'' deciles, which suggests that it comes from the financial health that Z'' measures, not from a signal of restatement of its own. As in US-EXP-005, US-EXP-008 and US-EXP-006 v2, no ranking passes the "adds" criterion.
- **What this does not say:** the chosen λ ended up at the edge of the grid, with the loss still falling, and a larger λ might give a smaller loss; the card fixed the grid, and nothing was run again. The logit is linear in each item's signed log and does not see interactions, which a tree ensemble such as RUSBoost could see. 2018 to 2024 already entered the registered result as an aggregate. The tag does not prove the same concept as Compustat, and some items have little coverage (`ivao`, from {iv0} to {iv1} of company-years; `ppegt` falls from {pp0} in {a0} to {pp1} in {a1}), so the missingness indicators carry part of what the model sees. The coefficients describe the model, not a company.
- **For Roberto:** RUSBoost, which would bring a new dependency restricted to the lab, is left for his decision, now that the logit's result is out. By the card, the logit never enters the product, and US-EXP-007 brings no new candidate for the confirmatory test.
""",
}
