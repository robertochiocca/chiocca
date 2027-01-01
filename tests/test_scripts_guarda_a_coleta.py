"""O comando da sessão agendada da coleta (scripts/guarda_a_coleta.sh, pedido de Roberto de 27/12/2026): prepara as
cópias de trabalho dos dados, guarda o que mudou e envia só isso.

Roda em repositórios temporários com remotos locais, sem rede e sem a CVM: a guarda de verdade é trocada por um programa
de teste que grava um arquivo inventado; os dois scripts rodam de verdade."""

from __future__ import annotations

import os
import shutil
import stat
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from chiocca import inventario_dados_brutos as inventario
from tests.test_scripts_envia import GH, LINHA, RAIZ, _clone, _env, _git

SCRIPTS = RAIZ / "scripts"
pytestmark = pytest.mark.skipif(shutil.which("bash") is None or shutil.which("git") is None, reason="sem bash ou git")

PYTHON = """#!/bin/sh
echo "python $*" >> "$FALSO_LOG"
case "$*" in
  "-c "*) exit 0 ;;
  "-m chiocca.coleta_semanal guardar --dados-brutos "*)
    echo "olhado em $FALSO_OLHADO, 100 arquivos"
    for nome in $FALSO_NOVOS; do
      echo "$nome,$6" >> "$5/manifesto.csv"; echo PK > "$7/$nome"; echo "cvm/$nome"
    done
    exit "${FALSO_GUARDAR:-0}" ;;
  "-m chiocca.dois_bracos.guarda corte --dados-brutos "*)
    echo "dfp_do_corte.zip,$6" >> "$5/manifesto.csv"; echo PK > "$7/dfp_do_corte.zip"
    exit "${FALSO_CORTE:-0}" ;;
  "-m chiocca.mapa_dos_arquivos --fim-de-sessao"*) exit 0 ;;
esac
echo "python de teste: comando inesperado $*" >&2
exit 99
"""


class Sessao:
    """As pastas de uma sessão nova: cada repositório num clone raso, só com o ramo padrão, um ao lado do outro. Os
    ramos de dados do chiocca só existem no remoto."""

    def __init__(self, tmp: Path) -> None:
        self.remoto, self.local = _clone(tmp, "chiocca", "main")
        self.remoto_priv, self.privados = _clone(tmp, "chiocca-dados-privados", "main")
        (self.local / "scripts").mkdir()
        for nome in ("envia.sh", "guarda_a_coleta.sh"):
            shutil.copy(SCRIPTS / nome, self.local / "scripts" / nome)
        _git(self.local, "add", ".")
        _git(self.local, "commit", "-q", "-m", f"scripts\n\n{LINHA}\n")
        _git(self.local, "push", "-q", "origin", "main")
        for ramo in ("dados-brutos", "estudo-2-dados"):
            _git(self.local, "checkout", "-q", "--orphan", ramo)
            _git(self.local, "rm", "-rqf", ".")
            (self.local / "manifesto.csv").write_text("arquivo\n", encoding="utf-8")
            _git(self.local, "add", "manifesto.csv")
            _git(self.local, "commit", "-q", "-m", ramo)
            _git(self.local, "push", "-q", "origin", ramo)
        for remoto, local in ((self.remoto, self.local), (self.remoto_priv, self.privados)):
            shutil.rmtree(local)
            subprocess.run(["git", "clone", "-q", "--depth", "1", f"file://{remoto}", str(local)], check=True,
                           env=_env())  # fmt: skip
        _git(self.local, "checkout", "-q", "--detach")
        self.bin, self.log = tmp / "bin", tmp / "ferramentas.log"
        self.bin.mkdir()
        for nome, texto in (("python", PYTHON), ("gh", GH)):
            (self.bin / nome).write_text(texto, encoding="utf-8")
            (self.bin / nome).chmod((self.bin / nome).stat().st_mode | stat.S_IEXEC)

    def roda(self, novos: str = "", olhado_ha: float = 6, opcoes: tuple[str, ...] = (),
             **falsos: str) -> subprocess.CompletedProcess[str]:  # fmt: skip
        olhado = (datetime.now(timezone.utc) - timedelta(days=olhado_ha)).strftime("%Y-%m-%dT%H:%M:%SZ")
        env = _env() | {"PATH": f"{self.bin}{os.pathsep}{os.environ['PATH']}", "FALSO_LOG": str(self.log),
                        "FALSO_NOVOS": novos, "FALSO_OLHADO": olhado}  # fmt: skip
        env |= {f"FALSO_{k.upper()}": v for k, v in falsos.items()}
        return subprocess.run(["bash", "scripts/guarda_a_coleta.sh", *opcoes], cwd=self.local, capture_output=True,
                              text=True, env=env)  # fmt: skip

    def no_remoto(self, remoto: Path, ramo: str, arquivo: str) -> str | None:
        r = subprocess.run(["git", "show", f"{ramo}:{arquivo}"], cwd=remoto, capture_output=True, text=True, env=_env())
        return r.stdout if r.returncode == 0 else None


@pytest.fixture
def sessao(tmp_path: Path) -> Sessao:
    return Sessao(tmp_path)


def _ultima(r: subprocess.CompletedProcess[str]) -> str:
    return r.stdout.rstrip("\n").splitlines()[-1]


def test_guarda_e_envia_o_que_mudou_e_nada_mais(sessao: Sessao) -> None:
    codigo = sessao.no_remoto(sessao.remoto, "main", "LEIAME")
    r = sessao.roda("dfp_2025.zip itr_2026.zip")
    assert r.returncode == 0, r.stdout + r.stderr
    assert _ultima(r) == "COLETA OK: arquivos guardados e enviados: 2"
    assert sessao.no_remoto(sessao.remoto_priv, "main", "dfp_2025.zip") == "PK\n"
    manifesto = sessao.no_remoto(sessao.remoto, "dados-brutos", "manifesto.csv") or ""
    assert manifesto.startswith("arquivo\n") and manifesto.count("\n") == 3
    assert sessao.no_remoto(sessao.remoto, "main", "LEIAME") == codigo
    mensagem = subprocess.run(["git", "log", "-1", "--format=%B", "main"], cwd=sessao.remoto_priv, check=True,
                              capture_output=True, text=True, env=_env()).stdout  # fmt: skip
    assert mensagem.startswith("Guarda da coleta do Brasil, sem abrir nenhum arquivo (")
    assert " · Storage of Brazil's collection, no file opened (" in mensagem.splitlines()[0]
    assert mensagem.rstrip("\n").endswith(LINHA)


def test_num_clone_raso_traz_os_ramos_que_a_verificacao_de_fim_de_sessao_le(sessao: Sessao) -> None:
    """Achado no ensaio de 27/12/2026: num clone novo, só com o ramo padrão, a verificação parava."""
    ramos = _git(sessao.local, "branch", "-r", "--format=%(refname:lstrip=2)").split()
    assert not {"origin/dados-brutos", "origin/estudo-2-dados"} & set(ramos)
    assert sessao.roda("a.zip").returncode == 0
    ramos = _git(sessao.local, "branch", "-r", "--format=%(refname:lstrip=2)").split()
    assert {"origin/dados-brutos", "origin/estudo-2-dados"} <= set(ramos)
    assert inventario.BRANCHES.keys() == {"dados-brutos", "estudo-2-dados"}


def test_sem_nada_a_guardar_termina_bem_e_nao_envia(sessao: Sessao) -> None:
    antes = _git(sessao.privados, "ls-remote", "origin"), _git(sessao.local, "ls-remote", "origin")
    r = sessao.roda()
    assert r.returncode == 0, r.stdout + r.stderr
    assert _ultima(r) == "COLETA OK: nada a guardar"
    assert (_git(sessao.privados, "ls-remote", "origin"), _git(sessao.local, "ls-remote", "origin")) == antes


def test_roda_de_novo_na_mesma_sessao(sessao: Sessao) -> None:
    assert sessao.roda("a.zip").returncode == 0
    r = sessao.roda("b.zip")
    assert r.returncode == 0, r.stdout + r.stderr
    assert sessao.no_remoto(sessao.remoto_priv, "main", "a.zip") and sessao.no_remoto(
        sessao.remoto_priv, "main", "b.zip"
    )


def test_um_download_que_falha_nao_perde_os_que_ja_vieram(sessao: Sessao) -> None:
    r = sessao.roda("a.zip", guardar="1")
    assert r.returncode == 1
    assert _ultima(r).startswith("COLETA FALHOU: a guarda parou no meio (")
    assert _ultima(r).endswith("; arquivos guardados e enviados: 1")
    assert sessao.no_remoto(sessao.remoto_priv, "main", "a.zip") == "PK\n"


def test_avisa_se_o_github_parou_de_olhar(sessao: Sessao) -> None:
    r = sessao.roda("a.zip", olhado_ha=9)
    assert r.returncode == 1 and _ultima(r).startswith("COLETA FALHOU: o GitHub não olha desde ")
    assert sessao.no_remoto(sessao.remoto_priv, "main", "a.zip") == "PK\n"  # o que já se sabia foi guardado


def test_avisa_se_o_envio_foi_recusado(sessao: Sessao) -> None:
    r = sessao.roda("a.zip", gh_saida="failure")
    assert r.returncode == 1
    assert _ultima(r) == "COLETA FALHOU: o envio não passou; arquivos baixados que estão só nesta sessão: 1"
    assert sessao.no_remoto(sessao.remoto_priv, "main", "a.zip") is None


def test_na_segunda_tentativa_o_que_ficou_pendente_vai_primeiro(sessao: Sessao) -> None:
    assert sessao.roda("a.zip", gh_saida="failure").returncode == 1
    r = sessao.roda()  # nada novo a baixar: só o que ficou da primeira
    assert r.returncode == 0, r.stdout + r.stderr
    assert _ultima(r) == "COLETA OK: arquivos guardados e enviados: 1"
    assert sessao.no_remoto(sessao.remoto_priv, "main", "a.zip") == "PK\n"
    r = sessao.roda("b.zip", gh_saida="failure")
    assert r.returncode == 1
    r = sessao.roda("c.zip", gh_saida="failure")  # sem o envio, nada mais é baixado
    assert r.returncode == 1 and not (sessao.privados / "c.zip").exists()
    assert _ultima(r) == "COLETA FALHOU: o envio não passou; arquivos baixados que estão só nesta sessão: 1"


def test_avisa_se_o_repositorio_privado_nao_esta_na_sessao(sessao: Sessao) -> None:
    shutil.rmtree(sessao.privados)
    r = sessao.roda("a.zip")
    assert r.returncode == 1
    assert _ultima(r).startswith("COLETA FALHOU: o repositório chiocca-dados-privados não está nesta sessão")


def test_traz_o_que_o_remoto_ganhou(sessao: Sessao, tmp_path: Path) -> None:
    outro = tmp_path / "outro"
    subprocess.run(["git", "clone", "-q", str(sessao.remoto_priv), str(outro)], check=True, env=_env())
    (outro / "de_outra_sessao.txt").write_text("x", encoding="utf-8")
    _git(outro, "add", ".")
    _git(outro, "commit", "-q", "-m", "outra")
    _git(outro, "push", "-q", "origin", "main")
    assert sessao.roda("a.zip").returncode == 0
    assert sessao.no_remoto(sessao.remoto_priv, "main", "de_outra_sessao.txt") == "x"
    assert sessao.no_remoto(sessao.remoto_priv, "main", "a.zip") == "PK\n"


def test_o_privado_num_ramo_da_sessao_volta_ao_main(sessao: Sessao) -> None:
    """A sessão nova abre cada repositório num ramo próprio."""
    _git(sessao.privados, "checkout", "-q", "-b", "claude/uma-sessao")
    assert sessao.roda("a.zip").returncode == 0
    assert sessao.no_remoto(sessao.remoto_priv, "main", "a.zip") == "PK\n"
    assert sessao.no_remoto(sessao.remoto_priv, "claude/uma-sessao", "a.zip") is None


def test_no_dia_do_corte_guarda_a_dfp_e_o_itr_mesmo_sem_mudanca(sessao: Sessao) -> None:
    """O segundo acréscimo de Roberto de 28/12/2026: a guarda do dia do corte não espera o aviso do GitHub."""
    r = sessao.roda("a.zip", olhado_ha=30, opcoes=("--corte",))
    assert r.returncode == 0, r.stdout + r.stderr
    assert _ultima(r) == "COLETA OK: arquivos guardados e enviados: 1"
    assert sessao.no_remoto(sessao.remoto_priv, "main", "dfp_do_corte.zip") == "PK\n"
    assert sessao.no_remoto(sessao.remoto_priv, "main", "a.zip") is None  # a coleta de sempre é outro comando
    r = sessao.roda(opcoes=("--corte",), corte="1")
    assert r.returncode == 1 and _ultima(r).startswith("COLETA FALHOU: a guarda parou no meio (")


def _remotos(sessao: Sessao) -> tuple[str, str]:
    return _git(sessao.privados, "ls-remote", "origin"), _git(sessao.local, "ls-remote", "origin")


def test_em_7_de_abril_so_confere_os_dois_repositorios(sessao: Sessao) -> None:
    """Pedido de Roberto de 31/12/2026: nesse dia a tarefa não guarda nada."""
    antes = _remotos(sessao), _git(sessao.local, "worktree", "list")
    r = sessao.roda("a.zip", opcoes=("--confere",))
    assert r.returncode == 0, r.stdout + r.stderr
    assert r.stdout == "REPOSITÓRIOS OK: os dois estão ligados\n"
    assert not sessao.log.exists()  # nem a guarda nem o envio rodaram
    assert (_remotos(sessao), _git(sessao.local, "worktree", "list")) == antes


def test_a_conferencia_diz_qual_repositorio_falta(sessao: Sessao) -> None:
    sessao.remoto_priv.rename(sessao.remoto_priv.with_name("fora-do-ar"))
    r = sessao.roda(opcoes=("--confere",))
    assert (r.returncode, _ultima(r)) == (1, "FALTA REPOSITÓRIO: o chiocca-dados-privados não respondeu")
    shutil.rmtree(sessao.privados)
    r = sessao.roda(opcoes=("--confere",))
    assert (r.returncode, _ultima(r)) == (1, "FALTA REPOSITÓRIO: o chiocca-dados-privados não está nesta sessão")
    sessao.remoto.rename(sessao.remoto.with_name("fora-do-ar-2"))
    r = sessao.roda(opcoes=("--confere",))
    assert (r.returncode, _ultima(r)) == (
        1,
        "FALTA REPOSITÓRIO: o chiocca não respondeu; o chiocca-dados-privados não está nesta sessão",
    )
    assert not sessao.log.exists()


def test_uma_opcao_que_nao_existe_e_recusada_antes_de_tudo(sessao: Sessao) -> None:
    r = sessao.roda("a.zip", opcoes=("--cortes",))
    assert r.returncode == 1 and _ultima(r) == "COLETA FALHOU: opção desconhecida: --cortes"
    assert not sessao.log.exists()
