# Relatório curto do US-EXP-011, versão 1

> **exploratório, não registrado.** Gerado por `python -m chiocca.laboratorio.eua.us_exp_011 --documentos` a partir do resultado ([`US-EXP-011-v1.json`](../resultados/US-EXP-011-v1.json); [documento](../resultados/US-EXP-011-v1.md)), pela [ficha](../experimentos/US-EXP-011-v1.md) aprovada por Roberto em 26/12/2026. Só agregados, sem nenhuma lista de companhias. Nada muda no estudo dos EUA nem na confirmação dele. Um alerta não é acusação.

- **A pergunta:** o índice de pesos iguais, congelado pelo BR-EXP-008, acha melhor que o endividamento as companhias que depois avisam que um balanço publicado não vale mais?
- **Conferências antes de medir** (execução no commit `f82e7ec`): o índice é o congelado, sem nenhum ajuste; as 16.894 empresa-anos e as 309 positivas são as já publicadas, exercício por exercício; e a medida dos 5% do topo do R2a, da C1, do v1 e da alavancagem, refeita aqui, saiu igual à do US-EXP-006 v2, também nos limites inferiores.
- **A resposta: o índice não acrescenta.** Com os 10% de cada exercício, a lista do índice tem 1.692 empresa-anos e acertou 68 (4,02%); a da alavancagem, com o mesmo tamanho, acertou 56 (3,31%). Um sorteio acertaria 30,9.
- **Condição 1, não cumprida:** a precisão do índice menos a da alavancagem é +0,71 p.p., com o limite inferior em -0,18 p.p.
- **Condição 2, cumprida:** entre companhias com alavancagem parecida, a taxa de quem está na lista menos a de quem não está é +2,79 p.p., com o limite inferior em +1,88 p.p.
- **O que os outros sinais acertaram com a mesma lista, só como descrição:** o R2a, 59 (3,49%); a C1, 64 (3,78%); o v1, 49 (2,90%). Sem o ingrediente dos fornecedores, o índice acertou 67 (3,96%).
- **Os 5% do topo do período inteiro, para comparar com o US-EXP-005 e o US-EXP-006:** o índice acerta 3,31%, contra 3,31% da alavancagem, 4,26% do R2a, 4,02% da C1 e 2,72% do v1. Contra a alavancagem, a diferença do índice tem o limite inferior em -1,18 p.p.
- **A mesma comparação entre companhias com desempenho parecido, só como descrição:** +2,52 p.p. com o ROA (limite inferior +1,63 p.p.) e +2,50 p.p. com o crescimento das vendas (limite inferior +1,61 p.p.).
- **A força do teste, calculada antes** ([simulação](../simulacoes/US-EXP-011-v1.json)): se quem está na lista do índice tivesse o dobro da taxa dos outros, a leitura “acrescenta” sairia em 5,3% a 6,3% das vezes; com o triplo, em 58,5% a 59,3%; sem nenhuma ligação, em 0,0%. Não acrescentar não prova que a ligação não existe.
- **O que isto não diz:** o R2a, o TATA e o DSRI já foram medidos nestes exercícios, e o índice tem ingredientes parecidos. Por isso o resultado é exploratório, e só os exercícios de 2025 em diante podem confirmar. Nada disto vale para o Brasil.
- **O que acontece agora:** pela regra escrita antes, o índice não entra na confirmação dos EUA. Nada muda no Brasil, no README, no site nem na API.
- **A execução:** rodou uma vez. Antes, o código foi testado com dados inventados, e os dados de verdade só passaram por ele sem o desfecho, num ensaio e na simulação.
