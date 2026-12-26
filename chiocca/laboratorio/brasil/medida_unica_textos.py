"""As partes comuns dos documentos gerados das fichas BR-EXP-006 e BR-EXP-007 (PT e EN), escritas antes de rodar: a
tabela das condições, a das regras, a conta só entre as companhias que nunca tinham tido o acontecimento e a de quem
entrou. Cada ficha traz os próprios nomes num `Palavras`.

Toda frase que usa a leitura "acrescenta" diz, nela mesma, que a escolhida não venceu o histórico (pedido de Roberto de
25/12/2026)."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from chiocca.laboratorio.brasil.br_exp_001_textos import _cabecalho, _data, _i, _linha, _num, _pct, _pp


@dataclass(frozen=True)
class Palavras:
    """Como a ficha chama o que mede, numa língua."""

    regras: Mapping[str, str]  # o nome de cada regra
    ligada: str  # "ligada ao problema no documento"
    historico: str  # "histórico de problemas"
    em_alerta: str  # o título da coluna: "Problemas em alerta"
    do_periodo: str  # "Dos problemas do período"
    acontecimentos: str  # "os problemas"
    sem: str  # "sem problema"
    com: str  # "com problema"
    nunca: str  # "nunca tinham tido o problema"


ROTULOS: dict[str, dict[str, str]] = {
    "pt": {
        "condicao": "Condição", "medida": "Medida", "pedido": "O que se pedia", "cumpriu": "Cumpriu",
        "sim": "sim", "nao": "não",
        "c1": "(1) {ligada} dentro dos decis de alavancagem",
        "c2": "(2) precisão acima da regra boba",
        "c3": "(3) precisão acima do {historico}",
        "a": "a (1), só entre as que {nunca}",
        "z_medido": "DR de {dr}, z de {z}", "z_pedido": "z de {z} ou mais",
        "dif_medida": "{d}, limite inferior de {l}", "dif_pedida": "limite inferior acima de zero",
        "nota": "A DR é a taxa de acontecimentos das em alerta menos a das outras, dentro de cada decil de alavancagem "
        "do exercício, ponderada pelo tamanho do decil; z é a DR dividida pelo erro. A precisão é a parte das em "
        "alerta {com}. O erro e o limite inferior (o percentil {p}) são os de {r} reamostragens de companhias (semente "
        "{s}), com o mesmo sorteio para as duas regras de cada diferença. A última linha só decide quando a (1) e a "
        "(2) valem e a (3) não.",
        "regra": "Regra", "alertas": "Em alerta", "precisao": "Precisão", "alarmes": "Alarmes por acerto",
        "sorteio": "sorteio com o mesmo orçamento",
        "sorteio_nota": "O sorteio acerta, em média, a taxa de base: {acontecimentos} divididos pelas empresa-anos "
        "({q} em {n}). Alarmes por acerto são as em alerta {sem} divididas pelas {com}.",
        "sem_total": "O total deste período não aparece: comparado com o que já está publicado, deixaria deduzir uma "
        "contagem de 1 a 4.",
        "novas": "São {n} empresa-anos de {c} companhias, com {q} acontecimentos. A lista pôs {a} delas em alerta e "
        "acertou {k}. A diferença dentro dos decis é de {dr}, com z de {z}.",
        "novas_sem": "São {n} empresa-anos de {c} companhias. As outras contagens não aparecem: comparadas com as da "
        "medida única, deixariam deduzir uma contagem de 1 a 4. Se cumpriu ou não, está na tabela das condições.",
        "exercicio": "Exercício", "avaliadas": "Avaliadas", "orcamento": "Alertas de cada regra",
        "com_a_medida": "Com a medida", "ja_tiveram": "Já tinham tido",
        "mascara": 'As contagens de 1 a 4 aparecem como "menos de 5", e — marca o número que as revelaria.',
        "execucao": "Commit `{commit}`, Python `{python}`, lock `{lock}`; de {inicio} a {fim}. As entradas e os "
        "SHA-256 estão no JSON.",
    },
    "en": {
        "condicao": "Condition", "medida": "Measure", "pedido": "What was required", "cumpriu": "Met",
        "sim": "yes", "nao": "no",
        "c1": "(1) {ligada} within the leverage deciles",
        "c2": "(2) precision above the naive rule",
        "c3": "(3) precision above the {historico}",
        "a": "(1), only among those that {nunca}",
        "z_medido": "DR of {dr}, z of {z}", "z_pedido": "z of {z} or more",
        "dif_medida": "{d}, lower limit of {l}", "dif_pedida": "lower limit above zero",
        "nota": "The DR is the rate of events of those in alert minus that of the others, within each leverage decile "
        "of the fiscal year, weighted by the size of the decile; z is the DR divided by the error. Precision is the "
        "share of those in alert {com}. The error and the lower limit (percentile {p}) are those of {r} company "
        "resamples (seed {s}), with the same draw for the two rules of each difference. The last row only decides when "
        "(1) and (2) hold and (3) does not.",
        "regra": "Rule", "alertas": "In alert", "precisao": "Precision", "alarmes": "Alarms per hit",
        "sorteio": "draw on the same budget",
        "sorteio_nota": "The draw hits, on average, the base rate: {acontecimentos} divided by the company-years ({q} "
        "in {n}). Alarms per hit are those in alert {sem} divided by those {com}.",
        "sem_total": "This period's total does not appear: compared with what is already published, it would let one "
        "deduce a count of 1 to 4.",
        "novas": "They are {n} company-years of {c} companies, with {q} events. The list put {a} of them in alert and "
        "hit {k}. The difference within the deciles is {dr}, with z of {z}.",
        "novas_sem": "They are {n} company-years of {c} companies. The other counts do not appear: compared with those "
        "of the single measurement, they would let one deduce a count of 1 to 4. Whether it was met is in the table of "
        "conditions.",
        "exercicio": "Fiscal year", "avaliadas": "Evaluated", "orcamento": "Alerts of each rule",
        "com_a_medida": "With the measure", "ja_tiveram": "Had already had it",
        "mascara": 'Counts of 1 to 4 appear as "fewer than 5", and — marks a number that would reveal them.',
        "execucao": "Commit `{commit}`, Python `{python}`, lock `{lock}`; from {inicio} to {fim}. The inputs and their "
        "SHA-256 are in the JSON.",
    },
}  # fmt: skip


def ou_traco(x: Any, lang: str) -> str:
    return "—" if x is None else _i(x, lang)


def condicoes(res: Mapping[str, Any], p: Palavras, lang: str) -> list[str]:
    """As quatro contas de uma candidata, com o que se pedia de cada uma."""
    r, m, sim = ROTULOS[lang], res["medida"], res["condicoes"]

    def pela_dr(d: Mapping[str, Any]) -> tuple[str, str]:
        medido = r["z_medido"].format(dr=_pp(d["dr"], lang), z=_num(d["z"], lang, 2))
        casas = 2 if round(m["corte_de_z"], 2) == m["corte_de_z"] else 3
        return ("—" if d["z"] is None else medido), r["z_pedido"].format(z=_num(m["corte_de_z"], lang, casas))

    def pela_diferenca(d: Mapping[str, Any]) -> tuple[str, str]:
        medido = r["dif_medida"].format(d=_pp(d["diferenca"], lang), l=_pp(d["limite_inferior"], lang))
        return ("—" if d["diferenca"] is None else medido), r["dif_pedida"]

    linhas = (
        (r["c1"].format(ligada=p.ligada), pela_dr(m["dentro_dos_decis"]), sim["1_dentro_dos_decis"]),
        (r["c2"], pela_diferenca(m["contra"]["regra_boba"]), sim["2_acima_da_regra_boba"]),
        (r["c3"].format(historico=p.historico), pela_diferenca(m["contra"]["historico"]), sim["3_acima_do_historico"]),
        (r["a"].format(nunca=p.nunca), pela_dr(m["so_as_que_nunca_tiveram"]),
         sim["a_1_so_entre_as_que_nunca_tiveram"]),
    )  # fmt: skip
    return _cabecalho([r[k] for k in ("condicao", "medida", "pedido", "cumpriu")]) + [
        _linha([nome, *medida, r["sim" if cumpriu else "nao"]]) for nome, medida, cumpriu in linhas
    ]


def nota_das_condicoes(res: Mapping[str, Any], execucao: Mapping[str, Any], p: Palavras, lang: str) -> str:
    casas = 0 if float(res["medida"]["percentil"]).is_integer() else 1
    return ROTULOS[lang]["nota"].format(
        com=p.com, p=_num(res["medida"]["percentil"], lang, casas), r=_i(execucao["reamostragens"], lang),
        s=f"`{execucao['semente']}`",
    )  # fmt: skip


def regras(celulas: Sequence[Mapping[str, Any]], p: Palavras, lang: str) -> list[str]:
    """A tabela das regras num período, com o sorteio na última linha."""
    r = ROTULOS[lang]
    linhas = [
        _linha([p.regras[c["regra"]], _i(c["em_alerta"], lang), _i(c["eventos_em_alerta"], lang),
                _pct(c["precisao"], lang), _num(c["alarmes_por_acerto"], lang, 1), _pct(c["parte_dos_eventos"], lang)])
        for c in celulas
    ]  # fmt: skip
    base = celulas[0]["taxa_de_base"]
    sorteio = _linha(
        [r["sorteio"], "—", "—", _pct(base, lang), _num((1 - base) / base if base else None, lang, 1), "—"]
    )
    nota = r["sem_total"]
    if base is not None:
        nota = r["sorteio_nota"].format(q=_i(celulas[0]["eventos"], lang), n=_i(celulas[0]["empresa_anos"], lang),
                                        acontecimentos=p.acontecimentos, sem=p.sem, com=p.com)  # fmt: skip
    titulos = [r["regra"], r["alertas"], p.em_alerta, r["precisao"], r["alarmes"], p.do_periodo]
    return [*_cabecalho(titulos), *linhas, sorteio, "", nota]


def novas(res: Mapping[str, Any], lang: str) -> str:
    """A conta da leitura intermediária, só com as companhias que nunca tinham tido o acontecimento."""
    r, d = ROTULOS[lang], res["medida"]["so_as_que_nunca_tiveram"]
    n, c = _i(d["empresa_anos"], lang), _i(d["companhias"], lang)
    if d["em_alerta"] is None:
        return r["novas_sem"].format(n=n, c=c)
    return r["novas"].format(n=n, c=c, q=ou_traco(d["eventos"], lang), a=_i(d["em_alerta"], lang),
                             k=ou_traco(d["eventos_em_alerta"], lang), dr=_pp(d["dr"], lang),
                             z=_num(d["z"], lang, 2))  # fmt: skip


def quem_entrou(por_exercicio: Sequence[Mapping[str, Any]], lang: str, ja_tiveram: str = "") -> list[str]:
    """Quem entrou em cada exercício; `ja_tiveram`, o título da coluna de quem já tinha tido o acontecimento."""
    r, colunas = ROTULOS[lang], ("exercicio", "avaliadas", "orcamento", "com_a_medida", "ja_tiveram")
    return [
        *_cabecalho([*(r[k] for k in colunas[:-1]), ja_tiveram or r["ja_tiveram"]]),
        *(_linha([e["exercicio"], *(_i(e[k], lang) for k in colunas[1:])]) for e in por_exercicio),
        "",
        r["mascara"],
    ]


def execucao(x: Mapping[str, Any], lang: str) -> str:
    return ROTULOS[lang]["execucao"].format(
        commit=x["commit"], python=x["python"], lock=x["lock_sha256"], inicio=_data(x["inicio"], lang),
        fim=_data(x["fim"], lang),
    )  # fmt: skip
