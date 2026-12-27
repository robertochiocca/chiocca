"""O comando por experimento do laboratório do Brasil (fila em docs/laboratorio/brasil/, `laboratorio.ficha_br`).

Uso:
  python -m chiocca.laboratorio.brasil ID [--versao N]           (só confere se a ficha pode rodar)
  python -m chiocca.laboratorio.brasil ID [--versao N] --rodar   (roda, se puder)

Recusa rodar se a ficha não estiver aprovada e commitada, se houver mudança local, se a fila do Brasil tiver problema,
se houver um experimento em andamento na fila dos EUA (a regra de um por vez vale para as duas), se o resultado já
existir ou se as entradas da ficha não forem as do manifesto (`ficha_br.pode_rodar`), e também se o experimento não
tiver módulo. A base brasileira só é lida pela reserva do Brasil (`chiocca.laboratorio.reserva_br`), com o lacre do
produto.
"""

from __future__ import annotations

import argparse
import importlib
import sys

from chiocca.laboratorio import ficha_br

# O módulo de cada experimento, em chiocca/laboratorio/brasil/, só depois da aprovação da ficha por Roberto: a do
# BR-EXP-001, em 14/12/2026, com dois ajustes; a do BR-EXP-009, em 27/12/2026, com dois acréscimos; e as outras, em
# 25/12/2026.
EXPERIMENTOS: dict[str, str] = {
    "BR-EXP-001": "br_exp_001",
    "BR-EXP-002": "br_exp_002",
    "BR-EXP-003": "br_exp_003",
    "BR-EXP-004": "br_exp_004",
    "BR-EXP-006": "br_exp_006",
    "BR-EXP-007": "br_exp_007",
    "BR-EXP-008": "br_exp_008",
    "BR-EXP-009": "br_exp_009",
}


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="python -m chiocca.laboratorio.brasil")
    p.add_argument("id")
    p.add_argument("--versao", type=int, default=1)
    p.add_argument("--rodar", action="store_true")
    a = p.parse_args(sys.argv[1:] if argv is None else argv)
    problemas = ficha_br.pode_rodar(a.id, a.versao)
    if a.id not in EXPERIMENTOS:
        problemas.append(f"o experimento {a.id} não tem módulo: nada do laboratório roda antes da aprovação da ficha")
    if problemas:
        print("não pode rodar:\n- " + "\n- ".join(problemas))
        return 1
    if not a.rodar:
        print(f"{a.id} v{a.versao} pode rodar (use --rodar)")
        return 0
    modulo = importlib.import_module(f"chiocca.laboratorio.brasil.{EXPERIMENTOS[a.id]}")
    resultado: int = modulo.rodar(ficha_br.PASTA / f"{a.id}-v{a.versao}.json")
    return resultado
