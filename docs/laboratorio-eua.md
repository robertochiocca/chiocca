# Laboratório dos EUA: proposta aprovada (portão 3)

> Redirecionada por Roberto em 30/11/2026 para a validação empírica (seção 9), com a nova ordem da fila (seção 7) e o plano da confirmação (seção 10). Aprovada por Roberto em 30/11/2026, com quatro acréscimos: a reserva de dados para um teste confirmatório futuro, os grupos pequenos, um experimento por vez e o repositório privado só neste ambiente. Eles entram nas seções 1, 2, 4 e 7, e as decisões estão na seção 8. O portão 4 implementa só a estrutura comum; nenhum experimento roda antes de a ficha dele ser aprovada. Todo experimento daqui é exploratório e leva o rótulo "exploratório, não registrado". Nenhum muda o resultado registrado do estudo dos EUA nem as três ressalvas documentadas ao lado dele (EUA-01, EUA-02 e EUA-06e).

## 1. O que o laboratório é, e o que não é

- **Mesmos dados do teste confirmatório.** Os experimentos usam os dados do cálculo único de 29/11/2026, então não confirmam nada.
- **Dados reservados para um teste confirmatório futuro (acréscimo a).** O laboratório só lê:
  - os exercícios de 2011 a 2024 (o exercício é o ano da data de referência, como no estudo); 2009 e 2010 só para os AAERs, como na seção 8 do pré-registro dos EUA;
  - os 8-K entregues até 30/04/2026, o horizonte registrado;
  - os 10-Q e 10-Q/A de exercícios de 2011 a 2024, só para o R5 do US-EXP-006 (extensão aprovada por Roberto em 30/11/2026).

  Nenhum 10-K, 10-K/A, 10-Q ou 10-Q/A de exercício de 2025 em diante e nenhum 8-K posterior a 30/04/2026 é lido, nem do `submissions.zip` de 29/11/2026: o filtro vem antes da leitura (seção 4). Nenhum trimestre novo dos Financial Statement Data Sets é baixado. Um teste confere tudo isso. Qualquer hipótese que sair do laboratório só vira teste num pré-registro novo, com esses dados reservados.
- **O rótulo é uma declaração, não um problema confirmado.** O desfecho é o 8-K com o item 4.02: a ausência dele não prova ausência de problema, e uma taxa de alerta não é taxa de falso positivo sem um rótulo adequado. Nada é chamado de fraude.
- **Os EUA não valem automaticamente para o Brasil.** Nada do laboratório muda os estudos brasileiros, os motores congelados ou o produto. Nada novo usa exercícios brasileiros de 2024 em diante; os diagnósticos brasileiros com 2010 a 2023 ficam fora deste documento.
- **Fora do produto.** A frente dos EUA continua fora do README, do site e da API; nada do laboratório é ligado a eles, e um teste confere.

## 2. Arquitetura e limites

- **Onde fica o código:** um pacote novo, `chiocca/laboratorio/`. **Os arquivos do laboratório ficam fora dos registros, exceto os que o registro da confirmação congela; a partir do congelamento, eles não mudam, e trabalho novo do laboratório vai para arquivos novos** (decisão de Roberto de 08/12/2026; desde a de 31/12/2026, o registro de SHA-256 da confirmação dos EUA inclui, do laboratório, só os arquivos que fazem a conta e a reserva; seção 4.1 do [rascunho do pré-registro da confirmação](pre-registro-confirmacao-eua-rascunho.md)). **A segunda exceção** (decisão de Roberto de 29/12/2026): no dia do registro dos dois braços do Brasil, são congelados também os oito arquivos que fazem a conta deles, e nenhum outro (seção 11 do [rascunho dos dois braços](pre-registro-dois-bracos-rascunho.md)). O pacote tem:
  - `registro.py`: as fichas dos experimentos e a conferência delas;
  - `reserva.py`: o único caminho de leitura dos dados americanos, com o filtro da reserva (seção 4);
  - `procedencia.py`: de onde vem cada dado e o SHA-256 conferido;
  - `saida.py`: a gravação só de agregados, com a regra dos grupos pequenos;
  - um módulo por experimento em `chiocca/laboratorio/eua/`, só depois da aprovação da ficha.
- **Reaproveitamento sem mexer:** as funções congeladas entram só por importação, sem cópia nem mudança: a leitura dos dados (`chiocca/eua/estudo.py` e `chiocca/eua/itens.py`), o mapa das contas (`chiocca/eua/mapa.py`), os sinais do v1 (`chiocca/sinais/`), o Benford e o escore do v2 (`chiocca/v2/motor_v2/`) e as medidas do estudo 2 (`chiocca/v2/estudo2/secundaria.py`: taxas, DR, bootstrap por companhia, limite inferior e ranking). Quando um experimento precisar de uma variação que a função congelada não oferece (por exemplo, o escore sem um sinal), ela é escrita no laboratório, com um teste que reproduz a função congelada quando a variação é desligada.
- **Sem dependência nova:** só o que já está em `requirements-lock.txt` (pandas e numpy).
- **Barreiras, com teste:**
  - nenhum código congelado, do produto ou dos estudos importa o laboratório, e nada do laboratório aparece no README, no site ou na API;
  - o laboratório não escreve em nenhum arquivo registrado, em `docs/eua_*`, em `docs/carimbos/` nem em `resultados/eua/`, que ele só lê;
  - só `reserva.py` abre os arquivos de dados americanos, e nenhum módulo do laboratório baixa nada da SEC (acréscimo a);
  - o repositório privado só é lido neste ambiente, nunca no GitHub Actions nem no CI, e nenhuma credencial vai para log (acréscimo d, seção 4);
  - os testes de congelamento e de proteção do resultado (`tests/test_eua_protecao.py`) continuam valendo sem exceção.
- **Saídas:**
  - as tabelas intermediárias ficam em `resultados/laboratorio/`, fora do Git;
  - no Git, só agregados, em `docs/laboratorio/`, num JSON por execução e num documento gerado dele, com teste de igualdade;
  - nenhum JSON do laboratório tem coluna ou chave por companhia (CIK, código, versão), e um teste confere;
  - nenhuma lista ou ordem de empresas por alerta, nem em log.
- **Grupos pequenos (acréscimo b):** nenhum agregado publicado, em `docs/laboratorio/` ou no log, tem menos de 5 companhias distintas (CIK) numa célula: setor, quintil ou o cruzamento dos dois.
  - A célula de setor com menos de 5 companhias entra em "outros"; se "outros" também ficar com menos de 5, é suprimido.
  - A célula de quintil, ou de setor cruzado com quintil, com menos de 5 companhias é suprimida.
  - Cada saída diz quantas células entraram em "outros" e quantas foram suprimidas.
  - `saida.py` só grava uma tabela em que cada célula traz o número de companhias, e recusa a gravação se alguma célula publicada tiver menos de 5. Um teste confere.
- **Execução:** um comando por experimento (`python -m chiocca.laboratorio.eua EUA-03 --rodar`). Ele recusa rodar se:
  - a ficha do experimento não estiver commitada ou não tiver a aprovação de Roberto registrada;
  - uma ficha anterior ainda não tiver o resultado e o relatório curto (acréscimo c);
  - o código tiver mudança local;
  - um dado não tiver o SHA-256 da ficha;
  - o resultado já existir. Uma nova versão do experimento exige uma ficha nova, com outro número de versão.
- **CI:** os testes do laboratório rodam no CI só com dados sintéticos; as execuções reais são manuais, neste ambiente, que tem os dados.

## 3. Registro de experimentos

Cada experimento tem uma ficha em `docs/laboratorio/experimentos/<ID>-v<versão>.json`, com o documento gerado ao lado, commitada antes de rodar. Os campos:

| Campo | O que traz |
| --- | --- |
| ID e versão | por exemplo, `EUA-03`, versão 1 |
| Objetivo e hipótese | a pergunta e o que se espera, escrito antes |
| Classificação | exploratório, desenvolvimento, validação ou confirmatório; todos os desta fila são exploratórios, com o rótulo "exploratório, não registrado" |
| Usa o desfecho | sim ou não; sem o desfecho, nenhuma coluna dele é lida |
| Versões de código e de dados | o commit da ficha e o do código; o SHA-256 de cada entrada (seção 4) |
| Universo, período, corte e critérios | quem entra, os exercícios (dentro da reserva), a versão pública no corte do cálculo único, as exclusões; se usa 2009 e 2010 para os AAERs |
| Linhas de base | contra o que se compara (a regra boba, o v1, o v2, um sinal isolado) |
| Métricas | as medidas, com o intervalo e a regra de leitura |
| Parâmetros e sementes | quintis, orçamentos, número de reamostragens, semente |
| Ambiente | Python, o lock e a máquina |
| Decisões escritas antes de rodar | as da seção 6 para o experimento |
| O que o resultado não pode dizer | os limites da seção 1 e os próprios |
| Aprovação | a data e a mensagem de Roberto que aprovou a ficha, gravadas num commit próprio, depois da aprovação |
| Resultados e limitações | preenchidos só pela execução, num JSON separado (`docs/laboratorio/resultados/<ID>-v<versão>.json`), com o commit, o Python, o SHA-256 do lock e das entradas, a semente e as horas de início e fim, e um relatório curto ao lado |

## 4. Versionamento e procedência dos dados

| Entrada | Onde está | Procedência e conferência |
| --- | --- | --- |
| Tabela por empresa-ano do cálculo único (78 colunas, com alerta por companhia e o desfecho) | `resultados/eua/empresa_anos.csv.gz`, fora do Git; cópia durável no repositório privado `chiocca-dados-privados` (commit `360bb0a`) | SHA-256 registrado em `docs/eua_depois_do_resultado.json`; nunca vai para documento, log, repositório público ou release pública |
| `submissions.zip` do dia do cálculo (8-K) | `data/eua/edgar/`; cópia durável no repositório privado, em Git LFS | SHA-256 no manifesto (`data/eua_manifesto.csv`) e na execução do resultado; só para experimento que precise das datas dos 8-K além da coluna do desfecho |
| Financial Statement Data Sets (68 trimestres, de 2009q1 a 2025q4) | `data/eua/fsds/`, fora do Git | dado público da SEC; SHA-256 no manifesto; os do dia do cálculo eram idênticos aos da Fase 0. O laboratório não baixa nenhum: se faltar um dos 68, recusa |
| Tabelas dos AAERs (era-py) | `data/eua/era_py/`, fora do Git | SHA-256 no manifesto |
| Série DFF | `data/eua_dff.csv`, no Git | SHA-256 no manifesto e no registro do estudo |

**A reserva, na leitura (acréscimo a).** Todo dado americano passa por `reserva.py`, que filtra antes de ler:
1. **Financial Statement Data Sets:** só os 68 trimestres do manifesto. A leitura é a congelada (`estudo.le_trimestre`), com os exercícios da janela: o índice `sub.txt` é filtrado pelo ano da data de referência antes de abrir `num.txt` e `pre.txt`, e só os números das entregas da janela são lidos. Os 10-K e 10-K/A de exercício de 2025 em diante saem no índice; nenhum número deles é lido. Os 10-Q (`reserva.le_tags_10q`) passam pelo mesmo índice antes de abrir o `num.txt`: ficam só os de exercício de 2011 a 2024, com o `fy` até 2024, a data até 31/12/2024 e o fim do exercício a até 10 dias da data de referência de uma empresa-ano da tabela da mesma companhia, o que deixa de fora os exercícios de 52 ou 53 semanas que terminam em janeiro de 2025.
2. **`submissions.zip`:** a leitura é a congelada (`itens.entregas`), que descarta cada entrega posterior a 30/04/2026 ao percorrer o arquivo, antes de devolvê-la.
3. **Tabela do cálculo único:** as linhas de 2009 e 2010 saem na leitura, salvo quando a ficha declara o uso para os AAERs; nesse caso, o resultado desses anos só pode ser a contagem dos AAERs.
4. **Conferência depois da leitura:** nenhum exercício fora de 2011 a 2024 (ou de 2009 a 2024, com os AAERs) e nenhuma data de 8-K depois de 30/04/2026 no que a leitura devolve; se aparecer, recusa.

**Como o laboratório lê os dados do repositório privado sem expor a tabela por companhia (acréscimo d):**
1. `procedencia.py` procura o arquivo local e confere o SHA-256 registrado.
2. Se ele faltar, lê do repositório privado, numa pasta fora do Git (`data/privado/`, que entra no `.gitignore`): baixa só o arquivo pedido (`git lfs pull --include`) e confere o SHA-256. Se não bater, recusa.
3. **Só neste ambiente.** Com a variável `CI` ou `GITHUB_ACTIONS` definida, `procedencia.py` recusa ler o repositório privado e a tabela por companhia; nenhum workflow menciona o repositório privado; os testes do CI usam só dados sintéticos.
4. **Nenhuma credencial em log.** O endereço do repositório é fixo e sem credencial (o acesso vem do próprio ambiente), e um endereço com credencial é recusado; a saída do git não é impressa, e as mensagens de erro passam por um filtro que apaga qualquer credencial.
5. A tabela é lida em memória. Nenhuma cópia dela vai para `docs/`, para o log ou para um JSON versionado, e o documento só cita o nome do repositório privado, sem link para arquivo.
6. Cada resultado registra, por entrada, o caminho, o SHA-256 e a origem (local ou repositório privado).

## 5. Reprodução das execuções

- **Determinismo:** cada ficha fixa a semente, a ordem das linhas e o número de reamostragens. O bootstrap usa a função congelada do estudo 2, por companhia.
- **Ambiente:** Python 3.13 e o lock do repositório. O resultado guarda o SHA-256 do lock e de cada entrada, o bastante para rodar de novo e comparar byte a byte.
- **Conferência:** um teste roda o código de cada experimento numa base sintética, com o resultado esperado escrito à mão. Uma segunda execução real só serve para conferir a reprodução e não substitui a primeira.

## 6. Fila de experimentos candidatos

Todos com o rótulo "exploratório, não registrado". Universo padrão, salvo outra escolha na ficha: as não financeiras avaliadas pelo v1 de 2011 a 2024, na versão pública usada pelo cálculo único (as que só o v2 avalia ficam à parte, como no resultado registrado). Em todos, os setores e os quintis seguem a regra dos grupos pequenos (seção 2). Da avaliação do US-EXP-006 e da ficha do US-EXP-007 em diante, a DR também é relatada dentro dos decis do Z'' de Altman, como descrição escrita antes (seção 8); o critério de "acrescenta" continua sendo a alavancagem.

### US-EXP-005 · Além do endividamento

- **Objetivo:** saber se algum sinal traz informação sobre a republicação além do endividamento (seção 9).
- **Parte A:** a DR de cada regra (v1, v2) e de cada sinal isolado (M-score, TATA, DSRI, salto do DPO, juro implícito, Benford) dentro dos decis de alavancagem de cada exercício, combinada entre os decis, com bootstrap por companhia, ao lado da DR sem estratificar.
- **Parte B, com divisão no tempo:** toda escolha (sinais, combinação, desempate) só com os exercícios de 2011 a 2016, com 2017 de intervalo (ajuste de Roberto de 30/11/2026: um rótulo só entra numa escolha se a janela dele fechou antes do primeiro corte do período de medida), e a direção fixada pelo mecanismo. Depois, uma única medida em 2018 a 2024, contra a ordenação só pela alavancagem, nos orçamentos de 1%, 5% e 10%, com a diferença pareada e o bootstrap por companhia.
- **Linhas de base:** a alavancagem; o histórico de 8-K com o item 4.02 já conhecido na data de corte (só os 8-K anteriores ao corte de cada empresa-ano); o sorteio com o mesmo orçamento.
- **Modelos:** só regras e, no máximo, uma logística com os decis de alavancagem e os sinais que já existem, com erro agrupado por companhia; nenhuma variável nova e nenhum aprendizado de máquina.
- **Na ficha, antes de rodar:** os critérios de "acrescenta" e de "não acrescenta", por extenso.
- **Limite:** 2018 a 2024 já entrou no resultado registrado como agregado; a divisão reduz o viés, mas não o elimina.

### US-EXP-006 · Rastro do dinheiro

- **Objetivo:** medir caixa e lucro cuja origem os próprios dados públicos não explicam, pelos seis componentes de [`docs/rastro-do-dinheiro.md`](rastro-do-dinheiro.md), descontados os explicadores legítimos visíveis.
- **Ordem:** primeiro a cobertura, sem o desfecho (ficha US-EXP-006-v1); a avaliação com o desfecho só depois do US-EXP-005, pelo mesmo método (escolhas em 2011 a 2016, 2017 de intervalo e uma medida em 2018 a 2024). A ficha foi aprovada com ajustes em 30/11/2026 (seção 8); a reserva passa a cobrir os 10-Q, para o R5, no commit da implementação, com o filtro por exercício e um teste de que nenhum 10-Q de exercício de 2025 em diante é lido. A cobertura foi aceita em 01/12/2026; a ficha da avaliação (US-EXP-006, versão 2) foi aprovada em 01/12/2026 com duas correções: o alerta dentro de exercício × setor e o R3 só com a receita parada.

### US-EXP-008 · M-score com cobertura ampliada

- **Motivo:** o EUA-03 mostrou que o M-score só existe em 16,7% das não financeiras americanas; das sem SG&A, 42,2% trazem o mesmo conceito pela soma das despesas gerais e administrativas com as de vendas; das sem dívida de longo prazo, 9.625 também não têm juros.
- **Variantes, todas escritas antes de qualquer contagem com o desfecho:**
  - a) o M-score de oito variáveis com as contas completadas só pelo mesmo conceito (o grupo 1 do EUA-03: a SG&A pela soma; a dívida de longo prazo pela dívida total menos a parcela corrente);
  - b) a variante (a) mais a dívida de longo prazo igual a zero quando a companhia não tem nenhuma tag de dívida nem de juros em t e em t−1, uma suposição declarada como tal;
  - c) a versão de cinco variáveis do próprio Beneish (1999), só com os coeficientes e o corte do artigo, conferidos no texto com página. O artigo não está no ambiente (verificado em 30/11/2026): sem ele, a variante não roda, a ficha diz isso, e Roberto providencia o PDF.
- **Ordem:** primeiro a cobertura de cada variante, sem o desfecho; depois a avaliação pelo método do US-EXP-005 (a mesma divisão no tempo, dentro dos decis de alavancagem, contra a alavancagem e o histórico de 4.02).
- **Limite:** o mapa congelado não muda; as variantes são candidatas ao teste confirmatório. A ficha vem depois do resultado do US-EXP-005.

### US-EXP-007 · Linha de base no estilo Bao

- **Objetivo:** a régua de cima, o quanto um algoritmo sem teoria tira dos mesmos números; a regra boba é a régua de baixo.
- **Entrada:** as mesmas empresa-anos, com 27 números brutos das demonstrações na versão pública no corte (caixa, recebíveis, estoques, ativo, passivo circulante, dívida, receita, custo, lucro e outros; os 28 de Bao sem o preço de fechamento, decisão de Roberto de 07/12/2026), sem índices montados à mão, como em Bao e outros (2020).
- **Modelo (decisão de Roberto de 07/12/2026):** primeiro um logit nos itens brutos, sem dependência nova, treinado em 2011 a 2016, com 2017 de intervalo e uma única medida em 2018 a 2024, com dobras por companhia, hiperparâmetros só em 2011 a 2016 e sem a recodificação das fraudes em série; um conjunto de árvores para eventos raros, como o RUSBoost de Bao, só numa decisão separada de Roberto, que traria a dependência. A ficha (US-EXP-007-v1), escrita em 07/12/2026, foi aprovada por Roberto no mesmo dia, com o ajuste da escolha da penalidade (o λ pela menor perda logarítmica média fora da dobra); o RUSBoost fica para depois do resultado do logit. Depois do resultado, Roberto encerrou a linha de base no logit, sem o RUSBoost (abaixo).
- **A lição de Walker (Econ Journal Watch, 2021):** cada episódio conta uma vez, e uma companhia que já tinha republicado não infla o resultado; o histórico de 4.02 é linha de base.
- **Comparação:** na mesma tabela e nos mesmos orçamentos, com a alavancagem, o R2a, a C1, a variante (d) do US-EXP-008 e o v1, e o histórico de 4.02 como descrição; a métrica principal é a das outras fichas (a precisão nos 5% do topo contra a alavancagem e a DR dentro dos decis de alavancagem), e o NDCG@k em 1%, 2% e 3% fica só como descrição.
- **Limites:** nunca entra no produto (é caixa-preta), não mexe nos motores e não é comparável com os números do artigo de Bao (outro desfecho, outro período, outra fonte).
- **Dependência:** nenhuma no logit (numpy, que já está no lock); com o encerramento abaixo, nenhuma dependência nova é pedida.
- **Encerramento (decisão de Roberto de 07/12/2026, depois do resultado):** a linha de base no estilo Bao fica encerrada no logit, e a versão 2 da ficha, com o RUSBoost, não será feita. Motivos:
  - o logit não acrescentou: nos 5% do topo, 3,20% contra 3,31% da alavancagem (diferença de −0,12 p.p., limite inferior de −1,30 p.p.); e o que ele mostrou além da alavancagem, a DR dentro dos decis de alavancagem (+1,57 p.p., limite inferior de +0,18 p.p.), não se manteve dentro dos decis do Z'' (+0,25 p.p., limite inferior de −0,97 p.p.);
  - pelo capítulo 26 de Gow e Ding (2024) e pela nota de Gow sobre Bao e outros (2020) (seção 11), o RUSBoost não domina, e o Bao corrigido ficou abaixo do logit;
  - seria uma dependência nova para um modelo caixa-preta que não entra no produto;
  - os candidatos da confirmação já estão escolhidos (a C1 e o R2a, como secundárias, em 07/12/2026; seção 10).
- **Limite registrado:** o λ escolhido (100) ficou na borda da grade fixada na ficha (0,01 a 100), com a perda logarítmica média fora da dobra ainda caindo (0,10010 em λ = 10 e 0,09946 em λ = 100); um λ maior poderia dar uma perda menor. Nada foi rodado de novo, e o resultado do US-EXP-007 fica como está.

### US-EXP-009 · O R2a e a C1 dentro dos decis de ROA e de crescimento das vendas

- **Pergunta (plano de Roberto de 09/12/2026, item 5):** o R2a e a C1, as secundárias da confirmação, continuam ligados ao desfecho dentro de decis de ROA e de crescimento das vendas? A resposta diz se a ligação do R2a é artefato de crescimento (Kothari, Leone e Wasley, 2005; Collins, Pungaliya e Vijh, 2017; seção 11).
- **Método:** só descrição, em 2011 a 2024, sem escolha de candidata; as definições de ROA e de crescimento das vendas da confirmação (rascunho do pré-registro, seção 1.3); o alerta do R2a e a medida da C1 da confirmação, trocando só a variável dos decis, com a alavancagem como comparação na mesma amostra; a precisão nos 5% e 10% do topo, com a taxa de base ao lado.
- **Ficha:** [US-EXP-009, versão 1](laboratorio/experimentos/US-EXP-009-v1.md), escrita e aprovada em 13/12/2026, com os ajustes da leitura de artefato e da barreira; rodou em 14/12/2026, com as conferências antes de medir, com o [resultado](laboratorio/resultados/US-EXP-009-v1.md) e o [relatório curto](laboratorio/relatorios/US-EXP-009-v1.md): pela leitura escrita antes, a ligação do R2a e a da C1 com o desfecho continua dentro dos decis de ROA e de crescimento das vendas (as quatro leituras são "ligado"). Roberto aceitou o resultado como está em 14/12/2026, com uma ressalva sobre o topo escolhido dentro das células (seção 8), e as secundárias da confirmação não reabrem.

### US-EXP-010 · Injeção sintética de manipulação conhecida

- **Pergunta (plano de Roberto de 09/12/2026, item 7):** quanto o alerta do v1, da C1, do R2a, do R2b e do R4 responde a uma manipulação conhecida, injetada por nós, como em Dechow, Sloan e Sweeney (1995), citado pelo capítulo 16 de Gow e Ding (2024), na implementação do livro (seção 11; o artigo não foi lido)? Na seção 16.3, no texto da figura 16.1, o livro diz: "power is generally well under 50% for earnings management less than 10% of assets". Mede sensibilidade, não eficácia: a mecânica é escolhida por nós.
- **Método:** despesa pelo passivo circulante, receita pelos recebíveis e margem, de 1%, 2%, 5% e 10% do ativo total defasado, só no exercício t, em cada empresa-ano avaliada pelo v1 de 2011 a 2024, uma de cada vez, com os limites da população limpa; a taxa de alerta depois ao lado da taxa antes, nas mesmas empresa-anos, com controles negativos (a injeção de 0% e os pares em que a mecânica não toca as contas do sinal). Não usa o desfecho.
- **Ficha:** [US-EXP-010, versão 1](laboratorio/experimentos/US-EXP-010-v1.md), escrita em 14/12/2026, depois da decisão de Roberto sobre o US-EXP-009, com a hipótese e a leitura escritas antes; aprovada por Roberto em 14/12/2026, com três ajustes: a execução logo depois da aprovação, antes do congelamento da confirmação (31/03/2027), sem mudar a confirmação nem as secundárias (só uma conferência ou um controle negativo que falhe volta a Roberto); na margem, o recorte com G ≤ receita em t ao lado da medida do livro; e as citações. Rodou em 14/12/2026, logo depois da aprovação, com as conferências antes de medir, todas batendo, com o [resultado](laboratorio/resultados/US-EXP-010-v1.md) e o [relatório curto](laboratorio/relatorios/US-EXP-010-v1.md): o v1 e a C1 respondem à receita fictícia desde 1% e à despesa omitida de modo mais fraco; na margem, a resposta é grande já em 1%, puxada pelas escolhas da mecânica; o R2b e o R4 não respondem na direção do alerta. Roberto aceitou o resultado como está em 14/12/2026, com as ressalvas da margem e do R2b e as quatro escolhas de código feitas na implementação registradas (seção 8); nada disto escolhe, descarta nem reordena sinal, nem muda a confirmação.

### US-EXP-011 · O índice de pesos iguais, medido uma vez nos EUA

- **Pergunta (mensagem de Roberto de 26/12/2026, item 3):** o índice de pesos iguais, congelado pelo BR-EXP-008 no [laboratório do Brasil](laboratorio-brasil.md), acha melhor que o endividamento as companhias dos EUA que depois avisam que um balanço publicado não vale mais?
- **Método:** o índice como está no arquivo congelado, com as constantes dos EUA e sem nenhum ajuste. Em cada exercício de 2018 a 2024, a lista tem os 10% com a maior nota. São duas condições, com o mesmo limite inferior do US-EXP-005 e do US-EXP-006 v2: a precisão da lista menos a da alavancagem, e a DR da lista dentro dos decis de alavancagem. Só com os dois limites acima de zero a leitura é "acrescenta".
- **O que enfraquece a medida:** o R2a, o TATA e o DSRI já foram medidos nestes exercícios, e o índice tem ingredientes parecidos. O resultado é exploratório, e só os exercícios de 2025 em diante podem confirmar.
- **Ficha:** [US-EXP-011, versão 1](laboratorio/experimentos/US-EXP-011-v1.md), escrita em 27/12/2026 pelo desenho que Roberto aprovou em 26/12/2026, depois da [simulação da chance de cada leitura](laboratorio/simulacoes/US-EXP-011-v1.json), que não lê o desfecho. Rodou uma vez, em 27/12/2026, depois de enviada.
- **Resultado** ([documento](laboratorio/resultados/US-EXP-011-v1.md) e [relatório curto](laboratorio/relatorios/US-EXP-011-v1.md)): pela leitura escrita antes, o índice **não acrescenta**. A lista dele acertou 68 das 309 positivas; a da alavancagem, 56; um sorteio acertaria 30,9. A vantagem sobre a alavancagem, de +0,71 p.p., pode ser só sorte: o limite inferior é -0,18 p.p. A outra condição foi cumprida: entre companhias com alavancagem parecida, a DR é +2,79 p.p., com o limite inferior em +1,88 p.p. Sem o ingrediente dos fornecedores, que é quase o R2a, o índice acertou 67. Ele não entra na confirmação.
- **De 2011 a 2016, só como descrição** (mensagem de Roberto de 28/12/2026, item 4): no [BR-EXP-009](laboratorio/brasil/resultados/BR-EXP-009-v1.md), que também leu esses exercícios dos EUA, a versão 1 do índice acertou 68 em 1.566, a alavancagem acertou 47 e um sorteio acertaria 32,7. Esses exercícios já tinham servido para escolher outros sinais, e a comparação não estava escrita antes como pergunta. Nada muda: a leitura do US-EXP-011 continua "não acrescenta", e o índice não entra na confirmação.

### Na fila, sem ficha nem código (decisão de Roberto de 07/12/2026)

- **Descritivo brasileiro, baixa prioridade, depois da ficha do US-EXP-007:** por exercício, até 2023 e dentro do lacre, quantas companhias entregam a DFC pelo método direto (DFC_MD) e quantas pelo indireto (DFC_MI), só a contagem agregada, sem lista de companhias. Contexto, pela nota de Gow sobre o método direto: só 254 de 71.390 10-K de 2014 a 2025 (0,36%) o usam. Serve para decidir se o mapa do dinheiro pode mostrar "recebido de clientes / pago a fornecedores" direto da fonte.
- **O padrão do R1, só como ideia:** na avaliação do rastro, as empresa-anos que republicam tinham mais emissão de ações nas fontes e mais caixa operacional negativo nos usos; o padrão foi visto com o desfecho em todos os exercícios, inclusive 2018 a 2024. Se um dia for testado, só pode ser nos dados reservados.
- **A margem do US-EXP-010 pela proporção de fornecedores, depois do congelamento, se Roberto pedir (decisão de Roberto de 14/12/2026):** uma versão da mecânica da margem com a parte do custo em fornecedores pela própria proporção fornecedores ÷ custo da companhia, e não com o custo inteiro. Sem ficha nem versão 2 agora.
- **Para depois, sem ação agora:** a tabela `cal` (as regras de soma que a própria empresa declara) dos dados DERA Financial Statement and Notes poderia ajudar na cobertura do M-score (EUA-03) e no caso dos minoritários (EUA-06e). São cerca de 37 GB e incluem a reserva de 2025 em diante: só com ficha própria e filtro antes da leitura. Gow chama esses dados de "messy, error-ridden".

### US-EXP-001 · Confusão estrutural

- **Objetivo:** ver como os alertas do v1, do v2, da regra boba e de cada sinal se distribuem pelas variáveis de estrutura: crescimento das vendas, ROA, caixa operacional ÷ ativo, margem bruta, alavancagem, tamanho, setor, intensidade do imobilizado e volatilidade.
- **Hipótese:** os alertas se concentram nos quintis extremos de crescimento e de alavancagem (Collins e Young, no [mapa da literatura](auditoria/mapa-literatura-engenharia.md)).
- **Partes:**
  - A, sem o desfecho: a taxa de alerta por quintil;
  - B, com o desfecho, só se Roberto aprovar a parte A: a DR dentro de cada quintil, com bootstrap por companhia.
- **Decisões a escrever antes de rodar:**
  - a definição de cada variável, pelas contas do mapa congelado na versão usada;
  - a intensidade do imobilizado como imobilizado ÷ ativo: é um desvio declarado da definição de Young, que usa valor de mercado;
  - a janela da volatilidade (por exemplo, o desvio-padrão do ROA nos até três exercícios anteriores), que não volta antes de 2011, pela reserva;
  - os quintis dentro do exercício (`qcut` sobre `rank(method="first")`), e o que fazer com a variável faltante (fora do quintil, contada);
  - o setor: SIC de 2 dígitos, com a regra dos grupos pequenos;
  - se a parte B roda, e com que semente e quantas reamostragens.
- **Limites:** as mesmas variáveis também se associam às republicações, e confusão e mecanismo não se separam com estes dados; muitas comparações, sem correção, descritas como tal.
- **Perguntas de falsos positivos (30/11/2026):** o alerta se concentra nas mais endividadas? Pune crescimento alto, intensidade de imobilizado ou porte? Só agregados, com o mínimo de 5 companhias por célula.

### US-EXP-002 · Estabilidade e taxa de alerta

- **Objetivo:** medir a taxa de alerta por exercício, por número de sinais calculáveis e por setor; a persistência do alerta de um exercício para o seguinte na mesma companhia; e a sobreposição entre o v1, o v2 e a regra boba. Sem o desfecho.
- **Hipótese:** o v1 americano é estável porque depende sobretudo do DPO e do juro implícito (EUA-03); o v2 varia menos com a cobertura, porque o decil vem da construção.
- **Decisões a escrever antes de rodar:**
  - o par de exercícios seguidos: mesmo CIK, as duas empresa-anos avaliadas;
  - a medida de sobreposição (por exemplo, a fração em comum sobre a união);
  - a granularidade do setor, com a regra dos grupos pequenos;
  - como tratar os empates no quantil do v2.
- **Limites:** estabilidade não é validade; nenhuma leitura de acerto.
- **Pergunta de falsos positivos (30/11/2026):** quanto o alerta persiste de um ano para o outro na mesma companhia. Só agregados, com o mínimo de 5 companhias por célula.

### US-EXP-003 · Orçamento fixo de investigação

- **Objetivo:** com um orçamento de investigar 1%, 5% ou 10% das empresa-anos, quantas com 8-K 4.02 cada ordenação encontraria. Linhas de base e candidatas:
  - a alavancagem, contínua;
  - o M-score, contínuo;
  - os índices do M-score isolados;
  - o v1, na ordem do ranking do estudo 2;
  - o v2, pelo escore;
  - os sinais isolados: salto do DPO, juro implícito e desvio de Benford padronizado.
- **Hipótese:** nenhuma ordenação separa muito melhor que a alavancagem, como o resultado registrado sugere para o v1 e a regra boba (diferença de +0,07 p.p.).
- **Métricas:** precisão e lift no topo e NDCG@k, pelas funções congeladas do estudo 2, com bootstrap por companhia e diferenças pareadas contra a alavancagem.
- **Decisões a escrever antes de rodar:**
  - k = ⌈p × n⌉, como na emenda 2 do estudo 2;
  - o período todo como medida principal e cada exercício só como descrição;
  - a direção de cada índice (qual valor é "mais incomum");
  - o desempate (CIK e exercício) e a posição das empresa-anos sem valor (no fim);
  - a semente e o número de reamostragens.
- **Limites:** o rótulo é a declaração de não confiabilidade; muitas ordenações sobre os mesmos dados, então só descrição.
- **Divisão no tempo (30/11/2026):** como no US-EXP-005, toda escolha só com os exercícios de 2011 a 2016, 2017 de intervalo e uma única medida em 2018 a 2024.

### US-EXP-004 · Diagnóstico e ablação por sinal

- **Objetivo:** saber quanto cada sinal pesa no alerta e na separação. Três partes:
  1. a composição do alerta do v2 por sinal que define o escore, ao lado da do v1 (EUA-03);
  2. a ablação: o v1 sem cada um dos três sinais e o v2 sem cada um dos quatro, com percentis e quantil refeitos, medindo a taxa de alerta, a DR e a precisão no topo;
  3. o v2 com e sem o Benford.
- **Hipótese:** a separação do v1 americano vem sobretudo do DPO e do juro implícito; o Benford pouco muda o v2.
- **Decisões a escrever antes de rodar:**
  - como o escore sem um sinal é refeito (o maior percentil entre os que sobram, com a função de percentil congelada) e o teste que reproduz o v2 congelado com todos os sinais;
  - se o quantil de 90% é refeito em cada ablação;
  - as métricas, a semente e o número de reamostragens.
- **Limites:** ablação sobre os mesmos dados; não diz qual sinal "funciona".
- **Divisão no tempo (30/11/2026):** como no US-EXP-005, toda escolha só com os exercícios de 2011 a 2016, 2017 de intervalo e uma única medida em 2018 a 2024.

### EUA-02 · Sensibilidade aos juros pagos

- **Objetivo:** medir o efeito de mover os juros pagos para o financiamento, a regra 4.1 do v1, no caixa operacional americano, no TATA, no M-score, nos alertas do v1 e do v2 e nas DRs. Nunca é chamado de correção.
- **Hipótese:** com o ajuste, o caixa operacional sobe, o TATA e o M-score caem e o M-score alerta menos; o sentido do efeito na DR é desconhecido.
- **Decisões a escrever antes de rodar:**
  - as tags (as da proposta da Fase 0, `InterestPaidNet` e depois `InterestPaid`), o valor anual na data de referência e o sinal;
  - o que fazer quando faltam as tags: caixa como apresentado, com marca, ou não calculável;
  - a contagem de cobertura, sem o desfecho, antes de qualquer medida;
  - as medidas (DR do v1 e do v2 e as diferenças pareadas), lado a lado com o registrado, com a semente do estudo.
- **Limites:** no US GAAP os juros pagos ficam no operacional por norma; tags ausentes; os mesmos dados.

### EUA-06e · Sensibilidade aos minoritários na regra boba

- **Objetivo:** refazer a regra boba com o patrimônio com minoritários nas empresa-anos da reserva do passivo (6.961, das quais 39 com minoritário dentro do patrimônio líquido).
- **Hipótese:** o efeito é pequeno, porque toca no máximo 39 empresa-anos; o tamanho é desconhecido.
- **Decisões a escrever antes de rodar:**
  - as tags que contam como minoritário de patrimônio: a proposta é a mesma classificação escrita antes da divisão, `MinorityInterest` e as quatro `MinorityInterestIn…`, com as "redeemable" fora, como patrimônio temporário;
  - se há uma variante com as "redeemable" dentro;
  - o valor na data de referência, da própria companhia, em dólar, us-gaap;
  - o decil refeito em cada exercício;
  - as medidas: a DR da regra boba, as diferenças pareadas v1 − regra boba e v2 − regra boba, e a contagem da regra boba nos AAERs, lado a lado com o registrado.
- **Limites:** decide depois do resultado quais tags contam, por isso fica exploratório; os mesmos dados.

### EUA-03 · Conta ausente ou outra tag no M-score

- **Objetivo:** nas empresa-anos sem a dívida de longo prazo (LVGI) ou sem a SG&A (SGAI), saber quantas trazem outra tag us-gaap do mesmo conceito, e como a cobertura do M-score varia por quintil de tamanho e por setor. Sem o desfecho.
- **Hipótese:** parte das contas "ausentes" está em outras tags; outra parte é de companhias que não têm a conta (sem dívida, ou sem SG&A separada).
- **Decisões a escrever antes de rodar:**
  - a lista de tags candidatas de cada conta, escrita antes de qualquer contagem, como nas ampliações da seção 3.1.1 do pré-registro dos EUA, com o critério "do mesmo conceito";
  - o valor e a data (na data de referência, anual quando é fluxo);
  - os quintis e a granularidade do setor, com a regra dos grupos pequenos.
- **Limites:** a presença de uma tag não prova o mesmo conceito; o mapa congelado não muda.

## 7. Ordem e portões

1. **Portão 4 (implementação isolada do que Roberto aprovou):** só a estrutura comum: o registro, a reserva, a procedência, a saída só de agregados, as barreiras e o teste da reserva, com testes e o CI relatado job por job. Feito em 30/11/2026; nenhum experimento roda sem a ficha aprovada.
2. **Um experimento por vez (acréscimo c):** a ficha, a aprovação de Roberto, a execução, um relatório curto e só então a próxima ficha. O registro recusa uma ficha nova enquanto a anterior não tiver o resultado e o relatório, e o comando recusa rodar uma ficha sem a aprovação registrada.
3. **Ordem dos experimentos (fila atualizada por Roberto em 30/11/2026, depois do EUA-03):**
   1. US-EXP-005 · além do endividamento (ficha aprovada com três ajustes);
   2. US-EXP-008 · M-score com cobertura ampliada (ficha depois do resultado do US-EXP-005);
   3. US-EXP-006 · rastro do dinheiro: a cobertura e depois a avaliação, pelo mesmo método;
   4. US-EXP-007 · linha de base no estilo Bao;
   5. US-EXP-003 e US-EXP-004, com a mesma divisão no tempo;
   6. US-EXP-001 e US-EXP-002, com as perguntas de falsos positivos, só agregados, com o mínimo de 5 companhias por célula;
   7. EUA-02 e EUA-06e por último: tratam do resultado registrado, não da eficácia.

   Os quatro primeiros podem gerar candidatos ao teste confirmatório até 26/02/2027; os outros ficam para depois dessa data. O EUA-03 rodou em 30/11/2026, e o resultado foi aceito. O US-EXP-005 rodou em 30/11/2026, com o resultado e o relatório curto em `docs/laboratorio/`; o US-EXP-008 rodou em 30/11/2026, com o resultado e o relatório curto; a ficha do US-EXP-006 (a cobertura do rastro do dinheiro) foi aprovada com ajustes em 30/11/2026 e rodou em 01/12/2026, com o resultado e o relatório curto; a ficha da avaliação do rastro (US-EXP-006, versão 2), com o desfecho, foi aprovada com duas correções em 01/12/2026 e rodou em 06/12/2026, com o resultado e o relatório curto (pelo critério escrito antes, a ordenação escolhida, o R2a, não acrescenta); a ficha do US-EXP-007 (um logit nos itens brutos) foi escrita e aprovada em 07/12/2026, com o ajuste da escolha da penalidade, e rodou no mesmo dia, com o resultado e o relatório curto (pelo critério escrito antes, o logit não acrescenta; por decisão de Roberto do mesmo dia, a linha de base fica encerrada no logit, sem o RUSBoost); a ficha do US-EXP-009 (o R2a e a C1 dentro dos decis de ROA e de crescimento das vendas, só descrição) foi escrita em 13/12/2026, pelo plano de Roberto de 09/12/2026, e aprovada no mesmo dia, com os ajustes da leitura de artefato e da barreira, e rodou em 14/12/2026, com o resultado e o relatório curto (pela leitura escrita antes, as quatro leituras, do R2a e da C1 dentro dos decis de ROA e de crescimento das vendas, são "ligado"), e o resultado foi aceito em 14/12/2026, com uma ressalva (seção 8); a ficha da injeção sintética (US-EXP-010) foi escrita em 14/12/2026, depois dessa decisão, e aprovada no mesmo dia, com três ajustes; por decisão de Roberto do mesmo dia, rodou logo depois da aprovação, em 14/12/2026, antes do congelamento da confirmação, com o resultado e o relatório curto (as conferências e os controles negativos exatos bateram), e o resultado foi aceito em 14/12/2026, com as ressalvas da margem e do R2b (seção 8); a ficha do US-EXP-011 (o índice de pesos iguais do BR-EXP-008, medido uma vez) foi escrita pelo desenho que Roberto aprovou em 26/12/2026, enviada em 27/12/2026 e rodou no mesmo dia, com o resultado e o relatório curto (pela leitura escrita antes, o índice não acrescenta).

4. **Portão 5:** testes, reprodução, integridade dos dados e temporal, conferência das fórmulas; falha é documentada, não escondida.
5. **Portão 6:** relatório completo: o que foi feito, testado, passou, falhou, ficou incerto e não foi feito, com riscos e limitações.

## 8. Decisões de Roberto (30/11/2026)

- **Aprovado como proposto:** a arquitetura (`chiocca/laboratorio/`, `docs/laboratorio/` e `resultados/laboratorio/`), as barreiras com teste, a ordem da seção 7, o rótulo "exploratório, não registrado" e nada do laboratório no README, no site ou na API.
- **Os quatro acréscimos:**
  - a) a reserva de dados para um teste confirmatório futuro (seções 1 e 4);
  - b) os grupos pequenos: nenhuma célula publicada com menos de 5 companhias (seção 2);
  - c) um experimento por vez (seção 7);
  - d) o repositório privado só neste ambiente, nunca no GitHub Actions nem no CI, e nenhuma credencial em log (seção 4).
- **Leitura dos grupos pequenos, para Roberto confirmar ou mudar:** a célula é o grupo de companhias definido pelo setor, pelo quintil ou pelo cruzamento dos dois, e conta-se o número de companhias distintas (CIK) do grupo. Uma contagem de empresa-anos dentro de uma célula com 5 ou mais companhias pode ser pequena (por exemplo, poucas empresa-anos sem uma conta num setor grande).
- **Decisões de 30/11/2026, na mesma revisão do EUA-03:** a ficha do EUA-03 aprovada como está, com a leitura dos grupos pequenos confirmada; o laboratório redirecionado para a validação empírica (seção 9), com a nova ordem da fila (seção 7); a ficha do US-EXP-005 e, depois dela, a do US-EXP-006 (cobertura) para a aprovação de Roberto; o plano da confirmação (seção 10), só como plano.
- **Decisões de 30/11/2026, depois do EUA-03:** o resultado do EUA-03 aceito, com a leitura do pior grupo das duas datas aprovada (a conservadora); nos EUA, o M-score quase não foi testado, porque 83,3% das não financeiras não o têm, o que pede o US-EXP-008; a ficha do US-EXP-005 aprovada com três ajustes (a divisão no tempo em 2011 a 2016, 2017 e 2018 a 2024; a direção fixada pelo mecanismo; o decil superior dentro das avaliadas pelo v1) e o v1 e o v2 relatados em 2018 a 2024 como descrição; as datas do plano da confirmação aprovadas (seção 10); a fila atualizada (seção 7); o desenho do rastro do dinheiro aprovado.
- **Decisões de 30/11/2026, depois do US-EXP-005:** o resultado aceito (pelo critério escrito antes, a ordenação escolhida não acrescenta além do endividamento; a primeira parte da hipótese de trabalho não se confirmou); a ordenação escolhida, o maior percentil entre o TATA, o DSRI e o salto do DPO, anotada como candidata C1 ao teste confirmatório, com a decisão final de Roberto até 26/02/2027; nas próximas fichas, o histórico de 4.02 desempatado pela alavancagem (das mais endividadas para as menos), com a DR dele dentro dos decis de alavancagem como descrição; a ficha do US-EXP-008 aprovada com ajustes (a variante de Beneish trocada pelos valores neutros do próprio artigo, sem modelo de 5 variáveis); o cálculo de poder do teste confirmatório pedido, só como plano (seção 10).
- **Decisões de 30/11/2026, depois do US-EXP-008:**
  - o resultado aceito, com esta descrição: com a cobertura completada, o alerta do M-score se liga às republicações dentro dos decis de alavancagem nas quatro variantes (limites inferiores de +0,68 a +1,24 p.p.), o que não acontecia com o M-score congelado (-0,44 p.p.);
  - as variantes (b) e (d) anotadas como possíveis candidatas ao teste confirmatório, com a decisão de Roberto sobre os candidatos até 26/02/2027;
  - a pergunta do teste confirmatório mudada (seção 10, só plano): a principal passa a ser o alerta do v1 congelado dentro dos decis de alavancagem; o alerta da variante (d) pode entrar como segunda principal, com a correção de Holm; a C1 contra a alavancagem fica como secundária; as leituras intermediárias só descrevem;
  - a ficha do US-EXP-006 aprovada com ajustes: a hipótese registrada como proposta do laboratório, aprovada; o R5 nesta versão, com a reserva estendida aos 10-Q no commit da implementação; duas tolerâncias do caixa (a estrita, o maior entre US$ 1 mil e 0,1% do ativo; a larga, 1% do ativo), com as diferenças explicadas pelo caixa restrito à parte e as três contagens relatadas; o histórico de 2 dos 3 exercícios anteriores e o R6 a partir de 2012;
  - o Z'' de Altman como segundo controle: da avaliação do US-EXP-006 e da ficha do US-EXP-007 em diante, a DR também dentro dos decis do Z'', como descrição escrita antes, pela fórmula do produto (Altman, Hartzell e Peck, 1995) com as contas do mapa congelado; o critério de "acrescenta" continua sendo a alavancagem.
- **Decisões de 01/12/2026, depois do US-EXP-006 (cobertura) e do cálculo de poder:**
  - a cobertura do US-EXP-006 aceita; a ficha da avaliação do rastro (US-EXP-006, versão 2) pedida sem rodar, pelo método do US-EXP-005 e do US-EXP-008, com os sinais R2a, R2b, R3, R4 (estrita), R5 e R6, o R1 só como descrição e a direção de cada um fixada pelo mecanismo; a ficha do US-EXP-007 vem depois do resultado dessa avaliação;
  - o desenho provisório da confirmação (seção 10): uma pergunta principal só, o alerta do v1 dentro dos decis de alavancagem, sem Holm; a (d) e a C1 como secundárias, com o poder de cada uma; a simulação estendida a 4 e 5 exercícios, com a variação do efeito entre exercícios em cada desenho; a regra das leituras intermediárias; a escolha final de Roberto até 26/02/2027.
- **Decisões de 01/12/2026, depois do merge do PR #21:** o desenho sequencial em grupo simulado como alternativa ao fixo (seção 10), com uma intermediária com 3 exercícios e a final com 5, as fronteiras de O'Brien-Fleming e de Pocock pelo gasto de Lan-DeMets, as secundárias só na final e as leituras anuais só descritivas; a escolha do desenho continua de Roberto até 26/02/2027. A ficha da avaliação do rastro aprovada com duas correções: o alerta de cada sinal dentro de exercício × setor, como na seção 4 do desenho, e o R3 só com o crescimento da receita abaixo da mediana do exercício × setor; o Z'', o R4 (aproximação declarada) e o R5 aprovados como estavam.
- **Decisões de 07/12/2026, depois do US-EXP-006 v2 e do desenho sequencial:** o desenho sequencial escolhido para a confirmação (seção 10), com O'Brien-Fleming e Pocock só como comparação; a calibração do erro com 1.000 reamostragens internas pedida antes do pré-registro; o R2a como possível secundária, condicionado ao poder, à sobreposição com a C1 e ao poder com Holm em três famílias; a ficha do US-EXP-007 pedida para aprovação, sem rodar; a injeção sintética, a contagem da DFC direta no Brasil, o padrão do R1 e a tabela `cal` na fila, sem ficha (seção 6); as fontes de Gow e Ding só como citação, sem código nem dado delas no repositório, e o explore_dacc de Gassen (2019) fora de uso, porque depende de dados pagos.
- **Decisões de 07/12/2026, depois da calibração e do poder do R2a:** a calibração pela opção (a): a correção de escala do erro fixada agora no rascunho do pré-registro (seção 10), com os fatores do PODER-CALIBRACAO-v1.json e sem mais réplicas; o bloco gerado da calibração passa a mostrar o poder com a correção como o do desenho escolhido; as secundárias escolhidas, {C1, R2a} com Holm a 5%, testadas só na final, com os 5 exercícios, mesmo que a principal pare na intermediária (premissa confirmada); o R2a pela definição, pelas tags e pela direção do US-EXP-006 v2, citadas pelo commit; a (d) só como descrição na final; a aplicação da correção de escala às secundárias, proposta no rascunho, fica para a decisão de Roberto; a ficha do US-EXP-007 aprovada com o ajuste da escolha da penalidade (o λ pela menor perda logarítmica média fora da dobra, somada nas 5 dobras por companhia; empate no λ maior; a precisão nos 5% do topo por λ como descrição), com os 27 itens sem o preço, o log com sinal e o intervalo de 2017 aceitos; o RUSBoost decidido depois do resultado do logit; a fila (a injeção sintética e a contagem da DFC pelo método direto) continua sem ficha até Roberto pedir.
- **Decisões de 07/12/2026, noite, depois do US-EXP-007:** o resultado do US-EXP-007 aceito; a linha de base no estilo Bao encerrada no logit, sem a versão 2 da ficha e sem o RUSBoost, com os motivos e o limite do λ na borda da grade registrados na seção 6; a correção de escala só na pergunta principal, e as secundárias {C1, R2a} sem fator (seção 10); a fila (a injeção sintética e a contagem da DFC pelo método direto) continua sem ficha.
- **Decisões de 08/12/2026, depois do rascunho do pré-registro da confirmação:** as 12 recomendações do rascunho aceitas (a seção 10 dele); a frase de 07/12/2026 sobre o erro das secundárias corrigida, sem apagar a original (seção 1.2 do rascunho): vale a linearização (sanduíche, agrupado por companhia) na C1 e o bootstrap por companhia que refaz os decis no R2a, como nas simulações de poder; o v2 e a regra boba fora, também como descrição; as limitações herdadas do estudo registrado (EUA-06e, EUA-03, EUA-02 e EUA-01) na seção 7 do rascunho, com contagens só descritivas; o código da confirmação pedido, em `chiocca/confirmacao_eua/`; a fila continua sem ficha.
- **Decisões de 14/12/2026, depois do US-EXP-009:**
  - o resultado aceito como está: as quatro leituras são "ligado", e as secundárias da confirmação (a C1 e o R2a) não reabrem;
  - a ressalva, também no relatório curto, sem mudar nenhum número: o topo escolhido dentro das células de ROA ou de crescimento não se compara de igual para igual com a ordenação livre pela alavancagem. A alavancagem escolhe à vontade entre as empresa-anos de desempenho baixo, onde o desfecho se concentra; o topo dentro das células é obrigado a se espalhar por todos os decis. A ficha não mediu a alavancagem dentro das mesmas células, e isso não será medido agora. Por isso, o resultado não mostra que o R2a acerta menos que a alavancagem;
  - a subida do coeficiente da C1 dentro dos decis de ROA, em relação ao de dentro dos decis de alavancagem, fica registrada como compatível com Kothari, Leone e Wasley (2005): companhias de ROA alto têm accruals altos pelo próprio desempenho, e comparar dentro do ROA tira esse ruído. É uma compatibilidade, não a explicação;
  - na confirmação, as duas secundárias dentro dos decis de ROA e, à parte, dentro dos de crescimento das vendas, na análise final, ao lado das descrições do v1, só como descrição, sem teste e fora do Holm (rascunho do pré-registro, seção 1.3).
- **Decisões de 14/12/2026, depois do US-EXP-010:**
  - o resultado aceito como está: pela regra escrita antes, ele não escolhe, não descarta nem reordena sinal, e não muda a confirmação nem as secundárias;
  - a margem: os números dela medem a mecânica, não a sensibilidade dos sinais. O custo inteiro em fornecedores sobe o salto do DPO em 66,9 dias na mediana em 1%, e a receita fictícia é, na mediana, 17,4 vezes o lucro injetado. O recorte G ≤ receita em t não mudou a leitura porque não toca nessa alocação. Os números da margem não podem ser citados como sensibilidade do v1, da C1 ou do R2a à manipulação de margem. Sem versão 2 agora: uma margem com a parte do custo em fornecedores pela própria proporção fornecedores ÷ custo da companhia fica na fila, sem ficha, para depois do congelamento, se Roberto pedir (seção 6);
  - a margem e m ≥ 1, contado em 21/12/2026 a pedido de Roberto de 15/12/2026, na tabela por empresa-ano guardada, sem rodar o experimento de novo ([contagem](laboratorio/resultados/US-EXP-010-v1-margem-m-de-1-ou-mais.json)): das 14.221 elegíveis da margem, menos de 5 empresa-anos tinham m ≥ 1, as mesmas em cada tamanho (1%, 2%, 5% e 10%), porque a elegibilidade é julgada no maior. Com m ≥ 1, o custo da receita fictícia não é positivo, e o mesmo problema do BR-EXP-001 (emenda 3 da ficha dele) pode ter existido lá;
  - o R2b: na receita pelos recebíveis, ele não só vai na direção contrária, como tira do alerta 77,10% das empresa-anos que estavam nele em 10%. Qualquer uso futuro do R2b tem de dizer isso;
  - as quatro escolhas de código que não estavam escritas na ficha ficam aceitas e registradas como escolhas feitas na implementação, depois da ficha aprovada: (a) no v1 e na C1, a empresa-ano sai da medida quando alguma parte deixa de ser calculável depois da injeção (ou passa a ser); (b) o limite do salto do DPO no P90 limpo de cada exercício, fixo; (c) a margem mediana só com os exercícios de receita maior que zero; (d) o bootstrap pelas somas por companhia, com o mesmo sorteio de `secundaria.bootstrap_por_companhia`;
  - os pontos da margem e do R2b também entram como linhas no relatório curto, sem mudar nenhum número.
- **Decisões de 26/12/2026, sobre o US-EXP-011:**
  - o desenho aprovado: o índice de pesos iguais, congelado pelo BR-EXP-008, medido uma vez nos exercícios de 2018 a 2024, com as duas condições escritas antes;
  - se a leitura for "acrescenta", uma proposta curta diz como o índice entraria no rascunho da confirmação, sem mudar o rascunho, e Roberto decide até 26/02/2027; se não for, ele não entra;
  - nos dois casos, nada muda no Brasil, no README, no site nem na API;
  - depois do resultado, na segunda mensagem da mesma noite, Roberto aceitou o relatório e as decisões do agente. A regra escrita antes vale: o índice não entra na confirmação dos EUA. A ficha ganhou uma emenda de texto, que cita o ensaio com os dados de verdade, sem o desfecho.
- **Ainda para a decisão de Roberto:** em cada ficha, as decisões listadas na seção 6, antes de qualquer execução.

## 9. Validação empírica: o ponto de partida e a pergunta central (30/11/2026)

O ponto de partida, pelos dados que já temos:
- no estudo 1, o v1 acertou 7 dos 13 casos, e a regra boba, 6;
- no Brasil, 59,8% das empresa-anos em alerta vêm do juro implícito;
- nos EUA, a DR do v1 é de +1,55 p.p., contra +1,48 p.p. da regra boba, e o v1 americano é quase todo DPO e juro implícito.

**Hipótese de trabalho:** o v1 mede aperto financeiro mais do que manipulação. **Pergunta central do laboratório:** algum sinal traz informação sobre a republicação além do endividamento? Os experimentos da fila (seção 7) respondem a ela nessa ordem, um por vez.

## 10. Plano da confirmação (datas aprovadas)

Um teste confirmatório americano nos dados reservados: os exercícios de 2025, com a versão pública no corte e o desfecho 8-K com o item 4.02 em 12 meses, pelas regras do estudo dos EUA.

- **Quando a última janela fecha, pelas regras registradas:** o exercício é o ano da data de referência; o corte é o último dia do quarto mês depois do fim do exercício (`chiocca.corte.data_corte`); a janela vai até o último dia do mesmo mês do ano seguinte (`estudo.fim_da_janela`). O exercício de 2025 que termina em 31/12/2025 tem corte em 30/04/2026, e a última janela fecha em 30/04/2027 (sexta-feira).
- **A data mais cedo para baixar os 8-K e calcular:** 01/05/2027, quando o `submissions.zip` da SEC já traz as entregas até 30/04/2027. Proposta: calcular no primeiro dia útil, 03/05/2027, baixando nesse dia o `submissions.zip` e os trimestres dos Financial Statement Data Sets até 2026q2, que trazem as entregas até o último corte (30/04/2026).
- **Candidatos:** o v1, o v2, a regra boba e, no máximo, dois que saírem do laboratório. Anotadas até agora: a C1 do US-EXP-005 e, como possíveis candidatas, as variantes (b) e (d) do US-EXP-008 (decisões de Roberto de 30/11/2026). Escolhidos por Roberto em 07/12/2026: a C1 e o R2a do US-EXP-006 v2, como secundárias; a (d) fica só como descrição na final.
- **Antes de qualquer leitura dos dados de 2025:** o pré-registro novo, o congelamento do código e o carimbo. Até lá, a reserva do laboratório (seção 4) continua impedindo a leitura de qualquer 10-K de exercício de 2025 e de qualquer 8-K posterior a 30/04/2026.
- **Datas aprovadas por Roberto (30/11/2026):** os candidatos do laboratório escolhidos até 26/02/2027 (sexta-feira); o pré-registro, o congelamento e o carimbo até 31/03/2027 (quarta-feira); o cálculo em 03/05/2027, baixando o `submissions.zip` e os Financial Statement Data Sets até 2026q2 só nesse dia. Até lá, nenhum trimestre novo é baixado.
- **Desenho escolhido (decisão de Roberto de 07/12/2026, só plano): o sequencial em grupo.** A pergunta principal tem uma análise intermediária com os exercícios de 2025 a 2027, depois de 30/04/2029, e a final com os de 2025 a 2029, depois de 30/04/2031. O teste é unilateral de 5%, com as fronteiras de O'Brien-Fleming pelo gasto de alfa de Lan-DeMets, só para eficácia e sem fronteira de futilidade; Pocock fica só como comparação no texto. As secundárias só são testadas na final, e as leituras anuais continuam só descritivas. As secundárias, escolhidas por Roberto em 07/12/2026 depois dos números do R2a como candidata (bloco gerado abaixo), são a C1 e o R2a, com Holm a 5% (rascunho abaixo). O desenho fixo de 1 a 5 exercícios, abaixo, fica como descrição de 01/12/2026.
- **O rascunho completo do pré-registro (08/12/2026, nada congelado nem carimbado):** em [`pre-registro-confirmacao-eua-rascunho.md`](pre-registro-confirmacao-eua-rascunho.md), que junta esta seção e as decisões até 07/12/2026, com o plano do código da confirmação; as decisões de Roberto de 08/12/2026 estão na seção 10 dele. Os itens abaixo ficam como o histórico do rascunho.
- **Rascunho para o pré-registro (nada congelado):**
  - **a fração de informação da intermediária** é medida como as empresa-anos observadas sobre as planejadas, contadas sem o desfecho: observadas, as empresa-anos avaliadas pelo v1 nos exercícios de 2025 a 2027, com a versão pública no corte; planejadas, o número fixado no pré-registro para os 5 exercícios (proposta: a média de empresa-anos avaliadas pelo v1 por exercício de 2020 a 2024, vezes 5), sem olhar nenhum dado reservado;
  - **as fronteiras são recalculadas pelo gasto** com a fração observada: a da intermediária gasta o alfa de Lan-DeMets até essa fração; na final, a fração da intermediária é refeita com as empresa-anos observadas nos 5 exercícios, e a fronteira final gasta todo o alfa que sobrou, pela distribuição conjunta das duas estatísticas com a correlação igual à raiz da fração;
  - **a correção de escala do erro (decisão de Roberto de 07/12/2026, opção (a), fixada agora):** antes da comparação com as fronteiras de O'Brien-Fleming, a estatística z da pergunta principal é dividida por 1,08 na intermediária e por 1,06 na final. Os fatores são os do [`PODER-CALIBRACAO-v1.json`](laboratorio/resultados/PODER-CALIBRACAO-v1.json) (os desvios de z sem efeito, 1,0784 e 1,0615, arredondados a duas casas), sem nova estimação depois. **Motivo:** na simulação com 1.000 reamostragens, o desvio das estimativas sobre o erro médio ficou em 1,067 (1,0001 a 1,134) na final sem efeito, e o pré-registro prefere errar para o lado conservador. **Custo:** o poder do O'Brien-Fleming com a correção é 80,6%, contra 83,2% sem ela (bloco gerado da calibração, abaixo).
  - **as secundárias (decisão de Roberto de 07/12/2026): a família {C1, R2a}, com Holm a 5%.** As duas só são testadas na análise final, com os 5 exercícios (2025 a 2029), mesmo que a principal pare na intermediária; nenhuma leitura anterior as testa:
    - **C1:** "a C1 supera a alavancagem", pelo coeficiente do percentil da C1 numa logística com os decis de alavancagem, com o erro agrupado por companhia pela linearização, unilateral (o coeficiente maior que zero). A C1 é o maior percentil, dentro do exercício, entre o TATA, o DSRI e o salto do DPO, como no US-EXP-005 (commit `e664e85`); a medida é a (iii) do PODER v2 (commit `a8e47d2`);
    - **R2a:** "o alerta do R2a se liga às republicações dentro dos decis de alavancagem", pela DR dentro dos decis com o erro do bootstrap por companhia que refaz os decis, unilateral. O alerta é o decil superior do R2a dentro de exercício × setor (SIC de 2 dígitos; setores com menos de 5 companhias com o R2a juntados em "outros" dentro do exercício), entre as avaliadas pelo v1 que têm o R2a. R2a = [(fornecedores em t − fornecedores em t−1) − fornecedores em t−1 × (custo em t − custo em t−1) ÷ custo em t−1] ÷ ativo médio; a direção, fixada pelo mecanismo, é a do valor maior (mais caixa vindo de fornecedores é mais incomum). A definição, as contas, as tags e a direção são as da ficha do [US-EXP-006 v2](laboratorio/experimentos/US-EXP-006-v2.md) e do código `chiocca/laboratorio/eua/us_exp_006_v2.py` no commit `c8e40fe`, o do resultado do US-EXP-006 v2;
    - **a (d)** do US-EXP-008 sai das secundárias e fica só como descrição na final;
    - **o poder da família {C1, R2a}, com 5 exercícios** (bloco gerado do R2a, abaixo): na moldura de 2011 a 2024, o R2a rejeita em 72% das réplicas com efeito e a C1 em 44% (alguma das duas, 75%); na de 2018 a 2024, 89% e 77% (alguma, 92%); sem efeito, alguma das duas rejeita em 3,0% e 3,2%. **Ressalvas:** a moldura de 2011 a 2024 inclui os exercícios em que a C1 e o R2a foram escolhidos, o que favorece as duas; o efeito do R2a foi medido dentro da amostra em que ele foi escolhido (a parte A do US-EXP-006 v2); a moldura de 2018 a 2024 tem só 3 blocos de 5 exercícios, que se sobrepõem; a correlação entre as estatísticas z da C1 e do R2a é 0,43, que a correção de Holm não aproveita (ela vale para qualquer correlação);
    - **a correção de escala nas secundárias (decisão de Roberto de 07/12/2026): nenhum fator.** A correção de escala vale só para a pergunta principal; as secundárias {C1, R2a} usam o erro do próprio teste, sem fator: a C1, o erro agrupado por companhia pela linearização, e o R2a, o erro do bootstrap por companhia que refaz os decis, como nas definições acima e nas simulações de poder. Motivo: os fatores foram estimados para a estatística da principal, e a família {C1, R2a} rejeitou em 3,0% e 3,2% das réplicas sem efeito.
- **Desenho provisório (decisão de Roberto de 01/12/2026, só plano; substitui as perguntas de 30/11/2026, que ficam na seção 8):**
  - **uma pergunta principal só, sem correção de Holm:** "o alerta do v1 (congelado) se liga às republicações dentro dos decis de alavancagem", pela DR dentro dos decis com o erro calibrado (o bootstrap por companhia que refaz os decis a cada reamostragem). Referência: +1,45 p.p., com limite inferior de +0,98 p.p., em 2011 a 2024 (US-EXP-005);
  - **duas secundárias, com o poder de cada uma escrito:** o alerta da variante (d) do M-score do US-EXP-008, pela mesma medida, e "a C1 supera a alavancagem", pelo coeficiente da C1 na logística com os decis de alavancagem. O pré-registro diz que nenhuma das duas, sozinha, é conclusiva;
  - **a regra das leituras intermediárias:** uma por ano, quando a janela de cada exercício fechar (a de 2025 em 05/2027, a de 2026 em 05/2028, e assim por diante até o último exercício do desenho); só descritiva, sem decidir nada e sem mudar o desenho, o número de exercícios nem as perguntas. O pré-registro diz isso;
  - **a escolha final** (o número de exercícios, de 1 a 5, e as secundárias) é de Roberto, até 26/02/2027. O pré-registro, o congelamento e o carimbo continuam com prazo em 31/03/2027;
  - **a alternativa sequencial (pedido de Roberto de 01/12/2026, só plano):** a mesma pergunta principal com uma análise intermediária com 2025 a 2027 e a final com 2025 a 2029, com as fronteiras de O'Brien-Fleming pelo gasto de alfa de Lan-DeMets e, para comparar, as de Pocock; só a intermediária pode parar o teste, e só por eficácia; as secundárias só são testadas na final; as leituras anuais continuam só descritivas. O cálculo está no terceiro bloco gerado abaixo;
  - o poder de cada pergunta, de 1 a 5 exercícios, com a data em que a última janela fecha e o que um resultado nulo diria e não diria em cada desenho, está no segundo bloco gerado abaixo; o primeiro traz o detalhe da C1. A data do cálculo do item acima vale para o desenho de 1 exercício; com mais exercícios, o cálculo final fica para depois de a última janela fechar.

<!-- poder: inicio do bloco gerado -->
### A secundária C1 contra a alavancagem: poder por simulação, de 1 a 5 exercícios (exploratório, não registrado)

> Gerado por `python -m chiocca.laboratorio.eua.poder --documentos` a partir de [`PODER-v2.json`](laboratorio/resultados/PODER-v2.json), a pedido de Roberto (30/11/2026; estendido a 4 e 5 exercícios em 01/12/2026, com a C1 como secundária): só plano, para escolher o desenho antes de 26/02/2027. Nenhum dado novo: só a medida de 2018 a 2024 do US-EXP-005 (16.894 empresa-anos, 3.924 companhias, 309 positivas).

- **Como foi simulado:** cada réplica escolhe ao acaso um bloco de exercícios seguidos de 2018 a 2024 (de 1 a 5, conforme o desenho) e sorteia, com reposição, as companhias do bloco, cada uma com todas as suas empresa-anos nele, o que guarda a persistência real das companhias de um ano para o outro; o efeito verdadeiro é, assim, o observado em 2018 a 2024. São 2.000 réplicas por desenho (semente 20270430; os desenhos de 1 a 3 exercícios repetem exatamente os da versão 1), cada uma com o teste unilateral de 5% (limite inferior de 95% acima de zero) e o erro agrupado por companhia por linearização, no lugar do bootstrap de 10.000 reamostragens.
- **A C1, agora secundária, e os efeitos observados em 2018 a 2024 (contra a alavancagem):** (i) a diferença de precisão nos 5% do topo, +0,71 p.p.; (ii) a DR dentro dos decis de alavancagem, com o topo de 5% da C1 como alerta, +2,64 p.p.; (iii) o coeficiente do percentil da C1 (÷ 100) numa logística com as dummies dos decis de alavancagem, +0,80 (erro agrupado 0,33), calculado agora, só para este plano. Os dois primeiros são os do US-EXP-005.
- **A linearização contra o bootstrap congelado, na medida inteira:** o limite inferior de (i) fica em -0,75 p.p. (no bootstrap, -0,71 p.p.), e o de (ii) em +1,19 p.p. (no bootstrap, +1,24 p.p.).
- **A primeira execução (commit `ccb5d86`)** mostrou o desvio das estimativas entre réplicas bem acima do erro agrupado médio; esta acrescenta a taxa de rejeição sem efeito, a calibração dentro de um mesmo exercício e o efeito de cada exercício.
- **Calibração:** num mesmo exercício (300 réplicas por exercício, só o sorteio das companhias), a razão média entre o desvio das estimativas e o erro agrupado é 1,03 em (i), 1,31 em (ii) e 1,03 em (iii); acima de 1, o erro é pequeno demais quando há efeito, e o limite inferior fica otimista. Sem efeito (o desfecho sorteado de novo dentro de cada exercício e decil de alavancagem, 1.000 réplicas por desenho), a taxa de rejeição de um teste de 5% vai de 0,2% a 2,4% em (i), de 1,3% a 2,4% em (ii) e de 4,5% a 6,7% em (iii). Medidas com o teste calibrado (razão até 1,15 e rejeição sem efeito até 7% em todos os desenhos): a diferença de precisão nos 5% do topo (i) e o coeficiente da C1 na logística com os decis (iii).
- **De um exercício para outro, o efeito varia muito:** entre 2018 e 2024, de -2,59 p.p. a +4,03 p.p. em (i), de -0,41 p.p. a +6,44 p.p. em (ii) e de -0,27 a +1,51 em (iii). A simulação inclui essa variação, porque o teste de 2025 vai ver um exercício só.

| Desenho | a última janela fecha em | empresa-anos (média) | positivas (média) | poder (i) | poder (ii) | poder (iii) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2025 | 30/04/2027 | 2.415 | 44 | 14% | 31% | 26% |
| 2025 e 2026 | 30/04/2028 | 4.838 | 93 | 25% | 46% | 47% |
| 2025 a 2027 | 30/04/2029 | 7.288 | 143 | 31% | 67% | 60% |
| 2025 a 2028 | 30/04/2030 | 9.761 | 193 | 35% | 82% | 70% |
| 2025 a 2029 | 30/04/2031 | 12.158 | 239 | 34% | 90% | 79% |

| Desenho | rejeição sem efeito (i) | rejeição sem efeito (ii) | rejeição sem efeito (iii) |
| --- | ---: | ---: | ---: |
| 2025 | 2,4% | 1,5% | 4,5% |
| 2025 e 2026 | 1,0% | 1,3% | 5,1% |
| 2025 a 2027 | 0,8% | 1,7% | 5,5% |
| 2025 a 2028 | 0,6% | 2,4% | 4,6% |
| 2025 a 2029 | 0,2% | 1,7% | 6,7% |

| Desenho | efeito mínimo com 80% de poder (i) | efeito mínimo com 80% de poder (ii) | efeito mínimo com 80% de poder (iii) |
| --- | ---: | ---: | ---: |
| efeito observado em 2018 a 2024 | +0,71 p.p. | +2,64 p.p. | +0,80 |
| 2025 | +7,60 p.p. | +8,77 p.p. | +2,98 |
| 2025 e 2026 | +5,97 p.p. | +6,92 p.p. | +2,09 |
| 2025 a 2027 | +4,61 p.p. | +5,44 p.p. | +1,51 |
| 2025 a 2028 | +3,51 p.p. | +3,95 p.p. | +1,28 |
| 2025 a 2029 | +2,76 p.p. | +3,13 p.p. | +1,09 |

- **A variação do efeito entre exercícios, em cada desenho (iii):** o coeficiente em cada bloco de exercícios seguidos de 2018 a 2024, na população inteira do bloco (sem sorteio), e a razão entre o desvio das estimativas nas réplicas e o erro agrupado médio.

| Desenho | blocos | (iii) entre os blocos | desvio entre os blocos (iii) | desvio das estimativas ÷ erro agrupado (iii) |
| --- | ---: | --- | ---: | ---: |
| 2025 | 7 | -0,27 a +1,51 | 0,70 | 1,31 |
| 2025 e 2026 | 6 | -0,17 a +1,38 | 0,56 | 1,33 |
| 2025 a 2027 | 5 | +0,31 a +1,23 | 0,39 | 1,20 |
| 2025 a 2028 | 4 | +0,50 a +1,25 | 0,32 | 1,19 |
| 2025 a 2029 | 3 | +0,69 a +1,12 | 0,23 | 1,12 |

- **A C1 como pergunta secundária (decisão de Roberto de 01/12/2026):** entra pelo coeficiente na logística com os decis (iii), uma das medidas com o teste calibrado; o poder dela vai de 26% com 2025 a 79% com 2025 a 2029. O pré-registro diz que, sozinha, ela não é conclusiva.
- **O que o teste de 2025 sozinho ainda pode dizer:** com um exercício, o efeito mínimo detectável com 80% de poder é +7,60 p.p. em (i), +8,77 p.p. em (ii) e +2,98 em (iii); se o efeito verdadeiro for zero, o limite superior típico de 95% fica perto de +5,03 p.p., +5,80 p.p. e +1,97, e o teste descarta efeitos desse tamanho ou maiores.
- **Datas:** o pré-registro, o congelamento e o carimbo podem continuar até 31/03/2027 em qualquer desenho, porque vêm antes de qualquer leitura dos dados reservados; com mais de um exercício, mudam só a data do cálculo (depois de a última janela fechar) e o tempo que a reserva do laboratório dura (seção 4).
- **Limites:** o efeito de 2018 a 2024 pode estar inflado, porque a C1 foi anotada como candidata depois de vista a medida (a escolha foi em 2011 a 2016); a taxa do desfecho e o número de companhias de 2025 em diante podem ser outros; a linearização aproxima o bootstrap por companhia; e 2018 a 2024 já entrou no resultado registrado como agregado.
<!-- poder: fim do bloco gerado -->

<!-- poder-alerta: inicio do bloco gerado -->
### Desenho provisório da confirmação: o poder da pergunta principal e das secundárias, de 1 a 5 exercícios (cálculo por simulação; exploratório, não registrado)

> Gerado por `python -m chiocca.laboratorio.eua.poder_alerta --documentos` a partir de [`PODER-ALERTA-v2.json`](laboratorio/resultados/PODER-ALERTA-v2.json) e, para a C1, de [`PODER-v2.json`](laboratorio/resultados/PODER-v2.json), a pedido de Roberto (01/12/2026): só plano; a escolha final do número de exercícios e das secundárias é dele, até 26/02/2027. Nenhum dado novo: só os exercícios de 2011 a 2024 (34.984 empresa-anos avaliadas pelo v1, 5.959 companhias, 676 positivas), o M-score da variante (d) do US-EXP-008 e, para a C1, a medida de 2018 a 2024 do US-EXP-005.

- **As perguntas (desenho provisório de Roberto, 01/12/2026):** uma pergunta principal só, sem correção para várias perguntas: o alerta do v1 (congelado) se liga às republicações dentro dos decis de alavancagem, pela DR dentro dos decis. Duas secundárias, com o poder de cada uma escrito: a mesma medida para o alerta da variante (d) do M-score (M > −1,78) e o coeficiente da C1 na logística com os decis de alavancagem (a medida (iii) do bloco anterior).
- **Como foi simulado:** blocos de exercícios seguidos de 2011 a 2024 (de 1 a 5, conforme o desenho) e as companhias do bloco sorteadas com reposição, cada uma com todas as suas empresa-anos nele; 2.000 réplicas por desenho, com a semente 20270430 (os desenhos de 1 a 3 exercícios repetem exatamente os da versão 1, conferido na execução). O erro de cada réplica é o desvio de um bootstrap por companhia, com 100 reamostragens, que refaz os decis a cada vez; o teste é unilateral de 5%.
- **Os efeitos de 2011 a 2024:** a DR dentro dos decis do alerta do v1 é +1,45 p.p. (a do US-EXP-005), e a da (d), +2,09 p.p. (a do US-EXP-008). De um exercício para outro, ela vai de -0,35 p.p. a +5,05 p.p. no v1 e de -1,02 p.p. a +7,62 p.p. na (d).
- **Calibração do erro:** num mesmo exercício (200 réplicas por exercício), a razão média entre o desvio das estimativas e o erro do bootstrap é 1,02 no v1 e 1,07 na (d); perto de 1, o erro está calibrado. Sem efeito (o desfecho sorteado de novo dentro de cada exercício e decil de alavancagem, 1.000 réplicas por desenho), a taxa de rejeição de um teste de 5% vai de 1,8% a 4,4% no v1 e de 1,0% a 3,3% na (d), conforme o desenho.

| Desenho | a última janela fecha em | empresa-anos (média) | positivas (média) | poder da principal (v1) | poder da secundária (d) | poder da secundária C1 (iii) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2025 | 30/04/2027 | 2.496 | 49 | 34% | 22% | 26% |
| 2025 e 2026 | 30/04/2028 | 5.015 | 95 | 59% | 41% | 47% |
| 2025 a 2027 | 30/04/2029 | 7.548 | 142 | 71% | 49% | 60% |
| 2025 a 2028 | 30/04/2030 | 10.054 | 184 | 77% | 53% | 70% |
| 2025 a 2029 | 30/04/2031 | 12.520 | 223 | 84% | 54% | 79% |

- **A variação do efeito entre exercícios, em cada desenho:** a DR dentro dos decis em cada bloco de exercícios seguidos de 2011 a 2024, na população inteira do bloco (sem sorteio), e a razão entre o desvio das estimativas nas réplicas e o erro médio do bootstrap. Acima de 1, a diferença é a variação de um bloco de exercícios para outro, que o erro de um teste com exercícios dados não mede e que a simulação põe no poder. Para a C1, a mesma tabela está no bloco anterior.

| Desenho | blocos | v1: de bloco a bloco | v1: desvio entre os blocos | v1: desvio das estimativas ÷ erro | (d): de bloco a bloco | (d): desvio entre os blocos | (d): desvio das estimativas ÷ erro |
| --- | ---: | --- | ---: | ---: | --- | ---: | ---: |
| 2025 | 14 | -0,35 p.p. a +5,05 p.p. | 1,39 p.p. | 1,63 | -1,02 p.p. a +7,62 p.p. | 2,66 p.p. | 1,84 |
| 2025 e 2026 | 13 | -0,17 p.p. a +3,07 p.p. | 0,95 p.p. | 1,61 | -0,51 p.p. a +5,71 p.p. | 2,13 p.p. | 1,98 |
| 2025 a 2027 | 12 | +0,08 p.p. a +2,24 p.p. | 0,70 p.p. | 1,48 | -0,50 p.p. a +4,94 p.p. | 1,83 p.p. | 2,05 |
| 2025 a 2028 | 11 | +0,28 p.p. a +2,40 p.p. | 0,61 p.p. | 1,48 | -0,46 p.p. a +3,95 p.p. | 1,53 p.p. | 2,03 |
| 2025 a 2029 | 10 | +0,76 p.p. a +2,07 p.p. | 0,50 p.p. | 1,47 | -0,43 p.p. a +3,80 p.p. | 1,32 p.p. | 1,97 |

- **O que um resultado nulo da principal diria e o que não diria, em cada desenho** (nulo: o limite inferior de 95% da DR do v1 dentro dos decis em zero ou abaixo; o efeito mínimo usa o desvio das estimativas, que inclui a variação entre exercícios, e o limite superior usa o erro do próprio teste):
  - **2025** (a última janela fecha em 30/04/2027): diria que um efeito médio de +4,43 p.p. ou mais é improvável, porque seria visto com 80% de chance, e que a DR desses exercícios fica, tipicamente, abaixo de +1,79 p.p. (o limite superior de 95% que o teste daria com a estimativa em zero). Não diria que não há ligação entre o alerta e as republicações: com o efeito de referência (+1,45 p.p.), um nulo aparece em 66% das vezes.
  - **2025 e 2026** (a última janela fecha em 30/04/2028): diria que um efeito médio de +3,07 p.p. ou mais é improvável, porque seria visto com 80% de chance, e que a DR desses exercícios fica, tipicamente, abaixo de +1,26 p.p. (o limite superior de 95% que o teste daria com a estimativa em zero). Não diria que não há ligação entre o alerta e as republicações: com o efeito de referência (+1,45 p.p.), um nulo aparece em 41% das vezes.
  - **2025 a 2027** (a última janela fecha em 30/04/2029): diria que um efeito médio de +2,25 p.p. ou mais é improvável, porque seria visto com 80% de chance, e que a DR desses exercícios fica, tipicamente, abaixo de +1,00 p.p. (o limite superior de 95% que o teste daria com a estimativa em zero). Não diria que não há ligação entre o alerta e as republicações: com o efeito de referência (+1,45 p.p.), um nulo aparece em 29% das vezes.
  - **2025 a 2028** (a última janela fecha em 30/04/2030): diria que um efeito médio de +1,92 p.p. ou mais é improvável, porque seria visto com 80% de chance, e que a DR desses exercícios fica, tipicamente, abaixo de +0,86 p.p. (o limite superior de 95% que o teste daria com a estimativa em zero). Não diria que não há ligação entre o alerta e as republicações: com o efeito de referência (+1,45 p.p.), um nulo aparece em 23% das vezes.
  - **2025 a 2029** (a última janela fecha em 30/04/2031): diria que um efeito médio de +1,70 p.p. ou mais é improvável, porque seria visto com 80% de chance, e que a DR desses exercícios fica, tipicamente, abaixo de +0,76 p.p. (o limite superior de 95% que o teste daria com a estimativa em zero). Não diria que não há ligação entre o alerta e as republicações: com o efeito de referência (+1,45 p.p.), um nulo aparece em 16% das vezes.
  - **Em nenhum desenho** um nulo diria algo sobre manipulação, sobre outros exercícios ou sobre o Brasil, nem decidiria as secundárias; e um resultado positivo também não provaria manipulação, porque o desfecho é a republicação declarada (8-K, item 4.02), e o alerta não é acusação.
- **Para a escolha de Roberto:** o menor desenho com pelo menos 80% de poder na principal tem os exercícios 2025 a 2029: 84%, com o cálculo depois de a última janela fechar, em 30/04/2031. As leituras intermediárias seguem a regra escrita acima.
- **Datas:** o pré-registro, o congelamento e o carimbo continuam até 31/03/2027 em qualquer desenho, porque vêm antes de qualquer leitura dos dados reservados; o número de exercícios define só a data do cálculo (a da tabela) e o tempo que a reserva do laboratório dura (seção 4).
- **Limites:** o efeito de cada exercício de 2011 a 2024 pode não valer de 2025 em diante; com 4 e 5 exercícios, os blocos de 2011 a 2024 são poucos (11 e 10) e se sobrepõem, e os da C1, em 2018 a 2024, são ainda menos (4 e 3); a (d) foi anotada depois de vistos os dados do US-EXP-008, e a C1 depois de vista a medida de 2018 a 2024; e tudo aqui é plano, sem ler nenhum dado reservado.
<!-- poder-alerta: fim do bloco gerado -->

<!-- poder-sequencial: inicio do bloco gerado -->
### Desenho sequencial em grupo da pergunta principal: uma análise intermediária com 3 exercícios e a final com 5 (cálculo por simulação; exploratório, não registrado)

> Gerado por `python -m chiocca.laboratorio.eua.poder_sequencial --documentos` a partir de [`PODER-SEQUENCIAL-v1.json`](laboratorio/resultados/PODER-SEQUENCIAL-v1.json), a pedido de Roberto (01/12/2026): só plano; a escolha do desenho é dele, até 26/02/2027. Nenhum dado novo: só os exercícios de 2011 a 2024 (34.984 empresa-anos avaliadas pelo v1, 5.959 companhias, 676 positivas).

- **O desenho:** a pergunta principal (o alerta do v1 dentro dos decis de alavancagem, pela DR dentro dos decis com o erro calibrado do bootstrap por companhia) com duas análises: a intermediária com os exercícios de 2025 a 2027, depois de a janela de 2027 fechar (30/04/2029), e a final com os de 2025 a 2029, depois de 30/04/2031. Teste unilateral de 5%, com as fronteiras de O'Brien-Fleming pelo gasto de alfa de Lan-DeMets e, para comparar, as de Pocock pelo mesmo gasto; só se para por eficácia, sem fronteira de futilidade. A fração de informação planejada da intermediária é 0,607 (a média, entre os blocos, das empresa-anos dos 3 primeiros exercícios sobre as dos 5); pela variância do erro nas réplicas, ela seria 0,641.
- **Como foi simulado:** cada réplica escolhe ao acaso um bloco de 5 exercícios seguidos de 2011 a 2024 (10 blocos) e sorteia, com reposição, as companhias do bloco; a intermediária usa as empresa-anos das mesmas companhias nos 3 primeiros exercícios do bloco, e a final, as dos 5, cada uma com o seu bootstrap por companhia (100 reamostragens). São 2.000 réplicas com efeito e 2.000 sem efeito (o desfecho sorteado de novo dentro de cada exercício e decil de alavancagem, o mesmo nas duas análises), com a semente 20270430.

| Fronteiras | alfa gasto na intermediária | fronteira z da intermediária | p nominal da intermediária | fronteira z da final | p nominal da final |
| --- | ---: | ---: | ---: | ---: | ---: |
| O'Brien-Fleming (Lan-DeMets) | 1,19% | 2,262 | 1,19% | 1,681 | 4,64% |
| Pocock (Lan-DeMets) | 3,57% | 1,803 | 3,57% | 1,914 | 2,78% |

| Fronteiras | poder total | parar na intermediária (com efeito) | rejeitar só na final | exercícios esperados | erro tipo I total (sem efeito) | erro tipo I na intermediária |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| O'Brien-Fleming (Lan-DeMets) | 84% | 47% | 37% | 4,060 | 3,5% | 0,7% |
| Pocock (Lan-DeMets) | 82% | 62% | 20% | 3,760 | 3,4% | 2,4% |
| sem intermediária, 5 exercícios | 85% | — | 85% | 5,000 | 4,0% | — |

- **Leitura, com o efeito de referência (+1,45 p.p., o de 2011 a 2024):** com O'Brien-Fleming, o poder total é 84%, e a chance de parar na intermediária, 47%; com Pocock, 82% e 62%. Sem a intermediária, o poder seria 85% com 5 exercícios e 66% com 3 (as mesmas réplicas, com a fronteira de 1,645). Com 3, o poder fica abaixo dos 71% do desenho fixo de 3 exercícios (bloco anterior) porque aqui os 3 exercícios são os primeiros de cada bloco de 5 (de 2011–2013 a 2020–2022), sem os blocos de 3 que terminam em 2023 e em 2024.
- **A correlação entre as duas estatísticas:** nas réplicas, 0,775 sem efeito e 0,680 com efeito; as fronteiras supõem 0,779 (a raiz da fração de informação). O erro tipo I por simulação mostra se a diferença pesa.
- **As secundárias** (a C1 e a variante (d)) só são testadas na análise final, com 5 exercícios; na intermediária, só descrevem. Com 5 exercícios, o poder da (d) é 54% (bloco anterior); o da C1 está no primeiro bloco desta seção.
- **As leituras anuais** (a de 2025, a de 2026 e a de 2028) continuam só descritivas: não decidem nada e não mudam o desenho. Só a intermediária de 2025 a 2027 pode parar o teste, e só se cruzar a fronteira.
- **Ressalva dos poucos blocos:** de 2011 a 2024 cabem só 10 blocos de 5 exercícios seguidos (de 2011–2015 a 2020–2024), e eles se sobrepõem; o efeito do v1 vai de +0,08 p.p. a +2,05 p.p. entre os blocos nos 3 primeiros exercícios e de +0,76 p.p. a +2,07 p.p. nos 5. O poder com 3 e 5 exercícios depende de poucos períodos distintos, e o efeito de 2025 em diante pode ser outro.
- **A escolha** entre o desenho fixo (1 a 5 exercícios, bloco anterior) e o sequencial é de Roberto, até 26/02/2027; o pré-registro, o congelamento e o carimbo continuam até 31/03/2027 em qualquer desenho.
<!-- poder-sequencial: fim do bloco gerado -->

<!-- poder-calibracao: inicio do bloco gerado -->
### Calibração do erro do desenho sequencial: 500 réplicas sem efeito com 1.000 reamostragens internas (cálculo por simulação; exploratório, não registrado)

> Gerado por `python -m chiocca.laboratorio.eua.poder_calibracao --documentos` a partir de [`PODER-CALIBRACAO-v1.json`](laboratorio/resultados/PODER-CALIBRACAO-v1.json), a pedido de Roberto (07/12/2026): só plano, antes do pré-registro. Nenhum dado novo: só os exercícios de 2011 a 2024 (34.984 empresa-anos avaliadas pelo v1, 5.959 companhias, 676 positivas).

- **Como foi simulado:** o desenho sequencial do bloco anterior (blocos de 5 exercícios seguidos de 2011 a 2024, a intermediária com os 3 primeiros, O'Brien-Fleming pelo gasto de Lan-DeMets, unilateral de 5%), agora com 1.000 reamostragens internas do bootstrap por companhia em cada análise de cada réplica, em 500 réplicas sem efeito e 500 com efeito, com a semente 20270430. As primeiras 100 reamostragens de cada réplica refazem o erro do bloco anterior nas mesmas réplicas. No bloco anterior, com 2.000 réplicas sem efeito e 100 reamostragens, as taxas sem efeito foram 4,0% no fixo de 5 exercícios e 3,5% no O'Brien-Fleming.

| Sem efeito | fixo de 5 exercícios | O'Brien-Fleming, total | O'Brien-Fleming, na intermediária | média de z na final | desvio de z na final |
| --- | ---: | ---: | ---: | ---: | ---: |
| erro com as primeiras 100 reamostragens | 5,4% | 5,6% | 1,4% | 0,007 | 1,078 |
| erro com as 1.000 reamostragens | 5,8% | 5,0% | 1,6% | 0,005 | 1,062 |

- **Erro de Monte Carlo:** com 500 réplicas, uma taxa de 5% tem erro de 1,0 p.p., e o intervalo de 95% vai a cerca de 1,9 p.p. para cada lado; as taxas da tabela, sozinhas, não separam 4% de 5%. Por isso a regra do diagnóstico, escrita antes de rodar, usa as razões abaixo, que são mais precisas.
- **As razões, na final:** o desvio das estimativas dentro de cada bloco sobre a média do erro com 1.000 reamostragens é 1,067 sem efeito (intervalo de 95%: 1,000 a 1,134) e 1,047 com efeito (0,982 a 1,113); na intermediária, sem efeito, 1,055. Perto de 1, o erro está calibrado; abaixo de 1, o erro é maior que a variação real, e o teste fica conservador. Nas mesmas réplicas sem efeito, o erro com as primeiras 100 reamostragens é, em média, 0,990 vezes o erro com 1.000.
- **Diagnóstico pela regra escrita antes: o teste é anticonservador, no limite.** Com mais reamostragens, a razão sem efeito tem o intervalo inteiro acima de 1, com o limite inferior em 1,0001: o erro do bootstrap fica um pouco abaixo do desvio das estimativas.
- **A calibração escolhida (decisão de Roberto de 07/12/2026, a opção (a)):** antes da comparação com as fronteiras de O'Brien-Fleming, a estatística z é dividida por 1,08 na intermediária e por 1,06 na final. Os fatores são os desvios de z sem efeito desta simulação (1,078 e 1,062), arredondados a duas casas e fixados agora no rascunho do pré-registro, sem nova estimação: o pré-registro prefere errar para o lado conservador.
- **O poder do desenho escolhido, com a correção:** 80,6% no O'Brien-Fleming (parar na intermediária: 38,8%), nas mesmas 500 réplicas com efeito; no fixo de 5 exercícios, 80,8%. Sem efeito, as taxas com a correção são 4,0% no O'Brien-Fleming e 4,2% no fixo, perto de 5% por construção: os fatores saíram das mesmas réplicas sem efeito, o que deixa essa conta otimista. O poder foi calculado com os fatores sem arredondar.
- **Para comparação, sem a correção:** 83,2% no O'Brien-Fleming e 83,6% no fixo de 5 exercícios, com 1.000 reamostragens, contra 84,2% e 84,6% no bloco anterior, com 100 reamostragens.
- **Ressalvas:** o nulo por sorteio dentro de exercício × decil é o do bloco anterior; o intervalo das razões usa a aproximação normal do desvio; de 2011 a 2024 cabem só 10 blocos de 5 exercícios, que se sobrepõem. Nada aqui é pré-registro: o rascunho só é congelado e carimbado com a aprovação de Roberto, até 31/03/2027.
<!-- poder-calibracao: fim do bloco gerado -->

<!-- poder-r2a: inicio do bloco gerado -->
### O R2a como secundária candidata: poder de 1 a 5 exercícios, sobreposição com a C1 e as famílias com Holm (cálculo por simulação; exploratório, não registrado)

> Gerado por `python -m chiocca.laboratorio.eua.poder_r2a --documentos` a partir de [`PODER-R2A-v1.json`](laboratorio/resultados/PODER-R2A-v1.json), a pedido de Roberto (07/12/2026): só plano; a escolha das secundárias, feita por Roberto depois destes números, está no último item. Nenhum dado novo: só os exercícios de 2011 a 2024 (34.984 empresa-anos avaliadas pelo v1, 5.959 companhias, 676 positivas), o R2a do US-EXP-006 v2 (30.137 empresa-anos com o R2a, 3.242 no alerta) e o M-score da variante (d) do US-EXP-008.

- **A pergunta candidata:** o alerta do R2a (o decil superior dentro de exercício × setor, como no US-EXP-006 v2) se liga às republicações dentro dos decis de alavancagem, pela DR dentro dos decis com o erro do bootstrap por companhia que refaz os decis (100 reamostragens), como a (d). O alerta é o da população, fixo por empresa-ano: as células de exercício × setor não são refeitas em cada réplica. A C1 entra pela medida (iii) do primeiro bloco desta seção (o coeficiente na logística com os decis de alavancagem, com o erro por linearização), refeita em cada réplica.
- **Como foi simulado:** as regras do bloco da (d), em duas molduras: blocos de exercícios seguidos de 2011 a 2024 (a do bloco da (d) e do desenho sequencial) e de 2018 a 2024 (a do primeiro bloco, o da C1, sem os exercícios de 2011 a 2016, em que as três candidatas foram escolhidas). São 2.000 réplicas com efeito e 1.000 sem efeito por desenho e moldura, com a semente 20270430; as três perguntas usam as mesmas companhias sorteadas em cada réplica.
- **Os efeitos verdadeiros das réplicas** (as medidas na população de cada moldura): a DR do alerta do R2a é +1,65 p.p. em 2011 a 2024 (a da parte A do US-EXP-006 v2) e +1,93 p.p. em 2018 a 2024; a da (d), +2,09 p.p. (a do US-EXP-008) e +2,52 p.p.; o coeficiente da C1, +0,54 e +0,80 (o do primeiro bloco). Os outros três números foram calculados agora, só para este plano.
- **A sobreposição, sem o desfecho:** de 2011 a 2024, 33% do topo de 5% do R2a, dentro de cada exercício, também está no topo de 5% da C1; de um exercício para outro, de 29% a 37%.

| Desenho | a última janela fecha em | C1, 2011 a 2024 | R2a, 2011 a 2024 | (d), 2011 a 2024 | C1, 2018 a 2024 | R2a, 2018 a 2024 | (d), 2018 a 2024 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2025 | 30/04/2027 | 21% | 22% | 22% | 26% | 27% | 30% |
| 2025 e 2026 | 30/04/2028 | 35% | 50% | 41% | 46% | 59% | 60% |
| 2025 a 2027 | 30/04/2029 | 42% | 63% | 49% | 59% | 75% | 71% |
| 2025 a 2028 | 30/04/2030 | 46% | 72% | 53% | 69% | 84% | 80% |
| 2025 a 2029 | 30/04/2031 | 47% | 80% | 54% | 79% | 92% | 94% |

- **Sem efeito** (o desfecho sorteado de novo dentro de cada exercício e decil de alavancagem), a taxa de rejeição de um teste de 5% vai de 3,9% a 6,5% na C1, de 1,1% a 3,1% no R2a e de 0,8% a 3,4% na (d), conforme o desenho e a moldura.

| Família (Holm a 5%), com 5 exercícios | moldura | C1 com Holm | R2a com Holm | (d) com Holm | alguma rejeita | alguma rejeita, sem efeito |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| {C1, R2a} | 2011 a 2024 | 44% | 72% | — | 75% | 3,0% |
| {C1, R2a} | 2018 a 2024 | 77% | 89% | — | 92% | 3,2% |
| {C1, (d)} | 2011 a 2024 | 41% | — | 48% | 58% | 3,7% |
| {C1, (d)} | 2018 a 2024 | 77% | — | 90% | 93% | 3,4% |
| {C1, R2a, (d)} | 2011 a 2024 | 39% | 66% | 46% | 74% | 2,9% |
| {C1, R2a, (d)} | 2018 a 2024 | 75% | 87% | 89% | 95% | 2,6% |

- **A correlação entre as perguntas:** com 5 exercícios, na moldura de 2011 a 2024, a correlação entre as estatísticas z das réplicas com efeito é 0,43 entre a C1 e o R2a, 0,36 entre a C1 e a (d) e 0,37 entre o R2a e a (d).
- **Na final do desenho sequencial:** as secundárias só são testadas na final, com os 5 exercícios, e os dados continuam a chegar mesmo que a principal pare na intermediária; o poder delas na final é, então, o da linha de 5 exercícios e o da tabela das famílias. Essa leitura (as secundárias testadas na final mesmo depois de uma parada na intermediária) foi confirmada por Roberto em 07/12/2026 e está no rascunho do pré-registro.
- **Ressalvas:** a moldura de 2011 a 2024 inclui os exercícios em que a C1, o R2a e a (d) foram escolhidos, o que favorece as três; a de 2018 a 2024 tem só 3 blocos de 5 exercícios, que se sobrepõem. O alerta do R2a fixo por empresa-ano ignora a variação das células de setor entre amostras. O efeito de 2025 em diante pode ser outro.
- **A escolha (decisão de Roberto de 07/12/2026):** as secundárias são {C1, R2a}, com Holm a 5%, testadas só na final, com os 5 exercícios; a (d) sai das secundárias e fica só como descrição na final. Nada aqui é pré-registro: o rascunho só é congelado e carimbado com a aprovação de Roberto, até 31/03/2027.
<!-- poder-r2a: fim do bloco gerado -->

## 11. Referências do laboratório

Só citação: nenhum código nem dado dessas fontes entra no repositório. As referências gerais do projeto, com Walker (2021), ficam em [`docs/referencias.md`](referencias.md).

- Gow, I. D. e Ding, T. (2024). *Empirical Research in Accounting: Tools and Methods*. CRC Press. Versão on-line em iangow.github.io/far_book; a edição em Python Polars, a de referência para o laboratório, em iangow.github.io/era_pl_book. Capítulos usados: 15 (accruals), 16 (gerenciamento de resultados) e 26 (previsão).
- Gow, I. D. "Should Bao et al. (2020) be retracted?" Nota on-line, iangow.github.io/notes/published/bklyz.html.
- Gow, I. D. "How common are direct-method cash flow statements?" Nota on-line, iangow.github.io/notes/cash-flows/index.html.
- Dechow, P. M., Sloan, R. G. e Sweeney, A. P. (1995). Detecting earnings management. *The Accounting Review* 70(2):193-225.
- Dechow, P. M. e Dichev, I. D. (2002). The quality of accruals and earnings: the role of accrual estimation errors. *The Accounting Review* 77(suplemento):35-59.
- Hribar, P. e Collins, D. W. (2002). Errors in estimating accruals: implications for empirical research. *Journal of Accounting Research* 40(1):105-134.
- Gow, I. D., Ormazabal, G. e Taylor, D. J. (2010). Correcting for Cross-Sectional and Time-Series Dependence in Accounting Research. *The Accounting Review* 85(2):483-512. DOI `10.2308/accr.2010.85.2.483`.
- Bao, Y., Ke, B., Li, B., Yu, Y. J. e Zhang, J. (2020). Detecting accounting fraud in publicly traded U.S. firms using a machine learning approach. *Journal of Accounting Research* 58(1):199-235; errata em *Journal of Accounting Research* 60(4):1635-1646, 2022.
- Dyck, A., Morse, A. e Zingales, L. (2024). How pervasive is corporate fraud? *Review of Accounting Studies* 29(1):736-769. DOI `10.1007/s11142-022-09738-5`.
- Kothari, S. P., Leone, A. J. e Wasley, C. E. (2005). Performance matched discretionary accrual measures. *Journal of Accounting and Economics* 39(1):163-197. DOI `10.1016/j.jacceco.2004.11.002`.
- Collins, D. W., Pungaliya, R. S. e Vijh, A. M. (2017). The Effects of Firm Growth and Model Specification Choices on Tests of Earnings Management in Quarterly Settings. *The Accounting Review* 92(2):69-100. DOI `10.2308/accr-51551`.

