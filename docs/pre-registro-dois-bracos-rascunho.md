# Rascunho do pré-registro: os dois braços do Brasil, a partir do exercício de 2026

> **Rascunho, não registrado: nada aqui está congelado nem carimbado.** Nenhum arquivo de demonstrações de 2024 em diante foi aberto para escrevê-lo, e nenhuma correção foi medida de novo. Esta é a versão curta: [o que foi movido e o que foi cortado](dois-bracos-versao-curta.md) está numa lista à parte. [English](en/two-arms-preregistration-draft.md)

## O que Roberto aprova ao assinar

1. **Duas perguntas por braço:** as companhias da lista corrigem mais vezes um número para menos que as outras com dívida parecida? E a lista acerta mais que duas regras simples?
2. **Os dois braços:** a versão 1 do índice, a congelada, e a demora para entregar.
3. **Cinco listas,** dos exercícios de 2026 a 2030, com os 10% de maior valor. Roberto guarda o arquivo de cada uma sem abrir até a segunda leitura.
4. **O acontecimento** é a correção para menos do ano ou de um trimestre. A que é só norma nova não conta.
5. **As datas:** a primeira lista, de 03/05/2027 a 07/05/2027; as leituras, depois de 30/04/2030 e depois de 30/04/2032.
6. **A régua:** até cerca de 5% de chance de dizer que há ligação sem haver. "Apareceu ligação" vale como leitura, com esse nome, e nunca como "venceu".
7. **O lacre** abre para os dois programas, e só para eles.
8. **O resultado** sai como vier, só com agregados.
9. **O que trava no registro:** este texto, os dois programas e os arquivos que eles usam. Se um mudar antes da segunda leitura, os programas recusam rodar.
10. **O que não dá mais para mudar:** depois do carimbo, o texto só muda por emenda aprovada por Roberto, antes de abrir o dado que ela afeta. Não mudam mais a fórmula do índice, uma lista já gravada nem o nome que a primeira leitura der, salvo para um melhor na segunda.

## 1. As perguntas

As mesmas duas para cada braço, em separado:

1. Entre companhias com alavancagem parecida, as da lista têm mais correções para menos que as outras?
2. A lista acerta mais que duas regras simples: a de quem deve mais e a de quem já se corrigiu antes?

Estar numa lista não é acusação, e corrigir um número não prova irregularidade.

## 2. As companhias e os exercícios

- **Quem entra:** as não financeiras que o motor v1 avalia, com a regra do estudo 1. Elas têm a DFP (as demonstrações anuais) entregue até o corte e pelo menos um dos três sinais do v1 com valor.
- **O corte:** o último dia do quarto mês depois do fim do exercício. Para quem fecha em dezembro, é o fim de abril.
- **Os exercícios:** de 2026 a 2030. Os de 2024 e 2025 ficam fora.

## 3. Os dois braços

Cada um tem a própria lista e a própria leitura, e não se junta ao outro nem a nenhum outro sinal.

- **O índice de pesos iguais, versão 1:** o [arquivo congelado](laboratorio/brasil/congelados/indice_de_pesos_aprendidos.json) pelo BR-EXP-008, com as constantes do Brasil e sem nenhum ajuste (SHA-256 `a694fe23d59992eccf60a9609409854fe02b36772e4a2f23d51bed42f8e5598c`). Os números do ano e os do anterior saem da mesma DFP. Se falta uma conta, o ingrediente conta zero. Sem o ativo, o lucro ou o caixa da operação, a companhia fica sem nota.
- **A demora para entregar:** os dias entre o fim do exercício e a primeira entrega da DFP. Uma versão nova da mesma DFP não muda a conta.

## 4. A lista de cada ano

- **O tamanho:** os 10% com o maior valor entre todas as avaliadas do exercício, arredondados para cima. No empate, a maior alavancagem e, depois, o menor código da CVM. Sem valor, a companhia nunca entra.
- **Quando:** nos cinco primeiros dias úteis depois do fim de abril, com uma cópia da DFP que a CVM tenha refeito depois do corte. A primeira sai de 03/05/2027 a 07/05/2027. Os primeiros ITRs (as demonstrações trimestrais) de 2027, que já mostram correções, vencem depois, em 15/05/2027.
- **O que o programa lê:** a DFP, na versão que era pública no corte, o formulário cadastral (FCA), o cadastro da CVM e a taxa do CDI. Ele não abre nenhum ITR e não compara nada. Os números do ano anterior só entram na conta do índice: a DFP de 2026 também mostra as correções de 2025, que o estudo 2 só mede a partir de 31/05/2027.
- **O arquivo da lista,** em formato fixo, traz todas as avaliadas, o valor de cada braço, a alavancagem e quem está em cada lista. Ele sai do ambiente na mesma sessão. Quem o guarda é só Roberto, sem abrir até a segunda leitura. Nela, ele pode ser aberto e comparado com a lista refeita.
- **O que sai em público,** no repositório: o SHA-256 dele e o dos arquivos lidos, com carimbo do OpenTimestamps, e só contagens: quantas avaliadas, quantas em cada lista, quantas sem nota do índice e quantas sem a versão do corte.

**A guarda do dia do corte.** A CVM só mantém a última versão de cada documento, e quem entregar de novo entre o corte e o dia da lista apaga a que vale. Por isso, em 30 de abril, de 2027 a 2032, a DFP e o ITR do exercício que acabou são guardados com data e SHA-256, sem abrir. Uma [tarefa agendada](como-reproduzir.md) faz isso e repete em 7 de maio, depois que a CVM refaz os arquivos.

- **Se nenhuma cópia tem a versão do corte de uma DFP,** ela é procurada pelo número do documento no ENET, o sistema de entregas da CVM. Se não vier, a companhia sai daquele exercício nos dois braços, antes de a lista ser feita, e só a contagem é publicada. Nenhuma outra versão entra no lugar.
- **Se a que falta só serve à leitura:** sem a de um ITR, aquele trimestre não é comparado. Sem a da DFP seguinte, nem no ENET, a correção do ano não dá para ver. O resto continua valendo.
- **O que nenhuma cópia cobre:** quem entrega depois do último domingo antes do corte e de novo entre o corte e o domingo seguinte. E quem fecha o exercício em outro mês depende das cópias de cada duas semanas. Nos dois casos, resta o ENET.

## 5. O acontecimento

A correção para menos do ano ou de um trimestre, como no BR-EXP-008 e em [dados-novos.md](dados-novos.md):

- **Do ano:** a DFP do exercício seguinte mostra, para este ano, um lucro ou um patrimônio diferente do que era público no corte.
- **De um trimestre:** o ITR do mesmo trimestre do ano seguinte mostra a mesma coisa, em pelo menos um dos três trimestres.
- **O tamanho:** a diferença passa de R$ 1.000 e de 1% do ativo total, e o lucro ou o patrimônio diminui. Não contam a correção que só aumenta nem o erro de escala, em que os números mudam exatamente mil vezes.
- **Norma nova não conta:** sai a correção feita só por norma ou política contábil nova, pela [regra dos motivos](regra-dos-motivos.md). Quem tem a do ano e a de um trimestre só sai se as duas forem assim.
- **Os motivos:** o agente os lê nas notas explicativas, só nas duas leituras e só para isso. Eles ficam registrados em público, pelo SHA-256, antes de cruzar qualquer coisa com as listas. Se menos de 80% dos casos puderem ser lidos, nas correções do ano ou nas de um trimestre, nenhum sai. O que a primeira leitura classificou não muda na segunda.
- **Até quando:** vale o que era público no corte do exercício seguinte. Para a lista de 2026, é 30/04/2028.
- **Quem não dá para ver:** sem a DFP e sem nenhum ITR do ano seguinte, a companhia sai da conta, e o lugar dela na lista continua gasto.

## 6. As duas leituras

- **A primeira,** depois de 30/04/2030, com as listas de 2026 a 2028.
- **A segunda,** depois de 30/04/2032, com as de 2026 a 2030.

Cada uma tem três passos, nesta ordem: achar as correções, sem olhar quem está em cada lista; ler as notas e registrar os motivos; e cruzar com as listas, uma vez só. Em 2028, 2029 e 2031, nada é contado nem descrito.

Em cada leitura, cada braço recebe um destes nomes:

- **"Apareceu ligação":** entre companhias com alavancagem parecida, as da lista têm mais correções que as outras, e a diferença é de pelo menos 2,16 vezes o erro da conta. Sai com esse nome, nunca como vitória, e não muda nada no produto.
- **"Venceu":** isso, e a lista acerta mais que a regra boba e mais que o histórico de republicações. Nas duas comparações, o percentil 1,5 da diferença fica acima de zero. Só este nome faz o agente propor um sinal novo, que ainda teria de passar pela [política de sinais](politica-de-sinais.md).
- **"Não apareceu ligação":** em qualquer outro caso.

A segunda leitura não desfaz o nome da primeira, mas pode dar um melhor. Nenhuma muda o v1, o v2 nem o estudo 2.

## 7. As contas

- **A diferença:** em cada exercício, as companhias são divididas em dez grupos pela alavancagem. Com os exercícios juntos, cada grupo dá a taxa de correções das que estão na lista menos a das outras. A diferença é a média dos dez, pelo número de companhias. Quem não tem a alavancagem fica fora.
- **O erro da conta:** o desvio-padrão dessa diferença em 10.000 sorteios das companhias, com reposição, cada uma com todos os seus exercícios (bootstrap por companhia). Os grupos são refeitos em cada sorteio. A semente é 20300430.
- **A regra boba:** os 10% com a maior alavancagem, (ativo total − patrimônio líquido) ÷ ativo total.
- **O histórico de republicações:** primeiro, quem já tinha corrigido um exercício ou um trimestre anterior, para mais ou para menos, pelo que era visível no corte; depois, a maior alavancagem. Vale qualquer correção desde 2010, ou desde 2011 nos trimestres, mesmo de um ano em que a companhia não foi avaliada. Dos trimestres de antes de 2026, só há a última versão. Ele só é montado na leitura, com as cópias da época: em maio de 2027, mostraria as correções de 2025 antes da hora.
- **A comparação:** de cada lista, quantas companhias tiveram a correção ÷ quantas dá para ver. A diferença entre o braço e cada regra é refeita nos mesmos sorteios.
- **De onde vem o 2,16:** com dois braços e uma leitura só, o corte é 1,96. Com duas leituras, e três quintos das listas na primeira, 2,16 mantém o mesmo erro (Pocock, 1977). O percentil desce de 2,5 para 1,5 pela mesma razão. Somando os dois braços e as duas leituras, a chance de dizer que há ligação sem haver fica em até cerca de 5%.
- **As funções** são as do BR-EXP-003 e do BR-EXP-006, sem mudar nenhuma linha.

**Sem o setor financeiro, só como descrição.** Nas duas leituras, a mesma conta é refeita sem as companhias dele que entram como não financeiras, com listas novas de 10% das que ficam. Isso não decide nada: as companhias dos dois braços e os nomes da seção 6 continuam os mesmos.

- **Os setores:** bancos, intermediação financeira, arrendamento mercantil, seguradoras e corretoras, crédito imobiliário, securitização de recebíveis, factoring e bolsas de valores/mercadorias e futuros, com as holdings de cada um. Vale o setor do FCA em vigor no corte ou, sem ele, o do cadastro da CVM.
- **A máscara:** se a diferença para a conta principal deixar achar um número de 1 a 4, sai só se cada condição passou.

## 8. A chance de cada leitura

As chances são as da simulação da [proposta](laboratorio/brasil/proposta-dos-bracos.md). Ela supõe 4,72% de correções e a mesma força vista nos trimestres de 2018 a 2022: 2,4 vezes a chance das outras na lista da demora e 1,8 vez na do índice.

| Leitura | Depois de | Correções esperadas | Demora: apareceu ligação | Demora: venceu | Índice: apareceu ligação | Índice: venceu |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| A primeira, com 3 listas | 30/04/2030 | 80 | 64% | 3% a 7% | 21% a 25% | 0% a 1% |
| Uma das duas, com 5 listas | 30/04/2032 | 122 | 88% a 89% | 7% a 18% | 42% a 45% | 0% a 3% |

- **Se não houver ligação,** cada braço diria que há em 0% a 1% das vezes.
- **"Venceu" é raro mesmo para um braço bom.** Não vencer não prova que ele não funciona.
- **Se em 2032 não aparecer ligação na demora,** o mais provável é que ela seja mais fraca do que 2018 a 2022 fez parecer.

## 9. O que já se sabia antes do registro

As regras foram escritas em 28/12/2026, já sabendo disto:

- **No Brasil, de 2018 a 2022** ([BR-EXP-006](laboratorio/brasil/relatorios/BR-EXP-006-v2.md)): a demora acertou 13 das 71 correções de trimestres em 195 alertas, e o índice, 11 em 214. Um sorteio acertaria 6,0 e 6,6. Nenhum dos dois passou, e os dois vieram para este teste depois disso. Por isso aqueles exercícios não valem como prova.
- **Nos EUA, de 2018 a 2024** ([US-EXP-011](laboratorio/relatorios/US-EXP-011-v1.md)): o índice acertou 68 das 309 positivas, a alavancagem acertou 56, e a leitura foi "não acrescenta".
- **De 2024 em diante, no Brasil:** o agente guarda as cópias da CVM sem abrir. Só os scripts das listas do estudo 2 abriram as DFPs de 2024 e de 2025.
- **Norma nova, de 2010 a 2016:** 32 das 171 correções eram só norma nova. Nessa proporção, o agente lê cerca de 100 casos na primeira leitura e de 150 até a segunda.
- **Os trimestres, de 2010 a 2022:** só existia a última versão de cada um. Agora vale a que era pública em cada corte, e quem corrige um trimestre entregando o mesmo ITR de novo também aparece.

Depois vieram duas contas, sem ler nenhuma correção. Nada mudou nas listas nem na leitura que decide:

- **O ensaio:** em 29/12/2026, o programa da lista rodou nos exercícios de 2018 a 2022. As listas saíram iguais às do BR-EXP-006, companhia por companhia: 2.640 empresa-anos e 266 lugares em cada lista ([resultado](dois_bracos_ensaio.json)). Achar a versão do corte entre as cópias, que só existem a partir de 2027, só foi testado com arquivos inventados.
- **O setor financeiro:** parte dele entra como não financeira, com o plano de contas comum. São, na maioria, securitizadoras. De 2010 a 2023, são 503 das 6.710 empresa-anos de não financeiras avaliadas, com 52 em 2020 e 22 em 2023. A [contagem de 2018 a 2022](dois_bracos_setor_financeiro.json), de 01/01/2027, mostra que elas pesam mais nas listas dos dois braços. Na mediana, a alavancagem delas é de 71,0%, contra 66,1% das outras.

| Onde | Do setor financeiro | Parte |
| --- | ---: | ---: |
| Entre as avaliadas | 216 de 2.640 | 8,2% |
| Na lista da regra boba | 13 de 266 | 4,9% |
| Na lista do índice | 42 de 266 | 15,8% |
| Na lista da demora | 61 de 266 | 22,9% |

## 10. Problemas que dá para prever

- **A demonstração do resultado muda de formato.** A [Resolução CVM 237](https://conteudo.cvm.gov.br/export/sites/cvm/legislacao/resolucoes/anexos/200/resol237.pdf) tornou o CPC 51 (IFRS 18) obrigatório nos exercícios iniciados a partir de 01/01/2027, e as contas de juros e de receita financeira do índice podem mudar de lugar. A lista de 2026 ainda sai no formato antigo; as outras quatro e as duas leituras, no novo. Em 28/12/2026, o agente não achou o formulário novo publicado. Antes de gravar a lista do ano, uma emenda de formato, aprovada por Roberto, diz qual conta nova corresponde a cada antiga, pelo plano de contas da CVM e sem abrir os valores de nenhuma companhia. A fórmula não muda, e a conta sem correspondente fica ausente.
- **Uma norma nova muda os números de 2028.** A [IFRS 20](https://www.ifrs.org/content/dam/ifrs/project/rate-regulated-activities/standard/iasb-ifrs20-projectsummary.pdf), de ativos e passivos regulatórios, vale a partir de 2029 e pede o ano anterior refeito. Se o Brasil a adotar na mesma data, companhias de energia, por exemplo, podem mudar os números de 2028 sem ter errado. A regra dos motivos tira isso da conta.
- **Algumas companhias podem deixar de entregar o ITR.** Pela [Resolução CVM 232](https://conteudo.cvm.gov.br/export/sites/cvm/legislacao/resolucoes/anexos/200/resol232.pdf), [em vigor desde 16/03/2026](https://www.gov.br/cvm/pt-br/assuntos/noticias/2025/cvm-edita-norma-que-promove-ajustes-pontuais-no-regime-facil-e-adia-sua-entrada-em-vigor), quem tem receita abaixo de R$ 500 milhões pode trocar os ITRs por um informe do semestre. Nelas, só dá para ver a correção do ano. A leitura diz quantas são.
- **A correção pode já ser pública quando a lista é gravada,** em quem entrega o ITR cedo ou fecha o exercício em outro mês. O programa não abre o ITR, e a fórmula já está congelada. A leitura diz quantas estavam num documento entregue até o dia da lista e mostra a mesma conta sem elas, só como descrição.
- **A CVM adia os prazos de todas,** como em 2020. O corte e a conta não mudam, e quem entregar depois do corte fica fora.
- **A lista atrasa.** Ela é gravada assim que der, com o mesmo programa e só com os arquivos da CVM guardados até o quinto dia útil, e o atraso é dito sempre que ela aparecer. Sem esses arquivos, aquele exercício sai dos dois braços.
- **Parte do setor financeiro entra como não financeira** (seção 9), e dever faz parte do negócio delas. Se corrigirem menos que as outras, os braços perdem acertos. Se corrigirem mais, parte do que os braços acharem vem só desse grupo. Não se sabe qual dos dois, porque isso não foi olhado. A força usada na seção 8 foi medida em listas que já tinham essas companhias. A descrição da seção 7 mostra quanto o resultado depende delas.

## 11. O lacre e o que o registro trava

Hoje, só os scripts do estudo 2 abrem as demonstrações de 2024 em diante. Depois da aprovação, o lacre abre também para dois programas, e só para eles:

- **[O da lista](../chiocca/dois_bracos/lista.py),** uma vez por ano: a DFP e o FCA daquele exercício.
- **[O da leitura](../chiocca/dois_bracos/leitura.py),** só depois de 30/04/2030 e de 30/04/2032: as DFPs e os ITRs de 2026 em diante, e os de 2024 e 2025 só para montar o histórico de republicações. Nenhum braço é medido contra as correções de 2024 e de 2025.

Os dois foram testados só com companhias inventadas. Até o registro, recusam abrir qualquer demonstração de 2024 em diante.

**Na leitura,** as listas são refeitas com os arquivos guardados, e a primeira não pede o arquivo de Roberto. Se o SHA-256 não for o registrado, nada é cruzado. A DFP de cada exercício com lista é lida das mesmas cópias que a lista usou, mesmo que a CVM mude depois a data de uma entrega. A tabela por companhia que ela grava no repositório privado não diz quem está em cada lista.

**O registro trava,** com SHA-256 e carimbo, este texto, os dois programas e os arquivos que eles usam (anexo A):

- **Oito do laboratório,** que fazem a conta. Neles, nada muda, nem um comentário, do dia do registro até a segunda leitura, depois de 30/04/2032. Ficam parados a receita dos ingredientes, o tamanho da lista, os grupos, os sorteios, a máscara e os nomes das leituras. Se um precisar de uma mudança, ela vai para um arquivo novo, e os dois braços continuam com o antigo.
- **Outros 12 do projeto,** que não estão em nenhum outro registro. Eles também param até lá.
- **A versão do Python.** Com outra, os programas recusam rodar.

## 12. Emendas, publicação e calendário

- Depois do carimbo, este texto só muda por emenda datada e aprovada por Roberto, antes de abrir o dado que ela afeta.
- O que sair diferente do escrito é desvio, e o relatório da leitura diz qual foi.
- O resultado é publicado como sair, em PT e EN, só com agregados. Uma contagem de 1 a 4 aparece como "menos de 5", e nenhuma companhia é citada.

| Quando | O quê |
| --- | --- |
| até 28/02/2027 | Roberto lê e aprova este texto junto com os dois programas |
| até 31/03/2027 | o texto e os dois programas são congelados e carimbados |
| em 7 de abril, de 2027 a 2032 | a tarefa da guarda confere se os dois repositórios estão ligados, sem guardar nada |
| em 30 de abril, de 2027 a 2032 | a guarda da DFP e do ITR no dia do corte, sem abrir |
| em 7 de maio, nos mesmos anos | a mesma guarda, depois que a CVM refaz os arquivos |
| de 03/05/2027 a 07/05/2027 | a lista de 2026 |
| em maio de 2028, 2029, 2030 e 2031 | as listas de 2027 a 2030 |
| depois de 30/04/2030 | a primeira leitura |
| depois de 30/04/2032 | a segunda leitura |

## 13. O que falta antes do registro

- **A aprovação do texto e dos dois programas,** com ou sem mudanças.
- **Juntar os dois repositórios à tarefa agendada,** na página dela. Só Roberto pode fazer isso, e sem eles a tarefa não guarda nada.
- **A frase do lacre,** que só entra no CLAUDE.md no dia do registro: "Depois do registro dos dois braços do Brasil, o lacre abre também para os dois programas dele: o da lista lê, uma vez por ano, a DFP e o FCA do exercício; o da leitura lê as DFPs e os ITRs, só depois de 30/04/2030 e de 30/04/2032."

## 14. Registro

Em branco até a aprovação: a data, o commit, o SHA-256 deste texto e dos dois programas e o carimbo.

## Anexo A. Os arquivos que o registro trava

**Os oito do laboratório.** Os quatro primeiros rodam na lista e na leitura; os outros, só na leitura.

| Arquivo | O que ele faz na conta |
| --- | --- |
| [`brasil/indice_de_pesos.py`](../chiocca/laboratorio/brasil/indice_de_pesos.py) | junta os seis ingredientes e dá a nota do índice |
| [`brasil/medida_unica.py`](../chiocca/laboratorio/brasil/medida_unica.py) | escolhe quem entra em cada lista e faz a medida, uma vez só |
| [`brasil/br_exp_003.py`](../chiocca/laboratorio/brasil/br_exp_003.py) | três dos seis ingredientes, o tamanho da lista, a taxa de acertos e o nome da leitura |
| [`eua/us_exp_006_v2.py`](../chiocca/laboratorio/eua/us_exp_006_v2.py) | o ativo médio e o crescimento das vendas e do custo |
| [`brasil/br_exp_002.py`](../chiocca/laboratorio/brasil/br_exp_002.py) | a diferença nos grupos de alavancagem, refeita em cada sorteio |
| [`brasil/br_exp_001.py`](../chiocca/laboratorio/brasil/br_exp_001.py) | troca as contagens de 1 a 4 por "menos de 5" |
| [`eua/us_exp_005.py`](../chiocca/laboratorio/eua/us_exp_005.py) | confere os dez grupos por outro caminho e calcula a diferença em cada um |
| [`eua/poder_alerta.py`](../chiocca/laboratorio/eua/poder_alerta.py) | separa os dez grupos, sorteia as companhias e calcula o erro da conta |

Eles importam mais 17 arquivos do laboratório, como a fila, as fichas e a reserva, que não fazem a conta e continuam livres. A conta só tira deles o 5 da máscara, que o registro guarda e o programa confere antes de abrir qualquer arquivo. Um teste falha se outro arquivo do laboratório entrar na conta.

**Os 12 do projeto:** `enet_guardado.py`, `formato.py`, `sem_nomes.py` e, na pasta `v2`, `acontecimentos.py`, `contexto.py`, `dados_novos.py`, `dados_novos_notas.py`, `estudo2_numeros.py`, `motivos.py`, `republicacoes.py`, `saldos_do_itr.py` e `tabelas_cvm.py`.

## Anexo B. Quem decidiu o quê, e quando

O agente escreveu este rascunho em 28/12/2026, a pedido de Roberto, com as regras que o laboratório já usava. O que não está abaixo é proposta do agente. A versão longa, com cada decisão ao lado da regra, está no [histórico do Git](https://github.com/robertochiocca/chiocca/blob/131521b686151a1851e1022722ed7c7707d70f70/docs/pre-registro-dois-bracos-rascunho.md).

| Quando | O quê |
| --- | --- |
| 26/12/2026 | Roberto deixa fora os exercícios de 2024 e 2025 e decide não baixar mais notas explicativas |
| 28/12/2026 | Roberto escolhe os dois braços, a partir do exercício de 2026, as duas leituras e o acontecimento, sem o mais largo. "Apareceu ligação" vale como leitura, nunca como "venceu" |
| 28/12/2026, à noite | Roberto dá as sete respostas abaixo e manda guardar a DFP e o ITR no dia do corte e deixar fechado o arquivo de cada lista |
| 29/12/2026 | Roberto aceita o ensaio, pede a tarefa agendada e aprova a exceção do laboratório, só para os arquivos que fazem a conta |
| 31/12/2026 | o agente cria a tarefa, e Roberto pede a conferência de 7 de abril |
| 01/01/2027 | Roberto pede a conta sem o setor financeiro, só como descrição, e mantém as companhias dos dois braços |
| 02/01/2027 | Roberto pede esta versão curta |

As sete respostas:

1. O texto continua em rascunho até a aprovação.
2. As notas podem ser lidas nas duas leituras, só para tirar o que é norma nova. É uma exceção à decisão de 26/12/2026.
3. Nada é contado em 2028, 2029 e 2031.
4. Os dois programas são escritos já. Se o texto mudar, o agente os ajusta antes de congelar.
5. A emenda de formato fica como na seção 10, e cada uma ainda passa por Roberto.
6. A frase do lacre está aceita.
7. A lista do motor v2 continua de pé, num [rascunho](pre-registro-motor-v2-2026-rascunho.md) separado. Em 29/12/2026, Roberto decidiu esperar a avaliação do estudo 2, e nada dele é registrado antes disso.
