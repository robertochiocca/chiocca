"""O comando por experimento do laboratório dos EUA (docs/laboratorio-eua.md, seção 2).

Uso:
  python -m chiocca.laboratorio.eua ID [--versao N]           (só confere se a ficha pode rodar)
  python -m chiocca.laboratorio.eua ID [--versao N] --rodar   (roda, se puder)

Recusa rodar se a ficha não estiver aprovada e commitada, se a anterior não tiver o resultado e o relatório, se houver
mudança local, se uma entrada não tiver o SHA-256 da ficha ou se o resultado já existir (`registro.pode_rodar`), e
também se o experimento ainda não tiver módulo: no portão 4 nenhum tem, e nada do laboratório roda. Recusa ainda
enquanto houver um experimento em andamento na fila do Brasil (`ficha_br.em_andamento_no_brasil`): a regra de um
experimento por vez vale para as duas filas juntas.
"""

from __future__ import annotations

import argparse
import importlib
import sys

from chiocca.laboratorio import ficha_br, registro

# O módulo de cada experimento, em chiocca/laboratorio/eua/, só depois da aprovação da ficha (vazio no portão 4; o
# EUA-03, o US-EXP-005, o US-EXP-008 e o US-EXP-006 entraram depois das aprovações de Roberto de 30/11/2026; o
# US-EXP-007, depois da de 07/12/2026; o US-EXP-009, depois da de 13/12/2026; o US-EXP-010, depois da de 14/12/2026;
# o US-EXP-011, depois do desenho aprovado por Roberto em 26/12/2026).
EXPERIMENTOS: dict[str, str] = {
    "EUA-03": "eua_03",
    "US-EXP-005": "us_exp_005",
    "US-EXP-008": "us_exp_008",
    "US-EXP-006": "us_exp_006",
    "US-EXP-007": "us_exp_007",
    "US-EXP-009": "us_exp_009",
    "US-EXP-010": "us_exp_010",
    "US-EXP-011": "us_exp_011",
}
# Uma versão da ficha com módulo próprio (a avaliação do rastro, aprovada por Roberto em 01/12/2026); as outras versões
# usam o módulo do experimento.
VERSOES: dict[tuple[str, int], str] = {("US-EXP-006", 2): "us_exp_006_v2"}


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="python -m chiocca.laboratorio.eua")
    p.add_argument("id")
    p.add_argument("--versao", type=int, default=1)
    p.add_argument("--rodar", action="store_true")
    a = p.parse_args(sys.argv[1:] if argv is None else argv)
    problemas = registro.pode_rodar(a.id, a.versao)
    problemas += [f"um experimento em andamento na fila do Brasil: {x}" for x in ficha_br.em_andamento_no_brasil()]
    if a.id not in EXPERIMENTOS:
        problemas.append(f"o experimento {a.id} não tem módulo: nada do laboratório roda antes da aprovação da ficha")
    if problemas:
        print("não pode rodar:\n- " + "\n- ".join(problemas))
        return 1
    if not a.rodar:
        print(f"{a.id} v{a.versao} pode rodar (use --rodar)")
        return 0
    modulo = importlib.import_module(f"chiocca.laboratorio.eua.{VERSOES.get((a.id, a.versao), EXPERIMENTOS[a.id])}")
    resultado: int = modulo.rodar(registro.PASTA / f"{a.id}-v{a.versao}.json")
    return resultado
