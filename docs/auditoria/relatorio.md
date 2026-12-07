# Auditoria forense da Fase 0: relatório

> Auditoria só de leitura do código, dos dados e dos resultados, pedida por Roberto em 29/11/2026, em duas passadas: a passada 1 (o estudo dos EUA) e a passada 2 (v1, v2, leitor, pipeline brasileiro, desenho, testes, decisões históricas e produção; o mapa da literatura fica em documento próprio). Os IDs EUA-nn são da passada 1 e os BR-nn, da passada 2. Os achados têm um ID (EUA-nn), uma classificação e uma gravidade, com a evidência completa no [registro de achados](registro-de-achados.md). Alerta, não acusação; nenhuma companhia é citada.

## Resumo em uma página (passada 1, EUA)

**A pergunta.** O resultado registrado do estudo dos EUA (cálculo único de 29/11/2026, commit `9be6a97`) saiu de um código que faz o que o texto registrado manda?

**A resposta curta.** Na quase totalidade, sim. As fórmulas dos sinais, o mapa das contas, a versão pública no corte, o corte, a janela do 8-K, os episódios, as exclusões, as medidas e a marcação das previsões foram conferidos contra o texto registrado e batem; uma conferência independente, feita por um subagente que viu só o texto registrado e os números de entrada, chegou aos mesmos valores do código até a 15ª casa. Todos os registros de SHA-256 batem com os arquivos, o carimbo do registro dos EUA está confirmado no Bitcoin e os relatórios em PT e EN batem com o JSON do resultado.

**Dois pontos de gravidade alta.**
1. **AAERs (EUA-01):** a descrição dos AAERs só contava o alerta do v2 e o da regra boba nas empresa-anos avaliadas pelo v1, uma restrição que a seção 8 não tem. Roberto decidiu pela leitura ao pé da letra; a contagem corrigida, feita à parte, saiu igual à registrada (o desvio não mudou nenhum número). Está documentado em [`docs/eua-depois-do-resultado.md`](../eua-depois-do-resultado.md).
2. **Juros pagos (EUA-02):** o v1 do Brasil tira os juros pagos do caixa operacional (pré-registro do estudo 1, seção 4.1); o mapa americano usa o caixa como apresentado, e o texto dos EUA cita os juros pagos uma vez, na seção 3.1.3, só para tirá-los das candidatas da despesa financeira (correção de 29/11/2026: a primeira versão deste relatório dizia que o texto não falava do assunto). Isso mexe no TATA, no M-score e no lucro que não vira caixa. **Decisão de Roberto (29/11/2026):** o mapa da seção 3.1 é a regra americana; DOCUMENTATION GAP, ALTA para a interpretação, sem mudar o resultado. Nada foi recalculado.

**O que o resultado do v1 nos EUA quer dizer (EUA-03).** O M-score só é calculável em 16,7% das não financeiras americanas (77,7% no Brasil), porque faltam a dívida de longo prazo e a SG&A, e o texto manda tratar conta ausente como "não calculável". Por isso o v1 americano é quase todo salto do DPO e juro implícito: de 4.798 empresa-anos em alerta, 2.867 só pelo DPO, 1.268 só pelo juro, 429 só pelo M-score e 234 por mais de um. Isso explica a taxa de alerta de 11,7% a 16,0% (a prevista era de 25% a 45%), sem nenhum erro de implementação, e muda o que a DR do v1 americano significa: ela mede sobretudo o DPO e o juro implícito.

**Outros pontos.** Uma leitura sobre as métricas de ranking "cada exercício separado" (EUA-04, depois sem desvio); a cópia do `submissions.zip` do dia do cálculo, que só existia neste ambiente efêmero (EUA-05, depois resolvida); e restrições de implementação que estão só no código ou implícitas (EUA-06), além de pontos menores de documentação e de engenharia.

**O que fica de pé.** O resultado registrado não muda. Depois da revisão de Roberto (seção "A revisão de Roberto da passada 1", no fim da passada 1), ele fica com três ressalvas documentadas, sem nenhum número mudado: o desvio dos AAERs sem efeito numérico (EUA-01), o caixa operacional como apresentado (EUA-02) e a reserva do passivo total sem os minoritários de patrimônio, com efeito desconhecido na regra boba (EUA-06e).

## Mapa de cobertura (passada 1)

| Arquivo | Leitura | Motivo |
| --- | --- | --- |
| `chiocca/eua/estudo.py` | inteiro | o código do estudo; relido nesta passada nas funções de amostra, sinais, motores, desfecho, medidas, AAERs e cálculo único |
| `chiocca/eua/mapa.py` | inteiro | o mapa das contas e o Benford |
| `chiocca/eua/relatorio.py` | inteiro | o gerador do relatório e os critérios das previsões (4f2b1aa) |
| `chiocca/eua/registro.py`, `taxa.py`, `notas.py`, `depois_do_resultado.py` | inteiros | o congelamento, a DFF, as notas e a contagem corrigida |
| `chiocca/eua/itens.py` | em parte | `entregas` e `tem_item` (os 8-K); `contagens` é da Fase 0 |
| `chiocca/eua/fsds.py` | em parte | `exige`, `ano_compustat` e as listas de candidatas; o resto é da Fase 0 |
| `chiocca/eua/rotulos.py` | em parte | `tabelas` e `ciks_ligados` (os AAERs) |
| `chiocca/eua/sec.py` | em parte | o cliente, o User-Agent e o manifesto |
| `chiocca/eua/fase0.py`, `pre_registro.py` | não lidos | a Fase 0 e a geração do texto, fora do cálculo |
| `chiocca/sinais/mscore.py`, `dpo.py`, `juro_implicito.py`, `lucro_sem_caixa.py`, `resultado.py`, `chiocca/cdi.py`, `chiocca/corte.py` | inteiros | as funções congeladas do v1 que o estudo chama |
| `chiocca/sinais_amostra.py` | em parte | `alertas` e `decil_superior` |
| `chiocca/v2/motor_v2/motor.py`, `benford.py`, `escore.py` | inteiros | o v2 congelado que o estudo chama |
| `chiocca/v2/estudo2/secundaria.py` | em parte | as funções de medida usadas (taxas, dr, bootstrap, limite, ranking, ordens) |
| `chiocca/variaveis.py` | em parte | os juros pagos e a alavancagem do v1 (para EUA-02) |
| `tests/test_eua_*.py` | inteiros | os testes do estudo dos EUA |
| `tests/test_eua_fase0.py` | em parte | os testes do registro, do carimbo e do manifesto |
| `docs/pre-registro-eua.md` | inteiro | o texto registrado |
| `docs/eua-notas-de-procedimento.md`, `docs/eua-resultado.md`, `docs/en/us-results.md` | inteiros | as notas e o resultado |
| `docs/eua_resultado.json`, `docs/eua_codigo_congelado.json` | inteiros | o resultado e o registro |
| `docs/eua_fase0_numeros.json`, `docs/eua-fase-0.md` | em parte | a cobertura das contas e os números da revisão de 28/11 |
| `data/exemplo_eua.json` | inteiro | o exemplo calculado à mão |
| `resultados/eua/empresa_anos.csv.gz` | em parte | só as colunas de calculabilidade e de alerta, nunca a do desfecho; nenhuma relação nova entre sinal e 8-K foi calculada |
| `data/eua/` (arquivos da SEC) | não lidos | só nomes de arquivo e SHA-256; o estudo não rodou de novo |

## 1. Repositório e testes (EUA)

- **Confirmado:** a suíte inteira passa (ver a seção 7). Os testes do estudo dos EUA conferem o exemplo à mão byte a byte, a reprodução do exemplo pelo código (tolerância de 1e-9), as regras de amostra, mapa, episódios, janelas, medidas e AAERs em dados sintéticos, o registro de congelamento, o carimbo, a igualdade entre os relatórios e o JSON e a recusa de uma segunda execução.
- **Suspeitas e lacunas:** os testes que dependem do resultado pulam (não falham) se o JSON sumir; só o teste do carimbo falharia (EUA-10). Os testes conferem o código contra o exemplo escrito pelo próprio agente; a conferência independente desta passada cobre esse ponto (EUA-13).

## 2. Fórmulas → código (EUA)

Para cada regra: a definição no texto registrado, o código e a comparação.

| Regra | Texto registrado | Código | Resultado |
| --- | --- | --- | --- |
| M-score (oito componentes, TATA pela DFC) | pré-registro do v2, 3.1; estudo 1, 4.1 | `chiocca/sinais/mscore.py` (congelado) | bate; refeito pelo subagente |
| Salto do DPO, decil do exercício | v2, 3.2; estudo 1, 4 | `dpo.py`; `sinais_amostra.alertas` | bate |
| Juro implícito > taxa + 10 p.p. | EUA, 2 e 3.2; v2, 3.2 | `juro_implicito.py`; `cdi.medio` sobre a DFF | bate; janela de 12 meses sem o dia inicial |
| Regra boba (passivo total ÷ ativo total) | EUA, 6; estudo 1, 7 | `estudo.alavancagem`; `alertas` | bate |
| Benford padronizado | v2, 3.3; EUA, 3.1 | `mapa.numeros_do_benford`; `benford.py` (congelado) | bate; contagens e desvio refeitos pelo subagente |
| Escore e alerta do v2 | v2, 4 | `escore.py` (congelado), DEPI pela DVA desligado | bate; a DVA não existe nos EUA (EUA, 3.1) |
| Mapa das contas, reservas e marcas | EUA, 3.1, 3.1.1 e 3.1.3 | `mapa.py` | bate, salvo os juros pagos (EUA-02) |
| Tags escolhidas só por cobertura | EUA, 3.1.1 e 3.1.3 | `fsds.RECEITA_CANDIDATAS`, `AMPLIACOES` | listas escritas antes da contagem; nenhuma tag fora das candidatas; nenhuma relação com desfecho |
| t-1 do mesmo 10-K | EUA, 3.1 | `mapa.datas_anteriores` | bate; t-1 achado em 50.253 de 50.255 não financeiras, a 365 ou 366 dias em 99,9% |
| Versão pública no corte | EUA, 3.3 | `estudo.versoes` | bate; emenda usada em 1,08% das não financeiras |
| Corte (último dia do 4º mês) | EUA, 3.3 | `chiocca.corte.data_corte` (congelado) | bate |
| Episódio de 8-K 4.02 e janela de 12 meses | EUA, 5; notas (vii) e (x) | `estudo.episodios`, `desfecho`, `datas_dos_8k` | bate |
| Exclusões na ordem | EUA, 4; notas (ix) | `estudo.versoes`, `empresa_anos`, `calcula` | bate |
| Medidas, bootstrap e comparações | EUA, 6 | `estudo.medidas` com `secundaria` (congelado) | bate; DR, RR e diferenças refeitas à mão das contagens |
| Descrição dos AAERs | EUA, 8 | `estudo.aaers` | desvio confirmado, sem efeito numérico (EUA-01) |
| Marcação das previsões | EUA, 9 | `relatorio.previsoes` (escrito antes do cálculo) | bate com o texto literal; a regra de arredondamento não decidiu nenhuma marcação (EUA-14) |

- **Confirmado:** EUA-01 (desvio, sem efeito numérico).
- **Suspeitas:** EUA-02 (juros pagos), EUA-04 (ranking por exercício).
- **Limitações:** EUA-03 (cobertura do M-score).
- **Em aberto:** a decisão de Roberto sobre EUA-02 e a leitura de EUA-04.

### 2.1 A taxa de alerta do v1 nos EUA

Só pela tabela por empresa-ano, sem o desfecho, nas 50.255 não financeiras de 2011 a 2024:

| Sinal do v1 | Calculável | Dispara entre as calculáveis |
| --- | ---: | ---: |
| M-score > -1,78 | 8.406 (16,7%) | 560 (6,7%) |
| Salto do DPO no decil | 30.174 (60,0%) | 3.024 (10,0%, por construção) |
| Juro implícito > DFF + 10 p.p. | 11.123 (22,1%) | 1.452 (13,1%) |

Dos 4.798 alertas do v1 entre as 34.984 avaliadas (13,7%): 2.867 só pelo DPO, 1.268 só pelo juro implícito, 429 só pelo M-score e 234 por mais de um sinal; 19.612 avaliadas só têm o DPO calculável. O M-score falta sobretudo pelo LVGI (a dívida de longo prazo ausente em 25.427 empresa-anos) e pelo SGAI (a SG&A ausente em 26.653). Essas faltas batem com a cobertura escrita no pré-registro (seção 3.1.2: dívida de longo prazo em 39,9% e SG&A em 39,6% dos 10-K da amostra), mas a cobertura conjunta do M-score não estava escrita, e a previsão 1 dizia que "o M-score acima de -1,78 marca parte relevante das companhias americanas". No Brasil, a taxa do v1 foi de 49,9%, com 59,8% dos alertas vindos do juro implícito e o M-score calculável em 77,7% das não financeiras. É a distribuição americana somada à regra de conta ausente; não é erro de implementação (EUA-03).

## 3. Pipeline de dados (EUA)

- **Confirmado:** o leitor confere as colunas de cada arquivo antes de ler; a leitura de 2016T1 em dois modos deu as mesmas contagens de linhas ([notas de procedimento](../eua-notas-de-procedimento.md)); os 68 trimestres baixados no dia do cálculo são idênticos aos da Fase 0, e só o `submissions.zip` mudou. Os valores são só da própria companhia, em dólar, na taxonomia us-gaap, com conta ausente como "não calculável", nunca zero.
- **Suspeitas e limitações:** a ligação do 8-K à companhia é pelo CIK, e uma entrega de várias companhias conta para cada CIK (escrito só no código da Fase 0; EUA-06). A falta de tag não distingue "a companhia não tem a conta" de "a companhia usou outra tag" (EUA-03).

## 4. Integridade temporal (EUA)

- **Confirmado:** a versão usada é a última entregue até o corte; t-1 vem do mesmo 10-K; a SIC é a da entrega; o desfecho é um episódio que se abre depois do corte; a taxa média usa os dias do exercício; os AAERs são só descrição. Nenhum dado posterior ao corte entra nos sinais.
- **Ressalva:** o TATA e o M-score americanos seguem o mapa da seção 3.1, e não a regra 4.1 do v1 (EUA-02; Roberto decidiu que o mapa é a regra americana). Isso não é vazamento temporal, é uma questão de especificação.

## 5. Desenho experimental (EUA)

- **Confirmado:** a medida principal é nas avaliadas pelo v1, com bootstrap por companhia (5.959 companhias) e a mesma semente para os três braços; o alerta do v2 sai de todas as empresa-anos que o v2 avalia; a regra boba é o decil do exercício entre as não financeiras.
- **Limitações (só apontadas):** o grupo avaliado pelo v1 é sobretudo o grupo com DPO calculável; o M-score só existe para quem tem as tags da dívida de longo prazo e da SG&A, o que pode aproximá-lo do endividamento, e portanto da regra boba (hipótese, não calculada). O rótulo é a declaração de não confiabilidade (8-K 4.02), não um problema confirmado, e a ausência de 8-K não prova ausência de problema. São seis comparações (três DRs e três diferenças pareadas) e oito previsões, sem correção de testes múltiplos, como registrado.

## 6. Reprodutibilidade (EUA)

- **Confirmado:** os oito registros de SHA-256 batem com os arquivos atuais (as duas diferenças aparentes do leitor seguem as regras escritas desses registros: a linha do interruptor em `secao.py` e a conferência do `ipe.py` só até a medida). O carimbo do registro dos EUA tem três atestações do Bitcoin (blocos 977348, 977351 e 977367), conferidas com a raiz de Merkle dos blocos num explorador público. O SHA-256 do JSON do resultado bate com o carimbo do resultado, que ainda espera as confirmações para o `ots upgrade`. Os relatórios em PT e EN batem com o JSON (teste e conferência à mão). O código recusa uma segunda execução.
- **Fragilidade, resolvida:** a cópia do `submissions.zip` de 29/11/2026, sem a qual o desfecho não pode ser recalculado, e a tabela por empresa-ano só existiam neste ambiente efêmero (EUA-05). Agora estão num repositório privado do projeto, conferidas pelos SHA-256 registrados numa cópia nova.
- **Os números da revisão de 28/11 (EUA):** 68 de 68 trimestres, 5,5 GB dos Financial Statement Data Sets (5.498.729.366 bytes), 1,6 GB do `submissions.zip` da Fase 0 (1.577.451.757 bytes) e 3.308 companhias distintas com 8-K 4.02 de 2009 a 30/04/2026 batem com `docs/eua_fase0_numeros.json` e `docs/eua-fase-0.md`. Os números brasileiros da revisão ficam para a passada 2.

## 7. Execução da suíte e CI

A suíte inteira passa localmente nesta passada (lint, formatação, tipos e testes). O CI de cada commit da passada é relatado job por job na mensagem de fim da passada 1.

## 8. Produção

Ver a seção 14 (passada 2).

## 9. Pendências da passada 1

- A decisão de Roberto sobre os juros pagos (EUA-02): feita (seção seguinte).
- A leitura de "cada exercício separado" nas descritivas (EUA-04): feita (seção seguinte).
- O `ots upgrade` do carimbo do resultado: feito em `a06b1f6`, com três atestações do Bitcoin (blocos 978082, 978083 e 978094) conferidas com a raiz de Merkle dos blocos.

## A revisão de Roberto da passada 1 (29/11/2026, portão 2a)

O critério: vale o texto registrado; dentro dele, a regra específica prevalece sobre a geral; uma correção depois do resultado só entra quando o texto já fixa a regra, sem decisão nova.

| Achado | Decisão | Classificação final | Onde ficou |
| --- | --- | --- | --- |
| EUA-01 | leitura ao pé da letra da seção 8; contagem corrigida | CONFIRMED METHODOLOGICAL DEVIATION + DOCUMENTATION GAP, ALTA; sem efeito numérico | depois do resultado, seção 1 |
| EUA-02 | o mapa da seção 3.1 é a regra americana (opção 1) | DOCUMENTATION GAP, ALTA para a interpretação | depois do resultado, seção 3; autoanálise |
| EUA-03 | registrar a cobertura e a composição, só contagens | EMPIRICAL LIMITATION + DOCUMENTATION GAP, MÉDIA | depois do resultado, seção 4 ("depois do resultado, não pré-registrado") |
| EUA-04 | sem desvio (estudo 2, seção 7.2) | NO ISSUE IDENTIFIED | depois do resultado, seção 5 |
| EUA-05 | guardar os dois arquivos | resolvido | repositório privado `chiocca-dados-privados`; depois do resultado, seção 2 |
| EUA-06 (a a d, f, g) | registrar numa seção própria e datada, com contagens sem desfecho | DOCUMENTATION GAP, BAIXA | depois do resultado, seção 6 |
| EUA-06e | desvio documentado, sem recálculo; a divisão por tag achou 39 das 132 com minoritário dentro do patrimônio líquido | CONFIRMED METHODOLOGICAL DEVIATION + DOCUMENTATION GAP, ALTA | depois do resultado, seção 6 (e); laboratório como candidato exploratório |
| EUA-07 e EUA-08 | só registro | ENGINEERING WEAKNESS e DOCUMENTATION GAP, BAIXA | registro de achados |
| EUA-09 | registro e nota | DOCUMENTATION GAP, BAIXA | depois do resultado, seção 7 |
| EUA-10 | feito depois da entrega da passada 2, em commits próprios (portão 2b) | ENGINEERING WEAKNESS, BAIXA | `45313f9`, `8d30ebc` e `f81c772`; `docs/eua_protecao_registro.json` |
| EUA-18 | registrar | DOCUMENTATION GAP, BAIXA | registro de achados |

A varredura das regras importadas do estudo 1 está no anexo B do registro: nenhuma regra não aplicada e não escrita muda um número registrado (a conta repetida da emenda 8 não ocorre; as marcas não entram em cálculo).

---

# Passada 2: o resto

## 10. Resumo da passada 2, em linguagem simples

**O que foi visto.** As fórmulas do v1 e do v2 contra o texto registrado, com uma segunda conferência independente (o subagente refez os dois exemplos à mão do Brasil só com o texto e as entradas, e chegou aos mesmos números do código); a base "como era na época"; quem lê os dados de 2024 em diante e como o lacre protege essa leitura; o invariante do v2; os números da revisão de 28/11; os testes; as decisões históricas; a produção.

**O que se achou.**
- Nada que mude um resultado registrado do Brasil. Todas as fórmulas conferidas batem com o texto registrado ou, onde ele não detalha, com o catálogo e o docstring do código, que os exemplos à mão já fixavam.
- O desvio já registrado do `montar_base` (BR-01) continua possível de repetir, porque o padrão do arquivo congelado ainda lê até 2025; o aviso e o teste existem, mas não impedem uma chamada manual.
- O contrato do produto diz que nenhum campo diz "fraude", mas a demonstração tem o tipo de caso "Fraude admitida" (BR-02).
- O estudo 1 não pode ser refeito ao vivo neste ambiente, porque faltam os resultados e o armazém (BR-03); aqui, o invariante e a descrição do v2 dentro da amostra só são conferidos pelos registros gravados. O job manual do BR-03 refez tudo fora deste ambiente, em quatro execuções (30/11/2026, 01/12/2026 e 07/12/2026), com todos os números reproduzidos; a 4ª (run 17, `903e782`, na main) passou inteira, e o BR-03 está fechado como resolvido (veja o BR-03 na tabela das correções).
- Várias regras de cálculo estão só no catálogo ou no docstring, não nos pré-registros (BR-04), e a confirmação da frase da seção 12 do pré-registro do v2 não está registrada (BR-05).
- A produção é um site estático e uma API local, sem autenticação, logs ou backup (BR-06).
- As varreduras pedidas no portão 2a (anexo C do registro): todos os filtros, universos, exclusões e regras importadas do v2 e do estudo 2 estão escritos no texto, salvo dois pontos de implementação sem efeito conhecido: a conta da depreciação da DVA escolhida coluna por coluna (BR-12, que não pôde ser verificada aqui, sem a base brasileira) e o rótulo prospectivo pela data, sem a hora (BR-13).

## 11. Mapa de cobertura (passada 2)

| Arquivo | Leitura | Motivo |
| --- | --- | --- |
| `chiocca/sinais/*.py` | inteiros | os sinais do v1 |
| `chiocca/variaveis.py` | em parte | os códigos das contas, a DFC (depreciação e juros pagos) e a alavancagem |
| `chiocca/sinais_amostra.py` | inteiro | amostra e alertas do v1 |
| `chiocca/base.py` | em parte | `como_era` e `duas_leituras` (versão da época e leitura de t+1) |
| `chiocca/montar_base.py`, `chiocca/dados.py` | em parte | os anos padrão e os downloads |
| `chiocca/v2/lacre.py` | inteiro | o lacre e o bloco do estudo |
| `chiocca/v2/comparativo.py` | em parte | a leitura de t+1 e a guarda do lacre |
| `chiocca/v2/estudo2_numeros.py` | em parte | os metadados de 2024 e 2025 |
| `chiocca/v2/motor_v2/motor.py`, `benford.py`, `escore.py`, `dva.py` | inteiros | as três mudanças do v2 |
| `chiocca/v2/motor_v2/avaliacao.py` | em parte | o braço do v2 no estudo 2 |
| `chiocca/v2/motor_v2/lista.py`, `abertura.py`, `registro.py` | não lidos linha a linha | conferidos pelo registro de SHA-256 e pelos testes |
| `chiocca/v2/estudo2/*.py` | em parte | `secundaria` (as medidas) e as chamadas de `como_era` |
| `chiocca/v2/api.py`, `modelos.py`, `demonstracao.py` | em parte | produção e o rótulo de BR-02 |
| `chiocca/v2/leitor/*`, `chiocca/v2/leitor_f1_2/*`, `chiocca/v2/ipe.py` | não lidos linha a linha | conferidos pelos registros, pelos testes e por busca de termos; a separação entre extração, evidência e interpretação não foi conferida linha a linha (limite desta passada) |
| `chiocca/cvm.py`, `enet.py`, `grupos.py`, `metricas.py`, `americanas.py`, `emenda5.py` | em parte ou só por busca | anos lidos e chamadas de `como_era` |
| `chiocca/v2/investigacao.py`, `na_data.py`, `armazem.py`, `monitor.py` e os módulos de texto | só por busca | uso do lacre e termos |
| `tests/` | em parte | os testes de registro, de invariante, de lacre e os que pulam sem dados |
| `data/exemplo_resolvido.json`, `data/exemplo_motor_v2.json` | inteiros | a conferência independente |
| `data/brutos/cvm/` | só nomes, datas e manifesto | nenhum arquivo de 2024 em diante foi aberto |
| `docs/pre-registro.md`, `docs/pre-registro-motor-v2.md` | seções 4, 4.1, 7, emendas 2, 4, 7 e 10; seções 1 a 4, 10 e 12 | as fórmulas e as regras |
| descrições dos PRs | não lidas | limite desta passada; o histórico de commits e o registro de desvios foram usados |

## 12. Fórmulas → código (v1, v2 e leitor)

| Regra | Texto registrado | Código | Resultado |
| --- | --- | --- | --- |
| M-score, oito componentes, TATA pela DFC, conta ausente "não calculável" | estudo 1, 4 e 4.1; v2, 3.1 | `mscore.py` | bate; refeito pelo subagente no exemplo resolvido (M = -1,7932, sem disparo) |
| Juros pagos para o financiamento | estudo 1, 4.1 | `variaveis.le_ordem` (linhas 154 a 160) | bate |
| Salto do DPO, decil do exercício | estudo 1, 4; v2, 3.2 | `dpo.py`; `sinais_amostra.alertas` | bate (salto de 48,3555 no exemplo) |
| Juro implícito > CDI + 10 p.p. | estudo 1, 4; v2, 3.2 | `juro_implicito.py`; `cdi.medio` | bate (9,6667 p.p., sem disparo) |
| Lucro que não vira caixa (só na ficha) | estudo 1, 4 (sem fórmula) | `lucro_sem_caixa.py`: ativo médio | o texto não dá a fórmula; o catálogo e o código usam o ativo médio (BR-04) |
| Peso de ganhos não recorrentes | estudo 1, emendas 2, 4, 5 e 7 | `peso_nao_recorrente.financeiras` | bate (conta-mãe, parte positiva do total, denominador ambíguo recusado) |
| Regra boba: (ativo − PL de nível mais alto) ÷ ativo | estudo 1, 7 e emenda 7 | `variaveis.alavancagem` | bate |
| DEPI pela DVA: só com o DEPI do v1 não calculável, só nos dados abertos, 7.04.01/7.05.01/7.07.01 | v2, 3.1 | `dva.py`; `motor.aplica_depi_dva` | bate; refeito pelo subagente (DEPI = 0,8333; M = -1,9403) |
| Benford: números, desvio, faixas por quantidade, padronização, mínimo de 20 | v2, 3.3 | `benford.py` | bate; refeito pelo subagente (diferença de 2e-13); totais e subtotais contam junto com as contas-filhas, como o texto manda ("os valores diferentes de zero") |
| Escore: maior percentil, `rank(pct=True)`, quantil de 90% com interpolação linear | v2, 4 | `escore.py` | bate |
| Leitor: trecho literal com referência, sem acusação | pré-registro do leitor | `chiocca/v2/leitor*` | só por busca de termos: nenhum "fraude" no leitor, na investigação ou no PDF; conferência linha a linha fora desta passada |

- **Confirmado:** nenhum desvio nas fórmulas do Brasil.
- **Lacunas:** BR-04 (regras só no catálogo ou no docstring).

## 13. v1 × v2

| Aspecto | v1 | v2 |
| --- | --- | --- |
| O que pretende | alertar por regras fixas (M > -1,78, decil do DPO, juro > CDI + 10 p.p., decil do peso) | o mesmo, com três mudanças ligadas a falhas documentadas do v1 |
| Sinais | M-score, DPO, juro (não financeiras); peso (financeiras) | os mesmos, mais o desvio de Benford padronizado nos dois grupos |
| DEPI | só pela DFC | DFC; se não calculável e nos dados abertos, pela DVA |
| Alerta | algum sinal dispara | escore (maior percentil) no quantil de 90% do exercício e do grupo |
| Faltantes | "não calculável" | o mesmo; percentis só entre os calculáveis |
| Ponte | — | invariante: com as três mudanças desligadas, igual ao v1 nas 9.474 empresa-anos (`docs/motor_v2_invariante.json`) |

Nenhum dos dois se afastou da própria especificação nas partes conferidas. A pasta `chiocca/v2/` é a segunda geração da plataforma; o motor v2 é só `chiocca/v2/motor_v2/`.

## 14. Pipeline de dados e integridade temporal (Brasil)

- **Versão da época:** `base.como_era` escolhe a versão mais recente entregue até o corte, pelo `DT_RECEB`; a mesma versão listada duas vezes fica com a data mais tardia (conservador); versão anterior à dos dados abertos vem do ENET, só consolidado; conta repetida com valores diferentes fica "não calculável".
- **Dados de 2024 em diante no disco:** os DFP de 2024, 2025 e 2026 (e FCA, FRE e IPE de 2024) estão no manifesto versionado desde a Fase 1 (07/11/2026) e foram baixados de novo em 23/11. É o desenho original: a proteção é o lacre. Nenhum deles foi aberto nesta auditoria.
- **Quem lê os DFP sem o lacre do v2:** os scripts do estudo 1 (anteriores ao lacre) e os dos estudos congelados. `comparativo.leitura_seguinte` recusa t+1 acima de 2023; `estudo2_numeros.entregas_dfp` lê só metadados de entrega de 2024 e 2025, como a decisão de Roberto de 07/11/2026 permite e o plano do estudo 2 declara; `duas_leituras` não é chamada; `montar_base` tem o padrão de 2010 a 2025 (BR-01).
- **Não conferido:** duplicatas, mapeamento de entidades, reconciliação contábil e cobertura por setor nos dados reais (exigiriam ler os brutos e o armazém, ausentes aqui).

## 15. Desenho experimental (Brasil, só apontado)

- Estudo 1: 13 casos acertáveis; o v1 acertou 7, contra 8,56 esperados ao acaso (análises depois do estudo 1, seção 1): o poder é baixo, como o próprio repositório registra.
- Estudo 2: avaliação secundária de 2024 e 2025 a partir de 31/05/2027, com o v2 como braço (emenda 5); principal a partir de 2030. O v2 dentro da amostra (3 de 13 contra 7 de 13 do v1) é descrição, não teste.
- Dependência entre empresa-anos da mesma companhia (bootstrap por companhia no estudo 2), testes múltiplos sem correção, regra boba registrada e com a mesma janela.

## 16. Reprodutibilidade (Brasil)

- Os registros de SHA-256 batem (EUA-11). O invariante e a descrição do v2 dentro da amostra só são conferidos pelos JSON gravados; a recomputação ao vivo pula neste ambiente (BR-03), e o job manual a refez nas quatro execuções, com o invariante e a lista de 2023 iguais aos registrados.
- Os números da revisão de 28/11 batem: 49,9% (3.345 de 6.704) e 10,1% de não financeiras em alerta; 7 de 13 e 3 de 13 casos; 108,3 e 121 alarmes por acerto.

## 17. Testes

Ver o [registro de achados](registro-de-achados.md), seção dos testes, com as propostas.

## 18. Produção

A API é FastAPI só local (uvicorn em 127.0.0.1), com rotas GET, o lacre e o modo demonstração, sem autenticação nem limite de pedidos; o deploy é só a demonstração estática no GitHub Pages (o deploy da API está adiado por decisão registrada); o CI cobre lint, formatação, tipos, testes em duas versões do Python, auditoria de dependências, testes de tela com axe e a demonstração; quase não há log (quatro chamadas de `logging` no pacote); não há backup além dos manifestos de SHA-256 dos dados baixados (BR-06).

## 19. A revisão de Roberto da passada 2 (30/11/2026, portão 2b)

**Situação final da auditoria.** O resultado dos EUA fica como está, com três ressalvas documentadas ao lado: EUA-01 (sem efeito numérico), EUA-02 (interpretação) e EUA-06e (desvio sem recálculo, efeito desconhecido). Os estudos brasileiros ficam sem achado confirmado. Nenhum arquivo registrado mudou.

| Achado | Decisão de Roberto | Situação |
| --- | --- | --- |
| EUA-10 | proteção do resultado | feito: testes que falham com o carimbo (`45313f9`), recusa pelo carimbo (`8d30ebc`) e registro de SHA-256 (`f81c772`) |
| BR-01 | ponto de entrada de 2010 a 2023 e aviso no topo do como-reproduzir | feito (`431b76e`) |
| BR-02 | texto neutro: "Irregularidade admitida pela companhia" | feito (`ba53d91`); `fraude_confirmada` fica como código interno herdado do gabarito do estudo 1 |
| BR-03 | job manual de 2010 a 2023, sem artefato e com log agregado | executado quatro vezes (30/11/2026, 01/12/2026 e 07/12/2026), com todos os números reproduzidos: a base, os sinais e a amostra do estudo 1 (6.938 empresa-anos não financeiras e 517 financeiras), o invariante do v2, a lista de 2023 e a contagem do BR-12. Na 3ª, 819 testes passaram e 1 falhou, porque os PDFs publicados da demonstração eram anteriores à mudança aprovada do PDF do BR-02 (`038fd2d`), sem diferença de número; depois da republicação oficial (gh-pages `00231b9`), a 4ª execução (run 17, `903e782`, na main, 07/12/2026) passou inteira, com 821 testes passados, 6 pulados pelos mesmos motivos e nenhuma falha: **fechado, resolvido** |
| BR-04 | prática dos próximos pré-registros | nada muda agora |
| BR-05 | uma linha no plano do v2 | feito (`50d73ab`) |
| BR-06 | só quando o deploy for decidido | adiado |
| BR-12 | a contagem no job manual | sem leitura antes do resultado |
| BR-13 | leitura por dia, numa nota datada | feito (`bdbb839`); não é emenda |

As versões em inglês dos seis documentos da auditoria estão em `docs/en/audit/`, com os pares no teste de paridade.
