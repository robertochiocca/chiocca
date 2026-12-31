# Relatório curto do BR-EXP-009, versão 1

> **exploratório, não registrado.** Gerado por `python -m chiocca.laboratorio.brasil.br_exp_009 --documentos` a partir do resultado ([`BR-EXP-009-v1.json`](../resultados/BR-EXP-009-v1.json); [documento](../resultados/BR-EXP-009-v1.md)), pela [ficha](../BR-EXP-009-v1.md) aprovada por Roberto em 27/12/2026. Não muda o v1, o v2, o estudo 2, a confirmação dos EUA, a política de sinais nem o produto. Só agregados, sem nenhuma lista de companhias. Um alerta não é acusação.

- **A pergunta:** três mudanças fazem o índice de pesos iguais achar mais correções que a versão 1? As mudanças são comparar cada ingrediente com o das companhias do mesmo setor, somar a alavancagem à nota e trocar o valor de cada ingrediente pela posição dele na fila do exercício. Cada uma foi medida sozinha, e depois as três juntas, em 2010 a 2016 no Brasil e em 2011 a 2016 nos EUA. É uma escolha com dados antigos, e não uma prova.
- **Conferências antes de medir** (execução no commit `64624e1`): as entradas têm os SHA-256 da ficha; as avaliadas do Brasil e a alavancagem delas são as do estudo 1; os acontecimentos dos dois países são os já publicados; os ingredientes e as constantes são os do BR-EXP-008; e, no Brasil, a versão 1 e a regra boba acertaram o que ele publicou. Dá para ver o acontecimento em 2.947 empresa-anos do Brasil, com 139 correções para menos, e em 15.638 dos EUA, com 326.
- **A resposta: a escolhida não passou pela porta, e a versão 2 para aqui.** A escolhida é a (a), comparada com o setor, que teve a maior média dos dois países: 1,96 vez o sorteio. Nos EUA, ela acertou 72, e a versão 1, 68. No Brasil, as duas acertaram 24, e a porta pedia mais. Pela regra escrita antes, nenhuma outra variante entra no lugar dela.
- **O setor e a alavancagem quase não mudam nada.** Das 305 empresa-anos da lista do Brasil, 258 são as mesmas da versão 1 quando se compara com o setor, e 285 quando a alavancagem entra na soma. A hipótese escrita antes dizia que a alavancagem era a que mais ajudaria, e isso não se confirmou: foram 24 acertos no Brasil, os mesmos, e 70 nos EUA, 2 a mais.
- **A posição na fila piora o índice.** Ela troca mais da metade da lista e acerta menos: 20 no Brasil e 44 nos EUA, abaixo até da regra boba (47). No Brasil, a diferença pode ser só sorte. Nos EUA, a precisão muda -1,53 p.p. em relação à versão 1, com intervalo de 95% de -2,57 p.p. a -0,54 p.p., que não inclui o zero.
- **As três juntas** tiveram o maior número do Brasil, 26 acertos, mas nos EUA acertaram 45, também abaixo da regra boba. Ficar com elas só no Brasil, depois de ver os números, seria escolher a sorte.
- **Dava para ver um ganho?** Um ganho grande, sim. Na simulação feita antes, uma variante que acertasse 1,25 vez o que a versão 1 acerta seria a escolhida e passaria pela porta em 83,3% a 97,2% das vezes; com 1,5 vez, em 98,6% a 100,0%. Um ganho menor pode existir e não ter aparecido. E a porta era fácil: mesmo sem nenhum ganho, ela deixaria passar em 41,1% das vezes.
- **O que acontece agora:** nada foi congelado nem medido depois. O índice continua na versão 1, a que já foi medida uma vez no Brasil e uma vez nos EUA, e a [proposta dos dois braços](../proposta-dos-bracos.md) não muda. A prova que a ficha previa para a versão 2 não se aplica mais.
- **O que isto não diz:** corrigir um número não prova irregularidade. O acontecimento dos EUA não é o do Brasil, e a média trata os dois como iguais. A versão 1 foi escolhida nestes mesmos exercícios do Brasil, e isso pode favorecê-la na comparação.
- **A execução:** rodou uma vez, sem desvio da ficha. Antes, o programa só tinha sido testado com dados inventados.

## As quatro variantes nos dois países

| Lista | Brasil: acertos | Brasil: vezes o sorteio | EUA: acertos | EUA: vezes o sorteio | Média dos dois |
| --- | --- | --- | --- | --- | --- |
| versão 1 | 24 em 295 | 1,72 | 68 em 1.566 | 2,08 | — |
| regra boba (a maior alavancagem) | 14 em 294 | 1,01 | 47 em 1.566 | 1,44 | — |
| (a) comparada com o setor | 24 em 295 | 1,72 | 72 em 1.566 | 2,21 | 1,96 |
| (b) com a alavancagem na soma | 24 em 295 | 1,73 | 70 em 1.566 | 2,14 | 1,94 |
| (c) pela posição na fila | 20 em 297 | 1,43 | 44 em 1.566 | 1,35 | 1,39 |
| as três juntas | 26 em 296 | 1,87 | 45 em 1.566 | 1,38 | 1,62 |
