# Lista de verificação do congelamento da confirmação dos EUA

> **Lista de verificação, não registrada: nada aqui foi feito.** Escrita por Claude em 08/12/2026, a pedido de Roberto (08/12/2026, item 4). Nenhum registro de SHA-256 foi gerado e nenhum arquivo foi carimbado. O rascunho do pré-registro ([`pre-registro-confirmacao-eua-rascunho.md`](pre-registro-confirmacao-eua-rascunho.md)) e o código da confirmação (`chiocca/confirmacao_eua/`) só são congelados e carimbados com a aprovação de Roberto, até 31/03/2027 (rascunho, seção 8). Os pontos que eram propostas foram decididos por Roberto em 08/12/2026 e estão marcados no texto. As seções 6 e 7 vieram da versão longa do rascunho, sem mudar nenhuma regra, com a versão curta que Roberto pediu em 01/01/2027. A versão em inglês está em [`docs/en/us-confirmation-freeze-checklist.md`](en/us-confirmation-freeze-checklist.md).

A lista segue o que já foi feito no estudo dos EUA (`docs/eua_codigo_congelado.json`, `chiocca/eua/registro.py`, `tests/test_eua_congelado.py` e `docs/carimbos/eua-registro.txt`) e no motor v2. Nenhum arquivo dos registros anteriores muda.

## 1. Os arquivos do registro de SHA-256

O registro fica em `docs/confirmacao_eua_codigo_congelado.json`, o caminho que a reserva da confirmação já espera (`chiocca.confirmacao_eua.reserva.REGISTRO`) e que ainda não existe. Os campos seguem o registro do estudo dos EUA:

| Campo | O que guarda |
| --- | --- |
| `pre_registro` | o caminho do texto registrado em PT e o hash do commit de registro (seção 4, passo 1) |
| `congelado_em`, `prazo`, `primeira_leitura` | a data do congelamento, 31/03/2027 e 03/05/2027, a data da primeira análise (a leitura anual de 2025) |
| `python`, `requirements_lock_sha256` | o Python 3.13 e o SHA-256 do `requirements-lock.txt` |
| `codigo` | cada arquivo do pacote `chiocca` que o cálculo carrega: os módulos da confirmação e as funções congeladas do estudo dos EUA, do v1 e do v2 que eles importam; mais o próprio módulo do registro. Do laboratório, só os nove arquivos que fazem a conta e a reserva dele (rascunho, seção 4.1; decisão de Roberto de 31/12/2026). O `chiocca/v2/lacre.py` entra sem o bloco da abertura (`sha256_registrado`), como nos registros anteriores. |
| `minimo_de_companhias` | o 5 de `chiocca/laboratorio/saida.py`, o único valor que a conta tira de um arquivo do laboratório que fica fora do registro (rascunho, seção 4.1) |
| `entradas_versionadas` | os arquivos versionados que o cálculo lê ou que o anexo A do texto cita: a referência de cobertura de 2020 a 2024 (`docs/confirmacao_eua_referencia_cobertura.json`), dada a cada análise; o manifesto do estudo (`data/eua_manifesto.csv`), que dá o SHA-256 dos trimestres até 2025q4 que a reserva confere antes de cada leitura (decisão de Roberto de 08/12/2026). Entram também três arquivos que o cálculo usa (decisão de Roberto de 08/12/2026). O resultado registrado do estudo dos EUA (`docs/eua_resultado.json`) entra porque o cálculo lê dele as empresa-anos planejadas da fração de informação. A simulação sequencial (`docs/laboratorio/resultados/PODER-SEQUENCIAL-v1.json`) entra porque o cálculo lê dela a fração esperada da intermediária. A calibração (`docs/laboratorio/resultados/PODER-CALIBRACAO-v1.json`) entra porque os fatores de escala escritos no código (1,08 e 1,06) saíram dela. |
| `registros_anteriores` | o SHA-256 de `docs/estudo_2_codigo_congelado.json`, `docs/motor_v2_codigo_congelado.json` e `docs/eua_codigo_congelado.json`, só para conferência; eles não mudam |

Ficam fora do registro:

- **os testes**, como no estudo dos EUA: o teste do congelamento tem de passar, mas nenhum teste é registrado;
- **o ensaio** (`chiocca/confirmacao_eua/ensaio.py`), que não entra no cálculo: o comando do cálculo lê a referência de cobertura por `calculo.le_referencia`, que saiu do ensaio para o cálculo (decisão de Roberto de 08/12/2026), e o fecho medido do comando não traz o ensaio;
- **oito arquivos do laboratório que o cálculo só importa**, como a fila, as fichas e a reserva do Brasil (a lista está na seção 6; decisão de Roberto de 31/12/2026). Fora eles, quem decide é o fecho medido: nenhum outro arquivo é tirado à mão;
- **o registro de desvios** (`docs/confirmacao-eua/desvios.json`), criado vazio no congelamento, que cresce depois;
- **o manifesto da confirmação** (`data/confirmacao_eua_manifesto.csv`) e a DFF de cada análise, criados só pelos downloads datados, a partir de 03/05/2027.

## 2. Como o registro é gerado

- **O módulo:** `chiocca/confirmacao_eua/registro.py`, como `chiocca/eua/registro.py`, já existe e é testado só em pastas temporárias (`tests/test_confirmacao_eua_registro.py`). A função `calcular()` devolve o registro, `python -m chiocca.confirmacao_eua.registro --commit <hash> --data <AAAA-MM-DD>` só o mostra, e `--gravar` grava o JSON. A gravação só aceita um commit de registro que já traga o texto registrado (`docs/pre-registro-confirmacao-eua.md`), e nunca sobrescreve um registro: hoje, ela é recusada. O módulo não foi executado para gravar o registro de verdade (decisão de Roberto de 08/12/2026); o teste do congelamento só entra no congelamento.
- **O fecho dos imports:** um processo novo importa o comando do cálculo (`chiocca.confirmacao_eua.comando`) e lista os módulos `chiocca.*` carregados, como `chiocca.eua.registro.fecho`. Do laboratório, ficam só os dez da lista `registro.DO_LABORATORIO`. Um teste com dados inventados mede quais deles rodam (`tests/test_confirmacao_eua_inteira.py`).
- **Onde e como roda:** no Python 3.13, numa cópia limpa do commit a congelar (`git status` vazio), com as dependências do lock.
- **Antes de gravar:** cada arquivo do fecho que também está num registro anterior tem de ter o mesmo SHA-256 dele. Os arquivos do laboratório da tabela do anexo A do texto têm de ter o SHA-256 da tabela. Se algum diferir, nada é gravado, e eu relato.
- **A conferência no cálculo:** antes de ler qualquer dado reservado, de baixar e de escrever nas pastas da confirmação, a reserva, os downloads e o relatório conferem o registro inteiro (cada SHA-256, o lock, o 5 do `saida.py` e o Python 3.13), como `chiocca.eua.estudo.confere_congelamento`, e o carimbo (`registro.confere_congelamento`), e não só que eles existem. Qualquer diferença recusa, sem abrir nenhum arquivo de dados.
- **O comando do cálculo:** `python -m chiocca.confirmacao_eua.comando <análise>` (`chiocca/confirmacao_eua/comando.py`, decisão de Roberto de 08/12/2026), uma análise por vez, pelo nome da tabela da seção 8 do rascunho (as leituras anuais de 2025 a 2029, a intermediária e a final); o ensaio é recusado e tem o comando próprio. Antes de criar o cliente da SEC e de qualquer pedido, ele confere o registro, o carimbo e a data da tabela (`reserva.autoriza`), que o JSON da análise ainda não existe (nunca é sobrescrito), que o registro de desvios existe e, na final, que o JSON da intermediária existe. Só então baixa os arquivos do dia, calcula pela reserva (na intermediária e na final, com as planejadas; na final, com a fronteira e a parada guardadas no JSON da intermediária) e grava o JSON e os relatórios em PT e EN. A barreira do pacote abre uma exceção só para ele (decisão de Roberto de 08/12/2026): além de `baixar.py`, só o comando nomeia `baixa`, `busca` e `Cliente`, e só pelos módulos `baixar` e `sec`, sem importar nenhum módulo de rede nem abrir dados. É testado só com dados sintéticos, um cliente falso e um cálculo falso (`tests/test_confirmacao_eua_comando.py`), e nunca rodou de verdade.

## 3. O teste do congelamento

`tests/test_confirmacao_eua_congelado.py`, como `tests/test_eua_congelado.py`, entra no mesmo commit que grava o registro e confere:

1. **o registro:** o registro recalculado é igual ao gravado, campo por campo, e o conjunto de arquivos do código não mudou. Qualquer mudança faz o teste falhar;
2. **as datas:** o congelamento é até 31/03/2027 e antes de 03/05/2027, a primeira data de `analises.ANALISES`, e o commit de registro aparece no texto registrado;
3. **o escopo:** os módulos da confirmação e as funções congeladas do estudo estão no código; do laboratório, só os dez arquivos do anexo A do rascunho (seção 6); e nenhum teste;
4. **os registros anteriores:** os arquivos em comum com eles têm o mesmo SHA-256;
5. **a tabela do anexo A:** os SHA-256 da tabela do texto registrado são os do registro;
6. **o carimbo:** o `.ots` começa com o cabeçalho do OpenTimestamps e guarda o SHA-256 do arquivo carimbado, como nos testes dos carimbos anteriores;
7. **o Python:** a conferência do cálculo passa no Python 3.13 e recusa outro Python.

No CI, o teste roda nas duas versões, 3.12 e 3.13; o item 7 funciona como em `tests/test_eua_congelado.py`.

## 4. Os commits do registro

Cada commit vai num push próprio, com a suíte Python inteira antes e o CI relatado job a job, e nenhum toca os arquivos dos registros anteriores. A ordem, como no estudo dos EUA (decisão de Roberto de 08/12/2026):

1. **O commit de registro do texto.** O rascunho vira o texto registrado: `docs/pre-registro-confirmacao-eua-rascunho.md` passa a `docs/pre-registro-confirmacao-eua.md`, e `docs/en/us-confirmation-preregistration-draft.md`, a `docs/en/us-confirmation-preregistration.md`. O aviso de rascunho sai, e entra uma seção de registro com a data. No mesmo commit mudam os testes e os textos que citam os caminhos antigos (hoje, os testes da confirmação, `tests/test_v2_docs.py` e o laboratório em PT e EN) e as docstrings do pacote que dizem "rascunho do pré-registro". Assim, o registro do passo 2 mede o código já com essa troca.
2. **O commit do congelamento.** Entram o hash do commit 1, anotado no texto sem mudar nenhuma regra, o registro gravado com `--gravar` e o teste do congelamento.
3. **O commit do carimbo:**
   - um carimbo só, como no estudo dos EUA (decisão de Roberto de 08/12/2026): `docs/carimbos/confirmacao-eua-registro.txt`, gerado por `registro.texto_do_carimbo`, com o hash do commit 1, o SHA-256 do texto em PT como está nele (`git show <commit>:<arquivo> | sha256sum`), como nos carimbos anteriores, e o SHA-256 do registro como está no commit 2;
   - `ots stamp` só nesse arquivo, que cria `docs/carimbos/confirmacao-eua-registro.txt.ots`. É esse carimbo que o código confere (`registro.confere_carimbo`), e não um `.ots` ao lado do registro: o `.ots` tem de guardar o SHA-256 do arquivo carimbado, e o arquivo carimbado, o commit de registro, o texto registrado e o SHA-256 do registro como ele está;
   - o registro de desvios vazio (`[]`);
   - os testes do carimbo.
4. **O `ots upgrade`,** depois da confirmação no Bitcoin, num commit próprio, como nos carimbos anteriores. O teste continua passando, porque o cabeçalho e o SHA-256 guardado não mudam.
5. **O PR:** com merge commit, feito por Roberto, quando ele pedir; a release, só se ele pedir. A main só muda por esse PR.

## 5. A ordem dos passos até 31/03/2027

| Quando | Passo |
| --- | --- |
| até 15/03/2027 | O texto revisto por Roberto (rascunho, seção 8). As peças do código pedidas para esta data já existem, com testes sintéticos: o módulo do registro, a conferência no cálculo e o comando do cálculo real de cada análise na data dela (seção 2). |
| antes do registro | O ensaio, obrigatório (decisão de Roberto de 08/12/2026): roda uma vez, fora do CI, no commit a congelar, depois das peças do código (seção 2), porque o código mudou depois do ensaio de 08/12/2026 (a máscara e o jackknife); e a comparação com o resultado registrado e com o US-EXP-005 é feita de novo antes do congelamento. |
| antes do registro | A conferência da máscara por subtração (decisão de Roberto de 14/12/2026): em cada saída da confirmação que traga o desfecho ou o alerta, conferir se alguma célula mascarada ("menos de 5") pode ser recuperada por subtração de totais exatos da mesma saída (por exemplo, um total exato menos as outras células exatas que o compõem). O que for achado é relatado a Roberto antes do registro. Só a conferência: nada muda agora. A contagem do EUA-19 (`docs/auditoria/contagem_eua_19.json`) fica como está, porque são contagens de versões de documentos públicos, sem desfecho e sem alerta. |
| antes do registro | A suíte inteira e o CI nas duas versões do Python; os testes dos registros anteriores passando (nenhum arquivo registrado mudou); nenhuma dependência fora do lock. |
| antes do registro | A aprovação explícita de Roberto do texto e do código, citando o commit aprovado. |
| até 31/03/2027 | Os passos 1 a 3 da seção 4, nesta ordem. |
| depois do carimbo | O `ots upgrade` (passo 4) e o PR, quando Roberto pedir (passo 5). |
| depois do congelamento | Nenhum arquivo do registro muda, e trabalho novo do laboratório vai para arquivos novos (rascunho, seção 4). Nenhum dado reservado é lido antes de 03/05/2027. Sem o registro e o carimbo, a reserva recusa a leitura dos dados reservados em qualquer data. |

## 6. Os arquivos do laboratório, em detalhe

O registro congela só o que faz a conta, no lugar da regra de 08/12/2026, que congelava tudo o que o cálculo importa (decisão de Roberto de 31/12/2026). Hoje, o cálculo importa 18 arquivos do laboratório: 10 entram, e 8 saem.

**Os que entram.** Os nove primeiros fazem a conta. O último entra para proteger a reserva.

| Arquivo | O que ele faz |
| --- | --- |
| [`eua/us_exp_005.py`](../chiocca/laboratorio/eua/us_exp_005.py) | separa as companhias em dez grupos de dívida, compara dentro de cada grupo e faz a logística da C1 |
| [`eua/poder_alerta.py`](../chiocca/laboratorio/eua/poder_alerta.py) | refaz os dez grupos em cada sorteio e calcula o erro da comparação |
| [`eua/poder_sequencial.py`](../chiocca/laboratorio/eua/poder_sequencial.py) | calcula as fronteiras da intermediária e da final |
| [`eua/poder_r2a.py`](../chiocca/laboratorio/eua/poder_r2a.py) | dá o alerta do R2a, junta as contas da C1 e faz a correção de Holm |
| [`eua/us_exp_006_v2.py`](../chiocca/laboratorio/eua/us_exp_006_v2.py) | calcula o R2a, o Z'' e o setor de cada companhia |
| [`eua/us_exp_006.py`](../chiocca/laboratorio/eua/us_exp_006.py) | busca as contas que o Z'' usa |
| [`eua/us_exp_008.py`](../chiocca/laboratorio/eua/us_exp_008.py) | calcula a C1 e a variante (d) do M-score |
| [`eua/eua_03.py`](../chiocca/laboratorio/eua/eua_03.py) | lê, nos arquivos da SEC, as contas do Z'' e da variante (d) |
| [`procedencia.py`](../chiocca/laboratorio/procedencia.py) | confere o SHA-256 de cada arquivo da SEC antes de ele ser lido |
| [`reserva.py`](../chiocca/laboratorio/reserva.py) | não faz a conta: é o único arquivo do laboratório que abre os dados americanos, e recusa os da reserva |

**Os que saem.** O cálculo só os importa: nenhum deles roda na conta.

| Arquivo | O que ele faz |
| --- | --- |
| [`registro.py`](../chiocca/laboratorio/registro.py) | a fila e as fichas dos EUA |
| [`ficha_br.py`](../chiocca/laboratorio/ficha_br.py) | as fichas do Brasil |
| [`reserva_br.py`](../chiocca/laboratorio/reserva_br.py) | a reserva do Brasil |
| [`saida.py`](../chiocca/laboratorio/saida.py) | grava os resultados do laboratório, com a máscara |
| [`eua/poder.py`](../chiocca/laboratorio/eua/poder.py) | a primeira simulação das chances |
| [`eua/eua_03_textos.py`](../chiocca/laboratorio/eua/eua_03_textos.py) | os textos do relatório do EUA-03 |
| [`eua/__init__.py`](../chiocca/laboratorio/eua/__init__.py) | a lista dos experimentos dos EUA e o comando que os roda |
| [`__init__.py`](../chiocca/laboratorio/__init__.py) | a descrição do pacote |

- **O valor guardado:** a conta tira um só valor de um arquivo que sai, o 5 de `saida.py`. No R2a, os setores com menos de 5 companhias vão juntos para "outros". O registro guarda esse 5, e o programa recusa rodar se ele mudar.
- **O teste:** `tests/test_confirmacao_eua_inteira.py` roda o comando da leitura de 2025, o da intermediária e o da final com companhias inventadas. Ele falha se outro arquivo do laboratório entrar na conta, ou se um dos nove sair dela.
- **Como a reserva dos EUA continua protegida:** com o arquivo dela no registro. Sem ele, ela ficaria menos protegida: quem mudasse `reserva.py` poderia abrir os exercícios de 2025 em diante num experimento, e só os testes acusariam, e eles podem mudar no mesmo commit. No registro, qualquer mudança nele faz a confirmação recusar rodar. A trava da própria confirmação (`chiocca/confirmacao_eua/reserva.py`) também entra no registro: ela só abre esses dados depois do registro, do carimbo e da data da análise (rascunho, seção 8).
- **O que isso custa:** se um experimento novo dos EUA precisar de outro tipo de leitura, ela vai para um arquivo novo, e o teste das barreiras muda junto. A fila, as fichas, a reserva do Brasil e a gravação dos resultados continuam livres.

**Os três citados pelo commit atual** (rascunho, anexo A; decisão de Roberto de 08/12/2026). Para cada arquivo, o diff desde o commit do resultado, definição por definição do nível de cima do arquivo, pela árvore sintática: tudo o que mudou só gera o relatório curto ou a nota posterior, e nada do que a confirmação chama mudou, nem o que essas definições usam dentro do arquivo. O teste `tests/test_confirmacao_eua_equivalencia.py` refaz esta tabela a partir do Git e confere que as funções chamadas pela confirmação dão a mesma saída nos dois commits, em dados sintéticos.

| Arquivo | Commit do resultado | Commit atual | Linhas | O que mudou (só texto de relatório) | O que a confirmação chama (igual nos dois commits) |
| --- | --- | --- | --- | --- | --- |
| `us_exp_005.py` | `e664e85` | `771813d` | +175 −1 | a docstring do módulo, `__doc__` (o uso da opção da nota posterior); `gera_documentos`, que passa a gravar o relatório curto; o bloco `__main__`, com a nota posterior; e, novos, `RELATORIOS`, `_lista`, `premissas_da_leitura`, `relatorio`, `NOTA_HISTORICO`, `COMANDO_DA_NOTA`, `nota_do_historico` e `le_nota` | `decis` e `dr_nos_decis` |
| `us_exp_006_v2.py` | `c8e40fe` | `3b52f57` | +121 −2 | uma linha do texto de `documento` (o nome da unidade na nota dos "outros"); `gera_documentos`, que passa a gravar o relatório curto; e, novos, `RELATORIOS`, `DR_REGISTRADA_DO_V1`, `ORDEM_DA_PARTE_A`, `premissas_da_leitura` e `relatorio` | `r2a`, `z2`, `RETIDOS`, `EBIT` e `IMPOSTO` |
| `us_exp_008.py` | `7ae0257` | `0dd7115` | +123 −1 | `gera_documentos`, que passa a gravar o relatório curto; e, novos, `RELATORIOS`, `_cel`, `premissas_da_leitura` e `relatorio` | `calcula_variantes`, `CANDIDATAS` e `TAGS` |

## 7. O ensaio, em detalhe

- **No CI:** só dados sintéticos, com um caso montado à mão para cada regra (a janela, o episódio, a fração, as fronteiras, a correção, Holm, a recusa da reserva), como o exemplo à mão do estudo registrado.
- **O ensaio, fora do CI:** o pipeline inteiro com os exercícios de 2018 a 2022 no lugar dos de 2025 a 2029, deslocando tudo 7 anos: a intermediária com 2018 a 2020 "depois de 30/04/2022", só com os trimestres até 2021q2 e os 8-K até 30/04/2022; a final com 2018 a 2022 "depois de 30/04/2024", com os trimestres até 2023q2 e os 8-K até 30/04/2024; as planejadas pela média de 2013 a 2017 vezes 5. Os dados de 2018 a 2022 já foram vistos no laboratório e no resultado registrado: os números do ensaio não são evidência e só conferem o código. As contagens de empresa-anos e as DR de cada exercício do ensaio têm de bater com as do resultado registrado e do US-EXP-005 nos mesmos exercícios; a diferença, se houver, é explicada antes do congelamento. Por desenho, as empresa-anos e as sem versão pública de cada exercício contam só as entregas dentro dos trimestres da análise e não se comparam com uma leitura posterior, que abre mais trimestres (decisão de Roberto de 08/12/2026; no ensaio, as diferenças contra o resultado registrado, que abriu todos os trimestres até 2025q4, ficaram explicadas assim, e a amostra avaliada não mudou).
- **Nenhum dado reservado é lido antes do registro e do carimbo:** o ensaio usa só os arquivos já baixados (os 68 trimestres até 2025q4, com o SHA-256 conferido contra o manifesto do estudo, o `submissions.zip` do cálculo único e a DFF do estudo), pela reserva da confirmação (`chiocca.confirmacao_eua.reserva`), que recusa ao ensaio qualquer exercício de 2025 em diante, qualquer 8-K posterior a 30/04/2026 e qualquer trimestre depois de 2025q4, como a reserva do laboratório.
- **As saídas do ensaio (decisão de Roberto de 08/12/2026):** só agregados. As saídas inteiras de cada análise ficam fora do Git; no Git, só o resumo da comparação e um relatório curto, em PT e EN, rotulado "ensaio do código, não é resultado" (`python -m chiocca.confirmacao_eua.ensaio`). A referência de cobertura da seção 5 do rascunho (a média de 2020 a 2024) é calculada antes do ensaio, com dados reais e os exercícios só até 2024, e fica versionada. O cálculo de cada análise lê essa referência por `calculo.le_referencia`, que saiu do ensaio para o cálculo (decisão de Roberto de 08/12/2026); o ensaio no commit a congelar cobre a mudança.
- **O que mudou no código depois do ensaio de 08/12/2026:** o ensaio no commit a congelar cobre também as descrições acrescentadas depois: a contagem da emenda parcial, os decis de ROA e de crescimento das vendas, as secundárias dentro deles e cada parte do v1 (rascunho, seção 1.3).
- **O jackknife por exercício:** o ensaio não o traz. As saídas guardadas não têm as contagens por exercício e decil, e ele não é rodado de novo por isso.
