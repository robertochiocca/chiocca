"""A amostra das notas explicativas: quanto o leitor que já existe consegue ler (item 5b da decisão de Roberto de
25/12/2026). Nenhum alerta, sinal ou candidata entra aqui, e nada é cruzado com desfecho nenhum.

    python -m chiocca.v2.dados_novos_notas baixar --dados-brutos PASTA --privados CLONE   # sorteia, baixa e guarda
    python -m chiocca.v2.dados_novos_notas contar --privados CLONE                        # lê as guardadas e conta

**A regra do sorteio, escrita e enviada antes dele.**
- A população: as DFPs das não financeiras avaliadas pelo motor v1 no estudo 1, de 2010 a 2022, cada uma na versão
  pública na data de corte dela. Os exercícios de 2023 em diante são os novos e ficam fora.
- A amostra: as `TAMANHO` DFPs de menor SHA-256 do texto "semente|número do documento no ENET", com a semente `SEMENTE`.
  Qualquer pessoa refaz a conta sem este código.
- Nenhum documento é trocado depois do sorteio. O que o ENET recusar ou não tiver entra na conta como não lido.

**O que se conta, também escrito antes de ler:** quantos documentos foram baixados; em quantos o leitor extrai o texto;
em quantos ele acha a nota de partes relacionadas (toda companhia com parte relacionada tem de trazê-la) e cada campo do
item 18 do CPC 05 (R1); em quantos a expressão "partes relacionadas" está no texto sem o leitor achar a nota; e em
quantos há menção a risco sacado. Não há gabarito: a conta mede alcance, não acerto.

**O que entrou depois da primeira contagem:** em quantos documentos lidos o texto é ilegível, porque o arquivo troca as
letras. O leitor não percebe, e a primeira contagem achou um caso.

O leitor é o congelado em uso (`chiocca.v2.leitor_f1_2.ler`), sem mudar nada nele. O relatório do auditor não é baixado
nem lido (achado BR-21). Os PDFs podem trazer nome de pessoa e ficam só no `chiocca-dados-privados`; daqui só saem
contagens e a lista dos números sorteados.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter
from collections.abc import Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from math import sqrt
from pathlib import Path
from statistics import median
from typing import Any

import pandas as pd

from chiocca import base, enet_guardado
from chiocca.v2 import republicacoes
from chiocca.v2.leitor_f1_2 import ler

SEMENTE = 20261225
TAMANHO = 100
ULTIMO_EXERCICIO = republicacoes.EXERCICIOS.stop - 1  # 2022
DESTINO = base.RAIZ / "docs" / "dados_novos_notas.json"
PERIODOS = {"2010-2013": range(2010, 2014), "2014-2018": range(2014, 2019), "2019-2022": range(2019, 2023)}
SITUACOES = ("guardada", "sem_o_grupo", "recusada")
EXPRESSAO = re.compile(r"partes\s+relacionadas", re.IGNORECASE)
COMUNS = frozenset("a as com da das de do dos e em na no o os para por que".split())
MINIMO_DE_COMUNS = 0.05  # num texto em português, cerca de 3 em cada 10 palavras são destas
COLUNAS = ["exercicio", "cd_cvm", "dt_refer", "num_doc"]


# ----------------------------------------------------------------------------------------------------------------------
# O sorteio


def populacao(avaliadas: pd.DataFrame, tabela: pd.DataFrame) -> pd.DataFrame:
    """As DFPs avaliadas, com o número do documento da versão usada: só a identificação."""
    if len(avaliadas) and int(avaliadas.exercicio.max()) > ULTIMO_EXERCICIO:
        raise ValueError(f"a população das notas para em {ULTIMO_EXERCICIO}: os exercícios seguintes são os novos")
    p = avaliadas.merge(tabela[COLUNAS], on=COLUNAS[:3], how="left")[COLUNAS]
    if p.num_doc.isna().any():
        raise ValueError("há DFP avaliada sem o número do documento")
    return p


def chave(num_doc: str) -> str:
    return hashlib.sha256(f"{SEMENTE}|{num_doc}".encode()).hexdigest()


def sorteia(p: pd.DataFrame) -> pd.DataFrame:
    """As `TAMANHO` DFPs de menor SHA-256 da semente com o número do documento, na ordem desse SHA-256."""
    if p.num_doc.duplicated().any():
        raise ValueError("número de documento repetido na população")
    com_chave = p.assign(chave=[chave(str(n)) for n in p.num_doc])
    return com_chave.sort_values("chave").head(TAMANHO).drop(columns="chave").reset_index(drop=True)


def amostra() -> tuple[int, pd.DataFrame]:
    """O tamanho da população e a amostra, das cópias guardadas do estudo 1 (só com o SHA-256 do inventário)."""
    republicacoes.confere_entradas(republicacoes.entradas_guardadas())
    p = populacao(republicacoes.le_avaliadas(), republicacoes.le_empresa_ano())
    return len(p), sorteia(p)


# ----------------------------------------------------------------------------------------------------------------------
# A leitura


def legivel(paginas: Sequence[str]) -> bool:
    """O texto extraído é português: pelo menos 1 em cada 20 palavras é das mais comuns da língua."""
    palavras = re.findall(r"[a-zà-ÿ]+", " ".join(paginas).lower())
    return sum(p in COMUNS for p in palavras) > MINIMO_DE_COMUNS * len(palavras)


def resumo(leitura: Mapping[str, Any], paginas: Sequence[str]) -> dict[str, Any]:
    """O que o leitor achou num documento, sem nenhum trecho."""
    notas, pr, rs = leitura["notas_explicativas"], leitura["partes_relacionadas"], leitura["risco_sacado"]
    lida = notas["status"] == "lido"
    risco = None
    if rs["encontrado"]:
        risco = "so_negada" if all(t["negacao"] for t in rs["trechos"]) else "afirmada"
    return {
        "lida": lida, "motivo": None if lida else pr["motivo"], "paginas": notas["paginas"],
        "legivel": legivel(paginas), "nota_de_partes": pr["nota"] is not None,
        "expressao_no_texto": any(EXPRESSAO.search(x) for x in paginas),
        "campos": sorted({c["rotulo"] for c in pr["campos_cpc05_18"]}), "condicoes": bool(pr["condicoes_de_mercado"]),
        "risco": risco,
    }  # fmt: skip


def le_um(caminho: Path) -> dict[str, Any]:
    pdf = caminho.read_bytes()
    return resumo(ler.ler(pdf, None, None, "pt"), ler.paginas_lidas(pdf))


# ----------------------------------------------------------------------------------------------------------------------
# A contagem


def intervalo(n: int, total: int) -> list[float]:
    """O intervalo de 95% de Wilson para uma proporção."""
    z, p = 1.959964, n / total
    meio, folga = p + z * z / (2 * total), z * sqrt(p * (1 - p) / total + z * z / (4 * total * total))
    return [round((meio - folga) / (1 + z * z / total), 3), round((meio + folga) / (1 + z * z / total), 3)]


def _parte(n: int, total: int) -> dict[str, Any]:
    return {"n": n, "de": total, "parte": round(n / total, 3), "intervalo_95": intervalo(n, total)}


def mascara(n: int) -> int | str:
    """A máscara do projeto: 0 fica 0; de 1 a 4, "menos de 5"."""
    return "menos de 5" if 0 < n < 5 else n


def conta(linhas: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Os totais da amostra. Cada linha: o exercício, a situação do download e o resumo da leitura (ou None)."""
    total = len(linhas)
    lidas = [x for x in linhas if x["leitura"] and x["leitura"]["lida"]]
    ls = [x["leitura"] for x in lidas]
    nao_lidas = Counter(str(x["leitura"]["motivo"]) for x in linhas if x["leitura"] and not x["leitura"]["lida"])
    risco = Counter(x["risco"] for x in ls if x["risco"])
    situacoes = Counter(x["situacao"] for x in linhas)
    por_periodo = {}
    for nome, anos in PERIODOS.items():
        dentro = [x for x in linhas if x["exercicio"] in anos]
        lidas_no_periodo = [x["leitura"] for x in dentro if x["leitura"] and x["leitura"]["lida"]]
        com_nota = sum(x["nota_de_partes"] for x in lidas_no_periodo)
        por_periodo[nome] = {"documentos": len(dentro), "lidas": len(lidas_no_periodo),
                             "com_a_nota_de_partes_relacionadas": com_nota}  # fmt: skip
    return {
        "documentos": total, "situacoes": {s: situacoes.get(s, 0) for s in SITUACOES},
        "lidas": _parte(len(ls), total), "nao_lidas_por_motivo": dict(sorted(nao_lidas.items())),
        "lidas_com_o_texto_ilegivel": sum(not x["legivel"] for x in ls),
        "paginas_na_mediana": median(x["paginas"] for x in ls) if ls else None,
        "com_a_nota_de_partes_relacionadas": _parte(sum(x["nota_de_partes"] for x in ls), total),
        "sem_a_nota_mas_com_a_expressao_no_texto": sum(x["expressao_no_texto"] and not x["nota_de_partes"] for x in ls),
        "campos_do_item_18": {k: mascara(n) for k, n in sorted(Counter(c for x in ls for c in x["campos"]).items())},
        "com_a_frase_sobre_condicoes_de_mercado": mascara(sum(x["condicoes"] for x in ls)),
        "risco_sacado": {"com_mencao": mascara(risco.total()), "so_negada": mascara(risco["so_negada"])},
        "por_periodo": por_periodo,
    }  # fmt: skip


# ----------------------------------------------------------------------------------------------------------------------


def baixa(dados_brutos: Path, privados: Path) -> dict[str, Any]:
    """Sorteia, baixa e guarda no privado o que falta, e devolve o registro do sorteio."""
    n, a = amostra()
    r = enet_guardado.guarda_notas(a.num_doc.tolist(), dados_brutos, privados)
    situacao = dict.fromkeys([*r["ja_guardadas"], *r["novas"]], "guardada")
    situacao |= dict.fromkeys(r["sem_o_grupo"], "sem_o_grupo")
    situacao |= {x["num_doc"]: "recusada" for x in r["recusadas"]}
    return {
        "o_que_e": "a amostra sorteada das notas explicativas para medir quanto o leitor em uso consegue ler; nenhum "
        "alerta, sinal ou candidata, e nada cruzado com desfecho",
        "gerado_por": "python -m chiocca.v2.dados_novos_notas",
        "regra": f"as {TAMANHO} DFPs de menor SHA-256 de 'semente|número do documento'",
        "semente": SEMENTE, "populacao": n, "exercicios": [republicacoes.EXERCICIOS.start, ULTIMO_EXERCICIO],
        "ja_guardadas_antes": len(r["ja_guardadas"]),
        "amostra": [{"num_doc": str(n), "exercicio": int(e), "situacao": situacao[str(n)]}
                    for n, e in zip(a.num_doc, a.exercicio, strict=True)],
    }  # fmt: skip


def grava(d: Mapping[str, Any]) -> None:
    DESTINO.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("comando", choices=("baixar", "contar"))
    ap.add_argument("--dados-brutos", type=Path)
    ap.add_argument("--privados", type=Path, required=True)
    a = ap.parse_args(argv)
    if a.comando == "baixar":
        if a.dados_brutos is None:
            ap.error("o download é registrado no dados-brutos: passe --dados-brutos PASTA")
        d = baixa(a.dados_brutos, a.privados)
        grava(d)
        print(json.dumps(Counter(x["situacao"] for x in d["amostra"])))
        return 0
    d = json.loads(DESTINO.read_text(encoding="utf-8"))
    copias = enet_guardado.notas_guardadas(a.privados)
    guardadas = [x for x in d["amostra"] if x["situacao"] == "guardada"]
    with ProcessPoolExecutor() as ex:
        resumos = ex.map(le_um, [copias[x["num_doc"]] for x in guardadas])
        lidas = {x["num_doc"]: r for x, r in zip(guardadas, resumos, strict=True)}
    d["contagem"] = conta([{**x, "leitura": lidas.get(x["num_doc"])} for x in d["amostra"]])
    grava(d)
    print(json.dumps(d["contagem"], ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
