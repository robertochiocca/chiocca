"""As empresa-anos americanas do aprendizado do BR-EXP-008: só de 2011 a 2016, pela reserva dos EUA, com as contas do
mapa congelado e o estoque; só com dados inventados."""

from __future__ import annotations

import ast
import json
from pathlib import Path
from typing import Any

import pandas as pd
import pytest

from chiocca.laboratorio import reserva
from chiocca.laboratorio.brasil import indice_de_pesos as ip
from chiocca.laboratorio.eua import para_o_br_exp_008 as eua
from chiocca.laboratorio.eua import us_exp_005 as e5


def _num(adsh: str, tag: str, data: str, valor: float, qtrs: str = "0") -> dict[str, str]:
    return {"adsh": adsh, "tag": tag, "version": "us-gaap/2013", "ddate": data, "qtrs": qtrs, "uom": "USD",
            "segments": "", "coreg": "", "value": str(valor)}  # fmt: skip


def _contas(adsh: str, data: str, **x: float) -> list[dict[str, str]]:
    saldos = {"Assets": 1000, "AccountsPayableCurrent": 100, "AccountsReceivableNetCurrent": 50, "InventoryNet": 100,
              "DebtCurrent": 100, "LongTermDebtNoncurrent": 50, eua.CAIXA: 30}  # fmt: skip
    fluxos = {"Revenues": 100, "CostOfRevenue": 100, "InterestExpense": 0, "NetIncomeLoss": 0,
              "NetCashProvidedByUsedInOperatingActivities": 0}  # fmt: skip
    return [_num(adsh, k, data, x.get(k, v)) for k, v in saldos.items()] + [
        _num(adsh, k, data, x.get(k, v), "4") for k, v in fluxos.items()
    ]


def _tabela(**troca: Any) -> pd.DataFrame:
    linha: dict[str, Any] = {c: 0.0 for c in eua.COLUNAS}
    linha |= {"cd_cvm": 7, "amostra": eua.NF, "avaliada": True, "exercicio": 2013, "positiva": True, "versao": "a-13-1",
              "periodo": 20131231, "data_anterior": 20121231.0, "taxa_media": 0.10, "alavancagem": 0.4}  # fmt: skip
    return pd.DataFrame([{**linha, **troca}])


def test_os_ingredientes_americanos_com_a_taxa_do_estudo_e_sem_o_sexto() -> None:
    """As mesmas contas de tests/test_laboratorio_indice_de_pesos.py, com as tags do 10-K: o custo e os juros são
    positivos no 10-K e negativos no mapa."""
    num = pd.DataFrame(
        _contas("a-13-1", "20121231")
        + _contas("a-13-1", "20131231", AccountsPayableCurrent=150, AccountsReceivableNetCurrent=90, InventoryNet=170,
                  DebtCurrent=150, LongTermDebtNoncurrent=100, Revenues=110, CostOfRevenue=110, InterestExpense=50,
                  NetIncomeLoss=80, NetCashProvidedByUsedInOperatingActivities=10)
    )  # fmt: skip
    t = eua.calcula(eua.do_aprendizado(_tabela()), num)
    (r,) = t.to_dict("records")
    esperado = {"juros": 30, "fornecedores": 40, "recebiveis": 35, "estoques": 20, "resto_do_lucro": 15, "caixa": 0}
    assert {k: round(1000 * r[k], 9) for k in ip.INGREDIENTES} == esperado
    assert r[ip.SETIMO] == pytest.approx(0.03)  # o caixa, 30, é menor que a dívida, 250
    assert (r["codigo"], r["exercicio"], r["alavancagem"], r["acontecimento"], r["com_a_medida"]) == (
        7, 2013, 0.4, True, True)  # fmt: skip
    assert not any(r[f"falta_{k}"] for k in ip.INGREDIENTES)


def test_a_conta_que_falta_no_10k_zera_so_o_ingrediente_dela() -> None:
    linhas = [x for x in _contas("a-13-1", "20121231") + _contas("a-13-1", "20131231") if x["tag"] != "InventoryNet"]
    (r,) = eua.calcula(eua.do_aprendizado(_tabela()), pd.DataFrame(linhas)).to_dict("records")
    assert r["estoques"] == 0 and [k for k in ip.INGREDIENTES if r[f"falta_{k}"]] == ["estoques"]


def test_a_versao_que_nao_foi_lida_para_tudo() -> None:
    """Um 10-K fora dos trimestres pedidos pareceria uma conta que falta: a leitura para."""
    num = pd.DataFrame(_contas("outra", "20131231"))
    with pytest.raises(SystemExit, match="1 versão"):
        eua.calcula(eua.do_aprendizado(_tabela()), num)


def test_so_as_avaliadas_de_2011_a_2016_e_o_desfecho_vazio_e_nao() -> None:
    t = pd.concat([_tabela(exercicio=a, cd_cvm=a) for a in (2011, 2016, 2017, 2024)]
                  + [_tabela(amostra="financeira"), _tabela(avaliada=False), _tabela(positiva=None)])  # fmt: skip
    s = eua.do_aprendizado(t)
    assert s.exercicio.tolist() == [2013, 2011, 2016] and s.positiva.tolist() == [False, True, True]
    assert eua.EXERCICIOS == range(2011, 2017)
    assert (eua.TRIMESTRES[0], eua.TRIMESTRES[-1], len(eua.TRIMESTRES)) == ("2011q1", "2017q2", 26)


def test_a_leitura_so_pela_reserva_e_com_as_contagens_ja_publicadas(monkeypatch: pytest.MonkeyPatch) -> None:
    """A leitura pede à reserva só os trimestres e as versões do aprendizado, e recusa se as empresa-anos, as positivas
    ou as que têm o R2a não forem as dos resultados já publicados."""
    pedidos: dict[str, Any] = {}

    def le_tags(tags: Any, entregas: Any, escolhidos: Any) -> pd.DataFrame:
        pedidos.update(tags=set(tags), entregas=set(entregas), escolhidos=tuple(escolhidos))
        return pd.DataFrame(_contas("a-13-1", "20121231") + _contas("a-13-1", "20131231"))

    def le_tabela(colunas: list[str], usa_desfecho: bool, caminho: Path) -> pd.DataFrame:
        pedidos.update(colunas=colunas, usa_desfecho=usa_desfecho)
        return _tabela()[list(dict.fromkeys(["exercicio", *colunas]))]  # como a reserva, sempre com o exercício

    monkeypatch.setattr(reserva, "le_tabela", le_tabela)
    monkeypatch.setattr(reserva, "le_tags", le_tags)
    monkeypatch.setattr(eua, "origem_da_tabela", lambda: Path("tabela.csv.gz"))
    monkeypatch.setattr(eua, "publicado", lambda: {"2013": {"empresa_anos": 1, "positivas": 1, "r2a": 1}})
    t = eua.le()
    assert len(t) == 1 and pedidos["entregas"] == {"a-13-1"} and pedidos["escolhidos"] == eua.TRIMESTRES
    assert {eua.ESTOQUES, eua.CAIXA, "Assets"} <= pedidos["tags"]
    monkeypatch.setattr(eua, "publicado", lambda: {"2013": {"empresa_anos": 1, "positivas": 0, "r2a": 1}})
    with pytest.raises(SystemExit, match="não são as já publicadas"):
        eua.le()
    sem = eua.le(com_desfecho=False)  # a conferência de antes da ficha: o desfecho nem é lido
    assert not pedidos["usa_desfecho"] and "positiva" not in pedidos["colunas"] and "acontecimento" not in sem
    assert sem.equals(t.drop(columns=["acontecimento"]))
    monkeypatch.setattr(eua, "publicado", lambda: {"2013": {"empresa_anos": 2, "positivas": 1, "r2a": 1}})
    with pytest.raises(SystemExit, match="não são as já publicadas"):
        eua.le(com_desfecho=False)


def test_as_contagens_publicadas_sao_as_do_poder_e_as_do_us_exp_006() -> None:
    p = eua.publicado()
    assert list(p) == [str(a) for a in eua.EXERCICIOS]
    assert p["2016"] == {"empresa_anos": 2447, "positivas": 34, "r2a": 2090}
    assert sum(x["empresa_anos"] for x in p.values()) == 15638


def test_o_modulo_so_le_pela_reserva_e_nao_grava() -> None:
    texto = Path(eua.__file__).read_text(encoding="utf-8")
    nomes = {n.attr for n in ast.walk(ast.parse(texto)) if isinstance(n, ast.Attribute)}
    assert {"le_tabela", "le_tags"} <= nomes and not nomes & {"read_csv", "to_csv", "write_text", "le_fsds"}
    assert e5.universo is eua.e5.universo and json.dumps(sorted(eua.TAGS))
