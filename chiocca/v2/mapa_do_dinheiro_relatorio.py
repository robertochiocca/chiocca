"""O documento da cobertura do mapa do dinheiro (mudança 5, passo (d)), PT e EN, gerado do JSON agregado.

Lê `docs/mapa_do_dinheiro_cobertura.json` (de `python -m chiocca.v2.mapa_do_dinheiro cobertura`) e escreve
`docs/mapa-do-dinheiro-cobertura.md` e `docs/en/money-map-coverage.md`. Nenhum número é escrito à mão: um teste confere
que os documentos são exatamente os que este módulo gera do JSON. Só agregados, sem nome de companhia.

Uso: python -m chiocca.v2.mapa_do_dinheiro_relatorio
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from chiocca.base import RAIZ
from chiocca.v2.mapa_do_dinheiro import CLASSES_LIVRES, COBERTURA, SENTIDO

DESTINOS = {"pt": RAIZ / "docs" / "mapa-do-dinheiro-cobertura.md", "en": RAIZ / "docs" / "en" / "money-map-coverage.md"}
ROTULOS = {
    "pt": {"divida_nova": "Dívida nova", "emissao_acoes": "Emissão de ações", "venda_ativos": "Venda de ativos",
           "investimento": "Investimento", "aquisicoes": "Aquisições e participações",
           "aplicacoes_financeiras": "Aplicações financeiras e resgates", "pagamento_divida": "Pagamento de dívida",
           "dividendos_jcp": "Dividendos e JCP", "recompra": "Recompra",
           "outros_investimento": "Outros do investimento", "outros_financiamento": "Outros do financiamento"},
    "en": {"divida_nova": "New debt", "emissao_acoes": "Share issuance", "venda_ativos": "Sale of assets",
           "investimento": "Investment", "aquisicoes": "Acquisitions and stakes",
           "aplicacoes_financeiras": "Financial investments and redemptions", "pagamento_divida": "Debt repayment",
           "dividendos_jcp": "Dividends and interest on equity", "recompra": "Buybacks",
           "outros_investimento": "Other investing", "outros_financiamento": "Other financing"},
}  # fmt: skip
TEXTOS = {
    "pt": {
        "titulo": "# Mapa do dinheiro: a cobertura (mudança 5, passo (d))",
        "aviso": "> Descritivo, não é alerta nem acusação. Só agregados por exercício, em todas as companhias do "
        "armazém da mudança 5: sem nome de companhia, sem lista e sem ordem. Contagens de 1 a 4 aparecem como "
        "\"menos de 5\".",
        "origem": "Gerado de [`mapa_do_dinheiro_cobertura.json`](mapa_do_dinheiro_cobertura.json) por "
        "`chiocca/v2/mapa_do_dinheiro_relatorio.py`; as regras estão em [`mapa-do-dinheiro-regras.md`]"
        "(mapa-do-dinheiro-regras.md). Exercícios de {a} a {b}, contas só de versões entregues até {d}.",
        "t1": "## 1. As empresas-anos",
        "c1": ["Exercício", "Com mapa", "Sem valores (versão entregue depois de {d})", "Consolidado", "Individual",
               "Método indireto", "Método direto", "Balanço: fecha", "Balanço: não fecha", "Sem balanço"],
        "t2": "## 2. As diferenças e as repetições dentro da própria DFC",
        "c2": ["Exercício", "Com diferença entre o total da seção e as linhas", "Com diferença dentro da DFC",
               "Com linhas repetidas iguais no arquivo (contadas uma vez)",
               "Sem mapa: a mesma conta repetida com descrição ou valor diferentes"],
        "t3": "## 3. Para onde vai o valor das linhas livres (fração do valor absoluto das linhas de 6.02 e 6.03)",
        "t4": "## 4. Quanto de \"outros\" vem de linhas com o sinal oposto ao da classe",
        "c4": ["Exercício", "Em \"outros\" (fração do valor das linhas livres)", "Dos quais, com o sinal oposto",
               "Empresas-anos com linha de sinal oposto: {c}"],
        "fim": "A fração em \"outros\" (investimento e financiamento somados) vai de {mn} a {mx} por exercício; a "
        "parte que vem de linhas com o sinal oposto ao da classe, de {omn} a {omx}.",
        "menos": "menos de 5",
    },
    "en": {
        "titulo": "# Money map: coverage (change 5, step (d))",
        "aviso": "> Descriptive, not an alert nor an accusation. Only aggregates per fiscal year, across all companies "
        "in the change 5 storage: no company name, no list and no order. Counts from 1 to 4 appear as "
        "\"fewer than 5\".",
        "origem": "Generated from [`mapa_do_dinheiro_cobertura.json`](../mapa_do_dinheiro_cobertura.json) by "
        "`chiocca/v2/mapa_do_dinheiro_relatorio.py`; the rules are in [`money-map-rules.md`](money-map-rules.md). "
        "Fiscal years {a} to {b}, accounts only from versions delivered up to {d}.",
        "t1": "## 1. Company-years",
        "c1": ["Fiscal year", "With a map", "No values (version delivered after {d})", "Consolidated", "Individual",
               "Indirect method", "Direct method", "Balance sheet: closes", "Balance sheet: does not close",
               "No balance sheet"],
        "t2": "## 2. Differences and repetitions within the cash flow statement itself",
        "c2": ["Fiscal year", "With a difference between the section total and the lines",
               "With a difference within the cash flow statement",
               "With identical repeated lines in the file (counted once)",
               "No map: the same account repeated with a different description or value"],
        "t3": "## 3. Where the value of the free lines goes "
        "(fraction of the absolute value of the 6.02 and 6.03 lines)",
        "t4": "## 4. How much of \"other\" comes from lines with the sign opposite to the class",
        "c4": ["Fiscal year", "In \"other\" (fraction of the value of the free lines)",
               "Of which, with the opposite sign", "Company-years with an opposite-sign line: {c}"],
        "fim": "The fraction in \"other\" (investing and financing together) ranges from {mn} to {mx} per fiscal year; "
        "the part that comes from lines with the sign opposite to the class, from {omn} to {omx}.",
        "menos": "fewer than 5",
    },
}  # fmt: skip


def _n(v: Any, lang: str) -> str:
    if v == "menos de 5":
        return str(TEXTOS[lang]["menos"])
    return f"{int(v):,}".replace(",", "." if lang == "pt" else ",")


def _pct(v: float | None, lang: str) -> str:
    if v is None:
        return "—"
    s = f"{100 * v:.1f}%"
    return s.replace(".", ",") if lang == "pt" else s


def _data(iso: str, lang: str) -> str:
    a, m, d = iso.split("-")
    return f"{d}/{m}/{a}" if lang == "pt" else iso


def _tabela(cabecalho: list[str], linhas: list[list[str]]) -> list[str]:
    return ["| " + " | ".join(cabecalho) + " |", "|" + "---|" * len(cabecalho)] + [
        "| " + " | ".join(linha) + " |" for linha in linhas
    ]


def gera(cobertura: dict[str, Any], lang: str) -> str:
    t = TEXTOS[lang]
    ex = cobertura["exercicios"]
    anos = sorted(ex, key=int)
    d = _data(cobertura["data_maxima_das_versoes"], lang)
    partes = [str(t["titulo"]), "", str(t["aviso"]), "", str(t["origem"]).format(a=anos[0], b=anos[-1], d=d), ""]
    partes += [str(t["t1"]), ""]
    linhas1 = []
    for a in anos:
        e = ex[a]
        linhas1.append([a, _n(e["empresas_anos_com_mapa"], lang),
                        _n(e["empresas_anos_sem_valores_versao_depois_da_data_maxima"], lang),
                        _n(e["por_tipo"]["con"], lang), _n(e["por_tipo"]["ind"], lang),
                        _n(e["por_metodo"]["DFC_MI"], lang), _n(e["por_metodo"]["DFC_MD"], lang),
                        *(_n(e["conferencia_com_o_balanco"][k], lang)
                          for k in ("fecha", "nao_fecha", "sem_balanco"))])  # fmt: skip
    partes += _tabela([c.format(d=d) for c in t["c1"]], linhas1) + ["", str(t["t2"]), ""]
    chaves2 = ("empresas_anos_com_diferenca_entre_total_e_linhas", "empresas_anos_com_diferenca_dentro_da_dfc",
               "empresas_anos_com_linhas_repetidas_iguais_contadas_uma_vez",
               "empresas_anos_sem_mapa_conta_repetida_com_conteudo_diferente")  # fmt: skip
    linhas2 = [[a, *(_n(ex[a][k], lang) for k in chaves2)] for a in anos]
    partes += _tabela(list(t["c2"]), linhas2) + ["", str(t["t3"]), ""]
    rot = ROTULOS[lang]
    linhas3 = [[a, *(_pct(ex[a]["fracao_do_valor_das_linhas_livres"][c], lang) for c in CLASSES_LIVRES)] for a in anos]
    partes += _tabela([str(t["c1"][0]), *(rot[c] for c in CLASSES_LIVRES)], linhas3)
    partes += ["", str(t["t4"]), ""]
    linhas4, outros, opostos = [], [], []
    for a in anos:
        f = ex[a]["fracao_do_valor_das_linhas_livres"]
        o = ex[a]["fracao_do_valor_das_linhas_livres_em_outros_por_sinal_oposto"]
        em_outros = None if f["outros_investimento"] is None else f["outros_investimento"] + f["outros_financiamento"]
        de_oposto = None if o["outros_investimento"] is None else o["outros_investimento"] + o["outros_financiamento"]
        if em_outros is not None and de_oposto is not None:
            outros.append(em_outros)
            opostos.append(de_oposto)
        com = ex[a]["empresas_anos_com_linha_de_sinal_oposto_por_classe_do_texto"]
        linhas4.append([a, _pct(em_outros, lang), _pct(de_oposto, lang), *(_n(com[c], lang) for c in SENTIDO)])
    c4 = list(t["c4"])
    partes += _tabela([*c4[:3], *(c4[3].format(c=rot[c]) for c in SENTIDO)], linhas4)
    if outros:
        partes += ["", str(t["fim"]).format(mn=_pct(min(outros), lang), mx=_pct(max(outros), lang),
                                            omn=_pct(min(opostos), lang), omx=_pct(max(opostos), lang))]  # fmt: skip
    return "\n".join(partes) + "\n"


def main(caminho: Path = COBERTURA) -> None:
    cobertura = json.loads(caminho.read_text(encoding="utf-8"))
    for lang, destino in DESTINOS.items():
        destino.write_text(gera(cobertura, lang), encoding="utf-8")
        print(destino)


if __name__ == "__main__":
    main()
