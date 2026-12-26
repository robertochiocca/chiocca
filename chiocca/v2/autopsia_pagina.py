"""O texto da autópsia da Americanas, PT e EN (decisão de Roberto de 25/12/2026): a página do site em
`/autopsia-da-americanas/`.

Tudo sai de `docs/autopsia_americanas_numeros.json` (`python -m chiocca.v2.autopsia numeros`): nenhum número é escrito à
mão aqui, salvo os quatro que só os fatos relevantes trazem (`autopsia.CITADOS`), conferidos com os documentos. O que o
texto fixo afirma tem de valer nos números: se eles mudarem e o desmentirem, a página não sai (`desmentidos`).

O texto é um Markdown simples (títulos, parágrafos, listas, tabelas, negrito, itálico e links). A rota
`/api/v1/autopsia-da-americanas` o devolve em blocos (`chiocca.v2.texto_em_blocos`), que o site desenha.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import date
from typing import Any

from chiocca import formato

NUMEROS = "docs/autopsia_americanas_numeros.json"
COMMIT_DOS_NUMEROS = "f07e94108671523c5f7db016a77798c4bf1f2825"  # o último que mudou esse arquivo: o link não muda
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

*Um alerta diz onde olhar; não é acusação.*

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
- **Acertou por outro motivo.** O pré-registro esperava que o M-score disparasse pelo lucro que não virou caixa e pela piora na qualidade dos ativos. Ele disparou principalmente pela receita e pelas contas a receber, em parte por causa da fusão.
- **Não viu a dívida.** A companhia escreveu depois que a contabilização desses financiamentos "não permitiu a correta determinação do grau de endividamento da Companhia ao longo do tempo" (fato relevante de {data_do(propaganda)}). Os sinais de fornecedores e de juro ficaram quietos, como o pré-registro do estudo 1 previa.
- **Não disse o tamanho nem o começo do problema.** A companhia, ainda como B2W, já tinha ficado em alerta {em_alerta}: um alerta que quase nunca apaga ajuda pouco.
- **Um caso não prova que o motor funciona.** No estudo 1, ele acertou {acertou["acertados"]} de {acertou["acertaveis"]} casos, e o acaso acertaria {acaso}.
"""  # noqa: E501
    return f"""# {titulo(n, lang)}

*An alert says where to look; it is not an accusation.*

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
- **It was right for another reason.** The pre-registration expected the M-score to fire because of net income that had not turned into cash and because of a decline in asset quality. It fired mainly because of revenue and receivables, partly because of the merger.
- **It did not see the debt.** The company later wrote that the accounting of these financings "did not allow the correct determination of the Company's indebtedness level over time" (material fact of {data_do(propaganda)}). The supplier and interest signals stayed quiet, as study 1's pre-registration predicted.
- **It did not say how large the problem was or when it began.** The company, then still B2W, had already been in alert {em_alerta}: an alert that almost never goes out helps little.
- **One case does not prove that the engine works.** In study 1 it got {acertou["acertados"]} of {acertou["acertaveis"]} cases right, and chance would get {acaso}.
"""  # noqa: E501
