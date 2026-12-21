# Mapa dos arquivos

> **Aprovado por Roberto em 15/12/2026.** Pedido de Roberto de 15/12/2026 ("a organização dos arquivos"): cada arquivo numa pasta pela função, e nada de que um número dependa morando só no ambiente. Nenhum arquivo existente se move; a estrutura nova vale para o que for gravado daqui em diante; o `estudo-2-dados` e os manifestos em `data/` não mudam. Na aprovação, Roberto aprovou também a mudança (f) e pediu o índice por função (seção 6). Este documento é gerado de `docs/mapa_dos_arquivos.json` e dos manifestos (`python -m chiocca.mapa_dos_arquivos --documentos`), com teste.

## 1. As funções, onde moram e o que as protege

"Ambiente" é a máquina da sessão: some quando a sessão acaba. "Público" é o repositório `robertochiocca/chiocca`; "privado" é o `chiocca-dados-privados`.

| Função | Onde mora | Quem escreve | O que protege | Quem pode ler |
| --- | --- | --- | --- | --- |
| Código e testes | `chiocca/`, `tests/`, `web/`, `scripts/` e `.github/` no público; o branch de trabalho chega à `main` por PR com merge commit, feito por Roberto | o agente, sob a direção de Roberto; o merge, só Roberto | Git sem force push, um envio por commit, a suíte inteira antes de cada envio, o CI job a job; o código congelado nos registros de SHA-256 (`docs/estudo_2_codigo_congelado.json`, `docs/motor_v2_codigo_congelado.json`, `docs/eua_codigo_congelado.json`, `docs/leitor_congelado.json`, `docs/leitor_congelado_f1_2.json`), com testes | qualquer pessoa |
| Downloads brutos da CVM, dados abertos (DFP, FCA, FRE, IPE, cadastro) | branch órfão `dados-brutos` do público: as cópias de antes da mudança (b) em `brutos/<data>/`; desde ela, em `cvm/dados-abertos/<conjunto>/<data>/`, cada pasta de conjunto com o seu `manifesto.csv`; o `manifesto.csv` da raiz (URL, data e hora, bytes, SHA-256) é o índice de tudo; a cópia de trabalho em `data/brutos/cvm/`, no ambiente | `python -m chiocca.dados baixar --dados-brutos <cópia de trabalho>` (mudança b), que guarda no `dados-brutos` antes do uso e só depois copia para `data/brutos/cvm/`, conferindo o SHA-256; a cópia de trabalho do branch é enviada à parte; desde 21/12/2026, o job manual do BR-03 não baixa dados abertos: copia as cópias guardadas no `dados-brutos` (a com os bytes de 07/11/2026 ou a de 23/11/2026, pela regra da conferência de reprodução do estudo 1), com o SHA-256 conferido, e o modo `dados-do-dia` só diz quais arquivos do dia mudaram, sem gravá-los | o branch só se acrescenta, sem force push; o SHA-256 no manifesto; o inventário no `main` (`docs/auditoria/inventario_dados_brutos.json`), com teste contra a ponta do branch | qualquer pessoa; os exercícios lacrados (2024 em diante) são guardados sem abrir |
| CVM, ENET (tabelas consolidadas) | `dados-brutos`, em `brutos/<data>/enet/` (as cópias de antes da mudança a) e em `cvm/enet/tabelas/<data>/` (a tabela e, desde a mudança c, a escala da página); o manifesto do ENET no `main` (`data/enet_manifesto.csv`); a cópia de trabalho em `data/cache/enet/` | `python -m chiocca.enet_guardado` e `python -m chiocca.v2.buscar_enet` (que passa por ele desde a mudança c), que guardam no mesmo dia e só depois copiam para o cache; o job manual do BR-03 não baixa tabela do ENET: copia as guardadas, lidas só com permissão de leitura, e falha se faltar alguma | como acima, e a trava do BR-18 | qualquer pessoa |
| CVM, documentos do IPE e do ENET (PDF) | privado: os de antes da mudança e em `cvm/<data>/`; desde ela, em `cvm/ipe-documentos/<data do download>/` e `cvm/enet-documentos/<data do download>/`, com o manifesto da pasta; cada um com uma linha no manifesto do `dados-brutos` que diz onde está | `chiocca.enet_guardado` (as notas do ENET) e `chiocca.recuperacao` (o que bate, com `--dados-brutos` e `--privados`), direto nas pastas novas desde a mudança e; o job manual do BR-03 baixa os documentos do leitor no runner, sem guardar (não podem ir para o público, e o job não lê o privado), e confere cada um com o SHA-256 da demonstração publicada no gh-pages; se algum não bater, o job para | SHA-256 na linha do manifesto; o privado sem force push | Roberto e quem ele autorizar |
| CVM, legislação (resoluções) | o texto (`.docx`) no `dados-brutos`, em `brutos/<data>/`; os PDFs no privado, em `cvm/<data>/`; cada um com uma linha no manifesto do `dados-brutos` | a cópia foi feita à parte, no dia do download (14/12/2026) | SHA-256 no manifesto; o branch e o privado sem force push | qualquer pessoa (o texto); Roberto e quem ele autorizar (os PDFs) |
| Banco Central (CDI, série SGS 4389) | `data/cdi_sgs4389.csv` no público (registrado no código congelado) e a cópia em `dados-brutos` (`brutos/2026-11-07/`) | `python -m chiocca.dados` (CDI) | os registros de SHA-256 do código congelado | qualquer pessoa |
| SEC (FSDS e `submissions.zip`) | privado, pelo Git LFS: os de 29/11/2026 em `eua/2026-11-29/`; desde a mudança d, em `sec/<conjunto>/<data do download>/`, com o manifesto da pasta; uma linha por arquivo no manifesto do `dados-brutos`; o manifesto da frente dos EUA no público (`data/eua_manifesto.csv`); a cópia de trabalho em `data/eua/` | os comandos congelados da frente dos EUA gravam em `data/eua/`; no mesmo dia, `python -m chiocca.guarda_privado sec` copia para o privado, conferindo o SHA-256 com o manifesto dos EUA (mudança d) | SHA-256 nos manifestos; o carimbo do resultado dos EUA | Roberto e quem ele autorizar; a frente dos EUA fica fora do README, do site e da API |
| Ferramentas de terceiros guardadas (pacotes Python) | privado, em `eua/2026-11-23/era_py/`, pelo Git LFS; uma linha no manifesto do `dados-brutos` | a cópia para o privado foi feita à parte | SHA-256 no manifesto do `dados-brutos` e no manifesto dos EUA (`data/eua_manifesto.csv`) | Roberto e quem ele autorizar |
| Insumos do estudo 2 | branch `estudo-2-dados` do público (`brutos/`, `enet/`, `contingencia/` e `estudo_2_manifesto.csv`) | ninguém: não muda | o manifesto do estudo 2 citado pelas listas lacradas e pelos carimbos | qualquer pessoa; os exercícios lacrados guardados sem abrir |
| Resultados gerados, agregados | JSONs versionados no público (`docs/resultados_numeros.json`, `docs/invariante_numeros.json`, `docs/conferencias_numeros.json`, `docs/auditoria/*.json`, `docs/laboratorio/**/resultados/*.json` e os demais), com os documentos gerados deles; os gerados sem valor por companhia que não saem iguais quando refeitos, no `dados-brutos`, em `gerados/<conjunto>/<data em que foi gerado>/` (regra do regerável de 21/12/2026) | os comandos de cada estudo, conferência e experimento | Git; os números dos documentos saem do JSON, com teste | qualquer pessoa |
| Resultados gerados, por companhia | privado: `estudo-1/2026-12-15/sinais_empresa_ano.csv` (o resultado do estudo 1 regerado) e `eua/2026-11-29/empresa_anos.csv.gz` (o dos EUA); desde a mudança d, em `resultados/<estudo, conferência ou experimento>/<data da execução>/`, com o manifesto da pasta (as 8 tabelas por empresa-ano do laboratório dos EUA rodadas até 14/12/2026 em `resultados/laboratorio/<experimento>/<data da execução>/`, desde a mudança f); o SHA-256 no inventário; os comandos gravam primeiro em `resultados/`, no ambiente; os gerados com valor por companhia que não saem iguais quando refeitos (a base do Brasil, a tabela de contas do armazém), em `resultados/<conjunto>/<data em que foi gerado>/` (regra do regerável de 21/12/2026) | os comandos congelados gravam em `resultados/`; no mesmo dia, `python -m chiocca.guarda_privado resultado` copia para o privado, confere o SHA-256 e o põe no inventário (mudança d); as tabelas do laboratório dos EUA, `python -m chiocca.guarda_privado laboratorio`, só se o arquivo foi gravado dentro da execução registrada no JSON do experimento (mudança f) | SHA-256 no inventário e no documento que o usa | Roberto e quem ele autorizar; nunca no público (tem alerta por companhia) |
| Registros congelados | no público: os pré-registros e as emendas registradas, os registros de congelamento (`docs/*_congelado.json`), os carimbos (`docs/carimbos/`), os branches `estudo-1-final` e `congelamento-v2` a `congelamento-v8`, e os arquivos que os registros listam | ninguém: não mudam | SHA-256 nos registros, OpenTimestamps, testes que acusam qualquer mudança | qualquer pessoa |
| Documentos do produto, da auditoria e do laboratório (PT e EN) | `docs/` e `docs/en/`; a auditoria em `docs/auditoria/` e `docs/en/audit/`; o laboratório em `docs/laboratorio/`, `docs/en/lab/` e `docs/laboratorio-*.md` | o agente, sob a direção de Roberto, PT e EN no mesmo commit | testes de paridade PT e EN e dos números | qualquer pessoa |
| Listas lacradas | com Roberto; no público, só o SHA-256 (`docs/estudo_2_lista_lacrada.json`, `docs/motor_v2_lista_lacrada.json`) e os carimbos | Roberto | o SHA-256 carimbado no Bitcoin | só Roberto |
| PDFs | só no privado; as exceções são os exemplos gerados (`docs/exemplos/`) e o `gh-pages` | quem baixa ou gera | SHA-256 no manifesto | Roberto e quem ele autorizar |
| Cópias de trabalho (ambiente) | `data/brutos/`, `data/cache/`, `data/base/`, `data/armazem*/`, `data/eua/`, `data/monitor/` e `resultados/` | os comandos | nada: somem com o ambiente | só a sessão |

As cópias de trabalho continuam existindo: o código congelado lê daí (o pré-registro do estudo 2 e as listas lacradas citam `data/brutos`, `data/cache` e `data/base`), e nada nele pode mudar. A regra proposta é que nenhuma cópia de trabalho seja o único lugar de um arquivo: cada uma tem de ter o mesmo SHA-256 de um arquivo guardado numa pasta de função, ou ser regerável só a partir de arquivos guardados. Desde 21/12/2026 (decisão de Roberto), regerável quer dizer já refeito pelo menos uma vez com o mesmo SHA-256, com a conferência registrada no inventário (seção 8).

## 2. A estrutura, por fonte e conjunto

No lugar de `brutos/<data>/`, para os downloads de agora em diante; o que já existe fica onde está (seção 3) e é achado pela função no índice (seção 6). Cada pasta de conjunto tem o seu `manifesto.csv` (nome, URL, data e hora do download, bytes e SHA-256), e o `manifesto.csv` da raiz continua como o índice de tudo, só com acréscimos.

**`dados-brutos`**

```
cvm/dados-abertos/dfp/<data do download>/
cvm/dados-abertos/fca/<data do download>/
cvm/dados-abertos/fre/<data do download>/
cvm/dados-abertos/ipe/<data do download>/        (os índices; os documentos em PDF vão para o privado)
cvm/dados-abertos/cadastro/<data do download>/
cvm/dados-abertos/metadados/<data do download>/
cvm/enet/tabelas/<data do download>/             (as tabelas consolidadas)
cvm/enet/textos/<data do download>/              (o texto dos relatórios dos auditores)
cvm/legislacao/<data do download>/
bcb/sgs-4389/<data do download>/
gerados/<conjunto>/<data em que foi gerado>/     (gerados sem valor por companhia que não saem iguais quando refeitos, desde 21/12/2026)
```

**`chiocca-dados-privados`**

```
cvm/ipe-documentos/<data do download>/           (PDF)
cvm/enet-documentos/<data do download>/          (PDF)
cvm/legislacao/<data do download>/               (PDF)
sec/fsds/<data do download>/                     (Git LFS)
sec/submissions/<data do download>/              (Git LFS)
resultados/<estudo, conferência ou experimento>/<data da execução>/ (por companhia)
resultados/<conjunto>/<data em que foi gerado>/  (gerados por companhia que não saem iguais quando refeitos, desde 21/12/2026)
ferramentas/<data do download>/                  (pacotes de terceiros guardados, como o era_py)
```

## 3. O que fica e por quê, e o que se guarda por cópia

**Nenhum arquivo existente se move.** A estrutura nova vale para o que for gravado depois da aprovação, de 15/12/2026. O que existe fica onde está:

- `dados-brutos`, `brutos/<data>/`: o branch só se acrescenta (decisão de 14/12/2026: nunca se substitui nem se apaga), e os caminhos são citados por registros que não mudam. A emenda 1 do BR-EXP-001 cita `brutos/2026-11-23/`. A emenda da conferência de reprodução do estudo 1 cita cada versão do ENET pelo caminho, em `brutos/2026-11-23/enet/`, `brutos/2026-11-24/enet/` e `brutos/2026-12-15/enet/`. O `data/enet_manifesto.csv` e o `manifesto.csv` do branch, que só se acrescentam, também têm os caminhos. Mover seria apagar caminhos citados.
- Privado, `eua/2026-11-29/`: o resultado dos EUA cita o `submissions.zip` e o `empresa_anos.csv.gz` pelo caminho (`chiocca/eua/depois_do_resultado.py`, `docs/eua-depois-do-resultado.md` e o EN), e o resultado dos EUA não se move.
- Privado, `estudo-1/2026-12-15/`: citado pela conferência de reprodução (`docs/auditoria/reproducao_estudo_1.json` e os documentos PT e EN) e pelo inventário.
- Privado, `cvm/2026-12-14/`, `cvm/2026-12-15/` e `eua/2026-11-23/`: citados pelas linhas do manifesto do `dados-brutos`, que só se acrescenta (e `cvm/2026-12-15/` também por `tests/test_enet_guardado.py`).
- `estudo-2-dados`: nada muda.
- No público, `data/`: os manifestos e os dados versionados ficam. O `data/manifesto_brutos.csv` (as cópias de 07/11/2026) é citado pelo pré-registro do estudo 2 e pela ficha do BR-EXP-001; o `data/estudo_2_manifesto.csv`, pelas listas lacradas e pelos carimbos; o `data/cdi_sgs4389.csv`, o `data/eua_dff.csv`, os exemplos e `data/leitor/`, pelos registros do código congelado; o `data/gabarito_*.csv` e o `data/casos_em_observacao.csv`, pelos pré-registros.

**O que se guarda (cópia, não movimento)**, por existir só no ambiente e ter número que depende dele:

- os resultados por empresa-ano dos experimentos dos EUA (`resultados/laboratorio/*_empresa_anos.csv`), por companhia, para `resultados/laboratorio/<experimento>/<data>/` no privado, com o SHA-256 no inventário. Os números registrados desses experimentos estão nos JSONs agregados; estes arquivos são o detalhe de onde eles saíram. Aprovado por Roberto em 15/12/2026; feito em 20/12/2026 (mudança f).
- o script do diagnóstico do BR-EXP-001 de 15/12/2026, que virou código versionado (`chiocca/laboratorio/brasil/br_exp_001_diagnostico.py`), e os logs das duas execuções paradas e a saída do diagnóstico, que só têm contagens, em `docs/laboratorio/brasil/resultados/`. Feito, por decisão de Roberto de 15/12/2026.
- a base do Brasil de 15/12/2026 (os 15 arquivos de `data/base/` que o BR-EXP-001 leu, com o SHA-256 citado pelo resultado dele conferido antes, 15 de 15) e a tabela de contas do armazém da mudança 5 de 09/12/2026, por companhia, para `resultados/base/2026-12-15/` e `resultados/armazem-mudanca5/2026-12-09/` no privado; o manifesto do armazém, sem valor por companhia, para `gerados/armazem-mudanca5/2026-12-09/` no `dados-brutos`. Feito em 21/12/2026 por `python -m chiocca.guarda_privado excecao`, com a data em que cada arquivo foi gerado (a pasta) e a data em que foi guardado (o manifesto da pasta). É uma exceção única à regra do mesmo dia, aprovada por Roberto em 21/12/2026: o SHA-256 citado garante que os bytes são os mesmos. O comando só aceita o arquivo declarado no inventário como gerado e só no ambiente, e o da base só com o SHA-256 citado pelo BR-EXP-001; se algum não bater, nada é guardado.

O resto do ambiente é cópia de trabalho de arquivos já guardados (`data/brutos/`, `data/cache/enet/`, `data/eua/`, `resultados/sinais_empresa_ano.csv` e `resultados/eua/empresa_anos.csv.gz`, iguais pelo SHA-256 aos guardados) ou é regerável a partir deles, com a conferência de 21/12/2026 registrada (as 8 tabelas de `data/armazem_mudanca5/` que refeitas saíram iguais). Os 15 arquivos de `data/base/`, a tabela de contas e o manifesto do armazém, que refeitos não saíram iguais (ou, no caso do `empresa_ano.csv`, foram guardados com a base), estão guardados pela exceção de 21/12/2026. A verificação de fim de sessão (mudança g) confere isso arquivo por arquivo.

## 4. As mudanças aprovadas, e o que atualizar junto

| Mudança | Links, testes e manifestos a atualizar no mesmo commit | Situação |
| --- | --- | --- |
| (a) O download guardado do ENET grava em `cvm/enet/tabelas/<data>/`, e o texto dos relatórios em `cvm/enet/textos/<data>/` | `chiocca/enet_guardado.py` (o caminho e `tabelas_guardadas`, que hoje procura `/enet/`), `tests/test_enet_guardado.py`, o `README.md` do `dados-brutos` (PT e EN), `docs/como-reproduzir.md` e `docs/en/how-to-reproduce.md`, o inventário (`chiocca/inventario_dados_brutos.py`, o JSON e os documentos PT e EN) e `tests/test_inventario_dados_brutos.py` | feita, em `chiocca/enet_guardado.py`, com teste; o índice tem as regras das pastas novas |
| (b) O download dos dados abertos da CVM grava direto em `cvm/dados-abertos/<conjunto>/<data>/` de uma cópia de trabalho do `dados-brutos`, com o manifesto da pasta, e só depois copia para `data/brutos/cvm/`, conferindo o SHA-256; deixa de reescrever o `data/manifesto_brutos.csv`, que fica como o registro de 07/11/2026 | `chiocca/dados.py` (não está em nenhum registro congelado), os testes dele, `docs/como-reproduzir.md` e o EN, o inventário e o teste dele. O leitor congelado continua lendo `data/brutos/cvm/` | feita, em `chiocca/dados.py`, com teste; o índice tem as regras das pastas novas |
| (c) `python -m chiocca.v2.buscar_enet` e o job manual do BR-03 passam a baixar pelo `chiocca.enet_guardado` (o ponto aberto do BR-18) | `chiocca/v2/buscar_enet.py` (não está em nenhum registro congelado; o `chiocca/enet.py`, congelado, não muda), o workflow do BR-03 (`.github/workflows/reproducao-manual.yml`), os testes deles, o BR-18 no registro de achados (PT e EN) | feita, com teste: `python -m chiocca.v2.buscar_enet` passa pelo `chiocca.enet_guardado`, que guarda a tabela e a escala da página antes do uso. O job manual do BR-03 só tem permissão de leitura e não usa segredo, por isso não baixa tabela do ENET: lê as cópias guardadas do `dados-brutos`, confere o SHA-256 e falha contando as que faltam, que são guardadas fora do job antes de rodar de novo. Desde 21/12/2026 (decisão de Roberto), o job também não baixa os dados abertos da CVM: copia as cópias guardadas. O passo do leitor baixa os documentos no runner, sem guardar, e confere cada um com o SHA-256 da lista pública, a da demonstração publicada no gh-pages; o inventário não tem essa lista: ponto aberto para Roberto, no BR-18 |
| (d) Os downloads da SEC e o resultado por companhia de um comando congelado (`chiocca/eua/sec.py`, `chiocca/eua/fsds.py` e `chiocca/sinais_amostra.py` não podem mudar) passam a ser guardados por um comando novo, que roda no mesmo dia, copia para a pasta de função do privado e confere o SHA-256 | um módulo novo, com teste; o `README.md` do privado; o inventário e o teste dele | feita, em `chiocca/guarda_privado.py`, com teste: `sec` para os downloads da SEC, só no dia do download e só para um destino que o `.gitattributes` do privado manda para o Git LFS; `resultado` para o resultado por companhia, só no dia da execução, que também põe o SHA-256 no inventário; o índice tem as regras das pastas novas |
| (e) Os documentos em PDF e os resultados por companhia vão para as pastas novas do privado | `chiocca/enet_guardado.py` (`guarda_documento`), `chiocca/recuperacao.py`, os testes deles, o `README.md` do privado, o inventário | feita, com teste: o PDF das notas do ENET vai para `cvm/enet-documentos/<data>/`, e o que a recuperação acha igual vai para `cvm/ipe-documentos/<data>/`, `cvm/enet-documentos/<data>/` ou, o texto, `cvm/enet/textos/<data>/`, no mesmo dia, cada pasta com o seu manifesto; os resultados por companhia vão para `resultados/` pelo comando da mudança d; o índice tem as regras das pastas novas; nenhum arquivo mudou de lugar |
| (f) Os resultados por empresa-ano dos experimentos dos EUA guardados no privado, aprovado por Roberto em 15/12/2026 | o inventário (JSON, documentos PT e EN), o `README.md` do privado | feita, com teste: `python -m chiocca.guarda_privado laboratorio` guardou as 8 tabelas (EUA-03 v1, US-EXP-005 v1, US-EXP-006 v1 e v2, US-EXP-007 v1, US-EXP-008 v1, US-EXP-009 v1, US-EXP-010 v1) em `resultados/laboratorio/<experimento>/<data da execução>/`, com o manifesto da pasta e o SHA-256 no inventário; é a única guarda de arquivo de outro dia, e só se o arquivo foi gravado dentro da execução registrada no JSON do experimento (do início até 60 segundos depois do fim); as 3 que estavam no inventário como só no ambiente passaram a guardadas |
| (g) A verificação de fim de sessão: um comando que lista os arquivos de dados e de resultados que só existem no ambiente (`data/`, `resultados/` e os caches) e de que um número, uma ficha ou um documento depende, comparando o SHA-256 de cada um com os manifestos das pastas de função; roda antes de cada relatório, e o relatório diz o resultado ("Nada só no ambiente" é a resposta esperada) | um módulo novo, com teste sintético; `docs/como-reproduzir.md` e o EN | feita (seção 8), no módulo do mapa (`chiocca/mapa_dos_arquivos.py`), com teste sintético |
| (h) Um teste que falha se um comando gravar dados ou resultados fora das pastas do mapa | o JSON do mapa (o documento passa a ser gerado dele), o teste novo, e este documento e o EN | feita (seção 7) |

A ordem decidida por Roberto em 15/12/2026: primeiro (g) e (h); logo depois (b), porque o comando de download não pode reescrever o `data/manifesto_brutos.csv`, o registro de 07/11/2026; depois (a), (c), (d), (e) e (f), uma por commit, cada uma com os manifestos e o inventário no mesmo commit. A partir da (g), a verificação de fim de sessão roda antes de cada relatório a Roberto, e o relatório diz o resultado.

## 5. Problemas que o mapa mostra

- O comando que baixa os dados abertos da CVM (`python -m chiocca.dados baixar`) reescrevia o `data/manifesto_brutos.csv`, o registro das cópias de 07/11/2026 citado pelo pré-registro do estudo 2 e pela ficha do BR-EXP-001 (nada foi enviado assim). A mudança (b) corrigiu isso: o comando guarda no `dados-brutos` antes do uso e não grava mais nesse arquivo, e um teste falha se algum módulo gravar nele.
- Os comandos congelados gravam onde o pré-registro diz, no ambiente; por isso a guarda é feita por um comando separado, e a verificação de fim de sessão é o que garante que ela aconteceu.
- O armazém temporal (`data/armazem/`) não está neste ambiente. Ele foi montado na Fase C1 com as cópias de 07/11/2026, parte das quais se perdeu (BR-18); hoje ele só pode ser remontado com as cópias guardadas, que em parte têm outros bytes, e o invariante não foi refeito sobre um armazém remontado. Isso fica registrado aqui e não muda nenhum número.

## 6. Índice por função

Gerado dos manifestos, sem mover nada: o `manifesto.csv` do `dados-brutos` (inclusive as linhas que apontam para o `chiocca-dados-privados`), os dois manifestos do `estudo-2-dados` e, para os resultados guardados no privado, o inventário dos dados brutos (`docs/auditoria/inventario_dados_brutos.json`). Cada arquivo guardado, inclusive os antigos em `brutos/<data>/`, aparece uma vez, sob a sua função e o seu conjunto, com a pasta onde está; os nomes estão em ordem. São 601 arquivos. Um arquivo novo num manifesto sem regra no mapa para a geração e o teste.

### Downloads brutos da CVM, dados abertos (DFP, FCA, FRE, IPE, cadastro) (73 arquivos)

| Conjunto | Onde | Pasta | Arquivos |
| --- | --- | --- | --- |
| DFP | `dados-brutos` | `brutos/2026-11-23/` | 17 arquivos: `dfp_cia_aberta_2010.zip`, `dfp_cia_aberta_2011.zip`, `dfp_cia_aberta_2012.zip`, `dfp_cia_aberta_2013.zip`, `dfp_cia_aberta_2014.zip`, `dfp_cia_aberta_2015.zip`, `dfp_cia_aberta_2016.zip`, `dfp_cia_aberta_2017.zip`, `dfp_cia_aberta_2018.zip`, `dfp_cia_aberta_2019.zip`, `dfp_cia_aberta_2020.zip`, `dfp_cia_aberta_2021.zip`, `dfp_cia_aberta_2022.zip`, `dfp_cia_aberta_2023.zip`, `dfp_cia_aberta_2024.zip`, `dfp_cia_aberta_2025.zip`, `dfp_cia_aberta_2026.zip` |
| DFP | `dados-brutos` | `brutos/2026-12-08/` | 2 arquivos: `dfp_cia_aberta_2022.zip`, `dfp_cia_aberta_2023.zip` |
| FCA | `dados-brutos` | `brutos/2026-11-23/` | 18 arquivos: `fca_cia_aberta.zip`, `fca_cia_aberta_2010.zip`, `fca_cia_aberta_2011.zip`, `fca_cia_aberta_2012.zip`, `fca_cia_aberta_2013.zip`, `fca_cia_aberta_2014.zip`, `fca_cia_aberta_2015.zip`, `fca_cia_aberta_2016.zip`, `fca_cia_aberta_2017.zip`, `fca_cia_aberta_2018.zip`, `fca_cia_aberta_2019.zip`, `fca_cia_aberta_2020.zip`, `fca_cia_aberta_2021.zip`, `fca_cia_aberta_2022.zip`, `fca_cia_aberta_2023.zip`, `fca_cia_aberta_2024.zip`, `fca_cia_aberta_2025.zip`, `fca_cia_aberta_2026.zip` |
| FCA | `dados-brutos` | `brutos/2026-12-08/` | 2 arquivos: `fca_cia_aberta_2022.zip`, `fca_cia_aberta_2023.zip` |
| FRE | `dados-brutos` | `brutos/2026-11-23/` | 15 arquivos: `fre_cia_aberta_2010.zip`, `fre_cia_aberta_2011.zip`, `fre_cia_aberta_2012.zip`, `fre_cia_aberta_2013.zip`, `fre_cia_aberta_2014.zip`, `fre_cia_aberta_2015.zip`, `fre_cia_aberta_2016.zip`, `fre_cia_aberta_2017.zip`, `fre_cia_aberta_2018.zip`, `fre_cia_aberta_2019.zip`, `fre_cia_aberta_2020.zip`, `fre_cia_aberta_2021.zip`, `fre_cia_aberta_2022.zip`, `fre_cia_aberta_2023.zip`, `fre_cia_aberta_2024.zip` |
| IPE (os índices) | `dados-brutos` | `brutos/2026-11-23/` | 15 arquivos: `ipe_cia_aberta_2010.zip`, `ipe_cia_aberta_2011.zip`, `ipe_cia_aberta_2012.zip`, `ipe_cia_aberta_2013.zip`, `ipe_cia_aberta_2014.zip`, `ipe_cia_aberta_2015.zip`, `ipe_cia_aberta_2016.zip`, `ipe_cia_aberta_2017.zip`, `ipe_cia_aberta_2018.zip`, `ipe_cia_aberta_2019.zip`, `ipe_cia_aberta_2020.zip`, `ipe_cia_aberta_2021.zip`, `ipe_cia_aberta_2022.zip`, `ipe_cia_aberta_2023.zip`, `ipe_cia_aberta_2024.zip` |
| cadastro | `dados-brutos` | `brutos/2026-11-23/` | 1 arquivo: `cad_cia_aberta.csv` |
| cadastro | `dados-brutos` | `brutos/2026-12-08/` | 1 arquivo: `cad_cia_aberta.csv` |
| metadados | `dados-brutos` | `brutos/2026-11-23/` | 2 arquivos: `meta_cad_cia_aberta.txt`, `meta_dfp_cia_aberta_txt.zip` |

### CVM, ENET (tabelas consolidadas) (365 arquivos)

| Conjunto | Onde | Pasta | Arquivos |
| --- | --- | --- | --- |
| tabelas consolidadas (e a escala da página, desde a mudança c) | `dados-brutos` | `brutos/2026-11-23/enet/` | 117 arquivos: `120585_con.csv`, `123489_con.csv`, `123589_con.csv`, `123946_con.csv`, `123973_con.csv`, `123987_con.csv`, `124049_con.csv`, `124061_con.csv`, `124126_con.csv`, `124174_con.csv`, `124200_con.csv`, `124202_con.csv`, `124244_con.csv`, `124254_con.csv`, `124316_con.csv`, `124435_con.csv`, `124525_con.csv`, `124526_con.csv`, `124601_con.csv`, `124666_con.csv`, `124670_con.csv`, `124706_con.csv`, `124711_con.csv`, `124729_con.csv`, `124791_con.csv`, `124794_con.csv`, `124796_con.csv`, `124948_con.csv`, `125310_con.csv`, `133844_con.csv`, `134393_con.csv`, `134515_con.csv`, `134729_con.csv`, `134849_con.csv`, `134914_con.csv`, `135293_con.csv`, `135348_con.csv`, `135397_con.csv`, `135537_con.csv`, `135764_con.csv`, `135807_con.csv`, `14118_con.csv`, `14369_con.csv`, `14391_con.csv`, `14471_con.csv`, `14613_con.csv`, `14641_con.csv`, `14650_con.csv`, `14826_con.csv`, `14953_con.csv`, `14976_con.csv`, `15004_con.csv`, `15034_con.csv`, `15057_con.csv`, `15104_con.csv`, `15220_con.csv`, `15380_con.csv`, `15399_con.csv`, `15485_con.csv`, `15693_con.csv`, `15697_con.csv`, `15846_con.csv`, `15864_con.csv`, `15868_con.csv`, `15897_con.csv`, `16024_con.csv`, `16055_con.csv`, `24348_con.csv`, `24654_con.csv`, `24966_con.csv`, `25038_con.csv`, `25206_con.csv`, `25237_con.csv`, `25263_con.csv`, `25562_con.csv`, `26082_con.csv`, `26274_con.csv`, `4728_con.csv`, `4749_con.csv`, `4803_con.csv`, `4936_con.csv`, `4962_con.csv`, `5077_con.csv`, `5111_con.csv`, `5205_con.csv`, `5230_con.csv`, `5293_con.csv`, `5309_con.csv`, `5311_con.csv`, `5369_con.csv`, `5444_con.csv`, `5479_con.csv`, `5480_con.csv`, `5491_con.csv`, `5494_con.csv`, `5525_con.csv`, `5564_con.csv`, `5602_con.csv`, `5617_con.csv`, `5641_con.csv`, `5757_con.csv`, `5777_con.csv`, `5885_con.csv`, `5890_con.csv`, `6049_con.csv`, `6178_con.csv`, `6280_con.csv`, `6291_con.csv`, `6294_con.csv`, `6344_con.csv`, `6404_con.csv`, `6570_con.csv`, `6590_con.csv`, `6608_con.csv`, `6657_con.csv`, `6745_con.csv`, `6769_con.csv` |
| tabelas consolidadas (e a escala da página, desde a mudança c) | `dados-brutos` | `brutos/2026-11-24/enet/` | 37 arquivos: `15339_con.csv`, `15675_con.csv`, `24884_con.csv`, `24979_con.csv`, `26284_con.csv`, `26437_con.csv`, `35027_con.csv`, `35123_con.csv`, `35214_con.csv`, `35244_con.csv`, `35261_con.csv`, `35560_con.csv`, `35587_con.csv`, `35767_con.csv`, `35854_con.csv`, `35950_con.csv`, `36473_con.csv`, `44282_con.csv`, `44952_con.csv`, `45062_con.csv`, `45161_con.csv`, `45259_con.csv`, `45587_con.csv`, `45588_con.csv`, `54003_con.csv`, `5406_con.csv`, `54373_con.csv`, `54536_con.csv`, `54757_con.csv`, `54774_con.csv`, `54892_con.csv`, `5519_con.csv`, `5637_con.csv`, `5643_con.csv`, `5754_con.csv`, `6383_con.csv`, `6547_con.csv` |
| tabelas consolidadas (e a escala da página, desde a mudança c) | `dados-brutos` | `brutos/2026-12-15/enet/` | 210 arquivos: `100011_con.csv`, `100096_con.csv`, `100122_con.csv`, `100140_con.csv`, `100981_con.csv`, `101033_con.csv`, `101043_con.csv`, `102325_con.csv`, `102340_con.csv`, `102601_con.csv`, `102606_con.csv`, `102620_con.csv`, `102657_con.csv`, `102706_con.csv`, `111573_con.csv`, `111793_con.csv`, `111885_con.csv`, `112389_con.csv`, `112461_con.csv`, `112586_con.csv`, `112593_con.csv`, `112673_con.csv`, `112681_con.csv`, `112709_con.csv`, `112806_con.csv`, `112887_con.csv`, `112928_con.csv`, `112949_con.csv`, `113023_con.csv`, `113035_con.csv`, `113074_con.csv`, `113171_con.csv`, `113249_con.csv`, `113359_con.csv`, `113449_con.csv`, `113486_con.csv`, `11610_con.csv`, `120419_con.csv`, `123445_con.csv`, `123854_con.csv`, `123919_con.csv`, `123983_con.csv`, `123990_con.csv`, `123998_con.csv`, `124189_con.csv`, `124210_con.csv`, `124262_con.csv`, `124360_con.csv`, `124521_con.csv`, `124592_con.csv`, `124707_con.csv`, `124864_con.csv`, `124911_con.csv`, `124943_con.csv`, `133901_con.csv`, `133958_con.csv`, `134435_con.csv`, `134538_con.csv`, `134712_con.csv`, `134753_con.csv`, `134770_con.csv`, `134858_con.csv`, `135029_con.csv`, `135035_con.csv`, `135091_con.csv`, `135220_con.csv`, `135283_con.csv`, `135370_con.csv`, `135604_con.csv`, `135967_con.csv`, `136001_con.csv`, `14563_con.csv`, `14583_con.csv`, `14773_con.csv`, `15032_con.csv`, `15099_con.csv`, `15225_con.csv`, `15230_con.csv`, `15425_con.csv`, `15872_con.csv`, `15889_con.csv`, `16196_con.csv`, `16538_con.csv`, `16561_con.csv`, `24535_con.csv`, `24542_con.csv`, `24646_con.csv`, `24811_con.csv`, `24850_con.csv`, `25178_con.csv`, `25373_con.csv`, `25692_con.csv`, `25933_con.csv`, `30100_con.csv`, `31274_con.csv`, `34905_con.csv`, `34940_con.csv`, `35427_con.csv`, `35576_con.csv`, `35852_con.csv`, `35994_con.csv`, `36083_con.csv`, `36474_con.csv`, `44619_con.csv`, `44922_con.csv`, `45032_con.csv`, `45616_con.csv`, `45746_con.csv`, `45906_con.csv`, `53543_con.csv`, `53578_con.csv`, `53610_con.csv`, `53731_con.csv`, `53836_con.csv`, `53997_con.csv`, `54131_con.csv`, `54521_con.csv`, `54543_con.csv`, `54668_con.csv`, `54670_con.csv`, `54869_con.csv`, `5489_con.csv`, `54916_con.csv`, `54973_con.csv`, `55088_con.csv`, `5656_con.csv`, `5731_con.csv`, `5914_con.csv`, `6111_con.csv`, `62483_con.csv`, `62614_con.csv`, `62710_con.csv`, `62839_con.csv`, `63076_con.csv`, `63099_con.csv`, `63120_con.csv`, `63139_con.csv`, `6347_con.csv`, `63482_con.csv`, `63486_con.csv`, `63492_con.csv`, `63622_con.csv`, `63753_con.csv`, `63825_con.csv`, `63836_con.csv`, `63891_con.csv`, `63902_con.csv`, `63909_con.csv`, `63943_con.csv`, `64047_con.csv`, `64174_con.csv`, `64527_con.csv`, `71213_con.csv`, `71428_con.csv`, `71561_con.csv`, `71658_con.csv`, `71782_con.csv`, `71795_con.csv`, `71851_con.csv`, `71894_con.csv`, `71980_con.csv`, `72318_con.csv`, `72337_con.csv`, `72557_con.csv`, `72857_con.csv`, `72869_con.csv`, `72993_con.csv`, `73014_con.csv`, `73070_con.csv`, `73074_con.csv`, `73112_con.csv`, `73284_con.csv`, `80730_con.csv`, `80785_con.csv`, `80865_con.csv`, `80934_con.csv`, `81412_con.csv`, `81415_con.csv`, `81418_con.csv`, `81667_con.csv`, `81691_con.csv`, `81846_con.csv`, `81847_con.csv`, `81848_con.csv`, `81860_con.csv`, `81879_con.csv`, `81920_con.csv`, `81945_con.csv`, `82446_con.csv`, `82502_con.csv`, `90922_con.csv`, `90948_con.csv`, `91057_con.csv`, `91094_con.csv`, `91182_con.csv`, `91273_con.csv`, `91363_con.csv`, `91508_con.csv`, `91558_con.csv`, `91563_con.csv`, `91626_con.csv`, `91852_con.csv`, `91911_con.csv`, `91963_con.csv`, `92005_con.csv`, `92066_con.csv`, `92122_con.csv`, `92208_con.csv`, `92412_con.csv`, `94365_con.csv` |
| texto dos relatórios dos auditores | `dados-brutos` | `brutos/2026-12-15/` | 1 arquivo: `enet_112049_relatorio.txt` |

### CVM, documentos do IPE e do ENET (PDF) (4 arquivos)

| Conjunto | Onde | Pasta | Arquivos |
| --- | --- | --- | --- |
| documentos do IPE (PDF) | privado | `cvm/2026-12-15/` | 3 arquivos: `ipe_833599.pdf`, `ipe_858751_v2.pdf`, `ipe_875411.pdf` |
| documentos do ENET (PDF) | privado | `cvm/2026-12-15/` | 1 arquivo: `enet_112049_notas.pdf` |

### CVM, legislação (resoluções) (3 arquivos)

| Conjunto | Onde | Pasta | Arquivos |
| --- | --- | --- | --- |
| resoluções | `dados-brutos` | `brutos/2026-12-14/` | 1 arquivo: `resol080consolid.docx` |
| resoluções | privado | `cvm/2026-12-14/` | 2 arquivos: `resol080.pdf`, `resol080consolid.pdf` |

### Banco Central (CDI, série SGS 4389) (1 arquivo)

| Conjunto | Onde | Pasta | Arquivos |
| --- | --- | --- | --- |
| CDI (série SGS 4389) | `dados-brutos` | `brutos/2026-11-07/` | 1 arquivo: `cdi_sgs4389.csv` |

### SEC (FSDS e `submissions.zip`) (69 arquivos)

| Conjunto | Onde | Pasta | Arquivos |
| --- | --- | --- | --- |
| FSDS (os trimestres) | privado | `eua/2026-11-29/fsds/` | 68 arquivos: `2009q1.zip`, `2009q2.zip`, `2009q3.zip`, `2009q4.zip`, `2010q1.zip`, `2010q2.zip`, `2010q3.zip`, `2010q4.zip`, `2011q1.zip`, `2011q2.zip`, `2011q3.zip`, `2011q4.zip`, `2012q1.zip`, `2012q2.zip`, `2012q3.zip`, `2012q4.zip`, `2013q1.zip`, `2013q2.zip`, `2013q3.zip`, `2013q4.zip`, `2014q1.zip`, `2014q2.zip`, `2014q3.zip`, `2014q4.zip`, `2015q1.zip`, `2015q2.zip`, `2015q3.zip`, `2015q4.zip`, `2016q1.zip`, `2016q2.zip`, `2016q3.zip`, `2016q4.zip`, `2017q1.zip`, `2017q2.zip`, `2017q3.zip`, `2017q4.zip`, `2018q1.zip`, `2018q2.zip`, `2018q3.zip`, `2018q4.zip`, `2019q1.zip`, `2019q2.zip`, `2019q3.zip`, `2019q4.zip`, `2020q1.zip`, `2020q2.zip`, `2020q3.zip`, `2020q4.zip`, `2021q1.zip`, `2021q2.zip`, `2021q3.zip`, `2021q4.zip`, `2022q1.zip`, `2022q2.zip`, `2022q3.zip`, `2022q4.zip`, `2023q1.zip`, `2023q2.zip`, `2023q3.zip`, `2023q4.zip`, `2024q1.zip`, `2024q2.zip`, `2024q3.zip`, `2024q4.zip`, `2025q1.zip`, `2025q2.zip`, `2025q3.zip`, `2025q4.zip` |
| histórico de entregas do EDGAR | privado | `eua/2026-11-29/` | 1 arquivo: `submissions.zip` |

### Ferramentas de terceiros guardadas (pacotes Python) (1 arquivo)

| Conjunto | Onde | Pasta | Arquivos |
| --- | --- | --- | --- |
| pacotes Python | privado | `eua/2026-11-23/era_py/` | 1 arquivo: `era_py-0.0.37-py3-none-any.whl` |

### Insumos do estudo 2 (57 arquivos)

| Conjunto | Onde | Pasta | Arquivos |
| --- | --- | --- | --- |
| dados abertos da CVM | `estudo-2-dados` | `brutos/` | 5 arquivos: `cad_cia_aberta.csv`, `dfp_cia_aberta_2024.zip`, `dfp_cia_aberta_2025.zip`, `fca_cia_aberta_2024.zip`, `fca_cia_aberta_2025.zip` |
| tabelas do ENET | `estudo-2-dados` | `enet/` | 26 arquivos: `138015_con.csv`, `141578_con.csv`, `144598_con.csv`, `145225_con.csv`, `145462_con.csv`, `145588_con.csv`, `145626_con.csv`, `145711_con.csv`, `145801_con.csv`, `145888_con.csv`, `145889_con.csv`, `145896_con.csv`, `145948_con.csv`, `145968_con.csv`, `146029_con.csv`, `146064_con.csv`, `146070_con.csv`, `146154_con.csv`, `146245_con.csv`, `146306_con.csv`, `146383_con.csv`, `154846_con.csv`, `155446_con.csv`, `155516_con.csv`, `155969_con.csv`, `156095_con.csv` |
| contingência do ENET de 07/11/2026 | `estudo-2-dados` | `contingencia/enet-2026-11-07/` | 26 arquivos: `138015_con.csv`, `141578_con.csv`, `144598_con.csv`, `145225_con.csv`, `145462_con.csv`, `145588_con.csv`, `145626_con.csv`, `145711_con.csv`, `145801_con.csv`, `145888_con.csv`, `145889_con.csv`, `145896_con.csv`, `145948_con.csv`, `145968_con.csv`, `146029_con.csv`, `146064_con.csv`, `146070_con.csv`, `146154_con.csv`, `146245_con.csv`, `146306_con.csv`, `146383_con.csv`, `154846_con.csv`, `155446_con.csv`, `155516_con.csv`, `155969_con.csv`, `156095_con.csv` |

### Resultados gerados, agregados (1 arquivo)

| Conjunto | Onde | Pasta | Arquivos |
| --- | --- | --- | --- |
| gerados sem valor por companhia que não saem iguais quando refeitos (o manifesto do armazém da mudança 5), pela regra do regerável de 21/12/2026 | `dados-brutos` | `gerados/armazem-mudanca5/2026-12-09/` | 1 arquivo: `manifesto.json` |

### Resultados gerados, por companhia (27 arquivos)

| Conjunto | Onde | Pasta | Arquivos |
| --- | --- | --- | --- |
| o resultado do estudo 1 regerado | privado | `estudo-1/2026-12-15/` | 1 arquivo: `sinais_empresa_ano.csv` |
| o resultado dos EUA por empresa-ano | privado | `eua/2026-11-29/` | 1 arquivo: `empresa_anos.csv.gz` |
| resultados por companhia guardados no dia da execução (mudança d) | privado | `resultados/laboratorio/BR-EXP-001-v1/2026-12-20/` | 1 arquivo: `BR-EXP-001-v1_empresa_anos.csv` |
| resultados por companhia guardados no dia da execução (mudança d) | privado | `resultados/laboratorio/EUA-03-v1/2026-11-30/` | 1 arquivo: `EUA-03-v1_empresa_anos.csv` |
| resultados por companhia guardados no dia da execução (mudança d) | privado | `resultados/laboratorio/US-EXP-005-v1/2026-11-30/` | 1 arquivo: `US-EXP-005-v1_empresa_anos.csv` |
| resultados por companhia guardados no dia da execução (mudança d) | privado | `resultados/laboratorio/US-EXP-006-v1/2026-12-01/` | 1 arquivo: `US-EXP-006-v1_empresa_anos.csv` |
| resultados por companhia guardados no dia da execução (mudança d) | privado | `resultados/laboratorio/US-EXP-006-v2/2026-12-06/` | 1 arquivo: `US-EXP-006-v2_empresa_anos.csv` |
| resultados por companhia guardados no dia da execução (mudança d) | privado | `resultados/laboratorio/US-EXP-007-v1/2026-12-07/` | 1 arquivo: `US-EXP-007-v1_empresa_anos.csv` |
| resultados por companhia guardados no dia da execução (mudança d) | privado | `resultados/laboratorio/US-EXP-008-v1/2026-11-30/` | 1 arquivo: `US-EXP-008-v1_empresa_anos.csv` |
| resultados por companhia guardados no dia da execução (mudança d) | privado | `resultados/laboratorio/US-EXP-009-v1/2026-12-14/` | 1 arquivo: `US-EXP-009-v1_empresa_anos.csv` |
| resultados por companhia guardados no dia da execução (mudança d) | privado | `resultados/laboratorio/US-EXP-010-v1/2026-12-14/` | 1 arquivo: `US-EXP-010-v1_empresa_anos.csv` |
| gerados com valor por companhia que não saem iguais quando refeitos (a base do Brasil, a tabela de contas do armazém da mudança 5), pela regra do regerável de 21/12/2026 | privado | `resultados/armazem-mudanca5/2026-12-09/` | 1 arquivo: `contas.parquet` |
| gerados com valor por companhia que não saem iguais quando refeitos (a base do Brasil, a tabela de contas do armazém da mudança 5), pela regra do regerável de 21/12/2026 | privado | `resultados/base/2026-12-15/` | 15 arquivos: `contas_2010.csv.gz`, `contas_2011.csv.gz`, `contas_2012.csv.gz`, `contas_2013.csv.gz`, `contas_2014.csv.gz`, `contas_2015.csv.gz`, `contas_2016.csv.gz`, `contas_2017.csv.gz`, `contas_2018.csv.gz`, `contas_2019.csv.gz`, `contas_2020.csv.gz`, `contas_2021.csv.gz`, `contas_2022.csv.gz`, `contas_2023.csv.gz`, `empresa_ano.csv` |

## 7. As pastas onde os comandos gravam (mudança h)

O teste `tests/test_mapa_dos_arquivos.py` falha se um comando gravar fora destas pastas: todo caminho escrito no código (`chiocca/` e `scripts/`), lido ou gravado, montado a partir da raiz do repositório ou começando por uma pasta do topo, tem de cair numa delas; e todo módulo que grava arquivo tem de estar na lista abaixo, que o teste confere com o código, nos dois sentidos. Um caminho que só existe na hora da execução (vindo de um argumento ou de uma variável de ambiente) não é visto pelo teste; o destino padrão escrito no código é.

| Pasta | Onde | O que é |
| --- | --- | --- |
| `chiocca/**` | Git (público) | o código |
| `scripts/**` | Git (público) | os scripts (o envio, o lock, a Fase 0 dos EUA) |
| `tests/**` | Git (público) | os testes e os dados sintéticos deles |
| `web/**` | Git (público) | o site e a API (o `web/out/` é gerado) |
| `.github/**` | Git (público) | os workflows do CI e do job manual |
| `docs/**` | Git (público) | os documentos (PT e EN), os registros congelados, os carimbos, os resultados agregados e os exemplos |
| `data/*.csv` | Git (público) | os manifestos e os dados versionados (CDI, DFF, gabaritos, casos em observação) |
| `data/*.json` | Git (público) | os exemplos versionados |
| `data/leitor/**` | Git (público) | as listas versionadas do leitor |
| `data/eua/confirmacao/*/dff.csv` | Git (público) | a série DFF de cada análise da confirmação dos EUA |
| `rascunhos/**` | Git (público) | os rascunhos de UX |
| `pyproject.toml` | Git (público) | a configuração do pacote Python |
| `requirements-lock.txt` | Git (público) | o lock das dependências |
| `data/brutos/**` | ambiente | a cópia de trabalho dos dados abertos da CVM |
| `data/cache/**` | ambiente | a cópia de trabalho do ENET e os caches do leitor |
| `data/base/**` | ambiente | a base como era na época (regerável só com a conferência, seção 8) |
| `data/armazem/**` | ambiente | o armazém temporal da v2 (regerável só com a conferência, seção 8) |
| `data/armazem_mudanca5/**` | ambiente | o armazém do mapa do dinheiro (regerável só com a conferência, seção 8) |
| `data/eua/**` | ambiente | a cópia de trabalho da SEC |
| `data/monitor/**` | ambiente | o estado do monitor da CVM |
| `data/privado/**` | ambiente | o clone do repositório privado |
| `resultados/**` | ambiente | os resultados por companhia dos comandos e as tabelas intermediárias do laboratório |
| `referencias/**` | ambiente | os livros e PDFs de estudo, só locais |
| `brutos/**` | `dados-brutos` | as cópias até 15/12/2026, por data |
| `manifesto.csv` | `dados-brutos` | o índice de tudo, só com acréscimos |
| `cvm/**` | `dados-brutos` | a estrutura nova da CVM (seção 2) |
| `bcb/**` | `dados-brutos` | a estrutura nova do Banco Central (seção 2) |
| `enet/**` | `estudo-2-dados` | as tabelas do ENET do estudo 2 (não muda) |
| `contingencia/**` | `estudo-2-dados` | a contingência do ENET (não muda) |
| `cvm/**` | privado | os PDFs da CVM, por data e, de agora em diante, por conjunto |
| `eua/**` | privado | os dados e o resultado dos EUA (não move) |
| `estudo-1/**` | privado | o resultado do estudo 1 regerado |
| `sec/**` | privado | a estrutura nova da SEC (seção 2) |
| `resultados/**` | privado | a estrutura nova dos resultados por companhia (seção 2) |
| `ferramentas/**` | privado | a estrutura nova das ferramentas de terceiros (seção 2) |

Os 73 módulos que gravam arquivo:

`chiocca/americanas.py`, `chiocca/cdi.py`, `chiocca/confirmacao_eua/baixar.py`, `chiocca/confirmacao_eua/comando.py`, `chiocca/confirmacao_eua/ensaio.py`, `chiocca/confirmacao_eua/registro.py`, `chiocca/confirmacao_eua/relatorio.py`, `chiocca/dados.py`, `chiocca/emenda5.py`, `chiocca/enet.py`, `chiocca/enet_guardado.py`, `chiocca/eua/contagem_eua_19.py`, `chiocca/eua/contagens_depois.py`, `chiocca/eua/depois_do_resultado.py`, `chiocca/eua/estudo.py`, `chiocca/eua/fase0.py`, `chiocca/eua/notas.py`, `chiocca/eua/pre_registro.py`, `chiocca/eua/protecao.py`, `chiocca/eua/registro.py`, `chiocca/eua/relatorio.py`, `chiocca/eua/rotulos.py`, `chiocca/eua/sec.py`, `chiocca/eua/taxa.py`, `chiocca/guarda_privado.py`, `chiocca/inventario_dados_brutos.py`, `chiocca/laboratorio/saida.py`, `chiocca/mapa_dos_arquivos.py`, `chiocca/montar_base.py`, `chiocca/recuperacao.py`, `chiocca/relatorio_base.py`, `chiocca/relatorio_resultados.py`, `chiocca/reproducao_estudo_1.py`, `chiocca/sinais_amostra.py`, `chiocca/v2/analises_pos_estudo_1.py`, `chiocca/v2/analises_pos_estudo_1_dados.py`, `chiocca/v2/armazem.py`, `chiocca/v2/auditoria_assunto.py`, `chiocca/v2/catalogo_web.py`, `chiocca/v2/demonstracao_estatica.py`, `chiocca/v2/estudo2/lista.py`, `chiocca/v2/estudo2/registro.py`, `chiocca/v2/estudo2/secundaria.py`, `chiocca/v2/estudo2_numeros.py`, `chiocca/v2/exemplos.py`, `chiocca/v2/ficha_do_motor.py`, `chiocca/v2/funcionarios_fre.py`, `chiocca/v2/gh_pages.py`, `chiocca/v2/invariante.py`, `chiocca/v2/ipe.py`, `chiocca/v2/leitor/avaliar.py`, `chiocca/v2/leitor/baixar.py`, `chiocca/v2/leitor/enet_documentos.py`, `chiocca/v2/leitor/excecoes.py`, `chiocca/v2/leitor_f1_2/assunto.py`, `chiocca/v2/leitor_f1_2/avaliar.py`, `chiocca/v2/leitura_real.py`, `chiocca/v2/mapa_do_dinheiro.py`, `chiocca/v2/mapa_do_dinheiro_relatorio.py`, `chiocca/v2/monitor.py`, `chiocca/v2/motor_v2/avaliacao.py`, `chiocca/v2/motor_v2/lista.py`, `chiocca/v2/motor_v2/registro.py`, `chiocca/v2/motor_v2_br14_br15.py`, `chiocca/v2/motor_v2_dentro_da_amostra.py`, `chiocca/v2/motor_v2_descricoes.py`, `chiocca/v2/motor_v2_invariante.py`, `chiocca/v2/na_data.py`, `chiocca/v2/relatorio_conferencias.py`, `chiocca/v2/reproducao_manual.py`, `scripts/fase0/baixar.py`, `scripts/fase0/varredura_pas.py`, `scripts/gerar_lock.py`

## 8. A verificação de fim de sessão (mudança g)

`python -m chiocca.mapa_dos_arquivos --fim-de-sessao`, com `--repositorio` para cada outro clone usado na sessão (o do `dados-brutos` e o do privado). Lista os arquivos das pastas do ambiente (seção 7) que o Git não versiona e cujo SHA-256 não está numa pasta de função (os manifestos do `dados-brutos` e do `estudo-2-dados`, inclusive as linhas que apontam para o privado, e o inventário dos dados brutos), fora os regeráveis da tabela abaixo que já foram refeitos com o mesmo SHA-256, com a conferência registrada no inventário; e, em cada clone, os arquivos fora do Git, os alterados sem commit e os commits não enviados. Calcula o SHA-256 dos bytes de cada arquivo, como na guarda, sem interpretar o conteúdo. Com `--envio SHA`, como o `scripts/envia.sh` a roda antes de enviar (decisão de Roberto de 21/12/2026), não conta como pendente o que esse envio leva: o commit do main e os commits ainda não enviados das cópias de dados, que o script envia antes dele. Por decisão de Roberto de 15/12/2026, roda antes de cada relatório a ele, e o relatório diz o resultado; "Nada só no ambiente" é a resposta esperada, e o comando sai com erro quando não é. Um regerável vale porque as entradas dele são conferidas na mesma passada: se uma entrada não estiver guardada, ela aparece na lista. Pela regra de Roberto de 21/12/2026, um arquivo gerado só pode ser declarado regerável se já tiver sido refeito pelo menos uma vez com o mesmo SHA-256, e essa conferência ficar registrada: `python -m chiocca.mapa_dos_arquivos --conferir-regeracao CLONE` compara cada arquivo das pastas regeráveis do ambiente com o mesmo arquivo refeito num outro clone (num commit conhecido, com as mesmas entradas) e registra no inventário os que saem iguais (o arquivo, o comando, o dia, o commit e `mesmo_sha256`). O que não sai igual, como os `.gz` da base (a hora no cabeçalho do gzip), tem de ser guardado no mesmo dia em que é gerado: no privado se tiver valor por companhia, no `dados-brutos` se não tiver. A verificação e a trava do inventário aplicam a regra, com teste: um arquivo de pasta regerável sem a conferência aparece como só no ambiente, e um item gerado só no ambiente ou regerável sem a conferência faz a trava falhar. A última coluna da tabela diz o que a conferência de 21/12/2026 achou, refeita no commit `7437a23`.

| Pasta ou arquivo regerável | Comando | De quê | Conferência de 21/12/2026 |
| --- | --- | --- | --- |
| `data/base/**` | `python -m chiocca.montar_base_ate_2023` | dos dados abertos da CVM em `data/brutos/cvm/` e das tabelas do ENET em `data/cache/enet/` | o `empresa_ano.csv` saiu igual; os 14 `contas_<ano>.csv.gz` saíram com o mesmo conteúdo descomprimido e outro SHA-256 (a hora no cabeçalho do gzip). Os 15 foram guardados no privado pela exceção de 21/12/2026; uma base nova é guardada no dia em que é gerada |
| `data/cache/enet/pendentes.txt` | `python -m chiocca.montar_base_ate_2023` | a lista das versões do ENET que faltam no cache, gravada pela montagem da base | saiu igual (vazio); os bytes vazios estão versionados no Git |
| `data/armazem/**` | `python -m chiocca.v2.armazem` | de `data/brutos/cvm/` e `data/cache/enet/` | nenhum arquivo no ambiente nem no inventário: nada a conferir; remontado, só vale como regerável depois de refeito com o mesmo SHA-256 |
| `data/armazem_mudanca5/**` | `python -m chiocca.v2.mapa_do_dinheiro armazem` | das fontes conferidas por `data/mudanca5_manifesto.csv`, em `data/brutos/mudanca5/` | 8 dos 10 arquivos saíram iguais (as tabelas que não são a de contas; conferência no inventário); a tabela de contas e o `manifesto.json` saíram com outro SHA-256, porque as tabelas do ENET no ambiente passaram de 139 para 341 documentos depois de 09/12/2026, e foram guardados pela exceção (contas no privado, o manifesto no `dados-brutos`) |

Ficam fora da verificação:

- `data/privado/**`: é um clone do repositório privado, que é ele mesmo a pasta de função; o clone entra pelo `--repositorio`
- `referencias/**`: livros e PDFs de estudo, com direitos autorais, só para leitura local; nenhum número é calculado deles
