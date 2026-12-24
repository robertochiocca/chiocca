"""A pasta dos votos de processos sancionadores no privado (item 3 da resposta de Roberto ao relatório de 22/12/2026):
o mapa tem a regra e a pasta, PT e EN; cada voto tem uma linha no manifesto do `dados-brutos` que diz onde está, sem o
endereço (que traz nome de pessoa e fica só no README do privado); e o SHA-256 do voto já guardado está no BR-19."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from chiocca import inventario_dados_brutos as inv_mod
from chiocca import mapa_dos_arquivos as mapa_mod

RAIZ = Path(__file__).resolve().parents[1]
PASTA = "cvm/processos-sancionadores/"
VOTO = "cvm/processos-sancionadores/2026-12-22/pas_19957-003588-2023-87_voto_relator.pdf"
SHA = "630c8c9703a3d9387c6816de036885f8194c755223be11ca921ccd490ea346a5"
REGISTRO = {"pt": "docs/auditoria/registro-de-achados.md", "en": "docs/en/audit/findings-register.md"}


def test_o_mapa_tem_a_regra_o_conjunto_e_a_pasta_dos_votos() -> None:
    m = mapa_mod.le()
    regras = [r for r in m["regras"] if r["repositorio"] == "chiocca-dados-privados" and r["caminho"].startswith(PASTA)]
    assert len(regras) == 1 and regras[0]["conjunto"] == "processos-sancionadores"
    assert re.fullmatch(regras[0]["caminho"], VOTO)
    assert not re.fullmatch(regras[0]["caminho"], VOTO.replace(".pdf", ".txt"))
    assert {"conjunto": "processos-sancionadores", "funcao": "cvm-documentos"}.items() <= next(
        c for c in m["conjuntos"] if c["conjunto"] == "processos-sancionadores").items()  # fmt: skip
    pastas = [p["pasta"] for p in m["estrutura_pastas"]["chiocca-dados-privados"]]
    assert {"pt": "cvm/processos-sancionadores/<data do download>/",
            "en": "cvm/processos-sancionadores/<download date>/"} in pastas  # fmt: skip
    for lingua, doc in mapa_mod.DOCUMENTOS.items():
        texto = (RAIZ / doc).read_text(encoding="utf-8")
        assert "cvm/processos-sancionadores/" in texto, lingua


def test_cada_voto_tem_linha_no_manifesto_sem_endereco() -> None:
    linhas = [r for r in inv_mod.manifesto_dados_brutos() if r["onde"].startswith(f"chiocca-dados-privados: {PASTA}")]
    assert linhas, "o voto guardado não tem linha no manifesto do dados-brutos"
    assert all(r["url"] == "" and r["caminho"] == "" for r in linhas)
    voto = [r for r in linhas if r["onde"] == f"chiocca-dados-privados: {VOTO}"]
    assert len(voto) == 1
    assert (voto[0]["sha256"], voto[0]["bytes"], voto[0]["baixado_em_utc"]) == (SHA, "823471", "2026-12-22T03:22:47Z")


@pytest.mark.parametrize("lingua", ["pt", "en"])
def test_o_br19_tem_o_sha256_do_voto(lingua: str) -> None:
    texto = (RAIZ / REGISTRO[lingua]).read_text(encoding="utf-8")
    i = texto.index("### BR-19 ·")
    bloco = texto[i : texto.index("\n## ", i)]
    assert SHA in bloco
    assert "ainda não tem linha de manifesto" not in bloco and "has no manifest row yet" not in bloco
