"""O rascunho da emenda 7 do estudo 2 (decisão de Roberto de 25/12/2026, item 8b): a taxa e o poder corrigidos saem do
JSON da contagem, a declaração sobre 2024 conta o que já se sabe, e nada foi registrado."""

from __future__ import annotations

import json
from typing import Any

import pytest

from chiocca.base import RAIZ
from chiocca.v2 import republicacoes

DOCS = {
    "pt": ("docs/estudo-2-emenda-7-rascunho.md", "docs/pre-registro-estudo-2.md"),
    "en": ("docs/en/study-2-amendment-7-draft.md", "docs/en/study-2-preregistration.md"),
}
NUMEROS = json.loads((RAIZ / "docs" / "republicacoes_numeros.json").read_text(encoding="utf-8"))


def _le(caminho: str) -> str:
    return (RAIZ / caminho).read_text(encoding="utf-8")


def _simulado(razao: float) -> dict[str, Any]:
    return next(
        x
        for x in NUMEROS["poder"]["simulacao"]["resultados"]
        if (x["taxa"], x["razao"], x["regra_boba"]) == ("todas", razao, "sem_efeito_proprio")
    )


@pytest.mark.parametrize("lang", ["pt", "en"])
def test_e_rascunho_e_o_pre_registro_nao_mudou(lang: str) -> None:
    rascunho, pre = (_le(c) for c in DOCS[lang])
    assert ("### Emenda 7" if lang == "pt" else "### Amendment 7") not in pre
    for frase in {
        "pt": ("**Situação: rascunho, não registrado.**", "só vale se Roberto a aprovar",
               "O teste principal (seção 7.2) e a regra de saída da [política de sinais](politica-de-sinais.md) não "
               "mudam", "[Roberto preenche."),
        "en": ("**Status: draft, not registered.**", "only takes effect if Roberto approves it",
               "The main test (section 7.2) and the exit rule of the [signal policy](signal-policy.md) do not change",
               "[Roberto fills this in."),
    }[lang]:  # fmt: skip
        assert frase in rascunho, frase


@pytest.mark.parametrize("lang", ["pt", "en"])
def test_os_numeros_saem_do_json(lang: str) -> None:
    texto = _le(DOCS[lang][0])
    janela, poder = NUMEROS["contagem"]["de_2013_a_2022"], NUMEROS["poder"]
    escrito, refeito = poder["escrito_no_pre_registro"], poder["mesma_conta_com_a_taxa_refeita"]["todas"]
    v = (lambda s: s.replace(",", ";").replace(".", ",").replace(";", ".")) if lang == "pt" else (lambda s: s)
    e = "em" if lang == "pt" else "in"
    taxas = [v(f"{100 * janela['taxas'][k]:.1f}%") for k in ("todas", "sem_erro_de_escala", "queda")]
    p = {r: (escrito["por_razao"][r]["poder"], refeito["por_razao"][r]["poder"]) for r in ("1.5", "2.0")}
    s2, s15 = _simulado(2.0), _simulado(1.5)
    pc = lambda x: f"{100 * x:.0f}%"  # noqa: E731
    esperado = [
        f"| {janela['republicacoes']} {e} {v(format(janela['comparadas'], ','))} |",
        f"| {v(f'{100 * escrito["taxa"]:.1f}%')} | {taxas[0]} |",
        f"| — | {taxas[1]} |",
        f"| — | {taxas[2]} |",
        *(f"| {pc(a)} | {pc(b)} |" for a, b in p.values()),
        *(v(f"{b:.2f}") for a, b in p.values()),
        *(v(f"{a:.2f}") for a, b in p.values()),
        *(pc(x[k]) for x in (s2, s15) for k in ("associacao_positiva", "as_duas_juntas")),
    ]
    for frase in esperado:
        assert frase in texto, frase
    exata = NUMEROS["contagem"]["de_2010_a_2022"]["grupos"]["erro_de_escala"]
    folga = NUMEROS["contagem"]["outras_leituras_do_erro_de_escala"]["patrimonio_e_lucro_com_folga_de_0,5%"]
    assert (f"de {exata} para {folga['erro_de_escala']}" if lang == "pt" else
            f"from {exata} to {folga['erro_de_escala']}") in texto  # fmt: skip


def test_a_declaracao_conta_o_que_ja_se_sabe() -> None:
    """Duas companhias que reapresentaram números de 2024 estão no registro da busca da parte 1, congelado antes do
    lacre da lista, e a declaração não pode dizer que ninguém olhou. O registro da busca não é lido aqui: nenhum código
    o lê (tests/test_v2_estudo2_gabarito.py)."""
    lista = json.loads(_le("docs/estudo_2_lista_lacrada.json"))["calculada_em"]
    v2 = json.loads(_le("docs/motor_v2_lista_lacrada.json"))["calculada_em"]
    parte_1 = json.loads(_le("docs/estudo_2_gabarito_parte_1_congelado.json"))["congelado_em"]
    assert parte_1 < lista < v2
    pt, en = (_le(DOCS[x][0]) for x in ("pt", "en"))
    assert "mostra duas companhias que reapresentaram números de 2024" in pt
    assert "shows two companies that restated 2024 numbers" in en
    for d in (parte_1, lista, v2):
        a, m, dia = d.split("-")
        assert f"{dia}/{m}/{a}" in pt and d in en
    assert max(republicacoes.EXERCICIOS) == 2022  # o código da contagem não passa do lacre
