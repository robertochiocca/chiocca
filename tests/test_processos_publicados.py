"""A tabela dos processos publicados pela CVM (decisão de Roberto de 25/12/2026, item 8c): em branco, para Roberto
preencher. O agente não escolhe nem escreve linha. Aqui, só o cabeçalho, o guia dos campos e a conferência do formato do
que Roberto escrever: as datas, o recurso e o cargo no lugar do nome."""

from __future__ import annotations

import csv
import re
from collections.abc import Mapping
from datetime import date
from pathlib import Path

import pytest

from chiocca.base import RAIZ

TABELA = RAIZ / "data" / "processos_publicados.csv"
CAMPOS = ["cd_cvm", "processo", "cargo_condenado", "assunto", "data_julgamento", "recurso", "data_conferencia", "fonte"]
PEDIDOS = {"cargo_condenado", "assunto", "data_julgamento", "recurso", "data_conferencia"}  # os cinco do pedido
RECURSOS = {"sem_recurso", "em_recurso", "mantida", "reformada", "nao_se_aplica"}
CARGOS = ("acionista", "administrador", "auditor", "companhia", "conselheir", "contador", "controlador", "diretor",
          "ex-", "firma", "gerente", "membro", "ninguém", "presidente", "superintendente", "vice-")  # fmt: skip
MAIUSCULAS = {"Administração", "Auditoria", "Comitê", "Conselho", "Fiscal", "Investidores", "Relações", "RI"}


def problemas(linha: Mapping[str, str]) -> list[str]:
    """O que está fora do formato numa linha preenchida."""
    out = []
    if not re.fullmatch(r"\d{1,6}", linha["cd_cvm"]):
        out.append("cd_cvm")
    if not re.search(r"\d", linha["processo"]):
        out.append("processo")
    for cargo in (c.strip() for c in linha["cargo_condenado"].split(";")):
        nomes = {p for p in re.findall(r"\b[A-ZÀ-Ú]\w+", cargo)} - MAIUSCULAS
        if not cargo.startswith(CARGOS) or nomes:
            out.append("cargo_condenado")
    if not linha["assunto"].strip():
        out.append("assunto")
    if linha["recurso"] not in RECURSOS:
        out.append("recurso")
    datas = {}
    for campo in ("data_julgamento", "data_conferencia"):
        try:
            datas[campo] = date.fromisoformat(linha[campo])
        except ValueError:
            if linha[campo] or campo == "data_conferencia":
                out.append(campo)
    if len(datas) == 2 and datas["data_julgamento"] > datas["data_conferencia"]:
        out.append("data_conferencia")
    if linha["fonte"] and not linha["fonte"].startswith("https://"):
        out.append("fonte")
    return out


def _linhas(caminho: Path) -> tuple[list[str], list[dict[str, str]]]:
    with caminho.open(encoding="utf-8", newline="") as f:
        leitor = csv.DictReader(f)
        linhas = list(leitor)
        return list(leitor.fieldnames or []), linhas


def test_a_tabela_tem_os_campos_pedidos_e_o_que_esta_preenchido_esta_no_formato() -> None:
    campos, linhas = _linhas(TABELA)
    assert campos == CAMPOS and PEDIDOS < set(campos)
    ruins = {i: p for i, x in enumerate(linhas, start=2) if (p := problemas(x))}
    assert not ruins, f"fora do formato (linha do arquivo: campos): {ruins}"


CERTA = {
    "cd_cvm": "99999", "processo": "RJ0000/00000", "cargo_condenado": "diretor financeiro; membro do Conselho Fiscal",
    "assunto": "demonstrações financeiras", "data_julgamento": "2020-02-03", "recurso": "em_recurso",
    "data_conferencia": "2027-01-04", "fonte": "https://www.gov.br/cvm/",
}  # fmt: skip


@pytest.mark.parametrize(
    ("troca", "esperado"),
    [
        ({}, []),
        ({"cargo_condenado": "ninguém", "data_julgamento": "", "recurso": "nao_se_aplica", "fonte": ""}, []),
        ({"cargo_condenado": "Fulano Inventado"}, ["cargo_condenado"]),
        ({"cargo_condenado": "diretor Fulano Inventado"}, ["cargo_condenado"]),
        ({"recurso": "recorreu"}, ["recurso"]),
        ({"data_julgamento": "03/02/2020"}, ["data_julgamento"]),
        ({"data_conferencia": ""}, ["data_conferencia"]),
        ({"data_conferencia": "2020-01-01"}, ["data_conferencia"]),
        ({"cd_cvm": "", "processo": "", "assunto": " "}, ["cd_cvm", "processo", "assunto"]),
    ],
)
def test_a_conferencia_acusa_o_que_esta_fora_do_formato(troca: dict[str, str], esperado: list[str]) -> None:
    assert problemas(CERTA | troca) == esperado


@pytest.mark.parametrize("doc", ["docs/contratos.md", "docs/en/contracts.md"])
def test_o_guia_dos_campos_diz_quem_preenche(doc: str) -> None:
    texto = (RAIZ / doc).read_text(encoding="utf-8").split("### ProcessoPublicado", 1)[1].split("\n## ", 1)[0]
    for campo in CAMPOS:
        assert f"| `{campo}` |" in texto, campo
    for valor in RECURSOS:
        assert f"`{valor}`" in texto, valor
    frases = ("o agente não escreve nenhuma", "Nunca o nome") if "/en/" not in doc else ("the agent writes none",
                                                                                       "Never the name")  # fmt: skip
    for frase in frases:
        assert frase in texto, frase


def test_nada_no_produto_le_a_tabela_ainda() -> None:
    fontes = [*(RAIZ / "chiocca").rglob("*.py"), *(RAIZ / "web" / "lib").rglob("*.ts"), *(RAIZ / "web").glob("*.mjs")]
    assert not [p.name for p in fontes if "processos_publicados" in p.read_text(encoding="utf-8")]
