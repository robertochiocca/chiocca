# Roadmap: o plano até o fim de 2027

O plano é de Roberto, de 25/12/2026, e entrou no lugar do que estava vencido aqui. As ideias sem data ficam na segunda parte, sem compromisso. Nada disto entra no produto sem passar pela [política de sinais](politica-de-sinais.md), e nada muda o estudo 1.

## A direção

O Chiocca existe para achar fraude contábil. Daqui para a frente: frenético na busca, duro na prova.

- Toda sessão de trabalho tem de ter pelo menos um item que melhore a busca ou a prova.
- A prioridade desde 25/12/2026, por decisão de Roberto: o v1 não mostrou ligação com as quedas, e o v3 e os dados novos passam a ser a prioridade.
- As fichas do laboratório vêm em pacote: Roberto aprova várias de uma vez, e elas rodam em fila, uma por vez.
- Regra nova só por erro que já aconteceu. Documento novo só se servir a um experimento, a uma autópsia ou substituir um antigo.
- O que não muda: nenhum teste é afrouxado para passar, nenhum resultado é escondido, e nenhuma companhia que só tem alerta é chamada de fraudulenta. O estudo 1, o v1, o v2, os registros, os carimbos e o lacre ficam como estão.

## Os problemas e as soluções

| | O problema | A solução | Em 25/12/2026 |
| --- | --- | --- | --- |
| 1 | O v1 não se separa do acaso: 7 de 13 casos, contra 7,37 esperados. | Testá-lo já nas republicações de 2010 a 2022 e construir o v3. | Testado: não apareceu ligação do alerta com as quedas ([BR-EXP-002](laboratorio/brasil/relatorios/BR-EXP-002-v1.md)). Pela leitura escrita antes, o v3 precisa de outros sinais. |
| 2 | Metade das empresa-anos fica em alerta, e 59,8% desses alertas vêm só do juro implícito. | Orçamento fixo por ano e sinais medidos em dinheiro sobre o ativo. | Testado no [BR-EXP-003](laboratorio/brasil/relatorios/BR-EXP-003-v2.md): a melhor de três candidatas não venceu a regra boba nem o histórico de republicações. Os dados novos também não deram candidata ao v3 ([BR-EXP-007](laboratorio/brasil/relatorios/BR-EXP-007-v2.md) e [BR-EXP-006](laboratorio/brasil/relatorios/BR-EXP-006-v2.md), em 26/12/2026). |
| 3 | O teste de 2027 é mais fraco do que o escrito: a taxa de 4,7% foi contada em todas as companhias e com a última versão. | Refazer a taxa e o poder e registrar por emenda. | Refeitos e registrados na [emenda 7](pre-registro-estudo-2.md), aprovada por Roberto em 25/12/2026. O script das três leituras descritivas dela está registrado e só roda depois do teste. |
| 4 | O desfecho está sujo: há republicação que é só erro de escala, com o patrimônio mudando exatamente mil vezes. | Separar erro de escala, quedas e aumentos, e avisar no produto. | Feito. Por decisão de Roberto, a conta do erro de escala fica a exata, sem folga. |
| 5 | O site dizia "Condenação da CVM" sem a decisão final conferida. | "Processo da CVM" agora, e uma tabela conferida por Roberto depois. | O rótulo novo está no ar. A tabela está em branco, para Roberto preencher. |
| 6 | Havia nomes de pessoas no histórico do `dados-brutos`. | Limpar o histórico. | Limpo. Falta o suporte do GitHub apagar os commits antigos. |
| 7 | Quem é de fora não repetia os testes. | Testes presos ao commit do inventário. | Feito. |
| 8 | A prova das listas lacradas depende de um ambiente Python que não estava guardado. | Guardar o ambiente e ensaiar com o estudo 1. | Guardado no repositório privado e ensaiado: 3.884 de 3.884 números do estudo 1 iguais, só com essas cópias ([inventário](auditoria/inventario-dados-brutos.md)). |
| 9 | Há processo demais e ninguém de fora usando. | Menos documento, autópsias de casos públicos e leitores de fora. | A primeira autópsia, a da Americanas, foi aprovada por Roberto para prévia e depois para o site oficial, em 25/12/2026. A página "Como funciona", para quem nunca leu um balanço, foi aprovada por Roberto em 26/12/2026 e virou página do site. |

A régua a vencer é a regra boba: 26,8 alarmes por acerto, contra 108,3 do v1.

## As fases

- **Fase 0, até 05/01/2027:** consertar o que é público. Sai dela: o site corrigido, o histórico limpo, o README e o PR 27.
- **Fase 1, até 20/01/2027:** medir o que já temos. Sai dela: o BR-EXP-002, o poder corrigido, a regra boba ao lado do acaso e a emenda 7, registrada em 25/12/2026.
- **Fase 2, até 28/02/2027:** caçar sinais. Sai dela: o BR-EXP-003, o 004 e o 005. O [003](laboratorio/brasil/relatorios/BR-EXP-003-v2.md) rodou em 25/12/2026, e nenhuma candidata passou; depois dele, a republicação anual de 2018 a 2022 está gasta, e nenhum outro sinal é medido contra ela. O [004](laboratorio/brasil/relatorios/BR-EXP-004-v1.md) rodou em 25/12/2026, e o 005 foi engavetado no mesmo dia: ele explica os alarmes do v1, e o v3 não parte dele. Os [dados novos](dados-novos.md) foram contados no mesmo dia, e Roberto aprovou três fichas feitas com eles: o 007, o 008 e o 006. Elas rodaram nessa ordem, uma de cada vez, cada uma depois de enviada. O [007](laboratorio/brasil/relatorios/BR-EXP-007-v2.md) rodou em 26/12/2026: a melhor de três candidatas não venceu a regra boba nem o histórico de problemas, e o problema no documento de 2018 a 2022 está gasto. O [008](laboratorio/brasil/relatorios/BR-EXP-008-v1.md) rodou no mesmo dia: o índice de pesos aprendidos passou pela porta na versão de pesos iguais, que em 2010 a 2016 acertou mais que o sorteio e que a regra boba. Isso não era um teste: ela foi para a medida única do 006. O [006](laboratorio/brasil/relatorios/BR-EXP-006-v2.md) rodou por último, também em 26/12/2026: nem a conduta da companhia nem o índice passaram, e o trimestre reapresentado para menos de 2018 a 2022 está gasto. O [009](laboratorio/brasil/relatorios/BR-EXP-009-v1.md) rodou em 27/12/2026: de três mudanças no índice de pesos iguais, a melhor não passou pela porta, e o índice continua na versão 1. Em 28/12/2026, Roberto decidiu que nenhuma outra mudança na fórmula do índice é testada nos exercícios já usados do Brasil e dos EUA.
- **Fase 3, uma por mês a partir de janeiro de 2027:** autópsias de casos públicos, começando pela Americanas. É texto com o que o produto já mostra, não é a metamorfose forense.
- **Fase 4:** a confirmação dos EUA (o [resultado do primeiro estudo](eua-resultado.md) é de 29/11/2026). Roberto lê até 15/03/2027; congelamento e carimbo até 31/03/2027.
- **Fase 5, de março a 15/05/2027:** era a do motor v3 e do pré-registro do estudo 3, e fica sem eles: nenhuma candidata das fichas 003, 006 e 007 passou. Por decisão de Roberto de 25/12/2026, nesse caso o v3 não é escrito, e nenhum outro desfecho é procurado em 2010 a 2022. Sobram a lista lacrada do exercício de 2026 (fase 7) e os exercícios novos. Em 28/12/2026, Roberto decidiu testar neles dois braços: a versão 1 do índice e a demora para entregar. O [rascunho do pré-registro](pre-registro-dois-bracos-rascunho.md) espera a leitura de Roberto até 28/02/2027 e a aprovação junto com os dois programas, já escritos e testados só com dados inventados; o congelamento é até 31/03/2027.
- **Fase 6, a partir de 31/05/2027:** a avaliação secundária do estudo 2, publicada como sair, com a regra de saída aplicada. Dela depende também o teste próprio do motor v2 (fase 7).
- **Fase 7, de maio a dezembro de 2027:** a lista lacrada do exercício de 2026, gravada de 03/05/2027 a 07/05/2027, antes dos primeiros ITRs de 2027, que já mostram correções; e, de junho a dezembro, a conferência do portão A da metamorfose. Cada um dos dois braços tem a própria lista; a do motor v2 fica para depois: em 29/12/2026, Roberto decidiu esperar a avaliação do estudo 2, e nada do v2 é registrado nem medido antes dela. Se ela mostrar associação, o [rascunho](pre-registro-motor-v2-2026-rascunho.md) volta, com as listas a partir do exercício de 2027. Se não mostrar, o teste próprio do v2 para ali. (O plano punha a lista de junho em diante. Roberto pediu o acerto da data em 26/12/2026.)
- **De 2028 em diante:** uma lista lacrada por ano. As leituras dos dois braços são só duas: depois de 30/04/2030 e depois de 30/04/2032 (decisão de Roberto de 28/12/2026).
- **A Europa, sem data:** o [reconhecimento dos dados](europa-reserva.md) espera o site da fonte voltar: o agente tenta uma vez no começo de cada sessão (decisão de Roberto de 28/12/2026). Em 01/01/2027, o site também não abriu fora da rede do agente, e a regra continua (decisão de Roberto de 02/01/2027). O alvo é medir, uma vez só, a versão 1 congelada. Quando o site abrir, o agente lê as condições de uso, conta os relatórios pelos arquivos prontos do índice, e não pela API, como os donos do site pediram em 22/10/2026, lê a amostra e [simula as chances](../chiocca/laboratorio/europa/chances.py), sem ler nenhuma correção. A ficha só vem depois de Roberto ver se os dados servem. O plano B é o ESAP, o portal oficial da União Europeia, operado pela ESMA, que [deve abrir ao público até julho de 2027](https://www.esma.europa.eu/esmas-activities/data/european-single-access-point-esap). Nada é baixado dele, e ainda não se sabe se ele terá os exercícios antigos: a página da ESMA não diz.
- **Quando os dados da Europa servem:** se as condições de uso deixarem e houver pelo menos 80% da amostra com nota, quatro dos seis ingredientes com as contas em metade dos que têm nota, e 80% de chance de aparecer a ligação, com 4% de correções e o índice acertando 2 vezes o sorteio. O agente escreveu esta régua antes de qualquer dado, e Roberto a aceitou em 28/12/2026.
- **O artigo, sem data:** o [esqueleto](artigo-esqueleto.md) junta num quadro todos os testes já feitos, também os que falharam. São só tópicos: o texto final é de Roberto, e a decisão de enviar também (pedido de Roberto de 29/12/2026).
- **Sem data:** a apresentação a professores fica para quando Roberto estiver na faculdade. O teste com três pessoas, previsto para janeiro de 2027, saiu do plano (decisões de Roberto de 25/12/2026).

## Ideias sem data

Em 26/12/2026, Roberto decidiu não baixar mais notas explicativas: as ideias abaixo que precisam de mais delas ficam paradas.

Para o motor, sempre com pré-registro:

- Juro implícito: separar da despesa financeira a variação cambial e os juros de arrendamento, pelas notas explicativas, antes de comparar com o CDI.
- Accruals discricionários por setor e ano, pelo Jones modificado e pelo modelo de margem, com pelo menos 10 empresas por setor-ano (Peasnell, Pope e Young 2000, pp. 11 e 15). O Quadro 03 de Paulo (2007, p. 168) serve de lista de conferência.
- Dechow e Dichev (2002) só com defasagem, porque o modelo usa o caixa de t+1.
- F-score de Dechow e outros (2011).
- Lucro logo acima de zero ou do lucro do ano anterior (Martinez 2001, pp. 72-80).
- Parecer do auditor como sinal: só em exercícios novos (BR-21 do [registro de achados](auditoria/registro-de-achados.md)).
- Cortes por setor ou recalibrados para o Brasil.
- Intervalo de 24 meses entre o período de calibração e o de teste.
- Regra para casos que se estendem por vários anos, com teste automático para ano de dados faltando e para identificador de caso trocado: foi o erro que Walker apontou em 2021 em Bao et al. (2020) e que o erratum de 2022 reconheceu.
- Dados trimestrais (ITR), para casos como o do IRB.
- Teste de retorno das ações, com `data.py`, `metrics.py` e `ratios.py` da Calahonda.
- Aprendizado supervisionado só exploratório: 13 casos acertáveis não bastam para treinar e validar um modelo, e nenhum texto do projeto afirma que machine learning ganha do logit. Qualquer modelo (Isolation Forest, XGBoost) só com base rotulada confiável, validação fora da amostra e comparação contra o motor v1 e a regra boba.

Já saíram daqui para um pré-registro: o v1 sem mudança nos exercícios lacrados, as métricas de ranking, o lift, o bootstrap pareado e a antecedência do alerta (no [do estudo 2](pre-registro-estudo-2.md)) e o DEPI pela DVA (no [do motor v2](pre-registro-motor-v2.md)).

Para o produto, só como contexto, sem alerta:

- Validar no Brasil o Altman Z'' e o Piotroski F antes de qualquer uso como alerta.
- Accruals ÷ ativo médio, com percentil (Sloan 1996, p. 6).
- SMTH1 = −σ(lucro ÷ AT) ÷ σ(CFO ÷ AT) em 5 anos, exigindo 5 DFPs públicas na data de referência (Gonçalves et al. 2024, pp. 10-11).
- Comparação de versões de notas explicativas entre exercícios; versões anteriores do Formulário de Referência (só no ENET); reconhecimento de texto em PDF sem camada de texto; notas explicativas de ITR.
- Monte Carlo e cenários de stress só como teste de robustez dos indicadores, nunca como detector.
- LLM no leitor: fora, por decisão de Roberto. O leitor é só extrativo. Se voltar, cada citação passa pela mesma conferência literal.
- Docker e deploy com observabilidade.
- Os testes da API usam o `TestClient` com o httpx, e o Starlette avisa que essa combinação está obsoleta. Revisar quando o Starlette mudar.

## Não fazer

- Não copiar o CSV do JarFraud/FraudDetection para o repositório: é derivado da Compustat.
- Não usar as zonas do Z' no Z'' nem os coeficientes de 1979 como régua.
