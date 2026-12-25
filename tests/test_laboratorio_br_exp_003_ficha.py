"""A versão 1 da ficha do BR-EXP-003 (decisão de Roberto de 25/12/2026, item 6a): no máximo três candidatas para o v3,
com a fórmula fechada antes de qualquer resultado, a escolha em 2010 a 2016 e uma medida única em 2018 a 2022, com 10%
de alertas por exercício. Escrita antes de o BR-EXP-002 rodar. Ela não roda: Roberto aprovou a versão 2."""

from __future__ import annotations

import json
import math
import re
from typing import Any

import pytest

from chiocca import cdi, variaveis
from chiocca.base import RAIZ
from chiocca.laboratorio import ficha_br, registro, saida
from chiocca.laboratorio.eua import us_exp_006_v2, us_exp_008
from tests.test_v2_docs import numeros

FICHA = ficha_br.PASTA / "BR-EXP-003-v1.json"
CONTAGEM = json.loads((RAIZ / "docs" / "republicacoes_numeros.json").read_text(encoding="utf-8"))["contagem"]


def _ficha() -> dict[str, Any]:
    return registro.le(FICHA)


def _texto(lingua: str) -> str:
    f = _ficha()
    partes = [f[c][lingua] for c in registro.TEXTOS]
    partes += [x[lingua] for c in registro.LISTAS for x in f[c]]
    partes += [x[k][lingua] for x in f["decisoes"] for k in ("tema", "decisao")]
    return "\n".join(partes)


def test_a_versao_1_nao_roda_porque_a_aprovada_e_a_versao_2() -> None:
    f = _ficha()
    assert ficha_br.problemas_da_ficha(f, FICHA.name) == []
    assert (f["id"], f["versao"], f["sequencia"]) == ("BR-EXP-003", 1, 2)
    assert f["exercicios"] == {"de": 2010, "ate": 2022} and f["usa_desfecho"] is True and f["usa_aaer"] is False
    assert (f["semente"], f["reamostragens"]) == (20261225, 10000)
    assert set(f["entradas"]) == {*ficha_br.GUARDADAS, "cdi_sgs4389"} - {"alertas_do_v2"}
    assert f["aprovacao"] is None and f["nao_roda"]["data"] == "2026-12-25"
    assert "a ficha não roda, por decisão de Roberto de 2026-12-25" in ficha_br.pode_rodar("BR-EXP-003", 1)
    assert not ficha_br.resultado_de(f).exists()
    pt, en = ficha_br.documento(f, "pt"), ficha_br.documento(f, "en")
    assert "Ainda sem a aprovação de Roberto" not in pt
    assert "**Não roda (decisão de Roberto de 25/12/2026).** Roberto aprovou a ficha numa versão 2" in pt
    assert "**Does not run (Roberto's decision of 2026-12-25).** Roberto approved the card in a version 2" in en


def test_no_maximo_tres_candidatas_com_a_formula_fechada() -> None:
    pt, en = _texto("pt"), _texto("en")
    for texto, frases in {
        pt: ("A C1, igual à dos EUA (`us_exp_008.c1`)", "O R2a, com a fórmula dos EUA (`us_exp_006_v2.r2a`)",
             "D1 = (J + F + R + L) ÷ ativo médio", "|despesas financeiras em t| − CDI médio do ano × dívida média",
             "(fornecedores em t − fornecedores em t−1) − fornecedores em t−1 × crescimento do custo",
             "(contas a receber em t − contas a receber em t−1) − contas a receber em t−1 × crescimento da receita",
             "lucro líquido em t − caixa operacional em t + F − R", "as ⌈10% × n⌉ primeiras",
             "Só a escolhida é medida nesses exercícios, uma vez", "Nada é medido em 2017",
             "O BR-EXP-002 não mede nenhum sinal sozinho nem nenhuma candidata desta ficha"),
        en: ("C1, the same as in the US (`us_exp_008.c1`)", "R2a, with the US formula (`us_exp_006_v2.r2a`)",
             "D1 = (J + F + R + L) ÷ average assets",
             "|financial expenses at t| − the year's average CDI × average debt",
             "(payables at t − payables at t−1) − payables at t−1 × growth of cost",
             "(receivables at t − receivables at t−1) − receivables at t−1 × growth of revenue",
             "net income at t − operating cash flow at t + F − R", "the first ⌈10% × n⌉",
             "Only the chosen candidate is measured in these fiscal years, once", "Nothing is measured in 2017",
             "BR-EXP-002 measures no signal alone and no candidate of this card"),
    }.items():  # fmt: skip
        for frase in frases:
            assert frase in texto, frase
        assert not re.search(r"fraud", texto, re.IGNORECASE)
    assert callable(us_exp_008.c1) and callable(us_exp_006_v2.r2a) and callable(cdi.medio)
    contas = {"despesas_financeiras", "emprestimos_cp", "emprestimos_lp", "fornecedores", "custo_vendas",
              "contas_a_receber", "receita_liquida", "lucro_liquido", "ativo_total"}  # fmt: skip
    assert contas <= set(variaveis.CONTAS)


def _soma(v: dict[str, float], v1: dict[str, float], cdi_medio: float) -> dict[str, float]:
    """As quatro partes da D1 em reais, como a ficha escreve, refeitas aqui sem usar o módulo."""

    def cresce(nome: str) -> float:
        return (abs(v[nome]) - abs(v1[nome])) / abs(v1[nome])

    j = max(0.0, abs(v["despesa"]) - cdi_medio * (v["divida"] + v1["divida"]) / 2)
    f = max(0.0, (v["fornecedores"] - v1["fornecedores"]) - v1["fornecedores"] * cresce("custo"))
    r = max(0.0, (v["receber"] - v1["receber"]) - v1["receber"] * cresce("receita"))
    x = max(0.0, v["lucro"] - v["caixa"] + f - r)
    return {"J": j, "F": f, "R": r, "L": x, "soma": j + f + r + x}


ANTES = {"despesa": -50.0, "divida": 400.0, "fornecedores": 100.0, "custo": -700.0, "receber": 150.0,
         "receita": 1000.0, "lucro": 60.0, "caixa": 80.0}  # fmt: skip
AGORA = {"despesa": -90.0, "divida": 420.0, "fornecedores": 160.0, "custo": -770.0, "receber": 210.0,
         "receita": 1100.0, "lucro": 130.0, "caixa": 70.0}  # fmt: skip


@pytest.mark.parametrize(
    "mudanca",
    [
        {"fornecedores": 1.0, "caixa": 1.0},  # R$ 1 de atraso a fornecedor
        {"receita": 1.0, "receber": 1.0, "lucro": 1.0},  # R$ 1 de venda fictícia a prazo
        {"lucro": 1.0},  # R$ 1 de despesa omitida fora de fornecedores
    ],
)
def test_cada_real_entra_uma_vez_so(mudanca: dict[str, float]) -> None:
    """A frase da ficha: com F e L acima de zero, R$ 1 aumenta J + F + R + L em R$ 1."""
    antes = _soma(AGORA, ANTES, 0.10)
    assert min(antes.values()) > 0
    depois = _soma({k: x + mudanca.get(k, 0.0) for k, x in AGORA.items()}, ANTES, 0.10)
    assert depois["soma"] - antes["soma"] == pytest.approx(1.0)


def test_os_numeros_da_ficha_saem_do_json_da_contagem() -> None:
    por = CONTAGEM["por_exercicio"]
    escolha = sum(por[str(a)]["comparadas"] for a in range(2010, 2017))
    medida = [sum(por[str(a)][k] for a in range(2018, 2023)) for k in ("comparadas", "republicacoes")]
    total = CONTAGEM["de_2010_a_2022"]["comparadas"]
    p = CONTAGEM["persistencia"]
    antes, sem = (100 * p[k] for k in ("taxa_se_republicada_antes", "taxa_se_nao_republicada_antes"))
    assert escolha + por["2017"]["comparadas"] + medida[0] == total

    def pt(n: int) -> str:
        return f"{n:,}".replace(",", ".")

    for frase in (f"({pt(CONTAGEM['avaliadas_pelo_v1'])} nos 13 exercícios)",
                  f"{pt(total)}, sendo {pt(escolha)} em 2010 a 2016, {por['2017']['comparadas']} em 2017 e "
                  f"{pt(medida[0])} em 2018 a 2022",
                  f"há {medida[1]} republicações dos três grupos em {pt(medida[0])} empresa-anos",
                  f"({antes:.1f}% contra {sem:.1f}%)".replace(".", ",")):  # fmt: skip
        assert frase in _texto("pt"), frase
    # a conta aproximada dos limites: duas listas sem companhia em comum, contagens de Poisson
    assert "que acerta 10 quedas a escolhida precisa acertar cerca de 19" in _texto("pt")
    assert next(k for k in range(10, 60) if (k - 10) / math.sqrt(k + 10) >= 1.645) == 19


def test_por_que_em_dinheiro_e_a_regra_da_escolha() -> None:
    pt = _texto("pt")
    # cerca de metade em alerta e mais da metade só do juro, do resultado registrado do estudo 1
    anos = json.loads((RAIZ / "docs" / "resultados_numeros.json").read_text(encoding="utf-8"))["descritiva"]["juro"][
        "por_ano"
    ].values()
    em_alerta = sum(x["em_alerta"] for x in anos)
    assert abs(em_alerta / sum(x["avaliada"] for x in anos) - 0.5) < 0.01
    assert sum(x["so_juro"] for x in anos) / em_alerta > 0.55
    for frase in ("O v1 põe cerca de metade das empresa-anos em alerta, e mais da metade desses alertas vem só do juro",
                  "no empate, a que junta menos sinais: o R2a, depois a C1, depois a D1",
                  "Com as três, a escolhida vence, e é a candidata a sinal do v3, a confirmar em exercícios novos",
                  "Nenhum exercício de 2024 em diante", "as listas lacradas do estudo 2 não são lidos",
                  "Nenhuma leitura muda o v1, o v2, o estudo 2, a política de sinais nem o produto"):  # fmt: skip
        assert frase in pt, frase


def test_os_documentos_gerados_em_pt_e_en_com_os_mesmos_numeros() -> None:
    f = _ficha()
    textos = {}
    for lingua, caminho in ficha_br.caminhos_dos_documentos(f).items():
        textos[lingua] = caminho.read_text(encoding="utf-8")
        assert textos[lingua] == ficha_br.documento(f, lingua), lingua
        assert any(caminho.is_relative_to(p) for p in saida.PUBLICADOS)
    assert numeros(textos["pt"], "pt") == numeros(textos["en"], "en")
