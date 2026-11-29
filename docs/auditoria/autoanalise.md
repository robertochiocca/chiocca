# Auditoria forense da Fase 0: autoanálise (red team)

> Revisão do trabalho dos agentes como se fosse de outra pessoa, sem interesse em defendê-lo. Passada 1: as decisões do estudo dos EUA, quase todas do agente desta sessão. A passada 2 acrescenta o v1, o v2, o leitor, o pipeline brasileiro e as decisões históricas. Os IDs remetem ao [registro de achados](registro-de-achados.md).

## Respostas, uma a uma (EUA)

- **Premissas sem evidência suficiente:** que a falta de tag no XBRL quer dizer "não calculável", como no Brasil, sem medir o que isso fazia com o M-score (EUA-03); que o caixa operacional americano podia entrar como apresentado (EUA-02).
- **Decisões com entendimento incompleto:** o mapa sem os juros pagos, escrito pelo agente sem perceber que a seção 2 importava a regra 4.1 do v1 (EUA-02); a restrição dos AAERs às avaliadas pelo v1, copiada da lógica das medidas sem estar no texto (EUA-01).
- **Texto ou artigo interpretado errado:** a seção 8 (EUA-01, decidido por Roberto); "cada exercício separado" ainda em aberto (EUA-04). Nenhum artigo foi usado na implementação além da fórmula de Beneish (1999), já congelada no v1.
- **Aproximação apresentada como exata:** não encontrada no código. A frase "muda um número registrado" no modelo do documento depois do resultado era imprecisa (a definição é "pode mudar") e foi corrigida antes de publicar (`a32a1a4`).
- **Fórmula, corte, variável ou transformação mudada sem autorização:** nenhuma fórmula congelada mudou. Duas escolhas de implementação ficaram sem registro: a restrição dos AAERs e o caixa sem o ajuste dos juros (EUA-01 e EUA-02); as demais estão na varredura (anexo A do registro).
- **Mudanças sem documentar:** as de EUA-06 estão só no código ou implícitas.
- **Complexidade desnecessária:** o código do estudo tem um módulo só, com as funções congeladas importadas; o gerador do relatório e o script da contagem corrigida ficam fora do registro. Não vi complexidade sem uso.
- **Casos de borda sem teste:** o caixa operacional com juros pagos (não havia regra para testar); o ranking por exercício (EUA-04); a falta da cópia do dia (EUA-05). O exemplo à mão tem um dado incoerente, que não muda nada (EUA-07).
- **Código certo confundido com validade científica (ou o contrário):** o risco existe na leitura do resultado do v1 americano: a DR positiva do v1 é sobretudo do DPO e do juro implícito, não do M-score (EUA-03). O código certo não diz que o v1 "funciona" nos EUA como funciona no Brasil.
- **Linhas de base inadequadas:** a regra boba é a registrada. Como o M-score americano só existe nas empresas com dívida de longo prazo, ele pode se aproximar do endividamento (hipótese, não calculada).
- **Afirmação sem sustentação ou incerteza ignorada:** o relatório traz os limites inferiores e não interpreta. A previsão 1 tinha um motivo ("o M-score marca parte relevante") que os dados não sustentaram, e foi marcada como não confirmada.
- **Sem rótulo tratado como negativo:** sim, por desenho registrado: a empresa-ano sem 8-K 4.02 na janela conta como negativa na DR. O relatório não diz que ela não tem problema.
- **Desenvolvimento e validação contaminados:** não; as regras vieram congeladas do Brasil, e o mapa americano foi escolhido só por cobertura, antes de qualquer sinal (listas escritas antes da contagem).
- **Integridade temporal quebrada:** não encontrada (EUA-15).
- **Artefatos congelados ou dependências mexidos:** não; os registros batem (EUA-11). Dois testes foram ajustados depois do cálculo, descritos no commit (EUA-17).
- **Instruções de Roberto não seguidas:** dois commits a mais nas rodadas anteriores (9f20965 e c019249), avisados na hora; um hook do ambiente pediu commit durante o cálculo, e o agente esperou o fim para não mudar o commit registrado na execução. Nenhuma regra de sempre foi quebrada.
- **v2 descrito errado:** não nos documentos dos EUA; o relatório do resultado chama o v2 de motor e o v1 de motor, sem chamar o v2 de "evolução".
- **Recomendação de otimização retrospectiva:** nenhuma; nada nesta passada propõe mudar sinal ou corte por causa do resultado.

## A. Decisões revistas (EUA)

| Decisão | Quem pediu | Documentada | Revisão |
| --- | --- | --- | --- |
| Mapa das contas (seção 3.1) | Roberto, regras de cobertura | sim (registrado) | os juros pagos ficaram de fora sem registro (EUA-02) |
| Regras (i) a (vi) | o agente, no exemplo à mão | sim (antes do código) | (i) ganhou no código a regra do valor não numérico (EUA-06c) |
| Regras (vii) a (x) | o agente | sim (notas de procedimento, antes do cálculo) | coerentes com o texto |
| Restrição dos AAERs às avaliadas pelo v1 | ninguém | não | desvio (EUA-01), sem efeito numérico |
| Critérios das previsões | o agente, antes do cálculo | sim (gerador, `4f2b1aa`) | não decidiram nenhuma marcação (EUA-14) |
| Ajustes de dois testes depois do cálculo | o agente | sim (commit `9be6a97`) | coerentes (EUA-17) |
| User-Agent padrão do urllib para o FRED | o agente | sim (`taxa.py`) | o FRED recusa outros; sem dado pessoal |

## B. Desvios possíveis

EUA-02 (aguarda decisão) e EUA-04 (leitura em aberto). EUA-01 é desvio confirmado e resolvido à parte.

## C. Falhas possíveis

Ligação do 8-K à companhia por CIK (EUA-06d); tags alternativas não candidatas que deixam contas "ausentes" quando existem (EUA-03); a perda da cópia do dia (EUA-05).

## D. Achados verificados, separados das hipóteses

- **Verificados:** EUA-01 (o código restringe; a correção não mudou números), EUA-03 (contagens de cobertura), EUA-07, EUA-08, EUA-09, EUA-10 e as conferências sem achado (EUA-11 a EUA-17).
- **Hipóteses:** que o M-score americano se aproxime do endividamento; que tags fora das candidatas cubram parte das contas ausentes; que o ajuste dos juros mude a DR (sentido desconhecido).

## E. Incertezas e a evidência que resolveria cada uma

| Incerteza | Evidência |
| --- | --- |
| Efeito dos juros pagos (EUA-02) | a decisão de Roberto; se for a correção, um recálculo rotulado com `InterestPaidNet` e `InterestPaid` |
| Leitura de "cada exercício separado" (EUA-04) | a decisão de Roberto |
| Conta ausente ou tag diferente (EUA-03) | contagem, por conta, de tags us-gaap fora das candidatas nas empresa-anos sem a conta (diagnóstico do laboratório, portão 3) |
| Proximidade entre M-score e endividamento | o diagnóstico por quintil de alavancagem (laboratório, portão 3) |

## F. Impacto

- **Saídas dos motores:** EUA-02 pode mudar o M-score americano; nada mais muda.
- **Experimentos históricos:** nenhum estudo brasileiro é afetado.
- **Métricas:** a DR, as comparações e a marcação das previsões não mudam com EUA-01; com EUA-02, só um recálculo diria.
- **Reprodutibilidade:** depende de guardar a cópia do dia (EUA-05).
- **Interpretação:** o resultado do v1 americano é sobretudo DPO e juro implícito (EUA-03).
- **Desenvolvimento futuro:** o laboratório dos EUA (portão 3) parte destes diagnósticos, sem mudar o resultado registrado.

## G. Correções recomendadas (sem implementar)

Ver [correções propostas](correcoes-propostas.md).

## Pré-mortem: se o resultado dos EUA estiver errado, por quê

| Causa provável | O que a auditoria fez |
| --- | --- |
| 1. O mapa traduz mal uma conta do v1 (como os juros pagos) | comparação de cada conta com o v1 e o texto; achou EUA-02, que aguarda decisão |
| 2. Versão pública ou t-1 errada no XBRL real | regras refeitas pelo subagente no exemplo; na tabela, t-1 achado em 99,996% das não financeiras, a 365 ou 366 dias em 99,9%, e emenda usada em 1,08% |
| 3. Ligação errada entre o 8-K e a empresa-ano | regras do episódio e da janela conferidas; chaves do CIK iguais nos dois arquivos; ficou a contagem por CIK das entregas de várias companhias (EUA-06d) |
| 4. Erro nas medidas (alinhamento, bootstrap, ordens) | DR, RR e diferenças refeitas à mão das contagens do JSON; funções de medida congeladas do estudo 2, com a mesma semente |
| 5. Leitura errada dos arquivos da SEC | colunas conferidas antes de ler; contagem de linhas em dois modos; cobertura de cada conta coerente com a escrita no pré-registro |

Também descartado: um efeito da restrição dos AAERs (a contagem corrigida saiu igual).
