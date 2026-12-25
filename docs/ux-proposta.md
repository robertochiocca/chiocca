# Proposta de UX/UI (rascunho para a revisão de Roberto)

> Só documento, em PT e EN ([`docs/en/ux-proposal.md`](en/ux-proposal.md), desde 07/12/2026), e protótipos de rascunho fora do gh-pages ([`rascunhos/ux/`](../rascunhos/ux/)), pedido de Roberto de 30/11/2026. Nada daqui é publicado e nenhuma dependência entra antes da aprovação. As capturas do site atual são do build publicado (`web/out`, o mesmo do gh-pages), refeitas com `node rascunhos/ux/capturar.mjs`; as dos protótipos, com `node rascunhos/ux/capturar_prototipos.mjs`. As mudanças 1, 2 e 4 já estão no site.

## a) Diagnóstico

Primeira tela de cada página, em PT, tema claro:

| Página | Celular (390 px) | Tablet (820 px) | Computador (1280 px) |
| --- | --- | --- | --- |
| Início | [captura](../rascunhos/ux/atual/inicio_celular.png) | [captura](../rascunhos/ux/atual/inicio_tablet.png) | [captura](../rascunhos/ux/atual/inicio_computador.png) |
| Empresa | [captura](../rascunhos/ux/atual/empresa_celular.png) | [captura](../rascunhos/ux/atual/empresa_tablet.png) | [captura](../rascunhos/ux/atual/empresa_computador.png) |
| Investigação | [captura](../rascunhos/ux/atual/investigacao_celular.png) | [captura](../rascunhos/ux/atual/investigacao_tablet.png) | [captura](../rascunhos/ux/atual/investigacao_computador.png) |
| Como o motor foi testado | [captura](../rascunhos/ux/atual/como-testado_celular.png) | [captura](../rascunhos/ux/atual/como-testado_tablet.png) | [captura](../rascunhos/ux/atual/como-testado_computador.png) |

![Investigação no celular, hoje](../rascunhos/ux/atual/investigacao_celular.png)

Os cinco pontos em que uma pessoa leiga se perde:

1. **A primeira tela não responde à pergunta principal.** Na investigação, no celular, a primeira tela inteira é metadado: os nomes antigos, as datas, os botões de PDF e da CVM, "6 contas com diferença destacada no comparativo da DFP 2022" e "versão 1 · dados abertos · consolidado". Se a companhia está em alerta, e o que isso quer dizer, só aparece depois de rolar. No computador, o resumo começa no pé da tela. Antes disso, dois avisos em sequência (o fixo e o da demonstração) ocupam cerca de um quinto da tela do celular em toda página.
2. **Jargão sem explicação:** DFP, comparativo, consolidado, dados abertos, M-score, DPO, CDI, Z'', "F = 5/9", percentil, "período afetado do caso", "depois da revelação", "Disparou" e "Abaixo do corte". Nada disso tem definição onde aparece.
3. **Excesso de números, todos com o mesmo peso.** O resumo tem quatro cartões iguais: o alerta, dois indicadores que são "só contexto" e o caso do gabarito. A diferença entre o que gera alerta e o que não gera está num rótulo pequeno.
4. **Falta explicar o alerta onde ele aparece.** A página inicial diz, num parágrafo, que "um alerta diz onde olhar, não que houve manipulação"; ao lado do selo "Em alerta", sob o título "Possível manipulação", não há o que ele quer dizer nem o que não quer dizer.
5. **O pesquisador não chega ao método em dois cliques, e o resultado honesto fica escondido.** "Como o motor foi testado" abre com o caminho de um arquivo JSON; o resultado (o motor acertou 7 de 13 casos, a regra simples, 6, sem superar o acaso) fica no meio da página; o "como reproduzir" não tem link no site.

## b) Dois públicos e duas jornadas

| | Pessoa interessada (investidor, jornalista, estudante) | Pesquisador |
| --- | --- | --- |
| Objetivo | entender o que um alerta quer dizer em 30 segundos | chegar ao método, aos pré-registros, aos resultados e à reprodução em 2 cliques |
| Hoje | início, busca, empresa, data, investigação e rolar até o resumo, com o jargão do ponto 2 | "Como o motor foi testado" e links para o GitHub; a reprodução não tem link no site |
| Proposta | início com um exemplo em um clique; na investigação, o "Resumo em 30 segundos" no topo | "Método" no menu: uma página com o resultado em português claro e seis destinos a um clique |

## c) Princípios

- **Linguagem simples primeiro, o detalhe técnico em camadas ("ver detalhes"):** a frase de cima diz o que aconteceu; as contas, as fontes e as fórmulas ficam abertas a um toque.
- **Um resumo visual por empresa-ano:** o selo, uma frase e "o que quer dizer / o que não quer dizer", antes de qualquer número de contexto.
- **Glossário no próprio texto:** cada termo técnico com uma definição curta ao tocar, do glossário já versionado (`glossario_pt_en.yaml`), em PT e EN.
- **Hierarquia visual clara:** o que gera alerta primeiro e maior; o contexto depois e menor; os documentos por último.
- **Pensado primeiro para celular e tablet:** a primeira tela do celular responde à pergunta principal.
- **PT e EN,** com os mesmos números.
- **Contraste e tamanho de letra acessíveis:** contraste de pelo menos 4,5:1 e letra base de 18 px no celular, com o teste de acessibilidade (axe) que o teste de tela já roda.
- **Identidade visual consistente com o nome Chiocca:** uma marca simples ao lado do nome (no protótipo, uma forma oval, que pode lembrar a chioccia, a galinha que choca, em italiano: cuidar e observar). A escolha da marca é de Roberto; as cores continuam as de hoje, com o âmbar só no selo de alerta. Substituída pela mudança 10 (decisão de Roberto de 07/12/2026): preto, branco e cinzas, e a marca oval fica, em preto e branco.
- **Resultados honestos em português claro,** inclusive quando o motor não supera a regra boba.

## d) Regras que não mudam

- Alerta, não acusação; nenhum texto exibido diz "fraude". Mudou pela decisão de Roberto de 25/12/2026: a palavra pode aparecer no site só como tema do projeto, em frases listadas uma a uma, e continua fora das saídas do produto ([contratos](contratos.md), seção 0).
- Nenhum ranking nem lista de companhias por alerta.
- O aviso de sempre, em toda página.
- Nenhuma recomendação de investimento.
- A frente dos EUA fora do site.
- Os dados dentro do lacre: exercícios até 2023 e data de referência até 31/12/2024.

## e) Proposta: cinco mudanças, por impacto e custo

| | Mudança | Impacto | Custo | Protótipo |
| --- | --- | --- | --- | --- |
| 1 | **Página inicial com a busca e "o que é um alerta" em três passos na primeira tela;** um aviso compacto numa linha só (o fixo e o da demonstração juntos); um exemplo em um clique | alto | baixo | [`inicio.html`](../rascunhos/ux/prototipos/inicio.html) |
| 2 | **"Resumo em 30 segundos" no topo da investigação:** o selo, uma frase simples, "o que quer dizer / o que não quer dizer" e o caso público; o contexto separado e menor; o resto em "ver detalhes" | alto | baixo a médio: textos e layout, com os dados que o JSON da investigação já traz e um teste de tela novo | [`investigacao.html`](../rascunhos/ux/prototipos/investigacao.html) |
| 3 | **Glossário no texto,** do `glossario_pt_en.yaml` | médio | médio | dentro de [`investigacao.html`](../rascunhos/ux/prototipos/investigacao.html) |
| 4 | **Página "Método" para pesquisadores,** com o resultado honesto no topo (7 de 13 contra 6, sem superar o acaso; 59,8% dos alertas vindos do juro implícito) e seis destinos a um clique; "Como o motor foi testado" sem caminho de arquivo na primeira linha | médio | baixo | [`pesquisadores.html`](../rascunhos/ux/prototipos/pesquisadores.html) |
| 5 | **Mapa do dinheiro,** depois do desenho do rastro ([`rastro-do-dinheiro.md`](rastro-do-dinheiro.md), seção 8): seção descritiva da investigação no Brasil, até o exercício de 2023, sem alerta e sem ranking, com "diferença não explicada pelos dados públicos"; detalhado como mudança 5 na seção g | alto para quem investiga | alto: dados novos, classificador da DFC e testes | esboço sem dados no fim de [`investigacao.html`](../rascunhos/ux/prototipos/investigacao.html) |

Os protótipos são HTML e CSS simples, só em PT nesta fase, com os números do exemplo versionado da Americanas (exercício 2021, em 31/12/2024) e da ficha do motor. Primeira tela de cada um:

| Protótipo | Celular | Computador |
| --- | --- | --- |
| Início | [captura](../rascunhos/ux/prototipos/capturas/inicio_celular.png) | [captura](../rascunhos/ux/prototipos/capturas/inicio_computador.png) |
| Investigação | [captura](../rascunhos/ux/prototipos/capturas/investigacao_celular.png) | [captura](../rascunhos/ux/prototipos/capturas/investigacao_computador.png) |
| Método | [captura](../rascunhos/ux/prototipos/capturas/pesquisadores_celular.png) | [captura](../rascunhos/ux/prototipos/capturas/pesquisadores_computador.png) |

![Protótipo da investigação no celular](../rascunhos/ux/prototipos/capturas/investigacao_celular.png)

Na implementação, cada mudança entra no site atual (Next.js, sem dependência nova), com os textos em `web/lib/textos.ts` (PT e EN), o teste de regras (nenhum texto com "fraude", nenhuma lista por alerta) e o teste de tela com axe.

## f) Como saber se melhorou

Um teste simples, com 2 ou 3 pessoas (Roberto incluído), cada uma no site atual e no protótipo, alternando a ordem:

| Tarefa | Acerto | Meta |
| --- | --- | --- |
| 1. A Americanas estava em alerta no exercício de 2021, olhando em 31/12/2024? O que isso quer dizer, e o que não quer dizer? | diz "em alerta" e "onde olhar, não prova" | até 30 segundos |
| 2. Ache o pré-registro do estudo 1 e diga quantos casos o motor acertou e quantos a regra simples acertou | 7 e 6 | até 2 cliques |
| 3. O que quer dizer "só contexto" e "percentil 46 no setor"? | explica com as próprias palavras | compreensão de 4 ou 5, numa escala de 1 a 5 |

Para cada pessoa e tarefa, anotar o tempo, os cliques, o acerto, a compreensão (de 1 a 5) e uma frase dela. Regra para adotar uma mudança: pelo menos duas das três pessoas fazem a tarefa mais rápido ou entendem melhor, e ninguém lê o alerta como acusação.

## g) Segunda rodada: mudanças 5 a 9, só proposta, e a identidade visual (mudança 10)

> Pedido de Roberto de 07/12/2026. As mudanças 5 a 9 são só proposta, sem código, e já descritas na identidade visual da mudança 10; nenhuma é implementada antes da aprovação de Roberto. A referência visual é um esboço de Claude fora do repositório e não precisa ser reproduzida. Valem as regras da seção d.

### Mudança 5. O mapa do dinheiro em faixas

- **O desenho:** três colunas por empresa-ano. À esquerda, as fontes: o caixa das operações, a dívida nova, a emissão de ações e a venda de ativos. No meio, o caixa do ano. À direita, os usos: o investimento, o pagamento de dívida, os dividendos e o JCP, as aquisições e o aumento de caixa. A largura de cada faixa é proporcional ao valor, em preto e cinzas, com a hachura para separar fontes de usos.
- **Uma minibarra por linha:** os 5 últimos exercícios daquela linha, em cinza, para ver a tendência sem outro gráfico.
- **"Gráfico | Tabela":** uma alternância que troca o desenho por uma tabela com os mesmos valores, em reais e como fração do total, na ordem em que o leitor de tela lê.
- **Quatro números em destaque, acima do desenho:** o gerado nas operações; o captado de terceiros (dívida nova e emissão de ações); o devolvido aos acionistas (dividendos, JCP e recompra); e a variação do caixa, conferida com o balanço. Se a conferência não fechar, a diferença aparece como "diferença não explicada pelos dados públicos".
- **A fonte de cada número:** a DFP, a data de entrega e o SHA-256 do arquivo, como nos PDFs de hoje.
- **Uma faixa fixa no topo da seção:** "descritivo, não é alerta nem acusação".
- **Os dados:** a DFC, o R1 do rastro do dinheiro ([`rastro-do-dinheiro.md`](rastro-do-dinheiro.md), seção 8), só nos exercícios até 2023, dentro do lacre. Não há ranking nem comparação com outra companhia. A linha que o classificador da DFC não souber classificar fica em "outros", visível, e nunca é escondida.
- **No Portão A:** é a condição do Portão A.

### Mudança 6. A linha do tempo da investigação

- **Os eventos, cada um na data em que ficou público:** as entregas, os alertas do motor, as republicações, a troca de auditor, os fatos relevantes e os processos da CVM.
- **A data de referência:** uma linha vertical na data da tela separa "como era em <data>" de "depois". A área de "depois" fica hachurada, em cinza claro: nada dela entrou no alerta daquela data, e a tela mostra isso.
- **Atalhos:** 1A, 3A, 5A e Tudo.
- **Eventos numerados:** cada evento tem um número, e a legenda numerada embaixo traz a data, o tipo, o documento e o link para a fonte. Assim, nada depende de passar o mouse.
- **O tipo de evento:** se distingue pela forma (círculo, quadrado, losango, triângulo) e pelo preenchimento (cheio ou vazado), não pela cor.
- **"Ver como tabela":** a mesma lista.
- **Os dados:** os que a investigação já traz (entregas, fatos relevantes e comunicados). As republicações, a troca de auditor e os processos da CVM só entram se estiverem nos dados versionados; o que faltar fica de fora, com a nota "sem dado público versionado".

### Mudança 7. O histograma dos pares atrás da régua do "Resumo em 30 segundos"

- **O histograma:** atrás da régua do percentil, um histograma em cinza claro das companhias do mesmo setor e exercício. A companhia é marcada por uma linha preta, com o valor dela escrito.
- **Sem nomes:** nenhum nome de par, nenhuma lista e nenhuma ordem; só as contagens por faixa, como no histograma de hoje.
- **O mínimo de companhias:** o histograma só aparece com pelo menos 5 companhias no setor e exercício. Abaixo disso, a régua fica como está, com a frase "menos de 5 companhias no setor neste exercício: sem histograma".
- **"Ver como tabela":** as faixas e as contagens.

### Mudança 8. "Ver como tabela" em todo gráfico

- **O botão:** cada gráfico ganha um botão "Ver como tabela" que troca o desenho por uma tabela com os mesmos números, com cabeçalhos para o leitor de tela.
- **Os gráficos de hoje:** o histograma do setor, a linha do tempo da própria companhia e a régua do percentil. Pela regra de acessibilidade da mudança 10, já têm o botão na prévia.
- **Os gráficos novos:** os das mudanças 5, 6 e 7 já nascem com ele.

### Mudança 9. O link permanente da visão e o PDF

- **"Link desta visão":** copia o endereço com a companhia, o exercício, a data de referência e a versão do motor (por exemplo, `?empresa=<código CVM>&exercicio=<ano>&data=<data>&motor=<versão>`). Quem recebe o link vê a mesma tela, e não a de hoje. Se a versão do motor do link não for a atual, a tela avisa.
- **"Baixar PDF":** o PDF da mesma visão, o que o motor já gera; os PDFs não mudam.

### Fora da proposta, pela regra

- Nomes de pessoas.
- O grafo societário (a camada 6, só com ficha própria).
- Uma tela de caso com status, prioridade ou "nível de fraude".
- Um escore único de risco.
- Listas de companhias por alerta.

### Mudança 10. A identidade visual (decisão de Roberto de 07/12/2026)

- **Cores:** preto #0A0A0A, branco #FFFFFF e cinzas neutros: #F5F5F5 no fundo, #D9D9D9 nas bordas e #595959 no texto secundário. Nenhum azul e nenhuma cor de destaque. O selo "Em alerta" fica em preto, com o texto em branco; "Sem alerta", em branco com borda cinza; "Só contexto", em cinza claro. O estado está sempre escrito.
- **Tipografia:** títulos em Source Serif 4 e texto em Inter, com números tabulares; as duas fontes têm licença aberta (OFL).
- **Layout:** uma faixa superior preta com a navegação. Cartões brancos com borda cinza fina. Botões retangulares, pretos ou com contorno preto. Sem gradientes, sem sombras decorativas e sem emoji. A marca oval fica, em preto e branco.
- **Gráficos:** em preto e cinzas. As diferenças aparecem pela luminosidade ou pela hachura, nunca só pelo tom.
- **Acessibilidade:** contraste de pelo menos 4,5:1, foco visível, áreas de toque de pelo menos 44 px e "ver como tabela" em todo gráfico.
- **Alcance:** todas as páginas de `web/`, em PT e EN: início, investigação, empresa, "como o motor foi testado", método, 404 e "não encontrada".
- **Os PDFs não mudam:** o gerador está nos registros de congelamento.
- **As fontes (decisão de Roberto de 07/12/2026: embutir):** as duas vêm embutidas no site, dos arquivos versionados em [`web/fontes/`](../web/fontes/ORIGEM.md), baixados uma vez do repositório oficial do Google Fonts (`google/fonts`), com as licenças OFL, a origem (URL e commit) e o SHA-256 de cada arquivo: só os pesos usados (Inter 400, 600 e 700; Source Serif 4 600 e 700) e o subconjunto latino com os acentos do português, cerca de 108 KiB no total. Sem dependência nova, sem download de fonte no build e sem servidor externo; a política de conteúdo continua aceitando só fontes do próprio site, com `font-display: swap` e Georgia e as fontes do sistema como alternativa. O Source Serif 4 declara o nome reservado "Source" na licença, e o subconjunto é uma versão modificada pela OFL: por isso, os arquivos derivados dele se chamam Chiocca Serif, por dentro e no CSS, com o mesmo desenho. Por enquanto, só na prévia.
- **Onde está:** só na prévia (https://robertochiocca.github.io/chiocca/previa/), fora dos buscadores; a republicação oficial só quando Roberto pedir.

### A ordem

1. A identidade visual na prévia (mudança 10).
2. O teste das três tarefas da seção f, com 2 pessoas, na prévia.
3. A mudança 5, condição do Portão A.
4. As mudanças 6 e 7.

A mudança 8 já vale para os gráficos de hoje, na prévia. As mudanças 5 a 9 só são implementadas com a aprovação de Roberto.

**Registro de 07/12/2026:**

- **O teste das três tarefas:** Roberto fez o teste das 3 tarefas da seção f na prévia e aprovou seguir, em 07/12/2026.
- **A identidade visual (mudança 10):** aprovada. A publicação no site oficial vai com o próximo PR, quando Roberto pedir; até lá, só a prévia, com o ensaio da republicação (a lista das diferenças para o site oficial, conferida, sem publicar).
- **A mudança 5:** para a prévia, nesta ordem: (a) conferir se a DFC já está nos dados publicados; (b) as regras da classificação, PT e EN, antes do código; (c) o teste com exemplos feitos à mão; (d) a cobertura por exercício; (e) a tela. Só exercícios até 2023, dentro do lacre.
- **O passo (a) da mudança 5 (08/12/2026):** os dados publicados da demonstração trazem só as linhas da DFC que o motor usa como evidência (o caixa das operações e poucas linhas abaixo dele), não a DFC inteira. Para o resto seria preciso ler a base brasileira; por isso, os passos (b) a (e) esperam a decisão de Roberto.
- **Os dados da mudança 5 (decisão de Roberto de 08/12/2026):** a diferença só no nome da companhia, achada na conferência entre a cópia de 23/11/2026 e a de 08/12/2026, não impede. Os arquivos de 2022 e 2023 e o cadastro, baixados em 08/12/2026, entram pelo armazém, com o lacre e com o manifesto próprio ([`data/mudanca5_manifesto.csv`](../data/mudanca5_manifesto.csv)). O passo (b): [as regras do mapa do dinheiro](mapa-do-dinheiro-regras.md), PT e EN, antes do código.
- **Os passos (c) a (e) da mudança 5 (09/12/2026):** os exemplos feitos à mão estão nos testes; a cobertura agregada está em [`mapa-do-dinheiro-cobertura.md`](mapa-do-dinheiro-cobertura.md); a tela aparece só no build da prévia e lê um JSON por companhia, gerado do armazém e fora do git. A prévia com a tela foi montada num caminho separado (`/chiocca/previa-mapa/`) e publicada ali em 09/12/2026, com a aprovação de Roberto; no mesmo dia, foi republicada com as emendas de Roberto às regras (as aplicações financeiras pelo líquido, o sentido esperado de cada classe, "outras entradas" e "outras saídas" e a conferência com o balanço em palavras, com a diferença em reais) e, de novo, com o plural `aquisicoes de controlad` na regra 2. O site oficial não muda.
- **A aprovação da mudança 5 (09/12/2026):** Roberto aprovou a mudança 5 (mapa do dinheiro) na prévia, em 09/12/2026. A seção do mapa passa ao build normal do site, na página da investigação, em PT e EN; na página da empresa, cada exercício com mapa ganha o link para essa seção. As regras, os dados e o texto aprovados não mudam: dos textos sai só a menção à prévia, no subtítulo e na frase de quando não há mapa. Os JSON do mapa entram no site pelo mesmo caminho dos outros dados publicados, na montagem do gh-pages, com o manifesto de SHA-256 (`python -m chiocca.v2.mapa_do_dinheiro site`). A publicação no site oficial espera o PR de Roberto.
- **As mudanças 6 a 9:** esperam.
