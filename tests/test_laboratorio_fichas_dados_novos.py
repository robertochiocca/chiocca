"""A versão 1 das duas fichas dos dados novos (decisão de Roberto de 25/12/2026, item 5g): BR-EXP-006 e BR-EXP-007.
Cada uma diz o dado ainda não gasto em que o sinal é escolhido e o dado em que é medido uma vez só. São rascunhos: não
rodam sem a aprovação de Roberto, e, quando ele aprova a versão 2, quem roda é ela."""

from __future__ import annotations

import json
import re
from typing import Any

import pytest

from chiocca.base import RAIZ
from chiocca.formato import decimal, inteiro
from chiocca.laboratorio import brasil, ficha_br, registro, saida
from chiocca.laboratorio.brasil import br_exp_003 as e3
from chiocca.laboratorio.brasil import simulacao_dados_novos as sim
from tests.test_laboratorio_br_exp_003 import frases
from tests.test_laboratorio_decisoes_br import _bloco
from tests.test_v2_docs import numeros

FICHAS = {i: registro.le(ficha_br.PASTA / f"{i}-v1.json") for i in sim.FICHAS}
NOVOS = json.loads((RAIZ / ficha_br.CONTAGEM_DOS_DADOS_NOVOS).read_text(encoding="utf-8"))["desfechos_novos"]
ESCOLHA = {"BR-EXP-006": (2011, 2016), "BR-EXP-007": (2012, 2016)}
HISTORICO = {
    "BR-EXP-006": {"pt": "não venceu o histórico de republicações", "en": "did not beat the restatement history"},
    "BR-EXP-007": {"pt": "não venceu o histórico de problemas", "en": "did not beat the history of problems"},
}
LEITURA = {"pt": re.compile(r"\bacrescent(?:a|ar)\b", re.I), "en": re.compile(r"\badds\b", re.I)}


def _decisao(f: dict[str, Any], tema: str) -> dict[str, str]:
    (d,) = [d["decisao"] for d in f["decisoes"] if d["tema"]["pt"] == tema]
    return dict(d)


def _texto(f: dict[str, Any], lang: str) -> str:
    partes = [f[c][lang] for c in registro.TEXTOS]
    partes += [i[lang] for c in registro.LISTAS for i in f[c]]
    partes += [d[k][lang] for d in f["decisoes"] for k in ("tema", "decisao")]
    partes += [i[lang] for c in ("explicacao", "colunas") for i in f["simulacao"][c]]
    return "\n".join(partes)


def _janela(ficha: str, de: int, ate: int) -> tuple[int, int]:
    r = NOVOS[sim.FICHAS[ficha]]
    anos = [str(a) for a in range(de, ate + 1)]
    return tuple(sum(r[k][a] for a in anos) for k in ("cobertura_por_exercicio", "acontecimentos_por_exercicio"))


@pytest.mark.parametrize("id_", list(FICHAS))
def test_a_versao_1_vale_e_nao_roda(id_: str) -> None:
    f = FICHAS[id_]
    assert ficha_br.problemas_da_ficha(f, f"{id_}-v1.json") == []
    assert (f["id"], f["versao"], f["sequencia"]) == (id_, 1, {"BR-EXP-006": 7, "BR-EXP-007": 8}[id_])
    assert f["aprovacao"] is None
    assert f["usa_desfecho"] is True and f["usa_aaer"] is False
    assert (f["semente"], f["reamostragens"]) == (20261225, 10000)
    trocada = ficha_br.NAO_RODA in f  # Roberto aprovou a versão 2
    assert trocada == (id_ in brasil.EXPERIMENTOS) and not ficha_br.resultado_de(f).exists()
    sem_aprovacao, decidida = (
        "não tem a aprovação de Roberto registrada",
        "não roda, por decisão de Roberto de 2026-12-25",
    )
    assert f"a ficha {decidida if trocada else sem_aprovacao}" in ficha_br.pode_rodar(id_, 1)
    assert "São propostas, e Roberto pode trocar qualquer uma antes de aprovar" in _texto(f, "pt")
    assert "They are proposals, and Roberto can change any of them before approving" in _texto(f, "en")


@pytest.mark.parametrize("id_", list(FICHAS))
def test_o_dado_da_escolha_e_o_da_medida_unica(id_: str) -> None:
    f = FICHAS[id_]
    (de, ate), (n0, k0), (n1, k1), (n2, k2) = (
        ESCOLHA[id_], _janela(id_, 2017, 2017), _janela(id_, *ESCOLHA[id_]), _janela(id_, *e3.MEDIDA)
    )  # fmt: skip
    assert f["exercicios"] == {"de": de, "ate": 2022} and k0
    dado = _decisao(f, "O dado da escolha e o dado da medida")
    for lang, partes in {
        "pt": (f"de {de} a {ate}: {k1} acontecimentos em {inteiro(n1, 'pt')} empresa-anos",
               f"de 2018 a 2022, uma vez só: {k2} em {inteiro(n2, 'pt')}", "Nenhum dos dois está gasto",
               "Depois dela, esse dado está gasto, e nenhum outro sinal é medido contra ele"),
        "en": (f"{de} to {ate}: {k1} events in {inteiro(n1, 'en')} company-years",
               f"of 2018 to 2022, only once: {k2} in {inteiro(n2, 'en')}", "Neither is spent",
               "After it, those data are spent, and no other signal is measured against them"),
    }.items():  # fmt: skip
        for p in partes:
            assert p in dado[lang], p
        universo = f["universo"][lang]
        for n in (n0 + n1 + n2, n1, n0, n2):
            assert inteiro(n, lang) in universo, (lang, n)
        razao = NOVOS[sim.FICHAS[id_]]["janelas"]["2018-2022"]["menor_razao_que_o_teste_veria"]
        assert decimal(razao, lang) in _texto(f, lang) and f"{k1}" in "".join(i[lang] for i in f["limites"])
    # a republicação anual está gasta: quem a tem sai dos dois lados, e ela não é o desfecho de nenhuma das duas
    fora = [i["pt"] for i in f["metricas"] if "sai da conta dos dois lados" in i["pt"]]
    assert len(fora) == 1 and "a de 2018 a 2022 está gasta (decisão de Roberto de 25/12/2026, item 4d)" in fora[0]


def test_uma_ficha_nao_gasta_o_dado_da_outra() -> None:
    assert len(set(sim.FICHAS.values())) == 2
    assert "nenhum é o do BR-EXP-006" in _decisao(FICHAS["BR-EXP-007"], "O dado da escolha e o dado da medida")["pt"]
    seis, sete = (f["metricas"][0]["pt"] for f in FICHAS.values())
    assert "o trimestre reapresentado para menos" in seis and "o problema no documento" in sete
    assert "O ITR entregue de novo não conta" in sete


@pytest.mark.parametrize("id_", list(FICHAS))
def test_nada_de_2024_em_diante_nem_o_parecer(id_: str) -> None:
    f = FICHAS[id_]
    anos = {e: int(e.rsplit("_", 1)[1]) for e in f["entradas"] if re.search(r"_\d{4}$", e)}
    assert {e for e, a in anos.items() if a > 2023} == ({"ipe_2024"} if id_ == "BR-EXP-007" else set())
    assert {e for e in anos if e.startswith("itr_")} == {f"itr_{a}" for a in range(2011, 2024)}
    lido = _decisao(f, "O que não é lido")
    assert "Nenhum zip da DFP nem do ITR de 2024 em diante" in lido["pt"] and "BR-21" in lido["pt"]
    assert "No DFP or ITR zip from 2024 on" in lido["en"] and "BR-21" in lido["en"]
    assert "gabarito" in lido["pt"] and "listas lacradas" in lido["pt"]


@pytest.mark.parametrize("id_", list(FICHAS))
def test_as_condicoes_sao_as_do_br_exp_003(id_: str) -> None:
    leitura = _decisao(FICHAS[id_], "Leitura escrita antes")
    for lang, partes in {
        "pt": ("As mesmas do BR-EXP-003, sem nenhuma condição mais fácil",
               "(1) a DR dentro dos decis de alavancagem com DR ÷ erro de 1,645 ou mais",
               "(2) a precisão acima da regra boba, com o limite inferior da diferença pareada acima de zero",
               "(3) o mesmo contra o histórico de", "Com as três, a escolhida vence", "isso não é vitória"),
        "en": ("The same as BR-EXP-003's, with no condition made easier",
               "(1) the DR within leverage deciles with DR ÷ error of 1.645 or more",
               "(2) precision above the naive rule, with the lower limit of the paired difference above zero",
               "(3) the same against the", "With all three, the chosen candidate wins", "this is not a win"),
    }.items():  # fmt: skip
        for p in partes:
            assert p in leitura[lang], p
    v2 = registro.le(ficha_br.PASTA / "BR-EXP-003-v2.json")
    [orcamento] = [p for p in v2["parametros"] if p["pt"].startswith("Orçamento:")]
    assert orcamento in FICHAS[id_]["parametros"] and v2["linhas_de_base"][0] in FICHAS[id_]["linhas_de_base"]
    for lang in ("pt", "en"):
        texto = _texto(FICHAS[id_], lang)
        assert not re.search(r"fraud", texto, re.I)
        com = [x for x in frases(texto) if LEITURA[lang].search(x)]
        assert com and [x for x in com if HISTORICO[id_][lang] not in x] == [], (id_, lang)


def test_o_historico_da_ficha_seis_e_o_do_resultado_do_br_exp_003() -> None:
    r = json.loads((ficha_br.RESULTADOS / "BR-EXP-003-v2.json").read_text(encoding="utf-8"))
    achadas = []
    for bloco in (r["escolha"]["medidas"], r["medida"]["medidas"]):
        achadas += [
            (c["eventos_em_alerta"], c["em_alerta"])
            for c in bloco["celulas"]
            if (c["regra"], c["desfecho"]) == (e3.HISTORICO, e3.QUEDA)
        ]
    (a, b), (c, d) = achadas
    sabia = _decisao(FICHAS["BR-EXP-006"], "O que já se sabia nesta data")
    assert f"acertou {a} quedas com {b} alertas em 2010 a 2016 e {c} com {d} em 2018 a 2022" in sabia["pt"]
    assert f"hit {a} falls with {b} alerts in 2010 to 2016 and {c} with {d} in 2018 to 2022" in sabia["en"]


@pytest.mark.parametrize("id_", list(FICHAS))
def test_a_tabela_da_simulacao_e_a_do_json(id_: str) -> None:
    s, j = FICHAS[id_]["simulacao"], json.loads(sim.destino(id_).read_text(encoding="utf-8"))
    vezes = {1.0: "sem efeito", 2.0: "2 vezes", 2.5: "2,5 vezes", 3.0: "3 vezes"}
    anual, outra = j["quem_ja_teve_tem_quantas_vezes_a_chance"]
    nomes = {anual: f"{decimal(anual, 'pt', 2)} vezes", outra: f"{decimal(outra, 'pt', 0)} vezes"}
    assert [(i["rotulo"][0]["pt"], i["rotulo"][1]["pt"], i["valores"]) for i in s["linhas"]] == [
        (nomes[i["persistencia"]], vezes[i["efeito"]], [i[k] for k in e3.LEITURAS]) for i in j["linhas"]
    ]

    def faixa(efeito: float) -> str:
        v = sorted(i["vence"] for i in j["linhas"] if i["efeito"] == efeito)
        a, b = (f"{decimal(100 * x, 'pt')}%" for x in (v[0], v[-1]))
        return a if a == b else f"{a} a {b}"

    texto = "\n".join(i["pt"] for i in s["explicacao"])
    assert f"Com 3 vezes a chance, a escolhida vence em {faixa(3.0)} das simulações; com 2 vezes, em {faixa(2.0)}." in (
        texto
    )
    assert "Nenhum sinal e nenhum acontecimento de verdade entraram" in texto
    assert "não foi contado" in texto and "O resultado desta simulação não muda nenhuma condição" in texto
    maior = max(i["vence"] for i in j["linhas"])
    assert ("o mais provável é a escolhida não vencer" in texto) == (maior < 0.5)


@pytest.mark.parametrize("id_", list(FICHAS))
def test_os_documentos_e_a_fila_em_pt_e_en(id_: str) -> None:
    f, textos = FICHAS[id_], {}
    for lang, caminho in ficha_br.caminhos_dos_documentos(f).items():
        textos[lang] = caminho.read_text(encoding="utf-8")
        assert textos[lang] == ficha_br.documento(f, lang), lang
        assert any(caminho.is_relative_to(p) for p in saida.PUBLICADOS)
    assert numeros(textos["pt"], "pt") == numeros(textos["en"], "en")
    for lang, nao_roda, contagem in (
        ("pt", "a versão 1 não roda", "dados-novos.md"),
        ("en", "version 1 does not run", "new-data.md"),
    ):
        bloco = _bloco(lang, id_)
        assert all(p in bloco for p in (f"{id_}-v1.md", contagem, nao_roda)), (id_, lang)
