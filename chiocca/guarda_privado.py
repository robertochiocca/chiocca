"""Guarda no repositório privado o que os comandos congelados gravam no ambiente (mudança d do mapa dos arquivos).

Decisão de Roberto de 15/12/2026. Os comandos congelados não podem mudar (`chiocca/eua/sec.py`, `chiocca/eua/fsds.py`,
`chiocca/sinais_amostra.py` e os outros registrados) e gravam onde o pré-registro diz, no ambiente. Este comando roda no
mesmo dia, depois deles: copia cada arquivo para a pasta de função de uma cópia de trabalho do `chiocca-dados-privados`
e confere o SHA-256 da cópia. A cópia de trabalho é enviada à parte, sem force push.

- `sec`: um download da SEC já registrado no manifesto dos EUA (`data/eua_manifesto.csv`, gravado pelo código
  congelado), com o tamanho e o SHA-256 conferidos com o manifesto, vai para `sec/<conjunto>/<data do download>/`
  (`fsds`, os trimestres; `submissions`, o histórico de entregas do EDGAR), pelo Git LFS do privado. Ganha uma linha no
  manifesto da pasta do conjunto (`sec/<conjunto>/manifesto.csv`) e outra no manifesto do `dados-brutos`, que diz onde
  está (`chiocca-dados-privados: <caminho>`). Só no dia do download.
- `resultado`: o resultado por companhia de um comando congelado ou de um experimento (como
  `resultados/sinais_empresa_ano.csv`) vai para `resultados/<estudo, conferência ou experimento>/<data da execução>/`.
  Ganha uma linha no manifesto da pasta (`resultados/<...>/manifesto.csv`) e o SHA-256 entra no inventário dos dados
  brutos (`docs/auditoria/inventario_dados_brutos.json`, com os documentos PT e EN regerados) como gerado e guardado no
  `chiocca-dados-privados`, com o que o arquivo é, em PT e EN. Só no dia em que o arquivo foi gravado. Tem alerta por
  companhia: nunca vai para repositório público.

O destino já existente é recusado: o privado só recebe arquivo novo. Não abre nenhum arquivo: lê os bytes só para o
SHA-256 e a cópia. Nada é baixado.

Uso: python -m chiocca.guarda_privado sec ARQUIVO... --privados CLONE --dados-brutos CLONE
     python -m chiocca.guarda_privado resultado ARQUIVO --pasta NOME --privados CLONE --o-que TEXTO --what TEXT
     ARQUIVO do `sec` é o caminho do manifesto dos EUA, relativo a `data/eua/` (por exemplo, fsds/2024q4.zip).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
from collections.abc import Callable, Mapping
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

from chiocca import inventario_dados_brutos as inventario
from chiocca.enet_guardado import COLUNAS_DA_PASTA, COLUNAS_DADOS_BRUTOS, JaGuardado, acrescenta, le_csv

RAIZ = Path(__file__).resolve().parents[1]
PRIVADOS = "chiocca-dados-privados"
MANIFESTO_DOS_EUA = "data/eua_manifesto.csv"  # gravado pelo código congelado da frente dos EUA (chiocca/eua/sec.py)
DADOS_DOS_EUA = "data/eua"
CONJUNTOS_DA_SEC = {"fsds": "fsds", "edgar": "submissions"}  # a pasta em data/eua -> o conjunto do mapa dos arquivos
PASTA = re.compile(r"[a-z0-9][a-z0-9-]*(?:/[A-Za-z0-9][A-Za-z0-9-]*)?")  # estudo-1, laboratorio/BR-EXP-001-v1, ...
COLUNAS_DO_RESULTADO = ("arquivo", "origem", "gravado_em_utc", "bytes", "sha256")
FONTE_DA_HORA = f"baixado_em_utc do {MANIFESTO_DOS_EUA}, gravado pelo código congelado da frente dos EUA"


def _hoje() -> date:
    return datetime.now(timezone.utc).date()


def _iso(t: datetime) -> str:
    return t.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def no_lfs(privados: Path, caminho: str) -> bool:
    """Se o `.gitattributes` da cópia de trabalho do privado manda o caminho para o Git LFS."""
    r = subprocess.run(["git", "-C", str(privados), "check-attr", "filter", "--", caminho], capture_output=True,
                       text=True, check=False)  # fmt: skip
    return r.returncode == 0 and r.stdout.strip().endswith(": filter: lfs")


def _copia(origem: Path, privados: Path, caminho: str, sha: str) -> Path:
    destino = privados / caminho
    if destino.exists():
        raise JaGuardado(caminho)
    destino.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(origem, destino)
    if sha256(destino) != sha:
        destino.unlink()
        raise SystemExit(f"guarda no privado: a cópia de {origem} não tem o SHA-256 do original; nada foi guardado")
    return destino


def _exige_copia_de_trabalho(privados: Path) -> None:
    if not (privados / ".git").exists():
        raise SystemExit(f"guarda no privado: {privados} não é uma cópia de trabalho do {PRIVADOS}")


# ----------------------------------------------------------------------------------------------------------------------
# Downloads da SEC


def guarda_sec(arquivo: str, privados: Path, dados_brutos: Path, raiz: Path = RAIZ,
               hoje: Callable[[], date] = _hoje) -> dict[str, str]:  # fmt: skip
    """Copia um download da SEC registrado no manifesto dos EUA para `sec/<conjunto>/<data do download>/` do privado."""
    _exige_copia_de_trabalho(privados)
    if not (dados_brutos / "manifesto.csv").exists():
        raise SystemExit(f"guarda no privado: {dados_brutos} não é uma cópia de trabalho do dados-brutos")
    conjunto = CONJUNTOS_DA_SEC.get(arquivo.split("/", 1)[0])
    if conjunto is None:
        raise SystemExit(f"guarda no privado: {arquivo} não é download da SEC (só {', '.join(CONJUNTOS_DA_SEC)})")
    linhas = [r for r in le_csv(raiz / MANIFESTO_DOS_EUA) if r["arquivo"] == arquivo]
    if not linhas:
        raise SystemExit(f"guarda no privado: {arquivo} não está no {MANIFESTO_DOS_EUA}")
    r = linhas[-1]  # o download mais recente do arquivo
    dia = r["baixado_em_utc"][:10]
    if dia != hoje().isoformat():
        raise SystemExit(f"guarda no privado: {arquivo} foi baixado em {dia}; a guarda roda no mesmo dia do download")
    origem = raiz / DADOS_DOS_EUA / arquivo
    if not origem.is_file() or origem.stat().st_size != int(r["bytes"]) or sha256(origem) != r["sha256"]:
        raise SystemExit(f"guarda no privado: {origem} não tem o tamanho e o SHA-256 do {MANIFESTO_DOS_EUA}")
    caminho = f"sec/{conjunto}/{dia}/{origem.name}"
    if not no_lfs(privados, caminho):
        raise SystemExit(f"guarda no privado: o .gitattributes do {PRIVADOS} não manda {caminho} para o Git LFS")
    _copia(origem, privados, caminho, r["sha256"])
    da_pasta = {"arquivo": origem.name, "url": r["url"], "baixado_em_utc": r["baixado_em_utc"], "bytes": r["bytes"],
                "sha256": r["sha256"]}  # fmt: skip
    acrescenta(privados / f"sec/{conjunto}/manifesto.csv", COLUNAS_DA_PASTA, da_pasta)
    linha = {**da_pasta, "caminho": "", "fonte_da_hora": FONTE_DA_HORA, "onde": f"{PRIVADOS}: {caminho}",
             "registrado_em": MANIFESTO_DOS_EUA,
             "nota": f"download da SEC ({conjunto}) gravado pelo código congelado da frente dos EUA e copiado no mesmo "
             f"dia para o {PRIVADOS} (Git LFS) por chiocca.guarda_privado"}  # fmt: skip
    acrescenta(dados_brutos / "manifesto.csv", COLUNAS_DADOS_BRUTOS, linha)
    return linha


# ----------------------------------------------------------------------------------------------------------------------
# Resultados por companhia


def guarda_resultado(arquivo: Path, pasta: str, privados: Path, o_que: Mapping[str, str], raiz: Path = RAIZ,
                     hoje: Callable[[], date] = _hoje) -> dict[str, Any]:  # fmt: skip
    """Copia o resultado por companhia para `resultados/<pasta>/<data da execução>/` do privado e põe o SHA-256 no
    inventário dos dados brutos, como gerado e guardado no privado."""
    _exige_copia_de_trabalho(privados)
    if not PASTA.fullmatch(pasta):
        raise SystemExit(f"guarda no privado: pasta {pasta!r} fora do formato <estudo ou experimento>[/<versão>]")
    if not (o_que.get("pt") and o_que.get("en")):
        raise SystemExit("guarda no privado: diga o que o arquivo é em PT e EN (--o-que e --what)")
    if not arquivo.is_file():
        raise SystemExit(f"guarda no privado: {arquivo} não existe")
    gravado = datetime.fromtimestamp(arquivo.stat().st_mtime, timezone.utc)
    if gravado.date() != hoje():
        raise SystemExit(f"guarda no privado: {arquivo} foi gravado em {gravado.date().isoformat()}; a guarda roda no "
                         "mesmo dia da execução")  # fmt: skip
    sha = sha256(arquivo)
    caminho = f"resultados/{pasta}/{gravado.date().isoformat()}/{arquivo.name}"
    inv = inventario.le_inventario(raiz)
    if any(i["sha256"] == sha for i in inv["itens"]):
        raise SystemExit(f"guarda no privado: o SHA-256 de {arquivo} já está no inventário; mude a linha à mão")
    _copia(arquivo, privados, caminho, sha)
    try:
        origem = arquivo.resolve().relative_to(raiz.resolve()).as_posix()
    except ValueError:
        origem = arquivo.name
    acrescenta(privados / f"resultados/{pasta}/manifesto.csv", COLUNAS_DO_RESULTADO,
               {"arquivo": arquivo.name, "origem": origem, "gravado_em_utc": _iso(gravado),
                "bytes": arquivo.stat().st_size, "sha256": sha})  # fmt: skip
    item = {"sha256": sha, "citado_em": inventario.citados(raiz).get(sha, []), "situacao": PRIVADOS, "tipo": "gerado",
            "arquivo": caminho, "baixado_em": "", "afeta": {"pt": o_que["pt"], "en": o_que["en"]}}  # fmt: skip
    inv["itens"] = sorted([*inv["itens"], item], key=lambda i: str(i["sha256"]))
    (raiz / inventario.JSON).write_text(json.dumps(inv, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    inventario.grava_documentos(raiz)
    return item


# ----------------------------------------------------------------------------------------------------------------------


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    sub = ap.add_subparsers(dest="o_que_guardar", required=True)
    s = sub.add_parser("sec", help="downloads da SEC registrados no manifesto dos EUA")
    s.add_argument("arquivos", nargs="+")
    s.add_argument("--privados", type=Path, required=True)
    s.add_argument("--dados-brutos", type=Path, required=True)
    r = sub.add_parser("resultado", help="o resultado por companhia de um comando congelado ou de um experimento")
    r.add_argument("arquivo", type=Path)
    r.add_argument("--pasta", required=True, help="estudo, conferência ou experimento (por exemplo, estudo-1)")
    r.add_argument("--privados", type=Path, required=True)
    r.add_argument("--o-que", required=True, help="o que o arquivo é, em PT (vai para o inventário)")
    r.add_argument("--what", required=True, help="what the file is, in EN (goes to the inventory)")
    a = ap.parse_args(argv)
    if a.o_que_guardar == "sec":
        for arquivo in a.arquivos:
            linha = guarda_sec(arquivo, a.privados, a.dados_brutos)
            print(f"guardado: {linha['onde']} ({linha['bytes']} bytes)")
        return 0
    item = guarda_resultado(a.arquivo, a.pasta, a.privados, {"pt": a.o_que, "en": a.what})
    print(f"guardado: {PRIVADOS}: {item['arquivo']}; SHA-256 no inventário")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
