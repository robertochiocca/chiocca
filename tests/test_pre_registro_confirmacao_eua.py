"""O rascunho do pré-registro da confirmação dos EUA (pedido de Roberto de 07/12/2026; nada congelado nem carimbado): os
números que saem de arquivos versionados, nas duas línguas, e os SHA-256 da tabela das definições (seção 4)."""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
from pathlib import Path
from typing import Any

import pytest

from chiocca.base import RAIZ

PT = RAIZ / "docs" / "pre-registro-confirmacao-eua-rascunho.md"
EN = RAIZ / "docs" / "en" / "us-confirmation-preregistration-draft.md"
RESULTADOS = RAIZ / "docs" / "laboratorio" / "resultados"
LINHA = re.compile(r"^\| [^|\n]+ \| `([^`]+)` \| `([0-9a-f]{7})` \| `([0-9a-f]{64})` \|$", re.M)


def _json(caminho: Path) -> Any:
    return json.loads(caminho.read_text(encoding="utf-8"))


def _num(x: float, casas: int, lingua: str) -> str:
    s = f"{x:,.{casas}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".") if lingua == "pt" else s


def _textos() -> dict[str, str]:
    return {"pt": PT.read_text(encoding="utf-8"), "en": EN.read_text(encoding="utf-8")}


def test_rascunho_marcado_nas_duas_linguas_e_sem_a_palavra_proibida() -> None:
    t = _textos()
    assert "**Rascunho, não registrado: nada aqui está congelado nem carimbado.**" in t["pt"]
    assert "**Draft, not registered: nothing here is frozen or stamped.**" in t["en"]
    for texto in t.values():
        assert not re.search(r"fraud", texto, re.I)
        assert "31/03/2027" in texto or "2027-03-31" in texto


def test_empresa_anos_planejadas_do_resultado_registrado() -> None:
    por_exercicio = _json(RAIZ / "docs" / "eua_resultado.json")["por_exercicio"]
    planejadas = sum(por_exercicio[str(a)]["avaliadas_v1"] for a in range(2020, 2025))
    for lingua, texto in _textos().items():
        assert f"**{_num(planejadas, 0, lingua)}**" in texto


def test_fatores_fronteiras_e_poder_dos_resultados_do_laboratorio() -> None:
    cal = _json(RESULTADOS / "PODER-CALIBRACAO-v1.json")
    seq = _json(RESULTADOS / "PODER-SEQUENCIAL-v1.json")
    r2a = [c for c in _json(RESULTADOS / "PODER-R2A-v1.json")["desenhos"]["celulas"] if len(c["exercicios"]) == 5]
    familia = {c["moldura"]: c["familias"]["c1_r2a"] for c in r2a}
    of = seq["fronteiras"]["obrien_fleming"]
    for lingua, texto in _textos().items():
        for v in cal["escala_da_calibracao"].values():
            assert f"**{_num(round(v, 2), 2, lingua)}**" in texto
            assert _num(v, 4, lingua) in texto
        assert _num(seq["fracao_de_informacao_planejada"], 3, lingua) in texto
        assert _num(of["c1"], 3, lingua) in texto and _num(of["c2"], 3, lingua) in texto
        calibrado = cal["com_efeito"]["calibrado"]
        assert _num(100 * calibrado["obrien_fleming"]["taxa"], 1, lingua) + "%" in texto
        assert _num(100 * calibrado["obrien_fleming_intermediaria"]["taxa"], 1, lingua) + "%" in texto
        assert _num(100 * cal["sem_efeito_calibrado"]["obrien_fleming"]["taxa"], 1, lingua) + "%" in texto
        for moldura in ("2011_2024", "2018_2024"):
            assert f"{100 * familia[moldura]['alguma']:.0f}%" in texto
            assert _num(100 * familia[moldura]["alguma_sem_efeito"], 1, lingua) + "%" in texto


def _registro_dos_eua() -> dict[str, str]:
    reg = _json(RAIZ / "docs" / "eua_codigo_congelado.json")
    out: dict[str, str] = {}
    for valor in reg.values():
        if isinstance(valor, dict):
            out.update({k: v for k, v in valor.items() if isinstance(v, str) and re.fullmatch(r"[0-9a-f]{64}", v)})
    return out


def test_sha256_da_tabela_das_definicoes() -> None:
    t = _textos()
    linhas = LINHA.findall(t["pt"])
    assert len(linhas) == 14
    assert LINHA.findall(t["en"]) == linhas
    registro = _registro_dos_eua()
    conferidas = 0
    for caminho, commit, sha in linhas:
        r = subprocess.run(["git", "show", f"{commit}:{caminho}"], cwd=RAIZ, capture_output=True)
        if r.returncode == 0:
            assert hashlib.sha256(r.stdout).hexdigest() == sha, caminho
            conferidas += 1
        elif caminho in registro:  # sem o histórico (o CI clona raso): pelo registro congelado do estudo dos EUA
            assert registro[caminho] == sha, caminho
            conferidas += 1
        elif caminho == "docs/eua_codigo_congelado.json":
            assert hashlib.sha256((RAIZ / caminho).read_bytes()).hexdigest() == sha
            conferidas += 1
    if conferidas < len(linhas):
        pytest.skip(f"{len(linhas) - conferidas} linhas sem o commit no clone (só o histórico completo as confere)")
