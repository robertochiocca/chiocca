"""Quantas companhias do setor financeiro o v1 avalia como não financeiras, e quantos lugares elas ocupam nas listas
(pedido de Roberto de 01/01/2027, item 3). O grupo é o de `setor_financeiro`.

- **De 2010 a 2023:** quantas são, em cada exercício, entre as não financeiras avaliadas. Sai da base e do resultado do
  estudo 1, lidos pela reserva do laboratório do Brasil; do resultado, só as colunas que dizem quem foi avaliado.
- **De 2018 a 2022:** quantas são entre as avaliadas, e quantos lugares ocupam na lista do índice, na da demora e na da
  regra boba, a das maiores alavancagens. As duas primeiras saem do programa da lista de verdade, como no ensaio, e têm
  de ser iguais às dele, companhia por companhia. A terceira é a que a leitura monta (`medida_unica.listas`).

**Nenhuma correção é lida.** A lista do histórico de republicações, que vem delas, fica fora. O setor é o que o programa
da lista lê no corte, e tem de ser o da base.

    python -m chiocca.dois_bracos.contagem_do_setor --dados-brutos CLONE --privados CLONE

Grava só contagens, com a máscara, em `docs/dois_bracos_setor_financeiro.json`. Nenhuma tabela por companhia é gravada:
as que ele lê já estão guardadas.
"""

from __future__ import annotations

import argparse
import json
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from pathlib import Path
from typing import Any

import pandas as pd

from chiocca import base, sinais_amostra
from chiocca.dois_bracos import copias, ensaio, lista, registro
from chiocca.dois_bracos.setor_financeiro import COLUNA, SETORES, e_do_setor, sem_a_holding
from chiocca.laboratorio import reserva_br
from chiocca.laboratorio.brasil import medida_unica as mu
from chiocca.v2.dados_novos import mascara, mascara_da_serie

RESULTADO = base.RAIZ / "docs" / "dois_bracos_setor_financeiro.json"
CHAVE = ["exercicio", "cd_cvm", "dt_refer"]
DO_ESTUDO_1 = (*CHAVE, "amostra", "avaliada")
DO_ENSAIO = "resultados/dois-bracos/2026-12-29/ensaio_2018_2022.csv"  # no chiocca-dados-privados
DO_ENSAIO_SHA256 = "80901fcbac4b5172926b1ae8c0cc6f2e3866f46556124a7a83228ff54c3d65b6"


def _para(texto: str) -> SystemExit:
    return SystemExit(f"setor financeiro: {texto}")


# ---- as contagens ----


def _do_setor(t: pd.DataFrame) -> pd.Series:
    return t.setor.map(e_do_setor, na_action=None).astype(bool)


def por_exercicio(t: pd.DataFrame) -> list[dict[str, Any]]:
    """Em cada exercício, as avaliadas e as do setor."""
    todas, do_setor = (d.groupby("exercicio").size() for d in (t, t[_do_setor(t)]))
    contadas = mascara_da_serie({str(a): int(do_setor.get(a, 0)) for a in todas.index})
    return [{"exercicio": int(str(a)), "avaliadas": int(n), COLUNA: contadas[str(a)]} for a, n in todas.items()]


def por_setor(t: pd.DataFrame) -> dict[str, int | str]:
    """As do grupo, por setor da CVM, com a holding no das companhias dela."""
    nomes = t.setor[_do_setor(t)].map(sem_a_holding)
    return mascara_da_serie({s: int((nomes == s).sum()) for s in SETORES})


def nas_listas(a: pd.DataFrame) -> dict[str, Any]:
    """Das avaliadas com as listas dos dois braços: quantas são do setor e quantos lugares elas ocupam em cada lista."""
    u = a.assign(codigo=a.cd_cvm.astype(int))
    do_setor = _do_setor(u)
    boba = pd.Series(mu.listas(u, lista.PLANO, (mu.BOBA,))[mu.BOBA], index=u.index)
    listas = {lista.INDICE: u.lista_indice.astype(bool), lista.DEMORA: u.lista_demora.astype(bool), mu.BOBA: boba}
    linhas = por_exercicio(u)
    for r, x in listas.items():
        anos = mascara_da_serie({str(e["exercicio"]): int((x & do_setor & (u.exercicio == e["exercicio"])).sum())
                                 for e in linhas})  # fmt: skip
        for e in linhas:
            lugares = int(x[u.exercicio == e["exercicio"]].sum())
            e[r] = {"lugares": lugares, COLUNA: anos[str(e["exercicio"])]}
    return {
        "avaliadas": len(u), COLUNA: mascara(int(do_setor.sum())),
        "por_lista": {r: {"lugares": int(x.sum()), COLUNA: mascara(int((x & do_setor).sum()))}
                      for r, x in listas.items()},
        "mediana_da_alavancagem": {COLUNA: round(float(u.alavancagem[do_setor].median()), 4),
                                   "das_outras": round(float(u.alavancagem[~do_setor].median()), 4)},
        "por_exercicio": linhas,
    }  # fmt: skip


# ---- o que é lido, só por leitores com o lacre ----


def do_estudo_1() -> pd.DataFrame:
    """As não financeiras que o v1 avaliou de 2010 a 2023, com o setor da base."""
    s = reserva_br.le_sinais_do_estudo_1()[list(DO_ESTUDO_1)]
    setores = reserva_br.le_empresa_ano()[[*CHAVE, "setor"]]
    t = s.merge(setores, on=CHAVE, how="left", validate="one_to_one")
    return t[(t.amostra == sinais_amostra.AMOSTRA_NF) & t.avaliada.astype(bool)].reset_index(drop=True)


def do_programa_da_lista(dados_brutos: Path, privados: Path, hoje: date) -> pd.DataFrame:
    """As avaliadas de 2018 a 2022 com as listas dos dois braços, pelo caminho do ensaio; se não forem as da tabela
    guardada dele, para."""
    guardada = privados / DO_ENSAIO
    if copias.sha256(guardada) != DO_ENSAIO_SHA256:
        raise _para(f"{guardada.name} não é a tabela do ensaio")
    with ProcessPoolExecutor() as varios:
        pedidos = [(x, dados_brutos, privados, hoje) for x in ensaio.EXERCICIOS]
        a = pd.concat([d for d, _ in varios.map(ensaio.do_pedido, pedidos)], ignore_index=True)
    if not lista.le(lista.texto(a, [])).equals(lista.le(guardada.read_bytes())):
        raise _para("as listas não são as do ensaio")
    return a


def confere_o_setor(a: pd.DataFrame, da_base: pd.DataFrame) -> None:
    """As mesmas avaliadas nos mesmos exercícios, e cada uma com o setor que a base traz."""
    anos = da_base[da_base.exercicio.isin(a.exercicio.unique())]
    x, y = (d.set_index(CHAVE).setor.fillna("").sort_index() for d in (a, anos))
    if not x.equals(y):
        raise _para("as avaliadas do programa da lista, ou o setor de alguma, não são os da base")


def main(argv: Sequence[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    p.add_argument("--dados-brutos", type=Path, required=True, help="um clone do ramo dados-brutos")
    p.add_argument("--privados", type=Path, required=True, help="um clone do chiocca-dados-privados")
    a = p.parse_args(argv)
    hoje, commit = date.today(), lista._commit_limpo()
    t, listas = do_estudo_1(), do_programa_da_lista(a.dados_brutos, a.privados, hoje)
    confere_o_setor(listas, t)
    lidos = {"data/base/empresa_ano.csv": reserva_br.BASE / "empresa_ano.csv",
             "resultados/sinais_empresa_ano.csv": reserva_br.SINAIS_DO_ESTUDO_1,
             DO_ENSAIO: a.privados / DO_ENSAIO}  # fmt: skip
    r = {
        "o_que_e": "as companhias do setor financeiro que o v1 avalia como não financeiras no Brasil, e os lugares "
                   "delas nas listas de 2018 a 2022; nenhuma correção foi lida",
        "feito_em": hoje.isoformat(), "commit": commit, "python": registro.versao_do_python(),
        "entradas": {nome: copias.sha256(x) for nome, x in lidos.items()}, "setores": list(SETORES),
        "avaliadas": {
            "exercicios": [int(t.exercicio.min()), int(t.exercicio.max())], "empresa_anos": len(t),
            COLUNA: mascara(int(_do_setor(t).sum())), "companhias": int(t.cd_cvm.nunique()),
            "companhias_do_setor_financeiro": mascara(int(t.cd_cvm[_do_setor(t)].nunique())),
            "por_exercicio": por_exercicio(t), "por_setor": por_setor(t),
        },
        "listas": {"exercicios": [ensaio.EXERCICIOS[0], ensaio.EXERCICIOS[-1]], **nas_listas(listas)},
    }  # fmt: skip
    RESULTADO.write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: r[k] for k in ("avaliadas", "listas")}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
