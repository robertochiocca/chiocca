"""Mapa do dinheiro (mudança 5, passo (d)): o documento da cobertura, PT e EN, é exatamente o gerado do JSON."""

from __future__ import annotations

import json
import re
from pathlib import Path

from chiocca.v2 import mapa_do_dinheiro_relatorio as rel
from chiocca.v2.mapa_do_dinheiro import CLASSES_LIVRES, OUTROS, SENTIDO

RAIZ = Path(__file__).resolve().parents[1]
JSON = RAIZ / "docs" / "mapa_do_dinheiro_cobertura.json"


def test_documentos_da_cobertura_gerados_do_json() -> None:
    cobertura = json.loads(JSON.read_text(encoding="utf-8"))
    for lang, destino in rel.DESTINOS.items():
        assert destino.read_text(encoding="utf-8") == rel.gera(cobertura, lang), destino


def test_json_da_cobertura_so_com_agregados_e_dentro_do_lacre() -> None:
    cobertura = json.loads(JSON.read_text(encoding="utf-8"))
    assert cobertura["ultimo_exercicio"] == 2023 and cobertura["data_maxima_das_versoes"] == "2024-12-31"
    assert sorted(cobertura["exercicios"], key=int) == [str(a) for a in range(2010, 2024)]
    texto = JSON.read_text(encoding="utf-8")
    assert "cd_cvm" not in texto and "cnpj" not in texto.lower() and "fraud" not in texto.lower()
    for e in cobertura["exercicios"].values():
        fracoes = [f for f in e["fracao_do_valor_das_linhas_livres"].values() if f is not None]
        assert abs(sum(fracoes) - 1) < 0.01  # as frações das classes livres somam 1 (com o arredondamento)
        assert set(e["fracao_do_valor_das_linhas_livres"]) == set(CLASSES_LIVRES)
        oposto = e["fracao_do_valor_das_linhas_livres_em_outros_por_sinal_oposto"]
        assert set(oposto) == set(OUTROS.values())
        for c, v in oposto.items():
            assert v <= e["fracao_do_valor_das_linhas_livres"][c] + 1e-4  # a parte de sinal oposto está em "outros"
        assert set(e["empresas_anos_com_linha_de_sinal_oposto_por_classe_do_texto"]) == set(SENTIDO)
        contagens = [e["empresas_anos_com_linhas_repetidas_iguais_contadas_uma_vez"],
                     e["empresas_anos_sem_mapa_conta_repetida_com_conteudo_diferente"]]  # fmt: skip
        contagens += list(e["empresas_anos_com_linha_de_sinal_oposto_por_classe_do_texto"].values())
        for v in [*e["por_tipo"].values(), *e["conferencia_com_o_balanco"].values(), *contagens]:
            assert v == "menos de 5" or v == 0 or v >= 5  # nenhuma contagem de 1 a 4 aparece


def test_gera_mascara_formatos_e_sem_numero_escrito_a_mao() -> None:
    fracoes = {**dict.fromkeys(CLASSES_LIVRES, 0.05), "investimento": 0.4}
    fracoes.update(outros_investimento=0.125, outros_financiamento=0.075)
    e = {
        "empresas_anos_com_mapa": 1234,
        "empresas_anos_sem_valores_versao_depois_da_data_maxima": "menos de 5",
        "por_metodo": {"DFC_MI": 1200, "DFC_MD": 34},
        "por_tipo": {"con": 800, "ind": 434},
        "conferencia_com_o_balanco": {"fecha": 1000, "nao_fecha": 200, "sem_balanco": 34},
        "empresas_anos_com_diferenca_entre_total_e_linhas": 0,
        "empresas_anos_com_diferenca_dentro_da_dfc": 7,
        "empresas_anos_com_linhas_repetidas_iguais_contadas_uma_vez": 12,
        "empresas_anos_sem_mapa_conta_repetida_com_conteudo_diferente": "menos de 5",
        "linhas_livres": dict.fromkeys(CLASSES_LIVRES, 1),
        "empresas_anos_com_a_classe": dict.fromkeys(CLASSES_LIVRES, 9),
        "fracao_do_valor_das_linhas_livres": fracoes,
        "fracao_do_valor_das_linhas_livres_em_outros_por_sinal_oposto": {
            "outros_investimento": 0.025,
            "outros_financiamento": 0.0,
        },
        "empresas_anos_com_linha_de_sinal_oposto_por_classe_do_texto": {
            **dict.fromkeys(SENTIDO, 0),
            "aquisicoes": 1234,
            "recompra": "menos de 5",
        },
    }
    c = {"data_maxima_das_versoes": "2024-12-31", "exercicios": {"2010": e}}
    pt, en = rel.gera(c, "pt"), rel.gera(c, "en")
    assert "| 2010 | 1.234 | menos de 5 | 800 | 434 | 1.200 | 34 | 1.000 | 200 | 34 |" in pt
    assert "| 2010 | 1,234 | fewer than 5 | 800 | 434 | 1,200 | 34 | 1,000 | 200 | 34 |" in en
    assert "| 2010 | 0 | 7 | 12 | menos de 5 |" in pt and "| 2010 | 0 | 7 | 12 | fewer than 5 |" in en
    assert "40,0%" in pt and "40.0%" in en and "31/12/2024" in pt and "2024-12-31" in en
    fim_pt = "a parte que vem de linhas com o sinal oposto ao da classe, de 2,5% a 2,5%"
    fim_en = "the part that comes from lines with the sign opposite to the class, from 2.5% to 2.5%"
    assert (
        f"vai de 20,0% a 20,0% por exercício; {fim_pt}" in pt and f"from 20.0% to 20.0% per fiscal year; {fim_en}" in en
    )
    assert "| 2010 | 20,0% | 2,5% | 1.234 | 0 | menos de 5 | 0 | 0 | 0 |" in pt
    assert "| 2010 | 20.0% | 2.5% | 1,234 | 0 | fewer than 5 | 0 | 0 | 0 |" in en
    assert "Descritivo, não é alerta nem acusação." in pt and "Descriptive, not an alert nor an accusation." in en
    assert not re.search(r"fraud", pt + en, re.I)
