"""O ensaio do programa da lista nos exercícios de 2018 a 2022 (pedido de Roberto de 28/12/2026, item 4b).

O programa que vai fazer as listas de 2026 a 2030 faz antes as de 2018 a 2022, que o BR-EXP-006 já fez por outro
caminho: lá, a base montada pelo produto e as tabelas do laboratório; aqui, só as cópias guardadas dos arquivos da CVM.
As companhias, os valores e as listas dos dois braços têm de sair iguais.

**Nenhuma correção é lida.** Do arquivo da ficha, só saem as colunas dos dois braços; as que vêm das correções
(`ja_teve` e a lista do histórico) nem são lidas. Todos os exercícios estão dentro do lacre de hoje.

**O que o ensaio não cobre,** porque só existe a partir de 2027: as cópias de perto do corte e a conferência de que uma
delas foi refeita depois dele. As cópias daqueles anos são de 2026, e quem entregou de novo depois do corte só tem a
versão da época no ENET. Isso está nos testes, com dados inventados.

    python -m chiocca.dois_bracos.ensaio --dados-brutos CLONE --privados CLONE

Grava o resultado público, só com contagens (`docs/dois_bracos_ensaio.json`), e a tabela por companhia em
`resultados/dois_bracos/`, que vai para o chiocca-dados-privados no mesmo dia.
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

from chiocca import base, cdi
from chiocca.dois_bracos import copias, lista, registro
from chiocca.v2 import dados_novos

EXERCICIOS = range(2018, 2023)  # a medida do BR-EXP-006
FICHA = "resultados/laboratorio/BR-EXP-006-v2/2026-12-26/BR-EXP-006-v2_empresa_anos.csv"  # no chiocca-dados-privados
FICHA_SHA256 = "3467f2cb900b2e7cdfa176c3dcc68a11abe3cb04528db03858408dbda561ca90"
CHAVE = ["cd_cvm", "dt_refer"]
COLUNAS_DA_FICHA = ("exercicio", *CHAVE, "alavancagem", *lista.BRACOS, *(f"alerta_{b}" for b in lista.BRACOS))
RESULTADO = base.RAIZ / "docs" / "dois_bracos_ensaio.json"
POR_COMPANHIA = lista.SAIDA / "ensaio_2018_2022.csv"
TOLERANCIA = 1e-6  # a sexta casa, a última do arquivo da lista


def le_a_ficha(caminho: Path, sha256: str) -> pd.DataFrame:
    """As colunas dos dois braços do arquivo do BR-EXP-006, com o SHA-256 dele; as outras não são lidas."""
    if copias.sha256(caminho) != sha256:
        raise SystemExit(f"dois braços: {caminho.name} não é o arquivo do BR-EXP-006")
    return pd.read_csv(caminho, usecols=list(COLUNAS_DA_FICHA), dtype={"cd_cvm": str})


def compara(minhas: pd.DataFrame, da_ficha: pd.DataFrame) -> dict[str, Any]:
    """Num exercício: as companhias, as duas listas e os valores do programa contra os da ficha, só em contagens."""
    a, b = minhas.set_index(CHAVE), da_ficha.set_index(CHAVE)
    comuns = a.index.intersection(b.index)
    mascara = dados_novos.mascara

    def diferentes(coluna: str) -> int | str:
        x, y = a.loc[comuns, coluna].astype(float), b.loc[comuns, coluna].astype(float)
        return mascara(int(((x.isna() != y.isna()) | ((x - y).abs() >= TOLERANCIA)).sum()))

    out: dict[str, Any] = {
        "avaliadas": {"no_programa": len(a), "na_ficha": len(b), "so_no_programa": mascara(len(a) - len(comuns)),
                      "so_na_ficha": mascara(len(b) - len(comuns))},
        "alavancagem": {"valores_diferentes": diferentes("alavancagem")},
    }  # fmt: skip
    for braco in lista.BRACOS:
        aqui, la = (set(d.index[d[c].astype(bool)]) for d, c in ((a, f"lista_{braco}"), (b, f"alerta_{braco}")))
        out[braco] = {"na_lista": len(aqui), "na_lista_da_ficha": len(la), "so_no_programa": mascara(len(aqui - la)),
                      "so_na_ficha": mascara(len(la - aqui)), "valores_diferentes": diferentes(braco)}  # fmt: skip
    difere = ("so_no_programa", "so_na_ficha", "valores_diferentes")
    return {"igual": not any(d[c] for d in out.values() for c in difere if c in d), **out}


def do_programa(exercicio: int, dados_brutos: Path, privados: Path, feito_em: date
                ) -> tuple[pd.DataFrame, list[tuple[str, str]]]:  # fmt: skip
    """As avaliadas e as duas listas pelo caminho da lista de verdade, com todas as cópias guardadas até hoje e a taxa
    do CDI registrada no projeto, que cobre esses anos."""
    guardadas = lista.as_guardadas(exercicio, dados_brutos, privados, feito_em)
    serie = (cdi.SNAPSHOT.relative_to(base.RAIZ).as_posix(), cdi.SNAPSHOT, copias.sha256(cdi.SNAPSHOT))
    _, avaliadas, entradas = lista.das_copias(exercicio, guardadas, dados_brutos, serie, feito_em, feito_em)
    return avaliadas, entradas


def do_pedido(pedido: tuple[int, Path, Path, date]) -> tuple[pd.DataFrame, list[tuple[str, str]]]:
    """`do_programa` com um argumento só, para rodar os exercícios em processos separados."""
    return do_programa(*pedido)


def main(argv: Sequence[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    p.add_argument("--dados-brutos", type=Path, required=True, help="um clone do ramo dados-brutos")
    p.add_argument("--privados", type=Path, required=True, help="um clone do chiocca-dados-privados")
    a = p.parse_args(argv)
    hoje, commit = date.today(), lista._commit_limpo()
    da_ficha = le_a_ficha(a.privados / FICHA, FICHA_SHA256)
    with ProcessPoolExecutor() as varios:
        feitas = list(varios.map(do_pedido, [(x, a.dados_brutos, a.privados, hoje) for x in EXERCICIOS]))
    por_exercicio = [
        {"exercicio": x, **compara(d, da_ficha[da_ficha.exercicio == x]), "entradas": [list(e) for e in entradas]}
        for x, (d, entradas) in zip(EXERCICIOS, feitas, strict=True)
    ]
    r = {
        "o_que_e": "o programa da lista dos dois braços nos exercícios de 2018 a 2022, contra as listas do BR-EXP-006; "
                   "nenhuma correção foi lida",
        "feito_em": hoje.isoformat(), "commit": commit, "python": registro.versao_do_python(),
        "ficha": {"arquivo": FICHA, "sha256": FICHA_SHA256, "colunas_lidas": list(COLUNAS_DA_FICHA)},
        "igual": all(x["igual"] for x in por_exercicio), "por_exercicio": por_exercicio,
    }  # fmt: skip
    RESULTADO.write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    todas = pd.concat([d for d, _ in feitas], ignore_index=True)
    entradas = list(dict.fromkeys(e for _, es in feitas for e in es))
    POR_COMPANHIA.parent.mkdir(parents=True, exist_ok=True)
    POR_COMPANHIA.write_bytes(lista.texto(todas, lista.cabecalho(commit, hoje, entradas, len(todas))))
    for x in por_exercicio:
        print(f"{x['exercicio']}: {'igual' if x['igual'] else 'DIFERENTE'}; avaliadas {x['avaliadas']['no_programa']}, "
              f"{x['demora']['na_lista']} na lista da demora e {x['indice']['na_lista']} na do índice")  # fmt: skip
    return 0 if r["igual"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
