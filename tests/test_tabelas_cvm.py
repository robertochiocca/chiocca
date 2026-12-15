"""O leitor versionado das tabelas da CVM com o lacre (achado BR-17, decisão de Roberto de 14/12/2026): as linhas de
documento entregue depois de 31/12/2024 saem logo depois de ler, a tabela sem como se ligar à data de entrega é
recusada, e os zips lacrados não são abertos."""

from __future__ import annotations

import zipfile
from pathlib import Path

import pytest

from chiocca.base import RAIZ
from chiocca.v2 import lacre, tabelas_cvm

INDICE = "CNPJ_CIA;DT_REFER;VERSAO;DENOM_CIA;CD_CVM;CATEG_DOC;ID_DOC;DT_RECEB;LINK_DOC"


def _zip(caminho: Path, arquivos: dict[str, str]) -> Path:
    with zipfile.ZipFile(caminho, "w") as z:
        for nome, texto in arquivos.items():
            z.writestr(nome, texto.encode("latin1"))
    return caminho


def _indice(linhas: list[tuple[str, str, int, str, str]]) -> str:
    return "\n".join([INDICE] + [f"{cnpj};{refer};{v};Companhia;1;X;{i};{receb} 10:00:00;"
                                 for cnpj, refer, v, i, receb in linhas]) + "\n"  # fmt: skip


def test_o_lacre_vem_do_produto() -> None:
    assert tabelas_cvm.DATA_MAXIMA == lacre.DATA_REFERENCIA_MAXIMA.isoformat() == "2024-12-31"
    assert tabelas_cvm.ULTIMO_ANO_DO_ARQUIVO == {"dfp": 2023, "itr": 2023, "fre": 2024, "fca": 2024, "ipe": 2024}


@pytest.mark.parametrize("prefixo,ano", [("dfp", 2024), ("itr", 2025), ("fre", 2025), ("fca", 2025), ("ipe", 2026),
                                         ("cad", 2020), ("dfp_x", 2010)])  # fmt: skip
def test_o_zip_lacrado_nao_e_aberto(tmp_path: Path, prefixo: str, ano: int) -> None:
    (tmp_path / f"{prefixo}_cia_aberta_{ano}.zip").write_bytes(b"nao e zip: se fosse aberto, quebraria de outro jeito")
    with pytest.raises(tabelas_cvm.ArquivoLacrado):
        tabelas_cvm.arquivo(prefixo, ano, tmp_path)


def test_as_linhas_entregues_depois_da_data_saem_logo_depois_de_ler(tmp_path: Path) -> None:
    indice = _indice([("A", "2023-12-31", 1, "d1", "2024-05-10"), ("A", "2023-12-31", 2, "d2", "2025-03-01"),
                      ("B", "2023-12-31", 1, "d3", "2024-12-31"), ("C", "2023-12-31", 1, "d4", "2024-06-01"),
                      ("C", "2023-12-31", 1, "d4", "2025-01-02")])  # fmt: skip
    tabela = "\n".join(["CNPJ_Companhia;Versao;ID_Documento;Quantidade_X", "A;1;d1;10", "A;2;d2;999999",
                        "B;1;d3;7", "C;1;d4;999999", "Z;1;d9;999999"]) + "\n"  # fmt: skip
    p = _zip(tmp_path / "fre_cia_aberta_2024.zip",
             {"fre_cia_aberta_2024.csv": indice, "fre_cia_aberta_empregado_posicao_local_2024.csv": tabela,
              "fre_cia_aberta_sem_chave_2024.csv": "CNPJ_Companhia;Quantidade_X\nA;1\n"})  # fmt: skip
    with zipfile.ZipFile(p) as z:
        t = tabelas_cvm.tabela(z, "fre", 2024, "fre_cia_aberta_empregado_posicao_local_2024.csv")
        # d2 depois da data, d4 com uma entrega depois da data (vale a última) e d9 fora do índice: saem
        assert t.to_dict("list") == {"CNPJ_Companhia": ["A", "B"], "Versao": ["1", "1"], "ID_Documento": ["d1", "d3"],
                                     "Quantidade_X": ["10", "7"]}  # fmt: skip
        with pytest.raises(tabelas_cvm.ArquivoLacrado, match="recusada"):
            tabelas_cvm.tabela(z, "fre", 2024, "fre_cia_aberta_sem_chave_2024.csv")
        with pytest.raises(tabelas_cvm.ArquivoLacrado):
            tabelas_cvm.tabela(z, "fre", 2024, "fre_cia_aberta_empregado_posicao_local_2023.csv")
        with pytest.raises(tabelas_cvm.ArquivoLacrado, match="indice"):
            tabelas_cvm.tabela(z, "fre", 2024, "fre_cia_aberta_2024.csv")
        idx = tabelas_cvm.indice(z, "fre", 2024)
        assert idx["entregue_ate_a_data"].tolist() == [True, False, True, True, False]
        assert idx["versao"].tolist() == [1, 2, 1, 1, 1] and idx["receb"].iloc[0] == "2024-05-10"
        assert tabelas_cvm.cabecalho(z, "fre", 2024, "fre_cia_aberta_empregado_posicao_local_2024.csv") == [
            "CNPJ_Companhia", "Versao", "ID_Documento", "Quantidade_X"]  # fmt: skip


def test_as_demonstracoes_sem_id_se_ligam_pelo_cnpj_pela_data_e_pela_versao(tmp_path: Path) -> None:
    indice = _indice([("A", "2023-12-31", 1, "x1", "2024-03-01"), ("A", "2023-12-31", 2, "x2", "2025-02-01"),
                      ("B", "2023-06-30", 1, "x3", "2023-09-20")])  # fmt: skip
    bpa = "\n".join(["CNPJ_CIA;DT_REFER;VERSAO;CD_CONTA;VL_CONTA", "A;2023-12-31;1;1;100", "A;2023-12-31;2;1;999",
                     "B;2023-06-30;1;1;50", "B;2023-06-30;2;1;999"]) + "\n"  # fmt: skip
    p = _zip(tmp_path / "dfp_cia_aberta_2023.zip",
             {"dfp_cia_aberta_2023.csv": indice, "dfp_cia_aberta_BPA_con_2023.csv": bpa})  # fmt: skip
    with zipfile.ZipFile(p) as z:
        t = tabelas_cvm.tabela(z, "dfp", 2023, "dfp_cia_aberta_BPA_con_2023.csv")
    assert t[["CNPJ_CIA", "VERSAO", "VL_CONTA"]].values.tolist() == [["A", "1", "100"], ["B", "1", "50"]]


def test_o_numero_de_empregados_so_le_pelo_leitor() -> None:
    texto = (RAIZ / "chiocca" / "v2" / "funcionarios_fre.py").read_text(encoding="utf-8")
    assert "read_csv" not in texto and "tabelas_cvm.tabela(" in texto and "tabelas_cvm.indice(" in texto


def test_o_achado_br17_esta_nos_dois_registros() -> None:
    for caminho, frases in (
        ("docs/auditoria/registro-de-achados.md",
         ("### BR-17 ·", "É uma quebra de procedimento do lacre.",
          "**Gravidade: BAIXA (decisão de Roberto de 14/12/2026).**",
          "nenhum script, nem de rascunho, lê tabela da CVM com versão fora de um leitor versionado que descarte as"
          " linhas entregues depois de 31/12/2024 logo depois de ler, antes de qualquer conta",
          "toda exploração passa pelos leitores versionados", "`chiocca/v2/tabelas_cvm.py`",
          "Esse ponto foi achado depois da decisão de Roberto de 14/12/2026 sobre a gravidade",
          "fora do texto do relatório daquele dia; Roberto confirmou a gravidade BAIXA também para ele em 14/12/2026",
          "também é BAIXA, confirmada por Roberto em 14/12/2026.")),
        ("docs/en/audit/findings-register.md",
         ("### BR-17 ·", "It is a procedural breach of the seal.",
          "**Severity: LOW (Roberto's decision of 2026-12-14).**",
          "no script, not even a scratch one, reads a CVM table with versions outside a versioned reader that drops the"
          " rows delivered after 2024-12-31 right after reading, before any computation",
          "every exploration goes through the versioned readers", "`chiocca/v2/tabelas_cvm.py`",
          "This point was found after Roberto's decision of 2026-12-14 on the severity",
          "outside the text of that day's report; Roberto confirmed the LOW severity for it too on 2026-12-14",
          "is also LOW, confirmed by Roberto on 2026-12-14.")),
    ):  # fmt: skip
        texto = (RAIZ / caminho).read_text(encoding="utf-8")
        for frase in frases:
            assert frase in texto, (caminho, frase)
