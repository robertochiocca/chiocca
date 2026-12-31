# Ficha BR-EXP-009, versão 1: o índice de pesos iguais na versão 2, com três mudanças, cada uma sozinha e as três juntas

> **exploratório, não registrado.** Gerada por `python -m chiocca.laboratorio.ficha_br --documentos` a partir de `BR-EXP-009-v1.json`; ficha 12 da fila do laboratório do Brasil, separada da fila dos EUA (a regra de um experimento por vez vale para as duas). Aprovada por Roberto em 27/12/2026: o item 3 da mensagem, com estas palavras: “BR-EXP-009: APROVADA. Com dois acréscimos na ficha, antes de rodar: a) a simulação diz também em quantas vezes uma variante melhor de verdade seria a escolhida e passaria pela porta, se ela acertasse 1,25 e 1,5 vez o que a versão 1 acerta; b) em “A prova”, entra a Europa como primeira prova possível, com ficha própria, se o item 4 mostrar que os dados servem. O resto do texto da prova fica. Depois: o código testado só com dados inventados e enviado; a simulação; a ficha enviada; e roda uma vez. Se a escolhida não passar pela porta, a versão 2 para ali, e isso é publicado. Se passar, congele a fórmula com SHA-256 e pare: não meça em lugar nenhum.”

- **Classificação:** exploratório
- **Usa o desfecho:** sim
- **Exercícios:** de 2010 a 2016
- **Universo:** O mesmo do BR-EXP-008. No Brasil, as empresa-anos não financeiras avaliadas pelo v1 no estudo 1, de 2010 a 2016: 3.014. O acontecimento pode ser visto em 2.947 delas e aconteceu em 139. A lista é feita entre todas as avaliadas do exercício, como seria na época. Nos EUA, as não financeiras avaliadas do estudo americano, de 2011 a 2016: 15.638, com 326 acontecimentos; 765 não têm nota e nunca entram na lista.

## Objetivo

Escolher, só com dados antigos, uma versão 2 do índice de pesos iguais, para ser provada depois em exercícios que ninguém olhou (pedido de Roberto de 26/12/2026). As mudanças são três, todas pedidas por Roberto: comparar cada ingrediente com o das companhias do mesmo setor e exercício; somar a alavancagem à nota, em vez de só competir com ela; e trocar o valor de cada ingrediente pela posição dele na fila do exercício, para um só não mandar na nota. Cada uma é medida sozinha, e depois as três juntas. Esta ficha só escolhe, não prova nada. O resultado não muda o v1, o v2, o estudo 2, a confirmação dos EUA, a política de sinais nem o produto, e a parte americana fica fora do README, do site e da API.

## Hipótese

Hipótese do agente, escrita antes de rodar e depois de ver o US-EXP-011: somar a alavancagem deve ajudar mais que as outras duas, porque nos EUA ela sozinha acertou quase tanto quanto o índice. Comparar com o setor deve ajudar pouco no Brasil, onde os grupos são pequenos. Não há expectativa numérica.

## Linhas de base

- A versão 1: o índice de pesos iguais, como está no arquivo congelado pelo BR-EXP-008 (SHA-256 `a694fe23d599…`), sem nenhum ajuste.
- A regra boba, com uma lista do mesmo tamanho: a maior alavancagem do exercício. No Brasil, (ativo total − patrimônio líquido) ÷ ativo total; nos EUA, passivo total ÷ ativo total.
- O sorteio, com uma lista do mesmo tamanho: os acertos esperados são a soma, nos exercícios, do tamanho da lista vezes a taxa do exercício (conta exata, sem semente). No Brasil, só com as empresa-anos em que dá para ver o acontecimento.

## Métricas

- O acontecimento no Brasil: a correção para menos do ano ou de um trimestre, como no BR-EXP-008. A correção só por norma ou política contábil nova não conta.
- O acontecimento nos EUA: o desfecho do estudo americano, sem nenhuma mudança.
- Vezes o sorteio: em cada país, os acertos da lista ÷ os acertos que o sorteio teria. A média simples dos dois países é o número que escolhe.
- Só como descrição: os acertos, o tamanho da lista e a precisão de cada variante em cada país, e a diferença de precisão para a versão 1, com o intervalo de 95% do bootstrap por companhia.

## Parâmetros e sementes

- **Semente:** 20261227
- **Reamostragens:** 10000
- Os seis ingredientes e as contas são os do BR-EXP-008, sem mudança. Nenhum peso é aprendido: cada ingrediente pesa 1.
- a) O setor. De cada ingrediente é subtraída a mediana do grupo (as avaliadas do mesmo setor e exercício), e só depois o negativo vira zero. A ordem importa: em cinco dos seis ingredientes, mais da metade das empresa-anos do Brasil tem zero, e a mediana daria zero.
- O grupo tem de ter pelo menos 10 companhias com o ingrediente. Sem isso, ou sem setor, a comparação é com todas as avaliadas do exercício no país. A holding entra no setor das companhias dela. Nos EUA, o setor são os 2 primeiros dígitos do SIC. Quem não tem a conta fica com zero, como na versão 1, e fora da mediana.
- b) A alavancagem. Ela entra na soma como um sétimo item, com o mesmo peso de um ingrediente. É limitada ao percentil 99 e dividida pelo desvio-padrão, como os outros. Sem o valor, conta zero.
- c) A posição na fila. No lugar do valor de cada ingrediente entra a posição dele entre as avaliadas do exercício no país, de 0 a 1: a parte das companhias com valor menor, mais metade das que têm o mesmo valor. O percentil 99 e o desvio-padrão deixam de ser usados.
- As três juntas: primeiro o setor, depois a posição na fila; a alavancagem entra pela posição dela na fila do exercício, sem comparar com o setor.
- Em (a) e em (b), o percentil 99 e o desvio-padrão são refeitos por país, nos exercícios da escolha, sem usar o acontecimento.
- A lista: em cada exercício e país, as ⌈10% × n⌉ de maior nota, com n = as avaliadas do exercício. No empate, a maior alavancagem e, depois, o menor código da CVM ou o menor CIK. Sem lucro líquido, caixa operacional ou ativo, não há nota.
- Células: nenhuma célula publicada com menos de 5 companhias; as contagens de 1 a 4 aparecem como "menos de 5".

## Decisões escritas antes de rodar

- **O que já se sabia nesta data:** No Brasil, em 2010 a 2016, a versão 1 acertou 24 em 295 alertas, a regra boba acertou 14 em 294, e um sorteio acertaria 4,72% (BR-EXP-008). Em 2018 a 2022, contra os trimestres para menos, ela acertou 11 em 214, e a vantagem pode ser só sorte (BR-EXP-006). Nos EUA, em 2018 a 2024, ela acertou 68 em 1.692, a alavancagem acertou 56, e um sorteio acertaria 30,9 (US-EXP-011). Cumpriu uma das duas condições, e a leitura foi “não acrescenta”. Os acertos dela nos EUA de 2011 a 2016 não estão em nenhum resultado publicado.
- **As escolhas do agente:** São propostas, e Roberto pode trocar qualquer uma antes de aprovar: tirar a mediana do grupo antes de zerar o negativo; o mínimo de 10 companhias; juntar a holding ao setor dela; a alavancagem com o peso de um ingrediente; a ordem das três juntas; a média dos dois países para escolher; e a porta.
- **Com que tamanho de grupo o setor funciona no Brasil:** Com 10 companhias. 2.518 das 3.014 empresa-anos têm um grupo (83,5%), em 12 a 14 setores por exercício; as outras, de 66 a 77 por exercício, são comparadas com todas. Com 15, são 74,5%; com 20, 69,5%; com 30, 38,1%, em só 3 setores. Nos EUA, com 10, são 96,3%. Dez é também o mínimo de Peasnell, Pope e Young (2000) e o dos percentis do produto. A contagem, sem acontecimento e sem nota, está em docs/laboratorio/brasil/conferencias/BR-EXP-009-v1.json.
- **A escolha:** Vale a variante com a maior média de vezes o sorteio nos dois países. No empate, a que muda menos coisas; depois, a ordem (a), (b), (c).
- **A porta, escrita antes:** A escolhida só segue se, em cada um dos dois países, acertar mais que a versão 1, mais que a regra boba e mais que o sorteio. Se não, a versão 2 para aqui, e isso é publicado. Nenhuma outra variante entra no lugar dela.
- **A prova:** Só do exercício de 2026 em diante, nos dois países, com um pré-registro próprio, aprovado por Roberto e congelado com a fórmula e o código antes de qualquer lista. Para entrar já no exercício de 2026, esta ficha tem de rodar antes de 31/03/2027. Antes disso, a primeira prova possível é a Europa, com ficha própria, se o reconhecimento dos dados dela mostrar que eles servem (acréscimo de Roberto de 27/12/2026; a regra da reserva está em docs/europa-reserva.md).
- **Nos EUA, a prova esbarra na reserva e na confirmação:** A confirmação usa os exercícios de 2025 a 2029 e o mesmo acontecimento, e até a final dela, depois de 30/04/2031, nenhum experimento do laboratório lê os dados reservados. Medir a versão 2 antes abriria a reserva e mostraria uma parte da resposta. A saída que o agente propõe: congelar a fórmula, o código e o pré-registro até 31/03/2027 e fazer a conta uma vez só, depois da final. A espera não perde dado, porque a SEC guarda cada versão entregue, com a data. A versão 2 não entra na confirmação e não muda o texto, o código nem os cortes dela.
- **No Brasil, a prova esbarra no lacre:** A CVM só mantém a última versão, e por isso a lista do exercício de 2026 tem de ser feita em maio de 2027, como na proposta dos dois braços (docs/laboratorio/brasil/proposta-dos-bracos.md). O lacre só abre para isso por decisão de Roberto. Como terceiro braço, a versão 2 endurece o corte de todos, de 1,96 para 2,13. O agente propõe que ela entre no lugar do índice de pesos iguais, se passar pela porta: assim continuam dois braços, e o corte não muda.
- **O que não é lido:** Nenhum exercício de 2017 em diante é lido com o acontecimento. A DFP e o ITR de 2017 entram só como o ano seguinte de 2016. O gabarito, os casos em observação e as listas lacradas não são lidos. Nenhum desfecho novo é procurado: o acontecimento é o do BR-EXP-008.
- **Quando roda e o que sai:** Só com a aprovação de Roberto gravada na ficha. O código é escrito depois da aprovação, testado só com dados inventados e enviado antes de rodar. Antes de rodar, uma simulação com acontecimentos sorteados diz em quantas vezes a melhor das quatro passaria pela porta só por sorte. Ela diz também em quantas vezes uma variante melhor de verdade seria a escolhida e passaria pela porta, se ela acertasse 1,25 e 1,5 vez o que a versão 1 acerta (acréscimo de Roberto de 27/12/2026). Saem só agregados, em PT e EN, com um relatório curto; a tabela por empresa-ano vai para o repositório privado no mesmo dia.

## Simulação feita antes de rodar

- Nenhum acontecimento de verdade entrou. As seis listas dos dois países são as de verdade, feitas só com as contas. Os acontecimentos foram sorteados, em 20.000 simulações (`python -m chiocca.laboratorio.brasil.simulacao_indice_v2`).
- O que se supõe. No Brasil, a versão 1 acerta 24 em média, e a regra boba, 14, como já publicado. Nos EUA, os acertos de 2011 a 2016 não estão publicados, e vale a proporção sobre o sorteio de 2018 a 2024: 71,8 e 59,1. Cada variante acerta o mesmo que a versão 1, menos a que a linha diz ser melhor, nos dois países.
- Só por sorte: se nenhuma das quatro for melhor que a versão 1, a escolhida passa pela porta em 41,1% das simulações. Por isso, passar pela porta não prova que a variante seja melhor.
- Se uma for melhor de verdade (acréscimo de Roberto): com 1,25 vez os acertos da versão 1, ela é a escolhida e passa em 83,3% a 97,2% das simulações; com 1,5 vez, em 98,6% a 100,0%.
- As listas de (a) e de (b) repetem quase toda a da versão 1 (258 e 285 de 305 no Brasil; 1.468 e 1.441 de 1.566 nos EUA). Para acertarem 1,25 vez, as poucas empresa-anos que mudam teriam de ter uma chance de até 46,3% cada uma. É um caso pouco provável: a tabela diz o que aconteceria nele, e não que ele é de esperar.
- O sorteio trata cada acontecimento como separado. De verdade, a mesma companhia às vezes repete, e isso deixa a escolha mais ao acaso do que a tabela mostra.
- O resultado desta simulação não muda nenhuma condição.

| Variante melhor de verdade | Acertos, em relação à versão 1 | É a escolhida | É a escolhida e passa pela porta |
| --- | --- | --- | --- |
| (a) comparada com o setor | 1,25 vez | 98,0% | 96,6% |
| (a) comparada com o setor | 1,5 vez | 100,0% | 100,0% |
| (b) com a alavancagem na soma | 1,25 vez | 97,3% | 97,2% |
| (b) com a alavancagem na soma | 1,5 vez | 100,0% | 100,0% |
| (c) pela posição na fila | 1,25 vez | 97,6% | 83,3% |
| (c) pela posição na fila | 1,5 vez | 100,0% | 98,6% |
| as três juntas | 1,25 vez | 98,2% | 85,7% |
| as três juntas | 1,5 vez | 100,0% | 98,8% |

O resultado inteiro: `docs/laboratorio/brasil/simulacoes/BR-EXP-009-v1.json`, SHA-256 `9389730e2538aa139a0dced798b0f8056b7bce9093198a9c8d443f3745625ded`.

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
| `indice_congelado` | `a694fe23d59992eccf60a9609409854fe02b36772e4a2f23d51bed42f8e5598c` |

## Ambiente

- Python `3.13`
- `requirements-lock.txt`: `86cae631e337d1bf1e9388acbc87e93db22098ccb267e58c489938a29e39b148`

## O que o resultado não pode dizer

- Corrigir um número não prova irregularidade: pode ser um erro, uma reorganização ou uma exigência do regulador. Um alerta não é acusação.
- As mudanças foram pensadas depois de ver o US-EXP-011. Por isso, 2018 a 2024 não prova nada sobre elas, em nenhum dos dois países.
- A escolha também não prova nada. Os exercícios são os mesmos em que a versão 1 foi escolhida, e a melhor de quatro variantes parece melhor do que é.
- No Brasil são só 139 acontecimentos em sete exercícios: poucos acertos a mais ou a menos já trocam a escolhida.
- O acontecimento não é o mesmo nos dois países, e a média trata os dois como iguais.
- Com 10 companhias no grupo, uma ou duas já mexem na mediana, e a própria companhia entra na conta.
- Em 49 das 3.014 empresa-anos do Brasil, o setor é o do cadastro de hoje, porque não havia formulário cadastral com ele até o corte.
- A posição na fila joga fora o tamanho: quem destoa muito fica só um pouco na frente de quem destoa menos.
- Nos EUA, falta alguma conta dos juros em 9.836 das 15.638 empresa-anos, e o caixa que não rende conta zero em todas. Lá, a versão 2 tem na prática menos ingredientes.
- Quem inflou o resultado e nunca corrigiu entra como quem não teve o acontecimento, e o resultado não mede o tamanho desse efeito.
