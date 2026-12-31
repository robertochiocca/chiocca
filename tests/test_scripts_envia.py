"""O script de envio (scripts/envia.sh, regra de Roberto de 08/12/2026; num comando só, decisão de Roberto de
21/12/2026): cada recusa, a ordem dos envios e o envio que passa.

Roda em repositórios temporários com remotos locais (sem rede): nada aqui toca o remoto do projeto. As ferramentas da
conferência (ruff, black, mypy e o python da suíte, da trava e da verificação de fim de sessão) são trocadas por
programas de teste no PATH, cada um com o código de saída que o teste pede; o próprio script roda de verdade.
"""

from __future__ import annotations

import os
import shutil
import stat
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

pytestmark = pytest.mark.skipif(shutil.which("bash") is None or shutil.which("git") is None, reason="sem bash ou git")

FERRAMENTA = """#!/bin/sh
echo "$0 $*" >> "$FALSO_LOG"
nome=$(basename "$0" | tr '[:lower:]' '[:upper:]')
eval "saida=\\${FALSO_$nome:-0}"
exit "$saida"
"""
PYTHON = """#!/bin/sh
echo "python $*" >> "$FALSO_LOG"
case "$*" in
  "-m chiocca.inventario_dados_brutos --conferir") echo "0 problemas"; exit "${FALSO_TRAVA:-0}" ;;
  "-m pytest"*) printf '%s\\n' "${FALSO_PYTEST_SAIDA:-12 passed}"; exit "${FALSO_PYTEST:-0}" ;;
  "-m chiocca.mapa_dos_arquivos --fim-de-sessao"*) echo "Nada só no ambiente"; exit "${FALSO_FIM:-0}" ;;
esac
echo "python de teste: comando inesperado $*" >&2
exit 99
"""
GH = """#!/bin/sh
echo "gh $*" >> "$FALSO_LOG"
echo "${FALSO_GH_SAIDA-success}"
exit "${FALSO_GH:-0}"
"""


def _env() -> dict[str, str]:
    e = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "CHIOCCA_", "FALSO_"))}
    pessoa = {"NAME": "Teste", "EMAIL": "teste@exemplo.invalid"}
    e.update({f"GIT_{papel}_{k}": v for papel in ("AUTHOR", "COMMITTER") for k, v in pessoa.items()})
    e.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
    return e


def _git(pasta: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=pasta, check=True, capture_output=True, text=True, env=_env()).stdout


def _clone(tmp: Path, nome: str, ramo: str) -> tuple[Path, Path]:
    """Um repositório com o próprio remoto local, com um commit já enviado."""
    remoto, local = tmp / f"{nome}.git", tmp / nome
    subprocess.run(["git", "init", "-q", "--bare", "-b", ramo, str(remoto)], check=True, env=_env())
    subprocess.run(["git", "init", "-q", "-b", ramo, str(local)], check=True, env=_env())
    _git(local, "remote", "add", "origin", str(remoto))
    (local / "LEIAME").write_text(nome, encoding="utf-8")
    _git(local, "add", ".")
    _git(local, "commit", "-q", "-m", f"base\n\n{LINHA}\n")
    _git(local, "push", "-q", "origin", ramo)
    return remoto, local


class Repo:
    def __init__(self, tmp: Path) -> None:
        self.tmp = tmp
        self.remoto, self.local = _clone(tmp, "local", "ramo")
        self.remoto_db, self.dados_brutos = _clone(tmp, "dados-brutos", "dados-brutos")
        self.remoto_priv, self.privados = _clone(tmp, "chiocca-dados-privados", "main")
        self.bin = tmp / "bin"
        self.bin.mkdir()
        for nome, texto in (("ruff", FERRAMENTA), ("black", FERRAMENTA), ("mypy", FERRAMENTA), ("python", PYTHON),
                            ("gh", GH)):  # fmt: skip
            (self.bin / nome).write_text(texto, encoding="utf-8")
            (self.bin / nome).chmod((self.bin / nome).stat().st_mode | stat.S_IEXEC)
        self.log = tmp / "ferramentas.log"
        self.suites = tmp / "suites"

    def commit(self, mensagem: str) -> str:
        n = len(list(self.local.glob("arquivo_*")))
        (self.local / f"arquivo_{n}").write_text(str(n), encoding="utf-8")
        _git(self.local, "add", ".")
        _git(self.local, "commit", "-q", "-m", mensagem)
        return _git(self.local, "rev-parse", "HEAD").strip()

    def envia(self, sha: str, *extra: str, **falsos: str) -> subprocess.CompletedProcess[str]:
        env = _env() | {"PATH": f"{self.bin}{os.pathsep}{os.environ['PATH']}", "FALSO_LOG": str(self.log),
                        "CHIOCCA_DADOS_BRUTOS": str(self.dados_brutos), "CHIOCCA_PRIVADOS": str(self.privados),
                        "CHIOCCA_SUITES": str(self.suites)}  # fmt: skip
        env |= {f"FALSO_{k.upper()}": v for k, v in falsos.items()}
        return subprocess.run(["bash", str(SCRIPT), sha, *extra], cwd=self.local, capture_output=True, text=True,
                              env=env)  # fmt: skip

    @staticmethod
    def no_remoto(remoto: Path, ramo: str) -> str:
        return subprocess.run(["git", "rev-parse", ramo], cwd=remoto, check=True, capture_output=True, text=True,
                              env=_env()).stdout.strip()  # fmt: skip

    def remotos(self) -> tuple[str, str, str]:
        return (self.no_remoto(self.remoto, "ramo"), self.no_remoto(self.remoto_db, "dados-brutos"),
                self.no_remoto(self.remoto_priv, "main"))  # fmt: skip

    def gh_pages(self) -> None:
        """Um gh-pages com o site oficial na raiz, já no remoto; o ramo de trabalho volta a ser o atual."""
        _git(self.local, "checkout", "-q", "--orphan", "gh-pages")
        _git(self.local, "rm", "-rq", "--cached", ".")
        for velho in [*self.local.glob("arquivo_*"), self.local / "LEIAME"]:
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


def test_envia_um_commit_depois_da_suite_da_trava_e_da_verificacao(repo: Repo) -> None:
    sha = repo.commit(BOA)
    r = repo.envia(sha)
    assert r.returncode == 0, r.stderr
    assert repo.no_remoto(repo.remoto, "ramo") == sha
    suite = repo.suites / f"suite_{sha[:7]}.txt"
    linhas = suite.read_text(encoding="utf-8").splitlines()
    assert linhas[0] == f"commit {sha}" and linhas[-1] == "EXIT 0"
    for marca in ("RUFF 0", "BLACK 0", "MYPY 0", "TRAVA 0"):
        assert linhas.count(marca) == 1
    chamadas = repo.log.read_text(encoding="utf-8")
    for comando in ("ruff check chiocca tests", "black --check chiocca tests", "mypy chiocca tests",
                    "python -m chiocca.inventario_dados_brutos --conferir", "python -m pytest -q"):  # fmt: skip
        assert comando in chiocca_sem_caminho(chamadas)
    assert (f"python -m chiocca.mapa_dos_arquivos --fim-de-sessao --envio {sha} --repositorio {repo.dados_brutos} "
            f"--repositorio {repo.privados}") in chamadas  # fmt: skip
    assert r.stdout.rstrip().endswith(
        f"Enviado:\n  dados-brutos: nada pendente\n  chiocca-dados-privados: nada pendente\n  local (ramo): {sha}\n"
        f"Suíte: {suite}"
    )
    # a cópia de trabalho temporária da suíte não fica
    assert _git(repo.local, "worktree", "list").count("\n") == 1


def chiocca_sem_caminho(log: str) -> str:
    """O log das ferramentas de teste sem o caminho da pasta bin/ (a primeira palavra de cada linha é o programa)."""
    return "\n".join(" ".join([Path(x.split(" ", 1)[0]).name, *x.split(" ", 1)[1:]]) for x in log.splitlines())


@pytest.mark.parametrize(
    ("falsos", "motivo"),
    [
        ({"ruff": "1"}, "o ruff de"),
        ({"black": "123"}, "o black de"),
        ({"mypy": "1"}, "o mypy de"),
        ({"trava": "1"}, "a trava do inventário de"),
        ({"pytest": "1"}, "não terminou com EXIT 0"),
        ({"pytest_saida": "FAILED tests/x.py::t"}, "há FAILED"),
        ({"fim": "1"}, "a verificação de fim de sessão achou algo só no ambiente"),
    ],
)
def test_recusa_sem_nada_enviado_se_alguma_conferencia_falha(repo: Repo, falsos: dict[str, str], motivo: str) -> None:
    """Decisão de Roberto de 21/12/2026: parar no primeiro erro sem enviar nada, nem o pendente das cópias de dados."""
    (repo.dados_brutos / "novo.csv").write_text("a\n", encoding="utf-8")
    (repo.privados / "novo.pdf").write_text("%PDF", encoding="utf-8")
    antes = repo.remotos()
    sha = repo.commit(BOA)
    _recusado(repo.envia(sha, **falsos), motivo)
    assert repo.remotos() == antes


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
    antes = repo.remotos()
    sha = repo.commit(mensagem)
    _recusado(repo.envia(sha), motivo)
    assert repo.remotos() == antes
    assert not repo.log.exists()  # a mensagem é conferida antes de rodar qualquer coisa


def test_recusa_mais_de_um_commit_por_cima_do_remoto(repo: Repo) -> None:
    antes = repo.remotos()
    repo.commit(BOA)
    sha = repo.commit(BOA)
    _recusado(repo.envia(sha), "um commit só")
    assert repo.remotos() == antes


def test_o_pendente_das_copias_de_dados_vai_antes_do_commit_sem_force_push(repo: Repo) -> None:
    (repo.dados_brutos / "cvm").mkdir()
    (repo.dados_brutos / "cvm" / "novo.csv").write_text("a\n", encoding="utf-8")
    (repo.dados_brutos / "LEIAME").write_text("mudou", encoding="utf-8")
    (repo.privados / "novo.pdf").write_text("%PDF", encoding="utf-8")
    sha = repo.commit(BOA)
    r = repo.envia(sha)
    assert r.returncode == 0, r.stderr
    principal, db, priv = repo.remotos()
    assert principal == sha
    assert db == _git(repo.dados_brutos, "rev-parse", "HEAD").strip() != ""
    assert priv == _git(repo.privados, "rev-parse", "HEAD").strip()
    assert _git(repo.dados_brutos, "status", "--porcelain") == "" and _git(repo.privados, "status", "--porcelain") == ""
    mensagem = _git(repo.dados_brutos, "log", "-1", "--format=%B")
    assert mensagem.startswith(f"Arquivos pendentes, enviados com o commit {sha[:7]} do ramo\n")
    assert "- A\tcvm/novo.csv" in mensagem and "- M\tLEIAME" in mensagem
    assert mensagem.rstrip("\n").endswith(f"\n\n{LINHA}")
    assert (
        f"  dados-brutos (dados-brutos): {db}\n  chiocca-dados-privados (main): {priv}\n  local (ramo): {sha}"
        in r.stdout
    )
    # as conferências viram o commit local do pendente (a trava lê o que vai ser enviado)
    assert r.stdout.index("commit local do pendente de dados-brutos") < r.stdout.index("suíte de")


def test_commits_locais_ja_feitos_nas_copias_de_dados_tambem_vao(repo: Repo) -> None:
    (repo.privados / "a.txt").write_text("a", encoding="utf-8")
    _git(repo.privados, "add", "a.txt")
    _git(repo.privados, "commit", "-q", "-m", f"A\n\n{LINHA}\n")
    local = _git(repo.privados, "rev-parse", "HEAD").strip()
    sha = repo.commit(BOA)
    assert repo.envia(sha).returncode == 0
    assert repo.no_remoto(repo.remoto_priv, "main") == local


def test_recusa_envio_das_copias_de_dados_que_reescreveria_o_remoto(repo: Repo) -> None:
    """Sem force push: se o remoto do privado andou por outro lado, o envio para antes do commit do main."""
    outro = repo.tmp / "outro-privado"
    subprocess.run(["git", "clone", "-q", str(repo.remoto_priv), str(outro)], check=True, env=_env())
    (outro / "b.txt").write_text("b", encoding="utf-8")
    _git(outro, "add", "b.txt")
    _git(outro, "commit", "-q", "-m", f"B\n\n{LINHA}\n")
    _git(outro, "push", "-q", "origin", "main")
    (repo.privados / "a.txt").write_text("a", encoding="utf-8")
    antes = repo.remotos()
    sha = repo.commit(BOA)
    _recusado(repo.envia(sha), "não aceitaria o envio a main sem force push")
    assert repo.remotos() == antes  # nem o privado, nem o main


@pytest.mark.skipif(shutil.which("git-lfs") is None, reason="sem git-lfs")
def test_arquivo_de_mais_de_50_mb_no_privado_vai_pelo_git_lfs(repo: Repo) -> None:
    grande = repo.privados / "eua" / "grande.zip"
    grande.parent.mkdir()
    with grande.open("wb") as f:
        f.truncate(52428801)  # um byte acima de 50 MB, sem ocupar o disco
    (repo.privados / "pequeno.txt").write_text("p", encoding="utf-8")
    (repo.dados_brutos / "grande_no_dados_brutos.csv").write_text("o dados-brutos não usa LFS", encoding="utf-8")
    sha = repo.commit(BOA)
    r = repo.envia(sha)
    assert r.returncode == 0, r.stderr
    atributos = (repo.privados / ".gitattributes").read_text(encoding="utf-8")
    assert "eua/grande.zip filter=lfs diff=lfs merge=lfs -text" in atributos and "pequeno" not in atributos
    remoto = repo.remoto_priv
    ponteiro = subprocess.run(["git", "show", "main:eua/grande.zip"], cwd=remoto, check=True, capture_output=True,
                              env=_env()).stdout  # fmt: skip
    assert ponteiro.startswith(b"version https://git-lfs.github.com/spec/v1\n") and len(ponteiro) < 200
    assert subprocess.run(["git", "show", "main:pequeno.txt"], cwd=remoto, check=True, capture_output=True,
                          env=_env()).stdout == b"p"  # fmt: skip
    assert not (repo.dados_brutos / ".gitattributes").exists()


def test_o_readme_de_scripts_diz_em_pt_e_en_que_todo_envio_passa_pelo_script() -> None:
    texto = (RAIZ / "scripts" / "README.md").read_text(encoding="utf-8")
    assert "Todo envio de commit passa por [`envia.sh`](envia.sh)" in texto
    assert "Every commit push goes through [`envia.sh`](envia.sh)" in texto
    assert LINHA in SCRIPT.read_text(encoding="utf-8")
    pt, en = texto[texto.index("**PT.**") : texto.index("**EN.**")], texto[texto.index("**EN.**") :]
    for comando in ("ruff check chiocca tests", "black --check chiocca tests", "mypy chiocca tests",
                    "python -m chiocca.inventario_dados_brutos --conferir", "python -m pytest",
                    "python -m chiocca.mapa_dos_arquivos --fim-de-sessao --envio SHA"):  # fmt: skip
        assert f"`{comando}`" in pt and f"`{comando}`" in en
        assert comando.replace(" --envio SHA", "") in SCRIPT.read_text(encoding="utf-8")
    assert "decisão de Roberto de 21/12/2026" in pt and "Roberto's decision of 2026-12-21" in en
    assert "Git LFS" in pt and "Git LFS" in en and "50 MB" in pt and "50 MB" in en


# ---- só os dados: a guarda da coleta (pedido de Roberto de 27/12/2026) ----


TITULO = "Guarda da coleta · Collection storage"


def _pendente(repo: Repo) -> None:
    (repo.dados_brutos / "manifesto.csv").write_text("a\n", encoding="utf-8")
    (repo.privados / "novo.zip").write_text("PK", encoding="utf-8")


def test_so_dados_envia_o_pendente_das_copias_sem_commit_do_codigo(repo: Repo) -> None:
    _pendente(repo)
    codigo = repo.no_remoto(repo.remoto, "ramo")
    _git(repo.local, "checkout", "-q", "--detach")  # a sessão agendada fica no commit do main, sem ramo
    r = repo.envia("--so-dados", TITULO)
    assert r.returncode == 0, r.stderr
    principal, db, priv = repo.remotos()
    assert principal == codigo  # nada do código vai junto
    assert db == _git(repo.dados_brutos, "rev-parse", "HEAD").strip()
    assert priv == _git(repo.privados, "rev-parse", "HEAD").strip()
    for copia, arquivo in ((repo.dados_brutos, "manifesto.csv"), (repo.privados, "novo.zip")):
        mensagem = _git(copia, "log", "-1", "--format=%B")
        assert mensagem.startswith(f"{TITULO}\n\n") and f"- A\t{arquivo}" in mensagem
        assert mensagem.rstrip("\n").endswith(f"\n\n{LINHA}")
    chamadas = repo.log.read_text(encoding="utf-8")
    # só o workflow do CI: os agendados (a coleta e a checagem do mês) também ficam no commit do main
    assert f"gh api repos/robertochiocca/chiocca/actions/workflows/ci.yml/runs?head_sha={codigo}&per_page=1" in chamadas
    assert f"python -m chiocca.mapa_dos_arquivos --fim-de-sessao --envio {codigo}" in chamadas
    assert "-m pytest" not in chamadas and "Suíte" not in r.stdout


def test_so_dados_sem_nada_pendente_nao_envia_nada(repo: Repo) -> None:
    antes = repo.remotos()
    r = repo.envia("--so-dados", TITULO)
    assert r.returncode == 0, r.stderr
    assert "dados-brutos: nada pendente" in r.stdout and "chiocca-dados-privados: nada pendente" in r.stdout
    assert repo.remotos() == antes


@pytest.mark.parametrize(
    ("falsos", "motivo"),
    [
        ({"gh": "1"}, "o GitHub não disse o CI"),
        ({"gh_saida": ""}, "não está verde"),
        ({"gh_saida": "failure"}, "não está verde (failure)"),
        ({"gh_saida": "sem resultado"}, "não está verde (sem resultado)"),
        ({"fim": "1"}, "a verificação de fim de sessão achou algo só no ambiente"),
    ],
)
def test_so_dados_recusa_sem_o_ci_verde_do_commit(repo: Repo, falsos: dict[str, str], motivo: str) -> None:
    _pendente(repo)
    antes = repo.remotos()
    _recusado(repo.envia("--so-dados", TITULO, **falsos), motivo)
    assert repo.remotos() == antes


def test_so_dados_recusa_mudanca_local_no_codigo_e_titulo_vazio(repo: Repo) -> None:
    _pendente(repo)
    antes = repo.remotos()
    _recusado(repo.envia("--so-dados"), "uso:")
    _recusado(repo.envia("--so-dados", ""), "uso:")
    (repo.local / "LEIAME").write_text("mudou", encoding="utf-8")
    _recusado(repo.envia("--so-dados", TITULO), "há mudança local no código")
    assert repo.remotos() == antes


def test_o_readme_de_scripts_explica_o_so_dados_em_pt_e_en() -> None:
    paragrafos = (RAIZ / "scripts" / "README.md").read_text(encoding="utf-8").split("\n\n")
    for comeco, ci in (("**PT.** Com `--so-dados`", "o CI do GitHub verde em todos os jobs"),
                       ("**EN.** With `--so-dados`", "a green GitHub CI in every job")):  # fmt: skip
        (p,) = [x for x in paragrafos if x.startswith(comeco)]
        assert ci in p and "[`guarda_a_coleta.sh`](guarda_a_coleta.sh)" in p


# ---- o gh-pages: a suíte do commit do site e a pasta (decisão de Roberto de 09/12/2026) ----


def _site(repo: Repo) -> str:
    """O commit de onde o site é montado, já enviado ao ramo de trabalho."""
    sha = repo.commit(BOA)
    assert repo.envia(sha).returncode == 0
    return sha


def test_publica_no_gh_pages_com_a_suite_do_commit_do_site_e_so_dentro_da_pasta(repo: Repo) -> None:
    site = _site(repo)
    repo.gh_pages()
    pub = repo.publica(f"Prévia, site do commit {site[:7]}\n\n{LINHA}\n", {"previa-mapa/index.html": "prévia"})
    r = repo.envia(pub, "gh-pages", "previa-mapa/")
    assert r.returncode == 0, r.stderr
    assert repo.no_remoto(repo.remoto, "gh-pages") == pub
    assert (repo.suites / f"suite_{site[:7]}.txt").read_text(encoding="utf-8").startswith(f"commit {site}\n")


def test_gh_pages_recusa_sem_o_commit_do_site(repo: Repo) -> None:
    site = _site(repo)
    repo.gh_pages()
    antes = repo.no_remoto(repo.remoto, "gh-pages")
    sem = repo.publica(f"Prévia\n\n{LINHA}\n", {"previa-mapa/index.html": "prévia"})
    _recusado(repo.envia(sem, "gh-pages", "previa-mapa"), "site do commit")
    assert site and repo.no_remoto(repo.remoto, "gh-pages") == antes


def test_gh_pages_recusa_mudanca_fora_da_pasta(repo: Repo) -> None:
    site = _site(repo)
    repo.gh_pages()
    antes = repo.no_remoto(repo.remoto, "gh-pages")
    pub = repo.publica(f"Prévia, site do commit {site[:7]}\n\n{LINHA}\n",
                       {"previa-mapa/index.html": "prévia", "index.html": "mudou o oficial"})  # fmt: skip
    _recusado(repo.envia(pub, "gh-pages", "previa-mapa/"), "fora de previa-mapa/")
    assert repo.no_remoto(repo.remoto, "gh-pages") == antes


def test_gh_pages_recusa_site_de_commit_que_nao_esta_em_ramo_remoto(repo: Repo) -> None:
    local = repo.commit(BOA)  # não enviado
    repo.gh_pages()
    antes = repo.no_remoto(repo.remoto, "gh-pages")
    pub = repo.publica(f"Prévia, site do commit {local[:7]}\n\n{LINHA}\n", {"previa-mapa/index.html": "prévia"})
    _recusado(repo.envia(pub, "gh-pages", "previa-mapa"), "nenhum ramo remoto")
    assert repo.no_remoto(repo.remoto, "gh-pages") == antes


def test_o_readme_de_scripts_explica_o_gh_pages_em_pt_e_en() -> None:
    texto = (RAIZ / "scripts" / "README.md").read_text(encoding="utf-8")
    assert "No gh-pages, a suíte é a do commit de onde o site foi montado" in texto
    assert "On gh-pages, the suite is that of the commit the site was built from" in texto
