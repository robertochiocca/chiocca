"""O experimento US-EXP-008 v1 do laboratório (ficha aprovada por Roberto em 30/11/2026 com ajustes): os coeficientes
e o corte que a ficha cita de Beneish (1999), Tabela 3, p. 29, são os do v1 (chiocca/sinais/mscore.py)."""

from __future__ import annotations

import re

from chiocca.laboratorio import registro
from chiocca.sinais import mscore
from chiocca.sinais_amostra import CORTE_M


def test_coeficientes_e_corte_da_ficha_iguais_aos_do_v1() -> None:
    f = registro.le(registro.PASTA / "US-EXP-008-v1.json")
    texto = next(p["pt"] for p in f["parametros"] if p["pt"].startswith("Alerta:"))
    lidos = {n: float(v.replace("−", "-").replace(",", ".")) for n, v in re.findall(r"(\w+) (−?\d+,\d+)", texto)}
    assert lidos.pop("constante") == mscore.INTERCEPTO
    assert lidos == mscore.COEFICIENTES
    assert "M > −1,78" in texto and CORTE_M == -1.78
