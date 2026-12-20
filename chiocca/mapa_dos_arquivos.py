"""O mapa dos arquivos: cada arquivo numa pasta pela função (decisão de Roberto de 15/12/2026).

Roberto aprovou em 15/12/2026 o mapa e a lista (nenhum arquivo existente se move; a estrutura nova vale para o que for
gravado daqui em diante; o `estudo-2-dados` e os manifestos em `data/` não mudam), com um acréscimo: um índice por
função, gerado dos manifestos, que lista todos os arquivos guardados, inclusive os antigos em `brutos/<data>/`, sob a
função de cada um. O mapa mora em `docs/mapa_dos_arquivos.json`; os documentos (PT e EN) são gerados dele e dos
manifestos, e um teste confere que estão em dia.

- O índice (`indice`): cada arquivo dos manifestos do `dados-brutos` (`manifesto.csv`, inclusive as linhas que apontam
  para o `chiocca-dados-privados`) e do `estudo-2-dados` (`estudo_2_manifesto.csv` e o da contingência), e os arquivos
  do privado registrados no inventário dos dados brutos, cada um classificado por uma das regras do mapa (`regras`) sob
  uma função e um conjunto; um arquivo sem regra, ou com mais de uma, para a geração.
- As pastas (mudança h, `problemas_das_pastas`, chamada pelo teste): todo caminho escrito no código (`chiocca/` e
  `scripts/`), lido ou gravado, cai numa pasta do mapa, e todo módulo que grava está na lista dos que gravam; um comando
  que passe a gravar fora do mapa, ou um módulo novo que grave, faz o teste falhar até o mapa ser atualizado.

Só lê o Git (os manifestos dos branches, o inventário e o código); não abre nenhum arquivo de dados.

Uso: `python -m chiocca.mapa_dos_arquivos --documentos` (regera os documentos do JSON e dos manifestos).
"""

from __future__ import annotations

import argparse
import ast
import csv
import io
import json
import re
from collections.abc import Iterable, Mapping, Sequence
from fnmatch import fnmatchcase
from pathlib import Path
from typing import Any

from chiocca import inventario_dados_brutos as inventario

RAIZ = Path(__file__).resolve().parents[1]
JSON = "docs/mapa_dos_arquivos.json"
DOCUMENTOS = {"pt": "docs/mapa-dos-arquivos.md", "en": "docs/en/file-map.md"}
LINGUAS = ("pt", "en")
REPOSITORIOS = ("dados-brutos", "estudo-2-dados", "chiocca-dados-privados")
CONTINGENCIA = "contingencia/enet-2026-11-07"
ESTUDO_2 = (("estudo_2_manifesto.csv", None), (f"{CONTINGENCIA}/manifesto.csv", CONTINGENCIA))
# O código varrido pela mudança h. Os testes ficam de fora: gravam em pastas temporárias.
CODIGO = ("chiocca", "scripts")
# Uma gravação no código: escrever texto ou bytes, uma tabela, um arquivo aberto para gravar, uma cópia ou um zip.
GRAVA = re.compile(
    r"\.write_text\(|\.write_bytes\(|\.to_csv\(|\.to_parquet\(|\.to_json\(|\.savefig\("
    r"|open\([^)]*[\"'](?:w|a|x|wb|ab|xb|w\+|a\+)[\"']|shutil\.(?:copy|copy2|copyfile|move|copytree)\("
    r"|ZipFile\([^)]*[\"']w[\"']|gzip\.open\([^)]*[\"']w"
)
# O começo de um caminho escrito no código: as pastas do topo do repositório público, do ambiente e dos outros dois.
TOPO = re.compile(
    r"^(?:data|resultados|docs|web|referencias|rascunhos|scripts|tests|chiocca|brutos|cvm|bcb|eua|sec|estudo-1"
    r"|ferramentas|enet|contingencia)(?:/|$)"
)
RAIZES = frozenset({"RAIZ", "ROOT"})  # a raiz do repositório (um parâmetro `raiz` pode ser outra pasta)


def le(raiz: Path = RAIZ) -> dict[str, Any]:
    return dict(json.loads((raiz / JSON).read_text(encoding="utf-8")))


# ----------------------------------------------------------------------------------------------------------------------
# O índice por função


def _privado(onde: str) -> str | None:
    """O caminho no `chiocca-dados-privados` de uma linha do manifesto do `dados-brutos` que aponta para lá."""
    prefixo = "chiocca-dados-privados:"
    return onde[len(prefixo) :].strip() if onde.startswith(prefixo) else None


def arquivos_guardados(
    dados_brutos: Iterable[Mapping[str, str]],
    estudo_2: Mapping[str, Iterable[Mapping[str, str]]],
    inventario_: Mapping[str, Any],
) -> list[tuple[str, str]]:
    """(repositório, caminho) de cada arquivo guardado, dos manifestos e do inventário, sem repetir."""
    out: list[tuple[str, str]] = []
    for linha in dados_brutos:
        privado = _privado(linha.get("onde") or "")
        out.append(("chiocca-dados-privados", privado) if privado else ("dados-brutos", linha["caminho"]))
    for pasta, linhas in estudo_2.items():
        for linha in linhas:
            nome = linha["arquivo"]
            if pasta:
                out.append(("estudo-2-dados", f"{pasta}/{nome}"))
            else:  # o manifesto do estudo 2 lista os brutos pelo nome e as tabelas do ENET com a pasta
                out.append(("estudo-2-dados", nome if "/" in nome else f"brutos/{nome}"))
    for item in inventario_.get("itens", []):
        if item.get("situacao") == "chiocca-dados-privados":
            caminho = item.get("guardado_em") or item.get("arquivo")
            if caminho and "/" in caminho and " " not in caminho:
                out.append(("chiocca-dados-privados", caminho))
    vistos: set[tuple[str, str]] = set()
    unicos = []
    for a in out:
        if a not in vistos:
            vistos.add(a)
            unicos.append(a)
    return unicos


def classifica(arquivos: Iterable[tuple[str, str]], regras: Sequence[Mapping[str, Any]]) -> list[dict[str, str]]:
    """A função e o conjunto de cada arquivo, pela única regra que casa com `repositório:caminho`."""
    out, erros = [], []
    for repositorio, caminho in arquivos:
        casam = [r for r in regras if r["repositorio"] == repositorio and re.fullmatch(r["caminho"], caminho)]
        if len(casam) != 1:
            erros.append(f"{repositorio}:{caminho}: {len(casam)} regras do mapa")
            continue
        pasta, _, nome = caminho.rpartition("/")
        out.append({"funcao": casam[0]["funcao"], "conjunto": casam[0]["conjunto"], "repositorio": repositorio,
                    "pasta": pasta + "/", "arquivo": nome})  # fmt: skip
    if erros:
        raise SystemExit("mapa: arquivo guardado sem uma regra só no índice: " + "; ".join(erros[:5]))
    return out


def le_arquivos_guardados(raiz: Path = RAIZ) -> list[tuple[str, str]]:
    estudo_2 = {
        pasta or "": list(csv.DictReader(io.StringIO(inventario.do_branch(raiz, "estudo-2-dados", caminho))))
        for caminho, pasta in ESTUDO_2
    }
    return arquivos_guardados(inventario.manifesto_dados_brutos(raiz), estudo_2, inventario.le_inventario(raiz))


def indice(mapa: Mapping[str, Any], arquivos: Iterable[tuple[str, str]]) -> list[dict[str, Any]]:
    """As linhas do índice: por função (na ordem do mapa), conjunto, repositório e pasta, com os nomes dos arquivos."""
    ordem_f = {f["id"]: i for i, f in enumerate(mapa["funcoes"])}
    ordem_c = {r["conjunto"]: i for i, r in enumerate(mapa["conjuntos"])}
    grupos: dict[tuple[str, str, str, str], list[str]] = {}
    for a in classifica(arquivos, mapa["regras"]):
        grupos.setdefault((a["funcao"], a["conjunto"], a["repositorio"], a["pasta"]), []).append(a["arquivo"])
    chaves = sorted(grupos, key=lambda k: (ordem_f[k[0]], ordem_c[k[1]], REPOSITORIOS.index(k[2]), k[3]))
    return [
        {"funcao": f, "conjunto": c, "repositorio": r, "pasta": p, "arquivos": sorted(grupos[(f, c, r, p)])}
        for f, c, r, p in chaves
    ]


# ----------------------------------------------------------------------------------------------------------------------
# As pastas onde os comandos gravam (mudança h)


def _cadeia(no: ast.AST) -> list[str] | None:
    """As partes de `RAIZ / "a" / "b"` (com f-string, só o começo constante, terminado em `*`)."""
    if isinstance(no, ast.Name):
        return [] if no.id in RAIZES else None
    if not (isinstance(no, ast.BinOp) and isinstance(no.op, ast.Div)):
        return None
    esquerda = _cadeia(no.left)
    if esquerda is None or (esquerda and esquerda[-1].endswith("*")):
        return esquerda
    d = no.right
    if isinstance(d, ast.Constant) and isinstance(d.value, str):
        return [*esquerda, d.value]
    if isinstance(d, ast.JoinedStr):
        inicio = d.values[0] if d.values else None
        prefixo = inicio.value if isinstance(inicio, ast.Constant) and isinstance(inicio.value, str) else ""
        return [*esquerda, prefixo + "*"]
    return [*esquerda, "*"]


def caminhos_no_codigo(fonte: str) -> list[str]:
    """Os caminhos escritos num módulo: as cadeias a partir da raiz do repositório e os textos que começam por uma
    pasta do topo (sem espaço, sem `://`)."""
    out: set[str] = set()
    for no in ast.walk(ast.parse(fonte)):
        if isinstance(no, ast.BinOp) and isinstance(no.op, ast.Div):
            partes = _cadeia(no)
            if partes and partes[0] != "*":  # `RAIZ / variável`: o caminho só existe na execução
                out.add("/".join(partes))
        elif isinstance(no, ast.Constant) and isinstance(no.value, str):
            v = no.value
            if TOPO.match(v) and "/" in v and not re.search(r"\s|://|\{", v):
                out.add(v)
    return sorted(out)


def _cobre(padrao: str, caminho: str) -> bool:
    """Se a pasta (ou o arquivo) do mapa `padrao` cobre o `caminho` escrito no código: o caminho está dentro dela, é
    ela, ou é uma pasta acima dela; um caminho com `*` vale pela pasta onde está."""
    caminho = caminho.rstrip("/")
    if "*" in caminho:
        caminho = caminho.rpartition("/")[0] + "/x"
    base = padrao[:-3] if padrao.endswith("/**") else None
    if base is not None and (caminho == base or caminho.startswith(base + "/")):
        return True
    if fnmatchcase(caminho, padrao):
        return True
    fixo = re.split(r"[*?\[]", padrao, maxsplit=1)[0].rstrip("/")
    return bool(fixo) and (fixo == caminho or fixo.startswith(caminho + "/"))


def no_mapa(caminho: str, pastas: Iterable[Mapping[str, Any]]) -> bool:
    return any(_cobre(p["padrao"], caminho) for p in pastas)


def modulos(raiz: Path = RAIZ) -> list[Path]:
    return sorted(p for d in CODIGO for p in (raiz / d).rglob("*.py") if "__pycache__" not in p.parts)


def escritores(raiz: Path = RAIZ) -> list[str]:
    """Os módulos que gravam arquivo."""
    return [p.relative_to(raiz).as_posix() for p in modulos(raiz) if GRAVA.search(p.read_text(encoding="utf-8"))]


def problemas_das_pastas(mapa: Mapping[str, Any], raiz: Path = RAIZ) -> list[str]:
    """O que o teste da mudança h acusa: um caminho no código fora das pastas do mapa; um módulo que grava e não está
    na lista do mapa, ou que está na lista e não grava mais."""
    out = []
    for p in modulos(raiz):
        nome = p.relative_to(raiz).as_posix()
        for c in caminhos_no_codigo(p.read_text(encoding="utf-8")):
            if not no_mapa(c, mapa["pastas"]):
                out.append(f"{nome}: o caminho {c} está fora das pastas do mapa")
    achados, lista = set(escritores(raiz)), set(mapa["escritores"])
    out += [f"{m}: grava arquivo e não está na lista do mapa" for m in sorted(achados - lista)]
    out += [f"{m}: está na lista do mapa e não grava arquivo" for m in sorted(lista - achados)]
    if list(mapa["escritores"]) != sorted(mapa["escritores"]):
        out.append("a lista dos módulos que gravam não está em ordem")
    return out


# ----------------------------------------------------------------------------------------------------------------------
# Os documentos

TEXTOS: dict[str, dict[str, str]] = {
    "pt": {
        "s1": "## 1. As funções, onde moram e o que as protege",
        "cab1": "| Função | Onde mora | Quem escreve | O que protege | Quem pode ler |",
        "s2": "## 2. A estrutura, por fonte e conjunto",
        "s3": "## 3. O que fica e por quê, e o que se guarda por cópia",
        "s4": "## 4. As mudanças aprovadas, e o que atualizar junto",
        "cab4": "| Mudança | Links, testes e manifestos a atualizar no mesmo commit | Situação |",
        "s5": "## 5. Problemas que o mapa mostra",
        "s6": "## 6. Índice por função",
        "cab6": "| Conjunto | Onde | Pasta | Arquivos |",
        "s7": "## 7. As pastas onde os comandos gravam (mudança h)",
        "cab7": "| Pasta | Onde | O que é |",
        "arquivos": "{n} arquivo",
        "arquivos_pl": "{n} arquivos",
    },
    "en": {
        "s1": "## 1. The functions, where they live and what protects them",
        "cab1": "| Function | Where it lives | Who writes it | What protects it | Who can read it |",
        "s2": "## 2. The structure, by source and set",
        "s3": "## 3. What stays and why, and what is kept as a copy",
        "s4": "## 4. The approved changes, and what to update with them",
        "cab4": "| Change | Links, tests and manifests to update in the same commit | Status |",
        "s5": "## 5. Problems the map shows",
        "s6": "## 6. Index by function",
        "cab6": "| Set | Where | Folder | Files |",
        "s7": "## 7. The folders where the commands write (change h)",
        "cab7": "| Folder | Where | What it is |",
        "arquivos": "{n} file",
        "arquivos_pl": "{n} files",
    },
}


def _n(n: int, lang: str) -> str:
    return f"{n:,}".replace(",", "." if lang == "pt" else ",")


def _arquivos(n: int, lang: str) -> str:
    return TEXTOS[lang]["arquivos" if n == 1 else "arquivos_pl"].format(n=_n(n, lang))


def documento(mapa: Mapping[str, Any], linhas: Sequence[Mapping[str, Any]], lang: str) -> str:
    t = TEXTOS[lang]
    funcoes = {f["id"]: f for f in mapa["funcoes"]}
    conjuntos = {c["conjunto"]: c["nome"][lang] for c in mapa["conjuntos"]}
    onde = {r: mapa["repositorios"][r][lang] for r in mapa["repositorios"]}
    total = sum(len(x["arquivos"]) for x in linhas)
    out = [f"# {mapa['titulo'][lang]}", "", "> " + mapa["aviso"][lang], "", t["s1"], "", mapa["ambiente"][lang], ""]
    out += [t["cab1"], "| --- | --- | --- | --- | --- |"]
    for f in mapa["funcoes"]:
        colunas = ("funcao", "onde", "quem_escreve", "protege", "quem_le")
        out.append("| " + " | ".join(f[c][lang] for c in colunas) + " |")
    out += ["", mapa["copias"][lang], "", t["s2"], "", mapa["estrutura"][lang], ""]
    for chave in ("dados-brutos", "chiocca-dados-privados"):
        out += [f"**`{chave}`**", "", "```"]
        for p in mapa["estrutura_pastas"][chave]:
            pasta, nota = p["pasta"][lang], p["nota"][lang]
            out.append(f"{pasta:<48} ({nota})" if nota else pasta)
        out += ["```", ""]
    out += [t["s3"], "", mapa["fica_intro"][lang], ""]
    out += [f"- {x[lang]}" for x in mapa["fica"]]
    out += ["", mapa["guardar_intro"][lang], ""]
    out += [f"- {x[lang]}" for x in mapa["guardar"]]
    out += ["", mapa["resto"][lang], "", t["s4"], "", t["cab4"], "| --- | --- | --- |"]
    for m in mapa["mudancas"]:
        out.append(f"| ({m['id']}) {m['mudanca'][lang]} | {m['atualizar'][lang]} | {m['situacao'][lang]} |")
    out += ["", mapa["ordem"][lang], "", t["s5"], ""]
    out += [f"- {x[lang]}" for x in mapa["problemas"]]
    out += ["", t["s6"], "", mapa["indice_intro"][lang].format(n=_n(total, lang)), ""]
    for fid in dict.fromkeys(x["funcao"] for x in linhas):
        daqui = [x for x in linhas if x["funcao"] == fid]
        n = sum(len(x["arquivos"]) for x in daqui)
        titulo = f"### {funcoes[fid]['funcao'][lang]} ({_arquivos(n, lang)})"
        out += [titulo, "", t["cab6"], "| --- | --- | --- | --- |"]
        for x in daqui:
            nomes = ", ".join(f"`{a}`" for a in x["arquivos"])
            out.append(f"| {conjuntos[x['conjunto']]} | {onde[x['repositorio']]} | `{x['pasta']}` | "
                       f"{_arquivos(len(x['arquivos']), lang)}: {nomes} |")  # fmt: skip
        out.append("")
    out += [t["s7"], "", mapa["pastas_intro"][lang], "", t["cab7"], "| --- | --- | --- |"]
    for p in mapa["pastas"]:
        out.append(f"| `{p['padrao']}` | {mapa['lugares'][p['onde']][lang]} | {p['descricao'][lang]} |")
    out += ["", mapa["escritores_intro"][lang].format(n=_n(len(mapa["escritores"]), lang)), ""]
    out.append(", ".join(f"`{m}`" for m in mapa["escritores"]))
    return "\n".join(out) + "\n"


def documentos(raiz: Path = RAIZ) -> dict[str, str]:
    mapa = le(raiz)
    linhas = indice(mapa, le_arquivos_guardados(raiz))
    return {lang: documento(mapa, linhas, lang) for lang in LINGUAS}


def grava_documentos(raiz: Path = RAIZ) -> None:
    for lang, texto in documentos(raiz).items():
        (raiz / DOCUMENTOS[lang]).write_text(texto, encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--documentos", action="store_true", help="regera os documentos do JSON e dos manifestos")
    args = ap.parse_args(argv)
    if args.documentos:
        grava_documentos()
        return 0
    ap.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
