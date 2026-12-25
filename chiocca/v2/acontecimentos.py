"""Os acontecimentos de cada empresa-ano, antes e depois da regra dos motivos (decisões de Roberto de 25/12/2026), e o
que se sabia dela até o corte. É a tabela que as fichas BR-EXP-006, BR-EXP-007 e BR-EXP-008 usam, sempre pela reserva
do laboratório, e a fonte das contagens públicas.

    python -m chiocca.v2.acontecimentos --privados CLONE   # conta e grava docs/acontecimentos_numeros.json

**Os acontecimentos** são os de docs/dados-novos.md: o "problema no documento" e o "trimestre reapresentado para menos".
Para o aprendizado do BR-EXP-008 entra também a queda na republicação anual, só dos exercícios de 2010 a 2016. A de 2018
a 2022 está gasta: dela só sai quem republicou o ano, para ficar fora da conta dos dois desfechos novos, e se a
companhia já tinha republicado antes; nunca o grupo.

**A regra dos motivos** (docs/regra-dos-motivos.md): a DFP entregue de novo só por forma deixa de contar no problema no
documento; o número corrigido só por norma ou política contábil nova deixa de contar no trimestre e na queda anual. As
DFPs reentregues dos exercícios de 2010 e 2011 não têm o motivo lido e continuam contando: elas só entram no histórico
de problemas. Se menos de 80% dos casos foram lidos, a DFP reentregue sai inteira, ou, nas correções, nada muda aqui e o
exercício de 2012 sai do aprendizado e da escolha.

**Até o corte** (as candidatas de conduta do BR-EXP-006): a demora, as versões novas, as quatro marcas e se a companhia
já tinha reapresentado um trimestre ou republicado um exercício, só com o que era público no dia.

Nenhum indicador das companhias entra aqui: do estudo 1 vem só a lista das empresa-anos avaliadas. Por companhia, nada é
gravado no repositório público.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from collections.abc import Iterable, Mapping
from datetime import date
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from chiocca import base
from chiocca.v2 import dados_novos, ipe, lacre, motivos, republicacoes

RAIZ = base.RAIZ
DESTINO = RAIZ / "docs" / "acontecimentos_numeros.json"
PUBLICADOS = dados_novos.DESTINO
PROBLEMA, TRIMESTRE, ANUAL = "problema_no_documento", "trimestre_para_menos", "queda_anual"
DESFECHOS = (PROBLEMA, TRIMESTRE, ANUAL)
ANTES = "_antes"
REENTREGUE = "dfp_reentregue"
PARTES = dados_novos.PARTES_DO_PROBLEMA
OCULTO = dados_novos.OCULTO
PERIODOS = {
    PROBLEMA: {"2010-2011": range(2010, 2012), "2012-2016": range(2012, 2017), "2017": range(2017, 2018),
               "2018-2022": range(2018, 2023)},
    TRIMESTRE: {"2011-2016": range(2011, 2017), "2017": range(2017, 2018), "2018-2022": range(2018, 2023)},
    ANUAL: {"2010-2016": range(2010, 2017)},
}  # fmt: skip


# ----------------------------------------------------------------------------------------------------------------------
# O que se sabia até o corte


def demora_e_reentregas(universo: pd.DataFrame, dfp: pd.DataFrame, itr: pd.DataFrame) -> pd.DataFrame:
    """Os dias entre o fim do exercício e a primeira entrega da DFP, e quantas versões novas dela e dos três ITRs do
    exercício saíram até o corte, sem contar a primeira de cada um."""

    def dias(t: pd.DataFrame) -> dict[tuple[str, str], list[str]]:
        ordenada = t.sort_values(["versao", "receb"])
        return {(str(c), str(d)): g.receb.tolist() for (c, d), g in ordenada.groupby(["cd_cvm", "dt_refer"])}

    d, i = dias(dfp), dias(itr)
    linhas = []
    for e in universo.itertuples():
        cd, fim, corte = str(e.cd_cvm), str(e.dt_refer), str(e.data_corte)
        da_dfp = d.get((cd, fim), [])
        documentos = [da_dfp, *(i.get((cd, t), []) for t in dados_novos.trimestres(fim))]
        demora = (date.fromisoformat(da_dfp[0]) - date.fromisoformat(fim)).days if da_dfp else np.nan
        linhas.append({"demora": demora, "reentregas": sum(r <= corte for rs in documentos for r in rs[1:])})
    return pd.DataFrame(linhas, index=universo.index)


def marcas(atraso: pd.Series, reentregas: pd.Series, troca: pd.Series, adiamento: pd.Series) -> pd.Series:
    """Quantas das quatro marcas valem até o corte: um atraso, alguma versão nova, a firma de auditoria trocada antes do
    rodízio e um aviso de adiamento."""
    return sum((s.astype(bool).astype(int) for s in (atraso, reentregas > 0, troca, adiamento)), start=0 * reentregas)


def quando_ficou_visivel(pares: pd.DataFrame, seguinte: pd.DataFrame) -> pd.DataFrame:
    """O dia em que cada trimestre reapresentado (de qualquer grupo) ficou visível: o da entrega da versão guardada do
    ITR do mesmo trimestre do ano seguinte."""
    entrega = seguinte.assign(mes=seguinte.dt_refer.str[:7]).groupby(["cd_cvm", "mes"]).receb.max()
    r = pares[pares.grupo.notna()]
    meses = [f"{int(d[:4]) + 1}{d[4:7]}" for d in r.dt_refer]
    visto = [str(entrega[(c, m)]) for c, m in zip(r.cd_cvm, meses, strict=True)]
    return pd.DataFrame({"cd_cvm": r.cd_cvm, "dt_refer": r.dt_refer, "visto_em": visto}).reset_index(drop=True)


def ja_tinha_republicado(universo: pd.DataFrame, republicou: pd.Series, vistos: pd.DataFrame) -> pd.Series:
    """A companhia já tinha republicado um exercício anterior, ou reapresentado um trimestre de um deles, pelo que era
    visível no corte. O próprio exercício nunca conta."""
    primeiro: dict[str, int] = {}
    for e in universo[republicou.to_numpy(bool)].itertuples():
        primeiro[str(e.cd_cvm)] = min(int(str(e.exercicio)), primeiro.get(str(e.cd_cvm), 9999))
    trimestres = {str(c): [(dados_novos.um_ano_depois(str(d)), str(v)) for d, v in zip(g.dt_refer, g.visto_em)]
                  for c, g in vistos.groupby("cd_cvm")}  # fmt: skip
    out = [
        primeiro.get(str(e.cd_cvm), 9999) < int(str(e.exercicio))
        or any(fim <= str(e.dt_refer) and v <= str(e.data_corte) for fim, v in trimestres.get(str(e.cd_cvm), ()))
        for e in universo.itertuples()
    ]
    return pd.Series(out, index=universo.index, dtype=bool)


# ----------------------------------------------------------------------------------------------------------------------
# A regra dos motivos


def _casos(t: pd.DataFrame, evento: str, anos: Iterable[int]) -> set[tuple[str, int]]:
    s = t[t[evento].astype(bool) & t.exercicio.isin(list(anos))]
    return {(str(c), int(a)) for c, a in zip(s.cd_cvm, s.exercicio, strict=True)}


def _contam(t: pd.DataFrame, evento: str, leituras: Mapping[str, tuple[pd.DataFrame, Iterable[int]]]) -> pd.Series:
    """O acontecimento sem os casos da classe que deixa de contar. Cada leitura tem de ser a dos casos da tabela."""
    conta = t[evento].astype(bool).copy()
    chave = pd.Series([(str(c), int(a)) for c, a in zip(t.cd_cvm, t.exercicio, strict=True)], index=t.index)
    for conjunto, (lidas, anos) in leituras.items():
        classes = {(str(c.cd_cvm), int(str(c.exercicio))): c.classe if isinstance(c.classe, str) else None
                   for c in motivos._por_caso(lidas).itertuples()}  # fmt: skip
        if set(classes) != _casos(t, evento, anos):
            raise ValueError(f"acontecimentos: a leitura de {conjunto} não é a dos casos da tabela")
        fora = {k for k, classe in classes.items() if not motivos.conta_como_acontecimento(classe)}
        conta &= ~(t.exercicio.isin(list(anos)) & chave.isin(fora))
    return conta


def com_os_motivos(
    t: pd.DataFrame, dfp: pd.DataFrame | None, correcoes: pd.DataFrame | None
) -> tuple[pd.DataFrame, dict[str, bool]]:
    """A tabela com cada acontecimento antes (com `ANTES` no nome) e depois da regra, e se cada leitura serve (os 80%).
    O acontecimento cuja leitura não foi dada só fica com a coluna de antes."""
    out = t.rename(columns={c: c + ANTES for c in (TRIMESTRE, ANUAL)})
    out[REENTREGUE + ANTES] = t[REENTREGUE].astype(bool)
    out[PROBLEMA + ANTES] = dados_novos.problema_no_documento({p: t[p].astype(bool) for p in PARTES})
    serve: dict[str, bool] = {}
    if dfp is not None:
        conta = _contam(t, REENTREGUE, {motivos.DFP: (dfp, motivos.EXERCICIOS_DA_DFP)})
        serve["dfp"] = bool(motivos.conta_dfp(dfp)["serve"])
        out[REENTREGUE] = conta if serve["dfp"] else pd.Series(False, index=t.index)
        out[PROBLEMA] = dados_novos.problema_no_documento({p: out[p].astype(bool) for p in PARTES})
    if correcoes is not None:
        serve["correcoes"] = bool(motivos.conta_correcoes(correcoes)["serve"])
        por = {c: (correcoes[correcoes.conjunto == c], anos) for c, anos in motivos.CORRECOES.items()}
        do_ano = _contam(t, ANUAL, {motivos.ANUAL: por[motivos.ANUAL]})
        dos_trimestres = (motivos.TRIMESTRE_ANTES, motivos.TRIMESTRE_DEPOIS)
        do_trimestre = _contam(t, TRIMESTRE, {c: por[c] for c in dos_trimestres})
        out[ANUAL] = do_ano if serve["correcoes"] else t[ANUAL].astype(bool)
        out[TRIMESTRE] = do_trimestre if serve["correcoes"] else t[TRIMESTRE].astype(bool)
    return out, serve


# ----------------------------------------------------------------------------------------------------------------------
# A tabela, das cópias guardadas


def arquivos_lidos(privados: Path, conduta: bool = True) -> dict[str, Path]:
    """As cópias que `monta` lê, pelo nome da entrada na ficha: a DFP, o ITR e o IPE, o cadastro e, só para a conduta, o
    FCA."""
    ultimo = lacre.ULTIMO_EXERCICIO_LIBERADO
    anos = {"dfp": range(2010, ultimo + 1), "itr": range(dados_novos.PRIMEIRO_ITR, ultimo + 1),
            "ipe": range(ipe.PRIMEIRO_ANO, ipe.ULTIMO_ANO + 1)}  # fmt: skip
    if conduta:
        anos["fca"] = range(2010, ultimo + 2)
    out = {f"copia_{k}_{a}": privados / dados_novos.COPIAS[k] / f"{k}_cia_aberta_{a}.zip" for k, x in anos.items()
           for a in x}  # fmt: skip
    return out | {"copia_cadastro": privados / dados_novos.COPIAS["cadastro"] / "cad_cia_aberta.csv"}


def do_ano(universo: pd.DataFrame, anual: pd.DataFrame) -> pd.DataFrame:
    """Da republicação anual, na ordem do universo: quem não republicou o ano, quem republicou (de qualquer grupo) e, só
    nos exercícios do aprendizado (de 2010 a 2016), a queda."""
    ano = universo[["cd_cvm", "exercicio", "dt_refer"]].merge(anual, on=["cd_cvm", "exercicio", "dt_refer"], how="left")
    visivel = ano.situacao.eq(base.OK)
    comparavel = visivel & ano.exercicio.isin(list(motivos.CORRECOES[motivos.ANUAL]))
    d = {"sem_anual": dados_novos.sem_a_anual(ano), "republicou": visivel & ano.grupo.notna(),
         "anual_comparavel": comparavel, ANUAL: comparavel & ano.grupo.eq(republicacoes.QUEDA)}  # fmt: skip
    return pd.DataFrame(d).set_axis(universo.index)


def monta(privados: Path, conduta: bool = True) -> pd.DataFrame:
    """Uma linha por empresa-ano avaliada de 2010 a 2022: os acontecimentos de antes da regra dos motivos e, com
    `conduta`, o que se sabia até o corte. Fica só na memória."""
    republicacoes.confere_entradas(republicacoes.entradas_guardadas())
    avaliadas, tabela = republicacoes.le_avaliadas(), republicacoes.le_empresa_ano()
    universo = avaliadas.merge(tabela, on=["exercicio", "cd_cvm", "dt_refer"], how="left")[dados_novos.UNIVERSO]
    universo = universo.astype({"cd_cvm": str}).reset_index(drop=True)
    pastas = {k: privados / v for k, v in dados_novos.COPIAS.items()}
    ultimo = lacre.ULTIMO_EXERCICIO_LIBERADO
    anos_do_itr = range(dados_novos.PRIMEIRO_ITR, ultimo + 1)

    itrs = dict(zip(anos_do_itr, dados_novos._todos(dados_novos.le_itr, anos_do_itr, pastas["itr"]), strict=True))
    pares = {a: dados_novos.compara_trimestres(itrs[a], itrs[a + 1]) for a in anos_do_itr if a < ultimo}
    itr = dados_novos.por_empresa_ano(universo, pd.concat(pares.values()))

    ano = do_ano(universo, republicacoes.empresa_anos(avaliadas, tabela).astype({"cd_cvm": str}))

    dfp_entregas = pd.concat(dados_novos._todos(dados_novos.le_entregas_da_dfp, range(2010, ultimo + 1), pastas["dfp"]))
    itr_entregas = pd.concat(dados_novos._todos(dados_novos.le_entregas_do_itr, anos_do_itr, pastas["itr"]))
    e = dados_novos.entregas_por_empresa_ano(
        universo, dfp_entregas, itr_entregas, dados_novos.le_registros(pastas["cadastro"])
    )
    avisos = pd.concat(
        dados_novos._todos(dados_novos.le_avisos, range(ipe.PRIMEIRO_ANO, ipe.ULTIMO_ANO + 1), pastas["ipe"])
    )

    def aviso(assunto: str, depois: bool = True) -> pd.Series:
        return dados_novos.na_janela(universo, avisos[avisos.assunto == assunto], depois)

    t = universo.assign(
        **{c: ano[c] for c in ("sem_anual", "anual_comparavel", ANUAL)}, com_o_trimestre=itr.trimestres_comparados > 0,
        **{TRIMESTRE: itr.grupo.eq(dados_novos.QUEDA)},
        **dados_novos.partes_do_problema(e, aviso("refazimento"), aviso("adiamento")),
    )  # fmt: skip
    if not conduta:
        return t
    trocas = dados_novos.trocas_de_firma(
        pd.concat(dados_novos._todos(dados_novos.le_fca, range(2010, ultimo + 2), pastas["fca"]))
    )
    cedo = dados_novos.na_janela(universo, trocas[trocas.antes_do_rodizio], depois=False)
    vistos = pd.concat([quando_ficou_visivel(p, itrs[a + 1]) for a, p in pares.items()], ignore_index=True)
    ate = demora_e_reentregas(universo, dfp_entregas, itr_entregas)
    adiou = aviso("adiamento", depois=False)
    return t.assign(
        **{c: ate[c] for c in ate}, atraso=e.atraso_ate_o_corte, troca_cedo=cedo, adiamento=adiou,
        marcas=marcas(e.atraso_ate_o_corte, ate.reentregas, cedo, adiou),
        ja_republicou=ja_tinha_republicado(universo, ano.republicou, vistos),
    )  # fmt: skip


def confere_com_os_publicados(t: pd.DataFrame) -> None:
    """Os acontecimentos de antes e o que se sabia até o corte são os já publicados em docs/dados_novos_numeros.json,
    conta por conta."""
    publicado = json.loads(PUBLICADOS.read_text(encoding="utf-8"))
    partes = {p: t[p + ANTES if p + ANTES in t else p].astype(bool) for p in PARTES}
    feito = dados_novos.desfechos_novos(t[dados_novos.UNIVERSO], t.com_o_trimestre, t[TRIMESTRE + ANTES], t.sem_anual,
                                        partes)  # fmt: skip
    if feito != publicado["desfechos_novos"]:
        raise SystemExit("acontecimentos: a contagem de antes não é a publicada em docs/dados_novos_numeros.json")
    if "marcas" not in t:
        return
    todas = pd.Series(True, index=t.index)
    for nome, marca in (("atraso", t.atraso), ("reentrega", t.reentregas > 0), ("aviso_de_adiamento", t.adiamento)):
        if dados_novos.resume(t[dados_novos.UNIVERSO], todas, marca) != publicado["ate_o_corte"][nome]:
            raise SystemExit(f"acontecimentos: a marca {nome} até o corte não é a publicada")


# ----------------------------------------------------------------------------------------------------------------------
# As contagens públicas


def depois_publico(antes: Mapping[str, int], depois: Mapping[str, int]) -> dict[str, int | str]:
    """A série de depois da regra. A de antes e o total já são públicos: o exercício em que a diferença mostraria de 1 a
    4 fica "oculto", com outro junto se ele pudesse ser deduzido."""
    if any(depois[k] > antes[k] for k in antes):
        raise ValueError("acontecimentos: a regra dos motivos deu mais acontecimentos do que antes")
    sairam = dados_novos.mascara_da_serie({k: antes[k] - depois[k] for k in antes})
    return {k: dados_novos.mascara(depois[k]) if isinstance(sairam[k], int) else OCULTO for k in antes}


def _com_a_medida(t: pd.DataFrame, nome: str) -> pd.DataFrame:
    """As empresa-anos em que dá para ver o acontecimento: nos dois desfechos novos, sem quem republicou o ano."""
    visivel = {PROBLEMA: t.sem_anual, TRIMESTRE: t.com_o_trimestre & t.sem_anual, ANUAL: t.anual_comparavel}[nome]
    return t[visivel.astype(bool)]


def _periodo(d: pd.DataFrame, nome: str) -> dict[str, Any]:
    n, a, k = len(d), int(d[nome + ANTES].sum()), int(d[nome].sum())
    visivel = not 0 < a - k < 5 and (k == 0 or k >= 5)
    return {
        "empresa_anos": n, "companhias": int(d.cd_cvm.nunique()), "antes": dados_novos.mascara(a),
        "acontecimentos": dados_novos.mascara(k) if not 0 < a - k < 5 else OCULTO,
        "sairam": dados_novos.mascara(a - k), "taxa": round(k / n, 4) if visivel and n else None,
        "menor_razao_que_o_teste_veria": dados_novos.menor_razao(n, k) if visivel else None,
    }  # fmt: skip


def conta_o_desfecho(t: pd.DataFrame, nome: str) -> dict[str, Any]:
    """As empresa-anos com a medida e os acontecimentos, antes e depois da regra, em cada período e exercício."""
    d = _com_a_medida(t, nome)
    serie: dict[str, int | str] = {}
    cobertura: dict[str, int] = {}
    for anos in PERIODOS[nome].values():
        do_ano = {a: d[d.exercicio == a] for a in anos}
        cobertura |= {str(a): len(g) for a, g in do_ano.items()}
        serie |= depois_publico({str(a): int(g[nome + ANTES].sum()) for a, g in do_ano.items()},
                                {str(a): int(g[nome].sum()) for a, g in do_ano.items()})  # fmt: skip
    return {"empresa_anos_por_exercicio": cobertura, "acontecimentos_por_exercicio": serie,
            "periodos": {p: _periodo(d[d.exercicio.isin(list(anos))], nome)
                         for p, anos in PERIODOS[nome].items()}}  # fmt: skip


def _sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def tabela(privados: Path, leituras: Mapping[str, Path], conduta: bool = True) -> tuple[pd.DataFrame, dict[str, bool]]:
    """A tabela com as leituras dos motivos dadas ("dfp", "correcoes" ou as duas), já conferida com os números
    publicados, e se cada leitura serve (os 80%)."""
    lidas = {q: motivos.le_leituras(p) for q, p in leituras.items()}
    t, serve = com_os_motivos(monta(privados, conduta), lidas.get("dfp"), lidas.get("correcoes"))
    confere_com_os_publicados(t)
    return t, serve


def conta(privados: Path) -> dict[str, Any]:
    """As contagens públicas, com as leituras que já existem no privado, e o SHA-256 de cada arquivo lido."""
    leituras = {q: p for q in motivos.LEITURAS_DE if (p := motivos.tabela_das_leituras(privados, q))}
    conduta = "correcoes" in leituras  # o que se sabia até o corte é sinal: só depois de todas as leituras (item 2c)
    t, serve = tabela(privados, leituras, conduta)
    return {
        "o_que_e": "os acontecimentos das fichas BR-EXP-006, BR-EXP-007 e BR-EXP-008 antes e depois da regra dos "
        "motivos (docs/regra-dos-motivos.md); nenhum indicador das companhias entra na conta",
        "gerado_por": "python -m chiocca.v2.acontecimentos",
        "leituras": {q: {"arquivo": p.relative_to(privados).as_posix(), "sha256": _sha256(p), "serve": serve[q]}
                     for q, p in leituras.items()},
        "arquivos": {n: _sha256(p) for n, p in arquivos_lidos(privados, conduta).items()},
        **{n: conta_o_desfecho(t, n) for n in DESFECHOS if n in t},
    }  # fmt: skip


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("--privados", type=Path, required=True)
    a = ap.parse_args(argv)
    d = conta(a.privados)
    DESTINO.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"gravado: {DESTINO.relative_to(RAIZ)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
