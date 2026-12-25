# A regra dos motivos

> Escrita e enviada em 25/12/2026, antes de ler o motivo de qualquer caso. Vale para as fichas BR-EXP-006, BR-EXP-007 e BR-EXP-008 do laboratório do Brasil. Depois de enviada, não muda.

Duas perguntas, de duas mensagens de Roberto de 25/12/2026:

1. Por que a companhia entregou a mesma DFP de novo?
2. Por que o número do ano anterior apareceu corrigido no documento seguinte?

As respostas separam o que pode ser um problema do que é só forma ou só uma norma nova. Nenhum sinal, alerta ou ingrediente dessas companhias é calculado nem olhado antes de a leitura acabar.

## 1. A DFP entregue de novo (BR-EXP-007)

**Os casos.** As empresa-anos avaliadas no estudo 1, de 2012 a 2022, com uma versão nova da DFP nos 12 meses depois do corte, como em [dados novos](dados-novos.md). Se houve mais de uma versão nova nesse prazo, todas são lidas.

**O que é lido.** O campo "Motivo de Reapresentação", que o site da CVM (ENET) mostra no alto do documento.

**As três classes.**

- **Muda número, nota ou relatório do auditor.** O motivo diz que mudou, entrou ou foi trocado um número, uma demonstração, uma nota explicativa ou o relatório do auditor. Basta um deles, mesmo que o motivo cite também coisa de forma.
- **Só forma.** O motivo diz o que mudou, e nada disso está na primeira classe: assinatura, declaração, anexo, proposta ou dado cadastral. Contam como anexo o relatório da administração, o comentário do desempenho e os pareceres do conselho fiscal e do comitê de auditoria. Contam como dado cadastral a composição do capital, os proventos e a identificação da companhia ou do auditor. A nota ou o relatório do auditor reenviado só por falta de assinatura ou por defeito do arquivo também é forma, se o motivo disser isso.
- **Motivo não declarado.** O campo está vazio ou não diz o que mudou. "Atendimento a ofício da CVM", "reapresentação espontânea" e "correção", sem mais nada, ficam aqui.

**Na dúvida,** vale a classe que continua contando: entre a primeira e a segunda, a primeira; entre a segunda e a terceira, a terceira.

**Com mais de uma versão nova,** basta uma da primeira classe para o caso ser dela. Senão, basta uma sem motivo declarado para o caso ser da terceira. Só é "só forma" o caso em que todas são.

**O que muda.** Só a classe "só forma" deixa de contar como problema no documento, na escolha e na medida. Se o caso também teve outra das cinco coisas do desfecho, ele continua contando por ela.

**Os 80%.** Um caso conta como lido e classificado quando o site abriu o documento, o campo estava lá e o caso recebeu uma das três classes, inclusive a de motivo não declarado. Se isso valer para menos de 80% dos casos, a DFP entregue de novo sai inteira do desfecho, nos dois períodos. A parte dos casos com o motivo declarado é publicada ao lado.

## 2. O número corrigido (BR-EXP-006 e BR-EXP-008)

**Os casos.** Três conjuntos, todos de empresa-anos avaliadas no estudo 1:

- as quedas na republicação anual dos exercícios de 2010 a 2016;
- os trimestres reapresentados para menos dos exercícios de 2011 a 2016;
- os trimestres reapresentados para menos dos exercícios de 2018 a 2022.

**O que é lido.** As notas explicativas do documento que trouxe o número corrigido. Na republicação anual, é a DFP do exercício seguinte, na versão usada na contagem. No trimestre, é o ITR do mesmo trimestre do ano seguinte, na versão que a CVM guarda. Se mais de um trimestre do exercício caiu, lê-se o primeiro deles.

**As quatro classes.**

- **Norma ou política contábil nova.** A nota diz que o número do período anterior foi refeito porque a companhia passou a usar uma norma nova (pronunciamento, interpretação, lei ou regra de regulador) ou trocou de política ou de critério contábil.
- **Correção de erro.** A nota diz que o número estava errado, ou que a mudança corrige um erro.
- **Outro motivo.** A nota dá outra razão: por exemplo, reorganização societária, compra ou venda de negócio, operação descontinuada ou o fim da conta do preço de uma aquisição.
- **Não declarado.** A nota foi lida e não diz por que o número mudou, ou nem diz que mudou.

**O motivo que conta** é o que a nota liga à mudança do lucro ou do patrimônio do período anterior. Trocar um valor de uma conta para outra, sem mudar nenhum dos dois, só conta quando é a única razão dada, e aí é "outro motivo".

**Com mais de um motivo:** havendo erro, é "correção de erro"; sem erro, mas com outra razão além da norma, é "outro motivo". Só fica em "norma ou política contábil nova" o caso em que a nota só dá esse motivo.

**Na dúvida,** vale a classe que continua contando como acontecimento.

**O que muda.** Só "norma ou política contábil nova" deixa de contar como acontecimento, com a mesma regra nos três usos: o aprendizado (BR-EXP-008), a escolha e a medida (BR-EXP-006). A empresa-ano continua na conta, sem o acontecimento. No aprendizado, quem tem a queda anual e o trimestre só deixa de contar se os dois forem dessa classe.

**Os 80%.** Um caso conta como lido e classificado quando as notas foram baixadas, o texto pôde ser extraído e lido, e o caso recebeu uma das quatro classes, inclusive a de não declarado. Se isso valer para menos de 80% dos casos em qualquer um dos três conjuntos, a classificação não é usada em nenhum. Aí o exercício de 2012 sai inteiro do aprendizado e da escolha, e a medida fica como estava. A parte dos casos com o motivo declarado é publicada ao lado.

## 3. Como se lê

- Um programa (`chiocca/v2/motivos.py`) acha nas notas os trechos com palavras de correção e mostra cada um com a página. O agente de IA lê esses trechos, põe o caso numa classe e guarda o trecho literal, a página e o número do documento. Ele só organiza o que o texto diz.
- O mesmo programa classifica os mesmos textos só por palavras. Isso não decide nada: serve para contar em quantos casos as duas leituras concordam.
- Os documentos, as páginas e a tabela com os trechos ficam no repositório privado, no mesmo dia, porque podem trazer nomes de pessoas. No público saem só contagens por classe e por exercício, com a máscara: 0 aparece como 0, e de 1 a 4, como "menos de 5".
- **Limite:** a leitura vê um documento por caso. Um motivo explicado em outro documento, ou com palavras fora da lista do programa, aparece como não declarado.
- **O que já se tinha visto:** para achar o campo no site, o agente abriu alguns documentos de companhias fora dos casos. Num deles leu o motivo: "Retificação do Relatório da Administração".
