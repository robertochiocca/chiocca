# Proposta: dois braços próprios nos exercícios novos

> **exploratório, não registrado.** Proposta do agente, pedida por Roberto em 26/12/2026 e decidida em 28/12/2026: a decisão está no fim da página. As regras passaram para o [rascunho do pré-registro](../../pre-registro-dois-bracos-rascunho.md), e esta página fica como o registro das contas. Nada roda por causa dela. Nenhum arquivo de demonstrações de 2024 em diante foi aberto para escrevê-la, e nada foi cruzado com correções. [English](../../en/lab/brazil/own-arms-proposal.md)

## Por que

Nenhuma candidata passou nos exercícios de 2018 a 2022, e eles estão gastos. No [BR-EXP-006](relatorios/BR-EXP-006-v2.md), estas duas acertaram mais que um sorteio, num teste com pouca força: "a demora" acertou 13 das 71 correções de trimestres em 195 alertas, e o índice de pesos iguais, 11 em 214. Um sorteio acertaria 6,0 e 6,6. Só exercícios que ninguém olhou podem dizer se foi sorte.

A lista lacrada do exercício de 2026 já está no plano, para o motor v2 (decisão de Roberto de 22/11/2026). Os dois entrariam ao lado dele.

## Os dois braços

Cada um tem a própria lista e a própria leitura, e não se junta a nenhum outro.

- **O índice de pesos iguais:** o [arquivo congelado](congelados/indice_de_pesos_aprendidos.json) pelo BR-EXP-008 (SHA-256 `a694fe23d599…`), sem nenhum ajuste.
- **A demora:** os dias entre o fim do exercício e a primeira entrega da DFP, as demonstrações anuais. Quem não entregou até o corte fica fora, como no BR-EXP-006.
- **A lista:** em cada exercício, os 10% com o maior valor entre as companhias não financeiras. No empate, a maior alavancagem e depois o menor código da CVM.

## A primeira lista: o exercício de 2026

1. **Até 31/03/2027:** um pré-registro curto, aprovado por Roberto, e o código testado só com dados inventados, os dois congelados com SHA-256 e carimbo.
2. **De 03/05/2027 a 07/05/2027:** um programa feito só para isso lê as DFPs de 2026 entregues até 30/04/2027 e grava as duas listas. O SHA-256 vai para o repositório, e as listas ficam só com Roberto. Tem de ser antes do meio de maio, quando vencem os primeiros ITRs de 2027 (as demonstrações trimestrais), que já mostram correções.
3. **Depois de 30/04/2028:** a primeira contagem. O acontecimento é o do BR-EXP-008: a correção para menos do ano ou de um trimestre, que as demonstrações de 2027 mostram. A correção só por norma contábil nova não conta.

Depois, uma lista por ano, com as mesmas regras.

**Um cuidado:** a DFP de 2026 também mostra as correções de 2025, que o estudo 2 só mede a partir de 31/05/2027. O programa das listas usa os números de 2025 só na conta do índice e não compara nada.

## A leitura, escrita antes

- **"Apareceu ligação":** entre companhias com alavancagem parecida, as da lista têm mais correções que as outras, com o corte de 1,96, porque são dois braços.
- **"Venceu":** isso, e a lista acerta mais que a regra boba e mais que o histórico de republicações. São as três condições do BR-EXP-006, sem mudar nenhuma, e só esta leitura faria o agente propor um sinal novo.
- **Em qualquer outro caso:** não apareceu ligação.

## Quanto tempo até dizer alguma coisa

A conta usa as companhias avaliadas nos exercícios mais recentes até 2022 (597 empresa-anos com uma lista, 1.739 com três e 2.640 com cinco), 10% delas na lista de cada ano e 4,72% de correções, como em 2010 a 2016 (139 em 2.947 empresa-anos). Em 2018 a 2022, só nos trimestres, as companhias da lista da demora tiveram 2,4 vezes a chance das outras, e as da lista do índice, 1,8 vez. Se isso se repetir, a chance de cada leitura é esta:

| Listas | Leitura depois de | Correções esperadas | Demora: apareceu ligação | Demora: venceu | Índice: apareceu ligação | Índice: venceu |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 30/04/2028 | 28 | 20% a 21% | 2% a 5% | 6% a 7% | 1% |
| 3 | 30/04/2030 | 80 | 73% a 75% | 4% a 12% | 28% a 33% | 1% a 2% |
| 5 | 30/04/2032 | 122 | 91% a 92% | 5% a 17% | 52% a 55% | 0% a 4% |

- **Uma lista só não diz quase nada.** A primeira versão desta proposta pedia uma única leitura para valer, a das cinco primeiras listas, em 2032. A opção de duas leituras está abaixo. Nas duas opções, os outros anos saem só como descrição.
- **"Venceu" quase não aparece, nem com cinco listas.** A conta supõe que quem já corrigiu tem de 2,7 a 4 vezes a chance dos outros, e é isso que o braço teria de vencer.
- **Se não houver ligação,** o teste diria que há em cerca de 1% das vezes.
- **Um erro desta página, corrigido em 26/12/2026:** ela dizia 84 e 141 correções esperadas com três e com cinco listas, como se todo exercício tivesse as 597 companhias de 2022. A conta das chances sempre usou as companhias de cada exercício, que são menos. As chances não mudaram.

## Duas leituras, em 2030 e em 2032

Opção pedida por Roberto em 26/12/2026. A primeira leitura usa as três primeiras listas, e a segunda, as cinco. Quem olha duas vezes tem duas chances de achar uma ligação por sorte. Por isso o corte fica mais duro nas duas: sobe de 1,96 para 2,16, e nas comparações com a regra boba e com o histórico o percentil desce de 2,5 para 1,5. Assim, as duas juntas erram tanto quanto uma leitura só. Se a primeira der uma resposta, ela vale, e a segunda não a desfaz.

| Leitura | Depois de | Demora: apareceu ligação | Demora: venceu | Índice: apareceu ligação | Índice: venceu |
| --- | --- | ---: | ---: | ---: | ---: |
| A primeira, com 3 listas | 30/04/2030 | 64% | 3% a 7% | 21% a 25% | 0% a 1% |
| Uma das duas, com 5 listas | 30/04/2032 | 88% a 89% | 7% a 18% | 42% a 45% | 0% a 3% |

- **O que se ganha:** 64% de chance de ver a ligação da demora dois anos antes.
- **O que se perde:** até 2032, a chance de aparecer ligação é um pouco menor que a da leitura única: 88% a 89%, contra 91% a 92%, na demora, e 42% a 45%, contra 52% a 55%, no índice.
- **Se não houver ligação,** as duas juntas diriam que há em 0% a 1% das vezes.
- **Recomendo as duas leituras,** no lugar da única que eu tinha proposto: perde-se pouco, e a resposta pode vir dois anos antes.

## Um acontecimento mais largo

Também pedido por Roberto em 26/12/2026: contar qualquer uma de três coisas. São a queda do ano, o trimestre para menos e o problema no documento que não seja só forma. O problema no documento é a DFP entregue de novo, a DFP seguinte ou um ITR com atraso, um aviso de refazimento ou um aviso de adiamento ([dados-novos.md](../../dados-novos.md)).

Nada novo foi contado: a taxa sai das contagens já publicadas. São os 4,72% das correções, mais os 5,44% do problema no documento em 2018 a 2022 (128 em 2.352, em [motivos.md](../../motivos.md)), menos a parte em comum: 16 dos 141 trimestres para menos também tinham o problema no documento. Dá 9,62%, o dobro de hoje.

Ninguém mediu se estas duas listas acham o problema no documento. Por isso a tabela faz a conta de dois jeitos: elas o acham com a mesma força com que acham as correções, ou não o acham.

| Acham o problema no documento? | Leitura | Depois de | Demora: apareceu ligação | Demora: venceu | Índice: apareceu ligação | Índice: venceu |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Com a mesma força | Única, com 1 lista | 30/04/2028 | 57% a 59% | 9% a 14% | 23% a 24% | 2% |
| Com a mesma força | Única, com 3 listas | 30/04/2030 | 98% a 99% | 15% a 36% | 68% a 70% | 1% a 5% |
| Com a mesma força | Única, com 5 listas | 30/04/2032 | 100% | 20% a 55% | 86% a 87% | 2% a 7% |
| Com a mesma força | A primeira de duas | 30/04/2030 | 98% | 11% a 28% | 59% a 65% | 0% a 4% |
| Com a mesma força | Uma das duas | 30/04/2032 | 100% | 27% a 55% | 84% a 87% | 2% a 9% |
| Não acham | Única, com 1 lista | 30/04/2028 | 15% a 17% | 0% a 2% | 6% | 0% a 1% |
| Não acham | Única, com 3 listas | 30/04/2030 | 51% a 53% | 0% a 2% | 21% a 22% | 0% a 1% |
| Não acham | Única, com 5 listas | 30/04/2032 | 75% a 78% | 1% a 4% | 32% a 39% | 0% |
| Não acham | A primeira de duas | 30/04/2030 | 45% a 46% | 0% a 2% | 15% a 20% | 0% |
| Não acham | Uma das duas | 30/04/2032 | 69% a 74% | 1% a 5% | 30% a 34% | 0% a 1% |

- **Se acharem,** a resposta vem mais cedo: com três listas, a da demora já é quase certa.
- **Se não acharem,** o acontecimento mais largo atrapalha: com cinco listas, a chance da demora cai de 91% a 92% para 75% a 78%.
- **Não recomendo.** Três das cinco coisas do problema no documento são atraso ou aviso de adiamento. Se quem demora num ano também demora no outro, a lista da demora acerta essas três sem dizer nada sobre os números do balanço. E separar o que é só forma depende de ler o motivo de cada caso.

**Sem 2024 e 2025.** Foi a recomendação do agente, e Roberto a aceitou em 26/12/2026. O lacre ainda fecha esses dois exercícios. Com eles, a leitura única sairia em 2030, dois anos antes. Mas as correções de 2024 e as dos trimestres de 2025 já são públicas, e quem lê de fora teria de confiar só na nossa palavra. Eles também são os únicos exercícios fechados que sobram para outro sinal, como o parecer do auditor.

## O que Roberto decidiu, em 28/12/2026

1. Os dois braços entram, a partir do exercício de 2026: a versão 1 do índice, a congelada, e a demora para entregar.
2. O acontecimento é a correção para menos do ano ou de um trimestre. O mais largo não entra.
3. "Apareceu ligação" vale como leitura, com esse nome, e nunca como "venceu".
4. São duas leituras: depois de 30/04/2030 e depois de 30/04/2032.
5. O agente escreve o [rascunho do pré-registro](../../pre-registro-dois-bracos-rascunho.md), em PT e EN, sem congelar. Roberto o lê até 28/02/2027 e aprova junto com os dois programas, e o lacre só abre para eles depois dessa aprovação.

O prazo da leitura era 31/03/2027 e mudou na noite do mesmo dia, quando Roberto respondeu às sete perguntas do rascunho e pediu dois acréscimos. As respostas estão na seção 13 dele, e os acréscimos, na seção 4.
