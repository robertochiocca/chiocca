"""O alerta do motor v2 congelado em cada empresa-ano de 2010 a 2023, para o BR-EXP-002 (decisão de Roberto de
25/12/2026, item 6b: o v2 entra só como descrição).

O laboratório não importa o código do v2: lê o arquivo que sai daqui, guardado no `chiocca-dados-privados` e conferido
pelo SHA-256 do inventário. Nada é novo: o cálculo é o de `motor_v2_dentro_da_amostra` (o código congelado, com as três
mudanças), e o arquivo só é gravado se as taxas de alerta por exercício e por número de sinais saírem iguais às de
docs/motor_v2_dentro_da_amostra.json.

As fontes são as registradas na reprodução do estudo 1 (as 14 DFPs, os 14 FCAs e o cadastro de 23/11/2026, pelo SHA-256
de docs/auditoria/reproducao_estudo_1.json) e as tabelas do ENET guardadas no `dados-brutos`. O armazém é montado numa
pasta temporária e some no fim; com outra cópia de uma fonte, nada é calculado.

Grava resultados/motor_v2_por_empresa_ano.csv (fora do Git), com o alerta de cada companhia: só vai para o repositório
privado, no mesmo dia, por `python -m chiocca.guarda_privado resultado`.

Uso: python -m chiocca.v2.motor_v2_por_empresa_ano --brutos PASTA --enet PASTA
"""

from __future__ import annotations

import argparse
import hashlib
import json
import tempfile
from collections.abc import Mapping
from pathlib import Path
from typing import Any, cast

import pandas as pd

from chiocca.base import RAIZ
from chiocca.cvm import Fontes
from chiocca.v2 import armazem
from chiocca.v2 import motor_v2_dentro_da_amostra as amostra
from chiocca.v2.motor_v2 import lista, motor

DESTINO = RAIZ / "resultados" / "motor_v2_por_empresa_ano.csv"
REPRODUCAO = RAIZ / "docs" / "auditoria" / "reproducao_estudo_1.json"
COLUNAS = ["exercicio", "cd_cvm", "dt_refer", "amostra", "avaliada", "em_alerta"]


def fontes_registradas() -> dict[str, str]:
    """Os arquivos da CVM que o estudo 1 leu, com o SHA-256 da conferência de reprodução."""
    entradas = json.loads(REPRODUCAO.read_text(encoding="utf-8"))["entradas"]
    return {str(e["arquivo"]): str(e["sha256"]) for e in entradas}


def confere_fontes(brutos: Path, registradas: Mapping[str, str]) -> None:
    for nome, sha in registradas.items():
        caminho = brutos / nome
        if not caminho.exists() or hashlib.sha256(caminho.read_bytes()).hexdigest() != sha:
            raise SystemExit(f"v2 por empresa-ano: {nome} não é a cópia registrada (SHA-256 {sha[:12]}…)")


def confere_registrado(s2: pd.DataFrame, registrado: Mapping[str, Any]) -> None:
    """As taxas por exercício e por número de sinais têm de ser as registradas; senão, nada é gravado."""
    feito = {"taxas": amostra.taxas(s2), "por_numero_de_sinais": amostra.por_numero_de_sinais(s2)}
    if fora := [k for k, v in feito.items() if v != registrado[k]]:
        raise SystemExit(f"v2 por empresa-ano: {fora} não são os de {amostra.SAIDA.name}; nada é gravado")


def tabela(s2: pd.DataFrame) -> pd.DataFrame:
    """Uma linha por empresa-ano, só com a identificação, se foi avaliada e se ficou em alerta, em ordem fixa."""
    t = s2[COLUNAS].assign(avaliada=s2.avaliada.astype(bool), em_alerta=s2.em_alerta.astype(bool))
    ordem = t.assign(codigo=t.cd_cvm.astype(int)).sort_values(["exercicio", "codigo", "dt_refer"], kind="stable")
    return ordem[COLUNAS].reset_index(drop=True)


def calcula(brutos: Path, enet: Path) -> pd.DataFrame:
    confere_fontes(brutos, fontes_registradas())
    with tempfile.TemporaryDirectory() as pasta:
        armazem.montar(Fontes(brutos, enet), Path(pasta))
        fontes = cast(Fontes, armazem.FontesArmazem(Path(pasta)))
        s2 = lista.calcular(fontes, amostra.ANOS, motor.TODAS, brutos_dva=brutos)
    confere_registrado(s2, json.loads(amostra.SAIDA.read_text(encoding="utf-8")))
    return tabela(s2)


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(prog="python -m chiocca.v2.motor_v2_por_empresa_ano")
    p.add_argument("--brutos", type=Path, required=True, help="a pasta com a DFP, o FCA e o cadastro registrados")
    p.add_argument("--enet", type=Path, required=True, help="a pasta com as tabelas do ENET (<número>_con.csv)")
    a = p.parse_args(argv)
    t = calcula(a.brutos, a.enet)
    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    t.to_csv(DESTINO, index=False)
    print(f"{len(t)} empresa-anos em {DESTINO.relative_to(RAIZ)}; taxas iguais às de {amostra.SAIDA.name}")


if __name__ == "__main__":
    main()
