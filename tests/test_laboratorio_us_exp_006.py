"""O experimento US-EXP-006 v1 do laboratório (ficha aprovada por Roberto em 30/11/2026 com ajustes), com dados
sintéticos: as duas tolerâncias e o caixa restrito, as seis contas do R4, o histórico do R3 e do R5, os 10-Q por
empresa-ano, o R6, as tabelas só de contagens e o documento em PT e EN."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from chiocca.laboratorio import registro, saida
from chiocca.laboratorio.eua import us_exp_006 as e
from tests.test_laboratorio_us_exp_008 import _valores
from tests.test_v2_docs import numeros

T, T1 = "20201231", "20191231"
A = 1_000_000_000.0  # ativo de US$ 1 bilhão: estrita US$ 1 milhão, larga US$ 10 milhões


def test_tolerancias_escritas_antes() -> None:
    assert e.tolerancia(A, "estrita") == 1_000_000 and e.tolerancia(A, "larga") == 10_000_000
    assert e.tolerancia(100_000, "estrita") == 1_000  # o mínimo de US$ 1 mil


def _caixa(t1: float, var: float, sem: float | None, com: float | None = None, com_t1: float | None = None) -> dict:
    v = {(e.CAIXA, T1, "0"): t1, (e.VARIACAO_CAIXA[1], T, "4"): var}
    if sem is not None:
        v[(e.CAIXA, T, "0")] = sem
    if com is not None:
        v[(e.CAIXA_RESTRITO, T, "0")] = com
    if com_t1 is not None:
        v[(e.CAIXA_RESTRITO, T1, "0")] = com_t1
    return v


def test_conferencia_do_caixa_nas_duas_tolerancias_e_o_restrito() -> None:
    assert e.caixa(_caixa(100e6, 50e6, 150.5e6), T, T1, A) == {"estrita": "bate", "larga": "bate"}
    assert e.caixa(_caixa(100e6, 50e6, 155e6), T, T1, A) == {"estrita": "nao_bate", "larga": "bate"}
    # com o restrito nas duas datas, o caixa da DFC começa no restrito; o balanço sem o restrito não bate
    v = _caixa(90e6, 50e6, 120e6, com=150e6, com_t1=100e6)
    assert e.caixa(v, T, T1, A) == {"estrita": "explicada_pelo_restrito", "larga": "explicada_pelo_restrito"}
    assert e.caixa(_caixa(100e6, 50e6, None), T, T1, A) == {"estrita": "falta", "larga": "falta"}
    assert e.caixa(_caixa(100e6, 50e6, 150e6), T, T1, None)["estrita"] == "falta"


def _completo() -> dict:
    v = dict(_valores())
    extra = {
        (e.ESTOQUES, T, "0"): 50.0, (e.ESTOQUES, T1, "0"): 45.0,
        ("IncreaseDecreaseInAccountsReceivable", T, "4"): 20.0, ("IncreaseDecreaseInInventories", T, "4"): 5.0,
        ("IncreaseDecreaseInAccountsPayable", T, "4"): 3.0, (e.CAPEX, T, "4"): 60.0,
        ("ProceedsFromIssuanceOfLongTermDebt", T, "4"): 10.0, ("PaymentsOfDividends", T, "4"): 7.0,
        ("AccountsPayableCurrent", T, "0"): 80.0, ("AccountsPayableCurrent", T1, "0"): 70.0,
        (e.CAIXA, T, "0"): 150.0, (e.CAIXA, T1, "0"): 100.0, (e.VARIACAO_CAIXA[1], T, "4"): 50.0,
    }  # fmt: skip
    return v | extra


def test_componentes_do_ano_com_tudo_e_o_que_falta() -> None:
    v = _completo()
    ok, falta, cx, base = e.componentes_do_ano(v, v, T, T1)
    assert (
        ok["R1"] and ok["R2a"] and ok["R2b"] and ok["R4_estrita"] and ok["R4_larga"] and base["investimento_e_receita"]
    )
    assert cx == {"estrita": "bate", "larga": "bate"} and falta["R1"] == [] and falta["R4"] == []
    sem = {k: x for k, x in v.items() if k[0] not in ("AccountsPayableCurrent", e.CAPEX)}
    ok2, falta2, _, base2 = e.componentes_do_ano(sem, sem, T, T1)
    assert not ok2["R2a"] and "fornecedores_t" in falta2["R2a"] and not base2["investimento_e_receita"]
    assert set(falta2["R4"]) == {"fornecedores", "imobilizado"} and ok2["R4_larga"]  # 4 das 6 contas bastam


def test_historico_dois_dos_tres_anteriores() -> None:
    assert e.tem_historico({2017, 2019}, 2020) and not e.tem_historico({2019}, 2020)
    assert not e.tem_historico({2015, 2016}, 2020)


def test_trimestres_dos_10q_por_empresa_ano() -> None:
    indice = pd.DataFrame(
        {
            "adsh": ["q1", "q2", "q3", "r1", "r2"],
            "cik": ["7", "7", "7", "8", "8"],
            "period": ["20200331", "20200630", "20200930", "20200331", "20200630"],
            "fp": ["Q1", "Q2", "Q3", "Q1", "Q2"],
            "fim_do_exercicio": ["20201231"] * 5,
        }
    )
    num = pd.DataFrame(
        {"adsh": ["q1", "q2", "q3", "r1", "r2"], "tag": ["Revenues"] * 5, "ddate": list(indice.period),
         "qtrs": ["1", "2", "3", "1", "2"]}
    )  # fmt: skip
    ok = e.trimestres_do_ano(indice, num)
    assert ok == {("7", "20201231"): True, ("8", "20201231"): False}  # a 8 não tem o Q3
    nf = pd.DataFrame({"cd_cvm": [7, 7, 8], "periodo": [20210102.0, 20191231.0, 20201231.0]})
    assert e.trimestres_por_empresa_ano(nf, ok) == [True, False, False]  # 52/53 semanas: 2 dias de diferença


def _nf() -> pd.DataFrame:
    linhas = []
    for cik in range(1, 7):
        for ex in range(2011, 2025):
            linhas.append(
                {
                    "cd_cvm": cik,
                    "exercicio": ex,
                    "amostra": "nao_financeira",
                    "avaliada": True,
                    "sic": 2834.0,
                    "versao": f"a-{cik}-{ex}",
                    "periodo": float(f"{ex}1231"),
                    "data_anterior": float(f"{ex - 1}1231"),
                    "mscore": -2.0 if cik % 2 else float("nan"),
                }
            )
    return pd.DataFrame(linhas)


def _mapa_de(nf: pd.DataFrame) -> dict[str, dict]:
    out = {}
    for r in nf.itertuples():
        t, t1 = f"{r.exercicio}1231", f"{r.exercicio - 1}1231"
        out[r.versao] = {(k[0], t if k[1] == T else t1, k[2]): x for k, x in _completo().items()}
    return out


def test_r6_so_de_2012_e_com_cinco_contas() -> None:
    nf = _nf()
    ok, falta = e.r6(nf, _mapa_de(nf))
    assert not ok[0] and falta[0] == "antes_de_2012" and all(ok[1:14])


def test_calcula_cobertura_e_documento_com_dados_sinteticos() -> None:
    nf = _nf()
    v = _mapa_de(nf)
    linhas = e.calcula(nf, v, v, [True] * len(nf))
    assert linhas.R3.sum() == len(nf) - 6 * 2  # 2011 e 2012 sem 2 dos 3 anteriores
    assert linhas.R5.sum() == len(nf) - 6 * 2
    cob = e.cobertura(linhas)
    assert saida.problemas(cob) == []
    res = {
        "id": e.ID,
        "versao_da_ficha": 1,
        "rotulo": dict(registro.ROTULO),
        "usa_desfecho": False,
        "conferencia": {"registrado": {"nao_financeiras": 50255, "mscore_calculavel": 8406}, "igual": True},
        "dez_q": {
            "celulas": [{"lidos": 30, "companhias": 6, "exercicios_completos": 70, "exercicio_mais_recente": 2024}],
            "celulas_em_outros": 0,
            "celulas_suprimidas": 0,
        },
        "cobertura": cob,
    }
    assert saida.problemas(res) == []
    pt, en = e.documento(res, "pt"), e.documento(res, "en")
    assert "**exploratório, não registrado.**" in pt and "**exploratory, not registered.**" in en
    assert numeros(pt, "pt") == numeros(en, "en")


def test_rodar_para_se_as_contagens_do_eua03_nao_batem(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    from chiocca.laboratorio import procedencia, reserva

    ficha = tmp_path / "f.json"
    ficha.write_text('{"rotulo": {"pt": "x", "en": "x"}}', encoding="utf-8")
    monkeypatch.setattr(procedencia, "arquivo", lambda nome: procedencia.Origem(nome, tmp_path / "x", "0" * 64, "l"))
    monkeypatch.setattr(reserva, "le_tabela", lambda *a, **k: _nf())
    monkeypatch.setattr(reserva, "le_tags", lambda *a, **k: pytest.fail("não pode ler os 10-K"))
    assert e.rodar(ficha) == 1


def test_resultado_real_com_documentos_e_relatorio_iguais_aos_gerados() -> None:
    import json

    caminho = registro.RESULTADOS / f"{e.ID}-v1.json"
    if not caminho.exists():
        pytest.skip("o US-EXP-006 ainda não rodou")
    res = json.loads(caminho.read_text(encoding="utf-8"))
    assert saida.problemas(res) == [] and res["rotulo"] == registro.ROTULO and res["usa_desfecho"] is False
    assert res["dez_q"]["celulas"][0]["exercicio_mais_recente"] <= 2024  # a reserva estendida aos 10-Q
    for lang, destino in e.DOCUMENTOS.items():
        assert destino.read_text(encoding="utf-8") == e.documento(res, lang)
    assert e.premissas_da_leitura(res) == []
    for lang, destino in e.RELATORIOS.items():
        assert destino.read_text(encoding="utf-8") == e.relatorio(res, lang)
    pt, en = e.relatorio(res, "pt"), e.relatorio(res, "en")
    assert numeros(pt, "pt") == numeros(en, "en")
    assert numeros(e.documento(res, "pt"), "pt") == numeros(e.documento(res, "en"), "en")
    assert "custo_t1" not in e.documento(res, "pt") and "custo_t1" not in e.documento(res, "en")  # nomes por extenso
    # um resultado que mudasse a leitura não gera o relatório
    res["cobertura"]["total"]["celulas"][1]["R3"] = 1
    with pytest.raises(ValueError, match="não vale para este resultado"):
        e.relatorio(res, "pt")
