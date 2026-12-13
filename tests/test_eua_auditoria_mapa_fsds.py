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
