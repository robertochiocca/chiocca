# Ficha US-EXP-007, versão 1: a linha de base no estilo Bao: um logit nos itens brutos

> **exploratório, não registrado.** Gerada por `python -m chiocca.laboratorio.registro --documentos` a partir de `US-EXP-007-v1.json`; ficha 6 da fila do [laboratório dos EUA](../../laboratorio-eua.md). Aprovada por Roberto em 07/12/2026: aprovada com o ajuste da escolha da penalidade, aplicado nesta ficha: o λ é escolhido pela menor perda logarítmica média fora da dobra (a deviance das empresa-anos de validação, somada nas 5 dobras por companhia), não pela precisão nos 5% do topo, porque com 326 positivas em 2011 a 2016 cada dobra tem uns 5 positivos no topo de 5% e a escolha ficaria no ruído; empate: o λ maior; a precisão nos 5% do topo por λ nas dobras fica como descrição. Aceitos como estavam: os 27 itens, sem o preço de fechamento e sem fonte nova; o log com sinal, declarado como escolha nossa; o intervalo de um ano (2017). Rodar e depois fazer um relatório curto, sem voltar a Roberto se a ficha só mudar neste ponto; o RUSBoost fica para depois do resultado do logit.

- **Classificação:** exploratório
- **Usa o desfecho:** sim
- **Exercícios:** de 2011 a 2024
- **Universo:** As avaliadas pelo v1 de 2011 a 2024 (34.984 empresa-anos, 5.959 companhias), como no US-EXP-005, com os itens da versão pública no corte de cada empresa-ano. Treino e escolha dos hiperparâmetros em 2011 a 2016; 2017 de intervalo; uma única medida em 2018 a 2024.

## Objetivo

Medir quanto um modelo sem teoria tira dos números brutos das demonstrações, como em Bao e outros (2020), e saber se ele traz informação sobre a republicação (o 8-K com o item 4.02 nos 12 meses depois do corte) além do endividamento, pelo método do US-EXP-005: a régua de cima, ao lado da régua de baixo, que é a alavancagem. Primeiro, um logit nos itens brutos, sem nenhuma dependência nova; o RUSBoost de Bao só numa decisão separada de Roberto, que traria a dependência (pedido de Roberto de 07/12/2026). A ficha segue as lições do capítulo 26 de Gow e Ding (2024) e da nota de Gow sobre Bao: dobras por companhia, hiperparâmetros fixados só na validação e nenhuma recodificação das fraudes em série.

## Hipótese

Proposta de Claude, aprovada por Roberto em 07/12/2026: no capítulo 26 de Gow e Ding (2024), em 2003 a 2008, a AUC fica em 0,696 no AdaBoost e em 0,676 no RUSBoost, sem método que domine os outros; e, pela nota de Gow, depois da errata de 2022 o NDCG@k do modelo de Bao cai de 0,049 para 0,0237, 13,2% abaixo do logit de Dechow e outros, com 10 fraudes no 1% do topo de 2003 a 2008 contra 8 do logit. Esperamos, então, que o logit nos itens brutos fique perto da C1 e do R2a. Não há expectativa escrita para o critério de "acrescenta", que nenhuma ficha anterior atingiu.

## Linhas de base

- A alavancagem: a ordenação pelo passivo total ÷ ativo total da tabela (a da regra boba), com o desempate da função congelada ordem_da_regra_boba do estudo 2, como no US-EXP-005. É a régua do critério de "acrescenta".
- O R2a do US-EXP-006 v2, a ordenação escolhida naquela avaliação: o valor do R2a, o maior primeiro e sem valor no fim, lido da tabela intermediária do US-EXP-006 v2 pela reserva do laboratório.
- A C1 do US-EXP-005 (o maior percentil, dentro do exercício, entre o TATA, o DSRI e o salto do DPO), refeita pelas mesmas funções.
- A variante (d) do M-score do US-EXP-008: a ordenação pelo valor do M-score da (d), o maior primeiro e sem valor no fim, lida da tabela intermediária do US-EXP-008 pela reserva do laboratório.
- O v1, na ordem do ranking do estudo 2 (ordem_do_motor).
- Como descrição, pela lição de Walker (2021): o histórico de 4.02 conhecido no corte, desempatado pela alavancagem, como no US-EXP-005; e o sorteio com o mesmo orçamento, cuja precisão esperada é a taxa do desfecho no período de medida (analítica, sem semente).

## Métricas

- Escolha (2011 a 2016, sem tocar em 2018 a 2024): para cada valor da penalidade, a perda logarítmica média fora da dobra (a deviance das empresa-anos de validação, somada nas 5 dobras por companhia); a menor escolhe, e o empate fica com o λ maior. A precisão nos 5% do topo das dobras de validação, por λ, fica como descrição.
- Medida única (2018 a 2024): a precisão e o lift nos orçamentos de 1%, 5% e 10% (k = ⌈p × n⌉, a função congelada ranking) do logit e das linhas de base; a diferença pareada de precisão contra a alavancagem, com o bootstrap por companhia (a função congelada do estudo 2) e o limite inferior unilateral de 95%; e a DR dentro dos 10 decis de alavancagem de cada exercício do topo de 5% do logit, combinada como no US-EXP-005. As linhas de base são relatadas com as mesmas métricas, como descrição.
- Descrição: o NDCG@k nos orçamentos de 1%, 2% e 3% (relevância 0 ou 1 e desconto 1 ÷ log2(posição + 1), a função congelada ranking do estudo 2), do logit e das linhas de base, como em Bao e outros e na nota de Gow; não entra em nenhuma decisão.
- Descrição escrita antes (seção 8): a mesma DR do topo de 5% do logit dentro dos 10 decis do Z'' de Altman de cada exercício, com o Z'' do US-EXP-006 v2 lido da tabela intermediária pela reserva do laboratório.
- Descrição: a fração do topo de 5% do logit que também está no topo de 5% da C1 e no do R2a, em 2018 a 2024; os coeficientes padronizados do logit treinado, que são agregados, sem nenhum valor por companhia; e a cobertura de cada item no universo, por exercício, sem o desfecho.

## Parâmetros e sementes

- **Semente:** 20270430
- **Reamostragens:** 10000
- Itens: os de Bao e outros (2020), só os valores de t (sem defasagem), lidos pelo mapa congelado e pelas tags da decisão "Os itens e as tags", com o sinal do XBRL (as contas que o mapa guarda com o sinal da DFP, o custo e os juros, voltam ao sinal do XBRL).
- Transformação: o log com sinal, s(x) = sinal(x) × ln(1 + |x| ÷ 1.000), item a item; depois, a padronização pela média e pelo desvio do treino (o da dobra, na validação cruzada).
- Valores ausentes: o item transformado vale zero e entra um indicador de ausência por item, também padronizado; nenhuma empresa-ano sai por falta de item.
- Modelo: logit com penalidade L2 (o intercepto sem penalidade), estimado por Newton (mínimos quadrados reponderados) em numpy, sem dependência nova e sem pesos por classe.
- Penalidade: λ na grade 0,01, 0,1, 1, 10 e 100, escolhida em 2011 a 2016 por validação cruzada com 5 dobras por companhia (todas as empresa-anos de uma companhia na mesma dobra, sorteadas com a semente), pela menor perda logarítmica média fora da dobra (a deviance das empresa-anos de validação, somada nas 5 dobras); empate: o λ maior. A precisão nos 5% do topo por λ nas dobras fica como descrição. Ajuste de Roberto de 07/12/2026: com 326 positivas em 2011 a 2016, cada dobra tem uns 5 positivos no topo de 5%, e a escolha pela precisão no topo ficaria no ruído.
- Orçamentos: 1%, 5% e 10%; o de 5% decide; NDCG em 1%, 2% e 3%. Decis de alavancagem e do Z'', desempate e valores ausentes da ordenação: os do US-EXP-005. Períodos: treino e escolha em 2011 a 2016; intervalo em 2017; medida em 2018 a 2024.

## Decisões escritas antes de rodar

- **Os itens e as tags:** Os itens de Bao e outros (2020), pelo mnemônico do Compustat, com a fonte no XBRL da versão pública no corte: as contas do mapa congelado onde ele as tem; as outras pelas tags, na ordem de preferência, lidas pela reserva do laboratório (só exercícios de 2011 a 2024, com o filtro antes da leitura). act, o ativo circulante do mapa; ap, os fornecedores do mapa; at, o ativo total do mapa; ceq, o patrimônio líquido do mapa; che, CashCashEquivalentsAndShortTermInvestments, senão CashAndCashEquivalentsAtCarryingValue; cogs, o custo do mapa; csho, CommonStockSharesOutstanding, em ações; dlc, DebtCurrent, senão a soma de LongTermDebtCurrent e ShortTermBorrowings, as tags do mapa; dltis, ProceedsFromIssuanceOfLongTermDebt; dltt, a dívida de longo prazo do mapa; dp, a depreciação do mapa; ib, IncomeLossFromContinuingOperations, senão o lucro líquido do mapa quando não há IncomeLossFromDiscontinuedOperationsNetOfTax; invt, InventoryNet; ivao, LongTermInvestments; ivst, ShortTermInvestments, senão MarketableSecuritiesCurrent; lct, o passivo circulante do mapa; lt, o passivo total do mapa; ni, o lucro líquido do mapa; ppegt, PropertyPlantAndEquipmentGross; pstk, PreferredStockValue; re, RetainedEarningsAccumulatedDeficit; rect, os recebíveis do mapa; sale, a receita do mapa; sstk, ProceedsFromIssuanceOfCommonStock; txp, AccruedIncomeTaxesCurrent; txt, IncomeTaxExpenseBenefit; xint, os juros do mapa. São 27 itens: o 28º, o preço de fechamento, fica de fora (decisão seguinte). A tag não prova o mesmo conceito do Compustat.
- **O preço de fechamento (prcc_f):** Não está nos Financial Statement Data Sets, e trazer preços seria uma fonte nova: fica de fora, e o logit usa 27 itens. Decisão de Roberto de 07/12/2026: os 27 itens aceitos, sem fonte nova.
- **Por que o logit primeiro e o log com sinal:** Pedido de Roberto de 07/12/2026: primeiro um logit, sem dependência nova. Bao e outros usam os valores brutos num conjunto de árvores, que não depende da escala; um logit nos valores em dólares seria dominado pelo tamanho. O log com sinal é monótono item a item (não muda a ordem dentro de cada item) e deixa o modelo linear representar a razão entre dois itens positivos como a diferença dos seus logs, sem índices montados à mão. É uma escolha nossa, não de Bao, e fica declarada; aceita por Roberto em 07/12/2026.
- **Sem a recodificação das fraudes em série:** Bao e outros recodificam os episódios de fraude que atravessam o treino e o teste; a nota de Gow mostra que essa recodificação usa fraudes reveladas depois do período de teste. Aqui não há recodificação: cada empresa-ano tem o rótulo da própria janela (o 8-K com o item 4.02 nos 12 meses depois do seu corte), como no US-EXP-005, e um rótulo só entra no treino se a janela dele fechou antes do primeiro corte do período de medida. Pela lição de Walker (2021), a companhia que já tinha republicado antes do corte não é retirada: o histórico de 4.02 é linha de base, como descrição.
- **Dobras por companhia e hiperparâmetros só na validação:** Como no capítulo 26 de Gow e Ding e na nota de Gow: na validação cruzada, todas as empresa-anos de uma companhia ficam na mesma dobra, para o modelo não ser medido em companhias que ele já viu; a penalidade e todas as outras escolhas (os itens, a transformação, os ausentes e a grade) ficam fixadas com os exercícios de 2011 a 2016, antes de qualquer contato com 2018 a 2024. O modelo final é reestimado em todo o período de 2011 a 2016 com o λ escolhido e aplicado uma única vez a 2018 a 2024; não há ajuste depois da medida.
- **Divisão no tempo:** A do US-EXP-005: 2011 a 2016 para treinar e escolher, 2017 de intervalo e 2018 a 2024 para medir, uma única vez. Bao e outros, e o capítulo 26, deixam 2 anos entre o treino e o teste, porque a fraude da AAER só aparece anos depois; aqui o desfecho fecha 12 meses depois do corte, e a regra do US-EXP-005 (a janela fechada antes do primeiro corte da medida) dá o intervalo de 2017, aceito por Roberto em 07/12/2026. Bao e outros retreinam o modelo a cada ano de teste; aqui o treino é um só, para ter uma única medida, como nas outras fichas.
- **Critério de "acrescenta":** O do US-EXP-005, por extenso: a ordenação do logit acrescenta informação além do endividamento se, em 2018 a 2024, as duas condições valerem: a DR dentro dos decis de alavancagem do seu topo de 5% tem limite inferior acima de zero; e a sua precisão nos 5% do topo supera a da alavancagem, com o limite inferior da diferença pareada acima de zero.
- **Critério de "não acrescenta":** O do US-EXP-005, por extenso: se uma das duas condições falhar em 2018 a 2024, a ordenação do logit não acrescenta informação além do endividamento, mesmo que os orçamentos de 1% e de 10%, o NDCG ou os decis do Z'' mostrem diferença; esses ficam como descrição. A comparação com o R2a, a C1, a (d), o v1 e o histórico de 4.02 é descrição.
- **O RUSBoost: decisão separada:** Só se Roberto aprovar a dependência, numa decisão separada desta ficha: seria a versão 2 desta ficha, com a biblioteca, a versão e o motivo, restrita ao laboratório, e com as mesmas regras (dobras por companhia, hiperparâmetros só em 2011 a 2016, sem recodificação). Esta ficha não instala nada: o ambiente é o mesmo lock. Roberto decide depois do resultado do logit (07/12/2026).
- **Desempate e valores ausentes:** Na ordenação do logit, o desempate é pelo CIK e pelo exercício, crescentes, como nas funções congeladas do estudo 2; toda empresa-ano avaliada pelo v1 recebe uma pontuação (os ausentes já tratados), então nenhuma fica no fim por falta de valor. Nas linhas de base, as regras das fichas de origem.
- **Saída:** Só agregados, num JSON em docs/laboratorio/resultados/ e num documento gerado em PT e EN, sem nenhuma lista de companhias, nem no log; os coeficientes padronizados são agregados; a pontuação por empresa-ano fica em resultados/laboratorio/, fora do Git. Depois, um relatório curto. O modelo nunca entra no produto nem mexe nos motores.

## Entradas

| Entrada | SHA-256 registrado |
| --- | --- |
| `fsds` | `6f8cc3e704d4b53d08a37591ea7721d3b527d3bc8ac730559590b46086072f0c` |
| `submissions` | `ea44648ff0614a20e4cafb9d82b1db265a1e609f1c3b06f590e230d3e44db0cd` |
| `tabela_eua` | `01b036563b7994fb95bd3c01aded0a97db1b5eb032e5031274665795e333bc64` |

## Ambiente

- Python `3.13`
- `requirements-lock.txt`: `86cae631e337d1bf1e9388acbc87e93db22098ccb267e58c489938a29e39b148`

## O que o resultado não pode dizer

- 2018 a 2024 já entrou no resultado registrado como agregado, e os resultados do US-EXP-005, do US-EXP-008 e do US-EXP-006 v2 foram vistos antes desta ficha; a divisão no tempo reduz o viés, mas não o elimina. Só o teste nos dados reservados confirma.
- Não é comparável com os números de Bao e outros nem com os do capítulo 26: outro desfecho (a declaração de não confiabilidade, não a AAER), outro período, outra fonte (o XBRL, não o Compustat), sem o preço e outro modelo. A AUC e o NDCG citados na hipótese são de lá.
- Um logit no log dos itens não é o RUSBoost: um resultado fraco aqui não diz que um conjunto de árvores também seria fraco, e um resultado forte não diz qual item importa para a companhia.
- É caixa-preta para quem lê o alerta: nunca entra no produto. A DR dentro dos decis descreve associação, não causa; o desfecho é a declaração de não confiabilidade, e a ausência dele não prova ausência de problema. Um alerta não é acusação, e nada é chamado de fraude. Os EUA não valem automaticamente para o Brasil.
