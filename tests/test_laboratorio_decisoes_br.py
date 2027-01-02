"""As decisões de Roberto de 25/12/2026, na resposta ao relatório do mesmo dia, sobre o laboratório do Brasil: o desvio
do BR-EXP-002 e a frase "não apareceu ligação", o BR-EXP-004 sem marca de "reagir", o BR-EXP-005 engavetado, os
exercícios da revisão externa (BR-21) e o conserto do job manual (BR-03). Em PT e EN."""

from __future__ import annotations

import copy
import re
import subprocess
from typing import Any

import pytest

from chiocca.base import RAIZ
from chiocca.laboratorio import brasil, ficha_br, registro

DOCS = RAIZ / "docs"
RELATORIO = {
    "pt": "laboratorio/brasil/relatorios/{}-v1.md",
    "en": "en/lab/brazil/reports/{}-v1.md",
}
RESULTADO = {"pt": "laboratorio/brasil/resultados/{}-v1.md", "en": "en/lab/brazil/results/{}-v1.md"}
FILA = {"pt": "laboratorio-brasil.md", "en": "en/brazil-lab.md"}
ACHADOS = {"pt": "auditoria/registro-de-achados.md", "en": "en/audit/findings-register.md"}
ROADMAP = {"pt": "roadmap.md", "en": "en/roadmap.md"}
NEGA_A_LIGACAO = re.compile(r"\bn[ãa]o (?:se ligam?\b|(?:é |são |foi |está |saiu )?ligad[oa]s?\b)|\bnot linked\b", re.I)
# A ficha aprovada do BR-EXP-002 só muda por emenda de Roberto, e ficou com as palavras de antes de rodar.
COM_AS_PALAVRAS_DE_ANTES = (
    "docs/laboratorio/brasil/BR-EXP-002-v1.json",
    "docs/laboratorio/brasil/BR-EXP-002-v1.md",
    "docs/en/lab/brazil/BR-EXP-002-v1.md",
)


def _le(caminho: str) -> str:
    return (DOCS / caminho).read_text(encoding="utf-8")


def _bloco(lang: str, ficha: str) -> str:
    """O item da ficha na fila, com as linhas de baixo dele."""
    texto = _le(FILA[lang])
    assert texto.count(f"\n- **{ficha} · ") == 1
    return re.split(r"\n(?=- |\n|#)", texto.split(f"\n- **{ficha} · ")[1])[0]


def test_em_todo_texto_nao_apareceu_ligacao() -> None:
    """Nenhum texto diz que o alerta "não se liga" às republicações: um teste que não vê não prova que não há."""
    ls = ["git", "ls-files", "docs", "web/app", "web/lib", "web/components", "web/tests", "README.md", "README.en.md"]
    arquivos = subprocess.run(ls, cwd=RAIZ, capture_output=True, text=True, check=True).stdout.split("\n")
    lidos, achados = 0, []
    for a in arquivos:
        if not a.endswith((".md", ".json", ".ts", ".tsx")) or a in COM_AS_PALAVRAS_DE_ANTES:
            continue
        lidos += 1
        texto = (RAIZ / a).read_text(encoding="utf-8")
        achados += [f"{a}: {m.group(0)}" for m in NEGA_A_LIGACAO.finditer(texto)]
    assert lidos > 150 and achados == []
    for lang, frase, tabela in (("pt", "**Não apareceu ligação.**", "| não apareceu ligação |"),
                                ("en", "**No link appeared.**", "| no link appeared |")):  # fmt: skip
        resultado = _le(RESULTADO[lang].format("BR-EXP-002"))
        assert frase in resultado and resultado.count(tabela) == 9, lang
    assert "**A resposta: não apareceu ligação.**" in _le(RELATORIO["pt"].format("BR-EXP-002"))
    assert "**The answer: no link appeared.**" in _le(RELATORIO["en"].format("BR-EXP-002"))


def test_o_desvio_do_br_exp_002_esta_registrado() -> None:
    """O item 6c mandava não rodar com escolha em aberto; a ficha rodou com quatro, e Roberto aceitou."""
    ficha = registro.le(ficha_br.PASTA / "BR-EXP-002-v1.json")
    regra = {
        "pt": "Se faltar no desenho uma escolha que possa mudar o resultado, não rode: relate a escolha que falta.",
        "en": "If the design lacks a choice that could change the result, do not run: report the choice that is "
        "missing.",
    }
    frases = {
        "pt": ("**Desvio do item 6c, aceito por Roberto em 25/12/2026.**", "com quatro escolhas em aberto",
               "porque a leitura foi a mesma em todas", "Da próxima vez, o agente para"),
        "en": ("**Deviation from item 6c, accepted by Roberto on 2026-12-25.**", "with four open choices",
               "because the reading was the same in all of them", "Next time, the agent stops"),
    }  # fmt: skip
    for lang, partes in frases.items():
        assert (
            regra[lang] in ficha["aprovacao"]["mensagem"][lang]
        )  # a regra citada é a da aprovação, palavra por palavra
        relatorio = _le(RELATORIO[lang].format("BR-EXP-002"))
        assert all(x in relatorio for x in (*partes, regra[lang])), lang
        bloco = _bloco(lang, "BR-EXP-002")
        assert partes[1] in bloco and partes[2] in bloco and "6c" in bloco, lang
    pt, en = _le(FILA["pt"]), _le(FILA["en"])
    assert "a ficha não roda, e a escolha é relatada a Roberto antes de cruzar qualquer coisa" in pt
    assert "the card does not run, and the choice is reported to Roberto before anything is crossed" in en
    for texto in (pt, en):  # a decisão sobre o resultado já foi tomada
        assert (
            "A decisão sobre o resultado é de Roberto" not in texto
            and "decision on the result is Roberto's" not in texto
        )


def test_o_br_exp_004_fica_sem_marca_de_reagir() -> None:
    for lang, relatorio, fila in (
        ("pt", '**Decisão de Roberto de 25/12/2026:** fica sem marca de "reagir". Os números aparecem lado a lado, '
         "porque escolher a marca depois do resultado não vale.", 'fica sem marca de "reagir"'),
        ("en", '**Roberto\'s decision of 2026-12-25:** no mark of "reacting" is set. The numbers appear side by side, '
         "because choosing the mark after the result does not count.", 'no mark of "reacting" is set'),
    ):  # fmt: skip
        assert relatorio in _le(RELATORIO[lang].format("BR-EXP-004")), lang
        assert fila in _bloco(lang, "BR-EXP-004"), lang


def test_o_br_exp_005_esta_engavetado_com_o_motivo() -> None:
    f = registro.le(ficha_br.PASTA / "BR-EXP-005-v1.json")
    assert f["aprovacao"] is None and f["nao_roda"]["data"] == "2026-12-25"
    assert ficha_br.problemas_da_ficha(f, "BR-EXP-005-v1.json") == []
    assert "BR-EXP-005" not in brasil.EXPERIMENTOS and not ficha_br.resultado_de(f).exists()
    assert "a ficha não roda, por decisão de Roberto de 2026-12-25" in ficha_br.pode_rodar("BR-EXP-005", 1)
    motivo = {"pt": "ela explica os alarmes do v1, e o v3 não parte dele",
              "en": "it explains v1's alarms, and v3 does not start from it"}  # fmt: skip
    cabecalho = {
        "pt": "**Não roda (decisão de Roberto de 25/12/2026).**",
        "en": "**Does not run (Roberto's decision of 2026-12-25).**",
    }
    for lang in ("pt", "en"):
        documento = ficha_br.documento(f, lang)
        assert cabecalho[lang] in documento and motivo[lang] in documento, lang
        assert registro.ROTULOS_DO_DOCUMENTO[lang]["pendente"] not in documento, lang
        assert motivo[lang] in _bloco(lang, "BR-EXP-005"), lang


def _ficha_que_nao_roda(**k: Any) -> dict[str, Any]:
    return copy.deepcopy(registro.le(ficha_br.PASTA / "BR-EXP-005-v1.json")) | k


@pytest.mark.parametrize(
    "nao_roda",
    [
        None,
        {"data": "2026-12-25"},
        {"data": "25/12/2026", "motivo": {"pt": "a", "en": "b"}},
        {"data": "2026-12-25", "motivo": {"pt": "só em português"}},
    ],
)
def test_a_ficha_que_nao_roda_tem_a_data_e_o_motivo_em_pt_e_en(nao_roda: Any) -> None:
    assert ficha_br.problemas_da_ficha(_ficha_que_nao_roda(nao_roda=nao_roda)) == [
        "nao_roda: {data (AAAA-MM-DD), motivo em PT e EN}"
    ]


def test_uma_ficha_que_nao_roda_nao_tem_aprovacao() -> None:
    aprovada = {"data": "2026-12-25", "mensagem": {"pt": "aprovo", "en": "I approve"}}
    assert ficha_br.problemas_da_ficha(_ficha_que_nao_roda(aprovacao=aprovada)) == [
        "nao_roda: uma ficha que Roberto decidiu que não roda não tem aprovação"
    ]


def test_os_exercicios_da_revisao_externa_do_parecer_do_auditor() -> None:
    frases = {
        "pt": ("A revisão externa cobriu os exercícios de 2010 a 2022", "Exercícios novos são os de 2023 em diante"),
        "en": ("The external review covered fiscal years 2010 to 2022", "New fiscal years are those from 2023 on"),
    }
    for lang, partes in frases.items():
        achado = _le(ACHADOS[lang]).split("### BR-21 · ")[1].split("\n## ")[0]
        fila = _le(FILA[lang]).split("### Parecer do auditor" if lang == "pt" else "### The auditor's report")[1]
        assert all(x in achado and x in fila for x in partes), lang
        assert "ponto em aberto" not in achado.lower() and "open point" not in achado.lower(), lang


def test_a_segunda_ocorrencia_do_parecer_e_a_leitura_contra_o_lacre() -> None:
    """Item 1, c e d, da mensagem de Roberto de 26/12/2026: o BR-21 ganha uma segunda ocorrência, e a leitura das
    versões entregues depois de 31/12/2024, na mesma revisão externa, é um achado novo. As gravidades são de Roberto, na
    segunda mensagem da mesma noite (item 1a)."""
    segunda = {
        "pt": ("Segunda ocorrência (registrada por decisão de Roberto de 26/12/2026)",
               "e também com os casos do estudo 1", "O resultado não foi usado nem entra em nada",
               "De 2023 em diante, nada foi cruzado",
               "o parecer só pode ser testado em exercícios de 2023 em diante",
               "Gravidade MÉDIA (decisão de Roberto de 26/12/2026)"),
        "en": ("Second occurrence (registered by Roberto's decision of 2026-12-26)", "also with the study 1 cases",
               "The result was not used and does not enter anything", "From 2023 on, nothing was crossed",
               "the auditor's report can only be tested on fiscal years from 2023 on",
               "MEDIUM severity (Roberto's decision of 2026-12-26)"),
    }  # fmt: skip
    novo = {
        "pt": ("no zip da DFP de 2023, versões de 14 companhias entregues depois de 31/12/2024",
               "foi refeita sem elas e não mudou", "Nenhum sinal foi calculado, e nada entrou no repositório",
               "Gravidade BAIXA (decisão de Roberto de 26/12/2026)"),
        "en": ("in the 2023 DFP zip, versions of 14 companies filed after 2024-12-31",
               "was redone without them and did not change",
               "No signal was computed, and nothing entered the repository",
               "LOW severity (Roberto's decision of 2026-12-26)"),
    }  # fmt: skip
    for lang in ("pt", "en"):
        texto = _le(ACHADOS[lang])
        br21, br22 = (texto.split(f"### {x} · ")[1].split("\n## ")[0].split("\n### ")[0] for x in ("BR-21", "BR-22"))
        assert [f for f in segunda[lang] if f not in br21] == [], lang
        assert [f for f in novo[lang] if f not in br22] == [], lang
        resumo = texto.split("# Passada 2" if lang == "pt" else "# Pass 2")[1].split("\n## ")[0]
        assert "BR-21" in resumo and "BR-22" in resumo, lang
        assert "é proposta do agente" not in resumo and "is proposed by the agent" not in resumo, lang


def test_o_descuido_de_olhar_tabelas_sem_passar_pelos_leitores() -> None:
    """Item 1 da mensagem de Roberto de 01/01/2027: o que o agente contou no relatório, com o que apareceu na tela."""
    frases = {
        "pt": ("registrado por decisão de Roberto de 01/01/2027", "sem passar pelos leitores versionados",
               "em 01/01/2027, de 04h16 a 04h21 UTC", "9.474 linhas, as mesmas que os leitores devolvem",
               "de 2010 a 2023 no Brasil e de 2009 a 2024 nos EUA",
               "quantas empresa-anos têm cada número de versão",
               "Nenhuma coluna de alerta nem de desfecho foi mostrada nem contada",
               "Os números da página vieram todos pelos leitores",
               "Gravidade BAIXA (decisão de Roberto de 02/01/2027)", "Era a proposta do agente"),
        "en": ("registered by Roberto's decision of 2027-01-01", "without going through the versioned readers",
               "on 2027-01-01, from 04:16 to 04:21 UTC", "9,474 rows, the same ones the readers return",
               "from 2010 to 2023 in Brazil and from 2009 to 2024 in the US",
               "how many company-years have each version number",
               "No alert column or outcome column was shown or counted",
               "The page's numbers all came through the readers",
               "LOW severity (Roberto's decision of 2027-01-02)", "It was the agent's proposal"),
    }  # fmt: skip
    for lang in ("pt", "en"):
        texto = _le(ACHADOS[lang])
        achado = texto.split("### BR-23 · ")[1].split("\n## ")[0].split("\n### ")[0]
        assert [f for f in frases[lang] if f not in achado] == [], lang
        resumo = texto.split("# Passada 2" if lang == "pt" else "# Pass 2")[1].split("\n## ")[0].split("BR-23")[1]
        assert {"pt": "com a gravidade BAIXA dada por Roberto em 02/01/2027",
                "en": "with the LOW severity given by Roberto on 2027-01-02"}[lang] in resumo  # fmt: skip
        for velha in ("ainda não decidiu", "por decidir", "has not decided", "still to be decided"):
            assert velha not in achado + resumo, (lang, velha)


def test_o_conserto_do_job_manual_foi_aceito() -> None:
    frases = {"pt": "**Aceito por Roberto em 25/12/2026:** o conserto do job e a tabela baixada.",
              "en": "**Accepted by Roberto on 2026-12-25:** the fix of the job and the downloaded table."}  # fmt: skip
    for lang, frase in frases.items():
        assert frase in _le(ACHADOS[lang]).split("### BR-03 · ")[1].split("\n### ")[0], lang


def test_a_conta_do_erro_de_escala_e_a_exata() -> None:
    from chiocca.v2 import republicacoes

    assert "decisão de Roberto de 25/12/2026: fica a conta exata, sem folga" in (republicacoes.__doc__ or "")
    assert republicacoes.mil_vezes(2.0, 2000.0) and not republicacoes.mil_vezes(2.0, 2001.0)


def test_a_prioridade_no_roadmap() -> None:
    frases = {
        "pt": "o v1 não mostrou ligação com as quedas, e o v3 e os dados novos passam a ser a prioridade",
        "en": "v1 showed no link with the falls, and v3 and the new data become the priority",
    }
    for lang, frase in frases.items():
        assert frase in _le(ROADMAP[lang]), lang
