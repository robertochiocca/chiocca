# Depois do resultado do estudo dos EUA

> Este documento fica ao lado do [resultado registrado](eua-resultado.md), que não muda: o JSON, os relatórios e o carimbo continuam como estão, e o estudo não roda de novo. O que vem aqui é posterior ao resultado e não é registrado. Alerta, não acusação; só contagens agregadas, sem lista de companhias.

## 1. A descrição dos AAERs (seção 8 do pré-registro)

- **O desvio:** a seção 8 pede "quantos casos o v1, o v2 e a regra boba alertaram em pelo menos um exercício afetado", sobre os 25 casos de Bao et al. (47 empresa-anos). O código congelado (função `aaers` de `chiocca/eua/estudo.py`, commit `dd9b662e1f2d52355722b6fe102d7e5515782115`) só conta o alerta do v2 e o da regra boba nas empresa-anos avaliadas pelo v1, uma restrição que o texto não tem e que não estava escrita nas notas de procedimento. Achado da auditoria da Fase 0, passada 1.
- **A classificação:** CONFIRMED METHODOLOGICAL DEVIATION, mais DOCUMENTATION GAP; gravidade ALTA pela definição (pode mudar um número registrado). É uma descrição sem teste: não muda a DR, as comparações pareadas nem a marcação de nenhuma previsão (a previsão 8 continua não confirmada, porque a parte do v1 não é afetada).
- **A decisão de Roberto (29/11/2026):** a leitura ao pé da letra da seção 8, com uma contagem corrigida e a regra fixada antes de qualquer olhada: o v1 conta o alerta do v1 numa empresa-ano afetada avaliada pelo v1 (como no registrado); o v2, o alerta do v2 numa empresa-ano afetada que o v2 avalia; a regra boba, o alerta dela numa empresa-ano afetada onde o código congelado a define, sem estender o universo dela.
- **Como foi feita:** um script separado, fora dos arquivos registrados (`chiocca/eua/depois_do_resultado.py`, commit `5acedb9989224a17ab7c5e0fe400d7eb6194fc43`), lê a tabela por empresa-ano de `resultados/eua/` (fora do Git, SHA-256 `01b036563b7994fb95bd3c01aded0a97db1b5eb032e5031274665795e333bc64`) e liga os casos como a função `aaers`. Com a restrição ligada, ele reproduz exatamente os números registrados (o teste confere); a contagem corrigida rodou uma vez, com a restrição desligada, em 2026-11-29T15:15:59 (UTC).

| Contagem | Registrado (oficial) | Correção depois do resultado, não registrada |
| --- | ---: | ---: |
| Casos de Bao et al. com anos afetados de 2009 a 2014 | 57 | 57 |
| Com uma empresa-ano calculada | 25 | 25 |
| Com uma não financeira avaliada pelo v1 | 20 | 20 |
| Em alerta do v1 em pelo menos um exercício afetado | 3 | 3 |
| Em alerta do v2 em pelo menos um exercício afetado | 2 | 2 |
| Em alerta da regra boba em pelo menos um exercício afetado | 0 | 0 |

A contagem corrigida saiu igual à registrada em todas as linhas: o desvio não mudou nenhum número. O número registrado continua sendo o oficial; o corrigido fica ao lado dele, nunca no lugar.

## 2. Onde ficam os dados do dia do cálculo (EUA-05)

- O `submissions.zip` baixado no dia do cálculo único (a SEC não guarda retratos antigos, e sem ele o desfecho não pode ser refeito) e a tabela por empresa-ano gravada pelo cálculo ficam num repositório privado do projeto (`chiocca-dados-privados`, commit `360bb0aa9fde7ec5ae86ff76927cd98f76cd1388`), fora deste repositório: `eua/2026-11-29/submissions.zip`, em Git LFS, com o SHA-256 `ea44648ff0614a20e4cafb9d82b1db265a1e609f1c3b06f590e230d3e44db0cd`, o mesmo do manifesto e da execução do resultado; e `eua/2026-11-29/empresa_anos.csv.gz`, num commit comum, com o SHA-256 `01b036563b7994fb95bd3c01aded0a97db1b5eb032e5031274665795e333bc64`, o mesmo da seção 1. Os dois SHA-256 foram conferidos numa cópia nova do repositório privado. Decisão de Roberto na revisão da passada 1 da auditoria.
- A tabela tem alerta por companhia: nunca vai para repositório público, release pública ou documento, e este documento não tem link para ela.

## 3. Os juros pagos no caixa operacional (EUA-02)

- **O que o texto diz:** a seção 2 do pré-registro dos EUA importa as regras da seção 4 do pré-registro do estudo 1, cuja seção 4.1 move os juros pagos da DFC para o financiamento em todas as empresas. A seção 3.1, a regra específica da conta, define o caixa operacional só pelas tags do caixa líquido das atividades operacionais, sem ajuste; a seção 3.1.3 cita os juros pagos uma vez, para deixá-los fora das candidatas da despesa financeira, como outro conceito. A menção mostra que o texto conhecia o conceito e não pôs ajuste no caixa operacional, o que é coerente com a leitura do mapa como regra americana.
- **A decisão de Roberto (29/11/2026):** vale o texto registrado e, dentro dele, a regra específica prevalece sobre a geral: o mapa da seção 3.1 é a regra americana. Classificação: DOCUMENTATION GAP, gravidade ALTA para a interpretação, sem mudar o resultado. Nenhum número registrado muda.
- **O que isso quer dizer:** o v1 americano usa o caixa operacional como apresentado, com os juros pagos dentro (no US GAAP eles ficam sempre no operacional), enquanto o v1 brasileiro os move para o financiamento. Isso muda, entre os dois países, a definição do TATA, que entra no M-score, e a do lucro que não vira caixa, que aparece na ficha e não dispara alerta. O resultado dos EUA não mede exatamente o mesmo v1 do Brasil.
- **A direção provável com o ajuste:** caixa operacional maior, TATA e M-score menores e menos alertas do M-score. O efeito na DR não é estimado, e nada foi recalculado.
- **Laboratório:** a análise de sensibilidade é candidata a experimento exploratório do laboratório (portão 3), com as decisões, inclusive o que fazer quando faltam as tags de juros pagos, escritas antes de rodar, e o rótulo "exploratório, não registrado".

## 4. A cobertura do M-score e a composição do alerta do v1 (EUA-03)

> Depois do resultado, não pré-registrado. Só contagens dos sinais na tabela por empresa-ano, sem o desfecho.

- **Cobertura:** o M-score é calculável em 8.406 das 50.255 não financeiras de 2011 a 2024 (16,7%); no Brasil, em 5.390 de 6.938 (77,7%, nas [descrições do motor v2](motor-v2-descricoes.md)). As duas contas que mais faltam: a dívida de longo prazo, no LVGI (25.427 empresa-anos), e a SG&A, no SGAI (26.653).
- **O M acima de -1,78:** em 560 das 8.406 calculáveis (6,7%).
- **A composição dos 4.798 alertas do v1:** 2.867 só pelo DPO, 1.268 só pelo juro implícito, 429 só pelo M-score e 234 por mais de um sinal.
- **A leitura:** a DR do v1 nos EUA mede sobretudo o DPO e o juro implícito, e diz pouco sobre o M-score.
- **A previsão 1:** o motivo dela ("o M-score acima de -1,78 marca parte relevante das companhias americanas") supunha uma cobertura que o M-score não tinha. A marcação registrada não muda.
- O diagnóstico por conta ausente e por quintil fica para o laboratório.

## 5. "Cada exercício separado" nas descritivas (EUA-04)

Sem desvio (NO ISSUE IDENTIFIED, decisão de Roberto de 29/11/2026): a frase da seção 6 vem da avaliação secundária do estudo 2 (seção 7.2 do pré-registro do estudo 2: "a regra larga do produto, as financeiras e cada exercício separado"), em que "cada exercício separado" são as descritivas de cada exercício, como o código fez.

## 6. Restrições do código que o texto não escrevia, achadas depois do resultado (29/11/2026)

> Achadas pela auditoria da Fase 0, depois do resultado. Nenhum número registrado foi mudado, e nada foi recalculado. O item (e) é um desvio documentado, sem recálculo; os demais são lacunas de documentação. As contagens são de implementação, sem o desfecho, feitas por um script fora dos arquivos registrados (`chiocca/eua/contagens_depois.py`, commits `b0f3d24f5586f6815bbb4b66a5e3392c0248badf` e `c7391e92a9bad608db0ee0c741401953963b09e5`, ambos antes de rodar), em 2026-11-29T19:34:40+00:00 (UTC).

- **(a) Os 10-KT ficam fora do universo.** O texto diz "10-K originais", sem citar o relatório de transição. Com data de referência de 2011 a 2024, há 332 entregas de 10-KT e 10-KT/A, de 308 pares de companhia e data; 302 desses pares não têm 10-K original na mesma data e ficam fora da amostra. O 10-KT é outro formulário: a leitura é coerente com o texto, com DOCUMENTATION GAP.
- **(b) A SIC vazia ou não numérica conta como não financeira.** 385 empresa-anos de 2011 a 2024 com versão usada têm a SIC assim; 6 delas ficaram entre as não financeiras da amostra.
- **(c) Um valor que não é número conta como ausente.** Está na regra (i) do docstring de `chiocca/eua/mapa.py`, não no exemplo nem nas notas de procedimento. Sem contagem.
- **(d) Um 8-K de várias companhias conta para cada uma.** Das 9.297 entregas de 8-K e 8-K/A com o item 4.02, de 2004 a 30/04/2026, 51 foram feitas em nome de mais de um CIK (199 pares de companhia e entrega).
- **(e) Na reserva do passivo total, o código usa o patrimônio sem minoritários quando falta o com minoritários.** Das 50.255 não financeiras de 2011 a 2024, o passivo total veio de `Liabilities` em 37.765, da diferença com o patrimônio com minoritários em 4.728, da reserva (a diferença com `StockholdersEquity`, o patrimônio sem minoritários) em 6.961 e ficou não calculável em 801. Das 6.961 pela reserva, no máximo 132 informam minoritários em outra tag (as oito tags procuradas foram escritas no script antes da contagem): 39 com minoritário dentro do patrimônio líquido e 93 só com patrimônio temporário (as tags "redeemable", fora do patrimônio líquido). Por tag, e uma empresa-ano pode ter mais de uma: `MinorityInterest` (39); `RedeemableNoncontrollingInterestEquityCarryingAmount` (67); `RedeemableNoncontrollingInterestEquityCommonCarryingAmount` (11); `RedeemableNoncontrollingInterestEquityPreferredCarryingAmount` (16). A divisão saiu de um script commitado antes de rodar (`6e7a04cc7a5c9cbdba3674cc92e404141920e98d`), em 2026-11-29T20:00:27+00:00 (UTC), só com as tags que já estavam nele.
  - **A decisão de Roberto (29/11/2026):** é desvio, porque o texto fixa o conceito ("o patrimônio líquido com minoritários") e, numa companhia com minoritários de patrimônio de verdade, o código subtraiu só o patrimônio da controladora: vale o texto registrado. Não há recálculo, porque corrigir exigiria decidir depois do resultado quais tags contam como minoritário de patrimônio, e as "redeemable" são patrimônio temporário, fora do patrimônio líquido: uma correção depois do resultado só entra quando o texto já fixa a regra, sem decisão nova.
  - **A classificação:** CONFIRMED METHODOLOGICAL DEVIATION, mais DOCUMENTATION GAP; gravidade ALTA pela definição (pode mudar um número registrado). Desvio documentado, sem recálculo.
  - **A direção:** nessas companhias, a alavancagem fica maior que pelo texto.
  - **O que poderia mudar:** o alerta da regra boba e o corte do decil, a DR dela, as diferenças pareadas v1 − regra boba e v2 − regra boba e a contagem da regra boba nos AAERs. O tamanho do efeito não é conhecido, porque não houve recálculo.
  - **Laboratório:** a análise de sensibilidade (a regra boba com o patrimônio com minoritários, por tags escritas antes de rodar) é candidata a experimento exploratório do laboratório (portão 3), com o rótulo "exploratório, não registrado".
- **(f) Na medida, a regra boba sem alavancagem calculável fica fora de alerta.** É a prática registrada do estudo 2, importada pela seção 6, sem estar escrita no texto dos EUA.
- **(g) Os critérios das previsões** (o arredondamento à precisão escrita, os denominadores e todas as partes) estão no gerador do relatório, commitado antes do cálculo (`4f2b1aaaa0da035c17f59ca58cf44233fbdd0455`), não no pré-registro. Nenhuma marcação muda sem o arredondamento.

## 7. A frase da seção 3.2 em PT (EUA-09)

A seção 3.2 em PT diz "O arquivo da série entra no repositório, como `data/cdi_sgs4389.csv`". O "como" é de comparação (o EN diz "like"): o arquivo da série americana é `data/eua_dff.csv`, com o SHA-256 no manifesto, do mesmo jeito que o do CDI. O texto registrado não muda.

## 8. Os commits

- Código congelado: `dd9b662e1f2d52355722b6fe102d7e5515782115`; resultado registrado: `9be6a9777f6994826f4aaeb38ae1c55e9d0733e8`; script e teste da reprodução: `5acedb9989224a17ab7c5e0fe400d7eb6194fc43`; contagem corrigida e seção 1: o commit que introduz `docs/eua_depois_do_resultado.json`; script das contagens das seções 4 e 6: `b0f3d24f5586f6815bbb4b66a5e3392c0248badf` e `c7391e92a9bad608db0ee0c741401953963b09e5`; dados do dia: commit `360bb0aa9fde7ec5ae86ff76927cd98f76cd1388` do repositório privado; divisão por tag do item (e): `6e7a04cc7a5c9cbdba3674cc92e404141920e98d`; seções 2 a 7: o commit que introduz `docs/eua_depois_do_resultado_minoritarios.json`.
