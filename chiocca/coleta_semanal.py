"""A coleta automática do Brasil (decisão de Roberto de 25/12/2026, item 8): uma vez por semana, o GitHub compara o
tamanho e a data dos arquivos da CVM (DFP, ITR, FCA, FRE e IPE) com as cópias guardadas e a lista de conjuntos de dados
do portal com a da semana anterior.

O job (`.github/workflows/coleta-semanal.yml`) só olha o cabeçalho de cada arquivo (um pedido HEAD): não baixa, não abre
e não usa o repositório privado. O resumo diz só quais arquivos mudaram e quais conjuntos são novos, sem companhia nem
pessoa. A CVM costuma refazer os arquivos dos últimos anos no domingo; o job roda na segunda-feira.

No começo de cada sessão, o agente lê o último resumo e guarda o que mudou, com data e SHA-256, no mesmo dia, pelo mesmo
código dos outros downloads (`chiocca.dados.guarda`). Tudo fica só no privado, e nenhum arquivo é aberto; no
`dados-brutos` entra só a linha com a data e o SHA-256. A regra de quando guardar (decisão de Roberto de 26/12/2026):

- a DFP e o ITR dos dois exercícios mais recentes, quando mudarem, a cada duas semanas. A CVM só mantém a última versão
  de cada um, e as cópias vão mostrar correções que hoje somem. Toda semana, com o resto, passaria de 5 GB por ano, e
  a decisão manda guardar a cada duas nesse caso;
- os outros, quando mudarem, uma vez por mês do calendário;
- o que ainda não tem cópia, na hora.

A coleta só avisa e guarda: não calcula sinal, não cruza nada e não escreve ficha.

Uso:
  python -m chiocca.coleta_semanal olhar --manifesto dados-brutos/manifesto.csv [--anterior JSON] [--saida PASTA]
  python -m chiocca.coleta_semanal ultimo                                            # o resumo da última execução
  python -m chiocca.coleta_semanal guardar --dados-brutos PASTA --privados CLONE     # guarda o que mudou, pela regra
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import time
import urllib.error
import urllib.request
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Any

RAIZ = Path(__file__).resolve().parents[1]
BASE = "https://dados.cvm.gov.br/dados/CIA_ABERTA"  # os dois iguais aos de `chiocca.dados` (há teste): o job não o
AGENTE = "Mozilla/5.0 (compatible; chiocca-system/0.1)"  # importa, para rodar sem instalar nada
PORTAL = "https://dados.cvm.gov.br/api/3/action/package_list"
PRIMEIRO_ANO = {"dfp": 2010, "itr": 2011, "fca": 2010, "fre": 2010, "ipe": 2010}
PRIMEIRA_LISTA = "data/cvm_conjuntos_do_portal.json"  # a de 25/12/2026, para a primeira semana
REPOSITORIO = "repos/robertochiocca/chiocca/actions"
WORKFLOW = "coleta-semanal.yml"
INICIO, FIM = "=== início do resumo da coleta ===", "=== fim do resumo da coleta ==="

TAMANHO = "com tamanho diferente do da última cópia guardada"
DATA = "com data nova e o mesmo tamanho"
SEM_COPIA = "sem cópia guardada"
SAIU = "com cópia guardada e fora do portal"
SEM_RESPOSTA = "que não responderam"
FORA = "ainda não publicados"
IGUAL = "iguais à última cópia guardada"
COM_NOMES = (TAMANHO, DATA, SEM_COPIA, SAIU, SEM_RESPOSTA)  # os outros dois só têm a contagem
MUDARAM = (TAMANHO, DATA, SEM_COPIA)

DOS_RECENTES, EXERCICIOS_RECENTES = ("dfp", "itr"), 2
INTERVALO = timedelta(days=14)
ARQUIVO = re.compile(r"((dfp|itr|fca|fre|ipe)_cia_aberta_([0-9]{4})\.zip)")


@dataclass(frozen=True)
class Cabecalho:
    """O que o servidor diz de um arquivo: o código da resposta (0 se não houve), o tamanho e a data dele."""

    status: int
    bytes: int | None = None
    modificado: datetime | None = None


Copia = tuple[int, datetime]  # os bytes e a hora do download


def enderecos(hoje: date) -> list[str]:
    return [
        f"{BASE}/DOC/{tipo.upper()}/DADOS/{tipo}_cia_aberta_{ano}.zip"
        for tipo, primeiro in PRIMEIRO_ANO.items()
        for ano in range(primeiro, hoje.year + 1)
    ]


def _agora() -> datetime:
    return datetime.now(timezone.utc).replace(microsecond=0)


def _hora(texto: str) -> datetime:
    return datetime.fromisoformat(texto.replace("Z", "+00:00"))


def _iso(hora: datetime) -> str:
    return hora.strftime("%Y-%m-%dT%H:%M:%SZ")


def guardadas(linhas: Iterable[Mapping[str, str]]) -> dict[str, Copia]:
    """A última cópia de cada arquivo baixada do endereço da CVM, pelo manifesto do `dados-brutos`. A versão sem nomes
    não tem endereço e não conta."""
    out: dict[str, Copia] = {}
    for r in linhas:
        if r["url"].startswith(BASE + "/DOC/"):
            copia = (int(r["bytes"]), _hora(r["baixado_em_utc"]))
            if r["url"] not in out or copia[1] > out[r["url"]][1]:
                out[r["url"]] = copia
    return out


def situacao(c: Cabecalho, copia: Copia | None) -> str:
    if c.status == 404:
        return FORA if copia is None else SAIU
    if c.status != 200 or c.bytes is None:
        return SEM_RESPOSTA
    if copia is None:
        return SEM_COPIA
    if c.bytes != copia[0]:
        return TAMANHO
    return DATA if c.modificado is not None and c.modificado > copia[1] else IGUAL


# ---- os pedidos ----


def cabecalho(url: str, espera: Callable[[float], None] = time.sleep, tentativas: int = 4) -> Cabecalho:
    """O cabeçalho do arquivo, sem baixar nada."""
    status = 0
    for i in range(tentativas):
        if i:
            espera(10.0 * i)
        try:
            pedido = urllib.request.Request(url, method="HEAD", headers={"User-Agent": AGENTE})
            with urllib.request.urlopen(pedido, timeout=60) as r:
                tamanho, data = r.headers.get("Content-Length"), r.headers.get("Last-Modified")
                return Cabecalho(r.status, int(tamanho) if tamanho else None,
                                 parsedate_to_datetime(data) if data else None)  # fmt: skip
        except urllib.error.HTTPError as e:
            status = e.code
            if status == 404:
                break
        except OSError:
            status = 0
    return Cabecalho(status)


def conjuntos_do_portal() -> list[str] | None:
    """Os nomes dos conjuntos de dados do portal; None se a lista não responder."""
    try:
        with urllib.request.urlopen(urllib.request.Request(PORTAL, headers={"User-Agent": AGENTE}), timeout=60) as r:
            d = json.loads(r.read())
        return sorted(str(c) for c in d["result"]) if d.get("success") else None
    except (OSError, ValueError, KeyError):
        return None


# ---- o resumo ----


def _br(hora: datetime) -> str:
    return hora.strftime("%d/%m/%Y")


def _linha(url: str, c: Cabecalho, copia: Copia | None) -> str:
    agora = f": {c.bytes} bytes" + (f" em {_br(c.modificado)}" if c.modificado else "") if c.bytes is not None else ""
    antes = f" (a cópia guardada, de {_br(copia[1])}, tem {copia[0]})" if copia is not None else ""
    return f"  {url.rsplit('/', 1)[1]}{agora}{antes}"


def resumo(
    respostas: Mapping[str, Cabecalho],
    copias: Mapping[str, Copia],
    conjuntos: Sequence[str] | None,
    anterior: Mapping[str, Any],
    agora: datetime,
) -> tuple[str, dict[str, Any]]:
    """O resumo, só com nomes de arquivo e de conjunto, e a lista do portal que a semana seguinte vai comparar."""
    por: dict[str, list[str]] = {}
    for url, c in sorted(respostas.items(), key=lambda p: p[0].rsplit("/", 1)[1]):
        por.setdefault(situacao(c, copias.get(url)), []).append(_linha(url, c, copias.get(url)))
    linhas = [
        "Coleta semanal do Brasil: o que mudou no portal de dados da CVM",
        f"olhado em {_iso(agora)}, só pelo cabeçalho de cada arquivo: nada foi baixado, aberto nem calculado",
        f"arquivos olhados: {len(respostas)} (DFP, ITR, FCA, FRE e IPE)",
    ]
    for s in (*COM_NOMES, IGUAL, FORA):
        linhas += [f"arquivos {s}: {len(por.get(s, []))}", *(por.get(s, []) if s in COM_NOMES else [])]
    if conjuntos is None:
        linhas.append("conjuntos de dados do portal: a lista do portal não respondeu")
        return "\n".join(linhas), dict(anterior)
    antes, hoje = set(anterior["conjuntos"]), set(conjuntos)
    linhas.append(
        f"conjuntos de dados do portal: {len(hoje)} (a lista anterior é de {_br(_hora(anterior['lido_em']))})"
    )
    for nome, quais in (("novos", hoje - antes), ("que saíram", antes - hoje)):
        linhas += [f"conjuntos {nome}: {len(quais)}", *(f"  {c}" for c in sorted(quais))]
    return "\n".join(linhas), {"lido_em": _iso(agora), "conjuntos": sorted(hoje)}


def que_mudaram(texto: str, copias: Mapping[str, Copia] | None = None) -> list[str]:
    """Os endereços dos arquivos que o resumo diz que mudaram ou que não têm cópia guardada, menos os guardados depois
    dele: a cópia deles já traz a mudança."""
    olhado = re.search(r"^olhado em (\S+Z),", texto, re.MULTILINE)
    if olhado is None:
        raise SystemExit("coleta semanal: o resumo não diz quando os arquivos foram olhados")
    out, dentro = [], False
    for linha in texto.splitlines():
        if not linha.startswith("  "):
            dentro = any(linha.startswith(f"arquivos {s}: ") for s in MUDARAM)
        elif dentro and (m := ARQUIVO.match(linha, 2)):
            out.append(f"{BASE}/DOC/{m.group(2).upper()}/DADOS/{m.group(1)}")
    return [u for u in out if u not in (copias or {}) or (copias or {})[u][1] < _hora(olhado.group(1))]


def mais_recentes(urls: Iterable[str]) -> set[str]:
    """A DFP e o ITR dos dois exercícios mais recentes entre os arquivos que a CVM já publicou."""
    por: dict[str, dict[int, str]] = {}
    for url in urls:
        if (m := ARQUIVO.fullmatch(url.rsplit("/", 1)[1])) and m.group(2) in DOS_RECENTES:
            por.setdefault(m.group(2), {})[int(m.group(3))] = url
    return {anos[a] for anos in por.values() for a in sorted(anos)[-EXERCICIOS_RECENTES:]}


def a_guardar(mudaram: Sequence[str], copias: Mapping[str, Copia], agora: datetime) -> list[str]:
    """Dos arquivos que mudaram, os que são guardados agora: a DFP e o ITR dos dois exercícios mais recentes, se a
    última cópia tem duas semanas; os outros, se a última cópia não é deste mês; e os que não têm cópia."""
    recentes = mais_recentes([*copias, *mudaram])

    def agora_vai(url: str) -> bool:
        if url not in copias:
            return True
        ultima = copias[url][1].date()
        if url in recentes:
            return agora.date() - ultima >= INTERVALO
        return (ultima.year, ultima.month) != (agora.year, agora.month)

    return [u for u in mudaram if agora_vai(u)]


# ---- o que a sessão faz ----


def _gh(caminho: str) -> str:
    r = subprocess.run(["gh", "api", caminho], capture_output=True, text=True, check=False)
    if r.returncode != 0:
        raise SystemExit(f"coleta semanal: o GitHub não respondeu a {caminho}: {r.stderr.strip()}")
    return r.stdout


def ultimo(gh: Callable[[str], str] = _gh) -> str:
    """O resumo da última execução do job, lido do log dela."""
    runs = json.loads(gh(f"{REPOSITORIO}/workflows/{WORKFLOW}/runs?status=completed&per_page=1"))["workflow_runs"]
    if not runs:
        raise SystemExit("coleta semanal: nenhuma execução terminada")
    [job] = json.loads(gh(f"{REPOSITORIO}/runs/{runs[0]['id']}/jobs"))["jobs"]
    linhas = [v.partition(" ")[2] for v in gh(f"{REPOSITORIO}/jobs/{job['id']}/logs").splitlines()]
    if INICIO not in linhas or FIM not in linhas:
        raise SystemExit(f"coleta semanal: a execução de {runs[0]['created_at']} não chegou ao resumo")
    return "\n".join(linhas[linhas.index(INICIO) + 1 : linhas.index(FIM)])


def guarda(
    urls: Sequence[str],
    dados_brutos: Path,
    privados: Path,
    baixa: Callable[[str], bytes] | None = None,
    agora: Callable[[], datetime] | None = None,
    espera: Callable[[float], None] = time.sleep,
) -> list[dict[str, str]]:
    """Baixa e guarda cada arquivo no privado, na pasta do dia, com data e SHA-256, sem o abrir nem o copiar para a
    pasta de uso (`chiocca.dados.guarda`)."""
    from chiocca import dados

    feitos = []
    for i, url in enumerate(urls):
        if i:
            espera(1)
        feitos.append(dados.guarda(url, dados_brutos, baixa or dados._baixa, agora or dados._agora, privados,
                                   com_a_sem_nomes=False))  # fmt: skip
        print(feitos[-1]["caminho"], feitos[-1]["sha256"], flush=True)
    return feitos


def _copias(manifesto: Path) -> dict[str, Copia]:
    with manifesto.open(encoding="utf-8", newline="") as f:
        return guardadas(csv.DictReader(f))


def _olha(manifesto: Path, anterior: Path | None, saida: Path | None) -> int:
    agora, copias = _agora(), _copias(manifesto)
    antes = anterior if anterior is not None and anterior.is_file() else RAIZ / PRIMEIRA_LISTA
    respostas = {url: cabecalho(url) for url in enderecos(agora.date())}
    texto, lista = resumo(respostas, copias, conjuntos_do_portal(), json.loads(antes.read_text("utf-8")), agora)
    print("\n".join((INICIO, texto, FIM)))
    if saida is not None:
        saida.mkdir(parents=True, exist_ok=True)
        (saida / "conjuntos.json").write_text(json.dumps(lista, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return 0 if any(c.status == 200 for c in respostas.values()) else 1


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m chiocca.coleta_semanal", description=(__doc__ or "").split("\n\n")[0])
    ap.add_argument("comando", choices=("olhar", "ultimo", "guardar"))
    ap.add_argument("--manifesto", type=Path, help="o manifesto.csv do dados-brutos (olhar)")
    ap.add_argument("--anterior", type=Path, help="a lista de conjuntos da semana anterior (olhar)")
    ap.add_argument("--saida", type=Path, help="a pasta onde a lista de conjuntos de hoje é gravada (olhar)")
    ap.add_argument("--dados-brutos", type=Path, help="cópia de trabalho do branch dados-brutos (guardar)")
    ap.add_argument("--privados", type=Path, help="cópia de trabalho do chiocca-dados-privados (guardar)")
    a = ap.parse_args(argv)
    if a.comando == "olhar":
        if a.manifesto is None:
            ap.error("passe --manifesto")
        return _olha(a.manifesto, a.anterior, a.saida)
    texto = ultimo()
    print(texto)
    if a.comando == "guardar":
        if a.dados_brutos is None or a.privados is None:
            ap.error("passe --dados-brutos e --privados")
        copias = _copias(a.dados_brutos / "manifesto.csv")
        mudaram = que_mudaram(texto, copias)
        agora_vao = a_guardar(mudaram, copias, _agora())
        esperam = [u for u in mudaram if u not in agora_vao]
        print(f"mudaram e esperam a próxima vez: {len(esperam)}", *(f"  {u.rsplit('/', 1)[1]}" for u in esperam),
              f"guardados agora: {len(agora_vao)}", sep="\n", flush=True)  # fmt: skip
        guarda(agora_vao, a.dados_brutos, a.privados)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
