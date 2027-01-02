# O que mudou na versão curta da confirmação dos EUA

> Roberto pediu, em 01/01/2027, uma versão do [rascunho da confirmação](pre-registro-confirmacao-eua-rascunho.md) perto da metade do tamanho, com a lista do que foi movido e do que foi cortado. **Nenhuma regra, número, data, corte ou decisão mudou.** A versão longa continua no [histórico do Git](https://github.com/robertochiocca/chiocca/blob/d9cf38a3230d01e8c266e354820b908d0181c5a9/docs/pre-registro-confirmacao-eua-rascunho.md). Os números de seção abaixo são os dela, salvo na coluna "Ficou em", que traz os da versão curta.

Um teste compara as duas versões, em PT e EN. Cada número, data e nome de código da versão longa tem de estar no texto curto, na [lista de verificação](confirmacao-eua-congelamento.md) ou nesta lista. E o texto curto não pode trazer nenhum que a longa não tinha, salvo as datas dos dois pedidos de Roberto e os links novos.

O teste confere números e nomes, e não frases. Por isso, quem revisar deve ler as tabelas abaixo com a versão longa ao lado.

## 1. O que é novo

- **A primeira seção,** "O que Roberto aprova ao assinar". Ela só repete, em dez linhas, regras das outras seções.
- **Dois nomes curtos na seção 1.3:** "DR simples" e "com intervalo", para não repetir a mesma frase em cada descrição.
- **O resto** é o texto antigo em frases mais curtas ou em tabela.
- **Duas frases voltaram em 02/01/2027, a pedido de Roberto:** na explicação (i) da seção 1.1, a sobra que talvez nem esteja na simulação; e, na 1.3, o US-EXP-009, que já mediu as secundárias nos decis de ROA e de crescimento. As linhas delas na seção 4 dizem só o que ficou de fora.

## 2. O que foi movido

A lista de verificação não é registrada nem congelada. Nenhuma regra da conta foi para lá: só o que descreve o código e o que é feito antes do registro.

| O quê | De onde | Ficou em | Motivo |
| --- | --- | --- | --- |
| Quem decidiu o quê e quando: o aviso do começo, cada "(decisão de Roberto de …)", a seção 10 e a linha de 26/02/2027 do calendário | todas as seções | anexo B | é a história, que Roberto pediu no fim |
| A frase corrigida sobre o erro das secundárias, com a original | 1.2 | anexo B | é história; a regra que vale está na tabela da 1.2 |
| A tabela dos arquivos citados, com o commit e o SHA-256 | 4 | anexo A | serve para conferir, e não para ler |
| Quais são os três arquivos citados pelo commit atual | 4 | anexo A | idem |
| A diferença desses três arquivos e o teste que os compara | anexo A | lista de verificação, seção 6 | detalhe do código |
| O que faz cada um dos dez arquivos do laboratório que entram e dos oito que saem, o teste deles, como a reserva fica protegida e o que isso custa | 4.1 | lista de verificação, seção 6; os nomes dos dez estão também no anexo A | detalhe do código |
| O ensaio: os exercícios de cada análise, as datas, as planejadas, a comparação, as saídas e a referência de cobertura | 9.3 | lista de verificação, seção 7 | é feito antes do registro e não é evidência |
| O jackknife não está no ensaio guardado | 1.3 | lista de verificação, seção 7 | idem |
| A lista dos casos montados à mão do CI | 9.3 | lista de verificação, seção 7 | detalhe do código |
| A tabela dos cortes e das janelas | 2 | seção 8, junto com o calendário | eram duas tabelas com as mesmas datas |
| O registro de desvios criado vazio no congelamento | 6 | já estava na lista de verificação, seções 1 e 4 | estava nos dois |
| Os motivos dos três arquivos versionados, o módulo do registro, o teste do congelamento, o cliente falso e a exceção da barreira do pacote | 9.2 | já estavam na lista de verificação, seções 1 a 3; no texto ficou para que serve cada arquivo | estavam nos dois |
| As referências | 11 | seção 10 | a seção 10 antiga virou o anexo B |

## 3. O que era repetido e agora é dito uma vez

| O quê | Ficou em |
| --- | --- |
| As funções são chamadas sem mudar nenhuma linha | seção 4 |
| Só descrição: não decide nada e não muda as fronteiras | começo da seção 1.3 |
| O ensaio do commit a congelar cobre as mudanças | seção 9.3 |
| A correção de escala divide a z da intermediária e a da final | seção 1.1 |
| As 10.000 reamostragens | seção 1.1 |
| As secundárias não têm fator | seção 1.2 |
| A máscara de 1 a 4 | seção 0 |
| Nenhuma limitação é testada nem muda as perguntas | começo da seção 7 |
| Nenhuma tag entra no lugar de outra | seções 4 e 5 |
| O jackknife mostra se um só exercício carrega o resultado (era também um segundo motivo para não haver tabela ano a ano) | seção 1.3 |
| Se a principal já parou, na final ela só é descrita | seção 1.1 |
| As secundárias só são testadas na final, e as leituras anuais só descrevem | seções 1.2 e 1.3 |

## 4. O que foi cortado

| O quê | De onde | Motivo |
| --- | --- | --- |
| As letras (a) a (g) dos títulos | títulos | confundiam com os itens (a) a (j) das limitações |
| O parágrafo "Base", com os endereços das seções 4, 6, 8 e 10 do laboratório e da pasta `docs/laboratorio/resultados/` | começo | os documentos e o commit do estudo estão na seção 0 |
| Os exemplos do que já é público: os 10-K do exercício de 2025 já entregues e os 8-K depois de 30/04/2026 | 0 | a regra não depende deles |
| "A máscara protege células pequenas" | 0 | é o que a regra da máscara faz |
| Como a simulação sorteia: as companhias com reposição e, depois, o desfecho dentro de cada exercício e decil, guardando o número de positivas de cada exercício | 1.1 | é o detalhe da explicação (i); a conclusão dela está no texto |
| A correção de escala é usada "pelo mesmo motivo do artigo" | 1.1 | o motivo continua: não gerar falso positivo |
| "O efeito de 2025 em diante pode ser outro" | 1.1 | o texto já diz "sem valor de previsão" |
| O motivo do jackknife: a correção de escala pode não medir a dependência entre companhias | 1.3 | está na explicação (i) da seção 1.1 |
| Uma parte do motivo das secundárias nos decis de ROA e de crescimento: se uma delas passar em 2031, a primeira pergunta de quem ler será se a ligação é só desempenho | 1.3 | ficou a versão curta: "para ver se a ligação é só desempenho"; o resto do motivo está no texto |
| A nota de que a mudança na amostra pode não estar na exclusão (4) nem na (5), porque uma das versões pode ser avaliada só pelo Benford | 1.3 | explica a contagem, e não muda o que é contado |
| "As duas variáveis que a literatura dos accruals anormais controla" | 1.3 | as duas citações continuam |
| "Esta descrição troca a suposição por uma medida" | 1.3 | o item (b) da seção 7 aponta para a medida |
| Os nomes internos `alerta_mscore`, `alerta_dpo`, `alerta_juro` e `calculo.teste_c1` | 1.3 | estão no código |
| A fórmula geral das datas: os cortes do exercício t vão de 31/05/t a 30/04/(t+1), a última janela fecha em 30/04/(t+2), e os trimestres vão até o segundo do ano seguinte ao último exercício | 2 | a tabela da seção 8 traz cada data |
| Os endereços das seções 3.2 e 3.3 e da regra (iii) do estudo | 2 e 7 | a seção 0 aponta para as seções 3 a 5 do estudo |
| A comparação com a fronteira de Pocock | 3 | está na seção 10 do laboratório; o texto diz que ela não é usada |
| "Cobertura muito acima da planejada" | 3 | explicava o 0,95, que continua |
| A comparação da conferência de formato com a do estudo, e a palavra "metadados" | 5, itens 3 e 4 | o texto diz o que é lido |
| O motivo de testar com a fração abaixo de 0,30: a fronteira é alta e gasta pouco alfa | 5, item 6 | a regra continua |
| De onde veio o limite de 0,0565: o teste sintético do ensaio | 5, item 6 | é história; o limite e a regra continuam |
| Como a contagem do item (a) é feita: pela origem do passivo total que o mapa devolve | 7 | detalhe do código; a contagem continua |
| O desvio do item (d) não toca o episódio do 8-K com o item 4.02 | 7 | o texto diz onde o desvio estava |
| No item (e): o 8-K é "um documento público", e as republicações sem 8-K ficam de fora | 7 | a última está na seção 5 do estudo, apontada na seção 0 |
| "Uma empresa-ano sem o desfecho não é uma empresa-ano sem problema" | 7, item (f) | o título do item já diz |
| De onde vem a fórmula do TATA: Beneish, Lee e Nichols (2013), pela seção 4.1 do pré-registro do estudo 1 | 7, item (h) | a fórmula, o arquivo e a função continuam |
| "O mesmo mecanismo que o artigo descreve para os accruals" | 7, item (h) | continua dito que a leitura é nossa |
| A leitura de "com números das contas" como alguma conta, e não todas | 7, item (i) | está no [registro de achados](auditoria/registro-de-achados.md), EUA-19; o texto traz a regra com as palavras dela |
| O dia da semana de 26/02/2027, o prazo para escolher as secundárias | 8 | a escolha foi feita antes, em 07/12/2026 (anexo B) |
| A lista das funções reaproveitadas: `estudo.le_trimestre`, `estudo.versoes`, `estudo.empresa_anos`, `estudo.episodios` e `estudo.desfecho`, e os módulos `us_exp_005`, `poder_r2a`, `poder_alerta`, `us_exp_006_v2`, `us_exp_008`, `poder_sequencial`, `procedencia` e `reserva` | 9.1 | o código já existe, e os arquivos estão no anexo A |
| A constante `fsds.TRIMESTRES` e a conferência da leitura nova no `submissions.zip` do cálculo único, fora do CI | 9.2 | detalhe do código; o teste continua |
| A comparação de Le et al. (2026) com esta confirmação, que é escrita antes de abrir os dados | 11 | ficou o que importa: os exercícios deles já tinham acontecido |
