"""O BR-EXP-001 (ficha docs/laboratorio/brasil/BR-EXP-001-v1.json, aprovada por Roberto em 14/12/2026 com dois
ajustes): a injeção à mão, a elegibilidade, a margem mediana, os sinais refeitos contra os das funções congeladas, os
controles negativos, o bootstrap por companhia com a fração das que entram (ajuste 1) e o experimento inteiro sobre uma
base sintética lida pela reserva do Brasil, com a execução limpa conferida contra `sinais_amostra.calcula` congelada,
rodada na mesma base; e as conferências falhando de propósito, quando nada é medido. Só dados sintéticos: nada da base
real é lido."""

from __future__ import annotations

import copy
import json
import math
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest

from chiocca import cdi, grupos, metricas, sinais_amostra, variaveis
from chiocca.laboratorio import brasil, eua, ficha_br, procedencia, registro, reserva_br, saida
from chiocca.laboratorio.brasil import br_exp_001 as x
from chiocca.laboratorio.brasil import br_exp_001_textos as textos
from chiocca.laboratorio.eua import us_exp_010_textos as eua_textos
from tests.test_v2_docs import numeros

COLUNAS = ["dt_refer", "cd_cvm", "demonstracao", "ordem", "cd_conta", "ds_conta", "valor"]
ANOS = range(2010, 2014)


def _contas(**mais: float | None) -> dict[str, float | None]:
    """As leituras de t de uma empresa-ano, como `variaveis.le_ordem(...).valores`; o balanço fecha (1000 = 300 + 200 +
    500)."""
    c: dict[str, float | None] = {k: None for k in variaveis.CONTAS}
    c |= {
        "ativo_total": 1000.0,
        "ativo_circulante": 400.0,
        "caixa_equivalentes": 50.0,
        "contas_a_receber": 200.0,
        "imobilizado": 450.0,
        "passivo_circulante": 300.0,
        "fornecedores": 120.0,
        "emprestimos_cp": 60.0,
        "passivo_nao_circulante": 200.0,
        "emprestimos_lp": 150.0,
        "patrimonio_liquido": 500.0,
        "receita_liquida": 900.0,
        "custo_vendas": -600.0,
        "resultado_bruto": 300.0,
        "despesas_vendas": -100.0,
        "despesas_gerais_adm": -80.0,
        "ebit": 120.0,
        "despesas_financeiras": -30.0,
        "lucro_operacoes_continuadas": 90.0,
        "lucro_liquido": 90.0,
        "caixa_operacional_apresentado": 110.0,
        "depreciacao": 40.0,
        "juros_pagos_em_6_01": None,
        "caixa_operacional": 110.0,
    }
    return c | mais


def _anterior() -> dict[str, float | None]:
    return _contas(ativo_total=950.0, ativo_circulante=380.0, contas_a_receber=180.0, imobilizado=430.0,
                   passivo_circulante=290.0, fornecedores=110.0, emprestimos_cp=55.0, patrimonio_liquido=460.0,
                   receita_liquida=850.0, custo_vendas=-570.0, resultado_bruto=280.0, depreciacao=38.0,
                   lucro_liquido=80.0, lucro_operacoes_continuadas=80.0)  # fmt: skip


def _tem(d: dict[str, float | None], **esperado: float) -> bool:
    return {k: d[k] for k in esperado} == esperado


def _balanco(c: dict[str, Any]) -> float:
    return float(c["ativo_total"] - c["passivo_circulante"] - c["passivo_nao_circulante"] - c["patrimonio_liquido"])


# ---- a injeção ----


def test_cada_mecanica_a_mao_fecha_o_balanco_e_nao_mexe_no_caixa() -> None:
    c, xx = _contas(), 50.0
    antes = dict(c)
    for mec in x.MECANICAS:
        d = x.injeta(mec, c, xx, 500.0 if mec == "margem" else None)
        assert c == antes  # uma cópia: as contas lidas não mudam
        assert _balanco(d) == _balanco(c) == 0.0
        assert _tem(d, caixa_equivalentes=50.0, caixa_operacional=110.0, caixa_operacional_apresentado=110.0)
        assert _tem(d, ebit=170.0, lucro_operacoes_continuadas=140.0, lucro_liquido=140.0, patrimonio_liquido=550.0)
        assert _tem(d, despesas_vendas=-100.0, despesas_gerais_adm=-80.0, despesas_financeiras=-30.0)
        assert _tem(d, emprestimos_cp=60.0, emprestimos_lp=150.0, imobilizado=450.0, depreciacao=40.0)
    d = x.injeta("despesa", c, xx)
    assert _tem(d, passivo_circulante=250.0, ativo_total=1000.0, receita_liquida=900.0, fornecedores=120.0)
    d = x.injeta("receita", c, xx)
    assert _tem(d, receita_liquida=950.0, contas_a_receber=250.0, ativo_circulante=450.0, ativo_total=1050.0)
    assert _tem(d, resultado_bruto=350.0, custo_vendas=-600.0, fornecedores=120.0, passivo_circulante=300.0)
    # a margem: G = 500 e o custo G − X = 450, que vai para fornecedores pela proporção p = 120 ÷ 600 = 0,2
    d = x.injeta("margem", c, xx, 500.0)
    assert _tem(d, receita_liquida=1400.0, contas_a_receber=700.0, ativo_circulante=900.0, ativo_total=1500.0)
    assert _tem(d, custo_vendas=-1050.0, resultado_bruto=350.0, fornecedores=210.0, passivo_circulante=750.0)
    assert x.proporcao_de_fornecedores(d) == x.proporcao_de_fornecedores(c) == 0.2
    # o custo positivo (como entregue por algumas companhias) também sobe G − X em valor absoluto
    d = x.injeta("margem", _contas(custo_vendas=600.0), xx, 500.0)
    assert _tem(d, custo_vendas=1050.0, fornecedores=210.0)


def test_conta_ausente_continua_ausente_e_a_margem_exige_g_e_p() -> None:
    c = _contas(patrimonio_liquido=None, ebit=None, contas_a_receber=None)
    for mec in x.MECANICAS:
        d = x.injeta(mec, c, 10.0, 100.0 if mec == "margem" else None)
        assert d["patrimonio_liquido"] is None and d["ebit"] is None and d["contas_a_receber"] is None
    with pytest.raises(ValueError, match="a margem precisa"):
        x.injeta("margem", _contas(), 10.0)
    with pytest.raises(ValueError, match="a margem precisa"):
        x.injeta("margem", _contas(fornecedores=None), 10.0, 100.0)
    with pytest.raises(ValueError, match="mecânica desconhecida"):
        x.injeta("imposto", _contas(), 10.0)
    assert x.proporcao_de_fornecedores(_contas(custo_vendas=0.0)) is None


def test_elegibilidade_pela_ordem_da_ficha_no_maior_tamanho() -> None:
    c, c1, m = _contas(), _anterior(), 0.1  # X = 10% de 950 = 95
    for mec in x.MECANICAS:
        for t1 in (_contas(ativo_total=None), _contas(ativo_total=0.0)):
            assert x.motivo(mec, c, t1, m) == "ativo_anterior_ausente_ou_nao_positivo"
        assert x.motivo(mec, c, c1, m) is None
    assert x.motivo("despesa", _contas(passivo_circulante=None), c1, m) == "passivo_circulante_ausente"
    # o passivo circulante fora de fornecedores e de empréstimos: 300 − 120 − 60 = 120 ≥ 95; 274 − 180 = 94 < 95
    assert x.motivo("despesa", _contas(passivo_circulante=274.0), c1, m) == x.MOTIVOS["despesa"][2]
    assert x.motivo("despesa", _contas(passivo_circulante=275.0), c1, m) is None
    assert x.motivo("despesa", _contas(passivo_circulante=95.0, fornecedores=None, emprestimos_cp=None), c1, m) is None
    assert x.motivo("despesa", _contas(receita_liquida=None), c1, m) is None
    for mec in ("receita", "margem"):
        assert x.motivo(mec, _contas(receita_liquida=None, contas_a_receber=None), c1, m) == "receita_ausente"
        assert x.motivo(mec, _contas(contas_a_receber=None, custo_vendas=None), c1, m) == "recebiveis_ausentes"
    assert x.motivo("receita", _contas(custo_vendas=None, fornecedores=None), c1, math.nan) is None
    assert x.motivo("margem", _contas(custo_vendas=None), c1, m) == "custo_ausente_ou_zero"
    assert x.motivo("margem", _contas(custo_vendas=0.0), c1, m) == "custo_ausente_ou_zero"
    assert x.motivo("margem", _contas(fornecedores=None), c1, m) == "fornecedores_ausentes"
    assert x.motivo("margem", _contas(fornecedores=601.0), c1, m) == "proporcao_de_fornecedores_fora_de_0_a_1"
    assert x.motivo("margem", _contas(fornecedores=-1.0), c1, m) == "proporcao_de_fornecedores_fora_de_0_a_1"
    assert x.motivo("margem", _contas(fornecedores=600.0), c1, m) is None
    assert x.motivo("margem", c, c1, math.nan) == "sem_margem_mediana"
    assert x.motivo("margem", c, c1, 0.0) == x.motivo("margem", c, c1, -0.1) == "margem_mediana_nao_positiva"
    assert all(set(x.MOTIVOS[mec]) >= {"ativo_anterior_ausente_ou_nao_positivo"} for mec in x.MECANICAS)
    with pytest.raises(ValueError, match="mecânica desconhecida"):
        x.motivo("imposto", c, c1, m)


def test_a_regra_do_universo_nao_financeiras_avaliadas_pelo_v1() -> None:
    """A regra comum às três mecânicas: só as não financeiras avaliadas pelo v1 entram."""
    s = pd.DataFrame({"amostra": [x.NF, x.NF, "financeira", x.NF], "avaliada": [True, False, True, True]})
    assert x.universo_da_ficha(s).tolist() == [0, 3]


def test_emenda_3_a_margem_so_com_m_abaixo_de_1() -> None:
    """Emenda 3 de 15/12/2026: na margem, ficam de fora as empresa-anos com m ≥ 1, depois das outras regras da margem
    e antes da regra dos saldos; a despesa e a receita não usam m."""
    c, c1 = _contas(), _anterior()
    for m in (1.0, 1.5, 40.0):
        assert x.motivo("margem", c, c1, m) == "margem_mediana_de_1_ou_mais"
        assert x.motivo("despesa", c, c1, m) is None and x.motivo("receita", c, c1, m) is None
    for m in (0.999, 0.5, 0.01):
        assert x.motivo("margem", c, c1, m) is None
    # a ordem: as regras de antes continuam vindo primeiro
    assert x.motivo("margem", _contas(fornecedores=None), c1, 1.5) == "fornecedores_ausentes"
    assert x.MOTIVOS["margem"].index("margem_mediana_de_1_ou_mais") == x.MOTIVOS["margem"].index(
        "margem_mediana_nao_positiva") + 1  # fmt: skip


def test_saldos_que_ficam_negativos_e_o_custo_que_troca_de_sinal() -> None:
    """A regra do universo da ficha, por conta: um saldo reduzido que fica negativo conta; reduzido sem ficar
    negativo, ou aumentado, não conta; o custo das vendas conta se troca de sinal; o resultado não entra."""
    c = _contas(**{k: 10.0 for k in x.SALDOS})
    assert x.saldos_que_ficam_negativos(c, c) == []
    for k in x.SALDOS:
        assert x.saldos_que_ficam_negativos(c, c | {k: -0.01}) == [k]
        assert x.saldos_que_ficam_negativos(c, c | {k: 0.0}) == []
        assert x.saldos_que_ficam_negativos(c | {k: -5.0}, c | {k: -1.0}) == []  # aumentou
        assert x.saldos_que_ficam_negativos(c | {k: None}, c | {k: None}) == []  # ausente continua ausente
    for antes, depois, troca in ((-600.0, 10.0, True), (600.0, -10.0, True), (-600.0, -1.0, False),
                                 (-600.0, -900.0, False), (-600.0, 0.0, False)):  # fmt: skip
        assert (x.saldos_que_ficam_negativos(c | {"custo_vendas": antes}, c | {"custo_vendas": depois})
                == (["custo_vendas"] if troca else [])), (antes, depois)  # fmt: skip
    for k in ("lucro_liquido", "ebit", "resultado_bruto", "lucro_operacoes_continuadas"):
        assert x.saldos_que_ficam_negativos(c | {k: -5.0}, c | {k: 50.0}) == []
        assert x.saldos_que_ficam_negativos(c | {k: 5.0}, c | {k: -50.0}) == []  # não é saldo do balanço


def test_a_regra_dos_saldos_vale_nas_tres_mecanicas(monkeypatch: pytest.MonkeyPatch) -> None:
    """A regra do universo é julgada por último, depois da injeção no maior tamanho, nas três mecânicas."""
    c, c1, m = _contas(), _anterior(), 0.1
    # na despesa, um fornecedor negativo deixa passar a regra dos 10% e o passivo circulante ficaria negativo:
    # 60 − (−50) = 110 ≥ 95, e 60 − 95 = −35
    t = _contas(passivo_circulante=60.0, fornecedores=-50.0, emprestimos_cp=None)
    assert x.motivo("despesa", t, c1, m) == "saldo_reduzido_ficaria_negativo"
    # na receita e na margem com m < 1, a injeção não reduz saldo nenhum; a regra é conferida assim mesmo
    injecoes = []
    original = x.injeta

    def injeta_negativo(mecanica: str, t: x.Contas, xx: float, g: float | None = None) -> dict[str, float | None]:
        injecoes.append((mecanica, xx, g))
        return original(mecanica, t, xx, g) | {"passivo_circulante": -1.0}

    monkeypatch.setattr(x, "injeta", injeta_negativo)
    for mec in x.MECANICAS:
        assert x.motivo(mec, c, c1, m) == "saldo_reduzido_ficaria_negativo"
    xx = x.MAIOR * 950.0
    assert injecoes == [("despesa", xx, None), ("receita", xx, None), ("margem", xx, xx / m)]


def test_o_que_aconteceu_na_margem_com_m_acima_de_1() -> None:
    """O caso que parou a segunda execução: com m > 1, o custo da receita fictícia é negativo, e um custo das vendas
    pequeno troca de sinal no maior tamanho. A regra dos saldos o pegaria; a emenda 3 o tira antes."""
    c, c1 = _contas(custo_vendas=-20.0, fornecedores=15.0), _anterior()
    xx = x.MAIOR * 950.0  # 95; com m = 1,5, G = 63,3 e G − X = −31,7
    d = x.injeta("margem", c, xx, xx / 1.5)
    assert set(x.saldos_que_ficam_negativos(c, d)) == {"custo_vendas", "fornecedores"}
    assert x.motivo("margem", c, c1, 1.5) == "margem_mediana_de_1_ou_mais"
    # com m < 1, a mesma empresa-ano recebe a margem: nada é reduzido
    d = x.injeta("margem", c, xx, xx / 0.5)
    assert x.saldos_que_ficam_negativos(c, d) == [] and x.motivo("margem", c, c1, 0.5) is None


def test_margem_mediana_dos_outros_exercicios_com_pelo_menos_3() -> None:
    cd = np.array(["a"] * 4 + ["b"] * 3)
    ex = np.array([2010, 2011, 2012, 2013, 2010, 2011, 2012])
    lucro = np.array([10.0, 20.0, 30.0, 40.0, 5.0, 5.0, 5.0])
    receita = np.full(7, 100.0)
    m = x.margens_medianas(cd, ex, lucro, receita)
    assert m[:4] == pytest.approx([0.3, 0.3, 0.2, 0.2]) and np.isnan(m[4:]).all()
    # a receita ≤ 0 ou ausente sai da mediana dos outros exercícios
    receita[3] = 0.0
    m = x.margens_medianas(cd, ex, lucro, receita)
    assert np.isnan(m[:3]).all() and m[3] == pytest.approx(0.2)
    lucro[0] = np.nan
    assert np.isnan(x.margens_medianas(cd, ex, lucro, np.full(7, 100.0))[1:4]).all()


# ---- os sinais refeitos pelas funções congeladas ----


def _linhas(cd: str, dt: str, ordem: str, v: dict[str, float | None]) -> list[tuple[Any, ...]]:
    """As linhas da base (formato de data/base/contas_{ano}.csv.gz) de uma ordem de uma empresa-ano."""
    out: list[tuple[Any, ...]] = []
    for nome, (dem, codigo) in variaveis.CONTAS.items():
        if (valor := v.get(nome)) is not None:
            out.append((dt, cd, "DFC_MI" if dem == "DFC" else dem, ordem, codigo, nome, valor))
    if (dep := v.get("depreciacao")) is not None:
        out.append((dt, cd, "DFC_MI", ordem, "6.01.01.02", "Depreciação", dep))
    return out


def _empresa_ano(cd: str, dt: str, t: dict[str, float | None], t1: dict[str, float | None]) -> pd.DataFrame:
    return pd.DataFrame(_linhas(cd, dt, variaveis.ULTIMO, t) + _linhas(cd, dt, variaveis.PENULTIMO, t1),
                        columns=COLUNAS)  # fmt: skip


@pytest.mark.parametrize("falta", [None, "depreciacao", "fornecedores", "emprestimos_cp"])
def test_os_sinais_refeitos_sao_os_das_funcoes_congeladas(falta: str | None) -> None:
    t = _contas() if falta is None else _contas(**{falta: None})
    c = _empresa_ano("100", "2012-12-31", t, _anterior())
    congelado = sinais_amostra.sinais_nao_financeira(c, "2012-12-31")
    lt, lt1 = variaveis.le_ordem(c, variaveis.ULTIMO).valores, variaveis.le_ordem(c, variaveis.PENULTIMO).valores
    assert lt == t  # a leitura sintética é a das contas à mão
    refeito = x.valores(lt, lt1, cdi.medio("2012-12-31"))
    for k in x.VALORES:
        esperado = math.nan if congelado[k] is None else congelado[k]
        assert x._iguais(np.array([refeito[k]]), np.array([esperado]))[0], k
    assert math.isnan(refeito["mscore"]) == (falta == "depreciacao")
    assert math.isnan(refeito["juro"]) == (falta == "emprestimos_cp")
    assert math.isnan(x.valores(lt, lt1, None)["juro"])


@pytest.mark.parametrize("tamanho", [*x.TAMANHOS, 0.5])
def test_os_controles_exatos_sao_iguais_pelas_funcoes_congeladas(tamanho: float) -> None:
    t, t1, taxa = _contas(), _anterior(), cdi.medio("2012-12-31")
    limpo = x.valores(t, t1, taxa)
    a1 = t1["ativo_total"]
    assert a1 is not None
    xx = tamanho * a1
    for mec in x.MECANICAS:
        depois = x.valores(x.injeta(mec, t, xx, xx / 0.1 if mec == "margem" else None), t1, taxa)
        for m2, k in x.CONTROLES_EXATOS:
            if m2 == mec:
                tol = x.TOLERANCIA_DO_DPO_NA_MARGEM if (m2, k) == ("margem", "dpo") else 0.0
                assert abs(depois[k] - limpo[k]) < tol or depois[k] == limpo[k], (mec, k)
        assert depois["mscore"] > limpo["mscore"]  # o M-score responde nas três
    assert x.valores(x.injeta("despesa", t, 0.0), t1, taxa) == limpo


@pytest.mark.parametrize("n", [31, 41, 51])
def test_o_dpo_na_margem_com_a_emenda_quando_o_percentil_90_e_um_dos_valores(n: int) -> None:
    """Emenda de 15/12/2026, item 4 da resposta de Roberto: com n saltos do DPO calculáveis e n − 1 múltiplo de 10, o
    percentil 90 limpo é um dos valores. Uma variação de arredondamento na margem abaixo de 1e-9 dia que o deixaria
    abaixo do limite não troca o alerta (vale o valor limpo, também nas medidas); uma variação maior continua sendo
    "controle negativo falhou"; na despesa, o salto do DPO tem de ser igual, exatamente."""
    dpo = pd.Series(np.arange(n, dtype=float) * 1.5)
    k90 = (n - 1) * 9 // 10
    alerta, limite = sinais_amostra.decil_superior(dpo)
    assert limite is not None and limite == dpo[k90] and bool(alerta[k90]) and not bool(alerta[k90 - 1])
    ex = np.full(n, 2010)
    limpos = {k: (dpo.to_numpy() if k == "dpo" else np.zeros(n)) for k in x.VALORES}
    alertas = x.alertas_do_v1(limpos, ex, {2010: limite})
    assert alertas["dpo"].sum() == n - k90
    arredondado = copy.deepcopy(limpos)
    arredondado["dpo"][k90] = np.nextafter(limite, 0.0)
    assert x.alertas_do_v1(arredondado, ex, {2010: limite})["dpo"].sum() == n - k90 - 1  # sem a emenda, trocaria
    problemas, feitos = x.confere_controle(limpos, alertas, ex, arredondado, {2010: limite}, "margem", 0.01)
    assert problemas == []
    dpo_feito = next(f for f in feitos if f["valor"] == "dpo")
    assert dpo_feito["valores_que_mudam"] == 0 and dpo_feito["alertas_que_mudam"] == 0
    assert 0 < dpo_feito["maior_desvio_absoluto"] < x.TOLERANCIA_DO_DPO_NA_MARGEM
    medido = x.com_a_emenda_do_dpo("margem", arredondado, limpos)
    assert (medido["dpo"] == limpos["dpo"]).all()
    assert (x.alertas_do_v1(medido, ex, {2010: limite})["dpo"] == alertas["dpo"]).all()
    # uma variação maior que o arredondamento: o controle falha, e nada é medido
    maior = copy.deepcopy(limpos)
    maior["dpo"][k90] = limite - 1e-6
    problemas, _ = x.confere_controle(limpos, alertas, ex, maior, {2010: limite}, "margem", 0.01)
    assert problemas == ["controle negativo falhou: dpo na margem a 1% (1 valores e 1 alertas mudam)"]
    # na despesa e na receita, sem emenda: o arredondamento também falha
    problemas, _ = x.confere_controle(limpos, alertas, ex, arredondado, {2010: limite}, "despesa", 0.01)
    assert problemas == ["controle negativo falhou: dpo na despesa a 1% (1 valores e 1 alertas mudam)"]
    assert x.com_a_emenda_do_dpo("receita", arredondado, limpos)["dpo"][k90] == np.nextafter(limite, 0.0)


def test_o_dpo_da_margem_so_troca_abaixo_de_1e_9_dia() -> None:
    limpo = np.array([10.0, 10.0, 10.0, np.nan, 10.0, np.nan])
    novo = np.array([10.0 + 5e-10, 10.0 - 1e-9, 10.0 + 2e-9, np.nan, np.nan, 3.0])
    assert x.TOLERANCIA_DO_DPO_NA_MARGEM == 1e-9
    feito = x.dpo_da_margem(novo, limpo)
    assert feito[0] == 10.0 and feito[1] == 10.0 - 1e-9 and feito[2] == 10.0 + 2e-9
    assert np.isnan(feito[3]) and np.isnan(feito[4]) and feito[5] == 3.0  # o não calculável fica como está


def test_alertas_do_v1_com_os_limites_fixos() -> None:
    v = {"mscore": np.array([-1.0, -2.0, np.nan, -1.78, -3.0]), "dpo": np.array([5.0, 9.0, 10.0, np.nan, 2.0]),
         "juro": np.array([np.nan, 1.0, 10.5, 10.0, 3.0])}  # fmt: skip
    a = x.alertas_do_v1(v, np.array([2010, 2010, 2011, 2011, 2012]), {2010: 9.0, 2011: 10.0, 2012: None})
    assert a["mscore"].tolist() == [True, False, False, False, False]
    assert a["dpo"].tolist() == [False, True, True, False, False]  # o limite incluído; sem limite, sem alerta
    assert a["juro"].tolist() == [False, False, True, False, False]
    assert a["v1"].tolist() == [True, True, True, False, False]


def test_medidas_validas_pela_calculabilidade_antes_e_depois() -> None:
    nan = np.nan
    antes = {"mscore": np.array([1.0, nan, 1.0, 1.0]), "dpo": np.array([1.0, 1.0, nan, 1.0]),
             "juro": np.array([1.0, 1.0, 1.0, nan])}  # fmt: skip
    depois = {"mscore": np.array([1.0, nan, nan, 1.0]), "dpo": np.array([1.0, 1.0, nan, 1.0]),
              "juro": np.array([1.0, 1.0, 1.0, 1.0])}  # fmt: skip
    medida, calculavel = x.medidas_validas(antes, depois)
    assert medida["v1"].tolist() == [True, True, False, False]
    assert medida["mscore"].tolist() == [True, False, False, True] and medida["juro"].tolist() == [True] * 3 + [False]
    assert calculavel["v1"].all() and calculavel["dpo"].tolist() == [True, True, False, True]


# ---- as conferências e os controles, falhando de propósito ----


def test_confere_zero_e_controle_acusam_qualquer_diferenca() -> None:
    ex = np.array([2010, 2010, 2011])
    limpos = {k: np.array([1.0, np.nan, 2.0]) for k in x.VALORES}
    limite = {2010: 1.0, 2011: 2.0}
    alertas = x.alertas_do_v1(limpos, ex, limite)
    novos = copy.deepcopy(limpos)
    assert x.confere_zero(limpos, alertas, ex, novos, limite, "despesa") == []
    problemas, feitos = x.confere_controle(limpos, alertas, ex, novos, limite, "despesa", 0.05)
    assert problemas == [] and len(feitos) == 8 and all(f["valores_que_mudam"] == 0 for f in feitos)
    assert {f["valor"] for f in feitos} == {k for m, k in x.CONTROLES_EXATOS if m == "despesa"}
    novos["juro"] = np.array([1.0, np.nan, 2.0 + 1e-12])
    assert x.confere_zero(limpos, alertas, ex, novos, limite, "receita") == [
        "receita a 0%: o juro difere do limpo em 1 empresa-anos"]  # fmt: skip
    problemas, feitos = x.confere_controle(limpos, alertas, ex, novos, limite, "margem", 0.1)
    assert problemas == ["controle negativo falhou: juro na margem a 10% (1 valores e 0 alertas mudam)"]
    juro = next(f for f in feitos if f["valor"] == "juro")
    assert juro["valores_que_mudam"] == 1 and juro["maior_desvio_absoluto"] == pytest.approx(1e-12, abs=1e-15)
    # o salto do DPO na margem a menos de 1e-9 dia; na despesa, exato; um alerta que muda também falha
    novos = copy.deepcopy(limpos)
    novos["dpo"] = np.array([1.0 + 1e-10, np.nan, 2.0])
    assert x.confere_controle(limpos, alertas, ex, novos, limite, "margem", 0.1)[0] == []
    assert x.confere_controle(limpos, alertas, ex, novos, limite, "despesa", 0.1)[0] != []
    novos["dpo"] = np.array([0.5, np.nan, 2.0])
    assert "1 alertas mudam" in x.confere_controle(limpos, alertas, ex, novos, limite, "receita", 0.1)[0][0]
    novos = copy.deepcopy(limpos)
    novos["DSRI"] = np.array([1.0, 0.0, 2.0])  # NaN que vira número também é diferença
    assert x.confere_zero(limpos, alertas, ex, novos, limite, "despesa") != []


# ---- as medidas e o bootstrap por companhia (ajuste 1) ----


def test_bootstrap_da_diferenca_e_da_fracao_nas_mesmas_reamostragens() -> None:
    cd = np.array(["b", "a", "a", "c", "b", "c", "d", "d"])
    antes = np.array([0, 0, 1, 0, 1, 1, 1, 1], dtype=bool)
    depois = np.array([1, 0, 1, 1, 0, 1, 1, 1], dtype=bool)
    d, fora = depois.astype(float) - antes.astype(float), ~antes
    entram = fora & depois
    dif, fracao = x.bootstrap(cd, d, entram, fora, 200, 11)
    rng, codigos = np.random.default_rng(11), sorted(set(cd))
    for b in range(200):
        sorteio = rng.integers(0, len(codigos), size=len(codigos))
        linhas = [i for s in sorteio for i in range(len(cd)) if cd[i] == codigos[s]]
        assert dif[b] == pytest.approx(d[linhas].mean())
        base = fora[linhas].sum()
        assert (math.isnan(fracao[b]) and base == 0) or fracao[b] == pytest.approx(entram[linhas].sum() / base)
    # uma reamostragem só com companhias sem nenhuma fora do alerta: a fração fica sem base (NaN)
    _, fracao = x.bootstrap(np.array(list("aadd")), np.zeros(4), np.array([1, 0, 0, 0.0]), np.array([1, 1, 0, 0.0]),
                            50, 11)  # fmt: skip
    assert np.isnan(fracao).any() and not np.isnan(fracao).all()


def test_mede_com_a_fracao_das_que_entram_e_o_intervalo_do_mesmo_bootstrap() -> None:
    rng = np.random.default_rng(5)
    cd = np.repeat([f"c{i}" for i in range(40)], 3)
    antes = rng.random(120) < 0.3
    depois = antes | (rng.random(120) < 0.4)
    depois[np.flatnonzero(antes)[:3]] = False
    med = x.mede(antes, depois, cd, 300, 20261214)
    dif, fracao = x.bootstrap(cd, depois.astype(float) - antes.astype(float), ~antes & depois, ~antes, 300, 20261214)
    erro, erro_f = float(np.std(dif, ddof=1)), float(np.std(fracao[np.isfinite(fracao)], ddof=1))
    assert (med["empresa_anos"], med["companhias"]) == (120, 40)
    assert med["diferenca"] == pytest.approx(depois.mean() - antes.mean())
    assert med["intervalo_95"] == pytest.approx([med["diferenca"] - x.Z_95 * erro, med["diferenca"] + x.Z_95 * erro])
    assert med["entram"] == pytest.approx((~antes & depois).sum() / (~antes).sum())
    assert med["erro_de_entram"] == pytest.approx(erro_f)
    assert med["intervalo_95_de_entram"] == pytest.approx([med["entram"] - x.Z_95 * erro_f,
                                                           med["entram"] + x.Z_95 * erro_f])  # fmt: skip
    assert med["largura_do_intervalo_de_entram"] == pytest.approx(2 * x.Z_95 * erro_f)
    assert med["saem"] == pytest.approx(3 / antes.sum()) and med["reamostragens_sem_base_de_entram"] == 0
    assert med["leitura"] == x.leitura(med["intervalo_95"]) and "leitura_de_entram" not in med
    # todas em alerta antes: a fração das que entram não tem base, e nada dela é publicado
    tudo = x.mede(np.ones(6, bool), np.ones(6, bool), np.array(list("aabbcc")), 50, 1)
    assert (tudo["entram"], tudo["erro_de_entram"], tudo["intervalo_95_de_entram"]) == (None, None, None)
    assert tudo["reamostragens_sem_base_de_entram"] == 50 and tudo["saem"] == 0.0
    assert x.mede(np.zeros(6, bool), np.zeros(6, bool), np.array(list("aabbcc")), 50, 1)["saem"] is None


def test_leitura_conta_e_comparacao_com_50() -> None:
    assert x.leitura([0.01, 0.02]) == "sensivel" and x.leitura([-0.02, -0.01]) == "na_direcao_contraria"
    assert x.leitura([-0.01, 0.01]) == x.leitura([0.0, 0.01]) == "sem_diferenca_distinguivel"
    assert [x.conta(n) for n in (0, 1, 4, 5, 17)] == [0, "menos de 5", "menos de 5", 5, 17]
    assert textos.comparacao_com_50([0.1, 0.4]) == "abaixo" and textos.comparacao_com_50([0.6, 0.7]) == "acima"
    assert textos.comparacao_com_50([0.4, 0.6]) == "inclui" and textos.comparacao_com_50(None) is None


# ---- o experimento inteiro sobre uma base sintética, pela reserva do Brasil ----


def _leitura(rng: np.random.Generator) -> dict[str, float | None]:
    at = float(rng.uniform(800, 1200))
    receita = at * rng.uniform(0.5, 1.5)
    custo = receita * rng.uniform(0.5, 0.8)
    forn = custo * rng.uniform(0.05, 0.4)
    emp_cp, emp_lp = at * rng.uniform(0.02, 0.1), at * rng.uniform(0.05, 0.2)
    pc = forn + emp_cp + at * rng.uniform(0.0, 0.25)
    pnc = emp_lp + at * rng.uniform(0.0, 0.1)
    ac = at * rng.uniform(0.3, 0.6)
    dv, dga = receita * rng.uniform(0.03, 0.1), receita * rng.uniform(0.03, 0.08)
    dfin = (emp_cp + emp_lp) * rng.uniform(0.03, 0.25)
    bruto = receita - custo
    lucro = bruto - dv - dga - dfin
    dep = at * rng.uniform(0.01, 0.05)
    v = {"ativo_total": at, "ativo_circulante": ac, "caixa_equivalentes": ac * 0.2,
         "contas_a_receber": ac * rng.uniform(0.2, 0.6), "imobilizado": (at - ac) * rng.uniform(0.4, 0.9),
         "passivo_circulante": pc, "fornecedores": forn, "emprestimos_cp": emp_cp, "passivo_nao_circulante": pnc,
         "emprestimos_lp": emp_lp, "patrimonio_liquido": at - pc - pnc, "receita_liquida": receita,
         "custo_vendas": -custo, "resultado_bruto": bruto, "despesas_vendas": -dv, "despesas_gerais_adm": -dga,
         "ebit": bruto - dv - dga, "despesas_financeiras": -dfin, "lucro_operacoes_continuadas": lucro,
         "lucro_liquido": lucro, "caixa_operacional_apresentado": lucro + dep + at * rng.normal(0, 0.05),
         "depreciacao": dep}  # fmt: skip
    return {k: float(val) for k, val in v.items()}


def _monta_base(pasta: Path) -> None:
    """30 companhias de 2010 a 2013, mais duas só com dois exercícios (sem margem mediana), contas ausentes em algumas
    empresa-anos, uma financeira, uma sem receita, uma sem versão da época e uma de outro plano de contas. Nenhum
    exercício tem 31, 41, ... saltos do DPO calculáveis: aí o percentil 90 é um dos valores, e o arredondamento da
    margem pode trocar o alerta dele (`test_o_controle_do_dpo_na_margem_falha_se_o_arredondamento_troca_um_alerta`)."""
    rng = np.random.default_rng(20261215)
    meta: list[dict[str, Any]] = []
    contas: dict[int, list[tuple[Any, ...]]] = {ano: [] for ano in ANOS}
    especiais = {("901", 2011): ("financeira", grupos.FINANCEIRA, "ok", False),
                 ("902", 2011): ("sem_receita", grupos.NAO_FINANCEIRA, "ok", True),
                 ("903", 2011): ("sem_versao", grupos.NAO_FINANCEIRA, "pendente_enet", False),
                 ("904", 2011): ("outro_plano", grupos.NAO_FINANCEIRA, "ok", False)}  # fmt: skip
    empresas = [(f"{100 + i}", ano) for i in range(30) for ano in ANOS]
    empresas += [("905", 2010), ("905", 2011), ("906", 2010), ("906", 2011), *especiais]
    for cd, ano in empresas:
        dt = f"{ano}-12-31"
        tipo, grupo, status, sem_receita = especiais.get((cd, ano), ("normal", grupos.NAO_FINANCEIRA, "ok", False))
        t, t1 = _leitura(rng), _leitura(rng)
        if (cd, ano) == ("100", 2012):
            t["depreciacao"] = None
        if (cd, ano) == ("101", 2013):
            t["fornecedores"] = None
        if (cd, ano) == ("102", 2011):
            t1["ativo_total"] = None
        meta.append({"exercicio": ano, "cd_cvm": cd, "dt_refer": dt, "dt_receb": f"{ano + 1}-03-30", "status": status,
                     "grupo": grupo, "plano": "seguradora" if tipo == "outro_plano" else "nao_financeiro",
                     "sem_receita": sem_receita, "num_doc": f"{cd}{ano}", "tipo": "DFP", "fonte": "dfp",
                     "data_corte": f"{ano + 1}-03-31"})  # fmt: skip
        if status == "ok":
            contas[ano] += _linhas(cd, dt, variaveis.ULTIMO, t) + _linhas(cd, dt, variaveis.PENULTIMO, t1)
    pd.DataFrame(meta).to_csv(pasta / "empresa_ano.csv", index=False)
    for ano, linhas in contas.items():
        pd.DataFrame(linhas, columns=COLUNAS).to_csv(pasta / f"contas_{ano}.csv.gz", index=False)
    (pasta / "contas_2024.csv.gz").write_bytes(b"lacrado: nunca aberto")


@pytest.fixture(scope="module")
def sintetico(tmp_path_factory: pytest.TempPathFactory) -> dict[str, Any]:
    base = tmp_path_factory.mktemp("base")
    _monta_base(base)
    meta = reserva_br.le_empresa_ano(base)
    congelado, _ = sinais_amostra.alertas(sinais_amostra.calcula(meta, base, ANOS))
    registrado = metricas.taxa_por_ano(congelado, sinais_amostra.AMOSTRA_NF, "em_alerta", "avaliada")
    lidas: list[int] = []

    def ler(ano: int, nf: pd.DataFrame) -> pd.DataFrame:
        lidas.append(ano)
        return reserva_br.le_contas(ano, nf, base)

    congelado.to_csv(base / "sinais_empresa_ano.csv", index=False)  # o resultado do estudo 1, como ele grava
    estudo_1 = reserva_br.le_sinais_do_estudo_1(base / "sinais_empresa_ano.csv")
    problemas, res, inter = x.experimento(meta, ler, registrado, estudo_1, 200, 20261214)
    return {"base": base, "meta": meta, "congelado": congelado, "registrado": registrado, "lidas": lidas,
            "estudo_1": estudo_1,
            "problemas": problemas, "res": res, "inter": inter}  # fmt: skip


def _completo(res: dict[str, Any]) -> dict[str, Any]:
    base = {"comando": "python -m chiocca.montar_base_ate_2023", "sha256": "2" * 64}
    execucao = {"commit": "0" * 40, "python": "3.12.0", "lock_sha256": "1" * 64, "inicio": "2026-12-15T10:00:00+00:00",
                "semente": 20261214, "reamostragens": 200, "fim": "2026-12-15T10:05:00+00:00",
                "entradas": {"base": base}}  # fmt: skip
    rotulo = {"pt": "exploratório, não registrado", "en": "exploratory, not registered"}
    return {"id": x.ID, "versao_da_ficha": x.VERSAO, "rotulo": rotulo, **res, "execucao": execucao}


def test_o_experimento_inteiro_confere_tudo_antes_de_medir(sintetico: dict[str, Any]) -> None:
    s, res, congelado = sintetico, sintetico["res"], sintetico["congelado"]
    assert s["problemas"] == [] and s["lidas"] == list(ANOS)  # 2024 nunca é aberto
    nf = congelado[congelado.amostra == sinais_amostra.AMOSTRA_NF]
    avaliadas = nf[nf.avaliada.astype(bool)]
    assert res["universo"]["empresa_anos"] == len(avaliadas) == 30 * 4 + 4
    assert res["universo"]["em_alerta_pelo_v1"] == int(avaliadas.em_alerta.astype(bool).sum())
    assert res["universo"]["companhias"] == 32 and res["exercicios"] == [2010, 2013]
    limpa = res["conferencias"]["execucao_limpa_contra_o_estudo_1"]
    assert limpa == {"resultado": "bate", "avaliadas": sum(a["avaliadas"] for a in s["registrado"].values()),
                     "em_alerta": sum(a["em_alerta"] for a in s["registrado"].values())}  # fmt: skip
    assert res["conferencias"]["execucao_limpa_empresa_a_empresa"] == {"resultado": "bate", "empresa_anos": len(nf)}
    assert res["conferencias"]["sinais_refeitos"] == "bate" and res["usa_desfecho"] is False
    assert res["conferencias"]["injecao_de_zero"] == {m: res["elegibilidade"][m]["empresa_anos"] for m in x.MECANICAS}
    controles = res["conferencias"]["controles_negativos"]
    assert len(controles) == len(x.CONTROLES_EXATOS) * len(x.TAMANHOS)
    assert all(c["valores_que_mudam"] == 0 and c["alertas_que_mudam"] in (0, None) for c in controles)
    # a elegibilidade: as contas ausentes e a companhia com só dois exercícios saem pelos motivos da ficha
    el = res["elegibilidade"]
    assert el["receita"]["nao_elegiveis"]["ativo_anterior_ausente_ou_nao_positivo"] == x.MENOS_DE_5
    assert el["margem"]["nao_elegiveis"]["fornecedores_ausentes"] == x.MENOS_DE_5
    assert el["margem"]["nao_elegiveis"]["sem_margem_mediana"] == x.MENOS_DE_5
    assert el["receita"]["empresa_anos"] == res["universo"]["empresa_anos"] - 1
    # a tabela intermediária (fora do Git) tem as empresa-anos do universo, com os valores limpos e os motivos
    inter = s["inter"]
    assert len(inter) == res["universo"]["empresa_anos"] and set(inter.cd_cvm) == {f"{100 + i}" for i in range(30)} | {
        "905", "906"}  # fmt: skip
    assert (inter.motivo_receita != "").sum() == 1


def test_o_resultado_sintetico_e_publicavel_e_os_documentos_iguais_em_pt_e_en(sintetico: dict[str, Any]) -> None:
    res = _completo(sintetico["res"])
    assert saida.problemas(res) == []
    principais = res["medidas"]["celulas"]
    assert {(c["mecanica"], c["sinal"]) for c in principais} == {(m, k) for m in x.MECANICAS for k in x.SINAIS}
    assert all(0 <= c["taxa_antes"] <= 1 and (c["entram"] is None or 0 <= c["entram"] <= 1) for c in principais)
    juro = [c for c in principais if c["sinal"] == "juro"]
    assert all(c["diferenca"] == 0 and c["entram"] in (0.0, None) for c in juro)  # o controle negativo, medido
    mscore = [c for c in principais if c["sinal"] == "mscore" and c["tamanho"] == 0.1]
    assert all(c["diferenca"] > 0 for c in mscore)
    pt, en = x.documento(res, "pt"), x.documento(res, "en")
    assert numeros(pt, "pt") == numeros(en, "en")
    assert "Exploratório, não registrado" in pt and "Exploratory, not registered" in en
    assert textos.FRASE_DO_LIVRO in pt and textos.FRASE_DO_LIVRO in en
    assert "fraud" not in (pt + en).lower() and "cd_cvm" not in pt + en
    # o relatório curto foi escrito para o resultado de 20/12/2026: no sintético, as premissas falham e nada é gerado
    assert textos.premissas_da_leitura(res) != []
    with pytest.raises(ValueError, match="a leitura do relatório não vale"):
        x.relatorio(res, "pt")


def test_resultado_real_com_documentos_e_relatorio_iguais_aos_gerados() -> None:
    caminho = ficha_br.RESULTADOS / f"{x.ID}-v{x.VERSAO}.json"
    res = json.loads(caminho.read_text(encoding="utf-8"))
    assert saida.problemas(res) == [] and not res["usa_desfecho"]
    assert res["execucao"]["commit"] == "038caf10ec50a8e2c01665d42e1a42b29f4bdfa1"  # o código da emenda 3
    for lang, destino in x.DOCUMENTOS.items():
        assert destino.read_text(encoding="utf-8") == x.documento(res, lang)
    assert textos.premissas_da_leitura(res) == []
    for lang, destino in x.RELATORIOS.items():
        assert destino.read_text(encoding="utf-8") == x.relatorio(res, lang)
    assert numeros(x.documento(res, "pt"), "pt") == numeros(x.documento(res, "en"), "en")
    assert numeros(x.relatorio(res, "pt"), "pt") == numeros(x.relatorio(res, "en"), "en")
    for texto in (x.relatorio(res, "pt"), x.relatorio(res, "en")):
        assert "fraud" not in texto.lower() and "Roberto" in texto and "cd_cvm" not in texto
    # a emenda 3: as 69 de 4.326 com m de 1 ou mais, e a regra dos saldos sem tirar nenhuma outra
    el = res["elegibilidade"]
    m_um = el["margem"]["nao_elegiveis"]["margem_mediana_de_1_ou_mais"]
    assert (m_um, el["margem"]["empresa_anos"] + m_um) == textos.NA_EMENDA_3 == (69, 4326)
    assert all(el[m]["nao_elegiveis"]["saldo_reduzido_ficaria_negativo"] == 0 for m in x.MECANICAS)
    # O relatório foi escrito para este resultado: uma afirmação que deixa de valer impede que ele seja gerado.
    outro = copy.deepcopy(res)
    juro = next(
        c for c in outro["medidas"]["celulas"] if (c["mecanica"], c["sinal"], c["tamanho"]) == ("receita", "juro", 0.1)
    )
    juro["diferenca"] = 0.01
    assert textos.premissas_da_leitura(outro) == [
        "o DPO e o juro não mudam em nenhuma mecânica nem tamanho, também no recorte e na interseção"
    ]
    with pytest.raises(ValueError, match="o DPO e o juro não mudam"):
        x.relatorio(outro, "pt")


DECISAO_DE_21_12 = {"pt": x.RAIZ / "docs" / "laboratorio-brasil.md", "en": x.RAIZ / "docs" / "en" / "brazil-lab.md"}


@pytest.mark.parametrize("lang", ["pt", "en"])
def test_decisao_de_roberto_de_21_12_com_os_numeros_dos_dois_resultados(lang: str) -> None:
    """A decisão de Roberto de 21/12/2026 na fila do Brasil: cada número sai do JSON do BR-EXP-001 ou do US-EXP-010."""
    br = json.loads((ficha_br.RESULTADOS / f"{x.ID}-v{x.VERSAO}.json").read_text(encoding="utf-8"))
    us = json.loads((registro.RESULTADOS / "US-EXP-010-v1.json").read_text(encoding="utf-8"))
    med, g, uni = textos._partes(br)["med"], textos._partes(br)["g"], br["universo"]
    avaliadas = br["conferencias"]["execucao_limpa_contra_o_estudo_1"]["avaliadas"]
    med_us = eua_textos._partes(us)["med"]
    i, pct, pp = (lambda v: textos._i(v, lang)), (lambda v: textos._pct(v, lang)), (lambda v: textos._pp(v, lang))
    ms_us, el_us = med_us[("despesa", "mscore", 0.01)]["empresa_anos"], us["elegibilidade"]["despesa"]["empresa_anos"]
    assert 0.2 < ms_us / el_us < 0.3  # "cerca de um quarto"
    d_us = [pp(med_us[("despesa", "v1", t)]["diferenca"]) for t in (0.01, 0.02, 0.05, 0.10)]
    assert all(abs(med_us[("despesa", "v1", t)]["diferenca"]) < 0.002 for t in (0.01, 0.02, 0.05))  # "quase não"
    antes = [pct(med[(m, "v1", 0.01)]["taxa_antes"]) for m in x.MECANICAS]
    assert all(abs(med[(m, "v1", 0.01)]["taxa_antes"] - 0.5) < 0.1 for m in x.MECANICAS)  # "perto de 50%"
    gx = textos._num(g[0.01]["g_sobre_ativo_mediana"] / 0.01, lang, 1)
    doc = DECISAO_DE_21_12[lang].read_text(encoding="utf-8")
    if lang == "pt":
        esperado = [
            "Roberto aceitou o resultado como está em 21/12/2026.",
            "não muda o estudo 2, a política de sinais nem o produto",
            f"o M-score é calculável em {i(med[('despesa', 'mscore', 0.01)]['empresa_anos'])} das "
            f"{i(br['elegibilidade']['despesa']['empresa_anos'])} empresa-anos da despesa",
            f"cerca de um quarto das elegíveis da despesa ({i(ms_us)} de {i(el_us)})",
            f"({d_us[0]}, {d_us[1]} e {d_us[2]} em 1%, 2% e 5%, e {d_us[3]} em 10%)",
            "A comparação entre os dois países é só descrição",
            f"({pct(uni['taxa_de_alerta_do_v1'])} no universo; {antes[0]}, {antes[1]} e {antes[2]} nas elegíveis",
            "reage à manipulação, mas não que ele seja seletivo",
            f"a receita fictícia é {gx} vezes o lucro injetado na mediana",
            f"as {i(uni['empresa_anos'])} linhas, contra as {i(avaliadas)} empresa-anos do estudo 1 "
            f"({i(uni['empresa_anos'] - avaliadas)} pares de companhia e exercício com duas datas de referência)",
        ]
    else:
        esperado = [
            "Roberto accepted the result as it is on 2026-12-21.",
            "it does not change study 2, the signal policy or the product",
            f"the M-score is computable in {i(med[('despesa', 'mscore', 0.01)]['empresa_anos'])} of the "
            f"{i(br['elegibilidade']['despesa']['empresa_anos'])} company-years of the expense mechanic",
            f"about a quarter of the expense eligibles ({i(ms_us)} of {i(el_us)})",
            f"({d_us[0]}, {d_us[1]} and {d_us[2]} at 1%, 2% and 5%, and {d_us[3]} at 10%)",
            "The comparison between the two countries is description only",
            f"({pct(uni['taxa_de_alerta_do_v1'])} in the universe; {antes[0]}, {antes[1]} and {antes[2]} among",
            "reacts to manipulation, but not that it is selective",
            f"the fictitious revenue is {gx} times the injected profit at the median",
            f"the {i(uni['empresa_anos'])} rows, against study 1's {i(avaliadas)} company-years "
            f"({i(uni['empresa_anos'] - avaliadas)} pairs of company and fiscal year with two reference dates)",
        ]
    for frase in esperado:
        assert frase in doc, frase
    assert "fraud" not in doc.lower()


@pytest.mark.parametrize("onde", ["estudo_1", "empresa_a_empresa", "alerta", "falta", "sinais", "zero", "controle"])
def test_se_uma_conferencia_nao_bate_nada_e_medido(
    sintetico: dict[str, Any], monkeypatch: pytest.MonkeyPatch, onde: str
) -> None:
    registrado = copy.deepcopy(sintetico["registrado"])
    estudo_1 = sintetico["estudo_1"].copy()
    nf = np.flatnonzero((estudo_1.amostra == sinais_amostra.AMOSTRA_NF) & estudo_1.dpo.notna())
    if onde == "estudo_1":
        registrado["2011"]["em_alerta"] += 1
    elif onde == "empresa_a_empresa":  # um valor diferente que não muda nenhuma contagem por exercício
        estudo_1.loc[nf[0], "dpo"] += 1e-12
    elif onde == "alerta":  # um alerta trocado entre duas empresa-anos do mesmo exercício: as contagens não mudam
        ano = estudo_1.exercicio[nf[0]]
        doano = estudo_1.index[(estudo_1.exercicio == ano) & estudo_1.alerta_dpo.notna()]
        sim = [i for i in doano if bool(estudo_1.alerta_dpo[i])]
        nao = [i for i in doano if not estudo_1.alerta_dpo[i]]
        estudo_1.loc[[sim[0], nao[0]], "alerta_dpo"] = [False, True]
    elif onde == "falta":
        estudo_1 = estudo_1.drop(index=nf[0])
    elif onde == "sinais":
        valores = x.valores
        monkeypatch.setattr(x, "valores", lambda t, t1, taxa: valores(t, t1, taxa) | {"GMI": 1.0})
    else:
        injeta = x.injeta

        def torta(mec: str, t: Any, xx: float, g: float | None = None) -> dict[str, float | None]:
            d = injeta(mec, t, xx, g)
            if mec == "receita" and onde == "zero":
                d["despesas_vendas"] = (d["despesas_vendas"] or 0.0) - 1.0
            if mec == "despesa" and onde == "controle":
                d["despesas_financeiras"] = (d["despesas_financeiras"] or 0.0) - xx
            return d

        monkeypatch.setattr(x, "injeta", torta)
    meta, base = sintetico["meta"], sintetico["base"]
    problemas, res, _ = x.experimento(
        meta, lambda a, nf: reserva_br.le_contas(a, nf, base), registrado, estudo_1, 20, 1
    )
    assert res == {} and len(problemas) == 1
    e_a_e = "a execução limpa não é igual ao estudo 1 empresa-ano por empresa-ano: "
    esperado = {"estudo_1": "a execução limpa não reproduz o resultado registrado do estudo 1: 2011",
                "empresa_a_empresa": e_a_e + "o dpo difere do estudo 1 em 1 empresa-anos",
                "alerta": e_a_e + "o alerta_dpo difere do estudo 1 em 2 empresa-anos",
                "falta": e_a_e + "1 empresa-anos só na execução limpa e 0 só no estudo 1",
                "sinais": "os sinais refeitos não reproduzem a execução limpa: o GMI refeito difere",
                "zero": "a injeção de 0% ou um controle negativo exato falhou: receita a 0%: o mscore difere",
                "controle": "a injeção de 0% ou um controle negativo exato falhou: controle negativo falhou: juro na "
                "despesa a 1%"}  # fmt: skip
    assert problemas[0].startswith(esperado[onde]), problemas


def test_sem_o_resultado_do_estudo_1_nada_roda(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Emenda de 15/12/2026: sem `resultados/sinais_empresa_ano.csv` no ambiente, nada roda, antes de conferir as
    entradas e de ler a base, e vai a Roberto."""
    monkeypatch.setattr(reserva_br, "SINAIS_DO_ESTUDO_1", tmp_path / "sinais_empresa_ano.csv")

    def nada(*a: Any, **k: Any) -> Any:
        raise AssertionError("leu algo antes de conferir o resultado do estudo 1")

    for nome in ("confere_entradas", "le_empresa_ano", "le_contas", "le_sinais_do_estudo_1"):
        monkeypatch.setattr(reserva_br, nome, nada)
    assert x.rodar(ficha_br.PASTA / "BR-EXP-001-v1.json") == 1
    assert "falta resultados/sinais_empresa_ano.csv" in capsys.readouterr().out


def test_sem_o_sha_256_do_resultado_regerado_nada_roda(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Emenda 2 de 15/12/2026: o resultado do estudo 1 é o regerado pela conferência de reprodução, pelo SHA-256 da
    emenda; outro arquivo (o de outra execução, por exemplo) faz nada rodar, antes de conferir as entradas e de ler a
    base."""
    caminho = tmp_path / "sinais_empresa_ano.csv"
    caminho.write_text("exercicio\n")
    monkeypatch.setattr(reserva_br, "SINAIS_DO_ESTUDO_1", caminho)

    def nada(*a: Any, **k: Any) -> Any:
        raise AssertionError("leu algo antes de conferir o SHA-256 do resultado do estudo 1")

    for nome in ("confere_entradas", "le_empresa_ano", "le_contas", "le_sinais_do_estudo_1"):
        monkeypatch.setattr(reserva_br, nome, nada)
    ficha = registro.le(ficha_br.PASTA / "BR-EXP-001-v1.json")
    fixado = ficha_br.resultado_do_estudo_1(ficha)
    assert fixado is not None and fixado["sha256"] != procedencia.sha256(caminho)
    assert x.rodar(ficha_br.PASTA / "BR-EXP-001-v1.json") == 1
    saida_ = capsys.readouterr().out
    assert "não tem o SHA-256 da emenda de 2026-12-15" in saida_ and "nada roda" in saida_


def test_a_execucao_confere_as_entradas_vigentes_da_emenda(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    caminho = tmp_path / "sinais_empresa_ano.csv"
    caminho.write_text("exercicio\n")
    monkeypatch.setattr(reserva_br, "SINAIS_DO_ESTUDO_1", caminho)
    fixado = {"arquivo": "resultados/sinais_empresa_ano.csv", "sha256": procedencia.sha256(caminho), "emenda": "x"}
    monkeypatch.setattr(ficha_br, "resultado_do_estudo_1", lambda f: fixado)  # o SHA-256 da emenda 2 bate
    conferidas: list[dict[str, str]] = []

    def confere(entradas: dict[str, str]) -> list[str]:
        conferidas.append(dict(entradas))
        return ["parou aqui"]

    monkeypatch.setattr(reserva_br, "confere_entradas", confere)
    ficha = registro.le(ficha_br.PASTA / "BR-EXP-001-v1.json")
    assert x.rodar(ficha_br.PASTA / "BR-EXP-001-v1.json") == 1
    assert conferidas == [ficha_br.entradas_vigentes(ficha)]
    assert conferidas[0]["dfp_2022"] == ficha["emendas"][0]["entradas"]["dfp_2022"]["sha256"] != ficha["entradas"][
        "dfp_2022"]  # fmt: skip
    assert "nada é lido da base" in capsys.readouterr().out


# ---- os comandos e a fila das duas frentes ----


def test_o_comando_do_brasil_recusa_ficha_sem_modulo_ou_inexistente(capsys: pytest.CaptureFixture[str]) -> None:
    aprovadas = {f["id"] for _, f in ficha_br.fichas() if f["aprovacao"] is not None}
    assert set(brasil.EXPERIMENTOS) == aprovadas  # o módulo, só depois da aprovação da ficha
    assert brasil.main(["BR-EXP-999"]) == 1
    saida_ = capsys.readouterr().out
    assert "não há a ficha BR-EXP-999-v1.json" in saida_ and "não tem módulo" in saida_


def test_pode_rodar_no_brasil_e_a_regra_de_um_por_vez_nas_duas_filas(tmp_path: Path) -> None:
    def limpo(args: list[str]) -> tuple[int, str]:
        return 0, ""

    def sujo(args: list[str]) -> tuple[int, str]:
        return 0, " M chiocca/x.py" if args[0] == "status" else ""

    nada: list[str] = []
    assert ficha_br.pode_rodar("BR-EXP-001", 1, resultados=tmp_path, git=limpo, andamento_eua=lambda: nada) == []
    em_curso = ficha_br.pode_rodar("BR-EXP-001", 1, resultados=tmp_path, git=sujo,
                                   andamento_eua=lambda: ["US-EXP-011-v1.json"])  # fmt: skip
    assert em_curso == ["há mudança local no repositório (código ou ficha)",
                        "um experimento em andamento na fila dos EUA: US-EXP-011-v1.json"]  # fmt: skip
    (tmp_path / "BR-EXP-001-v1.json").write_text("{}", encoding="utf-8")
    assert ficha_br.pode_rodar("BR-EXP-001", 1, resultados=tmp_path, git=limpo, andamento_eua=lambda: nada) == [
        "o resultado já existe; uma nova versão exige uma ficha nova"]  # fmt: skip
    assert ficha_br.pode_rodar("BR-EXP-999", 1, git=limpo) == ["não há a ficha BR-EXP-999-v1.json"]


def test_o_comando_dos_eua_recusa_com_um_experimento_em_andamento_no_brasil(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(registro, "pode_rodar", lambda id_, versao: [])
    monkeypatch.setattr(ficha_br, "em_andamento_no_brasil", lambda exceto=None: ["BR-EXP-001-v1.json"])
    assert eua.main(["US-EXP-010"]) == 1
    assert "um experimento em andamento na fila do Brasil: BR-EXP-001-v1.json" in capsys.readouterr().out
    monkeypatch.setattr(ficha_br, "em_andamento_no_brasil", lambda exceto=None: [])
    assert eua.main(["US-EXP-010"]) == 0


def test_em_andamento_so_as_aprovadas_sem_resultado_ou_sem_relatorio(tmp_path: Path) -> None:
    fichas = ficha_br.fichas()
    assert [p.name for p, _ in fichas][:1] == ["BR-EXP-001-v1.json"]
    outras = [p.name for p, f in fichas[1:] if f["aprovacao"] is not None]
    vazia = tmp_path / "vazia"
    vazia.mkdir()
    assert ficha_br.em_andamento(ficha_br.PASTA, vazia, vazia, vazia) == ["BR-EXP-001-v1.json", *outras]
    assert ficha_br.em_andamento(ficha_br.PASTA, vazia, vazia, vazia, exceto="BR-EXP-001-v1.json") == outras
    f = fichas[0][1]
    for caminho in (ficha_br.resultado_de(f, vazia), *ficha_br.relatorios_de(f, vazia, vazia)):
        caminho.write_text("{}", encoding="utf-8")
    assert ficha_br.em_andamento(ficha_br.PASTA, vazia, vazia, vazia) == outras
