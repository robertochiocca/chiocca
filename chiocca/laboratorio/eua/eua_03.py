"""EUA-03 v1: conta ausente ou outra tag no M-score (ficha docs/laboratorio/experimentos/EUA-03-v1.json, aprovada por
Roberto em 30/11/2026). Exploratório, não registrado; só contagens, sem o desfecho.

Passos, pela ficha:
1. Refaz da tabela do cálculo único as contagens registradas do EUA-03 (50.255 não financeiras, 8.406 com o M-score
   calculável, 25.427 sem a dívida de longo prazo e 26.653 sem a SG&A); se uma não bater, para sem contar mais nada.
2. Lê, pela reserva, as tags candidatas e as do mapa que a classificação usa, só nas versões usadas.
3. Nas datas em que a conta do mapa falta (t, t-1 ou as duas), pela leitura congelada (`mapa.valores_do_mapa` e
   `mapa.contas`), classifica cada empresa-ano ausente no primeiro grupo que cobre todas essas datas (1, 2, 3, 4).
4. A cobertura do M-score por quintil de tamanho (ativo total na data de referência), por setor (SIC de 2 dígitos,
   com a regra dos grupos pequenos) e por exercício.
Só agregados vão para `docs/laboratorio/resultados/`; a tabela por empresa-ano fica em `resultados/laboratorio/`.

Uso: python -m chiocca.laboratorio.eua EUA-03 --rodar   (roda; recusa sem a ficha aprovada e commitada)
     python -m chiocca.laboratorio.eua.eua_03 --documentos   (regera os documentos do resultado, PT e EN)
"""

from __future__ import annotations

import math
import platform
import subprocess
import sys
from collections.abc import Mapping
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

from chiocca.base import RAIZ
from chiocca.eua import mapa
from chiocca.laboratorio import procedencia, registro, reserva, saida
from chiocca.laboratorio.eua.eua_03_textos import TEXTO_DO_RELATORIO

ID, VERSAO = "EUA-03", 1
REGISTRADO = {
    "nao_financeiras": 50_255,
    "mscore_calculavel": 8_406,
    "sem_emprestimos_lp": 25_427,
    "sem_despesas_vendas": 26_653,
}
NF = "nao_financeira"
COLUNAS = ["cik", "amostra", "sic", "versao", "periodo", "data_anterior", "mscore", "LVGI_motivo", "SGAI_motivo"]
MOTIVO_LP, MOTIVO_SGA = "conta_ausente:emprestimos_lp", "conta_ausente:despesas_vendas"

# Dívida de longo prazo: as listas da ficha, escritas antes de qualquer contagem.
TOTAL_DIVIDA = ("LongTermDebt", "LongTermDebtAndCapitalLeaseObligationsIncludingCurrentMaturities")
CORRENTE_DIVIDA = ("LongTermDebtCurrent", "LongTermDebtAndCapitalLeaseObligationsCurrent")
PARTES_DIVIDA = (
    "LongTermNotesPayable",
    "LongTermLineOfCredit",
    "SeniorLongTermNotes",
    "ConvertibleLongTermNotesPayable",
    "LongTermLoansPayable",
    "SecuredLongTermDebt",
    "UnsecuredLongTermDebt",
    "OtherLongTermDebtNoncurrent",
    "NotesPayableRelatedPartiesNoncurrent",
    "FinanceLeaseLiabilityNoncurrent",
)
LARGOS_DIVIDA = (
    "LongTermDebt",
    "LongTermDebtAndCapitalLeaseObligationsIncludingCurrentMaturities",
    "DebtLongtermAndShorttermCombinedAmount",
    "DebtInstrumentCarryingAmount",
)
# SG&A: as listas da ficha.
GA = "GeneralAndAdministrativeExpense"
VENDAS = ("SellingAndMarketingExpense", "SellingExpense", "MarketingAndAdvertisingExpense", "MarketingExpense")
OUTRA_SGA = "OtherSellingGeneralAndAdministrativeExpense"
LARGOS_SGA = ("OperatingExpenses", "CostsAndExpenses")
CANDIDATAS_DIVIDA = tuple(dict.fromkeys((*TOTAL_DIVIDA, *CORRENTE_DIVIDA, *PARTES_DIVIDA, *LARGOS_DIVIDA)))
CANDIDATAS_SGA = (GA, *VENDAS, OUTRA_SGA, *LARGOS_SGA)
# As tags do mapa congelado que a classificação usa: o ativo, a dívida de longo prazo, a SG&A e os juros.
DO_MAPA = (*mapa.SALDO["ativo_total"], *mapa.SALDO["emprestimos_lp"], mapa.SGA, *mapa.JUROS)
TAGS = tuple(dict.fromkeys((*DO_MAPA, *CANDIDATAS_DIVIDA, *CANDIDATAS_SGA)))
INTERMEDIARIA = f"{ID}-v{VERSAO}_empresa_anos.csv"
DOCUMENTOS = {
    "pt": RAIZ / "docs" / "laboratorio" / "resultados" / f"{ID}-v{VERSAO}.md",
    "en": RAIZ / "docs" / "en" / "lab" / "results" / f"{ID}-v{VERSAO}.md",
}

Valores = Mapping[tuple[str, str, str], float]


def valores_das_tags(
    num: pd.DataFrame, tags: frozenset[str] | set[str]
) -> dict[str, dict[tuple[str, str, str], float]]:
    """`mapa.valores_do_mapa` com outra lista de tags: as linhas da própria companhia, em dólar, us-gaap, o primeiro
    valor de cada (tag, data, qtrs). Com as tags do mapa, reproduz a função congelada (teste)."""
    f = mapa.proprios(num)
    f = f[f.version.str.startswith("us-gaap") & (f.uom == "USD") & f.tag.isin(tags)]
    f = f.drop_duplicates(["adsh", "tag", "ddate", "qtrs"], keep="first")
    out: dict[str, dict[tuple[str, str, str], float]] = {}
    for a, t, d, q, v in zip(f.adsh, f.tag, f.ddate, f.qtrs, f.v, strict=True):
        out.setdefault(a, {})[(t, d, q)] = float(v)
    return out


def _v(v: Valores, tag: str, data: str, fluxo: bool) -> float | None:
    return v.get((tag, data, "4" if fluxo else "0"))


def _primeiro(v: Valores, tags: tuple[str, ...], data: str, fluxo: bool) -> float | None:
    return next((x for t in tags if (x := _v(v, t, data, fluxo)) is not None), None)


def grupo_divida(v: Valores, data: str) -> int:
    """1: o mesmo conceito pela diferença (total com a parcela corrente menos a corrente, ou a total igual a zero);
    2: só partes não circulantes; 3: só um conceito mais largo; 4: nenhuma."""
    total, corrente = _primeiro(v, TOTAL_DIVIDA, data, False), _primeiro(v, CORRENTE_DIVIDA, data, False)
    if total is not None and (corrente is not None or total == 0):
        return 1
    if any(_v(v, t, data, False) is not None for t in PARTES_DIVIDA):
        return 2
    return 3 if any(_v(v, t, data, False) is not None for t in LARGOS_DIVIDA) else 4


def grupo_sga(v: Valores, data: str) -> int:
    """1: G&A mais uma tag de vendas; 2: só uma das partes (ou só a outra SG&A); 3: só um conceito mais largo;
    4: nenhuma."""
    ga, vendas = _v(v, GA, data, True), _primeiro(v, VENDAS, data, True)
    if ga is not None and vendas is not None:
        return 1
    if ga is not None or vendas is not None or _v(v, OUTRA_SGA, data, True) is not None:
        return 2
    return 3 if any(_v(v, t, data, True) is not None for t in LARGOS_SGA) else 4


def linha_de_base(t: pd.DataFrame) -> dict[str, int]:
    """As contagens registradas do EUA-03, refeitas da tabela (as regras de `contagens_depois.composicao_do_v1`)."""
    nf = t[t.amostra == NF]
    return {
        "nao_financeiras": len(nf),
        "mscore_calculavel": int(nf.mscore.notna().sum()),
        "sem_emprestimos_lp": int((nf.LVGI_motivo == MOTIVO_LP).sum()),
        "sem_despesas_vendas": int((nf.SGAI_motivo == MOTIVO_SGA).sum()),
    }


def _data(x: Any) -> str | None:
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return None
    return str(int(float(x)))


def classifica(nf: pd.DataFrame, v_mapa: Mapping[str, Valores], v_cand: Mapping[str, Valores]) -> pd.DataFrame:
    """Uma linha por empresa-ano não financeira: quintil, setor, M-score calculável e, para cada conta ausente, o grupo
    (o pior das datas em que falta), a falta de juros e as tags presentes nessas datas."""
    linhas = []
    for r in nf.itertuples(index=False):
        vm, vc = v_mapa.get(r.versao, {}), v_cand.get(r.versao, {})
        t, t1 = _data(r.periodo), _data(r.data_anterior)
        c_t = mapa.contas(vm, t)[0]
        x: dict[str, Any] = {
            "cik": r.cik,
            "exercicio": r.exercicio,
            "sic": r.sic,
            "ativo": c_t["ativo_total"],
            "mscore_calculavel": not pd.isna(r.mscore),
        }
        for conta, motivo, grupo, candidatas, fluxo in (
            ("emprestimos_lp", MOTIVO_LP, grupo_divida, CANDIDATAS_DIVIDA, False),
            ("despesas_vendas", MOTIVO_SGA, grupo_sga, CANDIDATAS_SGA, True),
        ):
            col = "LVGI_motivo" if conta == "emprestimos_lp" else "SGAI_motivo"
            if getattr(r, col) != motivo:
                continue
            faltam = [d for d in (t, t1) if mapa.contas(vm, d)[0][conta] is None]
            prefixo = "lp" if conta == "emprestimos_lp" else "sga"
            if not faltam:
                x[f"{prefixo}_grupo"] = "inconsistente"
            elif None in faltam:
                x[f"{prefixo}_grupo"] = "sem_data_t1"
            else:
                datas = [d for d in faltam if d is not None]
                x[f"{prefixo}_grupo"] = str(max(grupo(vc, d) for d in datas))
                x[f"{prefixo}_tags"] = sorted({c for d in datas for c in candidatas if _v(vc, c, d, fluxo) is not None})
                x[f"{prefixo}_zeros"] = sorted({c for d in datas for c in candidatas if _v(vc, c, d, fluxo) == 0})
            if conta == "emprestimos_lp":
                x["lp_sem_juros"] = c_t["despesas_financeiras"] is None
        linhas.append(x)
    out = pd.DataFrame(linhas)
    out["setor"] = out.sic.map(lambda s: None if pd.isna(s) else str(int(float(s))).zfill(4)[:2])
    q = pd.Series("sem_ativo", index=out.index, dtype=object)
    for _, g in out[out.ativo.notna()].groupby("exercicio"):
        q[g.index] = (pd.qcut(g.ativo.rank(method="first"), 5, labels=False) + 1).astype(str)
    out["quintil"] = q
    return out


def _conta(g: pd.DataFrame, coluna: str, valor: str) -> int:
    return int((g[coluna] == valor).sum()) if coluna in g else 0


def _contador(coluna: str, valor: str) -> saida.Medida:
    return lambda g: _conta(g, coluna, valor)


def _tabela_da_conta(linhas: pd.DataFrame, prefixo: str, candidatas: tuple[str, ...]) -> dict[str, Any]:
    col = f"{prefixo}_grupo"
    aus = linhas[linhas[col].notna()] if col in linhas else linhas.iloc[0:0]
    medidas: dict[str, saida.Medida] = {"empresa_anos": len}
    for g in ("1", "2", "3", "4", "sem_data_t1", "inconsistente"):
        medidas[f"grupo_{g}"] = _contador(col, g)
    if prefixo == "lp":
        medidas["grupo_4_sem_juros"] = lambda d: int(((d[col] == "4") & d.lp_sem_juros.astype(bool)).sum())
    por_quintil = saida.tabela(aus, ["quintil"], medidas)
    todas = saida.tabela(aus.assign(conjunto="todas"), ["conjunto"], medidas)

    def por_tag(d: pd.DataFrame, chave: str) -> dict[str, int]:
        lista = d[chave].dropna() if chave in d else []
        return {t: int(sum(t in x for x in lista)) for t in candidatas}

    tags = saida.tabela(
        aus.assign(conjunto="todas"),
        ["conjunto"],
        {
            "empresa_anos": len,
            "com_a_tag": lambda d: por_tag(d, f"{prefixo}_tags"),
            "com_valor_zero": lambda d: por_tag(d, f"{prefixo}_zeros"),
        },
    )
    return {"todas": todas, "por_quintil": por_quintil, "por_tag": tags}


def cobertura(linhas: pd.DataFrame) -> dict[str, Any]:
    medidas: dict[str, saida.Medida] = {
        "empresa_anos": len,
        "mscore_calculavel": lambda d: int(d.mscore_calculavel.sum()),
    }
    return {
        "por_quintil": saida.tabela(linhas, ["quintil"], medidas),
        "por_setor": saida.tabela(
            linhas.assign(setor=linhas.setor.fillna("sem_sic")), ["setor"], medidas, setor="setor"
        ),
        "por_exercicio": saida.tabela(linhas, ["exercicio"], medidas),
    }


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=RAIZ, capture_output=True, text=True, check=True).stdout.strip()


def rodar(caminho_ficha: Path) -> int:
    ficha = registro.le(caminho_ficha)
    inicio = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    origem = procedencia.arquivo("tabela_eua")
    t = reserva.le_tabela(COLUNAS, usa_desfecho=False, caminho=origem.caminho)
    obtido = linha_de_base(t)
    if obtido != REGISTRADO:
        print(
            f"{ID}: as contagens registradas não bateram; nada mais é contado."
            f"\n esperado {REGISTRADO}\n obtido {obtido}"
        )
        return 1
    print(f"{ID}: as quatro contagens registradas bateram: {obtido}")
    nf = t[t.amostra == NF]
    num = reserva.le_tags(TAGS, entregas=set(nf.versao.dropna()))
    v_mapa = mapa.valores_do_mapa(num)
    v_cand = valores_das_tags(num, frozenset((*CANDIDATAS_DIVIDA, *CANDIDATAS_SGA)))
    linhas = classifica(nf, v_mapa, v_cand)
    saida.grava_intermediario(linhas, INTERMEDIARIA)
    resultado = {
        "id": ID,
        "versao_da_ficha": VERSAO,
        "rotulo": ficha["rotulo"],
        "usa_desfecho": False,
        "linha_de_base": {"registrado": REGISTRADO, "refeito": obtido, "igual": True},
        "leitura_dos_grupos": {
            "pt": "cada empresa-ano ausente fica no primeiro grupo que cobre todas as datas em que a "
            "conta do mapa falta (o pior grupo dessas datas)",
            "en": "each missing company-year goes into the first group that covers every date at "
            "which the map account is missing (the worst group across those dates)",
        },
        "divida_lp": _tabela_da_conta(linhas, "lp", CANDIDATAS_DIVIDA),
        "sga": _tabela_da_conta(linhas, "sga", CANDIDATAS_SGA),
        "cobertura_do_mscore": cobertura(linhas),
        "execucao": {
            "commit": _git("rev-parse", "HEAD"),
            "python": platform.python_version(),
            "lock_sha256": procedencia.sha256(registro.LOCK),
            "inicio": inicio,
            "fim": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
            "entradas": {
                "tabela_eua": {"sha256": origem.sha256, "origem": origem.origem},
                "fsds": {
                    "sha256": procedencia.sha_registrado("fsds"),
                    "origem": "local",
                    "trimestres": len(reserva.TRIMESTRES),
                },
            },
        },
    }
    destino = saida.grava(resultado, registro.resultado_de(ficha))
    gera_documentos()
    print(f"{ID}: resultado gravado em {destino.relative_to(RAIZ)}")
    return 0


# ---- o documento gerado do resultado (PT e EN) ----

R: dict[str, dict[str, Any]] = {
    "pt": {
        "titulo": "Resultado do EUA-03, versão 1: conta ausente ou outra tag no M-score",
        "aviso": "**exploratório, não registrado.** Gerado por `python -m chiocca.laboratorio.eua.eua_03 --documentos` "
        "a partir de `{id}-v{v}.json`. Só contagens, sem o desfecho; o mapa congelado e o resultado registrado "
        'não mudam. Células com menos de 5 companhias: {sup} suprimidas, {out} setores em "outros".',
        "base": "## Contagens registradas, refeitas",
        "conta": "Contagem",
        "reg": "Registrado",
        "ref": "Refeito",
        "lp": "## Sem a dívida de longo prazo (LVGI)",
        "sga": "## Sem a SG&A (SGAI)",
        "grupos": {
            "1": "1 · mesmo conceito",
            "2": "2 · só partes",
            "3": "3 · conceito mais largo",
            "4": "4 · nenhuma",
            "sem_data_t1": "sem data de t-1",
            "inconsistente": "sem falta nas datas",
        },
        "quintil": "Quintil de tamanho",
        "todas": "todas",
        "sem_ativo": "sem ativo",
        "ea": "empresa-anos",
        "comp": "companhias",
        "sem_juros": "Do grupo 4, sem nenhuma tag de juros do mapa: {n} empresa-anos.",
        "tags": "Empresa-anos ausentes com cada tag candidata (com valor zero entre parênteses):",
        "cob": "## Cobertura do M-score",
        "por_q": "Por quintil de tamanho",
        "por_s": "Por setor (SIC de 2 dígitos)",
        "por_e": "Por exercício (só descrição)",
        "setor": "Setor",
        "ex": "Exercício",
        "calc": "com o M-score",
        "frac": "fração",
        "outros": "outros",
        "sem_sic": "sem SIC",
        "nomes": {
            "nao_financeiras": "não financeiras",
            "mscore_calculavel": "com o M-score calculável",
            "sem_emprestimos_lp": "sem a dívida de longo prazo",
            "sem_despesas_vendas": "sem a SG&A",
        },
        "leitura": "Leitura dos grupos: {texto}.",
    },
    "en": {
        "titulo": "EUA-03 result, version 1: missing account or another tag in the M-score",
        "aviso": "**exploratory, not registered.** Generated by "
        "`python -m chiocca.laboratorio.eua.eua_03 --documentos` "
        "from `{id}-v{v}.json`. Counts only, without the outcome; the frozen map and the registered result do "
        'not change. Cells with fewer than 5 companies: {sup} suppressed, {out} sectors in "other".',
        "base": "## Registered counts, recomputed",
        "conta": "Count",
        "reg": "Registered",
        "ref": "Recomputed",
        "lp": "## Without long-term debt (LVGI)",
        "sga": "## Without SG&A (SGAI)",
        "grupos": {
            "1": "1 · same concept",
            "2": "2 · parts only",
            "3": "3 · wider concept",
            "4": "4 · none",
            "sem_data_t1": "no t-1 date",
            "inconsistente": "not missing at the dates",
        },
        "quintil": "Size quintile",
        "todas": "all",
        "sem_ativo": "no assets",
        "ea": "company-years",
        "comp": "companies",
        "sem_juros": "Of group 4, with no interest tag of the map: {n} company-years.",
        "tags": "Missing company-years with each candidate tag (with value zero in parentheses):",
        "cob": "## M-score coverage",
        "por_q": "By size quintile",
        "por_s": "By sector (2-digit SIC)",
        "por_e": "By fiscal year (description only)",
        "setor": "Sector",
        "ex": "Fiscal year",
        "calc": "with the M-score",
        "frac": "share",
        "outros": "other",
        "sem_sic": "no SIC",
        "nomes": {
            "nao_financeiras": "non-financial",
            "mscore_calculavel": "with a computable M-score",
            "sem_emprestimos_lp": "without long-term debt",
            "sem_despesas_vendas": "without SG&A",
        },
        "leitura": "Reading of the groups: {texto}.",
    },
}


def _n(x: int, lang: str) -> str:
    return f"{x:,}".replace(",", "." if lang == "pt" else ",")


def _pct(a: int, b: int, lang: str) -> str:
    s = f"{100 * a / b:.1f}%" if b else "—"
    return s.replace(".", ",") if lang == "pt" else s


def _rotulo(valor: Any, r: Mapping[str, Any]) -> str:
    return {"todas": r["todas"], "sem_ativo": r["sem_ativo"], "outros": r["outros"], "sem_sic": r["sem_sic"]}.get(
        str(valor), str(valor)
    )


def _secao_da_conta(c: Mapping[str, Any], lang: str, lp: bool) -> list[str]:
    r = R[lang]
    grupos = ["1", "2", "3", "4", "sem_data_t1", "inconsistente"]
    cab = f"| {r['quintil']} | {r['ea']} | {r['comp']} | " + " | ".join(r["grupos"][g] for g in grupos) + " |"
    out = [cab, "| --- |" + " ---: |" * (len(grupos) + 2)]
    for cel in c["todas"]["celulas"] + c["por_quintil"]["celulas"]:
        nome = _rotulo(cel.get("conjunto", cel.get("quintil")), r)
        partes = [
            f"{_n(cel[f'grupo_{g}'], lang)} ({_pct(cel[f'grupo_{g}'], cel['empresa_anos'], lang)})" for g in grupos
        ]
        out.append(
            f"| {nome} | {_n(cel['empresa_anos'], lang)} | {_n(cel['companhias'], lang)} | " + " | ".join(partes) + " |"
        )
    if lp and c["todas"]["celulas"]:
        out += ["", r["sem_juros"].format(n=_n(c["todas"]["celulas"][0]["grupo_4_sem_juros"], lang))]
    if c["por_tag"]["celulas"]:
        cel = c["por_tag"]["celulas"][0]
        out += ["", r["tags"], ""]
        out += [f"- `{t}`: {_n(n, lang)} ({_n(cel['com_valor_zero'][t], lang)})" for t, n in cel["com_a_tag"].items()]
    return out


def _tabela_cobertura(tab: Mapping[str, Any], chave: str, rotulo: str, lang: str) -> list[str]:
    r = R[lang]
    out = [f"| {rotulo} | {r['ea']} | {r['comp']} | {r['calc']} | {r['frac']} |", "| --- | ---: | ---: | ---: | ---: |"]
    for cel in tab["celulas"]:
        out.append(
            f"| {_rotulo(cel[chave], r)} | {_n(cel['empresa_anos'], lang)} | {_n(cel['companhias'], lang)} | "
            f"{_n(cel['mscore_calculavel'], lang)} | {_pct(cel['mscore_calculavel'], cel['empresa_anos'], lang)} |"
        )
    return out


def _tabelas(x: Any) -> list[Mapping[str, Any]]:
    if isinstance(x, Mapping):
        return ([x] if "celulas" in x else []) + [t for v in x.values() for t in _tabelas(v)]
    return [t for v in x for t in _tabelas(v)] if isinstance(x, list) else []


def documento(res: Mapping[str, Any], lang: str) -> str:
    r = R[lang]
    tabs = _tabelas({k: res[k] for k in ("divida_lp", "sga", "cobertura_do_mscore")})
    sup, out_ = sum(t["celulas_suprimidas"] for t in tabs), sum(t["celulas_em_outros"] for t in tabs)
    linhas = [
        f"# {r['titulo']}",
        "",
        "> " + r["aviso"].format(id=res["id"], v=res["versao_da_ficha"], sup=sup, out=out_),
        "",
        r["base"],
        "",
        f"| {r['conta']} | {r['reg']} | {r['ref']} |",
        "| --- | ---: | ---: |",
    ]
    for k, v in res["linha_de_base"]["registrado"].items():
        linhas.append(f"| {r['nomes'][k]} | {_n(v, lang)} | {_n(res['linha_de_base']['refeito'][k], lang)} |")
    linhas += ["", r["leitura"].format(texto=res["leitura_dos_grupos"][lang]), ""]
    linhas += [r["lp"], "", *_secao_da_conta(res["divida_lp"], lang, True), ""]
    linhas += [r["sga"], "", *_secao_da_conta(res["sga"], lang, False), ""]
    cob = res["cobertura_do_mscore"]
    linhas += [
        r["cob"],
        "",
        f"### {r['por_q']}",
        "",
        *_tabela_cobertura(cob["por_quintil"], "quintil", r["quintil"], lang),
    ]
    linhas += ["", f"### {r['por_s']}", "", *_tabela_cobertura(cob["por_setor"], "setor", r["setor"], lang)]
    linhas += ["", f"### {r['por_e']}", "", *_tabela_cobertura(cob["por_exercicio"], "exercicio", r["ex"], lang), ""]
    return "\n".join(linhas)


def gera_documentos(resultado: Path | None = None) -> list[Path]:
    import json

    caminho = resultado or registro.RESULTADOS / f"{ID}-v{VERSAO}.json"
    res = json.loads(caminho.read_text(encoding="utf-8"))
    feitos = [saida.grava_documento(documento(res, lang), destino) for lang, destino in DOCUMENTOS.items()]
    return feitos + [saida.grava_documento(relatorio(res, lang), destino) for lang, destino in RELATORIOS.items()]


# ---- o relatório curto (PT e EN), gerado do resultado ----

RELATORIOS = {"pt": registro.RELATORIOS / f"{ID}-v{VERSAO}.md", "en": registro.RELATORIOS_EN / f"{ID}-v{VERSAO}.md"}
SETOR_GRANDE = 1_000  # setores com pelo menos 1.000 empresa-anos, para citar a menor e a maior cobertura


def _cel(tab: Mapping[str, Any], chave: str, valor: Any) -> Mapping[str, Any]:
    return next(c for c in tab["celulas"] if c[chave] == valor)


def relatorio(res: Mapping[str, Any], lang: str) -> str:
    """O relatório curto do EUA-03, com os números do JSON do resultado."""
    n, pct = (lambda x: _n(x, lang)), (lambda a, b: _pct(a, b, lang))
    lp, sga = res["divida_lp"]["todas"]["celulas"][0], res["sga"]["todas"]["celulas"][0]
    lq1, lq5 = (_cel(res["divida_lp"]["por_quintil"], "quintil", q) for q in ("1", "5"))
    ga = res["sga"]["por_tag"]["celulas"][0]["com_a_tag"][GA]
    cob = res["cobertura_do_mscore"]
    c1, c5 = (_cel(cob["por_quintil"], "quintil", q) for q in ("1", "5"))
    ex = cob["por_exercicio"]["celulas"]
    grandes = [c for c in cob["por_setor"]["celulas"] if c["empresa_anos"] >= SETOR_GRANDE and c["setor"] != "outros"]
    menor = min(grandes, key=lambda c: (c["mscore_calculavel"] / c["empresa_anos"], c["setor"]))
    maior = max(grandes, key=lambda c: (c["mscore_calculavel"] / c["empresa_anos"], c["setor"]))
    base = res["linha_de_base"]["refeito"]
    f = {k: n(v) for k, v in base.items()} | {
        "lp_ea": n(lp["empresa_anos"]),
        "lp_comp": n(lp["companhias"]),
        "lp1": n(lp["grupo_1"]),
        "lp1p": pct(lp["grupo_1"], lp["empresa_anos"]),
        "lp2": n(lp["grupo_2"]),
        "lp2p": pct(lp["grupo_2"], lp["empresa_anos"]),
        "lp3": n(lp["grupo_3"]),
        "lp3p": pct(lp["grupo_3"], lp["empresa_anos"]),
        "lp4": n(lp["grupo_4"]),
        "lp4p": pct(lp["grupo_4"], lp["empresa_anos"]),
        "lpsj": n(lp["grupo_4_sem_juros"]),
        "lpq1": pct(lq1["grupo_4"], lq1["empresa_anos"]),
        "lpq5": pct(lq5["grupo_4"], lq5["empresa_anos"]),
        "sga_ea": n(sga["empresa_anos"]),
        "sga_comp": n(sga["companhias"]),
        "s1": n(sga["grupo_1"]),
        "s1p": pct(sga["grupo_1"], sga["empresa_anos"]),
        "s2": n(sga["grupo_2"]),
        "s2p": pct(sga["grupo_2"], sga["empresa_anos"]),
        "s3": n(sga["grupo_3"]),
        "s3p": pct(sga["grupo_3"], sga["empresa_anos"]),
        "s4": n(sga["grupo_4"]),
        "s4p": pct(sga["grupo_4"], sga["empresa_anos"]),
        "ga": n(ga),
        "c1": pct(c1["mscore_calculavel"], c1["empresa_anos"]),
        "c5": pct(c5["mscore_calculavel"], c5["empresa_anos"]),
        "e0": ex[0]["exercicio"],
        "e1": ex[-1]["exercicio"],
        "ce0": pct(ex[0]["mscore_calculavel"], ex[0]["empresa_anos"]),
        "ce1": pct(ex[-1]["mscore_calculavel"], ex[-1]["empresa_anos"]),
        "smin": menor["setor"],
        "csmin": pct(menor["mscore_calculavel"], menor["empresa_anos"]),
        "smax": maior["setor"],
        "csmax": pct(maior["mscore_calculavel"], maior["empresa_anos"]),
        "grande": n(SETOR_GRANDE),
    }
    texto = TEXTO_DO_RELATORIO[lang]
    return texto.format(**f)


if __name__ == "__main__":
    if sys.argv[1:] == ["--documentos"]:
        for p in gera_documentos():
            print(p.relative_to(RAIZ))
    else:
        print(__doc__)
