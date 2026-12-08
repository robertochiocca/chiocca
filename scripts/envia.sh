#!/usr/bin/env bash
# Envio de um commit (regras de Roberto de 08/12/2026). Todo envio passa por aqui.
#
# Só envia o commit se:
# 1. a suíte Python inteira rodou nele: o arquivo da suíte começa com "commit <hash completo>", a última linha é
#    "EXIT 0" e não há nenhum FAILED;
# 2. a mensagem termina com a linha da direção, sozinha, depois de uma linha em branco, sem Co-Authored-By, sem link
#    de sessão do claude.ai e sem "Generated with";
# 3. é um commit só por cima do ramo remoto (um commit por envio), sem reescrever nada já enviado.
#
# Uso: scripts/envia.sh SHA ARQUIVO_DA_SUITE [RAMO]
#   O ramo padrão é o ramo atual; o remoto é o origin do repositório da pasta atual.
#   Para gerar o arquivo da suíte, veja scripts/README.md.
set -euo pipefail

LINHA="Desenvolvido com um agente de IA sob a direção de Roberto Chiocca · Built with an AI agent under Roberto Chiocca's direction"

recusa() {
    echo "RECUSADO: $1" >&2
    exit 1
}

[ $# -ge 2 ] && [ $# -le 3 ] || recusa "uso: scripts/envia.sh SHA ARQUIVO_DA_SUITE [RAMO]"
cd "$(git rev-parse --show-toplevel)"
sha=$(git rev-parse --verify --quiet "$1^{commit}") || recusa "commit $1 não existe"
curto=$(git rev-parse --short=7 "$sha")
suite=$2
ramo=${3:-$(git rev-parse --abbrev-ref HEAD)}
[ "$ramo" != "HEAD" ] || recusa "sem ramo atual: diga o ramo"

# 1. A suíte.
[ -f "$suite" ] || recusa "a suíte não rodou em $curto ($suite não existe)"
[ "$(head -n 1 "$suite")" = "commit $sha" ] || recusa "$suite não é a suíte de $curto (primeira linha)"
[ "$(tail -n 1 "$suite")" = "EXIT 0" ] || recusa "a suíte de $curto não terminou com EXIT 0"
[ "$(grep -c FAILED "$suite" || true)" = "0" ] || recusa "há FAILED na suíte de $curto"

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

for i in 1 2 3 4; do
    if git push -u origin "$sha:refs/heads/$ramo"; then
        exit 0
    fi
    sleep $((2 ** i))
done
echo "FALHOU: o envio não passou depois de 4 tentativas" >&2
exit 1
