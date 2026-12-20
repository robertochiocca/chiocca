"""O mapa dos arquivos (decisão de Roberto de 15/12/2026): os documentos gerados do JSON e dos manifestos, o índice
por função e o teste da mudança h (nenhum comando grava fora das pastas do mapa)."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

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
    assert sum(len(x["arquivos"]) for x in enet) == 364
    assert {x["pasta"] for x in enet} == {f"brutos/{d}/enet/" for d in ("2026-11-23", "2026-11-24", "2026-12-15")}
    assert any(x["pasta"] == "brutos/2026-11-23/" and x["conjunto"] == "dfp" for x in linhas)
    # o privado: os PDFs, a SEC, o pacote e os dois resultados por companhia; o estudo 2 inteiro
    privado = {x["pasta"] + a for x in linhas if x["repositorio"] == "chiocca-dados-privados" for a in x["arquivos"]}
    assert {"estudo-1/2026-12-15/sinais_empresa_ano.csv", "eua/2026-11-29/empresa_anos.csv.gz",
            "eua/2026-11-29/submissions.zip"} <= privado  # fmt: skip
    assert sum(len(x["arquivos"]) for x in linhas if x["funcao"] == "estudo-2") == 57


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
