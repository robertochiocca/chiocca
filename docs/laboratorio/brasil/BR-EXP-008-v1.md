# Ficha BR-EXP-008, versão 1: o índice de pesos aprendidos: seis ingredientes do balanço, em dinheiro sobre o ativo (só aprende, não mede)

> **exploratório, não registrado.** Gerada por `python -m chiocca.laboratorio.ficha_br --documentos` a partir de `BR-EXP-008-v1.json`; ficha 10 da fila do laboratório do Brasil, separada da fila dos EUA (a regra de um experimento por vez vale para as duas). Aprovada por Roberto em 25/12/2026: o item 3 da mensagem, com estas palavras: “Desenho aprovado. Escreva a ficha, envie e depois rode. Chame de “índice de pesos aprendidos”. O nome “Índice Chiocca” fica guardado para uma versão que passe num teste. a) Seis ingredientes, em reais ÷ ativo médio, com valor negativo contando zero: 1) juros: a parte J da D1; 2) fornecedores: a parte F da D1; 3) recebíveis: a parte R da D1; 4) estoques: primeiro o estoque bruto = (estoques em t − estoques em t−1) − estoques em t−1 × crescimento do custo, com o negativo contando zero. O ingrediente é o estoque bruto menos F, também com o negativo contando zero; 5) resto do lucro sem caixa: lucro líquido − caixa operacional + F − R − estoque bruto; 6) caixa que não rende: CDI médio do ano × média de t e t−1 de (caixa e equivalentes + aplicações financeiras) − receitas financeiras. b) A lista foi escrita em 25/12/2026, às 11h57, antes de o BR-EXP-003 rodar (12h14). Registre isso na ficha, e também o que já se sabia ao aprová-la: o R2a não passou, e a D1 acertou 10 em 271 na escolha. Registre ainda que o Claude (claude.ai) conferiu, sem usar republicação nenhuma, a cobertura das contas na DFP pública de 2010 a 2022 e a repetição entre os ingredientes de 2010 a 2016: nenhuma conta falta, e a maior correlação entre dois ingredientes foi 0,18. Refaça essa conferência no universo exato, antes de aprender os pesos. c) Conta que falta, ou divisor igual a zero: o ingrediente conta zero, e a ficha diz em quantos casos. Sem lucro, caixa operacional ou ativo: sem valor. d) Dados de aprendizado, e nenhum outro: - Brasil, 2010 a 2016. O acontecimento é a queda na republicação anual ou o trimestre reapresentado para menos (este desde 2011). - EUA, 2011 a 2016, com o desfecho do estudo americano. Nos EUA, a taxa do ingrediente 1 é a mesma do juro implícito do estudo americano, e o ingrediente 6 fica fora, porque o juro da época era quase zero: o peso dele sai só do Brasil. - Os dois países entram com o mesmo peso total. e) O modelo: regressão logística que aprende só seis pesos, nenhum negativo. Cada ingrediente é limitado ao percentil 99 e dividido pelo desvio-padrão dos anos de aprendizado do próprio país, com essas constantes publicadas. Controles que não entram na nota: país × exercício e decil de alavancagem. Penalidade L2 com λ em 0,01, 0,1, 1, 10 e 100, escolhida pela perda fora da dobra, em 5 dobras por companhia, semente 20261225. f) A versão simples: a soma dos seis, com pesos iguais. g) Qual versão segue: a de maior precisão fora da dobra no Brasil, com 10% de alertas por exercício. No empate, a simples. h) A porta: a versão que segue só vai para a medida se, fora da dobra no Brasil, acertar mais que o sorteio e mais que a regra boba. Se não acertar, o índice para aqui, e isso é publicado. i) Só como descrição: o modelo com e sem um sétimo item, o menor valor entre caixa e dívida ÷ ativo médio. Ele não vai para a medida. j) Congele os pesos e as constantes num JSON com SHA-256 e envie antes do item 4. Nenhum exercício de 2017 em diante é lido com desfecho nesta ficha. k) Nada muda na confirmação dos EUA, nas secundárias dela nem nos arquivos registrados. Essa parte americana fica fora do README, do site e da API.”

> **Emenda de texto de 26/12/2026, decidida por Roberto depois do resultado.** Item 1b da mensagem de Roberto de 26/12/2026 (noite). No item “A mesma conferência, no universo desta ficha”, a frase que começa em “pela ordem dos valores” traz a maior correlação positiva, 0,17. A maior em tamanho é −0,27, entre “juros acima do CDI” e “caixa que não rende”. O número já estava na conferência (docs/laboratorio/brasil/conferencias/BR-EXP-008-v1.json). A conta não muda, e a frase original fica na ficha.

- **Classificação:** exploratório
- **Usa o desfecho:** sim
- **Exercícios:** de 2010 a 2016
- **Universo:** No Brasil, as empresa-anos não financeiras avaliadas pelo v1 no estudo 1, de 2010 a 2016: 3.014. O acontecimento pode ser visto em 2.947 delas: as que têm a DFP seguinte comparável ou, desde 2011, um trimestre comparável com o do ano seguinte. A lista de alertas é feita entre todas as avaliadas do exercício, como seria na época. Nos EUA, as não financeiras avaliadas do estudo americano, de 2011 a 2016: 15.638.

## Objetivo

Aprender com os dados quanto pesa cada um de seis ingredientes do balanço, em vez de escolher os pesos à mão (decisão de Roberto de 25/12/2026, item 3). Cada ingrediente é uma quantia que destoa do resto do balanço, dividida pelo ativo. Os pesos saem das correções para menos dos exercícios de 2010 a 2016 no Brasil e de 2011 a 2016 nos EUA. Ao lado, uma versão simples dá o mesmo peso a todos. A que acertar mais em companhias fora do aprendizado segue, se passar por uma porta, e os pesos e as constantes ficam congelados num arquivo. Esta ficha só aprende: nada de 2017 em diante é lido com o acontecimento. O resultado não muda o v1, o v2, o estudo 2, a confirmação dos EUA, a política de sinais nem o produto.

## Hipótese

Hipótese do agente, escrita antes de aprender: com poucos acontecimentos no Brasil, os pesos aprendidos devem mudar bastante de uma dobra para outra, e a soma com pesos iguais deve acertar quase o mesmo. Não há expectativa numérica.

## Linhas de base

- A regra boba, com o mesmo orçamento: as empresa-anos com a maior alavancagem do exercício, (ativo total − patrimônio líquido) ÷ ativo total (a coluna `alavancagem` do estudo 1).
- O sorteio com o mesmo orçamento: a precisão esperada é a taxa de base (os acontecimentos ÷ as empresa-anos em que dá para vê-los), sem semente.

## Métricas

- O acontecimento no Brasil: a queda na republicação anual, como em docs/republicacoes_numeros.json, ou o trimestre reapresentado para menos, como em docs/dados-novos.md, este desde 2011. Basta um dos dois. A correção só por norma ou política contábil nova não conta (docs/regra-dos-motivos.md); com os dois no mesmo exercício, só deixa de contar se os dois forem dessa classe.
- O acontecimento nos EUA: o desfecho do estudo americano, sem nenhuma mudança.
- A perda fora da dobra: a perda logarítmica média das empresa-anos do aprendizado, nos dois países juntos, com o mesmo peso total para cada um. Ela só escolhe a penalidade; no empate, vale a maior.
- A precisão fora da dobra no Brasil, com 10% de alertas por exercício: os acontecimentos em alerta ÷ as empresa-anos em alerta em que dá para vê-los. Ela escolhe a versão que segue e decide a porta.
- Só como descrição: o mesmo modelo com um sétimo item, o menor valor entre caixa e dívida ÷ ativo médio. Ele não vai para a medida. Nos EUA, o caixa dele é só o caixa e equivalentes.

## Parâmetros e sementes

- **Semente:** 20261225
- **Reamostragens:** nenhuma
- Os seis ingredientes são quantias ÷ ativo médio de t e t−1, e o valor negativo conta zero. As contas são as do mapa congelado (`variaveis.CONTAS`, por `variaveis.le_ordem`), nas colunas de t e de t−1 da mesma DFP, na versão pública no corte. J, F e R são as partes da D1 do BR-EXP-003, com o mesmo código.
- 1) Juros, a parte J: |despesas financeiras em t| − CDI médio do ano × dívida média. Nos EUA, a taxa é a do juro implícito do estudo americano.
- 2) Fornecedores, a parte F: (fornecedores em t − fornecedores em t−1) − fornecedores em t−1 × crescimento do custo.
- 3) Recebíveis, a parte R: (contas a receber em t − contas a receber em t−1) − contas a receber em t−1 × crescimento da receita.
- 4) Estoques: primeiro o estoque bruto = (estoques em t − estoques em t−1) − estoques em t−1 × crescimento do custo, com o negativo contando zero. O ingrediente é o estoque bruto − F, também com o negativo contando zero. Assim, o estoque comprado a prazo entra uma vez só, nos fornecedores.
- 5) Resto do lucro sem caixa: lucro líquido em t − caixa operacional em t + F − R − estoque bruto.
- 6) Caixa que não rende: CDI médio do ano × média de t e t−1 de (caixa e equivalentes + aplicações financeiras) − receitas financeiras. Nos EUA, ele conta zero, porque o juro da época era quase zero: o peso dele sai só do Brasil.
- Conta que falta, ou divisor igual a zero: o ingrediente conta zero, e as contagens estão na conferência abaixo. Sem lucro líquido, caixa operacional ou ativo: sem valor, fora do aprendizado e nunca em alerta.
- Tratamento: cada ingrediente é limitado ao percentil 99 e dividido pelo desvio-padrão dos anos de aprendizado do próprio país. As constantes são publicadas.
- O modelo: regressão logística que aprende só seis pesos, nenhum negativo. Os controles não entram na nota: país × exercício e decil de alavancagem. Os dois países entram com o mesmo peso total.
- Penalidade L2 com λ em 0,01, 0,1, 1, 10 e 100, escolhida pela perda fora da dobra, em 5 dobras por companhia, semente 20261225.
- A versão simples: a soma dos seis ingredientes tratados, com pesos iguais. Ela não aprende nada.
- Orçamento: em cada exercício, as ⌈10% × n⌉ primeiras, com n = as avaliadas do exercício. O maior valor primeiro; no empate, a maior alavancagem e, depois, o menor código da CVM; sem valor, nunca em alerta.
- Células: nenhuma célula publicada com menos de 5 companhias; as contagens de 1 a 4 aparecem como "menos de 5".

## Decisões escritas antes de rodar

- **O que já se sabia nesta data:** A lista dos seis ingredientes foi escrita em 25/12/2026, às 11h57, antes de o BR-EXP-003 rodar, às 12h14 (horário de Brasília). Quando a ficha foi aprovada, já se sabia que o R2a não tinha passado na medida única e que a D1 tinha acertado 10 quedas em 271 alertas na escolha. Os três primeiros ingredientes são partes da D1.
- **A conferência do Claude, antes da ficha:** O Claude (claude.ai) conferiu, sem usar republicação nenhuma, a cobertura das contas na DFP pública de 2010 a 2022 e a repetição entre os ingredientes de 2010 a 2016: nenhuma conta falta, e a maior correlação entre dois ingredientes foi 0,18.
- **A mesma conferência, no universo desta ficha:** Refeita antes de aprender e sem ler nenhum acontecimento (docs/laboratorio/brasil/conferencias/BR-EXP-008-v1.json). Nas 6.108 empresa-anos avaliadas de 2010 a 2022, falta: caixa e equivalentes em t (menos de 5) e caixa e equivalentes em t−1 (menos de 5). A maior correlação entre dois ingredientes nos anos do aprendizado foi 0,18, entre “contas a receber que crescem mais que a receita” e “estoques que crescem mais que o custo, sem os fornecedores”; pela ordem dos valores, foi 0,17, entre “fornecedores que crescem mais que o custo” e “contas a receber que crescem mais que a receita”. O ingrediente conta zero por falta de conta ou divisor igual a zero, nas 3.014 empresa-anos do Brasil: juros acima do CDI, 0; fornecedores que crescem mais que o custo, 165; contas a receber que crescem mais que a receita, 41; estoques que crescem mais que o custo, sem os fornecedores, 165; caixa que não rende, 0. Nas 15.638 dos EUA: juros acima do CDI, 9.836; fornecedores que crescem mais que o custo, 2.162; contas a receber que crescem mais que a receita, 1.755; estoques que crescem mais que o custo, sem os fornecedores, 4.384. Sem valor: 0 no Brasil e 765 nos EUA.
- **O complemento: a correção por norma nova:** O exercício de 2012 tem 60 das 275 republicações, e a causa provável era a adoção de normas novas em 2013. Por decisão de Roberto de 25/12/2026, o motivo de cada correção foi lido nas notas explicativas, antes de calcular qualquer ingrediente, por uma regra enviada antes. Os três conjuntos passaram dos 80%, e só a classe “norma ou política contábil nova” deixa de contar: no aprendizado, os acontecimentos passam de 171 para 139 (docs/motivos.md).
- **Qual versão segue, e a porta:** Segue a versão de maior precisão fora da dobra no Brasil, com 10% de alertas por exercício; no empate, a simples. Ela só vai para a medida se, fora da dobra no Brasil, acertar mais que o sorteio e mais que a regra boba. Se não acertar, o índice para aqui, e isso é publicado.
- **Detalhes fechados antes de rodar:** O desenho aprovado não os dizia, e o agente os escreveu antes de rodar. Entra no aprendizado quem deixa ver pelo menos um dos dois acontecimentos. O percentil 99 e o desvio-padrão saem de todas as avaliadas com valor e são os mesmos nas 5 dobras. A penalidade vale só para os seis pesos, e não para os controles. Cada dobra é julgada pelos pesos das outras quatro. No empate da lista de alertas, vale a maior alavancagem e, depois, o menor código da CVM.
- **O que cada resultado manda fazer:** Se a versão que segue passar pela porta, ela é a candidata B do BR-EXP-006 versão 2, já congelada, e é medida uma vez só, em 2018 a 2022. Se não passar, o BR-EXP-006 mede só a candidata de conduta, com os cortes da versão 1 dele. Nenhum resultado muda o v1, o v2, o estudo 2, a política de sinais nem o produto.
- **O que não é lido:** Nenhum exercício de 2017 em diante é lido com o acontecimento: a DFP e o ITR de 2017 entram só como o ano seguinte de 2016. Nada muda na confirmação dos EUA, nas secundárias dela nem nos arquivos registrados. O gabarito, os casos em observação e as listas lacradas do estudo 2 não são lidos.
- **Quando roda e o que sai:** Depois de enviada. O código foi escrito depois da aprovação, testado só com dados inventados e enviado antes desta ficha. Os pesos e as constantes ficam congelados em docs/laboratorio/brasil/congelados/indice_de_pesos_aprendidos.json, com o SHA-256 no resultado, e são enviados antes de o BR-EXP-006 versão 2 rodar. Saem só agregados, em PT e EN, com um relatório curto; os valores por empresa-ano vão para o repositório privado no mesmo dia.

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
| `sinais_do_estudo_1` | `c79867082585e57b288b20a991f77fda7b898422c581d27e74b0ea5e4b84e9b1` |
| `copia_dfp_2010` | `c6a9c95c2510e8a71bb583084492e9c52c3f423a3be56f1c5d2dd4f6960677ff` |
| `copia_dfp_2011` | `858423fba40124d7a30abea4e70248f7251e1d2c792e9fcece5a57afd3115f34` |
| `copia_dfp_2012` | `3aff7a726d324d29924887eed45bbc58bc30b66cd9079bafe701d55efdfe0849` |
| `copia_dfp_2013` | `ef379ac9aab9567434ca6d36053d8bd1f0a2a47a0c65a2e1d218259da530e224` |
| `copia_dfp_2014` | `b8795dba134754475a485c0f88b6542face6613bb418d261caa011d90e032f28` |
| `copia_dfp_2015` | `39a7001be9eaa91a6acc83831c816794df4f92441d7702b80da6c4b234352b4e` |
| `copia_dfp_2016` | `772f06a73c5fe80534b61365ea5d03f9d8fcce21b87823bd5c9d48699bcf71d5` |
| `copia_dfp_2017` | `1ff8185d61759e49b406c55c5d0b593587c2e76e9032c95f836f7fea02fc9d58` |
| `copia_itr_2011` | `11f0d8cc47bad618a6e705a4615f8444d652967cc210dd29af8d18cad11b2a9a` |
| `copia_itr_2012` | `f1d642a1a644e2528ae96c7963e6319a87537d083d003f965cee637ff9d39842` |
| `copia_itr_2013` | `a336c9d5d5f2e4650bf2c16a80600daf3a423d7bbcd594f1d8dd94bf12f148ea` |
| `copia_itr_2014` | `c10271ea978a7da9c0fb2ef57d6b485dc9eb8032c0634479d8f4afa90ba0ead9` |
| `copia_itr_2015` | `2755f06e74668144620b4265e59db8149284252a1b3a5bb6404c0db22b21c64b` |
| `copia_itr_2016` | `3c2954a0d7e2c4c1c6dec157134e959fd0dea0ba53001d4bab01d04727d67c21` |
| `copia_itr_2017` | `f2e626260461ec4e04614d32212ca8dc5a1be7c5b56c261343eb8866c9ed5f26` |
| `leitura_correcoes` | `2e95fa58e83beb409c1ed32ac601f42542e24139df2ee8a84f4ce921223e367b` |
| `cdi_sgs4389` | `aecfe83578f6850c42fc9fd9d945916f9103c56b5a09d524bfc38fd557ad5dcb` |
| `tabela_eua` | `01b036563b7994fb95bd3c01aded0a97db1b5eb032e5031274665795e333bc64` |
| `fsds` | `6f8cc3e704d4b53d08a37591ea7721d3b527d3bc8ac730559590b46086072f0c` |

## Ambiente

- Python `3.13`
- `requirements-lock.txt`: `86cae631e337d1bf1e9388acbc87e93db22098ccb267e58c489938a29e39b148`

## O que o resultado não pode dizer

- Corrigir um número não prova irregularidade: pode ser um erro, uma reorganização ou uma exigência do regulador. Um alerta não é acusação.
- A porta não é um teste: os exercícios são os mesmos do aprendizado, e só as companhias são outras. O teste é a medida única do BR-EXP-006.
- A melhor das duas versões é escolhida com o mesmo dado da porta, o que favorece quem teve sorte.
- O percentil 99 e o desvio-padrão saem de todas as avaliadas do país, também das companhias da dobra que é julgada. Eles não usam o acontecimento.
- O acontecimento não é o mesmo nos dois países: no Brasil, a correção para menos do ano ou de um trimestre; nos EUA, o desfecho do estudo americano.
- As despesas e as receitas financeiras incluem a variação cambial, que mexe nos juros e no caixa que não rende em anos de real fraco. A fórmula não muda.
- Nos EUA, o ingrediente dos juros conta zero em 9.836 das 15.638 empresa-anos, porque falta alguma das contas. O peso dele aprende menos com os EUA que os dos outros.
- Quem inflou o resultado e nunca corrigiu entra como quem não teve o acontecimento, e o resultado não mede o tamanho desse efeito.
- O índice só vê o que passa por juros, fornecedores, recebíveis, estoques, lucro e caixa, e só na DFP anual. Trimestre, nota explicativa e parte relacionada ficam fora.
- Companhias abertas não financeiras, em exercícios antigos. Os pesos podem não valer para os de hoje.
