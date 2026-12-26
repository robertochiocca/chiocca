"""Os saldos do balanço em cada trimestre, para as viradas do BR-EXP-007 (ficha aprovada por Roberto em 25/12/2026): as
contas do mapa congelado (`chiocca.variaveis.CONTAS`) no ITR, em reais, na versão que a CVM guarda (a última entregue),
com o dia da entrega dela. Quem usa decide se a versão já era pública na data que interessa.

Nenhum acontecimento, alerta ou sinal entra aqui. A leitura tem o lacre do produto: exercícios até 2023 e versões
entregues até 31/12/2024 (`chiocca.v2.tabelas_cvm`).
"""

from __future__ import annotations

import zipfile
from pathlib import Path

import pandas as pd

from chiocca import variaveis
from chiocca.v2 import tabelas_cvm

CONTAS = ("ativo_total", "caixa_equivalentes", "aplicacoes_financeiras", "contas_a_receber", "fornecedores",
          "emprestimos_cp", "emprestimos_lp")  # fmt: skip
ESCALAS = {"MIL": 1000.0, "UNIDADE": 1.0}
CHAVE = ["cd_cvm", "dt_refer", "conta"]


def _do_balanco(z: zipfile.ZipFile, ano: int, demonstracao: str, tipo: str) -> pd.DataFrame:
    """As contas pedidas de um lado do balanço, uma linha por documento e conta. A mesma conta com dois valores fica
    fora, como na contagem dos dados novos."""
    nomes = {variaveis.CONTAS[c][1]: c for c in CONTAS if variaveis.CONTAS[c][0] == demonstracao}
    t = tabelas_cvm.tabela(z, "itr", ano, f"itr_cia_aberta_{demonstracao}_{tipo}_{ano}.csv")
    t = t[t.CD_CONTA.isin(list(nomes)) & (t.ORDEM_EXERC == variaveis.ULTIMO)]
    escala = t.ESCALA_MOEDA.map(ESCALAS)
    if escala.isna().any():
        raise ValueError(f"itr {ano} {demonstracao}: escala desconhecida")
    out = pd.DataFrame({"cd_cvm": t.CD_CVM.str.strip().str.lstrip("0"), "dt_refer": t.DT_REFER,
                        "conta": t.CD_CONTA.map(nomes), "valor": pd.to_numeric(t.VL_CONTA) * escala})  # fmt: skip
    out = out.drop_duplicates()
    return out[out.groupby(CHAVE).valor.transform("size") == 1]


def le_saldos(ano: int, pasta: Path) -> pd.DataFrame:
    """Uma linha por ITR do ano e tipo ("con" ou "ind"): o dia da entrega da versão guardada e as contas, com a que
    falta ausente."""
    with zipfile.ZipFile(tabelas_cvm.arquivo("itr", ano, pasta)) as z:
        idx = tabelas_cvm.indice(z, "itr", ano)
        receb = idx.assign(cd_cvm=idx.CD_CVM.str.strip().str.lstrip("0")).groupby(["cd_cvm", "DT_REFER"]).receb.max()
        partes = []
        for tipo in ("con", "ind"):
            linhas = pd.concat([_do_balanco(z, ano, dem, tipo) for dem in ("BPA", "BPP")])
            largas = linhas.pivot(index=["cd_cvm", "dt_refer"], columns="conta", values="valor")
            partes.append(largas.reindex(columns=list(CONTAS)).reset_index().assign(tipo=tipo))
    t = pd.concat(partes, ignore_index=True)
    t = t.join(receb.rename("receb"), on=["cd_cvm", "dt_refer"])
    return t[["cd_cvm", "dt_refer", "tipo", "receb", *CONTAS]]
