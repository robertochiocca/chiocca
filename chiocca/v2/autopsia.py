"""A autópsia da Americanas: os números, as citações e a rota da página do site (decisões de Roberto de 25/12/2026).

    python -m chiocca.v2.autopsia numeros --pdfs PASTA     # grava docs/autopsia_americanas_numeros.json

O texto (`chiocca.v2.autopsia_pagina`) mostra o que era público em 30/04/2022 e, à parte, o que mudou depois. É só o que
o produto já mostra: nenhuma candidata do laboratório é calculada para esta companhia, e nada aqui vira alerta. Os
números do Chiocca saem das duas investigações guardadas em `docs/exemplos/`, do resultado do estudo 1
(`docs/resultados_numeros.json`), do mapa do dinheiro publicado no gh-pages e, para os exercícios em que a companhia já
estava em alerta, do resultado do estudo 1 empresa a empresa, cada um com o SHA-256.

`numeros` também confere, com os PDFs dos fatos relevantes (`PASTA`, no `chiocca-dados-privados`), cada citação do texto
e os quatro valores que só eles trazem (`CITADOS`), e que nenhuma sequência de nome próprio dos documentos entrou no
texto. As citações conferidas ficam no JSON: o teste recusa uma página com outra citação.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
from collections.abc import Mapping
from datetime import date
from pathlib import Path
from typing import Any

import pandas as pd

from chiocca import varredura_de_nomes
from chiocca.base import RAIZ
from chiocca.sinais import mscore
from chiocca.v2 import autopsia_pagina, republicacoes, texto_em_blocos
from chiocca.v2.leitor.nomes import sequencias

COMPANHIA, EXERCICIO, CORTE, HOJE = "20990", 2021, "2022-04-30", "2024-12-31"
EPOCA, DEPOIS = (RAIZ / "docs" / "exemplos" / f"americanas_2021_em_{d}_pt.json" for d in (CORTE, HOJE))
ESTUDO_1 = RAIZ / "docs" / "resultados_numeros.json"
DESTINO = RAIZ / "docs" / "autopsia_americanas_numeros.json"
MAPA = f"mapa/{COMPANHIA}.json"  # no gh-pages, o site publicado
SINAIS = "resultados/sinais_empresa_ano.csv"
REVELACAO, PROPAGANDA = "1049072", "1112823"
AVISOS = ("858751", REVELACAO, "1050720", "1050925", PROPAGANDA, "1175633", "1260378")
CITADOS = {"inconsistencias": 20.0, "propaganda": 21.7, "compras": 18.4, "capital_de_giro": 2.2}  # em R$ bilhões
NO_DOCUMENTO = {  # onde cada valor citado está, e como o documento o escreve
    "inconsistencias": (REVELACAO, "R$ 20 bilhões", "R$ 20 billion"),
    "propaganda": (PROPAGANDA, "R$ 21,7 bilhões", "BRL 21.7 billion"),
    "compras": (PROPAGANDA, "R$ 18,4 bilhões", "BRL 18.4 billion"),
    "capital_de_giro": (PROPAGANDA, "R$ 2,2 bilhões", "BRL 2.2 billion"),
}
NAO_PESSOA = {"FATO RELEVANTE", "FATOS RELEVANTES", "MATERIAL FACT", "MATERIAL FACTS"}  # o detector os marca
ALERTAS = {"mscore": "alerta_mscore", "dpo": "alerta_dpo", "juro": "alerta_juro"}


# ----------------------------------------------------------------------------------------------------------------------
# Os números


def _le(caminho: Path) -> Any:
    return json.loads(caminho.read_text(encoding="utf-8"))


def _sha256(conteudo: bytes) -> str:
    return hashlib.sha256(conteudo).hexdigest()


def meses_entre(a: str, b: str) -> int:
    """Os meses inteiros entre duas datas."""
    x, y = date.fromisoformat(a), date.fromisoformat(b)
    return (y.year - x.year) * 12 + y.month - x.month - (y.day < x.day)


def quanto_cada_indice_somou(componentes: Mapping[str, Mapping[str, float]]) -> dict[str, float]:
    """O quanto cada índice afastou o M-score do valor neutro (todos os índices em 1 e o TATA em 0)."""
    return {
        k: round(c * (componentes[k]["valor"] - (0.0 if k == "TATA" else 1.0)), 3)
        for k, c in mscore.COEFICIENTES.items()
    }


def _sinais(r: Mapping[str, Any]) -> dict[str, Any]:
    return {
        "mscore": {"valor": r["m"]["valor"], "alerta": r["alerta_m"]},
        "dpo": {"valor": r["dpo"]["valor"], "alerta": r["alerta_dpo"]},
        "juro": {"valor": r["juro_spread"], "alerta": r["alerta_juro"]},
    }


def numeros_versionados() -> dict[str, Any]:
    """O que sai dos arquivos versionados: as duas investigações guardadas e o resultado do estudo 1."""
    epoca, hoje, estudo = _le(EPOCA), _le(DEPOIS), _le(ESTUDO_1)
    original, refeita, lasa = (estudo["americanas"][k] for k in ("original", "reapresentada", "base_lasa"))
    conta, antes, lasa_antes = original["contas_t"], original["contas_t1"], lasa["contas_t1"]
    mudou = {x["cd_conta"]: x for x in hoje["mudancas"]["comparativo_destacadas"]}
    achados = {x["sinal"]: x for x in epoca["achados"]["possivel_manipulacao"]}
    for nome, s in _sinais(original).items():  # a investigação guardada e o estudo 1 dizem o mesmo
        guardado = {"valor": achados[nome]["valor"]["valor"], "alerta": achados[nome]["alerta_v1"]}
        if round(guardado["valor"], 9) != round(s["valor"], 9) or guardado["alerta"] != s["alerta"]:
            raise ValueError(f"{nome}: a investigação guardada e o resultado do estudo 1 não dizem o mesmo")
    seguinte = next(d for d in hoje["o_que_se_sabia"]["documentos"] if d["tipo"] == "DFP" and d["exercicio"] == 2022)
    avisos = {d["id_documento"].split("-")[0]: d for d in hoje["o_que_se_sabia"]["fatos_e_comunicados"]["itens"]}
    serie = {s: dict(achados[s]["contexto"]["historico"]["serie"]) for s in ("mscore", "juro")}
    esperado = re.search(r"contra (\d+,\d+) esperados", " ".join(epoca["limites"]))
    assert esperado is not None
    limites = {"mscore": estudo["regras"]["corte_m"], "dpo": estudo["americanas"]["limite_dpo"],
               "juro": estudo["regras"]["spread_pp"]}  # fmt: skip
    dfp = epoca["exercicios"][0]
    taxa = estudo["taxa"]["nf"][str(EXERCICIO)]
    testado = epoca["como_o_motor_foi_testado"]
    return {
        "dfp": {str(EXERCICIO): {"entregue_em": dfp["dt_receb"], "documento": dfp["num_doc"]},
                "2022": {"entregue_em": seguinte["dt_receb"], "documento": seguinte["num_doc"]}},
        "meses_antes": meses_entre(CORTE, avisos[REVELACAO]["data_entrega"]),
        "auditor_sem_ressalva": epoca["parecer_e_auditor"]["relatorio_do_auditor"]["tipo"] == ["Sem Ressalva"],
        "contas": {
            "receita": conta["receita_liquida"], "lucro": conta["lucro_liquido"],
            "caixa_das_operacoes": conta["caixa_operacional"],
            "divida": conta["emprestimos_cp"] + conta["emprestimos_lp"], "fornecedores": conta["fornecedores"],
            "patrimonio": mudou["2.03"]["valor"], "ativo_total": conta["ativo_total"],
        },
        "vezes_o_ano_anterior": {
            "receita": conta["receita_liquida"] / antes["receita_liquida"],
            "contas_a_receber": conta["contas_a_receber"] / antes["contas_a_receber"],
            "receita_com_a_lojas_americanas": conta["receita_liquida"] / lasa_antes["receita_liquida"],
            "contas_a_receber_com_a_lojas_americanas": conta["contas_a_receber"] / lasa_antes["contas_a_receber"],
            "fornecedores": conta["fornecedores"] / antes["fornecedores"],
            "custo_das_vendas": conta["custo_vendas"] / antes["custo_vendas"],
        },
        "limites": limites,
        "sinais": {"na_epoca": _sinais(original), "com_a_lojas_americanas": _sinais(lasa),
                   "refeitos": _sinais(refeita)},
        "quanto_cada_indice_somou_ao_mscore": quanto_cada_indice_somou(original["componentes"]),
        "taxa_do_exercicio": {k: taxa[k] for k in ("avaliadas", "em_alerta")},
        "risco_sacado_nas_notas": {k: epoca["leitura_documental"]["risco_sacado"][k] for k in ("status", "encontrado")},
        "contas_que_mudaram": len(hoje["mudancas"]["reapresentacao_pelo_comparativo"]),
        "contas_refeitas": {k: {"valor": mudou[k]["valor_comparativo"], "diferenca": mudou[k]["diferenca"]}
                            for k in ("3.11", "2.03", "2.01", "2.02", "1", "6.01")},
        "avisos": {p: {"data": avisos[p]["data_entrega"], "link": avisos[p]["link"], "assunto": avisos[p]["assunto"]}
                   for p in AVISOS},
        "serie_da_investigacao": {s: {str(a): v for a, v in sorted(x.items())} for s, x in serie.items()},
        "estudo_1": {"acertados": testado["acertados"], "acertaveis": testado["acertaveis"],
                     "esperados_ao_acaso": float(esperado.group(1).replace(",", "."))},
    }  # fmt: skip


def numeros_do_mapa(mapa: Mapping[str, Any]) -> dict[str, float]:
    """De onde veio e para onde foi o dinheiro do ano, pelo mapa publicado."""
    m = mapa["exercicios"][str(EXERCICIO)]
    fonte = {f["classe"]: f["valor"] for f in m["faixas"] if f["lado"] == "fonte"}
    uso = {f["classe"]: f["valor"] for f in m["faixas"] if f["lado"] == "uso"}
    if abs(sum(fonte.values()) - sum(uso.values())) >= 1 or abs(sum(fonte.values()) - m["caixa_do_ano"]) >= 1:
        raise ValueError("o mapa não fecha")
    [liquidacoes] = [-x["valor"] for x in m["linhas"] if x["ds_conta"] == "Liquidações"]
    return {
        "caixa_do_ano": m["caixa_do_ano"], "caixa_da_fusao": fonte["outros_investimento"],
        "saldo_de_caixa": fonte["variacao_caixa"], "aplicacoes": fonte["aplicacoes_financeiras"],
        "outras_entradas": fonte["divida_nova"] + fonte["emissao_acoes"] + fonte["outros_financiamento"],
        "liquidacoes": liquidacoes, "aquisicoes": uso["aquisicoes"], "investimento": uso["investimento"],
        "operacoes": uso["operacoes"],
        "arrendamentos_e_tesouraria": uso["pagamento_divida"] + uso["outros_financiamento"] - liquidacoes,
    }  # fmt: skip


def exercicios_em_alerta(caminho: Path) -> dict[str, list[str]]:
    """Os sinais em alerta desta companhia em cada exercício antes do de 2021, pelo resultado do estudo 1."""
    t = pd.read_csv(caminho, dtype=str, usecols=["exercicio", "cd_cvm", "avaliada", *ALERTAS.values()])
    t = t[t.cd_cvm.str.lstrip("0").eq(COMPANHIA) & t.exercicio.astype(int).lt(EXERCICIO)]
    if not t.avaliada.str.lower().eq("true").all():
        raise ValueError("um exercício sem avaliação não conta como sem alerta")
    linhas = {str(r["exercicio"]): r for _, r in t.sort_values("exercicio").iterrows()}
    return {a: [s for s, c in ALERTAS.items() if str(r[c]).lower() == "true"] for a, r in linhas.items()}


# ----------------------------------------------------------------------------------------------------------------------
# As citações


def _junto(t: str) -> str:
    """O texto sem espaços e com as aspas iguais: o PDF quebra as linhas e as palavras onde quer."""
    return re.sub(r"\s+", "", t.replace("’", "'").replace("“", '"').replace("”", '"'))


def citacoes(texto: str) -> list[str]:
    return re.findall(r'"([^"]+)"', texto)


def confere_citacoes(textos: Mapping[str, str], documentos: Mapping[str, str], n: Mapping[str, Any]) -> list[str]:
    """Os problemas das citações dos dois idiomas. `documentos` é o texto de cada PDF, pelo número do protocolo."""
    juntos = {p: _junto(t) for p, t in documentos.items()}
    da_lista = {_junto(a["assunto"]) for a in n["avisos"].values()} | {"Liquidações", _junto("risco sacado")}
    nomes = {varredura_de_nomes.chave_de_nome(s) for t in documentos.values() for s in sequencias(t)} - {None}
    out = []
    for lang, texto in textos.items():
        out += [f"{lang}: citação que não está em nenhum documento: {c[:40]}…" for c in citacoes(texto)
                if _junto(c) not in da_lista and not any(_junto(c) in t for t in juntos.values())]  # fmt: skip
        palavras = f" {' '.join(varredura_de_nomes.normaliza(texto))} "
        repetidas = {" ".join(c) for c in nomes if c is not None and f" {' '.join(c)} " in palavras} - NAO_PESSOA
        if repetidas:  # sem dizer quais
            out.append(f"{lang}: {len(repetidas)} sequências de nome próprio dos documentos no texto")
    for chave, (protocolo, *formas) in NO_DOCUMENTO.items():
        out += [f"{chave}: {f} não está no documento {protocolo}" for f in formas if _junto(f) not in juntos[protocolo]]
    return out


def le_documentos(pasta: Path) -> tuple[dict[str, str], dict[str, str]]:
    """O texto e o SHA-256 dos PDFs dos fatos relevantes, pelo número do protocolo."""
    from pypdf import PdfReader

    textos, somas = {}, {}
    for p in sorted(pasta.glob("ipe_*.pdf")):
        protocolo = p.stem.split("_")[1]
        textos[protocolo] = "".join(x.extract_text() for x in PdfReader(p).pages)
        somas[protocolo] = _sha256(p.read_bytes())
    return textos, somas


# ----------------------------------------------------------------------------------------------------------------------


def do_site(arquivo: str) -> tuple[bytes, dict[str, str]]:
    """Um arquivo do site publicado, com o commit do gh-pages que o trouxe e o identificador do conteúdo no Git. A cópia
    guardada dele é o histórico desse ramo, e não o dados-brutos: por isso, sem SHA-256, que a trava procuraria lá."""

    def git(*a: str) -> bytes:
        return subprocess.run(["git", *a], cwd=RAIZ, capture_output=True, check=True).stdout

    commit = git("log", "-1", "--format=%H", "origin/gh-pages", "--", arquivo).decode().strip()
    blob = git("rev-parse", f"{commit}:{arquivo}").decode().strip()
    return git("cat-file", "blob", blob), {"commit": commit, "blob": blob}


def numeros(pdfs: Path) -> dict[str, Any]:
    """Tudo, com a identificação de cada fonte e as citações conferidas."""
    esperado = republicacoes.entradas_guardadas()[SINAIS]
    republicacoes.confere_entradas({SINAIS: esperado})
    mapa, de_onde = do_site(MAPA)
    versionados = [EPOCA, DEPOIS, ESTUDO_1]
    n = {
        "o_que_e": "os números da autópsia da Americanas, com o que era público em 2022-04-30 e, à parte, o que mudou "
        "depois; nenhuma candidata do laboratório é calculada",
        "gerado_por": "python -m chiocca.v2.autopsia numeros",
        "companhia": COMPANHIA,
        "exercicio": EXERCICIO,
        "data": CORTE,
        **numeros_versionados(),
        "mapa_do_dinheiro": numeros_do_mapa(json.loads(mapa)),
        "sinais_em_alerta_antes": exercicios_em_alerta(RAIZ / SINAIS),
        "fontes": {**{p.relative_to(RAIZ).as_posix(): _sha256(p.read_bytes()) for p in versionados},
                   SINAIS: esperado, f"gh-pages:{MAPA}": de_onde},
    }  # fmt: skip
    textos = {lang: autopsia_pagina.texto(n, CITADOS, lang) for lang in ("pt", "en")}
    documentos, somas = le_documentos(pdfs)
    if problemas := confere_citacoes(textos, documentos, n):
        raise SystemExit("\n".join(problemas))
    return {**n, "citacoes": {"documentos": somas, **{lang: citacoes(t) for lang, t in textos.items()}}}


def dados_da_rota() -> dict[str, Any]:
    """O JSON da rota `/api/v1/autopsia-da-americanas` e do arquivo `demo/autopsia-da-americanas.json`: o título e o
    texto em blocos, nas duas línguas, e o arquivo dos números, no commit que o mudou por último."""
    from chiocca.v2.investigacao import AVISO

    n = _le(DESTINO)
    return {
        "titulo": {lang: autopsia_pagina.titulo(n, lang) for lang in ("pt", "en")},
        "data": n["data"],
        "texto": {lang: texto_em_blocos.blocos(autopsia_pagina.texto(n, CITADOS, lang)) for lang in ("pt", "en")},
        "numeros": {"arquivo": autopsia_pagina.NUMEROS, "commit": autopsia_pagina.COMMIT_DOS_NUMEROS},
        "aviso": AVISO,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    comandos = ap.add_subparsers(dest="comando", required=True)
    um = comandos.add_parser("numeros")
    um.add_argument("--pdfs", type=Path, required=True, help="a pasta dos fatos relevantes no chiocca-dados-privados")
    a = ap.parse_args(argv)
    DESTINO.write_text(json.dumps(numeros(a.pdfs), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"gravado: {DESTINO.relative_to(RAIZ).as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
