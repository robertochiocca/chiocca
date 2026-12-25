"""O mapa dos arquivos (decisão de Roberto de 15/12/2026): os documentos gerados do JSON e dos manifestos, o índice
por função e o teste da mudança h (nenhum comando grava fora das pastas do mapa)."""

from __future__ import annotations

import hashlib
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from chiocca import inventario_dados_brutos as inventario
from chiocca import mapa_dos_arquivos as m

RAIZ = Path(__file__).resolve().parents[1]


def test_os_documentos_estao_em_dia_com_o_json_e_os_manifestos() -> None:
    for lang, texto in m.documentos().items():
        assert (RAIZ / m.DOCUMENTOS[lang]).read_text(
            encoding="utf-8"
        ) == texto, f"{m.DOCUMENTOS[lang]} está desatualizado: python -m chiocca.mapa_dos_arquivos --documentos"


def test_o_indice_tem_cada_arquivo_guardado_uma_vez_sob_uma_funcao() -> None:
    mapa = m.le()
    arquivos = m.le_arquivos_guardados()
    linhas = m.indice(mapa, arquivos)
    listados = [(x["repositorio"], x["pasta"] + a) for x in linhas for a in x["arquivos"]]
    assert sorted(listados) == sorted(arquivos) and len(set(listados)) == len(listados)
    # os antigos, em brutos/<data>/, estão lá, inclusive as 364 tabelas do ENET e os dados abertos de 23/11/2026
    enet = [x for x in linhas if x["conjunto"] == "enet-tabelas"]
    antigos = [x for x in enet if x["pasta"].startswith("brutos/")]
    assert sum(len(x["arquivos"]) for x in antigos) == 364
    assert {x["pasta"] for x in antigos} == {f"brutos/{d}/enet/" for d in ("2026-11-23", "2026-11-24", "2026-12-15")}
    # os novos, na pasta do conjunto: a versão que faltava ao job do BR-03, com a escala da página (25/12/2026)
    assert {x["pasta"]: x["arquivos"] for x in enet if x not in antigos} == {
        "cvm/enet/tabelas/2026-12-25/": ["139514_con.csv", "139514_escala.json"]}  # fmt: skip
    # desde 22/12/2026 (BR-19, opção A), os dados abertos de 23/11/2026 com dado de pessoa estão só no privado, na
    # pasta do conjunto; no dados-brutos, em brutos/2026-11-23/, ficam os metadados
    assert any(x["pasta"] == "cvm/dados-abertos/dfp/2026-11-23/" and x["repositorio"] == "chiocca-dados-privados"
               and x["conjunto"] == "dfp" for x in linhas)  # fmt: skip
    assert any(x["pasta"] == "brutos/2026-11-23/" and x["conjunto"] == "metadados" for x in linhas)
    # o privado: os PDFs, a SEC, o pacote e os dois resultados por companhia; o estudo 2 inteiro
    privado = {x["pasta"] + a for x in linhas if x["repositorio"] == "chiocca-dados-privados" for a in x["arquivos"]}
    assert {"estudo-1/2026-12-15/sinais_empresa_ano.csv", "eua/2026-11-29/empresa_anos.csv.gz",
            "eua/2026-11-29/submissions.zip"} <= privado  # fmt: skip
    # o estudo 2: 57 arquivos até 22/12/2026; pela emenda 6, o cadastro original saiu da vista do estudo-2-dados (a
    # cópia que vale é a do privado) e entraram a versão sem nomes e a cadeia, em sem-nomes/
    estudo_2 = {(x["repositorio"], x["pasta"] + a) for x in linhas if x["funcao"] == "estudo-2" for a in x["arquivos"]}
    assert len(estudo_2) == 58 and ("estudo-2-dados", "brutos/cad_cia_aberta.csv") not in estudo_2
    assert {("estudo-2-dados", "sem-nomes/cad_cia_aberta.csv"), ("estudo-2-dados", "sem-nomes/cadeia.csv")} <= estudo_2
    assert "cvm/dados-abertos/cadastro/2026-11-23/cad_cia_aberta.csv" in privado


def test_classifica_para_sem_regra_ou_com_duas() -> None:
    regras = [{"funcao": "f", "conjunto": "a", "repositorio": "r", "caminho": r"x/[0-9]+\.csv"},
              {"funcao": "f", "conjunto": "b", "repositorio": "r", "caminho": r"x/1\.csv"}]  # fmt: skip
    assert m.classifica([("r", "x/2.csv")], regras)[0] == {
        "funcao": "f", "conjunto": "a", "repositorio": "r", "pasta": "x/", "arquivo": "2.csv"}  # fmt: skip
    for arquivo in (("r", "x/1.csv"), ("r", "y/2.csv"), ("s", "x/2.csv")):
        with pytest.raises(SystemExit, match="sem uma regra só"):
            m.classifica([arquivo], regras)


def test_o_json_do_mapa() -> None:
    mapa = m.le()
    ids = [f["id"] for f in mapa["funcoes"]]
    assert len(ids) == len(set(ids))
    conjuntos = {c["conjunto"]: c["funcao"] for c in mapa["conjuntos"]}
    assert set(conjuntos.values()) <= set(ids)
    assert all(r["conjunto"] in conjuntos and r["funcao"] == conjuntos[r["conjunto"]] for r in mapa["regras"])
    assert all(r["repositorio"] in m.REPOSITORIOS for r in mapa["regras"])
    assert [x["id"] for x in mapa["mudancas"]] == list("abcdefgh")
    assert {p["onde"] for p in mapa["pastas"]} <= set(mapa["lugares"])
    texto = (RAIZ / m.JSON).read_text(encoding="utf-8")
    assert not re.search(r"[0-9a-f]{64}", texto)  # nenhum SHA-256: os manifestos e o inventário é que os têm

    def textos(x: object) -> list[dict[str, str]]:
        if isinstance(x, dict):
            if set(x) & {"pt", "en"}:
                return [x]
            return [t for v in x.values() for t in textos(v)]
        if isinstance(x, list):
            return [t for v in x for t in textos(v)]
        return []

    # cada texto em PT e EN; vazio só nos dois (as pastas da estrutura sem nota)
    assert all(set(t) == {"pt", "en"} and bool(t["pt"]) == bool(t["en"]) for t in textos(mapa))


def test_nenhum_comando_grava_fora_das_pastas_do_mapa() -> None:
    """A mudança h: todo caminho escrito no código cai numa pasta do mapa, e a lista dos módulos que gravam é a do
    código, nos dois sentidos."""
    assert m.problemas_das_pastas(m.le()) == []


def test_a_mudanca_h_acusa_um_caminho_fora_do_mapa_e_um_modulo_novo_que_grava(tmp_path: Path) -> None:
    (tmp_path / "chiocca").mkdir()
    (tmp_path / "chiocca" / "novo.py").write_text(
        "from pathlib import Path\nRAIZ = Path('.')\n"
        "def f() -> None:\n    (RAIZ / 'saidas' / 'x.csv').write_text('a')\n"
        "    (RAIZ / 'data' / 'base' / 'b.csv').write_text('b')\n"
        "    Path('resultados/c.csv').write_text('c')\n    Path('dados/d.csv').write_text('d')\n",
        encoding="utf-8",
    )
    (tmp_path / "chiocca" / "le.py").write_text("x = open('data/cdi_sgs4389.csv').read()\n", encoding="utf-8")
    mapa = {"pastas": m.le()["pastas"], "escritores": ["chiocca/le.py"]}
    p = m.problemas_das_pastas(mapa, tmp_path)
    assert "chiocca/novo.py: o caminho saidas/x.csv está fora das pastas do mapa" in p
    assert "chiocca/novo.py: grava arquivo e não está na lista do mapa" in p
    assert "chiocca/le.py: está na lista do mapa e não grava arquivo" in p
    assert not any("data/base" in x or "resultados/c.csv" in x for x in p)
    # um texto que não começa por uma pasta do topo (`dados/`) não é tomado por caminho
    assert not any("dados/d.csv" in x for x in p)


@pytest.mark.parametrize(
    ("padrao", "caminho", "cobre"),
    [
        ("data/base/**", "data/base/sinais.parquet", True),
        ("data/base/**", "data/base", True),
        ("data/base/**", "data", True),  # uma pasta acima
        ("data/*.csv", "data/cdi_sgs4389.csv", True),
        ("data/*.csv", "data/novo/x.csv", True),  # o fnmatch deixa `*` passar de `/`; a pasta é que importa
        ("data/*.csv", "data/novo.parquet", False),
        ("data/eua/confirmacao/*/dff.csv", "data/eua/confirmacao/2025/dff.csv", True),
        ("docs/**", "docs/laboratorio/x*", True),
        ("data/base/**", "dados/base", False),
        ("resultados/**", "resultadosx/a.csv", False),
    ],
)
def test_cobre(padrao: str, caminho: str, cobre: bool) -> None:
    assert m._cobre(padrao, caminho) is cobre


def test_caminhos_no_codigo() -> None:
    fonte = (
        "RAIZ = None\nraiz = None\nx = RAIZ / 'docs' / 'a.json'\ny = RAIZ / f'resultados/{1}.csv'\n"
        "z = raiz / 'cad.csv'\nw = RAIZ / nome\nu = 'data/brutos/cvm'\nv = 'https://dados.cvm.gov.br/dados/x'\n"
        "t = 'data e hora'\n"
    )
    achados = set(m.caminhos_no_codigo(fonte))
    assert {"data/brutos/cvm", "docs/a.json", "resultados/*"} <= achados
    # `raiz` pode ser outra pasta; `RAIZ / nome` só existe na execução; um endereço e um texto não são caminhos
    assert not {x for x in achados if "cad.csv" in x or "nome" in x or "://" in x or " " in x}


# A verificação de fim de sessão (mudança g)


def _git(raiz: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(raiz), *args], check=True, capture_output=True)


@pytest.fixture()
def identidade(monkeypatch: pytest.MonkeyPatch) -> None:
    for k in ("GIT_AUTHOR_NAME", "GIT_COMMITTER_NAME"):
        monkeypatch.setenv(k, "teste")
    for k in ("GIT_AUTHOR_EMAIL", "GIT_COMMITTER_EMAIL"):
        monkeypatch.setenv(k, "teste@exemplo.invalid")


def test_o_json_da_verificacao_de_fim_de_sessao() -> None:
    mapa = m.le()
    ambiente = [p["padrao"] for p in mapa["pastas"] if p["onde"] == "ambiente"]
    # os regeráveis e o que fica de fora estão em pastas do ambiente; o que fica de fora é uma pasta inteira
    assert all(any(m._cobre(a, r["padrao"].removesuffix("/**")) for a in ambiente) for r in mapa["regeraveis"])
    assert all(x["padrao"] in ambiente and x["padrao"].endswith("/**") for x in mapa["fora_da_verificacao"])
    assert all(r["comando"].startswith("python -m chiocca.") for r in mapa["regeraveis"])


def test_classifica_o_ambiente() -> None:
    shas = {"data/brutos/a.csv": "1", "data/base/b.parquet": "2", "data/base/c.parquet": "3", "resultados/d.csv": "4",
            "data/base/e.csv.gz": "5", "resultados/f.csv": "2"}  # fmt: skip
    c = m.classifica_o_ambiente(shas, {"1", "3"}, ["data/base/**"], {"2"})
    # guardado vale mais que regerável; regerável só numa pasta regerável e com o SHA-256 já refeito igual (regra de
    # 21/12/2026): numa pasta regerável sem a conferência, ou conferido fora da pasta, fica só no ambiente
    assert c == {"guardados": ["data/base/c.parquet", "data/brutos/a.csv"], "regeraveis": ["data/base/b.parquet"],
                 "so_no_ambiente": ["data/base/e.csv.gz", "resultados/d.csv", "resultados/f.csv"]}  # fmt: skip


def test_conferencia_da_regeracao(tmp_path: Path, identidade: None, monkeypatch: pytest.MonkeyPatch) -> None:
    """A regra de 21/12/2026: só sai regerável o arquivo que, refeito noutro clone, deu o mesmo SHA-256; o resto vira
    problema, para ser guardado no mesmo dia."""
    raiz, refeito = tmp_path / "raiz", tmp_path / "refeito"
    for r in (raiz, refeito):
        _git(tmp_path, "init", "-q", str(r))
    (raiz / m.JSON).parent.mkdir(parents=True)
    shutil.copyfile(RAIZ / m.JSON, raiz / m.JSON)
    (raiz / inventario.JSON).parent.mkdir(parents=True, exist_ok=True)
    (raiz / inventario.JSON).write_text('{"itens": []}\n', encoding="utf-8")
    arquivos = {"data/armazem_mudanca5/a.parquet": (b"a", b"a"), "data/armazem_mudanca5/b.parquet": (b"b", b"b2"),
                "data/armazem_mudanca5/c.parquet": (b"c", None), "data/base/d.csv.gz": (b"d", b"d"),
                "data/brutos/e.csv": (b"e", b"e")}  # fmt: skip
    for caminho, (aqui, la) in arquivos.items():
        for r, b in ((raiz, aqui), (refeito, la)):
            if b is not None:
                (r / caminho).parent.mkdir(parents=True, exist_ok=True)
                (r / caminho).write_bytes(b)
    _git(refeito, "commit", "-q", "--allow-empty", "-m", "refeito")
    commit = subprocess.run(["git", "-C", str(refeito), "rev-parse", "HEAD"], check=True, capture_output=True,
                            text=True).stdout.strip()  # fmt: skip
    # o d já está guardado; o e não está numa pasta regerável
    monkeypatch.setattr(m, "guardados", lambda raiz: {hashlib.sha256(b"d").hexdigest()})
    novos, problemas = m.conferencia_da_regeracao(raiz, refeito, hoje="2026-12-21")
    assert [n["arquivo"] for n in novos] == ["data/armazem_mudanca5/a.parquet"]
    assert novos[0]["sha256"] == hashlib.sha256(b"a").hexdigest() and novos[0]["situacao"] == "regeravel"
    assert novos[0]["conferencia"] == {"arquivo": "data/armazem_mudanca5/a.parquet",
                                       "comando": "python -m chiocca.v2.mapa_do_dinheiro armazem",
                                       "refeito_em": "2026-12-21", "commit": commit, "mesmo_sha256": True}  # fmt: skip
    assert inventario.conferido(novos[0]) and inventario.declarado(novos[0])
    assert problemas == [
        "data/armazem_mudanca5/b.parquet: refeito com outro SHA-256; guardar no mesmo dia em que é gerado",
        f"data/armazem_mudanca5/c.parquet: não foi refeito em {refeito}",
    ]
    # registrado, o a passa a regerável na verificação; o b e o c continuam só no ambiente
    monkeypatch.setattr(inventario, "citados", lambda raiz: {})
    monkeypatch.setattr(inventario, "grava_documentos", lambda raiz: None)
    m.registra_conferencia(raiz, novos)
    assert m.conferidos(raiz) == {novos[0]["sha256"]}
    assert m.conferencia_da_regeracao(raiz, refeito, hoje="2026-12-21")[0] == []
    shas = {a: hashlib.sha256(b).hexdigest() for a, (b, _) in arquivos.items()}
    c = m.classifica_o_ambiente(shas, m.guardados(raiz), [r["padrao"] for r in m.le(raiz)["regeraveis"]],
                                m.conferidos(raiz))  # fmt: skip
    assert c["regeraveis"] == ["data/armazem_mudanca5/a.parquet"]
    assert c["so_no_ambiente"] == ["data/armazem_mudanca5/b.parquet", "data/armazem_mudanca5/c.parquet",
                                   "data/brutos/e.csv"]  # fmt: skip


def test_os_regeraveis_do_mapa_tem_a_conferencia_de_21_12() -> None:
    """Cada pasta regerável diz o que a conferência de 21/12/2026 achou, em PT e EN; os itens conferidos do inventário
    estão numa pasta regerável do mapa, com o comando dela."""
    mapa = m.le()
    assert all(r["conferencia"]["pt"] and r["conferencia"]["en"] for r in mapa["regeraveis"])
    for i in inventario.le_inventario()["itens"]:
        if inventario.conferido(i) and i["arquivo"].startswith("data/"):
            r = m._regeravel_de(i["arquivo"], mapa)
            assert r is not None and r["comando"] == i["conferencia"]["comando"], i["arquivo"]


def test_arquivos_do_ambiente(tmp_path: Path) -> None:
    _git(tmp_path, "init", "-q")
    for a in ("data/brutos/x/a.csv", "data/brutos/b.csv", "data/privado/c.csv", "resultados/d.csv", "docs/e.md"):
        (tmp_path / a).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / a).write_text(a, encoding="utf-8")
    _git(tmp_path, "add", "data/brutos/b.csv")
    mapa = {
        "pastas": [{"padrao": p, "onde": o} for p, o in
                   (("data/brutos/**", "ambiente"), ("data/privado/**", "ambiente"), ("resultados/**", "ambiente"),
                    ("docs/**", "git"))],
        "fora_da_verificacao": [{"padrao": "data/privado/**"}],
    }  # fmt: skip
    # o versionado, o que fica de fora e o que mora no Git não entram
    assert m.arquivos_do_ambiente(mapa, tmp_path) == ["data/brutos/x/a.csv", "resultados/d.csv"]


def test_pendencias_do_git(tmp_path: Path, identidade: None) -> None:
    remoto, clone = tmp_path / "remoto.git", tmp_path / "clone"
    _git(tmp_path, "init", "-q", "--bare", str(remoto))
    _git(tmp_path, "clone", "-q", str(remoto), str(clone))
    (clone / "a.txt").write_text("1", encoding="utf-8")
    (clone / ".gitignore").write_text("ignorado/\n", encoding="utf-8")
    _git(clone, "add", "a.txt", ".gitignore")
    _git(clone, "commit", "-q", "-m", "primeiro")
    _git(clone, "push", "-q", "origin", "HEAD")
    assert m.pendencias_do_git(clone) == []
    (clone / "a.txt").write_text("2", encoding="utf-8")
    (clone / "novo").mkdir()
    (clone / "novo" / "b.txt").write_text("b", encoding="utf-8")
    (clone / "ignorado").mkdir()
    (clone / "ignorado" / "c.txt").write_text("c", encoding="utf-8")
    assert m.pendencias_do_git(clone) == ["clone: novo/b.txt (fora do Git)", "clone: a.txt (alterado sem commit)"]
    _git(clone, "add", "a.txt", "novo/b.txt")
    _git(clone, "commit", "-q", "-m", "segundo")
    p = m.pendencias_do_git(clone)
    assert len(p) == 1 and re.fullmatch(r"clone: commit [0-9a-f]{7} não enviado", p[0])
    assert m.pendencias_do_git(clone, m.nao_enviados(clone)) == []  # levado pelo envio em curso (scripts/envia.sh)
    _git(clone, "push", "-q", "origin", "HEAD")
    assert m.pendencias_do_git(clone) == []
