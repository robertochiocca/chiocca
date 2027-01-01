"""A confirmação dos EUA inteira, com dados inventados: o comando de cada análise, com a reserva, os downloads, o
cálculo e os relatórios de verdade, na data da tabela. Só são trocados o cliente da SEC e o relógio, por falsos; os
caminhos, por pastas temporárias; e as empresa-anos planejadas, por um número do tamanho da amostra inventada.

Serve para a decisão de Roberto de 31/12/2026: o registro congela, do laboratório, só o que faz a conta. Este teste
mede quais arquivos do laboratório rodam, e falha se outro entrar. Nenhum dado real é lido, e nada sai para a rede."""

from __future__ import annotations

import csv
import json
import zipfile
from collections.abc import Iterator
from datetime import date, datetime, timedelta, tzinfo
from functools import partial
from pathlib import Path
from typing import Any

import numpy as np
import pytest

from chiocca.confirmacao_eua import analises as an
from chiocca.confirmacao_eua import baixar, calculo, comando, decisao, registro, relatorio
from chiocca.eua import estudo, fsds, itens, mapa
from tests import fixtures_confirmacao_eua
from tests.fixtures_dois_bracos import o_que_roda_do_laboratorio
from tests.test_laboratorio_reserva import _sha

COMPANHIAS = 60
SETORES = ("2834", "3571", "7372", "5812", "4911", "6020")  # a última é financeira e fica fora
# saldo (qtrs 0) e fluxo (qtrs 4) de cada conta, como fração do ativo
SALDO = {"Assets": 1.0, "AssetsCurrent": 0.5, "AccountsReceivableNetCurrent": 0.15,
         "PropertyPlantAndEquipmentNet": 0.3, "LiabilitiesCurrent": 0.25, "StockholdersEquity": 0.45,
         "LongTermDebtNoncurrent": 0.2, "DebtCurrent": 0.05, "Liabilities": 0.55, "AccountsPayableCurrent": 0.1,
         "RetainedEarningsAccumulatedDeficit": 0.2}  # fmt: skip
FLUXO = {"Revenues": 1.1, "CostOfRevenue": 0.7, "SellingGeneralAndAdministrativeExpense": 0.2, "NetIncomeLoss": 0.06,
         "NetCashProvidedByUsedInOperatingActivities": 0.08, "DepreciationDepletionAndAmortization": 0.04,
         "InterestExpense": 0.015, "OperatingIncomeLoss": 0.1}  # fmt: skip
NO_LUGAR = {  # em parte das companhias, a conta do mapa falta, e a variante (d) a completa por estas
    "LongTermDebtNoncurrent": {"DebtInstrumentCarryingAmount": ("0", 0.25), "LongTermDebtCurrent": ("0", 0.05)},
    "SellingGeneralAndAdministrativeExpense": {"GeneralAndAdministrativeExpense": ("4", 0.12),
                                               "SellingAndMarketingExpense": ("4", 0.08)},
}  # fmt: skip


def _zip(caminho: Path, sub: list[tuple], num: list[tuple], pre: list[tuple]) -> Path:
    partes = (("sub.txt", estudo.COLUNAS_SUB, sub), ("num.txt", mapa.COLUNAS_NUM, num),
              ("pre.txt", mapa.COLUNAS_PRE, pre))  # fmt: skip
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(caminho, "w") as z:
        for nome, colunas, linhas in partes:
            z.writestr(nome, "\n".join("\t".join(map(str, x)) for x in [colunas, *linhas]) + "\n")
    return caminho


def _contas(rng: np.random.Generator, k: int) -> dict[str, tuple[str, float]]:
    """As contas de um 10-K numa data: a fração de cada uma do ativo, com um sorteio de mais ou menos 25%."""
    contas = {t: ("0", v) for t, v in SALDO.items()} | {t: ("4", v) for t, v in FLUXO.items()}
    for n, (falta, outras) in enumerate(NO_LUGAR.items()):
        if k % 9 == n:
            del contas[falta]
            contas |= outras
    return {t: (q, round(1e8 * (1 + k % 7) * v * float(rng.uniform(0.75, 1.25)))) for t, (q, v) in contas.items()}


class SecFalsa:
    """O cliente da SEC: devolve os arquivos inventados, pelo endereço que o código pede."""

    def __init__(self) -> None:
        self.rng = np.random.default_rng(31122026)
        self.dia = ""
        self.por_trimestre: dict[str, tuple[list[tuple], list[tuple], list[tuple]]] = {}
        self.entregas: dict[int, list[tuple[str, str, str]]] = {1000 + k: [] for k in range(COMPANHIAS)}
        for ano in an.EXERCICIOS:
            for k in range(COMPANHIAS):
                self._dez_k(k, ano)

    def _dez_k(self, k: int, ano: int) -> None:
        cik, fim, antes = 1000 + k, f"{ano}1231", f"{ano - 1}1231"
        entregas = [(f"{cik}-{ano}", "10-K", f"{ano + 1}0301", f"{ano + 1}q1")]
        if k % 20 == 3:
            entregas.append((f"{cik}-{ano}-a", "10-K/A", f"{ano + 1}0410", f"{ano + 1}q2"))
        for adsh, form, entregue, trimestre in entregas:
            sub, num, pre = self.por_trimestre.setdefault(trimestre, ([], [], []))
            sub.append((adsh, cik, SETORES[k % len(SETORES)], form, fim, entregue))
            for data in (fim, antes):
                for tag, (qtrs, valor) in _contas(self.rng, k).items():
                    if form == "10-K" or tag in ("Assets", "Revenues"):  # a emenda parcial traz só duas contas
                        num.append((adsh, tag, "us-gaap/2025", data, qtrs, "USD", "", "", valor))
            tags = dict.fromkeys(x[1] for x in num if x[0] == adsh)
            pre += [(adsh, "2", i, "BS", "0", "H", t, "us-gaap/2025", t, "0") for i, t in enumerate(tags)]
        datas = self.entregas[cik]
        datas.append((f"{ano + 1}-03-01", "10-K", ""))
        if self.rng.random() < 0.15:  # um 8-K com o item 4.02 dentro da janela
            datas.append((f"{ano + 1}-06-15", "8-K", "4.02"))

    def baixar(self, url: str, destino: Path) -> dict[str, Any]:
        destino.parent.mkdir(parents=True, exist_ok=True)
        if url == itens.URL:
            with zipfile.ZipFile(destino, "w") as z:
                for cik, todas in self.entregas.items():
                    ate = [x for x in todas if x[0] <= self.dia]
                    recentes = {"accessionNumber": [f"{cik}-{i}" for i in range(len(ate))],
                                "filingDate": [x[0] for x in ate], "form": [x[1] for x in ate],
                                "items": [x[2] for x in ate]}  # fmt: skip
                    z.writestr(f"CIK{cik:010d}.json", json.dumps({"cik": cik, "filings": {"recent": recentes}}))
        else:
            _zip(destino, *self.por_trimestre.get(destino.stem, ([], [], [])))
        return {"arquivo": destino.name, "url": url, "bytes": destino.stat().st_size, "sha256": _sha(destino),
                "baixado_em_utc": f"{self.dia}T13:00:00Z"}  # fmt: skip


class Relogio(datetime):
    """O relógio dos downloads, parado no dia da análise."""

    dia = date.min

    @classmethod
    def now(cls, tz: tzinfo | None = None) -> datetime:  # type: ignore[override]
        return datetime(cls.dia.year, cls.dia.month, cls.dia.day, 13, tzinfo=tz)


def _dff(_: str) -> str:
    dias = [date(2024, 1, 1) + timedelta(days=n) for n in range(365 * 6 + 2)]
    return "observation_date,DFF\n" + "".join(f"{d},4.00\n" for d in dias)


def _do_estudo(pasta: Path, manifesto: Path) -> None:
    """Os 68 trimestres do estudo, vazios: a trava confere o SHA-256 de cada um antes de cada análise."""
    with manifesto.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["arquivo", "url", "bytes", "sha256", "baixado_em_utc"])
        for t in fsds.TRIMESTRES:
            w.writerow([f"fsds/{t}.zip", "u", "1", _sha(_zip(pasta / f"{t}.zip", [], [], [])), "2026-11-29T00:00:00Z"])


@pytest.fixture(scope="module")
def rodada(tmp_path_factory: pytest.TempPathFactory) -> Iterator[tuple[dict[str, dict[str, Any]], set[str]]]:
    """A leitura de 2025, a intermediária e a final, cada uma na data dela: os resultados e os arquivos do laboratório
    que rodaram."""
    raiz = tmp_path_factory.mktemp("confirmacao")
    sec_falsa, pasta = SecFalsa(), raiz / "eua" / "fsds"
    _do_estudo(pasta, raiz / "manifesto_do_estudo.csv")
    congelado = fixtures_confirmacao_eua.congela(raiz)
    referencia = raiz / "referencia.json"
    referencia.write_text(json.dumps({"media": {"fornecedores": 0.9, "ativo_total": 0.95}}), encoding="utf-8")
    pastas = {"pt": raiz / "docs", "en": raiz / "docs" / "en"}
    desvios = raiz / "docs" / "desvios.json"
    desvios.parent.mkdir()
    desvios.write_text("[]\n", encoding="utf-8")
    resultados = {}
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(relatorio, "PASTAS", pastas)
        mp.setattr(baixar, "datetime", Relogio)
        mp.setattr(decisao, "planejadas_da", lambda a: COMPANHIAS * len(an.EXERCICIOS) * 5 // 6)
        with o_que_roda_do_laboratorio() as rodaram:
            for nome in ("leitura_2025", "intermediaria", "final"):
                hoje = an.ANALISES[nome].data_do_calculo
                sec_falsa.dia, Relogio.dia = hoje.isoformat(), hoje
                resultados[nome] = comando.executa(
                    nome,
                    hoje,
                    lambda: sec_falsa,
                    registro=congelado,
                    referencia=referencia,
                    desvios=desvios,
                    manifesto=raiz / "manifesto_da_confirmacao.csv",
                    pasta_fsds=pasta,
                    busca_dff=_dff,
                    calcula=partial(calculo.calcula, manifesto=raiz / "manifesto_do_estudo.csv", reamostragens=60),
                )
    yield resultados, rodaram


def test_a_conta_inteira_sai_com_dados_inventados(rodada: tuple[dict[str, dict[str, Any]], set[str]]) -> None:
    """Cada parte da conta que usa o laboratório dá um número: sem isso, a medida dos arquivos não valeria."""
    r, _ = rodada
    final = r["final"]
    assert all(r[a]["principal"]["z"] is not None for a in r)
    assert r["intermediaria"]["decisao"]["fronteira"]["c1"] > 1.64485  # a fronteira de Lan-DeMets
    assert final["decisao"]["principal"]["fronteira"] is not None
    assert final["secundarias"]["C1"]["z"] is not None and final["secundarias"]["R2a"]["z"] is not None
    assert final["decisao"]["secundarias"]["C1"]["regra"] == "holm"
    assert final["descricoes"]["v1_nos_decis_do_z2"]["dr"] is not None
    assert final["descricoes"]["variante_d"]["dr"] is not None
    assert final["emenda_parcial"]["total"]["versao_usada_e_emenda"] > 0


def test_da_conta_do_laboratorio_so_rodam_os_arquivos_congelados(
    rodada: tuple[dict[str, dict[str, Any]], set[str]],
) -> None:
    """Se outro arquivo do laboratório entrar na conta, ou se um dos congelados sair dela, a lista tem de mudar."""
    _, rodaram = rodada
    assert rodaram == set(registro.DA_CONTA)
