"""O arquivo do alerta do v2 por empresa-ano, a entrada do BR-EXP-002 (decisão de Roberto de 25/12/2026, item 6b): só
com as fontes registradas do estudo 1, só se as taxas saírem iguais às registradas e só com a identificação e o alerta.
Dados sintéticos: nada da base real é lido."""

from __future__ import annotations

import copy
import hashlib
from pathlib import Path

import pandas as pd
import pytest

from chiocca.sinais_amostra import AMOSTRA_FIN, AMOSTRA_NF
from chiocca.v2 import motor_v2_dentro_da_amostra as amostra
from chiocca.v2 import motor_v2_por_empresa_ano as x


def _s2() -> pd.DataFrame:
    linhas = []
    for ano in (2022, 2010):
        for k, (cd, grupo) in enumerate([("1000", AMOSTRA_NF), ("20", AMOSTRA_NF), ("9", AMOSTRA_FIN)]):
            linhas.append({"exercicio": ano, "cd_cvm": cd, "dt_refer": f"{ano}-12-31", "amostra": grupo,
                           "avaliada": True, "em_alerta": k == 0, "n_sinais_calculaveis": 1 + k,
                           "escore": 0.5})  # fmt: skip
    return pd.DataFrame(linhas)


def test_as_fontes_sao_as_registradas_na_reproducao_do_estudo_1(tmp_path: Path) -> None:
    registradas = x.fontes_registradas()
    esperadas = {f"{p}_cia_aberta_{a}.zip" for p in ("dfp", "fca") for a in range(2010, 2024)} | {"cad_cia_aberta.csv"}
    assert set(registradas) == esperadas  # nada de 2024 em diante
    (tmp_path / "a.zip").write_bytes(b"certo")
    certo = {"a.zip": hashlib.sha256(b"certo").hexdigest()}
    x.confere_fontes(tmp_path, certo)
    for errado in ({"a.zip": "0" * 64}, {**certo, "falta.zip": "0" * 64}):
        with pytest.raises(SystemExit, match="não é a cópia registrada"):
            x.confere_fontes(tmp_path, errado)


def test_so_vale_com_as_taxas_registradas() -> None:
    s2 = _s2()
    registrado = {"taxas": amostra.taxas(s2), "por_numero_de_sinais": amostra.por_numero_de_sinais(s2)}
    x.confere_registrado(s2, copy.deepcopy(registrado))
    outro = s2.assign(em_alerta=[False, *s2.em_alerta[1:]])
    with pytest.raises(SystemExit, match="nada é gravado"):
        x.confere_registrado(outro, registrado)
    mesmo_total = s2.assign(em_alerta=[False, True, *s2.em_alerta[2:]])  # a taxa é igual; o número de sinais, não
    with pytest.raises(SystemExit, match="por_numero_de_sinais"):
        x.confere_registrado(mesmo_total, registrado)


def test_a_tabela_tem_so_a_identificacao_e_o_alerta_em_ordem_fixa() -> None:
    t = x.tabela(_s2())
    assert list(t.columns) == ["exercicio", "cd_cvm", "dt_refer", "amostra", "avaliada", "em_alerta"]
    assert list(zip(t.exercicio, t.cd_cvm)) == [(a, c) for a in (2010, 2022) for c in ("9", "20", "1000")]
    assert t.equals(x.tabela(_s2().sample(frac=1, random_state=1))) and t.em_alerta.sum() == 2
