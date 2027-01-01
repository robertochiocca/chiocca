# O esqueleto de um artigo sobre o Chiocca

> **Só tópicos.** Não é o texto final: esse Roberto escreve depois, com as próprias palavras. O agente escreveu estes tópicos em 31/12/2026, a pedido de Roberto (mensagem de 29/12/2026); o link das tabelas da amostra entrou em 01/01/2027. Nada foi calculado de novo: cada número está no arquivo do link que vem com ele. O que é do laboratório é **exploratório, não registrado**. Este documento fica fora do README, do site e da API. Nenhuma companhia é citada. Um alerta não prova irregularidade. Em inglês: [article outline](en/article-outline.md).

## 1. A pergunta

- **A pergunta:** sinais simples, tirados de balanços públicos, apontam antes quem vai corrigir os números? No Brasil e nos EUA.
- **“Antes”:** só com o que era público na data de corte, o último dia do quarto mês depois do fim do exercício. No Brasil, para quase todas, é 30 de abril ([pré-registro do estudo 1](pre-registro.md)). Os EUA usam a mesma regra ([pré-registro dos EUA](pre-registro-eua.md)).
- **“Corrigir” não é a mesma coisa em todos os testes,** e o artigo precisa dizer isso cedo:
  - nos EUA, a companhia avisa, num 8-K com o item 4.02, que um balanço publicado não vale mais, nos 12 meses depois do corte ([pré-registro dos EUA](pre-registro-eua.md));
  - no estudo 1 do Brasil, há um caso público: uma condenação da CVM ou uma irregularidade admitida pela companhia ([pré-registro do estudo 1](pre-registro.md));
  - no laboratório do Brasil, a demonstração seguinte mostra o número menor, ou o documento é entregue de novo ([laboratório do Brasil](laboratorio-brasil.md)).
- **As duas réguas:** um sorteio com uma lista do mesmo tamanho e a **regra boba**, que só olha a dívida e marca as 10% mais endividadas ([resultados do estudo 1](resultados.md)).
- **O que a pergunta não é:** não prova irregularidade, não acusa ninguém e não serve para recomendar investimento.

## 2. Os dados

- **Brasil:** as demonstrações anuais (DFP) da CVM, de 2010 a 2023. São 6.938 empresa-anos de não financeiras e 517 de financeiras, de 987 companhias ([resultados do estudo 1](resultados.md)).
- **Os casos públicos do Brasil:** 42, e só 13 podiam ser acertados com esses dados ([resultados do estudo 1](resultados.md)).
- **EUA:** os relatórios anuais (10-K), de 2011 a 2024. São 34.984 empresa-anos de 5.959 companhias, com 676 seguidos do aviso ([resultado dos EUA](eua-resultado.md)).
- **Quem entra e quem fica de fora,** por exercício e por setor, o tamanho, a dívida e as contas que faltam: [as tabelas da amostra](artigo-amostra.md).
- **A versão usada é a que era pública na data de corte,** e não a última ([base do Brasil](base.md); [pré-registro dos EUA](pre-registro-eua.md)).
- **O que ainda não foi usado:**
  - no Brasil, as demonstrações de 2024 em diante: só os programas das listas lacradas do estudo 2 abriram as de 2024 e de 2025 ([rascunho dos dois braços](pre-registro-dois-bracos-rascunho.md));
  - nos EUA, os exercícios de 2025 em diante ([rascunho da confirmação](pre-registro-confirmacao-eua-rascunho.md));
  - na Europa, tudo ([reserva da Europa](europa-reserva.md)).

## 3. O método

- **O registro vem antes.** Os textos dos estudos foram escritos e registrados antes de calcular qualquer sinal, e cada mudança é uma emenda com data. No estudo 1, a emenda 11 veio depois do resultado: ela corrige a conta dos alarmes por acerto e não muda sinal, corte nem caso ([resultados do estudo 1](resultados.md)).
- **O motor v1** dá alerta quando um de três sinais dispara: o M-score acima de -1,78, o salto do prazo de pagamento a fornecedores entre os 10% maiores do ano, ou o juro implícito acima do CDI mais 10 p.p. As financeiras têm um sinal só, o peso dos ganhos não recorrentes ([resultados do estudo 1](resultados.md)).
- **O motor v2** completa a depreciação que falta, junta o desvio de Benford e dá alerta às 10% com a maior nota do ano e do grupo ([pré-registro do v2](pre-registro-motor-v2.md)).
- **O índice de pesos iguais,** do laboratório, soma seis sinais com o mesmo peso: as contas a receber, os estoques e os fornecedores que crescem mais que a receita ou o custo, o lucro que não virou caixa, o caixa que não rende e os juros acima do CDI ([BR-EXP-008](laboratorio/brasil/relatorios/BR-EXP-008-v1.md)).
- **Nos EUA, as regras foram as congeladas no Brasil.** As únicas adaptações foram o mapa das contas e a taxa de juros de referência; a regra da data de corte é a mesma ([pré-registro dos EUA](pre-registro-eua.md)).
- **O critério dos EUA:** há ligação se a taxa de quem está em alerta menos a dos outros fica acima de zero até no limite inferior do intervalo unilateral de 95%, com 10.000 sorteios das companhias ([pré-registro dos EUA](pre-registro-eua.md)). A conta rodou uma vez só, em 29/11/2026 ([resultado dos EUA](eua-resultado.md)).
- **O laboratório:** uma ficha aprovada por Roberto antes de rodar; quando há escolha, os anos dela separados dos anos da medida; e a medida feita uma vez só ([laboratório do Brasil](laboratorio-brasil.md); [laboratório dos EUA](laboratorio-eua.md)).

## 4. Os resultados

### Como ler o quadro

- **Uma linha é uma pergunta feita aos dados e respondida,** também quando a resposta foi não. A conta de um sinal, de um ano ou de um setor, trazida só como descrição, não vira linha.
- **“Passou?”** compara o resultado com o que estava escrito antes da conta. **“Sem critério”:** nada dizia antes o que seria passar, ou o próprio texto dizia que a conta era só descrição. **“Não se aplica”:** a conta não olha o que aconteceu depois.
- **“O sorteio”** é o que uma escolha ao acaso acertaria. Quando o resultado é uma taxa, é a taxa de todas as companhias da amostra. “Não calculado”: ninguém fez essa conta. “Não se aplica”: duas regras são comparadas entre si, ou nada do que veio depois é olhado.
- **O número entre parênteses.** Depois de uma diferença ou de um “vez”, é o limite inferior: acima de zero (ou de uma vez), a diferença é maior do que a sorte costuma explicar. Com o sinal de %, é a taxa de acertos.
- **O “z”** (linhas 17 e 19 a 21) mede se a ligação continua entre companhias com dívida parecida: é a diferença dividida pelo erro dela.
- **Três condições juntas** (linhas 18 a 21): o z chegar ao pedido, acertar mais que a regra boba e acertar mais que a lista de quem já tinha corrigido (ou tido o problema) antes, as duas vantagens acima de zero até no limite inferior. Cumprir só uma ou duas não é passar ([BR-EXP-003](laboratorio/brasil/BR-EXP-003-v2.md); [BR-EXP-006](laboratorio/brasil/BR-EXP-006-v2.md); [BR-EXP-007](laboratorio/brasil/BR-EXP-007-v2.md)).
- **“Alarmes por acerto”:** quantas companhias em alerta sem caso público para cada caso acertado.
- **Os apelidos:** a R2a são os fornecedores que crescem mais que o custo ([US-EXP-006](laboratorio/experimentos/US-EXP-006-v2.md)). A C1 é a posição mais alta entre três sinais: o lucro que não virou caixa, as contas a receber e o prazo dos fornecedores ([BR-EXP-003](laboratorio/brasil/BR-EXP-003-v2.md)).

### O quadro

| nº | O que foi testado | Onde | Anos | Tipo | Passou? | Resultado | O sorteio |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | O v1 acerta os casos públicos? | Brasil, [estudo 1](pre-registro.md) | 2010 a 2023 | registrado, principal | sem critério | [7 de 13 casos](resultados.md); 108,3 alarmes por acerto | [7,37 casos](analises-pos-estudo-1.md); 69,3% de chance de acertar 7 ou mais |
| 2 | A regra boba acerta os mesmos casos? | Brasil, [estudo 1](pre-registro.md) | 2010 a 2023 | registrado, principal | sem critério | [6 de 13 casos](resultados.md); 26,8 alarmes por acerto | [1,42 caso](analises-pos-estudo-1.md); 0,1% de chance de acertar 6 ou mais |
| 3 | Quem o v1 põe em alerta corrige mais? | EUA, [estudo dos EUA](pre-registro-eua.md) | 2011 a 2024 | registrado, principal | passou | [3,27% contra 1,72%](eua-resultado.md): 1,90 vez (1,63), ou +1,55 p.p. (+1,11) | [1,93%](eua-resultado.md) |
| 4 | E quem o v2 põe em alerta? | EUA, [estudo dos EUA](pre-registro-eua.md) | 2011 a 2024 | registrado, principal | passou | [2,56% contra 1,85%](eua-resultado.md): 1,38 vez (1,15), ou +0,71 p.p. (+0,28) | [1,93%](eua-resultado.md) |
| 5 | E quem a regra boba marca? | EUA, [estudo dos EUA](pre-registro-eua.md) | 2011 a 2024 | registrado, principal | passou | [3,29% contra 1,81%](eua-resultado.md): 1,82 vez (1,50), ou +1,48 p.p. (+0,92) | [1,93%](eua-resultado.md) |
| 6 | O v1 separa melhor que a regra boba? | EUA, [estudo dos EUA](pre-registro-eua.md) | 2011 a 2024 | registrado, principal | não passou | [+0,07 p.p. (-0,57)](eua-resultado.md) | não se aplica |
| 7 | O v2 separa melhor que a regra boba? | EUA, [estudo dos EUA](pre-registro-eua.md) | 2011 a 2024 | registrado, principal | não passou | [-0,78 p.p. (-1,41)](eua-resultado.md) | não se aplica |
| 8 | O v2 separa melhor que o v1? | EUA, [estudo dos EUA](pre-registro-eua.md) | 2011 a 2024 | registrado, principal | não passou | [-0,85 p.p. (-1,27)](eua-resultado.md) | não se aplica |
| 9 | O v1 já dava alerta na última DFP antes de o caso ser público? | Brasil, [estudo 1](pre-registro.md) | 2010 a 2023 | registrado, secundário | sem critério | [10 de 16 casos](resultados.md); a regra boba, 6 | não calculado |
| 10 | O v1 acerta os casos deixados fora da conta principal, com data pública antes do julgamento? | Brasil, [estudo 1](pre-registro.md) | 2010 a 2023 | registrado, secundário | sem critério | [2 de 4 casos](resultados.md); a regra boba, 0 | não calculado |
| 11 | E os que só têm a data do julgamento? O próprio texto chama esta conta de teto otimista | Brasil, [estudo 1](pre-registro.md) | 2010 a 2023 | registrado, secundário | sem critério | [7 de 13 casos](resultados.md); a regra boba, 5 | não calculado |
| 12 | O v1 com um valor neutro nas contas que faltam | Brasil, [estudo 1](pre-registro.md) | 2010 a 2023 | registrado, secundário | sem critério | [8 de 13 casos](resultados.md); 98,6 alarmes por acerto | não calculado |
| 13 | O v1 com as DFPs que só existem em versão entregue depois do corte | Brasil, [estudo 1](pre-registro.md) | 2010 a 2023 | registrado, secundário | sem critério | [7 de 13 casos](resultados.md), com 108,7 alarmes por acerto; a regra boba, 6, com 27,5 | não calculado |
| 14 | O v2 nos mesmos anos em que foi feito. O próprio texto diz que não é teste | Brasil, [registro do v2](pre-registro-motor-v2.md) | 2010 a 2023 | registrado, secundário | sem critério | [3 de 13 casos](motor-v2-dentro-da-amostra.md); 121 alarmes por acerto | não calculado |
| 15 | As 5% mais altas na ordem de cada regra corrigem mais? | EUA, [estudo dos EUA](pre-registro-eua.md) | 2011 a 2024 | registrado, secundário | sem critério | [v1 3,14%, v2 3,03%, regra boba 3,31%](eua-resultado.md) | [1,93%](eua-resultado.md) |
| 16 | Os casos punidos pela SEC estavam em alerta? | EUA, [estudo dos EUA](pre-registro-eua.md) | 2009 a 2014 | registrado, secundário | sem critério | [de 25 casos com dados](eua-resultado.md), v1 3, v2 2, regra boba 0 | não calculado |
| 17 | Entre companhias com dívida parecida, quem o v1 põe em alerta corrige mais o ano para menos? | Brasil, [BR-EXP-002](laboratorio/brasil/BR-EXP-002-v1.md) | 2010 a 2022 | exploratório | não passou | [33 em 1.000, contra 27](laboratorio/brasil/relatorios/BR-EXP-002-v1.md): +0,58 p.p., com z de 1,32, e o pedido era 1,645 | [169 em 5.623](laboratorio/brasil/relatorios/BR-EXP-002-v1.md) |
| 18 | A R2a, a melhor de três listas, acha as correções do ano para menos? | Brasil, [BR-EXP-003](laboratorio/brasil/BR-EXP-003-v2.md) | escolha em 2010 a 2016, medida em 2018 a 2022 | exploratório | não passou | [menos de 5 das 53](laboratorio/brasil/relatorios/BR-EXP-003-v2.md), em 243 alertas; a regra boba, 7, em 245 | [5,2](laboratorio/brasil/relatorios/BR-EXP-003-v2.md) |
| 19 | A demora para entregar a DFP, a melhor de três condutas, acha as correções de trimestre para menos? | Brasil, [BR-EXP-006](laboratorio/brasil/BR-EXP-006-v2.md) | escolha em 2011 a 2016, medida em 2018 a 2022 | exploratório | não passou | [13 das 71, em 195 alertas (6,67%)](laboratorio/brasil/relatorios/BR-EXP-006-v2.md): [+3,64 p.p. (+0,14)](laboratorio/brasil/resultados/BR-EXP-006-v2.md) sobre a regra boba; z de 1,36, e o pedido era 1,96 | [6,0 (3,07%)](laboratorio/brasil/relatorios/BR-EXP-006-v2.md) |
| 20 | O índice de pesos iguais acha as mesmas correções? | Brasil, [BR-EXP-006](laboratorio/brasil/BR-EXP-006-v2.md) | feito em 2010 a 2016, medida em 2018 a 2022 | exploratório | não passou | [11 das 71, em 214 alertas (5,14%)](laboratorio/brasil/relatorios/BR-EXP-006-v2.md): [+2,11 p.p. (-0,85)](laboratorio/brasil/resultados/BR-EXP-006-v2.md) sobre a regra boba; z de 0,80, e o pedido era 1,96 | [6,6 (3,07%)](laboratorio/brasil/relatorios/BR-EXP-006-v2.md) |
| 21 | A dívida que some no fim do ano, a melhor de três listas, acha os problemas no documento (DFP entregue de novo, atraso ou aviso)? | Brasil, [BR-EXP-007](laboratorio/brasil/BR-EXP-007-v2.md) | escolha em 2012 a 2016, medida em 2018 a 2022 | exploratório | não passou | [19 dos 128, em 222 alertas (8,56%)](laboratorio/brasil/relatorios/BR-EXP-007-v2.md): [+2,98 p.p. (-0,65)](laboratorio/brasil/resultados/BR-EXP-007-v2.md) sobre a regra boba; z de 1,85, e o pedido era 1,645 | [12,1 (5,44%)](laboratorio/brasil/relatorios/BR-EXP-007-v2.md) |
| 22 | A porta do índice: a melhor de duas versões acha mais que o sorteio e que a regra boba? A própria ficha diz que não é um teste | Brasil, [BR-EXP-008](laboratorio/brasil/BR-EXP-008-v1.md); os pesos também foram aprendidos nos EUA | 2010 a 2016 | exploratório | passou | [pesos iguais, 24 das 139, em 295 alertas (8,14%)](laboratorio/brasil/relatorios/BR-EXP-008-v1.md); pesos aprendidos, 20, em 296; regra boba, 14, em 294 | [13,9 (4,72%)](laboratorio/brasil/relatorios/BR-EXP-008-v1.md) |
| 23 | A porta da versão 2 do índice: a melhor de quatro mudanças acha mais que a versão 1 nos dois países? | Brasil e EUA, [BR-EXP-009](laboratorio/brasil/BR-EXP-009-v1.md) | 2010 a 2016 no Brasil, 2011 a 2016 nos EUA | exploratório | não passou | [Brasil, 24 das 139, igual à versão anterior; EUA, 72, em 1.566 alertas, contra 68](laboratorio/brasil/relatorios/BR-EXP-009-v1.md) | [Brasil, 13,9; EUA, 32,7](laboratorio/brasil/resultados/BR-EXP-009-v1.md) |
| 24 | A ligação do v1 e a do v2 continuam entre companhias com dívida parecida? | EUA, [US-EXP-005](laboratorio/experimentos/US-EXP-005-v1.md) | 2011 a 2024 | exploratório | sem critério | [v1, +1,45 p.p. (+0,98), contra +1,55 sem separar por dívida; v2, +0,52 p.p. (+0,08)](laboratorio/relatorios/US-EXP-005-v1.md) | [1,93%](eua-resultado.md) |
| 25 | A C1, escolhida entre sete ordens, acerta mais que a ordem da dívida? | EUA, [US-EXP-005](laboratorio/experimentos/US-EXP-005-v1.md) | escolha em 2011 a 2016, medida em 2018 a 2024 | exploratório | não passou | [4,02% contra 3,31%](laboratorio/relatorios/US-EXP-005-v1.md): +0,71 p.p. (-0,71) | [1,83%](laboratorio/relatorios/US-EXP-005-v1.md) |
| 26 | Seis partes do rastro do dinheiro têm ligação com a correção, entre companhias com dívida parecida? | EUA, [US-EXP-006](laboratorio/experimentos/US-EXP-006-v2.md) | 2011 a 2024 | exploratório | sem critério | [quatro das seis ficam acima de zero no limite inferior; a maior é a R2a, +1,65 p.p. (+1,03)](laboratorio/relatorios/US-EXP-006-v2.md) | [1,93%](eua-resultado.md) |
| 27 | A R2a, escolhida entre as seis partes, acerta mais que a ordem da dívida? | EUA, [US-EXP-006](laboratorio/experimentos/US-EXP-006-v2.md) | escolha em 2011 a 2016, medida em 2018 a 2024 | exploratório | não passou | [4,26% contra 3,31%](laboratorio/relatorios/US-EXP-006-v2.md): +0,95 p.p. (-0,24) | [1,83%](laboratorio/relatorios/US-EXP-005-v1.md) |
| 28 | Um modelo que aprende sozinho com os números brutos acerta mais que a ordem da dívida? | EUA, [US-EXP-007](laboratorio/experimentos/US-EXP-007-v1.md) | aprende em 2011 a 2016, medida em 2018 a 2024 | exploratório | não passou | [3,20% contra 3,31%](laboratorio/relatorios/US-EXP-007-v1.md): -0,12 p.p. (-1,30) | [1,83%](laboratorio/relatorios/US-EXP-005-v1.md) |
| 29 | O M-score calculado em mais companhias tem ligação com a correção, entre companhias com dívida parecida? | EUA, [US-EXP-008](laboratorio/experimentos/US-EXP-008-v1.md) | 2011 a 2024 | exploratório | sem critério | [como estava, +0,68 p.p. (-0,44); as quatro variantes, de +1,89 a +2,09 p.p., todas acima de zero no limite inferior](laboratorio/relatorios/US-EXP-008-v1.md) | [1,93%](eua-resultado.md) |
| 30 | A melhor dessas variantes do M-score (a melhor de quatro) acerta mais que a ordem da dívida? | EUA, [US-EXP-008](laboratorio/experimentos/US-EXP-008-v1.md) | escolha em 2011 a 2016, medida em 2018 a 2024 | exploratório | não passou | [3,55% contra 3,31%](laboratorio/relatorios/US-EXP-008-v1.md): +0,24 p.p. (-1,31) | [1,83%](laboratorio/relatorios/US-EXP-005-v1.md) |
| 31 | A ligação da R2a e a da C1 continuam entre companhias com lucro ou crescimento parecidos? A própria ficha diz que é descrição | EUA, [US-EXP-009](laboratorio/experimentos/US-EXP-009-v1.md) | 2011 a 2024 | exploratório | sem critério | [R2a, +1,25 p.p. (lucro) e +1,24 (crescimento); C1, coeficientes de +0,5635 e +0,4596; os quatro intervalos ficam acima de zero](laboratorio/relatorios/US-EXP-009-v1.md) | [1,94%](laboratorio/relatorios/US-EXP-009-v1.md) |
| 32 | O índice de pesos iguais, sem nenhum ajuste, acerta mais que a ordem da dívida? | EUA, [US-EXP-011](laboratorio/experimentos/US-EXP-011-v1.md) | 2018 a 2024 | exploratório | não passou | [68 das 309, em 1.692 alertas (4,02%), contra 56 (3,31%)](laboratorio/relatorios/US-EXP-011-v1.md): +0,71 p.p. (-0,18) | [30,9](laboratorio/relatorios/US-EXP-011-v1.md) |
| 33 | O v1 reage a uma manipulação inventada por nós? | Brasil, [BR-EXP-001](laboratorio/brasil/BR-EXP-001-v1.md) | 2010 a 2023 | exploratório | não se aplica | [despesa omitida: +0,63 p.p. com 1% do ativo e +6,94 com 10%; receita fictícia: +3,81 e +28,80](laboratorio/brasil/relatorios/BR-EXP-001-v1.md) | não se aplica |
| 34 | Os sinais reagem a uma dívida escondida e a um atraso a fornecedor, inventados por nós? | Brasil, [BR-EXP-004](laboratorio/brasil/BR-EXP-004-v1.md) | 2010 a 2023 | exploratório | não se aplica | [dos que não disparavam: com 40% da dívida escondida por um ano, o juro implícito dispara em 24%; o M-score, no melhor caso, em 4%; com 30 dias de atraso, o prazo dos fornecedores, em 47%](laboratorio/brasil/relatorios/BR-EXP-004-v1.md) | não se aplica |
| 35 | Em quantos empresa-anos dá para calcular o M-score? | EUA, [EUA-03](laboratorio/experimentos/EUA-03-v1.md) | 2011 a 2024 | exploratório | não se aplica | [8.406 de 50.255](laboratorio/relatorios/EUA-03-v1.md) | não se aplica |
| 36 | Em quantos dá para calcular cada parte do rastro do dinheiro? | EUA, [US-EXP-006](laboratorio/experimentos/US-EXP-006-v1.md) | 2011 a 2024 | exploratório | não se aplica | [de 46,86% a 81,08%, conforme a parte](laboratorio/relatorios/US-EXP-006-v1.md) | não se aplica |
| 37 | O v1 reage a uma manipulação inventada por nós, nos EUA? | EUA, [US-EXP-010](laboratorio/experimentos/US-EXP-010-v1.md) | 2011 a 2024 | exploratório | não se aplica | [despesa omitida: -0,07 p.p. com 1% do ativo e +1,83 com 10%; receita fictícia: +0,62 e +16,62](laboratorio/relatorios/US-EXP-010-v1.md) | não se aplica |

### Quantos foram

**Foram 37 testes ao todo:** 16 de estudos registrados (8 perguntas principais e 8 secundárias ou descritivas) e 21 do laboratório, todos exploratórios.

**32 olham o que aconteceu depois com a companhia, e 5 não.** Dos 32, 18 tinham escrito antes o que seria passar: 4 passaram e 14 não. Os outros 14 não tinham, ou eram só descrição.

- **O que passou:** as três ligações do estudo dos EUA (linhas 3, 4 e 5) e a porta do índice (linha 22), que não é um teste.
- **O estudo 1 não tem “passou”:** o pré-registro não disse o que seria vencer, e o resultado foi mostrado lado a lado, sem declarar vencedor ([resultados do estudo 1](resultados.md)).
- **Fora desta conta,** porque não perguntam se um sinal funciona: as duas medidas do leitor de relatórios, as previsões escritas antes, as simulações de força, as descrições feitas depois dos resultados, os ensaios e as conferências dos programas. A ficha BR-EXP-005 foi engavetada e nunca rodou ([laboratório do Brasil](laboratorio-brasil.md)).

### O mais forte

- **A ligação dos EUA.** As regras foram congeladas no Brasil, e o texto foi registrado antes de qualquer sinal americano. A taxa de correção de quem o v1 pôs em alerta foi 1,90 vez a dos outros, com limite inferior de 1,63 ([resultado dos EUA](eua-resultado.md)).
- **Ela não é só dívida.** Entre companhias com dívida parecida, a diferença do v1 continua: +1,45 p.p., com limite inferior de +0,98 ([US-EXP-005](laboratorio/relatorios/US-EXP-005-v1.md)). É exploratório, em anos já vistos.
- **O caminho inteiro está aberto:** as regras antes, cada emenda com data, os testes que falharam e os números de cada um ([laboratório do Brasil](laboratorio-brasil.md); [laboratório dos EUA](laboratorio-eua.md)).

### O mais fraco, e o que não passou

- **A regra boba faz quase o mesmo.** Nos EUA, ela separa 1,82 vez, contra 1,90 do v1. A diferença entre as duas, +0,07 p.p., cabe na sorte: o limite inferior é -0,57 ([resultado dos EUA](eua-resultado.md)).
- **Nenhuma das 11 linhas que pediam bater a regra boba por mais do que a sorte explica cumpriu tudo** (6, 7, 18 a 21, 25, 27, 28, 30 e 32). A demora para entregar (linha 19) foi a única que ficou acima da regra boba até no limite inferior, mas ela falhou entre companhias com dívida parecida ([BR-EXP-006](laboratorio/brasil/relatorios/BR-EXP-006-v2.md)).
- **No Brasil, o motor não bateu o sorteio.** Ele acertou 7 de 13 casos, e o acaso daria 7,37 em média. A regra boba acertou 6, e o acaso daria 1,42 ([análises depois do estudo 1](analises-pos-estudo-1.md)).
- **No Brasil, nenhum sinal passou num teste.** As cinco linhas medidas até 2022 falharam (linhas 17 a 21), e a versão 2 do índice parou na porta (linha 23) ([laboratório do Brasil](laboratorio-brasil.md)).
- **O v2 não melhorou o v1:** -0,85 p.p., com limite inferior de -1,27 ([resultado dos EUA](eua-resultado.md)).
- **Dos 25 casos punidos pela SEC com dados,** o v1 pôs em alerta 3, o v2, 2, e a regra boba, nenhum ([resultado dos EUA](eua-resultado.md)).

## 5. Os limites

- **Corrigir não prova irregularidade,** e quem errou e nunca corrigiu conta como alarme falso ([BR-EXP-003](laboratorio/brasil/relatorios/BR-EXP-003-v2.md)).
- **O aviso dos EUA não diz qual balanço deixou de valer,** e as correções feitas sem o aviso ficam de fora ([pré-registro dos EUA](pre-registro-eua.md)).
- **As correções não são as mesmas nos dois países:** um número de um não vale para o outro.
- **No Brasil, parte do setor financeiro entra como não financeira; nos EUA, todo ele sai.** São companhias com o plano de contas comum, na maioria securitizadoras: 503 dos 6.710 empresa-anos de não financeiras avaliados. Dever faz parte do negócio delas, e a dívida quer dizer outra coisa. Em 2018 a 2022, de 266 lugares em cada lista, elas ocupam 13 na da regra boba, 42 na do índice e 61 na da demora ([rascunho dos dois braços](pre-registro-dois-bracos-rascunho.md)).
- **Poucos casos no Brasil:** 13 podiam ser acertados, e nenhum é de financeira ([resultados do estudo 1](resultados.md)).
- **O v1 põe em alerta metade das não financeiras do Brasil:** 49,9% dos empresa-anos de não financeiras avaliados ([resultados do estudo 1](resultados.md)).
- **Parte das correções vem de norma nova, e não de erro.** Das 40 correções do ano para menos de 2012, 23 têm só essa razão ([BR-EXP-003](laboratorio/brasil/relatorios/BR-EXP-003-v2.md)).
- **O M-score quase não aparece nos EUA:** dá para calcular em 16,7% dos empresa-anos, contra 77,7% no Brasil. A ligação americana mede sobretudo os outros dois sinais ([depois do resultado dos EUA](eua-depois-do-resultado.md)).
- **Tudo olha para trás.** Os anos de 2018 a 2022 no Brasil já foram usados, e não servem para outro teste ([laboratório do Brasil](laboratorio-brasil.md)).
- **São muitas contas, e nada corrige pelo conjunto delas.** Quem testa muito acaba achando algo por acaso. O corte mais duro do BR-EXP-006 vale só para as duas candidatas dele ([BR-EXP-006](laboratorio/brasil/relatorios/BR-EXP-006-v2.md)).
- **Os testes do Brasil têm pouca força.** No BR-EXP-003, um sinal com três vezes a chance das outras venceria em só 16,2% das vezes ([BR-EXP-003](laboratorio/brasil/relatorios/BR-EXP-003-v2.md)). Não passar não prova que a ligação não existe.

## 6. O que ainda falta provar

- **Que o v1 acha mais que a regra boba.** Nenhum teste mostrou isso até agora.
- **O estudo 2, no Brasil,** já tem as listas lacradas, dos exercícios de 2024 e 2025. A avaliação que decide (a secundária) sai a partir de 31/05/2027, e a dos casos públicos (a primária, só descritiva), depois de 01/01/2030. Mesmo que quem está em alerta corrija o dobro dos outros, a chance de as duas conclusões saírem juntas é de 24%, e de cerca de 2% se a regra boba tiver uma ligação igual ([estado do Chiocca](estado-do-chiocca-proposta.md)).
- **Os dois braços novos do Brasil,** a demora e o índice, com os exercícios de 2026 em diante. Ainda é rascunho, e nada foi registrado. As leituras são depois de 30/04/2030 e depois de 30/04/2032. Se a força for a mesma de 2018 a 2022, a chance de aparecer ligação na demora é de 64% na primeira e de 88% a 89% numa das duas, e a de vencer, no máximo 18%. No índice, a de aparecer ligação é de 42% a 45% numa das duas, e a de vencer, no máximo 3% ([rascunho dos dois braços](pre-registro-dois-bracos-rascunho.md)).
- **A confirmação dos EUA:** se a ligação do v1 entre companhias com dívida parecida continua nos exercícios de 2025 a 2029. Também é rascunho. As análises são depois de 30/04/2029 e depois de 30/04/2031 ([rascunho da confirmação](pre-registro-confirmacao-eua-rascunho.md)).
- **O motor v2:** o teste próprio dele espera a avaliação do estudo 2 ([rascunho do v2](pre-registro-motor-v2-2026-rascunho.md)).
- **A Europa:** nenhum teste, e os dados estão reservados ([reserva da Europa](europa-reserva.md)).

## 7. Os trabalhos parecidos, e em que o Chiocca é diferente

- Só entram trabalhos já citados no repositório e conferidos em 31/12/2026: o endereço, os dados da publicação e o resumo, quando havia um aberto. Os poucos números do quadro vêm desses resumos; os outros que os trabalhos trazem ficam nos documentos que já citam cada um, como as [referências](referencias.md).

| Trabalho | O que fez | Em que o Chiocca é diferente |
| --- | --- | --- |
| [Beneish (1999)](https://doi.org/10.2469/faj.v55.n5.2296), *Financial Analysts Journal* | Criou o M-score. O modelo aponta cerca de metade das companhias que manipularam, antes da descoberta | Usa a mesma fórmula, ao lado de outros sinais, e compara com a dívida e com um sorteio |
| [Beneish, Lee e Nichols (2013)](https://doi.org/10.2469/faj.v69.n2.1), *Financial Analysts Journal* | Mostra que as companhias com M-score alto rendem menos na bolsa | Não olha o preço da ação e não recomenda investimento: olha a correção |
| [Dechow, Ge, Larson e Sloan (2011)](https://doi.org/10.1111/j.1911-3846.2010.01041.x), *Contemporary Accounting Research* | Junta os casos punidos pela SEC e cria uma nota de risco com eles | Os motores não aprendem com os casos: as regras são fixadas antes, e os casos da SEC são só uma descrição |
| [Bao, Ke, Li, Yu e Zhang (2020)](https://doi.org/10.1111/1475-679X.12292), com a [correção de 2022](https://doi.org/10.1111/1475-679X.12454), *Journal of Accounting Research* | Um modelo de aprendizado de máquina com os números brutos. Os resultados foram corrigidos depois | As regras são simples e abertas. A tentativa mais próxima daqui, um modelo mais simples com os números brutos, não passou (linha 28) |
| [Walker (2021)](https://econjwatch.org/articles/critique-of-an-article-on-machine-learning-in-the-detection-of-accounting-fraud), *Econ Journal Watch* | Critica o anterior: companhias dos mesmos casos estavam nos dados de treino e nos de prova | Nos EUA, cada episódio conta uma vez, e a escolha e a medida ficam em anos separados |
| [Gow (2022)](https://doi.org/10.2139/ssrn.4246151), nota no SSRN | Discute a correção: na medida do topo da lista, o modelo fica abaixo do mais simples | Compara sempre com a regra mais simples, e conta quando ela ganha |
| [Chakrabarty, Moulton, Pugachev e Wang (2025)](https://doi.org/10.1007/s11142-024-09854-4), *Review of Accounting Studies* | Uma nota de risco feita com a lei de Benford | O desvio de Benford é só um dos sinais do v2, sem usar os casos para ajustar |
| [Le et al. (2026)](referencias.md), texto de trabalho | Uma nota de risco comercial, feita com inteligência artificial, e o que vem depois dela | A conta é aberta, qualquer pessoa pode refazer, e os testes que falharam aparecem |
| [Karpoff, Koester, Lee e Martin (2017)](https://doi.org/10.2308/accr-51766), *The Accounting Review* | Mostra que o resultado de um teste pode mudar com a base de casos usada | Diz em cada teste qual correção conta, e mostra o resultado de cada país separado |
| [Dyck, Morse e Zingales (2024)](https://doi.org/10.1007/s11142-022-09738-5), *Review of Accounting Studies* | Estima que só um terço dos casos é descoberto em tempos normais | Trata isso como limite: quem nunca foi descoberto conta como alarme falso |
| [Gow (2025)](https://doi.org/10.1515/ael-2022-0111), *Accounting, Economics, and Law* | Mostra o quanto se procura até achar um resultado, na pesquisa contábil | Escreve antes, conta todas as tentativas e publica o que falhou |
| [Bloomfield, Rennekamp e Steenhoven (2018)](https://doi.org/10.1111/1475-679X.12208), *Journal of Accounting Research* | Estuda artigos aceitos pela proposta, antes dos dados | Segue a mesma ideia fora de uma revista: o texto é registrado antes, com data |
| [Dechow, Sloan e Sweeney (1995)](https://doi.org/10.2308/tar-9505096112), *The Accounting Review* | Compara modelos que medem o lucro que não virou caixa | Usa esse lucro só como parte de outras contas, e não como modelo |
| [Peasnell, Pope e Young (2000)](https://doi.org/10.1080/00014788.2000.9728949), *Accounting and Business Research* | Põe manipulações inventadas nos números e vê quais modelos percebem | Faz o mesmo com os próprios alertas, no Brasil e nos EUA (linhas 33, 34 e 37) |
| [Kothari, Leone e Wasley (2005)](https://doi.org/10.1016/j.jacceco.2004.11.002), *Journal of Accounting and Economics* | Propõe comparar o lucro que não virou caixa com o de companhias de desempenho parecido | Faz uma comparação parecida com os próprios sinais, como descrição (linha 31) |
| [Martinez (2001)](https://doi.org/10.11606/T.12.2002.tde-14052002-110538), tese, FEA-USP | Mostra sinais de gerenciamento de resultados em companhias abertas brasileiras, de 1995 a 1999 | Pergunta pela correção que vem depois, com a versão pública na data |
| [Paulo (2007)](https://doi.org/10.11606/T.12.2007.tde-28012008-113439), tese, FEA-USP | Examina se os modelos que medem gerenciamento de resultados funcionam, na teoria e nos dados, e propõe outro | Não propõe modelo novo de lucro: testa sinais simples contra a correção |

- **Em que o Chiocca é diferente, numa frase:** regras simples, escritas antes, com os dados como eram na data, comparadas com a dívida e com um sorteio, nos dois países, com tudo o que falhou à vista.
- **O que ainda não se pode dizer:** que é o primeiro a fazer isso. Falta a revisão completa da literatura.

## 8. O que falta para virar um artigo de verdade

- **Uma leitura que olhe para a frente,** ou a decisão de publicar só a parte que olha para trás, dita assim no título.
- **A revisão completa da literatura.** Aqui só está uma parte dos trabalhos já citados no repositório: os de pergunta ou de método parecidos. Um deles, brasileiro, citado no [pré-registro do estudo 1](pre-registro.md), ficou de fora porque o endereço não abriu.
- **Ler inteiros os trabalhos do quadro,** e não só o resumo, antes de citar um número deles.
- **As tabelas de descrição da amostra** que as revistas pedem já existem ([as tabelas da amostra](artigo-amostra.md)). Falta escolher quais entram no texto e passar para o formato da revista.
- **As provas de robustez que os revisores vão pedir.** Conta nova com o que aconteceu depois só entra com ficha nova, e os anos já usados do Brasil não servem mais.
- **Uma pessoa de fora refazendo as contas** com os arquivos públicos ([como reproduzir](como-reproduzir.md)).
- **A revista e o formato:** a língua, o tamanho e a revisão do inglês por uma pessoa.
- **As declarações:** dinheiro, conflitos, dados disponíveis e o uso de inteligência artificial.
- **Rever as regras dos nomes** no texto final: nenhuma pessoa física, a não ser os autores citados.

## 9. O que só Roberto pode escrever

- Por que esta pergunta importa, e para quem.
- O que o resultado quer dizer, e até onde ele vai.
- Por que cada decisão foi tomada: o corte, os casos, os sinais, o que parou e o que esperou.
- O que muda, na leitura, o fato de a regra boba fazer quase o mesmo.
- Quem assina, quem é agradecido, os conflitos e como o agente de IA foi usado.
- Se envia, quando (antes ou depois da avaliação do estudo 2) e para onde.
- Se a parte dos EUA pode ir para o README, o site e a API: hoje ela fica fora deles.
