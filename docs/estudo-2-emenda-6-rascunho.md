# Emenda 6 ao pré-registro do estudo 2 (rascunho)

**Situação: rascunho, não registrado.** Escrito em 22/12/2026 a pedido de Roberto (item 6 da resposta ao relatório de 21/12/2026, à noite), por causa do achado [BR-19](auditoria/registro-de-achados.md). Nada mudou: nem o [pré-registro do estudo 2](pre-registro-estudo-2.md), nem o branch `estudo-2-dados`, nem o manifesto do estudo, nem os registros de código congelado, nem as listas lacradas, nem os carimbos. A emenda só vale se Roberto a aprovar; registrada, ela entra na seção 13 do pré-registro, como as outras. O número 6 é o próximo livre (a emenda 4 foi reservada e não usada).

## O problema

O cadastro de companhias abertas da CVM que a emenda 2 mandou arquivar no `estudo-2-dados` (`brutos/cad_cia_aberta.csv`, baixado em 20/11/2026, SHA-256 `bfa32041402a430b8cc1e5237d377554035369f511d0c9c2169a0182b4105d8c`) tem colunas de pessoa física: o responsável pela companhia perante a CVM (em geral, o diretor de relações com investidores), com endereço, telefone e e-mail, e o auditor, que pode ser pessoa física. A [varredura dos nomes](auditoria/varredura-de-nomes.md) conta onde e quanto, sem nenhum nome. O branch é público, e quem clona o repositório inteiro leva o arquivo.

São os mesmos bytes da cópia do cadastro de 23/11/2026 que o estudo 1 lê. Pela opção A do BR-19, aplicada em 22/12/2026, esse arquivo já tem:

- a cópia no `chiocca-dados-privados` (`cvm/dados-abertos/cadastro/2026-11-23/cad_cia_aberta.csv`), com o SHA-256 conferido;
- a versão sem nomes no `dados-brutos` (`cvm/sem-nomes/cadastro/2026-12-22/cad_cia_aberta.csv`, SHA-256 `3e04eabf16b9cc117b22df748d5a65536869e6863c2a96a72dd9097cc3b13c03`), gerada por `chiocca/sem_nomes.py` (SHA-256 `566d49ea09f309501eeb6c068a9d275dc46331db91b384433c1cc87bb214a1a0`), com a cadeia no [inventário dos dados brutos](auditoria/inventario-dados-brutos.md).

## O que o código congelado lê do cadastro

O código dos dois registros de congelamento do estudo 2 (`docs/estudo_2_codigo_congelado.json` e `docs/motor_v2_codigo_congelado.json`) lê o cadastro inteiro (`chiocca/cvm.py`, `Fontes._cadastro`), mas só usa três colunas, todas da companhia:

- `CD_CVM`, o código da companhia na CVM (`chiocca/cvm.py`);
- `SIT`, a situação do registro (`chiocca/montar_base.py`, `situacao_cadastro`);
- `SETOR_ATIV`, o setor, quando o FCA não o traz (`chiocca/grupos.py`, `setor`).

Além disso, o script da lista (`chiocca/v2/estudo2/lista.py`, função `entradas`, que a lista do v2 também usa) põe o SHA-256 do arquivo inteiro do cadastro no cabeçalho da lista (`# entrada: cad_cia_aberta.csv <SHA-256>`). Nenhuma coluna de pessoa, de contato ou de endereço aparece no código congelado. O teste `tests/test_estudo2_cadastro_sem_pessoa.py` mostra isso de três jeitos: procura no código dos dois registros cada nome de coluna do cabeçalho do cadastro; roda a situação e o setor sobre um cadastro sintético, sobre a versão sem nomes dele e sobre um cadastro só com as três colunas, e os três resultados são iguais; e confere que o SHA-256 do cadastro vai para o cabeçalho da lista.

## Texto proposto

1. **De onde o cadastro é lido.** Em toda leitura do estudo 2 depois do registro desta emenda (a avaliação principal, a secundária e o braço do v2 da emenda 5), o `brutos/cad_cia_aberta.csv` é lido da cópia guardada no `chiocca-dados-privados`, conferida pelo mesmo SHA-256 do manifesto do estudo (`bfa32041…`). O código congelado não muda: o arquivo vai para a mesma pasta de entrada, com o mesmo nome.
2. **A versão sem nomes no público.** A versão sem nomes do cadastro, pela regra da opção A (as colunas de pessoa, de contato e de texto livre esvaziadas, inclusive as linhas indeterminadas e os logradouros, no mesmo formato), é a que já está no `dados-brutos` (SHA-256 `3e04eabf…`). No mesmo commit do item 3, os mesmos bytes entram no `estudo-2-dados` em `sem-nomes/cad_cia_aberta.csv`, com um `sem-nomes/cadeia.csv` que traz o SHA-256 do original, do script e da versão sem nomes. O `estudo_2_manifesto.csv` não muda: ele continua citando o SHA-256 do original, que fica no privado.
3. **O original sai da vista.** Depois de conferido o SHA-256 da cópia no privado, o `brutos/cad_cia_aberta.csv` sai da vista do `estudo-2-dados` num commit novo, sem reescrever o histórico e sem force push. O histórico do branch, as tags e os clones antigos continuam com ele (BR-19).
4. **O recálculo na avaliação secundária.** O recálculo com a versão sem nomes tem de dar o mesmo SHA-256 da lista lacrada; se não der, vale a cópia privada, e o recálculo da seção 8 é feito com ela, byte a byte.
5. **Os zips da DFP e do FCA de 2024 e 2025 ficam como estão** no `estudo-2-dados` até a avaliação principal, porque não podem ser abertos antes dela (seção 9 e lacre do Brasil). O que fazer com eles depois, inclusive com as colunas de pessoa do FCA que a varredura contou, fica para outra emenda, depois da avaliação principal.
6. **O que não muda.** Tudo o mais do pré-registro e das emendas 1 a 5: a lista lacrada, o SHA-256 dela, o código congelado, o manifesto, as datas, os desfechos, as métricas e os carimbos.

## Ponto para Roberto decidir antes de registrar

Pelo código congelado, o item 4 nunca passa: o cabeçalho da lista traz o SHA-256 do cadastro, e o da versão sem nomes é outro (`3e04eabf…` em vez de `bfa32041…`). Mesmo com todas as linhas da lista iguais, o arquivo muda nessa linha, e o SHA-256 do arquivo inteiro também. Com o item 4 como está, vale sempre a cópia privada, e a versão sem nomes não serve para o recálculo público. Há duas saídas, sem mudar o código congelado:

- **(a) Manter o item 4 como está.** A prova continua sendo o recálculo com a cópia privada, byte a byte, como no pré-registro; quem não tem o privado não consegue refazer a lista.
- **(b) Uma conferência pública a mais.** O recálculo com a versão sem nomes tem de dar o mesmo SHA-256 da lista lacrada depois de trocar, no cabeçalho, só a linha `# entrada: cad_cia_aberta.csv`, pelo SHA-256 do original. Isso mostra que todas as outras linhas são iguais, e qualquer pessoa pode refazer. Se não der, vale a cópia privada, como no item 4.

A recomendação do agente é a (b), com a (a) mantida como prova principal.
