"""Os downloads datados da confirmação dos EUA (rascunho do pré-registro, seção 9.2, item 4; seções 5 e 8): no dia do
cálculo de uma análise, os trimestres dos Financial Statement Data Sets depois de 2025q4 que ela lê e ainda não foram
baixados, o `submissions.zip` novo e a série DFF até o fim do último exercício, cada um com o SHA-256 no manifesto da
confirmação (`reserva.MANIFESTO_DA_CONFIRMACAO`, versionado). Os trimestres e o `submissions.zip` ficam fora do Git;
a DFF de cada análise é versionada, como a do estudo (decisão de 08/12/2026; ver o `.gitignore`).

Recusa antes de qualquer pedido: no ensaio, que só usa os arquivos já baixados; antes do registro com o carimbo; e
antes da data do cálculo da tabela (`reserva.autoriza`). Nada sobrescreve os arquivos do estudo registrado: os 68
trimestres até 2025q4 não são baixados de novo, e o `submissions.zip` e a DFF de cada análise ficam numa pasta própria
(`data/eua/confirmacao/<análise>/`). Um arquivo já baixado só é aceito com o SHA-256 do manifesto (e, para o
`submissions.zip` e a DFF, baixado no mesmo dia); senão, recusa, e a diferença vai para os desvios (seção 6).

Este módulo é o único do pacote que usa a rede, e nada daqui foi rodado: os testes usam um cliente falso.
"""

from __future__ import annotations

import urllib.request
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any, Protocol

from chiocca.confirmacao_eua import reserva
from chiocca.confirmacao_eua.analises import Analise
from chiocca.eua import fsds, itens, sec, taxa

PASTA = "confirmacao"  # dentro de data/eua/, ao lado de fsds/ e edgar/
INICIO_DA_DFF = "2009-01-01"  # como no estudo registrado (`taxa.baixar`)
assert fsds.PASTA.parent == sec.DADOS  # os caminhos do manifesto saem de data/eua/, como no estudo registrado


class Cliente(Protocol):
    """O cliente da SEC (`sec.Cliente`, com o User-Agent da variável de ambiente), ou um falso nos testes."""

    def baixar(self, url: str, destino: Path) -> dict[str, Any]: ...


@dataclass(frozen=True)
class Destinos:
    trimestres: dict[str, Path]  # só os depois de 2025q4
    submissions: Path
    dff: Path


def novos_trimestres(a: Analise) -> list[str]:
    """Os trimestres da análise depois de 2025q4 (os até 2025q4 já foram baixados e ficam como estão)."""
    return [t for t in a.trimestres if reserva._trimestre(t) > reserva._trimestre(reserva.ULTIMO_TRIMESTRE_LIDO)]


def destinos(a: Analise, pasta_fsds: Path = fsds.PASTA) -> Destinos:
    """Onde ficam os downloads da análise: os trimestres novos na pasta dos trimestres (nenhum nome repete os 68 do
    estudo), e o `submissions.zip` e a DFF numa pasta própria da análise, em data/eua/confirmacao/."""
    propria = pasta_fsds.parent / PASTA / a.nome
    trimestres = {t: pasta_fsds / f"{t}.zip" for t in novos_trimestres(a)}
    return Destinos(trimestres, propria / "submissions.zip", propria / "dff.csv")


def url_da_dff(a: Analise) -> str:
    """A série DFF do FRED de 2009 até o fim do último exercício da análise (seção 5, item 7)."""
    return taxa.URL.format(serie=taxa.SERIE, ini=INICIO_DA_DFF, fim=f"{max(a.exercicios)}-12-31")


def busca(url: str) -> str:  # pragma: no cover - a rede; nunca roda nos testes
    """O CSV do FRED, com o User-Agent padrão do urllib, como no estudo registrado (o FRED recusa outros)."""
    with urllib.request.urlopen(url, timeout=120) as r:
        return str(r.read().decode("utf-8"))


def _agora() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _arquivo(destino: Path, pasta_fsds: Path) -> str:
    """O nome no manifesto, a partir de data/eua/, como no manifesto do estudo registrado."""
    return destino.relative_to(pasta_fsds.parent).as_posix()


def _no_manifesto(destino: Path, manifesto: Path, pasta_fsds: Path, dia: date | None = None) -> bool:
    """Se o arquivo já baixado bate com o manifesto (e, com `dia`, foi baixado nesse dia); recusa se não bater."""
    linha = {x["arquivo"]: x for x in sec.le_manifesto(manifesto)}.get(_arquivo(destino, pasta_fsds))
    if linha is None or linha["sha256"] != sec.sha256(destino):
        raise SystemExit(f"confirmação: {destino.name} já existe sem o SHA-256 do manifesto; vai para os desvios")
    if dia is not None and not linha["baixado_em_utc"].startswith(dia.isoformat()):
        raise SystemExit(f"confirmação: {destino.name} foi baixado em outro dia; vai para os desvios")
    return True


def baixa(
    a: Analise,
    hoje: date,
    cliente: Cliente,
    busca_dff: Callable[[str], str] = busca,
    registro: Path = reserva.REGISTRO,
    manifesto: Path = reserva.MANIFESTO_DA_CONFIRMACAO,
    pasta_fsds: Path = fsds.PASTA,
    agora: Callable[[], str] = _agora,
) -> list[dict[str, Any]]:
    """Os downloads de uma análise no dia do cálculo, um de cada vez, cada linha gravada no manifesto logo depois do
    download (um download que falha no meio deixa as anteriores no manifesto, e o cálculo espera, seção 5, item 5)."""
    if a.ensaio:
        raise SystemExit(f"confirmação: o ensaio {a.nome} não baixa nada; usa só os arquivos já baixados")
    if not reserva.toca_a_reserva(a):
        raise SystemExit(f"confirmação: {a.nome} não abre dado reservado e não tem download datado")
    reserva.autoriza(a, hoje, registro)
    d = destinos(a, pasta_fsds)
    linhas: list[dict[str, Any]] = []

    def grava(linha: dict[str, Any], destino: Path) -> None:
        linha = {**linha, "arquivo": _arquivo(destino, pasta_fsds)}
        sec.grava_manifesto([linha], manifesto)
        linhas.append(linha)

    for t, destino in d.trimestres.items():
        if not (destino.exists() and _no_manifesto(destino, manifesto, pasta_fsds)):
            grava(cliente.baixar(fsds.URL.format(t=t), destino), destino)
    if not (d.submissions.exists() and _no_manifesto(d.submissions, manifesto, pasta_fsds, hoje)):
        grava(cliente.baixar(itens.URL, d.submissions), d.submissions)
    if not (d.dff.exists() and _no_manifesto(d.dff, manifesto, pasta_fsds, hoje)):
        url = url_da_dff(a)
        d.dff.parent.mkdir(parents=True, exist_ok=True)
        d.dff.write_text(taxa.converte(busca_dff(url)), encoding="utf-8")
        linha = {"url": url, "bytes": d.dff.stat().st_size, "sha256": sec.sha256(d.dff), "baixado_em_utc": agora()}
        grava(linha, d.dff)
    return linhas


def confere_do_dia(
    a: Analise,
    hoje: date,
    submissions: Path,
    dff: Path,
    manifesto: Path = reserva.MANIFESTO_DA_CONFIRMACAO,
    pasta_fsds: Path = fsds.PASTA,
) -> dict[str, Any]:
    """Antes do cálculo de uma análise de verdade: o `submissions.zip` e a DFF são os da pasta dela, baixados hoje com
    o SHA-256 do manifesto; os trimestres novos estão no manifesto com o SHA-256; e a conferência de formato passa."""
    d = destinos(a, pasta_fsds)
    if (submissions, dff) != (d.submissions, d.dff):
        raise SystemExit(f"confirmação: {a.nome} lê só o submissions.zip e a DFF baixados para ela, em {d.dff.parent}")
    for caminho in (d.submissions, d.dff):
        if not caminho.exists():
            raise SystemExit(f"confirmação: {caminho.name} de {a.nome} ainda não foi baixado")
        _no_manifesto(caminho, manifesto, pasta_fsds, hoje)
    for caminho in d.trimestres.values():
        if not caminho.exists():
            raise SystemExit(f"confirmação: {caminho.name} ainda não foi baixado; o cálculo espera (seção 5, item 5)")
        _no_manifesto(caminho, manifesto, pasta_fsds)
    return reserva.confere_formato(d.trimestres.values(), d.submissions)
