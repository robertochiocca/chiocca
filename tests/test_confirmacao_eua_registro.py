"""O módulo do registro de SHA-256 da confirmação (rascunho do pré-registro, seção 9.2, item 6; lista de verificação do
congelamento, seções 1 e 2; decisão de Roberto de 08/12/2026: o módulo gera e confere, mas não é executado para gravar
o registro de verdade).

Tudo em pastas temporárias, com árvores e repositórios Git sintéticos; no repositório de verdade, só leituras, e a
gravação é recusada porque o texto ainda não foi registrado.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from datetime import date
from pathlib import Path
from typing import Any

import pytest

from chiocca.base import RAIZ
from chiocca.confirmacao_eua import registro
from chiocca.laboratorio import saida
from chiocca.v2.estudo2.registro import LACRE, sha256_registrado
from tests import fixtures_confirmacao_eua

COMMIT = "a" * 40
CODIGO = ("chiocca/x.py", "chiocca/y.py")


def _h(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _arvore(raiz: Path, anterior_x: str | None = None) -> dict[str, bytes]:
    """Uma árvore sintética com o lock, as entradas, o código e os três registros anteriores (o do v1 traz x.py)."""
    conteudo: dict[str, bytes] = {registro.LOCK: b"pacote==1\n", "chiocca/x.py": b"x = 1\n", "chiocca/y.py": b"y = 2\n"}
    conteudo.update({c: f"entrada {i}\n".encode() for i, c in enumerate(registro.ENTRADAS)})
    anteriores: dict[str, Any] = {
        registro.REGISTROS_ANTERIORES[0]: {"conjuntos": {"motor": {"chiocca/x.py": anterior_x or _h(b"x = 1\n")}}},
        registro.REGISTROS_ANTERIORES[1]: {"conjuntos": {"motor": {"chiocca/z.py": _h(b"z")}}},
        registro.REGISTROS_ANTERIORES[2]: {"codigo": {"chiocca/w.py": _h(b"w")}, "entradas_versionadas": {}},
    }
    conteudo.update({c: json.dumps(r).encode() for c, r in anteriores.items()})
    for c, b in conteudo.items():
        (raiz / c).parent.mkdir(parents=True, exist_ok=True)
        (raiz / c).write_bytes(b)
    return conteudo


def _texto(linhas: dict[str, str]) -> str:
    corpo = "\n".join(f"| def | `{c}` | `abcdef0` | `{h}` |" for c, h in linhas.items())
    return "## 4. As definições\n\n| O quê | Arquivo | Commit | SHA-256 |\n| --- | --- | --- | --- |\n" + corpo + "\n"


def test_sha256_de_segue_a_regra_dos_registros_anteriores() -> None:
    for c in (LACRE, "chiocca/confirmacao_eua/analises.py", registro.LOCK):
        assert registro.sha256_de(c) == sha256_registrado(c)


def test_registro_calculado_a_mao_numa_arvore_sintetica(tmp_path: Path) -> None:
    conteudo = _arvore(tmp_path)
    r = registro.calcular(COMMIT, "2027-03-20", raiz=tmp_path, codigo=reversed(CODIGO))
    assert r == {
        "o_que_e": registro.O_QUE_E,
        "pre_registro": {"arquivo": "docs/pre-registro-confirmacao-eua.md", "commit_de_registro": COMMIT},
        "congelado_em": "2027-03-20",
        "prazo": "2027-03-31",
        "primeira_leitura": "2027-05-03",
        "python": f"{sys.version_info[0]}.{sys.version_info[1]}",
        "requirements_lock_sha256": _h(b"pacote==1\n"),
        "minimo_de_companhias": 5,
        "registros_anteriores": {c: _h(conteudo[c]) for c in registro.REGISTROS_ANTERIORES},
        "entradas_versionadas": {c: _h(f"entrada {i}\n".encode()) for i, c in enumerate(registro.ENTRADAS)},
        "codigo": {"chiocca/x.py": _h(b"x = 1\n"), "chiocca/y.py": _h(b"y = 2\n")},
    }
    assert list(r["codigo"]) == sorted(CODIGO)


def test_as_entradas_e_os_registros_anteriores() -> None:
    assert registro.ENTRADAS[:2] == ("docs/confirmacao_eua_referencia_cobertura.json", "data/eua_manifesto.csv")
    assert set(registro.REGISTROS_ANTERIORES) == {
        "docs/estudo_2_codigo_congelado.json",
        "docs/motor_v2_codigo_congelado.json",
        "docs/eua_codigo_congelado.json",
    }
    assert all((RAIZ / c).is_file() for c in registro.ENTRADAS + registro.REGISTROS_ANTERIORES)


@pytest.mark.parametrize(
    "commit,data,erro",
    [("abc", "2027-03-20", "hash inteiro"), (COMMIT, "2027-04-01", "2027-03-31"), (COMMIT, "20/03/2027", "isoformat")],
)
def test_calcular_recusa_commit_curto_e_data_depois_do_prazo(tmp_path: Path, commit: str, data: str, erro: str) -> None:
    _arvore(tmp_path)
    with pytest.raises(ValueError, match=erro):
        registro.calcular(commit, data, raiz=tmp_path, codigo=CODIGO)


def test_confere_antes_de_gravar(tmp_path: Path) -> None:
    _arvore(tmp_path)
    r = registro.calcular(COMMIT, "2027-03-20", raiz=tmp_path, codigo=CODIGO)
    entrada = registro.ENTRADAS[0]
    certo = {"chiocca/x.py": r["codigo"]["chiocca/x.py"], entrada: r["entradas_versionadas"][entrada]}
    registro.confere_antes_de_gravar(r, _texto(certo), tmp_path)
    with pytest.raises(SystemExit, match="fora do registro"):
        registro.confere_antes_de_gravar(r, _texto({**certo, "chiocca/fora.py": "0" * 64}), tmp_path)
    with pytest.raises(SystemExit, match="diferente da tabela"):
        registro.confere_antes_de_gravar(r, _texto({**certo, "chiocca/y.py": "0" * 64}), tmp_path)
    with pytest.raises(SystemExit, match="tabela do anexo A"):
        registro.confere_antes_de_gravar(r, "sem tabela", tmp_path)
    _arvore(tmp_path, anterior_x="1" * 64)  # o registro do v1 traz outro SHA-256 para x.py
    with pytest.raises(SystemExit, match=r"registros anteriores: \['chiocca/x.py'\]"):
        registro.confere_antes_de_gravar(r, _texto(certo), tmp_path)


def _git(raiz: Path, *args: str) -> str:
    base = ["git", "-c", "user.name=teste", "-c", "user.email=teste@exemplo.invalid", "-c", "commit.gpgsign=false"]
    return subprocess.run(base + list(args), cwd=raiz, capture_output=True, text=True, check=True).stdout.strip()


def _repositorio(tmp_path: Path, texto_registrado: bool) -> tuple[Path, str]:
    raiz = tmp_path / "repo"
    raiz.mkdir()
    _arvore(raiz)
    _git(raiz, "init", "-q")
    nome = registro.TEXTO_REGISTRADO if texto_registrado else registro.RASCUNHO
    (raiz / nome).write_text(_texto({"chiocca/x.py": _h(b"x = 1\n")}), encoding="utf-8")
    _git(raiz, "add", "-A")
    _git(raiz, "commit", "-q", "-m", "registro")
    return raiz, _git(raiz, "rev-parse", "HEAD")


def test_grava_so_com_o_texto_registrado_no_commit_e_nunca_sobrescreve(tmp_path: Path) -> None:
    raiz, commit = _repositorio(tmp_path, texto_registrado=True)
    destino = raiz / "docs" / "registro.json"
    r = registro.calcular(commit, "2027-03-20", raiz=raiz, codigo=CODIGO)
    registro.grava(r, destino, raiz)
    assert json.loads(destino.read_text(encoding="utf-8")) == r
    with pytest.raises(SystemExit, match="não é sobrescrito"):
        registro.grava(r, destino, raiz)
    outro = tmp_path / "outro.json"
    with pytest.raises(SystemExit, match="texto registrado é"):
        registro.grava({**r, "pre_registro": {**r["pre_registro"], "arquivo": registro.RASCUNHO}}, outro, raiz)
    assert not outro.exists()


def test_grava_recusa_o_commit_so_com_o_rascunho(tmp_path: Path) -> None:
    raiz, commit = _repositorio(tmp_path, texto_registrado=False)
    destino = raiz / "docs" / "registro.json"
    with pytest.raises(SystemExit, match="não foi registrado"):
        registro.grava(registro.calcular(commit, "2027-03-20", raiz=raiz, codigo=CODIGO), destino, raiz)
    assert not destino.exists()


def test_confere_o_registro_gravado(tmp_path: Path) -> None:
    raiz, commit = _repositorio(tmp_path, texto_registrado=True)
    destino = raiz / "docs" / "registro.json"
    with pytest.raises(SystemExit, match="ainda não foi congelado"):
        registro.confere(destino, raiz)
    registro.grava(registro.calcular(commit, "2027-03-20", raiz=raiz, codigo=CODIGO), destino, raiz)
    assert registro.confere(destino, raiz)["congelado_em"] == "2027-03-20"
    for caminho in ("chiocca/y.py", registro.ENTRADAS[1], registro.REGISTROS_ANTERIORES[2], registro.LOCK):
        original = (raiz / caminho).read_bytes()
        (raiz / caminho).write_bytes(original + b"#")
        with pytest.raises(SystemExit, match="diferentes do registro"):
            registro.confere(destino, raiz)
        (raiz / caminho).write_bytes(original)
    (raiz / "chiocca/x.py").unlink()
    with pytest.raises(SystemExit, match="chiocca/x.py"):
        registro.confere(destino, raiz)
    r = json.loads(destino.read_text(encoding="utf-8"))
    destino.write_text(json.dumps({**r, "python": "3.11"}), encoding="utf-8")
    with pytest.raises(SystemExit, match="Python 3.11"):
        registro.confere(destino, raiz)


def test_o_registro_guarda_e_confere_o_minimo_de_companhias(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """O R2a junta em "outros" os setores com menos de 5 companhias. Esse 5 é o único valor que a conta tira de um
    arquivo do laboratório que fica fora do registro."""
    raiz, commit = _repositorio(tmp_path, texto_registrado=True)
    destino = raiz / "docs" / "registro.json"
    registro.grava(registro.calcular(commit, "2027-03-20", raiz=raiz, codigo=CODIGO), destino, raiz)
    registro.confere(destino, raiz)
    monkeypatch.setattr(saida, "MINIMO_DE_COMPANHIAS", 3)
    with pytest.raises(SystemExit, match="mínimo de companhias do registro é 5, e o de hoje, 3"):
        registro.confere(destino, raiz)


def test_do_laboratorio_so_entra_o_que_faz_a_conta_e_a_reserva() -> None:
    """Decisão de Roberto de 31/12/2026. Os que fazem a conta são medidos em tests/test_confirmacao_eua_inteira.py."""
    da_conta = {f"chiocca/laboratorio/eua/{m}.py" for m in ("eua_03", "poder_alerta", "poder_r2a", "poder_sequencial")}
    da_conta |= {f"chiocca/laboratorio/eua/{m}.py" for m in ("us_exp_005", "us_exp_006", "us_exp_006_v2")}
    da_conta |= {"chiocca/laboratorio/eua/us_exp_008.py", "chiocca/laboratorio/procedencia.py"}
    assert set(registro.DA_CONTA) == da_conta and len(registro.DA_CONTA) == len(da_conta)
    assert registro.DO_LABORATORIO == (*registro.DA_CONTA, "chiocca/laboratorio/reserva.py")
    importados, codigo = registro.importados(), set(registro.fecho())
    ficam = {c for c in importados if not c.startswith(registro.LABORATORIO)} | set(registro.DO_LABORATORIO)
    assert set(registro.DO_LABORATORIO) <= importados and codigo == ficam | {registro.ESTE_MODULO}


def test_fecho_do_calculo_no_repositorio() -> None:
    codigo = set(registro.fecho())
    confirmacao = {f"chiocca/confirmacao_eua/{m}.py" for m in ("__init__", "analises", "baixar", "calculo", "decisao")}
    confirmacao |= {f"chiocca/confirmacao_eua/{m}.py" for m in ("comando", "entregas", "registro", "relatorio")}
    confirmacao.add("chiocca/confirmacao_eua/reserva.py")
    estudo = {
        "chiocca/eua/estudo.py",
        "chiocca/eua/mapa.py",
        "chiocca/eua/itens.py",
        "chiocca/eua/emenda_parcial.py",  # a contagem da emenda parcial (EUA-19), decisão de Roberto de 13/12/2026
        "chiocca/v2/estudo2/secundaria.py",
    }
    assert confirmacao | estudo | {LACRE} <= codigo
    assert "chiocca/eua/contagem_eua_19.py" not in codigo  # o dimensionamento de 2011 a 2024 fica fora
    assert "chiocca/confirmacao_eua/ensaio.py" not in codigo and not any(c.startswith("tests/") for c in codigo)


def test_no_repositorio_o_registro_passaria_e_nao_pode_ser_gravado(tmp_path: Path) -> None:
    """Hoje: nenhum registro gravado; o registro calculado passaria na conferência antes de gravar contra a tabela do
    anexo A do rascunho; e a gravação é recusada, porque nenhum commit traz o texto registrado."""
    assert not registro.REGISTRO.exists()
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=RAIZ, capture_output=True, text=True, check=True).stdout
    r = registro.calcular(head.strip(), "2027-03-20")
    rascunho = (RAIZ / registro.RASCUNHO).read_text(encoding="utf-8")
    registro.confere_antes_de_gravar(r, rascunho)
    assert set(registro.da_tabela_do_texto(rascunho)) <= set(registro.arquivos_registrados(r))
    destino = tmp_path / "registro.json"
    with pytest.raises(SystemExit, match="não foi registrado"):
        registro.grava(r, destino)
    assert not destino.exists() and not registro.REGISTRO.exists()


def test_o_comando_sem_gravar_so_mostra(capsys: pytest.CaptureFixture[str]) -> None:
    registro.main(["--commit", COMMIT, "--data", "2027-03-20"])
    assert json.loads(capsys.readouterr().out)["pre_registro"]["commit_de_registro"] == COMMIT
    assert not registro.REGISTRO.exists()


# ---- o carimbo único (decisão de Roberto de 08/12/2026) e a conferência do congelamento ----


def test_o_carimbo_fica_em_docs_carimbos_e_segue_o_formato_dos_anteriores() -> None:
    assert registro.CARIMBO == RAIZ / "docs" / "carimbos" / "confirmacao-eua-registro.txt"
    assert registro.carimbo_de(registro.REGISTRO) == registro.CARIMBO and not registro.CARIMBO.exists()
    assert not registro.congelado()  # nada registrado nem carimbado antes de 31/03/2027 e da aprovação de Roberto
    texto = registro.texto_do_carimbo(COMMIT, "b" * 64, "d" * 64, date(2027, 3, 20))
    assert texto.splitlines()[0] == "# Confirmação dos EUA: registro carimbado com o OpenTimestamps em 20/03/2027"
    assert registro.le_carimbo_texto(texto) == (
        COMMIT,
        {"docs/pre-registro-confirmacao-eua.md": "b" * 64, "docs/confirmacao_eua_codigo_congelado.json": "d" * 64},
    )
    anterior = (RAIZ / "docs/carimbos/eua-registro.txt").read_text(encoding="utf-8")
    assert [x[:1] for x in anterior.splitlines()] == ["#", "#", "a", "#", "0"]  # comentário, hash, comentário, SHA
    assert [x[:1] == "#" for x in texto.splitlines()] == [True, True, False, True, False, True, False]


def test_confere_congelamento_com_o_congelamento_sintetico(tmp_path: Path) -> None:
    caminho = fixtures_confirmacao_eua.congela(tmp_path)
    assert registro.congelado(caminho)
    assert registro.confere_congelamento(caminho)["python"] == registro.versao_do_python()
    carimbo = registro.carimbo_de(caminho)
    original = carimbo.read_text(encoding="utf-8")
    carimbo.write_text(original.replace(fixtures_confirmacao_eua.COMMIT, "e" * 40), encoding="utf-8")
    registro.ots_de(carimbo).write_bytes(fixtures_confirmacao_eua.prova_ots(carimbo))  # outro commit, .ots certo
    with pytest.raises(SystemExit, match="commit de registro do texto"):
        registro.confere_congelamento(caminho)
    carimbo.write_text(original, encoding="utf-8")  # o .ots é do carimbo mudado, não deste
    with pytest.raises(SystemExit, match="não é o carimbo"):
        registro.confere_congelamento(caminho)
    registro.ots_de(carimbo).unlink()
    with pytest.raises(SystemExit, match="registrados e carimbados"):
        registro.confere_congelamento(caminho)
    caminho = fixtures_confirmacao_eua.congela(tmp_path / "incompleto")
    caminho.write_text("{}", encoding="utf-8")
    with pytest.raises(SystemExit, match="registro incompleto"):
        registro.confere_congelamento(caminho)
