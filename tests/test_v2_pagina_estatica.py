"""A moldura das prévias estáticas: fora dos buscadores, sem JavaScript, com as cores e as letras do site e a faixa que
diz que é prévia."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from chiocca.base import RAIZ
from chiocca.v2 import pagina_estatica as pe
from tests.test_v2_docs import AVISO_EN, AVISO_PT

AVISO = {"pt": AVISO_PT, "en": AVISO_EN}
TEXTO = "# Um título\n\nUm parágrafo.\n\n| Conta | Valor |\n| --- | ---: |\n| Um | 1 |"
PAGINA = {
    lang: pe.pagina('Um "título"', "O resumo.", TEXTO, lang, "Os números saem de [um arquivo](https://exemplo.org/x).")
    for lang in ("pt", "en")
}


@pytest.mark.parametrize("lang", ["pt", "en"])
def test_a_pagina_e_previa_fora_dos_buscadores_e_sem_javascript(lang: str) -> None:
    p = PAGINA[lang]
    assert '<meta name="robots" content="noindex, nofollow">' in p and p.startswith("<!DOCTYPE html>")
    assert "<script" not in p and "default-src 'none'" in p and "script-src" not in p
    assert {"pt": "Prévia, não é o site oficial", "en": "Preview, not the official site"}[lang] in p
    assert AVISO[lang] in p and "<title>Um &quot;título&quot; · Chiocca</title>" in p
    assert f'<html lang="{ {"pt": "pt-BR", "en": "en"}[lang] }">' in p
    assert {"pt": 'href="en/"', "en": 'href="../" lang="pt-BR"'}[lang] in p
    assert '<a href="https://exemplo.org/x" rel="noopener noreferrer">um arquivo</a>' in p[p.index("<footer") :]
    assert not re.search(r"url\(\"?https?:", p)  # nada de fora é carregado


def test_as_cores_e_as_letras_sao_as_do_site() -> None:
    for lang, pasta in (("pt", "fontes/"), ("en", "../fontes/")):
        assert PAGINA[lang].count("@font-face{") == 5 and f'url("{pasta}inter-400.woff2")' in PAGINA[lang]
        assert (
            "--preto:#0a0a0a" in PAGINA[lang]
            and "@media (prefers-color-scheme:dark){:root{--preto:#f5f5f5" in PAGINA[lang]
        )
        cores = set(re.findall(r"#[0-9a-fA-F]{3,8}\b", PAGINA[lang]))
        assert cores and all(len(set(re.findall("..", c[1:]))) == 1 for c in cores)  # só preto, branco e cinzas


def test_escreve_so_os_arquivos_da_previa(tmp_path: Path) -> None:
    arquivos = pe.escreve(PAGINA, tmp_path)
    no_disco = sorted(p.relative_to(tmp_path).as_posix() for p in tmp_path.rglob("*") if p.is_file())
    assert arquivos == no_disco and len(arquivos) == 9
    assert (tmp_path / "index.html").read_text(encoding="utf-8") == PAGINA["pt"]
    assert (tmp_path / "en" / "index.html").read_text(encoding="utf-8") == PAGINA["en"]
    assert (tmp_path / "fontes" / "OFL-Inter.txt").read_bytes() == (RAIZ / "web/fontes/OFL-Inter.txt").read_bytes()
    assert pe.escreve(PAGINA, tmp_path) == arquivos  # de novo, por cima
    (tmp_path / "outro.html").write_text("x", encoding="utf-8")
    with pytest.raises(SystemExit, match="não são da prévia"):
        pe.escreve(PAGINA, tmp_path)
    with pytest.raises(ValueError, match="uma em inglês"):
        pe.escreve({"pt": ""}, tmp_path)
