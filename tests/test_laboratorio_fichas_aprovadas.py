"""As fichas aprovadas por Roberto em 25/12/2026 (itens 2, 3 e 4 da mensagem e o complemento): o que muda em relação à
versão 1, os números, que são os das contagens públicas, e a tabela da simulação, que é a do JSON."""

from __future__ import annotations

import json
from typing import Any

import pytest

from chiocca.formato import decimal, inteiro, pct
from chiocca.laboratorio import brasil, ficha_br, registro, saida
from chiocca.laboratorio.brasil import br_exp_003 as e3
from chiocca.laboratorio.brasil import simulacao_v2 as s2
from chiocca.v2 import acontecimentos, motivos, motivos_textos
from tests.test_laboratorio_br_exp_003 import frases
from tests.test_laboratorio_decisoes_br import _bloco
from tests.test_laboratorio_fichas_dados_novos import HISTORICO, LEITURA, NOVOS, _decisao, _texto
from tests.test_v2_docs import numeros

SEQUENCIA = {"BR-EXP-007": (2, 9)}
FICHAS = {i: registro.le(ficha_br.PASTA / f"{i}-v{v}.json") for i, (v, _) in SEQUENCIA.items()}
A = json.loads(acontecimentos.DESTINO.read_text(encoding="utf-8"))
M = json.loads(motivos.DESTINO.read_text(encoding="utf-8"))
VEZES = {1.0: "sem efeito", 2.0: "2 vezes", 2.5: "2,5 vezes", 3.0: "3 vezes"}


def valor(v: int | str, lang: str) -> str:
    return motivos_textos.valor(v, lang)


def faixa(linhas: list[dict[str, Any]], efeito: float, campo: str = "vence", lang: str = "pt") -> str:
    v = sorted(x[campo] for x in linhas if x["efeito"] == efeito)
    a, b = pct(v[0], lang), pct(v[-1], lang)
    return a if a == b else f"{a}{' a ' if lang == 'pt' else ' to '}{b}"


@pytest.mark.parametrize("id_", list(FICHAS))
def test_a_ficha_aprovada_vale_e_tem_modulo(id_: str) -> None:
    f, (versao, sequencia) = FICHAS[id_], SEQUENCIA[id_]
    assert ficha_br.problemas_da_ficha(f, f"{id_}-v{versao}.json") == []
    assert (f["id"], f["versao"], f["sequencia"]) == (id_, versao, sequencia)
    assert f["aprovacao"]["data"] == "2026-12-25" and id_ in brasil.EXPERIMENTOS
    assert "com estas palavras: “" in f["aprovacao"]["mensagem"]["pt"]
    assert "in these words (translated): “" in f["aprovacao"]["mensagem"]["en"]


@pytest.mark.parametrize("id_", [i for i, (v, _) in SEQUENCIA.items() if v == 2])
def test_a_versao_1_nao_roda_porque_a_aprovada_e_a_2(id_: str) -> None:
    v1 = registro.le(ficha_br.PASTA / f"{id_}-v1.json")
    assert v1["aprovacao"] is None and v1["nao_roda"]["data"] == "2026-12-25"
    assert "a ficha não roda, por decisão de Roberto de 2026-12-25" in ficha_br.pode_rodar(id_, 1)
    assert "Quem roda é ela" in v1["nao_roda"]["motivo"]["pt"]
    assert "That is the one that runs" in v1["nao_roda"]["motivo"]["en"]


@pytest.mark.parametrize("id_", list(FICHAS))
def test_os_documentos_em_pt_e_en_e_o_item_na_fila(id_: str) -> None:
    f, textos = FICHAS[id_], {}
    for lang, caminho in ficha_br.caminhos_dos_documentos(f).items():
        textos[lang] = caminho.read_text(encoding="utf-8")
        assert textos[lang] == ficha_br.documento(f, lang), lang
        assert any(caminho.is_relative_to(p) for p in saida.PUBLICADOS)
        assert caminho.name in _bloco(lang, id_), lang
        assert "fraud" not in textos[lang].lower()
    assert numeros(textos["pt"], "pt") == numeros(textos["en"], "en")


# ---- BR-EXP-007, versão 2 ----


def test_no_007_so_muda_o_que_a_emenda_manda() -> None:
    """ "O resto da ficha fica como você escreveu" (item 2f)."""
    v1, v2 = registro.le(ficha_br.PASTA / "BR-EXP-007-v1.json"), FICHAS["BR-EXP-007"]
    for c in (
        "titulo",
        "hipotese",
        "exercicios",
        "linhas_de_base",
        "parametros",
        "semente",
        "reamostragens",
        "ambiente",
    ):
        assert v1[c] == v2[c], c
    assert v1["metricas"][1:] == v2["metricas"][1:]
    assert "salvo quando o motivo declarado é só de forma (docs/regra-dos-motivos.md)" in v2["metricas"][0]["pt"]
    assert "except when the stated reason is form only (docs/regra-dos-motivos.md)" in v2["metricas"][0]["en"]
    mudam = {"O dado da escolha e o dado da medida", "O que já se sabia nesta data", "As escolhas do agente",
             "Quando roda e o que sai"}  # fmt: skip
    novas = {"A emenda: o motivo da DFP entregue de novo", "Detalhes fechados antes de rodar"}
    de_v1 = {d["tema"]["pt"]: d["decisao"] for d in v1["decisoes"]}
    de_v2 = {d["tema"]["pt"]: d["decisao"] for d in v2["decisoes"]}
    assert set(de_v2) == set(de_v1) | novas
    assert {k for k in de_v1 if de_v1[k] != de_v2[k]} == mudam
    assert [x for x in v1["limites"] if x not in v2["limites"]] == [v1["limites"][4]]


def test_os_numeros_do_007_sao_os_das_contagens() -> None:
    f, p, dfp = FICHAS["BR-EXP-007"], A["problema_no_documento"]["periodos"], M["dfp_entregue_de_novo"]
    escolha, medida = p["2012-2016"], p["2018-2022"]
    assert dfp["serve"] is True
    dado, emenda = (_decisao(f, t) for t in ("O dado da escolha e o dado da medida",
                                             "A emenda: o motivo da DFP entregue de novo"))  # fmt: skip
    for lang, partes in {
        "pt": (f"de 2012 a 2016: {valor(escolha['acontecimentos'], 'pt')} acontecimentos em "
               f"{inteiro(escolha['empresa_anos'], 'pt')} empresa-anos",
               f"uma vez só: {valor(medida['acontecimentos'], 'pt')} em {inteiro(medida['empresa_anos'], 'pt')}"),
        "en": (f"2012 to 2016: {valor(escolha['acontecimentos'], 'en')} events in "
               f"{inteiro(escolha['empresa_anos'], 'en')} company-years",
               f"only once: {valor(medida['acontecimentos'], 'en')} in {inteiro(medida['empresa_anos'], 'en')}"),
    }.items():  # fmt: skip
        for x in partes:
            assert x in dado[lang], x
        for x in (dfp["casos"], escolha["antes"], escolha["acontecimentos"], medida["antes"], medida["acontecimentos"],
                  *(d["acontecimentos_por_exercicio"]["2022"] for d in (NOVOS["problema_no_documento"],
                                                                        A["problema_no_documento"]))):  # fmt: skip
            assert valor(x, lang) in emenda[lang], (lang, x)
        assert decimal(medida["menor_razao_que_o_teste_veria"], lang) in "".join(x[lang] for x in f["limites"])
        for x in (escolha, p["2017"], medida):
            assert inteiro(x["empresa_anos"], lang) in f["universo"][lang]


def test_a_tabela_da_simulacao_do_007_e_a_do_json() -> None:
    s, j = FICHAS["BR-EXP-007"]["simulacao"], json.loads(s2.destino("BR-EXP-007").read_text(encoding="utf-8"))
    anual, outra = j["quem_ja_teve_tem_quantas_vezes_a_chance"]
    nomes = {anual: f"{decimal(anual, 'pt', 2)} vezes", outra: f"{decimal(outra, 'pt', 0)} vezes"}
    assert [(i["rotulo"][0]["pt"], i["rotulo"][1]["pt"], i["valores"]) for i in s["linhas"]] == [
        (nomes[i["persistencia"]], VEZES[i["efeito"]], [i[k] for k in e3.LEITURAS]) for i in j["linhas"]
    ]
    texto = "\n".join(i["pt"] for i in s["explicacao"])
    assert (f"Com 3 vezes a chance, a escolhida vence em {faixa(j['linhas'], 3.0)} das simulações; com 2 vezes, em "
            f"{faixa(j['linhas'], 2.0)}.") in texto  # fmt: skip
    assert "docs/acontecimentos_numeros.json" in texto and "Nenhum sinal e nenhum acontecimento de verdade" in texto
    maior = max(i["vence"] for i in j["linhas"])
    assert ("o mais provável é a escolhida não vencer" in texto) == (maior < 0.5)


def test_as_condicoes_do_007_nao_mudam() -> None:
    f = FICHAS["BR-EXP-007"]
    for lang in ("pt", "en"):
        com = [x for x in frases(_texto(f, lang)) if LEITURA[lang].search(x)]
        assert com and [x for x in com if HISTORICO["BR-EXP-007"][lang] not in x] == [], lang
    leitura = _decisao(f, "Leitura escrita antes")
    assert "com DR ÷ erro de 1,645 ou mais" in leitura["pt"] and "with DR ÷ error of 1.645 or more" in leitura["en"]
