"""O relatório automático de sessão (decisão de Roberto de 21/12/2026), num repositório temporário com remotos locais:
o CI job a job (lido por uma função de teste, sem rede), a mensagem, os arquivos registrados, as dependências, os
workflows e o CLAUDE.md, os commits dos repositórios de dados e a verificação de fim de sessão no fim."""

from __future__ import annotations

import os
import shutil
import subprocess
from collections.abc import Mapping
from pathlib import Path

import pytest

from chiocca import relatorio_de_sessao as rs

LINHA = rs.LINHA
BOA = f"Assunto\n\nCorpo.\n\n{LINHA}\n"

pytestmark = pytest.mark.skipif(shutil.which("git") is None, reason="sem git")


def _env(data: str = "2026-12-21T10:00:00+00:00") -> dict[str, str]:
    e = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    pessoa = {"NAME": "Teste", "EMAIL": "teste@exemplo.invalid"}
    e.update({f"GIT_{papel}_{k}": v for papel in ("AUTHOR", "COMMITTER") for k, v in pessoa.items()})
    e.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_AUTHOR_DATE=data, GIT_COMMITTER_DATE=data)
    return e


def _git(pasta: Path, *args: str, data: str = "2026-12-21T10:00:00+00:00") -> str:
    return subprocess.run(["git", *args], cwd=pasta, check=True, capture_output=True, text=True,
                          env=_env(data)).stdout  # fmt: skip


def _commit(pasta: Path, mensagem: str, arquivos: Mapping[str, str | None], data: str) -> str:
    for nome, conteudo in arquivos.items():
        if conteudo is None:
            _git(pasta, "rm", "-q", nome)
            continue
        (pasta / nome).parent.mkdir(parents=True, exist_ok=True)
        (pasta / nome).write_text(conteudo, encoding="utf-8")
        _git(pasta, "add", nome)
    _git(pasta, "commit", "-q", "-m", mensagem, data=data)
    return _git(pasta, "rev-parse", "HEAD").strip()


@pytest.fixture
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    for k in [k for k in os.environ if k.startswith("GIT_")]:
        monkeypatch.delenv(k)
    for k, v in _env().items():
        if k.startswith("GIT_") and not k.endswith("_DATE"):
            monkeypatch.setenv(k, v)
    remoto, local = tmp_path / "remoto.git", tmp_path / "local"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "ramo", str(remoto)], check=True, env=_env())
    subprocess.run(["git", "init", "-q", "-b", "ramo", str(local)], check=True, env=_env())
    _git(local, "remote", "add", "origin", str(remoto))
    base = {
        "docs/x_congelado.json": '{"arquivos": {"chiocca/a.py": "aa", "chiocca/nao_existe.py": "bb"}}\n',
        "chiocca/a.py": "a = 1\n",
        "chiocca/b.py": "b = 1\n",
        "docs/carimbos/c.txt": "carimbo\n",
        "docs/pre-registro.md": "pré-registro\n",
        "docs/pre-registro-eua-rascunho.md": "rascunho\n",
        "docs/estudo_2_lista_lacrada.json": "{}\n",
        "pyproject.toml": "[project]\n",
    }
    _commit(local, BOA, base, "2026-12-21T09:00:00+00:00")
    _commit(local, BOA, {"chiocca/b.py": "b = 2\n"}, "2026-12-21T10:00:00+00:00")  # o commit inicial
    _git(local, "push", "-q", "origin", "ramo")
    return local


def _ci_verde(sha: str) -> list[dict[str, str]]:
    return [{"nome": n, "status": "completed", "conclusao": "success"} for n in ("python (3.13)", "web")]


def _fim(repositorios: list[Path]) -> tuple[str, bool]:
    return "Verificação de fim de sessão (sintética)\nNada só no ambiente", True


def _sem_espera(shas: list[str], le_ci: rs.LeCI) -> dict[str, list[dict[str, str]]]:
    return {s: le_ci(s) for s in shas}


def _relatorio(repo: Path, inicial: str, **kw: object) -> tuple[str, bool]:
    args: dict = {"le_ci": _ci_verde, "privados": None, "dados_brutos": None, "fim": _fim, "espera": _sem_espera}
    args.update(kw)
    return rs.relatorio(repo, inicial, "ramo", **args)


def test_mensagem_so_com_a_linha_da_direcao() -> None:
    assert rs.problemas_da_mensagem(BOA) == []
    assert rs.problemas_da_mensagem("Assunto\n\nCorpo.\n") == ["não termina com a linha da direção"]
    assert rs.problemas_da_mensagem(f"Assunto\n{LINHA}\n") == ["falta a linha em branco antes da linha da direção"]
    com = f"Assunto\n\nCo-Authored-By: Alguém <a@exemplo.invalid>\n\n{LINHA}\n"
    assert rs.problemas_da_mensagem(com) == ["tem linha proibida (Co-Authored-By, link de sessão ou Generated with)"]
    assert rs.problemas_da_mensagem(f"Assunto\n\nhttps://claude.ai/code/session_x\n\n{LINHA}\n") != []
    assert rs.problemas_da_mensagem(f"Assunto\n\n{LINHA}\n\nGenerated with algo\n") != []


def test_registrados_sao_os_registros_e_os_arquivos_que_os_congelamentos_listam(repo: Path) -> None:
    assert rs.registrados(repo, "HEAD") == {
        "docs/x_congelado.json",
        "chiocca/a.py",  # listado no registro de congelamento (o que não existe na árvore fica de fora)
        "docs/carimbos/c.txt",
        "docs/pre-registro.md",
        "docs/estudo_2_lista_lacrada.json",
    }


def test_relatorio_lista_cada_commit_com_o_ci_a_mensagem_os_registrados_e_os_vigiados(repo: Path) -> None:
    inicial = _git(repo, "rev-parse", "HEAD").strip()
    c1 = _commit(repo, BOA, {"CLAUDE.md": "regras\n", "pyproject.toml": "[project]\nx = 1\n",
                             ".github/workflows/ci.yml": "on: push\n"}, "2026-12-21T11:00:00+00:00")  # fmt: skip
    c2 = _commit(repo, BOA, {"chiocca/a.py": "a = 2\n", "docs/pre-registro-eua-rascunho.md": "outro\n"},
                 "2026-12-21T11:10:00+00:00")  # fmt: skip
    _git(repo, "mv", "docs/carimbos/c.txt", "docs/c.txt")
    c3 = _commit(repo, f"Assunto\n\nCo-Authored-By: Alguém <a@exemplo.invalid>\n\n{LINHA}\n", {},
                 "2026-12-21T11:20:00+00:00")  # fmt: skip
    _git(repo, "push", "-q", "origin", "ramo")
    texto, ok = _relatorio(repo, inicial[:7])
    assert not ok
    blocos = texto.split("\n\n")
    assert blocos[0].splitlines()[1] == f"ramo ramo no remoto, commits depois de {inicial[:7]}: 3"
    b1, b2, b3 = blocos[1], blocos[2], blocos[3]
    assert b1.startswith(f"commit {c1[:7]} Assunto") and b2.startswith(f"commit {c2[:7]}")
    assert b3.startswith(f"commit {c3[:7]}")
    assert "    python (3.13): completed success\n    web: completed success" in b1
    assert "  mensagem: termina só com a linha da direção" in b1
    assert "  arquivos registrados: nenhum mudou nem mudou de lugar" in b1
    assert "  dependências: pyproject.toml (mudou)" in b1
    assert "  workflows: .github/workflows/ci.yml (novo)" in b1
    assert "  CLAUDE.md: CLAUDE.md (novo)" in b1
    assert "arquivos registrados que mudaram ou mudaram de lugar:\n    chiocca/a.py (mudou)\n" in b2 + "\n"
    assert "rascunho" not in b2  # o rascunho não é registro
    assert "  dependências: sem mudança" in b2 and "  CLAUDE.md: sem mudança" in b2
    assert "    docs/carimbos/c.txt -> docs/c.txt (mudou de lugar)" in b3
    assert "  mensagem: tem linha proibida" in b3
    assert texto.endswith("Verificação de fim de sessão (sintética)\nNada só no ambiente")


def test_relatorio_sem_nada_fora_da_regra_sai_ok_e_ci_vermelho_nao(repo: Path) -> None:
    inicial = _git(repo, "rev-parse", "HEAD").strip()
    c1 = _commit(repo, BOA, {"chiocca/b.py": "b = 3\n"}, "2026-12-21T11:00:00+00:00")
    _git(repo, "push", "-q", "origin", "ramo")
    texto, ok = _relatorio(repo, inicial)
    assert ok, texto

    def vermelho(sha: str) -> list[dict[str, str]]:
        return [{"nome": "web", "status": "completed", "conclusao": "failure"}]

    texto, ok = _relatorio(repo, inicial, le_ci=vermelho)
    assert not ok and f"commit {c1[:7]}" in texto and "    web: completed failure" in texto
    _, ok = _relatorio(repo, inicial, fim=lambda r: ("algo só no ambiente", False))
    assert not ok


def _ficha(aprovada: bool, emendas: int = 0) -> str:
    aprovacao = '{"data": "2026-12-14"}' if aprovada else "null"
    lista = ", ".join(f'{{"data": "2026-12-1{i}"}}' for i in range(emendas))
    return f'{{"id": "X", "aprovacao": {aprovacao}, "emendas": [{lista}]}}\n'


def test_relatorio_lista_as_fichas_aprovadas_que_mudaram_do_brasil_e_dos_eua(repo: Path) -> None:
    br, eua = "docs/laboratorio/brasil/BR-EXP-009-v1", "docs/laboratorio/experimentos/US-EXP-099-v1"
    _commit(repo, BOA, {f"{br}.json": _ficha(True), f"{br}.md": "ficha\n",
                        "docs/en/lab/brazil/BR-EXP-009-v1.md": "card\n", f"{eua}.json": _ficha(True),
                        "docs/en/lab/experiments/US-EXP-099-v1.md": "card\n",
                        "docs/laboratorio/experimentos/US-EXP-100-v1.json": _ficha(False),
                        "docs/laboratorio/brasil/resultados/BR-EXP-009-v1.json": "{}\n"},
            "2026-12-21T10:30:00+00:00")  # fmt: skip
    _git(repo, "push", "-q", "origin", "ramo")
    inicial = _git(repo, "rev-parse", "HEAD").strip()
    c1 = _commit(repo, BOA, {f"{br}.json": _ficha(True, 1), "docs/en/lab/brazil/BR-EXP-009-v1.md": "card 2\n"},
                 "2026-12-21T11:00:00+00:00")  # fmt: skip
    c2 = _commit(repo, BOA, {"docs/en/lab/experiments/US-EXP-099-v1.md": "card 2\n"}, "2026-12-21T11:10:00+00:00")
    c3 = _commit(repo, BOA, {"docs/laboratorio/experimentos/US-EXP-100-v1.json": _ficha(True),  # a aprovação
                             "docs/laboratorio/experimentos/US-EXP-101-v1.json": _ficha(True),  # ficha nova
                             "docs/laboratorio/brasil/resultados/BR-EXP-009-v1.json": "{\"a\": 1}\n"},  # resultado
                 "2026-12-21T11:20:00+00:00")  # fmt: skip
    c4 = _commit(repo, BOA, {f"{eua}.json": None}, "2026-12-21T11:30:00+00:00")
    _git(repo, "push", "-q", "origin", "ramo")
    texto, ok = _relatorio(repo, inicial)
    assert not ok
    blocos = {b.split()[1]: b for b in texto.split("\n\n") if b.startswith("commit ")}
    b1, b2, b3, b4 = (blocos[c[:7]] for c in (c1, c2, c3, c4))
    assert (
        "  fichas aprovadas que mudaram (só por emenda decidida por Roberto):\n"
        f"    BR-EXP-009-v1: docs/en/lab/brazil/BR-EXP-009-v1.md (mudou), {br}.json (mudou); "
        "emendas no JSON: 0 antes, 1 depois"
    ) in b1
    assert (
        "    US-EXP-099-v1: docs/en/lab/experiments/US-EXP-099-v1.md (mudou); emendas no JSON: 0 antes, 0 depois" in b2
    )
    assert "  fichas aprovadas: nenhuma mudou" in b3  # a aprovação, a ficha nova e o resultado não contam
    assert f"    US-EXP-099-v1: {eua}.json (apagado); emendas no JSON: 0 antes, apagada depois" in b4


def test_relatorio_so_conta_o_que_esta_no_remoto(repo: Path) -> None:
    inicial = _git(repo, "rev-parse", "HEAD").strip()
    _commit(repo, BOA, {"chiocca/b.py": "b = 3\n"}, "2026-12-21T11:00:00+00:00")  # não enviado
    texto, _ = _relatorio(repo, inicial)
    assert "commits depois de" in texto and texto.splitlines()[1].endswith(": 0")


def test_relatorio_lista_os_commits_dos_repositorios_de_dados_desde_o_commit_inicial(
    repo: Path, tmp_path: Path
) -> None:
    inicial = _git(repo, "rev-parse", "HEAD").strip()
    # o dados-brutos: um branch órfão do mesmo repositório, numa cópia de trabalho própria
    db = tmp_path / "wt-dados-brutos"
    _git(repo, "worktree", "add", "-q", "--orphan", "-b", "dados-brutos", str(db))
    _commit(db, BOA, {"manifesto.csv": "a\n"}, "2026-12-21T09:30:00+00:00")  # antes do commit inicial
    d2 = _commit(db, f"Dados\n\n{LINHA}\n", {"manifesto.csv": "a\nb\n"}, "2026-12-21T11:30:00+00:00")
    _git(db, "push", "-q", "origin", "dados-brutos")
    # o privado: outro repositório, com o próprio remoto
    remoto_priv, priv = tmp_path / "priv.git", tmp_path / "chiocca-dados-privados"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(remoto_priv)], check=True, env=_env())
    subprocess.run(["git", "init", "-q", "-b", "main", str(priv)], check=True, env=_env())
    _git(priv, "remote", "add", "origin", str(remoto_priv))
    p1 = _commit(priv, "Sem a linha\n", {"README.md": "x\n"}, "2026-12-21T12:00:00+00:00")
    _git(priv, "push", "-q", "-u", "origin", "main")
    assert rs.copia_do_dados_brutos(repo) == db
    vistos: list[list[Path]] = []

    def fim(repositorios: list[Path]) -> tuple[str, bool]:
        vistos.append(list(repositorios))
        return "fim", True

    texto, ok = _relatorio(repo, inicial, privados=priv, dados_brutos=db, fim=fim)
    assert "dados-brutos: 1 commit(s) no remoto desde 2026-12-21T10:00:00+00:00" in texto
    assert f"  {d2[:7]} 2026-12-21T11:30:00+00:00 Dados\n    mensagem: termina só com a linha da direção" in texto
    assert "chiocca-dados-privados: 1 commit(s)" in texto
    assert f"  {p1[:7]} 2026-12-21T12:00:00+00:00 Sem a linha\n    mensagem: não termina com a linha" in texto
    assert vistos == [[priv, db]]
    texto, _ = _relatorio(repo, inicial, privados=tmp_path / "nao-existe", fim=fim)
    assert "chiocca-dados-privados: sem cópia neste ambiente" in texto


def test_espera_o_ci_ate_todos_os_jobs_terminarem() -> None:
    leituras = {"a": 0}

    def le(sha: str) -> list[dict[str, str]]:
        leituras["a"] += 1
        if leituras["a"] == 1:
            return []  # o CI ainda não começou
        status = "completed" if leituras["a"] >= 3 else "in_progress"
        return [{"nome": "web", "status": status, "conclusao": "success" if status == "completed" else ""}]

    dormidas: list[float] = []
    ci = rs.espera_o_ci(["a"], le, intervalo=5, dorme=dormidas.append, relogio=lambda: 0.0)
    assert ci == {"a": [{"nome": "web", "status": "completed", "conclusao": "success"}]} and dormidas == [5, 5]
    relogio = iter([0.0, 10.0])
    ci = rs.espera_o_ci(["a"], lambda s: [], espera_maxima=5, dorme=dormidas.append, relogio=lambda: next(relogio))
    assert ci == {"a": []}  # passou da espera máxima: o relatório mostra "nenhum job"


def test_repositorio_do_github_pelo_remoto(tmp_path: Path) -> None:
    pasta = tmp_path / "r"
    subprocess.run(["git", "init", "-q", str(pasta)], check=True, env=_env())
    for url in ("https://github.com/dono/projeto", "https://github.com/dono/projeto.git",
                "git@github.com:dono/projeto.git"):  # fmt: skip
        subprocess.run(["git", "-C", str(pasta), "remote", "remove", "origin"], capture_output=True, env=_env())
        subprocess.run(["git", "-C", str(pasta), "remote", "add", "origin", url], check=True, env=_env())
        assert rs.repositorio_do_github(pasta) == "dono/projeto"


def test_o_claude_md_diz_o_comando_do_relatorio() -> None:
    texto = (rs.RAIZ / "CLAUDE.md").read_text(encoding="utf-8")
    assert "python -m chiocca.relatorio_de_sessao <commit inicial>" in texto


def test_a_data_do_commit_sai_em_utc_com_mais_zero_em_qualquer_versao_do_git(repo: Path) -> None:
    # o %cI muda com a versão do git (o 2.56 do runner do GitHub escreve o UTC como Z); a data vem do %ct, em UTC
    sha = _commit(repo, BOA, {"chiocca/b.py": "b = 4\n"}, "2026-12-21T09:15:00-03:00")
    assert rs.data_do_commit(repo, sha) == "2026-12-21T12:15:00+00:00"
    assert rs.data_do_commit(repo, "HEAD~1") == "2026-12-21T10:00:00+00:00"
