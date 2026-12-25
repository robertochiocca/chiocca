"""O BR-EXP-002 (ficha docs/laboratorio/brasil/BR-EXP-002-v1.json, desenho aprovado por Roberto em 25/12/2026): a
medida igual à da confirmação dos EUA, as outras comparações à mão, a leitura que só vale em todas as formas de contar
que o desenho deixou em aberto, o controle, a máscara e o experimento inteiro com efeito plantado, sem efeito e com o
efeito só da alavancagem; e as conferências falhando de propósito, quando nada é medido. Só dados sintéticos: nada da
base real é lido."""

from __future__ import annotations

import ast
import copy
import itertools
import json
import math
import re
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest

from chiocca.base import RAIZ
from chiocca.confirmacao_eua import calculo
from chiocca.laboratorio import brasil, ficha_br, saida
from chiocca.laboratorio.brasil import br_exp_002 as x
from chiocca.laboratorio.brasil import br_exp_002_textos as textos
from chiocca.v2 import republicacoes
from tests.test_v2_docs import numeros

FATORES = {"menor": 1.0, "maior": 1.08}


def _dados(efeito: str, semente: int = 7) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """160 companhias de 2010 a 2022: o alerta fica mais comum com a alavancagem, e a queda depende do alerta
    ("alerta"), só da alavancagem ("alavancagem") ou de nada ("nada")."""
    rng = np.random.default_rng(semente)
    s, v2, rep = [], [], []
    for c in range(160):
        nivel = rng.uniform()
        for ano in range(2010, 2023):
            alav = float(np.clip(nivel + rng.normal(0, 0.05), 0.0, 1.5))
            alerta = bool(rng.uniform() < 0.2 + 0.6 * nivel)
            chave = {"exercicio": ano, "cd_cvm": str(1000 + c), "dt_refer": f"{ano}-12-31"}
            s.append({**chave, "amostra": x.e1.NF, "alavancagem": alav, "avaliada": True, "em_alerta": alerta,
                      "alerta_regra_boba": alav > 0.9})  # fmt: skip
            v2.append({**chave, "amostra": x.e1.NF, "avaliada": True, "em_alerta": bool(rng.uniform() < 0.1)})
            chance = {"alerta": 0.02 + 0.16 * alerta, "alavancagem": 0.25 * nivel**3, "nada": 0.08}[efeito]
            sorteio = rng.uniform()
            grupo = x.QUEDA if sorteio < chance else x.SO_AUMENTO if sorteio > 0.96 else None
            grupo = x.ESCALA if sorteio > 0.995 else grupo
            rep.append({**chave, "situacao": "ok" if c or ano < 2020 else "sem_documento",
                        "republicada": grupo is not None, "larga": grupo is not None, "grupo": grupo,
                        "cai": grupo == x.QUEDA, "escala_com_folga": grupo == x.ESCALA or (grupo == x.QUEDA and c == 5),
                        })  # fmt: skip
    return pd.DataFrame(s), pd.DataFrame(v2), pd.DataFrame(rep)


def _registrados(s: pd.DataFrame, v2: pd.DataFrame, rep: pd.DataFrame) -> dict[str, Any]:
    ok = rep[rep.situacao == "ok"]
    sim = ok[ok.republicada]
    folga = sim.escala_com_folga.astype(bool)
    grupos = {g: int((sim.grupo == g).sum()) for g in (x.ESCALA, x.QUEDA, x.SO_AUMENTO)}
    com_folga = {x.ESCALA: int(folga.sum()), x.QUEDA: int((~folga & sim.cai).sum()),
                 x.SO_AUMENTO: int((~folga & ~sim.cai).sum())}  # fmt: skip
    por = {
        str(a): {"comparadas": len(g), "republicacoes": int(g.republicada.sum())} for a, g in ok.groupby("exercicio")
    }
    return {
        "estudo_1": x.e1.taxa_por_exercicio(s),
        "v2": {str(a): {"avaliadas": len(g), "em_alerta": int(g.em_alerta.sum())} for a, g in v2.groupby("exercicio")},
        "contagem": {
            "avaliadas_pelo_v1": len(rep),
            "companhias": int(ok.cd_cvm.nunique()),
            "por_exercicio": por,
            "de_2010_a_2022": {"grupos": grupos},
            "outras_leituras_do_erro_de_escala": {"patrimonio_e_lucro_com_folga_de_0,5%": com_folga},
        },
    }


def _roda(efeito: str) -> tuple[list[str], dict[str, Any], pd.DataFrame]:
    dados = _dados(efeito)
    return x.experimento(*dados, _registrados(*dados), 200, 20261225, replicas=40, internas=60)


@pytest.fixture(scope="module")
def com_efeito() -> tuple[list[str], dict[str, Any], pd.DataFrame]:
    return _roda("alerta")


# ---- a medida ----


def test_a_principal_e_a_da_confirmacao_dos_eua() -> None:
    """A DR dentro dos decis, o erro, z e o intervalo são os de `confirmacao_eua.calculo.dr_nos_decis`, a função que a
    confirmação chama, na mesma amostra e com a mesma semente; e o desfecho são só as quedas."""
    s, v2, rep = _dados("alerta")
    u = x.junta(s, v2, rep)
    problemas, medido = x.mede(u, 150, 99, FATORES)
    assert problemas == []
    u_eua = u.assign(positiva=(u.grupo == x.QUEDA).to_numpy(bool))
    alertas = {r: u[r].to_numpy(bool) for r in (x.V1, x.V2)}
    eua = calculo.dr_nos_decis(u_eua, alertas, "alavancagem", 150, 99)
    por = {(c["regra"], c["desfecho"], c["comparacao"]): c for c in medido["medidas"]["celulas"]}
    for regra in (x.V1, x.V2):
        minha = por[regra, x.QUEDA, x.DECIS]
        assert math.isclose(minha["dr"], eua[regra]["dr"], rel_tol=1e-12)
        assert math.isclose(minha["erro"], eua[regra]["erro"], rel_tol=1e-12)
        assert math.isclose(minha["z"], eua[regra]["z"], rel_tol=1e-12)
        assert np.allclose(minha["intervalo_95"], eua[regra]["intervalo_95"], rtol=1e-12)
        assert minha["em_alerta"] == eua[regra]["em_alerta"] and minha["eventos"] == eua[regra]["positivas"]
    assert medido["formas_da_principal"][0] == {"forma": "como_nos_eua", **por[x.PRINCIPAL]}


def test_a_dr_dos_estratos_a_mao() -> None:
    """Estrato 0: 1 de 2 em alerta e 0 de 2 fora (DR 0,5, peso 4); estrato 1: 1 de 1 e 1 de 2 (0,5, peso 3); estrato 2:
    só gente em alerta, fica de fora; -1 não entra."""
    estrato = np.array([0, 0, 0, 0, 1, 1, 1, 2, 2, -1])
    alerta = np.array([1, 1, 0, 0, 1, 0, 0, 1, 1, 0], dtype=bool)
    y = np.array([1, 0, 0, 0, 1, 1, 0, 1, 0, 1], dtype=bool)
    assert x.dr_nos_estratos(estrato, 3, alerta, y) == (0.5, 1)
    y2 = np.array([1, 1, 0, 0, 0, 1, 1, 1, 0, 1], dtype=bool)  # DR 1 com peso 4 e -1 com peso 3
    assert x.dr_nos_estratos(estrato, 3, alerta, y2) == (pytest.approx(1 / 7), 1)
    assert math.isnan(x.dr_nos_estratos(estrato, 3, np.ones(10, dtype=bool), y)[0])


def test_as_quatro_comparacoes_separam_o_que_dizem() -> None:
    ex = np.repeat([2010, 2011], 20)
    alav = np.tile(np.arange(20) / 20, 2)
    e = x._estratos(ex, alav, 2010, 2022)
    assert set(e) == {x.DECIS, x.JUNTAS, x.NO_EXERCICIO, x.CELULAS}
    assert e[x.DECIS][0].tolist() == np.tile(np.repeat(np.arange(10), 2), 2).tolist() and e[x.DECIS][1] == 10
    assert set(e[x.JUNTAS][0].tolist()) == {0} and e[x.NO_EXERCICIO][0].tolist() == np.repeat([0, 1], 20).tolist()
    assert e[x.CELULAS][0].tolist() == (np.repeat([0, 10], 20) + e[x.DECIS][0]).tolist() and e[x.CELULAS][1] == 130
    sem = x._estratos(ex, np.where(alav == 0, np.nan, alav), 2010, 2022)
    assert (sem[x.DECIS][0] == -1).sum() == (sem[x.CELULAS][0] == -1).sum() == 2
    assert (sem[x.JUNTAS][0] == -1).sum() == 0  # sem os decis, a empresa-ano sem alavancagem entra


# ---- a leitura, escrita antes ----


def test_o_estado_so_decide_se_valer_do_menor_ao_maior_fator() -> None:
    assert x.estado(1.645 * 1.08 + 0.001, FATORES) == x.LIGADO
    assert x.estado(1.645 * 1.08 - 0.001, FATORES) == x.estado(1.6449, FATORES) == x.NO_LIMITE
    assert x.estado(1.6448, FATORES) == x.estado(-3.0, FATORES) == x.estado(None, FATORES) == x.NAO_LIGADO
    assert x.estado(1.6, {"menor": 0.9, "maior": 1.08}) == x.NO_LIMITE
    assert x.FATOR_DOS_EUA == 1.08 and round(x.Z95, 3) == 1.645


def test_a_leitura_exige_as_quatro_formas_e_as_duas_contas_sem_os_decis() -> None:
    sim, nao, limite = x.LIGADO, x.NAO_LIGADO, x.NO_LIMITE
    assert x.leitura_principal([sim] * 4, [nao, nao]) == "ligado_dentro_dos_decis"
    assert x.leitura_principal([nao] * 4, [sim, sim]) == "ligado_so_sem_os_decis"
    assert x.leitura_principal([nao] * 4, [nao, nao]) == "nao_ligado"
    for dentro, fora in (
        ([sim, sim, sim, nao], [sim, sim]),
        ([sim, sim, sim, limite], [sim, sim]),
        ([nao] * 4, [sim, nao]),
        ([nao] * 4, [limite, sim]),
        ([nao, nao, nao, sim], [nao, nao]),
    ):
        assert x.leitura_principal(dentro, fora) == "no_limite"  # fmt: skip
    assert len(x.FORMAS) == 4 and len(x.SEM_OS_DECIS) == 2


def test_no_limite_o_programa_diz_a_escolha_que_falta() -> None:
    """Item 6c: em qualquer combinação dos seis estados, ou uma das três leituras vale, ou há pelo menos um ponto em
    aberto que a muda."""
    sim, nao, limite = x.LIGADO, x.NAO_LIGADO, x.NO_LIMITE
    for seis in itertools.product((sim, nao, limite), repeat=6):
        dentro, fora = seis[:4], seis[4:]
        faltam = x.escolhas_que_faltam(dentro, fora)
        assert (x.leitura_principal(dentro, fora) == limite) == bool(faltam), seis
        assert set(faltam) <= set(x.EM_ABERTO)
    fator, escala, decis, sem_os_decis = x.EM_ABERTO
    assert x.escolhas_que_faltam([limite] * 4, [sim, sim]) == [fator]
    assert x.escolhas_que_faltam([sim, nao, sim, sim], [sim, sim]) == [escala]
    assert x.escolhas_que_faltam([sim, sim, nao, sim], [sim, sim]) == [escala]
    assert x.escolhas_que_faltam([nao, nao, nao, sim], [nao, nao]) == [decis]
    assert x.escolhas_que_faltam([nao] * 4, [sim, nao]) == [sem_os_decis]
    assert x.escolhas_que_faltam([sim] * 4, [nao, limite]) == []  # ligado dentro dos decis: o resto não muda nada


def test_se_falta_uma_escolha_nenhum_numero_sai(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    dados = _dados("alerta")
    registrados = _registrados(*dados)
    monkeypatch.setattr(x, "estado", lambda z, fatores: x.NO_LIMITE)
    problemas, res, u = x.experimento(*dados, registrados, 50, 1, replicas=2, internas=5)
    assert res == {} and u.empty and problemas == [f"{x.FALTA}: {x.EM_ABERTO[0]}"]
    assert not re.search(r"\d", "".join(x.EM_ABERTO))  # a mensagem não traz nenhum número da conta
    gravados: list[str] = []
    for nome in ("grava", "grava_intermediario", "grava_documento"):
        monkeypatch.setattr(x.saida, nome, lambda *a, nome=nome: gravados.append(nome))
    monkeypatch.setattr(x.registro, "le", lambda p: {"reamostragens": 50, "semente": 1, "rotulo": {}})
    monkeypatch.setattr(x.ficha_br, "entradas_vigentes", lambda f: {})
    monkeypatch.setattr(x.reserva_br, "confere_entradas", lambda e: [])
    for nome, tabela in zip(("le_sinais_do_estudo_1", "le_alertas_do_v2"), dados[:2], strict=True):
        monkeypatch.setattr(x.reserva_br, nome, lambda tabela=tabela: tabela)
    monkeypatch.setattr(x.reserva_br, "le_republicacoes", lambda avaliadas: dados[2])
    monkeypatch.setattr(x, "experimento", lambda *a, **k: (problemas, {}, pd.DataFrame()))
    capsys.readouterr()
    assert x.rodar(tmp_path / "ficha.json") == 1 and gravados == []
    assert capsys.readouterr().out == f"{x.ID}: nenhum número sai: {problemas[0]}\n"


def test_o_controle_compara_as_ligacoes_pelo_tamanho_de_cada_grupo() -> None:
    sim, nao = x.LIGADO, x.NAO_LIGADO
    igual, menor = {x.QUEDA: 0.5, x.SO_AUMENTO: 0.5}, {x.QUEDA: 0.5, x.SO_AUMENTO: 0.4}
    assert x.leitura_do_controle(sim, sim, igual, nao) == "instabilidade"  # tanto quanto
    assert x.leitura_do_controle(nao, sim, igual, nao) == "instabilidade"
    assert (
        x.leitura_do_controle(sim, sim, menor, sim) == x.leitura_do_controle(sim, nao, menor, sim) == "mais_as_quedas"
    )
    assert x.leitura_do_controle(sim, sim, menor, nao) == "nao_decide"
    assert x.leitura_do_controle(sim, nao, igual, nao) == x.leitura_do_controle(nao, nao, menor, sim) == "nao_decide"


# ---- a calibração, a máscara e o experimento inteiro ----


def test_a_calibracao_nao_depende_do_numero_de_processos() -> None:
    a = x.amostra(x.junta(*_dados("nada")))
    um = x.calibra(a, 12, 30, 5)
    assert um == x.calibra(a, 12, 30, 5, processos=3) and um != x.calibra(a, 12, 30, 6)
    assert um["fatores"] == {"menor": min(1.0, um["desvio_de_z"]), "maior": max(1.08, um["desvio_de_z"])}
    visto = x.efeito_visivel(a, um)
    assert visto["dr"] == pytest.approx((1.6448536 * um["fatores"]["maior"] + 0.8416212) * um["desvio_da_dr"])
    y, alerta = a.desfechos[x.QUEDA], a.regras[x.V1]
    fora = y.mean() - alerta.mean() * visto["dr"]  # as duas taxas têm de dar a média da amostra
    assert visto["razao"] == pytest.approx((fora + visto["dr"]) / fora) and visto["razao"] > 1


@pytest.mark.parametrize(
    ("efeito", "leitura"),
    [("alerta", "ligado_dentro_dos_decis"), ("alavancagem", "ligado_so_sem_os_decis"), ("nada", "nao_ligado")],
)
def test_o_efeito_plantado_e_lido_certo(efeito: str, leitura: str) -> None:
    problemas, res, u = _roda(efeito)
    assert problemas == [] and res["leitura"]["principal"] == leitura
    assert set(res["conferencias"].values()) == {"bate"} and res["usa_desfecho"] is True
    un = res["universo"]
    assert un["avaliadas_pelo_v1"] == 160 * 13 and un["empresa_anos"] == len(u) == 160 * 13 - 3
    assert un["sem_a_dfp_seguinte_comparavel"] == 3 and un["companhias"] == 160
    assert len(res["medidas"]["celulas"]) == len(x.TABELA) == 24
    assert not [c for c in x.TABELA if c[0] == x.BOBA and c[2] == x.DECIS]  # quase não varia dentro do decil
    formas = {f["forma"]: f for f in res["formas_da_principal"]}
    assert list(formas) == list(x.FORMAS)
    assert formas["sem_os_erros_de_escala"]["empresa_anos"] == len(u) - un["grupos"][x.ESCALA]
    assert formas["com_folga_de_0,5%"]["eventos"] == int(((u.grupo == x.QUEDA) & ~u.escala_com_folga).sum())


def test_se_uma_conferencia_nao_bate_nada_e_medido() -> None:
    dados = _dados("nada")
    certo = _registrados(*dados)
    erros: list[tuple[str, dict[str, Any]]] = []
    for nome, muda in (
        ("estudo 1", lambda r: r["estudo_1"]["2015"].update(em_alerta=0)),
        ("v2 em 2012", lambda r: r["v2"]["2012"].update(em_alerta=0)),
        ("avaliadas_pelo_v1", lambda r: r["contagem"].update(avaliadas_pelo_v1=1)),
        ("por_exercicio", lambda r: r["contagem"]["por_exercicio"]["2019"].update(republicacoes=0)),
        ("grupos", lambda r: r["contagem"]["de_2010_a_2022"]["grupos"].update(queda=1)),
        (
            "com_folga",
            lambda r: next(iter(r["contagem"]["outras_leituras_do_erro_de_escala"].values())).update(queda=1),
        ),
    ):
        r = copy.deepcopy(certo)
        muda(r)
        erros.append((nome, r))
    for nome, r in erros:
        problemas, res, u = x.experimento(*dados, r, 50, 1, replicas=2, internas=5)
        assert res == {} and u.empty and len(problemas) == 1 and nome in problemas[0], problemas


def test_sem_a_conta_da_confirmacao_nada_sai(monkeypatch: pytest.MonkeyPatch) -> None:
    u = x.junta(*_dados("nada"))
    monkeypatch.setattr(x.pa, "erro_bootstrap", lambda *a: {x.V1: 0.5})
    problemas, medido = x.mede(u, 20, 1, FATORES)
    assert medido == {} and problemas == ["o erro da principal não é o de poder_alerta.erro_bootstrap"]


def test_empresa_ano_sem_o_alerta_do_v2_e_recusada() -> None:
    s, v2, rep = _dados("nada")
    with pytest.raises(SystemExit, match="sem o alerta"):
        x.junta(s, v2[1:], rep)
    with pytest.raises(SystemExit, match="sem o alerta"):
        x.junta(s, v2.assign(avaliada=[False, *v2.avaliada[1:]]), rep)


def test_a_mascara_esconde_a_contagem_e_o_que_a_revelaria(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(x, "leitura_principal", lambda dentro, fora: x.NAO_LIGADO)  # aqui só a máscara importa
    n = 40
    u = pd.DataFrame({"exercicio": np.repeat([2010, 2011], 20), "cd_cvm": [str(k) for k in range(n)],
                      "alavancagem": np.linspace(0, 1, n), "v1": np.arange(n) % 2 == 0, "v2": np.arange(n) < 4,
                      "regra_boba": np.arange(n) >= 36, "escala_com_folga": False,
                      "grupo": [x.QUEDA] * 18 + [x.SO_AUMENTO] * 6 + [None] * 16})  # fmt: skip
    a = x.amostra(u)
    c = x._contagens(a, (x.V1, x.SO_AUMENTO, x.DECIS), n)  # 3 em alerta e 3 fora
    assert c["eventos"] == 6 and c["eventos_em_alerta"] == "menos de 5"
    assert c["taxa_em_alerta"] is None and c["taxa_fora_de_alerta"] is None
    juntos = x._contagens(a, (x.V1, x.JUNTOS, x.DECIS), n)  # 24 menos as 18 quedas daria as mascaradas
    assert juntos["eventos"] == 24 and juntos["eventos_em_alerta"] is None and juntos["taxa_em_alerta"] is None
    quedas = x._contagens(a, (x.V1, x.QUEDA, x.DECIS), n)
    assert quedas["eventos_em_alerta"] == 9 and quedas["taxa_em_alerta"] == 9 / 20
    _, medido = x.mede(u, 30, 1, FATORES)
    por = {(m["regra"], m["desfecho"], m["comparacao"]): m for m in medido["medidas"]["celulas"]}
    for comparacao in (x.JUNTAS, x.NO_EXERCICIO, x.DECIS):  # a DR dentro dos estratos também deixaria deduzir as 3
        for desfecho in (x.SO_AUMENTO, x.JUNTOS):
            m = por[x.V1, desfecho, comparacao]
            assert [m[k] for k in x.DEDUZEM] == [None] * 4 and m["estado"], (desfecho, comparacao)
        assert por[x.V1, x.QUEDA, comparacao]["dr"] is not None
    for m in por.values():
        assert (m["dr"] is None) == (m["taxa_em_alerta"] is None)


def test_a_dr_dentro_dos_estratos_deixa_deduzir_uma_contagem_pequena() -> None:
    """Por que a DR sai junto com a contagem: com o total de eventos e de empresa-anos, a conta de trás para a frente
    dá a contagem mascarada, mesmo com a DR dentro de cada exercício."""
    rng = np.random.default_rng(3)
    ex = np.repeat(np.arange(2010, 2020), 400)
    alerta, evento = rng.uniform(size=4000) < 0.1, rng.uniform(size=4000) < 0.012
    evento &= ~alerta
    evento[np.flatnonzero(alerta)[[5, 90, 200]]] = True  # 3 em alerta
    dr = sum((ex == a).mean() * (evento[(ex == a) & alerta].mean() - evento[(ex == a) & ~alerta].mean())
             for a in range(2010, 2020))  # fmt: skip
    dentro, fora = int(alerta.sum()), int((~alerta).sum())
    assert round((dr + evento.sum() / fora) / (1 / dentro + 1 / fora)) == 3


def test_uma_forma_nao_revela_pela_diferenca_com_a_principal() -> None:
    """169 quedas contra 166 com a folga: se 100 e 98 estão em alerta, a diferença diria que 2 das 3 estavam."""
    taxas = {"taxa_em_alerta": 0.1, "taxa_fora_de_alerta": 0.1, "dr": 0.01, "erro": 0.01, "z": 1.0,
             "intervalo_95": [-0.01, 0.03], "estado": x.NAO_LIGADO}  # fmt: skip
    principal = {"empresa_anos": 1000, "em_alerta": 500, "eventos": 169, "eventos_em_alerta": 100, **taxas}
    for em_alerta in (98, 97, 100):  # 2 e 1; 3 e 0; 0 e 3
        forma = {**principal, "eventos": 166, "eventos_em_alerta": em_alerta}
        somem = ("eventos_em_alerta", "taxa_em_alerta", "taxa_fora_de_alerta", *x.DEDUZEM)
        assert x._sem_a_diferenca(forma, principal) == {**forma, **dict.fromkeys(somem)}
        assert x._sem_a_diferenca(forma, principal)["estado"] == x.NAO_LIGADO  # a leitura continua à vista
    longe = {**principal, "empresa_anos": 965, "em_alerta": 480}  # 20 e 15 erros de escala
    assert x._sem_a_diferenca(longe, principal) == longe and x._sem_a_diferenca(principal, principal) == principal
    perto = {**principal, "empresa_anos": 965, "em_alerta": 468}  # 32 e 3
    assert x._sem_a_diferenca(perto, principal)["em_alerta"] is None
    d = x._diferenca(0.5, np.array([0.4, 0.5, 0.6]), FATORES, visivel=False)
    assert d["diferenca"] is d["z"] is d["erro"] is d["intervalo_95"] is None and d["estado"] == x.LIGADO


# ---- os documentos ----


def _completo(res: dict[str, Any]) -> dict[str, Any]:
    execucao = {"commit": "0" * 40, "python": "3.13.0", "lock_sha256": "1" * 64, "semente": 20261225,
                "reamostragens": 200, "inicio": "2026-12-25T10:00:00+00:00", "fim": "2026-12-25T10:05:00+00:00",
                "entradas": {}}  # fmt: skip
    return {"id": x.ID, "versao_da_ficha": x.VERSAO, "rotulo": {"pt": "a", "en": "b"}, **res, "execucao": execucao}


def test_o_resultado_e_publicavel_e_o_documento_vale_para_qualquer_leitura(
    com_efeito: tuple[list[str], dict[str, Any], pd.DataFrame],
) -> None:
    res = _completo(com_efeito[1])
    assert saida.problemas(res) == [] and json.loads(json.dumps(res)) == res
    assert set(textos.LEITURAS["pt"]) == set(textos.LEITURAS["en"]) == {
        "ligado_dentro_dos_decis", "ligado_so_sem_os_decis", "nao_ligado"}  # no limite, nada sai  # fmt: skip
    assert set(textos.CONTROLES["pt"]) == set(textos.CONTROLES["en"]) == {
        "instabilidade", "mais_as_quedas", "nao_decide"}  # fmt: skip
    for principal in textos.LEITURAS["pt"]:
        for controle in textos.CONTROLES["pt"]:
            r = {**res, "leitura": {"principal": principal, "controle": controle}}
            pt, en = x.documento(r, "pt"), x.documento(r, "en")
            assert numeros(pt, "pt") == numeros(en, "en"), (principal, controle)
            assert textos.LEITURAS["pt"][principal] in pt and textos.LEITURAS["en"][principal] in en
            assert "fraud" not in (pt + en).lower() and "None" not in pt and "{" not in pt + en
            assert "| None" not in en and "nan" not in (pt + en).split()
    assert "Exploratório, não registrado" in pt and "Exploratory, not registered" in en


def test_o_documento_explica_a_forma_sem_a_dr(com_efeito: tuple[list[str], dict[str, Any], pd.DataFrame]) -> None:
    com = copy.deepcopy(_completo(com_efeito[1]))
    com["formas_da_principal"][2] |= dict.fromkeys(("eventos_em_alerta", "taxa_em_alerta", *x.DEDUZEM))
    sem = copy.deepcopy(com)
    for f in sem["formas_da_principal"]:
        f |= {k: 0.01 if f[k] is None else f[k] for k in ("dr", "erro", "z")} | {"intervalo_95": [0.0, 0.02]}
    for lang in ("pt", "en"):
        nota = textos.ROTULOS[lang]["sem_a_dr"]
        assert nota in x.documento(com, lang) and nota not in x.documento(sem, lang)
        (linha,) = [y for y in x.documento(com, lang).splitlines() if y.startswith("| ") and "0,5%" in y or "0.5%" in y]
        assert linha.count("—") == 4 and textos.NOMES[lang][com["formas_da_principal"][2]["estado"]] in linha
    assert numeros(x.documento(com, "pt"), "pt") == numeros(x.documento(com, "en"), "en")


def test_a_descricao_nao_traz_leitura(com_efeito: tuple[list[str], dict[str, Any], pd.DataFrame]) -> None:
    """O v2, a regra boba e as quedas e aumentos juntos são só descrição: a tabela deles não diz ligado nem não
    ligado."""
    pt = x.documento(_completo(com_efeito[1]), "pt")
    trecho = pt.split("## Como descrição")[1].split("## ")[0]
    assert trecho.count("\n| ") == 2 + 24 - 6 and "ligado" not in trecho and "| Leitura |" not in trecho


# ---- as barreiras ----


def test_so_le_pela_reserva_e_nao_mede_sinal_nem_candidata() -> None:
    pasta = RAIZ / "chiocca" / "laboratorio" / "brasil"
    for nome in ("br_exp_002.py", "br_exp_002_textos.py"):
        texto = (pasta / nome).read_text(encoding="utf-8")
        nos = list(ast.walk(ast.parse(texto)))
        importados = {f"{n.module}.{a.name}" for n in nos if isinstance(n, ast.ImportFrom) for a in n.names}
        assert not [m for m in importados if m.startswith("chiocca.v2") or "confirmacao_eua" in m], nome
        textos_ = {n.value for n in nos if isinstance(n, ast.Constant) and isinstance(n.value, str)}
        assert not textos_ & {"alerta_mscore", "alerta_dpo", "alerta_juro", "mscore", "dpo", "juro", "TATA", "DSRI"}
    usados = {n.attr for n in ast.walk(ast.parse((pasta / "br_exp_002.py").read_text(encoding="utf-8")))
              if isinstance(n, ast.Attribute)}  # fmt: skip
    assert {"confere_entradas", "le_sinais_do_estudo_1", "le_alertas_do_v2", "le_republicacoes"} <= usados
    assert (x.QUEDA, x.SO_AUMENTO, x.ESCALA) == (republicacoes.QUEDA, republicacoes.SO_AUMENTO, republicacoes.ESCALA)
    assert range(x.EXERCICIOS[0], x.EXERCICIOS[1] + 1) == republicacoes.EXERCICIOS
    assert brasil.EXPERIMENTOS["BR-EXP-002"] == "br_exp_002"


def test_o_universo_sao_as_avaliadas_pelo_v1_ate_2022(tmp_path: Path) -> None:
    s, _, _ = _dados("nada")
    s = s.assign(amostra=np.where(s.cd_cvm == "1001", "financeira", s.amostra),
                 avaliada=s.cd_cvm != "1002", exercicio=s.exercicio + (s.cd_cvm == "1003"))  # fmt: skip
    a = x.avaliadas(s)
    assert list(a.columns) == ["exercicio", "cd_cvm", "dt_refer"] and a.exercicio.max() == 2022
    assert not set(a.cd_cvm) & {"1001", "1002"} and (a.cd_cvm == "1003").sum() == 12


def test_resultado_real_com_documentos_e_relatorio_iguais_aos_gerados() -> None:
    res = json.loads((ficha_br.RESULTADOS / f"{x.ID}-v{x.VERSAO}.json").read_text(encoding="utf-8"))
    assert saida.problemas(res) == [] and res["usa_desfecho"]
    assert res["execucao"]["commit"] == "1ac79c44f101999bec3092b02c91782f9c5b9f4b"  # o código com a máscara completa
    assert (res["execucao"]["semente"], res["execucao"]["reamostragens"]) == (20261225, 10000)
    for gera, destinos in ((x.documento, x.DOCUMENTOS), (x.relatorio, x.RELATORIOS)):
        for lang, destino in destinos.items():
            assert destino.read_text(encoding="utf-8") == gera(res, lang), destino.name
        assert numeros(gera(res, "pt"), "pt") == numeros(gera(res, "en"), "en")
    for texto in (x.relatorio(res, "pt"), x.relatorio(res, "en")):
        assert not re.search("fraud", texto, re.IGNORECASE) and "Roberto" in texto and "cd_cvm" not in texto
    # a contagem é a do item 5, e nenhuma célula deixa deduzir o que a máscara esconde
    grupos = json.loads(x.CONTAGEM.read_text(encoding="utf-8"))["contagem"]["de_2010_a_2022"]["grupos"]
    assert res["universo"]["grupos"] == grupos
    escondidas = [c for c in (*res["medidas"]["celulas"], *res["formas_da_principal"])
                  if c["eventos_em_alerta"] in (None, "menos de 5")]  # fmt: skip
    assert len(escondidas) == 5 and all(c[k] is None for c in escondidas for k in x.DEDUZEM)
    # a fila, em PT e EN, com o z da medida principal
    z = f"{res['formas_da_principal'][0]['z']:.2f}"
    for doc, frase in (("laboratorio-brasil.md", f"(z de {z.replace('.', ',')}, contra o 1,645 pedido)"),
                       ("en/brazil-lab.md", f"(z of {z}, against the 1.645 required)")):  # fmt: skip
        assert frase in (RAIZ / "docs" / doc).read_text(encoding="utf-8"), doc


def test_o_relatorio_so_sai_se_as_afirmacoes_valerem_no_resultado() -> None:
    """O relatório foi escrito para este resultado: uma afirmação que deixa de valer impede que ele seja gerado."""
    res = json.loads((ficha_br.RESULTADOS / f"{x.ID}-v{x.VERSAO}.json").read_text(encoding="utf-8"))
    assert textos.premissas_da_leitura(res) == []
    outro = copy.deepcopy(res)
    outro["v1_menos_regra_boba_nas_quedas_sem_os_decis"]["intervalo_95"] = [0.001, 0.02]
    assert textos.premissas_da_leitura(outro) == ["o v1 não se separa da regra boba"]
    with pytest.raises(ValueError, match="não se separa da regra boba"):
        x.relatorio(outro, "pt")
    ligado = copy.deepcopy(res)
    ligado["leitura"]["principal"] = "ligado_nos_decis"
    assert "na principal não apareceu ligação e o controle não decide" in textos.premissas_da_leitura(ligado)
