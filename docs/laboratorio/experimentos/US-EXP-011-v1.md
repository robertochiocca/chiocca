# Ficha US-EXP-011, versão 1: o índice de pesos iguais, medido uma vez nos EUA

> **exploratório, não registrado.** Gerada por `python -m chiocca.laboratorio.registro --documentos` a partir de `US-EXP-011-v1.json`; ficha 9 da fila do [laboratório dos EUA](../../laboratorio-eua.md). Aprovada por Roberto em 26/12/2026: o item 3 da mensagem, com estas palavras: “Desenho aprovado. Escreva a ficha, envie e depois rode. Se esse número já existir, use o próximo livre. a) O que é medido: o índice congelado no BR-EXP-008 (SHA-256 a694fe23…), na versão de pesos iguais, com as constantes dos EUA que já estão no arquivo. Nada é reajustado. O caixa que não rende continua contando zero nos EUA. b) Dados: as 16.894 empresa-anos avaliadas de 2018 a 2024, com o desfecho do estudo dos EUA, sem mudança. O exercício de 2017 fica fora. Os de 2025 em diante continuam fechados. c) Lista: em cada exercício, os 10% com a maior nota; no empate, a maior alavancagem e depois o menor CIK. Os 5% do topo saem só como descrição, para comparar com o US-EXP-005 e o US-EXP-006. d) Duas condições, com o mesmo limite inferior do US-EXP-005 e do US-EXP-006 versão 2: (1) a precisão menos a da ordenação pela alavancagem, pareada, com o limite inferior acima de zero; (2) a DR dentro dos decis de alavancagem, com o limite inferior acima de zero. Só com as duas a leitura é “acrescenta”. Em qualquer outro caso, é “não acrescenta”. e) Só como descrição: quantos um sorteio acertaria; o R2a, a C1 e o v1 com o mesmo orçamento; o índice sem o ingrediente dos fornecedores, para ver se ele é só o R2a com outro nome; a DR dentro dos decis de ROA e de crescimento das vendas; e a cobertura de cada ingrediente. f) Escreva na ficha o que enfraquece a medida: o R2a, o TATA e o DSRI já foram medidos nesses exercícios, e o índice tem ingredientes parecidos. Por isso o resultado é exploratório, e só os exercícios de 2025 em diante podem confirmar. g) Antes de rodar: a simulação da chance de cada leitura, com as taxas já publicadas e sem ler o desfecho por empresa; o código enviado e testado só com dados inventados; a ficha enviada. Roda uma vez. h) Depois: se a leitura for “acrescenta”, escreva uma proposta curta de como o índice entraria no rascunho da confirmação, sem mudar o rascunho. Eu decido até 26/02/2027. Se não for, ele não entra. Nos dois casos, nada muda no Brasil, no README, no site nem na API.”

> **Emenda de texto de 26/12/2026, decidida por Roberto depois do resultado.** Item 1c da segunda mensagem de Roberto da noite de 26/12/2026. No item “Roda uma vez, e o que vem depois”, a ficha diz que o código foi testado só com dados inventados. Antes dela, os dados de verdade também passaram por ele, sem o desfecho, duas vezes: num ensaio, que calculou os ingredientes, as notas e as listas para ver se as contas corriam, e na simulação, que a ficha já conta. O desfecho só foi lido na execução. Nenhum número muda, e a frase original fica na ficha.

- **Classificação:** exploratório
- **Usa o desfecho:** sim
- **Exercícios:** de 2018 a 2024
- **Universo:** As 16.894 empresa-anos avaliadas pelo v1 nos exercícios de 2018 a 2024, de 3.924 companhias, com 309 positivas, como no US-EXP-005 e no US-EXP-006. O desfecho é o do estudo dos EUA, sem mudança. O exercício de 2017 é o intervalo entre o aprendizado (2011 a 2016) e a medida, e fica fora. Os de 2025 em diante continuam fechados.

## Objetivo

Medir, uma vez só, se o índice de pesos iguais acha melhor que o endividamento as empresa-anos dos EUA em que a companhia depois avisa que um balanço publicado não vale mais (o desfecho do estudo dos EUA: o 8-K com o item 4.02 nos 12 meses depois do corte). O índice é o que o BR-EXP-008 congelou, com as constantes dos EUA que já estão no arquivo. Nada é reajustado. O desenho é de Roberto, de 26/12/2026.

## Hipótese

Hipótese do agente, escrita depois da simulação e antes de rodar: o mais provável é “não acrescenta”. (1) O R2a, que é quase o ingrediente dos fornecedores, já ficou no meio do caminho nestes exercícios: nos 5% do topo, a DR dentro dos decis teve o limite inferior em +1,18 p.p., mas a diferença para a alavancagem, em -0,24 p.p. (US-EXP-006 v2). Com a C1 aconteceu o mesmo. A condição difícil é a primeira. (2) O ingrediente dos juros é maior que zero em só 4.486 das 16.723 empresa-anos com nota. (3) Pela simulação, mesmo que quem está na lista tivesse o dobro da taxa dos outros, “acrescenta” sairia em 5,3% das vezes.

## Linhas de base

- A que decide: a alavancagem (passivo total ÷ ativo total), pela função congelada `secundaria.ordem_da_regra_boba`, com uma lista do mesmo tamanho em cada exercício.
- Só como descrição: o R2a, a C1 e o v1, com o mesmo tamanho de lista em cada exercício, cada um na ordem em que o US-EXP-006 v2 o mediu.
- Só como descrição: o índice sem a parcela dos fornecedores, para ver se ele é só o R2a com outro nome.
- Só como descrição: um sorteio do mesmo tamanho. Os acertos esperados são a soma, nos sete exercícios, do tamanho da lista vezes a taxa do desfecho (conta exata, sem semente).

## Métricas

- Condição 1: a precisão da lista do índice menos a da lista da alavancagem. É pareada: as duas são medidas nas mesmas companhias sorteadas.
- Condição 2: a DR da lista do índice dentro dos decis de alavancagem. Em cada decil, é a taxa do desfecho de quem está na lista menos a de quem não está; os decis entram pelo tamanho.
- Só como descrição: os acertos, a precisão e quantas vezes a taxa de base de cada ordenação; a DR da lista do índice dentro dos decis de ROA e de crescimento das vendas; os 5% do topo do período inteiro, com a medida do US-EXP-005 e do US-EXP-006 v2; e a cobertura de cada ingrediente.

## Parâmetros e sementes

- **Semente:** 20270430
- **Reamostragens:** 10000
- A lista: ⌈10% × n⌉ em cada exercício, 1.692 empresa-anos no total. Os 5% do topo do período: ⌈5% × 16.894⌉ = 845.
- O limite inferior: o percentil 5 do bootstrap por companhia (a função congelada `secundaria.bootstrap_por_companhia`), isto é, unilateral de 95%, com 10.000 reamostragens e a semente 20270430, como no US-EXP-005 e no US-EXP-006 v2.
- Os decis: 10, dentro de cada exercício, por `us_exp_005.decis`. A empresa-ano sem o valor fica fora deles e é contada.

## Decisões escritas antes de rodar

- **O índice:** O arquivo `docs/laboratorio/brasil/congelados/indice_de_pesos_aprendidos.json`, SHA-256 a694fe23d59992eccf60a9609409854fe02b36772e4a2f23d51bed42f8e5598c, na versão de pesos iguais. São seis quantias que destoam do resto do balanço, sobre o ativo médio, nunca abaixo de zero: juros, fornecedores, recebíveis, estoques, resto do lucro e caixa que não rende. Cada uma para no percentil 99 e é dividida pelo desvio-padrão, os dois de 2011 a 2016 nos EUA e já no arquivo. A nota é a soma. O caixa que não rende conta zero nos EUA. As contas são as do aprendizado (`para_o_br_exp_008.calcula`), sem mudar nenhuma linha.
- **Quando falta uma conta:** Como no BR-EXP-008: o ingrediente conta zero, e a empresa-ano continua na medida. Sem lucro líquido, caixa das operações ou ativo, não há nota: a empresa-ano conta no exercício, mas nunca entra na lista do índice.
- **A lista:** Em cada exercício, os 10% com a maior nota. No empate, a maior alavancagem e depois o menor CIK.
- **As duas condições e a leitura:** (1) A precisão da lista do índice menos a da alavancagem, com o limite inferior acima de zero. (2) A DR da lista dentro dos decis de alavancagem, com o limite inferior acima de zero. Só com as duas a leitura é “acrescenta”. Em qualquer outro caso, é “não acrescenta”. Nenhum outro número muda a leitura.
- **O que o desenho não dizia:** Escolhas do agente, escritas antes de rodar; nenhuma muda o que Roberto fixou. (a) Os 10% são arredondados para cima, como nas outras fichas. (b) Na precisão, as duas listas são refeitas em cada reamostragem, exercício por exercício; na DR, a lista e os decis ficam fixos. É o que o US-EXP-005 e o US-EXP-006 v2 fizeram com os 5% do topo. (c) As outras ordenações usam o desempate que tinham no US-EXP-006 v2. (d) Os 5% do topo são os do período inteiro, como naquelas fichas. Só o índice é medido de novo: o R2a, a C1, o v1 e a alavancagem entram com os números já publicados. (e) “Sem os fornecedores” tira só a parcela deles da soma: os estoques e o resto do lucro continuam como no arquivo congelado, que desconta os fornecedores nas contas deles. (f) O ROA e o crescimento das vendas são os do US-EXP-009.
- **As conferências antes de medir:** O SHA-256 do índice; o universo e as DR registradas do estudo; as empresa-anos, as positivas e as que têm o R2a em cada exercício; e os 5% do topo do R2a, da C1, do v1 e da alavancagem, refeitos aqui, iguais aos do US-EXP-006 v2 também nos limites inferiores. Se uma falhar, nada é medido e vai a Roberto.
- **A simulação, feita antes desta ficha:** `docs/laboratorio/simulacoes/US-EXP-011-v1.json`, feita pelo código do commit `dc83108c7d18`. As notas, as listas e os decis são de verdade; o desfecho é sorteado, pelas taxas já publicadas de cada exercício e de cada decil de alavancagem. A coluna do desfecho não é lida. Em cada caso, são 2.000 desfechos sorteados e 1.000 reamostragens. A leitura “acrescenta” sairia em 0,0% das vezes se quem está na lista tivesse a mesma taxa dos outros, em 5,3% com o dobro e em 59,3% com o triplo. Se o desfecho se repetir nas mesmas companhias tanto quanto o histórico de 4.02 permite (1,81 vez a taxa média), são 0,0%, 6,3% e 58,5%. A condição difícil é a primeira: com o dobro da taxa e sem repetição, a segunda é cumprida em 98,9% das vezes, e a primeira, em 5,3%.
- **Roda uma vez, e o que vem depois:** O código foi enviado e testado só com dados inventados antes desta ficha. Se a leitura for “acrescenta”, uma proposta curta diz como o índice entraria no rascunho da confirmação, sem mudar o rascunho, e Roberto decide até 26/02/2027. Se não for, ele não entra. Nos dois casos, nada muda no Brasil, no README, no site nem na API.
- **A saída:** Só agregados, com a máscara: de 1 a 4 aparece como “menos de 5”, também quando o número sairia por diferença. Nenhum acerto por exercício e nenhuma lista de companhias, nem no log. A tabela por empresa-ano, sem o desfecho, fica fora do Git e vai no mesmo dia para o repositório privado.

## Entradas

| Entrada | SHA-256 registrado |
| --- | --- |
| `fsds` | `6f8cc3e704d4b53d08a37591ea7721d3b527d3bc8ac730559590b46086072f0c` |
| `tabela_eua` | `01b036563b7994fb95bd3c01aded0a97db1b5eb032e5031274665795e333bc64` |

## Ambiente

- Python `3.13`
- `requirements-lock.txt`: `86cae631e337d1bf1e9388acbc87e93db22098ccb267e58c489938a29e39b148`

## O que o resultado não pode dizer

- O que enfraquece a medida: o R2a, o TATA e o DSRI já foram medidos nestes exercícios, e o índice tem ingredientes parecidos. Por isso o resultado é exploratório, e só os exercícios de 2025 em diante podem confirmar.
- Nos EUA, os juros contam zero por falta de conta em 11.720 das 16.723 empresa-anos com nota, e o caixa que não rende conta zero em todas. Na prática, para a maioria das companhias, o índice tem no máximo quatro ingredientes.
- Não acrescentar não prova que a ligação não existe. A simulação diz com que frequência este teste acharia uma ligação de cada tamanho.
- A DR descreve associação, não causa. O desfecho é a companhia avisar que um balanço publicado não vale mais; a falta dele não prova que não houve problema. Um alerta não é acusação. Nada disto vale para o Brasil.
