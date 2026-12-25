"""A emenda 7 do estudo 2, registrada na seção 13 do pré-registro em 25/12/2026 (decisão de Roberto de 25/12/2026): só
acrescenta; a taxa e o poder saem do JSON da contagem; a declaração sobre 2024 é a de Roberto; e o script das três
leituras descritivas é o registrado pelo SHA-256 (`tests/test_v2_estudo2_leituras.py`)."""

from __future__ import annotations

import hashlib
import json
from typing import Any

import pytest

from chiocca.base import RAIZ
from chiocca.v2 import estudo2_leituras, republicacoes
from chiocca.v2.estudo2 import secundaria

# O pré-registro do estudo 2 inteiro (PT e EN) antes da emenda 7, no commit 3b7f7d2: a emenda só acrescenta.
ANTES = {
    "pt": ("docs/pre-registro-estudo-2.md", "\n### Emenda 7 · 25/12/2026 ·",
           "9901556fc476634bef93e9b73b4dea193bd518bfe74e3acda419a2b2f719c564"),
    "en": ("docs/en/study-2-preregistration.md", "\n### Amendment 7 · 2026-12-25 ·",
           "71ab94467e4d83048cbf7336a2552d2b458885a61937441b8fbd85ebe01ed066"),
}  # fmt: skip
AVISO = {"pt": "docs/estudo-2-emenda-7-rascunho.md", "en": "docs/en/study-2-amendment-7-draft.md"}
NUMEROS = json.loads((RAIZ / "docs" / "republicacoes_numeros.json").read_text(encoding="utf-8"))
ITEM_3C = {
    "pt": "Além das duas do item (a), Roberto não olhou nenhuma republicação de 2024, e nenhuma outra consulta do "
    "Claude (claude.ai) a elas está nos registros. A revisão externa de 25/12/2026 declarou ter lido só exercícios até "
    "2023 e versões até 31/12/2024.",
    "en": "Apart from the two in item (a), Roberto did not look at any 2024 restatement, and no other consultation of "
    "them by Claude (claude.ai) is in the records. The external review of 2026-12-25 declared that it read only fiscal "
    "years up to 2023 and versions up to 2024-12-31.",
}


def _le(caminho: str) -> str:
    return (RAIZ / caminho).read_text(encoding="utf-8")


def _emenda(lang: str) -> str:
    caminho, cabecalho, _ = ANTES[lang]
    depois = _le(caminho).split(cabecalho, 1)[1]
    return cabecalho + depois.split("\n### ", 1)[0]


def _simulado(razao: float) -> dict[str, Any]:
    return next(
        x
        for x in NUMEROS["poder"]["simulacao"]["resultados"]
        if (x["taxa"], x["razao"], x["regra_boba"]) == ("todas", razao, "sem_efeito_proprio")
    )


@pytest.mark.parametrize("lang", ["pt", "en"])
def test_a_emenda_so_acrescenta_no_fim_da_secao_13(lang: str) -> None:
    caminho, cabecalho, sha = ANTES[lang]
    texto = _le(caminho)
    antes = texto.split(cabecalho, 1)[0]
    assert hashlib.sha256(antes.encode("utf-8")).hexdigest() == sha
    assert texto.count(cabecalho) == 1 and texto.index(cabecalho) > texto.index("\n## 13. ")
    emenda, aviso = _emenda(lang), _le(AVISO[lang])
    frases = {
        "pt": ("Aprovada por Roberto em 25/12/2026", "(decisão de Roberto de 25/12/2026)", "ele não rodou",
               "Nenhuma das três leituras muda a conclusão do teste nem serve para reabri-la."),
        "en": ("Approved by Roberto on 2026-12-25", "(Roberto's decision of 2026-12-25)", "it has not run",
               "None of the three readings changes the test's conclusion or serves to reopen it."),
    }[lang]  # fmt: skip
    for frase in frases:
        assert frase in emenda, frase
    assert "[Roberto" not in emenda  # nada em branco
    assert ("seção 13" if lang == "pt" else "section 13") in aviso
    assert ("rascunho, não registrado" if lang == "pt" else "draft, not registered") not in aviso


@pytest.mark.parametrize("lang", ["pt", "en"])
def test_os_numeros_saem_do_json(lang: str) -> None:
    texto = _emenda(lang)
    janela, poder = NUMEROS["contagem"]["de_2013_a_2022"], NUMEROS["poder"]
    escrito, refeito = poder["escrito_no_pre_registro"], poder["mesma_conta_com_a_taxa_refeita"]["todas"]
    v = (lambda s: s.replace(",", ";").replace(".", ",").replace(";", ".")) if lang == "pt" else (lambda s: s)
    p = {r: (escrito["por_razao"][r]["poder"], refeito["por_razao"][r]["poder"]) for r in ("1.5", "2.0")}
    simulado = _simulado(2.0)
    refeita, escrita = (v(f"{100 * x:.1f}%") for x in (janela["taxas"]["todas"], escrito["taxa"]))
    n, comparadas = janela["republicacoes"], v(format(janela["comparadas"], ","))
    depois, antes = ([v(f"{p[r][k]:.2f}") for r in ("1.5", "2.0")] for k in (1, 0))
    chances = [f"{100 * simulado[k]:.0f}%" for k in ("associacao_positiva", "as_duas_juntas")]
    esperado = {
        "pt": (f"é de {refeita} ({n} republicações em {comparadas} empresa-anos, de 2013 a 2022), e não de {escrita}.",
               f"é de {depois[0]} para uma razão de taxas de 1,5 e de {depois[1]} para 2,0, e não de {antes[0]} e "
               f"{antes[1]}.",
               f'a chance de sair "associação positiva" é de {chances[0]}, e a de sair junto "o motor separa melhor '
               f'que a regra boba" é de {chances[1]}.'),
        "en": (f"is {refeita} ({n} restatements in {comparadas} company-years, from 2013 to 2022), not {escrita}.",
               f"is {depois[0]} for a rate ratio of 1.5 and {depois[1]} for 2.0, not {antes[0]} and {antes[1]}.",
               f'the chance that "positive association" comes out is {chances[0]}, and the chance that "the engine '
               f'separates better than the naive rule" comes out with it is {chances[1]}.'),
    }[lang]  # fmt: skip
    for frase in esperado:
        assert frase in texto, frase


@pytest.mark.parametrize("lang", ["pt", "en"])
def test_a_declaracao_sobre_2024(lang: str) -> None:
    """O item 3(c) é o texto que Roberto deu. Duas companhias que reapresentaram números de 2024 estão no registro da
    busca da parte 1, congelado antes do lacre da lista: a declaração não pode dizer que ninguém olhou. O registro da
    busca não é lido aqui: nenhum código o lê (tests/test_v2_estudo2_gabarito.py)."""
    texto = _emenda(lang)
    inicio = {"pt": "   - (c) **Fora do ambiente do agente.** ", "en": "   - (c) **Outside the agent's environment.** "}
    assert inicio[lang] + ITEM_3C[lang] + "\n" in texto
    achado = {"pt": "mostra duas companhias que reapresentaram números de 2024",
              "en": "shows two companies that restated 2024 numbers"}  # fmt: skip
    assert achado[lang] in texto
    lista = json.loads(_le("docs/estudo_2_lista_lacrada.json"))["calculada_em"]
    v2 = json.loads(_le("docs/motor_v2_lista_lacrada.json"))["calculada_em"]
    parte_1 = json.loads(_le("docs/estudo_2_gabarito_parte_1_congelado.json"))["congelado_em"]
    assert parte_1 < lista < v2
    for d in (parte_1, lista, v2):
        a, m, dia = d.split("-")
        assert (f"{dia}/{m}/{a}" if lang == "pt" else d) in texto
    assert max(republicacoes.EXERCICIOS) == 2022  # o código da contagem não passa do lacre


@pytest.mark.parametrize("lang", ["pt", "en"])
def test_as_tres_leituras_e_o_script_registrado(lang: str) -> None:
    texto = _emenda(lang)
    sha = hashlib.sha256((RAIZ / estudo2_leituras.ARQUIVO).read_bytes()).hexdigest()
    registro = json.loads(estudo2_leituras.REGISTRO.read_text(encoding="utf-8"))["conjuntos"]["leituras"]
    assert registro[estudo2_leituras.ARQUIVO] == sha
    assert f"`{estudo2_leituras.ARQUIVO}` (SHA-256 `{sha}`)" in texto
    assert f"`{estudo2_leituras.REGISTRO.relative_to(RAIZ).as_posix()}`" in texto
    milhar = "10.000" if lang == "pt" else "10,000"
    assert milhar in texto and secundaria.REAMOSTRAGENS == 10_000
    nomes = {
        "pt": ("**sem erro de escala:**", "**só as quedas:**", "**dentro dos decis:**"),
        "en": ("**without the scale error:**", "**falls only:**", "**within the deciles:**"),
    }
    for nome in nomes[lang]:
        assert texto.count(nome) == 1, nome
