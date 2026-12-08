# scripts/

**PT.** Todo envio de commit passa por [`envia.sh`](envia.sh): ele recusa o envio se a suíte Python inteira, rodada naquele commit, não terminar com `EXIT 0` ou tiver algum `FAILED`, se a mensagem não terminar com a linha da direção depois de uma linha em branco, se houver Co-Authored-By, link de sessão ou "Generated with", ou se houver mais de um commit por cima do ramo remoto (regra de Roberto de 08/12/2026).

**EN.** Every commit push goes through [`envia.sh`](envia.sh): it refuses to push if the full Python suite, run on that commit, does not end with `EXIT 0` or has any `FAILED`, if the message does not end with the direction line after a blank line, if there is a Co-Authored-By, a session link or "Generated with", or if there is more than one commit on top of the remote branch (Roberto's rule of 2026-12-08).

```bash
git worktree add --detach ../suite SHA
```

```bash
(cd ../suite && { echo "commit $(git rev-parse HEAD)"; python -m pytest -q; echo "EXIT $?"; } > ../suite_SHA.txt 2>&1)
```

```bash
scripts/envia.sh SHA ../suite_SHA.txt
```

O ramo padrão é o atual; um terceiro argumento escolhe outro. The default branch is the current one; a third argument picks another.
