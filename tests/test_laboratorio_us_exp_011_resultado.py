"""O resultado do US-EXP-011: rodou uma vez, depois de enviada a ficha; a leitura é a escrita antes; os documentos e o
relatório curto são iguais aos gerados, em PT e EN; e as páginas do laboratório dizem os números do JSON."""

from __future__ import annotations

import json
import re
from typing import Any

import pytest

from chiocca.base import RAIZ
from chiocca.laboratorio import procedencia, registro, saida
from chiocca.laboratorio.brasil import indice_de_pesos as ip
from chiocca.laboratorio.eua import para_o_br_exp_008 as contas
from chiocca.laboratorio.eua import us_exp_005 as e5
from chiocca.laboratorio.eua import us_exp_011 as e
from chiocca.laboratorio.eua import us_exp_011_simulacao as simulacao
from chiocca.laboratorio.eua import us_exp_011_textos as textos
from tests.test_v2_docs import numeros

EXECUCAO = "f82e7ecb4478c3f250952a2abb4809de219166ba"  # o commit da ficha aprovada, já no GitHub quando rodou
PAGINAS = {"pt": RAIZ / "docs" / "laboratorio-eua.md", "en": RAIZ / "docs" / "en" / "us-lab.md"}
FILA = {"pt": "### Na fila, sem ficha nem código", "en": "### In the queue, with no card or code"}


@pytest.fixture(scope="module")
def res() -> Any:
    return json.loads((registro.RESULTADOS / f"{e.ID}-v{e.VERSAO}.json").read_text(encoding="utf-8"))


def _lista(res: Any) -> dict[str, dict[str, Any]]:
    return {c["ordenacao"]: c for c in res["lista"]["ordenacoes"]["celulas"]}


def _decis(res: Any) -> dict[str, dict[str, Any]]:
    return {c["variavel"]: c for c in res["dentro_dos_decis"]["celulas"]}


def test_o_resultado_e_o_da_ficha_aprovada_e_rodou_uma_vez(res: Any) -> None:
    assert saida.problemas(res) == [] and res["usa_desfecho"]
    assert res["execucao"]["commit"] == EXECUCAO
    ficha = registro.le(registro.PASTA / f"{e.ID}-v{e.VERSAO}.json")
    assert (res["execucao"]["semente"], res["execucao"]["reamostragens"]) == (ficha["semente"], ficha["reamostragens"])
    entradas = {k: v["sha256"] for k, v in res["execucao"]["entradas"].items()}
    assert entradas == {**{k: procedencia.sha_registrado(k) for k in ficha["entradas"]},
                        "indice_congelado": e.INDICE_SHA256}  # fmt: skip
    [log] = sorted(registro.RESULTADOS.glob(f"{e.ID}-*.log"))
    assert log.name == "US-EXP-011-v1-execucao-2026-12-27.log"
    linhas = log.read_text(encoding="utf-8").splitlines()
    assert linhas == [
        "US-EXP-011: 10-K lidos",
        "US-EXP-011: o índice congelado, o universo, as DR registradas e os 5% do topo do US-EXP-006 v2 conferidos",
        "US-EXP-011: resultado gravado em docs/laboratorio/resultados/US-EXP-011-v1.json",
        "EXIT 0",
    ]


def test_a_leitura_e_a_escrita_antes(res: Any) -> None:
    c, i, a = res["criterio"], _lista(res)["indice"], _decis(res)["alavancagem"]
    assert c["dif_limite_inferior"] == i["dif_limite_inferior"] and c["dr_limite_inferior"] == a["dr_limite_inferior"]
    as_duas = c["dif_limite_inferior"] > 0 and c["dr_limite_inferior"] > 0
    assert c["leitura"] == ("acrescenta" if as_duas else "nao_acrescenta")
    assert res["indice"] == {"sha256": e.INDICE_SHA256, "versao": "simples", "constantes_de": "eua"}


def test_as_contagens_sao_as_publicadas_e_as_contas_fecham(res: Any) -> None:
    por = contas.publicado(e5.MEDIDA)
    u, li = res["universo"], res["lista"]
    assert u["exercicios"] == [2018, 2024]
    assert (u["empresa_anos"], u["positivas"]) == tuple(
        sum(x[k] for x in por.values()) for k in ("empresa_anos", "positivas")
    )
    medida = json.loads(simulacao.DESTINO.read_text(encoding="utf-8"))
    assert li["empresa_anos"] == medida["na_lista"]
    assert li["taxa_de_base"] == pytest.approx(u["positivas"] / u["empresa_anos"], abs=1e-12)
    assert li["sorteio_acertaria"] == pytest.approx(li["empresa_anos"] * li["taxa_de_base"], abs=0.06)
    alavancagem = _lista(res)["alavancagem"]
    for nome, c in _lista(res).items():
        assert c["precisao"] == pytest.approx(c["acertos"] / li["empresa_anos"], abs=1e-12), nome
        assert c["lift"] == pytest.approx(c["precisao"] / li["taxa_de_base"], abs=1e-9), nome
        if nome != "alavancagem":
            diferenca = c["precisao"] - alavancagem["precisao"]
            assert c["dif_contra_alavancagem"] == pytest.approx(diferenca, abs=1e-12), nome
    # a cobertura foi vista antes, sem o desfecho: a do resultado é a da simulação
    assert res["cobertura"]["com_nota"] == medida["cobertura"]["com_nota"]
    assert res["cobertura"]["por_ingrediente"][ip.CAIXA]["acima_de_zero"] == 0


def test_documento_e_relatorio_curto_iguais_aos_gerados_em_pt_e_en(res: Any) -> None:
    for gera, destinos in ((textos.documento, e.DOCUMENTOS), (textos.relatorio, e.RELATORIOS)):
        for lang, destino in destinos.items():
            texto = gera(res, lang)
            assert destino.read_text(encoding="utf-8") == texto, destino.name
            assert not re.search("fraud|Índice Chiocca|Chiocca Index", texto, re.IGNORECASE), destino.name
            assert not re.search(r"\bnan\b|\bNone\b(?! of)|[{}]|\bcik\b|p\.p\.\.", texto), destino.name
        assert sorted(numeros(gera(res, "pt"), "pt")) == sorted(numeros(gera(res, "en"), "en"))


@pytest.mark.parametrize("lang", ["pt", "en"])
def test_a_pagina_do_laboratorio_diz_o_resultado_com_os_numeros_do_json(res: Any, lang: str) -> None:
    pp = lambda x: e5._pp(x, lang)  # noqa: E731
    i, a, d = _lista(res)["indice"], _lista(res)["alavancagem"], _decis(res)["alavancagem"]
    sem = _lista(res)["sem_fornecedores"]["acertos"]
    sorteio = e5._f(res["lista"]["sorteio_acertaria"], lang, 1)
    texto = PAGINAS[lang].read_text(encoding="utf-8")
    secao = texto[texto.index("### US-EXP-011 · ") : texto.index(FILA[lang])]
    [linha] = [x for x in secao.splitlines() if x.startswith(("- **Resultado**", "- **Result**"))]
    esperadas = {
        "pt": ("(laboratorio/resultados/US-EXP-011-v1.md)", "(laboratorio/relatorios/US-EXP-011-v1.md)",
               "o índice **não acrescenta**", "Ele não entra na confirmação.",
               f"A lista dele acertou {i['acertos']} das {res['universo']['positivas']} positivas; a da alavancagem, "
               f"{a['acertos']}; um sorteio acertaria {sorteio}.",
               f"de {pp(i['dif_contra_alavancagem'])}, pode ser só sorte: o limite inferior é "
               f"{pp(i['dif_limite_inferior'])} A outra condição foi cumprida",
               f"a DR é {pp(d['dr'])}, com o limite inferior em {pp(d['dr_limite_inferior'])} Sem o",
               f"o índice acertou {sem}."),
        "en": ("(lab/results/US-EXP-011-v1.md)", "(lab/reports/US-EXP-011-v1.md)", "the index **does not add**",
               "It does not enter the confirmation.",
               f"Its list hit {i['acertos']} of the {res['universo']['positivas']} positives; that of leverage, "
               f"{a['acertos']}; a random draw would hit {sorteio}.",
               f"of {pp(i['dif_contra_alavancagem'])}, may be only luck: the lower bound is "
               f"{pp(i['dif_limite_inferior'])}. The other condition was met",
               f"the RD is {pp(d['dr'])}, with the lower bound at {pp(d['dr_limite_inferior'])}. Without",
               f"the index hit {sem}."),
    }  # fmt: skip
    for frase in esperadas[lang]:
        assert frase in linha, frase
    assert re.search({"pt": "Rodou uma vez, em 27/12/2026", "en": "It ran once, on 2026-12-27"}[lang], secao)
    assert not re.search("Roda uma vez, depois|It runs once, after", texto)
    # a leitura das duas condições, como a página diz
    assert not e5._positivo(i["dif_limite_inferior"]) and e5._positivo(d["dr_limite_inferior"])


@pytest.mark.parametrize("lang", ["pt", "en"])
def test_a_nota_de_2011_a_2016_so_descreve_e_nada_muda(res: Any, lang: str) -> None:
    """Item 4 da mensagem de Roberto de 28/12/2026: os números são os do BR-EXP-009, que já estavam publicados."""
    br_009 = RAIZ / "docs" / "laboratorio" / "brasil" / "resultados" / "BR-EXP-009-v1.json"
    eua = json.loads(br_009.read_text(encoding="utf-8"))["paises"]["eua"]
    regras = {c["regra"]: c for c in eua["medidas"]["celulas"]}
    v1, boba = regras["versao_1"], regras["regra_boba"]
    assert [c["exercicio"] for c in eua["por_exercicio"]] == list(range(2011, 2017))
    assert v1["em_alerta"] == boba["em_alerta"]
    n, sorteio = e5._n(v1["em_alerta"], lang), e5._f(v1["sorteio_acertaria"], lang, 1)
    texto = PAGINAS[lang].read_text(encoding="utf-8")
    secao = texto[texto.index("### US-EXP-011 · ") : texto.index(FILA[lang])]
    comeco = {"pt": "- **De 2011 a 2016, só como descrição**", "en": "- **From 2011 to 2016, only as a description**"}
    [linha] = [x for x in secao.splitlines() if x.startswith(comeco[lang])]
    esperadas = {
        "pt": (f"a versão 1 do índice acertou {v1['acertos']} em {n}, a alavancagem acertou {boba['acertos']} e um "
               f"sorteio acertaria {sorteio}.", "já tinham servido para escolher outros sinais",
               "a comparação não estava escrita antes como pergunta", "Nada muda: a leitura do US-EXP-011 continua "
               "\"não acrescenta\", e o índice não entra na confirmação."),
        "en": (f"version 1 of the index hit {v1['acertos']} in {n}, leverage hit {boba['acertos']} and a random draw "
               f"would hit {sorteio}.", "had already served to choose other signals",
               "the comparison was not written beforehand as a question", "Nothing changes: the reading of US-EXP-011 "
               "is still \"does not add\", and the index does not enter the confirmation."),
    }  # fmt: skip
    for frase in esperadas[lang]:
        assert frase in linha, frase
    assert res["criterio"]["leitura"] == "nao_acrescenta"


@pytest.mark.parametrize(
    ("lang", "certo", "errado"),
    [
        (
            "pt",
            "os dados de verdade só passaram por ele sem o desfecho",
            "só tinha sido testado com dados inventados",
        ),
        (
            "en",
            "the real data only went through it without the outcome",
            "had only been tested with invented data",
        ),
    ],
)
def test_o_relatorio_curto_diz_o_que_o_programa_ja_tinha_lido_antes_de_rodar(
    res: Any, lang: str, certo: str, errado: str
) -> None:
    """A simulação leu os dados de verdade (`o_que_e` do JSON dela); só o desfecho não foi lido antes."""
    sim = json.loads(simulacao.DESTINO.read_text(encoding="utf-8"))
    assert "a coluna do desfecho não é lida" in json.dumps(sim, ensure_ascii=False).lower()
    curto = textos.relatorio(res, lang)
    assert certo in curto and errado not in curto


def test_o_rascunho_da_confirmacao_nao_ganhou_o_indice() -> None:
    """ "Se não for, ele não entra" (item 3h da decisão de Roberto de 26/12/2026)."""
    for nome in ("docs/pre-registro-confirmacao-eua-rascunho.md", "docs/en/us-confirmation-preregistration-draft.md"):
        caminho = RAIZ / nome
        assert "US-EXP-011" not in caminho.read_text(encoding="utf-8"), nome
