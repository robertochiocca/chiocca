"""O comando do cálculo de verdade de cada análise da confirmação dos EUA (rascunho do pré-registro, seções 2, 3, 6 e
8 e seção 9.2, item 7; decisão de Roberto de 08/12/2026).

Uma análise por vez, pelo nome da tabela da seção 8 (`analises.ANALISES`: as leituras anuais de 2025 a 2029, a
intermediária e a final), nesta ordem:
1. a reserva confere o registro de SHA-256, o carimbo e a data da tabela (`reserva.autoriza`), antes de criar o
   cliente da SEC, de qualquer pedido e de qualquer leitura;
2. a análise ainda não foi publicada (o JSON dela nunca é sobrescrito), o registro de desvios existe (criado vazio no
   congelamento) e, na final, o JSON da intermediária existe;
3. os downloads datados do dia (`baixar.baixa`), com o cliente da SEC;
4. o cálculo pela reserva (`calculo.calcula`), com a referência de cobertura versionada; na intermediária e na final,
   com as planejadas; na final, com a fronteira e a parada guardadas no JSON da intermediária;
5. o JSON da análise e os relatórios em PT e EN, com o registro de desvios, nas pastas da confirmação
   (`relatorio.caminhos`).

O ensaio tem o comando próprio (`chiocca.confirmacao_eua.ensaio`) e é recusado aqui. Nada daqui foi rodado: os testes
usam só dados sintéticos e um cliente falso. Só agregados; nenhuma lista nem ordem de companhias por alerta.

Uso: python -m chiocca.confirmacao_eua.comando <análise>
"""

from __future__ import annotations

import argparse
import json
from collections.abc import Callable, Mapping, Sequence
from datetime import date
from pathlib import Path
from typing import Any

from chiocca.confirmacao_eua import analises, baixar, calculo, decisao, relatorio, reserva
from chiocca.confirmacao_eua.analises import Analise
from chiocca.eua import fsds, sec


def analise(nome: str) -> Analise:
    """A análise da tabela da seção 8 com esse nome; o ensaio e qualquer outro nome são recusados."""
    if nome.startswith("ensaio"):
        raise SystemExit(f"confirmação: {nome} é do ensaio, que tem o comando próprio (chiocca.confirmacao_eua.ensaio)")
    if nome not in analises.ANALISES:
        raise SystemExit(f"confirmação: {nome!r} não está na tabela da seção 8 ({', '.join(analises.ANALISES)})")
    return analises.ANALISES[nome]


def opcoes_da_analise(
    a: Analise, caminhos: Callable[[Analise], Mapping[str, Path]] = relatorio.caminhos
) -> dict[str, Any]:
    """O que a análise recebe além dos dados: as planejadas, na intermediária e na final; e, na final, a fronteira e a
    parada guardadas no JSON da intermediária, que tem de existir."""
    if a.papel == analises.DESCRICAO:
        return {}
    out: dict[str, Any] = {"planejadas": decisao.planejadas_da(a)}
    if a.papel == analises.FINAL:
        inter = caminhos(analises.ANALISES[analises.INTERMEDIARIA])["json"]
        if not inter.exists():
            raise SystemExit("confirmação: a final lê a fronteira e a parada do JSON da intermediária, que não existe")
        r1 = json.loads(inter.read_text(encoding="utf-8"))
        out["intermediaria"] = decisao.Intermediaria.de_json(r1["decisao"]["fronteira"])
        out["parou"] = r1["decisao"]["principal"]["rejeita"] is True
    return out


def executa(
    nome: str,
    hoje: date,
    cliente: Callable[[], baixar.Cliente],
    *,
    registro: Path = reserva.REGISTRO,
    referencia: Path = calculo.REFERENCIA,
    desvios: Path = relatorio.DESVIOS,
    caminhos: Callable[[Analise], Mapping[str, Path]] = relatorio.caminhos,
    manifesto: Path = reserva.MANIFESTO_DA_CONFIRMACAO,
    pasta_fsds: Path = fsds.PASTA,
    busca_dff: Callable[[str], str] = baixar.busca,
    calcula: Callable[..., dict[str, Any]] = calculo.calcula,
) -> dict[str, Any]:
    """Uma análise de verdade, na data dela, pela ordem do módulo; devolve o resultado gravado no JSON."""
    a = analise(nome)
    reserva.autoriza(a, hoje, registro)  # o registro, o carimbo e a data, antes de tudo
    c = caminhos(a)
    if c["json"].exists():
        raise SystemExit(f"confirmação: {a.nome} já foi publicada; o JSON dela nunca é sobrescrito")
    if not desvios.exists():
        raise SystemExit(f"confirmação: o registro de desvios ({desvios.name}), criado vazio no congelamento, falta")
    relatorio.confere_destinos(c.values(), ensaio=False, registro=registro)
    extra = opcoes_da_analise(a, caminhos)
    referencia_cobertura = calculo.le_referencia(referencia)
    baixar.baixa(a, hoje, cliente(), busca_dff, registro, manifesto, pasta_fsds)
    d = baixar.destinos(a, pasta_fsds)
    r = calcula(
        a,
        hoje,
        d.submissions,
        d.dff,
        pasta=pasta_fsds,
        registro=registro,
        confirmacao=manifesto,
        referencia_cobertura=referencia_cobertura,
        **extra,
    )
    c["json"].parent.mkdir(parents=True, exist_ok=True)
    c["json"].write_text(json.dumps(r, ensure_ascii=False, indent=1, allow_nan=False) + "\n", encoding="utf-8")
    relatorio.gera(c["json"], {"pt": c["pt"], "en": c["en"]}, desvios, registro)
    return r


def main(argv: Sequence[str] | None = None) -> None:
    p = argparse.ArgumentParser(prog="python -m chiocca.confirmacao_eua.comando", description=__doc__.splitlines()[0])
    p.add_argument("analise", help=f"uma análise da tabela da seção 8: {', '.join(analises.ANALISES)}")
    a = p.parse_args(argv)
    executa(a.analise, date.today(), sec.Cliente)


if __name__ == "__main__":
    main()
