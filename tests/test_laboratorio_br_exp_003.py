"""O BR-EXP-003, versão 2 (ficha docs/laboratorio/brasil/BR-EXP-003-v2.json, aprovada por Roberto em 25/12/2026): as
três candidatas à mão, os 10% por exercício, o histórico que só usa o que já era visível, a escolha, a medida única só
da escolhida, as três leituras, a máscara, o experimento inteiro com efeitos plantados e a simulação de antes de rodar,
que não lê nenhuma republicação. Só dados sintéticos: nada da base real é lido."""

from __future__ import annotations

import copy
import itertools
import math
import re
from fractions import Fraction
from typing import Any

import numpy as np
import pandas as pd
import pytest

from chiocca.confirmacao_eua import calculo
from chiocca.laboratorio import brasil, saida
from chiocca.laboratorio.brasil import br_exp_003 as x
from chiocca.laboratorio.eua import poder_alerta as pa
from chiocca.v2 import republicacoes
from tests.test_laboratorio_br_exp_003_ficha import AGORA, ANTES, _soma
from tests.test_v2_docs import numeros

# ---- as candidatas ----


def _contas(v: dict[str, float], ativo: float) -> dict[str, float | None]:
    """Uma empresa do teste da ficha, com os nomes do mapa congelado e a dívida nas duas linhas."""
    return {
        "despesas_financeiras": v["despesa"],
        "emprestimos_cp": 0.25 * v["divida"], "emprestimos_lp": 0.75 * v["divida"],
        "fornecedores": v["fornecedores"], "custo_vendas": v["custo"], "contas_a_receber": v["receber"],
        "receita_liquida": v["receita"], "lucro_liquido": v["lucro"], "caixa_operacional": v["caixa"],
        "ativo_total": ativo,
    }  # fmt: skip


T, T1, CDI = _contas(AGORA, 1100.0), _contas(ANTES, 900.0), 0.10


def test_a_d1_e_a_soma_das_quatro_partes_da_ficha() -> None:
    """Contra a conta independente do teste da ficha: J, F, R e L em reais, e a D1 sobre o ativo médio."""
    esperado = _soma(AGORA, ANTES, CDI)
    partes = x.partes_da_d1(T, T1, CDI)
    assert partes is not None and min(partes.values()) > 0
    assert partes == {p: pytest.approx(esperado[p]) for p in x.PARTES}
    linha = x.linha_das_contas(x.e1.EmpresaAno(T, T1, CDI))
    assert linha[x.D1] == pytest.approx(esperado["soma"] / 1000.0)
    assert linha[x.R2A] == pytest.approx(esperado["F"] / 1000.0)  # o R2a é o F sobre o ativo médio, aqui positivo


def test_o_valor_negativo_conta_como_zero_so_na_d1() -> None:
    menos = {**T, "fornecedores": 90.0, "despesas_financeiras": -1.0, "contas_a_receber": 100.0,
             "lucro_liquido": -500.0}  # fmt: skip
    assert x.partes_da_d1(menos, T1, CDI) == dict.fromkeys(x.PARTES, 0.0)
    linha = x.linha_das_contas(x.e1.EmpresaAno(menos, T1, CDI))
    assert linha[x.D1] == 0.0 and linha[x.R2A] == pytest.approx((-10.0 - 100.0 * 0.1) / 1000.0)


@pytest.mark.parametrize(
    ("falta", "zeradas", "sem_valor"),
    [
        ({"T": ["lucro_liquido"]}, (), True),
        ({"T": ["caixa_operacional"]}, (), True),
        ({"T": ["ativo_total"]}, (), True),
        ({"T1": ["ativo_total"]}, (), True),
        ({"T": ["despesas_financeiras"]}, ("J",), False),
        ({"T1": ["emprestimos_lp"]}, ("J",), False),
        ({"CDI": []}, ("J",), False),
        ({"T1": ["fornecedores"]}, ("F",), False),
        ({"T": ["custo_vendas"]}, ("F",), False),
        ({"T": ["contas_a_receber"]}, ("R",), False),
        ({"T1": ["receita_liquida"]}, ("R",), False),
    ],
)
def test_conta_que_falta(falta: dict[str, list[str]], zeradas: tuple[str, ...], sem_valor: bool) -> None:
    """Sem o lucro, o caixa ou o ativo, sem valor; em J, F e R, a parte sem alguma conta vale zero, e o L usa o F e o R
    assim."""
    t = {k: None if k in falta.get("T", []) else v for k, v in T.items()}
    t1 = {k: None if k in falta.get("T1", []) else v for k, v in T1.items()}
    cdi = None if "CDI" in falta else CDI
    linha = x.linha_das_contas(x.e1.EmpresaAno(t, t1, cdi))
    assert math.isnan(linha[x.D1]) == sem_valor
    if sem_valor:
        return
    inteira = _soma(AGORA, ANTES, CDI)
    f, r = (0.0 if p in zeradas else inteira[p] for p in ("F", "R"))
    assert [linha[p] for p in ("J", "F", "R")] == pytest.approx([0.0 if "J" in zeradas else inteira["J"], f, r])
    assert linha["L"] == pytest.approx(AGORA["lucro"] - AGORA["caixa"] + f - r)
    assert linha[x.D1] == pytest.approx(sum(linha[p] for p in x.PARTES) / 1000.0)


@pytest.mark.parametrize(("conta", "parte"), [("custo_vendas", "F"), ("receita_liquida", "R")])
def test_o_ano_anterior_igual_a_zero_nao_tem_crescimento(conta: str, parte: str) -> None:
    linha = x.linha_das_contas(x.e1.EmpresaAno(T, {**T1, conta: 0.0}, CDI))
    assert linha[parte] == 0.0 and not math.isnan(linha[x.D1])
    assert math.isnan(linha[x.R2A]) == (conta == "custo_vendas")


# ---- o orçamento e o histórico ----


def test_o_orcamento_e_o_teto_de_dez_por_cento() -> None:
    assert [x.orcamento(n) for n in (1, 9, 10, 11, 20, 455, 460, 461)] == [1, 1, 1, 2, 2, 46, 46, 47]


def test_em_alerta_o_maior_valor_depois_a_alavancagem_depois_o_codigo() -> None:
    ex = np.repeat([2010, 2011], [21, 10])
    valor = np.r_[[5.0, 5.0, 5.0, 9.0], np.full(16, 1.0), [np.nan], np.arange(10.0)]
    alav = np.r_[[0.5, 0.7, 0.7, 0.1], np.full(17, 0.9), np.full(10, 0.5)]
    codigo = np.r_[[1, 9, 4, 7], np.arange(100, 117), np.arange(10)]
    alerta = x.no_orcamento(ex, valor, alav, codigo)
    # 21 avaliadas: 3 em alerta. A de 9; das três com 5, a de maior alavancagem e, no empate, a de menor código
    assert np.flatnonzero(alerta).tolist() == [1, 2, 3, 30]
    so_duas = x.no_orcamento(ex, np.where(valor == 9.0, np.nan, np.where(valor == 1.0, np.nan, valor)), alav, codigo)
    assert np.flatnonzero(so_duas).tolist() == [0, 1, 2, 29]  # sem valor, nunca; em 2011, a de 9 e a de 1 saíram
    sem_alavancagem = x.no_orcamento(ex, valor, np.where(codigo == 4, np.nan, alav), codigo)
    assert np.flatnonzero(sem_alavancagem).tolist() == [0, 1, 3, 30]


def test_o_historico_so_usa_o_que_ja_era_visivel() -> None:
    """A republicação de t aparece na DFP de t+1: ela não conta em t, nem na outra data do mesmo exercício; conta daí em
    diante, com ou sem o exercício do meio."""
    ex = np.array([2010, 2011, 2011, 2012, 2014, 2010, 2011])
    codigo = np.array([1, 1, 1, 1, 1, 2, 2])
    rep = np.array([False, True, False, False, True, False, True])
    assert x.historico(ex, codigo, rep).tolist() == [False, False, False, True, True, False, False]


def test_a_lista_do_historico_poe_primeiro_quem_ja_republicou() -> None:
    n = 30
    u = pd.DataFrame({"exercicio": 2012, "codigo": range(n), "alavancagem": np.arange(n) / n, "ja_republicou": False,
                      x.C1: 0.0, x.R2A: 0.0, x.D1: 0.0})  # fmt: skip
    assert np.flatnonzero(x.listas(u)[x.HISTORICO]).tolist() == [27, 28, 29]  # sem histórico, só a alavancagem
    u.loc[[3, 8], "ja_republicou"] = True
    assert np.flatnonzero(x.listas(u)[x.HISTORICO]).tolist() == [3, 8, 29]
    u.loc[[3, 8, 12, 20], "ja_republicou"] = True
    assert np.flatnonzero(x.listas(u)[x.HISTORICO]).tolist() == [8, 12, 20]  # as mais endividadas entre as quatro
    assert np.flatnonzero(x.listas(u)[x.BOBA]).tolist() == [27, 28, 29]


# ---- a escolha e a leitura ----


def test_a_escolha_e_a_maior_precisao_e_no_empate_a_de_menos_sinais() -> None:
    meio, terco = Fraction(1, 2), Fraction(1, 3)
    assert x.escolhe({x.R2A: terco, x.C1: meio, x.D1: terco}) == x.C1
    assert x.escolhe({x.R2A: Fraction(2, 6), x.C1: terco, x.D1: terco}) == x.R2A
    assert x.escolhe({x.R2A: Fraction(0), x.C1: meio, x.D1: Fraction(4, 8)}) == x.C1
    assert x.escolhe({x.R2A: None, x.C1: None, x.D1: Fraction(0)}) == x.D1
    alerta, y = np.array([1, 1, 1, 0], dtype=bool), np.array([1, 0, 0, 1], dtype=bool)
    assert x.precisao(alerta, y) == Fraction(1, 3) and x.precisao(~np.ones(4, dtype=bool), y) is None


def test_as_leituras_da_ficha() -> None:
    """Vence só com as três; acrescenta só com a (1), a (2) e a (1) entre as que nunca republicaram, sem a (3); nenhuma
    condição ficou mais fácil."""
    for um, dois, tres, novas in itertools.product((False, True), repeat=4):
        esperada = x.VENCE if um and dois and tres else x.ACRESCENTA if um and dois and novas else x.NENHUMA
        assert x.leitura(um, dois, tres, novas) == esperada
    assert x.leitura(True, True, False, True) == x.ACRESCENTA
    assert x.leitura(True, False, True, True) == x.leitura(False, True, False, True) == x.NENHUMA


# ---- o experimento inteiro, com efeitos plantados ----


def _dados(quem: str, semente: int = 5) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """240 companhias de 2010 a 2022, com um sinal sorteado a cada exercício. A queda depende do sinal da D1 ("d1"), do
    histórico e, menos, do sinal ("historico") ou de nada ("nada")."""
    rng = np.random.default_rng(semente)
    limpa, s, rep = [], [], []
    for c in range(240):
        ja = False
        for ano in range(2010, 2023):
            chave = {"exercicio": ano, "cd_cvm": str(1000 + c), "dt_refer": f"{ano}-12-31"}
            d1, alav = rng.uniform(), rng.uniform()
            limpa.append({**chave, "TATA": rng.normal(), "DSRI": rng.normal(), "dpo": rng.normal(),
                          x.R2A: rng.normal(), x.D1: d1, "J": d1, "F": 0.0, "R": 0.0, "L": 0.0})  # fmt: skip
            s.append({**chave, "alavancagem": alav})
            forte = d1 > 0.9
            chance = {"d1": 0.02 + 0.6 * forte, "historico": 0.01 + 0.2 * forte + 0.55 * ja, "nada": 0.06}[quem]
            sorteio = rng.uniform()
            grupo = x.QUEDA if sorteio < chance else x.SO_AUMENTO if sorteio > 0.97 else None
            ok = c > 0 or ano < 2021
            rep.append({**chave, "situacao": "ok" if ok else "sem_documento", "republicada": ok and grupo is not None,
                        "larga": ok and grupo is not None, "grupo": grupo if ok else None, "cai": grupo == x.QUEDA,
                        "escala_com_folga": False})  # fmt: skip
            ja = ja or (ok and grupo is not None)
    return pd.DataFrame(limpa), pd.DataFrame(s), pd.DataFrame(rep)


def _contagem(rep: pd.DataFrame) -> dict[str, Any]:
    ok = rep[rep.situacao == "ok"]
    sim = ok[ok.republicada.astype(bool)]
    grupos = {g: int((sim.grupo == g).sum()) for g in (x.e2.ESCALA, x.QUEDA, x.SO_AUMENTO)}
    por = {str(a): {"comparadas": len(g), "republicacoes": int(g.republicada.astype(bool).sum())}
           for a, g in ok.groupby("exercicio")}  # fmt: skip
    return {
        "avaliadas_pelo_v1": len(rep), "companhias": int(ok.cd_cvm.nunique()), "por_exercicio": por,
        "de_2010_a_2022": {"grupos": grupos},
        "outras_leituras_do_erro_de_escala": {"patrimonio_e_lucro_com_folga_de_0,5%": grupos},
    }  # fmt: skip


def _roda(quem: str, r: int = 300) -> tuple[list[str], dict[str, Any], pd.DataFrame]:
    limpa, s, rep = _dados(quem)
    return x.experimento(limpa, s, rep, _contagem(rep), r, 20261225)


@pytest.fixture(scope="module")
def rodados() -> dict[str, tuple[list[str], dict[str, Any], pd.DataFrame]]:
    return {q: _roda(q) for q in ("d1", "historico", "nada")}


def test_com_o_efeito_na_d1_ela_e_escolhida_e_vence(rodados: Any) -> None:
    problemas, res, _ = rodados["d1"]
    assert problemas == [] and res["escolha"]["escolhida"] == x.D1
    assert res["leitura"] == x.VENCE and all(res["condicoes"].values())
    por = {(c["regra"], c["desfecho"]): c for c in res["medida"]["medidas"]["celulas"]}
    dela = por[x.D1, x.QUEDA]
    assert dela["precisao"] == pytest.approx(dela["eventos_em_alerta"] / dela["em_alerta"])
    assert dela["alarmes_por_acerto"] == pytest.approx(1 / dela["precisao"] - 1)
    assert dela["parte_dos_eventos"] == pytest.approx(dela["eventos_em_alerta"] / dela["eventos"])
    d = res["medida"]["contra"][x.BOBA]
    assert d["diferenca"] == pytest.approx(dela["precisao"] - por[x.BOBA, x.QUEDA]["precisao"])


def test_com_o_historico_mais_forte_ela_so_acrescenta(rodados: Any) -> None:
    problemas, res, _ = rodados["historico"]
    assert problemas == [] and res["escolha"]["escolhida"] == x.D1 and res["leitura"] == x.ACRESCENTA
    c = res["condicoes"]
    assert c["1_dentro_dos_decis"] and c["2_acima_da_regra_boba"] and not c["3_acima_do_historico"]
    assert c["a_1_so_entre_as_que_nunca_republicaram"]


def test_sem_efeito_nenhuma_leitura(rodados: Any) -> None:
    problemas, res, _ = rodados["nada"]
    assert problemas == [] and res["leitura"] == x.NENHUMA


def test_so_a_escolhida_e_medida_em_2018_a_2022(rodados: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    """A medida única recebe três listas, a da escolhida e as das duas regras, e recusa outra candidata; e a tabela
    guardada não traz nenhum desfecho."""
    _, res, guardada = rodados["d1"]
    assert {c["regra"] for c in res["medida"]["medidas"]["celulas"]} == {x.D1, *x.A_VENCER}
    assert {c["regra"] for c in res["escolha"]["medidas"]["celulas"]} == {*x.CANDIDATAS, *x.A_VENCER}
    recebidas: list[set[str]] = []
    de_verdade = x.mede

    def anota(u: pd.DataFrame, alertas: dict[str, np.ndarray], *a: Any) -> Any:
        recebidas.append(set(alertas))
        return de_verdade(u, alertas, *a)

    monkeypatch.setattr(x, "mede", anota)
    _roda("d1", 50)
    assert recebidas == [{x.D1, *x.A_VENCER}]
    with pytest.raises(ValueError, match="só recebe a escolhida"):
        de_verdade(pd.DataFrame(), {r: np.zeros(0, dtype=bool) for r in (*x.CANDIDATAS, *x.A_VENCER)}, x.D1, 10, 1)
    assert not {"grupo", "republicada", "situacao", "cai"} & set(guardada.columns)
    assert {f"alerta_{r}" for r in (*x.CANDIDATAS, *x.A_VENCER)} < set(guardada.columns)


def _u(quem: str) -> pd.DataFrame:
    limpa, s, rep = _dados(quem)
    return x.com_as_republicacoes(x.tabela(limpa, s), rep)


def test_a_condicao_1_e_a_conta_da_confirmacao_dos_eua(rodados: Any) -> None:
    """A DR, o erro e z são os de `confirmacao_eua.calculo.dr_nos_decis`, sem fator, na mesma amostra e com a mesma
    semente; e, nas que nunca republicaram, a mesma função, só com as empresa-anos delas."""
    u = _u("d1")
    linhas, alerta = x.linhas_de(u, x.MEDIDA), x.listas(u)[x.D1]
    for so_novas in (False, True):
        i = linhas[~u.ja_republicou.to_numpy(bool)[linhas]] if so_novas else linhas
        s = u.iloc[i].reset_index(drop=True)
        s = s.assign(positiva=(s.grupo == x.QUEDA).to_numpy(bool))
        eua = calculo.dr_nos_decis(s, {"a": alerta[i]}, "alavancagem", 300, 20261225)["a"]
        res = rodados["d1"][1]["medida"]
        minha = res["so_as_que_nunca_republicaram"] if so_novas else res["dentro_dos_decis"]
        for k in ("dr", "erro", "z"):
            assert minha[k] == pytest.approx(eua[k], rel=1e-12), (so_novas, k)
        assert minha["passa"] == (eua["z"] >= 1.645)


def test_as_condicoes_2_e_3_sao_pareadas_no_mesmo_sorteio() -> None:
    """O percentil 5 da diferença de precisão, refeito com um laço que sorteia as companhias como a DR."""
    u = _u("historico")
    todas = x.listas(u)
    a = x.amostra(u, {r: todas[r] for r in (x.D1, *x.A_VENCER)}, x.linhas_de(u, x.MEDIDA))
    r, rng = 120, np.random.default_rng(77)
    y = a.desfechos[x.QUEDA]
    difs: dict[str, list[float]] = {k: [] for k in x.A_VENCER}
    for _ in range(r):
        i = pa.indices(a.inicio, a.tamanho, rng.integers(len(a.inicio), size=len(a.inicio)))
        p = {k: float(y[i][v[i]].mean()) for k, v in a.regras.items()}
        for k in x.A_VENCER:
            difs[k].append(p[x.D1] - p[k])
    feito = x.contra(a, x.D1, x.QUEDA, r, 77)
    for k in x.A_VENCER:
        assert feito[k]["limite_inferior"] == pytest.approx(np.percentile(difs[k], 5), abs=1e-12)
        assert feito[k]["passa"] == (np.percentile(difs[k], 5) > 0)


def test_o_alerta_e_dado_entre_todas_as_avaliadas_e_medido_nas_que_tem_a_dfp_seguinte(rodados: Any) -> None:
    _, res, guardada = rodados["nada"]
    por = {p["exercicio"]: p for p in res["universo"]["por_exercicio"]}
    assert por[2021] == {"exercicio": 2021, "avaliadas": 240, "orcamento": 24, "com_a_medida": 239, "ja_republicaram":
                         por[2021]["ja_republicaram"]}  # fmt: skip
    for r in (*x.CANDIDATAS, *x.A_VENCER):
        assert guardada.groupby("exercicio")[f"alerta_{r}"].sum().tolist() == [24] * 13
    assert por[2010]["ja_republicaram"] == 0
    assert res["universo"]["com_a_medida"] == 240 * 13 - 2


def test_se_a_contagem_das_republicacoes_nao_bate_nada_e_medido() -> None:
    limpa, s, rep = _dados("nada")
    errada = _contagem(rep) | {"companhias": 1}
    problemas, res, guardada = x.experimento(limpa, s, rep, errada, 50, 1)
    assert problemas and res == {} and guardada.empty


# ---- a máscara ----


def _amostra(n: int, alerta: list[int], quedas: list[int]) -> x.e2.Amostra:
    marca = lambda i: np.isin(np.arange(n), i)  # noqa: E731
    y = {x.QUEDA: marca(quedas), x.SO_AUMENTO: marca([]), x.JUNTOS: marca(quedas)}
    return x.e2.Amostra(np.full(n, 2018), np.arange(n) / n, {x.D1: marca(alerta)}, y, np.arange(n), np.ones(n, int))


def test_uma_contagem_de_1_a_4_nao_sai_nem_o_que_a_revelaria() -> None:
    a = _amostra(100, list(range(10)), [0, 1, 2, *range(50, 60)])
    c = x.celula(a, x.D1, x.QUEDA)
    assert c["eventos_em_alerta"] == x.e1.conta(3) == x.e1.MENOS_DE_5 and c["eventos"] == 13
    assert c["precisao"] is None and c["alarmes_por_acerto"] is None and c["parte_dos_eventos"] is None
    m = x.sem_o_que_revela({"dr": 0.1, "erro": 0.05, "z": 2.0, "decis_fora": 0, "passa": True}, c)
    assert m == {"dr": None, "erro": None, "z": None, "decis_fora": 0, "passa": True}
    aberta = x.celula(_amostra(100, list(range(10)), list(range(20))), x.D1, x.QUEDA)
    assert aberta["precisao"] == 1.0 and aberta["alarmes_por_acerto"] == 0.0
    escondido = x.celula(a, x.D1, x.QUEDA, total_visivel=False)
    assert escondido["eventos"] is None and escondido["taxa_de_base"] is None


@pytest.mark.parametrize(
    ("de_2017", "escala_na_medida", "quedas_na_escolha", "quedas_na_medida", "aumentos"),
    [
        ((9, 6, 5), 8, True, True, True),
        ((3, 6, 5), 8, False, True, False),  # três quedas em 2017: o total da escolha não sai, o da medida sim
        ((9, 2, 5), 8, True, True, False),  # dois aumentos em 2017: 2 + 5 continuam escondidos juntos
        ((9, 2, 1), 8, False, True, False),  # o resto de 2017 soma 3: as quedas da escolha o revelariam
        ((9, 6, 5), 3, True, True, False),  # três erros de escala na medida
        ((9, 6, 0), 0, True, True, True),
    ],
)
def test_o_que_sairia_por_diferenca_com_o_ja_publicado_nao_sai(
    de_2017: tuple[int, int, int],
    escala_na_medida: int,
    quedas_na_escolha: bool,
    quedas_na_medida: bool,
    aumentos: bool,
) -> None:
    linhas = [(a, g) for a, ns in ((2012, (30, 20, 10)), (2017, de_2017), (2020, (40, 20, escala_na_medida)))
              for g, n in zip((x.QUEDA, x.SO_AUMENTO, x.e2.ESCALA), ns, strict=True) for _ in range(n)]  # fmt: skip
    u = pd.DataFrame(linhas, columns=["exercicio", "grupo"]).assign(situacao="ok")
    dos_aumentos = {x.SO_AUMENTO: aumentos, x.JUNTOS: aumentos}
    assert x.totais_visiveis(u) == {
        x.ESCOLHA: {x.QUEDA: quedas_na_escolha, **dos_aumentos},
        x.MEDIDA: {x.QUEDA: quedas_na_medida, **dos_aumentos},
    }


def test_as_que_nunca_republicaram_nao_revelam_as_outras_por_diferenca() -> None:
    todas = _amostra(100, list(range(20)), [*range(8), *range(50, 62)])
    medida = {"dr": 0.1, "erro": 0.05, "z": 2.0, "decis_fora": 0, "passa": True}
    sem = lambda fora: _parte(todas, np.setdiff1d(np.arange(100), fora))  # noqa: E731
    aberta = x._so_as_novas(sem([*range(10, 20), *range(80, 90)]), x.D1, medida, todas)
    assert aberta["precisao"] == pytest.approx(0.8) and aberta["z"] == 2.0  # saíram 10 e 10, sem nenhuma queda
    fechada = x._so_as_novas(sem([0, 1, *range(10, 18), *range(80, 90)]), x.D1, medida, todas)  # 2 quedas a menos
    assert fechada["precisao"] is None and fechada["eventos_em_alerta"] is None and fechada["z"] is None
    assert fechada["passa"] is True


def _parte(a: x.e2.Amostra, i: np.ndarray) -> x.e2.Amostra:
    n = len(i)
    return x.e2.Amostra(a.ex[i], a.alav[i], {k: v[i] for k, v in a.regras.items()},
                        {k: v[i] for k, v in a.desfechos.items()}, np.arange(n), np.ones(n, int))  # fmt: skip


def test_o_resultado_pode_ser_publicado(rodados: Any) -> None:
    for problemas, res, _ in rodados.values():
        assert problemas == [] and saida.problemas(res) == []


# ---- a simulação ----


def _estrutura(companhias: int = 200) -> pd.DataFrame:
    rng = np.random.default_rng(3)
    n = companhias * 13
    t = pd.DataFrame({
        "exercicio": np.tile(np.arange(2010, 2023), companhias), "codigo": np.repeat(np.arange(companhias), 13),
        "cd_cvm": np.repeat(np.arange(companhias), 13).astype(str), "dt_refer": "x", "alavancagem": rng.uniform(size=n),
        x.C1: rng.uniform(size=n), x.R2A: rng.uniform(size=n), x.D1: rng.uniform(size=n)})  # fmt: skip
    t["dt_refer"] = t.exercicio.astype(str) + "-12-31"
    return x.estrutura(t, t[x.CHAVE].iloc[:-3])


CONTAGEM = {
    "de_2010_a_2022": {"grupos": {x.QUEDA: 260}, "republicacoes": 390},
    "de_2013_a_2022": {"grupos": {x.QUEDA: 200}, "republicacoes": 300, "exercicios": [2013, 2022]},
    "por_exercicio": {str(a): {"comparadas": 200, "republicacoes": 30} for a in range(2010, 2023)},
    "persistencia": {"taxa_se_republicada_antes": 0.12, "taxa_se_nao_republicada_antes": 0.04},
}


def test_as_taxas_da_simulacao_sao_as_publicadas() -> None:
    taxas, razao = x.taxas_da_simulacao(CONTAGEM)
    assert razao == pytest.approx(3.0) and set(taxas) == set(range(2010, 2023))
    assert taxas[2011] == {x.QUEDA: pytest.approx(0.15 * 60 / 90), "outras": pytest.approx(0.15 * 30 / 90)}
    assert taxas[2020] == {x.QUEDA: pytest.approx(0.10), "outras": pytest.approx(0.05)}


def test_a_simulacao_nao_recebe_nenhuma_republicacao() -> None:
    e = _estrutura()
    assert list(e.columns) == list(x.COLUNAS_DA_ESTRUTURA) and int((~e.comparavel).sum()) == 3
    t = pd.DataFrame(columns=[*x.CHAVE, "alavancagem", *x.CANDIDATAS, "grupo"])
    with pytest.raises(ValueError, match="nenhuma republicação"):
        x.estrutura(t, t[x.CHAVE])


def test_o_sorteio_segue_a_taxa_o_efeito_e_o_historico() -> None:
    e = _estrutura()
    taxas, razao = x.taxas_da_simulacao(CONTAGEM)
    alerta, com = e[x.D1].to_numpy(bool), e.comparavel.to_numpy(bool)
    y, antes = x.sorteia(e, alerta, 3.0, taxas, razao, 1500, np.random.default_rng(1))
    assert not y[~com].any() and not antes[e.exercicio == 2010].any()
    assert y[com].mean() == pytest.approx(0.10, abs=0.002)
    ultimo = com & (e.exercicio == 2022).to_numpy(bool)
    taxa = {(a, h): y[ultimo & (alerta == a)][antes[ultimo & (alerta == a)] == h].mean()
            for a in (False, True) for h in (False, True)}  # fmt: skip
    assert taxa[True, False] / taxa[False, False] == pytest.approx(3.0, rel=0.08)
    assert taxa[False, True] / taxa[False, False] == pytest.approx(3.0, rel=0.08)


def test_a_lista_do_historico_na_simulacao_e_a_do_experimento() -> None:
    e = _estrutura()
    _, antes = x.sorteia(e, e[x.D1].to_numpy(bool), 1.0, *x.taxas_da_simulacao(CONTAGEM), 5, np.random.default_rng(2))
    listas = x.alerta_do_historico(e, antes)
    for s in range(5):
        u = e.assign(ja_republicou=antes[:, s])
        assert np.array_equal(listas[:, s], x.listas(u, (x.HISTORICO,))[x.HISTORICO])


def test_a_dr_da_simulacao_e_a_mesma_da_medida() -> None:
    """Os decis refeitos pela ordem já pronta dão a DR de `poder_alerta`, em cada reamostragem."""
    e = _estrutura(60)
    ex, alav, cia = e.exercicio.to_numpy(np.int64), e.alavancagem.to_numpy(float), e.codigo.to_numpy(np.int64)
    alerta, rng = e[x.C1].to_numpy(bool), np.random.default_rng(4)
    y = rng.uniform(size=len(e)) < 0.15
    d, inicio, tamanho = x.Decis(ex, alav, cia), np.arange(0, len(e), 13), np.full(60, 13)
    for _ in range(25):
        sorteio = rng.integers(60, size=60)
        i = pa.indices(inicio, tamanho, sorteio)
        linhas, dec = d.reamostra(np.bincount(sorteio, minlength=60))
        dr = float(x.pesos_da_dr(dec, alerta[linhas], linhas, len(e)) @ y)
        assert dr == pytest.approx(pa.dr_decis(pa.decis(ex[i], alav[i]), alerta[i], y[i]), abs=1e-12)


def test_a_simulacao_da_quase_nada_sem_efeito_e_quase_sempre_algo_com_um_efeito_enorme() -> None:
    casos: dict[str, Any] = {"simulacoes": 60, "reamostragens": 150, "semente": 9, "candidatas": (x.D1,),
                             "efeitos": (1.0, 4.0)}  # fmt: skip
    linhas = x.simula(_estrutura(), CONTAGEM, **casos)
    assert [(q["candidata"], q["efeito"]) for q in linhas] == [(x.D1, 1.0), (x.D1, 4.0)]
    for q in linhas:
        assert sum(q[k] for k in x.LEITURAS) == pytest.approx(1.0, abs=0.002)
    assert linhas[0][x.NENHUMA] > 0.85 and linhas[1][x.NENHUMA] < 0.1
    assert linhas == x.simula(_estrutura(), CONTAGEM, **casos)


def test_a_semente_da_simulacao_e_a_do_laboratorio_e_o_modulo_esta_na_fila() -> None:
    assert republicacoes.SEMENTE == 20261225 and x.EFEITOS == (1.0, 2.0, 2.5, 3.0)
    assert brasil.EXPERIMENTOS["BR-EXP-003"] == "br_exp_003"


# ---- os textos do resultado ----


EXECUCAO = {"commit": "0" * 40, "python": "3.13.5", "lock_sha256": "1" * 64, "inicio": "2026-12-25T20:00:00+00:00",
            "fim": "2026-12-25T20:01:00+00:00", "semente": 20261225, "reamostragens": 10000}  # fmt: skip


def frases(texto: str) -> list[str]:
    """As frases de um texto (o ponto dentro de uma palavra ou de um número não separa)."""
    return [f for linha in texto.split("\n") for f in re.split(r"(?<=[.!?])[*\"”)]*\s+", linha) if f.strip()]


ACRESCENTA = {
    "pt": (re.compile(r"\bacrescenta(?:r|m|ria)?\b", re.I), "não venceu o histórico de republicações"),
    "en": (re.compile(r"\badds?\b", re.I), "did not beat the restatement history"),
}


def sem_a_ressalva(texto: str, lang: str) -> list[str]:
    """As frases que usam a leitura "acrescenta" sem dizer que a escolhida não venceu o histórico (item 3c)."""
    usa, ressalva = ACRESCENTA[lang]
    return [f for f in frases(texto) if usa.search(f) and ressalva not in f]


def test_o_documento_de_cada_leitura_em_pt_e_en_com_os_mesmos_numeros(rodados: Any) -> None:
    for quem, leitura in (("d1", x.VENCE), ("historico", x.ACRESCENTA), ("nada", x.NENHUMA)):
        res = {"id": x.ID, "versao_da_ficha": 2, **rodados[quem][1], "execucao": EXECUCAO}
        textos = {lang: x.documento(res, lang) for lang in ("pt", "en")}
        assert numeros(textos["pt"], "pt") == numeros(textos["en"], "en"), quem
        assert res["leitura"] == leitura
        for lang, texto in textos.items():
            assert not re.search(r"\bnan\b|\bNone\b|[{}]", texto), (quem, lang)
            assert sem_a_ressalva(texto, lang) == [], (quem, lang)
            assert not re.search(r"fraud", texto, re.I)
            assert all(len(linha) < 2000 for linha in texto.split("\n"))
        assert ("não venceu o histórico de republicações" in textos["pt"]) == (leitura == x.ACRESCENTA)


def test_a_ressalva_e_cobrada_na_mesma_frase() -> None:
    certo = "A D1 acrescenta, mas não venceu o histórico de republicações. Fim."
    assert sem_a_ressalva(certo, "pt") == [] and frases(certo) == [certo[:-5], "Fim."]
    separado = "A D1 acrescenta. Ela não venceu o histórico de republicações."
    assert sem_a_ressalva(separado, "pt") == ["A D1 acrescenta."]
    assert sem_a_ressalva("It adds something. It did not beat the restatement history.", "en") == ["It adds something."]


def test_o_documento_sem_os_numeros_que_a_mascara_esconde(rodados: Any) -> None:
    """Com tudo o que a máscara pode esconder escondido, o documento ainda sai, com — no lugar."""
    res = copy.deepcopy({"id": x.ID, "versao_da_ficha": 2, **rodados["nada"][1], "execucao": EXECUCAO})
    for parte in (res["escolha"], res["medida"]):
        for c in parte["medidas"]["celulas"]:
            c |= dict.fromkeys(("eventos", "precisao", "alarmes_por_acerto", "parte_dos_eventos", "taxa_de_base"))
            c["eventos_em_alerta"] = x.e1.MENOS_DE_5 if c["desfecho"] != x.JUNTOS else None
    m = res["medida"]
    novas = m["so_as_que_nunca_republicaram"]
    for d in (
        m["dentro_dos_decis"],
        novas,
        *m["contra"].values(),
        *(v for g in m["como_descricao"].values() for v in (g["dentro_dos_decis"], *g["contra"].values())),
    ):
        d |= dict.fromkeys(set(d) - {"passa", "decis_fora", "empresa_anos", "companhias"})  # fmt: skip
    pt, en = x.documento(res, "pt"), x.documento(res, "en")
    assert numeros(pt, "pt") == numeros(en, "en") and not re.search(r"\bnan\b|\bNone\b", pt + en)
    assert "O total de quedas deste período não aparece" in pt and "As outras contagens não aparecem" in pt
