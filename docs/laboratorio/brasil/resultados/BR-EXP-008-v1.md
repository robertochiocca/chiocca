# Resultado do BR-EXP-008: o índice de pesos aprendidos (só aprende, não mede)

> **Exploratório, não registrado.** Gerado de `docs/laboratorio/brasil/resultados/BR-EXP-008-v1.json` ([ficha BR-EXP-008, versão 1](../BR-EXP-008-v1.md), aprovada por Roberto em 25/12/2026). A pergunta: uma soma de seis ingredientes do balanço, com pesos aprendidos no Brasil e nos EUA, acha as correções para menos melhor que o sorteio e que a regra boba, em companhias que não entraram no aprendizado? A correção para menos é a queda do patrimônio ou do lucro na DFP seguinte, ou no mesmo trimestre do ano seguinte. A correção só por norma ou política contábil nova não conta ([regra](../../../regra-dos-motivos.md)). Exercícios de 2010 a 2016 no Brasil e de 2011 a 2016 nos EUA; nenhum exercício de 2017 em diante foi lido com o acontecimento. Corrigir um número não prova irregularidade, e um alerta não é acusação. O resultado não muda o v1, o v2, o estudo 2, a confirmação dos EUA, a política de sinais nem o produto.

## A resposta

**O índice passou pela porta.** A versão que segue é a dos pesos iguais. No Brasil, em companhias que não entraram no aprendizado dos pesos que as julgaram, ela acertou mais que o sorteio e mais que a regra boba. Pela regra escrita antes, ela vai para a medida única do BR-EXP-006, já congelada. Isso ainda não é um teste: os exercícios são os mesmos do aprendizado.

## A comparação, em companhias fora do aprendizado

As companhias do Brasil foram divididas em 5 partes. Cada parte foi julgada pelos pesos aprendidos com as outras 4 e com os EUA. Em cada exercício, 10% das avaliadas ficam em alerta. Os pesos iguais e a regra boba (a maior alavancagem) não aprendem nada.

| Regra | Em alerta | Correções em alerta | Precisão | Alarmes por acerto | Das correções do período |
| --- | --- | --- | --- | --- | --- |
| índice, com os pesos aprendidos | 296 | 20 | 6,76% | 13,8 | 14,39% |
| índice, com pesos iguais | 295 | 24 | 8,14% | 11,3 | 17,27% |
| regra boba | 294 | 14 | 4,76% | 20,0 | 10,07% |
| sorteio com o mesmo orçamento | — | — | 4,72% | 20,2 | — |

O sorteio acerta, em média, a taxa de base: os casos de correção para menos divididos pelas empresa-anos (139 em 2.947). Alarmes por acerto são as em alerta sem correção divididas pelas com correção.

## Os seis pesos

O peso diz quanto a nota sobe quando o ingrediente sobe um desvio-padrão; nenhum pode ser negativo. A coluna das dobras mostra o menor e o maior peso nas 5 partes. O percentil 99 e o desvio-padrão são do Brasil, em parte do ativo médio. O peso do caixa que não rende sai só do Brasil.

| Ingrediente | Peso aprendido | Nas 5 dobras | Percentil 99 | Desvio-padrão | Acima de zero | Zero por falta de conta |
| --- | --- | --- | --- | --- | --- | --- |
| juros acima do CDI | 0,036 | 0,021 a 0,056 | 0,347 | 0,055 | 2.354 | 0 |
| fornecedores que crescem mais que o custo | 0,084 | 0,007 a 0,135 | 0,108 | 0,017 | 1.439 | 165 |
| contas a receber que crescem mais que a receita | 0,147 | 0,129 a 0,159 | 0,206 | 0,031 | 1.461 | 41 |
| estoques que crescem mais que o custo, sem os fornecedores | 0,040 | 0,017 a 0,066 | 0,088 | 0,014 | 699 | 165 |
| resto do lucro que não virou caixa | 0,135 | 0,118 a 0,148 | 0,328 | 0,048 | 606 | 0 |
| caixa que não rende | 0,062 | 0,031 a 0,082 | 0,035 | 0,005 | 607 | 0 |

## A penalidade

A penalidade segura o tamanho dos pesos. A escolhida é a de menor perda fora da dobra, nos dois países juntos: 100. A perda mede o erro das chances que o modelo dá; menor é melhor.

| Penalidade (λ) | Perda média fora da dobra |
| --- | --- |
| 0,01 | 0,14583 |
| 0,1 | 0,14583 |
| 1 | 0,14583 |
| 10 | 0,14582 |
| 100 | 0,14574 |

## Um sétimo item, só como descrição

O item é o menor valor entre caixa e dívida, em parte do ativo médio. Com ele, a perda fora da dobra vai de 0,14574 para 0,14574, e o peso dele é 0,000. Ele não vai para a medida.

| Regra | Em alerta | Correções em alerta | Precisão | Alarmes por acerto | Das correções do período |
| --- | --- | --- | --- | --- | --- |
| índice, com os pesos aprendidos e o sétimo item | 296 | 20 | 6,76% | 13,8 | 14,39% |

## Quem entrou

Os dois países têm o mesmo peso total. Fica fora do aprendizado quem não deixa ver o acontecimento, não tem lucro, caixa operacional ou ativo, ou não tem alavancagem. Nos EUA, o acontecimento é o desfecho do estudo americano.

| País | Exercícios | Avaliadas | Companhias | Com a medida | No aprendizado | Com correção | Peso de cada uma |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Brasil | 2010 a 2016 | 3.014 | 595 | 2.947 | 2.947 | 139 | 3,002 |
| EUA | 2011 a 2016 | 15.638 | 4.207 | 15.638 | 14.744 | 303 | 0,600 |

| Exercício no Brasil | Avaliadas | Alertas de cada regra | Com a medida |
| --- | --- | --- | --- |
| 2010 | 408 | 41 | 361 |
| 2011 | 427 | 43 | 421 |
| 2012 | 427 | 43 | 420 |
| 2013 | 445 | 45 | 444 |
| 2014 | 434 | 44 | 432 |
| 2015 | 441 | 45 | 437 |
| 2016 | 432 | 44 | 432 |

As contagens de 1 a 4 aparecem como "menos de 5", e — marca o número que as revelaria.

## Conferências antes de aprender

- As entradas têm os SHA-256 da ficha.
- As avaliadas e a alavancagem delas, refeita das contas lidas, são as do estudo 1.
- Os acontecimentos do Brasil são os das contagens públicas (`docs/acontecimentos_numeros.json`).
- As empresa-anos dos EUA, as com o desfecho e as que têm o R2a são as já publicadas em cada exercício.
- Os ingredientes são os da conferência gravada antes da ficha (`docs/laboratorio/brasil/conferencias/BR-EXP-008-v1.json`).

## O índice congelado

Os pesos e as constantes estão em `docs/laboratorio/brasil/congelados/indice_de_pesos_aprendidos.json`, SHA-256 `a694fe23d59992eccf60a9609409854fe02b36772e4a2f23d51bed42f8e5598c`.

## O que este resultado não diz

Os limites estão na ficha. A comparação usa os mesmos exercícios do aprendizado: passar pela porta não é prova de que o índice funcione, e a única medida dele, se houver, é a do BR-EXP-006. Escolher a melhor de duas versões favorece quem teve sorte. O desfecho dos EUA não é o do Brasil. Companhias não financeiras.

## Execução

Commit `f03d7d8d93ed4c0d2a1d7275bbeb2f88931a8a1c`, Python `3.13.18`, lock `86cae631e337d1bf1e9388acbc87e93db22098ccb267e58c489938a29e39b148`; de 26/12/2026 20:18 UTC a 26/12/2026 20:24 UTC. As entradas e os SHA-256 estão no JSON.
