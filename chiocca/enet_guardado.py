"""Download guardado do ENET (achado BR-18; decisão de Roberto de 15/12/2026).

As tabelas do ENET baixadas em 07/11/2026 nunca tiveram SHA-256 registrado nem cópia guardada, e a trava dos dados
brutos, que olha os SHA-256 citados no repositório, não as via: foi assim que 210 versões usadas pelo estudo 1
escaparam. Desde 15/12/2026, todo download do ENET tem SHA-256 registrado e é guardado no `dados-brutos` no mesmo dia,
antes de ser usado. Este módulo é o caminho para isso:

- tabelas consolidadas de uma versão (`tabelas`): baixadas pelo leitor congelado (`chiocca.enet.baixa_consolidado`, sem
  mudar nada nele), com as mesmas tentativas do cache do estudo 1, e gravadas com a mesma chamada do cache
  (`DataFrame.to_csv(..., index=False)`), direto na pasta do dia de uma cópia de trabalho do `dados-brutos`:
  `cvm/enet/tabelas/<data do download>/<NumeroSequencialDocumento>_con.csv` (mudança a do mapa dos arquivos; até
  15/12/2026, `brutos/<data do download>/enet/`);
- notas explicativas e relatório do auditor (`documentos`): baixados pelo leitor registrado
  (`chiocca.v2.leitor.enet_documentos`) numa pasta temporária; o texto do relatório vai para
  `cvm/enet/textos/<data>/enet_<n>_relatorio.txt` no `dados-brutos` (até 15/12/2026, `brutos/<data>/`) e o PDF das
  notas para `cvm/<data>/enet_<n>_notas.pdf` numa cópia de trabalho do `chiocca-dados-privados` (sem PDF no Git
  público), com a linha no manifesto do `dados-brutos` dizendo onde;
- cada arquivo ganha a linha no manifesto do `dados-brutos` (`manifesto.csv`, o índice de tudo), a linha no manifesto da
  pasta do conjunto (`cvm/enet/tabelas/manifesto.csv` ou `cvm/enet/textos/manifesto.csv`; os PDFs não) e a linha no
  manifesto versionado do ENET (`data/enet_manifesto.csv`); só depois, se pedido, o arquivo guardado é copiado para um
  cache de uso.

O manifesto versionado cai na trava (`chiocca.inventario_dados_brutos`): todo SHA-256 dele tem de estar no manifesto
do `dados-brutos`, no mesmo caminho, com a data da pasta igual à do download. A trava também confere que, fora do código
registrado, só as rotas listadas em `ROTAS_DO_ENET` chamam o download do ENET.

Depois de baixar: commit e envio do `dados-brutos` (e do `chiocca-dados-privados`, se houver PDF) no mesmo dia, com o
SHA de cada commit relatado, e commit do `data/enet_manifesto.csv` no main.

Uso:
  python -m chiocca.enet_guardado tabelas PEDIDOS --dados-brutos PASTA [--cache PASTA]
  python -m chiocca.enet_guardado documentos NUMEROS --dados-brutos PASTA --privados PASTA
`PEDIDOS` tem o formato do `pendentes.txt` (número e versão por linha); `NUMEROS`, um número por linha. Uma tabela já
guardada no `dados-brutos` não é baixada de novo.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import re
import tempfile
import time
from collections.abc import Callable, Mapping, Sequence
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
MANIFESTO = "data/enet_manifesto.csv"
COLUNAS = ("num_doc", "versao", "conteudo", "caminho", "onde", "bytes", "sha256", "baixado_em_utc")
COLUNAS_DADOS_BRUTOS = ("caminho", "arquivo", "url", "baixado_em_utc", "fonte_da_hora", "bytes", "sha256", "onde",
                        "registrado_em", "nota")  # fmt: skip
PAGINA = (
    "https://www.rad.cvm.gov.br/ENET/frmGerenciaPaginaFRE.aspx?NumeroSequencialDocumento={}&CodigoTipoInstituicao=2"
)
FONTE_DA_HORA = "hora do download, gravada pelo código (chiocca.enet_guardado)"
TABELAS = "cvm/enet/tabelas"  # no `dados-brutos` (mudança a do mapa dos arquivos)
TEXTOS = "cvm/enet/textos"
COLUNAS_DA_PASTA = ("arquivo", "url", "baixado_em_utc", "bytes", "sha256")  # o manifesto da pasta do conjunto
# uma tabela guardada: em `cvm/enet/tabelas/<data>/` e, até 15/12/2026, em `brutos/<data>/enet/`
TABELA = re.compile(
    r"(?:cvm/enet/tabelas/[0-9]{4}-[0-9]{2}-[0-9]{2}|brutos/[0-9]{4}-[0-9]{2}-[0-9]{2}/enet)/([0-9]+)_con\.csv"
)
PRIVADOS = "chiocca-dados-privados"
TENTATIVAS = 3


class JaGuardado(Exception):
    """O caminho do dia já existe no `dados-brutos`: o branch só recebe arquivo novo."""


def _agora() -> datetime:
    return datetime.now(timezone.utc).replace(microsecond=0)


def _iso(hora: datetime) -> str:
    return hora.strftime("%Y-%m-%dT%H:%M:%SZ")


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def pedidos(texto: str) -> list[tuple[str, int]]:
    """As versões pedidas, no formato do `pendentes.txt`: número e versão por linha."""
    return [(p[0], int(p[1])) for p in (linha.split() for linha in texto.splitlines()) if p]


def le_csv(p: Path) -> list[dict[str, str]]:
    if not p.exists():
        return []
    with p.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def acrescenta(p: Path, colunas: Sequence[str], linha: Mapping[str, Any]) -> None:
    """Acrescenta uma linha ao fim de um manifesto (com o cabeçalho, se o arquivo for novo); nada é reescrito."""
    novo = not p.exists() or p.stat().st_size == 0
    if not novo:
        texto = p.read_bytes()
        if not texto.endswith(b"\n"):
            raise SystemExit(f"manifesto: {p} não termina em quebra de linha")
        cabecalho = next(csv.reader([texto.split(b"\n", 1)[0].decode("utf-8")]))
        if tuple(cabecalho) != tuple(colunas):
            raise SystemExit(f"manifesto: as colunas de {p} não são {', '.join(colunas)}")
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(colunas), lineterminator="\n")
        if novo:
            w.writeheader()
        w.writerow({c: linha.get(c, "") for c in colunas})


def tabelas_guardadas(dados_brutos: Path) -> dict[str, str]:
    """NumeroSequencialDocumento -> caminho da tabela do ENET já guardada (a mais antiga, se houver duas)."""
    out: dict[str, str] = {}
    for r in sorted(le_csv(dados_brutos / "manifesto.csv"), key=lambda r: r["caminho"]):
        m = TABELA.fullmatch(r["caminho"])
        if m:
            out.setdefault(m.group(1), r["caminho"])
    return out


def _registra(dados_brutos: Path, raiz: Path, *, num_doc: str, versao: int | str, conteudo: str, caminho: str,
              onde: str, arquivo: str, url: str, b: bytes, hora: datetime, nota: str) -> dict[str, str]:  # fmt: skip
    sha, quando = _sha(b), _iso(hora)
    if onde == "dados-brutos":  # a pasta do conjunto: o caminho até a pasta do dia
        pasta = caminho.rsplit("/", 2)[0]
        da_pasta = {"arquivo": arquivo, "url": url, "baixado_em_utc": quando, "bytes": len(b), "sha256": sha}
        acrescenta(dados_brutos / pasta / "manifesto.csv", COLUNAS_DA_PASTA, da_pasta)
    acrescenta(dados_brutos / "manifesto.csv", COLUNAS_DADOS_BRUTOS, {
        "caminho": caminho if onde == "dados-brutos" else "", "arquivo": arquivo, "url": url, "baixado_em_utc": quando,
        "fonte_da_hora": FONTE_DA_HORA, "bytes": len(b), "sha256": sha,
        "onde": onde if onde == "dados-brutos" else f"{PRIVADOS}: {caminho}", "registrado_em": MANIFESTO, "nota": nota,
    })  # fmt: skip
    linha = {"num_doc": num_doc, "versao": str(versao), "conteudo": conteudo, "caminho": caminho, "onde": onde,
             "bytes": str(len(b)), "sha256": sha, "baixado_em_utc": quando}  # fmt: skip
    acrescenta(raiz / MANIFESTO, COLUNAS, linha)
    return linha


# ----------------------------------------------------------------------------------------------------------------------
# Tabelas consolidadas


def baixa_tabela(num_doc: str, versao: int, baixa: Callable[[str, int], pd.DataFrame] | None = None,
                 espera: Callable[[float], None] = time.sleep) -> pd.DataFrame:  # fmt: skip
    """A tabela consolidada pelo leitor congelado, com as tentativas do cache do estudo 1."""
    from chiocca import enet

    f = baixa or enet.baixa_consolidado
    erro: Exception | None = None
    for i in range(TENTATIVAS):
        try:
            return f(num_doc, versao)
        except (OSError, enet.FalhaENET) as e:
            erro = e
            espera(5 * (i + 1))
    raise enet.FalhaENET(f"documento {num_doc}: {erro}")


def guarda_tabela(num_doc: str, versao: int, dados_brutos: Path, raiz: Path = RAIZ,
                  baixa: Callable[[str, int], pd.DataFrame] | None = None, agora: Callable[[], datetime] = _agora,
                  espera: Callable[[float], None] = time.sleep) -> dict[str, str]:  # fmt: skip
    d = baixa_tabela(num_doc, versao, baixa, espera)
    hora = agora()
    caminho = f"{TABELAS}/{hora.date().isoformat()}/{num_doc}_con.csv"
    destino = dados_brutos / caminho
    if destino.exists():
        raise JaGuardado(caminho)
    destino.parent.mkdir(parents=True, exist_ok=True)
    d.to_csv(destino, index=False)  # a mesma chamada de chiocca.enet.baixa_para_cache: os mesmos bytes do cache
    return _registra(dados_brutos, raiz, num_doc=num_doc, versao=versao, conteudo="tabela", caminho=caminho,
                     onde="dados-brutos", arquivo=destino.name, url=PAGINA.format(num_doc), b=destino.read_bytes(),
                     hora=hora, nota=f"tabela consolidada da versão {versao}, gravada por chiocca.enet_guardado "
                     "(leitor congelado chiocca.enet)")  # fmt: skip


def para_o_cache(dados_brutos: Path, caminho: str, sha256: str, cache: Path) -> Path:
    """Copia uma tabela já guardada para um cache de uso, conferindo o SHA-256."""
    b = (dados_brutos / caminho).read_bytes()
    if _sha(b) != sha256:
        raise SystemExit(f"download guardado do ENET: {caminho} não tem o SHA-256 do manifesto")
    cache.mkdir(parents=True, exist_ok=True)
    destino = cache / Path(caminho).name
    destino.write_bytes(b)
    return destino


def guarda_tabelas(lista: Sequence[tuple[str, int]], dados_brutos: Path, raiz: Path = RAIZ,
                   cache: Path | None = None, **kw: Any) -> dict[str, Any]:  # fmt: skip
    from chiocca import enet

    ja = tabelas_guardadas(dados_brutos)
    novas, falhas = [], []
    for k, (num, versao) in enumerate(lista, 1):
        if num in ja:
            continue
        try:
            linha = guarda_tabela(num, versao, dados_brutos, raiz, **kw)
        except enet.FalhaENET as e:
            falhas.append({"num_doc": num, "versao": versao, "erro": str(e)})
            continue
        novas.append(linha)
        if cache is not None:
            para_o_cache(dados_brutos, linha["caminho"], linha["sha256"], cache)
        print(f"{k}/{len(lista)} {num}", flush=True)
    return {"pedidas": len(lista), "ja_guardadas": sum(1 for n, _ in lista if n in ja), "novas": novas,
            "falhas": falhas}  # fmt: skip


# ----------------------------------------------------------------------------------------------------------------------
# Notas explicativas e relatório do auditor


def guarda_documento(num_doc: str, nome: str, dados_brutos: Path, privados: Path, raiz: Path = RAIZ,
                     leitor: Any = None) -> dict[str, str] | None:  # fmt: skip
    """Baixa as notas (`nome="notas"`) ou o relatório do auditor (`nome="relatorio"`) e guarda; None sem o grupo."""
    if leitor is None:
        from chiocca.v2.leitor import enet_documentos as leitor
    f = {"notas": leitor.notas, "relatorio": leitor.relatorio_do_auditor}[nome]
    with tempfile.TemporaryDirectory() as tmp:
        conteudo, meta = f(num_doc, pasta=Path(tmp), rede=True)
    if conteudo is None:
        return None
    b = conteudo if isinstance(conteudo, bytes) else conteudo.encode("utf-8")
    hora = datetime.strptime(meta["baixado_em_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    data = hora.date().isoformat()
    if b.startswith(b"%PDF-"):
        arquivo, onde = f"enet_{num_doc}_{nome}.pdf", PRIVADOS
        caminho, raiz_destino = f"cvm/{data}/{arquivo}", privados
    else:
        arquivo, onde = f"enet_{num_doc}_{nome}.txt", "dados-brutos"
        caminho, raiz_destino = f"{TEXTOS}/{data}/{arquivo}", dados_brutos
    destino = raiz_destino / caminho
    if destino.exists():
        raise JaGuardado(caminho)
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_bytes(b)
    o_que = {"notas": "notas explicativas", "relatorio": "relatório do auditor"}[nome]
    return _registra(dados_brutos, raiz, num_doc=num_doc, versao="", conteudo=nome, caminho=caminho, onde=onde,
                     arquivo=arquivo, url=str(meta.get("url") or PAGINA.format(num_doc)), b=b, hora=hora,
                     nota=f"{o_que} do documento {num_doc} do ENET, gravado por chiocca.enet_guardado (leitor "
                     "registrado chiocca.v2.leitor.enet_documentos)" + ("; PDF, fora do Git público"
                                                                        if onde == PRIVADOS else ""))  # fmt: skip


# ----------------------------------------------------------------------------------------------------------------------


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="o_que", required=True)
    t = sub.add_parser("tabelas")
    t.add_argument("pedidos", type=Path)
    t.add_argument("--dados-brutos", type=Path, required=True)
    t.add_argument("--cache", type=Path)
    d = sub.add_parser("documentos")
    d.add_argument("numeros", type=Path)
    d.add_argument("--dados-brutos", type=Path, required=True)
    d.add_argument("--privados", type=Path, required=True)
    a = ap.parse_args(argv)
    if not (a.dados_brutos / "manifesto.csv").exists():
        raise SystemExit(f"download guardado do ENET: {a.dados_brutos} não é uma cópia de trabalho do dados-brutos")
    if a.o_que == "tabelas":
        r = guarda_tabelas(pedidos(a.pedidos.read_text(encoding="utf-8")), a.dados_brutos, cache=a.cache)
        print(f"pedidas {r['pedidas']}; já guardadas {r['ja_guardadas']}; guardadas agora {len(r['novas'])}; "
              f"falhas {len(r['falhas'])}")  # fmt: skip
        for f in r["falhas"]:
            print(f"falha {f['num_doc']} {f['versao']}: {f['erro']}")
        return 1 if r["falhas"] else 0
    n = 0
    for num in (x.strip() for x in a.numeros.read_text(encoding="utf-8").splitlines() if x.strip()):
        for nome in ("notas", "relatorio"):
            if guarda_documento(num, nome, a.dados_brutos, a.privados) is not None:
                n += 1
    print(f"documentos guardados {n}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
