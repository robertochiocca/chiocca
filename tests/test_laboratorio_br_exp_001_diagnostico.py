"""O diagnóstico do controle negativo que parou o BR-EXP-001 em 15/12/2026: as contas, com dados sintéticos, e o que
ficou guardado (o log da execução parada e a saída do diagnóstico, só com contagens)."""

from __future__ import annotations

import ast
import json
from pathlib import Path

import numpy as np

from chiocca.laboratorio import saida
from chiocca.laboratorio.brasil import br_exp_001
from chiocca.laboratorio.brasil import br_exp_001_diagnostico as d

RAIZ = Path(__file__).resolve().parents[1]


def test_custo_troca_de_sinal_so_com_m_acima_de_1_e_custo_menor_que_g_menos_x() -> None:
    # ativo anterior 100, tamanho 10%: X = 10. Com m = 2, G = 5 e G − X = −5.
    assert d.custo_troca_de_sinal(-3.0, 100.0, 0.10, 2.0)  # |−3| − 5 < 0
    assert not d.custo_troca_de_sinal(-10.0, 100.0, 0.10, 2.0)  # |−10| − 5 ≥ 0
    assert not d.custo_troca_de_sinal(-3.0, 100.0, 0.10, 0.5)  # m < 1: G − X = 10 > 0
    assert not d.custo_troca_de_sinal(-3.0, 100.0, 0.10, 1.0)  # m = 1: G − X = 0


def test_contagens() -> None:
    limpo = np.array([10.0, 20.0, 30.0, 40.0])
    novos = np.array([10.0, 25.0, 30.0 + 1e-13, np.nan])
    muda = np.array([False, True, False, False])
    m = np.array([0.2, 3.0, 0.5, 0.1])
    troca = np.array([False, True, False, False])
    c = d.contagens(limpo, novos, muda, m, troca)
    assert c["valores_que_mudam"] == 1
    assert c["dos_que_mudam_com_m_acima_de_1"] == 1
    assert c["dos_que_mudam_com_o_custo_trocando_de_sinal"] == 1
    assert c["com_o_custo_trocando_de_sinal_no_total"] == 1
    assert c["maior_mudanca_dias"] == c["menor_mudanca_dias"] == 5.0
    assert 0 < c["maior_mudanca_entre_os_que_nao_trocam_de_sinal"] < 1e-12  # o NaN não conta


def test_contagens_sem_mudanca() -> None:
    z = np.zeros(2)
    c = d.contagens(z, z, np.zeros(2, bool), np.ones(2), np.zeros(2, bool))
    assert c["valores_que_mudam"] == 0 and c["maior_mudanca_dias"] == 0.0


def test_o_que_ficou_guardado_de_15_12_2026() -> None:
    log = d.LOG.read_text(encoding="utf-8")
    assert log.splitlines()[-1] == "EXIT 1"
    assert "a execução limpa é igual ao estudo 1 empresa-ano por empresa-ano" in log
    for p, n in (("1%", 8), ("2%", 12), ("5%", 13), ("10%", 14)):
        assert f"controle negativo falhou: dpo na margem a {p} ({n} valores" in log
    assert "nada é lido da base" in d.LOG_DAS_ENTRADAS.read_text(encoding="utf-8")
    *corpo, fim = d.SAIDA.read_text(encoding="utf-8").splitlines()
    assert fim == "EXIT 0"
    s = json.loads("\n".join(corpo))
    assert (s["elegiveis_da_margem"], s["com_m_acima_de_1"]) == (4326, 69)
    assert saida.problemas(s) == []
    for p, n in (("1%", 8), ("2%", 12), ("5%", 13), ("10%", 14)):
        c = s[p]
        # todo valor que mudou tinha m > 1 e o custo das vendas trocando de sinal; o resto só muda no arredondamento
        assert c["valores_que_mudam"] == c["dos_que_mudam_com_m_acima_de_1"] == n
        assert c["dos_que_mudam_com_o_custo_trocando_de_sinal"] == n
        assert c["maior_mudanca_entre_os_que_nao_trocam_de_sinal"] < br_exp_001.TOLERANCIA_DO_DPO_NA_MARGEM


def test_o_diagnostico_so_le_a_base_pela_reserva_do_brasil() -> None:
    fonte = Path(d.__file__).read_text(encoding="utf-8")
    nomes = {
        n.attr if isinstance(n, ast.Attribute) else n.id
        for n in ast.walk(ast.parse(fonte))
        if isinstance(n, (ast.Attribute, ast.Name))
    }
    assert {"le_empresa_ano", "le_contas"} <= nomes
    assert not nomes & {"read_csv", "read_parquet", "ZipFile", "open", "read_text", "read_bytes"}
