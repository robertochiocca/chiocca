"""A nota posterior dos relatórios curtos do BR-EXP-006, do BR-EXP-007 e do BR-EXP-008 (pedida por Roberto em
26/12/2026): como os 80% da regra dos motivos foram lidos, a parte dos casos com o motivo declarado e em quantos casos a
diferença entre a leitura do agente e a do programa mudaria a conta.

Só lê `docs/motivos_numeros.json`, de onde sai a página `docs/motivos.md`, já com a máscara. Não calcula nada: onde a
página esconde a porcentagem, a nota diz que ela fica oculta e mostra as contagens que a página mostra."""

from __future__ import annotations

import json
from collections.abc import Mapping
from typing import Any

from chiocca.base import RAIZ
from chiocca.formato import inteiro, pct
from chiocca.v2 import motivos
from chiocca.v2.motivos_textos import valor

NUMEROS = RAIZ / "docs" / "motivos_numeros.json"
ANUAL, ESCOLHA, MEDIDA = "anual_2010_2016", "trimestre_2011_2016", "trimestre_2018_2022"
COMECO = {
    "pt": "**Nota posterior, pedida por Roberto em 26/12/2026: como os motivos foram contados.** A [regra dos "
    "motivos](../../../regra-dos-motivos.md) pede que pelo menos 80% dos casos sejam lidos e classificados, e conta o "
    "“não declarado” como classificado. Ela foi enviada antes de ler qualquer caso, e Roberto aceitou essa leitura em "
    "26/12/2026. Nenhum resultado foi calculado com a outra, a que só contaria quem declarou o motivo. Os números "
    "desta nota são os da página [Por que os números mudaram](../../../motivos.md), com a máscara dela, e nada foi "
    "recalculado.",
    "en": "**Later note, asked for by Roberto on 2026-12-26: how the reasons were counted.** The [reasons "
    "rule](../../../reasons-rule.md) asks for at least 80% of the cases to be read and classified, and counts “not "
    "stated” as classified. It was sent before reading any case, and Roberto accepted this reading on 2026-12-26. No "
    "result was computed with the other one, which would count only those that stated the reason. The numbers in this "
    "note are those of the page [Why the numbers changed](../../../reasons.md), with its mask, and nothing was "
    "recomputed.",
}
MEIO = {
    "BR-EXP-006": {
        "pt": "**Com o motivo declarado:** {e_parte} dos {e_casos} casos de 2011 a 2016, os da escolha. Nos {m_casos} "
        "de 2018 a 2022, os da medida, a página não mostra a porcentagem, por causa da máscara: {m_sem} não têm o "
        "motivo declarado, e {m_nao_lidos} não foram lidos.",
        "en": "**With the reason stated:** {e_parte} of the {e_casos} cases of 2011 to 2016, those of the choice. In "
        "the {m_casos} of 2018 to 2022, those of the measurement, the page does not show the percentage, because of "
        "the mask: {m_sem} do not have the reason stated, and {m_nao_lidos} were not read.",
    },
    "BR-EXP-007": {
        "pt": "**Com o motivo declarado:** a página não mostra a porcentagem, por causa da máscara. Dos {d_casos} "
        "casos de DFP entregue de novo, de 2012 a 2022, {d_muda} têm um motivo que muda número, nota ou relatório do "
        "auditor, e {d_forma}, um motivo só de forma. Nos outros, o motivo não foi declarado ou, em {d_nao_lidos}, "
        "não foi lido.",
        "en": "**With the reason stated:** the page does not show the percentage, because of the mask. Of the "
        "{d_casos} cases of a DFP filed again, from 2012 to 2022, {d_muda} have a reason that changes a number, a "
        "note or the auditor's report, and {d_forma}, a reason of form only. In the others, the reason was not stated "
        "or, in {d_nao_lidos}, was not read.",
    },
    "BR-EXP-008": {
        "pt": "**Com o motivo declarado:** nas {a_casos} quedas anuais de 2010 a 2016, a página não mostra a "
        "porcentagem, por causa da máscara: {a_norma} são por norma ou política contábil nova, {a_erro}, por correção "
        "de erro, e {a_outro}, por outro motivo. Nos {e_casos} casos de trimestre para menos, de 2011 a 2016, são "
        "{e_parte}.",
        "en": "**With the reason stated:** in the {a_casos} annual falls of 2010 to 2016, the page does not show the "
        "percentage, because of the mask: {a_norma} are for a new accounting standard or policy, {a_erro}, for the "
        "correction of an error, and {a_outro}, for another reason. In the {e_casos} cases of a quarter restated "
        "downward, from 2011 to 2016, it is {e_parte}.",
    },
}
DIFERENCA = {
    "pt": "**O agente e o programa:** o agente leu os textos, e um programa classificou os mesmos textos só por "
    "palavras. Em {onde}, a diferença entre os dois mudaria se o caso conta. Vale a leitura do agente.",
    "en": "**The agent and the program:** the agent read the texts, and a program classified the same texts by words "
    "only. In {onde}, the difference between the two would change whether the case counts. The agent's reading stands.",
}
ONDE = {
    "BR-EXP-006": {
        "pt": "{e_dif} casos da escolha e em {m_dif} da medida",
        "en": "{e_dif} cases of the choice and in {m_dif} of the measurement",
    },
    "BR-EXP-007": {"pt": "{d_dif} casos", "en": "{d_dif} cases"},
    "BR-EXP-008": {
        "pt": "{a_dif} quedas anuais e em {e_dif} trimestres",
        "en": "{a_dif} annual falls and in {e_dif} quarters",
    },
}


def premissas(d: Mapping[str, Any]) -> list[str]:
    """As afirmações da nota que não valem no JSON: a leitura passou dos 80%, e a porcentagem com o motivo declarado só
    aparece no conjunto da escolha."""
    c = d["numero_corrigido"]["conjuntos"]
    casos = {
        "a leitura passou dos 80%": d["dfp_entregue_de_novo"]["serve"] and d["numero_corrigido"]["serve"],
        "só o conjunto da escolha mostra a parte com o motivo declarado": [
            x["parte_com_motivo_declarado"] is None
            for x in (d["dfp_entregue_de_novo"], c[ANUAL], c[MEDIDA], c[ESCOLHA])
        ]
        == [True, True, True, False],
    }
    return [k for k, vale in casos.items() if not vale]


def nota(id_: str, lang: str, d: Mapping[str, Any] | None = None) -> str:
    """A nota do relatório curto da ficha, com os números já mascarados de `docs/motivos_numeros.json`."""
    d = json.loads(NUMEROS.read_text(encoding="utf-8")) if d is None else d
    if problemas := premissas(d):
        raise ValueError(f"a nota dos motivos não vale: {'; '.join(problemas)}")
    dfp, conjuntos = d["dfp_entregue_de_novo"], d["numero_corrigido"]["conjuntos"]
    a, e, m = (conjuntos[k] for k in (ANUAL, ESCOLHA, MEDIDA))
    da_dfp, da_queda, da_medida = (x["por_exercicio"][motivos.TOTAL] for x in (dfp, a, m))
    n = {
        "d_casos": inteiro(dfp["casos"], lang), "d_muda": valor(da_dfp["muda_numero_nota_ou_relatorio"], lang),
        "d_forma": valor(da_dfp["so_forma"], lang), "d_nao_lidos": valor(dfp["nao_lidos"], lang),
        "a_casos": inteiro(a["casos"], lang), "a_norma": valor(da_queda["norma_ou_politica_nova"], lang),
        "a_erro": valor(da_queda["correcao_de_erro"], lang), "a_outro": valor(da_queda["outro_motivo"], lang),
        "e_casos": inteiro(e["casos"], lang), "e_parte": pct(e["parte_com_motivo_declarado"], lang),
        "m_casos": inteiro(m["casos"], lang), "m_sem": valor(da_medida["nao_declarado"], lang),
        "m_nao_lidos": valor(m["nao_lidos"], lang),
        **{f"{k}_dif": valor(x["duas_leituras"]["discordam_sobre_contar"], lang)
           for k, x in (("d", dfp), ("a", a), ("e", e), ("m", m))},
    }  # fmt: skip
    onde = ONDE[id_][lang].format(**n)
    return " ".join([COMECO[lang], MEIO[id_][lang].format(**n), DIFERENCA[lang].format(onde=onde)])
