#!/usr/bin/env bash
# A guarda da coleta do Brasil num comando só, para a sessão agendada a cada duas semanas (pedido de Roberto de
# 27/12/2026). Só guarda: não muda código, não abre nenhum arquivo baixado, não calcula nada e não escreve ficha.
#
# 1. põe as cópias de trabalho do dados-brutos e do chiocca-dados-privados no último commit do remoto de cada uma;
# 2. guarda o que mudou, pela regra da coleta (python -m chiocca.coleta_semanal guardar);
# 3. envia o que foi guardado, e só isso (scripts/envia.sh --so-dados), mesmo que um download falhe no meio.
#
# A última linha diz "COLETA OK: ..." (saída 0) ou "COLETA FALHOU: ..." (saída 1). Também falha se o GitHub não olha os
# arquivos da CVM há mais de 8 dias: ele olha toda segunda-feira.
#
# Com --corte, em vez do passo 2, guarda a DFP e o ITR do último exercício encerrado, mesmo que não tenham mudado
# (python -m chiocca.dois_bracos.guarda corte): a guarda do dia 30/04, para os dois braços do Brasil (pedido de Roberto
# de 28/12/2026). Ela não espera o aviso do GitHub.
#
# Com --confere, não guarda, não baixa e não envia nada: só diz se os dois repositórios estão na sessão e respondem
# ("REPOSITÓRIOS OK: ...", saída 0, ou "FALTA REPOSITÓRIO: ...", saída 1). É a conferência de 7 de abril, para dar tempo
# de ligar o que faltar antes do dia 30 (pedido de Roberto de 31/12/2026).
#
# Uso, na pasta do chiocca, com o chiocca-dados-privados na pasta vizinha:
#   bash scripts/guarda_a_coleta.sh [--corte | --confere]
set -uo pipefail

DIAS_SEM_OLHAR=8

falhou() {
    echo "COLETA FALHOU: $1"
    exit 1
}

pendente() {  # pendente PASTA RAMO: há arquivo sem commit ou commit que o remoto não tem
    [ -n "$(git -C "$1" status --porcelain)" ] \
        || { [ "$(git -C "$1" rev-parse --abbrev-ref HEAD)" = "$2" ] \
            && [ "$(git -C "$1" rev-list --count "HEAD" --not --remotes=origin)" != "0" ]; }
}

novos() {  # quantos arquivos do privado ainda não estão no remoto, sem contar os manifestos
    { git -C "$privados" status --porcelain -uall | cut -c4-
      git -C "$privados" log --name-only --format= HEAD --not --remotes=origin; } | sort -u | sed '/^$/d' \
        | grep -vc "manifesto.csv$" || true
}

busca() {  # busca PASTA RAMO...: o último commit de cada ramo do remoto, também num clone de um ramo só
    local pasta=$1 r refs=()
    shift
    for r in "$@"; do refs+=("+refs/heads/$r:refs/remotes/origin/$r"); done
    git -C "$pasta" fetch -q origin "${refs[@]}" || falhou "o remoto de $(basename "$pasta") não respondeu; nada foi baixado"
}

atualiza() {  # atualiza PASTA RAMO: a cópia de trabalho no último commit do remoto
    local nome
    nome=$(basename "$1")
    busca "$1" "$2"
    if [ "$(git -C "$1" rev-parse --abbrev-ref HEAD)" != "$2" ]; then
        git -C "$1" checkout -q "$2" 2>/dev/null || git -C "$1" checkout -q -b "$2" "origin/$2" \
            || falhou "o ramo $2 de $nome não abriu; nada foi baixado"
    fi
    git -C "$1" merge -q --ff-only "origin/$2" || falhou "$nome não acompanha o remoto; nada foi baixado"
}

envia() {  # o que foi guardado e ainda não está no remoto, e só isso
    local titulo n
    pendente "$privados" main || pendente "$dados_brutos" dados-brutos || return 0
    n=$(novos)
    titulo="Guarda da coleta do Brasil, sem abrir nenhum arquivo ($(date -u +%d/%m/%Y))"
    titulo="$titulo · Storage of Brazil's collection, no file opened ($(date -u +%F))"
    CHIOCCA_DADOS_BRUTOS=$dados_brutos CHIOCCA_PRIVADOS=$privados bash scripts/envia.sh --so-dados "$titulo" 2>&1 \
        || falhou "o envio não passou; arquivos baixados que estão só nesta sessão: $n"
    enviados=$((enviados + n))
}

responde() {  # responde PASTA RAMO: o remoto da pasta tem o ramo que a guarda usa
    git -C "$1" ls-remote --exit-code origin "refs/heads/$2" >/dev/null 2>&1
}

confere() {
    local falta=""
    responde "$raiz" dados-brutos || falta="; o chiocca não respondeu"
    if [ ! -e "$privados/.git" ]; then
        falta="$falta; o chiocca-dados-privados não está nesta sessão"
    elif ! responde "$privados" main; then
        falta="$falta; o chiocca-dados-privados não respondeu"
    fi
    if [ -n "$falta" ]; then
        echo "FALTA REPOSITÓRIO: ${falta#; }"
        exit 1
    fi
    echo "REPOSITÓRIOS OK: os dois estão ligados"
    exit 0
}

case "${1:-}" in
    "") guarda=(chiocca.coleta_semanal guardar) ;;
    --corte) guarda=(chiocca.dois_bracos.guarda corte) ;;
    --confere) guarda=() ;;
    *) falhou "opção desconhecida: $1" ;;
esac

cd "$(git rev-parse --show-toplevel)" || falhou "a pasta atual não é a do chiocca"
raiz=$(pwd)
privados=${CHIOCCA_PRIVADOS:-$(dirname "$raiz")/chiocca-dados-privados}
[ "${1:-}" != "--confere" ] || confere
enviados=0
temporaria=$(mktemp -d)
trap 'rm -rf "$temporaria"' EXIT

[ -e "$privados/.git" ] || falhou "o repositório chiocca-dados-privados não está nesta sessão; nada foi baixado"
busca "$raiz" dados-brutos estudo-2-dados  # os ramos de dados que a verificação de fim de sessão lê
dados_brutos=$(git worktree list --porcelain | awk '/^worktree /{w=substr($0,10)} $0=="branch refs/heads/dados-brutos"{print w}')
if [ -z "$dados_brutos" ]; then
    dados_brutos=$(dirname "$raiz")/chiocca-dados-brutos
    if git show-ref -q --verify refs/heads/dados-brutos; then
        git worktree add -q "$dados_brutos" dados-brutos
    else
        git worktree add -q -b dados-brutos "$dados_brutos" origin/dados-brutos
    fi || falhou "o dados-brutos não abriu; nada foi baixado"
fi

# O Python com os pacotes do projeto; numa sessão nova, os do lock, numa pasta temporária.
if ! python -c "import sys, numpy, pandas, pyarrow; assert sys.version_info >= (3, 12)" >/dev/null 2>&1; then
    for p in python3.13 python3.12; do command -v "$p" >/dev/null 2>&1 && break; done
    "$p" -m venv "$temporaria/python" && "$temporaria/python/bin/python" -m pip install -q -r requirements-lock.txt \
        || falhou "os pacotes do Python não foram instalados; nada foi baixado"
    PATH="$temporaria/python/bin:$PATH"
fi

envia  # o que ficou de uma tentativa anterior nesta sessão, se o envio dela não passou
atualiza "$privados" main
atualiza "$dados_brutos" dados-brutos
saida=0
python -m "${guarda[@]}" --dados-brutos "$dados_brutos" --privados "$privados" \
    >"$temporaria/guarda.txt" 2>&1 || saida=$?
cat "$temporaria/guarda.txt"
envia
feito="arquivos guardados e enviados: $enviados"

[ "$saida" = "0" ] || falhou "a guarda parou no meio ($(tail -n 1 "$temporaria/guarda.txt")); $feito"
if [ -z "${1:-}" ]; then
    olhado=$(sed -nE 's/^olhado em ([0-9TZ:-]+),.*/\1/p' "$temporaria/guarda.txt" | head -n 1)
    [ -n "$olhado" ] || falhou "o resumo do GitHub não diz quando os arquivos foram olhados; $feito"
    [ $(($(date -u +%s) - $(date -u -d "$olhado" +%s))) -le $((DIAS_SEM_OLHAR * 86400)) ] \
        || falhou "o GitHub não olha desde $olhado; $feito"
fi
if [ "$enviados" = "0" ]; then echo "COLETA OK: nada a guardar"; else echo "COLETA OK: $feito"; fi
