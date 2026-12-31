"""A versão que era pública no corte, achada entre as cópias guardadas (rascunho dos dois braços, seção 4). Só com
arquivos inventados."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd
import pytest

from chiocca import base
from chiocca.corte import data_corte
from chiocca.cvm import Fontes
from chiocca.dois_bracos import copias
from chiocca.v2 import dados_novos
from tests import fixtures_cvm as fx
from tests import fixtures_dois_bracos as fd

FIM = "2026-12-31"
DEPOIS = date(2027, 5, 4)


def _dfp(g: fd.Guardados, dia: str, versoes: list[tuple[str, int, str, int, float]], refeita: str = "") -> Path:
    """Uma cópia da DFP de 2026 com as versões dadas (companhia, versão, entrega, documento, ativo): como na CVM, o
    índice traz todas, e os números, só a última de cada companhia."""
    pasta = g.pasta("dfp", dia)
    ultima = {cd: v for cd, v, *_ in sorted(versoes)}
    linhas = [x for cd, v, _, _, ativo in versoes if v == ultima[cd] for x in fx.bpa(cd, FIM, v, ativo)]
    fx.escreve_dfp(pasta, 2026, [fx.doc(cd, FIM, v, r, n) for cd, v, r, n, _ in versoes], {"BPA_con": linhas})
    return g.anota("dfp", dia, "dfp_cia_aberta_2026.zip", refeita)


def _fontes(g: fd.Guardados, tmp: Path) -> copias.FontesDoCorte:
    dfp = copias.guardadas(g.dados_brutos, g.privados, "dfp", 2026, DEPOIS)
    return copias.FontesDoCorte({("dfp", 2026): dfp}, tmp / "enet")


def _ativo(f: Fontes, cd: str) -> tuple[str, int | None, float | None]:
    lt = base.como_era(f, cd, 2026)
    v = lt.valores().get(("BPA", "1"))
    return lt.status, lt.versao, None if v is None else v / 1000


# ---- quais cópias ----


def test_as_copias_vem_do_manifesto_da_mais_antiga_para_a_mais_nova_e_so_ate_o_dia(tmp_path: Path) -> None:
    g = fd.Guardados(tmp_path)
    for dia in ("2027-05-02", "2027-04-10", "2027-05-10"):
        _dfp(g, dia, [("100", 1, "2027-03-10", 1, 50)])
    g.no_dados_brutos("cvm/sem-nomes/dfp/2027-04-11/dfp_cia_aberta_2026.zip", b"outra coisa")
    c = copias.guardadas(g.dados_brutos, g.privados, "dfp", 2026, DEPOIS)
    assert [x.guardada_em.isoformat() for x in c] == ["2027-04-10", "2027-05-02"]
    assert c[0].nome == "dfp/2027-04-10/dfp_cia_aberta_2026.zip"
    assert copias.guardadas(g.dados_brutos, g.privados, "dfp", 2025, DEPOIS) == ()


def test_uma_copia_com_outro_sha_nao_e_aberta(tmp_path: Path) -> None:
    g = fd.Guardados(tmp_path)
    p = _dfp(g, "2027-05-02", [("100", 1, "2027-03-10", 1, 50)])
    p.write_bytes(b"mudou")
    with pytest.raises(SystemExit, match="não tem o SHA-256 do manifesto"):
        _fontes(g, tmp_path).indice_dfp(2026)


def test_a_data_em_que_a_cvm_refez_o_arquivo_vem_de_dentro_dele(tmp_path: Path) -> None:
    g = fd.Guardados(tmp_path)
    _dfp(g, "2027-04-30", [("100", 1, "2027-03-10", 1, 50)], refeita="2027-04-25")
    _dfp(g, "2027-05-02", [("100", 1, "2027-03-10", 1, 50)], refeita="2027-05-02")
    c = copias.guardadas(g.dados_brutos, g.privados, "dfp", 2026, DEPOIS)
    assert [copias.refeita_em(x) for x in c] == [date(2027, 4, 25), date(2027, 5, 2)]
    copias.confere_que_cobre(c, date(2027, 4, 30))
    with pytest.raises(SystemExit, match="refeita depois do corte"):
        copias.confere_que_cobre(c[:1], date(2027, 4, 30))
    with pytest.raises(SystemExit, match="refeita depois do corte"):
        copias.confere_que_cobre((), date(2027, 4, 30))


# ---- a versão do corte ----


def test_quem_entrega_de_novo_depois_do_corte_fica_com_a_versao_do_corte(tmp_path: Path) -> None:
    """A versão 2, de 01/05, apaga a 1 do arquivo da CVM; a cópia do dia do corte ainda traz a 1."""
    g = fd.Guardados(tmp_path)
    _dfp(g, "2027-04-30", [("100", 1, "2027-03-10", 1, 50)])
    _dfp(g, "2027-05-02", [("100", 1, "2027-03-10", 1, 50), ("100", 2, "2027-05-01", 2, 99)])
    assert _ativo(_fontes(g, tmp_path), "100") == (base.OK, 1, 50)


def test_quem_entrega_nos_ultimos_dias_so_aparece_na_copia_refeita_depois_do_corte(tmp_path: Path) -> None:
    g = fd.Guardados(tmp_path)
    _dfp(g, "2027-04-30", [("100", 1, "2027-03-10", 1, 50)])
    _dfp(g, "2027-05-02", [("100", 1, "2027-03-10", 1, 50), ("200", 1, "2027-04-29", 3, 70)])
    f = _fontes(g, tmp_path)
    assert _ativo(f, "200") == (base.OK, 1, 70) and _ativo(f, "100") == (base.OK, 1, 50)


def test_a_versao_perdida_em_todas_as_copias_vem_do_enet_ou_a_companhia_fica_sem_versao(tmp_path: Path) -> None:
    """A versão 2 é de 29/04 e a 3, de 01/05: nenhuma cópia tem a 2 como a última. Vale a 2, e nunca a 1 nem a 3."""
    g = fd.Guardados(tmp_path)
    _dfp(g, "2027-04-30", [("100", 1, "2027-03-10", 1, 50)])
    _dfp(g, "2027-05-02", [("100", 1, "2027-03-10", 1, 50), ("100", 2, "2027-04-29", 2, 60),
                           ("100", 3, "2027-05-01", 3, 99)])  # fmt: skip
    f = _fontes(g, tmp_path)
    assert _ativo(f, "100") == (base.PENDENTE_ENET, 2, None)
    contas = f.contas_abertas(2026)[("100", FIM, "con")]
    assert contas.valor.isna().all() and set(contas.demonstracao) == {"BPA"}  # os números da versão 3 não saem
    fx.escreve_cache_enet(tmp_path / "enet", 2, [("BPA", "ÚLTIMO", "1", "Ativo Total", 60_000.0)])
    assert _ativo(_fontes(g, tmp_path), "100") == (base.OK, 2, 60)


def test_quem_so_entregou_depois_do_corte_fica_fora_e_nenhum_numero_sai(tmp_path: Path) -> None:
    g = fd.Guardados(tmp_path)
    _dfp(g, "2027-05-02", [("100", 1, "2027-05-01", 1, 50)])
    f = _fontes(g, tmp_path)
    assert _ativo(f, "100") == (base.SEM_VERSAO_ATE_CORTE, None, None)
    assert f.contas_abertas(2026)[("100", FIM, "con")].valor.isna().all()


def test_a_primeira_copia_a_partir_do_corte_vale_mais_que_as_de_antes(tmp_path: Path) -> None:
    """A mesma versão em várias cópias: a do dia do corte ou a primeira depois dele; senão, a mais nova de antes."""
    g = fd.Guardados(tmp_path)
    _dfp(g, "2027-04-10", [("100", 1, "2027-03-10", 1, 10), ("200", 1, "2027-03-10", 2, 10)])
    _dfp(g, "2027-04-24", [("100", 1, "2027-03-10", 1, 24), ("200", 1, "2027-03-10", 2, 24)])
    _dfp(g, "2027-05-02", [("100", 1, "2027-03-10", 1, 2), ("200", 1, "2027-03-10", 2, 2),
                           ("200", 2, "2027-05-01", 3, 99)])  # fmt: skip
    _dfp(g, "2027-05-04", [("100", 1, "2027-03-10", 1, 4)])
    f = _fontes(g, tmp_path)
    assert _ativo(f, "100") == (base.OK, 1, 2)
    assert _ativo(f, "200") == (base.OK, 1, 24)


def test_a_mesma_versao_com_duas_datas_vale_pela_mais_tardia(tmp_path: Path) -> None:
    g = fd.Guardados(tmp_path)
    _dfp(g, "2027-04-30", [("100", 1, "2027-03-10", 1, 50)])
    pasta = g.pasta("dfp", "2027-05-02")
    indice = [fx.doc("100", FIM, 1, "2027-03-10", 1), fx.doc("100", FIM, 1, "2027-05-01", 1)]
    fx.escreve_dfp(pasta, 2026, indice, {"BPA_con": fx.bpa("100", FIM, 1, 50)})
    g.anota("dfp", "2027-05-02", "dfp_cia_aberta_2026.zip")
    assert _ativo(_fontes(g, tmp_path), "100")[0] == base.SEM_VERSAO_ATE_CORTE


def test_com_uma_copia_so_e_a_leitura_do_estudo_1(tmp_path: Path) -> None:
    g = fd.Guardados(tmp_path)
    p = _dfp(g, "2027-05-02", [("100", 1, "2027-03-10", 1, 50), ("200", 1, "2027-03-10", 2, 60),
                               ("200", 2, "2027-05-01", 3, 99), ("300", 1, "2027-06-01", 4, 70)])  # fmt: skip
    minhas, dele = _fontes(g, tmp_path), Fontes(p.parent, tmp_path / "enet")
    a = minhas.indice_dfp(2026).sort_values(["cd_cvm", "versao"]).reset_index(drop=True)
    pd.testing.assert_frame_equal(a, dele.indice_dfp(2026).sort_values(["cd_cvm", "versao"]).reset_index(drop=True))
    for cd in ("100", "200", "300"):
        assert _ativo(minhas, cd) == _ativo(dele, cd)


def test_o_fca_e_o_cadastro_vem_da_copia_mais_nova(tmp_path: Path) -> None:
    g = fd.Guardados(tmp_path)
    for dia, setor in (("2027-04-30", "Bancos"), ("2027-05-02", "Energia Elétrica")):
        fx.escreve_fca(g.pasta("fca", dia), 2026, [("100", 1, "2026-05-20", setor)])
        g.anota("fca", dia, "fca_cia_aberta_2026.zip")
        fx.escreve_cadastro(g.pasta("cadastro", dia), [("100", "ATIVO", setor)])
        g.anota("cadastro", dia, "cad_cia_aberta.csv")
    todas = {(c, a): copias.guardadas(g.dados_brutos, g.privados, c, a, DEPOIS)
             for c, a in (("fca", 2026), ("cadastro", None))}  # fmt: skip
    f = copias.FontesDoCorte(todas, tmp_path / "enet")
    assert f.fca(2026).setor.tolist() == ["Energia Elétrica"]
    assert f.cadastro().SETOR_ATIV.tolist() == ["Energia Elétrica"]
    with pytest.raises(SystemExit, match="falta a cópia"):
        f.fca(2027)


# ---- os ITRs ----


def _itr(g: fd.Guardados, dia: str, ano: int, docs: list[tuple[str, str, int, str, float]]) -> Path:
    """Uma cópia do ITR com os documentos dados (companhia, trimestre, versão, entrega, patrimônio)."""
    pasta = g.pasta("itr", dia)
    ultima = {(cd, t): v for cd, t, v, *_ in sorted(docs)}
    linhas = [fd.itr(cd, t, v, 1000, pl, 30, 380, 20) for cd, t, v, _, pl in docs if v == ultima[cd, t]]
    indice = [fx.doc(cd, t, v, r, 10 * k + v) for k, (cd, t, v, r, _) in enumerate(docs)]
    fd.escreve_itr(pasta, ano, indice, fd.junta(*linhas))
    return g.anota("itr", dia, f"itr_cia_aberta_{ano}.zip")


def test_o_quadro_do_itr_e_o_da_comparacao_dos_trimestres(tmp_path: Path) -> None:
    """Num exercício dentro do lacre, o leitor das cópias dá a mesma tabela que `dados_novos.le_itr`."""
    g = fd.Guardados(tmp_path)
    p = _itr(g, "2026-12-25", 2022, [
        ("100", "2022-03-31", 1, "2022-05-10", 400), ("100", "2022-06-30", 1, "2022-08-10", 410),
        ("200", "2022-03-31", 1, "2022-05-10", 90), ("200", "2022-03-31", 2, "2022-07-01", 80),
    ])  # fmt: skip
    c = copias.guardadas(g.dados_brutos, g.privados, "itr", 2022, DEPOIS)
    meu = copias.le_itr(c, lambda cd, fim: date(2030, 1, 1))
    dele = dados_novos.le_itr(2022, p.parent)
    chave = ["cd_cvm", "dt_refer", "tipo"]
    pd.testing.assert_frame_equal(meu[dele.columns].sort_values(chave).reset_index(drop=True),
                                  dele.sort_values(chave).reset_index(drop=True))  # fmt: skip


def test_o_itr_e_o_da_versao_do_corte_e_o_perdido_fica_fora(tmp_path: Path) -> None:
    g = fd.Guardados(tmp_path)
    primeiras = [("100", "2026-03-31", 1, "2026-05-10", 400.0), ("200", "2026-03-31", 1, "2026-05-10", 90.0)]
    _itr(g, "2027-04-30", 2026, primeiras)
    _itr(g, "2028-04-30", 2026, [*primeiras, ("100", "2026-03-31", 2, "2027-08-01", 300),
                                 ("200", "2026-03-31", 2, "2027-04-29", 80),
                                 ("200", "2026-03-31", 3, "2027-05-02", 70)])  # fmt: skip
    c = copias.guardadas(g.dados_brutos, g.privados, "itr", 2026, date(2030, 5, 1))
    corte = data_corte(FIM)
    t = copias.le_itr(c, lambda cd, fim: corte)
    assert t[["cd_cvm", "dt_refer", "receb", "pl", "num_doc"]].to_numpy().tolist() == [
        ["100", "2026-03-31", "2026-05-10", 400_000.0, "1"]
    ]
    # no corte seguinte, vale a versão nova; quem não tem corte pedido nem é olhado
    t = copias.le_itr(c, lambda cd, fim: date(2028, 4, 30) if cd == "100" else None)
    assert t[["cd_cvm", "receb", "pl"]].to_numpy().tolist() == [["100", "2027-08-01", 300_000.0]]


def test_sem_nenhuma_copia_do_itr_a_tabela_sai_vazia_com_as_colunas(tmp_path: Path) -> None:
    t = copias.le_itr((), lambda cd, fim: date(2030, 1, 1))
    assert t.empty and {"cd_cvm", "dt_refer", "tipo", "ativo", "pl", "lucro", "receb", "num_doc"} <= set(t.columns)


# ---- o ENET ----


def test_o_cache_do_enet_vem_das_tabelas_guardadas_com_o_sha_conferido(tmp_path: Path) -> None:
    g = fd.Guardados(tmp_path)
    p = g.tabela_do_enet(2, [("BPA", "ÚLTIMO", "1", "Ativo Total", 60_000.0)], "2027-05-04")
    cache, dia = tmp_path / "cache", date(2027, 5, 4)
    assert copias.traz_do_enet(g.dados_brutos, cache, ["2", "3"], dia) == ["3"]
    assert (cache / "2_con.csv").read_bytes() == p.read_bytes()
    # guardada depois do dia pedido: refazer a lista não pode achar o que não havia quando ela foi feita
    assert copias.traz_do_enet(g.dados_brutos, cache, ["2"], date(2027, 5, 3)) == ["2"]
    p.write_text("mudou", encoding="utf-8")
    with pytest.raises(SystemExit, match="não tem o SHA-256 do manifesto"):
        copias.traz_do_enet(g.dados_brutos, tmp_path / "outro", ["2"], dia)
