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

---

## Passada 2: o resto

| Prioridade | Achado | Correção proposta | Exige |
| --- | --- | --- | --- |
| 1 | BR-01 · padrão do `montar_base` (MÉDIA) | um ponto de entrada fora do registro que só monta de 2010 a 2023, e o aviso no topo do como-reproduzir; o arquivo congelado não muda | nada (engenharia fora do código congelado) |
| 2 | BR-02 · "Fraude admitida" (MÉDIA) | Roberto decide: exceção escrita no contrato para o critério dos casos públicos, ou um rótulo neutro na demonstração | decisão de Roberto; mudança de produto, fora dos estudos |
| 3 | BR-03 · reprodução do estudo 1 (MÉDIA) | um job manual que monta a base de 2010 a 2023 e roda os testes que pulam | nada (engenharia) |
| 4 | BR-04 · regras só no catálogo (BAIXA) | citar o catálogo e os exemplos à mão nos próximos pré-registros | nada |
| 5 | BR-05 · confirmação da seção 12 (BAIXA) | uma linha no plano do v2 com a data da confirmação | nada |
| 6 | BR-06 · produção (BAIXA) | só quando o deploy for decidido | nada |
| 7 | Testes (seção 4.7 do registro) | os testes propostos na tabela do registro de achados | nada (testes novos, depois do portão 2b) |
