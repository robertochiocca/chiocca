"""O experimento US-EXP-005 v1 do laboratório (ficha aprovada por Roberto em 30/11/2026 com três ajustes), com dados
sintéticos: as datas da divisão no tempo pelas regras registradas, os decis, a DR dentro dos decis, as ordenações, o
histórico de 4.02, a logística contra um exemplo calculado à mão, a escolha e as duas partes de ponta a ponta."""

from __future__ import annotations

import json
import math
from datetime import date
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest

from chiocca.laboratorio import registro, saida
from chiocca.laboratorio.eua import us_exp_005 as e
from tests.test_v2_docs import numeros


def test_datas_da_divisao_pelas_regras_registradas() -> None:
    assert e.PRIMEIRO_CORTE_DA_MEDIDA == date(2018, 5, 31)
    assert e.ULTIMA_JANELA_DA_ESCOLHA == date(2018, 4, 30) < e.PRIMEIRO_CORTE_DA_MEDIDA
    assert e.PRIMEIRA_JANELA_DO_INTERVALO == date(2018, 5, 31)  # não fecha antes: 2017 fica de intervalo
    assert (list(e.ESCOLHA), e.INTERVALO, list(e.MEDIDA)) == (list(range(2011, 2017)), 2017, list(range(2018, 2025)))


def test_decis_percentis_e_decil_superior_dentro_do_exercicio() -> None:
    s = pd.DataFrame({"exercicio": [2011] * 20 + [2012] * 10, "v": list(range(20)) + [None] * 2 + list(range(8))})
    d = e.decis(s, "v")
    assert list(d[:20]) == [k // 2 for k in range(20)] and list(d[20:22]) == [-1, -1]
    assert set(d[22:].tolist()) <= set(range(10)) and d[29] == 9
    p = e.percentis(s, "v")
    assert p[19] == 100 and np.isnan(p[20])


def test_dr_nos_decis_contra_a_conta_a_mao() -> None:
    dec = np.array([0, 0, 0, 0, 1, 1, 1, 1, -1])
    alerta = np.array([1, 1, 0, 0, 1, 0, 0, 0, 1], dtype=bool)
    y = np.array([1, 0, 0, 0, 1, 1, 0, 0, 1], dtype=bool)
    f, fora = e.dr_nos_decis(dec, alerta, y)
    # decil 0: 1/2 − 0/2 = 0,5; decil 1: 1/1 − 1/3 = 2/3; pesos 4 e 4; os demais decis vazios ficam de fora
    assert math.isclose(f(np.arange(9)), (0.5 * 4 + (2 / 3) * 4) / 8) and fora() == 8
    assert math.isnan(f(np.array([2, 3])))  # só fora de alerta


def test_posicoes_precisao_e_ranking() -> None:
    s = pd.DataFrame({"cd_cvm": [3, 1, 2, 4], "exercicio": [2011] * 4})
    pos = e.posicoes(np.array([5.0, np.nan, 5.0, 9.0]), s)
    assert list(pos) == [2, 3, 1, 0]  # o maior primeiro; empate pelo CIK; sem valor no fim
    y = np.array([0, 0, 1, 1], dtype=bool)
    assert e.precisao_no_topo(pos, y, 0.5)(np.arange(4)) == 1.0


def test_historico_402_so_antes_do_corte() -> None:
    s = pd.DataFrame({"cd_cvm": [1, 1, 2], "data_corte": ["2015-04-30", "2016-04-30", "2015-04-30"]})
    h = e.historico_402(s, {"1": ["2015-04-30", "2016-01-10"], "3": ["2010-01-01"]})
    assert list(h) == [False, True, False]  # no próprio dia do corte não conta


def test_logistica_contra_o_exemplo_calculado_a_mao() -> None:
    # um regressor binário: a constante é o logito da taxa do grupo 0 (1/4) e o coeficiente, a diferença de logitos
    x = np.column_stack([np.ones(8), [0, 0, 0, 0, 1, 1, 1, 1]])
    y = np.array([1, 0, 0, 0, 1, 1, 1, 0], dtype=float)
    r = e.logistica(x, y, np.arange(8))
    assert np.allclose(r["beta"], [math.log(1 / 3), 2 * math.log(3)], atol=1e-8)
    assert r["n"] == 8 and r["grupos"] == 8 and np.all(r["erro"] > 0)


def test_escolha_e_desempate() -> None:
    c = [
        {"candidata": "v2", "sinais": 4, "precisao_5": 0.1},
        {"candidata": "sinal_dpo", "sinais": 1, "precisao_5": 0.1},
        {"candidata": "v1", "sinais": 3, "precisao_5": 0.05},
    ]
    assert e.escolhe(c)["candidata"] == "sinal_dpo"
    dois = [{"candidata": "b", "sinais": 1, "precisao_5": 0.1}, {"candidata": "a", "sinais": 1, "precisao_5": 0.1}]
    assert e.escolhe(dois)["candidata"] == "a"


def _base(n_por_ano: int = 40, semente: int = 7) -> pd.DataFrame:
    rng = np.random.default_rng(semente)
    linhas = []
    for ano in range(2011, 2025):
        for i in range(n_por_ano):
            alav = rng.uniform(0, 1)
            linhas.append(
                {
                    "cd_cvm": i + 1,
                    "exercicio": ano,
                    "amostra": "nao_financeira",
                    "avaliada": True,
                    "em_alerta": bool(rng.uniform() < 0.2),
                    "em_alerta_v2": bool(rng.uniform() < 0.1),
                    "alerta_regra_boba": alav > 0.9,
                    "alerta_mscore": bool(rng.uniform() < 0.1),
                    "alerta_dpo": bool(rng.uniform() < 0.1),
                    "alerta_juro": bool(rng.uniform() < 0.1),
                    "mscore": rng.normal(-2, 1),
                    "TATA": rng.normal(),
                    "DSRI": rng.normal(1, 0.2),
                    "dpo": rng.normal(),
                    "juro": rng.normal(),
                    "desvio_benford": rng.normal(),
                    "escore": rng.uniform(0, 100),
                    "n_sinais": int(rng.integers(0, 3)),
                    "alavancagem": alav,
                    "data_corte": f"{ano + 1}-04-30",
                    "positiva": bool(rng.uniform() < 0.05 + 0.2 * alav),
                }
            )
    return pd.DataFrame(linhas)


def test_partes_a_e_b_de_ponta_a_ponta_com_dados_sinteticos() -> None:
    s = e.universo(_base())
    dec = e.decis(s, "alavancagem")
    alertas = {"v1": s.em_alerta.to_numpy(bool), "v2": s.em_alerta_v2.to_numpy(bool), **e.alertas_isolados(s)}
    hist = e.historico_402(s, {"3": ["2012-01-01"], "5": ["2019-06-01"]})
    a = e.parte_a(s, dec, alertas, 20, 1)
    assert [c["regra"] for c in a["regras_e_sinais"]["celulas"]] == ["v1", "v2", *e.SINAIS]
    assert sum(c["empresa_anos"] for c in a["decis"]["celulas"]) == len(s) - a["sem_alavancagem"]
    b, linhas = e.parte_b(s, dec, {k: v for k, v in alertas.items() if k in e.SINAIS}, hist, 20, 1)
    assert b["escolhida"] in {c["candidata"] for c in b["candidatas"]["celulas"]}
    assert [c["ordenacao"] for c in b["medida"]["celulas"]] == [
        "escolhida",
        "v1",
        "v2",
        "alavancagem",
        "historico_402",
        "sorteio",
    ]
    assert b["escolha"]["exercicios"] == [2011, 2016] and b["medida_periodo"]["exercicios"] == [2018, 2024]
    assert b["intervalo"]["empresa_anos"] == 40 and isinstance(b["criterio"]["acrescenta"], bool)
    res: dict[str, Any] = {
        "id": e.ID,
        "versao_da_ficha": 1,
        "rotulo": dict(registro.ROTULO),
        "usa_desfecho": True,
        "divisao_no_tempo": {
            "escolha": [2011, 2016],
            "intervalo": 2017,
            "medida": [2018, 2024],
            "primeiro_corte_da_medida": "2018-05-31",
            "ultima_janela_da_escolha": "2018-04-30",
            "primeira_janela_do_intervalo": "2018-05-31",
        },
        "conferencia_com_o_registrado": {"empresa_anos": len(s), "companhias": 40, "igual": True},
        "parte_a": a,
        "parte_b": b,
    }
    assert saida.problemas(res) == []
    assert "cik" in linhas  # a tabela por empresa-ano vai só para resultados/laboratorio/
    pt, en = e.documento(res, "pt"), e.documento(res, "en")
    assert "**exploratório, não registrado.**" in pt and "**exploratory, not registered.**" in en
    assert numeros(pt, "pt") == numeros(en, "en")


def test_rodar_para_se_o_registrado_nao_bate(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    from chiocca.laboratorio import procedencia, reserva

    ficha = tmp_path / "f.json"
    ficha.write_text(json.dumps({"rotulo": registro.ROTULO, "reamostragens": 10, "semente": 1}), encoding="utf-8")
    monkeypatch.setattr(
        procedencia, "arquivo", lambda nome: procedencia.Origem(nome, tmp_path / "x", "0" * 64, "local")
    )
    monkeypatch.setattr(reserva, "le_tabela", lambda *a, **k: _base(10))
    monkeypatch.setattr(reserva, "datas_dos_8k_com_4_02", lambda *a, **k: pytest.fail("não pode ler os 8-K"))
    assert e.rodar(ficha) == 1
    assert "não batem" in capsys.readouterr().out


def test_resultado_real_com_documentos_iguais_aos_gerados() -> None:
    caminho = registro.RESULTADOS / f"{e.ID}-v1.json"
    if not caminho.exists():
        pytest.skip("o US-EXP-005 ainda não rodou")
    res = json.loads(caminho.read_text(encoding="utf-8"))
    assert saida.problemas(res) == [] and res["conferencia_com_o_registrado"]["igual"]
    for lang, destino in e.DOCUMENTOS.items():
        assert destino.read_text(encoding="utf-8") == e.documento(res, lang)
    assert numeros(e.documento(res, "pt"), "pt") == numeros(e.documento(res, "en"), "en")
    assert e.premissas_da_leitura(res) == []
    nota = e.le_nota()
    if nota is not None:
        assert saida.problemas(nota) == [] and nota["rotulo"] == registro.ROTULO
    for lang, destino in e.RELATORIOS.items():
        assert destino.read_text(encoding="utf-8") == e.relatorio(res, lang, nota)
    pt, en = e.relatorio(res, "pt", nota), e.relatorio(res, "en", nota)
    assert numeros(pt, "pt") == numeros(en, "en")
    assert "**exploratório, não registrado.**" in pt and "**exploratory, not registered.**" in en
    assert "**não acrescenta**" in pt and "**does not add**" in en


def test_relatorio_recusa_resultado_que_muda_a_leitura() -> None:
    caminho = registro.RESULTADOS / f"{e.ID}-v1.json"
    if not caminho.exists():
        pytest.skip("o US-EXP-005 ainda não rodou")
    res = json.loads(caminho.read_text(encoding="utf-8"))
    res["parte_b"]["criterio"]["acrescenta"] = True
    assert "a escolhida não acrescenta" in e.premissas_da_leitura(res)
    with pytest.raises(ValueError, match="não vale para este resultado"):
        e.relatorio(res, "pt")
    res = json.loads(caminho.read_text(encoding="utf-8"))
    v1 = next(x for x in res["parte_a"]["regras_e_sinais"]["celulas"] if x["regra"] == "v1")
    v1["dr_decis"] = v1["dr"] / 2  # a DR do v1 encolhendo à metade pediria outra leitura
    assert any("quase não encolhe" in x for x in e.premissas_da_leitura(res))


def test_nota_do_historico_com_dados_sinteticos() -> None:
    # a contagem da nota posterior (decisão de Roberto de 30/11/2026): só o período de medida, só agregados
    t = pd.DataFrame(
        {
            "cik": [1, 1, 2, 3, 4, 5, 6, 7, 8],
            "exercicio": [2017, 2018, 2018, 2019, 2020, 2021, 2022, 2023, 2024],
            "historico_402": [True, True, False, True, True, True, True, True, False],
        }
    )
    nota = e.nota_do_historico(t, "f" * 64, "2026-11-30")
    c = nota["historico_402_na_medida"]["celulas"][0]
    assert (c["de"], c["ate"], c["empresa_anos"], c["companhias"], c["empresa_anos_no_periodo"]) == (
        2018,
        2024,
        6,
        6,
        8,
    )
    assert saida.problemas(nota) == [] and nota["comando"] == e.COMANDO_DA_NOTA
    assert "cik" not in json.dumps(nota)
