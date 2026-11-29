# Auditoria forense da Fase 0: correções propostas

> Nenhuma implementada. Priorizadas por gravidade, com o que cada uma exigiria: emenda (mudar uma regra registrada antes de um cálculo), desvio documentado (registrar ao lado de um resultado já publicado) ou nada disso (documentação ou engenharia fora dos artefatos congelados). Nenhuma correção muda o código congelado, um resultado registrado ou um carimbo sem decisão escrita de Roberto. Passada 1: o estudo dos EUA.

| Prioridade | Achado | Correção proposta | Exige |
| --- | --- | --- | --- |
| 1 | EUA-02 · juros pagos (ALTA) | Roberto decide: (1) o mapa da seção 3.1 é a regra americana, com uma nota de procedimento que registra a diferença para o v1; ou (2) a seção 2 exige o ajuste, com desvio documentado e, se autorizado, um recálculo à parte, com `InterestPaidNet` e `InterestPaid`, rotulado "correção depois do resultado, não registrada" | (1) nota de procedimento; (2) desvio documentado e recálculo à parte |
| 2 | EUA-01 · AAERs (ALTA) | feita à parte, sem efeito numérico (`docs/eua-depois-do-resultado.md`) | concluído (desvio documentado) |
| 3 | EUA-04 · ranking por exercício (MÉDIA) | Roberto decide a leitura de "cada exercício separado"; se for o ranking por exercício, um cálculo à parte, rotulado, como o dos AAERs, com o script e o teste da reprodução commitados antes | leitura de Roberto; desvio documentado se for a segunda |
| 4 | EUA-05 · cópia do dia (MÉDIA) | Roberto guardar fora do Git o `submissions.zip` de 29/11/2026 e a tabela por empresa-ano, conferidos pelos SHA-256 já registrados | nada (guarda de dados) |
| 5 | EUA-03 · cobertura do M-score (MÉDIA) | registrar, ao lado do resultado e rotulada "depois do resultado, não pré-registrada", a composição dos alertas do v1 americano por regra (só contagens, sem desfecho); levar o diagnóstico por conta ausente e por quintil ao laboratório (portão 3) | nada (documentação); o diagnóstico só depois dos portões |
| 6 | EUA-10 · proteção (BAIXA) | testes que falham, em vez de pular, quando o carimbo do resultado existe; recusa de segunda execução também pelo carimbo; um registro de SHA-256 do gerador do relatório, do script da contagem corrigida e dos JSON depois do resultado | nada (engenharia fora do código congelado) |
| 7 | EUA-06 · restrições não escritas (BAIXA) | uma adenda às notas de procedimento com os itens (a) a (g), sem mudar regra | nada (documentação, com o acordo de Roberto) |
| 8 | EUA-07, EUA-08 e EUA-09 (BAIXA) | só registrar: o exemplo e o texto registrado estão congelados | nada |

## Fora desta lista

- Nenhuma correção mexe no `docs/eua_resultado.json`, nos relatórios do resultado ou no carimbo.
- O `ots upgrade` do carimbo do resultado é a única escrita em `docs/carimbos/`, num commit próprio, quando o Bitcoin confirmar.
- A passada 2 acrescenta as correções do v1, do v2, do leitor, do pipeline brasileiro, dos testes e da produção.
