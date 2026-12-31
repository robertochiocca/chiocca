"""O rascunho curto do pré-registro da lista do motor v2, a partir do exercício de 2026 (pedido de Roberto de
28/12/2026, à noite): as datas, o acontecimento e as leituras são os dos dois braços; as chances saem do JSON da
simulação, que não mede o v2; o que já se sabia sai do resultado publicado; a opinião do agente está escrita com os
motivos; e a decisão de Roberto de 29/12/2026, esperar a avaliação do estudo 2, está no rascunho e no roadmap."""

from __future__ import annotations

import json
import re
from datetime import date
from typing import Any

import pytest

from chiocca.base import RAIZ
from chiocca.corte import data_corte
from chiocca.laboratorio.brasil import bracos_proprios as x
from tests.test_laboratorio_bracos_proprios import IDIOMAS, _faixa, _json, _n
from tests.test_pre_registro_dois_bracos import RASCUNHO as DOS_BRACOS
from tests.test_pre_registro_dois_bracos import ROADMAP, _data
from tests.test_pre_registro_dois_bracos import _secao as _dos_bracos

RASCUNHO = {
    "pt": RAIZ / "docs" / "pre-registro-motor-v2-2026-rascunho.md",
    "en": RAIZ / "docs" / "en" / "engine-v2-2026-preregistration-draft.md",
}
REGISTRADO = {"pt": RAIZ / "docs" / "pre-registro-motor-v2.md", "en": RAIZ / "docs/en/engine-v2-preregistration.md"}
ESTUDO_2 = {"pt": RAIZ / "docs" / "pre-registro-estudo-2.md", "en": RAIZ / "docs/en/study-2-preregistration.md"}
DECISAO = {
    "pt": ("Nada é registrado, e nada do v2 é medido antes da avaliação do estudo 2, a partir de 31/05/2027. Se ela "
           "mostrar associação, este texto volta, com as listas a partir do exercício de 2027. Se não mostrar, o teste "
           "próprio do v2 para ali."),
    "en": ("Nothing is registered, and nothing of v2 is measured before study 2's evaluation, from 2027-05-31 on. If "
           "it shows an association, this text comes back, with the lists from fiscal year 2027 on. If it does not, "
           "v2's own test stops there."),
}  # fmt: skip


def _texto(lang: str) -> str:
    return RASCUNHO[lang].read_text(encoding="utf-8")


def _secao(lang: str, n: int) -> str:
    return _texto(lang).split(f"\n## {n}. ", 1)[1].split("\n## ", 1)[0]


@IDIOMAS
def test_e_rascunho_e_nada_esta_congelado(lang: str) -> None:
    rotulo = {"pt": "**Rascunho, não registrado: nada aqui está congelado nem carimbado.**",
              "en": "**Draft, not registered: nothing here is frozen or timestamped.**"}  # fmt: skip
    assert rotulo[lang] in _texto(lang).split("\n## ", 1)[0]
    registros = [p for p in (RAIZ / "docs").rglob("*.json") if re.search(r"congelad|registro", p.name)]
    assert registros and not [p.name for p in registros if RASCUNHO[lang].name in p.read_text(encoding="utf-8")]


@IDIOMAS
def test_as_datas_o_acontecimento_e_as_leituras_sao_os_dos_dois_bracos(lang: str) -> None:
    duas = _json(x.DAS_DUAS)["duas_leituras"]
    z, percentil = _n(duas["corte_de_z"], 2, lang), _n(duas["percentil"], 1, lang)
    iguais = {  # as mesmas palavras nos dois textos
        "pt": ("de 03/05/2027 a 07/05/2027", "correção para menos do ano ou de um trimestre", "depois de 30/04/2030",
               "depois de 30/04/2032", "2028, 2029 e 2031", z),
        "en": ("from 2027-05-03 to 2027-05-07", "downward correction of the year or of a quarter", "after 2030-04-30",
               "after 2032-04-30", "2028, 2029 and 2031", z),
    }[lang]  # fmt: skip
    dos_bracos = DOS_BRACOS[lang].read_text(encoding="utf-8")
    for frase in iguais:
        assert frase in _secao(lang, 2) and frase in dos_bracos, frase
    assert {"pt": f"o percentil {percentil}", "en": f"the {percentil} percentile"}[lang] in _secao(lang, 2)


@IDIOMAS
def test_o_motor_e_o_congelado_e_o_teste_estava_previsto(lang: str) -> None:
    congelado = _data(date.fromisoformat(_json(RAIZ / "docs" / "motor_v2_codigo_congelado.json")["congelado_em"]), lang)
    assert congelado in _secao(lang, 3) and "motor_v2_codigo_congelado.json)" in _secao(lang, 3)
    previsto = {"pt": "| Teste prospectivo próprio do v2, com os exercícios de 2026 |",
                "en": "| Prospective test of v2's own, with fiscal years 2026 |"}[lang]  # fmt: skip
    assert previsto in REGISTRADO[lang].read_text(encoding="utf-8")


@IDIOMAS
def test_a_tabela_das_chances_sai_do_json(lang: str) -> None:
    r, taxa = _json(x.DO_MOTOR_V2), x.publicados()["taxa"]
    forca = r["vezes_a_chance_das_outras"]

    def chance(quando: str, vezes: str, leitura: str) -> str:
        return _faixa([i[quando][leitura] for i in r["linhas"] if i["efeito"] == forca[vezes]], lang)

    nomes = {"pt": ("A primeira, com 3 listas", "Uma das duas, com 5 listas"),
             "en": ("The first, with 3 lists", "Either of the two, with 5 lists")}[lang]  # fmt: skip
    esperadas, correcoes = [], {}
    for nome, n, quando in zip(nomes, r["duas_leituras"]["listas"], ("na_primeira", "ate_a_segunda"), strict=True):
        correcoes[n] = r["empresa_anos_avaliadas"][str(n)] * r["cobertura"] * taxa
        quatro = " | ".join(chance(quando, v, c) for v in ("1.5", "2.0") for c in ("ligacao", "vence"))
        dia = _data(date(2027 + n, 4, 30), lang)
        esperadas.append(f"| {nome} | {dia} | {round(correcoes[n])} | {quatro} |")
    assert [v for v in _secao(lang, 4).splitlines() if v.startswith(tuple(f"| {n}" for n in nomes))] == esperadas
    acertos = [round(v * correcoes[5] * r["na_lista"]) for v in (1, *x.VEZES_O_SORTEIO)]
    sem = _faixa([i["ate_a_segunda"]["ligacao"] for i in r["linhas"] if i["efeito"] == 1.0], lang)
    frases = {
        "pt": (f"um sorteio acertaria cerca de {acertos[0]}", f"são {acertos[1]}, e com 2, {acertos[2]}",
               f"a conta diria que há em {sem} das vezes"),
        "en": (f"a draw would hit about {acertos[0]}", f"it is {acertos[1]}, and with 2, {acertos[2]}",
               f"it would say there is one {sem} of the time"),
    }[lang]  # fmt: skip
    assert not [f for f in frases if f not in _secao(lang, 4)]


@IDIOMAS
def test_o_que_ja_se_sabia_sai_do_resultado_publicado(lang: str) -> None:
    p = _json(x.DO_MOTOR_V2)["publicado_do_v2"]
    de, ate = p["intervalo_95_pp"]
    suposta = {k: _n(v, 2, lang) for k, v in p["a_suposicao_daria_pp"].items()}
    assert ate < p["a_suposicao_daria_pp"]["1.5"] < 1.2 * ate and p["a_suposicao_daria_pp"]["2.0"] > 2 * ate
    ja = {
        "pt": (f"acertou {p['acertos']} das {p['acontecimentos']} em {p['em_alerta']} alertas",
               f"um sorteio acertaria {_n(p['um_sorteio_acertaria'], 1, lang)}",
               f"+{_n(p['diferenca_pp'], 2, lang)} ponto percentual, com o intervalo de 95% de −{_n(-de, 2, lang)} a "
               f"+{_n(ate, 2, lang)}"),
        "en": (f"hit {p['acertos']} of the {p['acontecimentos']} in {p['em_alerta']} alerts",
               f"a draw would hit {_n(p['um_sorteio_acertaria'], 1, lang)}",
               f"+{_n(p['diferenca_pp'], 2, lang)} percentage points, with the 95% interval from −{_n(-de, 2, lang)} "
               f"to +{_n(ate, 2, lang)}"),
    }[lang]  # fmt: skip
    assert not [f for f in ja if f not in _secao(lang, 5)]
    borda = {
        "pt": (f"+{suposta['1.5']}, logo acima do fim desse intervalo", f"+{suposta['2.0']}, bem fora dele"),
        "en": (f"+{suposta['1.5']}, just above the end of that interval", f"+{suposta['2.0']}, well outside it"),
    }[lang]
    assert not [f for f in borda if f not in _secao(lang, 6)]


@IDIOMAS
def test_a_opiniao_do_agente_esta_no_comeco_e_tem_os_motivos(lang: str) -> None:
    opiniao = {"pt": "A opinião do agente: dá para fazer, mas agora não vale a pena.",
               "en": "The agent's opinion: it can be done, but it is not worth it now."}[lang]  # fmt: skip
    assert opiniao in _texto(lang).split("\n## ", 1)[0]
    motivos = [v[:3] for v in _secao(lang, 6).splitlines() if re.match(r"\d+\. ", v)]
    assert motivos == ["1. ", "2. ", "3. ", "4. "]
    # a força do teste de 2027 para o v2 é a que o pré-registro dele escreveu
    forca = {"pt": "de 0,53 para 2,0", "en": "0.53 for 2.0"}[lang]
    assert forca in REGISTRADO[lang].read_text(encoding="utf-8") and "53%" in _secao(lang, 6)


@IDIOMAS
def test_a_decisao_de_roberto_e_esperar(lang: str) -> None:
    """A opção (a), decidida em 29/12/2026: no começo do texto, na seção 8 e no roadmap, com o registro em branco."""
    rotulo = {"pt": "**Decidido por Roberto em 29/12/2026: esperar.** ",
              "en": "**Decided by Roberto on 2026-12-29: wait.** "}[lang]  # fmt: skip
    assert rotulo + DECISAO[lang] in _texto(lang).split("\n## ", 1)[0]
    saidas = [v for v in _secao(lang, 8).splitlines() if v.startswith("- (")]
    escolhida = {"pt": "**Escolhida em 29/12/2026.**", "en": "**Chosen on 2026-12-29.**"}[lang]
    assert [(v[:5], escolhida in v) for v in saidas] == [("- (a)", True), ("- (b)", False), ("- (c)", False)]
    corpo = _secao(lang, 9).split("\n", 1)[1].strip()
    assert corpo == {"pt": "Em branco: nada foi registrado.", "en": "Blank: nothing was registered."}[lang]


@IDIOMAS
def test_se_o_texto_voltar_a_conta_e_as_datas_mudam(lang: str) -> None:
    """O critério é o resultado que o estudo 2 já registrou com esse nome, e não outro. Com as listas a partir do
    exercício de 2027, a primeira só sai depois do corte dele, e cada leitura perde uma lista."""
    s = _secao(lang, 7)
    criterio = {"pt": '"associação positiva"', "en": '"positive association"'}[lang]
    assert criterio in ESTUDO_2[lang].read_text(encoding="utf-8") and criterio in s
    mes = {"pt": "maio de 2028", "en": "May 2028"}[lang]
    corte = data_corte(date(2027, 12, 31))
    assert (corte.year, corte.month + 1) == (2028, 5) and mes in s
    frases = {
        "pt": ("dos exercícios de 2027 a 2030", "uma a menos em cada leitura", "a chance da seção 4 é refeita"),
        "en": ("of fiscal years 2027 to 2030", "one fewer in each reading", "the chance of section 4 is redone"),
    }
    assert not [f for f in frases[lang] if f not in s]


@IDIOMAS
def test_as_outras_paginas_apontam_para_o_rascunho(lang: str) -> None:
    link = f"]({RASCUNHO[lang].name})"
    (setima,) = [v for v in _dos_bracos(lang, 13).splitlines() if v.startswith("7. ")]
    (fase,) = [v for v in ROADMAP[lang].read_text(encoding="utf-8").splitlines()
               if v.startswith({"pt": "- **Fase 7,", "en": "- **Phase 7,"}[lang])]  # fmt: skip
    assert link in setima and link in fase
    decidiu = {"pt": "em 29/12/2026, Roberto decidiu esperar a avaliação do estudo 2",
               "en": "on 2026-12-29, Roberto decided to wait for study 2's evaluation"}[lang]  # fmt: skip
    assert decidiu in setima and decidiu in fase
    assert not re.search("ainda não existe|does not exist yet|agora não vale a pena|not worth it now", fase)


@pytest.mark.parametrize("lang", ["pt", "en"])
def test_os_links_existem(lang: str) -> None:
    alvos = [a for a in re.findall(r"\]\(([^)#\s]+)\)", _texto(lang)) if not a.startswith("https://")]
    assert len(alvos) >= 5 and all((RASCUNHO[lang].parent / a).resolve().is_file() for a in alvos)


def test_o_json_nao_mede_o_v2() -> None:
    r: dict[str, Any] = json.loads(x.DO_MOTOR_V2.read_text(encoding="utf-8"))
    assert "o v2 não é medido em nenhum exercício" in r["o_que_e"]
    assert list(r["entradas"]) == ["sinais_do_estudo_1"]
