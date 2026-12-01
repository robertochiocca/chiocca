"""A procedência dos dados do laboratório (seção 4 da proposta aprovada em 30/11/2026): o SHA-256 dos registros, o
repositório privado só neste ambiente, nunca no GitHub Actions nem no CI (acréscimo d), e nenhuma credencial em log."""

from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path
from typing import Any

import pytest

from chiocca.base import RAIZ
from chiocca.eua import sec
from chiocca.laboratorio import procedencia
from chiocca.laboratorio.procedencia import Entrada

TOKEN = "ghp_" + "a1B2c3D4e5F6g7H8i9J0k1L2"


class Git:
    """Um git falso: guarda as chamadas e cria o arquivo pedido no checkout."""

    def __init__(self, conteudo: bytes = b"dados", falha: str | None = None) -> None:
        self.chamadas: list[tuple[list[str], dict[str, Any]]] = []
        self.conteudo, self.falha = conteudo, falha

    def __call__(self, args: list[str], **kw: Any) -> subprocess.CompletedProcess[str]:
        self.chamadas.append((args, kw))
        if self.falha:
            return subprocess.CompletedProcess(args, 128, "", self.falha)
        if "checkout" in args:
            destino = Path(args[args.index("-C") + 1]) / args[-1]
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_bytes(self.conteudo)
        if "clone" in args:
            (Path(args[-1]) / ".git").mkdir(parents=True)
        return subprocess.CompletedProcess(args, 0, "", "")


def test_em_ci() -> None:
    assert procedencia.em_ci({"CI": "true"}) and procedencia.em_ci({"GITHUB_ACTIONS": "true"})
    assert not procedencia.em_ci({}) and not procedencia.em_ci({"CI": "false"}) and not procedencia.em_ci({"CI": ""})


def test_nunca_no_ci(tmp_path: Path) -> None:
    git = Git()
    entradas = {"tabela_eua": Entrada(tmp_path / "t.csv.gz", "eua/t.csv.gz", por_companhia=True),
                "submissions": Entrada(tmp_path / "s.zip", "eua/s.zip", por_companhia=False)}  # fmt: skip
    for ambiente in ({"CI": "true"}, {"GITHUB_ACTIONS": "true"}):
        with pytest.raises(SystemExit, match="não é lida no GitHub Actions nem no CI"):
            procedencia.arquivo("tabela_eua", ambiente, git, entradas, "0" * 64, tmp_path / "privado")
        with pytest.raises(SystemExit, match="repositório privado não é lido"):
            procedencia.arquivo("submissions", ambiente, git, entradas, "0" * 64, tmp_path / "privado")
    assert git.chamadas == []  # nenhum git chamado no CI


def test_sem_credencial_no_texto() -> None:
    texto = procedencia.sem_credencial(
        f"fatal: https://roberto:{TOKEN}@github.com/x falhou; Authorization: Bearer abc123; token={TOKEN}; {TOKEN}"
    )
    assert TOKEN not in texto and "roberto:" not in texto and "abc123" not in texto
    assert "***@github.com/x" in texto
    assert (
        procedencia.sem_credencial("nada a esconder em https://github.com/x")
        == "nada a esconder em https://github.com/x"
    )


def test_endereco_sem_credencial() -> None:
    assert "@" not in procedencia.REPOSITORIO_PRIVADO
    procedencia.confere_endereco(procedencia.REPOSITORIO_PRIVADO)
    for url in (f"https://x:{TOKEN}@github.com/r", "https://token@github.com/r"):
        with pytest.raises(SystemExit, match="não pode ter credencial"):
            procedencia.confere_endereco(url)


def test_do_repositorio_privado_no_commit_dos_dados_com_saida_capturada(tmp_path: Path) -> None:
    git = Git()
    caminho = procedencia.do_repositorio_privado("eua/2026-11-29/x.zip", {}, git, tmp_path / "privado")
    assert caminho.read_bytes() == b"dados"
    comandos = [c[0] for c in git.chamadas]
    assert comandos[0][:4] == ["git", "clone", "-q", "--no-checkout"] and procedencia.REPOSITORIO_PRIVADO in comandos[0]
    assert procedencia.COMMIT_PRIVADO in comandos[1] and comandos[2][-3:] == ["pull", "--include",
                                                                                 "eua/2026-11-29/x.zip"]  # fmt: skip
    assert all(kw["capture_output"] and kw["env"]["GIT_TERMINAL_PROMPT"] == "0" for _, kw in git.chamadas)
    assert not any("@" in a for c in comandos for a in c)


def test_erro_do_git_sem_credencial(tmp_path: Path) -> None:
    git = Git(falha=f"remote: x\nfatal: could not read from https://u:{TOKEN}@github.com/r")
    with pytest.raises(SystemExit) as e:
        procedencia.do_repositorio_privado("eua/x.zip", {}, git, tmp_path / "privado")
    assert "o git falhou" in str(e.value) and TOKEN not in str(e.value) and "u:" not in str(e.value)


def test_arquivo_local_ou_do_repositorio_privado_pelo_sha(tmp_path: Path) -> None:
    local = tmp_path / "s.zip"
    local.write_bytes(b"local")
    sha_local = hashlib.sha256(b"local").hexdigest()
    entradas = {"submissions": Entrada(local, "eua/s.zip", por_companhia=False)}
    o = procedencia.arquivo("submissions", {}, Git(), entradas, sha_local, tmp_path / "privado")
    assert (o.caminho, o.origem) == (local, "local")
    with pytest.raises(SystemExit, match="SHA-256 registrado"):
        procedencia.arquivo("submissions", {}, Git(), entradas, "0" * 64, tmp_path / "privado")
    local.unlink()
    o = procedencia.arquivo("submissions", {}, Git(b"dados"), entradas, hashlib.sha256(b"dados").hexdigest(),
                            tmp_path / "privado")  # fmt: skip
    assert o.origem == "repositório privado" and o.caminho == tmp_path / "privado" / "eua/s.zip"
    sem_privado = {"submissions": Entrada(tmp_path / "falta.zip", None, por_companhia=False)}
    with pytest.raises(SystemExit, match="não baixa"):
        procedencia.arquivo("submissions", {}, Git(), sem_privado, "0" * 64)


def test_sha_dos_registros_versionados() -> None:
    registro = json.loads((RAIZ / "docs" / "eua_depois_do_resultado.json").read_text(encoding="utf-8"))
    assert procedencia.sha_registrado("tabela_eua") == registro["execucao"]["tabela_sha256"]
    linhas = {x["arquivo"]: x["sha256"] for x in sec.le_manifesto()}
    assert procedencia.sha_registrado("submissions") == linhas["edgar/submissions.zip"]
    assert len(procedencia.sha_registrado("fsds")) == 64
    with pytest.raises(SystemExit, match="desconhecida"):
        procedencia.sha_registrado("outra")
    assert procedencia.COMMIT_PRIVADO.startswith("360bb0a")
    assert procedencia.PASTA_PRIVADA.relative_to(RAIZ).parts[:2] == ("data", "privado")
    assert "data/privado/" in (RAIZ / ".gitignore").read_text(encoding="utf-8").splitlines()

    def ignorado(caminho: str) -> bool:
        return subprocess.run(["git", "check-ignore", "-q", caminho], cwd=RAIZ, check=False).returncode == 0

    # os resultados agregados vão para o Git; os intermediários, não
    assert not ignorado("docs/laboratorio/resultados/x.json") and ignorado("resultados/laboratorio/x.csv")
