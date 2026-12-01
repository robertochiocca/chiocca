# Ficha US-EXP-006, versão 2: a avaliação do rastro do dinheiro

> **exploratório, não registrado.** Gerada por `python -m chiocca.laboratorio.registro --documentos` a partir de `US-EXP-006-v2.json`; ficha 5 da fila do [laboratório dos EUA](../../laboratorio-eua.md). Ainda sem a aprovação de Roberto: nada roda antes dela.

- **Classificação:** exploratório
- **Usa o desfecho:** sim
- **Exercícios:** de 2011 a 2024
- **Universo:** As avaliadas pelo v1 de 2011 a 2024 (34.984 empresa-anos, 5.959 companhias), como no US-EXP-005, com os componentes calculáveis pelas regras da cobertura (US-EXP-006 v1). O R3 e o R5 só existem de 2013 em diante (o histórico de 2 dos 3 exercícios anteriores dentro da reserva), e o R6, de 2012 em diante; no período de escolha, eles contam só com os exercícios em que existem.

## Objetivo

Saber se algum componente do rastro do dinheiro (docs/rastro-do-dinheiro.md, seção 2: R2a, R2b, R3, R4, R5 e R6; o R1 só como descrição) traz informação sobre a republicação (o 8-K com o item 4.02 nos 12 meses depois do corte) além do endividamento, pelo método do US-EXP-005 e do US-EXP-008: as escolhas só com os exercícios de 2011 a 2016, 2017 de intervalo e uma única medida em 2018 a 2024. A cobertura (US-EXP-006 v1) foi aceita por Roberto em 01/12/2026.

## Hipótese

Proposta de Claude, para a aprovação de Roberto: pelo mecanismo, o R4 (variação de balanço sem fluxo) e o R6 (valores do ano anterior mudados sem aviso) são os componentes mais ligados à republicação, e o R6 pode repetir em parte o histórico de 4.02 já anunciado antes do corte; o R2a e o R2b podem repetir o salto do DPO e o DSRI, que já estão no v1 e na C1, e acrescentar pouco além deles. Não há expectativa escrita para o critério de "acrescenta", que nem o US-EXP-005 nem o US-EXP-008 atingiram.

## Linhas de base

- A alavancagem: a ordenação pelo passivo total ÷ ativo total da tabela (a da regra boba), com o desempate da função congelada ordem_da_regra_boba do estudo 2, como no US-EXP-005.
- O histórico de 4.02 conhecido no corte, desempatado pela alavancagem: primeiro as empresa-anos cuja companhia já tem algum 8-K ou 8-K/A com o item 4.02 entregue antes do corte, das mais endividadas para as menos; depois as outras, também pela alavancagem. A DR dele dentro dos decis de alavancagem é relatada como descrição.
- O v1, na ordem do ranking do estudo 2 (ordem_do_motor), e a C1 do US-EXP-005 (o maior percentil, dentro do exercício, entre o TATA, o DSRI e o salto do DPO), refeita pelas mesmas funções.
- A variante (d) do M-score do US-EXP-008: a ordenação pelo valor do M-score da (d), o maior primeiro e sem valor no fim, lida da tabela intermediária do US-EXP-008 pela reserva do laboratório; o alerta é M > −1,78.
- O sorteio com o mesmo orçamento: a precisão esperada é a taxa do desfecho no período de medida (analítica, sem semente).

## Métricas

- Parte A (descrição, 2011 a 2024): para o alerta de cada componente e para o v1, a DR sem estratificar e a DR dentro dos 10 decis de alavancagem de cada exercício, combinada como no US-EXP-005, com o bootstrap por companhia (a função congelada do estudo 2) e o limite inferior unilateral de 95%; e, como descrição escrita antes, a mesma DR dentro dos 10 decis do Z'' de Altman de cada exercício.
- Parte B, escolha (2011 a 2016): a DR dentro dos decis de alavancagem do alerta de cada componente (passo 1) e a precisão nos 5% do topo de cada candidata (passos 2 e 3).
- Parte B, medida única (2018 a 2024): a precisão e o lift nos orçamentos de 1%, 5% e 10% (k = ⌈p × n⌉, a função congelada ranking) da escolhida e das linhas de base; a diferença pareada de precisão contra a alavancagem, com o bootstrap por companhia; a DR dentro dos decis de alavancagem do topo de 5% da escolhida; e, como descrição, a mesma DR dentro dos decis do Z''. O v1, a C1, a (d) e o histórico de 4.02 são relatados com as mesmas métricas, como descrição.
- Descrição escrita antes: as empresa-anos que saem do R4 porque o caixa não bate na tolerância estrita, contadas à parte como manda o desenho (seção 2): empresa-anos, companhias e taxa do desfecho, contra a das demais avaliadas, em 2011 a 2024 e em 2018 a 2024.
- Descrição: o R1 (fontes e usos do caixa), como a participação média de cada linha nas fontes e nos usos, nas empresa-anos com e sem o desfecho, em 2011 a 2024; sem alerta e fora de qualquer escolha.
- A cobertura de cada componente no universo da avaliação, por exercício, e quantas empresa-anos têm a segunda parte do R5 (o caixa dos 10-Q), que a cobertura não contou.

## Parâmetros e sementes

- **Semente:** 20270430
- **Reamostragens:** 10000
- Decis de alavancagem e do Z'': 10, dentro de cada exercício, por qcut sobre rank(method="first"); a empresa-ano sem o valor fica fora dos decis e é contada.
- Alerta de cada componente: o decil superior do exercício, calculado dentro das avaliadas pelo v1 que têm o componente (qcut sobre rank(method="first")); sem o componente, fora de alerta.
- Orçamentos: 1%, 5% e 10%; o de 5% decide. Períodos: escolha em 2011 a 2016; intervalo em 2017; medida em 2018 a 2024.
- Tolerância do caixa do R4: a estrita (o maior entre US$ 1 mil e 0,1% do ativo total), com as diferenças explicadas pelo caixa restrito tratadas como caixa que bate, como na cobertura.

## Decisões escritas antes de rodar

- **Os componentes e as contas:** As contas e as tags são as da cobertura (US-EXP-006 v1), lidas pela reserva do laboratório (só exercícios de 2011 a 2024, com o filtro antes da leitura); ativo médio = (ativo total em t + ativo total em t−1) ÷ 2. R2a = [(fornecedores em t − fornecedores em t−1) − fornecedores em t−1 × (custo em t − custo em t−1) ÷ custo em t−1] ÷ ativo médio. R2b = [recebíveis em t−1 × (receita em t − receita em t−1) ÷ receita em t−1 − (recebíveis em t − recebíveis em t−1)] ÷ ativo médio. Custo ou receita de t−1 iguais a zero: o componente fica sem valor e é contado.
- **R3:** Investimento = PaymentsToAcquirePropertyPlantAndEquipment mais PaymentsToDevelopSoftware quando existe (o imobilizado mais o intangível desenvolvido, como no desenho). R3 = investimento ÷ receita em t menos a média da mesma razão nos exercícios anteriores disponíveis (pelo menos 2 dos 3, como na cobertura). A receita parada já aparece no valor: se a receita cresce junto com o investimento, a razão não sobe; nenhum corte de crescimento é aplicado.
- **R4:** Resíduo de cada conta = variação do saldo no balanço − fluxo na DFC: recebíveis, estoques e fornecedores contra IncreaseDecreaseInAccountsReceivable, IncreaseDecreaseInInventories e IncreaseDecreaseInAccountsPayable; imobilizado contra o investimento em imobilizado menos a depreciação do mapa e menos ProceedsFromSaleOfPropertyPlantAndEquipment, quando existe; dívida contra ProceedsFromIssuanceOfLongTermDebt − RepaymentsOfLongTermDebt (a que faltar conta como zero, se a outra existir); caixa contra a variação do período. R4 = (soma dos resíduos absolutos das contas disponíveis, pelo menos 4 das 6, − soma dos valores absolutos dos explicadores com valor: aquisição ou venda de negócio, câmbio, descontinuadas, conversões e itens não caixa, juros capitalizados), com piso em zero, ÷ ativo total em t. A empresa-ano com mudança de exercício (fora de 350 a 380 dias) fica sem R4 e é contada; o ano de adoção de norma (2018 e 2019) não muda o cálculo e é descrito à parte. Caixa que não bate na tolerância estrita: sem R4, contada à parte (erro de dado, não sinal).
- **R5:** Duas partes, pelos 10-Q da reserva estendida (só exercícios de 2011 a 2024): (i) a participação do 4º trimestre na receita (receita do 10-K menos a acumulada até o Q3, ÷ receita do 10-K) menos a média da mesma participação nos exercícios anteriores disponíveis (pelo menos 2 dos 3); (ii) o caixa do balanço no fechamento menos a média do caixa nos fechamentos do Q1, do Q2 e do Q3, ÷ ativo médio (CashAndCashEquivalentsAtCarryingValue nos 10-Q). R5 = o maior entre os percentis, dentro do exercício, das duas partes; sem a (ii), o percentil da (i). As partes de recebíveis e de fornecedores do desenho ficam fora desta versão, pela lista de direções de Roberto.
- **R6:** R6 = soma, nas contas do mapa congelado presentes nas duas versões de t−1 (pelo menos 5, como na cobertura), de |valor de t−1 no 10-K de t − valor no 10-K original de t−1|, ÷ ativo total do 10-K original de t−1. Os dois 10-K são os públicos no corte de cada empresa-ano. Ativo original igual a zero ou ausente: sem valor, contado.
- **A direção de cada componente (pelo mecanismo):** Decisão de Roberto de 01/12/2026, fixada antes de qualquer contagem com o desfecho e sem inverter pelo sinal da DR: R2a, mais caixa vindo de fornecedores é mais incomum (o valor maior); R2b, mais caixa puxado de recebíveis é mais incomum (o valor maior); R3, mais investimento sobre a receita, acima do histórico, é mais incomum (o valor maior); R4, resíduo maior é mais incomum; R5, mais peso do 4º trimestre e caixa maior no fechamento são mais incomuns (o percentil maior); R6, revisão maior em valor absoluto é mais incomum.
- **O alerta: por exercício (ponto para a aprovação):** O decil superior do exercício, dentro das avaliadas pelo v1, como na decisão de Roberto de 01/12/2026. O desenho do rastro (seção 4) previa os percentis dentro de exercício × setor; esta ficha segue a decisão mais recente e deixa o setor de fora. Se Roberto preferir o desenho, a única mudança é calcular o decil e os percentis dentro de exercício × setor (SIC de 2 dígitos, com os grupos de menos de 5 companhias juntados em "outros").
- **A escolha em 2011 a 2016 (parte B):** Passo 1: entram os componentes cujo alerta tem a DR dentro dos decis de alavancagem com limite inferior acima de zero em 2011 a 2016. Passo 2: as candidatas são cada componente que entrou, sozinho (pelo valor, ou pelo percentil no R5), e, se entraram pelo menos dois, as duas combinações sem pesos ajustados: a contagem de componentes que entraram no decil superior (desempatada pelo maior percentil entre eles) e o maior percentil, dentro do exercício, entre os componentes que entraram. Passo 3: a escolhida é a candidata com a maior precisão nos 5% do topo em 2011 a 2016; empate: a de menos componentes e, depois, a ordem alfabética do nome. Se nenhum componente entrar no passo 1, nada é medido em 2018 a 2024 além da descrição, e o resultado é "não acrescenta".
- **Divisão no tempo:** A do US-EXP-005: um rótulo só entra numa escolha se a janela dele fechou antes do primeiro corte do período de medida; por isso, 2011 a 2016 para escolher, 2017 de intervalo e 2018 a 2024 para medir, uma única vez. A parte A continua descritiva, com todos os exercícios.
- **Critério de "acrescenta":** O do US-EXP-005, por extenso: a ordenação escolhida acrescenta informação além do endividamento se, em 2018 a 2024, as duas condições valerem: a DR dentro dos decis de alavancagem do seu topo de 5% tem limite inferior acima de zero; e a sua precisão nos 5% do topo supera a da alavancagem, com o limite inferior da diferença pareada acima de zero.
- **Critério de "não acrescenta":** O do US-EXP-005, por extenso: se uma das duas condições falhar em 2018 a 2024, a ordenação escolhida não acrescenta informação além do endividamento, mesmo que a parte A, os orçamentos de 1% e de 10% ou os decis do Z'' mostrem diferença; esses ficam como descrição. A comparação com o histórico de 4.02, o v1, a C1 e a (d) é descrição.
- **O Z'' de Altman: contas que o mapa não tem (ponto para a aprovação):** A fórmula do produto (Altman, Hartzell e Peck, 1995; chiocca/v2/contexto.py): Z'' = 6,56 × X1 + 3,26 × X2 + 6,72 × X3 + 1,05 × X4, com X1 = (ativo circulante − passivo circulante) ÷ ativo total, X2 = lucros retidos ÷ ativo total, X3 = EBIT ÷ ativo total e X4 = patrimônio líquido ÷ passivo total. O mapa congelado dos EUA traz o ativo total, o ativo e o passivo circulantes, o patrimônio líquido e o passivo total, mas não os lucros retidos nem o EBIT. Proposta, escrita antes: os lucros retidos por RetainedEarningsAccumulatedDeficit; o EBIT por OperatingIncomeLoss e, se ausente, pelo lucro líquido do mapa mais os juros do mapa mais IncomeTaxExpenseBenefit, quando os três existem. Sem algum dos quatro X, sem Z'', contado. Só descrição: o critério de "acrescenta" continua o da alavancagem.
- **Desempate e valores ausentes:** Em toda ordenação, o desempate é pelo CIK e pelo exercício, crescentes, e a empresa-ano sem valor fica no fim, como nas funções congeladas do estudo 2. Componente sem valor: fora de alerta e sem percentil; na contagem e no maior percentil, só os componentes disponíveis.
- **Saída:** Só agregados, num JSON em docs/laboratorio/resultados/ e num documento gerado em PT e EN, com os decis (milhares de companhias cada) e nenhuma lista de companhias, nem no log; nenhum valor de componente por companhia; a tabela por empresa-ano fica em resultados/laboratorio/, fora do Git. Depois, um relatório curto; a ficha do US-EXP-007 vem só depois do resultado desta avaliação.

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

- 2018 a 2024 já entrou no resultado registrado como agregado, e a cobertura (v1) foi vista antes desta ficha; a divisão no tempo reduz o viés, mas não o elimina. Só o teste nos dados reservados confirma.
- As fórmulas do R4 e do R5 são escolhas escritas antes, sem teste de sensibilidade; a tag não prova o mesmo conceito entre companhias; e o R6 pode repetir uma republicação já anunciada antes do corte, por isso a comparação com o histórico de 4.02.
- A DR dentro dos decis descreve associação, não causa; o desfecho é a declaração de não confiabilidade, e a ausência dele não prova ausência de problema. Um alerta não é acusação, e nada é chamado de fraude. Os EUA não valem automaticamente para o Brasil.
