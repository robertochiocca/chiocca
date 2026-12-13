"""Monta o branch gh-pages com a demonstração estática (pedido de 10/11/2026): só o site exportado, um `.nojekyll`
na raiz (sem ele, o GitHub Pages ignora a pasta `_next`) e um `manifesto.json` com o commit de origem, os comandos
usados, a data e o hash (SHA-256) de cada arquivo.

O gh-pages é um branch gerado: é a única exceção à regra de nenhum PDF no Git (docs/contratos.md, seção 7). A
primeira montagem cria o branch órfão; as seguintes entram como commits normais, sem force push.

O mapa do dinheiro (mudança 5, aprovado por Roberto para o site oficial em 09/12/2026) entra no site pelo mesmo
caminho: os JSON de `mapa/` são gerados do armazém da mudança 5 para as companhias do `indice.json` da demonstração,
em `web/public/mapa/`, com o `mapa/manifesto.json` de SHA-256; a montagem confere esse manifesto (nenhum arquivo
sobra nem falta, cada SHA-256 confere e as companhias são as do índice) e o registra no manifesto da raiz (`mapa`).

Uso, da raiz do repositório, com a árvore limpa no commit de origem e uma cópia de trabalho do gh-pages em DESTINO
(`git worktree add DESTINO gh-pages`, ou `git worktree add --orphan -b gh-pages DESTINO` na primeira vez):

    python -m chiocca.v2.demonstracao_estatica --processos 4
    python -m chiocca.v2.mapa_do_dinheiro site web/public/demo/indice.json web/public/mapa
    cd web && NEXT_PUBLIC_BASE_PATH=/chiocca npm run build:estatico
    npm run -s varrer:demo > ../varredura.json && cd ..
    python -m chiocca.v2.gh_pages DESTINO --varredura varredura.json

Depois, em DESTINO: git add -A, git commit e git push (sem --force).

Com a demonstração já publicada, sem regenerar nada (pedido de 24/11/2026): copie a pasta `demo/` do gh-pages atual
para `web/public/demo/`, construa e varra o site como acima e passe `--demonstracao-publicada`. Antes de trocar o
conteúdo de DESTINO, a montagem confere que cada arquivo de `demo/` do site novo é idêntico, byte a byte (SHA-256), ao
publicado, e que não sobra nem falta nenhum; o manifesto registra o commit do gh-pages de onde a demonstração veio e o
commit que a gerou (`demonstracao_publicada`), e os comandos dessa rota (`COMANDOS_PUBLICADA`).

    cp -a DESTINO/demo web/public/demo
    python -m chiocca.v2.mapa_do_dinheiro site web/public/demo/indice.json web/public/mapa
    cd web && NEXT_PUBLIC_BASE_PATH=/chiocca npm run build:estatico
    npm run -s varrer:demo > VARREDURA && cd ..
    python -m chiocca.v2.gh_pages DESTINO --varredura VARREDURA --demonstracao-publicada

Com a demonstração já publicada e os PDFs regerados dos JSON publicados (decisão de Roberto de 01/12/2026, para levar
ao site a mudança do PDF do BR-02 sem regenerar as investigações): depois de copiar a pasta `demo/`, regere os PDFs
com o código do commit de origem e passe também `--pdfs-regerados`. A montagem confere que todo arquivo que não é PDF
continua idêntico ao publicado, que não sobra nem falta nenhum e que cada PDF é exatamente o que o código gera do JSON
ao lado dele; o manifesto registra quantos PDFs foram regerados e quantos mudaram (`COMANDOS_PDFS`).

    cp -a DESTINO/demo web/public/demo
    python -m chiocca.v2.gh_pages regerar-pdfs web/public/demo
    python -m chiocca.v2.mapa_do_dinheiro site web/public/demo/indice.json web/public/mapa
    cd web && NEXT_PUBLIC_BASE_PATH=/chiocca npm run build:estatico
    npm run -s varrer:demo > VARREDURA && cd ..
    python -m chiocca.v2.gh_pages DESTINO --varredura VARREDURA --demonstracao-publicada --pdfs-regerados
"""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from chiocca import base

BASE_PATH = "/chiocca"  # o repositório chiocca (antes Chiocca-System-), decisão de 23/11/2026
SITE = base.RAIZ / "web" / "out"
MAPA = "python -m chiocca.v2.mapa_do_dinheiro site web/public/demo/indice.json web/public/mapa"
COMANDOS = [
    "python -m chiocca.v2.demonstracao_estatica --processos 4",
    MAPA,
    f"cd web && NEXT_PUBLIC_BASE_PATH={BASE_PATH} npm run build:estatico",
    "cd web && npm run -s varrer:demo",
    "python -m chiocca.v2.gh_pages DESTINO --varredura varredura.json",
]
COMANDOS_PUBLICADA = [
    "cp -a DESTINO/demo web/public/demo",
    MAPA,
    f"cd web && NEXT_PUBLIC_BASE_PATH={BASE_PATH} npm run build:estatico",
    "cd web && npm run -s varrer:demo",
    "python -m chiocca.v2.gh_pages DESTINO --varredura varredura.json --demonstracao-publicada",
]
COMANDOS_PDFS = [
    "cp -a DESTINO/demo web/public/demo",
    "python -m chiocca.v2.gh_pages regerar-pdfs web/public/demo",
    MAPA,
    f"cd web && NEXT_PUBLIC_BASE_PATH={BASE_PATH} npm run build:estatico",
    "cd web && npm run -s varrer:demo",
    "python -m chiocca.v2.gh_pages DESTINO --varredura varredura.json --demonstracao-publicada --pdfs-regerados",
]
MANIFESTO = "manifesto.json"
PDF_DE_INVESTIGACAO = "demo/investigacoes/"  # os PDFs regeráveis: {lang}.pdf ao lado de {lang}.json


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=base.RAIZ, check=True, capture_output=True, text=True).stdout.strip()


def _sha256(caminho: Path) -> str:
    h = hashlib.sha256()
    with caminho.open("rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def conferir_site(site: Path, base_path: str = BASE_PATH) -> dict[str, Any]:
    """O site exportado tem de ter a demonstração e ter sido construído para a subpasta do GitHub Pages."""
    indice, demo = site / "index.html", site / "demo" / "manifesto.json"
    if not indice.exists() or not demo.exists():
        raise SystemExit(f"falta o site exportado com a demonstração em {site}: gere e construa antes (veja o uso)")
    if f'"{base_path}/_next/' not in indice.read_text(encoding="utf-8"):
        raise SystemExit(f"o site não foi construído com NEXT_PUBLIC_BASE_PATH={base_path}")
    manifesto: dict[str, Any] = json.loads(demo.read_text(encoding="utf-8"))
    return manifesto


def conferir_mapa(site: Path) -> dict[str, Any]:
    """Os JSON do mapa do dinheiro (`mapa/`) com o manifesto de SHA-256 gerado por `chiocca.v2.mapa_do_dinheiro site`:
    nenhum arquivo sobra nem falta, cada SHA-256 confere, as companhias são as do `indice.json` da demonstração e o
    índice é o mesmo do qual o mapa foi gerado."""
    pasta = site / "mapa"
    if not (pasta / MANIFESTO).exists():
        raise SystemExit(f"falta o mapa do dinheiro com o manifesto em {pasta}: gere antes do build (veja o uso)")
    manifesto: dict[str, Any] = json.loads((pasta / MANIFESTO).read_text(encoding="utf-8"))
    no_site = {p.name: _sha256(p) for p in sorted(pasta.iterdir()) if p.is_file() and p.name != MANIFESTO}
    if no_site != manifesto["arquivos"]:
        lista = manifesto["arquivos"]
        diferentes = sorted(
            set(no_site) ^ set(lista) | {a for a in set(no_site) & set(lista) if no_site[a] != lista[a]}
        )
        raise SystemExit(f"o mapa do site não confere com o manifesto: {len(diferentes)} arquivos {diferentes[:5]}")
    indice = site / "demo" / "indice.json"
    empresas = {f"{e['cd_cvm']}.json" for e in json.loads(indice.read_text(encoding="utf-8"))["empresas"]}
    if set(no_site) != empresas or manifesto["indice_sha256"] != _sha256(indice):
        raise SystemExit("o mapa do site não é o das companhias do índice da demonstração")
    return {"companhias": manifesto["companhias"], "empresas_anos_com_mapa": manifesto["empresas_anos_com_mapa"],
            "armazem": manifesto["armazem"], "manifesto_sha256": _sha256(pasta / MANIFESTO),
            "bytes": sum((pasta / a).stat().st_size for a in no_site)}  # fmt: skip


def conferir_varredura(varredura: dict[str, Any], demo: dict[str, Any], base_path: str = BASE_PATH) -> dict[str, Any]:
    """A varredura (npm run varrer:demo) tem de ter rodado no mesmo site, debaixo da subpasta, sem nenhum problema."""
    if varredura.get("problemas") or varredura.get("prefixo") != base_path:
        raise SystemExit(
            f"varredura com problema ou em outro prefixo: {json.dumps(varredura, ensure_ascii=False)[:500]}"
        )
    if varredura.get("investigacoes_abertas") != 2 * demo["investigacoes"]:  # as duas línguas
        raise SystemExit("a varredura não abriu todas as investigações da demonstração")
    if "mapas_desenhados" not in varredura:  # a varredura de antes do mapa do dinheiro no site oficial (09/12/2026)
        raise SystemExit("a varredura não conferiu o mapa do dinheiro: rode a de agora (npm run varrer:demo)")
    chaves = ("prefixo", "empresas", "investigacoes_abertas", "com_aviso_de_diferenca", "mapas_desenhados",
              "links_do_mapa_nas_empresas")  # fmt: skip
    return {k: varredura[k] for k in chaves}


def hashes_da_demo(raiz: Path) -> dict[str, str]:
    """SHA-256 de cada arquivo da pasta `demo/` de um site (caminho relativo à raiz do site)."""
    return {p.relative_to(raiz).as_posix(): _sha256(p) for p in sorted((raiz / "demo").rglob("*")) if p.is_file()}


def _regeravel(nome: str, raiz: Path) -> bool:
    """Um PDF de investigação com o JSON da mesma língua ao lado (só esses podem ser regerados)."""
    return (
        nome.startswith(PDF_DE_INVESTIGACAO) and nome.endswith(".pdf") and (raiz / nome).with_suffix(".json").exists()
    )


def _pdf_do_json(caminho_pdf: Path) -> bytes:
    from chiocca.v2 import pdf_investigacao

    return pdf_investigacao.gerar(json.loads(caminho_pdf.with_suffix(".json").read_text(encoding="utf-8")))


def regerar_pdfs(demo: Path) -> dict[str, int]:
    """Regera cada PDF de investigação de `demo` do JSON ao lado dele, com o código deste commit; nada mais muda."""
    pdfs = sorted(p for p in (demo / "investigacoes").rglob("*.pdf") if p.with_suffix(".json").exists())
    mudaram = 0
    for p in pdfs:
        novo = _pdf_do_json(p)
        if novo != p.read_bytes():
            p.write_bytes(novo)
            mudaram += 1
    return {"pdfs": len(pdfs), "mudaram": mudaram}


def conferir_demonstracao_publicada(
    site: Path, destino: Path, commit_publicado: str, pdfs_regerados: bool = False
) -> dict[str, Any]:
    """A pasta `demo/` do site novo tem de ser idêntica, byte a byte, à publicada em `destino` (antes da troca). Com
    `pdfs_regerados`, os PDFs de investigação podem mudar, mas cada um tem de ser o que o código gera do JSON ao lado
    dele, e todo o resto continua idêntico."""
    antes, depois = hashes_da_demo(destino), hashes_da_demo(site)
    diferentes = sorted(set(antes) ^ set(depois) | {a for a in set(antes) & set(depois) if antes[a] != depois[a]})
    regerados = {"pdfs": 0, "mudaram": 0}
    if pdfs_regerados and antes and set(antes) == set(depois):
        regeraveis = [a for a in depois if _regeravel(a, site)]
        errados = [a for a in regeraveis if (site / a).read_bytes() != _pdf_do_json(site / a)]
        if errados:
            raise SystemExit(f"PDFs que não são o que o código gera do JSON: {len(errados)} {errados[:5]}")
        diferentes = [a for a in diferentes if a not in set(regeraveis)]
        regerados = {"pdfs": len(regeraveis), "mudaram": sum(antes[a] != depois[a] for a in regeraveis)}
    if not antes or diferentes:
        raise SystemExit(
            f"a demonstração do site não é a publicada: {len(diferentes)} arquivos diferem {diferentes[:5]}"
        )
    anterior = json.loads((destino / MANIFESTO).read_text(encoding="utf-8")) if (destino / MANIFESTO).exists() else {}
    # O commit que gerou a demonstração: se a montagem anterior já a reaproveitou, é o que ela registrou, não o
    # commit do site anterior (correção de 30/11/2026).
    reaproveitada_antes = anterior.get("demonstracao_publicada", {}).get("gerada_do_commit")
    gerada = reaproveitada_antes or anterior.get("origem", {}).get("commit")
    out = {"gh_pages_commit": commit_publicado, "gerada_do_commit": gerada,
           "arquivos_identicos": len(antes) - regerados["mudaram"],
           "bytes": sum((site / a).stat().st_size for a in antes)}  # fmt: skip
    if pdfs_regerados:
        out["pdfs_regerados"] = regerados
    return out


def montar(site: Path, destino: Path, origem: dict[str, str], data: str, varredura: dict[str, Any],
           publicada: str | None = None, pdfs_regerados: bool = False) -> dict[str, Any]:  # fmt: skip
    """Troca o conteúdo de `destino` (menos o .git) pelo site, com o .nojekyll e o manifesto; devolve o manifesto. Com
    `publicada` (o commit do gh-pages em `destino`), a demonstração tem de ser a já publicada, byte a byte, salvo os
    PDFs regerados do JSON, com `pdfs_regerados`. O mapa do dinheiro tem de conferir com o próprio manifesto."""
    if pdfs_regerados and not publicada:
        raise SystemExit("--pdfs-regerados só vale com --demonstracao-publicada")
    demo = conferir_site(site)
    resumo_varredura = conferir_varredura(varredura, demo)
    reaproveitada = conferir_demonstracao_publicada(site, destino, publicada, pdfs_regerados) if publicada else None
    mapa = conferir_mapa(site)
    for item in destino.iterdir():
        if item.name == ".git":
            continue
        shutil.rmtree(item) if item.is_dir() else item.unlink()
    shutil.copytree(site, destino, dirs_exist_ok=True)
    (destino / ".nojekyll").write_bytes(b"")
    caminhos = [p for p in sorted(destino.rglob("*")) if p.is_file() and ".git" not in p.relative_to(destino).parts]
    arquivos = {p.relative_to(destino).as_posix(): _sha256(p) for p in caminhos}  # o manifesto da raiz ainda não existe
    manifesto = {
        "gerado_por": "python -m chiocca.v2.gh_pages",
        "origem": origem,
        "comandos": COMANDOS_PDFS if pdfs_regerados else COMANDOS_PUBLICADA if reaproveitada else COMANDOS,
        "data": data,
        "base_path": BASE_PATH,
        "demonstracao": {k: demo[k] for k in ("empresas", "investigacoes", "arquivos", "bytes", "segundos")},
        "mapa": mapa,
        "varredura": resumo_varredura,
        **({"demonstracao_publicada": reaproveitada} if reaproveitada else {}),
        "total": {"arquivos": len(arquivos), "bytes": sum((destino / a).stat().st_size for a in arquivos)},
        "arquivos": arquivos,
    }
    (destino / MANIFESTO).write_text(json.dumps(manifesto, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return manifesto


def main(argv: list[str]) -> None:
    if argv[:1] == ["regerar-pdfs"] and len(argv) == 2:
        print(json.dumps(regerar_pdfs(Path(argv[1])), ensure_ascii=False))
        return
    if not argv or argv[0].startswith("-") or "--varredura" not in argv:
        raise SystemExit(__doc__)
    destino = Path(argv[0])
    if not (destino / ".git").exists():
        raise SystemExit(f"{destino} não é uma cópia de trabalho do gh-pages (git worktree)")
    if _git("status", "--porcelain"):
        raise SystemExit("a árvore tem mudanças: a demonstração sai de um commit, com a árvore limpa")
    varredura = json.loads(Path(argv[argv.index("--varredura") + 1]).read_text(encoding="utf-8"))
    origem = {"repositorio": "robertochiocca/chiocca", "branch": _git("rev-parse", "--abbrev-ref", "HEAD"),
              "commit": _git("rev-parse", "HEAD")}  # fmt: skip
    data = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    publicada = None
    if "--demonstracao-publicada" in argv:
        publicada = subprocess.run(["git", "rev-parse", "HEAD"], cwd=destino, check=True, capture_output=True,
                                   text=True).stdout.strip()  # fmt: skip
    m = montar(SITE, destino, origem, data, varredura, publicada, "--pdfs-regerados" in argv)
    print(json.dumps({k: v for k, v in m.items() if k != "arquivos"}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
