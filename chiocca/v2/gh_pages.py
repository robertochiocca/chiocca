"""Monta o branch gh-pages com a demonstração estática (pedido de 10/11/2026): só o site exportado, um `.nojekyll`
na raiz (sem ele, o GitHub Pages ignora a pasta `_next`) e um `manifesto.json` com o commit de origem, os comandos
usados, a data e o hash (SHA-256) de cada arquivo.

O gh-pages é um branch gerado: é a única exceção à regra de nenhum PDF no Git (docs/contratos.md, seção 7). A
primeira montagem cria o branch órfão; as seguintes entram como commits normais, sem force push.

O mapa do dinheiro (mudança 5, aprovado por Roberto para o site oficial em 09/12/2026) entra no site pelo mesmo
caminho: os JSON de `mapa/` são gerados do armazém da mudança 5 para as companhias do `indice.json` da demonstração,
em `web/public/mapa/`, com o `mapa/manifesto.json` de SHA-256; a montagem confere esse manifesto (nenhum arquivo
sobra nem falta, cada SHA-256 confere e as companhias são as do índice) e o registra no manifesto da raiz (`mapa`).

**A trava do CI (decisão de Roberto de 25/12/2026):** o site oficial só é montado a partir de um commit com todos os
jobs do CI verdes no GitHub (`JOBS_DO_CI`, os de `.github/workflows/ci.yml`). Se algum falhou, não rodou ou ainda não
terminou, a montagem para antes de tocar em DESTINO e diz qual. Não há opção para pular a conferência. O manifesto da
raiz registra o resultado (`ci`).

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

Com a demonstração já publicada e as fontes citadas (decisão de Roberto de 22/12/2026, opção a do BR-19): o endereço
da fonte de um caso que traz nome de pessoa saiu do gabarito, que passou a citar o processo pelo número e pela data;
depois de copiar a pasta `demo/`, `citar-fontes` troca no `indice.json` só a fonte desses casos (a publicada é um
endereço e a do gabarito não é) pela citação do gabarito, e passe também `--fontes-citadas`. A montagem confere que o
`indice.json` é exatamente o publicado com essas trocas, e nada mais, que todo o resto de `demo/` continua idêntico e
que não sobra nem falta nenhum arquivo; o manifesto registra os casos trocados e o SHA-256 do índice antes e depois
(`COMANDOS_FONTES`). O site mostra a citação como texto, sem link (`web/lib/fonte.mjs`).

    cp -a DESTINO/demo web/public/demo
    python -m chiocca.v2.gh_pages citar-fontes web/public/demo
    python -m chiocca.v2.mapa_do_dinheiro site web/public/demo/indice.json web/public/mapa
    cd web && NEXT_PUBLIC_BASE_PATH=/chiocca npm run build:estatico
    npm run -s varrer:demo > VARREDURA && cd ..
    python -m chiocca.v2.gh_pages DESTINO --varredura VARREDURA --demonstracao-publicada --fontes-citadas

A citação traz só o processo pelo número e a data do julgamento (decisão de Roberto de 23/12/2026), no
formato `CITACAO` (o mesmo de `web/lib/fonte.mjs`), que o site mostra na língua da página; `citar-fontes` também troca
uma citação publicada que não é a do gabarito e recusa uma citação do gabarito fora desse formato. Com
`--total-corrigido` (mesma decisão), o `demo/manifesto.json` pode mudar só no total de bytes (`bytes`, desatualizado
desde a regeração dos PDFs de 01/12/2026), que tem de ser a soma dos tamanhos dos outros arquivos de `demo/`, como o
gerador conta; `corrigir-total` grava esse total depois das trocas do índice, e o manifesto da raiz registra o total
antes e depois (`comandos_da_rota`).

    cp -a DESTINO/demo web/public/demo
    python -m chiocca.v2.gh_pages citar-fontes web/public/demo
    python -m chiocca.v2.gh_pages corrigir-total web/public/demo
    python -m chiocca.v2.mapa_do_dinheiro site web/public/demo/indice.json web/public/mapa
    cd web && NEXT_PUBLIC_BASE_PATH=/chiocca npm run build:estatico
    npm run -s varrer:demo > VARREDURA && cd ..
    python -m chiocca.v2.gh_pages DESTINO --varredura VARREDURA --demonstracao-publicada --fontes-citadas \
        --total-corrigido

Com a demonstração já publicada e a página "Estado do Chiocca" (decisões de Roberto de 24/12/2026): o selo de cada
regra fica num arquivo próprio da demonstração, `demo/estado-do-chiocca.json`, sem mudar os 534 JSON nem os PDFs
(decisão 5). Depois de copiar a pasta `demo/`, `acrescentar-estado` grava esse arquivo, igual ao que a rota
`/api/v1/estado-do-chiocca` devolve, e conta-o no `demo/manifesto.json` (`arquivos` mais um e o total de bytes), e
passe `--estado-novo`. A montagem confere que o único arquivo novo é esse, igual ao da rota, que o manifesto da
demonstração é o publicado só com essa contagem e que todo o resto de `demo/` continua idêntico; o manifesto da raiz
registra o SHA-256 do arquivo novo e a contagem antes e depois.
    cp -a DESTINO/demo web/public/demo
    python -m chiocca.v2.gh_pages acrescentar-estado web/public/demo
    python -m chiocca.v2.mapa_do_dinheiro site web/public/demo/indice.json web/public/mapa
    cd web && NEXT_PUBLIC_BASE_PATH=/chiocca npm run build:estatico
    npm run -s varrer:demo > VARREDURA && cd ..
    python -m chiocca.v2.gh_pages DESTINO --varredura VARREDURA --demonstracao-publicada --estado-novo

Com a página "Estado do Chiocca" já publicada e números novos na rota (25/12/2026): `trocar-estado` troca o
`demo/estado-do-chiocca.json` publicado pelo que a rota devolve agora e o total de bytes no `demo/manifesto.json`, e
passe `--estado-trocado`. A montagem confere que só esses dois arquivos de `demo/` mudaram, e que são exatamente
esses; o manifesto da raiz registra o SHA-256 do arquivo e o total de bytes antes e depois. O mapa do dinheiro também
é o já publicado, copiado: a montagem confere que ele é idêntico, byte a byte.
    cp -a DESTINO/demo DESTINO/mapa web/public/
    python -m chiocca.v2.gh_pages trocar-estado web/public/demo
    cd web && NEXT_PUBLIC_BASE_PATH=/chiocca npm run build:estatico
    npm run -s varrer:demo > VARREDURA && cd ..
    python -m chiocca.v2.gh_pages DESTINO --varredura VARREDURA --demonstracao-publicada --estado-trocado

Com a demonstração já publicada e páginas novas ou mudadas (a autópsia da Americanas como página do site e as frases
novas do estado, decisões de Roberto de 25/12/2026): `trocar-paginas` grava cada arquivo de página da demonstração
(`PAGINAS`) como a rota o devolve agora, novo ou trocado, e conta-os no `demo/manifesto.json`, e passe
`--paginas-trocadas`. A montagem confere que só esses arquivos mudaram, que cada um é o da rota e que o manifesto da
demonstração muda só na contagem e no total de bytes; o manifesto da raiz registra o SHA-256 de cada um antes e depois.
O mapa do dinheiro é o já publicado, copiado.
    cp -a DESTINO/demo DESTINO/mapa web/public/
    python -m chiocca.v2.gh_pages trocar-paginas web/public/demo
    cd web && NEXT_PUBLIC_BASE_PATH=/chiocca npm run build:estatico
    npm run -s varrer:demo > VARREDURA && cd ..
    python -m chiocca.v2.gh_pages DESTINO --varredura VARREDURA --demonstracao-publicada --paginas-trocadas
"""

from __future__ import annotations

import copy
import hashlib
import json
import re
import shutil
import subprocess
import sys
from collections.abc import Callable
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from chiocca import base

BASE_PATH = "/chiocca"  # o repositório chiocca (antes Chiocca-System-), decisão de 23/11/2026
REPOSITORIO = "robertochiocca/chiocca"
JOBS_DO_CI = ("auditoria-python", "demo", "python (3.12)", "python (3.13)", "web")  # os de .github/workflows/ci.yml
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
COMANDOS_FONTES = [
    "cp -a DESTINO/demo web/public/demo",
    "python -m chiocca.v2.gh_pages citar-fontes web/public/demo",
    MAPA,
    f"cd web && NEXT_PUBLIC_BASE_PATH={BASE_PATH} npm run build:estatico",
    "cd web && npm run -s varrer:demo",
    "python -m chiocca.v2.gh_pages DESTINO --varredura varredura.json --demonstracao-publicada --fontes-citadas",
]
CITAR_FONTES = "python -m chiocca.v2.gh_pages citar-fontes web/public/demo"
CORRIGIR_TOTAL = "python -m chiocca.v2.gh_pages corrigir-total web/public/demo"
ACRESCENTAR_ESTADO = "python -m chiocca.v2.gh_pages acrescentar-estado web/public/demo"
TROCAR_ESTADO = "python -m chiocca.v2.gh_pages trocar-estado web/public/demo"
TROCAR_PAGINAS = "python -m chiocca.v2.gh_pages trocar-paginas web/public/demo"
MANIFESTO = "manifesto.json"
INDICE_DA_DEMO = "demo/indice.json"
MANIFESTO_DA_DEMO = "demo/manifesto.json"
ESTADO = "estado-do-chiocca.json"  # o mesmo de chiocca.v2.demonstracao_estatica
AUTOPSIA = "autopsia-da-americanas.json"  # o mesmo de chiocca.v2.demonstracao_estatica
ESTADO_DA_DEMO = f"demo/{ESTADO}"
ENDERECO = re.compile(r"https?://\S+")  # o mesmo de web/lib/fonte.mjs
CITACAO = re.compile(r"(PAS CVM \S.*), julgado em (\d{2})/(\d{2})/(\d{4})")  # o mesmo de web/lib/fonte.mjs
PDF_DE_INVESTIGACAO = "demo/investigacoes/"  # os PDFs regeráveis: {lang}.pdf ao lado de {lang}.json


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=base.RAIZ, check=True, capture_output=True, text=True).stdout.strip()


def le_o_ci(commit: str) -> list[dict[str, str]]:
    """Os jobs do commit no GitHub (nome, status e conclusão), como o relatório automático da sessão os lê."""
    from chiocca.relatorio_de_sessao import ci_do_github

    return ci_do_github(REPOSITORIO)(commit)


def conferir_ci(commit: str, le: Callable[[str], list[dict[str, str]]] | None = None) -> dict[str, str]:
    """Todos os jobs do CI do commit terminados e verdes; senão, para. Se o CI rodou mais de uma vez no mesmo commit,
    ele tem de estar verde em todas. Os jobs dos outros workflows (o manual, a checagem mensal) não são do CI."""
    jobs, problemas = (le or le_o_ci)(commit), []
    for nome in JOBS_DO_CI:
        dele = [j for j in jobs if j["nome"] == nome]
        ruins = {
            j["conclusao"] if j["status"] == "completed" else "ainda não terminou"
            for j in dele
            if (j["status"], j["conclusao"]) != ("completed", "success")
        }
        if not dele or ruins:
            problemas.append(f"{nome}: {', '.join(sorted(ruins)) or 'não rodou'}")
    if problemas:
        raise SystemExit(f"o CI do commit {commit[:7]} não está todo verde; o site oficial não é montado: "
                         + "; ".join(problemas))  # fmt: skip
    return dict.fromkeys(JOBS_DO_CI, "success")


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


def hashes_da_demo(raiz: Path, pasta: str = "demo") -> dict[str, str]:
    """SHA-256 de cada arquivo da pasta `demo/` (ou de outra, como `mapa/`) de um site (caminho relativo à raiz)."""
    return {p.relative_to(raiz).as_posix(): _sha256(p) for p in sorted((raiz / pasta).rglob("*")) if p.is_file()}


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


def eh_endereco(fonte: object) -> bool:
    """A fonte do caso é um endereço (http ou https, sem espaço)? O mesmo de `web/lib/fonte.mjs`."""
    return isinstance(fonte, str) and ENDERECO.fullmatch(fonte) is not None


def fontes_do_gabarito() -> dict[str, str | None]:
    """A fonte de cada caso do gabarito, como a demonstração a põe no índice (`chiocca.v2.demonstracao`)."""
    from chiocca.v2 import demonstracao

    return demonstracao.fontes_dos_casos(demonstracao.gabarito())


def com_fontes_citadas(indice: dict[str, Any], fontes: dict[str, str | None]) -> tuple[dict[str, Any], list[str]]:
    """O índice com a fonte trocada pela do gabarito só nos casos em que a do gabarito é uma citação (não é endereço)
    e a publicada existe e é outra (um endereço ou uma citação antiga); devolve o índice novo e os casos trocados. Nada
    mais muda. Uma citação do gabarito fora do formato `CITACAO` recusa: o site não a mostraria nas duas línguas."""
    novo, trocados = copy.deepcopy(indice), []
    for empresa in novo["empresas"]:
        for caso in empresa["casos"]:
            fonte, publicada = fontes.get(caso["caso_id"]), caso.get("fonte")
            if fonte is None or eh_endereco(fonte) or publicada is None or publicada == fonte:
                continue
            if CITACAO.fullmatch(fonte) is None:
                raise SystemExit(f"a citação do gabarito de {caso['caso_id']} não está no formato que o site mostra")
            caso["fonte"] = fonte
            trocados.append(caso["caso_id"])
    return novo, sorted(trocados)


def _json_da_demo(conteudo: Any) -> bytes:
    """Como `chiocca.v2.demonstracao_estatica` grava os JSON da demonstração."""
    return (json.dumps(conteudo, ensure_ascii=False, indent=1) + "\n").encode("utf-8")


def citar_fontes(demo: Path) -> dict[str, Any]:
    """Troca no `indice.json` de `demo` só a fonte dos casos cujo endereço saiu do gabarito, pela citação dele."""
    caminho = demo / "indice.json"
    antes = _sha256(caminho)
    novo, trocados = com_fontes_citadas(json.loads(caminho.read_text(encoding="utf-8")), fontes_do_gabarito())
    caminho.write_bytes(_json_da_demo(novo))
    return {"casos": trocados, "indice_sha256_antes": antes, "indice_sha256_depois": _sha256(caminho)}


def total_da_demo(demo: Path) -> int:
    """O total de bytes de `demo`, como `chiocca.v2.demonstracao_estatica` o conta: todos os arquivos menos o
    `manifesto.json`."""
    return sum(p.stat().st_size for p in demo.rglob("*") if p.is_file() and p != demo / MANIFESTO)


def com_total(manifesto: dict[str, Any], total: int) -> dict[str, Any]:
    """O manifesto da demonstração com o total de bytes trocado; nada mais muda."""
    return {**manifesto, "bytes": total}


def corrigir_total(demo: Path) -> dict[str, int]:
    """Grava no `manifesto.json` de `demo` o total de bytes dos outros arquivos (depois das trocas do índice)."""
    caminho = demo / MANIFESTO
    manifesto = json.loads(caminho.read_text(encoding="utf-8"))
    total = total_da_demo(demo)
    caminho.write_bytes(_json_da_demo(com_total(manifesto, total)))
    return {"bytes_antes": manifesto["bytes"], "bytes_depois": total}


def conteudo_do_estado() -> bytes:
    """O `estado-do-chiocca.json` como a rota o devolve e a demonstração estática o grava."""
    from chiocca.v2 import estado, modelos

    return _json_da_demo(modelos.EstadoDoChioccaApi.model_validate(estado.dados_da_rota()).model_dump(mode="json"))


def conteudo_da_autopsia() -> bytes:
    """O `autopsia-da-americanas.json` como a rota o devolve e a demonstração estática o grava."""
    from chiocca.v2 import autopsia, modelos

    return _json_da_demo(modelos.AutopsiaApi.model_validate(autopsia.dados_da_rota()).model_dump(mode="json"))


# Os arquivos da demonstração que são de uma página do site, e não de uma investigação: cada um é a saída da rota dela.
PAGINAS: dict[str, Callable[[], bytes]] = {ESTADO: conteudo_do_estado, AUTOPSIA: conteudo_da_autopsia}


def com_estado(manifesto: dict[str, Any], total: int) -> dict[str, Any]:
    """O manifesto da demonstração com o arquivo do estado contado: um arquivo a mais e o total de bytes novo."""
    return {**manifesto, "arquivos": manifesto["arquivos"] + 1, "bytes": total}


def acrescentar_estado(demo: Path) -> dict[str, Any]:
    """Grava o `estado-do-chiocca.json` em `demo` (a demonstração publicada, copiada) e conta-o no manifesto dela;
    nada mais muda."""
    caminho, caminho_m = demo / ESTADO, demo / MANIFESTO
    if caminho.exists():
        raise SystemExit(f"{caminho} já existe: a demonstração já tem o estado")
    caminho.write_bytes(conteudo_do_estado())
    manifesto = json.loads(caminho_m.read_text(encoding="utf-8"))
    total = total_da_demo(demo)
    caminho_m.write_bytes(_json_da_demo(com_estado(manifesto, total)))
    return {"arquivo": ESTADO_DA_DEMO, "sha256": _sha256(caminho),
            "arquivos_antes": manifesto["arquivos"], "arquivos_depois": manifesto["arquivos"] + 1,
            "bytes_antes": manifesto["bytes"], "bytes_depois": total}  # fmt: skip


def trocar_estado(demo: Path) -> dict[str, Any]:
    """Troca em `demo` (a demonstração publicada, copiada) o `estado-do-chiocca.json` pelo que a rota devolve agora e,
    no manifesto dela, o total de bytes; nada mais muda."""
    caminho, caminho_m = demo / ESTADO, demo / MANIFESTO
    if not caminho.exists():
        raise SystemExit(f"{demo} ainda não tem o estado: use acrescentar-estado")
    antes, novo = _sha256(caminho), conteudo_do_estado()
    if caminho.read_bytes() == novo:
        raise SystemExit(f"{caminho} já é o da rota: não há o que trocar")
    caminho.write_bytes(novo)
    manifesto = json.loads(caminho_m.read_text(encoding="utf-8"))
    total = total_da_demo(demo)
    caminho_m.write_bytes(_json_da_demo(com_total(manifesto, total)))
    return {"arquivo": ESTADO_DA_DEMO, "sha256_antes": antes, "sha256_depois": _sha256(caminho),
            "bytes_antes": manifesto["bytes"], "bytes_depois": total}  # fmt: skip


def trocar_paginas(demo: Path) -> dict[str, Any]:
    """Grava em `demo` (a demonstração publicada, copiada) os arquivos das páginas como as rotas os devolvem agora,
    novos ou trocados, e conta-os no manifesto dela; nada mais muda."""
    mudou: dict[str, dict[str, str | None]] = {}
    for nome in sorted(PAGINAS):
        caminho, conteudo = demo / nome, PAGINAS[nome]()
        antes = _sha256(caminho) if caminho.exists() else None
        if antes and caminho.read_bytes() == conteudo:
            continue
        caminho.write_bytes(conteudo)
        mudou[f"demo/{nome}"] = {"antes": antes, "depois": _sha256(caminho)}
    if not mudou:
        raise SystemExit(f"os arquivos das páginas em {demo} já são os das rotas: não há o que trocar")
    manifesto = json.loads((demo / MANIFESTO).read_text(encoding="utf-8"))
    contado = _com_paginas(manifesto, sum(x["antes"] is None for x in mudou.values()), total_da_demo(demo))
    (demo / MANIFESTO).write_bytes(_json_da_demo(contado))
    return {"paginas": mudou, "arquivos_antes": manifesto["arquivos"], "arquivos_depois": contado["arquivos"],
            "bytes_antes": manifesto["bytes"], "bytes_depois": contado["bytes"]}  # fmt: skip


def _com_paginas(manifesto: dict[str, Any], novos: int, total: int) -> dict[str, Any]:
    """O manifesto da demonstração com os arquivos novos das páginas contados e o total de bytes de agora."""
    return {**manifesto, "arquivos": manifesto["arquivos"] + novos, "bytes": total}


def _paginas_trocadas(site: Path, destino: Path, antes: dict[str, str], depois: dict[str, str]) -> dict[str, Any]:
    """O que mudou nos arquivos das páginas entre a demonstração publicada e a do site novo; recusa se algum não é o da
    rota ou se o manifesto da demonstração muda em mais do que a contagem e o total de bytes."""
    mudou: dict[str, dict[str, str | None]] = {
        a: {"antes": antes.get(a), "depois": depois[a]}
        for a in sorted(f"demo/{nome}" for nome in PAGINAS)
        if a in depois and antes.get(a) != depois[a]
    }
    if not mudou:
        raise SystemExit("nenhum arquivo das páginas mudou: --paginas-trocadas não se aplica")
    for a in mudou:
        if (site / a).read_bytes() != PAGINAS[a.removeprefix("demo/")]():
            raise SystemExit(f"{a} não é o que a rota devolve")
    publicado = json.loads((destino / MANIFESTO_DA_DEMO).read_text(encoding="utf-8"))
    contado = _com_paginas(publicado, sum(x["antes"] is None for x in mudou.values()), total_da_demo(site / "demo"))
    if (site / MANIFESTO_DA_DEMO).read_bytes() != _json_da_demo(contado):
        raise SystemExit("o manifesto da demonstração não é o publicado com só a contagem e o total de bytes trocados")
    return {"paginas": mudou, "arquivos_antes": publicado["arquivos"], "arquivos_depois": contado["arquivos"],
            "bytes_antes": publicado["bytes"], "bytes_depois": contado["bytes"]}  # fmt: skip


def comandos_da_rota(
    reaproveitada: bool,
    pdfs_regerados: bool = False,
    fontes_citadas: bool = False,
    total_corrigido: bool = False,
    estado_novo: bool = False,
    estado_trocado: bool = False,
    paginas_trocadas: bool = False,
) -> list[str]:
    """Os comandos que o manifesto da raiz registra para a rota usada."""
    if not reaproveitada:
        return COMANDOS
    if paginas_trocadas:
        montar_ = "python -m chiocca.v2.gh_pages DESTINO --varredura varredura.json --demonstracao-publicada"
        return ["cp -a DESTINO/demo DESTINO/mapa web/public/", TROCAR_PAGINAS,
                f"cd web && NEXT_PUBLIC_BASE_PATH={BASE_PATH} npm run build:estatico",
                "cd web && npm run -s varrer:demo", f"{montar_} --paginas-trocadas"]  # fmt: skip
    if estado_trocado:
        montar_ = "python -m chiocca.v2.gh_pages DESTINO --varredura varredura.json --demonstracao-publicada"
        return ["cp -a DESTINO/demo DESTINO/mapa web/public/", TROCAR_ESTADO,
                f"cd web && NEXT_PUBLIC_BASE_PATH={BASE_PATH} npm run build:estatico",
                "cd web && npm run -s varrer:demo", f"{montar_} --estado-trocado"]  # fmt: skip
    if estado_novo:
        montar_ = "python -m chiocca.v2.gh_pages DESTINO --varredura varredura.json --demonstracao-publicada"
        montar_ += " --estado-novo"
        return ["cp -a DESTINO/demo web/public/demo", ACRESCENTAR_ESTADO, MAPA,
                f"cd web && NEXT_PUBLIC_BASE_PATH={BASE_PATH} npm run build:estatico",
                "cd web && npm run -s varrer:demo", montar_]  # fmt: skip
    if pdfs_regerados:
        return COMANDOS_PDFS
    if not (fontes_citadas or total_corrigido):
        return COMANDOS_PUBLICADA
    opcoes = " --fontes-citadas" * fontes_citadas + " --total-corrigido" * total_corrigido
    montar_ = f"python -m chiocca.v2.gh_pages DESTINO --varredura varredura.json --demonstracao-publicada{opcoes}"
    return ["cp -a DESTINO/demo web/public/demo", *[CITAR_FONTES] * fontes_citadas, *[CORRIGIR_TOTAL] * total_corrigido,
            MAPA, f"cd web && NEXT_PUBLIC_BASE_PATH={BASE_PATH} npm run build:estatico",
            "cd web && npm run -s varrer:demo", montar_]  # fmt: skip


def conferir_demonstracao_publicada(
    site: Path,
    destino: Path,
    commit_publicado: str,
    pdfs_regerados: bool = False,
    fontes_citadas: bool = False,
    total_corrigido: bool = False,
    estado_novo: bool = False,
    estado_trocado: bool = False,
    paginas_trocadas: bool = False,
) -> dict[str, Any]:
    """A pasta `demo/` do site novo tem de ser idêntica, byte a byte, à publicada em `destino` (antes da troca). Com
    `pdfs_regerados`, os PDFs de investigação podem mudar, mas cada um tem de ser o que o código gera do JSON ao lado
    dele, e todo o resto continua idêntico. Com `fontes_citadas`, o `indice.json` tem de ser exatamente o publicado
    com as fontes citadas do gabarito (`com_fontes_citadas`), com ao menos uma troca, e todo o resto continua
    idêntico. Com `total_corrigido`, o `manifesto.json` da demonstração tem de ser o publicado só com o total de bytes
    trocado pelo dos outros arquivos do site novo (`total_da_demo`), diferente do publicado. Com `estado_novo`, o
    único arquivo novo é o `estado-do-chiocca.json`, igual ao da rota (`conteudo_do_estado`), e o `manifesto.json` da
    demonstração é o publicado só com ele contado (`com_estado`). Com `estado_trocado`, o `estado-do-chiocca.json` já
    publicado passa a ser o da rota de agora, e o `manifesto.json` da demonstração muda só no total de bytes. Com
    `paginas_trocadas`, os arquivos de `PAGINAS`, novos ou trocados, são os das rotas de agora, e o `manifesto.json` da
    demonstração muda só na contagem de arquivos e no total de bytes."""
    antes, depois = hashes_da_demo(destino), hashes_da_demo(site)
    diferentes = sorted(set(antes) ^ set(depois) | {a for a in set(antes) & set(depois) if antes[a] != depois[a]})
    regerados = {"pdfs": 0, "mudaram": 0}
    citadas: dict[str, Any] | None = None
    if fontes_citadas and INDICE_DA_DEMO in antes and set(antes) == set(depois):
        publicado = json.loads((destino / INDICE_DA_DEMO).read_text(encoding="utf-8"))
        esperado, trocados = com_fontes_citadas(publicado, fontes_do_gabarito())
        if not trocados or (site / INDICE_DA_DEMO).read_bytes() != _json_da_demo(esperado):
            raise SystemExit("o índice da demonstração não é o publicado com só as fontes citadas do gabarito")
        diferentes = [a for a in diferentes if a != INDICE_DA_DEMO]
        citadas = {"casos": trocados, "indice_sha256_antes": antes[INDICE_DA_DEMO],
                   "indice_sha256_depois": depois[INDICE_DA_DEMO],
                   "gabarito_sha256": _sha256(base.RAIZ / "data" / "gabarito_casos.csv")}  # fmt: skip
    estado_info: dict[str, Any] | None = None
    novos, sumidos = set(depois) - set(antes), set(antes) - set(depois)
    if estado_novo and MANIFESTO_DA_DEMO in antes and novos == {ESTADO_DA_DEMO} and not sumidos:
        if (site / ESTADO_DA_DEMO).read_bytes() != conteudo_do_estado():
            raise SystemExit("o estado-do-chiocca.json da demonstração não é o que a rota /estado-do-chiocca devolve")
        publicado_e = json.loads((destino / MANIFESTO_DA_DEMO).read_text(encoding="utf-8"))
        certo_e = total_da_demo(site / "demo")
        if (site / MANIFESTO_DA_DEMO).read_bytes() != _json_da_demo(com_estado(publicado_e, certo_e)):
            raise SystemExit("o manifesto da demonstração não é o publicado com só o estado-do-chiocca.json contado")
        diferentes = [a for a in diferentes if a not in (ESTADO_DA_DEMO, MANIFESTO_DA_DEMO)]
        estado_info = {"arquivo": ESTADO_DA_DEMO, "sha256": depois[ESTADO_DA_DEMO],
                       "arquivos_antes": publicado_e["arquivos"], "arquivos_depois": publicado_e["arquivos"] + 1,
                       "bytes_antes": publicado_e["bytes"], "bytes_depois": certo_e}  # fmt: skip
    trocado_info: dict[str, Any] | None = None
    if estado_trocado and ESTADO_DA_DEMO in antes and MANIFESTO_DA_DEMO in antes and not novos and not sumidos:
        if antes[ESTADO_DA_DEMO] == depois[ESTADO_DA_DEMO]:
            raise SystemExit("o estado-do-chiocca.json não mudou: --estado-trocado não se aplica")
        if (site / ESTADO_DA_DEMO).read_bytes() != conteudo_do_estado():
            raise SystemExit("o estado-do-chiocca.json da demonstração não é o que a rota /estado-do-chiocca devolve")
        publicado_t = json.loads((destino / MANIFESTO_DA_DEMO).read_text(encoding="utf-8"))
        certo_t = total_da_demo(site / "demo")
        if (site / MANIFESTO_DA_DEMO).read_bytes() != _json_da_demo(com_total(publicado_t, certo_t)):
            raise SystemExit("o manifesto da demonstração não é o publicado com só o total de bytes trocado")
        diferentes = [a for a in diferentes if a not in (ESTADO_DA_DEMO, MANIFESTO_DA_DEMO)]
        trocado_info = {"arquivo": ESTADO_DA_DEMO, "sha256_antes": antes[ESTADO_DA_DEMO],
                        "sha256_depois": depois[ESTADO_DA_DEMO], "bytes_antes": publicado_t["bytes"],
                        "bytes_depois": certo_t}  # fmt: skip
    paginas_info: dict[str, Any] | None = None
    if paginas_trocadas and MANIFESTO_DA_DEMO in antes and not sumidos:
        paginas_info = _paginas_trocadas(site, destino, antes, depois)
        diferentes = [a for a in diferentes if a not in {*paginas_info["paginas"], MANIFESTO_DA_DEMO}]
    total: dict[str, int] | None = None
    if total_corrigido and MANIFESTO_DA_DEMO in antes and set(antes) == set(depois):
        publicado_m = json.loads((destino / MANIFESTO_DA_DEMO).read_text(encoding="utf-8"))
        certo = total_da_demo(site / "demo")
        if certo == publicado_m["bytes"] or (site / MANIFESTO_DA_DEMO).read_bytes() != _json_da_demo(
            com_total(publicado_m, certo)
        ):
            raise SystemExit("o manifesto da demonstração não é o publicado com só o total de bytes corrigido")
        diferentes = [a for a in diferentes if a != MANIFESTO_DA_DEMO]
        total = {"bytes_antes": publicado_m["bytes"], "bytes_depois": certo}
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
           "arquivos_identicos": len(antes) - regerados["mudaram"] - (1 if citadas else 0) - (1 if total else 0)
                                 - (1 if estado_info else 0) - (2 if trocado_info else 0)
                                 - (_ja_publicadas(paginas_info) + 1 if paginas_info else 0),
           "bytes": sum((site / a).stat().st_size for a in depois)}  # fmt: skip
    if pdfs_regerados:
        out["pdfs_regerados"] = regerados
    if citadas:
        out["fontes_citadas"] = citadas
    if total:
        out["total_corrigido"] = total
    if estado_info:
        out["estado_novo"] = estado_info
    if trocado_info:
        out["estado_trocado"] = trocado_info
    if paginas_info:
        out["paginas_trocadas"] = paginas_info
    return out


def _ja_publicadas(paginas_info: dict[str, Any]) -> int:
    """Quantos dos arquivos de páginas que mudaram já estavam publicados."""
    return sum(x["antes"] is not None for x in paginas_info["paginas"].values())


def montar(site: Path, destino: Path, origem: dict[str, str], data: str, varredura: dict[str, Any],
           publicada: str | None = None, pdfs_regerados: bool = False,
           fontes_citadas: bool = False, total_corrigido: bool = False,
           estado_novo: bool = False, estado_trocado: bool = False,
           ci: dict[str, str] | None = None, paginas_trocadas: bool = False) -> dict[str, Any]:  # fmt: skip
    """Troca o conteúdo de `destino` (menos o .git) pelo site, com o .nojekyll e o manifesto; devolve o manifesto. Com
    `publicada` (o commit do gh-pages em `destino`), a demonstração tem de ser a já publicada, byte a byte, salvo os
    PDFs regerados do JSON, com `pdfs_regerados`, ou as fontes citadas no índice, com `fontes_citadas`, e o total de
    bytes do manifesto da demonstração, com `total_corrigido`, ou o `estado-do-chiocca.json` novo, com `estado_novo`, ou
    trocado, com `estado_trocado`, ou os arquivos das páginas, com `paginas_trocadas`. O mapa do dinheiro tem de
    conferir com o próprio manifesto. `ci` é o resultado do CI do commit de origem, já conferido (`conferir_ci`), para o
    manifesto registrar."""
    if pdfs_regerados and not publicada:
        raise SystemExit("--pdfs-regerados só vale com --demonstracao-publicada")
    if fontes_citadas and (not publicada or pdfs_regerados):
        raise SystemExit("--fontes-citadas só vale com --demonstracao-publicada, sem --pdfs-regerados")
    if total_corrigido and (not publicada or pdfs_regerados):
        raise SystemExit("--total-corrigido só vale com --demonstracao-publicada, sem --pdfs-regerados")
    if estado_novo and (not publicada or pdfs_regerados or fontes_citadas or total_corrigido):
        raise SystemExit("--estado-novo só vale com --demonstracao-publicada, sem as outras opções")
    if estado_trocado and (not publicada or pdfs_regerados or fontes_citadas or total_corrigido or estado_novo):
        raise SystemExit("--estado-trocado só vale com --demonstracao-publicada, sem as outras opções")
    outras = (pdfs_regerados, fontes_citadas, total_corrigido, estado_novo, estado_trocado)
    if paginas_trocadas and (not publicada or any(outras)):
        raise SystemExit("--paginas-trocadas só vale com --demonstracao-publicada, sem as outras opções")
    demo = conferir_site(site)
    resumo_varredura = conferir_varredura(varredura, demo)
    reaproveitada = (
        conferir_demonstracao_publicada(
            site,
            destino,
            publicada,
            pdfs_regerados,
            fontes_citadas,
            total_corrigido,
            estado_novo,
            estado_trocado,
            paginas_trocadas,
        )
        if publicada
        else None
    )
    mapa = conferir_mapa(site)
    if (estado_trocado or paginas_trocadas) and hashes_da_demo(site, "mapa") != hashes_da_demo(destino, "mapa"):
        opcao = "--paginas-trocadas" if paginas_trocadas else "--estado-trocado"
        raise SystemExit(f"o mapa do dinheiro não é o publicado: com {opcao}, ele é copiado, sem regerar")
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
        **({"ci": ci} if ci else {}),
        "comandos": comandos_da_rota(
            reaproveitada is not None,
            pdfs_regerados,
            fontes_citadas,
            total_corrigido,
            estado_novo,
            estado_trocado,
            paginas_trocadas,
        ),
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
    if argv[:1] == ["citar-fontes"] and len(argv) == 2:
        print(json.dumps(citar_fontes(Path(argv[1])), ensure_ascii=False))
        return
    if argv[:1] == ["corrigir-total"] and len(argv) == 2:
        print(json.dumps(corrigir_total(Path(argv[1])), ensure_ascii=False))
        return
    if argv[:1] == ["acrescentar-estado"] and len(argv) == 2:
        print(json.dumps(acrescentar_estado(Path(argv[1])), ensure_ascii=False))
        return
    if argv[:1] == ["trocar-estado"] and len(argv) == 2:
        print(json.dumps(trocar_estado(Path(argv[1])), ensure_ascii=False))
        return
    if argv[:1] == ["trocar-paginas"] and len(argv) == 2:
        print(json.dumps(trocar_paginas(Path(argv[1])), ensure_ascii=False))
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
    ci = conferir_ci(origem["commit"])
    data = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    publicada = None
    if "--demonstracao-publicada" in argv:
        publicada = subprocess.run(["git", "rev-parse", "HEAD"], cwd=destino, check=True, capture_output=True,
                                   text=True).stdout.strip()  # fmt: skip
    m = montar(SITE, destino, origem, data, varredura, publicada, "--pdfs-regerados" in argv,
               "--fontes-citadas" in argv, "--total-corrigido" in argv, "--estado-novo" in argv,
               "--estado-trocado" in argv, ci, "--paginas-trocadas" in argv)  # fmt: skip
    print(json.dumps({k: v for k, v in m.items() if k != "arquivos"}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
