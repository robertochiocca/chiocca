"""Recuperação dos perdidos do inventário que não mudam com o tempo (decisão de Roberto de 15/12/2026).

Baixa de novo, numa pasta nova, os documentos perdidos que são estáticos e compara o SHA-256 com o registrado:

- os três documentos do IPE da explicação da Americanas (`docs/fontes.md`, 07/11/2026), pelo `Link_Download` do índice
  do IPE de 2021 na cópia do `dados-brutos` igual à de 07/11/2026;
- as notas explicativas e o relatório do auditor da DFP de 2021 da Americanas (documento 112049 do ENET), pelas funções
  versionadas do leitor (`chiocca.v2.leitor.enet_documentos`);
- o `submissions.zip` do EDGAR da Fase 0 dos EUA: a SEC regera esse arquivo todo dia, e por isso só o tamanho anunciado
  pelo servidor é conferido (um pedido HEAD, sem baixar); se o tamanho for outro, os bytes não podem ser os registrados.

O que bater é marcado como "recuperado" no inventário e guardado (PDF no repositório privado, o resto no
`dados-brutos`); o que não bater continua perdido. Uma base que muda com o tempo não conta como recuperação.

Uso: `python -m chiocca.recuperacao PASTA` (grava `PASTA/recuperacao.json`).
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import os
import re
import sys
import urllib.request
import zipfile
from collections.abc import Mapping, Sequence
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

RAIZ = Path(__file__).resolve().parents[1]
INDICE_IPE_2021 = "brutos/2026-11-23/ipe_cia_aberta_2021.zip"  # bytes iguais aos da cópia de 07/11/2026
SHA_INDICE_IPE_2021 = "b5ad4dcc2c0376027a23ed372469feaea11bf0dfd7ac75e2bbe99fd6b8f78ee7"
AGENTE_CVM = "Mozilla/5.0 (compatible; leitor-documentos-publicos/1.0)"
EDGAR_SUBMISSIONS = "https://www.sec.gov/Archives/edgar/daily-index/bulkdata/submissions.zip"
_PROTOCOLO = re.compile(r"numProtocolo=(\d+)")

ALVOS: list[dict[str, Any]] = [
    {"sha256": "b908c6b35f161c86fc632faf0e4750fed6813be06c4cae7d1591c359cce1e877", "fonte": "ipe",
     "protocolo": "833599", "versao": 1, "nome": "ipe_833599.pdf"},
    {"sha256": "298cc4babae20cc142626d33ad1b01ec38ba17b3f87b1a4a58802d32eabbd638", "fonte": "ipe",
     "protocolo": "858751", "versao": 2, "nome": "ipe_858751_v2.pdf"},
    {"sha256": "fbd901da26543fe9d1aeee4e829ac88fd2ec7db8c28da31d70a883ba1bb71b7c", "fonte": "ipe",
     "protocolo": "875411", "versao": 1, "nome": "ipe_875411.pdf"},
    {"sha256": "a8a14bde47a708a265bcf406a3916b006777f96fa80609bf6055e6714c807f6f", "fonte": "enet_notas",
     "num_doc": "112049"},
    {"sha256": "aa25acf7fd620df9090c9683853be37693384f7492e939836f9bc9bc2059d787", "fonte": "enet_relatorio",
     "num_doc": "112049"},
    {"sha256": "399ad6356833045b3687152e80a87055131a65addbb91099a66bec926fb5e044", "fonte": "edgar",
     "bytes": 1577451757},
]  # fmt: skip


def _agora() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def linhas_do_ipe(indice: bytes, protocolos: Sequence[str]) -> list[dict[str, str]]:
    """As linhas do índice do IPE (só categoria, data, versão e link; o assunto não é lido) dos protocolos pedidos."""
    with zipfile.ZipFile(io.BytesIO(indice)) as z:
        nome = next(n for n in z.namelist() if n.endswith(".csv"))
        texto = z.read(nome).decode("latin1")
    out = []
    for r in csv.DictReader(io.StringIO(texto), delimiter=";"):
        m = _PROTOCOLO.search(r.get("Link_Download") or "")
        if m and m.group(1) in protocolos:
            out.append({"protocolo": m.group(1), "versao": r["Versao"].strip(), "categoria": r["Categoria"].strip(),
                        "data_entrega": r["Data_Entrega"].strip(), "link": r["Link_Download"].strip()})  # fmt: skip
    return out


def escolhe_link(linhas: Sequence[Mapping[str, str]], protocolo: str, versao: int) -> str:
    links = sorted({r["link"] for r in linhas if r["protocolo"] == protocolo and r["versao"] == str(versao)})
    if len(links) != 1:
        raise SystemExit(f"recuperação: o protocolo {protocolo}, versão {versao}, tem {len(links)} links no índice")
    return links[0]


def _baixa(url: str, agente: str) -> bytes:
    pedido = urllib.request.Request(url, headers={"User-Agent": agente})
    with urllib.request.urlopen(pedido, timeout=120) as r:
        dados: bytes = r.read()
    return dados


def _tamanho_anunciado(url: str, agente: str) -> int | None:
    pedido = urllib.request.Request(url, method="HEAD", headers={"User-Agent": agente})
    with urllib.request.urlopen(pedido, timeout=60) as r:
        n = r.headers.get("Content-Length")
    return int(n) if n else None


def compara(alvo: Mapping[str, Any], dados: bytes | None, **extra: Any) -> dict[str, Any]:
    out = {k: v for k, v in alvo.items()} | extra
    if dados is not None:
        out |= {"bytes_baixados": len(dados), "sha256_baixado": _sha(dados), "bate": _sha(dados) == alvo["sha256"]}
    return out


def recupera(pasta: Path, raiz: Path = RAIZ) -> list[dict[str, Any]]:
    from chiocca.inventario_dados_brutos import _git
    from chiocca.v2.leitor import enet_documentos

    if pasta.exists() and any(pasta.iterdir()):
        raise SystemExit(f"recuperação: {pasta} não está vazia")
    pasta.mkdir(parents=True, exist_ok=True)
    indice = _git(raiz, "show", f"origin/dados-brutos:{INDICE_IPE_2021}")
    if indice is None or _sha(indice) != SHA_INDICE_IPE_2021:
        raise SystemExit("recuperação: o índice do IPE de 2021 do dados-brutos não é o de 07/11/2026")
    linhas = linhas_do_ipe(indice, [a["protocolo"] for a in ALVOS if a["fonte"] == "ipe"])
    out = []
    for a in ALVOS:
        if a["fonte"] == "ipe":
            url = escolhe_link(linhas, a["protocolo"], a["versao"])
            quando = _agora()
            dados = _baixa(url, AGENTE_CVM)
            (pasta / a["nome"]).write_bytes(dados)
            out.append(compara(a, dados, url=url, baixado_em_utc=quando, arquivo=a["nome"]))
        elif a["fonte"] in ("enet_notas", "enet_relatorio"):
            cache = pasta / "enet_documentos"
            conteudo: bytes | None
            if a["fonte"] == "enet_notas":
                conteudo, meta = enet_documentos.notas(a["num_doc"], pasta=cache)
            else:
                texto, meta = enet_documentos.relatorio_do_auditor(a["num_doc"], pasta=cache)
                conteudo = None if texto is None else texto.encode("utf-8")
            arquivo = f"enet_documentos/{a['num_doc']}/{meta.get('arquivo', '')}"
            out.append(compara(a, conteudo, url=meta.get("url"), baixado_em_utc=meta.get("baixado_em_utc"),
                               arquivo=arquivo))  # fmt: skip
        else:
            agente = os.environ.get("SEC_USER_AGENT")
            if not agente:
                raise SystemExit("recuperação: falta a variável SEC_USER_AGENT")
            n = _tamanho_anunciado(EDGAR_SUBMISSIONS, agente)
            out.append(compara(a, None, url=EDGAR_SUBMISSIONS, consultado_em_utc=_agora(), bytes_anunciados=n,
                               bate=n == a["bytes"] and None))  # fmt: skip
    (pasta / "recuperacao.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return out


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        raise SystemExit("uso: python -m chiocca.recuperacao PASTA")
    for r in recupera(Path(argv[0]).resolve()):
        estado = "bate" if r.get("bate") else ("não bate" if r.get("bate") is False else "—")
        print(r["sha256"][:12], r["fonte"], estado)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
