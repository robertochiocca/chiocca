"""Inventário dos dados brutos e a trava dos SHA-256 citados (decisão de Roberto de 14/12/2026)."""

from __future__ import annotations

import csv
import hashlib
import io
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

from chiocca import inventario_dados_brutos as inv_mod
from chiocca import mapa_dos_arquivos
from tests.test_v2_docs import PARES

A = "a" * 64
B = "b" * 64
C = "c" * 64
D = "d" * 64


@pytest.fixture(scope="module")
def inv() -> dict:
    return inv_mod.le_inventario()


@pytest.mark.parametrize("lang", ["pt", "en"])
def test_documentos_sao_os_gerados_do_json(inv: dict, lang: str) -> None:
    texto = (inv_mod.RAIZ / inv_mod.DOCUMENTOS[lang]).read_text(encoding="utf-8")
    assert texto == inv_mod.documento(inv, lang), "rode python -m chiocca.inventario_dados_brutos --documentos"


def test_o_par_esta_na_lista_dos_documentos_em_pt_e_en() -> None:
    assert (inv_mod.DOCUMENTOS["pt"], inv_mod.DOCUMENTOS["en"]) in PARES  # lá, o teste dos mesmos números


def test_a_trava_nao_acha_nada() -> None:
    """Nenhum SHA-256 citado sem cópia guardada, fora das exceções de antes de 14/12/2026 e dos declarados."""
    assert inv_mod.problemas_da_trava() == []


def test_totais_do_dados_brutos_conferem_com_o_manifesto_do_branch(inv: dict) -> None:
    linhas = inv_mod.manifesto_dados_brutos()
    # os originais com dado de pessoa que saíram do branch para o privado (BR-19, opção A) não contam no branch: a
    # linha antiga fica no manifesto (só acréscimos), e a cópia que vale é a do privado, com a sua própria linha
    no_branch = inv_mod.no_branch(linhas, inv_mod.movidos(inv))
    privados = [r for r in linhas if r["onde"] != "dados-brutos"]
    db = inv["dados_brutos"]
    assert db["arquivos"] == len(no_branch)
    assert db["bytes"] == sum(int(r["bytes"]) for r in no_branch)
    maior = max(no_branch, key=lambda r: int(r["bytes"]))
    assert db["maior"] == {"caminho": maior["caminho"], "bytes": int(maior["bytes"])}
    # por data do download; os gerados sem valor por companhia (regra do regerável de 21/12/2026) contam à parte
    gerados = [r for r in no_branch if r["caminho"].startswith("gerados/")]
    assert db["gerados"] == len(gerados)
    assert all(r["url"] == "" and r["registrado_em"] == inv_mod.JSON for r in gerados)
    por_data: dict[str, int] = {}
    for r in no_branch:
        if r["caminho"].startswith("gerados/"):
            continue
        # a data do download é a pasta com a data: `brutos/<data>/` até 15/12/2026, a pasta de conjunto do mapa depois
        [data] = [x for x in r["caminho"].split("/")[:-1] if re.fullmatch(r"\d{4}-\d{2}-\d{2}", x)]
        por_data[data] = por_data.get(data, 0) + 1
    assert db["por_data"] == dict(sorted(por_data.items()))
    assert inv["privados"]["arquivos"] == len(privados)
    assert inv["privados"]["bytes"] == sum(int(r["bytes"]) for r in privados)
    # Nenhum PDF no branch: os PDFs ficam no repositório privado, e o manifesto diz onde.
    assert not [r for r in no_branch if r["caminho"].lower().endswith(".pdf")]
    assert all(r["onde"].startswith("chiocca-dados-privados: ") for r in privados)
    # Os limites da decisão: nenhum arquivo acima de 100 MB, total abaixo de 1 GB.
    assert max(int(r["bytes"]) for r in no_branch) <= 100 * 10**6
    assert db["bytes"] <= 10**9


def test_o_ambiente_guardado_e_o_das_listas_lacradas(inv: dict) -> None:
    """Decisão de Roberto de 25/12/2026: o Python e os pacotes guardados são os que as duas listas lacradas
    registraram, um arquivo por pacote da trava, e o ensaio refez o estudo 1 inteiro."""
    amb = inv["ambiente"]
    for nome in ("estudo_2_lista_lacrada", "motor_v2_lista_lacrada"):
        lista = json.loads((inv_mod.RAIZ / "docs" / f"{nome}.json").read_text(encoding="utf-8"))
        assert lista["python"] == amb["python"], nome
        assert lista["requirements_lock_sha256"] == amb["requirements_lock_sha256"], nome
    guardados = [r for r in inv_mod.manifesto_dados_brutos() if f": {amb['pasta']}" in r["onde"]]
    assert len(guardados) == amb["arquivos"] and sum(int(r["bytes"]) for r in guardados) == amb["bytes"]
    pacotes = [r["arquivo"] for r in guardados if f": {amb['pasta']}pacotes/" in r["onde"]]
    assert len(pacotes) == amb["pacotes"]
    assert any(f"-{amb['python']}+" in r["arquivo"] for r in guardados)
    lock = inv_mod.RAIZ / "requirements-lock.txt"
    if hashlib.sha256(lock.read_bytes()).hexdigest() == amb["requirements_lock_sha256"]:  # a trava pode mudar depois
        travados = re.findall(r"^([A-Za-z0-9_.-]+)==(\S+)", lock.read_text(encoding="utf-8"), re.M)
        esperados = {(re.sub(r"[-_.]+", "_", n).lower(), v) for n, v in travados}
        achados = {(re.sub(r"[-_.]+", "_", p.split("-")[0]).lower(), p.split("-")[1]) for p in pacotes}
        assert achados == esperados and len(travados) == amb["pacotes"]
    ensaio = amb["ensaio"]
    assert ensaio["iguais"] == ensaio["comparadas"] and ensaio["resultado_por_companhia_com_o_sha256_registrado"]


def test_manifesto_do_dados_brutos_tem_as_colunas_da_decisao() -> None:
    texto = inv_mod.do_branch(inv_mod.RAIZ, "dados-brutos", "manifesto.csv")
    colunas = next(csv.reader(io.StringIO(texto)))
    for c in ("arquivo", "url", "baixado_em_utc", "bytes", "sha256", "onde"):
        assert c in colunas
    # até 15/12/2026, brutos/<data do download>/<nome>, com o ENET numa subpasta da data; de agora em diante, as pastas
    # da estrutura do mapa dos arquivos, com a data do download
    pastas = [x["pasta"]["pt"] for x in mapa_dos_arquivos.le()["estrutura_pastas"]["dados-brutos"]]
    for r in csv.DictReader(io.StringIO(texto)):
        if r["onde"] == "dados-brutos":
            dia = r["baixado_em_utc"][:10]
            # os gerados sem valor por companhia (21/12/2026): gerados/<conjunto>/<data em que foi gerado>/
            inicios = [
                re.escape(x)
                .replace(re.escape("<data do download>"), dia)
                .replace(re.escape("<data em que foi gerado>"), dia)
                .replace(re.escape("<data em que foi gerada>"), dia)  # as versões sem nomes (BR-19, 22/12/2026)
                .replace(re.escape("<conjunto>"), "[a-z0-9][a-z0-9-]*")
                for x in [f"brutos/{dia}/", *pastas]
            ]
            assert any(re.match(x, r["caminho"]) for x in inicios), r["caminho"]
            assert r["caminho"].endswith(f"/{r['arquivo']}"), r["caminho"]


def test_a_reescrita_do_dados_brutos_de_25_12_2026(inv: dict) -> None:
    """A exceção de Roberto de 25/12/2026: o histórico do `dados-brutos` sem os originais com dado de pessoa. A tabela
    do commit antigo para o novo confere com o branch, commit a commit, e a cópia de antes está no privado."""
    db = inv["dados_brutos"]
    r = db["reescrita"]
    novos = [c["novo"] for c in r["commits"]]
    antigos = [c["antigo"] for c in r["commits"]]
    assert r["ponta_nova"] == novos[-1] and r["ponta_antiga"] == antigos[-1]
    assert len(set(novos) | set(antigos)) == 2 * len(r["commits"])
    # a ponta já não tinha os originais; nos commits de antes, a diferença é só deles
    assert r["commits"][-1]["arquivos_antes"] == r["commits"][-1]["arquivos_depois"]
    assert max(c["arquivos_antes"] - c["arquivos_depois"] for c in r["commits"]) == r["originais_fora"]
    ap = inv["sem_nomes"]["apagados"]
    assert r["originais_fora"] == ap["arquivos"]
    assert {c["antigo"]: c["novo"] for c in r["commits"]}[ap["commit_antes_da_reescrita"]] == ap["commit"]
    [copia] = [i for i in inv["itens"] if i["sha256"] == r["copia"]["sha256"]]
    assert copia["situacao"] == "chiocca-dados-privados" and copia["arquivo"] == r["copia"]["caminho"]
    # no branch deste clone: os mesmos commits, com o mesmo número de arquivos, e nenhum dos antigos
    inv_mod.manifesto_dados_brutos()  # sem o branch no clone, o teste é pulado aqui, com o motivo
    ponta = inv_mod.refs_do_branch(inv_mod.RAIZ, "dados-brutos")[0]
    log = inv_mod._git(inv_mod.RAIZ, "rev-list", "--reverse", ponta)
    assert log is not None
    commits = log.decode().split()
    # o branch voltou a só receber acréscimos: o commit do inventário vem depois da ponta da reescrita, ou é ela
    assert commits[: len(novos)] == novos and commits[-1] == db["commit"] and not set(commits) & set(antigos)
    arvore = inv_mod._git(inv_mod.RAIZ, "rev-parse", f"{r['ponta_nova']}^{{tree}}")
    assert arvore is not None and arvore.decode().strip() == r["arvore_da_ponta"]
    for c in r["commits"]:
        nomes = inv_mod._git(inv_mod.RAIZ, "ls-tree", "-r", "--name-only", c["novo"])
        assert nomes is not None and len(nomes.decode().splitlines()) == c["arquivos_depois"], c["novo"]


def test_os_testes_leem_o_dados_brutos_no_commit_do_inventario(inv: dict, tmp_path: Path) -> None:
    """Decisão de Roberto de 25/12/2026: os testes leem o branch no commit do inventário, não na ponta; a trava, na
    ponta. Preso, o commit antigo continua lido depois que o branch anda; noutro repositório, nada muda."""
    assert inv_mod.PRESOS == {"dados-brutos": inv["dados_brutos"]["commit"]}
    assert inv_mod.refs_do_branch(inv_mod.RAIZ, "dados-brutos") == [inv["dados_brutos"]["commit"]]
    assert inv_mod.refs_do_branch(inv_mod.RAIZ, "estudo-2-dados")[0].endswith("estudo-2-dados")
    assert inv_mod.refs_do_branch(tmp_path, "dados-brutos") == ["origin/dados-brutos", "dados-brutos"]
    # o comando da trava, noutro processo, não tem branch preso: ele confere a ponta
    codigo = "from chiocca import inventario_dados_brutos as i; print(i.PRESOS)"
    r = subprocess.run([sys.executable, "-c", codigo], cwd=inv_mod.RAIZ, capture_output=True, text=True, check=True)
    assert r.stdout.strip() == "{}"


def test_preso_a_um_commit_o_branch_pode_andar(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def git(*args: str) -> str:
        base = ["git", "-c", "user.name=t", "-c", "user.email=t@example.org", "-c", "commit.gpgsign=false"]
        return subprocess.run([*base, *args], cwd=tmp_path, capture_output=True, text=True, check=True).stdout.strip()

    git("init", "-q", "-b", "dados-brutos")
    (tmp_path / "manifesto.csv").write_text("caminho\num\n", encoding="utf-8")
    git("add", "-A")
    git("commit", "-q", "-m", "um")
    primeiro = git("rev-parse", "HEAD")
    (tmp_path / "manifesto.csv").write_text("caminho\num\ndois\n", encoding="utf-8")
    (tmp_path / "novo.txt").write_text("x", encoding="utf-8")
    git("add", "-A")
    git("commit", "-q", "-m", "dois")
    monkeypatch.setattr(inv_mod, "RAIZ", tmp_path)
    monkeypatch.setattr(inv_mod, "PRESOS", {})
    assert len(inv_mod.manifesto_dados_brutos(tmp_path)) == 2  # na ponta
    monkeypatch.setattr(inv_mod, "PRESOS", {"dados-brutos": primeiro})
    assert [r["caminho"] for r in inv_mod.manifesto_dados_brutos(tmp_path)] == ["um"]
    assert inv_mod.arquivos_do_branch(tmp_path, "dados-brutos") == {"manifesto.csv"}
    assert set(inv_mod.entradas_no_branch(tmp_path)) == {"manifesto.csv"}


def test_a_trava_ve_o_commit_do_dados_brutos_que_o_envio_ainda_vai_mandar(tmp_path: Path) -> None:
    """O scripts/envia.sh roda a trava antes de enviar o commit pendente do `dados-brutos` (decisão de Roberto de
    21/12/2026): o dia em que cada arquivo entrou sai da mesma ponta que o manifesto. Antes, saía só do remoto, e um
    download novo do ENET era recusado ("entrou em None"). Com o local atrás do remoto, vale o remoto."""
    env = {**os.environ, "GIT_COMMITTER_DATE": "2026-12-25T10:36:00Z", "GIT_AUTHOR_DATE": "2026-12-25T10:36:00Z"}

    def git(*args: str) -> None:
        base = ["git", "-c", "user.name=t", "-c", "user.email=t@example.org", "-c", "commit.gpgsign=false"]
        subprocess.run([*base, *args], cwd=tmp_path, env=env, capture_output=True, check=True)

    git("init", "-q", "-b", "dados-brutos")
    for i, nome in enumerate(("manifesto.csv", "novo_con.csv")):
        (tmp_path / nome).write_text("caminho\n", encoding="utf-8")
        git("add", "-A")
        git("commit", "-q", "-m", nome)
        if i == 0:
            git("update-ref", "refs/remotes/origin/dados-brutos", "HEAD")
    assert inv_mod.arquivos_do_branch(tmp_path, "dados-brutos") == {"manifesto.csv", "novo_con.csv"}
    assert inv_mod.entradas_no_branch(tmp_path) == {"manifesto.csv": "2026-12-25", "novo_con.csv": "2026-12-25"}
    git("update-ref", "refs/remotes/origin/dados-brutos", "HEAD")
    git("reset", "-q", "--hard", "HEAD~1")
    assert set(inv_mod.entradas_no_branch(tmp_path)) == {"manifesto.csv", "novo_con.csv"}


def test_sem_o_branch_o_teste_e_pulado_com_o_motivo_e_no_ci_e_erro(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from tests.conftest import pula_sem_o_branch

    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    monkeypatch.setattr(inv_mod, "RAIZ", tmp_path)
    monkeypatch.setattr(inv_mod, "PRESOS", {"dados-brutos": "0" * 40})
    leituras = (
        lambda: inv_mod.manifesto_dados_brutos(tmp_path),
        lambda: inv_mod.arquivos_do_branch(tmp_path, "dados-brutos"),
        lambda: inv_mod.entradas_no_branch(tmp_path),
        lambda: inv_mod.do_branch(tmp_path, "estudo-2-dados", "estudo_2_manifesto.csv"),
    )
    for le in leituras:
        with pytest.raises(inv_mod.BranchAusente) as erro:
            le()
        assert "não está neste clone" in str(erro.value)
        with pytest.raises(pytest.skip.Exception, match="não está neste clone"):
            pula_sem_o_branch(erro.value, no_ci=False)
        pula_sem_o_branch(erro.value, no_ci=True)  # no CI não pula: o erro do teste aparece
    pula_sem_o_branch(SystemExit("outro erro"), no_ci=False)  # só a falta do branch pula


def test_perdidos_tem_o_que_afetam_em_pt_e_en(inv: dict) -> None:
    perdidos = [i for i in inv["itens"] if i["situacao"] == "perdida"]
    assert perdidos
    for i in perdidos:
        assert i["afeta"]["pt"] and i["afeta"]["en"], i["sha256"]
        assert i["sha256"] in inv["excecoes"]


def test_cada_sha_citado_esta_no_inventario(inv: dict) -> None:
    """O inventário cobre todos os SHA-256 citados no commit varrido; um SHA-256 novo só entra guardado."""
    no_inventario = {i["sha256"] for i in inv["itens"]}
    guardado = inv_mod.guardados()
    versionado = inv_mod.historico()
    fora = [s for s in inv_mod.citados() if s not in no_inventario and s not in guardado and s not in versionado]
    assert fora == []


# ----------------------------------------------------------------------------------------------------------------------
# Testes sintéticos das regras da trava


def test_sem_copia_aceita_guardado_versionado_excecao_e_declarado() -> None:
    cit = {A: ["docs/x.md"], B: ["docs/y.md"], C: ["docs/z.md"], D: ["docs/w.md", "docs/v.md"]}
    assert inv_mod.sem_copia(cit, [A], [B], [C], [D]) == []
    problemas = inv_mod.sem_copia(cit, [A], [B], [C], [])
    assert len(problemas) == 1 and problemas[0].startswith(D) and "docs/v.md, docs/w.md" in problemas[0]


def test_manifesto_de_download_nao_aceita_declaracao() -> None:
    cit = {A: ["data/novo_manifesto.csv"], B: ["docs/laboratorio/ficha.json"], C: ["data/manifesto_x.csv"]}
    problemas = inv_mod.manifestos_sem_copia(cit, guardado=[], versionado=[], excecoes=[C])
    assert problemas == [f"{A} está em data/novo_manifesto.csv sem cópia guardada"]
    # A ficha fica para a outra regra: declarado como gerado, passa nela.
    assert inv_mod.sem_copia({B: cit[B]}, [], [], [], [B]) == []


def test_excecoes_so_diminuem() -> None:
    assert inv_mod.excecoes_so_diminuem([{A}, {A, B}, {A, B, C}]) == []
    assert inv_mod.excecoes_so_diminuem([{A, D}, {A, B}]) == [f"a lista de exceções cresceu: {D}"]
    assert inv_mod.excecoes_so_diminuem([{A}]) == []


def test_problemas_do_inventario_pega_situacao_errada() -> None:
    def item(s: str, situacao: str, tipo: str = "download-cvm", afeta: dict | None = None) -> dict:
        return {"sha256": s, "situacao": situacao, "tipo": tipo, "afeta": afeta}

    bom = {"itens": [item(A, "dados-brutos"), item(B, "git", "versionado"), item(C, "perdida", afeta={"pt": "x"})],
           "excecoes": [C]}  # fmt: skip
    assert inv_mod.problemas_do_inventario(bom, {A: "dados-brutos"}, {B}) == []
    ruim = {"itens": [item(A, "estudo-2-dados"), item(B, "perdida"), item(C, "git", "versionado"), item(C, "git")],
            "excecoes": [D, A]}  # fmt: skip
    problemas = inv_mod.problemas_do_inventario(ruim, {A: "dados-brutos"}, {B})
    textos = "\n".join(problemas)
    assert f"{A} marcado como estudo-2-dados" in textos
    assert f"{B} perdido sem o que afeta" in textos
    assert f"{B} marcado como perdida, mas está no histórico do Git" in textos
    assert f"{C} marcado como versionado, mas não está no histórico do Git" in textos
    assert f"{C} repetido no inventário" in textos
    assert "não está em ordem" in textos
    assert f"{D} nas exceções sem ser download" in textos


def test_recuperado_tem_de_estar_no_manifesto_e_fora_das_excecoes() -> None:
    def item(s: str, situacao: str, recuperado: bool) -> dict:
        return {"sha256": s, "situacao": situacao, "tipo": "download-cvm", "recuperado_em": "2026-12-15" * recuperado}

    guardado = {A: "dados-brutos", B: "chiocca-dados-privados"}
    bom = {"itens": [item(A, "dados-brutos", True), item(B, "chiocca-dados-privados", True)], "excecoes": []}
    assert inv_mod.problemas_do_inventario(bom, guardado, set()) == []
    ruim = {"itens": [item(A, "chiocca-dados-privados", True), item(B, "chiocca-dados-privados", False),
                      item(C, "chiocca-dados-privados", True)], "excecoes": [B]}  # fmt: skip
    textos = "\n".join(inv_mod.problemas_do_inventario(ruim, guardado, set()))
    assert f"{A} marcado como chiocca-dados-privados, mas está no dados-brutos" in textos
    assert f"{C} recuperado sem a linha no manifesto do dados-brutos" in textos
    assert f"{B} nas exceções sem ser download sem cópia" in textos


def test_o_inventario_diz_como_o_privado_e_guardado_desde_a_mudanca_d() -> None:
    """O texto do inventário e as pastas do privado no mapa dos arquivos dizem o mesmo que `chiocca.guarda_privado`."""
    from chiocca import guarda_privado

    pastas = [x["pasta"]["pt"] for x in mapa_dos_arquivos.le()["estrutura_pastas"]["chiocca-dados-privados"]]
    for conjunto in guarda_privado.CONJUNTOS_DA_SEC.values():
        assert f"sec/{conjunto}/<data do download>/" in pastas
    assert "resultados/<estudo, conferência ou experimento>/<data da execução>/" in pastas
    for doc in inv_mod.DOCUMENTOS.values():
        texto = (inv_mod.RAIZ / doc).read_text(encoding="utf-8")
        assert "`python -m chiocca.guarda_privado`" in texto
        assert "`sec/<conjunto>/<data do download>/`" in texto
        assert "`resultados/<estudo, conferência ou experimento>/<data da execução>/`" in texto
        # e os PDFs da CVM desde a mudança e
        assert "`cvm/ipe-documentos/<data do download>/`" in texto
        assert "`cvm/enet-documentos/<data do download>/`" in texto
        # e as tabelas do laboratório dos EUA desde a mudança f
        assert "`resultados/laboratorio/<experimento>/<data da execução>/`" in texto
        assert "`python -m chiocca.guarda_privado laboratorio`" in texto
    for pasta in ("cvm/ipe-documentos/<data do download>/", "cvm/enet-documentos/<data do download>/"):
        assert pasta in pastas


# ----------------------------------------------------------------------------------------------------------------------
# A regra do regerável (decisão de Roberto de 21/12/2026)

CONFERENCIA = {"arquivo": "data/x.parquet", "comando": "python -m chiocca.x", "refeito_em": "2026-12-21",
               "commit": "7437a23b96800d113c436eee0211fd92e33b6899", "mesmo_sha256": True}  # fmt: skip


def _item(sha: str, tipo: str, situacao: str, **extra: object) -> dict[str, object]:
    return {"sha256": sha, "citado_em": [], "situacao": situacao, "tipo": tipo, "arquivo": "data/x.parquet",
            "baixado_em": "", "afeta": {"pt": "x", "en": "x"}, **extra}  # fmt: skip


@pytest.mark.parametrize(
    "conferencia",
    [{**CONFERENCIA, "mesmo_sha256": False}, {**CONFERENCIA, "refeito_em": "21/12/2026"},
     {**CONFERENCIA, "commit": "7437a23"}, {k: v for k, v in CONFERENCIA.items() if k != "comando"}, None],
)  # fmt: skip
def test_regeravel_so_com_a_conferencia_inteira(conferencia: dict[str, object] | None) -> None:
    assert inv_mod.conferido(_item(A, "gerado", "regeravel", conferencia=CONFERENCIA))
    item = _item(A, "gerado", "regeravel", **({"conferencia": conferencia} if conferencia else {}))
    assert not inv_mod.conferido(item) and not inv_mod.declarado(item)
    # a conferência só vale num gerado declarado regerável
    assert not inv_mod.conferido(_item(A, "download-cvm", "regeravel", conferencia=CONFERENCIA))
    assert not inv_mod.conferido(_item(A, "gerado", "so-no-ambiente", conferencia=CONFERENCIA))


def test_o_que_a_trava_aceita_por_declaracao_desde_21_12() -> None:
    assert inv_mod.declarado(_item(A, "lista", "com-roberto"))
    assert inv_mod.declarado(_item(A, "gerado", "chiocca-dados-privados"))
    assert inv_mod.declarado(_item(A, "gerado", "nao-guardada"))
    assert inv_mod.declarado(_item(A, "gerado", "regeravel", conferencia=CONFERENCIA))
    assert not inv_mod.declarado(_item(A, "gerado", "so-no-ambiente"))
    assert not inv_mod.declarado(_item(A, "download-cvm", "perdida"))


def test_o_inventario_acusa_gerado_so_no_ambiente_e_regeravel_sem_conferencia() -> None:
    inv = {"itens": [_item(A, "gerado", "so-no-ambiente"), _item(B, "gerado", "regeravel"),
                     _item(C, "gerado", "regeravel", conferencia=CONFERENCIA),
                     _item(D, "gerado", "chiocca-dados-privados")], "excecoes": []}  # fmt: skip
    problemas = inv_mod.problemas_do_inventario(inv, {}, set())
    assert [p[:64] for p in problemas] == [A, B]
    assert "só no ambiente" in problemas[0] and "sem a conferência registrada" in problemas[1]


def test_nenhum_gerado_so_no_ambiente_e_todo_regeravel_conferido(inv: dict) -> None:
    """Depois de 21/12/2026: os gerados que eram só do ambiente foram refeitos uma vez; os iguais têm a conferência
    registrada, os outros foram guardados pela exceção daquele dia."""
    assert not [i["sha256"] for i in inv["itens"] if i["situacao"] == "so-no-ambiente"]
    regeraveis = [i for i in inv["itens"] if i["situacao"] == "regeravel"]
    assert len(regeraveis) == 9 and all(inv_mod.conferido(i) for i in regeraveis)
    assert {i["conferencia"]["refeito_em"] for i in regeraveis} == {"2026-12-21"}
    assert inv_mod.problemas_do_inventario(inv, inv_mod.guardados(), inv_mod.historico()) == []


def test_o_identificador_fsds_refeito_da_o_mesmo_sha256(inv: dict) -> None:
    from chiocca.laboratorio import procedencia

    item = next(i for i in inv["itens"] if i["arquivo"] == "entrada fsds das fichas dos EUA")
    assert inv_mod.conferido(item) and item["conferencia"]["arquivo"] == "data/eua_manifesto.csv"
    assert procedencia.sha_registrado("fsds") == item["sha256"]


def test_a_base_e_o_armazem_guardados_pela_excecao_de_21_12(inv: dict) -> None:
    """Os 15 arquivos da base que o BR-EXP-001 leu, com o SHA-256 citado pelo resultado dele, estão no privado com a
    data em que foram gerados e a data em que foram guardados; a tabela de contas e o manifesto do armazém, também."""
    from chiocca import guarda_privado

    excecao = {i["arquivo"]: i for i in inv["itens"] if "excecao" in i}
    base = {a: i for a, i in excecao.items() if a.startswith("resultados/base/")}
    citados = guarda_privado.citados_pelo_br_exp_001()
    assert len(citados) == 15
    assert {a.rsplit("/", 1)[1]: i["sha256"] for a, i in base.items()} == citados
    assert all(a.startswith("resultados/base/2026-12-15/") for a in base)
    assert {i["excecao"]["gerado_em"] for i in base.values()} == {"2026-12-15"}
    assert {i["excecao"]["guardado_em"] for i in excecao.values()} == {guarda_privado.EXCECAO}
    assert {i["situacao"] for i in base.values()} == {guarda_privado.PRIVADOS}
    outros = {a: i["situacao"] for a, i in excecao.items() if a not in base}
    assert outros == {"resultados/armazem-mudanca5/2026-12-09/contas.parquet": guarda_privado.PRIVADOS,
                      "gerados/armazem-mudanca5/2026-12-09/manifesto.json": "dados-brutos"}  # fmt: skip
    for i in excecao.values():
        assert "exceção única" in i["afeta"]["pt"] and "one-off exception" in i["afeta"]["en"]
        assert "só no ambiente" not in i["afeta"]["pt"]


def test_do_branch_le_o_local_so_quando_ele_tem_o_remoto_inteiro(tmp_path: Path) -> None:
    """O envio (scripts/envia.sh, decisão de Roberto de 21/12/2026) faz o commit do pendente do dados-brutos antes das
    conferências e o envia antes do commit do main: a trava lê o que vai ser enviado. Um local atrasado não conta."""
    import os
    import subprocess

    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_AUTHOR_NAME="t", GIT_COMMITTER_NAME="t",
               GIT_AUTHOR_EMAIL="t@exemplo.invalid", GIT_COMMITTER_EMAIL="t@exemplo.invalid")  # fmt: skip

    def git(pasta: Path, *args: str) -> None:
        subprocess.run(["git", *args], cwd=pasta, check=True, capture_output=True, env=env)

    remoto, clone = tmp_path / "remoto.git", tmp_path / "clone"
    git(tmp_path, "init", "-q", "--bare", "-b", "dados-brutos", str(remoto))
    git(tmp_path, "init", "-q", "-b", "dados-brutos", str(clone))
    git(clone, "remote", "add", "origin", str(remoto))

    def commit(texto: str) -> None:
        (clone / "manifesto.csv").write_text(texto, encoding="utf-8")
        git(clone, "add", "manifesto.csv")
        git(clone, "commit", "-q", "-m", texto)

    commit("um\n")
    git(clone, "push", "-q", "origin", "dados-brutos")
    assert inv_mod.do_branch(clone, "dados-brutos", "manifesto.csv") == "um\n"
    commit("dois\n")  # à frente do remoto: vai no mesmo envio
    assert inv_mod.do_branch(clone, "dados-brutos", "manifesto.csv") == "dois\n"
    git(clone, "push", "-q", "origin", "dados-brutos")
    git(clone, "reset", "-q", "--hard", "HEAD~1")  # atrasado em relação ao remoto
    assert inv_mod.do_branch(clone, "dados-brutos", "manifesto.csv") == "dois\n"
    git(clone, "commit", "-q", "--allow-empty", "-m", "outro")  # divergente: vale o remoto
    assert inv_mod.do_branch(clone, "dados-brutos", "manifesto.csv") == "dois\n"


def test_a_trava_acusa_dado_de_pessoa_no_dados_brutos() -> None:
    """BR-19, opção A: com dado de pessoa, só os originais que saíram do branch (as linhas antigas ficam no
    manifesto); um arquivo novo com dado de pessoa no branch, pela linha ou pela ponta, é acusado. Dados sintéticos."""
    linhas = [
        {"caminho": "brutos/2026-11-23/cad_cia_aberta.csv", "onde": "dados-brutos"},  # movido para o privado
        {"caminho": "", "onde": "chiocca-dados-privados: cvm/dados-abertos/cadastro/2026-11-23/cad_cia_aberta.csv"},
        {"caminho": "cvm/sem-nomes/cadastro/2026-12-22/cad_cia_aberta.csv", "onde": "dados-brutos"},
        {"caminho": "cvm/dados-abertos/metadados/2026-12-22/fca_cia_aberta.zip", "onde": "dados-brutos"},
    ]
    fora = {"brutos/2026-11-23/cad_cia_aberta.csv"}
    arquivos = ["manifesto.csv", "cvm/sem-nomes/cadastro/2026-12-22/cad_cia_aberta.csv",
                "cvm/dados-abertos/metadados/2026-12-22/fca_cia_aberta.zip"]  # fmt: skip
    assert inv_mod.problemas_de_pessoa(linhas, fora, arquivos) == []
    novos = [{"caminho": "cvm/dados-abertos/fre/2026-12-23/fre_cia_aberta_2020.zip", "onde": "dados-brutos"}]
    assert len(inv_mod.problemas_de_pessoa(linhas + novos, fora, arquivos)) == 1
    assert len(inv_mod.problemas_de_pessoa(linhas, set(), arquivos)) == 1  # a linha de um original que não saiu
    sem_linha = [*arquivos, "cvm/enet/textos/2026-12-23/enet_1_relatorio.txt", "x/resol175.docx"]
    assert len(inv_mod.problemas_de_pessoa(linhas, fora, sem_linha)) == 2
