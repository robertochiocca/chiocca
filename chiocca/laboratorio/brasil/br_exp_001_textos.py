"""Os textos do documento gerado do BR-EXP-001 (PT e EN) e, depois do resultado, o do relatório curto."""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from typing import Any

MECANICAS = ("despesa", "receita", "margem")
TAMANHOS = (0.01, 0.02, 0.05, 0.10)
SINAIS = ("v1", "mscore", "dpo", "juro")
DO_LIVRO = (0.01, 0.02, 0.05)  # os tamanhos comparados com a frase do livro (ficha, decisão 10)
MENOS_DE_5 = "menos de 5"
FRASE_DO_LIVRO = '"power is generally well under 50% for earnings management less than 10% of assets"'

NOMES: dict[str, dict[str, str]] = {
    "pt": {
        "despesa": "despesa pelo passivo circulante",
        "receita": "receita pelos recebíveis",
        "margem": "margem",
        "v1": "v1 (alerta)",
        "mscore": "M-score (parte do v1)",
        "dpo": "salto do DPO (parte do v1)",
        "juro": "juro implícito (parte do v1)",
        "sensivel": "sensível",
        "sem_diferenca_distinguivel": "sem diferença distinguível",
        "na_direcao_contraria": "na direção contrária",
        "ativo_anterior_ausente_ou_nao_positivo": "ativo total em t−1 ausente ou não positivo",
        "passivo_circulante_ausente": "passivo circulante ausente",
        "passivo_fora_de_fornecedores_e_emprestimos_abaixo_de_10": "passivo circulante fora de fornecedores e "
        "empréstimos abaixo de 10% do ativo em t−1",
        "receita_ausente": "receita ausente",
        "recebiveis_ausentes": "contas a receber ausentes",
        "custo_ausente_ou_zero": "custo das vendas ausente ou zero",
        "fornecedores_ausentes": "fornecedores ausentes",
        "proporcao_de_fornecedores_fora_de_0_a_1": "proporção de fornecedores fora de 0 a 1",
        "sem_margem_mediana": "menos de 3 outros exercícios com a margem",
        "margem_mediana_nao_positiva": "margem mediana não positiva",
        "margem_mediana_de_1_ou_mais": "margem mediana de 1 ou mais",
        "saldo_reduzido_ficaria_negativo": "saldo reduzido ficaria negativo",
        "abaixo": "intervalo abaixo de 50%",
        "inclui": "intervalo inclui 50%",
        "acima": "intervalo acima de 50%",
    },
    "en": {
        "despesa": "expense through current liabilities",
        "receita": "revenue through receivables",
        "margem": "margin",
        "v1": "v1 (alert)",
        "mscore": "M-score (part of v1)",
        "dpo": "DPO jump (part of v1)",
        "juro": "implied interest rate (part of v1)",
        "sensivel": "sensitive",
        "sem_diferenca_distinguivel": "no distinguishable difference",
        "na_direcao_contraria": "in the opposite direction",
        "ativo_anterior_ausente_ou_nao_positivo": "total assets at t−1 missing or not positive",
        "passivo_circulante_ausente": "current liabilities missing",
        "passivo_fora_de_fornecedores_e_emprestimos_abaixo_de_10": "current liabilities outside payables and "
        "borrowings below 10% of assets at t−1",
        "receita_ausente": "revenue missing",
        "recebiveis_ausentes": "receivables missing",
        "custo_ausente_ou_zero": "cost of sales missing or zero",
        "fornecedores_ausentes": "payables missing",
        "proporcao_de_fornecedores_fora_de_0_a_1": "payables ratio outside 0 to 1",
        "sem_margem_mediana": "fewer than 3 other fiscal years with the margin",
        "margem_mediana_nao_positiva": "median margin not positive",
        "margem_mediana_de_1_ou_mais": "median margin of 1 or more",
        "saldo_reduzido_ficaria_negativo": "reduced balance would become negative",
        "abaixo": "interval below 50%",
        "inclui": "interval includes 50%",
        "acima": "interval above 50%",
    },
}

ROTULOS: dict[str, dict[str, Any]] = {
    "pt": {
        "titulo": "Resultado do BR-EXP-001: a injeção sintética de manipulação conhecida no Brasil",
        "aviso": "**Exploratório, não registrado.** Gerado de `docs/laboratorio/brasil/resultados/{id}-v{v}.json` "
        "([ficha {id}, versão {v}](../{id}-v{v}.md), aprovada por Roberto em 14/12/2026 com dois ajustes). Mede "
        "sensibilidade, não eficácia: a mecânica é escolhida por nós, e o resultado diz quanto o alerta do v1 e cada "
        "parte dele respondem a esta manipulação, não quanto eles encontram manipulação de verdade. Não usa o desfecho "
        "nem o gabarito; exercícios de 2010 a 2023, pela reserva do Brasil, com o lacre do produto (versões entregues "
        "até 31/12/2024). Não muda o estudo 1, o estudo 2, a política de sinais nem o produto. Um alerta não é "
        "acusação.",
        "universo": "Universo: {e} empresa-anos não financeiras de {c} companhias, as avaliadas pelo v1; {a} delas em "
        "alerta antes da injeção ({t}).",
        "conferencias": "Conferências antes de medir",
        "conferencias_lista": [
            "Os SHA-256 dos arquivos que a montagem da base lê (a DFP e o FCA de 2010 a 2023 e o cadastro) e o da "
            "série do CDI batem com os da ficha, com as cinco entradas trocadas pela emenda de 15/12/2026 (as cópias "
            "de 23/11/2026 da DFP e do FCA de 2022 e de 2023 e do cadastro).",
            "A execução limpa, pelas funções congeladas (`sinais_amostra.sinais_nao_financeira` e "
            "`sinais_amostra.alertas`) sobre a base lida pela reserva do Brasil, reproduz o resultado registrado do "
            "estudo 1 em cada exercício (as não financeiras, as avaliadas e as em alerta; "
            "`docs/resultados_numeros.json`, taxa.nf): {av} avaliadas e {al} em alerta de 2010 a 2023.",
            "Pelas emendas de 15/12/2026, a execução limpa é igual ao resultado do estudo 1 regerado pela "
            "conferência de reprodução (`resultados/sinais_empresa_ano.csv`, com o SHA-256 da emenda 2), empresa-ano "
            "por empresa-ano, nas {ea} empresa-anos não financeiras: cada sinal e componente e cada alerta.",
            "Os sinais refeitos por este experimento, sobre as leituras sem injeção, e os alertas pelos limites limpos "
            "são exatamente os da execução limpa.",
            "A injeção de 0% reproduz exatamente cada sinal e cada alerta: {despesa} empresa-anos na despesa, "
            "{receita} na receita e {margem} na margem.",
        ],
        "controles": "Os controles negativos exatos: em cada tamanho, nenhum valor muda e nenhum alerta muda (na "
        "margem, pela emenda de 15/12/2026, uma variação do salto do DPO abaixo de `1e-9` dia vale como o valor "
        "limpo, também no alerta e nas medidas); o maior desvio absoluto, antes da emenda, ao lado.",
        "mecanica": "Mecânica",
        "valor": "Valor",
        "sinal": "Sinal",
        "tamanho": "Tamanho",
        "empresa_anos": "Empresa-anos",
        "companhias": "Companhias",
        "valores_que_mudam": "Valores que mudam",
        "alertas_que_mudam": "Alertas que mudam",
        "desvio": "Maior desvio absoluto",
        "elegibilidade": "Quem recebe cada injeção",
        "elegibilidade_nota": "A elegibilidade é julgada no maior tamanho (10%), então as mesmas empresa-anos "
        "recebem os quatro tamanhos. Os motivos são contados na ordem da ficha (o primeiro que falta).",
        "elegiveis": "Elegíveis",
        "motivo": "Não elegíveis, por motivo",
        "principais": "As medidas principais",
        "principais_nota": "Em cada mecânica, tamanho e sinal: a taxa de alerta antes e depois da injeção nas mesmas "
        "empresa-anos, a diferença (depois − antes) com o intervalo de 95% (diferença ± 1,96 × erro do bootstrap por "
        "companhia, 10.000 reamostragens, semente 20261214) e a largura dele, e a leitura escrita antes, na ficha. Ao "
        "lado, sem leitura própria (ajuste 1 da aprovação), a fração das que não estavam em alerta antes e entram, com "
        "o intervalo de 95% pelas mesmas reamostragens, e a fração das que estavam e saem.",
        "antes": "Antes",
        "depois": "Depois",
        "diferenca": "Diferença",
        "intervalo": "Intervalo de 95%",
        "largura": "Largura",
        "leitura": "Leitura",
        "entram": "Entram",
        "intervalo_entram": "Intervalo de 95% de entram",
        "saem": "Saem",
        "livro": "A frase do livro, só como descrição",
        "livro_nota": "A frase do livro (seção 16.3 de Gow e Ding, 2024, no texto da figura 16.1: {frase}) comparada, "
        "como pede a ficha, com a fração das empresa-anos do v1 que não estavam em alerta antes e entram, em 1%, 2% e "
        "5%, com o intervalo dela; não com a taxa depois, porque quase metade já estava em alerta antes. É descrição: "
        "não muda a leitura da diferença.",
        "comparacao": "Comparação com 50%",
        "recorte": "A margem no recorte G ≤ receita em t (recorte)",
        "recorte_nota": "Ao lado da medida principal da margem, sem teto para G, as mesmas medidas nas elegíveis da "
        "margem com a receita fictícia G no máximo igual à receita entregue em t, julgado em cada tamanho. É um "
        "recorte: não substitui a medida principal.",
        "recorte_contagem": "Quantas elegíveis da margem ficam no recorte, por exercício (no recorte / elegíveis):",
        "exercicio": "Exercício",
        "intersecao": "As três mecânicas nas mesmas empresa-anos (interseção)",
        "intersecao_nota": "As elegíveis das três mecânicas: {e} empresa-anos de {c} companhias. Para cada sinal e "
        "tamanho, só as medidas nas três; a diferença (depois − antes) e o intervalo de 95% de cada mecânica.",
        "por_exercicio": "A diferença do v1 por exercício",
        "por_exercicio_nota": "Só descrição: a menor e a maior diferença do alerta do v1 entre os exercícios, em cada "
        "mecânica e tamanho (exercícios com pelo menos 5 companhias).",
        "menor": "Menor",
        "maior": "Maior",
        "fora": "Fora da medida",
        "fora_nota": "Para cada sinal, as elegíveis sem o sinal antes da injeção e as que saem da medida porque o "
        "sinal (ou, no v1, uma das três partes) muda de calculável para não calculável, ou o contrário, depois.",
        "nao_calculavel_antes": "Sem o sinal antes",
        "saem_depois": "Saem depois ({t})",
        "mudanca": "O tamanho da mudança",
        "mudanca_nota": "A variação (depois − antes) do M-score e de cada um dos oito componentes, nas empresa-anos "
        "com o valor antes e depois: a mediana e os percentis 10 e 90.",
        "mediana": "Mediana",
        "g": "O tamanho de G e a proporção de fornecedores, na margem",
        "g_nota": "A receita fictícia G = X ÷ m em relação ao ativo total em t−1 e à receita entregue em t (a mediana "
        "e os percentis 90 e 99), nas elegíveis da margem.",
        "g_ativo": "G ÷ ativo em t−1",
        "g_receita": "G ÷ receita em t",
        "p_nota": "A proporção de fornecedores p = fornecedores ÷ |custo das vendas| em t, nas elegíveis da margem:",
        "limites": "O que este resultado não pode dizer está na ficha (seção dos limites): sensibilidade, não "
        "eficácia; só accruals, com o caixa intocado; números limpos que são os entregues; uma de cada vez, com os "
        "limites fixos; sem imposto e só em t; as linhas são escolhas nossas; os controles negativos não dizem que o "
        "salto do DPO e o juro não responderiam a outras manipulações; muitas medidas, sem correção para comparações "
        "múltiplas. Companhias abertas brasileiras não financeiras de 2010 a 2023. Um alerta não é acusação.",
        "execucao": "Execução",
        "execucao_nota": "Commit `{commit}`, Python `{python}`, lock `{lock}`; de {inicio} a {fim}. As entradas e os "
        "SHA-256 estão no JSON.",
    },
    "en": {
        "titulo": "Result of BR-EXP-001: synthetic injection of known manipulation in Brazil",
        "aviso": "**Exploratory, not registered.** Generated from `docs/laboratorio/brasil/resultados/{id}-v{v}.json` "
        "([card {id}, version {v}](../{id}-v{v}.md), approved by Roberto on 2026-12-14 with two adjustments). It "
        "measures sensitivity, not effectiveness: we chose the mechanics, and the result says how much the v1 alert "
        "and each of its parts respond to this manipulation, not how much real manipulation they find. It does not "
        "use the outcome or the answer key; fiscal years 2010 to 2023, through the Brazil reserve, with the product "
        "seal (versions delivered by 2024-12-31). It does not change study 1, study 2, the signal policy or the "
        "product. An alert is not an accusation.",
        "universo": "Universe: {e} non-financial company-years of {c} companies, the ones evaluated by v1; {a} of them "
        "in alert before the injection ({t}).",
        "conferencias": "Checks before measuring",
        "conferencias_lista": [
            "The SHA-256 of the files the base build reads (the DFP and the FCA from 2010 to 2023 and the company "
            "register) and that of the CDI series match the card, with the five inputs replaced by the amendment of "
            "2026-12-15 (the 2026-11-23 copies of the 2022 and 2023 DFP and FCA and of the register).",
            "The clean run, through the frozen functions (`sinais_amostra.sinais_nao_financeira` and "
            "`sinais_amostra.alertas`) on the base read through the Brazil reserve, reproduces the registered result "
            "of study 1 in each fiscal year (the non-financial companies, the evaluated ones and the ones in alert; "
            "`docs/resultados_numeros.json`, taxa.nf): {av} evaluated and {al} in alert from 2010 to 2023.",
            "By the amendments of 2026-12-15, the clean run equals the study 1 result regenerated by the "
            "reproduction check (`resultados/sinais_empresa_ano.csv`, with the SHA-256 of amendment 2), company-year "
            "by company-year, in the {ea} non-financial company-years: each signal and component and each alert.",
            "The signals recomputed by this experiment, on the readings without injection, and the alerts by the clean "
            "thresholds are exactly those of the clean run.",
            "The 0% injection reproduces every signal and every alert exactly: {despesa} company-years in the "
            "expense, {receita} in the revenue and {margem} in the margin.",
        ],
        "controles": "The exact negative controls: at each size, no value changes and no alert changes (in the "
        "margin, by the amendment of 2026-12-15, a change in the DPO jump below `1e-9` day counts as the clean value, "
        "also in the alert and in the measures); the largest absolute deviation, before the amendment, beside it.",
        "mecanica": "Mechanics",
        "valor": "Value",
        "sinal": "Signal",
        "tamanho": "Size",
        "empresa_anos": "Company-years",
        "companhias": "Companies",
        "valores_que_mudam": "Values that change",
        "alertas_que_mudam": "Alerts that change",
        "desvio": "Largest absolute deviation",
        "elegibilidade": "Who receives each injection",
        "elegibilidade_nota": "Eligibility is judged at the largest size (10%), so the same company-years receive "
        "the four sizes. Reasons are counted in the card's order (the first one missing).",
        "elegiveis": "Eligible",
        "motivo": "Not eligible, by reason",
        "principais": "The main measures",
        "principais_nota": "For each mechanics, size and signal: the alert rate before and after the injection in the "
        "same company-years, the difference (after − before) with the 95% interval (difference ± 1.96 × error of the "
        "company bootstrap, 10,000 resamples, seed 20261214) and its width, and the reading written in advance, in "
        "the card. Beside it, with no reading of its own (adjustment 1 of the approval), the share of those not in "
        "alert before that enter, with the 95% interval from the same resamples, and the share of those in alert "
        "that leave.",
        "antes": "Before",
        "depois": "After",
        "diferenca": "Difference",
        "intervalo": "95% interval",
        "largura": "Width",
        "leitura": "Reading",
        "entram": "Enter",
        "intervalo_entram": "95% interval of enter",
        "saem": "Leave",
        "livro": "The book's sentence, as description only",
        "livro_nota": "The book's sentence (section 16.3 of Gow and Ding, 2024, in the text of figure 16.1: {frase}) "
        "compared, as the card asks, with the share of v1 company-years not in alert before that enter, at 1%, 2% and "
        "5%, with its interval; not with the rate after, because almost half were already in alert before. It is "
        "description: it does not change the reading of the difference.",
        "comparacao": "Comparison with 50%",
        "recorte": "The margin in the subset G ≤ revenue at t (subset)",
        "recorte_nota": "Beside the main margin measure, with no cap on G, the same measures in the margin-eligible "
        "company-years whose fictitious revenue G is at most the revenue delivered at t, judged at each size. It is a "
        "subset: it does not replace the main measure.",
        "recorte_contagem": "How many margin-eligible company-years fall in the subset, by fiscal year (in the subset "
        "/ eligible):",
        "exercicio": "Fiscal year",
        "intersecao": "The three mechanics in the same company-years (intersection)",
        "intersecao_nota": "The company-years eligible for all three mechanics: {e} company-years of {c} companies. "
        "For each signal and size, only those measured in all three; the difference (after − before) and the 95% "
        "interval of each mechanics.",
        "por_exercicio": "The v1 difference by fiscal year",
        "por_exercicio_nota": "Description only: the smallest and the largest difference in the v1 alert across fiscal "
        "years, for each mechanics and size (fiscal years with at least 5 companies).",
        "menor": "Smallest",
        "maior": "Largest",
        "fora": "Outside the measure",
        "fora_nota": "For each signal, the eligible company-years without the signal before the injection and those "
        "that leave the measure because the signal (or, in v1, one of its three parts) goes from computable to not "
        "computable, or the reverse, afterwards.",
        "nao_calculavel_antes": "Without the signal before",
        "saem_depois": "Leave after ({t})",
        "mudanca": "The size of the change",
        "mudanca_nota": "The change (after − before) in the M-score and in each of its eight components, in the "
        "company-years with the value before and after: the median and the 10th and 90th percentiles.",
        "mediana": "Median",
        "g": "The size of G and the payables ratio, in the margin",
        "g_nota": "The fictitious revenue G = X ÷ m relative to total assets at t−1 and to the revenue delivered at t "
        "(the median and the 90th and 99th percentiles), in the margin-eligible company-years.",
        "g_ativo": "G ÷ assets at t−1",
        "g_receita": "G ÷ revenue at t",
        "p_nota": "The payables ratio p = payables ÷ |cost of sales| at t, in the margin-eligible company-years:",
        "limites": "What this result cannot say is in the card (the limits section): sensitivity, not effectiveness; "
        "accruals only, with cash untouched; clean numbers that are the delivered ones; one at a time, with fixed "
        "thresholds; no tax and only at t; the lines are our choices; the negative controls do not say that the DPO "
        "jump and the implied interest rate would not respond to other manipulations; many measures, with no "
        "correction for multiple comparisons. Brazilian non-financial listed companies from 2010 to 2023. An alert is "
        "not an accusation.",
        "execucao": "Run",
        "execucao_nota": "Commit `{commit}`, Python `{python}`, lock `{lock}`; from {inicio} to {fim}. The inputs and "
        "their SHA-256 are in the JSON.",
    },
}

NOMES_DOS_VALORES = {"mscore": "M-score", "DSRI": "DSRI", "GMI": "GMI", "AQI": "AQI", "SGI": "SGI", "DEPI": "DEPI",
                     "SGAI": "SGAI", "TATA": "TATA", "LVGI": "LVGI", "dpo": "DPO", "juro": "juro"}  # fmt: skip


def _i(x: Any, lang: str) -> str:
    """Um inteiro com o separador de milhar da língua; de 1 a 4, a contagem mascarada."""
    if x == MENOS_DE_5:
        return "menos de 5" if lang == "pt" else "fewer than 5"
    return f"{int(x):,}".replace(",", "." if lang == "pt" else ",")


def _num(x: float | None, lang: str, casas: int = 4) -> str:
    if x is None or math.isnan(x):
        return "—"
    s = f"{x:.{casas}f}"
    return s.replace(".", ",") if lang == "pt" else s


def _pct(x: float | None, lang: str) -> str:
    if x is None or math.isnan(x):
        return "—"
    s = f"{100 * x:.2f}%"
    return s.replace(".", ",") if lang == "pt" else s


def _pp(x: float | None, lang: str) -> str:
    """Uma diferença de taxas em pontos percentuais, com duas casas."""
    if x is None or math.isnan(x):
        return "—"
    s = f"{100 * x:+.2f}"
    return s.replace(".", ",") + " p.p." if lang == "pt" else s + " pp"


def _intervalo(x: Sequence[float] | None, lang: str, pct: bool = False) -> str:
    if x is None:
        return "—"
    f = _pct if pct else _pp
    return f"[{f(x[0], lang)}; {f(x[1], lang)}]"


def _t(p: float) -> str:
    return f"{100 * p:.0f}%"


def _data(iso: str, lang: str) -> str:
    """A data e a hora (UTC) da execução, no formato da língua."""
    dia, hora = iso[:10], iso[11:16]
    return (f"{dia[8:10]}/{dia[5:7]}/{dia[:4]}" if lang == "pt" else dia) + f" {hora} UTC"


def _linha(celulas: Sequence[Any]) -> str:
    return "| " + " | ".join(str(c) for c in celulas) + " |"


def _cabecalho(nomes: Sequence[str]) -> list[str]:
    return [_linha(nomes), _linha(["---"] * len(nomes))]


def _medidas(celulas: Sequence[Mapping[str, Any]], mecanica: str, lang: str) -> list[str]:
    r, nomes = ROTULOS[lang], NOMES[lang]
    colunas = ("sinal", "tamanho", "empresa_anos", "companhias", "antes", "depois", "diferenca", "intervalo",
               "largura", "leitura", "entram", "intervalo_entram", "saem")  # fmt: skip
    out = _cabecalho([r[k] for k in colunas])
    por = {(c["sinal"], c["tamanho"]): c for c in celulas if c["mecanica"] == mecanica}
    for k in SINAIS:
        for p in TAMANHOS:
            if (c := por.get((k, p))) is None:
                continue
            out.append(_linha([nomes[k], _t(p), _i(c["empresa_anos"], lang), _i(c["companhias"], lang),
                               _pct(c["taxa_antes"], lang), _pct(c["taxa_depois"], lang), _pp(c["diferenca"], lang),
                               _intervalo(c["intervalo_95"], lang), _pp(c["largura_do_intervalo"], lang).lstrip("+"),
                               nomes[c["leitura"]], _pct(c["entram"], lang),
                               _intervalo(c["intervalo_95_de_entram"], lang, pct=True),
                               _pct(c["saem"], lang)]))  # fmt: skip
    return out


def comparacao_com_50(intervalo: Sequence[float] | None) -> str | None:
    """A posição do intervalo da fração das que entram em relação a 50% (só descrição)."""
    if intervalo is None:
        return None
    if intervalo[1] < 0.5:
        return "abaixo"
    return "acima" if intervalo[0] > 0.5 else "inclui"


def _diferenca(c: Mapping[str, Any] | None, lang: str) -> str:
    return "—" if c is None else f"{_pp(c['diferenca'], lang)} {_intervalo(c['intervalo_95'], lang)}"


def documento(res: Mapping[str, Any], lang: str) -> str:
    r, nomes = ROTULOS[lang], NOMES[lang]
    u, conf = res["universo"], res["conferencias"]
    limpa = conf["execucao_limpa_contra_o_estudo_1"]
    universo = r["universo"].format(e=_i(u["empresa_anos"], lang), c=_i(u["companhias"], lang),
                                    a=_i(u["em_alerta_pelo_v1"], lang),
                                    t=_pct(u["taxa_de_alerta_do_v1"], lang))  # fmt: skip
    linhas = [
        f"# {r['titulo']}",
        "",
        "> " + r["aviso"].format(id=res["id"], v=res["versao_da_ficha"]),
        "",
        universo,
        "",
        f"## {r['conferencias']}",
        "",
    ]
    valores = {k: _i(v, lang) for k, v in conf["injecao_de_zero"].items()}
    valores |= {"av": _i(limpa["avaliadas"], lang), "al": _i(limpa["em_alerta"], lang)}
    valores |= {"ea": _i(conf["execucao_limpa_empresa_a_empresa"]["empresa_anos"], lang)}
    linhas += [f"- {x.format(**valores)}" for x in r["conferencias_lista"]]
    linhas += ["", r["controles"], ""]
    linhas += _cabecalho([r[k] for k in ("mecanica", "valor", "tamanho", "empresa_anos", "valores_que_mudam",
                                         "alertas_que_mudam", "desvio")])  # fmt: skip
    for c in conf["controles_negativos"]:
        mudam = "—" if c["alertas_que_mudam"] is None else _i(c["alertas_que_mudam"], lang)
        linhas.append(_linha([nomes[c["mecanica"]], NOMES_DOS_VALORES[c["valor"]], _t(c["tamanho"]),
                              _i(c["empresa_anos"], lang), _i(c["valores_que_mudam"], lang), mudam,
                              f"`{c['maior_desvio_absoluto']:.1e}`"]))  # fmt: skip
    linhas += ["", f"## {r['elegibilidade']}", "", r["elegibilidade_nota"], ""]
    linhas += _cabecalho([r["mecanica"], r["elegiveis"], r["companhias"], r["motivo"]])
    for mec in MECANICAS:
        el = res["elegibilidade"][mec]
        motivos = "; ".join(f"{nomes[m]}: {_i(n, lang)}" for m, n in el["nao_elegiveis"].items())
        linhas.append(_linha([nomes[mec], _i(el["empresa_anos"], lang), _i(el["companhias"], lang), motivos]))
    linhas += ["", f"## {r['principais']}", "", r["principais_nota"]]
    for mec in MECANICAS:
        linhas += ["", f"### {nomes[mec][0].upper()}{nomes[mec][1:]}", ""]
        linhas += _medidas(res["medidas"]["celulas"], mec, lang)
    linhas += ["", f"## {r['livro']}", "", r["livro_nota"].format(frase=FRASE_DO_LIVRO), ""]
    linhas += _cabecalho([r["mecanica"], r["tamanho"], r["entram"], r["intervalo_entram"], r["comparacao"]])
    por = {(c["mecanica"], c["sinal"], c["tamanho"]): c for c in res["medidas"]["celulas"]}
    for mec in MECANICAS:
        for p in DO_LIVRO:
            if (c := por.get((mec, "v1", p))) is None:
                continue
            comp = comparacao_com_50(c["intervalo_95_de_entram"])
            linhas.append(_linha([nomes[mec], _t(p), _pct(c["entram"], lang),
                                  _intervalo(c["intervalo_95_de_entram"], lang, pct=True),
                                  "—" if comp is None else nomes[comp]]))  # fmt: skip
    rec = res["recorte_da_margem"]
    linhas += ["", f"## {r['recorte']}", "", r["recorte_nota"], ""]
    linhas += _medidas(rec["medidas"]["celulas"], "margem", lang)
    linhas += ["", r["recorte_contagem"], ""]
    linhas += _cabecalho([r["exercicio"], *(_t(p) for p in TAMANHOS)])
    cont = {(c["exercicio"], c["tamanho"]): c for c in rec["contagem"]["celulas"]}
    for a in sorted({c["exercicio"] for c in rec["contagem"]["celulas"]}):
        linhas.append(_linha([a, *(f"{_i(c['no_recorte'], lang)} / {_i(c['elegiveis'], lang)}"
                                   if (c := cont.get((a, p))) else "—" for p in TAMANHOS)]))  # fmt: skip
    inter = res["intersecao"]
    linhas += ["", f"## {r['intersecao']}", "",
               r["intersecao_nota"].format(e=_i(inter["empresa_anos"], lang), c=_i(inter["companhias"], lang)),
               ""]  # fmt: skip
    linhas += _cabecalho([r["sinal"], r["tamanho"], *(nomes[m] for m in MECANICAS)])
    por_i = {(c["mecanica"], c["sinal"], c["tamanho"]): c for c in inter["medidas"]["celulas"]}
    for k in SINAIS:
        for p in TAMANHOS:
            cel = [por_i.get((m, k, p)) for m in MECANICAS]
            if any(cel):
                linhas.append(_linha([nomes[k], _t(p), *(_diferenca(c, lang) for c in cel)]))
    linhas += ["", f"## {r['por_exercicio']}", "", r["por_exercicio_nota"], ""]
    linhas += _cabecalho([r["mecanica"], r["tamanho"], r["menor"], r["maior"]])
    ext = res["v1_por_exercicio"]["extremos"]
    for mec in MECANICAS:
        for p in TAMANHOS:
            if (x := ext.get(f"{mec}_{p:.2f}")) is None:
                continue
            menor, maior = x["menor"], x["maior"]
            linhas.append(_linha([nomes[mec], _t(p), f"{_pp(menor['diferenca'], lang)} ({menor['exercicio']})",
                                  f"{_pp(maior['diferenca'], lang)} ({maior['exercicio']})"]))  # fmt: skip
    linhas += ["", f"## {r['fora']}", "", r["fora_nota"], ""]
    linhas += _cabecalho([r["mecanica"], r["sinal"], r["nao_calculavel_antes"],
                          *(r["saem_depois"].format(t=_t(p)) for p in TAMANHOS)])  # fmt: skip
    for mec in MECANICAS:
        for k in SINAIS:
            f = res["fora_da_medida"][mec][k]
            linhas.append(_linha([nomes[mec], nomes[k], _i(f["nao_calculavel_antes"], lang),
                                  *(_i(f["saem_depois"][f"{p:.2f}"], lang) for p in TAMANHOS)]))  # fmt: skip
    linhas += ["", f"## {r['mudanca']}", "", r["mudanca_nota"], ""]
    linhas += _cabecalho([r["mecanica"], r["tamanho"], r["valor"], r["empresa_anos"], r["mediana"], "P10", "P90"])
    for c in res["tamanho_da_mudanca"]["celulas"]:
        linhas.append(_linha([nomes[c["mecanica"]], _t(c["tamanho"]), NOMES_DOS_VALORES[c["valor"]],
                              _i(c["empresa_anos"], lang),
                              *(_num(c[q], lang) for q in ("mediana", "p10", "p90"))]))  # fmt: skip
    linhas += ["", f"## {r['g']}", "", r["g_nota"], ""]
    linhas += _cabecalho([r["tamanho"], r["empresa_anos"], *(f"{r[g]}: {q}" for g in ("g_ativo", "g_receita")
                                                             for q in (r["mediana"], "P90", "P99"))])  # fmt: skip
    for c in res["tamanho_de_g"]["celulas"]:
        linhas.append(_linha([_t(c["tamanho"]), _i(c["empresa_anos"], lang),
                              *(_num(c[f"{g}_{q}"], lang, 2) for g in ("g_sobre_ativo", "g_sobre_receita")
                                for q in ("mediana", "p90", "p99"))]))  # fmt: skip
    linhas += ["", r["p_nota"], ""]
    linhas += _cabecalho([r["empresa_anos"], r["companhias"], r["mediana"], "P10", "P90"])
    for c in res["proporcao_de_fornecedores"]["celulas"]:
        linhas.append(_linha([_i(c["empresa_anos"], lang), _i(c["companhias"], lang),
                              *(_num(c[q], lang) for q in ("mediana", "p10", "p90"))]))  # fmt: skip
    ex = res["execucao"]
    linhas += ["", f"## {r['execucao']}", "",
               r["execucao_nota"].format(commit=ex["commit"], python=ex["python"], lock=ex["lock_sha256"],
                                         inicio=_data(ex["inicio"], lang), fim=_data(ex["fim"], lang)),
               "", r["limites"], ""]  # fmt: skip
    return "\n".join(linhas)


# ---- o relatório curto, escrito depois do resultado ----

TEXTO_DO_RELATORIO: dict[str, str] = {}


def premissas_da_leitura(res: Mapping[str, Any]) -> list[str]:
    """As afirmações do relatório curto que não são só números, conferidas no resultado; vazio enquanto ele não existe
    não vale: sem o texto, nada é gerado."""
    return [] if TEXTO_DO_RELATORIO else ["o relatório curto ainda não foi escrito"]


def relatorio(res: Mapping[str, Any], lang: str) -> str:
    return TEXTO_DO_RELATORIO[lang]
