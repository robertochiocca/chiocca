"""Verificação por hash dos arquivos brutos, sem rede."""

from __future__ import annotations

import csv
import hashlib
import io
import re
import zipfile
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


CAD = "CNPJ_CIA;DENOM_SOCIAL;CD_CVM;RESP;EMAIL_RESP\r\n00.000.000/0001-00;CIA X;1;PESSOA FICTICIA;x@y\r\n"


def _baixa(url: str) -> bytes:
    if url.endswith("/cad_cia_aberta.csv"):
        return CAD.encode("latin1")  # o cadastro sintético, no formato da CVM (a versão sem nomes é gerada dele)
    return f"conteúdo de {url}".encode()


def test_cada_endereco_vai_para_o_conjunto_dele_no_mapa() -> None:
    esperado = {"meta_dfp_cia_aberta_txt.zip": "metadados", "fca_cia_aberta.zip": "metadados",
                "cad_cia_aberta.csv": "cadastro", "meta_cad_cia_aberta.txt": "metadados",
                "dfp_cia_aberta_2010.zip": "dfp", "fca_cia_aberta_2026.zip": "fca", "fre_cia_aberta_2024.zip": "fre",
                "ipe_cia_aberta_2010.zip": "ipe", "itr_cia_aberta_2023.zip": "itr"}  # fmt: skip
    listas = dados.urls() + dados.urls_fre() + dados.urls_ipe() + dados.urls_itr()
    todos = {u.rsplit("/", 1)[1]: dados.conjunto(u) for u in listas}
    assert {k: todos[k] for k in esperado} == esperado
    assert set(todos.values()) == set(dados.CONJUNTOS)
    with pytest.raises(SystemExit, match="fora dos conjuntos"):
        dados.conjunto(f"{dados.BASE}/DOC/VLMO/DADOS/vlmo_cia_aberta_2023.zip")


def test_baixar_guarda_antes_do_uso_com_os_dois_manifestos(tmp_path: Path) -> None:
    db, uso, priv = _dados_brutos(tmp_path / "dados-brutos"), tmp_path / "uso", tmp_path / "privados"
    registro = dados.MANIFESTO.read_bytes()
    lista = dados.urls()[:3] + dados.urls_ipe()[:1]
    g = dados.baixar(lista, db, uso, baixa=_baixa, agora=lambda: HORA, espera=lambda s: None, privados=priv)
    assert dados.MANIFESTO.read_bytes() == registro  # o registro de 07/11/2026 não muda
    assert [x["caminho"] for x in g] == [
        "cvm/dados-abertos/metadados/2026-12-20/meta_dfp_cia_aberta_txt.zip",
        "cvm/dados-abertos/metadados/2026-12-20/fca_cia_aberta.zip",
        "cvm/dados-abertos/cadastro/2026-12-20/cad_cia_aberta.csv",
        "cvm/dados-abertos/ipe/2026-12-20/ipe_cia_aberta_2010.zip",
    ]
    # o cadastro e o IPE têm dado de pessoa: só no privado (BR-19); os dicionários, no dados-brutos
    assert [x["onde"] for x in g] == [
        "dados-brutos",
        "dados-brutos",
        "chiocca-dados-privados",
        "chiocca-dados-privados",
    ]
    raiz = list(csv.DictReader((db / "manifesto.csv").open(encoding="utf-8", newline="")))
    sem = "cvm/sem-nomes/cadastro/2026-12-20/cad_cia_aberta.csv"
    assert [r["caminho"] or r["onde"] for r in raiz] == [
        g[0]["caminho"], g[1]["caminho"], f"chiocca-dados-privados: {g[2]['caminho']}", sem,
        f"chiocca-dados-privados: {g[3]['caminho']}"]  # fmt: skip
    originais = [r for r in raiz if r["url"]]
    for r, x, url in zip(originais, g, lista, strict=True):
        b = _baixa(url)
        repositorio = db if r["onde"] == "dados-brutos" else priv
        assert (repositorio / x["caminho"]).read_bytes() == b == (uso / r["arquivo"]).read_bytes()
        assert (r["url"], r["sha256"], r["bytes"]) == (url, hashlib.sha256(b).hexdigest(), str(len(b)))
        assert r["baixado_em_utc"] == "2026-12-20T10:00:00Z"
        da_pasta = list(csv.DictReader((repositorio / x["caminho"]).parent.parent.joinpath("manifesto.csv").open(
            encoding="utf-8", newline="")))  # fmt: skip
        assert {"arquivo": r["arquivo"], "url": url, "baixado_em_utc": r["baixado_em_utc"], "bytes": r["bytes"],
                "sha256": r["sha256"]} in da_pasta  # fmt: skip
        assert r["registrado_em"].removeprefix("chiocca-dados-privados: ") == x["caminho"].rsplit("/", 2)[0] + (
            "/manifesto.csv")  # fmt: skip
    # nada com dado de pessoa no dados-brutos: só a versão sem nomes do cadastro, com o SHA-256 do original e do script
    assert not [c for c in db.rglob("*") if c.is_file() and dados.sem_nomes.com_pessoa(c.relative_to(db).as_posix())]
    [linha] = [r for r in raiz if r["caminho"] == sem]
    assert linha["url"] == "" and hashlib.sha256(_baixa(lista[2])).hexdigest() in linha["nota"]
    assert dados.sem_nomes.script()["sha256"] in linha["nota"]
    assert b"PESSOA" not in (db / sem).read_bytes() and b"CIA X" in (db / sem).read_bytes()
    # cada caminho novo cai numa regra só do índice do mapa, no conjunto do endereço
    no_db = [("dados-brutos", x["caminho"]) for x in g if x["onde"] == "dados-brutos"]
    no_priv = [("chiocca-dados-privados", x["caminho"]) for x in g if x["onde"] != "dados-brutos"]
    linhas = mapa.classifica(no_db + no_priv + [("dados-brutos", sem)], mapa.le()["regras"])
    assert [x["conjunto"] for x in linhas] == [dados.conjunto(u) for u in lista] + ["cadastro"]


def test_o_que_tem_pessoa_so_vai_com_o_privado_e_o_lacre_nao_abre(tmp_path: Path) -> None:
    """Sem o privado, nada com dado de pessoa é baixado; a DFP de 2024 vai para o privado sem ser aberta (sem versão
    sem nomes), e a de 2023 ganha a versão sem nomes."""
    db, priv = _dados_brutos(tmp_path / "dados-brutos"), tmp_path / "privados"
    with pytest.raises(SystemExit, match="vai só para o chiocca-dados-privados"):
        dados.baixar(dados.urls()[2:3], db, tmp_path / "uso", baixa=_baixa)
    with pytest.raises(SystemExit, match="vai só para o chiocca-dados-privados"):
        dados.guarda(dados.urls_fre()[0], db, baixa=_baixa, agora=lambda: HORA)
    assert not (tmp_path / "uso").exists() and (db / "manifesto.csv").read_text(encoding="utf-8").count("\n") == 1
    assert [n for n in ("dfp_cia_aberta_2023.zip", "fca_cia_aberta_2023.zip", "cad_cia_aberta.csv")
            if dados.tem_versao_sem_nomes(n)] == ["dfp_cia_aberta_2023.zip", "fca_cia_aberta_2023.zip",
                                                  "cad_cia_aberta.csv"]  # fmt: skip
    assert not [n for n in ("dfp_cia_aberta_2024.zip", "fca_cia_aberta_2024.zip", "fre_cia_aberta_2020.zip",
                            "ipe_cia_aberta_2020.zip", "fca_cia_aberta.zip", "meta_cad_cia_aberta.txt")
                if dados.tem_versao_sem_nomes(n)]  # fmt: skip
    url = next(u for u in dados.urls() if u.endswith("dfp_cia_aberta_2024.zip"))
    abertos = []
    original = dados.sem_nomes.gerar

    def gerar_registrando(o: Path, d: Path) -> dict[str, object]:
        abertos.append(o)
        return original(o, d)

    dados.sem_nomes.gerar = gerar_registrando  # type: ignore[assignment]
    try:
        g = dados.guarda(url, db, baixa=_baixa, agora=lambda: HORA, privados=priv)
    finally:
        dados.sem_nomes.gerar = original  # type: ignore[assignment]
    assert g["onde"] == "chiocca-dados-privados" and "sem_nomes" not in g and abertos == []
    assert (priv / g["caminho"]).exists() and not (db / g["caminho"]).exists()


def _itr(assinatura: str) -> bytes:
    """Um zip sintético do ITR: uma tabela de contas e a do relatório do auditor, com um nome inventado."""
    parecer = "CNPJ_CIA;DT_REFER;VERSAO;DENOM_CIA;TP_RELAT_ESP;TP_PARECER_DECL;NUM_ITEM_PARECER_DECL;TXT_PARECER_DECL"
    contas = ["CNPJ_CIA;CD_CONTA;DS_CONTA;VL_CONTA;ST_CONTA_FIXA", "1;2.03;Patrimonio;10;S", "1;2.02.09;AFAC X;3;N"]
    membros = {"itr_cia_aberta_BPP_con_2023.csv": "\r\n".join(contas) + "\r\n",
               "itr_cia_aberta_parecer_2023.csv": f"{parecer}\r\n1;2023-03-31;1;CIA;x;y;1;{assinatura}\r\n",
               }  # fmt: skip
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
        for nome, texto in membros.items():
            z.writestr(zipfile.ZipInfo(nome, date_time=(2024, 5, 6, 7, 8, 10)), texto.encode("latin1"))
    return b.getvalue()


def test_o_itr_vai_de_2011_a_2023_com_o_original_no_privado_e_a_versao_sem_nomes_no_publico(tmp_path: Path) -> None:
    """Decisão de Roberto de 25/12/2026 (item 5): só os exercícios dentro do lacre; o de 2024 em diante nem é pedido."""
    nomes = [u.rsplit("/", 1)[1] for u in dados.urls_itr()]
    assert nomes == [f"itr_cia_aberta_{a}.zip" for a in range(2011, 2024)]
    assert dados.tem_versao_sem_nomes("itr_cia_aberta_2023.zip")
    assert not dados.tem_versao_sem_nomes("itr_cia_aberta_2024.zip")
    db, priv = _dados_brutos(tmp_path / "dados-brutos"), tmp_path / "privados"
    bruto = _itr("assinado por PESSOA FICTICIA")
    with pytest.raises(SystemExit, match="vai só para o chiocca-dados-privados"):
        dados.guarda(dados.urls_itr()[-1], db, baixa=lambda u: bruto, agora=lambda: HORA)
    g = dados.guarda(dados.urls_itr()[-1], db, baixa=lambda u: bruto, agora=lambda: HORA, privados=priv)
    assert (g["onde"], g["caminho"]) == (
        "chiocca-dados-privados", "cvm/dados-abertos/itr/2026-12-20/itr_cia_aberta_2023.zip")  # fmt: skip
    assert g["sem_nomes"] == "cvm/sem-nomes/itr/2026-12-20/itr_cia_aberta_2023.zip"
    assert (priv / g["caminho"]).read_bytes() == bruto and not (db / g["caminho"]).exists()
    with zipfile.ZipFile(db / g["sem_nomes"]) as z:
        assert z.read("itr_cia_aberta_parecer_2023.csv").endswith(b";1;CIA;x;y;1;\r\n")
        assert z.read("itr_cia_aberta_BPP_con_2023.csv").endswith(b"1;2.03;Patrimonio;10;S\r\n1;2.02.09;;3;N\r\n")
    onde = [("chiocca-dados-privados", g["caminho"]), ("dados-brutos", g["sem_nomes"])]
    assert [x["conjunto"] for x in mapa.classifica(onde, mapa.le()["regras"])] == ["itr", "itr"]


def test_baixar_so_copia_para_o_uso_depois_de_guardar_tudo(tmp_path: Path) -> None:
    db, uso = _dados_brutos(tmp_path / "dados-brutos"), tmp_path / "uso"
    lista = dados.urls()[:3]

    def falha_no_terceiro(url: str) -> bytes:
        if url == lista[2]:
            raise OSError("sem rede")
        return _baixa(url)

    with pytest.raises(OSError):
        dados.baixar(lista, db, uso, baixa=falha_no_terceiro, agora=lambda: HORA, espera=lambda s: None,
                     privados=tmp_path / "privados")  # fmt: skip
    assert not uso.exists()
    assert len(list(csv.DictReader((db / "manifesto.csv").open(encoding="utf-8", newline="")))) == 2


def test_o_dados_brutos_so_recebe_arquivo_novo(tmp_path: Path) -> None:
    db, priv = _dados_brutos(tmp_path / "dados-brutos"), tmp_path / "privados"
    url = dados.urls()[2]
    dados.guarda(url, db, baixa=_baixa, agora=lambda: HORA, privados=priv)
    with pytest.raises(dados.JaGuardado):
        dados.guarda(url, db, baixa=lambda u: b"outra versao", agora=lambda: HORA, privados=priv)
    assert (priv / "cvm/dados-abertos/cadastro/2026-12-20/cad_cia_aberta.csv").read_bytes() == _baixa(url)
    url = dados.urls()[0]  # o dicionário da DFP, sem dado de pessoa: no dados-brutos
    dados.guarda(url, db, baixa=_baixa, agora=lambda: HORA)
    with pytest.raises(dados.JaGuardado):
        dados.guarda(url, db, baixa=lambda u: b"outra versao", agora=lambda: HORA)
    assert (db / "cvm/dados-abertos/metadados/2026-12-20/meta_dfp_cia_aberta_txt.zip").read_bytes() == _baixa(url)


def test_para_o_uso_confere_o_sha256(tmp_path: Path) -> None:
    db = _dados_brutos(tmp_path / "dados-brutos")
    g = dados.guarda(dados.urls()[0], db, baixa=_baixa, agora=lambda: HORA)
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
