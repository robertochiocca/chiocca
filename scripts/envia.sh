#!/usr/bin/env bash
# Envio de um commit (regras de Roberto de 08/12/2026). Todo envio passa por aqui.
#
# Só envia o commit se:
# 1. a suíte Python inteira rodou nele: o arquivo da suíte começa com "commit <hash completo>", a última linha é
#    "EXIT 0" e não há nenhum FAILED; e, no mesmo arquivo, rodados no mesmo commit, ruff check chiocca tests,
#    black --check chiocca tests e mypy chiocca tests, cada um com a linha do código de saída ("RUFF 0", "BLACK 0" e
#    "MYPY 0"), uma vez só e em 0, como o CI confere (decisão de Roberto de 14/12/2026);
# 2. a mensagem termina com a linha da direção, sozinha, depois de uma linha em branco, sem Co-Authored-By, sem link
#    de sessão do claude.ai e sem "Generated with";
# 3. é um commit só por cima do ramo remoto (um commit por envio), sem reescrever nada já enviado;
# 4. com PASTA, o commit só muda arquivos dentro dela.
#
# No gh-pages (publicação, decisão de Roberto de 09/12/2026), a suíte é a do commit de onde o site foi montado: a
# primeira linha da mensagem diz "site do commit <hash>", e esse commit já tem de estar num ramo remoto.
#
# Uso: scripts/envia.sh SHA ARQUIVO_DA_SUITE [RAMO [PASTA]]
#   O ramo padrão é o ramo atual; o remoto é o origin do repositório da pasta atual.
#   Para gerar o arquivo da suíte, veja scripts/README.md.
set -euo pipefail

LINHA="Desenvolvido com um agente de IA sob a direção de Roberto Chiocca · Built with an AI agent under Roberto Chiocca's direction"

recusa() {
    echo "RECUSADO: $1" >&2
    exit 1
}

[ $# -ge 2 ] && [ $# -le 4 ] || recusa "uso: scripts/envia.sh SHA ARQUIVO_DA_SUITE [RAMO [PASTA]]"
cd "$(git rev-parse --show-toplevel)"
sha=$(git rev-parse --verify --quiet "$1^{commit}") || recusa "commit $1 não existe"
curto=$(git rev-parse --short=7 "$sha")
suite=$2
ramo=${3:-$(git rev-parse --abbrev-ref HEAD)}
pasta=${4:-}
[ "$ramo" != "HEAD" ] || recusa "sem ramo atual: diga o ramo"

# 1. A suíte: a do próprio commit; no gh-pages, a do commit de onde o site foi montado.
alvo=$sha
if [ "$ramo" = "gh-pages" ]; then
    ref=$(git log -1 --format=%s "$sha" | sed -nE 's/.*site do commit ([0-9a-f]{7,40}).*/\1/p')
    [ -n "$ref" ] || recusa "a primeira linha da publicação não diz \"site do commit <hash>\""
    alvo=$(git rev-parse --verify --quiet "$ref^{commit}") || recusa "o commit do site $ref não existe aqui"
    git fetch -q origin || recusa "o remoto não foi lido"
    n=$(git branch -r --contains "$alvo" | grep -vc "origin/gh-pages" || true)
    [ "$n" != "0" ] || recusa "o commit do site $ref não está em nenhum ramo remoto"
fi
alvo_curto=$(git rev-parse --short=7 "$alvo")
[ -f "$suite" ] || recusa "a suíte não rodou em $alvo_curto ($suite não existe)"
[ "$(head -n 1 "$suite")" = "commit $alvo" ] || recusa "$suite não é a suíte de $alvo_curto (primeira linha)"
[ "$(tail -n 1 "$suite")" = "EXIT 0" ] || recusa "a suíte de $alvo_curto não terminou com EXIT 0"
[ "$(grep -c FAILED "$suite" || true)" = "0" ] || recusa "há FAILED na suíte de $alvo_curto"
for ferramenta in RUFF BLACK MYPY; do
    nome=$(printf '%s' "$ferramenta" | tr '[:upper:]' '[:lower:]')
    saidas=$(grep -E "^$ferramenta -?[0-9]+\$" "$suite" || true)
    [ -n "$saidas" ] || recusa "falta a saída do $nome na suíte de $alvo_curto"
    [ "$(printf '%s\n' "$saidas" | wc -l | tr -d ' ')" = "1" ] || recusa "a saída do $nome aparece mais de uma vez"
    [ "$saidas" = "$ferramenta 0" ] || recusa "o $nome de $alvo_curto não terminou em 0 ($saidas)"
done

# 2. A mensagem.
msg=$(git log -1 --format=%B "$sha" | sed -e :a -e '/^\n*$/{$d;N;ba' -e '}')
[ "$(printf '%s\n' "$msg" | tail -n 1)" = "$LINHA" ] || recusa "a mensagem não termina com a linha da direção"
[ "$(printf '%s\n' "$msg" | tail -n 2 | head -n 1)" = "" ] || recusa "falta a linha em branco antes da linha da direção"
if printf '%s\n' "$msg" | grep -qiE "co-authored-by|claude\.ai/code|generated with"; then
    recusa "linha proibida na mensagem (Co-Authored-By, link de sessão ou Generated with)"
fi

# 3. Um commit só por cima do ramo remoto.
git fetch -q origin "$ramo" || recusa "o ramo remoto $ramo não foi lido"
remoto=$(git rev-parse FETCH_HEAD)
pai=$(git rev-parse "$sha^" 2>/dev/null) || recusa "$curto não tem pai"
[ "$pai" = "$remoto" ] || recusa "$curto não é um commit só por cima de origin/$ramo ($remoto)"

# 4. Com PASTA, nada fora dela muda.
if [ -n "$pasta" ]; then
    pasta=${pasta%/}/
    fora=$(git diff --name-only --no-renames "$pai" "$sha" | grep -vc "^$pasta" || true)
    [ "$fora" = "0" ] || recusa "$curto muda $fora arquivo(s) fora de $pasta"
fi

for i in 1 2 3 4; do
    if git push -u origin "$sha:refs/heads/$ramo"; then
        exit 0
    fi
    sleep $((2 ** i))
done
echo "FALHOU: o envio não passou depois de 4 tentativas" >&2
exit 1
