"""A leitura do mapa congelado dos EUA contra a documentação dos Financial Statement Data Sets (item 3 do plano de
Roberto de 09/12/2026; registro de achados, EUA-19 e EUA-20). Só dados sintéticos e o código congelado, sem mudar
nenhuma linha dele: nenhum arquivo da SEC é lido.
"""

from __future__ import annotations

import json

import pandas as pd
import pytest

from chiocca.base import RAIZ
from chiocca.eua import estudo, mapa

REGISTROS = {"pt": RAIZ / "docs/auditoria/registro-de-achados.md", "en": RAIZ / "docs/en/audit/findings-register.md"}
FASE_0 = RAIZ / "docs/eua_fase0_numeros.json"


def _linha(caminho: str, n: int) -> str:
    return (RAIZ / caminho).read_text(encoding="utf-8").splitlines()[n - 1]


def _bloco(texto: str, inicio: str) -> str:
    i = texto.index(inicio)
    fins = [
        j for j in (texto.find("\n### ", i + 1), texto.find("\n## ", i + 1), texto.find("\n- **EUA-", i + 1)) if j > 0
    ]
    return texto[i : min(fins)]


def _entregas(com_a_emenda: bool) -> estudo.Entregas:
    """Um 10-K original com o ativo e a receita e, se pedido, uma 10-K/A até o corte só com o ativo."""
    sub = [("a1", "20", "3571", "10-K", "20221231", "20230301")]
    num = [("a1", "Assets", "us-gaap/2022", "20221231", "0", "USD", "", "", "100"),
           ("a1", "Revenues", "us-gaap/2022", "20221231", "4", "USD", "", "", "50")]  # fmt: skip
    if com_a_emenda:
        sub.append(("a2", "20", "3571", "10-K/A", "20221231", "20230410"))
        num.append(("a2", "Assets", "us-gaap/2022", "20221231", "0", "USD", "", "", "100"))
    return estudo.extrai(
        estudo.do_exercicio(pd.DataFrame(sub, columns=estudo.COLUNAS_SUB)),
        pd.DataFrame(num, columns=mapa.COLUNAS_NUM),
        pd.DataFrame(columns=mapa.COLUNAS_PRE),
    )


def test_eua_19_a_emenda_parcial_vira_a_versao_usada() -> None:
    """O comportamento descrito no EUA-19: a 10-K/A com só uma conta do mapa, entregue até o corte, vira a versão
    usada, e a receita que só o 10-K original tem fica ausente, o que leva à exclusão (4)."""
    e = _entregas(com_a_emenda=True)
    v = estudo.versoes(e)
    assert list(v.versao) == ["a2"] and list(v.form) == ["10-K/A"] and list(v.data_corte) == ["2023-04-30"]
    original, _, _ = mapa.contas(e.valores["a1"], "20221231")
    usada, _, _ = mapa.contas(e.valores["a2"], "20221231")
    assert original["receita_liquida"] == 50 and usada["receita_liquida"] is None
    assert original["ativo_total"] == usada["ativo_total"] == 100
    assert list(estudo.empresa_anos(e).s.amostra) == [estudo.FORA_SEM_RECEITA]
    sem = _entregas(com_a_emenda=False)
    assert list(estudo.versoes(sem).versao) == ["a1"]
    assert list(estudo.empresa_anos(sem).s.amostra) == [estudo.AMOSTRA_NF]


def test_eua_19_e_eua_20_citam_as_linhas_do_codigo_congelado() -> None:
    est, mp, ex = "chiocca/eua/estudo.py", "chiocca/eua/mapa.py", "tests/referencia/gerar_exemplo_eua.py"
    assert _linha(est, 145).startswith("def le_trimestre(") and "return extrai(" in _linha(est, 171)
    assert _linha(est, 185).startswith("def versoes(") and _linha(est, 212).strip() == "return pd.DataFrame(linhas)"
    assert "mapa.tem_numero_do_mapa(" in _linha(est, 190) and "zip(s.adsh, s.form, s.period)" in _linha(est, 191)
    assert "usada = ate.sort_values" in _linha(est, 206) and _linha(est, 271).startswith("def empresa_anos(")
    assert 'e.valores.get(r["versao"]' in _linha(est, 278) and 'e.anterior.get(r["versao"])' in _linha(est, 279)
    assert _linha(mp, 102).startswith("def proprios(") and '(num.coreg == "") & (num.segments == "")' in _linha(mp, 104)
    assert _linha(mp, 109).startswith("def valores_do_mapa(") and _linha(mp, 117).strip() == "return out"
    assert 'f.version.str.startswith("us-gaap")' in _linha(mp, 112)
    assert _linha(mp, 120).startswith("def tem_numero_do_mapa(") and "d == periodo" in _linha(mp, 122)
    assert _linha(ex, 376).startswith("def entregas(") and _linha(ex, 403).strip() == "return sub, num, pre"
    assert "prevrpt" not in estudo.COLUNAS_SUB and "fy" not in estudo.COLUNAS_SUB
    assert {"segments", "coreg"} <= set(mapa.COLUNAS_NUM)


def test_eua_19_ordem_de_grandeza_da_fase_0() -> None:
    versoes = json.loads(FASE_0.read_text(encoding="utf-8"))["fsds"]["versoes"]
    emendas = [versoes[str(a)]["t+1"]["emenda"] for a in range(2011, 2024)]
    assert (min(emendas), max(emendas)) == (113, 376)
    assert "de 113 a 376 companhias por exercício" in REGISTROS["pt"].read_text(encoding="utf-8")
    assert "from 113 to 376 companies per fiscal year" in REGISTROS["en"].read_text(encoding="utf-8")


@pytest.mark.parametrize("lang", ["pt", "en"])
def test_eua_19_e_eua_20_no_registro(lang: str) -> None:
    texto = REGISTROS[lang].read_text(encoding="utf-8")
    eua19 = _bloco(texto, "### EUA-19 · ")
    eua20 = _bloco(texto, "- **EUA-20 · ")
    media, baixa = (
        ("## Gravidade MÉDIA", "## Gravidade BAIXA") if lang == "pt" else ("## MEDIUM severity", "## LOW severity")
    )
    assert texto.index(media) < texto.index("### EUA-19 · ") < texto.index(baixa)
    assert (
        texto.index("- **EUA-17 · ")
        < texto.index("- **EUA-20 · ")
        < texto.index("## Anexo A" if lang == "pt" else "## Annex A")
    )
    gravidade = (
        "**Gravidade: MÉDIA, sem desvio (decisão de Roberto de 13/12/2026).**"
        if lang == "pt"
        else "**Severity: MEDIUM, no deviation (Roberto's decision of 2026-12-13).**"
    )
    assert gravidade in eua19 and "POTENTIAL ISSUE — REQUIRES INVESTIGATION" in eua19
    decisao = {
        "pt": ("**Correção (decisão de Roberto de 13/12/2026, opção (a)):**", "**Dimensionamento de 2011 a 2024 "
               "(aprovado por Roberto em 13/12/2026; não é experimento do laboratório):**",
               "só com o `num.txt` e o `sub.txt` já baixados, nenhum desfecho, nenhuma DR"),
        "en": ("**Correction (Roberto's decision of 2026-12-13, option (a)):**",
               "**Sizing of 2011 to 2024 (approved by Roberto on 2026-12-13; not a lab experiment):**",
               "with only the `num.txt` and `sub.txt` already downloaded, no outcome, no RD"),
    }  # fmt: skip
    for trecho in decisao[lang]:
        assert trecho in eua19, trecho
    for caminho in ("chiocca/eua/emenda_parcial.py", "chiocca/eua/contagem_eua_19.py",
                    "tests/test_eua_emenda_parcial.py", "tests/test_eua_contagem_eua_19.py"):  # fmt: skip
        assert f"`{caminho}`" in eua19 and (RAIZ / caminho).exists(), caminho
    assert "Gravidade proposta" not in eua19 and "Proposed severity" not in eua19
    for trecho in (
        "`versoes`",
        "`empresa_anos`",
        "`tem_numero_do_mapa`",
        "`calcula`",
        "31/03/2027" if lang == "pt" else "2027-03-31",
    ):
        assert trecho in eua19, trecho
    for trecho in (
        "`mapa.proprios`",
        "`fsds.exige`",
        "`prevrpt`",
        "`mapa.valores_do_mapa`",
        "us-gaap",
        "EUA-03",
        "NO ISSUE IDENTIFIED",
    ):
        assert trecho in eua20, trecho
    assert "(EUA-19) |" in texto


def _n(x: int, lang: str) -> str:
    s = f"{x:,}"
    return s.replace(",", ".") if lang == "pt" else s


def _pct(x: float, lang: str) -> str:
    s = f"{100 * x:.2f}%"
    return s.replace(".", ",") if lang == "pt" else s


@pytest.mark.parametrize("lang", ["pt", "en"])
def test_eua_19_dimensionamento_com_os_numeros_do_json(lang: str) -> None:
    """O resultado do dimensionamento no EUA-19 (resposta de Roberto da noite de 13/12/2026) vem do JSON: o número exato
    da exclusão (5), com o `pre.txt` dos 10-K originais, no lugar dos limites, e os dois limites antigos ao lado."""
    from tests.test_v2_docs import numeros

    d = json.loads((RAIZ / "docs/auditoria/contagem_eua_19.json").read_text(encoding="utf-8"))
    textos = {x: _bloco(REGISTROS[x].read_text(encoding="utf-8"), "### EUA-19 · ") for x in ("pt", "en")}
    eua19 = textos[lang]
    t = d["total"]
    ex, antes = t["exato"], t["antes_do_pre"]
    inf, sup = antes["limite_inferior"], antes["limite_superior"]
    assert ex == inf and ex["exclusao_5"] == {"sairia": 0, "entraria": 0} and ex["original_depois_do_corte"] == 0
    assert d["originais_lidos_com_o_pre"] == ex["versao_usada_e_emenda"]
    assert antes["indeterminadas_elegiveis_pelo_pre"] == antes["indeterminadas_na_5"] == sup["exclusao_5"]["entraria"]
    assert d["acima_de_1_por_cento"] == [] and d["antes_do_pre"]["acima_de_1_por_cento"] == {
        "inferior": [],
        "superior": ["2012"],
    }
    muda = {a: x["exato"]["muda_4_ou_5"] for a, x in d["por_exercicio"].items()}
    assert [a for a, m in muda.items() if m == 0] == ["2011", "2012", *map(str, range(2017, 2023)), "2024"]
    assert [a for a, m in muda.items() if m == "menos de 5"] == ["2013", "2014", "2015", "2016", "2023"]
    p12 = d["por_exercicio"]["2012"]
    pt = lang == "pt"
    trechos = [
        f"{ex['versao_usada_e_emenda']} {'empresa-anos têm uma 10-K/A' if pt else 'company-years have a 10-K/A'}",
        f"{ex['sem_conta_do_original']} {'não têm alguma conta do mapa' if pt else 'lack some map account'}",
        f"{'Pela original' if pt else 'Under the original'}, {ex['muda_4_ou_5']} "
        f"{'mudariam' if pt else 'would change'}",
        f"{_pct(t['fracao_das_avaliadas'], lang)} {'das' if pt else 'of the'} {_n(t['avaliadas_v1'], lang)} "
        f"{'avaliadas pelo v1' if pt else 'evaluated by v1'}",
        f"{ex['exclusao_4']['sairia']} {'estão na (4)' if pt else 'are in (4)'}",
        "menos de 5 estariam na (4) só pela original" if pt else "fewer than 5 would be in (4) only under the original",
        "nenhuma muda na (5)" if pt else "none changes in (5)",
        (
            "0 em 2011, 2012, de 2017 a 2022 e em 2024, e menos de 5 em 2013, 2014, 2015, 2016 e 2023"
            if pt
            else "0 in 2011, 2012, from 2017 to 2022 and in 2024, and fewer than 5 in 2013, 2014, 2015, 2016 and 2023"
        ),
        "nenhum exercício passa de 1%" if pt else "no fiscal year exceeds 1%",
        f"{'As' if pt else 'The'} {antes['indeterminadas_na_5']} {'originais' if pt else 'originals'}",
        "são todas elegíveis pelo Benford" if pt else "are all eligible under Benford",
        f"{'de' if pt else 'from'} {inf['muda_4_ou_5']} ({_pct(antes['fracao_das_avaliadas_inferior'], lang)}, "
        f"{'o limite inferior, igual ao número exato' if pt else 'the lower bound, equal to the exact number'})",
        f"{sup['muda_4_ou_5']} ({_pct(antes['fracao_das_avaliadas_superior'], lang)}, "
        f"{'o limite superior' if pt else 'the upper bound'})",
        f"2012 ({p12['antes_do_pre']['limite_superior']['muda_4_ou_5']} {'de' if pt else 'of'} "
        f"{_n(p12['avaliadas_v1'], lang)} {'avaliadas' if pt else 'evaluated'}, "
        f"{_pct(p12['antes_do_pre']['fracao_das_avaliadas_superior'], lang)})",
        "a gravidade continua MÉDIA" if pt else "the severity stays MEDIUM",
    ]
    for trecho in trechos:
        assert trecho in eua19, trecho
    assert "O resultado entra aqui" not in eua19 and "The result goes here" not in eua19
    assert numeros(textos["pt"], "pt") == numeros(textos["en"], "en")


@pytest.mark.parametrize("lang", ["pt", "en"])
def test_eua_19_avaliacao_do_v1_com_os_numeros_do_json(lang: str) -> None:
    """A mudança na avaliação do v1 (decisão de Roberto de 14/12/2026) no EUA-19 vem do JSON: as que sairiam da amostra
    das três perguntas pela original estão fora da (4) e da (5), as que entrariam estão entre as 8, e a soma, contada
    uma vez, por exercício e no total."""
    d = json.loads((RAIZ / "docs/auditoria/contagem_eua_19.json").read_text(encoding="utf-8"))
    eua19 = _bloco(REGISTROS[lang].read_text(encoding="utf-8"), "### EUA-19 · ")
    t, pe = d["total"], d["por_exercicio"]
    ex = t["exato"]
    pt = lang == "pt"

    def c(x: int | str) -> str:
        return ("menos de 5" if pt else "fewer than 5") if x == "menos de 5" else _n(int(x), lang)

    sai = [a for a, x in pe.items() if x["exato"]["avaliada_v1"]["sairia"] != 0]
    entra = [a for a, x in pe.items() if x["exato"]["avaliada_v1"]["entraria"] != 0]
    fora = [a for a, x in pe.items() if x["exato"]["muda_v1_fora_da_4_e_da_5"] != 0]
    assert sai == fora == ["2019"] and not set(entra) & set(sai)
    assert all(pe[a]["exato"]["muda_4_ou_5"] != 0 for a in entra)
    soma = {a: x["exato"]["muda_4_5_ou_v1"] for a, x in pe.items()}
    assert [a for a, m in soma.items() if m == 0] == ["2011", "2012", "2017", "2018", "2020", "2021", "2022", "2024"]
    assert [a for a, m in soma.items() if m == "menos de 5"] == ["2013", "2014", "2015", "2016", "2019", "2023"]
    assert d["acima_de_1_por_cento_4_5_ou_v1"] == [] and ex["muda_4_ou_5"] == 8
    trechos = [
        f"{'pela outra' if pt else 'and not the other'}, {'porque' if pt else 'because'}",
        f": {ex['muda_v1']}, {'das quais' if pt else 'of which'} {c(ex['avaliada_v1']['sairia'])} "
        f"{'sairiam dessa amostra pela original e' if pt else 'would leave that sample under the original and'} "
        f"{c(ex['avaliada_v1']['entraria'])} {'entrariam' if pt else 'would enter it'}",
        f"{'estão entre as' if pt else 'are among the'} {ex['muda_4_ou_5']} "
        f"({'sem receita pela versão usada' if pt else 'without revenue under the version used'})",
        f"{c(ex['muda_v1_fora_da_4_e_da_5'])}, {'todas em' if pt else 'all in'} {sai[0]}, "
        f"{'não estão na (4) nem na (5)' if pt else 'are in neither (4) nor (5)'}",
        "na direção contrária à do achado" if pt else "in the opposite direction to the finding's",
        "10-K/A traz contas que o original não tinha" if pt else "10-K/A brings accounts that the original did not",
        f"{'são' if pt else 'are'} {ex['muda_4_5_ou_v1']}, {_pct(t['fracao_das_avaliadas_4_5_ou_v1'], lang)} "
        f"{'das' if pt else 'of the'} {_n(t['avaliadas_v1'], lang)} {'avaliadas pelo v1' if pt else 'evaluated by v1'}",
        (
            "0 em 2011, 2012, 2017, 2018, de 2020 a 2022 e em 2024, e menos de 5 em 2013, 2014, 2015, 2016, 2019 "
            "e 2023; nenhum exercício passa de 1%"
            if pt
            else "0 in 2011, 2012, 2017, 2018, from 2020 to 2022 and in 2024, and fewer than 5 in 2013, 2014, 2015, "
            "2016, 2019 and 2023; no fiscal year exceeds 1%"
        ),
        (
            "A gravidade continua MÉDIA, e o resultado registrado não é recalculado"
            if pt
            else "The severity stays MEDIUM, and the registered result is not recomputed"
        ),
    ]
    for trecho in trechos:
        assert trecho in eua19, trecho
