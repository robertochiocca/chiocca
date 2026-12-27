"""O resultado do BR-EXP-006, versão 2: rodou uma vez, depois de enviada a ficha; os documentos e o relatório curto são
iguais aos gerados, em PT e EN; e a página do laboratório, a dos dados novos e o roadmap dizem os números do JSON."""

from __future__ import annotations

import copy
import json
import re
from typing import Any

import pytest

from chiocca.base import RAIZ
from chiocca.formato import decimal, pct
from chiocca.laboratorio import ficha_br, registro, saida
from chiocca.laboratorio.brasil import br_exp_006 as x
from chiocca.laboratorio.brasil import br_exp_006_textos as textos
from chiocca.laboratorio.brasil import medida_unica as mu
from tests.test_laboratorio_br_exp_003 import frases
from tests.test_laboratorio_decisoes_br import _bloco
from tests.test_v2_docs import numeros

EXECUCAO = "76b6764fc35f0777e2f7e85eb6d7fbcdb3c3dc50"  # o commit da ficha aprovada, já no GitHub quando rodou
FILA = {"pt": RAIZ / "docs" / "laboratorio-brasil.md", "en": RAIZ / "docs" / "en" / "brazil-lab.md"}
ROADMAP = {"pt": RAIZ / "docs" / "roadmap.md", "en": RAIZ / "docs" / "en" / "roadmap.md"}
NOVOS = {"pt": RAIZ / "docs" / "dados-novos.md", "en": RAIZ / "docs" / "en" / "new-data.md"}


@pytest.fixture(scope="module")
def res() -> Any:
    return json.loads((ficha_br.RESULTADOS / f"{x.ID}-v{x.VERSAO}.json").read_text(encoding="utf-8"))


def _regras(parte: Any) -> dict[str, Any]:
    return {c["regra"]: c for c in parte["medidas"]["celulas"]}


def _na_medida(res: Any, candidata: str) -> dict[str, Any]:
    return _regras(res["candidatas"][candidata]["medida"])


def test_o_resultado_e_o_da_ficha_aprovada_e_rodou_uma_vez(res: Any) -> None:
    assert saida.problemas(res) == [] and res["usa_desfecho"]
    assert res["execucao"]["commit"] == EXECUCAO
    ficha = registro.le(ficha_br.PASTA / f"{x.ID}-v{x.VERSAO}.json")
    assert (res["execucao"]["semente"], res["execucao"]["reamostragens"]) == (ficha["semente"], ficha["reamostragens"])
    assert {k: v["sha256"] for k, v in res["execucao"]["entradas"].items()} == ficha_br.entradas_vigentes(ficha)
    [log] = sorted(ficha_br.RESULTADOS.glob(f"{x.ID}-*.log"))
    assert log.name == "BR-EXP-006-v2-execucao-2026-12-26.log"
    assert log.read_text(encoding="utf-8").splitlines() == [
        f"BR-EXP-006: a de conduta escolhida em 2011 a 2016 é {res['escolha']['escolhida']}",
        "BR-EXP-006: resultado gravado em docs/laboratorio/brasil/resultados/BR-EXP-006-v2.json",
        "EXIT 0",
    ]


def test_as_duas_leituras_sao_as_escritas_antes(res: Any) -> None:
    escolha = _regras(res["escolha"])
    assert res["escolha"]["escolhida"] == max(x.CONDUTA, key=lambda c: escolha[c]["precisao"])
    assert set(res["candidatas"]) == {"conduta", "indice"}
    for candidata, c in res["candidatas"].items():
        assert c["leitura"] == mu.leitura(*c["condicoes"].values()), candidata
        # com duas candidatas, o corte é o mais duro (item 4c da decisão de Roberto de 25/12/2026)
        assert c["medida"]["corte_de_z"] == 1.96, candidata
        # só a candidata e as duas regras a vencer foram medidas em 2018 a 2022
        assert set(_na_medida(res, candidata)) == {c["candidata"], *mu.A_VENCER}
    # as duas foram medidas no mesmo dado: as regras a vencer são iguais nas duas tabelas
    conduta, indice = _na_medida(res, "conduta"), _na_medida(res, "indice")
    assert all(conduta[r] == indice[r] for r in mu.A_VENCER)
    assert conduta["demora"]["eventos"] == indice["indice"]["eventos"]


def test_documento_e_relatorio_curto_iguais_aos_gerados_em_pt_e_en(res: Any) -> None:
    for gera, destinos in ((x.documento, x.DOCUMENTOS), (x.relatorio, x.RELATORIOS)):
        for lang, destino in destinos.items():
            texto = gera(res, lang)
            assert destino.read_text(encoding="utf-8") == texto, destino.name
            assert not re.search("fraud|Índice Chiocca|Chiocca Index", texto, re.IGNORECASE), destino.name
            assert not re.search(r"\bnan\b|\bNone\b|[{}]|cd_cvm", texto), destino.name
            for f in frases(texto):  # quem usa a leitura "acrescenta" diz, na mesma frase, que não venceu
                assert not re.search(r"\b(só acrescenta|only adds)\b", f) or re.search("não venceu|did not beat", f), f
        assert numeros(gera(res, "pt"), "pt") == numeros(gera(res, "en"), "en")


def test_o_tamanho_do_resultado_refeito_a_mao(res: Any) -> None:
    """Quantos trimestres um sorteio, o dobro e o triplo da chance dariam, sem usar a função do relatório."""
    demora, indice = _na_medida(res, "conduta")["demora"], _na_medida(res, "indice")["indice"]
    esperado = {}
    for nome, c in (("demora", demora), ("indice", indice)):
        n, a, e = c["empresa_anos"], c["em_alerta"], c["eventos"]
        chance = {k: e / (n - a + k * a) for k in (1, 2, 3)}  # a chance de quem não está em alerta
        esperado[nome] = {k: k * a * p for k, p in chance.items()}
    assert esperado["demora"][2] < demora["eventos_em_alerta"] < esperado["demora"][3]
    assert esperado["indice"][1] < indice["eventos_em_alerta"] < esperado["indice"][2]
    texto = {lang: x.relatorio(res, lang) for lang in ("pt", "en")}
    for lang, t in texto.items():
        assert all(decimal(v, lang) in t for e in esperado.values() for v in e.values()), lang
    simulacao = json.loads(x.SIMULACAO.read_text(encoding="utf-8"))["linhas"]
    for efeito in (2.0, 3.0):
        v = sorted(c["vence"] for c in simulacao if c["efeito"] == efeito)
        assert f"{pct(v[0], 'pt')} a {pct(v[-1], 'pt')}" in texto["pt"]
        assert f"{pct(v[0], 'en')} to {pct(v[-1], 'en')}" in texto["en"]


def test_o_sorteio_da_escolha_sai_em_faixa_e_nao_entrega_o_total(res: Any) -> None:
    """O total de 2011 a 2016 é escondido: a regra dos motivos tirou menos de 5. A faixa usa só números públicos."""
    assert {c["eventos"] for c in _regras(res["escolha"]).values()} == {None}
    publica = json.loads(textos.ACONTECIMENTOS.read_text(encoding="utf-8"))["trimestre_para_menos"]["periodos"]
    p = publica["2011-2016"]
    assert p["empresa_anos"] == _regras(res["escolha"])["demora"]["empresa_anos"]
    de, ate = ((p["antes"] - k) / p["empresa_anos"] for k in (4, 1))
    assert textos.sorteio_da_escolha() == (de, ate)
    assert f"acertaria de {pct(de, 'pt', 2)} a {pct(ate, 'pt', 2)}" in x.relatorio(res, "pt")
    assert f"would hit {pct(de, 'en', 2)} to {pct(ate, 'en', 2)}" in x.relatorio(res, "en")


def test_o_relatorio_so_sai_se_as_afirmacoes_valerem_no_resultado(res: Any) -> None:
    assert textos.premissas_da_leitura(res) == []
    outro = copy.deepcopy(res)
    outro["candidatas"]["indice"]["medida"]["contra"]["historico"]["limite_inferior"] = 0.01
    [falha] = textos.premissas_da_leitura(outro)
    assert falha.startswith("o índice acertou mais que o sorteio")
    with pytest.raises(ValueError, match="o índice acertou mais que o sorteio"):
        x.relatorio(outro, "pt")


@pytest.mark.parametrize("lang", ["pt", "en"])
def test_a_fila_e_o_roadmap_dizem_o_resultado_com_os_numeros_do_json(res: Any, lang: str) -> None:
    d, i = _na_medida(res, "conduta")["demora"], _na_medida(res, "indice")["indice"]
    p, s, q = (pct(v, lang, 2) for v in (d["precisao"], d["taxa_de_base"], i["precisao"]))
    bloco = _bloco(lang, x.ID)
    esperadas = {
        "pt": (f"pôs {d['em_alerta']} empresa-anos em alerta e acertou {d['eventos_em_alerta']} dos {d['eventos']} "
               f"trimestres para menos, mais que um sorteio ({p} contra {s})",
               f"O índice, com pesos iguais, acertou {i['eventos_em_alerta']} em {i['em_alerta']} ({q})",
               "Nenhuma das duas venceu nem cumpriu a leitura intermediária", "pode ser só sorte",
               "o v3 não parte de nenhuma das duas", "(laboratorio/brasil/resultados/BR-EXP-006-v2.md)",
               "(laboratorio/brasil/relatorios/BR-EXP-006-v2.md)"),
        "en": (f"put {d['em_alerta']} company-years in alert and hit {d['eventos_em_alerta']} of the {d['eventos']} "
               f"downward quarters, more than a draw ({p} against {s})",
               f"The index, with equal weights, hit {i['eventos_em_alerta']} in {i['em_alerta']} ({q})",
               "Neither of the two won or met the intermediate reading", "may be just luck",
               "v3 starts from neither of the two", "(lab/brazil/results/BR-EXP-006-v2.md)",
               "(lab/brazil/reports/BR-EXP-006-v2.md)"),
    }[lang]  # fmt: skip
    assert [f for f in esperadas if f not in bloco] == []
    assert not re.search("Ainda não rodou|has not run yet", bloco)
    roadmap = {
        "pt": "nem a conduta da companhia nem o índice passaram",
        "en": "neither the company's conduct nor the index passed",
    }
    assert roadmap[lang] in ROADMAP[lang].read_text(encoding="utf-8")


def test_o_trimestre_para_menos_de_2018_a_2022_esta_gasto() -> None:
    """A ficha aprovada diz: depois da medida única, nenhum outro sinal é medido contra ele. No laboratório, só o
    BR-EXP-006 mede com esse desfecho; os outros quatro módulos que o citam só leem as contagens públicas."""
    pasta = RAIZ / "chiocca" / "laboratorio" / "brasil"
    citam = {p.stem for p in pasta.glob("*.py") if '"trimestre_para_menos"' in p.read_text(encoding="utf-8")}
    assert citam == {"br_exp_006", "br_exp_006_textos", "bracos_proprios", "simulacao_dados_novos", "simulacao_v2"}
    assert x.plano(com_o_indice=True).desfecho == "trimestre_para_menos"
    gasto = {
        "pt": "**O trimestre reapresentado para menos de 2018 a 2022 está gasto**",
        "en": "**The quarter restated downward of 2018 to 2022 is spent**",
    }
    novos = {"pt": "o de 2018 a 2022 também está gasto", "en": "that of 2018 to 2022 is spent too"}
    for lang, frase in gasto.items():
        assert frase in FILA[lang].read_text(encoding="utf-8"), lang
        assert frase.replace("**", "") in x.RELATORIOS[lang].read_text(encoding="utf-8"), lang
        assert novos[lang] in NOVOS[lang].read_text(encoding="utf-8"), lang


def test_sem_v3_e_sem_outro_desfecho_em_2010_a_2022() -> None:
    """Item 5 da decisão de Roberto de 25/12/2026: se nenhuma candidata passar, o v3 não é escrito e nenhum outro
    desfecho é procurado em 2010 a 2022. As três fichas com medida leram "nenhuma"."""
    leituras = []
    for ficha in ("BR-EXP-003-v2", "BR-EXP-007-v2", "BR-EXP-006-v2"):
        r = json.loads((ficha_br.RESULTADOS / f"{ficha}.json").read_text(encoding="utf-8"))
        leituras += [c["leitura"] for c in r["candidatas"].values()] if "candidatas" in r else [r["leitura"]]
    assert leituras == ["nenhuma"] * 4
    fila = {
        "pt": "**Nenhum outro desfecho é procurado em 2010 a 2022**",
        "en": "**No other outcome is sought in 2010 to 2022**",
    }
    fase = {
        "pt": "nesse caso o v3 não é escrito, e nenhum outro desfecho é procurado em 2010 a 2022. Sobram a lista "
        "lacrada do exercício de 2026 (fase 7) e os exercícios novos.",
        "en": "in that case v3 is not written, and no other outcome is sought in 2010 to 2022. What remains is the "
        "sealed list of fiscal year 2026 (phase 7) and the new fiscal years.",
    }
    for lang in ("pt", "en"):
        assert fila[lang] in FILA[lang].read_text(encoding="utf-8"), lang
        assert fase[lang] in ROADMAP[lang].read_text(encoding="utf-8"), lang
    # nenhum rascunho do pré-registro do v3 foi escrito
    assert not [p for p in (RAIZ / "docs").rglob("*.md") if re.search(r"pre-registro.*v3|v3.*pre-registration", p.name)]
