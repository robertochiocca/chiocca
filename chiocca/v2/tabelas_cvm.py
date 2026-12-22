"""Leitor versionado das tabelas dos dados abertos da CVM, com o lacre do produto (achado BR-17, decisão de Roberto de
14/12/2026).

Regra de procedimento: nenhum script, nem de rascunho, lê uma tabela da CVM com versão fora de um leitor versionado que
descarte as linhas entregues depois de 31/12/2024 logo depois de ler, antes de qualquer conta. Toda exploração passa
pelos leitores versionados. Este é o leitor das tabelas dos zips da CVM (DFP, ITR, FRE, FCA e IPE):

- `tabela` lê uma tabela de um zip e, logo depois de ler, descarta as linhas de documento entregue depois de
  `lacre.DATA_REFERENCIA_MAXIMA`, pela data de recebimento (DT_RECEB) no índice do mesmo zip. A linha se liga ao índice
  pelo ID_Documento ou, nas tabelas que não o têm (as demonstrações da DFP e do ITR), pelo CNPJ, pela data de
  referência e pela versão; a linha que não se liga ao índice também sai, e a tabela que não tem como se ligar é
  recusada. Nenhuma conta é feita antes do descarte, e nada das linhas descartadas sai daqui.
- `indice` devolve o índice do zip com as datas de entrega de todas as versões: só metadados (quando e qual versão foi
  entregue, sem nenhum valor), como a tabela `versoes` do armazém (decisão de 07/11/2026).
- `cabecalho` devolve só os nomes das colunas de uma tabela.

O arquivo de exercício lacrado é recusado antes de abrir: a DFP e o ITR até o exercício de 2023; o FRE até o formulário
de 2024, que traz o exercício de 2023 (a convenção do leitor do FRE, `chiocca.v2.leitor.formulario`); o FCA e o IPE até
o ano da data máxima (2024), com as entregas até ela.
"""

from __future__ import annotations

import csv
import io
import zipfile
from pathlib import Path

import pandas as pd

from chiocca import base
from chiocca.v2 import lacre

DATA_MAXIMA = lacre.DATA_REFERENCIA_MAXIMA.isoformat()
ULTIMO_ANO_DO_ARQUIVO = {
    "dfp": lacre.ULTIMO_EXERCICIO_LIBERADO,
    "itr": lacre.ULTIMO_EXERCICIO_LIBERADO,
    "fre": lacre.ULTIMO_EXERCICIO_LIBERADO + 1,  # o formulário do ano E + 1 traz o exercício E
    "fca": lacre.DATA_REFERENCIA_MAXIMA.year,
    "ipe": lacre.DATA_REFERENCIA_MAXIMA.year,
}
CHAVE_DO_DOCUMENTO = "ID_Documento"
CHAVE_DA_DEMONSTRACAO = ("CNPJ_CIA", "DT_REFER", "VERSAO")


class ArquivoLacrado(ValueError):
    """Pedido de um zip de exercício lacrado ou de um conjunto desconhecido: recusado antes de abrir."""


def garantir_ano(prefixo: str, ano: int) -> int:
    if prefixo not in ULTIMO_ANO_DO_ARQUIVO:
        raise ArquivoLacrado(f"conjunto {prefixo!r} desconhecido: o leitor só abre {sorted(ULTIMO_ANO_DO_ARQUIVO)}")
    if int(ano) > ULTIMO_ANO_DO_ARQUIVO[prefixo]:
        raise ArquivoLacrado(f"{prefixo}_cia_aberta_{ano}.zip está lacrado: o último liberado é o de "
                             f"{ULTIMO_ANO_DO_ARQUIVO[prefixo]}")  # fmt: skip
    return int(ano)


def arquivo(prefixo: str, ano: int, brutos: Path | None = None) -> Path:
    """O caminho do zip, só se o ano estiver liberado."""
    return (brutos or base.BRUTOS) / f"{prefixo}_cia_aberta_{garantir_ano(prefixo, ano)}.zip"


def _membro(prefixo: str, ano: int, nome: str) -> str:
    garantir_ano(prefixo, ano)
    if not (nome.startswith(f"{prefixo}_cia_aberta_") and nome.endswith(f"_{ano}.csv")):
        raise ArquivoLacrado(f"{nome} não é uma tabela de {prefixo}_cia_aberta_{ano}.zip")
    return nome


def _le(z: zipfile.ZipFile, nome: str) -> pd.DataFrame:
    # Sem tratamento de aspas, como no leitor do FRE: aspas soltas dentro dos campos quebrariam a leitura.
    return pd.read_csv(io.StringIO(z.read(nome).decode("latin1")), sep=";", dtype=str, quoting=csv.QUOTE_NONE,
                       keep_default_na=False)  # fmt: skip


def cabecalho(z: zipfile.ZipFile, prefixo: str, ano: int, nome: str) -> list[str]:
    """Só os nomes das colunas (a primeira linha), sem nenhuma linha de dados."""
    with z.open(_membro(prefixo, ano, nome)) as f:
        return f.readline().decode("latin1").rstrip("\r\n").split(";")


def indice(z: zipfile.ZipFile, prefixo: str, ano: int) -> pd.DataFrame:
    """O índice do zip, com `versao` (inteiro), `receb` (AAAA-MM-DD) e `entregue_ate_a_data`: metadados de todas as
    versões, sem nenhum valor das tabelas."""
    idx = _le(z, _membro(prefixo, ano, f"{prefixo}_cia_aberta_{ano}.csv"))
    idx["versao"] = pd.to_numeric(idx["VERSAO"]).astype(int)
    idx["receb"] = idx["DT_RECEB"].str[:10]
    idx["entregue_ate_a_data"] = idx["receb"] <= DATA_MAXIMA
    return idx


def _chave(t: pd.DataFrame, colunas: tuple[str, ...]) -> pd.Series:
    partes = [t[c].astype(str).str.strip() for c in colunas]
    out = partes[0]
    for p in partes[1:]:
        out = out + "|" + p
    return out


def tabela(z: zipfile.ZipFile, prefixo: str, ano: int, nome: str) -> pd.DataFrame:
    """A tabela `nome` do zip, só com as linhas de documento entregue até a data máxima: as outras são descartadas logo
    depois de ler, antes de qualquer conta."""
    nome = _membro(prefixo, ano, nome)
    if nome == f"{prefixo}_cia_aberta_{ano}.csv":
        raise ArquivoLacrado("o índice é lido por `indice`")
    idx = indice(z, prefixo, ano)
    t = _le(z, nome)
    if CHAVE_DO_DOCUMENTO in t.columns:
        ultima = idx.groupby("ID_DOC")["receb"].max()
        validos = set(ultima.index[ultima <= DATA_MAXIMA])
        t = t[t[CHAVE_DO_DOCUMENTO].astype(str).str.strip().isin(validos)]
    elif all(c in t.columns for c in CHAVE_DA_DEMONSTRACAO):
        ultima = idx.groupby(_chave(idx, CHAVE_DA_DEMONSTRACAO))["receb"].max()
        validos = set(ultima.index[ultima <= DATA_MAXIMA])
        t = t[_chave(t, CHAVE_DA_DEMONSTRACAO).isin(validos)]
    else:
        raise ArquivoLacrado(f"{nome} não tem {CHAVE_DO_DOCUMENTO} nem {', '.join(CHAVE_DA_DEMONSTRACAO)}: sem a data "
                             "de entrega de cada linha, a tabela é recusada")  # fmt: skip
    return t.reset_index(drop=True)
