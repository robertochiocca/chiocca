# Laboratório do Brasil: a fila

> **exploratório, não registrado.** A fila do laboratório do Brasil, separada da fila do [laboratório dos EUA](laboratorio-eua.md); a regra de um experimento por vez vale para as duas juntas. Criada em 14/12/2026.

## Regras

- O que o laboratório produz é exploratório e não registrado: não muda o estudo 1, o estudo 2, o produto nem nenhum arquivo registrado.
- Dados: exercícios brasileiros até 2023 e versões entregues até 31/12/2024, sempre pelos leitores versionados, também nas explorações (achado BR-17 do [registro de achados](auditoria/registro-de-achados.md)). Nenhum dado reservado é lido.
- Nenhuma célula com menos de 5 companhias, e nenhuma lista nem ordem de companhias por alerta.
- Cada experimento tem uma ficha, em `docs/laboratorio/brasil/` (PT) e `docs/en/lab/brazil/` (EN), gerada de um JSON por `python -m chiocca.laboratorio.ficha_br --documentos`. Nada roda antes da aprovação de Roberto.
- **As fichas vêm em pacote** (decisão de Roberto de 25/12/2026): várias podem esperar a aprovação ao mesmo tempo. Elas rodam uma por vez, na ordem da fila: uma ficha só roda depois do resultado e do relatório curto das aprovadas antes dela.
- **Se faltar uma escolha que possa mudar o resultado,** a ficha não roda, e a escolha é relatada a Roberto antes de cruzar qualquer coisa. O BR-EXP-002 rodou com quatro escolhas em aberto; Roberto aceitou e escreveu: "Da próxima vez, pare." (25/12/2026).
- **A republicação anual de 2018 a 2022 está gasta** (decisão de Roberto de 25/12/2026): nenhum outro sinal é medido contra ela, em nenhuma ficha. O v1, o v2, a regra boba, o histórico de republicações e a R2a já foram.

## Na fila

- **BR-EXP-001 · Injeção sintética de manipulação conhecida no Brasil** ([ficha v1](laboratorio/brasil/BR-EXP-001-v1.md)): escrita em 14/12/2026; a aprovação, os ajustes e a emenda de 15/12/2026 (as cinco entradas trocadas pelas cópias de 23/11/2026, já guardadas no branch `dados-brutos`) ficam registrados na própria ficha. Rodou em 20/12/2026, na terceira execução, depois da emenda 3: o [resultado](laboratorio/brasil/resultados/BR-EXP-001-v1.md) e o [relatório curto](laboratorio/brasil/relatorios/BR-EXP-001-v1.md). Roberto aceitou o resultado como está em 21/12/2026.
  - **Decisão de Roberto de 21/12/2026:** o resultado aceito como está. Pela regra escrita antes, ele não escolhe, não descarta nem muda sinal, e não muda o estudo 2, a política de sinais nem o produto.
  - **O Brasil e os EUA, só como descrição:** no Brasil, o M-score é calculável em 2.312 das 2.866 empresa-anos da despesa, e o alerta do v1 responde às três mecânicas desde 1%, só pelo M-score. Nos EUA (o US-EXP-010, no [laboratório dos EUA](laboratorio-eua.md)), o M-score era calculável em cerca de um quarto das elegíveis da despesa (7.472 de 29.138), e o v1 quase não respondia à despesa omitida (-0,07 p.p., -0,12 p.p. e +0,08 p.p. em 1%, 2% e 5%, e +1,83 p.p. em 10%). A comparação entre os dois países é só descrição: as mecânicas não são idênticas (no Brasil, a despesa sai do passivo circulante fora de fornecedores e de empréstimos, e o custo da margem vai para fornecedores pela proporção da própria companhia), nem as amostras.
  - **Reage, mas não se sabe se é seletivo:** com a taxa antes perto de 50% (49,88% no universo; 58,51%, 49,80% e 45,57% nas elegíveis da despesa, da receita e da margem), o resultado diz que o alerta do v1 brasileiro reage à manipulação, mas não que ele seja seletivo. Fica como observação para a próxima versão, sem mudar nada agora.
  - **A margem:** a receita fictícia é 11,9 vezes o lucro injetado na mediana. Os números da margem não se comparam com os da receita no mesmo tamanho, como o relatório diz.
  - **O universo:** as 6.710 linhas, contra as 6.704 empresa-anos do estudo 1 (6 pares de companhia e exercício com duas datas de referência), ficam registradas como estão no relatório.
- **BR-EXP-003 · Três candidatas para o v3, com 10% de alertas por exercício** ([ficha v2](laboratorio/brasil/BR-EXP-003-v2.md)): a [versão 1](laboratorio/brasil/BR-EXP-003-v1.md) foi escrita em 25/12/2026, antes de o BR-EXP-002 rodar, para ninguém escolher sinal depois de ver resultado. No mesmo dia, Roberto aprovou a ficha numa versão 2, com dois acréscimos: a leitura “acrescenta”, para um sinal que acha casos novos mas não venceu o histórico de republicações, e a simulação feita antes de rodar. As três condições para vencer não mudaram. A versão 1 não roda. A versão 2 rodou em 25/12/2026, uma vez, depois de enviada: o [resultado](laboratorio/brasil/resultados/BR-EXP-003-v2.md) e o [relatório curto](laboratorio/brasil/relatorios/BR-EXP-003-v2.md). A R2a, a escolhida em 2010 a 2016, não venceu nem cumpriu a leitura intermediária: em 2018 a 2022, pôs 243 empresa-anos em alerta e acertou menos de 5 das 53 quedas. O histórico de republicações, sozinho, acertou 5 com 254 alertas, menos que um sorteio (1,97% contra 2,16%). Pela leitura escrita antes, o v3 não parte da R2a, e espera os dados novos.
- **BR-EXP-002 · O alerta do v1 contra as republicações de 2010 a 2022** ([ficha v1](laboratorio/brasil/BR-EXP-002-v1.md)): desenho aprovado por Roberto em 25/12/2026, com as palavras dele na ficha. O que o desenho não diz está escrito nela: cada forma de contar é calculada, e a leitura só vale se for a mesma em todas. Rodou em 25/12/2026, duas vezes, com a mesma semente, porque a saída da primeira deixava deduzir duas contagens de 1 a 4: o [resultado](laboratorio/brasil/resultados/BR-EXP-002-v1.md) e o [relatório curto](laboratorio/brasil/relatorios/BR-EXP-002-v1.md). Não apareceu ligação: dentro dos decis de alavancagem, as companhias em alerta do v1 não têm mais quedas que as outras, além do erro da conta (z de 1,32, contra o 1,645 pedido). Pela leitura escrita antes, o v3 precisa de outros sinais.
  - **Decisão de Roberto de 25/12/2026:** aceito que tenha rodado com quatro escolhas em aberto, porque a leitura foi a mesma em todas. Fica registrado como desvio do item 6c do pedido, que mandava não rodar e relatar a escolha que falta.
- **BR-EXP-004 · A dívida escondida e o atraso a fornecedor, injetados por nós** ([ficha v1](laboratorio/brasil/BR-EXP-004-v1.md)): desenho aprovado por Roberto em 25/12/2026, com as palavras dele na ficha. É só injeção sintética, sem cruzar com nenhum caso nem republicação, e mostra o que cada sinal do v1 enxerga. Rodou em 25/12/2026, depois de o BR-EXP-002 terminar: o [resultado](laboratorio/brasil/resultados/BR-EXP-004-v1.md) e o [relatório curto](laboratorio/brasil/relatorios/BR-EXP-004-v1.md). O juro implícito vê pouco a dívida escondida por um ano (com 40% dela escondidos, 24% das empresa-anos que não disparavam passam a disparar) e mais a escondida por dois anos seguidos (53%). Por decisão de Roberto de 25/12/2026, fica sem marca de "reagir": os números aparecem lado a lado, porque escolher a marca depois do resultado não vale.
- **BR-EXP-005 · O crescimento forte e o alerta repetido, contra as quedas de 2011 a 2016** ([ficha v1](laboratorio/brasil/BR-EXP-005-v1.md)): escrita em 25/12/2026, depois do resultado do BR-EXP-002, nos moldes do US-EXP-009, para procurar de onde vêm os alarmes falsos do v1. Não mede nenhuma candidata do BR-EXP-003 e não usa os exercícios de 2018 a 2022. Não roda: fica engavetada por decisão de Roberto de 25/12/2026, porque ela explica os alarmes do v1, e o v3 não parte dele.

## Parado, sem ficha

### Receita contra número de empregados

- **A ideia:** comparar o crescimento da receita com o de uma medida não financeira, o número de empregados (Brazel, Jones e Zimbelman, 2009, Journal of Accounting Research, 47(5)).
- **Decisão de Roberto de 14/12/2026:** o sinal fica parado, sem ficha, pelo que a [verificação dos dados da CVM](funcionarios-nos-dados-da-cvm.md) achou:
  - o número só existe desde o exercício de 2022;
  - pela regra dos dados, só 65 companhias têm o número em dois exercícios seguidos;
  - a data da contagem não é conhecida.
- **Quando volta a ser considerado:** só quando a regra dos dados permitir pelo menos três exercícios seguidos com o número e a data da contagem tiver sido conferida nos próprios formulários.

### Parecer do auditor

- **A ideia:** usar o parecer do auditor (ressalva, abstenção, parecer adverso ou ênfase) como sinal.
- **Decisão de Roberto de 25/12/2026:** o parecer só poderá ser testado em exercícios novos. Na revisão externa daquele dia, ele foi cruzado com a republicação sem ficha aprovada (achado BR-21 do [registro de achados](auditoria/registro-de-achados.md)).
- **Quando volta a ser considerado:** com exercícios que a revisão não cobriu, e com uma ficha aprovada antes. A revisão externa cobriu os exercícios de 2010 a 2022, escreveu Roberto em 25/12/2026. Exercícios novos são os de 2023 em diante.
