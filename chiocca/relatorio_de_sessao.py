"""O relatório automático de sessão (decisão de Roberto de 21/12/2026).

`python -m chiocca.relatorio_de_sessao <commit inicial>` espera o CI terminar e imprime, para cada commit do ramo de
trabalho no remoto depois do commit inicial:

- o CI, job a job;
- se a mensagem termina só com a linha da direção (depois de uma linha em branco, sem Co-Authored-By, sem link de
  sessão e sem "Generated with");
- se algum arquivo registrado mudou ou mudou de lugar: os registros de congelamento (`docs/*_congelado*.json`) e os
  arquivos que eles registram, os pré-registros (com as emendas registradas neles), os carimbos (`docs/carimbos/`), os
  registros de lista lacrada e o resultado dos EUA e os relatórios dele;
- se mudaram dependências (`pyproject.toml`, `requirements*`), workflows (`.github/`) ou o `CLAUDE.md`;
- se mudou alguma ficha do laboratório já aprovada, do Brasil ou dos EUA (o JSON ou os documentos PT e EN da ficha, com
  `aprovacao` preenchida no JSON antes do commit): uma ficha aprovada só muda por emenda decidida por Roberto (decisão
  de Roberto de 21/12/2026). O relatório diz quantas emendas o JSON tinha antes e depois, mas não sabe se houve a
  decisão.

Em seguida, os commits enviados ao `dados-brutos` e ao `chiocca-dados-privados` desde a data do commit inicial e a
saída da verificação de fim de sessão (`python -m chiocca.mapa_dos_arquivos --fim-de-sessao`), com as cópias de
trabalho dos dois repositórios de dados. Cada relatório a Roberto começa com esta saída, sem editar.

O relatório não decide nem interpreta: só lista. O código de saída é 1 quando algum job do CI não terminou em success,
alguma mensagem está fora da regra, algum arquivo registrado mudou ou mudou de lugar, alguma ficha aprovada mudou, ou a
verificação de fim de sessão achou algo só no ambiente; senão, 0.

Uso: `python -m chiocca.relatorio_de_sessao COMMIT_INICIAL [--ramo RAMO] [--privados CLONE] [--dados-brutos COPIA]`
(o ramo padrão é o atual; o privado, `../chiocca-dados-privados`; o dados-brutos, a cópia de trabalho do branch
`dados-brutos` neste clone, achada pelo `git worktree list`).
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import re
import subprocess
import sys
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath

RAIZ = Path(__file__).resolve().parents[1]
LINHA = (
    "Desenvolvido com um agente de IA sob a direção de Roberto Chiocca · "
    "Built with an AI agent under Roberto Chiocca's direction"
)
PROIBIDAS = re.compile(r"co-authored-by|claude\.ai/code|generated with", re.IGNORECASE)

# Os arquivos registrados (CLAUDE.md, seção Registros). As emendas registradas ficam dentro dos pré-registros.
REGISTROS = (
    "docs/*_congelado*.json",
    "docs/carimbos/*",
    "docs/pre-registro*.md",
    "docs/en/*preregistration*.md",
    "docs/*lista_lacrada*",
    "docs/eua_resultado.json",
    "docs/eua-resultado.md",
    "docs/en/us-results.md",
)
RASCUNHOS = ("*rascunho*", "*draft*")
CONGELAMENTOS = "docs/*_congelado*.json"
CAMINHO_NO_REGISTRO = re.compile(r'"((?:chiocca|tests|data|docs|scripts|web)/[^"]+)"')
VIGIADOS = {"dependências": ("pyproject.toml", "requirements*", "*/requirements*"), "workflows": (".github/*",),
            "CLAUDE.md": ("CLAUDE.md",)}  # fmt: skip
# As pastas das fichas do laboratório (só os arquivos direto nelas) e a pasta do JSON de cada uma.
FICHAS = {"docs/laboratorio/brasil": "docs/laboratorio/brasil", "docs/en/lab/brazil": "docs/laboratorio/brasil",
          "docs/laboratorio/experimentos": "docs/laboratorio/experimentos",
          "docs/en/lab/experiments": "docs/laboratorio/experimentos"}  # fmt: skip
ESPERA_MAXIMA = 3600.0  # segundos
INTERVALO = 30.0

LeCI = Callable[[str], list[dict[str, str]]]


def _git(raiz: Path, *args: str, check: bool = True) -> str:
    r = subprocess.run(["git", "-C", str(raiz), *args], capture_output=True, text=True, check=False)
    if check and r.returncode != 0:
        raise SystemExit(f"relatório: git {' '.join(args)} falhou em {raiz}: {r.stderr.strip()}")
    return r.stdout if r.returncode == 0 else ""


def problemas_da_mensagem(mensagem: str) -> list[str]:
    """O que falta ou sobra na mensagem, pela regra do envio (vazio: termina só com a linha da direção)."""
    linhas = mensagem.rstrip("\n").split("\n")
    while linhas and not linhas[-1].strip():
        linhas.pop()
    out = []
    if not linhas or linhas[-1] != LINHA:
        out.append("não termina com a linha da direção")
    elif len(linhas) < 2 or linhas[-2] != "":
        out.append("falta a linha em branco antes da linha da direção")
    if PROIBIDAS.search(mensagem):
        out.append("tem linha proibida (Co-Authored-By, link de sessão ou Generated with)")
    return out


def _cobre(padroes: Sequence[str], caminho: str) -> bool:
    return any(fnmatch.fnmatchcase(caminho, p) for p in padroes)


def registrados(raiz: Path, commit: str) -> set[str]:
    """Os arquivos registrados no commit: os que casam com REGISTROS (fora os rascunhos) e os que os registros de
    congelamento listam."""
    arvore = set(_git(raiz, "ls-tree", "-r", "--name-only", commit).splitlines())
    out = {a for a in arvore if _cobre(REGISTROS, a) and not _cobre(RASCUNHOS, a)}
    for registro in sorted(a for a in out if fnmatch.fnmatchcase(a, CONGELAMENTOS)):
        texto = _git(raiz, "show", f"{commit}:{registro}")
        out |= {c for c in CAMINHO_NO_REGISTRO.findall(texto) if c in arvore}
    return out


@dataclass
class Mudanca:
    status: str
    caminho: str
    antes: str = ""

    def texto(self) -> str:
        nome = {"A": "novo", "M": "mudou", "D": "apagado", "T": "mudou de tipo", "R": "mudou de lugar",
                "C": "copiado"}.get(self.status[:1], self.status)  # fmt: skip
        return f"{self.antes} -> {self.caminho} ({nome})" if self.antes else f"{self.caminho} ({nome})"


def mudancas(raiz: Path, commit: str) -> list[Mudanca]:
    """As mudanças do commit em relação ao pai, com as mudanças de lugar."""
    saida = _git(raiz, "diff-tree", "-r", "--no-commit-id", "--name-status", "-M", "--root", commit)
    out = []
    for linha in saida.splitlines():
        partes = linha.split("\t")
        if partes[0].startswith(("R", "C")):
            out.append(Mudanca(partes[0], partes[2], partes[1]))
        else:
            out.append(Mudanca(partes[0], partes[1]))
    return out


def json_da_ficha(caminho: str) -> str | None:
    """O JSON da ficha a que o arquivo pertence (o próprio JSON ou os documentos PT e EN), ou None se não é ficha."""
    p = PurePosixPath(caminho)
    pasta = FICHAS.get(str(p.parent))
    if pasta is None or p.suffix not in (".json", ".md"):
        return None
    return f"{pasta}/{p.stem}.json"


def _le_json(raiz: Path, commit: str, caminho: str) -> dict[str, object] | None:
    texto = _git(raiz, "show", f"{commit}:{caminho}", check=False)
    try:
        d = json.loads(texto) if texto else None
    except ValueError:
        return None
    return d if isinstance(d, dict) else None


def _emendas(d: dict[str, object]) -> int:
    e = d.get("emendas")
    return len(e) if isinstance(e, list) else 0


@dataclass
class FichaMudada:
    ficha: str
    mudancas: list[Mudanca]
    emendas_antes: int
    emendas_depois: int | None

    def texto(self) -> str:
        depois = "apagada" if self.emendas_depois is None else str(self.emendas_depois)
        arquivos = ", ".join(m.texto() for m in self.mudancas)
        return f"{self.ficha}: {arquivos}; emendas no JSON: {self.emendas_antes} antes, {depois} depois"


def fichas_aprovadas_que_mudaram(raiz: Path, pai: str, sha: str, ms: Sequence[Mudanca]) -> list[FichaMudada]:
    """As fichas com `aprovacao` preenchida no JSON antes do commit cujo JSON ou documentos mudaram no commit."""
    por_ficha: dict[str, list[Mudanca]] = {}
    for m in ms:
        for caminho in {m.caminho, m.antes} - {""}:
            ficha = json_da_ficha(caminho)
            if ficha and m.status[:1] != "A":
                por_ficha.setdefault(ficha, [])
                if m not in por_ficha[ficha]:
                    por_ficha[ficha].append(m)
    out = []
    for ficha, lista in sorted(por_ficha.items()):
        antes = _le_json(raiz, pai, ficha) if pai else None
        if not antes or not antes.get("aprovacao"):
            continue
        depois = _le_json(raiz, sha, ficha)
        n_depois = None if depois is None else _emendas(depois)
        out.append(FichaMudada(PurePosixPath(ficha).stem, lista, _emendas(antes), n_depois))
    return out


@dataclass
class Commit:
    sha: str
    assunto: str
    mensagem: str
    ci: list[dict[str, str]] = field(default_factory=list)
    registrados: list[Mudanca] = field(default_factory=list)
    vigiados: dict[str, list[Mudanca]] = field(default_factory=dict)
    fichas: list[FichaMudada] = field(default_factory=list)

    @property
    def problemas_da_mensagem(self) -> list[str]:
        return problemas_da_mensagem(self.mensagem)

    @property
    def ci_ok(self) -> bool:
        return bool(self.ci) and all(j["status"] == "completed" and j["conclusao"] == "success" for j in self.ci)


def analisa(raiz: Path, sha: str) -> Commit:
    mensagem = _git(raiz, "log", "-1", "--format=%B", sha)
    c = Commit(sha, mensagem.split("\n", 1)[0], mensagem)
    pai = _git(raiz, "rev-parse", "--verify", "--quiet", f"{sha}^", check=False).strip()
    antes = registrados(raiz, pai) if pai else set()
    ms = mudancas(raiz, sha)
    c.fichas = fichas_aprovadas_que_mudaram(raiz, pai, sha, ms)
    for m in ms:
        if m.status[:1] != "A" and (m.antes or m.caminho) in antes:
            c.registrados.append(m)
        for nome, padroes in VIGIADOS.items():
            if _cobre(padroes, m.caminho) or (m.antes and _cobre(padroes, m.antes)):
                c.vigiados.setdefault(nome, []).append(m)
    return c


def repositorio_do_github(raiz: Path) -> str:
    url = _git(raiz, "remote", "get-url", "origin").strip()
    m = re.search(r"([^/:]+)/([^/]+?)(?:\.git)?/?$", url)
    if not m:
        raise SystemExit(f"relatório: o remoto {url} não é um repositório do GitHub")
    return f"{m.group(1)}/{m.group(2)}"


def ci_do_github(repositorio: str) -> LeCI:
    def le(sha: str) -> list[dict[str, str]]:
        r = subprocess.run(["gh", "api", f"repos/{repositorio}/commits/{sha}/check-runs", "--paginate", "--jq",
                            '.check_runs[] | [.name, .status, (.conclusion // "")] | @tsv'],
                           capture_output=True, text=True, check=False)  # fmt: skip
        if r.returncode != 0:
            raise SystemExit(f"relatório: o CI de {sha[:7]} não foi lido: {r.stderr.strip()}")
        jobs = [x.split("\t") for x in r.stdout.splitlines() if x.strip()]
        return sorted(({"nome": n, "status": s, "conclusao": c} for n, s, c in jobs), key=lambda j: j["nome"])

    return le


def espera_o_ci(shas: Sequence[str], le_ci: LeCI, espera_maxima: float = ESPERA_MAXIMA,
                intervalo: float = INTERVALO, dorme: Callable[[float], None] = time.sleep,
                relogio: Callable[[], float] = time.monotonic) -> dict[str, list[dict[str, str]]]:  # fmt: skip
    """O CI de cada commit, depois que todos os jobs terminaram (ou depois da espera máxima)."""
    fim = relogio() + espera_maxima
    while True:
        ci = {s: le_ci(s) for s in shas}
        pronto = all(jobs and all(j["status"] == "completed" for j in jobs) for jobs in ci.values())
        if pronto or relogio() >= fim:
            return ci
        dorme(intervalo)


def copia_do_dados_brutos(raiz: Path) -> Path | None:
    """A cópia de trabalho do branch dados-brutos neste clone, se houver."""
    atual: Path | None = None
    for linha in _git(raiz, "worktree", "list", "--porcelain").splitlines():
        if linha.startswith("worktree "):
            atual = Path(linha[len("worktree ") :])
        elif linha == "branch refs/heads/dados-brutos":
            return atual
    return None


def data_do_commit(raiz: Path, sha: str) -> str:
    """A data do commit em UTC, em ISO 8601 com +00:00, lida do `%ct`: o `%cI` muda de formato com a versão do git (o
    2.56 do runner do GitHub escreve o UTC como Z, o 2.43 escreve +00:00)."""
    segundos = int(_git(raiz, "log", "-1", "--format=%ct", sha).strip())
    return datetime.fromtimestamp(segundos, tz=UTC).isoformat()


def enviados(raiz: Path, ref: str, desde: str) -> list[tuple[str, str, str, list[str]]]:
    """(SHA, data, assunto, problemas da mensagem) dos commits de `ref` desde a data, do mais antigo ao mais novo."""
    out = []
    for sha in _git(raiz, "rev-list", "--reverse", f"--since={desde}", ref).split():
        mensagem = _git(raiz, "log", "-1", "--format=%B", sha)
        data = data_do_commit(raiz, sha)
        out.append((sha, data, mensagem.split("\n", 1)[0], problemas_da_mensagem(mensagem)))
    return out


def _bloco_de_dados(nome: str, lista: list[tuple[str, str, str, list[str]]] | None, desde: str) -> list[str]:
    if lista is None:
        return [f"{nome}: sem cópia neste ambiente"]
    out = [f"{nome}: {len(lista)} commit(s) no remoto desde {desde}"]
    for sha, data, assunto, problemas in lista:
        out.append(f"  {sha[:7]} {data} {assunto}")
        out.append(f"    mensagem: {'; '.join(problemas) if problemas else 'termina só com a linha da direção'}")
    return out


FimDeSessao = Callable[[Sequence[Path]], tuple[str, bool]]


def _fim_de_sessao(raiz: Path) -> FimDeSessao:
    def fim(repositorios: Sequence[Path]) -> tuple[str, bool]:
        from chiocca import mapa_dos_arquivos

        return mapa_dos_arquivos.fim_de_sessao(raiz, repositorios)

    return fim


def relatorio(raiz: Path, inicial: str, ramo: str, le_ci: LeCI, privados: Path | None, dados_brutos: Path | None,
              fim: FimDeSessao, espera: Callable[..., dict[str, list[dict[str, str]]]] = espera_o_ci,
              ) -> tuple[str, bool]:  # fmt: skip
    """O texto do relatório e se nada saiu da regra."""
    _git(raiz, "fetch", "-q", "origin", f"+refs/heads/{ramo}:refs/remotes/origin/{ramo}")
    inicial = _git(raiz, "rev-parse", "--verify", f"{inicial}^{{commit}}").strip()
    remoto = f"origin/{ramo}"
    if not _e_ancestral(raiz, inicial, remoto):
        raise SystemExit(f"relatório: {inicial[:7]} não está no histórico de {remoto}")
    shas = _git(raiz, "rev-list", "--reverse", f"{inicial}..{remoto}").split()
    ci = espera(shas, le_ci)
    commits = []
    for s in shas:
        c = analisa(raiz, s)
        c.ci = ci.get(s, [])
        commits.append(c)
    desde = data_do_commit(raiz, inicial)
    linhas = [f"Relatório automático de sessão (python -m chiocca.relatorio_de_sessao {inicial[:7]})",
              f"ramo {ramo} no remoto, commits depois de {inicial[:7]}: {len(commits)}"]  # fmt: skip
    ok = True
    for c in commits:
        linhas += ["", f"commit {c.sha[:7]} {c.assunto}", "  CI:"]
        linhas += [f"    {j['nome']}: {j['status']} {j['conclusao'] or '—'}" for j in c.ci] or ["    nenhum job"]
        p = c.problemas_da_mensagem
        linhas.append(f"  mensagem: {'; '.join(p) if p else 'termina só com a linha da direção'}")
        if c.registrados:
            linhas.append("  arquivos registrados que mudaram ou mudaram de lugar:")
            linhas += [f"    {m.texto()}" for m in c.registrados]
        else:
            linhas.append("  arquivos registrados: nenhum mudou nem mudou de lugar")
        for nome in VIGIADOS:
            ms = c.vigiados.get(nome, [])
            linhas.append(f"  {nome}: {', '.join(m.texto() for m in ms) if ms else 'sem mudança'}")
        if c.fichas:
            linhas.append("  fichas aprovadas que mudaram (só por emenda decidida por Roberto):")
            linhas += [f"    {f.texto()}" for f in c.fichas]
        else:
            linhas.append("  fichas aprovadas: nenhuma mudou")
        ok = ok and c.ci_ok and not p and not c.registrados and not c.fichas
    linhas.append("")
    _git(raiz, "fetch", "-q", "origin", "+refs/heads/dados-brutos:refs/remotes/origin/dados-brutos", check=False)
    tem_db = bool(_git(raiz, "rev-parse", "--verify", "--quiet", "origin/dados-brutos", check=False).strip())
    linhas += _bloco_de_dados("dados-brutos", enviados(raiz, "origin/dados-brutos", desde) if tem_db else None, desde)
    lista_priv = None
    if privados is not None and (privados / ".git").exists():
        _git(privados, "fetch", "-q", "origin")
        rastreado = _git(privados, "rev-parse", "--abbrev-ref", "@{upstream}", check=False).strip() or "origin/main"
        lista_priv = enviados(privados, rastreado, desde)
    linhas += _bloco_de_dados("chiocca-dados-privados", lista_priv, desde)
    linhas.append("")
    repositorios = [r for r in (privados, dados_brutos) if r is not None and r.exists()]
    texto, nada = fim(repositorios)
    linhas.append(texto)
    return "\n".join(linhas), ok and nada


def _e_ancestral(raiz: Path, a: str, b: str) -> bool:
    r = subprocess.run(["git", "-C", str(raiz), "merge-base", "--is-ancestor", a, b], capture_output=True, check=False)
    return r.returncode == 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("inicial", help="o commit inicial da sessão (o último do ramo antes dela)")
    ap.add_argument("--ramo", help="o ramo de trabalho no remoto (padrão: o atual)")
    ap.add_argument(
        "--privados", type=Path, help="a cópia do chiocca-dados-privados (padrão: ../chiocca-dados-privados)"
    )
    ap.add_argument("--dados-brutos", type=Path, help="a cópia de trabalho do dados-brutos (padrão: a do worktree)")
    a = ap.parse_args(sys.argv[1:] if argv is None else argv)
    ramo = a.ramo or _git(RAIZ, "rev-parse", "--abbrev-ref", "HEAD").strip()
    if ramo == "HEAD":
        ap.error("sem ramo atual: diga o ramo com --ramo")
    privados = a.privados or RAIZ.parent / "chiocca-dados-privados"
    dados_brutos = a.dados_brutos or copia_do_dados_brutos(RAIZ)
    texto, ok = relatorio(RAIZ, a.inicial, ramo, ci_do_github(repositorio_do_github(RAIZ)), privados, dados_brutos,
                          _fim_de_sessao(RAIZ))  # fmt: skip
    print(texto)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
