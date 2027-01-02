"""O lacre e o registro dos dois braços do Brasil (rascunho do pré-registro, seções 11 e 14): sem o registro e o
carimbo, os dois programas não abrem nada de 2024 em diante. Só com arquivos inventados."""

from __future__ import annotations

import hashlib
import json
from datetime import date
from pathlib import Path
from typing import Any

import pytest

from chiocca.dois_bracos import abertura, registro
from chiocca.laboratorio import saida
from chiocca.v2 import lacre

DEPOIS = date(2033, 1, 1)


@pytest.fixture
def registrado(monkeypatch: pytest.MonkeyPatch) -> None:
    """Como se o texto e os programas já estivessem registrados e carimbados."""
    monkeypatch.setattr(registro, "confere_o_congelamento", lambda: {"congelado_em": "2027-03-01"})


def test_nada_esta_registrado_ainda() -> None:
    assert not registro.REGISTRO.exists() and not registro.CARIMBO.exists()
    assert not any((registro.RAIZ / t).exists() for t in registro.TEXTOS)


def test_a_lista_so_abre_com_o_registro() -> None:
    assert abertura.garante_a_lista(2022, date(2026, 12, 29)) == 2022  # o ensaio: dentro do lacre
    for ano in abertura.EXERCICIOS:
        with pytest.raises(SystemExit, match="ainda não estão registrados"):
            abertura.garante_a_lista(ano, DEPOIS)


def test_a_lista_so_abre_os_exercicios_dela_e_depois_do_corte(registrado: None) -> None:
    assert list(abertura.EXERCICIOS) == [2026, 2027, 2028, 2029, 2030]
    for ano in (2024, 2025, 2031):  # 2024 e 2025 são do estudo 2 e ficam fora dos dois braços
        with pytest.raises(lacre.ExercicioLacrado):
            abertura.garante_a_lista(ano, DEPOIS)
    for ano in abertura.EXERCICIOS:
        assert abertura.garante_a_lista(ano, date(ano + 1, 5, 1)) == ano
        with pytest.raises(SystemExit, match="só depois do corte"):
            abertura.garante_a_lista(ano, date(ano + 1, 4, 30))


def test_a_leitura_so_abre_nas_duas_datas(registrado: None) -> None:
    assert list(abertura.garante_a_leitura("primeira", date(2030, 5, 1))) == [2026, 2027, 2028]
    assert list(abertura.garante_a_leitura("segunda", date(2032, 5, 1))) == [2026, 2027, 2028, 2029, 2030]
    for nome, dia in (("primeira", date(2030, 4, 30)), ("segunda", date(2032, 4, 30)), ("segunda", date(2031, 6, 1))):
        with pytest.raises(SystemExit, match="só depois de"):
            abertura.garante_a_leitura(nome, dia)
    with pytest.raises(SystemExit, match="são duas"):
        abertura.garante_a_leitura("terceira", DEPOIS)


def test_a_leitura_so_abre_com_o_registro() -> None:
    for nome in abertura.LEITURAS:
        with pytest.raises(SystemExit, match="ainda não estão registrados"):
            abertura.garante_a_leitura(nome, DEPOIS)


# ---- o registro, numa árvore inventada ----


def _arvore(raiz: Path) -> dict[str, Any]:
    arquivos = {t: f"texto {t}\n" for t in registro.TEXTOS} | {e: f"entrada {e}\n" for e in registro.ENTRADAS}
    arquivos["chiocca/dois_bracos/lista.py"] = "x = 1\n"
    for caminho, texto in arquivos.items():
        (raiz / caminho).parent.mkdir(parents=True, exist_ok=True)
        (raiz / caminho).write_text(texto, encoding="utf-8")
    return registro.calcula("a" * 40, "2027-03-01", raiz, codigo=["chiocca/dois_bracos/lista.py"])


def _carimba(raiz: Path, r: dict[str, Any], digest: bytes | None = None) -> Path:
    destino = raiz / registro.REGISTRO.relative_to(registro.RAIZ)
    registro.grava(r, destino, raiz)
    carimbo = registro.carimbo_de(destino)
    carimbo.parent.mkdir(parents=True, exist_ok=True)
    carimbo.write_text(registro.texto_do_carimbo(r, destino, date(2027, 3, 1)), encoding="utf-8")
    digest = digest or hashlib.sha256(carimbo.read_bytes()).digest()
    registro.ots_de(carimbo).write_bytes(registro.CABECALHO_OTS + b"\x01\x08" + digest + b"resto")
    return destino


def test_o_registro_confere_o_texto_o_codigo_e_o_carimbo(tmp_path: Path) -> None:
    r = _arvore(tmp_path)
    assert set(r["textos"]) == set(registro.TEXTOS) and r["commit_do_texto"] == "a" * 40
    destino = _carimba(tmp_path, r)
    assert registro.confere_o_congelamento(destino, tmp_path) == json.loads(destino.read_text(encoding="utf-8"))
    for caminho in (registro.TEXTOS[0], registro.ENTRADAS[0], "chiocca/dois_bracos/lista.py"):
        antes = (tmp_path / caminho).read_text(encoding="utf-8")
        (tmp_path / caminho).write_text(antes + "mudou", encoding="utf-8")
        with pytest.raises(SystemExit, match="diferentes do registro"):
            registro.confere_o_congelamento(destino, tmp_path)
        (tmp_path / caminho).write_text(antes, encoding="utf-8")
    with pytest.raises(SystemExit, match="não é sobrescrito"):
        registro.grava(r, destino, tmp_path)


def test_carimbo_de_outro_arquivo_e_recusado(tmp_path: Path) -> None:
    destino = _carimba(tmp_path, _arvore(tmp_path), digest=b"\x00" * 32)
    with pytest.raises(SystemExit, match="não é o carimbo"):
        registro.confere_o_congelamento(destino, tmp_path)
    registro.ots_de(registro.carimbo_de(destino)).unlink()
    with pytest.raises(SystemExit, match="ainda não estão registrados"):
        registro.confere_o_congelamento(destino, tmp_path)


def test_registro_mudado_depois_do_carimbo_e_recusado(tmp_path: Path) -> None:
    destino = _carimba(tmp_path, _arvore(tmp_path))
    destino.write_text(destino.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="diferente do carimbado"):
        registro.confere_o_congelamento(destino, tmp_path)


def test_so_congela_depois_de_registrar_o_texto_e_no_prazo(tmp_path: Path) -> None:
    r = _arvore(tmp_path)
    (tmp_path / registro.TEXTOS[1]).unlink()
    with pytest.raises(SystemExit, match="ainda não foi registrado"):
        registro.calcula("a" * 40, "2027-03-01", tmp_path, codigo=["chiocca/dois_bracos/lista.py"])
    assert r["congelado_em"] == "2027-03-01"
    with pytest.raises(ValueError, match="antes da primeira lista"):
        registro.calcula("a" * 40, "2027-05-03", tmp_path, codigo=[])
    with pytest.raises(ValueError, match="hash inteiro"):
        registro.calcula("abc", "2027-03-01", tmp_path, codigo=[])


def test_o_fecho_traz_os_dois_programas_e_as_funcoes_do_laboratorio() -> None:
    fecho = registro.fecho()
    assert {f"chiocca/dois_bracos/{m}.py" for m in ("abertura", "copias", "lista", "leitura", "registro")} <= set(fecho)
    assert {"chiocca/laboratorio/brasil/medida_unica.py", "chiocca/laboratorio/brasil/indice_de_pesos.py",
            "chiocca/v2/acontecimentos.py", "chiocca/v2/estudo2/lista.py"} <= set(fecho)  # fmt: skip


def test_do_laboratorio_so_sao_congelados_os_arquivos_que_fazem_a_conta() -> None:
    """Decisão de Roberto de 29/12/2026. Os outros 17 que os programas importam (a fila, as fichas, a reserva...) ficam
    fora: todo experimento novo precisa mudá-los."""
    da_conta = ("brasil/br_exp_001", "brasil/br_exp_002", "brasil/br_exp_003", "brasil/indice_de_pesos",
                "brasil/medida_unica", "eua/poder_alerta", "eua/us_exp_005", "eua/us_exp_006_v2")  # fmt: skip
    do_laboratorio = [c for c in registro.fecho() if c.startswith("chiocca/laboratorio/")]
    assert do_laboratorio == [f"chiocca/laboratorio/{a}.py" for a in da_conta]
    assert do_laboratorio == sorted(registro.DO_LABORATORIO)


def test_o_registro_guarda_e_confere_o_cinco_da_mascara(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """É o único valor que a conta tira de um arquivo do laboratório que fica fora do registro."""
    destino = _carimba(tmp_path, _arvore(tmp_path))
    assert json.loads(destino.read_text(encoding="utf-8"))["mascara"] == 5
    monkeypatch.setattr(saida, "MINIMO_DE_COMPANHIAS", 4)
    with pytest.raises(SystemExit, match="máscara"):
        registro.confere_o_congelamento(destino, tmp_path)


def test_o_registro_guarda_e_confere_a_versao_do_python(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A seção 11 do texto diz isso: com outra versão do Python, os programas recusam rodar."""
    destino = _carimba(tmp_path, _arvore(tmp_path))
    assert json.loads(destino.read_text(encoding="utf-8"))["python"] == registro.versao_do_python()
    monkeypatch.setattr(registro, "versao_do_python", lambda: "3.99")
    with pytest.raises(SystemExit, match="o do registro; este é o 3.99"):
        registro.confere_o_congelamento(destino, tmp_path)
