"""Depois do resultado do estudo dos EUA: a contagem corrigida da descrição dos AAERs (decisão de Roberto, 29/11/2026).

A função `aaers` do código congelado (`chiocca/eua/estudo.py`, commit dd9b662) só conta o alerta do v2 e o da regra
boba nas empresa-anos avaliadas pelo v1. A seção 8 do pré-registro dos EUA não tem essa restrição: "quantos casos o v1,
o v2 e a regra boba alertaram em pelo menos um exercício afetado". Roberto decidiu pela leitura ao pé da letra (um
desvio de implementação, CONFIRMED METHODOLOGICAL DEVIATION) e autorizou uma contagem corrigida, com a regra fixada antes
de qualquer olhada:
- v1: o caso conta se houver alerta do v1 em alguma empresa-ano afetada avaliada pelo v1 (como no registrado);
- v2: o caso conta se houver alerta do v2 em alguma empresa-ano afetada que o v2 avalia;
- regra boba: o caso conta se houver alerta dela em alguma empresa-ano afetada onde o código congelado a define (o
  valor presente na tabela), sem estender o universo dela.

Este módulo fica fora dos arquivos registrados: não muda o código congelado, o resultado, os relatórios nem o carimbo, e
não roda o estudo de novo. Lê a tabela por empresa-ano de `resultados/eua/` (fora do Git) e as tabelas do era-py, e
liga os casos como a função `aaers`. Com a restrição ligada, reproduz exatamente os números registrados (o teste
confere); a contagem corrigida roda uma vez, com a restrição desligada, depois do commit deste módulo e do teste, e sai
como sair, ao lado do registrado, com o rótulo "correção depois do resultado, não registrada". Só contagens, sem lista.

Na revisão da passada 1 da auditoria (29/11/2026), Roberto pediu mais seções no mesmo documento: onde ficam os dados do
dia (EUA-05), os juros pagos (EUA-02), a cobertura do M-score (EUA-03), "cada exercício separado" (EUA-04), as restrições
do código que o texto não escrevia (EUA-06) e a frase da seção 3.2 (EUA-09). Os números delas vêm do JSON das contagens
(`docs/eua_depois_do_resultado_contagens.json`, de `chiocca/eua/contagens_depois.py`) e dos JSON já registrados; a
opção `--documentos` só regrava os documentos a partir dos JSON, sem contar nada.

Uso: python -m chiocca.eua.depois_do_resultado --reproduzir   (a restrição ligada: confere os números registrados)
     python -m chiocca.eua.depois_do_resultado --corrigida    (uma vez: grava o JSON e os documentos em PT e EN)
     python -m chiocca.eua.depois_do_resultado --documentos   (regrava os documentos a partir dos JSON)
"""

from __future__ import annotations

import argparse
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

from chiocca.base import RAIZ
from chiocca.eua import estudo, fsds, rotulos, sec
from chiocca.formato import data, inteiro, pct

COLUNAS = ["cd_cvm", "periodo", "amostra", "avaliada", "em_alerta", "avaliada_v2", "em_alerta_v2", "alerta_regra_boba"]
SAIDA = RAIZ / "docs" / "eua_depois_do_resultado.json"
DOCS = {"pt": RAIZ / "docs" / "eua-depois-do-resultado.md", "en": RAIZ / "docs" / "en" / "us-after-the-result.md"}
CHAVES = ("casos_com_anos_afetados", "casos_com_empresa_ano_calculada", "casos_com_nao_financeira_avaliada_pelo_v1",
          "casos_em_alerta_v1", "casos_em_alerta_v2", "casos_em_alerta_regra_boba")  # fmt: skip
COMMIT_DO_CONGELAMENTO = "dd9b662e1f2d52355722b6fe102d7e5515782115"
COMMIT_DO_RESULTADO = "9be6a9777f6994826f4aaeb38ae1c55e9d0733e8"
CONTAGENS = RAIZ / "docs" / "eua_depois_do_resultado_contagens.json"
COMMITS_DAS_CONTAGENS = ("b0f3d24f5586f6815bbb4b66a5e3392c0248badf", "c7391e92a9bad608db0ee0c741401953963b09e5")
COMMIT_DOS_DADOS_PRIVADOS = "360bb0aa9fde7ec5ae86ff76927cd98f76cd1388"  # repositório privado chiocca-dados-privados
COMMIT_DO_GERADOR_DO_RELATORIO = "4f2b1aaaa0da035c17f59ca58cf44233fbdd0455"
MINORITARIOS = RAIZ / "docs" / "eua_depois_do_resultado_minoritarios.json"
COMMIT_DA_DIVISAO = "6e7a04cc7a5c9cbdba3674cc92e404141920e98d"  # divisão por tag do item (e), commitada antes de rodar


def ler_tabela(caminho: Path = estudo.TABELA) -> pd.DataFrame:
    """Só as colunas da ligação e dos alertas; a coluna do desfecho não é lida."""
    return pd.read_csv(caminho, usecols=COLUNAS, dtype={"cd_cvm": str, "periodo": str}, low_memory=False)


def _sim(x: Any) -> bool:
    if x is None or (isinstance(x, float) and pd.isna(x)) or x is pd.NA:
        return False
    if isinstance(x, str):
        return x.strip() == "True"
    return bool(x)


def contagem(s: pd.DataFrame, firmas: pd.DataFrame, ligacoes: pd.DataFrame, restricao: bool,
             anos: range = estudo.EXERCICIOS_AAER) -> dict[str, int]:  # fmt: skip
    """As contagens da descrição dos AAERs, com a ligação da função `aaers`. Com `restricao`, o alerta do v2 e o da
    regra boba só contam nas empresa-anos avaliadas pelo v1 (o código congelado); sem ela, a regra de Roberto."""
    linhas = [(p, g, a) for p, g, ini, fim in zip(firmas.p_aaer, firmas.gvkey, firmas.min_year, firmas.max_year)
              for a in range(max(int(ini), anos.start), min(int(fim), anos.stop - 1) + 1)]  # fmt: skip
    t = pd.DataFrame(linhas, columns=["p_aaer", "gvkey", "ano"])
    t["ciks"] = rotulos.ciks_ligados(t, ligacoes) if len(t) else pd.Series(dtype=object)
    calc = s.assign(ano=fsds.ano_compustat(s.periodo.astype(str)).astype(int))
    por_chave: dict[tuple[str, int], list[int]] = {}
    for i, cd, a in zip(calc.index, calc.cd_cvm, calc.ano):
        por_chave.setdefault((str(cd), int(a)), []).append(i)
    casos: dict[str, dict[str, bool]] = {}
    for p, cs, a in zip(t.p_aaer, t.ciks, t.ano):
        idx = [i for c in cs for i in por_chave.get((str(int(c)), int(a)), [])]
        caso = casos.setdefault(str(p), dict.fromkeys(("calculado", "avaliado_v1", "v1", "v2", "boba"), False))
        for i in idx:
            r = calc.loc[i]
            caso["calculado"] = True
            nf = r.amostra == estudo.AMOSTRA_NF
            avaliada_v1 = nf and _sim(r.avaliada)
            if avaliada_v1:
                caso["avaliado_v1"] = True
                caso["v1"] |= _sim(r.em_alerta)
            if restricao:
                if avaliada_v1:
                    caso["v2"] |= _sim(r.em_alerta_v2)
                    caso["boba"] |= _sim(r.alerta_regra_boba)
            else:
                caso["v2"] |= nf and _sim(r.avaliada_v2) and _sim(r.em_alerta_v2)
                caso["boba"] |= _sim(r.alerta_regra_boba)  # onde o código congelado a define (valor presente)
    c = list(casos.values())
    return dict(zip(CHAVES, (len(c), sum(x["calculado"] for x in c), sum(x["avaliado_v1"] for x in c),
                             sum(x["v1"] for x in c), sum(x["v2"] for x in c), sum(x["boba"] for x in c))))  # fmt: skip


def registrado() -> dict[str, int]:
    r = json.loads(estudo.SAIDA.read_text(encoding="utf-8"))["aaers_2009_2014"]
    return {k: int(r[k]) for k in CHAVES}


# ---- o documento ----

T = {
    "pt": """# Depois do resultado do estudo dos EUA

> Este documento fica ao lado do [resultado registrado](eua-resultado.md), que não muda: o JSON, os relatórios e o carimbo continuam como estão, e o estudo não roda de novo. O que vem aqui é posterior ao resultado e não é registrado. Alerta, não acusação; só contagens agregadas, sem lista de companhias.

## 1. A descrição dos AAERs (seção 8 do pré-registro)

- **O desvio:** a seção 8 pede "quantos casos o v1, o v2 e a regra boba alertaram em pelo menos um exercício afetado", sobre os 25 casos de Bao et al. (47 empresa-anos). O código congelado (função `aaers` de `chiocca/eua/estudo.py`, commit `{congelamento}`) só conta o alerta do v2 e o da regra boba nas empresa-anos avaliadas pelo v1, uma restrição que o texto não tem e que não estava escrita nas notas de procedimento. Achado da auditoria da Fase 0, passada 1.
- **A classificação:** CONFIRMED METHODOLOGICAL DEVIATION, mais DOCUMENTATION GAP; gravidade ALTA pela definição (pode mudar um número registrado). É uma descrição sem teste: não muda a DR, as comparações pareadas nem a marcação de nenhuma previsão (a previsão 8 continua não confirmada, porque a parte do v1 não é afetada).
- **A decisão de Roberto ({dia}):** a leitura ao pé da letra da seção 8, com uma contagem corrigida e a regra fixada antes de qualquer olhada: o v1 conta o alerta do v1 numa empresa-ano afetada avaliada pelo v1 (como no registrado); o v2, o alerta do v2 numa empresa-ano afetada que o v2 avalia; a regra boba, o alerta dela numa empresa-ano afetada onde o código congelado a define, sem estender o universo dela.
- **Como foi feita:** um script separado, fora dos arquivos registrados (`chiocca/eua/depois_do_resultado.py`, commit `{commit_script}`), lê a tabela por empresa-ano de `resultados/eua/` (fora do Git, SHA-256 `{sha_tabela}`) e liga os casos como a função `aaers`. Com a restrição ligada, ele reproduz exatamente os números registrados (o teste confere); a contagem corrigida rodou uma vez, com a restrição desligada, em {quando} (UTC).

| Contagem | Registrado (oficial) | Correção depois do resultado, não registrada |
| --- | ---: | ---: |
{tabela}

{igual}O número registrado continua sendo o oficial; o corrigido fica ao lado dele, nunca no lugar.
""",
    "en": """# After the US study result

> This document sits beside the [registered result](us-results.md), which does not change: the JSON, the reports and the timestamp stay as they are, and the study is not run again. What comes here is later than the result and is not registered. A flag, not an accusation; aggregate counts only, no list of companies.

## 1. The AAER description (section 8 of the pre-registration)

- **The deviation:** section 8 asks "how many cases v1, v2 and the naive rule flagged in at least one affected fiscal year", over the 25 Bao et al. cases (47 company-years). The frozen code (function `aaers` in `chiocca/eua/estudo.py`, commit `{congelamento}`) counts the v2 alert and the naive-rule alert only in company-years evaluated by v1, a restriction the text does not have and that was not written in the procedure notes. Finding of the Phase 0 audit, pass 1.
- **The classification:** CONFIRMED METHODOLOGICAL DEVIATION, plus DOCUMENTATION GAP; HIGH severity by the definition (it can change a registered number). It is a description without a test: it changes neither the RD, the paired comparisons nor the marking of any prediction (prediction 8 stays not confirmed, because the v1 part is not affected).
- **Roberto's decision ({dia}):** the literal reading of section 8, with a corrected count and the rule fixed before any look: v1 counts a v1 alert in an affected company-year evaluated by v1 (as registered); v2, a v2 alert in an affected company-year that v2 evaluates; the naive rule, its alert in an affected company-year where the frozen code defines it, without widening its universe.
- **How it was done:** a separate script, outside the registered files (`chiocca/eua/depois_do_resultado.py`, commit `{commit_script}`), reads the company-year table in `resultados/eua/` (outside Git, SHA-256 `{sha_tabela}`) and links the cases as the `aaers` function does. With the restriction on, it reproduces the registered numbers exactly (the test checks); the corrected count ran once, with the restriction off, at {quando} (UTC).

| Count | Registered (official) | Correction after the result, not registered |
| --- | ---: | ---: |
{tabela}

{igual}The registered number stays the official one; the corrected one sits beside it, never in its place.
""",
}
NOMES = {
    "pt": {"casos_com_anos_afetados": "Casos de Bao et al. com anos afetados de 2009 a 2014",
           "casos_com_empresa_ano_calculada": "Com uma empresa-ano calculada",
           "casos_com_nao_financeira_avaliada_pelo_v1": "Com uma não financeira avaliada pelo v1",
           "casos_em_alerta_v1": "Em alerta do v1 em pelo menos um exercício afetado",
           "casos_em_alerta_v2": "Em alerta do v2 em pelo menos um exercício afetado",
           "casos_em_alerta_regra_boba": "Em alerta da regra boba em pelo menos um exercício afetado"},
    "en": {"casos_com_anos_afetados": "Bao et al. cases with affected years from 2009 to 2014",
           "casos_com_empresa_ano_calculada": "With a computed company-year",
           "casos_com_nao_financeira_avaliada_pelo_v1": "With a non-financial company-year evaluated by v1",
           "casos_em_alerta_v1": "Flagged by v1 in at least one affected fiscal year",
           "casos_em_alerta_v2": "Flagged by v2 in at least one affected fiscal year",
           "casos_em_alerta_regra_boba": "Flagged by the naive rule in at least one affected fiscal year"},
}  # fmt: skip


IGUAL = {
    "pt": "A contagem corrigida saiu igual à registrada em todas as linhas: o desvio não mudou nenhum número. ",
    "en": "The corrected count came out equal to the registered one in every row: the deviation changed no number. ",
}

# A seção dos commits do documento publicado antes das seções da revisão (sem o JSON das contagens).
COMMITS_SEM_CONTAGENS = {
    "pt": """
## 2. Os commits

- Código congelado: `{congelamento}`; resultado registrado: `{resultado}`; script e teste da reprodução: `{commit_script}`; contagem corrigida e este documento: o commit que introduz `docs/eua_depois_do_resultado.json`.
""",
    "en": """
## 2. The commits

- Frozen code: `{congelamento}`; registered result: `{resultado}`; script and reproduction test: `{commit_script}`; corrected count and this document: the commit that introduces `docs/eua_depois_do_resultado.json`.
""",
}

# ---- as seções da revisão da passada 1 (29/11/2026) ----

T2 = {
    "pt": """
## 2. Onde ficam os dados do dia do cálculo (EUA-05)

- O `submissions.zip` baixado no dia do cálculo único (a SEC não guarda retratos antigos, e sem ele o desfecho não pode ser refeito) e a tabela por empresa-ano gravada pelo cálculo ficam num repositório privado do projeto (`chiocca-dados-privados`, commit `{commit_privado}`), fora deste repositório: `eua/2026-11-29/submissions.zip`, em Git LFS, com o SHA-256 `{sha_sub}`, o mesmo do manifesto e da execução do resultado; e `eua/2026-11-29/empresa_anos.csv.gz`, num commit comum, com o SHA-256 `{sha_tabela}`, o mesmo da seção 1. Os dois SHA-256 foram conferidos numa cópia nova do repositório privado. Decisão de Roberto na revisão da passada 1 da auditoria.
- A tabela tem alerta por companhia: nunca vai para repositório público, release pública ou documento, e este documento não tem link para ela.

## 3. Os juros pagos no caixa operacional (EUA-02)

- **O que o texto diz:** a seção 2 do pré-registro dos EUA importa as regras da seção 4 do pré-registro do estudo 1, cuja seção 4.1 move os juros pagos da DFC para o financiamento em todas as empresas. A seção 3.1, a regra específica da conta, define o caixa operacional só pelas tags do caixa líquido das atividades operacionais, sem ajuste; a seção 3.1.3 cita os juros pagos uma vez, para deixá-los fora das candidatas da despesa financeira, como outro conceito. A menção mostra que o texto conhecia o conceito e não pôs ajuste no caixa operacional, o que é coerente com a leitura do mapa como regra americana.
- **A decisão de Roberto ({dia}):** vale o texto registrado e, dentro dele, a regra específica prevalece sobre a geral: o mapa da seção 3.1 é a regra americana. Classificação: DOCUMENTATION GAP, gravidade ALTA para a interpretação, sem mudar o resultado. Nenhum número registrado muda.
- **O que isso quer dizer:** o v1 americano usa o caixa operacional como apresentado, com os juros pagos dentro (no US GAAP eles ficam sempre no operacional), enquanto o v1 brasileiro os move para o financiamento. Isso muda, entre os dois países, a definição do TATA, que entra no M-score, e a do lucro que não vira caixa, que aparece na ficha e não dispara alerta. O resultado dos EUA não mede exatamente o mesmo v1 do Brasil.
- **A direção provável com o ajuste:** caixa operacional maior, TATA e M-score menores e menos alertas do M-score. O efeito na DR não é estimado, e nada foi recalculado.
- **Laboratório:** a análise de sensibilidade é candidata a experimento exploratório do laboratório (portão 3), com as decisões, inclusive o que fazer quando faltam as tags de juros pagos, escritas antes de rodar, e o rótulo "exploratório, não registrado".

## 4. A cobertura do M-score e a composição do alerta do v1 (EUA-03)

> Depois do resultado, não pré-registrado. Só contagens dos sinais na tabela por empresa-ano, sem o desfecho.

- **Cobertura:** o M-score é calculável em {m_calc} das {nf} não financeiras de 2011 a 2024 ({m_pct}); no Brasil, em {br_calc} de {br_nf} ({br_pct}, nas [descrições do motor v2](motor-v2-descricoes.md)). As duas contas que mais faltam: a dívida de longo prazo, no LVGI ({sem_lp} empresa-anos), e a SG&A, no SGAI ({sem_sga}).
- **O M acima de -1,78:** em {m_acima} das {m_calc} calculáveis ({m_acima_pct}).
- **A composição dos {alertas} alertas do v1:** {so_dpo} só pelo DPO, {so_juro} só pelo juro implícito, {so_m} só pelo M-score e {mais} por mais de um sinal.
- **A leitura:** a DR do v1 nos EUA mede sobretudo o DPO e o juro implícito, e diz pouco sobre o M-score.
- **A previsão 1:** o motivo dela ("o M-score acima de -1,78 marca parte relevante das companhias americanas") supunha uma cobertura que o M-score não tinha. A marcação registrada não muda.
- O diagnóstico por conta ausente e por quintil fica para o laboratório.

## 5. "Cada exercício separado" nas descritivas (EUA-04)

Sem desvio (NO ISSUE IDENTIFIED, decisão de Roberto de {dia}): a frase da seção 6 vem da avaliação secundária do estudo 2 (seção 7.2 do pré-registro do estudo 2: "a regra larga do produto, as financeiras e cada exercício separado"), em que "cada exercício separado" são as descritivas de cada exercício, como o código fez.

## 6. Restrições do código que o texto não escrevia, achadas depois do resultado ({dia})

> Achadas pela auditoria da Fase 0, depois do resultado. Nenhum número registrado foi mudado, e nada foi recalculado. {e_cabecalho} As contagens são de implementação, sem o desfecho, feitas por um script fora dos arquivos registrados (`chiocca/eua/contagens_depois.py`, commits `{c1}` e `{c2}`, ambos antes de rodar), em {quando_c} (UTC).

- **(a) Os 10-KT ficam fora do universo.** O texto diz "10-K originais", sem citar o relatório de transição. Com data de referência de 2011 a 2024, há {kt_entregas} entregas de 10-KT e 10-KT/A, de {kt_pares} pares de companhia e data; {kt_so} desses pares não têm 10-K original na mesma data e ficam fora da amostra. O 10-KT é outro formulário: a leitura é coerente com o texto, com DOCUMENTATION GAP.
- **(b) A SIC vazia ou não numérica conta como não financeira.** {sic_amostra} empresa-anos de 2011 a 2024 com versão usada têm a SIC assim; {sic_nf} delas ficaram entre as não financeiras da amostra.
- **(c) Um valor que não é número conta como ausente.** Está na regra (i) do docstring de `chiocca/eua/mapa.py`, não no exemplo nem nas notas de procedimento. Sem contagem.
- **(d) Um 8-K de várias companhias conta para cada uma.** Das {k8_total} entregas de 8-K e 8-K/A com o item 4.02, de 2004 a 30/04/2026, {k8_varias} foram feitas em nome de mais de um CIK ({k8_pares} pares de companhia e entrega).
- **(e) Na reserva do passivo total, o código usa o patrimônio sem minoritários quando falta o com minoritários.** Das {e_nf} não financeiras de 2011 a 2024, o passivo total veio de `Liabilities` em {e_liab}, da diferença com o patrimônio com minoritários em {e_com}, da reserva (a diferença com `StockholdersEquity`, o patrimônio sem minoritários) em {e_sem} e ficou não calculável em {e_nc}. Das {e_sem} pela reserva, no máximo {e_minor} informam minoritários em outra tag (as oito tags procuradas foram escritas no script antes da contagem): {m_pl} com minoritário dentro do patrimônio líquido e {m_temp} só com patrimônio temporário (as tags "redeemable", fora do patrimônio líquido). Por tag, e uma empresa-ano pode ter mais de uma: {m_por_tag}. A divisão saiu de um script commitado antes de rodar (`{c3}`), em {quando_m} (UTC), só com as tags que já estavam nele.
  - **A decisão de Roberto ({dia}):** {e_decisao}
  - **A classificação:** {e_classe}
{e_efeito}- **(f) Na medida, a regra boba sem alavancagem calculável fica fora de alerta.** É a prática registrada do estudo 2, importada pela seção 6, sem estar escrita no texto dos EUA.
- **(g) Os critérios das previsões** (o arredondamento à precisão escrita, os denominadores e todas as partes) estão no gerador do relatório, commitado antes do cálculo (`{commit_gerador}`), não no pré-registro. Nenhuma marcação muda sem o arredondamento.

## 7. A frase da seção 3.2 em PT (EUA-09)

A seção 3.2 em PT diz "O arquivo da série entra no repositório, como `data/cdi_sgs4389.csv`". O "como" é de comparação (o EN diz "like"): o arquivo da série americana é `data/eua_dff.csv`, com o SHA-256 no manifesto, do mesmo jeito que o do CDI. O texto registrado não muda.

## 8. Os commits

- Código congelado: `{congelamento}`; resultado registrado: `{resultado}`; script e teste da reprodução: `{commit_script}`; contagem corrigida e seção 1: o commit que introduz `docs/eua_depois_do_resultado.json`; script das contagens das seções 4 e 6: `{c1}` e `{c2}`; dados do dia: commit `{commit_privado}` do repositório privado; divisão por tag do item (e): `{c3}`; seções 2 a 7: o commit que introduz `docs/eua_depois_do_resultado_minoritarios.json`.
""",
    "en": """
## 2. Where the computation-day data are kept (EUA-05)

- The `submissions.zip` downloaded on the day of the single computation (the SEC keeps no old snapshots, and without it the outcome cannot be rebuilt) and the company-year table written by the computation are kept in a private project repository (`chiocca-dados-privados`, commit `{commit_privado}`), outside this repository: `eua/2026-11-29/submissions.zip`, in Git LFS, with SHA-256 `{sha_sub}`, the same as in the manifest and in the result run; and `eua/2026-11-29/empresa_anos.csv.gz`, in a regular commit, with SHA-256 `{sha_tabela}`, the same as in section 1. Both SHA-256 values were checked on a fresh copy of the private repository. Roberto's decision in the review of pass 1 of the audit.
- The table has alerts by company: it never goes to a public repository, a public release or a document, and this document has no link to it.

## 3. Interest paid in operating cash flow (EUA-02)

- **What the text says:** section 2 of the US pre-registration imports the rules of section 4 of the study 1 pre-registration, whose section 4.1 moves interest paid in the cash flow statement to financing for all companies. Section 3.1, the account's specific rule, defines operating cash flow only by the net cash from operating activities tags, with no adjustment; section 3.1.3 mentions interest paid once, to leave it out of the interest expense candidates, as another concept. The mention shows that the text knew the concept and put no adjustment on operating cash flow, which is consistent with reading the map as the US rule.
- **Roberto's decision ({dia}):** the registered text governs and, within it, the specific rule prevails over the general one: the map in section 3.1 is the US rule. Classification: DOCUMENTATION GAP, HIGH severity for interpretation, without changing the result. No registered number changes.
- **What this means:** the US v1 uses operating cash flow as presented, with interest paid inside (under US GAAP it is always operating), while the Brazilian v1 moves it to financing. Between the two countries, this changes the definition of TATA, which enters the M-score, and of earnings not backed by cash, which appears on the profile and triggers no alert. The US result does not measure exactly the same v1 as Brazil.
- **The probable direction with the adjustment:** higher operating cash flow, lower TATA and M-score, and fewer M-score alerts. The effect on the RD is not estimated, and nothing was recomputed.
- **Lab:** the sensitivity analysis is a candidate exploratory lab experiment (gate 3), with its decisions, including what to do when the interest paid tags are missing, written before running, and the label "exploratory, not registered".

## 4. M-score coverage and the composition of the v1 alert (EUA-03)

> After the result, not pre-registered. Counts of the signals in the company-year table only, without the outcome.

- **Coverage:** the M-score can be computed in {m_calc} of the {nf} non-financial company-years from 2011 to 2024 ({m_pct}); in Brazil, in {br_calc} of {br_nf} ({br_pct}, in the [engine v2 descriptions](engine-v2-descriptions.md)). The two accounts missing most often: long-term debt, in LVGI ({sem_lp} company-years), and SG&A, in SGAI ({sem_sga}).
- **M above -1.78:** in {m_acima} of the {m_calc} computable ones ({m_acima_pct}).
- **The composition of the {alertas} v1 alerts:** {so_dpo} from DPO alone, {so_juro} from the implied interest rate alone, {so_m} from the M-score alone and {mais} from more than one signal.
- **The reading:** the v1 RD in the US mostly measures DPO and the implied interest rate, and says little about the M-score.
- **Prediction 1:** its reason ("M above -1.78 flags a relevant share of US companies") assumed a coverage the M-score did not have. The registered marking does not change.
- The diagnosis by missing account and by quintile is left to the lab.

## 5. "Each fiscal year separately" in the descriptive statistics (EUA-04)

No deviation (NO ISSUE IDENTIFIED, Roberto's decision of {dia}): the phrase in section 6 comes from study 2's secondary evaluation (section 7.2 of the study 2 pre-registration: "the product's broad rule, the financial companies and each fiscal year separately"), where "each fiscal year separately" means the descriptive statistics of each fiscal year, as the code did.

## 6. Code restrictions the text did not write, found after the result ({dia})

> Found by the Phase 0 audit, after the result. No registered number was changed, and nothing was recomputed. {e_cabecalho} The counts are of implementation, without the outcome, made by a script outside the registered files (`chiocca/eua/contagens_depois.py`, commits `{c1}` and `{c2}`, both before running), at {quando_c} (UTC).

- **(a) 10-KTs are left out of the universe.** The text says "original 10-Ks", without mentioning the transition report. With a reference date from 2011 to 2024, there are {kt_entregas} 10-KT and 10-KT/A filings, from {kt_pares} company-date pairs; {kt_so} of those pairs have no original 10-K on the same date and are left out of the sample. The 10-KT is another form: the reading is consistent with the text, with a DOCUMENTATION GAP.
- **(b) An empty or non-numeric SIC counts as non-financial.** {sic_amostra} company-years from 2011 to 2024 with a used version have such a SIC; {sic_nf} of them ended up among the sample's non-financial companies.
- **(c) A value that is not a number counts as missing.** It is in rule (i) of the docstring of `chiocca/eua/mapa.py`, not in the worked example or the procedure notes. No count.
- **(d) An 8-K filed for several companies counts for each of them.** Of the {k8_total} 8-K and 8-K/A filings with item 4.02, from 2004 to 2026-04-30, {k8_varias} were filed on behalf of more than one CIK ({k8_pares} company-filing pairs).
- **(e) In the fallback for total liabilities, the code uses equity without noncontrolling interests when equity with them is missing.** Of the {e_nf} non-financial company-years from 2011 to 2024, total liabilities came from `Liabilities` in {e_liab}, from the difference with equity including noncontrolling interests in {e_com}, from the fallback (the difference with `StockholdersEquity`, equity without noncontrolling interests) in {e_sem}, and was not computable in {e_nc}. Of the {e_sem} through the fallback, at most {e_minor} report noncontrolling interests in another tag (the eight tags searched were written in the script before the count): {m_pl} with noncontrolling interests inside stockholders' equity and {m_temp} with temporary equity only (the "redeemable" tags, outside stockholders' equity). By tag, and a company-year can have more than one: {m_por_tag}. The split came from a script committed before running (`{c3}`), at {quando_m} (UTC), with only the tags already in it.
  - **Roberto's decision ({dia}):** {e_decisao}
  - **The classification:** {e_classe}
{e_efeito}- **(f) In the measure, the naive rule without computable leverage is out of alert.** It is study 2's registered practice, imported by section 6, without being written in the US text.
- **(g) The prediction criteria** (rounding to the written precision, the denominators and all parts) are in the report generator, committed before the computation (`{commit_gerador}`), not in the pre-registration. No marking changes without the rounding.

## 7. The phrase in section 3.2 in PT (EUA-09)

Section 3.2 in PT says "O arquivo da série entra no repositório, como `data/cdi_sgs4389.csv`". The "como" is a comparison (the EN says "like"): the US series file is `data/eua_dff.csv`, with its SHA-256 in the manifest, the same way as the CDI's. The registered text does not change.

## 8. The commits

- Frozen code: `{congelamento}`; registered result: `{resultado}`; script and reproduction test: `{commit_script}`; corrected count and section 1: the commit that introduces `docs/eua_depois_do_resultado.json`; script for the counts in sections 4 and 6: `{c1}` and `{c2}`; computation-day data: commit `{commit_privado}` of the private repository; split by tag for item (e): `{c3}`; sections 2 to 7: the commit that introduces `docs/eua_depois_do_resultado_minoritarios.json`.
""",
}
ITEM_E = {
    "pt": {
        "decisao": {
            True: "é desvio, porque o texto fixa o conceito (\"o patrimônio líquido com minoritários\") e, numa companhia com "
                  "minoritários de patrimônio de verdade, o código subtraiu só o patrimônio da controladora: vale o texto "
                  "registrado. Não há recálculo, porque corrigir exigiria decidir depois do resultado quais tags contam como "
                  "minoritário de patrimônio, e as \"redeemable\" são patrimônio temporário, fora do patrimônio líquido: uma "
                  "correção depois do resultado só entra quando o texto já fixa a regra, sem decisão nova.",
            False: "o texto fixa o conceito (\"o patrimônio líquido com minoritários\"). Nas empresa-anos pela reserva, os "
                   "minoritários informados em outra tag são só patrimônio temporário (as \"redeemable\"), fora do patrimônio "
                   "líquido: o `StockholdersEquity` já era o conceito do texto.",
        },
        "classe": {
            True: "CONFIRMED METHODOLOGICAL DEVIATION, mais DOCUMENTATION GAP; gravidade ALTA pela definição (pode mudar um "
                  "número registrado). Desvio documentado, sem recálculo.",
            False: "só DOCUMENTATION GAP, gravidade BAIXA.",
        },
        "efeito": {
            True: "  - **A direção:** nessas companhias, a alavancagem fica maior que pelo texto.\n"
                  "  - **O que poderia mudar:** o alerta da regra boba e o corte do decil, a DR dela, as diferenças pareadas "
                  "v1 − regra boba e v2 − regra boba e a contagem da regra boba nos AAERs. O tamanho do efeito não é "
                  "conhecido, porque não houve recálculo.\n"
                  "  - **Laboratório:** a análise de sensibilidade (a regra boba com o patrimônio com minoritários, por tags "
                  "escritas antes de rodar) é candidata a experimento exploratório do laboratório (portão 3), com o rótulo "
                  "\"exploratório, não registrado\".\n",
            False: "",
        },
        "cabecalho": {True: "O item (e) é um desvio documentado, sem recálculo; os demais são lacunas de documentação.",
                      False: "Todos os itens são lacunas de documentação."},
    },
    "en": {
        "decisao": {
            True: "it is a deviation, because the text fixes the concept (\"stockholders' equity including noncontrolling "
                  "interests\") and, in a company with real equity noncontrolling interests, the code subtracted only the "
                  "parent's equity: the registered text governs. There is no recomputation, because correcting it would "
                  "require deciding after the result which tags count as equity noncontrolling interests, and the "
                  "\"redeemable\" ones are temporary equity, outside stockholders' equity: a correction after the result only "
                  "enters when the text already fixes the rule, with no new decision.",
            False: "the text fixes the concept (\"stockholders' equity including noncontrolling interests\"). In the "
                   "company-years through the fallback, the noncontrolling interests reported in another tag are temporary "
                   "equity only (the \"redeemable\" ones), outside stockholders' equity: `StockholdersEquity` already was "
                   "the text's concept.",
        },
        "classe": {
            True: "CONFIRMED METHODOLOGICAL DEVIATION, plus DOCUMENTATION GAP; HIGH severity by the definition (it can "
                  "change a registered number). Documented deviation, without recomputation.",
            False: "DOCUMENTATION GAP only, LOW severity.",
        },
        "efeito": {
            True: "  - **The direction:** in those companies, leverage is higher than under the text.\n"
                  "  - **What could change:** the naive-rule alert and the decile cut, its RD, the paired differences "
                  "v1 − naive rule and v2 − naive rule, and the naive-rule count in the AAERs. The size of the effect is "
                  "not known, because there was no recomputation.\n"
                  "  - **Lab:** the sensitivity analysis (the naive rule with equity including noncontrolling interests, by "
                  "tags written before running) is a candidate exploratory lab experiment (gate 3), with the label "
                  "\"exploratory, not registered\".\n",
            False: "",
        },
        "cabecalho": {True: "Item (e) is a documented deviation, without recomputation; the others are documentation gaps.",
                      False: "All items are documentation gaps."},
    },
}  # fmt: skip


def _sha_do_submissions() -> str:
    r = json.loads(estudo.SAIDA.read_text(encoding="utf-8"))
    return str(r["execucao"]["arquivos"]["edgar/submissions.zip"])


def render_contagens(d: dict[str, Any], c: dict[str, Any], m: dict[str, Any], lang: str, sha_sub: str) -> str:
    """As seções 2 a 8, com os números do JSON das contagens (`c`) e dos JSON registrados."""
    i = lambda n: inteiro(n, lang)  # noqa: E731
    v1, br, e = c["composicao_do_v1"], c["mscore_no_brasil"], c["e_passivo_e_repetidas"]
    if v1["sem_regra"] != 0 or v1["so_dpo"] + v1["so_juro"] + v1["so_mscore"] + v1["mais_de_um"] != v1["em_alerta_v1"]:
        raise ValueError("a composição dos alertas do v1 não fecha")
    regra = e["regra_do_passivo_total"]
    minor = e["reserva_sem_minoritarios_com_minoritarios_em_outra_tag"]
    if m["reserva_com_minoritarios_em_outra_tag"] != minor:
        raise ValueError("a divisão por tag não fecha com o teto das contagens")
    desvio = m["com_minoritario_no_patrimonio_liquido"] > 0
    item_e = {k: v[desvio] for k, v in ITEM_E[lang].items()}
    por_tag = "; ".join(f"`{t}` ({i(n)})" for t, n in m["por_tag"].items() if n > 0)
    a, b, k8 = c["a_10kt"], c["b_sic_nao_numerica"], c["d_8k_de_varias_companhias"]
    return T2[lang].format(
        commit_privado=COMMIT_DOS_DADOS_PRIVADOS, sha_sub=sha_sub, sha_tabela=d["execucao"]["tabela_sha256"],
        dia=data(d["decisao"], lang), m_calc=i(v1["mscore_calculavel"]), nf=i(v1["nao_financeiras"]),
        m_pct=pct(v1["mscore_calculavel"] / v1["nao_financeiras"], lang), br_calc=i(br["mscore_calculavel"]),
        br_nf=i(br["nao_financeiras"]), br_pct=pct(br["mscore_calculavel"] / br["nao_financeiras"], lang),
        sem_lp=i(v1["sem_emprestimos_lp"]), sem_sga=i(v1["sem_despesas_vendas"]), m_acima=i(v1["mscore_acima_de_menos_1_78"]),
        m_acima_pct=pct(v1["mscore_acima_de_menos_1_78"] / v1["mscore_calculavel"], lang), alertas=i(v1["em_alerta_v1"]),
        so_dpo=i(v1["so_dpo"]), so_juro=i(v1["so_juro"]), so_m=i(v1["so_mscore"]), mais=i(v1["mais_de_um"]),
        c1=COMMITS_DAS_CONTAGENS[0], c2=COMMITS_DAS_CONTAGENS[1], quando_c=c["execucao"]["inicio_utc"],
        kt_entregas=i(a["entregas_10kt"]), kt_pares=i(a["empresa_anos_com_10kt"]), kt_so=i(a["empresa_anos_so_com_10kt"]),
        sic_amostra=i(b["na_amostra_2011_2024"]), sic_nf=i(b["nao_financeiras_na_amostra"]),
        k8_total=i(k8["entregas_com_o_item"]), k8_varias=i(k8["entregas_de_mais_de_um_cik"]),
        k8_pares=i(k8["linhas_companhia_entrega_nessas"]), e_nf=i(e["nao_financeiras_na_amostra"]),
        e_liab=i(regra.get("Liabilities", 0)), e_com=i(regra.get("diferenca_com_minoritarios", 0)),
        e_sem=i(regra.get("diferenca_sem_minoritarios", 0)), e_nc=i(regra.get("nao_calculavel", 0)), e_minor=i(minor),
        m_pl=i(m["com_minoritario_no_patrimonio_liquido"]), m_temp=i(m["so_patrimonio_temporario"]), m_por_tag=por_tag,
        c3=COMMIT_DA_DIVISAO, quando_m=m["execucao"]["inicio_utc"], e_decisao=item_e["decisao"],
        e_classe=item_e["classe"], e_efeito=item_e["efeito"], e_cabecalho=item_e["cabecalho"],
        commit_gerador=COMMIT_DO_GERADOR_DO_RELATORIO, congelamento=COMMIT_DO_CONGELAMENTO, resultado=COMMIT_DO_RESULTADO,
        commit_script=d["execucao"]["commit"])  # fmt: skip


def render(d: dict[str, Any], lang: str, c: dict[str, Any] | None = None, sha_sub: str | None = None,
           m: dict[str, Any] | None = None) -> str:  # fmt: skip
    tabela = "\n".join(f"| {NOMES[lang][k]} | {inteiro(d['registrado'][k], lang)} | {inteiro(d['corrigido'][k], lang)} |"
                       for k in CHAVES)  # fmt: skip
    e = d["execucao"]
    return T[lang].format(congelamento=COMMIT_DO_CONGELAMENTO, resultado=COMMIT_DO_RESULTADO, dia=data(d["decisao"], lang),
                          commit_script=e["commit"], sha_tabela=e["tabela_sha256"], quando=e["inicio_utc"],
                          tabela=tabela, igual=IGUAL[lang] if d["corrigido"] == d["registrado"] else "") + (
        COMMITS_SEM_CONTAGENS[lang].format(congelamento=COMMIT_DO_CONGELAMENTO, resultado=COMMIT_DO_RESULTADO,
                                           commit_script=e["commit"])
        if c is None or m is None else render_contagens(d, c, m, lang, sha_sub or _sha_do_submissions()))  # fmt: skip


def documentos() -> dict[str, str]:
    """Os documentos em PT e EN a partir dos JSON (o da contagem corrigida, o das contagens e o da divisão por tag)."""
    d = json.loads(SAIDA.read_text(encoding="utf-8"))
    c = json.loads(CONTAGENS.read_text(encoding="utf-8"))
    m = json.loads(MINORITARIOS.read_text(encoding="utf-8"))
    return {lang: render(d, lang, c, m=m) for lang in DOCS}


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=RAIZ, capture_output=True, text=True, check=True).stdout.strip()


def main(argv: list[str] | None = None) -> int:
    a = argparse.ArgumentParser(description="Contagem corrigida da descrição dos AAERs, depois do resultado.")
    modo = a.add_mutually_exclusive_group(required=True)
    modo.add_argument("--reproduzir", action="store_true", help="a restrição ligada: confere os números registrados")
    modo.add_argument("--corrigida", action="store_true", help="uma vez: a restrição desligada")
    modo.add_argument("--documentos", action="store_true", help="regrava os documentos a partir dos JSON")
    args = a.parse_args(argv)
    if args.documentos:
        for lang, texto in documentos().items():
            DOCS[lang].write_text(texto, encoding="utf-8")
        print("documentos regravados a partir dos JSON")
        return 0
    s = ler_tabela()
    firmas, ligacoes = rotulos.tabelas()
    reproduzido = contagem(s, firmas, ligacoes, restricao=True)
    if reproduzido != registrado():
        raise SystemExit(f"a restrição ligada não reproduz os números registrados: {reproduzido} != {registrado()}")
    if args.reproduzir:
        print("a restrição ligada reproduz os números registrados:", reproduzido)
        return 0
    if SAIDA.exists():
        raise SystemExit(f"{SAIDA} já existe: a contagem corrigida roda uma vez")
    if _git("status", "--porcelain", "--untracked-files=no", "--", "chiocca") != "":
        raise SystemExit("há mudança local em chiocca/: commite o script e o teste antes da contagem corrigida")
    inicio = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "")
    d = {"o_que_e": "contagem corrigida da descrição dos AAERs, depois do resultado e não registrada (decisão de "
         "Roberto de 29/11/2026); o registrado continua sendo o oficial",
         "decisao": "2026-11-29", "registrado": registrado(),
         "corrigido": contagem(s, firmas, ligacoes, restricao=False),
         "execucao": {"commit": _git("rev-parse", "HEAD"), "inicio_utc": inicio,
                      "tabela_sha256": sec.sha256(estudo.TABELA), "era_py_sha256": sec.sha256(rotulos.RODA)}}  # fmt: skip
    SAIDA.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for lang, caminho in DOCS.items():
        caminho.write_text(render(d, lang), encoding="utf-8")
    print(f"gravado em {SAIDA.relative_to(RAIZ)} e nos documentos em PT e EN")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
