# Lista de verificação do congelamento da confirmação dos EUA

> **Lista de verificação, não registrada: nada aqui foi feito.** Escrita por Claude em 08/12/2026, a pedido de Roberto (08/12/2026, item 4). Nenhum registro de SHA-256 foi gerado e nenhum arquivo foi carimbado. O rascunho do pré-registro ([`pre-registro-confirmacao-eua-rascunho.md`](pre-registro-confirmacao-eua-rascunho.md)) e o código da confirmação (`chiocca/confirmacao_eua/`) só são congelados e carimbados com a aprovação de Roberto, até 31/03/2027 (rascunho, seção 8). Os pontos que eram propostas foram decididos por Roberto em 08/12/2026 e estão marcados no texto. A versão em inglês está em [`docs/en/us-confirmation-freeze-checklist.md`](en/us-confirmation-freeze-checklist.md).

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
| `entradas_versionadas` | os arquivos versionados que o cálculo lê ou que a seção 4 do texto cita: a referência de cobertura de 2020 a 2024 (`docs/confirmacao_eua_referencia_cobertura.json`), dada a cada análise; o manifesto do estudo (`data/eua_manifesto.csv`), que dá o SHA-256 dos trimestres até 2025q4 que a reserva confere antes de cada leitura (decisão de Roberto de 08/12/2026). Entram também três arquivos que o cálculo usa (decisão de Roberto de 08/12/2026). O resultado registrado do estudo dos EUA (`docs/eua_resultado.json`) entra porque o cálculo lê dele as empresa-anos planejadas da fração de informação. A simulação sequencial (`docs/laboratorio/resultados/PODER-SEQUENCIAL-v1.json`) entra porque o cálculo lê dela a fração esperada da intermediária. A calibração (`docs/laboratorio/resultados/PODER-CALIBRACAO-v1.json`) entra porque os fatores de escala escritos no código (1,08 e 1,06) saíram dela. |
| `registros_anteriores` | o SHA-256 de `docs/estudo_2_codigo_congelado.json`, `docs/motor_v2_codigo_congelado.json` e `docs/eua_codigo_congelado.json`, só para conferência; eles não mudam |

Ficam fora do registro:

- **os testes**, como no estudo dos EUA: o teste do congelamento tem de passar, mas nenhum teste é registrado;
- **o ensaio** (`chiocca/confirmacao_eua/ensaio.py`), que não entra no cálculo: o comando do cálculo lê a referência de cobertura por `calculo.le_referencia`, que saiu do ensaio para o cálculo (decisão de Roberto de 08/12/2026), e o fecho medido do comando não traz o ensaio;
- **oito arquivos do laboratório que o cálculo só importa**, como a fila, as fichas e a reserva do Brasil (a lista está na seção 4.1 do rascunho; decisão de Roberto de 31/12/2026). Fora eles, quem decide é o fecho medido: nenhum outro arquivo é tirado à mão;
- **o registro de desvios** (`docs/confirmacao-eua/desvios.json`), criado vazio no congelamento, que cresce depois;
- **o manifesto da confirmação** (`data/confirmacao_eua_manifesto.csv`) e a DFF de cada análise, criados só pelos downloads datados, a partir de 03/05/2027.

## 2. Como o registro é gerado

- **O módulo:** `chiocca/confirmacao_eua/registro.py`, como `chiocca/eua/registro.py`, já existe e é testado só em pastas temporárias (`tests/test_confirmacao_eua_registro.py`). A função `calcular()` devolve o registro, `python -m chiocca.confirmacao_eua.registro --commit <hash> --data <AAAA-MM-DD>` só o mostra, e `--gravar` grava o JSON. A gravação só aceita um commit de registro que já traga o texto registrado (`docs/pre-registro-confirmacao-eua.md`), e nunca sobrescreve um registro: hoje, ela é recusada. O módulo não foi executado para gravar o registro de verdade (decisão de Roberto de 08/12/2026); o teste do congelamento só entra no congelamento.
- **O fecho dos imports:** um processo novo importa o comando do cálculo (`chiocca.confirmacao_eua.comando`) e lista os módulos `chiocca.*` carregados, como `chiocca.eua.registro.fecho`. Do laboratório, ficam só os dez da lista `registro.DO_LABORATORIO`. Um teste com dados inventados mede quais deles rodam (`tests/test_confirmacao_eua_inteira.py`).
- **Onde e como roda:** no Python 3.13, numa cópia limpa do commit a congelar (`git status` vazio), com as dependências do lock.
- **Antes de gravar:** cada arquivo do fecho que também está num registro anterior tem de ter o mesmo SHA-256 dele. Os arquivos do laboratório da tabela da seção 4 do texto têm de ter o SHA-256 da tabela. Se algum diferir, nada é gravado, e eu relato.
- **A conferência no cálculo:** antes de ler qualquer dado reservado, de baixar e de escrever nas pastas da confirmação, a reserva, os downloads e o relatório conferem o registro inteiro (cada SHA-256, o lock, o 5 do `saida.py` e o Python 3.13), como `chiocca.eua.estudo.confere_congelamento`, e o carimbo (`registro.confere_congelamento`), e não só que eles existem. Qualquer diferença recusa, sem abrir nenhum arquivo de dados.
- **O comando do cálculo:** `python -m chiocca.confirmacao_eua.comando <análise>` (`chiocca/confirmacao_eua/comando.py`, decisão de Roberto de 08/12/2026), uma análise por vez, pelo nome da tabela da seção 8 do rascunho (as leituras anuais de 2025 a 2029, a intermediária e a final); o ensaio é recusado e tem o comando próprio. Antes de criar o cliente da SEC e de qualquer pedido, ele confere o registro, o carimbo e a data da tabela (`reserva.autoriza`), que o JSON da análise ainda não existe (nunca é sobrescrito), que o registro de desvios existe e, na final, que o JSON da intermediária existe. Só então baixa os arquivos do dia, calcula pela reserva (na intermediária e na final, com as planejadas; na final, com a fronteira e a parada guardadas no JSON da intermediária) e grava o JSON e os relatórios em PT e EN. A barreira do pacote abre uma exceção só para ele (decisão de Roberto de 08/12/2026): além de `baixar.py`, só o comando nomeia `baixa`, `busca` e `Cliente`, e só pelos módulos `baixar` e `sec`, sem importar nenhum módulo de rede nem abrir dados. É testado só com dados sintéticos, um cliente falso e um cálculo falso (`tests/test_confirmacao_eua_comando.py`), e nunca rodou de verdade.

## 3. O teste do congelamento

`tests/test_confirmacao_eua_congelado.py`, como `tests/test_eua_congelado.py`, entra no mesmo commit que grava o registro e confere:

1. **o registro:** o registro recalculado é igual ao gravado, campo por campo, e o conjunto de arquivos do código não mudou. Qualquer mudança faz o teste falhar;
2. **as datas:** o congelamento é até 31/03/2027 e antes de 03/05/2027, a primeira data de `analises.ANALISES`, e o commit de registro aparece no texto registrado;
3. **o escopo:** os módulos da confirmação e as funções congeladas do estudo estão no código; do laboratório, só os dez arquivos da seção 4.1 do rascunho; e nenhum teste;
4. **os registros anteriores:** os arquivos em comum com eles têm o mesmo SHA-256;
5. **a tabela da seção 4:** os SHA-256 da tabela do texto registrado são os do registro;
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
| depois do congelamento | Nenhum arquivo do registro muda, e trabalho novo do laboratório vai para arquivos novos (rascunho, seção 4.1). Nenhum dado reservado é lido antes de 03/05/2027. Sem o registro e o carimbo, a reserva recusa a leitura dos dados reservados em qualquer data. |
