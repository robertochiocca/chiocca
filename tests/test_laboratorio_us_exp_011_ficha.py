"""A ficha do US-EXP-011 (desenho aprovado por Roberto em 26/12/2026): o índice de pesos iguais, medido uma vez nos EUA.
Os números dela saem da simulação e dos resultados já publicados, e ela diz o que enfraquece a medida."""

from __future__ import annotations

import json
import re

import pytest

from chiocca.base import RAIZ
from chiocca.laboratorio import eua, procedencia, registro
from chiocca.laboratorio.brasil.br_exp_003 import orcamento
from chiocca.laboratorio.eua import para_o_br_exp_008 as contas
from chiocca.laboratorio.eua import us_exp_005 as e5
from chiocca.laboratorio.eua import us_exp_011 as e
from chiocca.laboratorio.eua import us_exp_011_simulacao as s
from tests.test_v2_docs import numeros

FICHA = registro.PASTA / "US-EXP-011-v1.json"
SIMULACAO = json.loads(s.DESTINO.read_text(encoding="utf-8"))


def _texto(f: dict, lingua: str) -> str:
    partes = [f[c][lingua] for c in registro.TEXTOS]
    partes += [x[lingua] for c in registro.LISTAS for x in f[c]]
    partes += [x[k][lingua] for x in f["decisoes"] for k in ("tema", "decisao")]
    return "\n".join(partes)


def _n(x: int, lingua: str) -> str:
    return e5._n(x, lingua)


def _pct(x: float, lingua: str) -> str:
    t = f"{100 * x:.1f}%"
    return t.replace(".", ",") if lingua == "pt" else t


def _caso(efeito: float, repeticao: float) -> dict[str, float]:
    return next(x for x in SIMULACAO["linhas"] if (x["efeito"], x["repeticao"]) == (efeito, repeticao))


def test_a_ficha_aprovada_com_as_escolhas_do_desenho() -> None:
    f = registro.le(FICHA)
    assert registro.problemas_da_ficha(f, FICHA.name) == []
    assert (f["id"], f["versao"], f["sequencia"]) == ("US-EXP-011", 1, 9)
    assert f["usa_desfecho"] and not f["usa_aaer"] and f["exercicios"] == {"de": 2018, "ate": 2024}
    assert eua.EXPERIMENTOS["US-EXP-011"] == "us_exp_011"
    antes = registro.le(registro.PASTA / "US-EXP-006-v2.json")
    assert (f["semente"], f["reamostragens"], f["ambiente"]) == (
        antes["semente"], antes["reamostragens"], antes["ambiente"])  # fmt: skip
    assert f["entradas"] == {k: antes["entradas"][k] for k in ("fsds", "tabela_eua")}
    assert f["entradas"] == {k: procedencia.sha_registrado(k) for k in ("fsds", "tabela_eua")}
    assert f["aprovacao"]["data"] == "2026-12-26"
    for frase in ("Desenho aprovado. Escreva a ficha, envie e depois rode.", "Nada é reajustado.",
                  "em cada exercício, os 10% com a maior nota; no empate, a maior alavancagem e depois o menor CIK",
                  "Só com as duas a leitura é “acrescenta”. Em qualquer outro caso, é “não acrescenta”.",
                  "Roda uma vez.", "Eu decido até 26/02/2027."):  # fmt: skip
        assert frase in f["aprovacao"]["mensagem"]["pt"], frase


@pytest.mark.parametrize("lingua", ["pt", "en"])
def test_a_ficha_diz_o_que_enfraquece_e_como_se_le(lingua: str) -> None:
    f = registro.le(FICHA)
    texto = _texto(f, lingua)
    frases = {
        "pt": ("o R2a, o TATA e o DSRI já foram medidos nestes exercícios", "o índice tem ingredientes parecidos",
               "só os exercícios de 2025 em diante podem confirmar", "Só com as duas a leitura é “acrescenta”",
               "Em qualquer outro caso, é “não acrescenta”", "Nada é reajustado", "Hipótese do agente",
               "Escolhas do agente, escritas antes de rodar", "Não acrescentar não prova",
               "nada muda no Brasil, no README, no site nem na API", "A coluna do desfecho não é lida",
               "nada é medido e vai a Roberto", "Um alerta não é acusação"),
        "en": ("R2a, TATA and DSRI were already measured in these fiscal years", "the index has similar ingredients",
               "only the fiscal years from 2025 on can confirm", "Only with both is the reading “adds”",
               "In any other case, it is “does not add”", "Nothing is readjusted", "The agent's hypothesis",
               "The agent's choices, written before running", "Not adding does not prove",
               "nothing changes in Brazil, in the README, on the site or in the API",
               "The outcome column is not read", "nothing is measured and it goes to Roberto",
               "An alert is not an accusation"),
    }[lingua]  # fmt: skip
    for frase in frases:
        assert frase in texto, frase
    assert not re.search(r"fraud", texto + f["aprovacao"]["mensagem"][lingua], re.IGNORECASE)


def test_a_emenda_de_texto_cita_o_ensaio_com_os_dados_de_verdade() -> None:
    """Item 1c da segunda mensagem de Roberto da noite de 26/12/2026: a ficha passa a citar o ensaio com os dados de
    verdade, sem o desfecho. Nenhum número muda, e a frase original fica."""
    f = registro.le(FICHA)
    [emenda] = f["emendas"]
    assert (emenda["data"], emenda["entradas"], emenda[registro.SO_TEXTO]) == ("2026-12-26", {}, True)
    partes = {
        "pt": ("> **Emenda de texto de 26/12/2026, decidida por Roberto depois do resultado.**",
               ("num ensaio", "sem o desfecho, duas vezes", "O desfecho só foi lido na execução",
                "Nenhum número muda, e a frase original fica na ficha"), "testado só com dados inventados antes desta"),
        "en": ("> **Text amendment of 2026-12-26, decided by Roberto after the result.**",
               ("in a rehearsal", "without the outcome, twice", "The outcome was only read in the run",
                "No number changes, and the original sentence stays in the card"),
               "tested only with invented data before this"),
    }  # fmt: skip
    for lingua, (quadro, frases, original) in partes.items():
        texto = emenda["mensagem"][lingua]
        assert [x for x in frases if x not in texto] == [], lingua
        documento = registro.caminhos_dos_documentos(f)[lingua].read_text(encoding="utf-8")
        assert documento == registro.documento(f, lingua) and f"{quadro} {texto}" in documento, lingua
        assert original in documento.replace(texto, ""), lingua
    assert sorted(numeros(emenda["mensagem"]["pt"], "pt")) == sorted(numeros(emenda["mensagem"]["en"], "en"))


def test_os_numeros_da_ficha_sao_os_da_simulacao_e_os_publicados() -> None:
    f = registro.le(FICHA)
    por = contas.publicado(e5.MEDIDA)
    empresa_anos, positivas = (sum(x[k] for x in por.values()) for k in ("empresa_anos", "positivas"))
    na_lista = sum(orcamento(x["empresa_anos"]) for x in por.values())
    assert (SIMULACAO["empresa_anos"], SIMULACAO["na_lista"]) == (empresa_anos, na_lista)
    medida = {x["ordenacao"]: x for x in e.ja_publicadas(json.loads(e.RESULTADO_006.read_text(encoding="utf-8")))}
    juros, com_nota = SIMULACAO["cobertura"]["por_ingrediente"]["juros"], SIMULACAO["cobertura"]["com_nota"]
    repeticoes = sorted({x["repeticao"] for x in SIMULACAO["linhas"]})
    assert repeticoes[0] == 1.0 and len(repeticoes) == 2
    for lingua in ("pt", "en"):
        texto = _texto(f, lingua)
        inteiros = (empresa_anos, SIMULACAO["companhias"], positivas, na_lista, juros["acima_de_zero"],
                    juros["zero_por_falta"], com_nota)  # fmt: skip
        assert all(_n(x, lingua) in texto for x in inteiros)
        assert e.INDICE_SHA256 in texto and str(f["semente"]) in texto
        assert all(_pct(_caso(x, r)["acrescenta"], lingua) in texto for x in (1.0, 2.0, 3.0) for r in repeticoes)
        limites = (medida["r2a"]["dr_decis_topo_5_limite_inferior"], medida["r2a"]["dif_precisao_5_limite_inferior"])
        assert all(e5._pp(x, lingua) in texto for x in limites)
    assert sorted(numeros(_texto(f, "pt"), "pt")) == sorted(numeros(_texto(f, "en"), "en"))
    # a C1 também parou no meio do caminho: a DR passou, a diferença não
    assert medida["c1"]["dr_decis_topo_5_limite_inferior"] > 0 > medida["c1"]["dif_precisao_5_limite_inferior"]


def test_as_paginas_do_laboratorio_citam_a_ficha_no_lugar_certo() -> None:
    documentos = registro.caminhos_dos_documentos(registro.le(FICHA))
    lab = {
        "pt": (RAIZ / "docs" / "laboratorio-eua.md", "laboratorio/experimentos/US-EXP-011-v1.md",
               "laboratorio/simulacoes/US-EXP-011-v1.json", "### Na fila, sem ficha nem código",
               "**Decisões de 26/12/2026, sobre o US-EXP-011:**"),
        "en": (RAIZ / "docs" / "en" / "us-lab.md", "lab/experiments/US-EXP-011-v1.md",
               "../laboratorio/simulacoes/US-EXP-011-v1.json", "### In the queue, with no card or code",
               "**Decisions of 2026-12-26, about US-EXP-011:**"),
    }  # fmt: skip
    for lingua, (caminho, ficha, simulacao, fila, decisoes) in lab.items():
        texto = caminho.read_text(encoding="utf-8")
        assert texto.index("### US-EXP-010 · ") < texto.index("### US-EXP-011 · ") < texto.index(fila)
        secao = texto[texto.index("### US-EXP-011 · ") : texto.index(fila)]
        assert f"]({ficha})" in secao and documentos[lingua].is_file()
        assert f"]({simulacao})" in secao and (caminho.parent / simulacao).is_file()
        assert decisoes in texto
        depois = {"pt": "Roberto aceitou o relatório e as decisões do agente. A regra escrita antes vale: o índice não "
                        "entra na confirmação dos EUA.",
                  "en": "Roberto accepted the report and the agent's decisions. The rule written beforehand holds: the "
                        "index does not enter the US confirmation."}[lingua]  # fmt: skip
        assert depois in texto[texto.index(decisoes) :]
