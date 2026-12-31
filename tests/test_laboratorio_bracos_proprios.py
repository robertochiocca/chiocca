"""Os números da proposta dos dois braços próprios: a conta é a das simulações já aprovadas, com os últimos exercícios
do estudo 1 no lugar dos futuros. Aqui, só dados inventados e contagens já publicadas."""

from __future__ import annotations

import ast
import hashlib
import json
import re
from collections.abc import Callable
from pathlib import Path
from typing import Any

import numpy as np
import pytest

from chiocca.base import RAIZ
from chiocca.laboratorio import registro
from chiocca.laboratorio.brasil import br_exp_003 as e3
from chiocca.laboratorio.brasil import bracos_proprios as x
from chiocca.laboratorio.brasil import simulacao_dados_novos as v1
from chiocca.laboratorio.brasil import simulacao_v2 as v2
from tests.test_laboratorio_simulacao_dados_novos import _estudo_1

TAXAS = {e3.QUEDA: 0.08, "outras": 0.02}
COBERTURA = {a: 0.95 for a in range(2010, 2023)}


def test_as_contagens_sao_as_ja_publicadas() -> None:
    p = x.publicados()
    assert (p["acontecimentos"], p["empresa_anos"]) == (139, 2947)
    assert (p["avaliadas_por_exercicio"], p["na_lista_por_exercicio"], p["de_que_exercicio"]) == (597, 60, 2022)
    assert (p["corte_de_z"], p["percentil"]) == (1.96, 2.5)
    assert 0.97 < p["cobertura"] < 1
    demora, indice = p["bracos"]["demora"], p["bracos"]["indice"]
    assert (demora["acertos"], demora["em_alerta"], demora["um_sorteio_acertaria"]) == (13, 195, 6.0)
    assert (indice["acertos"], indice["em_alerta"], indice["um_sorteio_acertaria"]) == (11, 214, 6.6)
    assert demora["acontecimentos"] == indice["acontecimentos"] == 71
    assert demora["vezes_a_chance_dos_outros"] == round((13 / 195) / (58 / 2116), 2) == 2.43
    assert indice["vezes_a_chance_dos_outros"] == round((11 / 214) / (60 / 2097), 2) == 1.8


def test_a_tabela_soma_as_listas() -> None:
    p = {"taxa": 0.05, "avaliadas_por_exercicio": 600, "na_lista_por_exercicio": 60}
    uma, tres = x.tabela(p, (1, 3))
    assert (uma["avaliadas"], uma["na_lista"], uma["correcoes_esperadas"]) == (600, 60, 30)
    assert (tres["avaliadas"], tres["na_lista"], tres["correcoes_esperadas"]) == (1800, 180, 90)
    assert (uma["um_sorteio_acertaria"], tres["um_sorteio_acertaria"]) == (3.0, 9.0)


@pytest.mark.parametrize("listas", [1, 3, 5])
def test_a_medida_pega_so_os_ultimos_exercicios(listas: int) -> None:
    d = _estudo_1(80)
    antes = v1.estrutura(d, COBERTURA, np.random.default_rng(3))
    e = x.estrutura(d, COBERTURA, listas, np.random.default_rng(3))
    de_verdade = antes.exercicio[e.exercicio.between(*e3.MEDIDA)]
    assert sorted(set(de_verdade)) == list(range(2023 - listas, 2023))
    assert e.drop(columns="exercicio").equals(antes.drop(columns="exercicio"))


def test_mais_listas_e_mais_efeito_dao_mais_chance_e_o_resultado_se_repete() -> None:
    d = _estudo_1(400)
    caso = (d, TAXAS, COBERTURA, (1.96, 2.5), (1.2,), (1.0, 4.0), (3, 5))
    opcoes: dict[str, Any] = {"simulacoes": 24, "reamostragens": 60, "semente": 5}
    r = x.simula(*caso, **opcoes)
    assert [(i["listas"], i["efeito"]) for i in r] == [(3, 1.0), (3, 4.0), (5, 1.0), (5, 4.0)]
    for nome, sem_ligacao in (("ligacao", 0.2), ("vence", 0.1)):
        sem_3, com_3, sem_5, com_5 = (i[nome] for i in r)
        assert max(sem_3, sem_5) < sem_ligacao < com_3 <= com_5
    assert all(i["vence"] <= min(i[c] for c in x.CONDICOES) for i in r)
    assert r == x.simula(*caso, **opcoes, processos=2)


def test_a_chance_de_vencer_e_a_da_simulacao_aprovada() -> None:
    """As três condições juntas são a leitura "vence" que a simulação do BR-EXP-006 dá, no mesmo sorteio."""
    d, semente = _estudo_1(300), np.random.SeedSequence(8)
    e = x.estrutura(d, COBERTURA, 5, np.random.default_rng(3))
    por_ano = {a: TAXAS for a in COBERTURA}
    c = v2.Caso((v1.SORTEADA,), (2.2,), 1.2, 1.96, 2.5)
    condicoes = v2.condicoes_do_lote(e, c, por_ano, 30, 60, semente)[:, 0]
    lidas = v2.leituras_do_lote(e, c, por_ano, 30, 60, semente)[:, 0]
    assert (condicoes[:, :3].all(axis=1) == (lidas == e3.LEITURAS.index(e3.VENCE))).all()
    assert 0 < condicoes[:, :3].all(axis=1).sum() < 30
    assert not condicoes[condicoes[:, :3].all(axis=1), 3].any()  # a quarta só é calculada quando decide


def test_o_que_so_entra_no_historico_e_o_resto_das_republicacoes() -> None:
    todas = {"empresa_anos": 1000, "reapresentou_o_itr": 150, "republicou_o_ano": 70, "tambem_republicou_o_ano": 20}
    dados = {"itr": {"com_a_republicacao_anual": {"todas": todas}}}
    assert x.outras(dados, 0.05) == pytest.approx(0.2 - 0.05)


def test_nenhuma_demonstracao_e_aberta() -> None:
    arvore = ast.parse(Path(x.__file__).read_text(encoding="utf-8"))
    importados = {a.name for n in ast.walk(arvore) if isinstance(n, ast.ImportFrom | ast.Import) for a in n.names}
    assert not importados & {"zipfile", "tabelas_cvm", "ipe", "acontecimentos", "motivos", "lacre"}


# ---- duas leituras e o acontecimento mais largo ----


def test_o_corte_de_duas_leituras() -> None:
    """Com metade dos acontecimentos em cada leitura, o corte igual nas duas é o 2,178 de Pocock (1977), para 2,5% de
    cada lado. Com mais acontecimentos na primeira, as duas se parecem mais, e o corte sobe menos."""
    assert x.corte_de_duas(1.959964, 0.5) == pytest.approx(2.178, abs=5e-4)
    cortes = [x.corte_de_duas(1.96, f) for f in (0.2, 0.6, 0.9, 0.999)]
    assert cortes == sorted(cortes, reverse=True) and 1.96 < cortes[-1] < 1.98
    rng = np.random.default_rng(1)
    primeira, resto = rng.standard_normal((2, 400_000))
    segunda = np.sqrt(0.6) * primeira + np.sqrt(0.4) * resto
    passa = ((primeira >= cortes[1]) | (segunda >= cortes[1])).mean()
    assert passa == pytest.approx(0.025, abs=0.001)


def test_a_taxa_de_qualquer_dos_tres_sai_das_contagens_publicadas() -> None:
    p = x.publicados()
    d = x.dos_tres(p)
    assert d["problema_no_documento"] == {"acontecimentos": 128, "empresa_anos": 2352}
    assert (d["trimestres_com_o_problema_no_documento"], d["trimestres_para_menos"]) == (16, 141)
    assert d["taxa"] == pytest.approx(139 / 2947 + 128 / 2352 - 16 / 141 * 139 / 2947)
    assert max(p["taxa"], 128 / 2352) < d["taxa"] < p["taxa"] + 128 / 2352


def test_a_forca_diluida() -> None:
    # sem outra parte, é a própria força; com a outra parte sem ligação, fica entre 1 e ela
    assert x.diluido(2.4, 0.05, 0.05, 0.1) == pytest.approx(2.4)
    assert x.diluido(1.0, 0.05, 0.10, 0.1) == pytest.approx(1.0)
    # à mão: 1.000 companhias, 100 na lista; 50 correções com ligação, com o triplo da chance, e 50 sem ligação
    na_lista, fora = 50 * 300 / 1200 + 5, 50 * 900 / 1200 + 45
    assert x.diluido(3.0, 0.05, 0.10, 0.1) == pytest.approx((na_lista / 100) / (fora / 900))


def test_as_tres_primeiras_listas_sao_as_de_2020_a_2022() -> None:
    d = _estudo_1(80)
    mundo = x.com_mais_duas(d)
    assert sorted(set(mundo.exercicio)) == list(range(2010, 2025))  # o 2023 de verdade saiu
    for novo, velho in ((2023, 2018), (2024, 2019)):
        a, b = (mundo[mundo.exercicio.eq(ano)].reset_index(drop=True) for ano in (novo, velho))
        assert a.drop(columns=["exercicio", "dt_refer"]).equals(b.drop(columns=["exercicio", "dt_refer"]))
        assert set(a.dt_refer) == {f"{novo}-12-31"}
    cobre = {a: 0.95 for a in range(2010, 2025)}
    e = x.estrutura(mundo, cobre, x.DUAS[0], np.random.default_rng(3))
    na_medida = e[e.exercicio.between(*e3.MEDIDA)]
    assert sorted(set(na_medida.exercicio)) == list(range(2018, 2023))
    assert e.sort_values(["codigo", "exercicio"], kind="stable").index.equals(e.index)
    # a primeira leitura tem a alavancagem de 2020 a 2022; a segunda, também a de 2018 e a de 2019
    de = d[d.amostra.eq("nao_financeira") & d.avaliada].assign(codigo=lambda t: t.cd_cvm.astype(int))
    for rotulo, ano in zip(range(2018, 2023), (2020, 2021, 2022, 2018, 2019), strict=True):
        a = na_medida[na_medida.exercicio.eq(rotulo)].sort_values("codigo").alavancagem.to_numpy()
        assert (a == de[de.exercicio.eq(ano)].sort_values("codigo").alavancagem.to_numpy()).all(), ano


def test_duas_leituras_so_somam_chance_e_o_resultado_se_repete() -> None:
    caso = (_estudo_1(400), TAXAS, 0.95, (2.16, 1.5), (1.2,), (1.0, 4.0))
    opcoes: dict[str, Any] = {"simulacoes": 24, "reamostragens": 60, "semente": 5}
    sem, com = x.simula_duas(*caso, **opcoes)
    assert (sem["efeito"], com["efeito"]) == (1.0, 4.0)
    for r in (sem, com):
        for c in ("ligacao", "vence"):
            assert r["na_primeira"][c] <= r["ate_a_segunda"][c]
        assert all(r[k]["vence"] <= r[k]["ligacao"] for k in ("na_primeira", "ate_a_segunda"))
    assert sem["ate_a_segunda"]["ligacao"] < 0.2 < com["na_primeira"]["ligacao"]
    assert [sem, com] == x.simula_duas(*caso, **opcoes, processos=2)


def test_os_tamanhos_da_simulacao() -> None:
    d = _estudo_1(50)
    assert x.tamanhos(d) == {"1": 50, "3": 150, "5": 250}  # sem a financeira e a que não foi avaliada


# ---- a lista do motor v2 ----


def test_quantas_vezes_a_chance_das_outras_da_cada_suposicao() -> None:
    # à mão: 1.000 companhias, 100 na lista e 50 correções, das quais um sorteio acertaria 5
    assert x.contra_as_outras(1.0, 0.1) == pytest.approx(1.0)
    assert x.contra_as_outras(1.5, 0.1) == pytest.approx((7.5 / 100) / (42.5 / 900))
    assert x.contra_as_outras(2.0, 0.1) == pytest.approx((10 / 100) / (40 / 900)) == pytest.approx(2.25)


def test_que_diferenca_cada_suposicao_daria() -> None:
    # nas mesmas 1.000 companhias
    assert x.diferenca_suposta(1.0, 0.05, 0.1) == pytest.approx(0.0)
    assert x.diferenca_suposta(2.0, 0.05, 0.1) == pytest.approx(10 / 100 - 40 / 900)


def test_o_que_ja_foi_publicado_do_motor_v2_so_e_lido() -> None:
    """A célula do BR-EXP-002: nada do v2 é medido de novo."""
    p = x.publicado_do_v2()
    assert (p["em_alerta"], p["acertos"], p["acontecimentos"], p["empresa_anos"]) == (561, 18, 169, 5623)
    assert p["um_sorteio_acertaria"] == round(561 * 169 / 5623, 1) == 16.9
    assert (p["diferenca_pp"], p["intervalo_95_pp"], p["estado"]) == (0.01, [-1.54, 1.55], "nao_ligado")
    taxa, na_lista = 169 / 5623, 561 / 5623
    suposta = {str(v): round(100 * x.diferenca_suposta(v, taxa, na_lista), 2) for v in x.VEZES_O_SORTEIO}
    assert p["a_suposicao_daria_pp"] == suposta == {"1.5": 1.67, "2.0": 3.34}


# ---- as duas páginas da proposta ----

PAGINAS = {
    "pt": RAIZ / "docs" / "laboratorio" / "brasil" / "proposta-dos-bracos.md",
    "en": RAIZ / "docs" / "en" / "lab" / "brazil" / "own-arms-proposal.md",
}
FILA = {"pt": RAIZ / "docs" / "laboratorio-brasil.md", "en": RAIZ / "docs" / "en" / "brazil-lab.md"}
DATAS = {1: ("30/04/2028", "2028-04-30"), 3: ("30/04/2030", "2030-04-30"), 5: ("30/04/2032", "2032-04-30")}
IDIOMAS = pytest.mark.parametrize("lang", ["pt", "en"])


def _json(caminho: Path = x.DESTINO) -> dict[str, Any]:
    r: dict[str, Any] = json.loads(caminho.read_text(encoding="utf-8"))
    return r


def _faixa(valores: list[float], lang: str) -> str:
    menor, maior = round(100 * min(valores)), round(100 * max(valores))
    return f"{menor}%" if menor == maior else f"{menor}% {'a' if lang == 'pt' else 'to'} {maior}%"


def _n(v: float, casas: int, lang: str) -> str:
    s = f"{v:,.{casas}f}"
    return s.translate(str.maketrans(",.", ".,")) if lang == "pt" else s


def test_o_json_e_o_do_codigo_e_das_contagens_publicadas() -> None:
    r, p = _json(), x.publicados()
    assert r["publicados"] == json.loads(json.dumps(p)) and r["tabela"] == x.tabela(p)
    assert (r["semente"], r["simulacoes"], r["reamostragens"]) == (20261227, 2000, 1000)
    assert r["quem_ja_teve_tem_quantas_vezes_a_chance"] == [round(v1.persistencia_anual(), 2), v1.OUTRA_PERSISTENCIA]
    efeitos = [1.0, *(b["vezes_a_chance_dos_outros"] for b in p["bracos"].values())]
    persistencias = r["quem_ja_teve_tem_quantas_vezes_a_chance"]
    esperadas = [(q, y, f) for q in x.LISTAS for y in persistencias for f in efeitos]
    assert [(i["listas"], i["persistencia"], i["efeito"]) for i in r["linhas"]] == esperadas


def test_o_json_das_duas_leituras_e_o_do_codigo_e_das_contagens_publicadas() -> None:
    r, p = _json(x.DAS_DUAS), x.publicados()
    assert r["qualquer_dos_tres"] == json.loads(json.dumps(x.dos_tres(p)))
    forca = {k: b["vezes_a_chance_dos_outros"] for k, b in p["bracos"].items()}
    taxa, na_lista = r["qualquer_dos_tres"]["taxa"], p["na_lista_por_exercicio"] / p["avaliadas_por_exercicio"]
    so_nas_correcoes = {k: round(x.diluido(f, p["taxa"], taxa, na_lista), 2) for k, f in forca.items()}
    assert r["forca"] == {"igual_nos_tres": forca, "so_nas_correcoes": so_nas_correcoes}
    z = round(x.corte_de_duas(p["corte_de_z"], 3 / 5), 2)
    assert r["duas_leituras"] == {"listas": [3, 5], "corte_de_z": z, "percentil": round(100 * x._acima(z), 1)}
    assert (r["semente"], r["simulacoes"], r["reamostragens"]) == (20261227, 2000, 1000)
    persistencias = r["quem_ja_teve_tem_quantas_vezes_a_chance"]
    so_a_correcao, dos_tres = [1.0, *forca.values()], [1.0, *forca.values(), *so_nas_correcoes.values()]
    feitas = [(i["listas"], i["persistencia"], i["efeito"]) for i in r["uma_leitura_qualquer_dos_tres"]]
    assert feitas == [(q, y, f) for q in x.LISTAS for y in persistencias for f in dos_tres]
    for acontecimento, efeitos in ((x.CORRECAO, so_a_correcao), (x.QUALQUER, dos_tres)):
        linhas = r["linhas_das_duas"][acontecimento]
        assert [(i["persistencia"], i["efeito"]) for i in linhas] == [(y, f) for y in persistencias for f in efeitos]


def test_o_json_do_motor_v2_so_muda_a_suposicao() -> None:
    """Tudo o que não é a força suposta é igual à conta das duas leituras dos dois braços."""
    r, duas, p = _json(x.DO_MOTOR_V2), _json(x.DAS_DUAS), x.publicados()
    iguais = ("empresa_anos_avaliadas", "cobertura", "duas_leituras", "simulacoes", "reamostragens", "semente",
              "quem_ja_teve_tem_quantas_vezes_a_chance", "entradas")  # fmt: skip
    assert {c: r[c] for c in iguais} == {c: duas[c] for c in iguais} and r["taxas"] == duas["taxas"][x.CORRECAO]
    na_lista = p["na_lista_por_exercicio"] / p["avaliadas_por_exercicio"]
    assert r["na_lista"] == round(na_lista, 4) == 0.1005 and r["publicado_do_v2"] == x.publicado_do_v2()
    efeitos = {str(v): round(x.contra_as_outras(v, na_lista), 2) for v in x.VEZES_O_SORTEIO}
    assert r["vezes_a_chance_das_outras"] == efeitos == {"1.5": 1.59, "2.0": 2.25}
    esperadas = [(y, f) for y in r["quem_ja_teve_tem_quantas_vezes_a_chance"] for f in (1.0, *efeitos.values())]
    assert [(i["persistencia"], i["efeito"]) for i in r["linhas"]] == esperadas


LEITURAS = {
    "pt": ("A primeira, com 3 listas", "Uma das duas, com 5 listas", "Única, com", "A primeira de duas",
           "Uma das duas"),
    "en": ("The first, with 3 lists", "Either of the two, with 5 lists", "Single, with", "The first of two",
           "Either of the two"),
}  # fmt: skip
ACHAM = {"pt": ("Com a mesma força", "Não acham"), "en": ("With the same strength", "They do not")}


@IDIOMAS
def test_cada_numero_da_proposta_sai_do_json(lang: str) -> None:
    r, duas, texto = _json(), _json(x.DAS_DUAS), PAGINAS[lang].read_text(encoding="utf-8")
    p, pt = r["publicados"], lang == "pt"
    demora, indice = p["bracos"]["demora"], p["bracos"]["indice"]
    igual, so_nas_correcoes = duas["forca"]["igual_nos_tres"], duas["forca"]["so_nas_correcoes"]
    primeira, segunda, unica, a_primeira, uma_delas = LEITURAS[lang]

    def data(listas: int) -> str:
        return DATAS[listas][0 if pt else 1]

    def uma(linhas: list[dict[str, Any]], listas: int, efeito: float, leitura: str) -> str:
        return _faixa([i[leitura] for i in linhas if (i["listas"], i["efeito"]) == (listas, efeito)], lang)

    def em_duas(acontecimento: str, quando: str, efeito: float, leitura: str) -> str:
        linhas = duas["linhas_das_duas"][acontecimento]
        return _faixa([i[quando][leitura] for i in linhas if i["efeito"] == efeito], lang)

    def celulas(chance: Callable[[float, str], str], forca: dict[str, float]) -> str:
        return " | ".join(chance(forca[b], c) for b in ("demora", "indice") for c in ("ligacao", "vence"))

    esperadas = []
    vistas = {q: duas["empresa_anos_avaliadas"][str(q)] for q in x.LISTAS}
    for q in x.LISTAS:
        correcoes = round(vistas[q] * duas["cobertura"] * p["taxa"])
        chances = celulas(lambda f, c, q=q: uma(r["linhas"], q, f, c), igual)  # type: ignore[misc]
        esperadas.append(f"| {q} | {data(q)} | {correcoes} | {chances} |")
    das_duas = ((primeira, 3, "na_primeira"), (segunda, 5, "ate_a_segunda"))
    for nome, q, quando in das_duas:
        chances = celulas(lambda f, c, k=quando: em_duas(x.CORRECAO, k, f, c), igual)  # type: ignore[misc]
        esperadas.append(f"| {nome} | {data(q)} | {chances} |")
    for acham, forca in zip(ACHAM[lang], (igual, so_nas_correcoes), strict=True):
        for q in x.LISTAS:
            nome = f"{unica} {q} {('lista' if q == 1 else 'listas') if pt else ('list' if q == 1 else 'lists')}"
            linhas = duas["uma_leitura_qualquer_dos_tres"]
            chances = celulas(lambda f, c, q=q, v=linhas: uma(v, q, f, c), forca)  # type: ignore[misc]
            esperadas.append(f"| {acham} | {nome} | {data(q)} | {chances} |")
        for nome, q, quando in ((a_primeira, 3, "na_primeira"), (uma_delas, 5, "ate_a_segunda")):
            chances = celulas(lambda f, c, k=quando: em_duas(x.QUALQUER, k, f, c), forca)  # type: ignore[misc]
            esperadas.append(f"| {acham} | {nome} | {data(q)} | {chances} |")
    das_tabelas = [v for v in texto.splitlines() if v.startswith("| ") and not v.startswith("| ---")]
    cabecalhos = {"pt": ("| Listas |", "| Leitura |", "| Acham"), "en": ("| Lists |", "| Reading |", "| Do they")}
    assert [v for v in das_tabelas if not v.startswith(cabecalhos[lang])] == esperadas

    d, k, tres = demora, indice, duas["qualquer_dos_tres"]
    documento, quem_ja_teve = tres["problema_no_documento"], r["quem_ja_teve_tem_quantas_vezes_a_chance"]
    z, percentil = duas["duas_leituras"]["corte_de_z"], duas["duas_leituras"]["percentil"]
    ligacao = {b: (uma(r["linhas"], 5, igual[b], "ligacao"), em_duas(x.CORRECAO, "ate_a_segunda", igual[b], "ligacao"))
               for b in igual}  # fmt: skip
    sem_ligacao = em_duas(x.CORRECAO, "ate_a_segunda", 1.0, "ligacao")
    antes = em_duas(x.CORRECAO, "na_primeira", igual["demora"], "ligacao")
    se_nao = uma(duas["uma_leitura_qualquer_dos_tres"], 5, so_nas_correcoes["demora"], "ligacao")
    quantas = [_n(vistas[q], 0, lang) for q in x.LISTAS]
    frases = {
        "pt": [
            f"acertou {d['acertos']} das {d['acontecimentos']} correções de trimestres em {d['em_alerta']} alertas",
            f"o índice de pesos iguais, {k['acertos']} em {k['em_alerta']}",
            f"Um sorteio acertaria {_n(d['um_sorteio_acertaria'], 1, lang)} e {_n(k['um_sorteio_acertaria'], 1, lang)}",
            f"({quantas[0]} empresa-anos com uma lista, {quantas[1]} com três e {quantas[2]} com cinco)",
            f"{_n(100 * p['taxa'], 2, lang)}% de correções, como em 2010 a 2016 ({p['acontecimentos']} em "
            f"{_n(p['empresa_anos'], 0, lang)} empresa-anos)",
            f"tiveram {_n(d['vezes_a_chance_dos_outros'], 1, lang)} vezes a chance das outras",
            f"as da lista do índice, {_n(k['vezes_a_chance_dos_outros'], 1, lang)} vez",
            f"com o corte de {_n(p['corte_de_z'], 2, lang)}",
            f"tem de {_n(min(quem_ja_teve), 1, lang)} a {_n(max(quem_ja_teve), 0, lang)} vezes a chance dos outros",
            f"em cerca de {uma(r['linhas'], 5, 1.0, 'ligacao')} das vezes",
            f"ela dizia {r['tabela'][1]['correcoes_esperadas']} e {r['tabela'][2]['correcoes_esperadas']} correções",
            f"as {p['avaliadas_por_exercicio']} companhias de {p['de_que_exercicio']}",
            f"sobe de {_n(p['corte_de_z'], 2, lang)} para {_n(z, 2, lang)}",
            f"o percentil desce de {_n(p['percentil'], 1, lang)} para {_n(percentil, 1, lang)}",
            f"{antes} de chance de ver a ligação da demora dois anos antes",
            f"{ligacao['demora'][1]}, contra {ligacao['demora'][0]}, na demora",
            f"{ligacao['indice'][1]}, contra {ligacao['indice'][0]}, no índice",
            f"as duas juntas diriam que há em {sem_ligacao} das vezes",
            f"os {_n(100 * p['taxa'], 2, lang)}% das correções",
            f"os {_n(100 * documento['acontecimentos'] / documento['empresa_anos'], 2, lang)}% do problema no "
            f"documento em 2018 a 2022 ({documento['acontecimentos']} em {_n(documento['empresa_anos'], 0, lang)}",
            f"{tres['trimestres_com_o_problema_no_documento']} dos {tres['trimestres_para_menos']} trimestres",
            f"Dá {_n(100 * tres['taxa'], 2, lang)}%, o dobro de hoje",
            f"a chance da demora cai de {ligacao['demora'][0]} para {se_nao}",
        ],
        "en": [
            f"hit {d['acertos']} of the {d['acontecimentos']} corrections of quarters in {d['em_alerta']} alerts",
            f"the equal-weights index, {k['acertos']} in {k['em_alerta']}",
            f"A draw would hit {_n(d['um_sorteio_acertaria'], 1, lang)} and {_n(k['um_sorteio_acertaria'], 1, lang)}",
            f"({quantas[0]} company-years with one list, {quantas[1]} with three and {quantas[2]} with five)",
            f"{_n(100 * p['taxa'], 2, lang)}% of corrections, as in 2010 to 2016 ({p['acontecimentos']} in "
            f"{_n(p['empresa_anos'], 0, lang)} company-years)",
            f"had {_n(d['vezes_a_chance_dos_outros'], 1, lang)} times the others' chance",
            f"those on the index's list, {_n(k['vezes_a_chance_dos_outros'], 1, lang)} times",
            f"with the {_n(p['corte_de_z'], 2, lang)} cut",
            f"has {_n(min(quem_ja_teve), 1, lang)} to {_n(max(quem_ja_teve), 0, lang)} times the others' chance",
            f"about {uma(r['linhas'], 5, 1.0, 'ligacao')} of the time",
            f"it said {r['tabela'][1]['correcoes_esperadas']} and {r['tabela'][2]['correcoes_esperadas']} expected",
            f"the {p['avaliadas_por_exercicio']} companies of {p['de_que_exercicio']}",
            f"from {_n(p['corte_de_z'], 2, lang)} up to {_n(z, 2, lang)}",
            f"the percentile goes from {_n(p['percentil'], 1, lang)} down to {_n(percentil, 1, lang)}",
            f"a {antes} chance of seeing the delay's link two years earlier",
            f"{ligacao['demora'][1]}, against {ligacao['demora'][0]}, for the delay",
            f"{ligacao['indice'][1]}, against {ligacao['indice'][0]}, for the index",
            f"the two together would say there is one {sem_ligacao} of the time",
            f"the {_n(100 * p['taxa'], 2, lang)}% of the corrections",
            f"the {_n(100 * documento['acontecimentos'] / documento['empresa_anos'], 2, lang)}% of the problem in the "
            f"filing in 2018 to 2022 ({documento['acontecimentos']} in {_n(documento['empresa_anos'], 0, lang)}",
            f"{tres['trimestres_com_o_problema_no_documento']} of the {tres['trimestres_para_menos']} quarters",
            f"That gives {_n(100 * tres['taxa'], 2, lang)}%, twice today's",
            f"the delay's chance falls from {ligacao['demora'][0]} down to {se_nao}",
        ],
    }
    assert not [f for f in frases[lang] if f not in texto]
    congelado = x.ficha_br.PASTA / "congelados" / "indice_de_pesos_aprendidos.json"
    assert f"`{hashlib.sha256(congelado.read_bytes()).hexdigest()[:12]}…`" in texto


@IDIOMAS
def test_a_proposta_diz_o_que_foi_decidido_e_que_nada_roda(lang: str) -> None:
    """Decisão de Roberto de 28/12/2026. As regras passaram para o rascunho do pré-registro (test_pre_registro_dois_
    bracos.py), e as duas páginas do laboratório deixam de dizer que nada está decidido."""
    texto, fila = PAGINAS[lang].read_text(encoding="utf-8"), FILA[lang].read_text(encoding="utf-8")
    decidida, nada, antes = {
        "pt": ("e decidida em 28/12/2026", "Nada roda por causa dela.",
               "Nenhum dos dois abre nada de 2024 em diante antes disso."),
        "en": ("and decided on 2026-12-28", "Nothing runs because of it.",
               "Neither opens anything from 2024 on before that."),
    }[lang]  # fmt: skip
    assert decidida in texto and nada in texto and registro.ROTULO[lang] in texto and antes in fila
    velhas = ("Nada aqui está decidido", "Nada está decidido", "Nothing here is decided", "Nothing is decided")
    assert not [v for v in velhas if v in texto + fila]
    assert f"({'laboratorio/brasil' if lang == 'pt' else 'lab/brazil'}/{PAGINAS[lang].name})" in fila
    alvos = re.findall(r"\]\(([^)#\s]+)\)", texto)
    assert alvos and all((PAGINAS[lang].parent / a).resolve().is_file() for a in alvos)


@pytest.mark.parametrize(("arquivo", "datas"), [("docs/roadmap.md", "de 03/05/2027 a 07/05/2027"),
                                                ("docs/en/roadmap.md", "from 2027-05-03 to 2027-05-07")])  # fmt: skip
def test_o_roadmap_tem_a_data_da_lista_de_2026_da_proposta(arquivo: str, datas: str) -> None:
    """Pedido de Roberto de 26/12/2026: a lista sai em maio, antes dos primeiros ITRs de 2027, e não depois."""
    [fase] = [
        v
        for v in (RAIZ / arquivo).read_text(encoding="utf-8").splitlines()
        if v.startswith(("- **Fase 7", "- **Phase 7"))
    ]
    pagina = PAGINAS["en" if "/en/" in arquivo else "pt"].read_text(encoding="utf-8")
    assert datas in fase and datas.lower() in pagina.lower()
