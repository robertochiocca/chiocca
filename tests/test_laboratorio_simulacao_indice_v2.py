"""A simulação do BR-EXP-009: acontecimentos sorteados, nunca lidos; a escolha e a porta em lote são as da conta exata.
Só dados inventados, fora as contagens já publicadas."""

from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest

from chiocca.laboratorio import registro, reserva_br, saida
from chiocca.laboratorio.brasil import br_exp_008 as b8
from chiocca.laboratorio.brasil import br_exp_009 as x
from chiocca.laboratorio.brasil import indice_de_pesos as ip
from chiocca.laboratorio.brasil import indice_v2 as v2
from chiocca.laboratorio.brasil import simulacao_indice_v2 as s
from tests.test_laboratorio_indice_v2 import _indice, _pais

BRASIL, EUA = ip.PAISES


def _celulas(n: int = 2800, semente: int = 5, eua: bool = False) -> s.Celulas:
    t = _pais(n, semente, eua=eua)
    pais = EUA if eua else BRASIL
    return s.celulas(t, v2.listas(t, v2.notas(t, _indice(t, pais), pais)))


def test_as_celulas_guardam_todas_as_avaliadas_e_o_tamanho_das_listas() -> None:
    t = _pais(2800, 5)
    listas = v2.listas(t, v2.notas(t, _indice(t), "brasil"))
    c = s.celulas(t, listas)
    assert c.n.sum() == len(t) and c.nas_listas.shape == (len(c.n), 6)
    assert (c.n @ c.nas_listas).tolist() == [int(x_.sum()) for x_ in listas.values()]
    assert {a: int(c.n[c.exercicio == a].sum()) for a in np.unique(c.exercicio)} == t.exercicio.value_counts().to_dict()


def test_as_chances_dao_os_acontecimentos_do_ano_e_os_acertos_pedidos() -> None:
    c = _celulas()
    anos = np.unique(c.exercicio)
    eventos = {int(a): 15.0 + i for i, a in enumerate(anos)}
    acertos = np.array([22.0, 14.0, 22.0, 27.5, 22.0, 22.0])
    p = s.chances(c, eventos, acertos)
    assert ((p > 0) & (p < 1)).all()
    esperado = c.n * p
    assert np.allclose(esperado @ c.nas_listas, acertos, atol=1e-6)
    assert np.allclose([esperado[c.exercicio == a].sum() for a in anos], list(eventos.values()), atol=1e-6)


def test_o_que_as_listas_nao_permitem_e_recusado() -> None:
    c = _celulas()
    iguais = c.nas_listas.copy()
    iguais[:, 2] = iguais[:, 0]  # a variante tem a mesma lista da versão 1 e teria de acertar mais que ela
    pedidos = np.array([22.0, 14.0, 33.0, 22.0, 22.0, 22.0])
    with pytest.raises(s.Impossivel, match="as listas não permitem"):
        s.chances(s.Celulas(c.exercicio, iguais, c.n), dict.fromkeys(np.unique(c.exercicio).tolist(), 15.0), pedidos)


def test_a_escolha_e_a_porta_em_lote_sao_as_da_conta_exata() -> None:
    g = np.random.default_rng(4)
    acertos = {BRASIL: g.integers(5, 14, (4000, 6)), EUA: g.integers(8, 17, (4000, 6))}
    sorteio = {BRASIL: g.integers(5, 12, 4000) + 0.5, EUA: g.integers(7, 14, 4000) + 0.25}
    escolhida, passa = s.escolhe_e_passa(acertos, {p: np.repeat(d[:, None], 6, axis=1) for p, d in sorteio.items()})
    for i in range(4000):
        m = {p: {r: v2.Medida(int(acertos[p][i, j]), 100, Fraction(sorteio[p][i])) for j, r in enumerate(s.REGRAS)}
             for p in ip.PAISES}  # fmt: skip
        nome = v2.escolhe(m)
        assert v2.VARIANTES[escolhida[i]] == nome and bool(passa[i]) == v2.porta(m, nome)["passa"], i
    assert 0 < passa.mean() < 1


def _premissas() -> s.Premissas:
    return s.Premissas(
        eventos={BRASIL: dict.fromkeys(range(2010, 2017), 20.0), EUA: dict.fromkeys(range(2011, 2017), 60.0)},
        versao_1={BRASIL: 24.0, EUA: 72.0}, boba={BRASIL: 14.0, EUA: 60.0},
    )  # fmt: skip


def test_a_simulacao_repete_e_a_melhor_de_verdade_e_escolhida_mais_vezes() -> None:
    c = {BRASIL: _celulas(), EUA: _celulas(6000, 6, eua=True)}
    a, b = (s.simula(c, _premissas(), 1500, 7, fatores=(1.25, 2.0)) for _ in range(2))
    assert a == b
    assert [(q["variante"], q["fator"]) for q in a["linhas"]] == [(v, f) for v in v2.VARIANTES for f in (1.25, 2.0)]
    for pouco, muito in zip(a["linhas"][::2], a["linhas"][1::2], strict=True):
        assert 0.25 < pouco["escolhida"] < muito["escolhida"] and muito["escolhida"] > 0.95
        assert pouco["escolhida_e_passa"] < muito["escolhida_e_passa"] <= muito["escolhida"]
    sorte = a["nenhuma_melhor"]
    assert 0 < sorte["passa"] < min(q["escolhida_e_passa"] for q in a["linhas"][1::2])
    assert sum(sorte["escolhida"].values()) == pytest.approx(1, abs=1e-3)
    assert saida.problemas(a) == []


def test_o_caso_que_as_listas_nao_permitem_sai_sem_numero() -> None:
    c = {BRASIL: _celulas(), EUA: _celulas(6000, 6, eua=True)}
    a = s.simula(c, _premissas(), 200, 7, fatores=(1.25, 12.0))  # 12 vezes a versão 1 é mais que a lista inteira
    for possivel, impossivel in zip(a["linhas"][::2], a["linhas"][1::2], strict=True):
        assert 0 < possivel["maior_chance"] < 1 and possivel["escolhida"] is not None
        assert [impossivel[k] for k in ("escolhida", "escolhida_e_passa", "maior_chance")] == [None, None, None]


def test_as_premissas_saem_dos_resultados_publicados() -> None:
    k = {BRASIL: {a: 45 for a in range(2010, 2017)}, EUA: {a: 260 for a in range(2011, 2017)}}
    n = {BRASIL: {a: 430 for a in range(2010, 2017)}, EUA: {a: 2600 for a in range(2011, 2017)}}
    p = s.premissas(k, n)
    assert (p.versao_1[BRASIL], p.boba[BRASIL]) == (24, 14) and sum(p.eventos[BRASIL].values()) == pytest.approx(139)
    assert sum(p.eventos[EUA].values()) == 326
    assert p.versao_1[EUA] == pytest.approx(32.6 * 68 / 30.94568961291477)  # um sorteio de 10% acertaria 32,6
    assert p.boba[EUA] == pytest.approx(32.6 * 56 / 30.94568961291477)


def test_a_execucao_nao_le_o_acontecimento_e_so_sai_agregado(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    paises = {BRASIL: _pais(2800, 5), EUA: _pais(6000, 6, eua=True)}
    indice = _indice(paises[BRASIL], BRASIL)
    indice["constantes"] |= _indice(paises[EUA], EUA)["constantes"]
    pedidos: dict[str, Any] = {}

    def do_brasil(com_acontecimento: bool = True) -> pd.DataFrame:
        pedidos["brasil"] = com_acontecimento
        return paises[BRASIL]

    def dos_eua(com_desfecho: bool = True) -> pd.DataFrame:
        pedidos["eua"] = com_desfecho
        return paises[EUA]

    grava = saida.grava
    monkeypatch.setattr(x, "do_brasil", do_brasil)
    monkeypatch.setattr(x, "dos_eua", dos_eua)
    monkeypatch.setattr(reserva_br, "le_indice_congelado", lambda: indice)
    monkeypatch.setattr(registro, "le", lambda p: {"entradas": {"tabela_eua": "a" * 64}})
    monkeypatch.setattr(b8, "confere_entradas", lambda e: [])
    monkeypatch.setattr(b8, "confere_a_conferencia", lambda feita, br, eua: [])
    monkeypatch.setattr(saida, "grava", lambda r, d: grava(r, tmp_path / d.name, [tmp_path]))
    monkeypatch.setattr(s, "premissas", lambda k, n: _premissas())
    destino = s.grava(simulacoes=300)
    assert pedidos == {"brasil": False, "eua": False}
    r = json.loads(destino.read_text(encoding="utf-8"))
    assert len(r["linhas"]) == 8 and r["simulacoes"] == 300 and r["usa_desfecho"] is False
    for p in ip.PAISES:
        assert set(r["listas"][p]["em_comum_com_a_versao_1"]) == {v2.BOBA, *v2.VARIANTES}
    monkeypatch.setattr(b8, "confere_entradas", lambda e: ["tabela_eua não tem o SHA-256 registrado"])
    with pytest.raises(SystemExit, match="nada é lido"):
        s.grava(simulacoes=300)
