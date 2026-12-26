"""A regra dos motivos (decisões de Roberto de 25/12/2026): as classes fechadas, a dúvida, os 80%, os casos de cada
leitura, a tabela das leituras e a máscara das contagens. Todos os textos daqui são inventados."""

from __future__ import annotations

import ast
import random
import re
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import pandas as pd
import pytest

from chiocca.base import RAIZ
from chiocca.v2 import motivos as m
from tests.test_v2_docs import numeros

REGRA = {"pt": RAIZ / "docs" / "regra-dos-motivos.md", "en": RAIZ / "docs" / "en" / "reasons-rule.md"}


# ---- a regra escrita ----


def test_a_regra_tem_as_classes_fechadas_nos_dois_idiomas_e_os_mesmos_numeros() -> None:
    textos = {lang: p.read_text(encoding="utf-8") for lang, p in REGRA.items()}
    for lang, texto in textos.items():
        for classes in (m.CLASSES_DA_DFP, m.CLASSES_DA_CORRECAO):
            for c in classes:
                assert f"- **{m.NOMES[lang][c]}.**" in texto, (lang, c)
        assert ("80%" in texto) and m.MINIMO_LIDO == 0.80
    assert numeros(textos["pt"], "pt") == numeros(textos["en"], "en")
    assert len(m.CLASSES_DA_DFP) == 3 and len(m.CLASSES_DA_CORRECAO) == 4


# ---- as contas da regra ----


def test_o_caso_com_mais_de_uma_versao_nova() -> None:
    muda, forma, nada = m.CLASSES_DA_DFP
    assert m.classe_do_caso([forma, forma]) == forma
    assert m.classe_do_caso([forma, nada]) == nada
    assert m.classe_do_caso([nada, muda, forma]) == muda
    # uma versão que não abriu: o caso só está lido se outra já o põe na primeira classe
    assert m.classe_do_caso([forma, None]) is None and m.classe_do_caso([nada, None]) is None
    assert m.classe_do_caso([None, muda]) == muda
    with pytest.raises(ValueError, match="sem versão"):
        m.classe_do_caso([])


def test_so_uma_classe_de_cada_leitura_deixa_de_contar() -> None:
    assert [m.conta_como_acontecimento(c) for c in m.CLASSES_DA_DFP] == [True, False, True]
    assert [m.conta_como_acontecimento(c) for c in m.CLASSES_DA_CORRECAO] == [False, True, True, True]
    assert m.conta_como_acontecimento(None)  # o que não foi lido continua contando
    with pytest.raises(ValueError, match="classe"):
        m.conta_como_acontecimento("outra")


def test_os_oitenta_por_cento() -> None:
    assert m.serve({"dfp": (80, 100)}) and not m.serve({"dfp": (79, 100)})
    # nas correções, um conjunto só abaixo já derruba a classificação nos três
    assert m.serve({"a": (8, 10), "b": (10, 10), "c": (80, 100)})
    assert not m.serve({"a": (7, 10), "b": (10, 10), "c": (100, 100)})
    with pytest.raises(ValueError, match="sem caso"):
        m.serve({"a": (0, 0)})


# ---- os casos de cada leitura ----


def _universo() -> pd.DataFrame:
    return pd.DataFrame(
        [("1", 2012, "2012-12-31", "2013-04-30"), ("2", 2012, "2012-12-31", "2013-04-30"),
         ("3", 2011, "2011-12-31", "2012-04-30")],
        columns=["cd_cvm", "exercicio", "dt_refer", "data_corte"],
    )  # fmt: skip


def test_os_casos_da_dfp_sao_as_versoes_novas_dos_doze_meses_depois_do_corte() -> None:
    versoes = pd.DataFrame(
        [("1", "2012-12-31", 1, "2013-03-20", "10"), ("1", "2012-12-31", 2, "2013-04-30", "11"),  # no dia do corte
         ("1", "2012-12-31", 3, "2013-05-02", "12"), ("1", "2012-12-31", 4, "2014-04-30", "13"),
         ("1", "2012-12-31", 5, "2014-05-01", "14"),  # depois dos 12 meses
         ("2", "2012-12-31", 1, "2013-06-10", "20"),  # a primeira entrega, atrasada, não é reentrega
         ("3", "2011-12-31", 1, "2012-03-01", "30"), ("3", "2011-12-31", 2, "2012-09-01", "31")],
        columns=["cd_cvm", "dt_refer", "versao", "receb", "num_doc"],
    )  # fmt: skip
    casos = m.casos_da_dfp(_universo(), versoes)
    assert casos.num_doc.tolist() == ["12", "13"] and set(casos.cd_cvm) == {"1"}  # 2011 fica fora: de 2012 a 2022
    assert casos.conjunto.tolist() == ["dfp", "dfp"] and casos.exercicio.tolist() == [2012, 2012]


def test_o_caso_do_trimestre_e_o_primeiro_que_caiu_no_itr_do_ano_seguinte() -> None:
    pares = pd.DataFrame(
        [("1", "2012-06-30", "queda"), ("1", "2012-09-30", "queda"), ("1", "2012-03-31", "so_aumento"),
         ("2", "2012-03-31", None), ("3", "2011-09-30", "queda")],
        columns=["cd_cvm", "dt_refer", "grupo"],
    )  # fmt: skip
    itr = pd.DataFrame(
        [("1", "2013-06-30", 1, "2013-08-14", "71"), ("1", "2013-06-30", 2, "2013-09-01", "72"),
         ("1", "2013-09-30", 1, "2013-11-14", "73"), ("3", "2012-09-30", 1, "2012-11-14", "74")],
        columns=["cd_cvm", "dt_refer", "versao", "receb", "num_doc"],
    )  # fmt: skip
    casos = m.casos_do_trimestre(_universo(), pares, itr)
    # a última versão do ITR do mesmo trimestre do ano seguinte, a que a CVM guarda
    assert casos[["cd_cvm", "exercicio", "num_doc"]].values.tolist() == [["1", 2012, "72"], ["3", 2011, "74"]]
    assert set(casos.conjunto) == {"trimestre_2011_2016"}


def test_o_caso_anual_e_a_dfp_seguinte_usada_na_contagem() -> None:
    anual = pd.DataFrame(
        [("1", 2012, "2012-12-31", "queda"), ("2", 2012, "2012-12-31", "so_aumento"),
         ("3", 2017, "2017-12-31", "queda")],
        columns=["cd_cvm", "exercicio", "dt_refer", "grupo"],
    )  # fmt: skip
    tabela = pd.DataFrame(
        [("1", 2013, "2013-06-30", "80"), ("1", 2013, "2013-12-31", "81"), ("2", 2013, "2013-12-31", "82"),
         ("3", 2018, "2018-12-31", "83")],
        columns=["cd_cvm", "exercicio", "dt_refer", "num_doc"],
    )  # fmt: skip
    casos = m.casos_anuais(anual, tabela)
    assert casos.values.tolist() == [["anual_2010_2016", "1", 2012, "81"]]  # 2017 não é de nenhuma ficha


def test_a_republicacao_anual_so_e_comparada_nos_anos_do_aprendizado(monkeypatch: pytest.MonkeyPatch) -> None:
    """A republicação anual de 2018 a 2022 está gasta (Roberto, 25/12/2026): aqui ela nem é comparada."""
    pedidos: list[list[int]] = []

    def compara(avaliadas: pd.DataFrame, _tabela: pd.DataFrame) -> pd.DataFrame:
        pedidos.append(sorted(avaliadas.exercicio))
        return pd.DataFrame([("1", 2012, "2012-12-31", "queda")], columns=["cd_cvm", "exercicio", "dt_refer", "grupo"])

    monkeypatch.setattr(m.republicacoes, "empresa_anos", compara)
    tabela = pd.DataFrame([("1", 2013, "2013-12-31", "81")], columns=["cd_cvm", "exercicio", "dt_refer", "num_doc"])
    avaliadas = pd.DataFrame({"cd_cvm": "1", "exercicio": list(range(2010, 2023)), "dt_refer": "x"})
    assert m.quedas_anuais(avaliadas, tabela).num_doc.tolist() == ["81"]
    assert pedidos == [list(range(2010, 2017))]


def test_nenhum_alerta_ou_sinal_entra_na_leitura_dos_motivos() -> None:
    """Complemento de 25/12/2026, item 2c: o módulo não importa motor, sinal nem laboratório."""
    fonte = Path(m.__file__).read_text(encoding="utf-8")
    importados = set()
    for no in ast.walk(ast.parse(fonte)):
        if isinstance(no, ast.ImportFrom):
            importados |= {f"{no.module}.{a.name}" for a in no.names}
        elif isinstance(no, ast.Import):
            importados |= {a.name for a in no.names}
    assert {x for x in importados if x.startswith("chiocca")} == {
        "chiocca.base", "chiocca.enet_guardado", "chiocca.v2.dados_novos", "chiocca.v2.dados_novos_notas",
        "chiocca.v2.lacre", "chiocca.v2.leitor_f1_2.ler", "chiocca.v2.republicacoes",
        "chiocca.v2.tabelas_cvm"}  # fmt: skip
    assert not re.search(r"alerta_regra|em_alerta|mscore|fscore|laboratorio|motor_v2|sinais_brutos", fonte)


# ---- os trechos e as palavras ----


def test_os_trechos_com_palavra_de_correcao_saem_com_a_pagina() -> None:
    paginas = [
        "1. Contexto operacional\nA Companhia produz cadeiras inventadas.",
        "2.3 Os saldos de 31 de dezembro de 2012 estão sendo reapresentados\npara fins de comparação, em razão da "
        "adoção do CPC 99 (R1).\n" + "Texto sem interesse. " * 80,
        "Nada aqui.",
        "O balanço originalmente apresentado foi alterado para a correção de erro no estoque.",
    ]
    ts = m.trechos(paginas)
    assert sorted(t["pagina"] for t in ts) == [2, 4]
    assert (
        "reapresentados para fins de comparação, em razão da adoção do CPC 99 (R1)" in ts[0]["texto"] + ts[1]["texto"]
    )
    assert all(len(t["texto"]) <= m.TAMANHO_DO_TRECHO for t in ts)
    assert m.trechos(["A Companhia produz mesas inventadas."]) == []


@pytest.mark.parametrize(
    ("texto", "classe"),
    [
        ("Inclusão da nota explicativa 12 e correção do balanço", "muda_numero_nota_ou_relatorio"),
        (
            "Alteração do Relatório do Auditor Independente e da declaração dos diretores",
            "muda_numero_nota_ou_relatorio",
        ),
        ("Inclusão da declaração dos diretores assinada", "so_forma"),
        ("Inclusão da proposta de orçamento de capital", "so_forma"),
        ("Correção do relatório da administração", "so_forma"),
        ("Atendimento ao Ofício inventado 1/2023", "nao_declarado"),
        ("", "nao_declarado"),
    ],
)
def test_a_classificacao_so_por_palavras_da_dfp(texto: str, classe: str) -> None:
    assert m.por_palavras_da_dfp(texto) == classe


@pytest.mark.parametrize(
    ("trechos", "classe"),
    [
        (["Os saldos comparativos foram reapresentados em razão da adoção do CPC 99 (R2)"], "norma_ou_politica_nova"),
        (["reapresentado por mudança de política contábil", "reapresentados para a correção de erro no estoque"],
         "correcao_de_erro"),
        (["Os saldos foram reapresentados pela incorporação da controlada e pela adoção do CPC 99"], "outro_motivo"),
        (["Os saldos comparativos estão sendo reapresentados"], "nao_declarado"),
        ([], "nao_declarado"),
    ],
)  # fmt: skip
def test_a_classificacao_so_por_palavras_da_correcao(trechos: list[str], classe: str) -> None:
    assert m.por_palavras_da_correcao(trechos) == classe


# ---- a máscara ----


def _partes(n: int, k: int) -> list[tuple[int, ...]]:
    """Todas as formas de dividir n casos em k classes."""
    return [(n,)] if k == 1 else [(x, *r) for x in range(n + 1) for r in _partes(n - x, k - 1)]


def _possiveis(
    t: dict[str, dict[str, int]], visto: Any, minimo: Mapping[tuple[str, str], int] | None = None
) -> dict[tuple[str, str], set[int]]:
    """Por força bruta, linha a linha, os valores que cada célula pode ter para quem conhece os casos de cada linha e vê
    a tabela com a máscara, inclusive a linha dos totais; `minimo`, o que se sabe de fora da tabela."""
    colunas = list(next(iter(t.values())))

    def cabe(i: str, linha: Sequence[int]) -> bool:
        return all(
            v == e if isinstance(e, int) else 1 <= v <= 4 if e == m.MENOS_DE_5 else v >= 5
            for v, e in zip(linha, (visto[i][j] for j in colunas), strict=True)
        )

    def soma(a: Sequence[int], b: Sequence[int], sinal: int = 1) -> tuple[int, ...]:
        return tuple(x + sinal * y for x, y in zip(a, b, strict=True))

    menor = minimo or {}
    opcoes = [
        [p for p in _partes(sum(c.values()), len(colunas))
         if cabe(i, p) and all(v >= menor.get((i, j), 0) for j, v in zip(colunas, p, strict=True))]
        for i, c in t.items()
    ]  # fmt: skip
    antes = [{(0,) * len(colunas)}]  # as somas possíveis das primeiras linhas
    for o in opcoes:
        antes.append({soma(s, p) for s in antes[-1] for p in o})
    depois = [{s for s in antes[-1] if cabe(m.TOTAL, s)}]  # as que ainda chegam a um total que cabe na máscara
    for o in reversed(opcoes):
        depois.insert(0, {soma(s, p, -1) for s in depois[0] for p in o})
    achados = {(m.TOTAL, j): {s[k] for s in depois[-1]} for k, j in enumerate(colunas)}
    for q, (i, o) in enumerate(zip(t, opcoes, strict=True)):
        for p in o:
            if any(soma(s, p) in depois[q + 1] for s in antes[q] & depois[q]):
                for j, v in zip(colunas, p, strict=True):
                    achados.setdefault((i, j), set()).add(v)
    return achados


def _deduzidas(t: dict[str, dict[str, int]], visto: Any) -> set[tuple[str, str]]:
    return {(i, j) for (i, j), v in _possiveis(t, visto).items() if visto[i][j] == m.MENOS_DE_5 and len(v) == 1}


def test_a_mascara_da_tabela_nao_deixa_deduzir_pelos_totais() -> None:
    t = {"2012": {"a": 3, "b": 20, "c": 7}, "2013": {"a": 9, "b": 0, "c": 6}}
    visto = m.mascara_da_tabela(t)
    assert visto["2012"]["a"] == m.MENOS_DE_5 and visto["2013"]["b"] == 0  # o 0 fica 0
    assert list(visto) == ["2012", "2013", m.TOTAL] and len(_possiveis(t, visto)[("2012", "a")]) > 1
    # sem nenhum de 1 a 4, nada é escondido
    assert m.mascara_da_tabela({"x": {"a": 5, "b": 0}}) == {"x": {"a": 5, "b": 0}, m.TOTAL: {"a": 5, "b": 0}}


def test_a_mascara_esconde_por_ultimo_a_celula_que_a_pagina_precisa_mostrar() -> None:
    """A de 2012 por norma nova é a pergunta de Roberto: outra é escondida no lugar dela, enquanto der."""
    t = {"2012": {"a": 9, "b": 12, "c": 3}, "2013": {"a": 0, "b": 14, "c": 6}}
    sem, com = m.mascara_da_tabela(t), m.mascara_da_tabela(t, {("2012", "a")})
    assert sem["2012"]["a"] == m.OCULTO and com["2012"]["a"] == 9
    for visto in (sem, com):
        assert visto["2012"]["c"] == m.MENOS_DE_5 and len(_possiveis(t, visto)[("2012", "c")]) > 1
    # quando só ela resolve, ela também é escondida: proteger a contagem de 1 a 4 vem antes
    so = {"2012": {"a": 9, "b": 0, "c": 3}, "2013": {"a": 0, "b": 14, "c": 0}}
    assert m.mascara_da_tabela(so, {("2012", "a")})["2012"]["a"] == m.OCULTO


def _tabelas_sorteadas(quantas: int, semente: int, valores: Sequence[int] = (0, 1, 1, 2, 4, 5, 6, 7)) -> Any:
    """Tabelas nossas de 2 a 4 linhas e 3 ou 4 colunas; os casos de cada linha são públicos: 5 ou mais."""
    sorteio = random.Random(semente)
    while quantas:
        linhas, colunas = "wxyz"[: sorteio.choice([2, 3, 4])], sorteio.choice(["abc", "abcd"])
        t = {i: {j: sorteio.choice(valores) for j in colunas} for i in linhas}
        if min(sum(c.values()) for c in t.values()) >= 5:
            quantas -= 1
            yield t


@pytest.mark.parametrize("por_ultimo", [set(), {("w", "a"), ("x", "b")}])
def test_a_mascara_da_tabela_em_tabelas_sorteadas(por_ultimo: set[tuple[str, str]]) -> None:
    """Em 200 tabelas sorteadas por nós, nenhuma célula de 1 a 4 sai pela conta, conferido por força bruta."""
    conferidas = 0
    for t in _tabelas_sorteadas(200, 3):
        try:
            visto = m.mascara_da_tabela(t, por_ultimo)
        except ValueError:
            continue  # não há o que esconder: o programa para, em vez de publicar
        conferidas += 1
        assert not _deduzidas(t, visto), t
    assert conferidas > 150


def test_a_mascara_ve_a_deducao_que_so_sai_juntando_as_contas() -> None:
    """Olhando cada conta sozinha, nada é deduzido; juntas, só sobra um valor. Achado em 26/12/2026, sem ter saído."""
    t = {
        "w": {"a": 6, "b": 0, "c": 4, "d": 1},
        "x": {"a": 4, "b": 1, "c": 0, "d": 2},
        "y": {"a": 0, "b": 5, "c": 1, "d": 7},
    }
    pouco: Any = {
        "w": {"a": 6, "b": 0, "c": m.MENOS_DE_5, "d": m.MENOS_DE_5},
        "x": {"a": m.MENOS_DE_5, "b": m.MENOS_DE_5, "c": 0, "d": m.MENOS_DE_5},
        "y": {"a": 0, "b": 5, "c": m.MENOS_DE_5, "d": m.OCULTO},
        m.TOTAL: {"a": m.OCULTO, "b": m.OCULTO, "c": 5, "d": 10},
    }
    assert _deduzidas(t, pouco) == {("x", "d")} == m.deduzidas(m.com_os_totais(t), pouco)
    assert not _deduzidas(t, m.mascara_da_tabela(t))


def test_a_conferencia_da_mascara_e_a_da_forca_bruta() -> None:
    """Com células escondidas ao acaso, a conferência acha exatamente as que a força bruta acha."""
    sorteio, achadas = random.Random(5), 0
    for t in _tabelas_sorteadas(150, 7):
        cheia = m.com_os_totais(t)
        visto: Any = {
            i: {j: m.MENOS_DE_5 if 0 < n < 5 else m.OCULTO if n >= 5 and sorteio.random() < 0.4 else n
                for j, n in c.items()} for i, c in cheia.items()
        }  # fmt: skip
        assert m.deduzidas(cheia, visto) == _deduzidas(t, visto), (t, visto)
        achadas += bool(_deduzidas(t, visto))
    assert 20 < achadas < 130


def _leituras(linhas: Sequence[tuple[str, str, int, str, str | None, str | None]]) -> pd.DataFrame:
    return pd.DataFrame(
        [(c, cd, a, n, classe, "", "trecho inventado", palavras) for c, cd, a, n, classe, palavras in linhas],
        columns=m.COLUNAS_DAS_LEITURAS,
    )


def test_a_contagem_publica_so_tem_numero_e_mascara() -> None:
    forma, muda = "so_forma", "muda_numero_nota_ou_relatorio"
    d = m.conta_dfp(_leituras(
        [("dfp", str(i), 2012, str(i), forma if i < 12 else muda, forma) for i in range(20)]
        + [("dfp", str(i), 2018, f"9{i}", muda, muda) for i in range(6)]
        + [("dfp", "50", 2012, "500", None, None), ("dfp", "50", 2012, "501", forma, forma)]
    ))  # fmt: skip
    assert (d["casos"], d["documentos"]) == (27, 28) and d["serve"]
    # um caso não lido: nem o número nem a parte saem, porque um diz o outro
    assert d["nao_lidos"] == m.MENOS_DE_5 and d["parte_lida"] is None and d["parte_com_motivo_declarado"] is None
    em_2012 = d["por_exercicio"]["2012"]
    assert em_2012["nao_lido"] == m.MENOS_DE_5 and em_2012["nao_declarado"] == 0
    assert m.OCULTO in em_2012.values()  # senão, o não lido sairia pela diferença
    assert list(d["por_exercicio"]) == [str(a) for a in range(2012, 2023)] + [m.TOTAL]
    assert d["por_exercicio"]["2018"][forma] == 0 and m.OCULTO in (d["por_exercicio"][m.TOTAL][muda],
                                                                   d["por_exercicio"]["2018"][muda])  # fmt: skip
    # quantos casos há em cada exercício sai à vista: a máscara das classes já conta com isso
    casos = d["casos_por_exercicio"]
    assert (casos["2012"], casos["2013"], casos["2018"]) == (21, 0, 6) and len(casos) == 11
    # as duas leituras: 8 dos 26 casos lidos estão em classes diferentes
    assert d["duas_leituras"]["discordam"] == 8 and d["duas_leituras"]["parte_que_concorda"] == 0.69
    assert "inventado" not in str(d) and not re.search(r"cd_cvm|num_doc", str(d))


def test_o_resumo_so_diz_o_que_a_linha_dos_totais_ja_diz() -> None:
    d = m.conta_dfp(_leituras([("dfp", str(i), 2012, str(i), m.CLASSES_DA_DFP[i % 3], m.MUDA) for i in range(30)]))
    assert d["nao_lidos"] == 0 and d["parte_lida"] == 1.0 and d["parte_com_motivo_declarado"] == 0.667
    assert d["duas_leituras"] == {"discordam": 20, "parte_que_concorda": 0.33, "discordam_sobre_contar": 10}


def test_as_correcoes_tem_uma_tabela_por_conjunto_e_um_so_abaixo_derruba_as_tres() -> None:
    linhas = [(c, str(i), min(anos), f"{c}{i}", m.NORMA if i % 2 else m.ERRO, m.NORMA)
              for c, anos in m.CORRECOES.items() for i in range(20)]  # fmt: skip
    d = m.conta_correcoes(_leituras(linhas))
    assert d["serve"] and list(d["conjuntos"]) == list(m.CORRECOES)
    assert d["conjuntos"][m.ANUAL]["por_exercicio"]["2010"][m.NORMA] == 10
    assert d["conjuntos"][m.ANUAL]["duas_leituras"]["discordam"] == 10
    com_falta = [(*x[:4], None, None) if x[0] == m.ANUAL and int(x[1]) < 5 else x for x in linhas]
    assert not m.conta_correcoes(_leituras(com_falta))["serve"]


# ---- a causa comum das reentregas de 2022 ----

COMITE = "Inclusão do Relatório Anual Resumido do Comitê de Auditoria"


def _de_2022(citam: int, nao_citam: int, com_a_b3: int = 0, muda: int = 9) -> pd.DataFrame:
    """Casos inventados de 2022: os de "só forma" que citam o comitê (parte deles, a pedido da B3), os que não citam e
    os que mudam um número."""
    n = citam + nao_citam + muda
    t = _leituras([("dfp", str(i), 2022, f"d{i}", m.SO_FORMA if i < citam + nao_citam else m.MUDA, None)
                   for i in range(n)])  # fmt: skip
    t["trecho"] = [COMITE + (", conforme ofício da B3" if i < com_a_b3 else "") if i < citam else "Troca da assinatura"
                   for i in range(n)]  # fmt: skip
    return t


def _entregas(datas: dict[str, str]) -> pd.DataFrame:
    """O índice inventado: a primeira entrega de cada companhia em março e a nova na data dada."""
    linhas = [(num, "2022-12-31", v, d, num if v == 2 else f"1{num}")
              for num, nova in datas.items() for v, d in ((1, "2023-03-10"), (2, nova))]  # fmt: skip
    return pd.DataFrame(linhas, columns=["cd_cvm", "dt_refer", "versao", "receb", "num_doc"])


def test_a_causa_comum_de_2022_sai_so_em_contagens() -> None:
    t = _de_2022(citam=20, nao_citam=6, com_a_b3=12)
    datas = {f"d{i}": "2023-09-15" if i < 13 else "2024-02-10" for i in range(35)} | {"tarde": "2024-05-02"}
    d = m.causa_de_2022(t, _entregas(datas))
    assert d["so_forma"] == {"citam_o_comite": 20, "nao_citam": 6} and d["maior_parte_dos_casos"]
    assert d["dos_que_citam"] == {"citam_a_b3": 12, "nao_citam": 8}
    assert d["entregas_dos_que_citam"] == {"de_agosto_a_novembro_de_2023": 13, "noutros_meses": 7}
    # o índice público, com todas as companhias: a de maio de 2024 já passou dos 12 meses depois do corte
    assert d["indice_publico"] == {"entregas_novas": 35, "de_agosto_a_novembro_de_2023": 13}
    assert "Comitê" not in str(d) and not re.search(r"cd_cvm|num_doc|d\d", str(d))


def test_na_causa_comum_de_2022_nenhuma_contagem_de_1_a_4_sai_pela_diferenca() -> None:
    datas = {f"d{i}": "2023-09-15" for i in range(40)}
    d = m.causa_de_2022(_de_2022(citam=20, nao_citam=3, com_a_b3=18), _entregas(datas))
    assert d["so_forma"] == {"citam_o_comite": m.OCULTO, "nao_citam": m.MENOS_DE_5}
    # com o total escondido, as partes dele também ficam: somadas, elas o mostrariam
    assert d["dos_que_citam"] == {"citam_a_b3": m.OCULTO, "nao_citam": m.MENOS_DE_5}
    assert d["entregas_dos_que_citam"] == {"de_agosto_a_novembro_de_2023": m.OCULTO, "noutros_meses": 0}


def test_a_causa_comum_nao_mostra_o_que_a_tabela_das_classes_escondeu() -> None:
    t = _de_2022(citam=20, nao_citam=6, com_a_b3=12, muda=3)  # 3 que mudam: a tabela esconde quantas são "só forma"
    assert m.conta_dfp(t)["por_exercicio"]["2022"][m.SO_FORMA] == m.OCULTO
    d = m.causa_de_2022(t, _entregas({f"d{i}": "2023-09-15" for i in range(29)}))
    assert d["so_forma"] == {"citam_o_comite": m.OCULTO, "nao_citam": m.OCULTO} and d["maior_parte_dos_casos"]
    assert set(d["dos_que_citam"].values()) == {m.OCULTO}


def test_a_causa_comum_so_conta_o_exercicio_de_2022_e_so_a_classe_so_forma() -> None:
    t = _de_2022(citam=8, nao_citam=5)
    t.loc[t.classe == m.MUDA, "trecho"] = COMITE  # cita, mas também mudou um número: continua contando
    antes = t.assign(exercicio=2019, num_doc="x" + t.num_doc)
    datas = {f"d{i}": "2023-09-15" for i in range(22)}
    d = m.causa_de_2022(pd.concat([t, antes]), _entregas(datas))
    assert d["so_forma"] == {"citam_o_comite": 8, "nao_citam": 5} and not d["maior_parte_dos_casos"]


# ---- a causa comum de 2012 ----


def _de_2012(paginas: Sequence[str], conjunto: str = m.ANUAL) -> tuple[pd.DataFrame, dict[str, list[str] | None]]:
    """Casos inventados de 2012 por norma nova: o trecho está na página 3, e cada texto dado, na página 2."""
    n = len(paginas)
    t = _leituras([(conjunto, str(i), 2012, f"{conjunto}{i}", m.NORMA, None) for i in range(n)])
    t["pagina"] = "3"
    return t, {f"{conjunto}{i}": ["CPC 33", p, "trecho inventado", "nada"] for i, p in enumerate(paginas)}


def test_a_causa_comum_de_2012_conta_as_notas_que_citam_as_normas_de_2013() -> None:
    t, paginas = _de_2012(
        ["adotou o CPC 33 (R1)"] * 6 + ["a IAS 19 revisada"] * 5 + ["o CPC nº 19 (R2)"] * 7 + ["outra"] * 5
    )
    d = m.causa_de_2012(t, paginas)[m.ANUAL]
    # a página 1 cita o CPC 33 em todas, mas ela não é vizinha da página do trecho
    assert d["citam_a_de_beneficios_a_empregados"] == {"citam": 11, "nao_citam": 12}
    assert d["citam_uma_das_quatro"] == {"citam": 18, "nao_citam": 5}


def test_na_causa_comum_de_2012_so_entram_as_quedas_de_2012_por_norma_nova() -> None:
    t, paginas = _de_2012(["IFRS 10"] * 8)
    trimestre, outras = _de_2012(["CPC 18 (R2) e CPC 33 (R1)"] * 9, m.TRIMESTRE_ANTES)
    por_erro = t.assign(classe=m.ERRO, cd_cvm="e" + t.cd_cvm, num_doc="e" + t.num_doc)
    de_2013 = t.assign(exercicio=2013, num_doc="x" + t.num_doc)
    depois = trimestre.assign(conjunto=m.TRIMESTRE_DEPOIS, exercicio=2018, num_doc="y" + trimestre.num_doc)
    d = m.causa_de_2012(pd.concat([t, trimestre, por_erro, de_2013, depois]), paginas | outras)
    assert list(d) == [m.ANUAL, m.TRIMESTRE_ANTES]
    assert d[m.ANUAL] == {"citam_a_de_beneficios_a_empregados": {"citam": 0, "nao_citam": 8},
                          "citam_uma_das_quatro": {"citam": 8, "nao_citam": 0}}  # fmt: skip
    assert d[m.TRIMESTRE_ANTES]["citam_a_de_beneficios_a_empregados"] == {"citam": 9, "nao_citam": 0}
    assert not re.search(r"cd_cvm|num_doc|inventado", str(d))


def test_na_causa_comum_de_2012_a_mascara_vale_como_na_tabela() -> None:
    t, paginas = _de_2012(["CPC 33"] * 9 + ["outra"] * 2)
    d = m.causa_de_2012(t, paginas)[m.ANUAL]
    assert d["citam_a_de_beneficios_a_empregados"] == {"citam": m.OCULTO, "nao_citam": m.MENOS_DE_5}
    # três por erro no mesmo ano: a tabela das classes esconde quantas são por norma, e aqui também
    por_erro = t.head(3).assign(classe=m.ERRO, cd_cvm="e" + t.cd_cvm, num_doc="e" + t.num_doc)
    junto = pd.concat([t, por_erro])
    t2, mais = _de_2012(["CPC 33"] * 6 + ["outra"] * 5)
    junto2 = pd.concat([t2, por_erro])
    assert m.conta_correcoes(_com_os_outros(junto2))["conjuntos"][m.ANUAL]["por_exercicio"]["2012"][m.NORMA] == m.OCULTO
    assert set(m.causa_de_2012(_com_os_outros(junto2), mais)[m.ANUAL]["citam_uma_das_quatro"].values()) == {m.OCULTO}
    assert m.causa_de_2012(_com_os_outros(junto), paginas)[m.ANUAL]["citam_uma_das_quatro"]["citam"] == m.OCULTO


def _com_os_outros(t: pd.DataFrame) -> pd.DataFrame:
    """Os casos dados e, em cada conjunto que falta, seis casos por erro."""
    faltam = [c for c in m.CORRECOES if c not in set(t.conjunto)]
    return pd.concat([t, _leituras([(c, f"o{i}", max(m.CORRECOES[c]), f"{c}o{i}", m.ERRO, None)
                                    for c in faltam for i in range(6)])])  # fmt: skip


# ---- a tabela das leituras ----


def _casos() -> pd.DataFrame:
    return pd.DataFrame(
        [("dfp", "1", 2012, "10"), ("dfp", "2", 2013, "11"), ("dfp", "3", 2013, "12")], columns=m.COLUNAS_DOS_CASOS
    )


def test_a_tabela_das_leituras_traz_o_texto_literal_do_campo() -> None:
    textos: dict[str, str | None] = {"10": "Inclusão da declaração  dos diretores", "11": "", "12": None}
    escolhas = pd.DataFrame([("10", m.SO_FORMA), ("11", m.NAO_DECLARADO), ("12", None)], columns=["num_doc", "classe"])
    t = m.junta_dfp(_casos(), escolhas, textos)
    assert list(t.columns) == m.COLUNAS_DAS_LEITURAS and t.num_doc.tolist() == ["10", "11", "12"]
    assert t.trecho.tolist() == ["Inclusão da declaração  dos diretores", "", ""]
    assert t.por_palavras.tolist()[:2] == [m.SO_FORMA, m.NAO_DECLARADO] and pd.isna(t.por_palavras[2])
    assert pd.isna(t.classe[2])
    for linhas, erro in (
        ([("10", m.SO_FORMA), ("11", m.NAO_DECLARADO)], "documentos"),  # falta um
        ([("10", m.SO_FORMA), ("11", m.NAO_DECLARADO), ("12", m.MUDA)], "não abriu"),
        ([("10", m.SO_FORMA), ("11", None), ("12", None)], "sem classe"),
        ([("10", m.NORMA), ("11", m.NAO_DECLARADO), ("12", None)], "classe"),
        ([("10", m.SO_FORMA), ("11", m.SO_FORMA), ("12", None)], "vazio"),  # campo vazio só pode ser não declarado
    ):
        with pytest.raises(ValueError, match=erro):
            m.junta_dfp(_casos(), pd.DataFrame(linhas, columns=["num_doc", "classe"]), textos)


def test_o_trecho_das_notas_tem_de_estar_na_pagina_dita() -> None:
    casos = pd.DataFrame([(m.ANUAL, "1", 2012, "20"), (m.ANUAL, "2", 2012, "21")], columns=m.COLUNAS_DOS_CASOS)
    paginas: dict[str, list[str] | None] = {
        "20": ["Capa inventada", "Os saldos foram\nreapresentados pela adoção do CPC 99."],
        "21": ["Nada sobre isso."],
    }
    colunas = ["num_doc", "classe", "pagina", "trecho"]
    certas = [("20", m.NORMA, 2, "foram reapresentados pela adoção do CPC 99"), ("21", m.NAO_DECLARADO, None, None)]
    t = m.junta_correcoes(casos, pd.DataFrame(certas, columns=colunas), paginas)
    assert t.por_palavras.tolist() == [m.NORMA, m.NAO_DECLARADO] and t.pagina.tolist() == ["2", ""]
    for errada, erro in (
        (("20", m.NORMA, 1, "foram reapresentados pela adoção do CPC 99"), "página"),
        (("20", m.NORMA, 2, "foram reapresentados por outra razão"), "página"),
        (("20", m.NORMA, None, None), "trecho"),  # só o não declarado fica sem trecho
    ):
        with pytest.raises(ValueError, match=erro):
            m.junta_correcoes(casos, pd.DataFrame([errada, certas[1]], columns=colunas), paginas)


def test_cada_leitura_tem_a_sua_tabela_e_vale_a_mais_nova(tmp_path: Path) -> None:
    assert m.tabela_das_leituras(tmp_path, "dfp") is None
    for data in ("2026-12-25", "2026-12-26"):
        (tmp_path / m.LEITURAS / data).mkdir(parents=True)
    t = _leituras([("dfp", "1", 2012, "10", None, None)])
    t.to_csv(tmp_path / m.LEITURAS / "2026-12-25" / "dfp.csv", index=False)
    t.to_csv(tmp_path / m.LEITURAS / "2026-12-26" / "correcoes.csv", index=False)
    achada = m.tabela_das_leituras(tmp_path, "dfp")
    assert achada is not None and achada.parent.name == "2026-12-25"
    lida = m.le_leituras(achada)
    assert lida.cd_cvm.tolist() == ["1"] and pd.isna(lida.classe[0]) and list(lida.columns) == m.COLUNAS_DAS_LEITURAS


def test_a_leitura_e_conferida_e_gravada_no_ambiente(tmp_path: Path) -> None:
    pasta = tmp_path / "privados" / "cvm" / "enet-motivos" / "2026-12-25"
    pasta.mkdir(parents=True)
    pagina = '<input name="hdnReapresentacaoCancelamento" value="R"/>'
    pagina += '<span id="lblMotivoCancelamentoReapresentacao">{}</span>'
    (pasta / "enet_10_motivo.html").write_text(pagina.format("Inclusão da declaração dos diretores"), encoding="utf-8")
    (pasta / "enet_11_motivo.html").write_text(pagina.format(""), encoding="utf-8")
    escolhas = tmp_path / "escolhas.csv"
    escolhas.write_text(f"num_doc,classe\n10,{m.SO_FORMA}\n11,{m.NAO_DECLARADO}\n12,\n", encoding="utf-8")
    destino = m.registra("dfp", tmp_path / "privados", escolhas, _casos(), tmp_path)
    assert destino == tmp_path / "resultados" / "motivos" / "dfp.csv"
    t = m.le_leituras(destino)
    assert t.classe.tolist()[:2] == [m.SO_FORMA, m.NAO_DECLARADO] and pd.isna(t.classe[2])  # a 12 não foi guardada
    assert t.trecho[0] == "Inclusão da declaração dos diretores"
