"""Proteção do resultado do estudo dos EUA (achado EUA-10): a recusa pelo carimbo e o registro de SHA-256."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from chiocca.base import RAIZ
from chiocca.eua import estudo, protecao


def test_o_resultado_carimbado_esta_intacto() -> None:
    """Falha, nunca pula, se o carimbo existe e o JSON do resultado sumiu ou mudou (um segundo cálculo)."""
    assert protecao.CARIMBO.exists(), "o carimbo do resultado dos EUA tem de estar no repositório"
    assert protecao.carimbados() == {"docs/eua_resultado.json": hashlib.sha256(
        (RAIZ / "docs" / "eua_resultado.json").read_bytes()).hexdigest()}  # fmt: skip
    assert protecao.problemas_do_resultado() == []


def _repositorio(tmp_path: Path, conteudo: bytes | None) -> Path:
    (tmp_path / "docs" / "carimbos").mkdir(parents=True)
    sha = hashlib.sha256(b"resultado").hexdigest()
    (tmp_path / "docs" / "carimbos" / "eua-resultado.txt").write_text(
        f"# carimbo\n{'a' * 40}  resultado do cálculo único\n# SHA-256 do JSON\n{sha}  docs/eua_resultado.json\n",
        encoding="utf-8")  # fmt: skip
    if conteudo is not None:
        (tmp_path / "docs" / "eua_resultado.json").write_bytes(conteudo)
    return tmp_path


def test_recusa_pelo_carimbo(tmp_path: Path) -> None:
    assert protecao.problemas_do_resultado(_repositorio(tmp_path / "a", b"resultado")) == []
    sumiu = protecao.problemas_do_resultado(_repositorio(tmp_path / "b", None))
    assert len(sumiu) == 1 and "não roda de novo" in sumiu[0]
    trocado = protecao.problemas_do_resultado(_repositorio(tmp_path / "c", b"segundo calculo"))
    assert len(trocado) == 1 and "SHA-256 carimbado" in trocado[0]
    (tmp_path / "d").mkdir()
    assert protecao.problemas_do_resultado(tmp_path / "d") == []  # antes do carimbo


def test_o_codigo_congelado_tambem_recusa_pelo_json() -> None:
    """A recusa do código congelado continua: com o JSON no lugar, o cálculo nem começa."""
    assert estudo.SAIDA.exists()
    with pytest.raises(SystemExit, match="o cálculo é único"):
        estudo.main(["--calculo-unico"])


def test_registro_de_protecao() -> None:
    """Falha, nunca pula: o registro existe, lista os arquivos pedidos e cada um tem o SHA-256 registrado."""
    assert protecao.REGISTRO.exists(), "o registro de proteção dos EUA tem de estar no repositório"
    d = json.loads(protecao.REGISTRO.read_text(encoding="utf-8"))
    assert tuple(d["arquivos"]) == protecao.ARQUIVOS
    assert protecao.problemas_do_registro() == []
    with pytest.raises(SystemExit, match="já existe"):
        protecao.registrar()


def test_registro_acusa_mudanca(tmp_path: Path) -> None:
    (tmp_path / "docs").mkdir()
    (tmp_path / "a.py").write_text("x = 1\n", encoding="utf-8")
    sha = hashlib.sha256(b"x = 1\n").hexdigest()
    registro = tmp_path / "docs" / "eua_protecao_registro.json"
    registro.write_text(json.dumps({"arquivos": {"a.py": sha, "b.json": sha}}), encoding="utf-8")
    assert protecao.problemas_do_registro(tmp_path) == ["b.json está no registro de proteção e não existe"]
    (tmp_path / "a.py").write_text("x = 2\n", encoding="utf-8")
    assert "a.py mudou depois do registro de proteção" in protecao.problemas_do_registro(tmp_path)


def test_fora_dos_registros() -> None:
    registro = json.loads((RAIZ / "docs" / "eua_codigo_congelado.json").read_text(encoding="utf-8"))
    assert "chiocca/eua/protecao.py" not in registro["codigo"]
