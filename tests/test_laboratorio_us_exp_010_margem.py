"""A contagem de m ≥ 1 nas elegíveis da margem do US-EXP-010 (pedido de Roberto de 15/12/2026, item 3): a regra, a
máscara, o JSON contra o resultado registrado e a tabela guardada, e a linha na decisão de Roberto (PT e EN)."""

from __future__ import annotations

import json

import pandas as pd
import pytest

from chiocca import inventario_dados_brutos as inventario
from chiocca.base import RAIZ
from chiocca.laboratorio import registro, reserva, saida
from chiocca.laboratorio.eua import us_exp_010 as x
from chiocca.laboratorio.eua import us_exp_010_margem as mg


def test_a_mascara_do_laboratorio() -> None:
    assert mg.mascara(0) == 0
    assert all(mg.mascara(n) == "menos de 5" for n in range(1, 5))
    with pytest.raises(ValueError, match="contar as companhias"):
        mg.mascara(5)
    with pytest.raises(ValueError):
        mg.mascara(-1)


def test_conta_so_as_elegiveis_da_margem_e_o_mesmo_em_cada_tamanho() -> None:
    t = pd.DataFrame(
        {
            "m": [0.5, 1.0, 1.2, 2.0, 0.1, 3.0],
            "motivo_margem": [None, None, None, "margem_mediana_nao_positiva", "", "custo_ausente"],
        }
    )
    c = mg.conta(t)
    assert c["elegiveis_da_margem"] == 4  # a vazia também é elegível; as com motivo, não
    assert c["m_de_1_ou_mais"] == {f"{p:.2f}": "menos de 5" for p in x.TAMANHOS}  # m = 1 conta; m = 2 tem motivo
    assert mg.conta(t.assign(m=[0.5] * 6))["m_de_1_ou_mais"] == {f"{p:.2f}": 0 for p in x.TAMANHOS}


def test_a_contagem_real_contra_o_resultado_a_tabela_guardada_e_a_decisao() -> None:
    c = json.loads(mg.SAIDA.read_text(encoding="utf-8"))
    assert saida.problemas(c) == [] and c["rotulo"]["pt"] == "exploratório, não registrado"
    res = json.loads(registro.resultado_de({"id": x.ID, "versao": x.VERSAO}).read_text(encoding="utf-8"))
    n = res["elegibilidade"]["margem"]["empresa_anos"]
    assert c["elegiveis_da_margem"] == n == 14221
    por_tamanho = c["m_de_1_ou_mais"]
    assert set(por_tamanho) == {f"{p:.2f}" for p in x.TAMANHOS} and len(set(por_tamanho.values())) == 1
    k = por_tamanho["0.01"]
    # a tabela contada é a guardada no privado em 14/12/2026
    assert c["tabela"]["sha256"] == mg.SHA_DA_TABELA
    guardada = [i for i in inventario.le_inventario(RAIZ)["itens"] if i["sha256"] == mg.SHA_DA_TABELA]
    assert [(i["situacao"], i["arquivo"]) for i in guardada] == [
        ("chiocca-dados-privados", mg.GUARDADA.removeprefix("chiocca-dados-privados: "))
    ]
    # no ambiente em que a tabela existe (fora do CI), a contagem refeita é a mesma
    if (saida.INTERMEDIARIOS / x.INTERMEDIARIA).is_file():
        t, sha = reserva.le_intermediario(x.INTERMEDIARIA)
        assert sha == mg.SHA_DA_TABELA and mg.conta(t) == {
            k_: c[k_] for k_ in ("elegiveis_da_margem", "m_de_1_ou_mais")
        }
    # a linha na decisão de Roberto sobre o US-EXP-010, com os números do JSON
    linhas = {
        "pt": (
            RAIZ / "docs" / "laboratorio-eua.md",
            "- **Decisões de 14/12/2026, depois do US-EXP-010:**",
            f"das {f'{n:,}'.replace(',', '.')} elegíveis da margem, {k} empresa-anos tinham m ≥ 1, as mesmas em cada "
            "tamanho",
            "o mesmo problema do BR-EXP-001 (emenda 3 da ficha dele) pode ter existido lá",
        ),
        "en": (
            RAIZ / "docs" / "en" / "us-lab.md",
            "- **Decisions of 2026-12-14, after US-EXP-010:**",
            f"of the {n:,} company-years eligible for margin, {'fewer than 5' if k == 'menos de 5' else k} had m ≥ 1, "
            "the same at each size",
            "the same problem as in BR-EXP-001 (amendment 3 of its card) may have existed there",
        ),
    }
    for caminho, titulo, contagem, problema in linhas.values():
        texto = caminho.read_text(encoding="utf-8")
        bloco = texto[texto.index(titulo) :]
        bloco = bloco[: bloco.index("\n- **", 1)]
        linha = next(li for li in bloco.split("\n") if "m ≥ 1" in li)
        assert contagem in linha and problema in linha
        assert "](" in linha and mg.SAIDA.name in linha
