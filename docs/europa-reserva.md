# Europa: a regra da reserva

> Decisão de Roberto de 27/12/2026. Esta página foi escrita e enviada antes de qualquer download dos dados da Europa. Nada da Europa entra no README, no site nem na API.

## A regra

Os dados da Europa ficam sem nenhuma conta de sinal, índice ou correção até uma ficha aprovada por Roberto.

O motivo: no Brasil e nos EUA, a prova de um índice novo só sairia de 2030 em diante. As companhias abertas da Europa entregam o balanço em formato digital (ESEF) desde os exercícios de 2020 e 2021, e o projeto nunca olhou para eles. Enquanto ninguém olhar, eles podem servir de primeira prova.

## O que o reconhecimento dos dados pode fazer

Roberto autorizou só isto, na mesma mensagem:

1. Contar os relatórios do filings.xbrl.org por país e por exercício, só com os arquivos de índice, sem repetir a mesma companhia no mesmo exercício. A Ucrânia sai à parte, porque pode ter muita empresa que não está na bolsa.
2. Sortear 200 relatórios e dizer em quantos existe cada conta que os seis ingredientes e a alavancagem pedem, e em quantos existe o valor do ano anterior.
3. Contar as empresa-anos com dois exercícios seguidos e dizer se os dados servem para uma ficha.

## O que ele não pode fazer

- Calcular um ingrediente, o índice, a alavancagem ou qualquer razão, mesmo na amostra.
- Comparar o valor do ano anterior com o que foi publicado antes: isso seria ver as correções.
- Mostrar ou gravar algum número lido nos relatórios: nenhum valor de conta sai em documento, log ou resultado. Só sai se a conta existe.
- Abrir relatório fora da amostra.

## Como conta

- **Companhia:** o código LEI. **Exercício:** o ano em que o período do relatório termina.
- **Repetidos:** se a companhia tiver mais de um relatório do mesmo exercício (outra língua, outra versão), vale o primeiro que o site recebeu; no empate, o de menor identificador.
- **Amostra:** 200 relatórios, de todos os países e exercícios, sorteados entre os que sobram sem os repetidos e sem a Ucrânia, na ordem do país, do LEI e do exercício, com a semente 20261227 (`random.Random(20261227).sample`). Relatório sorteado que o site não entregue em formato de dados continua na amostra e conta como sem as contas.
- **A conta existe** quando o relatório traz um valor numérico dela, do total da companhia (sem divisão por segmento, componente ou minoritário), no fim do exercício, para os saldos, ou no exercício, para os fluxos. **O valor do ano anterior existe** quando a mesma conta, com o mesmo nome, traz também o do exercício de antes.
- **Dois exercícios seguidos:** a companhia tem o relatório do exercício e o do anterior.

Os nomes aceitos para cada conta são estes, da taxonomia IFRS, escritos antes de abrir qualquer relatório. Se a amostra mostrar outro nome que sirva, ele sai à parte, e a contagem com esta lista fica.

| Conta | Nomes aceitos |
| --- | --- |
| Ativo total | `Assets` |
| Patrimônio líquido | `Equity`, `EquityAttributableToOwnersOfParent` |
| Caixa e equivalentes | `CashAndCashEquivalents`, `Cash`, `CashAndBankBalancesAtCentralBanks` |
| Aplicações financeiras | `CurrentFinancialAssets`, `OtherCurrentFinancialAssets`, `CurrentInvestments`, `CurrentFinancialAssetsAtFairValueThroughProfitOrLoss`, `CurrentFinancialAssetsAtFairValueThroughOtherComprehensiveIncome`, `CurrentFinancialAssetsAtAmortisedCost`, `ShorttermDepositsNotClassifiedAsCashEquivalents`, `FinancialAssets`, `OtherFinancialAssets` |
| Contas a receber | `TradeAndOtherCurrentReceivables`, `CurrentTradeReceivables`, `TradeAndOtherReceivables`, `TradeReceivables`, `CurrentReceivablesFromContractsWithCustomers`, `ReceivablesFromContractsWithCustomers` |
| Estoques | `Inventories`, `InventoriesTotal` |
| Fornecedores | `TradeAndOtherCurrentPayablesToTradeSuppliers`, `TradeAndOtherPayablesToTradeSuppliers`, `TradeAndOtherCurrentPayables`, `TradeAndOtherPayables` |
| Empréstimos de curto prazo | `CurrentBorrowingsAndCurrentPortionOfNoncurrentBorrowings`, `ShorttermBorrowings`, `CurrentPortionOfLongtermBorrowings`, `CurrentLoansReceivedAndCurrentPortionOfNoncurrentLoansReceived`, `CurrentFinancialLiabilities`, `OtherCurrentFinancialLiabilities` |
| Empréstimos de longo prazo | `LongtermBorrowings`, `NoncurrentPortionOfNoncurrentBorrowings`, `NoncurrentPortionOfNoncurrentLoansReceived`, `NoncurrentFinancialLiabilities`, `OtherNoncurrentFinancialLiabilities` |
| Receita líquida | `Revenue`, `RevenueFromContractsWithCustomers`, `RevenueFromSaleOfGoods`, `RevenueFromRenderingOfServices` |
| Custo das vendas | `CostOfSales`, `CostOfMerchandiseSold` |
| Receitas financeiras | `FinanceIncome`, `OtherFinanceIncome`, `RevenueFromInterest`, `InterestRevenueCalculatedUsingEffectiveInterestMethod`, `InvestmentIncome` |
| Despesas financeiras | `FinanceCosts`, `OtherFinanceCost`, `InterestExpense`, `InterestExpenseOnBorrowings` |
| Lucro líquido | `ProfitLoss`, `ProfitLossAttributableToOwnersOfParent` |
| Caixa operacional | `CashFlowsFromUsedInOperatingActivities`, `CashFlowsFromUsedInOperatingActivitiesContinuingOperations` |

## Fonte, contato e guarda

- A fonte é o filings.xbrl.org, que tem API pública. As condições de uso são lidas antes do primeiro download; se não permitirem baixar e guardar para pesquisa, o reconhecimento para.
- O contato informado ao site é o link do repositório (https://github.com/robertochiocca/chiocca), nunca um e-mail.
- O índice e a amostra vão para o repositório privado no mesmo dia, com a data e o SHA-256, antes de serem usados.
