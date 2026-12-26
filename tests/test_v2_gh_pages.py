"""Montagem do branch gh-pages (pedido de 10/11/2026): só o site exportado, o .nojekyll e o manifesto com o commit de
origem, os comandos, a data e o hash de cada arquivo; o .git da cópia de trabalho fica intacto."""

from __future__ import annotations

import hashlib
import json
import re
import shutil
from pathlib import Path
from typing import Any

import pytest

from chiocca.base import RAIZ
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


def test_fontes_citadas_so_trocam_a_fonte_do_indice(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Com --fontes-citadas (decisão de Roberto de 22/12/2026, opção a do BR-19), o `indice.json` só pode mudar na fonte
    dos casos em que a publicada é um endereço e a do gabarito é uma citação; qualquer outra mudança no índice ou em
    outro arquivo de demo/ recusa a montagem, antes da troca."""
    indice = {"ordem": "alfabetica", "empresas": [
        {"cd_cvm": "21", "casos": [{"caso_id": "a", "fonte": "https://x/a"}, {"caso_id": "b", "fonte": "https://x/b"}]},
        {"cd_cvm": "22", "casos": [{"caso_id": "c", "fonte": None}, {"caso_id": "d", "fonte": "https://x/d"}]},
    ]}  # fmt: skip
    citacao = "PAS CVM 19957.000000/2000-00, julgado em 01/01/2020"
    fontes = {"a": citacao, "b": "https://x/b", "c": "PAS CVM 2, julgado em 02/02/2020", "d": "https://x/outro"}
    monkeypatch.setattr(gh_pages, "fontes_do_gabarito", lambda: fontes)
    site, destino = _site(tmp_path), tmp_path / "gh-pages"
    (site / "demo" / "indice.json").write_bytes(gh_pages._json_da_demo(indice))
    _mapa(site)
    destino.mkdir()
    (destino / ".git").write_text("gitdir: x", encoding="utf-8")
    shutil.copytree(site / "demo", destino / "demo")
    (destino / "manifesto.json").write_text(json.dumps({"origem": {"commit": "a" * 40}}), encoding="utf-8")
    origem = {"repositorio": "robertochiocca/chiocca", "branch": "b", "commit": "c" * 40}
    with pytest.raises(SystemExit, match="só vale com"):
        gh_pages.montar(site, destino, origem, "d", VARREDURA, fontes_citadas=True)
    with pytest.raises(SystemExit, match="só vale com"):
        gh_pages.montar(site, destino, origem, "d", VARREDURA, publicada="d" * 40, pdfs_regerados=True,
                        fontes_citadas=True)  # fmt: skip
    with pytest.raises(SystemExit, match="só as fontes citadas"):  # o índice sem a troca
        gh_pages.montar(site, destino, origem, "d", VARREDURA, publicada="d" * 40, fontes_citadas=True)
    # só "a" troca: "b" e "d" continuam endereço no gabarito, e "c" não tinha endereço publicado
    assert gh_pages.citar_fontes(site / "demo")["casos"] == ["a"]
    assert gh_pages.citar_fontes(site / "demo")["casos"] == []  # a segunda vez não troca nada
    trocado = (site / "demo" / "indice.json").read_bytes()
    _mapa(site)
    with pytest.raises(SystemExit, match="não é a publicada"):  # sem a rota, o índice diferente recusa
        gh_pages.montar(site, destino, origem, "d", VARREDURA, publicada="d" * 40)
    outro = json.loads(trocado)
    outro["ordem"] = "outra"  # outra mudança no índice recusa
    (site / "demo" / "indice.json").write_bytes(gh_pages._json_da_demo(outro))
    _mapa(site)
    with pytest.raises(SystemExit, match="só as fontes citadas"):
        gh_pages.montar(site, destino, origem, "d", VARREDURA, publicada="d" * 40, fontes_citadas=True)
    (site / "demo" / "indice.json").write_bytes(trocado)
    _mapa(site)
    (site / "demo" / "investigacoes" / "pt.pdf").write_bytes(b"%PDF-1.4 outro")  # outro arquivo diferente recusa
    with pytest.raises(SystemExit, match="não é a publicada"):
        gh_pages.montar(site, destino, origem, "d", VARREDURA, publicada="d" * 40, fontes_citadas=True)
    assert (destino / "demo" / "indice.json").read_bytes() == gh_pages._json_da_demo(indice)  # nada foi trocado
    (site / "demo" / "investigacoes" / "pt.pdf").write_bytes(b"%PDF-1.4 teste")
    m = gh_pages.montar(site, destino, origem, "2026-12-23T00:00:00+00:00", VARREDURA, publicada="d" * 40,
                        fontes_citadas=True)  # fmt: skip
    assert m["comandos"] == gh_pages.COMANDOS_FONTES == gh_pages.comandos_da_rota(True, fontes_citadas=True)
    citadas = m["demonstracao_publicada"]["fontes_citadas"]
    assert citadas["casos"] == ["a"]
    assert citadas["indice_sha256_antes"] == hashlib.sha256(gh_pages._json_da_demo(indice)).hexdigest()
    assert citadas["indice_sha256_depois"] == hashlib.sha256(trocado).hexdigest()
    assert m["demonstracao_publicada"]["arquivos_identicos"] == 2  # o manifesto da demo e o PDF
    publicado = json.loads((destino / "demo" / "indice.json").read_text(encoding="utf-8"))
    assert [c["fonte"] for e in publicado["empresas"] for c in e["casos"]] == [citacao, "https://x/b", None,
                                                                               "https://x/d"]  # fmt: skip


def test_a_citacao_antiga_publicada_troca_e_a_fora_do_formato_recusa(monkeypatch: pytest.MonkeyPatch) -> None:
    """A citação só com o processo e a data (decisão de Roberto de 23/12/2026): uma citação publicada que não
    é a do gabarito (a antiga, com a nota interna) troca pela do gabarito; a igual não troca; um caso sem fonte
    publicada não ganha fonte; e uma citação do gabarito fora do formato `CITACAO` recusa, antes de qualquer troca."""
    antiga = "PAS CVM 1 (voto, julgado em 01/01/2020; nota interna)"
    nova = "PAS CVM 1, julgado em 01/01/2020"
    casos = [{"caso_id": "a", "fonte": antiga}, {"caso_id": "b", "fonte": nova}, {"caso_id": "c", "fonte": None}]
    indice: dict[str, Any] = {"empresas": [{"cd_cvm": "21", "casos": casos}]}
    fontes: dict[str, str | None] = {"a": nova, "b": nova, "c": nova}
    novo, trocados = gh_pages.com_fontes_citadas(indice, fontes)
    assert trocados == ["a"]
    assert [c["fonte"] for c in novo["empresas"][0]["casos"]] == [nova, nova, None]
    assert indice["empresas"][0]["casos"][0]["fonte"] == antiga  # o índice de entrada não muda
    with pytest.raises(SystemExit, match="não está no formato"):
        gh_pages.com_fontes_citadas(indice, {"b": antiga})


def test_total_corrigido_so_troca_o_total_do_manifesto_da_demo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Com --total-corrigido (decisão de Roberto de 23/12/2026), o `demo/manifesto.json` só pode mudar no total
    de bytes, que tem de ser a soma dos outros arquivos de `demo/` do site novo, como o gerador conta; junto com as
    fontes citadas, o total conta o índice novo. Qualquer outra mudança no manifesto recusa, antes da troca."""
    indice = {"ordem": "alfabetica", "empresas": [{"cd_cvm": "21", "casos": [{"caso_id": "a", "fonte": "https://x/a"}]},
                                                  {"cd_cvm": "22", "casos": []}]}  # fmt: skip
    monkeypatch.setattr(gh_pages, "fontes_do_gabarito", lambda: {"a": "PAS CVM 1, julgado em 01/01/2020"})
    site, destino = _site(tmp_path), tmp_path / "gh-pages"
    (site / "demo" / "indice.json").write_bytes(gh_pages._json_da_demo(indice))
    manifesto_demo = {**DEMO, "bytes": 1}  # o total publicado, desatualizado
    (site / "demo" / "manifesto.json").write_bytes(gh_pages._json_da_demo(manifesto_demo))
    _mapa(site)
    destino.mkdir()
    (destino / ".git").write_text("gitdir: x", encoding="utf-8")
    shutil.copytree(site / "demo", destino / "demo")
    (destino / "manifesto.json").write_text(json.dumps({"origem": {"commit": "a" * 40}}), encoding="utf-8")
    origem = {"repositorio": "robertochiocca/chiocca", "branch": "b", "commit": "c" * 40}
    with pytest.raises(SystemExit, match="só vale com"):
        gh_pages.montar(site, destino, origem, "d", VARREDURA, total_corrigido=True)
    with pytest.raises(SystemExit, match="só vale com"):
        gh_pages.montar(site, destino, origem, "d", VARREDURA, publicada="d" * 40, pdfs_regerados=True,
                        total_corrigido=True)  # fmt: skip
    with pytest.raises(SystemExit, match="só o total de bytes"):  # o manifesto sem a correção
        gh_pages.montar(site, destino, origem, "d", VARREDURA, publicada="d" * 40, total_corrigido=True)
    gh_pages.citar_fontes(site / "demo")
    certo = sum(p.stat().st_size for p in (site / "demo").rglob("*") if p.is_file() and p.name != "manifesto.json")
    assert gh_pages.corrigir_total(site / "demo") == {"bytes_antes": 1, "bytes_depois": certo}
    corrigido = (site / "demo" / "manifesto.json").read_bytes()
    assert json.loads(corrigido) == {**DEMO, "bytes": certo}
    _mapa(site)
    with pytest.raises(SystemExit, match="não é a publicada"):  # sem a rota, o manifesto diferente recusa
        gh_pages.montar(site, destino, origem, "d", VARREDURA, publicada="d" * 40, fontes_citadas=True)
    outro = {**json.loads(corrigido), "segundos": 2.0}  # outra mudança no manifesto recusa
    (site / "demo" / "manifesto.json").write_bytes(gh_pages._json_da_demo(outro))
    with pytest.raises(SystemExit, match="só o total de bytes"):
        gh_pages.montar(site, destino, origem, "d", VARREDURA, publicada="d" * 40, fontes_citadas=True,
                        total_corrigido=True)  # fmt: skip
    assert (destino / "demo" / "manifesto.json").read_bytes() == gh_pages._json_da_demo(manifesto_demo)  # nada trocado
    (site / "demo" / "manifesto.json").write_bytes(corrigido)
    m = gh_pages.montar(site, destino, origem, "2026-12-23T00:00:00+00:00", VARREDURA, publicada="d" * 40,
                        fontes_citadas=True, total_corrigido=True)  # fmt: skip
    pub = m["demonstracao_publicada"]
    assert pub["total_corrigido"] == {"bytes_antes": 1, "bytes_depois": certo}
    assert pub["fontes_citadas"]["casos"] == ["a"]
    assert pub["arquivos_identicos"] == 1  # só o PDF
    assert m["comandos"] == gh_pages.comandos_da_rota(True, fontes_citadas=True, total_corrigido=True)
    assert m["comandos"][1:3] == [gh_pages.CITAR_FONTES, gh_pages.CORRIGIR_TOTAL]
    assert m["comandos"][-1].endswith("--demonstracao-publicada --fontes-citadas --total-corrigido")
    assert (destino / "demo" / "manifesto.json").read_bytes() == corrigido
    assert gh_pages.comandos_da_rota(False) == gh_pages.COMANDOS
    assert gh_pages.comandos_da_rota(True) == gh_pages.COMANDOS_PUBLICADA
    assert gh_pages.comandos_da_rota(True, pdfs_regerados=True) == gh_pages.COMANDOS_PDFS


def test_estado_novo_so_acrescenta_o_arquivo_da_rota_e_a_contagem(tmp_path: Path) -> None:
    """Com --estado-novo (decisões de Roberto de 24/12/2026), o único arquivo novo de `demo/` é o
    `estado-do-chiocca.json`, igual ao da rota, e o `demo/manifesto.json` é o publicado com ele contado (um arquivo a
    mais e o total de bytes); qualquer outra mudança recusa, antes da troca."""
    site, destino = _site(tmp_path), tmp_path / "gh-pages"
    (site / "demo" / "manifesto.json").write_bytes(gh_pages._json_da_demo(DEMO))
    destino.mkdir()
    (destino / ".git").write_text("gitdir: x", encoding="utf-8")
    shutil.copytree(site / "demo", destino / "demo")
    (destino / "manifesto.json").write_text(json.dumps({"origem": {"commit": "a" * 40}}), encoding="utf-8")
    origem = {"repositorio": "robertochiocca/chiocca", "branch": "b", "commit": "c" * 40}
    with pytest.raises(SystemExit, match="--estado-novo só vale com"):
        gh_pages.montar(site, destino, origem, "d", VARREDURA, estado_novo=True)
    pub = "d" * 40
    with pytest.raises(SystemExit, match="--estado-novo só vale com"):
        gh_pages.montar(site, destino, origem, "d", VARREDURA, publicada=pub, total_corrigido=True, estado_novo=True)
    with pytest.raises(SystemExit, match="--estado-novo só vale com"):
        gh_pages.montar(site, destino, origem, "d", VARREDURA, publicada=pub, fontes_citadas=True, estado_novo=True)
    r = gh_pages.acrescentar_estado(site / "demo")
    novo = site / "demo" / "estado-do-chiocca.json"
    total = sum(p.stat().st_size for p in (site / "demo").rglob("*") if p.is_file() and p.name != "manifesto.json")
    assert r == {"arquivo": "demo/estado-do-chiocca.json", "sha256": hashlib.sha256(novo.read_bytes()).hexdigest(),
                 "arquivos_antes": 9, "arquivos_depois": 10, "bytes_antes": 100, "bytes_depois": total}  # fmt: skip
    assert novo.read_bytes() == gh_pages.conteudo_do_estado()
    assert json.loads(novo.read_text(encoding="utf-8"))["regras"][3]["selo"] == "exploratorio"
    contado = (site / "demo" / "manifesto.json").read_bytes()
    assert json.loads(contado) == {**DEMO, "arquivos": 10, "bytes": total}
    with pytest.raises(SystemExit, match="já existe"):
        gh_pages.acrescentar_estado(site / "demo")
    with pytest.raises(SystemExit, match="não é a publicada"):  # sem --estado-novo, o arquivo novo recusa
        gh_pages.montar(site, destino, origem, "d", VARREDURA, publicada="d" * 40)
    bom = novo.read_bytes()
    novo.write_bytes(b"{}\n")
    with pytest.raises(SystemExit, match="não é o que a rota"):
        gh_pages.montar(site, destino, origem, "d", VARREDURA, publicada="d" * 40, estado_novo=True)
    novo.write_bytes(bom)
    (site / "demo" / "manifesto.json").write_bytes(gh_pages._json_da_demo({**json.loads(contado), "segundos": 2.0}))
    with pytest.raises(SystemExit, match="só o estado-do-chiocca.json contado"):
        gh_pages.montar(site, destino, origem, "d", VARREDURA, publicada="d" * 40, estado_novo=True)
    (site / "demo" / "manifesto.json").write_bytes(contado)
    (site / "demo" / "outro.json").write_text("{}", encoding="utf-8")
    with pytest.raises(SystemExit, match="não é a publicada"):  # outro arquivo novo recusa
        gh_pages.montar(site, destino, origem, "d", VARREDURA, publicada="d" * 40, estado_novo=True)
    (site / "demo" / "outro.json").unlink()
    (site / "demo" / "investigacoes" / "pt.pdf").write_bytes(b"%PDF-1.4 outro")
    with pytest.raises(SystemExit, match="não é a publicada"):  # um arquivo publicado mudado recusa
        gh_pages.montar(site, destino, origem, "d", VARREDURA, publicada="d" * 40, estado_novo=True)
    (site / "demo" / "investigacoes" / "pt.pdf").write_bytes(b"%PDF-1.4 teste")
    assert not (destino / "demo" / "estado-do-chiocca.json").exists()  # nada trocado até aqui
    m = gh_pages.montar(site, destino, origem, "2026-12-24T00:00:00+00:00", VARREDURA, publicada="d" * 40,
                        estado_novo=True)  # fmt: skip
    resumo = m["demonstracao_publicada"]
    assert resumo["estado_novo"] == r
    assert resumo["arquivos_identicos"] == 2  # o índice e o PDF; o manifesto da demonstração mudou
    assert m["comandos"] == gh_pages.comandos_da_rota(True, estado_novo=True)
    assert m["comandos"][1] == gh_pages.ACRESCENTAR_ESTADO
    assert m["comandos"][-1].endswith("--demonstracao-publicada --estado-novo")
    assert (destino / "demo" / "estado-do-chiocca.json").read_bytes() == bom
    assert (destino / "demo" / "manifesto.json").read_bytes() == contado


def test_paginas_trocadas_so_mudam_os_arquivos_das_paginas_e_a_contagem(tmp_path: Path) -> None:
    """Com --paginas-trocadas (a autópsia como página do site e as frases novas do estado, 26/12/2026), os arquivos das
    páginas (`gh_pages.PAGINAS`) passam a ser o que as rotas devolvem agora, novos ou trocados, e o manifesto da
    demonstração muda só na contagem de arquivos e no total de bytes; qualquer outra mudança recusa, antes da troca."""
    site, destino = _site(tmp_path), tmp_path / "gh-pages"
    (site / "demo" / "manifesto.json").write_bytes(gh_pages._json_da_demo(DEMO))
    velho = site / "demo" / "estado-do-chiocca.json"
    velho.write_text('{"de": "antes"}', encoding="utf-8")
    antigo = hashlib.sha256(velho.read_bytes()).hexdigest()
    destino.mkdir()
    (destino / ".git").write_text("gitdir: x", encoding="utf-8")
    shutil.copytree(site / "demo", destino / "demo")
    shutil.copytree(site / "mapa", destino / "mapa")
    (destino / "manifesto.json").write_text(json.dumps({"origem": {"commit": "a" * 40}}), encoding="utf-8")
    origem, pub = {"repositorio": "robertochiocca/chiocca", "branch": "b", "commit": "c" * 40}, "d" * 40
    with pytest.raises(SystemExit, match="--paginas-trocadas só vale com"):
        gh_pages.montar(site, destino, origem, "d", VARREDURA, paginas_trocadas=True)
    with pytest.raises(SystemExit, match="--paginas-trocadas só vale com"):
        gh_pages.montar(
            site, destino, origem, "d", VARREDURA, publicada=pub, estado_trocado=True, paginas_trocadas=True
        )
    with pytest.raises(SystemExit, match="nenhum arquivo das páginas mudou"):
        gh_pages.montar(site, destino, origem, "d", VARREDURA, publicada=pub, paginas_trocadas=True)
    r = gh_pages.trocar_paginas(site / "demo")

    def sha(p: Path) -> str:
        return hashlib.sha256(p.read_bytes()).hexdigest()

    assert sorted(gh_pages.PAGINAS) == ["autopsia-da-americanas.json", "estado-do-chiocca.json"]
    nova = site / "demo" / "autopsia-da-americanas.json"
    for p, conteudo in ((velho, gh_pages.conteudo_do_estado()), (nova, gh_pages.conteudo_da_autopsia())):
        assert p.read_bytes() == conteudo and len(conteudo) > 1000
    total = sum(p.stat().st_size for p in (site / "demo").rglob("*") if p.is_file() and p.name != "manifesto.json")
    assert r == {
        "paginas": {
            "demo/autopsia-da-americanas.json": {"antes": None, "depois": sha(nova)},
            "demo/estado-do-chiocca.json": {"antes": antigo, "depois": sha(velho)},
        },
        "arquivos_antes": 9, "arquivos_depois": 10, "bytes_antes": 100, "bytes_depois": total,
    }  # fmt: skip
    contado = (site / "demo" / "manifesto.json").read_bytes()
    assert json.loads(contado) == {**DEMO, "arquivos": 10, "bytes": total}
    with pytest.raises(SystemExit, match="já são os das rotas"):
        gh_pages.trocar_paginas(site / "demo")
    with pytest.raises(SystemExit, match="não é a publicada"):  # sem a opção, os arquivos trocados recusam
        gh_pages.montar(site, destino, origem, "d", VARREDURA, publicada=pub)
    bom = nova.read_bytes()
    nova.write_bytes(b"{}\n")
    with pytest.raises(SystemExit, match="não é o que a rota devolve"):
        gh_pages.montar(site, destino, origem, "d", VARREDURA, publicada=pub, paginas_trocadas=True)
    nova.write_bytes(bom)
    (site / "demo" / "manifesto.json").write_bytes(gh_pages._json_da_demo({**json.loads(contado), "segundos": 2.0}))
    with pytest.raises(SystemExit, match="só a contagem"):
        gh_pages.montar(site, destino, origem, "d", VARREDURA, publicada=pub, paginas_trocadas=True)
    (site / "demo" / "manifesto.json").write_bytes(contado)
    (site / "demo" / "investigacoes" / "pt.pdf").write_bytes(b"%PDF-1.4 outro")
    with pytest.raises(SystemExit, match="não é a publicada"):  # outro arquivo mudado recusa
        gh_pages.montar(site, destino, origem, "d", VARREDURA, publicada=pub, paginas_trocadas=True)
    (site / "demo" / "investigacoes" / "pt.pdf").write_bytes(b"%PDF-1.4 teste")
    (site / "demo" / "outro.json").write_text("{}", encoding="utf-8")
    with pytest.raises(SystemExit, match="só a contagem"):  # um arquivo novo que não é de página recusa
        gh_pages.montar(site, destino, origem, "d", VARREDURA, publicada=pub, paginas_trocadas=True)
    (site / "demo" / "outro.json").unlink()
    mapa_publicado = destino / "mapa" / "manifesto.json"
    igual = mapa_publicado.read_bytes()
    mapa_publicado.write_bytes(igual + b"\n")
    with pytest.raises(SystemExit, match="o mapa do dinheiro não é o publicado"):
        gh_pages.montar(site, destino, origem, "d", VARREDURA, publicada=pub, paginas_trocadas=True)
    mapa_publicado.write_bytes(igual)
    m = gh_pages.montar(site, destino, origem, "2026-12-26T00:00:00+00:00", VARREDURA, publicada=pub,
                        paginas_trocadas=True)  # fmt: skip
    resumo = m["demonstracao_publicada"]
    assert resumo["paginas_trocadas"] == r
    assert resumo["arquivos_identicos"] == 2  # o índice e o PDF
    assert m["comandos"] == gh_pages.comandos_da_rota(True, paginas_trocadas=True)
    assert m["comandos"][:2] == ["cp -a DESTINO/demo DESTINO/mapa web/public/", gh_pages.TROCAR_PAGINAS]
    assert not any("mapa_do_dinheiro" in c for c in m["comandos"])
    assert m["comandos"][-1].endswith("--demonstracao-publicada --paginas-trocadas")
    assert (destino / "demo" / "autopsia-da-americanas.json").read_bytes() == bom
    assert (destino / "demo" / "manifesto.json").read_bytes() == contado


def test_estado_trocado_so_troca_o_arquivo_da_rota_e_o_total(tmp_path: Path) -> None:
    """Com --estado-trocado (os números novos da página, 25/12/2026), o `estado-do-chiocca.json` já publicado passa a
    ser o que a rota devolve agora e o `demo/manifesto.json` muda só no total de bytes; qualquer outra mudança recusa,
    antes da troca."""
    site, destino = _site(tmp_path), tmp_path / "gh-pages"
    (site / "demo" / "manifesto.json").write_bytes(gh_pages._json_da_demo(DEMO))
    with pytest.raises(SystemExit, match="ainda não tem o estado"):
        gh_pages.trocar_estado(site / "demo")
    publicado = site / "demo" / "estado-do-chiocca.json"
    publicado.write_text('{"de": "antes"}', encoding="utf-8")
    antigo = hashlib.sha256(publicado.read_bytes()).hexdigest()
    destino.mkdir()
    (destino / ".git").write_text("gitdir: x", encoding="utf-8")
    shutil.copytree(site / "demo", destino / "demo")
    shutil.copytree(site / "mapa", destino / "mapa")
    (destino / "manifesto.json").write_text(json.dumps({"origem": {"commit": "a" * 40}}), encoding="utf-8")
    origem, pub = {"repositorio": "robertochiocca/chiocca", "branch": "b", "commit": "c" * 40}, "d" * 40
    with pytest.raises(SystemExit, match="--estado-trocado só vale com"):
        gh_pages.montar(site, destino, origem, "d", VARREDURA, estado_trocado=True)
    with pytest.raises(SystemExit, match="--estado-trocado só vale com"):
        gh_pages.montar(site, destino, origem, "d", VARREDURA, publicada=pub, estado_novo=True, estado_trocado=True)
    with pytest.raises(SystemExit, match="não mudou"):  # sem a troca, a opção não vale
        gh_pages.montar(site, destino, origem, "d", VARREDURA, publicada=pub, estado_trocado=True)
    r = gh_pages.trocar_estado(site / "demo")
    total = sum(p.stat().st_size for p in (site / "demo").rglob("*") if p.is_file() and p.name != "manifesto.json")
    assert publicado.read_bytes() == gh_pages.conteudo_do_estado()
    assert r == {"arquivo": "demo/estado-do-chiocca.json", "sha256_antes": antigo,
                 "sha256_depois": hashlib.sha256(publicado.read_bytes()).hexdigest(),
                 "bytes_antes": 100, "bytes_depois": total}  # fmt: skip
    contado = (site / "demo" / "manifesto.json").read_bytes()
    assert json.loads(contado) == {**DEMO, "bytes": total}
    with pytest.raises(SystemExit, match="já é o da rota"):
        gh_pages.trocar_estado(site / "demo")
    with pytest.raises(SystemExit, match="não é a publicada"):  # sem a opção, o arquivo trocado recusa
        gh_pages.montar(site, destino, origem, "d", VARREDURA, publicada=pub)
    bom = publicado.read_bytes()
    publicado.write_bytes(b"{}\n")
    with pytest.raises(SystemExit, match="não é o que a rota"):
        gh_pages.montar(site, destino, origem, "d", VARREDURA, publicada=pub, estado_trocado=True)
    publicado.write_bytes(bom)
    (site / "demo" / "manifesto.json").write_bytes(gh_pages._json_da_demo({**json.loads(contado), "segundos": 2.0}))
    with pytest.raises(SystemExit, match="só o total de bytes"):
        gh_pages.montar(site, destino, origem, "d", VARREDURA, publicada=pub, estado_trocado=True)
    (site / "demo" / "manifesto.json").write_bytes(contado)
    (site / "demo" / "investigacoes" / "pt.pdf").write_bytes(b"%PDF-1.4 outro")
    with pytest.raises(SystemExit, match="não é a publicada"):  # outro arquivo mudado recusa
        gh_pages.montar(site, destino, origem, "d", VARREDURA, publicada=pub, estado_trocado=True)
    (site / "demo" / "investigacoes" / "pt.pdf").write_bytes(b"%PDF-1.4 teste")
    mapa_publicado = destino / "mapa" / "manifesto.json"
    igual = mapa_publicado.read_bytes()
    mapa_publicado.write_bytes(igual + b"\n")
    with pytest.raises(SystemExit, match="o mapa do dinheiro não é o publicado"):
        gh_pages.montar(site, destino, origem, "d", VARREDURA, publicada=pub, estado_trocado=True)
    mapa_publicado.write_bytes(igual)
    m = gh_pages.montar(site, destino, origem, "2026-12-25T00:00:00+00:00", VARREDURA, publicada=pub,
                        estado_trocado=True)  # fmt: skip
    resumo = m["demonstracao_publicada"]
    assert resumo["estado_trocado"] == r
    assert resumo["arquivos_identicos"] == 2  # o índice e o PDF
    assert m["comandos"] == gh_pages.comandos_da_rota(True, estado_trocado=True)
    assert m["comandos"][:2] == ["cp -a DESTINO/demo DESTINO/mapa web/public/", gh_pages.TROCAR_ESTADO]
    assert not any("mapa_do_dinheiro" in c for c in m["comandos"])
    assert m["comandos"][-1].endswith("--demonstracao-publicada --estado-trocado")
    assert (destino / "demo" / "estado-do-chiocca.json").read_bytes() == bom
    assert (destino / "demo" / "manifesto.json").read_bytes() == contado


def test_endereco_e_as_fontes_citadas_do_gabarito() -> None:
    """O mesmo teste de endereço de `web/lib/fonte.mjs`; no gabarito, só a fonte principal de `fibam` e de
    `jb_duarte` é uma citação (BR-19), o processo pelo número e pela data."""
    assert gh_pages.eh_endereco("https://conteudo.cvm.gov.br/x.pdf") and gh_pages.eh_endereco("http://a.b/c?d=1")
    for x in ("PAS CVM 1 (voto)", "", " https://x", "https://a b", None, 3):
        assert not gh_pages.eh_endereco(x)
    fontes = gh_pages.fontes_do_gabarito()
    citadas = {c: f for c, f in fontes.items() if f is not None and not gh_pages.eh_endereco(f)}
    assert sorted(citadas) == ["fibam", "jb_duarte"]  # o processo pelo número e pela data
    # só o processo e a data, sem a nota interna (decisão de Roberto de 23/12/2026)
    assert all(gh_pages.CITACAO.fullmatch(f) for f in citadas.values())
    assert not any("endereço" in f or "voto" in f or ";" in f for f in citadas.values())
    web = (gh_pages.base.RAIZ / "web" / "lib" / "fonte.mjs").read_text(encoding="utf-8")
    assert "/^" + gh_pages.ENDERECO.pattern.replace("/", "\\/") + "$/.test(fonte)" in web  # a mesma regra no site
    assert "/^" + gh_pages.CITACAO.pattern.replace("/", "\\/") + "$/.exec(fonte)" in web


JOBS = ("auditoria-python", "demo", "python (3.12)", "python (3.13)", "web")


def _ci(**trocas: tuple[str, str]) -> list[dict[str, str]]:
    """Os cinco jobs do CI verdes, com os trocados (o nome com `_` no lugar do que não cabe num argumento)."""
    jobs = {n: ("completed", "success") for n in JOBS} | {n.replace("py_", "python ("): t for n, t in trocas.items()}
    return [{"nome": n, "status": s, "conclusao": c} for n, (s, c) in jobs.items()]


def test_os_jobs_da_trava_sao_os_do_arquivo_do_ci() -> None:
    texto = (RAIZ / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    versoes = re.findall(r'"([\d.]+)"', re.findall(r"^        python: \[(.*?)\]", texto, re.M)[0])
    jobs = re.findall(r"^  ([\w-]+):\n    runs-on:", texto, re.M)
    nomes = [n for j in jobs for n in ([f"python ({v})" for v in versoes] if j == "python" else [j])]
    assert sorted(nomes) == sorted(gh_pages.JOBS_DO_CI) == list(JOBS)


def test_o_site_oficial_so_sai_de_um_commit_com_o_ci_todo_verde() -> None:
    """Item 1b da resposta de Roberto de 25/12/2026: em 25/12/2026, o site saiu de um commit antes do fim do CI dele."""
    certo = dict.fromkeys(JOBS, "success")
    assert gh_pages.conferir_ci("c" * 40, lambda sha: _ci()) == certo
    # um job de outro workflow (o manual, por exemplo) não é do CI; o CI que rodou duas vezes tem de passar nas duas
    outro = {"nome": "reproducao", "status": "completed", "conclusao": "failure"}
    assert gh_pages.conferir_ci("c" * 40, lambda sha: [*_ci(), *_ci(), outro]) == certo
    casos = {
        "web: ainda não terminou": _ci(web=("in_progress", "")),
        "demo: failure": _ci(demo=("completed", "failure")),
        "auditoria-python: cancelled": [*_ci(), *_ci(**{"auditoria-python": ("completed", "cancelled")})],
        "python (3.12): não rodou": [j for j in _ci() if j["nome"] != "python (3.12)"],
    }
    for motivo, jobs in casos.items():
        with pytest.raises(SystemExit, match="ccccccc não está todo verde") as erro:
            gh_pages.conferir_ci("c" * 40, lambda sha, jobs=jobs: jobs)  # type: ignore[misc]
        assert str(erro.value).endswith(f": {motivo}")
    with pytest.raises(SystemExit, match="não rodou.*não rodou"):
        gh_pages.conferir_ci("c" * 40, lambda sha: [])


def test_a_montagem_confere_o_ci_antes_de_tocar_no_site(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    destino, varredura = tmp_path / "gh-pages", tmp_path / "varredura.json"
    destino.mkdir()
    (destino / ".git").write_text("gitdir: x", encoding="utf-8")
    (destino / "velho.html").write_text("fica", encoding="utf-8")
    varredura.write_text(json.dumps(VARREDURA), encoding="utf-8")
    pedidos: list[str] = []
    jobs = _ci(web=("completed", "failure"))
    respostas = {"status": "", "rev-parse": "d" * 40}
    monkeypatch.setattr(gh_pages, "_git", lambda *a: "ramo" if "--abbrev-ref" in a else respostas[a[0]])
    monkeypatch.setattr(gh_pages, "SITE", _site(tmp_path))

    def le(sha: str) -> list[dict[str, str]]:
        pedidos.append(sha)
        return jobs

    monkeypatch.setattr(gh_pages, "le_o_ci", le)
    with pytest.raises(SystemExit, match="ddddddd não está todo verde"):
        gh_pages.main([str(destino), "--varredura", str(varredura)])
    assert pedidos == ["d" * 40] and (destino / "velho.html").exists() and not (destino / "manifesto.json").exists()
    jobs = _ci()
    gh_pages.main([str(destino), "--varredura", str(varredura)])
    manifesto = json.loads((destino / "manifesto.json").read_text(encoding="utf-8"))
    assert manifesto["ci"] == dict.fromkeys(JOBS, "success") and not (destino / "velho.html").exists()
