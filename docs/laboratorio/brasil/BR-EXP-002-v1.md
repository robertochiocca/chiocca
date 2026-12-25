# Ficha BR-EXP-002, versão 1: o alerta do v1 contra as republicações de 2010 a 2022

> **exploratório, não registrado.** Gerada por `python -m chiocca.laboratorio.ficha_br --documentos` a partir de `BR-EXP-002-v1.json`; ficha 3 da fila do laboratório do Brasil, separada da fila dos EUA (a regra de um experimento por vez vale para as duas). Aprovada por Roberto em 25/12/2026: o desenho, com estas palavras: "Aprovo este desenho, e ela roda nesta sessão, depois de enviada: - a pergunta: dentro do mesmo exercício e do mesmo decil de alavancagem, as companhias em alerta do v1 republicam mais? - medida principal: a DR dentro dos decis, nas quedas, com bootstrap por companhia que refaz os decis, 10.000 reamostragens, unilateral de 95%, pelo método da confirmação dos EUA, com a semente escrita na ficha; - como descrição: quedas e aumentos juntos; a conta sem os decis; o v2; a regra boba; - controle: os só aumentos. Se o alerta se liga a eles tanto quanto às quedas, ele mede instabilidade, não resultado inflado; - nenhum sinal sozinho e nenhuma candidata do BR-EXP-003 depois de 2016; - leitura escrita antes: ligado dentro dos decis, o v3 parte do v1; ligado só sem os decis, o v1 repete o endividamento; não ligado, o v3 precisa de outros sinais; - em nenhum caso mudam o v1, o estudo 2, a política de sinais ou o produto." E: "Se faltar no desenho uma escolha que possa mudar o resultado, não rode: relate a escolha que falta."

- **Classificação:** exploratório
- **Usa o desfecho:** sim
- **Exercícios:** de 2010 a 2022
- **Universo:** As empresa-anos não financeiras avaliadas pelo v1 no estudo 1, de 2010 a 2022, com a DFP seguinte comparável pela seção 7.2 do pré-registro do estudo 2. São as 5.623 do docs/republicacoes_numeros.json, de 807 companhias, com 169 quedas, 71 só aumentos e 35 erros de escala. Das 6.108 avaliadas, 485 ficam de fora por não terem a DFP seguinte comparável.

## Objetivo

Saber de onde o v3 parte (decisão de Roberto de 25/12/2026, item 6b). A pergunta: dentro do mesmo exercício e do mesmo decil de alavancagem, as companhias em alerta do v1 republicam mais? O que se mede é a queda: a republicação que diminui o patrimônio ou o lucro, ou seja, o número de antes era maior que o corrigido. Em nenhum caso o resultado muda o v1, o estudo 2, a política de sinais ou o produto.

## Hipótese

Hipótese do agente, escrita antes de rodar (o desenho aprovado não traz hipótese): dentro dos decis, a ligação é pequena ou não aparece. O alerta do v1 pega cerca de metade das empresa-anos, e mais da metade desses alertas vem só do juro implícito, que dispara por variação cambial e arrendamentos, sem relação direta com republicação, como já dizia o pré-registro do estudo 2. Não há expectativa numérica.

## Linhas de base

- A regra boba do estudo 1 (o decil mais endividado do exercício), nas mesmas empresa-anos e só sem os decis, porque dentro deles ela quase não varia. É só descrição.
- O v2, nas mesmas empresa-anos. É só descrição. O alerta dele por empresa-ano foi recalculado com as cópias registradas das entradas, e os totais por exercício são os de docs/motor_v2_dentro_da_amostra.json.

## Métricas

- O desfecho: a queda, como no docs/republicacoes_numeros.json. A DFP de t+1 muda o patrimônio ou o lucro de t acima da tolerância e de 1% do ativo total, e pelo menos um dos dois diminui. O erro de escala (as duas contas mudam exatamente mil vezes) e o só aumento contam como sem queda.
- A medida principal: a DR dentro dos decis de alavancagem, pela conta da confirmação dos EUA (`confirmacao_eua.calculo.dr_nos_decis`). Os decis são feitos dentro de cada exercício. Em cada decil, com os exercícios juntos, conta-se a taxa de quedas das em alerta menos a das outras; a DR é a média dessas diferenças, ponderada pelo tamanho de cada decil.
- O teste: z = DR ÷ erro, contra 1,645 (unilateral de 95%). O erro é o desvio da DR nas reamostragens de companhias, com os decis refeitos em cada uma.
- A conta sem os decis, no v1 e nas quedas: com todas as empresa-anos juntas, como na seção 7.2 do pré-registro do estudo 2, e dentro de cada exercício.
- O controle: a DR dentro dos decis nos só aumentos, ao lado da das quedas, cada uma dividida pela taxa do próprio grupo.
- Como descrição, sem decidir nada: as quedas e aumentos juntos, o v2, a regra boba e, nas quedas sem os decis, a DR do v1 menos a da regra boba.

## Parâmetros e sementes

- **Semente:** 20261225
- **Reamostragens:** 10000
- O alerta do v1, a alavancagem ((ativo total − patrimônio líquido) ÷ ativo total) e a regra boba são os do resultado guardado do estudo 1. Nada é recalculado.
- Bootstrap: por companhia, com todas as empresa-anos dela, 10.000 reamostragens, semente 20261225, o mesmo sorteio para todas as contas.
- O desvio de z sem efeito: antes do cruzamento, as quedas são sorteadas de novo dentro de cada exercício e decil, em 500 réplicas com 1.000 reamostragens cada e a mesma semente, como na calibração dos EUA.
- Células: nenhuma célula publicada com menos de 5 companhias; as contagens de 1 a 4 aparecem como "menos de 5", e o número que as revelaria não sai.

## Decisões escritas antes de rodar

- **A ordem na fila:** O BR-EXP-003 entrou na fila antes, com as fórmulas das candidatas já fechadas, e espera a aprovação. Esta ficha roda antes dele, e nada do que ela mostrar muda aquelas fórmulas.
- **O que o desenho não diz:** Pelo item 6c da mesma decisão, a ficha não roda se faltar no desenho uma escolha que possa mudar o resultado. O desenho deixa quatro pontos em aberto: (1) se o fator que divide z na confirmação dos EUA vale aqui; (2) se o erro de escala conta como sem queda ou fica fora da amostra, e se ele é a mudança de exatamente mil vezes ou a com folga de 0,5%; (3) se os decis juntam os exercícios, como na conta dos EUA, ou se cada par de exercício e decil é uma célula; (4) se a conta sem os decis junta tudo ou separa os exercícios. Para nenhum deles mudar o resultado, o agente não escolhe: calcula todas as formas, e a leitura só vale se for a mesma em todas. Se não for, nenhum número sai, nem para o agente: o programa só diz quais desses pontos mudam a leitura, e a escolha que falta é relatada a Roberto antes de alguém ver o resultado.
- **As quatro formas de contar a principal:** (1) A da confirmação dos EUA, com o erro de escala como sem queda: é a medida principal. (2) A mesma, sem as empresa-anos com erro de escala. (3) A mesma, com o erro de escala com folga de 0,5%. (4) Cada par de exercício e decil como uma célula.
- **O fator que divide z:** Na confirmação dos EUA, a z do v1 é dividida por 1,08 na leitura intermediária e por 1,06 na final, fatores medidos com dados dos EUA, e a das secundárias não é dividida. Aqui, o desvio de z sem efeito é medido na amostra brasileira. É ligado se z chega a 1,645 mesmo dividida pelo maior entre 1,08 e esse desvio. É não ligado se não chega nem dividida pelo menor entre 1 e esse desvio. Entre os dois, está no limite.
- **Leitura escrita antes:** Ligado dentro dos decis (as quatro formas ligadas): o v3 parte do v1. Ligado só sem os decis (as quatro formas não ligadas e as duas contas sem os decis ligadas): o v1 repete o endividamento. Não ligado (as seis não ligadas): o v3 precisa de outros sinais. Qualquer outra combinação está no limite: nenhuma das três leituras vale, e nada sai. Em nenhum caso mudam o v1, o estudo 2, a política de sinais ou o produto.
- **O controle, escrito antes:** Se o alerta se liga aos só aumentos tanto quanto às quedas, ele mede instabilidade, não resultado inflado. A conta do agente para "tanto quanto": os só aumentos estão ligados dentro dos decis, e a DR deles dividida pela taxa deles é igual à das quedas ou maior. A divisão é necessária porque, em pontos percentuais, o grupo mais raro teria sempre a ligação menor. O alerta se liga mais às quedas se elas estão ligadas e a diferença entre as duas, no mesmo sorteio, também está. Fora disso, o controle não decide, o que é provável, porque são só 71 aumentos.
- **O que não é medido nem lido:** Nenhum sinal sozinho (o juro implícito, o DPO e o M-score), nenhuma candidata do BR-EXP-003 e nenhum recorte por exercício, período ou setor. O gabarito, os casos em observação e as listas lacradas do estudo 2 não são lidos, nem nenhuma DFP de 2024 em diante. A de 2023 entra só como a DFP seguinte de 2022.
- **O que já se sabia nesta data:** O estudo 1 mediu o v1 em 13 casos, e o motor não superou o acaso. O docs/republicacoes_numeros.json contou as republicações por exercício e por grupo, sem cruzar com alerta. O agente não cruzou nenhum alerta com as republicações brasileiras antes desta ficha: o módulo foi testado com dados inventados, e com os arquivos de verdade só foram ensaiadas as conferências e a duração da calibração. A revisão externa de 25/12/2026 cruzou o parecer do auditor com a republicação, sem ficha; o parecer não entra aqui.
- **As conferências antes de medir:** As entradas pelo SHA-256; as avaliadas e as em alerta do v1 em cada exercício, contra docs/resultados_numeros.json; as do v2, contra docs/motor_v2_dentro_da_amostra.json; as comparadas, as republicações e os grupos, contra docs/republicacoes_numeros.json; e os decis e o erro da principal, contra as funções da confirmação dos EUA, no mesmo sorteio. Se uma não bater, nada sai.
- **Quando roda e o que sai:** Nesta sessão, depois de a ficha ser enviada. Saem só agregados, em PT e EN, com um relatório curto; a tabela por empresa-ano vai para o repositório privado no mesmo dia.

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
| `alertas_do_v2` | `b1894eeb81ea88219110150854cb92fd8b1e573069b164e706aeff091de4c235` |

## Ambiente

- Python `3.13`
- `requirements-lock.txt`: `86cae631e337d1bf1e9388acbc87e93db22098ccb267e58c489938a29e39b148`

## O que o resultado não pode dizer

- Republicar não prova irregularidade: pode ser correção de erro, mudança de política contábil ou exigência do regulador ou do auditor. Um alerta não é acusação.
- Quem inflou o resultado e nunca corrigiu conta como sem queda, e o resultado não mede o tamanho desse efeito.
- Não ligado não prova que não há ligação. Pela fórmula aproximada do pré-registro do estudo 2, com metade das empresa-anos em alerta, a conta veria em 84% das vezes uma taxa de quedas 1,5 vez a das outras, e em 53% das vezes uma de 1,3 vez. Nos só aumentos, em 52% e em 29%. Na prática é menos, porque a mesma companhia aparece em vários exercícios.
- O erro por companhia cobre a repetição da mesma empresa, mas não uma onda de republicações no mesmo exercício: 60 das 275 são de 2012.
- São os mesmos exercícios em que o v1 foi medido no estudo 1 e em que o v2 foi desenvolvido, sem rótulo. Nada aqui é confirmação: ela só pode vir de exercícios novos.
- Companhias abertas brasileiras não financeiras; não vale automaticamente para os EUA.
