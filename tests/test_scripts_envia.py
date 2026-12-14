"""O script de envio (scripts/envia.sh, regra de Roberto de 08/12/2026): cada recusa e o envio que passa.

Roda num repositório temporário com um remoto local (sem rede): nada aqui toca o remoto do projeto.
"""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
SCRIPT = RAIZ / "scripts" / "envia.sh"
LINHA = (
    "Desenvolvido com um agente de IA sob a direção de Roberto Chiocca · "
    "Built with an AI agent under Roberto Chiocca's direction"
)
BOA = f"Assunto\n\nCorpo.\n\n{LINHA}\n"
LINT = "All checks passed!\nRUFF 0\nAll done!\nBLACK 0\nSuccess: no issues found\nMYPY 0\n"

pytestmark = pytest.mark.skipif(shutil.which("bash") is None or shutil.which("git") is None, reason="sem bash ou git")


def _git(pasta: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=pasta, check=True, capture_output=True, text=True, env=_env()).stdout


def _env() -> dict[str, str]:
    e = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    pessoa = {"NAME": "Teste", "EMAIL": "teste@exemplo.invalid"}
    e.update({f"GIT_{papel}_{k}": v for papel in ("AUTHOR", "COMMITTER") for k, v in pessoa.items()})
    e.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
    return e


class Repo:
    def __init__(self, tmp: Path) -> None:
        self.remoto = tmp / "remoto.git"
        self.local = tmp / "local"
        subprocess.run(["git", "init", "-q", "--bare", "-b", "ramo", str(self.remoto)], check=True, env=_env())
        subprocess.run(["git", "init", "-q", "-b", "ramo", str(self.local)], check=True, env=_env())
        _git(self.local, "remote", "add", "origin", str(self.remoto))
        self.commit("base\n")
        _git(self.local, "push", "-q", "origin", "ramo")

    def commit(self, mensagem: str) -> str:
        n = len(list(self.local.glob("arquivo_*")))
        (self.local / f"arquivo_{n}").write_text(str(n), encoding="utf-8")
        _git(self.local, "add", ".")
        _git(self.local, "commit", "-q", "-m", mensagem)
        return _git(self.local, "rev-parse", "HEAD").strip()

    def suite(self, sha: str, corpo: str = LINT + "....\n12 passed\n", saida: str = "EXIT 0") -> Path:
        f = self.local.parent / f"suite_{sha[:7]}.txt"
        f.write_text(f"commit {sha}\n{corpo}{saida}\n", encoding="utf-8")
        return f

    def envia(self, sha: str, suite: Path, *extra: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(["bash", str(SCRIPT), sha, str(suite), *extra], cwd=self.local, capture_output=True,
                              text=True, env=_env())  # fmt: skip

    def no_remoto(self, ramo: str = "ramo") -> str:
        return subprocess.run(["git", "rev-parse", ramo], cwd=self.remoto, check=True, capture_output=True, text=True,
                              env=_env()).stdout.strip()  # fmt: skip

    def gh_pages(self) -> None:
        """Um gh-pages com o site oficial na raiz, já no remoto; o ramo de trabalho volta a ser o atual."""
        _git(self.local, "checkout", "-q", "--orphan", "gh-pages")
        _git(self.local, "rm", "-rq", "--cached", ".")
        for velho in self.local.glob("arquivo_*"):
            velho.unlink()
        (self.local / "index.html").write_text("oficial", encoding="utf-8")
        _git(self.local, "add", "index.html")
        _git(self.local, "commit", "-q", "-m", "site oficial")
        _git(self.local, "push", "-q", "origin", "gh-pages")

    def publica(self, mensagem: str, arquivos: dict[str, str]) -> str:
        for nome, conteudo in arquivos.items():
            (self.local / nome).parent.mkdir(parents=True, exist_ok=True)
            (self.local / nome).write_text(conteudo, encoding="utf-8")
            _git(self.local, "add", nome)
        _git(self.local, "commit", "-q", "-m", mensagem)
        return _git(self.local, "rev-parse", "HEAD").strip()


@pytest.fixture
def repo(tmp_path: Path) -> Repo:
    return Repo(tmp_path)


def _recusado(r: subprocess.CompletedProcess[str], motivo: str) -> None:
    assert r.returncode != 0
    assert "RECUSADO" in r.stderr and motivo in r.stderr, r.stderr


def test_envia_um_commit_com_a_suite_e_a_linha_da_direcao(repo: Repo) -> None:
    sha = repo.commit(BOA)
    r = repo.envia(sha, repo.suite(sha))
    assert r.returncode == 0, r.stderr
    assert repo.no_remoto() == sha


def test_recusa_sem_a_suite_ou_com_a_suite_de_outro_commit(repo: Repo) -> None:
    antes = repo.no_remoto()
    sha = repo.commit(BOA)
    _recusado(repo.envia(sha, repo.local.parent / "nao_existe.txt"), "a suíte não rodou")
    outra = repo.suite(sha)
    outra.write_text(f"commit {antes}\n12 passed\nEXIT 0\n", encoding="utf-8")
    _recusado(repo.envia(sha, outra), "primeira linha")
    assert repo.no_remoto() == antes


def test_recusa_suite_sem_exit_0_ou_com_failed(repo: Repo) -> None:
    antes = repo.no_remoto()
    sha = repo.commit(BOA)
    _recusado(repo.envia(sha, repo.suite(sha, saida="EXIT 1")), "EXIT 0")
    _recusado(repo.envia(sha, repo.suite(sha, corpo="FAILED tests/x.py::t\n")), "FAILED")
    assert repo.no_remoto() == antes


@pytest.mark.parametrize(
    ("lint", "motivo"),
    [
        (LINT.replace("RUFF 0\n", ""), "falta a saída do ruff"),
        (LINT.replace("BLACK 0\n", ""), "falta a saída do black"),
        (LINT.replace("MYPY 0\n", ""), "falta a saída do mypy"),
        (LINT.replace("RUFF 0", "RUFF 1"), "o ruff de"),
        (LINT.replace("BLACK 0", "BLACK 123"), "o black de"),
        (LINT.replace("MYPY 0", "MYPY 1"), "o mypy de"),
        (LINT + "MYPY 1\n", "a saída do mypy aparece mais de uma vez"),
        ("", "falta a saída do ruff"),
    ],
)
def test_recusa_sem_ruff_black_e_mypy_em_0_no_arquivo_da_suite(repo: Repo, lint: str, motivo: str) -> None:
    """Decisão de Roberto de 14/12/2026: o envio confere o que o CI confere (ruff, black e mypy, no mesmo commit)."""
    antes = repo.no_remoto()
    sha = repo.commit(BOA)
    _recusado(repo.envia(sha, repo.suite(sha, corpo=lint + "....\n12 passed\n")), motivo)
    assert repo.no_remoto() == antes


@pytest.mark.parametrize(
    ("mensagem", "motivo"),
    [
        ("Assunto\n\nCorpo.\n", "linha da direção"),
        (f"Assunto\n\nCorpo.\n{LINHA}\n", "linha em branco"),
        (f"Assunto\n\n{LINHA}\n\nCorpo depois.\n", "linha da direção"),
        (f"Assunto\n\nCo-Authored-By: Alguém <a@exemplo.invalid>\n\n{LINHA}\n", "linha proibida"),
        (f"Assunto\n\nhttps://claude.ai/code/session_x\n\n{LINHA}\n", "linha proibida"),
        (f"Assunto\n\nGenerated with uma ferramenta\n\n{LINHA}\n", "linha proibida"),
    ],
)
def test_recusa_mensagem_fora_da_regra(repo: Repo, mensagem: str, motivo: str) -> None:
    antes = repo.no_remoto()
    sha = repo.commit(mensagem)
    _recusado(repo.envia(sha, repo.suite(sha)), motivo)
    assert repo.no_remoto() == antes


def test_recusa_mais_de_um_commit_por_cima_do_remoto(repo: Repo) -> None:
    antes = repo.no_remoto()
    repo.commit(BOA)
    sha = repo.commit(BOA)
    _recusado(repo.envia(sha, repo.suite(sha)), "um commit só")
    assert repo.no_remoto() == antes


def test_o_readme_de_scripts_diz_em_pt_e_en_que_todo_envio_passa_pelo_script() -> None:
    texto = (RAIZ / "scripts" / "README.md").read_text(encoding="utf-8")
    assert "Todo envio de commit passa por [`envia.sh`](envia.sh)" in texto
    assert "Every commit push goes through [`envia.sh`](envia.sh)" in texto
    assert LINHA in SCRIPT.read_text(encoding="utf-8")
    pt, en = texto[texto.index("**PT.**") : texto.index("**EN.**")], texto[texto.index("**EN.**") :]
    for comando, marca in (("ruff check chiocca tests", "RUFF"), ("black --check chiocca tests", "BLACK"),
                           ("mypy chiocca tests", "MYPY")):  # fmt: skip
        assert f"`{comando}`" in pt and f"`{comando}`" in en and f"`{marca} 0`" in pt and f"`{marca} 0`" in en
        assert f'  {comando}; echo "{marca} $?"\n' in texto  # o comando do arquivo da suíte
    assert "decisão de Roberto de 14/12/2026" in pt and "Roberto's decision of 2026-12-14" in en


# ---- o gh-pages: a suíte do commit do site e a pasta (decisão de Roberto de 09/12/2026) ----


def _site(repo: Repo) -> str:
    """O commit de onde o site é montado, já enviado ao ramo de trabalho."""
    sha = repo.commit(BOA)
    assert repo.envia(sha, repo.suite(sha)).returncode == 0
    return sha


def test_publica_no_gh_pages_com_a_suite_do_commit_do_site_e_so_dentro_da_pasta(repo: Repo) -> None:
    site = _site(repo)
    repo.gh_pages()
    pub = repo.publica(f"Prévia, site do commit {site[:7]}\n\n{LINHA}\n", {"previa-mapa/index.html": "prévia"})
    r = repo.envia(pub, repo.suite(site), "gh-pages", "previa-mapa/")
    assert r.returncode == 0, r.stderr
    assert repo.no_remoto("gh-pages") == pub


def test_gh_pages_recusa_sem_o_commit_do_site_ou_com_a_suite_de_outro_commit(repo: Repo) -> None:
    site = _site(repo)
    repo.gh_pages()
    antes = repo.no_remoto("gh-pages")
    sem = repo.publica(f"Prévia\n\n{LINHA}\n", {"previa-mapa/index.html": "prévia"})
    _recusado(repo.envia(sem, repo.suite(site), "gh-pages", "previa-mapa"), "site do commit")
    _git(repo.local, "reset", "-q", "--hard", "HEAD~1")
    pub = repo.publica(f"Prévia, site do commit {site[:7]}\n\n{LINHA}\n", {"previa-mapa/index.html": "prévia"})
    _recusado(repo.envia(pub, repo.suite(pub), "gh-pages", "previa-mapa"), "primeira linha")
    assert repo.no_remoto("gh-pages") == antes


def test_gh_pages_recusa_mudanca_fora_da_pasta(repo: Repo) -> None:
    site = _site(repo)
    repo.gh_pages()
    antes = repo.no_remoto("gh-pages")
    pub = repo.publica(f"Prévia, site do commit {site[:7]}\n\n{LINHA}\n",
                       {"previa-mapa/index.html": "prévia", "index.html": "mudou o oficial"})  # fmt: skip
    _recusado(repo.envia(pub, repo.suite(site), "gh-pages", "previa-mapa/"), "fora de previa-mapa/")
    assert repo.no_remoto("gh-pages") == antes


def test_gh_pages_recusa_site_de_commit_que_nao_esta_em_ramo_remoto(repo: Repo) -> None:
    local = repo.commit(BOA)  # não enviado
    repo.gh_pages()
    antes = repo.no_remoto("gh-pages")
    pub = repo.publica(f"Prévia, site do commit {local[:7]}\n\n{LINHA}\n", {"previa-mapa/index.html": "prévia"})
    _recusado(repo.envia(pub, repo.suite(local), "gh-pages", "previa-mapa"), "nenhum ramo remoto")
    assert repo.no_remoto("gh-pages") == antes


def test_o_readme_de_scripts_explica_o_gh_pages_em_pt_e_en() -> None:
    texto = (RAIZ / "scripts" / "README.md").read_text(encoding="utf-8")
    assert "No gh-pages, a suíte é a do commit de onde o site foi montado" in texto
    assert "On gh-pages, the suite is that of the commit the site was built from" in texto
