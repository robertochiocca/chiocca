"""A regra da reserva da Europa (decisão de Roberto de 27/12/2026), escrita e enviada antes de qualquer download."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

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
