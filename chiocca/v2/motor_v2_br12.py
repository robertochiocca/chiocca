"""Contagem do achado BR-12 da auditoria (decisão de Roberto de 30/11/2026), chamada pelo job manual de reprodução.

Quantas empresa-anos de 2010 a 2023 têm, na depreciação da DVA que o DEPI do v2 usaria, contas diferentes em t e em t-1
(o código congelado escolhe a conta coluna por coluna, `chiocca/v2/motor_v2/dva.py`, linhas 58 a 64). Usa as funções
congeladas do v2 (`dva.le` e `dva.depreciacao`) e o filtro das candidatas de `motor.aplica_depi_dva`, sobre os sinais do
estudo 1 e a base montados de 2010 a 2023. Só a contagem, sem rótulo e sem desfecho, impressa em JSON.

Uso: python -m chiocca.v2.motor_v2_br12   (precisa de resultados/sinais_empresa_ano.csv e de data/base/, fora do Git)
"""

from __future__ import annotations

import json
from typing import Any

import pandas as pd

from chiocca import base
from chiocca.sinais_amostra import AMOSTRA_NF
from chiocca.v2.motor_v2 import dva
from chiocca.v2.motor_v2.motor import DADOS_ABERTOS, PLANO_NAO_FINANCEIRO

PRIMEIRO, ULTIMO = 2010, 2023
SINAIS = base.RAIZ / "resultados" / "sinais_empresa_ano.csv"
EMPRESA_ANO = base.RAIZ / "data" / "base" / "empresa_ano.csv"


def contar_br12(sinais: pd.DataFrame, empresa_ano: pd.DataFrame, depreciacao: pd.DataFrame) -> dict[str, Any]:
    """BR-12: entre as candidatas ao DEPI pela DVA (como em `motor.aplica_depi_dva`: não financeira, plano não
    financeiro, versão dos dados abertos, DEPI do v1 não calculável) com a depreciação da DVA em t e em t-1, quantas
    têm a conta de t diferente da de t-1. Só contagens agregadas."""
    s = sinais[(sinais.amostra == AMOSTRA_NF) & (sinais.plano == PLANO_NAO_FINANCEIRO) & (sinais.fonte == DADOS_ABERTOS)
               & sinais.DEPI.isna() & sinais.exercicio.between(PRIMEIRO, ULTIMO)]  # fmt: skip
    meta = empresa_ano[["cd_cvm", "dt_refer", "versao"]].dropna().astype({"versao": int})
    s = s.drop(columns=[c for c in ("versao",) if c in s.columns]).merge(meta, on=["cd_cvm", "dt_refer"], how="left")
    dep = depreciacao.astype({"versao": int})
    d = s.dropna(subset=["versao"]).astype({"versao": int}).merge(dep, on=["cd_cvm", "dt_refer", "tipo", "versao"])
    duas = d[d.depreciacao_dva_t.notna() & d.depreciacao_dva_t1.notna()]
    diferentes = duas[duas.conta_dva_t.astype(str) != duas.conta_dva_t1.astype(str)]
    return {"candidatas_ao_depi_pela_dva": int(len(s)), "com_a_dva_em_t_e_t1": int(len(duas)),
            "com_contas_diferentes_em_t_e_t1": int(len(diferentes)),
            "diferentes_por_exercicio": {str(a): int(n)
                                         for a, n in diferentes.groupby("exercicio").size().items()}}  # fmt: skip


def br12() -> dict[str, Any]:
    sinais = pd.read_csv(SINAIS, dtype={"cd_cvm": str, "dt_refer": str}, low_memory=False)
    meta = pd.read_csv(EMPRESA_ANO, dtype={"cd_cvm": str, "dt_refer": str}, low_memory=False)
    dep = pd.concat(
        [dva.depreciacao(dva.le(base.BRUTOS, ano)) for ano in range(PRIMEIRO, ULTIMO + 1)], ignore_index=True
    )
    return contar_br12(sinais, meta, dep)


if __name__ == "__main__":
    print(json.dumps(br12(), ensure_ascii=False, indent=1))
