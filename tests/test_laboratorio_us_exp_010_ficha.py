"""A ficha do US-EXP-010 (plano de Roberto de 09/12/2026, item 7): a injeção sintética de manipulação conhecida
(despesa pelo passivo circulante, receita pelos recebíveis e margem), com a hipótese e a leitura escritas antes. A ficha
foi aprovada por Roberto em 14/12/2026 com três ajustes: a execução logo depois da aprovação, antes do congelamento da
confirmação; o recorte G ≤ receita em t ao lado da margem do livro; e as citações (o artigo de 1995 não foi lido, e a
frase do livro sobre o poder entre aspas, com a seção)."""

from __future__ import annotations

import json
import re

from chiocca import sinais_amostra
from chiocca.base import RAIZ
from chiocca.eua import estudo, mapa
from chiocca.laboratorio import eua, registro
from chiocca.laboratorio.eua import us_exp_005, us_exp_006_v2, us_exp_008
from chiocca.sinais import dpo, juro_implicito, mscore

FICHA = registro.PASTA / "US-EXP-010-v1.json"
FRASE_DO_LIVRO = '"power is generally well under 50% for earnings management less than 10% of assets"'
FUNCOES = {
    "estudo.sinais": estudo.sinais,
    "mscore.calcula": mscore.calcula,
    "dpo.variacao": dpo.variacao,
    "juro_implicito.juro": juro_implicito.juro,
    "us_exp_006_v2.r2a": us_exp_006_v2.r2a,
    "us_exp_006_v2.r2b": us_exp_006_v2.r2b,
    "us_exp_006_v2.r4": us_exp_006_v2.r4,
    "us_exp_006_v2.celulas": us_exp_006_v2.celulas,
    "us_exp_006_v2.decis_na_celula": us_exp_006_v2.decis_na_celula,
    "us_exp_008.c1": us_exp_008.c1,
    "us_exp_005.percentis": us_exp_005.percentis,
    "us_exp_005.decis": us_exp_005.decis,
    "sinais_amostra.decil_superior": sinais_amostra.decil_superior,
    "mapa.contas": mapa.contas,
}


def _texto(f: dict, lingua: str) -> str:
    partes = [f[c][lingua] for c in registro.TEXTOS]
    partes += [x[lingua] for c in registro.LISTAS for x in f[c]]
    partes += [x[k][lingua] for x in f["decisoes"] for k in ("tema", "decisao")]
    return "\n".join(partes)


def test_a_ficha_da_injecao_sintetica_aprovada_com_os_tres_ajustes_e_sem_o_desfecho() -> None:
    f = registro.le(FICHA)
    assert registro.problemas_da_ficha(f, FICHA.name) == []
    assert (f["id"], f["versao"], f["sequencia"]) == ("US-EXP-010", 1, 8)
    assert f["exercicios"] == {"de": 2011, "ate": 2024} and not f["usa_desfecho"] and not f["usa_aaer"]
    assert f["aprovacao"] is not None and f["aprovacao"]["data"] == "2026-12-14"
    anterior = registro.le(registro.PASTA / "US-EXP-009-v1.json")
    assert f["entradas"] == anterior["entradas"]
    assert (f["semente"], f["reamostragens"], f["ambiente"]) == (20270430, 10000, anterior["ambiente"])
    assert eua.EXPERIMENTOS["US-EXP-010"] == "us_exp_010"  # o módulo, depois da aprovação de 14/12/2026
    for lingua, frases in {
        "pt": ("sensibilidade, não eficácia", "1%, 2%, 5% e 10% do ativo total defasado",
               "Dechow, Sloan e Sweeney (1995)", "capítulo 16 de Gow e Ding (2024)",
               "Hipótese do agente (Claude), escrita antes de rodar", "Leitura escrita antes, sem decisão",
               "Uma de cada vez, com os limites limpos", "controles negativos",
               "Quem recebe cada injeção e os dados ausentes", "Unidade de análise e sementes", "31/03/2027",
               "nada é medido", "Não há expectativa numérica por célula", "não vale automaticamente para o Brasil",
               # os três ajustes da aprovação de 14/12/2026
               "Quando roda, e a regra escrita antes", "antes do congelamento da confirmação (31/03/2027)",
               "não mudam a confirmação nem as secundárias", "não importa nada da confirmação",
               "recorte com G ≤ receita em t", "marcadas como recorte",
               "citado pelo capítulo 16 de Gow e Ding (2024)", "o artigo não foi lido", "seção 16.3", FRASE_DO_LIVRO),
        "en": ("sensitivity, not effectiveness", "1%, 2%, 5% and 10% of lagged total assets",
               "Dechow, Sloan and Sweeney (1995)", "chapter 16 of Gow and Ding (2024)",
               "The agent's hypothesis (Claude), written before running",
               "Reading written beforehand, with no decision", "One at a time, with the clean thresholds",
               "negative controls", "Who receives each injection, and missing data", "Unit of analysis and seeds",
               "2027-03-31", "nothing is measured", "There is no numerical expectation per cell",
               "does not automatically carry over to Brazil",
               "When it runs, and the rule written beforehand", "before the confirmation freeze (2027-03-31)",
               "do not change the confirmation or the secondary questions", "imports nothing from the confirmation",
               "subset with G ≤ revenue at t", "marked as a subset",
               "cited by chapter 16 of Gow and Ding (2024)", "the article was not read", "section 16.3",
               FRASE_DO_LIVRO),
    }.items():  # fmt: skip
        texto = _texto(f, lingua)
        for frase in frases:
            assert frase in texto, (lingua, frase)
        assert not re.search(r"fraud", texto, re.IGNORECASE)
        # a paráfrase antiga da frase do livro e a execução depois do congelamento saíram
        for velho in ("bem abaixo de 50% para manipulação", "well below 50% for manipulation",
                      "Só roda depois do congelamento", "runs only after the confirmation freeze"):  # fmt: skip
            assert velho not in texto, (lingua, velho)
        for nome in FUNCOES:  # as funções congeladas e do laboratório, citadas pelo nome
            assert nome in texto, (lingua, nome)


def test_as_funcoes_e_as_constantes_citadas_existem_e_batem() -> None:
    assert all(callable(g) for g in FUNCOES.values())
    f = registro.le(FICHA)
    pt, en = _texto(f, "pt"), _texto(f, "en")
    assert sinais_amostra.CORTE_M == -1.78 and "−1,78" in pt and "−1.78" in en
    assert sinais_amostra.SPREAD_PP == 10.0 and "10 p.p. acima" in pt and "10 p.p. above" in en
    assert sinais_amostra.PERCENTIL == 0.9 and "percentil 90" in pt and "90th percentile" in en
    assert mapa.FORNECEDORES == ("AccountsPayableCurrent", "AccountsPayableAndAccruedLiabilitiesCurrent")
    assert mapa.FORNECEDORES_LARGO == frozenset({"AccountsPayableAndAccruedLiabilitiesCurrent"})
    assert mapa.MARCA_FORNECEDORES == "fornecedores_com_provisoes"
    for texto in (pt, en):
        assert all(t in texto for t in (*mapa.FORNECEDORES, mapa.MARCA_FORNECEDORES))
    registrado = json.loads((RAIZ / "docs" / "eua_resultado.json").read_text(encoding="utf-8"))["medidas"]
    assert (registrado["empresa_anos"], registrado["companhias"]) == (34984, 5959)
    assert "34.984 empresa-anos" in pt and "5.959 companhias" in pt
    assert "34,984 company-years" in en and "5,959 companies" in en


def test_a_fila_do_laboratorio_cita_a_ficha_e_tira_a_injecao_de_sem_ficha() -> None:
    documentos = registro.caminhos_dos_documentos(json.loads(FICHA.read_text(encoding="utf-8")))
    lab = {
        "pt": (RAIZ / "docs" / "laboratorio-eua.md", "laboratorio/experimentos/US-EXP-010-v1.md",
               "### Na fila, sem ficha nem código", "Injeção sintética"),
        "en": (RAIZ / "docs" / "en" / "us-lab.md", "lab/experiments/US-EXP-010-v1.md",
               "### In the queue, with no card or code", "Synthetic injection"),
    }  # fmt: skip
    for lingua, (caminho, link, fila, nome) in lab.items():
        texto = caminho.read_text(encoding="utf-8")
        titulo = "### US-EXP-010 · "
        secao = texto[texto.index(titulo) :]
        secao = secao[: secao.index("\n### ", 1)]
        assert f"]({link})" in secao and documentos[lingua].is_file()
        aprovada = {"pt": "aprovada por Roberto em 14/12/2026", "en": "approved by Roberto on 2026-12-14"}[lingua]
        assert aprovada in secao and FRASE_DO_LIVRO in secao
        assert "espera a aprovação" not in secao and "awaits Roberto's approval" not in secao
        assert texto.index("### US-EXP-009 · ") < texto.index(titulo) < texto.index(fila)
        sem_ficha = texto[texto.index(fila) :]
        sem_ficha = sem_ficha[: sem_ficha.index("\n#", 1)]
        assert nome not in sem_ficha
        # Depois da execução de 14/12/2026: a seção e a lista da fila dizem que rodou, com o resultado e o relatório.
        rodou = (
            "Rodou em 14/12/2026, logo depois da aprovação" if lingua == "pt" else "It ran on 2026-12-14, right after"
        )
        links = {
            "pt": ("laboratorio/resultados/US-EXP-010-v1.md", "laboratorio/relatorios/US-EXP-010-v1.md"),
            "en": ("lab/results/US-EXP-010-v1.md", "lab/reports/US-EXP-010-v1.md"),
        }[lingua]
        assert rodou in secao and all(f"]({x})" in secao and (caminho.parent / x).is_file() for x in links)
        fila_ = texto[texto.index("Os quatro primeiros" if lingua == "pt" else "The first four") :].split("\n")[0]
        assert (
            "rodou logo depois da aprovação, em 14/12/2026" in fila_
            or "ran right after the approval, on 2026-12-14" in fila_
        )


def test_a_decisao_de_roberto_de_14_12_no_laboratorio_e_no_relatorio_curto() -> None:
    """A decisão de Roberto de 14/12/2026 sobre o resultado: aceito como está; a margem mede a mecânica, não a
    sensibilidade dos sinais; o R2b tira do alerta a maior parte das que estavam nele na receita em 10%; as quatro
    escolhas de código aceitas. A margem e o R2b entram também como linhas do relatório curto, sem mudar nenhum número,
    e os números citados vêm do JSON do resultado."""
    res = json.loads((RAIZ / "docs" / "laboratorio" / "resultados" / "US-EXP-010-v1.json").read_text(encoding="utf-8"))
    mud = {(c["mecanica"], c["valor"], c["tamanho"]): c for c in res["tamanho_da_mudanca"]["celulas"]}
    g = {c["tamanho"]: c for c in res["tamanho_de_g"]["celulas"]}
    r2b = {(c["mecanica"], c["sinal"], c["tamanho"]): c for c in res["medidas"]["celulas"]}[("receita", "R2b", 0.1)]
    assert r2b["leitura"] == "na_direcao_contraria" and r2b["saem"] > 0.5
    casos = {
        "pt": (
            RAIZ / "docs" / "laboratorio-eua.md",
            RAIZ / "docs" / "laboratorio" / "relatorios" / "US-EXP-010-v1.md",
            "- **Decisões de 14/12/2026, depois do US-EXP-010:**",
            "Roberto aceitou o resultado como está em 14/12/2026, com as ressalvas da margem e do R2b",
            "e o resultado foi aceito em 14/12/2026, com as ressalvas da margem e do R2b (seção 8)",
            ("- **A margem:** ", "- **O R2b:** "),
            (
                "os números dela medem a mecânica, não a sensibilidade dos sinais",
                "não toca nessa alocação",
                "Os números da margem não podem ser citados como sensibilidade do v1, da C1 ou do R2a à manipulação de "
                "margem",
                "pela própria proporção fornecedores ÷ custo da companhia fica na fila, sem ficha, para depois do "
                "congelamento, se Roberto pedir",
                "Qualquer uso futuro do R2b tem de dizer isso",
            ),
            ("o limite do salto do DPO no P90 limpo", "a margem mediana só com os exercícios de receita maior que"),
            "### Na fila, sem ficha nem código",
            "pela proporção de fornecedores, depois do congelamento, se Roberto pedir",
        ),
        "en": (
            RAIZ / "docs" / "en" / "us-lab.md",
            RAIZ / "docs" / "en" / "lab" / "reports" / "US-EXP-010-v1.md",
            "- **Decisions of 2026-12-14, after US-EXP-010:**",
            "Roberto accepted the result as it stands on 2026-12-14, with the margin and R2b caveats",
            "and the result was accepted on 2026-12-14, with the margin and R2b caveats (section 8)",
            ("- **Margin:** ", "- **R2b:** "),
            (
                "its numbers measure the mechanics, not the signals' sensitivity",
                "does not touch this allocation",
                "The margin numbers cannot be cited as the sensitivity of v1, C1 or R2a to margin manipulation",
                "by the company's own payables ÷ cost ratio stays in the queue, with no card, for after the freeze, if "
                "Roberto asks",
                "Any future use of R2b has to say so",
            ),
            ("the DPO-jump limit at each fiscal year's clean P90", "the median margin only with the fiscal years"),
            "### In the queue, with no card or code",
            "by the payables ratio, after the freeze, if Roberto asks",
        ),
    }
    for lingua, (lab, rel, titulo, secao_6, fila, linhas_rel, pontos, escolhas, sem_ficha, margem_2) in casos.items():
        texto, relatorio = lab.read_text(encoding="utf-8"), rel.read_text(encoding="utf-8")
        numeros_ = (
            us_exp_005._f(mud[("margem", "dpo", 0.01)]["mediana"], lingua, 1),
            us_exp_005._f(g[0.01]["g_sobre_ativo_mediana"] / 0.01, lingua, 1),
            us_exp_005._pct(r2b["saem"], lingua),
        )
        assert numeros_ == (("66,9", "17,4", "77,10%") if lingua == "pt" else ("66.9", "17.4", "77.10%"))
        bloco = texto[texto.index(titulo) :]
        bloco = bloco[: bloco.index("\n- **", 1)]
        assert all(x in bloco for x in pontos + escolhas + numeros_), lingua
        assert secao_6 in texto and fila in texto
        secao = texto[texto.index("### US-EXP-010 · ") :]
        secao = secao[: secao.index("\n### ", 1)]
        assert "a decisão é de Roberto" not in secao and "the decision is Roberto's" not in secao
        fila_ = texto[texto.index(sem_ficha) :]
        assert margem_2 in fila_[: fila_.index("\n#", 1)]
        # A margem e o R2b como linhas do relatório curto, depois do relatório, com os mesmos números.
        depois = relatorio[relatorio.index("\n## ") :]
        for inicio, (a, b) in zip(linhas_rel, ((0, 4), (4, 5))):
            linhas = [x for x in depois.splitlines() if x.startswith(inicio)]
            assert len(linhas) == 1 and all(x in linhas[0] for x in pontos[a:b])
        assert all(x in depois for x in numeros_)
