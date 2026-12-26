# Ficha BR-EXP-006, versão 2: a conduta da companhia antes do corte e o índice de pesos aprendidos, medidos juntos, uma vez só, contra o trimestre reapresentado para menos, com 10% de alertas por exercício

> **exploratório, não registrado.** Gerada por `python -m chiocca.laboratorio.ficha_br --documentos` a partir de `BR-EXP-006-v2.json`; ficha 11 da fila do laboratório do Brasil, separada da fila dos EUA (a regra de um experimento por vez vale para as duas). Aprovada por Roberto em 25/12/2026: o item 4 da mensagem, com estas palavras: “Aprovada com estas mudanças. Só roda depois do item 3. a) Candidata A: a melhor das três de conduta, escolhida em 2011 a 2016, como você escreveu. Candidata B: a versão do índice que passou pela porta do item 3, já congelada. b) As duas são medidas na mesma execução, em 2018 a 2022, contra o trimestre reapresentado para menos. Depois disso, esse dado está gasto. c) Como são duas, o corte fica mais duro para cada uma: z de 1,96 ou mais, e o percentil 2,5 das reamostragens acima de zero nas comparações com a regra boba e com o histórico. Vale também para a leitura “acrescenta”. Se o índice não passar pela porta, A fica com os cortes originais. d) Desempate da reentrega e das marcas juntas: os dias de demora e, depois, a alavancagem. Assim a lista não vira uma cópia da regra boba. e) Refaça a simulação com as duas candidatas, ponha na ficha, envie e só então rode. f) O resto fica como na versão 1.”

- **Classificação:** exploratório
- **Usa o desfecho:** sim
- **Exercícios:** de 2011 a 2022
- **Universo:** As empresa-anos não financeiras avaliadas pelo v1 no estudo 1, de 2011 a 2022 (não há ITR de 2010). O alerta de cada regra é dado entre todas as avaliadas do exercício, como seria na época. A medida usa as que têm algum trimestre comparável no ITR do ano seguinte e não republicaram o ano: 4.945, sendo 2.238 em 2011 a 2016, 396 em 2017 e 2.311 em 2018 a 2022 (docs/acontecimentos_numeros.json).

## Objetivo

Procurar um sinal para o v3 fora dos números do balanço (decisão de Roberto de 25/12/2026, item 5g). As três candidatas olham como a companhia entregou os documentos até o corte: se demorou, se entregou de novo, se trocou de auditor cedo. O que se procura é a correção de um número: um trimestre do exercício que o ITR do ano seguinte mostra com o lucro ou o patrimônio menor. A melhor das três em 2011 a 2016 é medida uma vez só, em 2018 a 2022. Na mesma execução é medido o índice de pesos aprendidos, congelado pelo BR-EXP-008. O resultado não muda o v1, o v2, o estudo 2, a política de sinais nem o produto.

## Hipótese

Hipótese do agente, escrita antes de cruzar qualquer coisa: quem demora, entrega de novo ou troca de auditor cedo tem controles mais fracos, e controles fracos deixam passar erros que depois são corrigidos. O efeito deve ser pequeno e pode não aparecer. Não há expectativa numérica.

## Linhas de base

- A regra boba, com o mesmo orçamento: as empresa-anos com a maior alavancagem do exercício, (ativo total − patrimônio líquido) ÷ ativo total (a coluna `alavancagem` do estudo 1).
- O histórico de republicações, com o mesmo orçamento: primeiro as companhias que já reapresentaram algum trimestre ou republicaram algum exercício anterior, de qualquer grupo (queda, só aumento ou erro de escala), pelo que era visível no corte; dentro de cada parte, a maior alavancagem primeiro. Os trimestres de t−1 aparecem no ITR de t, que só vale se a versão guardada foi entregue até o corte; o exercício t−1, na DFP de t. A republicação anual entra só aqui, como regra a vencer, e nunca como desfecho.
- O sorteio com o mesmo orçamento: a precisão esperada é a taxa de base (os acontecimentos ÷ as empresa-anos), sem semente.

## Métricas

- O desfecho: o trimestre reapresentado para menos, como em docs/dados-novos.md. Em algum dos três trimestres de t, o ITR do mesmo trimestre de t+1 mostra o lucro acumulado ou o patrimônio diferente do entregue antes, acima de R$ 1.000 e de 1% do ativo total, e pelo menos um dos dois diminui. O só aumento e o erro de escala contam como sem queda. A correção só por norma ou política contábil nova também não conta (docs/regra-dos-motivos.md).
- Quem tem a republicação anual do mesmo exercício, de qualquer grupo, sai da conta dos dois lados, na escolha e na medida: a de 2018 a 2022 está gasta (decisão de Roberto de 25/12/2026, item 4d), e o desfecho tem de ser o mesmo nos dois períodos. O alerta dessas companhias continua gastando o orçamento.
- A precisão no orçamento: os acontecimentos em alerta ÷ as empresa-anos em alerta com a medida, nos exercícios do período juntos. Ao lado: os alarmes por acerto, os acontecimentos em alerta ÷ todos os acontecimentos e a taxa de base.
- A DR dentro dos decis de alavancagem do alerta de cada candidata medida, com o erro do bootstrap por companhia que refaz os decis. É a conta do BR-EXP-003, com as mesmas funções.
- A diferença de precisão entre cada candidata medida e cada regra a vencer, pareada: o mesmo sorteio de companhias para as duas, com o percentil 2,5 das reamostragens.
- A conta da leitura intermediária: a mesma DR dentro dos decis, só com as companhias que nunca tinham reapresentado um trimestre nem republicado um exercício, pelo que era visível no corte.

## Parâmetros e sementes

- **Semente:** 20261225
- **Reamostragens:** 10000
- Demora: quantos dias entre o fim do exercício e a primeira entrega da DFP. O maior número primeiro.
- Reentrega: quantas versões novas da DFP e dos três ITRs do exercício foram entregues até o corte, sem contar a primeira de cada um. O maior número primeiro.
- Marcas juntas: quantas destas quatro valem até o corte. Uma: a DFP ou um ITR do exercício com atraso, pelos prazos da CVM, com os adiamentos de 2020 e 5 dias de folga. Outra: alguma versão nova desses documentos. Outra: a firma de auditoria trocada antes do rodízio, nos 12 meses até o corte, e já mostrada num FCA entregue até ele. E outra: um aviso ao mercado de adiamento da entrega ou da divulgação, nos 12 meses até o corte. O maior número primeiro.
- A regra de cada marca é a de `chiocca/v2/dados_novos.py`, escrita antes de contar. O aviso de refazimento das demonstrações não entra em nenhuma candidata: ele já anuncia a correção.
- O índice: a nota da versão que passou pela porta do BR-EXP-008 (com pesos iguais), com os pesos e as constantes congelados em docs/laboratorio/brasil/congelados/indice_de_pesos_aprendidos.json, nas contas da DFP pública no corte. O maior número primeiro.
- Orçamento: em cada exercício, as ⌈10% × n⌉ primeiras, com n = as avaliadas do exercício. O maior valor primeiro; no empate, a maior alavancagem e, depois, o menor código da CVM; na reentrega e nas marcas juntas, o empate vai antes disso para a maior demora; sem valor, nunca em alerta.
- Bootstrap: por companhia, com todas as empresa-anos dela, 10.000 reamostragens, semente 20261225. O alerta é o da época e não muda na reamostragem; os decis são refeitos.
- Células: nenhuma célula publicada com menos de 5 companhias; as contagens de 1 a 4 aparecem como "menos de 5".

## Decisões escritas antes de rodar

- **O dado da escolha e o dado da medida:** Nenhum dos dois está gasto. A escolha usa os trimestres reapresentados dos exercícios de 2011 a 2016: de 45 a 48 acontecimentos em 2.238 empresa-anos. A medida usa os de 2018 a 2022, uma vez só: 71 em 2.311. Depois dela, esse dado está gasto, e nenhum outro sinal é medido contra ele.
- **O que já se sabia nesta data:** O docs/dados-novos.md contou as marcas e os acontecimentos, sem cruzar uma coisa com a outra, e o docs/motivos.md contou os motivos das correções, lidos sem calcular nem olhar nenhum sinal. O agente só cruzou desfechos entre si, para ver se eram os mesmos. Nenhuma candidata de conduta foi cruzada com nada. O índice aprendeu os pesos no BR-EXP-008, com as correções de 2010 a 2016, sem ler nada de 2017 em diante com o acontecimento. O resultado dele e o do BR-EXP-007, que mediu outro sinal contra outro desfecho, já eram conhecidos. O BR-EXP-002 e o BR-EXP-003 mediram outros sinais, contra a republicação anual. No BR-EXP-003, o histórico de republicações acertou 18 quedas com 275 alertas em 2010 a 2016 e 5 com 254 em 2018 a 2022.
- **O complemento: a correção por norma nova:** Por decisão de Roberto de 25/12/2026, o motivo de cada correção foi lido nas notas explicativas, por uma regra enviada antes (docs/regra-dos-motivos.md). Os três conjuntos passaram dos 80%, e só a classe “norma ou política contábil nova” deixa de contar, com a mesma regra na escolha e na medida: em 2011 a 2016, saem menos de 5 dos 49 acontecimentos; em 2018 a 2022, saem 6 dos 77, e ficam 71 (docs/motivos.md).
- **As duas candidatas:** A candidata A é a melhor das três de conduta em 2011 a 2016. A candidata B é a versão do índice que passou pela porta do BR-EXP-008, congelada antes desta ficha. As duas são medidas na mesma execução, no mesmo dado e no mesmo sorteio de companhias. Com duas, o corte de cada uma é mais duro: assim, a chance de alguma cumprir a condição (1) só por sorte continua em até cerca de 5%, como com uma só.
- **As escolhas do agente:** Foram propostas na versão 1, e Roberto as aprovou em 25/12/2026, com uma mudança: as três candidatas de conduta; tirar da conta quem republicou o ano, também na escolha; e deixar o aviso de refazimento fora. A mudança é o desempate da reentrega e das marcas juntas: os dias de demora e, depois, a alavancagem. Assim a lista não vira uma cópia da regra boba.
- **A escolha, em 2011 a 2016:** Vale a maior precisão no trimestre reapresentado para menos, com o orçamento de 10%; no empate, a que junta menos marcas: a demora, depois a reentrega, depois as marcas juntas. A precisão das três é publicada, ao lado das duas regras a vencer.
- **O intervalo de 2017:** Os trimestres de 2016 são conferidos nos ITRs de 2017. Sem o intervalo, a escolha e a medida usariam os mesmos ITRs. Nada é medido em 2017.
- **Leitura escrita antes:** As mesmas do BR-EXP-003, com o corte mais duro, porque são duas candidatas no mesmo dado. Três condições para cada uma, em 2018 a 2022: (1) a DR dentro dos decis de alavancagem com DR ÷ erro de 1,96 ou mais; (2) a precisão acima da regra boba, com o percentil 2,5 das reamostragens da diferença pareada acima de zero; (3) o mesmo contra o histórico de republicações. Com as três, a candidata vence. Com a (1), a (2) e a conta da leitura intermediária, também com 1,96, e sem a (3), a leitura é “acrescenta”: a candidata não venceu o histórico de republicações, e isso não é vitória. Em qualquer outro caso, nenhuma das duas.
- **O que cada leitura manda fazer:** Se uma candidata vencer, o agente escreve o rascunho do pré-registro do v3 com ela como sinal, a confirmar em exercícios novos. Se acrescentar, o que quer dizer que não venceu o histórico de republicações, o rascunho junta os dois numa fórmula fechada, e esse v3 só vale se vencer o histórico sozinho em exercícios novos. Se nenhuma, o v3 não parte dela. Se mais de uma candidata passar, aqui ou no BR-EXP-007, elas não são juntadas: o agente relata. Nenhuma leitura muda o v1, o v2, o estudo 2, a política de sinais nem o produto.
- **O que não é lido:** Nenhum zip da DFP nem do ITR de 2024 em diante. A DFP e o ITR de 2023 entram só como o ano seguinte de 2022. O parecer do auditor fica fora (achado BR-21). O gabarito, os casos em observação e as listas lacradas do estudo 2 não são lidos.
- **Quando roda e o que sai:** Depois de enviada e depois do resultado do BR-EXP-008. O código da conta foi escrito depois da aprovação, testado só com dados inventados e enviado antes desta ficha. A escolha e a medida única saem na mesma execução. Se faltar uma escolha que possa mudar o resultado, nada é cruzado, e ela é relatada. Saem só agregados, em PT e EN, com um relatório curto; os valores por empresa-ano vão para o repositório privado no mesmo dia.

## Simulação feita antes de rodar

- Nenhum sinal e nenhum acontecimento de verdade entraram. As listas de 10% das duas candidatas, o que dá para medir e os acontecimentos foram sorteados (`python -m chiocca.laboratorio.brasil.simulacao_v2`), com as contagens novas, de docs/acontecimentos_numeros.json. De verdade, só as empresa-anos avaliadas e a alavancagem.
- Quem já teve o acontecimento tem mais chance de ter de novo. Quantas vezes mais, nestes dados, não foi contado: a tabela usa 2,73, o das republicações anuais, e 4. Quanto maior esse número, mais difícil vencer o histórico.
- Cada linha diz a chance de cada leitura se quem está em alerta tiver a chance multiplicada pelo efeito, em 2.000 simulações com 1.000 reamostragens, com as condições como estão escritas aqui.
- As duas têm o mesmo efeito em cada linha, e a chance é a média das duas. Com 3 vezes a chance, cada uma vence em 8,5% a 20,5% das simulações, e pelo menos uma das duas em 14,3% a 31,6%; com 2 vezes, cada uma em 0,9% a 2,7%. Mesmo com um sinal bom, o mais provável é a candidata não vencer.
- O resultado desta simulação não muda nenhuma condição.

| Quem já teve, em relação aos outros | Chance de quem está em alerta | cada uma vence | cada uma acrescenta (não venceu o histórico de republicações) | nenhuma leitura | pelo menos uma vence |
| --- | --- | --- | --- | --- | --- |
| 2,73 vezes | sem efeito | 0,0% | 0,0% | 100,0% | 0,1% |
| 2,73 vezes | 2 vezes | 2,7% | 4,3% | 93,0% | 5,1% |
| 2,73 vezes | 2,5 vezes | 11,8% | 9,5% | 78,8% | 19,7% |
| 2,73 vezes | 3 vezes | 20,5% | 16,9% | 62,6% | 31,6% |
| 4 vezes | sem efeito | 0,0% | 0,1% | 100,0% | 0,0% |
| 4 vezes | 2 vezes | 0,9% | 4,1% | 95,0% | 1,8% |
| 4 vezes | 2,5 vezes | 3,1% | 9,8% | 87,1% | 5,4% |
| 4 vezes | 3 vezes | 8,5% | 15,7% | 75,8% | 14,3% |

O resultado inteiro: `docs/laboratorio/brasil/simulacoes/BR-EXP-006-v2.json`, SHA-256 `b82139616fe35be57a297869069ac81b859d5859b68da599346bfffacdbefb3f`.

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
| `copia_dfp_2010` | `c6a9c95c2510e8a71bb583084492e9c52c3f423a3be56f1c5d2dd4f6960677ff` |
| `copia_dfp_2011` | `858423fba40124d7a30abea4e70248f7251e1d2c792e9fcece5a57afd3115f34` |
| `copia_dfp_2012` | `3aff7a726d324d29924887eed45bbc58bc30b66cd9079bafe701d55efdfe0849` |
| `copia_dfp_2013` | `ef379ac9aab9567434ca6d36053d8bd1f0a2a47a0c65a2e1d218259da530e224` |
| `copia_dfp_2014` | `b8795dba134754475a485c0f88b6542face6613bb418d261caa011d90e032f28` |
| `copia_dfp_2015` | `39a7001be9eaa91a6acc83831c816794df4f92441d7702b80da6c4b234352b4e` |
| `copia_dfp_2016` | `772f06a73c5fe80534b61365ea5d03f9d8fcce21b87823bd5c9d48699bcf71d5` |
| `copia_dfp_2017` | `1ff8185d61759e49b406c55c5d0b593587c2e76e9032c95f836f7fea02fc9d58` |
| `copia_dfp_2018` | `280dcf5acd7bdb529acc186c9a1195092a1e06cf1e33ddcdca0b11c31261296f` |
| `copia_dfp_2019` | `bc82a1162b44686e8953b521e3424a5938b6661ff4655f832db4ea9488296a0d` |
| `copia_dfp_2020` | `8fb97d1887aed1e1e2d85e54cb133baf9f65b9f46f60fa8720f09c1f7a74362e` |
| `copia_dfp_2021` | `64b8693b709538a0357c5179ae02231cb380d0000956ee57a873a21d4efda2e4` |
| `copia_dfp_2022` | `9eb49d92587a031b72017678630cecd438e85ac59fdb38fae62a35fe4960899d` |
| `copia_dfp_2023` | `504b124cb4073ff9e156ffca977565f10cd62589dbf9b1a716d433cddfc6651d` |
| `copia_itr_2011` | `11f0d8cc47bad618a6e705a4615f8444d652967cc210dd29af8d18cad11b2a9a` |
| `copia_itr_2012` | `f1d642a1a644e2528ae96c7963e6319a87537d083d003f965cee637ff9d39842` |
| `copia_itr_2013` | `a336c9d5d5f2e4650bf2c16a80600daf3a423d7bbcd594f1d8dd94bf12f148ea` |
| `copia_itr_2014` | `c10271ea978a7da9c0fb2ef57d6b485dc9eb8032c0634479d8f4afa90ba0ead9` |
| `copia_itr_2015` | `2755f06e74668144620b4265e59db8149284252a1b3a5bb6404c0db22b21c64b` |
| `copia_itr_2016` | `3c2954a0d7e2c4c1c6dec157134e959fd0dea0ba53001d4bab01d04727d67c21` |
| `copia_itr_2017` | `f2e626260461ec4e04614d32212ca8dc5a1be7c5b56c261343eb8866c9ed5f26` |
| `copia_itr_2018` | `a551278c83e5c0584edd2a29b6035e34e833176176827e3f04a28f8373df536b` |
| `copia_itr_2019` | `dbfe1e32296563a9efdcb993ed5811876e3d50b778bc547fe004af15b9a75021` |
| `copia_itr_2020` | `4ca11b431eb21aa98f813a3c18086ca600f234f5eb0dcec0c51a8641fccbca0a` |
| `copia_itr_2021` | `c8723d5ccd4a6e99e9bc1566f2a558139cee1c2d96e4b940c4bcbedcb46a173a` |
| `copia_itr_2022` | `67a20d85e2dd00f23e438a1c33f100dfc73e4db599393d913b6dd7e58ffb0001` |
| `copia_itr_2023` | `e2083e923a050243688955ad13f6a08b25216e806da76fe24cc5a9c0eda523c5` |
| `copia_fca_2010` | `9a9b933fa02c96f7cf632dbb1f7b004bb78696c81c989792b1eb60f70b001021` |
| `copia_fca_2011` | `f5c7aaa2a4464b4232a05d77c288d33bca5474edd72199a9295d6fa2a34012e8` |
| `copia_fca_2012` | `ba68b8e8c12b74fc56bf76a75ae582aa53e5adef1d61d940d5191c55b9be2e06` |
| `copia_fca_2013` | `d62ef489d8c1208ef3d41cfd25a093b8fcb5f6b47640e59288aece45d4962cce` |
| `copia_fca_2014` | `1f70b5e3a544535affb47b04a0c60a618bef872bc783e6909940d2e7dad89e3f` |
| `copia_fca_2015` | `74326a566c405d703b56af257c9fade687f112f372ae68b8624719becc8215f2` |
| `copia_fca_2016` | `229b2cfc8c0ac5e60083932381364bbdb6666f028422c13a1ac5f6dccc9e3e6c` |
| `copia_fca_2017` | `48127cf15d8baf4d31b9544b266f9511962db158d591fc9803e335a8ab081d45` |
| `copia_fca_2018` | `b20056b00927c5261ba587b668e52e4cdfe2d989e7d794491b2bb127fbd0a8cd` |
| `copia_fca_2019` | `09f84e5f5485217c8b36f8379c36f718dbdcd6d6908b4e96b68861394e76fe97` |
| `copia_fca_2020` | `ccf2ac081747da9ccefa50349a5494c263763d5dd8bb961565fd2ae64c264b20` |
| `copia_fca_2021` | `65ba4b0225e9b2106901cdf348215933be8affba79925fc71361e2f6818c7999` |
| `copia_fca_2022` | `653e2e4c5dfe58a10a6d0d9de8c690688b24981fe51e1076815b45a012f520dd` |
| `copia_fca_2023` | `35f134a03febcb16755deeaed720dadd3d30b45edaf367ef4edebd02eaab5d57` |
| `copia_fca_2024` | `f4d062b1ba699786c31b0abea2c20430697596a345c35112306326e5cdf5ac3b` |
| `copia_ipe_2010` | `5a59cfe177e36263fe7ba2e722cf45f2f82b5453e516d15d30871e65cfa58be8` |
| `copia_ipe_2011` | `d499177fb7ac34708db372582d6a885f11d264cb8add760da2f930958b9cf63d` |
| `copia_ipe_2012` | `0118951a04a1eb90b58914e133fd0bef7e98350c1df49d502e10455011a70b80` |
| `copia_ipe_2013` | `369ed51fbb1bccf3d4820dc63882b8aad09762aaab084658cd5de9462a874fcd` |
| `copia_ipe_2014` | `ec6ac4b2ef19cf69058a4a16fc64efd14bca6c40b50d1ae63ce5647c2ed208bd` |
| `copia_ipe_2015` | `35442297cf883e17194d026ec459b406ed14162048f88d8373333ac691404154` |
| `copia_ipe_2016` | `b216fc82aa83206d8c7ded8f7841f1ca70572f0d2b10f0655971854ceab179d7` |
| `copia_ipe_2017` | `5bdcc18b2c1ef7c5d593633a50d7737e35c22b610fe170dc16384c2d20a1a16b` |
| `copia_ipe_2018` | `8bc30f64ec4e2b2ec6805de1fa97afd10d8790d2334a6350b71221661ccdf9ea` |
| `copia_ipe_2019` | `1ece808881dc17f09dfaaa5cd81ee5ff9f96cb705f23787f269ebce24450ee55` |
| `copia_ipe_2020` | `757704676e462302d7c5234bd48f8ea5fa7a4b2dda7f15b1f882f3025429b910` |
| `copia_ipe_2021` | `b5ad4dcc2c0376027a23ed372469feaea11bf0dfd7ac75e2bbe99fd6b8f78ee7` |
| `copia_ipe_2022` | `44e4a5bf88efa6696b9150f4b7fde3693cbf7ec79d511b65a62c0135ac674c5d` |
| `copia_ipe_2023` | `ef1093983df55399b8ec02255eaa822d941ea797f881d00b8f61f23fb63fb1b0` |
| `copia_ipe_2024` | `65878657e487ba86b717e93f112a11cf08faf0356ae245ef6e0e72b0fbac80e2` |
| `copia_cadastro` | `bfa32041402a430b8cc1e5237d377554035369f511d0c9c2169a0182b4105d8c` |
| `leitura_correcoes` | `2e95fa58e83beb409c1ed32ac601f42542e24139df2ee8a84f4ce921223e367b` |
| `indice_congelado` | `a694fe23d59992eccf60a9609409854fe02b36772e4a2f23d51bed42f8e5598c` |
| `cdi_sgs4389` | `aecfe83578f6850c42fc9fd9d945916f9103c56b5a09d524bfc38fd557ad5dcb` |

## Ambiente

- Python `3.13`
- `requirements-lock.txt`: `86cae631e337d1bf1e9388acbc87e93db22098ccb267e58c489938a29e39b148`

## O que o resultado não pode dizer

- Republicar não prova irregularidade: pode ser correção de erro, mudança de política contábil ou exigência do regulador ou do auditor. Um alerta não é acusação.
- Quem errou e nunca corrigiu conta como alarme falso.
- A CVM só guarda a última versão de cada ITR: quem corrigiu o trimestre entregando o próprio ITR de novo não aparece como reapresentado. Isso tira acontecimentos justamente de quem reentrega, e joga contra a candidata da reentrega.
- O v1 só avalia quem entregou a DFP até o corte: quem demora mais que isso fica fora, e a demora não vê os piores casos.
- A reentrega e as marcas juntas são contagens pequenas, e muitas companhias empatam: 2.420 das 6.108 empresa-anos têm alguma versão nova até o corte, bem mais que o orçamento de 10%. O desempate pela demora e, depois, pela alavancagem decide boa parte dessas duas listas.
- A correção de um trimestre pode já estar na DFP do próprio exercício, entregue antes do corte.
- São poucos acontecimentos: de 45 a 48 em 2011 a 2016 e 71 em 2018 a 2022. Só na condição (1), com o corte de 1,645, a medida veria 8 vezes em 10 um sinal que multiplica a chance por 2,5 ou mais. Com o corte desta ficha, de 1,96, o sinal teria de ser ainda maior. Não vencer não prova que a candidata não funciona.
- O motivo de cada correção é o que a companhia escreveu nas notas, lido num documento só por caso. Quem não disse o motivo continua contando.
- O índice foi aprendido com correções de 2010 a 2016. Se elas têm outra cara em 2018 a 2022, ele perde força.
- Escolher a melhor de três favorece quem teve sorte nos exercícios da escolha. Por isso a precisão da escolha não é evidência; só a da medida única conta.
- Os exercícios de 2018 a 2022 já foram usados com outros desfechos: os casos do estudo 1, a republicação anual e o problema no documento (BR-EXP-007). A confirmação só pode vir de exercícios novos.
- Companhias abertas brasileiras não financeiras; não vale automaticamente para os EUA.
