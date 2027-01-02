"""A regra da reserva da Europa (decisão de Roberto de 27/12/2026), escrita e enviada antes de qualquer download."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from chiocca.laboratorio.brasil import indice_de_pesos as ip
from chiocca.laboratorio.europa import chances

RAIZ = Path(__file__).resolve().parents[1]
PAGINAS = {"pt": "docs/europa-reserva.md", "en": "docs/en/europe-reserve.md"}


def _texto(caminho: str) -> str:
    return " ".join((RAIZ / caminho).read_text(encoding="utf-8").split())


def _regra(comeco: str) -> str:
    """O item do CLAUDE.md que começa assim, numa linha só."""
    itens = re.split(r"\n(?=- |## )", (RAIZ / "CLAUDE.md").read_text(encoding="utf-8"))
    [item] = [" ".join(i.split()) for i in itens if i.startswith(comeco)]
    return item


def test_o_agente_nao_abre_nem_edita_pr() -> None:
    item = _regra("- O agente não abre nem edita PR")
    assert "(decisão de Roberto de 27/12/2026)" in item
    assert "Ele traz o título e o texto, em PT e EN, no relatório, e Roberto abre." in item


def test_a_reserva_da_europa_esta_nas_regras_permanentes() -> None:
    item = _regra("- Reserva da Europa")
    assert "decisão de Roberto de 27/12/2026" in item and "`docs/europa-reserva.md`" in item
    assert "sem nenhuma conta de sinal, índice ou correção até uma ficha aprovada por Roberto" in item
    assert "fora do README, do site e da API" in item


@pytest.mark.parametrize(
    ("lang", "frases"),
    [
        (
            "pt",
            [
                "sem nenhuma conta de sinal, índice ou correção até uma ficha aprovada por Roberto",
                "antes de qualquer download",
                "isso seria ver as correções",
                "nenhum valor de conta",
                "a semente 20261227",
                "nunca um e-mail",
                "https://github.com/robertochiocca/chiocca",
            ],
        ),
        (
            "en",
            [
                "with no calculation of any signal, index or correction until a card approved by Roberto",
                "before any download",
                "that would be seeing the corrections",
                "no account value",
                "the seed 20261227",
                "never an email",
                "https://github.com/robertochiocca/chiocca",
            ],
        ),
    ],
)
def test_a_pagina_da_reserva_diz_o_que_pode_e_o_que_nao_pode(lang: str, frases: list[str]) -> None:
    texto = _texto(PAGINAS[lang])
    assert not [f for f in frases if f not in texto]


def _nomes(lang: str) -> list[list[str]]:
    """Os nomes da taxonomia IFRS de cada linha da tabela das contas."""
    linhas = (RAIZ / PAGINAS[lang]).read_text(encoding="utf-8").splitlines()
    return [re.findall(r"`([A-Z][A-Za-z]+)`", v) for v in linhas if v.startswith("| ") and "`" in v]


def test_as_contas_foram_escritas_antes_e_sao_as_mesmas_em_pt_e_en() -> None:
    contas = _nomes("pt")
    assert contas == _nomes("en") and len(contas) == 15
    assert all(contas) and len({n for c in contas for n in c}) == sum(map(len, contas))  # nenhum nome em duas contas
    assert contas[0] == ["Assets"]


def test_a_europa_fica_fora_do_readme_do_site_e_da_api() -> None:
    lugares = [RAIZ / x for x in ("README.md", "README.en.md", "chiocca/v2/api.py", "chiocca/v2/textos_readme.py")]
    for pasta in ("app", "lib", "components"):
        lugares += [p for p in (RAIZ / "web" / pasta).rglob("*") if p.suffix in (".ts", ".tsx", ".css", ".json")]
    padrao = re.compile(r"\besef\b|\besap\b|xbrl\.org|europa-|europe-", re.IGNORECASE)
    assert len(lugares) > 20
    assert [p.name for p in lugares if padrao.search(p.read_text(encoding="utf-8"))] == []


@pytest.mark.parametrize(
    ("arquivo", "comeco", "frases"),
    [
        (
            "docs/roadmap.md",
            "- **A Europa",
            ("](europa-reserva.md)", "O plano B é o ESAP, o portal oficial da União Europeia, operado pela ESMA",
             "deve abrir ao público até julho de 2027", "Nada é baixado dele",
             "ainda não se sabe se ele terá os exercícios antigos"),
        ),
        (
            "docs/en/roadmap.md",
            "- **Europe",
            ("](europe-reserve.md)", "Plan B is ESAP, the official portal of the European Union, operated by ESMA",
             "should open to the public by July 2027", "Nothing is downloaded from it",
             "it is not yet known whether it will have the old fiscal years"),
        ),
    ],
)  # fmt: skip
def test_o_plano_b_da_europa_esta_no_roadmap(arquivo: str, comeco: str, frases: tuple[str, ...]) -> None:
    """Pedido de Roberto de 28/12/2026, à noite: só a anotação, sem baixar nada do portal."""
    [linha] = [v for v in (RAIZ / arquivo).read_text(encoding="utf-8").splitlines() if v.startswith(comeco)]
    assert not [f for f in frases if f not in linha]


@pytest.mark.parametrize(
    ("arquivo", "europa", "da_europa", "regua", "da_regua"),
    [
        (
            "docs/roadmap.md",
            "- **A Europa",
            ("o agente tenta uma vez no começo de cada sessão (decisão de Roberto de 28/12/2026)",
             "não abriu fora da rede do agente, e a regra continua (decisão de Roberto de 02/01/2027)",
             "medir, uma vez só, a versão 1 congelada", "](../chiocca/laboratorio/europa/chances.py)",
             "sem ler nenhuma correção", "A ficha só vem depois de Roberto ver se os dados servem"),
            "- **Quando os dados da Europa servem:**",
            ("80% da amostra com nota", "quatro dos seis ingredientes com as contas em metade dos que têm nota",
             "80% de chance de aparecer a ligação, com 4% de correções e o índice acertando 2 vezes o sorteio",
             "antes de qualquer dado, e Roberto a aceitou em 28/12/2026"),
        ),
        (
            "docs/en/roadmap.md",
            "- **Europe",
            ("the agent tries once at the start of each session (Roberto's decision of 2026-12-28)",
             "did not open outside the agent's network either, and the rule stands (Roberto's decision of 2027-01-02)",
             "measure, only once, the frozen version 1", "](../../chiocca/laboratorio/europa/chances.py)",
             "without reading any correction",
             "The card only comes after Roberto sees whether the data are good enough"),
            "- **When the data from Europe are good enough:**",
            ("80% of the sample with a score",
             "four of the six ingredients with the accounts in half of those with a score",
             "an 80% chance of a link appearing, with 4% corrections and the index hitting 2 times the draw",
             "before any data, and Roberto accepted it on 2026-12-28"),
        ),
    ],
)  # fmt: skip
def test_o_que_fazer_quando_o_site_da_europa_abrir_esta_no_roadmap(
    arquivo: str, europa: str, da_europa: tuple[str, ...], regua: str, da_regua: tuple[str, ...]
) -> None:
    """A rotina e a régua, para uma sessão nova não depender da conversa. A simulação faz a conta que a régua pede."""
    linhas = (RAIZ / arquivo).read_text(encoding="utf-8").splitlines()
    for comeco, frases in ((europa, da_europa), (regua, da_regua)):
        [linha] = [v for v in linhas if v.startswith(comeco)]
        assert not [f for f in frases if f not in linha]
    assert 0.04 in chances.TAXAS and 2.0 in chances.DO_INDICE and len(ip.INGREDIENTES) == 6
