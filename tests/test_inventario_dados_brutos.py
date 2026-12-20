"""Inventário dos dados brutos e a trava dos SHA-256 citados (decisão de Roberto de 14/12/2026)."""

from __future__ import annotations

import csv
import io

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
    no_branch = [r for r in linhas if r["onde"] == "dados-brutos"]
    privados = [r for r in linhas if r["onde"] != "dados-brutos"]
    db = inv["dados_brutos"]
    assert db["arquivos"] == len(no_branch)
    assert db["bytes"] == sum(int(r["bytes"]) for r in no_branch)
    maior = max(no_branch, key=lambda r: int(r["bytes"]))
    assert db["maior"] == {"caminho": maior["caminho"], "bytes": int(maior["bytes"])}
    por_data: dict[str, int] = {}
    for r in no_branch:
        data = r["caminho"].split("/")[1]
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
            inicios = [x.replace("<data do download>", dia) for x in [f"brutos/{dia}/", *pastas]]
            assert any(r["caminho"].startswith(x) for x in inicios), r["caminho"]
            assert r["caminho"].endswith(f"/{r['arquivo']}"), r["caminho"]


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
