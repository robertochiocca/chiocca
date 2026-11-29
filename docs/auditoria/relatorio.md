# Auditoria forense da Fase 0: relatório

> Auditoria só de leitura do código, dos dados e dos resultados, pedida por Roberto em 29/11/2026. Este documento é preenchido em duas passadas: a passada 1 (o estudo dos EUA) está aqui; a passada 2 (v1, v2, leitor, pipeline brasileiro, desenho, testes, decisões históricas, produção e o mapa da literatura) entra depois. Os achados têm um ID (EUA-nn), uma classificação e uma gravidade, com a evidência completa no [registro de achados](registro-de-achados.md). Alerta, não acusação; nenhuma companhia é citada.

## Resumo em uma página (passada 1, EUA)

**A pergunta.** O resultado registrado do estudo dos EUA (cálculo único de 29/11/2026, commit `9be6a97`) saiu de um código que faz o que o texto registrado manda?

**A resposta curta.** Na quase totalidade, sim. As fórmulas dos sinais, o mapa das contas, a versão pública no corte, o corte, a janela do 8-K, os episódios, as exclusões, as medidas e a marcação das previsões foram conferidos contra o texto registrado e batem; uma conferência independente, feita por um subagente que viu só o texto registrado e os números de entrada, chegou aos mesmos valores do código até a 15ª casa. Todos os registros de SHA-256 batem com os arquivos, o carimbo do registro dos EUA está confirmado no Bitcoin e os relatórios em PT e EN batem com o JSON do resultado.

**Dois pontos de gravidade alta.**
1. **AAERs (EUA-01):** a descrição dos AAERs só contava o alerta do v2 e o da regra boba nas empresa-anos avaliadas pelo v1, uma restrição que a seção 8 não tem. Roberto decidiu pela leitura ao pé da letra; a contagem corrigida, feita à parte, saiu igual à registrada (o desvio não mudou nenhum número). Está documentado em [`docs/eua-depois-do-resultado.md`](../eua-depois-do-resultado.md).
2. **Juros pagos (EUA-02):** o v1 do Brasil tira os juros pagos do caixa operacional (pré-registro do estudo 1, seção 4.1); o mapa americano usa o caixa como apresentado, e o texto dos EUA não fala do assunto. Isso mexe no TATA, no M-score e no lucro que não vira caixa. **Aguarda decisão de Roberto.** Nada foi recalculado.

**O que o resultado do v1 nos EUA quer dizer (EUA-03).** O M-score só é calculável em 16,7% das não financeiras americanas (77,7% no Brasil), porque faltam a dívida de longo prazo e a SG&A, e o texto manda tratar conta ausente como "não calculável". Por isso o v1 americano é quase todo salto do DPO e juro implícito: de 4.798 empresa-anos em alerta, 2.867 só pelo DPO, 1.268 só pelo juro, 429 só pelo M-score e 234 por mais de um. Isso explica a taxa de alerta de 11,7% a 16,0% (a prevista era de 25% a 45%), sem nenhum erro de implementação, e muda o que a DR do v1 americano significa: ela mede sobretudo o DPO e o juro implícito.

**Outros pontos.** Uma leitura em aberto sobre as métricas de ranking "cada exercício separado" (EUA-04); a cópia do `submissions.zip` do dia do cálculo, que só existe neste ambiente efêmero (EUA-05); e restrições de implementação que estão só no código ou implícitas (EUA-06), além de pontos menores de documentação e de engenharia.

**O que fica de pé.** O resultado registrado não muda. Até a decisão sobre os juros pagos, ele fica com a ressalva da seção 4 deste relatório.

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
- **Ressalva:** até a decisão sobre os juros pagos (EUA-02), o TATA e o M-score americanos seguem o mapa da seção 3.1, e não a regra 4.1 do v1. Isso não é vazamento temporal, é uma questão de especificação.

## 5. Desenho experimental (EUA)

- **Confirmado:** a medida principal é nas avaliadas pelo v1, com bootstrap por companhia (5.959 companhias) e a mesma semente para os três braços; o alerta do v2 sai de todas as empresa-anos que o v2 avalia; a regra boba é o decil do exercício entre as não financeiras.
- **Limitações (só apontadas):** o grupo avaliado pelo v1 é sobretudo o grupo com DPO calculável; o M-score só existe para quem tem as tags da dívida de longo prazo e da SG&A, o que pode aproximá-lo do endividamento, e portanto da regra boba (hipótese, não calculada). O rótulo é a declaração de não confiabilidade (8-K 4.02), não um problema confirmado, e a ausência de 8-K não prova ausência de problema. São seis comparações (três DRs e três diferenças pareadas) e oito previsões, sem correção de testes múltiplos, como registrado.

## 6. Reprodutibilidade (EUA)

- **Confirmado:** os oito registros de SHA-256 batem com os arquivos atuais (as duas diferenças aparentes do leitor seguem as regras escritas desses registros: a linha do interruptor em `secao.py` e a conferência do `ipe.py` só até a medida). O carimbo do registro dos EUA tem três atestações do Bitcoin (blocos 977348, 977351 e 977367), conferidas com a raiz de Merkle dos blocos num explorador público. O SHA-256 do JSON do resultado bate com o carimbo do resultado, que ainda espera as confirmações para o `ots upgrade`. Os relatórios em PT e EN batem com o JSON (teste e conferência à mão). O código recusa uma segunda execução.
- **Fragilidade:** a cópia do `submissions.zip` de 29/11/2026, sem a qual o desfecho não pode ser recalculado, e a tabela por empresa-ano só existem neste ambiente efêmero (EUA-05).
- **Os números da revisão de 28/11 (EUA):** 68 de 68 trimestres, 5,5 GB dos Financial Statement Data Sets (5.498.729.366 bytes), 1,6 GB do `submissions.zip` da Fase 0 (1.577.451.757 bytes) e 3.308 companhias distintas com 8-K 4.02 de 2009 a 30/04/2026 batem com `docs/eua_fase0_numeros.json` e `docs/eua-fase-0.md`. Os números brasileiros da revisão ficam para a passada 2.

## 7. Execução da suíte e CI

A suíte inteira passa localmente nesta passada (lint, formatação, tipos e testes). O CI de cada commit da passada é relatado job por job na mensagem de fim da passada 1.

## 8. Produção

Passada 2.

## 9. Pendências da passada 1

- A decisão de Roberto sobre os juros pagos (EUA-02).
- A leitura de "cada exercício separado" nas descritivas (EUA-04).
- O `ots upgrade` do carimbo do resultado, quando o Bitcoin confirmar.
