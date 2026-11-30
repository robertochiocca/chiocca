"""Ponto de entrada da montagem da base só com os exercícios de 2010 a 2023 (achado BR-01 da auditoria, decisão de
Roberto de 30/11/2026).

`chiocca/montar_base.py` é congelado e, chamado sem anos, usa o padrão de 2010 a 2025, que processa exercícios lacrados
(o desvio de 23/11/2026, registrado no plano do v2). Este módulo fica fora dos registros e chama a mesma função `monta`
sempre com 2010 a 2023: não aceita anos, e recusa rodar se o lacre do produto não liberar 2023. Nenhum sinal é
calculado; as saídas são as do script congelado (`data/base/` e a lista de pendências do ENET, fora do Git).

Uso: python -m chiocca.montar_base_ate_2023
"""

from __future__ import annotations

import sys

from chiocca import base, montar_base
from chiocca.cvm import Fontes
from chiocca.v2.lacre import ULTIMO_EXERCICIO_LIBERADO

PRIMEIRO, ULTIMO = 2010, 2023


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv:
        raise SystemExit("este ponto de entrada não aceita anos: monta sempre os exercícios de 2010 a 2023")
    if ULTIMO > ULTIMO_EXERCICIO_LIBERADO:
        raise SystemExit(f"o lacre do produto libera só até {ULTIMO_EXERCICIO_LIBERADO}")
    fontes = Fontes(base.BRUTOS, base.CACHE_ENET)
    m = montar_base.monta(fontes, range(2010, 2024))
    print(m.groupby(["exercicio", "status"]).size().unstack(fill_value=0).to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
