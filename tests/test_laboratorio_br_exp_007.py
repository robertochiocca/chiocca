"""BR-EXP-007, versão 2: as viradas pela conta da ficha, o número da época, as listas sem nenhum acontecimento do
próprio exercício, o histórico de problemas e as conferências que param tudo. Só dados inventados."""

from __future__ import annotations

import json
import math
import re
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest

from chiocca.laboratorio import reserva_br, saida
from chiocca.laboratorio.brasil import br_exp_007 as x
from chiocca.laboratorio.brasil import br_exp_007_textos as textos
from chiocca.laboratorio.brasil import medida_unica as mu
from tests.test_laboratorio_br_exp_003 import frases
from tests.test_v2_docs import numeros

CONTAS = {"ativo_total": 1000.0, "caixa_equivalentes": 50.0, "aplicacoes_financeiras": 30.0, "contas_a_receber": 200.0,
          "fornecedores": 100.0, "emprestimos_cp": 80.0, "emprestimos_lp": 220.0}  # fmt: skip


def _c(**muda: float | None) -> dict[str, float | None]:
    return {**CONTAS, **muda}


# ---- as viradas ----


def test_a_virada_de_uma_conta() -> None:
    """(o fim do exercício − a média dos três trimestres) ÷ o ativo total do fim do exercício."""
    fim = _c(fornecedores=160.0)
    tri = [_c(fornecedores=f, ativo_total=9999.0) for f in (90.0, 100.0, 110.0)]
    assert x.virada(x.SALDOS[x.FORNECEDORES], fim, tri) == pytest.approx(60 / 1000)
    assert x.virada(x.SALDOS[x.FORNECEDORES], fim, tri[:2]) is None  # falta um trimestre
    assert x.virada(x.SALDOS[x.FORNECEDORES], fim, [*tri[:2], _c(fornecedores=None)]) is None
    assert x.virada(x.SALDOS[x.FORNECEDORES], _c(fornecedores=None), tri) is None
    for ativo in (None, 0.0, -5.0):
        assert x.virada(x.SALDOS[x.FORNECEDORES], _c(ativo_total=ativo), tri) is None


def test_a_divida_liquida_e_as_outras_duas() -> None:
    assert x.divida_liquida(CONTAS) == 80 + 220 - 50 - 30
    for falta in ("emprestimos_cp", "emprestimos_lp", "caixa_equivalentes", "aplicacoes_financeiras"):
        assert x.divida_liquida(_c(**{falta: None})) is None


def test_o_que_conta_e_a_virada_de_t_menos_a_de_t_1() -> None:
    """A dívida vale pela queda e as outras duas pela alta, e a época do ano de cada negócio sai da conta."""
    parado = x.Exercicio(_c(), (_c(), _c(), _c()))
    t = x.Exercicio(_c(emprestimos_cp=20.0, fornecedores=130.0, contas_a_receber=250.0), parado.trimestres)
    assert x.candidatas(t, parado) == pytest.approx({x.DIVIDA: 0.06, x.FORNECEDORES: 0.03, x.RECEBER: 0.05})
    assert x.candidatas(t, t) == pytest.approx({c: 0.0 for c in x.CANDIDATAS})  # a mesma virada nos dois anos
    assert x.candidatas(parado, t) == pytest.approx({x.DIVIDA: -0.06, x.FORNECEDORES: -0.03, x.RECEBER: -0.05})
    sem = x.candidatas(x.Exercicio(_c(fornecedores=None), parado.trimestres), parado)
    assert math.isnan(sem[x.FORNECEDORES]) and sem[x.DIVIDA] == sem[x.RECEBER] == 0  # só a conta que falta
    assert all(math.isnan(v) for v in x.candidatas(t, x.Exercicio(None, ())).values())


# ---- o número da época ----


def _itr(linhas: list[tuple[str, str, str, str, float]]) -> pd.DataFrame:
    d = [{"cd_cvm": c, "dt_refer": dt, "tipo": tipo, "receb": receb, **CONTAS, "fornecedores": f}
         for c, dt, tipo, receb, f in linhas]  # fmt: skip
    return pd.DataFrame(d)


def _trimestres(
    ano: int, tipo: str = "con", receb: str = "", f: float = 100.0
) -> list[tuple[str, str, str, str, float]]:
    return [("7", f"{ano}-{q}", tipo, receb or f"{ano}-11-15", f) for q in ("03-31", "06-30", "09-30")]


FINS = {("7", "2012-12-31"): ("con", _c(fornecedores=150.0)), ("7", "2011-12-31"): ("con", _c())}


def _valor(fins: Mapping[tuple[str, str], tuple[str, Mapping[str, float | None]]], itr: pd.DataFrame) -> float:
    u = pd.DataFrame({"cd_cvm": ["7"], "exercicio": [2012], "dt_refer": ["2012-12-31"], "data_corte": ["2013-04-30"]})
    return float(x.com_as_candidatas(u, fins, itr)[x.FORNECEDORES].iloc[0])


def test_o_trimestre_so_vale_se_ja_era_publico_no_corte_de_t() -> None:
    itr = _itr(_trimestres(2012) + _trimestres(2011))
    assert _valor(FINS, itr) == pytest.approx(0.05)
    no_dia = _itr(_trimestres(2012, receb="2013-04-30") + _trimestres(2011, receb="2013-04-30"))
    assert _valor(FINS, no_dia) == pytest.approx(0.05)  # até o corte, também para os trimestres de t−1
    for depois in (_trimestres(2012, receb="2013-05-01") + _trimestres(2011),
                   _trimestres(2012) + _trimestres(2011, receb="2013-05-01")):  # fmt: skip
        assert math.isnan(_valor(FINS, _itr(depois)))


def test_as_oito_datas_sao_do_mesmo_tipo() -> None:
    con, ind = _trimestres(2012) + _trimestres(2011), _trimestres(2012, "ind", f=1.0) + _trimestres(2011, "ind", f=1.0)
    assert _valor(FINS, _itr(con + ind)) == pytest.approx(0.05)
    assert math.isnan(_valor(FINS, _itr(ind)))
    outro = {**FINS, ("7", "2011-12-31"): ("ind", _c())}
    assert math.isnan(_valor(outro, _itr(con + ind)))


def test_o_exercicio_anterior_termina_um_ano_antes() -> None:
    itr = _itr(_trimestres(2012) + _trimestres(2011))
    assert math.isnan(_valor({("7", "2012-12-31"): FINS["7", "2012-12-31"], ("7", "2011-11-30"): ("con", _c())}, itr))
    assert reserva_br.datas_do_exercicio("2013-02-28") == (["2012-05-31", "2012-08-31", "2012-11-30"], "2012-02-29")


# ---- a tabela, as listas e a medida, num mundo inventado ----


def _mundo(semente: int = 3, companhias: int = 160) -> tuple[pd.DataFrame, pd.DataFrame]:
    """As empresa-anos avaliadas de 2010 a 2022, com o acontecimento sorteado, e as candidatas inventadas."""
    g = np.random.default_rng(semente)
    linhas = [(str(c), a, f"{a}-12-31", f"{a + 1}-04-30") for c in range(1, companhias + 1) for a in range(2010, 2023)]
    t = pd.DataFrame(linhas, columns=["cd_cvm", "exercicio", "dt_refer", "data_corte"])
    n = len(t)
    t = t.assign(sem_anual=g.random(n) < 0.85, problema_no_documento=g.random(n) < 0.1,
                 dfp_reentregue=False, trimestre_para_menos_antes=False)  # fmt: skip
    c = t[["cd_cvm", "exercicio", "dt_refer"]].assign(alavancagem=g.random(n))
    for k in x.CANDIDATAS:
        c[k] = np.where(g.random(n) < 0.1, np.nan, g.normal(size=n))
    return t, c


def _u(semente: int = 3) -> pd.DataFrame:
    t, c = _mundo(semente)
    return x.tabela(t, c[[*x.CHAVE, "alavancagem"]], c.drop(columns="alavancagem"))


def test_a_tabela_tem_os_exercicios_da_ficha_e_o_historico_desde_2010() -> None:
    """O histórico conta todas as avaliadas desde 2010, também as que republicaram o ano, e nunca o próprio
    exercício."""
    t, c = _mundo()
    t["problema_no_documento"] = False
    t.loc[(t.cd_cvm == "5") & (t.exercicio == 2010), ["problema_no_documento", "sem_anual"]] = [True, False]
    t.loc[(t.cd_cvm == "9") & (t.exercicio == 2014), "problema_no_documento"] = True
    u = x.tabela(t, c[[*x.CHAVE, "alavancagem"]], c.drop(columns="alavancagem"))
    assert set(u.exercicio) == set(range(2012, 2023)) == set(x.EXERCICIOS)
    assert u[(u.cd_cvm == "5")][mu.JA_TEVE].all()
    assert u[(u.cd_cvm == "9")].set_index("exercicio")[mu.JA_TEVE].tolist() == [False] * 3 + [True] * 8
    assert int(u[mu.JA_TEVE].sum()) == 11 + 8
    assert list(u.codigo) == sorted(u.codigo) and u.groupby("codigo").exercicio.is_monotonic_increasing.all()


def test_as_listas_das_candidatas_nao_olham_nenhum_acontecimento() -> None:
    u = _u()
    trocado = u.assign(problema_no_documento=~u.problema_no_documento, sem_anual=~u.sem_anual)
    a, b = mu.listas(u, x.PLANO), mu.listas(trocado, x.PLANO)
    for r in a:
        assert np.array_equal(a[r], b[r]), r
    assert set(a) == {*x.CANDIDATAS, mu.BOBA, mu.HISTORICO}


def test_o_plano_e_o_da_ficha() -> None:
    assert (x.PLANO.escolha, x.PLANO.medida) == ((2012, 2016), (2018, 2022))
    assert (x.PLANO.z, x.PLANO.percentil, dict(x.PLANO.desempates)) == (1.645, 5, {})
    assert x.PLANO.candidatas == (x.DIVIDA, x.FORNECEDORES, x.RECEBER)  # a ordem do desempate da escolha
    assert (x.PLANO.desfecho, x.PLANO.com_a_medida) == ("problema_no_documento", "sem_anual")


def test_o_experimento_escolhe_e_mede_uma_vez(monkeypatch: pytest.MonkeyPatch) -> None:
    u, medidas = _u(), []
    de_verdade = mu.mede

    def mede(u_: pd.DataFrame, alertas: Mapping[str, np.ndarray], candidata: str, *resto: Any) -> Any:
        medidas.append((candidata, set(alertas)))
        return de_verdade(u_, alertas, candidata, *resto)

    monkeypatch.setattr(mu, "mede", mede)
    problemas, r, guardada = x.experimento(u, 200, 5, {"escolha": True, "medida": True})
    assert problemas == [] and len(medidas) == 1
    assert medidas[0] == (r["escolha"]["escolhida"], {r["escolha"]["escolhida"], mu.BOBA, mu.HISTORICO})
    assert r["exercicios"] == [2012, 2022] and r["leitura"] in mu.LEITURAS
    assert saida.problemas({"id": "BR-EXP-007", **r}) == []
    assert "problema_no_documento" not in guardada and "sem_anual" not in guardada  # o acontecimento não é guardado
    assert r["universo"]["empresa_anos"] == len(u) == 160 * 11
    json.dumps(r)


def test_o_total_escondido_nas_contagens_fica_escondido_no_resultado() -> None:
    u = _u()
    _, r, _ = x.experimento(u, 50, 5, {"escolha": False, "medida": True})
    assert all(c["eventos"] is None and c["taxa_de_base"] is None for c in r["escolha"]["medidas"]["celulas"])
    assert all(c["eventos"] is not None for c in r["medida"]["medidas"]["celulas"])


# ---- o documento gerado, em PT e EN ----

EXECUCAO = {"commit": "a" * 40, "python": "3.13.0", "lock_sha256": "b" * 64, "semente": 20261225,
            "inicio": "2026-12-26T10:00:00+00:00", "fim": "2026-12-26T10:05:00+00:00", "reamostragens": 10000,
            "entradas": {}}  # fmt: skip
RESSALVA = {"pt": (r"(?i)\bacrescenta", "não venceu o histórico de problemas"),
            "en": (r"(?i)\badds\b", "did not beat the history of problems")}  # fmt: skip


def _forcada(r: dict[str, Any], leitura: str) -> dict[str, Any]:
    return {"id": x.ID, "versao_da_ficha": x.VERSAO, **r, "leitura": leitura, "execucao": EXECUCAO}


def test_o_documento_de_cada_leitura_em_pt_e_en_com_os_mesmos_numeros() -> None:
    for visiveis in ({"escolha": True, "medida": True}, {"escolha": False, "medida": False}):
        _, r, _ = x.experimento(_u(), 100, 5, visiveis)
        for leitura in mu.LEITURAS:
            res = _forcada(r, leitura)
            feitos = {lang: textos.documento(res, lang) for lang in ("pt", "en")}
            assert numeros(feitos["pt"], "pt") == numeros(feitos["en"], "en"), leitura
            for lang, texto in feitos.items():
                assert not re.search(r"\bnan\b|\bNone\b|[{}]", texto), (leitura, lang)
                assert not re.search("fraud", texto, re.IGNORECASE)
                usa, ressalva = RESSALVA[lang]
                assert [f for f in frases(texto) if re.search(usa, f) and ressalva not in f] == []
            assert ("Isso não é vitória" in feitos["pt"]) == (leitura == mu.ACRESCENTA)


def test_o_documento_mostra_o_corte_e_o_percentil_da_ficha() -> None:
    _, r, _ = x.experimento(_u(), 100, 5, {"escolha": True, "medida": True})
    res = _forcada(r, r["leitura"])
    assert "z de 1,645 ou mais" in textos.documento(res, "pt") and "(o percentil 5)" in textos.documento(res, "pt")
    res["medida"] = {**res["medida"], "corte_de_z": 1.96, "percentil": 2.5}
    assert "z de 1,96 ou mais" in textos.documento(res, "pt") and "(percentile 2.5)" in textos.documento(res, "en")


# ---- as conferências ----


def test_o_total_so_sai_se_a_contagem_publica_o_mostra() -> None:
    def contagem(escolha: Any, medida: Any) -> dict[str, Any]:
        periodos = {"2012-2016": {"acontecimentos": escolha}, "2018-2022": {"acontecimentos": medida}}
        return {"problema_no_documento": {"periodos": periodos}}

    assert x.totais_visiveis(contagem(120, 98)) == {"escolha": True, "medida": True}
    assert x.totais_visiveis(contagem("oculto", 0)) == {"escolha": False, "medida": True}
    assert x.totais_visiveis(contagem("menos de 5", "menos de 5")) == {"escolha": False, "medida": False}


def test_uma_conferencia_que_nao_bate_para_tudo() -> None:
    t, c = _mundo()
    estudo_1 = c[[*x.CHAVE, "alavancagem"]].assign(amostra="nao_financeira", avaliada=True)
    refeita = c.set_index(x.CHAVE).alavancagem
    assert x.confere(t, estudo_1, refeita) == []
    [falta] = x.confere(t.iloc[1:], estudo_1, refeita)
    assert "avaliadas" in falta
    [outra] = x.confere(t, estudo_1, refeita + 1e-6)
    assert "alavancagem" in outra
    fora = pd.concat([estudo_1, estudo_1.head(1).assign(exercicio=2023, dt_refer="2023-12-31")])
    assert x.confere(t, fora, refeita) == []  # 2023 não entra na ficha


def test_nada_da_cvm_e_lido_fora_da_reserva() -> None:
    texto = Path(x.__file__).read_text(encoding="utf-8")
    assert "chiocca.v2" not in texto and "read_csv" not in texto
