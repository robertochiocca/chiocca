"""O US-EXP-010 (a injeção sintética de manipulação conhecida) com dados sintéticos: cada mecânica fecha o balanço e não
mexe no caixa, a elegibilidade e a margem mediana seguem a ficha, a posição na população limpa é a mesma que refazer os
decis e os percentis com só um valor trocado, a injeção de 0% reproduz tudo, os controles negativos exatos dão zero
pelas funções congeladas, o bootstrap é o de secundaria.bootstrap_por_companhia e o documento sai igual em PT e EN. O
módulo não importa nada da confirmação."""

from __future__ import annotations

import ast
import copy
import inspect
import json
import math
from typing import Any

import numpy as np
import pandas as pd
import pytest

from chiocca.eua import mapa
from chiocca.laboratorio import eua, registro, saida
from chiocca.laboratorio.eua import poder_alerta as pa
from chiocca.laboratorio.eua import us_exp_005 as e5
from chiocca.laboratorio.eua import us_exp_006 as v1
from chiocca.laboratorio.eua import us_exp_006_v2 as v2
from chiocca.laboratorio.eua import us_exp_010 as x
from chiocca.laboratorio.eua import us_exp_010_textos as textos
from chiocca.v2.estudo2 import secundaria
from tests.test_v2_docs import numeros

T, T1, DIAS, DT = "20201231", "20191231", 366, "2020-12-31"
REC, PAG = v1.FLUXOS["recebiveis"][0], v1.FLUXOS["fornecedores"][0]


def _contas(**mais: float | None) -> dict[str, float | None]:
    c: dict[str, float | None] = {k: None for k in mapa.contas({}, T)[0]}
    c |= {
        "ativo_total": 1000.0,
        "ativo_circulante": 400.0,
        "contas_a_receber": 300.0,
        "imobilizado": 500.0,
        "passivo_circulante": 250.0,
        "passivo_total": 600.0,
        "patrimonio_liquido": 400.0,
        "emprestimos_lp": 100.0,
        "emprestimos_cp": 50.0,
        "caixa_operacional": 80.0,
        "depreciacao": 20.0,
        "lucro_liquido": 60.0,
        "lucro_operacoes_continuadas": 60.0,
        "receita_liquida": 900.0,
        "custo_vendas": -600.0,
        "resultado_bruto": 300.0,
        "despesas_vendas": -150.0,
        "despesas_gerais_adm": 0.0,
        "despesas_financeiras": -12.0,
        "fornecedores": 210.0,
    }
    return c | mais


def _anterior() -> dict[str, float | None]:
    return _contas(ativo_total=950.0, ativo_circulante=380.0, contas_a_receber=280.0, imobilizado=490.0,
                   passivo_circulante=240.0, fornecedores=198.0, receita_liquida=850.0, custo_vendas=-560.0,
                   resultado_bruto=290.0, lucro_liquido=50.0, lucro_operacoes_continuadas=50.0)  # fmt: skip


def _vn() -> dict[tuple[str, str, str], float]:
    """Tags novas com o caixa que bate, cinco contas do R4 e os fluxos de recebíveis e fornecedores."""
    return {
        (v1.CAIXA, T, "0"): 100.0,
        (v1.CAIXA, T1, "0"): 80.0,
        (v1.VARIACAO_CAIXA[1], T, "4"): 20.0,
        (REC, T, "4"): 15.0,
        (v1.ESTOQUES, T, "0"): 50.0,
        (v1.ESTOQUES, T1, "0"): 40.0,
        (v1.FLUXOS["estoques"][0], T, "4"): 9.0,
        (PAG, T, "4"): 10.0,
        (v1.CAPEX, T, "4"): 30.0,
    }


def _balanco(c: dict[str, Any]) -> float:
    return float(c["ativo_total"] - c["passivo_total"] - c["patrimonio_liquido"])


# ---- a injeção ----


@pytest.mark.parametrize("largo", [False, True])
def test_cada_mecanica_fecha_o_balanco_e_nao_mexe_no_caixa(largo: bool) -> None:
    c, vn, xx = _contas(), _vn(), 50.0
    g = xx / 0.05
    antes = dict(c)
    for mec in x.MECANICAS:
        d, vn2 = x.injeta(mec, c, vn, T, xx, g if mec == "margem" else None, largo)
        assert c == antes and vn == _vn()  # cópias: os dados não mudam
        assert math.isclose(_balanco(d), _balanco(c))
        assert d["caixa_operacional"] == c["caixa_operacional"]
        assert vn2[(v1.CAIXA, T, "0")] == vn[(v1.CAIXA, T, "0")]
        assert d["lucro_liquido"] == c["lucro_liquido"] + xx  # type: ignore[operator]
        assert d["lucro_operacoes_continuadas"] == c["lucro_operacoes_continuadas"] + xx  # type: ignore[operator]
        assert d["despesas_vendas"] == c["despesas_vendas"] and d["emprestimos_lp"] == c["emprestimos_lp"]
    d, vn2 = x.injeta("despesa", c, vn, T, xx, None, largo)
    assert d["passivo_circulante"] == 200.0 and d["ativo_total"] == 1000.0 and d["receita_liquida"] == 900.0
    assert (d["fornecedores"], vn2[(PAG, T, "4")]) == ((160.0, -40.0) if largo else (210.0, 10.0))
    d, vn2 = x.injeta("receita", c, vn, T, xx)
    novos = (d["receita_liquida"], d["contas_a_receber"], d["ativo_total"], d["resultado_bruto"])
    assert novos == (950.0, 350.0, 1050.0, 350.0)
    assert d["custo_vendas"] == -600.0 and d["fornecedores"] == 210.0 and vn2[(REC, T, "4")] == 65.0
    d, vn2 = x.injeta("margem", c, vn, T, xx, g)
    assert (d["receita_liquida"], d["custo_vendas"], d["resultado_bruto"]) == (1900.0, -1550.0, 350.0)
    assert (d["fornecedores"], d["passivo_circulante"], d["ativo_total"]) == (1160.0, 1200.0, 2000.0)
    assert (vn2[(REC, T, "4")], vn2[(PAG, T, "4")]) == (1015.0, 960.0)


def test_conta_ausente_continua_ausente_e_fluxo_ausente_tambem() -> None:
    c = _contas(patrimonio_liquido=None, passivo_total=None)
    vn = {k: v for k, v in _vn().items() if k[0] != REC}
    d, vn2 = x.injeta("receita", c, vn, T, 10.0)
    assert d["patrimonio_liquido"] is None and d["passivo_total"] is None and (REC, T, "4") not in vn2
    with pytest.raises(ValueError):
        x.injeta("margem", c, vn, T, 10.0)


def test_elegibilidade_pela_ordem_da_ficha_no_maior_tamanho() -> None:
    c, c1 = _contas(), _anterior()
    assert x.motivo("despesa", c, _contas(ativo_total=None), False, 0.1) == "ativo_anterior_ausente_ou_nao_positivo"
    assert x.motivo("despesa", c, c1, False, math.nan) is None
    assert x.motivo("despesa", _contas(passivo_circulante=94.0), c1, False, 0.1) == "passivo_circulante_abaixo_de_10"
    assert x.motivo("despesa", _contas(passivo_circulante=95.0), c1, False, 0.1) is None  # 10% de 950
    assert x.motivo("despesa", _contas(fornecedores=90.0), c1, True, 0.1) == "fornecedores_abaixo_de_10"
    assert x.motivo("despesa", _contas(fornecedores=90.0), c1, False, 0.1) is None
    assert x.motivo("receita", _contas(contas_a_receber=None), c1, False, 0.1) == "recebiveis_ausentes"
    assert x.motivo("receita", c, c1, False, math.nan) is None
    assert x.motivo("margem", c, c1, False, math.nan) == "sem_margem_mediana"
    assert x.motivo("margem", c, c1, False, -0.01) == "margem_mediana_nao_positiva"
    assert x.motivo("margem", _contas(custo_vendas=None), c1, False, 0.1) == "custo_ausente"
    assert x.motivo("margem", c, c1, False, 0.05) is None
    assert set(x.MOTIVOS) == set(x.MECANICAS)


def test_margem_mediana_dos_outros_exercicios_com_pelo_menos_3() -> None:
    cd = np.array([1, 1, 1, 1, 1, 2, 2, 2])
    ex = np.array([2011, 2012, 2013, 2014, 2014, 2011, 2012, 2013])
    lucro = np.array([1.0, 2.0, 3.0, 4.0, 5.0, 1.0, 1.0, 1.0])
    receita = np.array([10.0, 10.0, 10.0, 10.0, 10.0, 10.0, 10.0, -5.0])
    m = x.margens_medianas(cd, ex, lucro, receita)
    assert math.isclose(m[0], 0.35)  # 2012, 2013 e as duas de 2014: mediana de 0,2, 0,3, 0,4 e 0,5
    assert math.isclose(m[3], 0.2)  # a outra de 2014 não conta
    assert math.isnan(m[5]) and math.isnan(m[6])  # receita negativa fora: só 1 outro exercício


# ---- a posição na população limpa ----


def _populacao(rng: np.random.Generator, n: int = 300) -> tuple[np.ndarray, np.ndarray]:
    grupo = rng.integers(0, 4, size=n)
    valor = np.round(rng.normal(size=n), 1)  # com empates
    grupo[rng.random(n) < 0.1] = -1
    return grupo, np.where(grupo >= 0, valor, np.nan)


def test_a_zero_a_posicao_reproduz_decis_e_percentis() -> None:
    rng = np.random.default_rng(7)
    grupo, valor = _populacao(rng)
    pop = x.Populacao(grupo, np.nan_to_num(valor))
    i = np.flatnonzero(grupo >= 0)
    s = pd.DataFrame({"exercicio": np.where(grupo >= 0, grupo, 99), "v": valor})
    assert (pop.decil(i, valor[i]) == e5.decis(s, "v")[i]).all()
    assert (pop.decil(i, valor[i]) == pa.decis(grupo, np.where(grupo >= 0, valor, np.nan))[i]).all()
    assert np.array_equal(pop.percentil(i, valor[i]), e5.percentis(s, "v")[i])
    cel = np.array([f"{g}|x" if g >= 0 else "" for g in grupo], dtype=object)
    assert (pop.decil(i, valor[i]) == v2.decis_na_celula(cel, valor)[i]).all()
    assert (x.codigos(cel) >= 0).sum() == len(i)


def test_trocar_um_valor_e_o_mesmo_que_refazer_com_so_ele_trocado() -> None:
    rng = np.random.default_rng(11)
    grupo, valor = _populacao(rng)
    pop = x.Populacao(grupo, np.nan_to_num(valor))
    membros = np.flatnonzero(grupo >= 0)
    for k in rng.choice(membros, size=60, replace=False):
        novo = float(rng.choice([valor[k] + 0.3, valor[k] - 2.0, 5.0, float(rng.choice(valor[membros]))]))
        trocado = valor.copy()
        trocado[k] = novo
        s = pd.DataFrame({"exercicio": np.where(grupo >= 0, grupo, 99), "v": trocado})
        assert pop.decil(np.array([k]), np.array([novo]))[0] == e5.decis(s, "v")[k]
        assert pop.percentil(np.array([k]), np.array([novo]))[0] == e5.percentis(s, "v")[k]
    with pytest.raises(ValueError):
        pop.decil(np.flatnonzero(grupo < 0)[:1], np.array([0.0]))


def test_alertas_do_v1_com_os_limites_fixos() -> None:
    v = {"mscore": np.array([-1.0, -2.0, np.nan, -2.0]), "dpo": np.array([5.0, 9.9, 10.0, np.nan]),
         "juro": np.array([0.0, 10.0, np.nan, 10.5])}  # fmt: skip
    a = x.alertas_do_v1(v, np.array([2011] * 4), {2011: 10.0})
    assert a["mscore"].tolist() == [True, False, False, False]
    assert a["dpo"].tolist() == [False, False, True, False]
    assert a["juro"].tolist() == [False, False, False, True]
    assert a["v1"].tolist() == [True, False, True, True]


# ---- os controles negativos exatos e a injeção de 0%, pelas funções congeladas ----


def _sinais(c: Any, vn: Any) -> dict[str, float]:
    return x.valores(c, _anterior(), vn, T, T1, DIAS, DT)


def test_os_controles_exatos_dao_zero_pelas_funcoes_congeladas() -> None:
    c, vn = _contas(), _vn()
    limpo = _sinais(c, vn)
    assert all(math.isfinite(limpo[k]) for k in x.VALORES)
    for p in (0.01, 0.10):
        xx = p * 950.0
        d, vn2 = x.injeta("despesa", c, vn, T, xx, None, False)
        depois = _sinais(d, vn2)
        assert (depois["R2a"], depois["R2b"], depois["R4"], depois["juro"]) == (
            limpo["R2a"], limpo["R2b"], limpo["R4"], limpo["juro"])  # fmt: skip
        assert depois["TATA"] > limpo["TATA"] and depois["dpo"] == limpo["dpo"]
        d, vn2 = x.injeta("despesa", c, vn, T, xx, None, True)
        depois = _sinais(d, vn2)
        assert math.isclose(depois["R4"], limpo["R4"], rel_tol=1e-12) and depois["R2b"] == limpo["R2b"]
        assert depois["R2a"] < limpo["R2a"] and depois["dpo"] < limpo["dpo"] and depois["juro"] == limpo["juro"]
        for mec, g in (("receita", None), ("margem", xx / 0.05)):
            d, vn2 = x.injeta(mec, c, vn, T, xx, g)
            depois = _sinais(d, vn2)
            assert depois["juro"] == limpo["juro"] and depois["DSRI"] != limpo["DSRI"]
        d, vn2 = x.injeta("receita", c, vn, T, 0.0)
        assert _sinais(d, vn2) == limpo


def _universo(rng: np.random.Generator) -> tuple[pd.DataFrame, dict[str, np.ndarray]]:
    linhas = [{"exercicio": a, "cd_cvm": k, "sic": 2000 if k % 2 else 3500} for a in (2011, 2012) for k in range(40)]
    s = pd.DataFrame(linhas)
    n = len(s)
    vals = {k: np.round(rng.normal(size=n), 2) for k in x.VALORES}
    vals["mscore"] = rng.normal(-2.0, 0.6, size=n)
    vals["juro"] = rng.normal(5.0, 4.0, size=n)
    for k in ("R4", "dpo", "TATA"):
        vals[k][rng.random(n) < 0.1] = np.nan
    return s, vals


def test_a_injecao_de_zero_reproduz_os_alertas_e_uma_troca_muda_so_quem_deve() -> None:
    rng = np.random.default_rng(3)
    s, vals = _universo(rng)
    lp = x.limpo(s, vals, {2011: 0.8, 2012: 0.9})
    i = np.arange(0, len(s), 2)
    assert x.confere_zero(lp, i, {k: v[i] for k, v in vals.items()}, "teste") == []
    novos = {k: v[i].copy() for k, v in vals.items()}
    novos["R2a"] = novos["R2a"] + 5.0  # muito acima: todos no decil superior da célula
    alertas, _ = x.posiciona(lp, i, novos)
    assert alertas["R2a"].all() and (alertas["R2b"] == lp.alertas["R2b"][i]).all()
    assert x.confere_zero(lp, i, novos, "teste") != []
    largo = np.zeros(len(i), dtype=bool)
    problemas, feitos = x.confere_controle(lp, i, {k: v[i] for k, v in vals.items()}, largo, "despesa", 0.01)
    assert problemas == [] and {f["sinal"] for f in feitos} == {"R2b", "R4", "R2a", "juro"}
    mexido = {k: v[i].copy() for k, v in vals.items()}
    mexido["R2b"] = mexido["R2b"] + 5.0
    assert x.confere_controle(lp, i, mexido, largo, "despesa", 0.01)[0]


def test_medidas_validas_pela_calculabilidade_antes_e_depois() -> None:
    antes = {k: np.array([1.0, 1.0, np.nan, 1.0]) for k in x.VALORES}
    depois = {k: v.copy() for k, v in antes.items()}
    depois["TATA"] = np.array([1.0, np.nan, np.nan, 1.0])
    depois["juro"] = np.array([1.0, 1.0, 1.0, np.nan])
    medida, calculavel = x.medidas_validas(antes, depois, np.array([50.0, 50.0, np.nan, 50.0]))
    assert medida["C1"].tolist() == [True, False, False, True]
    assert medida["v1"].tolist() == [True, True, False, False]
    assert medida["juro"].tolist() == [True, True, False, False] and calculavel["juro"].tolist() == [1, 1, 0, 1]


# ---- o bootstrap, a leitura e o documento ----


def test_bootstrap_igual_ao_de_secundaria_e_leitura() -> None:
    rng = np.random.default_rng(5)
    cd = rng.integers(100, 140, size=200)
    d = rng.integers(-1, 2, size=200).astype(float)
    nosso = x.bootstrap(cd, d, 300, 20270430)
    deles = secundaria.bootstrap_por_companhia(cd.astype(str), {"d": lambda idx: float(d[idx].mean())}, 300, 20270430)
    assert np.allclose(nosso, deles["d"], rtol=1e-12, atol=1e-15)
    assert (x.leitura([0.01, 0.02]), x.leitura([-0.01, 0.02]), x.leitura([-0.02, -0.01])) == x.LEITURAS
    assert x.leitura([0.0, 0.0]) == "sem_diferenca_distinguivel"
    m = x.mede(np.array([0, 0, 1, 1], bool), np.array([1, 0, 1, 0], bool), np.array([1, 2, 3, 4]), 50, 1)
    assert (m["taxa_antes"], m["taxa_depois"], m["entram"], m["saem"]) == (0.5, 0.5, 0.5, 0.5)
    assert x.conta(3) == x.MENOS_DE_5 and x.conta(0) == 0 and x.conta(7) == 7


def _resultado_sintetico() -> dict[str, Any]:
    rng = np.random.default_rng(9)
    s, vals = _universo(rng)
    lp = x.limpo(s, vals, {2011: 0.8, 2012: 0.9})
    n = len(s)
    elegiveis = {"despesa": np.arange(n), "receita": np.arange(0, n, 2), "margem": np.arange(1, n, 2)}
    depois = {}
    for mec, i in elegiveis.items():
        for p in x.TAMANHOS:
            novos = {k: v[i].copy() for k, v in vals.items()}
            if mec != "despesa":
                novos["R2a"] = novos["R2a"] + 30 * p
                novos["mscore"] = novos["mscore"] + 10 * p
            depois[mec, p] = novos
    im = elegiveis["margem"]
    receita = np.full(n, 100.0)
    ativo = np.full(len(im), 200.0)
    g = {p: p * ativo / rng.uniform(0.01, 0.2, size=len(im)) for p in x.TAMANHOS}
    motivos = {mec: np.where(np.isin(np.arange(n), i), "", x.MOTIVOS[mec][0]).astype(object)
               for mec, i in elegiveis.items()}  # fmt: skip
    controles = [{"mecanica": "despesa", "tamanho": 0.01, "sinal": "R2b", "onde": "todas", "empresa_anos": n,
                  "alertas_que_mudam": 0, "maior_desvio_relativo": 0.0}]  # fmt: skip
    return {
        "id": x.ID,
        "versao_da_ficha": x.VERSAO,
        "rotulo": {"pt": "exploratório, não registrado", "en": "exploratory, not registered"},
        "usa_desfecho": False,
        "exercicios": [2011, 2012],
        "universo": {"empresa_anos": n, "companhias": int(s.cd_cvm.nunique())},
        "conferencias": {"universo_e_taxa_do_v1": "bate", "execucao_limpa": "bate",
                         "injecao_de_zero": {m: len(i) for m, i in elegiveis.items()},
                         "controles_negativos": controles},  # fmt: skip
        "elegibilidade": {mec: x._por_mecanica(motivos[mec], s, mec) for mec in x.MECANICAS},
        **x.mede_tudo(s, lp, elegiveis, depois, g, receita, ativo, 50, 20270430),
    }


def test_resultado_sintetico_publicavel_e_documento_igual_em_pt_e_en() -> None:
    res = _resultado_sintetico()
    assert saida.problemas(res) == []
    principais = res["medidas"]["celulas"]
    assert {c["mecanica"] for c in principais} == set(x.MECANICAS)
    despesa = [c for c in principais if c["mecanica"] == "despesa"]
    assert all(c["diferenca"] == 0 and c["leitura"] == "sem_diferenca_distinguivel" for c in despesa)
    r2a = [c for c in principais if c["mecanica"] == "receita" and c["sinal"] == "R2a"]
    assert r2a and all(c["marcado"] == (c["leitura"] == "sensivel") for c in r2a)
    assert all(c["recorte"] for c in res["recorte_da_margem"]["medidas"]["celulas"])
    pt, en = textos.documento(res, "pt"), textos.documento(res, "en")
    assert numeros(pt, "pt") == numeros(en, "en")
    assert "Exploratório, não registrado" in pt and "Exploratory, not registered" in en
    assert "recorte" in pt and "subset" in en and "fraud" not in (pt + en).lower()
    # O relatório curto foi escrito para o resultado de 14/12/2026: num resultado sintético, as premissas falham.
    assert textos.premissas_da_leitura(res) != []
    with pytest.raises(ValueError, match="a leitura do relatório não vale"):
        textos.relatorio(res, "pt")


def test_resultado_real_com_documentos_e_relatorio_iguais_aos_gerados() -> None:
    caminho = registro.RESULTADOS / f"{x.ID}-v{x.VERSAO}.json"
    if not caminho.exists():
        pytest.skip("o US-EXP-010 ainda não rodou")
    res = json.loads(caminho.read_text(encoding="utf-8"))
    assert saida.problemas(res) == [] and not res["usa_desfecho"]
    assert res["execucao"]["commit"] == "e60f1e523e3a586bc3f65652459a4fdf2fb93709"  # a implementação enviada
    assert all(c["alertas_que_mudam"] == 0 for c in res["conferencias"]["controles_negativos"])
    for lang, destino in x.DOCUMENTOS.items():
        assert destino.read_text(encoding="utf-8") == x.documento(res, lang)
    assert textos.premissas_da_leitura(res) == []
    for lang, destino in x.RELATORIOS.items():
        assert destino.read_text(encoding="utf-8") == x.relatorio(res, lang)
    assert numeros(x.documento(res, "pt"), "pt") == numeros(x.documento(res, "en"), "en")
    assert numeros(x.relatorio(res, "pt"), "pt") == numeros(x.relatorio(res, "en"), "en")
    for texto in (x.relatorio(res, "pt"), x.relatorio(res, "en")):
        assert "fraud" not in texto.lower() and "Roberto" in texto
    # O relatório foi escrito para este resultado: uma afirmação que deixa de valer impede que ele seja gerado.
    outro = copy.deepcopy(res)
    r4 = next(
        c for c in outro["medidas"]["celulas"] if (c["mecanica"], c["sinal"], c["tamanho"]) == ("receita", "R4", 0.1)
    )
    r4["leitura"] = "sensivel"
    assert textos.premissas_da_leitura(outro) == ["receita: o R2b, o R2a e o R4 contrários em todos os tamanhos"]
    with pytest.raises(ValueError, match="o R2b, o R2a e o R4 contrários"):
        x.relatorio(outro, "pt")


# ---- a barreira, o registro e a ficha ----


def test_o_modulo_nao_importa_nada_da_confirmacao_e_esta_registrado() -> None:
    for mod in (x, textos):
        arvore = ast.parse(inspect.getsource(mod))
        importados = [n.module or "" for n in ast.walk(arvore) if isinstance(n, ast.ImportFrom)]
        importados += [a.name for n in ast.walk(arvore) if isinstance(n, ast.Import) for a in n.names]
        assert not any("confirmacao_eua" in m for m in importados)
    assert eua.EXPERIMENTOS["US-EXP-010"] == "us_exp_010"
    f = registro.le(registro.PASTA / "US-EXP-010-v1.json")
    assert f["aprovacao"]["data"] == "2026-12-14" and not f["usa_desfecho"]
    assert (f["semente"], f["reamostragens"]) == (20270430, 10000)
    assert x.TAMANHOS == (0.01, 0.02, 0.05, 0.10) and x.MAIOR == 0.10
    assert "positiva" not in x.COLUNAS and set(f["entradas"]) == {"fsds", "tabela_eua"}
    assert {c[:2] for c in x.CONTROLES_EXATOS} == {("despesa", "R2b"), ("despesa", "R4"), ("despesa", "R2a"),
                                                  *((m, "juro") for m in x.MECANICAS)}  # fmt: skip
