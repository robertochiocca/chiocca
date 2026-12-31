# Resultado do BR-EXP-009: o índice de pesos iguais, versão 2 (só escolhe, não prova)

> **Exploratório, não registrado.** Gerado de `docs/laboratorio/brasil/resultados/BR-EXP-009-v1.json` ([ficha BR-EXP-009, versão 1](../BR-EXP-009-v1.md), aprovada por Roberto em 27/12/2026, com dois acréscimos). A pergunta: três mudanças, cada uma sozinha e as três juntas, fazem o índice de pesos iguais achar mais correções? No Brasil, o acontecimento é a correção para menos do ano ou de um trimestre; nos EUA, é o desfecho do estudo americano. Exercícios de 2010 a 2016 no Brasil e de 2011 a 2016 nos EUA; nenhum exercício de 2017 em diante foi lido com o acontecimento. Corrigir um número não prova irregularidade, e um alerta não é acusação. O resultado não muda o v1, o v2, o estudo 2, a confirmação dos EUA, a política de sinais nem o produto.

## A resposta

**A escolhida não passou pela porta, e a versão 2 para aqui.** A escolhida é a variante “(a) comparada com o setor”, com 1,96 vezes o sorteio na média dos dois países. No Brasil, ela não acertou mais que a versão 1. Pela regra escrita antes, nenhuma outra variante entra no lugar dela.

## As quatro variantes nos dois países

Em cada exercício, 10% das avaliadas ficam na lista. Os acertos são as empresa-anos da lista com o acontecimento, entre as que deixam vê-lo. “Um sorteio acertaria” é a conta exata para uma lista do mesmo tamanho em cada exercício. A última coluna é a precisão menos a da versão 1, com o intervalo de 95% de 10.000 reamostragens de companhias (semente 20261227); ela é só descrição e não entra na escolha nem na porta.

### Brasil

| Lista | Acertos | Na lista | Precisão | Um sorteio acertaria | Vezes o sorteio | Precisão menos a da versão 1 |
| --- | --- | --- | --- | --- | --- | --- |
| versão 1 | 24 | 295 | 8,14% | 13,9 | 1,72 | — |
| regra boba (a maior alavancagem) | 14 | 294 | 4,76% | 13,9 | 1,01 | — |
| (a) comparada com o setor | 24 | 295 | 8,14% | 13,9 | 1,72 | +0,00 p.p. (-1,34 p.p. a +1,39 p.p.) |
| (b) com a alavancagem na soma | 24 | 295 | 8,14% | 13,9 | 1,73 | +0,00 p.p. (-0,42 p.p. a +0,43 p.p.) |
| (c) pela posição na fila | 20 | 297 | 6,73% | 14,0 | 1,43 | -1,40 p.p. (-4,42 p.p. a +1,61 p.p.) |
| as três juntas | 26 | 296 | 8,78% | 13,9 | 1,87 | +0,65 p.p. (-2,78 p.p. a +3,96 p.p.) |

### EUA

| Lista | Acertos | Na lista | Precisão | Um sorteio acertaria | Vezes o sorteio | Precisão menos a da versão 1 |
| --- | --- | --- | --- | --- | --- | --- |
| versão 1 | 68 | 1.566 | 4,34% | 32,7 | 2,08 | — |
| regra boba (a maior alavancagem) | 47 | 1.566 | 3,00% | 32,7 | 1,44 | — |
| (a) comparada com o setor | 72 | 1.566 | 4,60% | 32,7 | 2,21 | +0,26 p.p. (-0,08 p.p. a +0,62 p.p.) |
| (b) com a alavancagem na soma | 70 | 1.566 | 4,47% | 32,7 | 2,14 | +0,13 p.p. (-0,17 p.p. a +0,44 p.p.) |
| (c) pela posição na fila | 44 | 1.566 | 2,81% | 32,7 | 1,35 | -1,53 p.p. (-2,57 p.p. a -0,54 p.p.) |
| as três juntas | 45 | 1.566 | 2,87% | 32,7 | 1,38 | -1,47 p.p. (-2,47 p.p. a -0,53 p.p.) |

As contagens de 1 a 4 aparecem como "menos de 5", e — marca o número que as revelaria.

## A escolha

Vale a maior média de vezes o sorteio nos dois países. No empate, a que muda menos coisas e, depois, a ordem (a), (b), (c).

| Variante | Brasil | EUA | Média |
| --- | --- | --- | --- |
| (a) comparada com o setor | 1,72 | 2,21 | 1,96 |
| (b) com a alavancagem na soma | 1,73 | 2,14 | 1,94 |
| (c) pela posição na fila | 1,43 | 1,35 | 1,39 |
| as três juntas | 1,87 | 1,38 | 1,62 |

## A porta

A escolhida só segue com sim nas seis respostas. Ela acertou…

| País | mais que a versão 1? | mais que a regra boba? | mais que o sorteio? |
| --- | --- | --- | --- |
| Brasil | não | sim | sim |
| EUA | sim | sim | sim |

## O que muda em cada variante

- **(a) O setor.** De cada ingrediente sai a mediana das avaliadas do mesmo setor e exercício, e só depois o negativo vira zero. Com menos de 10 companhias com o ingrediente no grupo, ou sem setor, a comparação é com todas as avaliadas do exercício no país.
- **(b) A alavancagem.** Ela entra na soma como um sétimo item, com o peso de um ingrediente.
- **(c) A posição na fila.** No lugar do valor de cada ingrediente entra a posição dele entre as avaliadas do exercício no país, de 0 a 1.
- **As três juntas.** Primeiro o setor, depois a posição na fila; a alavancagem entra pela posição dela.

## Quem entrou

| País | Exercícios | Avaliadas | Companhias | Dá para ver o acontecimento | Com o acontecimento | Sem nota | Sem setor |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Brasil | 2010 a 2016 | 3.014 | 595 | 2.947 | 139 | 0 | menos de 5 |
| EUA | 2011 a 2016 | 15.638 | 4.207 | 15.638 | 326 | 765 | 0 |

| País | Exercício | Avaliadas | Em cada lista | Dá para ver o acontecimento |
| --- | --- | --- | --- | --- |
| Brasil | 2010 | 408 | 41 | 361 |
| Brasil | 2011 | 427 | 43 | 421 |
| Brasil | 2012 | 427 | 43 | 420 |
| Brasil | 2013 | 445 | 45 | 444 |
| Brasil | 2014 | 434 | 44 | 432 |
| Brasil | 2015 | 441 | 45 | 437 |
| Brasil | 2016 | 432 | 44 | 432 |
| EUA | 2011 | 2.354 | 236 | 2.354 |
| EUA | 2012 | 2.733 | 274 | 2.733 |
| EUA | 2013 | 2.754 | 276 | 2.754 |
| EUA | 2014 | 2.730 | 273 | 2.730 |
| EUA | 2015 | 2.620 | 262 | 2.620 |
| EUA | 2016 | 2.447 | 245 | 2.447 |

## Conferências antes de medir

- As entradas têm os SHA-256 da ficha, e o índice congelado tem o do resultado do BR-EXP-008.
- As avaliadas do Brasil e a alavancagem delas, refeita das contas lidas, são as do estudo 1.
- Os acontecimentos do Brasil são os das contagens públicas, e as contagens dos EUA são as já publicadas em cada exercício.
- Os ingredientes são os da conferência do BR-EXP-008, e o percentil 99 e o desvio-padrão, refeitos, são os congelados.
- No Brasil, a versão 1 e a regra boba acertaram o que o BR-EXP-008 publicou.

## A fórmula

Nenhuma fórmula foi congelada, porque a escolhida não passou.

## O que este resultado não diz

Os limites estão na ficha. A escolha não é prova: os exercícios são os mesmos em que a versão 1 foi escolhida. O acontecimento não é o mesmo nos dois países, e a média trata os dois como iguais. No Brasil os acontecimentos são poucos, e alguns acertos a mais ou a menos trocariam a escolhida. Companhias não financeiras.

## Execução

Commit `64624e132625b5f13dc2befa014fd9ed25e228fd`, Python `3.13.18`, lock `86cae631e337d1bf1e9388acbc87e93db22098ccb267e58c489938a29e39b148`; de 27/12/2026 16:50 UTC a 27/12/2026 16:55 UTC. As entradas e os SHA-256 estão no JSON.
