"""A conferência de uma versão curta de um rascunho contra a longa, que continua no histórico do Git (pedidos de Roberto
de 01/01/2027, a confirmação dos EUA, e de 02/01/2027, os dois braços do Brasil): nenhum número, data nem nome de código
se perde ou entra, e cada linha da lista do que foi movido e cortado diz o quê, de onde e o motivo."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

from chiocca.base import RAIZ

COLUNAS = ((2, 4), (3, 2), (4, 3))  # da lista: o que foi movido, o que era repetido e o que foi cortado
POR_EXTENSO = {
    "pt": r"\b(?:dois|duas|três|quatro|cinco|seis|sete|oito|nove|dez|mil|metade|terceir[oa]|quarto|quintos?)\b",
    "en": r"\b(?:two|three|four|five|six|seven|eight|nine|ten|thousand|half|third|fourth|fifths?)\b",
}


def pecas(texto: str) -> set[str]:
    """Os pedaços de um texto que trazem número (sem a pontuação em volta, o plural e o possessivo) e os nomes de código
    e de arquivo, pelas partes do caminho, também os dos links."""
    texto = texto.translate(str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789"))
    destinos = re.findall(r"\]\(([^)\s]+)\)", texto)
    texto = re.sub(r"\]\([^)\s]*\)", "]", texto)
    nomes = {parte for x in [*re.findall(r"`([^`\n]+)`", texto), *destinos] for parte in x.split("/") if parte}
    soltas = (x.strip(".,;:()[]{}*|\"'<>") for x in re.sub(r"`[^`\n]+`", " ", texto).split())
    numeros = {re.sub(r"(?<=\w)'s$|(?<=[KA])s$|(?<=^\d\d)-[a-z]+$", "", x) for x in soltas if re.search(r"\d", x)}
    return nomes | numeros


def por_extenso(texto: str, lingua: str) -> set[str]:
    """Os números escritos por extenso, sem o um, que é também artigo, e sem o primeiro e o segundo."""
    return {x.casefold() for x in re.findall(POR_EXTENSO[lingua], texto, re.I)}


def longa(commit: str, caminho: Path) -> str:
    """A versão longa, do histórico do Git."""
    nome = caminho.relative_to(RAIZ).as_posix()
    r = subprocess.run(["git", "show", f"{commit}:{nome}"], cwd=RAIZ, capture_output=True)
    assert r.returncode == 0, "o teste precisa do histórico inteiro do Git"
    return r.stdout.decode("utf-8")


def secao(texto: str, titulo: str) -> str:
    i = texto.index(titulo)
    fim = texto.find("\n## ", i + 1)
    return texto[i : fim if fim >= 0 else len(texto)]


def tabelas(lista: str) -> list[list[list[str]]]:
    """As três tabelas da lista, sem o cabeçalho. Nenhuma célula fica vazia."""
    achadas = []
    for n, colunas in COLUNAS:
        linhas = [x for x in secao(lista, f"## {n}. ").splitlines() if x.startswith("| ") and "---" not in x][1:]
        celulas = [[c.strip() for c in re.split(r" \| ", x.strip("| "))] for x in linhas]
        assert celulas and all(len(c) == colunas and all(c) for c in celulas), n
        achadas.append(celulas)
    return achadas


def citados_que_nao_batem(cortes: list[list[str]], da_longa: str, da_curta: str) -> list[str]:
    """Os trechos entre aspas dos cortes que não estavam na versão longa, ou que ainda estão na curta."""
    antes, depois = (re.sub(r"\s+", " ", x).casefold() for x in (da_longa, da_curta))
    citados = [q.casefold() for c in cortes for q in re.findall(r'"([^"]{9,})"', c[0])]
    assert citados
    return [q for q in citados if q not in antes or q in depois]


def destinos_que_faltam(celulas: list[str], da_curta: str, lingua: str) -> list[str]:
    """Da coluna "Ficou em", as células com uma seção ou um anexo que não existe no texto curto."""
    anexo = {"pt": "Anexo", "en": "Annex"}[lingua]
    faltam = []
    for celula in celulas:
        sem_link = re.sub(r"\[[^\]]*\]\([^)]*\)", "", celula)
        secoes = re.findall(r"(?<![\d.])\d+(?:\.\d+)?", sem_link)
        titulos = [f"\n{'###' if '.' in n else '##'} {n}{' ' if '.' in n else '. '}" for n in secoes]
        titulos += [f"\n## {anexo} {letra}. " for letra in re.findall(rf"{anexo} ([A-Z])\b", sem_link, re.I)]
        if not all(t in da_curta for t in titulos):
            faltam.append(celula)
    return faltam
