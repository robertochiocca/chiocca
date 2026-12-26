"""A nota posterior dos relatórios curtos do BR-EXP-006, do BR-EXP-007 e do BR-EXP-008 (pedida por Roberto em
26/12/2026): os números são os de docs/motivos.md, com a máscara dela, e nada é recalculado."""

from __future__ import annotations

import copy
import json
import re
from typing import Any

import pytest

from chiocca.base import RAIZ
from chiocca.laboratorio.brasil import br_exp_006, br_exp_007, br_exp_008
from chiocca.laboratorio.brasil import nota_dos_motivos as nm
from tests.test_v2_docs import numeros

FICHAS = {"BR-EXP-006": br_exp_006, "BR-EXP-007": br_exp_007, "BR-EXP-008": br_exp_008}
PAGINA = {"pt": RAIZ / "docs" / "motivos.md", "en": RAIZ / "docs" / "en" / "reasons.md"}


def _tabela(texto: str, comeco_da_linha: str) -> list[str]:
    """As células da única linha da página que começa assim."""
    [linha] = [x for x in texto.splitlines() if x.startswith(comeco_da_linha)]
    return [c.strip() for c in linha.strip("|").split("|")]


def _total(texto: str, casos: str) -> list[str]:
    [linha] = [x for x in texto.splitlines() if x.startswith(f"| Total | {casos} |")]
    return [c.strip() for c in linha.strip("|").split("|")]


@pytest.mark.parametrize("id_", sorted(FICHAS))
def test_o_relatorio_curto_termina_na_nota_em_pt_e_en(id_: str) -> None:
    for lang, destino in FICHAS[id_].RELATORIOS.items():
        ultima = destino.read_text(encoding="utf-8").rstrip("\n").splitlines()[-1]
        assert ultima == "- " + nm.nota(id_, lang), (id_, lang)
    assert numeros(nm.nota(id_, "pt"), "pt") == numeros(nm.nota(id_, "en"), "en")


@pytest.mark.parametrize("id_", sorted(FICHAS))
def test_a_nota_diz_como_os_80_foram_lidos(id_: str) -> None:
    pt, en = nm.nota(id_, "pt"), nm.nota(id_, "en")
    assert "conta o “não declarado” como classificado" in pt and "counts “not stated” as classified" in en
    assert "Roberto aceitou essa leitura em 26/12/2026" in pt and "Roberto accepted this reading on 2026-12-26" in en
    assert "Nenhum resultado foi calculado com a outra" in pt and "No result was computed with the other one" in en


def test_os_numeros_sao_os_da_pagina_com_a_mascara() -> None:
    """Cada número da nota, lido das tabelas da página em PT, e não do JSON."""
    texto = PAGINA["pt"].read_text(encoding="utf-8")
    anual = _tabela(texto, "| A queda na republicação anual, exercícios de 2010 a 2016 |")
    escolha = _tabela(texto, "| O trimestre reapresentado para menos, exercícios de 2011 a 2016 |")
    medida = _tabela(texto, "| O trimestre reapresentado para menos, exercícios de 2018 a 2022 |")
    # casos, lidos, com o motivo declarado, as duas leituras concordam, a diferença mudaria se o caso conta
    assert (anual[1], anual[3], anual[5]) == ("106", "oculto", "24")
    assert (escolha[1], escolha[3], escolha[5]) == ("101", "70,3%", "14")
    assert (medida[1], medida[3], medida[5]) == ("104", "oculto", "13")
    _, _, norma, erro, outro, _, nao_lido = _total(texto, "106")
    n006, n007, n008 = (nm.nota(i, "pt") for i in sorted(FICHAS))
    assert f"{escolha[3]} dos {escolha[1]} casos de 2011 a 2016" in n006
    sem, nao_lidos = _total(texto, "104")[5:7]
    assert (sem, nao_lidos) == ("52", "menos de 5")
    assert f"Nos {medida[1]} de 2018 a 2022" in n006 and f": {sem} não têm o motivo declarado" in n006
    assert f"e {nao_lidos} não foram lidos" in n006
    assert f"Em {escolha[5]} casos da escolha e em {medida[5]} da medida" in n006
    assert f"nas {anual[1]} quedas anuais" in n008 and f": {norma} são por norma" in n008
    assert f"{erro}, por correção de erro, e {outro}, por outro motivo" in n008 and nao_lido == "menos de 5"
    assert f"são {escolha[3]}" in n008 and f"Em {anual[5]} quedas anuais e em {escolha[5]} trimestres" in n008
    _, casos, muda, forma, sem_motivo, nao_lida = _total(texto, "172")
    assert (sem_motivo, nao_lida) == ("oculto", "menos de 5")
    assert f"Dos {casos} casos" in n007 and f"{muda} têm um motivo que muda número" in n007
    assert f"e {forma}, um motivo só de forma" in n007 and f"em {nao_lida}, não foi lido" in n007
    [discordam] = re.findall(r"em (\d+) casos, a diferença mudaria se o caso conta", texto)
    assert f"Em {discordam} casos, a diferença entre os dois mudaria" in n007


def test_onde_a_pagina_esconde_a_porcentagem_a_nota_tambem_esconde() -> None:
    assert re.findall(r"\d+,\d+%", nm.nota("BR-EXP-006", "pt")) == ["70,3%"]
    assert re.findall(r"\d+,\d+%", nm.nota("BR-EXP-007", "pt")) == []
    assert re.findall(r"\d+,\d+%", nm.nota("BR-EXP-008", "pt")) == ["70,3%"]
    for id_ in FICHAS:
        assert "a página não mostra a porcentagem, por causa da máscara" in nm.nota(id_, "pt")
        assert "the page does not show the percentage, because of the mask" in nm.nota(id_, "en")


def test_a_nota_so_sai_se_as_afirmacoes_valerem_no_json() -> None:
    d: Any = json.loads(nm.NUMEROS.read_text(encoding="utf-8"))
    assert nm.premissas(d) == []
    outro = copy.deepcopy(d)
    outro["numero_corrigido"]["serve"] = False
    assert nm.premissas(outro) == ["a leitura passou dos 80%"]
    with pytest.raises(ValueError, match="a leitura passou dos 80%"):
        nm.nota("BR-EXP-006", "pt", outro)
    outro = copy.deepcopy(d)
    outro["dfp_entregue_de_novo"]["parte_com_motivo_declarado"] = 0.9
    assert nm.premissas(outro) == ["só o conjunto da escolha mostra a parte com o motivo declarado"]
