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
CARIMBO = RAIZ / "docs" / "carimbos" / "eua-resultado.txt"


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


# Com o carimbo do resultado no repositório, a contagem corrigida já existe: se o JSON sumir, falha em vez de pular
# (achado EUA-10).
@pytest.mark.skipif(not d.SAIDA.exists() and not CARIMBO.exists(), reason="antes da contagem corrigida")
def test_contagem_corrigida_ao_lado_do_registrado() -> None:
    r = json.loads(d.SAIDA.read_text(encoding="utf-8"))
    assert r["registrado"] == d.registrado()
    for k in d.CHAVES:  # a correção só pode manter ou subir as contagens do v2 e da regra boba
        assert r["corrigido"][k] >= r["registrado"][k]
        if k not in ("casos_em_alerta_v2", "casos_em_alerta_regra_boba"):
            assert r["corrigido"][k] == r["registrado"][k], k
    docs = d.documentos()  # com o JSON das contagens e o da divisão por tag (revisão da passada 1)
    for lang in ("pt", "en"):
        texto = d.DOCS[lang].read_text(encoding="utf-8")
        assert texto == docs[lang]
        assert ("correção depois do resultado, não registrada" if lang == "pt" else "not registered") in texto.lower()
    with pytest.raises(SystemExit, match="roda uma vez"):
        if TEM_DADOS:
            d.main(["--corrigida"])
        else:
            raise SystemExit("roda uma vez")


def _contagens(minoritarios: int) -> dict:
    return {"a_10kt": {"entregas_10kt": 12, "empresa_anos_com_10kt": 11, "empresa_anos_so_com_10kt": 7},
            "b_sic_nao_numerica": {"empresa_anos_com_versao": 5, "na_amostra_2011_2024": 4,
                                   "nao_financeiras_na_amostra": 3},
            "d_8k_de_varias_companhias": {"entregas_com_o_item": 1000, "entregas_de_mais_de_um_cik": 9,
                                          "linhas_companhia_entrega_nessas": 19},
            "e_passivo_e_repetidas": {"nao_financeiras_na_amostra": 100,
                                      "regra_do_passivo_total": {"Liabilities": 80, "diferenca_com_minoritarios": 5,
                                                                 "diferenca_sem_minoritarios": 14, "nao_calculavel": 1},
                                      "reserva_sem_minoritarios": 14,
                                      "reserva_sem_minoritarios_com_minoritarios_em_outra_tag": minoritarios,
                                      "com_tag_do_mapa_repetida_com_valores_diferentes": 0},
            "composicao_do_v1": {"nao_financeiras": 1000, "mscore_calculavel": 167, "sem_emprestimos_lp": 500,
                                 "sem_despesas_vendas": 530, "mscore_acima_de_menos_1_78": 11, "avaliadas_v1": 700,
                                 "em_alerta_v1": 96, "so_dpo": 57, "so_juro": 25, "so_mscore": 9, "mais_de_um": 5,
                                 "sem_regra": 0},
            "mscore_no_brasil": {"nao_financeiras": 6938, "mscore_calculavel": 5390},
            "execucao": {"inicio_utc": "2026-11-29T18:00:00+00:00", "tabela_sha256": "x"}}  # fmt: skip


def _divisao(no_pl: int, teto: int = 2) -> dict:
    return {"reserva_com_minoritarios_em_outra_tag": teto, "com_minoritario_no_patrimonio_liquido": no_pl,
            "so_patrimonio_temporario": teto - no_pl,
            "por_tag": {"MinorityInterest": no_pl, "RedeemableNoncontrollingInterestEquityCarryingAmount": teto - no_pl,
                        "MinorityInterestInJointVentures": 0},
            "execucao": {"inicio_utc": "2026-11-29T20:00:00+00:00", "tabela_sha256": "x"}}  # fmt: skip


def test_secoes_da_revisao_com_os_numeros_do_json() -> None:
    r = {"decisao": "2026-11-29", "registrado": dict.fromkeys(d.CHAVES, 1), "corrigido": dict.fromkeys(d.CHAVES, 1),
         "execucao": {"commit": "c", "inicio_utc": "t", "tabela_sha256": "abc"}}  # fmt: skip
    pt = d.render(r, "pt", _contagens(2), sha_sub="def", m=_divisao(1))
    en = d.render(r, "en", _contagens(2), sha_sub="def", m=_divisao(1))
    for trecho in ("## 2. Onde ficam os dados", "16,7%", "77,7%", "6,6%", "57 só pelo DPO", "5 por mais de um",
                   "no máximo 2 informam minoritários", "1 com minoritário dentro do patrimônio líquido",
                   "`MinorityInterest` (1)", "CONFIRMED METHODOLOGICAL DEVIATION",
                   "a alavancagem fica maior que pelo texto",
                   "O tamanho do efeito não é conhecido", "exploratório, não registrado", "ficam fora da amostra",
                   "`def`", "`abc`", "Depois do resultado, não pré-registrado", "texto conhecia o conceito",
                   "a DR do v1 nos EUA mede sobretudo o DPO e o juro implícito, e diz pouco sobre o M-score",
                   "seção 7.2", "achadas depois do resultado", "## 8. Os commits"):  # fmt: skip
        assert trecho in pt, trecho
    assert "MinorityInterestInJointVentures" not in pt and "previsão 7" not in pt
    for trecho in ("## 2. Where the computation-day data", "16.7%", "77.7%", "at most 2 report", "HIGH severity",
                   "## 8. The commits"):  # fmt: skip
        assert trecho in en, trecho
    assert pt.count("\n## ") == en.count("\n## ") == 8
    so_temporario = d.render(r, "pt", _contagens(2), sha_sub="def", m=_divisao(0))
    assert (
        "só DOCUMENTATION GAP, gravidade BAIXA" in so_temporario
        and "Desvio documentado, sem recálculo." not in so_temporario
    )
    with pytest.raises(ValueError, match="não fecha com o teto"):
        d.render(r, "pt", _contagens(3), sha_sub="def", m=_divisao(1))
    ruim = _contagens(2)
    ruim["composicao_do_v1"]["so_dpo"] = 56
    with pytest.raises(ValueError, match="não fecha"):
        d.render(r, "pt", ruim, sha_sub="def", m=_divisao(1))
    assert "positiva" not in json.dumps(_contagens(0)) + json.dumps(_divisao(0))
