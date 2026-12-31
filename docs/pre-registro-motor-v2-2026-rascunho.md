# Rascunho do pré-registro: a lista do motor v2, a partir do exercício de 2026

> **Rascunho, não registrado: nada aqui está congelado nem carimbado.** Escrito pelo agente em 29/12/2026, a pedido de Roberto. É curto: o que não está aqui é igual ao [rascunho dos dois braços](pre-registro-dois-bracos-rascunho.md). Nenhum arquivo de demonstrações de 2024 em diante foi aberto para escrevê-lo, e o v2 não foi medido de novo em nenhum exercício. [English](en/engine-v2-2026-preregistration-draft.md)

**Decidido por Roberto em 29/12/2026: esperar.** Nada é registrado, e nada do v2 é medido antes da avaliação do estudo 2, a partir de 31/05/2027. Se ela mostrar associação, este texto volta, com as listas a partir do exercício de 2027. Se não mostrar, o teste próprio do v2 para ali.

As seções 1 a 6 ficam como foram escritas antes da decisão, ainda com a lista de 2026. **A opinião do agente: dá para fazer, mas agora não vale a pena.** Os motivos estão na seção 6.

## 1. As perguntas

As mesmas duas dos dois braços, feitas à lista do motor v2:

1. Entre companhias com alavancagem parecida, as da lista têm mais correções para menos que as outras?
2. A lista acerta mais que duas regras simples: a de quem deve mais e a de quem já se corrigiu antes?

Estar na lista não é acusação, e corrigir um número não prova irregularidade.

## 2. O que é igual aos dois braços

- **As listas:** dos exercícios de 2026 a 2030, nos cinco primeiros dias úteis depois do fim de abril. A primeira sai de 03/05/2027 a 07/05/2027.
- **O acontecimento:** a correção para menos do ano ou de um trimestre, com a mesma regra para tirar o que é só norma nova.
- **As duas leituras:** depois de 30/04/2030 e depois de 30/04/2032. Nada é contado em 2028, 2029 e 2031.
- **Os nomes e os cortes:** "apareceu ligação", "venceu" e "não apareceu ligação", com a diferença de pelo menos 2,16 vezes o erro da conta e o percentil 1,5.
- **O resto:** a versão pública no corte, a guarda de 30 de abril, o arquivo fechado com Roberto até a segunda leitura, as emendas e a publicação só com agregados.

## 3. O que é só do v2

- **O motor:** o v2 congelado em 23/11/2026 ([registro](motor_v2_codigo_congelado.json)), sem mudar nada. O [pré-registro dele](pre-registro-motor-v2.md) já previa um teste próprio, com os exercícios de 2026 e um texto à parte: este.
- **Quem está na lista:** as não financeiras em alerta pelo v2, com o escore nos 10% mais altos do exercício. As financeiras não entram, como nos dois braços.
- **Quem entra na conta:** as mesmas companhias dos dois braços. As que só o v2 avalia ficam à parte, como no estudo 2.
- **Uma leitura separada:** a lista não se junta à do índice nem à da demora.
- **O formato novo de 2027 pesa mais aqui.** Um dos sinais do v2 usa o primeiro dígito de todos os números do balanço, do resultado e do fluxo de caixa. O formulário novo pode mudar quantos números cada companhia entrega, e não só o lugar de algumas contas. A emenda de formato teria de cuidar disso também.

## 4. A chance de cada leitura

A conta é a da simulação dos dois braços, sem mudar nada. Só a força da lista é outra: a de quem acerta 1,5 e 2 vezes o que um sorteio acertaria ([resultado](laboratorio/brasil/simulacoes/motor-v2-duas-leituras.json)).

| Leitura | Depois de | Correções esperadas | 1,5 vez: apareceu ligação | 1,5 vez: venceu | 2 vezes: apareceu ligação | 2 vezes: venceu |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| A primeira, com 3 listas | 30/04/2030 | 80 | 11% a 12% | 0% | 50% a 56% | 2% a 5% |
| Uma das duas, com 5 listas | 30/04/2032 | 122 | 24% a 26% | 0% a 1% | 77% a 81% | 5% a 12% |

- **Em acertos:** com as cinco listas, um sorteio acertaria cerca de 12 correções. Com 1,5 vez, são 18, e com 2, 24.
- **Se não houver ligação,** a conta diria que há em 0% a 1% das vezes.
- **São três perguntas em vez de duas.** A chance de pelo menos uma das três listas dizer que há ligação sem haver sobe de até cerca de 5% para até cerca de 7,5%.

## 5. O que já se sabia em 29/12/2026

- **Nas correções anuais de 2010 a 2022,** o [BR-EXP-002](laboratorio/brasil/relatorios/BR-EXP-002-v1.md) já tinha publicado a conta do v2, ao lado da do v1. Ele acertou 18 das 169 em 561 alertas, e um sorteio acertaria 16,9. Entre companhias com alavancagem parecida, a diferença foi de +0,01 ponto percentual, com o intervalo de 95% de −1,54 a +1,55: não apareceu ligação.
- **No estudo 2,** a lista do v2 dos exercícios de 2024 e 2025 já está lacrada, e a avaliação dela é a partir de 31/05/2027.

## 6. Vale a pena? A opinião do agente

Agora, não, por quatro motivos:

1. **O que já foi publicado não ajuda.** Se o v2 acertasse 1,5 vez o sorteio, a diferença da seção 5 seria de +1,67, logo acima do fim desse intervalo. Com 2 vezes, seria de +3,34, bem fora dele. Isto não mede o v2 de novo: só compara a suposição com um número já publicado. E a comparação não é perfeita, porque ali só entravam as correções do ano, sem as dos trimestres.
2. **A resposta mais provável não diria nada.** Com 1,5 vez, a leitura de 2032 seria "não apareceu ligação" em cerca de três de cada quatro vezes. Isso não separa um v2 que não funciona de um que funciona pouco.
3. **Um teste do v2 já está marcado e chega antes:** o do estudo 2, em 2027. Ele também é fraco: pela conta do pré-registro do v2, acha uma ligação de 2 vezes em até 53% das vezes. E conta só as republicações do ano, para mais ou para menos. Mas já está pronto e não custa nada a mais. E é depois dele, e não em 2030, que se decide se o produto troca o v1 pelo v2.
4. **O custo não é zero.** Um terceiro programa abriria as demonstrações de 2024 em diante, e o formato novo de 2027 pesa mais no v2.

**O que o agente faria:** esperar a avaliação de 2027. Se nela o v2 mostrar associação, este texto volta, com as listas a partir do exercício de 2027 e a primeira em maio de 2028. Se não mostrar, o teste próprio do v2 para ali. O preço de esperar é ter uma lista a menos em cada leitura.

## 7. O que falta, se o texto voltar

- **O que faz o texto voltar:** a lista do v2 sair com "associação positiva" no estudo 2. O critério é o que o [pré-registro dele](pre-registro-estudo-2.md) já fixou, na seção 7.2 e na emenda 5: o limite inferior do intervalo de 95% da diferença fica acima de zero.
- **As listas:** dos exercícios de 2027 a 2030, uma a menos em cada leitura. A primeira sai em maio de 2028. Por isso, a chance da seção 4 é refeita antes do registro.
- **O programa:** um terceiro, escrito e testado só com dados inventados. Ele ainda não existe.
- **O congelamento e o carimbo:** antes da primeira lista, com a aprovação de Roberto.
- **O lacre:** a frase já aceita vale só para os dois programas dos dois braços. O do v2 precisaria de uma frase própria no CLAUDE.md.

## 8. O que Roberto decidiu

- (a) Esperar a avaliação de 2027. **Escolhida em 29/12/2026.**
- (b) Registrar agora, com a lista de 2026.
- (c) Desistir do teste próprio do v2.

O pré-registro do v2, já registrado, não muda. E o teste de 2027 é fraco (seção 6): se a associação não aparecer nele, isso não prova que o v2 não funciona.

## 9. Registro

Em branco: nada foi registrado.
