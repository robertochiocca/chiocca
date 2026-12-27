# Proposta: dois braços próprios nos exercícios novos

> **exploratório, não registrado.** Proposta do agente, pedida por Roberto em 26/12/2026. Nada aqui está decidido, e nada roda por causa dela. Nenhum arquivo de demonstrações de 2024 em diante foi aberto para escrevê-la, e nada foi cruzado com correções. [English](../../en/lab/brazil/own-arms-proposal.md)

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

A conta supõe 597 companhias avaliadas e 60 na lista de cada ano, como em 2022, e 4,72% de correções, como em 2010 a 2016 (139 em 2.947 empresa-anos). Em 2018 a 2022, só nos trimestres, as companhias da lista da demora tiveram 2,4 vezes a chance das outras, e as da lista do índice, 1,8 vez. Se isso se repetir, a chance de cada leitura é esta:

| Listas | Leitura depois de | Correções esperadas | Demora: apareceu ligação | Demora: venceu | Índice: apareceu ligação | Índice: venceu |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 30/04/2028 | 28 | 20% a 21% | 2% a 5% | 6% a 7% | 1% |
| 3 | 30/04/2030 | 84 | 73% a 75% | 4% a 12% | 28% a 33% | 1% a 2% |
| 5 | 30/04/2032 | 141 | 91% a 92% | 5% a 17% | 52% a 55% | 0% a 4% |

- **Uma lista só não diz quase nada.** Proponho uma única leitura para valer, a das cinco primeiras listas, em 2032. Antes dela, cada ano sai só como descrição.
- **"Venceu" quase não aparece, nem com cinco listas.** A conta supõe que quem já corrigiu tem de 2,7 a 4 vezes a chance dos outros, e é isso que o braço teria de vencer.
- **Se não houver ligação,** o teste diria que há em cerca de 1% das vezes.

**Um atalho, que não recomendo:** pôr também os exercícios de 2024 e 2025, que o lacre ainda fecha. A leitura sairia em 2030, dois anos antes. Mas as correções de 2024 e as dos trimestres de 2025 já são públicas, e quem lê de fora teria de confiar só na nossa palavra. Eles também são os únicos exercícios fechados que sobram para outro sinal, como o parecer do auditor.

## O que falta Roberto decidir

1. Se os dois braços entram, ao lado do v2, a partir do exercício de 2026.
2. Se o acontecimento é a correção para menos do ano ou de um trimestre. A do ano sozinha é mais rara.
3. Se "apareceu ligação" vale como leitura. No BR-EXP-006, cumprir só essa condição não bastava para nenhuma leitura.
4. Quantas listas antes da leitura para valer: proponho cinco, sem 2024 e 2025.
5. Se o lacre abre para dois programas: o das listas, que lê só a DFP do exercício, e o da leitura, que só roda depois da data. Hoje ele só abre para o script do estudo 2.
