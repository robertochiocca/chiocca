# Auditoria forense da Fase 0: proteção dos estudos congelados

> O que está congelado, onde, como cada coisa é protegida, as lacunas e a data de cada avaliação. Passada 1: o estudo dos EUA em detalhe e o inventário dos demais; a passada 2 detalha a proteção dos estudos brasileiros, do motor v2 e do leitor. Nenhuma lista lacrada está no repositório, e a auditoria não tenta recuperá-las nem descrevê-las.

## 1. O estudo dos EUA

| O que | Onde | Proteção |
| --- | --- | --- |
| Texto registrado | `docs/pre-registro-eua.md` e `docs/en/us-preregistration.md` (registro `a527b9e`) | carimbo `docs/carimbos/eua-registro.txt` (três atestações do Bitcoin, conferidas); teste do texto igual à saída do gerador e do SHA-256 do texto no carimbo (`tests/test_eua_fase0.py`) |
| Código do estudo (40 arquivos do fecho de importação, inclusive as funções congeladas do v1, do v2 e de `secundaria.py`), o exemplo à mão e o JSON dele, a série DFF, o lock e o Python | `docs/eua_codigo_congelado.json` (congelamento `dd9b662`) | `tests/test_eua_congelado.py` falha com qualquer mudança e confere que os arquivos do Brasil têm o mesmo SHA-256 dos registros do Brasil; `estudo.confere_congelamento` antes de ler qualquer dado |
| Notas de procedimento | `docs/eua-notas-de-procedimento.md` e EN (`c276268`) | texto igual à saída do gerador e às regras do código congelado (`tests/test_eua_notas.py`) |
| Resultado do cálculo único | `docs/eua_resultado.json` (`9be6a97`) | carimbo `docs/carimbos/eua-resultado.txt` (três atestações do Bitcoin, `ots upgrade` em `a06b1f6`; o teste confere o SHA-256 do JSON e o hash do arquivo carimbado no `.ots`); testes do resultado só com agregados e da execução registrada, que falham, em vez de pular, se o JSON sumir com o carimbo no lugar (`45313f9`) |
| Relatórios do resultado | `docs/eua-resultado.md` e `docs/en/us-results.md` | iguais à saída do gerador a partir do JSON (`tests/test_eua_relatorio.py`); números iguais em PT e EN (`tests/test_v2_docs.py`) |
| Recusa de uma segunda execução | `chiocca/eua/estudo.py`, `main` | exige `--calculo-unico`, o registro conferido e os arquivos da SEC baixados no dia; recusa se o resultado existe (`test_calculo_unico_so_com_autorizacao`); fora dos registros, a recusa pelo carimbo (`chiocca/eua/protecao.py`, `8d30ebc`): com o carimbo no repositório, o JSON tem de existir e ter o SHA-256 carimbado, e um segundo cálculo faz `tests/test_eua_protecao.py` falhar no CI |
| Manifesto dos arquivos da SEC do dia do cálculo | `data/eua_manifesto.csv` | os SHA-256 iguais aos da execução registrada no JSON (`test_resultado_so_com_agregados_e_a_execucao_registrada`, `test_manifesto_tem_os_arquivos_da_sec`) |
| Contagem corrigida dos AAERs (depois do resultado, não registrada) | `docs/eua_depois_do_resultado.json` e documentos (`a32a1a4`) | documentos iguais à saída do script; registrado igual ao do resultado; recusa de segunda contagem (`tests/test_eua_depois_do_resultado.py`) |
| Contagens da auditoria e divisão do EUA-06e (depois do resultado, não registradas) | `docs/eua_depois_do_resultado_contagens.json` e `docs/eua_depois_do_resultado_minoritarios.json` (scripts commitados antes de rodar) | documentos iguais à saída do gerador (`tests/test_eua_depois_do_resultado.py`) |
| Gerador do relatório, scripts e JSON depois do resultado | `docs/eua_protecao_registro.json` (`f81c772`), com o carimbo como âncora | `tests/test_eua_protecao.py` falha, nunca pula, se um deles mudar ou sumir |
| Tabela por empresa-ano e `submissions.zip` do dia | `resultados/eua/` e `data/eua/edgar/` (fora do Git, usados pelo laboratório); a cópia durável é a do repositório privado `chiocca-dados-privados` (`360bb0a`; o zip em Git LFS) | SHA-256 registrados (`docs/eua_depois_do_resultado.json`, manifesto e execução do resultado), conferidos numa cópia nova do repositório privado em 29/11/2026; a tabela nunca vai para documento, repositório público ou release pública |

**Lacunas (EUA-05 e EUA-10): fechadas em 29/11/2026.** A cópia do dia e a tabela por empresa-ano estão no repositório privado, conferidas (EUA-05); a cópia de conferência de 1,6 GB foi apagada depois de os SHA-256 baterem, e os originais continuam em `data/eua/` e `resultados/eua/`. Os testes do resultado falham, em vez de pular, com o carimbo no lugar; a recusa de um segundo cálculo também vale pelo carimbo; e o gerador do relatório, os scripts e os JSON depois do resultado estão num registro de SHA-256 (EUA-10, commits `45313f9`, `8d30ebc` e `f81c772`). O `main` congelado não muda: a recusa pelo carimbo age no CI, não dentro dele.

## 2. Inventário dos demais itens congelados (detalhe na passada 2)

| O que | Registro ou lugar | Proteção principal |
| --- | --- | --- |
| Estudo 1 (pré-registro, emendas e código) | `docs/pre-registro.md`; código no registro do estudo 2 | o invariante do v2 e os testes existentes |
| Lacre do produto | `chiocca/v2/lacre.py`, `ULTIMO_EXERCICIO_LIBERADO = 2023`, com o bloco do estudo | testes do lacre; os registros guardam o lacre sem o bloco do estudo |
| Código do estudo 2 (v1) | `docs/estudo_2_codigo_congelado.json` | `tests/test_v2_estudo2_script.py` |
| Gabarito do estudo 2, parte 1 | `docs/estudo_2_gabarito_parte_1_congelado.json`; carimbo `estudo-2-parte-1.txt` | teste do registro e carimbo |
| Lista lacrada do estudo 2 (fora do repositório) | `docs/estudo_2_lista_lacrada.json`; carimbo `estudo-2-lista.txt` | só o SHA-256 e o carimbo; a lista fica com Roberto |
| Motor v2 (código, exemplo, lista) | `docs/motor_v2_codigo_congelado.json`; `docs/motor_v2_lista_lacrada.json`; carimbos `motor-v2-registro.txt` e `motor-v2-lista.txt` | `tests/test_v2_motor_v2_congelado.py`, `tests/test_v2_motor_v2_lista_lacrada.py` |
| Leitor (f1-1 e f1-2) | `docs/leitor_congelado.json`; `docs/leitor_congelado_f1_2.json` | `tests/test_v2_leitor.py`, `tests/test_v2_leitor_f1_2.py` (com as regras próprias do interruptor e da conferência "até a medida") |

Nesta passada, um script independente dos testes recalculou o SHA-256 de cada arquivo de cada registro, e todos batem com os arquivos atuais (EUA-11).

## 3. Datas de avaliação

| Avaliação | Data |
| --- | --- |
| Estudo dos EUA, cálculo único | feito em 29/11/2026 |
| Estudo 2, avaliação secundária, com o braço do v2 (emenda 5) | numa sessão a partir de 31/05/2027 |
| Estudo 2, gabarito da parte 2 e avaliação principal | a partir de 01/01/2030 |
| Motor v2, teste prospectivo próprio com os exercícios de 2026 | com pré-registro próprio, depois da avaliação de 2027 |

---

## 4. Passada 2: a proteção dos estudos brasileiros

| Item | Proteção | Lacuna |
| --- | --- | --- |
| Lacre do produto (`ULTIMO_EXERCICIO_LIBERADO = 2023`, data máxima 31/12/2024) | todo acesso do v2 passa por `garantir_liberado` ou `so_liberados`; `comparativo.leitura_seguinte` recusa t+1 acima de 2023; o monitor só registra metadados e hash depois de 31/12/2024 (decisão de 07/11/2026) | os scripts do estudo 1 são anteriores ao lacre; o padrão do `montar_base` lê até 2025 (BR-01: desde 30/11/2026, o ponto de entrada `montar_base_ate_2023` e o aviso no topo do como-reproduzir) |
| Bloco do estudo em `lacre.py` (2024 e 2025 só para os scripts dos estudos) | lido só por `estudo2/abertura.py` e `motor_v2/abertura.py`; os registros guardam o lacre sem o bloco | nenhuma encontrada |
| Brutos de 2024 em diante no disco (DFP 2024 a 2026; FCA 2024 a 2026; FRE e IPE 2024) | manifesto versionado desde 07/11/2026; leitura só pelos caminhos acima | a proteção é por código, não por ausência dos arquivos |
| Código do v1 e do estudo 2 | `docs/estudo_2_codigo_congelado.json` e o teste do script | — |
| Motor v2 | registro, exemplo à mão, invariante registrado, lista lacrada e carimbos | o invariante só é refeito com os dados do estudo 1 (BR-03: o job manual de 2010 a 2023 refez o invariante nas quatro execuções, de 30/11/2026, 01/12/2026 e 07/12/2026, e ele bateu; a 4ª, run 17 em `903e782`, na main, passou inteira, e o BR-03 está fechado como resolvido) |
| Leitor | dois registros, com a regra do interruptor e a conferência até a medida | — |
| Gabarito, parte 1 | registro e carimbo | — |

Os testes de congelamento passam nesta passada, e o script independente da passada 1 confirmou os SHA-256 de todos os arquivos registrados.
