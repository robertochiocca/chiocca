"""O resultado do BR-EXP-008: rodou uma vez, depois de enviada a ficha; o índice congelado é o do resultado; os
documentos e o relatório curto são iguais aos gerados, em PT e EN; e a página do laboratório e o roadmap dizem os
números do JSON."""

from __future__ import annotations

import copy
import hashlib
import json
import math
import re
from typing import Any

import pytest

from chiocca.base import RAIZ
from chiocca.formato import decimal, pct
from chiocca.laboratorio import ficha_br, registro, reserva_br, saida
from chiocca.laboratorio.brasil import br_exp_008 as x
from chiocca.laboratorio.brasil import br_exp_008_textos as textos
from chiocca.laboratorio.brasil import indice_de_pesos as ip
from tests.test_laboratorio_decisoes_br import _bloco
from tests.test_v2_docs import numeros

EXECUCAO = "f03d7d8d93ed4c0d2a1d7275bbeb2f88931a8a1c"  # o commit da ficha aprovada, já no GitHub quando rodou
ROADMAP = {"pt": RAIZ / "docs" / "roadmap.md", "en": RAIZ / "docs" / "en" / "roadmap.md"}


@pytest.fixture(scope="module")
def res() -> Any:
    return json.loads((ficha_br.RESULTADOS / f"{x.ID}-v{x.VERSAO}.json").read_text(encoding="utf-8"))


def _regras(res: Any) -> dict[str, Any]:
    return {c["regra"]: c for c in res["fora_da_dobra"]["medidas"]["celulas"]}


def test_o_resultado_e_o_da_ficha_aprovada_e_rodou_uma_vez(res: Any) -> None:
    assert saida.problemas(res) == [] and res["usa_desfecho"]
    assert res["execucao"]["commit"] == EXECUCAO
    ficha = registro.le(ficha_br.PASTA / f"{x.ID}-v{x.VERSAO}.json")
    assert res["execucao"]["semente"] == ficha["semente"]
    assert {k: v["sha256"] for k, v in res["execucao"]["entradas"].items()} == ficha_br.entradas_vigentes(ficha)
    [log] = sorted(ficha_br.RESULTADOS.glob(f"{x.ID}-*.log"))
    assert log.name == "BR-EXP-008-v1-execucao-2026-12-26.log"
    assert log.read_text(encoding="utf-8").splitlines() == [
        "BR-EXP-008: resultado gravado em docs/laboratorio/brasil/resultados/BR-EXP-008-v1.json",
        "EXIT 0",
    ]


def test_nada_de_2017_em_diante(res: Any) -> None:
    assert res["exercicios"] == [2010, 2016] and res["fora_da_dobra"]["exercicios"] == [2010, 2016]
    assert [e["exercicio"] for e in res["aprendizado"]["por_exercicio_no_brasil"]] == list(range(2010, 2017))
    assert {p: v["exercicios"] for p, v in res["aprendizado"]["paises"].items()} == {
        "brasil": [2010, 2016],
        "eua": [2011, 2016],
    }


def test_a_emenda_de_texto_diz_a_maior_correlacao_em_tamanho() -> None:
    """Item 1b da mensagem de Roberto de 26/12/2026: pela ordem dos valores, a maior em tamanho é negativa. A conta e a
    frase original não mudam."""
    ficha = registro.le(ficha_br.PASTA / f"{x.ID}-v{x.VERSAO}.json")
    conferencia = json.loads((RAIZ / "docs/laboratorio/brasil/conferencias/BR-EXP-008-v1.json").read_text("utf-8"))
    maior = max(conferencia["repeticao"]["pares"], key=lambda p: abs(p["spearman"]))
    positiva = max(conferencia["repeticao"]["pares"], key=lambda p: p["spearman"])
    [emenda] = ficha["emendas"]
    assert (emenda["data"], emenda["entradas"], emenda[ficha_br.SO_TEXTO]) == ("2026-12-26", {}, True)
    documentos = {"pt": ficha_br.PASTA, "en": ficha_br.PASTA_EN}
    cabecalho = {"pt": "> **Emenda de texto de 26/12/2026, decidida por Roberto depois do resultado.**",
                 "en": "> **Text amendment of 2026-12-26, decided by Roberto after the result.**"}  # fmt: skip
    for lang, pasta in documentos.items():
        texto, nomes = emenda["mensagem"][lang], textos.NOMES[lang]
        assert all(f"“{nomes[k]}”" in texto for k in maior["par"]), lang
        assert f"−{decimal(abs(maior['spearman']), lang, 2)}," in texto and maior["spearman"] < 0, lang
        assert decimal(positiva["spearman"], lang, 2) in texto, lang
        documento = (pasta / f"{x.ID}-v{x.VERSAO}.md").read_text(encoding="utf-8")
        assert documento.count(f"{cabecalho[lang]} {texto}") == 1, lang
        # a frase original continua na ficha
        original = {"pt": "pela ordem dos valores, foi 0,17", "en": "by the order of the values, it was 0.17"}[lang]
        assert original in documento, lang


def test_a_versao_que_segue_e_a_porta_refeitas_das_contagens(res: Any) -> None:
    r = _regras(res)
    taxa = {k: c["eventos_em_alerta"] / c["em_alerta"] for k, c in r.items()}
    base = r["simples"]["eventos"] / r["simples"]["empresa_anos"]
    segue = "aprendida" if taxa["aprendida"] > taxa["simples"] else "simples"  # no empate, a simples
    assert res["porta"] == {"segue": segue, "acima_do_sorteio": taxa[segue] > base,
                            "acima_da_regra_boba": taxa[segue] > taxa["regra_boba"],
                            "passa": taxa[segue] > max(base, taxa["regra_boba"])}  # fmt: skip


def test_o_indice_congelado_e_o_do_resultado(res: Any) -> None:
    """Item 3j da decisão de Roberto de 25/12/2026: os pesos e as constantes num JSON com SHA-256."""
    arquivo = RAIZ / res["indice_congelado"]["arquivo"]
    assert arquivo == reserva_br.INDICE_CONGELADO
    assert hashlib.sha256(arquivo.read_bytes()).hexdigest() == res["indice_congelado"]["sha256"]
    indice, ap = reserva_br.le_indice_congelado(), res["aprendizado"]
    assert (indice["segue"], indice["passou_pela_porta"]) == (res["porta"]["segue"], res["porta"]["passa"])
    assert indice["pesos"] == ap["pesos"] and indice["constantes"] == ap["constantes"]
    assert set(indice["pesos"]["simples"].values()) == {1.0} and min(indice["pesos"]["aprendida"].values()) >= 0
    assert indice["constantes"]["eua"]["percentil_99"][ip.CAIXA] == 0  # o ingrediente 6 fica fora nos EUA


def test_documento_e_relatorio_curto_iguais_aos_gerados_em_pt_e_en(res: Any) -> None:
    for gera, destinos in ((x.documento, x.DOCUMENTOS), (x.relatorio, x.RELATORIOS)):
        for lang, destino in destinos.items():
            texto = gera(res, lang)
            assert destino.read_text(encoding="utf-8") == texto, destino.name
            assert not re.search("fraud|Índice Chiocca|Chiocca Index", texto, re.IGNORECASE), destino.name
            assert not re.search(r"\bnan\b|\bNone\b|[{}]|cd_cvm", texto), destino.name
        assert numeros(gera(res, "pt"), "pt") == numeros(gera(res, "en"), "en")


def test_o_tamanho_do_resultado_refeito_a_mao(res: Any) -> None:
    """Quantas correções um sorteio, o dobro e o triplo da chance dariam, e o que o maior peso faz com a chance, sem
    usar as funções do relatório."""
    c = _regras(res)["simples"]
    n, a, e = c["empresa_anos"], c["em_alerta"], c["eventos"]
    chance = {k: e / (n - a + k * a) for k in (1, 2, 3)}  # a chance de quem não está em alerta
    esperado = {k: k * a * p for k, p in chance.items()}
    assert esperado[1] < c["eventos_em_alerta"] < esperado[2] < esperado[3]
    maior = max(res["aprendizado"]["pesos"]["aprendida"].values())
    for lang in ("pt", "en"):
        t = x.relatorio(res, lang)
        assert all(decimal(v, lang) in t for v in esperado.values()), lang
        assert f"{round(100 * (math.exp(maior) - 1))}%" in t, lang
        assert all(decimal(v, lang, 3) in t for v in res["aprendizado"]["pesos"]["aprendida"].values()), lang


def test_o_relatorio_so_sai_se_as_afirmacoes_valerem_no_resultado(res: Any) -> None:
    assert textos.premissas_da_leitura(res) == []
    outro = copy.deepcopy(res)
    outro["aprendizado"]["lambda"] = 10.0
    [falha] = textos.premissas_da_leitura(outro)
    assert falha == "a penalidade escolhida é a maior das testadas"
    with pytest.raises(ValueError, match="a maior das testadas"):
        x.relatorio(outro, "pt")


@pytest.mark.parametrize("lang", ["pt", "en"])
def test_a_fila_e_o_roadmap_dizem_o_resultado_com_os_numeros_do_json(res: Any, lang: str) -> None:
    r = _regras(res)
    s, a, b = r["simples"], r["aprendida"], r["regra_boba"]
    p, base, bloco = pct(s["precisao"], lang, 2), pct(s["taxa_de_base"], lang, 2), _bloco(lang, x.ID)
    esperadas = {
        "pt": (f"pôs {s['em_alerta']} empresa-anos do Brasil em alerta e acertou {s['eventos_em_alerta']} das "
               f"{s['eventos']} correções, mais que um sorteio ({p} contra {base}) e que a regra boba "
               f"({b['eventos_em_alerta']} em {b['em_alerta']})", f"acertou {a['eventos_em_alerta']} em "
               f"{a['em_alerta']}", "O índice passou pela porta na versão mais simples", "A porta não é um teste",
               "(laboratorio/brasil/resultados/BR-EXP-008-v1.md)", "(laboratorio/brasil/relatorios/BR-EXP-008-v1.md)",
               "(laboratorio/brasil/congelados/indice_de_pesos_aprendidos.json)"),
        "en": (f"put {s['em_alerta']} company-years of Brazil in alert and hit {s['eventos_em_alerta']} of the "
               f"{s['eventos']} corrections, more than a draw ({p} against {base}) and than the naive rule "
               f"({b['eventos_em_alerta']} in {b['em_alerta']})", f"it hit {a['eventos_em_alerta']} in "
               f"{a['em_alerta']}", "The index passed the gate in the simplest version", "The gate is not a test",
               "(lab/brazil/results/BR-EXP-008-v1.md)", "(lab/brazil/reports/BR-EXP-008-v1.md)",
               "(../laboratorio/brasil/congelados/indice_de_pesos_aprendidos.json)"),
    }[lang]  # fmt: skip
    assert [f for f in esperadas if f not in bloco] == []
    assert not re.search("Ainda não rodou|has not run yet", bloco)
    roadmap = {
        "pt": "o índice de pesos aprendidos passou pela porta na versão de pesos iguais",
        "en": "the learned-weights index passed the gate in the version with equal weights",
    }
    assert roadmap[lang] in ROADMAP[lang].read_text(encoding="utf-8")
