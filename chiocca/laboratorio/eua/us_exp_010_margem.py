"""A contagem pedida por Roberto em 15/12/2026 (item 3), depois do relatório do BR-EXP-001: nas elegíveis da margem do
US-EXP-010, quantas empresa-anos tinham m ≥ 1 em cada tamanho, sem rodar o experimento de novo.

Exploratório, não registrado. Lê, pela reserva, só a tabela por empresa-ano gravada pela execução de 14/12/2026
(`resultados/laboratorio/US-EXP-010-v1_empresa_anos.csv`), com o SHA-256 conferido com o da cópia guardada no
chiocca-dados-privados, e grava, pela saída, só contagens, com a máscara do laboratório (zero fica 0; de 1 a 4,
"menos de 5"), em `docs/laboratorio/resultados/US-EXP-010-v1-margem-m-de-1-ou-mais.json`.

A elegibilidade da margem é julgada no maior tamanho e não depende dele (`us_exp_010.motivo` só usa o tamanho na
despesa), então as elegíveis, e a contagem, são as mesmas nos quatro tamanhos. Com m ≥ 1, o custo da receita fictícia,
G − X = X × (1 − m) ÷ m, não é positivo: é o problema que o controle negativo do DPO pegou no BR-EXP-001 (emenda 3 da
ficha dele). Os números da margem do US-EXP-010 já não podem ser citados (decisão de Roberto de 14/12/2026); a
contagem só diz que o mesmo problema pode ter existido lá.

Uso: python -m chiocca.laboratorio.eua.us_exp_010_margem
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from typing import Any

import pandas as pd

from chiocca.base import RAIZ
from chiocca.laboratorio import registro, reserva, saida
from chiocca.laboratorio.eua import us_exp_010 as x

SHA_DA_TABELA = "ef6dd2ff58470b50dae921b687bb7387bbe93f0f8dca52e61c997a52e79d41ba"  # a gravada em 14/12/2026
GUARDADA = "chiocca-dados-privados: resultados/laboratorio/US-EXP-010-v1/2026-12-14/US-EXP-010-v1_empresa_anos.csv"
SAIDA = registro.RESULTADOS / f"{x.ID}-v{x.VERSAO}-margem-m-de-1-ou-mais.json"
MENOS_DE_5 = "menos de 5"


def mascara(n: int) -> int | str:
    """A máscara do laboratório: zero fica 0; de 1 a 4, "menos de 5". Com 5 ou mais empresa-anos, as companhias teriam
    de ser contadas antes de publicar, e a tabela não tem a companhia: a contagem para."""
    if n < 0:
        raise ValueError("contagem negativa")
    if n == 0:
        return 0
    if n < saida.MINIMO_DE_COMPANHIAS:
        return MENOS_DE_5
    raise ValueError(f"{n} empresa-anos: contar as companhias antes de publicar")


def conta(t: pd.DataFrame) -> dict[str, Any]:
    """As elegíveis da margem (sem motivo para ficar de fora) e, em cada tamanho, quantas delas têm m ≥ 1."""
    motivo = t["motivo_margem"]
    elegiveis = t[motivo.isna() | (motivo.astype(str).str.strip() == "")]
    m = pd.to_numeric(elegiveis["m"], errors="raise")
    return {
        "elegiveis_da_margem": int(len(elegiveis)),
        "m_de_1_ou_mais": {f"{p:.2f}": mascara(int((m >= 1).sum())) for p in x.TAMANHOS},
    }


def main() -> int:
    t, sha = reserva.le_intermediario(x.INTERMEDIARIA)
    if sha != SHA_DA_TABELA:
        raise SystemExit(f"{x.ID}: a tabela por empresa-ano não é a gravada em 14/12/2026 (SHA-256 {sha})")
    contagem = conta(t)
    res = json.loads(registro.resultado_de({"id": x.ID, "versao": x.VERSAO}).read_text(encoding="utf-8"))
    if contagem["elegiveis_da_margem"] != res["elegibilidade"]["margem"]["empresa_anos"]:
        raise SystemExit(f"{x.ID}: as elegíveis da margem não batem com o resultado registrado")
    resultado = {
        "id": x.ID,
        "versao_da_ficha": x.VERSAO,
        "rotulo": {"pt": "exploratório, não registrado", "en": "exploratory, not registered"},
        "pedido": {
            "pt": "Roberto, 15/12/2026, item 3: nas elegíveis da margem, quantas empresa-anos tinham m ≥ 1 em cada "
            "tamanho, sem rodar o experimento de novo",
            "en": "Roberto, 2026-12-15, item 3: among the company-years eligible for margin, how many had m ≥ 1 at "
            "each size, without running the experiment again",
        },
        "contado_em": datetime.now(timezone.utc).date().isoformat(),
        "tabela": {"arquivo": f"resultados/laboratorio/{x.INTERMEDIARIA}", "sha256": sha, "guardada": GUARDADA},
        **contagem,
    }
    print(f"{x.ID}: contagem gravada em {saida.grava(resultado, SAIDA).relative_to(RAIZ)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
