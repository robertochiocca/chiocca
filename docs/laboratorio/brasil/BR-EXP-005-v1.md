# Ficha BR-EXP-005, versão 1: o crescimento forte e o alerta repetido, contra as quedas de 2011 a 2016

> **exploratório, não registrado.** Gerada por `python -m chiocca.laboratorio.ficha_br --documentos` a partir de `BR-EXP-005-v1.json`; ficha 5 da fila do laboratório do Brasil, separada da fila dos EUA (a regra de um experimento por vez vale para as duas). **Não roda (decisão de Roberto de 25/12/2026).** Fica engavetada: ela explica os alarmes do v1, e o v3 não parte dele. O texto abaixo é o do rascunho, escrito antes desta decisão.

- **Classificação:** exploratório
- **Usa o desfecho:** sim
- **Exercícios:** de 2011 a 2016
- **Universo:** As empresa-anos não financeiras avaliadas pelo v1 no estudo 1, de 2011 a 2016, com a DFP seguinte comparável, como no BR-EXP-002 e no docs/republicacoes_numeros.json: 2.393, com 133 republicações dos três grupos (queda, só aumento e erro de escala). O exercício de 2010 entra só para dizer quem já estava em alerta no ano anterior, e a DFP de 2017, só para ver a republicação de 2016. A pergunta A é medida na amostra comum, as que têm o crescimento das vendas e a alavancagem, para que entre as colunas só mude a variável dos decis. A pergunta B, nas que estão em alerta em t e foram avaliadas também em t−1. As que ficam fora são contadas, por motivo.

## Objetivo

Procurar de onde vêm os alarmes falsos do v1 (decisão de Roberto de 25/12/2026, item 8a). São dois suspeitos: a companhia que cresce muito, porque o crescimento das vendas entra no M-score, e o alerta que se repete de um ano para o outro. Pergunta A: o crescimento forte se liga às quedas, e a ligação do alerta do v1 muda quando se comparam só companhias de crescimento parecido? Pergunta B: entre as que estão em alerta, as de alerta repetido têm mais ou menos quedas que as de alerta novo? É descrição, nos moldes do US-EXP-009: nenhum sinal é escolhido. Usa só 2011 a 2016, e a medida única de 2018 a 2022, que é do BR-EXP-003, continua inteira.

## Hipótese

Hipótese do agente, escrita antes de rodar e à espera da aprovação de Roberto: (1) o crescimento forte tem mais quedas, porque a companhia que cresce muito tem mais pressão por resultado (Beneish, 1999); (2) dentro dos decis de crescimento, a ligação do alerta do v1 fica parecida com a de dentro dos decis de alavancagem; (3) o alerta repetido tem menos quedas que o novo, porque o juro implícito, que sozinho responde por mais da metade dos alertas, tende a se repetir enquanto a dívida da companhia não muda. Como são poucos eventos, esperamos que a maioria dos intervalos inclua o zero. Não há expectativa numérica.

## Linhas de base

- A alavancagem, a comparação, como no US-EXP-009 e no BR-EXP-002: as mesmas medidas dentro dos 10 decis de alavancagem de cada exercício, na mesma amostra.
- O sorteio: a taxa de base, as quedas ÷ as empresa-anos da mesma amostra, ao lado de cada número, sem semente.

## Métricas

- O desfecho: a queda, como no BR-EXP-002. A DFP de t+1 muda o patrimônio ou o lucro de t acima da tolerância e de 1% do ativo total, e pelo menos um dos dois diminui. O erro de escala e o só aumento contam como sem queda.
- Pergunta A, o crescimento forte: a DR = P(queda | crescimento forte) − P(queda | as outras), dentro dos decis de alavancagem.
- Pergunta A, o alerta do v1: a DR = P(queda | em alerta) − P(queda | fora de alerta), de três jeitos na mesma amostra: sem estratificar, dentro dos decis de alavancagem e dentro dos decis de crescimento das vendas.
- Pergunta B: entre as que estão em alerta, a DR = P(queda | alerta repetido) − P(queda | alerta novo), dentro dos decis de alavancagem.
- Cada DR com o erro do bootstrap por companhia que refaz os decis, pela conta do BR-EXP-002, e com o intervalo DR ± 1,96 × erro, como no US-EXP-009.
- Como descrição, sem decidir nada: as mesmas medidas nas quedas e aumentos juntos; e a DR do alerta repetido e a do novo, cada uma contra as que estão fora de alerta.
- Sem o desfecho: em cada decil de crescimento, a parte em alerta e por qual sinal; quantos alertas são repetidos, por sinal; e há quantos exercícios seguidos cada companhia está em alerta.

## Parâmetros e sementes

- **Semente:** 20261225
- **Reamostragens:** 10000
- Crescimento das vendas, a definição do US-EXP-009: (receita em t − receita em t−1) ÷ receita em t−1, com a receita do mapa congelado (`receita_liquida`) nas colunas de t e de t−1 da mesma DFP, na versão pública no corte. Sem a conta, ou com a receita em t−1 igual a zero ou negativa, sem valor.
- Crescimento forte: as ⌈10% × n⌉ de maior crescimento em cada exercício, com n = as avaliadas do exercício; no empate, o menor código da CVM; sem valor, nunca.
- Alerta repetido: em alerta pelo v1 em t e em t−1, cada um pelo que era público no corte do seu exercício. Alerta novo: em alerta em t, e avaliada sem alerta em t−1. Sem avaliação em t−1, fica fora da pergunta B.
- Decis: 10 por variável, dentro de cada exercício, refeitos em cada amostra e em cada reamostragem; sem o valor, fora dos decis.
- Bootstrap: por companhia, com todas as empresa-anos dela, 10.000 reamostragens, semente 20261225. O alerta e o crescimento forte são os da época e não mudam na reamostragem.
- Células: nenhuma célula publicada com menos de 5 companhias; as contagens de 1 a 4 aparecem como "menos de 5", e o número que as revelaria não sai.

## Decisões escritas antes de rodar

- **O que o pedido não diz, e o agente propõe:** Quatro escolhas são propostas do agente, e Roberto pode trocar qualquer uma antes de aprovar: o crescimento forte são os 10% que mais crescem no exercício, o mesmo orçamento do BR-EXP-003; o alerta repetido é o de dois exercícios seguidos; o desfecho é a queda, como no BR-EXP-002; e o ROA, que o US-EXP-009 também usou, fica fora, porque o pedido é o crescimento e cada variável a mais é mais uma medida com poucos eventos.
- **Por que só 2011 a 2016:** A medida única de 2018 a 2022 é da candidata que o BR-EXP-003 escolher. Medir ali o crescimento ou o alerta repetido gastaria esses exercícios com outra pergunta. O de 2017 é o intervalo, como no BR-EXP-003, e o de 2010 não tem o ano anterior avaliado.
- **O que já se sabia nesta data:** Esta ficha foi escrita depois do resultado do BR-EXP-002: nas quedas de 2010 a 2022 juntas, dentro dos decis de alavancagem, não apareceu ligação com o alerta do v1. Ele não mediu nenhum período separado, nem o crescimento, nem o alerta repetido. Também já se sabia que quem republicou um exercício republica mais o seguinte (11,8% contra 4,3%). Nos EUA, no US-EXP-009, a ligação do R2a e da C1 não sumiu dentro dos decis de crescimento.
- **Nenhuma candidata do BR-EXP-003:** A C1, o R2a e a medida em dinheiro não são medidos aqui. A escolha entre eles é do BR-EXP-003, nesses mesmos exercícios, e esta ficha não pode adiantar o resultado dela.
- **Leitura da pergunta A, escrita antes:** O crescimento forte: com o intervalo de 95% acima de zero, tem mais quedas; abaixo de zero, menos quedas; com o zero dentro, sem evidência. O alerta do v1, na amostra comum: (1) o intervalo acima de zero dentro dos decis de alavancagem e dentro dos de crescimento: a ligação não é só crescimento; (2) acima de zero só dentro dos de alavancagem: artefato de crescimento, se a DR dentro dos decis de crescimento for no máximo a metade da outra, e, se não for, inconclusivo por poder, como no US-EXP-009; (3) acima de zero só dentro dos de crescimento: o crescimento escondia a ligação; (4) em nenhum dos dois: a amostra não distingue.
- **Leitura da pergunta B, escrita antes:** Com o intervalo de 95% acima de zero, o alerta repetido diz mais que o novo; abaixo de zero, o novo diz mais que o repetido; com o zero dentro, a amostra não distingue.
- **O que a leitura muda:** Nada no v1, no v2, no estudo 2, na política de sinais nem no produto. Uma leitura daqui só vira regra do v3 por decisão de Roberto, e essa regra só pode ser testada em exercícios novos.
- **O que não é lido:** Nenhuma DFP de 2018 em diante. A DFP de 2017 entra só como a DFP seguinte de 2016. O gabarito, os casos em observação e as listas lacradas do estudo 2 não são lidos.
- **Quando roda e o que sai:** Só depois da aprovação de Roberto, gravada nesta ficha, na ordem da fila e com a ficha já enviada. O módulo é escrito depois da aprovação. Saem só agregados, em PT e EN, com um relatório curto; os valores por empresa-ano vão para o repositório privado no mesmo dia.

## Entradas

| Entrada | SHA-256 registrado |
| --- | --- |
| `base_empresa_ano` | `c2bd7873f1da1a1c24b3dac12363a8161a7b9ace2387cef9fe13e2d06fbd30bb` |
| `base_contas_2011` | `b00f4ed13d875b186a4e4d1790fc0232c3cf1cdf476df5f9428bfdd145603417` |
| `base_contas_2012` | `4572cae5dd978ef6a207288b94b3927d048094c26cfdb88ea0882a69a5341786` |
| `base_contas_2013` | `ab15df25f7b439c46e6390c545c136c0e5c01e1036f8626cc782b86c4d555d3a` |
| `base_contas_2014` | `98eb1c80120365e5c8362b7592781d44b9e505487111d8b4cc742cdc8c8ada5a` |
| `base_contas_2015` | `b47b9f2cc337473aa95929ae35c4f943fc4bf356e2c3bc65e79885f7b37b8074` |
| `base_contas_2016` | `b72f7fdaa79a28e112ab2673587b4784c6cb66a3756f3e056b57a05f5445df2b` |
| `base_contas_2017` | `5855f698eed471fb522d3a2db827fb4f9c0bf5057b18e29533836b6c947f93e8` |
| `sinais_do_estudo_1` | `c79867082585e57b288b20a991f77fda7b898422c581d27e74b0ea5e4b84e9b1` |

## Ambiente

- Python `3.13`
- `requirements-lock.txt`: `86cae631e337d1bf1e9388acbc87e93db22098ccb267e58c489938a29e39b148`

## O que o resultado não pode dizer

- Republicar não prova irregularidade: pode ser correção de erro, mudança de política contábil ou exigência do regulador ou do auditor. Um alerta não é acusação.
- São poucos eventos: 133 republicações dos três grupos, e 60 delas são do exercício de 2012, que pesa sozinho. Numa conta aproximada, com a taxa de quedas de 2010 a 2022 (3,0%), só aparece 8 vezes em 10 uma diferença de 2,0 p.p. no alerta do v1, de 3,3 p.p. no crescimento forte e, com metade dos alertas repetida, de 2,8 p.p. na pergunta B. Não aparecer não prova que não existe.
- Os exercícios de 2011 a 2016 já foram vistos: o estudo 1 e o BR-EXP-002 os usaram, e o BR-EXP-003 escolhe neles. É descrição, não teste.
- Quem inflou o resultado e nunca corrigiu conta como alarme falso, e o resultado não mede o tamanho desse efeito.
- O crescimento das vendas inclui as aquisições e a inflação. A posição dentro do exercício tira a inflação comum a todas, mas não as aquisições.
- São muitas medidas, sem correção para comparações múltiplas: os intervalos são descrição e não servem para escolher.
- Companhias abertas brasileiras não financeiras; não vale automaticamente para os EUA.
