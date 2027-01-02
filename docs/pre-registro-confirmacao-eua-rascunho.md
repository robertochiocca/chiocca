# Rascunho do pré-registro da confirmação dos EUA

> **Rascunho, não registrado: nada aqui está congelado nem carimbado.** O texto e o código só são registrados e carimbados com a aprovação de Roberto, até 31/03/2027. Até lá, este arquivo pode mudar. Esta é a versão curta: [o que foi movido e o que foi cortado](confirmacao-eua-versao-curta.md) está numa lista à parte.

## O que Roberto aprova ao assinar

1. **Uma pergunta principal:** entre companhias com dívida parecida, as que o v1 põe em alerta declaram mais vezes que um balanço publicado não vale mais?
2. **Duas perguntas secundárias,** a C1 e o R2a, testadas só na final.
3. **Os dados:** os exercícios de 2025 a 2029, ainda não lidos.
4. **As datas:** a intermediária depois de 30/04/2029 e a final depois de 30/04/2031. As leituras anuais só descrevem.
5. **A régua:** até 5% de chance de falso positivo na principal, e 5% nas duas secundárias juntas.
6. **A publicação:** todo resultado sai, positivo ou nulo, em até 30 dias.
7. **O que trava no registro:** este texto, o código da confirmação e os arquivos que ele usa, dez deles do laboratório. Se um arquivo do registro mudar, o programa recusa rodar.
8. **Até a primeira leitura, em 03/05/2027,** uma emenda aprovada e carimbada pode mudar qualquer regra.
9. **Depois dela, não mudam mais** as perguntas, as estatísticas, as fronteiras, os fatores, a semente e as definições. Só se adapta a leitura de um arquivo da SEC que mude de formato ou de numeração.
10. **Se outra mudança for inevitável,** o resultado sai pelas duas regras, e a registrada é a principal.

## 0. Rótulo e escopo

- **Rótulo:** confirmatório, em dados reservados. Parte deles já é pública, mas nenhum foi lido. A reserva do laboratório recusa todo 10-K ou 10-Q de exercício de 2025 em diante e todo 8-K posterior a 30/04/2026. Nenhum é lido antes do registro e do carimbo deste texto e do código.
- **Amostra:** só não financeiras. As regras da amostra, das exclusões, da versão pública no corte e do desfecho são as das seções 3 a 5 do [estudo dos EUA](pre-registro-eua.md), registrado em 24/11/2026 (commit `a527b9eca9ab0f087b04f1c97ed737bc63188456`). Este texto não substitui nem muda o estudo nem o [rascunho registrado dele](pre-registro-eua-rascunho.md).
- **O que sai:** só agregados, fora do README e do produto. Não sai ordem nem lista de companhias por alerta, célula com menos de 5 companhias ou recomendação de investimento.
- **Alerta, não acusação:** um 8-K com o item 4.02 declara que demonstrações publicadas não valem mais. Nenhum alerta por companhia é publicado.
- **A máscara,** em todo relatório e JSON: uma contagem de 1 a 4 aparece como "menos de 5". O zero aparece como 0 ("nenhuma" no texto), porque não identifica nenhuma companhia. Uma taxa só fica ausente quando o numerador vai de 1 a 4; com numerador 0, ela é 0.
- **Os números** vêm do [resultado registrado](eua-resultado.md) e do [laboratório dos EUA](laboratorio-eua.md), que é exploratório. Os que saem de arquivos versionados têm teste (`tests/test_pre_registro_confirmacao_eua.py`).

## 1. As perguntas

### 1.1 A principal

**"O alerta do v1 congelado se liga às republicações dentro dos decis de alavancagem."** É uma só, sem correção para várias perguntas.

| Peça | Regra |
| --- | --- |
| População | as empresa-anos não financeiras avaliadas pelo v1, com a versão pública no corte, nos exercícios da análise |
| Alerta do v1 | pelo menos um de três sinais: M-score acima de −1,78; salto do DPO no decil superior do exercício; juro implícito acima da taxa de referência média do ano mais 10 p.p. |
| Alavancagem | passivo total ÷ ativo total (`estudo.alavancagem`) |
| Decis | de 1 a 10, dentro de cada exercício, por `qcut` de 10 sobre o rank com o método "first"; sem alavancagem, a empresa-ano fica fora e é contada |
| DR (diferença de risco) | em cada decil, com os exercícios juntos, a taxa do desfecho em alerta menos a taxa fora de alerta; depois, a média dos decis, ponderada pelas empresa-anos de cada um (`us_exp_005.dr_nos_decis`) |
| Decil incompleto | sem ninguém em alerta, ou sem ninguém fora de alerta, sai da média e é contado |
| Erro | o desvio-padrão (com ddof = 1) da DR em 10.000 reamostragens, com a semente 20270430; cada companhia é sorteada com reposição, com todas as empresa-anos dela, e os decis são refeitos (`poder_alerta.erro_bootstrap`) |
| z | DR ÷ erro |
| Correção de escala | z é dividida por **1,08** na intermediária e por **1,06** na final |
| Decisão | a hipótese nula (DR ≤ 0) é rejeitada se a z corrigida ficar igual ou acima da fronteira (seção 3), só por eficácia |
| Se rejeitar na intermediária | o resultado fica decidido ali; na final, a DR só é descrita |
| Referência, sem valor de previsão | +1,45 p.p. de 2011 a 2024, com limite inferior de +0,98 p.p. (US-EXP-005) |

**Os fatores** são os desvios de z sem efeito, 1,0784 e 1,0615, arredondados a duas casas ([`PODER-CALIBRACAO-v1.json`](laboratorio/resultados/PODER-CALIBRACAO-v1.json)). Saíram de simulações com 2011 a 2024 e com este mesmo erro, e não são estimados de novo.

**O que o erro cobre (Gow, Ormazabal e Taylor, 2010).** O sorteio por companhia cobre a dependência da mesma companhia ao longo do tempo. Não cobre a de várias companhias no mesmo exercício, como uma onda de republicações. O desvio acima de 1 é compatível com essa sobra. O artigo agrupa também por exercício, mas 3 exercícios na intermediária e 5 na final são poucos grupos. A correção de escala fica no lugar disso, para o erro subestimado não gerar falso positivo.

**O desvio pode ter outras explicações,** e uma não exclui a outra:

- **(i)** O erro sai de poucas positivas em alerta por decil (676 positivas em 34.984 empresa-anos), e as caudas de z ficam mais largas. A simulação não guarda a ligação entre companhias do mesmo exercício, e por isso essa sobra talvez nem esteja nela. Nesse caso, a correção não mede a dependência que 2025 a 2029 venham a ter.
- **(ii)** É o ruído da simulação: cada desvio saiu de 500 réplicas sem efeito, com erro de cerca de 0,034. O diagnóstico deu "anticonservador", no limite.

### 1.2 As secundárias: a C1 e o R2a

As duas só são testadas na final, com os exercícios de 2025 a 2029, mesmo que a principal pare na intermediária. Nenhuma, sozinha, é conclusiva. Nenhuma tem fator de escala: os fatores são da estatística da principal, e sem efeito as duas juntas já ficam abaixo de 5% (última tabela desta seção).

| Peça | C1 | R2a |
| --- | --- | --- |
| Pergunta | "a C1 supera a alavancagem" | "o alerta do R2a se liga às republicações dentro dos decis de alavancagem" |
| Medida | o maior percentil, dentro do exercício, entre o TATA, o DSRI e o salto do DPO (US-EXP-005) | [(fornecedores em t − fornecedores em t−1) − fornecedores em t−1 × (custo em t − custo em t−1) ÷ custo em t−1] ÷ ativo médio |
| Alerta | não usa | o decil superior dentro de exercício × setor, na direção do valor maior, entre as avaliadas pelo v1 que têm o R2a |
| Setor | não usa | SIC de 2 dígitos; os com menos de 5 companhias com o R2a vão juntos para "outros" dentro do exercício |
| Estatística | o coeficiente do percentil (÷ 100) numa logística com as dummies dos decis de alavancagem | a DR dentro dos decis de alavancagem |
| Erro | pela linearização (sanduíche, agrupado por companhia) | o mesmo bootstrap da principal |
| z | coeficiente ÷ erro | DR ÷ erro |
| p, unilateral | 1 − Φ(z) | 1 − Φ(z) |

- **Holm a 5%:** a de menor p é rejeitada se ele for no máximo 0,025. Só então a outra é testada, e é rejeitada se o p dela for no máximo 0,05.
- **Se um p não puder ser calculado** (por exemplo, z não finita), a outra é testada a 0,025 (Bonferroni para a família de 2), e a ausente é relatada como não calculada. Se faltarem os dois, nenhuma é testada, e as duas são relatadas assim.

A chance de alguma das duas rejeitar, com 5 exercícios, na simulação (valem as ressalvas da seção 10 do laboratório):

| | Moldura de 2011 a 2024 | Moldura de 2018 a 2024 |
| --- | ---: | ---: |
| Com o efeito | 75% | 92% |
| Sem efeito | 3,0% | 3,2% |

### 1.3 As descrições

Nenhuma tem teste, decide alguma coisa ou muda o desenho, as fronteiras, o número de exercícios ou as perguntas. "DR simples" é a DR da principal, pela mesma função, mas sem reamostragens. Ela usa o decil de cada exercício e junta os exercícios, sem tabela ano a ano, porque as células ficam pequenas. "Com intervalo" quer dizer ± 1,96 × o erro do bootstrap da principal.

| Descrição | Quando | O que é |
| --- | --- | --- |
| Leitura anual | todo ano (seção 8) | as contagens da amostra e das exclusões, a taxa de alerta do v1, a do desfecho e a DR do v1 no exercício, com intervalo |
| Jackknife por exercício | intermediária (3 valores: sem 2025, sem 2026 e sem 2027) e final (5 valores) | a DR da principal sem um exercício de cada vez, com os mesmos decis, para ver se um só carrega o resultado (`calculo.jackknife_por_exercicio`) |
| v1 nos decis do Z'' de Altman | intermediária e final | DR simples entre companhias de saúde financeira parecida, pela fórmula do produto (US-EXP-006 v2); no US-EXP-007, a DR do logit não se manteve nesses decis |
| v1 nos decis de ROA e, à parte, nos de crescimento das vendas | intermediária e final | DR simples entre companhias de desempenho parecido (Kothari, Leone e Wasley, 2005) e entre as de crescimento parecido (Collins, Pungaliya e Vijh, 2017) |
| Cada parte do v1 | intermediária e final | DR simples do alerta do M-score, do DPO e do juro implícito, cada um pelo corte congelado (`calculo.partes_do_v1`); a do M-score só onde ele é calculável, com os decis refeitos ali e a contagem ao lado |
| As secundárias nos decis de ROA e, à parte, nos de crescimento | final, fora do Holm | o R2a pela DR simples e a C1 pelo coeficiente ± 1,96 × erro, sem z (`calculo.secundarias_nos_decis_de_desempenho`), para ver se a ligação é só desempenho. O US-EXP-009 já mediu isso de 2011 a 2024, e por isso a resposta tem de vir de exercícios ainda não vistos |
| Variante (d) do M-score (US-EXP-008) | final | a DR do alerta (M > −1,78) nos decis de alavancagem, com intervalo |
| Emenda parcial e itens (a) e (b) da seção 7 | toda análise, por exercício; a emenda parcial, também no total | só contagens |

- **ROA** = lucro líquido em t ÷ [(ativo total em t + ativo total em t−1) ÷ 2] (`calculo.roa`).
- **Crescimento das vendas** = (receita em t − receita em t−1) ÷ receita em t−1 (`calculo.crescimento_das_vendas`).
- **As contas dos dois** são as do mapa congelado, em t e t−1 do mesmo 10-K: `lucro_liquido` (`NetIncomeLoss`, senão `ProfitLoss`) e `receita_liquida`. Sem a conta, com o ativo médio ≤ 0 ou com a receita em t−1 ≤ 0, a empresa-ano fica fora dessa descrição e é contada (`calculo.nos_decis_de_desempenho`).
- **As contagens da emenda parcial** não usam o desfecho (`chiocca/eua/emenda_parcial.py`). A versão original é o último 10-K entregue até o corte. Entre as empresa-anos que usam uma 10-K/A, o relatório conta:
  - as que não têm alguma conta do mapa que a original tinha na data de referência, conta por conta;
  - as que sairiam e as que entrariam, pela original, nas exclusões (4), sem receita, e (5), sem nenhum sinal calculável;
  - as que sairiam e as que entrariam na amostra das três perguntas, a das avaliadas pelo v1;
  - as que têm o 10-K original entregue depois do corte.
- **Ficam fora, também como descrição,** o v2 e a regra boba. A função congelada `estudo.motores` os calcula, mas nenhuma saída os traz, com teste.

## 2. Os dados e o desfecho

- **Os dados reservados:** os 10-K e 10-K/A com data de referência nos exercícios de 2025 a 2029; os 8-K e 8-K/A entregues depois de 30/04/2026; e os 10-Q dos mesmos exercícios. O exercício é o ano da data de referência.
- **Os 10-Q** não entram em nenhuma pergunta, e o conteúdo deles continua reservado. Só as datas de entrega deles contam (seção 5, item 4).
- **As fontes:** os trimestres dos Financial Statement Data Sets; o `submissions.zip` do EDGAR, com os itens dos 8-K; e a série DFF do FRED até o fim do último exercício, para a taxa de referência. O SHA-256 de cada um vai para `data/confirmacao_eua_manifesto.csv`.
- **Os trimestres depois de 2025q4** são baixados uma vez, no dia da primeira análise que os lê, e reaproveitados pelo SHA-256.
- **O `submissions.zip` e a DFF** são baixados no dia de cada cálculo, em `data/eua/confirmacao/<análise>/`, e só servem nesse dia. Um arquivo de outro dia, ou sem o SHA-256 do manifesto, é recusado, e a recusa vai para os desvios. No Git ficam só o manifesto e a DFF (`dff.csv`).
- **Os 68 trimestres até 2025q4** não são baixados de novo, e nada sobrescreve os arquivos do estudo. Antes de cada análise, o ensaio inclusive, o SHA-256 de cada um é conferido contra `data/eua_manifesto.csv`, leia a análise esse trimestre ou não. Se algum faltar ou não bater, o cálculo para, e isso vai para os desvios.
- **O desfecho:** o primeiro 8-K 4.02 da companhia abre um episódio, e os 8-K e 8-K/A 4.02 dela nos 365 dias seguintes pertencem a ele. Cada episódio conta uma vez. A empresa-ano t é positiva se um episódio se abre depois do corte de t e até 12 meses depois dele.
- **O corte** é o último dia do quarto mês depois do fim do exercício (`chiocca.corte.data_corte`). **A janela** vai até o último dia do mesmo mês do ano seguinte (`estudo.fim_da_janela`). As datas estão na seção 8.

## 3. As duas análises da principal

- **Quando:** a intermediária com os exercícios de 2025 a 2027, depois de 30/04/2029, e a final com os de 2025 a 2029, depois de 30/04/2031.
- **As fronteiras** são as de O'Brien-Fleming pelo gasto de alfa de Lan-DeMets, α(t) = 2 − 2Φ(z₀,₉₇₅ ÷ √t). O teste é unilateral, de 5%, só para eficácia, sem fronteira de futilidade. A de Pocock não é usada.
- **A fração de informação** é t = empresa-anos observadas ÷ planejadas, medida antes de qualquer contagem com o desfecho. As observadas são as avaliadas pelo v1, com a versão pública no corte. As planejadas são **12.084**, a média por exercício de 2020 a 2024 vezes 5, do resultado registrado ([`eua_resultado.json`](eua_resultado.json), `por_exercicio`, `avaliadas_v1`). Esse número foi fixado sem olhar nenhum dado reservado.
- **Na intermediária,** c₁ = Φ⁻¹(1 − α(t₁)), com t₁ = observadas de 2025 a 2027 ÷ planejadas.
- **Na final,** a fração da intermediária é refeita: t₁′ = observadas de 2025 a 2027 ÷ observadas de 2025 a 2029. A fronteira c₂ gasta todo o alfa que sobrou: P(Z₁ < c₁ e Z₂ ≥ c₂) = 0,05 − α(t₁), com (Z₁, Z₂) normal bivariada e correlação √t₁′ (`poder_sequencial.fronteiras` e `continua_e_rejeita`).
- **Se t₁ ficar em 0,95 ou acima,** a intermediária não testa, só descreve, e a final usa 1,645, que é Φ⁻¹(0,95) = 1,64485, sem arredondar. A fração baixa está na seção 5, item 6.

Na simulação, com a correção de escala (valem as ressalvas da seção 10 do laboratório):

| O quê | Valor |
| --- | ---: |
| t₁ planejada | 0,607 |
| c₁ | 2,262 |
| c₂ | 1,681 |
| Chance de rejeitar, com o efeito de referência | 80,6% |
| Chance de parar na intermediária, com o mesmo efeito | 38,8% |
| Chance de rejeitar sem efeito | 4,0% |

## 4. As definições congeladas

- **A regra:** cada definição é chamada sem mudar nenhuma linha. O anexo A traz cada arquivo, com o commit e o SHA-256.
- **As tags** são as do mapa congelado para o v1 (seções 3.1 a 3.1.3 do estudo) e as do `us_exp_006_v2.py` para o R2a. Nenhuma tag nova entra.
- **A semente** é 20270430, em todo sorteio.
- **O registro:** o código da confirmação e os arquivos do anexo A entram num registro de SHA-256 próprio, antes do carimbo. Depois disso, qualquer mudança neles faz a confirmação recusar rodar. Trabalho novo do laboratório vai para arquivos novos.

### 4.1 Os arquivos do laboratório no registro

- **Só entra o que faz a conta.** O cálculo importa 18 arquivos do laboratório: 10 entram, e 8 saem. O que cada um faz está na [lista de verificação](confirmacao-eua-congelamento.md), seção 6.
- **Nove fazem a conta. O décimo, `reserva.py`, protege a reserva:** é o único arquivo do laboratório que abre os dados americanos. Sem ele no registro, ela ficaria menos protegida.
- **A trava da própria confirmação** (`chiocca/confirmacao_eua/reserva.py`) também entra. Ela só abre esses dados depois do registro, do carimbo e da data da seção 8.
- **O valor guardado:** a conta tira um só valor de um arquivo que sai, o 5 de `saida.py`, do setor "outros" do R2a. O registro guarda esse 5, e a confirmação também recusa rodar se ele mudar.

## 5. Regras para problemas previsíveis nos dados

| Item | Se acontecer | O que é feito |
| --- | --- | --- |
| 1 | A taxonomia XBRL muda | As tags do mapa e do R2a não mudam. Uma conta declarada só numa tag fora do mapa fica ausente, e o sinal que depende dela, não calculável. O relatório traz a cobertura de cada conta, por exercício, ao lado da média de 2020 a 2024. Uma queda é limite declarado, e não motivo para trocar a tag |
| 2 | Uma tag desaparece | O mesmo, sem substituta. Se uma conta do alerta do v1 cair abaixo de metade dessa média num exercício, o resumo do relatório diz isso ao lado do resultado |
| 3 | Os arquivos da SEC mudam de formato | Antes de cada cálculo, uma conferência lê só os nomes dos arquivos e os cabeçalhos dos trimestres novos e do `submissions.zip`, sem nenhuma linha de dados. Se o formato mudou, uma emenda adapta só a leitura das colunas, nunca as tags, as regras ou as estatísticas. Ela é carimbada antes de qualquer número ser lido |
| 4 | A companhia sai da bolsa ou deixa de entregar | A empresa-ano entra se tem a versão pública no corte. A saída da bolsa, a fusão ou o fim das entregas na janela não a tiram da amostra nem viram desfecho. O relatório conta, por exercício, as que não entregaram nenhum 10-K, 10-Q ou 8-K depois do corte, só pelo formulário e pela data |
| 5 | Um dado não sai na data | O cálculo nunca vem antes da data da seção 8. Se faltar um trimestre ou o `submissions.zip`, ele espera, os arquivos já baixados ficam no manifesto, e a data real vai para o relatório. As janelas não mudam. Se a final não puder ser calculada até 30/04/2032, ela é relatada como não feita: o resultado da intermediária, se houver, fica sozinho, e as secundárias ficam sem teste |
| 6 | A cobertura é menor que a esperada | O desenho não muda, e as fronteiras são refeitas com a fração observada. A esperada é 0,607 na intermediária e 1 na final. O relatório traz a observada e, abaixo da esperada, diz que um nulo com cobertura menor diz menos. Abaixo de 0,30, a intermediária testa do mesmo jeito. Com t₁ abaixo de cerca de 0,0565, o alfa gasto arredonda para zero e c₁ fica infinita: a intermediária testa, mas não pode parar, e a final gasta os 5% inteiros (c₂ = 1,64485) |
| 7 | O FRED deixa de publicar a DFF | Entra a mesma série da publicação H.15 do Federal Reserve, e a troca é anotada como desvio |
| 8 | A SEC renumera ou troca os itens do 8-K | Uma emenda de formato liga o item novo ao 4.02, pelo texto da regra da SEC, antes de qualquer leitura dos 8-K da análise |

## 6. Desvios, emendas e publicação

- **Desvio** é qualquer diferença entre o que foi feito e o texto registrado: uma data, um dado, uma linha de código, uma regra. Cada um vai para a seção "Desvios" do relatório da análise, com o quê, por quê, quando e o efeito esperado no resultado. Vai também, com o commit, para `docs/confirmacao-eua/desvios.json`.
- **Antes da primeira leitura dos dados reservados,** a anual de 2025, uma emenda pode mudar qualquer regra. Ela é escrita em PT e EN, com o motivo, aprovada por Roberto, num commit próprio, e carimbada com o OpenTimestamps antes da leitura.
- **Depois da primeira leitura,** só emenda de formato (seção 5, itens 3 e 8), carimbada antes da leitura dos dados que ela afeta. Nenhuma muda as perguntas, as estatísticas, as fronteiras, os fatores, a semente nem as definições da seção 4. Se uma mudança dessas for inevitável, o resultado é relatado pelas duas regras, a registrada como a principal.
- **Publicação:** a intermediária, a final e as leituras anuais saem em PT e EN, positivas ou nulas, até 30 dias depois de cada cálculo. Ficam fora do README e do produto até Roberto decidir.
- **Os arquivos de cada análise** têm só agregados: um JSON completo (`docs/confirmacao-eua/<análise>.json`) e o relatório em PT (`docs/confirmacao-eua/<análise>.md`) e em EN (`docs/en/us-confirmation/<análise>.md`). Sem o registro e o carimbo, o código recusa escrever nessas pastas. O ensaio nunca escreve nelas.

## 7. Limitações

A confirmação chama o código congelado do estudo. Por isso, as [ressalvas registradas ao lado do resultado](eua-depois-do-resultado.md) passam para cá sem correção. As contagens são só descrição, sem o desfecho. Nenhuma limitação é testada nem muda as perguntas, as definições, as fronteiras ou o código.

**Herdadas do estudo**

- **(a) Os minoritários na alavancagem (EUA-06e).** O passivo total é `Liabilities`. Se falta, é o passivo mais o patrimônio menos o patrimônio com minoritários. Se este também falta, entra o patrimônio sem minoritários (`StockholdersEquity`), e a alavancagem pode ficar maior que pelo texto registrado.
- **(b) O alerta do v1 é sobretudo DPO e juro implícito (EUA-03),** e é isso que a DR da principal mede. A seção 1.3 mede cada parte sozinha.
- **(c) Os juros pagos (EUA-02).** O caixa operacional é o apresentado, com os juros pagos dentro, como no US GAAP. O v1 brasileiro os move para o financiamento. Isso muda o TATA do M-score: a confirmação não mede exatamente o mesmo v1 do Brasil, e nada é ajustado.
- **(d) Os AAERs (EUA-01).** Não se aplica: o desvio estava no universo do v2 e da regra boba, que a confirmação não tem.

As contagens de (a) e de (b), que cada relatório refaz por exercício:

| No estudo, de 2011 a 2024 | Quantos |
| --- | ---: |
| (a) empresa-anos não financeiras | 50.255 |
| (a) as que usaram o patrimônio sem minoritários | 6.961 |
| (a) destas, as que informavam minoritários em outra tag | no máximo 132 |
| (b) não financeiras com o M-score calculável | 16,7% |
| (b) alertas do v1 | 4.798 |
| (b) só pelo DPO | 2.867 |
| (b) só pelo juro implícito | 1.268 |
| (b) só pelo M-score | 429 |
| (b) por mais de um sinal | 234 |

**Do desfecho e das medidas**

- **(e) O desfecho é uma declaração, e não má conduta.** Karpoff, Koester, Lee e Martin (2017) compararam as quatro bases mais usadas na pesquisa sobre má conduta financeira, entre elas a de republicações da Audit Analytics, com 1.243 casos punidos pela SEC e pelo DOJ (tabela abaixo). A data do desfecho é a do 8-K, e não a de uma base, mas a primeira revelação pode vir antes dele. Muitas declarações não têm acusação, e casos graves podem nunca passar por um 8-K 4.02.
- **(f) Há casos não descobertos entre os negativos.** Dyck, Morse e Zingales (2024, na seção 11 do laboratório) estimam que só cerca de um terço dos casos é descoberto. A precisão medida (a fração das em alerta com o desfecho) é um piso. Se a chance de descoberta for a mesma com e sem alerta, a DR medida fica mais perto de zero que a verdadeira. Se depender do alerta, o sentido do erro não é conhecido.
- **(g) A descoberta e a dificuldade financeira (ressalva de interpretação, não um teste).** Se a descoberta for maior entre empresas em dificuldade, parte da ligação entre a alavancagem e o desfecho pode ser de descoberta, e não de ocorrência. Os decis de alavancagem não separam as duas.
- **(h) O TATA e os saldos do balanço (Hribar e Collins, 2002).** Os accruals medidos pelo balanço erram com aquisições, operações descontinuadas e conversão cambial. O TATA não, porque sai do fluxo de caixa: (resultado das operações continuadas − caixa operacional) ÷ ativo total (`chiocca/sinais/mscore.py`, função `tata`). Sobram duas limitações:
  - o caixa operacional usado primeiro é o total (`NetCashProvidedByUsedInOperatingActivities`), com as operações descontinuadas, que o resultado não tem;
  - o DSRI, o salto do DPO e o R2a comparam saldos com fluxos, e uma aquisição, uma venda ou o câmbio muda o saldo sem o fluxo. Isso é leitura nossa: o artigo não trata desses sinais.

| Nas quatro bases de (e) | De | A |
| --- | ---: | ---: |
| Dias entre a primeira revelação pública e o registro na base, em média | 109 | 1.008 |
| Eventos da base ligados a uma acusação dos reguladores | 2,6% | 42,6% |
| Eventos que a base pretende cobrir e omite | 13% | 61% |

**Da regra das versões**

- **(i) A 10-K/A parcial como versão usada (EUA-19).** As candidatas são o 10-K original e as 10-K/A com "pelo menos um valor de uma tag do mapa" na data de referência. Vale a última entregue até o corte, e os valores de t e de t−1 vêm só dela. Uma 10-K/A que traz só parte das demonstrações deixa as outras contas ausentes, mesmo que o original as tenha. O erro é só para menos dados, nunca para valores trocados. Não é desvio: é uma limitação da regra, de gravidade média.

**Do que os sinais enxergam**

- **(j) A injeção sintética de 2011 a 2024 (US-EXP-010, exploratório, não registrado).** Uma ligação do v1 com o desfecho não mostra que o v1 detecta manipulação por accruals em geral. Isto é só interpretação, escrita antes de ver os dados reservados:

| Sinal | Receita fictícia pelos recebíveis | Despesa omitida pelo passivo circulante |
| --- | --- | --- |
| v1 | respondeu desde 1% do ativo (+0,62 p.p. em 1%) | só respondeu em 10% (+1,83 p.p.) |
| C1 | respondeu desde 1% (+3,40 p.p. em 1%) | respondeu desde 1% (+0,28 p.p. em 1%) |
| R2a | não respondeu na direção do alerta | não respondeu na direção do alerta: ele mede o prazo de fornecedores |

O v1 quase não vê a despesa omitida por dois motivos. O M-score só é calculável em cerca de um quarto das empresa-anos (7.472 das 29.138 elegíveis). E o salto do DPO vai na direção contrária quando a tag de fornecedores inclui as despesas a pagar (2.860 das elegíveis). Os números são do [US-EXP-010](laboratorio/resultados/US-EXP-010-v1.md) ([JSON](laboratorio/resultados/US-EXP-010-v1.json)). Os da margem não entram, porque medem a mecânica, e não a sensibilidade dos sinais.

## 8. Calendário

- **Até 15/03/2027:** o código pronto, testado com dados sintéticos e no ensaio, e este texto revisto por Roberto.
- **Até 31/03/2027 (quarta):** o texto registrado, o código congelado e os dois carimbados com o OpenTimestamps.
- **Depois,** cada cálculo é feito no primeiro dia útil depois de 30 de abril, com os arquivos baixados nesse dia:

| Exercício | Cortes, do primeiro ao último | A última janela fecha em | Trimestres até | Data do cálculo | O que é feito |
| --- | --- | --- | --- | --- | --- |
| 2025 | 31/05/2025 a 30/04/2026 | 30/04/2027 | 2026q2 | 03/05/2027 (segunda) | leitura anual de 2025 |
| 2026 | 31/05/2026 a 30/04/2027 | 30/04/2028 | 2027q2 | 01/05/2028 (segunda) | leitura anual de 2026 |
| 2027 | 31/05/2027 a 30/04/2028 | 30/04/2029 | 2028q2 | 01/05/2029 (terça) | intermediária (2025 a 2027) e leitura anual de 2027 |
| 2028 | 31/05/2028 a 30/04/2029 | 30/04/2030 | 2029q2 | 01/05/2030 (quarta) | leitura anual de 2028 |
| 2029 | 31/05/2029 a 30/04/2030 | 30/04/2031 | 2030q2 | 01/05/2031 (quinta) | final (2025 a 2029), com as secundárias, e leitura anual de 2029 |

Até a final, a reserva do laboratório continua: nenhum experimento do laboratório lê os dados reservados.

## 9. O código

### 9.1 A regra

O código fica num pacote próprio, fora do laboratório (`chiocca/confirmacao_eua/`). Ele chama as definições congeladas e só acrescenta o que falta. No CI, os testes usam só dados sintéticos, com um caso montado à mão para cada regra. Os detalhes estão na [lista de verificação](confirmacao-eua-congelamento.md).

### 9.2 As peças

1. **As análises,** com as datas da seção 8.
2. **As entregas depois de 30/04/2026,** onde a função congelada `itens.entregas` para: a mesma leitura, com a data-limite como parâmetro. Até 30/04/2026, as duas dão a mesma saída, com teste.
3. **Uma reserva por análise,** que só abre os exercícios e as datas dela, e confere de novo depois da leitura. Na intermediária, os exercícios até 2027 e os 8-K até 30/04/2029.
4. **Os downloads,** só a partir da data da seção 8, com o SHA-256 no manifesto.
5. **O cálculo e o relatório** em PT e EN, gerado do JSON, com teste.
6. **O registro de SHA-256,** com um teste que falha se algo mudar. Ele guarda também o 5 da seção 4.1 e três arquivos que o cálculo usa: `docs/eua_resultado.json` (as planejadas), `docs/laboratorio/resultados/PODER-SEQUENCIAL-v1.json` (a fração esperada) e `docs/laboratorio/resultados/PODER-CALIBRACAO-v1.json` (os fatores 1,08 e 1,06).
7. **O comando de cada análise** (`python -m chiocca.confirmacao_eua.comando <análise>`), uma por vez. Ele recusa rodar antes do registro, do carimbo e da data, sem pedir nada à SEC, e nunca sobrescreve um resultado. Nunca rodou de verdade.

### 9.3 O ensaio

O ensaio, fora do CI, roda o caminho inteiro com os exercícios de 2018 a 2022 no lugar dos de 2025 a 2029. Eles já foram vistos: o ensaio não é evidência, só confere o código. Nenhum dado reservado é lido. As contagens e as DR de cada exercício têm de bater com as do resultado registrado e do US-EXP-005, e uma diferença é explicada antes do congelamento. O ensaio roda de novo no commit a congelar. Os detalhes estão na [lista de verificação](confirmacao-eua-congelamento.md), seção 7.

## 10. Referências

Só citação: nenhum código nem dado dessas fontes entra no repositório. As outras estão na seção 11 do [laboratório dos EUA](laboratorio-eua.md).

- Hribar, P. e Collins, D. W. (2002). Errors in estimating accruals: implications for empirical research. *Journal of Accounting Research* 40(1):105-134.
- Gow, I. D., Ormazabal, G. e Taylor, D. J. (2010). Correcting for Cross-Sectional and Time-Series Dependence in Accounting Research. *The Accounting Review* 85(2):483-512. DOI `10.2308/accr.2010.85.2.483`.
- Karpoff, J. M., Koester, A., Lee, D. S. e Martin, G. S. (2017). Proxies and Databases in Financial Misconduct Research. *The Accounting Review* 92(6):129-163. DOI `10.2308/accr-51766`.
- Kothari, S. P., Leone, A. J. e Wasley, C. E. (2005). Performance matched discretionary accrual measures. *Journal of Accounting and Economics* 39(1):163-197. DOI `10.1016/j.jacceco.2004.11.002`.
- Collins, D. W., Pungaliya, R. S. e Vijh, A. M. (2017). The Effects of Firm Growth and Model Specification Choices on Tests of Earnings Management in Quarterly Settings. *The Accounting Review* 92(2):69-100. DOI `10.2308/accr-51551`.
- Le, O., Macalister, H., Marshall, B. R., Nguyen, N. H., Truong, C., Zhao, Q. e Visaltanachoti, N. (2026). Detecting Accounting Fraud with AI. Texto de trabalho, versão de 15/09/2026; em revisão por pares, segundo a página da Transparently.AI. [PDF](https://www.transparently.ai/papers/detecting-accounting-fraud-with-ai.pdf). Pergunta parecida: se uma nota de risco antecipa republicações e processos da SEC, em 49.267 empresa-anos dos EUA de 2007 a 2024 (p. 1), exercícios que já tinham acontecido. A empresa não publica o cálculo da nota, e um dos autores é ligado a ela (p. 29). Nada dele muda este plano.

## Anexo A. Os arquivos congelados

| O quê | Arquivo | Commit | SHA-256 do arquivo nesse commit |
| --- | --- | --- | --- |
| Registro do código do estudo dos EUA | `docs/eua_codigo_congelado.json` | `dd9b662` | `90144581d635f8c9a30529a5e7f4565e534567fc334fbc48ce6b80d525e3d355` |
| O mapa congelado das contas para as tags us-gaap | `chiocca/eua/mapa.py` | `dd9b662` | `978ac768d29f1b0a44c7b7bd9fb20c16b1cd201045a8a7bd8516dac42fe8c374` |
| A amostra, a versão pública no corte, a alavancagem, os sinais, o episódio e a janela | `chiocca/eua/estudo.py` | `dd9b662` | `6440c49a6ede796e51f2b6c3d7e1c2b63201bd939afe1507feb87c652b0f4ffa` |
| As entregas e os itens dos 8-K | `chiocca/eua/itens.py` | `dd9b662` | `33e827bf1a7739ca9d680616bdbda5b159daff80be004016d2bb3c4b46a6ee53` |
| O v1 (registro do estudo 2 do Brasil) | `docs/estudo_2_codigo_congelado.json` | `dd9b662` | `e2cc43d657370351821c8820218d6e1bb4e6fcbd105888dcbc6e998b0a8f20bf` |
| O bootstrap por companhia e a DR | `chiocca/v2/estudo2/secundaria.py` | `dd9b662` | `78dc24103da04f150112750d2e965371441baa2698334e33f40f876646531329` |
| A DR dentro dos decis, os decis e a C1 | `chiocca/laboratorio/eua/us_exp_005.py` | `771813d` | `08eddf85c501b0b4b98875af9fc03554dd53def97a4d02b3e3d11d3c34920c72` |
| A logística da C1, com o erro por linearização (a medida (iii) do PODER v2) | `chiocca/laboratorio/eua/poder_r2a.py` | `f55b7fc` | `38b7f5c6e45feb1baa79e7dea0748e9d7d41056e09fe926b08c83ca971439867` |
| O erro do bootstrap que refaz os decis | `chiocca/laboratorio/eua/poder_alerta.py` | `a8e47d2` | `94eb5911d14ccdefcf753ad9ffe1625a8f87526404a7d13614b062efeee0fb25` |
| O R2a, as tags dele, o alerta por exercício × setor e o Z'' | `chiocca/laboratorio/eua/us_exp_006_v2.py` | `3b52f57` | `527b7f2c449028a5d1ba5f6bb4eccd9a595df3f9967010fe4eea42fc14506a1c` |
| A variante (d) do M-score | `chiocca/laboratorio/eua/us_exp_008.py` | `0dd7115` | `5a87c5c3acfe63fdf440703329fc78ef6e263d773fbfd920bce9b827592b4de4` |
| As fronteiras de Lan-DeMets | `chiocca/laboratorio/eua/poder_sequencial.py` | `49c1211` | `fb1e54f2d8eeefe7696230b6df70d16323c360bc561ff8b3cee5e75cbf40dd68` |
| A correção de Holm | `chiocca/laboratorio/eua/poder_r2a.py` | `f55b7fc` | `38b7f5c6e45feb1baa79e7dea0748e9d7d41056e09fe926b08c83ca971439867` |
| Os fatores de escala | `docs/laboratorio/resultados/PODER-CALIBRACAO-v1.json` | `1d521d5` | `61ee64a991aa447d5e31c409278795bbe16495ed09b1e4aaec0faf3df3340e84` |

- **Os do estudo** estão no registro de SHA-256 dele.
- **Os do laboratório** são citados pelo commit do resultado que os usou. Três são citados pelo commit atual: `us_exp_005.py`, `us_exp_006_v2.py` e `us_exp_008.py`. Desde o resultado, só mudou neles texto de relatório (a diferença, definição por definição, está na [lista de verificação](confirmacao-eua-congelamento.md), seção 6).
- **Dez do laboratório entram no registro:** os seis da tabela e mais `us_exp_006.py`, `eua_03.py`, `procedencia.py` e `reserva.py`. O que cada um faz está na mesma seção.

## Anexo B. Quem decidiu o quê, e quando

Claude propôs o rascunho em 08/12/2026, a pedido de Roberto (07/12/2026), a partir da seção 10 do laboratório. As decisões abaixo são de Roberto. A versão longa, com cada decisão ao lado da regra, está no [histórico do Git](https://github.com/robertochiocca/chiocca/blob/d9cf38a3230d01e8c266e354820b908d0181c5a9/docs/pre-registro-confirmacao-eua-rascunho.md).

| Quando | O que foi decidido |
| --- | --- |
| 07/12/2026 | As duas análises da principal, com as datas. A C1 e o R2a como secundárias, com Holm a 5%, só na final, mesmo que a principal pare antes (o prazo para escolher era 26/02/2027). A correção de escala, opção (a), só na principal |
| 08/12/2026 | As 12 recomendações de Claude, aceitas: o nome deste arquivo, sem o "-rascunho" no registro; o erro de cada secundária; as reamostragens e a semente; a z pelo desvio do bootstrap, e não pelo percentil; as planejadas; a regra de borda; o v2 e a regra boba fora (em 30/11/2026, eram candidatos); o prazo de 30/04/2032; os exercícios do ensaio; a publicação em 30 dias; o pacote fora do laboratório; e as datas de 15/03/2027 e 31/03/2027 |
| 08/12/2026 | No mesmo dia, Roberto pediu a seção 7 e o código, e decidiu: a máscara; a dependência e as outras explicações; o Holm com um p ausente; o intervalo das descrições; o jackknife; os downloads e a trava dos 68 trimestres; os itens 4, 5 e 6 da seção 5; os caminhos dos arquivos; as limitações (a) a (d); os três arquivos citados pelo commit atual; o registro; o comando; e a comparação, as saídas e a referência do ensaio |
| 09/12/2026 | As limitações (e) a (h) e as descrições nos decis de ROA e de crescimento das vendas |
| 13/12/2026 | A regra das versões fica (EUA-19), com gravidade média e a contagem só como descrição. As descrições de ROA e de crescimento, sem tabela ano a ano |
| 14/12/2026 | A avaliação do v1 na contagem da emenda parcial; as secundárias nos decis de ROA e de crescimento; cada parte do v1; e o item (j), sem os números da margem |
| 25/12/2026 | A referência a Le et al. (2026) |
| 31/12/2026 | O registro congela, do laboratório, só o que faz a conta, no lugar da regra de 08/12/2026, que congelava tudo o que o cálculo importa. A reserva entra, porque sem ela os dados ficariam menos protegidos |
| 01/01/2027 | A reserva dentro do registro, aceita. Esta versão curta, pedida |
| 02/01/2027 | Duas frases da versão longa voltam ao texto: a da sobra que talvez nem esteja na simulação (1.1) e a do US-EXP-009, que já mediu as secundárias nos decis de ROA e de crescimento (1.3) |

**Uma frase corrigida em 08/12/2026.** A decisão de 07/12/2026 dizia: "Decisão: a correção de escala vale só para a pergunta principal. As secundárias {C1, R2a} usam o erro do bootstrap sem fator." A parte sobre "o erro do bootstrap" estava errada para a C1. Vale o erro de cada teste, como nas simulações de poder: na C1, pela linearização; no R2a, pelo bootstrap. O resto da frase continua valendo.
