"""O registro de experimentos do laboratório (seção 3 da proposta) e a regra de um experimento por vez (acréscimo c da
aprovação de Roberto, 30/11/2026), com fichas sintéticas e com as fichas reais do repositório."""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any

import pytest

from chiocca.laboratorio import eua, registro
from tests.test_v2_docs import numeros

SHA = "a" * 64


def _b(pt: str, en: str) -> dict[str, str]:
    return {"pt": pt, "en": en}


def _ficha(**mudancas: Any) -> dict[str, Any]:
    f: dict[str, Any] = {
        "id": "EUA-03",
        "versao": 1,
        "sequencia": 1,
        "rotulo": dict(registro.ROTULO),
        "classificacao": dict(registro.CLASSIFICACAO),
        "titulo": _b("Conta ausente", "Missing account"),
        "objetivo": _b("Contar 2 coisas.", "Count 2 things."),
        "hipotese": _b("Parte está em outra tag.", "Part is in another tag."),
        "universo": _b("As não financeiras de 2011 a 2024.", "The non-financial companies from 2011 to 2024."),
        "usa_desfecho": False,
        "usa_aaer": False,
        "exercicios": {"de": 2011, "ate": 2024},
        "linhas_de_base": [],
        "metricas": [_b("Contagens por quintil (5 quintis).", "Counts by quintile (5 quintiles).")],
        "parametros": [],
        "semente": None,
        "reamostragens": None,
        "entradas": {"fsds": SHA},
        "decisoes": [{"tema": _b("Tags", "Tags"), "decisao": _b("A lista escrita antes.", "The list written before.")}],
        "limites": [_b("A tag não prova o conceito.", "The tag does not prove the concept.")],
        "ambiente": {"python": "3.13", "lock_sha256": SHA},
        "aprovacao": None,
    }
    f.update(mudancas)
    return f


def _grava(pasta: Path, f: dict[str, Any]) -> Path:
    pasta.mkdir(parents=True, exist_ok=True)
    caminho = pasta / f"{f['id']}-v{f['versao']}.json"
    caminho.write_text(json.dumps(f, ensure_ascii=False), encoding="utf-8")
    return caminho


def test_ficha_valida_e_os_campos_da_secao_3() -> None:
    assert registro.problemas_da_ficha(_ficha(), "EUA-03-v1.json") == []
    assert registro.ROTULO == {"pt": "exploratório, não registrado", "en": "exploratory, not registered"}
    assert "aprovacao" in registro.CAMPOS and "decisoes" in registro.CAMPOS and "entradas" in registro.CAMPOS


@pytest.mark.parametrize(
    "mudancas,trecho",
    [
        ({"rotulo": _b("registrado", "registered")}, "rótulo"),
        ({"classificacao": _b("confirmatório", "confirmatory")}, "classificação"),
        ({"exercicios": {"de": 2011, "ate": 2025}}, "fora da reserva"),
        ({"exercicios": {"de": 2010, "ate": 2024}}, "fora da reserva"),
        ({"objetivo": {"pt": "só PT"}}, "objetivo"),
        ({"entradas": {"fsds": "x"}}, "entradas"),
        ({"entradas": {"outra": SHA}}, "entradas"),
        ({"decisoes": []}, "decisoes"),
        ({"limites": []}, "limites"),
        ({"aprovacao": {"data": "01/12/2026", "mensagem": _b("ok", "ok")}}, "aprovacao"),
        ({"semente": "1"}, "semente"),
    ],
)
def test_ficha_com_problema(mudancas: dict[str, Any], trecho: str) -> None:
    assert any(trecho in p for p in registro.problemas_da_ficha(_ficha(**mudancas)))


def _emenda(**mudancas: Any) -> dict[str, Any]:
    return {"data": "2026-12-26", "mensagem": _b("Corrige.", "Fixes."), "entradas": {}, "so_texto": True} | mudancas


def test_emenda_de_texto_numa_ficha_dos_eua() -> None:
    """Item 1c da segunda mensagem de Roberto da noite de 26/12/2026: a ficha dos EUA também recebe emenda de texto. Ela
    só corrige uma frase, e o resto do documento fica igual."""
    aprovada = _ficha(aprovacao={"data": "2026-12-01", "mensagem": _b("Aprovada.", "Approved.")})
    com = aprovada | {"emendas": [_emenda(), _emenda(mensagem=_b("De novo.", "Again."))]}
    assert registro.problemas_da_ficha(com, "EUA-03-v1.json") == []
    quadros = {
        "pt": ("> **Emenda de texto de 26/12/2026, decidida por Roberto depois do resultado.** Corrige.",
               "> **Emenda 2, de texto, de 26/12/2026, decidida por Roberto depois do resultado.** De novo."),
        "en": ("> **Text amendment of 2026-12-26, decided by Roberto after the result.** Fixes.",
               "> **Amendment 2, of text, of 2026-12-26, decided by Roberto after the result.** Again."),
    }  # fmt: skip
    for lang, (um, dois) in quadros.items():
        antes, depois = registro.documento(aprovada, lang), registro.documento(com, lang)
        assert f"\n\n{um}\n\n{dois}\n\n" in depois, lang
        assert depois.replace(f"\n\n{um}\n\n{dois}", "") == antes, lang


@pytest.mark.parametrize(
    "mudancas,trecho",
    [
        ({"emendas": {}}, "emendas: uma lista"),
        ({"emendas": [_emenda(so_texto=False)]}, "emenda 1: só de texto"),
        ({"emendas": [_emenda(entradas={"fsds": SHA})]}, "emenda 1: só de texto"),
        ({"emendas": [_emenda(mensagem={"pt": "Só PT."})]}, "emenda 1: só de texto"),
        ({"emendas": [_emenda(), _emenda(data="26/12/2026")]}, "emenda 2: só de texto"),
        ({"emendas": [{"data": "2026-12-26", "mensagem": _b("x", "x"), "entradas": {}}]}, "emenda 1: só de texto"),
        ({"emendas": [_emenda()], "aprovacao": None}, "emendas só depois da aprovação"),
    ],
)
def test_emenda_dos_eua_com_problema(mudancas: dict[str, Any], trecho: str) -> None:
    aprovada = _ficha(aprovacao={"data": "2026-12-01", "mensagem": _b("Aprovada.", "Approved.")})
    [problema] = registro.problemas_da_ficha(aprovada | mudancas)
    assert problema.startswith(trecho)


def test_2009_e_2010_so_com_os_aaers() -> None:
    assert registro.problemas_da_ficha(_ficha(usa_aaer=True, exercicios={"de": 2009, "ate": 2024})) == []
    assert registro.problemas_da_ficha(_ficha(usa_aaer=True, exercicios={"de": 2008, "ate": 2024}))


def test_um_experimento_por_vez(tmp_path: Path) -> None:
    pasta, res, rel, rel_en = (tmp_path / x for x in ("exp", "res", "rel", "rel_en"))
    _grava(pasta, _ficha())
    assert registro.problemas_da_fila(pasta, res, rel, rel_en) == []
    _grava(pasta, _ficha(id="US-EXP-002", sequencia=2))
    problemas = registro.problemas_da_fila(pasta, res, rel, rel_en)
    assert len(problemas) == 1 and "a próxima ficha só depois" in problemas[0]  # a anterior sem aprovação e resultado
    aprovada = _ficha(aprovacao={"data": "2026-12-01", "mensagem": _b("Aprovada.", "Approved.")})
    _grava(pasta, aprovada)
    for pasta_do_arquivo in (res, rel, rel_en):
        pasta_do_arquivo.mkdir(exist_ok=True)
    (res / "EUA-03-v1.json").write_text("{}", encoding="utf-8")
    assert registro.problemas_da_fila(pasta, res, rel, rel_en)  # ainda sem o relatório curto
    (rel / "EUA-03-v1.md").write_text("x", encoding="utf-8")
    (rel_en / "EUA-03-v1.md").write_text("x", encoding="utf-8")
    assert registro.problemas_da_fila(pasta, res, rel, rel_en) == []
    _grava(pasta, _ficha(id="US-EXP-001", sequencia=4))
    assert any("sequências" in p for p in registro.problemas_da_fila(pasta, res, rel, rel_en))


def test_resultado_so_de_ficha_aprovada(tmp_path: Path) -> None:
    pasta, res = tmp_path / "exp", tmp_path / "res"
    _grava(pasta, _ficha())
    res.mkdir()
    (res / "EUA-03-v1.json").write_text("{}", encoding="utf-8")
    assert any("sem a aprovação" in p for p in registro.problemas_da_fila(pasta, res, tmp_path, tmp_path))


def test_pode_rodar_so_aprovada_commitada_limpa_e_com_os_sha(tmp_path: Path) -> None:
    pasta, res = tmp_path / "exp", tmp_path / "res"
    lock = tmp_path / "lock.txt"
    lock.write_text("pandas==2\n", encoding="utf-8")
    from chiocca.laboratorio import procedencia

    lock_sha = procedencia.sha256(lock)
    aprovacao = {"data": "2026-12-01", "mensagem": _b("Aprovada.", "Approved.")}

    def git_ok(args: list[str]) -> tuple[int, str]:
        return 0, ""

    def registrado(nome: str) -> str:
        return SHA

    _grava(pasta, _ficha(ambiente={"python": "3.13", "lock_sha256": lock_sha}))
    p = registro.pode_rodar("EUA-03", 1, pasta, res, git_ok, lock, registrado)
    assert p == ["a ficha não tem a aprovação de Roberto registrada"]
    _grava(pasta, _ficha(ambiente={"python": "3.13", "lock_sha256": lock_sha}, aprovacao=aprovacao))
    assert registro.pode_rodar("EUA-03", 1, pasta, res, git_ok, lock, registrado) == []
    assert registro.pode_rodar("EUA-03", 1, pasta, res, lambda a: (1, ""), lock, registrado)[0].startswith(
        "a ficha não está commitada"
    )
    assert any("mudança local" in x for x in registro.pode_rodar("EUA-03", 1, pasta, res, lambda a: (0, " M x"),
                                                                  lock, registrado))  # fmt: skip
    assert registro.pode_rodar("EUA-03", 1, pasta, res, git_ok, lock, lambda n: "b" * 64) == [
        "a entrada fsds não tem o SHA-256 da ficha"
    ]
    lock.write_text("pandas==3\n", encoding="utf-8")
    assert registro.pode_rodar("EUA-03", 1, pasta, res, git_ok, lock, registrado) == ["o lock não é o da ficha"]
    lock.write_text("pandas==2\n", encoding="utf-8")
    res.mkdir()
    (res / "EUA-03-v1.json").write_text("{}", encoding="utf-8")
    assert any("já existe" in x for x in registro.pode_rodar("EUA-03", 1, pasta, res, git_ok, lock, registrado))
    assert registro.pode_rodar("EUA-09", 1, pasta, res, git_ok, lock, registrado) == ["não há a ficha EUA-09-v1.json"]


def test_documento_gerado_em_pt_e_en_com_os_mesmos_numeros() -> None:
    f = _ficha()
    pt, en = registro.documento(f, "pt"), registro.documento(f, "en")
    assert "**exploratório, não registrado.**" in pt and "**exploratory, not registered.**" in en
    assert "Ainda sem a aprovação de Roberto" in pt and "Not yet approved by Roberto" in en
    assert numeros(pt, "pt") == numeros(en, "en")
    g = copy.deepcopy(f)
    g["aprovacao"] = {"data": "2026-12-01", "mensagem": _b("Aprovada sem mudança.", "Approved with no change.")}
    assert "Aprovada por Roberto em 01/12/2026" in registro.documento(g, "pt")
    assert "Approved by Roberto on 2026-12-01" in registro.documento(g, "en")
    assert numeros(registro.documento(g, "pt"), "pt") == numeros(registro.documento(g, "en"), "en")


def test_fichas_reais_validas_com_documentos_iguais_aos_gerados() -> None:
    assert registro.problemas_da_fila() == []
    for _, f in registro.fichas():
        for lang, caminho in registro.caminhos_dos_documentos(f).items():
            assert caminho.read_text(encoding="utf-8") == registro.documento(f, lang)
        pt, en = (registro.documento(f, lang) for lang in ("pt", "en"))
        assert numeros(pt, "pt") == numeros(en, "en")


def test_comando_recusa_experimento_sem_modulo(capsys: pytest.CaptureFixture[str]) -> None:
    assert eua.EXPERIMENTOS == {
        "EUA-03": "eua_03",
        "US-EXP-005": "us_exp_005",
        "US-EXP-008": "us_exp_008",
        "US-EXP-006": "us_exp_006",
        "US-EXP-007": "us_exp_007",  # depois da aprovação de Roberto de 07/12/2026
        "US-EXP-009": "us_exp_009",  # depois da aprovação de Roberto de 13/12/2026
        "US-EXP-010": "us_exp_010",  # depois da aprovação de Roberto de 14/12/2026
        "US-EXP-011": "us_exp_011",  # depois do desenho aprovado por Roberto em 26/12/2026
    }
    assert eua.VERSOES == {("US-EXP-006", 2): "us_exp_006_v2"}  # a avaliação do rastro, com módulo próprio
    assert eua.main(["US-EXP-099", "--rodar"]) == 1  # sem ficha nem módulo
    assert "não tem módulo" in capsys.readouterr().out
