"""O documento dos motivos (decisões de Roberto de 25/12/2026): sai dos JSON, muda com o que a leitura achou e não
mostra o que a máscara esconde. As leituras e as contagens daqui são inventadas."""

from __future__ import annotations

import copy
import itertools
import json
import re
from typing import Any

import pandas as pd
import pytest

from chiocca.v2 import acontecimentos as ac
from chiocca.v2 import motivos as m
from chiocca.v2 import motivos_textos as mt
from tests.test_v2_docs import numeros
from tests.test_v2_motivos import _possiveis

COMITE = "Inclusão do Relatório Anual Resumido do Comitê de Auditoria, conforme ofício da B3"


def _tabela(linhas: list[tuple[str, int, str | None, str]]) -> pd.DataFrame:
    """Uma linha por caso inventado: o conjunto, o exercício, a classe e o trecho."""
    return pd.DataFrame(
        [(c, str(i), ano, f"n{i}", classe, "1", trecho, classe) for i, (c, ano, classe, trecho) in enumerate(linhas)],
        columns=m.COLUNAS_DAS_LEITURAS,
    )


def _contagem(comite: int = 20, sem_comite: int = 6, nao_lidos: int = 0) -> dict[str, Any]:
    """O que `motivos contar` escreveria, das leituras inventadas."""
    dfp = _tabela([("dfp", 2022, m.SO_FORMA, COMITE)] * comite + [("dfp", 2022, m.SO_FORMA, "assinatura")] * sem_comite
                  + [("dfp", 2022, m.MUDA, "nota 5")] * 8 + [("dfp", 2019, m.MUDA, "nota 5")] * 12
                  + [("dfp", 2019, m.NAO_DECLARADO, "")] * 5 + [("dfp", 2019, None, "")] * nao_lidos)  # fmt: skip
    correcoes = _tabela(
        [(c, a, k, "CPC 33 (R1)") for c, anos in m.CORRECOES.items() for a in anos
         for k in (m.NORMA,) * (9 if a == 2012 else 5) + (m.ERRO, m.OUTRO) * 6]
        + [(m.ANUAL, 2013, None, "")] * nao_lidos
    )  # fmt: skip
    indice = pd.DataFrame(
        [(f"c{i}", "2022-12-31", v, d, f"x{i}" if v == 1 else f"n{i}") for i in range(comite)
         for v, d in ((1, "2023-03-10"), (2, "2023-09-15" if i < 12 else "2024-01-20"))],
        columns=["cd_cvm", "dt_refer", "versao", "receb", "num_doc"],
    )  # fmt: skip
    paginas: dict[str, list[str] | None] = {n: ["adotou o CPC 33 (R1)"] for n in correcoes.num_doc}
    return {
        "leituras": {"dfp": {"sha256": "a"}, "correcoes": {"sha256": "b"}},
        "dfp_entregue_de_novo": m.conta_dfp(dfp), "numero_corrigido": m.conta_correcoes(correcoes),
        "causa_de_2022": m.causa_de_2022(dfp, indice), "causa_de_2012": m.causa_de_2012(correcoes, paginas),
    }  # fmt: skip


def _acontecimentos(serve_dfp: bool = True, serve_correcoes: bool = True) -> dict[str, Any]:
    """O que `acontecimentos` escreveria: um período e dois exercícios por acontecimento, inventados."""
    d: dict[str, Any] = {"leituras": {"dfp": {"sha256": "a", "serve": serve_dfp},
                                      "correcoes": {"sha256": "b", "serve": serve_correcoes}}}  # fmt: skip
    for nome in ac.DESFECHOS:
        d[nome] = {"periodos": {"2018-2022": {"empresa_anos": 2345, "antes": 157, "sairam": 31, "acontecimentos": 126}}}
        if nome != ac.APRENDIZADO:
            d[nome]["acontecimentos_por_exercicio"] = {"2018": 57, "2022": m.OCULTO}
    return d


def _documentos(d: dict[str, Any], a: dict[str, Any] | None = None) -> tuple[str, str]:
    a = a or _acontecimentos(d["dfp_entregue_de_novo"]["serve"], d["numero_corrigido"]["serve"])
    return mt.documento(d, a, "pt"), mt.documento(d, a, "en")


def test_os_documentos_guardados_sao_os_que_saem_dos_json() -> None:
    for caminho, texto in mt.documentos().items():
        assert caminho.read_text(encoding="utf-8") == texto, caminho.name


def test_os_dois_idiomas_dizem_os_mesmos_numeros() -> None:
    for d in (_contagem(), _contagem(comite=9, sem_comite=3, nao_lidos=2), _contagem(nao_lidos=40)):
        pt, en = _documentos(d)
        assert numeros(pt, "pt") == numeros(en, "en")


def test_com_as_duas_leituras_acima_dos_80_por_cento() -> None:
    pt, en = _documentos(_contagem())
    assert "lido e classificado em 100,0% dos casos e estava declarado em 90,2%" in pt
    assert 'a classe "só forma" deixa de contar' in pt and '"norma ou política contábil nova" deixa de contar' in pt
    assert "sai inteira do desfecho" not in pt and "sai inteiro do aprendizado" not in pt
    assert '"form only" stops counting' in en and '"new accounting standard or policy" stops counting' in en


def test_abaixo_dos_80_por_cento_o_texto_diz_o_que_sai() -> None:
    pt, en = _documentos(_contagem(nao_lidos=40))
    assert (
        "a DFP entregue de novo sai inteira do desfecho" in pt and "2012 sai inteiro do aprendizado e da escolha" in pt
    )
    assert "deixa de contar como" not in pt and "stops counting as" not in en
    assert "Não lido" in pt and "Not read" in en  # a coluna só aparece quando há algum


def test_a_causa_de_2022_e_dita_pelo_tamanho_dela() -> None:
    pt, en = _documentos(_contagem())
    assert "**A maior parte dos casos de 2022 tem a mesma causa:**" in pt and "**Most of the 2022 cases" in en
    assert 'Dos casos "só forma" de 2022, 20 citam esse relatório no motivo e 6 não citam.' in pt
    assert "Dos que o citam, todos citam também a B3, a bolsa." in pt
    assert "Essas DFPs voltaram 12 de agosto a novembro de 2023 e 8 em outros meses." in pt
    assert "12 das 20 entregas novas da DFP de 2022" in pt and "art. 22, § 1º" in pt
    pt, _ = _documentos(_contagem(comite=6, sem_comite=5))
    assert "**Uma causa se repete em 2022, mas não chega à maior parte dos casos:**" in pt


def test_a_causa_nao_mostra_o_que_a_mascara_esconde() -> None:
    pt, en = _documentos(_contagem(comite=20, sem_comite=3))
    assert 'Dos casos "só forma" de 2022, todos citam esse relatório no motivo, menos uns poucos (menos de 5).' in pt
    assert "all mention that report in the reason, except a few (fewer than 5)." in en
    trecho = pt[pt.index("### O que explicou as DFPs") : pt.index("No índice público")]
    assert "20 citam" not in trecho and "3 não" not in trecho


@pytest.mark.parametrize(
    "partes,feminino,dito",
    [
        ({"a": 7, "b": 6}, False, "7 citam e 6 não"),
        ({"a": 7, "b": 0}, True, "todas citam"),
        ({"a": 0, "b": 7}, True, "nenhuma cita"),
        ({"a": m.OCULTO, "b": m.MENOS_DE_5}, True, "todas citam, menos umas poucas (menos de 5)"),
        ({"a": m.MENOS_DE_5, "b": m.OCULTO}, False, "uns poucos (menos de 5) citam"),
        ({"a": m.OCULTO, "b": m.OCULTO}, False, "uns citam, e outros não"),
        ({"a": m.OCULTO, "b": m.OCULTO}, True, "umas citam, e outras não"),
    ],
)
def test_um_total_partido_em_dois_e_dito_por_extenso(partes: dict[str, int | str], feminino: bool, dito: str) -> None:
    assert mt._em_duas(partes, ("citam", "não", "cita"), "pt", feminino) == dito


def test_a_causa_de_2012_traz_as_quatro_normas_com_a_fonte() -> None:
    pt, en = _documentos(_contagem())
    assert (
        "As quedas anuais de 2012 foram: 9 por norma ou política contábil nova, 6 por correção de erro e 6 por outro"
        in pt
    )
    assert "| 2012 | 21 | 9 | 6 | 6 | 0 |" in pt and "| Exercício | Casos | Norma" in pt  # os casos e as classes
    assert "por norma nova, todas citam na nota a norma de benefícios a empregados, o CPC 33 (R1)" in pt
    for n in (694, 695, 696, 698):
        assert f"/deli{n}.pdf" in pt and f"/deli{n}.pdf" in en
    assert "não é erro nem manipulação" in pt and "01/01/2013" in pt and "2013-01-01" in en


@pytest.mark.parametrize("conjunto", [m.ANUAL, m.TRIMESTRE_ANTES])
def test_se_a_norma_nova_nao_for_a_causa_mais_comum_de_2012_o_documento_nao_sai(conjunto: str) -> None:
    d = _contagem()
    linha = d["numero_corrigido"]["conjuntos"][conjunto]["por_exercicio"]["2012"]
    linha[m.ERRO] = linha[m.NORMA] + 1
    with pytest.raises(ValueError, match="mais comum"):
        _documentos(d)


def test_na_frase_de_2012_o_numero_oculto_e_dito_como_5_ou_mais() -> None:
    d = _contagem()
    d["numero_corrigido"]["conjuntos"][m.ANUAL]["por_exercicio"]["2012"][m.ERRO] = m.OCULTO
    pt, en = _documentos(d)
    assert "2012 foram: 9 por norma ou política contábil nova, 5 ou mais por correção de erro e 6 por outro" in pt
    assert "9 because of a new accounting standard or policy, 5 or more to correct an error and 6 for another" in en


def test_os_dois_json_tem_de_vir_das_mesmas_leituras() -> None:
    d, a = _contagem(), _acontecimentos()
    outra = copy.deepcopy(a)
    outra["leituras"]["dfp"]["sha256"] = "z"
    with pytest.raises(ValueError, match="mesma leitura"):
        _documentos(d, outra)
    with pytest.raises(ValueError, match="80%"):
        _documentos(d, _acontecimentos(serve_correcoes=False))


def _quantos_sairam(a: dict[str, Any], antes: dict[str, int]) -> list[dict[str, int]]:
    """Todas as formas de repartir, por exercício, os que deixaram de contar, pelo que está publicado."""
    serie, periodos = a["acontecimentos_por_exercicio"], a["periodos"]
    anos = {n: [x for x in serie if int(n[:4]) <= int(x) <= int(n[-4:])] for n in periodos}
    do_periodo: list[list[dict[str, int]]] = []
    for nome, p in periodos.items():
        opcoes = [range(1, 5) if serie[x] == m.OCULTO else [antes[x] - serie[x]] for x in anos[nome]]
        soma = range(1, 5) if p["sairam"] == m.MENOS_DE_5 else [p["sairam"]]
        do_periodo.append([dict(zip(anos[nome], q, strict=True)) for q in itertools.product(*opcoes) if sum(q) in soma])
    return [{k: v for d in q for k, v in d.items()} for q in itertools.product(*do_periodo)]


def test_as_duas_tabelas_publicadas_juntas_nao_deixam_deduzir_nenhuma_contagem_de_1_a_4() -> None:
    """A das classes e a de antes e depois, com as contagens de antes, já publicadas em docs/dados_novos_numeros.json:
    um caso que deixou de contar é da classe que deixa de contar."""
    d, a = (json.loads(p.read_text(encoding="utf-8")) for p in (m.DESTINO, ac.DESTINO))
    antes = json.loads(ac.PUBLICADOS.read_text(encoding="utf-8"))["desfechos_novos"]
    sairam = {k: _quantos_sairam(a[k], antes[k]["acontecimentos_por_exercicio"]) for k in (ac.PROBLEMA, ac.TRIMESTRE)}
    for k, combinacoes in sairam.items():
        for x, n in a[k]["acontecimentos_por_exercicio"].items():
            assert n != m.OCULTO or len({c[x] for c in combinacoes}) > 1, (k, x)
    conjuntos = d["numero_corrigido"]["conjuntos"]
    tabelas = [(d["dfp_entregue_de_novo"], m.SO_FORMA, sairam[ac.PROBLEMA])]
    tabelas += [(conjuntos[c], m.NORMA, sairam[ac.TRIMESTRE]) for c in (m.TRIMESTRE_ANTES, m.TRIMESTRE_DEPOIS)]
    tabelas.append(
        (conjuntos[m.ANUAL], m.NORMA, [{}])
    )  # ali, o que saiu é a própria classe, e nada se soma ao que se vê
    for tabela, classe, combinacoes in tabelas:
        visto, casos = tabela["por_exercicio"], tabela["casos_por_exercicio"]
        cheia = {x: {c: casos[x] if k == 0 else 0 for k, c in enumerate(visto[x])} for x in casos}
        achados: dict[tuple[str, str], set[int]] = {}
        for minimo in {tuple(sorted((x, n) for x, n in c.items() if x in casos)) for c in combinacoes}:
            for celula, v in _possiveis(cheia, visto, {(x, classe): n for x, n in minimo}).items():
                achados.setdefault(celula, set()).update(v)
        assert achados and all(len(v) > 1 for (i, j), v in achados.items() if visto[i][j] == m.MENOS_DE_5)


def test_as_contagens_de_antes_e_depois_saem_com_a_mascara() -> None:
    pt, en = _documentos(_contagem())
    assert "| Problema no documento (BR-EXP-007) | 2018 a 2022 | 2.345 | 157 | 31 | 126 |" in pt
    assert "| Problem in the filing (BR-EXP-007) | 2018 to 2022 | 2,345 | 157 | 31 | 126 |" in en
    assert "| 2022 | oculto | oculto | oculto |" in pt and "| 2022 | hidden | hidden | hidden |" in en


def test_nenhum_documento_ou_companhia_sai() -> None:
    for texto in _documentos(_contagem()):
        assert not re.search(r"\bn\d+\b|\bc\d+\b", texto) and "ofício" not in texto.lower()
