"""Mudança 5: o manifesto próprio (data/mudanca5_manifesto.csv) e a regra da conferência no documento das regras."""

from __future__ import annotations

import csv
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
MANIFESTO = RAIZ / "data" / "mudanca5_manifesto.csv"
ARQUIVOS = [
    "dfp_cia_aberta_2022.zip",
    "dfp_cia_aberta_2023.zip",
    "fca_cia_aberta_2022.zip",
    "fca_cia_aberta_2023.zip",
    "cad_cia_aberta.csv",
]


def _linhas() -> list[dict[str, str]]:
    with MANIFESTO.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def test_manifesto_com_os_cinco_arquivos_de_hoje_e_o_sha_antigo_do_br03_ao_lado() -> None:
    linhas = _linhas()
    assert [r["arquivo"] for r in linhas] == ARQUIVOS
    with (RAIZ / "data" / "manifesto_brutos.csv").open(encoding="utf-8", newline="") as f:
        br03 = {r["arquivo"]: r for r in csv.DictReader(f)}
    for r in linhas:
        assert re.fullmatch(r"[0-9a-f]{64}", r["sha256"]) and int(r["bytes"]) > 0
        assert r["baixado_em_utc"].startswith("2026-12-08T")
        assert r["sha256_br03"] == br03[r["arquivo"]]["sha256"] != r["sha256"]  # o BR-03 não muda
        assert r["url"] == br03[r["arquivo"]]["url"]


def test_nota_da_diferenca_so_no_nome_sem_nome_nem_cnpj_da_companhia() -> None:
    linhas = {r["arquivo"]: r for r in _linhas()}
    for ano in (2022, 2023):
        nota = linhas[f"dfp_cia_aberta_{ano}.zip"]["nota"]
        assert "DENOM_CIA" in nota and "1 versão de 1 companhia" in nota and "114 linhas" in nota
        assert "mesmo CNPJ e o mesmo CD_CVM" in nota and "decisão de Roberto de 08/12/2026" in nota
    texto = MANIFESTO.read_text(encoding="utf-8")
    assert not re.search(r"\b\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}\b|\b\d{14}\b", texto)  # nenhum CNPJ


def test_regra_da_conferencia_nas_regras_da_mudanca_5_pt_e_en() -> None:
    pt = (RAIZ / "docs" / "mapa-do-dinheiro-regras.md").read_text(encoding="utf-8")
    en = (RAIZ / "docs" / "en" / "money-map-rules.md").read_text(encoding="utf-8")
    assert "uma diferença só em colunas de cadastro (`DENOM_CIA`, o nome da companhia)" in pt
    assert "qualquer diferença em conta, descrição, valor, escala, versão, data de entrega, CNPJ ou `CD_CVM`" in pt
    assert "a difference only in registry columns (`DENOM_CIA`, the company name)" in en
    assert "any difference in account, description, value, scale, version, delivery date, CNPJ or `CD_CVM`" in en
    assert "Descritivo, não é alerta nem acusação." in pt and "Descriptive, not an alert nor an accusation." in en
    assert "fraud" not in pt.lower() + en.lower()
