"""O resultado do BR-EXP-007, versão 2: rodou uma vez, depois de enviada a ficha; os documentos e o relatório curto são
iguais aos gerados, em PT e EN; e a página do laboratório e o roadmap dizem os números do JSON."""

from __future__ import annotations

import copy
import json
import re
from typing import Any

import pytest

from chiocca.base import RAIZ
from chiocca.formato import decimal, pct
from chiocca.laboratorio import ficha_br, registro, saida
from chiocca.laboratorio.brasil import br_exp_007 as x
from chiocca.laboratorio.brasil import br_exp_007_textos as textos
from chiocca.laboratorio.brasil import medida_unica as mu
from tests.test_laboratorio_br_exp_003 import frases
from tests.test_laboratorio_decisoes_br import _bloco
from tests.test_v2_docs import numeros

EXECUCAO = "71bbf31b5a0b4e3a6c67bff9be06e1cd030a9995"  # o commit da ficha aprovada, já no GitHub quando rodou
FILA = {"pt": RAIZ / "docs" / "laboratorio-brasil.md", "en": RAIZ / "docs" / "en" / "brazil-lab.md"}
ROADMAP = {"pt": RAIZ / "docs" / "roadmap.md", "en": RAIZ / "docs" / "en" / "roadmap.md"}
NOVOS = {"pt": RAIZ / "docs" / "dados-novos.md", "en": RAIZ / "docs" / "en" / "new-data.md"}


@pytest.fixture(scope="module")
def res() -> Any:
    return json.loads((ficha_br.RESULTADOS / f"{x.ID}-v{x.VERSAO}.json").read_text(encoding="utf-8"))


def _regras(res: Any, parte: str) -> dict[str, Any]:
    return {c["regra"]: c for c in res[parte]["medidas"]["celulas"]}


def test_o_resultado_e_o_da_ficha_aprovada_e_rodou_uma_vez(res: Any) -> None:
    assert saida.problemas(res) == [] and res["usa_desfecho"]
    assert res["execucao"]["commit"] == EXECUCAO
    ficha = registro.le(ficha_br.PASTA / f"{x.ID}-v{x.VERSAO}.json")
    assert (res["execucao"]["semente"], res["execucao"]["reamostragens"]) == (ficha["semente"], ficha["reamostragens"])
    assert {k: v["sha256"] for k, v in res["execucao"]["entradas"].items()} == ficha_br.entradas_vigentes(ficha)
    [log] = sorted(ficha_br.RESULTADOS.glob(f"{x.ID}-*.log"))
    assert log.name == "BR-EXP-007-v2-execucao-2026-12-26.log"
    assert log.read_text(encoding="utf-8").splitlines() == [
        f"BR-EXP-007: a escolhida em 2012 a 2016 é {res['escolha']['escolhida']}; a medida única, só dela",
        "BR-EXP-007: resultado gravado em docs/laboratorio/brasil/resultados/BR-EXP-007-v2.json",
        "EXIT 0",
    ]


def test_a_leitura_e_a_escrita_antes(res: Any) -> None:
    assert res["leitura"] == mu.leitura(*res["condicoes"].values())
    escolha = _regras(res, "escolha")
    assert res["escolha"]["escolhida"] == max(x.CANDIDATAS, key=lambda c: escolha[c]["precisao"])
    # só a escolhida e as duas regras a vencer foram medidas em 2018 a 2022
    assert set(_regras(res, "medida")) == {res["escolha"]["escolhida"], *mu.A_VENCER}


def test_documento_e_relatorio_curto_iguais_aos_gerados_em_pt_e_en(res: Any) -> None:
    for gera, destinos in ((x.documento, x.DOCUMENTOS), (x.relatorio, x.RELATORIOS)):
        for lang, destino in destinos.items():
            texto = gera(res, lang)
            assert destino.read_text(encoding="utf-8") == texto, destino.name
            assert not re.search("fraud", texto, re.IGNORECASE), destino.name
            assert not re.search(r"\bnan\b|\bNone\b|[{}]|cd_cvm", texto), destino.name
            for f in frases(texto):  # quem usa a leitura "acrescenta" diz, na mesma frase, que não venceu
                assert not re.search(r"\b(só acrescenta|only adds)\b", f) or re.search("não venceu|did not beat", f), f
        assert numeros(gera(res, "pt"), "pt") == numeros(gera(res, "en"), "en")


def test_o_tamanho_do_resultado_refeito_a_mao(res: Any) -> None:
    """Quantos problemas um sorteio, o dobro e o triplo da chance dariam, sem usar a função do relatório."""
    c = _regras(res, "medida")["divida_liquida"]
    n, a, e = c["empresa_anos"], c["em_alerta"], c["eventos"]
    chance = {k: e / (n - a + k * a) for k in (1, 2, 3)}  # a chance de quem não está em alerta
    esperado = {k: k * a * p for k, p in chance.items()}
    assert esperado[1] < c["eventos_em_alerta"] < esperado[2] < esperado[3]
    texto = {lang: x.relatorio(res, lang) for lang in ("pt", "en")}
    for lang, t in texto.items():
        assert all(f"{decimal(v, lang)}" in t for v in esperado.values()), lang
    simulacao = json.loads(x.SIMULACAO.read_text(encoding="utf-8"))["linhas"]
    for efeito in (2.0, 3.0):
        v = sorted(c["vence"] for c in simulacao if c["efeito"] == efeito)
        assert f"de {pct(v[0], 'pt')} a {pct(v[-1], 'pt')}" in texto["pt"]
        assert f"{pct(v[0], 'en')} to {pct(v[-1], 'en')}" in texto["en"]


def test_o_relatorio_so_sai_se_as_afirmacoes_valerem_no_resultado(res: Any) -> None:
    assert textos.premissas_da_leitura(res) == []
    outro = copy.deepcopy(res)
    outro["medida"]["contra"]["regra_boba"]["limite_inferior"] = 0.01
    [falha] = textos.premissas_da_leitura(outro)
    assert falha.startswith("as vantagens sobre as duas regras são positivas")
    with pytest.raises(ValueError, match="as vantagens sobre as duas regras"):
        x.relatorio(outro, "pt")


@pytest.mark.parametrize("lang", ["pt", "en"])
def test_a_fila_e_o_roadmap_dizem_o_resultado_com_os_numeros_do_json(res: Any, lang: str) -> None:
    c = _regras(res, "medida")["divida_liquida"]
    p, s = pct(c["precisao"], lang, 2), pct(c["taxa_de_base"], lang, 2)
    bloco = _bloco(lang, x.ID)
    esperadas = {
        "pt": (f"pôs {c['em_alerta']} empresa-anos em alerta e acertou {c['eventos_em_alerta']} dos {c['eventos']} "
               f"problemas, mais que um sorteio ({p} contra {s})", "não venceu nem cumpriu a leitura intermediária",
               "pode ser só sorte", "o v3 não parte dela", "(laboratorio/brasil/resultados/BR-EXP-007-v2.md)",
               "(laboratorio/brasil/relatorios/BR-EXP-007-v2.md)"),
        "en": (f"put {c['em_alerta']} company-years in alert and hit {c['eventos_em_alerta']} of the {c['eventos']} "
               f"problems, more than a draw ({p} against {s})", "neither won nor met the intermediate reading",
               "may be just luck", "v3 does not start from it", "(lab/brazil/results/BR-EXP-007-v2.md)",
               "(lab/brazil/reports/BR-EXP-007-v2.md)"),
    }[lang]  # fmt: skip
    assert [f for f in esperadas if f not in bloco] == []
    assert not re.search("Ainda não rodou|has not run yet", bloco)
    roadmap = {
        "pt": "a melhor de três candidatas não venceu a regra boba nem o histórico de problemas",
        "en": "the best of three candidates beat neither the naive rule nor the history of problems",
    }
    assert roadmap[lang] in ROADMAP[lang].read_text(encoding="utf-8")


def test_o_problema_no_documento_de_2018_a_2022_esta_gasto() -> None:
    """A ficha aprovada diz: depois da medida única, nenhum outro sinal é medido contra ele. No laboratório, só o
    BR-EXP-007 tem um plano com esse desfecho; a simulação dele só usa as contagens públicas."""
    pasta = RAIZ / "chiocca" / "laboratorio" / "brasil"
    planos = {
        p.stem for p in pasta.glob("*.py") if re.search(r'desfecho="problema_no_documento"', p.read_text("utf-8"))
    }
    assert planos == {"br_exp_007"}
    gasto = {
        "pt": "**O problema no documento de 2018 a 2022 está gasto**",
        "en": "**The problem in the filing of 2018 to 2022 is spent**",
    }
    novos = {"pt": "o de 2018 a 2022 está gasto", "en": "that of 2018 to 2022 is spent"}
    for lang, frase in gasto.items():
        assert frase in FILA[lang].read_text(encoding="utf-8"), lang
        assert frase.replace("**", "")[:-1] in x.RELATORIOS[lang].read_text(encoding="utf-8"), lang
        assert novos[lang] in NOVOS[lang].read_text(encoding="utf-8"), lang
