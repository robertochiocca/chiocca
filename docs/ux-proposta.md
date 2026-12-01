# Proposta de UX/UI (rascunho para a revisão de Roberto)

> Só documento, em PT, e protótipos de rascunho fora do gh-pages ([`rascunhos/ux/`](../rascunhos/ux/)), pedido de Roberto de 30/11/2026. O site publicado não muda, nada é publicado e nenhuma dependência entra antes da aprovação. As capturas do site atual são do build publicado (`web/out`, o mesmo do gh-pages), refeitas com `node rascunhos/ux/capturar.mjs`; as dos protótipos, com `node rascunhos/ux/capturar_prototipos.mjs`.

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
- **Identidade visual consistente com o nome Chiocca:** uma marca simples ao lado do nome (no protótipo, uma forma oval, que pode lembrar a chioccia, a galinha que choca, em italiano: cuidar e observar). A escolha da marca é de Roberto; as cores continuam as de hoje, com o âmbar só no selo de alerta.
- **Resultados honestos em português claro,** inclusive quando o motor não supera a regra boba.

## d) Regras que não mudam

- Alerta, não acusação; nenhum texto exibido diz "fraude".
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
| 5 | **Mapa do dinheiro,** depois do desenho do rastro ([`rastro-do-dinheiro.md`](rastro-do-dinheiro.md), seção 8): seção descritiva da investigação no Brasil, até o exercício de 2023, sem alerta e sem ranking, com "diferença não explicada pelos dados públicos" | alto para quem investiga | alto: dados novos, classificador da DFC e testes | esboço sem dados no fim de [`investigacao.html`](../rascunhos/ux/prototipos/investigacao.html) |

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
