"""Download dos dados abertos da CVM, guardado no `dados-brutos` antes do uso, e verificação por hash.

Arquivos: DFP anual de todos os anos disponíveis (2010 a 2026), FCA dos mesmos anos (setor de cada ano,
emenda 5), cadastro de companhias abertas (inclui as canceladas) e os dicionários de dados.

Desde a mudança b do mapa dos arquivos (decisão de Roberto de 15/12/2026), o download grava cada arquivo direto numa
cópia de trabalho do branch `dados-brutos`, em `cvm/dados-abertos/<conjunto>/<data do download>/<nome>` (os dicionários
em `metadados`), com uma linha no manifesto da pasta do conjunto (`cvm/dados-abertos/<conjunto>/manifesto.csv`: nome,
endereço, data e hora do download, bytes e SHA-256) e outra no manifesto da raiz do branch; os dois só se acrescentam.
Só depois de todos guardados, cada arquivo é copiado para `data/brutos/cvm/`, onde o leitor congelado lê, conferindo o
SHA-256. Um caminho do dia que já existe no `dados-brutos` não é regravado: o branch só recebe arquivo novo. Depois de
baixar: commit e envio do `dados-brutos` no mesmo dia, sem force push, com o SHA do commit relatado.

O `data/manifesto_brutos.csv` é o registro das cópias de 07/11/2026 (citado pelo pré-registro do estudo 2 e pela ficha
do BR-EXP-001) e nenhum comando o reescreve; `verificar` confere os arquivos de `data/brutos/cvm/` contra ele. A CVM
regera os arquivos (docs/reconhecimento.md, 1.1): um download novo pode ter outro hash, e `verificar` acusa esses
arquivos.

Formulário de Referência (Fase F1, 11/11/2026): os arquivos de 2010 a 2024 (o de 2024 traz o exercício de 2023; o de
2025 já é do exercício lacrado) entram por um comando próprio, que só baixa esses arquivos (os outros de
`data/brutos/cvm/` não mudam, e a base do invariante não muda).

Fatos relevantes e comunicados (Fase F2a, 12/11/2026): os índices do IPE de 2010 a 2024 (só metadados de cada
documento entregue no ano: data de entrega, categoria, assunto, protocolo e link; o conteúdo dos documentos não é
baixado) entram por um comando próprio, como o Formulário de Referência. O de 2025 em diante não é baixado aqui: só o
monitor (chiocca.v2.monitor) olha os metadados, sem guardar o assunto.

Uso:
  python -m chiocca.dados baixar --dados-brutos PASTA      # DFP, FCA, cadastro e dicionários
  python -m chiocca.dados baixar-fre --dados-brutos PASTA  # só o Formulário de Referência de 2010 a 2024
  python -m chiocca.dados baixar-ipe --dados-brutos PASTA  # só os índices do IPE de 2010 a 2024
  python -m chiocca.dados verificar   # confere data/brutos/cvm contra o registro de 07/11/2026 (sem rede)
`PASTA` é uma cópia de trabalho do branch `dados-brutos` (`git worktree add ../dados-brutos dados-brutos`).
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import os
import time
import urllib.error
import urllib.request
from collections.abc import Callable, Sequence
from datetime import datetime, timezone
from pathlib import Path

from chiocca.enet_guardado import COLUNAS_DADOS_BRUTOS, acrescenta

RAIZ = Path(__file__).resolve().parents[1]
BRUTOS = Path(os.environ.get("CHIOCCA_CVM_RAW", RAIZ / "data" / "brutos" / "cvm"))
MANIFESTO = RAIZ / "data" / "manifesto_brutos.csv"
BASE = "https://dados.cvm.gov.br/dados/CIA_ABERTA"
ANOS = range(2010, 2027)
AGENTE = "Mozilla/5.0 (compatible; chiocca-system/0.1)"
DADOS_ABERTOS = "cvm/dados-abertos"  # no `dados-brutos` (mudança b do mapa dos arquivos)
CONJUNTOS = ("dfp", "fca", "fre", "ipe", "cadastro", "metadados")
COLUNAS_DA_PASTA = ("arquivo", "url", "baixado_em_utc", "bytes", "sha256")
FONTE_DA_HORA = "hora do download, gravada pelo código (chiocca.dados)"
NOTA = "dados abertos da CVM, gravados por chiocca.dados antes do uso (mudança b do mapa dos arquivos)"


def urls() -> list[str]:
    return (
        [
            f"{BASE}/DOC/DFP/META/meta_dfp_cia_aberta_txt.zip",
            f"{BASE}/DOC/FCA/META/fca_cia_aberta.zip",
            f"{BASE}/CAD/DADOS/cad_cia_aberta.csv",
            f"{BASE}/CAD/META/meta_cad_cia_aberta.txt",
        ]
        + [f"{BASE}/DOC/DFP/DADOS/dfp_cia_aberta_{a}.zip" for a in ANOS]
        + [f"{BASE}/DOC/FCA/DADOS/fca_cia_aberta_{a}.zip" for a in ANOS]
    )


def urls_fre() -> list[str]:
    return [f"{BASE}/DOC/FRE/DADOS/fre_cia_aberta_{a}.zip" for a in range(2010, 2025)]


def urls_ipe() -> list[str]:
    return [f"{BASE}/DOC/IPE/DADOS/ipe_cia_aberta_{a}.zip" for a in range(2010, 2025)]


def sha256(caminho: Path) -> str:
    h = hashlib.sha256()
    with caminho.open("rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def _baixa(url: str) -> bytes:
    for tentativa in range(5):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": AGENTE})
            with urllib.request.urlopen(req, timeout=600) as r:
                return bytes(r.read())
        except urllib.error.HTTPError as e:
            if e.code < 500 or tentativa == 4:
                raise
            time.sleep(2 ** (tentativa + 1))
        except OSError:
            if tentativa == 4:
                raise
            time.sleep(2 ** (tentativa + 1))
    raise RuntimeError(url)


class JaGuardado(Exception):
    """O caminho do dia já existe no `dados-brutos`: o branch só recebe arquivo novo."""


def conjunto(url: str) -> str:
    """A pasta do conjunto no `dados-brutos`, pelo endereço; os dicionários (`META`) vão para `metadados`."""
    partes = url.removeprefix(f"{BASE}/").split("/")
    c = ""
    if len(partes) >= 3 and partes[-2] in ("DADOS", "META"):
        c = "metadados" if partes[-2] == "META" else "cadastro" if partes[0] == "CAD" else partes[1].lower()
    if c not in CONJUNTOS:
        raise SystemExit(f"download da CVM: endereço fora dos conjuntos do mapa: {url}")
    return c


def _agora() -> datetime:
    return datetime.now(timezone.utc).replace(microsecond=0)


def guarda(url: str, dados_brutos: Path, baixa: Callable[[str], bytes] = _baixa,
           agora: Callable[[], datetime] = _agora) -> dict[str, str]:  # fmt: skip
    """Baixa um arquivo e o grava na pasta do dia do conjunto no `dados-brutos`, com a linha no manifesto da pasta do
    conjunto e a do manifesto da raiz."""
    b = baixa(url)
    hora = agora()
    nome = url.rsplit("/", 1)[1]
    pasta = f"{DADOS_ABERTOS}/{conjunto(url)}"
    caminho = f"{pasta}/{hora.date().isoformat()}/{nome}"
    destino = dados_brutos / caminho
    if destino.exists():
        raise JaGuardado(caminho)
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_bytes(b)
    sha = hashlib.sha256(b).hexdigest()
    if sha256(destino) != sha:
        raise SystemExit(f"download da CVM: {caminho} foi gravado com outro SHA-256")
    quando = hora.strftime("%Y-%m-%dT%H:%M:%SZ")
    acrescenta(dados_brutos / pasta / "manifesto.csv", COLUNAS_DA_PASTA,
               {"arquivo": nome, "url": url, "baixado_em_utc": quando, "bytes": len(b), "sha256": sha})  # fmt: skip
    acrescenta(dados_brutos / "manifesto.csv", COLUNAS_DADOS_BRUTOS, {
        "caminho": caminho, "arquivo": nome, "url": url, "baixado_em_utc": quando, "fonte_da_hora": FONTE_DA_HORA,
        "bytes": len(b), "sha256": sha, "onde": "dados-brutos", "registrado_em": f"{pasta}/manifesto.csv",
        "nota": NOTA,
    })  # fmt: skip
    return {"caminho": caminho, "arquivo": nome, "sha256": sha}


def para_o_uso(dados_brutos: Path, caminho: str, sha: str, pasta: Path = BRUTOS) -> Path:
    """Copia um arquivo já guardado para a pasta de uso (`data/brutos/cvm/`), conferindo o SHA-256."""
    b = (dados_brutos / caminho).read_bytes()
    if hashlib.sha256(b).hexdigest() != sha:
        raise SystemExit(f"download da CVM: {caminho} não tem o SHA-256 do manifesto")
    pasta.mkdir(parents=True, exist_ok=True)
    destino = pasta / Path(caminho).name
    destino.write_bytes(b)
    return destino


def baixar(
    lista: Sequence[str],
    dados_brutos: Path,
    pasta: Path = BRUTOS,
    baixa: Callable[[str], bytes] = _baixa,
    agora: Callable[[], datetime] = _agora,
    espera: Callable[[float], None] = time.sleep,
) -> list[dict[str, str]]:
    """Guarda todos os arquivos da lista no `dados-brutos` e só depois copia cada um para a pasta de uso."""
    if not (dados_brutos / "manifesto.csv").is_file():
        raise SystemExit(f"download da CVM: {dados_brutos} não é uma cópia de trabalho do dados-brutos")
    guardados = []
    for i, url in enumerate(lista):
        if i:
            espera(1)
        guardados.append(guarda(url, dados_brutos, baixa, agora))
        print(guardados[-1]["caminho"], flush=True)
    for g in guardados:
        para_o_uso(dados_brutos, g["caminho"], g["sha256"], pasta)
    return guardados


def verificar(pasta: Path = BRUTOS, manifesto: Path = MANIFESTO) -> list[str]:
    """Devolve a lista de problemas (vazia se tudo bate)."""
    problemas = []
    with manifesto.open(encoding="utf-8", newline="") as f:
        for linha in csv.DictReader(f):
            caminho = pasta / linha["arquivo"]
            if not caminho.exists():
                problemas.append(f"faltando: {linha['arquivo']}")
            elif sha256(caminho) != linha["sha256"]:
                problemas.append(f"hash diferente: {linha['arquivo']}")
    return problemas


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m chiocca.dados", description=(__doc__ or "").split("\n", 1)[0])
    ap.add_argument("comando", choices=("baixar", "baixar-fre", "baixar-ipe", "verificar"))
    ap.add_argument("--dados-brutos", type=Path, help="cópia de trabalho do branch dados-brutos (para baixar)")
    a = ap.parse_args(argv)
    if a.comando == "verificar":
        p = verificar()
        print("\n".join(p) if p else "todos os arquivos batem com o manifesto")
        return 1 if p else 0
    if a.dados_brutos is None:
        ap.error("o download guarda no dados-brutos antes do uso: passe --dados-brutos PASTA")
    lista = {"baixar": urls, "baixar-fre": urls_fre, "baixar-ipe": urls_ipe}[a.comando]()
    baixar(lista, a.dados_brutos)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
