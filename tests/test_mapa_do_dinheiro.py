"""Mapa do dinheiro (mudança 5): as regras de `docs/mapa-do-dinheiro-regras.md`, conferidas com exemplos feitos à mão,
o nome da época (do FCA, nunca o do cadastro), o lacre e a conferência das fontes. Só dados sintéticos."""

from __future__ import annotations

import csv
import hashlib
import json
import os
import zipfile
from pathlib import Path
from types import SimpleNamespace
from typing import cast

import pandas as pd
import pytest

from chiocca.cvm import Fontes
from chiocca.v2 import armazem
from chiocca.v2 import mapa_do_dinheiro as m
from chiocca.v2.lacre import ExercicioLacrado
from tests import fixtures_cvm as fx


def _dfc(*linhas: tuple[str, str, float]) -> pd.DataFrame:
    return pd.DataFrame(linhas, columns=["cd_conta", "ds_conta", "valor"])


def _faixas(r: dict) -> dict[tuple[str, str], float]:
    return {(f["classe"], f["lado"]): f["valor"] for f in r["faixas"]}


# ---- as regras de texto (seção 3) ----


@pytest.mark.parametrize(
    ("cd", "texto", "valor", "classe"),
    [
        ("6.02.01", "Aquisição de Imobilizado", -1, "investimento"),
        ("6.02.01", "Adições ao intangível", -1, "investimento"),
        ("6.02.01", "Pagamento por aquisição de ativo biológico", -1, "investimento"),
        ("6.02.01", "Imobilizado", -1, "investimento"),  # o termo do ativo sozinho (emenda de 09/12/2026)
        ("6.02.01", "Em intangível", -1, "investimento"),
        ("6.02.01", "Aquisição de ativos intangíveis", -1, "investimento"),  # o plural
        ("6.02.01", "Aplicação em imobilizado", -1, "investimento"),  # o ativo tira a linha das aplicações
        ("6.02.01", "Venda de imobilizado", 1, "venda_ativos"),
        ("6.02.01", "Alienação de participação em controlada", 1, "venda_ativos"),
        ("6.02.01", "Aquisição de controlada, líquida do caixa adquirido", -1, "aquisicoes"),
        ("6.02.01", "Aumento de capital em controladas", -1, "aquisicoes"),
        ("6.02.01", "AFAC em controladas", -1, "aquisicoes"),
        ("6.02.01", "Baixa de imobilizado", 1, "outros_investimento"),
        ("6.02.01", "Aplicações financeiras", -1, "aplicacoes_financeiras"),
        ("6.02.01", "Resgate de aplicações financeiras", 1, "aplicacoes_financeiras"),
        ("6.02.01", "Aquisição de títulos e valores mobiliários", -1, "aplicacoes_financeiras"),
        ("6.02.01", "Venda de aplicações financeiras", 1, "aplicacoes_financeiras"),
        ("6.02.01", "Aplicações em fundos de investimento", 1, "aplicacoes_financeiras"),  # pelo líquido, sem oposto
        ("6.02.01", "Aquisição de participação em controlada", 1, "outros_investimento"),  # sinal oposto
        ("6.02.01", "Aquisição de imobilizado", 1, "outros_investimento"),  # sinal oposto
        ("6.02.01", "Venda de imobilizado", -1, "outros_investimento"),  # sinal oposto
        ("6.02.01", "Aquisição de controlada", 0, "aquisicoes"),  # valor zero fica na classe do texto
        ("6.02.01", "Aquisições de controladas, líquido do caixa adquirido", -1, "aquisicoes"),  # o plural
        ("6.02.01", "Valor pago pelas aquisições de controladas", -1, "aquisicoes"),
        ("6.02.01", "Dividendos recebidos", 1, "outros_investimento"),
        ("6.03.01", "Aquisição de ações em tesouraria", -1, "recompra"),
        ("6.03.01", "Alienação de ações em tesouraria", 1, "outros_financiamento"),
        ("6.03.01", "Dividendos pagos", -1, "dividendos_jcp"),
        ("6.03.01", "Juros sobre o Capital Próprio pagos", -1, "dividendos_jcp"),
        ("6.03.01", "Dividendos recebidos", 1, "outros_financiamento"),
        ("6.03.01", "Dividendos pagos", 1, "outros_financiamento"),  # sinal oposto
        ("6.03.01", "Custos na emissão de ações", -1, "outros_financiamento"),  # sinal oposto
        ("6.03.01", "Recompra de ações", 1, "outros_financiamento"),  # sinal oposto
        ("6.03.01", "Aumento de capital", 1, "emissao_acoes"),
        ("6.03.01", "Adiantamento para futuro aumento de capital", 1, "emissao_acoes"),
        ("6.03.01", "Captação de empréstimos e financiamentos", 1, "divida_nova"),
        ("6.03.01", "Emissão de debêntures", 1, "divida_nova"),
        ("6.03.01", "Amortização de empréstimos", -1, "pagamento_divida"),
        ("6.03.01", "Pagamento de juros sobre empréstimos", -1, "pagamento_divida"),
        ("6.03.01", "Pagamento de arrendamento", -1, "pagamento_divida"),
        ("6.03.01", "Empréstimos e financiamentos", 1, "divida_nova"),
        ("6.03.01", "Empréstimos e financiamentos", -1, "pagamento_divida"),
        ("6.03.01", "Captações", 1, "divida_nova"),  # emenda de 09/12/2026
        ("6.03.01", "Captacoes líquidas", -1, "pagamento_divida"),
        ("6.03.01", "Amortização", -1, "pagamento_divida"),
        ("6.03.01", "Pagamento de principal", -1, "pagamento_divida"),
        ("6.03.01", "Partes relacionadas", 1, "outros_financiamento"),
    ],
)
def test_regras_de_texto_na_ordem_do_documento(cd: str, texto: str, valor: float, classe: str) -> None:
    assert m.classe_da_linha(cd, texto, valor) == classe


def test_norm_tira_acento_maiusculas_e_espacos() -> None:
    assert m.norm("  Aquisição   de\tIMOBILIZADO ") == "aquisicao de imobilizado"


# ---- os exemplos feitos à mão (seções 3 e 4) ----


def test_exemplo_1_industria_metodo_indireto_consolidado() -> None:
    dfc = _dfc(
        ("6.01", "Caixa Líquido Atividades Operacionais", 1000),
        ("6.01.01", "Caixa Gerado nas Operações", 1200),  # abaixo de 6.01: não entra
        ("6.02", "Caixa Líquido Atividades de Investimento", -600),
        ("6.02.01", "Aquisição de imobilizado", -500),
        ("6.02.02", "Venda de imobilizado", 50),
        ("6.02.03", "Aquisição de controlada, líquida do caixa adquirido", -150),
        ("6.02.03.01", "detalhe da aquisição", -150),  # neta: não é somada de novo
        ("6.03", "Caixa Líquido Atividades de Financiamento", -300),
        ("6.03.01", "Captação de empréstimos e financiamentos", 400),
        ("6.03.02", "Amortização de empréstimos", -350),
        ("6.03.03", "Dividendos pagos", -200),
        ("6.03.04", "Juros sobre capital próprio pagos", -100),
        ("6.03.05", "Recompra de ações", -50),
        ("6.04", "Variação Cambial s/ Caixa e Equivalentes", 0),
        ("6.05", "Aumento (Redução) de Caixa e Equivalentes", 100),
    )
    r = m.calcula(dfc, (600, 500))
    assert _faixas(r) == {
        ("operacoes", "fonte"): 1000, ("divida_nova", "fonte"): 400, ("venda_ativos", "fonte"): 50,
        ("investimento", "uso"): 500, ("aquisicoes", "uso"): 150, ("pagamento_divida", "uso"): 350,
        ("dividendos_jcp", "uso"): 300, ("recompra", "uso"): 50, ("variacao_caixa", "uso"): 100,
    }  # fmt: skip
    assert r["caixa_do_ano"] == 1450 and r["fecha_fontes_e_usos"]
    d = r["destaques"]
    assert (d["gerado_nas_operacoes"], d["captado_de_terceiros"], d["devolvido_aos_acionistas"]) == (1000, 400, 350)
    assert d["variacao_do_caixa"] == {"variacao_dfc": 100, "variacao_balanco": 100, "diferenca": 0, "fecha": True}
    assert [f["lado"] for f in r["faixas"]] == ["fonte"] * 3 + ["uso"] * 6  # fontes antes dos usos


def test_exemplo_2_holding_individual_com_aporte_em_controlada_e_outros_dos_dois_lados() -> None:
    dfc = _dfc(
        ("6.01", "Caixa Líquido Atividades Operacionais", -20),
        ("6.02", "Caixa Líquido Atividades de Investimento", -300),
        ("6.02.01", "Aumento de capital em controladas", -250),
        ("6.02.02", "Dividendos recebidos", 80),
        ("6.02.03", "Depósitos judiciais", -130),
        ("6.03", "Caixa Líquido Atividades de Financiamento", 330),
        ("6.03.01", "Aumento de capital", 200),
        ("6.03.02", "Emissão de debêntures", 300),
        ("6.03.03", "Juros sobre o capital próprio pagos", -120),
        ("6.03.04", "Pagamento de arrendamento", -50),
        ("6.05", "Aumento (Redução) de Caixa e Equivalentes", 10),
    )
    r = m.calcula(dfc, (50, 40))
    assert _faixas(r) == {
        ("emissao_acoes", "fonte"): 200, ("divida_nova", "fonte"): 300, ("outros_investimento", "fonte"): 80,
        ("operacoes", "uso"): 20, ("pagamento_divida", "uso"): 50, ("dividendos_jcp", "uso"): 120,
        ("aquisicoes", "uso"): 250, ("outros_investimento", "uso"): 130, ("variacao_caixa", "uso"): 10,
    }  # fmt: skip
    assert r["caixa_do_ano"] == 580
    d = r["destaques"]
    assert (d["gerado_nas_operacoes"], d["captado_de_terceiros"], d["devolvido_aos_acionistas"]) == (-20, 500, 120)
    assert d["variacao_do_caixa"]["fecha"] is True
    assert r["por_classe"]["outros_investimento"] == -50  # 80 - 130, o valor líquido da minibarra


def test_exemplo_3_metodo_direto_com_variacao_cambial_e_divida_so_pelo_sinal() -> None:
    dfc = _dfc(
        ("6.01", "Caixa Líquido Atividades Operacionais", 500),
        ("6.01.01", "Recebimentos de clientes", 2000),
        ("6.01.02", "Pagamentos a fornecedores", -1500),
        ("6.02", "Caixa Líquido Atividades de Investimento", -200),
        ("6.02.01", "Adições ao intangível", -200),
        ("6.03", "Caixa Líquido Atividades de Financiamento", -100),
        ("6.03.01", "Empréstimos e financiamentos", -100),
        ("6.04", "Variação Cambial s/ Caixa e Equivalentes", 30),
        ("6.05", "Aumento (Redução) de Caixa e Equivalentes", 230),
    )
    r = m.calcula(dfc, (1000, 770))
    assert _faixas(r) == {
        ("operacoes", "fonte"): 500, ("variacao_cambial", "fonte"): 30,
        ("investimento", "uso"): 200, ("pagamento_divida", "uso"): 100, ("variacao_caixa", "uso"): 230,
    }  # fmt: skip
    assert r["caixa_do_ano"] == 530 and r["destaques"]["variacao_do_caixa"]["fecha"] is True


def test_exemplo_4_diferencas_entre_total_e_linhas_secao_sem_linhas_e_dentro_da_dfc_sem_balanco() -> None:
    dfc = _dfc(
        ("6.01", "Caixa Líquido Atividades Operacionais", 100),
        ("6.02", "Caixa Líquido Atividades de Investimento", -80),
        ("6.02.01", "Aquisição de imobilizado", -50),
        ("6.03", "Caixa Líquido Atividades de Financiamento", -10),
        ("6.05", "Aumento (Redução) de Caixa e Equivalentes", 15),
    )
    r = m.calcula(dfc, None)
    assert _faixas(r) == {
        ("operacoes", "fonte"): 100, ("diferenca_dfc", "fonte"): 5,
        ("investimento", "uso"): 50, ("outros_investimento", "uso"): 30, ("outros_financiamento", "uso"): 10,
        ("variacao_caixa", "uso"): 15,
    }  # fmt: skip
    textos = {x["ds_conta"] for x in r["linhas"]}
    assert m.DESCRICAO_DIFERENCA_SECAO in textos  # a diferença de 30 no investimento, com o rótulo
    assert "Caixa Líquido Atividades de Financiamento" in textos  # a seção sem linhas vai inteira para "outros"
    assert "diferença dentro da DFC" in textos
    assert r["caixa_do_ano"] == 105
    assert r["destaques"]["variacao_do_caixa"] == {"variacao_dfc": 15, "variacao_balanco": None, "diferenca": None,
                                                   "fecha": None}  # fmt: skip


def test_exemplo_5_reducao_de_caixa_e_conferencia_com_o_balanco_que_nao_fecha() -> None:
    dfc = _dfc(
        ("6.01", "Caixa Líquido Atividades Operacionais", -40),
        ("6.02", "Caixa Líquido Atividades de Investimento", 0),
        ("6.03", "Caixa Líquido Atividades de Financiamento", 10),
        ("6.03.01", "Partes relacionadas", 10),
        ("6.05", "Aumento (Redução) de Caixa e Equivalentes", -30),
    )
    r = m.calcula(dfc, (70, 110))
    assert _faixas(r) == {("outros_financiamento", "fonte"): 10, ("variacao_caixa", "fonte"): 30,
                          ("operacoes", "uso"): 40}  # fmt: skip
    assert r["destaques"]["variacao_do_caixa"] == {"variacao_dfc": -30, "variacao_balanco": -40, "diferenca": 10,
                                                   "fecha": False}  # fmt: skip


def test_exemplo_6_sem_6_05_a_variacao_e_a_soma_das_atividades() -> None:
    dfc = _dfc(
        ("6.01", "Caixa Líquido Atividades Operacionais", 70),
        ("6.02", "Caixa Líquido Atividades de Investimento", -20),
        ("6.02.01", "Compra de imobilizado", -20),
    )
    r = m.calcula(dfc, (150, 100))
    assert _faixas(r) == {("operacoes", "fonte"): 70, ("investimento", "uso"): 20, ("variacao_caixa", "uso"): 50}
    assert r["destaques"]["variacao_do_caixa"]["fecha"] is True


def test_exemplo_7_linhas_repetidas_iguais_contam_uma_vez() -> None:
    linhas = [
        ("6.01", "Caixa Líquido Atividades Operacionais", 70),
        ("6.02", "Caixa Líquido Atividades de Investimento", -20),
        ("6.02.01", "Compra de imobilizado", -20),
        ("6.03", "Caixa Líquido Atividades de Financiamento", -10),
        ("6.03.01", "Dividendos pagos", -10),
        ("6.05", "Aumento (Redução) de Caixa e Equivalentes", 40),
    ]
    r = m.calcula(_dfc(*linhas, *linhas[1:3], linhas[4]), (140, 100))  # o arquivo repete três linhas iguais
    assert r["linhas_repetidas_contadas_uma_vez"] == 3
    assert _faixas(r) == {("operacoes", "fonte"): 70, ("investimento", "uso"): 20, ("dividendos_jcp", "uso"): 10,
                          ("variacao_caixa", "uso"): 40}  # fmt: skip
    assert r["caixa_do_ano"] == 70 and r["fecha_fontes_e_usos"]
    assert not any(x["ds_conta"] == m.DESCRICAO_DIFERENCA_SECAO for x in r["linhas"])  # sem soma em dobro
    assert m.calcula(_dfc(*linhas), (140, 100))["linhas_repetidas_contadas_uma_vez"] == 0


def test_exemplo_8_a_mesma_conta_com_valor_ou_descricao_diferente_fica_sem_mapa() -> None:
    base = [("6.01", "Caixa Líquido Atividades Operacionais", 70), ("6.03.01", "Dividendos pagos", -10)]
    with pytest.raises(m.ContaRepetida):
        m.calcula(_dfc(*base, ("6.03.01", "Dividendos pagos", -12)), None)
    with pytest.raises(m.ContaRepetida):
        m.calcula(_dfc(*base, ("6.03.01", "Juros sobre capital próprio pagos", -10)), None)


def test_exemplo_9_aquisicao_positiva_vai_para_outras_entradas_do_investimento() -> None:
    dfc = _dfc(
        ("6.01", "Caixa Líquido Atividades Operacionais", 100),
        ("6.02", "Caixa Líquido Atividades de Investimento", -150),
        ("6.02.01", "Aquisição de imobilizado", -200),
        ("6.02.02", "Aquisição de participação em controlada", 50),  # o texto diz aquisição, o sinal diz entrada
        ("6.05", "Aumento (Redução) de Caixa e Equivalentes", -50),
    )
    r = m.calcula(dfc, (100, 150))
    assert _faixas(r) == {
        ("operacoes", "fonte"): 100, ("outros_investimento", "fonte"): 50, ("variacao_caixa", "fonte"): 50,
        ("investimento", "uso"): 200,
    }  # fmt: skip
    assert r["caixa_do_ano"] == 200 and r["fecha_fontes_e_usos"]
    linha = next(x for x in r["linhas"] if x["cd_conta"] == "6.02.02")
    assert linha == {"classe": "outros_investimento", "cd_conta": "6.02.02",
                     "ds_conta": "Aquisição de participação em controlada", "valor": 50,
                     "classe_pelo_texto": "aquisicoes", "lado": "fonte"}  # fmt: skip
    assert r["por_classe"]["aquisicoes"] == 0  # a faixa de aquisições não recebe nada
    assert not any("classe_pelo_texto" in x for x in r["linhas"] if x["cd_conta"] != "6.02.02")
    assert r["destaques"]["variacao_do_caixa"]["fecha"] is True


def test_exemplo_10_aplicacoes_financeiras_e_resgates_pelo_valor_liquido() -> None:
    linhas = [
        ("6.01", "Caixa Líquido Atividades Operacionais", 300),
        ("6.02", "Caixa Líquido Atividades de Investimento", -100),
        ("6.02.01", "Aplicações financeiras", -1000),
        ("6.02.02", "Resgate de aplicações financeiras", 950),
        ("6.02.03", "Aquisição de imobilizado", -50),
        ("6.03", "Caixa Líquido Atividades de Financiamento", -100),
        ("6.03.01", "Dividendos pagos", -100),
        ("6.05", "Aumento (Redução) de Caixa e Equivalentes", 100),
    ]
    r = m.calcula(_dfc(*linhas), (400, 300))
    assert _faixas(r) == {
        ("operacoes", "fonte"): 300,
        ("investimento", "uso"): 50, ("aplicacoes_financeiras", "uso"): 50, ("dividendos_jcp", "uso"): 100,
        ("variacao_caixa", "uso"): 100,
    }  # fmt: skip
    assert r["caixa_do_ano"] == 300 and r["fecha_fontes_e_usos"]  # pelo bruto seriam 1.250
    aplic = [(x["valor"], x["lado"]) for x in r["linhas"] if x["classe"] == "aplicacoes_financeiras"]
    assert aplic == [(-1000, "uso"), (950, "uso")]  # a tabela mostra o bruto; o lado é o do líquido
    assert r["por_classe"]["aplicacoes_financeiras"] == -50
    # o líquido positivo vai para as fontes
    linhas[2:4] = [("6.02.01", "Aplicações financeiras", -900), ("6.02.02", "Resgate de aplicações financeiras", 950)]
    linhas[1] = ("6.02", "Caixa Líquido Atividades de Investimento", 0)
    linhas[-1] = ("6.05", "Aumento (Redução) de Caixa e Equivalentes", 200)
    r = m.calcula(_dfc(*linhas), (500, 300))
    assert _faixas(r)[("aplicacoes_financeiras", "fonte")] == 50 and r["fecha_fontes_e_usos"]
    assert ("aplicacoes_financeiras", "uso") not in _faixas(r)


def test_exemplo_11_o_plural_de_aquisicoes_vai_para_aquisicoes(monkeypatch: pytest.MonkeyPatch) -> None:
    dfc = _dfc(
        ("6.01", "Caixa Líquido Atividades Operacionais", 100),
        ("6.02", "Caixa Líquido Atividades de Investimento", -80),
        ("6.02.01", "Aquisições de controladas, líquido do caixa adquirido", -80),  # o plural, emenda de 09/12/2026
        ("6.05", "Aumento (Redução) de Caixa e Equivalentes", 20),
    )
    r = m.calcula(dfc, (120, 100))  # caixa no fim e no início do ano: +20, como a 6.05
    assert _faixas(r) == {("operacoes", "fonte"): 100, ("aquisicoes", "uso"): 80, ("variacao_caixa", "uso"): 20}
    assert r["por_classe"]["aquisicoes"] == -80 and r["por_classe"]["outros_investimento"] == 0
    assert r["caixa_do_ano"] == 100 and r["fecha_fontes_e_usos"]
    linha = next(x for x in r["linhas"] if x["cd_conta"] == "6.02.01")
    assert linha["classe"] == "aquisicoes" and "classe_pelo_texto" not in linha
    assert r["destaques"]["variacao_do_caixa"]["fecha"] is True
    # antes da emenda, sem o plural, nenhuma regra a classificava: "outras saídas do investimento"
    sem_plural = [(sec, c, [[x for x in g if x != "aquisicoes de controlad"] for g in grupos], nenhum)
                  for sec, c, grupos, nenhum in m.REGRAS]  # fmt: skip
    monkeypatch.setattr(m, "REGRAS", sem_plural)
    texto = "Aquisições de controladas, líquido do caixa adquirido"
    assert m.classe_da_linha("6.02.01", texto, -80) == "outros_investimento"


def test_cobertura_conta_o_sinal_oposto_e_as_aplicacoes_linha_a_linha(tmp_path: Path) -> None:
    dfcs = [
        _dfc(("6.01", "Caixa Líquido Atividades Operacionais", 100),
             ("6.02", "Caixa Líquido Atividades de Investimento", -150),
             ("6.02.01", "Aquisição de imobilizado", -200),
             ("6.02.02", "Aquisição de participação em controlada", 50),
             ("6.05", "Aumento (Redução) de Caixa e Equivalentes", -50)),
        _dfc(("6.01", "Caixa Líquido Atividades Operacionais", 300),
             ("6.02", "Caixa Líquido Atividades de Investimento", -100),
             ("6.02.01", "Aplicações financeiras", -1000),
             ("6.02.02", "Resgate de aplicações financeiras", 950),
             ("6.02.03", "Aquisição de imobilizado", -50),
             ("6.03", "Caixa Líquido Atividades de Financiamento", -100),
             ("6.03.01", "Dividendos pagos", -100),
             ("6.05", "Aumento (Redução) de Caixa e Equivalentes", 100)),
    ]  # fmt: skip
    (tmp_path / "manifesto.json").write_text("{}", encoding="utf-8")
    falso = SimpleNamespace(
        arm=SimpleNamespace(pasta=tmp_path),
        exercicio=lambda ano: SimpleNamespace(depois=set()),
        documentos=lambda ano: [m.Documento(str(i), f"{ano}-12-31", 1, "con", "DFC_MI") for i in range(len(dfcs))],
        mapa=lambda ano, d: m.calcula(dfcs[int(d.cd_cvm)], None),
    )
    e = m.cobertura(cast(m.Leitor, falso), anos=range(2021, 2022))["exercicios"]["2021"]
    total = 200 + 50 + 1000 + 950 + 50 + 100  # em valor absoluto, linha a linha, também nas aplicações
    f = e["fracao_do_valor_das_linhas_livres"]
    assert f["aplicacoes_financeiras"] == round(1950 / total, 4) and f["aquisicoes"] == 0
    assert f["outros_investimento"] == round(50 / total, 4)
    assert e["fracao_do_valor_das_linhas_livres_em_outros_por_sinal_oposto"] == {
        "outros_investimento": round(50 / total, 4), "outros_financiamento": 0.0}  # fmt: skip
    assert e["empresas_anos_com_linha_de_sinal_oposto_por_classe_do_texto"] == {
        "aquisicoes": "menos de 5", "investimento": 0, "recompra": 0, "dividendos_jcp": 0, "venda_ativos": 0,
        "emissao_acoes": 0}  # fmt: skip
    assert e["linhas_livres"]["aplicacoes_financeiras"] == 2


# ---- o armazém: o nome da época, a versão e o lacre ----

NOME_INDICE = "NOME NO INDICE DA DFP S.A."
NOME_EPOCA = "NOME DA EPOCA NO FCA S.A."
NOME_DEPOIS = "NOME DE UM FCA POSTERIOR S.A."
NOME_CADASTRO = "NOME ATUAL DO CADASTRO S.A."


def _csv(linhas: list[dict[str, object]]) -> bytes:
    return pd.DataFrame(linhas).to_csv(sep=";", index=False).encode("latin1")


def _fca(pasta: Path, ano: int, versoes: list[tuple[str, int, str, str]]) -> None:
    """versoes: (cd, versao, dt_receb, nome empresarial)."""
    idx, geral = [], []
    for k, (cd, versao, receb, nome) in enumerate(versoes):
        idd = 7000 + 10 * ano + k
        cnpj = f"00.000.{cd:0>3}/0001-00"
        idx.append({"CNPJ_CIA": cnpj, "DT_REFER": f"{ano}-01-01", "VERSAO": versao, "DENOM_CIA": NOME_INDICE,
                    "CD_CVM": f"{cd:0>6}", "CATEG_DOC": "FCA", "ID_DOC": idd, "DT_RECEB": receb,
                    "LINK_DOC": fx.LINK + str(idd)})  # fmt: skip
        geral.append({"CNPJ_Companhia": cnpj, "Data_Referencia": f"{ano}-01-01", "Versao": versao,
                      "ID_Documento": idd, "Codigo_CVM": f"{cd:0>6}", "Setor_Atividade": "Indústria",
                      "Nome_Empresarial": nome})  # fmt: skip
    with zipfile.ZipFile(pasta / f"fca_cia_aberta_{ano}.zip", "w") as z:
        z.writestr(f"fca_cia_aberta_{ano}.csv", _csv(idx))
        z.writestr(f"fca_cia_aberta_geral_{ano}.csv", _csv(geral))


def _dfc_linhas(cd: str, dt: str, versao: int) -> list[dict[str, object]]:
    contas = [
        ("6.01", "Caixa Líquido Atividades Operacionais", 100),
        ("6.02", "Caixa Líquido Atividades de Investimento", -60),
        ("6.02.01", "Aquisição de imobilizado", -60),
        ("6.05", "Aumento (Redução) de Caixa", 40),
    ]
    return [{**fx.linha(cd, dt, versao, "ÚLTIMO", c, d, v), "DENOM_CIA": NOME_INDICE} for c, d, v in contas]


@pytest.fixture
def leitor(tmp_path: Path) -> m.Leitor:
    pasta, cache = tmp_path / "cvm", tmp_path / "enet"
    pasta.mkdir()
    cache.mkdir()
    for ano, receb in ((2021, "2022-03-20"), (2022, "2023-03-20")):
        dt = f"{ano}-12-31"
        indice = [{**fx.doc("21", dt, 1, receb, 100 + ano), "DENOM_CIA": NOME_INDICE}]
        indice.append({**fx.doc("22", dt, 1, "2025-03-01", 300 + ano)})  # entregue depois de 31/12/2024
        indice.append({**fx.doc("23", dt, 1, receb, 500 + ano)})  # a mesma conta duas vezes, com valores diferentes
        dfc21 = _dfc_linhas("21", dt, 1)
        if ano == 2022:
            dfc21.append(dict(dfc21[2]))  # o arquivo repete a linha 6.02.01, igual: conta uma vez
        dfc23 = _dfc_linhas("23", dt, 1)
        dfc23.append({**dfc23[2], "VL_CONTA": f"{-61:.10f}"})
        bpa = [{**fx.linha("21", dt, 1, o, "1.01.01", "Caixa e Equivalentes de Caixa", v), "DENOM_CIA": NOME_INDICE}
               for o, v in (("ÚLTIMO", 140), ("PENÚLTIMO", 100))]  # fmt: skip
        fx.escreve_dfp(pasta, ano, indice, {"DFC_MI_con": dfc21 + _dfc_linhas("22", dt, 1) + dfc23,
                                            "BPA_con": bpa})  # fmt: skip
        _fca(pasta, ano, [("21", 1, f"{ano}-05-10", NOME_EPOCA), ("21", 2, "2024-06-01", NOME_DEPOIS),
                          ("22", 1, f"{ano}-05-10", "OUTRA S.A.")])  # fmt: skip
    cad = pd.DataFrame([{"CNPJ_CIA": "00.000.021/0001-00", "DENOM_SOCIAL": NOME_CADASTRO, "SIT": "ATIVO",
                         "CD_CVM": "21", "SETOR_ATIV": "Indústria"}])  # fmt: skip
    (pasta / "cad_cia_aberta.csv").write_bytes(cad.to_csv(sep=";", index=False).encode("latin1"))
    destino = tmp_path / "armazem"
    armazem.montar(Fontes(pasta, cache), destino, anos=range(2021, 2023))
    return m.Leitor(armazem.Armazem(destino))


def test_a_tela_recebe_o_nome_da_epoca_do_fca_nunca_o_do_cadastro_nem_o_da_dfp(leitor: m.Leitor) -> None:
    mapas = m.mapas_das_companhias(leitor, ["21"], anos=range(2021, 2023))["21"]
    assert [x["nome_da_epoca"] for x in mapas["exercicios"].values()] == [NOME_EPOCA, NOME_EPOCA]
    texto = json.dumps(mapas, ensure_ascii=False)
    for outro in (NOME_INDICE, NOME_CADASTRO, NOME_DEPOIS):
        assert outro not in texto  # o FCA de 2024 foi entregue depois da DFP de 2022: não é o nome da época
    m22 = mapas["exercicios"]["2022"]
    assert m22["fonte"]["entregue_em"] == "2023-03-20" and m22["fonte"]["arquivo"] == "dfp_cia_aberta_2022.zip"
    assert m22["fonte"]["sha256"] == hashlib.sha256((leitor.arm.pasta.parent / "cvm" / "dfp_cia_aberta_2022.zip")
                                                     .read_bytes()).hexdigest()  # fmt: skip
    assert m22["destaques"]["variacao_do_caixa"]["fecha"] is True
    assert m22["minibarras_exercicios"] == [2018, 2019, 2020, 2021, 2022]
    assert m22["minibarras"]["operacoes"] == [None, None, None, 100_000, 100_000]  # escala MIL
    assert m22["minibarras"]["investimento"] == [None, None, None, -60_000, -60_000]  # a linha repetida conta uma vez
    assert [x["linhas_repetidas_contadas_uma_vez"] for x in mapas["exercicios"].values()] == [0, 1]
    assert mapas["aviso"] == "descritivo, não é alerta nem acusação"


def test_versao_entregue_depois_de_31_12_2024_fica_sem_mapa(leitor: m.Leitor) -> None:
    mapas = m.mapas_das_companhias(leitor, ["22"], anos=range(2021, 2023))["22"]
    assert mapas["exercicios"] == {} and mapas["exercicios_entregues_depois_da_data_maxima"] == [2021, 2022]


def test_a_mesma_conta_com_valor_diferente_deixa_a_empresa_ano_sem_mapa(leitor: m.Leitor) -> None:
    mapas = m.mapas_das_companhias(leitor, ["23"], anos=range(2021, 2023))["23"]
    assert mapas["exercicios"] == {}
    assert mapas["exercicios_sem_mapa_conta_repetida_com_conteudo_diferente"] == [2021, 2022]
    assert mapas["exercicios_entregues_depois_da_data_maxima"] == []


def test_site_escreve_os_mapas_com_o_manifesto_de_sha256(leitor: m.Leitor, tmp_path: Path) -> None:
    """O comando `site` (o mapa aprovado para o site oficial em 09/12/2026): um JSON por companhia do índice da
    demonstração e o manifesto com o SHA-256 de cada um, do índice e do manifesto do armazém; o que havia antes na
    pasta sai, e os mesmos dados dão os mesmos bytes (sem data nem commit no manifesto)."""
    indice = tmp_path / "indice.json"
    indice.write_text(json.dumps({"empresas": [{"cd_cvm": "22"}, {"cd_cvm": "21"}]}), encoding="utf-8")
    destino = tmp_path / "mapa"
    destino.mkdir()
    (destino / "velho.json").write_text("{}", encoding="utf-8")
    sha = lambda f: hashlib.sha256(f.read_bytes()).hexdigest()  # noqa: E731
    man = m.site(indice, destino, leitor.arm.pasta)
    assert sorted(f.name for f in destino.iterdir()) == ["21.json", "22.json", "manifesto.json"]
    assert man == json.loads((destino / "manifesto.json").read_text(encoding="utf-8"))
    assert man["arquivos"] == {f: sha(destino / f) for f in ("21.json", "22.json")}
    assert man["companhias"] == 2 and man["empresas_anos_com_mapa"] == 2  # a 21 em 2021 e 2022; a 22 sem mapa
    assert man["indice_sha256"] == sha(indice)
    assert man["armazem"] == {"ultimo_exercicio_liberado": 2023, "data_referencia_maxima": "2024-12-31",
                              "manifesto_sha256": sha(leitor.arm.pasta / "manifesto.json")}  # fmt: skip
    assert man["aviso"] == "descritivo, não é alerta nem acusação" and not {"data", "commit"} & set(man)
    assert json.loads((destino / "21.json").read_text(encoding="utf-8"))["exercicios"]["2021"]["nome_da_epoca"] == (
        NOME_EPOCA
    )
    bytes_antes = {f.name: f.read_bytes() for f in destino.iterdir()}
    m.site(indice, destino, leitor.arm.pasta)
    assert {f.name: f.read_bytes() for f in destino.iterdir()} == bytes_antes


# ---- o mapa guardado para o teste de tela do site (CI), da companhia fictícia 100 da fixture do contrato ----

FIXTURE_DA_TELA = Path(__file__).resolve().parents[1] / "web" / "tests" / "contrato" / "mapa_100.json"
NOME_EPOCA_100 = "COMPANHIA FICTÍCIA DA ÉPOCA S.A."  # o índice da DFP e a fixture do contrato dizem "EMPRESA 100"


def test_mapa_guardado_para_o_teste_de_tela(tmp_path: Path) -> None:
    """O teste de tela do CI (web/tests/tela/) roda no build normal do site, sem dados de verdade: o mapa da companhia
    fictícia 100 (exercício 2020, o da investigação da fixture do contrato) sai deste armazém sintético pelo mesmo
    código do comando `site`, com o nome da época do FCA diferente do nome do índice. O SHA-256 do zip sintético muda
    a cada montagem e fica fixo na fixture. Para regerar: CHIOCCA_REGERAR_CONTRATO_WEB=1 python -m pytest
    tests/test_mapa_do_dinheiro.py -k guardado"""
    pasta, cache = tmp_path / "cvm", tmp_path / "enet"
    pasta.mkdir()
    cache.mkdir()
    dt = "2020-12-31"
    contas = [
        ("6.01", "Caixa Líquido Atividades Operacionais", 500),
        ("6.02", "Caixa Líquido Atividades de Investimento", -220),
        ("6.02.01", "Aquisição de imobilizado", -250),
        ("6.02.02", "Venda de imobilizado", 30),
        ("6.03", "Caixa Líquido Atividades de Financiamento", -180),
        ("6.03.01", "Captação de empréstimos", 200),
        ("6.03.02", "Pagamento de empréstimos", -250),
        ("6.03.03", "Dividendos pagos", -130),
        ("6.05", "Aumento (Redução) de Caixa", 100),
    ]
    dfc = [fx.linha("100", dt, 1, "ÚLTIMO", c, d, v) for c, d, v in contas]
    bpa = [fx.linha("100", dt, 1, o, "1.01.01", "Caixa e Equivalentes de Caixa", v)
           for o, v in (("ÚLTIMO", 400), ("PENÚLTIMO", 300))]  # fmt: skip
    fx.escreve_dfp(pasta, 2020, [fx.doc("100", dt, 1, "2021-03-20", 9100)], {"DFC_MI_con": dfc, "BPA_con": bpa})
    _fca(pasta, 2020, [("100", 1, "2020-05-10", NOME_EPOCA_100)])
    cad = pd.DataFrame([{"CNPJ_CIA": "00.000.100/0001-00", "DENOM_SOCIAL": NOME_CADASTRO, "SIT": "ATIVO",
                         "CD_CVM": "100", "SETOR_ATIV": "Comércio"}])  # fmt: skip
    (pasta / "cad_cia_aberta.csv").write_bytes(cad.to_csv(sep=";", index=False).encode("latin1"))
    destino = tmp_path / "armazem"
    armazem.montar(Fontes(pasta, cache), destino, anos=range(2020, 2021))
    mapas = m.mapas_das_companhias(m.Leitor(armazem.Armazem(destino)), ["100"], anos=range(2020, 2021))["100"]
    m20 = mapas["exercicios"]["2020"]
    assert m20["nome_da_epoca"] == NOME_EPOCA_100
    assert all(n not in json.dumps(mapas, ensure_ascii=False) for n in ("EMPRESA 100", NOME_CADASTRO))
    assert m20["destaques"]["variacao_do_caixa"]["fecha"] is True
    assert {"divida_nova", "pagamento_divida", "dividendos_jcp", "venda_ativos", "investimento"} <= {
        f["classe"] for f in m20["faixas"]
    }
    m20["fonte"]["sha256"] = "0" * 64
    texto = json.dumps(mapas, ensure_ascii=False, indent=1, allow_nan=False) + "\n"
    if os.environ.get("CHIOCCA_REGERAR_CONTRATO_WEB") == "1":
        FIXTURE_DA_TELA.write_text(texto, encoding="utf-8")
    assert FIXTURE_DA_TELA.read_text(encoding="utf-8") == texto


def test_o_lacre_recusa_exercicio_acima_de_2023(leitor: m.Leitor) -> None:
    with pytest.raises(ExercicioLacrado):
        leitor.exercicio(2024)


def test_cobertura_so_com_agregados_e_mascara_abaixo_de_5(leitor: m.Leitor) -> None:
    c = m.cobertura(leitor, anos=range(2021, 2023))
    e = c["exercicios"]["2022"]
    assert e["empresas_anos_com_mapa"] == 1  # a 23 tem DFC com contas, mas a mesma conta com valores diferentes
    assert e["empresas_anos_sem_mapa_conta_repetida_com_conteudo_diferente"] == "menos de 5"
    assert e["empresas_anos_com_linhas_repetidas_iguais_contadas_uma_vez"] == "menos de 5"
    assert c["exercicios"]["2021"]["empresas_anos_com_linhas_repetidas_iguais_contadas_uma_vez"] == 0
    assert e["empresas_anos_sem_valores_versao_depois_da_data_maxima"] == "menos de 5"
    assert e["conferencia_com_o_balanco"]["fecha"] == "menos de 5"
    assert e["fracao_do_valor_das_linhas_livres"]["investimento"] == 1.0
    oposto = e["fracao_do_valor_das_linhas_livres_em_outros_por_sinal_oposto"]
    assert oposto == {"outros_investimento": 0.0, "outros_financiamento": 0.0}
    assert '"21"' not in json.dumps(c) and "cd_cvm" not in json.dumps(c) and NOME_EPOCA not in json.dumps(c)


# ---- as fontes conferidas pelo SHA-256 ----


def _manifesto(caminho: Path, arquivos: dict[str, bytes]) -> None:
    with caminho.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["arquivo", "sha256"])
        for nome, conteudo in arquivos.items():
            w.writerow([nome, hashlib.sha256(conteudo).hexdigest()])


def test_fontes_conferidas_pelos_dois_manifestos_sem_abrir_2024(tmp_path: Path) -> None:
    brutos, hoje = tmp_path / "brutos", tmp_path / "hoje"
    brutos.mkdir()
    hoje.mkdir()
    antigos = {f"{t}_cia_aberta_{a}.zip": f"{t}{a}".encode() for t in ("dfp", "fca") for a in range(2010, 2024)}
    novos = {"dfp_cia_aberta_2022.zip": b"novo22", "dfp_cia_aberta_2023.zip": b"novo23", "cad_cia_aberta.csv": b"cad"}
    for nome, c in antigos.items():
        (brutos / nome).write_bytes(c)
    (brutos / "dfp_cia_aberta_2024.zip").write_bytes(b"lacrado")
    for nome, c in novos.items():
        (hoje / nome).write_bytes(c)
    _manifesto(tmp_path / "br03.csv", {**antigos, "dfp_cia_aberta_2024.zip": b"lacrado"})
    _manifesto(tmp_path / "m5.csv", novos)
    destino = m.fontes_da_mudanca5(brutos, hoje, tmp_path / "links", tmp_path / "br03.csv", tmp_path / "m5.csv")
    ligados = {p.name: p.resolve() for p in destino.iterdir()}
    assert "dfp_cia_aberta_2024.zip" not in ligados and len(ligados) == 28 + 1
    assert ligados["dfp_cia_aberta_2022.zip"] == (hoje / "dfp_cia_aberta_2022.zip").resolve()
    assert ligados["fca_cia_aberta_2022.zip"] == (brutos / "fca_cia_aberta_2022.zip").resolve()
    assert ligados["dfp_cia_aberta_2010.zip"] == (brutos / "dfp_cia_aberta_2010.zip").resolve()
    (hoje / "dfp_cia_aberta_2023.zip").write_bytes(b"trocado")
    with pytest.raises(m.ArquivoNaoConfere):
        m.fontes_da_mudanca5(brutos, hoje, tmp_path / "links", tmp_path / "br03.csv", tmp_path / "m5.csv")
    _manifesto(tmp_path / "m5.csv", {**novos, "dfp_cia_aberta_2024.zip": b"lacrado"})
    with pytest.raises(ExercicioLacrado):
        m.fontes_da_mudanca5(brutos, hoje, tmp_path / "links", tmp_path / "br03.csv", tmp_path / "m5.csv")


def test_o_codigo_segue_a_ordem_das_regras_do_documento() -> None:
    pt = (Path(__file__).resolve().parents[1] / "docs" / "mapa-do-dinheiro-regras.md").read_text(encoding="utf-8")
    tabela = [linha for linha in pt.splitlines() if linha.startswith("| ") and linha.split("|")[1].strip().isdigit()]
    assert len(tabela) == len(m.REGRAS)
    for linha, (secao, _, todos, nenhum) in zip(tabela, m.REGRAS, strict=True):
        partes = [p.strip() for p in linha.split("|")]
        assert partes[2] == f"`{secao}`"
        grupos = [g.strip("[] ").split(", ") for g in partes[4].replace("] e [", "]|[").split("|")]
        assert grupos == todos
        assert (partes[5].split(", ") if partes[5] != "—" else []) == nenhum


def test_a_regra_das_linhas_repetidas_esta_no_documento_pt_e_en() -> None:
    docs = Path(__file__).resolve().parents[1] / "docs"
    pt = (docs / "mapa-do-dinheiro-regras.md").read_text(encoding="utf-8")
    en = (docs / "en" / "money-map-rules.md").read_text(encoding="utf-8")
    assert "Linhas com a mesma conta, a mesma descrição e o mesmo valor contam uma vez" in pt
    assert m.TELA_CONTA_REPETIDA["pt"] in pt
    assert "Lines with the same account, the same description and the same value count once" in en
    assert m.TELA_CONTA_REPETIDA["en"] in en
    assert "correção de erro, relatada a Roberto" in pt and "error fix, reported to Roberto" in en
    assert "É a mesma regra da base do estudo 1 (emenda 8, [`base.md`](base.md))" in pt
    assert "It is the same rule as the study 1 base (amendment 8, [`base.md`](base.md))" in en


def test_as_emendas_de_09_12_estao_no_documento_pt_e_en() -> None:
    docs = Path(__file__).resolve().parents[1] / "docs"
    pt = (docs / "mapa-do-dinheiro-regras.md").read_text(encoding="utf-8")
    en = (docs / "en" / "money-map-rules.md").read_text(encoding="utf-8")
    assert "é a movimentação da tesouraria, e pelo bruto ela inflaria as fontes e os usos" in pt
    assert "it is the treasury's movement, and by the gross it would inflate sources and uses" in en
    assert "Aquisição de participação em controlada" in pt and "Aquisição de participação em controlada" in en
    assert "O texto não sugere causa." in pt and "The text does not suggest a cause." in en
    assert "o plural `aquisicoes de controlad` na regra 2" in pt  # emenda de 09/12/2026, depois da primeira cobertura
    assert "the plural `aquisicoes de controlad` in rule 2" in en
    assert "Aquisições de controladas, líquido do caixa adquirido" in pt and "Aquisições de controladas" in en
    for doc in (pt, en):
        assert "restrito" not in doc and "restricted" not in doc  # o texto da conferência não sugere causa
