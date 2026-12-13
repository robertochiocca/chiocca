"""Contagens dos achados BR-14 e BR-15 da auditoria (decisão de Roberto de 09/12/2026): só leitura e contagem.

- **BR-14:** nas contas da DVA que o v2 lê (`chiocca/v2/motor_v2/dva.py`: 7.04.01, 7.05.01 ou 7.07.01 com
  "deprecia" no nome, colunas ÚLTIMO e PENÚLTIMO), quantas empresa-anos têm a mesma conta e coluna mais de uma vez na
  mesma demonstração (mesmo tipo e versão), só com valores iguais ou com ao menos uma repetição de valores diferentes;
  e, destas, em quantas a repetição de valores diferentes está na conta que `dva.depreciacao` escolhe (a de maior
  preferência presente na coluna), onde vale a primeira linha do arquivo.
- **BR-15:** quantas empresa-anos têm as duas DFCs (`DFC_MI` e `DFC_MD`) na mesma versão e tipo, e em quantas a mesma
  conta aparece nas duas.

A DVA não está no armazém (`chiocca.v2.armazem` guarda BPA, BPP, DRE e as duas DFCs): é lida pelo leitor congelado
do v2 (`dva.le`, que passa pelo lacre do v2). As DFCs são lidas por `cvm.Fontes.contas_abertas`, a mesma leitura com
que o armazém é montado. Nos dois casos, com o lacre (`garantir_liberado`) e só as versões entregues até
`DATA_REFERENCIA_MAXIMA`, pelo mesmo filtro do armazém (a data de recebimento no índice da DFP do mesmo zip). Cada
zip é conferido pelo SHA-256 antes de ser lido: contra o manifesto, quando há um; sem manifesto, o SHA-256 fica
registrado na saída. O BR-15 é conferido também no armazém da mudança 5 (`data/armazem_mudanca5`, montado com o lacre e
o mesmo filtro de data), que guarda, além das contas dos dados abertos, as do cache do ENET. Não calcula escore,
alerta nem lista, não lê o estudo 2 e não muda nenhum arquivo registrado.

A saída tem só contagens por exercício, com a máscara das células pequenas (1 a 4 aparecem como "menos de 5"), sem
nome, CNPJ, código ou valor.

É uma conferência do v2 fora do pacote, como `motor_v2_br12.py`: o pacote congelado não a importa.

Uso: python -m chiocca.v2.motor_v2_br14_br15   (escreve docs/auditoria/contagem_br14_br15.json)
"""

from __future__ import annotations

import csv
import hashlib
import json
from datetime import date
from pathlib import Path
from typing import Any

import pandas as pd

from chiocca.base import BRUTOS, CACHE_ENET, RAIZ
from chiocca.cvm import Fontes
from chiocca.texto import normaliza
from chiocca.v2.lacre import DATA_REFERENCIA_MAXIMA, garantir_liberado
from chiocca.v2.mapa_do_dinheiro import PASTA_ARMAZEM
from chiocca.v2.motor_v2 import dva
from chiocca.variaveis import PENULTIMO, ULTIMO

SAIDA = RAIZ / "docs" / "auditoria" / "contagem_br14_br15.json"
MANIFESTO_BR03 = RAIZ / "data" / "manifesto_brutos.csv"
MANIFESTO_0812 = RAIZ / "data" / "mudanca5_manifesto.csv"
PASTA_0812 = BRUTOS.parent / "cvm_2026-12-08"
# (nome, pasta, manifesto, exercícios): os bytes do lacre do v2 (manifesto do BR-03) onde batem; em 2022 e 2023 eles
# não estão aqui, e a contagem vai nas cópias de 23/11/2026 (sem manifesto versionado) e nas de 08/12/2026.
FONTES: tuple[tuple[str, Path, Path | None, tuple[int, ...]], ...] = (
    ("bytes_do_lacre_br03", BRUTOS, MANIFESTO_BR03, tuple(range(2010, 2022))),
    ("copias_de_23_11_2026", BRUTOS, None, (2022, 2023)),
    ("copias_de_08_12_2026", PASTA_0812, MANIFESTO_0812, (2022, 2023)),
)


class ArquivoNaoConfere(ValueError):
    """Zip com SHA-256 diferente do manifesto: não é lido."""


def mascara(n: int) -> int | str:
    """Contagens de empresas-anos de 1 a 4 não aparecem (regra das células pequenas)."""
    return "menos de 5" if 0 < n < 5 else n


def sha256(caminho: Path) -> str:
    h = hashlib.sha256()
    with caminho.open("rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def _manifesto(caminho: Path) -> dict[str, str]:
    with caminho.open(encoding="utf-8", newline="") as f:
        return {r["arquivo"]: r["sha256"] for r in csv.DictReader(f)}


def entregues_ate(indice: pd.DataFrame, maxima: date = DATA_REFERENCIA_MAXIMA) -> set[tuple[str, str, int]]:
    """As versões (cd_cvm, dt_refer, versão) do índice da DFP entregues até a data máxima. O armazém deixa sem contas a
    versão cuja última data de recebimento passa da data máxima; aqui, essas ficam de fora da contagem."""
    receb = indice.groupby(["cd_cvm", "DT_REFER", "versao"]).dt_receb.max()
    return {(str(cd), str(dt), int(v)) for (cd, dt, v), r in receb.items() if r <= maxima}


def _dentro(chaves: list[tuple[str, str, int]], validas: set[tuple[str, str, int]], indice: pd.DataFrame) -> list[bool]:
    """Quais versões entram: as entregues até a data máxima; a versão fora do índice entra, como no armazém."""
    no_indice = set(zip(indice.cd_cvm.astype(str), indice.DT_REFER.astype(str), indice.versao.astype(int)))
    return [k in validas or k not in no_indice for k in chaves]


def contar_br14(linhas: pd.DataFrame) -> dict[str, int]:
    """Por empresa-ano (código CVM), nas linhas da DVA que `dva.depreciacao` lê: a mesma conta e coluna mais de uma vez
    na mesma demonstração (código, data de referência, tipo e versão), só com valores iguais ou com algum valor
    diferente, e a repetição de valores diferentes na conta escolhida. Sem rótulo."""
    casa = linhas.cd_conta.isin(dva.CONTAS_DEPRECIACAO) & linhas.ds_conta.map(normaliza).str.contains("deprecia")
    d = linhas[casa & linhas.ordem.isin([ULTIMO, PENULTIMO])]
    chave = [*dva.CHAVE, "ordem", "cd_conta"]
    g = d.groupby(chave, dropna=False).valor.agg(["size", "nunique"]).reset_index()
    repetidas = g[g["size"] > 1]
    diferentes = repetidas[repetidas["nunique"] > 1]
    preferencia = {c: i for i, c in enumerate(dva.CONTAS_DEPRECIACAO)}
    escolhida = d.assign(p=d.cd_conta.map(preferencia)).groupby([*dva.CHAVE, "ordem"]).p.min().reset_index()
    escolhida["cd_conta"] = escolhida.p.map(dict(enumerate(dva.CONTAS_DEPRECIACAO)))
    na_escolhida = diferentes.merge(escolhida[chave], on=chave)
    com_diferentes = set(diferentes.cd_cvm)
    return {
        "empresas_anos_com_a_dva_lida": int(d.cd_cvm.nunique()),
        "com_repeticao_so_de_valores_iguais": len(set(repetidas.cd_cvm) - com_diferentes),
        "com_repeticao_de_valores_diferentes": len(com_diferentes),
        "com_valores_diferentes_na_conta_escolhida": int(na_escolhida.cd_cvm.nunique()),
    }


def contar_br15(contas: dict[tuple[str, str, str], pd.DataFrame]) -> dict[str, int]:
    """Por empresa-ano (código CVM): as duas DFCs na mesma versão e tipo, e a mesma conta nas duas. Sem rótulo."""
    duas, mesma = set(), set()
    for (cd, _, _), g in contas.items():
        mi = set(g.loc[g.demonstracao == "DFC_MI", "cd_conta"])
        md = set(g.loc[g.demonstracao == "DFC_MD", "cd_conta"])
        if mi and md:
            duas.add(cd)
            if mi & md:
                mesma.add(cd)
    return {"empresas_anos_com_as_duas_dfcs": len(duas), "com_a_mesma_conta_nas_duas": len(mesma)}


def conferencia_no_armazem(pasta: Path = PASTA_ARMAZEM) -> dict[str, Any]:
    """BR-15 no armazém da mudança 5, por origem das contas com valor (dados abertos e ENET; as versões só com
    metadados não têm contas): as empresa-anos (código CVM e exercício) com alguma DFC, com `DFC_MI` e `DFC_MD` na
    mesma versão e tipo, e com a mesma conta nas duas. No ENET, a DFC vem numa demonstração só (`DFC`), a que
    `base.como_era` dá um método. Sem rótulo."""
    arquivo = pasta / "contas.parquet"
    colunas = ["cd_cvm", "dt_refer", "versao", "tipo", "demonstracao", "cd_conta", "exercicio", "origem"]
    c = pd.read_parquet(arquivo, columns=colunas)
    c = c[c.demonstracao.isin(["DFC_MI", "DFC_MD", "DFC"]) & c.cd_conta.notna()]
    c = c.assign(mi=c.demonstracao == "DFC_MI", md=c.demonstracao == "DFC_MD")
    chave = ["cd_cvm", "dt_refer", "versao", "tipo"]
    por_origem = {}
    for origem, g in c.groupby("origem"):
        por_doc = g.groupby(chave)
        duas = por_doc.mi.transform("any") & por_doc.md.transform("any")
        por_conta = g.groupby([*chave, "cd_conta"])
        mesma = por_conta.mi.transform("any") & por_conta.md.transform("any")
        por_origem[str(origem)] = {
            "empresas_anos_com_dfc": len(g[["cd_cvm", "exercicio"]].drop_duplicates()),
            "empresas_anos_com_as_duas_dfcs": len(g.loc[duas, ["cd_cvm", "exercicio"]].drop_duplicates()),
            "com_a_mesma_conta_nas_duas": len(g.loc[mesma, ["cd_cvm", "exercicio"]].drop_duplicates()),
        }
    return {
        "arquivo": arquivo.relative_to(RAIZ).as_posix() if arquivo.is_relative_to(RAIZ) else arquivo.name,
        "sha256": sha256(arquivo),
        "exercicios": [int(c.exercicio.min()), int(c.exercicio.max())],
        "por_origem": por_origem,
    }


def conta_exercicio(pasta: Path, ano: int, manifesto: dict[str, str] | None) -> dict[str, Any]:
    """As contagens de um exercício, de um zip conferido. Só exercícios liberados pelo lacre."""
    garantir_liberado(ano)
    zdfp = pasta / f"dfp_cia_aberta_{ano}.zip"
    h = sha256(zdfp)
    if manifesto is not None and manifesto.get(zdfp.name) != h:
        raise ArquivoNaoConfere(f"{zdfp.name}: SHA-256 diferente do manifesto")
    fontes = Fontes(pasta, CACHE_ENET)
    indice = fontes.indice_dfp(ano)
    validas = entregues_ate(indice)
    linhas = dva.le(pasta, ano)
    chaves = list(zip(linhas.cd_cvm.astype(str), linhas.dt_refer.astype(str), linhas.versao.astype(int)))
    linhas_dva = linhas[_dentro(chaves, validas, indice)]
    todas = fontes.contas_abertas(ano)
    docs = list(todas)
    entram = _dentro([(str(k[0]), str(k[1]), int(todas[k].versao.iloc[0])) for k in docs], validas, indice)
    contas = {k: todas[k] for k, e in zip(docs, entram) if e}
    return {"arquivo": zdfp.name, "sha256": h, "br14": contar_br14(linhas_dva), "br15": contar_br15(contas)}


def contagem() -> dict[str, Any]:
    linhas = []
    for nome, pasta, manifesto, anos in FONTES:
        m = _manifesto(manifesto) if manifesto is not None else None
        for ano in anos:
            r = conta_exercicio(pasta, ano, m)
            linhas.append({"exercicio": ano, "fonte": nome, "arquivo": r["arquivo"], "sha256": r["sha256"],
                           "br14": {k: mascara(v) for k, v in r["br14"].items()},
                           "br15": {k: mascara(v) for k, v in r["br15"].items()}})  # fmt: skip
    return {
        "descricao": "Contagens dos achados BR-14 e BR-15 (decisão de Roberto de 09/12/2026), por exercício. Só "
        "agregados: sem nome, CNPJ, código ou valor. 2010 a 2021: os bytes do lacre do v2 (manifesto do BR-03). "
        "2022 e 2023: as cópias de 23/11/2026 e de 08/12/2026, que não são os bytes do lacre.",
        "data_maxima_das_versoes": DATA_REFERENCIA_MAXIMA.isoformat(),
        "manifestos": {"bytes_do_lacre_br03": "data/manifesto_brutos.csv", "copias_de_23_11_2026": None,
                       "copias_de_08_12_2026": "data/mudanca5_manifesto.csv"},  # fmt: skip
        "linhas": linhas,
        "br15_no_armazem": _mascarado(conferencia_no_armazem()),
    }


def _mascarado(c: dict[str, Any]) -> dict[str, Any]:
    return {**c, "por_origem": {o: {k: mascara(v) for k, v in x.items()} for o, x in c["por_origem"].items()}}


CAMPOS_BR14 = (
    "empresas_anos_com_a_dva_lida",
    "com_repeticao_so_de_valores_iguais",
    "com_repeticao_de_valores_diferentes",
    "com_valores_diferentes_na_conta_escolhida",
)
ARQUIVOS_DA_TABELA = {
    "pt": {"bytes_do_lacre_br03": "bytes do lacre do v2 (manifesto do BR-03)",
           "copias": "cópias de 23/11/2026 e de 08/12/2026, não os bytes do lacre (a mesma contagem nas duas)"},
    "en": {"bytes_do_lacre_br03": "v2 seal bytes (BR-03 manifest)",
           "copias": "copies of 2026-11-23 and 2026-12-08, not the seal bytes (the same count in both)"},
}  # fmt: skip


def celula(v: int | str, idioma: str) -> str:
    """Uma contagem no formato do documento: milhar com ponto em PT e vírgula em EN; a máscara traduzida."""
    if isinstance(v, str):
        return v if idioma == "pt" else "fewer than 5"
    return f"{v:,}".replace(",", "." if idioma == "pt" else ",")


def linhas_da_tabela_br14(c: dict[str, Any], idioma: str) -> list[str]:
    """As linhas da tabela do BR-14 no registro de achados, uma por exercício, geradas do JSON da contagem. Nos
    exercícios contados em duas cópias, a linha só existe se as duas derem a mesma contagem."""
    por_ano: dict[int, list[dict[str, Any]]] = {}
    for x in c["linhas"]:
        por_ano.setdefault(x["exercicio"], []).append(x)
    out = []
    for ano, xs in sorted(por_ano.items()):
        if any(x["br14"] != xs[0]["br14"] for x in xs):
            raise ValueError(f"{ano}: as cópias dão contagens diferentes")
        fonte = xs[0]["fonte"] if len(xs) == 1 else "copias"
        celulas = " | ".join(celula(xs[0]["br14"][k], idioma) for k in CAMPOS_BR14)
        out.append(f"| {ano} | {ARQUIVOS_DA_TABELA[idioma][fonte]} | {celulas} |")
    return out


def main() -> None:
    c = contagem()
    SAIDA.write_text(json.dumps(c, ensure_ascii=False, indent=1, allow_nan=False) + "\n", encoding="utf-8")
    print(SAIDA)


if __name__ == "__main__":
    main()
