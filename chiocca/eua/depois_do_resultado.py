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

Uso: python -m chiocca.eua.depois_do_resultado --reproduzir   (a restrição ligada: confere os números registrados)
     python -m chiocca.eua.depois_do_resultado --corrigida    (uma vez: grava o JSON e os documentos em PT e EN)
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
from chiocca.formato import data, inteiro

COLUNAS = ["cd_cvm", "periodo", "amostra", "avaliada", "em_alerta", "avaliada_v2", "em_alerta_v2", "alerta_regra_boba"]
SAIDA = RAIZ / "docs" / "eua_depois_do_resultado.json"
DOCS = {"pt": RAIZ / "docs" / "eua-depois-do-resultado.md", "en": RAIZ / "docs" / "en" / "us-after-the-result.md"}
CHAVES = ("casos_com_anos_afetados", "casos_com_empresa_ano_calculada", "casos_com_nao_financeira_avaliada_pelo_v1",
          "casos_em_alerta_v1", "casos_em_alerta_v2", "casos_em_alerta_regra_boba")  # fmt: skip
COMMIT_DO_CONGELAMENTO = "dd9b662e1f2d52355722b6fe102d7e5515782115"
COMMIT_DO_RESULTADO = "9be6a9777f6994826f4aaeb38ae1c55e9d0733e8"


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

## 2. Os commits

- Código congelado: `{congelamento}`; resultado registrado: `{resultado}`; script e teste da reprodução: `{commit_script}`; contagem corrigida e este documento: o commit que introduz `docs/eua_depois_do_resultado.json`.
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

## 2. The commits

- Frozen code: `{congelamento}`; registered result: `{resultado}`; script and reproduction test: `{commit_script}`; corrected count and this document: the commit that introduces `docs/eua_depois_do_resultado.json`.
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


def render(d: dict[str, Any], lang: str) -> str:
    tabela = "\n".join(f"| {NOMES[lang][k]} | {inteiro(d['registrado'][k], lang)} | {inteiro(d['corrigido'][k], lang)} |"
                       for k in CHAVES)  # fmt: skip
    e = d["execucao"]
    return T[lang].format(congelamento=COMMIT_DO_CONGELAMENTO, resultado=COMMIT_DO_RESULTADO, dia=data(d["decisao"], lang),
                          commit_script=e["commit"], sha_tabela=e["tabela_sha256"], quando=e["inicio_utc"],
                          tabela=tabela, igual=IGUAL[lang] if d["corrigido"] == d["registrado"] else "")  # fmt: skip


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=RAIZ, capture_output=True, text=True, check=True).stdout.strip()


def main(argv: list[str] | None = None) -> int:
    a = argparse.ArgumentParser(description="Contagem corrigida da descrição dos AAERs, depois do resultado.")
    modo = a.add_mutually_exclusive_group(required=True)
    modo.add_argument("--reproduzir", action="store_true", help="a restrição ligada: confere os números registrados")
    modo.add_argument("--corrigida", action="store_true", help="uma vez: a restrição desligada")
    args = a.parse_args(argv)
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
