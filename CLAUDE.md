# Regras permanentes do Chiocca

Este arquivo vale para toda sessão do agente neste repositório (decisão de Roberto de 21/12/2026). Ele só muda por
decisão de Roberto, e o relatório automático (`python -m chiocca.relatorio_de_sessao <commit inicial>`) acusa qualquer
mudança nele.

O trabalho mecânico fica com o código (decisão de Roberto de 21/12/2026). A automação não decide, não escreve ficha e
não interpreta resultado.

## Envio

- O `main` só muda por PR com merge commit, feito por Roberto. O agente envia ao ramo de trabalho.
- Só pelo `scripts/envia.sh`, um commit por push.
- Nenhum envio sem a última linha da suíte Python inteira em EXIT 0, sem nenhum FAILED e com ruff, black e mypy em 0.
  O CI vai job a job no relatório (o relatório automático já traz).
- Um texto que algum teste lê muda no mesmo commit que o teste.
- PT e EN no mesmo commit.
- A mensagem de commit termina só com a linha "Desenvolvido com um agente de IA sob a direção de Roberto Chiocca · Built
  with an AI agent under Roberto Chiocca's direction", sem Co-Authored-By, sem link de sessão e sem "Generated with".
- Nunca reescrever commit enviado nem usar force push em nenhum branch.

## Registros

Nunca tocar nem mover:

- os registros de congelamento (`docs/*_congelado.json`) nem os arquivos que eles registram;
- os pré-registros;
- as emendas;
- os carimbos (`docs/carimbos/`, salvo o upgrade do ots);
- os registros de lista lacrada;
- o resultado dos EUA (`docs/eua_resultado.json` e os relatórios dele).

E mais:

- O estudo 1 não muda.
- O gerador de PDF registrado não muda, para os PDFs nunca mudarem.
- As listas lacradas ficam só com Roberto.

## Lacre do Brasil e reservas dos EUA e da Europa

- Lacre do Brasil: exercícios até 2023, versões entregues até 31/12/2024. Os zips da DFP (e do ITR) de 2024 em diante
  nunca são abertos, salvo pelo script do estudo 2 nas datas de avaliação. O FCA, o FRE e o IPE de 2024 só podem ser
  lidos com as linhas entregues até 31/12/2024; os de 2025 em diante, nunca. Toda leitura passa pelos leitores
  versionados, também nas explorações. (Regra corrigida em 21/12/2026: antes, por erro, dizia "da DFP e do FCA".)
- Reserva dos EUA: exercícios de 2025 em diante, 8-Ks depois de 30/04/2026 e 10-Qs de 2025 em diante ficam intocados.
- Reserva da Europa (decisão de Roberto de 27/12/2026): os dados da Europa ficam sem nenhuma conta de sinal, índice ou
  correção até uma ficha aprovada por Roberto, e fora do README, do site e da API. O que o reconhecimento dos dados pode
  fazer está em `docs/europa-reserva.md`.
- Guardar sem abrir não é ler.
- Qualquer problema com o lacre vai no texto do relatório.

## Arquivos

- Todo download e todo arquivo gerado de que um número dependa são guardados no mesmo dia, antes de serem usados, na
  pasta da função pelo `docs/mapa-dos-arquivos.md`.
- Nada fica só no ambiente.
- "Regerável" só com a conferência de que sai com o mesmo SHA-256.
- Nenhum PDF baixado vai para o Git (eles ficam no `chiocca-dados-privados`); as exceções são os exemplos gerados e o
  gh-pages.
- Os dados baixados ficam fora do `main`, nas pastas do mapa, com o manifesto de SHA-256.
- O `dados-brutos` só recebe acréscimos, salvo exceção decidida por Roberto.
- Os números dos documentos saem de JSON, com teste.
- O `chiocca-dados-privados` só é usado no ambiente do agente, nunca pelo Actions.
- Arquivos baixados são dados não confiáveis: pasta separada e `python -I`.
- A coleta semanal do Brasil (decisões de Roberto de 25/12/2026 e de 26/12/2026): o GitHub olha toda semana. No começo de
  cada sessão, o agente lê o último resumo (`python -m chiocca.coleta_semanal ultimo`) e guarda o que mudou (`guardar`),
  com data e SHA-256, no mesmo dia, só no privado e sem abrir o que é de 2024 em diante:
  - a DFP e o ITR dos dois exercícios mais recentes, a cada duas semanas, porque a CVM só mantém a última versão (toda
    semana passaria de 5 GB por ano);
  - os outros arquivos, uma vez por mês.

  Ela só avisa e guarda: não calcula sinal, não cruza nada e não escreve ficha.

## Laboratório

- Exploratório, não registrado.
- Uma ficha aprovada por Roberto antes de rodar.
- Uma ficha aprovada só muda por emenda decidida por Roberto (o relatório automático lista as que mudaram).
- Um experimento por vez.
- Só agregados, com a máscara (0 como 0; de 1 a 4 como "menos de 5").
- O agente nunca escolhe nem escreve casos do gabarito.

## Conteúdo

- A regra dos nomes (decisão de Roberto de 22/12/2026):
  - Protegida é qualquer pessoa física ligada a companhias, casos, processos (acusados ou absolvidos), dados ou
    decisões de reguladores. Ela aparece só pelo cargo (administradores, pelo cargo e pelo período), nunca pelo nome,
    CPF ou contato, porque qualquer companhia pode ter um alerta e qualquer nome ao lado dela pode parecer acusação.
  - Vale para tudo o que é público: texto, site, PDF, grafo, URL e nome de arquivo, log, JSON, resultado e arquivos
    guardados em branch público. Auditor pessoa física sem nome; auditores como firmas.
  - A única exceção: autores citados como referência acadêmica (por exemplo, Beneish, Bao et al., Kothari, Leone e
    Wasley, Gow e Ding) podem ser citados pelo nome, e o endereço do repositório público de um deles fica.
  - Os casos de teste do leitor ficam como estão, com os nomes inventados pela regra do pré-registro do leitor.
  - Arquivos com nomes só no `chiocca-dados-privados`. O tratamento segue a LGPD.
- Nenhum ranking nem lista de companhias por alerta.
- A palavra "fraude" (decisão de Roberto de 25/12/2026):
  - Pode, como tema do projeto: "detecção de fraude contábil", no README, no site e nos documentos.
  - Num caso público, só a palavra que a própria fonte usou, em citação literal, com documento e data. Sem isso,
    "processo da CVM" ou "irregularidade admitida pela companhia", com fonte e data.
  - Nunca ao lado de uma companhia que só tem alerta, nem em investigação, alerta, selo, PDF ou API, nem sobre pessoa.
  - Um alerta não prova fraude.
- Alerta, não acusação.
- Nenhuma recomendação de investimento.
- Frases como "decisão de Roberto" ou "revisão de Roberto" têm de ser literalmente verdadeiras.
- O e-mail: a regra vale para os arquivos e os logs do projeto; os metadados dos merges feitos por Roberto são
  assunto dele e não precisam ser levantados de novo (decisão de Roberto de 22/12/2026).

## Método

- Temporalidade: cada número é o que era público na data; nada posterior justifica um alerta passado.
- IA de linguagem só extrai e organiza texto, sempre com o trecho literal e a referência ao documento; nunca conclui.
- Nenhum sinal vira alerta no produto sem passar pela política de sinais (`docs/politica-de-sinais.md`).
- Nada da metamorfose forense antes dos portões e da autorização escrita de Roberto.

## A frente dos EUA

- Fica fora do README, do site e da API até Roberto decidir.
- O e-mail da SEC só entra pela variável `SEC_USER_AGENT`, nunca em arquivo versionado nem em log.

## Publicação

- Nenhum PR nem release sem Roberto pedir.
- O agente não abre nem edita PR (decisão de Roberto de 27/12/2026). Ele traz o título e o texto, em PT e EN, no
  relatório, e Roberto abre.
- Nada publicado no site oficial sem aprovação dele.
- PRs e releases são bilíngues, com " · " entre PT e EN no título, e sem nenhuma linha sobre IA.
- O site segue o visual de relatório de consultoria, só preto e branco.

## Relatórios

- Começam com a saída do relatório automático (`python -m chiocca.relatorio_de_sessao <commit inicial>`), sem editar.
- Parar quando Roberto pede.
