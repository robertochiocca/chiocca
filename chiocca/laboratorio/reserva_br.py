"""A reserva do laboratório do Brasil: o único módulo do laboratório que abre a base brasileira (ajuste 2 da aprovação
de Roberto de 14/12/2026 na ficha do BR-EXP-001), com o lacre do produto (`chiocca.v2.lacre`), como a reserva do
laboratório dos EUA (`chiocca.laboratorio.reserva`).

O laboratório do Brasil só lê:
- a base remontada pelo caminho do produto (`python -m chiocca.montar_base_ate_2023`, em `data/base/`, fora do Git):
  os exercícios de 2010 a 2023, das versões entregues até 31/12/2024 (`lacre.DATA_REFERENCIA_MAXIMA`);
- o resultado do estudo 1 (`resultados/sinais_empresa_ano.csv`, saída de `python -m chiocca.sinais_amostra`, fora do
  Git), para a conferência empresa-ano por empresa-ano da emenda de 15/12/2026 à ficha do BR-EXP-001: só os exercícios
  de 2010 a 2023;
- o alerta do motor v2 congelado em cada empresa-ano (`resultados/motor_v2_por_empresa_ano.csv`, saída de `python -m
  chiocca.v2.motor_v2_por_empresa_ano`, fora do Git), de 2010 a 2023, para o BR-EXP-002: o laboratório não importa o
  código do v2;
- a republicação de cada empresa-ano na DFP seguinte, para o BR-EXP-002 e o BR-EXP-003, pela contagem versionada de
  docs/republicacoes_numeros.json (`chiocca.v2.republicacoes`), que lê esta mesma base com o mesmo lacre. Desde o
  BR-EXP-003, a republicação anual de 2018 a 2022 está gasta (decisão de Roberto de 25/12/2026): nenhum outro
  experimento a lê (`JA_MEDIRAM_A_REPUBLICACAO_ANUAL`, com teste);
- para conferir os SHA-256 da ficha, os arquivos que a montagem lê (a DFP e o FCA de 2010 a 2023 e o cadastro), a série
  do CDI e os gerados já guardados no repositório privado (`GUARDADAS`: a base, o resultado do estudo 1 e o alerta do
  v2), sem abrir o conteúdo.

O pedido de um exercício fora de 2010 a 2023 é recusado antes de abrir qualquer arquivo: `contas_2024.csv.gz` nunca é
aberto. As linhas da tabela das empresa-anos de exercício fora da janela ou de versão entregue depois de 31/12/2024
saem logo depois da leitura, antes de qualquer conta; as contas só ficam para as empresa-anos que sobram. Depois, o que
a leitura devolve é conferido de novo; se aparecer algo fora do lacre, recusa.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Any

import pandas as pd

from chiocca.base import RAIZ
from chiocca.laboratorio import procedencia
from chiocca.v2 import lacre, republicacoes

BASE = RAIZ / "data" / "base"
BRUTOS = RAIZ / "data" / "brutos" / "cvm"
CDI = RAIZ / "data" / "cdi_sgs4389.csv"
SINAIS_DO_ESTUDO_1 = RAIZ / "resultados" / "sinais_empresa_ano.csv"
ALERTAS_DO_V2 = RAIZ / "resultados" / "motor_v2_por_empresa_ano.csv"
PRIMEIRO_EXERCICIO = 2010
EXERCICIOS = range(PRIMEIRO_EXERCICIO, lacre.ULTIMO_EXERCICIO_LIBERADO + 1)
DATA_MAXIMA = lacre.DATA_REFERENCIA_MAXIMA.isoformat()  # 2024-12-31
# Os gerados que uma ficha pode ter como entrada (25/12/2026): o arquivo no ambiente e o da cópia guardada, pelo
# inventário, com o SHA-256 dela. O BR-EXP-001 registrou os arquivos brutos; as fichas novas, a base guardada.
GUARDADAS = {
    "base_empresa_ano": ("data/base/empresa_ano.csv", "resultados/base/2026-12-15/empresa_ano.csv"),
    **{f"base_contas_{a}": (f"data/base/contas_{a}.csv.gz", f"resultados/base/2026-12-15/contas_{a}.csv.gz")
       for a in EXERCICIOS},
    "sinais_do_estudo_1": ("resultados/sinais_empresa_ano.csv", "estudo-1/2026-12-15/sinais_empresa_ano.csv"),
    "alertas_do_v2": ("resultados/motor_v2_por_empresa_ano.csv",
                      "resultados/motor-v2/2026-12-25/motor_v2_por_empresa_ano.csv"),
}  # fmt: skip
JA_MEDIRAM_A_REPUBLICACAO_ANUAL = ("br_exp_002", "br_exp_003")
TIPOS_DA_TABELA = {"cd_cvm": str, "num_doc": str}  # como em sinais_amostra.main
TIPOS_DAS_CONTAS = {"cd_cvm": str, "cd_conta": str, "ds_conta": str}  # como em sinais_amostra.calcula


def confere_exercicios(valores: Iterable[Any]) -> None:
    fora = sorted({int(v) for v in valores} - set(EXERCICIOS))
    if fora:
        raise SystemExit(f"reserva_br: exercício fora de {EXERCICIOS.start} a {EXERCICIOS.stop - 1}: {fora[:5]}")


def confere_datas(datas: Iterable[Any]) -> None:
    fora = sorted({str(d)[:10] for d in datas if pd.notna(d) and str(d)[:10] > DATA_MAXIMA})
    if fora:
        raise SystemExit(f"reserva_br: {len(fora)} datas de entrega depois de {DATA_MAXIMA} no que foi lido")


def no_lacre(t: pd.DataFrame) -> pd.Series:
    """As linhas da tabela das empresa-anos dentro do lacre: o exercício de 2010 a 2023 e a versão entregue até
    31/12/2024 (sem versão entregue, nada da empresa-ano foi lido de documento)."""
    entregue = t.dt_receb.astype("string").str[:10]
    return t.exercicio.isin(list(EXERCICIOS)) & (entregue.isna() | (entregue <= DATA_MAXIMA))


def le_empresa_ano(base: Path = BASE) -> pd.DataFrame:
    """A tabela das empresa-anos da base, só dentro do lacre: as outras linhas saem logo depois da leitura."""
    t = pd.read_csv(base / "empresa_ano.csv", dtype=TIPOS_DA_TABELA)
    t = t[no_lacre(t)].reset_index(drop=True)
    confere_exercicios(t.exercicio)
    confere_datas(t.dt_receb)
    return t


def le_contas(ano: int, empresa_anos: pd.DataFrame, base: Path = BASE) -> pd.DataFrame:
    """As contas de um exercício, só das empresa-anos dadas (as da tabela lida por `le_empresa_ano`, do mesmo
    exercício). O exercício fora de 2010 a 2023 é recusado antes de abrir o arquivo; as linhas de outras empresa-anos
    saem logo depois da leitura."""
    confere_exercicios([ano])
    confere_exercicios(empresa_anos.exercicio)
    confere_datas(empresa_anos.dt_receb)
    if set(empresa_anos.exercicio.astype(int)) - {ano}:
        raise SystemExit(f"reserva_br: as empresa-anos pedidas não são todas do exercício {ano}")
    contas = pd.read_csv(base / f"contas_{ano}.csv.gz", dtype=TIPOS_DAS_CONTAS)
    chaves = pd.MultiIndex.from_frame(empresa_anos[["cd_cvm", "dt_refer"]].astype(str))
    dentro = pd.MultiIndex.from_frame(contas[["cd_cvm", "dt_refer"]].astype(str)).isin(chaves)
    return contas[dentro].reset_index(drop=True)


def le_sinais_do_estudo_1(caminho: Path = SINAIS_DO_ESTUDO_1) -> pd.DataFrame:
    """O resultado do estudo 1, só dos exercícios de 2010 a 2023 (as outras linhas saem logo depois da leitura); recusa
    se o arquivo não estiver no ambiente."""
    if not caminho.exists():
        raise SystemExit(f"reserva_br: falta {caminho.name} (o resultado do estudo 1); nada roda")
    # os valores exatamente como o estudo 1 os gravou: o leitor padrão do pandas pode mudar o último bit de um float
    t = pd.read_csv(caminho, dtype={"cd_cvm": str}, low_memory=False, float_precision="round_trip")
    t = t[t.exercicio.isin(list(EXERCICIOS))].reset_index(drop=True)
    confere_exercicios(t.exercicio)
    return t


def le_alertas_do_v2(caminho: Path = ALERTAS_DO_V2) -> pd.DataFrame:
    """O alerta do v2 congelado em cada empresa-ano, só dos exercícios de 2010 a 2023; recusa se o arquivo não estiver
    no ambiente."""
    if not caminho.exists():
        raise SystemExit(f"reserva_br: falta {caminho.name} (o alerta do v2 por empresa-ano); nada roda")
    t = pd.read_csv(caminho, dtype={"cd_cvm": str})
    t = t[t.exercicio.isin(list(EXERCICIOS))].reset_index(drop=True)
    confere_exercicios(t.exercicio)
    return t


def le_republicacoes(avaliadas: pd.DataFrame, base: Path = BASE) -> pd.DataFrame:
    """A DFP seguinte de cada empresa-ano dada (exercício, código da CVM e data de referência), com a situação dela, a
    republicação e o grupo, pela contagem versionada (`republicacoes.empresa_anos`). O exercício sem a DFP seguinte
    dentro do lacre é recusado antes de abrir qualquer arquivo. Gasta: só os experimentos de
    `JA_MEDIRAM_A_REPUBLICACAO_ANUAL` a chamam."""
    if fora := sorted({int(a) for a in avaliadas.exercicio} - set(republicacoes.EXERCICIOS)):
        raise SystemExit(f"reserva_br: exercício sem a DFP seguinte dentro do lacre: {fora[:5]}")
    return republicacoes.empresa_anos(avaliadas, le_empresa_ano(base), base)


def arquivo_da_entrada(entrada: str, brutos: Path = BRUTOS, cdi: Path = CDI) -> Path:
    """O arquivo de cada entrada da ficha: a DFP e o FCA de 2010 a 2023, o cadastro, a série do CDI e os gerados já
    guardados; recusa outro."""
    if entrada == "cdi_sgs4389":
        return cdi
    if entrada in GUARDADAS:
        return RAIZ / GUARDADAS[entrada][0]
    if entrada == "cad_cia_aberta":
        return brutos / "cad_cia_aberta.csv"
    prefixo, _, ano = entrada.partition("_")
    if prefixo not in ("dfp", "fca") or not ano.isdigit():
        raise SystemExit(f"reserva_br: entrada desconhecida {entrada!r}")
    confere_exercicios([int(ano)])
    return brutos / f"{prefixo}_cia_aberta_{ano}.zip"


def confere_entradas(entradas: Mapping[str, str], brutos: Path = BRUTOS, cdi: Path = CDI) -> list[str]:
    """Os SHA-256 dos arquivos locais contra os da ficha (sem abrir o conteúdo); a lista dos que não batem."""
    out = []
    for nome, esperado in entradas.items():
        caminho = arquivo_da_entrada(nome, brutos, cdi)
        if not caminho.exists():
            out.append(f"falta {caminho.name}")
        elif procedencia.sha256(caminho) != esperado:
            out.append(f"{caminho.name} não tem o SHA-256 da ficha")
    return out


def sha_da_base(base: Path = BASE, anos: Iterable[int] = EXERCICIOS) -> dict[str, str]:
    """O SHA-256 dos arquivos da base que o experimento lê, para o registro da execução."""
    nomes = ["empresa_ano.csv", *(f"contas_{a}.csv.gz" for a in anos)]
    return {n: procedencia.sha256(base / n) for n in nomes}
