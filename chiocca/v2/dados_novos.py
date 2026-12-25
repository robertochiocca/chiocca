"""Os dados novos do item 5 da decisão de Roberto de 25/12/2026: só contar. Nenhum alerta, sinal ou candidata é cruzado
com desfecho nenhum; do estudo 1 entra só a lista das empresa-anos avaliadas.

    python -m chiocca.v2.dados_novos --privados CLONE   # conta e grava docs/dados_novos_numeros.json
    python -m chiocca.v2.dados_novos_textos             # regera os documentos PT e EN a partir do JSON

**As empresa-anos.** As não financeiras avaliadas pelo motor v1, de 2010 a 2022, as mesmas da contagem das republicações
anuais. Um acontecimento é "depois do corte" quando cai nos 12 meses seguintes ao dia do corte (30 de abril do ano
seguinte ao exercício): é o que poderia ser desfecho. "Até o corte" é o que já se sabia no dia: poderia ser sinal.

**As regras, escritas antes de contar.**
- *Reapresentação do trimestre.* O ITR de cada trimestre de t é comparado com o comparativo do mesmo trimestre no ITR de
  t+1, do mesmo tipo (consolidado, se houver), pela regra das republicações anuais (`chiocca.v2.republicacoes`):
  diferença acima de R$ 1.000 e de 1% do ativo total no lucro acumulado (DRE 3.11) ou no patrimônio líquido, e os
  mesmos três grupos. O comparativo do balanço do ITR é o do fim do exercício anterior, e não o do mesmo trimestre: o
  patrimônio do ano anterior vem da DMPL (conta 5.07), e só vale quando a DMPL bate com o balanço nos dois ITRs. O lucro
  só vale com o mesmo período nos dois lados. Um comparativo zerado de uma conta que não era zero conta como não
  preenchido. Os zips só guardam a última versão de cada ITR: se ela foi entregue depois do ITR do ano seguinte, o
  trimestre fica fora. A empresa-ano tem queda se algum dos três trimestres tiver. A correção feita por uma versão nova
  do próprio ITR não aparece aqui: ela é contada na reentrega.
- *O quanto repete a republicação anual (item 5e).* É "quase a mesma" se `QUASE_AS_MESMAS` (80%) ou mais das
  empresa-anos com trimestre reapresentado também tiverem a republicação anual do mesmo exercício.
- *Atraso.* A primeira entrega veio depois do prazo da CVM: 3 meses para a DFP e 45 dias para o ITR (Instrução CVM 480,
  arts. 28, 29 e 65, e Resolução CVM 80, arts. 30 e 31), com os adiamentos de 2020 (Deliberações CVM 849, 852 e 862),
  mais `FOLGA` dias, para o prazo que cai em fim de semana ou feriado não virar atraso. Um documento com prazo anterior
  ao registro da companhia não conta: quem abre o capital entrega os trimestres que já passaram.
- *Reentrega.* Uma versão nova da mesma DFP ou do mesmo ITR, pelo índice, que traz todas as versões.
- *Troca de firma de auditoria.* A firma em exercício no FCA de um ano (a de início mais recente) é outra que a do FCA
  anterior: outra raiz de CNPJ e outra primeira palavra no nome. "Antes do rodízio" é a troca com menos de quatro anos e
  meio de casa. Auditor pessoa física não entra. O dia da troca é o do início da firma nova; até o corte, ela só conta
  se o FCA que a mostra já tinha sido entregue (o zip guarda a última versão de cada um, e só ela vale).
- *Avisos ao mercado.* Fatos relevantes e comunicados do IPE, pelo assunto e pelo tipo: refazimento das demonstrações,
  adiamento da entrega ou da divulgação, mudança de data (que pode ser para antes) e troca de auditor.
- *Os desfechos novos.* Para um teste futuro, dois que ainda não foram medidos contra nada: o trimestre reapresentado
  para menos e o "problema no documento" (a DFP entregue de novo depois do corte, a DFP ou um ITR do exercício seguinte
  com atraso, ou um aviso de refazimento ou de adiamento). A versão nova do ITR não entra no segundo: o zip só guarda a
  última versão, e um sinal feito com o ITR não teria o número da época. Nos dois, quem tem a republicação anual do
  mesmo exercício sai da conta, porque ela está gasta (decisão de Roberto de 25/12/2026, item 4d).
- *O tamanho de efeito.* Com 10% das empresa-anos em alerta, a menor razão entre a taxa delas e a das outras que o teste
  do laboratório (diferença dividida pelo erro de 1,645 ou mais) veria 8 vezes em 10. A conta é exata para as duas
  proporções e supõe empresa-anos independentes: com a mesma companhia em vários anos, o efeito preciso é maior.

Tudo é lido pelos leitores com o lacre: exercícios até 2023 e versões entregues até 31/12/2024. Só contagens saem daqui,
com a máscara (0 como 0; de 1 a 4 como "menos de 5"). O ITR e as entregas podem ser refeitos com as versões sem nomes do
`dados-brutos`; o FCA (a firma) e o IPE, só com os originais do `chiocca-dados-privados`.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import zipfile
from calendar import monthrange
from collections import Counter
from collections.abc import Iterable, Mapping
from concurrent.futures import ProcessPoolExecutor
from datetime import date, timedelta
from functools import partial
from math import lgamma
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from chiocca import base
from chiocca.v2 import comparativo, ipe, lacre, republicacoes, tabelas_cvm

RAIZ = base.RAIZ
DESTINO = RAIZ / "docs" / "dados_novos_numeros.json"
NOTAS = RAIZ / "docs" / "dados_novos_notas.json"
COPIAS = {"itr": "cvm/dados-abertos/itr/2026-12-25", "dfp": "cvm/dados-abertos/dfp/2026-11-23",
          "fca": "cvm/dados-abertos/fca/2026-11-23", "ipe": "cvm/dados-abertos/ipe/2026-11-23",
          "cadastro": "cvm/dados-abertos/cadastro/2026-11-23"}  # fmt: skip
EXERCICIOS = republicacoes.EXERCICIOS  # 2010 a 2022
PRIMEIRO_ITR = 2011
JANELAS = {"2010-2016": range(2010, 2017), "2018-2022": range(2018, 2023)}  # as do BR-EXP-003
QUASE_AS_MESMAS = 0.80
FOLGA = 5
# Os prazos adiados em 2020. A DFP dos exercícios findos entre as duas datas ganhou dois meses (Deliberação CVM 849,
# item III, na redação da 852). O ITR: o trimestre do exercício, o vencimento (de, até) e os dias a mais (849, item IV,
# na redação da 852, e 862).
DFP_ADIADA_EM_2020 = ("2019-12-31", "2020-03-31")
ITR_ADIADO_EM_2020 = ((1, "2020-05-15", "2020-08-14", 45), (3, "2020-04-14", "2020-06-14", 45),
                      (2, "2020-08-14", "2020-08-14", 15))  # fmt: skip
ANOS_DO_RODIZIO = 4.5
PARTE_EM_ALERTA = 0.10
PODER = 0.80
CRITERIO = 1.645
RAZAO_MAXIMA = 50.0
TOLERANCIA, MATERIALIDADE = comparativo.TOLERANCIA, comparativo.MATERIALIDADE
QUEDA, SO_AUMENTO, ESCALA = republicacoes.QUEDA, republicacoes.SO_AUMENTO, republicacoes.ESCALA
PATRIMONIO_NA_DMPL = {"con": "Patrimônio Líquido Consolidado", "ind": "Patrimônio Líquido"}
SITUACOES = COMPARADO, VERSAO_POSTERIOR, SEM_CONTA = "comparado", "versao_posterior", "sem_conta_comparavel"
CONTAS = ("as_duas", "lucro", "patrimonio")
UNIVERSO = ["cd_cvm", "exercicio", "dt_refer", "data_corte"]


# ----------------------------------------------------------------------------------------------------------------------
# As datas


def _fim_do_mes(ano: int, mes: int) -> date:
    ano, mes = ano + (mes - 1) // 12, (mes - 1) % 12 + 1
    return date(ano, mes, monthrange(ano, mes)[1])


def trimestres(fim: str) -> list[str]:
    """Os três trimestres do exercício que termina em `fim`, sem o último (que não tem ITR)."""
    f = date.fromisoformat(fim)
    return [_fim_do_mes(f.year, f.month - m).isoformat() for m in (9, 6, 3)]


def um_ano_depois(fim: str) -> str:
    f = date.fromisoformat(fim)
    return _fim_do_mes(f.year + 1, f.month).isoformat()


def prazo(documento: str, fim: str, trimestre: int) -> date:
    """O último dia para entregar a DFP do exercício (`trimestre` 0) ou o ITR do trimestre 1, 2 ou 3 dele que termina em
    `fim`."""
    f = date.fromisoformat(fim)
    if documento == "dfp":
        p = _fim_do_mes(f.year, f.month + 3)
        de, ate = DFP_ADIADA_EM_2020
        return _fim_do_mes(p.year, p.month + 2) if de <= fim <= ate else p
    p = f + timedelta(days=45)
    mais = [dias for t, de, ate, dias in ITR_ADIADO_EM_2020 if t == trimestre and de <= p.isoformat() <= ate]
    return p + timedelta(days=sum(mais))


def atrasou(documento: str, fim: str, trimestre: int, entrega: str) -> bool:
    return date.fromisoformat(entrega) > prazo(documento, fim, trimestre) + timedelta(days=FOLGA)


# ----------------------------------------------------------------------------------------------------------------------
# O ITR: a reapresentação do trimestre


def _conta(z: zipfile.ZipFile, ano: int, demonstracao: str, tipo: str, codigo: str) -> pd.DataFrame:
    """Uma conta de um demonstrativo do ITR, em reais, por documento e ordem (ÚLTIMO, PENÚLTIMO), no período mais longo
    (o acumulado do exercício). A mesma conta com dois valores fica fora."""
    t = tabelas_cvm.tabela(z, "itr", ano, f"itr_cia_aberta_{demonstracao}_{tipo}_{ano}.csv")
    t = t[t.CD_CONTA == codigo]
    if demonstracao == "DMPL":
        t = t[t.COLUNA_DF == PATRIMONIO_NA_DMPL[tipo]]
    escala = t.ESCALA_MOEDA.map({"MIL": 1000.0, "UNIDADE": 1.0})
    if escala.isna().any():
        raise ValueError(f"itr {ano} {demonstracao}: escala desconhecida")
    out = pd.DataFrame({"cd_cvm": t.CD_CVM.str.strip().str.lstrip("0"), "dt_refer": t.DT_REFER, "ordem": t.ORDEM_EXERC,
                        "ini": t.DT_INI_EXERC if "DT_INI_EXERC" in t else "", "fim": t.DT_FIM_EXERC,
                        "valor": pd.to_numeric(t.VL_CONTA) * escala}).drop_duplicates()  # fmt: skip
    chave = ["cd_cvm", "dt_refer", "ordem"]
    out = out[out.ini == out.groupby(chave).ini.transform("min")]
    return out[out.groupby(chave).valor.transform("size") == 1]


def le_itr(ano: int, pasta: Path) -> pd.DataFrame:
    """Uma linha por ITR e tipo: os valores do trimestre e o comparativo do ano anterior, na versão guardada (a última
    entregue), com a data de entrega dela."""
    with zipfile.ZipFile(tabelas_cvm.arquivo("itr", ano, pasta)) as z:
        idx = tabelas_cvm.indice(z, "itr", ano)
        idx = idx.assign(cd_cvm=idx.CD_CVM.str.strip().str.lstrip("0"))
        receb = idx.groupby(["cd_cvm", "DT_REFER"]).receb.max().rename("receb")
        partes = []
        for tipo in ("con", "ind"):
            junto: pd.DataFrame | None = None
            for dem, codigo, ordem, colunas in (
                ("BPA", "1", "ÚLTIMO", {"valor": "ativo"}),
                ("BPP", "2.03", "ÚLTIMO", {"valor": "pl"}),
                ("DMPL", "5.07", "ÚLTIMO", {"valor": "pl_dmpl"}),
                ("DMPL", "5.07", "PENÚLTIMO", {"valor": "pl_ant", "fim": "pl_ant_fim"}),
                ("DRE", "3.11", "ÚLTIMO", {"valor": "lucro", "ini": "ini"}),
                ("DRE", "3.11", "PENÚLTIMO", {"valor": "lucro_ant", "ini": "ini_ant", "fim": "fim_ant"}),
            ):
                c = _conta(z, ano, dem, tipo, codigo)
                c = c[c.ordem == ordem].set_index(["cd_cvm", "dt_refer"])[list(colunas)].rename(columns=colunas)
                junto = c if junto is None else junto.join(c, how="outer")
            assert junto is not None
            partes.append(junto.assign(tipo=tipo))
    t = pd.concat(partes).reset_index()
    return t.join(receb, on=["cd_cvm", "dt_refer"])


def _pares_das_contas(r: Any) -> dict[str, tuple[float, float]]:
    """As contas que dá para comparar: (o valor do trimestre, o comparativo do ano seguinte)."""

    def preenchidas(v: float, c: float) -> bool:
        return pd.notna(v) and pd.notna(c) and not (c == 0.0 and v != 0.0)

    if pd.isna(r.ativo) or r.ativo <= 0:
        return {}
    pares = {}
    dmpl_bate = abs(r.pl_dmpl - r.pl) <= TOLERANCIA and abs(r.pl_dmpl_seguinte - r.pl_seguinte) <= TOLERANCIA
    if dmpl_bate and r.pl_ant_fim_seguinte == r.dt_refer and preenchidas(r.pl, r.pl_ant_seguinte):
        pares["patrimonio"] = (float(r.pl), float(r.pl_ant_seguinte))
    mesmo_periodo = r.ini == r.ini_ant_seguinte and r.fim_ant_seguinte == r.dt_refer
    if mesmo_periodo and preenchidas(r.lucro, r.lucro_ant_seguinte):
        pares["lucro"] = (float(r.lucro), float(r.lucro_ant_seguinte))
    return pares


def _grupo(pares: list[tuple[float, float]], ativo: float) -> str | None:
    """O grupo da reapresentação, pela regra anual, ou None se nenhuma diferença é destacada."""
    destacadas = [c - v for v, c in pares if abs(c - v) > TOLERANCIA and abs(c - v) > MATERIALIDADE * ativo]
    if not destacadas:
        return None
    if all(republicacoes.mil_vezes(v, c) for v, c in pares if v != 0.0 or c != 0.0):
        return ESCALA
    return QUEDA if min(destacadas) < 0 else SO_AUMENTO


def _com_grupo(t: pd.DataFrame) -> pd.DataFrame:
    """A coluna do grupo com None onde não há grupo (o pandas poria NaN)."""
    grupo = [g if isinstance(g, str) else None for g in t.grupo]
    return t.assign(grupo=pd.Series(grupo, index=t.index, dtype=object))


def compara_trimestres(t: pd.DataFrame, seguinte: pd.DataFrame) -> pd.DataFrame:
    """Cada trimestre de t com o mesmo trimestre de t+1: a situação, o grupo e se há diferença acima da tolerância."""
    a = t.sort_values("tipo").drop_duplicates(["cd_cvm", "dt_refer"])  # "con" vem antes de "ind"
    b = seguinte.assign(mes=[f"{int(d[:4]) - 1}{d[4:7]}" for d in seguinte.dt_refer])
    j = a.assign(mes=a.dt_refer.str[:7]).merge(b, on=["cd_cvm", "tipo", "mes"], suffixes=("", "_seguinte"))
    linhas = []
    for r in j.itertuples():
        linha = {"cd_cvm": r.cd_cvm, "dt_refer": r.dt_refer, "tipo": r.tipo, "situacao": VERSAO_POSTERIOR,
                 "contas": "", "grupo": None, "acima_da_tolerancia": False}  # fmt: skip
        if str(r.receb) < str(r.receb_seguinte):
            por_conta = _pares_das_contas(r)
            pares = list(por_conta.values())
            linha["situacao"] = COMPARADO if pares else SEM_CONTA
            if pares:
                linha["contas"] = "as_duas" if len(pares) == 2 else next(iter(por_conta))
                linha["grupo"] = _grupo(pares, float(str(r.ativo)))
                linha["acima_da_tolerancia"] = any(abs(c - v) > TOLERANCIA for v, c in pares)
        linhas.append(linha)
    colunas = ["cd_cvm", "dt_refer", "tipo", "situacao", "contas", "grupo", "acima_da_tolerancia"]
    return _com_grupo(pd.DataFrame(linhas, columns=colunas))


def por_empresa_ano(universo: pd.DataFrame, pares: pd.DataFrame) -> pd.DataFrame:
    """Os trimestres comparados de cada empresa-ano, e o grupo dela: a queda vale mais que o aumento, e o aumento, mais
    que o erro de escala."""
    por = {k: g for k, g in pares[pares.situacao == COMPARADO].groupby(["cd_cvm", "dt_refer"])}
    linhas = []
    for e in universo.itertuples():
        ts = [por[(e.cd_cvm, d)].iloc[0] for d in trimestres(str(e.dt_refer)) if (e.cd_cvm, d) in por]
        grupos = {t.grupo for t in ts}
        linhas.append({
            "cd_cvm": e.cd_cvm, "exercicio": e.exercicio, "dt_refer": e.dt_refer, "trimestres_comparados": len(ts),
            "grupo": next((g for g in (QUEDA, SO_AUMENTO, ESCALA) if g in grupos), None),
            "acima_da_tolerancia": any(bool(t.acima_da_tolerancia) for t in ts),
        })  # fmt: skip
    return _com_grupo(pd.DataFrame(linhas))


# ----------------------------------------------------------------------------------------------------------------------
# As entregas da DFP e do ITR


def le_entregas(prefixo: str, ano: int, pasta: Path) -> pd.DataFrame:
    """As versões entregues até 31/12/2024, pelo índice: a companhia, o período, a versão e o dia."""
    with zipfile.ZipFile(tabelas_cvm.arquivo(prefixo, ano, pasta)) as z:
        idx = tabelas_cvm.indice(z, prefixo, ano)
    idx = idx[idx.entregue_ate_a_data]
    return pd.DataFrame({"cd_cvm": idx.CD_CVM.str.strip().str.lstrip("0"), "dt_refer": idx.DT_REFER,
                         "versao": idx.versao, "receb": idx.receb}).drop_duplicates()  # fmt: skip


def le_registros(pasta: Path) -> dict[str, str]:
    """O primeiro dia de registro de cada companhia, do cadastro da CVM (as outras colunas não são lidas)."""
    t = pd.read_csv(pasta / "cad_cia_aberta.csv", sep=";", encoding="latin1", dtype=str, usecols=["CD_CVM", "DT_REG"])
    t = t.dropna().assign(cd_cvm=lambda x: x.CD_CVM.str.strip().str.lstrip("0"))
    return {str(c): str(d) for c, d in t.groupby("cd_cvm").DT_REG.min().items()}


def entregas_por_empresa_ano(universo: pd.DataFrame, dfp: pd.DataFrame, itr: pd.DataFrame,
                             registros: Mapping[str, str]) -> pd.DataFrame:  # fmt: skip
    """Os atrasos e as reentregas de cada empresa-ano, até o corte e nos 12 meses depois dele."""

    def dias(t: pd.DataFrame) -> dict[tuple[str, str], list[str]]:
        ordenada = t.sort_values(["versao", "receb"])
        return {(str(c), str(d)): g.receb.tolist() for (c, d), g in ordenada.groupby(["cd_cvm", "dt_refer"])}

    def tarde(documento: str, periodo: str, trimestre: int, entrega: str, registro: str) -> bool:
        """Atraso, se a companhia já estava registrada no fim do prazo."""
        vence = prazo(documento, periodo, trimestre).isoformat()
        return registro <= vence and atrasou(documento, periodo, trimestre, entrega)

    d, i = dias(dfp), dias(itr)
    linhas = []
    for e in universo.itertuples():
        cd, fim, corte, limite = str(e.cd_cvm), str(e.dt_refer), str(e.data_corte), um_ano_depois(str(e.data_corte))
        registro = registros.get(cd, "")
        seguinte = um_ano_depois(fim)
        do_ano = [("dfp", fim, 0, d.get((cd, fim), []))]
        do_ano += [("itr", t, n, i.get((cd, t), [])) for n, t in enumerate(trimestres(fim), 1)]
        itr_seguintes = [(t, n, i[(cd, t)]) for n, t in enumerate(trimestres(seguinte), 1) if (cd, t) in i]
        reentregas = [(doc, r) for doc, _, _, rs in do_ano for r in rs[1:]]
        linhas.append({
            "atraso_ate_o_corte": any(
                bool(rs) and rs[0] <= corte and tarde(doc, t, n, rs[0], registro) for doc, t, n, rs in do_ano
            ),
            "reentrega_ate_o_corte": any(r <= corte for _, r in reentregas),
            "dfp_reentregue_depois": any(doc == "dfp" and corte < r <= limite for doc, r in reentregas),
            "itr_reentregue_depois": any(doc == "itr" and corte < r <= limite for doc, r in reentregas),
            "tem_dfp_seguinte": (cd, seguinte) in d,
            "dfp_seguinte_atrasada": (cd, seguinte) in d
            and tarde("dfp", seguinte, 0, min(d[(cd, seguinte)]), registro),
            "tem_itr_seguinte": bool(itr_seguintes),
            "itr_seguinte_atrasado": any(tarde("itr", t, n, min(rs), registro) for t, n, rs in itr_seguintes),
        })  # fmt: skip
    return pd.DataFrame(linhas, index=universo.index)


# ----------------------------------------------------------------------------------------------------------------------
# O FCA: a troca da firma de auditoria


def le_fca(ano: int, pasta: Path) -> pd.DataFrame:
    """As firmas de auditoria do FCA do ano (só CNPJ; o auditor pessoa física e o responsável técnico não são lidos
    para nada)."""
    with zipfile.ZipFile(tabelas_cvm.arquivo("fca", ano, pasta)) as z:
        idx = tabelas_cvm.indice(z, "fca", ano)
        t = tabelas_cvm.tabela(z, "fca", ano, f"fca_cia_aberta_auditor_{ano}.csv")
    codigo = dict(zip(idx.CNPJ_CIA, idx.CD_CVM.str.strip().str.lstrip("0"), strict=True))
    entrega = idx.groupby("ID_DOC").receb.max()
    documento = t.CPF_CNPJ_Auditor.fillna("").str.replace(r"\D", "", regex=True)
    t = t.assign(raiz=documento.str[:8])[documento.str.len() == 14]
    return pd.DataFrame({"cd_cvm": t.CNPJ_Companhia.map(codigo), "ano": ano, "raiz": t.raiz, "nome": t.Auditor,
                         "inicio": t.Data_Inicio_Atuacao_Auditor,
                         "receb": t.ID_Documento.str.strip().map(entrega)}).dropna(subset=["cd_cvm"])  # fmt: skip


def anos_com_firma(f: pd.DataFrame) -> set[tuple[str, int]]:
    return {(str(c), int(a)) for c, a in zip(f.cd_cvm, f.ano, strict=True)}


def trocas_de_firma(f: pd.DataFrame) -> pd.DataFrame:
    """As trocas: a companhia, o dia em que a firma nova começou, se foi antes do rodízio e o dia da entrega do FCA que
    a mostra."""
    linhas = []
    atual = f.sort_values(["cd_cvm", "ano", "inicio"]).drop_duplicates(["cd_cvm", "ano"], keep="last")
    for cd, g in atual.groupby("cd_cvm"):
        raiz, palavra, desde = "", "", ""
        for r in g.itertuples():
            nova = str(r.nome).upper().split()[0] if str(r.nome).strip() else ""
            if not raiz or r.raiz == raiz or nova == palavra:  # a mesma firma (ou a primeira que se conhece)
                raiz, palavra, desde = str(r.raiz), nova, desde or str(r.inicio)
                continue
            if str(r.inicio) > desde:  # sem isso, a data da firma nova não serve
                casa = (date.fromisoformat(str(r.inicio)) - date.fromisoformat(desde)).days / 365.25
                linhas.append({"cd_cvm": cd, "data": str(r.inicio), "antes_do_rodizio": casa < ANOS_DO_RODIZIO,
                               "publica_em": str(r.receb)})  # fmt: skip
            raiz, palavra, desde = str(r.raiz), nova, str(r.inicio)
    return pd.DataFrame(linhas, columns=["cd_cvm", "data", "antes_do_rodizio", "publica_em"])


# ----------------------------------------------------------------------------------------------------------------------
# O IPE: os avisos ao mercado

_DEMONSTRACOES = (
    r"(?:demonstra[çc](?:[ãa]o|[õo]es)|\bdf'?s?\b|\bdfps?\b|\bitr|balan[çc]os?\b|\bresultados?\b|"
    r"informa[çc][õo]es (?:financeiras|cont[áa]beis|trimestrais|intermedi[áa]rias)|"
    r"\b[1-4] ?[ºo°]? ?(?:t(?:ri)?\b|t(?:ri)?m? ?\d|trimestre))"
)
_OUTRA_COISA = re.compile(
    r"calend|agenda|\bcarta\b|teleconfer|release|proposta|edital|convoca|formul[áa]rio de refer|boletim|manual|"
    r"dividendo|deb[êe]nture|oferta|apresenta[çc][ãa]o institucional"
)
_REFAZER = r"(?:re-?apresenta\w*|republica\w*|refaz\w*|refeit\w*|retifica\w*|re-?emiss\w*|re-?emit\w*)"
_ADIAR = (
    r"(?:adia\w*|posterga\w*|prorroga\w*|atras\w*|n[ãa]o (?:entrega|divulga[çc][ãa]o|apresenta[çc][ãa]o|arquivamento))"
)
_MUDAR_A_DATA = r"(?:nova data|(?:altera\w*|mudan[çc]a|remarca\w*|reagenda\w*)[^|]{0,30}\bdatas?\b)"
_TROCAR = (
    r"(?:mudan[çc]a|troca|substitui\w*|altera\w*|contrata\w*|rod[íi]zio|nov[oa]s?|rescis\w*|ren[úu]ncia|destitui\w*)"
)
ASSUNTOS = ("refazimento", "adiamento", "mudanca_de_data", "troca_de_auditor")


def _depois(texto: str, verbo: str, objeto: str, distancia: int) -> bool:
    """O verbo e, até `distancia` letras adiante, no mesmo assunto, o objeto, sem outra coisa no meio."""
    for m in re.finditer(verbo, texto):
        resto = texto[m.end() : m.end() + distancia].split("||")[0]
        alvo = re.search(objeto, resto)
        if alvo and not _OUTRA_COISA.search(resto[: alvo.start()]):
            return True
    return False


def assuntos(tipo: str, assunto: str) -> set[str]:
    """O que o aviso diz, pelo tipo e pelo assunto do IPE."""
    s = re.sub(r"\s+", " ", assunto.lower())
    out = set()
    if _depois(s, _REFAZER, _DEMONSTRACOES, 70) or _depois(
        s, _DEMONSTRACOES, r"(?:reapresentad|refeit|republicad)", 40
    ):
        out.add("refazimento")
    if _depois(s, _ADIAR, _DEMONSTRACOES, 90) or _depois(s, _DEMONSTRACOES, _ADIAR, 60):
        out.add("adiamento")
    elif _depois(s, _MUDAR_A_DATA, _DEMONSTRACOES, 90) and "antecip" not in s:
        out.add("mudanca_de_data")
    auditor = re.search(_TROCAR + r"([^|]{0,60}?)\bauditor", s)
    if tipo.startswith("Mudança de Auditor") or (auditor and "comit" not in auditor.group(1) and "interna" not in s):
        out.add("troca_de_auditor")
    return out


def le_avisos(ano: int, pasta: Path) -> pd.DataFrame:
    """Um aviso por linha e por assunto da regra: a companhia, o dia da entrega e o assunto (o texto dele não sai
    daqui). As mesmas linhas do produto (`chiocca.v2.ipe`): fatos relevantes e comunicados, um por documento, só os
    entregues até 31/12/2024; as outras são descartadas logo depois de ler."""
    if not ipe.PRIMEIRO_ANO <= ano <= ipe.ULTIMO_ANO:
        raise lacre.ExercicioLacrado(ano)
    with zipfile.ZipFile(ipe.arquivo(ano, pasta)) as z:
        [nome] = [n for n in z.namelist() if n.endswith(".csv")]
        bruto = z.read(nome).decode("latin1")
    t = pd.read_csv(io.StringIO(bruto), sep=";", dtype=str, keep_default_na=False, usecols=[*ipe.COLUNAS, "Tipo"])
    t = t[t.Categoria.isin(list(ipe.CATEGORIAS)) & (t.Data_Entrega.str[:10] <= tabelas_cvm.DATA_MAXIMA)]
    colunas = zip(t.Link_Download, t.Categoria, t.Assunto, t.Data_Entrega, strict=True)
    t = t.assign(documento=[ipe.id_documento(*c) for c in colunas]).drop_duplicates("documento")
    linhas = [
        {"cd_cvm": str(c).strip().lstrip("0"), "data": str(d)[:10], "assunto": a}
        for c, d, tp, s in zip(t.Codigo_CVM, t.Data_Entrega, t.Tipo, t.Assunto, strict=True)
        for a in sorted(assuntos(tp, s))
    ]
    return pd.DataFrame(linhas, columns=["cd_cvm", "data", "assunto"])


# ----------------------------------------------------------------------------------------------------------------------
# A janela, o tamanho de efeito e a máscara


def na_janela(universo: pd.DataFrame, eventos: pd.DataFrame, depois: bool = True) -> pd.Series:
    """Se a companhia tem um acontecimento nos 12 meses depois do corte (ou, sem `depois`, nos 12 meses até ele). Até o
    corte só conta o que já era público nele: a coluna `publica_em`, se houver, ou o próprio dia."""
    publicos = eventos.publica_em if "publica_em" in eventos else eventos.data
    dias = {str(c): list(zip(g.data, g.publico, strict=True))
            for c, g in eventos.assign(publico=publicos).groupby("cd_cvm")}  # fmt: skip
    out = []
    for e in universo.itertuples():
        corte = str(e.data_corte)
        c = date.fromisoformat(corte)
        ini, fim = (corte, um_ano_depois(corte)) if depois else (_fim_do_mes(c.year - 1, c.month).isoformat(), corte)
        out.append(any(ini < d <= fim and (depois or p <= corte) for d, p in dias.get(str(e.cd_cvm), ())))
    return pd.Series(out, index=universo.index, dtype=bool)


def _binomial(n: int, p: float) -> tuple[np.ndarray, np.ndarray]:
    """Os valores prováveis de uma binomial (até 9 desvios da média) e a chance de cada um."""
    media, desvio = n * p, (n * p * (1 - p)) ** 0.5
    k = np.arange(max(0, int(media - 9 * desvio) - 2), min(n, int(media + 9 * desvio) + 3) + 1)
    if p <= 0.0:
        return np.array([0]), np.array([1.0])
    combina = np.array([lgamma(n + 1) - lgamma(x + 1) - lgamma(n - x + 1) for x in k.tolist()])
    return k, np.exp(combina + k * np.log(p) + (n - k) * np.log1p(-p))


def poder(n: int, eventos: int, razao: float) -> float:
    """A chance de o teste ver a razão: diferença das taxas dividida pelo erro de 1,645 ou mais, com 10% em alerta."""
    n1 = round(PARTE_EM_ALERTA * n)
    n0 = n - n1
    fora = eventos / n / (PARTE_EM_ALERTA * razao + 1 - PARTE_EM_ALERTA)
    if razao * fora >= 1.0:
        return 0.0
    (x1, c1), (x0, c0) = _binomial(n1, razao * fora), _binomial(n0, fora)
    t1, t0 = x1[:, None] / n1, x0[None, :] / n0
    erro = np.sqrt(t1 * (1 - t1) / n1 + t0 * (1 - t0) / n0)
    return float(((t1 - t0 >= CRITERIO * erro) & (t1 > t0)) @ c0 @ c1)


def menor_razao(n: int, eventos: int) -> float | None:
    """A menor razão, de 0,1 em 0,1, que o teste veria 8 vezes em 10; None se nem a maior possível (até 50 vezes)."""
    if n < 20 or eventos <= 0:
        return None
    folga = eventos / n - PARTE_EM_ALERTA
    maior = RAZAO_MAXIMA if folga <= 0 else min(RAZAO_MAXIMA, 0.999 * (1 - PARTE_EM_ALERTA) / folga)
    baixo, alto = 10, int(maior * 10)
    if alto <= baixo or poder(n, eventos, alto / 10) < PODER:
        return None
    while alto - baixo > 1:  # o poder cresce com a razão
        meio = (baixo + alto) // 2
        baixo, alto = (baixo, meio) if poder(n, eventos, meio / 10) >= PODER else (meio, alto)
    return alto / 10


MENOS_DE_5, OCULTO = "menos de 5", "oculto"


def mascara(n: int) -> int | str:
    """A máscara do projeto: 0 fica 0; de 1 a 4, "menos de 5"."""
    return MENOS_DE_5 if 0 < n < 5 else n


def mascara_da_serie(d: Mapping[str, int]) -> dict[str, int | str]:
    """A máscara numa série com o total ao lado. O que está escondido não pode sair pela diferença: enquanto só um valor
    de 1 a 4 couber num escondido, o menor dos visíveis também é escondido ("oculto", que é 5 ou mais)."""
    out = {k: mascara(v) for k, v in d.items()}
    while True:
        pequenos = sum(v == MENOS_DE_5 for v in out.values())
        ocultos = sum(v == OCULTO for v in out.values())
        soma = sum(d[k] for k, v in out.items() if isinstance(v, str))
        maior = min(4, soma - (pequenos - 1) - 5 * ocultos)
        menor = 1 if ocultos else max(1, soma - 4 * (pequenos - 1))
        visiveis = [k for k, v in out.items() if isinstance(v, int) and v >= 5]
        if not pequenos or not visiveis or menor < maior:
            return out
        out[min(visiveis, key=lambda k: d[k])] = OCULTO


# ----------------------------------------------------------------------------------------------------------------------
# A contagem


def _janela(d: pd.DataFrame, escondido: bool = False) -> dict[str, Any]:
    """Os totais de uma janela e o tamanho de efeito que o teste veria nela."""
    n, k = len(d), int(d.evento.sum())
    visivel = not escondido and (k == 0 or k >= 5)
    return {
        "empresa_anos": n, "companhias": int(d.cd_cvm.nunique()), "acontecimentos": OCULTO if escondido else mascara(k),
        "taxa": round(k / n, 4) if n and visivel else None,
        "menor_razao_que_o_teste_veria": menor_razao(n, k) if visivel else None,
    }  # fmt: skip


def resume(universo: pd.DataFrame, coberta: pd.Series, evento: pd.Series) -> dict[str, Any]:
    """A cobertura por exercício, os acontecimentos e o tamanho de efeito de cada janela."""
    u = universo.assign(coberta=coberta.astype(bool), evento=(coberta & evento).astype(bool))
    cobertura = {a: int(u[u.exercicio == a].coberta.sum()) for a in EXERCICIOS}
    por_ano = {a: int(u[u.exercicio == a].evento.sum()) for a in EXERCICIOS}
    fora = [a for a in EXERCICIOS if not any(a in anos for anos in JANELAS.values())]
    serie: dict[str, int | str] = {}
    for anos in [*JANELAS.values(), *([a] for a in fora)]:
        serie |= mascara_da_serie({str(a): por_ano[a] for a in anos}) if len(anos) > 1 else {
            str(a): mascara(por_ano[a]) for a in anos}  # fmt: skip
    # o total de todos entregaria, pela diferença, a parte que tiver de 1 a 4
    partes = [sum(por_ano[a] for a in anos) for anos in JANELAS.values()] + [por_ano[a] for a in fora]
    so = u[u.coberta]
    janelas = {"todos": _janela(so, escondido=any(0 < v < 5 for v in partes))}
    janelas |= {nome: _janela(so[so.exercicio.isin(list(anos))]) for nome, anos in JANELAS.items()}
    return {
        "cobertura_por_exercicio": {str(a): n for a, n in cobertura.items()},
        "acontecimentos_por_exercicio": {str(a): serie[str(a)] for a in EXERCICIOS},
        "janelas": janelas,
    }  # fmt: skip


def repetem(c: Mapping[str, Any]) -> bool:
    """As reapresentações do trimestre são quase as mesmas que as republicações anuais?"""
    return bool(c["tambem_republicou_o_ano"] >= QUASE_AS_MESMAS * c["reapresentou_o_itr"])


def cruza_com_o_ano(itr: pd.DataFrame, anual: pd.DataFrame, so_queda: bool) -> dict[str, Any]:
    """O quanto as reapresentações do trimestre repetem as republicações anuais do mesmo exercício (item 5e), nas
    empresa-anos em que dá para ver as duas."""
    chaves = ["cd_cvm", "exercicio", "dt_refer"]  # a companhia que muda a data do balanço tem dois no mesmo exercício
    visiveis = anual[anual.situacao == base.OK]
    j = itr[itr.trimestres_comparados > 0].merge(visiveis, on=chaves, suffixes=("", "_ano"))
    t = j.grupo.eq(QUEDA) if so_queda else j.grupo.notna()
    a = j.grupo_ano.eq(QUEDA) if so_queda else j.grupo_ano.notna()
    os_dois = int((t & a).sum())
    c: dict[str, Any] = {"empresa_anos": len(j), "reapresentou_o_itr": int(t.sum()), "republicou_o_ano": int(a.sum()),
                         "tambem_republicou_o_ano": os_dois}  # fmt: skip
    c["parte_do_itr_que_repete"] = round(os_dois / int(t.sum()), 3)
    c["parte_do_ano_que_repete"] = round(os_dois / int(a.sum()), 3)
    c["quase_as_mesmas"] = repetem(c)
    return c


PARTES_DO_PROBLEMA = ("dfp_reentregue", "dfp_seguinte_atrasada", "itr_seguinte_atrasado", "aviso_de_refazimento",
                      "aviso_de_adiamento")  # fmt: skip


def partes_do_problema(e: pd.DataFrame, refazimento: pd.Series, adiamento: pd.Series) -> dict[str, pd.Series]:
    """As partes do desfecho "problema no documento", nos 12 meses depois do corte."""
    colunas = (e.dfp_reentregue_depois, e.dfp_seguinte_atrasada, e.itr_seguinte_atrasado, refazimento, adiamento)
    return {nome: c.astype(bool) for nome, c in zip(PARTES_DO_PROBLEMA, colunas, strict=True)}


def problema_no_documento(partes: Mapping[str, pd.Series]) -> pd.Series:
    return pd.concat(list(partes.values()), axis=1).any(axis=1)


def sem_a_anual(ano: pd.DataFrame) -> pd.Series:
    """As empresa-anos em que dá para ver a republicação anual do exercício e ela não houve."""
    return ano.situacao.eq(base.OK) & ano.grupo.isna()


def desfechos_novos(universo: pd.DataFrame, com_o_trimestre: pd.Series, queda: pd.Series, sem_anual: pd.Series,
                    partes: Mapping[str, pd.Series]) -> dict[str, Any]:  # fmt: skip
    """Os dois desfechos que ainda não foram medidos contra nada, sem quem republicou o ano, e o quanto um repete o
    outro."""
    documento, os_dois_visiveis = problema_no_documento(partes), com_o_trimestre & sem_anual
    t, d = queda & os_dois_visiveis, documento & os_dois_visiveis
    return {
        "trimestre_para_menos": resume(universo, os_dois_visiveis, queda),
        "problema_no_documento": resume(universo, sem_anual, documento),
        "partes_do_problema": {nome: mascara(int((p & sem_anual).sum())) for nome, p in partes.items()},
        "os_dois_juntos": {"empresa_anos": int(os_dois_visiveis.sum()), "trimestre_para_menos": mascara(int(t.sum())),
                           "problema_no_documento": mascara(int(d.sum())), "os_dois": mascara(int((t & d).sum()))},
    }  # fmt: skip


def _sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _todos(funcao: Any, anos: Iterable[int], pasta: Path) -> list[pd.DataFrame]:
    with ProcessPoolExecutor(max_workers=3) as ex:
        return list(ex.map(partial(funcao, pasta=pasta), anos))


def conta(privados: Path) -> dict[str, Any]:
    """Tudo: a cobertura, os acontecimentos e o tamanho de efeito de cada fonte."""
    republicacoes.confere_entradas(republicacoes.entradas_guardadas())
    avaliadas, tabela = republicacoes.le_avaliadas(), republicacoes.le_empresa_ano()
    universo = avaliadas.merge(tabela, on=["exercicio", "cd_cvm", "dt_refer"], how="left")[UNIVERSO]
    universo = universo.astype({"cd_cvm": str}).reset_index(drop=True)
    pastas = {k: privados / v for k, v in COPIAS.items()}
    todas = pd.Series(True, index=universo.index)
    ultimo = lacre.ULTIMO_EXERCICIO_LIBERADO

    itrs = dict(zip(range(PRIMEIRO_ITR, ultimo + 1), _todos(le_itr, range(PRIMEIRO_ITR, ultimo + 1), pastas["itr"])))
    pares = pd.concat([compara_trimestres(itrs[a], itrs[a + 1]) for a in range(PRIMEIRO_ITR, ultimo)])
    itr = por_empresa_ano(universo, pares)
    coberta = itr.trimestres_comparados > 0
    anual = republicacoes.empresa_anos(avaliadas, tabela).astype({"cd_cvm": str})
    com_o_ano = universo.merge(anual, on=["cd_cvm", "exercicio", "dt_refer"], how="left")
    ano_visivel = com_o_ano.situacao.eq(base.OK)
    so_no_trimestre = itr.grupo.notna() & com_o_ano.grupo.isna()

    dfp_entregas = pd.concat(_todos(le_entregas_da_dfp, range(2010, ultimo + 1), pastas["dfp"]))
    itr_entregas = pd.concat(_todos(le_entregas_do_itr, range(PRIMEIRO_ITR, ultimo + 1), pastas["itr"]))
    e = entregas_por_empresa_ano(universo, dfp_entregas, itr_entregas, le_registros(pastas["cadastro"]))
    com_itr = universo.exercicio >= PRIMEIRO_ITR

    fca = pd.concat(_todos(le_fca, range(2010, ultimo + 2), pastas["fca"]))
    firmas, trocas = anos_com_firma(fca), trocas_de_firma(fca)
    cedo = trocas[trocas.antes_do_rodizio]

    def com_fca(primeiro: int) -> pd.Series:
        """A companhia tem a firma no FCA dos dois anos em que a janela cai."""
        pares_de_anos = zip(universo.cd_cvm, universo.exercicio, strict=True)
        tem = [{(c, a + primeiro), (c, a + primeiro + 1)} <= firmas for c, a in pares_de_anos]
        return pd.Series(tem, index=universo.index)

    avisos = pd.concat(_todos(le_avisos, range(ipe.PRIMEIRO_ANO, ipe.ULTIMO_ANO + 1), pastas["ipe"]))

    def aviso(assunto: str, depois: bool = True) -> pd.Series:
        return na_janela(universo, avisos[avisos.assunto == assunto], depois)

    situacoes, comparados = Counter(pares.situacao), pares[pares.situacao == COMPARADO]
    as_duas = comparados.contas.eq("as_duas").groupby(comparados.dt_refer.str[:4]).mean()
    arquivos = [tabelas_cvm.arquivo("itr", a, pastas["itr"]) for a in itrs]
    return {
        "o_que_e": "os dados novos do item 5 da decisão de Roberto de 25/12/2026: a cobertura, os acontecimentos e o "
        "tamanho de efeito que um teste veria; nenhum alerta, sinal ou candidata é cruzado com desfecho",
        "gerado_por": "python -m chiocca.v2.dados_novos",
        "universo": {"empresa_anos": len(universo), "companhias": int(universo.cd_cvm.nunique()),
                     "por_exercicio": {str(a): int(n) for a, n in universo.groupby("exercicio").size().items()}},
        "itr": {
            "arquivos": {p.name: _sha256(p) for p in arquivos},
            "documentos_por_ano": {str(a): len(t[["cd_cvm", "dt_refer"]].drop_duplicates()) for a, t in itrs.items()},
            "companhias_por_ano": {str(a): int(t.cd_cvm.nunique()) for a, t in itrs.items()},
            "trimestres": {"pares": len(pares), **{s: int(situacoes[s]) for s in SITUACOES},
                           "contas": {c: int(comparados.contas.eq(c).sum()) for c in CONTAS}},
            "parte_com_as_duas_contas_por_ano": {str(a): round(float(v), 3) for a, v in as_duas.items()},
            "grupos_na_empresa_ano": {g: int(itr.grupo.eq(g).sum()) for g in (QUEDA, SO_AUMENTO, ESCALA)},
            "com_diferenca_acima_da_tolerancia": int(itr.acima_da_tolerancia.sum()),
            "com_a_republicacao_anual": {"todas": cruza_com_o_ano(itr, anual, False),
                                         "queda": cruza_com_o_ano(itr, anual, True)},
        },
        "depois_do_corte": {
            "itr_reapresentado": resume(universo, coberta, itr.grupo.notna()),
            "itr_reapresentado_para_menos": resume(universo, coberta, itr.grupo.eq(QUEDA)),
            "itr_reapresentado_sem_republicacao_anual": resume(universo, coberta & ano_visivel, so_no_trimestre),
            "dfp_reentregue": resume(universo, todas, e.dfp_reentregue_depois),
            "itr_reentregue": resume(universo, com_itr, e.itr_reentregue_depois),
            "dfp_seguinte_atrasada": resume(universo, e.tem_dfp_seguinte, e.dfp_seguinte_atrasada),
            "itr_seguinte_atrasado": resume(universo, e.tem_itr_seguinte, e.itr_seguinte_atrasado),
            "troca_de_firma": resume(universo, com_fca(1), na_janela(universo, trocas)),
            "troca_de_firma_antes_do_rodizio": resume(universo, com_fca(1), na_janela(universo, cedo)),
            **{f"aviso_de_{a}": resume(universo, todas, aviso(a)) for a in ASSUNTOS},
        },
        "para_comparar": {"republicacao_anual_para_menos": resume(universo, ano_visivel, com_o_ano.grupo.eq(QUEDA))},
        "desfechos_novos": desfechos_novos(
            universo, coberta, itr.grupo.eq(QUEDA), sem_a_anual(com_o_ano),
            partes_do_problema(e, aviso("refazimento"), aviso("adiamento")),
        ),
        "ate_o_corte": {
            "atraso": resume(universo, todas, e.atraso_ate_o_corte),
            "reentrega": resume(universo, todas, e.reentrega_ate_o_corte),
            "troca_de_firma": resume(universo, com_fca(0), na_janela(universo, trocas, depois=False)),
            "troca_de_firma_antes_do_rodizio": resume(universo, com_fca(0), na_janela(universo, cedo, depois=False)),
            **{f"aviso_de_{a}": resume(universo, todas, aviso(a, depois=False)) for a in ASSUNTOS},
        },
        "todas_as_companhias": {
            "trocas_de_firma": len(trocas), "trocas_antes_do_rodizio": len(cedo),
            "avisos": {a: {"avisos": int((avisos.assunto == a).sum()),
                           "companhias": int(avisos[avisos.assunto == a].cd_cvm.nunique())} for a in ASSUNTOS},
        },
    }  # fmt: skip


def le_entregas_da_dfp(ano: int, pasta: Path) -> pd.DataFrame:
    return le_entregas("dfp", ano, pasta)


def le_entregas_do_itr(ano: int, pasta: Path) -> pd.DataFrame:
    return le_entregas("itr", ano, pasta)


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
