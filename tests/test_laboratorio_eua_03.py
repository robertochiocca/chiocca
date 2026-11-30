"""O experimento EUA-03 v1 do laboratório (ficha aprovada por Roberto em 30/11/2026), com dados sintéticos: a linha de
base, a variação da leitura congelada, os grupos de cada conta, a classificação, as tabelas e os documentos gerados."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd
import pytest

from chiocca.eua import mapa
from chiocca.laboratorio import registro, saida
from chiocca.laboratorio.eua import eua_03 as e
from tests.test_v2_docs import numeros


def _num(linhas: list[tuple[str, str, str, str, str]]) -> pd.DataFrame:
    """(adsh, tag, ddate, qtrs, valor) -> linhas no formato de num.txt."""
    return pd.DataFrame([{"adsh": a, "tag": t, "version": "us-gaap/2024", "ddate": d, "qtrs": q, "uom": "USD",
                          "segments": "", "coreg": "", "value": v} for a, t, d, q, v in linhas])  # fmt: skip


def test_variacao_reproduz_a_leitura_congelada() -> None:
    num = _num([("a", "Assets", "20241231", "0", "10"), ("a", "Assets", "20241231", "0", "11"),
                ("a", "LongTermDebt", "20241231", "0", "5"), ("b", "SellingGeneralAndAdministrativeExpense",
                                                               "20241231", "4", "3")])  # fmt: skip
    assert e.valores_das_tags(num, mapa.TAGS_DO_MAPA) == mapa.valores_do_mapa(num)
    assert e.valores_das_tags(num, {"LongTermDebt"}) == {"a": {("LongTermDebt", "20241231", "0"): 5.0}}


def test_grupos_da_divida_e_da_sga() -> None:
    d = "20241231"
    assert e.grupo_divida({("LongTermDebt", d, "0"): 9.0, ("LongTermDebtCurrent", d, "0"): 2.0}, d) == 1
    assert e.grupo_divida({("LongTermDebt", d, "0"): 0.0}, d) == 1
    assert e.grupo_divida({("LongTermNotesPayable", d, "0"): 4.0, ("LongTermDebt", d, "0"): 9.0}, d) == 2
    assert e.grupo_divida({("DebtInstrumentCarryingAmount", d, "0"): 4.0}, d) == 3
    assert e.grupo_divida({("LongTermDebt", d, "4"): 4.0}, d) == 4  # saldo é qtrs 0
    assert e.grupo_sga({("GeneralAndAdministrativeExpense", d, "4"): 1.0, ("SellingExpense", d, "4"): 1.0}, d) == 1
    assert e.grupo_sga({("GeneralAndAdministrativeExpense", d, "4"): 1.0}, d) == 2
    assert e.grupo_sga({("OtherSellingGeneralAndAdministrativeExpense", d, "4"): 1.0}, d) == 2
    assert e.grupo_sga({("OperatingExpenses", d, "4"): 1.0}, d) == 3
    assert e.grupo_sga({}, d) == 4


def _nf(n: int = 10) -> pd.DataFrame:
    """n não financeiras de 2024, cada uma com uma versão; metade sem a dívida de longo prazo, uma sem a SG&A."""
    return pd.DataFrame({"cik": range(1, n + 1), "exercicio": [2024] * n, "amostra": ["nao_financeira"] * n,
                         "sic": [2834.0] * (n - 1) + [None], "versao": [f"v{i}" for i in range(1, n + 1)],
                         "periodo": [20241231] * n, "data_anterior": [20231231.0] * n,
                         "mscore": [1.0] + [None] * (n - 1),
                         "LVGI_motivo": [e.MOTIVO_LP if i % 2 else None for i in range(n)],
                         "SGAI_motivo": [e.MOTIVO_SGA] + [None] * (n - 1)})  # fmt: skip


def _valores(n: int = 10) -> tuple[dict[str, dict[tuple[str, str, str], float]], ...]:
    v_mapa, v_cand = {}, {}
    for i in range(1, n + 1):
        v_mapa[f"v{i}"] = {("Assets", "20241231", "0"): float(i * 100)}
        v_cand[f"v{i}"] = {("LongTermDebt", "20241231", "0"): 5.0, ("LongTermDebtCurrent", "20241231", "0"): 1.0,
                           ("LongTermNotesPayable", "20231231", "0"): 2.0}  # fmt: skip
        v_mapa[f"v{i}"][("LongTermDebtNoncurrent", "20231231", "0")] = 3.0  # t-1 tem a conta do mapa
    return v_mapa, v_cand


def test_linha_de_base_e_classificacao() -> None:
    nf = _nf()
    assert e.linha_de_base(nf) == {"nao_financeiras": 10, "mscore_calculavel": 1, "sem_emprestimos_lp": 5,
                                   "sem_despesas_vendas": 1}  # fmt: skip
    v_mapa, v_cand = _valores()
    linhas = e.classifica(nf, v_mapa, v_cand)
    lp = linhas[linhas.lp_grupo.notna()]
    assert len(lp) == 5 and set(lp.lp_grupo) == {"1"}  # falta só em t, e em t há total e corrente
    assert set(lp.lp_tags.map(tuple)) == {("LongTermDebt", "LongTermDebtCurrent")}
    sga = linhas[linhas.sga_grupo.notna()]
    assert list(sga.sga_grupo) == ["4"]
    assert sorted(linhas.quintil) == sorted(["1", "1", "2", "2", "3", "3", "4", "4", "5", "5"])
    assert list(linhas.setor[:2]) == ["28", "28"] and pd.isna(linhas.setor.iloc[-1])


def test_tabelas_e_documentos_com_os_mesmos_numeros() -> None:
    nf = _nf(12)
    v_mapa, v_cand = _valores(12)
    linhas = e.classifica(nf, v_mapa, v_cand)
    res: dict[str, Any] = {"id": "EUA-03", "versao_da_ficha": 1, "rotulo": dict(registro.ROTULO), "usa_desfecho": False,
           "linha_de_base": {"registrado": e.REGISTRADO, "refeito": e.REGISTRADO, "igual": True},
           "leitura_dos_grupos": {"pt": "o pior grupo", "en": "the worst group"},
           "divida_lp": e._tabela_da_conta(linhas, "lp", e.CANDIDATAS_DIVIDA),
           "sga": e._tabela_da_conta(linhas, "sga", e.CANDIDATAS_SGA),
           "cobertura_do_mscore": e.cobertura(linhas)}  # fmt: skip
    assert saida.problemas(res) == []
    assert res["divida_lp"]["todas"]["celulas"][0]["grupo_1"] == 6
    assert res["sga"]["todas"]["celulas"] == [] and res["sga"]["todas"]["celulas_suprimidas"] == 1  # uma companhia
    assert res["cobertura_do_mscore"]["por_setor"]["celulas_em_outros"] == 1  # "sem_sic", com uma companhia
    pt, en = e.documento(res, "pt"), e.documento(res, "en")
    assert "**exploratório, não registrado.**" in pt and "**exploratory, not registered.**" in en
    assert numeros(pt, "pt") == numeros(en, "en")


def test_rodar_para_se_a_linha_de_base_nao_bate(monkeypatch: pytest.MonkeyPatch, tmp_path: Path,
                                                capsys: pytest.CaptureFixture[str]) -> None:  # fmt: skip
    from chiocca.laboratorio import procedencia, reserva

    ficha = tmp_path / "EUA-03-v1.json"
    ficha.write_text(json.dumps({"rotulo": registro.ROTULO}), encoding="utf-8")
    origem = procedencia.Origem("tabela_eua", tmp_path / "t.csv.gz", "0" * 64, "local")
    monkeypatch.setattr(procedencia, "arquivo", lambda nome: origem)
    monkeypatch.setattr(reserva, "le_tabela", lambda *a, **k: _nf())
    monkeypatch.setattr(reserva, "le_tags", lambda *a, **k: pytest.fail("não pode ler as tags"))
    assert e.rodar(ficha) == 1
    assert "não bateram" in capsys.readouterr().out


def test_resultado_real_com_documentos_iguais_aos_gerados() -> None:
    caminho = registro.RESULTADOS / "EUA-03-v1.json"
    if not caminho.exists():
        pytest.skip("o EUA-03 ainda não rodou")
    res = json.loads(caminho.read_text(encoding="utf-8"))
    assert saida.problemas(res) == [] and res["linha_de_base"]["refeito"] == e.REGISTRADO
    for lang, destino in e.DOCUMENTOS.items():
        assert destino.read_text(encoding="utf-8") == e.documento(res, lang)
    for lang, destino in e.RELATORIOS.items():
        assert destino.read_text(encoding="utf-8") == e.relatorio(res, lang)
    assert numeros(e.relatorio(res, "pt"), "pt") == numeros(e.relatorio(res, "en"), "en")
    assert "fraude" not in e.relatorio(res, "pt").lower() and "fraud" not in e.relatorio(res, "en").lower()
    assert numeros(e.documento(res, "pt"), "pt") == numeros(e.documento(res, "en"), "en")
