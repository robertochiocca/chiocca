"""A página com as tabelas da amostra, para o artigo (pedido de Roberto de 31/12/2026, item 5), em PT e EN: sai inteira
do resultado gravado pelo laboratório, com os totais já publicados dos dois estudos, sem nome de companhia, com a
máscara, e fora do README, do site e da API."""

from __future__ import annotations

import copy
import json
import re
from functools import cache
from pathlib import Path
from typing import Any

import pytest

from chiocca import artigo_amostra as p
from chiocca.base import RAIZ
from chiocca.v2.dados_novos import MENOS_DE_5, OCULTO
from tests.test_v2_docs import PARES

IDIOMAS = ("pt", "en")


@cache
def _json(caminho: str) -> Any:
    return json.loads((RAIZ / caminho).read_text(encoding="utf-8"))


def _resultado() -> dict[str, Any]:
    return copy.deepcopy(_json(p.RESULTADO.relative_to(RAIZ).as_posix()))


def _linhas_da_tabela(texto: str, titulo: str) -> list[list[str]]:
    """As linhas da primeira tabela depois de um título, sem o cabeçalho."""
    bloco = texto.split(titulo, 1)[1]
    tabela = next(b for b in bloco.split("\n\n") if b.startswith("| "))
    return [[c.strip() for c in x.strip("|").split(" | ")] for x in tabela.splitlines()[2:]]


@pytest.mark.parametrize("lang", IDIOMAS)
def test_a_pagina_e_a_gerada_do_resultado(lang: str) -> None:
    assert (RAIZ / p.PAGINAS[lang]).read_text(encoding="utf-8") == p.texto(_resultado(), lang)


def test_a_pagina_tem_o_par_em_ingles_conferido() -> None:
    assert (p.PAGINAS["pt"], p.PAGINAS["en"]) in PARES


def test_os_totais_sao_os_ja_publicados_dos_dois_estudos() -> None:
    paises, amostra = _resultado()["paises"], _json("docs/resultados_numeros.json")["amostra"]
    br, eua = paises["brasil"]["total"], paises["eua"]["total"]
    assert br["sem_versao"] == amostra["fora_sem_versao_da_epoca"] and br["sem_receita"] == amostra["fora_sem_receita"]
    assert br["entra"] + br["nenhum_sinal"] == amostra["nao_financeira"] + amostra["financeira"]
    publicado = _json("docs/eua_resultado.json")
    fora = publicado["exclusoes"]
    assert eua == {"todas": fora["empresa_anos"], "entra": fora["nao_financeiras_avaliadas_v1"], "companhias": 5959,
                   "sem_versao": fora["(1) fora_sem_versao_publica"], "financeira": fora["(2) fora_financeira"],
                   "spac": fora["(3) fora_spac"], "sem_receita": fora["(4) fora_sem_receita"],
                   "nenhum_sinal": fora["(5) sem_nenhum_sinal"] + fora["so_o_v2_avalia"]}  # fmt: skip
    for linha in paises["eua"]["por_exercicio"]:
        ano = publicado["por_exercicio"][str(linha["exercicio"])]
        assert (linha["todas"], linha["entra"]) == (ano["empresa_anos"], ano["avaliadas_v1"])


@pytest.mark.parametrize(("lang", "soma"), [("pt", "7.455"), ("en", "7,455")])
def test_a_pagina_liga_as_que_entram_a_amostra_do_estudo_1(lang: str, soma: str) -> None:
    """O estudo 1 conta na amostra também as sem nenhum sinal: sem isso, os dois números pareceriam não bater."""
    amostra = _json("docs/resultados_numeros.json")["amostra"]
    assert amostra["nao_financeira"] + amostra["financeira"] == 7_455
    do_brasil = (RAIZ / p.PAGINAS[lang]).read_text(encoding="utf-8").split("\n## 2. ")[1].split("\n### ")[0]
    assert soma in do_brasil


def test_cada_tabela_soma_o_total() -> None:
    for pais, r in _resultado()["paises"].items():
        total = r["total"]
        for k in set(total) - {"companhias"}:
            assert sum(x[k] for x in r["por_exercicio"]) == total[k], (pais, k)
        assert sum(x["entra"] or 0 for x in r["por_setor"]) == total["entra"]
        for x in (*r["por_exercicio"], total):
            assert x["todas"] == x["entra"] + sum(x[m] for m in total if m not in ("todas", "entra", "companhias"))


def test_as_contas_que_faltam_batem_com_o_que_ja_estava_publicado() -> None:
    contas = {k: {c["conta"]: c for c in r["contas"]["linhas"]} for k, r in _resultado()["paises"].items()}
    motivos = _json("docs/resultados_numeros.json")["nao_calculaveis"]["DEPI"]["motivos"]
    assert contas["brasil"]["depreciacao"]["falta"] == motivos["conta_ausente:depreciacao"]
    eua_03 = _json("docs/laboratorio/resultados/EUA-03-v1.json")["linha_de_base"]["registrado"]
    assert contas["eua"]["despesas_vendas_e_administrativas"]["falta"] == eua_03["sem_despesas_vendas"]
    # o EUA-03 só conta a falta da dívida de longo prazo quando há o passivo circulante
    assert contas["eua"]["emprestimos_lp"]["falta"] >= eua_03["sem_emprestimos_lp"]
    assert _resultado()["paises"]["eua"]["contas"]["base"] == eua_03["nao_financeiras"]


def test_nenhum_numero_de_1_a_4_e_nenhuma_celula_de_menos_de_5_companhias() -> None:
    def numeros(x: Any) -> list[int]:
        if isinstance(x, dict):
            return [n for k, v in x.items() if k not in ("celulas_em_outros", "celulas_suprimidas") for n in numeros(v)]
        if isinstance(x, list):
            return [n for v in x for n in numeros(v)]
        return [x] if isinstance(x, int) and not isinstance(x, bool) else []

    for r in _resultado()["paises"].values():
        achados = numeros(r)
        assert len(achados) > 200 and [n for n in achados if 0 < n < 5] == []


def test_o_que_foi_lido_e_as_tabelas_por_companhia_estao_guardados() -> None:
    """Cada arquivo lido tem o SHA-256 de uma cópia do inventário, e as duas tabelas por companhia, a cópia delas no
    repositório privado."""
    execucao = _resultado()["execucao"]
    itens = {i["sha256"]: i for i in _json("docs/auditoria/inventario_dados_brutos.json")["itens"]}
    for caminho, sha in execucao["entradas"]["brasil"].items():
        assert itens[sha]["situacao"] == "chiocca-dados-privados", caminho
    registro = _json("docs/eua_depois_do_resultado.json")["execucao"]["tabela_sha256"]
    assert execucao["entradas"]["eua"]["resultados/eua/empresa_anos.csv.gz"] == registro
    for tabela in execucao["tabelas"].values():
        assert itens[tabela["sha256"]]["situacao"] == "chiocca-dados-privados"
        assert itens[tabela["sha256"]]["arquivo"].endswith("/" + tabela["arquivo"])


@pytest.mark.parametrize(
    ("lang", "menos", "oculto"), [("pt", "menos de 5", "oculto"), ("en", "fewer than 5", "hidden")]
)
def test_os_numeros_escondidos_saem_escritos_nos_dois_idiomas(lang: str, menos: str, oculto: str) -> None:
    r = _resultado()
    setor, outro = r["paises"]["brasil"]["por_setor"][:2]
    setor["sem_receita"], outro["sem_receita"] = MENOS_DE_5, OCULTO
    r["paises"]["brasil"]["contas"]["linhas"][0] |= {"falta": MENOS_DE_5, "zero": OCULTO}
    texto = p.texto(r, lang)
    linhas = _linhas_da_tabela(texto, p.TITULOS[lang]["brasil_setor"])
    assert (linhas[0][4], linhas[1][4]) == (menos, oculto)
    conta = _linhas_da_tabela(texto, p.TITULOS[lang]["contas"])[0]
    assert conta[2:4] == [menos, oculto]


@pytest.mark.parametrize(("lang", "em_servicos"), [("pt", "em Serviços"), ("en", "in Services")])
def test_o_setor_somado_a_servicos_diz_onde_esta(lang: str, em_servicos: str) -> None:
    r = _resultado()
    assert {k: x["somados_a_servicos"] for k, x in r["paises"].items()} == {"brasil": [], "eua": ["sem_setor"]}
    linhas = _linhas_da_tabela(p.texto(r, lang), p.TITULOS[lang]["eua_setor"])
    assert [x[1:3] for x in linhas if em_servicos in x] == [[em_servicos, em_servicos]]


@pytest.mark.parametrize(
    ("lang", "novos"), [("pt", ("39.984", "12,3%", "25,0%")), ("en", ("39,984", "12.3%", "25.0%"))]
)
def test_a_leitura_do_fim_sai_das_tabelas(lang: str, novos: tuple[str, ...]) -> None:
    """A última seção muda com o resultado: nenhum número dela é escrito à mão."""

    def fim(r: dict[str, Any]) -> str:
        return p.texto(r, lang).split(f"## {p.TITULOS[lang]['diferenca']}")[1]

    antes, r = fim(_resultado()), _resultado()
    assert "## " not in antes and len(antes) < 2_500  # é a última seção, e curta
    r["paises"]["eua"]["total"]["entra"] += 5_000
    r["paises"]["brasil"]["tamanho_e_divida"]["todas"]["celulas"][0]["alavancagem_mediana"] = 0.123
    for c in r["paises"]["eua"]["contas"]["linhas"]:
        c["falta"] = 12_563
    assert [(n in antes, n in fim(r)) for n in novos] == [(False, True)] * 3


def test_o_que_a_leitura_do_fim_diz_sem_numero_e_verdade() -> None:
    paises = _resultado()["paises"]
    br, eua = paises["brasil"], paises["eua"]
    falta = {k: [c["falta"] / r["contas"]["base"] for c in r["contas"]["linhas"] if isinstance(c["falta"], int)]
             for k, r in paises.items()}  # fmt: skip
    assert sorted(falta["brasil"])[-2] < 0.01 < sorted(falta["brasil"])[-1]  # só uma conta falta bastante no Brasil
    assert len([x for x in falta["eua"] if x > 0.1]) > len(falta["eua"]) / 2
    zeros = [c["zero"] / br["contas"]["base"] for c in br["contas"]["linhas"] if isinstance(c["zero"], int)]
    assert len([x for x in zeros if x > 0.05]) >= 7  # "muitas vêm com zero"
    for r in (br, eua):  # "a soma passa do total": quem mudou de setor conta em cada um
        assert sum(x["companhias"] or 0 for x in r["por_setor"]) > r["total"]["companhias"]
        assert {(t["celulas_em_outros"], t["celulas_suprimidas"]) for t in r["tamanho_e_divida"].values()} == {(0, 0)}
    fora = _json("docs/eua_resultado.json")["exclusoes"]  # "o v2 avaliou quase todas elas"
    assert fora["so_o_v2_avalia"] / eua["total"]["nenhum_sinal"] > 0.99


@pytest.mark.parametrize(("lang", "ressalva"), [
    ("pt", "o material de construção, por exemplo, fica em construção no Brasil e em máquinas, metais e outras "
           "indústrias nos EUA"),
    ("en", "building materials, for instance, are under construction in Brazil and under machinery, metals and other "
           "manufacturing in the US"),
])  # fmt: skip
def test_a_pagina_diz_que_os_setores_dos_dois_paises_so_se_comparam_por_alto(lang: str, ressalva: str) -> None:
    """Uma parte da diferença em construção é só de classificação: a CVM junta o material de construção a ela, e o
    código da SEC (de 3200 a 3299: vidro, cimento e concreto) o põe na indústria."""
    setores = _resultado()["setores"]
    assert setores["da_cvm"]["construcao"] == ["Construção Civil, Mat. Constr. e Decoração"]
    assert setores["sic"]["construcao"] == [[1500, 1999]]
    assert [3200, 3999] in setores["sic"]["maquinas_metais_e_outras_industrias"]
    pagina = p.texto(_resultado(), lang)
    assert ressalva in pagina
    no_fim = {"pt": "A comparação é aproximada (seção 5).", "en": "The comparison is approximate (section 5)."}
    assert no_fim[lang] in pagina.split(p.TITULOS[lang]["diferenca"])[1]


@pytest.mark.parametrize(("lang", "pouco"), [("pt", "16 (<0,1%)"), ("en", "16 (<0.1%)")])
def test_a_parte_pequena_nao_sai_como_zero(lang: str, pouco: str) -> None:
    r = _resultado()
    r["paises"]["eua"]["contas"]["linhas"][0]["falta"] = 16
    assert _linhas_da_tabela(p.texto(r, lang), p.TITULOS[lang]["contas"])[0][4] == pouco


@pytest.mark.parametrize("lang", IDIOMAS)
def test_nenhum_nome_de_companhia_nem_a_palavra_fraude(lang: str) -> None:
    texto = (RAIZ / p.PAGINAS[lang]).read_text(encoding="utf-8").lower()
    casos = _json("docs/resultados_numeros.json")["casos"]
    nomes = {n for c in casos for k in ("empresa", "caso_id") for n in re.findall(r"[^\W\d_]{3,}", str(c[k]).lower())}
    # as palavras da língua e as dos nomes dos setores da CVM, que são da fonte
    da_cvm = " ".join(s for nomes_ in _resultado()["setores"]["da_cvm"].values() for s in nomes_).lower()
    setores = set(re.findall(r"[^\W\d_]{3,}", da_cvm))
    comuns = {"banco", "brasil", "companhia", "depois", "grupo", "indústrias"} | setores
    assert len(nomes) > 90
    assert [n for n in sorted(nomes - comuns) if re.search(rf"\b{re.escape(n)}\b", texto)] == []
    assert "fraud" not in texto


def test_fica_fora_do_readme_do_site_e_da_api() -> None:
    lugares = [RAIZ / x for x in ("README.md", "README.en.md", "chiocca/v2/api.py", "chiocca/v2/textos_readme.py")]
    for pasta in ("app", "lib", "components"):
        lugares += [x for x in (RAIZ / "web" / pasta).rglob("*") if x.suffix in (".ts", ".tsx", ".css", ".json")]
    assert len(lugares) > 20
    padrao = re.compile(r"artigo-amostra|article-sample|amostra-do-artigo")
    assert [x.name for x in lugares if padrao.search(x.read_text(encoding="utf-8"))] == []


@pytest.mark.parametrize(
    ("esqueleto", "link"),
    [("docs/artigo-esqueleto.md", "](artigo-amostra.md)"), ("docs/en/article-outline.md", "](article-sample.md)")],
)
def test_o_esqueleto_leva_as_tabelas(esqueleto: str, link: str) -> None:
    texto = (RAIZ / esqueleto).read_text(encoding="utf-8")
    dados, falta = (texto.split(f"\n## {n}. ")[1].split("\n## ")[0] for n in (2, 8))
    assert link in dados and link in falta


def test_o_programa_da_pagina_so_le_o_resultado(tmp_path: Path) -> None:
    for lang in IDIOMAS:
        (tmp_path / p.PAGINAS[lang]).parent.mkdir(parents=True, exist_ok=True)
    feitas = p.gera(tmp_path)
    assert [x.relative_to(tmp_path).as_posix() for x in feitas] == [p.PAGINAS["pt"], p.PAGINAS["en"]]
    assert all(
        x.read_text(encoding="utf-8") == (RAIZ / x.relative_to(tmp_path)).read_text(encoding="utf-8") for x in feitas
    )


@pytest.mark.parametrize(
    ("lang", "frase"),
    [
        (
            "pt",
            "No Brasil elas entram: as que usam o plano de contas dos bancos ou das seguradoras, com um sinal só; "
            "as outras do setor, como não financeiras",
        ),
        (
            "en",
            "In Brazil they are in: those that use the chart of accounts of banks or insurers, with a single "
            "signal; the others of the sector, as non-financial ones",
        ),
    ],
)
def test_a_pagina_diz_como_cada_parte_do_setor_financeiro_entra_no_brasil(lang: str, frase: str) -> None:
    pagina = {"pt": "docs/artigo-amostra.md", "en": "docs/en/article-sample.md"}[lang]
    assert frase in (RAIZ / pagina).read_text(encoding="utf-8")
