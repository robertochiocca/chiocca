"""Busca no ENET das versões que faltam no armazém (Fase C2): comando separado, nunca dentro de uma consulta.

Uma consulta numa data de referência pode precisar de uma versão de DFP que não está no armazém: a versão da data não
é a última (os dados abertos só trazem a última) e o consolidado dela não está no cache do ENET. A consulta não baixa
nada: devolve `versao_pendente_enet` (pergunta 9 do plano). Este comando é o caminho para buscar:

1. `pendentes`: roda o `como_era` do motor v1 sobre o armazém na data e lista as versões pendentes;
2. `buscar`: com as mesmas regras do lacre (só exercícios liberados e só versões entregues até a data máxima), passa
   cada versão pelo download guardado do ENET (`chiocca.enet_guardado`, mudança c do mapa dos arquivos, decisão de
   Roberto de 15/12/2026): a tabela consolidada (leitor congelado do estudo 1, só consolidado, emenda 8) e a escala da
   página são guardadas no `dados-brutos` no mesmo dia, antes do uso, e só depois copiadas para `data/cache/enet`,
   com o SHA-256 conferido; uma versão já guardada não é baixada de novo, só copiada. Com `--so-guardadas`, nada é
   baixado: só as guardadas são copiadas, e as que faltam são contadas (o job manual do BR-03);
3. remonta o armazém (`chiocca.v2.armazem.montar`), que copia as versões novas.

Uso: python -m chiocca.v2.buscar_enet AAAA-MM-DD [exercicio ...] --dados-brutos PASTA [--so-guardadas]
     python -m chiocca.v2.buscar_enet AAAA-MM-DD [exercicio ...] --listar
     sem exercícios, todos os liberados; com --listar, só lista, sem rede e sem o `dados-brutos`.
"""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path
from typing import Any

import pandas as pd

from chiocca import base, enet_guardado
from chiocca.cvm import Fontes
from chiocca.enet_guardado import escala_da_pagina  # noqa: F401  (a escala da página mora no download guardado)
from chiocca.v2 import armazem
from chiocca.v2.lacre import (
    DATA_REFERENCIA_MAXIMA,
    ULTIMO_EXERCICIO_LIBERADO,
    garantir_data_referencia,
    garantir_liberado,
)

COLUNAS = ["cd_cvm", "exercicio", "dt_refer", "versao", "num_doc", "dt_receb"]


def pendentes(
    fontes: armazem.FontesArmazem, data_referencia: date | str, exercicios: range | list[int]
) -> pd.DataFrame:
    """Versões que o motor v1 precisaria na data e que não estão no armazém (só consolidado, rota do ENET)."""
    d = garantir_data_referencia(data_referencia)
    linhas: list[dict[str, Any]] = []
    for ano in exercicios:
        garantir_liberado(ano)
        idx = fontes.indice_dfp(ano)
        for p in idx[["cd_cvm", "DT_REFER"]].drop_duplicates().itertuples(index=False):
            leitura = base.como_era(fontes, p.cd_cvm, ano, corte=d, dt_refer=p.DT_REFER)  # type: ignore[arg-type]
            if leitura.status == base.PENDENTE_ENET:
                linhas.append({"cd_cvm": leitura.cd_cvm, "exercicio": ano, "dt_refer": leitura.dt_refer,
                               "versao": leitura.versao, "num_doc": leitura.num_doc,
                               "dt_receb": leitura.dt_receb})  # fmt: skip
    return pd.DataFrame(linhas, columns=COLUNAS)


def buscar(
    lista: pd.DataFrame,
    dados_brutos: Path,
    cache: Path = base.CACHE_ENET,
    raiz: Path = enet_guardado.RAIZ,
    so_guardadas: bool = False,
    **kw: Any,
) -> pd.DataFrame:
    """Passa cada versão pendente pelo download guardado e a copia para o cache. Devolve a lista com o resultado de cada
    uma: `baixado` (guardada agora), `ja_guardado`, `nao_guardado` (com `so_guardadas`) ou `falha: ...`."""
    for r in lista.itertuples(index=False):
        garantir_liberado(int(r.exercicio))
        if pd.to_datetime(r.dt_receb).date() > DATA_REFERENCIA_MAXIMA:
            raise ValueError(f"versão entregue depois de {DATA_REFERENCIA_MAXIMA}: só metadados ({r.num_doc})")
    pedidos = [(str(r.num_doc), int(r.versao)) for r in lista.itertuples(index=False)]
    antes = set(enet_guardado.tabelas_guardadas(dados_brutos))
    res = enet_guardado.guarda_tabelas(pedidos, dados_brutos, raiz, cache=cache, so_guardadas=so_guardadas,
                                       com_escala=True, **kw)  # fmt: skip
    falhas = {f["num_doc"]: f["erro"] for f in res["falhas"]}
    faltam = {f["num_doc"] for f in res["nao_guardadas"]}
    resultados = ["ja_guardado" if n in antes else "nao_guardado" if n in faltam
                  else f"falha: {falhas[n]}" if n in falhas else "baixado" for n, _ in pedidos]  # fmt: skip
    return lista.assign(resultado=resultados)


def main(argv: list[str]) -> pd.DataFrame:
    listar, so_guardadas = "--listar" in argv, "--so-guardadas" in argv
    args = [a for a in argv if a not in ("--listar", "--so-guardadas")]
    dados_brutos: Path | None = None
    if "--dados-brutos" in args:
        k = args.index("--dados-brutos")
        if k + 1 >= len(args):
            raise SystemExit(__doc__)
        dados_brutos = Path(args[k + 1])
        del args[k : k + 2]
    if not args:
        raise SystemExit(__doc__)
    if not listar and dados_brutos is None:
        raise SystemExit("a busca guarda no dados-brutos antes do uso: passe --dados-brutos PASTA (ou --listar)")
    anos = [int(a) for a in args[1:]] or list(range(armazem.PRIMEIRO_EXERCICIO, ULTIMO_EXERCICIO_LIBERADO + 1))
    lista = pendentes(armazem.FontesArmazem(), args[0], anos)
    print(lista.to_string(index=False) if not lista.empty else "nenhuma versão pendente", flush=True)
    if listar or lista.empty or dados_brutos is None:
        return lista
    r = buscar(lista, dados_brutos, so_guardadas=so_guardadas)
    print(r[["num_doc", "resultado"]].to_string(index=False), flush=True)
    if r.resultado.isin(["baixado", "ja_guardado"]).any():
        armazem.montar(Fontes(base.BRUTOS, base.CACHE_ENET))
        print("armazém remontado", flush=True)
    if (r.resultado == "nao_guardado").any():
        raise SystemExit(f"{int((r.resultado == 'nao_guardado').sum())} versões não guardadas no dados-brutos")
    return r


if __name__ == "__main__":
    main(sys.argv[1:])
