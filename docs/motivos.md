# Por que os números mudaram

> Gerado por `python -m chiocca.v2.motivos_textos` a partir de [motivos_numeros.json](motivos_numeros.json) e [acontecimentos_numeros.json](acontecimentos_numeros.json). Os motivos foram lidos em 25/12/2026 e 26/12/2026, pela [regra dos motivos](regra-dos-motivos.md), escrita e enviada antes de ler qualquer caso.

Um número entregue à CVM pode mudar por um problema de verdade, por uma norma contábil nova ou só por causa da forma do documento. Esta página conta os motivos que as próprias companhias escreveram, em dois lugares: o campo "Motivo de Reapresentação" da DFP entregue de novo e as notas explicativas do documento que trouxe o número corrigido. Nenhum sinal, alerta ou ingrediente dessas companhias entrou na leitura.

Só saem contagens. De 1 a 4 casos, aparece "menos de 5". "Oculto" é um número de 5 ou mais que, à vista, deixaria deduzir um desses.

## A DFP entregue de novo

São 172 casos, com 217 documentos. Um caso é uma companhia avaliada num exercício, de 2012 a 2022, que entregou de novo a DFP desse exercício nos 12 meses depois do corte. O corte é quatro meses depois do fim do exercício.

| Exercício | Casos | Muda número, nota ou relatório do auditor | Só forma | Motivo não declarado | Não lido |
|---|---|---|---|---|---|
| 2012 | 18 | oculto | 5 | menos de 5 | 0 |
| 2013 | 13 | oculto | menos de 5 | 0 | 0 |
| 2014 | 6 | menos de 5 | menos de 5 | menos de 5 | 0 |
| 2015 | 13 | oculto | 0 | menos de 5 | 0 |
| 2016 | 15 | 11 | menos de 5 | menos de 5 | 0 |
| 2017 | 13 | oculto | menos de 5 | 0 | menos de 5 |
| 2018 | 13 | oculto | menos de 5 | 0 | 0 |
| 2019 | 13 | 8 | menos de 5 | menos de 5 | 0 |
| 2020 | 12 | 12 | 0 | 0 | 0 |
| 2021 | 13 | oculto | menos de 5 | 0 | 0 |
| 2022 | 43 | 15 | 21 | 7 | 0 |
| Total | 172 | 115 | 42 | oculto | menos de 5 |

O motivo pôde ser lido e classificado em mais de 80% dos casos. Como passou dos 80% da regra, a classe "só forma" deixa de contar como problema no documento. "Motivo não declarado" e o que não foi lido continuam contando.

Um programa classificou os mesmos textos só por palavras, para comparar. As duas leituras concordaram em 78% dos casos lidos; em 21 casos, a diferença mudaria se o caso conta. Vale a leitura do agente.

### O que explicou as DFPs de 2022 entregues de novo

**Uma causa se repete em 2022, mas não chega à maior parte dos casos:** a DFP voltou por causa do relatório anual resumido do comitê de auditoria, que faltava ou foi trocado. O motivo não fala de mudança em número nenhum.

Dos casos "só forma" de 2022, todos citam esse relatório no motivo, menos uns poucos (menos de 5). Dos que o citam, uns citam também a B3, a bolsa, e outros não a citam. Essas DFPs voltaram de agosto a novembro de 2023, menos umas poucas (menos de 5).

No índice público da CVM, contando todas as companhias com exercício terminado em dezembro, 44 das 69 entregas novas da DFP de 2022, nos 12 meses depois do corte, caíram de agosto a novembro de 2023.

**A fonte da exigência** é o Regulamento do Novo Mercado, da B3, em vigor desde 02/01/2018 (art. 22, § 1º): "A companhia deve divulgar, anualmente, relatório resumido do comitê de auditoria contemplando as reuniões realizadas e os principais assuntos discutidos, e destacando as recomendações feitas pelo comitê ao conselho de administração da companhia."

## O número corrigido

São três conjuntos de casos. Em cada caso, foi lida a nota explicativa do documento que trouxe o número corrigido: a DFP do exercício seguinte ou o ITR do mesmo trimestre do ano seguinte.

| Conjunto | Casos | Lidos e classificados | Com o motivo declarado | As duas leituras concordam | A diferença mudaria se o caso conta |
|---|---|---|---|---|---|
| A queda na republicação anual, exercícios de 2010 a 2016 | 106 | mais de 80% | oculto | 57% | 24 |
| O trimestre reapresentado para menos, exercícios de 2011 a 2016 | 101 | 100,0% | 70,3% | 65% | 14 |
| O trimestre reapresentado para menos, exercícios de 2018 a 2022 | 104 | mais de 80% | oculto | 71% | 13 |

Nos três conjuntos, a leitura passou dos 80% da regra. Por isso a classe "norma ou política contábil nova" deixa de contar como acontecimento, no aprendizado, na escolha e na medida. "Outro motivo", "não declarado" e o que não foi lido continuam contando.

### A queda na republicação anual, exercícios de 2010 a 2016

| Exercício | Casos | Norma ou política contábil nova | Correção de erro | Outro motivo | Motivo não declarado | Não lido |
|---|---|---|---|---|---|---|
| 2010 | 12 | 0 | 7 | menos de 5 | menos de 5 | menos de 5 |
| 2011 | 16 | 0 | 6 | 5 | 5 | 0 |
| 2012 | 40 | 23 | oculto | 5 | menos de 5 | 0 |
| 2013 | 8 | 0 | oculto | menos de 5 | menos de 5 | 0 |
| 2014 | 10 | menos de 5 | 6 | 0 | menos de 5 | menos de 5 |
| 2015 | 7 | 0 | oculto | menos de 5 | 0 | 0 |
| 2016 | 13 | menos de 5 | 8 | menos de 5 | menos de 5 | 0 |
| Total | 106 | 27 | 49 | 15 | oculto | menos de 5 |

### O trimestre reapresentado para menos, exercícios de 2011 a 2016

| Exercício | Casos | Norma ou política contábil nova | Correção de erro | Outro motivo | Motivo não declarado |
|---|---|---|---|---|---|
| 2011 | 16 | 0 | 7 | oculto | menos de 5 |
| 2012 | 29 | 12 | 5 | 7 | 5 |
| 2013 | 18 | menos de 5 | 5 | 6 | oculto |
| 2014 | 9 | menos de 5 | oculto | menos de 5 | menos de 5 |
| 2015 | 15 | menos de 5 | oculto | menos de 5 | 6 |
| 2016 | 14 | menos de 5 | menos de 5 | menos de 5 | 8 |
| Total | 101 | oculto | 32 | oculto | 30 |

### O trimestre reapresentado para menos, exercícios de 2018 a 2022

| Exercício | Casos | Norma ou política contábil nova | Correção de erro | Outro motivo | Motivo não declarado | Não lido |
|---|---|---|---|---|---|---|
| 2018 | 16 | 6 | menos de 5 | menos de 5 | menos de 5 | 0 |
| 2019 | 20 | menos de 5 | menos de 5 | menos de 5 | 13 | 0 |
| 2020 | 24 | menos de 5 | 6 | menos de 5 | 12 | 0 |
| 2021 | 16 | 0 | menos de 5 | 0 | 12 | menos de 5 |
| 2022 | 28 | menos de 5 | 7 | 8 | oculto | 0 |
| Total | 104 | oculto | 21 | 19 | 52 | menos de 5 |

### O que explicou o exercício de 2012

As quedas anuais de 2012 foram: 23 por norma ou política contábil nova, 5 ou mais por correção de erro, 5 por outro motivo e menos de 5 sem o motivo declarado. Os trimestres de 2012 reapresentados para menos foram: 12 por norma ou política contábil nova, 5 por correção de erro, 7 por outro motivo e 5 sem o motivo declarado.

Das quedas anuais de 2012 por norma nova, todas citam na nota a norma de benefícios a empregados, o CPC 33 (R1), menos umas poucas (menos de 5). Dos trimestres por norma nova, todos citam na nota a norma de benefícios a empregados, o CPC 33 (R1), menos uns poucos (menos de 5). Contando as quatro normas da lista abaixo: das quedas, todas citam pelo menos uma, menos umas poucas (menos de 5); dos trimestres, todos citam pelo menos uma.

**A causa mais comum de 2012** são as normas que a CVM mandou usar nos exercícios iniciados a partir de 01/01/2013:

- CPC 33 (R1), benefícios a empregados: [Deliberação CVM 695, de 2012](https://conteudo.cvm.gov.br/export/sites/cvm/legislacao/deliberacoes/anexos/0600/deli695.pdf)
- CPC 19 (R2), negócios em conjunto: [Deliberação CVM 694, de 2012](https://conteudo.cvm.gov.br/export/sites/cvm/legislacao/deliberacoes/anexos/0600/deli694.pdf)
- CPC 36 (R3), demonstrações consolidadas: [Deliberação CVM 698, de 2012](https://conteudo.cvm.gov.br/export/sites/cvm/legislacao/deliberacoes/anexos/0600/deli698.pdf)
- CPC 18 (R2), investimento em coligada, em controlada e em empreendimento controlado em conjunto: [Deliberação CVM 696, de 2012](https://conteudo.cvm.gov.br/export/sites/cvm/legislacao/deliberacoes/anexos/0600/deli696.pdf)

O item 173 do CPC 33 (R1) manda usá-lo "de forma retrospectiva". Por isso as companhias refizeram os números de 2012, para comparar com os de 2013. Refazer o ano anterior por uma norma nova não é erro nem manipulação.

## O que muda nas contagens

Os acontecimentos que cada ficha usa, antes e depois da regra. A empresa-ano que deixa de contar continua na conta, sem o acontecimento.

| Acontecimento | Exercícios | Empresa-anos | Antes | Deixaram de contar | Depois |
|---|---|---|---|---|---|
| Problema no documento (BR-EXP-007) | 2010 a 2011 | 696 | 96 | 0 | 96 |
| Problema no documento (BR-EXP-007) | 2012 a 2016 | 1.902 | 161 | 9 | 152 |
| Problema no documento (BR-EXP-007) | 2017 | 398 | 33 | menos de 5 | oculto |
| Problema no documento (BR-EXP-007) | 2018 a 2022 | 2.352 | 157 | 29 | 128 |
| Trimestre reapresentado para menos (BR-EXP-006) | 2011 a 2016 | 2.238 | 49 | menos de 5 | oculto |
| Trimestre reapresentado para menos (BR-EXP-006) | 2017 | 396 | 15 | 0 | 15 |
| Trimestre reapresentado para menos (BR-EXP-006) | 2018 a 2022 | 2.311 | 77 | 6 | 71 |
| Queda anual ou trimestre para menos (BR-EXP-008) | 2010 a 2016 | 2.947 | 171 | 32 | 139 |

Por exercício, depois da regra:

| Exercício | Problema no documento (BR-EXP-007) | Trimestre reapresentado para menos (BR-EXP-006) | Queda na republicação anual |
|---|---|---|---|
| 2010 | 56 | – | 12 |
| 2011 | 40 | 8 | 16 |
| 2012 | 31 | oculto | 17 |
| 2013 | oculto | 8 | 8 |
| 2014 | 30 | oculto | oculto |
| 2015 | 24 | oculto | 7 |
| 2016 | oculto | 8 | oculto |
| 2017 | oculto | 15 | – |
| 2018 | oculto | oculto | – |
| 2019 | oculto | oculto | – |
| 2020 | 22 | oculto | – |
| 2021 | oculto | 14 | – |
| 2022 | 40 | oculto | – |

## Cuidados

- O motivo é o que a companhia escreveu. Ninguém conferiu se ele é verdadeiro.
- "Correção de erro" é um erro que a própria companhia diz ter corrigido. Um erro corrigido não prova manipulação.
- A leitura vê um documento por caso. Um motivo explicado em outro documento aparece como não declarado.
- Se mais de um trimestre do exercício caiu, só o primeiro foi lido.
- Quem lê é o agente de IA. Ele só põe o caso numa das classes da regra e guarda o trecho literal, a página e o número do documento. Esses trechos ficam no repositório privado, porque podem trazer nomes de pessoas.

## Como refazer

Com o repositório privado ao lado: `python -m chiocca.v2.motivos contar`, `python -m chiocca.v2.acontecimentos` e `python -m chiocca.v2.motivos_textos`.
