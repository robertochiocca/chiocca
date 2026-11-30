# Ficha US-EXP-006, versão 1: a cobertura do rastro do dinheiro

> **exploratório, não registrado.** Gerada por `python -m chiocca.laboratorio.registro --documentos` a partir de `US-EXP-006-v1.json`; ficha 4 da fila do [laboratório dos EUA](../../laboratorio-eua.md). Ainda sem a aprovação de Roberto: nada roda antes dela.

- **Classificação:** exploratório
- **Usa o desfecho:** não
- **Exercícios:** de 2011 a 2024
- **Universo:** As não financeiras da tabela do cálculo único de 2011 a 2024 (50.255 empresa-anos), com a versão do 10-K pública no corte, a data de referência e a data de t−1 da tabela; dentro delas, as avaliadas pelo v1 (34.984), contadas à parte. O R6 começa em 2012, porque o 10-K original de t−1 de 2011 é de 2010, fora da reserva.

## Objetivo

Medir, sem o desfecho, quanto de cada componente do rastro do dinheiro (docs/rastro-do-dinheiro.md, seção 2) dá para calcular nos dados americanos de 2011 a 2024: em quantas empresa-anos e companhias, por exercício e por setor; em quantas o caixa final da DFC bate com o caixa do balanço; quantas trazem cada explicador; e com a lista final de tags de cada conta escrita antes de contar. É a primeira ficha do rastro (seção 7 do desenho); a avaliação com o desfecho vem numa ficha seguinte, pelo método do US-EXP-005.

## Hipótese

Proposta de Claude, para Roberto confirmar ou mudar: o R1, o R2a e o R2b são calculáveis na maior parte das não financeiras, porque usam contas do mapa e linhas comuns da DFC; o R4 fica abaixo, porque pede seis contas com o fluxo correspondente; o R6 é o mais coberto entre as companhias que entregam o 10-K dois anos seguidos; o R3 e o R5 são os menos cobertos, porque pedem o histórico da própria companhia. O caixa final da DFC bate com o do balanço na grande maioria das empresa-anos.

## Linhas de base

- Sem linhas de base de desempenho, porque não há desfecho: as contagens são comparadas com as do M-score congelado do mesmo universo (8.406 das 50.255), como referência de cobertura.

## Métricas

- Para cada componente (R1, R2a, R2b, R3, R4, R5 e R6): as empresa-anos e as companhias com o componente calculável, no total, por exercício e por setor (SIC de 2 dígitos, grupos pequenos), nas não financeiras e nas avaliadas pelo v1; e, entre as que não têm, a conta que falta (cada empresa-ano contada em cada conta que falta).
- A conferência do caixa: em quantas empresa-anos e companhias o caixa final da DFC bate com o caixa do balanço (diferença até 1% do ativo ou até US$ 1 mil), em quantas não bate (o erro de dado do R4) e em quantas falta um dos dois.
- Os explicadores: quantas empresa-anos trazem cada um (seção 3 do desenho), quantas têm a marca do ano de adoção de norma e quantas têm a mudança de exercício.

## Parâmetros e sementes

- **Semente:** nenhuma
- **Reamostragens:** nenhuma
- Setor: SIC de 2 dígitos da versão usada; mínimo de 5 companhias distintas por célula publicada.
- Histórico da própria companhia (R3 e R5): pelo menos 2 dos 3 exercícios anteriores, cada um com o 10-K público antes do corte de t.
- Tolerância do caixa: 1% do ativo total ou US$ 1 mil, o que for maior.

## Decisões escritas antes de rodar

- **As contas do mapa:** Onde o componente pede uma conta do mapa congelado (chiocca/eua/mapa.py), ela vem das funções congeladas, sem completar nada: o ativo total, os recebíveis, os fornecedores, o imobilizado, a receita, o custo das vendas, a depreciação e o caixa operacional.
- **As tags novas, na ordem de preferência:** Estoques: InventoryNet. Caixa do balanço: CashAndCashEquivalentsAtCarryingValue; se ausente, CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents. Caixa final da DFC: CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents (de 2018 em diante) ou CashAndCashEquivalentsAtCarryingValue, na data de referência e com o fluxo do período em CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalentsPeriodIncreaseDecreaseIncludingExchangeRateEffect ou CashAndCashEquivalentsPeriodIncreaseDecrease. Fluxos de capital de giro: IncreaseDecreaseInAccountsReceivable, IncreaseDecreaseInInventories, IncreaseDecreaseInAccountsPayable. Investimento e financiamento: PaymentsToAcquirePropertyPlantAndEquipment, PaymentsToDevelopSoftware, ProceedsFromSaleOfPropertyPlantAndEquipment, PaymentsToAcquireBusinessesNetOfCashAcquired, ProceedsFromIssuanceOfLongTermDebt, RepaymentsOfLongTermDebt, ProceedsFromIssuanceOfCommonStock, PaymentsOfDividends, PaymentsForRepurchaseOfCommonStock. Dívida no balanço: as tags do mapa e as do grupo 1 do EUA-03. Nenhuma tag entra depois da contagem.
- **Quando um componente é calculável:** R1: o caixa operacional e pelo menos uma linha de investimento e uma de financiamento. R2a: os fornecedores em t e t−1, o custo em t e t−1 e o ativo em t e t−1. R2b: os recebíveis em t e t−1, a receita em t e t−1 e o ativo em t e t−1. R3: o investimento e a receita em t e no histórico. R4: o caixa conferido e pelo menos 4 das 6 contas com o saldo em t e t−1 e o fluxo da DFC. R5: os 10-Q dos três primeiros trimestres do exercício e o 10-K, em t e no histórico. R6: o 10-K original de t−1 público no corte de t−1 e o 10-K de t com a coluna de t−1, com pelo menos 5 contas do mapa nos dois.
- **O R5 e a reserva estendida aos 10-Q:** O R5 pede os 10-Q, cuja leitura foi aprovada em princípio (30/11/2026). Proposta: estender a reserva no mesmo commit da implementação, com o filtro por exercício antes da leitura (o trimestre só entra se o exercício dele está entre 2011 e 2024, pelo `fy` e pelo `fp` do sub.txt) e um teste de que nenhum 10-Q de exercício de 2025 em diante é lido. Alternativa, se Roberto preferir: o R5 fica para uma versão 2 da ficha, e esta conta só os outros seis.
- **Os explicadores:** Os da seção 3 do desenho, com as tags listadas lá; o ano de adoção de norma como marca por exercício (ASC 842 em 2019; caixa restrito na DFC em 2018) e a mudança de exercício quando a distância entre a data de referência de t e a de t−1 sai de 350 a 380 dias. Explicador ausente não vira zero: a empresa-ano leva a marca "explicador não informado".
- **Saída:** Só agregados, num JSON em docs/laboratorio/resultados/ e num documento gerado em PT e EN, com nenhuma lista de companhias, nem no log; a tabela por empresa-ano fica em resultados/laboratorio/, fora do Git. Nenhum valor de componente é publicado, só contagens: os valores ficam para a ficha da avaliação.

## Entradas

| Entrada | SHA-256 registrado |
| --- | --- |
| `fsds` | `6f8cc3e704d4b53d08a37591ea7721d3b527d3bc8ac730559590b46086072f0c` |
| `tabela_eua` | `01b036563b7994fb95bd3c01aded0a97db1b5eb032e5031274665795e333bc64` |

## Ambiente

- Python `3.13`
- `requirements-lock.txt`: `86cae631e337d1bf1e9388acbc87e93db22098ccb267e58c489938a29e39b148`

## O que o resultado não pode dizer

- Cobertura não é qualidade: um componente calculável pode vir de tags usadas de jeitos diferentes pelas companhias.
- A tolerância do caixa e o mínimo de contas do R4 e do R6 são escolhas escritas antes, sem teste de sensibilidade nesta ficha.
- Sem o desfecho, nada aqui diz se algum componente separa as republicações; isso fica para a ficha da avaliação. Os EUA não valem automaticamente para o Brasil.
