"""A ficha do BR-EXP-005 (decisão de Roberto de 25/12/2026, item 8a): o crescimento forte e o alerta repetido, nos
moldes do US-EXP-009, só em 2011 a 2016, para não gastar a medida única de 2018 a 2022. Rascunho: não roda sem a
aprovação de Roberto. Em 25/12/2026, Roberto decidiu que ela não roda e fica engavetada
(`tests/test_laboratorio_decisoes_br.py`)."""

from __future__ import annotations

import json
import math
import re

from chiocca import variaveis
from chiocca.base import RAIZ
from chiocca.laboratorio import brasil, ficha_br, registro, saida
from tests.test_v2_docs import numeros

FICHA = ficha_br.PASTA / "BR-EXP-005-v1.json"
CONTAGEM = json.loads((RAIZ / "docs" / "republicacoes_numeros.json").read_text(encoding="utf-8"))["contagem"]


def _texto(lingua: str) -> str:
    f = registro.le(FICHA)
    partes = [f[c][lingua] for c in registro.TEXTOS]
    partes += [x[lingua] for c in registro.LISTAS for x in f[c]]
    partes += [x[k][lingua] for x in f["decisoes"] for k in ("tema", "decisao")]
    return "\n".join(partes)


def test_a_ficha_esta_engavetada_e_nada_roda() -> None:
    f = registro.le(FICHA)
    assert ficha_br.problemas_da_ficha(f, FICHA.name) == []
    assert (f["id"], f["versao"], f["sequencia"]) == ("BR-EXP-005", 1, 5)
    assert f["usa_desfecho"] is True and f["usa_aaer"] is False
    assert (f["semente"], f["reamostragens"]) == (20261225, 10000)
    assert f["aprovacao"] is None and ficha_br.NAO_RODA in f
    assert "BR-EXP-005" not in brasil.EXPERIMENTOS and not ficha_br.resultado_de(f).exists()
    assert "a ficha não roda, por decisão de Roberto de 2026-12-25" in ficha_br.pode_rodar("BR-EXP-005", 1)


def test_a_medida_unica_de_2018_a_2022_fica_inteira() -> None:
    f = registro.le(FICHA)
    assert f["exercicios"] == {"de": 2011, "ate": 2016}
    anos = {int(k.rsplit("_", 1)[1]) for k in f["entradas"] if k.startswith("base_contas_")}
    assert anos == set(range(2011, 2018))  # a de 2017 só como a DFP seguinte de 2016
    assert set(f["entradas"]) - {f"base_contas_{a}" for a in anos} == {"base_empresa_ano", "sinais_do_estudo_1"}
    for texto, frases in {
        _texto("pt"): ("a medida única de 2018 a 2022, que é do BR-EXP-003, continua inteira",
                       "Nenhuma DFP de 2018 em diante", "A C1, o R2a e a medida em dinheiro não são medidos aqui",
                       "essa regra só pode ser testada em exercícios novos"),
        _texto("en"): ("the single measurement of 2018 to 2022, which belongs to BR-EXP-003, stays whole",
                       "No DFP from 2018 on", "C1, R2a and the money measure are not measured here",
                       "that rule can only be tested in new fiscal years"),
    }.items():  # fmt: skip
        for frase in frases:
            assert frase in texto, frase
        assert not re.search(r"fraud", texto, re.IGNORECASE)


def test_as_escolhas_do_agente_estao_a_vista() -> None:
    pt = _texto("pt")
    assert "Quatro escolhas são propostas do agente, e Roberto pode trocar qualquer uma antes de aprovar" in pt
    for frase in ("as ⌈10% × n⌉ de maior crescimento", "em alerta pelo v1 em t e em t−1",
                  "(receita em t − receita em t−1) ÷ receita em t−1", "artefato de crescimento",
                  "o crescimento escondia a ligação", "a amostra não distingue",
                  "o alerta repetido diz mais que o novo"):  # fmt: skip
        assert frase in pt, frase
    assert "receita_liquida" in variaveis.CONTAS


def test_os_numeros_da_ficha_saem_do_json_da_contagem() -> None:
    por = CONTAGEM["por_exercicio"]
    comparadas, republicacoes = (
        sum(por[str(a)][k] for a in range(2011, 2017)) for k in ("comparadas", "republicacoes")
    )
    p = CONTAGEM["persistencia"]
    antes, sem = (100 * p[k] for k in ("taxa_se_republicada_antes", "taxa_se_nao_republicada_antes"))
    taxa = CONTAGEM["de_2010_a_2022"]["taxas"]["queda"]

    def menor(n: float, parte: float) -> str:
        """A diferença que aparece 8 vezes em 10, em p.p.: (1,96 + 0,84) × o erro de duas proporções."""
        erro = math.sqrt(taxa * (1 - taxa) / (n * parte * (1 - parte)))
        return f"{100 * (1.959964 + 0.841621) * erro:.1f}".replace(".", ",")

    pt = _texto("pt")
    for frase in (f"{comparadas:,}, com {republicacoes} republicações dos três grupos".replace(",", ".", 1),
                  f"{republicacoes} republicações dos três grupos, e {por['2012']['republicacoes']} delas são do "
                  "exercício de 2012",
                  f"a taxa de quedas de 2010 a 2022 ({100 * taxa:.1f}%)".replace(".", ","),
                  f"({antes:.1f}% contra {sem:.1f}%)".replace(".", ","),
                  f"de {menor(comparadas, 0.5)} p.p. no alerta do v1, de {menor(comparadas, 0.1)} p.p. no crescimento "
                  f"forte e, com metade dos alertas repetida, de {menor(comparadas / 2, 0.5)} p.p. na pergunta "
                  "B"):  # fmt: skip
        assert frase in pt, frase


def test_os_documentos_gerados_em_pt_e_en_com_os_mesmos_numeros() -> None:
    f = registro.le(FICHA)
    textos = {}
    for lingua, caminho in ficha_br.caminhos_dos_documentos(f).items():
        textos[lingua] = caminho.read_text(encoding="utf-8")
        assert textos[lingua] == ficha_br.documento(f, lingua), lingua
        assert any(caminho.is_relative_to(p) for p in saida.PUBLICADOS)
    assert numeros(textos["pt"], "pt") == numeros(textos["en"], "en")
