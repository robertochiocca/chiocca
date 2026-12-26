"""O texto simples das páginas do Chiocca em blocos: títulos, parágrafos, listas, tabelas e a caixa de resumo.

O texto é um Markdown pequeno, com só o que as páginas usam: `#` e `##`, `- item`, tabelas com `|`, a caixa com `>`,
`**negrito**`, `*itálico*` e links `[nome](https://…)`. `blocos` o separa em blocos de dados, que o site desenha
(`web/components/TextoEmBlocos.tsx`) sem HTML pronto; `html` escreve os mesmos blocos em HTML, para as prévias
estáticas. O que vem dos números sempre é escapado, e o que o texto não sabe escrever é recusado.
"""

from __future__ import annotations

import html as _html
import re
from collections.abc import Mapping, Sequence
from typing import Any

Trecho = dict[str, Any]
Bloco = dict[str, Any]

_SEM_QUEBRA = (
    (re.compile(r"R\$ (?=\d)"), "R$\u00a0"),
    (re.compile(r"(?<=\d) (?=(?:bilh|milh|billion|million|dias|days|pontos?\b|points?\b|vezes|times))"), "\u00a0"),
    (re.compile(r"CDI \+ (?=\d)"), "CDI\u00a0+\u00a0"),
)
_MARCAS = re.compile(
    r"\[(?P<nome>[^\]]+)\]\((?P<link>https?://[^)\s\"]+)\)|\*\*(?P<forte>[^*]+)\*\*|\*(?P<enfase>[^*]+)\*"
)


def _trecho(texto: str, forte: bool = False, enfase: bool = False, link: str | None = None) -> Trecho:
    for padrao, troca in _SEM_QUEBRA:
        texto = padrao.sub(troca, texto)
    return {"texto": texto, "forte": forte, "enfase": enfase, "link": link}


def trechos(linha: str) -> list[Trecho]:
    """Uma linha em trechos: só negrito, itálico e links viram marcação."""
    fora, fim = [], 0
    for m in _MARCAS.finditer(linha):
        if m.start() > fim:
            fora.append(_trecho(linha[fim : m.start()]))
        if m["link"]:
            fora.append(_trecho(m["nome"], link=m["link"]))
        else:
            fora.append(_trecho(m["forte"] or m["enfase"], forte=bool(m["forte"]), enfase=bool(m["enfase"])))
        fim = m.end()
    if fim < len(linha):
        fora.append(_trecho(linha[fim:]))
    return fora


def _celulas(linha: str) -> list[str]:
    return [c.strip() for c in linha.strip().strip("|").split("|")]


def _tabela(linhas: Sequence[str]) -> Bloco:
    cabeca, lados, corpo = _celulas(linhas[0]), _celulas(linhas[1]), [_celulas(x) for x in linhas[2:]]
    if any(len(x) != len(cabeca) for x in (lados, *corpo)):
        raise ValueError("tabela com linhas de tamanhos diferentes")
    return {
        "tipo": "tabela",
        "colunas": [{"trechos": trechos(c), "numero": x.endswith(":")} for c, x in zip(cabeca, lados, strict=True)],
        "linhas": [[trechos(c) for c in x] for x in corpo],
    }


def blocos(texto: str) -> list[Bloco]:
    """O texto inteiro em blocos, na ordem."""
    fora: list[Bloco] = []
    for parte in re.split(r"\n\s*\n", texto.strip()):
        linhas = parte.split("\n")
        if all(x.startswith(">") for x in linhas):
            fora.append({"tipo": "resumo", "blocos": blocos("\n".join(x[1:].removeprefix(" ") for x in linhas))})
        elif titulo := re.fullmatch(r"(#{1,2}) (.+)", parte):
            fora.append({"tipo": "titulo", "nivel": len(titulo[1]), "trechos": trechos(titulo[2])})
        elif linhas[0].startswith("|"):
            fora.append(_tabela(linhas))
        elif all(x.startswith("- ") for x in linhas):
            fora.append({"tipo": "lista", "itens": [trechos(x[2:]) for x in linhas]})
        elif len(linhas) == 1:
            fora.append({"tipo": "paragrafo", "trechos": trechos(parte)})
        else:
            raise ValueError(f"bloco que a página não sabe escrever: {linhas[0][:60]!r}")
    return fora


# ----------------------------------------------------------------------------------------------------------------------
# Os blocos em HTML, para as prévias estáticas


def _html_dos_trechos(t: Sequence[Trecho]) -> str:
    fora = []
    for x in t:
        s = _html.escape(x["texto"], quote=False)
        if x["link"]:
            s = f'<a href="{_html.escape(x["link"])}" rel="noopener noreferrer">{s}</a>'
        elif x["forte"]:
            s = f"<strong>{s}</strong>"
        elif x["enfase"]:
            s = f"<em>{s}</em>"
        fora.append(s)
    return "".join(fora)


def _html_da_tabela(b: Mapping[str, Any]) -> str:
    """A de texto (nenhuma coluna de número) vira uma lista de fichas na tela estreita: a primeira célula é o título, a
    segunda vem sem rótulo e as outras, com o nome da coluna antes."""
    classes = [' class="num"' if c["numero"] else "" for c in b["colunas"]]
    rotulos = ["".join(t["texto"] for t in c["trechos"]) for c in b["colunas"]]
    fichas = "" if any(c["numero"] for c in b["colunas"]) else ' class="fichas"'
    fora = [f'<table role="table"{fichas}>', '<thead role="rowgroup"><tr role="row">']
    fora += [
        f'<th role="columnheader" scope="col"{k}>{_html_dos_trechos(c["trechos"])}</th>'
        for k, c in zip(classes, b["colunas"], strict=True)
    ]
    fora += ["</tr></thead>", '<tbody role="rowgroup">']
    for linha in b["linhas"]:
        celulas = "".join(
            f'<td role="cell"{k} data-rotulo="{_html.escape(r if r.endswith("?") else r + ":")}">'
            f"{_html_dos_trechos(c)}</td>"
            for k, r, c in zip(classes, rotulos, linha, strict=True)
        )
        fora.append(f'<tr role="row">{celulas}</tr>')
    return "\n".join([*fora, "</tbody></table>"])


def html(lista: Sequence[Mapping[str, Any]]) -> str:
    """Os blocos em HTML, um por linha."""
    fora = []
    for b in lista:
        if b["tipo"] == "resumo":
            fora.append(f'<div class="resumo">\n{html(b["blocos"])}\n</div>')
        elif b["tipo"] == "titulo":
            fora.append(f"<h{b['nivel']}>{_html_dos_trechos(b['trechos'])}</h{b['nivel']}>")
        elif b["tipo"] == "tabela":
            fora.append(_html_da_tabela(b))
        elif b["tipo"] == "lista":
            fora.append("<ul>\n" + "\n".join(f"<li>{_html_dos_trechos(x)}</li>" for x in b["itens"]) + "\n</ul>")
        else:
            fora.append(f"<p>{_html_dos_trechos(b['trechos'])}</p>")
    return "\n".join(fora)
