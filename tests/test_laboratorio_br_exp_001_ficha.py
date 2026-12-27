"""A ficha do BR-EXP-001 (pedido de Roberto de 14/12/2026, item 6): a injeção sintética de manipulação conhecida no
Brasil, no alerta do v1 e em cada parte dele, para aprovação, sem rodar. A margem leva o custo para fornecedores pela
proporção da própria companhia; a hipótese, a leitura, as conferências de 0% e os controles negativos ficam escritos
antes. A fila do Brasil é separada da dos EUA (chiocca.laboratorio.ficha_br)."""

from __future__ import annotations

import ast
import copy
import json
import re
from pathlib import Path
from typing import Any

import pytest

from chiocca import cdi, inventario_dados_brutos, sinais_amostra, variaveis
from chiocca.base import RAIZ
from chiocca.laboratorio import brasil, eua, ficha_br, registro, saida
from chiocca.sinais import dpo, juro_implicito, mscore
from chiocca.v2 import lacre
from tests.test_v2_docs import numeros

FICHA = ficha_br.PASTA / "BR-EXP-001-v1.json"
FRASE_DO_LIVRO = '"power is generally well under 50% for earnings management less than 10% of assets"'
FUNCOES = {
    "mscore.calcula": mscore.calcula,
    "dpo.variacao": dpo.variacao,
    "juro_implicito.juro": juro_implicito.juro,
    "juro_implicito.spread_pp": juro_implicito.spread_pp,
    "cdi.medio": cdi.medio,
    "variaveis.le_ordem": variaveis.le_ordem,
    "sinais_amostra.sinais_nao_financeira": sinais_amostra.sinais_nao_financeira,
    "sinais_amostra.decil_superior": sinais_amostra.decil_superior,
}
# as contas citadas pelo código, com o nome no mapa congelado (variaveis.CONTAS)
CONTAS = {
    "ativo_total": "1",
    "ativo_circulante": "1.01",
    "contas_a_receber": "1.01.03",
    "passivo_circulante": "2.01",
    "fornecedores": "2.01.02",
    "emprestimos_cp": "2.01.04",
    "patrimonio_liquido": "2.03",
    "receita_liquida": "3.01",
    "custo_vendas": "3.02",
    "resultado_bruto": "3.03",
    "despesas_vendas": "3.04.01",
    "despesas_gerais_adm": "3.04.02",
    "ebit": "3.05",
    "lucro_operacoes_continuadas": "3.09",
    "lucro_liquido": "3.11",
    "caixa_operacional_apresentado": "6.01",
}


def _ficha() -> dict[str, Any]:
    return registro.le(FICHA)


def _texto(f: dict[str, Any], lingua: str) -> str:
    partes = [f[c][lingua] for c in registro.TEXTOS]
    partes += [x[lingua] for c in registro.LISTAS for x in f[c]]
    partes += [x[k][lingua] for x in f["decisoes"] for k in ("tema", "decisao")]
    return "\n".join(partes)


def test_a_ficha_aprovada_com_os_dois_ajustes_e_sem_o_desfecho() -> None:
    f = _ficha()
    assert ficha_br.problemas_da_ficha(f, FICHA.name) == []
    assert [p.name for p, _ in ficha_br.fichas()][0] == FICHA.name  # a primeira da fila
    assert (f["id"], f["versao"], f["sequencia"]) == ("BR-EXP-001", 1, 1)
    assert f["exercicios"] == {"de": 2010, "ate": lacre.ULTIMO_EXERCICIO_LIBERADO} == {"de": 2010, "ate": 2023}
    assert f["usa_desfecho"] is False and f["usa_aaer"] is False
    a = f["aprovacao"]  # aprovada por Roberto em 14/12/2026, com dois ajustes (item 4)
    assert a["data"] == "2026-12-14" and set(a["mensagem"]) == {"pt", "en"}
    for frase in ("aprovada com dois ajustes, aplicados nesta ficha.", "(1) A fração das que entram",
                  "a taxa depois abaixo ou acima de 50% não diz nada", "(2) O lacre: um teste confere",
                  "como a reserva do laboratório dos EUA", "docs/laboratorio/brasil/resultados/",
                  "conferência da injeção de 0% contra o resultado registrado do estudo 1"):  # fmt: skip
        assert frase in a["mensagem"]["pt"], frase
    for frase in ("approved with two adjustments, applied in this card.", "(1) The share that enters",
                  "a rate after below or above 50% says nothing", "(2) The seal: a test checks",
                  "like the US laboratory's reserve", "docs/laboratorio/brasil/resultados/",
                  "check of the 0% injection against the registered result of study 1"):  # fmt: skip
        assert frase in a["mensagem"]["en"], frase
    assert (f["semente"], f["reamostragens"]) == (20261214, 10000)
    assert f["ambiente"] == registro.le(registro.PASTA / "US-EXP-010-v1.json")["ambiente"]
    assert tuple(f["entradas"]) == ficha_br.ENTRADAS
    assert f["entradas"] == {k: ficha_br.sha_registrado(k) for k in ficha_br.ENTRADAS}
    # depois da aprovação, o módulo e o comando do Brasil; nada do Brasil no comando dos EUA
    assert not any(k.startswith("BR-") for k in eua.EXPERIMENTOS)
    assert brasil.EXPERIMENTOS["BR-EXP-001"] == "br_exp_001"
    assert sorted(p.name for p in (RAIZ / "chiocca" / "laboratorio").rglob("br_exp_001*.py")) == [
        "br_exp_001.py", "br_exp_001_diagnostico.py", "br_exp_001_textos.py"]  # fmt: skip


def test_as_entradas_sao_as_do_manifesto_e_do_registro_do_cdi() -> None:
    manifesto = (RAIZ / "data" / "manifesto_brutos.csv").read_text(encoding="utf-8")
    f = _ficha()
    for ano in range(2010, 2024):
        for prefixo in ("dfp", "fca"):
            assert f"{prefixo}_cia_aberta_{ano}.zip,https://" in manifesto
            sha = f["entradas"][f"{prefixo}_{ano}"]
            assert re.search(rf"{prefixo}_cia_aberta_{ano}\.zip,[^,]+,\d+,{sha},", manifesto)
    assert re.search(rf"cad_cia_aberta\.csv,[^,]+,\d+,{f['entradas']['cad_cia_aberta']},", manifesto)
    congelado = json.loads((RAIZ / "docs" / "estudo_2_codigo_congelado.json").read_text(encoding="utf-8"))
    assert f["entradas"]["cdi_sgs4389"] == congelado["entradas_versionadas"]["data/cdi_sgs4389.csv"]
    assert not any(k.endswith(("2024", "2025", "2026")) for k in f["entradas"])


@pytest.mark.parametrize(
    "mudanca,trecho",
    [
        ({"id": "US-EXP-011"}, "começa com BR-EXP-"),
        ({"usa_aaer": True}, "usa_aaer é falso"),
        ({"exercicios": {"de": 2010, "ate": 2024}}, "lacre do produto"),
        ({"exercicios": {"de": 2009, "ate": 2023}}, "lacre do produto"),
        ({"entradas": {"fsds": "0" * 64}}, "entradas: o SHA-256 registrado de cada uma"),
        ({"entradas": {"dfp_2024": "0" * 64}}, "entradas: o SHA-256 registrado de cada uma"),
        ({"entradas": {"dfp_2010": "0" * 64}}, "o do manifesto versionado"),
        ({"rotulo": {"pt": "registrado", "en": "registered"}}, "o rótulo é"),
    ],
)
def test_a_ficha_do_brasil_com_problema(mudanca: dict[str, Any], trecho: str) -> None:
    f = copy.deepcopy(_ficha()) | mudanca
    assert any(trecho in p for p in ficha_br.problemas_da_ficha(f)), ficha_br.problemas_da_ficha(f)


TROCADAS = ("dfp_2022", "dfp_2023", "fca_2022", "fca_2023", "cad_cia_aberta")


def test_a_emenda_de_15_12_troca_as_cinco_entradas_por_copias_ja_guardadas() -> None:
    """Itens 3 e 4 da resposta de Roberto de 15/12/2026: as cópias de 07/11 não foram guardadas; valem as cópias locais
    de 23/11/2026, já no dados-brutos, mais a conferência empresa-ano a empresa-ano e a margem do DPO."""
    f = _ficha()
    e = f["emendas"][0]
    assert e["data"] == "2026-12-15"
    for frase in ("não foram guardadas, e o site da CVM serve só a versão do dia",
                  "já guardadas no branch `dados-brutos`", "os dois FCA passam a ser registrados nesta emenda",
                  "empresa-ano por empresa-ano (`resultados/sinais_empresa_ano.csv`), em cada sinal e em cada alerta",
                  "sem esse arquivo no ambiente, nada roda", "abaixo de 1e-9 dia, o alerta do DPO usa o valor limpo",
                  '"controle negativo falhou", e tudo para', "31, 41, 51… saltos calculáveis"):  # fmt: skip
        assert frase in e["mensagem"]["pt"], frase
    for frase in ("were not kept, and the CVM site serves only the version of the day",
                  "already kept in the `dados-brutos` branch", "the two FCA are registered in this amendment",
                  "company-year by company-year (`resultados/sinais_empresa_ano.csv`), in each signal and each alert",
                  "without that file in the environment, nothing runs", "below 1e-9 day, the DPO alert uses the clean",
                  '"negative control failed", and everything stops', "31, 41, 51… computable jumps"):  # fmt: skip
        assert frase in e["mensagem"]["en"], frase
    assert tuple(e["entradas"]) == TROCADAS
    assert {k: v["registro"] for k, v in e["entradas"].items()} == {
        "dfp_2022": ficha_br.CONTAGEM_BR14_BR15, "dfp_2023": ficha_br.CONTAGEM_BR14_BR15,
        "fca_2022": None, "fca_2023": None, "cad_cia_aberta": ficha_br.MANIFESTO_ESTUDO_2}  # fmt: skip
    # cada cópia já está no dados-brutos, na pasta da data do download, e não é a de 07/11 (essa está perdida); só as
    # linhas do próprio dados-brutos, porque as cópias no privado (BR-19) repetem o SHA-256
    guardado = {r["sha256"]: r for r in inventario_dados_brutos.manifesto_dados_brutos() if r["onde"] == "dados-brutos"}
    perdidos = {i["sha256"] for i in inventario_dados_brutos.le_inventario()["itens"] if i["situacao"] == "perdida"}
    for k, v in e["entradas"].items():
        r = guardado[v["sha256"]]
        assert r["caminho"] == f"brutos/2026-11-23/{ficha_br.arquivo_da_entrada(k)}" and r["onde"] == "dados-brutos"
        assert v["sha256"] != f["entradas"][k] and f["entradas"][k] in perdidos
    vigentes = ficha_br.entradas_vigentes(f)
    assert vigentes == f["entradas"] | {k: v["sha256"] for k, v in e["entradas"].items()}
    assert [k for k in ficha_br.ENTRADAS if vigentes[k] != f["entradas"][k]] == list(TROCADAS)


def test_a_emenda_2_de_15_12_compara_com_o_resultado_regerado_e_nao_troca_entradas() -> None:
    """Item 5 da resposta de Roberto de 15/12/2026 (e item 6 da resposta da tarde): a conferência empresa-ano por
    empresa-ano passa a comparar com o resultado regerado pela conferência de reprodução, com essas palavras; a
    conferência por exercício contra docs/resultados_numeros.json continua como a independente."""
    f = _ficha()
    assert len(f["emendas"]) == 3
    e = f["emendas"][1]
    assert e["data"] == "2026-12-15" and e["entradas"] == {}
    for frase in ("A conferência empresa-ano por empresa-ano passa a comparar com o resultado regerado no item 1",
                  "e não com o de 07/11/2026, que se perdeu", "continua como a independente",
                  "se não bater, nada roda, e vai a Roberto", "As entradas não mudam",
                  "3.884 de 3.884 folhas comparadas"):  # fmt: skip
        assert frase in e["mensagem"]["pt"], frase
    for frase in ("check now compares with the result regenerated in item 1",
                  "and not with the one of 2026-11-07, which was lost", "stays as the independent one",
                  "if it does not match, nothing runs, and it goes to Roberto", "The inputs do not change",
                  "3,884 of 3,884 compared leaves"):  # fmt: skip
        assert frase in e["mensagem"]["en"], frase
    # o SHA-256 é o do resultado regerado pela reprodução que bateu, guardado no repositório privado e no inventário
    rep = json.loads((RAIZ / ficha_br.REPRODUCAO).read_text(encoding="utf-8"))["emenda"]["resultado"]
    assert rep["bate"] is True and rep["comparacao"]["diferentes"] == []
    esperado = {
        "arquivo": ficha_br.ARQUIVO_DO_ESTUDO_1,
        "sha256": rep["saida"]["sha256"],
        "registro": ficha_br.REPRODUCAO,
    }
    assert e["resultado_do_estudo_1"] == esperado
    assert rep["saida"]["guardada_em"]["repositorio"] == "chiocca-dados-privados"
    item = {i["sha256"]: i for i in inventario_dados_brutos.le_inventario()["itens"]}[rep["saida"]["sha256"]]
    assert item["situacao"] == "chiocca-dados-privados" and item["tipo"] == "gerado"
    assert ficha_br.resultado_do_estudo_1(f) == {**e["resultado_do_estudo_1"], "emenda": "2026-12-15"}
    # as entradas vigentes são as da emenda 1, e são as que a reprodução usou
    vigentes = ficha_br.entradas_vigentes(f)
    assert vigentes == f["entradas"] | {k: v["sha256"] for k, v in f["emendas"][0]["entradas"].items()}
    reproducao = json.loads((RAIZ / ficha_br.REPRODUCAO).read_text(encoding="utf-8"))
    da_reproducao = {x["sha256"] for x in reproducao["entradas"]}
    assert {v for k, v in vigentes.items() if k != "cdi_sgs4389"} <= da_reproducao


REGERADO = ficha_br.sha_do_resultado_regerado() or ""


def _com_resultado(**resultado: Any) -> dict[str, Any]:
    f = copy.deepcopy(_ficha())
    f["emendas"][1]["resultado_do_estudo_1"] = resultado
    return f


@pytest.mark.parametrize(
    "f",
    [
        _com_resultado(arquivo="resultados/sinais_empresa_ano.csv", sha256="0" * 64, registro=ficha_br.REPRODUCAO),
        _com_resultado(arquivo="resultados/outro.csv", sha256=REGERADO, registro=ficha_br.REPRODUCAO),
        _com_resultado(arquivo="resultados/sinais_empresa_ano.csv", sha256=REGERADO, registro="docs/outro.json"),
        _com_resultado(arquivo="resultados/sinais_empresa_ano.csv"),
    ],
)
def test_a_emenda_com_o_resultado_do_estudo_1_errado(f: dict[str, Any]) -> None:
    assert any("emenda 2: o resultado do estudo 1" in p for p in ficha_br.problemas_da_ficha(f))


def test_o_resultado_do_estudo_1_so_de_uma_reproducao_que_bateu(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    rep = json.loads((RAIZ / ficha_br.REPRODUCAO).read_text(encoding="utf-8"))
    rep["emenda"]["resultado"]["bate"] = False
    falso = tmp_path / "reproducao.json"
    falso.write_text(json.dumps(rep), encoding="utf-8")
    monkeypatch.setattr(ficha_br, "REPRODUCAO", str(falso))
    assert ficha_br.sha_do_resultado_regerado() is None
    assert any("emenda 2: o resultado do estudo 1" in p for p in ficha_br.problemas_da_ficha(_ficha()))


def _com_emenda(**entradas: Any) -> dict[str, Any]:
    f = copy.deepcopy(_ficha())
    f["emendas"][0]["entradas"] = entradas
    return f


@pytest.mark.parametrize(
    "f,trecho",
    [
        (_com_emenda(cdi_sgs4389={"sha256": "0" * 64, "registro": None}), "da DFP, do FCA ou do cadastro"),
        (_com_emenda(dfp_2024={"sha256": "0" * 64, "registro": None}), "da DFP, do FCA ou do cadastro"),
        (_com_emenda(dfp_2022={"sha256": "0" * 64, "registro": "data/outro.csv"}), "com o SHA-256 e o registro"),
        (_com_emenda(dfp_2022={"sha256": "0" * 64, "registro": ficha_br.CONTAGEM_BR14_BR15}), "não está em"),
        (_com_emenda(cad_cia_aberta={"sha256": "0" * 64, "registro": ficha_br.MANIFESTO_ESTUDO_2}), "não está em"),
        (copy.deepcopy(_ficha()) | {"emendas": {}}, "emendas: uma lista"),
        (copy.deepcopy(_ficha()) | {"aprovacao": None}, "emendas só depois da aprovação"),
    ],
)
def test_a_emenda_com_problema(f: dict[str, Any], trecho: str) -> None:
    assert any(trecho in p for p in ficha_br.problemas_da_ficha(f)), ficha_br.problemas_da_ficha(f)


def test_a_emenda_sem_mensagem_em_ingles() -> None:
    f = copy.deepcopy(_ficha())
    del f["emendas"][0]["mensagem"]["en"]
    assert "emenda 1: data (AAAA-MM-DD), mensagem em PT e EN e entradas" in ficha_br.problemas_das_emendas(f)


def test_a_emenda_so_de_texto_nao_troca_entrada_nem_resultado() -> None:
    f = copy.deepcopy(_ficha())
    texto = {"data": "2026-12-26", "mensagem": {"pt": "Corrige.", "en": "Fixes."}, "entradas": {}, "so_texto": True}
    f["emendas"].append(texto)
    assert ficha_br.problemas_das_emendas(f) == []
    assert ficha_br.entradas_vigentes(f) == ficha_br.entradas_vigentes(_ficha())
    assert "> **Emenda 4, de texto, de 26/12/2026, decidida por Roberto depois do resultado.** Corrige." in (
        ficha_br.documento(f, "pt")
    )
    for troca in ({"so_texto": False}, {"entradas": f["emendas"][0]["entradas"]},
                  {"resultado_do_estudo_1": f["emendas"][1]["resultado_do_estudo_1"]}):  # fmt: skip
        f["emendas"][3] = texto | troca
        assert ficha_br.problemas_das_emendas(f) == [
            "emenda 4: a emenda só de texto (verdadeiro) não troca entrada nem resultado"
        ], troca


def test_os_documentos_gerados_em_pt_e_en_com_os_mesmos_numeros() -> None:
    f = _ficha()
    caminhos = ficha_br.caminhos_dos_documentos(f)
    assert caminhos == {
        "pt": RAIZ / "docs" / "laboratorio" / "brasil" / "BR-EXP-001-v1.md",
        "en": RAIZ / "docs" / "en" / "lab" / "brazil" / "BR-EXP-001-v1.md",
    }
    textos = {lingua: caminho.read_text(encoding="utf-8") for lingua, caminho in caminhos.items()}
    for lingua, texto in textos.items():
        assert texto == ficha_br.documento(f, lingua), lingua
        assert any(caminhos[lingua].is_relative_to(p) for p in saida.PUBLICADOS)
        assert "chiocca.laboratorio.ficha_br --documentos" in texto
        assert "chiocca.laboratorio.registro --documentos" not in texto and "laboratorio-eua.md" not in texto
    assert "Aprovada por Roberto em 14/12/2026: aprovada com dois ajustes" in textos["pt"]
    assert "Approved by Roberto on 2026-12-14: approved with two adjustments" in textos["en"]
    assert "> **Emenda de 15/12/2026, decidida por Roberto antes de rodar.** As cópias de 07/11/2026" in textos["pt"]
    assert "> **Amendment of 2026-12-15, decided by Roberto before running.** The 2026-11-07 copies" in textos["en"]
    assert "### Entradas da emenda de 15/12/2026" in textos["pt"] and "| `fca_2022` |" in textos["pt"]
    assert "### Inputs of the amendment of 2026-12-15" in textos["en"] and "in this amendment |" in textos["en"]
    assert "> **Emenda 2, de 15/12/2026, decidida por Roberto antes de rodar.** Item 5 da resposta" in textos["pt"]
    assert "> **Amendment 2, of 2026-12-15, decided by Roberto before running.** Item 5 of Roberto's" in textos["en"]
    assert "### O resultado do estudo 1 da emenda 2, de 15/12/2026" in textos["pt"]
    assert "### The study 1 result of amendment 2, of 2026-12-15" in textos["en"]
    assert "Entradas da emenda 2" not in textos["pt"] and "Inputs of amendment 2" not in textos["en"]
    assert numeros(textos["pt"], "pt") == numeros(textos["en"], "en")
    # a fila dos EUA não vê a ficha do Brasil
    assert "BR-EXP-001" not in {x["id"] for _, x in registro.fichas()}


def test_o_desenho_escrito_antes_em_pt_e_en() -> None:
    f = _ficha()
    for lingua, frases in {
        "pt": ("sensibilidade, não eficácia", "1%, 2%, 5% e 10% do ativo total do exercício anterior",
               "Hipótese do agente (Claude), escrita antes de rodar", "Não há expectativa numérica por célula",
               "pela proporção da própria companhia", "p × (G − X)", "(1 − p) × (G − X)", "0 ≤ p ≤ 1",
               "o prazo de fornecedores em t não muda", "controles negativos exatos", "`1e-9`",
               "A injeção de 0%, como conferência", "nada é medido", "controle negativo falhou",
               "Leitura escrita antes, sem decisão", "Uma de cada vez, com os limites limpos",
               "recorte com G ≤ receita em t", "marcadas como recorte", "Dechow, Sloan e Sweeney, 1995",
               "citado pelo capítulo 16 de Gow e Ding", "o artigo não foi lido", "seção 16.3", FRASE_DO_LIVRO,
               "não abre as listas lacradas do estudo 2", "não lê nenhum exercício de 2024 em diante",
               "não importa nada do estudo 2 (chiocca.v2.estudo2) nem do motor v2",
               "`python -m chiocca.montar_base_ate_2023`", "Um alerta não é acusação.",
               "a fração das que não estavam em alerta antes e entram tem o erro pelo mesmo bootstrap",
               "o intervalo fração ± 1,96 × erro (ajuste 1 da aprovação de 14/12/2026)",
               "e não com a taxa depois: com 49,9% já em alerta antes, a taxa depois abaixo ou acima de 50% não diz",
               "A leitura da diferença fica como está; a fração vem ao lado dela, com o intervalo, sem leitura",
               "O módulo só lê a base pelo leitor com o lacre do produto (chiocca.laboratorio.reserva_br",
               "como a reserva do laboratório dos EUA, e um teste confere (ajuste 2 da aprovação de 14/12/2026)"),
        "en": ("sensitivity, not effectiveness", "1%, 2%, 5% and 10% of the previous fiscal year's total assets",
               "The agent's hypothesis (Claude), written before running", "There is no numerical expectation per cell",
               "in the company's own proportion", "p × (G − X)", "(1 − p) × (G − X)", "0 ≤ p ≤ 1",
               "the payables period at t does not change", "exact negative controls", "`1e-9`",
               "The 0% injection, as a check", "nothing is measured", "negative control failed",
               "Reading written beforehand, with no decision", "One at a time, with the clean thresholds",
               "subset with G ≤ revenue at t", "marked as a subset", "Dechow, Sloan and Sweeney, 1995",
               "cited by chapter 16 of Gow and Ding", "the article was not read", "section 16.3", FRASE_DO_LIVRO,
               "does not open the sealed lists of study 2", "reads no fiscal year from 2024 on",
               "imports nothing from study 2 (chiocca.v2.estudo2) or from engine v2",
               "`python -m chiocca.montar_base_ate_2023`", "An alert is not an accusation.",
               "the share of those not in alert before that enter has its error from the same bootstrap",
               "the interval share ± 1.96 × error (adjustment 1 of the approval of 2026-12-14)",
               "and not with the rate after: with 49.9% already in alert before, a rate after below or above 50% says",
               "The reading of the difference stays as it is; the share comes beside it, with its interval, without a",
               "The module reads the base only through the reader with the product seal (chiocca.laboratorio.",
               "like the US laboratory's reserve, and a test checks it (adjustment 2 of the approval of 2026-12-14)"),
    }.items():  # fmt: skip
        texto = _texto(f, lingua)
        for frase in frases:
            assert frase in texto, (lingua, frase)
        assert not re.search(r"fraud|United States|Estados Unidos|recomenda", texto, re.IGNORECASE), lingua
        for nome in FUNCOES:  # as funções congeladas do v1, citadas pelo nome
            assert nome in texto, (lingua, nome)
        for codigo in CONTAS.values():
            assert re.search(rf"\({re.escape(codigo)}[,)]|\b{re.escape(codigo)}\b", texto), (lingua, codigo)


def test_as_funcoes_as_contas_e_os_numeros_citados_existem_e_batem() -> None:
    assert all(callable(g) for g in FUNCOES.values())
    assert {n: variaveis.CONTAS[n][1] for n in CONTAS} == CONTAS
    f = _ficha()
    pt, en = _texto(f, "pt"), _texto(f, "en")
    assert sinais_amostra.CORTE_M == -1.78 and "−1,78" in pt and "−1.78" in en
    assert sinais_amostra.SPREAD_PP == 10.0 and "10 p.p." in pt and "10 p.p." in en
    assert sinais_amostra.PERCENTIL == 0.9 and "percentil 90" in pt and "90th percentile" in en
    assert sinais_amostra.ANOS == range(2010, 2024)
    assert mscore.COEFICIENTES["LVGI"] == -0.327 and "−0,327" in pt and "−0.327" in en
    assert set(mscore.COEFICIENTES) == {"DSRI", "GMI", "AQI", "SGI", "DEPI", "SGAI", "TATA", "LVGI"}
    assert dpo.DIAS == 365 and "365 dias" in pt and "365 days" in en
    # a taxa antes, do resultado registrado do estudo 1
    nf = json.loads((RAIZ / "docs" / "resultados_numeros.json").read_text(encoding="utf-8"))["taxa"]["nf"]
    assert sorted(nf) == [str(a) for a in range(2010, 2024)]
    em_alerta, avaliadas = sum(x["em_alerta"] for x in nf.values()), sum(x["avaliadas"] for x in nf.values())
    assert (em_alerta, avaliadas) == (3345, 6704)
    pct = f"{100 * em_alerta / avaliadas:.1f}"
    assert "3.345 de 6.704" in pt and f"{pct.replace('.', ',')}%" in pt
    assert "3,345 of 6,704" in en and f"{pct}%" in en


def test_o_modulo_das_fichas_do_brasil_so_le_e_nao_importa_o_estudo_2() -> None:
    arvore = ast.parse((RAIZ / "chiocca" / "laboratorio" / "ficha_br.py").read_text(encoding="utf-8"))
    importados = {n.module for n in ast.walk(arvore) if isinstance(n, ast.ImportFrom)}
    importados |= {a.name for n in ast.walk(arvore) if isinstance(n, ast.Import) for a in n.names}
    assert not [m for m in importados if m and ("estudo2" in m or "motor_v2" in m or "eua" in m.split("."))]


def test_a_emenda_3_tira_da_margem_as_com_m_de_1_ou_mais_e_diz_o_que_aconteceu() -> None:
    """Item 2 da resposta de Roberto de 15/12/2026 (a opção 2): uma emenda 3 antes de rodar de novo, com o número das
    empresa-anos com m acima de 1 e as contagens do diagnóstico, tiradas da saída gravada dele, e sem trocar entradas.
    """
    from chiocca.laboratorio.brasil import br_exp_001_diagnostico as diag

    f = _ficha()
    e = f["emendas"][2]
    assert e["data"] == "2026-12-15" and e["entradas"] == {} and "resultado_do_estudo_1" not in e
    assert ficha_br.problemas_das_emendas(f) == []
    texto = diag.SAIDA.read_text(encoding="utf-8")
    saida = json.loads(texto[: texto.rindex("}") + 1])
    pt, en = e["mensagem"]["pt"], e["mensagem"]["en"]
    assert (
        f"São {saida['com_m_acima_de_1']} das {saida['elegiveis_da_margem']:,}".replace(",", ".") + " elegíveis" in pt
    )
    assert f"They are {saida['com_m_acima_de_1']} of the {saida['elegiveis_da_margem']:,} margin-eligible" in en
    tamanhos = ("1%", "2%", "5%", "10%")
    troca = [str(saida[p]["com_o_custo_trocando_de_sinal_no_total"]) for p in tamanhos]
    muda = [str(saida[p]["valores_que_mudam"]) for p in tamanhos]
    assert all(saida[p]["valores_que_mudam"] == saida[p]["dos_que_mudam_com_m_acima_de_1"]
               == saida[p]["dos_que_mudam_com_o_custo_trocando_de_sinal"] for p in tamanhos)  # fmt: skip
    assert max(saida[p]["maior_mudanca_entre_os_que_nao_trocam_de_sinal"] for p in tamanhos) < 1e-12
    assert f"trocava de sinal em {', '.join(troca[:3])} e {troca[3]} elegíveis a 1%, 2%, 5% e 10%" in pt
    assert f"mudou em {', '.join(muda[:3])} e {muda[3]} delas" in pt
    assert f"changed sign in {', '.join(troca[:3])} and {troca[3]} eligible company-years at 1%, 2%, 5% and 10%" in en
    assert f"changed in {', '.join(muda[:3])} and {muda[3]} of them" in en
    for frase in ("ficam de fora as empresa-anos com m ≥ 1",
                  "uma receita fictícia com o custo dela só faz sentido com o custo positivo",
                  "o código da elegibilidade da margem não aplicava a regra que a ficha já tinha",
                  "O controle negativo do DPO pegou isso, e nada foi medido",
                  "aplicar cada regra de elegibilidade escrita na ficha, nas três mecânicas",
                  "com um teste para cada regra",
                  '"margem mediana de 1 ou mais"', '"saldo reduzido ficaria negativo"',
                  "a execução conta as com m ≥ 1, e o relatório diz se o número sair outro"):  # fmt: skip
        assert frase in pt, frase
    for frase in ("the company-years with m ≥ 1 are left out",
                  "a fictitious revenue with its cost only makes sense with a positive cost",
                  "the margin eligibility code did not apply the rule the card already had",
                  "The DPO negative control caught this, and nothing was measured",
                  "applies each eligibility rule written in the card, in the three mechanics",
                  "with a test for each rule",
                  '"median margin of 1 or more"', '"reduced balance would become negative"',
                  "the run counts those with m ≥ 1",
                  "the report says if the number comes out different"):  # fmt: skip
        assert frase in en, frase
