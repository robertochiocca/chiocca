"""A política de sinais do produto (decisão de Roberto de 14/12/2026): uma página em PT e EN. As datas e os critérios
citados batem com o pré-registro do estudo 2 (registrado; aqui só lido), e as datas das listas lacradas, com os
registros delas. A página não fala da frente dos EUA, não usa a palavra proibida e tem link no README (25/12/2026)."""

from __future__ import annotations

import json
import re
from datetime import date

from chiocca.base import RAIZ

PAGINA = {"pt": RAIZ / "docs" / "politica-de-sinais.md", "en": RAIZ / "docs" / "en" / "signal-policy.md"}
PAGINA_NO_SITE = "https://robertochiocca.github.io/chiocca/estado-do-chiocca/"  # publicada em 25/12/2026
PRE_REGISTRO = {
    "pt": RAIZ / "docs" / "pre-registro-estudo-2.md",
    "en": RAIZ / "docs" / "en" / "study-2-preregistration.md",
}


def _igual(texto: str, secao: str) -> tuple[str, str, str]:
    """Uma citação com o mesmo texto na página e no pré-registro."""
    return texto, texto, secao


# O que a página cita do pré-registro: (o texto na página, o texto no pré-registro, a seção do pré-registro).
CITACOES = {
    "pt": [
        ("a partir de 31/05/2027", "| Avaliação secundária, única | numa sessão a partir de 31/05/2027", "## 6. "),
        ("depois de 01/01/2030", "| Gabarito da parte 2 congelado | a partir de 01/01/2030 |", "## 6. "),
        _igual("com os casos públicos até 31/12/2029", "## 6. "),
        ("seção 7.2", "### 7.2 Secundário (o teste)", "### 7.2 "),
        ("seção 7.1", "### 7.1 Primário (descritivo)", "### 7.1 "),
        ("é descritiva", "### 7.1 Primário (descritivo)", "### 7.1 "),
        _igual('"o motor separa melhor que a regra boba"', "### 7.2 "),
        _igual('"associação positiva"', "### 7.2 "),
        _igual('"sem evidência de associação"', "### 7.2 "),
        _igual("limite inferior do intervalo unilateral de 95%", "### 7.2 "),
        _igual("bootstrap pareado", "### 7.2 "),
        _igual("o decil mais endividado", "### 7.2 "),
        _igual("M > −1,78", "## 3. "),
        _igual("juro implícito acima do CDI médio do ano mais 10 p.p.", "## 3. "),
        _igual("peso de ganhos não recorrentes no decil superior", "## 3. "),
        ("a secundária avalia só as não financeiras (seção 2", "**Desfecho secundário:** só as não", "## 2. "),
        ("Braço do estudo 2 (emenda 5)", "### Emenda 5 · 22/11/2026 · braço do motor v2 na avaliação", "## 13. "),
        ("Duas delas foram vistas em documentos públicos durante a busca de casos, antes do lacre",
         "mostra duas companhias que reapresentaram números de 2024", "## 13. "),
        ("e nenhuma foi calculada", "**No ambiente do agente, nenhuma foi calculada.**", "## 13. "),
    ],
    "en": [
        ("from 2027-05-31", "| Secondary evaluation, single | in a session from 2027-05-31", "## 6. "),
        ("after 2030-01-01", "| Part 2 of the ground truth frozen | from 2030-01-01 |", "## 6. "),
        _igual("with the cases public by 2029-12-31", "## 6. "),
        ("section 7.2", "### 7.2 Secondary (the test)", "### 7.2 "),
        ("section 7.1", "### 7.1 Primary (descriptive)", "### 7.1 "),
        ("is descriptive", "### 7.1 Primary (descriptive)", "### 7.1 "),
        _igual('"the engine separates better than the naive rule"', "### 7.2 "),
        _igual('"positive association"', "### 7.2 "),
        _igual('"no evidence of association"', "### 7.2 "),
        _igual("lower bound of the one-sided 95% interval", "### 7.2 "),
        _igual("paired bootstrap", "### 7.2 "),
        _igual("the most leveraged decile", "### 7.2 "),
        _igual("M > −1.78", "## 3. "),
        _igual("implied interest above the year's average CDI plus 10 p.p.", "## 3. "),
        _igual("weight of non-recurring gains in the top decile", "## 3. "),
        ("the secondary evaluates only non-financial companies (section 2",
         "**Secondary outcome:** non-financial companies only", "## 2. "),
        ("Study 2 arm (amendment 5)", "### Amendment 5 · 2026-11-22 · engine v2 arm in the secondary", "## 13. "),
        ("Two of them were seen in public documents during the search for cases, before the sealing",
         "shows two companies that restated 2024 numbers", "## 13. "),
        ("and none was computed", "**In the agent's environment, none was computed.**", "## 13. "),
    ],
}  # fmt: skip


def _textos() -> dict[str, tuple[str, str]]:
    return {k: (PAGINA[k].read_text(encoding="utf-8"), PRE_REGISTRO[k].read_text(encoding="utf-8")) for k in PAGINA}


def _secao(texto: str, titulo: str) -> str:
    i = texto.index("\n" + titulo) + 1
    nivel = titulo.split(" ")[0]
    fim = re.search(rf"\n#{{1,{len(nivel)}}} ", texto[i + 1 :])
    return texto[i : i + 1 + fim.start() if fim else len(texto)]


def _data(iso: str, lingua: str) -> str:
    d = date.fromisoformat(iso)
    return d.strftime("%d/%m/%Y") if lingua == "pt" else d.isoformat()


def test_as_datas_e_os_criterios_citados_batem_com_o_pre_registro_do_estudo_2() -> None:
    for lingua, (pagina, pre) in _textos().items():
        for na_pagina, no_pre, secao in CITACOES[lingua]:
            assert na_pagina in pagina, (lingua, na_pagina)
            assert no_pre in _secao(pre, secao), (lingua, no_pre, secao)


def test_as_datas_das_listas_lacradas_batem_com_os_registros() -> None:
    v1 = json.loads((RAIZ / "docs" / "estudo_2_lista_lacrada.json").read_text(encoding="utf-8"))["calculada_em"]
    v2 = json.loads((RAIZ / "docs" / "motor_v2_lista_lacrada.json").read_text(encoding="utf-8"))["calculada_em"]
    frases = {"pt": "lista lacrada em {}", "en": "list sealed on {}"}
    for lingua, (pagina, _) in _textos().items():
        linhas = [x for x in pagina.splitlines() if frases[lingua].format("") in x]
        assert len(linhas) == 2
        assert frases[lingua].format(_data(v1, lingua)) in linhas[0] and "v1" in linhas[0]
        assert frases[lingua].format(_data(v2, lingua)) in linhas[1] and "v2" in linhas[1]


def test_as_regras_de_roberto_estao_na_pagina() -> None:
    regras = {
        "pt": (
            "Nenhum sinal vira alerta no produto sem passar num teste pré-registrado, feito para frente, com dados que "
            "ninguém viu, contra uma referência simples",
            "Antes disso, ele fica no laboratório, marcado como exploratório.",
            "Um sinal novo só entra se o teste mostrar que ele acrescenta ao que já está no produto, pelo critério "
            "escrito na ficha antes de rodar.",
            "o v1 continua como alerta no produto, com os números do teste ao lado",
            '**Só se o resultado tiver as duas conclusões juntas, "associação positiva" e "o motor separa melhor que a '
            'regra boba"** (decisão de Roberto de 14/12/2026), o v1 continua como alerta no produto',
            'e também "o motor separa melhor que a regra boba" sem "associação positiva". Este último é o caso de '
            "borda",
            "| Nenhum teste pré-registrado com critério cobre este alerta, e nenhum está previsto (decisão de "
            "Roberto de 14/12/2026).",
            'Com o selo no site oficial, desde 25/12/2026, ele é descrição, com o selo "exploratório", e não gera '
            "alerta; volta a ser alerta só se passar num teste pré-registrado. |",
            "o v1 deixa de ser alerta no produto quando o resultado for publicado",
            '"Não foi comprovado que o motor separa melhor que uma regra simples de endividamento."',
            'No caso de borda, a frase é outra: "Não foi comprovado que as empresas em alerta republicam as '
            'demonstrações mais que as outras." (decisão de Roberto de 24/12/2026, porque a frase antiga '
            "contradiria o resultado).",
            "O critério de saída não muda: no caso de borda, o v1 deixa de ser alerta do mesmo jeito.",
            "lista lacrada em 21/11/2026. As republicações de 2024 já eram públicas nessa data. Duas delas foram "
            "vistas em documentos públicos durante a busca de casos, antes do lacre, e nenhuma foi calculada. As de "
            "2025 só aparecem nas demonstrações de 2026.",
            "Não comprovado não quer dizer inútil, e o texto não diz que o v1 falhou.",
            "não muda o pré-registro do estudo 2, a lista lacrada nem a avaliação",
            "Hoje, o produto mostra um alerta só, o do motor v1",
            "inclusive o que não passou",
            '"testado", "em teste" ou "exploratório"',
            "(https://robertochiocca.github.io/chiocca/estado-do-chiocca/) estão no site oficial desde 25/12/2026",
            'as três regras do v1 nas não financeiras levam o selo "em teste", e a das financeiras, o '
            '"exploratório"; nenhuma leva o "testado".',
            '"Cerca de metade das empresas avaliadas fica em alerta, e o motor não superou o acaso no estudo 1."',
            '"irregularidade admitida pela companhia"',
            "alerta, não acusação",
        ),
        "en": (
            "No signal becomes an alert in the product without passing a pre-registered test, done forward, on data "
            "no one has seen, against a simple reference",
            "Until then, it stays in the lab, marked as exploratory.",
            "A new signal only enters if the test shows that it adds to what is already in the product, by the "
            "criterion written in the card before running.",
            "v1 stays as an alert in the product, with the test's numbers alongside",
            '**Only if the result has both conclusions together, "positive association" and "the engine separates '
            "better than the naive rule\"** (Roberto's decision of 2026-12-14), v1 stays as an alert in the product",
            'and also "the engine separates better than the naive rule" without "positive association". This last one '
            "is the edge case",
            "| No pre-registered test with a criterion covers this alert, and none is planned (Roberto's decision of "
            "2026-12-14).",
            'With the badge on the official site, since 2026-12-25, it is description, with the "exploratory" badge, '
            "and raises no alert; it becomes an alert again only if it passes a pre-registered test. |",
            "v1 stops being an alert in the product when the result is published",
            '"It was not shown that the engine separates better than a simple leverage rule."',
            'In the edge case, the sentence is different: "It was not shown that the companies in alert restate '
            "their financial statements more than the others.\" (Roberto's decision of 2026-12-24, because the old "
            "sentence would contradict the result).",
            "The exit criterion does not change: in the edge case, v1 stops being an alert all the same.",
            "list sealed on 2026-11-21. The 2024 restatements were already public on that date. Two of them were seen "
            "in public documents during the search for cases, before the sealing, and none was computed. Those of 2025 "
            "only appear in the 2026 financial statements.",
            "Not shown does not mean useless, and the text does not say that v1 failed.",
            "it does not change study 2's pre-registration, the sealed list or the evaluation",
            "Today, the product shows a single alert, engine v1's",
            "including what did not pass",
            '"tested", "under test" or "exploratory"',
            "(https://robertochiocca.github.io/chiocca/estado-do-chiocca/) page have been on the official site since "
            "2026-12-25",
            'v1\'s three rules for non-financial companies carry the "under test" badge, and the financial '
            'companies\' rule, "exploratory"; none carries "tested".',
            '"About half of the evaluated companies are in alert, and the engine did not beat chance in study 1."',
            '"irregularity admitted by the company"',
            "an alert, not an accusation",
        ),
    }
    for lingua, (pagina, _) in _textos().items():
        for regra in regras[lingua]:
            assert regra in pagina, (lingua, regra)
        assert "a decidir por Roberto" not in pagina and "for Roberto to decide" not in pagina


def test_sem_eua_sem_a_palavra_proibida_com_o_readme_e_com_os_links_existentes() -> None:
    for lingua, (pagina, _) in _textos().items():
        assert not re.search(r"fraud", pagina, re.I)
        assert not re.search(r"\bEUA\b|\bUS\b|United States|Estados Unidos|SEC\b|10-K", pagina)
        for destino in re.findall(r"\]\(([^)\s]+)\)", pagina):
            if destino != PAGINA_NO_SITE:
                assert (PAGINA[lingua].parent / destino).resolve().is_file(), (lingua, destino)
    # o README leva à política e à página Estado do Chiocca (decisão de Roberto de 25/12/2026, item 4)
    for readme, politica in (("README.md", "docs/politica-de-sinais.md"), ("README.en.md", "docs/en/signal-policy.md")):
        texto = (RAIZ / readme).read_text(encoding="utf-8")
        assert f"]({politica})" in texto and f"]({PAGINA_NO_SITE})" in texto


def test_uma_pagina() -> None:
    for caminho in PAGINA.values():
        texto = caminho.read_text(encoding="utf-8")
        assert len(texto.split()) < 1300 and len(re.findall(r"^## ", texto, re.M)) == 6


def test_o_par_entra_na_paridade_dos_numeros() -> None:
    from tests.test_v2_docs import PARES

    assert ("docs/politica-de-sinais.md", "docs/en/signal-policy.md") in PARES
