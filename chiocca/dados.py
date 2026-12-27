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

Dado de pessoa física (BR-19, opção A, decisão de Roberto em resposta ao relatório de 21/12/2026, à noite): desde
22/12/2026, todo arquivo com dado de pessoa (`chiocca.sem_nomes.com_pessoa`: a DFP, o ITR, o FCA, o FRE, o IPE de cada
ano e o cadastro) vai direto para uma cópia de trabalho do `chiocca-dados-privados` (`--privados`), na mesma pasta de
conjunto (`cvm/dados-abertos/<conjunto>/<data do download>/<nome>`), com a linha no manifesto da pasta do privado e a
linha no manifesto da raiz do `dados-brutos` que diz onde está; nunca para o `dados-brutos`. Para o `dados-brutos` vai
só a versão sem nomes (`cvm/sem-nomes/<conjunto>/<data>/<nome>`), e só da DFP, do ITR e do FCA de exercícios liberados
pelo lacre (até 2023) e do cadastro; os outros não são abertos (o lacre) e não têm versão pública. A linha da versão sem
nomes diz o SHA-256 do original e o do script. Os dicionários (`metadados`) não têm dado de pessoa e vão para o
`dados-brutos` como antes. A pasta de uso (`data/brutos/cvm/`) recebe o original, do privado.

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

Informações trimestrais (25/12/2026, item 5 da decisão de Roberto): os zips do ITR de 2011 a 2023, todos dentro do
lacre, entram por um comando próprio. O de 2024 em diante não é baixado aqui: só a coleta semanal
(chiocca.coleta_semanal) o guarda no privado, sem abrir (decisões de Roberto de 25/12/2026 e de 26/12/2026).

Uso:
  python -m chiocca.dados baixar --dados-brutos PASTA --privados CLONE      # DFP, FCA, cadastro e dicionários
  python -m chiocca.dados baixar-fre --dados-brutos PASTA --privados CLONE  # só o Formulário de Referência, 2010 a 2024
  python -m chiocca.dados baixar-ipe --dados-brutos PASTA --privados CLONE  # só os índices do IPE de 2010 a 2024
  python -m chiocca.dados baixar-itr --dados-brutos PASTA --privados CLONE  # só o ITR de 2011 a 2023
  python -m chiocca.dados verificar   # confere data/brutos/cvm contra o registro de 07/11/2026 (sem rede)
`PASTA` é uma cópia de trabalho do branch `dados-brutos` (`git worktree add ../dados-brutos dados-brutos`); `CLONE`, uma
do `chiocca-dados-privados`.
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

from chiocca import sem_nomes
from chiocca.enet_guardado import COLUNAS_DA_PASTA, COLUNAS_DADOS_BRUTOS, PRIVADOS, acrescenta

RAIZ = Path(__file__).resolve().parents[1]
BRUTOS = Path(os.environ.get("CHIOCCA_CVM_RAW", RAIZ / "data" / "brutos" / "cvm"))
MANIFESTO = RAIZ / "data" / "manifesto_brutos.csv"
BASE = "https://dados.cvm.gov.br/dados/CIA_ABERTA"
ANOS = range(2010, 2027)
AGENTE = "Mozilla/5.0 (compatible; chiocca-system/0.1)"
DADOS_ABERTOS = "cvm/dados-abertos"  # no `dados-brutos` (mudança b do mapa dos arquivos)
CONJUNTOS = ("dfp", "itr", "fca", "fre", "ipe", "cadastro", "metadados")
FONTE_DA_HORA = "hora do download, gravada pelo código (chiocca.dados)"
NOTA = "dados abertos da CVM, gravados por chiocca.dados antes do uso (mudança b do mapa dos arquivos)"
NOTA_PRIVADO = "; dado de pessoa física: só no chiocca-dados-privados (BR-19, opção A)"
ULTIMO_COM_VERSAO_SEM_NOMES = 2023  # o lacre: a DFP, o ITR e o FCA de 2024 em diante não são abertos para gerar nada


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


def urls_itr() -> list[str]:
    return [f"{BASE}/DOC/ITR/DADOS/itr_cia_aberta_{a}.zip" for a in range(2011, ULTIMO_COM_VERSAO_SEM_NOMES + 1)]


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


def tem_versao_sem_nomes(nome: str) -> bool:
    """Só a DFP, o ITR e o FCA de exercícios liberados pelo lacre e o cadastro. Os outros com dado de pessoa não são
    abertos aqui."""
    m = sem_nomes.DADO_DA_CVM.search(nome)
    if m is None:
        return False
    if m.group(1):
        return True
    return m.group(2) in ("dfp", "fca", "itr") and int(nome.rsplit("_", 1)[1][:4]) <= ULTIMO_COM_VERSAO_SEM_NOMES


def guarda(url: str, dados_brutos: Path, baixa: Callable[[str], bytes] = _baixa,
           agora: Callable[[], datetime] = _agora, privados: Path | None = None,
           com_a_sem_nomes: bool = True) -> dict[str, str]:  # fmt: skip
    """Baixa um arquivo e o grava na pasta do dia do conjunto, com a linha no manifesto da pasta do conjunto e a do
    manifesto da raiz do `dados-brutos`: no `dados-brutos` se não tem dado de pessoa; senão, no privado, e no
    `dados-brutos` só a versão sem nomes, quando houver (`tem_versao_sem_nomes`). A coleta semanal passa
    `com_a_sem_nomes=False`: tudo fica no privado, e o arquivo não é aberto (decisão de Roberto de 26/12/2026)."""
    b = baixa(url)
    hora = agora()
    nome = url.rsplit("/", 1)[1]
    pasta = f"{DADOS_ABERTOS}/{conjunto(url)}"
    caminho = f"{pasta}/{hora.date().isoformat()}/{nome}"
    pessoa = sem_nomes.com_pessoa(caminho)
    if pessoa and privados is None:
        raise SystemExit(f"download da CVM: {nome} tem dado de pessoa física e vai só para o {PRIVADOS} (BR-19): "
                         "passe --privados CLONE")  # fmt: skip
    repositorio = privados if pessoa and privados is not None else dados_brutos
    destino = repositorio / caminho
    if destino.exists():
        raise JaGuardado(caminho)
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_bytes(b)
    sha = hashlib.sha256(b).hexdigest()
    if sha256(destino) != sha:
        raise SystemExit(f"download da CVM: {caminho} foi gravado com outro SHA-256")
    quando = hora.strftime("%Y-%m-%dT%H:%M:%SZ")
    acrescenta(repositorio / pasta / "manifesto.csv", COLUNAS_DA_PASTA,
               {"arquivo": nome, "url": url, "baixado_em_utc": quando, "bytes": len(b), "sha256": sha})  # fmt: skip
    acrescenta(dados_brutos / "manifesto.csv", COLUNAS_DADOS_BRUTOS, {
        "caminho": "" if pessoa else caminho, "arquivo": nome, "url": url, "baixado_em_utc": quando,
        "fonte_da_hora": FONTE_DA_HORA, "bytes": len(b), "sha256": sha,
        "onde": f"{PRIVADOS}: {caminho}" if pessoa else "dados-brutos",
        "registrado_em": f"{PRIVADOS}: {pasta}/manifesto.csv" if pessoa else f"{pasta}/manifesto.csv",
        "nota": NOTA + (NOTA_PRIVADO if pessoa else ""),
    })  # fmt: skip
    out = {"caminho": caminho, "arquivo": nome, "sha256": sha, "onde": PRIVADOS if pessoa else "dados-brutos"}
    if pessoa and com_a_sem_nomes and tem_versao_sem_nomes(nome):
        out["sem_nomes"] = guarda_sem_nomes(destino, caminho, url, quando, dados_brutos, agora)
    return out


def guarda_sem_nomes(original: Path, caminho: str, url: str, baixado_em: str, dados_brutos: Path,
                     agora: Callable[[], datetime] = _agora) -> str:  # fmt: skip
    """Gera a versão sem nomes do original (no privado) e a grava no `dados-brutos`, na pasta do dia em que é gerada,
    com a linha no manifesto da raiz (o SHA-256 do original e o do script). Devolve o caminho."""
    hora = agora()
    gerado_em = hora.strftime("%Y-%m-%dT%H:%M:%SZ")
    destino = sem_nomes.caminho_sem_nomes(original.name, hora.date().isoformat())
    if (dados_brutos / destino).exists():
        raise JaGuardado(destino)
    g = sem_nomes.gerar(original, dados_brutos / destino)
    script = sem_nomes.script()
    acrescenta(dados_brutos / "manifesto.csv", COLUNAS_DADOS_BRUTOS, {
        "caminho": destino, "arquivo": original.name, "url": "", "baixado_em_utc": gerado_em,
        "fonte_da_hora": f"a hora de gravação da versão sem nomes (não é download); o original foi baixado em "
                         f"{baixado_em} de {url}",
        "bytes": g["bytes"], "sha256": g["sha256"], "onde": "dados-brutos", "registrado_em": "manifesto.csv",
        "nota": f"versão sem nomes de {PRIVADOS}: {caminho} (SHA-256 {g['sha256_original']}), pela regra de "
                f"{script['caminho']} (SHA-256 {script['sha256']}; BR-19, opção A); o original fica só no privado",
    })  # fmt: skip
    return destino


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
    privados: Path | None = None,
) -> list[dict[str, str]]:
    """Guarda todos os arquivos da lista (no `dados-brutos` ou, com dado de pessoa, no privado) e só depois copia cada
    um para a pasta de uso."""
    if not (dados_brutos / "manifesto.csv").is_file():
        raise SystemExit(f"download da CVM: {dados_brutos} não é uma cópia de trabalho do dados-brutos")
    if privados is None and any(sem_nomes.com_pessoa(u.rsplit("/", 1)[1]) for u in lista):
        raise SystemExit(f"download da CVM: a lista tem arquivo com dado de pessoa física, que vai só para o "
                         f"{PRIVADOS} (BR-19): passe --privados CLONE")  # fmt: skip
    guardados = []
    for i, url in enumerate(lista):
        if i:
            espera(1)
        guardados.append(guarda(url, dados_brutos, baixa, agora, privados))
        print(guardados[-1]["caminho"], f"({guardados[-1]['onde']})", flush=True)
    for g in guardados:
        de = privados if g["onde"] == PRIVADOS and privados is not None else dados_brutos
        para_o_uso(de, g["caminho"], g["sha256"], pasta)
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
    ap.add_argument("comando", choices=("baixar", "baixar-fre", "baixar-ipe", "baixar-itr", "verificar"))
    ap.add_argument("--dados-brutos", type=Path, help="cópia de trabalho do branch dados-brutos (para baixar)")
    ap.add_argument("--privados", type=Path, help="cópia de trabalho do chiocca-dados-privados (dado de pessoa)")
    a = ap.parse_args(argv)
    if a.comando == "verificar":
        p = verificar()
        print("\n".join(p) if p else "todos os arquivos batem com o manifesto")
        return 1 if p else 0
    if a.dados_brutos is None:
        ap.error("o download guarda no dados-brutos antes do uso: passe --dados-brutos PASTA")
    lista = {"baixar": urls, "baixar-fre": urls_fre, "baixar-ipe": urls_ipe, "baixar-itr": urls_itr}[a.comando]()
    baixar(lista, a.dados_brutos, privados=a.privados)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
