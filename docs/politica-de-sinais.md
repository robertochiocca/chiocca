# Política de sinais do produto

> **Decisão de Roberto de 14/12/2026.** Vale para o produto brasileiro: o que vira alerta, quando um alerta deixa de ser alerta e como cada tentativa fica registrada. A política decide só o que o produto mostra: não muda nenhum pré-registro, nenhuma lista lacrada e nenhuma avaliação. Linguagem: alerta, não acusação; quando a própria companhia admite um erro nas demonstrações, o texto diz "irregularidade admitida pela companhia" e não usa nenhuma palavra que impute crime. [English](en/signal-policy.md)

## 1. Entrada

Nenhum sinal vira alerta no produto sem passar num teste pré-registrado, feito para frente, com dados que ninguém viu, contra uma referência simples (a regra boba, o decil mais endividado de cada exercício, ou a alavancagem). Antes disso, ele fica no laboratório, marcado como exploratório.

## 2. Só se acrescentar

Um sinal novo só entra se o teste mostrar que ele acrescenta ao que já está no produto, pelo critério escrito na ficha antes de rodar.

## 3. Saída escrita antes: o v1 no estudo 2

- **O critério** é o da avaliação secundária do estudo 2, numa sessão a partir de 31/05/2027, como está no [pré-registro do estudo 2](pre-registro-estudo-2.md), seção 7.2, sem mudar nada nele: a DR da republicação relevante entre as não financeiras em alerta e fora de alerta, comparada com a da regra boba por bootstrap pareado; "o motor separa melhor que a regra boba" só se o limite inferior do intervalo unilateral de 95% da diferença ficar acima de zero.
- **Só se o resultado tiver as duas conclusões juntas, "associação positiva" e "o motor separa melhor que a regra boba"** (decisão de Roberto de 14/12/2026), o v1 continua como alerta no produto, com os números do teste ao lado.
- **Em qualquer outro resultado**, o v1 deixa de ser alerta no produto quando o resultado for publicado: "associação positiva" sem vencedor, "sem evidência de associação" e também "o motor separa melhor que a regra boba" sem "associação positiva". Este último é o caso de borda: as duas conclusões vêm de intervalos diferentes (o da DR do motor e o da diferença entre a DR do motor e a da regra boba), e uma pode sair sem a outra. Os sinais continuam visíveis como descrição, com esta frase: "Não foi comprovado que o motor separa melhor que uma regra simples de endividamento." No caso de borda, a frase é outra: "Não foi comprovado que as empresas em alerta republicam as demonstrações mais que as outras." (decisão de Roberto de 24/12/2026, porque a frase antiga contradiria o resultado). O critério de saída não muda: no caso de borda, o v1 deixa de ser alerta do mesmo jeito. Não comprovado não quer dizer inútil, e o texto não diz que o v1 falhou.
- **A avaliação primária** (depois de 01/01/2030, com os casos públicos até 31/12/2029) é descritiva pelo pré-registro, seção 7.1, e não muda esta regra.
- **Só o produto:** a regra decide o que o produto mostra; não muda o pré-registro do estudo 2, a lista lacrada nem a avaliação.

## 4. Os alertas que o produto mostra hoje

A mesma lógica vale para qualquer outro alerta do produto que esteja num teste pré-registrado, pelo critério dele. Hoje, o produto mostra um alerta só, o do motor v1, na família "possível manipulação" ([contratos](contratos.md), seção 3):

| Alerta | Em que teste está | Critério de saída |
| --- | --- | --- |
| Motor v1, não financeiras: M > −1,78; salto do DPO no decil superior do exercício; juro implícito acima do CDI médio do ano mais 10 p.p. | Estudo 2: a avaliação secundária, a partir de 31/05/2027 (seção 7.2), e a primária, descritiva, depois de 01/01/2030 (seção 7.1) | O da seção 3 desta página |
| Motor v1, financeiras: peso de ganhos não recorrentes no decil superior do exercício | Estudo 2: só a avaliação primária, descritiva; a secundária avalia só as não financeiras (seção 2 do pré-registro) | Nenhum teste pré-registrado com critério cobre este alerta, e nenhum está previsto (decisão de Roberto de 14/12/2026). Com o selo no site oficial, desde 25/12/2026, ele é descrição, com o selo "exploratório", e não gera alerta; volta a ser alerta só se passar num teste pré-registrado. |

O resto da investigação não gera alerta: o lucro que não vira caixa, o Altman Z'' e o Piotroski F (só contexto), os trechos dos documentos, os fatos relevantes e comunicados da data e o mapa do dinheiro.

## 5. Os sinais tentados para o produto brasileiro

Tudo fica registrado, inclusive o que não passou:

| Sinal ou regra | Teste | Resultado | Documento |
| --- | --- | --- | --- |
| Motor v1 | Estudo 1, exercícios de 2010 a 2023, com as regras fixadas antes dos dados | Não superou o acaso num teste descritivo feito depois do resultado e deu mais alarmes por acerto que a regra boba | [Resultados do estudo 1](resultados.md); [análises depois do estudo 1](analises-pos-estudo-1.md) |
| Motor v1 | Estudo 2, exercícios de 2024 e 2025, para frente; lista lacrada em 21/11/2026. As republicações de 2024 já eram públicas nessa data. Duas delas foram vistas em documentos públicos durante a busca de casos, antes do lacre, e nenhuma foi calculada. As de 2025 só aparecem nas demonstrações de 2026. | Em teste | [Pré-registro do estudo 2](pre-registro-estudo-2.md) |
| Motor v2 (fora do produto) | Braço do estudo 2 (emenda 5); lista lacrada em 23/11/2026 | Em teste; os números dentro da amostra de desenvolvimento não são teste | [Pré-registro do motor v2](pre-registro-motor-v2.md); [dentro da amostra](motor-v2-dentro-da-amostra.md) |

## 6. O selo de prova

Cada regra do produto mostra um selo: "testado", "em teste" ou "exploratório". O selo e a página [Estado do Chiocca](https://robertochiocca.github.io/chiocca/estado-do-chiocca/) estão no site oficial desde 25/12/2026, antes de janeiro de 2027, como a política previa (decisões de Roberto de 24/12/2026 e de 25/12/2026). Hoje, as três regras do v1 nas não financeiras levam o selo "em teste", e a das financeiras, o "exploratório"; nenhuma leva o "testado". Ao lado do selo do v1, o site diz: "Cerca de metade das empresas avaliadas fica em alerta, e o motor não superou o acaso no estudo 1." O selo de cada regra vem da rota `/estado-do-chiocca` ([contratos](contratos.md), seções 3 e 6).
