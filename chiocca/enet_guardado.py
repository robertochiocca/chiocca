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
  (`chiocca.v2.leitor.enet_documentos`) numa pasta temporária; o texto do relatório, que traz o nome do auditor pessoa
  física, vai para `cvm/enet-textos/<data>/enet_<n>_relatorio.txt` numa cópia de trabalho do `chiocca-dados-privados`
  (desde 22/12/2026, BR-19, opção A; até então, `cvm/enet/textos/<data>/` no `dados-brutos`, e até 15/12/2026,
  `brutos/<data>/`) e o PDF das notas para `cvm/enet-documentos/<data>/enet_<n>_notas.pdf`, também no privado (sem
  PDF no Git público; mudança e do mapa dos arquivos; até 15/12/2026, `cvm/<data>/`), com a linha no manifesto do
  `dados-brutos` dizendo onde;
- o motivo da reapresentação de um documento (`guarda_motivos`, decisão de Roberto de 25/12/2026): a primeira página
  dele no ENET, inteira, em `cvm/enet-motivos/<data>/enet_<n>_motivo.html`, só no privado, porque o texto pode trazer
  nome de pessoa;
- cada arquivo ganha a linha no manifesto do `dados-brutos` (`manifesto.csv`, o índice de tudo), a linha no manifesto da
  pasta do conjunto (`cvm/enet/tabelas/manifesto.csv` no `dados-brutos`; `cvm/enet-textos/manifesto.csv` ou
  `cvm/enet-documentos/manifesto.csv` no privado) e a linha no manifesto versionado do ENET (`data/enet_manifesto.csv`);
  só depois, se pedido, o arquivo guardado é copiado para um cache de uso.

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
import html
import http.client
import json
import re
import tempfile
import time
import urllib.request
from collections.abc import Callable, Iterator, Mapping, Sequence
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

from chiocca import sem_nomes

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
DOCUMENTOS_DO_ENET = "cvm/enet-documentos"  # no `chiocca-dados-privados`: os PDFs (mudança e do mapa dos arquivos)
DOCUMENTOS_DO_IPE = "cvm/ipe-documentos"
MOTIVOS = "cvm/enet-motivos"  # no privado: a primeira página do documento, com o motivo da reapresentação
COLUNAS_DA_PASTA = ("arquivo", "url", "baixado_em_utc", "bytes", "sha256")  # o manifesto da pasta do conjunto
# uma tabela guardada: em `cvm/enet/tabelas/<data>/` e, até 15/12/2026, em `brutos/<data>/enet/`
TABELA = re.compile(
    r"(?:cvm/enet/tabelas/[0-9]{4}-[0-9]{2}-[0-9]{2}|brutos/[0-9]{4}-[0-9]{2}-[0-9]{2}/enet)/([0-9]+)_con\.csv"
)
ESCALA = re.compile(r"cvm/enet/tabelas/[0-9]{4}-[0-9]{2}-[0-9]{2}/([0-9]+)_escala\.json")  # a escala da página (c)
PRIVADOS = "chiocca-dados-privados"
TENTATIVAS = 3
NOTAS = re.compile(r"enet_([0-9]+)_notas\.pdf")
MOTIVO = re.compile(r"enet_([0-9]+)_motivo(?:_[0-9]+)?\.html")
MARCA_DA_REAPRESENTACAO = re.compile(r'name="hdnReapresentacaoCancelamento"[^>]*\bvalue="R"')
CAMPO_DO_MOTIVO = re.compile(r'<span id="lblMotivoCancelamentoReapresentacao"[^>]*>(.*?)</span>', re.S)
VOLTAS = 3  # passadas por uma lista de notas: o que o ENET recusar é pedido de novo só no fim dela
PAUSA_DAS_NOTAS = 5.0  # segundos entre um documento e o seguinte, além do intervalo do leitor
PAUSA_DA_RECUSA = 60.0  # segundos depois de uma recusa do documento
REPETICOES = 8  # conexões a mais, depois de uma recusada (403), antes de o documento ficar para o fim da lista
PAUSA_DO_PEDIDO = 6.0  # segundos antes de tentar outra conexão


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


def _guardados(dados_brutos: Path, padrao: re.Pattern[str]) -> dict[str, dict[str, str]]:
    out: dict[str, dict[str, str]] = {}
    for r in sorted(le_csv(dados_brutos / "manifesto.csv"), key=lambda r: r["caminho"]):
        m = padrao.fullmatch(r["caminho"])
        if m:
            out.setdefault(m.group(1), r)
    return out


def tabelas_guardadas(dados_brutos: Path) -> dict[str, str]:
    """NumeroSequencialDocumento -> caminho da tabela do ENET já guardada (a mais antiga, se houver duas)."""
    return {n: r["caminho"] for n, r in _guardados(dados_brutos, TABELA).items()}


# ----------------------------------------------------------------------------------------------------------------------
# A escala da página (Reais Mil ou Reais), anotada durante a leitura da tabela (09/11/2026; guardada desde a mudança c)


def escala_da_pagina(pagina: str) -> str | None:
    """Escala informada na página do ENET: "Reais Mil" é MIL; "Reais" sem "Mil" é UNIDADE; sem nenhum dos dois, nada."""
    from chiocca import enet

    texto = enet._limpa(pagina)
    if "Reais Mil" in texto:
        return "MIL"
    return "UNIDADE" if re.search(r"\bReais\b", texto) else None


@contextmanager
def registrando_escala() -> Iterator[dict[str, str]]:
    """Durante o download, anota a escala de cada página lida pelo leitor congelado, sem mudar o que ele devolve."""
    from chiocca import enet

    original = enet.parse_tabela
    escalas: dict[str, str] = {}

    def com_escala(pagina: str, demonstracao: str) -> pd.DataFrame:
        esc = escala_da_pagina(pagina)
        if esc is not None:
            escalas[demonstracao] = esc
        return original(pagina, demonstracao)

    enet.parse_tabela = com_escala  # type: ignore[assignment]
    try:
        yield escalas
    finally:
        enet.parse_tabela = original  # type: ignore[assignment]


def _registra(dados_brutos: Path | None, raiz: Path, *, num_doc: str, versao: int | str, conteudo: str, caminho: str,
              onde: str, arquivo: str, url: str, b: bytes, hora: datetime, nota: str,
              privados: Path | None = None) -> dict[str, str]:  # fmt: skip
    sha, quando = _sha(b), _iso(hora)
    repositorio = dados_brutos if onde == "dados-brutos" else privados
    if repositorio is not None:  # a pasta do conjunto, no repositório onde o arquivo está: o caminho até a pasta do dia
        pasta = caminho.rsplit("/", 2)[0]
        da_pasta = {"arquivo": arquivo, "url": url, "baixado_em_utc": quando, "bytes": len(b), "sha256": sha}
        acrescenta(repositorio / pasta / "manifesto.csv", COLUNAS_DA_PASTA, da_pasta)
    linha = {"num_doc": num_doc, "versao": str(versao), "conteudo": conteudo, "caminho": caminho, "onde": onde,
             "bytes": str(len(b)), "sha256": sha, "baixado_em_utc": quando}  # fmt: skip
    if dados_brutos is None:  # os casos de uma contagem: a lista dos documentos diria quais são as companhias
        return linha
    acrescenta(dados_brutos / "manifesto.csv", COLUNAS_DADOS_BRUTOS, {
        "caminho": caminho if onde == "dados-brutos" else "", "arquivo": arquivo, "url": url, "baixado_em_utc": quando,
        "fonte_da_hora": FONTE_DA_HORA, "bytes": len(b), "sha256": sha,
        "onde": onde if onde == "dados-brutos" else f"{PRIVADOS}: {caminho}", "registrado_em": MANIFESTO, "nota": nota,
    })  # fmt: skip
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
                  espera: Callable[[float], None] = time.sleep,
                  com_escala: bool = False) -> dict[str, str]:  # fmt: skip
    """Baixa e guarda a tabela consolidada; com `com_escala`, também a escala da página (`<n>_escala.json`, ao lado)."""
    escalas: dict[str, str] = {}
    if com_escala:
        with registrando_escala() as escalas:
            d = baixa_tabela(num_doc, versao, baixa, espera)
    else:
        d = baixa_tabela(num_doc, versao, baixa, espera)
    hora = agora()
    caminho = f"{TABELAS}/{hora.date().isoformat()}/{num_doc}_con.csv"
    destino = dados_brutos / caminho
    if destino.exists():
        raise JaGuardado(caminho)
    destino.parent.mkdir(parents=True, exist_ok=True)
    d.to_csv(destino, index=False)  # a mesma chamada de chiocca.enet.baixa_para_cache: os mesmos bytes do cache
    linha = _registra(dados_brutos, raiz, num_doc=num_doc, versao=versao, conteudo="tabela", caminho=caminho,
                      onde="dados-brutos", arquivo=destino.name, url=PAGINA.format(num_doc), b=destino.read_bytes(),
                      hora=hora, nota=f"tabela consolidada da versão {versao}, gravada por chiocca.enet_guardado "
                      "(leitor congelado chiocca.enet)")  # fmt: skip
    if escalas:  # os mesmos bytes que chiocca.v2.buscar_enet gravava no cache (09/11/2026)
        b = (json.dumps(escalas, sort_keys=True) + "\n").encode("utf-8")
        cam = caminho.removesuffix("_con.csv") + "_escala.json"
        if (dados_brutos / cam).exists():
            raise JaGuardado(cam)
        (dados_brutos / cam).write_bytes(b)
        _registra(dados_brutos, raiz, num_doc=num_doc, versao=versao, conteudo="escala", caminho=cam,
                  onde="dados-brutos", arquivo=Path(cam).name, url=PAGINA.format(num_doc), b=b, hora=hora,
                  nota=f"escala da página da versão {versao} (Reais Mil ou Reais), anotada por chiocca.enet_guardado "
                  "durante a leitura da tabela")  # fmt: skip
    return linha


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
                   cache: Path | None = None, so_guardadas: bool = False, **kw: Any) -> dict[str, Any]:  # fmt: skip
    """Guarda as versões pedidas que ainda não estão no `dados-brutos` e, com `cache`, copia cada tabela guardada (e a
    escala, se houver), nova ou antiga, para o cache de uso, conferindo o SHA-256. Com `so_guardadas`, não baixa nada:
    só copia as guardadas e lista as que faltam (o job manual do BR-03, mudança c do mapa dos arquivos)."""
    from chiocca import enet

    ja = _guardados(dados_brutos, TABELA)
    antes = set(ja)
    novas, falhas, faltam, copiadas = [], [], [], 0
    for k, (num, versao) in enumerate(lista, 1):
        if num not in ja:
            if so_guardadas:
                faltam.append({"num_doc": num, "versao": versao})
                continue
            try:
                novas.append(guarda_tabela(num, versao, dados_brutos, raiz, **kw))
            except enet.FalhaENET as e:
                falhas.append({"num_doc": num, "versao": versao, "erro": str(e)})
                continue
            ja = _guardados(dados_brutos, TABELA)
            print(f"{k}/{len(lista)} {num}", flush=True)
        if cache is not None:
            para_o_cache(dados_brutos, ja[num]["caminho"], ja[num]["sha256"], cache)
            escala = _guardados(dados_brutos, ESCALA).get(num)
            if escala is not None:
                para_o_cache(dados_brutos, escala["caminho"], escala["sha256"], cache)
            copiadas += 1
    return {"pedidas": len(lista), "ja_guardadas": sum(1 for n, _ in lista if n in antes), "novas": novas,
            "falhas": falhas, "nao_guardadas": faltam, "copiadas_para_o_cache": copiadas}  # fmt: skip


# ----------------------------------------------------------------------------------------------------------------------
# Notas explicativas e relatório do auditor


def guarda_documento(num_doc: str, nome: str, dados_brutos: Path | None, privados: Path, raiz: Path = RAIZ,
                     leitor: Any = None) -> dict[str, str] | None:  # fmt: skip
    """Baixa as notas (`nome="notas"`) ou o relatório do auditor (`nome="relatorio"`) e guarda; None sem o grupo. Sem o
    `dados_brutos`, a linha fica só no manifesto da pasta do privado (os casos de uma contagem)."""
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
        caminho, raiz_destino = f"{DOCUMENTOS_DO_ENET}/{data}/{arquivo}", privados
    elif sem_nomes.com_pessoa(f"enet_{num_doc}_{nome}.txt"):  # o texto do relatório do auditor (BR-19, opção A)
        arquivo, onde = f"enet_{num_doc}_{nome}.txt", PRIVADOS
        caminho, raiz_destino = f"{sem_nomes.TEXTOS_NO_PRIVADO}/{data}/{arquivo}", privados
    elif dados_brutos is None:
        raise ValueError(f"o documento {num_doc} não é PDF nem texto com nome de pessoa: não vai para o privado")
    else:
        arquivo, onde = f"enet_{num_doc}_{nome}.txt", "dados-brutos"
        caminho, raiz_destino = f"{TEXTOS}/{data}/{arquivo}", dados_brutos
    destino = raiz_destino / caminho
    if destino.exists():
        raise JaGuardado(caminho)
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_bytes(b)
    o_que = {"notas": "notas explicativas", "relatorio": "relatório do auditor"}[nome]
    nota = f"{o_que} do documento {num_doc} do ENET, gravado por chiocca.enet_guardado"
    nota += " (leitor registrado chiocca.v2.leitor.enet_documentos)"
    if onde == PRIVADOS:
        nota += "; PDF, fora do Git público" if arquivo.endswith(".pdf") else "; dado de pessoa física: só no privado"
    return _registra(dados_brutos, raiz, num_doc=num_doc, versao="", conteudo=nome, caminho=caminho, onde=onde,
                     arquivo=arquivo, url=str(meta.get("url") or PAGINA.format(num_doc)), b=b, hora=hora,
                     privados=privados, nota=nota)  # fmt: skip


def _no_privado(privados: Path, glob: str, padrao: re.Pattern[str],
                serve: Callable[[Path], bool] = lambda p: True) -> dict[str, Path]:  # fmt: skip
    """NumeroSequencialDocumento -> o arquivo já guardado no privado (o mais antigo que serve, se houver mais de um)."""
    out: dict[str, Path] = {}
    for p in sorted((privados / "cvm").glob(glob)):
        m = padrao.fullmatch(p.name)
        if m and m.group(1) not in out and serve(p):
            out[m.group(1)] = p
    return out


def notas_guardadas(privados: Path) -> dict[str, Path]:
    return _no_privado(privados, "**/enet_*_notas.pdf", NOTAS)


def motivos_guardados(privados: Path) -> dict[str, Path]:
    """As páginas guardadas com o campo do motivo; a que veio sem ele não conta, e o documento é pedido de novo."""
    return _no_privado(privados, "enet-motivos/*/enet_*_motivo*.html", MOTIVO, _tem_o_motivo)


def _tem_o_motivo(caminho: Path) -> bool:
    return motivo_da_pagina(caminho.read_text(encoding="utf-8", errors="replace")) is not None


class _UmaConexao(urllib.request.BaseHandler):
    """Os pedidos de uma sessão numa conexão só (o urllib abre uma por pedido). Se o primeiro é recusado (403), fecha a
    conexão, espera e abre outra, até `REPETICOES` vezes; uma recusa depois disso segue para o leitor."""

    handler_order = 400  # depois do proxy do ambiente (100) e antes do padrão do urllib (500)

    def __init__(self, espera: Callable[[float], None]) -> None:
        self.espera = espera
        self.conexao: http.client.HTTPConnection | None = None
        self.aceita = False

    def _pede(self, req: Any) -> http.client.HTTPResponse:
        if self.conexao is None:
            tipo = http.client.HTTPSConnection if req.type == "https" else http.client.HTTPConnection
            self.conexao = tipo(req.host, timeout=req.timeout)
            if req._tunnel_host:
                self.conexao.set_tunnel(req._tunnel_host)
        cabecalhos = {**req.headers, **req.unredirected_hdrs, "Connection": "keep-alive"}
        self.conexao.request(req.get_method(), req.selector, req.data, {k.title(): v for k, v in cabecalhos.items()})
        r = self.conexao.getresponse()
        r.url, r.msg = req.get_full_url(), r.reason  # type: ignore[assignment]  # como o urllib entrega a resposta
        return r

    def https_open(self, req: Any) -> http.client.HTTPResponse:
        r = self._pede(req)
        for _ in range(0 if self.aceita else REPETICOES):
            if r.status != 403:
                break
            assert self.conexao is not None
            self.conexao.close()
            self.conexao = None
            self.espera(PAUSA_DO_PEDIDO)
            r = self._pede(req)
        self.aceita = self.aceita or r.status < 400
        return r

    http_open = https_open


@contextmanager
def uma_conexao_por_sessao(espera: Callable[[float], None] = time.sleep) -> Iterator[None]:
    """O ENET recusa parte das conexões na hora (em 25/12/2026, duas em cada três) e perde a sessão quando os três
    pedidos das notas saem por conexões diferentes. Aqui, a sessão que o leitor registrado abre usa uma conexão só, e
    espera antes de tentar outra; o leitor (o que ele pede, lê e confere) não muda."""
    from chiocca.v2.leitor import enet_documentos

    original = enet_documentos._abre

    def abre() -> urllib.request.OpenerDirector:
        op = original()
        op.add_handler(_UmaConexao(espera))
        return op

    enet_documentos._abre = abre
    try:
        yield
    finally:
        enet_documentos._abre = original


def _em_passadas(numeros: Sequence[str], antes: set[str], guarda: Callable[[str], dict[str, str] | None],
                 espera: Callable[[float], None], voltas: int) -> dict[str, Any]:  # fmt: skip
    """Guarda cada documento de uma lista que ainda não está no privado. Uma conexão recusada espera e é tentada de novo
    (`uma_conexao_por_sessao`); se nem assim, a lista segue, e o documento é pedido de novo no fim dela, até `voltas`
    vezes, com uma pausa maior."""
    from chiocca.v2.leitor import enet_documentos

    lista = list(dict.fromkeys(numeros))
    novas: list[str] = []
    sem_o_grupo: list[str] = []
    faltam = [n for n in lista if n not in antes]
    recusadas: dict[str, str] = {}
    for _ in range(voltas):
        recusadas = {}
        for num in faltam:
            try:
                with uma_conexao_por_sessao(espera):
                    r = guarda(num)
            except enet_documentos.FalhaDocumento as e:
                recusadas[num] = str(e)
                espera(PAUSA_DA_RECUSA)
                continue
            (sem_o_grupo if r is None else novas).append(num)
            print(f"{len(novas) + len(sem_o_grupo)} de {len(lista) - len(antes & set(lista))}: {num}", flush=True)
            espera(PAUSA_DAS_NOTAS)
        faltam = list(recusadas)
        if not faltam:
            break
    return {"pedidas": len(lista), "ja_guardadas": [n for n in lista if n in antes], "novas": novas,
            "sem_o_grupo": sem_o_grupo,
            "recusadas": [{"num_doc": n, "erro": e} for n, e in recusadas.items()]}  # fmt: skip


def guarda_notas(numeros: Sequence[str], dados_brutos: Path | None, privados: Path, raiz: Path = RAIZ,
                 leitor: Any = None, espera: Callable[[float], None] = time.sleep,
                 voltas: int = VOLTAS) -> dict[str, Any]:  # fmt: skip
    """Guarda só as notas explicativas de uma lista de documentos (o relatório do auditor não é pedido). Sem o
    `dados_brutos`, a linha fica só no manifesto da pasta do privado."""
    return _em_passadas(numeros, set(notas_guardadas(privados)),
                        lambda n: guarda_documento(n, "notas", dados_brutos, privados, raiz, leitor), espera,
                        voltas)  # fmt: skip


# ----------------------------------------------------------------------------------------------------------------------
# O motivo da reapresentação


def motivo_da_pagina(pagina: str) -> str | None:
    """O campo "Motivo de Reapresentação" da primeira página do documento ("" se vazio); None se ela não o traz."""
    campo = CAMPO_DO_MOTIVO.search(pagina)
    if campo is None or MARCA_DA_REAPRESENTACAO.search(pagina) is None:
        return None
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", campo.group(1)))).strip()


def _primeira_pagina(num_doc: str) -> bytes:
    """A primeira página do documento, com as tentativas do leitor registrado. A incompleta (sem o menu ou sem o campo
    do motivo) é recusada e pedida de novo, numa sessão nova."""
    from chiocca.v2.leitor import enet_documentos

    def pede() -> bytes:
        b = enet_documentos._pede(enet_documentos._abre(), PAGINA.format(num_doc))
        if not enet_documentos._opcoes(b.decode("utf-8", "replace"), "cmbGrupo"):
            raise enet_documentos.FalhaDocumento("página do documento sem o menu (sessão reduzida)")
        return _com_o_motivo(b)

    return bytes(enet_documentos._com_tentativas(pede))


def _com_o_motivo(b: bytes) -> bytes:
    """A própria página, se ela traz o campo do motivo."""
    from chiocca.v2.leitor import enet_documentos

    if motivo_da_pagina(b.decode("utf-8", "replace")) is None:
        raise enet_documentos.FalhaDocumento("página sem o campo do motivo")
    return b


def guarda_motivos(numeros: Sequence[str], dados_brutos: Path | None, privados: Path, raiz: Path = RAIZ,
                   pagina: Callable[[str], bytes] | None = None, espera: Callable[[float], None] = time.sleep,
                   voltas: int = VOLTAS, agora: Callable[[], datetime] = _agora) -> dict[str, Any]:  # fmt: skip
    """Guarda no privado a primeira página de cada documento da lista, onde o ENET mostra o motivo da reapresentação.
    Sem o `dados_brutos`, a linha fica só no manifesto da pasta do privado. A lista só tem versões novas, que sempre
    trazem o campo do motivo: a página que vem sem ele (o ENET às vezes a entrega incompleta) é uma recusa, e o
    documento volta no fim da lista."""

    def guarda(num: str) -> dict[str, str]:
        b, hora = _com_o_motivo((pagina or _primeira_pagina)(num)), agora()
        pasta, arquivo = f"{MOTIVOS}/{hora.date().isoformat()}", f"enet_{num}_motivo.html"
        i = 2
        # uma página sem o campo, do mesmo dia, fica; a boa entra ao lado dela
        while (privados / pasta / arquivo).exists():
            arquivo, i = f"enet_{num}_motivo_{i}.html", i + 1
        caminho = f"{pasta}/{arquivo}"
        destino = privados / caminho
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_bytes(b)
        return _registra(dados_brutos, raiz, num_doc=num, versao="", conteudo="motivo", caminho=caminho, onde=PRIVADOS,
                         arquivo=arquivo, url=PAGINA.format(num), b=b, hora=hora, privados=privados,
                         nota=f"primeira página do documento {num} do ENET, com o motivo da reapresentação, gravada "
                         "por chiocca.enet_guardado; pode trazer nome de pessoa: só no privado")  # fmt: skip

    return _em_passadas(numeros, set(motivos_guardados(privados)), guarda, espera, voltas)


# ----------------------------------------------------------------------------------------------------------------------


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="o_que", required=True)
    t = sub.add_parser("tabelas")
    t.add_argument("pedidos", type=Path)
    t.add_argument("--dados-brutos", type=Path, required=True)
    t.add_argument("--cache", type=Path)
    t.add_argument("--com-escala", action="store_true", help="guarda também a escala da página (Reais Mil ou Reais)")
    t.add_argument("--so-guardadas", action="store_true", help="não baixa: só copia as guardadas e conta as que faltam")
    d = sub.add_parser("documentos")
    d.add_argument("numeros", type=Path)
    d.add_argument("--dados-brutos", type=Path, required=True)
    d.add_argument("--privados", type=Path, required=True)
    a = ap.parse_args(argv)
    if not (a.dados_brutos / "manifesto.csv").exists():
        raise SystemExit(f"download guardado do ENET: {a.dados_brutos} não é uma cópia de trabalho do dados-brutos")
    if a.o_que == "tabelas":
        r = guarda_tabelas(pedidos(a.pedidos.read_text(encoding="utf-8")), a.dados_brutos, cache=a.cache,
                           so_guardadas=a.so_guardadas, com_escala=a.com_escala)  # fmt: skip
        print(f"pedidas {r['pedidas']}; já guardadas {r['ja_guardadas']}; guardadas agora {len(r['novas'])}; "
              f"falhas {len(r['falhas'])}; não guardadas {len(r['nao_guardadas'])}; "
              f"copiadas para o cache {r['copiadas_para_o_cache']}")  # fmt: skip
        for f in r["falhas"]:
            print(f"falha {f['num_doc']} {f['versao']}: {f['erro']}")
        return 1 if r["falhas"] or r["nao_guardadas"] else 0
    n = 0
    for num in (x.strip() for x in a.numeros.read_text(encoding="utf-8").splitlines() if x.strip()):
        for nome in ("notas", "relatorio"):
            if guarda_documento(num, nome, a.dados_brutos, a.privados) is not None:
                n += 1
    print(f"documentos guardados {n}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
