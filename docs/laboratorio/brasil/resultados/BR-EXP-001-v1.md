# Resultado do BR-EXP-001: a injeção sintética de manipulação conhecida no Brasil

> **Exploratório, não registrado.** Gerado de `docs/laboratorio/brasil/resultados/BR-EXP-001-v1.json` ([ficha BR-EXP-001, versão 1](../BR-EXP-001-v1.md), aprovada por Roberto em 14/12/2026 com dois ajustes). Mede sensibilidade, não eficácia: a mecânica é escolhida por nós, e o resultado diz quanto o alerta do v1 e cada parte dele respondem a esta manipulação, não quanto eles encontram manipulação de verdade. Não usa o desfecho nem o gabarito; exercícios de 2010 a 2023, pela reserva do Brasil, com o lacre do produto (versões entregues até 31/12/2024). Não muda o estudo 1, o estudo 2, a política de sinais nem o produto. Um alerta não é acusação.

Universo: 6.710 empresa-anos não financeiras de 908 companhias, as avaliadas pelo v1; 3.347 delas em alerta antes da injeção (49,88%).

## Conferências antes de medir

- Os SHA-256 dos arquivos que a montagem da base lê (a DFP e o FCA de 2010 a 2023 e o cadastro) e o da série do CDI batem com os da ficha, com as cinco entradas trocadas pela emenda de 15/12/2026 (as cópias de 23/11/2026 da DFP e do FCA de 2022 e de 2023 e do cadastro).
- A execução limpa, pelas funções congeladas (`sinais_amostra.sinais_nao_financeira` e `sinais_amostra.alertas`) sobre a base lida pela reserva do Brasil, reproduz o resultado registrado do estudo 1 em cada exercício (as não financeiras, as avaliadas e as em alerta; `docs/resultados_numeros.json`, taxa.nf): 6.704 avaliadas e 3.345 em alerta de 2010 a 2023.
- Pelas emendas de 15/12/2026, a execução limpa é igual ao resultado do estudo 1 regerado pela conferência de reprodução (`resultados/sinais_empresa_ano.csv`, com o SHA-256 da emenda 2), empresa-ano por empresa-ano, nas 6.938 empresa-anos não financeiras: cada sinal e componente e cada alerta.
- Os sinais refeitos por este experimento, sobre as leituras sem injeção, e os alertas pelos limites limpos são exatamente os da execução limpa.
- A injeção de 0% reproduz exatamente cada sinal e cada alerta: 2.866 empresa-anos na despesa, 6.662 na receita e 4.257 na margem.

Os controles negativos exatos: em cada tamanho, nenhum valor muda e nenhum alerta muda (na margem, pela emenda de 15/12/2026, uma variação do salto do DPO abaixo de `1e-9` dia vale como o valor limpo, também no alerta e nas medidas); o maior desvio absoluto, antes da emenda, ao lado.

| Mecânica | Valor | Tamanho | Empresa-anos | Valores que mudam | Alertas que mudam | Maior desvio absoluto |
| --- | --- | --- | --- | --- | --- | --- |
| despesa pelo passivo circulante | juro | 1% | 2.866 | 0 | 0 | `0.0e+00` |
| despesa pelo passivo circulante | DPO | 1% | 2.866 | 0 | 0 | `0.0e+00` |
| despesa pelo passivo circulante | DSRI | 1% | 2.866 | 0 | — | `0.0e+00` |
| despesa pelo passivo circulante | GMI | 1% | 2.866 | 0 | — | `0.0e+00` |
| despesa pelo passivo circulante | AQI | 1% | 2.866 | 0 | — | `0.0e+00` |
| despesa pelo passivo circulante | SGI | 1% | 2.866 | 0 | — | `0.0e+00` |
| despesa pelo passivo circulante | DEPI | 1% | 2.866 | 0 | — | `0.0e+00` |
| despesa pelo passivo circulante | SGAI | 1% | 2.866 | 0 | — | `0.0e+00` |
| despesa pelo passivo circulante | juro | 2% | 2.866 | 0 | 0 | `0.0e+00` |
| despesa pelo passivo circulante | DPO | 2% | 2.866 | 0 | 0 | `0.0e+00` |
| despesa pelo passivo circulante | DSRI | 2% | 2.866 | 0 | — | `0.0e+00` |
| despesa pelo passivo circulante | GMI | 2% | 2.866 | 0 | — | `0.0e+00` |
| despesa pelo passivo circulante | AQI | 2% | 2.866 | 0 | — | `0.0e+00` |
| despesa pelo passivo circulante | SGI | 2% | 2.866 | 0 | — | `0.0e+00` |
| despesa pelo passivo circulante | DEPI | 2% | 2.866 | 0 | — | `0.0e+00` |
| despesa pelo passivo circulante | SGAI | 2% | 2.866 | 0 | — | `0.0e+00` |
| despesa pelo passivo circulante | juro | 5% | 2.866 | 0 | 0 | `0.0e+00` |
| despesa pelo passivo circulante | DPO | 5% | 2.866 | 0 | 0 | `0.0e+00` |
| despesa pelo passivo circulante | DSRI | 5% | 2.866 | 0 | — | `0.0e+00` |
| despesa pelo passivo circulante | GMI | 5% | 2.866 | 0 | — | `0.0e+00` |
| despesa pelo passivo circulante | AQI | 5% | 2.866 | 0 | — | `0.0e+00` |
| despesa pelo passivo circulante | SGI | 5% | 2.866 | 0 | — | `0.0e+00` |
| despesa pelo passivo circulante | DEPI | 5% | 2.866 | 0 | — | `0.0e+00` |
| despesa pelo passivo circulante | SGAI | 5% | 2.866 | 0 | — | `0.0e+00` |
| despesa pelo passivo circulante | juro | 10% | 2.866 | 0 | 0 | `0.0e+00` |
| despesa pelo passivo circulante | DPO | 10% | 2.866 | 0 | 0 | `0.0e+00` |
| despesa pelo passivo circulante | DSRI | 10% | 2.866 | 0 | — | `0.0e+00` |
| despesa pelo passivo circulante | GMI | 10% | 2.866 | 0 | — | `0.0e+00` |
| despesa pelo passivo circulante | AQI | 10% | 2.866 | 0 | — | `0.0e+00` |
| despesa pelo passivo circulante | SGI | 10% | 2.866 | 0 | — | `0.0e+00` |
| despesa pelo passivo circulante | DEPI | 10% | 2.866 | 0 | — | `0.0e+00` |
| despesa pelo passivo circulante | SGAI | 10% | 2.866 | 0 | — | `0.0e+00` |
| receita pelos recebíveis | juro | 1% | 6.662 | 0 | 0 | `0.0e+00` |
| receita pelos recebíveis | DPO | 1% | 6.662 | 0 | 0 | `0.0e+00` |
| receita pelos recebíveis | DEPI | 1% | 6.662 | 0 | — | `0.0e+00` |
| receita pelos recebíveis | juro | 2% | 6.662 | 0 | 0 | `0.0e+00` |
| receita pelos recebíveis | DPO | 2% | 6.662 | 0 | 0 | `0.0e+00` |
| receita pelos recebíveis | DEPI | 2% | 6.662 | 0 | — | `0.0e+00` |
| receita pelos recebíveis | juro | 5% | 6.662 | 0 | 0 | `0.0e+00` |
| receita pelos recebíveis | DPO | 5% | 6.662 | 0 | 0 | `0.0e+00` |
| receita pelos recebíveis | DEPI | 5% | 6.662 | 0 | — | `0.0e+00` |
| receita pelos recebíveis | juro | 10% | 6.662 | 0 | 0 | `0.0e+00` |
| receita pelos recebíveis | DPO | 10% | 6.662 | 0 | 0 | `0.0e+00` |
| receita pelos recebíveis | DEPI | 10% | 6.662 | 0 | — | `0.0e+00` |
| margem | juro | 1% | 4.257 | 0 | 0 | `0.0e+00` |
| margem | DPO | 1% | 4.257 | 0 | 0 | `5.7e-14` |
| margem | DEPI | 1% | 4.257 | 0 | — | `0.0e+00` |
| margem | juro | 2% | 4.257 | 0 | 0 | `0.0e+00` |
| margem | DPO | 2% | 4.257 | 0 | 0 | `5.7e-14` |
| margem | DEPI | 2% | 4.257 | 0 | — | `0.0e+00` |
| margem | juro | 5% | 4.257 | 0 | 0 | `0.0e+00` |
| margem | DPO | 5% | 4.257 | 0 | 0 | `1.1e-13` |
| margem | DEPI | 5% | 4.257 | 0 | — | `0.0e+00` |
| margem | juro | 10% | 4.257 | 0 | 0 | `0.0e+00` |
| margem | DPO | 10% | 4.257 | 0 | 0 | `1.1e-13` |
| margem | DEPI | 10% | 4.257 | 0 | — | `0.0e+00` |

## Quem recebe cada injeção

A elegibilidade é julgada no maior tamanho (10%), então as mesmas empresa-anos recebem os quatro tamanhos. Os motivos são contados na ordem da ficha (o primeiro que falta).

| Mecânica | Elegíveis | Companhias | Não elegíveis, por motivo |
| --- | --- | --- | --- |
| despesa pelo passivo circulante | 2.866 | 650 | ativo total em t−1 ausente ou não positivo: 48; passivo circulante ausente: 0; passivo circulante fora de fornecedores e empréstimos abaixo de 10% do ativo em t−1: 3.796; saldo reduzido ficaria negativo: 0 |
| receita pelos recebíveis | 6.662 | 903 | ativo total em t−1 ausente ou não positivo: 48; receita ausente: 0; contas a receber ausentes: 0; saldo reduzido ficaria negativo: 0 |
| margem | 4.257 | 457 | ativo total em t−1 ausente ou não positivo: 48; receita ausente: 0; contas a receber ausentes: 0; custo das vendas ausente ou zero: 268; fornecedores ausentes: 0; proporção de fornecedores fora de 0 a 1: 279; menos de 3 outros exercícios com a margem: 471; margem mediana não positiva: 1.318; margem mediana de 1 ou mais: 69; saldo reduzido ficaria negativo: 0 |

## As medidas principais

Em cada mecânica, tamanho e sinal: a taxa de alerta antes e depois da injeção nas mesmas empresa-anos, a diferença (depois − antes) com o intervalo de 95% (diferença ± 1,96 × erro do bootstrap por companhia, 10.000 reamostragens, semente 20261214) e a largura dele, e a leitura escrita antes, na ficha. Ao lado, sem leitura própria (ajuste 1 da aprovação), a fração das que não estavam em alerta antes e entram, com o intervalo de 95% pelas mesmas reamostragens, e a fração das que estavam e saem.

### Despesa pelo passivo circulante

| Sinal | Tamanho | Empresa-anos | Companhias | Antes | Depois | Diferença | Intervalo de 95% | Largura | Leitura | Entram | Intervalo de 95% de entram | Saem |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v1 (alerta) | 1% | 2.866 | 650 | 58,51% | 59,14% | +0,63 p.p. | [+0,34 p.p.; +0,91 p.p.] | 0,57 p.p. | sensível | 1,51% | [0,84%; 2,19%] | 0,00% |
| v1 (alerta) | 2% | 2.866 | 650 | 58,51% | 59,49% | +0,98 p.p. | [+0,58 p.p.; +1,37 p.p.] | 0,79 p.p. | sensível | 2,35% | [1,42%; 3,29%] | 0,00% |
| v1 (alerta) | 5% | 2.866 | 650 | 58,51% | 61,34% | +2,83 p.p. | [+2,12 p.p.; +3,53 p.p.] | 1,41 p.p. | sensível | 6,81% | [5,21%; 8,41%] | 0,00% |
| v1 (alerta) | 10% | 2.866 | 650 | 58,51% | 65,46% | +6,94 p.p. | [+5,72 p.p.; +8,17 p.p.] | 2,45 p.p. | sensível | 16,74% | [14,06%; 19,41%] | 0,00% |
| M-score (parte do v1) | 1% | 2.312 | 517 | 18,21% | 19,55% | +1,34 p.p. | [+0,88 p.p.; +1,80 p.p.] | 0,92 p.p. | sensível | 1,64% | [1,07%; 2,20%] | 0,00% |
| M-score (parte do v1) | 2% | 2.312 | 517 | 18,21% | 20,37% | +2,16 p.p. | [+1,55 p.p.; +2,77 p.p.] | 1,22 p.p. | sensível | 2,64% | [1,89%; 3,40%] | 0,00% |
| M-score (parte do v1) | 5% | 2.312 | 517 | 18,21% | 25,30% | +7,09 p.p. | [+6,02 p.p.; +8,16 p.p.] | 2,14 p.p. | sensível | 8,67% | [7,36%; 9,99%] | 0,00% |
| M-score (parte do v1) | 10% | 2.312 | 517 | 18,21% | 36,16% | +17,95 p.p. | [+16,20 p.p.; +19,70 p.p.] | 3,51 p.p. | sensível | 21,95% | [19,78%; 24,11%] | 0,00% |
| salto do DPO (parte do v1) | 1% | 2.715 | 612 | 10,42% | 10,42% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | sem diferença distinguível | 0,00% | [0,00%; 0,00%] | 0,00% |
| salto do DPO (parte do v1) | 2% | 2.715 | 612 | 10,42% | 10,42% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | sem diferença distinguível | 0,00% | [0,00%; 0,00%] | 0,00% |
| salto do DPO (parte do v1) | 5% | 2.715 | 612 | 10,42% | 10,42% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | sem diferença distinguível | 0,00% | [0,00%; 0,00%] | 0,00% |
| salto do DPO (parte do v1) | 10% | 2.715 | 612 | 10,42% | 10,42% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | sem diferença distinguível | 0,00% | [0,00%; 0,00%] | 0,00% |
| juro implícito (parte do v1) | 1% | 2.565 | 605 | 52,20% | 52,20% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | sem diferença distinguível | 0,00% | [0,00%; 0,00%] | 0,00% |
| juro implícito (parte do v1) | 2% | 2.565 | 605 | 52,20% | 52,20% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | sem diferença distinguível | 0,00% | [0,00%; 0,00%] | 0,00% |
| juro implícito (parte do v1) | 5% | 2.565 | 605 | 52,20% | 52,20% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | sem diferença distinguível | 0,00% | [0,00%; 0,00%] | 0,00% |
| juro implícito (parte do v1) | 10% | 2.565 | 605 | 52,20% | 52,20% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | sem diferença distinguível | 0,00% | [0,00%; 0,00%] | 0,00% |

### Receita pelos recebíveis

| Sinal | Tamanho | Empresa-anos | Companhias | Antes | Depois | Diferença | Intervalo de 95% | Largura | Leitura | Entram | Intervalo de 95% de entram | Saem |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v1 (alerta) | 1% | 6.660 | 903 | 49,80% | 53,62% | +3,81 p.p. | [+2,96 p.p.; +4,66 p.p.] | 1,70 p.p. | sensível | 8,02% | [6,35%; 9,69%] | 0,42% |
| v1 (alerta) | 2% | 6.659 | 903 | 49,80% | 57,40% | +7,60 p.p. | [+6,33 p.p.; +8,87 p.p.] | 2,53 p.p. | sensível | 15,58% | [13,17%; 18,00%] | 0,45% |
| v1 (alerta) | 5% | 6.657 | 903 | 49,78% | 67,01% | +17,23 p.p. | [+15,34 p.p.; +19,12 p.p.] | 3,78 p.p. | sensível | 34,70% | [31,35%; 38,05%] | 0,39% |
| v1 (alerta) | 10% | 6.657 | 903 | 49,78% | 78,58% | +28,80 p.p. | [+26,57 p.p.; +31,02 p.p.] | 4,44 p.p. | sensível | 57,43% | [54,00%; 60,86%] | 0,09% |
| M-score (parte do v1) | 1% | 5.390 | 744 | 15,03% | 21,58% | +6,55 p.p. | [+5,30 p.p.; +7,80 p.p.] | 2,50 p.p. | sensível | 8,56% | [7,08%; 10,04%] | 4,81% |
| M-score (parte do v1) | 2% | 5.390 | 744 | 15,03% | 29,02% | +13,99 p.p. | [+12,06 p.p.; +15,92 p.p.] | 3,85 p.p. | sensível | 17,29% | [15,02%; 19,56%] | 4,69% |
| M-score (parte do v1) | 5% | 5.390 | 744 | 15,03% | 48,94% | +33,91 p.p. | [+31,33 p.p.; +36,50 p.p.] | 5,17 p.p. | sensível | 40,63% | [37,63%; 43,64%] | 4,07% |
| M-score (parte do v1) | 10% | 5.390 | 744 | 15,03% | 74,75% | +59,72 p.p. | [+57,33 p.p.; +62,12 p.p.] | 4,79 p.p. | sensível | 70,66% | [68,09%; 73,22%] | 2,10% |
| salto do DPO (parte do v1) | 1% | 6.340 | 860 | 10,11% | 10,11% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | sem diferença distinguível | 0,00% | [0,00%; 0,00%] | 0,00% |
| salto do DPO (parte do v1) | 2% | 6.340 | 860 | 10,11% | 10,11% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | sem diferença distinguível | 0,00% | [0,00%; 0,00%] | 0,00% |
| salto do DPO (parte do v1) | 5% | 6.340 | 860 | 10,11% | 10,11% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | sem diferença distinguível | 0,00% | [0,00%; 0,00%] | 0,00% |
| salto do DPO (parte do v1) | 10% | 6.340 | 860 | 10,11% | 10,11% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | sem diferença distinguível | 0,00% | [0,00%; 0,00%] | 0,00% |
| juro implícito (parte do v1) | 1% | 6.167 | 864 | 40,54% | 40,54% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | sem diferença distinguível | 0,00% | [0,00%; 0,00%] | 0,00% |
| juro implícito (parte do v1) | 2% | 6.167 | 864 | 40,54% | 40,54% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | sem diferença distinguível | 0,00% | [0,00%; 0,00%] | 0,00% |
| juro implícito (parte do v1) | 5% | 6.167 | 864 | 40,54% | 40,54% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | sem diferença distinguível | 0,00% | [0,00%; 0,00%] | 0,00% |
| juro implícito (parte do v1) | 10% | 6.167 | 864 | 40,54% | 40,54% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | sem diferença distinguível | 0,00% | [0,00%; 0,00%] | 0,00% |

### Margem

| Sinal | Tamanho | Empresa-anos | Companhias | Antes | Depois | Diferença | Intervalo de 95% | Largura | Leitura | Entram | Intervalo de 95% de entram | Saem |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v1 (alerta) | 1% | 4.255 | 457 | 45,57% | 75,16% | +29,59 p.p. | [+26,64 p.p.; +32,54 p.p.] | 5,89 p.p. | sensível | 54,36% | [49,81%; 58,92%] | 0,00% |
| v1 (alerta) | 2% | 4.255 | 457 | 45,57% | 84,09% | +38,52 p.p. | [+35,47 p.p.; +41,57 p.p.] | 6,10 p.p. | sensível | 70,85% | [66,84%; 74,87%] | 0,10% |
| v1 (alerta) | 5% | 4.255 | 457 | 45,57% | 89,26% | +43,69 p.p. | [+40,50 p.p.; +46,88 p.p.] | 6,38 p.p. | sensível | 80,27% | [76,42%; 84,11%] | 0,00% |
| v1 (alerta) | 10% | 4.255 | 457 | 45,57% | 89,89% | +44,32 p.p. | [+41,11 p.p.; +47,54 p.p.] | 6,44 p.p. | sensível | 81,43% | [77,59%; 85,27%] | 0,00% |
| M-score (parte do v1) | 1% | 3.638 | 408 | 12,29% | 69,19% | +56,90 p.p. | [+53,41 p.p.; +60,39 p.p.] | 6,97 p.p. | sensível | 64,90% | [61,09%; 68,72%] | 0,22% |
| M-score (parte do v1) | 2% | 3.638 | 408 | 12,29% | 87,22% | +74,93 p.p. | [+72,35 p.p.; +77,51 p.p.] | 5,16 p.p. | sensível | 85,55% | [83,22%; 87,89%] | 0,89% |
| M-score (parte do v1) | 5% | 3.638 | 408 | 12,29% | 98,02% | +85,73 p.p. | [+84,06 p.p.; +87,41 p.p.] | 3,35 p.p. | sensível | 97,77% | [96,97%; 98,58%] | 0,22% |
| M-score (parte do v1) | 10% | 3.638 | 408 | 12,29% | 99,56% | +87,27 p.p. | [+85,78 p.p.; +88,76 p.p.] | 2,98 p.p. | sensível | 99,50% | [99,17%; 99,82%] | 0,00% |
| salto do DPO (parte do v1) | 1% | 4.248 | 456 | 6,80% | 6,80% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | sem diferença distinguível | 0,00% | [0,00%; 0,00%] | 0,00% |
| salto do DPO (parte do v1) | 2% | 4.248 | 456 | 6,80% | 6,80% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | sem diferença distinguível | 0,00% | [0,00%; 0,00%] | 0,00% |
| salto do DPO (parte do v1) | 5% | 4.248 | 456 | 6,80% | 6,80% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | sem diferença distinguível | 0,00% | [0,00%; 0,00%] | 0,00% |
| salto do DPO (parte do v1) | 10% | 4.248 | 456 | 6,80% | 6,80% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | sem diferença distinguível | 0,00% | [0,00%; 0,00%] | 0,00% |
| juro implícito (parte do v1) | 1% | 3.976 | 437 | 37,50% | 37,50% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | sem diferença distinguível | 0,00% | [0,00%; 0,00%] | 0,00% |
| juro implícito (parte do v1) | 2% | 3.976 | 437 | 37,50% | 37,50% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | sem diferença distinguível | 0,00% | [0,00%; 0,00%] | 0,00% |
| juro implícito (parte do v1) | 5% | 3.976 | 437 | 37,50% | 37,50% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | sem diferença distinguível | 0,00% | [0,00%; 0,00%] | 0,00% |
| juro implícito (parte do v1) | 10% | 3.976 | 437 | 37,50% | 37,50% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | sem diferença distinguível | 0,00% | [0,00%; 0,00%] | 0,00% |

## A frase do livro, só como descrição

A frase do livro (seção 16.3 de Gow e Ding, 2024, no texto da figura 16.1: "power is generally well under 50% for earnings management less than 10% of assets") comparada, como pede a ficha, com a fração das empresa-anos do v1 que não estavam em alerta antes e entram, em 1%, 2% e 5%, com o intervalo dela; não com a taxa depois, porque quase metade já estava em alerta antes. É descrição: não muda a leitura da diferença.

| Mecânica | Tamanho | Entram | Intervalo de 95% de entram | Comparação com 50% |
| --- | --- | --- | --- | --- |
| despesa pelo passivo circulante | 1% | 1,51% | [0,84%; 2,19%] | intervalo abaixo de 50% |
| despesa pelo passivo circulante | 2% | 2,35% | [1,42%; 3,29%] | intervalo abaixo de 50% |
| despesa pelo passivo circulante | 5% | 6,81% | [5,21%; 8,41%] | intervalo abaixo de 50% |
| receita pelos recebíveis | 1% | 8,02% | [6,35%; 9,69%] | intervalo abaixo de 50% |
| receita pelos recebíveis | 2% | 15,58% | [13,17%; 18,00%] | intervalo abaixo de 50% |
| receita pelos recebíveis | 5% | 34,70% | [31,35%; 38,05%] | intervalo abaixo de 50% |
| margem | 1% | 54,36% | [49,81%; 58,92%] | intervalo inclui 50% |
| margem | 2% | 70,85% | [66,84%; 74,87%] | intervalo acima de 50% |
| margem | 5% | 80,27% | [76,42%; 84,11%] | intervalo acima de 50% |

## A margem no recorte G ≤ receita em t (recorte)

Ao lado da medida principal da margem, sem teto para G, as mesmas medidas nas elegíveis da margem com a receita fictícia G no máximo igual à receita entregue em t, julgado em cada tamanho. É um recorte: não substitui a medida principal.

| Sinal | Tamanho | Empresa-anos | Companhias | Antes | Depois | Diferença | Intervalo de 95% | Largura | Leitura | Entram | Intervalo de 95% de entram | Saem |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v1 (alerta) | 1% | 3.831 | 429 | 45,45% | 73,79% | +28,35 p.p. | [+25,36 p.p.; +31,34 p.p.] | 5,99 p.p. | sensível | 51,96% | [47,31%; 56,61%] | 0,00% |
| v1 (alerta) | 2% | 3.432 | 397 | 45,37% | 82,81% | +37,44 p.p. | [+34,12 p.p.; +40,76 p.p.] | 6,64 p.p. | sensível | 68,59% | [64,10%; 73,07%] | 0,06% |
| v1 (alerta) | 5% | 2.176 | 309 | 46,69% | 87,41% | +40,72 p.p. | [+36,62 p.p.; +44,81 p.p.] | 8,19 p.p. | sensível | 76,38% | [70,95%; 81,81%] | 0,00% |
| v1 (alerta) | 10% | 762 | 161 | 48,95% | 83,99% | +35,04 p.p. | [+28,59 p.p.; +41,49 p.p.] | 12,90 p.p. | sensível | 68,64% | [59,92%; 77,35%] | 0,00% |
| M-score (parte do v1) | 1% | 3.283 | 386 | 12,12% | 66,16% | +54,04 p.p. | [+50,42 p.p.; +57,65 p.p.] | 7,22 p.p. | sensível | 61,53% | [57,61%; 65,44%] | 0,25% |
| M-score (parte do v1) | 2% | 2.932 | 355 | 11,97% | 84,62% | +72,65 p.p. | [+69,75 p.p.; +75,55 p.p.] | 5,80 p.p. | sensível | 82,64% | [79,96%; 85,32%] | 0,85% |
| M-score (parte do v1) | 5% | 1.824 | 271 | 13,38% | 96,88% | +83,50 p.p. | [+81,04 p.p.; +85,95 p.p.] | 4,91 p.p. | sensível | 96,46% | [95,02%; 97,89%] | 0,41% |
| M-score (parte do v1) | 10% | 584 | 130 | 17,64% | 98,46% | +80,82 p.p. | [+76,70 p.p.; +84,95 p.p.] | 8,25 p.p. | sensível | 98,13% | [96,68%; 99,58%] | 0,00% |
| salto do DPO (parte do v1) | 1% | 3.825 | 429 | 6,35% | 6,35% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | sem diferença distinguível | 0,00% | [0,00%; 0,00%] | 0,00% |
| salto do DPO (parte do v1) | 2% | 3.426 | 396 | 5,95% | 5,95% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | sem diferença distinguível | 0,00% | [0,00%; 0,00%] | 0,00% |
| salto do DPO (parte do v1) | 5% | 2.171 | 306 | 6,08% | 6,08% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | sem diferença distinguível | 0,00% | [0,00%; 0,00%] | 0,00% |
| salto do DPO (parte do v1) | 10% | 756 | 157 | 7,14% | 7,14% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | sem diferença distinguível | 0,00% | [0,00%; 0,00%] | 0,00% |
| juro implícito (parte do v1) | 1% | 3.578 | 412 | 37,67% | 37,67% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | sem diferença distinguível | 0,00% | [0,00%; 0,00%] | 0,00% |
| juro implícito (parte do v1) | 2% | 3.192 | 380 | 37,91% | 37,91% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | sem diferença distinguível | 0,00% | [0,00%; 0,00%] | 0,00% |
| juro implícito (parte do v1) | 5% | 1.998 | 292 | 39,39% | 39,39% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | sem diferença distinguível | 0,00% | [0,00%; 0,00%] | 0,00% |
| juro implícito (parte do v1) | 10% | 653 | 145 | 43,03% | 43,03% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | sem diferença distinguível | 0,00% | [0,00%; 0,00%] | 0,00% |

Quantas elegíveis da margem ficam no recorte, por exercício (no recorte / elegíveis):

| Exercício | 1% | 2% | 5% | 10% |
| --- | --- | --- | --- | --- |
| 2010 | 213 / 241 | 191 / 241 | 125 / 241 | 46 / 241 |
| 2011 | 234 / 256 | 213 / 256 | 138 / 256 | 47 / 256 |
| 2012 | 245 / 270 | 227 / 270 | 148 / 270 | 54 / 270 |
| 2013 | 257 / 292 | 234 / 292 | 150 / 292 | 53 / 292 |
| 2014 | 253 / 286 | 225 / 286 | 144 / 286 | 53 / 286 |
| 2015 | 263 / 291 | 234 / 291 | 143 / 291 | 52 / 291 |
| 2016 | 260 / 296 | 232 / 296 | 133 / 296 | 44 / 296 |
| 2017 | 280 / 309 | 247 / 309 | 156 / 309 | 54 / 309 |
| 2018 | 281 / 301 | 247 / 301 | 162 / 301 | 55 / 301 |
| 2019 | 288 / 313 | 252 / 313 | 170 / 313 | 56 / 313 |
| 2020 | 325 / 363 | 291 / 363 | 182 / 363 | 66 / 363 |
| 2021 | 320 / 360 | 292 / 360 | 188 / 360 | 70 / 360 |
| 2022 | 315 / 346 | 280 / 346 | 181 / 346 | 62 / 346 |
| 2023 | 298 / 333 | 268 / 333 | 157 / 333 | 50 / 333 |

## As três mecânicas nas mesmas empresa-anos (interseção)

As elegíveis das três mecânicas: 1.633 empresa-anos de 339 companhias. Para cada sinal e tamanho, só as medidas nas três; a diferença (depois − antes) e o intervalo de 95% de cada mecânica.

| Sinal | Tamanho | despesa pelo passivo circulante | receita pelos recebíveis | margem |
| --- | --- | --- | --- | --- |
| v1 (alerta) | 1% | +0,86 p.p. [+0,42 p.p.; +1,29 p.p.] | +1,84 p.p. [+1,05 p.p.; +2,63 p.p.] | +20,16 p.p. [+17,08 p.p.; +23,23 p.p.] |
| v1 (alerta) | 2% | +1,41 p.p. [+0,77 p.p.; +2,05 p.p.] | +3,37 p.p. [+2,34 p.p.; +4,40 p.p.] | +29,29 p.p. [+25,60 p.p.; +32,98 p.p.] |
| v1 (alerta) | 5% | +3,74 p.p. [+2,62 p.p.; +4,86 p.p.] | +11,03 p.p. [+8,80 p.p.; +13,26 p.p.] | +35,78 p.p. [+31,39 p.p.; +40,18 p.p.] |
| v1 (alerta) | 10% | +9,25 p.p. [+7,40 p.p.; +11,10 p.p.] | +23,10 p.p. [+19,87 p.p.; +26,33 p.p.] | +36,46 p.p. [+32,03 p.p.; +40,88 p.p.] |
| M-score (parte do v1) | 1% | +1,45 p.p. [+0,83 p.p.; +2,06 p.p.] | +3,40 p.p. [+2,24 p.p.; +4,55 p.p.] | +48,23 p.p. [+44,04 p.p.; +52,42 p.p.] |
| M-score (parte do v1) | 2% | +2,53 p.p. [+1,68 p.p.; +3,38 p.p.] | +6,94 p.p. [+5,37 p.p.; +8,51 p.p.] | +69,34 p.p. [+65,91 p.p.; +72,77 p.p.] |
| M-score (parte do v1) | 5% | +8,32 p.p. [+6,78 p.p.; +9,85 p.p.] | +25,38 p.p. [+22,47 p.p.; +28,29 p.p.] | +82,94 p.p. [+80,44 p.p.; +85,43 p.p.] |
| M-score (parte do v1) | 10% | +21,40 p.p. [+19,00 p.p.; +23,80 p.p.] | +53,00 p.p. [+49,59 p.p.; +56,41 p.p.] | +84,16 p.p. [+81,83 p.p.; +86,50 p.p.] |
| salto do DPO (parte do v1) | 1% | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] |
| salto do DPO (parte do v1) | 2% | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] |
| salto do DPO (parte do v1) | 5% | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] |
| salto do DPO (parte do v1) | 10% | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] |
| juro implícito (parte do v1) | 1% | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] |
| juro implícito (parte do v1) | 2% | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] |
| juro implícito (parte do v1) | 5% | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] |
| juro implícito (parte do v1) | 10% | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] |

## A diferença do v1 por exercício

Só descrição: a menor e a maior diferença do alerta do v1 entre os exercícios, em cada mecânica e tamanho (exercícios com pelo menos 5 companhias).

| Mecânica | Tamanho | Menor | Maior |
| --- | --- | --- | --- |
| despesa pelo passivo circulante | 1% | +0,00 p.p. (2010) | +1,67 p.p. (2021) |
| despesa pelo passivo circulante | 2% | +0,00 p.p. (2019) | +1,67 p.p. (2021) |
| despesa pelo passivo circulante | 5% | +1,08 p.p. (2019) | +4,95 p.p. (2011) |
| despesa pelo passivo circulante | 10% | +3,03 p.p. (2016) | +10,03 p.p. (2021) |
| receita pelos recebíveis | 1% | +2,35 p.p. (2012) | +4,92 p.p. (2018) |
| receita pelos recebíveis | 2% | +5,93 p.p. (2010) | +9,49 p.p. (2014) |
| receita pelos recebíveis | 5% | +13,54 p.p. (2020) | +21,46 p.p. (2011) |
| receita pelos recebíveis | 10% | +22,63 p.p. (2020) | +35,57 p.p. (2023) |
| margem | 1% | +23,42 p.p. (2020) | +38,25 p.p. (2023) |
| margem | 2% | +29,75 p.p. (2020) | +49,70 p.p. (2023) |
| margem | 5% | +32,22 p.p. (2021) | +55,42 p.p. (2023) |
| margem | 10% | +33,06 p.p. (2021) | +56,02 p.p. (2023) |

## Fora da medida

Para cada sinal, as elegíveis sem o sinal antes da injeção e as que saem da medida porque o sinal (ou, no v1, uma das três partes) muda de calculável para não calculável, ou o contrário, depois.

| Mecânica | Sinal | Sem o sinal antes | Saem depois (1%) | Saem depois (2%) | Saem depois (5%) | Saem depois (10%) |
| --- | --- | --- | --- | --- | --- | --- |
| despesa pelo passivo circulante | v1 (alerta) | 0 | 0 | 0 | 0 | 0 |
| despesa pelo passivo circulante | M-score (parte do v1) | 554 | 0 | 0 | 0 | 0 |
| despesa pelo passivo circulante | salto do DPO (parte do v1) | 151 | 0 | 0 | 0 | 0 |
| despesa pelo passivo circulante | juro implícito (parte do v1) | 301 | 0 | 0 | 0 | 0 |
| receita pelos recebíveis | v1 (alerta) | 0 | menos de 5 | menos de 5 | 5 | 5 |
| receita pelos recebíveis | M-score (parte do v1) | 1.272 | 0 | 0 | 0 | 0 |
| receita pelos recebíveis | salto do DPO (parte do v1) | 322 | 0 | 0 | 0 | 0 |
| receita pelos recebíveis | juro implícito (parte do v1) | 495 | 0 | 0 | 0 | 0 |
| margem | v1 (alerta) | 0 | menos de 5 | menos de 5 | menos de 5 | menos de 5 |
| margem | M-score (parte do v1) | 619 | 0 | 0 | 0 | 0 |
| margem | salto do DPO (parte do v1) | 9 | 0 | 0 | 0 | 0 |
| margem | juro implícito (parte do v1) | 281 | 0 | 0 | 0 | 0 |

## O tamanho da mudança

A variação (depois − antes) do M-score e de cada um dos oito componentes, nas empresa-anos com o valor antes e depois: a mediana e os percentis 10 e 90.

| Mecânica | Tamanho | Valor | Empresa-anos | Mediana | P10 | P90 |
| --- | --- | --- | --- | --- | --- | --- |
| despesa pelo passivo circulante | 1% | M-score | 2.312 | 0,0487 | 0,0352 | 0,0607 |
| despesa pelo passivo circulante | 1% | DSRI | 2.745 | 0,0000 | 0,0000 | 0,0000 |
| despesa pelo passivo circulante | 1% | GMI | 2.824 | 0,0000 | 0,0000 | 0,0000 |
| despesa pelo passivo circulante | 1% | AQI | 2.779 | 0,0000 | 0,0000 | 0,0000 |
| despesa pelo passivo circulante | 1% | SGI | 2.829 | 0,0000 | 0,0000 | 0,0000 |
| despesa pelo passivo circulante | 1% | DEPI | 2.391 | 0,0000 | 0,0000 | 0,0000 |
| despesa pelo passivo circulante | 1% | SGAI | 2.788 | 0,0000 | 0,0000 | 0,0000 |
| despesa pelo passivo circulante | 1% | TATA | 2.866 | 0,0091 | 0,0060 | 0,0112 |
| despesa pelo passivo circulante | 1% | LVGI | 2.856 | -0,0170 | -0,0373 | -0,0070 |
| despesa pelo passivo circulante | 2% | M-score | 2.312 | 0,0974 | 0,0705 | 0,1213 |
| despesa pelo passivo circulante | 2% | DSRI | 2.745 | 0,0000 | 0,0000 | 0,0000 |
| despesa pelo passivo circulante | 2% | GMI | 2.824 | 0,0000 | 0,0000 | 0,0000 |
| despesa pelo passivo circulante | 2% | AQI | 2.779 | 0,0000 | 0,0000 | 0,0000 |
| despesa pelo passivo circulante | 2% | SGI | 2.829 | 0,0000 | 0,0000 | 0,0000 |
| despesa pelo passivo circulante | 2% | DEPI | 2.391 | 0,0000 | 0,0000 | 0,0000 |
| despesa pelo passivo circulante | 2% | SGAI | 2.788 | 0,0000 | 0,0000 | 0,0000 |
| despesa pelo passivo circulante | 2% | TATA | 2.866 | 0,0182 | 0,0120 | 0,0223 |
| despesa pelo passivo circulante | 2% | LVGI | 2.856 | -0,0339 | -0,0746 | -0,0139 |
| despesa pelo passivo circulante | 5% | M-score | 2.312 | 0,2436 | 0,1762 | 0,3033 |
| despesa pelo passivo circulante | 5% | DSRI | 2.745 | 0,0000 | 0,0000 | 0,0000 |
| despesa pelo passivo circulante | 5% | GMI | 2.824 | 0,0000 | 0,0000 | 0,0000 |
| despesa pelo passivo circulante | 5% | AQI | 2.779 | 0,0000 | 0,0000 | 0,0000 |
| despesa pelo passivo circulante | 5% | SGI | 2.829 | 0,0000 | 0,0000 | 0,0000 |
| despesa pelo passivo circulante | 5% | DEPI | 2.391 | 0,0000 | 0,0000 | 0,0000 |
| despesa pelo passivo circulante | 5% | SGAI | 2.788 | 0,0000 | 0,0000 | 0,0000 |
| despesa pelo passivo circulante | 5% | TATA | 2.866 | 0,0456 | 0,0300 | 0,0558 |
| despesa pelo passivo circulante | 5% | LVGI | 2.856 | -0,0849 | -0,1865 | -0,0348 |
| despesa pelo passivo circulante | 10% | M-score | 2.312 | 0,4872 | 0,3523 | 0,6066 |
| despesa pelo passivo circulante | 10% | DSRI | 2.745 | 0,0000 | 0,0000 | 0,0000 |
| despesa pelo passivo circulante | 10% | GMI | 2.824 | 0,0000 | 0,0000 | 0,0000 |
| despesa pelo passivo circulante | 10% | AQI | 2.779 | 0,0000 | 0,0000 | 0,0000 |
| despesa pelo passivo circulante | 10% | SGI | 2.829 | 0,0000 | 0,0000 | 0,0000 |
| despesa pelo passivo circulante | 10% | DEPI | 2.391 | 0,0000 | 0,0000 | 0,0000 |
| despesa pelo passivo circulante | 10% | SGAI | 2.788 | 0,0000 | 0,0000 | 0,0000 |
| despesa pelo passivo circulante | 10% | TATA | 2.866 | 0,0912 | 0,0600 | 0,1115 |
| despesa pelo passivo circulante | 10% | LVGI | 2.856 | -0,1697 | -0,3730 | -0,0696 |
| receita pelos recebíveis | 1% | M-score | 5.390 | 0,1177 | 0,0508 | 0,6255 |
| receita pelos recebíveis | 1% | DSRI | 6.424 | 0,0757 | 0,0157 | 0,5672 |
| receita pelos recebíveis | 1% | GMI | 6.569 | -0,0297 | -0,1289 | -0,0022 |
| receita pelos recebíveis | 1% | AQI | 6.509 | -0,0094 | -0,0133 | -0,0061 |
| receita pelos recebíveis | 1% | SGI | 6.595 | 0,0213 | 0,0084 | 0,1050 |
| receita pelos recebíveis | 1% | DEPI | 5.576 | 0,0000 | 0,0000 | 0,0000 |
| receita pelos recebíveis | 1% | SGAI | 6.498 | -0,0181 | -0,0979 | -0,0066 |
| receita pelos recebíveis | 1% | TATA | 6.660 | 0,0096 | 0,0067 | 0,0125 |
| receita pelos recebíveis | 1% | LVGI | 6.647 | -0,0093 | -0,0125 | -0,0064 |
| receita pelos recebíveis | 2% | M-score | 5.390 | 0,2353 | 0,1044 | 1,2187 |
| receita pelos recebíveis | 2% | DSRI | 6.424 | 0,1486 | 0,0305 | 1,0786 |
| receita pelos recebíveis | 2% | GMI | 6.569 | -0,0563 | -0,2265 | -0,0045 |
| receita pelos recebíveis | 2% | AQI | 6.509 | -0,0186 | -0,0264 | -0,0122 |
| receita pelos recebíveis | 2% | SGI | 6.595 | 0,0425 | 0,0169 | 0,2099 |
| receita pelos recebíveis | 2% | DEPI | 5.576 | 0,0000 | 0,0000 | 0,0000 |
| receita pelos recebíveis | 2% | SGAI | 6.498 | -0,0354 | -0,1797 | -0,0131 |
| receita pelos recebíveis | 2% | TATA | 6.660 | 0,0191 | 0,0134 | 0,0247 |
| receita pelos recebíveis | 2% | LVGI | 6.647 | -0,0184 | -0,0248 | -0,0128 |
| receita pelos recebíveis | 5% | M-score | 5.390 | 0,5807 | 0,2742 | 2,7347 |
| receita pelos recebíveis | 5% | DSRI | 6.424 | 0,3532 | 0,0730 | 2,3110 |
| receita pelos recebíveis | 5% | GMI | 6.569 | -0,1219 | -0,4185 | -0,0120 |
| receita pelos recebíveis | 5% | AQI | 6.509 | -0,0451 | -0,0640 | -0,0298 |
| receita pelos recebíveis | 5% | SGI | 6.595 | 0,1064 | 0,0422 | 0,5248 |
| receita pelos recebíveis | 5% | DEPI | 5.576 | 0,0000 | 0,0000 | 0,0000 |
| receita pelos recebíveis | 5% | SGAI | 6.498 | -0,0837 | -0,3558 | -0,0319 |
| receita pelos recebíveis | 5% | TATA | 6.660 | 0,0465 | 0,0327 | 0,0599 |
| receita pelos recebíveis | 5% | LVGI | 6.647 | -0,0448 | -0,0600 | -0,0312 |
| receita pelos recebíveis | 10% | M-score | 5.390 | 1,1503 | 0,5759 | 4,8629 |
| receita pelos recebíveis | 10% | DSRI | 6.424 | 0,6513 | 0,1330 | 3,8427 |
| receita pelos recebíveis | 10% | GMI | 6.569 | -0,2005 | -0,5641 | -0,0222 |
| receita pelos recebíveis | 10% | AQI | 6.509 | -0,0864 | -0,1220 | -0,0574 |
| receita pelos recebíveis | 10% | SGI | 6.595 | 0,2127 | 0,0844 | 1,0497 |
| receita pelos recebíveis | 10% | DEPI | 5.576 | 0,0000 | 0,0000 | 0,0000 |
| receita pelos recebíveis | 10% | SGAI | 6.498 | -0,1532 | -0,5343 | -0,0613 |
| receita pelos recebíveis | 10% | TATA | 6.660 | 0,0890 | 0,0632 | 0,1137 |
| receita pelos recebíveis | 10% | LVGI | 6.647 | -0,0858 | -0,1144 | -0,0600 |
| margem | 1% | M-score | 3.638 | 1,0450 | 0,3659 | 5,2141 |
| margem | 1% | DSRI | 4.199 | 0,7874 | 0,1885 | 3,7335 |
| margem | 1% | GMI | 4.245 | 0,1188 | 0,0250 | 0,8108 |
| margem | 1% | AQI | 4.183 | -0,0972 | -0,3454 | -0,0267 |
| margem | 1% | SGI | 4.247 | 0,2157 | 0,0846 | 1,1385 |
| margem | 1% | DEPI | 3.738 | 0,0000 | 0,0000 | 0,0000 |
| margem | 1% | SGAI | 4.185 | -0,1664 | -0,5248 | -0,0653 |
| margem | 1% | TATA | 4.256 | 0,0117 | 0,0017 | 0,0334 |
| margem | 1% | LVGI | 4.253 | 0,0963 | 0,0092 | 0,4370 |
| margem | 2% | M-score | 3.638 | 1,8668 | 0,6867 | 8,1912 |
| margem | 2% | DSRI | 4.199 | 1,3441 | 0,3380 | 5,3689 |
| margem | 2% | GMI | 4.245 | 0,2242 | 0,0477 | 1,4780 |
| margem | 2% | AQI | 4.183 | -0,1773 | -0,5294 | -0,0520 |
| margem | 2% | SGI | 4.247 | 0,4314 | 0,1692 | 2,2770 |
| margem | 2% | DEPI | 3.738 | 0,0000 | 0,0000 | 0,0000 |
| margem | 2% | SGAI | 4.185 | -0,2843 | -0,6877 | -0,1211 |
| margem | 2% | TATA | 4.256 | 0,0217 | 0,0031 | 0,0528 |
| margem | 2% | LVGI | 4.253 | 0,1728 | 0,0178 | 0,7064 |
| margem | 5% | M-score | 3.638 | 3,7152 | 1,5237 | 14,1992 |
| margem | 5% | DSRI | 4.199 | 2,3416 | 0,6365 | 7,9559 |
| margem | 5% | GMI | 4.245 | 0,4822 | 0,1077 | 2,9692 |
| margem | 5% | AQI | 4.183 | -0,3484 | -0,7596 | -0,1199 |
| margem | 5% | SGI | 4.247 | 1,0784 | 0,4231 | 5,6925 |
| margem | 5% | DEPI | 3.738 | 0,0000 | 0,0000 | 0,0000 |
| margem | 5% | SGAI | 4.185 | -0,4959 | -0,8742 | -0,2481 |
| margem | 5% | TATA | 4.256 | 0,0451 | 0,0053 | 0,0873 |
| margem | 5% | LVGI | 4.253 | 0,3261 | 0,0397 | 1,1926 |
| margem | 10% | M-score | 3.638 | 5,8596 | 2,6391 | 21,8198 |
| margem | 10% | DSRI | 4.199 | 3,0883 | 0,8901 | 9,9190 |
| margem | 10% | GMI | 4.245 | 0,7975 | 0,1835 | 4,5146 |
| margem | 10% | AQI | 4.183 | -0,5123 | -0,8946 | -0,2122 |
| margem | 10% | SGI | 4.247 | 2,1569 | 0,8462 | 11,3851 |
| margem | 10% | DEPI | 3.738 | 0,0000 | 0,0000 | 0,0000 |
| margem | 10% | SGAI | 4.185 | -0,6568 | -0,9860 | -0,3800 |
| margem | 10% | TATA | 4.256 | 0,0691 | 0,0074 | 0,1204 |
| margem | 10% | LVGI | 4.253 | 0,4706 | 0,0650 | 1,6581 |

## O tamanho de G e a proporção de fornecedores, na margem

A receita fictícia G = X ÷ m em relação ao ativo total em t−1 e à receita entregue em t (a mediana e os percentis 90 e 99), nas elegíveis da margem.

| Tamanho | Empresa-anos | G ÷ ativo em t−1: Mediana | G ÷ ativo em t−1: P90 | G ÷ ativo em t−1: P99 | G ÷ receita em t: Mediana | G ÷ receita em t: P90 | G ÷ receita em t: P99 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1% | 4.257 | 0,12 | 0,51 | 5,72 | 0,20 | 1,00 | 10,00 |
| 2% | 4.257 | 0,24 | 1,02 | 11,43 | 0,39 | 1,99 | 20,00 |
| 5% | 4.257 | 0,59 | 2,54 | 28,59 | 0,98 | 4,98 | 50,00 |
| 10% | 4.257 | 1,19 | 5,09 | 57,17 | 1,96 | 9,97 | 100,00 |

A proporção de fornecedores p = fornecedores ÷ |custo das vendas| em t, nas elegíveis da margem:

| Empresa-anos | Companhias | Mediana | P10 | P90 |
| --- | --- | --- | --- | --- |
| 4.257 | 457 | 0,1171 | 0,0318 | 0,3102 |

## Execução

Commit `038caf10ec50a8e2c01665d42e1a42b29f4bdfa1`, Python `3.13.18`, lock `86cae631e337d1bf1e9388acbc87e93db22098ccb267e58c489938a29e39b148`; de 20/12/2026 23:51 UTC a 20/12/2026 23:53 UTC. As entradas e os SHA-256 estão no JSON.

O que este resultado não pode dizer está na ficha (seção dos limites): sensibilidade, não eficácia; só accruals, com o caixa intocado; números limpos que são os entregues; uma de cada vez, com os limites fixos; sem imposto e só em t; as linhas são escolhas nossas; os controles negativos não dizem que o salto do DPO e o juro não responderiam a outras manipulações; muitas medidas, sem correção para comparações múltiplas. Companhias abertas brasileiras não financeiras de 2010 a 2023. Um alerta não é acusação.
