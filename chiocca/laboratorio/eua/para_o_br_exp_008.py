"""As empresa-anos americanas do aprendizado do BR-EXP-008, o índice de pesos aprendidos (desenho aprovado por Roberto
em 25/12/2026): as não financeiras avaliadas dos exercícios de 2011 a 2016, com o desfecho do estudo dos EUA. Só
aprendizado: nada é medido aqui, e nada muda na confirmação dos EUA nem nos arquivos registrados.

As contas de t e de t−1 são as do mapa congelado do estudo (`chiocca.eua.mapa`), na versão pública no corte, mais o
estoque e o caixa, pelas tags do US-EXP-006. A taxa do ingrediente dos juros é a do juro implícito do estudo
(`taxa_media`). O ingrediente do caixa que não rende conta zero: o juro da época era quase zero, e o peso dele sai só
do Brasil.

Tudo pela reserva dos EUA (`chiocca.laboratorio.reserva`). A tabela do cálculo único vai até 2024; as linhas de 2017 em
diante saem logo depois da leitura, antes de qualquer conta. As empresa-anos, as positivas e as que têm o R2a, por
exercício, têm de ser as dos resultados já publicados (`publicado`); senão, nada sai daqui.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Iterable, Mapping, Sequence
from pathlib import Path
from typing import Any

import pandas as pd

from chiocca.base import RAIZ
from chiocca.eua import mapa
from chiocca.laboratorio import procedencia, reserva
from chiocca.laboratorio.brasil import indice_de_pesos as ip
from chiocca.laboratorio.eua import eua_03
from chiocca.laboratorio.eua import us_exp_005 as e5
from chiocca.laboratorio.eua import us_exp_006 as v1
from chiocca.laboratorio.eua import us_exp_006_v2 as e6

NF = e5.NF
EXERCICIOS = range(2011, 2017)
TRIMESTRES = tuple(t for t in reserva.TRIMESTRES if "2011q1" <= t <= "2017q2")  # o corte do último é 30/04/2017
ESTOQUES, CAIXA = v1.ESTOQUES, v1.CAIXA
TAGS = tuple(sorted(mapa.TAGS_DO_MAPA | {ESTOQUES, CAIXA}))
COLUNAS = list(dict.fromkeys([*e5.COLUNAS, "versao", "periodo", "data_anterior", "taxa_media", "alavancagem"]))
AMais = Callable[[ip.Contas, ip.Contas, float | None], Mapping[str, float]]
RESULTADOS = RAIZ / "docs" / "laboratorio" / "resultados"
POSITIVAS, COM_R2A = RESULTADOS / "PODER-ALERTA-v2.json", RESULTADOS / "US-EXP-006-v2.json"


def publicado(exercicios: Iterable[int] = EXERCICIOS) -> dict[str, dict[str, int]]:
    """Por exercício (os do aprendizado, salvo se forem pedidos outros): as empresa-anos e as positivas
    (PODER-ALERTA-v2) e as que têm o R2a (US-EXP-006 v2)."""
    pedidos = set(exercicios)
    p = json.loads(POSITIVAS.read_text(encoding="utf-8"))["efeitos_por_exercicio"]["celulas"]
    c = json.loads(COM_R2A.read_text(encoding="utf-8"))["cobertura"]["por_exercicio"]["celulas"]
    r2a = {x["exercicio"]: x["R2a"] for x in c}
    return {str(x["exercicio"]): {"empresa_anos": x["empresa_anos"], "positivas": x["positivas"],
                                  "r2a": r2a[x["exercicio"]]}
            for x in p if x["exercicio"] in pedidos}  # fmt: skip


def origem_da_tabela() -> Path:
    return procedencia.arquivo("tabela_eua").caminho


def do_aprendizado(t: pd.DataFrame) -> pd.DataFrame:
    """As avaliadas de 2011 a 2016, como nas medidas do estudo dos EUA, na ordem da companhia e do exercício."""
    s = e5.universo(t[t.exercicio.isin(list(EXERCICIOS))])
    return s.sort_values(["cd_cvm", "exercicio"], kind="stable").reset_index(drop=True)


def _contas(do_mapa: Mapping[Any, float], extras: Mapping[Any, float], data: str | None) -> dict[str, float | None]:
    c, _, _ = mapa.contas(do_mapa, data)

    def extra(tag: str) -> float | None:
        return None if data is None else eua_03._v(extras, tag, data, False)

    # o mapa do estudo não tem as aplicações financeiras: na descrição do sétimo item, só o caixa
    return {**c, "estoques": extra(ESTOQUES), "caixa_equivalentes": extra(CAIXA), "aplicacoes_financeiras": 0.0,
            "receitas_financeiras": None}  # fmt: skip


def calcula(s: pd.DataFrame, num: pd.DataFrame, a_mais: AMais | None = None) -> pd.DataFrame:
    """Uma linha por empresa-ano, na ordem de `s`: os seis ingredientes (NaN sem valor), o sétimo item, o que falta e se
    há o R2a. Com `a_mais` (o BR-EXP-009), também as colunas que ele tira das mesmas contas."""
    do_mapa, extras = mapa.valores_do_mapa(num), eua_03.valores_das_tags(num, {ESTOQUES, CAIXA})
    if fora := set(s.versao) - set(do_mapa):
        raise SystemExit(f"BR-EXP-008: {len(fora)} versão(ões) de 10-K sem nenhum número nos trimestres lidos")
    linhas = []
    for r in s.itertuples(index=False):
        vm, vx = do_mapa[str(r.versao)], extras.get(str(r.versao), {})
        c, c1 = _contas(vm, vx, eua_03._data(r.periodo)), _contas(vm, vx, eua_03._data(r.data_anterior))
        taxa = None if pd.isna(r.taxa_media) else float(str(r.taxa_media))
        x = ip.ingredientes(c, c1, taxa, com_caixa=False)
        linhas.append({
            "codigo": int(str(r.cd_cvm)), "exercicio": int(str(r.exercicio)),
            "alavancagem": float(str(r.alavancagem)), "com_a_medida": True, "acontecimento": bool(r.positiva),
            **(x or dict.fromkeys(ip.INGREDIENTES)), ip.SETIMO: ip.setimo(c, c1) if x else None,
            **{f"falta_{k}": v for k, v in ip.faltas(c, c1, taxa, com_caixa=False).items()},
            "tem_r2a": e6.r2a(c, c1) is not None, **(a_mais(c, c1, taxa) if a_mais else {}),
        })  # fmt: skip
    return pd.DataFrame(linhas).astype({k: float for k in (*ip.INGREDIENTES, ip.SETIMO)})


def le(com_desfecho: bool = True, a_mais: AMais | None = None, da_tabela: Sequence[str] = ()) -> pd.DataFrame:
    """A leitura inteira, só pela reserva, conferida com as contagens já publicadas. Sem `com_desfecho` (a conferência
    das contas, antes da ficha), a coluna do desfecho nem é lida. As colunas `da_tabela` do cálculo único saem como
    estão."""
    pedidas = list(dict.fromkeys([*COLUNAS, *da_tabela]))
    colunas = pedidas if com_desfecho else [c for c in pedidas if c not in reserva.COLUNAS_DO_DESFECHO]
    t = reserva.le_tabela(colunas, usa_desfecho=com_desfecho, caminho=origem_da_tabela())
    s = do_aprendizado(t if com_desfecho else t.assign(positiva=False))
    num = reserva.le_tags(TAGS, entregas=set(s.versao), escolhidos=TRIMESTRES)
    t = calcula(s, num, a_mais).assign(**{c: s[c].to_numpy() for c in da_tabela})
    contas = {"empresa_anos": t.com_a_medida, "positivas": t.acontecimento, "r2a": t.tem_r2a}
    if not com_desfecho:
        del contas["positivas"]
        t = t.drop(columns="acontecimento")
    feito = {str(a): {k: int(v[g.index].sum()) for k, v in contas.items()} for a, g in t.groupby("exercicio")}
    if feito != {a: {k: x[k] for k in contas} for a, x in publicado().items()}:
        raise SystemExit("BR-EXP-008: as empresa-anos americanas do aprendizado não são as já publicadas")
    return t
