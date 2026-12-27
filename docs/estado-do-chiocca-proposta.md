# Estado do Chiocca: proposta da página e do selo

> **Escrita em 24/12/2026 como rascunho, a pedido de Roberto na resposta ao relatório de 23/12/2026, pela [política de sinais](politica-de-sinais.md), seções 4 e 6. O texto da página e as frases dos selos foram aprovados por Roberto em 24/12/2026, com as mudanças do item 1 da resposta dele ao relatório de 24/12/2026, já feitas aqui. Em 25/12/2026, ele aprovou a publicação da página e do selo no site oficial, com as mudanças de texto da mesma data, também já feitas aqui (seção f). Na resposta seguinte, também de 25/12/2026, ele deu três frases novas para a página e aprovou publicá-las (seção g). Na noite de 25/12/2026, ele deu mais duas, e a página da autópsia da Americanas (seção h). Em 26/12/2026, ele aprovou mais uma frase e a página "Como funciona" (seção i).** As oito decisões dele de 24/12/2026 estão na seção e. Ele antecipou o código do selo, que a política deixava para janeiro. O texto em inglês da página e dos selos está na seção correspondente da [versão em inglês](en/state-of-chiocca-proposal.md).

## a) O texto da página

A página é nova, com o endereço `/estado-do-chiocca/`, em PT e EN, no visual preto e branco do site. Ela não repete "Como o motor foi testado": aponta para ela. Na página, o nome de outra página entre aspas é o link para ela.

### Texto em português

---

#### Estado do Chiocca

O que está comprovado, o que não está e o que está em teste.

#### O que o Chiocca é

O Chiocca é um projeto de pesquisa em detecção de fraude contábil nas companhias abertas brasileiras, com os dados abertos da CVM. Ele calcula sinais de manipulação nas demonstrações, e cada cálculo usa só a versão que era pública na data. Um alerta diz onde olhar.

#### O objetivo

Chegar a um detector comprovado, que mostre, com números testados, quais companhias merecem investigação.

#### O que o Chiocca não é

- Não é acusação: um alerta não prova fraude.
- Não é recomendação de investimento.
- Não é ranking: o Chiocca não publica ranking nem lista de companhias em alerta. A demonstração só mostra companhias de casos que já são públicos.

#### O que está comprovado

- **O software calcula o que o pré-registro manda.** Na execução de 09/11/2026, o cálculo do produto reproduziu o estudo 1: 9.474 de 9.474 empresa-anos iguais, coluna por coluna. Cada fórmula também é conferida contra contas feitas à mão.
- **O estudo 1 foi refeito das cópias guardadas dos dados.** Em 15/12/2026, o código do estudo, sem nenhuma linha mudada, rodou de novo com as cópias guardadas, e os 3.884 números comparados do resultado registrado saíram iguais, inclusive os acertos.

Isso mostra que o cálculo está certo. Não mostra que os alertas acertam.

#### O que não está comprovado

Não está comprovado que os alertas acertem mais que o acaso, nem que acertem mais que uma regra simples. No estudo 1, com os exercícios de 2010 a 2023 e as regras fixadas antes de olhar os dados:

- o motor acertou 7 de 13 casos que podia acertar;
- ao acaso, seriam esperados 7,37 acertos, e a chance de 7 ou mais seria de 69,3% (conta descritiva, feita depois do resultado);
- 49,9% das empresa-anos não financeiras avaliadas ficaram em alerta;
- no período inteiro, foram 108,3 alarmes por acerto. A regra boba de comparação, que alerta os 10% mais endividados de cada ano, dentro de cada grupo, acertou 6 casos, com 26,8 alarmes por acerto.

As regras, os casos, a antecedência e os limites estão em "Como o motor foi testado".

Num teste exploratório de 25/12/2026, com 5.623 empresa-anos de 2010 a 2022, não apareceu ligação entre o alerta e as republicações que diminuem o patrimônio ou o lucro. O teste só veria um efeito grande.

Num teste exploratório de 25/12/2026, a melhor de três candidatas a novo sinal não passou: em 2018 a 2022, acertou menos do que um sorteio acertaria em média.

Em outros dois testes exploratórios, de 26/12/2026, as três candidatas medidas também não passaram: em 2018 a 2022, acertaram mais do que um sorteio acertaria em média, mas não cumpriram as condições escritas antes.

#### O que está em teste

O estudo 2 testa o mesmo motor (v1), sem nenhuma mudança, nos exercícios de 2024 e 2025, que ficaram fora do estudo 1. A lista de alertas foi lacrada em 21/11/2026, e só o SHA-256 dela é público. As republicações de 2024 já eram públicas nessa data. Duas delas foram vistas em documentos públicos durante a busca de casos, antes do lacre, e nenhuma foi calculada. As de 2025 só aparecem nas demonstrações de 2026.

O teste que decide o que o produto mostra é a avaliação secundária do estudo 2, a partir de 31/05/2027. Ela compara as empresas em alerta e as fora de alerta pela chance de republicar as demonstrações do ano com diferença relevante no patrimônio líquido ou no lucro, e faz a mesma conta com a regra boba. O teste tem um limite conhecido desde o começo: são poucas republicações esperadas, e uma diferença pequena pode não aparecer no resultado.

- Se o resultado tiver as duas conclusões juntas, "associação positiva" e "o motor separa melhor que a regra boba", o v1 continua como alerta, com os números do teste ao lado.
- Em qualquer outro resultado, o v1 deixa de ser alerta quando o resultado for publicado. Os sinais continuam visíveis como descrição, com esta frase: "Não foi comprovado que o motor separa melhor que uma regra simples de endividamento." Há um caso de borda: se sair "o motor separa melhor que a regra boba" sem "associação positiva", a frase é outra: "Não foi comprovado que as empresas em alerta republicam as demonstrações mais que as outras."

Pela simulação feita depois do pré-registro, mesmo que as empresas em alerta republiquem o dobro das outras, a chance de as duas conclusões saírem juntas é de 24%. Se a regra boba também tiver ligação própria com as republicações, a chance é menor: cerca de 2% quando a ligação dela é do mesmo tamanho. O mais provável é o v1 deixar de ser alerta.

A avaliação primária, descritiva, vem depois de 01/01/2030, com os casos públicos até 31/12/2029, e não muda essa regra. O estudo 2 também testa, à parte, uma segunda versão do motor (v2), que não está no produto.

#### O selo de cada alerta

| Selo | Onde está hoje | O que quer dizer |
| --- | --- | --- |
| Em teste | O alerta do motor v1 nas não financeiras. Cerca de metade das empresas avaliadas fica em alerta, e o motor não superou o acaso no estudo 1. | Está no estudo 2, com o critério escrito antes; o resultado diz se ele continua como alerta |
| Exploratório | A regra das financeiras (peso de ganhos não recorrentes) | Nenhum teste pré-registrado a cobre; aparece como descrição e não gera alerta |
| Testado | Nenhum alerta, hoje | Passou num teste com o critério escrito antes, em dados que ficaram fora do desenvolvimento dele |

#### Próximas datas

| Data | O que acontece |
| --- | --- |
| 30/04/2027 | Data de corte das demonstrações de 2026, que mostram se os números de 2025 mudaram |
| A partir de 31/05/2027 | Avaliação secundária do estudo 2, numa sessão só |
| 31/12/2029 | Último dia para um caso público entrar no estudo 2 |
| A partir de 01/01/2030 | Segunda parte do gabarito do estudo 2 congelada; depois dela, a avaliação primária |

Alerta, não acusação. Não é recomendação de investimento.

---

### De que JSON sai cada número

| Número na página | De onde sai |
| --- | --- |
| 9.474 de 9.474 empresa-anos | `docs/invariante_numeros.json`: soma de `exercicios.*.empresa_anos_iguais` e de `exercicios.*.empresa_anos_estudo` |
| 3.884 números iguais | `docs/auditoria/reproducao_estudo_1.json`: `emenda.resultado.comparacao.comparadas` e `.iguais` |
| 15/12/2026 | `docs/auditoria/reproducao_estudo_1.json`: `emenda.resultado.inicio_utc` |
| 2010 a 2023 | `docs/resultados_numeros.json`: as chaves de `taxa.nf` |
| 7 de 13 | `docs/resultados_numeros.json`: `acerto.acertados` e `acerto.acertaveis` |
| 7,37 e 69,3% | Calculados por `chiocca.v2.analises_pos_estudo_1` de `docs/resultados_numeros.json` e `docs/analises_pos_estudo_1_numeros.json` (`variante`); a API serve em `/como-o-motor-foi-testado` (`acaso.esperado_sem_independencia` e `acaso.p_sem_independencia`), e o site publicado tem os dois em `demo/como-o-motor-foi-testado.json` |
| 49,9% | `docs/resultados_numeros.json`: soma de `taxa.nf.*.em_alerta` dividida pela soma de `taxa.nf.*.avaliadas`; a API serve em `taxa_de_alerta.nao_financeiras` |
| 108,3 | `docs/resultados_numeros.json`: `alarmes.nf.inteiro.alarmes_por_acerto` |
| 6 e 26,8 | `docs/resultados_numeros.json`: `acerto.acertados_boba` e `alarmes.nf_boba.inteiro.alarmes_por_acerto` |
| 21/11/2026 | `docs/estudo_2_lista_lacrada.json`: `calculada_em` |
| 25/12/2026, 5.623 e 2010 a 2022 (o teste exploratório) | `docs/laboratorio/brasil/resultados/BR-EXP-002-v1.json`: `execucao.fim`, `universo.empresa_anos` e `exercicios` |
| 25/12/2026, três e 2018 a 2022 (as candidatas a novo sinal) | `docs/laboratorio/brasil/resultados/BR-EXP-003-v2.json`: `execucao.fim`, `escolha.medidas.celulas` e `medida.exercicios` |
| 26/12/2026, dois, três e 2018 a 2022 (as outras candidatas) | `docs/laboratorio/brasil/resultados/BR-EXP-006-v2.json` (duas candidatas) e `BR-EXP-007-v2.json` (uma): `execucao.fim`, `leitura`, `medida.medidas.celulas` e `medida.exercicios` |
| o dobro e 24% | `docs/republicacoes_numeros.json`: `poder.simulacao.resultados`, `razao` e `as_duas_juntas`, na linha da taxa refeita de todas as republicações, com a regra boba sem efeito próprio (a mesma do item 1 da emenda 7) |
| 2% | O mesmo arquivo, na mesma linha, com a regra boba com o mesmo efeito do motor |
| Duas (republicações de 2024 vistas) | `docs/estado_do_chiocca_datas.json`: `republicacoes_vistas_antes_do_lacre`, com o trecho da emenda 7 do pré-registro do estudo 2 |

**As datas que não estavam em JSON** vão para um JSON próprio, `docs/estado_do_chiocca_datas.json`, com o documento, a seção e o trecho literal de cada uma (decisão de Roberto de 24/12/2026), e um teste confere cada trecho no documento:

- 09/11/2026, a data da execução do invariante: no README, seção "Correção do software"; o teste confere também a constante `DATA_DO_INVARIANTE` de `chiocca/v2/textos_readme.py`, que outro teste já confere contra o Git;
- 31/05/2027: no [pré-registro do estudo 2](pre-registro-estudo-2.md), seção 6; o teste confere também a constante `DATA_MINIMA` do script da avaliação secundária (o produto não importa o script);
- 30/04/2027: no pré-registro do estudo 2, seção 4.2;
- 31/12/2029 e 01/01/2030: no pré-registro do estudo 2, seção 6.

**Os que continuam fora de JSON**, como constantes que os testes já conferem:

- 10% da regra boba: a constante `PERCENTIL` de `chiocca/sinais_amostra.py` (0,9), conferida contra o pré-registro do estudo 1;
- 2024 e 2025 (e 2026, o ano seguinte a 2025): a constante `ESTUDO_2_EXERCICIOS` de `chiocca/v2/lacre.py`, conferida contra o pré-registro do estudo 2, seção 2.

## b) O selo de cada alerta de hoje

| Regra | Selo | Por quê |
| --- | --- | --- |
| Motor v1, não financeiras: M > −1,78; salto do DPO no decil superior do exercício; juro implícito acima do CDI médio do ano mais 10 p.p. | Em teste | Está na avaliação secundária do estudo 2, com o critério de saída da política, seção 3 |
| Motor v1, financeiras: peso de ganhos não recorrentes no decil superior do exercício | Exploratório | Nenhum teste pré-registrado com critério a cobre (política, seção 4); passa a ser descrição |

Os componentes do M-score e o lucro que não vira caixa não têm regra própria e não levam selo. O Altman Z'', o Piotroski F, os trechos dos documentos e o mapa do dinheiro já não geram alerta e também não levam selo.

**Onde o selo aparece:**

1. Na investigação, no cartão "Possível manipulação" do resumo, ao lado do estado atual ("Em alerta", "Sem alerta", "Não calculável").
2. Na investigação, na seção dos sinais, ao lado do nome de cada regra (M-score, DPO e juro implícito nas não financeiras; peso não recorrente nas financeiras).
3. No resumo de 30 segundos da investigação, ao lado do título da régua.
4. Na página "Estado do Chiocca", na tabela dos selos.
5. Na API, na rota nova `/api/v1/estado-do-chiocca`, com o selo de cada regra (seção c).

O selo não aparece na tabela das regras de "Como o motor foi testado", que continua como registro do estudo 1; a página ganha só uma linha com o link para "Estado do Chiocca": "O selo de cada alerta de hoje e o que está em teste estão em Estado do Chiocca." (texto aprovado por Roberto em 25/12/2026). O nome do botão do selo, para o leitor de tela, também foi aprovado em 25/12/2026: "Selo da regra: Em teste. Abrir a explicação", com o nome do selo que for. No código, o componente se chama `SeloDeProva`, para não se confundir com o `Selo` que já existe (o do estado do alerta).

**Ao lado do selo do v1** (decisão de Roberto de 25/12/2026), nos dois resumos da investigação, na tabela da página "Estado do Chiocca" e, no selo de cada regra, na explicação que ele abre: "Cerca de metade das empresas avaliadas fica em alerta, e o motor não superou o acaso no estudo 1."

**A frase que explica cada selo** (ao passar o mouse ou tocar no selo, e na página):

- **Em teste:** "Em teste: esta regra está no estudo 2, com o critério escrito antes. O resultado sai a partir de 31/05/2027."
- **Exploratório:** "Exploratório: nenhum teste pré-registrado cobre esta regra. Ela aparece como descrição e não gera alerta."
- **Testado** (para quando houver): "Testado: esta regra passou num teste com o critério escrito antes, em dados que ficaram fora do desenvolvimento dela. Os números estão na página Estado do Chiocca."

## c) O que muda com as financeiras

**A contagem, conferida no site publicado** (gh-pages `db76bd2`, só leitura, pelos JSON das investigações): a demonstração tem 267 investigações (`demo/manifesto.json`, `investigacoes`), e 6 delas são de financeiras, de 2 companhias (códigos CVM 21199 e 24180). Nenhuma das 6 está em alerta: nas 6, a regra do peso não recorrente foi calculada e ficou abaixo do corte. A contagem de Roberto está certa. Das outras, 212 são de não financeiras (159 em alerta e 53 sem alerta) e 49 ficam fora dos dois grupos do estudo 1 (47 sem receita no ano e 2 sem a versão da época).

| Onde | O que muda | O que não muda |
| --- | --- | --- |
| Telas | Nas 6 investigações de financeiras, a regra do peso não recorrente deixa o estado "Sem alerta" e passa a "Descrição", com o selo "Exploratório"; o cartão do resumo diz que a regra das financeiras não gera alerta. Se um dia ela passar do corte, a tela diz "acima do corte da regra exploratória", nunca "Em alerta". Nas não financeiras, só entra o selo "Em teste". | O valor, a regra, o percentil, o histórico, a confiança e a linhagem de cada sinal; a tabela das regras de "Como o motor foi testado" |
| Contrato (`docs/contratos.md`, seção 3) | A coluna "Gera alerta?" da família "possível manipulação" passa a separar os grupos: não financeiras, sim, pela regra do estudo 1, com o selo "em teste"; financeiras, não, descrição, com o selo "exploratório". As seções 6 (API) e 7 (interface) ganham a rota e a página novas. | As outras famílias, as regras de cálculo e o aviso fixo |
| API | Rota nova `/api/v1/estado-do-chiocca`, com os números da página e o selo de cada regra | O modelo da investigação: `alerta_v1` continua a dizer se a regra do estudo 1 disparou, como registro; nenhum campo sai nem muda de sentido |
| JSON da demonstração | Um arquivo novo, `demo/estado-do-chiocca.json`, e o `demo/manifesto.json` (um arquivo a mais e o total de bytes) | Os 534 JSON das investigações, o `demo/indice.json` e o `demo/como-o-motor-foi-testado.json` |
| PDF | Depende da opção (abaixo) | O gerador registrado (`chiocca/v2/pdf_simples.py`), em todas as opções |

**Se algum PDF publicado mudaria.** Hoje, o PDF de cada investigação traz a seção "Possível manipulação (motor v1, estudo 1)" e, em cada regra, a linha "Alerta pela regra do estudo 1: sim" ou "não". Nos 12 PDFs das financeiras (6 investigações, PT e EN), a linha diz "não". Nenhum PDF publicado mostra alerta de financeira. O texto do PDF é gerado por `chiocca/v2/pdf_investigacao.py`, que não está registrado; o gerador registrado só desenha o texto.

| Opção | PDFs publicados que mudam | Prós | Contras |
| --- | --- | --- | --- |
| A. O selo só nas telas, na API e na página; `pdf_investigacao.py` não muda | Nenhum dos 534 | Os PDFs não mudam, como pede o CLAUDE.md | Um PDF gerado na hora pela API para uma financeira acima do corte diria "Alerta pela regra do estudo 1: sim" |
| A'. Como a A, e `pdf_investigacao.py` muda só para a regra das financeiras acima do corte, que passa a dizer "acima do corte da regra exploratória (não gera alerta)" | Nenhum dos 534, porque nenhuma das 6 está acima do corte; a rota que regera os PDFs dos JSON publicados confere isso (mudaram: 0) | Os PDFs publicados não mudam, e os PDFs futuros seguem a política | Os 12 PDFs das financeiras continuam sem o selo "exploratório" |
| B. O selo "exploratório" no PDF das financeiras | Os 12 PDFs das financeiras; os outros 522 saem iguais | O PDF das financeiras fica igual à tela | Muda PDFs publicados; precisa de decisão de Roberto, como a regeração de 01/12/2026 |
| C. O selo nos dois grupos | Os 12 das financeiras e os 424 das não financeiras com as regras do v1, 436 ao todo; e os 4 exemplos de `docs/exemplos/` | PDF e tela iguais em tudo | Muda a maior parte dos PDFs publicados e os exemplos versionados |

**Decisão de Roberto de 24/12/2026: a opção A'.** Nenhum PDF publicado muda, o gerador registrado não muda, e um PDF novo nunca chama de alerta a regra das financeiras. Na tela, ao lado do link do PDF, uma linha diz: "O PDF registra as regras do estudo 1 e não traz o selo; veja Estado do Chiocca."

## d) O texto da página depois da avaliação secundária

Escrito agora, antes de qualquer resultado. Os campos entre chaves saem de `docs/estudo_2_secundaria.json`, que o script congelado grava na sessão da avaliação: `resultado`, `motor.em_alerta.taxa`, `motor.fora_de_alerta.taxa`, `motor.dr`, `motor.dr_limite_inferior_95`, `regra_boba.dr`, `motor_menos_regra_boba.diferenca_dr`, `motor_menos_regra_boba.limite_inferior_95` e `motor_menos_regra_boba.resultado`. Os dois textos substituem a seção "O que está em teste"; o resto da página continua.

### Se o v1 continuar como alerta (as duas conclusões juntas)

> **O que foi testado**
>
> Na avaliação secundária do estudo 2, feita em {data da sessão}, o resultado teve as duas conclusões juntas: "associação positiva" e "o motor separa melhor que a regra boba".
>
> Entre as empresa-anos não financeiras avaliadas, {taxa em alerta} das que estavam em alerta e {taxa fora de alerta} das que estavam fora republicaram as demonstrações com diferença relevante no ano seguinte. A diferença foi de {DR do motor}, com limite inferior de {limite da DR} no intervalo unilateral de 95%. Na regra boba, a diferença foi de {DR da regra boba}. O motor ficou {diferença} acima da regra boba, com limite inferior de {limite da diferença}.
>
> Por isso, o v1 continua como alerta, com estes números ao lado, e o selo dele passa de "em teste" a "testado". Testado não quer dizer que cada alerta acerta: quer dizer que, no teste, as empresas em alerta republicaram mais que as outras, e que o motor separou melhor que a regra boba.
>
> A avaliação primária, descritiva, vem depois de 01/01/2030, com os casos públicos até 31/12/2029.

Neste caso, o selo do v1 passa a "testado" (decisão de Roberto de 24/12/2026). Na tabela dos selos, o v1 vai para a linha "Testado", e a linha "Em teste" fica com "Nenhum alerta, hoje".

### Em qualquer outro resultado

> **O que foi testado**
>
> Na avaliação secundária do estudo 2, feita em {data da sessão}, o resultado foi "{resultado}" e, na comparação com a regra boba, "{resultado da comparação}".
>
> Não foi comprovado que o motor separa melhor que uma regra simples de endividamento.
>
> Por isso, desde {data da publicação do resultado}, o v1 não é mais alerta no Chiocca. Os sinais continuam visíveis como descrição, com o valor, a regra e o contexto de cada um. Não comprovado não quer dizer inútil.
>
> Os números do teste: entre as empresa-anos não financeiras avaliadas, {taxa em alerta} das que estavam em alerta e {taxa fora de alerta} das que estavam fora republicaram as demonstrações com diferença relevante no ano seguinte (diferença de {DR do motor}, com limite inferior de {limite da DR} no intervalo unilateral de 95%; na regra boba, {DR da regra boba}).
>
> A avaliação primária, descritiva, vem depois de 01/01/2030, com os casos públicos até 31/12/2029.

A frase "Não foi comprovado que o motor separa melhor que uma regra simples de endividamento." é a da política, seção 3. No caso de borda, quando sai "o motor separa melhor que a regra boba" sem "associação positiva", ela contradiria o resultado; por isso, nesse caso, a frase no texto acima passa a ser "Não foi comprovado que as empresas em alerta republicam as demonstrações mais que as outras." (decisão de Roberto de 24/12/2026, registrada na política, seção 3). O critério de saída não muda: o v1 deixa de ser alerta do mesmo jeito.

Neste caso, os sinais do v1 aparecem como descrição, sem selo, só com a frase (decisão de Roberto de 24/12/2026: "exploratório" quer dizer que nenhum teste cobre a regra, e isso não seria verdade). A tabela dos selos continua na página, sem a linha do v1, porque a regra das financeiras segue como "exploratório".

## e) O plano da implementação

Roberto antecipou para 24/12/2026 o código do selo, que a política deixava para janeiro. Nada é publicado no site oficial sem a aprovação dele; o código vai antes para uma prévia, fora do site oficial.

**Arquivos que mudam (nenhum registrado):**

- Novos:
  - `chiocca/v2/estado.py`: os dados da página, lidos dos JSON da seção a, e o selo de cada regra;
  - `docs/estado_do_chiocca_datas.json`: as datas da página com o documento, a seção e o trecho de cada uma (decisão 6);
  - `web/app/estado-do-chiocca/page.tsx`: a página;
  - `web/components/SeloDeProva.tsx`: o selo.
- Mudam:
  - `chiocca/v2/api.py` e `chiocca/v2/modelos.py`: a rota e o modelo novos;
  - `chiocca/v2/demonstracao_estatica.py`: grava `demo/estado-do-chiocca.json`;
  - `chiocca/v2/gh_pages.py`: a montagem com a demonstração publicada passa a aceitar o arquivo novo, e só ele;
  - `chiocca/v2/pdf_investigacao.py`: só na opção A';
  - `web/components/Resumo.tsx`, `Sinais.tsx`, `Resumo30.tsx` e `Pecas.tsx`: o selo e o estado "Descrição";
  - `web/lib/textos.ts`, `tipos.ts`, `api.ts` e `contrato.mjs`: os textos PT e EN, os tipos, a chamada e a conferência do JSON novo;
  - `web/components/Topo.tsx` e `Rodape.tsx`: o link da página;
  - `web/app/como-o-motor-foi-testado/page.tsx`: só a linha com o link; a tabela das regras não muda;
  - `docs/contratos.md` e `docs/en/contracts.md`: seções 3, 6 e 7.
- Ficam para a rodada da publicação oficial (decisões 7 e 8): os links da página e da política no README e a atualização das seções 4 e 6 da política.

**Testes:**

- Um teste novo (`tests/test_v2_estado.py`): cada número da página é igual ao do JSON de origem; cada data do JSON das datas está, com o trecho, no documento e na seção indicados, e as do estudo 2 batem com o pré-registro e com a constante do script; o selo de cada regra bate com a tabela da política, seção 4; a regra das financeiras nunca sai como "Em alerta"; a página não usa a palavra proibida e não fala da frente dos EUA; o PT e o EN têm os mesmos números.
- Os testes da API, do contrato do site e da demonstração estática ganham a rota e o arquivo novos.
- No site, os testes do selo e do estado "Descrição" (`node --test`) e o teste de tela da página nova, em PT e EN.
- Na opção A', a rota que regera os PDFs dos JSON publicados confere que os 534 saem iguais (mudaram: 0).

**Nenhum arquivo registrado muda.** Não mudam: os registros de congelamento (`docs/*_congelado.json`) nem os arquivos que eles registram, entre eles o motor (`chiocca/sinais/`, `chiocca/sinais_amostra.py`), o script do estudo 2 (`chiocca/v2/estudo2/`), o lacre (`chiocca/v2/lacre.py`) e o gerador de PDF (`chiocca/v2/pdf_simples.py`); os pré-registros e as emendas; os carimbos; os registros das listas lacradas; o estudo 1 (`docs/resultados_numeros.json` e o gabarito). A confirmação é feita pelos testes de congelamento que já existem e pelo relatório automático de cada sessão.

**As decisões de Roberto de 24/12/2026:**

1. O texto da página e as frases dos selos: aprovados, com as mudanças do item 1 da resposta dele ao relatório de 24/12/2026.
2. O PDF: opção A'.
3. O selo do v1 passa a "testado" se as duas conclusões saírem juntas.
4. Em outro resultado, os sinais do v1 ficam sem selo, só com a frase. "Exploratório" quer dizer que nenhum teste cobre a regra, e isso não seria verdade.
5. O selo fica em rota e arquivo próprios, sem mudar os 534 JSON.
6. As datas vão para um JSON próprio, com o documento e a seção de cada uma e um teste contra o pré-registro.
7. O README ganha os links da página e da política, só na rodada da publicação oficial.
8. As seções 4 e 6 da política são atualizadas na mesma rodada.

## f) O que entrou com a publicação de 25/12/2026

Por decisão de Roberto de 25/12/2026, a página e o selo vão para o site oficial com estas mudanças:

- na página: o texto novo de "O que o Chiocca é", a seção "O objetivo", a frase "Não é acusação: um alerta não prova fraude." e, em "Em qualquer outro resultado", a frase do caso de borda, que já estava na política, seção 3;
- a frase ao lado do selo do v1 (seção b);
- na página inicial: "Pesquisa em detecção de fraude contábil nas companhias abertas brasileiras." e "Estas 32 companhias foram escolhidas porque tiveram caso público.", com o número contado na demonstração;
- o tipo do caso: "Processo da CVM", no lugar de "Condenação da CVM", porque a decisão final e a data do julgamento de cada processo ainda não foram conferidas uma a uma; e a frase "Caso público desde {data}: {tipo}.";
- o aviso de provável erro de escala da companhia, calculado na tela, quando todas as contas destacadas no comparativo mudam exatamente mil vezes;
- no rodapé, a licença dos dados e o pedido para avisar de erros;
- acertos: a frase para um sinal só, a sigla CVM em maiúsculas no meio da frase e o topo em duas linhas no tablet.

## g) As três frases novas de 25/12/2026

Por decisão de Roberto na resposta ao relatório de 25/12/2026, com o texto dado por Roberto:

- em "O que está em teste", a frase sobre as republicações de 2024 diz quantas foram vistas antes do lacre e que nenhuma foi calculada, no lugar de "ninguém do projeto as calcula nem olha antes da avaliação"; a [política de sinais](politica-de-sinais.md), seção 5, tem o mesmo texto;
- em "O que não está comprovado", o teste exploratório [BR-EXP-002](laboratorio/brasil/resultados/BR-EXP-002-v1.md);
- em "O que está em teste", a chance de as duas conclusões saírem juntas, pela simulação de `python -m chiocca.v2.republicacoes`.

Nada mais muda no site com esta publicação.

## h) As duas frases novas da noite de 25/12/2026 e a autópsia da Americanas

Por decisão de Roberto na resposta ao relatório da noite de 25/12/2026, com o texto dado por Roberto:

- em "O que não está comprovado", o teste exploratório [BR-EXP-003](laboratorio/brasil/resultados/BR-EXP-003-v2.md), das candidatas a novo sinal;
- em "O que está em teste", ao lado dos 24%, a chance menor se a regra boba também tiver ligação própria com as republicações;
- a autópsia da Americanas passa da prévia a página do site, em `/autopsia-da-americanas/`, com uma frase trocada: "O pré-registro esperava que o M-score disparasse pelo lucro que não virou caixa e pela piora na qualidade dos ativos."

Nada mais muda no site com esta publicação.

## i) A frase nova de 26/12/2026 e a página "Como funciona"

Por decisão de Roberto na resposta ao relatório de 26/12/2026, com o texto proposto no relatório e aprovado por Roberto:

- em "O que não está comprovado", uma frase só para os testes exploratórios [BR-EXP-006](laboratorio/brasil/resultados/BR-EXP-006-v2.md) e [BR-EXP-007](laboratorio/brasil/resultados/BR-EXP-007-v2.md);
- a página "Como funciona" passa da prévia a página do site, em `/como-funciona/`, com link no menu e na página inicial e sem o aviso de prévia. O texto dela é o da prévia, sem mudança.

Nada mais muda no site com esta publicação.
