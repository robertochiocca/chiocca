"""A página "Como funciona" do site (aprovada por Roberto em 26/12/2026), PT e EN: para quem nunca leu um balanço, com
um exemplo só, do começo ao fim, a Americanas.

Os números saem dos arquivos versionados (`numeros`): os da autópsia, o exemplo da Americanas com a data de 30/04/2022
e o resultado do estudo 1. O que o texto fixo afirma tem de valer nos números (`desmentidos`). A página não repete a
página Método: aponta para ela.

O site lê o texto, em blocos, de `web/lib/como_funciona.json`, escrito por este módulo e conferido por teste. Ele não
passa pela API: a página diz "Um alerta não prova fraude", e essa palavra não sai na API (CLAUDE.md, seção Conteúdo).

Uso: python -m chiocca.v2.como_funciona [ARQUIVO]
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from chiocca import formato
from chiocca.base import RAIZ
from chiocca.v2 import autopsia, estado, texto_em_blocos
from chiocca.v2.autopsia_pagina import COMMIT_DOS_NUMEROS, DOCUMENTO, NUMEROS, bilhoes, dia, numero

DESTINO = RAIZ / "web" / "lib" / "como_funciona.json"
EXEMPLO = "docs/exemplos/americanas_2021_em_2022-04-30_pt.json"
SITE = "https://robertochiocca.github.io/chiocca/"  # o mesmo de web/components/TextoEmBlocos.tsx
REPOSITORIO = "https://github.com/robertochiocca/chiocca/blob/"
TITULO = {"pt": "Como funciona", "en": "How it works"}
FONTE = {
    "pt": "Os números saem de arquivos versionados: [os da Americanas]({}) e [os do primeiro teste]({}).",
    "en": "The figures come from versioned files: [the ones on Americanas]({}) and [the ones of the first test]({}).",
}


def numeros() -> dict[str, Any]:
    """Os números da página, dos arquivos versionados."""
    conferencias = json.loads((RAIZ / EXEMPLO).read_text(encoding="utf-8"))["qualidade_dos_dados"]["conferencias"]
    e = estado.numeros()
    [avaliacao] = [d for d in estado.datas() if d["id"] == "avaliacao_secundaria"]
    return {
        "autopsia": json.loads(autopsia.DESTINO.read_text(encoding="utf-8")),
        "conferencias": {"quantas": len(conferencias), "sem_falha": sum(c["resultado"] == "ok" for c in conferencias)},
        "estudo_1": e["estudo_1"],
        "estudo_2": {
            "exercicios": e["estudo_2"]["exercicios"],
            "lista_lacrada_em": e["estudo_2"]["lista_lacrada_em"],
            "avaliacao_desde": avaliacao["data"],
        },
    }


def desmentidos(n: Mapping[str, Any]) -> list[str]:
    """As frases fixas do texto que os números não sustentam."""
    a, e = n["autopsia"], n["estudo_1"]
    epoca = a["sinais"]["na_epoca"]
    frases = {
        "declarou lucro, mas o dia a dia gastou dinheiro": a["contas"]["lucro"]
        > 0
        > a["contas"]["caixa_das_operacoes"],
        "o lucro virou prejuízo": a["contas_refeitas"]["3.11"]["valor"] < 0,
        "nenhuma conferência falhou": n["conferencias"]["sem_falha"] == n["conferencias"]["quantas"] > 0,
        "só a primeira pergunta acendeu": {k: s["alerta"] for k, s in epoca.items()}
        == {"mscore": True, "dpo": False, "juro": False},
        "o prazo caiu": epoca["dpo"]["valor"] < 0,
        "não está comprovado que acerte mais que o acaso": e["p_ao_acaso"] > 0.05,
        "o alerta acende muito": e["taxa_de_alerta_nao_financeiras"] > 0.4,
    }
    return [f for f, vale in frases.items() if not vale]


def texto(n: Mapping[str, Any], lang: str) -> str:
    """A página inteira no idioma, em Markdown simples (`chiocca.v2.texto_em_blocos`)."""
    if falsas := desmentidos(n):
        raise ValueError(f"os números não sustentam o texto: {falsas}")
    a, e = n["autopsia"], n["estudo_1"]
    c, epoca, limites = a["contas"], a["sinais"]["na_epoca"], a["limites"]

    def x(valor: float, casas: int = 1) -> str:
        return numero(valor, lang, casas)

    def bi(valor: float, casas: int = 1) -> str:
        return bilhoes(valor, lang, casas)

    def d(iso: str) -> str:
        return dia(iso, lang)

    entregue, refeito, na_data = d(a["dfp"]["2021"]["entregue_em"]), d(a["dfp"]["2022"]["entregue_em"]), d(a["data"])
    documento = DOCUMENTO.format(a["dfp"]["2021"]["documento"])
    comunicou = d(a["avisos"]["1049072"]["data"])
    tamanho = bi(autopsia.CITADOS["inconsistencias"] * 1e9, 0)
    prejuizo = bi(-a["contas_refeitas"]["3.11"]["valor"], 2)
    quantas = n["conferencias"]["quantas"]
    acertou, podia, acaso = e["acertados"], e["acertaveis"], x(e["esperado_ao_acaso"])
    taxa = formato.pct(e["taxa_de_alerta_nao_financeiras"], lang)
    lacrada, desde = d(n["estudo_2"]["lista_lacrada_em"]), d(n["estudo_2"]["avaliacao_desde"])
    ano_a, ano_b = n["estudo_2"]["exercicios"]
    mscore, corte = x(epoca["mscore"]["valor"], 2), x(limites["mscore"], 2)
    prazo, salto = x(-epoca["dpo"]["valor"]), x(limites["dpo"])
    juro, teto = x(epoca["juro"]["valor"]), x(limites["juro"], 0)

    if lang == "pt":
        return f"""# {TITULO["pt"]}

*Para quem nunca leu um balanço. Um exemplo só, do começo ao fim: a Americanas.*

> **Em resumo**
>
> - O Chiocca lê as contas que as companhias entregam à CVM, o órgão que fiscaliza o mercado de ações.
> - Ele faz três perguntas a essas contas. Quando uma resposta passa do limite, acende um alerta.
> - O alerta diz onde olhar. Um alerta não prova fraude.

## 1. A companhia entrega o balanço

Toda companhia com ações na bolsa conta, todo ano, quanto vendeu, quanto ganhou, o que tem e o que deve. Essas contas vão para a CVM, e qualquer pessoa pode ler. A Americanas entregou as contas de 2021 em {entregue} ([o documento na CVM]({documento})). Nelas, a companhia declarou:

| O que a companhia declarou | Em 2021 |
| --- | ---: |
| Quanto vendeu *(receita)* | {bi(c["receita"])} |
| Quanto sobrou, depois de todos os gastos *(lucro líquido)* | {bi(c["lucro"], 2)} |
| Quanto dinheiro o dia a dia deixou *(caixa das operações)* | {bi(c["caixa_das_operacoes"], 2)} |
| Quanto devia a quem vende para ela *(fornecedores)* | {bi(c["fornecedores"])} |
| Quanto devia em empréstimos *(dívida)* | {bi(c["divida"])} |

Lucro e dinheiro são coisas diferentes. Naquele ano, a companhia declarou lucro, mas o dia a dia gastou mais dinheiro do que trouxe.

## 2. O Chiocca guarda o número como era naquele dia

As companhias às vezes refazem contas antigas. Em {refeito}, a Americanas refez as de 2021, e o lucro de {bi(c["lucro"], 2)} virou prejuízo de {prejuizo}. Quem olha hoje vê o número novo.

Por isso o Chiocca guarda cada entrega com a data dela. Para olhar um dia do passado, ele usa só o que já era público naquele dia. No nosso exemplo, o dia é {na_data}, e o prejuízo ainda não era público. O que veio depois fica separado, para não parecer adivinhação.

## 3. Ele confere se as contas fecham

Num balanço, o que a companhia tem precisa ser igual ao que ela deve mais o que é dos donos. O dinheiro do começo do ano, mais o que entrou, menos o que saiu, precisa dar o dinheiro do fim. É como conferir um extrato. No documento da Americanas, o Chiocca fez {quantas} conferências, e nenhuma falhou.

Conta que fecha não é número certo: só mostra que os números combinam entre si. A própria companhia refez depois essas contas, que fechavam.

## 4. Ele faz três perguntas

| A pergunta | O que ela procura |
| --- | --- |
| As contas deste ano lembram as de empresas que manipularam o lucro? *(M-score de Beneish)* | Oito medidas juntas, entre elas o salto das vendas e dos valores a receber e a queda da margem |
| A companhia passou a demorar muito mais para pagar quem vende para ela? *(prazo dos fornecedores, DPO)* | Dívida que cresce dentro da conta dos fornecedores |
| Ela paga juros altos demais para a dívida que mostra? *(juro implícito)* | Dívida que ficou fora da conta de empréstimos |

Cada pergunta tem um limite, e a regra dele foi escrita antes de olhar os dados.

## 5. O que deu em cada pergunta

Estas são as respostas em {na_data}, com as contas de 2021. Ninguém recebeu este alerta na época: a conta foi feita em 2026, com o caso já conhecido.

| A pergunta | O que deu | O alerta acende quando | Acendeu? |
| --- | --- | --- | --- |
| Lembra empresas que manipularam o lucro? *(M-score)* | {mscore} | passa de {corte} | **Sim** |
| Demora muito mais para pagar? *(DPO)* | o prazo caiu {prazo} dias | o prazo sobe {salto} dias ou mais | Não |
| Paga juros altos demais? *(juro implícito)* | {juro} pontos acima do CDI, o juro de referência | passa de {teto} pontos acima | Não |

**Um alerta pode ter explicação legítima.** Aqui havia uma, já pública: em 2021, a companhia recebeu as operações da Lojas Americanas. Parte do salto das vendas e dos valores a receber vem dessa união. Crescer depressa também empurra essa conta para cima. As outras duas perguntas têm explicações comuns. No prazo, a força para negociar e a troca do que se compra. Nos juros, a dívida cara, o câmbio e os aluguéis.

**E depois?** Em {comunicou}, a companhia comunicou "inconsistências em lançamentos contábeis" de cerca de {tamanho}, na conta dos fornecedores. Com as contas de 2021, as duas perguntas que olham fornecedores e dívida não tinham acendido. O caso inteiro, com o que o Chiocca viu e o que não viu, está em [A autópsia da Americanas]({SITE}autopsia-da-americanas/).

## 6. Quanto ele acerta hoje

No primeiro teste, o Chiocca acertou {acertou} dos {podia} casos que podia acertar. Um sorteio com a mesma quantidade de alertas acertaria, em média, {acaso}. Ou seja: não está comprovado que ele acerte mais que o acaso. E o alerta acende muito: em {taxa} das contas anuais avaliadas, sem contar bancos, seguradoras e outras financeiras.

Por isso, um alerta não prova fraude. Ele é um convite para abrir o documento e olhar. Um teste novo já está travado: os alertas das contas de {ano_a} e {ano_b} foram lacrados em {lacrada} e serão conferidos a partir de {desde}.

Como os testes foram feitos está em [Método]({SITE}metodo/). O que está comprovado e o que não está, em [Estado do Chiocca]({SITE}estado-do-chiocca/).
"""  # noqa: E501
    return f"""# {TITULO["en"]}

*For anyone who has never read a balance sheet. One example only, from beginning to end: Americanas.*

> **In short**
>
> - Chiocca reads the accounts that companies file with the CVM, the body that oversees Brazil's stock market.
> - It asks these accounts three questions. When an answer goes past the limit, an alert goes on.
> - The alert says where to look. An alert does not prove fraud.

## 1. The company files its accounts

Every company with shares on the stock exchange says, every year, how much it sold, how much it earned, what it has and what it owes. These accounts go to the CVM, and anyone can read them. Americanas filed its 2021 accounts on {entregue} ([the document at the CVM]({documento})). In them, the company reported:

| What the company reported | In 2021 |
| --- | ---: |
| How much it sold *(revenue)* | {bi(c["receita"])} |
| How much was left after all expenses *(net income)* | {bi(c["lucro"], 2)} |
| How much cash the daily business left *(cash from operations)* | {bi(c["caixa_das_operacoes"], 2)} |
| How much it owed to those who sell to it *(suppliers)* | {bi(c["fornecedores"])} |
| How much it owed in loans *(debt)* | {bi(c["divida"])} |

Earnings and cash are different things. That year, the company reported earnings, but the daily business used more cash than it brought in.

## 2. Chiocca keeps the number as it was on that day

Companies sometimes restate old accounts. On {refeito}, Americanas restated those of 2021, and the net income of {bi(c["lucro"], 2)} became a loss of {prejuizo}. Anyone who looks today sees the new number.

That is why Chiocca keeps each filing with its date. To look at a day in the past, it uses only what was already public on that day. In our example, the day is {na_data}, and the loss was not public yet. What came later is kept apart, so that it does not look like a prediction.

## 3. It checks whether the accounts add up

In a balance sheet, what the company has must equal what it owes plus what belongs to the owners. The cash at the start of the year, plus what came in, minus what went out, must give the cash at the end. It is like checking a bank statement. In the Americanas document, Chiocca made {quantas} checks, and none failed.

Accounts that add up are not the same as right numbers: they only show that the numbers agree with each other. The company itself later restated these accounts, which added up.

## 4. It asks three questions

| The question | What it looks for |
| --- | --- |
| Do this year's accounts look like those of companies that manipulated earnings? *(Beneish M-score)* | Eight measures together, among them a jump in sales and in amounts to be received and a fall in the margin |
| Did the company start taking much longer to pay those who sell to it? *(supplier payment period, DPO)* | Debt that grows inside the suppliers account |
| Does it pay too much interest for the debt it shows? *(implied interest rate)* | Debt left outside the loans account |

Each question has a limit, and its rule was written before looking at the data.

## 5. What each question gave

These are the answers on {na_data}, with the 2021 accounts. Nobody received this alert at the time: the calculation was made in 2026, with the case already known.

| The question | What it gave | The alert goes on when | Did it go on? |
| --- | --- | --- | --- |
| Looks like companies that manipulated earnings? *(M-score)* | {mscore} | it goes above {corte} | **Yes** |
| Takes much longer to pay? *(DPO)* | the period fell by {prazo} days | the period rises by {salto} days or more | No |
| Pays too much interest? *(implied interest rate)* | {juro} points above the CDI, the reference rate | it goes more than {teto} points above | No |

**An alert can have a legitimate explanation.** Here there was one, already public: in 2021, the company received the operations of Lojas Americanas. Part of the jump in sales and in the amounts to be received comes from that union. Growing fast also pushes this result up. The other two questions have common explanations. For the payment period, bargaining power and a change in what is bought. For the interest, expensive debt, exchange rates and leases.

**And then?** On {comunicou}, the company announced "inconsistencies" in accounting entries of about {tamanho}, in the suppliers account. With the 2021 accounts, the two questions that look at suppliers and debt had not gone on. The whole case, with what Chiocca saw and what it did not see, is in [The Americanas autopsy]({SITE}autopsia-da-americanas/).

## 6. How often it is right today

In the first test, Chiocca caught {acertou} of the {podia} cases it could catch. A random draw with the same number of alerts would catch, on average, {acaso}. In other words: it is not proven that it does better than chance. And the alert goes on often: in {taxa} of the yearly accounts evaluated, leaving out banks, insurers and other financial companies.

So an alert does not prove fraud. It is an invitation to open the document and look. A new test is already locked: the alerts on the {ano_a} and {ano_b} accounts were sealed on {lacrada} and will be checked from {desde}.

How the tests were made is in [Method]({SITE}metodo/). What is proven and what is not is in [State of Chiocca]({SITE}estado-do-chiocca/).
"""  # noqa: E501


def conteudo(n: Mapping[str, Any]) -> dict[str, Any]:
    """O que o site lê: o texto e a linha da fonte, em blocos, nas duas línguas."""
    enderecos = (f"{REPOSITORIO}{COMMIT_DOS_NUMEROS}/{NUMEROS}", f"{REPOSITORIO}main/docs/resultados_numeros.json")
    return {
        "texto": {lang: texto_em_blocos.blocos(texto(n, lang)) for lang in TITULO},
        "fonte": {lang: texto_em_blocos.blocos(FONTE[lang].format(*enderecos)) for lang in TITULO},
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n", 1)[0])
    ap.add_argument("arquivo", type=Path, nargs="?", default=DESTINO, help="o arquivo que o site lê")
    arquivo = ap.parse_args(argv).arquivo
    arquivo.write_text(json.dumps(conteudo(numeros()), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(arquivo)
    return 0


if __name__ == "__main__":
    sys.exit(main())
