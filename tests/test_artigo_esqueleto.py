"""O esqueleto de um artigo (pedido de Roberto de 29/12/2026), em PT e EN: só tópicos, com o quadro de todos os testes
já feitos. Os números do quadro são os dos JSONs dos resultados, e cada número do texto está num arquivo do link que vem
com ele. Nada é calculado de novo: as contas daqui só conferem."""

from __future__ import annotations

import json
import posixpath
import re
from functools import cache
from pathlib import Path
from typing import Any

import numpy as np
import pytest

from chiocca.base import RAIZ
from chiocca.formato import decimal, inteiro, pct
from chiocca.laboratorio.brasil.br_exp_003 import LIMITE_DE_Z
from tests.test_v2_docs import PARES, numeros

IDIOMAS = ("pt", "en")
TEXTO = {"pt": "docs/artigo-esqueleto.md", "en": "docs/en/article-outline.md"}
BR, EUA = "docs/laboratorio/brasil/resultados/", "docs/laboratorio/resultados/"
SECOES = {
    "pt": ["1. A pergunta", "2. Os dados", "3. O método", "4. Os resultados", "5. Os limites",
           "6. O que ainda falta provar", "7. Os trabalhos parecidos, e em que o Chiocca é diferente",
           "8. O que falta para virar um artigo de verdade", "9. O que só Roberto pode escrever"],
    "en": ["1. The question", "2. The data", "3. The method", "4. The results", "5. The limits",
           "6. What still has to be proven", "7. Similar works, and how Chiocca differs",
           "8. What is missing before it is a real article", "9. What only Roberto can write"],
}  # fmt: skip
TIPO = {
    "pt": {"principal": "registrado, principal", "secundario": "registrado, secundário", "lab": "exploratório"},
    "en": {"principal": "registered, main", "secundario": "registered, secondary", "lab": "exploratory"},
}
PASSOU = {
    "pt": {"sim": "passou", "nao": "não passou", "sem": "sem critério", "na": "não se aplica"},
    "en": {"sim": "passed", "nao": "did not pass", "sem": "no criterion", "na": "not applicable"},
}
ROTULOS = re.compile(r"\b(?:(?:BR|US)-EXP-\d+|EUA-\d+|v\d|R\d[ab]?|C1|8-K|10-K|4\.02(?!%)|(?:[Ee]studo|[Ss]tudy) \d)\b")
PEDEM_MAIS_QUE_A_REGRA_BOBA = [6, 7, 18, 19, 20, 21, 25, 27, 28, 30, 32]
NOTAS_DO_LABORATORIO = {"US-EXP-005-v1-nota-historico", "US-EXP-010-v1-margem-m-de-1-ou-mais"}


@cache
def _texto(lang: str) -> str:
    return (RAIZ / TEXTO[lang]).read_text(encoding="utf-8")


@cache
def _json(caminho: str) -> Any:
    return json.loads((RAIZ / caminho).read_text(encoding="utf-8"))


def _celula(celulas: list[dict[str, Any]], **chaves: Any) -> dict[str, Any]:
    (achada,) = [c for c in celulas if all(c.get(k) == v for k, v in chaves.items())]
    return achada


def _quadro(lang: str) -> list[list[str]]:
    """As linhas do quadro da seção 4: nº, o que foi testado, onde, anos, tipo, passou?, resultado e sorteio."""
    linhas = [x for x in _texto(lang).splitlines() if re.match(r"\| \d+ \|", x)]
    return [[c.strip() for c in x.strip("|").split(" | ")] for x in linhas]


def _secao(lang: str, n: int) -> str:
    _, _, resto = _texto(lang).partition(f"\n## {SECOES[lang][n - 1]}\n")
    return resto.partition("\n## ")[0]


def _sorteio(chances: list[float], acertos: int) -> tuple[float, float]:
    """Quantos casos um sorteio acertaria, e a chance de acertar pelo menos tantos (a conta já publicada)."""
    casos = np.array([1.0])
    for c in chances:
        casos = np.convolve(casos, [1 - c, c])
    return sum(chances), float(casos[acertos:].sum())


def _esperado(lang: str) -> list[tuple[str, str, list[str], list[str]]]:
    """De cada linha do quadro, na ordem: o tipo, se passou, os números do resultado e os do sorteio, dos JSONs."""

    def i(n: float) -> str:
        return inteiro(round(n), lang)

    def d(x: float, casas: int = 2) -> str:
        return decimal(x, lang, casas)

    def p(x: float, casas: int = 2) -> str:
        return pct(x, lang, casas)

    def s(x: float, casas: int = 2) -> str:
        return ("-" if x < 0 else "+") + decimal(abs(x), lang, casas)

    def pp(x: float) -> str:
        return s(100 * x)

    linhas: list[tuple[str, str, list[str], list[str]]] = []

    r, pos = _json("docs/resultados_numeros.json"), _json("docs/analises_pos_estudo_1_numeros.json")
    a = r["acerto"]
    for lista, acertos, alarmes in (("variante", a["acertados"], "nf"),
                                    ("variante_da_regra_boba", a["acertados_boba"], "nf_boba")):  # fmt: skip
        media, chance = _sorteio([c["com_alerta"] / c["empresas"] for c in pos[lista]], acertos)
        por_acerto = r["alarmes"][alarmes]["inteiro"]["alarmes_por_acerto"]
        resultado = [i(acertos), i(a["acertaveis"]), d(por_acerto, 1)]
        linhas.append(("principal", "sem", resultado, [d(media), p(chance, 1), i(acertos)]))

    m = _json("docs/eua_resultado.json")["medidas"]
    taxa_dos_eua = (m["v1"]["em_alerta"]["republicacoes"] + m["v1"]["fora_de_alerta"]["republicacoes"]) / 34984
    for regra in ("v1", "v2", "boba"):
        x = m[regra]
        assert x["resultado"] == "associação positiva" and x["dr_limite_inferior_95"] > 0
        linhas.append(("principal", "sim", [p(x["em_alerta"]["taxa"]), p(x["fora_de_alerta"]["taxa"]), d(x["rr"]),
                                            d(x["rr_limite_inferior_95"]), pp(x["dr"]),
                                            pp(x["dr_limite_inferior_95"])], [p(taxa_dos_eua)]))  # fmt: skip
    for par in ("v1_menos_regra_boba", "v2_menos_regra_boba", "v2_menos_v1"):
        x = m[par]
        assert x["resultado"] == "sem vencedor declarado"
        linhas.append(("principal", "nao", [pp(x["diferenca_dr"]), pp(x["limite_inferior_95"])], []))

    def secundario(resultado: list[str], sorteio: list[str] | None = None) -> None:
        linhas.append(("secundario", "sem", resultado, sorteio or []))

    e3, partes = r["emenda_3"], r["secundaria"]
    secundario([i(e3["em_alerta"]), i(e3["com_dfp"]), i(e3["alerta_boba"])])
    for parte in ("2a", "2b"):
        x = partes[parte]
        secundario([i(x["acertados"]), i(x["casos"]), i(x["acertados_boba"])])
    x = r["robustez"]["avaliacao"]
    secundario([i(x["acertados"]), i(x["acertaveis"]), d(x["alarmes"]["nf"]["inteiro"]["alarmes_por_acerto"], 1)])
    x, y = r["emenda5"]["sinais"], r["emenda5"]["boba"]
    secundario([i(x["acertados"]), i(x["acertaveis"]), d(x["alarmes"]["nf"]["inteiro"]["alarmes_por_acerto"], 1),
                i(y["acertados"]), d(y["alarmes"]["nf"]["inteiro"]["alarmes_por_acerto"], 1)])  # fmt: skip
    x = _json("docs/motor_v2_dentro_da_amostra.json")["acertos_estudo_1"]["v2"]
    secundario([i(x["acertados"]), i(x["acertaveis"]), i(x["alarmes"]["nf"]["inteiro"]["alarmes_por_acerto"])])
    topo = m["ranking"]["5%"]["precisao"]
    secundario([p(topo[regra]["valor"]) for regra in ("v1", "v2", "boba")], [p(taxa_dos_eua)])
    x = _json("docs/eua_resultado.json")["aaers_2009_2014"]
    secundario([i(x["casos_com_empresa_ano_calculada"]), i(x["casos_em_alerta_v1"]), i(x["casos_em_alerta_v2"]),
                i(x["casos_em_alerta_regra_boba"])])  # fmt: skip

    def lab(passou: str, resultado: list[str], sorteio: list[str]) -> None:
        linhas.append(("lab", passou, resultado, sorteio))

    x = _json(BR + "BR-EXP-002-v1.json")
    assert x["leitura"]["principal"] == "nao_ligado"
    c = _celula(x["medidas"]["celulas"], regra="v1", desfecho="queda", comparacao="nos_decis")
    lab("nao", [i(1000 * c["taxa_em_alerta"]), i(1000), i(1000 * c["taxa_fora_de_alerta"]), pp(c["dr"]), d(c["z"]),
                d(LIMITE_DE_Z, 3)], [i(c["eventos"]), i(c["empresa_anos"])])  # fmt: skip

    x = _json(BR + "BR-EXP-003-v2.json")
    assert x["leitura"] == "nenhuma" and not any(x["condicoes"].values())
    c, boba = (_celula(x["medida"]["medidas"]["celulas"], regra=g, desfecho="queda") for g in ("r2a", "regra_boba"))
    assert c["eventos_em_alerta"] == "menos de 5"
    menos_de_5 = {"pt": "menos de 5", "en": "fewer than 5"}[lang]
    lab("nao", [menos_de_5, i(c["eventos"]), i(c["em_alerta"]), i(boba["eventos_em_alerta"]), i(boba["em_alerta"])],
        [d(c["em_alerta"] * c["taxa_de_base"], 1)])  # fmt: skip

    x = _json(BR + "BR-EXP-006-v2.json")["candidatas"]
    for candidata, cumpridas in (("conduta", 2), ("indice", 0)):
        y = x[candidata]
        assert y["leitura"] == "nenhuma" and sum(y["condicoes"].values()) == cumpridas
        z, c = y["medida"], y["medida"]["medidas"]["celulas"][0]
        resultado = [i(c["eventos_em_alerta"]), i(c["eventos"]), i(c["em_alerta"]), p(c["precisao"]),
                     pp(z["contra"]["regra_boba"]["diferenca"]), pp(z["contra"]["regra_boba"]["limite_inferior"]),
                     d(z["dentro_dos_decis"]["z"]), d(z["corte_de_z"])]  # fmt: skip
        lab("nao", resultado, [d(c["em_alerta"] * c["taxa_de_base"], 1), p(c["taxa_de_base"])])

    x = _json(BR + "BR-EXP-007-v2.json")
    assert x["leitura"] == "nenhuma" and sum(x["condicoes"].values()) == 1
    z, c = x["medida"], x["medida"]["medidas"]["celulas"][0]
    resultado = [i(c["eventos_em_alerta"]), i(c["eventos"]), i(c["em_alerta"]), p(c["precisao"]),
                 pp(z["contra"]["regra_boba"]["diferenca"]), pp(z["contra"]["regra_boba"]["limite_inferior"]),
                 d(z["dentro_dos_decis"]["z"]), d(z["corte_de_z"], 3)]  # fmt: skip
    lab("nao", resultado, [d(c["em_alerta"] * c["taxa_de_base"], 1), p(c["taxa_de_base"])])

    x = _json(BR + "BR-EXP-008-v1.json")
    assert x["porta"]["passa"] and x["porta"]["segue"] == "simples"
    celulas = x["fora_da_dobra"]["medidas"]["celulas"]
    regras = [_celula(celulas, regra=g) for g in ("simples", "aprendida", "regra_boba")]
    c = regras[0]
    resultado = [i(c["eventos_em_alerta"]), i(c["eventos"]), i(c["em_alerta"]), p(c["precisao"])]
    resultado += [i(g[k]) for g in regras[1:] for k in ("eventos_em_alerta", "em_alerta")]
    lab("sim", resultado, [d(c["em_alerta"] * c["taxa_de_base"], 1), p(c["taxa_de_base"])])

    x = _json(BR + "BR-EXP-009-v1.json")
    assert x["porta"]["passa"] is False and x["escolha"]["escolhida"] == "setor"
    brasil, eua = (x["paises"][k] for k in ("brasil", "eua"))
    b1, b2 = (_celula(brasil["medidas"]["celulas"], regra=g) for g in ("versao_1", "setor"))
    u1, u2 = (_celula(eua["medidas"]["celulas"], regra=g) for g in ("versao_1", "setor"))
    assert b1["acertos"] == b2["acertos"]
    lab("nao", [i(b2["acertos"]), i(brasil["acontecimentos"]), i(u2["acertos"]), i(u2["em_alerta"]), i(u1["acertos"])],
        [d(b2["sorteio_acertaria"], 1), d(u2["sorteio_acertaria"], 1)])  # fmt: skip

    x = _json(EUA + "US-EXP-005-v1.json")
    v1, v2 = (_celula(x["parte_a"]["regras_e_sinais"]["celulas"], regra=g) for g in ("v1", "v2"))
    lab("sem", [pp(v1["dr_decis"]), pp(v1["dr_decis_limite_inferior"]), pp(v1["dr"]), pp(v2["dr_decis"]),
                pp(v2["dr_decis_limite_inferior"])], [p(taxa_dos_eua)])  # fmt: skip

    def topo_de_5(caminho: str, parte: str | None, ordenacao: str) -> None:
        y = _json(EUA + caminho)
        y = y[parte] if parte else y
        assert y["criterio"]["acrescenta"] is False
        c, divida = (_celula(y["medida"]["celulas"], ordenacao=g) for g in (ordenacao, "alavancagem"))
        lab("nao", [p(c["precisao_5%"]), p(divida["precisao_5%"]), pp(c["dif_precisao_5_contra_alavancagem"]),
                    pp(c["dif_precisao_5_limite_inferior"])], [p(c["positivas"] / c["empresa_anos"])])  # fmt: skip

    topo_de_5("US-EXP-005-v1.json", "parte_b", "escolhida")
    partes = [c for c in _json(EUA + "US-EXP-006-v2.json")["parte_a"]["alavancagem"]["celulas"] if c["regra"][0] == "R"]
    maior = max(partes, key=lambda c: float(c["dr_decis"]))
    assert len(partes) == 6 and sum(c["dr_decis_limite_inferior"] > 0 for c in partes) == 4 and maior["regra"] == "R2a"
    lab("sem", [pp(maior["dr_decis"]), pp(maior["dr_decis_limite_inferior"])], [p(taxa_dos_eua)])
    topo_de_5("US-EXP-006-v2.json", "parte_b", "escolhida")
    topo_de_5("US-EXP-007-v1.json", None, "logit")
    celulas = _json(EUA + "US-EXP-008-v1.json")["parte_2"]["regras_e_sinais"]["celulas"]
    velho, novos = _celula(celulas, regra="congelado"), [_celula(celulas, regra=g) for g in "abcd"]
    assert all(c["dr_decis_limite_inferior"] > 0 for c in novos)
    lab("sem", [pp(velho["dr_decis"]), pp(velho["dr_decis_limite_inferior"]), pp(min(c["dr_decis"] for c in novos)),
                pp(max(c["dr_decis"] for c in novos))], [p(taxa_dos_eua)])  # fmt: skip
    topo_de_5("US-EXP-008-v1.json", "parte_3", "escolhida")
    x = _json(EUA + "US-EXP-009-v1.json")["parte_a"]
    quatro = [_celula(x["medidas"]["celulas"], sinal=g, variavel=v) for g in ("r2a", "c1")
              for v in ("roa", "crescimento_das_vendas")]  # fmt: skip
    assert all(c["intervalo_95"][0] > 0 for c in quatro)
    lab("sem", [pp(c["estimativa"]) for c in quatro[:2]] + [s(c["estimativa"], 4) for c in quatro[2:]],
        [p(x["positivas"] / x["empresa_anos"])])  # fmt: skip
    x = _json(EUA + "US-EXP-011-v1.json")
    assert x["criterio"]["leitura"] == "nao_acrescenta"
    c, divida = (_celula(x["lista"]["ordenacoes"]["celulas"], ordenacao=g) for g in ("indice", "alavancagem"))
    lab("nao", [i(c["acertos"]), i(309), i(c["empresa_anos"]), p(c["precisao"]), i(divida["acertos"]),
                p(divida["precisao"]), pp(c["dif_contra_alavancagem"]), pp(c["dif_limite_inferior"])],
        [d(x["lista"]["sorteio_acertaria"], 1)])  # fmt: skip

    def injecao(caminho: str) -> None:
        celulas = _json(caminho)["medidas"]["celulas"]
        quatro = [
            _celula(celulas, sinal="v1", mecanica=g, tamanho=t) for g in ("despesa", "receita") for t in (0.01, 0.1)
        ]
        lab("na", [i(1), i(10)] + [pp(c["diferenca"]) for c in quatro], [])

    injecao(BR + "BR-EXP-001-v1.json")
    celulas = _json(BR + "BR-EXP-004-v1.json")["medidas"]["celulas"]
    um_ano = {"mecanica": "divida_escondida", "destino": "outro_nao_circulante", "anos": 1, "tamanho": 0.4}
    juro = _celula(celulas, sinal="juro", **um_ano)
    dpo = _celula(celulas, sinal="dpo", mecanica="atraso_a_fornecedor", tamanho=30)
    mscore = max(c["fracao"] for c in celulas if c["sinal"] == "mscore" and isinstance(c["fracao"], float))
    lab("na", [i(40), p(juro["fracao"], 0), p(mscore, 0), i(30), p(dpo["fracao"], 0)], [])
    x = _json(EUA + "EUA-03-v1.json")["linha_de_base"]["registrado"]
    lab("na", [i(x["mscore_calculavel"]), i(x["nao_financeiras"])], [])
    x = _celula(_json(EUA + "US-EXP-006-v1.json")["cobertura"]["total"]["celulas"], universo="nao_financeiras")
    lab("na", [p(x[k] / x["empresa_anos"]) for k in ("R4_estrita", "R6")], [])
    injecao(EUA + "US-EXP-010-v1.json")
    return linhas


@pytest.mark.parametrize("lang", IDIOMAS)
def test_so_topicos_nas_partes_pedidas_com_o_aviso(lang: str) -> None:
    texto = _texto(lang)
    assert re.findall(r"^## (.+)$", texto, re.MULTILINE) == SECOES[lang]
    aviso = texto.partition("\n## ")[0]
    for frase in {
        "pt": ("Só tópicos", "a pedido de Roberto", "Nada foi calculado de novo", "exploratório, não registrado",
               "fora do README, do site e da API", "Um alerta não prova irregularidade", "](en/article-outline.md)"),
        "en": ("Topics only", "at Roberto's request", "Nothing was computed again", "exploratory, not registered",
               "out of the README, the site and the API", "An alert does not prove an irregularity",
               "](../artigo-esqueleto.md)"),
    }[lang]:  # fmt: skip
        assert frase in aviso, frase
    linhas = [x for n in range(1, 10) for x in _secao(lang, n).splitlines() if x]
    corridas = [x for x in linhas if x[0] not in "-|#" and not x.startswith("  ")]
    assert all(x.startswith("**") for x in corridas), corridas  # fora dos tópicos e dos quadros, só as contagens
    assert (TEXTO["pt"], TEXTO["en"]) in PARES


@pytest.mark.parametrize("lang", IDIOMAS)
def test_cada_numero_do_quadro_e_o_do_json(lang: str) -> None:
    quadro, esperado = _quadro(lang), _esperado(lang)
    assert [int(x[0]) for x in quadro] == list(range(1, len(esperado) + 1)) and {len(x) for x in quadro} == {8}
    for linha, (tipo, passou, resultado, sorteio) in zip(quadro, esperado, strict=True):
        n = linha[0]
        assert (linha[4], linha[5]) == (TIPO[lang][tipo], PASSOU[lang][passou]), n
        for celula, valores in ((linha[6], resultado), (linha[7], sorteio)):
            assert numeros(ROTULOS.sub(" ", celula), lang) == numeros(" ".join(valores), lang), (n, celula, valores)
            assert [v for v in valores if v not in celula] == [], n
            assert not valores or "](" in celula, (n, "sem link")


@pytest.mark.parametrize("lang", IDIOMAS)
def test_o_quadro_tem_todos_os_experimentos_do_laboratorio(lang: str) -> None:
    """Os que falharam também. Os que olham o que veio depois ficam separados dos que não olham."""
    arquivos = sorted((RAIZ / BR).glob("*.json")) + sorted((RAIZ / EUA).glob("*.json"))
    assert NOTAS_DO_LABORATORIO <= {p.stem for p in arquivos}
    vistos = 0
    for p in arquivos:
        if p.stem in NOTAS_DO_LABORATORIO or p.stem.startswith("PODER"):
            continue
        linhas = [x for x in _quadro(lang) if f"/{p.stem}.md" in x[6]]
        assert linhas, p.stem
        assert {x[5] != PASSOU[lang]["na"] for x in linhas} == {_json(p.relative_to(RAIZ).as_posix())["usa_desfecho"]}
        vistos += 1
    assert vistos == 17


@pytest.mark.parametrize("lang", IDIOMAS)
def test_a_contagem_escrita_e_a_do_quadro(lang: str) -> None:
    quadro = _quadro(lang)
    t = {k: sum(x[4] == v for x in quadro) for k, v in TIPO[lang].items()}
    s = {k: sum(x[5] == v for x in quadro) for k, v in PASSOU[lang].items()}
    assert sum(t.values()) == sum(s.values()) == len(quadro)
    olham, com_regra, registrados = len(quadro) - s["na"], s["sim"] + s["nao"], t["principal"] + t["secundario"]
    frases = {
        "pt": (f"**Foram {len(quadro)} testes ao todo:** {registrados} de estudos registrados "
               f"({t['principal']} perguntas principais e {t['secundario']} secundárias ou descritivas) e {t['lab']} "
               "do laboratório, todos exploratórios.",
               f"**{olham} olham o que aconteceu depois com a companhia, e {s['na']} não.**",
               f"Dos {olham}, {com_regra} tinham escrito antes o que seria passar: {s['sim']} passaram e {s['nao']} "
               f"não. Os outros {s['sem']} não tinham, ou eram só descrição."),
        "en": (f"**There were {len(quadro)} tests in all:** {registrados} from registered studies "
               f"({t['principal']} main questions and {t['secundario']} secondary or descriptive ones) and {t['lab']} "
               "from the laboratory, all exploratory.",
               f"**{olham} look at what later happened to the company, and {s['na']} do not.**",
               f"Of the {olham}, {com_regra} had written beforehand what passing would be: {s['sim']} passed and "
               f"{s['nao']} did not. The other {s['sem']} had not, or were only description."),
    }[lang]  # fmt: skip
    for frase in frases:
        assert frase in _secao(lang, 4), frase


@pytest.mark.parametrize("lang", IDIOMAS)
def test_o_que_nao_passou_e_dito_com_a_mesma_clareza(lang: str) -> None:
    linhas = {int(x[0]): x for x in _quadro(lang)}
    assert {linhas[n][5] for n in PEDEM_MAIS_QUE_A_REGRA_BOBA} == {PASSOU[lang]["nao"]}
    frases = {
        "pt": ("### O mais forte", "### O mais fraco, e o que não passou",
               "**Nenhuma das 11 linhas que pediam bater a regra boba por mais do que a sorte explica cumpriu tudo** "
               "(6, 7, 18 a 21, 25, 27, 28, 30 e 32)"),
        "en": ("### The strongest", "### The weakest, and what did not pass",
               "**None of the 11 rows that asked to beat the naive rule by more than luck explains met every "
               "condition** (6, 7, 18 to 21, 25, 27, 28, 30 and 32)"),
    }[lang]  # fmt: skip
    for frase in frases:
        assert frase in _secao(lang, 4), frase


@pytest.mark.parametrize("lang", IDIOMAS)
def test_quantas_foram_tentadas_em_cada_escolha(lang: str) -> None:
    """As tentativas de cada escolha ficam na linha do quadro: a melhor de várias tem mais chance de ter tido sorte."""
    tres = {}
    for ficha in ("003", "006", "007"):
        celulas = _json(BR + f"BR-EXP-{ficha}-v2.json")["escolha"]["medidas"]["celulas"]
        tres[ficha] = len({c["regra"] for c in celulas} - {"regra_boba", "historico"})
    quatro = len(_json(BR + "BR-EXP-009-v1.json")["escolha"]["media_de_vezes_o_sorteio"])
    sete = len(_json(EUA + "US-EXP-005-v1.json")["parte_b"]["candidatas"]["celulas"])
    seis = len(_json(EUA + "US-EXP-006-v2.json")["parte_b"]["passo_1"]["celulas"])
    variantes = len(_json(EUA + "US-EXP-008-v1.json")["parte_3"]["passo_1"]["celulas"])
    assert (tres, quatro, sete, seis, variantes) == ({"003": 3, "006": 3, "007": 3}, 4, 7, 6, 4)
    linhas = {int(x[0]): x[1] for x in _quadro(lang)}
    por_extenso = {
        "pt": {18: "a melhor de três", 19: "a melhor de três", 21: "a melhor de três", 23: "a melhor de quatro",
               25: "escolhida entre sete", 27: "escolhida entre as seis partes", 30: "a melhor de quatro"},
        "en": {18: "the best of three", 19: "the best of three", 21: "the best of three", 23: "the best of four",
               25: "chosen among seven", 27: "chosen among the six parts", 30: "the best of four"},
    }[lang]  # fmt: skip
    for n, frase in por_extenso.items():
        assert frase in linhas[n], (n, linhas[n])


@cache
def _numeros_do_arquivo(caminho: str, lang: str) -> frozenset[float]:
    return frozenset(numeros((RAIZ / caminho).read_text(encoding="utf-8"), lang))


def _blocos(lang: str, secoes: range) -> list[str]:
    """Os tópicos, com as linhas que os continuam, e as linhas dos quadros."""
    blocos: list[str] = []
    for n in secoes:
        for x in _secao(lang, n).splitlines():
            if x.startswith("  ") and blocos and not x.lstrip().startswith("- "):
                blocos[-1] += " " + x.strip()
            elif x.strip() and not x.startswith("#"):
                blocos.append(x.strip())
    return blocos


@pytest.mark.parametrize("lang", IDIOMAS)
def test_cada_numero_leva_o_link_do_arquivo_de_onde_saiu(lang: str) -> None:
    pasta = Path(TEXTO[lang]).parent.as_posix()
    contagens = [x for x in _secao(lang, 4).splitlines() if x.startswith("**")]  # contam as linhas do próprio quadro
    faltam = []
    for bloco in _blocos(lang, range(1, 7)) + _blocos(lang, range(8, 10)):
        if bloco in contagens or set(bloco) <= set("|-: "):
            continue
        limpo = re.sub(r"\((?:linhas?|rows?|6, 7)[^)]*\)|^\| \d+ \||\b11 (?:linhas|rows)\b", " ", bloco)
        achados = numeros(ROTULOS.sub(" ", limpo), lang)
        if not achados:
            continue
        links = [posixpath.normpath(f"{pasta}/{x}") for x in re.findall(r"\]\((?!http)([^)\s]+)\)", bloco)]
        assert links, bloco
        assert all((RAIZ / x).is_file() for x in links), links
        nos_arquivos = frozenset().union(*(_numeros_do_arquivo(x, lang) for x in links))
        faltam += [(x, bloco[:90]) for x in achados if x not in nos_arquivos]
    assert faltam == []


@pytest.mark.parametrize("lang", IDIOMAS)
def test_so_entram_trabalhos_ja_citados_no_repositorio_e_com_endereco(lang: str) -> None:
    linhas = [x for x in _secao(lang, 7).splitlines() if x.startswith("| ") and "---" not in x][1:]
    assert len(linhas) >= 12
    outros = "\n".join(p.read_text(encoding="utf-8") for p in sorted((RAIZ / "docs").rglob("*.md"))
                       if p.relative_to(RAIZ).as_posix() not in TEXTO.values())  # fmt: skip
    outros += (RAIZ / "README.md").read_text(encoding="utf-8")
    for x in linhas:
        obra = x.strip("|").split(" | ")[0]
        assert re.search(r"\]\((?:https://|referencias\.md|references\.md)", obra), obra
        nomes = re.findall(r"([A-Z][a-zé]+)(?: et al\.|,| e | and | \()", obra)
        anos = re.findall(r"\((\d{4})", obra)
        assert nomes and anos, obra
        assert re.search(rf"{nomes[0]}[^\n]{{0,120}}{anos[0]}", outros), obra


@pytest.mark.parametrize("lang", IDIOMAS)
def test_nenhum_nome_de_companhia_nem_a_palavra_fraude(lang: str) -> None:
    texto = _texto(lang).lower()
    casos = _json("docs/resultados_numeros.json")["casos"]
    nomes = {p for c in casos for k in ("empresa", "caso_id") for p in re.findall(r"[^\W\d_]{3,}", str(c[k]).lower())}
    comuns = {"brasil", "brasileiro", "comercial", "companhia", "depois", "grupo", "hoje"}  # palavras da língua
    assert len(nomes) > 90
    achados = [n for n in sorted(nomes - comuns) if re.search(rf"\b{re.escape(n)}\b", texto)]
    assert achados == [] and "transparently" not in texto
    assert "fraud" not in re.sub(r"\]\([^)\s]*\)", "]", texto)  # só no endereço de um trabalho citado


def test_fica_fora_do_readme_do_site_e_da_api() -> None:
    lugares = [RAIZ / x for x in ("README.md", "README.en.md", "chiocca/v2/api.py", "chiocca/v2/textos_readme.py")]
    for pasta in ("app", "lib", "components"):
        lugares += [p for p in (RAIZ / "web" / pasta).rglob("*") if p.suffix in (".ts", ".tsx", ".css", ".json")]
    assert len(lugares) > 20
    padrao = re.compile(r"artigo-esqueleto|article-outline")
    assert [p.name for p in lugares if padrao.search(p.read_text(encoding="utf-8"))] == []


@pytest.mark.parametrize(
    ("roadmap", "frase"),
    [
        ("docs/roadmap.md", "- **O artigo, sem data:** o [esqueleto](artigo-esqueleto.md)"),
        ("docs/en/roadmap.md", "- **The article, no date:** the [outline](article-outline.md)"),
    ],
)
def test_o_roadmap_leva_ao_esqueleto(roadmap: str, frase: str) -> None:
    assert frase in (RAIZ / roadmap).read_text(encoding="utf-8")


@pytest.mark.parametrize(
    ("lang", "n", "frases"),
    [
        ("pt", 1, ("uma condenação da CVM ou uma irregularidade admitida pela companhia",)),
        ("en", 1, ("a CVM conviction or an irregularity admitted by the company",)),
        (
            "pt",
            3,
            (
                "quando há escolha, os anos dela separados dos anos da medida",
                "o caixa que não rende e os juros acima do CDI",
            ),
        ),
        (
            "en",
            3,
            (
                "when there is a choice, its years kept apart from the years of the measurement",
                "cash that earns nothing and interest above the CDI",
            ),
        ),
        (
            "pt",
            4,
            (
                "Depois de uma diferença ou de um “vez”, é o limite inferior",
                "Com o sinal de %, é a taxa de acertos",
                "**O “z”** (linhas 17 e 19 a 21) mede se a ligação continua entre companhias com dívida parecida",
                "**Três condições juntas** (linhas 18 a 21)",
                "Cumprir só uma ou duas não é passar",
            ),
        ),
        (
            "en",
            4,
            (
                "After a difference or a “times”, it is the lower limit",
                "With the % sign, it is the hit rate",
                "**The “z”** (rows 17 and 19 to 21) measures whether the link continues among companies with",
                "**Three conditions together** (rows 18 to 21)",
                "Meeting only one or two is not passing",
            ),
        ),
        (
            "pt",
            5,
            (
                "49,9% dos empresa-anos de não financeiras",
                "nada corrige pelo conjunto delas",
                "**No Brasil, parte do setor financeiro entra como não financeira; nos EUA, todo ele sai.**",
                "elas ocupam 13 na da regra boba, 42 na do índice e 61 na da demora",
            ),
        ),
        (
            "en",
            5,
            (
                "49.9% of the company-years of non-financial companies",
                "nothing corrects for the whole set",
                "**In Brazil, part of the financial sector is in as non-financial; in the US, all of it is out.**",
                "they take 13 on the naive rule's, 42 on the index's and 61 on the delay's",
            ),
        ),
        ("pt", 6, ("Se a força for a mesma de 2018 a 2022", "(a secundária)", "(a primária, só descritiva)")),
        ("en", 6, ("If the strength is the same as in 2018 to 2022", "(the secondary one)", "(the primary one, only")),
        ("pt", 7, ("Os poucos números do quadro vêm desses resumos",)),
        ("en", 7, ("The few numbers in the table come from those abstracts",)),
        ("pt", 9, ("Se a parte dos EUA pode ir para o README, o site e a API: hoje ela fica fora deles.",)),
        ("en", 9, ("Whether the US part can go to the README, the site and the API: today it stays out of them.",)),
    ],
)
def test_cada_frase_diz_so_o_que_a_fonte_diz(lang: str, n: int, frases: tuple[str, ...]) -> None:
    for frase in frases:
        assert frase in _secao(lang, n), frase
