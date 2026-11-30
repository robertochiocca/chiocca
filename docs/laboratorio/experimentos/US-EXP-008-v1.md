# Ficha US-EXP-008, versão 1: o M-score com cobertura ampliada

> **exploratório, não registrado.** Gerada por `python -m chiocca.laboratorio.registro --documentos` a partir de `US-EXP-008-v1.json`; ficha 3 da fila do [laboratório dos EUA](../../laboratorio-eua.md). Aprovada por Roberto em 30/11/2026: aprovada com estes ajustes, aplicados nesta ficha: a hipótese registrada como proposta de Claude, aprovada; as definições da variante (b) aprovadas; a variante (c) trocada pela (a) com os valores neutros do artigo (AQI, DEPI e SGAI), sem modelo de 5 variáveis; a variante (d), a (b) com a (c); a escolha entre as variantes em 2011 a 2016 pela regra do US-EXP-005, com 2017 de intervalo e medida única em 2018 a 2024; a comparação com a alavancagem, o histórico de 4.02 desempatado pela alavancagem, o v1 e a C1. Rodar a cobertura e depois a avaliação, sem voltar a Roberto entre as duas, a menos que alguma variante tenha cobertura zero. Depois, um relatório curto.

- **Classificação:** exploratório
- **Usa o desfecho:** sim
- **Exercícios:** de 2011 a 2024
- **Universo:** Parte 1 (cobertura, sem o desfecho): as não financeiras da tabela do cálculo único de 2011 a 2024 (50.255 empresa-anos, as do EUA-03) e, dentro delas, as avaliadas pelo v1 (34.984). Partes 2 e 3 (com o desfecho): as avaliadas pelo v1, como no US-EXP-005, com a mesma divisão no tempo: escolha em 2011 a 2016, 2017 de intervalo e uma única medida em 2018 a 2024.

## Objetivo

Medir quanto da cobertura do M-score nos EUA se recupera ao completar as duas contas que mais faltam (a dívida de longo prazo, no LVGI, e a SG&A, no SGAI) e com os valores neutros do próprio artigo de Beneish (1999), em quatro variantes, e, com a cobertura ampliada, saber se o M-score traz informação sobre a republicação (o 8-K com o item 4.02 nos 12 meses depois do corte) além do endividamento, pelo método do US-EXP-005. Nos EUA, o M-score quase não foi testado: 83,3% das não financeiras não o têm (decisão de Roberto de 30/11/2026, depois do EUA-03).

## Hipótese

Proposta de Claude, aprovada por Roberto em 30/11/2026: a variante (a) recupera pouco, porque a dívida de longo prazo quase nunca se completa pelo mesmo conceito (203 empresa-anos no EUA-03), e a SG&A completada não basta sem a dívida; a variante (b) recupera mais, sobretudo no quintil menor, onde a falta de qualquer tag de dívida é maior (75,5% contra 43,4% no maior, no EUA-03). Não há expectativa escrita para as variantes (c) e (d) nem para o desfecho.

## Linhas de base

- O M-score congelado: o da tabela do cálculo único, sem nenhuma conta completada (calculável em 8.406 das 50.255 não financeiras). Antes de tudo, o M-score refeito das contas do mapa congelado, sem completar nada, tem de bater com o da tabela em cada empresa-ano; se não bater, o experimento para.
- A alavancagem: a ordenação pelo passivo total ÷ ativo total da tabela (a da regra boba), com o desempate da função congelada ordem_da_regra_boba do estudo 2, como no US-EXP-005.
- O histórico de 4.02 conhecido no corte, desempatado pela alavancagem (decisão de Roberto de 30/11/2026): primeiro as empresa-anos cuja companhia já tem algum 8-K ou 8-K/A com o item 4.02 entregue antes do corte, das mais endividadas para as menos; depois as outras, também pela alavancagem. A DR do histórico dentro dos decis de alavancagem é relatada como descrição.
- O v1 (na ordem do ranking do estudo 2, ordem_do_motor) e a candidata C1 do US-EXP-005 (o maior percentil, dentro do exercício, entre o TATA, o DSRI e o salto do DPO), refeita pelas mesmas funções; e o sorteio com o mesmo orçamento.

## Métricas

- Parte 1 (sem o desfecho): para o M-score congelado e cada variante, as empresa-anos com o M-score calculável, entre as 50.255 não financeiras e entre as 34.984 avaliadas pelo v1, no total, por quintil de tamanho, por setor e por exercício; quantas foram completadas em cada conta, em t e em t−1; nas variantes (c) e (d), quantas usaram o valor neutro em cada componente; e, entre as que continuam sem o M-score, quantas não têm cada um dos 8 componentes.
- Parte 2 (com o desfecho, 2011 a 2024, só descrição): para o alerta do M-score congelado e o de cada variante, a DR sem estratificar e dentro dos decis de alavancagem, com o bootstrap por companhia, como na parte A do US-EXP-005; e a mesma DR só nas empresa-anos que a variante acrescenta (sem o M-score congelado e com o da variante).
- Parte 3 (com o desfecho, divisão no tempo): em 2011 a 2016, a DR dentro dos decis do alerta de cada variante e a precisão nos 5% do topo da ordenação pelo valor; em 2018 a 2024, uma única medida da escolhida, com a precisão e o lift nos orçamentos de 1%, 5% e 10%, a diferença pareada de precisão contra a alavancagem e a DR dentro dos decis do topo de 5%, como na parte B do US-EXP-005; o M-score congelado, o v1, a C1 e o histórico de 4.02, com as mesmas métricas, como descrição.

## Parâmetros e sementes

- **Semente:** 20270430
- **Reamostragens:** 10000
- Decis de alavancagem, orçamentos (1%, 5% e 10%; o de 5% decide), desempate e valores ausentes: os do US-EXP-005.
- Período de escolha: 2011 a 2016; intervalo: 2017; período de medida: 2018 a 2024.
- Quintis de tamanho (5, pelo ativo total, dentro de cada exercício) e setor (SIC de 2 dígitos da versão usada), como no EUA-03; mínimo de 5 companhias distintas por célula publicada.
- Alerta: M > −1,78, o corte do pré-registro (seção 4), nas quatro variantes, que usam o mesmo modelo de 8 variáveis do v1: os coeficientes do probit não ponderado da Tabela 3 de Beneish (1999), p. 29 (constante −4,840; DSRI 0,920; GMI 0,528; AQI 0,404; SGI 0,892; DEPI 0,115; SGAI −0,172; TATA 4,679; LVGI −0,327), os mesmos de chiocca/sinais/mscore.py (um teste confere).

## Decisões escritas antes de rodar

- **Variante (a): só o mesmo conceito:** Onde a conta do mapa congelado falta numa data (t ou t−1, cada uma por si), e só aí: a dívida de longo prazo é o total (LongTermDebt; se ausente, LongTermDebtAndCapitalLeaseObligationsIncludingCurrentMaturities) menos a parcela corrente (LongTermDebtCurrent; se ausente, LongTermDebtAndCapitalLeaseObligationsCurrent), quando os dois existem na mesma data, ou zero quando o total é zero; uma diferença negativa continua ausente e é contada. A SG&A é a GeneralAndAdministrativeExpense mais a primeira, na ordem, de SellingAndMarketingExpense, SellingExpense, MarketingAndAdvertisingExpense, MarketingExpense, quando as duas existem. São as listas do grupo 1 do EUA-03, escritas antes daquela contagem; nenhuma tag nova. Onde o mapa traz a conta, nada muda.
- **Variante (b): (a) e a dívida igual a zero:** A variante (a) e mais: a dívida de longo prazo é zero, em t e em t−1, quando, nas duas datas, a entrega não traz nenhuma tag de dívida (as duas do mapa para a dívida de longo prazo e as candidatas de dívida do EUA-03) e nenhuma tag de juros do mapa (InterestExpense, InterestExpenseDebt, InterestExpenseNonoperating, InterestAndDebtExpense). A SG&A fica como na (a). Uma companhia que não etiqueta a dívida pode cair aqui por engano; por isso a parte 1 conta à parte as empresa-anos que só a (b) completa. Definições aprovadas por Roberto em 30/11/2026.
- **Variante (c): (a) e os valores neutros do artigo:** A variante (a) e mais os valores neutros do próprio artigo para as contas que faltam (Beneish, 1999, versão corrigida de janeiro de 2004, p. 28, na leitura de Roberto de 30/11/2026): o AQI vale 1 quando não é definido (conta ausente ou denominador zero), e o DEPI e o SGAI valem 1 quando falta um elemento do cálculo (conta ausente). A dívida de longo prazo fica como na (a), porque o artigo não traz regra neutra para o LVGI. O artigo só traz o modelo de 8 variáveis; não há modelo de 5 variáveis com coeficientes e corte próprios (p. 30), e a fórmula de 5 variáveis que circula fora do artigo não entra. O teste de robustez do estudo 1 (chiocca/robustez.py) também neutraliza o DEPI e o SGAI com denominador zero; a parte 1 conta à parte quantas empresa-anos mudariam com essa regra, só como descrição.
- **Variante (d): (b) e (c):** A variante (b) e mais os valores neutros da (c): a de maior cobertura.
- **O cálculo:** As contas de t e de t−1 de cada empresa-ano pelas funções congeladas do mapa (mapa.contas, com a versão, a data de referência e a data de t−1 da tabela) e os componentes pelas funções congeladas de chiocca.sinais.mscore, com o M-score pela função congelada mscore.calcula (nas variantes (c) e (d), a mesma soma ponderada, com os coeficientes congelados, depois dos valores neutros); as tags novas lidas pela reserva do laboratório (só exercícios de 2011 a 2024, com o filtro antes da leitura), nos 68 trimestres já baixados; nenhum dado novo.
- **Cobertura primeiro:** A parte 1 é calculada e gravada antes de o desfecho ser lido, no mesmo comando. Se alguma variante não acrescentar nenhuma empresa-ano com o M-score calculável (cobertura nova zero), o comando para depois da parte 1, grava o resultado só com ela e volta a Roberto; se não, todas as variantes seguem para as partes 2 e 3, sem voltar a ele (decisão de 30/11/2026).
- **A escolha em 2011 a 2016 (parte 3):** Passo 1: entram as variantes cujo alerta tem a DR dentro dos decis de alavancagem com limite inferior acima de zero em 2011 a 2016. Passo 2: a escolhida é, entre as que entraram, a de maior precisão nos 5% do topo em 2011 a 2016, pela ordenação do valor do M-score (o maior primeiro, sem valor no fim); empate pela ordem (a), (b), (c), (d). Se nenhuma entrar, nada é medido em 2018 a 2024 além da descrição, e o resultado é "não acrescenta".
- **Critério de "acrescenta":** O do US-EXP-005: a escolhida acrescenta informação além do endividamento se, em 2018 a 2024, a DR dentro dos decis de alavancagem do seu topo de 5% tem limite inferior acima de zero e a sua precisão nos 5% do topo supera a da alavancagem, com o limite inferior da diferença pareada acima de zero. Se uma das duas falhar, não acrescenta; o resto fica como descrição. A comparação com o histórico de 4.02, o v1 e a C1 é descrição.
- **Saída:** Só agregados, num JSON em docs/laboratorio/resultados/ e num documento gerado em PT e EN, com nenhuma lista de companhias, nem no log; a tabela por empresa-ano fica em resultados/laboratorio/, fora do Git.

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

- A tag não prova o mesmo conceito, e a soma das partes pode estar incompleta; a dívida igual a zero da (b) é uma suposição, que erra em companhias que não etiquetam a dívida; o valor neutro da (c) põe o componente no meio, o que pode esconder um componente incomum.
- 2018 a 2024 já entrou no resultado registrado como agregado; a divisão no tempo reduz o viés, mas não o elimina. Só o teste nos dados reservados de 2025 confirma.
- A DR dentro dos decis descreve associação, não causa; muitas comparações na parte 2, sem correção, descritas como tal.
- O desfecho é a declaração de não confiabilidade; a ausência dele não prova ausência de problema. Nada é chamado de fraude.
- O mapa congelado e o resultado registrado não mudam; uma ampliação do mapa só entraria num pré-registro novo, testado com os dados reservados. Os EUA não valem automaticamente para o Brasil.
