"""O código congelado do estudo 2 (a lista e a avaliação secundária do v1 e o braço do v2) não lê nenhuma coluna de
pessoa do cadastro de companhias abertas (BR-19; rascunho da emenda ao pré-registro do estudo 2, item 6 da resposta de
Roberto ao relatório de 21/12/2026, à noite). Do cadastro, ele usa só `CD_CVM`, `SIT` e `SETOR_ATIV`, e o SHA-256 do
arquivo inteiro, que vai para o cabeçalho da lista. Dados sintéticos; nenhum arquivo do código congelado muda."""

from __future__ import annotations

import csv
import json
import re
from datetime import date
from pathlib import Path

import pandas as pd
import pytest

from chiocca import grupos, montar_base, sem_nomes
from chiocca.cvm import Fontes

RAIZ = Path(__file__).resolve().parents[1]
REGISTROS = ("docs/estudo_2_codigo_congelado.json", "docs/motor_v2_codigo_congelado.json")
# O cabeçalho do cadastro da CVM (só os nomes das colunas, como no arquivo de 22/12/2026).
CABECALHO = (
    "CNPJ_CIA;DENOM_SOCIAL;DENOM_COMERC;DT_REG;DT_CONST;DT_CANCEL;MOTIVO_CANCEL;SIT;DT_INI_SIT;CD_CVM;SETOR_ATIV;TP_MERC;"
    "CATEG_REG;DT_INI_CATEG;SIT_EMISSOR;DT_INI_SIT_EMISSOR;CONTROLE_ACIONARIO;TP_ENDER;LOGRADOURO;COMPL;BAIRRO;MUN;UF;"
    "PAIS;CEP;DDD_TEL;TEL;DDD_FAX;FAX;EMAIL;TP_RESP;RESP;DT_INI_RESP;LOGRADOURO_RESP;COMPL_RESP;BAIRRO_RESP;MUN_RESP;"
    "UF_RESP;PAIS_RESP;CEP_RESP;DDD_TEL_RESP;TEL_RESP;DDD_FAX_RESP;FAX_RESP;EMAIL_RESP;CNPJ_AUDITOR;AUDITOR"
).split(";")
USADAS = ("CD_CVM", "SIT", "SETOR_ATIV")
# Os nomes de coluna do cadastro que aparecem no código congelado: as três usadas e o CNPJ da companhia, que o código
# lê do índice da DFP (não do cadastro).
CITADAS = {"CD_CVM", "SIT", "SETOR_ATIV", "CNPJ_CIA"}


def _congelados() -> list[str]:
    arquivos: set[str] = set()
    for registro in REGISTROS:
        for lista in json.loads((RAIZ / registro).read_text(encoding="utf-8"))["conjuntos"].values():
            arquivos |= set(lista)
    return sorted(a for a in arquivos if a.endswith(".py"))


def test_o_codigo_congelado_so_cita_do_cadastro_colunas_de_companhia() -> None:
    """Nenhuma coluna de pessoa, de contato nem de endereço do cadastro é citada em nenhum arquivo dos dois registros
    de código congelado do estudo 2."""
    rx = re.compile(r"(?<![A-Za-z0-9_])(" + "|".join(sorted(CABECALHO, key=len, reverse=True)) + r")(?![A-Za-z0-9_])")
    citadas: dict[str, set[str]] = {}
    for arquivo in _congelados():
        for m in rx.finditer((RAIZ / arquivo).read_text(encoding="utf-8")):
            citadas.setdefault(m.group(1), set()).add(arquivo)
    assert set(citadas) == CITADAS, citadas
    assert citadas["CNPJ_CIA"] == {"chiocca/cvm.py", "chiocca/montar_base.py", "chiocca/v2/estudo2/lista.py"}
    assert not set(citadas) & set(sem_nomes.REGRA["cad_cia_aberta"])


def _cad(pasta: Path, colunas: list[str], linhas: list[dict[str, str]]) -> Fontes:
    pasta.mkdir(parents=True)
    texto = ";".join(colunas) + "\r\n" + "".join(";".join(x.get(c, "") for c in colunas) + "\r\n" for x in linhas)
    (pasta / "cad_cia_aberta.csv").write_bytes(texto.encode("latin1"))
    fontes = Fontes(pasta)
    vazio = pd.DataFrame({"cd_cvm": pd.Series(dtype=str), "dt_receb": pd.Series(dtype=object)})
    fontes.fca = lambda ano: vazio  # type: ignore[method-assign,assignment]  # sem FCA: o setor vem do cadastro
    return fontes


def _uso(fontes: Fontes) -> tuple[dict[str, str], list[tuple[str | None, str]]]:
    setores = [grupos.setor(fontes, cd, 2024, date(2025, 4, 30)) for cd in ("1", "2", "3", "9")]
    return montar_base.situacao_cadastro(fontes), setores


@pytest.fixture
def linhas() -> list[dict[str, str]]:
    pessoa = {c: "PESSOA FICTICIA" for c in sem_nomes.REGRA["cad_cia_aberta"]}
    return [
        {**pessoa, "CNPJ_CIA": "00.000.001/0001-00", "DENOM_SOCIAL": "CIA A", "SIT": "ATIVO", "CD_CVM": "1",
         "SETOR_ATIV": "Energia Elétrica"},
        {**pessoa, "CNPJ_CIA": "00.000.002/0001-00", "DENOM_SOCIAL": "CIA B", "SIT": "CANCELADA", "CD_CVM": "0002",
         "SETOR_ATIV": "Bancos"},
        {**pessoa, "CNPJ_CIA": "00.000.002/0001-00", "DENOM_SOCIAL": "CIA B", "SIT": "ATIVO", "CD_CVM": "2",
         "SETOR_ATIV": "Bancos"},
        {**pessoa, "CNPJ_CIA": "00.000.003/0001-00", "DENOM_SOCIAL": "CIA C", "SIT": "SUSPENSO(A) - DECISÃO ADM",
         "CD_CVM": "3", "SETOR_ATIV": ""},
    ]  # fmt: skip


def test_o_mesmo_resultado_com_o_original_a_versao_sem_nomes_e_so_as_tres_colunas(
    tmp_path: Path, linhas: list[dict[str, str]]
) -> None:
    """A situação de cada companhia e o setor (sem FCA) saem iguais do cadastro original, da versão sem nomes (as
    colunas de pessoa vazias) e de um cadastro só com `CD_CVM`, `SIT` e `SETOR_ATIV`: se o código usasse outra coluna,
    o último daria erro."""
    original = _cad(tmp_path / "original", CABECALHO, linhas)
    bruto = (tmp_path / "original" / "cad_cia_aberta.csv").read_bytes()
    novo, relato = sem_nomes.sem_nomes("cad_cia_aberta.csv", bruto)
    assert relato and b"PESSOA" in bruto and b"PESSOA" not in novo
    (tmp_path / "sem").mkdir()
    (tmp_path / "sem" / "cad_cia_aberta.csv").write_bytes(novo)
    sem = Fontes(tmp_path / "sem")
    sem.fca = original.fca  # type: ignore[method-assign]
    tres = _cad(tmp_path / "tres", list(USADAS), linhas)
    situacao = {"1": "ATIVO", "2": "ATIVO", "3": "SUSPENSO(A) - DECISÃO ADM"}
    setores = [("Energia Elétrica", "cadastro"), ("Bancos", "cadastro"), (None, "nenhum"), (None, "nenhum")]
    assert _uso(original) == _uso(sem) == _uso(tres) == (situacao, setores)


def test_o_sha256_do_cadastro_vai_para_o_cabecalho_da_lista() -> None:
    """O SHA-256 do arquivo inteiro do cadastro entra no cabeçalho da lista do v1 e da do v2 (`# entrada:`): com a
    versão sem nomes, esse SHA-256 é outro, e o arquivo da lista também (ponto aberto do rascunho da emenda)."""
    v1 = (RAIZ / "chiocca/v2/estudo2/lista.py").read_text(encoding="utf-8")
    v2 = (RAIZ / "chiocca/v2/motor_v2/lista.py").read_text(encoding="utf-8")
    assert 'out.append(("cad_cia_aberta.csv", sha256(fontes.pasta / "cad_cia_aberta.csv")))' in v1
    assert 'buf.write(f"# entrada: {nome} {h}\\n")' in v1 and 'buf.write(f"# entrada: {nome} {h}\\n")' in v2
    assert "lista_v1.entradas(fontes, anos, lista)" in v2


@pytest.mark.parametrize(
    "caminho,frases",
    [
        ("docs/estudo-2-emenda-6-rascunho.md",
         ("**Situação: rascunho, não registrado.**", "Nada mudou", "`CD_CVM`", "`SIT`", "`SETOR_ATIV`",
          "vale a cópia privada", "ficam como estão")),
        ("docs/en/study-2-amendment-6-draft.md",
         ("**Status: draft, not registered.**", "Nothing changed", "`CD_CVM`", "`SIT`", "`SETOR_ATIV`",
          "the private copy prevails", "stay as they are")),
    ],
)  # fmt: skip
def test_o_rascunho_da_emenda_cita_os_sha256_do_manifesto_e_da_cadeia(caminho: str, frases: tuple[str, ...]) -> None:
    """Os SHA-256 do rascunho saem do manifesto do estudo 2 (o original) e da cadeia do inventário (a versão sem nomes
    e o script); o rascunho diz que nada foi registrado e quais colunas o código lê."""
    texto = (RAIZ / caminho).read_text(encoding="utf-8")
    with (RAIZ / "data/estudo_2_manifesto.csv").open(encoding="utf-8") as f:
        original = next(r["sha256"] for r in csv.DictReader(f) if r["arquivo"] == "cad_cia_aberta.csv")
    inv = json.loads((RAIZ / "docs/auditoria/inventario_dados_brutos.json").read_text(encoding="utf-8"))["sem_nomes"]
    elo = next(c for c in inv["cadeia"] if c["original"]["sha256"] == original)
    for sha in (original, elo["sem_nomes"]["sha256"], inv["script"]["sha256"]):
        assert f"`{sha}`" in texto
    assert elo["original"]["privado"] in texto and elo["sem_nomes"]["caminho"] in texto
    for frase in frases:
        assert frase in texto, frase
