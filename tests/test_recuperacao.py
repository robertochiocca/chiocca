"""A recuperação dos perdidos que não mudam com o tempo (decisão de Roberto de 15/12/2026), com dados sintéticos e sem
rede, e a marca de recuperado no inventário."""

from __future__ import annotations

import io
import zipfile
from pathlib import Path

import pytest

from chiocca import inventario_dados_brutos as inv_mod
from chiocca import recuperacao as rec

CAMPOS = ["CNPJ_Companhia", "Data_Referencia", "Categoria", "Assunto", "Data_Entrega", "Versao", "Link_Download"]


def _indice(linhas: list[list[str]]) -> bytes:
    texto = ";".join(CAMPOS) + "\n" + "".join(";".join(c) + "\n" for c in linhas)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("ipe_cia_aberta_2021.csv", texto.encode("latin1"))
    return buf.getvalue()


def _link(protocolo: str, versao: str) -> str:
    return f"https://exemplo/frmDownloadDocumento.aspx?numProtocolo={protocolo}&numVersao={versao}"


def test_le_do_indice_so_os_protocolos_pedidos_e_nunca_o_assunto() -> None:
    indice = _indice([
        ["1", "2021-01-01", "Fato Relevante", "assunto sintético", "2021-03-01", "1", _link("111", "1")],
        ["1", "2021-01-01", "Fato Relevante", "assunto sintético", "2021-03-02", "2", _link("111", "2")],
        ["2", "2021-01-01", "Comunicado", "outro assunto", "2021-03-03", "1", _link("222", "1")],
    ])  # fmt: skip
    linhas = rec.linhas_do_ipe(indice, ["111"])
    assert [(r["protocolo"], r["versao"]) for r in linhas] == [("111", "1"), ("111", "2")]
    assert all(set(r) == {"protocolo", "versao", "categoria", "data_entrega", "link"} for r in linhas)
    assert rec.escolhe_link(linhas, "111", 2) == _link("111", "2")


def test_escolhe_link_recusa_nenhum_ou_mais_de_um() -> None:
    linhas = [{"protocolo": "111", "versao": "1", "link": "a"}, {"protocolo": "111", "versao": "1", "link": "b"}]
    with pytest.raises(SystemExit, match="tem 2 links"):
        rec.escolhe_link(linhas, "111", 1)
    with pytest.raises(SystemExit, match="tem 0 links"):
        rec.escolhe_link(linhas, "111", 3)


def test_compara_pelo_sha256() -> None:
    alvo = {"sha256": rec._sha(b"abc"), "fonte": "ipe"}
    assert rec.compara(alvo, b"abc", url="u")["bate"] is True
    r = rec.compara(alvo, b"abd")
    assert r["bate"] is False and r["bytes_baixados"] == 3 and r["sha256_baixado"] == rec._sha(b"abd")
    assert "bate" not in rec.compara(alvo, None)


def test_recupera_recusa_pasta_com_arquivos(tmp_path: Path) -> None:
    (tmp_path / "x").write_text("x")
    with pytest.raises(SystemExit, match="não está vazia"):
        rec.recupera(tmp_path)


def test_o_indice_do_ipe_vem_so_do_privado(tmp_path: Path) -> None:
    """O índice do IPE tem dado de pessoa (BR-19): sem o clone do privado, ou com outros bytes, a recuperação para."""
    with pytest.raises(SystemExit, match="fica só no chiocca-dados-privados"):
        rec.recupera(tmp_path / "a")
    p = tmp_path / "privados/cvm/dados-abertos/ipe/2026-11-23/ipe_cia_aberta_2021.zip"
    p.parent.mkdir(parents=True)
    p.write_bytes(b"outro")
    with pytest.raises(SystemExit, match="do privado não é o de 07/11/2026"):
        rec.recupera(tmp_path / "b", privados=tmp_path / "privados")
    assert not (tmp_path / "a").exists() and not (tmp_path / "b").exists()


def _no_privado_desde_22_12(inv: dict) -> dict[str, str]:
    """Caminho no privado -> caminho antigo no dados-brutos, dos originais com dado de pessoa que saíram do branch
    (BR-19, opção A, parte 2): o recuperado em 15/12/2026 fica com a linha antiga e passa a valer a cópia do privado."""
    if not inv_mod.movidos(inv):
        return {}
    return {c["privado"]: c["caminho"] for c in inv["sem_nomes"]["copiados"]}


def test_alvos_e_inventario_contam_a_mesma_recuperacao() -> None:
    """Cada alvo recuperado está marcado no inventário, guardado e fora das exceções; o do EDGAR continua perdido."""
    inv = inv_mod.le_inventario()
    movidos = _no_privado_desde_22_12(inv)
    por_sha = {i["sha256"]: i for i in inv["itens"]}
    assert inv["recuperacao"]["alvos"] == len(rec.ALVOS)
    for a in rec.ALVOS:
        item = por_sha[a["sha256"]]
        if a["fonte"] == "edgar":
            assert item["situacao"] == "perdida" and a["sha256"] in inv["excecoes"]
            e = inv["recuperacao"]["edgar"]
            assert e["sha256"] == a["sha256"] and e["bytes_registrados"] == a["bytes"] != e["bytes_anunciados"]
            continue
        assert item["recuperado_em"] == inv["recuperacao"]["data"]
        assert a["sha256"] not in inv["excecoes"]
        privado = item["guardado_em"].endswith(".pdf") or item["guardado_em"] in movidos
        assert item["situacao"] == ("chiocca-dados-privados" if privado else "dados-brutos")
    recuperados = {i["sha256"] for i in inv["itens"] if i.get("recuperado_em") == inv["recuperacao"]["data"]}
    assert recuperados == {a["sha256"] for a in rec.ALVOS if a["fonte"] != "edgar"}


def test_os_recuperados_estao_no_manifesto_do_dados_brutos_com_a_nota() -> None:
    inv = inv_mod.le_inventario()
    linhas: dict[str, list[dict[str, str]]] = {}
    for x in inv_mod.manifesto_dados_brutos():
        linhas.setdefault(x["sha256"], []).append(x)
    guardado = inv_mod.guardados()
    movidos = _no_privado_desde_22_12(inv)
    for i in inv["itens"]:
        if not i.get("recuperado_em"):
            continue
        if i["guardado_em"] in movidos:  # recuperado no dados-brutos; desde 22/12/2026, só no privado (BR-19)
            antigo = movidos[i["guardado_em"]]
            [r] = [x for x in linhas[i["sha256"]] if x["caminho"] == antigo and x["onde"] == "dados-brutos"]
            assert r["nota"].startswith("recuperado") and r["baixado_em_utc"].startswith(i["recuperado_em"])
            assert any(x["onde"] == f"chiocca-dados-privados: {i['guardado_em']}" for x in linhas[i["sha256"]])
            assert i["situacao"] == guardado[i["sha256"]] == "chiocca-dados-privados"
            continue
        # o mesmo SHA-256 pode estar guardado para dois documentos; a linha do item é a do caminho dele
        [r] = [x for x in linhas[i["sha256"]] if i["guardado_em"] in (x["caminho"], x["onde"].split(": ")[-1])]
        assert r["nota"].startswith("recuperado") and r["baixado_em_utc"].startswith(i["recuperado_em"])
        if i["situacao"] == "dados-brutos":
            assert r["caminho"] == i["guardado_em"] and r["onde"] == "dados-brutos"
        else:
            assert r["caminho"] == "" and r["onde"] == f"chiocca-dados-privados: {i['guardado_em']}"
        assert guardado[i["sha256"]] == i["situacao"]


# ----------------------------------------------------------------------------------------------------------------------
# A guarda do que bate, nas pastas de conjunto (mudança e do mapa dos arquivos)


def _recuperados(pasta: Path) -> list[dict]:
    import hashlib

    arquivos = {"ipe_1.pdf": b"%PDF-ipe", "enet_documentos/9/notas.pdf": b"%PDF-notas",
                "enet_documentos/9/relatorio.txt": "Relatório".encode()}  # fmt: skip
    for nome, b in arquivos.items():
        (pasta / nome).parent.mkdir(parents=True, exist_ok=True)
        (pasta / nome).write_bytes(b)

    def sha(nome: str) -> str:
        return hashlib.sha256(arquivos[nome]).hexdigest()

    quando = "2026-12-20T11:43:24Z"
    return [
        {"fonte": "ipe", "nome": "ipe_1.pdf", "arquivo": "ipe_1.pdf", "sha256": sha("ipe_1.pdf"), "bate": True,
         "url": "https://exemplo/ipe", "baixado_em_utc": quando},
        {"fonte": "enet_notas", "num_doc": "9", "arquivo": "enet_documentos/9/notas.pdf", "bate": True,
         "sha256": sha("enet_documentos/9/notas.pdf"), "url": "https://exemplo/notas", "baixado_em_utc": quando},
        {"fonte": "enet_relatorio", "num_doc": "9", "arquivo": "enet_documentos/9/relatorio.txt", "bate": True,
         "sha256": sha("enet_documentos/9/relatorio.txt"), "url": "https://exemplo/rel", "baixado_em_utc": quando},
        {"fonte": "ipe", "nome": "ipe_2.pdf", "arquivo": "ipe_2.pdf", "sha256": "0" * 64, "bate": False,
         "url": "https://exemplo/ipe2", "baixado_em_utc": quando},
        {"fonte": "edgar", "sha256": "1" * 64, "bate": None},
    ]  # fmt: skip


def _repositorios(tmp_path: Path) -> tuple[Path, Path]:
    from chiocca.enet_guardado import COLUNAS_DADOS_BRUTOS

    db, priv = tmp_path / "dados-brutos", tmp_path / "privados"
    db.mkdir()
    priv.mkdir()
    (db / "manifesto.csv").write_text(",".join(COLUNAS_DADOS_BRUTOS) + "\n", encoding="utf-8")
    return db, priv


def test_o_que_bate_vai_para_as_pastas_de_conjunto_no_mesmo_dia(tmp_path: Path) -> None:
    import csv

    from chiocca import mapa_dos_arquivos as mapa

    pasta = tmp_path / "rec"
    resultados = _recuperados(pasta)
    db, priv = _repositorios(tmp_path)
    linhas = rec.guarda_recuperados(resultados, pasta, db, priv, hoje="2026-12-20")
    ipe = "cvm/ipe-documentos/2026-12-20/ipe_1.pdf"
    notas = "cvm/enet-documentos/2026-12-20/enet_9_notas.pdf"
    texto = "cvm/enet-textos/2026-12-20/enet_9_relatorio.txt"  # tem o nome do auditor: só no privado (BR-19)
    assert (priv / ipe).read_bytes() == b"%PDF-ipe" and (priv / notas).read_bytes() == b"%PDF-notas"
    assert (priv / texto).read_text(encoding="utf-8") == "Relatório" and not (db / "cvm").exists()
    assert not (priv / "cvm/ipe-documentos/2026-12-20/ipe_2.pdf").exists()  # o que não bate continua perdido
    assert [x["onde"] for x in linhas] == [f"chiocca-dados-privados: {ipe}", f"chiocca-dados-privados: {notas}",
                                           f"chiocca-dados-privados: {texto}"]  # fmt: skip
    assert [x["caminho"] for x in linhas] == ["", "", ""]
    with (db / "manifesto.csv").open(encoding="utf-8", newline="") as f:
        assert [r["sha256"] for r in csv.DictReader(f)] == [r["sha256"] for r in resultados[:3]]
    for repositorio, pasta_do_conjunto, arquivo in ((priv, "cvm/ipe-documentos", "ipe_1.pdf"),
                                                     (priv, "cvm/enet-documentos", "enet_9_notas.pdf"),
                                                     (priv, "cvm/enet-textos", "enet_9_relatorio.txt")):  # fmt: skip
        with (repositorio / pasta_do_conjunto / "manifesto.csv").open(encoding="utf-8", newline="") as f:
            assert [r["arquivo"] for r in csv.DictReader(f)] == [arquivo]
    regras = mapa.le()["regras"]
    achados = mapa.classifica([("chiocca-dados-privados", ipe), ("chiocca-dados-privados", notas),
                               ("chiocca-dados-privados", texto)], regras)  # fmt: skip
    assert [x["conjunto"] for x in achados] == ["ipe-documentos", "enet-documentos", "enet-textos"]


def test_a_guarda_dos_recuperados_recusa_outro_dia_e_bytes_trocados_sem_gravar_nada(tmp_path: Path) -> None:
    pasta = tmp_path / "rec"
    resultados = _recuperados(pasta)
    db, priv = _repositorios(tmp_path)
    with pytest.raises(SystemExit, match="mesmo dia do download"):
        rec.guarda_recuperados(resultados, pasta, db, priv, hoje="2026-12-21")
    (pasta / "enet_documentos/9/notas.pdf").write_bytes(b"%PDF-outra")
    with pytest.raises(SystemExit, match="SHA-256"):
        rec.guarda_recuperados(resultados, pasta, db, priv, hoje="2026-12-20")
    assert not (priv / "cvm").exists() and not (db / "cvm").exists()
    assert (db / "manifesto.csv").read_text(encoding="utf-8").count("\n") == 1


# ----------------------------------------------------------------------------------------------------------------------
# Os documentos do leitor (decisão de Roberto de 21/12/2026): a lista da demonstração do gh-pages e um download só


def _demo(pasta: Path, docs: dict[str, tuple[str, str]]) -> Path:
    """Uma demonstração sintética: cada investigação (PT e EN) com a leitura documental de um documento."""
    import json

    demo = pasta / "demo"
    for i, (num, (notas, relatorio)) in enumerate(docs.items()):
        doc = {"num_doc": num, "notas": {"sha256": notas}, "relatorio": {"sha256": relatorio}}
        for lingua in ("pt", "en"):
            arq = demo / "investigacoes" / f"cia{i}" / "2022" / "v1" / f"{lingua}.json"
            arq.parent.mkdir(parents=True, exist_ok=True)
            arq.write_text(json.dumps({"leitura_documental": {"documento": doc}}), encoding="utf-8")
    sem = demo / "investigacoes" / "sem" / "2022" / "v1" / "pt.json"
    sem.parent.mkdir(parents=True)
    sem.write_text(json.dumps({"leitura_documental": None}), encoding="utf-8")
    return demo


def test_a_lista_da_demonstracao_tem_cada_documento_uma_vez_por_tipo(tmp_path: Path) -> None:
    demo = _demo(tmp_path, {"10": ("a" * 64, "b" * 64), "9": ("c" * 64, "d" * 64)})
    assert rec.lista_da_demonstracao(demo) == [
        {"num_doc": "9", "tipo": "notas", "sha256": "c" * 64},
        {"num_doc": "9", "tipo": "relatorio", "sha256": "d" * 64},
        {"num_doc": "10", "tipo": "notas", "sha256": "a" * 64},
        {"num_doc": "10", "tipo": "relatorio", "sha256": "b" * 64},
    ]


def test_a_lista_da_demonstracao_recusa_dois_sha256_para_o_mesmo_documento(tmp_path: Path) -> None:
    import json

    demo = _demo(tmp_path, {"9": ("c" * 64, "d" * 64)})
    outro = demo / "investigacoes" / "cia0" / "2022" / "v1" / "en.json"
    doc = {"num_doc": "9", "notas": {"sha256": "e" * 64}, "relatorio": {"sha256": "d" * 64}}
    outro.write_text(json.dumps({"leitura_documental": {"documento": doc}}), encoding="utf-8")
    with pytest.raises(SystemExit, match="dois SHA-256 para o documento 9"):
        rec.lista_da_demonstracao(demo)


def test_recupera_leitor_baixa_pelas_funcoes_do_leitor_e_compara_cada_sha256(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import hashlib
    import json

    from chiocca.v2.leitor import enet_documentos

    pdf, texto = b"%PDF-notas do 9", "Relatório do auditor do 9"
    demo = _demo(tmp_path, {"9": (hashlib.sha256(pdf).hexdigest(), "0" * 64), "10": ("a" * 64, "b" * 64),
                            "11": ("c" * 64, "d" * 64)})  # fmt: skip
    chamadas: list[tuple[str, str]] = []
    quando = "2026-12-21T12:00:00Z"

    def grava(pasta: Path, num: str, nome: str, dados: bytes) -> dict:
        (pasta / num).mkdir(parents=True, exist_ok=True)
        (pasta / num / nome).write_bytes(dados)
        return {"arquivo": nome, "url": f"https://exemplo/{num}/{nome}", "baixado_em_utc": quando}

    def notas(num: str, pasta: Path) -> tuple[bytes | None, dict]:
        chamadas.append((num, "notas"))
        if num == "10":
            raise enet_documentos.FalhaDocumento("PDF sem páginas")
        return (None, {"sem_conteudo": True}) if num == "11" else (pdf, grava(pasta, num, "notas.pdf", pdf))

    def relatorio(num: str, pasta: Path) -> tuple[str | None, dict]:
        chamadas.append((num, "relatorio"))
        return texto, grava(pasta, num, "relatorio.txt", texto.encode())

    monkeypatch.setattr(enet_documentos, "notas", notas)
    monkeypatch.setattr(enet_documentos, "relatorio_do_auditor", relatorio)
    pasta = tmp_path / "rec"
    out = rec.recupera_leitor(pasta, demo)
    assert chamadas == [(n, t) for n in ("9", "10", "11") for t in ("notas", "relatorio")]  # um download de cada
    por = {(r["num_doc"], r["tipo"]): r for r in out}
    assert por[("9", "notas")]["bate"] is True and por[("9", "notas")]["fonte"] == "enet_notas"
    assert por[("9", "notas")]["arquivo"] == "enet_documentos/9/notas.pdf"
    assert por[("9", "relatorio")]["bate"] is False  # o texto baixado não tem o SHA-256 da lista
    assert por[("10", "notas")]["bate"] is False
    assert "falha no download" in por[("10", "notas")]["motivo"]
    assert por[("11", "notas")]["motivo"] == "o ENET não tem o grupo"
    assert json.loads((pasta / "recuperacao.json").read_text(encoding="utf-8")) == out
    with pytest.raises(SystemExit, match="não está vazia"):
        rec.recupera_leitor(pasta, demo)
    # uma execução interrompida: só o cache do leitor na pasta; retoma, e as funções do leitor reaproveitam o cache
    (pasta / "recuperacao.json").unlink()
    chamadas.clear()
    assert rec.recupera_leitor(pasta, demo) == out
    assert len(chamadas) == 6


def test_o_que_ja_esta_no_manifesto_do_dados_brutos_nao_e_guardado_de_novo(tmp_path: Path) -> None:
    import csv

    from chiocca.enet_guardado import COLUNAS_DADOS_BRUTOS

    db, _ = _repositorios(tmp_path)
    with (db / "manifesto.csv").open("a", encoding="utf-8", newline="") as f:
        csv.DictWriter(f, COLUNAS_DADOS_BRUTOS).writerow({c: "" for c in COLUNAS_DADOS_BRUTOS} | {"sha256": "a" * 64})
    assert rec.ja_guardados(db) == {"a" * 64}
