"""A varredura de nomes nos zips do ITR, feita antes de a versão sem nomes ir para o público (item 5c da decisão de
Roberto de 25/12/2026). Diz só onde e quanto: tabela, coluna e número de linhas. Nenhum nome sai daqui.

    python -I CAMINHO/varredura_itr.py --itr PASTA_DOS_ZIPS --privados CLONE     # grava o JSON

É a mesma conta da varredura de 21/12/2026 (`chiocca.varredura_de_nomes`), nos mesmos sinais: nome conhecido (o nome
completo de uma pessoa das colunas de pessoa do cadastro, do FCA e do FRE guardados no privado, só na memória), CPF,
e-mail, telefone e registro no CRC. O `nome_possivel` é um teto: o detector do leitor marca quase todo nome de conta.

Os zips são lidos pelo leitor com o lacre (`chiocca.v2.tabelas_cvm`): os documentos entregues depois de 31/12/2024 não
entram na conta. A regra que sai daqui (`chiocca.sem_nomes`) vale para todas as linhas, também as que não foram lidas.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import zipfile
from collections.abc import Mapping
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

if __name__ == "__main__":  # com `python -I`, a pasta do projeto não está no caminho
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from chiocca import varredura_de_nomes
from chiocca.v2 import tabelas_cvm

RAIZ = Path(__file__).resolve().parents[1]
JSON = Path("docs/auditoria/varredura_itr.json")
EXERCICIOS = range(2011, 2024)
DADOS_ABERTOS = "cvm/dados-abertos"
SINAIS = varredura_de_nomes.SINAIS


def conhecidos(privados: Path) -> varredura_de_nomes.Nomes:
    """Os nomes completos das colunas de pessoa do cadastro, do FCA e do FRE do privado, fora os que também são nome de
    companhia ou categoria. O zip lacrado não é aberto."""
    chaves: set[tuple[str, ...]] = set()
    corpus = varredura_de_nomes.NaoPessoa()
    for c in varredura_de_nomes.companhias():
        corpus.add(c)
    base = privados / DADOS_ABERTOS
    arquivos = [p for g in ("cadastro/*/*.csv", "fca/*/*.zip", "fre/*/*.zip") for p in sorted(base.glob(g))]
    for p in arquivos:
        if p.name == "manifesto.csv" or varredura_de_nomes.lacrado(p.name):
            continue
        for tabela, df in varredura_de_nomes.tabelas_da_cvm(p.name, p.read_bytes()):
            chaves.update(varredura_de_nomes.nomes_de_pessoa(df, tabela))
            for x in varredura_de_nomes.nao_pessoa(df, tabela):
                corpus.add(x)
    return varredura_de_nomes.Nomes(c for c in chaves if c not in corpus)


def varre(caminho: Path, ano: int, nomes: varredura_de_nomes.Nomes) -> tuple[int, list[dict[str, Any]]]:
    """As linhas lidas de um zip e, por tabela e coluna de texto livre com algum sinal, quantas linhas o têm."""
    linhas, out = 0, []
    cache: dict[str, dict[str, int]] = {}
    with zipfile.ZipFile(caminho) as z:
        for membro in z.namelist():
            if membro == f"itr_cia_aberta_{ano}.csv":
                df = tabelas_cvm.indice(z, "itr", ano)
                df = df[df.entregue_ate_a_data]
            else:
                df = tabelas_cvm.tabela(z, "itr", ano, membro)
            linhas += len(df)
            tabela = varredura_de_nomes.tabela_base(membro)
            out += [{"tabela": tabela, **c} for c in varredura_de_nomes.texto_livre(df, tabela, nomes, cache)]
    return linhas, out


_NOMES: varredura_de_nomes.Nomes | None = None


def _um(tarefa: tuple[Path, int]) -> tuple[dict[str, Any], int, list[dict[str, Any]]]:
    caminho, ano = tarefa
    assert _NOMES is not None
    linhas, colunas = varre(caminho, ano, _NOMES)
    return {"arquivo": caminho.name, "sha256": hashlib.sha256(caminho.read_bytes()).hexdigest()}, linhas, colunas


def junta(partes: list[tuple[dict[str, Any], int, list[dict[str, Any]]]], nomes: int, data: str) -> dict[str, Any]:
    """A soma dos exercícios, por tabela e coluna."""
    total: dict[tuple[str, str], dict[str, int]] = {}
    for _, _, colunas in partes:
        for c in colunas:
            soma = total.setdefault((c["tabela"], c["coluna"]), dict.fromkeys(SINAIS, 0))
            for k in SINAIS:
                soma[k] += c[k]
    return {
        "o_que_e": "a varredura de nomes nos zips do ITR, antes de a versão sem nomes ir para o público: só contagens "
        "de linhas, dos documentos entregues até 31/12/2024",
        "gerado_por": "python -I chiocca/varredura_itr.py",
        "data": data,
        "nomes_conhecidos": nomes,
        "linhas": sum(n for _, n, _ in partes),
        "arquivos": [a for a, _, _ in partes],
        "colunas": [{"tabela": t, "coluna": c, **s} for (t, c), s in sorted(total.items())],
    }


def grava(d: Mapping[str, Any], raiz: Path = RAIZ) -> None:
    (raiz / JSON).write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    global _NOMES
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("--itr", type=Path, required=True)
    ap.add_argument("--privados", type=Path, required=True)
    a = ap.parse_args(argv)
    _NOMES = conhecidos(a.privados)
    tarefas = [(tabelas_cvm.arquivo("itr", ano, a.itr), ano) for ano in EXERCICIOS]
    with ProcessPoolExecutor(max_workers=3) as ex:  # cada exercício ocupa até 2 GB de memória
        partes = list(ex.map(_um, tarefas))
    d = junta(partes, len(_NOMES), datetime.now(timezone.utc).date().isoformat())
    grava(d)
    certos = [k for k in SINAIS if k != "nome_possivel"]
    fora = [c for c in d["colunas"] if c["coluna"] != "TXT_PARECER_DECL" and any(c[k] for k in certos)]
    print(json.dumps({"linhas": d["linhas"], "fora_do_parecer": fora}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
