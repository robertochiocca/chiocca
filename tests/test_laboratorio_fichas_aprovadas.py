"""As fichas aprovadas por Roberto em 25/12/2026 (itens 2, 3 e 4 da mensagem e o complemento): o que muda em relação à
versão 1, os números, que são os das contagens públicas, e a tabela da simulação, que é a do JSON."""

from __future__ import annotations

import json
import re
from typing import Any

import pytest

from chiocca.formato import decimal, inteiro, pct
from chiocca.laboratorio import brasil, ficha_br, registro, saida
from chiocca.laboratorio.brasil import br_exp_003 as e3
from chiocca.laboratorio.brasil import br_exp_006 as e6
from chiocca.laboratorio.brasil import br_exp_008 as e8
from chiocca.laboratorio.brasil import indice_de_pesos as ip
from chiocca.laboratorio.brasil import simulacao_v2 as s2
from chiocca.laboratorio.brasil.br_exp_008_textos import NOMES
from chiocca.v2 import acontecimentos, motivos, motivos_textos
from tests.test_laboratorio_br_exp_003 import frases
from tests.test_laboratorio_decisoes_br import _bloco
from tests.test_laboratorio_fichas_dados_novos import HISTORICO, LEITURA, NOVOS, _decisao, _texto
from tests.test_v2_docs import numeros

SEQUENCIA = {"BR-EXP-007": (2, 9), "BR-EXP-008": (1, 10), "BR-EXP-006": (2, 11)}
FICHAS = {i: registro.le(ficha_br.PASTA / f"{i}-v{v}.json") for i, (v, _) in SEQUENCIA.items()}
A = json.loads(acontecimentos.DESTINO.read_text(encoding="utf-8"))
M = json.loads(motivos.DESTINO.read_text(encoding="utf-8"))
VEZES = {1.0: "sem efeito", 2.0: "2 vezes", 2.5: "2,5 vezes", 3.0: "3 vezes"}


def valor(v: int | str, lang: str) -> str:
    return motivos_textos.valor(v, lang)


def _texto_sem_simulacao(f: dict[str, Any], lang: str) -> str:
    return _texto(f | {"simulacao": {"explicacao": [], "colunas": []}}, lang)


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


# ---- BR-EXP-008 ----


def test_a_008_traz_o_que_roberto_pediu_para_registrar() -> None:
    """O item 3 da mensagem: o que já se sabia, a conferência refeita, os ingredientes, o modelo e a porta."""
    f = FICHAS["BR-EXP-008"]
    sabia = _decisao(f, "O que já se sabia nesta data")
    for lang, partes in {
        "pt": ("em 25/12/2026, às 11h57, antes de o BR-EXP-003 rodar, às 12h14", "o R2a não tinha passado",
               "10 quedas em 271 alertas"),
        "en": ("on 2026-12-25, at 11:57, before BR-EXP-003 ran, at 12:14", "R2a had not passed",
               "10 falls in 271 alerts"),
    }.items():  # fmt: skip
        for x in partes:
            assert x in sabia[lang], x
    antes = _decisao(f, "A conferência do Claude, antes da ficha")
    assert "nenhuma conta falta, e a maior correlação entre dois ingredientes foi 0,18" in antes["pt"]
    assert "no account is missing, and the largest correlation between two ingredients was 0.18" in antes["en"]
    r3 = json.loads((ficha_br.RESULTADOS / "BR-EXP-003-v2.json").read_text(encoding="utf-8"))
    [d1] = [c for c in r3["escolha"]["medidas"]["celulas"] if (c["regra"], c["desfecho"]) == ("d1", "queda")]
    assert (d1["eventos_em_alerta"], d1["em_alerta"]) == (10, 271)
    porta = _decisao(f, "Qual versão segue, e a porta")
    assert "acertar mais que o sorteio e mais que a regra boba" in porta["pt"] and "é publicado" in porta["pt"]
    assert "hits more than the draw and more than the naive rule" in porta["en"] and "is published" in porta["en"]
    parametros = "\n".join(x["pt"] for x in f["parametros"])
    for x in ("o valor negativo conta zero", "1) Juros, a parte J", "2) Fornecedores, a parte F",
              "3) Recebíveis, a parte R", "4) Estoques: primeiro o estoque bruto", "5) Resto do lucro sem caixa",
              "6) Caixa que não rende",
              "seis pesos, nenhum negativo", "λ em 0,01, 0,1, 1, 10 e 100", "5 dobras por companhia, semente 20261225",
              "percentil 99", "com o mesmo peso total", "com pesos iguais"):  # fmt: skip
        assert x in parametros, x
    for lang in ("pt", "en"):  # o nome "Índice Chiocca" fica guardado: só aparece na mensagem de aprovação
        assert "Índice Chiocca" not in _texto_sem_simulacao(f, lang) and "Chiocca Index" not in _texto_sem_simulacao(
            f, lang
        )


def test_a_conferencia_da_008_e_a_do_json() -> None:
    f, c = FICHAS["BR-EXP-008"], json.loads(e8.CONFERENCIA.read_text(encoding="utf-8"))
    feita, br = _decisao(f, "A mesma conferência, no universo desta ficha"), c["ingredientes"]["brasil"]
    maior = c["repeticao"]["maior"]
    for lang in ("pt", "en"):
        for n in (
            c["cobertura_das_contas"]["empresa_anos"],
            br["empresa_anos"],
            c["ingredientes"]["eua"]["empresa_anos"],
        ):
            assert inteiro(n, lang) in feita[lang], (lang, n)
        for m in ("pearson", "spearman"):
            assert decimal(maior[m]["valor"], lang, 2) in feita[lang], (lang, m)
            for k in maior[m]["par"]:
                assert f"“{NOMES[lang][k]}”" in feita[lang], (lang, k)
        juros = c["ingredientes"]["eua"]["por_ingrediente"][ip.JUROS]["zero_por_falta"]
        assert inteiro(juros, lang) in feita[lang] and any(inteiro(juros, lang) in x[lang] for x in f["limites"]), lang
        falta = {k: v for k, v in c["cobertura_das_contas"]["sem_a_conta"].items() if any(x != 0 for x in v.values())}
        assert (("nenhuma conta falta" if lang == "pt" else "no account is missing") in feita[lang]) == (not falta)


def test_a_008_nao_le_nada_de_2017_em_diante_com_o_acontecimento() -> None:
    f = FICHAS["BR-EXP-008"]
    assert f["exercicios"] == {"de": 2010, "ate": 2016} and (f["semente"], f["reamostragens"]) == (20261225, None)
    anos = {e: int(e.rsplit("_", 1)[1]) for e in f["entradas"] if re.search(r"_\d{4}$", e)}
    assert max(a for e, a in anos.items() if e.startswith(("copia_dfp", "copia_itr"))) == 2017
    assert (
        max(a for e, a in anos.items() if e.startswith("base_contas")) == 2022
    )  # a cobertura das contas, sem desfecho
    lido = _decisao(f, "O que não é lido")
    assert "Nenhum exercício de 2017 em diante é lido com o acontecimento" in lido["pt"]
    assert "No fiscal year from 2017 on is read with the event" in lido["en"]
    (p,) = A["aprendizado"]["periodos"].values()
    complemento = _decisao(f, "O complemento: a correção por norma nova")
    for lang in ("pt", "en"):
        assert valor(p["acontecimentos"], lang) in complemento[lang]
        assert inteiro(p["empresa_anos"], lang) in f["universo"][lang]


# ---- BR-EXP-006, versão 2 ----


def _indice() -> dict[str, Any]:
    d: dict[str, Any] = json.loads(e8.CONGELADO.read_text(encoding="utf-8"))
    return d


def _quantos(x: dict[str, Any], lang: str) -> str:
    """O total escondido, porque saíram menos de 5, aparece como a faixa que as contagens públicas já dão."""
    if x["acontecimentos"] != "oculto":
        return valor(x["acontecimentos"], lang)
    assert x["sairam"] == "menos de 5"
    a, b = x["antes"] - 4, x["antes"] - 1
    return f"de {a} a {b}" if lang == "pt" else f"{a} to {b}"


def test_no_006_so_muda_o_que_roberto_mandou() -> None:
    """ "O resto fica como na versão 1" (item 4f)."""
    v1, v2 = registro.le(ficha_br.PASTA / "BR-EXP-006-v1.json"), FICHAS["BR-EXP-006"]
    entra = bool(_indice()["passou_pela_porta"])
    for c in ("hipotese", "exercicios", "linhas_de_base", "semente", "reamostragens", "ambiente"):
        assert v1[c] == v2[c], c
    assert (v1["titulo"] == v2["titulo"]) == (not entra)
    novos = [x["pt"] for x in v2["parametros"] if x not in v1["parametros"]]
    assert len(novos) == (2 if entra else 1)
    [orcamento] = [x for x in novos if x.startswith("Orçamento:")]
    assert "na reentrega e nas marcas juntas, o empate vai antes disso para a maior demora" in orcamento
    if entra:
        [indice] = [x for x in novos if x.startswith("O índice:")]
        assert "docs/laboratorio/brasil/congelados/indice_de_pesos_aprendidos.json" in indice
    de_v1 = {d["tema"]["pt"] for d in v1["decisoes"]}
    de_v2 = {d["tema"]["pt"] for d in v2["decisoes"]}
    assert de_v2 - de_v1 == {"O complemento: a correção por norma nova",
                             "As duas candidatas" if entra else "O índice, que não entrou"}  # fmt: skip
    assert de_v1 <= de_v2


def test_os_cortes_do_006_sao_os_do_codigo() -> None:
    f, entra = FICHAS["BR-EXP-006"], bool(_indice()["passou_pela_porta"])
    p = e6.plano(entra)
    leitura = _decisao(f, "Leitura escrita antes")
    assert (p.z, p.percentil) == ((1.96, 2.5) if entra else (1.645, 5))
    assert f"com DR ÷ erro de {'1,96' if entra else '1,645'} ou mais" in leitura["pt"]
    assert f"with DR ÷ error of {'1.96' if entra else '1.645'} or more" in leitura["en"]
    assert ("percentil 2,5 das reamostragens" in leitura["pt"]) == entra
    for lang in ("pt", "en"):
        com = [x for x in frases(_texto(f, lang)) if LEITURA[lang].search(x)]
        assert com and [x for x in com if HISTORICO["BR-EXP-006"][lang] not in x] == [], lang


def test_os_numeros_do_006_sao_os_das_contagens() -> None:
    f, p = FICHAS["BR-EXP-006"], A["trimestre_para_menos"]["periodos"]
    escolha, medida = p["2011-2016"], p["2018-2022"]
    dado = _decisao(f, "O dado da escolha e o dado da medida")
    for lang, partes in {
        "pt": (f"{_quantos(escolha, 'pt')} acontecimentos em "
               f"{inteiro(escolha['empresa_anos'], 'pt')} empresa-anos",
               f"uma vez só: {_quantos(medida, 'pt')} em {inteiro(medida['empresa_anos'], 'pt')}"),
        "en": (f"{_quantos(escolha, 'en')} events in "
               f"{inteiro(escolha['empresa_anos'], 'en')} company-years",
               f"only once: {_quantos(medida, 'en')} in {inteiro(medida['empresa_anos'], 'en')}"),
    }.items():  # fmt: skip
        for x in partes:
            assert x in dado[lang], x
        assert decimal(medida["menor_razao_que_o_teste_veria"], lang) in "".join(x[lang] for x in f["limites"])
        complemento = _decisao(f, "O complemento: a correção por norma nova")[lang]
        saem, ficam = valor(medida["sairam"], lang), _quantos(medida, lang)
        frase = {"pt": f"saem {saem} dos {medida['antes']}, e ficam {ficam}",
                 "en": f"{saem} of the {medida['antes']} leave, and {ficam} remain"}[lang]  # fmt: skip
        assert frase in complemento, lang
        for x in p.values():
            assert inteiro(x["empresa_anos"], lang) in f["universo"][lang]


def test_a_tabela_da_simulacao_do_006_e_a_do_json() -> None:
    s, j = FICHAS["BR-EXP-006"]["simulacao"], json.loads(s2.destino("BR-EXP-006").read_text(encoding="utf-8"))
    entra = bool(_indice()["passou_pela_porta"])
    assert j["candidatas_medidas_juntas"] == (2 if entra else 1)
    anual, outra = j["quem_ja_teve_tem_quantas_vezes_a_chance"]
    nomes = {anual: f"{decimal(anual, 'pt', 2)} vezes", outra: f"{decimal(outra, 'pt', 0)} vezes"}
    campos = [*e3.LEITURAS, *(["alguma_vence"] if entra else [])]
    assert [(i["rotulo"][0]["pt"], i["rotulo"][1]["pt"], i["valores"]) for i in s["linhas"]] == [
        (nomes[i["persistencia"]], VEZES[i["efeito"]], [i[k] for k in campos]) for i in j["linhas"]
    ]
    texto = "\n".join(i["pt"] for i in s["explicacao"])
    assert f"{faixa(j['linhas'], 3.0)} das simulações" in texto and faixa(j["linhas"], 2.0) in texto
