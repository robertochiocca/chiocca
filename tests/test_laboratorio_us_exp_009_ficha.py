"""A ficha do US-EXP-009 (plano de Roberto de 09/12/2026, item 5): o R2a e a C1 dentro dos decis de ROA e de
crescimento das vendas, só descrição em 2011 a 2024, com as definições da confirmação. Aprovada por Roberto em
13/12/2026, com os ajustes da leitura de artefato (as duas condições escritas antes de rodar) e da barreira (só o módulo
do experimento importa da confirmação, e só calculo.roa e calculo.crescimento_das_vendas)."""

from __future__ import annotations

import json
import re

from chiocca.base import RAIZ
from chiocca.confirmacao_eua import calculo
from chiocca.laboratorio import eua, registro
from chiocca.laboratorio.eua import poder_r2a, us_exp_005, us_exp_006_v2, us_exp_008

FICHA = registro.PASTA / "US-EXP-009-v1.json"
FUNCOES = {
    "calculo.roa": calculo.roa,
    "calculo.crescimento_das_vendas": calculo.crescimento_das_vendas,
    "calculo.dr_nos_decis": calculo.dr_nos_decis,
    "poder_r2a.logistica_c1": poder_r2a.logistica_c1,
    "poder_r2a.alerta_r2a": poder_r2a.alerta_r2a,
    "us_exp_006_v2.r2a": us_exp_006_v2.r2a,
    "us_exp_008.c1": us_exp_008.c1,
    "us_exp_005.decis": us_exp_005.decis,
    "us_exp_005.confere_registrado": us_exp_005.confere_registrado,
}


def _texto(f: dict, lingua: str) -> str:
    partes = [f[c][lingua] for c in registro.TEXTOS]
    partes += [x[lingua] for c in registro.LISTAS for x in f[c]]
    partes += [x[k][lingua] for x in f["decisoes"] for k in ("tema", "decisao")]
    return "\n".join(partes)


def test_a_ficha_do_us_exp_009_na_fila_e_so_descricao() -> None:
    f = registro.le(FICHA)
    assert registro.problemas_da_ficha(f, FICHA.name) == []
    assert (f["id"], f["versao"], f["sequencia"]) == ("US-EXP-009", 1, 7)
    assert f["exercicios"] == {"de": 2011, "ate": 2024} and f["usa_desfecho"] and not f["usa_aaer"]
    anterior = registro.le(registro.PASTA / "US-EXP-007-v1.json")
    assert f["entradas"] == {k: anterior["entradas"][k] for k in ("fsds", "tabela_eua")}
    assert (f["semente"], f["reamostragens"], f["ambiente"]) == (20270430, 10000, anterior["ambiente"])
    assert f["aprovacao"]["data"] == "2026-12-13"
    for lingua, ajustes in {
        "pt": ("leitura de artefato", "barreira", "inconclusivo por poder", "calculo.crescimento_das_vendas"),
        "en": ("artifact reading", "barrier", "inconclusive for power", "calculo.crescimento_das_vendas"),
    }.items():
        for ajuste in ajustes:
            assert ajuste in f["aprovacao"]["mensagem"][lingua], (lingua, ajuste)
    assert eua.EXPERIMENTOS["US-EXP-009"] == "us_exp_009"  # o módulo, depois da aprovação
    for lingua, frases in {
        "pt": ("sem escolha de candidata", "artefato de crescimento", "5% e 10% do topo", "taxa de base",
               "a alavancagem como comparação", "amostra comum", "Leitura escrita antes, sem decisão",
               "Kothari, Leone e Wasley (2005)", "Collins, Pungaliya e Vijh (2017)",
               "Hipótese do agente (Claude), escrita antes de rodar", "exige as duas condições",
               "no máximo a metade", "inconclusivo por poder", "essa leitura vem antes das duas condições",
               "Relatamos sempre o tamanho da amostra comum e a largura de cada intervalo",
               "tests/test_eua_fase0.py", "us_exp_005.dr_nos_decis", "poder_alerta.erro_bootstrap"),
        "en": ("no choice of candidate", "growth artifact", "top 5% and 10%", "base rate",
               "leverage as the comparison", "common sample", "Reading written beforehand, with no decision",
               "Kothari, Leone and Wasley (2005)", "Collins, Pungaliya and Vijh (2017)",
               "The agent's hypothesis (Claude), written before running", "requires both conditions",
               "at most half", "inconclusive for power", "this reading comes before the two conditions",
               "We always report the size of the common sample and the width of each interval",
               "tests/test_eua_fase0.py", "us_exp_005.dr_nos_decis", "poder_alerta.erro_bootstrap"),
    }.items():  # fmt: skip
        texto = _texto(f, lingua)
        for frase in frases:
            assert frase in texto, (lingua, frase)
        assert not re.search(r"fraud", texto, re.IGNORECASE)
        for nome in FUNCOES:  # as mesmas funções da confirmação e do laboratório, citadas pelo nome
            assert nome in texto, (lingua, nome)


def test_as_funcoes_citadas_existem_e_as_definicoes_sao_as_da_confirmacao() -> None:
    assert all(callable(g) for g in FUNCOES.values())
    assert calculo.DESEMPENHO == {"roa": calculo.roa, "crescimento_das_vendas": calculo.crescimento_das_vendas}
    c = {"lucro_liquido": 6.0, "ativo_total": 110.0, "receita_liquida": 60.0}
    c1 = {"lucro_liquido": 1.0, "ativo_total": 90.0, "receita_liquida": 50.0}
    assert calculo.roa(c, c1) == 0.06 and calculo.crescimento_das_vendas(c, c1) == 0.2


def _sem_o_us_exp_010(texto: str) -> str:
    """O texto sem a seção do US-EXP-010 e sem as frases sobre ele: a ficha da injeção sintética espera a aprovação de
    Roberto, e só ela pode dizer isso."""
    i = texto.index("### US-EXP-010 · ")
    j = texto.index("\n### ", i + 1)
    return "; ".join(p for p in (texto[:i] + texto[j + 1 :]).split("; ") if "US-EXP-010" not in p)


def test_a_fila_do_laboratorio_cita_a_ficha_em_pt_e_en() -> None:
    documentos = registro.caminhos_dos_documentos(json.loads(FICHA.read_text(encoding="utf-8")))
    lab = {
        "pt": (RAIZ / "docs" / "laboratorio-eua.md", "### US-EXP-009 · ", "laboratorio/experimentos/US-EXP-009-v1.md"),
        "en": (RAIZ / "docs" / "en" / "us-lab.md", "### US-EXP-009 · ", "lab/experiments/US-EXP-009-v1.md"),
    }
    for lingua, (caminho, titulo, link) in lab.items():
        texto = caminho.read_text(encoding="utf-8")
        secao = texto[texto.index(titulo) :]
        secao = secao[: secao.index("\n### ", 1)]
        assert f"]({link})" in secao and documentos[lingua].is_file()
        assert texto.index(titulo) < texto.index("### Na fila" if lingua == "pt" else "### In the queue")
        aprovada = "escrita e aprovada em 13/12/2026" if lingua == "pt" else "written and approved on 2026-12-13"
        outras = _sem_o_us_exp_010(texto)
        assert aprovada in secao and "espera a aprovação" not in outras and "awaits Roberto's approval" not in outras
        # Depois da execução de 14/12/2026: a seção e a lista da fila dizem que rodou, com o resultado e o relatório.
        rodou = "rodou em 14/12/2026" if lingua == "pt" else "ran on 2026-12-14"
        links = {
            "pt": ("laboratorio/resultados/US-EXP-009-v1.md", "laboratorio/relatorios/US-EXP-009-v1.md"),
            "en": ("lab/results/US-EXP-009-v1.md", "lab/reports/US-EXP-009-v1.md"),
        }[lingua]
        assert rodou in secao and all(f"]({x})" in secao and (caminho.parent / x).is_file() for x in links)
        fila = texto[texto.index("Os quatro primeiros" if lingua == "pt" else "The first four") :]
        assert rodou in fila.split("\n")[0]


def test_a_decisao_de_roberto_de_14_12_no_laboratorio_e_no_relatorio_curto() -> None:
    """A decisão de Roberto de 14/12/2026 sobre o resultado: aceito como está, as secundárias não reabrem, a ressalva
    sobre o topo dentro das células (no laboratório e numa linha do relatório curto, sem mudar nenhum número) e a C1
    dentro dos decis de ROA como compatível com Kothari, Leone e Wasley (2005), não como a explicação."""
    casos = {
        "pt": (
            RAIZ / "docs" / "laboratorio-eua.md",
            RAIZ / "docs" / "laboratorio" / "relatorios" / "US-EXP-009-v1.md",
            "- **Decisões de 14/12/2026, depois do US-EXP-009:**",
            "Roberto aceitou o resultado como está em 14/12/2026",
            "e o resultado foi aceito em 14/12/2026, com uma ressalva (seção 8)",
            "- **Decisão de Roberto de 14/12/2026:** o resultado aceito como está",
            (
                'o resultado aceito como está: as quatro leituras são "ligado", e as secundárias da confirmação (a C1 '
                "e o R2a) não reabrem",
                "não se compara de igual para igual com a ordenação livre pela alavancagem",
                "o topo dentro das células é obrigado a se espalhar por todos os decis",
                "A ficha não mediu a alavancagem dentro das mesmas células, e isso não será medido agora",
                "o resultado não mostra que o R2a acerta menos que a alavancagem",
            ),
            ("compatível com Kothari, Leone e Wasley (2005)", "É uma compatibilidade, não a explicação"),
        ),
        "en": (
            RAIZ / "docs" / "en" / "us-lab.md",
            RAIZ / "docs" / "en" / "lab" / "reports" / "US-EXP-009-v1.md",
            "- **Decisions of 2026-12-14, after US-EXP-009:**",
            "Roberto accepted the result as it stands on 2026-12-14",
            "and the result was accepted on 2026-12-14, with a caveat (section 8)",
            "- **Roberto's decision of 2026-12-14:** the result accepted as it stands",
            (
                'the result accepted as it stands: all four readings are "linked", and the confirmation\'s secondary '
                "questions (C1 and R2a) do not reopen",
                "does not compare like for like with the free ranking by leverage",
                "the top within the cells is forced to spread across all deciles",
                "The card did not measure leverage within the same cells, and this will not be measured now",
                "the result does not show that R2a hits less than leverage",
            ),
            ("compatible with Kothari, Leone and Wasley (2005)", "It is a compatibility, not the explanation"),
        ),
    }
    for lingua, (lab, rel, titulo, secao_6, fila, linha, ressalva, c1) in casos.items():
        texto, relatorio = lab.read_text(encoding="utf-8"), rel.read_text(encoding="utf-8")
        bloco = texto[texto.index(titulo) :]
        bloco = bloco[: bloco.index("\n- **", 1)]
        assert all(x in bloco for x in ressalva + c1), lingua
        assert secao_6 in texto and fila in texto
        assert "a decisão sobre o resultado é de Roberto" not in texto
        assert "the decision on the result is Roberto's" not in texto
        # A ressalva entra como uma linha só do relatório curto, depois do relatório, e não fala da C1.
        linhas = [x for x in relatorio.splitlines() if x.startswith(linha)]
        assert len(linhas) == 1 and all(x.split(": ", 1)[-1] in linhas[0] for x in ressalva[1:])
        assert "Kothari" not in linhas[0] and relatorio.index(linhas[0]) > relatorio.index("\n## ")
