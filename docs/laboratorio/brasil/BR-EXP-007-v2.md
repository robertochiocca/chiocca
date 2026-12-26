# Ficha BR-EXP-007, versão 2: a virada do ano que os trimestres mostram, contra o problema no documento seguinte, com 10% de alertas por exercício

> **exploratório, não registrado.** Gerada por `python -m chiocca.laboratorio.ficha_br --documentos` a partir de `BR-EXP-007-v2.json`; ficha 9 da fila do laboratório do Brasil, separada da fila dos EUA (a regra de um experimento por vez vale para as duas). Aprovada por Roberto em 25/12/2026: o item 2 da mensagem, com estas palavras: “BR-EXP-007: APROVADA, COM UMA EMENDA ANTES DE RODAR” e “Motivo: 60 dos 157 acontecimentos da medida são do exercício de 2022, e 43 companhias avaliadas entregaram de novo a DFP desse ano. Pelo índice público, contando todas as companhias com exercício em dezembro, 44 das 69 entregas novas da DFP de 2022 caíram de agosto a novembro de 2023. Pode ter sido uma cobrança só de forma. a) Antes de cruzar qualquer coisa, leia o motivo de cada DFP entregue de novo depois do corte, nos exercícios de 2012 a 2022, se o documento trouxer esse campo. Documentos e textos ficam no privado, no mesmo dia. No público, só contagens com a máscara. b) Escreva e envie a regra de classificação antes de ler os motivos, com três classes fechadas: “muda número, nota ou relatório do auditor”; “só forma” (assinatura, declaração, anexo, proposta, dado cadastral); e “motivo não declarado”. c) Só a classe “só forma” sai do acontecimento, na escolha e na medida. “Motivo não declarado” continua contando. d) Se em menos de 80% dos casos der para ler e classificar o motivo, a DFP entregue de novo sai inteira do acontecimento, nos dois períodos. e) Se for uma causa comum, diga qual é e com que fonte. Se não achar, diga que não achou. f) Refaça as contagens e a simulação, grave a ficha como versão 2, envie e só então rode. O resto da ficha fica como você escreveu. Ela roda mesmo que a chance de vencer caia, e a simulação nova fica na ficha.”

- **Classificação:** exploratório
- **Usa o desfecho:** sim
- **Exercícios:** de 2012 a 2022
- **Universo:** As empresa-anos não financeiras avaliadas pelo v1 no estudo 1, de 2012 a 2022: as candidatas usam os ITRs de t e de t−1, e não há ITR de 2010. O alerta de cada regra é dado entre todas as avaliadas do exercício, como seria na época. A medida usa as que têm a DFP seguinte comparável e não republicaram o ano: 4.652, sendo 1.902 em 2012 a 2016, 398 em 2017 e 2.352 em 2018 a 2022 (docs/acontecimentos_numeros.json).

## Objetivo

Procurar um sinal para o v3 no que o balanço anual não mostra (decisão de Roberto de 25/12/2026, item 5g). O balanço anual é a foto de um dia; os ITRs mostram outros três. As três candidatas medem o quanto a foto do fim do exercício destoa dos trimestres: a dívida que some, os fornecedores que incham ou as contas a receber que incham. O que se procura é o problema no documento: a DFP entregue de novo, um atraso ou um aviso, nos 12 meses depois do corte. A DFP que voltou só por causa da forma não conta. A melhor das três em 2012 a 2016 é medida uma vez só, em 2018 a 2022. O resultado não muda o v1, o v2, o estudo 2, a política de sinais nem o produto.

## Hipótese

Hipótese do agente, escrita antes de cruzar qualquer coisa: quem arruma o balanço só para a foto do fim do exercício costuma estar apertado, e o aperto aparece depois nos documentos. O efeito deve ser pequeno e pode não aparecer. Não há expectativa numérica.

## Linhas de base

- A regra boba, com o mesmo orçamento: as empresa-anos com a maior alavancagem do exercício, (ativo total − patrimônio líquido) ÷ ativo total (a coluna `alavancagem` do estudo 1).
- O histórico de problemas, com o mesmo orçamento: primeiro as companhias que já tiveram o problema no documento em algum exercício anterior, de 2010 em diante; dentro de cada parte, a maior alavancagem primeiro. O de t−1 termina no dia do corte de t, e por isso é todo visível nele.
- O sorteio com o mesmo orçamento: a precisão esperada é a taxa de base (os acontecimentos ÷ as empresa-anos), sem semente.

## Métricas

- O desfecho: o problema no documento, como em docs/dados-novos.md. Nos 12 meses depois do corte, qualquer uma de cinco coisas: a DFP do exercício entregue de novo, salvo quando o motivo declarado é só de forma (docs/regra-dos-motivos.md); a DFP seguinte com atraso; um ITR do exercício seguinte com atraso; um aviso ao mercado de refazimento das demonstrações; ou um de adiamento. O ITR entregue de novo não conta: a CVM só guarda a última versão dele, e a candidata ficaria sem o número da época justamente nesses casos.
- Quem tem a republicação anual do mesmo exercício, de qualquer grupo, sai da conta dos dois lados, na escolha e na medida: a de 2018 a 2022 está gasta (decisão de Roberto de 25/12/2026, item 4d), e o desfecho tem de ser o mesmo nos dois períodos. O alerta dessas companhias continua gastando o orçamento.
- A precisão no orçamento: os acontecimentos em alerta ÷ as empresa-anos em alerta com a medida, nos exercícios do período juntos. Ao lado: os alarmes por acerto, os acontecimentos em alerta ÷ todos os acontecimentos e a taxa de base.
- A DR dentro dos decis de alavancagem do alerta da escolhida, com o erro do bootstrap por companhia que refaz os decis. É a conta do BR-EXP-003, com as mesmas funções.
- A diferença de precisão entre a escolhida e cada regra a vencer, pareada: o mesmo sorteio de companhias para as duas, com o limite inferior unilateral de 95%.
- A conta da leitura intermediária: a mesma DR dentro dos decis, só com as companhias que nunca tinham tido o problema no documento, pelo que era visível no corte.

## Parâmetros e sementes

- **Semente:** 20261225
- **Reamostragens:** 10000
- A virada de uma conta: (o valor no fim do exercício − a média dos três trimestres) ÷ o ativo total do fim do exercício. O que conta é a virada de t menos a de t−1, para a época do ano de cada negócio sair da conta.
- Dívida líquida: empréstimos de curto prazo + empréstimos de longo prazo − caixa e equivalentes − aplicações financeiras. Vale a queda: primeiro quem mais baixou a dívida na virada, além do que tinha baixado em t−1.
- Fornecedores: vale a alta. Primeiro quem mais aumentou fornecedores na virada, além do que tinha aumentado em t−1.
- Contas a receber: vale a alta. Primeiro quem mais aumentou as contas a receber na virada, além do que tinha aumentado em t−1.
- As contas são as do mapa congelado (`variaveis.CONTAS`), com o mesmo código no ITR e na DFP, e do mesmo tipo (consolidado, se houver).
- O número da época: o fim de cada exercício vem da DFP dele, na versão pública no corte dele. O trimestre vem da versão guardada do ITR, e só vale se ela foi entregue até o corte de t. Sem algum dos seis trimestres, alguma das contas ou o ativo total, sem valor, e nunca em alerta.
- Orçamento: em cada exercício, as ⌈10% × n⌉ primeiras, com n = as avaliadas do exercício. O maior valor primeiro; no empate, a maior alavancagem e, depois, o menor código da CVM; sem valor, nunca em alerta.
- Bootstrap: por companhia, com todas as empresa-anos dela, 10.000 reamostragens, semente 20261225. O alerta é o da época e não muda na reamostragem; os decis são refeitos.
- Células: nenhuma célula publicada com menos de 5 companhias; as contagens de 1 a 4 aparecem como "menos de 5".

## Decisões escritas antes de rodar

- **O dado da escolha e o dado da medida:** Nenhum dos dois está gasto, e nenhum é o do BR-EXP-006. A escolha usa os problemas no documento dos exercícios de 2012 a 2016: 152 acontecimentos em 1.902 empresa-anos. A medida usa os de 2018 a 2022, uma vez só: 128 em 2.352. Depois dela, esse dado está gasto, e nenhum outro sinal é medido contra ele.
- **Por que não medir contra o trimestre reapresentado:** As candidatas são feitas com os números dos trimestres. Se um deles é corrigido depois, a candidata e o desfecho mudam pela mesma razão, e a ligação apareceria sozinha.
- **A emenda: o motivo da DFP entregue de novo:** Por decisão de Roberto de 25/12/2026, o motivo de cada DFP entregue de novo depois do corte foi lido antes de cruzar qualquer coisa, por uma regra enviada antes (docs/regra-dos-motivos.md). De 172 casos de 2012 a 2022, quase todos puderam ser lidos e classificados, acima dos 80% da regra. A classe “só forma” sai do acontecimento, na escolha e na medida: em 2012 a 2016, os acontecimentos passam de 161 para 152; em 2018 a 2022, de 157 para 128, e só no exercício de 2022, de 60 para 40. “Motivo não declarado” e o que não foi lido continuam contando.
- **O que já se sabia nesta data:** O docs/dados-novos.md contou os acontecimentos, e o docs/motivos.md contou os motivos das DFPs entregues de novo, lidos sem calcular nem olhar nenhum sinal. O agente só cruzou desfechos entre si, para ver se eram os mesmos. Nenhuma candidata desta ficha foi calculada com dado de verdade nem cruzada com nada. O BR-EXP-002 e o BR-EXP-003 mediram outros sinais, contra a republicação anual.
- **As escolhas do agente:** Foram propostas na versão 1, e Roberto as aprovou em 25/12/2026: as três candidatas; juntar cinco coisas num desfecho só; tirar da conta quem republicou o ano, também na escolha; exigir os seis trimestres; e o desempate pela alavancagem.
- **Detalhes fechados antes de rodar:** A versão 1 não os dizia, e o agente os escreveu antes de rodar. As oito datas (os dois fins de exercício e os seis trimestres) usam o mesmo tipo de demonstração, o da DFP de t. O exercício t−1 tem de terminar um ano antes, no plano de contas não financeiro, e o ativo total dos dois fins tem de ser maior que zero. Uma conta que falta tira o valor só da candidata que a usa. Um número entregue na escala errada entra como foi entregue. O histórico usa a definição nova desde 2012; as DFPs entregues de novo de 2010 e 2011, cujo motivo não foi lido, continuam contando nele.
- **A escolha, em 2012 a 2016:** Vale a maior precisão no problema no documento, com o orçamento de 10%; no empate, a ordem escrita aqui: a dívida líquida, depois os fornecedores, depois as contas a receber. A precisão das três é publicada, ao lado das duas regras a vencer.
- **O intervalo de 2017:** O problema de 2016 é visto até abril de 2018, nos documentos de 2017. Com o intervalo, a escolha e a medida não usam os mesmos documentos. Nada é medido em 2017.
- **Leitura escrita antes:** As mesmas do BR-EXP-003, sem nenhuma condição mais fácil, com o histórico de problemas no lugar do de republicações. Três condições, em 2018 a 2022: (1) a DR dentro dos decis de alavancagem com DR ÷ erro de 1,645 ou mais; (2) a precisão acima da regra boba, com o limite inferior da diferença pareada acima de zero; (3) o mesmo contra o histórico de problemas. Com as três, a escolhida vence. Com a (1), a (2) e a conta da leitura intermediária, e sem a (3), a leitura é “acrescenta”: a escolhida não venceu o histórico de problemas, e isso não é vitória. Em qualquer outro caso, nenhuma das duas.
- **O que cada leitura manda fazer:** Se vencer, o agente escreve o rascunho do pré-registro do v3 com a escolhida como sinal, a confirmar em exercícios novos. Se acrescentar, o que quer dizer que não venceu o histórico de problemas, o rascunho junta os dois numa fórmula fechada, e esse v3 só vale se vencer o histórico sozinho em exercícios novos. Se nenhuma, o v3 não parte da escolhida. Se o BR-EXP-006 também der um sinal, juntar os dois é outra decisão de Roberto. Nenhuma leitura muda o v1, o v2, o estudo 2, a política de sinais nem o produto.
- **O que não é lido:** Nenhum zip da DFP nem do ITR de 2024 em diante. A DFP e o ITR de 2023 entram só como o ano seguinte de 2022; do IPE de 2024, só as linhas até o fim da janela de 2022, em abril. O parecer do auditor fica fora (achado BR-21). O gabarito, os casos em observação e as listas lacradas do estudo 2 não são lidos.
- **Quando roda e o que sai:** Depois de enviada. O código foi escrito depois da aprovação, testado só com dados inventados e enviado antes desta ficha. A escolha e a medida única saem na mesma execução. Se faltar uma escolha que possa mudar o resultado, nada é cruzado, e ela é relatada. Saem só agregados, em PT e EN, com um relatório curto; os valores por empresa-ano vão para o repositório privado no mesmo dia.

## Simulação feita antes de rodar

- Nenhum sinal e nenhum acontecimento de verdade entraram. A lista de 10% da candidata, o que dá para medir e os acontecimentos foram sorteados (`python -m chiocca.laboratorio.brasil.simulacao_v2`), com as contagens novas, de docs/acontecimentos_numeros.json. De verdade, só as empresa-anos avaliadas e a alavancagem.
- Quem já teve o acontecimento tem mais chance de ter de novo. Quantas vezes mais, nestes dados, não foi contado: a tabela usa 2,73, o das republicações anuais, e 4. Quanto maior esse número, mais difícil vencer o histórico.
- Cada linha diz a chance de cada leitura se quem está em alerta tiver a chance multiplicada pelo efeito, em 2.000 simulações com 1.000 reamostragens, com as condições como estão escritas aqui.
- Com 3 vezes a chance, a escolhida vence em 20,4% a 47,2% das simulações; com 2 vezes, em 1,1% a 6,4%. Mesmo com um sinal forte, o mais provável é a escolhida não vencer.
- O resultado desta simulação não muda nenhuma condição.

| Quem já teve, em relação aos outros | Chance de quem está em alerta | vence | acrescenta (não venceu o histórico de problemas) | nenhuma |
| --- | --- | --- | --- | --- |
| 2,73 vezes | sem efeito | 0,0% | 0,1% | 99,9% |
| 2,73 vezes | 2 vezes | 6,4% | 25,1% | 68,5% |
| 2,73 vezes | 2,5 vezes | 23,2% | 41,9% | 34,8% |
| 2,73 vezes | 3 vezes | 47,2% | 38,6% | 14,2% |
| 4 vezes | sem efeito | 0,1% | 0,3% | 99,7% |
| 4 vezes | 2 vezes | 1,1% | 26,5% | 72,4% |
| 4 vezes | 2,5 vezes | 5,9% | 47,4% | 46,7% |
| 4 vezes | 3 vezes | 20,4% | 55,4% | 24,1% |

O resultado inteiro: `docs/laboratorio/brasil/simulacoes/BR-EXP-007-v2.json`, SHA-256 `6135ae278b27e50d1966570ece67affe0e4e7fa55b57ccbf47489cc14d2e5861`.

## Entradas

| Entrada | SHA-256 registrado |
| --- | --- |
| `base_empresa_ano` | `c2bd7873f1da1a1c24b3dac12363a8161a7b9ace2387cef9fe13e2d06fbd30bb` |
| `sinais_do_estudo_1` | `c79867082585e57b288b20a991f77fda7b898422c581d27e74b0ea5e4b84e9b1` |
| `copia_cadastro` | `bfa32041402a430b8cc1e5237d377554035369f511d0c9c2169a0182b4105d8c` |
| `leitura_dfp` | `95be3bac6596aba308779ec6e2006896f093b96012ff23e42656e484df1b45c1` |
| `base_contas_2010` | `2cf42c7f7af8f9f61bfe4d8071f1680f86baf2e5e0a87a3bf5a46a4f40c3bee2` |
| `base_contas_2011` | `b00f4ed13d875b186a4e4d1790fc0232c3cf1cdf476df5f9428bfdd145603417` |
| `base_contas_2012` | `4572cae5dd978ef6a207288b94b3927d048094c26cfdb88ea0882a69a5341786` |
| `base_contas_2013` | `ab15df25f7b439c46e6390c545c136c0e5c01e1036f8626cc782b86c4d555d3a` |
| `base_contas_2014` | `98eb1c80120365e5c8362b7592781d44b9e505487111d8b4cc742cdc8c8ada5a` |
| `base_contas_2015` | `b47b9f2cc337473aa95929ae35c4f943fc4bf356e2c3bc65e79885f7b37b8074` |
| `base_contas_2016` | `b72f7fdaa79a28e112ab2673587b4784c6cb66a3756f3e056b57a05f5445df2b` |
| `base_contas_2017` | `5855f698eed471fb522d3a2db827fb4f9c0bf5057b18e29533836b6c947f93e8` |
| `base_contas_2018` | `52f675e09a92f9fad730148c7768db522e8789a90360ba323ecfa36575e09dbd` |
| `base_contas_2019` | `c3502b0f17910a14357560643a6010f00482b0953440d1577c4add2e27c12537` |
| `base_contas_2020` | `3c43f586e969a3477b6b8b50f8f54b35827f3d37feb87c33c7ed34c73ef13c2b` |
| `base_contas_2021` | `6bf7bbdb0699a4a6526ca80f35c7b1a20811764970ce3da5477d55028a4be3d4` |
| `base_contas_2022` | `add3eea48ea3936434487b99e925926f69a6c26e6a5612c4fb3c2dd9fee834b7` |
| `base_contas_2023` | `9a4ed2087601beb8998c635163c947df814b54f9847b6521c0328aad83f19001` |
| `copia_dfp_2010` | `c6a9c95c2510e8a71bb583084492e9c52c3f423a3be56f1c5d2dd4f6960677ff` |
| `copia_dfp_2011` | `858423fba40124d7a30abea4e70248f7251e1d2c792e9fcece5a57afd3115f34` |
| `copia_dfp_2012` | `3aff7a726d324d29924887eed45bbc58bc30b66cd9079bafe701d55efdfe0849` |
| `copia_dfp_2013` | `ef379ac9aab9567434ca6d36053d8bd1f0a2a47a0c65a2e1d218259da530e224` |
| `copia_dfp_2014` | `b8795dba134754475a485c0f88b6542face6613bb418d261caa011d90e032f28` |
| `copia_dfp_2015` | `39a7001be9eaa91a6acc83831c816794df4f92441d7702b80da6c4b234352b4e` |
| `copia_dfp_2016` | `772f06a73c5fe80534b61365ea5d03f9d8fcce21b87823bd5c9d48699bcf71d5` |
| `copia_dfp_2017` | `1ff8185d61759e49b406c55c5d0b593587c2e76e9032c95f836f7fea02fc9d58` |
| `copia_dfp_2018` | `280dcf5acd7bdb529acc186c9a1195092a1e06cf1e33ddcdca0b11c31261296f` |
| `copia_dfp_2019` | `bc82a1162b44686e8953b521e3424a5938b6661ff4655f832db4ea9488296a0d` |
| `copia_dfp_2020` | `8fb97d1887aed1e1e2d85e54cb133baf9f65b9f46f60fa8720f09c1f7a74362e` |
| `copia_dfp_2021` | `64b8693b709538a0357c5179ae02231cb380d0000956ee57a873a21d4efda2e4` |
| `copia_dfp_2022` | `9eb49d92587a031b72017678630cecd438e85ac59fdb38fae62a35fe4960899d` |
| `copia_dfp_2023` | `504b124cb4073ff9e156ffca977565f10cd62589dbf9b1a716d433cddfc6651d` |
| `copia_itr_2011` | `11f0d8cc47bad618a6e705a4615f8444d652967cc210dd29af8d18cad11b2a9a` |
| `copia_itr_2012` | `f1d642a1a644e2528ae96c7963e6319a87537d083d003f965cee637ff9d39842` |
| `copia_itr_2013` | `a336c9d5d5f2e4650bf2c16a80600daf3a423d7bbcd594f1d8dd94bf12f148ea` |
| `copia_itr_2014` | `c10271ea978a7da9c0fb2ef57d6b485dc9eb8032c0634479d8f4afa90ba0ead9` |
| `copia_itr_2015` | `2755f06e74668144620b4265e59db8149284252a1b3a5bb6404c0db22b21c64b` |
| `copia_itr_2016` | `3c2954a0d7e2c4c1c6dec157134e959fd0dea0ba53001d4bab01d04727d67c21` |
| `copia_itr_2017` | `f2e626260461ec4e04614d32212ca8dc5a1be7c5b56c261343eb8866c9ed5f26` |
| `copia_itr_2018` | `a551278c83e5c0584edd2a29b6035e34e833176176827e3f04a28f8373df536b` |
| `copia_itr_2019` | `dbfe1e32296563a9efdcb993ed5811876e3d50b778bc547fe004af15b9a75021` |
| `copia_itr_2020` | `4ca11b431eb21aa98f813a3c18086ca600f234f5eb0dcec0c51a8641fccbca0a` |
| `copia_itr_2021` | `c8723d5ccd4a6e99e9bc1566f2a558139cee1c2d96e4b940c4bcbedcb46a173a` |
| `copia_itr_2022` | `67a20d85e2dd00f23e438a1c33f100dfc73e4db599393d913b6dd7e58ffb0001` |
| `copia_itr_2023` | `e2083e923a050243688955ad13f6a08b25216e806da76fe24cc5a9c0eda523c5` |
| `copia_ipe_2010` | `5a59cfe177e36263fe7ba2e722cf45f2f82b5453e516d15d30871e65cfa58be8` |
| `copia_ipe_2011` | `d499177fb7ac34708db372582d6a885f11d264cb8add760da2f930958b9cf63d` |
| `copia_ipe_2012` | `0118951a04a1eb90b58914e133fd0bef7e98350c1df49d502e10455011a70b80` |
| `copia_ipe_2013` | `369ed51fbb1bccf3d4820dc63882b8aad09762aaab084658cd5de9462a874fcd` |
| `copia_ipe_2014` | `ec6ac4b2ef19cf69058a4a16fc64efd14bca6c40b50d1ae63ce5647c2ed208bd` |
| `copia_ipe_2015` | `35442297cf883e17194d026ec459b406ed14162048f88d8373333ac691404154` |
| `copia_ipe_2016` | `b216fc82aa83206d8c7ded8f7841f1ca70572f0d2b10f0655971854ceab179d7` |
| `copia_ipe_2017` | `5bdcc18b2c1ef7c5d593633a50d7737e35c22b610fe170dc16384c2d20a1a16b` |
| `copia_ipe_2018` | `8bc30f64ec4e2b2ec6805de1fa97afd10d8790d2334a6350b71221661ccdf9ea` |
| `copia_ipe_2019` | `1ece808881dc17f09dfaaa5cd81ee5ff9f96cb705f23787f269ebce24450ee55` |
| `copia_ipe_2020` | `757704676e462302d7c5234bd48f8ea5fa7a4b2dda7f15b1f882f3025429b910` |
| `copia_ipe_2021` | `b5ad4dcc2c0376027a23ed372469feaea11bf0dfd7ac75e2bbe99fd6b8f78ee7` |
| `copia_ipe_2022` | `44e4a5bf88efa6696b9150f4b7fde3693cbf7ec79d511b65a62c0135ac674c5d` |
| `copia_ipe_2023` | `ef1093983df55399b8ec02255eaa822d941ea797f881d00b8f61f23fb63fb1b0` |
| `copia_ipe_2024` | `65878657e487ba86b717e93f112a11cf08faf0356ae245ef6e0e72b0fbac80e2` |

## Ambiente

- Python `3.13`
- `requirements-lock.txt`: `86cae631e337d1bf1e9388acbc87e93db22098ccb267e58c489938a29e39b148`

## O que o resultado não pode dizer

- O problema no documento não prova irregularidade: um atraso ou uma entrega de novo tem muitos motivos. Ele mede aperto e desorganização, e não um número corrigido. Um alerta não é acusação.
- Uma aquisição, uma captação ou uma venda grande perto do fim do exercício também aparece como virada.
- Quem arruma os quatro fechamentos do ano do mesmo jeito não aparece.
- Quem não tem os seis trimestres, como as companhias que acabaram de abrir o capital, nunca fica em alerta das candidatas.
- São 152 acontecimentos em 2012 a 2016 e 128 em 2018 a 2022. Só na condição (1), a medida veria 8 vezes em 10 um sinal que multiplica a chance por 2,0 ou mais. Não vencer não prova que a candidata não funciona.
- O motivo é o que a companhia escreveu no campo do site da CVM, e ninguém conferiu se é verdade. Quem não disse o motivo, ou só citou um ofício, continua contando.
- Escolher a melhor de três favorece quem teve sorte nos exercícios da escolha. Por isso a precisão da escolha não é evidência; só a da medida única conta.
- Os exercícios de 2018 a 2022 já foram usados com outros desfechos: os casos do estudo 1 e a republicação anual. A confirmação só pode vir de exercícios novos.
- Companhias abertas brasileiras não financeiras; não vale automaticamente para os EUA.
