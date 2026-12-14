"""O número de empregados nos dados abertos da CVM: só a verificação, com contagens agregadas de companhias.

Pedido de Roberto de 14/12/2026 (item 5): verificar se os dados abertos trazem o número de empregados de forma
estruturada, em que arquivo e campo, a partir de que ano, e quantas companhias por exercício têm o número. Sem desfecho,
sem gabarito, sem receita, sem sinal e sem ficha; nada daqui entra no produto.

Só o Formulário de Referência (FRE) traz o número: as tabelas fre_cia_aberta_empregado_*_<ano>.csv (item 10.1 do
Anexo C da Resolução CVM 80), que aparecem nos arquivos do formulário de 2023 em diante. Não há campo de total: o número
é a soma das colunas Quantidade_* das linhas do documento (uma linha por posição, ou por local, conforme a tabela).

Regras dos dados: exercício até 2023, pela convenção do leitor (`chiocca.v2.leitor.formulario`: o formulário do ano
E + 1 traz o exercício E), e só versões entregues até 31/12/2024 (DT_RECEB do índice fre_cia_aberta_<ano>.csv). As
linhas das tabelas de empregados são filtradas pelo documento entregue até essa data antes de qualquer soma. A categoria
de registro (A ou B) vem do formulário cadastral (FCA) do mesmo ano, na última versão entregue até a data.

Células de 1 a 4 companhias saem como "menos de 5" (a máscara do laboratório).
"""

from __future__ import annotations

import csv
import hashlib
import io
import zipfile
from pathlib import Path
from typing import Any

import pandas as pd

from chiocca import base
from chiocca.v2 import lacre

PRIMEIRO_ANO, ULTIMO_ANO = 2010, 2024  # o formulário de 2024 traz o exercício de 2023; o de 2025 não é baixado
DATA_MAXIMA = lacre.DATA_REFERENCIA_MAXIMA.isoformat()
PRINCIPAL = "posicao_local"
TABELAS = ("posicao_local", "posicao_declaracao_genero", "posicao_declaracao_raca", "posicao_faixa_etaria",
           "local_declaracao_genero", "local_declaracao_raca", "local_faixa_etaria", "PCD")  # fmt: skip
SEM_PCD = TABELAS[:-1]  # as sete tabelas que cobrem todos os empregados (a de PCD quase não tem linhas)
CATEGORIAS = {"Categoria A": "A", "Categoria B": "B"}
MENOS_DE_5 = "menos de 5"
NUMEROS = base.RAIZ / "docs" / "funcionarios_fre_numeros.json"


def mascara(n: int) -> int | str:
    """Zero fica 0; de 1 a 4 companhias, "menos de 5"."""
    return MENOS_DE_5 if 0 < n < 5 else int(n)


def arquivo(prefixo: str, ano: int, brutos: Path | None = None) -> Path:
    return (brutos or base.BRUTOS) / f"{prefixo}_cia_aberta_{ano}.zip"


def _sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def _csv(z: zipfile.ZipFile, nome: str) -> pd.DataFrame:
    # Sem tratamento de aspas, como no leitor: aspas soltas dentro dos campos quebrariam a leitura.
    return pd.read_csv(io.StringIO(z.read(nome).decode("latin1")), sep=";", dtype=str, quoting=csv.QUOTE_NONE,
                       keep_default_na=False)  # fmt: skip


def _indice(z: zipfile.ZipFile, prefixo: str, ano: int) -> pd.DataFrame:
    idx = _csv(z, f"{prefixo}_cia_aberta_{ano}.csv")
    idx["versao"] = pd.to_numeric(idx["VERSAO"]).astype(int)
    idx["receb"] = idx["DT_RECEB"].str[:10]
    return idx


def tabelas_de_empregados(z: zipfile.ZipFile) -> list[str]:
    return sorted(n for n in z.namelist() if "_empregado_" in n)


PALAVRAS = ("empreg", "funcion", "colaborador", "pessoal")


def _cabecalho(f: Any) -> str:
    return str(f.readline().decode("latin1")).lower()


def outros_conjuntos(brutos: Path | None = None) -> dict[str, dict[str, int]]:
    """Nos outros conjuntos já baixados (DFP, FCA, IPE e cadastro), quantas tabelas ou colunas têm no nome uma das
    PALAVRAS: só os nomes dos arquivos dentro dos zips e a primeira linha (o cabeçalho) de cada um."""
    raiz = brutos or base.BRUTOS
    out: dict[str, dict[str, int]] = {}
    for prefixo in ("dfp", "fca", "ipe"):
        arquivos = achados = 0
        for ano in range(PRIMEIRO_ANO, ULTIMO_ANO + 1):
            p = arquivo(prefixo, ano, raiz)
            if not p.exists():
                continue
            arquivos += 1
            with zipfile.ZipFile(p) as z:
                for nome in z.namelist():
                    with z.open(nome) as f:
                        texto = nome.lower() + ";" + _cabecalho(f)
                    achados += any(w in texto for w in PALAVRAS)
        out[prefixo] = {"arquivos": arquivos, "com_alguma_palavra": achados}
    cad = raiz / "cad_cia_aberta.csv"
    if cad.exists():
        with open(cad, "rb") as f:
            out["cad"] = {"arquivos": 1, "com_alguma_palavra": int(any(w in _cabecalho(f) for w in PALAVRAS))}
    return out


def categorias(brutos: Path | None, ano: int) -> pd.Series:
    """Categoria de registro por CNPJ, no FCA do ano, na última versão entregue até 31/12/2024."""
    p = arquivo("fca", ano, brutos)
    if not p.exists():
        return pd.Series(dtype=str)
    with zipfile.ZipFile(p) as z:
        idx = _indice(z, "fca", ano)
        geral = _csv(z, f"fca_cia_aberta_geral_{ano}.csv")
    geral = geral[geral["ID_Documento"].isin(set(idx.loc[idx["receb"] <= DATA_MAXIMA, "ID_DOC"]))].copy()
    geral["v"] = pd.to_numeric(geral["Versao"]).astype(int)
    ultima = geral.sort_values(["CNPJ_Companhia", "v"]).groupby("CNPJ_Companhia").tail(1)
    return ultima.set_index("CNPJ_Companhia")["Categoria_Registro_CVM"].map(CATEGORIAS)


def totais(z: zipfile.ZipFile, ano: int, tabela: str, documentos: set[str]) -> pd.Series:
    """Total de empregados por CNPJ numa tabela, só com documentos entregues até a data (filtrados antes da soma); com
    mais de um documento da mesma companhia, o de maior versão."""
    t = _csv(z, f"fre_cia_aberta_empregado_{tabela}_{ano}.csv")
    t = t[t["ID_Documento"].isin(documentos)].copy()
    if t.empty:
        return pd.Series(dtype=float)
    t["v"] = pd.to_numeric(t["Versao"]).astype(int)
    t = t[t["v"] == t.groupby("CNPJ_Companhia")["v"].transform("max")]
    quantidades = t[[c for c in t.columns if c.startswith("Quantidade_")]].apply(pd.to_numeric, errors="raise")
    return quantidades.sum(axis=1).groupby(t["CNPJ_Companhia"]).sum()


def conta_ano(brutos: Path | None, ano: int) -> dict[str, Any]:
    exercicio = lacre.garantir_liberado(ano - 1)
    with zipfile.ZipFile(arquivo("fre", ano, brutos)) as z:
        idx = _indice(z, "fre", ano)
        ate = idx[idx["receb"] <= DATA_MAXIMA]
        documentos = set(ate["ID_DOC"])
        cias = set(ate["CNPJ_CIA"])
        ultima = idx.sort_values(["CNPJ_CIA", "versao"]).groupby("CNPJ_CIA").tail(1).set_index("CNPJ_CIA")
        depois = {c for c in cias if ultima.loc[c, "receb"] > DATA_MAXIMA}
        primeira = idx.sort_values(["CNPJ_CIA", "versao"]).groupby("CNPJ_CIA").head(1)
        tot = {tab: totais(z, ano, tab, documentos) for tab in TABELAS}
        bruta = _csv(z, f"fre_cia_aberta_empregado_{PRINCIPAL}_{ano}.csv")
    cabecalho = list(bruta.columns)
    docs = bruta[bruta["ID_Documento"].isin(documentos)].drop_duplicates("ID_Documento")
    # Exercício fora de dezembro: a data de referência é o fim do exercício em curso na primeira entrega; a primeira
    # versão vem do ano anterior, até 5 meses depois do exercício que acabou nele (o mesmo exercício E = ano - 1).
    fora_de_dezembro = set(docs.loc[docs["Data_Referencia"] != f"{ano}-12-31", "CNPJ_Companhia"])
    primeira_antes = set(primeira.loc[primeira["receb"] < f"{ano}-01-01", "CNPJ_CIA"])
    principal = tot[PRINCIPAL]
    com_linhas, positivos = set(principal.index), set(principal.index[principal > 0])
    juntas = pd.concat([tot[t] for t in SEM_PCD], axis=1, keys=list(SEM_PCD)).dropna()
    iguais = int((juntas.nunique(axis=1) == 1).sum())
    cat = categorias(brutos, ano).reindex(sorted(cias)).fillna("sem_fca")
    por_categoria = {c: {"companhias": mascara(int((cat == c).sum())),
                         "com_o_numero": mascara(int(((cat == c) & cat.index.isin(list(positivos))).sum()))}
                     for c in ("A", "B", "sem_fca")}  # fmt: skip
    return {
        "formulario": ano, "exercicio": exercicio,
        "companhias": len(cias),
        "versoes_depois_da_data": int((idx["receb"] > DATA_MAXIMA).sum()),
        "ultima_versao_depois_da_data": mascara(len(depois)),
        "ultima_depois_com_linhas_ate_a_data": mascara(len(depois & com_linhas)),
        "primeira_versao_em_maio": int((primeira["receb"].str[:7] == f"{ano}-05").sum()),
        "companhias_no_indice": int(idx["CNPJ_CIA"].nunique()),
        "com_linhas": mascara(len(com_linhas)), "com_o_numero": mascara(len(positivos)),
        "com_as_sete_tabelas": mascara(len(juntas)), "totais_iguais_nas_sete": mascara(iguais),
        "por_tabela": {t: {"companhias": mascara(len(s)), "total_positivo": mascara(int((s > 0).sum()))}
                       for t, s in tot.items()},
        "documentos": mascara(len(docs)),
        "documentos_com_data_31_12": mascara(int((docs["Data_Referencia"] == f"{ano}-12-31").sum())),
        "fora_de_dezembro": mascara(len(fora_de_dezembro)),
        "fora_de_dezembro_primeira_versao_no_ano_anterior": mascara(len(fora_de_dezembro & primeira_antes)),
        "por_categoria": por_categoria,
        "colunas": [c for c in cabecalho if c.startswith("Quantidade_")],
        "posicoes": sorted(set(bruta.loc[bruta["ID_Documento"].isin(documentos), "Posicao"])),
        "_positivos": positivos,
    }  # fmt: skip


def contar(brutos: Path | None = None) -> dict[str, Any]:
    """As contagens para docs/funcionarios_fre_numeros.json (python -m chiocca.v2.funcionarios_fre)."""
    arquivos: list[dict[str, Any]] = []
    sem_tabela: list[int] = []
    com_tabela: list[int] = []
    nomes: set[str] = set()
    for ano in range(PRIMEIRO_ANO, ULTIMO_ANO + 1):
        p = arquivo("fre", ano, brutos)
        if not p.exists():
            continue
        arquivos.append({"arquivo": p.name, "ano": ano, "sha256": _sha256(p)})
        with zipfile.ZipFile(p) as z:
            achadas = tabelas_de_empregados(z)
        (com_tabela if achadas else sem_tabela).append(ano)
        nomes |= {n.replace(f"_{ano}.csv", "_<ano>.csv") for n in achadas}
    por_exercicio = {str(ano - 1): conta_ano(brutos, ano) for ano in com_tabela}
    positivos = [r.pop("_positivos") for r in por_exercicio.values()]
    dois = len(set.intersection(*positivos)) if len(positivos) > 1 else 0
    return {"gerado_por": "python -m chiocca.v2.funcionarios_fre",
            "o_que_e": "verificação do número de empregados nos dados abertos da CVM (pedido de Roberto de "
                       "14/12/2026): contagens agregadas de companhias, sem desfecho, gabarito, receita, sinal "
                       "ou ficha",
            "regra": {"data_maxima_de_entrega": DATA_MAXIMA, "ultimo_exercicio": lacre.ULTIMO_EXERCICIO_LIBERADO,
                      "exercicio": "o formulário do ano E + 1 traz o exercício E (convenção do leitor)"},
            "arquivos": arquivos, "anos_sem_tabela": sem_tabela, "anos_com_tabela": com_tabela,
            "tabelas": sorted(nomes), "principal": f"fre_cia_aberta_empregado_{PRINCIPAL}_<ano>.csv",
            "por_exercicio": por_exercicio, "com_o_numero_nos_dois_exercicios": mascara(dois),
            "outros_conjuntos": outros_conjuntos(brutos), "palavras_procuradas": list(PALAVRAS)}  # fmt: skip


if __name__ == "__main__":
    import json

    r = contar()
    NUMEROS.write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in r.items() if k != "arquivos"}, ensure_ascii=False, indent=1))
