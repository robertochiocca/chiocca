# Auditoria forense da Fase 0: correções propostas

> Priorizadas por gravidade, com o que cada uma exigiria: emenda (mudar uma regra registrada antes de um cálculo), desvio documentado (registrar ao lado de um resultado já publicado) ou nada disso (documentação ou engenharia fora dos artefatos congelados). Nenhuma correção muda o código congelado, um resultado registrado ou um carimbo sem decisão escrita de Roberto. Passada 1: o estudo dos EUA, com a situação depois da revisão de Roberto de 29/11/2026; nenhuma correção mudou código congelado, resultado registrado ou carimbo.

| Prioridade | Achado | Correção | Situação (29/11/2026) |
| --- | --- | --- | --- |
| 1 | EUA-02 · juros pagos (ALTA para a interpretação) | opção 1 de Roberto: o mapa da seção 3.1 é a regra americana, registrado ao lado do resultado; a sensibilidade fica como candidata exploratória do laboratório (portão 3) | feito (`docs/eua-depois-do-resultado.md`, seção 3) |
| 2 | EUA-06e · reserva do passivo sem os minoritários (ALTA) | desvio documentado, sem recálculo, com a divisão por tag (39 das 132 com minoritário no patrimônio líquido); a sensibilidade da regra boba fica como candidata exploratória do laboratório (portão 3) | feito (seção 6, item e) |
| 3 | EUA-01 · AAERs (ALTA) | feita à parte, sem efeito numérico | feito (seção 1) |
| 4 | EUA-04 · ranking por exercício | sem desvio (estudo 2, seção 7.2) | NO ISSUE IDENTIFIED (seção 5) |
| 5 | EUA-05 · cópia do dia (MÉDIA) | os dois arquivos no repositório privado, conferidos pelos SHA-256 registrados | resolvido (seção 2) |
| 6 | EUA-03 · cobertura do M-score (MÉDIA) | a composição registrada ao lado do resultado, "depois do resultado, não pré-registrado"; o diagnóstico por conta ausente e por quintil vai ao laboratório (portão 3) | feito (seção 4) |
| 7 | EUA-10 · proteção (BAIXA) | testes que falham, em vez de pular, quando o carimbo do resultado existe; recusa de segunda execução também pelo carimbo; um registro de SHA-256 do gerador do relatório, do script da contagem corrigida e dos JSON depois do resultado; nada disso toca arquivo registrado | feito depois da entrega da passada 2, em commits próprios (`45313f9`, `8d30ebc` e `f81c772`) |
| 8 | EUA-06 (a a d, f, g) · restrições não escritas (BAIXA) | numa seção própria e datada do documento depois do resultado, com contagens sem desfecho (não nas notas de procedimento) | feito (seção 6) |
| 9 | EUA-07, EUA-08, EUA-09 e EUA-18 (BAIXA) | só registrar; o EUA-09 também como nota | feito (registro; seção 7) |

## Fora desta lista

- Nenhuma correção mexe no `docs/eua_resultado.json`, nos relatórios do resultado ou no carimbo.
- O `ots upgrade` do carimbo do resultado é a única escrita em `docs/carimbos/`, num commit próprio, quando o Bitcoin confirmar.
- A passada 2 acrescenta as correções do v1, do v2, do leitor, do pipeline brasileiro, dos testes e da produção.

---

## Passada 2: o resto

| Prioridade | Achado | Correção | Situação (30/11/2026, portão 2b) |
| --- | --- | --- | --- |
| 1 | BR-01 · padrão do `montar_base` (MÉDIA) | ponto de entrada `chiocca/montar_base_ate_2023.py`, fora do registro, e o aviso no topo do como-reproduzir | feito (`431b76e`); o arquivo congelado não mudou |
| 2 | BR-02 · "Fraude admitida" (MÉDIA) | texto neutro: "Irregularidade admitida pela companhia"; o identificador `fraude_confirmada` fica como código interno herdado do gabarito do estudo 1 | feito (`ba53d91`); demonstração não publicada |
| 3 | BR-03 · reprodução do estudo 1 (MÉDIA) | job manual (`workflow_dispatch`), só 2010 a 2023, sem artefato, log agregado | executado quatro vezes (30/11/2026, 01/12/2026 e 07/12/2026), com todos os números reproduzidos; a falha da 3ª vinha dos PDFs publicados, anteriores à mudança do BR-02 (`038fd2d`), e saiu com a republicação oficial; a 4ª execução (run 17, `903e782`, na main) passou inteira: fechado, resolvido (07/12/2026); a 5ª (25/12/2026) parou por erro do agente nas mudanças de dezembro, consertado e ensaiado; a 6ª (25/12/2026) parou porque 47 dos 192 documentos do leitor não vieram do site da CVM; a 7ª (27/12/2026, run 20, `8ecef48`, na main) passou inteira |
| 4 | BR-04 · regras só no catálogo (BAIXA) | citar o catálogo e os exemplos à mão nos próximos pré-registros | aceito como prática; nada muda agora |
| 5 | BR-05 · confirmação da seção 12 (BAIXA) | uma linha no plano do v2 | feito (`50d73ab`) |
| 6 | BR-06 · produção (BAIXA) | só quando o deploy for decidido | adiado |
| 7 | Testes (seção 4.7 do registro) | os testes propostos na tabela do registro de achados | depois do portão 2b |
| 8 | BR-12 · conta da DVA por coluna (BAIXA, não verificada) | a contagem no job manual (`chiocca/v2/motor_v2_br12.py`) | no job; sem leitura antes do resultado |
| 9 | BR-13 · rótulo prospectivo pela data (BAIXA) | nota datada com a leitura por dia, antes da avaliação de 2027 | feito (`bdbb839`); não é emenda |
