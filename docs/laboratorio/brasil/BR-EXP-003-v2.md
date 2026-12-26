# Ficha BR-EXP-003, versão 2: três candidatas para o v3 com 10% de alertas por exercício: a C1, o R2a e uma medida em dinheiro sobre o ativo

> **exploratório, não registrado.** Gerada por `python -m chiocca.laboratorio.ficha_br --documentos` a partir de `BR-EXP-003-v2.json`; ficha 6 da fila do laboratório do Brasil, separada da fila dos EUA (a regra de um experimento por vez vale para as duas). Aprovada por Roberto em 25/12/2026: o item 3 da mensagem, com estas palavras: "BR-EXP-003: aprovada, com dois acréscimos, numa versão 2 da ficha. a) As três condições para vencer ficam exatamente como estão: ligada dentro dos decis de alavancagem, acima da regra boba e acima do histórico de republicações. Nenhuma fica mais fácil. b) Entra uma leitura intermediária, com o nome “acrescenta”. Ela vale quando a escolhida cumpre as condições (1) e (2), não vence o histórico, e tem DR ÷ erro de 1,645 ou mais, dentro dos decis de alavancagem, também só entre as companhias que nunca republicaram antes, pelo que era visível no corte. c) “Acrescenta” não é vitória. Todo texto que usar essa leitura diz, na mesma frase, que a escolhida não venceu o histórico de republicações. d) A medida principal continua com todas as companhias. Nenhuma sai dela. e) Escreva na ficha que a leitura intermediária entrou depois do BR-EXP-002 e antes de qualquer resultado das candidatas, e por quê: vencer o histórico é difícil com tão poucos eventos, e interessa saber se o sinal acha casos novos. f) Antes de rodar, simule com código versionado a chance de cada leitura (vence, acrescenta, nenhuma), com um sinal sem efeito e com sinais de 2, 2,5 e 3 vezes, e grave na ficha. O resultado da simulação não muda nenhuma condição. g) Acrescente a limitação: a despesa financeira da D1 inclui variação cambial, que pode marcar companhias com dívida em dólar em anos de real fraco. A fórmula não muda. h) As fórmulas, os 10% e a escolha em 2010 a 2016 ficam como estão. i) Envie a ficha, com a minha aprovação gravada, e só depois rode: a escolha e, em seguida, a medida única. Se faltar uma escolha que possa mudar o resultado, pare este item antes de cruzar qualquer coisa e relate."

- **Classificação:** exploratório
- **Usa o desfecho:** sim
- **Exercícios:** de 2010 a 2022
- **Universo:** As empresa-anos não financeiras avaliadas pelo v1 no estudo 1, de 2010 a 2022. O alerta de cada regra é dado entre todas as avaliadas do exercício (6.108 nos 13 exercícios), como seria na época. A medida usa as que têm a DFP seguinte comparável, as mesmas do BR-EXP-002 e do docs/republicacoes_numeros.json: 5.623, sendo 2.754 em 2010 a 2016, 414 em 2017 e 2.455 em 2018 a 2022. As outras são contadas por motivo.

## Objetivo

Achar um ponto de partida para o v3 (decisão de Roberto de 25/12/2026, item 6a). Três candidatas, com a fórmula fechada antes de qualquer resultado, concorrem em 2010 a 2016 com o mesmo orçamento: 10% de alertas em cada exercício. A melhor é medida uma vez só, em 2018 a 2022. O que se procura é a queda: a republicação que diminui o patrimônio ou o lucro, ou seja, o número de antes era maior que o corrigido. As regras a vencer são a regra boba (as mais endividadas) e o histórico de republicações (quem já republicou). O resultado não muda o v1, o v2, o estudo 2, a política de sinais nem o produto.

## Hipótese

Hipótese do agente, escrita na versão 1, antes de o BR-EXP-002 rodar, e mantida aqui: a medida em dinheiro acerta mais que a C1 e que o R2a, porque pesa o tamanho do desvio em reais, e não só a posição no exercício, e porque junta quatro lugares onde um resultado inflado costuma deixar rastro. A vantagem sobre a regra boba deve ser pequena e pode não aparecer, porque são poucos eventos. Não há expectativa numérica.

## Linhas de base

- A regra boba, com o mesmo orçamento: as empresa-anos com a maior alavancagem do exercício, (ativo total − patrimônio líquido) ÷ ativo total (a coluna `alavancagem` do estudo 1).
- O histórico de republicações, com o mesmo orçamento: primeiro as companhias que já republicaram algum exercício anterior da janela, pela regra da seção 7.2 do pré-registro do estudo 2, com a republicação visível no corte do exercício (a de t−1 aparece no comparativo da DFP de t); dentro de cada parte, a maior alavancagem primeiro. Em 2010 não há histórico, e a ordem é só a da alavancagem.
- O sorteio com o mesmo orçamento: a precisão esperada é a taxa de base (as quedas ÷ as empresa-anos), sem semente.

## Métricas

- O desfecho: a queda, como no docs/republicacoes_numeros.json. A DFP de t+1 muda o patrimônio ou o lucro de t acima da tolerância e de 1% do ativo total, e pelo menos um dos dois diminui. O erro de escala (as duas contas mudam exatamente mil vezes) e o só aumento contam como sem queda.
- A precisão no orçamento: as quedas em alerta ÷ as empresa-anos em alerta com a medida, nos exercícios do período juntos. Ao lado: os alarmes por acerto (as em alerta sem queda ÷ as quedas em alerta), as quedas em alerta ÷ todas as quedas e a taxa de base.
- A DR dentro dos decis de alavancagem do alerta da escolhida, com o erro do bootstrap por companhia que refaz os decis, pela conta da confirmação dos EUA (a mesma do BR-EXP-002).
- A diferença de precisão entre a escolhida e cada regra a vencer, pareada: o mesmo sorteio de companhias para as duas, com o limite inferior unilateral de 95%.
- Como descrição, sem decidir nada: as mesmas medidas nas quedas e aumentos juntos e nos só aumentos, e em quantas empresa-anos cada parte da medida em dinheiro é maior que zero.
- A conta da leitura intermediária: a mesma DR dentro dos decis, só com as empresa-anos das companhias que nunca republicaram antes. Os decis e as reamostragens são refeitos só entre elas, com a mesma semente; o alerta é o mesmo da medida principal.

## Parâmetros e sementes

- **Semente:** 20261225
- **Reamostragens:** 10000
- A C1, igual à dos EUA (`us_exp_008.c1`): o maior percentil, dentro do exercício, entre o TATA, o DSRI e o salto do DPO do v1, entre as avaliadas do exercício com o valor; sem nenhum dos três, sem valor.
- O R2a, com a fórmula dos EUA (`us_exp_006_v2.r2a`): [(fornecedores em t − fornecedores em t−1) − fornecedores em t−1 × crescimento do custo] ÷ ativo médio. Sem alguma das contas, com o custo em t−1 igual a zero ou com o ativo médio igual a zero, sem valor. Nos EUA, o alerta dele é o decil superior dentro de exercício × setor; aqui, os 10% do exercício inteiro, que é o orçamento pedido para as três.
- A medida em dinheiro (D1): D1 = (J + F + R + L) ÷ ativo médio. Cada parte é em reais, e o valor negativo conta como zero.
- J, a despesa financeira acima do CDI: |despesas financeiras em t| − CDI médio do ano × dívida média. Dívida = empréstimos de curto prazo + empréstimos de longo prazo; dívida média = a média de t e t−1.
- F, o R2a em reais: (fornecedores em t − fornecedores em t−1) − fornecedores em t−1 × crescimento do custo.
- R, os recebíveis além da receita: (contas a receber em t − contas a receber em t−1) − contas a receber em t−1 × crescimento da receita.
- L, o lucro que não virou caixa: lucro líquido em t − caixa operacional em t + F − R, com F e R já sem o valor negativo.
- Crescimento = (|x em t| − |x em t−1|) ÷ |x em t−1|, como nos EUA. Ativo médio = (ativo total em t + ativo total em t−1) ÷ 2. As contas são as do mapa congelado (`variaveis.CONTAS`, por `variaveis.le_ordem`), nas colunas de t e de t−1 da mesma DFP, na versão pública no corte. O caixa operacional é o do v1, e o CDI médio do ano é o de `cdi.medio`.
- Conta que falta na D1: sem o lucro líquido, o caixa operacional ou o ativo total de t e de t−1, ou com o ativo médio igual a zero, sem valor. Em J, F e R, a parte sem alguma conta, ou com o custo ou a receita em t−1 igual a zero, conta como zero.
- Orçamento: em cada exercício, as ⌈10% × n⌉ primeiras, com n = as avaliadas do exercício. O maior valor primeiro; no empate, a maior alavancagem e, depois, o menor código da CVM; sem valor, nunca em alerta.
- Bootstrap: por companhia, com todas as empresa-anos dela, 10.000 reamostragens, semente 20261225. O alerta é o da época e não muda na reamostragem; os decis são refeitos.
- Células: nenhuma célula publicada com menos de 5 companhias; as contagens de 1 a 4 aparecem como "menos de 5".
- Nunca republicou antes: a companhia sem nenhum exercício anterior da janela republicado, pelo que era visível no corte do exercício. É o contrário da marca do histórico de republicações, com a mesma regra (a seção 7.2 do pré-registro do estudo 2, que conta as quedas, os só aumentos e os erros de escala). Só contam os exercícios do universo desta ficha, como na seção 7.2: o exercício em que o v1 não avaliou a companhia, ou sem a DFP seguinte comparável, não conta como republicado. Em 2010, todas.

## Decisões escritas antes de rodar

- **O que foi escrito antes e depois do BR-EXP-002:** As candidatas, as fórmulas, os 10%, a escolha em 2010 a 2016, a medida única e as três condições para vencer são os da versão 1, escrita e enviada antes de o BR-EXP-002 rodar, para ninguém escolher sinal depois de ver resultado. A leitura intermediária e a limitação da variação cambial entraram nesta versão, depois do BR-EXP-002 e antes de qualquer resultado das candidatas.
- **Por que entrou uma leitura intermediária:** Por decisão de Roberto de 25/12/2026: vencer o histórico é difícil com tão poucos eventos, e interessa saber se o sinal acha casos novos. Nenhuma das três condições para vencer ficou mais fácil.
- **O que já se sabia nesta data:** Nos EUA, a C1 e o R2a foram escolhidos com 2011 a 2016 e medidos em 2018 a 2024, e são as secundárias da confirmação. No Brasil, o estudo 1 mediu o v1 em 13 casos. O docs/republicacoes_numeros.json contou as republicações por exercício, sem cruzar com alerta, e mostrou que quem republicou um exercício republica mais o seguinte (11,8% contra 4,3%): por isso o histórico é uma regra a vencer. O BR-EXP-002 cruzou o alerta do v1, o do v2 e a regra boba com as quedas de 2010 a 2022 juntas, e não apareceu ligação com nenhum dos três. Ele não mediu nenhum sinal sozinho nem nenhuma candidata desta ficha; a C1, porém, usa três contas do alerta do v1. O agente não cruzou nenhum outro sinal com as republicações brasileiras. A revisão externa de 25/12/2026 cruzou o parecer do auditor com a republicação, sem ficha; o parecer não é candidato aqui.
- **Por que uma medida em dinheiro:** O v1 põe cerca de metade das empresa-anos em alerta, e mais da metade desses alertas vem só do juro implícito, uma razão que fica enorme quando a dívida declarada é pequena. Em dinheiro sobre o ativo, um desvio pequeno pesa pouco, por maior que seja a razão.
- **Cada real entra uma vez só:** O atraso a fornecedor aumenta fornecedores e o caixa operacional no mesmo valor: se L fosse só o lucro menos o caixa, F subiria, L cairia o mesmo tanto, e a medida não veria nada. A venda a prazo que não virou caixa está no lucro e nos recebíveis: contaria duas vezes. Por isso L soma F e tira R. Com F e L acima de zero, R$ 1 de atraso a fornecedor aumenta J + F + R + L em R$ 1. Com L acima de zero, R$ 1 de venda fictícia a prazo, ou de despesa omitida fora de fornecedores, também. A dívida escondida entra só pelo juro dela.
- **A escolha, em 2010 a 2016:** Vale a maior precisão nas quedas com o orçamento de 10%; no empate, a que junta menos sinais: o R2a, depois a C1, depois a D1. A precisão das três é publicada, ao lado das duas regras a vencer.
- **O intervalo de 2017:** A republicação de 2016 é vista na DFP de 2017. Sem o intervalo, a escolha e a medida usariam a mesma DFP. Nada é medido em 2017.
- **A medida única, em 2018 a 2022:** Só a escolhida é medida nesses exercícios, uma vez, ao lado das duas regras a vencer. As outras duas candidatas não são medidas neles. Ela continua com todas as companhias, e nenhuma sai dela. Depois disso, a republicação anual de 2018 a 2022 está gasta: nenhum outro sinal é medido contra ela, só com exercício novo ou com outro desfecho.
- **Leitura escrita antes:** Três condições, nas quedas de 2018 a 2022: (1) a DR dentro dos decis de alavancagem com DR ÷ erro de 1,645 ou mais, sem fator de escala, como nas secundárias da confirmação dos EUA; (2) a precisão acima da regra boba, com o limite inferior da diferença pareada (o percentil 5 das reamostragens) acima de zero; (3) o mesmo contra o histórico. Com as três, a escolhida vence, e é a candidata a sinal do v3, a confirmar em exercícios novos. Com a (1), a (2) e a conta da leitura intermediária, e sem a (3), a leitura é “acrescenta”: a escolhida não venceu o histórico de republicações, e isso não é vitória. Em qualquer outro caso, não vale nenhuma das duas, e o v3 não parte da escolhida. Nenhuma leitura muda o v1, o v2, o estudo 2, a política de sinais nem o produto.
- **Como a leitura intermediária é contada:** É a conta da condição (1), feita só entre as companhias que nunca republicaram antes: a função é a mesma, com a mesma semente, e recebe só as empresa-anos delas, de modo que os decis e as reamostragens são só delas. O alerta não é refeito: é a lista de 10% dada entre todas as avaliadas. O número sai sempre, como descrição, e só decide quando a (1) e a (2) valem e a (3) não. Se ele não puder ser calculado, a leitura intermediária não vale.
- **O que não é lido:** Nenhum exercício de 2024 em diante. A DFP de 2023 entra só como a DFP seguinte de 2022. O gabarito, os casos em observação e as listas lacradas do estudo 2 não são lidos.
- **Quando roda e o que sai:** Só com a ficha já enviada e a aprovação de Roberto gravada nela: a escolha e, em seguida, a medida única, na mesma execução. O módulo vai no mesmo envio da ficha, testado só com dados sintéticos. Se faltar uma escolha que possa mudar o resultado, nada é cruzado, e ela é relatada. Saem só agregados, em PT e EN, com um relatório curto; os valores por empresa-ano vão para o repositório privado no mesmo dia.

## Simulação feita antes de rodar

- Nenhuma republicação de verdade entrou. As listas de alerta das candidatas e da regra boba são as da base, com a alavancagem de cada empresa-ano; as republicações foram sorteadas (`python -m chiocca.laboratorio.brasil.br_exp_003 --simular`).
- O sorteio vai de 2010 a 2022 e segue as contagens já publicadas: as republicações de cada exercício e a parte das quedas, o que dá cerca de 62 quedas nas 2.455 empresa-anos da medida. Quem já republicou na simulação tem 2,73 vezes a chance das outras de republicar de novo. Quem está em alerta da candidata tem a chance de queda multiplicada pelo efeito da linha. A regra boba não tem efeito próprio, porque no BR-EXP-002 não apareceu ligação dela com as quedas.
- Cada linha diz a chance de cada leitura se a candidata for a escolhida, em 2.000 simulações com 1.000 reamostragens, com as condições como estão escritas aqui.
- Mesmo que quem está em alerta tenha 3 vezes a chance de queda, a chance de a escolhida vencer fica entre 12,0% e 16,2%; com 2 vezes, entre 1,5% e 2,4%. São poucos eventos: “nenhuma” não prova que a candidata não vê nada.
- O resultado desta simulação não muda nenhuma condição.

| Candidata | Chance de queda de quem está em alerta | vence | acrescenta (não venceu o histórico de republicações) | nenhuma |
| --- | --- | --- | --- | --- |
| R2a | sem efeito | 0,1% | 0,4% | 99,6% |
| R2a | 2 vezes | 2,4% | 10,7% | 87,0% |
| R2a | 2,5 vezes | 7,2% | 19,4% | 73,5% |
| R2a | 3 vezes | 16,2% | 29,4% | 54,3% |
| C1 | sem efeito | 0,0% | 0,2% | 99,9% |
| C1 | 2 vezes | 2,0% | 9,5% | 88,5% |
| C1 | 2,5 vezes | 6,1% | 19,2% | 74,8% |
| C1 | 3 vezes | 14,3% | 29,2% | 56,5% |
| D1 | sem efeito | 0,0% | 0,1% | 100,0% |
| D1 | 2 vezes | 1,5% | 4,3% | 94,3% |
| D1 | 2,5 vezes | 6,0% | 9,7% | 84,3% |
| D1 | 3 vezes | 12,0% | 16,4% | 71,6% |

O resultado inteiro: `docs/laboratorio/brasil/simulacoes/BR-EXP-003-v2.json`, SHA-256 `c31694b455fd1ef3b5f9d7179932fefd5368f52f603508c389ec2b88a9f5dd03`.

## Entradas

| Entrada | SHA-256 registrado |
| --- | --- |
| `base_empresa_ano` | `c2bd7873f1da1a1c24b3dac12363a8161a7b9ace2387cef9fe13e2d06fbd30bb` |
| `base_contas_2010` | `2cf42c7f7af8f9f61bfe4d8071f1680f86baf2e5e0a87a3bf5a46a4f40c3bee2` |
| `base_contas_2011` | `b00f4ed13d875b186a4e4d1790fc0232c3cf1cdf476df5f9428bfdd145603417` |
| `base_contas_2012` | `4572cae5dd978ef6a207288b94b3927d048094c26cfdb88ea0882a69a5341786` |
| `base_contas_2013` | `ab15df25f7b439c46e6390c545c136c0e5c01e1036f8626cc782b86c4d555d3a` |
| `base_contas_2014` | `98eb1c80120365e5c8362b7592781d44b9e505487111d8b4cc742cdc8c8ada5a` |
| `base_contas_2015` | `b47b9f2cc337473aa95929ae35c4f943fc4bf356e2c3bc65e79885f7b37b8074` |
| `base_contas_2016` | `b72f7fdaa79a28e112ab2673587b4784c6cb66a3756f3e056b57a05f5445df2b` |
| `base_contas_2017` | `5855f698eed471fb522d3a2db827fb4f9c0bf5057b18e29533836b6c947f93e8` |
| `base_contas_2018` | `52f675e09a92f9fad730148c7768db522e8789a90360ba323ecfa36575e09dbd` |
| `base_contas_2019` | `c3502b0f17910a14357560643a6010f00482b0953440d1577c4add2e27c12537` |
| `base_contas_2020` | `3c43f586e969a3477b6b8b50f8f54b35827f3d37feb87c33c7ed34c73ef13c2b` |
| `base_contas_2021` | `6bf7bbdb0699a4a6526ca80f35c7b1a20811764970ce3da5477d55028a4be3d4` |
| `base_contas_2022` | `add3eea48ea3936434487b99e925926f69a6c26e6a5612c4fb3c2dd9fee834b7` |
| `base_contas_2023` | `9a4ed2087601beb8998c635163c947df814b54f9847b6521c0328aad83f19001` |
| `sinais_do_estudo_1` | `c79867082585e57b288b20a991f77fda7b898422c581d27e74b0ea5e4b84e9b1` |
| `cdi_sgs4389` | `aecfe83578f6850c42fc9fd9d945916f9103c56b5a09d524bfc38fd557ad5dcb` |

## Ambiente

- Python `3.13`
- `requirements-lock.txt`: `86cae631e337d1bf1e9388acbc87e93db22098ccb267e58c489938a29e39b148`

## O que o resultado não pode dizer

- Republicar não prova irregularidade: pode ser correção de erro, mudança de política contábil ou exigência do regulador ou do auditor. Um alerta não é acusação.
- Quem inflou o resultado e nunca corrigiu conta como alarme falso, e o resultado não mede o tamanho desse efeito.
- São poucos eventos: em 2018 a 2022 há 103 republicações dos três grupos em 2.455 empresa-anos. Numa conta aproximada, com duas listas sem companhia em comum, para vencer uma regra que acerta 10 quedas a escolhida precisa acertar cerca de 19. Não vencer não prova que a candidata não funciona.
- Os exercícios de 2018 a 2022 já foram usados: o estudo 1 mediu o v1 neles, o v2 foi desenvolvido com eles, sem rótulo, e o BR-EXP-002 mediu o v1, o v2 e a regra boba em 2010 a 2022 juntos. A confirmação só pode vir de exercícios novos.
- Escolher a melhor de três em 2010 a 2016 favorece quem teve sorte nesses exercícios. Por isso a precisão da escolha não é evidência; só a da medida única conta.
- A D1 vê a dívida escondida só pelo juro dela, com peso pequeno. Não vê dívida sem despesa financeira nem manipulação que não passe por fornecedores, recebíveis, juro ou caixa.
- A despesa financeira da D1 inclui a variação cambial, que pode marcar companhias com dívida em dólar em anos de real fraco. A fórmula não muda.
- As fórmulas são nossas e usam só a DFP anual; trimestre, nota explicativa e parte relacionada ficam fora.
- Companhias abertas brasileiras não financeiras; não vale automaticamente para os EUA.
