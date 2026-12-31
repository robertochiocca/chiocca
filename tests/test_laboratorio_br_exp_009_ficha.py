"""A ficha do BR-EXP-009, o índice de pesos iguais, versão 2: três mudanças, cada uma sozinha e as três juntas. Escrita
como rascunho em 27/12/2026 (item 3 da mensagem de Roberto de 26/12/2026) e aprovada por Roberto no mesmo dia, com dois
acréscimos: a simulação de uma variante melhor de verdade e a Europa como primeira prova possível. Aqui, a ficha é
conferida contra os resultados já publicados, a contagem dos setores, a simulação e o rascunho da confirmação dos
EUA."""

from __future__ import annotations

import json
import re
from statistics import NormalDist
from typing import Any

import pytest

from chiocca.base import RAIZ
from chiocca.formato import decimal, inteiro, pct
from chiocca.laboratorio import brasil, ficha_br, registro, saida
from chiocca.laboratorio.brasil import indice_de_pesos, indice_v2, simulacao_indice_v2
from chiocca.laboratorio.brasil.br_exp_009_textos import NOMES
from chiocca.laboratorio.eua import para_o_br_exp_008
from tests.test_v2_docs import numeros

FICHA = ficha_br.PASTA / "BR-EXP-009-v1.json"
FILA = {"pt": RAIZ / "docs" / "laboratorio-brasil.md", "en": RAIZ / "docs" / "en" / "brazil-lab.md"}
DA_CONFIRMACAO = RAIZ / "docs" / "pre-registro-confirmacao-eua-rascunho.md"


def _le(caminho: str) -> dict[str, Any]:
    r: dict[str, Any] = json.loads((RAIZ / caminho).read_text(encoding="utf-8"))
    return r


def _texto(lingua: str) -> str:
    f = registro.le(FICHA)
    partes = [f[c][lingua] for c in registro.TEXTOS]
    partes += [x[lingua] for c in registro.LISTAS for x in f[c]]
    partes += [x[k][lingua] for x in f["decisoes"] for k in ("tema", "decisao")]
    return "\n".join(partes)


def _tem(frases: dict[str, tuple[str, ...]]) -> None:
    for lingua, lista in frases.items():
        texto = _texto(lingua)
        for frase in lista:
            assert frase in texto, frase


def test_a_ficha_foi_aprovada_com_dois_acrescimos_e_tem_modulo() -> None:
    f = registro.le(FICHA)
    assert ficha_br.problemas_da_ficha(f, FICHA.name) == [] and ficha_br.problemas_da_fila() == []
    assert (f["id"], f["versao"], f["sequencia"], f["aprovacao"]["data"]) == ("BR-EXP-009", 1, 12, "2026-12-27")
    assert (f["usa_desfecho"], f["usa_aaer"], f["semente"], f["reamostragens"]) == (True, False, 20261227, 10000)
    assert brasil.EXPERIMENTOS["BR-EXP-009"] == "br_exp_009" and "emendas" not in f
    for lingua, (palavras, acrescimos, fim, rascunho) in {
        "pt": ("com estas palavras: “BR-EXP-009: APROVADA.", "Com dois acréscimos na ficha, antes de rodar",
               "não meça em lugar nenhum.”", "rascunho"),
        "en": ("in these words (translated): “BR-EXP-009: APPROVED.", "With two additions to the card, before running",
               "do not measure it anywhere.”", "draft"),
    }.items():  # fmt: skip
        mensagem = f["aprovacao"]["mensagem"][lingua]
        assert palavras in mensagem and acrescimos in mensagem and mensagem.endswith(fim)
        assert rascunho not in f["titulo"][lingua]


def test_os_dois_acrescimos_estao_na_ficha() -> None:
    _tem({
        "pt": ("em quantas vezes uma variante melhor de verdade seria a escolhida e passaria pela porta, "
               "se ela acertasse 1,25 e 1,5 vez o que a versão 1 acerta",
               "a primeira prova possível é a Europa, com ficha própria, "
               "se o reconhecimento dos dados dela mostrar que eles servem"),
        "en": ("how often a variant that is really better would be the chosen one and pass the gate, "
               "if it hit 1.25 and 1.5 times what version 1 hits",
               "the first possible proof is Europe, with a card of its own, "
               "if the reconnaissance of its data shows that they serve"),
    })  # fmt: skip


@pytest.mark.parametrize("g", ["pt", "en"])
def test_a_tabela_da_simulacao_e_a_do_json(g: str) -> None:
    s, r = registro.le(FICHA)["simulacao"], _le("docs/laboratorio/brasil/simulacoes/BR-EXP-009-v1.json")
    assert r["usa_desfecho"] is False and r["simulacoes"] == simulacao_indice_v2.SIMULACOES
    assert [(x["variante"], x["fator"]) for x in r["linhas"]] == [
        (v, f) for v in indice_v2.VARIANTES for f in simulacao_indice_v2.FATORES
    ]
    assert [x["valores"] for x in s["linhas"]] == [[x["escolhida"], x["escolhida_e_passa"]] for x in r["linhas"]]
    vezes = {1.25: {"pt": "1,25 vez", "en": "1.25 times"}, 1.5: {"pt": "1,5 vez", "en": "1.5 times"}}
    assert [[c[g] for c in x["rotulo"]] for x in s["linhas"]] == [
        [NOMES[g][x["variante"]], vezes[x["fator"]][g]] for x in r["linhas"]
    ]
    texto = "\n".join(x[g] for x in s["explicacao"])
    faixas = [[x["escolhida_e_passa"] for x in r["linhas"] if x["fator"] == f] for f in simulacao_indice_v2.FATORES]
    acertos = r["premissas"]["acertos_esperados"]
    quase_a_mesma = (indice_v2.SETOR, indice_v2.COM_ALAVANCAGEM)
    for x in (
        inteiro(r["simulacoes"], g),
        pct(r["nenhuma_melhor"]["passa"], g),
        *(pct(f(faixa), g) for faixa in faixas for f in (min, max)),
        *(inteiro(acertos[k]["brasil"], g) for k in ("versao_1", "regra_boba")),
        *(decimal(acertos[k]["eua"], g, 1) for k in ("versao_1", "regra_boba")),
        *(inteiro(d["na_lista"], g) for d in r["listas"].values()),
        *(inteiro(d["em_comum_com_a_versao_1"][v], g) for d in r["listas"].values() for v in quase_a_mesma),
        pct(max(x["maior_chance"] for x in r["linhas"] if x["variante"] in quase_a_mesma and x["fator"] == 1.25), g),
        {"pt": "passar pela porta não prova", "en": "passing the gate does not prove"}[g],
    ):
        assert x in texto, x


def test_a_escolha_so_usa_o_brasil_de_2010_a_2016_e_os_eua_de_2011_a_2016() -> None:
    f = registro.le(FICHA)
    assert f["exercicios"] == {"de": 2010, "ate": 2016}
    assert tuple(int(a) for a in para_o_br_exp_008.publicado()) == tuple(range(2011, 2017))

    def anos(prefixo: str) -> set[int]:
        return {int(e.rsplit("_", 1)[1]) for e in f["entradas"] if e.startswith(prefixo)}

    assert anos("base_contas_") == set(range(2010, 2017))
    assert (anos("copia_dfp_"), anos("copia_itr_")) == (set(range(2010, 2018)), set(range(2011, 2018)))
    resto = {e for e in f["entradas"] if not e.startswith(("base_contas_", "copia_"))}
    assert resto == {"base_empresa_ano", "sinais_do_estudo_1", "leitura_correcoes", "cdi_sgs4389", "tabela_eua",
                     "fsds", "indice_congelado"}  # fmt: skip
    _tem({
        "pt": ("Nenhum exercício de 2017 em diante é lido com o acontecimento",
               "A DFP e o ITR de 2017 entram só como o ano seguinte de 2016",
               "2018 a 2024 não prova nada sobre elas"),
        "en": ("No fiscal year from 2017 on is read with the event",
               "The DFP and the ITR of 2017 enter only as the year after 2016",
               "2018 to 2024 proves nothing about them"),
    })  # fmt: skip


def test_sao_so_tres_mudancas_cada_uma_sozinha_e_as_tres_juntas() -> None:
    for lingua, comecos in {
        "pt": ("a) O setor.", "b) A alavancagem.", "c) A posição na fila.", "As três juntas:"),
        "en": ("a) The sector.", "b) Leverage.", "c) The position in the queue.", "All three together:"),
    }.items():
        parametros = [p[lingua] for p in registro.le(FICHA)["parametros"]]
        assert [sum(p.startswith(c) for p in parametros) for c in comecos] == [1, 1, 1, 1]
        assert not any(re.match(r"[d-z]\) ", p) for p in parametros)
    _tem({
        "pt": ("Nenhum peso é aprendido", "só depois o negativo vira zero", "com o mesmo peso de um ingrediente",
               "a parte das companhias com valor menor, mais metade das que têm o mesmo valor"),
        "en": ("No weight is learned", "only then does the negative become zero",
               "with the same weight as one ingredient",
               "the share of companies with a smaller value, plus half of those with the same value"),
    })  # fmt: skip


def test_por_que_a_mediana_sai_antes_de_zerar_o_negativo() -> None:
    """Com o zero antes, a mediana do grupo daria zero: em cinco dos seis ingredientes, mais da metade tem zero."""
    c = _le("docs/laboratorio/brasil/conferencias/BR-EXP-008-v1.json")["ingredientes"]["brasil"]
    acima = [c["por_ingrediente"][k]["acima_de_zero"] for k in indice_de_pesos.INGREDIENTES]
    assert (len(acima), sum(2 * n < c["empresa_anos"] for n in acima)) == (6, 5)
    _tem(
        {
            "pt": ("em cinco dos seis ingredientes, mais da metade das empresa-anos do Brasil tem zero",),
            "en": ("in five of the six ingredients, more than half of Brazil's company-years have zero",),
        }
    )


def test_os_numeros_dos_setores_saem_da_contagem() -> None:
    c = _le("docs/laboratorio/brasil/conferencias/BR-EXP-009-v1.json")
    brasil_, eua = c["brasil"]["2010-2016"], c["eua"]["2011-2016"]
    de_10, de_15, de_20, de_30 = brasil_["por_minimo"]
    assert [x["minimo"] for x in brasil_["por_minimo"]] == [10, 15, 20, 30] and eua["por_minimo"][0]["minimo"] == 10
    (menos, mais), (sem_menos, sem_mais) = de_10["grupos_por_exercicio"], de_10["sem_grupo_por_exercicio"]
    assert de_30["grupos_por_exercicio"] == [3, 3]
    for g, frases in {
        "pt": ("{com} das {n} empresa-anos têm um grupo ({p10}), em {a} a {b} setores por exercício",
               "de {c} a {d} por exercício, são comparadas com todas",
               "Com 15, são {p15}; com 20, {p20}; com 30, {p30}",
               "Nos EUA, com 10, são {e10}", "Em {h} das {n} empresa-anos do Brasil, o setor é o do cadastro de hoje"),
        "en": ("{com} of the {n} company-years have a group ({p10}), in {a} to {b} sectors per fiscal year",
               "{c} to {d} per fiscal year, are compared with all",
               "With 15, it is {p15}; with 20, {p20}; with 30, {p30}", "In the US, with 10, it is {e10}",
               "In {h} of Brazil's {n} company-years, the sector is today's register"),
    }.items():  # fmt: skip
        p10, p15, p20, p30, e10 = (f"{decimal(100 * x['parte'], g, 1)}%"
                                   for x in (de_10, de_15, de_20, de_30, eua["por_minimo"][0]))  # fmt: skip
        valores = {"com": inteiro(de_10["empresa_anos_com_grupo"], g), "n": inteiro(brasil_["empresa_anos"], g),
                   "p10": p10, "p15": p15, "p20": p20, "p30": p30, "e10": e10, "a": menos, "b": mais, "c": sem_menos,
                   "d": sem_mais, "h": brasil_["setor_do_cadastro_de_hoje"]}  # fmt: skip
        texto = _texto(g)
        for frase in frases:
            assert frase.format(**valores) in texto, frase.format(**valores)


@pytest.mark.parametrize("g", ["pt", "en"])
def test_o_que_ja_se_sabia_sai_dos_resultados_publicados(g: str) -> None:
    r8 = _le("docs/laboratorio/brasil/resultados/BR-EXP-008-v1.json")
    v1, boba = (next(c for c in r8["fora_da_dobra"]["medidas"]["celulas"] if c["regra"] == x)
                for x in ("simples", "regra_boba"))  # fmt: skip
    r6 = _le("docs/laboratorio/brasil/resultados/BR-EXP-006-v2.json")["candidatas"]["indice"]["medida"]["medidas"]
    no_6 = next(c for c in r6["celulas"] if c["regra"] == "indice")
    r11 = _le("docs/laboratorio/resultados/US-EXP-011-v1.json")
    lista = r11["lista"]
    us = {c["ordenacao"]: c for c in lista["ordenacoes"]["celulas"]}
    publicado = para_o_br_exp_008.publicado().values()
    valores = {
        "v1": v1["eventos_em_alerta"], "a1": v1["em_alerta"], "b": boba["eventos_em_alerta"], "ab": boba["em_alerta"],
        "t": f"{decimal(100 * v1['taxa_de_base'], g, 2)}%", "e": v1["eventos"], "m": inteiro(v1["empresa_anos"], g),
        "i6": no_6["eventos_em_alerta"], "a6": no_6["em_alerta"], "u": us["indice"]["acertos"],
        "l": inteiro(lista["empresa_anos"], g), "ua": us["alavancagem"]["acertos"],
        "s": decimal(lista["sorteio_acertaria"], g, 1), "neua": inteiro(sum(x["empresa_anos"] for x in publicado), g),
        "peua": sum(x["positivas"] for x in publicado),
    }  # fmt: skip
    assert (valores["u"], valores["ua"], valores["l"].replace(",", ".")) == (68, 56, "1.692")
    assert r11["criterio"]["leitura"] == "nao_acrescenta"
    frases = {
        "pt": ("a versão 1 acertou {v1} em {a1} alertas, a regra boba acertou {b} em {ab}, e um sorteio acertaria {t}",
               "ela acertou {i6} em {a6}, e a vantagem pode ser só sorte",
               "ela acertou {u} em {l}, a alavancagem acertou {ua}, e um sorteio acertaria {s}",
               "Cumpriu uma das duas condições, e a leitura foi “não acrescenta”",
               "O acontecimento pode ser visto em {m} delas e aconteceu em {e}", "{neua}, com {peua} acontecimentos"),
        "en": ("version 1 hit {v1} in {a1} alerts, the naive rule hit {b} in {ab}, and a draw would hit {t}",
               "it hit {i6} in {a6}, and the advantage may be just luck",
               "it hit {u} in {l}, leverage hit {ua}, and a draw would hit {s}",
               "It met one of the two conditions, and the reading was “does not add”",
               "The event can be seen in {m} of them and happened in {e}", "{neua}, with {peua} events"),
    }  # fmt: skip
    texto = _texto(g)
    for frase in frases[g]:
        assert frase.format(**valores) in texto, frase.format(**valores)


def test_a_prova_fica_para_2026_em_diante_e_a_ficha_diz_onde_esbarra() -> None:
    """As datas são as do rascunho da confirmação dos EUA; o corte com três braços é o da mesma conta dos dois."""
    confirmacao = DA_CONFIRMACAO.read_text(encoding="utf-8")
    assert "Até a final, a reserva do laboratório continua: nenhum experimento do laboratório lê" in confirmacao
    assert "a final com os de 2025 a 2029, depois de 30/04/2031" in confirmacao and "até 31/03/2027" in confirmacao
    dois, tres = (NormalDist().inv_cdf(1 - 0.05 / k) for k in (2, 3))
    assert (round(dois, 2), round(tres, 2)) == (1.96, 2.13)
    _tem({
        "pt": ("Só do exercício de 2026 em diante, nos dois países, com um pré-registro próprio",
               "Nos EUA, a prova esbarra na reserva e na confirmação",
               "usa os exercícios de 2025 a 2029 e o mesmo acontecimento",
               "depois de 30/04/2031", "congelar a fórmula, o código e o pré-registro até 31/03/2027",
               "não entra na confirmação e não muda o texto, o código nem os cortes dela",
               "No Brasil, a prova esbarra no lacre", "de 1,96 para 2,13"),
        "en": ("Only from fiscal year 2026 on, in both countries, with a pre-registration of its own",
               "In the US, the proof collides with the reserve and with the confirmation",
               "uses fiscal years 2025 to 2029 and the same event",
               "after 2031-04-30", "freeze the formula, the code and the pre-registration by 2027-03-31",
               "does not enter the confirmation and does not change its text, its code or its cuts",
               "In Brazil, the proof collides with the seal", "from 1.96 to 2.13"),
    })  # fmt: skip


def test_a_porta_e_as_escolhas_do_agente_estao_a_vista() -> None:
    _tem({
        "pt": ("Hipótese do agente, escrita antes de rodar",
               "São propostas, e Roberto pode trocar qualquer uma antes de aprovar",
               "acertar mais que a versão 1, mais que a regra boba e mais que o sorteio",
               "Nenhuma outra variante entra no lugar dela", "Só com a aprovação de Roberto gravada na ficha"),
        "en": ("The agent's hypothesis, written before running",
               "They are proposals, and Roberto can change any of them before approving",
               "hits more than version 1, more than the naive rule and more than the draw",
               "No other variant takes its place", "Only with Roberto's approval recorded in the card"),
    })  # fmt: skip
    for lingua in ("pt", "en"):
        assert not re.search(r"fraud", _texto(lingua), re.IGNORECASE)


def test_os_documentos_gerados_em_pt_e_en_com_os_mesmos_numeros() -> None:
    f = registro.le(FICHA)
    textos = {}
    for lingua, caminho in ficha_br.caminhos_dos_documentos(f).items():
        textos[lingua] = caminho.read_text(encoding="utf-8")
        assert textos[lingua] == ficha_br.documento(f, lingua), lingua
        assert any(caminho.is_relative_to(p) for p in saida.PUBLICADOS)
    assert numeros(textos["pt"], "pt") == numeros(textos["en"], "en")


def test_a_fila_diz_quando_ela_foi_aprovada() -> None:
    for lingua, (link, aprovada) in {
        "pt": ("[ficha v1](laboratorio/brasil/BR-EXP-009-v1.md)",
               "escrita como rascunho em 27/12/2026 e aprovada por Roberto no mesmo dia, com dois acréscimos"),
        "en": ("[card v1](lab/brazil/BR-EXP-009-v1.md)",
               "written as a draft on 2026-12-27 and approved by Roberto on the same day, with two additions"),
    }.items():  # fmt: skip
        linhas = FILA[lingua].read_text(encoding="utf-8").splitlines()
        (linha,) = [x for x in linhas if x.startswith("- **BR-EXP-009 ·")]
        assert link in linha and aprovada in linha
