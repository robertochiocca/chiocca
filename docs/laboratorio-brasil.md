# Laboratório do Brasil: a fila

> **exploratório, não registrado.** A fila do laboratório do Brasil, separada da fila do [laboratório dos EUA](laboratorio-eua.md); a regra de um experimento por vez vale para as duas juntas. Criada em 14/12/2026.

## Regras

- O que o laboratório produz é exploratório e não registrado: não muda o estudo 1, o estudo 2, o produto nem nenhum arquivo registrado.
- Dados: exercícios brasileiros até 2023 e versões entregues até 31/12/2024, sempre pelos leitores versionados, também nas explorações (achado BR-17 do [registro de achados](auditoria/registro-de-achados.md)). Nenhum dado reservado é lido.
- Nenhuma célula com menos de 5 companhias, e nenhuma lista nem ordem de companhias por alerta.
- Cada experimento tem uma ficha, em `docs/laboratorio/brasil/` (PT) e `docs/en/lab/brazil/` (EN), gerada de um JSON por `python -m chiocca.laboratorio.ficha_br --documentos`. Nada roda antes da aprovação de Roberto.

## Na fila

- **BR-EXP-001 · Injeção sintética de manipulação conhecida no Brasil** ([ficha v1](laboratorio/brasil/BR-EXP-001-v1.md)): escrita em 14/12/2026; a aprovação, os ajustes e a emenda de 15/12/2026 (as cinco entradas trocadas pelas cópias de 23/11/2026, já guardadas no branch `dados-brutos`) ficam registrados na própria ficha. Rodou em 20/12/2026, na terceira execução, depois da emenda 3: o [resultado](laboratorio/brasil/resultados/BR-EXP-001-v1.md) e o [relatório curto](laboratorio/brasil/relatorios/BR-EXP-001-v1.md); a decisão sobre ele é de Roberto.

## Parado, sem ficha

### Receita contra número de empregados

- **A ideia:** comparar o crescimento da receita com o de uma medida não financeira, o número de empregados (Brazel, Jones e Zimbelman, 2009, Journal of Accounting Research, 47(5)).
- **Decisão de Roberto de 14/12/2026:** o sinal fica parado, sem ficha, pelo que a [verificação dos dados da CVM](funcionarios-nos-dados-da-cvm.md) achou:
  - o número só existe desde o exercício de 2022;
  - pela regra dos dados, só 65 companhias têm o número em dois exercícios seguidos;
  - a data da contagem não é conhecida.
- **Quando volta a ser considerado:** só quando a regra dos dados permitir pelo menos três exercícios seguidos com o número e a data da contagem tiver sido conferida nos próprios formulários.
