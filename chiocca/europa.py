"""O reconhecimento dos dados da Europa (mensagens de Roberto de 27/12/2026, item 4, e de 28/12/2026, item 3), pela
regra de docs/europa-reserva.md, escrita e enviada antes de qualquer download. A fonte é o filings.xbrl.org.

Só conta:

- os relatórios por país e por exercício, pelo índice do site, sem repetir a companhia no mesmo exercício, e com a
  Ucrânia à parte. O índice vem dos arquivos prontos, um por ano, e não da API, página por página, como os donos do
  site pediram em 22/10/2026 (https://filings.xbrl.org/docs/api#index-files; pedido de Roberto de 31/12/2026);
- as empresa-anos com dois exercícios seguidos;
- em 200 relatórios sorteados, se cada conta existe e se existe o valor do ano anterior, e, por isso, quais dos seis
  ingredientes do índice daria para calcular e quais contariam zero.

Nenhum valor sai daqui: a leitura de um relatório (`existencia`) devolve só "existe" ou "não existe". Nenhum
ingrediente, índice, alavancagem ou razão é calculado, e o valor do ano anterior não é comparado com nada. Nada da
Europa entra no README, no site nem na API.

O índice e a amostra são guardados no `chiocca-dados-privados`, em `europa/filings-xbrl-org/<data>/`, com a data e o
SHA-256 no manifesto da pasta, antes de serem lidos. Cada um ganha também a linha no manifesto do `dados-brutos`.

Uso, com PASTA = `europa/filings-xbrl-org` no clone do privado, e nos três primeiros `--dados-brutos CLONE`:

    python -m chiocca.europa condicoes PASTA  (guarda a página das condições de uso, para ler antes de tudo)
    python -m chiocca.europa indice PASTA     (baixa e guarda o índice)
    python -m chiocca.europa amostra PASTA    (sorteia, baixa e guarda os 200 relatórios)
    python -m chiocca.europa conta PASTA      (grava docs/europa_numeros.json)
"""

from __future__ import annotations

import argparse
import hashlib
import http.client
import io
import json
import random
import re
import sys
import time
import urllib.error
import urllib.request
import zipfile
from collections import Counter
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from chiocca.enet_guardado import COLUNAS_DA_PASTA, COLUNAS_DADOS_BRUTOS, acrescenta, le_csv

RAIZ = Path(__file__).resolve().parents[1]
SITE = "https://filings.xbrl.org"
CONTATO = "chiocca (+https://github.com/robertochiocca/chiocca)"  # o link do repositório, nunca um e-mail
REGRA = "docs/europa-reserva.md"
JSON = "docs/europa_numeros.json"
PAGINA_DAS_CONDICOES = f"{SITE}/docs/about"
CONDICOES, INDICE, AMOSTRA = "condicoes-de-uso.html", "indice.zip", "amostra.zip"
NOTAS = {
    CONDICOES: "a página da fonte com as condições de uso, guardada antes do primeiro download de dados",
    INDICE: "os arquivos prontos do índice, um por ano, de onde sai a contagem por país e por exercício",
    AMOSTRA: "os 200 relatórios sorteados, em formato de dados; só se conta se cada conta existe",
}
GUARDA = "chiocca-dados-privados: europa/filings-xbrl-org"
ARQUIVOS_DO_INDICE = f"{SITE}/indexes/"
PRIMEIRO_EXERCICIO = 2020  # o primeiro do ESEF
PAUSA, TENTATIVAS = 1.0, 5
SORTEADOS, SEMENTE = 200, 20261227
UCRANIA = "UA"
MINIMO = 5
MENOS_DE_5 = "menos de 5"
FOLGA = 7  # dias: o exercício de 52 ou 53 semanas não termina sempre no mesmo dia

Pede = Callable[[str], bytes]
Existencia = dict[str, tuple[bool, bool]]  # a conta existe no exercício; existe também no anterior, com o mesmo nome


# ----------------------------------------------------------------------------------------------------------------------
# O que a regra escreveu antes: as contas e o que cada ingrediente do índice pede


def contas_da_regra(raiz: Path = RAIZ) -> dict[str, tuple[str, ...]]:
    """As 15 contas e os nomes aceitos de cada uma, lidos da tabela de docs/europa-reserva.md."""
    out = {}
    for linha in (raiz / REGRA).read_text(encoding="utf-8").splitlines():
        if linha.startswith("| ") and "`" in linha:
            conta, nomes = [c.strip() for c in linha.strip("|").split("|")][:2]
            out[conta] = tuple(re.findall(r"`([A-Za-z]+)`", nomes))
    return out


ATIVO, PATRIMONIO, LUCRO, OPERACIONAL = "Ativo total", "Patrimônio líquido", "Lucro líquido", "Caixa operacional"
CUSTO, RECEITA = "Custo das vendas", "Receita líquida"
# cada um: as contas do exercício e as que precisam também do ano anterior (`indice_de_pesos.faltas`; um teste confere)
INGREDIENTES: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "juros": (("Despesas financeiras",), ("Empréstimos de curto prazo", "Empréstimos de longo prazo")),
    "fornecedores": ((), ("Fornecedores", CUSTO)),
    "recebiveis": ((), ("Contas a receber", RECEITA)),
    "estoques": ((), ("Estoques", CUSTO)),
    "resto_do_lucro": ((), ()),
    "caixa": (("Receitas financeiras",), ("Caixa e equivalentes", "Aplicações financeiras")),
}
NOTA = ((LUCRO, OPERACIONAL), (ATIVO,))
ALAVANCAGEM = ((ATIVO, PATRIMONIO), ())


def tem(e: Existencia, pede: tuple[tuple[str, ...], tuple[str, ...]]) -> bool:
    """As contas do exercício existem, e as dos dois anos existem nos dois."""
    no_ano, nos_dois = pede
    return all(e[c][0] for c in no_ano) and all(all(e[c]) for c in nos_dois)


# ----------------------------------------------------------------------------------------------------------------------
# O download e a guarda


def pede_do_site(url: str, espera: Callable[[float], None] = time.sleep) -> bytes:
    """Um pedido por vez, com pausa. Se o site cortar a conexão ou responder 429 ou 5xx, tenta de novo, cada vez mais
    devagar; outro erro sobe na hora."""
    for i in range(TENTATIVAS):
        espera(PAUSA * (1 if i == 0 else 10 * 2**i))
        try:
            pedido = urllib.request.Request(url, headers={"User-Agent": CONTATO})
            with urllib.request.urlopen(pedido, timeout=120) as r:
                return bytes(r.read())
        except urllib.error.HTTPError as erro:
            if (erro.code != 429 and erro.code < 500) or i == TENTATIVAS - 1:
                raise
        except (urllib.error.URLError, http.client.HTTPException, ConnectionError, TimeoutError):
            if i == TENTATIVAS - 1:
                raise
    raise AssertionError("não chega aqui")


def com_parcial(pede: Pede, parcial: Path) -> Pede:
    """O mesmo pedido, guardando cada resposta em `parcial`: se o site cair no meio, a próxima vez continua dali."""

    def pede_ou_le(url: str) -> bytes:
        destino = parcial / hashlib.sha256(url.encode()).hexdigest()
        if not destino.exists():
            corpo = pede(url)
            parcial.mkdir(parents=True, exist_ok=True)
            destino.with_suffix(".tmp").write_bytes(corpo)
            destino.with_suffix(".tmp").rename(destino)
        return destino.read_bytes()

    return pede_ou_le


def _endereco(link: str) -> str:
    return link if link.startswith("https://") else SITE + "/" + link.lstrip("/")


def arquivos_do_indice(pede: Pede, ultimo: int) -> dict[int, bytes]:
    """Os arquivos prontos do índice, um por ano em que o período dos relatórios termina: de 2020 ao ano `ultimo`, e
    para trás até um ano sem arquivo. O ano sem relatório dá 404. Um ano sem arquivo no meio dos outros para."""

    def do_ano(ano: int) -> bytes | None:
        try:
            return pede(f"{ARQUIVOS_DO_INDICE}filings-{ano}.json")
        except urllib.error.HTTPError as erro:
            if erro.code != 404:
                raise
            return None

    lidos = {ano: do_ano(ano) for ano in range(PRIMEIRO_EXERCICIO, ultimo + 1)}
    while lidos[min(lidos)] is not None:
        lidos[min(lidos) - 1] = do_ano(min(lidos) - 1)
    out = {ano: corpo for ano, corpo in sorted(lidos.items()) if corpo is not None}
    if not out:
        raise SystemExit("europa: o site não tem nenhum arquivo do índice")
    if faltam := sorted(set(range(min(out), max(out))) - set(out)):
        raise SystemExit(f"europa: falta o arquivo do índice de {faltam}")
    return out


def guarda(pasta: Path, nome: str, dados: bytes, url: str, agora: datetime) -> Path:
    """O arquivo em PASTA/<data>/, com a linha no manifesto da pasta. Recusa trocar o que já existe."""
    destino = pasta / f"{agora:%Y-%m-%d}" / nome
    if destino.exists():
        raise SystemExit(f"europa: {destino.name} de {destino.parent.name} já existe")
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_bytes(dados)
    linha = {"arquivo": nome, "url": url, "baixado_em_utc": f"{agora:%Y-%m-%dT%H:%M:%SZ}", "bytes": len(dados),
             "sha256": hashlib.sha256(dados).hexdigest()}  # fmt: skip
    acrescenta(pasta / "manifesto.csv", COLUNAS_DA_PASTA, linha)
    return destino


def num_zip(arquivos: Iterable[tuple[str, bytes]], agora: datetime) -> bytes:
    b, dia = io.BytesIO(), (agora.year, agora.month, agora.day, 0, 0, 0)
    with zipfile.ZipFile(b, "w") as z:
        for nome, corpo in arquivos:
            z.writestr(zipfile.ZipInfo(nome, dia), corpo, zipfile.ZIP_DEFLATED, 9)
    return b.getvalue()


def _agora() -> datetime:
    return datetime.now(timezone.utc)


def baixa_as_condicoes(pasta: Path, pede: Pede = pede_do_site, agora: Callable[[], datetime] = _agora) -> Path:
    """A página que traz as condições de uso, guardada antes do primeiro download de dados."""
    return guarda(pasta, CONDICOES, pede(PAGINA_DAS_CONDICOES), PAGINA_DAS_CONDICOES, agora())


def baixa_o_indice(pasta: Path, pede: Pede = pede_do_site, agora: Callable[[], datetime] = _agora) -> Path:
    """Cada arquivo do índice como veio, com o nome dele. O último ano pedido é o seguinte ao do download: a data que o
    site dá é a do último fato marcado, que pode cair no ano seguinte ao do exercício."""
    arquivos = arquivos_do_indice(pede, agora().year + 1)
    url = f"{ARQUIVOS_DO_INDICE} (filings-ANO.json, de {min(arquivos)} a {max(arquivos)})"
    dados = num_zip(((f"filings-{ano}.json", corpo) for ano, corpo in arquivos.items()), agora())
    return guarda(pasta, INDICE, dados, url, agora())


def guardado(pasta: Path, nome: str) -> tuple[Path, dict[str, str]]:
    """A última cópia guardada com esse nome e a linha dela no manifesto, com o SHA-256 conferido."""
    linhas = [r for r in le_csv(pasta / "manifesto.csv") if r["arquivo"] == nome]
    if not linhas:
        raise SystemExit(f"europa: {nome} não está no manifesto de {pasta}")
    linha = max(linhas, key=lambda r: r["baixado_em_utc"])
    caminho = pasta / linha["baixado_em_utc"][:10] / nome
    if hashlib.sha256(caminho.read_bytes()).hexdigest() != linha["sha256"]:
        raise SystemExit(f"europa: {caminho} não tem o SHA-256 do manifesto")
    return caminho, linha


def registra(pasta: Path, nome: str, dados_brutos: Path) -> None:
    """A linha do arquivo guardado no `manifesto.csv` do `dados-brutos`, o índice de tudo o que o projeto guarda."""
    linha = guardado(pasta, nome)[1]
    acrescenta(dados_brutos / "manifesto.csv", COLUNAS_DADOS_BRUTOS, {
        **linha, "fonte_da_hora": "hora do download, gravada pelo código (chiocca.europa)",
        "onde": f"{GUARDA}/{linha['baixado_em_utc'][:10]}/{nome}", "registrado_em": f"{GUARDA}/manifesto.csv",
        "nota": f"Europa: {NOTAS[nome]} (docs/europa-reserva.md); só no privado; guardado no mesmo dia",
    })  # fmt: skip


# ----------------------------------------------------------------------------------------------------------------------
# O índice: os relatórios, sem os repetidos


@dataclass(frozen=True)
class Relatorio:
    pais: str
    lei: str
    exercicio: int
    recebido: str
    id: int
    fim: date
    dados: str | None  # o endereço do relatório em formato de dados (xBRL-JSON)
    ultimo_fato: date


def fim_do_periodo(ultimo_fato: date, pacote: str) -> date:
    """O último dia do exercício do relatório. O site só dá a data do último fato marcado, que pode ser depois (um
    dividendo a pagar, por exemplo). O nome do arquivo entregue traz a do exercício, como o manual do ESEF pede: ela
    vale quando não passa do último fato, porque alguns arquivos trazem no nome a data da publicação."""
    for texto in reversed(re.findall(r"(?<![0-9])[0-9]{4}-[0-9]{2}-[0-9]{2}(?![0-9])", pacote.rsplit("/", 1)[-1])):
        try:
            no_nome = date.fromisoformat(texto)
        except ValueError:
            continue
        return no_nome if no_nome <= ultimo_fato else ultimo_fato
    return ultimo_fato


def le_relatorio(d: Mapping[str, Any]) -> Relatorio | None:
    """Uma linha do índice; None sem o LEI, o país ou o fim do período."""
    a = d["attributes"]
    lei = re.match(r"([A-Z0-9]{18}[0-9]{2})(?:-|$)", str(a.get("fxo_id") or ""))
    if lei is None or not a.get("period_end") or not a.get("country"):
        return None
    ultimo = date.fromisoformat(str(a["period_end"])[:10])
    fim = fim_do_periodo(ultimo, str(a.get("package_url") or ""))
    return Relatorio(str(a["country"]).upper(), lei[1], fim.year, str(a.get("date_added") or ""), int(d["id"]), fim,
                     a.get("json_url") or None, ultimo)  # fmt: skip


def le_o_indice(caminho: Path) -> tuple[list[Relatorio], Counter[str]]:
    """Os relatórios dos arquivos guardados, e quantos de cada país ficaram de fora, por não terem LEI ou país. Para se
    um arquivo não tiver os relatórios que ele diz ter, ou se tiver os de outro ano."""
    linhas: list[Mapping[str, Any]] = []
    with zipfile.ZipFile(caminho) as z:
        for nome in sorted(z.namelist()):
            p, ano = json.loads(z.read(nome)), nome.removeprefix("filings-").removesuffix(".json")
            dados, diz = p["data"], (p.get("meta") or {}).get("count")
            if diz != (n := len({str(d["id"]) for d in dados})):
                raise SystemExit(f"europa: {nome} diz {diz} relatórios, e tem {n}")
            outros = sum(not str(d["attributes"].get("period_end") or "").startswith(ano) for d in dados)
            if outros:
                raise SystemExit(f"europa: {nome} tem {outros} relatório{'s' * (outros > 1)} de outro ano")
            linhas += dados
    lidos = [(d, le_relatorio(d)) for d in linhas]
    fora = Counter(str(d["attributes"].get("country") or "sem país") for d, r in lidos if r is None)
    return sorted((r for _, r in lidos if r is not None), key=lambda r: r.id), fora


def anos_do_indice(caminho: Path, linha: Mapping[str, str]) -> dict[str, list[int]]:
    """Os anos pedidos ao site: os que têm arquivo e os que não têm."""
    with zipfile.ZipFile(caminho) as z:
        tem_ = sorted(int(re.findall(r"[0-9]{4}", nome)[0]) for nome in z.namelist())
    pedidos = range(min(PRIMEIRO_EXERCICIO, tem_[0] - 1), int(linha["baixado_em_utc"][:4]) + 2)
    return {"com_arquivo": tem_, "sem_arquivo": [a for a in pedidos if a not in tem_]}


def sem_repetidos(rs: Iterable[Relatorio]) -> list[Relatorio]:
    """Um por companhia e exercício: o primeiro que o site recebeu e, no empate, o de menor identificador. Na ordem do
    país, do LEI e do exercício."""
    primeiro: dict[tuple[str, int], Relatorio] = {}
    for r in sorted(rs, key=lambda r: (r.recebido, r.id)):
        primeiro.setdefault((r.lei, r.exercicio), r)
    return sorted(primeiro.values(), key=lambda r: (r.pais, r.lei, r.exercicio))


def sem_a_ucrania(rs: Iterable[Relatorio]) -> list[Relatorio]:
    return [r for r in rs if r.pais != UCRANIA]


def pares(rs: Iterable[Relatorio]) -> list[tuple[str, int]]:
    """As empresa-anos com dois exercícios seguidos: a companhia e o segundo deles."""
    tem_ = {(r.lei, r.exercicio) for r in rs}
    return sorted((lei, ano) for lei, ano in tem_ if (lei, ano - 1) in tem_)


def conta(n: int) -> int | str:
    """A máscara do laboratório: 0 como 0; de 1 a 4, "menos de 5"."""
    return MENOS_DE_5 if 0 < n < MINIMO else n


def _por_ano(anos: Iterable[int], todos: Sequence[int]) -> dict[str, int | str]:
    c = Counter(anos)
    return {str(a): conta(c[a]) for a in todos}


def contagem(rs: Sequence[Relatorio]) -> dict[str, Any]:
    """Os relatórios por país e por exercício, com a Ucrânia à parte. O país com menos de 5 companhias entra em
    "outros"."""
    unicos = sem_repetidos(rs)
    sem_ua = sem_a_ucrania(unicos)
    anos = list(range(min(r.exercicio for r in unicos), max(r.exercicio for r in unicos) + 1))
    companhias = {p: len({r.lei for r in sem_ua if r.pais == p}) for p in {r.pais for r in sem_ua}}
    pequenos = {p for p, n in companhias.items() if n < MINIMO}

    def linha(nome: str, dele: Sequence[Relatorio]) -> dict[str, Any]:
        return {"pais": nome, "companhias": conta(len({r.lei for r in dele})), "relatorios": conta(len(dele)),
                "por_exercicio": _por_ano((r.exercicio for r in dele), anos)}  # fmt: skip

    dois = pares(sem_ua)
    paises = [linha(p, [r for r in sem_ua if r.pais == p]) for p in sorted(set(companhias) - pequenos)]
    if pequenos:
        paises.append(linha("outros", [r for r in sem_ua if r.pais in pequenos]))
    return {
        "relatorios_no_indice": len(rs),
        "repetidos": len(rs) - len(unicos),
        "ultimo_fato_em_outro_ano": conta(sum(r.ultimo_fato.year != r.exercicio for r in rs)),
        "exercicios": anos,
        "sem_a_ucrania": linha("todos", sem_ua),
        "ucrania": linha(UCRANIA, [r for r in unicos if r.pais == UCRANIA]),
        "paises": paises,
        "paises_em_outros": len(pequenos),
        "dois_exercicios_seguidos": {
            "empresa_anos": len(dois),
            "companhias": len({lei for lei, _ in dois}),
            "por_exercicio": _por_ano((ano for _, ano in dois), anos),
        },
    }


# ----------------------------------------------------------------------------------------------------------------------
# A amostra: só se a conta existe


def sorteia(rs: Sequence[Relatorio], quantos: int = SORTEADOS, semente: int = SEMENTE) -> list[Relatorio]:
    """Os 200, sorteados entre os que sobram sem os repetidos e sem a Ucrânia, na ordem do país, do LEI e do
    exercício."""
    return random.Random(semente).sample(sem_a_ucrania(sem_repetidos(rs)), quantos)


def baixa_a_amostra(pasta: Path, pede: Pede = pede_do_site, agora: Callable[[], datetime] = _agora) -> Path:
    """Os relatórios sorteados, em formato de dados, num zip. O que o site não entregar (sem endereço ou 404) fica com o
    nome e sem conteúdo: ele continua na amostra."""
    sorteados = sorteia(le_o_indice(guardado(pasta, INDICE)[0])[0])

    def corpo(r: Relatorio) -> bytes:
        try:
            return pede(_endereco(r.dados)) if r.dados else b""
        except urllib.error.HTTPError as erro:
            if erro.code != 404:
                raise
            return b""

    dados = num_zip(((f"{r.id}.json", corpo(r)) for r in sorteados), agora())
    return guarda(pasta, AMOSTRA, dados, f"{SITE}/ (o json_url de cada relatório sorteado, no {INDICE})", agora())


def _dia(texto: str, fim: bool) -> date:
    """O dia de um instante do xBRL-JSON. O fim do dia 31 é escrito como a meia-noite do dia 1º."""
    t = datetime.fromisoformat(texto)
    meia_noite = "T" in texto and (t.hour, t.minute, t.second) == (0, 0, 0)
    return (t - timedelta(days=1)).date() if fim and meia_noite else t.date()


def _periodo(texto: str) -> tuple[date | None, date]:
    """O primeiro e o último dia de um fluxo; de um saldo, só o dia."""
    if "/" in texto:
        a, b = texto.split("/")
        return _dia(a, False), _dia(b, True)
    return None, _dia(texto, True)


def _perto(a: date, b: date) -> bool:
    return abs((a - b).days) <= FOLGA


def _e_numero(valor: Any) -> bool:
    try:
        float(valor)
    except (TypeError, ValueError):
        return False
    return True


def fatos(relatorio: Mapping[str, Any]) -> list[tuple[str, date | None, date]]:
    """O nome IFRS e o período de cada fato numérico do total da companhia. O valor é só conferido como número e não sai
    daqui."""
    espacos = (relatorio.get("documentInfo") or {}).get("namespaces") or {}
    ifrs = {p for p, uri in espacos.items() if "ifrs.org/taxonomy" in str(uri)}
    out = []
    for f in (relatorio.get("facts") or {}).values():
        d = f.get("dimensions") or {}
        prefixo, _, nome = str(d.get("concept") or "").partition(":")
        if prefixo not in ifrs or any(":" in k for k in d) or not d.get("period") or not _e_numero(f.get("value")):
            continue
        out.append((nome, *_periodo(str(d["period"]))))
    return out


def exercicios(fs: Sequence[tuple[str, date | None, date]], fim: date) -> tuple[Any, Any]:
    """O exercício do relatório e o anterior, cada um com o primeiro e o último dia: o período mais comum entre os que
    terminam no fim do relatório e o mais comum entre os que terminam na véspera dele. No empate, o mais longo."""

    def mais_comum(ultimo: date) -> tuple[date, date] | None:
        c = Counter((a, b) for _, a, b in fs if a is not None and _perto(b, ultimo))
        return max(c, key=lambda p: (c[p], p[1] - p[0])) if c else None

    este = mais_comum(fim)
    return este, mais_comum(este[0] - timedelta(days=1)) if este else None


def existencia(relatorio: Mapping[str, Any], fim: date, contas: Mapping[str, Sequence[str]]) -> Existencia:
    """Se cada conta existe no exercício e se existe também no anterior, com o mesmo nome. Só isso."""
    fs = fatos(relatorio)
    este, antes = exercicios(fs, fim)
    fecha = este[1] if este else fim
    fechou = este[0] - timedelta(days=1) if este else fim.replace(year=fim.year - 1, day=min(fim.day, 28))
    agora_, ja = set(), set()
    for nome, a, b in fs:
        if (a, b) == este or (a is None and _perto(b, fecha)):
            agora_.add(nome)
        elif (antes is not None and (a, b) == antes) or (a is None and _perto(b, fechou)):
            ja.add(nome)
    return {c: (any(n in agora_ for n in nomes), any(n in agora_ and n in ja for n in nomes))
            for c, nomes in contas.items()}  # fmt: skip


def conta_a_amostra(pasta: Path, rs: Sequence[Relatorio], contas: Mapping[str, Sequence[str]]) -> dict[str, Any]:
    """Em quantos dos sorteados existe cada conta e o ano anterior dela, e quais ingredientes daria para calcular."""
    caminho, linha = guardado(pasta, AMOSTRA)
    sorteados = sorteia(rs)
    existe: list[Existencia] = []
    outros: Counter[str] = Counter()
    aceitos = {n for nomes in contas.values() for n in nomes}
    sem_dados = sem_periodo = 0
    with zipfile.ZipFile(caminho) as z:
        if sorted(z.namelist()) != sorted(f"{r.id}.json" for r in sorteados):
            raise SystemExit("europa: a amostra guardada não é a do sorteio")
        for r in sorteados:
            corpo = z.read(f"{r.id}.json")
            relatorio = json.loads(corpo) if corpo else {}
            fs = fatos(relatorio)
            sem_dados += not corpo
            sem_periodo += bool(corpo) and exercicios(fs, r.fim)[0] is None
            existe.append(existencia(relatorio, r.fim, contas))
            outros.update({nome for nome, _, _ in fs} - aceitos)
    com_nota = [e for e in existe if tem(e, NOTA)]
    return {
        "relatorios": len(sorteados),
        "sem_formato_de_dados": conta(sem_dados),
        "sem_nenhum_fluxo_no_exercicio": conta(sem_periodo),
        "contas": {c: {"no_exercicio": conta(sum(e[c][0] for e in existe)),
                       "tambem_no_anterior": conta(sum(all(e[c]) for e in existe))} for c in contas},
        "com_nota": conta(len(com_nota)),
        "com_alavancagem": conta(sum(tem(e, ALAVANCAGEM) for e in existe)),
        "ingredientes": {i: {"com_as_contas": conta(sum(tem(e, p) for e in com_nota)),
                             "contaria_zero": conta(sum(not tem(e, p) for e in com_nota))}
                         for i, p in INGREDIENTES.items()},
        "outros_nomes_mais_comuns": {n: k for n, k in outros.most_common(150) if k >= MINIMO},
        "sha256": linha["sha256"],
        "baixado_em_utc": linha["baixado_em_utc"],
    }  # fmt: skip


def reconhece(pasta: Path, raiz: Path = RAIZ) -> dict[str, Any]:
    caminho, linha = guardado(pasta, INDICE)
    rs, fora = le_o_indice(caminho)
    return {
        "o_que_e": "o reconhecimento dos dados da Europa pela regra de docs/europa-reserva.md: só contagens e se cada "
        "conta existe; nenhum valor, ingrediente, índice, alavancagem ou correção",
        "fonte": f"{SITE}, pelos arquivos prontos do índice, um por ano em que o período do relatório termina; um "
        "relatório sem essa data não está em nenhum deles",
        "indice": {"sha256": linha["sha256"], "baixado_em_utc": linha["baixado_em_utc"],
                   "anos": anos_do_indice(caminho, linha),
                   "sem_lei_ou_pais": {p: conta(n) for p, n in sorted(fora.items())}},
        "contagem": contagem(rs),
        "amostra": {"semente": SEMENTE, **conta_a_amostra(pasta, rs, contas_da_regra(raiz))},
    }  # fmt: skip


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    baixa = {"condicoes": baixa_as_condicoes, "indice": baixa_o_indice, "amostra": baixa_a_amostra}
    ap.add_argument("passo", choices=(*baixa, "conta"))
    ap.add_argument("pasta", type=Path)
    ap.add_argument("--parcial", type=Path, help="onde guardar cada resposta do site, para poder continuar depois")
    ap.add_argument("--dados-brutos", type=Path, help="a cópia do dados-brutos, para a linha no manifesto dele")
    a = ap.parse_args(argv)
    if a.passo == "conta":
        destino = RAIZ / JSON
        if destino.exists():
            raise SystemExit(f"europa: {JSON} já existe; a contagem é feita uma vez")
        destino.write_text(json.dumps(reconhece(a.pasta), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(JSON)
        return 0
    destino = baixa[a.passo](a.pasta, com_parcial(pede_do_site, a.parcial) if a.parcial else pede_do_site)
    if a.dados_brutos:
        registra(a.pasta, destino.name, a.dados_brutos)
    print(f"guardado: {destino.name}, {destino.stat().st_size} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
