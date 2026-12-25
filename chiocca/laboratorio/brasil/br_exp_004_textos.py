"""Os textos do documento gerado do BR-EXP-004 (PT e EN), escritos antes de rodar para cada leitura possível."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from chiocca.laboratorio.brasil.br_exp_001_textos import _cabecalho, _data, _i, _intervalo, _linha, _pct, _t

LEITURAS: dict[str, dict[str, str]] = {
    "pt": {
        "se_sustenta": "**A hipótese se sustenta.** O juro implícito só reage quando a parte escondida é grande: em "
        "todas as marcas, por um ano ou por dois, é preciso esconder 40% da dívida declarada ou mais.",
        "nao_se_sustenta": "**A hipótese não se sustenta.** O juro implícito já reage com uma parte pequena: em todas "
        "as marcas, por um ano ou por dois, basta esconder menos de 40% da dívida declarada.",
        "depende_da_marca": "**A hipótese depende do que se chama de reagir.** Em algumas marcas, o juro implícito só "
        "responde com 40% da dívida declarada escondida ou mais; em outras, responde com menos.",
    },
    "en": {
        "se_sustenta": "**The hypothesis holds.** The implied interest only reacts when the hidden part is large: at "
        "every mark, for one year or for two, 40% of the declared debt or more has to be hidden.",
        "nao_se_sustenta": "**The hypothesis does not hold.** The implied interest already reacts to a small part: at "
        "every mark, for one year or for two, hiding less than 40% of the declared debt is enough.",
        "depende_da_marca": "**The hypothesis depends on what is called reacting.** At some marks, the implied "
        "interest only responds with 40% of the declared debt hidden or more; at others, it responds with less.",
    },
}

ROTULOS: dict[str, dict[str, Any]] = {
    "pt": {
        "titulo": "Resultado do BR-EXP-004: a dívida escondida e o atraso a fornecedor, injetados por nós",
        "aviso": "**Exploratório, não registrado.** Gerado de `docs/laboratorio/brasil/resultados/{id}-v{v}.json` "
        "([ficha {id}, versão {v}](../{id}-v{v}.md), com o desenho aprovado por Roberto em 25/12/2026). A pergunta: "
        "quanto uma companhia precisa esconder de dívida, ou atrasar a fornecedor, para cada sinal do v1 disparar? As "
        "injeções são nossas, nos números entregues de {de} a {ate}, dentro do lacre do produto. Nenhum caso nem "
        "republicação é lido, e um alerta não é acusação. O resultado não escolhe, não descarta e não muda sinal "
        "nenhum.",
        "hipotese": "A hipótese",
        "marcas_nota": "O desenho não diz o que é reagir nem o que é uma parte grande. Por isso são três marcas: 1 em "
        "cada 10, 1 em cada 4 e metade das empresa-anos que não disparavam o juro implícito passam a disparar. Grande, "
        "aqui, é 40% da dívida declarada ou mais. A tabela traz a menor parte escondida, entre as cinco testadas, que "
        "chega a cada marca.",
        "marcas": {0.10: "1 em cada 10", 0.25: "1 em cada 4", 0.50: "metade"},
        "nenhuma": "nem com 80%",
        "marca": "Passam a disparar",
        "um_ano": "Escondendo por um ano",
        "dois_anos": "Por dois anos seguidos",
        "juro": "A dívida escondida e o juro implícito",
        "juro_nota": "Uma parte da dívida declarada passa das linhas de empréstimos para outro passivo, e a despesa "
        "financeira fica igual. Por um ano, só em t. Por dois anos seguidos, em t−1 e em t, e o alerta é o do segundo "
        "ano. São {n} empresa-anos com dívida nos dois anos; {m} delas não disparavam o juro implícito.",
        "parte": "Parte escondida",
        "passam_1": "1 ano: passam a disparar",
        "fracao_1": "1 ano: das que não disparavam",
        "ic_1": "1 ano: intervalo de 95%",
        "passam_2": "2 anos: passam a disparar",
        "fracao_2": "2 anos: das que não disparavam",
        "ic_2": "2 anos: intervalo de 95%",
        "outros": "A dívida escondida e os outros sinais",
        "outros_nota": 'O desenho diz "outro passivo" sem dizer qual, e isso muda os outros sinais. Por isso saem os '
        "três destinos. O juro implícito é igual nos três. O DPO só muda quando a dívida vai para fornecedores, como "
        "no risco sacado. O M-score só muda quando ela vai para o não circulante, porque aí ela sai da conta de "
        "endividamento dele (a LVGI, que só tem o passivo circulante e os empréstimos de longo prazo). O DPO e o "
        "M-score comparam t com t−1: por dois anos seguidos, os dois lados têm a injeção, e o sinal pode até cair.",
        "destino": "Outro passivo",
        "destinos": {
            "outro_nao_circulante": "não circulante",
            "outro_circulante": "circulante",
            "fornecedores": "fornecedores",
        },
        "anos": "Anos",
        "passam": "{s}: passam",
        "deixam": "{s}: deixam",
        "das": "{s}: das que não disparavam",
        "atraso": "O atraso a fornecedor",
        "atraso_nota": "Fornecedores sobem o equivalente a alguns dias do custo de t, e o caixa sobe o mesmo valor. O "
        "caixa operacional também sobe, porque pagar a fornecedor é uma saída operacional. O salto do DPO sobe "
        "exatamente os dias injetados e dispara quando chega ao percentil 90 do exercício. O juro implícito não muda. "
        "O M-score tende a cair, porque o lucro fica com mais caixa por trás, e quem disparava pode deixar de "
        "disparar. São {n} empresa-anos com fornecedores e custo.",
        "dias": "Dias",
        "ic": "{s}: intervalo de 95%",
        "mascara": 'Contagens de 1 a 4 aparecem como "menos de 5", e — marca a fração que as revelaria. O intervalo é '
        "o de {r} reamostragens de companhias (semente {s}).",
        "quem": "Quem recebeu as injeções",
        "quem_nota": "O universo é o do BR-EXP-001: {n} empresa-anos não financeiras avaliadas pelo v1, de {c} "
        "companhias. Antes das injeções, {v1} disparavam o v1, {juro} o juro implícito, {mscore} o M-score e {dpo} o "
        "DPO. A dívida escondida vale em {a} empresa-anos, de {ca} companhias, e o atraso em {b}, de {cb}. Ficam de "
        "fora:",
        "fora": {
            "emprestimos_ausentes": "sem uma das linhas de empréstimos em t ou em t−1",
            "emprestimos_negativos": "com empréstimo negativo",
            "sem_divida_em_t": "sem dívida em t",
            "sem_divida_em_t1": "sem dívida em t−1",
            "saldo_ficaria_negativo": "com um saldo que ficaria negativo",
            "fornecedores_ou_custo_ausentes": "sem fornecedores ou custo em t",
            "custo_zero": "com custo zero em t",
            "fornecedores_negativos": "com fornecedores negativos em t",
        },
        "mecanicas": {"divida_escondida": "Da dívida escondida", "atraso_a_fornecedor": "Do atraso"},
        "conferencias": "Conferências antes de medir",
        "conferencias_lista": [
            "As entradas têm os SHA-256 da ficha.",
            "A execução limpa é a do estudo 1, em cada exercício e empresa-ano por empresa-ano, nas {n} não "
            "financeiras: cada sinal e cada alerta.",
            "A injeção de zero devolve cada sinal e cada alerta, exatamente.",
            "O que não podia mudar não mudou: na dívida escondida, o DPO e o M-score nos destinos em que não entram e "
            "o juro implícito entre os três destinos; no atraso, o juro implícito.",
        ],
        "limites": "O que este resultado não diz",
        "limites_nota": "Ele mostra o que cada sinal enxerga nestas injeções, e não quantas manipulações de verdade "
        "ele encontra. A despesa financeira fica igual por desenho; quem também esconde o juro não aparece aqui. As "
        "injeções entram uma de cada vez, com os limites da população sem injeção. Os outros limites estão na ficha.",
        "execucao": "Execução",
        "execucao_nota": "Commit `{commit}`, Python `{python}`, lock `{lock}`; de {inicio} a {fim}. As entradas e os "
        "SHA-256 estão no JSON.",
    },
    "en": {
        "titulo": "Result of BR-EXP-004: hidden debt and delay to suppliers, injected by us",
        "aviso": "**Exploratory, not registered.** Generated from `docs/laboratorio/brasil/resultados/{id}-v{v}.json` "
        "([card {id}, version {v}](../{id}-v{v}.md), with the design approved by Roberto on 2026-12-25). The question: "
        "how much debt does a company have to hide, or how long does it have to delay suppliers, for each of v1's "
        "signals to fire? The injections are ours, on the numbers delivered from {de} to {ate}, within the product "
        "seal. No case and no restatement is read, and an alert is not an accusation. The result does not choose, "
        "discard or change any signal.",
        "hipotese": "The hypothesis",
        "marcas_nota": "The design does not say what reacting is or what a large part is. So there are three marks: 1 "
        "in 10, 1 in 4 and half of the company-years that did not fire the implied interest start to fire it. Large, "
        "here, is 40% of the declared debt or more. The table gives the smallest hidden part, among the five tested, "
        "that reaches each mark.",
        "marcas": {0.10: "1 in 10", 0.25: "1 in 4", 0.50: "half"},
        "nenhuma": "not even with 80%",
        "marca": "Start to fire",
        "um_ano": "Hiding for one year",
        "dois_anos": "For two years in a row",
        "juro": "Hidden debt and the implied interest",
        "juro_nota": "A part of the declared debt moves from the borrowings lines to another liability, and the "
        "financial expense stays the same. For one year, only at t. For two years in a row, at t−1 and at t, and the "
        "alert is that of the second year. They are {n} company-years with debt in both years; {m} of them did not "
        "fire the implied interest.",
        "parte": "Hidden part",
        "passam_1": "1 year: start to fire",
        "fracao_1": "1 year: of those that did not",
        "ic_1": "1 year: 95% interval",
        "passam_2": "2 years: start to fire",
        "fracao_2": "2 years: of those that did not",
        "ic_2": "2 years: 95% interval",
        "outros": "Hidden debt and the other signals",
        "outros_nota": 'The design says "another liability" without saying which, and this changes the other signals. '
        "So the three destinations come out. The implied interest is the same in all three. The DPO only changes when "
        "the debt goes to payables, as in supply chain financing. The M-score only changes when it goes to the "
        "non-current liabilities, because then it leaves its leverage calculation (the LVGI, which only has the "
        "current liabilities and the long-term borrowings). The DPO and the M-score compare t with t−1: for two years "
        "in a row, both sides have the injection, and the signal may even fall.",
        "destino": "Other liability",
        "destinos": {
            "outro_nao_circulante": "non-current",
            "outro_circulante": "current",
            "fornecedores": "payables",
        },
        "anos": "Years",
        "passam": "{s}: start",
        "deixam": "{s}: stop",
        "das": "{s}: of those that did not",
        "atraso": "The delay to suppliers",
        "atraso_nota": "Payables rise by the equivalent of some days of the cost of t, and cash rises by the same "
        "amount. Operating cash flow also rises, because paying suppliers is an operating outflow. The DPO jump rises "
        "by exactly the days injected and fires when it reaches the 90th percentile of the fiscal year. The implied "
        "interest does not change. The M-score tends to fall, because the profit has more cash behind it, and those "
        "that fired may stop firing. They are {n} company-years with payables and cost.",
        "dias": "Days",
        "ic": "{s}: 95% interval",
        "mascara": 'Counts of 1 to 4 appear as "fewer than 5", and — marks the fraction that would reveal them. The '
        "interval is that of {r} company resamples (seed {s}).",
        "quem": "Who received the injections",
        "quem_nota": "The universe is that of BR-EXP-001: {n} non-financial company-years evaluated by v1, from {c} "
        "companies. Before the injections, {v1} fired v1, {juro} the implied interest, {mscore} the M-score and {dpo} "
        "the DPO. The hidden debt applies to {a} company-years, from {ca} companies, and the delay to {b}, from {cb}. "
        "Left out:",
        "fora": {
            "emprestimos_ausentes": "without one of the borrowings lines at t or at t−1",
            "emprestimos_negativos": "with a negative borrowing",
            "sem_divida_em_t": "without debt at t",
            "sem_divida_em_t1": "without debt at t−1",
            "saldo_ficaria_negativo": "with a balance that would become negative",
            "fornecedores_ou_custo_ausentes": "without payables or cost at t",
            "custo_zero": "with zero cost at t",
            "fornecedores_negativos": "with negative payables at t",
        },
        "mecanicas": {"divida_escondida": "From the hidden debt", "atraso_a_fornecedor": "From the delay"},
        "conferencias": "Checks before measuring",
        "conferencias_lista": [
            "The inputs have the card's SHA-256.",
            "The clean run is that of study 1, in each fiscal year and company-year by company-year, on the {n} "
            "non-financial ones: each signal and each alert.",
            "The injection of zero gives back each signal and each alert, exactly.",
            "What could not change did not change: in the hidden debt, the DPO and the M-score in the destinations "
            "where they do not enter, and the implied interest across the three destinations; in the delay, the "
            "implied interest.",
        ],
        "limites": "What this result does not say",
        "limites_nota": "It shows what each signal sees in these injections, not how many real manipulations it finds. "
        "The financial expense stays the same by design; whoever also hides the interest does not appear here. The "
        "injections go in one at a time, with the limits of the population without injection. The other limits are in "
        "the card.",
        "execucao": "Run",
        "execucao_nota": "Commit `{commit}`, Python `{python}`, lock `{lock}`; from {inicio} to {fim}. The inputs and "
        "their SHA-256 are in the JSON.",
    },
}

NOMES = {
    "pt": {"v1": "v1", "juro": "juro", "dpo": "DPO", "mscore": "M-score"},
    "en": {"v1": "v1", "juro": "interest", "dpo": "DPO", "mscore": "M-score"},
}

Celulas = Mapping[tuple[str, int, float, str], Mapping[str, Any]]


def _marcas(res: Mapping[str, Any], lang: str) -> list[str]:
    r = ROTULOS[lang]
    menor = {(m["anos"], m["marca"]): m["menor_parte"] for m in res["leitura"]["marcas"]}

    def parte(anos: int, marca: float) -> str:
        p = menor[anos, marca]
        return str(r["nenhuma"]) if p is None else _t(p)

    return _cabecalho([r["marca"], r["um_ano"], r["dois_anos"]]) + [
        _linha([nome, parte(1, marca), parte(2, marca)]) for marca, nome in r["marcas"].items()
    ]


def _juro(por: Celulas, partes: Sequence[float], lang: str) -> list[str]:
    r = ROTULOS[lang]
    linhas = _cabecalho([r[k] for k in ("parte", "passam_1", "fracao_1", "ic_1", "passam_2", "fracao_2", "ic_2")])
    for p in partes:
        celulas = [por["outro_nao_circulante", anos, p, "juro"] for anos in (1, 2)]
        linhas.append(_linha([_t(p), *(x for c in celulas for x in _passam(c, lang))]))
    return linhas


def _passam(c: Mapping[str, Any], lang: str) -> list[str]:
    return [_i(c["passam_a_disparar"], lang), _pct(c["fracao"], lang), _intervalo(c["intervalo_95"], lang, pct=True)]


def _outros(por: Celulas, partes: Sequence[float], lang: str) -> list[str]:
    r, n = ROTULOS[lang], NOMES[lang]
    colunas = [r["destino"], r["anos"], r["parte"]]
    for s in ("dpo", "mscore"):
        colunas += [r["passam"].format(s=n[s]), r["deixam"].format(s=n[s])]
    colunas += [r["passam"].format(s="v1"), r["das"].format(s="v1"), r["deixam"].format(s="v1")]
    linhas = _cabecalho(colunas)
    for destino, nome in r["destinos"].items():
        for anos in (1, 2):
            for p in partes:
                c = {s: por[destino, anos, p, s] for s in ("dpo", "mscore", "v1")}
                contagens = [_i(c[s][k], lang) for s in ("dpo", "mscore")
                             for k in ("passam_a_disparar", "deixam_de_disparar")]  # fmt: skip
                v1 = [_i(c["v1"]["passam_a_disparar"], lang), _pct(c["v1"]["fracao"], lang),
                      _i(c["v1"]["deixam_de_disparar"], lang)]  # fmt: skip
                linhas.append(_linha([nome, anos, _t(p), *contagens, *v1]))
    return linhas


def _atraso(por: Celulas, dias: Sequence[float], lang: str) -> list[str]:
    r, n = ROTULOS[lang], NOMES[lang]
    colunas = [r["dias"], *(r[k].format(s="DPO") for k in ("passam", "das", "ic")),
               *(r[k].format(s=n["mscore"]) for k in ("passam", "deixam")),
               *(r[k].format(s="v1") for k in ("passam", "das", "deixam"))]  # fmt: skip
    linhas = _cabecalho(colunas)
    for d in dias:
        c = {s: por["", 1, d, s] for s in ("dpo", "mscore", "v1")}
        linhas.append(_linha([
            d, *_passam(c["dpo"], lang),
            _i(c["mscore"]["passam_a_disparar"], lang), _i(c["mscore"]["deixam_de_disparar"], lang),
            _i(c["v1"]["passam_a_disparar"], lang), _pct(c["v1"]["fracao"], lang),
            _i(c["v1"]["deixam_de_disparar"], lang)]))  # fmt: skip
    return linhas


def documento(res: Mapping[str, Any], lang: str) -> str:
    r, u, x, el = ROTULOS[lang], res["universo"], res["execucao"], res["elegibilidade"]
    celulas = res["medidas"]["celulas"]
    por = {(c["destino"], c["anos"], c["tamanho"], c["sinal"]): c for c in celulas}
    partes = sorted({c["tamanho"] for c in celulas if c["mecanica"] == "divida_escondida"})
    dias = sorted({c["tamanho"] for c in celulas if c["mecanica"] == "atraso_a_fornecedor"})
    juro = por["outro_nao_circulante", 1, partes[0], "juro"]
    divida, atraso = el["divida_escondida"], el["atraso_a_fornecedor"]
    fora = [f"- {r['mecanicas'][m]}: " + "; ".join(f"{_i(n, lang)} {r['fora'][k]}" for k, n in e["fora"].items()) + "."
            for m, e in el.items()]  # fmt: skip
    linhas = [
        f"# {r['titulo']}",
        "",
        "> " + r["aviso"].format(id=res["id"], v=res["versao_da_ficha"], de=res["exercicios"][0],
                                 ate=res["exercicios"][1]),
        "",
        f"## {r['hipotese']}",
        "",
        LEITURAS[lang][res["leitura"]["hipotese"]],
        "",
        r["marcas_nota"],
        "",
        *_marcas(res, lang),
        "",
        f"## {r['juro']}",
        "",
        r["juro_nota"].format(n=_i(juro["empresa_anos"], lang), m=_i(juro["nao_disparavam"], lang)),
        "",
        *_juro(por, partes, lang),
        "",
        f"## {r['outros']}",
        "",
        r["outros_nota"],
        "",
        *_outros(por, partes, lang),
        "",
        f"## {r['atraso']}",
        "",
        r["atraso_nota"].format(n=_i(atraso["empresa_anos"], lang)),
        "",
        *_atraso(por, dias, lang),
        "",
        r["mascara"].format(r=_i(x["reamostragens"], lang), s=f"`{x['semente']}`"),
        "",
        f"## {r['quem']}",
        "",
        r["quem_nota"].format(n=_i(u["empresa_anos"], lang), c=_i(u["companhias"], lang),
                              **{k: _i(v, lang) for k, v in u["em_alerta"].items()},
                              a=_i(divida["empresa_anos"], lang), ca=_i(divida["companhias"], lang),
                              b=_i(atraso["empresa_anos"], lang), cb=_i(atraso["companhias"], lang)),
        "",
        *fora,
        "",
        f"## {r['conferencias']}",
        "",
        *(f"- {c}" for c in r["conferencias_lista"]),
        "",
        f"## {r['limites']}",
        "",
        r["limites_nota"],
        "",
        f"## {r['execucao']}",
        "",
        r["execucao_nota"].format(commit=x["commit"], python=x["python"], lock=x["lock_sha256"],
                                  inicio=_data(x["inicio"], lang), fim=_data(x["fim"], lang)),
        "",
    ]  # fmt: skip
    comparadas = _i(res["conferencias"]["nao_financeiras_comparadas_com_o_estudo_1"], lang)
    return "\n".join(linhas).replace("{n}", comparadas)
