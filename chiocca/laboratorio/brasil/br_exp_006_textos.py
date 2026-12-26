"""Os textos do documento gerado do BR-EXP-006 (PT e EN), escritos antes de rodar para cada leitura possível de cada uma
das duas candidatas, e para o índice que não passou pela porta, e o relatório curto, escrito depois do resultado. Toda
frase que usa a leitura "acrescenta" diz, nela mesma, que a candidata não venceu o histórico de republicações."""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from dataclasses import replace
from typing import Any

from chiocca.base import RAIZ
from chiocca.laboratorio.brasil import indice_de_pesos as ip
from chiocca.laboratorio.brasil import medida_unica_textos as mt
from chiocca.laboratorio.brasil import nota_dos_motivos
from chiocca.laboratorio.brasil.br_exp_001_textos import _i, _num, _pct, _pp
from chiocca.laboratorio.brasil.br_exp_003 import LIMITE_DE_Z
from chiocca.laboratorio.brasil.br_exp_003_textos import acertos_esperados

ACONTECIMENTOS = RAIZ / "docs" / "acontecimentos_numeros.json"

INDICE = {
    "pt": {ip.APRENDIDA: "o índice, com os pesos aprendidos", ip.SIMPLES: "o índice, com pesos iguais"},
    "en": {ip.APRENDIDA: "the index, with the learned weights", ip.SIMPLES: "the index, with equal weights"},
}

PALAVRAS = {
    "pt": mt.Palavras(
        regras={"demora": "a demora", "reentregas": "a reentrega", "marcas": "as marcas juntas",
                "regra_boba": "regra boba", "historico": "histórico de republicações"},
        ligada="ligada ao trimestre reapresentado para menos", historico="histórico de republicações",
        em_alerta="Trimestres para menos em alerta", do_periodo="Dos trimestres para menos do período",
        acontecimentos="os casos de trimestre reapresentado para menos", sem="sem trimestre para menos",
        com="com trimestre para menos", nunca="nunca tinham republicado",
    ),
    "en": mt.Palavras(
        regras={"demora": "the delay", "reentregas": "the refiling", "marcas": "the marks together",
                "regra_boba": "naive rule", "historico": "restatement history"},
        ligada="linked to the quarter restated downward", historico="restatement history",
        em_alerta="Downward quarters in alert", do_periodo="Of the period's downward quarters",
        acontecimentos="the cases of a quarter restated downward", sem="without a downward quarter",
        com="with a downward quarter", nunca="had never restated",
    ),
}  # fmt: skip

QUEM = {
    "pt": {"conduta": ("A conduta", "ela"), "indice": ("O índice", "ele")},
    "en": {"conduta": ("The conduct candidate", "it"), "indice": ("The index", "it")},
}

LEITURAS: dict[str, dict[str, str]] = {
    "pt": {
        "vence": "**{quem} venceu.** Em 2018 a 2022, a candidata “{nome}” cumpriu as três condições escritas antes: "
        "ficou ligada ao trimestre reapresentado para menos entre companhias do mesmo exercício e do mesmo decil de "
        "alavancagem, acertou mais que a regra boba e acertou mais que o histórico de republicações. Pela leitura "
        "escrita antes, ela é candidata a sinal do v3, a confirmar em exercícios novos.",
        "acrescenta": "**{quem} só acrescenta: {ele} não venceu o histórico de republicações.** Em 2018 a 2022, a "
        "candidata “{nome}” cumpriu as condições (1) e (2) e também a (1) só entre as companhias que nunca tinham "
        "republicado. Isso não é vitória.",
        "nenhuma": "**{quem} não venceu nem cumpriu a leitura intermediária.** Em 2018 a 2022, a candidata “{nome}” "
        "não cumpriu as condições escritas antes; a tabela diz quais. Pela leitura escrita antes, o v3 não parte dela.",
    },
    "en": {
        "vence": "**{quem} won.** In 2018 to 2022, the candidate “{nome}” met the three conditions written beforehand: "
        "it was linked to the quarter restated downward among companies of the same fiscal year and the same leverage "
        "decile, it hit more than the naive rule and it hit more than the restatement history. By the reading written "
        "beforehand, it is a candidate signal for v3, to be confirmed in new fiscal years.",
        "acrescenta": "**{quem} only adds: {ele} did not beat the restatement history.** In 2018 to 2022, the "
        "candidate “{nome}” met conditions (1) and (2) and also (1) only among the companies that had never restated. "
        "This is not a win.",
        "nenhuma": "**{quem} neither won nor met the intermediate reading.** In 2018 to 2022, the candidate “{nome}” "
        "did not meet the conditions written beforehand; the table says which. By the reading written beforehand, v3 "
        "does not start from it.",
    },
}

ROTULOS: dict[str, dict[str, Any]] = {
    "pt": {
        "titulo": "Resultado do BR-EXP-006: a conduta e o índice, medidos juntos, com 10% de alertas por exercício",
        "titulo_sozinha": "Resultado do BR-EXP-006: a conduta da companhia antes do corte, com 10% de alertas por "
        "exercício",
        "aviso": "**Exploratório, não registrado.** Gerado de `docs/laboratorio/brasil/resultados/{id}-v{v}.json` "
        "([ficha {id}, versão {v}](../{id}-v{v}.md), aprovada por Roberto em 25/12/2026). A pergunta: com 10% das "
        "empresa-anos em alerta em cada exercício, a conduta da companhia até o corte{ou_o_indice} "
        "acha os trimestres reapresentados para menos melhor que a regra boba e que o histórico de republicações? O "
        "trimestre para menos é o que o ITR do ano seguinte mostra com o lucro ou o patrimônio menor. {motivos} Tudo "
        "dentro do lacre do produto (versões entregues até 31/12/2024). Corrigir um número não prova irregularidade, e "
        "um alerta não é acusação. O resultado não muda o v1, o v2, o estudo 2, a política de sinais nem o produto.",
        "ou_o_indice": " ou o índice de pesos aprendidos",
        "com_motivos": "A correção só por norma ou política contábil nova não conta "
        "([regra](../../../regra-dos-motivos.md)).",
        "sem_2012": "A leitura dos motivos não alcançou os 80% ([regra](../../../regra-dos-motivos.md)): ela não é "
        "usada, e o exercício de 2012 sai inteiro da escolha.",
        "resposta": "A resposta",
        "juntas": "As duas passaram, e elas não são juntadas: pela regra escrita antes, o agente só relata, e Roberto "
        "decide.",
        "sozinha": "O índice de pesos aprendidos não passou pela porta do [BR-EXP-008](BR-EXP-008-v1.md) e não foi "
        "medido aqui. A conduta foi medida sozinha, com os cortes da versão 1 da ficha.",
        "cortes": "Como são duas medidas na mesma execução, o corte é mais duro para cada uma.",
        "gasto": "Depois desta medida, o trimestre reapresentado para menos de 2018 a 2022 está gasto: nenhum outro "
        "sinal é medido contra ele.",
        "da_conduta": "As condições da conduta: {nome}",
        "do_indice": "As condições do índice: {nome}",
        "escolha": "A escolha da conduta, em 2011 a 2016",
        "escolha_nota": "A escolhida é a de maior precisão: “{nome}”. Escolher a melhor de três favorece quem teve "
        "sorte nesses exercícios, e por isso esta tabela não é evidência a favor dela.",
        "unica": "A medida única, em 2018 a 2022",
        "unica_nota": "Só as candidatas e as duas regras a vencer foram medidas aqui, uma vez, no mesmo dado. Quem "
        "republicou o ano fica fora da conta, dos dois lados.",
        "novas": "Só entre as companhias que nunca tinham republicado",
        "quem": "Quem entrou",
        "quem_nota": "O alerta é dado entre todas as avaliadas do exercício. Sem valor, e por isso nunca em alerta: "
        "{demora} na demora, {reentregas} na reentrega e {marcas} nas marcas juntas.",
        "quem_indice": "No índice, de 2018 a 2022, são {indice}: falta o lucro, o caixa operacional ou o ativo.",
        "ja_republicaram": "Já tinham republicado",
        "empate": "No empate da reentrega e das marcas juntas, vale a maior demora e, depois, a maior alavancagem.",
        "conferencias": "Conferências antes de medir",
        "conferencias_lista": [
            "As entradas têm os SHA-256 da ficha.",
            "As avaliadas são as do estudo 1.",
            "Os acontecimentos, antes e depois da regra dos motivos, e as marcas até o corte são os das contagens "
            "públicas (`docs/acontecimentos_numeros.json`).",
            "O índice congelado tem o SHA-256 do resultado do BR-EXP-008.",
            "Os decis e o erro da condição (1) são os das funções da confirmação dos EUA, no mesmo sorteio.",
        ],
        "limites": "O que este resultado não diz",
        "limites_nota": "Os limites estão na ficha. A CVM só guarda a última versão de cada ITR: quem corrigiu o "
        "trimestre entregando o próprio ITR de novo não aparece aqui. São poucos acontecimentos, e só um efeito grande "
        "apareceria. Os exercícios de 2018 a 2022 já tinham sido usados com outros desfechos: nada aqui é confirmação. "
        "Companhias abertas brasileiras não financeiras; não vale automaticamente para os EUA.",
        "execucao": "Execução",
    },
    "en": {
        "titulo": "Result of BR-EXP-006: the conduct and the index, measured together, with 10% of alerts per fiscal "
        "year",
        "titulo_sozinha": "Result of BR-EXP-006: the company's conduct before the cutoff, with 10% of alerts per "
        "fiscal year",
        "aviso": "**Exploratory, not registered.** Generated from `docs/laboratorio/brasil/resultados/{id}-v{v}.json` "
        "([card {id}, version {v}](../{id}-v{v}.md), approved by Roberto on 2026-12-25). The question: with 10% of the "
        "company-years in alert in each fiscal year, does the company's conduct up to the cutoff{ou_o_indice} "
        "find the quarters restated downward better than the naive rule and than the restatement "
        "history? A downward quarter is one that the next year's ITR shows with a smaller net income or equity. "
        "{motivos} Everything within the product seal (versions delivered by 2024-12-31). Correcting a number does not "
        "prove an irregularity, and an alert is not an accusation. The result does not change v1, v2, study 2, the "
        "signal policy or the product.",
        "ou_o_indice": " or the learned-weights index",
        "com_motivos": "A correction only for a new accounting standard or policy does not count "
        "([rule](../../../reasons-rule.md)).",
        "sem_2012": "The reading of the reasons did not reach the 80% ([rule](../../../reasons-rule.md)): it is not "
        "used, and fiscal year 2012 leaves the choice entirely.",
        "resposta": "The answer",
        "juntas": "Both passed, and they are not joined: by the rule written beforehand, the agent only reports, and "
        "Roberto decides.",
        "sozinha": "The learned-weights index did not pass the gate of [BR-EXP-008](BR-EXP-008-v1.md) and was not "
        "measured here. The conduct was measured alone, with the cuts of the card's version 1.",
        "cortes": "As there are two measurements in the same run, the cut is harder for each one.",
        "gasto": "After this measurement, the quarter restated downward of 2018 to 2022 is spent: no other signal is "
        "measured against it.",
        "da_conduta": "The conditions of the conduct: {nome}",
        "do_indice": "The conditions of the index: {nome}",
        "escolha": "The choice of the conduct, in 2011 to 2016",
        "escolha_nota": "The chosen one is the one with the highest precision: “{nome}”. Picking the best of three "
        "favors whoever was lucky in those fiscal years, and so this table is not evidence in its favor.",
        "unica": "The single measurement, in 2018 to 2022",
        "unica_nota": "Only the candidates and the two rules to beat were measured here, once, on the same data. "
        "Whoever restated the year is out of the count, on both sides.",
        "novas": "Only among the companies that had never restated",
        "quem": "Who entered",
        "quem_nota": "The alert is given among all those evaluated in the fiscal year. Without a value, and so never "
        "in alert: {demora} for the delay, {reentregas} for the refiling and {marcas} for the marks together.",
        "quem_indice": "For the index, from 2018 to 2022, they are {indice}: net income, operating cash flow or total "
        "assets are missing.",
        "ja_republicaram": "Had already restated",
        "empate": "In a tie of the refiling and of the marks together, the longest delay comes first and then the "
        "highest leverage.",
        "conferencias": "Checks before measuring",
        "conferencias_lista": [
            "The inputs have the card's SHA-256.",
            "Those evaluated are those of study 1.",
            "The events, before and after the reasons rule, and the marks up to the cutoff are those of the public "
            "counts (`docs/acontecimentos_numeros.json`).",
            "The frozen index has the SHA-256 of BR-EXP-008's result.",
            "The deciles and the error of condition (1) are those of the US confirmation's functions, in the same draw."
            "",
        ],
        "limites": "What this result does not say",
        "limites_nota": "The limits are in the card. The CVM keeps only the last version of each ITR: whoever "
        "corrected the quarter by filing the ITR itself again does not appear here. There are few events, and only a "
        "large effect would show. Fiscal years 2018 to 2022 had already been used with other outcomes: nothing here is "
        "confirmation. Brazilian non-financial listed companies; it does not automatically hold for the US.",
        "execucao": "Run",
    },
}


def resposta(res: Mapping[str, Any], p: mt.Palavras, lang: str) -> list[str]:
    """Um parágrafo por candidata, com a leitura dela, e o que se faz com as duas."""
    r, feitas = ROTULOS[lang], res["candidatas"]
    linhas: list[str] = []
    for k, c in feitas.items():
        quem, ele = QUEM[lang][k]
        linhas += [LEITURAS[lang][c["leitura"]].format(quem=quem, ele=ele, nome=p.regras[c["candidata"]]), ""]
    if len(feitas) == 1:
        linhas += [r["sozinha"], ""]
    elif all(c["leitura"] != "nenhuma" for c in feitas.values()):
        linhas += [r["juntas"], ""]
    return [*linhas, r["gasto"], ""]


def documento(res: Mapping[str, Any], lang: str) -> str:
    r, u, feitas = ROTULOS[lang], res["universo"], res["candidatas"]
    p = PALAVRAS[lang]
    p = replace(p, regras={**p.regras, "indice": INDICE[lang][res["indice"]["versao"]]})
    nome = p.regras[res["escolha"]["escolhida"]]
    quem = {"id": res["id"], "v": res["versao_da_ficha"]}
    motivos = r["sem_2012" if res["sem_2012"] else "com_motivos"]
    titulo_geral, ou_o_indice = (r["titulo"], r["ou_o_indice"]) if len(feitas) == 2 else (r["titulo_sozinha"], "")
    condicoes: list[str] = []
    for k, c in feitas.items():
        titulo = r["da_conduta" if k == "conduta" else "do_indice"].format(nome=p.regras[c["candidata"]])
        condicoes += [f"## {titulo}", "", *mt.condicoes(c, p, lang), ""]
    primeira, *outras = feitas.values()
    juntas = [*(c["medida"]["medidas"]["celulas"][0] for c in (primeira, *outras)),
              *primeira["medida"]["medidas"]["celulas"][1:]]  # fmt: skip
    novas: list[str] = []
    for c in feitas.values():
        antes = f"“{p.regras[c['candidata']]}”: " if outras else ""
        novas += [antes + mt.novas(c, lang), ""]
    sem_valor = {c: _i(n, lang) for c, n in u["sem_valor"].items()}
    linhas = [
        f"# {titulo_geral}", "",
        "> " + r["aviso"].format(**quem, motivos=motivos, ou_o_indice=ou_o_indice), "",
        f"## {r['resposta']}", "",
        *resposta(res, p, lang),
        *condicoes,
        *([r["cortes"], ""] if outras else []),
        mt.nota_das_condicoes(primeira, res["execucao"], p, lang), "",
        f"## {r['escolha']}", "",
        r["escolha_nota"].format(nome=nome), "",
        *mt.regras(res["escolha"]["medidas"]["celulas"], p, lang), "",
        f"## {r['unica']}", "",
        r["unica_nota"], "",
        *mt.regras(juntas, p, lang), "",
        f"## {r['novas']}", "",
        *novas,
        f"## {r['quem']}", "",
        " ".join([r["quem_nota"].format(**sem_valor), *([r["quem_indice"].format(**sem_valor)] if outras else []),
                  r["empate"]]), "",
        *mt.quem_entrou(u["por_exercicio"], lang, r["ja_republicaram"]), "",
        f"## {r['conferencias']}", "",
        *(f"- {c}" for c in r["conferencias_lista"]), "",
        f"## {r['limites']}", "",
        r["limites_nota"], "",
        f"## {r['execucao']}", "",
        mt.execucao(res["execucao"], lang), "",
    ]  # fmt: skip
    return "\n".join(linhas)


# ---- o relatório curto, escrito depois do resultado ----


def _por_regra(parte: Mapping[str, Any]) -> dict[str, Mapping[str, Any]]:
    return {c["regra"]: c for c in parte["medidas"]["celulas"]}


def _publicas(periodo: str) -> dict[str, Any]:
    """As contagens públicas do trimestre reapresentado para menos num período, antes e depois da regra dos motivos."""
    d: dict[str, Any] = json.loads(ACONTECIMENTOS.read_text(encoding="utf-8"))
    p: dict[str, Any] = d["trimestre_para_menos"]["periodos"][periodo]
    return p


def sorteio_da_escolha() -> tuple[float, float]:
    """A taxa de base dos exercícios da escolha, em faixa: o total é escondido porque a regra tirou menos de 5."""
    p = _publicas("2011-2016")
    return (p["antes"] - 4) / p["empresa_anos"], (p["antes"] - 1) / p["empresa_anos"]


def _esperados(c: Mapping[str, Any], vezes: float) -> float:
    return acertos_esperados(c["empresa_anos"], c["em_alerta"], c["eventos"], vezes)


def premissas_da_leitura(res: Mapping[str, Any]) -> list[str]:
    """As afirmações do relatório curto que não são só números; a lista das que não valem no resultado."""
    conduta, indice = (res["candidatas"][k] for k in ("conduta", "indice"))
    antes, depois = _por_regra(res["escolha"]), _por_regra(conduta["medida"])
    d, i = depois["demora"], _por_regra(indice["medida"])["indice"]
    base, z = d["taxa_de_base"], conduta["medida"]["dentro_dos_decis"]["z"]
    provas = {
        "a de conduta é a demora, e o índice é o de pesos iguais": conduta["candidata"] == "demora"
        and res["indice"] == {"entra": True, "versao": ip.SIMPLES},
        "nenhuma das duas passou": {conduta["leitura"], indice["leitura"]} == {"nenhuma"},
        "a demora cumpriu a (2) e a (3), e só elas": list(conduta["condicoes"].values()) == [False, True, True, False],
        "a demora também não passaria com o corte da versão 1": z < LIMITE_DE_Z < conduta["medida"]["corte_de_z"],
        "o índice não cumpriu nenhuma condição": not any(indice["condicoes"].values()),
        "o índice acertou mais que o sorteio, e as vantagens dele têm o limite inferior abaixo de zero": i["precisao"]
        > base
        and all(c["diferenca"] > 0 > c["limite_inferior"] for c in indice["medida"]["contra"].values()),
        "os acertos da demora ficam entre o dobro e o triplo da chance": _esperados(d, 2)
        < d["eventos_em_alerta"]
        < _esperados(d, 3),
        "os acertos do índice ficam entre o sorteio e o dobro da chance": _esperados(i, 1)
        < i["eventos_em_alerta"]
        < _esperados(i, 2),
        "as duas regras a vencer ficaram perto do sorteio na medida": all(
            abs(depois[r]["precisao"] - base) < 0.0025 for r in ("regra_boba", "historico")
        ),
        "na escolha, o histórico passou do dobro do sorteio": antes["historico"]["precisao"]
        > 2 * sorteio_da_escolha()[1],
        "a regra dos motivos tirou acontecimentos da medida": _publicas("2018-2022")["antes"] > d["eventos"],
    }
    return [k for k, vale in provas.items() if not vale]


def relatorio(res: Mapping[str, Any], simulacao: Sequence[Mapping[str, Any]], lang: str) -> str:
    """O relatório curto, com os números do resultado e, da simulação da ficha, a chance de cada uma vencer com 2 e com
    3 vezes de efeito."""
    conduta, indice = (res["candidatas"][k]["medida"] for k in ("conduta", "indice"))
    antes, depois, x = _por_regra(res["escolha"]), _por_regra(conduta), res["execucao"]
    a, b = depois["demora"], _por_regra(indice)["indice"]
    vence = {e: sorted(c["vence"] for c in simulacao if c["efeito"] == e) for e in (2.0, 3.0)}
    de, ate = sorteio_da_escolha()
    n = {
        "id": res["id"], "v": res["versao_da_ficha"], "commit": f"`{x['commit'][:7]}`",
        "avaliadas": _i(res["universo"]["empresa_anos"], lang), "com": _i(res["universo"]["com_a_medida"], lang),
        **{f"{k}_{c}": f(antes[r][campo], lang)
           for k, r in (("d", "demora"), ("r", "reentregas"), ("m", "marcas"), ("b", "regra_boba"), ("h", "historico"))
           for c, campo, f in (("n", "em_alerta", _i), ("q", "eventos_em_alerta", _i), ("p", "precisao", _pct))},
        "de": _pct(de, lang), "ate": _pct(ate, lang),
        **{f"{k}2_{c}": f(regra[campo], lang)
           for k, regra in (("a", a), ("i", b), ("b", depois["regra_boba"]), ("h", depois["historico"]))
           for c, campo, f in (("n", "em_alerta", _i), ("q", "eventos_em_alerta", _i), ("p", "precisao", _pct))},
        "trimestres": _i(a["eventos"], lang), "sorteio": _pct(a["taxa_de_base"], lang),
        "a_vezes": _num(a["precisao"] / a["taxa_de_base"], lang, 1),
        "i_vezes": _num(b["precisao"] / b["taxa_de_base"], lang, 1),
        **{f"{k}_z": _num(m["dentro_dos_decis"]["z"], lang, 2) for k, m in (("a", conduta), ("i", indice))},
        "a_dr": _pp(conduta["dentro_dos_decis"]["dr"], lang),
        "a_z_novas": _num(conduta["so_as_que_nunca_tiveram"]["z"], lang, 2),
        **{f"{k}_dif_{c}": _pp(m["contra"][r]["diferenca"], lang)
           for k, m in (("a", conduta), ("i", indice)) for c, r in (("b", "regra_boba"), ("h", "historico"))},
        "corte": _num(conduta["corte_de_z"], lang, 2), "corte_v1": _num(LIMITE_DE_Z, lang, 3),
        **{f"{k}_e{v}": _num(_esperados(c, v), lang, 1) for k, c in (("a", a), ("i", b)) for v in (1, 2, 3)},
        **{f"v{int(e)}{k}": f"{_num(100 * v, lang, 1)}%" for e, vs in vence.items()
           for k, v in (("a", vs[0]), ("b", vs[-1]))},
        "sem_a_regra": _i(_publicas("2018-2022")["antes"], lang),
    }  # fmt: skip
    r = RELATORIO[lang]
    return "\n".join([f"# {r['titulo'].format(**n)}", "", "> " + r["aviso"].format(**n), "",
                      *("- " + p.format(**n) for p in r["pontos"]),
                      "- " + nota_dos_motivos.nota(res["id"], lang), ""])  # fmt: skip


RELATORIO: dict[str, dict[str, Any]] = {
    "pt": {
        "titulo": "Relatório curto do {id}, versão {v}",
        "aviso": "**exploratório, não registrado.** Gerado por `python -m chiocca.laboratorio.brasil.br_exp_006 "
        "--documentos` a partir do resultado ([`BR-EXP-006-v2.json`](../resultados/BR-EXP-006-v2.json); "
        "[documento](../resultados/BR-EXP-006-v2.md)), pela [ficha](../BR-EXP-006-v2.md) aprovada por Roberto em "
        "25/12/2026. Não muda o v1, o v2, o estudo 2, a política de sinais nem o produto. Só agregados, sem nenhuma "
        "lista de companhias. Um alerta não é acusação.",
        "pontos": [
            "**A pergunta:** com 10% das empresa-anos em alerta em cada exercício, dá para achar os trimestres que o "
            "ITR do ano seguinte mostra com o lucro ou o patrimônio menor? Duas candidatas tentaram, na mesma "
            "execução: a conduta da companhia até o corte e o índice de seis quantias do balanço, com pesos iguais, "
            "congelado antes pelo [BR-EXP-008](BR-EXP-008-v1.md).",
            "**Conferências antes de medir** (execução no commit {commit}): as entradas têm os SHA-256 da ficha; as "
            "{avaliadas} empresa-anos são as avaliadas do estudo 1; os acontecimentos e as marcas são os das contagens "
            "públicas; o índice é o congelado pelo BR-EXP-008; e os decis e o erro são os das funções da confirmação "
            "dos EUA. {com} empresa-anos entram na conta; as outras republicaram o ano ou não têm um trimestre "
            "comparável no ITR seguinte.",
            "**A escolha da conduta, em 2011 a 2016:** “a demora”, os dias que a companhia leva para entregar a DFP, "
            "ficou na frente, com {d_q} trimestres para menos em {d_n} alertas ({d_p}). “A reentrega” teve {r_q} em "
            "{r_n}, e “as marcas juntas”, {m_q} em {m_n}. Um sorteio com o mesmo orçamento acertaria de {de} a {ate}. "
            "O histórico de republicações acertou {h_q} em {h_n}, e a regra boba, {b_q} em {b_n}.",
            "**A resposta da conduta: “a demora” não venceu.** Medida uma vez só, em 2018 a 2022, ela pôs {a2_n} "
            "empresa-anos em alerta e acertou {a2_q} dos {trimestres} trimestres para menos ({a2_p}). Um sorteio "
            "acertaria {sorteio}: ela acertou {a_vezes} vezes isso.",
            "**Ela cumpriu duas das quatro condições, e isso não é vitória.** Acertou mais que a regra boba "
            "({a_dif_b}) e que o histórico de republicações ({a_dif_h}), e as duas vantagens ficam acima de zero até "
            "no limite inferior. Mas, entre companhias com alavancagem parecida, a diferença ({a_dr}) pode ser só "
            "sorte: o z foi de {a_z}, contra o {corte} pedido. Com o corte da versão 1, de {corte_v1}, para uma "
            "candidata só, ela também não passaria. Só entre as companhias que nunca tinham republicado, o z foi de "
            "{a_z_novas}.",
            "**A resposta do índice: com pesos iguais, ele não venceu nem cumpriu nenhuma condição.** Acertou {i2_q} "
            "dos {trimestres} em {i2_n} alertas ({i2_p}), {i_vezes} vez o sorteio. Mas a vantagem sobre a regra boba "
            "({i_dif_b}) e sobre o histórico de republicações ({i_dif_h}) pode ser só sorte, e entre companhias com "
            "alavancagem parecida o z foi de {i_z}.",
            "**O tamanho disso:** um sorteio com os {a2_n} alertas da demora acertaria, em média, {a_e1} trimestres. "
            "Se quem está em alerta tivesse o dobro da chance das outras, o esperado seria {a_e2}; com o triplo, "
            "{a_e3}. Os {a2_q} dela ficam entre o dobro e o triplo. Com os {i2_n} do índice, seriam {i_e1}, {i_e2} e "
            "{i_e3}: os {i2_q} dele ficam entre o sorteio e o dobro. Esta conta foi escrita depois do resultado, só "
            "para ajudar a ler os números.",
            "**As duas regras a vencer acertaram quase o mesmo que um sorteio:** em 2018 a 2022, a regra boba "
            "acertou {b2_q} em {b2_n} ({b2_p}), e o histórico de republicações, {h2_q} em {h2_n} ({h2_p}). Em 2011 a "
            "2016, o histórico tinha acertado {h_p}, mais que o dobro do sorteio. Ele perdeu força de novo, como nas "
            "fichas 003 e 007.",
            "**O teste tinha pouca força, e isso estava escrito antes:** pela simulação da ficha, com três vezes a "
            "chance das outras, cada candidata venceria em {v3a} a {v3b} das vezes; com duas vezes, em {v2a} a {v2b}. "
            "Não vencer não prova que a ligação não existe.",
            "**A correção por norma nova:** por decisão de Roberto de 25/12/2026, ela não conta. A medida ficou com "
            "{trimestres} trimestres para menos, em vez de {sem_a_regra}. A conta com os {sem_a_regra} não foi feita.",
            "**Leitura:** pela leitura escrita antes, o v3 não parte de nenhuma das duas.",
            "**O trimestre reapresentado para menos de 2018 a 2022 está gasto,** como a ficha dizia: nenhum outro "
            "sinal será medido contra ele.",
            "**O que sobra:** nenhuma candidata das fichas 003, 006 e 007 passou. Por decisão de Roberto de "
            "25/12/2026, nesse caso o v3 não é escrito, e nenhum outro desfecho é procurado em 2010 a 2022. Sobram a "
            "lista lacrada do exercício de 2026 e os exercícios novos.",
            "**O que isto não diz:** corrigir um trimestre não prova irregularidade, e demorar para entregar também "
            "não. Quem corrigiu o trimestre entregando o próprio ITR de novo não aparece, porque a CVM só guarda a "
            "última versão. “A reentrega” e “as marcas juntas” não foram medidas em 2018 a 2022, e nada aqui fala "
            "delas nesses exercícios.",
            "**A execução:** rodou uma vez, sem desvio da ficha. Antes, o programa só tinha sido testado com dados "
            "inventados.",
        ],
    },
    "en": {
        "titulo": "Short report of {id}, version {v}",
        "aviso": "**exploratory, not registered.** Generated by `python -m chiocca.laboratorio.brasil.br_exp_006 "
        "--documentos` from the result "
        "([`BR-EXP-006-v2.json`](../../../../laboratorio/brasil/resultados/BR-EXP-006-v2.json); "
        "[document](../results/BR-EXP-006-v2.md)), under the [card](../BR-EXP-006-v2.md) approved by Roberto on "
        "2026-12-25. It does not change v1, v2, study 2, the signal policy or the product. Only aggregates, with no "
        "list of companies. An alert is not an accusation.",
        "pontos": [
            "**The question:** with 10% of the company-years in alert in each fiscal year, can one find the quarters "
            "that the next year's ITR shows with a smaller net income or equity? Two candidates tried, in the same "
            "run: the company's conduct up to the cutoff, and the index of six amounts of the financial statements, "
            "with equal weights, frozen beforehand by [BR-EXP-008](BR-EXP-008-v1.md).",
            "**Checks before measuring** (run at commit {commit}): the inputs have the card's SHA-256; the {avaliadas} "
            "company-years are those evaluated in study 1; the events and the marks are those of the public counts; "
            "the index is the one frozen by BR-EXP-008; and the deciles and the error are those of the US "
            "confirmation's functions. {com} company-years enter the count; the others restated the year or have no "
            "comparable quarter in the next ITR.",
            "**The choice of the conduct, in 2011 to 2016:** “the delay”, the days the company takes to file the DFP, "
            "came first, with {d_q} downward quarters in {d_n} alerts ({d_p}). “The refiling” had {r_q} in {r_n}, and "
            "“the marks together”, {m_q} in {m_n}. A draw on the same budget would hit {de} to {ate}. The restatement "
            "history hit {h_q} in {h_n}, and the naive rule, {b_q} in {b_n}.",
            "**The conduct's answer: “the delay” did not win.** Measured only once, in 2018 to 2022, it put {a2_n} "
            "company-years in alert and hit {a2_q} of the {trimestres} downward quarters ({a2_p}). A draw would hit "
            "{sorteio}: it hit {a_vezes} times that.",
            "**It met two of the four conditions, and that is not a win.** It hit more than the naive rule ({a_dif_b}) "
            "and than the restatement history ({a_dif_h}), and both advantages stay above zero even at the lower "
            "limit. But among companies with similar leverage the difference ({a_dr}) may be just luck: z was {a_z}, "
            "against the {corte} asked. With version 1's cut, {corte_v1}, for a single candidate, it would not pass "
            "either. Only among the companies that had never restated, z was {a_z_novas}.",
            "**The index's answer: with equal weights, it neither won nor met any condition.** It hit {i2_q} of the "
            "{trimestres} in {i2_n} alerts ({i2_p}), {i_vezes} times the draw. But the advantage over the naive rule "
            "({i_dif_b}) and over the restatement history ({i_dif_h}) may be just luck, and among companies with "
            "similar leverage z was {i_z}.",
            "**The size of this:** a draw with the delay's {a2_n} alerts would hit, on average, {a_e1} quarters. If "
            "those in alert had twice the others' chance, {a_e2} would be expected; with three times, {a_e3}. Its "
            "{a2_q} are between twice and three times. With the index's {i2_n}, they would be {i_e1}, {i_e2} and "
            "{i_e3}: its {i2_q} are between the draw and twice. This calculation was written after the result, only to "
            "help read the numbers.",
            "**The two rules to beat hit almost the same as a draw:** in 2018 to 2022, the naive rule hit {b2_q} in "
            "{b2_n} ({b2_p}), and the restatement history, {h2_q} in {h2_n} ({h2_p}). In 2011 to 2016, the history "
            "had hit {h_p}, more than twice the draw. It lost strength again, as in cards 003 and 007.",
            "**The test had little power, and that was written beforehand:** by the card's simulation, at three times "
            "the others' chance, each candidate would win {v3a} to {v3b} of the time; at twice, {v2a} to {v2b}. Not "
            "winning does not prove that the link does not exist.",
            "**The correction because of a new standard:** by Roberto's decision of 2026-12-25, it does not count. The "
            "measurement was left with {trimestres} downward quarters, instead of {sem_a_regra}. The calculation with "
            "the {sem_a_regra} was not made.",
            "**Reading:** by the reading written beforehand, v3 starts from neither of the two.",
            "**The quarter restated downward of 2018 to 2022 is spent,** as the card said: no other signal will be "
            "measured against it.",
            "**What remains:** no candidate of cards 003, 006 and 007 passed. By Roberto's decision of 2026-12-25, in "
            "that case v3 is not written, and no other outcome is sought in 2010 to 2022. What remains is the sealed "
            "list of fiscal year 2026 and the new fiscal years.",
            "**What this does not say:** correcting a quarter does not prove an irregularity, and neither does taking "
            "long to file. Whoever corrected the quarter by filing the ITR itself again does not appear, because the "
            "CVM keeps only the last version. “The refiling” and “the marks together” were not measured in 2018 to "
            "2022, and nothing here speaks of them in those fiscal years.",
            "**The run:** it ran once, with no deviation from the card. Before that, the program had only been tested "
            "with invented data.",
        ],
    },
}
