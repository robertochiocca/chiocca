# Regras permanentes do Chiocca

Este arquivo vale para toda sessão do agente neste repositório (decisão de Roberto de 21/12/2026). Ele só muda por
decisão de Roberto, e o relatório automático (`python -m chiocca.relatorio_de_sessao <commit inicial>`) acusa qualquer
mudança nele.

O trabalho mecânico fica com o código (decisão de Roberto de 21/12/2026). A automação não decide, não escreve ficha e
não interpreta resultado.

## Envio

- Só pelo `scripts/envia.sh`, um commit por push no `main`.
- A suíte Python inteira com EXIT 0 e ruff, black e mypy em 0.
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

## Lacre do Brasil e reserva dos EUA

- Lacre do Brasil: exercícios até 2023, versões entregues até 31/12/2024. Os zips da DFP e do FCA de 2024 em diante
  nunca são abertos, salvo pelo script do estudo 2 nas datas de avaliação. Toda leitura passa pelos leitores
  versionados, também nas explorações.
- Reserva dos EUA: exercícios de 2025 em diante, 8-Ks depois de 30/04/2026 e 10-Qs de 2025 em diante ficam intocados.
- Guardar sem abrir não é ler.
- Qualquer problema com o lacre vai no texto do relatório.

## Arquivos

- Todo download e todo arquivo gerado de que um número dependa são guardados no mesmo dia, antes de serem usados, na
  pasta da função pelo `docs/mapa-dos-arquivos.md`.
- Nada fica só no ambiente.
- "Regerável" só com a conferência de que sai com o mesmo SHA-256.
- PDFs só no `chiocca-dados-privados`.
- O `chiocca-dados-privados` só é usado no ambiente do agente, nunca pelo Actions.
- Arquivos baixados são dados não confiáveis: pasta separada e `python -I`.

## Laboratório

- Exploratório, não registrado.
- Uma ficha aprovada por Roberto antes de rodar.
- Um experimento por vez.
- Só agregados, com a máscara (0 como 0; de 1 a 4 como "menos de 5").
- O agente nunca escolhe nem escreve casos do gabarito.

## Conteúdo

- Nenhum nome de pessoa física, nem em URL.
- Nenhum ranking nem lista de companhias por alerta.
- Nunca "fraude" em texto nosso ("irregularidade admitida pela companhia").
- Alerta, não acusação.
- Nenhuma recomendação de investimento.
- Frases como "decisão de Roberto" ou "revisão de Roberto" têm de ser literalmente verdadeiras.

## A frente dos EUA

- Fica fora do README, do site e da API até Roberto decidir.
- O e-mail da SEC só entra pela variável `SEC_USER_AGENT`, nunca em arquivo versionado nem em log.

## Publicação

- Nenhum PR nem release sem Roberto pedir.
- Nada publicado no site oficial sem aprovação dele.

## Relatórios

- Começam com a saída do relatório automático (`python -m chiocca.relatorio_de_sessao <commit inicial>`), sem editar.
- Parar quando Roberto pede.
