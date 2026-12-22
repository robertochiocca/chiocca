"""O US-EXP-009 (ficha aprovada por Roberto em 13/12/2026, com os ajustes da leitura de artefato e da barreira) com
dados sintéticos: as definições do ROA e do crescimento das vendas são as da confirmação, pela exceção estreita da
barreira; a DR dentro dos decis é a mesma de `calculo.dr_nos_decis`; a leitura escrita antes; as conferências antes de
medir; e o documento gerado em PT e EN, só com agregados. Nenhum dado da SEC é lido."""

from __future__ import annotations

import ast
import copy
import itertools
import json
import math
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest

from chiocca.base import RAIZ
from chiocca.confirmacao_eua import calculo
from chiocca.eua import mapa
from chiocca.laboratorio import procedencia, registro, reserva, saida
from chiocca.laboratorio.eua import us_exp_005 as e5
from chiocca.laboratorio.eua import us_exp_006_v2 as v2
from chiocca.laboratorio.eua import us_exp_008 as e8
from chiocca.laboratorio.eua import us_exp_009 as e
from chiocca.laboratorio.eua import us_exp_009_textos as textos
from tests.test_laboratorio_us_exp_005 import _base
from tests.test_v2_docs import numeros

POUCAS = 40


def test_so_as_duas_definicoes_importadas_da_confirmacao() -> None:
    assert e.DESEMPENHO == calculo.DESEMPENHO  # as mesmas funções, sem cópia
    arvore = ast.parse((RAIZ / "chiocca/laboratorio/eua/us_exp_009.py").read_text(encoding="utf-8"))
    importados = [
        (no.module, sorted(a.name for a in no.names))
        for no in ast.walk(arvore)
        if isinstance(no, ast.ImportFrom) and (no.module or "").startswith("chiocca.confirmacao_eua")
    ]
    assert importados == [("chiocca.confirmacao_eua.calculo", ["crescimento_das_vendas", "roa"])]
    assert not [
        a.name
        for no in ast.walk(arvore)
        if isinstance(no, ast.Import)
        for a in no.names
        if a.name.startswith("chiocca.confirmacao_eua")
    ]


@pytest.mark.parametrize("nome", ["roa", "crescimento_das_vendas"])
def test_motivo_so_quando_a_funcao_da_confirmacao_nao_calcula(nome: str) -> None:
    f, vistos = e.DESEMPENHO[nome], set()
    for lucro, a, a1, r, r1 in itertools.product((None, -10.0, 0.0, 5.0), repeat=5):
        c = {"lucro_liquido": lucro, "ativo_total": a, "receita_liquida": r}
        c1 = {"lucro_liquido": None, "ativo_total": a1, "receita_liquida": r1}
        m = e.motivo(nome, c, c1)
        assert (m is None) == (f(c, c1) is not None), (c, c1)
        vistos.add(m)
    assert vistos == {None, *e.MOTIVOS[nome]}


def test_spearman_pelas_posicoes() -> None:
    x = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
    assert e.spearman(x, x**3) == pytest.approx(1.0) and e.spearman(x, -x) == pytest.approx(-1.0)
    assert e.spearman(np.array([1.0, 2.0, 2.0, 3.0]), np.array([1.0, 3.0, 2.0, 4.0])) == pytest.approx(0.9486833)
    assert math.isnan(e.spearman(x, np.ones(5)))


def test_blocos_iguais_aos_grupos_da_confirmacao() -> None:
    for cd in (np.array([], dtype=str), np.array(["1", "1", "2", "3", "3", "3"]), np.array([7, 7, 9])):
        for x, y in zip(e.blocos(cd), calculo.grupos(cd), strict=True):
            assert np.array_equal(x, y)
    with pytest.raises(ValueError, match="não estão juntas"):
        e.blocos(np.array(["1", "2", "1"]))


def test_calcula_com_as_funcoes_da_confirmacao(monkeypatch: pytest.MonkeyPatch) -> None:
    vazio = mapa.contas({}, None)[0]
    t = {**vazio, "lucro_liquido": 6.0, "ativo_total": 110.0, "receita_liquida": 60.0, "fornecedores": 12.0,
         "custo_vendas": 33.0}  # fmt: skip
    t1 = {**vazio, "ativo_total": 90.0, "receita_liquida": 50.0, "fornecedores": 10.0, "custo_vendas": 30.0}
    monkeypatch.setattr(mapa, "contas", lambda v, data: (v.get(data, vazio), {}, []))
    nf = pd.DataFrame(
        {"versao": ["a1", "a2"], "periodo": [20221231.0, 20221231.0], "data_anterior": [20211231.0, 20211231.0],
         "cd_cvm": [1, 2], "exercicio": [2022, 2022]},
        index=[10, 11],
    )  # fmt: skip
    out = e.calcula(nf, {"a1": {"20221231": t, "20211231": t1}})
    assert list(out.index) == [10, 11] and list(out.cik) == [1, 2]
    assert out.loc[10, "roa"] == calculo.roa(t, t1) == 0.06
    assert out.loc[10, "crescimento_das_vendas"] == calculo.crescimento_das_vendas(t, t1) == 0.2
    assert out.loc[10, "R2a"] == v2.r2a(t, t1)
    assert out.loc[10, ["motivo_roa", "motivo_crescimento_das_vendas"]].isna().all()  # calculável, sem motivo
    assert out.loc[11, ["R2a", "roa", "crescimento_das_vendas"]].isna().all()
    assert out.loc[11, "motivo_roa"] == out.loc[11, "motivo_crescimento_das_vendas"] == "conta_ausente"


def _s(n_por_ano: int = 60, semente: int = 11) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Um universo sintético na ordem do estudo (as empresa-anos de cada companhia juntas), com valores pela linha."""
    b = _base(n_por_ano=n_por_ano).sort_values(["cd_cvm", "exercicio"])
    rng = np.random.default_rng(semente)
    n = len(b)
    b = b.assign(sic=rng.choice([2834, 3674, 7372, 1311, 9999], size=n).astype(float))
    positiva = b.positiva.to_numpy(float)
    roa = np.where(rng.uniform(size=n) < 0.9, rng.normal(0.02, 0.1, n) - 0.05 * positiva, np.nan)
    cresce = np.where(rng.uniform(size=n) < 0.85, rng.normal(0.05, 0.3, n) + 0.1 * positiva, np.nan)
    valores = pd.DataFrame(
        {
            "cik": b.cd_cvm.to_numpy(int),
            "exercicio": b.exercicio.to_numpy(int),
            "R2a": np.where(rng.uniform(size=n) < 0.9, rng.normal(0, 0.05, n) + 0.04 * positiva, np.nan),
            "roa": roa,
            "crescimento_das_vendas": cresce,
            "motivo_roa": ["conta_ausente" if math.isnan(x) else None for x in roa],
            "motivo_crescimento_das_vendas": [
                "receita_anterior_nao_positiva" if math.isnan(x) else None for x in cresce
            ],
        },
        index=b.index,
    )
    return e.no_universo(valores, e8.no_universo(b)), valores


def test_dr_nos_decis_igual_a_da_confirmacao() -> None:
    s, _ = _s()
    u = s[e.amostra_comum(s)].reset_index(drop=True)
    x = u.alerta_r2a.to_numpy(bool)
    assert 0 < x.sum() < len(u)
    for valor in e.VARIAVEIS:
        for r in (0, POUCAS):
            minha = e.dr_nos_decis(u, x, valor, r, 20270430)
            dela = calculo.dr_nos_decis(u, {"v1": x}, valor, r, 20270430)["v1"]
            assert minha["estimativa"] == dela["dr"] and math.isfinite(dela["dr"])
            for k in ("em_alerta", "positivas_em_alerta", "sem_valor_para_os_decis", "decis_fora", "erro", "z"):
                assert minha[k] == dela[k], (valor, r, k)
            assert minha["intervalo_95"] == dela["intervalo_95"]
            assert (minha["largura_do_intervalo"] is None) == (r == 0)


def _m(estimativa: float, inferior: float, superior: float) -> dict[str, object]:
    return {"estimativa": estimativa, "intervalo_95": [inferior, superior]}


def test_leitura_escrita_antes_com_os_ajustes_de_roberto() -> None:
    alav = _m(0.10, 0.04, 0.16)
    assert e.leitura(_m(0.08, 0.01, 0.15), alav) == "ligado"
    assert e.leitura(_m(0.05, -0.01, 0.11), alav) == "artefato"  # (1) e (2): no máximo a metade
    assert e.leitura(_m(0.06, -0.01, 0.13), alav) == "inconclusivo_por_poder"  # só a (1)
    assert e.leitura(_m(-0.08, -0.15, -0.01), alav) == "abaixo_de_zero"
    assert e.leitura(_m(0.05, -0.01, 0.11), _m(0.03, -0.02, 0.08)) == "nao_distingue"  # vem antes das condições
    assert e.leitura(_m(0.01, -0.05, 0.07), _m(-0.03, -0.08, -0.01)) == "nao_distingue"
    sem = {"estimativa": None, "intervalo_95": None}
    assert e.leitura(sem, alav) == e.leitura(_m(0.05, -0.01, 0.11), sem) == "sem_estimativa"


def _resultado(s: pd.DataFrame) -> dict[str, Any]:
    return {
        "id": e.ID,
        "versao_da_ficha": e.VERSAO,
        "rotulo": dict(registro.ROTULO),
        "usa_desfecho": True,
        "exercicios": [2011, 2024],
        **e.mede(s, POUCAS, 1),
    }


def test_mede_so_agregados_e_o_documento_em_pt_e_en() -> None:
    s, _ = _s()
    res = _resultado(s)
    assert saida.problemas(res) == []
    comum = e.amostra_comum(s)
    assert res["universo"]["empresa_anos"] == len(s) and res["amostra_comum"]["empresa_anos"] == int(comum.sum())
    a = res["parte_a"]
    assert [(c["sinal"], c["variavel"]) for c in a["medidas"]["celulas"]] == [
        (s_, v) for v in e.VARIAVEIS for s_ in e.SINAIS
    ]
    assert [(c["sinal"], c["variavel"]) for c in a["leituras"]["celulas"]] == [
        (s_, v) for s_ in e.SINAIS for v in e.DESEMPENHO
    ]
    assert all(c["leitura"] in e.LEITURAS for c in a["leituras"]["celulas"])
    assert all(c["largura_do_intervalo"] > 0 for c in a["medidas"]["celulas"])
    ponte = res["ponte"]
    assert (
        ponte["empresa_anos"] == len(s) and [c["variavel"] for c in ponte["medidas"]["celulas"]] == ["alavancagem"] * 2
    )
    for amostra in ("universo", "amostra_comum"):
        ordens = res["precisao"][amostra]["ordenacoes"]["celulas"]
        assert [c["ordenacao"] for c in ordens] == ["r2a", "c1", "alavancagem", "sorteio"]
        assert ordens[-1]["precisao_5%"] == res["precisao"][amostra]["taxa_de_base"]
    assert len(res["precisao_nas_celulas"]["topos"]["celulas"]) == len(e.VARIAVEIS) * len(e.SINAIS) * 2
    d = res["descricao"]
    assert [c["exercicio"] for c in d["por_exercicio"]["celulas"]] == list(range(2011, 2025))
    assert sum(c["empresa_anos"] for c in d["por_exercicio"]["celulas"]) == len(s)
    assert [(c["variavel"], c["decil"]) for c in d["por_decil"]["celulas"]] == [
        (v, k) for v in e.DESEMPENHO for k in range(1, 11)
    ]
    pt, en = e.documento(res, "pt"), e.documento(res, "en")
    assert "**Exploratório, não registrado.**" in pt and "**Exploratory, not registered.**" in en
    assert "inconclusivo por poder" in pt and "inconclusive for power" in en
    assert numeros(pt, "pt") == numeros(en, "en")
    for texto in (pt, en):
        assert "nan" not in texto.lower().split() and "fraud" not in texto.lower()


def test_confere_r2a_contra_a_tabela_do_us_exp_006_v2() -> None:
    s, valores = _s(n_por_ano=20)
    inter6 = valores.assign(linha=valores.index)[["cik", "exercicio", "R2a", "linha"]].reset_index(drop=True)
    assert e.confere_r2a(valores, s, inter6) == []
    outro = inter6.copy()
    i = int(np.flatnonzero(outro.R2a.notna().to_numpy())[0])
    outro.loc[i, "R2a"] += 1e-6
    assert e.confere_r2a(valores, s, outro) == ["o R2a refeito difere do da tabela intermediária do US-EXP-006 v2"]
    trocado = inter6.copy()
    trocado.loc[0, "cik"] += 1000
    assert e.confere_r2a(valores, s, trocado) == ["a tabela intermediária do US-EXP-006 v2 não casa com o universo"]
    assert e.confere_r2a(valores, s, inter6.iloc[1:]) == [
        "a tabela intermediária do US-EXP-006 v2 não casa com o universo"
    ]


def test_rodar_nada_mede_se_uma_conferencia_nao_bate(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    ficha = tmp_path / "f.json"
    ficha.write_text('{"rotulo": {"pt": "x", "en": "x"}, "reamostragens": 10, "semente": 1}', encoding="utf-8")
    s, valores = _s(n_por_ano=20)
    monkeypatch.setattr(procedencia, "arquivo", lambda nome: procedencia.Origem(nome, tmp_path / "x", "0" * 64, "l"))
    monkeypatch.setattr(procedencia, "sha_registrado", lambda nome: "0" * 64)
    t = _base(n_por_ano=20).assign(versao="a1", periodo=20221231.0, data_anterior=20211231.0, sic=2834.0)
    monkeypatch.setattr(reserva, "le_tabela", lambda colunas, usa_desfecho=False, **k: t)
    monkeypatch.setattr(saida, "grava", lambda *a, **k: pytest.fail("nada é gravado"))
    monkeypatch.setattr(saida, "grava_intermediario", lambda *a, **k: pytest.fail("nada é gravado"))
    # 1. o universo ou as DR registradas não batem: nem os 10-K são lidos
    monkeypatch.setattr(e5, "confere_registrado", lambda s_: ["o universo não bate"])
    monkeypatch.setattr(reserva, "le_tags", lambda *a, **k: pytest.fail("não pode ler os 10-K"))
    assert e.rodar(ficha) == 1
    # 2. o universo bate, mas o R2a refeito não bate com o da tabela intermediária do US-EXP-006 v2
    monkeypatch.setattr(e5, "confere_registrado", lambda s_: [])
    monkeypatch.setattr(reserva, "le_tags", lambda *a, **k: pd.DataFrame())
    monkeypatch.setattr(mapa, "valores_do_mapa", lambda num: {})
    monkeypatch.setattr(e, "calcula", lambda nf, vm: valores.assign(R2a=valores.R2a + 1.0))
    inter6 = valores.assign(linha=valores.index)[["cik", "exercicio", "R2a", "linha"]]
    monkeypatch.setattr(reserva, "le_intermediario", lambda nome: (inter6, "0" * 64))
    monkeypatch.setattr(e, "mede", lambda *a, **k: pytest.fail("nada é medido"))
    assert e.rodar(ficha) == 1


def test_resultado_real_com_documentos_e_relatorio_iguais_aos_gerados() -> None:
    caminho = registro.RESULTADOS / f"{e.ID}-v{e.VERSAO}.json"
    if not caminho.exists():
        pytest.skip("o US-EXP-009 ainda não rodou")
    res = json.loads(caminho.read_text(encoding="utf-8"))
    assert saida.problemas(res) == []
    for lang, destino in e.DOCUMENTOS.items():
        assert destino.read_text(encoding="utf-8") == e.documento(res, lang)
    assert textos.premissas_da_leitura(res) == []
    for lang, destino in e.RELATORIOS.items():
        assert destino.read_text(encoding="utf-8") == e.relatorio(res, lang)
    assert numeros(e.documento(res, "pt"), "pt") == numeros(e.documento(res, "en"), "en")
    assert numeros(e.relatorio(res, "pt"), "pt") == numeros(e.relatorio(res, "en"), "en")
    # O relatório foi escrito para este resultado: uma afirmação que deixa de valer impede que ele seja gerado.
    outro = copy.deepcopy(res)
    outro["parte_a"]["leituras"]["celulas"][0]["leitura"] = "inconclusivo_por_poder"
    assert textos.premissas_da_leitura(outro) == ["as quatro leituras são ligado"]
    with pytest.raises(ValueError, match="as quatro leituras são ligado"):
        e.relatorio(outro, "pt")
