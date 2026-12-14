# scripts/

**PT.** Todo envio de commit passa por [`envia.sh`](envia.sh): ele recusa o envio se a suíte Python inteira, rodada naquele commit, não terminar com `EXIT 0` ou tiver algum `FAILED`, se faltar no arquivo da suíte, ou não terminar em 0, a saída de `ruff check chiocca tests`, `black --check chiocca tests` ou `mypy chiocca tests`, rodados no mesmo commit, cada um com a linha do código de saída (`RUFF 0`, `BLACK 0` e `MYPY 0`, como o CI confere; decisão de Roberto de 14/12/2026), se a mensagem não terminar com a linha da direção depois de uma linha em branco, se houver Co-Authored-By, link de sessão ou "Generated with", ou se houver mais de um commit por cima do ramo remoto (regra de Roberto de 08/12/2026).

**EN.** Every commit push goes through [`envia.sh`](envia.sh): it refuses to push if the full Python suite, run on that commit, does not end with `EXIT 0` or has any `FAILED`, if the suite file lacks, or does not end in 0, the output of `ruff check chiocca tests`, `black --check chiocca tests` or `mypy chiocca tests`, run on the same commit, each with the line of its exit code (`RUFF 0`, `BLACK 0` and `MYPY 0`, as CI checks; Roberto's decision of 2026-12-14), if the message does not end with the direction line after a blank line, if there is a Co-Authored-By, a session link or "Generated with", or if there is more than one commit on top of the remote branch (Roberto's rule of 2026-12-08).

```bash
git worktree add --detach ../suite SHA
```

```bash
(cd ../suite && {
  echo "commit $(git rev-parse HEAD)"
  ruff check chiocca tests; echo "RUFF $?"
  black --check chiocca tests; echo "BLACK $?"
  mypy chiocca tests; echo "MYPY $?"
  python -m pytest -q; echo "EXIT $?"
} > ../suite_SHA.txt 2>&1)
```

```bash
scripts/envia.sh SHA ../suite_SHA.txt
```

O ramo padrão é o atual; um terceiro argumento escolhe outro. The default branch is the current one; a third argument picks another.

**PT.** No gh-pages, a suíte é a do commit de onde o site foi montado, que a primeira linha da mensagem nomeia ("site do commit <hash>") e que já tem de estar num ramo remoto; um quarto argumento, a pasta, recusa qualquer mudança fora dela (decisão de Roberto de 09/12/2026).

**EN.** On gh-pages, the suite is that of the commit the site was built from, which the first line of the message names ("site do commit <hash>") and which must already be on a remote branch; a fourth argument, the folder, refuses any change outside it (Roberto's decision of 2026-12-09).

```bash
scripts/envia.sh SHA_DO_GH_PAGES ../suite_SHA_DO_SITE.txt gh-pages previa-mapa/
```
