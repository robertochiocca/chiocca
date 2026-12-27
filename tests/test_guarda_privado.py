"""Guarda no privado (mudança d do mapa dos arquivos, decisão de Roberto de 15/12/2026): dados sintéticos, sem rede."""

from __future__ import annotations

import csv
import hashlib
import json
import os
import shutil
import subprocess
from datetime import date, datetime, timedelta, timezone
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


INICIO, FIM = datetime(2026, 12, 14, 15, 16, 58, tzinfo=timezone.utc), datetime(
    2026, 12, 14, 15, 37, 13, tzinfo=timezone.utc
)


def _experimento(raiz: Path, b: bytes, quando: datetime, nome: str = "US-EXP-010-v1") -> Path:
    """Uma tabela do laboratório já rodada e o JSON do experimento com o início e o fim da execução."""
    registro = raiz / gp.RESULTADOS_DO_LABORATORIO / f"{nome}.json"
    registro.parent.mkdir(parents=True, exist_ok=True)
    registro.write_text(json.dumps({"execucao": {"commit": "e60f1e523e3a586bc3f65652459a4fdf2fb93709",
                                                 "inicio": INICIO.isoformat(), "fim": FIM.isoformat()}}),
                        encoding="utf-8")  # fmt: skip
    p = raiz / gp.LABORATORIO / f"{nome}_empresa_anos.csv"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(b)
    os.utime(p, (quando.timestamp(), quando.timestamp()))
    return p


def test_a_tabela_do_laboratorio_ja_rodada_vai_para_a_pasta_do_experimento(tmp_path: Path) -> None:
    raiz, priv = _raiz_com_inventario(tmp_path), _privados(tmp_path)
    b = b"cik,ano,alerta\n1,2020,0\n"
    arquivo = _experimento(raiz, b, FIM + timedelta(seconds=1))  # a tabela é gravada logo depois do fim
    antes = inv_mod.le_inventario(raiz)["itens"]
    item = gp.guarda_do_laboratorio(arquivo, priv, raiz, hoje=lambda: DIA)
    caminho = "resultados/laboratorio/US-EXP-010-v1/2026-12-14/US-EXP-010-v1_empresa_anos.csv"
    assert (priv / caminho).read_bytes() == b
    [linha] = _csv(priv / "resultados/laboratorio/US-EXP-010-v1/manifesto.csv")
    assert linha["arquivo"] == "US-EXP-010-v1_empresa_anos.csv" and linha["sha256"] == _sha(b)
    assert linha["gravado_em_utc"] == "2026-12-14T15:37:14Z" and linha["bytes"] == str(len(b))
    assert linha["origem"].startswith("resultados/laboratorio/US-EXP-010-v1_empresa_anos.csv, da execução registrada")
    assert "commit e60f1e5" in linha["origem"]
    depois = inv_mod.le_inventario(raiz)["itens"]
    assert [i for i in depois if i != item] == antes
    assert item["situacao"] == gp.PRIVADOS and item["arquivo"] == caminho and item["tipo"] == "gerado"
    assert "US-EXP-010 v1" in item["afeta"]["pt"] and "2026-12-20" in item["afeta"]["en"]
    assert [x["conjunto"] for x in mapa.classifica([(gp.PRIVADOS, caminho)], mapa.le()["regras"])] == [
        "resultados-guardados"]  # fmt: skip
    # de novo: o SHA-256 já está no inventário como guardado, e a guarda recusa antes de copiar
    with pytest.raises(SystemExit, match="já está no inventário"):
        gp.guarda_do_laboratorio(arquivo, priv, raiz, hoje=lambda: DIA)


def test_a_linha_so_no_ambiente_do_inventario_passa_a_guardada_no_privado(tmp_path: Path) -> None:
    raiz, priv = _raiz_com_inventario(tmp_path), _privados(tmp_path)
    b = b"cik,ano,c1\n1,2020,0.5\n"
    arquivo = _experimento(raiz, b, INICIO + timedelta(minutes=5), nome="US-EXP-008-v1")
    inv = inv_mod.le_inventario(raiz)
    velho = {"sha256": _sha(b), "citado_em": [], "situacao": "so-no-ambiente", "tipo": "gerado",
             "arquivo": "resultados/laboratorio/US-EXP-008-v1_empresa_anos.csv", "baixado_em": "",
             "afeta": {"pt": "Só no ambiente.", "en": "Only in the environment."}}  # fmt: skip
    inv["itens"] = sorted([*inv["itens"], velho], key=lambda i: str(i["sha256"]))
    (raiz / inv_mod.JSON).write_text(json.dumps(inv, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    item = gp.guarda_do_laboratorio(arquivo, priv, raiz, hoje=lambda: DIA)
    depois = inv_mod.le_inventario(raiz)["itens"]
    assert [i for i in depois if i["sha256"] == _sha(b)] == [item] and item["situacao"] == gp.PRIVADOS
    assert len(depois) == len(inv["itens"])


def test_a_guarda_do_laboratorio_recusa_fora_da_execucao_sem_registro_e_sha_de_outra_linha(tmp_path: Path) -> None:
    raiz, priv = _raiz_com_inventario(tmp_path), _privados(tmp_path)
    fora = _experimento(raiz, b"a\n", FIM + timedelta(seconds=gp.SEGUNDOS_DEPOIS_DO_FIM + 1))
    with pytest.raises(SystemExit, match="fora da execução registrada"):
        gp.guarda_do_laboratorio(fora, priv, raiz, hoje=lambda: DIA)
    antes = _experimento(raiz, b"a\n", INICIO - timedelta(seconds=1))
    with pytest.raises(SystemExit, match="fora da execução registrada"):
        gp.guarda_do_laboratorio(antes, priv, raiz, hoje=lambda: DIA)
    (raiz / gp.RESULTADOS_DO_LABORATORIO / "US-EXP-010-v1.json").unlink()
    os.utime(antes, (FIM.timestamp(), FIM.timestamp()))
    with pytest.raises(SystemExit, match="não tem resultado registrado"):
        gp.guarda_do_laboratorio(antes, priv, raiz, hoje=lambda: DIA)
    for nome in ("BR-EXP-001-v1_empresa_anos.csv", "US-EXP-010-v1_outra.csv"):
        (raiz / gp.LABORATORIO / nome).write_bytes(b"a\n")
        with pytest.raises(SystemExit, match="não é tabela por empresa-ano"):
            gp.guarda_do_laboratorio(raiz / gp.LABORATORIO / nome, priv, raiz, hoje=lambda: DIA)
    outra_pasta = raiz / "resultados" / "US-EXP-010-v1_empresa_anos.csv"
    outra_pasta.write_bytes(b"a\n")
    with pytest.raises(SystemExit, match="não é tabela por empresa-ano"):
        gp.guarda_do_laboratorio(outra_pasta, priv, raiz, hoje=lambda: DIA)
    # o SHA-256 já no inventário guardado em outro lugar
    ja = inv_mod.le_inventario(raiz)["itens"][0]
    b = b"guardado\n"
    arquivo = _experimento(raiz, b, FIM)
    inv = inv_mod.le_inventario(raiz)
    inv["itens"] = sorted([*inv["itens"], {**ja, "sha256": _sha(b)}], key=lambda i: str(i["sha256"]))
    (raiz / inv_mod.JSON).write_text(json.dumps(inv, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="outra situação ou outro arquivo"):
        gp.guarda_do_laboratorio(arquivo, priv, raiz, hoje=lambda: DIA)
    assert not (priv / "resultados").exists()


def test_as_tabelas_do_laboratorio_dos_eua_estao_guardadas_no_privado_desde_a_mudanca_f() -> None:
    """As tabelas por empresa-ano dos experimentos dos EUA estão no inventário como guardadas no privado, na pasta do
    experimento e da data da execução registrada: as 8 rodadas até 14/12/2026 e a do US-EXP-011, de 27/12/2026."""
    itens = inv_mod.le_inventario(inv_mod.RAIZ)["itens"]
    guardadas = {i["arquivo"] for i in itens if i["arquivo"].startswith(f"{gp.LABORATORIO}/")}
    feitos = sorted(p.stem for p in (inv_mod.RAIZ / gp.RESULTADOS_DO_LABORATORIO).glob("*.json")
                    if gp.TABELA_DO_LABORATORIO.fullmatch(f"{p.stem}_empresa_anos.csv"))  # fmt: skip
    assert len(feitos) == 9
    for exp in feitos:
        execucao = json.loads((inv_mod.RAIZ / gp.RESULTADOS_DO_LABORATORIO / f"{exp}.json").read_text("utf-8"))
        dia = execucao["execucao"]["fim"][:10]
        assert f"{gp.LABORATORIO}/{exp}/{dia}/{exp}_empresa_anos.csv" in guardadas, exp
    assert not [i for i in itens if i["situacao"] == "so-no-ambiente" and i["arquivo"].startswith(gp.LABORATORIO)]


# ----------------------------------------------------------------------------------------------------------------------
# A exceção única de 21/12/2026


EXCECAO = date(2026, 12, 21)


def _gerado(raiz: Path, caminho: str, b: bytes, quando: datetime) -> Path:
    p = raiz / caminho
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(b)
    os.utime(p, (quando.timestamp(), quando.timestamp()))
    return p


def _raiz_da_excecao(tmp_path: Path, gerados: dict[str, bytes], citados: dict[str, str]) -> Path:
    """O inventário com os gerados declarados só no ambiente, como estavam antes de 21/12/2026, e o resultado do
    BR-EXP-001 com o SHA-256 que ele cita de cada arquivo da base."""
    raiz = _raiz_com_inventario(tmp_path)
    inv = inv_mod.le_inventario(raiz)
    afeta = {"pt": "Gerado.", "en": "Generated."}
    novos = [{"sha256": _sha(b), "citado_em": [], "situacao": "so-no-ambiente", "tipo": "gerado", "arquivo": c,
              "baixado_em": "", "afeta": afeta} for c, b in gerados.items()]  # fmt: skip
    inv["itens"] = sorted([*inv["itens"], *novos], key=lambda i: str(i["sha256"]))
    (raiz / inv_mod.JSON).write_text(json.dumps(inv, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (raiz / gp.RESULTADO_DO_BR_EXP_001).parent.mkdir(parents=True, exist_ok=True)
    (raiz / gp.RESULTADO_DO_BR_EXP_001).write_text(
        json.dumps({"execucao": {"entradas": {"base": {"sha256": citados}}}}), encoding="utf-8"
    )
    return raiz


def test_a_excecao_guarda_a_base_no_privado_e_o_manifesto_sem_valor_no_dados_brutos(tmp_path: Path) -> None:
    base, manifesto = b"cd_cvm,conta,valor\n1,3.01,10\n", b'{"linhas": {"contas": 1}}'
    raiz = _raiz_da_excecao(tmp_path, {"data/base/contas_2010.csv.gz": base,
                                       "data/armazem_mudanca5/manifesto.json": manifesto},
                            {"contas_2010.csv.gz": _sha(base)})  # fmt: skip
    priv, db = _privados(tmp_path), _dados_brutos(tmp_path)
    a = _gerado(raiz, "data/base/contas_2010.csv.gz", base, datetime(2026, 12, 15, 18, 56, 40, tzinfo=timezone.utc))
    b = _gerado(raiz, "data/armazem_mudanca5/manifesto.json", manifesto,
                datetime(2026, 12, 9, 0, 3, 40, tzinfo=timezone.utc))  # fmt: skip
    [item] = gp.guarda_pela_excecao([a], "base", priv, True, raiz, hoje=lambda: EXCECAO)
    caminho = "resultados/base/2026-12-15/contas_2010.csv.gz"
    assert (priv / caminho).read_bytes() == base
    [linha] = _csv(priv / "resultados/base/manifesto.csv")
    assert {k: linha[k] for k in ("arquivo", "origem", "gerado_em_utc", "guardado_em", "bytes", "sha256")} == {
        "arquivo": "contas_2010.csv.gz", "origem": "data/base/contas_2010.csv.gz",
        "gerado_em_utc": "2026-12-15T18:56:40Z", "guardado_em": "2026-12-21", "bytes": str(len(base)),
        "sha256": _sha(base)}  # fmt: skip
    assert item["situacao"] == gp.PRIVADOS and item["arquivo"] == caminho
    assert item["excecao"] == {"gerado_em": "2026-12-15", "guardado_em": "2026-12-21"}
    assert "exceção única" in item["afeta"]["pt"] and "one-off exception" in item["afeta"]["en"]
    # sem valor por companhia: no dados-brutos, com a linha no manifesto da raiz
    [outro] = gp.guarda_pela_excecao([b], "armazem-mudanca5", db, False, raiz, hoje=lambda: EXCECAO)
    caminho_db = "gerados/armazem-mudanca5/2026-12-09/manifesto.json"
    assert (db / caminho_db).read_bytes() == manifesto and outro["situacao"] == "dados-brutos"
    [raiz_db] = _csv(db / "manifesto.csv")
    assert (raiz_db["caminho"], raiz_db["url"], raiz_db["baixado_em_utc"], raiz_db["onde"], raiz_db["sha256"]) == (
        caminho_db,
        "",
        "2026-12-09T00:03:40Z",
        "dados-brutos",
        _sha(manifesto),
    )
    assert "não é download" in raiz_db["fonte_da_hora"]
    # o inventário não tem mais gerado só no ambiente, e o mapa põe cada um na função dele
    itens = inv_mod.le_inventario(raiz)["itens"]
    assert not [i for i in itens if i["situacao"] == "so-no-ambiente"]
    regras = mapa.le()["regras"]
    assert [x["conjunto"] for x in mapa.classifica([(gp.PRIVADOS, caminho)], regras)] == ["gerados-por-companhia"]
    assert [x["conjunto"] for x in mapa.classifica([("dados-brutos", caminho_db)], regras)] == [
        "gerados-sem-valor-por-companhia"]  # fmt: skip


def test_a_excecao_recusa_tudo_se_um_nao_bate(tmp_path: Path) -> None:
    certo, errado, fora = b"certo\n", b"outros bytes\n", b"fora do inventario\n"
    raiz = _raiz_da_excecao(tmp_path, {"data/base/contas_2010.csv.gz": certo, "data/base/contas_2011.csv.gz": errado},
                            {"contas_2010.csv.gz": _sha(certo), "contas_2011.csv.gz": _sha(b"o citado")})  # fmt: skip
    priv = _privados(tmp_path)
    quando = datetime(2026, 12, 15, 18, 0, tzinfo=timezone.utc)
    a = _gerado(raiz, "data/base/contas_2010.csv.gz", certo, quando)
    b = _gerado(raiz, "data/base/contas_2011.csv.gz", errado, quando)
    c = _gerado(raiz, "data/armazem_mudanca5/x.parquet", fora, quando)
    antes = inv_mod.le_inventario(raiz)
    # o SHA-256 da base que não é o citado pelo BR-EXP-001: nada é guardado, nem o arquivo certo
    with pytest.raises(SystemExit, match="não é o citado pelo resultado do BR-EXP-001"):
        gp.guarda_pela_excecao([a, b], "base", priv, True, raiz, hoje=lambda: EXCECAO)
    # o que o inventário não declara gerado e só no ambiente
    with pytest.raises(SystemExit, match="não está no inventário como gerado e só no ambiente"):
        gp.guarda_pela_excecao([a, c], "base", priv, True, raiz, hoje=lambda: EXCECAO)
    with pytest.raises(SystemExit, match="fora do formato"):
        gp.guarda_pela_excecao([a], "Base", priv, True, raiz, hoje=lambda: EXCECAO)
    assert not (priv / "resultados").exists()
    assert inv_mod.le_inventario(raiz) == antes
    # guardado uma vez, a segunda é recusada: o inventário já não o declara só no ambiente, e o destino existe
    gp.guarda_pela_excecao([a], "base", priv, True, raiz, hoje=lambda: EXCECAO)
    with pytest.raises(SystemExit, match="nada foi guardado"):
        gp.guarda_pela_excecao([a], "base", priv, True, raiz, hoje=lambda: EXCECAO)
