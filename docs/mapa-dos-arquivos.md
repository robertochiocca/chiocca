# Mapa dos arquivos (proposta para aprovação)

> **Proposta, nada foi movido.** Pedido de Roberto de 15/12/2026 ("a organização dos arquivos"): cada arquivo numa pasta pela função, e nada de que um número dependa morando só no ambiente. Este documento é o mapa e a lista para aprovação. Nada se move antes dela. Documento escrito à mão, sem números gerados; depois da aprovação, o mapa vira um JSON versionado, com o documento gerado dele e o teste do item 2.

## 1. As funções, onde moram e o que as protege

"Ambiente" é a máquina da sessão: some quando a sessão acaba. "Público" é o repositório `robertochiocca/chiocca`; "privado" é o `chiocca-dados-privados`.

| Função | Onde mora | Quem escreve | O que protege | Quem pode ler |
| --- | --- | --- | --- | --- |
| Código e testes | `chiocca/`, `tests/`, `web/`, `scripts/` e `.github/` no público; o branch de trabalho chega à `main` por PR com merge commit, feito por Roberto | o agente, sob a direção de Roberto; o merge, só Roberto | Git sem force push, um envio por commit, a suíte inteira antes de cada envio, o CI job a job; o código congelado nos registros de SHA-256 (`docs/estudo_2_codigo_congelado.json`, `docs/motor_v2_codigo_congelado.json`, `docs/eua_codigo_congelado.json`, `docs/leitor_congelado.json`, `docs/leitor_congelado_f1_2.json`), com testes | qualquer pessoa |
| Downloads brutos da CVM, dados abertos (DFP, FCA, FRE, IPE, cadastro) | branch órfão `dados-brutos` do público, hoje em `brutos/<data>/`, com um `manifesto.csv` (URL, data e hora, bytes, SHA-256); a cópia de trabalho em `data/brutos/cvm/`, no ambiente | hoje, `python -m chiocca.dados baixar` grava no ambiente e a cópia para o `dados-brutos` é feita à parte | o branch só se acrescenta, sem force push; o SHA-256 no manifesto; o inventário no `main` (`docs/auditoria/inventario_dados_brutos.json`), com teste contra a ponta do branch | qualquer pessoa; os exercícios lacrados (2024 em diante) são guardados sem abrir |
| CVM, ENET (tabelas consolidadas) | `dados-brutos`, em `brutos/<data>/enet/`; o manifesto do ENET no `main` (`data/enet_manifesto.csv`); a cópia de trabalho em `data/cache/enet/` | `python -m chiocca.enet_guardado`, que guarda no mesmo dia e só depois copia para o cache; `python -m chiocca.v2.buscar_enet` e o job manual do BR-03 ainda baixam sem guardar (ponto aberto do BR-18) | como acima, e a trava do BR-18 | qualquer pessoa |
| CVM, documentos do IPE e do ENET (PDF) | privado, em `cvm/<data>/`; cada um com uma linha no manifesto do `dados-brutos` que diz onde está | `chiocca.enet_guardado` e `chiocca.recuperacao` | SHA-256 na linha do manifesto; o privado sem force push | Roberto e quem ele autorizar |
| Banco Central (CDI, série SGS 4389) | `data/cdi_sgs4389.csv` no público (registrado no código congelado) e a cópia em `dados-brutos` (`brutos/2026-11-07/`) | `python -m chiocca.dados` (CDI) | os registros de SHA-256 do código congelado | qualquer pessoa |
| SEC (FSDS e `submissions.zip`) | privado, em `eua/2026-11-29/`, pelo Git LFS; uma linha por arquivo no manifesto do `dados-brutos`; o manifesto da frente dos EUA no público (`data/eua_manifesto.csv`); a cópia de trabalho em `data/eua/` | os comandos congelados da frente dos EUA gravam em `data/eua/`; a cópia para o privado foi feita à parte | SHA-256 nos manifestos; o carimbo do resultado dos EUA | Roberto e quem ele autorizar; a frente dos EUA fica fora do README, do site e da API |
| Insumos do estudo 2 | branch `estudo-2-dados` do público (`brutos/`, `enet/`, `contingencia/` e `estudo_2_manifesto.csv`) | ninguém: não muda | o manifesto do estudo 2 citado pelas listas lacradas e pelos carimbos | qualquer pessoa; os exercícios lacrados guardados sem abrir |
| Resultados gerados, agregados | JSONs versionados no público (`docs/resultados_numeros.json`, `docs/invariante_numeros.json`, `docs/conferencias_numeros.json`, `docs/auditoria/*.json`, `docs/laboratorio/**/resultados/*.json` e os demais), com os documentos gerados deles | os comandos de cada estudo, conferência e experimento | Git; os números dos documentos saem do JSON, com teste | qualquer pessoa |
| Resultados gerados, por companhia | privado: `estudo-1/2026-12-15/sinais_empresa_ano.csv` (o resultado do estudo 1 regerado) e `eua/2026-11-29/empresa_anos.csv.gz` (o dos EUA), com o SHA-256 no inventário; os comandos gravam primeiro em `resultados/`, no ambiente | os comandos congelados gravam em `resultados/`; a cópia para o privado é feita à parte | SHA-256 no inventário e no documento que o usa | Roberto e quem ele autorizar; nunca no público (tem alerta por companhia) |
| Registros congelados | no público: os pré-registros e as emendas registradas, os registros de congelamento (`docs/*_congelado.json`), os carimbos (`docs/carimbos/`), os branches `estudo-1-final` e `congelamento-v2` a `congelamento-v8`, e os arquivos que os registros listam | ninguém: não mudam | SHA-256 nos registros, OpenTimestamps, testes que acusam qualquer mudança | qualquer pessoa |
| Documentos do produto, da auditoria e do laboratório (PT e EN) | `docs/` e `docs/en/`; a auditoria em `docs/auditoria/` e `docs/en/audit/`; o laboratório em `docs/laboratorio/`, `docs/en/lab/` e `docs/laboratorio-*.md` | o agente, sob a direção de Roberto, PT e EN no mesmo commit | testes de paridade PT e EN e dos números | qualquer pessoa |
| Listas lacradas | com Roberto; no público, só o SHA-256 (`docs/estudo_2_lista_lacrada.json`, `docs/motor_v2_lista_lacrada.json`) e os carimbos | Roberto | o SHA-256 carimbado no Bitcoin | só Roberto |
| PDFs | só no privado; as exceções são os exemplos gerados (`docs/exemplos/`) e o `gh-pages` | quem baixa ou gera | SHA-256 no manifesto | Roberto e quem ele autorizar |
| Cópias de trabalho (ambiente) | `data/brutos/`, `data/cache/`, `data/base/`, `data/armazem*/`, `data/eua/`, `data/monitor/` e `resultados/` | os comandos | nada: somem com o ambiente | só a sessão |

As cópias de trabalho continuam existindo: o código congelado lê daí (o pré-registro do estudo 2 e as listas lacradas citam `data/brutos`, `data/cache` e `data/base`), e nada nele pode mudar. A regra proposta é que nenhuma cópia de trabalho seja o único lugar de um arquivo: cada uma tem de ter o mesmo SHA-256 de um arquivo guardado numa pasta de função, ou ser regerável só a partir de arquivos guardados.

## 2. A estrutura proposta, por fonte e conjunto

No lugar de `brutos/<data>/`, para os downloads de agora em diante. Cada pasta de conjunto tem o seu `manifesto.csv` (nome, URL, data e hora do download, bytes e SHA-256), e o `manifesto.csv` da raiz continua como o índice de tudo, só com acréscimos.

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
```

**`chiocca-dados-privados`**

```
cvm/ipe-documentos/<data do download>/           (PDF)
cvm/enet-documentos/<data do download>/          (PDF)
cvm/legislacao/<data do download>/               (PDF)
sec/fsds/<data do download>/                     (Git LFS)
sec/submissions/<data do download>/              (Git LFS)
resultados/<estudo, conferência ou experimento>/<data da execução>/   (por companhia)
ferramentas/<data do download>/                  (pacotes de terceiros guardados, como o era_py)
```

## 3. O que se moveria, o que fica e por quê

**Nenhum arquivo existente se move.** A estrutura nova vale para o que for gravado depois da aprovação. O que existe fica onde está:

- `dados-brutos`, `brutos/<data>/`: o branch só se acrescenta (decisão de 14/12/2026: nunca se substitui nem se apaga), e os caminhos são citados por registros que não mudam. A emenda 1 do BR-EXP-001 cita `brutos/2026-11-23/`. A emenda da conferência de reprodução do estudo 1 cita cada versão do ENET pelo caminho, em `brutos/2026-11-23/enet/`, `brutos/2026-11-24/enet/` e `brutos/2026-12-15/enet/`. O `data/enet_manifesto.csv` e o `manifesto.csv` do branch, que só se acrescentam, também têm os caminhos. Mover seria apagar caminhos citados.
- Privado, `eua/2026-11-29/`: o resultado dos EUA cita o `submissions.zip` e o `empresa_anos.csv.gz` pelo caminho (`chiocca/eua/depois_do_resultado.py`, `docs/eua-depois-do-resultado.md` e o EN), e o resultado dos EUA não se move.
- Privado, `estudo-1/2026-12-15/`: citado pela conferência de reprodução (`docs/auditoria/reproducao_estudo_1.json` e os documentos PT e EN) e pelo inventário.
- Privado, `cvm/2026-12-14/`, `cvm/2026-12-15/` e `eua/2026-11-23/`: citados pelas linhas do manifesto do `dados-brutos`, que só se acrescenta (e `cvm/2026-12-15/` também por `tests/test_enet_guardado.py`).
- `estudo-2-dados`: nada muda.
- No público, `data/`: os manifestos e os dados versionados ficam. O `data/manifesto_brutos.csv` (as cópias de 07/11/2026) é citado pelo pré-registro do estudo 2 e pela ficha do BR-EXP-001; o `data/estudo_2_manifesto.csv`, pelas listas lacradas e pelos carimbos; o `data/cdi_sgs4389.csv`, o `data/eua_dff.csv`, os exemplos e `data/leitor/`, pelos registros do código congelado; o `data/gabarito_*.csv` e o `data/casos_em_observacao.csv`, pelos pré-registros.

**O que se guardaria (cópia, não movimento)**, por existir hoje só no ambiente e ter número que depende dele:

- os resultados por empresa-ano dos experimentos dos EUA (`resultados/laboratorio/*_empresa_anos.csv`), por companhia, para `resultados/laboratorio/<experimento>/<data>/` no privado, com o SHA-256 no inventário. Os números registrados desses experimentos estão nos JSONs agregados; estes arquivos são o detalhe de onde eles saíram. Proposta: guardar; Roberto decide.

O resto do ambiente é cópia de trabalho de arquivos já guardados (`data/brutos/`, `data/cache/enet/`, `data/eua/`, `resultados/sinais_empresa_ano.csv` e `resultados/eua/empresa_anos.csv.gz`, iguais pelo SHA-256 aos guardados) ou é regerável a partir deles (`data/base/` e `data/armazem_mudanca5/`). A verificação de fim de sessão (item 2 do pedido, depois da aprovação) confere isso arquivo por arquivo.

## 4. O que muda em cada proposta, e o que atualizar junto

| Mudança | Links, testes e manifestos a atualizar no mesmo commit |
| --- | --- |
| (a) O download guardado do ENET grava em `cvm/enet/tabelas/<data>/`, e o texto dos relatórios em `cvm/enet/textos/<data>/` | `chiocca/enet_guardado.py` (o caminho e `tabelas_guardadas`, que hoje procura `/enet/`), `tests/test_enet_guardado.py`, o `README.md` do `dados-brutos` (PT e EN), `docs/como-reproduzir.md` e `docs/en/how-to-reproduce.md`, o inventário (`chiocca/inventario_dados_brutos.py`, o JSON e os documentos PT e EN) e `tests/test_inventario_dados_brutos.py` |
| (b) O download dos dados abertos da CVM grava direto em `cvm/dados-abertos/<conjunto>/<data>/` de uma cópia de trabalho do `dados-brutos`, com o manifesto da pasta, e só depois copia para `data/brutos/cvm/`, conferindo o SHA-256; deixa de reescrever o `data/manifesto_brutos.csv`, que fica como o registro de 07/11/2026 | `chiocca/dados.py` (não está em nenhum registro congelado), os testes dele, `docs/como-reproduzir.md` e o EN, o inventário e o teste dele. O leitor congelado continua lendo `data/brutos/cvm/` |
| (c) `python -m chiocca.v2.buscar_enet` e o job manual do BR-03 passam a baixar pelo `chiocca.enet_guardado` (o ponto aberto do BR-18) | `chiocca/v2/buscar_enet.py` (não está em nenhum registro congelado; o `chiocca/enet.py`, congelado, não muda), o workflow do BR-03 (`.github/workflows/reproducao-manual.yml`), os testes deles, o BR-18 no registro de achados (PT e EN) |
| (d) Os downloads da SEC e o resultado por companhia de um comando congelado (`chiocca/eua/sec.py`, `chiocca/eua/fsds.py` e `chiocca/sinais_amostra.py` não podem mudar) passam a ser guardados por um comando novo, que roda no mesmo dia, copia para a pasta de função do privado e confere o SHA-256 | um módulo novo, com teste; o `README.md` do privado; o inventário e o teste dele |
| (e) Os documentos em PDF e os resultados por companhia vão para as pastas novas do privado | `chiocca/enet_guardado.py` (`guarda_documento`), `chiocca/recuperacao.py`, os testes deles, o `README.md` do privado, o inventário |
| (f) Os resultados por empresa-ano dos experimentos dos EUA guardados no privado (se Roberto aprovar) | o inventário (JSON, documentos PT e EN), o `README.md` do privado |
| (g) A verificação de fim de sessão: um comando que lista os arquivos de dados e de resultados que só existem no ambiente (`data/`, `resultados/` e os caches) e de que um número, uma ficha ou um documento depende, comparando o SHA-256 de cada um com os manifestos das pastas de função; roda antes de cada relatório, e o relatório diz o resultado ("Nada só no ambiente" é a resposta esperada) | um módulo novo, com teste sintético; `docs/como-reproduzir.md` e o EN |
| (h) Um teste que falha se um comando gravar dados ou resultados fora das pastas do mapa | o JSON do mapa (o documento passa a ser gerado dele), o teste novo, e este documento e o EN |

A ordem proposta: (g) e (h) primeiro, porque mostram o estado de hoje e travam o que vier; depois (a) a (f), uma por commit, cada uma com os manifestos e o inventário no mesmo commit.

## 5. Problemas que o mapa mostra

- O comando que baixa os dados abertos da CVM (`python -m chiocca.dados baixar`) reescreve o `data/manifesto_brutos.csv`, o registro das cópias de 07/11/2026 citado pelo pré-registro do estudo 2 e pela ficha do BR-EXP-001. Rodá-lo hoje mudaria esse arquivo na cópia de trabalho do Git (o commit mostraria a mudança, e nada foi enviado assim). A mudança (b) corrige isso.
- Os comandos congelados gravam onde o pré-registro diz, no ambiente; por isso a guarda é feita por um comando separado, e a verificação de fim de sessão é o que garante que ela aconteceu.
- O armazém temporal (`data/armazem/`) não está neste ambiente. Ele foi montado na Fase C1 com as cópias de 07/11/2026, parte das quais se perdeu (BR-18); hoje ele só pode ser remontado com as cópias guardadas, que em parte têm outros bytes, e o invariante não foi refeito sobre um armazém remontado. Isso fica registrado aqui e não muda nenhum número.
