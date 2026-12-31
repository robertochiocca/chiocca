# scripts/

**PT.** Todo envio de commit passa por [`envia.sh`](envia.sh), num comando só (decisão de Roberto de 21/12/2026). Ele faz, nesta ordem, e para no primeiro erro sem enviar nada:

1. as conferências: a mensagem termina com a linha da direção depois de uma linha em branco, sem Co-Authored-By, sem link de sessão e sem "Generated with" (regra de Roberto de 08/12/2026); um commit só por cima do ramo remoto; o pendente das cópias de trabalho do `dados-brutos` e do `chiocca-dados-privados` ganha um commit local, ainda sem envio, para que a trava e a verificação vejam o que vai ser enviado (no privado, cada arquivo novo ou mudado de mais de 50 MB vai pelo Git LFS); numa cópia de trabalho temporária do commit, `ruff check chiocca tests`, `black --check chiocca tests` e `mypy chiocca tests` em 0 (decisão de Roberto de 14/12/2026), a trava do inventário (`python -m chiocca.inventario_dados_brutos --conferir`) em 0 e a suíte Python inteira (`python -m pytest`) com `EXIT 0` e nenhum `FAILED`, tudo num arquivo da suíte que fica; a verificação de fim de sessão (`python -m chiocca.mapa_dos_arquivos --fim-de-sessao --envio SHA`), sem contar o que o próprio envio leva; e o ensaio de cada envio (`git push --dry-run`);
2. o envio, sem force push, dos commits pendentes do `dados-brutos` e do `chiocca-dados-privados`;
3. o envio do commit.

No fim, ele mostra o SHA de cada envio e o caminho do arquivo da suíte. O `contas.parquet` já enviado ao privado fica como está.

**EN.** Every commit push goes through [`envia.sh`](envia.sh), in a single command (Roberto's decision of 2026-12-21). In this order, it does the following and stops at the first error without pushing anything:

1. the checks: the message ends with the direction line after a blank line, with no Co-Authored-By, no session link and no "Generated with" (Roberto's rule of 2026-12-08); a single commit on top of the remote branch; whatever is pending in the working copies of `dados-brutos` and `chiocca-dados-privados` gets a local commit, not yet pushed, so that the lock and the check see what will be pushed (in the private repository, each new or changed file over 50 MB goes through Git LFS); in a temporary working copy of the commit, `ruff check chiocca tests`, `black --check chiocca tests` and `mypy chiocca tests` at 0 (Roberto's decision of 2026-12-14), the inventory lock (`python -m chiocca.inventario_dados_brutos --conferir`) at 0 and the full Python suite (`python -m pytest`) with `EXIT 0` and no `FAILED`, all in a suite file that is kept; the end-of-session check (`python -m chiocca.mapa_dos_arquivos --fim-de-sessao --envio SHA`), not counting what the push itself carries; and a rehearsal of each push (`git push --dry-run`);
2. the push, with no force push, of the pending commits of `dados-brutos` and `chiocca-dados-privados`;
3. the push of the commit.

At the end, it shows the SHA of each push and the path of the suite file. The `contas.parquet` already pushed to the private repository stays as it is.

```bash
scripts/envia.sh SHA
```

O ramo padrão é o atual; um segundo argumento escolhe outro. As cópias de trabalho dos dados vêm de `CHIOCCA_DADOS_BRUTOS` (padrão: a do branch `dados-brutos` neste clone) e `CHIOCCA_PRIVADOS` (padrão: `../chiocca-dados-privados`); o arquivo da suíte vai para `CHIOCCA_SUITES` (padrão: a pasta temporária). The default branch is the current one; a second argument picks another. The data working copies come from `CHIOCCA_DADOS_BRUTOS` (default: the one for the `dados-brutos` branch in this clone) and `CHIOCCA_PRIVADOS` (default: `../chiocca-dados-privados`); the suite file goes to `CHIOCCA_SUITES` (default: the temporary folder).

**PT.** Com `--so-dados` e um título, vai só o pendente do `dados-brutos` e do `chiocca-dados-privados`, sem nenhum commit do código. A suíte não roda de novo: o código não pode ter mudança local, e o commit dele tem de ter o CI do GitHub verde em todos os jobs, que é a mesma suíte. É o que usa o [`guarda_a_coleta.sh`](guarda_a_coleta.sh), o comando da sessão agendada a cada duas semanas (pedido de Roberto de 27/12/2026): ele guarda os arquivos da CVM que mudaram, sem abrir nenhum, envia só isso e diz na última linha se deu certo.

**EN.** With `--so-dados` and a title, only what is pending in `dados-brutos` and `chiocca-dados-privados` goes, with no commit of the code. The suite does not run again: the code can have no local change, and its commit must have a green GitHub CI in every job, which is the same suite. This is what [`guarda_a_coleta.sh`](guarda_a_coleta.sh) uses, the command of the session scheduled every two weeks (Roberto's request of 2026-12-27): it stores the CVM files that changed, opening none, sends only that and says on the last line whether it worked.

```bash
bash scripts/guarda_a_coleta.sh
```

**PT.** No gh-pages, a suíte é a do commit de onde o site foi montado, que a primeira linha da mensagem nomeia ("site do commit <hash>") e que já tem de estar num ramo remoto; um terceiro argumento, a pasta, recusa qualquer mudança fora dela (decisão de Roberto de 09/12/2026).

**EN.** On gh-pages, the suite is that of the commit the site was built from, which the first line of the message names ("site do commit <hash>") and which must already be on a remote branch; a third argument, the folder, refuses any change outside it (Roberto's decision of 2026-12-09).

```bash
scripts/envia.sh SHA_DO_GH_PAGES gh-pages previa-mapa/
```
