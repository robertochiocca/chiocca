# Ficha US-EXP-009, versão 1: o R2a e a C1 dentro dos decis de ROA e de crescimento das vendas

> **exploratório, não registrado.** Gerada por `python -m chiocca.laboratorio.registro --documentos` a partir de `US-EXP-009-v1.json`; ficha 7 da fila do [laboratório dos EUA](../../laboratorio-eua.md). Ainda sem a aprovação de Roberto: nada roda antes dela.

- **Classificação:** exploratório
- **Usa o desfecho:** sim
- **Exercícios:** de 2011 a 2024
- **Universo:** As avaliadas pelo v1 de 2011 a 2024 (34.984 empresa-anos, 5.959 companhias), como no US-EXP-005. A pergunta é medida na amostra comum: as empresa-anos do universo com o ROA, com o crescimento das vendas e com a alavancagem, para que entre as colunas só mude a variável dos decis. As que ficam fora da amostra comum são contadas, por motivo e por exercício, com as positivas entre elas como agregado; a ponte para a confirmação (as mesmas medidas dentro dos decis de alavancagem) é medida também no universo inteiro.

## Objetivo

Responder à pergunta do plano de Roberto de 09/12/2026 (item 5): o R2a e a C1, as secundárias da confirmação, continuam ligados ao desfecho (o 8-K com o item 4.02 nos 12 meses depois do corte) dentro de decis de ROA e de crescimento das vendas? A resposta diz se a ligação do R2a é artefato de crescimento. Só descrição, nos exercícios de 2011 a 2024, sem escolha de candidata, com as definições de ROA e de crescimento das vendas da confirmação (rascunho do pré-registro, seção 1.3), a precisão nos 5% e 10% do topo com a taxa de base ao lado e a alavancagem como comparação. A motivação vem de Kothari, Leone e Wasley (2005) e de Collins, Pungaliya e Vijh (2017).

## Hipótese

Proposta de Claude, para a aprovação de Roberto: Kothari, Leone e Wasley (2005) mostram que as medidas de accruals discricionários ficam mal especificadas em companhias de desempenho extremo e propõem comparar companhias de ROA parecido; Collins, Pungaliya e Vijh (2017), em dados trimestrais, apontam o mesmo problema para o crescimento da companhia. O R2a já desconta dos fornecedores o crescimento do custo: esperamos que a DR do alerta dele dentro dos decis de crescimento das vendas fique perto da DR dentro dos decis de alavancagem e acima de zero. A C1 tem o TATA, os accruals totais sobre o ativo, que andam com o lucro: esperamos que o coeficiente dela caia mais dentro dos decis de ROA do que dentro dos de alavancagem. Não há expectativa numérica.

## Linhas de base

- A alavancagem, a comparação: as mesmas medidas dentro dos 10 decis de alavancagem de cada exercício (a conta da confirmação); e, na precisão, a ordenação pelo passivo total ÷ ativo total da tabela (a da regra boba), com o desempate da função congelada ordem_da_regra_boba do estudo 2, como no US-EXP-005.
- O sorteio com o mesmo orçamento, cuja precisão esperada é a taxa de base (as positivas ÷ as empresa-anos da mesma amostra), analítica, sem semente: ela fica ao lado de cada precisão.

## Métricas

- Parte A, a pergunta (amostra comum): para o alerta do R2a, a DR sem estratificar e a DR dentro dos 10 decis de alavancagem, de ROA e de crescimento das vendas de cada exercício, combinada como no US-EXP-005, pela função da confirmação (calculo.dr_nos_decis): o erro pelo bootstrap por companhia que refaz os decis a cada reamostragem, z = DR ÷ erro e o intervalo DR ± 1,96 × erro. Para a C1, o coeficiente do percentil numa logística com as dummies dos 10 decis de cada uma das três variáveis, com o erro agrupado por companhia pela linearização (poder_r2a.logistica_c1, a conta da secundária da C1, trocando só a variável dos decis), z e o intervalo coeficiente ± 1,96 × erro. Tudo como descrição.
- Ponte para a confirmação (universo inteiro): as mesmas duas medidas dentro dos decis de alavancagem, para mostrar o que muda só com a restrição à amostra comum.
- Parte B, a precisão (no universo inteiro e na amostra comum): a precisão e o lift (precisão ÷ taxa de base) nos orçamentos de 5% e 10% (k = ⌈p × n⌉, sobre a lista de 2011 a 2024, como no US-EXP-005) das ordenações do R2a, da C1 e da alavancagem, com a taxa de base ao lado; e a diferença pareada de precisão do R2a e da C1 contra a alavancagem, com o bootstrap por companhia (a função congelada do estudo 2) e o limite inferior unilateral de 95%, como descrição.
- Parte B, a precisão dentro dos decis (amostra comum): o topo de 5% e de 10% do R2a e da C1 escolhido dentro de cada célula de exercício × decil de ROA, depois de exercício × decil de crescimento das vendas e, como comparação, de exercício × decil de alavancagem (k = ⌈p × n⌉ da célula, sem valor no fim), juntado em 2011 a 2024; a precisão desse topo, ao lado da taxa de base. É a precisão de quem não pode escolher pelo ROA nem pelo crescimento.
- Descrição sem o desfecho: quantas empresa-anos têm o ROA, o crescimento das vendas e os dois, por exercício, e por que faltam (conta ausente, ativo médio ≤ 0, receita em t−1 ≤ 0); a fração do alerta do R2a e o percentil médio da C1 em cada decil de ROA e de crescimento das vendas, em 2011 a 2024; e a correlação de Spearman, dentro de cada exercício, do R2a e da C1 com o ROA e com o crescimento das vendas (a mediana entre os exercícios, com a menor e a maior).

## Parâmetros e sementes

- **Semente:** 20270430
- **Reamostragens:** 10000
- Decis: 10 por variável, dentro de cada exercício, por qcut sobre rank(method="first") (us_exp_005.decis; no bootstrap, a função equivalente poder_alerta.decis), refeitos na amostra em que cada medida é feita; a empresa-ano sem o valor fica fora dos decis e é contada.
- Alerta do R2a: o da confirmação (poder_r2a.alerta_r2a), o decil superior dentro de exercício × setor (SIC de 2 dígitos; setores com menos de 5 companhias com o R2a juntados em "outros" dentro do exercício), calculado entre as avaliadas pelo v1 que têm o R2a; sem o R2a, fora de alerta. É calculado uma vez, no universo inteiro, e depois restrito à amostra comum.
- C1: o maior percentil, dentro do exercício, entre o TATA, o DSRI e o salto do DPO (us_exp_008.c1, a do US-EXP-005). Na logística, o percentil é refeito dentro de cada exercício da amostra, como faz a função da secundária; na precisão, a ordenação é pelo percentil do universo, o maior primeiro e sem valor no fim. Na ordenação do R2a, o valor do R2a, o maior primeiro e sem valor no fim, como no US-EXP-007.
- Orçamentos: 5% e 10%. Bootstrap: por companhia, 10.000 reamostragens, semente 20270430. Intervalos de 95%: ± 1,96 × erro na parte A, como na confirmação; o limite inferior unilateral de 95% na diferença de precisão, como no US-EXP-005.
- Células: nenhuma célula publicada com menos de 5 companhias; as contagens de 1 a 4 aparecem como "menos de 5".

## Decisões escritas antes de rodar

- **A pergunta e o que ela não decide:** Pedido de Roberto de 09/12/2026 (item 5 do plano até o congelamento): só descrição, em 2011 a 2024, sem escolha de candidata. Nada desta ficha muda a confirmação: as secundárias (a C1 e o R2a) foram escolhidas em 07/12/2026 e só reabrem com um motivo novo e escrito, por decisão de Roberto, antes do congelamento (31/03/2027). O resultado vai a Roberto, que decide; a ficha da injeção sintética vem depois dessa decisão (item 7 do plano).
- **As definições do ROA e do crescimento das vendas:** As da confirmação (rascunho do pré-registro, seção 1.3; item 4 do plano), pelas mesmas funções, sem cópia: ROA = lucro líquido em t (lucro_liquido: NetIncomeLoss, senão ProfitLoss) ÷ ativo médio [(ativo total em t + ativo total em t−1) ÷ 2] (calculo.roa); crescimento das vendas = (receita em t − receita em t−1) ÷ receita em t−1 (receita_liquida; calculo.crescimento_das_vendas). Sem a conta, com o ativo médio ≤ 0 ou com a receita em t−1 ≤ 0, o valor fica ausente e é contado. As contas são as do mapa congelado em t e em t−1 da versão pública no corte (mapa.contas), lidas pela reserva do laboratório (só exercícios de 2011 a 2024, com o filtro antes da leitura), como no US-EXP-006 v2.
- **O R2a e a C1, os mesmos da confirmação:** R2a = [(fornecedores em t − fornecedores em t−1) − fornecedores em t−1 × (custo em t − custo em t−1) ÷ custo em t−1] ÷ ativo médio (us_exp_006_v2.r2a), com as mesmas contas. O alerta do R2a e a medida da C1 são os da confirmação (calculo.dr_nos_decis e poder_r2a.logistica_c1); só a variável dos decis muda. Antes de medir: o universo e as DR têm de bater com o resultado registrado (us_exp_005.confere_registrado), o R2a refeito com o da tabela intermediária do US-EXP-006 v2 e a C1 com a do resultado do US-EXP-005; se algum não bater, nada é medido.
- **Por que a amostra comum:** Sem o ROA ou o crescimento das vendas, a empresa-ano fica fora dos decis daquela variável; se cada coluna usasse a própria amostra, a diferença entre as colunas misturaria a variável dos decis com a troca de empresa-anos. Na amostra comum, só a variável muda. A ponte (as medidas dentro dos decis de alavancagem no universo inteiro) mostra o efeito da restrição. As que ficam fora da amostra comum (por exemplo, sem receita em t−1, como as companhias novas) não são descritas por esta ficha; elas e as positivas entre elas são contadas.
- **Leitura escrita antes, sem decisão:** Para cada variável de decis (ROA e crescimento das vendas), com a alavancagem na mesma amostra como comparação: o R2a continua ligado ao desfecho dentro dos decis se o intervalo de 95% da DR do alerta ficar acima de zero; a C1, se o intervalo de 95% do coeficiente ficar acima de zero. Se o intervalo do R2a dentro dos decis de crescimento das vendas incluir o zero enquanto o de dentro dos decis de alavancagem fica acima de zero, a ligação do R2a passa, nestes dados, pelo crescimento: é o artefato de crescimento da pergunta; o mesmo vale para a C1 e para o ROA. Se os dois intervalos incluírem o zero, a amostra não distingue. A precisão e o lift descrevem o tamanho, ao lado da taxa de base. Essa leitura não escolhe nem descarta candidata: é a forma de relatar, escrita antes de ver os números.
- **Por que 2011 a 2024 sem divisão no tempo:** Nada é escolhido, então não há período de escolha a proteger: a ficha descreve os 14 exercícios de uma vez, como a parte A do US-EXP-005 e do US-EXP-006 v2. Todos já foram vistos (o R2a e a C1 foram escolhidos com 2011 a 2016 e medidos em 2018 a 2024), e por isso o resultado é descrição, não teste.
- **Saída:** Só agregados, num JSON em docs/laboratorio/resultados/ e num documento gerado em PT e EN, sem nenhuma lista de companhias, nem no log; nenhuma célula com menos de 5 companhias; os valores por empresa-ano ficam em resultados/laboratorio/, fora do Git. Depois, um relatório curto. O laboratório chama as funções da confirmação sem mudar nenhuma linha delas e não lê nada pela reserva da confirmação (exercícios de 2025 em diante); nada entra no produto.

## Entradas

| Entrada | SHA-256 registrado |
| --- | --- |
| `fsds` | `6f8cc3e704d4b53d08a37591ea7721d3b527d3bc8ac730559590b46086072f0c` |
| `tabela_eua` | `01b036563b7994fb95bd3c01aded0a97db1b5eb032e5031274665795e333bc64` |

## Ambiente

- Python `3.13`
- `requirements-lock.txt`: `86cae631e337d1bf1e9388acbc87e93db22098ccb267e58c489938a29e39b148`

## O que o resultado não pode dizer

- Todos os exercícios de 2011 a 2024 já foram vistos: o R2a e a C1 foram escolhidos com 2011 a 2016 e medidos em 2018 a 2024, e o período entrou no resultado registrado como agregado. É descrição, não teste; só a confirmação, nos exercícios de 2025 em diante, testa.
- Dez decis são um controle grosso: dentro de cada decil o ROA e o crescimento ainda variam; uma ligação que sobra dentro dos decis não prova que o sinal independe do desempenho, e uma que some não prova que o sinal é só desempenho. A DR descreve associação, não causa.
- As definições são as da confirmação, escolhidas por nós, sem teste de sensibilidade: o ROA usa o lucro líquido inteiro (com os itens não recorrentes e as operações descontinuadas), e o crescimento das vendas inclui o que vem de aquisições.
- São muitas medidas (dois sinais, três variáveis de decis, dois orçamentos, duas amostras), sem correção para comparações múltiplas: os intervalos são descrição e não servem para escolher.
- A amostra comum deixa de fora as empresa-anos sem t−1, com receita em t−1 ausente ou ≤ 0 e com ativo médio ≤ 0; sobre elas, o resultado não diz nada.
- O desfecho é a declaração de não confiabilidade, e a ausência dele não prova ausência de problema. Um alerta não é acusação. Os EUA não valem automaticamente para o Brasil.
