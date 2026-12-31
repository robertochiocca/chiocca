"""O resultado do BR-EXP-009: rodou uma vez, depois de enviada a ficha; a escolhida não passou pela porta, e por isso
nenhuma fórmula foi congelada; os documentos e o relatório curto são iguais aos gerados, em PT e EN; e a página do
laboratório e o roadmap dizem os números do JSON."""

from __future__ import annotations

import copy
import json
import re
from typing import Any

import pytest

from chiocca.base import RAIZ
from chiocca.formato import decimal, pct
from chiocca.laboratorio import ficha_br, registro, saida
from chiocca.laboratorio.brasil import br_exp_009 as x
from chiocca.laboratorio.brasil import br_exp_009_textos as textos
from chiocca.laboratorio.brasil import indice_v2 as v2
from tests.test_laboratorio_decisoes_br import _bloco
from tests.test_v2_docs import numeros

EXECUCAO = "64624e132625b5f13dc2befa014fd9ed25e228fd"  # o commit da ficha aprovada, já no GitHub quando rodou
ROADMAP = {"pt": RAIZ / "docs" / "roadmap.md", "en": RAIZ / "docs" / "en" / "roadmap.md"}


@pytest.fixture(scope="module")
def res() -> Any:
    return json.loads(x.RESULTADO.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def sim() -> Any:
    return registro.le(x.SIMULACAO)


def _regras(res: Any, pais: str) -> dict[str, Any]:
    return {c["regra"]: c for c in res["paises"][pais]["medidas"]["celulas"]}


def test_o_resultado_e_o_da_ficha_aprovada_e_rodou_uma_vez(res: Any) -> None:
    assert saida.problemas(res) == [] and res["usa_desfecho"]
    assert res["execucao"]["commit"] == EXECUCAO
    ficha = registro.le(ficha_br.PASTA / f"{x.ID}-v{x.VERSAO}.json")
    assert (res["execucao"]["semente"], res["execucao"]["reamostragens"]) == (ficha["semente"], ficha["reamostragens"])
    assert {k: v["sha256"] for k, v in res["execucao"]["entradas"].items()} == ficha_br.entradas_vigentes(ficha)
    assert res["conferencias"] == dict.fromkeys(x.CONFERENCIAS, "bate")
    [log] = sorted(ficha_br.RESULTADOS.glob(f"{x.ID}-*.log"))
    assert log.name == "BR-EXP-009-v1-execucao-2026-12-27.log"
    assert log.read_text(encoding="utf-8").splitlines() == [
        "BR-EXP-009: resultado gravado em docs/laboratorio/brasil/resultados/BR-EXP-009-v1.json",
    ]


def test_nada_de_2017_em_diante(res: Any) -> None:
    anos = {p: [e["exercicio"] for e in d["por_exercicio"]] for p, d in res["paises"].items()}
    assert anos == {"brasil": list(range(2010, 2017)), "eua": list(range(2011, 2017))}


def test_a_escolha_e_a_porta_refeitas_das_contagens(res: Any) -> None:
    """Sem usar as funções do experimento: a maior média de vezes o sorteio e os três sins em cada país."""
    regras = {p: _regras(res, p) for p in res["paises"]}
    vezes = {v: [r[v]["acertos"] / r[v]["sorteio_acertaria"] for r in regras.values()] for v in v2.VARIANTES}
    medias = {v: sum(k) / 2 for v, k in vezes.items()}
    assert res["escolha"]["media_de_vezes_o_sorteio"] == pytest.approx(medias, abs=1e-3)
    escolhida = max(medias, key=lambda v: medias[v])
    assert res["escolha"]["escolhida"] == escolhida
    porta = {}
    for p, r in regras.items():
        taxa = {k: c["acertos"] / c["em_alerta"] for k, c in r.items()}
        porta[p] = {"mais_que_a_versao_1": taxa[escolhida] > taxa["versao_1"],
                    "mais_que_a_regra_boba": taxa[escolhida] > taxa["regra_boba"],
                    "mais_que_o_sorteio": r[escolhida]["acertos"] > r[escolhida]["sorteio_acertaria"]}  # fmt: skip
    assert res["porta"] == {**porta, "passa": all(all(d.values()) for d in porta.values())}


def test_sem_passar_pela_porta_nenhuma_formula_foi_congelada(res: Any) -> None:
    assert not res["porta"]["passa"] and res["formula_congelada"] is None
    assert not x.CONGELADO.exists()
    assert sorted(p.name for p in x.CONGELADO.parent.glob("*.json")) == ["indice_de_pesos_aprendidos.json"]


def test_documento_e_relatorio_curto_iguais_aos_gerados_em_pt_e_en(res: Any) -> None:
    gerados = (({k: textos.documento(res, k) for k in x.DOCUMENTOS}, x.DOCUMENTOS),
               ({k: x.relatorio(res, k) for k in x.RELATORIOS}, x.RELATORIOS))  # fmt: skip
    for textos_gerados, destinos in gerados:
        for lang, destino in destinos.items():
            texto = textos_gerados[lang]
            assert destino.read_text(encoding="utf-8") == texto, destino.name
            assert not re.search("fraud|Índice Chiocca|Chiocca Index", texto, re.IGNORECASE), destino.name
            assert not re.search(r"\bnan\b|\bNone\b|[{}]|cd_cvm", texto), destino.name
        assert numeros(textos_gerados["pt"], "pt") == numeros(textos_gerados["en"], "en")


@pytest.mark.parametrize("lang", ["pt", "en"])
def test_a_tabela_do_relatorio_tem_as_quatro_variantes_nos_dois_paises(res: Any, lang: str) -> None:
    texto = x.relatorio(res, lang)
    linhas = {c[1].strip(): [k.strip() for k in c[2:-1]] for c in (li.split("|") for li in texto.splitlines()
                                                                   if li.startswith("| "))}  # fmt: skip
    for v in ("versao_1", "regra_boba", *v2.VARIANTES):
        tabela = linhas[textos.NOMES[lang][v]]
        for coluna, p in enumerate(("brasil", "eua")):
            c = _regras(res, p)[v]
            n = f"{c['em_alerta']:,}".replace(",", "." if lang == "pt" else ",")
            assert tabela[2 * coluna].startswith(f"{c['acertos']} ") and tabela[2 * coluna].endswith(f" {n}"), (v, p)
            assert tabela[2 * coluna + 1] == decimal(c["vezes_o_sorteio"], lang, 2), (v, p)
        media = res["escolha"]["media_de_vezes_o_sorteio"].get(v)
        assert tabela[4] == ("—" if media is None else decimal(media, lang, 2)), v


@pytest.mark.parametrize("lang", ["pt", "en"])
def test_o_relatorio_diz_o_que_a_simulacao_de_antes_dizia(res: Any, sim: Any, lang: str) -> None:
    texto = x.relatorio(res, lang)
    for fator in (1.25, 1.5):
        passa = [li["escolhida_e_passa"] for li in sim["linhas"] if li["fator"] == fator]
        assert len(passa) == 4
        assert all(pct(k, lang, 1) in texto for k in (min(passa), max(passa))), fator
    assert pct(sim["nenhuma_melhor"]["passa"], lang, 1) in texto
    comum, na_lista = sim["listas"]["brasil"]["em_comum_com_a_versao_1"], sim["listas"]["brasil"]["na_lista"]
    assert all(str(k) in texto for k in (comum["setor"], comum["com_a_alavancagem"], na_lista))


def test_o_relatorio_so_sai_se_as_afirmacoes_valerem_no_resultado(res: Any, sim: Any) -> None:
    assert textos.premissas_da_leitura(res, sim) == []
    outro = copy.deepcopy(res)
    _regras(outro, "eua")["fila"]["dif_ate"] = 0.001
    [falha] = textos.premissas_da_leitura(outro, sim)
    assert falha == "a posição na fila acerta menos nos dois países, e só nos EUA o intervalo não inclui o zero"
    with pytest.raises(ValueError, match="o intervalo não inclui o zero"):
        x.relatorio(outro, "pt")


@pytest.mark.parametrize("lang", ["pt", "en"])
def test_a_fila_e_o_roadmap_dizem_o_resultado_com_os_numeros_do_json(res: Any, lang: str) -> None:
    br, eua, bloco = _regras(res, "brasil"), _regras(res, "eua"), _bloco(lang, x.ID)
    esperadas = {
        "pt": ("Rodou em 27/12/2026, uma vez, depois de enviada", "não passou pela porta", "a versão 2 para ali",
               f"acertou {eua['setor']['acertos']}, contra {eua['versao_1']['acertos']} da versão 1",
               f"no Brasil as duas acertaram {br['setor']['acertos']}",
               "(laboratorio/brasil/resultados/BR-EXP-009-v1.md)", "(laboratorio/brasil/relatorios/BR-EXP-009-v1.md)"),
        "en": ("It ran on 2026-12-27, once, after it was sent", "did not pass the gate", "version 2 stops there",
               f"it hit {eua['setor']['acertos']}, against {eua['versao_1']['acertos']} for version 1",
               f"in Brazil both hit {br['setor']['acertos']}",
               "(lab/brazil/results/BR-EXP-009-v1.md)", "(lab/brazil/reports/BR-EXP-009-v1.md)"),
    }[lang]  # fmt: skip
    assert br["setor"]["acertos"] == br["versao_1"]["acertos"]
    assert [f for f in esperadas if f not in bloco] == []
    roadmap = {
        "pt": "O [009](laboratorio/brasil/relatorios/BR-EXP-009-v1.md) rodou em 27/12/2026: de três mudanças no índice "
              "de pesos iguais, a melhor não passou pela porta, e o índice continua na versão 1.",
        "en": "[009](lab/brazil/reports/BR-EXP-009-v1.md) ran on 2026-12-27: of three changes to the equal-weights "
              "index, the best one did not pass the gate, and the index stays at version 1.",
    }  # fmt: skip
    assert roadmap[lang] in ROADMAP[lang].read_text(encoding="utf-8")
