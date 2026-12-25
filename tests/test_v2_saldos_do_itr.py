"""Os saldos dos trimestres (BR-EXP-007): as contas do mapa congelado no ITR, na versão guardada, em reais. Só zips
inventados."""

from __future__ import annotations

import zipfile
from collections.abc import Mapping
from pathlib import Path

import pandas as pd
import pytest

from chiocca import variaveis
from chiocca.v2 import dados_novos, tabelas_cvm
from chiocca.v2 import saldos_do_itr as x

CABECALHO = "CNPJ_CIA;DT_REFER;VERSAO;DENOM_CIA;CD_CVM;ESCALA_MOEDA;ORDEM_EXERC;DT_FIM_EXERC;CD_CONTA;DS_CONTA;VL_CONTA"
CONTAS = {"1": 1000, "1.01.01": 100, "1.01.02": 20, "1.01.03": 300, "1.01.04": 77, "2.01.02": 150, "2.01.04": 60,
          "2.02.01": 240, "2.03": 400}  # fmt: skip


def _linhas(cd: str, dt: str, contas: Mapping[str, float], ordem: str = "ÚLTIMO", escala: str = "MIL") -> list[str]:
    return [f"00.{cd};{dt};1;INVENTADA;{cd};{escala};{ordem};{dt};{c};CONTA;{v}" for c, v in contas.items()]


def _zip(pasta: Path, con: list[str], ind: list[str], indice: list[str], ano: int = 2015) -> Path:
    with zipfile.ZipFile(pasta / f"itr_cia_aberta_{ano}.zip", "w") as z:
        cab = "CNPJ_CIA;DT_REFER;VERSAO;DENOM_CIA;CD_CVM;CATEG_DOC;ID_DOC;DT_RECEB;LINK_DOC"
        z.writestr(f"itr_cia_aberta_{ano}.csv", "\n".join([cab, *indice]).encode("latin1"))
        for tipo, linhas in (("con", con), ("ind", ind)):
            for dem, inicio in (("BPA", "1"), ("BPP", "2")):
                da_dem = [i for i in linhas if i.split(";")[8].startswith(inicio)]
                z.writestr(f"itr_cia_aberta_{dem}_{tipo}_{ano}.csv", "\n".join([CABECALHO, *da_dem]).encode("latin1"))
    return pasta


def _doc(cd: str, dt: str, receb: str) -> str:
    return f"00.{cd};{dt};1;INVENTADA;{cd};ITR;9;{receb};http://x"


def test_as_contas_sao_as_do_mapa_congelado() -> None:
    assert set(x.CONTAS) <= set(variaveis.CONTAS)
    assert {variaveis.CONTAS[c][0] for c in x.CONTAS} == {"BPA", "BPP"}


def test_os_saldos_do_trimestre_em_reais_por_tipo(tmp_path: Path) -> None:
    con = _linhas("000012", "2015-06-30", CONTAS) + _linhas("000012", "2015-06-30", {"1": 7}, ordem="PENÚLTIMO")
    ind = _linhas("000012", "2015-06-30", {k: v / 2 for k, v in CONTAS.items()}, escala="UNIDADE")
    t = x.le_saldos(2015, _zip(tmp_path, con, ind, [_doc("000012", "2015-06-30", "2015-08-10")]))
    por = t.set_index("tipo")
    assert set(t.cd_cvm) == {"12"} and set(t.dt_refer) == {"2015-06-30"} and set(t.receb) == {"2015-08-10"}
    assert por.loc["con", "ativo_total"] == 1_000_000.0 and por.loc["ind", "ativo_total"] == 500.0
    assert por.loc["con", ["emprestimos_cp", "emprestimos_lp"]].tolist() == [60_000.0, 240_000.0]
    assert "estoques" not in t and "patrimonio_liquido" not in t  # só as contas das candidatas
    # a mesma leitura da contagem dos dados novos, conta por conta
    with zipfile.ZipFile(tabelas_cvm.arquivo("itr", 2015, tmp_path)) as z:
        for conta in x.CONTAS:
            dem, codigo = variaveis.CONTAS[conta]
            c = dados_novos._conta(z, 2015, dem, "con", codigo)
            assert c[c.ordem == "ÚLTIMO"].valor.tolist() == [por.loc["con", conta]]


def test_a_conta_que_falta_fica_ausente_e_a_repetida_com_outro_valor_tambem(tmp_path: Path) -> None:
    sem = {k: v for k, v in CONTAS.items() if k != "2.01.02"}
    con = _linhas("7", "2015-03-31", sem) + _linhas(
        "7", "2015-03-31", {"1.01.03": 301}
    )  # duas vezes, valores diferentes
    con += _linhas("7", "2015-03-31", {"1.01.01": 100})  # duas vezes, o mesmo valor
    t = x.le_saldos(2015, _zip(tmp_path, con, [], [_doc("7", "2015-03-31", "2015-05-10")]))
    [linha] = t.to_dict("records")
    assert pd.isna(linha["fornecedores"]) and pd.isna(linha["contas_a_receber"])
    assert linha["caixa_equivalentes"] == 100_000.0


def test_o_que_foi_entregue_depois_de_2024_e_o_itr_de_2024_nao_entram(tmp_path: Path) -> None:
    con = _linhas("7", "2023-03-31", CONTAS) + _linhas("8", "2023-03-31", CONTAS)
    indice = [_doc("7", "2023-03-31", "2024-12-31"), _doc("8", "2023-03-31", "2025-01-02")]
    t = x.le_saldos(2023, _zip(tmp_path, con, [], indice, 2023))
    assert t.cd_cvm.tolist() == ["7"]
    with pytest.raises(tabelas_cvm.ArquivoLacrado):
        x.le_saldos(2024, tmp_path)


def test_uma_escala_desconhecida_e_recusada(tmp_path: Path) -> None:
    con = _linhas("7", "2015-03-31", {"1": 5}, escala="MILHÃO")
    with pytest.raises(ValueError, match="escala"):
        x.le_saldos(2015, _zip(tmp_path, con, [], [_doc("7", "2015-03-31", "2015-05-10")]))
