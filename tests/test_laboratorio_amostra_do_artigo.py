"""As tabelas da amostra para o artigo (pedido de Roberto de 31/12/2026, item 5): quem entra, quem fica de fora e por
quê, o tamanho, a dívida e as contas que faltam, no Brasil e nos EUA. Só descrição: nada é cruzado com correção, caso,
alerta ou índice. Aqui, só dados inventados e o arquivo já gravado."""

from __future__ import annotations

import ast
import json
from pathlib import Path
from typing import Any

import pandas as pd
import pytest

from chiocca.base import RAIZ
from chiocca.eua import estudo, mapa
from chiocca.laboratorio import amostra_do_artigo as x
from chiocca.laboratorio import reserva, reserva_br, saida
from chiocca.laboratorio.brasil import indice_de_pesos
from chiocca.sinais import dpo, juro_implicito, lucro_sem_caixa, mscore
from chiocca.variaveis import CONTAS as CODIGOS
from tests.test_laboratorio_para_o_br_exp_008 import _contas as _do_10k

BRASIL, EUA = x.PAISES


# ---- os setores ----


@pytest.mark.parametrize(
    ("da_cvm", "grupo"),
    [
        ("Energia Elétrica", "energia_agua_e_gas"),
        ("Emp. Adm. Part. - Saneamento, Serv. Água e Gás", "energia_agua_e_gas"),
        ("Const. Civil, Mat. Const. e Decoração", "construcao"),
        ("Emp. Adm. Part. - Máqs., Equip., Veíc. e Peças", "maquinas_metais_e_outras_industrias"),
        ("Farmacêutico e Higiene", "remedios_e_higiene"),
        ("Bancos", "bancos_seguros_e_credito"),
        ("Securitização de Recebíveis", "securitizadoras_e_bolsas"),
        ("Emp. Adm. Part.-Bolsas de Valores/Mercadorias e Futuros", "securitizadoras_e_bolsas"),
        ("Emp. Adm. Part. - Sem Setor Principal", "sem_setor"),
        (None, "sem_setor"),
    ],
)
def test_o_setor_da_cvm_vai_para_um_grupo_e_a_holding_para_o_das_companhias_dela(
    da_cvm: str | None, grupo: str
) -> None:
    assert x.setor_do_brasil(da_cvm) == grupo


def test_um_setor_novo_da_cvm_para_em_vez_de_virar_sem_setor() -> None:
    with pytest.raises(SystemExit, match="setor da CVM sem grupo: Mineração Lunar"):
        x.setor_do_brasil("Mineração Lunar")


@pytest.mark.parametrize(
    ("sic", "grupo"),
    [
        (100.0, "agricultura_pesca_e_florestas"),
        (1040.0, "mineracao"),
        (1311.0, "petroleo_e_gas"),
        (2911.0, "petroleo_e_gas"),
        (2834.0, "remedios_e_higiene"),
        (2810.0, "quimica_e_borracha"),
        (3674.0, "maquinas_metais_e_outras_industrias"),
        (4911.0, "energia_agua_e_gas"),
        (6022.0, "bancos_seguros_e_credito"),
        (7372.0, "servicos"),
        (9995.0, "sem_setor"),
        (None, "sem_setor"),
        (float("nan"), "sem_setor"),
    ],
)
def test_o_sic_vai_para_um_grupo(sic: float | None, grupo: str) -> None:
    assert x.setor_dos_eua(sic) == grupo


def test_cada_sic_cai_num_grupo_so_e_os_grupos_sao_os_mesmos_nos_dois_paises() -> None:
    faixas = sorted((de, ate) for fs in x.SIC.values() for de, ate in fs)
    assert faixas[0][0] == 100 and faixas[-1][1] == 8999
    assert all(ate + 1 == de for (_, ate), (de, _) in zip(faixas, faixas[1:], strict=False))
    nomes = [n for ns in x.SETORES_DA_CVM.values() for n in ns]
    assert len(nomes) == len(set(nomes))
    so_no_brasil = "securitizadoras_e_bolsas"
    assert set(x.SETORES_DA_CVM) - {so_no_brasil} == set(x.SIC)
    assert list(x.SETORES) == [*x.SETORES_DA_CVM, "sem_setor"]


# ---- as contas: falta, vem zerada ou vem com valor ----


def test_o_estado_de_uma_conta() -> None:
    assert x.estado([10.0, 5.0]) == "valor" and x.estado([10.0, 0.0]) == "zero"
    assert x.estado([None, 5.0]) == "falta" and x.estado([0.0, None]) == "falta"


def _valores(**troca: float | None) -> dict[str, float | None]:
    base: dict[str, float | None] = {c: 10.0 for c in (*CODIGOS, "depreciacao", "caixa_operacional", "passivo_total")}
    return {**base, **troca}


def test_a_conta_usada_nos_dois_anos_falta_se_faltar_em_um_deles() -> None:
    t, t1 = _valores(), _valores(fornecedores=None, lucro_liquido=None, estoques=0.0)
    e = x.estados(t, t1, BRASIL)
    assert (e["fornecedores"], e["estoques"]) == ("falta", "zero")
    assert e["lucro_liquido"] == "valor"  # os sinais só usam o do próprio exercício
    assert set(e) == {c for c, _ in x.CONTAS[BRASIL]} and "passivo_total" not in e and "patrimonio_liquido" in e


def test_as_despesas_com_vendas_e_administrativas_sao_uma_conta_so() -> None:
    """No 10-K elas vêm juntas; o mapa congelado põe zero na segunda, e esse zero não é do documento."""
    junta = x.DESPESAS
    assert x.estados(_valores(despesas_vendas=-5.0, despesas_gerais_adm=0.0), _valores(), EUA)[junta] == "valor"
    zeradas = {"despesas_vendas": 0.0, "despesas_gerais_adm": 0.0}
    assert x.estados(_valores(**zeradas), _valores(), BRASIL)[junta] == "zero"
    assert x.estados(_valores(despesas_gerais_adm=None), _valores(), BRASIL)[junta] == "falta"


def test_as_contas_que_so_o_indice_usa_no_brasil_nao_entram_nos_eua() -> None:
    so_no_brasil = {"caixa_equivalentes", "aplicacoes_financeiras", "receitas_financeiras", "patrimonio_liquido"}
    do_brasil, dos_eua = ({c for c, _ in x.CONTAS[p]} for p in x.PAISES)
    assert do_brasil - dos_eua == so_no_brasil and dos_eua - do_brasil == {"passivo_total"}


class _Espia(dict[str, float]):
    """As contas de um ano, com um valor diferente em cada uma; anota as que são pedidas."""

    def __init__(self, soma: float) -> None:
        nomes = [*CODIGOS, "depreciacao", "caixa_operacional", "passivo_total"]
        super().__init__({n: soma + 10.0 * i for i, n in enumerate(nomes, 1)})
        self.pedidas: set[str] = set()

    def get(self, chave: str, sem: Any = None) -> Any:
        self.pedidas.add(chave)
        return super().get(chave, sem)

    def __getitem__(self, chave: str) -> float:
        self.pedidas.add(chave)
        return super().__getitem__(chave)


def _pedidas(conta_feita: Any) -> tuple[set[str], set[str]]:
    t, t1 = _Espia(1.0), _Espia(3.0)
    assert conta_feita(t, t1) is not None
    return t.pedidas, t1.pedidas


@pytest.mark.parametrize("pais", x.PAISES)
def test_a_lista_tem_cada_conta_que_os_sinais_e_o_indice_usam_e_os_anos_certos(pais: str) -> None:
    """Cada sinal roda de verdade com contas que anotam o que é pedido: a lista não pode esquecer nem inventar conta."""
    feitas = {
        x.MSCORE: lambda t, t1: mscore.calcula(t, t1).m.valor,
        x.PRAZO: lambda t, t1: dpo.variacao(t, t1).valor,
        x.JURO: lambda t, t1: juro_implicito.juro(t, t1).valor,
        x.LUCRO: lambda t, t1: lucro_sem_caixa.accruals(t, t1).valor,
        x.INDICE: lambda t, t1: indice_de_pesos.ingredientes(t, t1, 0.1, com_caixa=pais == BRASIL),
    }
    if pais == EUA:
        feitas[x.DIVIDA] = lambda t, _: estudo.alavancagem(t).valor
    usos: dict[str, set[str]] = {}
    dois_anos: set[str] = set()
    for sinal, feita in feitas.items():
        no_ano, antes = _pedidas(feita)
        usos[sinal], dois_anos = no_ano, dois_anos | antes
    if pais == BRASIL:  # a alavancagem do estudo 1 lê as duas contas pelo texto
        usos[x.DIVIDA] = {"ativo_total", "patrimonio_liquido"}
    separadas = {parte: junta for junta, partes in x.JUNTAS.items() for parte in partes}
    esperado = {c: {s for s, contas in usos.items() if c in {separadas.get(k, k) for k in contas}}
                for c in {separadas.get(k, k) for contas in usos.values() for k in contas}}  # fmt: skip
    assert {c: set(x.USOS[c]) for c, _ in x.CONTAS[pais]} == esperado
    assert {c for c, nos_dois in x.CONTAS[pais] if nos_dois} == {separadas.get(k, k) for k in dois_anos}


# ---- quem entra, quem fica de fora e por quê ----


def _linhas(n: int, primeiro: int, **troca: Any) -> list[dict[str, Any]]:
    base = {"exercicio": 2010, "setor": "comercio", "situacao": "entra", "financeira": False, "ativo_total": 5e6,
            "alavancagem": 0.5, "sem_ano_anterior": False, "com_as_contas": True,
            **{f"conta_{c}": "valor" for c, _ in x.CONTAS[BRASIL]}}  # fmt: skip
    return [{**base, "codigo": primeiro + i, **troca} for i in range(n)]


def _tabela(*grupos: list[dict[str, Any]]) -> pd.DataFrame:
    return pd.DataFrame([linha for g in grupos for linha in g])


def _sem_contas(n: int, primeiro: int, situacao: str, **troca: Any) -> list[dict[str, Any]]:
    return _linhas(n, primeiro, situacao=situacao, ativo_total=None, alavancagem=None, com_as_contas=False, **troca)


def _inventadas() -> pd.DataFrame:
    energia = {"setor": "energia_agua_e_gas"}
    return _tabela(
        _linhas(7, 1), _sem_contas(5, 20, "sem_receita"), _linhas(5, 30, situacao="nenhum_sinal"),
        _linhas(6, 50, **energia), _sem_contas(6, 60, "sem_versao", **energia),
        _linhas(7, 1, exercicio=2011), _linhas(6, 50, exercicio=2011, **energia),
        _linhas(2, 75, exercicio=2011, situacao="nenhum_sinal", **energia),
        _linhas(3, 70, exercicio=2010, situacao="nenhum_sinal", **energia),
        _linhas(3, 80, exercicio=2011, situacao="nenhum_sinal"),
    )  # fmt: skip


def test_quem_entra_e_quem_fica_de_fora_por_exercicio_e_por_setor() -> None:
    r = x.resume(_inventadas(), BRASIL)
    assert r["por_exercicio"] == [
        {"exercicio": 2010, "todas": 32, "entra": 13, "sem_versao": 6, "sem_receita": 5, "nenhum_sinal": 8},
        {"exercicio": 2011, "todas": 18, "entra": 13, "sem_versao": 0, "sem_receita": 0, "nenhum_sinal": 5},
    ]
    # 7 do comércio e 6 da energia entram nos dois exercícios: a empresa-ano conta duas vezes, a companhia, uma
    assert r["por_setor"] == [
        {"setor": "energia_agua_e_gas", "entra": 12, "companhias": 6, "sem_versao": 6, "sem_receita": 0,
         "nenhum_sinal": 5},
        {"setor": "comercio", "entra": 14, "companhias": 7, "sem_versao": 0, "sem_receita": 5, "nenhum_sinal": 8},
    ]  # fmt: skip
    assert r["total"] == {"todas": 50, "entra": 26, "companhias": 13, "sem_versao": 6, "sem_receita": 5,
                          "nenhum_sinal": 13}  # fmt: skip


def test_de_uma_a_quatro_sai_como_menos_de_5_e_nao_sai_pela_diferenca_do_total() -> None:
    t = _tabela(_linhas(7, 1), _linhas(6, 20, setor="energia_agua_e_gas"), _linhas(8, 40, setor="servicos"),
                _sem_contas(6, 60, "sem_receita"), _sem_contas(5, 70, "sem_receita", setor="energia_agua_e_gas"),
                _sem_contas(2, 80, "sem_receita", setor="servicos"))  # fmt: skip
    linhas = {s["setor"]: s["sem_receita"] for s in x.resume(t.assign(exercicio=2010), BRASIL)["por_setor"]}
    # 13 no total: com os 6 e os 5 à vista, os 2 sairiam pela conta; por isso o menor deles também é escondido
    assert linhas == {"comercio": 6, "energia_agua_e_gas": "oculto", "servicos": "menos de 5"}


def test_cinco_ou_mais_empresa_anos_de_menos_de_5_companhias_tambem_saem_escondidas() -> None:
    poucas = [_sem_contas(2, 60, "sem_receita", exercicio=a) for a in (2010, 2011, 2012)]  # 6, de 2 companhias
    cheias = [
        g
        for a in (2010, 2011, 2012)
        for g in (_linhas(7, 1, exercicio=a), _sem_contas(5, 70, "sem_receita", exercicio=a, setor="servicos"),
                  _sem_contas(8, 80, "sem_receita", exercicio=a, setor="energia_agua_e_gas"))
    ]  # fmt: skip
    r = x.resume(_tabela(*poucas, *cheias), BRASIL)
    assert {s["setor"]: s["sem_receita"] for s in r["por_setor"]} == {
        "energia_agua_e_gas": 24, "comercio": "oculto", "servicos": "oculto"}  # fmt: skip
    falta = _tabela(_linhas(7, 1), *[_linhas(1, 50, exercicio=a, conta_estoques="falta") for a in range(2010, 2016)])
    linhas = {c["conta"]: c["falta"] for c in x.contas_que_faltam(falta, BRASIL)["linhas"]}
    assert linhas["estoques"] == "oculto" and linhas["fornecedores"] == 0


def test_a_linha_que_mostra_o_total_nao_pode_ter_numero_escondido() -> None:
    t = _tabela(_linhas(7, 1), _sem_contas(3, 20, "sem_receita"))
    with pytest.raises(SystemExit, match="por exercício tem um número de 1 a 4"):
        x.resume(t, BRASIL)


def test_o_setor_em_que_entram_menos_de_5_companhias_e_somado_a_servicos() -> None:
    """Seis empresa-anos de duas companhias passariam pela máscara das contagens, e sairiam pela conta do total."""
    anos = range(2010, 2013)
    t = _tabela(*[_linhas(7, 1, exercicio=a, setor="servicos") + _linhas(2, 50, exercicio=a, setor="mineracao",
                                                                       ativo_total=8e9) for a in anos],
                _sem_contas(6, 60, "sem_receita", setor="mineracao"))  # fmt: skip
    r = x.resume(t, BRASIL)
    assert r["somados_a_servicos"] == ["mineracao"]
    assert [(s["setor"], s["entra"], s["companhias"], s["sem_receita"]) for s in r["por_setor"]] == [
        ("mineracao", None, None, 6), ("servicos", 27, 9, 0)]  # fmt: skip
    (celula,) = r["tamanho_e_divida"]["por_setor"]["celulas"]
    assert (celula["setor"], celula["companhias"], celula["empresa_anos"]) == ("servicos", 9, 27)
    assert r["total"]["entra"] == 27
    so_duas = _tabela(*[_linhas(7, 1, exercicio=a) + _linhas(2, 50, exercicio=a, setor="servicos") for a in anos])
    with pytest.raises(SystemExit, match="servicos: menos de 5 companhias"):
        x.resume(so_duas, BRASIL)
    assert x.resume(_inventadas(), BRASIL)["somados_a_servicos"] == []


# ---- o tamanho e a dívida ----


def test_a_mediana_e_os_quartis_do_ativo_em_milhoes_e_da_alavancagem() -> None:
    cinco = [
        {**linha, "ativo_total": a * 1e6, "alavancagem": a / 10}
        for linha, a in zip(_linhas(5, 1), (5, 1, 4, 2, 3), strict=True)
    ]
    r = x.resume(_tabela(cinco, _linhas(5, 20, exercicio=2011, alavancagem=None)), BRASIL)["tamanho_e_divida"]
    assert r["por_exercicio"]["celulas"] == [
        {"exercicio": 2010, "companhias": 5, "empresa_anos": 5, "ativo_q1": 2.0, "ativo_mediana": 3.0, "ativo_q3": 4.0,
         "alavancagem_q1": 0.2, "alavancagem_mediana": 0.3, "alavancagem_q3": 0.4},
        {"exercicio": 2011, "companhias": 5, "empresa_anos": 5, "ativo_q1": 5.0, "ativo_mediana": 5.0, "ativo_q3": 5.0,
         "alavancagem_q1": None, "alavancagem_mediana": None, "alavancagem_q3": None},
    ]  # fmt: skip
    so_uma, tambem = r["todas"]["celulas"]  # quantas não têm o número, só no total: nas outras, sairia pela conta
    assert [(c["empresa_anos"], c["sem_ativo"], c["sem_alavancagem"]) for c in (so_uma, tambem)] == [(10, 0, 5)] * 2


def test_os_numeros_saem_com_as_casas_que_a_pagina_mostra() -> None:
    """Arredondar duas vezes mudaria o número: 0,64848 viraria 0,6485 e depois 64,9%."""
    t = _tabela(_linhas(7, 1, alavancagem=0.64848, ativo_total=1_234_649_000.0))
    (c,) = x.resume(t, BRASIL)["tamanho_e_divida"]["por_exercicio"]["celulas"]
    assert (c["alavancagem_mediana"], c["ativo_mediana"]) == (0.648, 1234.6)


def test_o_tamanho_por_exercicio_e_so_das_nao_financeiras_que_entram() -> None:
    """O balanço de um banco é outro: ele aparece na linha do setor dele, e não na do exercício."""
    banco = _linhas(6, 60, setor="bancos_seguros_e_credito", financeira=True, ativo_total=9e9, alavancagem=0.9)
    fora = _linhas(5, 80, situacao="nenhum_sinal", ativo_total=7e9)
    r = x.resume(_tabela(_linhas(5, 1), banco, fora), BRASIL)["tamanho_e_divida"]
    (ano,) = r["por_exercicio"]["celulas"]
    assert (ano["empresa_anos"], ano["ativo_q3"]) == (5, 5.0)
    setores = {c["setor"]: c["ativo_mediana"] for c in r["por_setor"]["celulas"]}
    assert setores == {"comercio": 5.0, "bancos_seguros_e_credito": 9000.0}
    assert [(c["grupo"], c["empresa_anos"]) for c in r["todas"]["celulas"]] == [("nao_financeiras", 5), ("todas", 11)]


# ---- as contas que faltam ----


def test_quantas_vezes_falta_e_quantas_vem_zerada_cada_conta() -> None:
    t = _tabela(_linhas(20, 1), _linhas(6, 30, conta_depreciacao="falta"), _linhas(3, 40, conta_depreciacao="zero"),
                _linhas(7, 50, situacao="nenhum_sinal", conta_estoques="zero", sem_ano_anterior=True),
                _linhas(9, 60, com_as_contas=False), _sem_contas(5, 80, "sem_receita"))  # fmt: skip
    r = x.resume(t, BRASIL)["contas"]
    assert (r["base"], r["sem_ano_anterior"]) == (36, 7)  # entre as que têm as contas lidas, entrem ou não
    linhas = {c["conta"]: (c["falta"], c["zero"]) for c in r["linhas"]}
    assert linhas["depreciacao"] == (6, "menos de 5") and linhas["estoques"] == (0, 7)
    assert linhas["ativo_total"] == (0, 0) and list(linhas) == [c for c, _ in x.CONTAS[BRASIL]]
    (juros,) = (c for c in r["linhas"] if c["conta"] == "despesas_financeiras")
    assert (juros["nos_dois_anos"], juros["usada_por"]) == (False, ["juro", "indice"])
    assert "financeiras" not in r


def test_a_falta_de_1_a_4_vezes_nao_sai_pela_conta_das_que_nao_trazem_o_ano_anterior() -> None:
    """Sem o ano anterior, falta toda conta que os sinais usam nos dois anos: o que passa disso é a falta da conta."""
    sem = _linhas(
        6, 1, sem_ano_anterior=True, **{f"conta_{c}": "falta" for c, nos_dois in x.CONTAS[BRASIL] if nos_dois}
    )
    t = _tabela(sem, _linhas(20, 10), _linhas(1, 40, conta_estoques="falta"), _linhas(5, 50, conta_depreciacao="falta"),
                _linhas(5, 60, conta_lucro_liquido="falta"))  # fmt: skip
    r = x.contas_que_faltam(t, BRASIL)
    falta = {c["conta"]: c["falta"] for c in r["linhas"]}
    assert r["sem_ano_anterior"] == 6 and (falta["ativo_total"], falta["estoques"], falta["depreciacao"]) == (
        6,
        "oculto",
        11,
    )
    assert falta["lucro_liquido"] == 5  # só usada no exercício: não tem relação com o ano anterior
    poucas = _tabela(sem[:3], _linhas(20, 10), _linhas(3, 40, conta_estoques="falta"))
    r = x.contas_que_faltam(poucas, BRASIL)
    assert (r["sem_ano_anterior"], {c["conta"]: c["falta"] for c in r["linhas"]}["estoques"]) == ("menos de 5", 6)


def test_o_sinal_das_financeiras_do_brasil_usa_duas_linhas_da_dre() -> None:
    """Elas têm outro plano de contas: o sinal delas acha as linhas pelo texto."""
    banco = {"financeira": True, "com_as_contas": False, "falta_outras_receitas": False,
             "falta_antes_dos_tributos": False}  # fmt: skip
    t = _tabela(_linhas(7, 1), _linhas(9, 20, **banco), _linhas(6, 40, **{**banco, "falta_outras_receitas": True}))
    assert x.contas_que_faltam(t, BRASIL)["financeiras"] == {
        "base": 15, "falta_outras_receitas": 6, "falta_antes_dos_tributos": 0}  # fmt: skip


# ---- a leitura, só pelas reservas ----


def _conta(dem: str, codigo: str, valor: float, ordem: str = "ÚLTIMO", ds: str = "x") -> dict[str, Any]:
    return {"demonstracao": dem, "ordem": ordem, "cd_conta": codigo, "ds_conta": ds, "valor": valor}


def _do_balanco(codigo: str, dt: str, **troca: float | None) -> list[dict[str, Any]]:
    """As contas de uma empresa-ano nos dois anos, com 100 em cada uma; None tira a linha. O patrimônio líquido é
    achado pelo texto, como no estudo."""
    linhas = []
    for ordem in ("ÚLTIMO", "PENÚLTIMO"):
        for nome, (dem, cd) in CODIGOS.items():
            valor = troca.get(nome, 100.0)
            if valor is not None:
                ds = "Patrimônio Líquido Consolidado" if nome == "patrimonio_liquido" else "x"
                linhas.append(_conta("DFC_MI" if dem == "DFC" else dem, cd, valor, ordem, ds))
        linhas.append(_conta("DFC_MI", "6.01.01.02", 7.0, ordem, "Depreciação e amortização"))
    return [{**linha, "cd_cvm": codigo, "dt_refer": dt} for linha in linhas]


def _brasil(monkeypatch: pytest.MonkeyPatch) -> dict[str, Any]:
    """Uma base inventada: duas não financeiras e um banco com contas, uma sem versão da época e uma sem receita."""
    chave = {"exercicio": 2012, "dt_refer": "2012-12-31"}
    s = pd.DataFrame([
        {**chave, "cd_cvm": "1", "amostra": "nao_financeira", "plano": "nao_financeiro", "avaliada": True,
         "alavancagem": 0.0},
        {**chave, "cd_cvm": "2", "amostra": "nao_financeira", "plano": "nao_financeiro", "avaliada": False,
         "alavancagem": 0.0},
        {**chave, "cd_cvm": "3", "amostra": "financeira", "plano": "banco", "avaliada": True, "alavancagem": 0.9},
        {**chave, "cd_cvm": "4", "amostra": "fora_sem_versao_da_epoca", "plano": None, "avaliada": False,
         "alavancagem": None},
        {**chave, "cd_cvm": "5", "amostra": "fora_sem_receita", "plano": "nao_financeiro", "avaliada": False,
         "alavancagem": None},
    ]).assign(em_alerta=True, alerta_dpo=True, mscore=9.0)  # fmt: skip
    setores = pd.DataFrame([
        {**chave, "cd_cvm": c, "setor": nome, "dt_receb": "2013-03-01"}
        for c, nome in (("1", "Alimentos"), ("2", "Telecomunicações"), ("3", "Bancos"), ("4", None), ("5", "Educação"))
    ])  # fmt: skip
    do_banco = [_conta("BPA", "1", 900.0), _conta("BPP", "2.08", 90.0, ds="Patrimônio Líquido Consolidado"),
                _conta("DRE", "3.05", 4.0, ds="Resultado antes dos Tributos sobre o Lucro")]  # fmt: skip
    contas = pd.DataFrame(
        _do_balanco("1", "2012-12-31", fornecedores=None, estoques=0.0)
        + _do_balanco("2", "2012-12-31", ativo_total=100.0)
        + [{**linha, "cd_cvm": "3", "dt_refer": "2012-12-31"} for linha in do_banco]
    )
    pedidos: dict[str, Any] = {"contas": []}

    def le_contas(ano: int, empresa_anos: pd.DataFrame) -> pd.DataFrame:
        pedidos["contas"].append((ano, sorted(empresa_anos.cd_cvm)))
        return contas

    monkeypatch.setattr(reserva_br, "le_sinais_do_estudo_1", lambda: s)
    monkeypatch.setattr(reserva_br, "le_empresa_ano", lambda: setores)
    monkeypatch.setattr(reserva_br, "le_contas", le_contas)
    return pedidos


def test_as_linhas_do_brasil(monkeypatch: pytest.MonkeyPatch) -> None:
    pedidos = _brasil(monkeypatch)
    t = x.do_brasil(processos=1)
    assert pedidos["contas"] == [(2012, ["1", "2", "3"])]  # as que ficam de fora não têm as contas lidas
    assert t.situacao.tolist() == ["entra", "nenhum_sinal", "entra", "sem_versao", "sem_receita"]
    assert t.setor.tolist() == ["alimentos_bebidas_e_roupas", "telecomunicacoes", "bancos_seguros_e_credito",
                                "sem_setor", "servicos"]  # fmt: skip
    assert t.financeira.tolist() == [False, False, True, False, False]
    assert t.com_as_contas.tolist() == [True, True, False, False, False]
    assert t.ativo_total.tolist()[:3] == [100.0, 100.0, 900.0] and t.ativo_total.isna().tolist()[3:] == [True, True]
    assert t.conta_fornecedores.tolist()[:2] == ["falta", "valor"] and t.conta_estoques.tolist()[0] == "zero"
    assert t.conta_depreciacao.tolist()[:2] == ["valor", "valor"] and not t.sem_ano_anterior.any()
    assert t.falta_outras_receitas.tolist() == [None, None, True, None, None]
    assert t.falta_antes_dos_tributos.tolist() == [None, None, False, None, None]
    assert not [c for c in t.columns if "alerta" in c or c == "mscore"]


def test_a_alavancagem_do_estudo_confere_a_leitura_das_contas(monkeypatch: pytest.MonkeyPatch) -> None:
    _brasil(monkeypatch)
    s = reserva_br.le_sinais_do_estudo_1()
    monkeypatch.setattr(reserva_br, "le_sinais_do_estudo_1", lambda: s.assign(alavancagem=0.3 + 0 * s.alavancagem))
    with pytest.raises(SystemExit, match="Brasil: a alavancagem de 3 empresa-anos"):
        x.do_brasil(processos=1)


def _eua(monkeypatch: pytest.MonkeyPatch, **troca: Any) -> dict[str, Any]:
    linha = {"exercicio": 2013, "cik": 7, "sic": 2834.0, "amostra": "nao_financeira", "avaliada": True,
             "versao": "a-13-1", "periodo": 20131231.0, "data_anterior": 20121231.0, "alavancagem": 0.4}  # fmt: skip
    fora = {**linha, "cik": 8, "amostra": "fora_sem_versao_publica", "avaliada": False, "versao": None, "sic": None,
            "data_anterior": None, "alavancagem": None}  # fmt: skip
    spac = {**linha, "cik": 9, "amostra": "fora_spac", "avaliada": False, "versao": "b-13-1", "sic": 6770.0,
            "alavancagem": None}  # fmt: skip
    num = pd.DataFrame(_do_10k("a-13-1", "20121231") + _do_10k("a-13-1", "20131231")
                       + [{**_do_10k("a-13-1", "20131231")[0], "tag": "Liabilities", "value": "400"}])  # fmt: skip
    pedidos: dict[str, Any] = {"trimestres": []}

    def le_tabela(colunas: list[str]) -> pd.DataFrame:
        pedidos["colunas"] = colunas
        return pd.DataFrame([{**linha, **troca}, fora, spac])[colunas]

    def le_tags(tags: Any, entregas: set[str], escolhidos: list[str]) -> pd.DataFrame:
        pedidos["trimestres"] += escolhidos
        pedidos.update(tags=set(tags), entregas=entregas)
        return num if escolhidos == [reserva.TRIMESTRES[12]] else num.iloc[:0]

    monkeypatch.setattr(reserva, "le_tabela", le_tabela)
    monkeypatch.setattr(reserva, "le_tags", le_tags)
    return pedidos


def test_as_linhas_dos_eua(monkeypatch: pytest.MonkeyPatch) -> None:
    pedidos = _eua(monkeypatch)
    t = x.dos_eua(processos=1)
    assert t.situacao.tolist() == ["entra", "sem_versao", "spac"]
    assert t.setor.tolist() == ["remedios_e_higiene", "sem_setor", "bancos_seguros_e_credito"]
    assert pedidos["entregas"] == {"a-13-1"} and mapa.TAGS_DO_MAPA < pedidos["tags"]
    assert pedidos["trimestres"] == [q for q in reserva.TRIMESTRES if q >= "2011q1"]
    assert t.ativo_total.tolist()[0] == 1000.0 and t.com_as_contas.tolist() == [True, False, False]
    assert t.conta_passivo_total.tolist()[0] == "valor" and t.conta_imobilizado.tolist()[0] == "falta"
    assert t.conta_lucro_liquido.tolist()[0] == "zero"  # veio no documento, com o valor zero
    assert not set(pedidos["colunas"]) & {"positiva", "em_alerta", "em_alerta_v2", "escore"}


def test_a_entrega_que_nao_foi_lida_para_tudo(monkeypatch: pytest.MonkeyPatch) -> None:
    """Um 10-K fora dos trimestres lidos pareceria uma companhia sem nenhuma conta."""
    _eua(monkeypatch, versao="outra")
    with pytest.raises(SystemExit, match="EUA: 1 versão"):
        x.dos_eua(processos=1)


def test_nos_eua_a_alavancagem_tambem_confere_a_leitura(monkeypatch: pytest.MonkeyPatch) -> None:
    _eua(monkeypatch, alavancagem=0.7)
    with pytest.raises(SystemExit, match="EUA: a alavancagem de 1 empresa-ano"):
        x.dos_eua(processos=1)


def test_nada_de_correcao_caso_alerta_ou_indice_e_lido() -> None:
    proibido = ("alerta", "positiva", "escore", "mscore", "dpo", "juro", "benford", "republic", "indice")
    colunas = [*x.COLUNAS_DO_BRASIL, *x.COLUNAS_DOS_EUA]
    assert [c for c in colunas if any(p in c.lower() for p in proibido)] == []
    arvore = ast.parse((RAIZ / "chiocca/laboratorio/amostra_do_artigo.py").read_text(encoding="utf-8"))
    atributos = {n.attr for n in ast.walk(arvore) if isinstance(n, ast.Attribute)}
    assert not atributos & {"le_acontecimentos", "le_aprendizado", "le_republicacoes", "le_indice_congelado",
                            "le_alertas_do_v2", "entregas_8k", "datas_dos_8k_com_4_02"}  # fmt: skip
    usos = [k.arg for n in ast.walk(arvore) if isinstance(n, ast.Call) for k in n.keywords]
    assert "usa_desfecho" not in usos  # sem ele, a reserva recusa a coluna do desfecho


# ---- o comando inteiro, com companhias inventadas ----


def test_o_comando_grava_as_duas_tabelas_fora_do_git_e_o_resultado_so_com_agregados(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    eua = _inventadas().assign(exercicio=lambda t: t.exercicio + 1, **{"conta_passivo_total": "valor"})
    monkeypatch.setattr(x, "do_brasil", _inventadas)
    monkeypatch.setattr(x, "dos_eua", lambda: eua)
    monkeypatch.setattr(x, "_commit", lambda: "a" * 40)
    monkeypatch.setattr(x, "_entradas", dict)
    destino = tmp_path / "docs" / "amostra.json"
    x.roda(destino, permitidos=(tmp_path / "docs",), intermediarias=tmp_path / "resultados")
    r = json.loads(destino.read_text(encoding="utf-8"))
    assert saida.problemas(r) == [] and list(r["paises"]) == [BRASIL, EUA]
    for pais in x.PAISES:
        guardada = r["execucao"]["tabelas"][pais]
        arquivo = tmp_path / "resultados" / guardada["arquivo"]
        assert guardada["sha256"] == x.procedencia.sha256(arquivo) and guardada["linhas"] == len(pd.read_csv(arquivo))
    assert r["paises"][EUA]["por_exercicio"][0]["exercicio"] == 2011
    with pytest.raises(SystemExit, match="já existe"):
        x.roda(destino, permitidos=(tmp_path / "docs",), intermediarias=tmp_path / "resultados")
