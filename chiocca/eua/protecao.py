"""Proteção do resultado do estudo dos EUA depois do carimbo (achado EUA-10 da auditoria, aprovado por Roberto).

O código congelado (`chiocca/eua/estudo.py`, `main`) só recusa um segundo cálculo se o JSON do resultado existir, e
não pode mudar (nem o `chiocca/eua/__init__.py`, que também está no registro). Este módulo fica fora dos registros e
acrescenta a recusa pelo carimbo: com `docs/carimbos/eua-resultado.txt` no repositório, cada arquivo que o carimbo
lista tem de existir e ter o SHA-256 carimbado. Um segundo cálculo, que exige apagar o JSON e grava outro (com outra
hora de execução), ou um JSON trocado, faz `problemas_do_resultado` acusar, e o teste `tests/test_eua_protecao.py`
falha no CI. Antes do carimbo, não há o que conferir.

Também guarda o registro de SHA-256 do que veio depois do resultado e não estava em registro nenhum (`REGISTRO`): o
gerador do relatório, o script da contagem corrigida, o script das contagens e os três JSON depois do resultado, mais o
próprio carimbo como âncora (apagá-lo faria os testes do resultado voltarem a pular). Mudar qualquer um faz o teste
falhar; uma mudança decidida por Roberto exige um registro novo, num commit próprio.

Uso: python -m chiocca.eua.protecao              (confere; sai com erro se algo não bate)
     python -m chiocca.eua.protecao --registrar  (uma vez: grava docs/eua_protecao_registro.json)
"""

from __future__ import annotations

import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from chiocca.base import RAIZ
from chiocca.eua import sec

CARIMBO = RAIZ / "docs" / "carimbos" / "eua-resultado.txt"
REGISTRO = RAIZ / "docs" / "eua_protecao_registro.json"
ARQUIVOS = (
    "chiocca/eua/relatorio.py",  # o gerador do relatório do resultado
    "chiocca/eua/depois_do_resultado.py",  # o script da contagem corrigida e do documento depois do resultado
    "chiocca/eua/contagens_depois.py",  # o script das contagens da auditoria (EUA-03, EUA-06 e a divisão do EUA-06e)
    "docs/eua_depois_do_resultado.json",
    "docs/eua_depois_do_resultado_contagens.json",
    "docs/eua_depois_do_resultado_minoritarios.json",
    "docs/carimbos/eua-resultado.txt",  # âncora: o carimbo do resultado
)


def carimbados(carimbo: Path = CARIMBO) -> dict[str, str]:
    """Os arquivos que o carimbo lista, com o SHA-256 de cada um (a linha do commit não é arquivo)."""
    out: dict[str, str] = {}
    for linha in carimbo.read_text(encoding="utf-8").splitlines():
        if linha.startswith("#") or "  " not in linha:
            continue
        valor, nome = linha.split("  ", 1)
        if "/" in nome and len(valor) == 64:
            out[nome.strip()] = valor
    return out


def problemas_do_resultado(raiz: Path = RAIZ, carimbo: Path | None = None) -> list[str]:
    """Vazio se o resultado carimbado está intacto (ou se ainda não há carimbo); senão, o que não bate."""
    carimbo = carimbo if carimbo is not None else raiz / CARIMBO.relative_to(RAIZ)
    if not carimbo.exists():
        return []
    lista = carimbados(carimbo)
    if not lista:
        return [f"{carimbo.name} não lista nenhum arquivo"]
    problemas = []
    for nome, sha in lista.items():
        arquivo = raiz / nome
        if not arquivo.exists():
            problemas.append(f"{nome} não existe, mas o carimbo existe: o cálculo é único e não roda de novo")
        elif sec.sha256(arquivo) != sha:
            problemas.append(f"{nome} não tem o SHA-256 carimbado: o resultado registrado não pode ser trocado")
    return problemas


def problemas_do_registro(raiz: Path = RAIZ, registro: Path | None = None) -> list[str]:
    """Vazio se cada arquivo do registro existe e tem o SHA-256 registrado (ou se o registro ainda não existe)."""
    registro = registro if registro is not None else raiz / REGISTRO.relative_to(RAIZ)
    if not registro.exists():
        return []
    arquivos = json.loads(registro.read_text(encoding="utf-8"))["arquivos"]
    problemas = []
    for nome, sha in arquivos.items():
        arquivo = raiz / nome
        if not arquivo.exists():
            problemas.append(f"{nome} está no registro de proteção e não existe")
        elif sec.sha256(arquivo) != sha:
            problemas.append(f"{nome} mudou depois do registro de proteção")
    return problemas


def registrar() -> dict[str, object]:
    if REGISTRO.exists():
        raise SystemExit(f"{REGISTRO.relative_to(RAIZ)} já existe: um registro novo só com decisão de Roberto")
    if problemas_do_resultado():
        raise SystemExit("o resultado carimbado não está intacto")
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=RAIZ, capture_output=True, text=True, check=True)
    return {
        "o_que_e": "registro de SHA-256 do que veio depois do resultado dos EUA e não estava em registro nenhum "
        "(achado EUA-10, aprovado por Roberto): o gerador do relatório, os scripts da contagem corrigida e das "
        "contagens, os JSON depois do resultado e o carimbo como âncora",
        "registrado_em_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "commit_anterior": commit.stdout.strip(),
        "arquivos": {nome: sec.sha256(RAIZ / nome) for nome in ARQUIVOS},
    }


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv == ["--registrar"]:
        d = registrar()
        REGISTRO.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"gravado em {REGISTRO.relative_to(RAIZ)}")
        return 0
    problemas = problemas_do_resultado() + problemas_do_registro()
    for p in problemas:
        print(p, file=sys.stderr)
    if not problemas:
        print("o resultado carimbado e o registro de proteção estão intactos")
    return 1 if problemas else 0


if __name__ == "__main__":
    raise SystemExit(main())
