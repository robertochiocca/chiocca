# Relatório curto do US-EXP-006, versão 1

> **exploratório, não registrado.** Gerado por `python -m chiocca.laboratorio.eua.us_exp_006 --documentos` a partir do resultado ([`US-EXP-006-v1.json`](../resultados/US-EXP-006-v1.json); [documento](../resultados/US-EXP-006-v1.md)). Só contagens, sem o desfecho e sem nenhum valor de componente. O mapa congelado e o resultado registrado do estudo dos EUA não mudam; nada disto vale para o Brasil.

- **Linha de base:** as contagens registradas do EUA-03 foram refeitas e bateram (50.255 não financeiras, 8.406 com o M-score congelado calculável, 16,73%).
- **Cobertura:** nas 50.255 não financeiras de 2011 a 2024, cada componente é calculável em: R1 63,17%; R2a 60,67%; R2b 79,72%; R3 50,00%; R4 46,86% na tolerância estrita e 47,98% na larga; R5 59,74%; R6 81,08%. Todos ficam acima do M-score congelado (16,73%). Nas 34.984 avaliadas pelo v1, todos ficam mais cobertos, de 54,90% (R3) a 87,46% (R2b).
- **No tempo:** o R3 e o R5 só começam em 2013, o primeiro exercício com dois dos três anteriores dentro da reserva. O R5 sobe de 69,26% em 2014 para 81,53% em 2024, e o R4 (estrita) cai de 49,05% em 2011 para 41,49% em 2024.
- **Por setor:** entre os setores com pelo menos 100 empresa-anos, o R2a, que pede o custo das vendas, é o que mais varia, de 0,00% no SIC 40 a 95,57% no SIC 52. Fica abaixo de 20% em 6 deles (SIC 13, 40, 42, 44, 45, 70), a maior parte de transporte.
- **Caixa:** das 42.030 empresa-anos com os dois caixas, na tolerância estrita 34.926 (83,10%) batem, 5.561 (13,23%) só batem pelo caixa com o restrito e 1.543 (3,67%) não batem, de 809 companhias; na larga, 38.390 (91,34%), 3.027 (7,20%) e 613 (1,46%), de 418 companhias. Em 8.225 empresa-anos falta um dos dois.
- **O que mais falta:** no R1, uma linha de financiamento (13.816 das 18.510 sem o componente); no R2a, o custo das vendas em t−1 (16.424 das 19.767); no R2b, os recebíveis em t−1 (9.594 das 10.190); no R3 e no R5, o histórico (24.204 das 25.125 e 19.533 das 20.233); no R4, a dívida, no saldo ou no fluxo (21.743 das 26.143); no R6, o 10-K original de t−1 (6.085 das 9.507), além das 3.386 de 2011. Só 36 têm menos de 5 contas comuns.
- **10-Q:** 146.239 lidos pela reserva estendida, de 7.977 companhias, todos de exercícios de 2011 a 2024; 43.993 empresa-anos têm o Q1, o Q2 e o Q3 com a receita.
- **Leitura, contra a hipótese escrita antes:** confirma-se em parte.
  - Confirma-se que o R1, o R2a e o R2b são calculáveis na maior parte das não financeiras, e que o R4 fica abaixo deles.
  - Confirma-se que o R6 é o mais coberto: entre as empresa-anos com o 10-K original de t−1, 99,91% o têm.
  - Confirma-se que o caixa da DFC bate com o do balanço na grande maioria, mesmo na tolerância estrita e sem o restrito.
  - Não se confirma que o R3 e o R5 sejam os menos cobertos: o menos coberto é o R4, abaixo do R3 e do R5. O histórico pesa no R3 e no R5, mas as seis contas com o saldo e o fluxo pesam mais no R4, sobretudo a dívida.
- **O que isto não diz:** cobertura não é qualidade, e um componente calculável pode vir de tags usadas de jeitos diferentes pelas companhias. As tolerâncias do caixa e os mínimos do R4 e do R6 são escolhas escritas antes, sem teste de sensibilidade. A marca "explicador não informado" não é contada aqui. Sem o desfecho, nada aqui diz se algum componente separa as republicações.
- **Próximo:** a ficha da avaliação do rastro do dinheiro, com o desfecho, pelo método do US-EXP-005 e com a DR também dentro dos decis do Z'' de Altman, para a aprovação de Roberto.
