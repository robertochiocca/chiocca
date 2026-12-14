"""O cálculo das análises da confirmação dos EUA com dados sintéticos (rascunho do pré-registro, seções 1, 2, 3, 5 e
7): a janela, o episódio, a ordem (a fração e a fronteira antes de qualquer leitura dos 8-K), a DR dentro dos decis e o
erro, o R2a, a C1, as contagens das limitações com "menos de 5", a cobertura, a continuidade e as análises de ponta a
ponta. Nenhum dado real é lido; nada congelado nem carimbado."""

from __future__ import annotations

import json
import math
import re
from datetime import date, timedelta
from typing import Any

import numpy as np
import pandas as pd
import pytest

from chiocca.confirmacao_eua import analises, calculo, decisao, reserva
from chiocca.corte import data_corte
from chiocca.eua import emenda_parcial, estudo, mapa
from chiocca.laboratorio.eua import poder_alerta, poder_r2a

NF = estudo.AMOSTRA_NF
LEITURA_2018 = analises.ENSAIO["ensaio_leitura_2018"]  # exercício 2018, 8-K até 30/04/2020
INTER = analises.ENSAIO["ensaio_intermediaria"]  # 2018 a 2020, 8-K até 30/04/2022
FINAL = analises.ENSAIO["ensaio_final"]  # 2018 a 2022, 8-K até 30/04/2024
POUCAS = 60  # reamostragens nos testes (no cálculo, 10.000)
VAZIAS = mapa.contas({}, "20181231")[0]  # todas as contas do mapa congelado, sem valor


def _contas(**valores: float | None) -> dict[str, float | None]:
    return VAZIAS | valores


def _linha(cik: int, ano: int, **extra: Any) -> dict[str, Any]:
    dt = f"{ano}-12-31"
    base = {
        "cd_cvm": str(cik),
        "cik": str(cik),
        "periodo": f"{ano}1231",
        "dt_refer": dt,
        "exercicio": ano,
        "data_corte": data_corte(dt).isoformat(),
        "data_anterior": f"{ano - 1}1231",
        "versao": f"{cik}-{ano}",
        "sic": "2834",
        "amostra": NF,
        "avaliada": True,
        "em_alerta": False,
        "alerta_mscore": False,
        "alerta_dpo": False,
        "alerta_juro": False,
        "mscore": math.nan,
        "alavancagem": 0.5,
        "TATA": 0.0,
        "DSRI": 1.0,
        "dpo": 0.0,
    }
    return base | extra


def _tabela(anos: range, n: int = 120, semente: int = 7) -> tuple[pd.DataFrame, dict, dict[str, list[str]]]:
    """Uma tabela como a dos motores congelados, com o detalhe do mapa e os 8-K 4.02: o alerta aumenta a chance de um
    8-K 40 dias depois do corte."""
    rng = np.random.default_rng(semente)
    linhas: list[dict[str, Any]] = []
    detalhe: dict[tuple[str, str], dict[str, Any]] = {}
    datas: dict[str, list[str]] = {}
    setores = ("2834", "3571", "7372", "5812", "4911")
    for k in range(n):
        cik = 1000 + k
        for ano in anos:
            amostra = NF if k % 17 else estudo.FORA_FINANCEIRA
            avaliada = amostra == NF and k % 13 != 1
            m, d, j = (rng.random(3) < [0.05, 0.12, 0.06]) & avaliada
            r = _linha(
                cik,
                ano,
                sic=setores[k % 5],
                amostra=amostra,
                avaliada=avaliada,
                em_alerta=bool(m or d or j),
                alerta_mscore=bool(m),
                alerta_dpo=bool(d),
                alerta_juro=bool(j),
                mscore=float(rng.normal(-2.5, 1)) if k % 3 == 0 else math.nan,
                alavancagem=float(rng.uniform(0.05, 1.2)) if k % 29 else math.nan,
                TATA=float(rng.normal()),
                DSRI=float(rng.normal(1, 0.2)),
                dpo=float(rng.normal()),
            )
            linhas.append(r)
            f1, f0, c1, c0 = rng.uniform(50, 150, 4)
            detalhe[(r["cd_cvm"], r["dt_refer"])] = {
                "contas_t": _contas(fornecedores=f1, custo_vendas=-c1 * 10, ativo_total=2000.0),
                "contas_t1": _contas(fornecedores=f0, custo_vendas=-c0 * 10, ativo_total=1800.0),
                "origem_t": {"passivo_total": calculo.ORIGEM_ALTERNATIVA if k % 4 == 0 else mapa.PASSIVO},
            }
            if avaliada and rng.random() < (0.25 if r["em_alerta"] else 0.06):
                corte = date.fromisoformat(r["data_corte"])
                datas.setdefault(str(cik), []).append((corte + timedelta(days=40)).isoformat())
    return pd.DataFrame(linhas), detalhe, datas


# ---- a janela e o episódio ----


def test_janela_do_desfecho_com_a_ultima_data_da_analise() -> None:
    """Exercício 2018 (fim em 31/12/2018): corte em 30/04/2019 e janela até 30/04/2020, a última data da leitura de
    2018 do ensaio. Um 8-K no próprio dia do corte não conta (só depois do corte); no último dia da janela, conta; um
    8-K depois da última data da análise nem é lido."""
    assert LEITURA_2018.ultima_data_8k == "2020-04-30"
    s = pd.DataFrame([_linha(c, 2018) for c in (1, 2, 3)])
    assert set(s.data_corte) == {"2019-04-30"}
    datas = {"1": ["2020-04-30"], "2": ["2019-04-30"], "3": ["2020-05-01"]}
    out, ep = calculo.com_desfecho(s, LEITURA_2018, datas)
    assert out.positiva.tolist() == [True, False, False]
    assert ep["em_empresa_ano_da_analise"] == calculo.MENOS_DE_5


def test_episodio_de_365_dias() -> None:
    """O primeiro 8-K 4.02 abre um episódio; os da mesma companhia nos 365 dias seguintes pertencem a ele. A companhia
    1 tem um 8-K em 01/09/2018 e outro em 01/06/2019 (273 dias depois): o segundo não abre episódio, e a empresa-ano de
    2018 não é positiva. A 2 tem o primeiro em 15/01/2018 e o segundo em 01/06/2019 (502 dias): novo episódio, positiva.
    """
    s = pd.DataFrame([_linha(1, 2018), _linha(2, 2018)])
    datas = {"1": ["2018-09-01", "2019-06-01"], "2": ["2018-01-15", "2019-06-01"]}
    out, _ = calculo.com_desfecho(s, LEITURA_2018, datas)
    assert out.positiva.tolist() == [False, True]


def test_janela_alem_da_ultima_data_e_recusada() -> None:
    s = pd.DataFrame([_linha(1, 2018, data_corte="2020-04-30")])
    with pytest.raises(SystemExit, match="fecha depois"):
        calculo.com_desfecho(s, LEITURA_2018, {})


# ---- as peças ----


def test_universo_contagens_e_grupos() -> None:
    s = pd.DataFrame(
        [_linha(1, 2018), _linha(1, 2019), _linha(2, 2018, avaliada=False), _linha(3, 2018, amostra="fora_spac")]
        + [_linha(4, 2018, em_alerta=None)]
    )
    u = calculo.universo(s, LEITURA_2018)
    assert u.cd_cvm.tolist() == ["1", "4"] and u.em_alerta.dtype == bool and list(u.index) == [0, 1]
    assert calculo.conta(4) == "menos de 5" and calculo.conta(1) == "menos de 5" and calculo.conta(5) == 5
    assert calculo.conta(0) == 0 and calculo.conta(np.int64(0)) == 0  # o zero não identifica nenhuma companhia
    assert calculo.taxa(0, 10) == 0.0 and calculo.taxa(4, 10) is None and calculo.taxa(5, 10) == 0.5
    assert calculo.taxa(0, 0) is None
    assert calculo.taxa(4, 100) is None and calculo.taxa(5, 100) == 0.05 and calculo.taxa(0, 0) is None
    ini, tam = calculo.grupos(np.array(["1", "1", "2", "3", "3", "3"]))
    assert ini.tolist() == [0, 2, 3] and tam.tolist() == [2, 1, 3]
    with pytest.raises(ValueError, match="juntas"):
        calculo.grupos(np.array(["1", "2", "1"]))


def test_dr_nos_decis_a_mao() -> None:
    """Um exercício, 20 empresa-anos com alavancagem 1 a 20 (decis de 2) e uma sem alavancagem. No decil 1, a em
    alerta é positiva e a outra não (DR = 1); nos decis 2 a 9, DR = 0; o decil 10 não tem alerta e fica de fora. A DR
    dentro dos decis é 1 × 2 ÷ 18 = 1/9; o erro é o do bootstrap do laboratório com a mesma semente."""
    linhas = [_linha(100 + i, 2018, alavancagem=float(i + 1)) for i in range(20)] + [
        _linha(200, 2018, alavancagem=math.nan)
    ]
    u = pd.DataFrame(linhas)
    alerta = np.array([i % 2 == 0 and i < 18 for i in range(20)] + [False])
    u["positiva"] = [i == 0 for i in range(21)]  # só a em alerta do decil 1
    r = calculo.dr_nos_decis(u, {"v1": alerta}, reamostragens=POUCAS, semente=20270430)["v1"]
    assert r["dr"] == pytest.approx(1 / 9) and r["decis_fora"] == 1
    assert r["sem_valor_para_os_decis"] == "menos de 5" and r["empresa_anos"] == 21 and r["em_alerta"] == 9
    inicio, tamanho = np.arange(21), np.ones(21, dtype=np.int64)
    erro = poder_alerta.erro_bootstrap(
        u.exercicio.to_numpy(np.int64),
        u.alavancagem.to_numpy(float),
        {"v1": alerta},
        u.positiva.to_numpy(bool),
        inicio,
        tamanho,
        POUCAS,
        np.random.default_rng(20270430),
    )["v1"]
    assert r["erro"] == erro and r["z"] == pytest.approx((1 / 9) / erro)
    assert r["intervalo_95"] == pytest.approx([1 / 9 - calculo.Z_95 * erro, 1 / 9 + calculo.Z_95 * erro])
    assert calculo.dr_nos_decis(u, {"v1": alerta}, reamostragens=0)["v1"]["erro"] is None


def test_mesmo_sorteio_para_varios_alertas() -> None:
    """Na final, a principal, o R2a e a (d) usam o mesmo sorteio: o erro da principal não muda com os outros alertas."""
    s, _, datas = _tabela(range(2018, 2021))
    s_pos, _ = calculo.com_desfecho(s, INTER, datas)
    u = calculo.universo(s_pos, INTER)
    v1 = u.em_alerta.to_numpy(bool)
    so = calculo.dr_nos_decis(u, {"v1": v1}, reamostragens=POUCAS)["v1"]
    junto = calculo.dr_nos_decis(u, {"v1": v1, "outro": u.alerta_dpo.to_numpy(bool)}, reamostragens=POUCAS)["v1"]
    assert so == junto


def test_r2a_a_mao_pelas_contas_do_mapa() -> None:
    """R2a = [(120 − 100) − 100 × (1.100 − 1.000) ÷ 1.000] ÷ [(2.000 + 1.800) ÷ 2] = 10 ÷ 1.900; o custo vem do mapa
    com o sinal trocado (o crescimento é pelo valor absoluto); sem conta, nan."""
    u = pd.DataFrame([_linha(1, 2018), _linha(2, 2018), _linha(3, 2018)])
    detalhe: dict[tuple[str, str], dict[str, Any]] = {
        ("1", "2018-12-31"): {
            "contas_t": {"fornecedores": 120.0, "custo_vendas": -1100.0, "ativo_total": 2000.0},
            "contas_t1": {"fornecedores": 100.0, "custo_vendas": -1000.0, "ativo_total": 1800.0},
        },
        ("2", "2018-12-31"): {
            "contas_t": {"fornecedores": None, "custo_vendas": -1100.0, "ativo_total": 2000.0},
            "contas_t1": {"fornecedores": 100.0, "custo_vendas": -1000.0, "ativo_total": 1800.0},
        },
    }
    r = calculo.valores_r2a(u, detalhe)
    assert r[0] == pytest.approx(10 / 1900) and np.isnan(r[1]) and np.isnan(r[2])


def test_c1_pela_logistica_do_laboratorio() -> None:
    s, _, datas = _tabela(range(2018, 2023), n=200)
    s_pos, _ = calculo.com_desfecho(s, FINAL, datas)
    u = calculo.universo(s_pos, FINAL)
    r = calculo.teste_c1(u)
    beta, erro = poder_r2a.logistica_c1(
        u.exercicio.to_numpy(np.int64),
        u.alavancagem.to_numpy(float),
        u[poder_r2a.COLUNAS_C1].to_numpy(float),
        u.positiva.to_numpy(bool),
        u.cd_cvm.to_numpy(),
    )
    assert r == {"coeficiente": beta, "erro": erro, "z": pytest.approx(beta / erro)}
    assert calculo.teste_c1(u.assign(positiva=False))["z"] is None  # sem positivas, a logística não é ajustada


def test_limitacoes_com_menos_de_5() -> None:
    """Num exercício: 14 não financeiras (12 avaliadas) e 2 financeiras fora; a alternativa do passivo em 6; o M-score
    calculável em 7; alertas: 5 só pelo DPO, 1 só pelo juro, 2 por mais de um e nenhum só pelo M-score. As contagens
    de 1 a 4 aparecem como "menos de 5", e o zero, como 0; as financeiras não entram."""
    linhas, detalhe = [], {}
    for i in range(16):
        nf = i < 14
        sinais = {"alerta_dpo": i < 5 or i in (6, 7), "alerta_juro": i in (5, 6), "alerta_mscore": i == 7}
        r = _linha(i + 1, 2018, amostra=NF if nf else estudo.FORA_FINANCEIRA, avaliada=nf and i < 12, **sinais)
        r["em_alerta"] = any(sinais.values())
        r["mscore"] = -2.0 if i < 7 or i == 15 else math.nan
        linhas.append(r)
        origem = calculo.ORIGEM_ALTERNATIVA if i in (0, 2, 4, 6, 8, 10, 14) else mapa.PASSIVO
        detalhe[(r["cd_cvm"], r["dt_refer"])] = {"origem_t": {"passivo_total": origem}}
    out = calculo.limitacoes(pd.DataFrame(linhas), detalhe, LEITURA_2018)
    assert out == {
        "2018": {
            "nao_financeiras": 14,
            "passivo_pela_alternativa": 6,
            "mscore_calculavel": 7,
            "avaliadas_v1": 12,
            "em_alerta_v1": 8,
            "so_mscore": 0,
            "so_dpo": 5,
            "so_juro": "menos de 5",
            "mais_de_um": "menos de 5",
        }
    }


def test_cobertura_e_quedas() -> None:
    s = pd.DataFrame([_linha(i, 2018) for i in range(4)] + [_linha(9, 2018, amostra=estudo.FORA_SPAC)])
    detalhe = {
        (str(i), "2018-12-31"): {"contas_t": {"ativo_total": 1.0, "fornecedores": 2.0 if i == 0 else None}}
        for i in range(4)
    }
    cob = calculo.cobertura(s, detalhe, [2018])
    assert cob == {"2018": {"ativo_total": 1.0, "fornecedores": 0.25}}
    q = calculo.quedas(cob, {"ativo_total": 0.9, "fornecedores": 0.6})
    assert q == [{"exercicio": 2018, "conta": "fornecedores", "cobertura": 0.25, "referencia": 0.6}]
    with pytest.raises(ValueError, match="fora do mapa"):
        calculo.quedas(cob, {"receita": 0.8})  # o nome certo é receita_liquida: sem a recusa, pareceria uma queda


def test_sem_entrega_depois_do_corte() -> None:
    """Corte em 30/04/2019: uma entrega no próprio dia do corte não conta como depois dele."""
    u = pd.DataFrame([_linha(c, 2018) for c in range(1, 8)])
    ultimas = {"1": "2019-05-10", "2": "2019-04-30", "3": "2018-11-01", "7": "2020-01-02"}
    assert calculo.sem_entrega_depois_do_corte(u, ultimas) == {"2018": 5}


# ---- as análises de ponta a ponta ----


def _no_intervalo(s: pd.DataFrame, a: analises.Analise) -> pd.DataFrame:
    return s[s.exercicio.isin(list(a.intervalo))].reset_index(drop=True)


def test_a_fronteira_e_guardada_antes_de_ler_os_8k(monkeypatch: pytest.MonkeyPatch) -> None:
    ordem: list[str] = []
    original = decisao.fronteira_intermediaria

    def fronteira(t1: float) -> decisao.Intermediaria:
        ordem.append("fronteira")
        return original(t1)

    monkeypatch.setattr(decisao, "fronteira_intermediaria", fronteira)
    s, detalhe, datas = _tabela(range(2018, 2021))

    def le() -> dict[str, list[str]]:
        ordem.append("8-K")
        return datas

    calculo.analisa(INTER, _no_intervalo(s, INTER), detalhe, le, planejadas=300, reamostragens=POUCAS)
    assert ordem == ["fronteira", "8-K"]
    with pytest.raises(SystemExit, match="já traz o desfecho"):
        calculo.analisa(INTER, s.assign(positiva=False), detalhe, le, planejadas=300)


def test_intermediaria_e_final_do_ensaio_de_ponta_a_ponta() -> None:
    s, detalhe, datas = _tabela(range(2018, 2023), n=200)
    plan = 700
    r1 = calculo.analisa(INTER, _no_intervalo(s, INTER), detalhe, lambda: datas, planejadas=plan, reamostragens=POUCAS)
    obs = r1["observadas"]
    assert obs == len(calculo.universo(s, INTER))
    z = r1["principal"]["z"]
    assert r1["decisao"] == decisao.intermediaria(z, obs, plan)
    assert r1["guardado_antes_do_desfecho"]["fronteira"] == r1["decisao"]["fronteira"]
    assert set(r1["limitacoes"]) == {"2018", "2019", "2020"} and r1["leitura_anual"]["exercicio"] == 2020
    esperada = decisao.fracao_esperada(analises.INTERMEDIARIA)
    assert r1["fracao"] == {"observadas": obs, "planejadas": plan, "observada": obs / plan, "esperada": esperada}
    assert "secundarias" not in r1
    u1 = calculo.universo(calculo.com_desfecho(_no_intervalo(s, INTER), INTER, datas)[0], INTER)
    jk1 = r1["descricoes"]["jackknife_por_exercicio"]  # 3 valores na intermediária, só descrição
    assert jk1 == calculo.jackknife_por_exercicio(u1, u1.em_alerta.to_numpy(bool))
    assert list(jk1) == ["sem_2018", "sem_2019", "sem_2020"]
    for chave, m in calculo.nos_decis_de_desempenho(u1, detalhe, u1.em_alerta.to_numpy(bool)).items():
        assert r1["descricoes"][chave] == m  # ao lado dos decis do Z'', só descrição
    assert r1["descricoes"]["partes_do_v1"] == calculo.partes_do_v1(u1)  # cada parte do v1 sozinha, só descrição
    json.dumps(r1, allow_nan=False)

    inter = decisao.Intermediaria.de_json(json.loads(json.dumps(r1["decisao"]["fronteira"])))
    parou = bool(r1["decisao"]["principal"]["rejeita"])
    r2 = calculo.analisa(
        FINAL, s, detalhe, lambda: datas, planejadas=plan, intermediaria=inter, parou=parou, reamostragens=POUCAS
    )
    g = r2["guardado_antes_do_desfecho"]
    u = calculo.universo(s, FINAL)
    assert g["observadas_da_intermediaria"] == int(u.exercicio.isin([2018, 2019, 2020]).sum())
    assert r2["decisao"]["principal"]["fronteira"] == g["c2"]
    c1, r2a = r2["secundarias"]["C1"], r2["secundarias"]["R2a"]
    esperado = decisao.final(
        inter, parou, r2["principal"]["z"], g["observadas_da_intermediaria"], len(u), c1["z"], r2a["z"]
    )
    assert r2["decisao"] == esperado
    assert r2["fracao"] == {"observadas": len(u), "planejadas": plan, "observada": len(u) / plan, "esperada": 1.0}
    assert list(r2["descricoes"]["jackknife_por_exercicio"]) == [f"sem_{a}" for a in range(2018, 2023)]  # 5 valores
    assert {"v1_nos_decis_de_roa", "v1_nos_decis_de_crescimento_das_vendas"} <= set(r2["descricoes"])
    u2 = calculo.universo(calculo.com_desfecho(s, FINAL, datas)[0], FINAL)
    assert r2["descricoes"]["partes_do_v1"] == calculo.partes_do_v1(u2)
    a2 = poder_r2a.alerta_r2a(u2, calculo.valores_r2a(u2, detalhe))
    for chave, m in calculo.secundarias_nos_decis_de_desempenho(u2, detalhe, a2).items():
        assert r2["descricoes"][chave] == m  # as secundárias nos decis de desempenho, só descrição, só na final
    assert not any(k.startswith(("r2a_nos_decis_de_", "c1_nos_decis_de_")) for k in r1["descricoes"])
    json.dumps(r2, allow_nan=False)

    r3 = calculo.analisa(
        FINAL, s, detalhe, lambda: datas, planejadas=plan, intermediaria=inter, parou=True, reamostragens=POUCAS
    )
    assert r3["guardado_antes_do_desfecho"]["c2"] is None and r3["decisao"]["principal"]["rejeita"] is None
    assert r3["decisao"]["secundarias"] == r2["decisao"]["secundarias"]  # as secundárias são testadas do mesmo jeito
    for r in (r1, r2, r3):  # o v2 e a regra boba ficam fora de todas as saídas, também como descrição
        assert not re.search(r"\bv2\b|_v2\b|boba", json.dumps(r)), r["analise"]


def test_jackknife_por_exercicio_a_mao() -> None:
    """Três exercícios com 20 empresa-anos cada (alavancagem 1 a 20: 2 por decil, uma em alerta e uma fora). Em 2018,
    toda empresa-ano em alerta é positiva e nenhuma fora; em 2019 e 2020, nenhuma é positiva. Juntando os três, cada
    decil tem 3 em alerta (1 positiva) e 3 fora (nenhuma): DR = 1/3. Sem 2018, DR = 0; sem 2019 ou sem 2020, cada decil
    tem 2 em alerta (1 positiva): DR = 1/2."""
    linhas = []
    for ano in (2018, 2019, 2020):
        for i in range(20):
            alerta = i % 2 == 0
            linhas.append(_linha(100 * ano + i, ano, alavancagem=float(i + 1), em_alerta=alerta,
                                 positiva=alerta and ano == 2018))  # fmt: skip
    u = pd.DataFrame(linhas)
    x = u.em_alerta.to_numpy(bool)
    jk = calculo.jackknife_por_exercicio(u, x)
    assert jk == {"sem_2018": 0.0, "sem_2019": 0.5, "sem_2020": 0.5}
    assert calculo.dr_nos_decis(u, {"v1": x}, reamostragens=0)["v1"]["dr"] == pytest.approx(1 / 3, abs=1e-15)
    for ano in (2018, 2019, 2020):  # os decis de cada exercício não mudam quando outro sai
        fica = u[u.exercicio != ano].reset_index(drop=True)
        dr = calculo.dr_nos_decis(fica, {"v1": fica.em_alerta.to_numpy(bool)}, reamostragens=0)["v1"]["dr"]
        assert jk[f"sem_{ano}"] == pytest.approx(dr, abs=1e-15)


def test_roa_e_crescimento_das_vendas_a_mao() -> None:
    """As definições da seção 1.3 (plano de Roberto de 09/12/2026), com as contas do mapa congelado em t e t−1."""
    c = _contas(lucro_liquido=30.0, ativo_total=1100.0, receita_liquida=120.0)
    c1 = _contas(ativo_total=900.0, receita_liquida=100.0)
    assert calculo.roa(c, c1) == pytest.approx(0.03, abs=1e-15)  # 30 ÷ [(1.100 + 900) ÷ 2]
    assert calculo.crescimento_das_vendas(c, c1) == pytest.approx(0.2, abs=1e-15)  # (120 − 100) ÷ 100
    assert calculo.roa(c | {"lucro_liquido": -50.0}, c1) == pytest.approx(-0.05, abs=1e-15)  # prejuízo fica
    assert calculo.crescimento_das_vendas(c | {"receita_liquida": -10.0}, c1) == pytest.approx(-1.1, abs=1e-15)
    assert calculo.roa(c | {"lucro_liquido": None}, c1) is None
    assert calculo.roa(c, c1 | {"ativo_total": None}) is None
    assert calculo.roa(c | {"ativo_total": -900.0}, c1) is None  # ativo médio 0: não calculável
    assert calculo.crescimento_das_vendas(c, c1 | {"receita_liquida": 0.0}) is None
    assert calculo.crescimento_das_vendas(c, c1 | {"receita_liquida": -5.0}) is None
    assert calculo.crescimento_das_vendas(c | {"receita_liquida": None}, c1) is None
    assert list(calculo.DESEMPENHO) == ["roa", "crescimento_das_vendas"]


def _desempenho_a_mao() -> tuple[pd.DataFrame, dict[tuple[str, str], dict[str, Any]]]:
    """Os dados do teste à mão dos decis de ROA e de crescimento das vendas (descritos nele)."""
    ordem = [0, 2, 1, 3, *range(4, 20)]
    linhas, detalhe = [], {}
    for ano, escala in ((2018, 1.0), (2019, 100.0)):
        for i in range(23):
            r = _linha(100 * ano + i, ano, em_alerta=i < 20 and i % 2 == 0, positiva=i in (0, 4))
            linhas.append(r)
            chave = (r["cd_cvm"], r["dt_refer"])
            if i < 20:
                detalhe[chave] = {
                    "contas_t": _contas(lucro_liquido=(i + 1) * escala, ativo_total=1000.0,
                                        receita_liquida=100.0 * (1 + ordem.index(i) / 100)),
                    "contas_t1": _contas(ativo_total=1000.0, receita_liquida=100.0),
                }  # fmt: skip
            elif i == 20:
                detalhe[chave] = {"contas_t": _contas(ativo_total=1000.0, receita_liquida=100.0),
                                  "contas_t1": _contas(ativo_total=1000.0, receita_liquida=0.0)}  # fmt: skip
            elif i == 21:
                detalhe[chave] = {"contas_t": _contas(lucro_liquido=5.0, ativo_total=10.0, receita_liquida=100.0),
                                  "contas_t1": _contas(ativo_total=-10.0, receita_liquida=-5.0)}  # fmt: skip
    return pd.DataFrame(linhas), detalhe


def test_dr_nos_decis_de_roa_e_de_crescimento_a_mao() -> None:
    """Dois exercícios com 20 empresa-anos cada (i de 0 a 19) e 3 sem valor. Em alerta: i par; positivas: i = 0 e
    i = 4. ROA = (i + 1) ÷ 1.000 (no segundo exercício, × 100: os decis são os de cada exercício): o decil d tem
    i = 2d e 2d + 1, um em alerta e um fora; só os decis 0 e 2 têm DR 1, os outros 0: DR = 2 ÷ 10 = 0,2. Crescimento
    das vendas na ordem 0, 2, 1, 3, 4, 5, …, 19: o decil 0 (i = 0 e 2) só tem empresa-anos em alerta, e o decil 1
    (i = 1 e 3) só fora: os dois ficam fora; entre os 8 que ficam, só o decil 2 (i = 4 e 5) tem DR 1: DR = 1 ÷ 8 =
    0,125. As 6 sem valor (sem lucro ou sem receita em t−1 positiva, ou sem o detalhe) ficam fora e são contadas."""
    u, detalhe = _desempenho_a_mao()
    x = u.em_alerta.to_numpy(bool)
    d = calculo.nos_decis_de_desempenho(u, detalhe, x)
    assert list(d) == ["v1_nos_decis_de_roa", "v1_nos_decis_de_crescimento_das_vendas"]
    roa, cresc = d["v1_nos_decis_de_roa"], d["v1_nos_decis_de_crescimento_das_vendas"]
    assert roa["dr"] == pytest.approx(0.2, abs=1e-15) and roa["decis_fora"] == 0
    assert cresc["dr"] == pytest.approx(0.125, abs=1e-15) and cresc["decis_fora"] == 2
    for m in (roa, cresc):  # só descrição: sem erro, sem z e sem intervalo
        assert m["sem_valor_para_os_decis"] == 6 and m["empresa_anos"] == 46 and m["em_alerta"] == 20
        assert m["erro"] is None and m["z"] is None and m["intervalo_95"] is None
    for nome, f in calculo.DESEMPENHO.items():  # a mesma função da principal, com a coluna pronta
        v = calculo.valores_das_contas(u, detalhe, f)
        assert calculo.dr_nos_decis(u.assign(c=v), {"v1": x}, "c", 0)["v1"] == d[f"v1_nos_decis_de_{nome}"]


def test_partes_do_v1_a_mao() -> None:
    """Decisão de Roberto de 14/12/2026: a DR do alerta de cada parte do v1 sozinha dentro dos decis de alavancagem,
    sem reamostragens. Dois exercícios com 40 empresa-anos cada (i de 0 a 39), alavancagem = i + 1; positivas: i = 0 e
    i = 30. M-score calculável só em i de 0 a 9 e de 30 a 39, com o alerta em i par. Nas 20 calculáveis, os decis
    refeitos têm i = (0, 1), (2, 3), …, (8, 9), (30, 31), …, (38, 39): só os decis 0 e 5 têm DR 1, e a DR é 2 ÷ 10 =
    0,2. Com os decis das 40 (i de 4d a 4d + 3), seria 0,25: (0,5 + 1) ÷ 6, com 4 decis sem alerta fora. Salto do DPO
    em i múltiplo de 4, nas 40: o decil 0 tem DR 1 (i = 0) e o decil 7 (i de 28 a 31), DR −1/3 (o alerta em i = 28 e a
    positiva i = 30 fora dele): DR = (1 − 1/3) ÷ 10 = 1/15. Juro implícito sem alerta: nenhum decil fica, DR None."""
    linhas = []
    for ano in (2018, 2019):
        for i in range(40):
            calc = i < 10 or i >= 30
            linhas.append(
                _linha(
                    5000 + i,
                    ano,
                    alavancagem=float(i + 1),
                    positiva=i in (0, 30),
                    mscore=-2.0 if calc else math.nan,
                    alerta_mscore=calc and i % 2 == 0,
                    alerta_dpo=i % 4 == 0,
                )
            )
    u = pd.DataFrame(linhas)
    u["em_alerta"] = u.alerta_mscore | u.alerta_dpo | u.alerta_juro
    d = calculo.partes_do_v1(u)
    assert list(d) == ["mscore", "dpo", "juro"]
    m, p, j = d["mscore"], d["dpo"], d["juro"]
    assert m["dr"] == pytest.approx(0.2, abs=1e-15) and m["decis_fora"] == 0
    assert (m["empresa_anos"], m["em_alerta"], m["positivas"], m["positivas_em_alerta"]) == (
        40,
        20,
        calculo.MENOS_DE_5,
        calculo.MENOS_DE_5,
    )
    toda = calculo.dr_nos_decis(u, {"m": u.alerta_mscore.to_numpy(bool)}, "alavancagem", 0)["m"]
    assert toda["dr"] == pytest.approx(0.25, abs=1e-15) and toda["decis_fora"] == 4  # os decis não são os das 80
    assert p["dr"] == pytest.approx(1 / 15, abs=1e-15) and p["empresa_anos"] == 80 and p["em_alerta"] == 20
    assert j["dr"] is None and j["decis_fora"] == 10 and j["em_alerta"] == 0
    for x in (m, p, j):  # só descrição: sem erro, sem z e sem intervalo
        assert x["erro"] is None and x["z"] is None and x["intervalo_95"] is None


def test_secundarias_nos_decis_de_roa_e_de_crescimento() -> None:
    """As duas secundárias dentro dos decis de ROA e, à parte, dentro dos de crescimento das vendas, na final, só como
    descrição (decisão de Roberto de 14/12/2026). O R2a, à mão, nos dados do teste do v1 com o alerta do R2a nas mesmas
    empresa-anos: as mesmas DR (0,2 e 0,125), sem erro, sem z e sem intervalo. A C1, na tabela sintética, é a conta da
    secundária (`poder_r2a.logistica_c1`) trocando só a variável dos decis, com o intervalo como descrição e sem z."""
    u, detalhe = _desempenho_a_mao()
    x = u.em_alerta.to_numpy(bool)
    d = calculo.secundarias_nos_decis_de_desempenho(u, detalhe, x)
    assert list(d) == [
        "r2a_nos_decis_de_roa",
        "c1_nos_decis_de_roa",
        "r2a_nos_decis_de_crescimento_das_vendas",
        "c1_nos_decis_de_crescimento_das_vendas",
    ]
    roa, cresc = d["r2a_nos_decis_de_roa"], d["r2a_nos_decis_de_crescimento_das_vendas"]
    assert roa["dr"] == pytest.approx(0.2, abs=1e-15) and cresc["dr"] == pytest.approx(0.125, abs=1e-15)
    for m in (roa, cresc):
        assert m["sem_valor_para_os_decis"] == 6 and m["erro"] is None and m["z"] is None and m["intervalo_95"] is None
    v1 = calculo.nos_decis_de_desempenho(u, detalhe, x)
    for nome in calculo.DESEMPENHO:  # o mesmo alerta, a mesma função: a mesma descrição do v1
        assert d[f"r2a_nos_decis_de_{nome}"] == v1[f"v1_nos_decis_de_{nome}"]

    s, detalhe, datas = _tabela(range(2018, 2023), n=200)
    rng = np.random.default_rng(14122026)  # o lucro e a receita, que a tabela sintética não traz; 1 em 10 sem lucro
    detalhe = {
        k: x
        | {
            "contas_t": x["contas_t"]
            | {
                "lucro_liquido": None if i % 10 == 0 else float(rng.normal(40, 120)),
                "receita_liquida": float(rng.uniform(800, 1200)),
            },
            "contas_t1": x["contas_t1"] | {"receita_liquida": float(rng.uniform(800, 1200))},
        }
        for i, (k, x) in enumerate(detalhe.items())
    }
    u = calculo.universo(calculo.com_desfecho(s, FINAL, datas)[0], FINAL)
    alerta = poder_r2a.alerta_r2a(u, calculo.valores_r2a(u, detalhe))
    d = calculo.secundarias_nos_decis_de_desempenho(u, detalhe, alerta)
    assert 0 < d["c1_nos_decis_de_roa"]["sem_valor_para_os_decis"] < len(u)
    assert d["c1_nos_decis_de_crescimento_das_vendas"]["sem_valor_para_os_decis"] == 0
    for nome, f in calculo.DESEMPENHO.items():
        v = calculo.valores_das_contas(u, detalhe, f)
        assert d[f"r2a_nos_decis_de_{nome}"] == calculo.dr_nos_decis(u.assign(c=v), {"r2a": alerta}, "c", 0)["r2a"]
        beta, erro = poder_r2a.logistica_c1(
            u.exercicio.to_numpy(np.int64),
            v,
            u[poder_r2a.COLUNAS_C1].to_numpy(float),
            u.positiva.to_numpy(bool),
            u.cd_cvm.to_numpy(),
        )
        assert math.isfinite(beta) and math.isfinite(erro) and erro > 0
        c1 = d[f"c1_nos_decis_de_{nome}"]
        assert c1 == {
            "empresa_anos": len(u),
            "sem_valor_para_os_decis": int(np.isnan(v).sum()),
            "coeficiente": beta,
            "erro": erro,
            "intervalo_95": [beta - calculo.Z_95 * erro, beta + calculo.Z_95 * erro],
        }
        assert "z" not in c1 and "p" not in c1  # só descrição: fora do Holm
    sem = calculo.secundarias_nos_decis_de_desempenho(u.assign(positiva=False), detalhe, alerta)
    assert sem["c1_nos_decis_de_roa"]["coeficiente"] is None and sem["c1_nos_decis_de_roa"]["intervalo_95"] is None


def test_leitura_anual_so_descreve() -> None:
    a = analises.ENSAIO["ensaio_leitura_2019"]
    s, detalhe, datas = _tabela(range(2019, 2020))
    r = calculo.analisa(a, s, detalhe, lambda: datas, reamostragens=POUCAS)
    assert "decisao" not in r and "secundarias" not in r and r["guardado_antes_do_desfecho"] == {}
    assert "fracao" not in r  # a leitura anual não tem fração de informação
    assert "jackknife_por_exercicio" not in r["descricoes"]  # com um exercício só, não há o que tirar
    assert not any(k.startswith("v1_nos_decis_de_") for k in r["descricoes"])  # só na intermediária e na final
    la = r["leitura_anual"]
    assert la["exercicio"] == 2019 and la["v1"]["dr"] == r["principal"]["dr"]
    assert la[estudo.FORA_FINANCEIRA] == la["empresa_anos"] - la["nao_financeiras"]
    for proibida in ("v2", "boba", "regra_boba", "em_alerta_v2"):
        assert proibida not in json.dumps(r)  # o v2 e a regra boba ficam fora, também como descrição


def test_descricoes_sao_lidas_depois_do_desfecho_e_com_as_versoes_da_amostra() -> None:
    s, detalhe, datas = _tabela(range(2018, 2023), n=200)
    ordem: list[Any] = []

    def le_8k() -> dict[str, list[str]]:
        ordem.append("8-K")
        return datas

    def le_num(tags: frozenset[str], versoes: set[str]) -> pd.DataFrame:
        ordem.append(("num", tags, len(versoes)))
        return pd.DataFrame(columns=mapa.COLUNAS_NUM)

    def le_ultimas() -> dict[str, str]:
        ordem.append("ultimas")
        return {}

    inter = decisao.fronteira_intermediaria(0.6)
    r = calculo.analisa(
        FINAL, s, detalhe, le_8k, planejadas=700, intermediaria=inter, le_num=le_num, le_ultimas=le_ultimas,
        reamostragens=POUCAS,
    )  # fmt: skip
    u = calculo.universo(s, FINAL)
    assert ordem == ["8-K", ("num", calculo.TAGS_DAS_DESCRICOES, u.versao.nunique()), "ultimas"]
    assert calculo.TAGS_DO_Z2 <= calculo.TAGS_DAS_DESCRICOES and set(mapa.TAGS_DO_MAPA) <= calculo.TAGS_DAS_DESCRICOES
    d = r["descricoes"]
    assert d["v1_nos_decis_do_z2"]["dr"] is None  # sem os lucros retidos e o EBIT, nenhum Z''
    assert d["variante_d"]["em_alerta"] == 0  # sem as contas, nenhum M da (d)
    assert set(d["sem_entrega_depois_do_corte"]) == {str(a) for a in range(2018, 2023)}


def test_calcula_recusa_a_reserva_antes_do_registro(tmp_path: Any) -> None:
    """A análise de verdade toca os dados reservados: antes do registro, do carimbo e da data, a reserva recusa antes
    de abrir qualquer arquivo (os caminhos nem existem)."""
    for nome in ("leitura_2025", "intermediaria", "final"):
        with pytest.raises(SystemExit, match="ainda não estão registrados"):
            calculo.calcula(
                analises.ANALISES[nome], date(2026, 12, 8), tmp_path / "nao.zip", tmp_path / "dff.csv",
                pasta=tmp_path, manifesto=tmp_path / "m.csv", registro=tmp_path / "registro.json",
            )  # fmt: skip
    assert reserva.toca_a_reserva(analises.ANALISES["leitura_2025"])


def test_calcula_guarda_a_data_real_do_calculo(monkeypatch: pytest.MonkeyPatch, tmp_path: Any) -> None:
    """Seção 5, item 5: se a janela não fechar na data da tabela, o cálculo espera, e a data real vai para o JSON (e
    para o relatório). A leitura pela reserva e as funções congeladas são trocadas por dados sintéticos."""
    a = analises.ENSAIO["ensaio_leitura_2019"]
    s, detalhe, datas = _tabela(range(2019, 2020))

    class Ea:
        pass

    ea = Ea()
    ea.detalhe = detalhe  # type: ignore[attr-defined]
    monkeypatch.setattr(reserva, "confere_trimestres_do_estudo", lambda *_: 68)  # a trava tem teste próprio
    monkeypatch.setattr(reserva, "le_fsds", lambda *_: "e")
    monkeypatch.setattr(estudo, "empresa_anos", lambda e, taxa: ea)
    monkeypatch.setattr(estudo, "motores", lambda x: (s, None))
    monkeypatch.setattr(emenda_parcial, "compara", lambda *_: pd.DataFrame(columns=emenda_parcial.COLUNAS))
    monkeypatch.setattr(reserva, "datas_8k", lambda *_: datas)
    monkeypatch.setattr(reserva, "ultimas_entregas", lambda *_: {})
    monkeypatch.setattr(reserva, "le_tags", lambda *_, **__: pd.DataFrame(columns=mapa.COLUNAS_NUM))
    r = calculo.calcula(a, date(2021, 5, 7), tmp_path / "s.zip", tmp_path / "dff.csv", reamostragens=POUCAS)
    assert r["data_real_do_calculo"] == "2021-05-07" and r["data_do_calculo"] == a.data_do_calculo.isoformat()
    assert r["emenda_parcial"]["por_exercicio"]["2019"]["versao_usada_e_emenda"] == 0  # a contagem do EUA-19


def test_a_emenda_parcial_entra_antes_do_desfecho_com_a_mascara() -> None:
    """A contagem da emenda parcial (EUA-19; decisão de Roberto de 13/12/2026) é a de `emenda_parcial.resumo`, com a
    máscara da confirmação, guardada no passo (1), antes da leitura dos 8-K; sem as emendas, fica ausente."""
    a = analises.ENSAIO["ensaio_leitura_2019"]
    s, detalhe, datas = _tabela(range(2019, 2020))
    linhas = [
        {"cd_cvm": str(i), "dt_refer": "2019-12-31", "exercicio": 2019, "situacao_usada": estudo.FORA_SEM_RECEITA,
         "situacao_original": emenda_parcial.AVALIADA_V1, "original_no_corte": True, "faltam": ("receita_liquida",)}
        for i in range(6)
    ]  # fmt: skip
    emendas = pd.DataFrame(linhas, columns=emenda_parcial.COLUNAS)
    lidos: list[str] = []

    def le() -> Any:
        lidos.append("8-K")
        return datas

    r = calculo.analisa(a, s, detalhe, le, emendas=emendas, reamostragens=POUCAS)
    assert r["emenda_parcial"] == emenda_parcial.resumo(emendas, a.exercicios, calculo.conta)
    ano = r["emenda_parcial"]["por_exercicio"]["2019"]
    assert ano["versao_usada_e_emenda"] == 6 and ano["exclusao_4"] == {"sairia": 6, "entraria": 0}
    assert ano["por_conta"]["receita_liquida"] == 6 and ano["por_conta"]["ativo_total"] == 0
    assert list(r).index("emenda_parcial") < list(r).index("episodios") and lidos == ["8-K"]
    assert calculo.analisa(a, s, detalhe, lambda: datas, reamostragens=POUCAS)["emenda_parcial"] is None
