"""Os textos do documento gerado do BR-EXP-002 (PT e EN), escritos antes de rodar para cada leitura possível."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from chiocca.laboratorio.brasil.br_exp_001_textos import (
    _cabecalho,
    _data,
    _i,
    _intervalo,
    _linha,
    _num,
    _pct,
    _pp,
)

NOMES: dict[str, dict[str, str]] = {
    "pt": {
        "v1": "v1",
        "v2": "v2",
        "regra_boba": "regra boba",
        "queda": "quedas",
        "so_aumento": "só aumentos",
        "queda_ou_aumento": "quedas e aumentos juntos",
        "nos_decis": "dentro dos decis",
        "todas_juntas": "sem os decis, todas juntas",
        "no_exercicio": "sem os decis, dentro do exercício",
        "como_nos_eua": "a da confirmação dos EUA",
        "sem_os_erros_de_escala": "sem as empresa-anos com erro de escala",
        "com_folga_de_0,5%": "o erro de escala com folga de 0,5%",
        "exercicio_e_decil": "cada exercício e decil como uma célula",
        "ligado": "apareceu ligação",
        "nao_ligado": "não apareceu ligação",
        "no_limite": "no limite",
    },
    "en": {
        "v1": "v1",
        "v2": "v2",
        "regra_boba": "naive rule",
        "queda": "falls",
        "so_aumento": "only increases",
        "queda_ou_aumento": "falls and increases together",
        "nos_decis": "within the deciles",
        "todas_juntas": "without the deciles, all together",
        "no_exercicio": "without the deciles, within the fiscal year",
        "como_nos_eua": "the US confirmation's",
        "sem_os_erros_de_escala": "without the company-years with a scale error",
        "com_folga_de_0,5%": "the scale error with a 0.5% tolerance",
        "exercicio_e_decil": "each fiscal year and decile as one cell",
        "ligado": "a link appeared",
        "nao_ligado": "no link appeared",
        "no_limite": "at the limit",
    },
}

LEITURAS: dict[str, dict[str, str]] = {
    "pt": {
        "ligado_dentro_dos_decis": "**Ligado dentro dos decis.** Entre companhias do mesmo exercício e do mesmo decil "
        "de alavancagem, as em alerta do v1 têm mais quedas na DFP seguinte, nas quatro formas de contar. Pela "
        "leitura escrita antes, o v3 parte do v1.",
        "ligado_so_sem_os_decis": "**Ligado só sem os decis.** As companhias em alerta do v1 têm mais quedas na DFP "
        "seguinte, mas a ligação não aparece entre companhias do mesmo exercício e do mesmo decil de alavancagem. "
        "Pela leitura escrita antes, o v1 repete o endividamento.",
        "nao_ligado": "**Não apareceu ligação.** As companhias em alerta do v1 não têm mais quedas na DFP seguinte "
        "que as outras, além do erro da conta, nem dentro dos decis de alavancagem nem sem eles. Pela leitura escrita "
        "antes, o v3 precisa de outros sinais.",
    },
    "en": {
        "ligado_dentro_dos_decis": "**Linked within the deciles.** Among companies in the same fiscal year and the "
        "same leverage decile, those in v1's alert have more falls in the next DFP, in the four ways of counting. By "
        "the reading written beforehand, v3 starts from v1.",
        "ligado_so_sem_os_decis": "**Linked only without the deciles.** The companies in v1's alert have more falls in "
        "the next DFP, but the link does not show among companies in the same fiscal year and the same leverage "
        "decile. By the reading written beforehand, v1 repeats leverage.",
        "nao_ligado": "**No link appeared.** The companies in v1's alert do not have more falls in the next DFP than "
        "the others, beyond the calculation's error, either within the leverage deciles or without them. By the "
        "reading written beforehand, v3 needs other signals.",
    },
}

CONTROLES: dict[str, dict[str, str]] = {
    "pt": {
        "instabilidade": "**O controle acusa instabilidade.** O alerta se liga aos só aumentos pelo menos tanto quanto "
        "às quedas, em proporção à taxa de cada um: ele mede instabilidade, não resultado inflado.",
        "mais_as_quedas": "**O controle separa.** O alerta se liga mais às quedas que aos só aumentos, em proporção à "
        "taxa de cada um e além do erro da conta.",
        "nao_decide": "**O controle não decide.** Com {n} só aumentos, a conta não diz se o alerta se liga a eles "
        "tanto quanto às quedas.",
    },
    "en": {
        "instabilidade": "**The control points to instability.** The alert is linked to the only-increases at least as "
        "much as to the falls, in proportion to the rate of each: it measures instability, not inflated earnings.",
        "mais_as_quedas": "**The control separates.** The alert is linked more to the falls than to the "
        "only-increases, in proportion to the rate of each and beyond the calculation's error.",
        "nao_decide": "**The control does not decide.** With {n} only-increases, the calculation does not say whether "
        "the alert is linked to them as much as to the falls.",
    },
}

ROTULOS: dict[str, dict[str, Any]] = {
    "pt": {
        "titulo": "Resultado do BR-EXP-002: o alerta do v1 contra as republicações de 2010 a 2022",
        "aviso": "**Exploratório, não registrado.** Gerado de `docs/laboratorio/brasil/resultados/{id}-v{v}.json` "
        "([ficha {id}, versão {v}](../{id}-v{v}.md), com o desenho aprovado por Roberto em 25/12/2026). A pergunta: "
        "dentro do mesmo exercício e do mesmo decil de alavancagem, as companhias em alerta do v1 republicam mais? "
        "Exercícios de 2010 a 2022, com a DFP seguinte até a de 2023, dentro do lacre do produto (versões entregues "
        "até 31/12/2024). Republicar não prova irregularidade, e um alerta não é acusação. O resultado não muda o v1, "
        "o estudo 2, a política de sinais nem o produto.",
        "resposta": "A resposta",
        "numero": "Dentro dos decis, a taxa de quedas das em alerta menos a das outras (a DR) é de {dr}, com o "
        "intervalo de 95% de {ic} e z de {z}. A taxa de quedas nas {n} empresa-anos comparadas é de {taxa}.",
        "principal": "A medida principal, nas quatro formas de contar",
        "principal_nota": "A queda é a republicação que diminui o patrimônio ou o lucro na DFP seguinte. A DR é a "
        "média das diferenças de taxa dos decis de alavancagem, ponderada pelo tamanho de cada decil. O erro é o de "
        "{r} reamostragens de companhias que refazem os decis (semente {s}), e z é a DR dividida pelo erro. Aparece "
        "ligação se z passa de 1,645 mesmo dividido pelo maior fator, e não aparece se ele não passa nem dividido pelo "
        "menor (os fatores estão adiante).",
        "sem_a_dr": "Na forma com —, a contagem e a DR não aparecem: comparadas com as da primeira, deixariam deduzir "
        "uma contagem de 1 a 4. A leitura dessa forma está na tabela e conta como as outras.",
        "sem_decis": "Sem os decis",
        "sem_decis_nota": "A mesma conta sem separar pelo endividamento: com todas as empresa-anos juntas, como na "
        "seção 7.2 do pré-registro do estudo 2, e dentro de cada exercício.",
        "controle": "O controle: os só aumentos",
        "controle_nota": "Um resultado inflado aparece como queda na republicação. Se o alerta se liga aos só aumentos "
        "tanto quanto às quedas, ele mede instabilidade. Como há menos aumentos que quedas, cada DR dentro dos decis é "
        "dividida pela taxa do próprio grupo: {q} nas quedas e {a} nos só aumentos. A diferença é de {d}, com o "
        "intervalo de 95% de {ic} e z de {z}.",
        "descricao": "Como descrição",
        "descricao_nota": "Nenhuma destas contas decide nada, e são muitas. A regra boba põe em alerta o decil mais "
        "endividado; por isso ela só aparece sem os decis. Nas quedas, todas juntas, a DR do v1 menos a da regra boba "
        "é de {dr}, com o intervalo de 95% de {ic}.",
        "forma": "Forma de contar",
        "regra": "Regra",
        "desfecho": "Republicação",
        "comparacao": "Comparação",
        "empresa_anos": "Empresa-anos",
        "companhias": "Companhias",
        "em_alerta": "Em alerta",
        "eventos": "Republicações",
        "eventos_em_alerta": "Republicações em alerta",
        "taxa_em_alerta": "Taxa em alerta",
        "taxa_fora": "Taxa fora de alerta",
        "dr": "DR",
        "intervalo": "Intervalo de 95%",
        "z": "z",
        "estado": "Leitura",
        "fora": "Estratos de fora",
        "fora_nota": "Um estrato (o decil, o exercício ou o par dos dois) fica de fora quando todas as empresa-anos "
        "dele estão em alerta ou nenhuma está.",
        "mascara": 'As contagens de 1 a 4 aparecem como "menos de 5", e — marca o número que as revelaria.',
        "visao": "O que a conta conseguiria ver",
        "visao_nota": "Antes do cruzamento, as quedas foram sorteadas de novo dentro de cada exercício e decil, em {n} "
        "réplicas com {i} reamostragens cada. Sem efeito nenhum, o desvio de z é de {d}, e z passa de 1,645 em {p} das "
        "réplicas; o certo seria 5%. A leitura usa os fatores de {menor} a {maior}: o menor entre 1 e o desvio medido, "
        "e o maior entre o desvio medido e {eua}, o da confirmação dos EUA. Com o maior fator, a conta veria em 8 de "
        "10 vezes uma DR de {dr}: uma taxa de quedas em alerta {razao} vezes a das outras. Um efeito menor pode "
        "existir e não aparecer aqui.",
        "conferencias": "Conferências antes de medir",
        "conferencias_lista": [
            "As entradas têm os SHA-256 da ficha.",
            "As avaliadas e as em alerta do v1 em cada exercício são as registradas no estudo 1 "
            "(`docs/resultados_numeros.json`).",
            "As avaliadas e as em alerta do v2 em cada exercício são as de `docs/motor_v2_dentro_da_amostra.json`.",
            "A contagem das republicações é a de `docs/republicacoes_numeros.json`: {av} empresa-anos avaliadas, "
            "{fora} sem a DFP seguinte comparável e {n} comparadas, de {c} companhias, com {q} quedas, {a} só aumentos "
            "e {e} erros de escala.",
            "Os decis e o erro da medida principal são os das funções da confirmação dos EUA, no mesmo sorteio.",
        ],
        "universo": "Em alerta entre as comparadas: {v1} pelo v1, {v2} pelo v2 e {boba} pela regra boba. Sem a "
        "alavancagem, e por isso sem decil: {sem}.",
        "limites": "O que este resultado não diz",
        "limites_nota": "Os limites estão na ficha. Republicar pode ser correção de erro, mudança de política contábil "
        "ou exigência do regulador ou do auditor. Quem inflou o resultado e nunca corrigiu conta como sem queda. São "
        "os mesmos exercícios em que o v1 foi medido no estudo 1 e em que o v2 foi desenvolvido: nada aqui é "
        "confirmação. Companhias abertas brasileiras não financeiras; não vale automaticamente para os EUA.",
        "execucao": "Execução",
        "execucao_nota": "Commit `{commit}`, Python `{python}`, lock `{lock}`; de {inicio} a {fim}. As entradas e os "
        "SHA-256 estão no JSON.",
    },
    "en": {
        "titulo": "Result of BR-EXP-002: v1's alert against the restatements of 2010 to 2022",
        "aviso": "**Exploratory, not registered.** Generated from `docs/laboratorio/brasil/resultados/{id}-v{v}.json` "
        "([card {id}, version {v}](../{id}-v{v}.md), with the design approved by Roberto on 2026-12-25). The question: "
        "within the same fiscal year and the same leverage decile, do the companies in v1's alert restate more? Fiscal "
        "years 2010 to 2022, with the next DFP up to that of 2023, within the product seal (versions delivered by "
        "2024-12-31). A restatement does not prove an irregularity, and an alert is not an accusation. The result does "
        "not change v1, study 2, the signal policy or the product.",
        "resposta": "The answer",
        "numero": "Within the deciles, the rate of falls among those in alert minus that of the others (the DR) is "
        "{dr}, with a 95% interval of {ic} and z of {z}. The rate of falls in the {n} company-years compared is "
        "{taxa}.",
        "principal": "The main measure, in the four ways of counting",
        "principal_nota": "The fall is the restatement that reduces equity or net income in the next DFP. The DR is "
        "the average of the rate differences of the leverage deciles, weighted by the size of each decile. The error "
        "is that of {r} company resamples that recompute the deciles (seed {s}), and z is the DR divided by the error. "
        "A link appears if z passes 1.645 even divided by the largest factor, and no link appears if it does not pass "
        "even divided by the smallest (the factors are further on).",
        "sem_a_dr": "In the way with —, the count and the DR do not appear: compared with those of the first, they "
        "would let one deduce a count of 1 to 4. The reading of that way is in the table and counts like the others.",
        "sem_decis": "Without the deciles",
        "sem_decis_nota": "The same calculation without separating by leverage: with all the company-years together, "
        "as in section 7.2 of the study 2 pre-registration, and within each fiscal year.",
        "controle": "The control: the only-increases",
        "controle_nota": "Inflated earnings appear as a fall in the restatement. If the alert is linked to the "
        "only-increases as much as to the falls, it measures instability. As there are fewer increases than falls, "
        "each DR within the deciles is divided by the rate of its own group: {q} for the falls and {a} for the "
        "only-increases. The difference is {d}, with a 95% interval of {ic} and z of {z}.",
        "descricao": "As description",
        "descricao_nota": "None of these calculations decides anything, and there are many. The naive rule puts the "
        "most indebted decile in alert; that is why it appears only without the deciles. On the falls, all together, "
        "v1's DR minus the naive rule's is {dr}, with a 95% interval of {ic}.",
        "forma": "Way of counting",
        "regra": "Rule",
        "desfecho": "Restatement",
        "comparacao": "Comparison",
        "empresa_anos": "Company-years",
        "companhias": "Companies",
        "em_alerta": "In alert",
        "eventos": "Restatements",
        "eventos_em_alerta": "Restatements in alert",
        "taxa_em_alerta": "Rate in alert",
        "taxa_fora": "Rate outside alert",
        "dr": "DR",
        "intervalo": "95% interval",
        "z": "z",
        "estado": "Reading",
        "fora": "Strata left out",
        "fora_nota": "A stratum (the decile, the fiscal year or the pair of the two) is left out when all of its "
        "company-years are in alert or none is.",
        "mascara": 'Counts of 1 to 4 appear as "fewer than 5", and — marks a number that would reveal them.',
        "visao": "What the calculation could see",
        "visao_nota": "Before the crossing, the falls were drawn again within each fiscal year and decile, in {n} "
        "replicates with {i} resamples each. With no effect at all, the standard deviation of z is {d}, and z passes "
        "1.645 in {p} of the replicates; it should be 5%. The reading uses the factors from {menor} to {maior}: the "
        "smaller of 1 and the measured deviation, and the larger of the measured deviation and {eua}, that of the US "
        "confirmation. With the largest factor, the calculation would see in 8 out of 10 times a DR of {dr}: a rate of "
        "falls in alert {razao} times that of the others. A smaller effect may exist and not show here.",
        "conferencias": "Checks before measuring",
        "conferencias_lista": [
            "The inputs have the card's SHA-256.",
            "The company-years evaluated and in alert by v1 in each fiscal year are those registered in study 1 "
            "(`docs/resultados_numeros.json`).",
            "The company-years evaluated and in alert by v2 in each fiscal year are those of "
            "`docs/motor_v2_dentro_da_amostra.json`.",
            "The restatement count is that of `docs/republicacoes_numeros.json`: {av} company-years evaluated, {fora} "
            "without a comparable next DFP and {n} compared, from {c} companies, with {q} falls, {a} only-increases "
            "and {e} scale errors.",
            "The deciles and the error of the main measure are those of the US confirmation's functions, in the same "
            "draw.",
        ],
        "universo": "In alert among those compared: {v1} by v1, {v2} by v2 and {boba} by the naive rule. Without "
        "leverage, and so without a decile: {sem}.",
        "limites": "What this result does not say",
        "limites_nota": "The limits are in the card. A restatement can be the correction of an error, a change in "
        "accounting policy or a demand from the regulator or the auditor. Whoever inflated earnings and never "
        "corrected them counts as no fall. These are the same fiscal years in which v1 was measured in study 1 and in "
        "which v2 was developed: nothing here is confirmation. Brazilian non-financial listed companies; it does not "
        "automatically hold for the US.",
        "execucao": "Run",
        "execucao_nota": "Commit `{commit}`, Python `{python}`, lock `{lock}`; from {inicio} to {fim}. The inputs and "
        "their SHA-256 are in the JSON.",
    },
}


def _dr(c: Mapping[str, Any], lang: str) -> list[str]:
    return [_pp(c["dr"], lang), _intervalo(c["intervalo_95"], lang), _num(c["z"], lang, 2)]


def _contagem(x: Any, lang: str) -> str:
    return "—" if x is None else _i(x, lang)


def _formas(res: Mapping[str, Any], lang: str) -> list[str]:
    r, nomes = ROTULOS[lang], NOMES[lang]
    colunas = ("forma", "empresa_anos", "companhias", "em_alerta", "eventos", "eventos_em_alerta", "fora", "dr",
               "intervalo", "z", "estado")  # fmt: skip
    return _cabecalho([r[k] for k in colunas]) + [
        _linha([nomes[c["forma"]],
                *(_contagem(c[k], lang) for k in ("empresa_anos", "companhias", "em_alerta", "eventos",
                                                  "eventos_em_alerta", "estratos_fora")),
                *_dr(c, lang), nomes[c["estado"]]])
        for c in res["formas_da_principal"]
    ]  # fmt: skip


def _celulas(celulas: Sequence[Mapping[str, Any]], lang: str, com_leitura: bool) -> list[str]:
    r, nomes = ROTULOS[lang], NOMES[lang]
    colunas = ["regra", "desfecho", "comparacao", "em_alerta", "eventos", "eventos_em_alerta", "taxa_em_alerta",
               "taxa_fora", "dr", "intervalo", "z", *(["estado"] if com_leitura else [])]  # fmt: skip
    return _cabecalho([r[k] for k in colunas]) + [
        _linha([nomes[c["regra"]], nomes[c["desfecho"]], nomes[c["comparacao"]], _i(c["em_alerta"], lang),
                _i(c["eventos"], lang), _contagem(c["eventos_em_alerta"], lang), _pct(c["taxa_em_alerta"], lang),
                _pct(c["taxa_fora_de_alerta"], lang), *_dr(c, lang),
                *([nomes[c["estado"]]] if com_leitura else [])])
        for c in celulas
    ]  # fmt: skip


def documento(res: Mapping[str, Any], lang: str) -> str:
    r, u, x = ROTULOS[lang], res["universo"], res["execucao"]
    principal, cal = res["formas_da_principal"][0], res["calibracao_sem_efeito"]
    celulas, dif = res["medidas"]["celulas"], res["controle"]["quedas_menos_aumentos"]
    relativo, contra = res["controle"]["tamanho_relativo"], res["v1_menos_regra_boba_nas_quedas_sem_os_decis"]
    visto = cal["menor_efeito_visto_em_8_de_10"]
    g, n = u["grupos"], _i(u["empresa_anos"], lang)

    def do_v1(desfecho: str, fora_dos_decis: bool = False) -> list[Mapping[str, Any]]:
        return [c for c in celulas if c["regra"] == "v1" and c["desfecho"] == desfecho
                and not (fora_dos_decis and c["comparacao"] == "nos_decis")]  # fmt: skip

    decididas = [*do_v1("queda"), *do_v1("so_aumento")]
    visao = r["visao_nota"].format(
        n=_i(cal["replicas"], lang), i=_i(cal["reamostragens_em_cada"], lang), d=_num(cal["desvio_de_z"], lang, 3),
        p=_pct(cal["rejeicao_de_5%"]["sem_fator"], lang), menor=_num(cal["fatores"]["menor"], lang, 3),
        maior=_num(cal["fatores"]["maior"], lang, 3), eua=_num(cal["fator_dos_eua"], lang, 2),
        dr=_pp(visto["dr"], lang).lstrip("+"), razao=_num(visto["razao"], lang, 2))  # fmt: skip
    contagens = {"av": _i(u["avaliadas_pelo_v1"], lang), "fora": _i(u["sem_a_dfp_seguinte_comparavel"], lang), "n": n,
                 "c": _i(u["companhias"], lang), "q": _i(g["queda"], lang), "a": _i(g["so_aumento"], lang),
                 "e": _i(g["erro_de_escala"], lang)}  # fmt: skip
    alerta = {k: _i(v, lang) for k, v in u["em_alerta"].items()}
    linhas = [
        f"# {r['titulo']}",
        "",
        "> " + r["aviso"].format(id=res["id"], v=res["versao_da_ficha"]),
        "",
        f"## {r['resposta']}",
        "",
        LEITURAS[lang][res["leitura"]["principal"]],
        "",
        CONTROLES[lang][res["leitura"]["controle"]].format(n=_i(g["so_aumento"], lang)),
        "",
        r["numero"].format(dr=_pp(principal["dr"], lang), ic=_intervalo(principal["intervalo_95"], lang),
                           z=_num(principal["z"], lang, 2), n=n,
                           taxa=_pct(g["queda"] / u["empresa_anos"], lang)),
        "",
        f"## {r['principal']}",
        "",
        r["principal_nota"].format(r=_i(x["reamostragens"], lang), s=f"`{x['semente']}`"),
        "",
        *_formas(res, lang),
        "",
        r["fora_nota"],
        "",
        *([r["sem_a_dr"], ""] if any(c["dr"] is None for c in res["formas_da_principal"]) else []),
        f"## {r['sem_decis']}",
        "",
        r["sem_decis_nota"],
        "",
        *_celulas(do_v1("queda", fora_dos_decis=True), lang, com_leitura=True),
        "",
        f"## {r['controle']}",
        "",
        r["controle_nota"].format(q=_num(relativo["queda"], lang, 2), a=_num(relativo["so_aumento"], lang, 2),
                                  d=_num(dif["diferenca"], lang, 2), z=_num(dif["z"], lang, 2),
                                  ic=_entre(dif["intervalo_95"], lang)),
        "",
        *_celulas(do_v1("so_aumento"), lang, com_leitura=True),
        "",
        f"## {r['descricao']}",
        "",
        r["descricao_nota"].format(dr=_pp(contra["diferenca"], lang), ic=_intervalo(contra["intervalo_95"], lang)),
        "",
        *_celulas([c for c in celulas if c not in decididas], lang, com_leitura=False),
        "",
        r["mascara"],
        "",
        f"## {r['visao']}",
        "",
        visao,
        "",
        f"## {r['conferencias']}",
        "",
        *(f"- {c.format(**contagens)}" for c in r["conferencias_lista"]),
        "",
        r["universo"].format(v1=alerta["v1"], v2=alerta["v2"], boba=alerta["regra_boba"],
                             sem=_i(u["sem_alavancagem"], lang)),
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
    return "\n".join(linhas)


def _entre(x: Sequence[float] | None, lang: str) -> str:
    return "—" if x is None else f"[{_num(x[0], lang, 2)}; {_num(x[1], lang, 2)}]"


# ---- o relatório curto, escrito depois do resultado: os números saem do JSON, e cada afirmação é conferida nele ----

# A primeira execução, de 25/12/2026: a mesma conta e a mesma semente, com a máscara incompleta. Nunca foi publicada; a
# saída está no `chiocca-dados-privados`.
PRIMEIRA = {"commit": "10de549f0375c90ce08f04525afcdaae632ff8d9", "inicio": "2026-12-25T06:44:29+00:00",
            "sha256": "3d78f128ba1cf3f24aa40ccb0f9047204f83c2893eb443ef06d74c8c558bf318"}  # fmt: skip


def _celula(res: Mapping[str, Any], regra: str, desfecho: str, comparacao: str) -> Mapping[str, Any]:
    return next(c for c in res["medidas"]["celulas"]
                if (c["regra"], c["desfecho"], c["comparacao"]) == (regra, desfecho, comparacao))  # fmt: skip


def premissas_da_leitura(res: Mapping[str, Any]) -> list[str]:
    """As afirmações do relatório curto que não são só números; a lista das que não valem no resultado."""
    formas, cal = res["formas_da_principal"], res["calibracao_sem_efeito"]
    juntas, no_ano = (_celula(res, "v1", "queda", c) for c in ("todas_juntas", "no_exercicio"))
    zs = [c["z"] for c in (*formas, juntas, no_ano) if c["z"] is not None]
    todas = [_celula(res, "v1", "queda_ou_aumento", c) for c in ("nos_decis", "todas_juntas", "no_exercicio")]
    outras = [_celula(res, "v2", "queda", "nos_decis"), _celula(res, "regra_boba", "queda", "todas_juntas")]
    contra = res["v1_menos_regra_boba_nas_quedas_sem_os_decis"]["intervalo_95"]
    provas = {
        "na principal não apareceu ligação e o controle não decide": res["leitura"]
        == {"principal": "nao_ligado", "controle": "nao_decide"},
        "a leitura é a mesma em todas as formas e nas duas contas sem os decis": {
            c["estado"] for c in (*formas, juntas, no_ano)
        }
        == {"nao_ligado"},
        "uma só das quatro formas aparece mascarada": [c["dr"] is None for c in formas].count(True) == 1,
        "o maior z é o da conta sem os decis, dentro do exercício, e fica abaixo de 1,645": max(zs) == no_ano["z"]
        and no_ano["z"] < 1.645,
        "nos só aumentos não apareceu ligação": _celula(res, "v1", "so_aumento", "nos_decis")["estado"] == "nao_ligado",
        "com quedas e aumentos juntos, z passa de 1,645 nas três contas do v1": all(c["z"] > 1.645 for c in todas),
        "com o v2 e a regra boba não apareceu ligação com as quedas": all(abs(c["z"]) < 1.645 for c in outras),
        "o v1 não se separa da regra boba": contra[0] < 0 < contra[1],
        "a DR medida é menos da metade da que a conta veria em 8 de 10 vezes": 0
        < formas[0]["dr"]
        < cal["menor_efeito_visto_em_8_de_10"]["dr"] / 2,
    }
    return [k for k, vale in provas.items() if not vale]


def relatorio(res: Mapping[str, Any], lang: str) -> str:
    u, x, g = res["universo"], res["execucao"], res["universo"]["grupos"]
    formas, visto = res["formas_da_principal"], res["calibracao_sem_efeito"]["menor_efeito_visto_em_8_de_10"]
    p = formas[0]
    zs = sorted(c["z"] for c in formas if c["z"] is not None)
    v1 = {(d, c): _celula(res, "v1", d, c) for d in ("queda", "so_aumento", "queda_ou_aumento")
          for c in ("nos_decis", "todas_juntas", "no_exercicio")}  # fmt: skip
    v2, boba = _celula(res, "v2", "queda", "nos_decis"), _celula(res, "regra_boba", "queda", "todas_juntas")
    contra = res["v1_menos_regra_boba_nas_quedas_sem_os_decis"]
    controle = v1["so_aumento", "nos_decis"]
    n = {
        "id": res["id"], "v": res["versao_da_ficha"], "commit": f"`{x['commit'][:7]}`",
        "comparadas": _i(u["empresa_anos"], lang), "companhias": _i(u["companhias"], lang),
        "quedas": _i(g["queda"], lang), "aumentos": _i(g["so_aumento"], lang), "escala": _i(g["erro_de_escala"], lang),
        "em_mil": _i(round(1000 * p["taxa_em_alerta"]), lang),
        "fora_mil": _i(round(1000 * p["taxa_fora_de_alerta"]), lang),
        "dr": _pp(p["dr"], lang), "ic": _intervalo(p["intervalo_95"], lang), "z": _num(p["z"], lang, 2),
        "limite": _num(1.645, lang, 3), "z_menor": _num(zs[0], lang, 2), "z_maior": _num(zs[-1], lang, 2),
        "z_juntas": _num(v1["queda", "todas_juntas"]["z"], lang, 2),
        "z_ano": _num(v1["queda", "no_exercicio"]["z"], lang, 2),
        "dr_a": _pp(controle["dr"], lang), "z_a": _num(controle["z"], lang, 2),
        "z_qa": _num(v1["queda_ou_aumento", "nos_decis"]["z"], lang, 2),
        "z_qa_juntas": _num(v1["queda_ou_aumento", "todas_juntas"]["z"], lang, 2),
        "z_qa_ano": _num(v1["queda_ou_aumento", "no_exercicio"]["z"], lang, 2),
        "dr_v2": _pp(v2["dr"], lang), "n_v2": _i(v2["em_alerta"], lang), "dr_boba": _pp(boba["dr"], lang),
        "n_boba": _i(boba["em_alerta"], lang), "contra": _pp(contra["diferenca"], lang),
        "ic_contra": _intervalo(contra["intervalo_95"], lang), "visto": _pp(visto["dr"], lang).lstrip("+"),
        "razao": _num(visto["razao"], lang, 2), "ate": _pp(p["intervalo_95"][1], lang),
        "primeira": _data(PRIMEIRA["inicio"], lang), "commit_1": f"`{PRIMEIRA['commit'][:7]}`",
        "sha_1": f"`{PRIMEIRA['sha256']}`",
    }  # fmt: skip
    r = RELATORIO[lang]
    return "\n".join([f"# {r['titulo'].format(**n)}", "", "> " + r["aviso"].format(**n), "",
                      *("- " + x.format(**n) for x in r["pontos"]), ""])  # fmt: skip


RELATORIO: dict[str, dict[str, Any]] = {
    "pt": {
        "titulo": "Relatório curto do {id}, versão {v}",
        "aviso": "**exploratório, não registrado.** Gerado por `python -m chiocca.laboratorio.brasil.br_exp_002 "
        "--documentos` a partir do resultado ([`BR-EXP-002-v1.json`](../resultados/BR-EXP-002-v1.json); "
        "[documento](../resultados/BR-EXP-002-v1.md)), pela [ficha](../BR-EXP-002-v1.md) com o desenho aprovado por "
        "Roberto em 25/12/2026. Não muda o v1, o v2, o estudo 2, a política de sinais nem o produto. Só agregados, "
        "sem nenhuma lista de companhias. Um alerta não é acusação.",
        "pontos": [
            "**A pergunta:** dentro do mesmo exercício e do mesmo decil de alavancagem, as companhias em alerta do v1 "
            "republicam mais? O que se procura é a queda: a republicação que diminui o patrimônio ou o lucro.",
            "**Conferências antes de medir** (execução no commit {commit}): as entradas têm os SHA-256 da ficha; os "
            "alertas do v1 e do v2 em cada exercício são os registrados; a contagem é a de "
            "`docs/republicacoes_numeros.json` ({comparadas} empresa-anos de {companhias} companhias, com {quedas} "
            "quedas, {aumentos} só aumentos e {escala} erros de escala); e os decis e o erro são os das funções da "
            "confirmação dos EUA. Só depois o alerta foi cruzado com a republicação.",
            "**A resposta: não apareceu ligação.** De cada 1.000 empresa-anos em alerta, {em_mil} tiveram queda; das "
            "outras, {fora_mil}. Dentro dos decis, a diferença é de {dr}, com o intervalo de 95% de {ic} e z de {z}, "
            "contra o {limite} pedido. A diferença cabe no erro da conta.",
            "**O que o desenho não dizia não muda a leitura.** Cada escolha em aberto foi calculada de todas as "
            "formas, e nenhum número sairia se a leitura mudasse. Nas formas da medida principal, z vai de {z_menor} "
            "a {z_maior} (uma das quatro aparece sem os números, por causa da máscara, com a mesma leitura). Sem os "
            "decis, z é de {z_juntas} com tudo junto e de {z_ano} dentro de cada exercício: esta é a mais perto do "
            "limite.",
            "**O controle não decide.** Nos só aumentos, a diferença dentro dos decis é de {dr_a}, com z de {z_a}. "
            "São só {aumentos}, e a conta não diz se o alerta se liga a eles tanto quanto às quedas.",
            "**Uma pista, que não decide nada.** Com quedas e aumentos juntos, z passa de {limite}: {z_qa} dentro dos "
            "decis, {z_qa_juntas} com tudo junto e {z_qa_ano} dentro de cada exercício. A ficha escreveu antes que "
            "essa conta é só descrição, e são muitas contas, sem correção. Se for real, o alerta anda com a "
            "republicação em geral, para cima ou para baixo, e isso é diferente de resultado inflado, que é o que o "
            "Chiocca procura.",
            "**Com o v2 e com a regra boba também não apareceu ligação com as quedas.** O v2 dá {dr_v2} dentro dos "
            "decis ({n_v2} em alerta), e a regra boba, {dr_boba} sem os decis ({n_boba} em alerta). O v1 não se separa "
            "da regra boba: a diferença entre os dois é de {contra}, com o intervalo de 95% de {ic_contra}.",
            "**O que a conta conseguiria ver:** só um efeito grande. Em 8 de 10 vezes, ela veria uma diferença de "
            "{visto}, isto é, uma taxa de quedas em alerta {razao} vezes a das outras. A medida deu menos da metade "
            "disso. O intervalo vai até {ate}, e uma ligação menor pode existir e não aparecer.",
            "**Rodou duas vezes, com a mesma conta e a mesma semente.** A saída da primeira execução ({primeira}, "
            "commit {commit_1}) deixava deduzir duas contagens de 1 a 4, que a ficha manda esconder. Ela não foi "
            "publicada. Só a máscara mudou, e todos os outros números saíram iguais. A primeira saída está guardada "
            "no repositório privado (SHA-256 {sha_1}).",
            "**Leitura:** pela leitura escrita antes, o v3 precisa de outros sinais. O teste do estudo 2 segue como "
            "está registrado.",
            "**O que isto não diz:** republicar não prova irregularidade, e quem inflou o resultado e nunca corrigiu "
            "conta como sem queda. São os mesmos exercícios em que o v1 foi medido no estudo 1 e em que o v2 foi "
            "desenvolvido: não é confirmação. Nada disto vale automaticamente para os EUA.",
            '**Desvio do item 6c, aceito por Roberto em 25/12/2026.** O pedido dizia: "Se faltar no desenho uma '
            'escolha que possa mudar o resultado, não rode: relate a escolha que falta." Faltavam quatro, e a ficha '
            "rodou com todas as formas calculadas. Roberto aceitou que ela tenha rodado com quatro escolhas em aberto, "
            "porque a leitura foi a mesma em todas. Da próxima vez, o agente para. A frase que vale para este "
            'resultado é "não apareceu ligação"; a ficha, aprovada antes de rodar, ficou com as palavras dela.',
        ],
    },
    "en": {
        "titulo": "Short report of {id}, version {v}",
        "aviso": "**exploratory, not registered.** Generated by `python -m chiocca.laboratorio.brasil.br_exp_002 "
        "--documentos` from the result "
        "([`BR-EXP-002-v1.json`](../../../../laboratorio/brasil/resultados/BR-EXP-002-v1.json); "
        "[document](../results/BR-EXP-002-v1.md)), under the [card](../BR-EXP-002-v1.md) with the design approved by "
        "Roberto on 2026-12-25. It does not change v1, v2, study 2, the signal policy or the product. Only "
        "aggregates, with no list of companies. An alert is not an accusation.",
        "pontos": [
            "**The question:** within the same fiscal year and the same leverage decile, do the companies in v1 alert "
            "restate more? What is sought is the fall: the restatement that reduces equity or net income.",
            "**Checks before measuring** (run at commit {commit}): the inputs have the card's SHA-256; the alerts of "
            "v1 and v2 in each fiscal year are the registered ones; the count is that of "
            "`docs/republicacoes_numeros.json` ({comparadas} company-years of {companhias} companies, with {quedas} "
            "falls, {aumentos} only-increases and {escala} scale errors); and the deciles and the error are those of "
            "the US confirmation's functions. Only then was the alert crossed with the restatement.",
            "**The answer: no link appeared.** Of every 1,000 company-years in alert, {em_mil} had a fall; of the "
            "others, {fora_mil}. Within the deciles, the difference is {dr}, with a 95% interval of {ic} and z of {z}, "
            "against the {limite} required. The difference fits within the calculation's error.",
            "**What the design did not say does not change the reading.** Each open choice was calculated in every "
            "way, and no number would come out if the reading changed. In the ways of the main measure, z goes from "
            "{z_menor} to {z_maior} (one of the four appears without its numbers, because of the mask, with the same "
            "reading). Without the deciles, z is {z_juntas} with everything together and {z_ano} within each fiscal "
            "year: this is the closest to the limit.",
            "**The control does not decide.** On the only-increases, the difference within the deciles is {dr_a}, "
            "with z of {z_a}. There are only {aumentos}, and the calculation does not say whether the alert is linked "
            "to them as much as to the falls.",
            "**A clue, which decides nothing.** With falls and increases together, z passes {limite}: {z_qa} within "
            "the deciles, {z_qa_juntas} with everything together and {z_qa_ano} within each fiscal year. The card "
            "wrote beforehand that this calculation is only description, and there are many calculations, without "
            "correction. If it is real, the alert goes with restatement in general, up or down, and that is different "
            "from inflated earnings, which is what Chiocca looks for.",
            "**With v2 and with the naive rule, no link with the falls appeared either.** v2 gives {dr_v2} within the "
            "deciles ({n_v2} in alert), and the naive rule, {dr_boba} without the deciles ({n_boba} in alert). v1 does "
            "not separate from the naive rule: the difference between the two is {contra}, with a 95% interval of "
            "{ic_contra}.",
            "**What the calculation could see:** only a large effect. In 8 out of 10 times, it would see a difference "
            "of {visto}, that is, a rate of falls in alert {razao} times that of the others. The measure gave less "
            "than half of that. The interval goes up to {ate}, and a smaller link may exist and not show.",
            "**It ran twice, with the same calculation and the same seed.** The output of the first run ({primeira}, "
            "commit {commit_1}) let one deduce two counts of 1 to 4, which the card says must stay hidden. It was not "
            "published. Only the mask changed, and all the other numbers came out equal. The first output is kept in "
            "the private repository (SHA-256 {sha_1}).",
            "**Reading:** by the reading written beforehand, v3 needs other signals. The study 2 test goes on as "
            "registered.",
            "**What this does not say:** a restatement does not prove an irregularity, and whoever inflated earnings "
            "and never corrected them counts as no fall. These are the same fiscal years in which v1 was measured in "
            "study 1 and in which v2 was developed: it is not confirmation. None of this automatically holds for the "
            "US.",
            '**Deviation from item 6c, accepted by Roberto on 2026-12-25.** The request said: "If the design lacks a '
            'choice that could change the result, do not run: report the choice that is missing." Four were missing, '
            "and the card ran with every way calculated. Roberto accepted that it ran with four open choices, because "
            "the reading was the same in all of them. Next time, the agent stops. The sentence that holds for this "
            'result is "no link appeared"; the card, approved before running, kept its own words.',
        ],
    },
}
