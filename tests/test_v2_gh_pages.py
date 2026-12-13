"""Montagem do branch gh-pages (pedido de 10/11/2026): só o site exportado, o .nojekyll e o manifesto com o commit de
origem, os comandos, a data e o hash de cada arquivo; o .git da cópia de trabalho fica intacto."""

from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

import pytest

from chiocca.v2 import gh_pages, mapa_do_dinheiro

DEMO = {"empresas": 2, "investigacoes": 3, "arquivos": 9, "bytes": 100, "segundos": 1.0}
INDICE = json.dumps({"empresas": [{"cd_cvm": "21"}, {"cd_cvm": "22"}]})
ARMAZEM = {"ultimo_exercicio_liberado": 2023, "data_referencia_maxima": "2024-12-31", "arquivos_sha256": {}}
VARREDURA = {"prefixo": "/chiocca", "empresas": 2, "investigacoes_abertas": 6, "com_aviso_de_diferenca": 1,
             "mapas_desenhados": 4, "links_do_mapa_nas_empresas": 2, "problemas": {}}  # fmt: skip


def _site(raiz: Path, base_path: str = "/chiocca") -> Path:
    site = raiz / "out"
    (site / "demo" / "investigacoes").mkdir(parents=True)
    (site / "index.html").write_text(f'<script src="{base_path}/_next/static/a.js"></script>', encoding="utf-8")
    (site / "demo" / "manifesto.json").write_text(json.dumps(DEMO), encoding="utf-8")
    (site / "demo" / "investigacoes" / "pt.pdf").write_bytes(b"%PDF-1.4 teste")
    (site / "_next").mkdir()
    (site / "_next" / "a.js").write_text("x", encoding="utf-8")
    (site / "demo" / "indice.json").write_text(INDICE, encoding="utf-8")
    _mapa(site)
    return site


def _mapa(site: Path) -> dict[str, object]:
    """O mapa do dinheiro como `mapa_do_dinheiro site` o escreve, para as companhias do índice da demonstração."""
    arm = site.parent / "armazem_manifesto.json"
    arm.write_text(json.dumps(ARMAZEM), encoding="utf-8")
    mapas = {cd: {"cd_cvm": cd, "exercicios": {"2021": {"caixa_do_ano": 1}}} for cd in ("21", "22")}
    return mapa_do_dinheiro.escreve_mapas(mapas, site / "mapa", site / "demo" / "indice.json", arm)


def test_monta_o_site_com_nojekyll_e_manifesto(tmp_path: Path) -> None:
    site, destino = _site(tmp_path), tmp_path / "gh-pages"
    destino.mkdir()
    (destino / ".git").write_text("gitdir: ../.git/worktrees/gh-pages", encoding="utf-8")
    (destino / "velho.html").write_text("sai", encoding="utf-8")  # arquivo da montagem anterior
    origem = {"repositorio": "robertochiocca/chiocca", "branch": "b", "commit": "c" * 40}
    m = gh_pages.montar(site, destino, origem, "2026-11-10T00:00:00+00:00", VARREDURA)
    assert (destino / ".git").read_text(encoding="utf-8").startswith("gitdir:") and not (
        destino / "velho.html"
    ).exists()
    assert (destino / ".nojekyll").read_bytes() == b""
    salvo = json.loads((destino / "manifesto.json").read_text(encoding="utf-8"))
    assert salvo == m and m["origem"] == origem and m["comandos"] == gh_pages.COMANDOS and m["data"].startswith("2026")
    esperado = {".nojekyll", "index.html", "_next/a.js", "demo/manifesto.json", "demo/investigacoes/pt.pdf",
                "demo/indice.json", "mapa/21.json", "mapa/22.json", "mapa/manifesto.json"}  # fmt: skip
    assert set(m["arquivos"]) == esperado  # nem o .git nem o próprio manifesto
    for nome, h in m["arquivos"].items():
        assert hashlib.sha256((destino / nome).read_bytes()).hexdigest() == h
    assert m["total"] == {"arquivos": 9, "bytes": sum((destino / a).stat().st_size for a in esperado)}
    assert m["demonstracao"] == DEMO and m["varredura"]["investigacoes_abertas"] == 6
    assert m["mapa"]["companhias"] == 2 and m["mapa"]["empresas_anos_com_mapa"] == 2
    assert m["mapa"]["manifesto_sha256"] == m["arquivos"]["mapa/manifesto.json"]
    assert m["mapa"]["armazem"]["ultimo_exercicio_liberado"] == 2023
    assert all(c in gh_pages.MAPA for c in ("mapa_do_dinheiro site", "web/public/mapa"))
    for comandos in (gh_pages.COMANDOS, gh_pages.COMANDOS_PUBLICADA, gh_pages.COMANDOS_PDFS):
        assert comandos.index(gh_pages.MAPA) < next(k for k, c in enumerate(comandos) if "build:estatico" in c)


def test_mapa_do_dinheiro_conferido_pelo_manifesto(tmp_path: Path) -> None:
    """O mapa do dinheiro (aprovado para o site oficial em 09/12/2026) entra pelo mesmo caminho dos outros dados: a
    montagem recusa o site sem o manifesto do mapa, com um JSON mudado, sobrando ou faltando, ou com outras companhias
    que não as do índice da demonstração, antes de trocar qualquer coisa."""
    destino = tmp_path / "gh-pages"
    destino.mkdir()
    (destino / "velho.html").write_text("fica", encoding="utf-8")
    origem = {"repositorio": "r", "branch": "b", "commit": "c"}
    casos = {
        "falta o mapa": lambda s: (s / "mapa" / "manifesto.json").unlink(),
        "não confere com o manifesto": lambda s: (s / "mapa" / "21.json").write_text("{}", encoding="utf-8"),
        "não confere com o manifesto ": lambda s: (s / "mapa" / "23.json").write_text("{}", encoding="utf-8"),
        "não confere com o manifesto  ": lambda s: (s / "mapa" / "22.json").unlink(),
        "companhias do índice": lambda s: (s / "demo" / "indice.json").write_text(
            json.dumps({"empresas": [{"cd_cvm": "21"}]}), encoding="utf-8"
        ),
    }
    for k, (erro, estraga) in enumerate(casos.items()):
        site = _site(tmp_path / str(k))
        estraga(site)
        with pytest.raises(SystemExit, match=erro.strip()):
            gh_pages.montar(site, destino, origem, "d", VARREDURA)
    assert (destino / "velho.html").exists()  # nada foi trocado


def test_recusa_site_sem_subpasta_ou_varredura_com_problema(tmp_path: Path) -> None:
    destino = tmp_path / "gh-pages"
    destino.mkdir()
    origem = {"repositorio": "r", "branch": "b", "commit": "c"}
    with pytest.raises(SystemExit, match="NEXT_PUBLIC_BASE_PATH"):
        gh_pages.montar(_site(tmp_path / "a", base_path=""), destino, origem, "d", VARREDURA)
    site = _site(tmp_path / "b")
    with pytest.raises(SystemExit, match="varredura"):
        gh_pages.montar(site, destino, origem, "d", VARREDURA | {"problemas": {"x": ["erro"]}})
    with pytest.raises(SystemExit, match="todas as investigações"):
        gh_pages.montar(site, destino, origem, "d", VARREDURA | {"investigacoes_abertas": 2})
    sem_mapa = {k: v for k, v in VARREDURA.items() if k != "mapas_desenhados"}
    with pytest.raises(SystemExit, match="não conferiu o mapa"):
        gh_pages.montar(site, destino, origem, "d", sem_mapa)


def test_demonstracao_publicada_tem_de_ser_identica(tmp_path: Path) -> None:
    """Com --demonstracao-publicada, a pasta demo/ do site novo é a do gh-pages atual, byte a byte (pedido de
    24/11/2026); o manifesto registra de onde ela veio, e um arquivo diferente recusa a montagem antes da troca."""
    site, destino = _site(tmp_path), tmp_path / "gh-pages"
    destino.mkdir()
    (destino / ".git").write_text("gitdir: x", encoding="utf-8")
    shutil.copytree(site / "demo", destino / "demo")
    anterior = {"origem": {"commit": "a" * 40}}
    (destino / "manifesto.json").write_text(json.dumps(anterior), encoding="utf-8")
    origem = {"repositorio": "robertochiocca/chiocca", "branch": "b", "commit": "c" * 40}
    m = gh_pages.montar(site, destino, origem, "2026-11-24T00:00:00+00:00", VARREDURA, publicada="d" * 40)
    assert m["comandos"] == gh_pages.COMANDOS_PUBLICADA
    assert m["demonstracao_publicada"] == {
        "gh_pages_commit": "d" * 40,
        "gerada_do_commit": "a" * 40,
        "arquivos_identicos": 3,  # o manifesto da demo, o índice e o PDF
        "bytes": m["demonstracao_publicada"]["bytes"],
    }
    (site / "demo" / "investigacoes" / "pt.pdf").write_bytes(b"%PDF-1.4 outro")
    with pytest.raises(SystemExit, match="não é a publicada"):
        gh_pages.montar(site, destino, origem, "d", VARREDURA, publicada="d" * 40)
    assert (destino / "demo" / "investigacoes" / "pt.pdf").read_bytes() == b"%PDF-1.4 teste"  # nada foi trocado


def test_segundo_reaproveitamento_guarda_o_commit_que_gerou_a_demonstracao(tmp_path: Path) -> None:
    """Se a montagem anterior já reaproveitou a demonstração, o commit que a gerou é o que ela registrou, não o
    commit do site anterior (correção de 30/11/2026)."""
    site, destino = _site(tmp_path), tmp_path / "gh-pages"
    destino.mkdir()
    (destino / ".git").write_text("gitdir: x", encoding="utf-8")
    shutil.copytree(site / "demo", destino / "demo")
    anterior = {"origem": {"commit": "e" * 40}, "demonstracao_publicada": {"gerada_do_commit": "a" * 40}}
    (destino / "manifesto.json").write_text(json.dumps(anterior), encoding="utf-8")
    origem = {"repositorio": "robertochiocca/chiocca", "branch": "b", "commit": "c" * 40}
    m = gh_pages.montar(site, destino, origem, "2026-11-30T00:00:00+00:00", VARREDURA, publicada="d" * 40)
    assert m["demonstracao_publicada"]["gerada_do_commit"] == "a" * 40
    assert m["demonstracao_publicada"]["gh_pages_commit"] == "d" * 40


def test_pdfs_regerados_do_json_com_o_resto_identico(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Com --pdfs-regerados (decisão de 01/12/2026), só os PDFs de investigação podem mudar, cada um igual ao que o
    código gera do JSON ao lado; qualquer outro arquivo diferente, ou um PDF que não seja o gerado, recusa a montagem.
    """
    monkeypatch.setattr(gh_pages, "_pdf_do_json", lambda p: b"%PDF-1.4 " + p.with_suffix(".json").read_bytes())
    site, destino = _site(tmp_path), tmp_path / "gh-pages"
    (site / "demo" / "investigacoes" / "pt.json").write_text('{"a": 1}', encoding="utf-8")
    destino.mkdir()
    (destino / ".git").write_text("gitdir: x", encoding="utf-8")
    shutil.copytree(site / "demo", destino / "demo")
    (destino / "manifesto.json").write_text(json.dumps({"origem": {"commit": "a" * 40}}), encoding="utf-8")
    assert gh_pages.regerar_pdfs(site / "demo") == {"pdfs": 1, "mudaram": 1}
    assert gh_pages.regerar_pdfs(site / "demo") == {"pdfs": 1, "mudaram": 0}  # a segunda vez não muda nada
    origem = {"repositorio": "robertochiocca/chiocca", "branch": "b", "commit": "c" * 40}
    with pytest.raises(SystemExit, match="não é a publicada"):  # sem a rota, o PDF diferente recusa
        gh_pages.montar(site, destino, origem, "d", VARREDURA, publicada="d" * 40)
    with pytest.raises(SystemExit, match="só vale com"):
        gh_pages.montar(site, destino, origem, "d", VARREDURA, pdfs_regerados=True)
    (site / "demo" / "indice.json").write_text("[1]", encoding="utf-8")  # outro arquivo diferente recusa
    with pytest.raises(SystemExit, match="não é a publicada"):
        gh_pages.montar(site, destino, origem, "d", VARREDURA, publicada="d" * 40, pdfs_regerados=True)
    (site / "demo" / "indice.json").write_text(INDICE, encoding="utf-8")
    (site / "demo" / "investigacoes" / "pt.pdf").write_bytes(b"%PDF-1.4 feito a mao")  # não é o gerado
    with pytest.raises(SystemExit, match="não são o que o código gera"):
        gh_pages.montar(site, destino, origem, "d", VARREDURA, publicada="d" * 40, pdfs_regerados=True)
    gh_pages.regerar_pdfs(site / "demo")
    m = gh_pages.montar(site, destino, origem, "2026-12-01T00:00:00+00:00", VARREDURA, publicada="d" * 40,
                        pdfs_regerados=True)  # fmt: skip
    assert m["comandos"] == gh_pages.COMANDOS_PDFS
    assert m["demonstracao_publicada"]["pdfs_regerados"] == {"pdfs": 1, "mudaram": 1}
    assert m["demonstracao_publicada"]["arquivos_identicos"] == 3  # o manifesto da demo, o índice e o JSON
    assert (destino / "demo" / "investigacoes" / "pt.pdf").read_bytes() == b'%PDF-1.4 {"a": 1}'
