#!/usr/bin/env bash
# Envio num comando só (regras de Roberto de 08/12/2026; decisão de Roberto de 21/12/2026). Todo envio passa por aqui.
#
# Nesta ordem, parando no primeiro erro sem enviar nada:
# 1. as conferências:
#    a. a mensagem termina com a linha da direção, sozinha, depois de uma linha em branco, sem Co-Authored-By, sem link
#       de sessão do claude.ai e sem "Generated with";
#    b. é um commit só por cima do ramo remoto (um commit por envio), sem reescrever nada já enviado; com PASTA, o
#       commit só muda arquivos dentro dela;
#    c. o que estiver pendente nas cópias de trabalho do dados-brutos e do chiocca-dados-privados ganha um commit local,
#       ainda sem envio, para que a trava e a verificação vejam o que vai ser enviado; no privado, cada arquivo novo ou
#       mudado de mais de 50 MB (52.428.800 bytes) vai pelo Git LFS;
#    d. numa cópia de trabalho temporária do commit: ruff check, black --check e mypy em 0, a suíte Python inteira com
#       EXIT 0 e nenhum FAILED e a trava do inventário (python -m chiocca.inventario_dados_brutos --conferir), tudo
#       gravado no arquivo da suíte, que fica (o caminho sai no fim);
#    e. a verificação de fim de sessão (python -m chiocca.mapa_dos_arquivos --fim-de-sessao --envio SHA), com as duas
#       cópias de dados: nada só no ambiente, fora o que este envio leva;
#    f. o ensaio de cada envio (git push --dry-run): cada remoto aceita sem force push;
# 2. o envio, sem force push, dos commits pendentes do dados-brutos e do chiocca-dados-privados;
# 3. o envio do commit.
# No fim, o SHA de cada envio.
#
# No gh-pages (publicação, decisão de Roberto de 09/12/2026), a suíte é a do commit de onde o site foi montado: a
# primeira linha da mensagem diz "site do commit <hash>", e esse commit já tem de estar num ramo remoto.
#
# Só os dados (a guarda da coleta, pedido de Roberto de 27/12/2026): com --so-dados, vai só o pendente do dados-brutos e
# do chiocca-dados-privados, com TÍTULO na primeira linha do commit de cada um. Nenhum commit do código vai junto, e a
# suíte não roda de novo: o código não pode ter mudança local, e o commit dele tem de ter o CI do GitHub verde em todos
# os jobs, que é a mesma suíte. O resto é igual (1c, 1e, 1f e 2).
#
# Uso: scripts/envia.sh SHA [RAMO [PASTA]]
#      scripts/envia.sh --so-dados "TÍTULO"
#   O ramo padrão é o ramo atual; o remoto é o origin do repositório da pasta atual.
#   As cópias de trabalho dos dados: CHIOCCA_DADOS_BRUTOS (padrão: a do branch dados-brutos neste clone, pelo git
#   worktree list) e CHIOCCA_PRIVADOS (padrão: ../chiocca-dados-privados); sem a cópia, nada a enviar dela.
#   O arquivo da suíte vai para CHIOCCA_SUITES (padrão: a pasta temporária do sistema).
set -euo pipefail

LINHA="Desenvolvido com um agente de IA sob a direção de Roberto Chiocca · Built with an AI agent under Roberto Chiocca's direction"
LFS_ACIMA=52428800
REPOSITORIO=robertochiocca/chiocca

recusa() {
    echo "RECUSADO: $1" >&2
    exit 1
}

empurra() {  # empurra PASTA REF RAMO: envia sem force push, com até 4 tentativas se a rede falhar
    local i saida
    for i in 1 2 3 4; do
        if saida=$(git -C "$1" push -u origin "$2:refs/heads/$3" 2>&1); then
            printf '%s\n' "$saida"
            return 0
        fi
        printf '%s\n' "$saida" >&2
        if printf '%s\n' "$saida" | grep -q "rejected\]"; then
            echo "FALHOU: o remoto de $(basename "$1") recusou o envio a $3; nada é reescrito (sem force push)" >&2
            exit 1
        fi
        sleep $((2 ** i))
    done
    echo "FALHOU: o envio de $(basename "$1") a $3 não passou depois de 4 tentativas" >&2
    exit 1
}

ensaia() {  # ensaia PASTA REF RAMO: o envio sem enviar (--dry-run), para recusar antes de enviar qualquer coisa
    git -C "$1" push --dry-run --no-verify -q origin "$2:refs/heads/$3" >/dev/null 2>&1 \
        || recusa "o remoto de $(basename "$1") não aceitaria o envio a $3 sem force push (ensaio)"
}

so_dados=""
if [ "${1:-}" = "--so-dados" ]; then
    [ $# -eq 2 ] && [ -n "$2" ] || recusa "uso: scripts/envia.sh --so-dados \"TÍTULO\""
    so_dados=$2
    set -- HEAD "(só os dados)"
fi
[ $# -ge 1 ] && [ $# -le 3 ] || recusa "uso: scripts/envia.sh SHA [RAMO [PASTA]]"
cd "$(git rev-parse --show-toplevel)"
raiz=$(pwd)
sha=$(git rev-parse --verify --quiet "$1^{commit}") || recusa "commit $1 não existe"
curto=$(git rev-parse --short=7 "$sha")
ramo=${2:-$(git rev-parse --abbrev-ref HEAD)}
pasta=${3:-}
[ "$ramo" != "HEAD" ] || recusa "sem ramo atual: diga o ramo"

confere_o_codigo_parado() {  # com --so-dados: nenhuma mudança local, e o CI do commit verde em todos os jobs
    local ci
    [ -z "$(git status --porcelain)" ] || recusa "há mudança local no código, e --so-dados não envia código"
    ci=$(gh api "repos/$REPOSITORIO/actions/workflows/ci.yml/runs?head_sha=$sha&per_page=1" \
        --jq '.workflow_runs[0].conclusion // "sem resultado"') || recusa "o GitHub não disse o CI de $curto"
    [ "$ci" = "success" ] || recusa "o CI de $curto não está verde ($ci)"
}

confere_o_commit() {
# 1a. A mensagem.
msg=$(git log -1 --format=%B "$sha" | sed -e :a -e '/^\n*$/{$d;N;ba' -e '}')
[ "$(printf '%s\n' "$msg" | tail -n 1)" = "$LINHA" ] || recusa "a mensagem não termina com a linha da direção"
[ "$(printf '%s\n' "$msg" | tail -n 2 | head -n 1)" = "" ] || recusa "falta a linha em branco antes da linha da direção"
if printf '%s\n' "$msg" | grep -qiE "co-authored-by|claude\.ai/code|generated with"; then
    recusa "linha proibida na mensagem (Co-Authored-By, link de sessão ou Generated with)"
fi

# 1b. Um commit só por cima do ramo remoto; com PASTA, nada fora dela muda.
git fetch -q origin "$ramo" || recusa "o ramo remoto $ramo não foi lido"
remoto=$(git rev-parse FETCH_HEAD)
pai=$(git rev-parse "$sha^" 2>/dev/null) || recusa "$curto não tem pai"
[ "$pai" = "$remoto" ] || recusa "$curto não é um commit só por cima de origin/$ramo ($remoto)"
if [ -n "$pasta" ]; then
    pasta=${pasta%/}/
    fora=$(git diff --name-only --no-renames "$pai" "$sha" | grep -vc "^$pasta" || true)
    [ "$fora" = "0" ] || recusa "$curto muda $fora arquivo(s) fora de $pasta"
fi

# A suíte: a do próprio commit; no gh-pages, a do commit de onde o site foi montado.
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
}

if [ -n "$so_dados" ]; then confere_o_codigo_parado; else confere_o_commit; fi

# 1c. O pendente das cópias de dados ganha um commit local, ainda sem envio.
dados_brutos=${CHIOCCA_DADOS_BRUTOS:-$(git worktree list --porcelain | awk '/^worktree /{w=substr($0,10)} $0=="branch refs/heads/dados-brutos"{print w}')}
privados=${CHIOCCA_PRIVADOS:-$(dirname "$raiz")/chiocca-dados-privados}
copias=()
for copia in "$dados_brutos" "$privados"; do
    if [ -n "$copia" ] && [ -e "$copia/.git" ]; then
        copias+=("$copia")
    fi
done
for copia in "${copias[@]}"; do
    nome=$(basename "$copia")
    [ -z "$(git -C "$copia" status --porcelain)" ] && continue
    if [ "$copia" = "$privados" ]; then
        grandes=()
        while IFS= read -r -d '' linha; do
            caminho=${linha:3}
            if [ -f "$copia/$caminho" ] && [ "$(stat -c %s "$copia/$caminho")" -gt "$LFS_ACIMA" ]; then
                filtro=$(git -C "$copia" check-attr filter -- "$caminho" | sed 's/.*: filter: //')
                [ "$filtro" = "lfs" ] || grandes+=("$caminho")
            fi
        done < <(git -C "$copia" status --porcelain -uall -z --no-renames)
        if [ ${#grandes[@]} -gt 0 ]; then
            git lfs version >/dev/null 2>&1 || recusa "há arquivo de mais de 50 MB no privado e o Git LFS não está instalado"
            git -C "$copia" lfs install --local >/dev/null || recusa "o Git LFS não foi ligado em $nome"
            for g in "${grandes[@]}"; do
                git -C "$copia" lfs track --filename "$g" >/dev/null || recusa "o Git LFS não passou a seguir $g"
            done
        fi
    fi
    git -C "$copia" add -A || recusa "o pendente de $nome não entrou no commit"
    if [ "$copia" = "$privados" ]; then
        for g in "${grandes[@]}"; do
            [ "$(git -C "$copia" check-attr filter -- "$g" | sed 's/.*: filter: //')" = "lfs" ] \
                || recusa "$g tem mais de 50 MB e não vai pelo Git LFS"
        done
    fi
    lista=$(git -C "$copia" diff --cached --name-status | sed 's/^/- /')
    git -C "$copia" commit -q -F - <<EOF || recusa "o commit do pendente de $nome não foi feito"
${so_dados:-Arquivos pendentes, enviados com o commit $curto do $ramo}

O que estava pendente na cópia de trabalho (scripts/envia.sh):

$lista

$LINHA
EOF
    echo "commit local do pendente de $nome: $(git -C "$copia" rev-parse HEAD)"
done

roda_a_suite() {
# 1d. A suíte, ruff, black, mypy e a trava, numa cópia de trabalho temporária do commit.
temporaria=$(mktemp -d)
trap 'git -C "$raiz" worktree remove --force "$temporaria/codigo" >/dev/null 2>&1 || true; rm -rf "$temporaria"' EXIT
git worktree add -q --detach "$temporaria/codigo" "$alvo" || recusa "a cópia de trabalho temporária não foi criada"
pasta_das_suites=${CHIOCCA_SUITES:-${TMPDIR:-/tmp}}
mkdir -p "$pasta_das_suites"
suite="$pasta_das_suites/suite_$alvo_curto.txt"
echo "suíte de $alvo_curto rodando (o arquivo: $suite)"
(cd "$temporaria/codigo" && {
    echo "commit $alvo"
    ruff check chiocca tests; echo "RUFF $?"
    black --check chiocca tests; echo "BLACK $?"
    mypy chiocca tests; echo "MYPY $?"
    python -m chiocca.inventario_dados_brutos --conferir; echo "TRAVA $?"
    python -m pytest -q -p no:cacheprovider; echo "EXIT $?"
} > "$suite" 2>&1) || true
[ "$(head -n 1 "$suite")" = "commit $alvo" ] || recusa "$suite não é a suíte de $alvo_curto (primeira linha)"
[ "$(tail -n 1 "$suite")" = "EXIT 0" ] || recusa "a suíte de $alvo_curto não terminou com EXIT 0 ($suite)"
[ "$(grep -c FAILED "$suite" || true)" = "0" ] || recusa "há FAILED na suíte de $alvo_curto ($suite)"
for ferramenta in RUFF BLACK MYPY TRAVA; do
    case $ferramenta in
        TRAVA) nome="a trava do inventário" ;;
        *) nome="o $(printf '%s' "$ferramenta" | tr '[:upper:]' '[:lower:]')" ;;
    esac
    saidas=$(grep -E "^$ferramenta -?[0-9]+\$" "$suite" || true)
    [ -n "$saidas" ] || recusa "falta a linha $ferramenta na suíte de $alvo_curto ($suite)"
    [ "$(printf '%s\n' "$saidas" | wc -l | tr -d ' ')" = "1" ] || recusa "a linha $ferramenta aparece mais de uma vez"
    [ "$saidas" = "$ferramenta 0" ] || recusa "$nome de $alvo_curto não terminou em 0 ($saidas; $suite)"
done
}

if [ -z "$so_dados" ]; then roda_a_suite; fi

# 1e. A verificação de fim de sessão, sem contar o que este envio leva.
repositorios=()
for copia in "${copias[@]}"; do
    repositorios+=(--repositorio "$copia")
done
python -m chiocca.mapa_dos_arquivos --fim-de-sessao --envio "$sha" "${repositorios[@]}" \
    || recusa "a verificação de fim de sessão achou algo só no ambiente"

# 1f. O ensaio de cada envio (--dry-run): o remoto aceita sem force push?
for copia in "${copias[@]}"; do
    if [ -n "$(git -C "$copia" rev-list HEAD --not --remotes)" ]; then
        ramo_da_copia=$(git -C "$copia" rev-parse --abbrev-ref HEAD)
        [ "$ramo_da_copia" != "HEAD" ] || recusa "$(basename "$copia") está sem ramo atual"
        ensaia "$copia" HEAD "$ramo_da_copia"
    fi
done
if [ -z "$so_dados" ]; then ensaia "$raiz" "$sha" "$ramo"; fi

# 2. O envio dos commits pendentes das cópias de dados, sem force push.
enviados=()
for copia in "${copias[@]}"; do
    nome=$(basename "$copia")
    if [ -z "$(git -C "$copia" rev-list HEAD --not --remotes)" ]; then
        enviados+=("$nome: nada pendente")
        continue
    fi
    ramo_da_copia=$(git -C "$copia" rev-parse --abbrev-ref HEAD)
    empurra "$copia" HEAD "$ramo_da_copia"
    enviados+=("$nome ($ramo_da_copia): $(git -C "$copia" rev-parse HEAD)")
done

# 3. O envio do commit.
if [ -z "$so_dados" ]; then
    empurra "$raiz" "$sha" "$ramo"
    enviados+=("$(basename "$raiz") ($ramo): $sha")
fi

echo "Enviado:"
for e in "${enviados[@]}"; do
    echo "  $e"
done
if [ -z "$so_dados" ]; then echo "Suíte: $suite"; fi
