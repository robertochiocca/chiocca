"""As fichas dos experimentos do laboratório (docs/laboratorio-eua.md, seção 3) e a regra de um experimento por vez
(acréscimo c da aprovação de Roberto, 30/11/2026).

Cada experimento tem uma ficha em `docs/laboratorio/experimentos/<ID>-v<versão>.json`, com os textos em PT e EN e os
documentos gerados dela (`docs/laboratorio/experimentos/<ID>-v<versão>.md` e `docs/en/lab/experiments/...`),
commitada antes de rodar. A fila: a ficha, a aprovação de Roberto (gravada na própria ficha, num commit próprio, depois
da aprovação), a execução, o resultado (`docs/laboratorio/resultados/`), um relatório curto
(`docs/laboratorio/relatorios/` e `docs/en/lab/reports/`) e só então a próxima ficha. `problemas_da_fila` recusa uma
ficha nova enquanto a anterior não tiver o resultado e o relatório, e `pode_rodar` recusa rodar uma ficha que não esteja
aprovada e commitada, com a árvore limpa, sem resultado anterior e com os SHA-256 das entradas iguais aos registrados.

Uso:
  python -m chiocca.laboratorio.registro --documentos   (gera os documentos das fichas)
  python -m chiocca.laboratorio.registro --conferir     (os problemas das fichas e da fila)
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any

from chiocca.base import RAIZ
from chiocca.laboratorio import procedencia, reserva, saida

PASTA = RAIZ / "docs" / "laboratorio" / "experimentos"
RESULTADOS = RAIZ / "docs" / "laboratorio" / "resultados"
RELATORIOS = RAIZ / "docs" / "laboratorio" / "relatorios"
PASTA_EN = RAIZ / "docs" / "en" / "lab" / "experiments"
RELATORIOS_EN = RAIZ / "docs" / "en" / "lab" / "reports"
LOCK = RAIZ / "requirements-lock.txt"
ROTULO = {"pt": "exploratório, não registrado", "en": "exploratory, not registered"}
CLASSIFICACAO = {"pt": "exploratório", "en": "exploratory"}  # a de todos os experimentos desta fila
ENTRADAS = ("fsds", "submissions", "tabela_eua")
NOME = re.compile(r"^(?P<id>[A-Z]+(?:-[A-Z]+)*-\d{2,3}[a-z]?)-v(?P<versao>[1-9]\d*)\.json$")
SHA = re.compile(r"^[0-9a-f]{64}$")
DATA = re.compile(r"^\d{4}-\d{2}-\d{2}$")
TEXTOS = ("titulo", "objetivo", "hipotese", "universo")
LISTAS = ("linhas_de_base", "metricas", "parametros", "limites")
CAMPOS = (
    "id",
    "versao",
    "sequencia",
    "rotulo",
    "classificacao",
    *TEXTOS,
    "usa_desfecho",
    "usa_aaer",
    "exercicios",
    *LISTAS,
    "semente",
    "reamostragens",
    "entradas",
    "decisoes",
    "ambiente",
    "aprovacao",
)
# Campo opcional de uma ficha aprovada: as emendas de texto, decididas por Roberto depois do resultado (no Brasil, a
# primeira é a do BR-EXP-008; nos EUA, a do US-EXP-011, as duas de 26/12/2026). Cada uma só corrige uma frase: não troca
# entrada nem resultado, a frase original fica na ficha, e a conta não muda.
SO_TEXTO = "so_texto"
CAMPOS_DA_EMENDA = {"data", "mensagem", "entradas"}
EMENDA_DE_TEXTO = {
    "pt": {
        "texto": "**Emenda de texto de {data}, decidida por Roberto depois do resultado.** {mensagem}",
        "texto_n": "**Emenda {n}, de texto, de {data}, decidida por Roberto depois do resultado.** {mensagem}",
    },
    "en": {
        "texto": "**Text amendment of {data}, decided by Roberto after the result.** {mensagem}",
        "texto_n": "**Amendment {n}, of text, of {data}, decided by Roberto after the result.** {mensagem}",
    },
}

Git = Callable[[list[str]], tuple[int, str]]


def _bilingue(x: Any) -> bool:
    return (
        isinstance(x, Mapping) and set(x) == {"pt", "en"} and all(isinstance(v, str) and v.strip() for v in x.values())
    )


def _inteiro(x: Any) -> bool:
    return isinstance(x, int) and not isinstance(x, bool)


def _decisao(x: Any) -> bool:
    return isinstance(x, Mapping) and set(x) == {"tema", "decisao"} and _bilingue(x["tema"]) and _bilingue(x["decisao"])


def _aprovacao(a: Any) -> bool:
    return (
        isinstance(a, Mapping)
        and set(a) == {"data", "mensagem"}
        and isinstance(a["data"], str)
        and bool(DATA.match(a["data"]))
        and _bilingue(a["mensagem"])
    )


def _problemas_das_emendas_de_texto(f: Mapping[str, Any]) -> list[str]:
    """As emendas da fila dos EUA: só de texto, com a data e a mensagem em PT e EN, numa ficha já aprovada."""
    emendas = f.get("emendas", [])
    if not isinstance(emendas, list):
        return ["emendas: uma lista"]
    out = [
        f"emenda {i}: só de texto, com a data (AAAA-MM-DD), a mensagem em PT e EN e nenhuma entrada"
        for i, e in enumerate(emendas, 1)
        if not (
            isinstance(e, Mapping)
            and set(e) == CAMPOS_DA_EMENDA | {SO_TEXTO}
            and e[SO_TEXTO] is True
            and e["entradas"] == {}
            and _aprovacao({"data": e["data"], "mensagem": e["mensagem"]})
        )
    ]
    if emendas and f["aprovacao"] is None:
        out.append("emendas só depois da aprovação")
    return out


def le(caminho: Path) -> dict[str, Any]:
    ficha: dict[str, Any] = json.loads(caminho.read_text(encoding="utf-8"))
    return ficha


def problemas_da_ficha(f: Mapping[str, Any], nome_do_arquivo: str | None = None) -> list[str]:
    """Os campos da seção 3, o rótulo, a classificação, os textos em PT e EN e os exercícios dentro da reserva."""
    if faltam := [c for c in CAMPOS if c not in f]:
        return [f"faltam campos: {faltam}"]
    out = []
    if not isinstance(f["id"], str) or not NOME.match(f"{f['id']}-v1.json"):
        out.append(f"ID inválido: {f['id']!r}")
    if not _inteiro(f["versao"]) or f["versao"] < 1 or not _inteiro(f["sequencia"]) or f["sequencia"] < 1:
        out.append("versão e sequência são inteiros positivos")
    elif nome_do_arquivo is not None and nome_do_arquivo != f"{f['id']}-v{f['versao']}.json":
        out.append(f"o arquivo {nome_do_arquivo} não é {f['id']}-v{f['versao']}.json")
    if f["rotulo"] != ROTULO:
        out.append(f"o rótulo é {ROTULO}")
    if f["classificacao"] != CLASSIFICACAO:
        out.append(f"a classificação dos experimentos desta fila é {CLASSIFICACAO}")
    out += [f"{c}: texto em PT e EN" for c in TEXTOS if not _bilingue(f[c])]
    for c in LISTAS:
        if not isinstance(f[c], list) or not all(_bilingue(x) for x in f[c]):
            out.append(f"{c}: lista de textos em PT e EN")
    if not f["limites"]:
        out.append("limites: o que o resultado não pode dizer")
    d = f["decisoes"]
    if not isinstance(d, list) or not d or not all(_decisao(x) for x in d):
        out.append("decisoes: lista de {tema, decisao}, com os textos em PT e EN")
    if not isinstance(f["usa_desfecho"], bool) or not isinstance(f["usa_aaer"], bool):
        out.append("usa_desfecho e usa_aaer são verdadeiro ou falso")
    else:
        janela, e = reserva.exercicios(f["usa_aaer"]), f["exercicios"]
        if not (
            isinstance(e, Mapping)
            and _inteiro(e.get("de"))
            and _inteiro(e.get("ate"))
            and janela.start <= e["de"] <= e["ate"] < janela.stop
        ):
            out.append(f"exercícios fora da reserva ({janela.start} a {janela.stop - 1})")
    for c in ("semente", "reamostragens"):
        if f[c] is not None and not _inteiro(f[c]):
            out.append(f"{c}: inteiro ou nulo")
    ent = f["entradas"]
    if (
        not isinstance(ent, Mapping)
        or not ent
        or not all(k in ENTRADAS and isinstance(v, str) and SHA.match(v) for k, v in ent.items())
    ):
        out.append(f"entradas: o SHA-256 registrado de cada uma, entre {ENTRADAS}")
    amb = f["ambiente"]
    if not (
        isinstance(amb, Mapping)
        and isinstance(amb.get("python"), str)
        and isinstance(amb.get("lock_sha256"), str)
        and SHA.match(amb["lock_sha256"])
    ):
        out.append("ambiente: python e lock_sha256")
    a = f["aprovacao"]
    if a is not None and not _aprovacao(a):
        out.append("aprovacao: nula ou {data (AAAA-MM-DD), mensagem em PT e EN}")
    return out + _problemas_das_emendas_de_texto(f)


def fichas(pasta: Path = PASTA) -> list[tuple[Path, dict[str, Any]]]:
    """As fichas, na ordem da fila (sequência)."""
    lidas = [(p, le(p)) for p in sorted(pasta.glob("*.json"))] if pasta.exists() else []
    return sorted(lidas, key=lambda x: (x[1].get("sequencia", 0), x[0].name))


def _nome(f: Mapping[str, Any]) -> str:
    return f"{f['id']}-v{f['versao']}"


def resultado_de(f: Mapping[str, Any], resultados: Path = RESULTADOS) -> Path:
    return resultados / f"{_nome(f)}.json"


def relatorios_de(f: Mapping[str, Any], pt: Path = RELATORIOS, en: Path = RELATORIOS_EN) -> tuple[Path, Path]:
    return pt / f"{_nome(f)}.md", en / f"{_nome(f)}.md"


def problemas_da_fila(
    pasta: Path = PASTA,
    resultados: Path = RESULTADOS,
    relatorios: Path = RELATORIOS,
    relatorios_en: Path = RELATORIOS_EN,
) -> list[str]:
    """Um experimento por vez: as sequências de 1 a n; cada ficha antes da última aprovada, com o resultado e o
    relatório curto (PT e EN); resultado só de ficha aprovada."""
    lidas = fichas(pasta)
    out = [f"{p.name}: {x}" for p, f in lidas for x in problemas_da_ficha(f, p.name)]
    if out:
        return out
    if [f["sequencia"] for _, f in lidas] != list(range(1, len(lidas) + 1)):
        out.append("as sequências das fichas não são 1, 2, ..., n")
    for i, (p, f) in enumerate(lidas):
        tem_resultado = resultado_de(f, resultados).exists()
        if tem_resultado and f["aprovacao"] is None:
            out.append(f"{p.name}: resultado sem a aprovação de Roberto")
        if i < len(lidas) - 1:
            faltam = [
                x.name
                for x in (resultado_de(f, resultados), *relatorios_de(f, relatorios, relatorios_en))
                if not x.exists()
            ]
            if faltam or f["aprovacao"] is None:
                out.append(f"{p.name}: a próxima ficha só depois da aprovação, do resultado e do relatório ({faltam})")
    return out


def _git(args: list[str]) -> tuple[int, str]:
    r = subprocess.run(["git", *args], cwd=RAIZ, capture_output=True, text=True, check=False)
    return r.returncode, r.stdout


def pode_rodar(
    id_: str,
    versao: int,
    pasta: Path = PASTA,
    resultados: Path = RESULTADOS,
    git: Git = _git,
    lock: Path = LOCK,
    registrado: Callable[[str], str] | None = None,
) -> list[str]:
    """Por que a ficha ainda não pode rodar (lista vazia: pode)."""
    caminho = pasta / f"{id_}-v{versao}.json"
    if not caminho.exists():
        return [f"não há a ficha {caminho.name}"]
    f = le(caminho)
    out = problemas_da_ficha(f, caminho.name)
    if out:
        return out
    if git(["ls-files", "--error-unmatch", str(caminho)])[0] != 0:
        out.append("a ficha não está commitada")
    if git(["status", "--porcelain"])[1].strip():
        out.append("há mudança local no repositório (código ou ficha)")
    if f["aprovacao"] is None:
        out.append("a ficha não tem a aprovação de Roberto registrada")
    out += [x for x in problemas_da_fila(pasta, resultados) if not x.startswith(caminho.name)]
    if resultado_de(f, resultados).exists():
        out.append("o resultado já existe; uma nova versão exige uma ficha nova")
    if f["ambiente"]["lock_sha256"] != procedencia.sha256(lock):
        out.append("o lock não é o da ficha")
    registrado = procedencia.sha_registrado if registrado is None else registrado
    out += [f"a entrada {k} não tem o SHA-256 da ficha" for k, v in f["entradas"].items() if registrado(k) != v]
    return out


# ---- os documentos gerados das fichas ----

ROTULOS_DO_DOCUMENTO = {
    "pt": {
        "ficha": "Ficha",
        "versao": "versão",
        "gerada": "Gerada por `python -m chiocca.laboratorio.registro "
        "--documentos` a partir de `{arquivo}`; ficha {sequencia} da fila do [laboratório dos EUA]({proposta}).",
        "aprovada": "Aprovada por Roberto em {data}: {mensagem}",
        "pendente": "Ainda sem a aprovação de Roberto: " "nada roda antes dela.",
        "classificacao": "Classificação",
        "desfecho": "Usa o desfecho",
        "exercicios": "Exercícios",
        "aaer": "com 2009 e 2010 só para os AAERs",
        "universo": "Universo",
        "sim": "sim",
        "nao": "não",
        "de_a": "de {de} a {ate}",
        "objetivo": "Objetivo",
        "hipotese": "Hipótese",
        "linhas_de_base": "Linhas de base",
        "metricas": "Métricas",
        "parametros": "Parâmetros e sementes",
        "semente": "Semente",
        "reamostragens": "Reamostragens",
        "nenhuma": "nenhuma",
        "nenhum": "nenhum",
        "decisoes": "Decisões escritas antes de rodar",
        "entradas": "Entradas",
        "entrada": "Entrada",
        "sha": "SHA-256 registrado",
        "ambiente": "Ambiente",
        "limites": "O que o resultado não pode dizer",
    },
    "en": {
        "ficha": "Card",
        "versao": "version",
        "gerada": "Generated by `python -m chiocca.laboratorio.registro "
        "--documentos` from `{arquivo}`; card {sequencia} in the queue of the [US laboratory]({proposta}).",
        "aprovada": "Approved by Roberto on {data}: {mensagem}",
        "pendente": "Not yet approved by Roberto: nothing " "runs before that.",
        "classificacao": "Classification",
        "desfecho": "Uses the outcome",
        "exercicios": "Fiscal years",
        "aaer": "with 2009 and 2010 only for the AAERs",
        "universo": "Universe",
        "sim": "yes",
        "nao": "no",
        "de_a": "from {de} to {ate}",
        "objetivo": "Objective",
        "hipotese": "Hypothesis",
        "linhas_de_base": "Baselines",
        "metricas": "Metrics",
        "parametros": "Parameters and seeds",
        "semente": "Seed",
        "reamostragens": "Resamples",
        "nenhuma": "none",
        "nenhum": "none",
        "decisoes": "Decisions written before running",
        "entradas": "Inputs",
        "entrada": "Input",
        "sha": "Registered SHA-256",
        "ambiente": "Environment",
        "limites": "What the result cannot say",
    },
}
PROPOSTA = {"pt": "../../laboratorio-eua.md", "en": "../../us-lab.md"}


def _data(iso: str, lang: str) -> str:
    return iso if lang == "en" else f"{iso[8:10]}/{iso[5:7]}/{iso[:4]}"


def com_as_emendas(texto: str, emendas: Sequence[str]) -> str:
    """O documento da ficha com as emendas, cada uma num quadro próprio, depois do quadro da aprovação."""
    fim = texto.index("\n\n", texto.index("\n> **"))
    return texto[:fim] + "".join(f"\n\n> {e}" for e in emendas) + texto[fim:]


def documento(f: Mapping[str, Any], lang: str) -> str:
    """O documento gerado da ficha, em PT ou EN."""
    r = ROTULOS_DO_DOCUMENTO[lang]
    a = f["aprovacao"]
    aprovacao = r["pendente"]
    if a is not None:
        aprovacao = r["aprovada"].format(data=_data(a["data"], lang), mensagem=a["mensagem"][lang])
    ex = r["de_a"].format(de=f["exercicios"]["de"], ate=f["exercicios"]["ate"])
    ex += f", {r['aaer']}" if f["usa_aaer"] else ""
    linhas = [
        f"# {r['ficha']} {f['id']}, {r['versao']} {f['versao']}: {f['titulo'][lang]}",
        "",
        f"> **{f['rotulo'][lang]}.** "
        + r["gerada"].format(arquivo=f"{_nome(f)}.json", sequencia=f["sequencia"], proposta=PROPOSTA[lang])
        + f" {aprovacao}",
        "",
        f"- **{r['classificacao']}:** {f['classificacao'][lang]}",
        f"- **{r['desfecho']}:** {r['sim'] if f['usa_desfecho'] else r['nao']}",
        f"- **{r['exercicios']}:** {ex}",
        f"- **{r['universo']}:** {f['universo'][lang]}",
        "",
        f"## {r['objetivo']}",
        "",
        f["objetivo"][lang],
        "",
        f"## {r['hipotese']}",
        "",
        f["hipotese"][lang],
        "",
    ]
    for chave in ("linhas_de_base", "metricas"):
        linhas += [f"## {r[chave]}", "", *([f"- {x[lang]}" for x in f[chave]] or [f"- {r['nenhuma']}"]), ""]
    linhas += [
        f"## {r['parametros']}",
        "",
        f"- **{r['semente']}:** {r['nenhuma'] if f['semente'] is None else f['semente']}",
        f"- **{r['reamostragens']}:** {r['nenhuma'] if f['reamostragens'] is None else f['reamostragens']}",
        *[f"- {x[lang]}" for x in f["parametros"]],
        "",
    ]
    linhas += [
        f"## {r['decisoes']}",
        "",
        *[f"- **{d['tema'][lang]}:** {d['decisao'][lang]}" for d in f["decisoes"]],
        "",
    ]
    linhas += [
        f"## {r['entradas']}",
        "",
        f"| {r['entrada']} | {r['sha']} |",
        "| --- | --- |",
        *[f"| `{k}` | `{v}` |" for k, v in f["entradas"].items()],
        "",
    ]
    linhas += [
        f"## {r['ambiente']}",
        "",
        f"- Python `{f['ambiente']['python']}`",
        f"- `requirements-lock.txt`: `{f['ambiente']['lock_sha256']}`",
        "",
    ]
    linhas += [f"## {r['limites']}", "", *[f"- {x[lang]}" for x in f["limites"]], ""]
    m = EMENDA_DE_TEXTO[lang]
    emendas = [
        m["texto" if n == 1 else "texto_n"].format(n=n, data=_data(e["data"], lang), mensagem=e["mensagem"][lang])
        for n, e in enumerate(f.get("emendas", []), 1)
    ]
    return com_as_emendas("\n".join(linhas), emendas)


def caminhos_dos_documentos(f: Mapping[str, Any], pasta: Path = PASTA, pasta_en: Path = PASTA_EN) -> dict[str, Path]:
    return {"pt": pasta / f"{_nome(f)}.md", "en": pasta_en / f"{_nome(f)}.md"}


def gera_documentos(pasta: Path = PASTA, pasta_en: Path = PASTA_EN) -> list[Path]:
    feitos = []
    for _, f in fichas(pasta):
        for lang, destino in caminhos_dos_documentos(f, pasta, pasta_en).items():
            feitos.append(saida.grava_documento(documento(f, lang), destino))
    return feitos


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv == ["--documentos"]:
        for p in gera_documentos():
            print(p.relative_to(RAIZ))
        return 0
    if argv == ["--conferir"]:
        problemas = problemas_da_fila()
        print("\n".join(problemas) if problemas else "fichas e fila sem problema")
        return 1 if problemas else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
