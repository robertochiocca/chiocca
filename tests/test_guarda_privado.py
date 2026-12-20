"""Guarda no privado (mudança d do mapa dos arquivos, decisão de Roberto de 15/12/2026): dados sintéticos, sem rede."""

from __future__ import annotations

import csv
import hashlib
import os
import shutil
import subprocess
from datetime import date, datetime, timezone
from pathlib import Path

import pytest

from chiocca import enet_guardado as g
from chiocca import guarda_privado as gp
from chiocca import inventario_dados_brutos as inv_mod
from chiocca import mapa_dos_arquivos as mapa

DIA = date(2026, 12, 20)
LFS = "".join(f"sec/{c}/*/*.zip filter=lfs diff=lfs merge=lfs -text\n" for c in ("fsds", "submissions"))


def _csv(p: Path) -> list[dict[str, str]]:
    with p.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _privados(tmp_path: Path, atributos: str = LFS) -> Path:
    p = tmp_path / "privados"
    p.mkdir(parents=True)
    subprocess.run(["git", "init", "-q", str(p)], check=True)
    (p / ".gitattributes").write_text(atributos, encoding="utf-8")
    return p


def _dados_brutos(tmp_path: Path) -> Path:
    db = tmp_path / "dados-brutos"
    db.mkdir()
    (db / "manifesto.csv").write_text(",".join(g.COLUNAS_DADOS_BRUTOS) + "\n", encoding="utf-8")
    return db


def _raiz_com_download(tmp_path: Path, arquivo: str, b: bytes, baixado_em: str = "2026-12-20T13:58:55Z") -> Path:
    """Um repositório sintético com o que o código congelado da frente dos EUA deixa: o arquivo e a linha dele."""
    raiz = tmp_path / "repo"
    (raiz / gp.DADOS_DOS_EUA / arquivo).parent.mkdir(parents=True)
    (raiz / gp.DADOS_DOS_EUA / arquivo).write_bytes(b)
    with (raiz / gp.MANIFESTO_DOS_EUA).open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["arquivo", "url", "bytes", "sha256", "baixado_em_utc"])
        w.writerow([arquivo, f"https://www.sec.gov/x/{Path(arquivo).name}", len(b), _sha(b), baixado_em])
    return raiz


def test_sec_vai_para_a_pasta_do_conjunto_no_privado_no_dia_do_download(tmp_path: Path) -> None:
    b = b"PK\x03\x04trimestre"
    raiz, priv, db = _raiz_com_download(tmp_path, "fsds/2026q3.zip", b), _privados(tmp_path), _dados_brutos(tmp_path)
    linha = gp.guarda_sec("fsds/2026q3.zip", priv, db, raiz, hoje=lambda: DIA)
    caminho = "sec/fsds/2026-12-20/2026q3.zip"
    assert (priv / caminho).read_bytes() == b
    assert gp.no_lfs(priv, caminho)
    assert _csv(priv / "sec/fsds/manifesto.csv") == [{"arquivo": "2026q3.zip", "url": "https://www.sec.gov/x/2026q3.zip",
                                                      "baixado_em_utc": "2026-12-20T13:58:55Z", "bytes": str(len(b)),
                                                      "sha256": _sha(b)}]  # fmt: skip
    # o manifesto do dados-brutos diz onde está, como para os PDFs: a trava o conta como guardado no privado
    [r] = _csv(db / "manifesto.csv")
    assert r == {**linha, "bytes": str(len(b))} and r["caminho"] == "" and r["onde"] == f"{gp.PRIVADOS}: {caminho}"
    assert r["registrado_em"] == gp.MANIFESTO_DOS_EUA and r["fonte_da_hora"] == gp.FONTE_DA_HORA
    assert mapa._privado(r["onde"]) == caminho
    assert [x["conjunto"] for x in mapa.classifica([(gp.PRIVADOS, caminho)], mapa.le()["regras"])] == ["fsds"]
    # o privado só recebe arquivo novo
    with pytest.raises(g.JaGuardado):
        gp.guarda_sec("fsds/2026q3.zip", priv, db, raiz, hoje=lambda: DIA)


def test_submissions_vai_para_a_pasta_dele(tmp_path: Path) -> None:
    raiz = _raiz_com_download(tmp_path, "edgar/submissions.zip", b"historico")
    priv, db = _privados(tmp_path), _dados_brutos(tmp_path)
    gp.guarda_sec("edgar/submissions.zip", priv, db, raiz, hoje=lambda: DIA)
    caminho = "sec/submissions/2026-12-20/submissions.zip"
    assert (priv / caminho).read_bytes() == b"historico"
    assert [x["conjunto"] for x in mapa.classifica([(gp.PRIVADOS, caminho)], mapa.le()["regras"])] == ["submissions"]


def test_sec_recusa_outro_dia_outros_bytes_outra_fonte_e_destino_fora_do_lfs(tmp_path: Path) -> None:
    raiz = _raiz_com_download(tmp_path, "fsds/2026q3.zip", b"PK")
    priv, db = _privados(tmp_path), _dados_brutos(tmp_path)
    with pytest.raises(SystemExit, match="mesmo dia do download"):
        gp.guarda_sec("fsds/2026q3.zip", priv, db, raiz, hoje=lambda: date(2026, 12, 21))
    with pytest.raises(SystemExit, match="não está no"):
        gp.guarda_sec("fsds/2026q4.zip", priv, db, raiz, hoje=lambda: DIA)
    with pytest.raises(SystemExit, match="não é download da SEC"):
        gp.guarda_sec("era_py/era_py-1.0-py3-none-any.whl", priv, db, raiz, hoje=lambda: DIA)
    (raiz / gp.DADOS_DOS_EUA / "fsds/2026q3.zip").write_bytes(b"PQ")  # mesmo tamanho, outros bytes
    with pytest.raises(SystemExit, match="SHA-256"):
        gp.guarda_sec("fsds/2026q3.zip", priv, db, raiz, hoje=lambda: DIA)
    (raiz / gp.DADOS_DOS_EUA / "fsds/2026q3.zip").write_bytes(b"PK")
    sem_lfs = _privados(tmp_path / "outro", atributos="")
    with pytest.raises(SystemExit, match="Git LFS"):
        gp.guarda_sec("fsds/2026q3.zip", sem_lfs, db, raiz, hoje=lambda: DIA)
    with pytest.raises(SystemExit, match="cópia de trabalho"):
        gp.guarda_sec("fsds/2026q3.zip", tmp_path, db, raiz, hoje=lambda: DIA)
    # nada foi copiado nem registrado
    assert not (priv / "sec").exists() and not (sem_lfs / "sec").exists()
    assert _csv(db / "manifesto.csv") == []


def _raiz_com_inventario(tmp_path: Path) -> Path:
    raiz = tmp_path / "repo"
    (raiz / inv_mod.JSON).parent.mkdir(parents=True)
    shutil.copyfile(inv_mod.RAIZ / inv_mod.JSON, raiz / inv_mod.JSON)
    for caminho in inv_mod.DOCUMENTOS.values():
        (raiz / caminho).parent.mkdir(parents=True, exist_ok=True)
    return raiz


def _resultado(raiz: Path, b: bytes, quando: datetime) -> Path:
    p = raiz / "resultados" / "sinais_empresa_ano.csv"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(b)
    os.utime(p, (quando.timestamp(), quando.timestamp()))
    return p


O_QUE = {"pt": "Resultado sintético por companhia.", "en": "Synthetic per-company result."}


def test_resultado_vai_para_a_pasta_da_execucao_e_o_sha_para_o_inventario(tmp_path: Path) -> None:
    raiz, priv = _raiz_com_inventario(tmp_path), _privados(tmp_path)
    b = b"cd_cvm,exercicio,alerta\n1,2023,0\n"
    arquivo = _resultado(raiz, b, datetime(2026, 12, 20, 15, 4, 5, tzinfo=timezone.utc))
    antes = inv_mod.le_inventario(raiz)["itens"]
    item = gp.guarda_resultado(arquivo, "laboratorio/BR-EXP-001-v1", priv, O_QUE, raiz, hoje=lambda: DIA)
    caminho = "resultados/laboratorio/BR-EXP-001-v1/2026-12-20/sinais_empresa_ano.csv"
    assert (priv / caminho).read_bytes() == b
    assert _csv(priv / "resultados/laboratorio/BR-EXP-001-v1/manifesto.csv") == [
        {"arquivo": "sinais_empresa_ano.csv", "origem": "resultados/sinais_empresa_ano.csv",
         "gravado_em_utc": "2026-12-20T15:04:05Z", "bytes": str(len(b)), "sha256": _sha(b)}]  # fmt: skip
    # o inventário ganha o item, em ordem, e os documentos são regerados dele; o resto não muda
    depois = inv_mod.le_inventario(raiz)["itens"]
    assert item == {"sha256": _sha(b), "citado_em": [], "situacao": gp.PRIVADOS, "tipo": "gerado", "arquivo": caminho,
                    "baixado_em": "", "afeta": O_QUE}  # fmt: skip
    assert [i for i in depois if i != item] == antes
    assert [i["sha256"] for i in depois] == sorted(i["sha256"] for i in depois)
    for lang, doc in inv_mod.DOCUMENTOS.items():
        texto = (raiz / doc).read_text(encoding="utf-8")
        assert f"`{caminho}`" in texto and O_QUE[lang] in texto
    # a verificação de fim de sessão conta o arquivo como guardado, e o índice o põe na função dele
    assert _sha(b) in {i["sha256"] for i in depois if i["situacao"] in mapa.GUARDADO}
    assert [x["conjunto"] for x in mapa.classifica([(gp.PRIVADOS, caminho)], mapa.le()["regras"])] == [
        "resultados-guardados"]  # fmt: skip
    # o mesmo resultado de novo é recusado antes de copiar
    with pytest.raises(SystemExit, match="já está no inventário"):
        gp.guarda_resultado(arquivo, "estudo-1", priv, O_QUE, raiz, hoje=lambda: DIA)
    assert not (priv / "resultados/estudo-1").exists()


def test_resultado_recusa_outro_dia_pasta_fora_do_formato_e_sem_o_que_e(tmp_path: Path) -> None:
    raiz, priv = _raiz_com_inventario(tmp_path), _privados(tmp_path)
    arquivo = _resultado(raiz, b"x\n", datetime(2026, 12, 19, 23, 59, 59, tzinfo=timezone.utc))
    with pytest.raises(SystemExit, match="mesmo dia da execução"):
        gp.guarda_resultado(arquivo, "estudo-1", priv, O_QUE, raiz, hoje=lambda: DIA)
    for pasta in ("Estudo", "estudo-1/a/b", "../fora", "estudo 1"):
        with pytest.raises(SystemExit, match="formato"):
            gp.guarda_resultado(arquivo, pasta, priv, O_QUE, raiz, hoje=lambda: date(2026, 12, 19))
    with pytest.raises(SystemExit, match="PT e EN"):
        gp.guarda_resultado(arquivo, "estudo-1", priv, {"pt": "só em PT"}, raiz, hoje=lambda: date(2026, 12, 19))
    assert not (priv / "resultados").exists()
    assert inv_mod.le_inventario(raiz) == inv_mod.le_inventario(inv_mod.RAIZ)


def test_a_guarda_nao_baixa_nada() -> None:
    texto = Path(gp.__file__).read_text(encoding="utf-8")
    assert not any(x in texto for x in ("urlopen", "requests", "http.client", "SEC_USER_AGENT", "agente("))
