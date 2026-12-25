"""O texto da autópsia da Americanas, PT e EN, e a página da prévia (decisão de Roberto de 25/12/2026, item 6).

Tudo sai de `docs/autopsia_americanas_numeros.json` (`python -m chiocca.v2.autopsia numeros`): nenhum número é escrito à
mão aqui, salvo os quatro que só os fatos relevantes trazem (`autopsia.CITADOS`), conferidos com os documentos. O que o
texto fixo afirma tem de valer nos números: se eles mudarem e o desmentirem, a página não sai (`desmentidos`).

O texto é um Markdown simples (títulos, parágrafos, listas, tabelas, negrito, itálico e links), e `html_do_texto` o
passa para a página: um arquivo por idioma, sem JavaScript, com as cores e as letras do site, tiradas do CSS dele.
"""

from __future__ import annotations

import html
import re
import shutil
from collections.abc import Mapping, Sequence
from datetime import date
from pathlib import Path
from typing import Any

from chiocca import formato
from chiocca.base import RAIZ
from chiocca.v2.investigacao import AVISO

PREVIA_DE = "2026-12-25"
CSS_DO_SITE = RAIZ / "web" / "app" / "globals.css"
FONTES = RAIZ / "web" / "fontes"
ARQUIVOS_DAS_FONTES = ("inter-400.woff2", "inter-600.woff2", "inter-700.woff2", "chiocca-serif-600.woff2",
                       "chiocca-serif-700.woff2", "OFL-Inter.txt", "OFL-SourceSerif4.txt")  # fmt: skip
GITHUB = "https://github.com/robertochiocca/chiocca"
ODBL = "https://opendatacommons.org/licenses/odbl/"
NUMEROS = "docs/autopsia_americanas_numeros.json"
DOCUMENTO = (
    "http://www.rad.cvm.gov.br/ENETCONSULTA/frmDownloadDocumento.aspx?CodigoInstituicao=1&NumeroSequencialDocumento={}"
)
MESES_EN = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
            "November", "December")  # fmt: skip
POR_EXTENSO = {"pt": {8: "oito"}, "en": {8: "eight"}}
TITULO = {
    "pt": "Americanas: o que os balanços mostravam {meses} meses antes",
    "en": "Americanas: what the statements showed {meses} months earlier",
}


# ----------------------------------------------------------------------------------------------------------------------
# Os números no texto


def numero(x: float, lang: str, casas: int = 1) -> str:
    return formato.decimal(x, lang, casas).replace("-", "−")


def bilhoes(x: float, lang: str, casas: int = 1) -> str:
    """Um valor em reais, em bilhões, com o sinal de menos antes do símbolo, como no site."""
    nome = ("bilhão" if abs(x) < 2e9 else "bilhões") if lang == "pt" else "billion"
    return ("−" if x < 0 else "") + f"{formato.moeda(abs(x) / 1e9, lang, casas)} {nome}"


def dia(iso: str, lang: str) -> str:
    d = date.fromisoformat(iso)
    return formato.data(d, "pt") if lang == "pt" else f"{d.day} {MESES_EN[d.month - 1]} {d.year}"


def exercicios_em_alerta(por_ano: Mapping[str, Sequence[str]], lang: str) -> str:
    """ "em todos os exercícios de 2010 a 2020, menos o de 2018"."""
    anos = sorted(map(int, por_ano))
    sem = [a for a in anos if not por_ano[str(a)]]
    if anos != list(range(anos[0], anos[-1] + 1)) or len(sem) != 1:
        raise ValueError("a frase supõe exercícios seguidos e um só sem alerta: reescreva-a")
    if lang == "pt":
        return f"em todos os exercícios de {anos[0]} a {anos[-1]}, menos o de {sem[0]}"
    return f"in every fiscal year from {anos[0]} to {anos[-1]} except {sem[0]}"


def desmentidos(n: Mapping[str, Any]) -> list[str]:
    """As frases fixas do texto que os números não sustentam."""
    epoca, lasa, refeitos = (n["sinais"][k] for k in ("na_epoca", "com_a_lojas_americanas", "refeitos"))
    vezes, limites, somou = n["vezes_o_ano_anterior"], n["limites"], n["quanto_cada_indice_somou_ao_mscore"]
    so_o_mscore = {"mscore": True, "dpo": False, "juro": False}
    frases = {
        "mais de oito meses antes": n["meses_antes"] == 8,
        "o relatório do auditor não tinha ressalva": n["auditor_sem_ressalva"],
        "lucro, mas as operações consumiram caixa": n["contas"]["lucro"] > 0 > n["contas"]["caixa_das_operacoes"],
        "só o M-score em alerta na época": {k: s["alerta"] for k, s in epoca.items()} == so_o_mscore,
        "só o M-score em alerta com a Lojas Americanas": {k: s["alerta"] for k, s in lasa.items()} == so_o_mscore,
        "refeitos: M-score e juro em alerta": {k: s["alerta"] for k, s in refeitos.items()}
        == {"mscore": True, "dpo": False, "juro": True},
        "o prazo dos fornecedores caiu na época e sobe nas outras contas": epoca["dpo"]["valor"]
        < 0
        < min(lasa["dpo"]["valor"], refeitos["dpo"]["valor"]),
        "o juro ficou menos de um ponto abaixo do corte": 0 < limites["juro"] - epoca["juro"]["valor"] < 1,
        "com a Lojas Americanas, o M-score e o juro caem": lasa["mscore"]["valor"] < epoca["mscore"]["valor"]
        and lasa["juro"]["valor"] < epoca["juro"]["valor"],
        "fornecedores cresceram um pouco menos que o custo": 0.8 * vezes["custo_das_vendas"]
        < vezes["fornecedores"]
        < vezes["custo_das_vendas"],
        "as contas a receber dobram com a Lojas Americanas": 1.9
        <= vezes["contas_a_receber_com_a_lojas_americanas"]
        <= 2.2,
        "as contas a receber crescem mais que a receita, com ou sem a fusão": vezes["contas_a_receber"]
        > vezes["receita"]
        and vezes["contas_a_receber_com_a_lojas_americanas"] > vezes["receita_com_a_lojas_americanas"],
        "disparou principalmente pela receita e pelas contas a receber": sorted(somou, key=lambda k: -somou[k])[:2]
        == ["SGI", "DSRI"],
        "não encontrou menção a risco sacado": n["risco_sacado_nas_notas"] == {"status": "lido", "encontrado": False},
        "o passivo circulante aumentou": n["contas_refeitas"]["2.01"]["diferenca"] > 0,
    }
    return [f for f, vale in frases.items() if not vale]


# ----------------------------------------------------------------------------------------------------------------------
# O texto


def titulo(n: Mapping[str, Any], lang: str) -> str:
    return TITULO[lang].format(meses=POR_EXTENSO[lang][n["meses_antes"]])


def texto(n: Mapping[str, Any], citados: Mapping[str, float], lang: str) -> str:
    """A autópsia inteira no idioma, em Markdown simples."""
    if falsas := desmentidos(n):
        raise ValueError(f"os números não sustentam o texto: {falsas}")

    def x(valor: float, casas: int = 1) -> str:
        return numero(valor, lang, casas)

    def bi(valor: float, casas: int = 1) -> str:
        return bilhoes(valor, lang, casas)

    def d(iso: str) -> str:
        return dia(iso, lang)

    def dfp(ano: str, rotulo: str) -> str:
        num = n["dfp"][ano]["documento"]
        return f"[{rotulo.format(num)}]({DOCUMENTO.format(num)})"

    def aviso(p: str) -> str:
        return f"[{p}]({n['avisos'][p]['link']})"

    def assunto(p: str) -> str:
        return str(n["avisos"][p]["assunto"])

    def data_do(p: str) -> str:
        return d(n["avisos"][p]["data"])

    na_data, d21, d22 = d(n["data"]), d(n["dfp"]["2021"]["entregue_em"]), d(n["dfp"]["2022"]["entregue_em"])
    meses, c, m, r = POR_EXTENSO[lang][n["meses_antes"]], n["contas"], n["mapa_do_dinheiro"], n["contas_refeitas"]
    vezes, limites, taxa = n["vezes_o_ano_anterior"], n["limites"], n["taxa_do_exercicio"]
    epoca, lasa, refeitos = (
        {k: s["valor"] for k, s in n["sinais"][q].items()} for q in ("na_epoca", "com_a_lojas_americanas", "refeitos")
    )
    parte = formato.pct(taxa["em_alerta"] / taxa["avaliadas"], lang)
    cresce = x(100 * (vezes["receita_com_a_lojas_americanas"] - 1), 0)
    citado = {k: bi(v * 1e9, 0 if v == int(v) else 1) for k, v in citados.items()}
    em_alerta = exercicios_em_alerta(n["sinais_em_alerta_antes"], lang)
    pequenas = formato.moeda(m["outras_entradas"] / 1e6, lang, 0)
    refeitas = {k: (bi(v["valor"]), ("+" if k == "2.01" else "") + bi(v["diferenca"])) for k, v in r.items()}
    acertou = {k: formato.inteiro(n["estudo_1"][k], lang) for k in ("acertados", "acertaveis")}
    acaso = x(n["estudo_1"]["esperados_ao_acaso"])
    revelacao, propaganda, confirmacao = "1049072", "1112823", "1260378"

    if lang == "pt":
        return f"""# {titulo(n, lang)}

*Prévia de {d(PREVIA_DE)}, fora do site oficial e à espera de aprovação. Um alerta diz onde olhar; não é acusação.*

Em {data_do(revelacao)}, a Americanas comunicou ao mercado "inconsistências em lançamentos contábeis" de cerca de {citado["inconsistencias"]}. Este texto volta a {na_data}, mais de {meses} meses antes, e mostra só o que já era público naquele dia. O que mudou depois vem separado. As contas foram feitas em 2026, e as regras do motor foram escritas com o caso já conhecido: ninguém recebeu este alerta na época.

> **Em resumo**
>
> - Um dos três sinais do motor estava em alerta: o M-score.
> - Os dois sinais que olham para os fornecedores e para a dívida, onde a companhia depois localizou o problema, não dispararam.
> - O alerta não separava a Americanas das outras: naquele ano, {taxa["em_alerta"]} das {taxa["avaliadas"]} companhias não financeiras avaliadas ({parte}) estavam em alerta.

## 1. Os números como eram em {na_data}

São as demonstrações consolidadas de 2021, entregues em {d21} ({dfp("2021", "DFP, documento {}")}). O relatório do auditor não tinha ressalva.

| Conta de 2021 | Valor declarado |
| --- | ---: |
| Receita | {bi(c["receita"])} |
| Lucro do ano | {bi(c["lucro"], 2)} |
| Caixa das operações | {bi(c["caixa_das_operacoes"], 2)} |
| Dívida (empréstimos de curto e de longo prazo) | {bi(c["divida"])} |
| Fornecedores | {bi(c["fornecedores"])} |
| Patrimônio líquido | {bi(c["patrimonio"])} |
| Ativo total | {bi(c["ativo_total"])} |

A companhia teve lucro, mas as operações consumiram caixa. O Chiocca mostra essa diferença, sem regra de alerta. Em 2021, a companhia, que era só a B2W, recebeu as operações da Lojas Americanas. Por isso, o ano de 2020 na demonstração é de uma empresa bem menor, e toda comparação entre os dois anos mistura crescimento e fusão.

## 2. O que cada sinal disse na época

| Sinal | O que ele pergunta | Valor | Dispara quando | Disparou? |
| --- | --- | --- | --- | --- |
| M-score | Oito índices juntos lembram os de empresas que manipularam o lucro (Beneish, 1999)? | {x(epoca["mscore"], 2)} | passa de {x(limites["mscore"], 2)} | **Sim** |
| Prazo dos fornecedores (DPO) | A companhia passou a demorar muito mais para pagar? | caiu {x(-epoca["dpo"])} dias | sobe {x(limites["dpo"])} dias ou mais | Não |
| Juro implícito | A despesa financeira é alta demais para a dívida declarada? | CDI + {x(epoca["juro"])} pontos | passa de CDI + {x(limites["juro"], 0)} pontos | Não |

**Por que o M-score disparou.** A receita ficou {x(vezes["receita"])} vezes maior, e as contas a receber, {x(vezes["contas_a_receber"])} vezes. Parte disso é a fusão. Mesmo com a Lojas Americanas de 2020 como base, a receita cresce {cresce}% e as contas a receber dobram ({x(vezes["contas_a_receber_com_a_lojas_americanas"])} vezes): o M-score cai para {x(lasa["mscore"], 2)} e continua em alerta. Esta segunda conta foi feita depois do resultado e não é teste.

**Por que os outros não dispararam.** O que a companhia declarava dever aos fornecedores cresceu um pouco menos que o custo das vendas, e o prazo caiu. O juro ficou {x(limites["juro"] - epoca["juro"])} ponto abaixo do corte. Com a Lojas Americanas de 2020 como base, o prazo sobe {x(lasa["dpo"])} dias e o juro cai para CDI + {x(lasa["juro"])} pontos: também sem alerta. Os dois sinais só enxergam a conta como foi declarada. (O CDI é o juro de referência entre os bancos.)

O Chiocca também leu as notas explicativas de 2021 e não encontrou menção a risco sacado, o financiamento de compras por bancos. A ausência de menção não prova a ausência da operação.

## 3. Por onde o dinheiro passou em 2021

O mapa do dinheiro lê o fluxo de caixa do mesmo documento. Ele descreve, e não gera alerta. Passaram pela companhia {bi(m["caixa_do_ano"])}:

- **De onde veio:** {bi(m["caixa_da_fusao"])} de caixa que chegou com a fusão, {bi(m["saldo_de_caixa"])} tirados do saldo de caixa, {bi(m["aplicacoes"])} de aplicações financeiras e só {pequenas} milhões de dívida nova, de ações e de outras entradas.
- **Para onde foi:** {bi(m["liquidacoes"])} para a linha "Liquidações", do financiamento, {bi(m["aquisicoes"])} para aquisições, {bi(m["investimento"])} para investimento, {bi(m["operacoes"])} para as operações e {bi(m["arrendamentos_e_tesouraria"])} para arrendamentos e ações em tesouraria.

## 4. O que mudou depois

*Nada desta parte era público em {na_data}, e nada dela conta a favor do alerta daquela data.*

Em {d22}, a companhia entregou as demonstrações de 2022 ({dfp("2022", "DFP, documento {}")}) e, nelas, refez as de 2021. Mudaram {n["contas_que_mudaram"]} contas. As principais:

| Conta de 2021 | Valor refeito | Diferença |
| --- | ---: | ---: |
| Resultado do ano | {refeitas["3.11"][0]} | {refeitas["3.11"][1]} |
| Patrimônio líquido | {refeitas["2.03"][0]} | {refeitas["2.03"][1]} |
| Passivo circulante (vence em até um ano) | {refeitas["2.01"][0]} | {refeitas["2.01"][1]} |
| Passivo não circulante | {refeitas["2.02"][0]} | {refeitas["2.02"][1]} |
| Ativo total | {refeitas["1"][0]} | {refeitas["1"][1]} |
| Caixa das operações | {refeitas["6.01"][0]} | {refeitas["6.01"][1]} |

Com os números refeitos, o M-score ficaria em {x(refeitos["mscore"], 2)} (em alerta), o juro implícito em CDI + {x(refeitos["juro"])} pontos (em alerta) e o prazo dos fornecedores subiria {x(refeitos["dpo"])} dias (sem alerta).

## 5. A linha do tempo

| Data | O que a companhia entregou à CVM | Documento |
| --- | --- | --- |
| {data_do("858751")} | Fato relevante: "{assunto("858751")}" | {aviso("858751")} |
| {d21} | As demonstrações de 2021 | {dfp("2021", "DFP {}")} |
| {data_do(revelacao)} | Fato relevante: "foram detectadas inconsistências em lançamentos contábeis redutores da conta fornecedores", com valores "da dimensão de {citado["inconsistencias"]}" | {aviso(revelacao)} |
| {data_do("1050720")} | Fatos relevantes: "{assunto("1050720")}" e "{assunto("1050925")}" | {aviso("1050720")} e {aviso("1050925")} |
| {data_do(propaganda)} | Fato relevante, com números preliminares: contratos de verba de propaganda que "teriam sido artificialmente criados para melhorar os resultados operacionais da Companhia" ({citado["propaganda"]}) e, dentro da conta fornecedores, "Operações de financiamento de compras" ({citado["compras"]}) e "de capital de giro" ({citado["capital_de_giro"]}) | {aviso(propaganda)} |
| {d22} | As demonstrações de 2022, com as de 2021 refeitas | {dfp("2022", "DFP {}")} |
| {data_do("1175633")} | Fato relevante: "{assunto("1175633")}" | {aviso("1175633")} |
| {data_do(confirmacao)} | Fato relevante: "As evidências apresentadas pelo Comitê confirmam a existência de fraude contábil, caracterizada, principalmente, por lançamentos indevidos na conta Fornecedores" | {aviso(confirmacao)} |

## 6. O que o Chiocca viu e o que não viu

- **Viu:** um sinal em alerta mais de {meses} meses antes do fato relevante de {data_do(revelacao)}, e contas a receber que cresciam bem mais que a receita, com ou sem a fusão.
- **Acertou por outro motivo.** O pré-registro esperava que o M-score disparasse pelo lucro que não virou caixa. Ele disparou principalmente pela receita e pelas contas a receber, em parte por causa da fusão.
- **Não viu a dívida.** A companhia escreveu depois que a contabilização desses financiamentos "não permitiu a correta determinação do grau de endividamento da Companhia ao longo do tempo" (fato relevante de {data_do(propaganda)}). Os sinais de fornecedores e de juro ficaram quietos, como o pré-registro do estudo 1 previa.
- **Não disse o tamanho nem o começo do problema.** A companhia, ainda como B2W, já tinha ficado em alerta {em_alerta}: um alerta que quase nunca apaga ajuda pouco.
- **Um caso não prova que o motor funciona.** No estudo 1, ele acertou {acertou["acertados"]} de {acertou["acertaveis"]} casos, e o acaso acertaria {acaso}.
"""  # noqa: E501
    return f"""# {titulo(n, lang)}

*Preview of {d(PREVIA_DE)}, outside the official site and awaiting approval. An alert says where to look; it is not an accusation.*

On {data_do(revelacao)}, Americanas told the market about "inconsistencies" in accounting entries of about {citado["inconsistencias"]}. This text goes back to {na_data}, more than {meses} months earlier, and shows only what was already public on that day. What changed later comes separately. The calculations were made in 2026, and the engine's rules were written with the case already known: nobody received this alert at the time.

> **In short**
>
> - One of the engine's three signals was in alert: the M-score.
> - The two signals that look at suppliers and at debt, where the company later located the problem, did not fire.
> - The alert did not set Americanas apart from the others: that year, {taxa["em_alerta"]} of the {taxa["avaliadas"]} non-financial companies evaluated ({parte}) were in alert.

## 1. The numbers as they were on {na_data}

These are the consolidated 2021 statements, filed on {d21} ({dfp("2021", "DFP, document {}")}). The auditor's report carried no qualification.

| 2021 account | Reported value |
| --- | ---: |
| Revenue | {bi(c["receita"])} |
| Net income | {bi(c["lucro"], 2)} |
| Cash from operations | {bi(c["caixa_das_operacoes"], 2)} |
| Debt (short- and long-term borrowings) | {bi(c["divida"])} |
| Suppliers | {bi(c["fornecedores"])} |
| Equity | {bi(c["patrimonio"])} |
| Total assets | {bi(c["ativo_total"])} |

The company reported net income, but its operations consumed cash. Chiocca shows that gap, with no alert rule. In 2021 the company, until then only B2W, received the operations of Lojas Americanas. So the year 2020 in the statements is that of a much smaller company, and any comparison between the two years mixes growth and merger.

## 2. What each signal said at the time

| Signal | What it asks | Value | Fires when it | Fired? |
| --- | --- | --- | --- | --- |
| M-score | Do eight ratios together resemble those of companies that manipulated earnings (Beneish, 1999)? | {x(epoca["mscore"], 2)} | goes above {x(limites["mscore"], 2)} | **Yes** |
| Days to pay suppliers (DPO) | Did the company start taking much longer to pay? | fell {x(-epoca["dpo"])} days | rises {x(limites["dpo"])} days or more | No |
| Implied interest | Is the financial expense too high for the reported debt? | CDI + {x(epoca["juro"])} points | goes above CDI + {x(limites["juro"], 0)} points | No |

**Why the M-score fired.** Revenue became {x(vezes["receita"])} times larger, and receivables {x(vezes["contas_a_receber"])} times. Part of that is the merger. Even with Lojas Americanas' 2020 as the base, revenue grows {cresce}% and receivables double ({x(vezes["contas_a_receber_com_a_lojas_americanas"])} times): the M-score falls to {x(lasa["mscore"], 2)} and stays in alert. This second calculation was made after the result and is not a test.

**Why the others did not fire.** What the company reported it owed to suppliers grew a little less than the cost of sales, and the number of days fell. The interest was {x(limites["juro"] - epoca["juro"])} of a point below the cutoff. With Lojas Americanas' 2020 as the base, the days rise by {x(lasa["dpo"])} and the interest falls to CDI + {x(lasa["juro"])} points: no alert either. Both signals only see the account as it was reported. (CDI is Brazil's interbank rate.)

Chiocca also read the notes to the 2021 statements and found no mention of "risco sacado" (supplier finance), the financing of purchases by banks. The absence of a mention does not prove the absence of the operation.

## 3. Where the money went in 2021

The money map reads the cash flow statement of the same document. It describes, and raises no alert. {bi(m["caixa_do_ano"])} went through the company:

- **Where it came from:** {bi(m["caixa_da_fusao"])} of cash that arrived with the merger, {bi(m["saldo_de_caixa"])} drawn from the cash balance, {bi(m["aplicacoes"])} from financial investments and only {pequenas} million from new debt, shares and other inflows.
- **Where it went:** {bi(m["liquidacoes"])} to the line "Liquidações" (settlements), in financing, {bi(m["aquisicoes"])} to acquisitions, {bi(m["investimento"])} to investment, {bi(m["operacoes"])} to operations and {bi(m["arrendamentos_e_tesouraria"])} to leases and treasury shares.

## 4. What changed later

*Nothing in this part was public on {na_data}, and nothing in it counts in favor of that date's alert.*

On {d22}, the company filed its 2022 statements ({dfp("2022", "DFP, document {}")}) and, in them, restated those of 2021. {n["contas_que_mudaram"]} accounts changed. The main ones:

| 2021 account | Restated value | Difference |
| --- | ---: | ---: |
| Net income (loss) | {refeitas["3.11"][0]} | {refeitas["3.11"][1]} |
| Equity | {refeitas["2.03"][0]} | {refeitas["2.03"][1]} |
| Current liabilities (due within one year) | {refeitas["2.01"][0]} | {refeitas["2.01"][1]} |
| Non-current liabilities | {refeitas["2.02"][0]} | {refeitas["2.02"][1]} |
| Total assets | {refeitas["1"][0]} | {refeitas["1"][1]} |
| Cash from operations | {refeitas["6.01"][0]} | {refeitas["6.01"][1]} |

With the restated numbers, the M-score would be {x(refeitos["mscore"], 2)} (in alert), the implied interest CDI + {x(refeitos["juro"])} points (in alert), and the days to pay suppliers would rise by {x(refeitos["dpo"])} (no alert).

## 5. The timeline

| Date | What the company filed with the CVM | Document |
| --- | --- | --- |
| {data_do("858751")} | Material fact: "{assunto("858751")}" (corporate reorganization) | {aviso("858751")} |
| {d21} | The 2021 statements | {dfp("2021", "DFP {}")} |
| {data_do(revelacao)} | Material fact: "inconsistencies were detected in accounting entries that reduced the balance in the suppliers account", "in the magnitude of {citado["inconsistencias"]}" | {aviso(revelacao)} |
| {data_do("1050720")} | Material facts: "{assunto("1050720")}" and "{assunto("1050925")}" (court-supervised reorganization filed and accepted) | {aviso("1050720")} and {aviso("1050925")} |
| {data_do(propaganda)} | Material fact, with preliminary numbers: advertising agreements "artificially created to improve the Company's operating results" ({citado["propaganda"]}) and, inside the suppliers account, "Purchase financing operations" ({citado["compras"]}) and "Working capital financing operations" ({citado["capital_de_giro"]}) | {aviso(propaganda)} |
| {d22} | The 2022 statements, with those of 2021 restated | {dfp("2022", "DFP {}")} |
| {data_do("1175633")} | Material fact: "{assunto("1175633")}" (reorganization plan approved) | {aviso("1175633")} |
| {data_do(confirmacao)} | Material fact: "The evidence presented by the Committee confirms the existence of accounting fraud, characterized mainly by improper entries in the Supplier's account" | {aviso(confirmacao)} |

## 6. What Chiocca saw and what it did not

- **It saw** one signal in alert more than {meses} months before the material fact of {data_do(revelacao)}, and receivables growing far more than revenue, with or without the merger.
- **It was right for another reason.** The pre-registration expected the M-score to fire because of net income that had not turned into cash. It fired mainly because of revenue and receivables, partly because of the merger.
- **It did not see the debt.** The company later wrote that the accounting of these financings "did not allow the correct determination of the Company's indebtedness level over time" (material fact of {data_do(propaganda)}). The supplier and interest signals stayed quiet, as study 1's pre-registration predicted.
- **It did not say how large the problem was or when it began.** The company, then still B2W, had already been in alert {em_alerta}: an alert that almost never goes out helps little.
- **One case does not prove that the engine works.** In study 1 it got {acertou["acertados"]} of {acertou["acertaveis"]} cases right, and chance would get {acaso}.
"""  # noqa: E501


# ----------------------------------------------------------------------------------------------------------------------
# A página

_SEM_QUEBRA = (
    (re.compile(r"R\$ (?=\d)"), "R$\u00a0"),
    (re.compile(r"(?<=\d) (?=(?:bilh|milh|billion|million|dias|days|pontos?\b|points?\b|vezes|times))"), "\u00a0"),
    (re.compile(r"CDI \+ (?=\d)"), "CDI\u00a0+\u00a0"),
)


def _linha(t: str) -> str:
    """Uma linha do texto em HTML: o que veio dos números é escapado, e só negrito, itálico e links viram marcação."""
    for padrao, troca in _SEM_QUEBRA:
        t = padrao.sub(troca, t)
    t = html.escape(t, quote=False)
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)\s\"]+)\)", r'<a href="\2" rel="noopener noreferrer">\1</a>', t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    return re.sub(r"\*([^*]+)\*", r"<em>\1</em>", t)


def _celulas(linha: str) -> list[str]:
    return [c.strip() for c in linha.strip().strip("|").split("|")]


def _tabela(linhas: Sequence[str]) -> str:
    """A tabela. A de texto (nenhuma coluna de número) vira uma lista de fichas na tela estreita: a primeira célula é o
    título, a segunda vem sem rótulo e as outras, com o nome da coluna antes."""
    cabeca, lados, corpo = _celulas(linhas[0]), _celulas(linhas[1]), [_celulas(x) for x in linhas[2:]]
    if any(len(x) != len(cabeca) for x in (lados, *corpo)):
        raise ValueError("tabela com linhas de tamanhos diferentes")
    direita = [x.endswith(":") for x in lados]
    classes = [' class="num"' if x else "" for x in direita]
    fichas = "" if any(direita) else ' class="fichas"'
    fora = [f'<table role="table"{fichas}>', '<thead role="rowgroup"><tr role="row">']
    fora += [f'<th role="columnheader" scope="col"{k}>{_linha(c)}</th>' for k, c in zip(classes, cabeca, strict=True)]
    fora += ["</tr></thead>", '<tbody role="rowgroup">']
    for x in corpo:
        celulas = "".join(
            f'<td role="cell"{k} data-rotulo="{html.escape(rotulo if rotulo.endswith("?") else rotulo + ":")}">'
            f"{_linha(c)}</td>"
            for k, rotulo, c in zip(classes, cabeca, x, strict=True)
        )
        fora.append(f'<tr role="row">{celulas}</tr>')
    return "\n".join([*fora, "</tbody></table>"])


def html_do_texto(t: str) -> str:
    """O Markdown simples do texto em HTML."""
    fora = []
    for bloco in re.split(r"\n\s*\n", t.strip()):
        linhas = bloco.split("\n")
        if all(x.startswith(">") for x in linhas):
            dentro = html_do_texto("\n".join(x[1:].removeprefix(" ") for x in linhas))
            fora.append(f'<div class="resumo">\n{dentro}\n</div>')
        elif titulo_ := re.fullmatch(r"(#{1,2}) (.+)", bloco):
            nivel = len(titulo_.group(1))
            fora.append(f"<h{nivel}>{_linha(titulo_.group(2))}</h{nivel}>")
        elif linhas[0].startswith("|"):
            fora.append(_tabela(linhas))
        elif all(x.startswith("- ") for x in linhas):
            fora.append("<ul>\n" + "\n".join(f"<li>{_linha(x[2:])}</li>" for x in linhas) + "\n</ul>")
        elif len(linhas) == 1:
            fora.append(f"<p>{_linha(bloco)}</p>")
        else:
            raise ValueError(f"bloco que a página não sabe escrever: {linhas[0][:60]!r}")
    return "\n".join(fora)


def _do_css_do_site(pasta_das_fontes: str) -> str:
    """As fontes e as cores do site, do CSS dele; o tema escuro segue a preferência do aparelho."""
    css = CSS_DO_SITE.read_text(encoding="utf-8")
    fontes = [f.replace("../fontes/", pasta_das_fontes) for f in re.findall(r"@font-face\{[^}]*\}", css)]
    claro, escuro = (re.search(p, css, re.S | re.M) for p in (r"^:root\{(.*?)^\}", r'^\[data-theme="dark"\]\{(.*?)^\}'))
    if len(fontes) != 5 or not claro or not escuro:
        raise ValueError("o CSS do site mudou: confira as fontes e as cores da página")
    cores = [":root{" + claro.group(1) + "}", "@media (prefers-color-scheme:dark){:root{" + escuro.group(1) + "}}"]
    return "\n".join([*fontes, *(re.sub(r"\s*\n\s*", "", re.sub(r"/\*.*?\*/", "", c, flags=re.S)) for c in cores)])


CSS = """
*{box-sizing:border-box;margin:0;padding:0}
html{-webkit-text-size-adjust:100%;color-scheme:light dark}
body{background:var(--card);color:var(--ink);font-family:var(--sans);font-variant-numeric:tabular-nums;line-height:1.6;
  -webkit-font-smoothing:antialiased;padding-bottom:64px}
.wrap{max-width:780px;margin:0 auto;padding:0 16px}
a{color:var(--ink);text-underline-offset:3px}
:focus-visible{outline:3px solid var(--foco);outline-offset:2px}
.topo{background:var(--faixa);color:var(--faixa-texto);border-bottom:1px solid var(--cinza-borda)}
.topo :focus-visible{outline-color:var(--faixa-texto)}
.topo .wrap{display:flex;align-items:center;justify-content:space-between;min-height:60px}
.topo a{color:var(--faixa-texto);text-decoration:none;display:inline-flex;align-items:center;justify-content:center;
  min-height:44px}
.logo{font-family:var(--serif);font-weight:700;font-size:1.08rem;gap:.45em}
.ovo{display:inline-block;width:.8em;height:1em;border-radius:50% 50% 46% 46%/60% 60% 40% 40%;background:currentColor}
.idiomas{display:flex;border:1px solid var(--faixa-texto);border-radius:var(--radius)}
.idiomas a{min-width:46px;font-weight:600}
.idiomas a[aria-current]{background:var(--faixa-texto);color:var(--faixa)}
.aviso{background:var(--paper);border-bottom:1px solid var(--line);font-size:.8rem;line-height:1.35;padding:6px 0}
h1,h2{font-family:var(--serif);font-weight:600;line-height:1.25}
h1{font-size:2rem;margin:36px 0 12px}
h2{font-size:1.35rem;margin:40px 0 12px;padding-top:16px;border-top:1px solid var(--line)}
p{margin:12px 0}
p>em:only-child{color:var(--ink-2);font-size:.92rem}
ul{padding-left:20px;margin:12px 0}
li{margin:8px 0}
.resumo{background:var(--paper);border-left:4px solid var(--ink);padding:14px 18px;margin:20px 0}
.resumo p,.resumo ul{margin:0}
table{border-collapse:collapse;width:100%;font-size:.92rem;margin:16px 0}
th,td{border-bottom:1px solid var(--line);padding:9px 10px 9px 0;text-align:left;vertical-align:top}
thead th{border-bottom:2px solid var(--ink);font-weight:600}
.num{text-align:right;white-space:nowrap;padding-right:0;padding-left:10px}
footer{border-top:1px solid var(--line);margin-top:48px;padding:18px 0;color:var(--ink-2);font-size:.88rem}
footer p{margin:6px 0}
.faixa-previa{position:fixed;left:0;right:0;bottom:0;background:var(--ink);color:var(--card);text-align:center;
  font-weight:600;font-size:.9rem;line-height:1.3;padding:8px 16px}
@media (max-width:640px){
  h1{font-size:1.55rem;margin-top:26px}
  h2{font-size:1.2rem}
  .fichas,.fichas tbody,.fichas tr,.fichas td{display:block}
  .fichas thead{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
  .fichas tr{border-bottom:1px solid var(--line);padding:10px 0}
  .fichas td{border:0;padding:2px 0}
  .fichas td:first-child{font-weight:600}
  .fichas td:nth-child(n+3)::before{content:attr(data-rotulo) " ";color:var(--ink-2)}
}
@media (max-width:380px){table{font-size:.8rem}.num{padding-left:6px}}
@media print{.faixa-previa{position:static}body{padding-bottom:0}}
"""
POLITICA = "default-src 'none'; style-src 'unsafe-inline'; font-src 'self'; base-uri 'none'; form-action 'none'"
MOLDURA: dict[str, dict[str, str]] = {
    "pt": {
        "codigo": "pt-BR",
        "idioma": "Idioma",
        "inicio": "Chiocca: o site oficial",
        "aviso": "Aviso",
        "previa": "Prévia, não é o site oficial: um texto à espera de aprovação.",
        "resumo": "O que o Chiocca mostra com o que era público em {data}, e o que mudou depois.",
        "licenca": 'Dados abertos da CVM, sob a licença <a href="{odbl}">ODbL</a>. Achou um erro? '
        '<a href="{github}/issues">Abra uma Issue no GitHub</a>.',
        "fonte": 'Os números saem de <a href="{fonte}">um arquivo público</a>, com a lista das fontes, e são '
        "conferidos por testes.",
    },
    "en": {
        "codigo": "en",
        "idioma": "Language",
        "inicio": "Chiocca: the official site",
        "aviso": "Notice",
        "previa": "Preview, not the official site: a text awaiting approval.",
        "resumo": "What Chiocca shows with what was public on {data}, and what changed later.",
        "licenca": 'CVM open data, under the <a href="{odbl}">ODbL</a> license. Found an error? '
        '<a href="{github}/issues">Open an issue on GitHub</a>.',
        "fonte": 'The numbers come from <a href="{fonte}">a public file</a>, with the list of sources, and are '
        "checked by tests.",
    },
}


def pagina(n: Mapping[str, Any], citados: Mapping[str, float], lang: str, commit: str) -> str:
    """A página inteira no idioma, com o endereço dos números no commit de onde ela foi feita."""
    raiz = "" if lang == "pt" else "../"
    t = MOLDURA[lang]
    outros = "\n".join(
        f'<a href="{endereco}" lang="{MOLDURA[x]["codigo"]}" hreflang="{MOLDURA[x]["codigo"]}"{atual}>{x.upper()}</a>'
        for x, endereco, atual in (
            ("pt", raiz or "./", ' aria-current="page"' if lang == "pt" else ""),
            ("en", "./" if raiz else "en/", ' aria-current="page"' if lang == "en" else ""),
        )
    )
    rodape = "\n".join(
        f"<p>{t[k].format(odbl=ODBL, github=GITHUB, fonte=f'{GITHUB}/blob/{commit}/{NUMEROS}')}</p>"
        for k in ("licenca", "fonte")
    )
    return f"""<!DOCTYPE html>
<html lang="{t["codigo"]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<meta http-equiv="Content-Security-Policy" content="{POLITICA}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<title>{html.escape(titulo(n, lang))} · Chiocca</title>
<meta name="description" content="{html.escape(t["resumo"].format(data=dia(n["data"], lang)))}">
<style>
{_do_css_do_site(f"{raiz}fontes/")}
{CSS.strip()}
</style>
</head>
<body>
<header class="topo"><div class="wrap">
<a class="logo" href="{raiz}../" aria-label="{t["inicio"]}"><span class="ovo" aria-hidden="true"></span>Chiocca</a>
<nav class="idiomas" aria-label="{t["idioma"]}">
{outros}
</nav>
</div></header>
<div class="aviso" role="note"><div class="wrap"><strong>{t["aviso"]}:</strong> {html.escape(AVISO[lang])}</div></div>
<main class="wrap">
{html_do_texto(texto(n, citados, lang))}
</main>
<footer><div class="wrap">
{rodape}
</div></footer>
<div class="faixa-previa" role="note">{t["previa"]}</div>
</body>
</html>
"""


def escreve(n: Mapping[str, Any], citados: Mapping[str, float], pasta: Path, commit: str) -> list[str]:
    """Escreve a prévia em `pasta` e devolve os arquivos, com o caminho a partir dela. A pasta só pode ter a prévia."""
    paginas = {"index.html": pagina(n, citados, "pt", commit), "en/index.html": pagina(n, citados, "en", commit)}
    fontes = {f"fontes/{a}": FONTES / a for a in ARQUIVOS_DAS_FONTES}
    esperados = sorted([*paginas, *fontes])
    a_mais = [p for p in pasta.rglob("*") if p.is_file() and p.relative_to(pasta).as_posix() not in esperados]
    if a_mais:
        raise SystemExit(f"{pasta} tem {len(a_mais)} arquivos que não são da prévia da autópsia")
    for nome, conteudo in paginas.items():
        (pasta / nome).parent.mkdir(parents=True, exist_ok=True)
        (pasta / nome).write_text(conteudo, encoding="utf-8")
    (pasta / "fontes").mkdir(exist_ok=True)
    for nome, origem in fontes.items():
        shutil.copyfile(origem, pasta / nome)
    return esperados
