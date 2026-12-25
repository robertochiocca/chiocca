"""A versão 2 da ficha do BR-EXP-003, a aprovada por Roberto em 25/12/2026 (item 3 do pedido): as condições, as
fórmulas, os 10% e a escolha são os da versão 1; entram a leitura intermediária "acrescenta", a simulação feita antes de
rodar e a limitação da variação cambial."""

from __future__ import annotations

import json
import re
from typing import Any

import pytest

from chiocca.base import RAIZ
from chiocca.laboratorio import brasil, ficha_br, registro, saida
from chiocca.laboratorio.brasil import br_exp_003 as x
from tests.test_laboratorio_br_exp_003 import sem_a_ressalva
from tests.test_laboratorio_decisoes_br import _bloco
from tests.test_v2_docs import numeros

V1, V2 = (registro.le(ficha_br.PASTA / f"BR-EXP-003-v{v}.json") for v in (1, 2))
SIMULADO = json.loads(x.SIMULACAO.read_text(encoding="utf-8"))
CONTAGEM = json.loads((RAIZ / "docs" / "republicacoes_numeros.json").read_text(encoding="utf-8"))["contagem"]


def _decisao(f: dict[str, Any], tema: str) -> dict[str, str]:
    (d,) = [d["decisao"] for d in f["decisoes"] if d["tema"]["pt"] == tema]
    return dict(d)


def _textos_da_ficha(lingua: str) -> str:
    """Os textos escritos pelo agente: tudo, menos as palavras de Roberto na aprovação."""
    partes = [V2[c][lingua] for c in registro.TEXTOS]
    partes += [i[lingua] for c in registro.LISTAS for i in V2[c]]
    partes += [d[k][lingua] for d in V2["decisoes"] for k in ("tema", "decisao")]
    partes += [i[lingua] for c in ("explicacao", "colunas") for i in V2["simulacao"][c]]
    return "\n".join(partes)


def test_a_ficha_aprovada_e_a_sexta_da_fila_e_tem_modulo() -> None:
    assert ficha_br.problemas_da_ficha(V2, "BR-EXP-003-v2.json") == []
    assert (V2["id"], V2["versao"], V2["sequencia"]) == ("BR-EXP-003", 2, 6)
    assert V2["aprovacao"]["data"] == "2026-12-25"
    for frase in ("As três condições para vencer ficam exatamente como estão", "“Acrescenta” não é vitória.",
                  "O resultado da simulação não muda nenhuma condição.", "A fórmula não muda.",
                  "pare este item antes de cruzar qualquer coisa e relate."):  # fmt: skip
        assert frase in V2["aprovacao"]["mensagem"]["pt"], frase
    assert brasil.EXPERIMENTOS["BR-EXP-003"] == "br_exp_003" and (x.ID, x.VERSAO) == ("BR-EXP-003", 2)


def test_o_que_a_aprovacao_mandou_nao_mudar_nao_mudou() -> None:
    for campo in ("id", "rotulo", "classificacao", "titulo", "objetivo", "universo", "usa_desfecho", "usa_aaer",
                  "exercicios", "linhas_de_base", "semente", "reamostragens", "entradas", "ambiente"):  # fmt: skip
        assert V2[campo] == V1[campo], campo
    for campo in ("metricas", "parametros"):  # o que entrou vai no fim da lista
        assert V2[campo][:-1] == V1[campo], campo
    for tema in ("Por que uma medida em dinheiro", "Cada real entra uma vez só", "A escolha, em 2010 a 2016",
                 "O intervalo de 2017", "O que não é lido"):  # fmt: skip
        assert _decisao(V2, tema) == _decisao(V1, tema), tema
    vence = {"pt": "a confirmar em exercícios novos.", "en": "to be confirmed in new fiscal years."}
    antes, agora = _decisao(V1, "Leitura escrita antes"), _decisao(V2, "Leitura escrita antes")
    for lang, fim in vence.items():  # as três condições, palavra por palavra
        condicoes = antes[lang][: antes[lang].index(fim) + len(fim)]
        assert "(1)" in condicoes and "(3)" in condicoes and agora[lang].startswith(condicoes + " "), lang


def test_a_leitura_intermediaria_na_ficha() -> None:
    pt, en = _textos_da_ficha("pt"), _textos_da_ficha("en")
    for texto, frases in {
        pt: ("Com a (1), a (2) e a conta da leitura intermediária, e sem a (3), a leitura é “acrescenta”: a escolhida "
             "não venceu o histórico de republicações, e isso não é vitória.",
             "entraram nesta versão, depois do BR-EXP-002 e antes de qualquer resultado das candidatas",
             "vencer o histórico é difícil com tão poucos eventos, e interessa saber se o sinal acha casos novos",
             "Nenhuma das três condições para vencer ficou mais fácil",
             "Ela continua com todas as companhias, e nenhuma sai dela",
             "a republicação anual de 2018 a 2022 está gasta",
             "a companhia sem nenhum exercício anterior da janela republicado, pelo que era visível no corte",
             "O alerta não é refeito: é a lista de 10% dada entre todas as avaliadas",
             "o exercício em que o v1 não avaliou a companhia, ou sem a DFP seguinte comparável, não conta como",
             "A despesa financeira da D1 inclui a variação cambial, que pode marcar companhias com dívida em dólar em "
             "anos de real fraco. A fórmula não muda."),
        en: ("With (1), (2) and the calculation of the intermediate reading, and without (3), the reading is “adds”: "
             "the chosen candidate did not beat the restatement history, and this is not a win.",
             "entered in this version, after BR-EXP-002 and before any result of the candidates",
             "beating the history is hard with so few events, and it matters to know whether the signal finds new cases"
             "",
             "None of the three conditions to win became easier",
             "It keeps all the companies, and none leaves it",
             "the annual restatement of 2018 to 2022 is spent",
             "the company with no earlier fiscal year of the window restated, by what was visible at the fiscal year's",
             "The alert is not redone: it is the 10% list given among all those evaluated",
             "D1's financial expense includes exchange-rate variation, which can mark companies with dollar debt in "
             "years of a weak real. The formula does not change."),
    }.items():  # fmt: skip
        for frase in frases:
            assert frase in texto, frase
        assert not re.search(r"fraud", texto, re.IGNORECASE)
    en = en.replace("That is why L adds F and takes out R.", "")  # a conta da D1, não a leitura
    assert sem_a_ressalva(pt, "pt") == [] and sem_a_ressalva(en, "en") == []


def test_a_ressalva_tambem_na_fila() -> None:
    for lang in ("pt", "en"):
        bloco = _bloco(lang, "BR-EXP-003")
        assert "BR-EXP-003-v2.md" in bloco and "BR-EXP-003-v1.md" in bloco
        assert sem_a_ressalva(bloco, lang) == [], lang


def test_o_que_ja_se_sabia_conta_o_resultado_do_br_exp_002() -> None:
    sabia = _decisao(V2, "O que já se sabia nesta data")
    assert "não apareceu ligação com nenhum dos três" in sabia["pt"] and "no link appeared" in sabia["en"]
    assert "a C1, porém, usa três contas do alerta do v1" in sabia["pt"]
    res = json.loads((ficha_br.RESULTADOS / "BR-EXP-002-v1.json").read_text(encoding="utf-8"))
    assert res["leitura"]  # o resultado existe: esta ficha foi escrita depois dele
    p = CONTAGEM["persistencia"]
    antes, sem = (100 * p[k] for k in ("taxa_se_republicada_antes", "taxa_se_nao_republicada_antes"))
    assert f"({antes:.1f}% contra {sem:.1f}%)".replace(".", ",") in sabia["pt"]


def test_a_simulacao_da_ficha_e_a_do_json() -> None:
    s = V2["simulacao"]
    assert s["arquivo"] == x.SIMULACAO.relative_to(RAIZ).as_posix()
    nomes = {"r2a": "R2a", "c1": "C1", "d1": "D1"}
    vezes = {1.0: "sem efeito", 2.0: "2 vezes", 2.5: "2,5 vezes", 3.0: "3 vezes"}
    assert [(i["rotulo"][0]["pt"], i["rotulo"][1]["pt"], i["valores"]) for i in s["linhas"]] == [
        (nomes[i["candidata"]], vezes[i["efeito"]], [i[k] for k in x.LEITURAS]) for i in SIMULADO["linhas"]
    ]
    assert [(i["candidata"], i["efeito"]) for i in SIMULADO["linhas"]] == [
        (c, e) for c in x.CANDIDATAS for e in x.EFEITOS
    ]
    for i in SIMULADO["linhas"]:
        assert sum(i[k] for k in x.LEITURAS) == pytest.approx(1.0, abs=0.0015)
    assert (SIMULADO["simulacoes"], SIMULADO["reamostragens"]) == (x.SIMULACOES, x.REAMOSTRAGENS_DA_SIMULACAO)
    texto = "\n".join(i["pt"] for i in s["explicacao"])
    esperado = sum(CONTAGEM["por_exercicio"][str(a)]["comparadas"] for a in range(x.MEDIDA[0], x.MEDIDA[1] + 1))
    assert SIMULADO["empresa_anos_na_medida"] == esperado
    razao = (
        CONTAGEM["persistencia"]["taxa_se_republicada_antes"]
        / CONTAGEM["persistencia"]["taxa_se_nao_republicada_antes"]
    )
    assert SIMULADO["razao_de_quem_ja_republicou"] == round(razao, 2)

    def faixa(chave: str, efeito: float) -> str:
        v = sorted(100 * i[chave] for i in SIMULADO["linhas"] if i["efeito"] == efeito)
        return f"entre {v[0]:.1f}% e {v[-1]:.1f}%".replace(".", ",")

    for frase in (
        f"a chance de a escolhida vencer fica {faixa('vence', 3.0)}; com 2 vezes, {faixa('vence', 2.0)}.",
        "Nenhuma republicação de verdade entrou",
        "O resultado desta simulação não muda nenhuma condição",
        f"nas {esperado:,} empresa-anos da medida".replace(",", "."),
        f"cerca de {SIMULADO['quedas_esperadas_na_medida']:.0f} quedas",
        f"tem {razao:.2f} vezes".replace(".", ","),
        f"em {x.SIMULACOES:,} simulações com {x.REAMOSTRAGENS_DA_SIMULACAO:,} reamostragens".replace(",", "."),
    ):
        assert frase in texto, frase


def test_os_documentos_gerados_da_versao_2() -> None:
    textos = {}
    for lingua, caminho in ficha_br.caminhos_dos_documentos(V2).items():
        textos[lingua] = caminho.read_text(encoding="utf-8")
        assert textos[lingua] == ficha_br.documento(V2, lingua), lingua
        assert any(caminho.is_relative_to(p) for p in saida.PUBLICADOS)
    assert numeros(textos["pt"], "pt") == numeros(textos["en"], "en")
    assert "| D1 | 2,5 vezes |" in textos["pt"] and "| D1 | 2.5 times |" in textos["en"]
