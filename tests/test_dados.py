"""Verificação por hash dos arquivos brutos, sem rede."""

from __future__ import annotations

import csv
import hashlib
import re
from datetime import datetime, timezone
from pathlib import Path

import pytest

from chiocca import dados
from chiocca import mapa_dos_arquivos as mapa
from chiocca.enet_guardado import COLUNAS_DADOS_BRUTOS

RAIZ = Path(__file__).resolve().parents[1]


def _manifesto(pasta: Path, arquivos: dict[str, bytes]) -> Path:
    m = pasta / "manifesto.csv"
    with m.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["arquivo", "url", "bytes", "sha256", "baixado_em_utc"])
        for nome, conteudo in arquivos.items():
            w.writerow([nome, "https://exemplo/" + nome, len(conteudo), hashlib.sha256(conteudo).hexdigest(), "x"])
    return m


def test_verificar_aceita_arquivos_iguais(tmp_path: Path) -> None:
    (tmp_path / "a.zip").write_bytes(b"abc")
    m = _manifesto(tmp_path, {"a.zip": b"abc"})
    assert dados.verificar(tmp_path, m) == []


def test_verificar_acusa_arquivo_alterado_e_faltante(tmp_path: Path) -> None:
    (tmp_path / "a.zip").write_bytes(b"abd")
    m = _manifesto(tmp_path, {"a.zip": b"abc", "b.zip": b"x"})
    assert dados.verificar(tmp_path, m) == ["hash diferente: a.zip", "faltando: b.zip"]


def test_manifesto_versionado_cobre_todos_os_anos() -> None:
    with dados.MANIFESTO.open(encoding="utf-8", newline="") as f:
        nomes = {linha["arquivo"] for linha in csv.DictReader(f)}
    # FRE: Fase F1, 2010 a 2024; IPE (só metadados): Fase F2a, 2010 a 2024
    esperados = {u.rsplit("/", 1)[1] for u in dados.urls() + dados.urls_fre() + dados.urls_ipe()}
    assert nomes == esperados


# Mudança b do mapa dos arquivos: o download guarda no dados-brutos antes do uso e não reescreve o registro de 07/11


HORA = datetime(2026, 12, 20, 10, 0, 0, tzinfo=timezone.utc)


def _dados_brutos(pasta: Path) -> Path:
    pasta.mkdir()
    (pasta / "manifesto.csv").write_text(",".join(COLUNAS_DADOS_BRUTOS) + "\n", encoding="utf-8")
    return pasta


def _baixa(url: str) -> bytes:
    return f"conteúdo de {url}".encode()


def test_cada_endereco_vai_para_o_conjunto_dele_no_mapa() -> None:
    esperado = {"meta_dfp_cia_aberta_txt.zip": "metadados", "fca_cia_aberta.zip": "metadados",
                "cad_cia_aberta.csv": "cadastro", "meta_cad_cia_aberta.txt": "metadados",
                "dfp_cia_aberta_2010.zip": "dfp", "fca_cia_aberta_2026.zip": "fca", "fre_cia_aberta_2024.zip": "fre",
                "ipe_cia_aberta_2010.zip": "ipe"}  # fmt: skip
    todos = {u.rsplit("/", 1)[1]: dados.conjunto(u) for u in dados.urls() + dados.urls_fre() + dados.urls_ipe()}
    assert {k: todos[k] for k in esperado} == esperado
    assert set(todos.values()) == set(dados.CONJUNTOS)
    with pytest.raises(SystemExit, match="fora dos conjuntos"):
        dados.conjunto(f"{dados.BASE}/DOC/ITR/DADOS/itr_cia_aberta_2023.zip")


def test_baixar_guarda_antes_do_uso_com_os_dois_manifestos(tmp_path: Path) -> None:
    db, uso = _dados_brutos(tmp_path / "dados-brutos"), tmp_path / "uso"
    registro = dados.MANIFESTO.read_bytes()
    lista = dados.urls()[:3] + dados.urls_ipe()[:1]
    g = dados.baixar(lista, db, uso, baixa=_baixa, agora=lambda: HORA, espera=lambda s: None)
    assert dados.MANIFESTO.read_bytes() == registro  # o registro de 07/11/2026 não muda
    assert [x["caminho"] for x in g] == [
        "cvm/dados-abertos/metadados/2026-12-20/meta_dfp_cia_aberta_txt.zip",
        "cvm/dados-abertos/metadados/2026-12-20/fca_cia_aberta.zip",
        "cvm/dados-abertos/cadastro/2026-12-20/cad_cia_aberta.csv",
        "cvm/dados-abertos/ipe/2026-12-20/ipe_cia_aberta_2010.zip",
    ]
    raiz = list(csv.DictReader((db / "manifesto.csv").open(encoding="utf-8", newline="")))
    assert [r["caminho"] for r in raiz] == [x["caminho"] for x in g]
    for r, url in zip(raiz, lista):
        b = _baixa(url)
        assert (db / r["caminho"]).read_bytes() == b == (uso / r["arquivo"]).read_bytes()
        assert (r["url"], r["sha256"], r["bytes"], r["onde"]) == (url, hashlib.sha256(b).hexdigest(), str(len(b)),
                                                                  "dados-brutos")  # fmt: skip
        assert r["baixado_em_utc"] == "2026-12-20T10:00:00Z"
        da_pasta = list(csv.DictReader((db / r["registrado_em"]).open(encoding="utf-8", newline="")))
        assert {"arquivo": r["arquivo"], "url": url, "baixado_em_utc": r["baixado_em_utc"], "bytes": r["bytes"],
                "sha256": r["sha256"]} in da_pasta  # fmt: skip
    # cada caminho novo cai numa regra só do índice do mapa, no conjunto do endereço
    linhas = mapa.classifica([("dados-brutos", x["caminho"]) for x in g], mapa.le()["regras"])
    assert [x["conjunto"] for x in linhas] == [dados.conjunto(u) for u in lista]


def test_baixar_so_copia_para_o_uso_depois_de_guardar_tudo(tmp_path: Path) -> None:
    db, uso = _dados_brutos(tmp_path / "dados-brutos"), tmp_path / "uso"
    lista = dados.urls()[:3]

    def falha_no_terceiro(url: str) -> bytes:
        if url == lista[2]:
            raise OSError("sem rede")
        return _baixa(url)

    with pytest.raises(OSError):
        dados.baixar(lista, db, uso, baixa=falha_no_terceiro, agora=lambda: HORA, espera=lambda s: None)
    assert not uso.exists()
    assert len(list(csv.DictReader((db / "manifesto.csv").open(encoding="utf-8", newline="")))) == 2


def test_o_dados_brutos_so_recebe_arquivo_novo(tmp_path: Path) -> None:
    db = _dados_brutos(tmp_path / "dados-brutos")
    url = dados.urls()[2]
    dados.guarda(url, db, baixa=_baixa, agora=lambda: HORA)
    with pytest.raises(dados.JaGuardado):
        dados.guarda(url, db, baixa=lambda u: b"outra versao", agora=lambda: HORA)
    assert (db / "cvm/dados-abertos/cadastro/2026-12-20/cad_cia_aberta.csv").read_bytes() == _baixa(url)


def test_para_o_uso_confere_o_sha256(tmp_path: Path) -> None:
    db = _dados_brutos(tmp_path / "dados-brutos")
    g = dados.guarda(dados.urls()[2], db, baixa=_baixa, agora=lambda: HORA)
    (db / g["caminho"]).write_bytes(b"alterado")
    with pytest.raises(SystemExit, match="SHA-256"):
        dados.para_o_uso(db, g["caminho"], g["sha256"], tmp_path / "uso")
    assert not (tmp_path / "uso").exists()


def test_baixar_exige_o_dados_brutos(tmp_path: Path) -> None:
    with pytest.raises(SystemExit) as e:
        dados.main(["baixar"])
    assert e.value.code == 2
    with pytest.raises(SystemExit, match="não é uma cópia de trabalho do dados-brutos"):
        dados.baixar(dados.urls()[:1], tmp_path, tmp_path / "uso", baixa=_baixa)


def test_nenhum_comando_grava_no_registro_de_07_11() -> None:
    """O `data/manifesto_brutos.csv` só é lido: o download não grava nele, e nenhum módulo grava pelo nome dele."""
    escrita = r"\.(?:open\(\s*[\"'][wax]|write_text|write_bytes)"
    assert not re.search(r"MANIFESTO" + escrita, (RAIZ / "chiocca" / "dados.py").read_text(encoding="utf-8"))
    for p in sorted((RAIZ / "chiocca").rglob("*.py")) + sorted((RAIZ / "scripts").rglob("*.py")):
        assert not re.search(r"manifesto_brutos\.csv[\"']\)?" + escrita, p.read_text(encoding="utf-8")), p
