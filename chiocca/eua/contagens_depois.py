"""Contagens da auditoria do estudo dos EUA, depois do resultado (revisão de Roberto da passada 1, 29/11/2026).

Só contagens de implementação, sem o desfecho e sem nenhuma relação entre sinal e 8-K: os casos afetados pelas
restrições do código que o texto não escrevia (achado EUA-06, itens a, b, d e e), a regra da conta repetida da emenda 8
do estudo 1, que o código dos EUA não aplica (vale o primeiro valor na ordem do arquivo, regra (i)), e a cobertura do
M-score e a composição dos alertas do v1 (achado EUA-03), lidas dos sinais da tabela, sem a coluna do desfecho. Fica fora
dos arquivos registrados; não muda o código congelado, o resultado nem os relatórios, e não roda o estudo de novo.

As tags de minoritários do item (e) foram escritas aqui antes de qualquer contagem (`TAGS_MINORITARIOS`).

Divisão das empresa-anos da reserva com minoritários em outra tag (decisão de Roberto de 29/11/2026, depois das
contagens): só com as tags de `TAGS_MINORITARIOS`, sem acrescentar nenhuma, separadas pela definição da taxonomia us-gaap
em minoritário dentro do patrimônio líquido (`MINORITARIOS_NO_PATRIMONIO`) e patrimônio temporário (`MINORITARIOS_
TEMPORARIOS`, as "redeemable"), classificação escrita antes de rodar a divisão. Sem alerta e sem desfecho.

Uso: python -m chiocca.eua.contagens_depois                 (grava docs/eua_depois_do_resultado_contagens.json)
     python -m chiocca.eua.contagens_depois --minoritarios  (grava docs/eua_depois_do_resultado_minoritarios.json)
"""

from __future__ import annotations

import io
import json
import sys
import zipfile
from collections import defaultdict
from collections.abc import Iterable
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

from chiocca.base import RAIZ
from chiocca.eua import estudo, fsds, itens, mapa, sec

SAIDA = RAIZ / "docs" / "eua_depois_do_resultado_contagens.json"
FORMULARIOS_DE_TRANSICAO = ("10-KT", "10-KT/A")
TAGS_MINORITARIOS = (
    "MinorityInterest",
    "RedeemableNoncontrollingInterestEquityCarryingAmount",
    "RedeemableNoncontrollingInterestEquityCommonCarryingAmount",
    "RedeemableNoncontrollingInterestEquityPreferredCarryingAmount",
    "MinorityInterestInLimitedPartnerships",
    "MinorityInterestInOperatingPartnerships",
    "MinorityInterestInPreferredUnitHolders",
    "MinorityInterestInJointVentures",
)
# Pela definição da taxonomia us-gaap: as cinco primeiras são a parte dos minoritários no patrimônio líquido; as
# "redeemable" são patrimônio temporário, fora do patrimônio líquido (escrito antes de rodar a divisão).
MINORITARIOS_NO_PATRIMONIO = (
    "MinorityInterest",
    "MinorityInterestInLimitedPartnerships",
    "MinorityInterestInOperatingPartnerships",
    "MinorityInterestInPreferredUnitHolders",
    "MinorityInterestInJointVentures",
)
MINORITARIOS_TEMPORARIOS = (
    "RedeemableNoncontrollingInterestEquityCarryingAmount",
    "RedeemableNoncontrollingInterestEquityCommonCarryingAmount",
    "RedeemableNoncontrollingInterestEquityPreferredCarryingAmount",
)
SAIDA_MINORITARIOS = RAIZ / "docs" / "eua_depois_do_resultado_minoritarios.json"
TAGS_PASSIVO = (mapa.PASSIVO, mapa.PASSIVO_E_PL, *mapa.EQUITY_COM_MINORITARIOS)
COLUNAS_TABELA = ["cd_cvm", "periodo", "exercicio", "amostra", "versao", "sic", "data_anterior"]
COLUNAS_V1 = ["amostra", "exercicio", "mscore", "LVGI_motivo", "SGAI_motivo", "alerta_mscore", "alerta_dpo", "alerta_juro",
              "avaliada", "em_alerta"]  # fmt: skip
DESCRICOES_BR = RAIZ / "docs" / "motor_v2_descricoes.json"


def _sim(x: pd.Series) -> pd.Series:
    return x.astype(str).str.strip() == "True"


def composicao_do_v1(t: pd.DataFrame) -> dict[str, int]:
    """EUA-03: nas não financeiras de 2011 a 2024, a cobertura do M-score, as duas contas que mais faltam, o M acima de
    -1,78 nas calculáveis e os alertas do v1 por regra. Só os sinais; a coluna do desfecho não é lida."""
    nf = t[
        (t.amostra == estudo.AMOSTRA_NF)
        & t.exercicio.astype(int).between(estudo.EXERCICIOS.start, estudo.EXERCICIOS.stop - 1)
    ]
    calc = nf[nf.mscore.notna()]
    a = nf[_sim(nf.em_alerta)]
    m, d, j = _sim(a.alerta_mscore), _sim(a.alerta_dpo), _sim(a.alerta_juro)
    n = m.astype(int) + d.astype(int) + j.astype(int)
    return {"nao_financeiras": len(nf), "mscore_calculavel": len(calc),
            "sem_emprestimos_lp": int((nf.LVGI_motivo == "conta_ausente:emprestimos_lp").sum()),
            "sem_despesas_vendas": int((nf.SGAI_motivo == "conta_ausente:despesas_vendas").sum()),
            "mscore_acima_de_menos_1_78": int(_sim(calc.alerta_mscore).sum()), "avaliadas_v1": int(_sim(nf.avaliada).sum()),
            "em_alerta_v1": len(a), "so_dpo": int(((n == 1) & d).sum()), "so_juro": int(((n == 1) & j).sum()),
            "so_mscore": int(((n == 1) & m).sum()), "mais_de_um": int((n > 1).sum()), "sem_regra": int((n == 0).sum())}  # fmt: skip


def cobertura_brasil(caminho: Path = DESCRICOES_BR) -> dict[str, int]:
    """O M-score do v1 no Brasil, das descrições registradas do motor v2 (`docs/motor-v2-descricoes.md`)."""
    d = json.loads(caminho.read_text(encoding="utf-8"))["depi_dva"]
    return {"nao_financeiras": int(d["empresa_anos_nf"]), "mscore_calculavel": int(d["mscore_v1"])}


def ler_tabela(caminho: Path = estudo.TABELA) -> pd.DataFrame:
    """Só as colunas da amostra e da versão usada; nenhum sinal, alerta ou desfecho."""
    return pd.read_csv(caminho, usecols=COLUNAS_TABELA, dtype=str, keep_default_na=False)


def sic_nao_numerica(t: pd.DataFrame) -> dict[str, int]:
    """Item (b): empresa-anos com versão usada e SIC vazia ou não numérica (contadas como não financeiras)."""
    com_versao = t[t.versao != ""]
    ruim = com_versao[~com_versao.sic.str.fullmatch(r"\d+")]
    amostra = ruim[ruim.exercicio.astype(int).between(estudo.EXERCICIOS.start, estudo.EXERCICIOS.stop - 1)]
    return {"empresa_anos_com_versao": len(ruim), "na_amostra_2011_2024": len(amostra),
            "nao_financeiras_na_amostra": int((amostra.amostra == estudo.AMOSTRA_NF).sum())}  # fmt: skip


def transicao(subs: Iterable[pd.DataFrame], exercicios: range = estudo.EXERCICIOS) -> dict[str, int]:
    """Item (a): 10-KT e 10-KT/A com data de referência nos exercícios, e as empresa-anos que só têm o 10-KT."""
    kt: set[tuple[str, str]] = set()
    k: set[tuple[str, str]] = set()
    entregas = 0
    for s in subs:
        p = s.period.astype(str)
        ok = p.str.fullmatch(r"\d{8}") & p.str[:4].isin([str(a) for a in exercicios])
        t = s[ok & s.form.isin(FORMULARIOS_DE_TRANSICAO)]
        entregas += len(t)
        kt |= set(zip(t.cik, t.period))
        o = s[ok & (s.form == "10-K")]
        k |= set(zip(o.cik, o.period))
    return {"entregas_10kt": entregas, "empresa_anos_com_10kt": len(kt), "empresa_anos_so_com_10kt": len(kt - k)}


def oito_k_de_varias_companhias(linhas: Iterable[dict[str, Any]]) -> dict[str, int]:
    """Item (d): os 8-K e 8-K/A com o item 4.02 (desde 2004, até 30/04/2026) entregues em nome de mais de um CIK."""
    ciks: dict[str, set[int]] = defaultdict(set)
    for x in linhas:
        if x["form"] in ("8-K", "8-K/A") and itens.tem_item(x["itens"]):
            ciks[x["adsh"]].add(int(x["cik"]))
    varias = {a: c for a, c in ciks.items() if len(c) > 1}
    return {"entregas_com_o_item": len(ciks), "entregas_de_mais_de_um_cik": len(varias),
            "linhas_companhia_entrega_nessas": sum(len(c) for c in varias.values())}  # fmt: skip


def passivo_e_repetidas(num: pd.DataFrame, versoes: pd.DataFrame) -> pd.DataFrame:
    """Por versão usada: a regra do passivo total em t (item e), se há minoritários informados em t e se alguma tag do
    mapa tem fatos repetidos com valores diferentes em t ou t-1 (emenda 8 do estudo 1). `versoes`: versao, periodo,
    data_anterior."""
    f = mapa.proprios(num[num.adsh.isin(set(versoes.versao))])
    f = f[f.version.str.startswith("us-gaap") & (f.uom == "USD")]
    per = dict(zip(versoes.versao, versoes.periodo))
    ant = dict(zip(versoes.versao, versoes.data_anterior))
    em_t = f[(f.ddate.to_numpy() == f.adsh.map(per).to_numpy()) & (f.qtrs == "0")]
    presentes = em_t[em_t.tag.isin(TAGS_PASSIVO)].groupby("adsh").tag.apply(set).to_dict()
    minor = em_t[em_t.tag.isin(TAGS_MINORITARIOS) & (em_t.v != 0)].groupby("adsh").tag.apply(set).to_dict()
    nas_datas = f[f.tag.isin(mapa.TAGS_DO_MAPA)
                  & ((f.ddate.to_numpy() == f.adsh.map(per).to_numpy()) | (f.ddate.to_numpy() == f.adsh.map(ant).to_numpy()))]  # fmt: skip
    distintos = nas_datas.groupby(["adsh", "tag", "ddate", "qtrs"]).v.nunique()
    repetidas = distintos[distintos > 1].reset_index().groupby("adsh").tag.apply(set).to_dict()
    linhas = []
    for a in versoes.versao:
        p = presentes.get(a, set())
        if mapa.PASSIVO in p:
            regra = "Liabilities"
        elif mapa.PASSIVO_E_PL in p and mapa.EQUITY_COM_MINORITARIOS[0] in p:
            regra = "diferenca_com_minoritarios"
        elif mapa.PASSIVO_E_PL in p and mapa.EQUITY_COM_MINORITARIOS[1] in p:
            regra = "diferenca_sem_minoritarios"
        else:
            regra = "nao_calculavel"
        linhas.append({"versao": a, "regra_passivo": regra, "minoritarios_em_t": bool(minor.get(a)),
                       "tags_minoritarios_em_t": ";".join(sorted(minor.get(a, set()))),
                       "tags_repetidas": ";".join(sorted(repetidas.get(a, set())))})  # fmt: skip
    return pd.DataFrame(linhas)


def resumo_passivo_e_repetidas(r: pd.DataFrame, t: pd.DataFrame) -> dict[str, Any]:
    x = r.merge(t[["versao", "exercicio", "amostra"]], on="versao", how="left")
    nf = x[
        (x.amostra == estudo.AMOSTRA_NF)
        & x.exercicio.astype(int).between(estudo.EXERCICIOS.start, estudo.EXERCICIOS.stop - 1)
    ]
    sem = nf[nf.regra_passivo == "diferenca_sem_minoritarios"]
    return {
        "nao_financeiras_na_amostra": len(nf),
        "regra_do_passivo_total": {k: int(v) for k, v in nf.regra_passivo.value_counts().sort_index().items()},
        "reserva_sem_minoritarios": len(sem),
        "reserva_sem_minoritarios_com_minoritarios_em_outra_tag": int(sem.minoritarios_em_t.sum()),
        "com_tag_do_mapa_repetida_com_valores_diferentes": int((nf.tags_repetidas != "").sum()),
    }


def _da_reserva_com_minoritarios(r: pd.DataFrame, t: pd.DataFrame) -> pd.DataFrame:
    x = r.merge(t[["versao", "exercicio", "amostra"]], on="versao", how="left")
    nf = x[
        (x.amostra == estudo.AMOSTRA_NF)
        & x.exercicio.astype(int).between(estudo.EXERCICIOS.start, estudo.EXERCICIOS.stop - 1)
    ]
    return nf[(nf.regra_passivo == "diferenca_sem_minoritarios") & nf.minoritarios_em_t]


def divisao_minoritarios(r: pd.DataFrame, t: pd.DataFrame) -> dict[str, Any]:
    """Das não financeiras pela reserva com minoritários em outra tag: quantas têm minoritário dentro do patrimônio
    líquido, quantas só patrimônio temporário, e quantas têm cada tag (uma empresa-ano pode ter mais de uma)."""
    sem = _da_reserva_com_minoritarios(r, t)
    tags = [set(x.split(";")) for x in sem.tags_minoritarios_em_t]
    if any(not ts or not ts <= set(TAGS_MINORITARIOS) for ts in tags):
        raise ValueError("tag fora de TAGS_MINORITARIOS")
    no_pl = sum(bool(ts & set(MINORITARIOS_NO_PATRIMONIO)) for ts in tags)
    return {"reserva_com_minoritarios_em_outra_tag": len(sem), "com_minoritario_no_patrimonio_liquido": no_pl,
            "so_patrimonio_temporario": len(sem) - no_pl,
            "por_tag": {tag: sum(tag in ts for ts in tags) for tag in TAGS_MINORITARIOS}}  # fmt: skip


def _sub(z: zipfile.ZipFile) -> pd.DataFrame:
    s = pd.read_csv(io.BytesIO(z.read("sub.txt")), sep="\t", dtype=str, keep_default_na=False)
    return s[["adsh", "cik", "form", "period"]]


def _por_versao(t: pd.DataFrame) -> tuple[pd.DataFrame, list[pd.DataFrame]]:
    versoes = t[(t.versao != "")][["versao", "periodo", "data_anterior"]]
    subs, partes = [], []
    for trimestre in fsds.TRIMESTRES:
        with zipfile.ZipFile(fsds.PASTA / f"{trimestre}.zip") as z:
            s = _sub(z)
            subs.append(s)
            alvo = set(s.adsh) & set(versoes.versao)
            if not alvo:
                continue
            blocos = []
            for b in pd.read_csv(z.open("num.txt"), sep="\t", dtype=str, keep_default_na=False, usecols=mapa.COLUNAS_NUM,
                                 chunksize=1_000_000, quoting=3):  # fmt: skip
                b = b[b.adsh.isin(alvo) & (b.tag.isin(mapa.TAGS_DO_MAPA) | b.tag.isin(TAGS_MINORITARIOS))]
                blocos.append(b)
            num = pd.concat(blocos, ignore_index=True)
            partes.append(passivo_e_repetidas(num, versoes[versoes.versao.isin(alvo)]))
    return pd.concat(partes, ignore_index=True), subs


def calcular() -> dict[str, Any]:
    t = ler_tabela()
    v1 = pd.read_csv(estudo.TABELA, usecols=COLUNAS_V1, low_memory=False)
    r, subs = _por_versao(t)
    return {
        "o_que_e": "contagens da auditoria do estudo dos EUA depois do resultado, sem o desfecho (EUA-03, EUA-06 e a "
        "regra da conta repetida da emenda 8 do estudo 1)",
        "a_10kt": transicao(subs),
        "b_sic_nao_numerica": sic_nao_numerica(t),
        "d_8k_de_varias_companhias": oito_k_de_varias_companhias(
            itens.entregas(formularios=("8-K", "8-K/A"), primeiro_ano=estudo.PRIMEIRO_ANO_DO_ITEM)),
        "e_passivo_e_repetidas": resumo_passivo_e_repetidas(r, t),
        "composicao_do_v1": composicao_do_v1(v1),
        "mscore_no_brasil": cobertura_brasil(),
        "tags_minoritarios": list(TAGS_MINORITARIOS),
        "execucao": {"inicio_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                     "tabela_sha256": sec.sha256(estudo.TABELA)},
    }  # fmt: skip


def calcular_minoritarios() -> dict[str, Any]:
    """A divisão por tag, conferida com as contagens já gravadas (a mesma reserva e o mesmo teto)."""
    t = ler_tabela()
    r, _ = _por_versao(t)
    d = divisao_minoritarios(r, t)
    gravado = json.loads(SAIDA.read_text(encoding="utf-8"))["e_passivo_e_repetidas"]
    if d["reserva_com_minoritarios_em_outra_tag"] != gravado["reserva_sem_minoritarios_com_minoritarios_em_outra_tag"]:
        raise SystemExit("a divisão não fecha com o teto gravado nas contagens")
    return {"o_que_e": "divisão por tag das empresa-anos da reserva do passivo total com minoritários em outra tag "
            "(EUA-06e), sem alerta e sem desfecho; só as tags escritas antes da primeira contagem",
            **d, "tags_no_patrimonio_liquido": list(MINORITARIOS_NO_PATRIMONIO),
            "tags_patrimonio_temporario": list(MINORITARIOS_TEMPORARIOS),
            "execucao": {"inicio_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                         "tabela_sha256": sec.sha256(estudo.TABELA)}}  # fmt: skip


if __name__ == "__main__":
    if sys.argv[1:] == ["--minoritarios"]:
        m = calcular_minoritarios()
        SAIDA_MINORITARIOS.write_text(json.dumps(m, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(json.dumps(m, ensure_ascii=False, indent=1))
    else:
        d = calcular()
        SAIDA.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(json.dumps({k: v for k, v in d.items() if k != "tags_minoritarios"}, ensure_ascii=False, indent=1))
