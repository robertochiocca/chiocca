"""De onde vem cada dado do laboratório e o SHA-256 conferido (docs/laboratorio-eua.md, seção 4).

O repositório privado só neste ambiente (acréscimo d da aprovação de Roberto, 30/11/2026):
- com a variável `CI` ou `GITHUB_ACTIONS` definida, a tabela por companhia e o repositório privado não são lidos; os
  testes do CI usam só dados sintéticos;
- o endereço do repositório privado é fixo e sem credencial (o acesso vem do próprio ambiente), e um endereço com
  credencial é recusado;
- a saída do git é capturada e nunca impressa; as mensagens de erro passam por `sem_credencial`.

Os SHA-256 vêm dos registros já versionados, nunca do próprio arquivo: a tabela do cálculo único, de
`docs/eua_depois_do_resultado.json`; o `submissions.zip` e os trimestres dos Financial Statement Data Sets, do manifesto
dos EUA (`data/eua_manifesto.csv`). O laboratório não baixa nada da SEC: um arquivo que falte fora do repositório
privado faz a leitura recusar.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from chiocca.base import RAIZ
from chiocca.eua import depois_do_resultado, sec

REPOSITORIO_PRIVADO = "https://github.com/robertochiocca/chiocca-dados-privados"
COMMIT_PRIVADO = depois_do_resultado.COMMIT_DOS_DADOS_PRIVADOS
PASTA_PRIVADA = RAIZ / "data" / "privado" / "chiocca-dados-privados"  # fora do Git (.gitignore)
REGISTRO_DA_TABELA = RAIZ / "docs" / "eua_depois_do_resultado.json"
VARIAVEIS_DE_CI = ("CI", "GITHUB_ACTIONS")

Executar = Callable[..., Any]


@dataclass(frozen=True)
class Entrada:
    """Um dado do laboratório: onde fica, onde está a cópia durável no repositório privado e se é por companhia."""

    local: Path
    privado: str | None
    por_companhia: bool


@dataclass(frozen=True)
class Origem:
    """O dado conferido: o caminho lido, o SHA-256 registrado e a origem (local ou repositório privado)."""

    nome: str
    caminho: Path
    sha256: str
    origem: str


ENTRADAS: dict[str, Entrada] = {
    "tabela_eua": Entrada(RAIZ / "resultados" / "eua" / "empresa_anos.csv.gz", "eua/2026-11-29/empresa_anos.csv.gz",
                          por_companhia=True),  # fmt: skip
    "submissions": Entrada(sec.DADOS / "edgar" / "submissions.zip", "eua/2026-11-29/submissions.zip",
                           por_companhia=False),  # fmt: skip
}


def em_ci(ambiente: Mapping[str, str] | None = None) -> bool:
    """Se o processo roda no GitHub Actions ou num CI (variável `CI` ou `GITHUB_ACTIONS` definida)."""
    ambiente = os.environ if ambiente is None else ambiente
    return any(ambiente.get(v, "").strip().lower() not in ("", "0", "false") for v in VARIAVEIS_DE_CI)


_NO_ENDERECO = re.compile(r"(?<=://)[^/\s@]+@")
_TOKENS = re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{16,}|github_pat_[A-Za-z0-9_]{16,})")
_ESQUEMAS = re.compile(r"(?i)\b(bearer|basic)\s+\S+")
_CAMPOS = re.compile(r"(?i)\b(authorization|token|password|senha)\b(\s*[:=]?\s*)\S+")


def sem_credencial(texto: str) -> str:
    """Apaga credenciais de um texto: usuário e senha num endereço, tokens do GitHub e campos de autorização."""
    texto = _NO_ENDERECO.sub("***@", texto)
    texto = _TOKENS.sub("***", texto)
    texto = _ESQUEMAS.sub(lambda m: f"{m.group(1)} ***", texto)
    return _CAMPOS.sub(lambda m: f"{m.group(1)}{m.group(2) or ' '}***", texto)


def confere_endereco(url: str) -> None:
    """O endereço do repositório privado não pode trazer credencial."""
    partes = urlsplit(url)
    if partes.username or partes.password or "@" in partes.netloc:
        raise SystemExit("procedência: o endereço do repositório privado não pode ter credencial")


def sha256(caminho: Path) -> str:
    h = hashlib.sha256()
    with caminho.open("rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def confere_sha(caminho: Path, esperado: str) -> None:
    """O arquivo tem de existir e ter o SHA-256 registrado; o laboratório não baixa nada para repor um que falte."""
    if not caminho.exists():
        raise SystemExit(f"procedência: falta {caminho.name}; o laboratório não baixa dados")
    if sha256(caminho) != esperado:
        raise SystemExit(f"procedência: {caminho.name} não tem o SHA-256 registrado")


def sha_registrado(nome: str, manifesto: Path = sec.MANIFESTO, registro: Path = REGISTRO_DA_TABELA) -> str:
    """O SHA-256 registrado de cada entrada; o dos trimestres é o de suas 68 linhas do manifesto, juntas e em ordem."""
    linhas = {x["arquivo"]: x["sha256"] for x in sec.le_manifesto(manifesto)}
    if nome == "tabela_eua":
        return str(json.loads(registro.read_text(encoding="utf-8"))["execucao"]["tabela_sha256"])
    if nome == "submissions":
        return linhas["edgar/submissions.zip"]
    if nome == "fsds":
        juntas = "".join(f"{a} {s}\n" for a, s in sorted(linhas.items()) if a.startswith("fsds/"))
        return hashlib.sha256(juntas.encode("utf-8")).hexdigest()
    raise SystemExit(f"procedência: entrada desconhecida {nome!r}")


def _git(args: list[str], executar: Executar, extra: Mapping[str, str] | None = None) -> None:
    """Roda o git com a saída capturada (nunca impressa); um erro sai sem credencial."""
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0", **(extra or {})}
    r = executar(["git", *args], capture_output=True, text=True, env=env, check=False)
    if r.returncode != 0:
        ultima = ((r.stderr or "").strip().splitlines() or [""])[-1]
        raise SystemExit(f"procedência: o git falhou ({sem_credencial(ultima)[:200]})")


def do_repositorio_privado(caminho_no_repositorio: str, ambiente: Mapping[str, str] | None = None,
                           executar: Executar = subprocess.run, pasta: Path = PASTA_PRIVADA) -> Path:  # fmt: skip
    """Um arquivo do repositório privado, no commit dos dados do dia do cálculo, numa pasta fora do Git."""
    if em_ci(ambiente):
        raise SystemExit("procedência: o repositório privado não é lido no GitHub Actions nem no CI")
    confere_endereco(REPOSITORIO_PRIVADO)
    sem_lfs = {"GIT_LFS_SKIP_SMUDGE": "1"}
    if not (pasta / ".git").exists():
        _git(["clone", "-q", "--no-checkout", REPOSITORIO_PRIVADO, str(pasta)], executar, sem_lfs)
    _git(["-C", str(pasta), "checkout", "-q", COMMIT_PRIVADO, "--", caminho_no_repositorio], executar, sem_lfs)
    _git(["-C", str(pasta), "lfs", "pull", "--include", caminho_no_repositorio], executar)
    return pasta / caminho_no_repositorio


def arquivo(nome: str, ambiente: Mapping[str, str] | None = None, executar: Executar = subprocess.run,
            entradas: Mapping[str, Entrada] = ENTRADAS, esperado: str | None = None,
            pasta: Path = PASTA_PRIVADA) -> Origem:  # fmt: skip
    """A entrada conferida pelo SHA-256 registrado: a cópia local ou, se faltar, a do repositório privado."""
    e = entradas[nome]
    if e.por_companhia and em_ci(ambiente):
        raise SystemExit("procedência: a tabela por companhia não é lida no GitHub Actions nem no CI")
    esperado = sha_registrado(nome) if esperado is None else esperado
    if e.local.exists() or e.privado is None:
        confere_sha(e.local, esperado)
        return Origem(nome, e.local, esperado, "local")
    caminho = do_repositorio_privado(e.privado, ambiente, executar, pasta)
    confere_sha(caminho, esperado)
    return Origem(nome, caminho, esperado, "repositório privado")
