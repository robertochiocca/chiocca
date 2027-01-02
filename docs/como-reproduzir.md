# Como reproduzir

> **Aviso (achado BR-01 da auditoria, 30/11/2026).** A base é montada sempre com `python -m chiocca.montar_base_ate_2023`, que só monta os exercícios de 2010 a 2023 e não aceita anos. Não chame `python -m chiocca.montar_base` direto: o script é congelado e, sem anos, usa o padrão de 2010 a 2025, que processa exercícios lacrados (o desvio de 23/11/2026, registrado no plano do v2). Um teste confere que os comandos documentados usam o ponto de entrada e que nenhum código não congelado chama a montagem fora de 2010 a 2023.

Os comandos completos e a estrutura do repositório, que saíram do README em 21/11/2026. A instalação e os testes estão no [README](../README.md), seção "Como rodar".

## Como funciona

```
Dados abertos da CVM (DFP, todas as versões, incluindo empresas canceladas)
        ↓
Base "como era na época": a versão pública em cada data de corte
        ↓
Sinais do catálogo: M-score de Beneish e sinais adaptados ao Brasil
        ↓
Regras de alerta fixadas no pré-registro, antes de olhar os dados
        ↓
Avaliação: casos reais acertados, alarmes falsos, comparação com uma regra simples
        ↓
Ficha de alerta: qual sinal disparou, com qual número e de qual conta da DFP
```

## Dependências

O estudo 1 foi gerado com pandas 3.0.5 e numpy 2.5.3. Todas as dependências, inclusive as transitivas, estão travadas em [`requirements-lock.txt`](../requirements-lock.txt) (gerado por `scripts/gerar_lock.py`), e o CI instala a partir dele. O projeto exige Python 3.12 ou mais, porque o numpy 2.5.3 não tem distribuição para Python 3.11; o CI roda em 3.12 e 3.13. O Python das duas listas lacradas (3.13.18) e os pacotes exatos do arquivo estão guardados no `chiocca-dados-privados` desde 25/12/2026, e o estudo 1 foi refeito no mesmo dia só com essas cópias ([inventário](auditoria/inventario-dados-brutos.md)). A API (Fase D) usa FastAPI, Pydantic e uvicorn, fixados no `pyproject.toml` como as demais dependências; os testes da API usam o httpx.

## O que vale hoje (15/12/2026)

- Os comandos abaixo baixam a versão do dia, e a CVM regera arquivos: parte dos arquivos baixados em 07/11/2026 (`data/manifesto_brutos.csv`) tem hoje outros bytes, e `python -m chiocca.dados verificar` acusa esses arquivos. As cópias guardadas, as de 07/11/2026 que ainda existiam e as dos downloads seguintes, estão no branch órfão `dados-brutos`, com o manifesto; o [inventário](auditoria/inventario-dados-brutos.md) diz quais são iguais às registradas e quais se perderam.
- Refazer o estudo 1 só com as cópias guardadas é possível: a [conferência de reprodução](auditoria/reproducao-estudo-1.md) parou na primeira execução, porque parte das tabelas do ENET usadas pelo estudo nunca tinha sido guardada (achado BR-18); com as 210 versões que faltavam guardadas no `dados-brutos` e a emenda escrita antes, a segunda execução, de 15/12/2026, bateu em tudo: 3.884 de 3.884 folhas comparadas de `docs/resultados_numeros.json` iguais. Isso vale para as cópias guardadas hoje, não para as de 07/11/2026, que em parte se perderam. Por estes comandos, as versões do ENET são baixadas no dia e guardadas numa cópia de trabalho do `dados-brutos` antes do uso, com o SHA-256 no manifesto (`python -m chiocca.enet_guardado`, achado BR-18).
- A última reprodução manual que passou inteira no GitHub é a de 27/12/2026 (achado BR-03). Ela refez os sinais do estudo 1 só com as cópias guardadas, com as mesmas tabelas, e os 192 documentos do leitor vieram do site da CVM, todos com o SHA-256 da lista. Em 25/12/2026, o job tinha parado duas vezes: a primeira por um erro do agente, e a segunda porque 47 dos 192 documentos do leitor não vieram do site da CVM. A cópia de 07/11/2026 do resultado empresa a empresa do estudo 1 (`resultados/sinais_empresa_ano.csv`) não foi guardada; o resultado regerado pela segunda execução da conferência está guardado no `chiocca-dados-privados`, com o SHA-256 no [inventário](auditoria/inventario-dados-brutos.md), e os comandos abaixo o refazem com os dados do dia.

## Comandos

```
python -m pip install -r requirements-lock.txt && python -m pip install -e . --no-deps
git worktree add ../dados-brutos dados-brutos   # cópia de trabalho do branch dos dados brutos
git clone <chiocca-dados-privados> ../chiocca-dados-privados   # só no ambiente do agente: o repositório privado, para os arquivos com dado de pessoa física (BR-19)
python -m chiocca.dados baixar --dados-brutos ../dados-brutos --privados ../chiocca-dados-privados   # baixa DFP, FCA e cadastro da CVM; guarda cada arquivo com dado de pessoa física no privado (cvm/dados-abertos/<conjunto>/<data>/) e só a versão sem nomes (DFP e FCA até 2023 e cadastro) no dados-brutos (cvm/sem-nomes/<conjunto>/<data>/), os dicionários no dados-brutos; só depois copia os originais para data/brutos/cvm/
python -m chiocca.dados verificar     # confere os arquivos contra o registro de 07/11/2026 (data/manifesto_brutos.csv), que nenhum comando reescreve
python -m chiocca.montar_base_ate_2023   # monta a base (2010 a 2023) e lista as versões da época que precisam do ENET
python -m chiocca.enet_guardado tabelas data/cache/enet/pendentes.txt --dados-brutos ../dados-brutos --cache data/cache/enet   # baixa essas versões (só consolidado), guarda cada uma no dados-brutos (cvm/enet/tabelas/<data>/) e só depois copia para o cache
python -m chiocca.montar_base_ate_2023   # monta de novo, agora com as versões do ENET
python -m chiocca.relatorio_base      # gera docs/base.md e docs/en/base.md
python -m chiocca.sinais_amostra      # sinais e alertas de todas as empresa-anos, em resultados/ (fora do git)
python -m chiocca.guarda_privado resultado resultados/sinais_empresa_ano.csv --pasta estudo-1 --privados ../chiocca-dados-privados --o-que "..." --what "..."   # no mesmo dia: guarda o resultado por companhia no repositório privado e põe o SHA-256 no inventário (mudança d do mapa dos arquivos)
python -m chiocca.emenda5             # secundária da emenda 5, em resultados/
python -m chiocca.americanas          # duas leituras da Americanas, em resultados/
python -m chiocca.relatorio_resultados  # gera os resultados e o resumo, em PT e EN
python -m chiocca.ficha 20990 2021 pt  # ficha de alerta de uma empresa-ano
python -m chiocca.v2.relatorio_conferencias  # conferências de qualidade na base, até o lacre
python -m chiocca.v2.armazem          # armazém temporal em data/armazem (fora do git)
python -m chiocca.v2.buscar_enet 2024-12-31 --dados-brutos ../dados-brutos   # busca no ENET as versões que a data precisa (comando separado); guarda cada uma (a tabela e a escala da página) no dados-brutos e só depois copia para o cache
python -m chiocca.v2.invariante       # invariante do estudo 1 e corte na data máxima
python -m chiocca.dados baixar-ipe --dados-brutos ../dados-brutos --privados ../chiocca-dados-privados   # índices do IPE de 2010 a 2024 (fatos relevantes e comunicados; só metadados), só no privado (dado de pessoa física, BR-19)
python -m chiocca.dados baixar-itr --dados-brutos ../dados-brutos --privados ../chiocca-dados-privados   # ITR de 2011 a 2023 (os dados novos de 25/12/2026): o original no privado e a versão sem nomes no dados-brutos
python -m chiocca.v2.monitor verificar   # monitor da CVM: novidades de DFP, ITR e IPE numa fila de revisão (só lista)
python -m chiocca.v2.investigacao 20990 2021 2022-04-30 pt   # investigação em JSON (com --pdf, em PDF)
python -m chiocca.v2.exemplos         # exemplos de referência em docs/exemplos/
python -m chiocca.v2.ficha_do_motor   # ficha do motor (docs/ficha-do-motor.md e docs/en/engine-card.md)
python -m chiocca.v2.api 8000         # API em http://127.0.0.1:8000/api/v1 (documentação em /api/v1/docs)
CHIOCCA_MODO_DEMONSTRACAO=1 python -m chiocca.v2.api 8000   # a mesma API no modo demonstração (só os casos do gabarito)
cd web && npm ci && npm run build && npm start   # interface em http://localhost:3000 (fala com a API em :8000)
python -m chiocca.v2.demonstracao_estatica --processos 4   # demonstração estática em web/public/demo/ (JSON e PDF, fora do git)
python -m chiocca.v2.mapa_do_dinheiro site web/public/demo/indice.json web/public/mapa   # o mapa do dinheiro do site em web/public/mapa/ (JSON e manifesto de SHA-256, fora do git; lê o armazém da mudança 5)
cd web && npm run build:estatico && npm run test:tela   # site estático em web/out/, sem API, e o teste de tela
cd web && npm run varrer:demo   # antes de publicar: todas as investigações da demonstração no navegador, PT e EN
make demo                       # na raiz: a demonstração no computador, com os exemplos de docs/exemplos/ e sem baixar nada (porta 3000; outra: make demo PORTA=8080)
python -m chiocca.v2.gh_pages PASTA_DO_GH_PAGES --varredura varredura.json   # monta o branch gh-pages (veja o módulo)
python -m chiocca.mapa_dos_arquivos --fim-de-sessao --repositorio ../dados-brutos   # no fim da sessão: o que só existe no ambiente
python -m pytest                      # testes sem rede
```

Os testes leem o `dados-brutos` no commit que o [inventário](auditoria/inventario-dados-brutos.md) registra, não na ponta do branch: um arquivo novo no branch não muda o resultado de um commit antigo, nem o de uma tag. Num clone sem os branches de dados, os testes que os leem são pulados, com o motivo escrito (`python -m pytest -rs` mostra); no CI, que baixa o histórico inteiro, a falta do branch é erro (decisão de Roberto de 25/12/2026).

No fim de cada sessão de trabalho, `python -m chiocca.mapa_dos_arquivos --fim-de-sessao`, com `--repositorio` para cada outro clone usado, diz se algum arquivo de dados ou de resultados só existe no ambiente, sem cópia numa pasta de função, e se algum clone tem arquivo fora do Git, alteração sem commit ou commit não enviado; a resposta esperada é "Nada só no ambiente" (mudança g do [mapa dos arquivos](mapa-dos-arquivos.md), seção 8).

O relatório de cada sessão a Roberto começa com a saída de `python -m chiocca.relatorio_de_sessao <commit inicial>`, sem editar (decisão de Roberto de 21/12/2026). O comando espera o CI terminar e lista, para cada commit enviado ao ramo de trabalho depois do commit inicial, o CI job a job, se a mensagem termina só com a linha da direção, se algum arquivo registrado (registros de congelamento e os arquivos que eles registram, pré-registros, carimbos, listas lacradas e o resultado dos EUA) mudou ou mudou de lugar, se mudaram dependências, workflows ou o `CLAUDE.md` e se mudou alguma ficha do laboratório já aprovada, do Brasil ou dos EUA, com o número de emendas no JSON antes e depois (uma ficha aprovada só muda por emenda decidida por Roberto, decisão de Roberto de 21/12/2026); depois, os commits enviados ao `dados-brutos` e ao `chiocca-dados-privados` e a saída da verificação de fim de sessão. Não decide nem interpreta: só lista, e sai com erro quando alguma dessas conferências não passa.

## Reprodução manual de 2010 a 2023 (achado BR-03)

O workflow `.github/workflows/reproducao-manual.yml` monta a base e o armazém de 2010 a 2023 num runner do GitHub e roda os testes que, sem esses dados, pulam no CI. Só roda por acionamento manual, nunca no CI automático, e só com o último exercício 2023. Quem decide o que entra é o lacre do produto (`chiocca/v2/lacre.py`): DFP e FCA de exercícios até 2023; o índice do IPE e o FRE até 2024, dos quais o produto só usa o que foi entregue até 31/12/2024 (segunda execução, decisão de Roberto de 30/11/2026). O job falha se aparecer DFP ou ITR de exercício de 2024 em diante, conteúdo do IPE entregue depois de 31/12/2024 ou qualquer arquivo de 2025 em diante. Não guarda artefato, e o log só traz contagens agregadas, os nomes das seções dos exemplos que diferem do guardado (sem valores) e o resultado dos testes, teste por teste, sem traceback. No fim, conta para o BR-12 as empresa-anos em que a depreciação da DVA do DEPI do v2 vem de contas diferentes em t e em t-1 (zero na primeira execução).

- **Como acionar:** em Actions, "Reprodução manual (2010 a 2023)", "Run workflow", escolhendo o branch, o último exercício 2023 e o modo `reproducao`; ou `gh workflow run reproducao-manual.yml --ref <branch> -f ultimo_exercicio=2023 -f modo=reproducao`. O GitHub só oferece o `workflow_dispatch` de um workflow que já está no branch padrão; a execução usa o arquivo do branch escolhido.
- **Sempre os mesmos bytes (decisão de Roberto de 21/12/2026):** o job não baixa os dados abertos da CVM do dia. Copia as cópias guardadas no branch `dados-brutos`, só os 62 arquivos que usa, pelo lacre. Para cada arquivo, usa a cópia com os bytes de 07/11/2026, se houver (52), senão a de 23/11/2026 (10), a regra da [conferência de reprodução do estudo 1](auditoria/reproducao-estudo-1.md). O SHA-256 de cada uma é conferido com o manifesto do branch antes de copiar; se faltar alguma ou alguma não bater, nada é copiado e o passo diz quais. O passo de conferência mostra quantas têm os bytes de 07/11/2026 (`data/manifesto_brutos.csv`).
- **Sem dado de pessoa no job (BR-19, opção A, decisão de Roberto em resposta ao relatório de 21/12/2026, à noite):** a DFP, o FCA e o cadastro têm dado de pessoa física (administradores, auditor pessoa física, contatos) e, desde 22/12/2026, o `dados-brutos` só tem a versão sem nomes deles (`cvm/sem-nomes/`), com as colunas de pessoa, de contato e de texto livre esvaziadas e o resto no mesmo formato (`chiocca/sem_nomes.py`); os originais, o FRE e o IPE ficam só no `chiocca-dados-privados`, que nenhum workflow lê. O job usa a versão sem nomes de cada um dos 29 arquivos, pela cadeia do [inventário](auditoria/inventario-dados-brutos.md) (o SHA-256 do original, o script e o SHA-256 da versão sem nomes), e deixa de fora os 30 do FRE e do IPE. Por isso, as partes que leem o parecer do auditor (`TXT_PARECER_DECL`), o auditor do FCA, o assunto do IPE ou o FRE passam a rodar só no ambiente do agente: o diagnóstico dos exemplos só diz que roda lá, e os testes que comparam a amostra da demonstração e os exemplos com a API são pulados no job. No ambiente do agente, `python -m chiocca.v2.reproducao_manual copiar <cópia do dados-brutos> --privados <clone do privado>` copia os originais do privado, com o SHA-256 conferido, e essas partes rodam inteiras.
- **O que ele confere:** a consistência entre a base, os sinais do estudo 1, o armazém e a lista do estudo 2, todos das cópias guardadas.
- **A demonstração e o leitor:** a pasta `demo/` da demonstração pública (gh-pages) é copiada para `web/public/demo/`, conferida pelo manifesto do próprio gh-pages; dela sai a lista de documentos do leitor, baixados do ENET no runner, sem guarda (não podem ir para o Git público, e nenhum workflow lê o repositório privado). Cada um é pedido por uma conexão só, com pausa e novas tentativas (decisão de Roberto de 25/12/2026), porque o site da CVM recusa parte das conexões. Cada documento é conferido com o SHA-256 da lista do inventário dos dados brutos (os bytes de 11/11/2026, guardados em 21/12/2026 por decisão de Roberto, seção dos documentos do leitor do [inventário](auditoria/inventario-dados-brutos.md)); se algum não bater, faltar ou vier sem o grupo, o passo falha, o job para e o log diz qual (número do documento e tipo) e, no que não veio, o motivo.
- **Dados do dia (modo à parte):** com o modo `dados-do-dia` (`-f modo=dados-do-dia`), o job só baixa os mesmos 62 arquivos do dia da CVM, calcula o SHA-256 em memória e diz quais mudaram em relação às cópias guardadas. Não grava os arquivos nem calcula nada com eles.
- **As tabelas do ENET:** o job não baixa tabela do ENET (mudança c do [mapa dos arquivos](mapa-dos-arquivos.md)): ele só tem permissão de leitura e não usa segredo, por isso não poderia guardar o que baixasse. Lê, só para leitura e sem credencial guardada, o manifesto e as tabelas do ENET do branch `dados-brutos`, confere o SHA-256 de cada uma e copia para o cache; se faltar alguma versão, o passo falha e só conta as que faltam, que são baixadas e guardadas fora do job (`python -m chiocca.enet_guardado`) antes de rodar de novo.
- **O FRE:** os dados abertos só têm a última versão de cada formulário; as versões recebidas depois de 31/12/2024 ficam no arquivo, o produto não as usa, e o log mostra quantas são.

### Checagem mensal

O workflow `.github/workflows/checagem-mensal.yml` (decisão de Roberto de 21/12/2026) roda no dia 2 de cada mês, só com permissão de leitura, e pode ser acionado à mão em Actions. São dois jobs. O primeiro refaz o estudo 1 a partir das cópias guardadas no `dados-brutos`, como o job do BR-03 (`python -m chiocca.reproducao_estudo_1 conferir PASTA`: o código congelado do commit da execução, as entradas e as versões do ENET da emenda de 15/12/2026), e falha se algum número de `docs/resultados_numeros.json` ou o SHA-256 registrado da saída empresa a empresa não bater. O segundo roda os dados do dia (`python -m chiocca.v2.reproducao_manual dados-do-dia`) e lista os arquivos da CVM que mudaram em relação às cópias guardadas, sem gravar nada e sem calcular nada com eles. O resultado sai no resumo da execução, só com contagens e nomes de arquivo. O workflow não lê o repositório privado, não grava em nenhum branch, não usa segredo e não publica nada. O GitHub só roda o agendamento do workflow que está no branch padrão.

### Coleta semanal

O workflow `.github/workflows/coleta-semanal.yml` (decisão de Roberto de 25/12/2026) roda toda segunda-feira, só com permissão de leitura, e pode ser acionado à mão em Actions. Ele compara o tamanho e a data dos arquivos da CVM (DFP, ITR, FCA, FRE e IPE) com as cópias guardadas, pelo manifesto do `dados-brutos`, e a lista de conjuntos de dados do portal com a da semana anterior. Só olha o cabeçalho dos arquivos: não baixa, não abre e não usa o repositório privado. O resumo diz só quais arquivos mudaram e quais conjuntos são novos, sem companhia nem pessoa. No começo de cada sessão, o agente lê o último resumo (`python -m chiocca.coleta_semanal ultimo`) e guarda o que mudou, com data e SHA-256, no mesmo dia (`python -m chiocca.coleta_semanal guardar --dados-brutos PASTA --privados CLONE`).

A regra de quando guardar é a decisão de Roberto de 26/12/2026:

- **A DFP e o ITR dos dois exercícios mais recentes:** a cada duas semanas, se mudaram. A CVM só mantém a última versão de cada um, e essas cópias vão mostrar correções que hoje somem. Toda semana, com o resto, passaria de 5 GB por ano.
- **Os outros arquivos:** uma vez por mês, se mudaram.
- **O que ainda não tem cópia:** na hora.

Tudo fica só no `chiocca-dados-privados`, e nenhum arquivo é aberto; o `dados-brutos` recebe só a linha do manifesto, com a data e o SHA-256. O job não guarda nada, porque não tem acesso ao privado: a guarda depende de uma sessão aberta. A coleta só avisa e guarda: não calcula sinal, não cruza nada e não escreve ficha.

A pedido de Roberto (27/12/2026), uma sessão agendada também faz isso a cada duas semanas, a partir de 10/01/2027: nos dias 10 e 24 de cada mês, para que passem sempre pelo menos 14 dias entre uma guarda e a outra. Ela só roda `bash scripts/guarda_a_coleta.sh`, que guarda o que mudou, envia só isso e diz na última linha se deu certo. Não faz mais nada e só avisa se falhar.

Outra tarefa agendada, pedida por Roberto em 29/12/2026, faz a guarda dos [dois braços do Brasil](pre-registro-dois-bracos-rascunho.md): em 30 de abril e em 7 de maio, de 2027 a 2032, ela roda `bash scripts/guarda_a_coleta.sh --corte`, que guarda a DFP e o ITR do último exercício encerrado, mesmo que não tenham mudado. Em 7 de abril, a pedido de Roberto (31/12/2026), ela só confere se os dois repositórios estão ligados, com a opção `--confere`, e avisa se faltar algum. Nesse dia, não guarda nada. Fora isso, não faz mais nada e só avisa se falhar.

- **O dia 7** não vem, em nenhum dos seis anos, antes do domingo em que a CVM refaz os arquivos nem depois do último dia da lista. Em 2028, é o próprio domingo, e a sessão roda no fim da tarde.
- **Se a lista sair antes do dia 7,** a sessão da lista roda o mesmo comando antes.
- **As cópias de 10 e de 24 de abril,** da coleta de cada duas semanas, ficam de reserva.
- **Se a tarefa falhar,** os dois arquivos podem ser baixados à mão até o domingo seguinte ao corte.

## Estrutura

```
catalogo_sinais.yaml      sinais: fórmula, contas da DFP, referências, fase (PT e EN)
glossario_pt_en.yaml      termos contábeis e do estudo, PT ↔ EN
data/gabarito_casos.csv   casos reais com datas, fontes, notas (PT e EN) e se são acertáveis
data/casos_em_observacao.csv  casos sem decisão final ou de fronteira (emenda 8)
data/manifesto_brutos.csv  URL, tamanho e SHA256 das cópias de 07/11/2026 dos dados abertos da CVM; nenhum comando o reescreve
chiocca/                  código: download, base "como era na época", sinais e avaliação
tests/                    testes sem rede, inclusive o teste de referência
docs/reconhecimento.md    reconhecimento dos dados da CVM (Fase 0) e revisão do gabarito
docs/base.md              números da base "como era na época", gerados por script
docs/resultados.md        sinais, alertas e métricas do pré-registro, gerados por script
docs/resumo.md            resumo de uma página, gerado por script
data/cdi_sgs4389.csv      CDI diário do Banco Central (SGS 4389), snapshot versionado
data/exemplo_resolvido.json  empresa fictícia com valores esperados (teste de referência)
docs/pre-registro.md      decisões do estudo, assinadas antes dos dados
PROMPT.md                 especificação de construção para o agente de código
```
