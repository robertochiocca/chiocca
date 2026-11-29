"""A contagem corrigida da descrição dos AAERs, depois do resultado (decisão de Roberto, 29/11/2026).

O script fica fora dos arquivos registrados. Com a restrição do código congelado ligada, ele tem de reproduzir os
números registrados; a contagem corrigida, com a restrição desligada, roda uma vez e fica ao lado do registrado.
"""

from __future__ import annotations

import json
from datetime import date

import pandas as pd
import pytest

from chiocca.base import RAIZ
from chiocca.eua import depois_do_resultado as d
from chiocca.eua import estudo, rotulos

TEM_DADOS = estudo.TABELA.exists() and rotulos.RODA.exists()


def _sintetico() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    firmas = pd.DataFrame({"p_aaer": ["A1", "A2", "A3"], "gvkey": ["g1", "g2", "g3"], "min_year": [2011, 2012, 2016],
                           "max_year": [2011, 2012, 2016]})  # fmt: skip
    ligacoes = pd.DataFrame({"gvkey": ["g1", "g2", "g3"], "cik": [11, 22, 33], "first_date": [date(2000, 1, 1)] * 3,
                             "last_date": [date(2030, 1, 1)] * 3})  # fmt: skip
    s = pd.DataFrame(
        {"cd_cvm": ["11", "22", "33"], "periodo": ["20111231", "20121231", "20161231"],
         "amostra": ["nao_financeira", "nao_financeira", "nao_financeira"],
         "avaliada": ["False", True, True], "em_alerta": ["False", True, True],
         "avaliada_v2": ["True", True, True], "em_alerta_v2": ["True", False, True],
         "alerta_regra_boba": ["True", float("nan"), True]}
    )  # fmt: skip
    return s, firmas, ligacoes


def test_restricao_do_codigo_congelado_e_regra_de_roberto() -> None:
    s, firmas, ligacoes = _sintetico()
    com = d.contagem(s, firmas, ligacoes, restricao=True)
    sem = d.contagem(s, firmas, ligacoes, restricao=False)
    # A1: só o v2 avalia (o v2 e a regra boba alertam); A2: o v1 avalia e alerta; A3: fora de 2009 a 2014
    assert com == {"casos_com_anos_afetados": 2, "casos_com_empresa_ano_calculada": 2,
                   "casos_com_nao_financeira_avaliada_pelo_v1": 1, "casos_em_alerta_v1": 1, "casos_em_alerta_v2": 0,
                   "casos_em_alerta_regra_boba": 0}  # fmt: skip
    assert sem == com | {"casos_em_alerta_v2": 1, "casos_em_alerta_regra_boba": 1}
    assert d._sim("True") and not d._sim("False") and not d._sim(float("nan")) and not d._sim(pd.NA)


def test_ligacao_igual_a_da_funcao_congelada() -> None:
    """Com a restrição ligada e os valores booleanos de memória, a contagem é a da função `aaers` congelada."""
    s, firmas, ligacoes = _sintetico()
    s = s.assign(**{c: s[c].map(d._sim) for c in ("avaliada", "em_alerta", "avaliada_v2", "em_alerta_v2")})
    s["alerta_regra_boba"] = pd.array([True, None, True], dtype="boolean")
    assert d.contagem(s, firmas, ligacoes, restricao=True) == estudo.aaers(s, firmas, ligacoes)


@pytest.mark.skipif(not TEM_DADOS, reason="sem a tabela de resultados/eua/ ou o arquivo do era-py (fora do Git)")
def test_restricao_ligada_reproduz_os_numeros_registrados() -> None:
    firmas, ligacoes = rotulos.tabelas()
    assert d.contagem(d.ler_tabela(), firmas, ligacoes, restricao=True) == d.registrado()
    assert d.registrado() == {"casos_com_anos_afetados": 57, "casos_com_empresa_ano_calculada": 25,
                              "casos_com_nao_financeira_avaliada_pelo_v1": 20, "casos_em_alerta_v1": 3,
                              "casos_em_alerta_v2": 2, "casos_em_alerta_regra_boba": 0}  # fmt: skip


def test_fora_dos_arquivos_registrados() -> None:
    registro = json.loads((RAIZ / "docs" / "eua_codigo_congelado.json").read_text(encoding="utf-8"))
    assert "chiocca/eua/depois_do_resultado.py" not in registro["codigo"]
    assert "positiva" not in d.COLUNAS  # a coluna do desfecho não é lida


@pytest.mark.skipif(not d.SAIDA.exists(), reason="antes da contagem corrigida")
def test_contagem_corrigida_ao_lado_do_registrado() -> None:
    r = json.loads(d.SAIDA.read_text(encoding="utf-8"))
    assert r["registrado"] == d.registrado()
    for k in d.CHAVES:  # a correção só pode manter ou subir as contagens do v2 e da regra boba
        assert r["corrigido"][k] >= r["registrado"][k]
        if k not in ("casos_em_alerta_v2", "casos_em_alerta_regra_boba"):
            assert r["corrigido"][k] == r["registrado"][k], k
    for lang in ("pt", "en"):
        texto = d.DOCS[lang].read_text(encoding="utf-8")
        assert texto == d.render(r, lang)
        assert ("correção depois do resultado, não registrada" if lang == "pt" else "not registered") in texto.lower()
    with pytest.raises(SystemExit, match="roda uma vez"):
        if TEM_DADOS:
            d.main(["--corrigida"])
        else:
            raise SystemExit("roda uma vez")
