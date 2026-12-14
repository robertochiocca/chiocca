# Ficha BR-EXP-001, versão 1: injeção sintética de manipulação conhecida no Brasil: a sensibilidade do alerta do v1 e de cada parte dele

> **exploratório, não registrado.** Gerada por `python -m chiocca.laboratorio.ficha_br --documentos` a partir de `BR-EXP-001-v1.json`; ficha 1 da fila do laboratório do Brasil, separada da fila dos EUA (a regra de um experimento por vez vale para as duas). Ainda sem a aprovação de Roberto: nada roda antes dela.

- **Classificação:** exploratório
- **Usa o desfecho:** não
- **Exercícios:** de 2010 a 2023
- **Universo:** As empresa-anos não financeiras avaliadas pelo v1 de 2010 a 2023 no estudo 1 (3.345 em alerta de 6.704 avaliadas; docs/resultados_numeros.json, taxa.nf), da base remontada por `python -m chiocca.montar_base_ate_2023` (versões da época, entregues até a data de corte, no máximo 30/04/2024) e dos sinais de `python -m chiocca.sinais_amostra`. As financeiras ficam fora, como no estudo 1. Cada mecânica vale nas elegíveis: as contas que ela precisa existem, e nenhum saldo que ela reduz fica negativo no maior tamanho; as mesmas empresa-anos recebem os quatro tamanhos. As não elegíveis são contadas, por motivo e por exercício. Para cada sinal, a medida é feita nas elegíveis com o sinal calculável antes da injeção.

## Objetivo

Medir, por pedido de Roberto de 14/12/2026 (item 6), quanto o alerta do v1 brasileiro nas não financeiras e cada parte dele (o M-score acima de −1,78, o salto do DPO no decil superior do exercício e o juro implícito acima do CDI médio do ano mais 10 p.p.) respondem a uma manipulação conhecida, injetada por nós: despesa pelo passivo circulante, receita pelos recebíveis e margem, de 1%, 2%, 5% e 10% do ativo total do exercício anterior, com o desenho do US-EXP-010 (Dechow, Sloan e Sweeney, 1995, citado pelo capítulo 16 de Gow e Ding, 2024; o artigo não foi lido) e uma troca na margem: o custo dela vai para fornecedores pela proporção da própria companhia (fornecedores ÷ custo das vendas em t). Cada empresa-ano não financeira avaliada pelo v1 de 2010 a 2023 recebe cada injeção sozinha, só no exercício t, e a medida é a taxa de alerta depois da injeção ao lado da taxa antes, nas mesmas empresa-anos. Mede sensibilidade, não eficácia: a mecânica é escolhida por nós. Não usa o desfecho nem o gabarito, não toca o estudo 2 nem as listas lacradas, e só saem agregados. Nada roda antes da aprovação de Roberto.

## Hipótese

Hipótese do agente (Claude), escrita antes de rodar, para a aprovação de Roberto: (1) a taxa antes é alta: no estudo 1, 3.345 de 6.704 empresa-anos não financeiras avaliadas de 2010 a 2023 estavam em alerta (49,9%), então a diferença na taxa fica limitada pela metade que já está em alerta, e a fração das que não estavam e entram é a medida mais informativa; (2) a sensibilidade cresce com o tamanho; (3) o salto do DPO e o juro implícito não mudam em nenhuma das três mecânicas, por construção (são controles negativos exatos), então o alerta do v1 só muda pelo M-score, e a resposta do v1 é menor que a do M-score sozinho, porque parte das que entram pelo M-score já estava em alerta pelo DPO ou pelo juro; (4) o M-score deve responder mais na receita e na margem que na despesa, porque elas mexem em mais componentes: na receita, o GMI e o AQI puxam o M-score para baixo e os outros cinco que mudam puxam para cima; na despesa, só o TATA e o LVGI mudam, e os dois puxam para cima (o LVGI cai, com coeficiente negativo, −0,327); (5) na margem, sem teto para a receita fictícia, o M-score deve responder mais que na receita no mesmo tamanho, porque a receita fictícia é maior que o lucro injetado. Não há expectativa numérica por célula.

## Linhas de base

- A taxa de alerta antes da injeção, nas mesmas empresa-anos (os números como entregues): o ponto de partida de cada medida.
- A injeção de 0%, como conferência: com ela, cada sinal e cada alerta têm de ser iguais aos da execução limpa de `chiocca.sinais_amostra`, e as não financeiras, as avaliadas e as em alerta pelo v1 em cada exercício têm de bater com o resultado registrado do estudo 1 (docs/resultados_numeros.json, taxa.nf); se algum não bater, nada é medido.
- Os controles negativos exatos: o juro implícito fica exatamente igual nas três mecânicas (nenhuma toca a despesa financeira nem os empréstimos); o salto do DPO fica exatamente igual na despesa e na receita (nem fornecedores nem o custo das vendas mudam) e, na margem, igual pela proporção (fornecedores ÷ custo das vendas em t não muda), com tolerância de `1e-9` dia no valor, por arredondamento; na despesa, seis dos oito componentes do M-score (o DSRI, o GMI, o AQI, o SGI, o DEPI e o SGAI) ficam exatamente iguais, e o DEPI fica exatamente igual nas três.

## Métricas

- Para cada mecânica, tamanho e sinal (o alerta do v1 e as três partes dele: o M-score acima de −1,78, o salto do DPO no decil superior e o juro implícito acima do CDI médio mais 10 p.p.): as empresa-anos e as companhias medidas, a taxa de alerta antes e depois, a diferença (depois − antes), a fração das que não estavam em alerta e entram e a das que estavam e saem. A diferença tem o erro pelo bootstrap por companhia e o intervalo diferença ± 1,96 × erro.
- O tamanho da mudança, na unidade de cada sinal: a mediana e os percentis 10 e 90 da variação do M-score e de cada um dos oito componentes, por mecânica e tamanho; na margem, também a receita fictícia G ÷ ativo total em t−1 e G ÷ receita em t (a mediana e os percentis 90 e 99) e a proporção de fornecedores p (a mediana e os percentis 10 e 90).
- As mesmas medidas na interseção das elegíveis das três mecânicas, para comparar as mecânicas nas mesmas empresa-anos; e, por exercício, só a diferença do v1 em cada mecânica e tamanho, com a menor e a maior entre os exercícios. Tudo como descrição.
- Na margem, ao lado da medida principal (sem teto para G, como no livro e no US-EXP-010), as mesmas medidas no recorte com G ≤ receita em t, marcadas como recorte, com a contagem de quantas elegíveis da margem ficam nele, por exercício e tamanho.
- A elegibilidade: quantas empresa-anos e companhias recebem cada mecânica e por que as outras não recebem (conta ausente, saldo que ficaria negativo, proporção de fornecedores acima de 1, sem margem mediana positiva com pelo menos 3 exercícios), por exercício; e, para cada sinal, quantas elegíveis ficam fora da medida porque o sinal não é calculável antes ou deixa de ser depois.

## Parâmetros e sementes

- **Semente:** 20261214
- **Reamostragens:** 10000
- Tamanhos: 1%, 2%, 5% e 10% do ativo total em t−1 (a coluna do exercício anterior da mesma DFP, como nos sinais do v1): X = tamanho × ativo total em t−1, com ativo total em t−1 > 0; e 0% só para a conferência.
- Limites, todos da população limpa: o corte do M-score (−1,78, sinais_amostra.CORTE_M) e o do juro implícito (10 p.p. acima do CDI médio do ano, sinais_amostra.SPREAD_PP, com cdi.medio), fixos; o percentil 90 do salto do DPO nas não financeiras de cada exercício (sinais_amostra.decil_superior, o limite_p90 da execução limpa).
- Margem: m = a mediana do lucro líquido (3.11) ÷ receita (3.01) da própria companhia nos outros exercícios do universo com receita maior que zero, com pelo menos 3, como no US-EXP-010; G = X ÷ m, só com m > 0. Proporção de fornecedores: p = fornecedores (2.01.02) ÷ |custo das vendas (3.02)| em t, como entregue, só com 0 ≤ p ≤ 1. Recorte: G ≤ receita em t, julgado em cada tamanho.
- Bootstrap: por companhia, pelas somas de cada companhia, 10.000 reamostragens, semente 20261214; intervalo de 95%: diferença ± 1,96 × erro, como no US-EXP-010.
- Células: nenhuma célula publicada com menos de 5 companhias; as contagens de 1 a 4 aparecem como "menos de 5".

## Decisões escritas antes de rodar

- **A pergunta e o que ela não decide:** Pedido de Roberto de 14/12/2026 (item 6): ficha para aprovação, sem rodar. Mede sensibilidade, não eficácia: a mecânica é escolhida por nós, então o resultado diz quanto o alerta do v1 responde a esta manipulação, e não quanto ele encontra manipulação de verdade. O resultado não escolhe, não descarta nem muda sinal, não muda o estudo 2, a política de sinais nem o produto, e a ficha não traz sinal novo.
- **Quando roda, e o que não toca:** Só depois da aprovação de Roberto, gravada nesta ficha num commit próprio, e sem outro experimento do laboratório rodando. Não lê o desfecho nem o gabarito (os arquivos data/gabarito_*.csv e os casos em observação), não abre as listas lacradas do estudo 2 (a do v1, de 21/11/2026, e a do v2, de 23/11/2026) e não lê nenhum exercício de 2024 em diante: a base é a de 2010 a 2023, pelo lacre do produto. O módulo do experimento não importa nada do estudo 2 (chiocca.v2.estudo2) nem do motor v2, e um teste confere.
- **O que vale para as três mecânicas:** Como no US-EXP-010: o valor X = tamanho × ativo total em t−1 entra só no exercício t (a coluna do último exercício da DFP); a coluna do exercício anterior fica como entregue. Sem imposto: o lucro sobe X inteiro. Mudam juntas todas as contas do mapa (variaveis.CONTAS) que os sinais do v1 leem, e o balanço fecha: o ativo total (1) muda o mesmo que o passivo circulante (2.01) mais o patrimônio líquido (2.03). O caixa e o caixa operacional (6.01) não mudam: a manipulação é só de accruals. Os subtotais do resultado (3.05, 3.07, 3.09 e 3.11) e o patrimônio líquido (2.03) sobem X. As contas que a mecânica muda e que a empresa-ano não tem continuam ausentes.
- **A despesa pelo passivo circulante:** Uma despesa de X deixa de ser reconhecida em t. O passivo circulante (2.01) cai X, na parte fora de fornecedores (2.01.02) e de empréstimos (2.01.04), que não mudam; o ativo total não muda. Nenhuma linha de despesa mapeada muda (nem o custo das vendas, 3.02, nem as despesas de vendas e administrativas, 3.04.01 e 3.04.02): a despesa omitida sai das outras despesas operacionais, fora das linhas que os sinais leem, como no livro, em que só o passivo circulante muda. No M-score, só o TATA e o LVGI mudam.
- **A receita pelos recebíveis:** Uma receita fictícia de X, a prazo, sem custo. A receita (3.01), as contas a receber (1.01.03), o ativo circulante (1.01) e o ativo total (1) sobem X; o resultado bruto (3.03), os subtotais do resultado e o patrimônio líquido sobem X; o custo e as despesas não mudam. No livro, as vendas caem X em t+1; aqui só t é medido.
- **A margem, com fornecedores pela proporção da companhia:** Uma receita fictícia G = X ÷ m, a prazo, com o custo dela, G − X, de modo que o lucro sobe X; m como no US-EXP-010. A receita, as contas a receber, o ativo circulante e o ativo total sobem G; o custo das vendas sobe G − X em valor absoluto; o resultado bruto, os subtotais do resultado e o patrimônio líquido sobem X. O passivo circulante sobe G − X: fornecedores sobem p × (G − X), com p = fornecedores ÷ |custo das vendas| da própria companhia em t, e o resto, (1 − p) × (G − X), fica no passivo circulante fora de fornecedores e de empréstimos. É a troca pedida por Roberto em 14/12/2026 em relação ao US-EXP-010, em que o custo ia todo para fornecedores e a margem media a mecânica, não a sensibilidade (decisão de Roberto de 14/12/2026 sobre o resultado do US-EXP-010): com o p da própria companhia, o prazo de fornecedores em t não muda, e o salto do DPO fica igual. Sem m > 0 com pelo menos 3 outros exercícios, ou com p acima de 1 (prazo acima de 365 dias), a empresa-ano não é elegível para a margem. A medida principal fica sem teto para G; o recorte G ≤ receita em t vem ao lado, como no US-EXP-010.
- **Quem recebe cada injeção e os dados ausentes:** Todas: não financeira avaliada pelo v1 e ativo total em t−1 > 0. Despesa: passivo circulante em t presente, e o passivo circulante menos fornecedores e empréstimos de curto prazo (ausentes contam zero) de pelo menos 10% do ativo total em t−1, para que nenhum saldo fique negativo no maior tamanho. Receita: receita e contas a receber em t presentes. Margem: as da receita, mais o custo das vendas diferente de zero e fornecedores em t presentes, 0 ≤ p ≤ 1 e m > 0 com pelo menos 3 outros exercícios. A elegibilidade é julgada no maior tamanho, então as mesmas empresa-anos recebem os quatro tamanhos. Para cada sinal, entra na medida a elegível com o sinal calculável antes; se ele deixar de ser calculável depois, a empresa-ano sai da medida daquele sinal, antes e depois, e é contada. No v1, a empresa-ano sai da medida se alguma das três partes deixar de ser calculável depois da injeção, ou passar a ser, como no US-EXP-010.
- **Uma de cada vez, com os limites limpos:** Cada empresa-ano recebe a injeção sozinha; as outras ficam como entregues. O percentil 90 do salto do DPO de cada exercício é o da população limpa, e os cortes do M-score e do juro são fixos; a empresa-ano injetada é comparada com o limite limpo do seu exercício. Se todas fossem injetadas de uma vez, o limite andaria com a injeção.
- **Unidade de análise e sementes:** A unidade é a empresa-ano. Não há sorteio: toda empresa-ano elegível recebe cada mecânica em cada tamanho. O único acaso é o bootstrap por companhia, com a semente 20261214 e 10.000 reamostragens, que reamostra as companhias e refaz as taxas antes e depois; os limites ficam fixos, e o erro não inclui a variação deles.
- **As funções e as conferências antes de medir:** Os sinais vêm das funções congeladas do v1, chamadas sem mudar nenhuma linha: mscore.calcula, dpo.variacao, juro_implicito.juro e juro_implicito.spread_pp com cdi.medio, sobre as leituras de variaveis.le_ordem (t e t−1), como em sinais_amostra.sinais_nao_financeira; as regras de alerta são as de sinais_amostra (CORTE_M, SPREAD_PP e o decil superior do exercício). A injeção é uma função nova do módulo deste experimento, que muda cópias dos valores de t; a base não muda. Um teste sintético confere cada mecânica à mão (o balanço fecha, o caixa operacional não muda e, na margem, o prazo de fornecedores em t não muda). Antes de medir: a execução limpa tem de reproduzir o resultado registrado do estudo 1 (as não financeiras, as avaliadas e as em alerta pelo v1 em cada exercício, docs/resultados_numeros.json, taxa.nf); a injeção de 0% tem de reproduzir cada sinal e cada alerta; e os controles negativos exatos têm de dar diferença zero. Se algum não bater, nada é medido, e vai a Roberto.
- **Leitura escrita antes, sem decisão:** Para cada mecânica, tamanho e sinal: "sensível" se o intervalo de 95% da diferença (depois − antes) ficar acima de zero; "sem diferença distinguível" se incluir o zero; "na direção contrária" se ficar abaixo de zero. Os controles negativos exatos que não derem zero param a leitura: o resultado é relatado como "controle negativo falhou", nada mais é lido, e vai a Roberto. Na margem, a leitura do recorte vem ao lado da principal, marcada como recorte. A frase do livro (seção 16.3, no texto da figura 16.1: "power is generally well under 50% for earnings management less than 10% of assets") é comparada com as taxas depois em 1%, 2% e 5% só como descrição, com a ressalva de que a taxa antes já é de 49,9%. Relatamos sempre o número medido, a taxa antes ao lado e a largura de cada intervalo. A leitura não escolhe nada.
- **Por que 2010 a 2023, as não financeiras e sem o desfecho:** A injeção não usa o desfecho: os 14 exercícios do estudo 1 servem como uma população de números entregues, não como teste. Pelo lacre do produto, nada de 2024 em diante é lido. As financeiras ficam fora, como no estudo 1: o alerta delas é outro (o peso de ganhos não recorrentes, achado por texto nas linhas da DRE), e as três mecânicas são escritas nas contas do plano não financeiro.
- **O que muda em relação ao US-EXP-010:** As contas são as da DFP (códigos acima), não as do XBRL; os exercícios são de 2010 a 2023; só o v1 e as três partes dele são medidos (sem a C1, o R2a, o R2b e o R4); a margem leva o custo para fornecedores pela proporção da companhia, e não todo; por isso o salto do DPO fica exatamente igual também na margem (o juro implícito já ficava igual nas três, como no US-EXP-010); e a despesa sai do passivo circulante fora de fornecedores e de empréstimos (no US-EXP-010, com a tag larga, saía também de fornecedores). Dechow, Sloan e Sweeney (1995) continua citado pelo capítulo 16 de Gow e Ding (2024), sem o artigo lido, e nenhum código nem dado do livro entra no repositório.
- **Entradas:** Os SHA-256 registrados são os dos arquivos que a montagem da base lê, do manifesto versionado (data/manifesto_brutos.csv): a DFP e o FCA (o setor) de 2010 a 2023 e o cadastro das companhias; e o da série do CDI (data/cdi_sgs4389.csv, no registro congelado do estudo 2). Os documentos do ENET que a base usa ficam no cache, fora do Git, sem SHA aqui; a conferência da execução limpa contra o resultado registrado do estudo 1 cobre a base inteira. A base não está montada no ambiente em que esta ficha foi escrita, e nada foi lido dela.
- **Saída:** Só agregados, num JSON em docs/laboratorio/brasil/resultados/ e num documento gerado em PT e EN, sem nenhuma lista de companhias, nem no log; nenhuma célula com menos de 5 companhias; os valores por empresa-ano ficam em resultados/laboratorio/, fora do Git. Depois, um relatório curto. Nada entra no produto.

## Entradas

| Entrada | SHA-256 registrado |
| --- | --- |
| `dfp_2010` | `c6a9c95c2510e8a71bb583084492e9c52c3f423a3be56f1c5d2dd4f6960677ff` |
| `dfp_2011` | `858423fba40124d7a30abea4e70248f7251e1d2c792e9fcece5a57afd3115f34` |
| `dfp_2012` | `3aff7a726d324d29924887eed45bbc58bc30b66cd9079bafe701d55efdfe0849` |
| `dfp_2013` | `ef379ac9aab9567434ca6d36053d8bd1f0a2a47a0c65a2e1d218259da530e224` |
| `dfp_2014` | `b8795dba134754475a485c0f88b6542face6613bb418d261caa011d90e032f28` |
| `dfp_2015` | `39a7001be9eaa91a6acc83831c816794df4f92441d7702b80da6c4b234352b4e` |
| `dfp_2016` | `772f06a73c5fe80534b61365ea5d03f9d8fcce21b87823bd5c9d48699bcf71d5` |
| `dfp_2017` | `1ff8185d61759e49b406c55c5d0b593587c2e76e9032c95f836f7fea02fc9d58` |
| `dfp_2018` | `280dcf5acd7bdb529acc186c9a1195092a1e06cf1e33ddcdca0b11c31261296f` |
| `dfp_2019` | `bc82a1162b44686e8953b521e3424a5938b6661ff4655f832db4ea9488296a0d` |
| `dfp_2020` | `8fb97d1887aed1e1e2d85e54cb133baf9f65b9f46f60fa8720f09c1f7a74362e` |
| `dfp_2021` | `64b8693b709538a0357c5179ae02231cb380d0000956ee57a873a21d4efda2e4` |
| `dfp_2022` | `0a40fd3cf0f151e0e2f8b608426768958324308e3dfc9c462c35d5a212036c9e` |
| `dfp_2023` | `76502c1044a51fa688a748aeca1a0325b47c670da99f2c7044e5accdad2c3cca` |
| `fca_2010` | `9a9b933fa02c96f7cf632dbb1f7b004bb78696c81c989792b1eb60f70b001021` |
| `fca_2011` | `f5c7aaa2a4464b4232a05d77c288d33bca5474edd72199a9295d6fa2a34012e8` |
| `fca_2012` | `ba68b8e8c12b74fc56bf76a75ae582aa53e5adef1d61d940d5191c55b9be2e06` |
| `fca_2013` | `d62ef489d8c1208ef3d41cfd25a093b8fcb5f6b47640e59288aece45d4962cce` |
| `fca_2014` | `1f70b5e3a544535affb47b04a0c60a618bef872bc783e6909940d2e7dad89e3f` |
| `fca_2015` | `74326a566c405d703b56af257c9fade687f112f372ae68b8624719becc8215f2` |
| `fca_2016` | `229b2cfc8c0ac5e60083932381364bbdb6666f028422c13a1ac5f6dccc9e3e6c` |
| `fca_2017` | `48127cf15d8baf4d31b9544b266f9511962db158d591fc9803e335a8ab081d45` |
| `fca_2018` | `b20056b00927c5261ba587b668e52e4cdfe2d989e7d794491b2bb127fbd0a8cd` |
| `fca_2019` | `09f84e5f5485217c8b36f8379c36f718dbdcd6d6908b4e96b68861394e76fe97` |
| `fca_2020` | `ccf2ac081747da9ccefa50349a5494c263763d5dd8bb961565fd2ae64c264b20` |
| `fca_2021` | `65ba4b0225e9b2106901cdf348215933be8affba79925fc71361e2f6818c7999` |
| `fca_2022` | `1cf67f61d3fae38ae09e4bc333c9dada9eb30617abf4128350a23d5b0e4edeea` |
| `fca_2023` | `62b09231d90e9140f1fa17b36432c24e50e80eaf684ba8cdbadc74626b8956a7` |
| `cad_cia_aberta` | `0068866ab4488bd6110209d05243006085ee34234eef4d5b4bc0207d750f874c` |
| `cdi_sgs4389` | `aecfe83578f6850c42fc9fd9d945916f9103c56b5a09d524bfc38fd557ad5dcb` |

## Ambiente

- Python `3.13`
- `requirements-lock.txt`: `86cae631e337d1bf1e9388acbc87e93db22098ccb267e58c489938a29e39b148`

## O que o resultado não pode dizer

- Sensibilidade, não eficácia: a mecânica é escolhida por nós. Uma manipulação real escolhe as contas, se espalha por vários exercícios e mistura linhas; o resultado não diz quantas manipulações reais o v1 encontra.
- Só accruals, com o caixa intocado: ficam de fora as manipulações com caixa de verdade e as reclassificações entre linhas.
- Os números limpos são os entregues: algumas empresa-anos podem já ter manipulação, e a taxa antes (49,9% em alerta) não é a taxa das companhias honestas; com metade já em alerta, a diferença na taxa tem pouco espaço para subir.
- Uma de cada vez ignora o que acontece quando muitas manipulam ao mesmo tempo; os limites ficam fixos, e o erro do bootstrap não inclui a variação deles.
- Sem imposto e só em t: a volta em t+1 e o efeito nos sinais de t+1, que comparam t+1 com t, não são medidos.
- As linhas são escolhas nossas: a despesa omitida fora das linhas de despesa, e o resto do custo da margem no passivo circulante fora de fornecedores. Com outra escolha (a despesa no custo das vendas, por exemplo), o GMI e o salto do DPO também mudariam.
- Os controles negativos do DPO e do juro dizem que essas partes não respondem a estas mecânicas, por construção, e não que não responderiam a outras manipulações (atraso no pagamento a fornecedores, dívida fora da linha de empréstimos), que são o que elas procuram.
- A margem principal não tem teto: com m pequeno, G pode ser várias vezes o ativo; o tamanho de G é descrito, e o recorte G ≤ receita em t vem ao lado.
- As elegíveis são diferentes em cada mecânica; a comparação entre mecânicas nas mesmas empresa-anos é só a da interseção. São muitas medidas, sem correção para comparações múltiplas: os intervalos são descrição.
- Companhias abertas brasileiras não financeiras de 2010 a 2023, pela DFP. Um alerta não é acusação.
