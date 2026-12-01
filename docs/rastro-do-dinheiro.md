# Rastro do dinheiro: desenho (US-EXP-006)

> Desenho aprovado por Roberto como escrito (30/11/2026); a versão em inglês está em [`docs/en/money-trail.md`](en/money-trail.md). Exploratório, não registrado: nada foi contado, e nada daqui roda antes de uma ficha aprovada (a primeira é a da cobertura, US-EXP-006-v1, seção 7). Alerta, não acusação: o rastro mede diferenças que os dados públicos não explicam, não intenção, e nada é chamado de fraude. A frente dos EUA continua fora do README, do site e da API.

## 1. Princípio

Pela partida dobrada, nenhum dinheiro aparece do nada: toda variação de caixa ou de lucro tem uma contrapartida em outra conta. O rastro mede caixa e lucro cuja origem os próprios dados públicos não explicam, e só conta o que sobra depois de descontar os explicadores legítimos visíveis (seção 3). Cada número do rastro vem com a lista dos explicadores conferidos.

## 2. Os seis componentes (lista fechada)

Nada fora desta lista é testado nesta rodada. "Ativo médio" é a média do ativo total em t e em t-1; t-1 vem do mesmo 10-K, como no estudo dos EUA.

| | Componente | Conta | Direção (fixada pelo mecanismo) | Pode repetir |
| --- | --- | --- | --- | --- |
| R1 | Fontes e usos do caixa | de onde veio o caixa do ano (operação, dívida nova, capital, venda de ativos) e para onde foi (investimento, aquisições, dividendos, amortização) | só descritivo, não vira sinal | — |
| R2a | Caixa operacional emprestado de fornecedores | [Δfornecedores − fornecedores(t−1) × crescimento do custo] ÷ ativo médio | maior = mais caixa vindo de prazo com fornecedores além do que o custo explica | o salto do DPO |
| R2b | Caixa operacional emprestado de recebíveis (antecipação ou cessão) | [recebíveis(t−1) × crescimento das vendas − Δrecebíveis] ÷ ativo médio | maior = recebíveis cresceram menos do que as vendas pediriam | o DSRI |
| R3 | Porta errada | investimento (imobilizado mais intangível desenvolvido) ÷ receita, acima do histórico da própria companhia, com a receita parada | maior = mais gasto indo para o ativo sem receita que o acompanhe | o AQI |
| R4 | Conferência balanço × DFC | resíduo de cada conta = variação no balanço − fluxo na DFC − explicadores visíveis, para recebíveis, estoques, fornecedores, imobilizado, dívida e caixa; sinal = soma dos resíduos absolutos ÷ ativo | maior = mais variação de balanço sem fluxo nem explicador | — |
| R5 | Fechamento do ano | participação do 4º trimestre na receita e nos recebíveis contra o histórico da companhia; caixa e fornecedores no fechamento contra a média dos trimestres | maior = mais concentração no fechamento do que a própria companhia costuma ter | — |
| R6 | Revisões silenciosas | valores de t−1 no 10-K de t diferentes dos do 10-K original de t−1, os dois disponíveis no corte de t | maior = mais valores do ano anterior mudados sem aviso | — |

- **R4, erro de dado:** se o caixa final da DFC for diferente do caixa do balanço, a empresa-ano sai do R4 e é contada à parte, como erro de dado, não como sinal.
- **R5, os trimestres:** pelos 10-Q do mesmo conjunto de dados, só de exercícios até 2024. A extensão da reserva aos 10-Q está aprovada em princípio (30/11/2026): o mesmo filtro por exercício (um trimestre só entra se pertence a um exercício de 2011 a 2024, nunca a 2025), com teste de que nenhum 10-Q de exercício de 2025 em diante é lido, antes da ficha que usar o R5.
- **R6 e o desfecho:** uma republicação já anunciada antes do corte de t aparece como revisão de t−1 no 10-K de t. Por isso, o R6 é sempre comparado com a linha de base do histórico de 8-K com o item 4.02 conhecido no corte (seção 6).
- **Componentes que podem repetir sinais do v1:** o teste diz se acrescentam alguma coisa (seção 6); a repetição não é pressuposta nem descartada.

## 3. Explicadores, descontados antes de qualquer resíduo

| Explicador | Como aparece nos dados americanos (tags candidatas; a lista final vai para a ficha antes de contar) |
| --- | --- |
| Aquisição ou venda de negócio | linhas de investimento da DFC: `PaymentsToAcquireBusinessesNetOfCashAcquired`, `ProceedsFromDivestitureOfBusinessesNetOfCashDivested` |
| Câmbio | linha de variação cambial: `EffectOfExchangeRateOnCashAndCashEquivalents` e `EffectOfExchangeRateOnCashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents` |
| Operações descontinuadas | as linhas de caixa das descontinuadas na DFC e os ativos e passivos mantidos para venda no balanço |
| Ano de adoção de norma | marca por exercício: ASC 842 (arrendamentos) em 2019; caixa restrito na DFC em 2018 |
| Mudança de exercício | período diferente de 12 meses entre a data de referência de t e a de t−1 |
| Conversões e itens não caixa | conversão de dívida em capital, aquisições pagas em ações e outros itens não caixa informados (por exemplo, `DebtConversionConvertedInstrumentAmount1`) |
| Juros capitalizados | `InterestPaidCapitalized` |

Cada resíduo vem com a lista dos explicadores conferidos, inclusive os que não se aplicaram. Explicador ausente nos dados não é tratado como zero sem marca: a empresa-ano fica com a marca "explicador não informado".

## 4. Confundidores tratados no desenho

- **Crescimento (Collins e Young):** o R2 e o R3 são relativos ao crescimento do custo, das vendas e da receita da própria companhia, não ao nível.
- **Setor e ano:** os percentis de cada componente são calculados dentro de exercício × setor (SIC de 2 dígitos), com os grupos pequenos juntados como na regra do laboratório (menos de 5 companhias vai para "outros").
- **Endividamento:** a avaliação é sempre dentro dos decis de alavancagem; nenhum componente usa o nível da dívida (o R4 usa só a variação da dívida contra o fluxo da DFC).
- **Direção:** fixada pelo mecanismo (seção 2), não estimada nos dados.

## 5. Dados

- **EUA primeiro:** as tags padronizadas da DFC já estão nos 68 trimestres do ambiente, dentro da reserva do laboratório. Exemplos: `NetCashProvidedByUsedInOperatingActivities`, `IncreaseDecreaseInAccountsReceivable`, `IncreaseDecreaseInInventories`, `IncreaseDecreaseInAccountsPayable`, `PaymentsToAcquirePropertyPlantAndEquipment`, `PaymentsToDevelopSoftware`, `PaymentsToAcquireBusinessesNetOfCashAcquired`, `ProceedsFromIssuanceOfLongTermDebt`, `RepaymentsOfLongTermDebt`, `ProceedsFromIssuanceOfCommonStock`, `PaymentsOfDividends`, `PaymentsForRepurchaseOfCommonStock`, `ProceedsFromSaleOfPropertyPlantAndEquipment`, `EffectOfExchangeRateOnCashAndCashEquivalents`, `CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents` e `CashAndCashEquivalentsAtCarryingValue`. A lista final de cada componente, com a ordem de preferência e a regra de cada conta, é escrita na ficha antes de qualquer contagem, como no pré-registro dos EUA (seção 3.1.1); nenhuma tag entra depois de vista a contagem.
- **Os saldos:** pelas contas do mapa congelado (`chiocca/eua/mapa.py`) quando existem (recebíveis, fornecedores, imobilizado, ativo, dívida); estoques e caixa por tags novas, listadas na ficha.
- **Brasil depois:** a DFC da CVM tem linhas fixas até 6.01.02, e as linhas abaixo dela são livres. O Brasil pede um classificador por texto dessas linhas, conferido à mão numa amostra, antes de qualquer componente, e só com exercícios até 2023.

## 6. Teste

1. **Cobertura, sem o desfecho:** quanto de cada componente é calculável e em quantas companhias a conferência do R4 fecha (ficha US-EXP-006-v1).
2. **Escolhas em 2011 a 2016, 2017 de intervalo e uma única medida em 2018 a 2024**, pelo mesmo método do US-EXP-005, depois dele (um rótulo só entra numa escolha se a janela dele fechou antes do primeiro corte do período de medida).
3. **Confirmação com 1 ou 2 componentes nos dados reservados de 2025**, no teste confirmatório do plano (seção 10 de [`docs/laboratorio-eua.md`](laboratorio-eua.md)).

- **Linhas de base:** a alavancagem, o histórico de 8-K com o item 4.02 conhecido no corte, o v1, o M-score e o sorteio com o mesmo orçamento.
- **Combinação sem pesos ajustados:** a contagem de componentes no decil superior, ou o maior percentil entre eles.
- **Critério escrito antes:** um componente acrescenta se, em 2018 a 2024, as duas condições valerem:
  - a DR dentro dos decis de alavancagem tem limite inferior acima de zero;
  - a precisão nos 5% do topo supera a da alavancagem, com o limite inferior da diferença pareada acima de zero.

  Se uma das duas falhar, o componente não acrescenta. O bootstrap é por companhia, como no estudo 2.

## 7. A ficha da cobertura (US-EXP-006-v1)

Só a cobertura, sem o desfecho: para cada componente, quantas empresa-anos de 2011 a 2024 o têm calculável, por exercício e por setor (grupos pequenos); em quantas companhias e empresa-anos o caixa final da DFC bate com o do balanço; quantas têm cada explicador; e a lista final de tags de cada conta, escrita antes de contar.

**Quando:** pela regra de um experimento por vez (acréscimo c da aprovação de 30/11/2026), o registro recusa uma ficha nova enquanto a anterior não tiver o resultado e o relatório curto. A ficha US-EXP-006-v1 entra na fila depois do resultado e do relatório do US-EXP-005, e para na aprovação de Roberto.

## 8. Para o usuário, mais tarde: o mapa do dinheiro

Um "mapa do dinheiro" descritivo no produto brasileiro, até o exercício de 2023:
- a ponte do lucro ao caixa;
- as fontes e usos;
- a conferência balanço × DFC, com os explicadores e os trechos das notas;
- a linha do tempo trimestral;
- as revisões.

Sem alerta e sem ranking, com o texto "diferença não explicada pelos dados públicos". Ele entra na proposta de UX/UI ([`docs/ux-proposta.md`](ux-proposta.md)) como peça visual; nada é implementado agora.

## 9. Limites

- Diferença não explicada não é irregularidade: pode vir de um explicador que os dados não trazem, de uma tag usada de outro jeito ou de erro de dado.
- O desfecho continua sendo a declaração de não confiabilidade (8-K com o item 4.02); a ausência dele não prova ausência de problema.
- As escolhas em 2011 a 2016 e a medida em 2018 a 2024 reduzem o viés de usar os mesmos dados do resultado registrado, mas não o eliminam; só a confirmação nos dados reservados de 2025 confirma.
- Os EUA não valem automaticamente para o Brasil, onde a DFC tem linhas livres e outra norma.
