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

# O que a emenda 3 disse antes de rodar: 69 das 4.326 elegíveis da margem da segunda execução com m de 1 ou mais
# (o diagnóstico de 15/12/2026 contou as com m > 1; o relatório diz se o número sair outro).
NA_EMENDA_3 = (69, 4326)
COMPONENTES_FORA_DA_DESPESA = ("DSRI", "GMI", "AQI", "SGI", "DEPI", "SGAI")  # na despesa, só o TATA e o LVGI mudam

# O relatório curto (PT e EN), escrito depois do resultado de 20/12/2026, com os campos que `relatorio` preenche do
# JSON; `premissas_da_leitura` confere, no resultado, cada afirmação que não é só um número.
TEXTO_DO_RELATORIO: dict[str, str] = {
    "pt": """# Relatório curto do BR-EXP-001, versão 1

> **exploratório, não registrado.** Gerado por `python -m chiocca.laboratorio.brasil.br_exp_001 --documentos` a partir do resultado ([`BR-EXP-001-v1.json`](../resultados/BR-EXP-001-v1.json); [documento](../resultados/BR-EXP-001-v1.md)), pela [ficha](../BR-EXP-001-v1.md) aprovada por Roberto em 14/12/2026 com dois ajustes e com as três emendas de 15/12/2026. Não usa o desfecho; exercícios de 2010 a 2023, pelo lacre do produto. Mede sensibilidade, não eficácia: a mecânica é escolhida por nós, e o resultado diz quanto o alerta do v1 responde a esta manipulação, não quanto ele encontra manipulação de verdade. Não escolhe, não descarta nem muda sinal, e não muda o estudo 2, a política de sinais nem o produto. Só agregados, sem nenhuma lista de companhias. Um alerta não é acusação.

- **Conferências antes de medir** (execução no commit `{commit}`): a execução limpa reproduziu, em cada exercício, as avaliadas e as em alerta pelo v1 do resultado registrado do estudo 1 ({ca} e {cal} no total) e, linha a linha, as {cl} empresa-anos não financeiras da tabela do estudo 1; os sinais refeitos bateram; a injeção de 0% reproduziu cada sinal e cada alerta ({z_d} empresa-anos na despesa, {z_r} na receita e {z_m} na margem); e, nos {nc} controles negativos exatos, nenhum valor e nenhum alerta mudou (no salto do DPO da margem, o maior desvio fica abaixo de 10⁻¹² dia). Só então algo foi medido.
- **O universo:** {ue} empresa-anos de {uc} companhias, {ua} em alerta pelo v1 ({ut}). O estudo 1 diz {ca} e {cal} porque conta cada companhia uma vez por exercício; o laboratório conta as linhas da tabela do estudo 1 (companhia e data de referência), e {dif} pares de companhia e exercício têm duas datas de referência, com {difa} linhas a mais em alerta. A conferência por exercício usa a contagem do estudo 1 e bateu.
- **A emenda 3 e as regras de elegibilidade:** na margem, {m_um} das {m_antes} elegíveis da segunda execução ficaram de fora por margem mediana de 1 ou mais, o mesmo número da emenda; ficaram {e_m} empresa-anos de {c_m} companhias. A regra dos saldos, agora no código das três mecânicas, não tirou nenhuma outra empresa-ano. A despesa tem {e_d} empresa-anos de {c_d} companhias (o maior motivo de ficar de fora é o passivo circulante fora de fornecedores e de empréstimos abaixo de 10% do ativo em t−1: {d_pc}); a receita, {e_r} de {c_r}.
- **O que responde:** o salto do DPO e o juro implícito não mudam em nenhuma mecânica nem tamanho, como escrito antes; o alerta do v1 só muda pelo M-score, e é sensível nas três mecânicas, em todos os tamanhos. Na despesa, o v1 sobe {d1} em 1% e {d10} em 10%, sobre uma taxa antes de {d_a}; das que não estavam em alerta, entram {de1} e {de10}. No M-score, calculável em {d_mn} das {e_d}, só o TATA e o LVGI mudam. Na receita, o v1 sobe {r1} em 1% e {r10} em 10%, sobre {r_a}; entram {re1} e {re10}. O GMI e o AQI caem (medianas de {gmi1} e {aqi1} em 1%), e {r_ms1} das que estavam em alerta pelo M-score saem dele em 1%. Na margem, o v1 vai de {m_a} para {m_v1d_1} já em 1% ({m1}); entram {me1}. Com o custo em fornecedores pela proporção da própria companhia, o salto do DPO fica igual, como a ficha previa.
- **A margem e o tamanho da receita fictícia:** o mesmo lucro injetado vem, na margem, com uma receita fictícia {gx} vezes maior na mediana (em 1%, G ÷ ativo em t−1 é {g_1} na mediana e {g99_1} no percentil 99). A comparação da margem com a receita, no mesmo tamanho, compara receitas fictícias de tamanhos muito diferentes. No recorte G ≤ receita em t, a leitura é a mesma em cada sinal e tamanho ({mr_n_1} empresa-anos em 1%, {mr_n_10} em 10%).
- **A hipótese escrita antes:** (1) é premissa, não teste: a taxa antes das elegíveis é alta ({d_a}, {r_a} e {m_a} em 1%), e a fração das que entram vem ao lado de cada diferença. (2) Confirma-se: a diferença do v1 cresce com o tamanho nas três mecânicas. (3) Confirma-se: o salto do DPO e o juro não mudam, e a diferença do v1 e a fração das que entram nele ficam abaixo das do M-score em cada célula. (4) Confirma-se: o M-score responde mais na receita e na margem que na despesa, em cada tamanho, também na interseção ({ie} empresa-anos de {ic} companhias). (5) Confirma-se: na margem, o M-score responde mais que na receita, em cada tamanho, também na interseção, pela razão do item anterior.
- **A frase do livro, só como descrição:** comparada, como pede a ficha, com a fração das empresa-anos do v1 que não estavam em alerta e entram, em 1%, 2% e 5%: na despesa e na receita, como no livro, ela fica abaixo de 50%, com o intervalo inteiro abaixo (a maior é {h_max}, na receita em 5%, com o intervalo até {h_sup}); na margem, o intervalo inclui 50% em 1% e fica acima em 2% e 5%.
- **Leitura:** nestes dados, o alerta do v1 responde às três mecânicas desde 1%, só pelo M-score, e responde menos à despesa omitida que à receita fictícia, em cada tamanho. Na margem, a resposta grande acompanha o tamanho da receita fictícia, que a mecânica não limita. Nada disto escolhe, descarta nem muda sinal.
- **O que isto não diz:** as mecânicas são nossas: só accruals, com o caixa intocado, uma empresa-ano de cada vez, só em t, sem imposto e sem a volta em t+1. Uma manipulação real escolhe as contas, mistura linhas e se espalha por vários exercícios. Os números limpos são os entregues, e a taxa antes não é a das companhias honestas. São muitas medidas, sem correção para comparações múltiplas: os intervalos são descrição. Nada disto vale automaticamente para os EUA.
- **Para Roberto:** nenhuma conferência nem controle negativo falhou nesta execução, e o resultado não muda o estudo 2, a política de sinais nem o produto. A decisão sobre este resultado é de Roberto.
""",
    "en": """# BR-EXP-001 short report, version 1

> **exploratory, not registered.** Generated by `python -m chiocca.laboratorio.brasil.br_exp_001 --documentos` from the result ([`BR-EXP-001-v1.json`](../../../../laboratorio/brasil/resultados/BR-EXP-001-v1.json); [document](../results/BR-EXP-001-v1.md)), under the [card](../BR-EXP-001-v1.md) approved by Roberto on 2026-12-14 with two adjustments and with the three amendments of 2026-12-15. It does not use the outcome; fiscal years 2010 to 2023, through the product seal. It measures sensitivity, not effectiveness: the mechanics are chosen by us, and the result says how much v1's alert responds to this manipulation, not how much real manipulation it finds. It neither chooses, discards nor changes any signal, and it does not change study 2, the signal policy or the product. Aggregates only, with no list of companies. An alert is not an accusation.

- **Checks before measuring** (run on commit `{commit}`): the clean run reproduced, in each fiscal year, the evaluated company-years and those in alert under v1 from the registered result of study 1 ({ca} and {cal} in total) and, row by row, the {cl} non-financial company-years of the study 1 table; the rebuilt signals matched; the 0% injection reproduced each signal and each alert ({z_d} company-years under expense, {z_r} under revenue and {z_m} under margin); and, in the {nc} exact negative controls, no value and no alert changed (in the margin's DPO jump, the largest deviation is below 10⁻¹² day). Only then was anything measured.
- **The universe:** {ue} company-years of {uc} companies, {ua} in alert under v1 ({ut}). Study 1 says {ca} and {cal} because it counts each company once per fiscal year; the laboratory counts the rows of the study 1 table (company and reference date), and {dif} pairs of company and fiscal year have two reference dates, with {difa} extra rows in alert. The check by fiscal year uses the study 1 count and matched.
- **Amendment 3 and the eligibility rules:** under margin, {m_um} of the {m_antes} eligible company-years of the second run were left out for a median margin of 1 or more, the same number as in the amendment; {e_m} company-years of {c_m} companies remained. The balance rule, now in the code of the three mechanics, removed no other company-year. Expense has {e_d} company-years of {c_d} companies (the largest reason for staying out is current liabilities outside payables and borrowings below 10% of assets at t−1: {d_pc}); revenue, {e_r} of {c_r}.
- **What responds:** the DPO jump and the implied interest rate do not change under any mechanic or size, as written beforehand; v1's alert changes only through the M-score, and it is sensitive under the three mechanics, at every size. Under expense, v1 rises {d1} at 1% and {d10} at 10%, on a rate before of {d_a}; of those not in alert, {de1} and {de10} enter. In the M-score, computable in {d_mn} of the {e_d}, only TATA and LVGI change. Under revenue, v1 rises {r1} at 1% and {r10} at 10%, on {r_a}; {re1} and {re10} enter. GMI and AQI fall (medians of {gmi1} and {aqi1} at 1%), and {r_ms1} of those in alert under the M-score leave it at 1%. Under margin, v1 goes from {m_a} to {m_v1d_1} already at 1% ({m1}); {me1} enter. With the cost in payables by the company's own ratio, the DPO jump stays the same, as the card foresaw.
- **Margin and the size of the fictitious revenue:** under margin, the same injected earnings come with a fictitious revenue {gx} times larger at the median (at 1%, G ÷ assets at t−1 is {g_1} at the median and {g99_1} at the 99th percentile). Comparing margin with revenue at the same size compares fictitious revenues of very different sizes. In the subset G ≤ revenue at t, the reading is the same for each signal and size ({mr_n_1} company-years at 1%, {mr_n_10} at 10%).
- **The hypothesis written beforehand:** (1) is a premise, not a test: the rate before among the eligible is high ({d_a}, {r_a} and {m_a} at 1%), and the share of those that enter comes beside each difference. (2) Confirmed: v1's difference grows with size under the three mechanics. (3) Confirmed: the DPO jump and the interest rate do not change, and v1's difference and the share entering it stay below the M-score's in each cell. (4) Confirmed: the M-score responds more under revenue and margin than under expense, at each size, also in the intersection ({ie} company-years of {ic} companies). (5) Confirmed: under margin, the M-score responds more than under revenue, at each size, also in the intersection, for the reason in the previous item.
- **The book's sentence, as description only:** compared, as the card asks, with the share of v1 company-years not in alert that enter, at 1%, 2% and 5%: under expense and revenue, as in the book, it stays below 50%, with the whole interval below (the largest is {h_max}, under revenue at 5%, with the interval up to {h_sup}); under margin, the interval includes 50% at 1% and lies above at 2% and 5%.
- **Reading:** in these data, v1's alert responds to the three mechanics from 1%, only through the M-score, and it responds less to the omitted expense than to the fictitious revenue, at each size. Under margin, the large response follows the size of the fictitious revenue, which the mechanics do not limit. None of this chooses, discards or changes any signal.
- **What this does not say:** the mechanics are ours: accruals only, with cash untouched, one company-year at a time, only in t, no tax and no reversal in t+1. A real manipulation chooses its accounts, mixes lines and spreads over several fiscal years. The clean numbers are the filed ones, and the rate before is not that of honest companies. There are many measures, with no correction for multiple comparisons: the intervals are description. None of this automatically carries over to the US.
- **For Roberto:** no check or negative control failed in this run, and the result does not change study 2, the signal policy or the product. The decision on this result is Roberto's.
""",
}


def _partes(res: Mapping[str, Any]) -> dict[str, Any]:
    """As células do resultado que o relatório cita, por chave."""

    def chave(celulas: Sequence[Mapping[str, Any]]) -> dict[tuple[Any, ...], Mapping[str, Any]]:
        return {(c["mecanica"], c["sinal"], c["tamanho"]): c for c in celulas}

    return {
        "med": chave(res["medidas"]["celulas"]),
        "rec": chave(res["recorte_da_margem"]["medidas"]["celulas"]),
        "inter": chave(res["intersecao"]["medidas"]["celulas"]),
        "mud": {(c["mecanica"], c["valor"], c["tamanho"]): c for c in res["tamanho_da_mudanca"]["celulas"]},
        "g": {c["tamanho"]: c for c in res["tamanho_de_g"]["celulas"]},
    }


def _inteiro(x: Any) -> int:
    return 1 if x == MENOS_DE_5 else int(x)


def premissas_da_leitura(res: Mapping[str, Any]) -> list[str]:
    """As afirmações do relatório curto que não são só números, conferidas no resultado. O relatório foi escrito
    depois do resultado: se uma premissa falhar, ele não é gerado."""
    try:
        return _premissas(res)
    except (KeyError, TypeError, ValueError):
        return ["o resultado não tem as células que o relatório cita"]


def _premissas(res: Mapping[str, Any]) -> list[str]:
    p = _partes(res)
    med, rec, inter, mud = p["med"], p["rec"], p["inter"], p["mud"]
    conf, el, uni = res["conferencias"], res["elegibilidade"], res["universo"]
    controles, limpa = conf["controles_negativos"], conf["execucao_limpa_contra_o_estudo_1"]
    sensivel, nada = "sensivel", "sem_diferenca_distinguivel"

    def dif(cel: Mapping[tuple[Any, ...], Mapping[str, Any]], mec: str, s: str) -> list[float]:
        return [cel[(mec, s, t)]["diferenca"] for t in TAMANHOS]

    def entram(mec: str, s: str, t: float) -> float:
        return float(med[(mec, s, t)]["entram"])

    def cresce(xs: Sequence[float]) -> bool:
        return all(a < b for a, b in zip(xs, xs[1:]))

    def intervalo(mec: str, t: float) -> Sequence[float]:
        return med[(mec, "v1", t)]["intervalo_95_de_entram"]

    motivos_d = el["despesa"]["nao_elegiveis"]
    cond = {
        "as conferências bateram": conf["entradas"] == "bate"
        and limpa["resultado"] == "bate"
        and conf["execucao_limpa_empresa_a_empresa"]["resultado"] == "bate"
        and conf["sinais_refeitos"] == "bate"
        and conf["injecao_de_zero"] == {m: el[m]["empresa_anos"] for m in MECANICAS},
        "nos controles exatos, nenhum valor e nenhum alerta mudou, com o desvio abaixo de 10⁻¹²": all(
            c["valores_que_mudam"] == 0 and c["alertas_que_mudam"] in (0, None) for c in controles
        )
        and max(c["maior_desvio_absoluto"] for c in controles) < 1e-12,
        "o universo conta mais linhas que o estudo 1, e não menos alertas": uni["empresa_anos"] > limpa["avaliadas"]
        and uni["em_alerta_pelo_v1"] >= limpa["em_alerta"],
        "a margem perde pela emenda 3 o mesmo número da emenda": (
            el["margem"]["nao_elegiveis"]["margem_mediana_de_1_ou_mais"],
            el["margem"]["empresa_anos"] + el["margem"]["nao_elegiveis"]["margem_mediana_de_1_ou_mais"],
        )
        == NA_EMENDA_3,
        "a regra dos saldos não tirou nenhuma outra empresa-ano": all(
            el[m]["nao_elegiveis"]["saldo_reduzido_ficaria_negativo"] == 0 for m in MECANICAS
        ),
        "o maior motivo de ficar de fora da despesa": max(motivos_d, key=lambda k: _inteiro(motivos_d[k]))
        == "passivo_fora_de_fornecedores_e_emprestimos_abaixo_de_10",
        "o DPO e o juro não mudam em nenhuma mecânica nem tamanho, também no recorte e na interseção": all(
            c["diferenca"] == 0 and c["leitura"] == nada
            for cel in (med, rec, inter)
            for (_, s, _), c in cel.items()
            if s in ("dpo", "juro")
        ),
        "o v1 e o M-score sensíveis nas três mecânicas, em todos os tamanhos": all(
            med[(m, s, t)]["leitura"] == sensivel for m in MECANICAS for s in ("v1", "mscore") for t in TAMANHOS
        ),
        "despesa: só o TATA e o LVGI mudam no M-score": {
            c["valor"] for c in controles if c["mecanica"] == "despesa" and c["valor"] in COMPONENTES_FORA_DA_DESPESA
        }
        == set(COMPONENTES_FORA_DA_DESPESA)
        and all(mud[("despesa", "TATA", t)]["mediana"] > 0 > mud[("despesa", "LVGI", t)]["mediana"] for t in TAMANHOS),
        "receita: o GMI e o AQI caem, e há quem saia do alerta do M-score em 1%": all(
            mud[("receita", v, t)]["mediana"] < 0 for v in ("GMI", "AQI") for t in TAMANHOS
        )
        and med[("receita", "mscore", 0.01)]["saem"] > 0,
        "margem: a leitura do recorte é a mesma em cada sinal e tamanho": set(rec)
        == {k for k in med if k[0] == "margem"}
        and all(rec[k]["leitura"] == med[k]["leitura"] for k in rec),
        "hipótese (2): a diferença do v1 cresce com o tamanho nas três mecânicas": all(
            cresce(dif(med, m, "v1")) for m in MECANICAS
        ),
        "hipótese (3): a diferença e a fração das que entram no v1 abaixo das do M-score em cada célula": all(
            med[(m, "v1", t)]["diferenca"] < med[(m, "mscore", t)]["diferenca"]
            and entram(m, "v1", t) < entram(m, "mscore", t)
            for m in MECANICAS
            for t in TAMANHOS
        ),
        "hipótese (4): o M-score responde mais na receita e na margem que na despesa, também na interseção": all(
            cel[("despesa", "mscore", t)]["diferenca"] < cel[(m, "mscore", t)]["diferenca"]
            for cel in (med, inter)
            for m in ("receita", "margem")
            for t in TAMANHOS
        ),
        "hipótese (5): na margem, o M-score responde mais que na receita, também na interseção": all(
            cel[("receita", "mscore", t)]["diferenca"] < cel[("margem", "mscore", t)]["diferenca"]
            for cel in (med, inter)
            for t in TAMANHOS
        ),
        "o livro: na despesa e na receita, o intervalo das que entram abaixo de 50%, e a maior na receita em 5%": all(
            intervalo(m, t)[1] < 0.5 for m in ("despesa", "receita") for t in DO_LIVRO
        )
        and max(((m, t) for m in ("despesa", "receita") for t in DO_LIVRO), key=lambda k: entram(k[0], "v1", k[1]))
        == ("receita", 0.05),
        "o livro: na margem, o intervalo inclui 50% em 1% e fica acima em 2% e 5%": intervalo("margem", 0.01)[0]
        <= 0.5
        <= intervalo("margem", 0.01)[1]
        and all(intervalo("margem", t)[0] > 0.5 for t in (0.02, 0.05)),
        "a leitura: o v1 responde menos à despesa que à receita, em cada tamanho": all(
            med[("despesa", "v1", t)]["diferenca"] < med[("receita", "v1", t)]["diferenca"]
            and entram("despesa", "v1", t) < entram("receita", "v1", t)
            for t in TAMANHOS
        ),
    }
    return [k for k, ok in cond.items() if not ok]


def relatorio(res: Mapping[str, Any], lang: str) -> str:
    """O relatório curto do BR-EXP-001, com os números do JSON do resultado; quem chama confere as premissas antes."""
    i, pp, pct = (lambda x: _i(x, lang)), (lambda x: _pp(x, lang)), (lambda x: _pct(x, lang))
    p = _partes(res)
    med, rec, mud, g = p["med"], p["rec"], p["mud"], p["g"]
    conf, el, uni = res["conferencias"], res["elegibilidade"], res["universo"]
    limpa, zero = conf["execucao_limpa_contra_o_estudo_1"], conf["injecao_de_zero"]
    m_um = el["margem"]["nao_elegiveis"]["margem_mediana_de_1_ou_mais"]
    livro = max(
        ((m, t) for m in ("despesa", "receita") for t in DO_LIVRO), key=lambda k: med[(k[0], "v1", k[1])]["entram"]
    )

    def d(mec: str, t: float, s: str = "v1") -> str:
        return pp(med[(mec, s, t)]["diferenca"])

    def e(mec: str, t: float) -> str:
        return pct(med[(mec, "v1", t)]["entram"])

    f: dict[str, str] = {
        "commit": res["execucao"]["commit"][:7],
        "ca": i(limpa["avaliadas"]),
        "cal": i(limpa["em_alerta"]),
        "cl": i(conf["execucao_limpa_empresa_a_empresa"]["empresa_anos"]),
        "z_d": i(zero["despesa"]),
        "z_r": i(zero["receita"]),
        "z_m": i(zero["margem"]),
        "nc": i(len(conf["controles_negativos"])),
        "ue": i(uni["empresa_anos"]),
        "uc": i(uni["companhias"]),
        "ua": i(uni["em_alerta_pelo_v1"]),
        "ut": pct(uni["taxa_de_alerta_do_v1"]),
        "dif": i(uni["empresa_anos"] - limpa["avaliadas"]),
        "difa": i(uni["em_alerta_pelo_v1"] - limpa["em_alerta"]),
        "m_um": i(m_um),
        "m_antes": i(el["margem"]["empresa_anos"] + m_um),
        "d_pc": i(el["despesa"]["nao_elegiveis"]["passivo_fora_de_fornecedores_e_emprestimos_abaixo_de_10"]),
        "d1": d("despesa", 0.01),
        "d10": d("despesa", 0.10),
        "d_a": pct(med[("despesa", "v1", 0.01)]["taxa_antes"]),
        "de1": e("despesa", 0.01),
        "de10": e("despesa", 0.10),
        "d_mn": i(med[("despesa", "mscore", 0.01)]["empresa_anos"]),
        "r1": d("receita", 0.01),
        "r10": d("receita", 0.10),
        "r_a": pct(med[("receita", "v1", 0.01)]["taxa_antes"]),
        "re1": e("receita", 0.01),
        "re10": e("receita", 0.10),
        "gmi1": _num(mud[("receita", "GMI", 0.01)]["mediana"], lang),
        "aqi1": _num(mud[("receita", "AQI", 0.01)]["mediana"], lang),
        "r_ms1": pct(med[("receita", "mscore", 0.01)]["saem"]),
        "m_a": pct(med[("margem", "v1", 0.01)]["taxa_antes"]),
        "m_v1d_1": pct(med[("margem", "v1", 0.01)]["taxa_depois"]),
        "m1": d("margem", 0.01),
        "me1": e("margem", 0.01),
        "gx": _num(g[0.01]["g_sobre_ativo_mediana"] / 0.01, lang, 1),
        "g_1": _num(g[0.01]["g_sobre_ativo_mediana"], lang, 3),
        "g99_1": _num(g[0.01]["g_sobre_ativo_p99"], lang, 2),
        "mr_n_1": i(rec[("margem", "v1", 0.01)]["empresa_anos"]),
        "mr_n_10": i(rec[("margem", "v1", 0.10)]["empresa_anos"]),
        "ie": i(res["intersecao"]["empresa_anos"]),
        "ic": i(res["intersecao"]["companhias"]),
        "h_max": pct(med[(livro[0], "v1", livro[1])]["entram"]),
        "h_sup": pct(med[(livro[0], "v1", livro[1])]["intervalo_95_de_entram"][1]),
    }
    for m in MECANICAS:
        f[f"e_{m[0]}"], f[f"c_{m[0]}"] = i(el[m]["empresa_anos"]), i(el[m]["companhias"])
    return TEXTO_DO_RELATORIO[lang].format(**f)
