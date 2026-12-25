# Emenda 7 ao pré-registro do estudo 2 (rascunho)

**Situação: rascunho, não registrado.** Escrito em 25/12/2026 a pedido de Roberto (decisão de Roberto de 25/12/2026, item 8b). Nada mudou: nem o [pré-registro do estudo 2](pre-registro-estudo-2.md), nem o código congelado, nem as listas lacradas, nem os carimbos. A emenda só vale se Roberto a aprovar; registrada, ela entra na seção 13 do pré-registro, como as outras. O teste principal (seção 7.2) e a regra de saída da [política de sinais](politica-de-sinais.md) não mudam.

## O problema

A seção 4.2 diz que 4,7% das empresa-anos tiveram republicação relevante de 2013 a 2022, e a seção 7.2 calcula o poder do teste com essa taxa. Ela foi contada em todas as companhias e com a última versão de cada DFP. O teste usa outra conta: só as não financeiras avaliadas pelo v1, e só a versão que era pública na data de corte. Contada assim, a taxa é menor, e o teste é mais fraco do que o escrito.

| | Escrito no pré-registro | Contado como o teste conta |
| --- | --- | --- |
| Republicações e empresa-anos comparadas, de 2013 a 2022 | — | 169 em 4.487 |
| Taxa | 4,7% | 3,8% |
| Taxa sem o erro de escala | — | 3,2% |
| Taxa só das quedas | — | 2,3% |
| Poder, se a chance de republicar for 1,5 vez maior em alerta (conta da seção 7.2) | 45% | 39% |
| Poder, se for 2 vezes maior (a mesma conta) | 82% | 74% |

A conta da seção 7.2 é aproximada. A simulação do próprio teste, com as empresa-anos de 2021 e 2022 e os alertas que elas tiveram, dá mais uma informação. Se a chance de republicar for 2 vezes maior em alerta, "associação positiva" sai em 71% das vezes, e as duas conclusões que a política de sinais exige juntas, em 24%. Se for 1,5 vez maior, 37% e 11%. Os números saem de `docs/republicacoes_numeros.json` (`python -m chiocca.v2.republicacoes`), que não cruza nenhum alerta com republicação.

## Texto proposto

1. **A taxa e o poder corrigidos.** A taxa esperada da seção 4.2, contada como o teste conta, é de 3,8% (169 republicações em 4.487 empresa-anos, de 2013 a 2022), e não de 4,7%. O poder da seção 7.2, pela mesma conta, é de 0,39 para uma razão de taxas de 1,5 e de 0,74 para 2,0, e não de 0,45 e 0,82. Pela simulação do próprio teste, com a razão de 2,0, a chance de sair "associação positiva" é de 71%, e a de sair junto "o motor separa melhor que a regra boba" é de 24%. Por isso, "sem evidência de associação" não prova que não haja ligação entre o alerta e as republicações.
2. **O que já era público.** As republicações de 2024 estão nas DFP de 2025 públicas no corte de 30/04/2026. Já eram públicas quando o pré-registro foi registrado (15/11/2026), quando a lista do v1 foi lacrada (21/11/2026) e quando a do v2 foi lacrada (23/11/2026). As de 2025 só aparecem nas DFP de 2026, no corte de 30/04/2027.
3. **Quem do projeto já olhou as republicações de 2024.** A seção 4.3 diz que ninguém as calcula nem olha antes de a lista estar lacrada.
   - (a) **Na busca da parte 1 do gabarito, algumas foram vistas.** De 15/11/2026 a 19/11/2026, antes de a lista do v1 ser lacrada, Roberto e o Claude (claude.ai) leram documentos públicos sobre refazimentos e reapresentações, como a seção 5 manda. O [registro da busca](gabarito-estudo-2-parte-1-busca.md) mostra duas companhias que reapresentaram números de 2024. Nenhuma virou caso do gabarito. O motor v1 já estava fixado, e a lista saiu do código congelado, sem essa informação.
   - (b) **No ambiente do agente, nenhuma foi calculada.** Pelo código e pelos registros do repositório, até 25/12/2026 nenhuma comparação entre a versão de 2024 usada e o comparativo de 2024 da DFP de 2025 foi calculada, gravada ou mostrada, e o código da contagem recusa os exercícios depois do lacre. As vezes conhecidas em que os arquivos da DFP de 2024 e 2025 foram processados já estão escritas: nas montagens da base de 07/11/2026 (emenda 3, item 1) e de 23/11/2026 (achado BR-01 do [registro de achados](auditoria/registro-de-achados.md)); no cálculo das duas listas, que lê a DFP de 2025 só como entrada do motor (seção 4.3); e na leitura dos nomes das colunas do zip da DFP de 2024, sem nenhum valor (achado BR-17).
   - (c) **Fora do ambiente do agente:** [Roberto preenche. Além das duas do item (a), ninguém olhou nenhuma republicação de 2024; ou alguém olhou: quem, pelo papel no projeto, quando e o quê. A revisão externa de 25/12/2026 entra aqui.]
4. **Três leituras só descritivas.** Elas saem ao lado do teste da seção 7.2, sem critério de resultado e sem a expressão "associação positiva":
   - **sem erro de escala:** a mesma DR, contando como sem republicação a empresa-ano em que o patrimônio e o lucro mudam exatamente mil vezes;
   - **só as quedas:** a mesma DR, só com as republicações que diminuem o patrimônio ou o lucro;
   - **dentro dos decis:** a DR da republicação relevante dentro dos decis de alavancagem de cada exercício, pela conta do [BR-EXP-002](laboratorio/brasil/BR-EXP-002-v1.md).

   Cada uma sai com a DR e o intervalo unilateral de 95%, com a semente e as 10.000 reamostragens por companhia da seção 7.2. Nas duas primeiras, a regra boba sai ao lado; na terceira não, porque ela é o próprio decil mais endividado. No braço do v2 (emenda 5), saem as mesmas três.
5. **O código das três leituras.** Um script próprio, fora do código congelado, escrito, testado com dados sintéticos e registrado pelo SHA-256 antes de 31/05/2027. Ele só roda depois de o resultado do teste da seção 7.2 estar gravado num commit.
6. **O que não muda.** O teste principal, a medida, a semente, os critérios, as datas e as previsões da seção 7; a regra de saída da política de sinais; as listas lacradas, o SHA-256 delas, o código congelado, o manifesto, os carimbos e as emendas 1 a 6. Nenhuma das três leituras muda a conclusão do teste nem serve para reabri-la.

## Pontos para Roberto decidir antes de registrar

- **O item 3(c).** Só Roberto pode preencher. Se alguém olhou, a emenda vale do mesmo jeito, e o relatório da avaliação diz isso ao lado do resultado de 2024.
- **A frase da página "Estado do Chiocca" e da política de sinais.** As duas dizem que, "pela regra do pré-registro, ninguém do projeto as calcula nem olha antes da avaliação". É a regra, mas o item 3(a) mostra que duas já tinham sido vistas. O agente recomenda acrescentar isso à frase quando a emenda for registrada. O site só muda com a aprovação de Roberto.
- **O erro de escala.** O texto usa "exatamente mil vezes". Com uma folga de até 0,5%, os erros de escala de 2010 a 2022 passam de 35 para 40. O agente recomenda a conta exata, que não pede escolher uma folga.
