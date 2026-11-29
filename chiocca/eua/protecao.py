"""Proteção do resultado do estudo dos EUA depois do carimbo (achado EUA-10 da auditoria, aprovado por Roberto).

O código congelado (`chiocca/eua/estudo.py`, `main`) só recusa um segundo cálculo se o JSON do resultado existir, e
não pode mudar (nem o `chiocca/eua/__init__.py`, que também está no registro). Este módulo fica fora dos registros e
acrescenta a recusa pelo carimbo: com `docs/carimbos/eua-resultado.txt` no repositório, cada arquivo que o carimbo
lista tem de existir e ter o SHA-256 carimbado. Um segundo cálculo, que exige apagar o JSON e grava outro (com outra
hora de execução), ou um JSON trocado, faz `problemas_do_resultado` acusar, e o teste `tests/test_eua_protecao.py`
falha no CI. Antes do carimbo, não há o que conferir.

Uso: python -m chiocca.eua.protecao   (confere; sai com erro se algo não bate)
"""

from __future__ import annotations

import sys
from pathlib import Path

from chiocca.base import RAIZ
from chiocca.eua import sec

CARIMBO = RAIZ / "docs" / "carimbos" / "eua-resultado.txt"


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


def main() -> int:
    problemas = problemas_do_resultado()
    for p in problemas:
        print(p, file=sys.stderr)
    if not problemas:
        print("o resultado carimbado está intacto")
    return 1 if problemas else 0


if __name__ == "__main__":
    raise SystemExit(main())
