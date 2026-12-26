"""O texto simples das páginas em blocos: o site desenha os blocos, e a prévia estática os passa para HTML."""

from __future__ import annotations

import pytest

from chiocca.v2 import texto_em_blocos as tb

TEXTO = """# O título

*Um aviso inteiro.*

Um parágrafo com **negrito**, *itálico* e [um link](https://exemplo.org/a_b?x=1&y=2). R$ 20 bilhões.

> **Em resumo**
>
> - um
> - dois

## A parte

- **Item:** o texto.

| Conta | Valor |
| --- | ---: |
| Receita | R$ 1 bilhão |
"""


def _t(texto: str, **mais: object) -> dict[str, object]:
    return {"texto": texto, "forte": False, "enfase": False, "link": None, **mais}


def test_os_blocos_do_texto() -> None:
    b = tb.blocos(TEXTO)
    assert [x["tipo"] for x in b] == ["titulo", "paragrafo", "paragrafo", "resumo", "titulo", "lista", "tabela"]
    assert b[0] == {"tipo": "titulo", "nivel": 1, "trechos": [_t("O título")]} and b[4]["nivel"] == 2
    assert b[1]["trechos"] == [_t("Um aviso inteiro.", enfase=True)]
    assert b[2]["trechos"] == [
        _t("Um parágrafo com "), _t("negrito", forte=True), _t(", "), _t("itálico", enfase=True), _t(" e "),
        _t("um link", link="https://exemplo.org/a_b?x=1&y=2"), _t(". R$\u00a020\u00a0bilhões."),
    ]  # fmt: skip
    assert [x["tipo"] for x in b[3]["blocos"]] == ["paragrafo", "lista"]
    assert b[3]["blocos"][1]["itens"] == [[_t("um")], [_t("dois")]]
    assert b[5]["itens"] == [[_t("Item:", forte=True), _t(" o texto.")]]
    assert b[6] == {
        "tipo": "tabela",
        "colunas": [{"trechos": [_t("Conta")], "numero": False}, {"trechos": [_t("Valor")], "numero": True}],
        "linhas": [[[_t("Receita")], [_t("R$\u00a01\u00a0bilhão")]]],
    }


def test_o_que_o_texto_simples_nao_sabe_escrever() -> None:
    with pytest.raises(ValueError, match="tamanhos diferentes"):
        tb.blocos("| a | b |\n| --- | --- |\n| 1 |")
    with pytest.raises(ValueError, match="não sabe escrever"):
        tb.blocos("uma linha\noutra")
    assert tb.blocos("[x](javascript:alert(1))")[0]["trechos"] == [_t("[x](javascript:alert(1))")]


def test_o_html_dos_blocos_escapa_o_que_vem_dos_dados() -> None:
    assert tb.html(tb.blocos('Um <script> & "aspas"')) == '<p>Um &lt;script&gt; &amp; "aspas"</p>'
    p = tb.html(tb.blocos(TEXTO))
    assert p.startswith("<h1>O título</h1>\n<p><em>Um aviso inteiro.</em></p>")
    assert '<a href="https://exemplo.org/a_b?x=1&amp;y=2" rel="noopener noreferrer">um link</a>' in p
    assert (
        '<div class="resumo">\n<p><strong>Em resumo</strong></p>\n<ul>\n<li>um</li>\n<li>dois</li>\n</ul>\n</div>' in p
    )
    assert '<td role="cell" class="num" data-rotulo="Valor:">R$\u00a01\u00a0bilhão</td>' in p
    assert '<table role="table">' in p  # a de números continua tabela na tela estreita


def test_a_tabela_de_texto_vira_ficha_na_tela_estreita() -> None:
    p = tb.html(tb.blocos("| Sinal | Disparou? |\n| --- | --- |\n| Um | **Sim** |"))
    assert '<table role="table" class="fichas">' in p and 'data-rotulo="Disparou?"><strong>Sim</strong></td>' in p
