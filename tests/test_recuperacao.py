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


def test_alvos_e_inventario_contam_a_mesma_recuperacao() -> None:
    """Cada alvo recuperado está marcado no inventário, guardado e fora das exceções; o do EDGAR continua perdido."""
    inv = inv_mod.le_inventario()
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
        pdf = item["guardado_em"].endswith(".pdf")
        assert item["situacao"] == ("chiocca-dados-privados" if pdf else "dados-brutos")
    recuperados = {i["sha256"] for i in inv["itens"] if i.get("recuperado_em")}
    assert recuperados == {a["sha256"] for a in rec.ALVOS if a["fonte"] != "edgar"}


def test_os_recuperados_estao_no_manifesto_do_dados_brutos_com_a_nota() -> None:
    inv = inv_mod.le_inventario()
    linhas = {r["sha256"]: r for r in inv_mod.manifesto_dados_brutos()}
    guardado = inv_mod.guardados()
    for i in inv["itens"]:
        if not i.get("recuperado_em"):
            continue
        r = linhas[i["sha256"]]
        assert r["nota"].startswith("recuperado") and r["baixado_em_utc"].startswith(i["recuperado_em"])
        if i["situacao"] == "dados-brutos":
            assert r["caminho"] == i["guardado_em"] and r["onde"] == "dados-brutos"
        else:
            assert r["caminho"] == "" and r["onde"] == f"chiocca-dados-privados: {i['guardado_em']}"
        assert guardado[i["sha256"]] == i["situacao"]
