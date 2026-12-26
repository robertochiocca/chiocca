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


# ---- o relatório curto, escrito depois do resultado: os números saem do JSON, e cada afirmação é conferida nele ----


def _inteiros(x: float) -> str:
    """Uma fração em porcentagem sem casas, como o relatório curto a escreve; o documento tem as casas."""
    return f"{round(100 * x)}%"


def _celulas(res: Mapping[str, Any]) -> dict[tuple[str, int, float, str], Mapping[str, Any]]:
    return {(c["destino"], c["anos"], c["tamanho"], c["sinal"]): c for c in res["medidas"]["celulas"]}


def premissas_da_leitura(res: Mapping[str, Any]) -> list[str]:
    """As afirmações do relatório curto que não são só números; a lista das que não valem no resultado."""
    por = _celulas(res)
    partes = sorted({k[2] for k in por if k[0]})
    dias = sorted({k[2] for k in por if not k[0]})

    def fracoes(destino: str, anos: int, sinal: str) -> list[float]:
        return [por[destino, anos, p, sinal]["fracao"] or 0.0 for p in partes]

    um, dois = (fracoes("outro_nao_circulante", a, "juro") for a in (1, 2))
    menor = {(m["anos"], m["marca"]): m["menor_parte"] for m in res["leitura"]["marcas"]}
    m1, m2 = (fracoes("outro_nao_circulante", a, "mscore") for a in (1, 2))
    outros = [por[d, a, p, "mscore"][k] for d in ("outro_circulante", "fornecedores") for a in (1, 2) for p in partes
              for k in ("passam_a_disparar", "deixam_de_disparar")]  # fmt: skip
    d1, d2 = (fracoes("fornecedores", a, "dpo") for a in (1, 2))
    atraso = {d: {s: por["", 1, d, s] for s in ("dpo", "mscore", "juro")} for d in dias}
    provas = {
        "a hipótese depende da marca": res["leitura"]["hipotese"] == "depende_da_marca",
        "por um ano, com 80% escondidos, mais de 4 em 10 continuam sem disparar o juro": um[-1] < 0.6,
        "por dois anos, o juro vê mais do que por um, em cada parte": all(b > a for a, b in zip(um, dois, strict=True)),
        "1 em cada 10 chega com menos de 40% nos dois casos, e metade só com 40% ou mais": all(
            menor[a, 0.1] < 0.4 <= menor[a, 0.5] for a in (1, 2)
        )
        and menor[1, 0.1] == menor[2, 0.1],
        "em fornecedores, o DPO vê o primeiro ano mais do que o segundo, em cada parte": all(
            a > b for a, b in zip(d1, d2, strict=True)
        ),
        "o melhor caso do M-score é o de 80% no não circulante por um ano, e fica abaixo de 5%": m1[-1]
        == max(*m1, *m2)
        and m1[-1] < 0.05,
        "no circulante e em fornecedores, o M-score não muda": set(outros) == {0},
        "no atraso, o juro não muda e o M-score nunca passa a disparar": all(
            c["juro"]["passam_a_disparar"] == c["juro"]["deixam_de_disparar"] == c["mscore"]["passam_a_disparar"] == 0
            for c in atraso.values()
        ),
        "no atraso, o DPO sobe com os dias: menos de 1 em 10 com 10 dias e mais de 8 em 10 com 60": atraso[10]["dpo"][
            "fracao"
        ]
        < 0.1
        and atraso[60]["dpo"]["fracao"] > 0.8,
        "o v1 já disparava em perto de metade": abs(res["universo"]["em_alerta"]["v1"] / res["universo"]["empresa_anos"]
                                                    - 0.5) < 0.02,
    }  # fmt: skip
    return [k for k, vale in provas.items() if not vale]


def relatorio(res: Mapping[str, Any], lang: str) -> str:
    por, u = _celulas(res), res["universo"]
    menor = {(m["anos"], m["marca"]): m["menor_parte"] for m in res["leitura"]["marcas"]}
    juro = {(a, p): por["outro_nao_circulante", a, p, "juro"] for a in (1, 2) for p in (0.2, 0.4, 0.8)}
    pior, m60 = juro[1, 0.8], por["", 1, 60, "mscore"]
    n = {
        "id": res["id"], "v": res["versao_da_ficha"], "commit": f"`{res['execucao']['commit'][:7]}`",
        "de": res["exercicios"][0], "ate": res["exercicios"][1],
        **{f"j{a}_{_t(p)[:-1]}": _inteiros(c["fracao"]) for (a, p), c in juro.items()},
        "calam": _i(pior["nao_disparavam"] - pior["passam_a_disparar"], lang), "n0": _i(pior["nao_disparavam"], lang),
        "m_10": _t(menor[1, 0.1]), "m1_50": _t(menor[1, 0.5]), "m2_50": _t(menor[2, 0.5]),
        **{f"d{a}_10": _inteiros(por["fornecedores", a, 0.1, "dpo"]["fracao"]) for a in (1, 2)},
        "m1_80": _inteiros(por["outro_nao_circulante", 1, 0.8, "mscore"]["fracao"]),
        **{f"a{d}": _inteiros(por["", 1, d, "dpo"]["fracao"]) for d in (10, 30, 60)},
        "m60": _i(m60["deixam_de_disparar"], lang),
        "m_antes": _i(m60["empresa_anos"] - m60["nao_disparavam"], lang),
        "v1": _i(u["em_alerta"]["v1"], lang), "n": _i(u["empresa_anos"], lang),
    }  # fmt: skip
    r = RELATORIO[lang]
    return "\n".join([f"# {r['titulo'].format(**n)}", "", "> " + r["aviso"].format(**n), "",
                      *("- " + x.format(**n) for x in r["pontos"]), ""])  # fmt: skip


RELATORIO: dict[str, dict[str, Any]] = {
    "pt": {
        "titulo": "Relatório curto do {id}, versão {v}",
        "aviso": "**exploratório, não registrado.** Gerado por `python -m chiocca.laboratorio.brasil.br_exp_004 "
        "--documentos` a partir do resultado ([`BR-EXP-004-v1.json`](../resultados/BR-EXP-004-v1.json); "
        "[documento](../resultados/BR-EXP-004-v1.md)), pela [ficha](../BR-EXP-004-v1.md) com o desenho aprovado por "
        "Roberto em 25/12/2026. Não muda o v1, o v2, o estudo 2, a política de sinais nem o produto. Só agregados, "
        "sem nenhuma lista de companhias. Um alerta não é acusação.",
        "pontos": [
            "**A pergunta:** quanto uma companhia precisa esconder de dívida, ou atrasar a fornecedor, para cada sinal "
            "do v1 disparar? As injeções são nossas, nos números entregues de {de} a {ate}. Nenhum caso e nenhuma "
            "republicação entram na conta.",
            "**Conferências antes de medir** (execução no commit {commit}): as entradas têm os SHA-256 da ficha; a "
            "execução limpa é a do estudo 1, empresa-ano por empresa-ano; a injeção de zero devolve cada sinal e cada "
            "alerta; e o que não podia mudar não mudou.",
            "**Dívida escondida por um ano: o juro implícito vê pouco.** Com 20% da dívida fora das linhas de "
            "empréstimos, {j1_20} das empresa-anos que não disparavam passam a disparar; com 40%, {j1_40}; com 80%, "
            "{j1_80}. Mesmo com 80% escondidos, {calam} de {n0} continuam sem disparar.",
            "**Por dois anos seguidos, ele vê mais:** {j2_20} com 20%, {j2_40} com 40% e {j2_80} com 80%. A razão é a "
            "conta: ela divide a despesa financeira pela média da dívida do começo e do fim do ano, e no primeiro ano "
            "a dívida do começo ainda está inteira.",
            "**A hipótese depende do que se chama de reagir.** Ela dizia que o juro implícito só reage quando a parte "
            "escondida é grande (aqui, 40% da dívida ou mais). Se reagir é disparar em 1 de cada 10, bastam {m_10} "
            "escondidos, e ela cai. Se é disparar em metade, são precisos {m1_50} por um ano ou {m2_50} por dois, e "
            "ela se sustenta. O desenho não disse a marca, e a ficha deixou as três lado a lado.",
            "**Para onde a dívida vai decide quem a vê.** Posta em fornecedores, como no risco sacado, ela aparece no "
            "DPO logo no primeiro ano: com 10% escondidos, {d1_10} das que não disparavam o DPO passam a disparar. No "
            "segundo ano, com a mesma parte escondida, são {d2_10}, porque o DPO compara com o ano anterior, que já "
            "tem a injeção. Ele vê o ano em que a manobra começa, não o ano em que ela continua.",
            "**O M-score quase não vê dívida escondida.** No melhor caso (80% no passivo não circulante, por um ano), "
            "{m1_80} das que não disparavam passam a disparar. Com a dívida no passivo circulante ou em fornecedores, "
            "nenhuma.",
            "**Atraso a fornecedor: o DPO vê, se o atraso for grande.** Com 10 dias de custo a mais, {a10} das que não "
            "disparavam passam a disparar; com 30, {a30}; com 60, {a60}. O juro implícito não muda. O M-score anda "
            "para o lado errado, porque o caixa operacional sobe: nenhuma empresa-ano passa a disparar e, com 60 "
            "dias, {m60} das {m_antes} que disparavam deixam de disparar.",
            "**Ver não é distinguir.** Antes de qualquer injeção, o v1 já disparava em {v1} das {n} empresa-anos. "
            "Estas contas mostram o que cada sinal enxerga, não quantos alarmes falsos vêm junto.",
            "**O que isto não diz:** quantas manipulações de verdade cada sinal encontra. As injeções são simples, "
            "entram uma de cada vez, e a despesa financeira fica igual por desenho: quem também esconde o juro não "
            "aparece aqui. O resultado não escolhe, não descarta e não muda sinal nenhum. Nada disto vale "
            "automaticamente para os EUA.",
            '**Decisão de Roberto de 25/12/2026:** fica sem marca de "reagir". Os números aparecem lado a lado, '
            "porque escolher a marca depois do resultado não vale.",
        ],
    },
    "en": {
        "titulo": "Short report of {id}, version {v}",
        "aviso": "**exploratory, not registered.** Generated by `python -m chiocca.laboratorio.brasil.br_exp_004 "
        "--documentos` from the result "
        "([`BR-EXP-004-v1.json`](../../../../laboratorio/brasil/resultados/BR-EXP-004-v1.json); "
        "[document](../results/BR-EXP-004-v1.md)), under the [card](../BR-EXP-004-v1.md) with the design approved by "
        "Roberto on 2026-12-25. It does not change v1, v2, study 2, the signal policy or the product. Only "
        "aggregates, with no list of companies. An alert is not an accusation.",
        "pontos": [
            "**The question:** how much debt does a company have to hide, or how long does it have to delay suppliers, "
            "for each v1 signal to fire? The injections are ours, on the numbers delivered from {de} to {ate}. No case "
            "and no restatement enters the calculation.",
            "**Checks before measuring** (run at commit {commit}): the inputs have the card's SHA-256; the clean run "
            "is that of study 1, company-year by company-year; the injection of zero gives back each signal and each "
            "alert; and what could not change did not change.",
            "**Debt hidden for one year: the implied interest sees little.** With 20% of the debt out of the "
            "borrowings lines, {j1_20} of the company-years that did not fire start to fire; with 40%, {j1_40}; with "
            "80%, {j1_80}. Even with 80% hidden, {calam} of {n0} still do not fire.",
            "**For two years in a row, it sees more:** {j2_20} with 20%, {j2_40} with 40% and {j2_80} with 80%. The "
            "reason is the calculation: it divides the financial expense by the average of the debt at the start and "
            "at the end of the year, and in the first year the debt at the start is still whole.",
            "**The hypothesis depends on what is called reacting.** It said that the implied interest only reacts when "
            "the hidden part is large (here, 40% of the debt or more). If reacting is firing in 1 of every 10, {m_10} "
            "hidden is enough, and it falls. If it is firing in half, it takes {m1_50} for one year or {m2_50} for "
            "two, and it holds. The design did not state the mark, and the card left the three side by side.",
            "**Where the debt goes decides who sees it.** Put into payables, as in supply chain financing, it shows in "
            "the DPO in the very first year: with 10% hidden, {d1_10} of those that did not fire the DPO start to "
            "fire. In the second year, with the same part hidden, it is {d2_10}, because the DPO compares with the "
            "year before, which already has the injection. It sees the year in which the manoeuvre starts, not the "
            "year in which it goes on.",
            "**The M-score hardly sees hidden debt.** In the best case (80% in the non-current liabilities, for one "
            "year), {m1_80} of those that did not fire start to fire. With the debt in the current liabilities or in "
            "payables, none.",
            "**Delay to suppliers: the DPO sees it, if the delay is large.** With 10 more days of cost, {a10} of those "
            "that did not fire start to fire; with 30, {a30}; with 60, {a60}. The implied interest does not change. "
            "The M-score moves the wrong way, because operating cash flow rises: no company-year starts to fire and, "
            "with 60 days, {m60} of the {m_antes} that fired stop firing.",
            "**Seeing is not telling apart.** Before any injection, v1 already fired in {v1} of the {n} company-years. "
            "These calculations show what each signal sees, not how many false alarms come with it.",
            "**What this does not say:** how many real manipulations each signal finds. The injections are simple, go "
            "in one at a time, and the financial expense stays the same by design: whoever also hides the interest "
            "does not appear here. The result does not choose, discard or change any signal. None of this "
            "automatically holds for the US.",
            '**Roberto\'s decision of 2026-12-25:** no mark of "reacting" is set. The numbers appear side by side, '
            "because choosing the mark after the result does not count.",
        ],
    },
}
