"""O rascunho do pré-registro dos dois braços do Brasil (item 2 da mensagem de Roberto de 28/12/2026): o que já foi
decidido está escrito com as mesmas palavras nas duas línguas, cada número sai dos JSONs já publicados, as datas saem da
regra do corte, e nada está congelado."""

from __future__ import annotations

import hashlib
import json
import re
from datetime import date, timedelta
from typing import Any

from chiocca.base import RAIZ
from chiocca.corte import data_corte
from chiocca.laboratorio.brasil import bracos_proprios as x
from tests.test_laboratorio_bracos_proprios import FILA, IDIOMAS, PAGINAS, _faixa, _json, _n

RASCUNHO = {
    "pt": RAIZ / "docs" / "pre-registro-dois-bracos-rascunho.md",
    "en": RAIZ / "docs" / "en" / "two-arms-preregistration-draft.md",
}
ROADMAP = {"pt": RAIZ / "docs" / "roadmap.md", "en": RAIZ / "docs" / "en" / "roadmap.md"}
PRIMEIRA, ULTIMA = 2026, 2030  # os exercícios das cinco listas
DECIDIDO = {
    "pt": ("a versão 1 do índice, a congelada, e a demora para entregar",
           "depois de 30/04/2030 e depois de 30/04/2032",
           "é a correção para menos do ano ou de um trimestre",
           "vale como leitura, com esse nome, e nunca como \"venceu\"",
           "aprova até 31/03/2027"),
    "en": ("version 1 of the index, the frozen one, and the delay in filing",
           "after 2030-04-30 and after 2032-04-30",
           "is the downward correction of the year or of a quarter",
           "counts as a reading, under that name, and never as \"it won\"",
           "approves it by 2027-03-31"),
}  # fmt: skip


def _texto(lang: str) -> str:
    return RASCUNHO[lang].read_text(encoding="utf-8")


def _data(d: date, lang: str) -> str:
    return d.strftime("%d/%m/%Y") if lang == "pt" else d.isoformat()


def _le(caminho: str) -> dict[str, Any]:
    r: dict[str, Any] = json.loads((RAIZ / caminho).read_text(encoding="utf-8"))
    return r


@IDIOMAS
def test_e_rascunho_e_nada_esta_congelado(lang: str) -> None:
    inicio = _texto(lang).split("\n## ", 1)[0]
    rotulo = {"pt": "**Rascunho, não registrado: nada aqui está congelado nem carimbado.**",
              "en": "**Draft, not registered: nothing here is frozen or timestamped.**"}  # fmt: skip
    assert rotulo[lang] in inicio
    nome = RASCUNHO[lang].name
    registros = [p for p in (RAIZ / "docs").rglob("*.json") if re.search(r"congelad|registro", p.name)]
    assert registros and not [p.name for p in registros if nome in p.read_text(encoding="utf-8")]
    assert not [p for p in (RAIZ / "docs" / "carimbos").rglob("*") if "dois-bracos" in p.name]


@IDIOMAS
def test_o_que_roberto_decidiu_esta_no_rascunho_e_na_proposta(lang: str) -> None:
    decisao = {"pt": "## O que Roberto decidiu, em 28/12/2026", "en": "## What Roberto decided, on 2026-12-28"}[lang]
    da_proposta = PAGINAS[lang].read_text(encoding="utf-8").split(decisao, 1)[1]
    inicio = _texto(lang).split("\n## ", 1)[0]
    for frase in DECIDIDO[lang]:
        assert frase in da_proposta, frase
        assert frase in inicio, frase
    for pagina in (FILA, ROADMAP):  # as duas páginas apontam para o rascunho e dizem quando ele é lido
        texto = pagina[lang].read_text(encoding="utf-8")
        assert f"]({RASCUNHO[lang].name})" in texto and _data(date(2027, 3, 31), lang) in texto


@IDIOMAS
def test_a_versao_1_para_nos_exercicios_ja_usados(lang: str) -> None:
    """Item 1 da mesma mensagem: nenhuma outra mudança na fórmula nos exercícios já usados."""
    frase = {
        "pt": "enhuma outra mudança na fórmula do índice é testada nos exercícios já usados do Brasil e dos EUA",
        "en": "o other change to the index's formula is tested in the fiscal years already used, of Brazil and of "
        "the US",
    }[lang]
    assert FILA[lang].read_text(encoding="utf-8").count(frase) == 2  # na regra e no BR-EXP-009
    assert ROADMAP[lang].read_text(encoding="utf-8").count(frase) == 1


@IDIOMAS
def test_o_indice_e_o_congelado(lang: str) -> None:
    congelado = "docs/laboratorio/brasil/congelados/indice_de_pesos_aprendidos.json"
    sha = hashlib.sha256((RAIZ / congelado).read_bytes()).hexdigest()
    assert f"`{sha}`" in _texto(lang) and _le(congelado)["segue"] == "simples"
    assert sha in json.dumps(_le("docs/laboratorio/brasil/resultados/BR-EXP-008-v1.json"))


@IDIOMAS
def test_as_datas_saem_da_regra_do_corte(lang: str) -> None:
    texto, duas = _texto(lang), _json(x.DAS_DUAS)["duas_leituras"]
    # cada leitura espera o corte do exercício seguinte ao da última lista dela
    leituras = [data_corte(date(PRIMEIRA + n, 12, 31)) for n in duas["listas"]]
    assert leituras == [date(2030, 4, 30), date(2032, 4, 30)] and ULTIMA == PRIMEIRA + max(duas["listas"]) - 1
    for d in leituras:
        assert texto.count(_data(d, lang)) >= 4
    assert _data(data_corte(date(PRIMEIRA + 1, 12, 31)), lang) in texto  # até quando vale a correção da lista de 2026
    assert f" {leituras[0]:%Y%m%d}." in texto  # a semente
    corte = data_corte(date(PRIMEIRA, 12, 31))
    uteis = [d for n in range(1, 15) if (d := corte + timedelta(days=n)).weekday() < 5][:5]
    de, ate = _data(uteis[0], lang), _data(uteis[-1], lang)
    assert (f"de {de} a {ate}" if lang == "pt" else f"from {de} to {ate}") in texto
    # o ITR do primeiro trimestre vence 45 dias depois do fim dele, já com a lista gravada
    vence = date(PRIMEIRA + 1, 3, 31) + timedelta(days=45)
    assert uteis[-1] < vence and _data(vence, lang) in texto


@IDIOMAS
def test_a_tabela_das_chances_sai_do_json(lang: str) -> None:
    r, duas = _json(), _json(x.DAS_DUAS)
    forca = duas["forca"]["igual_nos_tres"]
    linhas = duas["linhas_das_duas"][x.CORRECAO]

    def chance(quando: str, braco: str, leitura: str) -> str:
        return _faixa([i[quando][leitura] for i in linhas if i["efeito"] == forca[braco]], lang)

    nomes = {"pt": ("A primeira, com 3 listas", "Uma das duas, com 5 listas"),
             "en": ("The first, with 3 lists", "Either of the two, with 5 lists")}[lang]  # fmt: skip
    esperadas = []
    for nome, n, quando in zip(nomes, duas["duas_leituras"]["listas"], ("na_primeira", "ate_a_segunda"), strict=True):
        correcoes = round(duas["empresa_anos_avaliadas"][str(n)] * duas["cobertura"] * r["publicados"]["taxa"])
        quatro = " | ".join(chance(quando, b, c) for b in ("demora", "indice") for c in ("ligacao", "vence"))
        esperadas.append(f"| {nome} | {_data(data_corte(date(PRIMEIRA + n, 12, 31)), lang)} | {correcoes} | {quatro} |")
    texto = _texto(lang)
    assert [v for v in texto.splitlines() if v.startswith(tuple(f"| {n}" for n in nomes))] == esperadas
    sem = _faixa([i["ate_a_segunda"]["ligacao"] for i in linhas if i["efeito"] == 1.0], lang)
    assert (
        f"cada braço diria que há em {sem} das vezes" if lang == "pt" else f"say there is one {sem} of the time"
    ) in texto


@IDIOMAS
def test_os_outros_numeros_saem_dos_json(lang: str) -> None:
    p, duas = _json()["publicados"], _json(x.DAS_DUAS)
    d, k = p["bracos"]["demora"], p["bracos"]["indice"]
    z, percentil = duas["duas_leituras"]["corte_de_z"], duas["duas_leituras"]["percentil"]
    antes = _le("docs/acontecimentos_numeros.json")["aprendizado"]["periodos"]["2010-2016"]
    assert (antes["acontecimentos"], antes["empresa_anos"]) == (p["acontecimentos"], p["empresa_anos"])
    # os casos a ler: as correções de antes da regra dos motivos, na proporção de 2010 a 2016
    taxa_de_antes, vistas = antes["antes"] / antes["empresa_anos"], duas["empresa_anos_avaliadas"]
    casos = [round(vistas[str(n)] * duas["cobertura"] * taxa_de_antes, -1) for n in duas["duas_leituras"]["listas"]]
    us = _le("docs/laboratorio/resultados/US-EXP-011-v1.json")
    acertos = {c["ordenacao"]: c["acertos"] for c in us["lista"]["ordenacoes"]["celulas"]}
    positivas = us["universo"]["positivas"]
    assert us["criterio"]["leitura"] == "nao_acrescenta" and us["universo"]["exercicios"] == [2018, 2024]
    frases = {
        "pt": [
            f"pelo menos {_n(z, 2, lang)} vezes o erro da conta",
            f"o percentil {_n(percentil, 1, lang)} da diferença",
            f"**De onde vem o {_n(z, 2, lang)}:** com dois braços e uma leitura só, o corte é "
            f"{_n(p['corte_de_z'], 2, lang)}",
            f"O percentil desce de {_n(p['percentil'], 1, lang)} para {_n(percentil, 1, lang)}",
            f"Ela supõe {_n(100 * p['taxa'], 2, lang)}% de correções",
            f"{_n(d['vezes_a_chance_dos_outros'], 1, lang)} vezes a chance das outras na lista da demora",
            f"e {_n(k['vezes_a_chance_dos_outros'], 1, lang)} vez na do índice",
            f"acertou {d['acertos']} das {d['acontecimentos']} correções de trimestres em {d['em_alerta']} alertas",
            f"e o índice, {k['acertos']} em {k['em_alerta']}",
            f"acertaria {_n(d['um_sorteio_acertaria'], 1, lang)} e {_n(k['um_sorteio_acertaria'], 1, lang)}",
            f"cerca de {casos[0]:.0f} casos na primeira leitura e de {casos[1]:.0f} até a segunda",
            f"{antes['sairam']} das {antes['antes']} correções eram só norma nova",
            f"o índice acertou {acertos['indice']} das {positivas} positivas, a alavancagem acertou "
            f"{acertos['alavancagem']}, e a leitura foi \"não acrescenta\"",
        ],
        "en": [
            f"at least {_n(z, 2, lang)} times the calculation's error",
            f"the {_n(percentil, 1, lang)} percentile of the",
            f"**Where {_n(z, 2, lang)} comes from:** with two arms and a single reading, the cut is "
            f"{_n(p['corte_de_z'], 2, lang)}",
            f"The percentile goes from {_n(p['percentil'], 1, lang)} down to {_n(percentil, 1, lang)}",
            f"It assumes {_n(100 * p['taxa'], 2, lang)}% of corrections",
            f"{_n(d['vezes_a_chance_dos_outros'], 1, lang)} times the others' chance on the delay's list",
            f"and {_n(k['vezes_a_chance_dos_outros'], 1, lang)} times on the index's",
            f"hit {d['acertos']} of the {d['acontecimentos']} corrections of quarters in {d['em_alerta']} alerts",
            f"and the index, {k['acertos']} in {k['em_alerta']}",
            f"would hit {_n(d['um_sorteio_acertaria'], 1, lang)} and {_n(k['um_sorteio_acertaria'], 1, lang)}",
            f"about {casos[0]:.0f} cases at the first reading and {casos[1]:.0f} by the second",
            f"{antes['sairam']} of the {antes['antes']} corrections were only a new standard",
            f"the index hit {acertos['indice']} of the {positivas} positives, leverage hit {acertos['alavancagem']}, "
            f'and the reading was "does not add"',
        ],
    }
    texto = _texto(lang)
    assert not [f for f in frases[lang] if f not in texto]


@IDIOMAS
def test_os_links_existem(lang: str) -> None:
    alvos = [a for a in re.findall(r"\]\(([^)#\s]+)\)", _texto(lang)) if not a.startswith("https://")]
    assert len(alvos) >= 8 and all((RASCUNHO[lang].parent / a).resolve().is_file() for a in alvos)
