# Ensaio do código da confirmação dos EUA

**Ensaio do código, não é resultado.**

O pipeline inteiro da confirmação (rascunho do pré-registro, seção 9.3) rodou nos exercícios de 2018 a 2022, no lugar dos de 2025 a 2029, com tudo deslocado 7 anos e só com os arquivos já baixados. Esses dados já foram vistos no laboratório e no resultado registrado: os números abaixo não são evidência e só conferem o código. As saídas inteiras de cada análise ficaram fora do Git; aqui, só os agregados da comparação, gerados de [`confirmacao_eua_ensaio.json`](confirmacao_eua_ensaio.json). Contagem de 1 a 4 empresa-anos aparece como "menos de 5", e o zero, como 0. Alerta, não acusação.

## Execução

- Commit do código: `577d24c`
- Commit da comparação e do diagnóstico: `577d24c`
- Regenerado sem nova execução em 08/12/2026, das saídas guardadas e do diagnóstico de `577d24c`, com a máscara nova (o zero como 0; decisão de Roberto de 08/12/2026); o código é o do commit que versiona este relatório, sobre `2225208`
- Data do ensaio: 08/12/2026
- Reamostragens e semente: 10.000; `20270430`
- Entradas (SHA-256):
  - `submissions.zip`: `ea44648ff0614a20e4cafb9d82b1db265a1e609f1c3b06f590e230d3e44db0cd`
  - `eua_dff.csv`: `dde81ce4ff14adbff6fa161e0059bdafad19f047810a83d407b3dec72629602f`
  - `US-EXP-005-v1_empresa_anos.csv`: `0d6d77a407eaebb0ed1f1e540e29c936c055a43f663d8a4c4e05cb05eb5a0ab1`
  - `confirmacao_eua_referencia_cobertura.json`: `2e9b901cda19867fd2ec1643b699f899519a70ecb6d5764ba4375f83a2876998`

## O calendário do ensaio

| Análise | Exercícios | Trimestres | 8-K até | Observadas | Chegou à decisão | Contas abaixo de metade |
| --- | --- | --- | --- | --- | --- | --- |
| `ensaio_leitura_2018` | 2018 | 2018q1–2019q2 | 30/04/2020 | 2.491 | — | 0 |
| `ensaio_leitura_2019` | 2019 | 2019q1–2020q2 | 30/04/2021 | 2.319 | — | 0 |
| `ensaio_leitura_2020` | 2020 | 2020q1–2021q2 | 30/04/2022 | 2.393 | — | 0 |
| `ensaio_leitura_2021` | 2021 | 2021q1–2022q2 | 30/04/2023 | 2.575 | — | 0 |
| `ensaio_leitura_2022` | 2022 | 2022q1–2023q2 | 30/04/2024 | 2.479 | — | 0 |
| `ensaio_intermediaria` | 2018–2020 | 2018q1–2021q2 | 30/04/2022 | 7.203 | sim | 0 |
| `ensaio_final` | 2018–2022 | 2018q1–2023q2 | 30/04/2024 | 12.257 | sim | 0 |

Planejadas: 13.003, a média das avaliadas pelo v1 de 2013 a 2017 vezes 5. Na intermediária, fração observada 0,554 (esperada 0,607), fronteira c1 = 2,389, guardada antes do desfecho; na final, t1′ = 0,588 e c2 = 1,668, também guardada antes do desfecho.

## A comparação (seção 9.3)

A tabela por empresa-ano do US-EXP-005 reproduz a DR do v1 dentro dos decis de 2011 a 2024 publicada no JSON dele: 1,45 p.p. publicada, 1,45 p.p. refeita da tabela.

### Por exercício: contagens contra o resultado registrado

Quando as duas contagens aparecem como "menos de 5", "sim" quer dizer que as duas vão de 1 a 4; a DR simples só é refeita das contagens quando nenhuma delas está mascarada.

| Exercício | Fonte | Empresa-anos | Sem versão | Financeiras | SPAC | Sem receita | Não financeiras | Avaliadas v1 | Em alerta | Positivas | Positivas em alerta |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2018 | Ensaio | 5.651 | 127 | 1.260 | 114 | 621 | 3.529 | 2.491 | 311 | 35 | 6 |
| 2018 | Registrado | 5.781 | 257 | 1.260 | 114 | 621 | 3.529 | 2.491 | 311 | 35 | 6 |
| 2018 | Bate | não | não | sim | sim | sim | sim | sim | sim | sim | sim |
| 2019 | Ensaio | 5.472 | 289 | 1.192 | 124 | 589 | 3.278 | 2.319 | 304 | 28 | 6 |
| 2019 | Registrado | 5.623 | 440 | 1.192 | 124 | 589 | 3.278 | 2.319 | 304 | 28 | 6 |
| 2019 | Bate | não | não | sim | sim | sim | sim | sim | sim | sim | sim |
| 2020 | Ensaio | 5.661 | 143 | 1.187 | 269 | 625 | 3.437 | 2.393 | 310 | 41 | 13 |
| 2020 | Registrado | 5.780 | 262 | 1.187 | 269 | 625 | 3.437 | 2.393 | 310 | 41 | 13 |
| 2020 | Bate | não | não | sim | sim | sim | sim | sim | sim | sim | sim |
| 2021 | Ensaio | 6.421 | 102 | 1.188 | 619 | 778 | 3.734 | 2.575 | 372 | 57 | 11 |
| 2021 | Registrado | 6.482 | 163 | 1.188 | 619 | 778 | 3.734 | 2.575 | 372 | 57 | 11 |
| 2021 | Bate | não | não | sim | sim | sim | sim | sim | sim | sim | sim |
| 2022 | Ensaio | 6.186 | 155 | 1.175 | 422 | 803 | 3.631 | 2.479 | 324 | 61 | 12 |
| 2022 | Registrado | 6.252 | 221 | 1.175 | 422 | 803 | 3.631 | 2.479 | 324 | 61 | 12 |
| 2022 | Bate | não | não | sim | sim | sim | sim | sim | sim | sim | sim |

### Por exercício: as DR

| Exercício | DR simples, ensaio | DR simples, registrado | Bate | DR nos decis, ensaio | DR nos decis, US-EXP-005 | Bate |
| --- | --- | --- | --- | --- | --- | --- |
| 2018 | 0,60 p.p. | 0,60 p.p. | sim | 0,10 p.p. | 0,10 p.p. | sim |
| 2019 | 0,88 p.p. | 0,88 p.p. | sim | 0,48 p.p. | 0,48 p.p. | sim |
| 2020 | 2,85 p.p. | 2,85 p.p. | sim | 2,84 p.p. | 2,84 p.p. | sim |
| 2021 | 0,87 p.p. | 0,87 p.p. | sim | 1,11 p.p. | 1,11 p.p. | sim |
| 2022 | 1,43 p.p. | 1,43 p.p. | sim | 1,50 p.p. | 1,50 p.p. | sim |

### A intermediária e a final, com os exercícios juntos

| Análise | Fonte | Avaliadas v1 | Em alerta | Positivas | Positivas em alerta | DR nos decis |
| --- | --- | --- | --- | --- | --- | --- |
| `ensaio_intermediaria` | Ensaio | 7.203 | 925 | 104 | 25 | 1,12 p.p. |
| `ensaio_intermediaria` | Registrado | 7.203 | 925 | 104 | 25 | — |
| `ensaio_intermediaria` | US-EXP-005 | 7.203 | 925 | 104 | 25 | 1,12 p.p. |
| `ensaio_final` | Ensaio | 12.257 | 1.621 | 222 | 48 | 1,20 p.p. |
| `ensaio_final` | Registrado | 12.257 | 1.621 | 222 | 48 | — |
| `ensaio_final` | US-EXP-005 | 12.257 | 1.621 | 222 | 48 | 1,20 p.p. |

### As diferenças

- 2018, Empresa-anos, contra o registrado: explicada abaixo.
- 2018, Sem versão, contra o registrado: explicada abaixo.
- 2019, Empresa-anos, contra o registrado: explicada abaixo.
- 2019, Sem versão, contra o registrado: explicada abaixo.
- 2020, Empresa-anos, contra o registrado: explicada abaixo.
- 2020, Sem versão, contra o registrado: explicada abaixo.
- 2021, Empresa-anos, contra o registrado: explicada abaixo.
- 2021, Sem versão, contra o registrado: explicada abaixo.
- 2022, Empresa-anos, contra o registrado: explicada abaixo.
- 2022, Sem versão, contra o registrado: explicada abaixo.

- **2018:** a leitura anual abre os trimestres de 2018q1 a 2019q2; o estudo registrado abriu todos até 2025q4. 130 empresa-anos do exercício só aparecem nos trimestres depois de 2019q2 (a entrega veio depois), e todas caem na exclusão "sem versão pública no corte"; nenhuma aparece só na leitura anual. Nas outras, a exclusão é a mesma, e nas 3.529 não financeiras comuns a avaliação do v1, o alerta e os sinais, o M-score, a alavancagem, a versão e o corte são iguais. A amostra avaliada não muda.
- **2019:** a leitura anual abre os trimestres de 2019q1 a 2020q2; o estudo registrado abriu todos até 2025q4. 151 empresa-anos do exercício só aparecem nos trimestres depois de 2020q2 (a entrega veio depois), e todas caem na exclusão "sem versão pública no corte"; nenhuma aparece só na leitura anual. Nas outras, a exclusão é a mesma, e nas 3.278 não financeiras comuns a avaliação do v1, o alerta e os sinais, o M-score, a alavancagem, a versão e o corte são iguais. A amostra avaliada não muda.
- **2020:** a leitura anual abre os trimestres de 2020q1 a 2021q2; o estudo registrado abriu todos até 2025q4. 119 empresa-anos do exercício só aparecem nos trimestres depois de 2021q2 (a entrega veio depois), e todas caem na exclusão "sem versão pública no corte"; nenhuma aparece só na leitura anual. Nas outras, a exclusão é a mesma, e nas 3.437 não financeiras comuns a avaliação do v1, o alerta e os sinais, o M-score, a alavancagem, a versão e o corte são iguais. A amostra avaliada não muda.
- **2021:** a leitura anual abre os trimestres de 2021q1 a 2022q2; o estudo registrado abriu todos até 2025q4. 61 empresa-anos do exercício só aparecem nos trimestres depois de 2022q2 (a entrega veio depois), e todas caem na exclusão "sem versão pública no corte"; nenhuma aparece só na leitura anual. Nas outras, a exclusão é a mesma, e nas 3.734 não financeiras comuns a avaliação do v1, o alerta e os sinais, o M-score, a alavancagem, a versão e o corte são iguais. A amostra avaliada não muda.
- **2022:** a leitura anual abre os trimestres de 2022q1 a 2023q2; o estudo registrado abriu todos até 2025q4. 66 empresa-anos do exercício só aparecem nos trimestres depois de 2023q2 (a entrega veio depois), e todas caem na exclusão "sem versão pública no corte"; nenhuma aparece só na leitura anual. Nas outras, a exclusão é a mesma, e nas 3.631 não financeiras comuns a avaliação do v1, o alerta e os sinais, o M-score, a alavancagem, a versão e o corte são iguais. A amostra avaliada não muda.

Todas as diferenças estão explicadas, e todas as outras contagens e DR batem com as do resultado registrado e do US-EXP-005.
