"""A guarda dos arquivos de que a lista e a leitura dos dois braços precisam (rascunho do pré-registro, seção 4). Só
baixa e guarda, com data e SHA-256: não abre nenhum arquivo da CVM e não calcula nada.

- `corte` guarda a DFP e o ITR do último exercício encerrado, mesmo que não tenham mudado desde a última cópia (pedido
  de Roberto de 28/12/2026). A CVM só mantém os números da última versão: sem a cópia do dia do corte, quem entregar de
  novo depois dele apagaria a versão que vale. Roda em 30/04, de 2027 a 2032, e outra vez depois que a CVM refizer os
  arquivos, no domingo seguinte: a cópia do dia 30 só traz o que foi entregue até o domingo anterior.
- `lista` guarda, no dia da lista, o que mais ela lê: o FCA do exercício, o cadastro e a série do CDI.

Os dois programas só leem o que está guardado. Este módulo não faz parte deles e fica fora do registro.

    bash scripts/guarda_a_coleta.sh --corte                                    # numa sessão agendada: guarda e envia
    python -m chiocca.dois_bracos.guarda corte --dados-brutos CLONE --privados CLONE
    python -m chiocca.dois_bracos.guarda lista --dados-brutos CLONE --privados CLONE
"""

from __future__ import annotations

import argparse
import hashlib
import time
from collections.abc import Callable, Sequence
from datetime import datetime
from pathlib import Path

import pandas as pd

from chiocca import cdi, coleta_semanal, dados

PRIMEIRO_ANO_DO_CDI = 2009
NOTA_DO_CDI = ("série diária do CDI (SGS 4389), no formato de data/cdi_sgs4389.csv, baixada em blocos de cinco anos e "
               "gravada por chiocca.dois_bracos.guarda")  # fmt: skip

Baixa = Callable[[str], bytes]
Agora = Callable[[], datetime]


def _da_cvm(urls: Sequence[str], dados_brutos: Path, privados: Path, baixa: Baixa | None, agora: Agora,
            espera: Callable[[float], None]) -> None:  # fmt: skip
    """Guarda cada arquivo na pasta do dia, só no privado. O que não vier não impede os outros, e é dito no fim."""
    falhas = []
    for url in urls:
        nome = url.rsplit("/", 1)[1]
        if (privados / dados.DADOS_ABERTOS / dados.conjunto(url) / agora().date().isoformat() / nome).exists():
            print(f"{nome}: já guardado hoje", flush=True)
            continue
        try:
            coleta_semanal.guarda([url], dados_brutos, privados, baixa, agora, espera)
        except OSError as e:
            falhas.append(f"{nome} ({e})")
    if falhas:
        raise SystemExit(f"dois braços: não vieram: {'; '.join(falhas)}")


def corte(dados_brutos: Path, privados: Path, baixa: Baixa | None = None, agora: Agora = dados._agora,
          espera: Callable[[float], None] = time.sleep) -> None:  # fmt: skip
    """A DFP e o ITR do último exercício encerrado, mesmo iguais aos da última cópia."""
    ano = agora().year - 1
    urls = [f"{dados.BASE}/DOC/{c.upper()}/DADOS/{c}_cia_aberta_{ano}.zip" for c in ("dfp", "itr")]
    _da_cvm(urls, dados_brutos, privados, baixa, agora, espera)


def da_lista(dados_brutos: Path, privados: Path, baixa: Baixa | None = None,
             serie: Callable[[int, int], pd.DataFrame] = cdi.baixar, agora: Agora = dados._agora,
             espera: Callable[[float], None] = time.sleep) -> None:  # fmt: skip
    """O FCA do último exercício encerrado, o cadastro e a série do CDI até o fim dele."""
    ano = agora().year - 1
    urls = [f"{dados.BASE}/DOC/FCA/DADOS/fca_cia_aberta_{ano}.zip", f"{dados.BASE}/CAD/DADOS/cad_cia_aberta.csv"]
    _do_cdi(dados_brutos, ano, serie, agora())
    _da_cvm(urls, dados_brutos, privados, baixa, agora, espera)


def _do_cdi(dados_brutos: Path, ano: int, serie: Callable[[int, int], pd.DataFrame], hora: datetime) -> None:
    caminho = f"bcb/sgs-{cdi.SERIE}/{hora.date().isoformat()}/{cdi.SNAPSHOT.name}"
    destino = dados_brutos / caminho
    if destino.exists():
        print(f"{caminho}: já guardada hoje", flush=True)
        return
    d = serie(PRIMEIRO_ANO_DO_CDI, ano)
    destino.parent.mkdir(parents=True, exist_ok=True)
    d.to_csv(destino, index=False)
    b = destino.read_bytes()
    dados.acrescenta(dados_brutos / "manifesto.csv", dados.COLUNAS_DADOS_BRUTOS, {
        "caminho": caminho, "arquivo": destino.name,
        "url": cdi.URL.format(serie=cdi.SERIE, ini=f"01/01/{PRIMEIRO_ANO_DO_CDI}", fim=f"31/12/{ano}"),
        "baixado_em_utc": hora.strftime("%Y-%m-%dT%H:%M:%SZ"), "fonte_da_hora": "hora do download, gravada pelo código "
        "(chiocca.dois_bracos.guarda)", "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest(),
        "onde": "dados-brutos", "registrado_em": "manifesto.csv", "nota": NOTA_DO_CDI,
    })  # fmt: skip
    print(caminho, hashlib.sha256(b).hexdigest(), flush=True)


def main(argv: Sequence[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    p.add_argument("comando", choices=["corte", "lista"])
    p.add_argument("--dados-brutos", type=Path, required=True, help="um clone do ramo dados-brutos")
    p.add_argument("--privados", type=Path, required=True, help="um clone do chiocca-dados-privados")
    a = p.parse_args(argv)
    (corte if a.comando == "corte" else da_lista)(a.dados_brutos, a.privados)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
