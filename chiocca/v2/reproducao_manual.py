"""Reprodução manual dos estudos brasileiros de 2010 a 2023 (achado BR-03 da auditoria, decisão de Roberto de
30/11/2026).

Roda só pelo workflow `.github/workflows/reproducao-manual.yml`, acionado à mão (`workflow_dispatch`), nunca no CI
automático. Os limites, conferidos por `tests/test_v2_reproducao_manual.py`:

- **Só exercícios de 2010 a 2023.** O pedido é conferido antes de tudo (`guarda`): qualquer outro último exercício faz
  o job falhar. Nenhum arquivo com ano de 2024 em diante no nome é baixado (nem DFP, FCA, FRE ou índice do IPE), e
  `guarda-arquivos` falha se algum aparecer nos brutos, na base ou nos sinais. A busca no ENET passa pelas regras do
  lacre do próprio código (só exercícios liberados).
- **Repositório público.** O job não guarda artefato. A saída de cada passo vai para um arquivo do runner, que não é
  publicado; o log só traz "ok" ou o código de saída, contagens agregadas (por exercício e situação, nunca por
  companhia) e o resultado dos testes, teste por teste, sem traceback.
- **O que roda:** a base pelo ponto de entrada de 2010 a 2023, as versões da época do ENET (só consolidado), os sinais
  do estudo 1, o armazém, a busca do que a data máxima do produto precisa (exercícios até 2023), os documentos do
  leitor usados pela demonstração e, por fim, os testes.
- **BR-12:** a contagem fica em `chiocca/v2/motor_v2_br12.py` (o produto e este módulo não importam o v2), que o
  workflow chama depois da guarda.

Uso (no workflow):
  python -m chiocca.v2.reproducao_manual guarda 2023
  python -m chiocca.v2.reproducao_manual baixar
  python -m chiocca.v2.reproducao_manual conferir
  python -m chiocca.v2.reproducao_manual passo montar|enet|sinais|armazem|buscar_enet|leitor
  python -m chiocca.v2.reproducao_manual guarda-arquivos
"""

from __future__ import annotations

import csv
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

import pandas as pd

from chiocca import base, dados

PRIMEIRO, ULTIMO = 2010, 2023
EXERCICIOS = range(PRIMEIRO, ULTIMO + 1)
ANO_NO_NOME = re.compile(r"_(\d{4})\.(?:zip|csv)$")
SINAIS = base.RAIZ / "resultados" / "sinais_empresa_ano.csv"
EMPRESA_ANO = base.RAIZ / "data" / "base" / "empresa_ano.csv"
PENDENTES = base.RAIZ / "data" / "cache" / "enet" / "pendentes.txt"
LOGS = Path(os.environ.get("CHIOCCA_LOGS", Path(tempfile.gettempdir()) / "chiocca-reproducao"))
PASSOS: dict[str, list[str]] = {
    "montar": ["-m", "chiocca.montar_base_ate_2023"],
    "enet": ["-m", "chiocca.enet", "data/cache/enet/pendentes.txt"],
    "sinais": ["-m", "chiocca.sinais_amostra"],
    "armazem": ["-m", "chiocca.v2.armazem"],
    "buscar_enet": ["-m", "chiocca.v2.buscar_enet", "2024-12-31", *(str(a) for a in EXERCICIOS)],
    "leitor": ["-m", "chiocca.v2.leitor.baixar"],
}


def guarda(ultimo: str) -> None:
    """O pedido do workflow: só o último exercício 2023 (a base é sempre de 2010 a 2023)."""
    if ultimo.strip() != str(ULTIMO):
        raise SystemExit(f"o job só reproduz os exercícios de {PRIMEIRO} a {ULTIMO}: pedido {ultimo!r} recusado")


def urls() -> list[str]:
    """Os arquivos da CVM de 2010 a 2023: DFP, FCA, FRE e índice do IPE de cada ano, o cadastro e os dicionários."""
    b = dados.BASE
    fixos = [f"{b}/DOC/DFP/META/meta_dfp_cia_aberta_txt.zip", f"{b}/DOC/FCA/META/fca_cia_aberta.zip",
             f"{b}/CAD/DADOS/cad_cia_aberta.csv", f"{b}/CAD/META/meta_cad_cia_aberta.txt"]  # fmt: skip
    por_ano = [f"{b}/DOC/{doc}/DADOS/{doc.lower()}_cia_aberta_{a}.zip" for doc in ("DFP", "FCA", "FRE", "IPE")
               for a in EXERCICIOS]  # fmt: skip
    lista = fixos + por_ano
    for u in lista:
        m = ANO_NO_NOME.search(u)
        if m and not PRIMEIRO <= int(m.group(1)) <= ULTIMO:
            raise SystemExit(f"arquivo fora de 2010 a 2023: {u}")
    return lista


def baixar(pasta: Path = dados.BRUTOS) -> None:
    """Baixa os arquivos de `urls()` para os brutos, sem mexer no manifesto versionado."""
    pasta.mkdir(parents=True, exist_ok=True)
    total = 0
    lista = urls()
    for url in lista:
        conteudo = dados._baixa(url)
        (pasta / url.rsplit("/", 1)[1]).write_bytes(conteudo)
        total += len(conteudo)
    print(f"baixados {len(lista)} arquivos da CVM de {PRIMEIRO} a {ULTIMO} ({total:,} bytes)")


def conferir(pasta: Path = dados.BRUTOS, manifesto: Path = dados.MANIFESTO) -> dict[str, Any]:
    """Os arquivos baixados contra o manifesto versionado (a CVM regera os arquivos: um hash pode ter mudado)."""
    with manifesto.open(encoding="utf-8", newline="") as f:
        linhas = {x["arquivo"]: x["sha256"] for x in csv.DictReader(f)}
    iguais, diferentes, sem_linha = 0, [], []
    for url in urls():
        nome = url.rsplit("/", 1)[1]
        if nome not in linhas:
            sem_linha.append(nome)
        elif dados.sha256(pasta / nome) == linhas[nome]:
            iguais += 1
        else:
            diferentes.append(nome)
    return {"iguais_ao_manifesto": iguais, "diferentes_do_manifesto": diferentes, "sem_linha_no_manifesto": sem_linha}


def guarda_arquivos(pasta: Path = dados.BRUTOS) -> list[str]:
    """Problemas: arquivo com ano de 2024 em diante nos brutos, ou exercício de 2024 em diante na base ou nos sinais."""
    problemas = [f"bruto fora de 2010 a 2023: {p.name}" for p in sorted(pasta.glob("*"))
                 if (m := ANO_NO_NOME.search(p.name)) and int(m.group(1)) > ULTIMO]  # fmt: skip
    for tabela in (EMPRESA_ANO, SINAIS):
        if tabela.exists():
            ex = pd.read_csv(tabela, usecols=["exercicio"]).exercicio
            if (ex > ULTIMO).any() or (ex < PRIMEIRO).any():
                problemas.append(f"{tabela.relative_to(base.RAIZ)} tem exercício fora de 2010 a 2023")
    return problemas


def resumo(nome: str) -> str:
    """O que o log pode mostrar depois de cada passo: só contagens agregadas."""
    if nome == "montar" and EMPRESA_ANO.exists():
        m = pd.read_csv(EMPRESA_ANO, usecols=["exercicio", "status"])
        return m.groupby(["exercicio", "status"]).size().unstack(fill_value=0).to_string()
    if nome == "sinais" and SINAIS.exists():
        s = pd.read_csv(SINAIS, usecols=["exercicio", "amostra"])
        return s.groupby(["exercicio", "amostra"]).size().unstack(fill_value=0).to_string()
    if nome == "enet" and PENDENTES.exists():
        n = len([x for x in PENDENTES.read_text(encoding="utf-8").splitlines() if x.strip()])
        return f"versões da época pedidas ao ENET: {n}"
    return ""


def passo(nome: str) -> int:
    """Roda um passo com a saída num arquivo do runner (não publicado) e imprime só o resultado e o resumo agregado."""
    LOGS.mkdir(parents=True, exist_ok=True)
    with (LOGS / f"{nome}.log").open("w", encoding="utf-8") as log:
        codigo = subprocess.run([sys.executable, *PASSOS[nome]], cwd=base.RAIZ, stdout=log, stderr=subprocess.STDOUT,
                                check=False).returncode  # fmt: skip
    print(f"passo {nome}: " + ("ok" if codigo == 0 else f"falhou (código {codigo}; o log do passo não é publicado)"))
    if codigo == 0 and (texto := resumo(nome)):
        print(texto)
    return codigo


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    comando, resto = (argv[0], argv[1:]) if argv else ("", [])
    if comando == "guarda" and len(resto) == 1:
        guarda(resto[0])
        print(f"pedido conferido: exercícios de {PRIMEIRO} a {ULTIMO}")
        return 0
    if comando == "baixar" and not resto:
        baixar()
        return 0
    if comando == "conferir" and not resto:
        print(json.dumps(conferir(), ensure_ascii=False, indent=1))
        return 0
    if comando == "guarda-arquivos" and not resto:
        problemas = guarda_arquivos()
        print("\n".join(problemas) if problemas else "nenhum arquivo, exercício ou sinal de 2024 em diante")
        return 1 if problemas else 0
    if comando == "passo" and len(resto) == 1 and resto[0] in PASSOS:
        return passo(resto[0])
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
