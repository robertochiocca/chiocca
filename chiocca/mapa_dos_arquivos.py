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
- A verificação de fim de sessão (mudança g, `fim_de_sessao`): lista os arquivos das pastas do ambiente que o Git não
  versiona e que não estão guardados numa pasta de função (o SHA-256 de cada um contra os manifestos do `dados-brutos` e
  do `estudo-2-dados` e o inventário dos dados brutos), fora os regeráveis; e, no repositório e nos clones passados com
  `--repositorio`, os arquivos fora do Git, os alterados sem commit e os commits não enviados. Roda antes de cada
  relatório a Roberto, e o relatório diz o resultado; "Nada só no ambiente" é a resposta esperada.
- O regerável (regra de Roberto de 21/12/2026): um arquivo numa pasta regerável do mapa só conta como regerável se o
  SHA-256 dele já saiu igual numa vez em que foi refeito, com a conferência registrada no inventário (`regeravel`, com
  `conferencia`); senão, fica só no ambiente. A conferência é registrada por `--conferir-regeracao CLONE`, depois de
  rodar o comando do regerável num outro clone, com as mesmas entradas: o que sai igual ganha a conferência no
  inventário; o que não sai igual é listado, e o comando sai com erro (é guardado no mesmo dia em que é gerado).

O índice e o teste só leem o Git (os manifestos dos branches, o inventário e o código). A verificação de fim de sessão
calcula o SHA-256 dos arquivos do ambiente sem abrir o conteúdo deles (guardar sem abrir não é ler).

Uso: `python -m chiocca.mapa_dos_arquivos --documentos` (regera os documentos do JSON e dos manifestos),
`python -m chiocca.mapa_dos_arquivos --fim-de-sessao [--repositorio CLONE ...]` (a verificação de fim de sessão) e
`python -m chiocca.mapa_dos_arquivos --conferir-regeracao CLONE` (a conferência dos regeráveis refeitos em CLONE).
"""

from __future__ import annotations

import argparse
import ast
import csv
import hashlib
import io
import json
import re
import subprocess
from collections.abc import Iterable, Mapping, Sequence
from datetime import datetime, timezone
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
    """(repositório, caminho) de cada arquivo guardado, dos manifestos e do inventário, sem repetir. O cadastro
    original que saiu da vista do `estudo-2-dados` (emenda 6 do estudo 2) não conta lá; contam a cópia do privado e o
    que entrou no lugar."""
    out: list[tuple[str, str]] = []
    fora = inventario.movidos(inventario_)  # os originais com dado de pessoa que saíram do branch (BR-19)
    fora_e2 = inventario.fora_da_vista_do_estudo_2(inventario_)
    for linha in dados_brutos:
        privado = _privado(linha.get("onde") or "")
        if not privado and linha["caminho"] in fora:
            continue
        out.append(("chiocca-dados-privados", privado) if privado else ("dados-brutos", linha["caminho"]))
    for pasta, linhas in estudo_2.items():
        for linha in linhas:
            nome = linha["arquivo"]
            if pasta:
                out.append(("estudo-2-dados", f"{pasta}/{nome}"))
            elif inventario.caminho_no_estudo_2(nome) not in fora_e2:
                out.append(("estudo-2-dados", inventario.caminho_no_estudo_2(nome)))
    out += [("estudo-2-dados", c) for c in inventario.entraram_no_estudo_2(inventario_)]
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
# A verificação de fim de sessão (mudança g)

GUARDADO = ("dados-brutos", "estudo-2-dados", "chiocca-dados-privados")  # as situações do inventário que são guarda
VERSIONADO = "git"  # os mesmos bytes versionados no Git (um arquivo vazio, por exemplo): também estão guardados
NADA = "Nada só no ambiente"


def _sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def _git_linhas(raiz: Path, *args: str) -> list[str]:
    r = subprocess.run(["git", "-C", str(raiz), *args], capture_output=True, text=True, check=False)
    if r.returncode != 0:
        raise SystemExit(f"fim de sessão: git {' '.join(args)} falhou em {raiz}: {r.stderr.strip()}")
    return [x for x in r.stdout.splitlines() if x]


def guardados(raiz: Path = RAIZ) -> set[str]:
    """Os SHA-256 de tudo o que está guardado numa pasta de função: os manifestos do `dados-brutos` e do
    `estudo-2-dados` (inclusive as linhas que apontam para o privado), os arquivos do privado no inventário e os
    bytes que o inventário acha versionados no Git."""
    out = set(inventario.guardados(raiz))
    itens = inventario.le_inventario(raiz).get("itens", [])
    out |= {i["sha256"] for i in itens if i.get("situacao") in (*GUARDADO, VERSIONADO)}
    return out


def conferidos(raiz: Path = RAIZ) -> set[str]:
    """Os SHA-256 dos regeráveis com a conferência registrada no inventário (regra de 21/12/2026)."""
    return {i["sha256"] for i in inventario.le_inventario(raiz).get("itens", []) if inventario.conferido(i)}


def arquivos_do_ambiente(mapa: Mapping[str, Any], raiz: Path = RAIZ) -> list[str]:
    """Os arquivos das pastas do ambiente que o Git não versiona, fora das pastas que a verificação deixa de fora."""
    versionados = set(_git_linhas(raiz, "ls-files"))
    fora = {x["padrao"] for x in mapa["fora_da_verificacao"]}
    out: set[str] = set()
    for p in mapa["pastas"]:
        if p["onde"] != "ambiente" or p["padrao"] in fora or not p["padrao"].endswith("/**"):
            continue
        base = raiz / p["padrao"][:-3]
        if base.is_dir():
            out |= {a.relative_to(raiz).as_posix() for a in base.rglob("*") if a.is_file() and not a.is_symlink()}
    return sorted(a for a in out if a not in versionados)


def classifica_o_ambiente(
    shas: Mapping[str, str], guardado: Iterable[str], regeraveis: Iterable[str], conferido: Iterable[str]
) -> dict[str, list[str]]:
    """Cada arquivo do ambiente (caminho -> SHA-256): guardado (o SHA-256 está numa pasta de função), regerável (numa
    pasta regerável do mapa, não guardado, e com o SHA-256 já refeito igual, com a conferência registrada) ou só no
    ambiente. Um arquivo numa pasta regerável sem a conferência do seu SHA-256 fica só no ambiente (21/12/2026)."""
    guardado, regeraveis, conferido = set(guardado), list(regeraveis), set(conferido)
    out: dict[str, list[str]] = {"guardados": [], "regeraveis": [], "so_no_ambiente": []}
    for caminho, sha in sorted(shas.items()):
        if sha in guardado:
            out["guardados"].append(caminho)
        elif sha in conferido and any(_cobre(r, caminho) for r in regeraveis):
            out["regeraveis"].append(caminho)
        else:
            out["so_no_ambiente"].append(caminho)
    return out


def nao_enviados(raiz: Path, ref: str = "HEAD") -> list[str]:
    """Os commits de `ref` que não estão em nenhum branch remoto."""
    return _git_linhas(raiz, "rev-list", ref, "--not", "--remotes")


def pendencias_do_git(raiz: Path, levados: Iterable[str] = ()) -> list[str]:
    """No clone `raiz`: os arquivos fora do Git (e fora do .gitignore), os alterados sem commit e os commits que não
    estão em nenhum branch remoto, fora os `levados` pelo envio em curso (scripts/envia.sh)."""
    levados = set(levados)
    nome = raiz.name
    out = [f"{nome}: {x[3:]} (fora do Git)" for x in _git_linhas(raiz, "status", "--porcelain", "-uall")
           if x.startswith("??")]  # fmt: skip
    out += [f"{nome}: {x[3:]} (alterado sem commit)" for x in _git_linhas(raiz, "status", "--porcelain")
            if not x.startswith("??")]  # fmt: skip
    out += [f"{nome}: commit {c[:7]} não enviado" for c in nao_enviados(raiz) if c not in levados]
    return out


def fim_de_sessao(raiz: Path = RAIZ, repositorios: Sequence[Path] = (), envio: str | None = None) -> tuple[str, bool]:
    """O texto da verificação e se não há nada só no ambiente. Com `envio` (scripts/envia.sh, decisão de Roberto de
    21/12/2026), não contam como pendência o commit enviado (e o que ele tem por baixo, ainda não enviado) nem os
    commits ainda não enviados dos `repositorios`, que o mesmo envio leva antes dele."""
    mapa = le(raiz)
    arquivos = arquivos_do_ambiente(mapa, raiz)
    shas = {a: _sha256(raiz / a) for a in arquivos}
    c = classifica_o_ambiente(shas, guardados(raiz), [r["padrao"] for r in mapa["regeraveis"]], conferidos(raiz))
    levados = {r: nao_enviados(r) for r in repositorios} if envio else {}
    if envio:
        levados[raiz] = nao_enviados(raiz, envio)
    pendencias = [x for r in (raiz, *repositorios) for x in pendencias_do_git(r, levados.get(r, ()))]
    bytes_ = sum((raiz / a).stat().st_size for a in arquivos)
    linhas = [
        "Verificação de fim de sessão (mudança g do mapa dos arquivos)",
        f"arquivos nas pastas do ambiente, fora do Git: {len(arquivos)} ({bytes_} bytes)",
        f"guardados numa pasta de função (o mesmo SHA-256): {len(c['guardados'])}",
        f"regeráveis, já refeitos com o mesmo SHA-256 (conferência no inventário): {len(c['regeraveis'])}",
        f"só no ambiente: {len(c['so_no_ambiente'])}",
    ]
    linhas += [f"  {a} ({(raiz / a).stat().st_size} bytes, SHA-256 {shas[a][:12]}…)" for a in c["so_no_ambiente"]]
    linhas.append(f"pendências do Git: {len(pendencias)}")
    linhas += [f"  {x}" for x in pendencias]
    if envio:
        no_envio = [f"{r.name}: commit {s[:7]}" for r, lista in levados.items() for s in lista]
        linhas.append(f"no mesmo envio (scripts/envia.sh), ainda não enviados: {len(no_envio)}")
        linhas += [f"  {x}" for x in no_envio]
    nada = not c["so_no_ambiente"] and not pendencias
    total = len(c["so_no_ambiente"]) + len(pendencias)
    linhas.append(NADA if nada else f"{total} itens só no ambiente")
    return "\n".join(linhas), nada


def _regeravel_de(caminho: str, mapa: Mapping[str, Any]) -> Mapping[str, Any] | None:
    daqui = [r for r in mapa["regeraveis"] if _cobre(r["padrao"], caminho)]
    return daqui[0] if len(daqui) == 1 else None


def conferencia_da_regeracao(
    raiz: Path, refeito: Path, hoje: str | None = None
) -> tuple[list[dict[str, Any]], list[str]]:
    """Compara cada arquivo das pastas regeráveis do ambiente, ainda não guardado nem conferido, com o mesmo caminho em
    `refeito`, um outro clone em que o comando do regerável rodou com as mesmas entradas. Devolve os itens novos do
    inventário (os que saíram iguais, com a conferência) e os problemas (os que não saíram iguais ou faltam)."""
    mapa = le(raiz)
    dia = hoje or datetime.now(timezone.utc).date().isoformat()
    commit = _git_linhas(refeito, "rev-parse", "HEAD")[0]
    ja = guardados(raiz) | conferidos(raiz)
    no_inventario = {i["sha256"] for i in inventario.le_inventario(raiz).get("itens", [])}
    novos: list[dict[str, Any]] = []
    problemas: list[str] = []
    for caminho in arquivos_do_ambiente(mapa, raiz):
        r = _regeravel_de(caminho, mapa)
        if r is None:
            continue
        sha = _sha256(raiz / caminho)
        if sha in ja:
            continue
        outro = refeito / caminho
        if not outro.is_file():
            problemas.append(f"{caminho}: não foi refeito em {refeito}")
            continue
        if _sha256(outro) != sha:
            problemas.append(f"{caminho}: refeito com outro SHA-256; guardar no mesmo dia em que é gerado")
            continue
        if sha in no_inventario or any(n["sha256"] == sha for n in novos):
            problemas.append(f"{caminho}: o SHA-256 já está no inventário com outra situação; mude a linha à mão")
            continue
        novos.append({
            "sha256": sha, "citado_em": [], "situacao": "regeravel", "tipo": "gerado", "arquivo": caminho,
            "baixado_em": "",
            "afeta": {"pt": f"Arquivo regerável de `{r['padrao']}`, gerado {r['descricao']['pt']}.",
                      "en": f"Regenerable file of `{r['padrao']}`, generated {r['descricao']['en']}."},
            "conferencia": {"arquivo": caminho, "comando": r["comando"], "refeito_em": dia, "commit": commit,
                            "mesmo_sha256": True},
        })  # fmt: skip
    return novos, problemas


def registra_conferencia(raiz: Path, novos: Sequence[Mapping[str, Any]]) -> None:
    """Põe os regeráveis conferidos no inventário e regera os documentos dele e do mapa."""
    inv = inventario.le_inventario(raiz)
    citados = inventario.citados(raiz)
    itens = [*inv["itens"], *({**n, "citado_em": citados.get(n["sha256"], [])} for n in novos)]
    inv["itens"] = sorted(itens, key=lambda i: str(i["sha256"]))
    (raiz / inventario.JSON).write_text(json.dumps(inv, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    inventario.grava_documentos(raiz)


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
        "s8": "## 8. A verificação de fim de sessão (mudança g)",
        "cab8": "| Pasta ou arquivo regerável | Comando | De quê | Conferência de 21/12/2026 |",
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
        "s8": "## 8. The end-of-session check (change g)",
        "cab8": "| Regenerable folder or file | Command | From what | Check of 2026-12-21 |",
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
    out += ["", t["s8"], "", mapa["fim_de_sessao_intro"][lang], "", t["cab8"], "| --- | --- | --- | --- |"]
    for r in mapa["regeraveis"]:
        out.append(f"| `{r['padrao']}` | `{r['comando']}` | {r['descricao'][lang]} | {r['conferencia'][lang]} |")
    out += ["", mapa["fora_intro"][lang], ""]
    out += [f"- `{x['padrao']}`: {x['por_que'][lang]}" for x in mapa["fora_da_verificacao"]]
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
    ap.add_argument("--fim-de-sessao", action="store_true", help="a verificação de fim de sessão (mudança g)")
    ap.add_argument("--repositorio", action="append", type=Path, default=[], help="outro clone a conferir no Git")
    ap.add_argument("--envio", metavar="SHA", help="no envio (scripts/envia.sh): o que ele leva não é pendência")
    ap.add_argument("--conferir-regeracao", type=Path, metavar="CLONE",
                    help="compara os regeráveis do ambiente com os refeitos em CLONE e registra os iguais")  # fmt: skip
    args = ap.parse_args(argv)
    if args.conferir_regeracao:
        novos, problemas = conferencia_da_regeracao(RAIZ, args.conferir_regeracao)
        if novos:
            registra_conferencia(RAIZ, novos)
        for n in novos:
            print(f"igual: {n['arquivo']} (SHA-256 {n['sha256'][:12]}…); conferência registrada no inventário")
        for x in problemas:
            print(f"não igual: {x}")
        return 1 if problemas else 0
    if args.documentos:
        grava_documentos()
        return 0
    if args.fim_de_sessao:
        texto, nada = fim_de_sessao(RAIZ, args.repositorio, args.envio)
        print(texto)
        return 0 if nada else 1
    ap.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
