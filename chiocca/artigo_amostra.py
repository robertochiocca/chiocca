"""A página com as tabelas da amostra, para o artigo (pedido de Roberto de 31/12/2026, item 5), em PT e EN.

Tudo sai de `RESULTADO`, gravado pelo programa do laboratório: aqui só se escrevem as tabelas e as porcentagens. É só
descrição. A página fica fora do README, do site e da API, e não cita companhia (teste).

Uso: `python -m chiocca.artigo_amostra --documentos` (grava as duas páginas)
"""

from __future__ import annotations

import json
import sys
from collections.abc import Iterable, Sequence
from pathlib import Path
from typing import Any

from chiocca.base import RAIZ
from chiocca.formato import data, decimal, inteiro, pct
from chiocca.v2.dados_novos import MENOS_DE_5, OCULTO

RESULTADO = RAIZ / "docs" / "laboratorio" / "amostra-do-artigo-v1.json"
PAGINAS = {"pt": "docs/artigo-amostra.md", "en": "docs/en/article-sample.md"}
PAISES = ("brasil", "eua")
DE_FORA = {"brasil": ("sem_versao", "sem_receita", "nenhum_sinal"),
           "eua": ("sem_versao", "financeira", "spac", "sem_receita", "nenhum_sinal")}  # fmt: skip
QUARTIS = ("q1", "mediana", "q3")
MAIS = 3  # quantos setores e quantas contas a leitura do fim cita

TITULOS = {
    "pt": {
        "brasil_ano": "Tabela 1. Brasil: quem entra e quem fica de fora, por exercício",
        "brasil_setor": "Tabela 2. Brasil: quem entra e quem fica de fora, por setor",
        "brasil_tamanho_ano": "Tabela 3. Brasil: o tamanho e a dívida, por exercício",
        "brasil_tamanho_setor": "Tabela 4. Brasil: o tamanho e a dívida, por setor",
        "eua_ano": "Tabela 5. EUA: quem entra e quem fica de fora, por exercício",
        "eua_setor": "Tabela 6. EUA: quem entra e quem fica de fora, por setor",
        "eua_tamanho_ano": "Tabela 7. EUA: o tamanho e a dívida, por exercício",
        "eua_tamanho_setor": "Tabela 8. EUA: o tamanho e a dívida, por setor",
        "contas": "Tabela 9. As contas que faltam e as que vêm com zero",
        "setores": "Tabela 10. O que entra em cada setor",
        "diferenca": "6. O que as tabelas mostram sobre a diferença entre os dois países",
    },
    "en": {
        "brasil_ano": "Table 1. Brazil: who is in and who is left out, by fiscal year",
        "brasil_setor": "Table 2. Brazil: who is in and who is left out, by sector",
        "brasil_tamanho_ano": "Table 3. Brazil: size and debt, by fiscal year",
        "brasil_tamanho_setor": "Table 4. Brazil: size and debt, by sector",
        "eua_ano": "Table 5. US: who is in and who is left out, by fiscal year",
        "eua_setor": "Table 6. US: who is in and who is left out, by sector",
        "eua_tamanho_ano": "Table 7. US: size and debt, by fiscal year",
        "eua_tamanho_setor": "Table 8. US: size and debt, by sector",
        "contas": "Table 9. The accounts that are missing and those that come as zero",
        "setores": "Table 10. What goes into each sector",
        "diferenca": "6. What the tables show about the difference between the two countries",
    },
}
ESCONDIDO = {
    "pt": {MENOS_DE_5: "menos de 5", OCULTO: "oculto"},
    "en": {MENOS_DE_5: "fewer than 5", OCULTO: "hidden"},
}
COLUNAS = {
    "pt": {
        "exercicio": "Exercício", "setor": "Setor", "todas": "Todas", "entra": "Entram", "companhias": "Companhias",
        "sem_versao": "Sem versão", "financeira": "Financeira", "spac": "SPAC", "sem_receita": "Sem receita",
        "nenhum_sinal": "Nenhum sinal", "total": "Total", "em_servicos": "em Serviços",
        "empresa_anos": "Empresa-anos", "ativo": "Ativo", "alavancagem": "Dívida", "q1": "1º quartil",
        "mediana": "mediana", "q3": "3º quartil", "conta": "Conta", "usada": "Usada em", "falta_brasil": "Brasil: falta",
        "zero_brasil": "Brasil: zero", "falta_eua": "EUA: falta", "zero_eua": "EUA: zero",
        "cvm": "Brasil: nomes da CVM", "sic": "EUA: códigos SIC",
    },
    "en": {
        "exercicio": "Fiscal year", "setor": "Sector", "todas": "All", "entra": "In", "companhias": "Companies",
        "sem_versao": "No version", "financeira": "Financial", "spac": "SPAC", "sem_receita": "No revenue",
        "nenhum_sinal": "No signal", "total": "Total", "em_servicos": "in Services",
        "empresa_anos": "Company-years", "ativo": "Assets", "alavancagem": "Debt", "q1": "1st quartile",
        "mediana": "median", "q3": "3rd quartile", "conta": "Account", "usada": "Used in",
        "falta_brasil": "Brazil: missing", "zero_brasil": "Brazil: zero", "falta_eua": "US: missing",
        "zero_eua": "US: zero", "cvm": "Brazil: CVM names", "sic": "US: SIC codes",
    },
}  # fmt: skip
SETORES = {
    "pt": {
        "agricultura_pesca_e_florestas": "Agricultura, pesca e florestas",
        "mineracao": "Mineração",
        "petroleo_e_gas": "Petróleo e gás",
        "construcao": "Construção",
        "alimentos_bebidas_e_roupas": "Alimentos, bebidas, fumo e roupas",
        "remedios_e_higiene": "Remédios e higiene",
        "quimica_e_borracha": "Química e borracha",
        "maquinas_metais_e_outras_industrias": "Máquinas, metais e outras indústrias",
        "energia_agua_e_gas": "Energia elétrica, água e gás",
        "transporte": "Transporte",
        "telecomunicacoes": "Telecomunicações",
        "comercio": "Comércio",
        "servicos": "Serviços",
        "bancos_seguros_e_credito": "Bancos, seguros e crédito",
        "securitizadoras_e_bolsas": "Securitizadoras e bolsas",
        "sem_setor": "Sem setor",
    },
    "en": {
        "agricultura_pesca_e_florestas": "Agriculture, fishing and forestry",
        "mineracao": "Mining",
        "petroleo_e_gas": "Oil and gas",
        "construcao": "Construction",
        "alimentos_bebidas_e_roupas": "Food, beverages, tobacco and clothing",
        "remedios_e_higiene": "Drugs and personal care",
        "quimica_e_borracha": "Chemicals and rubber",
        "maquinas_metais_e_outras_industrias": "Machinery, metals and other manufacturing",
        "energia_agua_e_gas": "Electricity, water and gas",
        "transporte": "Transportation",
        "telecomunicacoes": "Telecommunications",
        "comercio": "Wholesale and retail trade",
        "servicos": "Services",
        "bancos_seguros_e_credito": "Banks, insurance and credit",
        "securitizadoras_e_bolsas": "Securitization companies and exchanges",
        "sem_setor": "No sector",
    },
}
CONTAS = {
    "pt": {
        "ativo_total": "Ativo total",
        "receita_liquida": "Receita",
        "contas_a_receber": "Contas a receber",
        "estoques": "Estoques",
        "ativo_circulante": "Ativo circulante",
        "imobilizado": "Imobilizado",
        "fornecedores": "Fornecedores",
        "passivo_circulante": "Passivo circulante",
        "emprestimos_cp": "Dívida de curto prazo",
        "emprestimos_lp": "Dívida de longo prazo",
        "custo_vendas": "Custo das vendas",
        "resultado_bruto": "Resultado bruto",
        "despesas_vendas_e_administrativas": "Despesas de vendas e administrativas",
        "depreciacao": "Depreciação",
        "despesas_financeiras": "Despesas financeiras (juros)",
        "lucro_operacoes_continuadas": "Lucro das operações continuadas",
        "lucro_liquido": "Lucro líquido",
        "caixa_operacional": "Caixa das operações",
        "patrimonio_liquido": "Patrimônio líquido",
        "passivo_total": "Passivo total",
        "caixa_equivalentes": "Caixa e equivalentes",
        "aplicacoes_financeiras": "Aplicações financeiras",
        "receitas_financeiras": "Receitas financeiras",
    },
    "en": {
        "ativo_total": "Total assets",
        "receita_liquida": "Revenue",
        "contas_a_receber": "Receivables",
        "estoques": "Inventories",
        "ativo_circulante": "Current assets",
        "imobilizado": "Property, plant and equipment",
        "fornecedores": "Payables to suppliers",
        "passivo_circulante": "Current liabilities",
        "emprestimos_cp": "Short-term debt",
        "emprestimos_lp": "Long-term debt",
        "custo_vendas": "Cost of sales",
        "resultado_bruto": "Gross profit",
        "despesas_vendas_e_administrativas": "Selling and administrative expenses",
        "depreciacao": "Depreciation",
        "despesas_financeiras": "Financial expenses (interest)",
        "lucro_operacoes_continuadas": "Profit from continuing operations",
        "lucro_liquido": "Net profit",
        "caixa_operacional": "Cash from operations",
        "patrimonio_liquido": "Equity",
        "passivo_total": "Total liabilities",
        "caixa_equivalentes": "Cash and equivalents",
        "aplicacoes_financeiras": "Financial investments",
        "receitas_financeiras": "Financial income",
    },
}
USOS = {
    "pt": {"mscore": "M-score", "prazo_dos_fornecedores": "prazo", "juro": "juro", "lucro_sem_caixa": "lucro sem caixa",
           "divida": "dívida", "indice": "índice"},
    "en": {"mscore": "M-score", "prazo_dos_fornecedores": "payment days", "juro": "interest",
           "lucro_sem_caixa": "profit without cash", "divida": "debt", "indice": "index"},
}  # fmt: skip

CABECA = {
    "pt": """# As tabelas da amostra, para o artigo

> **Só descrição.** Estas tabelas dizem quem entra nos estudos do Chiocca e quem fica de fora. Nada aqui é cruzado com correção, caso, alerta ou índice. Foram feitas em {feito}, a pedido de Roberto (mensagem de 31/12/2026), com os dados que os estudos já usaram. Nenhuma companhia é citada. A página acompanha o [esqueleto do artigo](artigo-esqueleto.md) e, como ele, fica fora do README, do site e da API. Em inglês: [as mesmas tabelas](en/article-sample.md).

## 1. Como ler

- **Empresa-ano:** uma companhia em um exercício. Quem tem dez exercícios conta dez vezes.
- **Entra** a empresa-ano em que dá para calcular pelo menos um sinal do motor v1.
- **Fica de fora** a que cai num destes motivos. Vale o primeiro da lista:
  - **sem versão:** os dados não têm uma versão da demonstração entregue até a data de corte, o último dia do quarto mês depois do fim do exercício;
  - **financeira,** só nos EUA: bancos, seguradoras e parecidas, pelo código de setor (SIC) de 6000 a 6999, fora o 6770. No Brasil elas entram: as que usam o plano de contas dos bancos ou das seguradoras, com um sinal só; as outras do setor, como não financeiras;
  - **SPAC,** só nos EUA, pelo código 6770: companhia sem negócio, criada para comprar outra;
  - **sem receita:** a receita não aparece ou é zero, como nas holdings e nas que ainda não começaram a operar;
  - **nenhum sinal:** faltam contas para todos os sinais.
- **Tamanho:** o ativo total, em milhões de reais ou de dólares, sem trocar a moeda e sem descontar a inflação. Os valores dos dois países não se comparam direto.
- **Dívida:** a alavancagem dos estudos, isto é, a parte do ativo que é paga com dinheiro dos outros. No Brasil, é o ativo total menos o patrimônio líquido, dividido pelo ativo total. Nos EUA, é o passivo total dividido pelo ativo total. Ela passa de 100% quando a companhia deve mais do que tem.
- **Mediana:** metade fica abaixo dela. **1º quartil:** um quarto fica abaixo. **3º quartil:** três quartos ficam abaixo.
- **Números pequenos:** de 1 a 4 sai “menos de 5”. “Oculto” é um número de 5 ou mais que vem de menos de 5 companhias, ou que deixaria achar outro pela conta.""",
    "en": """# The tables of the sample, for the article

> **Description only.** These tables say who is in Chiocca's studies and who is left out. Nothing here is crossed with a correction, a case, an alert or an index. They were made on {feito}, at Roberto's request (message of 2026-12-31), with the data the studies had already used. No company is named. The page goes with [the outline of the article](article-outline.md) and, like it, stays out of the README, the site and the API. In Portuguese: [the same tables](../artigo-amostra.md).

## 1. How to read

- **Company-year:** one company in one fiscal year. A company with ten fiscal years counts ten times.
- **In:** the company-year in which at least one signal of engine v1 can be computed.
- **Left out:** the one that falls under one of these reasons. The first on the list counts:
  - **no version:** the data have no version of the statements filed by the cutoff, the last day of the fourth month after the fiscal year end;
  - **financial,** only in the US: banks, insurers and the like, by the sector code (SIC) from 6000 to 6999, except 6770. In Brazil they are in: those that use the chart of accounts of banks or insurers, with a single signal; the others of the sector, as non-financial ones;
  - **SPAC,** only in the US, by code 6770: a company with no business, set up to buy another one;
  - **no revenue:** revenue is absent or zero, as in holdings and in companies that have not started to operate;
  - **no signal:** accounts are missing for every signal.
- **Size:** total assets, in millions of reais or of dollars, with no currency conversion and no adjustment for inflation. The amounts of the two countries cannot be compared directly.
- **Debt:** the leverage of the studies, that is, the part of the assets paid for with other people's money. In Brazil, it is total assets minus equity, divided by total assets. In the US, it is total liabilities divided by total assets. It goes above 100% when the company owes more than it has.
- **Median:** half are below it. **1st quartile:** a quarter are below it. **3rd quartile:** three quarters are below it.
- **Small numbers:** from 1 to 4 it says “fewer than 5”. “Hidden” is a number of 5 or more that comes from fewer than 5 companies, or that would let another one be worked out.""",
}
PAIS = {
    "pt": {
        "brasil": "## 2. O Brasil, de 2010 a 2023",
        "eua": "## 3. Os EUA, de 2011 a 2024",
        "resumo": "De {todas} empresa-anos, entram {entra} ({parte}), de {companhias} companhias.",
        "setor_brasil": "O setor é o que a companhia informou à CVM, e a holding vai para o das companhias dela. Quem mudou de setor conta como companhia em cada um: por isso, a soma passa do total.",
        "setor_eua": "O setor vem do código SIC, que está no próprio documento. Por isso, as sem versão ficam sem setor. Quem mudou de setor conta como companhia em cada um: por isso, a soma passa do total.",
        "nota_brasil": "A amostra do [estudo 1](resultados.md), de {amostra} empresa-anos, soma as que entram e as sem nenhum sinal.",
        "nota_eua": "As sem nenhum sinal são as que o motor v1 não avalia. O v2, que tem outros sinais, avaliou quase todas elas ([resultado dos EUA](eua-resultado.md)).",
        "somados": "Entram menos de 5 companhias sem setor: elas foram somadas a Serviços.",
        "tamanho_ano_brasil": "Só as não financeiras que entram, porque o balanço de um banco é outro. O ativo está em milhões de reais.",
        "tamanho_ano_eua": "Só as que entram. O ativo está em milhões de dólares.",
        "tamanho_setor_brasil": "Todas as que entram. O ativo está em milhões de reais.",
        "tamanho_setor_eua": "As mesmas da tabela anterior. O ativo está em milhões de dólares.",
        "sem_o_numero": "Ficam fora dos quartis por faltar o número: o ativo total em {ativo} e a dívida em {alavancagem}.",
    },
    "en": {
        "brasil": "## 2. Brazil, from 2010 to 2023",
        "eua": "## 3. The US, from 2011 to 2024",
        "resumo": "Of {todas} company-years, {entra} are in ({parte}), from {companhias} companies.",
        "setor_brasil": "The sector is the one the company reported to the CVM, and a holding goes to that of its companies. A company that changed sector counts as a company in each one: that is why the sum is above the total.",
        "setor_eua": "The sector comes from the SIC code, which is in the filing itself. That is why those with no version have no sector. A company that changed sector counts as a company in each one: that is why the sum is above the total.",
        "nota_brasil": "The sample of [study 1](results.md), of {amostra} company-years, adds up those that are in and those with no signal.",
        "nota_eua": "Those with no signal are the ones engine v1 does not evaluate. Engine v2, which has other signals, evaluated almost all of them ([US result](us-results.md)).",
        "somados": "Fewer than 5 companies with no sector are in: they were added to Services.",
        "tamanho_ano_brasil": "Only the non-financial ones that are in, because a bank's balance sheet is another thing. Assets are in millions of reais.",
        "tamanho_ano_eua": "Only those that are in. Assets are in millions of dollars.",
        "tamanho_setor_brasil": "All that are in. Assets are in millions of reais.",
        "tamanho_setor_eua": "The same as in the previous table. Assets are in millions of dollars.",
        "sem_o_numero": "Left out of the quartiles because the number is missing: total assets in {ativo}, and debt in {alavancagem}.",
    },
}
DAS_CONTAS = {
    "pt": """## 4. As contas que faltam

Aqui a base é outra: são as não financeiras com receita, entrem ou não, porque a falta de contas é um dos motivos para ficar de fora. São {brasil} empresa-anos no Brasil, sem as que usam o plano de contas dos bancos ou das seguradoras, e {eua} nos EUA.

- **Falta:** a conta não está no documento no exercício ou, quando os sinais a usam nos dois anos, no ano anterior.
- **Zero:** a conta está lá, mas vale zero em pelo menos um desses anos.
- **Sem o ano anterior no documento:** {sem_brasil} no Brasil e {sem_eua} nos EUA. Nessas, falta toda conta que os sinais usam nos dois anos.
- **Usada em:** M-score; prazo (os dias para pagar os fornecedores); juro (o juro implícito); lucro sem caixa; dívida (a alavancagem); e índice (os índices do laboratório). O traço marca a conta que o estudo do país não usa.""",
    "en": """## 4. The accounts that are missing

The base here is another one: these are the non-financial companies with revenue, whether they are in or not, because missing accounts are one of the reasons for being left out. They are {brasil} company-years in Brazil, without those that use the chart of accounts of banks or insurers, and {eua} in the US.

- **Missing:** the account is not in the filing in the fiscal year or, when the signals use it in both years, in the previous year.
- **Zero:** the account is there, but it is zero in at least one of those years.
- **No previous year in the filing:** {sem_brasil} in Brazil and {sem_eua} in the US. In these, every account the signals use in both years is missing.
- **Used in:** M-score; payment days (the days to pay suppliers); interest (the implied interest); profit without cash; debt (the leverage); and index (the laboratory's indexes). The dash marks the account that the country's study does not use.""",
}
DAS_FINANCEIRAS = {
    "pt": "O sinal das financeiras do Brasil usa duas linhas da demonstração de resultado. Nas {base} empresa-anos delas, as outras receitas operacionais faltam em {outras}, e o resultado antes dos tributos, em {antes}.",
    "en": "The signal of Brazil's financial companies uses two lines of the income statement. In their {base} company-years, other operating income is missing in {outras}, and profit before taxes, in {antes}.",
}
DE_ONDE_VEM = {
    "pt": """## 5. Os setores, e de onde vêm os números

Os grupos têm o mesmo nome nos dois países, para a comparação ser possível, mas ela é aproximada: o material de construção, por exemplo, fica em construção no Brasil e em máquinas, metais e outras indústrias nos EUA. Eles foram feitos para esta página, e nenhum teste os usa.""",
    "en": """## 5. The sectors, and where the numbers come from

The groups have the same name in both countries, so that they can be compared, but the comparison is approximate: building materials, for instance, are under construction in Brazil and under machinery, metals and other manufacturing in the US. The groups were made for this page, and no test uses them.""",
}
AS_FONTES = {
    "pt": """- **Os números:** todos saem do [resultado gravado](laboratorio/amostra-do-artigo-v1.json), com o commit `{commit}`. O comando é `{comando}`.
- **Os arquivos lidos** são os que os estudos já usaram: o SHA-256 de cada um está no resultado e é o da cópia guardada.
- **A conferência:** a dívida de cada empresa-ano foi refeita a partir das contas e saiu igual à dos estudos.
- **As tabelas por companhia** ficam só no repositório privado do projeto.""",
    "en": """- **The numbers:** they all come from the [recorded result](../laboratorio/amostra-do-artigo-v1.json), with commit `{commit}`. The command is `{comando}`.
- **The files read** are the ones the studies had already used: the SHA-256 of each one is in the result and is that of the stored copy.
- **The check:** the debt of each company-year was computed again from the accounts and came out equal to that of the studies.
- **The tables by company** stay only in the project's private repository.""",
}
DIFERENCA = {
    "pt": """- **Quem entra:** são {entra_eua} empresa-anos nos EUA, de {companhias_eua} companhias, e {entra_brasil} no Brasil, de {companhias_brasil}. Mas entram {parte_eua} das empresa-anos dos EUA e {parte_brasil} das do Brasil. O estudo dos EUA tira as financeiras e as SPACs ({tiradas}), e em {nenhum_eua} não dá para calcular nenhum sinal, contra {nenhum_brasil} no Brasil.
- **Setores,** pela parte das que entram: no Brasil pesam mais {pesam_no_brasil}; nos EUA, {pesam_nos_eua}. A comparação é aproximada (seção 5).
- **Tamanho:** as não financeiras dos EUA são mais desiguais. O ativo do 3º quartil é {vezes_eua} vezes o do 1º; no Brasil, {vezes_brasil} vezes.
- **Dívida:** na mediana das não financeiras, ela é {divida_brasil} do ativo no Brasil e {divida_eua} nos EUA.
- **Contas que faltam:** é a diferença mais clara. No Brasil, o formulário da CVM tem linhas fixas: uma conta só falta bastante, {falta_no_brasil}, mas muitas vêm com zero. Nos EUA, cada companhia escolhe as etiquetas dos números, e as contas que mais faltam são {faltam_nos_eua}.
- **O que as tabelas não dizem:** se essas diferenças mudam o resultado dos sinais. E a mesma situação pode aparecer como zero no Brasil e como conta que falta nos EUA: uma companhia sem dívida, por exemplo.""",
    "en": """- **Who is in:** there are {entra_eua} company-years in the US, from {companhias_eua} companies, and {entra_brasil} in Brazil, from {companhias_brasil}. But {parte_eua} of the US company-years are in, and {parte_brasil} of those of Brazil. The US study takes out the financial companies and the SPACs ({tiradas}), and in {nenhum_eua} no signal can be computed, against {nenhum_brasil} in Brazil.
- **Sectors,** by the share of those that are in: what weighs more in Brazil is {pesam_no_brasil}; in the US, {pesam_nos_eua}. The comparison is approximate (section 5).
- **Size:** the non-financial companies of the US are more unequal. The assets at the 3rd quartile are {vezes_eua} times those at the 1st; in Brazil, {vezes_brasil} times.
- **Debt:** at the median of the non-financial companies, it is {divida_brasil} of the assets in Brazil and {divida_eua} in the US.
- **Missing accounts:** this is the clearest difference. In Brazil, the CVM's form has fixed lines: only one account is often missing, {falta_no_brasil}, but many come as zero. In the US, each company chooses the tags of its numbers, and the accounts most often missing are {faltam_nos_eua}.
- **What the tables do not say:** whether these differences change the result of the signals. And the same situation can show up as zero in Brazil and as a missing account in the US: a company with no debt, for example.""",
}
CONTRA = {"pt": "{nome} ({aqui} contra {la}{onde})", "en": "{nome} ({aqui} against {la}{onde})"}
NO_OUTRO = {"pt": {"brasil": " no Brasil", "eua": " nos EUA"}, "en": {"brasil": " in Brazil", "eua": " in the US"}}
E = {"pt": "e", "en": "and"}
SEM_CODIGO = {"pt": "sem código, ou com outro código", "en": "no code, or another code"}


def _numero(v: int | str | None, lang: str) -> str:
    return "—" if v is None else ESCONDIDO[lang][v] if isinstance(v, str) else inteiro(v, lang)


def _com_a_parte(v: int | str | None, base: int, lang: str) -> str:
    """O número e a parte dele na base; o escondido e o zero, sozinhos. A parte que sairia 0,0% sai como <0,1%."""
    if not isinstance(v, int) or not v:
        return _numero(v, lang)
    parte = pct(v / base, lang)
    return f"{_numero(v, lang)} ({f'<{pct(0.001, lang)}' if parte == pct(0, lang) else parte})"


def _tabela(cabecas: Sequence[str], linhas: Iterable[Sequence[str]], de_texto: int = 1, total: bool = False) -> str:
    """Uma tabela; `de_texto` são as primeiras colunas, à esquerda, e `total` põe a última linha em negrito."""
    corpo = [list(x) for x in linhas]
    if total:
        corpo[-1] = [f"**{x}**" for x in corpo[-1]]
    traco = ["---"] * de_texto + ["---:"] * (len(cabecas) - de_texto)
    return "\n".join("| " + " | ".join(x) + " |" for x in (cabecas, traco, *corpo))


def _em_lista(itens: Sequence[str], lang: str) -> str:
    return f"{', '.join(itens[:-1])} {E[lang]} {itens[-1]}"


def _minuscula(nome: str) -> str:
    return nome[0].lower() + nome[1:]


def _quem_entra(r: dict[str, Any], pais: str, lang: str) -> tuple[str, str]:
    c, motivos, total = COLUNAS[lang], DE_FORA[pais], r["total"]
    por_ano = _tabela(
        [c[k] for k in ("exercicio", "todas", "entra", *motivos)],
        [
            *(
                [str(x["exercicio"]), *(_numero(x[k], lang) for k in ("todas", "entra", *motivos))]
                for x in r["por_exercicio"]
            ),
            [c["total"], *(_numero(total[k], lang) for k in ("todas", "entra", *motivos))],
        ],
        total=True,
    )
    linhas = []
    for x in r["por_setor"]:
        entram = [c["em_servicos"] if x[k] is None else _numero(x[k], lang) for k in ("entra", "companhias")]
        linhas.append([SETORES[lang][x["setor"]], *entram, *(_numero(x[m], lang) for m in motivos)])
    linhas.append([c["total"], *(_numero(total[k], lang) for k in ("entra", "companhias", *motivos))])
    por_setor = _tabela([c[k] for k in ("setor", "entra", "companhias", *motivos)], linhas, total=True)
    return por_ano, por_setor


def _do_tamanho(r: dict[str, Any], por: str, grupo: str, lang: str) -> str:
    c, t = COLUNAS[lang], r["tamanho_e_divida"]
    (no_total,) = (x for x in t["todas"]["celulas"] if x["grupo"] == grupo)

    def numeros(x: dict[str, Any]) -> list[str]:
        ativo = [decimal(x[f"ativo_{q}"], lang) for q in QUARTIS]
        return [_numero(x["empresa_anos"], lang), *ativo, *(pct(x[f"alavancagem_{q}"], lang) for q in QUARTIS)]

    def nome(x: dict[str, Any]) -> str:
        return str(x[por]) if por == "exercicio" else SETORES[lang][x[por]]

    cabecas = [c[por], c["empresa_anos"], *(f"{c[m]}: {c[q]}" for m in ("ativo", "alavancagem") for q in QUARTIS)]
    linhas = [[nome(x), *numeros(x)] for x in t[f"por_{por}"]["celulas"]]
    return _tabela(cabecas, [*linhas, [c["todas"], *numeros(no_total)]], total=True)


def _do_pais(r: dict[str, Any], pais: str, lang: str) -> list[str]:
    frases, titulos, total = PAIS[lang], TITULOS[lang], r["total"]
    por_ano, por_setor = _quem_entra(r, pais, lang)
    (no_total,) = (x for x in r["tamanho_e_divida"]["todas"]["celulas"] if x["grupo"] == "todas")
    resumo = frases["resumo"].format(
        todas=_numero(total["todas"], lang), entra=_numero(total["entra"], lang),
        parte=pct(total["entra"] / total["todas"], lang), companhias=_numero(total["companhias"], lang))  # fmt: skip
    notas = [frases[f"setor_{pais}"], *([frases["somados"]] if r["somados_a_servicos"] else [])]
    return [
        frases[pais],
        f"{resumo} {frases[f'nota_{pais}'].format(amostra=_numero(total['entra'] + total['nenhum_sinal'], lang))}",
        f"### {titulos[f'{pais}_ano']}", por_ano, f"### {titulos[f'{pais}_setor']}", " ".join(notas), por_setor,
        f"### {titulos[f'{pais}_tamanho_ano']}", frases[f"tamanho_ano_{pais}"],
        _do_tamanho(r, "exercicio", "nao_financeiras", lang),
        f"### {titulos[f'{pais}_tamanho_setor']}", frases[f"tamanho_setor_{pais}"],
        _do_tamanho(r, "setor", "todas", lang),
        frases["sem_o_numero"].format(ativo=_numero(no_total["sem_ativo"], lang),
                                      alavancagem=_numero(no_total["sem_alavancagem"], lang)),
    ]  # fmt: skip


def _das_contas(paises: dict[str, Any], lang: str) -> list[str]:
    c, contas = COLUNAS[lang], {p: paises[p]["contas"] for p in PAISES}
    linhas = {p: {x["conta"]: x for x in contas[p]["linhas"]} for p in PAISES}
    texto_ = DAS_CONTAS[lang].format(
        **{p: _numero(contas[p]["base"], lang) for p in PAISES},
        **{f"sem_{p}": _numero(contas[p]["sem_ano_anterior"], lang) for p in PAISES})  # fmt: skip
    corpo = []
    for conta, nome in CONTAS[lang].items():
        usada_por = next(linhas[p][conta]["usada_por"] for p in PAISES if conta in linhas[p])
        numeros = [
            _com_a_parte(linhas[p].get(conta, {}).get(k), contas[p]["base"], lang)
            for p in PAISES
            for k in ("falta", "zero")
        ]
        corpo.append([nome, ", ".join(USOS[lang][s] for s in usada_por), *numeros])
    cabecas = [c[k] for k in ("conta", "usada", "falta_brasil", "zero_brasil", "falta_eua", "zero_eua")]
    fin = contas["brasil"]["financeiras"]
    das_financeiras = DAS_FINANCEIRAS[lang].format(
        base=_numero(fin["base"], lang), outras=_numero(fin["falta_outras_receitas"], lang),
        antes=_numero(fin["falta_antes_dos_tributos"], lang))  # fmt: skip
    return [texto_, f"### {TITULOS[lang]['contas']}", _tabela(cabecas, corpo, de_texto=2), das_financeiras]


def _de_onde_vem(r: dict[str, Any], lang: str) -> list[str]:
    c, s = COLUNAS[lang], r["setores"]
    a = "a" if lang == "pt" else "to"
    linhas = []
    for setor, nome in SETORES[lang].items():
        da_cvm = s["sem_setor_na_cvm"] if setor == "sem_setor" else s["da_cvm"].get(setor, [])
        sic = "; ".join(f"{de} {a} {ate}" for de, ate in s["sic"].get(setor, []))
        linhas.append([nome, "; ".join(da_cvm), SEM_CODIGO[lang] if setor == "sem_setor" else sic or "—"])
    fontes = AS_FONTES[lang].format(commit=r["execucao"]["commit"][:7], comando=r["gerado_por"])
    tabela = _tabela([c["setor"], c["cvm"], c["sic"]], linhas, de_texto=3)
    return [DE_ONDE_VEM[lang], f"### {TITULOS[lang]['setores']}", tabela, fontes]


def _pesos(r: dict[str, Any]) -> dict[str, float]:
    return {x["setor"]: (x["entra"] or 0) / r["total"]["entra"] for x in r["por_setor"]}


def _os_que_pesam_mais(pesos: dict[str, dict[str, float]], aqui: str, la: str, lang: str) -> str:
    """Os setores em que a parte das que entram mais passa da do outro país, que só é citado no primeiro."""
    maiores = sorted(pesos[aqui], key=lambda s: pesos[la].get(s, 0) - pesos[aqui][s])[:MAIS]
    itens = [CONTRA[lang].format(nome=_minuscula(SETORES[lang][s]), aqui=pct(pesos[aqui][s], lang),
                                 la=pct(pesos[la].get(s, 0), lang), onde="" if i else NO_OUTRO[lang][la])
             for i, s in enumerate(maiores)]  # fmt: skip
    return _em_lista(itens, lang)


def _as_que_mais_faltam(r: dict[str, Any], quantas: int, lang: str) -> list[str]:
    base, linhas = r["contas"]["base"], [x for x in r["contas"]["linhas"] if isinstance(x["falta"], int)]
    maiores = sorted(linhas, key=lambda x: -x["falta"])[:quantas]
    return [f"{_minuscula(CONTAS[lang][x['conta']])} ({pct(x['falta'] / base, lang)})" for x in maiores]


def _da_diferenca(paises: dict[str, Any], lang: str) -> list[str]:
    br, eua = (paises[p] for p in PAISES)
    pesos = {p: _pesos(paises[p]) for p in PAISES}
    valores: dict[str, str] = {}
    for p in PAISES:
        t = paises[p]["total"]
        (nao_financeiras,) = (
            x for x in paises[p]["tamanho_e_divida"]["todas"]["celulas"] if x["grupo"] == "nao_financeiras"
        )
        valores |= {
            f"entra_{p}": _numero(t["entra"], lang), f"companhias_{p}": _numero(t["companhias"], lang),
            f"parte_{p}": pct(t["entra"] / t["todas"], lang), f"nenhum_{p}": pct(t["nenhum_sinal"] / t["todas"], lang),
            f"vezes_{p}": decimal(nao_financeiras["ativo_q3"] / nao_financeiras["ativo_q1"], lang, 0),
            f"divida_{p}": pct(nao_financeiras["alavancagem_mediana"], lang),
        }  # fmt: skip
    return [
        f"## {TITULOS[lang]['diferenca']}",
        DIFERENCA[lang].format(
            **valores,
            tiradas=pct((eua["total"]["financeira"] + eua["total"]["spac"]) / eua["total"]["todas"], lang),
            pesam_no_brasil=_os_que_pesam_mais(pesos, "brasil", "eua", lang),
            pesam_nos_eua=_os_que_pesam_mais(pesos, "eua", "brasil", lang),
            falta_no_brasil=_as_que_mais_faltam(br, 1, lang)[0],
            faltam_nos_eua=_em_lista(_as_que_mais_faltam(eua, MAIS, lang), lang),
        ),
    ]


def texto(r: dict[str, Any], lang: str) -> str:
    """A página inteira, num idioma, só com o que está no resultado `r`."""
    partes = [CABECA[lang].format(feito=data(r["execucao"]["feito_em"][:10], lang))]
    for pais in PAISES:
        partes += _do_pais(r["paises"][pais], pais, lang)
    partes += _das_contas(r["paises"], lang) + _de_onde_vem(r, lang) + _da_diferenca(r["paises"], lang)
    return "\n\n".join(partes) + "\n"


def gera(raiz: Path = RAIZ) -> list[Path]:
    r = json.loads(RESULTADO.read_text(encoding="utf-8"))
    paginas = []
    for lang, caminho in PAGINAS.items():
        (raiz / caminho).write_text(texto(r, lang), encoding="utf-8")
        paginas.append(raiz / caminho)
    return paginas


if __name__ == "__main__":
    if sys.argv[1:] == ["--documentos"]:
        for pagina in gera():
            print(f"gravado: {pagina.relative_to(RAIZ)}")
    else:
        print(__doc__)
