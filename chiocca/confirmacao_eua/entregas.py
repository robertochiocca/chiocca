"""A leitura das entregas do `submissions.zip` com a data-limite como parâmetro (rascunho do pré-registro, seção 9.2,
item 2).

`chiocca.eua.itens.entregas` (congelada) descarta toda entrega posterior a 30/04/2026 por uma constante. Esta é a mesma
leitura, linha por linha, com a data-limite como parâmetro; com o limite de 30/04/2026, a saída é idêntica à da
congelada (o teste confere nos dados sintéticos, no CI, e no `submissions.zip` local do cálculo único, fora do CI). As
entregas posteriores ao limite são descartadas ao percorrer o arquivo, antes de serem devolvidas. Quem decide o limite
de cada análise é a reserva (`chiocca.confirmacao_eua.reserva`).
"""

from __future__ import annotations

import json
import re
import zipfile
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import Any

from chiocca.eua import itens


def entregas(
    caminho: Path,
    formularios: Iterable[str] = ("8-K", "8-K/A", "10-K", "10-K/A"),
    primeiro_ano: int = itens.PRIMEIRO_ANO,
    ultima_data: str = itens.ULTIMA_DATA,
) -> Iterator[dict[str, Any]]:
    """As entregas dos formulários pedidos, de `primeiro_ano` até `ultima_data` (AAAA-MM-DD), uma linha por companhia
    e entrega, na mesma ordem e com os mesmos campos de `itens.entregas`."""
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", ultima_data):
        raise ValueError(f"data-limite fora do formato AAAA-MM-DD: {ultima_data!r}")
    alvo = set(formularios)
    with zipfile.ZipFile(caminho) as z:
        for nome in z.namelist():
            if not nome.endswith(".json"):
                continue
            dados = json.loads(z.read(nome))
            if "filings" in dados:  # o arquivo principal da companhia
                cik, bloco = int(dados["cik"]), dados["filings"]["recent"]
            else:  # arquivo complementar: CIK##########-submissions-NNN.json
                cik, bloco = int(nome[3:13]), dados
            for adsh, dia, form, its in itens._colunas(bloco):
                if form in alvo and primeiro_ano <= int(dia[:4]) and dia[:10] <= ultima_data:
                    yield {"cik": cik, "adsh": adsh, "data": dia, "form": form, "itens": its or ""}
