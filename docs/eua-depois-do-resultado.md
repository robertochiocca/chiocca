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

## 2. Os commits

- Código congelado: `dd9b662e1f2d52355722b6fe102d7e5515782115`; resultado registrado: `9be6a9777f6994826f4aaeb38ae1c55e9d0733e8`; script e teste da reprodução: `5acedb9989224a17ab7c5e0fe400d7eb6194fc43`; contagem corrigida e este documento: o commit que introduz `docs/eua_depois_do_resultado.json`.
