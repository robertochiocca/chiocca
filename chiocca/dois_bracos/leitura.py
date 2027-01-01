"""O programa da leitura dos dois braços do Brasil (rascunho do pré-registro, seções 5 a 7, 10 e 11).

São duas leituras: a primeira, depois de 30/04/2030, com as listas de 2026 a 2028; a segunda, depois de 30/04/2032, com
as de 2026 a 2030. Cada uma tem três passos, nesta ordem, e o segundo é enviado ao repositório antes do terceiro:

1. `casos`: refaz as listas com os arquivos guardados e só segue se o SHA-256 de cada uma for o registrado. Delas, só
   fica quem são as avaliadas. Acha as correções para menos, do ano ou de um trimestre, e grava os documentos cujas
   notas o agente lê, para tirar as que são só norma nova;
2. `registrar`: confere a leitura das notas pela regra dos motivos e grava em público o SHA-256 dela e as contagens;
3. `medir`: só com os motivos registrados num commit, cruza as correções com as listas, uma vez só.

**A correção** (seção 5) é a do BR-EXP-008: na DFP do exercício seguinte, ou no ITR do mesmo trimestre do ano seguinte,
o lucro ou o patrimônio deste ano aparece menor, com diferença acima de R$ 1.000 e de 1% do ativo. Cada documento vale
na versão pública no corte, achada entre as cópias guardadas (`copias`): a deste ano, no corte dele; a do ano seguinte,
no corte seguinte. A DFP de um exercício com lista sai das mesmas cópias que a lista usou: o que a CVM mudar depois nas
datas de entrega não troca a versão. O trimestre cuja versão do corte se perdeu não é comparado. Quem não deixa ver nem
a do ano nem a de um trimestre sai da conta, e o lugar na lista continua gasto.

**O histórico de republicações** só é montado aqui, com as DFPs desde 2010 e os ITRs desde 2011. Conta qualquer correção
anterior da companhia, para mais ou para menos, tenha ela sido avaliada ou não naquele ano. Antes de 2026, dos ITRs só
há a última versão que a CVM mantinha quando a primeira cópia foi guardada.

**A conta** é a de `medida_unica`, sem mudar nenhuma linha, com os cortes do texto. Os nomes são os três da seção 6.

    python -m chiocca.dois_bracos.leitura primeira casos --dados-brutos CLONE --privados CLONE [--perdidas ARQUIVO]
    python -m chiocca.enet_guardado documentos NOTAS --dados-brutos CLONE --privados CLONE
    python -m chiocca.dois_bracos.leitura primeira registrar --escolhas CSV --dados-brutos CLONE --privados CLONE
    python -m chiocca.dois_bracos.leitura primeira medir --motivos CSV --dados-brutos CLONE --privados CLONE

Em público, só agregados com a máscara do projeto (`docs/dois_bracos_leituras.json`). As tabelas por companhia ficam em
`resultados/dois_bracos/` e vão para o chiocca-dados-privados no mesmo dia. Elas trazem as correções, e não quem está em
cada lista: o arquivo das listas fica só com Roberto, sem abrir até a segunda leitura.
"""

from __future__ import annotations

import argparse
import json
import tempfile
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import replace
from datetime import date
from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from chiocca import base
from chiocca.corte import data_corte
from chiocca.dois_bracos import abertura, copias, lista, registro, setor_financeiro
from chiocca.laboratorio.brasil import br_exp_002 as e2
from chiocca.laboratorio.brasil import br_exp_003 as e3
from chiocca.laboratorio.brasil import medida_unica as mu
from chiocca.v2 import acontecimentos, dados_novos, motivos, republicacoes

PRIMEIRA_DFP, PRIMEIRO_ITR = 2010, dados_novos.PRIMEIRO_ITR
REAMOSTRAGENS, SEMENTE = 10_000, 20300430
REGISTRO_DAS_LEITURAS = base.RAIZ / "docs" / "dois_bracos_leituras.json"
SAIDA = lista.SAIDA

CHAVE = ["exercicio", "cd_cvm", "dt_refer"]
IDENTIFICACAO = [*CHAVE, "data_corte", "versao"]  # o que os dois primeiros passos veem das listas
DO_ANO, DE_UM_TRIMESTRE = "do_ano", "de_um_trimestre"  # os dois conjuntos da regra dos motivos
CONJUNTOS = (DO_ANO, DE_UM_TRIMESTRE)
CORRECAO, DA_PARA_VER = lista.PLANO.desfecho, lista.PLANO.com_a_medida
DO_SETOR = setor_financeiro.COLUNA
CONDICOES = ("1_dentro_dos_decis", "2_acima_da_regra_boba", "3_acima_do_historico")
NOMES = NAO_APARECEU, APARECEU, VENCEU = "nao_apareceu_ligacao", "apareceu_ligacao", "venceu"  # do menor para o maior

Copias = Callable[[int], tuple[copias.Copia, ...]]  # as cópias guardadas de um exercício


def _para(texto: str) -> SystemExit:
    return SystemExit(f"dois braços: {texto}")


# ----------------------------------------------------------------------------------------------------------------------
# As listas


def das_listas(exercicios: Iterable[int], dados_brutos: Path, privados: Path, hoje: date
               ) -> tuple[pd.DataFrame, list[int]]:  # fmt: skip
    """As listas registradas, refeitas e conferidas, e os exercícios sem lista, que saem dos dois braços. Com cada
    avaliada vem se ela é do setor financeiro, pelo setor que o programa da lista leu no corte: ele não está no arquivo
    e só serve à descrição sem esse grupo."""
    feitas = lista.registradas()
    com = [a for a in exercicios if str(a) in feitas]
    if not com:
        raise _para("nenhuma lista está registrada")
    lidas = []
    for a in com:
        refeita = lista.refaz(a, dados_brutos, privados, hoje)
        do_setor = [setor_financeiro.e_do_setor(x) for x in refeita.avaliadas.setor]
        lidas.append(lista.le(refeita.conteudo).assign(**{DO_SETOR: do_setor}))
    return pd.concat(lidas, ignore_index=True), [a for a in exercicios if a not in com]


def dias_das_listas() -> dict[int, date]:
    """O dia em que cada lista registrada foi gravada."""
    return {int(a): date.fromisoformat(r["feita_em"]) for a, r in lista.registradas().items()}


# ----------------------------------------------------------------------------------------------------------------------
# A correção do ano


def _dfps(fontes: copias.FontesDoCorte, ano: int, companhias: set[str], dados_brutos: Path, hoje: date
          ) -> tuple[dict[tuple[str, str], base.Leitura], dict[tuple[str, str], date]]:  # fmt: skip
    """As DFPs das companhias num exercício, cada uma na versão do corte, e a primeira entrega de cada uma."""
    _, e = fontes.escolhas(ano)
    perdidas = e[~e.na_copia & e.num_doc.notna() & e.cd_cvm.isin(list(companhias))]
    copias.traz_do_enet(dados_brutos, fontes.cache_enet, sorted(perdidas.num_doc, key=int), hoje)
    idx = fontes.indice_dfp(ano)
    entregas = idx[idx.cd_cvm.isin(list(companhias))].groupby(["cd_cvm", "DT_REFER"]).dt_receb.min()
    primeiras = {(str(cd), str(fim)): d for (cd, fim), d in entregas.items()}  # type: ignore[misc]
    return {(cd, fim): base.como_era(fontes, cd, ano, dt_refer=fim) for cd, fim in primeiras}, primeiras


def _anuais(u: pd.DataFrame, fontes: copias.FontesDoCorte, dados_brutos: Path, hoje: date
            ) -> tuple[pd.DataFrame, set[str]]:  # fmt: skip
    """Uma linha por DFP das companhias das listas, da primeira guardada até o último exercício delas, comparada com a
    do exercício seguinte pela regra de `republicacoes.compara`; e as versões do corte que faltam procurar no ENET."""
    companhias = set(u.cd_cvm)
    das_listas = {(int(a), str(cd), str(fim)): int(v) for a, cd, fim, v in
                  u[[*CHAVE, "versao"]].itertuples(index=False)}  # fmt: skip
    linhas, pendentes = [], set()
    atual, _ = _dfps(fontes, PRIMEIRA_DFP, companhias, dados_brutos, hoje)
    for ano in range(PRIMEIRA_DFP, int(u.exercicio.max()) + 1):
        seguinte, entregas = _dfps(fontes, ano + 1, companhias, dados_brutos, hoje)
        ultima: dict[str, str] = {}  # como em `base.como_era`: a maior data de referência do exercício
        for cd, fim in seguinte:
            ultima[cd] = max(ultima.get(cd, ""), fim)
        for (cd, fim), lt in atual.items():
            versao = das_listas.pop((ano, cd, fim), None)
            if versao is not None and (lt.status != base.OK or lt.versao != versao):
                raise _para(f"a versão de uma DFP de {ano} não é a da lista; nada é cruzado")
            chave = (cd, ultima.get(cd, ""))
            seg = seguinte.get(chave)
            situacao = lt.status if lt.status != base.OK else base.SEM_DOCUMENTO if seg is None else seg.status
            if situacao == base.OK and seg is not None and seg.tipo != lt.tipo:
                situacao = "tipo_diferente"
            grupo = republicacoes.compara(lt, seg)["grupo"] if situacao == base.OK and seg is not None else None
            linhas.append({
                "exercicio": ano, "cd_cvm": cd, "dt_refer": fim, "data_corte": str(lt.data_corte),
                "comparavel": situacao == base.OK, "republicou": grupo is not None,
                DO_ANO: grupo == republicacoes.QUEDA, "num_doc_do_ano": seg.num_doc if seg is not None else None,
                "entrega_do_ano": entregas.get(chave),
            })  # fmt: skip
        pendentes |= {f"{x.num_doc} {x.versao}" for x in (*atual.values(), *seguinte.values())
                      if x.status == base.PENDENTE_ENET}  # fmt: skip
        atual = seguinte
    if das_listas:
        raise _para("uma companhia das listas não está nas cópias guardadas da DFP; nada é cruzado")
    return pd.DataFrame(linhas), pendentes


# ----------------------------------------------------------------------------------------------------------------------
# A correção de um trimestre


def _itrs(dias: Iterable[str], corte: date, companhias: set[str], itr: Copias) -> pd.DataFrame:
    """Os ITRs das companhias nesses trimestres, na versão pública no corte."""
    meses = {d[:7] for d in dias}

    def deles(cd: str, fim: str) -> date | None:
        return corte if cd in companhias and fim[:7] in meses else None

    return pd.concat([copias.le_itr(itr(int(a)), deles) for a in sorted({m[:4] for m in meses})], ignore_index=True)


def _primeiras_entregas(itr: Copias, dias: Iterable[str]) -> dict[tuple[str, str], date]:
    """A primeira entrega de cada ITR dos anos desses trimestres, por companhia e mês: o dia em que a correção já podia
    ser pública."""
    t = pd.concat([copias.indice(c) for a in sorted({d[:4] for d in dias}) for c in itr(int(a))])
    primeiras = t.assign(mes=t.DT_REFER.str[:7]).groupby(["cd_cvm", "mes"]).dt_receb.min()
    return {(str(cd), str(mes)): d for (cd, mes), d in primeiras.items()}  # type: ignore[misc]


def _trimestrais(anuais: pd.DataFrame, itr: Copias) -> tuple[pd.DataFrame, pd.DataFrame]:
    """De cada DFP dos exercícios das listas, os três trimestres contra os mesmos do ano seguinte; e, para o histórico,
    cada trimestre refeito desde 2011, com o dia em que ficou visível."""
    linhas, vistos, deste_lado = [], [], []
    for (_, fim), g in anuais[anuais.exercicio >= abertura.EXERCICIOS.start].groupby(["exercicio", "dt_refer"]):
        companhias, fim_seguinte = set(g.cd_cvm), dados_novos.um_ano_depois(str(fim))
        dias, dias_seguintes = dados_novos.trimestres(str(fim)), dados_novos.trimestres(fim_seguinte)
        t = _itrs(dias, data_corte(str(fim)), companhias, itr)
        s = _itrs(dias_seguintes, data_corte(fim_seguinte), companhias, itr)
        primeiras = _primeiras_entregas(itr, dias_seguintes)
        pares = dados_novos.compara_trimestres(t, s)
        deste_lado.append(t)
        vistos.append(acontecimentos.quando_ficou_visivel(pares, s))
        documento = {(str(cd), str(d)[:7]): str(n) for cd, d, n in zip(s.cd_cvm, s.dt_refer, s.num_doc, strict=True)}
        cairam: dict[str, list[str]] = {}
        for cd, d in pares.loc[pares.grupo == dados_novos.QUEDA, ["cd_cvm", "dt_refer"]].itertuples(index=False):
            cairam.setdefault(str(cd), []).append(dados_novos.um_ano_depois(str(d))[:7])
        por = dados_novos.por_empresa_ano(g[CHAVE], pares)
        for e in por.itertuples():
            meses = sorted(cairam.get(str(e.cd_cvm), []))
            linhas.append({
                "exercicio": e.exercicio, "cd_cvm": e.cd_cvm, "dt_refer": e.dt_refer,
                "trimestres_comparados": e.trimestres_comparados, DE_UM_TRIMESTRE: e.grupo == dados_novos.QUEDA,
                "num_doc_de_um_trimestre": documento[str(e.cd_cvm), meses[0]] if meses else None,
                "entrega_de_um_trimestre": min((primeiras[str(e.cd_cvm), m] for m in meses), default=None),
            })  # fmt: skip
    return pd.DataFrame(linhas), pd.concat([*_vistos_de_antes(set(anuais.cd_cvm), itr, deste_lado), *vistos],
                                           ignore_index=True)  # fmt: skip


def _vistos_de_antes(companhias: set[str], itr: Copias, de_2026: list[pd.DataFrame]) -> list[pd.DataFrame]:
    """Os trimestres refeitos antes de 2026, com a última versão da cópia mais antiga de cada ano, a única que existe;
    os de 2025, contra os de 2026 já na versão do corte."""

    def ultimos(ano: int) -> pd.DataFrame:
        return copias.le_itr(itr(ano)[:1], lambda cd, fim: date.max if cd in companhias else None)

    out, primeiro = [], abertura.EXERCICIOS.start
    atual = ultimos(PRIMEIRO_ITR)
    for ano in range(PRIMEIRO_ITR, primeiro):
        seguinte = ultimos(ano + 1) if ano + 1 < primeiro else pd.concat(de_2026, ignore_index=True)
        pares = dados_novos.compara_trimestres(atual, seguinte)
        out.append(acontecimentos.quando_ficou_visivel(pares, seguinte))
        atual = seguinte
    return out


# ----------------------------------------------------------------------------------------------------------------------
# A tabela


def monta(u: pd.DataFrame, dados_brutos: Path, privados: Path, hoje: date, dias: Mapping[int, date]
          ) -> tuple[pd.DataFrame, list[str]]:  # fmt: skip
    """Das avaliadas das listas, só pela identificação: as correções antes da regra dos motivos, se dá para ver, quem já
    tinha corrigido e o documento e o dia de cada correção; e as versões do corte que faltam procurar no ENET. `dias` é
    o de cada lista gravada."""

    def ate(ano: int) -> date:  # num exercício com lista, as mesmas cópias da DFP que ela usou (`lista.gera`)
        return min(dias[ano], lista.prazo(ano)) if ano in dias else hoje

    @lru_cache(maxsize=None)
    def itr(ano: int) -> tuple[copias.Copia, ...]:
        return copias.guardadas(dados_brutos, privados, "itr", ano, hoje)

    ultimo = int(u.exercicio.max())
    dfps: dict[tuple[str, int | None], tuple[copias.Copia, ...]] = {
        ("dfp", a): copias.guardadas(dados_brutos, privados, "dfp", a, ate(a)) for a in range(PRIMEIRA_DFP, ultimo + 2)
    }
    for a in sorted({int(x) + mais for x in u.exercicio.unique() for mais in (0, 1)}):
        for c in (dfps["dfp", a], itr(a)):
            copias.confere_que_cobre(c, abertura.corte(a))
    with tempfile.TemporaryDirectory() as pasta:
        fontes = copias.FontesDoCorte(dfps, Path(pasta))
        anuais, pendentes = _anuais(u[IDENTIFICACAO], fontes, dados_brutos, hoje)
    trimestrais, vistos = _trimestrais(anuais, itr)
    anuais[mu.JA_TEVE] = acontecimentos.ja_tinha_republicado(anuais, anuais.republicou, vistos)
    t = u[CHAVE].merge(anuais, on=CHAVE, how="left", validate="1:1").merge(trimestrais, on=CHAVE, how="left",
                                                                          validate="1:1")  # fmt: skip
    com_trimestre = t.trimestres_comparados > 0
    t[DA_PARA_VER], t["so_o_ano"] = t.comparavel | com_trimestre, t.comparavel & ~com_trimestre
    tipos = dict.fromkeys((*CONJUNTOS, DA_PARA_VER, "so_o_ano", mu.JA_TEVE, "comparavel", "republicou"), bool)
    return t.astype(tipos), sorted(pendentes, key=lambda x: [int(y) for y in x.split()])


def ja_publica(t: pd.DataFrame, dias: Mapping[int, date]) -> pd.Series:
    """A correção que já podia ser pública no dia em que a lista foi gravada: o documento que a mostra teve a primeira
    entrega até esse dia."""
    out = pd.Series(False, index=t.index)
    for conjunto in CONJUNTOS:
        entregas = zip(t[conjunto], t[f"entrega_{conjunto}"], t.exercicio, strict=True)
        ja = [bool(tem) and isinstance(d, date) and d <= dias[int(a)] for tem, d, a in entregas]
        out |= pd.Series(ja, index=t.index, dtype=bool)
    return out


# ----------------------------------------------------------------------------------------------------------------------
# Os motivos


def casos(t: pd.DataFrame) -> pd.DataFrame:
    """As correções a ler, uma linha por conjunto e empresa-ano, com o documento do ano seguinte que mostra cada uma (de
    um trimestre, o do primeiro que caiu)."""
    partes = []
    for conjunto in CONJUNTOS:
        s = t[t[conjunto]]
        partes.append(pd.DataFrame({"conjunto": conjunto, "cd_cvm": s.cd_cvm, "exercicio": s.exercicio,
                                    "num_doc": s[f"num_doc_{conjunto}"].astype(str)}))  # fmt: skip
    return pd.concat(partes, ignore_index=True)[motivos.COLUNAS_DOS_CASOS]


def _servem(lidas: pd.DataFrame) -> bool:
    """Os 80% da regra dos motivos, em cada um dos dois conjuntos; o conjunto sem caso não conta."""
    por = {str(c): (int(g.classe.notna().sum()), len(g)) for c, g in lidas.groupby("conjunto")}
    return motivos.serve(por)


def com_os_motivos(t: pd.DataFrame, lidas: pd.DataFrame) -> tuple[pd.Series, bool]:
    """A correção que conta, e se a leitura das notas serve. Sai a que é só norma ou política nova; quem tem a do ano e
    a de um trimestre só sai se as duas forem. Com menos de 80% lidos em um dos conjuntos, nenhuma sai."""
    dos_casos, dos_lidos = (set(d[motivos.COLUNAS_DOS_CASOS].astype(str).itertuples(index=False, name=None))
                            for d in (casos(t), lidas))  # fmt: skip
    if dos_casos != dos_lidos or len(lidas) != len(dos_lidos):
        raise _para("os motivos registrados não são os dos casos; nada é cruzado")
    serve = _servem(lidas)
    fora = {(str(c.conjunto), str(c.cd_cvm), int(str(c.exercicio))) for c in lidas.itertuples()
            if not motivos.conta_como_acontecimento(c.classe if isinstance(c.classe, str) else None)}  # fmt: skip
    conta = pd.Series(False, index=t.index)
    for conjunto in CONJUNTOS:
        sai = [serve and (conjunto, str(cd), int(a)) in fora for cd, a in zip(t.cd_cvm, t.exercicio, strict=True)]
        conta |= t[conjunto] & ~pd.Series(sai, index=t.index, dtype=bool)
    return conta, serve


def confere_com_a_primeira(lidas: pd.DataFrame, da_primeira: pd.DataFrame) -> None:
    """O que a primeira leitura já leu fica com a mesma classe na segunda."""
    antes = {str(n): c if isinstance(c, str) else None for n, c in zip(da_primeira.num_doc, da_primeira.classe)}
    for n, c in zip(lidas.num_doc, lidas.classe, strict=True):
        if str(n) in antes and antes[str(n)] != (c if isinstance(c, str) else None):
            raise _para(f"o documento {n} tem outra classe na primeira leitura")


# ----------------------------------------------------------------------------------------------------------------------
# A medida


def nome_de(condicoes: Mapping[str, bool]) -> str:
    """O nome da seção 6 do texto."""
    if not condicoes[CONDICOES[0]]:
        return NAO_APARECEU
    return VENCEU if all(condicoes[c] for c in CONDICOES) else APARECEU


def nome_final(*nomes: str) -> str:
    """O que a primeira leitura deu, a segunda não desfaz; ela só pode dar um nome melhor."""
    return max(nomes, key=NOMES.index)


def _em_ordem(t: pd.DataFrame) -> pd.DataFrame:
    """Na ordem do código e da data, que as contas do laboratório pedem."""
    return t.assign(codigo=t.cd_cvm.astype(int)).sort_values(["codigo", "dt_refer"], ignore_index=True)


def mede(t: pd.DataFrame, exercicios: Sequence[int]) -> dict[str, dict[str, Any]]:
    """Cada braço, com a lista gravada, contra as duas regras simples, pela conta de `medida_unica.mede`."""
    plano = replace(lista.PLANO, medida=(min(exercicios), max(exercicios)))
    u = _em_ordem(t)
    regras, out = mu.listas(u, plano, mu.A_VENCER), {}
    for braco in lista.BRACOS:
        na_lista = u[f"lista_{braco}"].to_numpy(bool)
        for _, g in u.groupby("exercicio"):
            if g[f"lista_{braco}"].sum() != min(e3.orcamento(len(g)), g[braco].notna().sum()):
                raise _para(f"a lista de um dos braços ({braco}) não é a do arquivo gravado")
        problemas, r = mu.mede(u, {braco: na_lista, **regras}, braco, plano, REAMOSTRAGENS, SEMENTE)
        if problemas:
            raise _para("; ".join(problemas))
        condicoes = {c: bool(r["condicoes"][c]) for c in CONDICOES}
        medida = dict(r["medida"])
        del medida["so_as_que_nunca_tiveram"]  # o texto não prevê essa conta
        out[braco] = {"nome": nome_de(condicoes), "condicoes": condicoes, "medida": medida}
    return out


def sem_as_ja_publicas(t: pd.DataFrame, ja: pd.Series, exercicios: Sequence[int]) -> dict[str, dict[str, Any]]:
    """A mesma conta sem as correções que já podiam ser públicas no dia da lista, só como descrição: a diferença, o erro
    e quantas vezes um cabe no outro. Se a comparação com a principal mostrasse de 1 a 4 casos, só fica se passa."""
    if not ja.any():
        return {}
    r = mede(t.assign(**{DA_PARA_VER: t[DA_PARA_VER] & ~ja}), exercicios)
    out = {}
    for braco in lista.BRACOS:
        d, na_lista = r[braco]["medida"]["dentro_dos_decis"], t[f"lista_{braco}"].astype(bool)
        visivel = all(e2._visivel(int(x.sum())) for x in (ja & na_lista, ja & ~na_lista))
        out[braco] = dict(d) if visivel else {"passa": d["passa"]}
    return out


def _listas(u: pd.DataFrame) -> dict[str, np.ndarray]:
    """As quatro listas: as dos dois braços e as das duas regras simples."""
    return {b: u[f"lista_{b}"].to_numpy(bool) for b in lista.BRACOS} | mu.listas(u, lista.PLANO, mu.A_VENCER)


def _contagens(u: pd.DataFrame, na_lista: np.ndarray) -> list[int]:
    """O que a tabela de uma regra deixa ver: as companhias, as empresa-anos e as correções, na lista e fora dela."""
    vistas, corrigiu = (u[c].to_numpy(bool) for c in (DA_PARA_VER, CORRECAO))
    partes = (vistas, vistas & na_lista, vistas & ~na_lista)
    return [u.cd_cvm[vistas].nunique(), *(int(x.sum()) for x in partes), *(int((x & corrigiu).sum()) for x in partes)]


def sem_o_setor_financeiro(t: pd.DataFrame, exercicios: Sequence[int]) -> dict[str, Any]:
    """A mesma conta sem as companhias do setor financeiro, só como descrição (seção 7): elas saem das avaliadas, e as
    quatro listas são refeitas com 10% das que ficam. Não muda nenhum nome e não dá nome a nenhum braço.

    Vem também quantos lugares elas ocupam em cada lista da conta principal. Os números de uma regra só saem se a
    diferença de cada um para o da conta principal não der de 1 a 4; senão, fica só se cada condição passa."""
    if not t[DO_SETOR].any():
        return {}
    todas, ficam = _em_ordem(t), _em_ordem(t[~t[DO_SETOR]])
    ficam = ficam.assign(**{f"lista_{b}": x for b, x in mu.listas(ficam, lista.PLANO, lista.BRACOS).items()})
    antes, depois, out = _listas(todas), _listas(ficam), {}
    mostra = {r: all(e2._visivel(abs(a - b)) for a, b in zip(_contagens(todas, antes[r]), _contagens(ficam, depois[r]),
                                                            strict=True)) for r in antes}  # fmt: skip
    for braco, r in mede(ficam, exercicios).items():
        m = r["medida"]
        por = {c["regra"]: c if mostra[c["regra"]] else dict.fromkeys(c) | {k: c[k] for k in ("regra", "desfecho")}
               for c in m["medidas"]["celulas"]}  # fmt: skip
        out[braco] = {"condicoes": r["condicoes"], "medida": {
            **m, "dentro_dos_decis": e3.sem_o_que_revela(m["dentro_dos_decis"], por[braco]),
            "contra": {x: e3.sem_o_que_revela(d, por[braco], por[x]) for x, d in m["contra"].items()},
            "medidas": {**m["medidas"], "celulas": list(por.values())},
        }}  # fmt: skip
    do_setor = todas[DO_SETOR].to_numpy(bool)
    lugares = {r: {"na_lista": int(x.sum()), DO_SETOR: dados_novos.mascara(int((x & do_setor).sum()))}
               for r, x in antes.items()}  # fmt: skip
    return {"avaliadas": len(todas), DO_SETOR: dados_novos.mascara(int(do_setor.sum())), "lugares": lugares,
            "bracos": out}  # fmt: skip


# ----------------------------------------------------------------------------------------------------------------------
# Os comandos


def registradas() -> dict[str, dict[str, Any]]:
    """O registro público das leituras (vazio antes da primeira)."""
    if not REGISTRO_DAS_LEITURAS.exists():
        return {}
    out: dict[str, dict[str, Any]] = json.loads(REGISTRO_DAS_LEITURAS.read_text(encoding="utf-8"))
    return out


def _grava(nome: str, r: dict[str, Any]) -> None:
    texto = json.dumps(registradas() | {nome: r}, ensure_ascii=False, indent=1)
    REGISTRO_DAS_LEITURAS.write_text(texto + "\n", encoding="utf-8")


def _le_motivos(caminho: Path, esperado: str) -> pd.DataFrame:
    if copias.sha256(caminho) != esperado:
        raise _para(f"{caminho.name} não é o registrado; nada é cruzado")
    d = pd.read_csv(caminho, dtype=str, keep_default_na=False)
    return d.assign(exercicio=d.exercicio.astype(int), classe=[c or None for c in d.classe])


def _com_mascara(d: Mapping[str, int]) -> dict[str, int | str]:
    return {k: dados_novos.mascara(v) for k, v in d.items()}


def _passo_casos(nome: str, t: pd.DataFrame) -> None:
    c = casos(t)
    c.to_csv(SAIDA / f"casos_{nome}.csv", index=False)
    (SAIDA / f"notas_{nome}.txt").write_text("".join(f"{n}\n" for n in c.num_doc), encoding="utf-8")
    contagem = _com_mascara({k.replace("_", " "): int((c.conjunto == k).sum()) for k in CONJUNTOS})
    print("correções para menos, com as notas a ler: " + "; ".join(f"{k}: {n}" for k, n in contagem.items()))


def _passo_registrar(nome: str, t: pd.DataFrame, privados: Path, escolhas: Path, da_primeira: pd.DataFrame | None,
                     commit: str) -> None:  # fmt: skip
    c = casos(t)
    paginas = motivos.paginas_das_notas(privados, list(c.num_doc))
    lidas = motivos.junta_correcoes(c, pd.read_csv(escolhas, dtype=str), paginas)
    if da_primeira is not None:
        confere_com_a_primeira(lidas, da_primeira)
    destino = SAIDA / f"motivos_{nome}.csv"
    lidas.to_csv(destino, index=False)
    _grava(nome, {"motivos": {
        "registrados_em": lista._hoje().isoformat(), "commit": commit, "sha256": copias.sha256(destino),
        "casos": _com_mascara({k: int((lidas.conjunto == k).sum()) for k in CONJUNTOS}),
        "lidos": _com_mascara({k: int(((lidas.conjunto == k) & lidas.classe.notna()).sum()) for k in CONJUNTOS}),
        "servem": _servem(lidas),
    }})  # fmt: skip
    print(f"motivos da {nome} leitura registrados: envie o registro antes de medir")


def _passo_medir(nome: str, u: pd.DataFrame, t: pd.DataFrame, sem_lista: list[int], lidas: pd.DataFrame,
                 commit: str) -> None:  # fmt: skip
    r = registradas()[nome]
    correcao, serve = com_os_motivos(t, lidas)
    da_tabela = t.assign(**{CORRECAO: correcao})  # sem as listas, que ficam fechadas até a segunda leitura
    t = da_tabela.merge(u.drop(columns=["data_corte", "versao"]), on=CHAVE, validate="1:1")
    exercicios = sorted(int(a) for a in t.exercicio.unique())
    ja = ja_publica(t, dias_das_listas()) & t[CORRECAO]
    bracos, antes = mede(t, exercicios), registradas().get("primeira", {}).get("bracos", {})
    for b, x in bracos.items():
        x["nome_final"] = nome_final(x["nome"], *([antes[b]["nome"]] if b in antes else []))
    destino = SAIDA / f"leitura_{nome}.csv"
    da_tabela.to_csv(destino, index=False)
    contagens = {
        "avaliadas": len(t), "nao_da_para_ver": int((~t[DA_PARA_VER]).sum()),
        "so_a_do_ano_da_para_ver": int(t.so_o_ano.sum()), "correcoes": int((t[CORRECAO] & t[DA_PARA_VER]).sum()),
        "sairam_por_norma_nova": int(((t[DO_ANO] | t[DE_UM_TRIMESTRE]) & ~t[CORRECAO]).sum()),
        "ja_publicas_no_dia_da_lista": int(ja.sum()),
    }  # fmt: skip
    _grava(nome, {
        **r, "feita_em": lista._hoje().isoformat(), "commit": commit, "python": registro.versao_do_python(),
        "exercicios": exercicios, "sem_lista": sem_lista,
        "listas_atrasadas": [a for a in exercicios if not lista.registradas()[str(a)]["no_prazo"]],
        "reamostragens": REAMOSTRAGENS, "semente": SEMENTE, "os_motivos_serviram": serve,
        "contagens": _com_mascara(contagens), "bracos": bracos,
        "sem_as_ja_publicas": sem_as_ja_publicas(t, ja, exercicios),
        "sem_o_setor_financeiro": sem_o_setor_financeiro(t, exercicios),
        "por_companhia": {"sha256": copias.sha256(destino), "bytes": destino.stat().st_size},
    })  # fmt: skip
    for b, x in bracos.items():
        print(f"{b}: {x['nome']} (nome final: {x['nome_final']})")


def main(argv: Sequence[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    p.add_argument("leitura", choices=list(abertura.LEITURAS))
    p.add_argument("passo", choices=["casos", "registrar", "medir"])
    p.add_argument("--dados-brutos", type=Path, required=True, help="um clone do ramo dados-brutos")
    p.add_argument("--privados", type=Path, required=True, help="um clone do chiocca-dados-privados")
    p.add_argument("--perdidas", type=Path, help="as versões do corte já procuradas no ENET e não achadas")
    p.add_argument("--escolhas", type=Path, help="registrar: a classe, a página e o trecho de cada documento lido")
    p.add_argument("--primeira", type=Path, help="registrar, na segunda leitura: a tabela dos motivos da primeira")
    p.add_argument("--motivos", type=Path, help="medir: a tabela dos motivos registrada")
    a = p.parse_args(argv)
    hoje = lista._hoje()
    exercicios = abertura.garante_a_leitura(a.leitura, hoje)
    commit, feito, lidas = lista._commit_limpo(), registradas().get(a.leitura, {}), None
    # o que falta ou não confere é recusado aqui, antes de abrir qualquer cópia
    if a.passo == "registrar":
        if a.escolhas is None:
            raise _para("registrar pede --escolhas")
        if "motivos" in feito:
            raise _para(f"os motivos da {a.leitura} leitura já foram registrados")
        if a.leitura == "segunda" and (antes := registradas().get("primeira")):
            if a.primeira is None:
                raise _para("a segunda leitura pede --primeira, a tabela dos motivos da primeira")
            lidas = _le_motivos(a.primeira, antes["motivos"]["sha256"])
    if a.passo == "medir":
        if "bracos" in feito:
            raise _para(f"a {a.leitura} leitura já foi feita, e é uma vez só")
        if a.motivos is None or "motivos" not in feito:
            raise _para("os motivos têm de ser registrados e enviados antes da medida")
        lista.sem_mudanca_local(str(REGISTRO_DAS_LEITURAS))
        lidas = _le_motivos(a.motivos, feito["motivos"]["sha256"])
    u, sem_lista = das_listas(exercicios, a.dados_brutos, a.privados, hoje)
    t, pendentes = monta(u[IDENTIFICACAO], a.dados_brutos, a.privados, hoje, dias_das_listas())
    SAIDA.mkdir(parents=True, exist_ok=True)
    procuradas = set(a.perdidas.read_text(encoding="utf-8").splitlines()) if a.perdidas else set()
    if faltam := [x for x in pendentes if x not in procuradas]:
        (SAIDA / f"pendentes_{a.leitura}.txt").write_text("".join(f"{x}\n" for x in faltam), encoding="utf-8")
        raise _para(f"{len(faltam)} versões do corte ainda não foram procuradas no ENET (pendentes_{a.leitura}.txt)")
    if a.passo == "casos":
        _passo_casos(a.leitura, t)
    elif a.passo == "registrar":
        _passo_registrar(a.leitura, t, a.privados, a.escolhas, lidas, commit)
    else:
        assert lidas is not None
        _passo_medir(a.leitura, u, t, sem_lista, lidas, commit)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
