"""A página "Como funciona" do site (aprovada por Roberto em 26/12/2026): seis passos, um exemplo só, a Americanas, em
linguagem de quem nunca leu um balanço, com todo número tirado dos arquivos versionados."""

from __future__ import annotations

import copy
import json
import re
from pathlib import Path
from typing import Any

import pytest

from chiocca.base import RAIZ
from chiocca.v2 import api, autopsia_pagina, estado, texto_em_blocos
from chiocca.v2 import como_funciona as cf
from tests.test_v2_docs import numeros

N: dict[str, Any] = cf.numeros()
TEXTO = {lang: cf.texto(N, lang) for lang in ("pt", "en")}
SITE = "https://robertochiocca.github.io/chiocca/"


def _parte(lang: str, i: int) -> str:
    t = TEXTO[lang]
    fim = t.index(f"\n## {i + 1}. ") if i < 6 else len(t)
    return t[t.index(f"\n## {i}. ") : fim]


def test_os_numeros_saem_dos_arquivos_versionados() -> None:
    a = json.loads(Path("docs/autopsia_americanas_numeros.json").read_text(encoding="utf-8"))
    assert N["autopsia"] == a
    for lang in ("pt", "en"):
        e = json.loads(Path(f"docs/exemplos/americanas_2021_em_2022-04-30_{lang}.json").read_text(encoding="utf-8"))
        c = e["qualidade_dos_dados"]["conferencias"]
        assert N["conferencias"] == {"quantas": len(c), "sem_falha": sum(x["resultado"] == "ok" for x in c)}
    assert N["estudo_1"] == estado.numeros()["estudo_1"]
    assert N["conferencias"]["quantas"] == N["conferencias"]["sem_falha"] == 53
    assert "fez 53 conferências, e nenhuma falhou" in _parte("pt", 3)
    assert "made 53 checks, and none failed" in _parte("en", 3)


def test_os_seis_passos_na_ordem_pedida() -> None:
    assert TEXTO["pt"].startswith("# Como funciona\n") and TEXTO["en"].startswith("# How it works\n")
    assert re.findall(r"^## (.+)$", TEXTO["pt"], re.M) == [
        "1. A companhia entrega o balanço",
        "2. O Chiocca guarda o número como era naquele dia",
        "3. Ele confere se as contas fecham",
        "4. Ele faz três perguntas",
        "5. O que deu em cada pergunta",
        "6. Quanto ele acerta hoje",
    ]
    assert [x[:2] for x in re.findall(r"^## (.+)$", TEXTO["en"], re.M)] == ["1.", "2.", "3.", "4.", "5.", "6."]


def test_cada_passo_diz_o_que_foi_pedido() -> None:
    """Um: a entrega, com a data e o documento. Dois: o número de hoje não é o daquele dia. Quatro: a pergunta com o
    nome técnico ao lado. Cinco: a pergunta que disparou, o limite e as explicações legítimas. Seis: os acertos, com o
    acaso ao lado."""
    um, dois, quatro, cinco, seis = (_parte("pt", i) for i in (1, 2, 4, 5, 6))
    assert "24/02/2022" in um and "NumeroSequencialDocumento=112049" in um and "R$ 22,7 bilhões" in um
    assert "30/04/2022" in dois and "16/11/2023" in dois and "virou prejuízo de R$ 6,24 bilhões" in dois
    assert "o prejuízo ainda não era público" in dois and "the loss was not public yet" in _parte("en", 2)
    for pergunta, nome in (
        ("As contas deste ano lembram as de empresas que manipularam o lucro?", "M-score de Beneish"),
        ("A companhia passou a demorar muito mais para pagar quem vende para ela?", "prazo dos fornecedores, DPO"),
        ("Ela paga juros altos demais para a dívida que mostra?", "juro implícito"),
    ):
        assert f"| {pergunta} *({nome})* |" in quatro
    assert "| −0,24 | passa de −1,78 | **Sim** |" in cinco and cinco.count("| Não |") == 2
    assert "Um alerta pode ter explicação legítima." in cinco and "Lojas Americanas" in cinco
    assert "Ninguém recebeu este alerta na época: a conta foi feita em 2026, com o caso já conhecido." in cinco
    assert "Nobody received this alert at the time: the calculation was made in 2026" in _parte("en", 5)
    assert "acertou 7 dos 13 casos que podia acertar" in seis and "acertaria, em média, 7,4" in seis
    assert "não está comprovado que ele acerte mais que o acaso" in seis and "49,9%" in seis
    assert "7 of the 13 cases" in _parte("en", 6) and "7.4" in _parte("en", 6)


def test_um_alerta_nao_prova_fraude_e_a_palavra_so_aparece_assim() -> None:
    for lang, frase, palavra in (("pt", "um alerta não prova fraude", "fraude"),
                                 ("en", "an alert does not prove fraud", "fraud")):  # fmt: skip
        t = TEXTO[lang].lower()
        assert frase in _parte(lang, 6).lower() and frase in t[: t.index("\n## 1. ")]
        assert t.count(palavra) == t.count(frase)


def test_a_citacao_e_a_do_fato_relevante() -> None:
    """As palavras entre aspas são as da autópsia, conferidas com o documento da CVM."""
    autopsia = {lang: autopsia_pagina.texto(N["autopsia"], cf.autopsia.CITADOS, lang) for lang in ("pt", "en")}
    for lang in ("pt", "en"):
        aspas = re.findall(r'"([^"]+)"', TEXTO[lang])
        assert len(aspas) == 1 and f'"{aspas[0]}"' in autopsia[lang]


def test_aponta_para_a_pagina_metodo_sem_a_repetir() -> None:
    for lang in ("pt", "en"):
        t = TEXTO[lang]
        assert all(f"]({SITE}{p}/)" in t for p in ("metodo", "estado-do-chiocca", "autopsia-da-americanas"))
        repetido = r"108[.,]3|69[.,]3|alarmes por acerto|alarms per|pré-registr|pre-regist|emenda|amendment"
        assert not re.search(repetido, t, re.IGNORECASE)


def test_pt_e_en_com_os_mesmos_numeros() -> None:
    mes = {m: i for i, m in enumerate(autopsia_pagina.MESES_EN, 1)}
    en = re.sub(rf"(\d{{1,2}}) ({'|'.join(mes)}) (\d{{4}})",
                lambda d: f"{d.group(3)}-{mes[d.group(2)]:02d}-{int(d.group(1)):02d}", TEXTO["en"])  # fmt: skip
    assert numeros(TEXTO["pt"], "pt") == numeros(en, "en") and len(numeros(en, "en")) > 40


def test_a_linguagem_e_de_quem_nunca_leu_um_balanco() -> None:
    """Fora do nome técnico, que vem entre parênteses e em letra pequena, nenhuma palavra só de contador; e frases
    curtas."""
    tecnicas = {
        "pt": r"accrual|decil|percentil|passivo|exerc[íi]cio|empresa-ano|p\.p\.|DFP|M-score|DPO",
        "en": r"accrual|decile|percentile|liabilit|fiscal year|company-year|p\.p\.|DFP|M-score|DPO",
    }
    for lang in ("pt", "en"):
        t = re.sub(r"\]\([^)]*\)", "]", TEXTO[lang])
        t = re.sub(r"\*\([^)]*\)\*", "", t)
        assert not re.search(tecnicas[lang], t), re.search(tecnicas[lang], t)
        prosa = " ".join(p for p in t.split("\n") if p and p[0] not in "|#>-*")
        frases = [f for f in re.split(r"(?<=[.?!:])\s+", prosa) if len(f.split()) > 1]
        assert max(len(f.split()) for f in frases) <= 42 and sum(len(f.split()) for f in frases) / len(frases) <= 19


def test_nada_de_lista_recomendacao_nem_acusacao() -> None:
    proibidas = (
        r"ranking|recomend|recommend|suspeit|suspect|culpad|guilty|laborat[óo]ri|laboratory|Estados Unidos|"
        r"United States"
    )
    for lang in ("pt", "en"):
        assert not re.search(proibidas, TEXTO[lang], re.IGNORECASE)


@pytest.mark.parametrize(
    ("onde", "valor"),
    [
        (("autopsia", "sinais", "na_epoca", "dpo", "alerta"), True),
        (("autopsia", "sinais", "na_epoca", "mscore", "alerta"), False),
        (("autopsia", "contas", "lucro"), -1.0),
        (("autopsia", "contas_refeitas", "3.11", "valor"), 1.0),
        (("conferencias", "sem_falha"), 52),
        (("estudo_1", "p_ao_acaso"), 0.01),
        (("estudo_1", "taxa_de_alerta_nao_financeiras"), 0.1),
    ],
)
def test_os_numeros_que_desmentem_o_texto_sao_recusados(onde: tuple[str, ...], valor: Any) -> None:
    n = copy.deepcopy(N)
    alvo = n
    for k in onde[:-1]:
        alvo = alvo[k]
    alvo[onde[-1]] = valor
    with pytest.raises(ValueError, match="não sustentam"):
        cf.texto(n, "pt")


def test_o_site_le_o_que_o_script_escreve(tmp_path: Path) -> None:
    """O arquivo do site é o texto e a linha da fonte, em blocos, nas duas línguas: o que o script grava, igual."""
    conteudo = cf.conteudo(N)
    assert list(conteudo) == ["texto", "fonte"]
    for lang in ("pt", "en"):
        assert conteudo["texto"][lang] == texto_em_blocos.blocos(TEXTO[lang])
        [fonte] = conteudo["fonte"][lang]
        links = [x["link"] for x in fonte["trechos"] if x["link"]]
        assert links == [
            f"https://github.com/robertochiocca/chiocca/blob/{autopsia_pagina.COMMIT_DOS_NUMEROS}/{autopsia_pagina.NUMEROS}",
            "https://github.com/robertochiocca/chiocca/blob/main/docs/resultados_numeros.json",
        ]
    assert [b["tipo"] for b in conteudo["texto"]["pt"]] == [b["tipo"] for b in conteudo["texto"]["en"]]
    assert json.loads(cf.DESTINO.read_text(encoding="utf-8")) == conteudo
    copia = tmp_path / "como_funciona.json"
    assert cf.main([str(copia)]) == 0 and copia.read_bytes() == cf.DESTINO.read_bytes()


def test_sem_aviso_de_previa_e_sem_marcacao_solta() -> None:
    tudo = json.dumps(cf.conteudo(N), ensure_ascii=False)
    assert not re.search(r"pr[ée]via|preview|noindex|\*\*|\{\w*\}", tudo, re.IGNORECASE)


def test_a_pagina_nao_passa_pela_api() -> None:
    """A página diz "Um alerta não prova fraude", e a palavra não sai na API (CLAUDE.md, seção Conteúdo)."""
    rotas = [getattr(r, "path", "") for r in api.criar_app().routes]
    assert any(r.endswith("/autopsia-da-americanas") for r in rotas) and not any("como-funciona" in r for r in rotas)


def test_cada_link_para_o_chiocca_e_de_uma_pagina_do_site() -> None:
    for lang in ("pt", "en"):
        internos = re.findall(rf"\]\({re.escape(SITE)}([^)]*)\)", TEXTO[lang])
        assert sorted(internos) == ["autopsia-da-americanas/", "estado-do-chiocca/", "metodo/"]
        assert all((RAIZ / "web" / "app" / x / "page.tsx").is_file() for x in internos)


def test_a_chamada_da_pagina_inicial_e_a_primeira_frase_da_pagina() -> None:
    """A página inicial não ganha texto novo: o link traz a frase que abre a página aprovada."""
    textos = (RAIZ / "web/lib/textos.ts").read_text(encoding="utf-8")
    chamadas = re.findall(r'^    como_funciona_chamada: "([^"]+)",$', textos, re.M)
    titulos = re.findall(r'^    nav_como_funciona: "([^"]+)",$', textos, re.M)
    assert titulos == [cf.TITULO["pt"], cf.TITULO["en"]] and len(chamadas) == 2
    for lang, chamada in zip(("pt", "en"), chamadas, strict=True):
        assert TEXTO[lang].split("\n\n")[1] == f"*{chamada}*"
