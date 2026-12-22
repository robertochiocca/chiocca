# Resultado do US-EXP-010: a injeção sintética de manipulação conhecida

> **Exploratório, não registrado.** Gerado de `docs/laboratorio/resultados/US-EXP-010-v1.json` (ficha US-EXP-010, versão 1, aprovada por Roberto em 14/12/2026 com três ajustes). Mede sensibilidade, não eficácia: a mecânica é escolhida por nós, e o resultado diz quanto cada alerta responde a esta manipulação, não quanto ele encontra manipulação de verdade. Não usa o desfecho; exercícios de 2011 a 2024. Roda antes do congelamento da confirmação e não escolhe, não descarta nem reordena sinal; não muda a confirmação nem as secundárias. Um alerta não é acusação.

Universo: 34.984 empresa-anos de 5.959 companhias, as avaliadas pelo v1.

## Conferências antes de medir

- O universo e a taxa de alerta do v1 de cada exercício batem com o resultado registrado (`docs/eua_resultado.json`, sem ler o desfecho).
- A execução limpa reproduz os sinais e os alertas do v1 da tabela do estudo dos EUA, o R2a, o R2b e o R4 da tabela intermediária do US-EXP-006 v2 e a C1 de `us_exp_008.c1`.
- A injeção de 0% reproduz cada sinal e cada alerta: 29.138 empresa-anos na despesa, 30.822 na receita e 14.221 na margem.

Os controles negativos exatos: em cada tamanho, nenhum alerta muda; os valores só mudam pelo arredondamento (o maior desvio relativo ao lado).

| Mecânica | Sinal | Onde | Tamanho | Empresa-anos | Alertas que mudam | Maior desvio relativo |
| --- | --- | --- | --- | --- | --- | --- |
| despesa pelo passivo circulante | R2b | todas as elegíveis | 1% | 29.138 | 0 | 0.0e+00 |
| despesa pelo passivo circulante | R4 | todas as elegíveis | 1% | 29.138 | 0 | 2.8e-16 |
| despesa pelo passivo circulante | R2a | só com a tag estreita de fornecedores | 1% | 26.278 | 0 | 0.0e+00 |
| despesa pelo passivo circulante | juro implícito (parte do v1) | todas as elegíveis | 1% | 29.138 | 0 | 0.0e+00 |
| despesa pelo passivo circulante | R2b | todas as elegíveis | 2% | 29.138 | 0 | 0.0e+00 |
| despesa pelo passivo circulante | R4 | todas as elegíveis | 2% | 29.138 | 0 | 4.2e-16 |
| despesa pelo passivo circulante | R2a | só com a tag estreita de fornecedores | 2% | 26.278 | 0 | 0.0e+00 |
| despesa pelo passivo circulante | juro implícito (parte do v1) | todas as elegíveis | 2% | 29.138 | 0 | 0.0e+00 |
| despesa pelo passivo circulante | R2b | todas as elegíveis | 5% | 29.138 | 0 | 0.0e+00 |
| despesa pelo passivo circulante | R4 | todas as elegíveis | 5% | 29.138 | 0 | 2.1e-16 |
| despesa pelo passivo circulante | R2a | só com a tag estreita de fornecedores | 5% | 26.278 | 0 | 0.0e+00 |
| despesa pelo passivo circulante | juro implícito (parte do v1) | todas as elegíveis | 5% | 29.138 | 0 | 0.0e+00 |
| despesa pelo passivo circulante | R2b | todas as elegíveis | 10% | 29.138 | 0 | 0.0e+00 |
| despesa pelo passivo circulante | R4 | todas as elegíveis | 10% | 29.138 | 0 | 4.2e-16 |
| despesa pelo passivo circulante | R2a | só com a tag estreita de fornecedores | 10% | 26.278 | 0 | 0.0e+00 |
| despesa pelo passivo circulante | juro implícito (parte do v1) | todas as elegíveis | 10% | 29.138 | 0 | 0.0e+00 |
| receita pelos recebíveis | juro implícito (parte do v1) | todas as elegíveis | 1% | 30.822 | 0 | 0.0e+00 |
| receita pelos recebíveis | juro implícito (parte do v1) | todas as elegíveis | 2% | 30.822 | 0 | 0.0e+00 |
| receita pelos recebíveis | juro implícito (parte do v1) | todas as elegíveis | 5% | 30.822 | 0 | 0.0e+00 |
| receita pelos recebíveis | juro implícito (parte do v1) | todas as elegíveis | 10% | 30.822 | 0 | 0.0e+00 |
| margem | juro implícito (parte do v1) | todas as elegíveis | 1% | 14.221 | 0 | 0.0e+00 |
| margem | juro implícito (parte do v1) | todas as elegíveis | 2% | 14.221 | 0 | 0.0e+00 |
| margem | juro implícito (parte do v1) | todas as elegíveis | 5% | 14.221 | 0 | 0.0e+00 |
| margem | juro implícito (parte do v1) | todas as elegíveis | 10% | 14.221 | 0 | 0.0e+00 |

## Quem recebe cada injeção

A elegibilidade é julgada no maior tamanho (10%), então as mesmas empresa-anos recebem os quatro tamanhos. Os motivos são contados na ordem da ficha (o primeiro que falta).

| Mecânica | Elegíveis | Companhias | Não elegíveis, por motivo |
| --- | --- | --- | --- |
| despesa pelo passivo circulante | 29.138 | 5.449 | ativo total em t−1 ausente ou não positivo: 46; passivo circulante ausente: 195; passivo circulante abaixo de 10% do ativo em t−1: 4.403; fornecedores (tag larga) abaixo de 10% do ativo em t−1: 1.202 |
| receita pelos recebíveis | 30.822 | 5.309 | ativo total em t−1 ausente ou não positivo: 46; receita ausente: 0; contas a receber ausentes: 4.116 |
| margem | 14.221 | 1.652 | ativo total em t−1 ausente ou não positivo: 46; receita ausente: 0; contas a receber ausentes: 4.116; custo das vendas ausente: 3.207; fornecedores ausentes: 946; menos de 3 outros exercícios com a margem: 3.185; margem mediana não positiva: 9.263 |

## As medidas principais

Em cada mecânica, tamanho e sinal: a taxa de alerta antes e depois da injeção nas mesmas empresa-anos, a diferença (depois − antes) com o intervalo de 95% (diferença ± 1,96 × erro do bootstrap por companhia, 10.000 reamostragens) e a largura dele, e as frações das que não estavam em alerta e entram e das que estavam e saem. A leitura é a escrita antes, na ficha; a marca † aponta um par que só muda pelo ativo do denominador e deu "sensível".

### Despesa pelo passivo circulante

| Sinal | Tamanho | Empresa-anos | Companhias | Antes | Depois | Diferença | Intervalo de 95% | Largura | Entram | Saem | Leitura |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v1 (alerta) | 1% | 29.138 | 5.449 | 14,36% | 14,29% | -0,07 p.p. | [-0,14 p.p.; +0,00 p.p.] | 0,15 p.p. | 0,13% | 1,27% | sem diferença distinguível |
| v1 (alerta) | 2% | 29.138 | 5.449 | 14,36% | 14,23% | -0,12 p.p. | [-0,23 p.p.; -0,02 p.p.] | 0,20 p.p. | 0,24% | 2,27% | na direção contrária |
| v1 (alerta) | 5% | 29.138 | 5.449 | 14,36% | 14,44% | +0,08 p.p. | [-0,09 p.p.; +0,25 p.p.] | 0,34 p.p. | 0,89% | 4,73% | sem diferença distinguível |
| v1 (alerta) | 10% | 29.138 | 5.449 | 14,36% | 16,19% | +1,83 p.p. | [+1,53 p.p.; +2,13 p.p.] | 0,60 p.p. | 3,29% | 6,89% | sensível |
| M-score (parte do v1) | 1% | 7.472 | 1.398 | 6,79% | 7,29% | +0,51 p.p. | [+0,34 p.p.; +0,67 p.p.] | 0,33 p.p. | 0,55% | 0,00% | sensível |
| M-score (parte do v1) | 2% | 7.472 | 1.398 | 6,79% | 7,71% | +0,92 p.p. | [+0,70 p.p.; +1,14 p.p.] | 0,44 p.p. | 0,99% | 0,00% | sensível |
| M-score (parte do v1) | 5% | 7.472 | 1.398 | 6,79% | 10,06% | +3,28 p.p. | [+2,86 p.p.; +3,70 p.p.] | 0,84 p.p. | 3,52% | 0,00% | sensível |
| M-score (parte do v1) | 10% | 7.472 | 1.398 | 6,79% | 18,62% | +11,83 p.p. | [+11,02 p.p.; +12,64 p.p.] | 1,62 p.p. | 12,69% | 0,00% | sensível |
| salto do DPO (parte do v1) | 1% | 25.621 | 4.800 | 10,16% | 9,94% | -0,22 p.p. | [-0,29 p.p.; -0,15 p.p.] | 0,14 p.p. | 0,00% | 2,15% | na direção contrária |
| salto do DPO (parte do v1) | 2% | 25.621 | 4.800 | 10,16% | 9,78% | -0,39 p.p. | [-0,49 p.p.; -0,29 p.p.] | 0,20 p.p. | 0,00% | 3,80% | na direção contrária |
| salto do DPO (parte do v1) | 5% | 25.621 | 4.800 | 10,16% | 9,36% | -0,80 p.p. | [-0,95 p.p.; -0,65 p.p.] | 0,30 p.p. | 0,00% | 7,91% | na direção contrária |
| salto do DPO (parte do v1) | 10% | 25.621 | 4.800 | 10,16% | 8,99% | -1,17 p.p. | [-1,35 p.p.; -0,99 p.p.] | 0,36 p.p. | 0,00% | 11,52% | na direção contrária |
| juro implícito (parte do v1) | 1% | 9.036 | 2.056 | 14,33% | 14,33% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | 0,00% | 0,00% | sem diferença distinguível |
| juro implícito (parte do v1) | 2% | 9.036 | 2.056 | 14,33% | 14,33% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | 0,00% | 0,00% | sem diferença distinguível |
| juro implícito (parte do v1) | 5% | 9.036 | 2.056 | 14,33% | 14,33% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | 0,00% | 0,00% | sem diferença distinguível |
| juro implícito (parte do v1) | 10% | 9.036 | 2.056 | 14,33% | 14,33% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | 0,00% | 0,00% | sem diferença distinguível |
| C1 (decil superior) | 1% | 29.128 | 5.448 | 9,92% | 10,20% | +0,28 p.p. | [+0,21 p.p.; +0,35 p.p.] | 0,14 p.p. | 0,35% | 0,35% | sensível |
| C1 (decil superior) | 2% | 29.128 | 5.448 | 9,92% | 10,55% | +0,63 p.p. | [+0,52 p.p.; +0,73 p.p.] | 0,21 p.p. | 0,78% | 0,76% | sensível |
| C1 (decil superior) | 5% | 29.128 | 5.448 | 9,92% | 12,07% | +2,16 p.p. | [+1,96 p.p.; +2,36 p.p.] | 0,40 p.p. | 2,58% | 1,70% | sensível |
| C1 (decil superior) | 10% | 29.128 | 5.448 | 9,92% | 19,69% | +9,77 p.p. | [+9,30 p.p.; +10,24 p.p.] | 0,94 p.p. | 11,16% | 2,80% | sensível |
| R2a | 1% | 25.622 | 4.798 | 12,04% | 11,77% | -0,27 p.p. | [-0,34 p.p.; -0,19 p.p.] | 0,14 p.p. | 0,00% | 2,20% | na direção contrária |
| R2a | 2% | 25.622 | 4.798 | 12,04% | 11,56% | -0,48 p.p. | [-0,57 p.p.; -0,38 p.p.] | 0,20 p.p. | 0,00% | 3,96% | na direção contrária |
| R2a | 5% | 25.622 | 4.798 | 12,04% | 11,11% | -0,92 p.p. | [-1,07 p.p.; -0,78 p.p.] | 0,29 p.p. | 0,00% | 7,68% | na direção contrária |
| R2a | 10% | 25.622 | 4.798 | 12,04% | 10,66% | -1,37 p.p. | [-1,56 p.p.; -1,19 p.p.] | 0,38 p.p. | 0,00% | 11,41% | na direção contrária |
| R2b | 1% | 25.535 | 4.810 | 11,45% | 11,45% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | 0,00% | 0,00% | sem diferença distinguível |
| R2b | 2% | 25.535 | 4.810 | 11,45% | 11,45% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | 0,00% | 0,00% | sem diferença distinguível |
| R2b | 5% | 25.535 | 4.810 | 11,45% | 11,45% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | 0,00% | 0,00% | sem diferença distinguível |
| R2b | 10% | 25.535 | 4.810 | 11,45% | 11,45% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | 0,00% | 0,00% | sem diferença distinguível |
| R4 | 1% | 16.749 | 3.519 | 11,28% | 11,28% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | 0,00% | 0,00% | sem diferença distinguível |
| R4 | 2% | 16.749 | 3.519 | 11,28% | 11,28% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | 0,00% | 0,00% | sem diferença distinguível |
| R4 | 5% | 16.749 | 3.519 | 11,28% | 11,28% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | 0,00% | 0,00% | sem diferença distinguível |
| R4 | 10% | 16.749 | 3.519 | 11,28% | 11,28% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | 0,00% | 0,00% | sem diferença distinguível |

### Receita pelos recebíveis

| Sinal | Tamanho | Empresa-anos | Companhias | Antes | Depois | Diferença | Intervalo de 95% | Largura | Entram | Saem | Leitura |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v1 (alerta) | 1% | 30.822 | 5.309 | 13,03% | 13,65% | +0,62 p.p. | [+0,48 p.p.; +0,76 p.p.] | 0,28 p.p. | 0,75% | 0,22% | sensível |
| v1 (alerta) | 2% | 30.822 | 5.309 | 13,03% | 14,55% | +1,52 p.p. | [+1,28 p.p.; +1,77 p.p.] | 0,49 p.p. | 1,81% | 0,37% | sensível |
| v1 (alerta) | 5% | 30.822 | 5.309 | 13,03% | 19,25% | +6,22 p.p. | [+5,66 p.p.; +6,78 p.p.] | 1,13 p.p. | 7,20% | 0,32% | sensível |
| v1 (alerta) | 10% | 30.822 | 5.309 | 13,03% | 29,65% | +16,62 p.p. | [+15,59 p.p.; +17,65 p.p.] | 2,06 p.p. | 19,13% | 0,17% | sensível |
| M-score (parte do v1) | 1% | 8.406 | 1.490 | 6,66% | 9,26% | +2,59 p.p. | [+2,05 p.p.; +3,13 p.p.] | 1,08 p.p. | 2,92% | 1,96% | sensível |
| M-score (parte do v1) | 2% | 8.406 | 1.490 | 6,66% | 12,84% | +6,17 p.p. | [+5,29 p.p.; +7,06 p.p.] | 1,77 p.p. | 6,83% | 3,04% | sensível |
| M-score (parte do v1) | 5% | 8.406 | 1.490 | 6,66% | 31,30% | +24,64 p.p. | [+22,87 p.p.; +26,41 p.p.] | 3,54 p.p. | 26,56% | 2,32% | sensível |
| M-score (parte do v1) | 10% | 8.406 | 1.490 | 6,66% | 71,58% | +64,92 p.p. | [+63,07 p.p.; +66,76 p.p.] | 3,69 p.p. | 69,64% | 1,25% | sensível |
| salto do DPO (parte do v1) | 1% | 26.600 | 4.618 | 8,96% | 8,96% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | 0,00% | 0,00% | sem diferença distinguível |
| salto do DPO (parte do v1) | 2% | 26.600 | 4.618 | 8,96% | 8,96% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | 0,00% | 0,00% | sem diferença distinguível |
| salto do DPO (parte do v1) | 5% | 26.600 | 4.618 | 8,96% | 8,96% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | 0,00% | 0,00% | sem diferença distinguível |
| salto do DPO (parte do v1) | 10% | 26.600 | 4.618 | 8,96% | 8,96% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | 0,00% | 0,00% | sem diferença distinguível |
| juro implícito (parte do v1) | 1% | 9.983 | 2.128 | 13,05% | 13,05% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | 0,00% | 0,00% | sem diferença distinguível |
| juro implícito (parte do v1) | 2% | 9.983 | 2.128 | 13,05% | 13,05% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | 0,00% | 0,00% | sem diferença distinguível |
| juro implícito (parte do v1) | 5% | 9.983 | 2.128 | 13,05% | 13,05% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | 0,00% | 0,00% | sem diferença distinguível |
| juro implícito (parte do v1) | 10% | 9.983 | 2.128 | 13,05% | 13,05% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | 0,00% | 0,00% | sem diferença distinguível |
| C1 (decil superior) | 1% | 30.814 | 5.306 | 9,32% | 12,72% | +3,40 p.p. | [+3,05 p.p.; +3,74 p.p.] | 0,69 p.p. | 3,75% | 0,03% | sensível |
| C1 (decil superior) | 2% | 30.814 | 5.306 | 9,32% | 16,64% | +7,31 p.p. | [+6,77 p.p.; +7,86 p.p.] | 1,09 p.p. | 8,07% | 0,03% | sensível |
| C1 (decil superior) | 5% | 30.814 | 5.306 | 9,32% | 27,58% | +18,25 p.p. | [+17,36 p.p.; +19,15 p.p.] | 1,79 p.p. | 20,13% | 0,03% | sensível |
| C1 (decil superior) | 10% | 30.814 | 5.306 | 9,32% | 44,17% | +34,85 p.p. | [+33,80 p.p.; +35,90 p.p.] | 2,09 p.p. | 38,45% | 0,10% | sensível |
| R2a | 1% | 26.602 | 4.618 | 9,81% | 9,76% | -0,05 p.p. | [-0,08 p.p.; -0,02 p.p.] | 0,06 p.p. | 0,00% | 0,50% | na direção contrária |
| R2a | 2% | 26.602 | 4.618 | 9,81% | 9,73% | -0,08 p.p. | [-0,12 p.p.; -0,05 p.p.] | 0,07 p.p. | 0,00% | 0,84% | na direção contrária |
| R2a | 5% | 26.602 | 4.618 | 9,81% | 9,61% | -0,20 p.p. | [-0,25 p.p.; -0,14 p.p.] | 0,11 p.p. | 0,00% | 2,03% | na direção contrária |
| R2a | 10% | 26.602 | 4.618 | 9,81% | 9,42% | -0,39 p.p. | [-0,46 p.p.; -0,31 p.p.] | 0,15 p.p. | 0,00% | 3,95% | na direção contrária |
| R2b | 1% | 30.585 | 5.248 | 10,76% | 8,12% | -2,64 p.p. | [-2,83 p.p.; -2,45 p.p.] | 0,38 p.p. | 0,04% | 24,85% | na direção contrária |
| R2b | 2% | 30.585 | 5.248 | 10,76% | 6,61% | -4,15 p.p. | [-4,39 p.p.; -3,91 p.p.] | 0,48 p.p. | 0,05% | 38,97% | na direção contrária |
| R2b | 5% | 30.585 | 5.248 | 10,76% | 4,14% | -6,62 p.p. | [-6,94 p.p.; -6,31 p.p.] | 0,63 p.p. | 0,07% | 62,09% | na direção contrária |
| R2b | 10% | 30.585 | 5.248 | 10,76% | 2,55% | -8,21 p.p. | [-8,58 p.p.; -7,85 p.p.] | 0,74 p.p. | 0,10% | 77,10% | na direção contrária |
| R4 | 1% | 18.385 | 3.625 | 10,90% | 10,83% | -0,07 p.p. | [-0,10 p.p.; -0,03 p.p.] | 0,07 p.p. | 0,00% | 0,60% | na direção contrária |
| R4 | 2% | 18.385 | 3.625 | 10,90% | 10,73% | -0,17 p.p. | [-0,23 p.p.; -0,11 p.p.] | 0,12 p.p. | 0,00% | 1,55% | na direção contrária |
| R4 | 5% | 18.385 | 3.625 | 10,90% | 10,40% | -0,50 p.p. | [-0,60 p.p.; -0,40 p.p.] | 0,21 p.p. | 0,00% | 4,59% | na direção contrária |
| R4 | 10% | 18.385 | 3.625 | 10,90% | 9,77% | -1,13 p.p. | [-1,29 p.p.; -0,96 p.p.] | 0,33 p.p. | 0,00% | 10,33% | na direção contrária |

### Margem

| Sinal | Tamanho | Empresa-anos | Companhias | Antes | Depois | Diferença | Intervalo de 95% | Largura | Entram | Saem | Leitura |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v1 (alerta) | 1% | 14.220 | 1.652 | 6,74% | 86,55% | +79,80 p.p. | [+78,31 p.p.; +81,29 p.p.] | 2,98 p.p. | 86,07% | 6,88% | sensível |
| v1 (alerta) | 2% | 14.220 | 1.652 | 6,74% | 96,34% | +89,60 p.p. | [+88,58 p.p.; +90,62 p.p.] | 2,04 p.p. | 96,61% | 7,40% | sensível |
| v1 (alerta) | 5% | 14.220 | 1.652 | 6,74% | 98,00% | +91,25 p.p. | [+90,33 p.p.; +92,17 p.p.] | 1,84 p.p. | 98,39% | 7,51% | sensível |
| v1 (alerta) | 10% | 14.220 | 1.652 | 6,74% | 98,14% | +91,39 p.p. | [+90,48 p.p.; +92,31 p.p.] | 1,83 p.p. | 98,57% | 7,82% | sensível |
| M-score (parte do v1) | 1% | 5.626 | 788 | 4,37% | 71,56% | +67,19 p.p. | [+64,46 p.p.; +69,91 p.p.] | 5,45 p.p. | 70,26% | 0,00% | sensível |
| M-score (parte do v1) | 2% | 5.626 | 788 | 4,37% | 93,97% | +89,60 p.p. | [+88,29 p.p.; +90,91 p.p.] | 2,62 p.p. | 93,72% | 0,41% | sensível |
| M-score (parte do v1) | 5% | 5.626 | 788 | 4,37% | 99,68% | +95,31 p.p. | [+94,62 p.p.; +96,00 p.p.] | 1,38 p.p. | 99,67% | 0,00% | sensível |
| M-score (parte do v1) | 10% | 5.626 | 788 | 4,37% | 99,96% | +95,59 p.p. | [+94,95 p.p.; +96,24 p.p.] | 1,29 p.p. | 99,96% | 0,00% | sensível |
| salto do DPO (parte do v1) | 1% | 14.202 | 1.650 | 3,13% | 83,85% | +80,71 p.p. | [+79,11 p.p.; +82,32 p.p.] | 3,20 p.p. | 83,90% | 17,75% | sensível |
| salto do DPO (parte do v1) | 2% | 14.202 | 1.650 | 3,13% | 95,46% | +92,33 p.p. | [+91,30 p.p.; +93,35 p.p.] | 2,05 p.p. | 95,94% | 19,33% | sensível |
| salto do DPO (parte do v1) | 5% | 14.202 | 1.650 | 3,13% | 97,63% | +94,50 p.p. | [+93,63 p.p.; +95,37 p.p.] | 1,75 p.p. | 98,22% | 20,45% | sensível |
| salto do DPO (parte do v1) | 10% | 14.202 | 1.650 | 3,13% | 97,85% | +94,71 p.p. | [+93,86 p.p.; +95,57 p.p.] | 1,71 p.p. | 98,46% | 21,12% | sensível |
| juro implícito (parte do v1) | 1% | 4.477 | 792 | 7,15% | 7,15% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | 0,00% | 0,00% | sem diferença distinguível |
| juro implícito (parte do v1) | 2% | 4.477 | 792 | 7,15% | 7,15% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | 0,00% | 0,00% | sem diferença distinguível |
| juro implícito (parte do v1) | 5% | 4.477 | 792 | 7,15% | 7,15% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | 0,00% | 0,00% | sem diferença distinguível |
| juro implícito (parte do v1) | 10% | 4.477 | 792 | 7,15% | 7,15% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | 0,00% | 0,00% | sem diferença distinguível |
| C1 (decil superior) | 1% | 14.220 | 1.652 | 4,14% | 53,84% | +49,70 p.p. | [+47,57 p.p.; +51,83 p.p.] | 4,26 p.p. | 52,04% | 4,41% | sensível |
| C1 (decil superior) | 2% | 14.220 | 1.652 | 4,14% | 77,27% | +73,13 p.p. | [+71,40 p.p.; +74,86 p.p.] | 3,46 p.p. | 76,38% | 2,04% | sensível |
| C1 (decil superior) | 5% | 14.220 | 1.652 | 4,14% | 95,56% | +91,41 p.p. | [+90,55 p.p.; +92,28 p.p.] | 1,73 p.p. | 95,42% | 1,36% | sensível |
| C1 (decil superior) | 10% | 14.220 | 1.652 | 4,14% | 98,85% | +94,70 p.p. | [+94,12 p.p.; +95,29 p.p.] | 1,17 p.p. | 98,84% | 1,02% | sensível |
| R2a | 1% | 14.203 | 1.650 | 5,41% | 83,95% | +78,54 p.p. | [+77,10 p.p.; +79,98 p.p.] | 2,88 p.p. | 83,19% | 2,86% | sensível |
| R2a | 2% | 14.203 | 1.650 | 5,41% | 92,71% | +87,31 p.p. | [+86,28 p.p.; +88,33 p.p.] | 2,06 p.p. | 92,47% | 2,99% | sensível |
| R2a | 5% | 14.203 | 1.650 | 5,41% | 96,37% | +90,97 p.p. | [+90,14 p.p.; +91,79 p.p.] | 1,64 p.p. | 96,35% | 3,12% | sensível |
| R2a | 10% | 14.203 | 1.650 | 5,41% | 97,15% | +91,74 p.p. | [+90,97 p.p.; +92,51 p.p.] | 1,53 p.p. | 97,17% | 3,26% | sensível |
| R2b | 1% | 14.192 | 1.650 | 7,73% | 0,55% | -7,18 p.p. | [-7,71 p.p.; -6,65 p.p.] | 1,06 p.p. | 0,02% | 93,16% | na direção contrária |
| R2b | 2% | 14.192 | 1.650 | 7,73% | 0,35% | -7,38 p.p. | [-7,92 p.p.; -6,83 p.p.] | 1,09 p.p. | 0,05% | 96,08% | na direção contrária |
| R2b | 5% | 14.192 | 1.650 | 7,73% | 0,17% | -7,56 p.p. | [-8,12 p.p.; -7,01 p.p.] | 1,11 p.p. | 0,05% | 98,45% | na direção contrária |
| R2b | 10% | 14.192 | 1.650 | 7,73% | 0,16% | -7,57 p.p. | [-8,13 p.p.; -7,02 p.p.] | 1,12 p.p. | 0,06% | 98,72% | na direção contrária |
| R4 | 1% | 9.225 | 1.276 | 8,04% | 5,96% | -2,08 p.p. | [-2,44 p.p.; -1,72 p.p.] | 0,72 p.p. | 0,00% | 25,88% | na direção contrária |
| R4 | 2% | 9.225 | 1.276 | 8,04% | 4,90% | -3,14 p.p. | [-3,62 p.p.; -2,67 p.p.] | 0,95 p.p. | 0,00% | 39,08% | na direção contrária |
| R4 | 5% | 9.225 | 1.276 | 8,04% | 3,15% | -4,89 p.p. | [-5,51 p.p.; -4,26 p.p.] | 1,25 p.p. | 0,00% | 60,78% | na direção contrária |
| R4 | 10% | 9.225 | 1.276 | 8,04% | 1,91% | -6,14 p.p. | [-6,84 p.p.; -5,43 p.p.] | 1,42 p.p. | 0,00% | 76,28% | na direção contrária |

## A margem no recorte G ≤ receita em t (recorte)

Ao lado da medida principal da margem, sem teto para G (a do livro), as mesmas medidas e a mesma leitura nas elegíveis da margem com a receita fictícia G no máximo igual à receita entregue em t, julgado em cada tamanho. É um recorte: não substitui a medida principal.

| Sinal | Tamanho | Empresa-anos | Companhias | Antes | Depois | Diferença | Intervalo de 95% | Largura | Entram | Saem | Leitura |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v1 (alerta) | 1% | 13.304 | 1.574 | 6,46% | 85,81% | +79,35 p.p. | [+77,81 p.p.; +80,90 p.p.] | 3,09 p.p. | 85,30% | 6,75% | sensível |
| v1 (alerta) | 2% | 12.169 | 1.455 | 6,30% | 96,21% | +89,91 p.p. | [+88,82 p.p.; +91,00 p.p.] | 2,18 p.p. | 96,41% | 6,78% | sensível |
| v1 (alerta) | 5% | 8.071 | 1.074 | 5,91% | 98,04% | +92,13 p.p. | [+90,97 p.p.; +93,29 p.p.] | 2,32 p.p. | 98,34% | 6,71% | sensível |
| v1 (alerta) | 10% | 3.083 | 535 | 6,33% | 97,63% | +91,31 p.p. | [+89,26 p.p.; +93,36 p.p.] | 4,10 p.p. | 98,06% | 8,72% | sensível |
| M-score (parte do v1) | 1% | 5.327 | 748 | 4,28% | 70,00% | +65,72 p.p. | [+62,91 p.p.; +68,53 p.p.] | 5,62 p.p. | 68,66% | 0,00% | sensível |
| M-score (parte do v1) | 2% | 4.912 | 699 | 4,09% | 93,16% | +89,07 p.p. | [+87,58 p.p.; +90,55 p.p.] | 2,97 p.p. | 92,87% | 0,00% | sensível |
| M-score (parte do v1) | 5% | 3.240 | 518 | 4,14% | 99,57% | +95,43 p.p. | [+94,51 p.p.; +96,36 p.p.] | 1,85 p.p. | 99,55% | 0,00% | sensível |
| M-score (parte do v1) | 10% | 1.013 | 213 | 5,53% | 99,80% | +94,27 p.p. | [+92,41 p.p.; +96,14 p.p.] | 3,73 p.p. | 99,79% | 0,00% | sensível |
| salto do DPO (parte do v1) | 1% | 13.290 | 1.572 | 2,98% | 82,98% | +80,00 p.p. | [+78,37 p.p.; +81,63 p.p.] | 3,25 p.p. | 82,95% | 16,16% | sensível |
| salto do DPO (parte do v1) | 2% | 12.158 | 1.454 | 2,96% | 95,25% | +92,28 p.p. | [+91,21 p.p.; +93,36 p.p.] | 2,15 p.p. | 95,61% | 16,67% | sensível |
| salto do DPO (parte do v1) | 5% | 8.064 | 1.073 | 2,60% | 97,71% | +95,10 p.p. | [+94,01 p.p.; +96,19 p.p.] | 2,18 p.p. | 98,12% | 17,62% | sensível |
| salto do DPO (parte do v1) | 10% | 3.080 | 535 | 2,92% | 97,27% | +94,35 p.p. | [+92,42 p.p.; +96,28 p.p.] | 3,86 p.p. | 97,79% | 20,00% | sensível |
| juro implícito (parte do v1) | 1% | 4.179 | 743 | 6,68% | 6,68% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | 0,00% | 0,00% | sem diferença distinguível |
| juro implícito (parte do v1) | 2% | 3.806 | 686 | 6,44% | 6,44% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | 0,00% | 0,00% | sem diferença distinguível |
| juro implícito (parte do v1) | 5% | 2.472 | 485 | 6,35% | 6,35% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | 0,00% | 0,00% | sem diferença distinguível |
| juro implícito (parte do v1) | 10% | 705 | 196 | 7,66% | 7,66% | +0,00 p.p. | [+0,00 p.p.; +0,00 p.p.] | 0,00 p.p. | 0,00% | 0,00% | sem diferença distinguível |
| C1 (decil superior) | 1% | 13.304 | 1.574 | 3,93% | 50,76% | +46,83 p.p. | [+44,65 p.p.; +49,01 p.p.] | 4,36 p.p. | 48,95% | 4,97% | sensível |
| C1 (decil superior) | 2% | 12.169 | 1.455 | 3,86% | 73,63% | +69,77 p.p. | [+67,82 p.p.; +71,71 p.p.] | 3,89 p.p. | 72,67% | 2,55% | sensível |
| C1 (decil superior) | 5% | 8.071 | 1.074 | 3,59% | 92,86% | +89,27 p.p. | [+87,99 p.p.; +90,55 p.p.] | 2,55 p.p. | 92,67% | 2,07% | sensível |
| C1 (decil superior) | 10% | 3.083 | 535 | 4,48% | 97,47% | +92,99 p.p. | [+91,62 p.p.; +94,37 p.p.] | 2,74 p.p. | 97,42% | 1,45% | sensível |
| R2a | 1% | 13.291 | 1.572 | 5,23% | 83,14% | +77,91 p.p. | [+76,42 p.p.; +79,40 p.p.] | 2,98 p.p. | 82,34% | 2,30% | sensível |
| R2a | 2% | 12.159 | 1.454 | 5,08% | 92,11% | +87,03 p.p. | [+85,91 p.p.; +88,15 p.p.] | 2,23 p.p. | 91,82% | 2,43% | sensível |
| R2a | 5% | 8.064 | 1.073 | 4,79% | 96,02% | +91,23 p.p. | [+90,15 p.p.; +92,31 p.p.] | 2,16 p.p. | 95,92% | 2,07% | sensível |
| R2a | 10% | 3.080 | 535 | 4,77% | 96,20% | +91,43 p.p. | [+89,62 p.p.; +93,24 p.p.] | 3,62 p.p. | 96,18% | 3,40% | sensível |
| R2b | 1% | 13.281 | 1.572 | 7,70% | 0,58% | -7,12 p.p. | [-7,66 p.p.; -6,58 p.p.] | 1,08 p.p. | 0,02% | 92,67% | na direção contrária |
| R2b | 2% | 12.151 | 1.453 | 7,53% | 0,39% | -7,14 p.p. | [-7,73 p.p.; -6,55 p.p.] | 1,18 p.p. | 0,05% | 95,52% | na direção contrária |
| R2b | 5% | 8.061 | 1.072 | 7,63% | 0,21% | -7,42 p.p. | [-8,15 p.p.; -6,69 p.p.] | 1,46 p.p. | 0,04% | 97,72% | na direção contrária |
| R2b | 10% | 3.077 | 533 | 7,86% | 0,23% | -7,64 p.p. | [-8,86 p.p.; -6,42 p.p.] | 2,44 p.p. | 0,00% | 97,11% | na direção contrária |
| R4 | 1% | 8.715 | 1.208 | 7,75% | 6,04% | -1,71 p.p. | [-2,01 p.p.; -1,41 p.p.] | 0,61 p.p. | 0,00% | 22,07% | na direção contrária |
| R4 | 2% | 8.035 | 1.118 | 7,38% | 5,07% | -2,31 p.p. | [-2,68 p.p.; -1,95 p.p.] | 0,74 p.p. | 0,00% | 31,37% | na direção contrária |
| R4 | 5% | 5.436 | 839 | 6,90% | 3,77% | -3,13 p.p. | [-3,67 p.p.; -2,58 p.p.] | 1,09 p.p. | 0,00% | 45,33% | na direção contrária |
| R4 | 10% | 2.112 | 409 | 5,92% | 2,37% | -3,55 p.p. | [-4,66 p.p.; -2,44 p.p.] | 2,21 p.p. | 0,00% | 60,00% | na direção contrária |

Quantas elegíveis da margem ficam no recorte, por exercício (no recorte / elegíveis):

| Exercício | 1% | 2% | 5% | 10% |
| --- | --- | --- | --- | --- |
| 2011 | 801 / 856 | 748 / 856 | 554 / 856 | 246 / 856 |
| 2012 | 981 / 1.048 | 918 / 1.048 | 666 / 1.048 | 285 / 1.048 |
| 2013 | 1.022 / 1.100 | 952 / 1.100 | 669 / 1.100 | 279 / 1.100 |
| 2014 | 1.059 / 1.126 | 967 / 1.126 | 683 / 1.126 | 276 / 1.126 |
| 2015 | 1.045 / 1.119 | 954 / 1.119 | 658 / 1.119 | 243 / 1.119 |
| 2016 | 984 / 1.054 | 898 / 1.054 | 593 / 1.054 | 230 / 1.054 |
| 2017 | 1.000 / 1.073 | 906 / 1.073 | 607 / 1.073 | 241 / 1.073 |
| 2018 | 1.008 / 1.073 | 921 / 1.073 | 610 / 1.073 | 237 / 1.073 |
| 2019 | 970 / 1.046 | 891 / 1.046 | 573 / 1.046 | 212 / 1.046 |
| 2020 | 959 / 1.027 | 852 / 1.027 | 521 / 1.027 | 183 / 1.027 |
| 2021 | 930 / 993 | 847 / 993 | 518 / 993 | 193 / 993 |
| 2022 | 879 / 943 | 800 / 943 | 501 / 943 | 170 / 943 |
| 2023 | 849 / 901 | 778 / 901 | 478 / 901 | 154 / 901 |
| 2024 | 818 / 862 | 738 / 862 | 440 / 862 | 134 / 862 |

## As três mecânicas nas mesmas empresa-anos (interseção)

As elegíveis das três mecânicas: 12.061 empresa-anos de 1.544 companhias. Para cada sinal e tamanho, só as medidas nas três; a diferença (depois − antes) e o intervalo de 95% de cada mecânica.

| Sinal | Tamanho | despesa pelo passivo circulante | receita pelos recebíveis | margem |
| --- | --- | --- | --- | --- |
| v1 (alerta) | 1% | -0,02 p.p. [-0,13 p.p.; +0,09 p.p.] | +0,71 p.p. [+0,47 p.p.; +0,96 p.p.] | +79,72 p.p. [+78,17 p.p.; +81,27 p.p.] |
| v1 (alerta) | 2% | +0,02 p.p. [-0,13 p.p.; +0,18 p.p.] | +1,97 p.p. [+1,49 p.p.; +2,44 p.p.] | +89,88 p.p. [+88,86 p.p.; +90,90 p.p.] |
| v1 (alerta) | 5% | +0,69 p.p. [+0,44 p.p.; +0,93 p.p.] | +8,56 p.p. [+7,53 p.p.; +9,59 p.p.] | +91,47 p.p. [+90,55 p.p.; +92,38 p.p.] |
| v1 (alerta) | 10% | +4,11 p.p. [+3,62 p.p.; +4,60 p.p.] | +26,78 p.p. [+24,88 p.p.; +28,68 p.p.] | +91,60 p.p. [+90,69 p.p.; +92,51 p.p.] |
| M-score (parte do v1) | 1% | +0,34 p.p. [+0,18 p.p.; +0,50 p.p.] | +1,89 p.p. [+1,27 p.p.; +2,50 p.p.] | +66,23 p.p. [+63,37 p.p.; +69,09 p.p.] |
| M-score (parte do v1) | 2% | +0,68 p.p. [+0,44 p.p.; +0,91 p.p.] | +4,98 p.p. [+3,85 p.p.; +6,11 p.p.] | +89,06 p.p. [+87,61 p.p.; +90,51 p.p.] |
| M-score (parte do v1) | 5% | +2,64 p.p. [+2,19 p.p.; +3,10 p.p.] | +21,42 p.p. [+19,15 p.p.; +23,69 p.p.] | +95,08 p.p. [+94,33 p.p.; +95,82 p.p.] |
| M-score (parte do v1) | 10% | +11,24 p.p. [+10,30 p.p.; +12,17 p.p.] | +66,37 p.p. [+64,04 p.p.; +68,69 p.p.] | +95,39 p.p. [+94,70 p.p.; +96,09 p.p.] |
| salto do DPO (parte do v1) | 1% | -0,15 p.p. [-0,23 p.p.; -0,06 p.p.] | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] | +80,77 p.p. [+79,12 p.p.; +82,41 p.p.] |
| salto do DPO (parte do v1) | 2% | -0,24 p.p. [-0,36 p.p.; -0,12 p.p.] | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] | +92,91 p.p. [+91,90 p.p.; +93,92 p.p.] |
| salto do DPO (parte do v1) | 5% | -0,37 p.p. [-0,52 p.p.; -0,21 p.p.] | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] | +95,04 p.p. [+94,22 p.p.; +95,87 p.p.] |
| salto do DPO (parte do v1) | 10% | -0,42 p.p. [-0,58 p.p.; -0,25 p.p.] | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] | +95,26 p.p. [+94,46 p.p.; +96,06 p.p.] |
| juro implícito (parte do v1) | 1% | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] |
| juro implícito (parte do v1) | 2% | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] |
| juro implícito (parte do v1) | 5% | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] |
| juro implícito (parte do v1) | 10% | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] |
| C1 (decil superior) | 1% | +0,26 p.p. [+0,16 p.p.; +0,35 p.p.] | +2,06 p.p. [+1,56 p.p.; +2,55 p.p.] | +48,62 p.p. [+46,30 p.p.; +50,94 p.p.] |
| C1 (decil superior) | 2% | +0,66 p.p. [+0,50 p.p.; +0,81 p.p.] | +4,80 p.p. [+3,99 p.p.; +5,61 p.p.] | +72,65 p.p. [+70,78 p.p.; +74,51 p.p.] |
| C1 (decil superior) | 5% | +2,26 p.p. [+1,95 p.p.; +2,58 p.p.] | +13,56 p.p. [+12,13 p.p.; +15,00 p.p.] | +91,58 p.p. [+90,65 p.p.; +92,51 p.p.] |
| C1 (decil superior) | 10% | +12,40 p.p. [+11,59 p.p.; +13,20 p.p.] | +31,03 p.p. [+29,26 p.p.; +32,81 p.p.] | +95,00 p.p. [+94,40 p.p.; +95,60 p.p.] |
| R2a | 1% | -0,27 p.p. [-0,38 p.p.; -0,15 p.p.] | -0,06 p.p. [-0,11 p.p.; -0,01 p.p.] | +79,56 p.p. [+78,15 p.p.; +80,96 p.p.] |
| R2a | 2% | -0,37 p.p. [-0,50 p.p.; -0,23 p.p.] | -0,10 p.p. [-0,16 p.p.; -0,04 p.p.] | +87,59 p.p. [+86,58 p.p.; +88,60 p.p.] |
| R2a | 5% | -0,63 p.p. [-0,82 p.p.; -0,45 p.p.] | -0,23 p.p. [-0,32 p.p.; -0,14 p.p.] | +91,00 p.p. [+90,19 p.p.; +91,82 p.p.] |
| R2a | 10% | -0,76 p.p. [-0,96 p.p.; -0,55 p.p.] | -0,41 p.p. [-0,52 p.p.; -0,29 p.p.] | +91,60 p.p. [+90,82 p.p.; +92,38 p.p.] |
| R2b | 1% | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] | -2,57 p.p. [-2,89 p.p.; -2,26 p.p.] | -7,57 p.p. [-8,15 p.p.; -6,98 p.p.] |
| R2b | 2% | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] | -4,09 p.p. [-4,48 p.p.; -3,71 p.p.] | -7,76 p.p. [-8,36 p.p.; -7,16 p.p.] |
| R2b | 5% | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] | -5,97 p.p. [-6,45 p.p.; -5,49 p.p.] | -7,93 p.p. [-8,54 p.p.; -7,32 p.p.] |
| R2b | 10% | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] | -7,14 p.p. [-7,69 p.p.; -6,59 p.p.] | -7,93 p.p. [-8,54 p.p.; -7,32 p.p.] |
| R4 | 1% | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] | -0,05 p.p. [-0,10 p.p.; -0,00 p.p.] | -2,14 p.p. [-2,53 p.p.; -1,75 p.p.] |
| R4 | 2% | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] | -0,14 p.p. [-0,22 p.p.; -0,06 p.p.] | -3,08 p.p. [-3,57 p.p.; -2,58 p.p.] |
| R4 | 5% | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] | -0,38 p.p. [-0,51 p.p.; -0,24 p.p.] | -4,89 p.p. [-5,54 p.p.; -4,25 p.p.] |
| R4 | 10% | +0,00 p.p. [+0,00 p.p.; +0,00 p.p.] | -0,81 p.p. [-1,02 p.p.; -0,61 p.p.] | -6,16 p.p. [-6,89 p.p.; -5,43 p.p.] |

## A diferença do v1 por exercício

Só descrição: a menor e a maior diferença do alerta do v1 entre os exercícios, em cada mecânica e tamanho (exercícios com pelo menos 5 companhias).

| Mecânica | Tamanho | Menor | Maior |
| --- | --- | --- | --- |
| despesa pelo passivo circulante | 1% | -0,29 p.p. (2018) | +0,25 p.p. (2011) |
| despesa pelo passivo circulante | 2% | -0,38 p.p. (2018) | +0,40 p.p. (2011) |
| despesa pelo passivo circulante | 5% | -0,48 p.p. (2024) | +1,31 p.p. (2011) |
| despesa pelo passivo circulante | 10% | +0,00 p.p. (2024) | +4,47 p.p. (2022) |
| receita pelos recebíveis | 1% | +0,29 p.p. (2019) | +0,97 p.p. (2016) |
| receita pelos recebíveis | 2% | +1,03 p.p. (2015) | +2,27 p.p. (2022) |
| receita pelos recebíveis | 5% | +4,76 p.p. (2015) | +7,96 p.p. (2022) |
| receita pelos recebíveis | 10% | +13,50 p.p. (2020) | +19,99 p.p. (2017) |
| margem | 1% | +76,29 p.p. (2014) | +83,87 p.p. (2024) |
| margem | 2% | +87,98 p.p. (2012) | +92,11 p.p. (2024) |
| margem | 5% | +89,60 p.p. (2012) | +93,34 p.p. (2023) |
| margem | 10% | +89,73 p.p. (2013) | +93,34 p.p. (2023) |

## Fora da medida

Para cada sinal, as elegíveis sem o sinal antes da injeção e as que saem da medida porque o sinal (ou, no v1 e na C1, uma das partes) muda de calculável para não calculável, ou o contrário, depois.

| Mecânica | Sinal | Sem o sinal antes | Saem depois (1%) | Saem depois (2%) | Saem depois (5%) | Saem depois (10%) |
| --- | --- | --- | --- | --- | --- | --- |
| despesa pelo passivo circulante | v1 (alerta) | 0 | 0 | 0 | 0 | 0 |
| despesa pelo passivo circulante | M-score (parte do v1) | 21.666 | 0 | 0 | 0 | 0 |
| despesa pelo passivo circulante | salto do DPO (parte do v1) | 3.517 | 0 | 0 | 0 | 0 |
| despesa pelo passivo circulante | juro implícito (parte do v1) | 20.102 | 0 | 0 | 0 | 0 |
| despesa pelo passivo circulante | C1 (decil superior) | 10 | 0 | 0 | 0 | 0 |
| despesa pelo passivo circulante | R2a | 3.516 | 0 | 0 | 0 | 0 |
| despesa pelo passivo circulante | R2b | 3.603 | 0 | 0 | 0 | 0 |
| despesa pelo passivo circulante | R4 | 12.389 | 0 | 0 | 0 | 0 |
| receita pelos recebíveis | v1 (alerta) | 0 | 0 | 0 | 0 | 0 |
| receita pelos recebíveis | M-score (parte do v1) | 22.416 | 0 | 0 | 0 | 0 |
| receita pelos recebíveis | salto do DPO (parte do v1) | 4.222 | 0 | 0 | 0 | 0 |
| receita pelos recebíveis | juro implícito (parte do v1) | 20.839 | 0 | 0 | 0 | 0 |
| receita pelos recebíveis | C1 (decil superior) | 6 | menos de 5 | menos de 5 | menos de 5 | menos de 5 |
| receita pelos recebíveis | R2a | 4.220 | 0 | 0 | 0 | 0 |
| receita pelos recebíveis | R2b | 237 | 0 | 0 | 0 | 0 |
| receita pelos recebíveis | R4 | 12.437 | 0 | 0 | 0 | 0 |
| margem | v1 (alerta) | 0 | menos de 5 | menos de 5 | menos de 5 | menos de 5 |
| margem | M-score (parte do v1) | 8.595 | 0 | 0 | 0 | 0 |
| margem | salto do DPO (parte do v1) | 19 | 0 | 0 | 0 | 0 |
| margem | juro implícito (parte do v1) | 9.744 | 0 | 0 | 0 | 0 |
| margem | C1 (decil superior) | 0 | menos de 5 | menos de 5 | menos de 5 | menos de 5 |
| margem | R2a | 18 | 0 | 0 | 0 | 0 |
| margem | R2b | 29 | 0 | 0 | 0 | 0 |
| margem | R4 | 4.996 | 0 | 0 | 0 | 0 |

## O tamanho da mudança em cada sinal

A mediana e os percentis 10 e 90 da variação do valor (depois − antes), na unidade de cada sinal; na C1, a variação do percentil (0 a 100).

| Mecânica | Tamanho | Valor | Empresa-anos | Mediana | P10 | P90 |
| --- | --- | --- | --- | --- | --- | --- |
| despesa pelo passivo circulante | 1% | M-score | 7.472 | 0,0521 | 0,0411 | 0,0618 |
| despesa pelo passivo circulante | 1% | salto do DPO (dias) | 25.621 | 0,0000 | -0,8198 | 0,0000 |
| despesa pelo passivo circulante | 1% | percentil da C1 | 29.128 | 0,0000 | 0,0000 | 5,9338 |
| despesa pelo passivo circulante | 1% | R2a | 25.622 | 0,0000 | -0,0029 | 0,0000 |
| despesa pelo passivo circulante | 1% | R2b | 25.535 | 0,0000 | 0,0000 | 0,0000 |
| despesa pelo passivo circulante | 1% | R4 | 16.749 | 0,0000 | 0,0000 | 0,0000 |
| despesa pelo passivo circulante | 2% | M-score | 7.472 | 0,1043 | 0,0821 | 0,1237 |
| despesa pelo passivo circulante | 2% | salto do DPO (dias) | 25.621 | 0,0000 | -1,6396 | 0,0000 |
| despesa pelo passivo circulante | 2% | percentil da C1 | 29.128 | 0,0000 | 0,0000 | 11,5253 |
| despesa pelo passivo circulante | 2% | R2a | 25.622 | 0,0000 | -0,0057 | 0,0000 |
| despesa pelo passivo circulante | 2% | R2b | 25.535 | 0,0000 | 0,0000 | 0,0000 |
| despesa pelo passivo circulante | 2% | R4 | 16.749 | 0,0000 | 0,0000 | 0,0000 |
| despesa pelo passivo circulante | 5% | M-score | 7.472 | 0,2607 | 0,2054 | 0,3092 |
| despesa pelo passivo circulante | 5% | salto do DPO (dias) | 25.621 | 0,0000 | -4,0989 | 0,0000 |
| despesa pelo passivo circulante | 5% | percentil da C1 | 29.128 | 2,8148 | 0,0000 | 25,0016 |
| despesa pelo passivo circulante | 5% | R2a | 25.622 | 0,0000 | -0,0144 | 0,0000 |
| despesa pelo passivo circulante | 5% | R2b | 25.535 | 0,0000 | 0,0000 | 0,0000 |
| despesa pelo passivo circulante | 5% | R4 | 16.749 | 0,0000 | 0,0000 | 0,0000 |
| despesa pelo passivo circulante | 10% | M-score | 7.472 | 0,5215 | 0,4107 | 0,6184 |
| despesa pelo passivo circulante | 10% | salto do DPO (dias) | 25.621 | 0,0000 | -8,1978 | 0,0000 |
| despesa pelo passivo circulante | 10% | percentil da C1 | 29.128 | 9,2496 | 0,0000 | 38,8553 |
| despesa pelo passivo circulante | 10% | R2a | 25.622 | 0,0000 | -0,0287 | 0,0000 |
| despesa pelo passivo circulante | 10% | R2b | 25.535 | 0,0000 | 0,0000 | 0,0000 |
| despesa pelo passivo circulante | 10% | R4 | 16.749 | 0,0000 | 0,0000 | 0,0000 |
| receita pelos recebíveis | 1% | M-score | 8.406 | 0,1101 | 0,0631 | 0,2976 |
| receita pelos recebíveis | 1% | salto do DPO (dias) | 26.600 | 0,0000 | 0,0000 | 0,0000 |
| receita pelos recebíveis | 1% | percentil da C1 | 30.814 | 3,2680 | 0,0000 | 17,6547 |
| receita pelos recebíveis | 1% | R2a | 26.602 | 0,0000 | -0,0002 | 0,0002 |
| receita pelos recebíveis | 1% | R2b | 30.585 | -0,0084 | -0,0099 | -0,0062 |
| receita pelos recebíveis | 1% | R4 | 18.385 | -0,0001 | -0,0011 | 0,0000 |
| receita pelos recebíveis | 2% | M-score | 8.406 | 0,2191 | 0,1264 | 0,5897 |
| receita pelos recebíveis | 2% | salto do DPO (dias) | 26.600 | 0,0000 | 0,0000 | 0,0000 |
| receita pelos recebíveis | 2% | percentil da C1 | 30.814 | 6,6216 | 0,0000 | 27,8065 |
| receita pelos recebíveis | 2% | R2a | 26.602 | 0,0000 | -0,0003 | 0,0004 |
| receita pelos recebíveis | 2% | R2b | 30.585 | -0,0167 | -0,0196 | -0,0123 |
| receita pelos recebíveis | 2% | R4 | 18.385 | -0,0003 | -0,0022 | 0,0000 |
| receita pelos recebíveis | 5% | M-score | 8.406 | 0,5397 | 0,3197 | 1,4342 |
| receita pelos recebíveis | 5% | salto do DPO (dias) | 26.600 | 0,0000 | 0,0000 | 0,0000 |
| receita pelos recebíveis | 5% | percentil da C1 | 30.814 | 13,1505 | 0,2217 | 41,1280 |
| receita pelos recebíveis | 5% | R2a | 26.602 | 0,0000 | -0,0008 | 0,0009 |
| receita pelos recebíveis | 5% | R2b | 30.585 | -0,0411 | -0,0483 | -0,0303 |
| receita pelos recebíveis | 5% | R4 | 18.385 | -0,0006 | -0,0053 | 0,0000 |
| receita pelos recebíveis | 10% | M-score | 8.406 | 1,0449 | 0,6345 | 2,6922 |
| receita pelos recebíveis | 10% | salto do DPO (dias) | 26.600 | 0,0000 | 0,0000 | 0,0000 |
| receita pelos recebíveis | 10% | percentil da C1 | 30.814 | 17,6604 | 1,1261 | 50,1746 |
| receita pelos recebíveis | 10% | R2a | 26.602 | 0,0000 | -0,0015 | 0,0018 |
| receita pelos recebíveis | 10% | R2b | 30.585 | -0,0803 | -0,0941 | -0,0594 |
| receita pelos recebíveis | 10% | R4 | 18.385 | -0,0012 | -0,0101 | 0,0000 |
| margem | 1% | M-score | 5.626 | 1,1926 | 0,5258 | 5,5372 |
| margem | 1% | salto do DPO (dias) | 14.202 | 66,9142 | 29,2481 | 168,4298 |
| margem | 1% | percentil da C1 | 14.220 | 20,4512 | 3,4963 | 48,3788 |
| margem | 1% | R2a | 14.203 | 0,1232 | 0,0349 | 0,4284 |
| margem | 1% | R2b | 14.192 | -0,1317 | -0,4492 | -0,0467 |
| margem | 1% | R4 | 9.225 | -0,0013 | -0,0170 | 0,0000 |
| margem | 2% | M-score | 5.626 | 2,1419 | 0,9862 | 9,0273 |
| margem | 2% | salto do DPO (dias) | 14.202 | 110,1613 | 53,2024 | 218,6222 |
| margem | 2% | percentil da C1 | 14.220 | 22,1164 | 4,9192 | 50,1665 |
| margem | 2% | R2a | 14.203 | 0,2289 | 0,0679 | 0,6847 |
| margem | 2% | R2b | 14.192 | -0,2446 | -0,7154 | -0,0908 |
| margem | 2% | R4 | 9.225 | -0,0023 | -0,0264 | 0,0000 |
| margem | 5% | M-score | 5.626 | 4,2053 | 2,1106 | 15,3509 |
| margem | 5% | salto do DPO (dias) | 14.202 | 180,1592 | 104,2080 | 269,6579 |
| margem | 5% | percentil da C1 | 14.220 | 23,2652 | 5,9578 | 51,4097 |
| margem | 5% | R2a | 14.203 | 0,4722 | 0,1570 | 1,0730 |
| margem | 5% | R2b | 14.192 | -0,5044 | -1,1052 | -0,2098 |
| margem | 5% | R4 | 9.225 | -0,0042 | -0,0419 | 0,0000 |
| margem | 10% | M-score | 5.626 | 6,4977 | 3,4850 | 22,4948 |
| margem | 10% | salto do DPO (dias) | 14.202 | 228,6818 | 153,6881 | 294,8578 |
| margem | 10% | percentil da C1 | 14.220 | 23,7028 | 6,3004 | 51,8847 |
| margem | 10% | R2a | 14.203 | 0,7336 | 0,2805 | 1,3329 |
| margem | 10% | R2b | 14.192 | -0,7799 | -1,3605 | -0,3734 |
| margem | 10% | R4 | 9.225 | -0,0059 | -0,0532 | 0,0000 |

## O tamanho da receita fictícia G na margem

G = X ÷ m, com X = tamanho × ativo total em t−1 e m a margem mediana da companhia nos outros exercícios; sem teto na medida principal.

| Tamanho | Empresa-anos | G ÷ ativo em t−1: Mediana | G ÷ ativo em t−1: P90 | G ÷ ativo em t−1: P99 | G ÷ receita em t: Mediana | G ÷ receita em t: P90 | G ÷ receita em t: P99 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1% | 14.221 | 0,17 | 0,71 | 4,91 | 0,18 | 0,68 | 4,13 |
| 2% | 14.221 | 0,35 | 1,42 | 9,82 | 0,35 | 1,36 | 8,25 |
| 5% | 14.221 | 0,87 | 3,54 | 24,55 | 0,88 | 3,40 | 20,63 |
| 10% | 14.221 | 1,74 | 7,08 | 49,11 | 1,76 | 6,81 | 41,25 |

Sensibilidade, não eficácia: só accruals, com a DFC fechada e o caixa intocado; uma de cada vez, com os limites limpos; só o exercício t, sem imposto e sem a volta em t+1; as linhas da despesa e do custo da margem são escolhas nossas; muitas medidas sem correção para comparações múltiplas (os intervalos são descrição); companhias dos EUA, sem valer automaticamente para o Brasil.
