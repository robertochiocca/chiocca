"""O US-EXP-011 (desenho aprovado por Roberto em 26/12/2026) só com dados inventados: o índice congelado com as
constantes dos EUA; a lista de 10% por exercício, também dentro de cada reamostragem; a leitura escrita antes; as
conferências que param tudo; a execução inteira; e a simulação, com a mesma conta do experimento e sem o desfecho.
Nenhum dado da SEC é lido."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest

from chiocca.laboratorio import procedencia, registro, reserva, saida
from chiocca.laboratorio.brasil import indice_de_pesos as ip
from chiocca.laboratorio.brasil import medida_unica as mu
from chiocca.laboratorio.eua import para_o_br_exp_008 as contas
from chiocca.laboratorio.eua import us_exp_005 as e5
from chiocca.laboratorio.eua import us_exp_006_v2 as e6
from chiocca.laboratorio.eua import us_exp_008 as e8
from chiocca.laboratorio.eua import us_exp_009 as e9
from chiocca.laboratorio.eua import us_exp_011 as e
from chiocca.laboratorio.eua import us_exp_011_simulacao as sim
from chiocca.laboratorio.eua import us_exp_011_textos as textos
from chiocca.v2.estudo2 import secundaria
from tests.test_laboratorio_para_o_br_exp_008 import _contas
from tests.test_laboratorio_us_exp_005 import _base
from tests.test_v2_docs import numeros

POUCAS = 40


def _m(companhias: int = 60, semente: int = 3) -> pd.DataFrame:
    """As empresa-anos inventadas de 2018 a 2024, com os ingredientes, as notas e os outros sinais."""
    s = e8.no_universo(_base(n_por_ano=companhias).sort_values(["cd_cvm", "exercicio"]).reset_index(drop=True))
    m = e.da_medida(s)
    rng, n = np.random.default_rng(semente), len(m)
    x = np.abs(rng.normal(0, 0.05, (n, len(ip.INGREDIENTES)))) * (rng.random((n, len(ip.INGREDIENTES))) < 0.4)
    x[rng.random(n) < 0.05] = np.nan
    faltas = {f"falta_{k}": (rng.random(n) < 0.2) & (x[:, i] == 0) for i, k in enumerate(ip.INGREDIENTES)}
    m = m.assign(
        **{k: x[:, i] for i, k in enumerate(ip.INGREDIENTES)},
        **faltas,
        **e.notas(x, e.congelado()),
        r2a=np.where(rng.random(n) < 0.9, rng.normal(0, 0.05, n), np.nan),
        c1=e8.c1(m),
        **{v: np.where(rng.random(n) < 0.9, rng.normal(0, 0.1, n), np.nan) for v in e9.DESEMPENHO},
    )
    return m.assign(alavancagem=m.alavancagem.where(rng.random(n) > 0.02))


# ---- o índice congelado ----


def test_a_nota_usa_as_constantes_dos_eua_e_pesos_iguais() -> None:
    indice = e.congelado()
    eua = indice["constantes"]["eua"]
    metade = [eua["percentil_99"][k] / 2 for k in ip.INGREDIENTES]
    acima = [10.0] * len(ip.INGREDIENTES)  # tudo vai ao percentil 99
    sem = [math.nan, *metade[1:]]
    n = e.notas(np.array([metade, acima, sem]), indice)
    partes = {k: eua["percentil_99"][k] / eua["desvio"][k] for k in ip.INGREDIENTES if k != ip.CAIXA}
    assert n["indice"][:2] == pytest.approx([sum(partes.values()) / 2, sum(partes.values())])
    del partes[ip.FORNECEDORES]
    assert n["sem_fornecedores"][:2] == pytest.approx([sum(partes.values()) / 2, sum(partes.values())])
    assert np.isnan(n["indice"][2]) and np.isnan(n["sem_fornecedores"][2])
    # sem pedir o país, a conta continua a do Brasil, como no BR-EXP-006 v2
    x = np.array([metade])
    assert ip.nota_congelada(x, indice)[0] == ip.nota_congelada(x, indice, "brasil")[0] != n["indice"][0]


def test_outro_indice_e_recusado(monkeypatch: pytest.MonkeyPatch) -> None:
    indice = e.congelado()
    for troca in ({"segue": ip.APRENDIDA}, {"pesos": {ip.SIMPLES: {**indice["pesos"][ip.SIMPLES], ip.JUROS: 2.0}}}):
        with monkeypatch.context() as mp:
            mp.setattr(e.reserva_br, "le_indice_congelado", lambda t=troca: {**indice, **t})
            with pytest.raises(SystemExit, match="pesos iguais"):
                e.congelado()
    monkeypatch.setattr(e, "INDICE_SHA256", "0" * 64)
    with pytest.raises(SystemExit, match="não é o da ficha"):
        e.congelado()


# ---- a lista ----


def test_a_lista_de_cada_exercicio_e_os_desempates() -> None:
    """11 empresa-anos em 2018 (2 na lista) e 10 em 2019 (1 na lista): a maior nota, depois a maior alavancagem, depois
    o menor CIK; quem não tem nota nunca entra."""
    ex = np.array([2018] * 11 + [2019] * 10)
    nota = np.array([3.0, 5, 5, 5, math.nan, 1, 1, 1, 1, 1, 1] + [2.0, 2, 2, 0, 0, 0, 0, 0, 0, math.nan])
    alav = np.array([0.9, 0.2, 0.7, math.nan, 9, 0, 0, 0, 0, 0, 0] + [0.5, 0.5, 0.1, 0, 0, 0, 0, 0, 0, 9])
    cik = np.array([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11] + [8, 7, 6, 5, 4, 3, 2, 1, 9, 10])
    na_lista = e.lista(e.posicoes(nota, alav, cik), ex)
    assert np.flatnonzero(na_lista).tolist() == [1, 2, 12]
    assert (na_lista == mu.no_orcamento(ex, [nota, alav], cik)).all()  # a mesma lista do laboratório do Brasil


def test_a_lista_do_indice_e_a_da_funcao_do_brasil() -> None:
    m = _m()
    ex, cik, alav = m.exercicio.to_numpy(np.int64), m.cd_cvm.to_numpy(np.int64), m.alavancagem.to_numpy(float)
    o = e.ordens(m)
    for n, chaves in {"indice": [m.indice.to_numpy(float), alav], "alavancagem": [alav]}.items():
        assert (e.lista(o[n], ex) == mu.no_orcamento(ex, chaves, cik)).all(), n
    assert e.lista(o["indice"], ex).sum() == 7 * 6


def test_na_reamostragem_a_lista_e_refeita_por_exercicio() -> None:
    """As linhas repetidas contam de novo, o orçamento é o das linhas sorteadas de cada exercício, e, num exercício só,
    a conta é a do US-EXP-005."""
    rng = np.random.default_rng(5)
    ex, pos = np.repeat([2018, 2019], [37, 52]), rng.permutation(89)
    y = rng.random(89) < 0.3
    for _ in range(20):
        idx = rng.integers(0, 89, 89)
        certas: list[int] = []
        for a in (2018, 2019):
            doano = sorted((i for i in idx.tolist() if ex[i] == a), key=lambda i: pos[i])
            certas += doano[: -(-len(doano) // 10)]
        assert sorted(e.escolhidas(pos, ex, idx).tolist()) == sorted(certas)
        assert e.precisao_da_lista(pos, ex, y)(idx) == pytest.approx(y[certas].mean())
    um = np.full(89, 2018)
    idx = rng.integers(0, 89, 89)
    assert e.precisao_da_lista(pos, um, y)(idx) == pytest.approx(e5.precisao_no_topo(pos, y, 0.10)(idx))


@pytest.mark.parametrize(
    "dif,dr,certo",
    [
        (0.001, 0.001, "acrescenta"),
        (0.001, 0.0, "nao_acrescenta"),
        (0.0, 0.001, "nao_acrescenta"),
        (-0.001, 0.02, "nao_acrescenta"),
        (0.02, -0.001, "nao_acrescenta"),
        (None, 0.02, "nao_acrescenta"),
        (0.02, math.nan, "nao_acrescenta"),
    ],
)
def test_so_as_duas_condicoes_juntas_acrescentam(dif: float | None, dr: float | None, certo: str) -> None:
    assert e.leitura(dif, dr) == certo


# ---- as medidas e os documentos ----


def _publicadas(m: pd.DataFrame, semente: int = 1) -> list[dict[str, Any]]:
    o = e.ordens(m)
    return e.topo_do_periodo(m, {n: o[n] for n in e.PUBLICADAS}, POUCAS, semente)


def _resultado(m: pd.DataFrame) -> dict[str, Any]:
    return {
        "id": e.ID,
        "versao_da_ficha": e.VERSAO,
        "rotulo": dict(registro.ROTULO),
        "usa_desfecho": True,
        "indice": {"sha256": e.INDICE_SHA256, "versao": "simples", "constantes_de": "eua"},
        **e.mede(m, _publicadas(m), POUCAS, 1),
        "execucao": {"commit": "a" * 40},
    }


def test_mede_so_agregados_e_a_conta_que_decide() -> None:
    m = _m()
    res, o = _resultado(m), e.ordens(m)
    assert saida.problemas(res) == []
    y, ex = m.positiva.to_numpy(bool), m.exercicio.to_numpy(np.int64)
    listas = {n: e.lista(pos, ex) for n, pos in o.items()}
    celulas = res["lista"]["ordenacoes"]["celulas"]
    assert [c["ordenacao"] for c in celulas] == ["indice", "sem_fornecedores", "r2a", "c1", "v1", "alavancagem"]
    assert all(c["precisao"] == pytest.approx(y[listas[c["ordenacao"]]].mean()) for c in celulas)
    assert res["lista"]["sorteio_acertaria"] == pytest.approx(sum(6 * y[ex == a].mean() for a in range(2018, 2025)))
    # os dois limites, refeitos com as funções congeladas e o mesmo sorteio
    dec = e5.decis(m, "alavancagem")
    estat = {n: e.precisao_da_lista(o[n], ex, y) for n in ("indice", "alavancagem")}
    estat["dr"] = e5.dr_nos_decis(dec, listas["indice"], y)[0]
    b = secundaria.bootstrap_por_companhia(m.cd_cvm.to_numpy(str), estat, POUCAS, 1)
    c = res["criterio"]
    assert c["dif_limite_inferior"] == secundaria.limite_inferior(b["indice"] - b["alavancagem"])
    assert c["dr_limite_inferior"] == secundaria.limite_inferior(b["dr"])
    assert c["leitura"] == e.leitura(c["dif_limite_inferior"], c["dr_limite_inferior"])
    assert [x["variavel"] for x in res["dentro_dos_decis"]["celulas"]] == [
        "alavancagem",
        "roa",
        "crescimento_das_vendas",
    ]
    # o topo do período do índice ao lado das já publicadas, e nenhum acerto por exercício
    assert [x["ordenacao"] for x in res["topo_5_do_periodo"]["ordenacoes"]["celulas"]] == ["indice", *e.PUBLICADAS]
    assert res["topo_5_do_periodo"]["ordenacoes"]["celulas"][1:] == _publicadas(m)
    assert {"acertos", "precisao"}.isdisjoint(res["por_exercicio"]["celulas"][0])
    cob = res["cobertura"]
    com = m[m.indice.notna()]
    assert (cob["com_nota"], cob["sem_nota"]) == (len(com), len(m) - len(com)) and list(cob["por_ingrediente"]) == list(
        ip.INGREDIENTES
    )
    for k, x in cob["por_ingrediente"].items():
        assert sum(x.values()) == len(com) and x["acima_de_zero"] == int((com[k] > 0).sum())
        assert x["zero_por_falta"] == int(com[f"falta_{k}"].sum())


def test_a_lista_com_empresa_ano_sem_valor_para_tudo() -> None:
    m = _m()
    m["r2a"] = np.where(m.exercicio == 2019, np.nan, m.r2a)
    with pytest.raises(ValueError, match="r2a tem empresa-ano sem valor"):
        e.da_lista(m, e.ordens(m), 2, 1)


def _com_leitura(res: dict[str, Any], qual: str) -> dict[str, Any]:
    novo = json.loads(json.dumps(res))
    sinal = 0.004 if qual == "acrescenta" else -0.004
    novo["criterio"] = {"dif_limite_inferior": sinal, "dr_limite_inferior": 0.005, "leitura": qual}
    return dict(novo)


@pytest.fixture()
def simulacao_inventada(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    linhas = [{"repeticao": r, "efeito": f, "acrescenta": f / 10 + r / 100} for r in (1.0, 1.81) for f in sim.EFEITOS]
    destino = tmp_path / "simulacao.json"
    destino.write_text(json.dumps({"linhas": linhas}), encoding="utf-8")
    monkeypatch.setattr(sim, "DESTINO", destino)


def test_os_documentos_em_pt_e_en_nas_duas_leituras(simulacao_inventada: None) -> None:
    res = _resultado(_m())
    for qual, (pt_, en_) in {
        "acrescenta": ("o índice acrescenta", "the index adds"),
        "nao_acrescenta": ("o índice não acrescenta", "the index does not add"),
    }.items():
        r = _com_leitura(res, qual)
        for faz in (textos.documento, textos.relatorio):
            pt, en = faz(r, "pt"), faz(r, "en")
            assert pt_ in pt and en_ in en and numeros(pt, "pt") == numeros(en, "en")
            assert "{" not in pt + en and "None" not in pt and "nan" not in (pt + en).split()
    curto = textos.relatorio(_com_leitura(res, "nao_acrescenta"), "pt")
    assert "**Condição 1, não cumprida:**" in curto and "**Condição 2, cumprida:**" in curto
    assert "em 21,0% a 21,8% das vezes" in curto and "sem nenhuma ligação, em 11,0% a 11,8%" in curto
    assert "não entra na confirmação" in curto
    assert "Roberto decide até 26/02/2027" in textos.relatorio(_com_leitura(res, "acrescenta"), "pt")


def test_o_numero_de_1_a_4_nao_sai_pela_diferenca() -> None:
    """A nota que falta em 3, o ingrediente acima de zero em 2 e a lista com 1 sem alavancagem: nenhum dos três sai, nem
    pela conta com o total."""
    m = _m()
    com = m.index[m.indice.notna()]
    x = m[list(ip.INGREDIENTES)].fillna(0.01).to_numpy(float)
    x[:3] = np.nan
    x[3:, ip.INGREDIENTES.index(ip.JUROS)] = [0.05] * 2 + [0.0] * (len(m) - 5)
    m = m.assign(**{k: x[:, i] for i, k in enumerate(ip.INGREDIENTES)}, falta_juros=False, **e.notas(x, e.congelado()))
    na_lista = np.flatnonzero(e.lista(e.ordens(m)["indice"], m.exercicio.to_numpy(np.int64)))
    m = m.assign(alavancagem=m.alavancagem.fillna(0.5).where(np.arange(len(m)) != na_lista[0]))
    res = _resultado(m)
    assert len(com) < len(m) and saida.problemas(res) == []
    assert (res["cobertura"]["com_nota"], res["cobertura"]["sem_nota"]) == ("oculto", "menos de 5")
    assert res["cobertura"]["por_ingrediente"]["juros"] == {
        "acima_de_zero": "menos de 5",
        "zero_com_as_contas": "oculto",
        "zero_por_falta": 0,
    }
    alavancagem = res["dentro_dos_decis"]["celulas"][0]
    assert (alavancagem["na_lista"], alavancagem["na_lista_sem_valor"]) == ("oculto", "menos de 5")
    assert (alavancagem["empresa_anos"], alavancagem["sem_valor"]) == ("oculto", "menos de 5")
    pt, en = textos.documento(res, "pt"), textos.documento(res, "en")
    assert "| juros acima da taxa | menos de 5 | oculto | 0 |" in pt
    assert "| interest above the rate | fewer than 5 | hidden | 0 |" in en


# ---- as conferências antes de medir ----


def test_as_publicadas_sao_as_do_us_exp_006_v2() -> None:
    p = {x["ordenacao"]: x for x in e.ja_publicadas(json.loads(e.RESULTADO_006.read_text(encoding="utf-8")))}
    assert list(p) == ["r2a", "c1", "v1", "alavancagem"]
    assert (p["r2a"]["empresa_anos"], p["r2a"]["positivas"]) == (16894, 309)
    assert round(100 * p["r2a"]["precisao_5%"], 2) == 4.26 and round(100 * p["alavancagem"]["precisao_5%"], 2) == 3.31
    assert round(100 * p["r2a"]["dif_precisao_5_limite_inferior"], 2) == -0.24
    assert set(p["alavancagem"]) == {"ordenacao", "companhias", "empresa_anos", "positivas", "precisao_5%", "lift_5%"}


def test_a_medida_refeita_tem_de_ser_a_publicada() -> None:
    m = _m()
    certas = _publicadas(m)
    assert e.confere_topo(_publicadas(m), certas) == []
    outra = [dict(x) for x in certas]
    outra[0]["dif_precisao_5_limite_inferior"] += 1e-9
    assert e.confere_topo(outra, certas) == ["r2a: dif_precisao_5_limite_inferior difere do US-EXP-006 v2"]
    assert e.confere_topo(_publicadas(m, semente=2), certas)  # outro sorteio de companhias: outros limites
    assert e.confere_topo([{**certas[0], "ordenacao": "c1"}, *certas[1:]], certas) == ["r2a: outras medidas"]


def test_a_medida_refeita_e_a_conta_do_us_exp_006_v2() -> None:
    """Nas mesmas empresa-anos inventadas, os 5% do topo saem iguais aos da função que o US-EXP-006 v2 usou, também nos
    limites inferiores: a conferência que para tudo só acusa diferença de verdade."""
    s = e8.no_universo(_base(n_por_ano=60).sort_values(["cd_cvm", "exercicio"]).reset_index(drop=True))
    rng, n = np.random.default_rng(4), len(s)
    r2a = np.where(rng.random(n) < 0.9, rng.normal(0, 0.05, n), np.nan)
    nada = np.full(n, np.nan)
    sn = {k: {"valor": nada, "percentil": nada, "alerta": np.arange(n) % 9 == 0} for k in e6.SINAIS}
    sn["R2a"] = {"valor": r2a, "percentil": r2a, "alerta": s.positiva.to_numpy(bool)}  # só ele entra no passo 1
    dec = e5.decis(s, "alavancagem")
    b = e6.parte_b(s, dec, dec, sn, np.arange(n) % 11 == 0, e8.c1(s), s.TATA.to_numpy(float), POUCAS, 1)
    assert b["escolhida"] == "R2a"
    m = e.da_medida(s.assign(r2a=r2a, c1=e8.c1(s), indice=0.0, sem_fornecedores=0.0))
    assert e8.c1(m) == pytest.approx(m.c1.to_numpy(float), nan_ok=True)
    assert e.confere_topo(_publicadas(m), e.ja_publicadas({"parte_b": b})) == []


def test_as_contagens_por_exercicio_tem_de_ser_as_publicadas(monkeypatch: pytest.MonkeyPatch) -> None:
    m = _m()
    certo = {str(a): {"empresa_anos": 60, "positivas": int(g.positiva.sum()), "r2a": int(g.r2a.notna().sum())}
             for a, g in m.groupby("exercicio")}  # fmt: skip
    monkeypatch.setattr(contas, "publicado", lambda exercicios: certo)
    assert e.confere_universo(m) == [] == e.confere_universo(m.drop(columns="positiva"))
    certo["2020"]["positivas"] += 1
    assert e.confere_universo(m) != [] and e.confere_universo(m.drop(columns="positiva")) == []
    certo["2021"]["r2a"] += 1
    assert e.confere_universo(m.drop(columns="positiva")) != []


def test_as_contagens_publicadas_de_2018_a_2024() -> None:
    p = contas.publicado(e5.MEDIDA)
    assert list(p) == [str(a) for a in range(2018, 2025)]
    assert sum(x["empresa_anos"] for x in p.values()) == 16894 and sum(x["positivas"] for x in p.values()) == 309
    assert (e.TRIMESTRES[0], e.TRIMESTRES[-1]) == ("2018q1", "2025q4")


# ---- a execução inteira, com dados inventados ----


def _tabela_e_numeros(companhias: int = 40) -> tuple[pd.DataFrame, pd.DataFrame]:
    t = _base(n_por_ano=companhias).sort_values(["cd_cvm", "exercicio"]).reset_index(drop=True)
    t = t.assign(versao=[f"{c}-{a}" for c, a in zip(t.cd_cvm, t.exercicio, strict=True)], taxa_media=0.05,
                 periodo=t.exercicio * 10_000 + 1231.0, data_anterior=(t.exercicio - 1) * 10_000 + 1231.0)  # fmt: skip
    rng, linhas = np.random.default_rng(9), []
    for v, a in zip(t.versao, t.exercicio, strict=True):
        if a >= 2018:
            x = {k: float(rng.uniform(50, 200)) for k in ("AccountsPayableCurrent", "InventoryNet", "NetIncomeLoss")}
            linhas += _contas(v, f"{a - 1}1231") + _contas(v, f"{a}1231", CostOfRevenue=110.0, Revenues=120.0, **x)
    return t, pd.DataFrame(linhas)


@pytest.fixture()
def sem_dados_de_verdade(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> dict[str, Any]:
    """Troca a leitura e a gravação: nada é lido da SEC, e tudo o que sai vai para a pasta temporária."""
    t, num = _tabela_e_numeros()
    pedidos: dict[str, Any] = {"pasta": tmp_path}

    def le_tabela(colunas: list[str], usa_desfecho: bool, caminho: Path) -> pd.DataFrame:
        pedidos.update(colunas=list(colunas), usa_desfecho=usa_desfecho)
        return t[list(dict.fromkeys(["exercicio", *colunas]))].copy()

    def le_tags(tags: Any, entregas: set[str], escolhidos: Any) -> pd.DataFrame:
        pedidos.update(entregas=set(entregas), escolhidos=tuple(escolhidos))
        return num[num.adsh.isin(entregas)]

    def grava(resultado: dict[str, Any], destino: Path) -> Path:
        assert saida.problemas(resultado) == []
        pedidos["resultado"] = json.loads(json.dumps(resultado))
        return destino

    por = {str(a): {"empresa_anos": 40, "positivas": int(g.positiva.sum()), "r2a": 40}
           for a, g in t[t.exercicio >= 2018].groupby("exercicio")}  # fmt: skip
    monkeypatch.setattr(reserva, "le_tabela", le_tabela)
    monkeypatch.setattr(reserva, "le_tags", le_tags)
    monkeypatch.setattr(procedencia, "arquivo", lambda nome: procedencia.Origem(nome, Path("t.gz"), "a" * 64, "local"))
    monkeypatch.setattr(contas, "publicado", lambda exercicios: por)
    monkeypatch.setattr(e5, "confere_registrado", lambda s: [])
    monkeypatch.setattr(saida, "grava", grava)
    monkeypatch.setattr(saida, "grava_intermediario", lambda x, nome: pedidos.update(tabela=x))
    monkeypatch.setattr(e, "gera_documentos", lambda relatorio_curto: pedidos.update(curto=relatorio_curto))
    ficha = {"id": e.ID, "versao": 1, "rotulo": dict(registro.ROTULO), "semente": 1, "reamostragens": POUCAS}
    pedidos["ficha"] = tmp_path / "ficha.json"
    pedidos["ficha"].write_text(json.dumps(ficha), encoding="utf-8")
    return pedidos


def test_a_execucao_inteira(sem_dados_de_verdade: dict[str, Any], monkeypatch: pytest.MonkeyPatch,
                            capsys: pytest.CaptureFixture[str]) -> None:  # fmt: skip
    p = sem_dados_de_verdade
    # primeiro, sem a medida publicada igual: nada é medido nem gravado
    assert e.rodar(p["ficha"]) == 1
    assert "nada é medido" in capsys.readouterr().out and "resultado" not in p and "tabela" not in p
    # depois, com a "publicada" sendo a destes dados: a conferência passa, e só então o índice é medido
    refeitas: list[list[dict[str, Any]]] = []
    de_verdade = e.topo_do_periodo

    def anota(m: pd.DataFrame, o: Any, r: int, semente: int) -> list[dict[str, Any]]:
        x = de_verdade(m, o, r, semente)
        refeitas.append(x)
        return x

    with monkeypatch.context() as mp:
        mp.setattr(e, "topo_do_periodo", anota)
        assert e.rodar(p["ficha"]) == 1 and len(refeitas) == 1
    monkeypatch.setattr(e, "ja_publicadas", lambda res: refeitas[0])
    assert e.rodar(p["ficha"]) == 0
    res, tabela = p["resultado"], p["tabela"]
    assert res["universo"]["exercicios"] == [2018, 2024] and res["universo"]["empresa_anos"] == 280 == len(tabela)
    assert p["usa_desfecho"] and p["escolhidos"] == e.TRIMESTRES and len(p["entregas"]) == 280
    assert res["indice"] == {"sha256": e.INDICE_SHA256, "versao": "simples", "constantes_de": "eua"}
    assert res["execucao"]["reamostragens"] == POUCAS and p["curto"] is False
    assert "positiva" not in tabela and {"linha", "cik", "indice", "na_lista"} <= set(tabela)
    assert tabela.na_lista.sum() == res["lista"]["empresa_anos"] == 28
    saiu = capsys.readouterr().out
    assert "conferidos" in saiu and "acrescenta" not in saiu  # o log não dá a leitura


def test_o_registrado_que_nao_bate_para_tudo(sem_dados_de_verdade: dict[str, Any], monkeypatch: pytest.MonkeyPatch,
                                             capsys: pytest.CaptureFixture[str]) -> None:  # fmt: skip
    monkeypatch.setattr(e5, "confere_registrado", lambda s: ["DR do v1 diferente da registrada"])
    assert e.rodar(sem_dados_de_verdade["ficha"]) == 1
    assert "nada é medido" in capsys.readouterr().out and "escolhidos" not in sem_dados_de_verdade


# ---- a simulação de antes da ficha ----


def test_a_simulacao_faz_a_conta_do_experimento() -> None:
    m = _m()
    y, ex, o = m.positiva.to_numpy(bool), m.exercicio.to_numpy(np.int64), e.ordens(m)
    dec, cias = e5.decis(m, "alavancagem"), m.cd_cvm.to_numpy(str)
    dif, dr = sim.pesos_das_reamostragens(cias, ex, o, dec, POUCAS, 1)
    estat = {n: e.precisao_da_lista(o[n], ex, y) for n in ("indice", "alavancagem")}
    estat["dr"] = e5.dr_nos_decis(dec, e.lista(o["indice"], ex), y)[0]
    b = secundaria.bootstrap_por_companhia(cias, estat, POUCAS, 1)
    assert dif @ y == pytest.approx(b["indice"] - b["alavancagem"], abs=1e-6)
    assert dr @ y == pytest.approx(b["dr"], abs=1e-6)


def test_a_dr_da_simulacao_deixa_de_fora_o_decil_sem_comparacao() -> None:
    dec = np.array([0, 0, 1, 1, 1, -1])
    na_lista = np.array([True, True, True, False, False, True])
    y = np.array([True, False, True, True, False, True])
    vezes = np.array([1, 1, 2, 1, 1, 3])
    pesos = sim._pesos_da_dr(dec, na_lista, vezes)
    assert pesos.tolist() == [0, 0, 1, -0.5, -0.5, 0]
    idx = np.repeat(np.arange(6), vezes)
    assert pesos @ y == pytest.approx(e5.dr_nos_decis(dec, na_lista, y)[0](idx)) == 0.5


def test_as_chances_seguem_as_taxas_publicadas() -> None:
    t = sim.taxas()
    assert [round(100 * x, 2) for x in t["exercicio"].values()] == [1.41, 1.21, 1.71, 2.21, 2.46, 2.59, 1.14]
    assert t["decil"].sum() == pytest.approx(10) and t["decil"][-1] == pytest.approx(1.8117, abs=1e-4)
    assert t["repeticao"] == pytest.approx(1.8117, abs=1e-4)
    m = _m(companhias=300)
    ex, dec, na_lista = m.exercicio.to_numpy(np.int64), e5.decis(m, "alavancagem"), np.arange(len(m)) % 5 == 0
    p = sim.chances(ex, dec, na_lista, t, 3.0)
    for a in range(2018, 2025):
        assert p[ex == a].mean() == pytest.approx(t["exercicio"][str(a)])
        i = (ex == a) & (dec == 4)
        assert p[i & na_lista].max() == pytest.approx(3 * p[i & ~na_lista].max())
    with pytest.raises(ValueError, match="100%"):
        sim.chances(ex, dec, na_lista, {**t, "exercicio": {str(a): 0.6 for a in range(2018, 2025)}}, 4.0)


def test_mais_ligacao_mais_chance_de_acrescentar() -> None:
    m, t = _m(companhias=150), {"exercicio": {str(a): 0.1 for a in range(2018, 2025)}, "decil": np.ones(10)}
    linhas = sim.simula(m, t, (1.0, 1.8), (1.0, 6.0), simulacoes=60, reamostragens=60, semente=1)
    assert [(x["repeticao"], x["efeito"]) for x in linhas] == [(1.0, 1.0), (1.0, 6.0), (1.8, 1.0), (1.8, 6.0)]
    for sem, com in (linhas[:2], linhas[2:]):
        assert sem["acrescenta"] < 0.2 < 0.8 < com["acrescenta"] and com["acertos_do_indice"] > sem["acertos_do_indice"]
        for x in (sem, com):
            assert x["acrescenta"] + x["nao_acrescenta"] == pytest.approx(1)
            assert x["acrescenta"] <= min(x["precisao_acima_de_zero"], x["dr_acima_de_zero"])
    assert linhas == sim.simula(m, t, (1.0, 1.8), (1.0, 6.0), simulacoes=60, reamostragens=60, semente=1)


def test_a_simulacao_nao_le_o_desfecho(sem_dados_de_verdade: dict[str, Any], monkeypatch: pytest.MonkeyPatch) -> None:
    m = sim.caracteristicas()
    p = sem_dados_de_verdade
    assert not p["usa_desfecho"] and "positiva" not in p["colunas"] and "positiva" not in m
    assert len(m) == 280 and m.indice.notna().all()
    monkeypatch.setattr(contas, "publicado", lambda exercicios: {})
    with pytest.raises(SystemExit, match="nada é simulado"):
        sim.caracteristicas()


def test_a_simulacao_e_feita_uma_vez(sem_dados_de_verdade: dict[str, Any], monkeypatch: pytest.MonkeyPatch,
                                     tmp_path: Path) -> None:  # fmt: skip
    """Só agregados, com a cobertura e sem nenhuma contagem do desfecho; e nunca por cima de uma que já existe."""
    destino = tmp_path / "simulacao.json"
    for nome, valor in {"DESTINO": destino, "SIMULACOES": 4, "REAMOSTRAGENS": 6, "RAIZ": tmp_path}.items():
        monkeypatch.setattr(sim, nome, valor)
    simula = sim.simula
    monkeypatch.setattr(sim, "simula", lambda m, t, rep: simula(m, t, rep, (1.0, 3.0), 4, 6))
    assert sim.main() == 0
    feito = sem_dados_de_verdade["resultado"]
    assert (feito["empresa_anos"], feito["companhias"], feito["na_lista"]) == (280, 40, 28)
    assert feito["cobertura"]["com_nota"] == 280 and [x["efeito"] for x in feito["linhas"]] == [1.0, 3.0] * 2
    assert not {"positivas", "eventos", "acertos"} & set(feito)
    destino.write_text("{}", encoding="utf-8")
    with pytest.raises(SystemExit, match="já existe"):
        sim.main()
