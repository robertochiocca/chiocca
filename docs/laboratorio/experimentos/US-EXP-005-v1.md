# Ficha US-EXP-005, versão 1: além do endividamento

> **exploratório, não registrado.** Gerada por `python -m chiocca.laboratorio.registro --documentos` a partir de `US-EXP-005-v1.json`; ficha 2 da fila do [laboratório dos EUA](../../laboratorio-eua.md). Aprovada por Roberto em 30/11/2026: aprovada com três ajustes, aplicados nesta ficha: a divisão no tempo em 2011 a 2016 para escolher e ajustar, 2017 de intervalo e 2018 a 2024 para medir, com as datas pelas regras registradas; a direção fixada pelo mecanismo para todos os sinais; o decil superior do TATA, do DSRI e do desvio de Benford dentro das avaliadas pelo v1 de cada exercício; e o v1 e o v2 relatados em 2018 a 2024 como descrição. Depois, um relatório curto.

- **Classificação:** exploratório
- **Usa o desfecho:** sim
- **Exercícios:** de 2011 a 2024
- **Universo:** As empresa-anos da tabela do cálculo único avaliadas pelo v1 (não financeiras, exercícios de 2011 a 2024), com o desfecho registrado, como as medidas do estudo dos EUA; o alerta do v2 sai de todas as que o v2 avalia, como no estudo (emenda 5 do estudo 2). Parte B: escolhas e ajuste só nos exercícios de 2011 a 2016; o de 2017 fica de intervalo; uma única medida nos de 2018 a 2024.

## Objetivo

Saber se alguma regra ou sinal traz informação sobre a republicação (o 8-K com o item 4.02 nos 12 meses depois do corte) além do endividamento, nas não financeiras avaliadas pelo v1 de 2011 a 2024. É a pergunta central do laboratório (seção 9 da proposta).

## Hipótese

Hipótese de trabalho de Roberto (30/11/2026): o v1 mede aperto financeiro mais do que manipulação. Se for isso, dentro dos decis de alavancagem a DR do v1 encolhe, e, na parte B, nenhuma ordenação supera a alavancagem nos 5% do topo. Não há expectativa escrita para o v2 nem para cada sinal isolado.

## Linhas de base

- A alavancagem: a ordenação pelo passivo total ÷ ativo total da tabela (a da regra boba), com o desempate da função congelada ordem_da_regra_boba do estudo 2.
- O histórico de 4.02 conhecido no corte: primeiro as empresa-anos cuja companhia tem algum 8-K ou 8-K/A com o item 4.02 entregue antes da data de corte da empresa-ano (desde 2004), lido pela reserva do laboratório; desempate pelo CIK e pelo exercício.
- O sorteio com o mesmo orçamento: a precisão esperada é a taxa do desfecho no período de medida (analítica, sem semente).

## Métricas

- Parte A: para o v1, o v2 e cada sinal isolado, a DR sem estratificar e a DR dentro dos 10 decis de alavancagem de cada exercício, combinada como a média das DR dos decis ponderada pelo número de empresa-anos de cada decil; bootstrap por companhia (a função congelada do estudo 2), limite inferior unilateral de 95%; todos os exercícios de 2011 a 2024.
- Parte B: em 2018 a 2024, a precisão e o lift nos orçamentos de 1%, 5% e 10% (k = ⌈p × n⌉, a função congelada ranking) da ordenação escolhida em 2011 a 2016 e das três linhas de base; a diferença pareada de precisão contra a alavancagem, com bootstrap por companhia; e a DR dentro dos decis de alavancagem do topo de 5% da ordenação escolhida. O v1 e o v2 são relatados em 2018 a 2024 com as mesmas métricas, como descrição, qualquer que seja a ordenação escolhida.

## Parâmetros e sementes

- **Semente:** 20270430
- **Reamostragens:** 10000
- Decis de alavancagem: 10, dentro de cada exercício, por qcut sobre rank(method="first"); a empresa-ano sem alavancagem fica fora dos decis e é contada.
- Orçamentos: 1%, 5% e 10%; o de 5% decide.
- Período de escolha e de ajuste: 2011 a 2016; intervalo: 2017; período de medida: 2018 a 2024.

## Decisões escritas antes de rodar

- **Sinais isolados:** O alerta de cada sinal: o M-score acima de −1,78 (alerta_mscore), o salto do DPO (alerta_dpo) e o juro implícito (alerta_juro), como no v1; o TATA, o DSRI e o desvio de Benford padronizado (desvio_benford), que não têm limite próprio no estudo, no decil superior do exercício, calculado dentro das empresa-anos avaliadas pelo v1 de cada exercício. Valor ausente: fora de alerta, como no v1.
- **Combinação entre os decis (parte A):** A DR combinada é a média das DR dos decis, ponderada pelo número de empresa-anos de cada decil; um decil sem nenhuma empresa-ano em alerta, ou sem nenhuma fora de alerta, fica fora da combinação e é contado. No bootstrap, os decis ficam fixos (não são refeitos em cada reamostragem).
- **Divisão no tempo:** Um rótulo só entra numa escolha ou num ajuste se a janela dele fechou antes do primeiro corte do período de medida. Pelas regras registradas (o corte no último dia do quarto mês depois do fim do exercício, chiocca.corte.data_corte, e a janela até o último dia do mesmo mês do ano seguinte, estudo.fim_da_janela): o primeiro corte possível do exercício de 2018 é 31/05/2018 (exercício terminado em 01/01/2018); a última janela do exercício de 2016 fecha em 30/04/2018 (exercício terminado em 31/12/2016), antes dele; as janelas do exercício de 2017 fecham de 31/05/2018 (exercício terminado em 01/01/2017) a 30/04/2019, não antes dele. Por isso: 2011 a 2016 para escolher e ajustar, 2017 de intervalo e 2018 a 2024 para medir, uma única vez. A parte A continua descritiva, com todos os exercícios.
- **Escolhas só em 2011 a 2016 (parte B):** A direção é fixada pelo mecanismo, não estimada: para todos os sinais, o valor maior é o mais incomum, sem inverter pelo sinal da DR. Passo 1: entram os sinais com limite inferior da DR dentro dos decis de alavancagem acima de zero em 2011 a 2016. Passo 2: as candidatas são o v1 (na ordem do ranking do estudo 2, ordem_do_motor), o v2 (pelo escore), cada sinal que entrou sozinho (pelo valor), o maior percentil dentro do exercício entre os sinais que entraram e a logística. Passo 3: a escolhida é a candidata com a maior precisão nos 5% do topo em 2011 a 2016; empate: a de menos sinais e, depois, a ordem alfabética do nome.
- **A logística:** No máximo uma: a probabilidade do desfecho com os dummies dos decis de alavancagem e os percentis, dentro do exercício, dos sinais que entraram no passo 1, ajustada só em 2011 a 2016, com erro agrupado por companhia; empresa-ano sem algum desses sinais fica fora do ajuste e no fim da ordenação. Implementada com numpy (mínimos quadrados reponderados), sem dependência nova, com teste contra um exemplo calculado à mão. Nenhuma variável nova e nenhum aprendizado de máquina.
- **Desempate e valores ausentes:** Em toda ordenação, o desempate é pelo CIK e pelo exercício, crescentes, e a empresa-ano sem valor fica no fim, como nas funções congeladas do estudo 2.
- **Critério de "acrescenta":** A ordenação escolhida acrescenta informação além do endividamento se, em 2018 a 2024, as duas condições valerem: a DR dentro dos decis de alavancagem do seu topo de 5% tem limite inferior acima de zero; e a sua precisão nos 5% do topo supera a da alavancagem, com o limite inferior da diferença pareada acima de zero.
- **Critério de "não acrescenta":** Se uma das duas condições falhar em 2018 a 2024, a ordenação escolhida não acrescenta informação além do endividamento, mesmo que a parte A ou os orçamentos de 1% e de 10% mostrem diferença; esses ficam como descrição. Se nenhum sinal entrar no passo 1, a escolhida sai só entre o v1 e o v2, pela mesma regra.
- **Saída:** Só agregados, num JSON em docs/laboratorio/resultados/ e num documento gerado em PT e EN, com os decis (milhares de companhias cada) e nenhuma lista de companhias, nem no log; a tabela por empresa-ano fica em resultados/laboratorio/, fora do Git.

## Entradas

| Entrada | SHA-256 registrado |
| --- | --- |
| `tabela_eua` | `01b036563b7994fb95bd3c01aded0a97db1b5eb032e5031274665795e333bc64` |
| `submissions` | `ea44648ff0614a20e4cafb9d82b1db265a1e609f1c3b06f590e230d3e44db0cd` |

## Ambiente

- Python `3.13`
- `requirements-lock.txt`: `86cae631e337d1bf1e9388acbc87e93db22098ccb267e58c489938a29e39b148`

## O que o resultado não pode dizer

- 2018 a 2024 já entrou no resultado registrado como agregado; a divisão no tempo reduz o viés, mas não o elimina. Só o teste nos dados reservados de 2025 confirma.
- A DR dentro dos decis descreve associação, não causa; muitas comparações na parte A, sem correção, descritas como tal.
- O desfecho é a declaração de não confiabilidade; a ausência dele não prova ausência de problema. Nada é chamado de fraude.
- Exploratório, sobre os mesmos dados do cálculo único; os EUA não valem automaticamente para o Brasil.
