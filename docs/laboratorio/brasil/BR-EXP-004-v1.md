# Ficha BR-EXP-004, versão 1: a dívida escondida e o atraso a fornecedor, injetados por nós

> **exploratório, não registrado.** Gerada por `python -m chiocca.laboratorio.ficha_br --documentos` a partir de `BR-EXP-004-v1.json`; ficha 4 da fila do laboratório do Brasil, separada da fila dos EUA (a regra de um experimento por vez vale para as duas). Aprovada por Roberto em 25/12/2026: o desenho, com estas palavras: "Só injeção sintética, sem cruzar com nenhum caso nem republicação. Aprovo este desenho, e ela roda depois do BR-EXP-002 terminar e a ficha ser enviada: - o mesmo universo e as mesmas conferências do BR-EXP-001; - dívida escondida: 10%, 20%, 40%, 60% e 80% da dívida declarada saem da linha de empréstimos para outro passivo, com a despesa financeira igual, por um ano e por dois anos seguidos; - atraso a fornecedor: fornecedores sobem o equivalente a 5, 10, 20, 30 e 60 dias de custo, com o caixa subindo o mesmo valor; - medida: quantas empresa-anos passam a disparar o juro implícito, o DPO, o M-score e o v1, em cada tamanho; - hipótese escrita antes: o juro implícito só reage quando a parte escondida é grande; - leitura: mostra o que cada sinal enxerga. Não escolhe, não descarta e não muda sinal nenhum. Vale a mesma regra do item 6c."

- **Classificação:** exploratório
- **Usa o desfecho:** não
- **Exercícios:** de 2010 a 2023
- **Universo:** O do BR-EXP-001: as empresa-anos não financeiras avaliadas pelo v1 de 2010 a 2023 no estudo 1 (3.345 em alerta de 6.704 avaliadas; docs/resultados_numeros.json, taxa.nf), nas versões da época, entregues até a data de corte, no máximo 30/04/2024. São 6.710 linhas, porque 6 pares de companhia e exercício têm duas datas de referência. A dívida escondida vale nas que têm dívida em t e em t−1, para as mesmas empresa-anos receberem a injeção de um e a de dois anos. O atraso vale nas que têm fornecedores e custo em t. As outras são contadas por motivo.

## Objetivo

Ver o que cada sinal do v1 enxerga quando uma companhia esconde dívida ou atrasa fornecedor (decisão de Roberto de 25/12/2026, item 7). As injeções do BR-EXP-001 mexem no resultado e, por construção, não tocam o juro implícito nem o salto do DPO. Esta ficha injeta o que esses dois procuram: a dívida fora da linha de empréstimos e o pagamento atrasado. É só injeção sintética, sem cruzar com nenhum caso nem republicação. O resultado não escolhe, não descarta e não muda sinal nenhum.

## Hipótese

A do desenho aprovado, escrita antes de rodar: o juro implícito só reage quando a parte escondida é grande. O agente não acrescenta outra, e não há expectativa numérica.

## Linhas de base

- Os sinais antes da injeção, nas mesmas empresa-anos: só conta quem não disparava e passa a disparar, ou disparava e deixa.
- A injeção de zero, como conferência: tem de devolver cada sinal e cada alerta, exatamente.
- Os controles negativos, o que não pode mudar por construção. Na dívida escondida: o juro implícito entre os três destinos, o DPO quando o destino não é fornecedores e o M-score quando o destino não é o não circulante. No atraso: o juro implícito. E, no atraso, o salto do DPO tem de subir exatamente os dias injetados.

## Métricas

- Em cada injeção e para cada sinal (o juro implícito, o DPO, o M-score e o v1): quantas empresa-anos passam a disparar, quantas deixam de disparar e a fração das que não disparavam que passa, com o intervalo de 95% (os percentis 2,5 e 97,5 das reamostragens).
- Para a hipótese: a menor parte escondida, entre as cinco testadas, em que 1 em cada 10, 1 em cada 4 e metade das que não disparavam o juro implícito passam a disparar, por um ano e por dois.

## Parâmetros e sementes

- **Semente:** 20261225
- **Reamostragens:** 10000
- Dívida escondida: 10%, 20%, 40%, 60% e 80% da dívida declarada (os empréstimos de curto prazo, 2.01.04, mais os de longo prazo, 2.02.01) passam para outro passivo. O passivo total, o ativo, o patrimônio, o resultado e a despesa financeira (3.06.02) não mudam.
- Por um ano: só na coluna de t. Por dois anos seguidos: nas colunas de t−1 e de t da mesma DFP, e o alerta é o do segundo ano. As duas linhas de empréstimos têm de existir nos dois anos, sem valor negativo, e nenhum saldo pode ficar negativo na maior parte, como no BR-EXP-001.
- Atraso a fornecedor: 5, 10, 20, 30 e 60 dias × |custo das vendas em t| ÷ 365, só em t. Fornecedores (2.01.02) e o passivo circulante (2.01) sobem esse valor; o caixa (1.01.01), o ativo circulante (1.01), o ativo total (1) e o caixa operacional (6.01) sobem o mesmo. O custo e o resultado não mudam. O custo não pode ser zero nem fornecedores ser negativo.
- Limites da população sem injeção, como no BR-EXP-001: o M-score acima de −1,78, o salto do DPO no percentil 90 do exercício ou acima e o juro implícito acima do CDI médio do ano mais 10 p.p.
- Bootstrap: por companhia, com todas as empresa-anos dela, 10.000 reamostragens, semente 20261225.
- Células: nenhuma célula publicada com menos de 5 companhias; as contagens de 1 a 4 aparecem como "menos de 5", e a fração que as revelaria não sai.

## Decisões escritas antes de rodar

- **O que o desenho não diz:** Pela regra do item 6c, que também vale aqui, a ficha não roda se faltar no desenho uma escolha que possa mudar o resultado. O desenho deixa dois pontos em aberto, e o agente não escolhe em nenhum. (1) Qual é o outro passivo: ele não muda o juro implícito, mas muda os outros sinais. Saem lado a lado o não circulante, o circulante e fornecedores, como no risco sacado. O M-score só vê o que vai para o não circulante, e o DPO, o que vai para fornecedores; por isso não importa de qual linha de empréstimos a parte sai. (2) O que é reagir e o que é uma parte grande. Saem as três marcas, com todos os números. Na leitura da hipótese, grande é 40% ou mais, o meio dos cinco tamanhos do desenho, e a menor parte de cada marca é publicada, para quem quiser outro limite.
- **Por que o caixa operacional sobe no atraso:** Não é uma escolha: o caixa sobe porque o fornecedor não foi pago, e pagar a fornecedor é uma saída operacional. Se só o saldo do caixa subisse, o balanço e o fluxo de caixa não bateriam.
- **As funções e as conferências antes de medir:** Os sinais vêm das funções congeladas do v1, chamadas sem mudar nenhuma linha, e as conferências são as do BR-EXP-001: as entradas pelo SHA-256; a execução limpa contra o estudo 1, em cada exercício e empresa-ano por empresa-ano; os sinais refeitos contra ela; a injeção de zero; e os controles negativos. Se uma não bater, nada é medido, e vai a Roberto. O que é igual por construção mas passa por uma soma é comparado com tolerância de `1e-9`, em proporção ao valor, e volta ao valor sem injeção, como na emenda de 15/12/2026 daquela ficha.
- **Leitura escrita antes:** O resultado mostra o que cada sinal enxerga: as contagens e as frações de cada injeção. Não escolhe, não descarta e não muda sinal nenhum. Para a hipótese, em cada marca e em cada duração: ela vale se a marca só é atingida com 40% da dívida escondida ou mais, ou nem com 80%. Se vale em todas, a hipótese se sustenta. Se não vale em nenhuma, não se sustenta. Senão, depende do que se chama de reagir.
- **O que já se sabia nesta data:** No BR-EXP-001, o juro implícito e o salto do DPO ficaram iguais em todas as injeções, por construção. No estudo 1, mais da metade dos alertas do v1 vinha só do juro implícito. O módulo foi testado com dados inventados: nenhuma injeção foi feita nos números de verdade antes desta ficha.
- **O que não é lido:** As republicações, o gabarito, os casos em observação e as listas lacradas do estudo 2 não são lidos, nem nenhuma DFP de 2024 em diante.
- **Quando roda e o que sai:** Nesta sessão, depois de o BR-EXP-002 terminar e de a ficha ser enviada. Saem só agregados, em PT e EN, com um relatório curto; a tabela por empresa-ano vai para o repositório privado no mesmo dia.

## Entradas

| Entrada | SHA-256 registrado |
| --- | --- |
| `base_empresa_ano` | `c2bd7873f1da1a1c24b3dac12363a8161a7b9ace2387cef9fe13e2d06fbd30bb` |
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
| `sinais_do_estudo_1` | `c79867082585e57b288b20a991f77fda7b898422c581d27e74b0ea5e4b84e9b1` |
| `cdi_sgs4389` | `aecfe83578f6850c42fc9fd9d945916f9103c56b5a09d524bfc38fd557ad5dcb` |

## Ambiente

- Python `3.13`
- `requirements-lock.txt`: `86cae631e337d1bf1e9388acbc87e93db22098ccb267e58c489938a29e39b148`

## O que o resultado não pode dizer

- Mostra o que cada sinal enxerga nestas injeções, e não quantas manipulações de verdade ele encontra: a mecânica é escolhida por nós.
- A despesa financeira fica igual por desenho. Quem esconde a dívida e também o juro dela não aparece aqui.
- Os números de antes são os entregues: algumas empresa-anos já podem ter dívida fora da linha ou fornecedor atrasado.
- Cada empresa-ano recebe a injeção sozinha, com os limites fixos. Se muitas atrasassem ao mesmo tempo, o percentil 90 do DPO subiria, e menos disparariam.
- São muitas medidas, sem correção para comparações múltiplas: os intervalos são descrição.
- Companhias abertas brasileiras não financeiras, pela DFP anual. Um alerta não é acusação.
