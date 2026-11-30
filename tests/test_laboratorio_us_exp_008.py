"""O experimento US-EXP-008 v1 do laboratório (ficha aprovada por Roberto em 30/11/2026 com ajustes): os coeficientes
e o corte que a ficha cita de Beneish (1999), Tabela 3, p. 29, são os do v1 (chiocca/sinais/mscore.py)."""

from __future__ import annotations

import math
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from chiocca.laboratorio import registro, saida
from chiocca.laboratorio.eua import us_exp_008 as e
from chiocca.sinais import mscore
from chiocca.sinais_amostra import CORTE_M
from tests.test_laboratorio_us_exp_005 import _base
from tests.test_v2_docs import numeros


def test_coeficientes_e_corte_da_ficha_iguais_aos_do_v1() -> None:
    f = registro.le(registro.PASTA / "US-EXP-008-v1.json")
    texto = next(p["pt"] for p in f["parametros"] if p["pt"].startswith("Alerta:"))
    lidos = {n: float(v.replace("−", "-").replace(",", ".")) for n, v in re.findall(r"(\w+) (−?\d+,\d+)", texto)}
    assert lidos.pop("constante") == mscore.INTERCEPTO
    assert lidos == mscore.COEFICIENTES
    assert "M > −1,78" in texto and CORTE_M == -1.78


# ---- as peças, com dados sintéticos ----

T, T1 = "20201231", "20191231"


def _valores(sem: tuple[str, ...] = (), **extra: float) -> dict[tuple[str, str, str], float]:
    """Uma entrega sintética com todas as contas do M-score em t e em t−1 (fluxos com qtrs 4, saldos com 0)."""
    saldo = {"Assets": (1000, 900), "AssetsCurrent": (400, 380), "AccountsReceivableNetCurrent": (120, 100),
             "PropertyPlantAndEquipmentNet": (300, 280), "LiabilitiesCurrent": (250, 240),
             "LongTermDebtNoncurrent": (200, 210)}  # fmt: skip
    fluxo = {"Revenues": (800, 700), "CostOfRevenue": (500, 430), "SellingGeneralAndAdministrativeExpense": (150, 140),
             "DepreciationDepletionAndAmortization": (40, 38), "IncomeLossFromContinuingOperations": (60, 55),
             "NetIncomeLoss": (60, 55), "NetCashProvidedByUsedInOperatingActivities": (30, 70)}  # fmt: skip
    v: dict[tuple[str, str, str], float] = {}
    for tags, q in ((saldo, "0"), (fluxo, "4")):
        for tag, (a, b) in tags.items():
            if tag not in sem:
                v[(tag, T, q)], v[(tag, T1, q)] = float(a), float(b)
    for chave, x in extra.items():
        tag, data, q = chave.split("__")
        v[(tag, data, q)] = x
    return v


def test_completa_a_so_onde_o_mapa_falta() -> None:
    from chiocca.eua import mapa

    vm = _valores(sem=("LongTermDebtNoncurrent", "SellingGeneralAndAdministrativeExpense"))
    vc = {("LongTermDebt", T, "0"): 260.0, ("LongTermDebtCurrent", T, "0"): 40.0,
          ("GeneralAndAdministrativeExpense", T, "4"): 90.0, ("SellingExpense", T, "4"): 50.0}  # fmt: skip
    c, marcas = e.completa_a(mapa.contas(vm, T)[0], vc, T)
    assert c["emprestimos_lp"] == 220.0 and c["despesas_vendas"] == -140.0 and c["despesas_gerais_adm"] == 0.0
    assert marcas == {"lp": True, "sga": True, "lp_negativa": False}
    # dívida total menor que a parcela corrente: continua ausente e é contada; total zero: dívida zero
    c2, m2 = e.completa_a(mapa.contas(vm, T)[0], {**vc, ("LongTermDebtCurrent", T, "0"): 300.0}, T)
    assert c2["emprestimos_lp"] is None and m2["lp_negativa"]
    c3, _ = e.completa_a(mapa.contas(vm, T)[0], {("LongTermDebt", T, "0"): 0.0}, T)
    assert c3["emprestimos_lp"] == 0.0
    # onde o mapa traz a conta, nada muda
    cheio = mapa.contas(_valores(), T)[0]
    assert e.completa_a(cheio, vc, T)[0] == cheio
    assert e.completa_a(cheio, vc, None)[1] == {"lp": False, "sga": False, "lp_negativa": False}


def test_sem_divida_nem_juros() -> None:
    v = _valores(sem=("LongTermDebtNoncurrent",))
    assert e.sem_divida_nem_juros(v, T)
    assert not e.sem_divida_nem_juros({**v, ("InterestExpense", T, "4"): 5.0}, T)
    assert not e.sem_divida_nem_juros({**v, ("LongTermNotesPayable", T, "0"): 5.0}, T)
    assert not e.sem_divida_nem_juros(v, None)


def test_valores_neutros_do_artigo_e_a_regra_da_robustez() -> None:
    from chiocca.eua import mapa

    vm = _valores(sem=("SellingGeneralAndAdministrativeExpense", "DepreciationDepletionAndAmortization"))
    t, t1 = mapa.contas(vm, T)[0], mapa.contas(vm, T1)[0]
    assert mscore.calcula(t, t1).m.valor is None
    m, neutros, faltam = e.m_com_neutros(t, t1, e.NEUTRO_QUANDO)
    assert sorted(neutros) == ["DEPI", "SGAI"] and faltam == []
    comp: dict[str, float] = {n: float(r.valor or 0.0) for n, r in mscore.calcula(t, t1).componentes.items()}
    comp |= {"DEPI": 1.0, "SGAI": 1.0}
    esperado = mscore.INTERCEPTO + math.fsum(mscore.COEFICIENTES[n] * v for n, v in comp.items())
    assert m is not None and math.isclose(m, esperado)
    # sem regra, nenhum neutro; com o denominador zero, só a regra da robustez neutraliza o SGAI
    assert e.m_com_neutros(t, t1, {})[0] is None
    t_zero = {**mapa.contas(_valores(), T)[0], "receita_liquida": 0.0}
    assert "SGAI" not in e.m_com_neutros(t_zero, mapa.contas(_valores(), T1)[0], e.NEUTRO_QUANDO)[1]


def test_variantes_numa_empresa_ano() -> None:
    cheio = e.variantes(_valores(), {}, T, T1)
    assert cheio["m_congelado"] is not None and all(cheio[f"m_{v}"] == cheio["m_congelado"] for v in e.VARIANTES)
    # sem a dívida do mapa: (a) completa pela total menos a corrente nas duas datas
    vm = _valores(sem=("LongTermDebtNoncurrent",))
    vc = {("LongTermDebt", d, "0"): 250.0 for d in (T, T1)} | {("LongTermDebtCurrent", d, "0"): 30.0 for d in (T, T1)}
    x = e.variantes(vm, vc, T, T1)
    assert x["m_congelado"] is None and x["m_a"] is not None and x["comp_lp_t"] and x["comp_lp_t1"]
    # sem tag de dívida e sem juros nas duas datas: (b) põe dívida zero; (a) não
    y = e.variantes(vm, {}, T, T1)
    assert y["zero_de_divida"] and y["m_a"] is None and y["m_b"] is not None and y["m_d"] is not None
    # sem t−1, nada se completa
    assert e.variantes(vm, vc, T, None)["m_a"] is None


def test_ordem_do_historico_desempatada_pela_alavancagem() -> None:
    s = pd.DataFrame({"cd_cvm": [1, 2, 3, 4], "exercicio": [2020] * 4, "alavancagem": [0.2, 0.9, np.nan, 0.5]})
    pos = e.ordem_historico(s, np.array([True, False, True, True]))
    # com histórico: 0,5 (4) e 0,2 (1), sem alavancagem (3) no fim do grupo; depois quem não tem (2)
    assert list(pos) == [1, 3, 2, 0]


def test_escolha_e_desempate_pela_ordem_das_variantes() -> None:
    c = [
        {"variante": "d", "precisao_5": 0.1},
        {"variante": "b", "precisao_5": 0.1},
        {"variante": "a", "precisao_5": 0.05},
    ]
    assert e.escolhe(c)["variante"] == "b"


def _linhas(n: int = 60) -> pd.DataFrame:
    rng = np.random.default_rng(3)
    congelado = np.where(rng.uniform(size=n) < 0.3, rng.normal(-2, 1, n), np.nan)
    d: dict[str, object] = {
        "cik": np.arange(n) % 30,
        "exercicio": 2011 + np.arange(n) % 14,
        "setor": ["10", "20", "99"] * (n // 3),
        "quintil": [str(1 + k % 5) for k in range(n)],
        "avaliada": rng.uniform(size=n) < 0.7,
        "m_congelado": congelado,
    }
    ms = {"congelado": congelado}
    for v in e.VARIANTES:
        ms[v] = np.where(np.isnan(congelado) & (rng.uniform(size=n) < 0.3), -1.0, congelado)
        d[f"m_{v}"] = ms[v]
    for v in e.TODAS:
        d[f"faltam_{v}"] = ["LVGI,SGAI" if np.isnan(x) else "" for x in ms[v]]
    marcas = ["comp_lp_t", "comp_lp_t1", "comp_sga_t", "comp_sga_t1", "lp_negativa", "zero_de_divida", "robustez_c",
              "robustez_d", *[f"neutro_{v}_{k}" for v in ("c", "d") for k in e.NEUTRO_QUANDO]]  # fmt: skip
    for c in marcas:
        d[c] = rng.uniform(size=n) < 0.2
    return pd.DataFrame(d)


def test_cobertura_so_agregados_e_a_parada() -> None:
    p1 = e.cobertura(_linhas())
    assert saida.problemas(p1) == []
    nf = next(c for c in p1["total"]["celulas"] if c["universo"] == "nao_financeiras")
    assert nf["empresa_anos"] == 60 and all(nf[f"{v}_acrescenta"] >= 0 for v in e.VARIANTES)
    assert e.sem_cobertura_nova(p1) == [v for v in e.VARIANTES if nf[f"{v}_acrescenta"] == 0]
    sem = _linhas().assign(**{f"m_{v}": _linhas().m_congelado for v in e.VARIANTES})
    assert e.sem_cobertura_nova(e.cobertura(sem)) == list(e.VARIANTES)


def test_partes_2_e_3_e_o_documento_com_dados_sinteticos() -> None:
    from chiocca.laboratorio.eua import us_exp_005 as e5

    s = e5.universo(_base())
    rng = np.random.default_rng(11)
    base = np.where(rng.uniform(size=len(s)) < 0.4, s.mscore.to_numpy(float), np.nan)
    m = {"congelado": base}
    for v in e.VARIANTES:
        m[v] = np.where(np.isnan(base) & (rng.uniform(size=len(s)) < 0.5), rng.normal(-1.5, 1, len(s)), base)
    hist = rng.uniform(size=len(s)) < 0.2
    dec = e5.decis(s, "alavancagem")
    p2 = e.parte_2(s, dec, m, hist, 20, 1)
    assert [c["regra"] for c in p2["regras_e_sinais"]["celulas"]] == [*e.TODAS, "historico_402"]
    p3 = e.parte_3(s, dec, m, e.c1(s), hist, 20, 1)
    nomes = [c["ordenacao"] for c in p3["medida"]["celulas"]]
    assert nomes[-6:] == ["congelado", "v1", "c1", "alavancagem", "historico_402", "sorteio"]
    assert (p3["escolhida"] is None) == p3["criterio"]["nenhuma_entrou"]
    res = {
        "id": e.ID,
        "versao_da_ficha": 1,
        "rotulo": dict(registro.ROTULO),
        "usa_desfecho": True,
        "conferencia_do_congelado": {"registrado": e.REGISTRADO_EUA03, "igual": True},
        "parte_1": e.cobertura(_linhas()),
        "parte_2": p2,
        "parte_3": p3,
    }
    assert saida.problemas(res) == []
    pt, en = e.documento(res, "pt"), e.documento(res, "en")
    assert "**exploratório, não registrado.**" in pt and "**exploratory, not registered.**" in en
    assert numeros(pt, "pt") == numeros(en, "en")
    parou = {**res, "parou_na_cobertura": {"variantes_sem_cobertura_nova": ["b"]}}
    del parou["parte_2"], parou["parte_3"]
    assert "parou depois da parte 1" in e.documento(parou, "pt") and "stopped after part 1" in e.documento(parou, "en")


def test_rodar_para_se_o_congelado_nao_bate(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    from chiocca.laboratorio import procedencia, reserva

    ficha = tmp_path / "f.json"
    ficha.write_text('{"rotulo": {"pt": "x", "en": "x"}, "reamostragens": 10, "semente": 1}', encoding="utf-8")
    monkeypatch.setattr(procedencia, "arquivo", lambda nome: procedencia.Origem(nome, tmp_path / "x", "0" * 64, "l"))
    monkeypatch.setattr(procedencia, "sha_registrado", lambda nome: "0" * 64)
    t = pd.DataFrame(
        {"amostra": ["nao_financeira"], "versao": ["a1"], "periodo": [float(T)], "data_anterior": [float(T1)],
         "mscore": [-9.0], "exercicio": [2020], "cd_cvm": [1], "sic": [1000]}
    )  # fmt: skip
    monkeypatch.setattr(reserva, "le_tabela", lambda colunas, usa_desfecho=False, **k: (
        pytest.fail("não pode ler o desfecho") if usa_desfecho else t))  # fmt: skip
    monkeypatch.setattr(reserva, "le_tags", lambda *a, **k: pd.DataFrame(columns=["adsh", "tag", "version", "ddate",
                        "qtrs", "uom", "segments", "coreg", "value"]))  # fmt: skip
    assert e.rodar(ficha) == 1


def test_universo_pela_linha_com_duas_empresa_anos_no_mesmo_exercicio() -> None:
    # a execução de 30/11/2026 parou aqui: o par CIK e exercício se repete (exercício que muda de data), e só a linha
    # da tabela identifica a empresa-ano
    from chiocca.laboratorio.eua import us_exp_005 as e5

    t = _base(n_por_ano=6).iloc[:12].copy()
    t.loc[1, ["cd_cvm", "exercicio"]] = t.loc[0, ["cd_cvm", "exercicio"]].to_numpy()
    t.index = t.index + 100  # a linha de origem não começa em 0
    s = e.no_universo(t)
    assert len(s) == len(e5.universo(t)) and list(s.linha) == list(t.index)
    linhas = pd.DataFrame({f"m_{v}": t.index.to_numpy(float) * (k + 1) for k, v in enumerate(e.TODAS)}, index=t.index)
    m = e.valores_no_universo(s, linhas)
    assert all(len(m[v]) == len(s) for v in e.TODAS)
    assert list(m["congelado"]) == list(t.index.to_numpy(float)) and list(m["a"]) == list(2 * t.index.to_numpy(float))


def test_resultado_real_com_documentos_e_relatorio_iguais_aos_gerados() -> None:
    import json

    caminho = registro.RESULTADOS / f"{e.ID}-v1.json"
    if not caminho.exists():
        pytest.skip("o US-EXP-008 ainda não rodou")
    res = json.loads(caminho.read_text(encoding="utf-8"))
    assert saida.problemas(res) == [] and res["rotulo"] == registro.ROTULO
    for lang, destino in e.DOCUMENTOS.items():
        assert destino.read_text(encoding="utf-8") == e.documento(res, lang)
    assert e.premissas_da_leitura(res) == []
    for lang, destino in e.RELATORIOS.items():
        assert destino.read_text(encoding="utf-8") == e.relatorio(res, lang)
    pt, en = e.relatorio(res, "pt"), e.relatorio(res, "en")
    assert numeros(pt, "pt") == numeros(en, "en")
    assert numeros(e.documento(res, "pt"), "pt") == numeros(e.documento(res, "en"), "en")
    assert "**não acrescenta**" in pt and "**does not add**" in en and "p.p.." not in pt
    # um resultado que mudasse a leitura não gera o relatório
    res["parte_3"]["criterio"]["acrescenta"] = True
    with pytest.raises(ValueError, match="não vale para este resultado"):
        e.relatorio(res, "pt")
