# Rascunho do pré-registro: os dois braços do Brasil, a partir do exercício de 2026

> **Rascunho, não registrado: nada aqui está congelado nem carimbado.** Escrito pelo agente em 28/12/2026, a pedido de Roberto, que o lê até 28/02/2027 e aprova junto com os dois programas. O lacre só abre para eles depois dessa aprovação. Nenhum arquivo de demonstrações de 2024 em diante foi aberto para escrevê-lo, e nenhuma correção foi medida de novo. [English](en/two-arms-preregistration-draft.md)

O que Roberto já decidiu, em 28/12/2026:

- entram os dois braços, a partir do exercício de 2026: a versão 1 do índice, a congelada, e a demora para entregar;
- são duas leituras: depois de 30/04/2030 e depois de 30/04/2032;
- o acontecimento é a correção para menos do ano ou de um trimestre, e o mais largo não entra;
- "apareceu ligação" vale como leitura, com esse nome, e nunca como "venceu";
- as notas das correções podem ser lidas, só nas duas leituras e só para tirar o que é norma nova;
- nada é contado em 2028, 2029 e 2031;
- Roberto guarda o arquivo de cada lista sem abrir até a segunda leitura;
- a DFP e o ITR são guardados no dia do corte, 30 de abril, de 2027 a 2032, sem abrir.

O resto é proposta do agente, com as regras que o laboratório já usa. A conta das chances está na [proposta dos dois braços](laboratorio/brasil/proposta-dos-bracos.md), e o que falta decidir está na seção 13.

## 1. As perguntas

As mesmas duas para cada braço, em separado:

1. Entre companhias com alavancagem parecida, as da lista têm mais correções para menos que as outras?
2. A lista acerta mais que duas regras simples: a de quem deve mais e a de quem já se corrigiu antes?

Estar numa lista não é acusação, e corrigir um número não prova irregularidade.

## 2. As companhias e os exercícios

- **Quem entra:** as companhias não financeiras que o motor v1 avalia, com a regra do estudo 1. Elas têm a DFP, as demonstrações anuais, entregue até o corte e pelo menos um dos três sinais do v1 com valor.
- **O corte:** o último dia do quarto mês depois do fim do exercício. Para quem fecha em dezembro, é o fim de abril.
- **Os exercícios:** de 2026 a 2030, cinco listas. Os de 2024 e 2025 ficam fora (decisão de Roberto de 26/12/2026).

## 3. Os dois braços

Cada um tem a própria lista e a própria leitura, e não se junta ao outro nem a nenhum outro sinal.

- **O índice de pesos iguais, versão 1:** o [arquivo congelado](laboratorio/brasil/congelados/indice_de_pesos_aprendidos.json) pelo BR-EXP-008, com as constantes do Brasil e sem nenhum ajuste. O SHA-256 dele é `a694fe23d59992eccf60a9609409854fe02b36772e4a2f23d51bed42f8e5598c`. Os números do ano e os do ano anterior saem da mesma DFP. Se falta uma conta, o ingrediente conta zero. Sem o ativo, o lucro ou o caixa da operação, a companhia fica sem nota.
- **A demora para entregar:** os dias entre o fim do exercício e a primeira entrega da DFP. Uma versão nova da mesma DFP não muda a conta.

## 4. A lista de cada ano

- **O tamanho:** os 10% com o maior valor entre todas as avaliadas do exercício, arredondados para cima. No empate, a maior alavancagem e, depois, o menor código da CVM. Sem valor, a companhia nunca entra.
- **Quando:** nos cinco primeiros dias úteis depois do fim de abril, com uma cópia da DFP que a CVM tenha refeito depois do corte. Ela refaz os arquivos aos domingos, e a cópia de antes não traz quem entregou nos últimos dias. A primeira lista sai de 03/05/2027 a 07/05/2027, antes de 15/05/2027. É quando vencem os primeiros ITRs de 2027, as demonstrações trimestrais, que já mostram correções.
- **O que o programa lê:** a DFP e o formulário cadastral (FCA) daquele exercício, o cadastro da CVM e a taxa do CDI. Da DFP, vale a versão que era pública no corte, como nos estudos 1 e 2.
- **O que ele não faz:** não abre nenhum ITR e não compara nada. A DFP de 2026 também mostra as correções de 2025, que o estudo 2 só mede a partir de 31/05/2027. O programa usa os números do ano anterior só na conta do índice.
- **O arquivo da lista, como no estudo 2:** em formato fixo, com todas as avaliadas, o valor de cada braço, a alavancagem e quem está em cada lista. O SHA-256 dele e o dos arquivos lidos vão para o repositório, com carimbo do OpenTimestamps.
- **Quem guarda o arquivo:** só Roberto, sem abrir até a segunda leitura. A cópia sai do ambiente na mesma sessão. A primeira leitura não pede esse arquivo: o programa refaz as listas com o que está guardado da CVM e confere o SHA-256. A tabela por companhia que ela grava no repositório privado não diz quem está em cada lista. Na segunda, o arquivo pode ser aberto e comparado com a lista refeita.
- **O que sai em público:** o SHA-256 e só contagens: quantas avaliadas, quantas em cada lista, quantas sem nota do índice e quantas sem a versão do corte.

A CVM só mantém os números da última versão de cada documento. Quem entregasse de novo entre o corte e o dia da lista apagaria a versão que vale. Por isso:

- **A guarda do dia do corte:** em 30 de abril, de 2027 a 2032, a DFP e o ITR do exercício que acabou são guardados com data e SHA-256, sem abrir, mesmo que nada tenha mudado.
- **Como ela é garantida:** por um comando só, já escrito e testado com arquivos inventados (`scripts/guarda_a_coleta.sh --corte`), numa sessão agendada só para isso. A tarefa agendada foi criada em 31/12/2026, a pedido de Roberto, e guarda duas vezes por ano: em 30 de abril e em 7 de maio. Nos seis anos, o dia 7 não vem antes do domingo seguinte nem depois do último dia da lista; em 2028, é o próprio domingo, e a sessão roda no fim da tarde. Se a lista sair antes do dia 7, a sessão da lista roda o mesmo comando antes. Em 7 de abril, a pedido de Roberto (31/12/2026), ela só confere se os dois repositórios estão ligados (`--confere`) e avisa se faltar algum. Nesse dia, não guarda nada. As cópias de 10 e de 24 de abril, da coleta de cada duas semanas, ficam de reserva. Se a tarefa falhar, os dois arquivos podem ser baixados à mão até o domingo seguinte.
- **Se a versão do corte de uma DFP não estiver em nenhuma cópia:** ela é procurada no ENET, o sistema de entregas da CVM, pelo número do documento, como nos estudos 1 e 2. Se não vier, a companhia sai daquele exercício nos dois braços, antes de a lista ser feita, e só a contagem é publicada. Nenhuma outra versão entra no lugar.
- **Se a que falta só serve à leitura:** sem a de um ITR, aquele trimestre não é comparado; sem a da DFP do exercício seguinte, nem no ENET, a correção do ano não dá para ver. O resto continua valendo.
- **O que nenhuma cópia cobre:** quem entrega depois do último domingo antes do corte e entrega de novo entre o corte e o domingo seguinte. E quem fecha o exercício em outro mês tem o corte em outro dia, e depende das cópias de cada duas semanas. Nos dois casos, resta procurar a DFP no ENET.

## 5. O acontecimento

A correção para menos do ano ou de um trimestre, como no BR-EXP-008 e em [dados-novos.md](dados-novos.md):

- **Do ano:** a DFP do exercício seguinte mostra, para este ano, um lucro ou um patrimônio diferente do que era público no corte.
- **De um trimestre:** o ITR do mesmo trimestre do ano seguinte mostra a mesma coisa, em pelo menos um dos três trimestres.
- **O tamanho:** a diferença passa de R$ 1.000 e de 1% do ativo total, e o lucro ou o patrimônio diminui. Não contam a correção que só aumenta nem o erro de escala, em que os números mudam exatamente mil vezes.
- **Norma nova não conta:** a correção feita só por norma ou política contábil nova sai, pela [regra dos motivos](regra-dos-motivos.md). Quem tem a do ano e a de um trimestre só sai se as duas forem assim.
- **Como os motivos são lidos:** o agente lê as notas explicativas só nas duas leituras e só para isso. É a exceção que Roberto aprovou à decisão de 26/12/2026, de não baixar mais notas. São cerca de 100 casos na primeira leitura e de 150 até a segunda, se a proporção de 2010 a 2016 se repetir: naqueles anos, 32 das 171 correções eram só norma nova. Os motivos ficam registrados em público, pelo SHA-256, antes de cruzar qualquer coisa com as listas. Se menos de 80% dos casos puderem ser lidos, nas correções do ano ou nas de um trimestre, nenhum sai. O que a primeira leitura classificou não muda na segunda.
- **Até quando:** vale o que era público no corte do exercício seguinte. Para a lista de 2026, é 30/04/2028.
- **Quem não dá para ver:** sem a DFP e sem nenhum ITR do ano seguinte, a companhia sai da conta, e o lugar dela na lista continua gasto.

Nas contas de 2010 a 2022, dos trimestres só existia a última versão que a CVM mantém. Agora as cópias são guardadas, e vale a que era pública em cada corte. Assim, quem corrige um trimestre entregando o mesmo ITR de novo também aparece.

## 6. As duas leituras

- **A primeira,** depois de 30/04/2030, com as listas de 2026 a 2028.
- **A segunda,** depois de 30/04/2032, com as de 2026 a 2030.

Cada leitura tem três passos, nesta ordem: achar as correções, sem olhar quem está em cada lista; ler as notas e registrar os motivos; e cruzar com as listas, uma vez só.

Em cada uma, cada braço recebe um destes nomes:

- **"Apareceu ligação":** entre companhias com alavancagem parecida, as da lista têm mais correções que as outras, e a diferença é de pelo menos 2,16 vezes o erro da conta.
- **"Venceu":** isso, e a lista acerta mais que a regra boba e mais que o histórico de republicações. Nas duas comparações, o percentil 1,5 da diferença fica acima de zero.
- **"Não apareceu ligação":** em qualquer outro caso.

O que cada nome faz:

- "Apareceu ligação" é publicada com esse nome, nunca como vitória, e não muda nada no produto.
- Só "venceu" faz o agente propor um sinal novo, que ainda teria de passar pela [política de sinais](politica-de-sinais.md).
- O que a primeira leitura der vale, e a segunda não desfaz. A segunda ainda pode dar um nome melhor.
- Nenhuma leitura muda o v1, o v2 nem o estudo 2.

## 7. As contas

- **A diferença:** as companhias de cada exercício são divididas em dez grupos pela alavancagem. Juntando os exercícios, em cada grupo entra a taxa de correções das que estão na lista menos a das outras. Depois vem a média dos dez, pelo número de companhias. Quem não tem a alavancagem fica fora desta conta.
- **O erro da conta:** o desvio-padrão dessa diferença em 10.000 sorteios das companhias, com reposição, cada uma com todos os seus exercícios (bootstrap por companhia). Os grupos são refeitos em cada sorteio. A semente é 20300430.
- **A regra boba:** os 10% com a maior alavancagem, (ativo total − patrimônio líquido) ÷ ativo total.
- **O histórico de republicações:** primeiro quem já tinha corrigido um exercício ou um trimestre anterior, para mais ou para menos, pelo que era visível no corte. Depois, a maior alavancagem. Vale qualquer correção desde 2010, ou desde 2011 nos trimestres, mesmo de um ano em que a companhia não foi avaliada. Dos trimestres de antes de 2026, só há a última versão. Essa lista só é montada na leitura, com as cópias da época. Montá-la em maio de 2027 mostraria as correções de 2025 antes da hora.
- **A comparação:** de cada lista, quantas companhias tiveram a correção ÷ quantas dá para ver. A diferença entre o braço e cada regra é refeita nos mesmos sorteios.
- **De onde vem o 2,16:** com dois braços e uma leitura só, o corte é 1,96. Com duas leituras, 2,16 mantém o mesmo erro, com três quintos das listas na primeira (a conta de Pocock, 1977). O percentil desce de 2,5 para 1,5 pela mesma razão. Assim, a chance de dizer que há ligação sem haver fica em até cerca de 5%, somando os dois braços e as duas leituras.
- **As funções** são as do BR-EXP-003 e do BR-EXP-006, sem mudar nenhuma linha.
- **Sem o setor financeiro, só como descrição:** nas duas leituras, a mesma conta é refeita sem as companhias do setor financeiro que entram como não financeiras. São as de bancos, intermediação financeira, arrendamento mercantil, seguradoras e corretoras, crédito imobiliário, securitização de recebíveis, factoring e bolsas de valores/mercadorias e futuros, com as holdings de cada um. O setor é o do FCA que valia no corte ou, sem ele, o do cadastro da CVM. As listas são montadas de novo, com 10% das que ficam. Isso não decide nada: as companhias dos dois braços e os nomes da seção 6 continuam os mesmos. Se a diferença para a conta principal deixar achar um número de 1 a 4, sai só se cada condição passou.

## 8. A chance de cada leitura

As chances são as da simulação da proposta. Ela supõe 4,72% de correções e a mesma força vista nos trimestres de 2018 a 2022: 2,4 vezes a chance das outras na lista da demora e 1,8 vez na do índice.

| Leitura | Depois de | Correções esperadas | Demora: apareceu ligação | Demora: venceu | Índice: apareceu ligação | Índice: venceu |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| A primeira, com 3 listas | 30/04/2030 | 80 | 64% | 3% a 7% | 21% a 25% | 0% a 1% |
| Uma das duas, com 5 listas | 30/04/2032 | 122 | 88% a 89% | 7% a 18% | 42% a 45% | 0% a 3% |

- **Se não houver ligação,** cada braço diria que há em 0% a 1% das vezes.
- **"Venceu" é raro mesmo para um braço bom.** Não vencer não prova que ele não funciona.
- **Se em 2032 não aparecer ligação na demora,** o mais provável é que ela seja mais fraca do que 2018 a 2022 fez parecer.

## 9. O que já se sabia em 28/12/2026

- **No Brasil, de 2018 a 2022:** no [BR-EXP-006](laboratorio/brasil/relatorios/BR-EXP-006-v2.md), a demora acertou 13 das 71 correções de trimestres em 195 alertas, e o índice, 11 em 214. Um sorteio acertaria 6,0 e 6,6. Nenhum dos dois passou, e os dois vieram para este teste depois disso. Por isso aqueles exercícios não valem como prova.
- **Nos EUA, de 2018 a 2024:** no [US-EXP-011](laboratorio/relatorios/US-EXP-011-v1.md), o índice acertou 68 das 309 positivas, a alavancagem acertou 56, e a leitura foi "não acrescenta".
- **De 2024 em diante, no Brasil:** o agente guarda as cópias da CVM sem abrir. Só os scripts das listas do estudo 2 abriram as DFPs de 2024 e de 2025.

## 10. Problemas que dá para prever

- **A demonstração do resultado muda de formato.** A [Resolução CVM 237](https://conteudo.cvm.gov.br/export/sites/cvm/legislacao/resolucoes/anexos/200/resol237.pdf) tornou o CPC 51 (IFRS 18) obrigatório nos exercícios iniciados a partir de 01/01/2027. As contas de juros e de receita financeira do índice podem mudar de lugar. A lista de 2026 ainda sai no formato antigo; as outras quatro e as duas leituras, no novo. Em 28/12/2026, o agente não achou o formulário novo publicado. A regra:
  - antes de gravar a lista do ano, uma emenda de formato, aprovada por Roberto, diz qual conta nova corresponde a cada antiga;
  - ela é feita com o plano de contas da CVM, sem abrir os valores de nenhuma companhia;
  - a fórmula não muda, e a conta sem correspondente fica ausente.
- **Uma norma nova muda os números de 2028.** A [IFRS 20](https://www.ifrs.org/content/dam/ifrs/project/rate-regulated-activities/standard/iasb-ifrs20-projectsummary.pdf), de ativos e passivos regulatórios, vale a partir de 2029 e pede o ano anterior refeito. Se o Brasil a adotar na mesma data, companhias de energia, por exemplo, podem mudar os números de 2028 sem ter errado. É o que a regra dos motivos tira da conta.
- **Algumas companhias podem deixar de entregar o ITR.** Pela [Resolução CVM 232](https://conteudo.cvm.gov.br/export/sites/cvm/legislacao/resolucoes/anexos/200/resol232.pdf), [em vigor desde 16/03/2026](https://www.gov.br/cvm/pt-br/assuntos/noticias/2025/cvm-edita-norma-que-promove-ajustes-pontuais-no-regime-facil-e-adia-sua-entrada-em-vigor), quem tem receita abaixo de R$ 500 milhões pode trocar os ITRs por um informe do semestre. Nelas, só dá para ver a correção do ano. A leitura diz quantas são.
- **A correção pode já ser pública quando a lista é gravada,** em quem entrega o ITR cedo ou fecha o exercício em outro mês. O programa não abre o ITR, e a fórmula já está congelada. Conta como já pública a que está num documento entregue até o dia da lista. A leitura diz quantas são e mostra a mesma conta sem elas, só como descrição.
- **A CVM adia os prazos de todas,** como em 2020. O corte e a conta não mudam, e quem entregar depois do corte fica fora.
- **A lista atrasa.** Ela é gravada assim que der, com o mesmo programa e só com os arquivos da CVM guardados até o quinto dia útil, e o atraso é dito sempre que ela aparecer. Sem esses arquivos, aquele exercício sai dos dois braços.
- **Parte do setor financeiro entra como não financeira.** São companhias com o plano de contas comum, na maioria securitizadoras, e dever faz parte do negócio delas. De 2010 a 2023, são 503 das 6.710 empresa-anos de não financeiras avaliadas. O receio era que enchessem a lista da regra boba. A [contagem de 2018 a 2022](dois_bracos_setor_financeiro.json) mostra que não: elas pesam mais nas listas dos dois braços. Nenhuma correção foi lida. A parte delas:
  - das avaliadas: 216 de 2.640 (8,2%);
  - da lista da regra boba: 13 de 266 (4,9%);
  - da lista do índice: 42 de 266 (15,8%);
  - da lista da demora: 61 de 266 (22,9%).

  Na mediana, a alavancagem delas é de 71,0%, contra 66,1% das outras. O grupo encolheu no fim: 52 em 2020 e 22 em 2023.

  Se elas corrigirem menos que as outras, os braços perdem acertos. Se corrigirem mais, parte do que os braços acharem vem só desse grupo. Não se sabe qual dos dois, porque isso não foi olhado. A força usada na seção 8 foi medida em listas que já tinham essas companhias. Nada muda nas listas nem na leitura que decide, e a descrição da seção 7 mostra quanto o resultado depende delas.

## 11. O lacre

Hoje, só os scripts do estudo 2 abrem as demonstrações de 2024 em diante. Depois da aprovação, o lacre abre também para dois programas, e só para eles:

- **O da lista,** uma vez por ano: a DFP e o FCA daquele exercício.
- **O da leitura,** só depois de 30/04/2030 e de 30/04/2032: as DFPs e os ITRs de 2026 em diante, e os de 2024 e 2025 só para montar o histórico de republicações. Nenhum braço é medido contra as correções de 2024 e de 2025.

Os dois já existem, [o da lista](../chiocca/dois_bracos/lista.py) e [o da leitura](../chiocca/dois_bracos/leitura.py), e foram testados só com companhias inventadas. Nada está congelado: até o registro, os dois recusam abrir qualquer demonstração de 2024 em diante. Eles são congelados junto com este texto, com SHA-256 e carimbo. Na leitura, o programa da lista roda de novo com os arquivos guardados. Se o SHA-256 não for o registrado, nada é cruzado. A DFP de cada exercício com lista é lida das mesmas cópias que a lista usou: se a CVM mudar depois a data de uma entrega, a versão continua a mesma.

**Os arquivos do laboratório que serão congelados** (exceção aprovada por Roberto em 29/12/2026): a conta dos dois braços mora em oito arquivos do laboratório. No dia do registro, os oito são congelados, e só eles.

| Arquivo | O que ele faz na conta | Na lista | Na leitura |
| --- | --- | --- | --- |
| [`brasil/indice_de_pesos.py`](../chiocca/laboratorio/brasil/indice_de_pesos.py) | junta os seis ingredientes e dá a nota do índice | sim | sim |
| [`brasil/medida_unica.py`](../chiocca/laboratorio/brasil/medida_unica.py) | escolhe quem entra em cada lista e faz a medida, uma vez só | sim | sim |
| [`brasil/br_exp_003.py`](../chiocca/laboratorio/brasil/br_exp_003.py) | calcula três dos seis ingredientes, o tamanho da lista e a taxa de acertos, e dá o nome da leitura | sim | sim |
| [`eua/us_exp_006_v2.py`](../chiocca/laboratorio/eua/us_exp_006_v2.py) | calcula o ativo médio e o crescimento das vendas e do custo | sim | sim |
| [`brasil/br_exp_002.py`](../chiocca/laboratorio/brasil/br_exp_002.py) | calcula a diferença nos grupos de alavancagem e refaz a conta em cada sorteio | não | sim |
| [`brasil/br_exp_001.py`](../chiocca/laboratorio/brasil/br_exp_001.py) | troca as contagens de 1 a 4 por "menos de 5" | não | sim |
| [`eua/us_exp_005.py`](../chiocca/laboratorio/eua/us_exp_005.py) | confere os dez grupos por outro caminho e calcula a diferença em cada um | não | sim |
| [`eua/poder_alerta.py`](../chiocca/laboratorio/eua/poder_alerta.py) | separa os dez grupos, sorteia as companhias e calcula o erro da conta | não | sim |

- **O que para de mudar:** nesses oito arquivos, nada muda, nem um comentário, do dia do registro até a segunda leitura, depois de 30/04/2032. Ficam parados a receita dos ingredientes, o tamanho da lista, os grupos, os sorteios, a máscara e os nomes das leituras.
- **O que isso trava:** nenhum trabalho previsto. Os oito são de experimentos que já rodaram, e os três da pasta dos EUA já entrariam no registro da confirmação dos EUA.
- **O que travaria, e como foi contornado:** os oito importam mais 17 arquivos do laboratório, como a fila, as fichas e a reserva, que os experimentos novos precisam mudar. Eles não fazem a conta e ficam fora deste registro. O único valor que a conta tira deles é o 5 da máscara: o registro guarda esse valor, e o programa o confere antes de abrir qualquer arquivo. Um teste roda os dois programas com companhias inventadas e falha se outro arquivo do laboratório entrar na conta.
- **Se um dos oito precisar de uma mudança:** ela vai para um arquivo novo, e os dois braços continuam com o antigo.
- **O registro da confirmação dos EUA é outro.** Pela decisão de Roberto de 31/12/2026, ele congela só o que faz a conta dele e a reserva dos EUA: 10 arquivos do laboratório, 6 deles entre esses 17. A fila, as fichas e a reserva do Brasil ficam livres nos dois.

**O ensaio:** em 29/12/2026, o programa da lista rodou nos exercícios de 2018 a 2022, sem ler nenhuma correção. As listas dos dois braços saíram iguais às do BR-EXP-006, companhia por companhia, nos cinco exercícios: 2.640 empresa-anos e 266 lugares em cada lista ([resultado](dois_bracos_ensaio.json)). O ensaio não alcança o que só existe a partir de 2027, que é achar a versão do corte entre as cópias guardadas antes e depois dele. Isso está nos testes, com arquivos inventados.

Em 2028, 2029 e 2031, nada é contado nem descrito.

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

## 13. O que Roberto respondeu, e o que falta

As sete respostas, de 28/12/2026, à noite:

1. O texto continua em rascunho. Roberto o lê até 28/02/2027 e aprova junto com os programas.
2. As notas das correções podem ser lidas, só nas duas leituras e só para tirar o que é norma nova.
3. Nada é contado em 2028, 2029 e 2031.
4. Os dois programas são escritos já, pelo texto como está. Se Roberto mudar algo na leitura, o agente ajusta antes de congelar.
5. A emenda de formato fica como está na seção 10, e cada uma ainda passa por Roberto.
6. A frase do lacre está aceita e só entra no CLAUDE.md no dia do registro: "Depois do registro dos dois braços do Brasil, o lacre abre também para os dois programas dele: o da lista lê, uma vez por ano, a DFP e o FCA do exercício; o da leitura lê as DFPs e os ITRs, só depois de 30/04/2030 e de 30/04/2032."
7. A lista do motor v2 continua de pé, com um pré-registro curto e separado, com as mesmas datas, o mesmo acontecimento e as mesmas duas leituras. O [rascunho dele](pre-registro-motor-v2-2026-rascunho.md) foi escrito; em 29/12/2026, Roberto decidiu esperar a avaliação do estudo 2, e nada dele é registrado antes disso.

Em 29/12/2026, Roberto aceitou o ensaio da seção 11, pediu a tarefa agendada da seção 4 e aprovou a exceção do laboratório, só para os arquivos que fazem a conta (seção 11).

Em 01/01/2027, Roberto pediu a conta sem o setor financeiro, só como descrição, e manteve as companhias dos dois braços (seções 7 e 10).

O que falta:

- **A aprovação do texto e dos dois programas,** com ou sem mudanças.
- **Juntar os dois repositórios à tarefa agendada** (seção 4), na página dela. Só Roberto pode fazer isso, e sem eles a tarefa não guarda nada.

## 14. Registro

Em branco até a aprovação: a data, o commit, o SHA-256 deste texto e dos dois programas e o carimbo.
