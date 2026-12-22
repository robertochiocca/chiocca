"""A varredura de nomes e contatos de pessoas físicas (decisão de Roberto de 21/12/2026, item 2a), com dados sintéticos:
as colunas de pessoa (só as linhas de pessoa física nas colunas mistas), os detectores de texto livre, o lacre (o zip
de exercício lacrado e os da DFP e do ITR de 2024 em diante não são abertos; o FCA de 2024, só até 31/12/2024), o nome
de pessoa que também está num nome de companhia (fora do detector) e, sobretudo, que nenhum nome, CPF, e-mail ou
telefone sai no JSON ou nos documentos. Todos os nomes daqui são inventados."""

from __future__ import annotations

import io
import json
import os
import re
import shutil
import subprocess
import zipfile
from pathlib import Path

import pandas as pd
import pytest

from chiocca import varredura_de_nomes as vn

NOME = "ZULMIRA QUENTAL VASCONCELOS"  # inventado
NOME_PJ = "ACME PARTICIPACOES SA"
FUNDADOR = "TEODORICO BRAGANCA LIMA"  # inventado, também no nome de uma companhia inventada
CPF = "123.456.789-09"
EMAIL = "zulmira@exemplo.invalid"


def test_mascara_pf_nas_colunas_mistas() -> None:
    df = pd.DataFrame({"Tipo_Pessoa": ["PF", "PJ", "", "", ""], "Parte": ["a", "b", "c", "d", ""],
                       "Doc": ["", "", "12345678909", "", "12345678909"]})  # fmt: skip
    pf, ind = vn.mascara_pf(df, vn.Regra("Parte", "nome", "Tipo_Pessoa", "Doc"))
    assert list(pf) == [True, False, True, False, False]  # a última está vazia
    assert list(ind) == [False, False, False, True, False]
    pf, ind = vn.mascara_pf(df, vn.Regra("Parte", "nome"))
    assert list(pf) == [True, True, True, True, False] and not ind.any()


def test_colunas_de_pessoa_do_fre_e_do_cadastro() -> None:
    df = pd.DataFrame({"Acionista": [NOME, NOME_PJ], "CPF_CNPJ_Acionista": ["12345678909", "12345678000190"],
                       "Tipo_Pessoa_Acionista": ["PF", "PJ"], "Acionista_Relacionado": ["", ""],
                       "CPF_CNPJ_Acionista_Relacionado": ["", ""],
                       "Tipo_Pessoa_Acionista_Relacionado": ["", ""], "Representante_Legal": ["", FUNDADOR],
                       "CPF_CNPJ_Representante_legal": ["", "12345678909"],
                       "Tipo_Pessoa_Representante_Legal": ["", "PF"]})  # fmt: skip
    c = {x["coluna"]: x for x in vn.colunas_de_pessoa("fre_cia_aberta_posicao_acionaria", df)}
    assert c["Acionista"] == {"coluna": "Acionista", "tipo": "nome", "linhas": 1, "indeterminadas": 0}
    assert c["CPF_CNPJ_Acionista"]["linhas"] == 1 and c["Acionista_Relacionado"]["linhas"] == 0
    assert c["Representante_Legal"]["linhas"] == 1 and c["CPF_CNPJ_Representante_legal"]["linhas"] == 1
    cad = pd.DataFrame({"RESP": [NOME, ""], "EMAIL_RESP": [EMAIL, ""], "AUDITOR": ["FIRMA X", NOME],
                        "CNPJ_AUDITOR": ["12345678000190", "12345678909"]})  # fmt: skip
    c = {x["coluna"]: x["linhas"] for x in vn.colunas_de_pessoa("cad_cia_aberta", cad)}
    assert c == {"RESP": 1, "EMAIL_RESP": 1, "AUDITOR": 1, "CNPJ_AUDITOR": 1}


def test_nomes_conhecidos_sem_companhias_nem_o_autor() -> None:
    assert vn.chave_de_nome(NOME) == ("ZULMIRA", "QUENTAL", "VASCONCELOS")
    assert vn.chave_de_nome("Zulmira") is None  # uma palavra só
    assert vn.chave_de_nome(NOME_PJ) is None and vn.chave_de_nome("FUNDO DE INVESTIMENTO ALFA") is None
    nomes = vn.Nomes([vn.chave_de_nome(NOME) or (), ("ROBERTO", "CHIOCCA")])
    assert len(nomes) == 1  # o autor do projeto não entra
    assert nomes.acha(vn.normaliza(f"Relatório assinado por Zulmira Quental Vasconcelos, sócia. {NOME}")) == 2
    assert nomes.acha(vn.normaliza("Zulmira Quental, sem o último nome")) == 0


def test_nome_dentro_de_nome_de_companhia_ou_de_cargo_fica_fora() -> None:
    corpus = vn.NaoPessoa()
    corpus.add(f"{FUNDADOR} Participações S.A.")
    corpus.add("Diretor de Relações com Investidores")
    assert ("TEODORICO", "BRAGANCA", "LIMA") in corpus and ("BRAGANCA", "LIMA") in corpus
    assert vn.chave_de_nome(NOME) not in corpus
    assert vn.chave_de_nome("Diretor de Relações com Investidores") is None  # cargo não é nome


def test_a_regra_do_lacre_corrigida_em_21_12_2026() -> None:
    """DFP e ITR de 2024 em diante e FCA, FRE e IPE de 2025 em diante nunca são abertos; FCA, FRE e IPE de 2024, sim
    (só com as linhas entregues até 31/12/2024)."""
    for nome in ("dfp_cia_aberta_2024.zip", "itr_cia_aberta_2024.zip", "itr_cia_aberta_2025.zip",
                 "fca_cia_aberta_2025.zip", "fre_cia_aberta_2025.zip", "ipe_cia_aberta_2026.zip"):  # fmt: skip
        with pytest.raises(vn.tabelas_cvm.ArquivoLacrado):
            list(vn.tabelas_da_cvm(nome, b"nao abrir"))  # recusado antes de abrir: não chega a ler os bytes
    for nome in ("fca_cia_aberta_2024.zip", "fre_cia_aberta_2024.zip", "ipe_cia_aberta_2024.zip"):
        with pytest.raises(zipfile.BadZipFile):
            list(vn.tabelas_da_cvm(nome, b"nao abrir"))  # o de 2024 é aberto (aqui, bytes que não são zip)


def test_sinais_do_texto_livre() -> None:
    nomes = vn.Nomes([vn.chave_de_nome(NOME) or ()])
    s = vn.sinais(f"Contato: {NOME}, CPF {CPF}, {EMAIL}, (11) 91234-5678, CRC 1SP000000/O-0", nomes)
    assert s == {"nome_conhecido": 1, "nome_possivel": 1, "cpf": 1, "email": 1, "telefone": 1, "crc": 1}
    assert vn.sinais("Receita líquida de vendas 1.234.567", nomes) == dict.fromkeys(vn.SINAIS, 0)
    assert vn.sinais("Desenvolvido sob a direção de Roberto Chiocca", nomes)["nome_possivel"] == 0


def test_texto_livre_conta_linhas_e_pula_as_colunas_de_pessoa_e_de_companhia() -> None:
    nomes = vn.Nomes([vn.chave_de_nome(NOME) or ()])
    df = pd.DataFrame({"Nome_Responsavel": [NOME] * 3, "DENOM_CIA": [NOME] * 3,
                       "Descricao": [f"Eleito {NOME}", f"Eleito {NOME}", "Sem nome"]})  # fmt: skip
    out = vn.texto_livre(df, "fre_cia_aberta_responsavel", nomes, {})
    assert [x["coluna"] for x in out] == ["Descricao"] and out[0]["nome_conhecido"] == 2


def _git(pasta: Path, *args: str) -> str:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_AUTHOR_NAME="T", GIT_AUTHOR_EMAIL="t@exemplo.invalid", GIT_COMMITTER_NAME="T",
               GIT_COMMITTER_EMAIL="t@exemplo.invalid", GIT_CONFIG_NOSYSTEM="1",
               GIT_CONFIG_GLOBAL=os.devnull)  # fmt: skip
    return subprocess.run(["git", *args], cwd=pasta, check=True, capture_output=True, text=True, env=env).stdout


def _zip(membros: dict[str, str]) -> bytes:
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        for nome, texto in membros.items():
            z.writestr(nome, texto.encode("latin1"))
    return b.getvalue()


@pytest.mark.skipif(shutil.which("git") is None, reason="sem git")
def test_varredura_num_repositorio_sintetico_so_devolve_contagens(tmp_path: Path) -> None:
    repo = tmp_path / "r"
    repo.mkdir()
    _git(repo, "init", "-q", "-b", "main")
    cad = (f"CNPJ_CIA;DENOM_SOCIAL;RESP;EMAIL_RESP\n00.000.000/0001-00;ACME SA;{NOME};{EMAIL}\n"
           f"00.000.000/0002-00;{FUNDADOR} PARTICIPACOES SA;{FUNDADOR};\n")  # fmt: skip
    (repo / "cad_cia_aberta.csv").write_bytes(cad.encode("latin1"))
    indice = ("CNPJ_CIA;DT_REFER;VERSAO;DENOM_CIA;CD_CVM;CATEG_DOC;ID_DOC;DT_RECEB;LINK_DOC\n"
              "x;2015-01-01;1;ACME;1;FCA;10;2015-05-01;l\nx;2015-01-01;2;ACME;1;FCA;11;2025-05-01;l\n")  # fmt: skip
    dri = ("CNPJ_Companhia;Data_Referencia;Versao;ID_Documento;Responsavel;CPF_Responsavel\n"
           f"x;2015-01-01;1;10;{NOME};{CPF}\nx;2015-01-01;2;11;OUTRA PESSOA INVENTADA;{CPF}\n")  # fmt: skip
    (repo / "fca_cia_aberta_2015.zip").write_bytes(
        _zip({"fca_cia_aberta_2015.csv": indice, "fca_cia_aberta_dri_2015.csv": dri})
    )
    (repo / "fca_cia_aberta_2025.zip").write_bytes(b"lacrado: nunca aberto")
    (repo / "fca_cia_aberta_2024.zip").write_bytes(
        _zip({"fca_cia_aberta_2024.csv": indice.replace("2015", "2024"), "fca_cia_aberta_dri_2024.csv": dri})
    )
    (repo / "notas.md").write_text(f"Linha com {NOME}.\nLinha limpa.\nOutra com {EMAIL}.\nA {FUNDADOR} SA.\n",
                                   encoding="utf-8")  # fmt: skip
    (repo / "dados.json").write_text(json.dumps({"a": [f"trecho de {NOME}", "nada"]}), encoding="utf-8")
    _git(repo, "add", ".")
    _git(repo, "commit", "-q", "-m", "x")
    d = vn.varrer(repo, {"main": "main"}, log=lambda s: None)
    texto = json.dumps(d, ensure_ascii=False) + vn.documento(d, "pt") + vn.documento(d, "en")
    for proibido in (NOME, "Zulmira", "ZULMIRA", "QUENTAL", CPF, EMAIL, "OUTRA PESSOA", FUNDADOR, "TEODORICO"):
        assert proibido not in texto
    assert d["nomes_conhecidos"] == 1  # a versão entregue em 2025 foi descartada antes de qualquer conta
    assert d["nomes_fora"] == 1  # o nome que também está no nome de uma companhia
    por_arquivo = {x["arquivo"]: x for x in d["dados_cvm"]}
    assert por_arquivo["fca_cia_aberta_2025.zip"]["situacao"] == "lacrado"
    assert por_arquivo["fca_cia_aberta_2024.zip"]["situacao"] == "varrido"
    dri_tab = next(t for t in por_arquivo["fca_cia_aberta_2015.zip"]["tabelas"] if t["tabela"] == "fca_cia_aberta_dri")
    assert dri_tab["linhas_lidas"] == 1
    assert {c["coluna"]: c["linhas"] for c in dri_tab["colunas_de_pessoa"]} == {"Responsavel": 1, "CPF_Responsavel": 1}
    cad_tab = por_arquivo["cad_cia_aberta.csv"]["tabelas"][0]
    assert {c["coluna"]: c["linhas"] for c in cad_tab["colunas_de_pessoa"]} == {"RESP": 2, "EMAIL_RESP": 1}
    textos = {x["arquivo"]: x for x in d["textos"]}
    assert textos["notas.md"]["nome_conhecido"] == 1 and textos["notas.md"]["email"] == 1
    assert textos["dados.json"]["unidade"] == "campos de texto" and textos["dados.json"]["nome_conhecido"] == 1
    assert (
        d["resumo"]["main"]["arquivos_da_cvm_com_pessoa"] == 3 and d["resumo"]["main"]["arquivos_da_cvm_lacrados"] == 1
    )


def test_o_json_guardado_nao_tem_nome_cpf_email_nem_telefone() -> None:
    """O JSON da varredura só tem caminhos, nomes de tabela e de coluna, rótulos e números: nenhum valor de texto com
    CPF, e-mail ou telefone, e nenhum valor fora de um caminho, de um nome de tabela ou de coluna ou de um rótulo."""
    d = vn.le()
    rotulos = set(vn.SINAIS) | {"nome", "cpf", "email", "telefone", "varrido", "lacrado"} | set(vn.UNIDADES_EN)
    rotulos |= set(vn.LOCAIS)  # main, gh-pages, dados-brutos e estudo-2-dados
    colunas = {r.coluna for rs in vn.REGRAS.values() for r in rs}

    def textos(x: object) -> list[str]:
        if isinstance(x, str):
            return [x]
        if isinstance(x, dict):
            return [s for v in x.values() for s in textos(v)]
        if isinstance(x, list):
            return [s for v in x for s in textos(v)]
        return []

    for s in textos(d):
        assert not vn.EMAIL.search(s) and not vn.TELEFONE.search(s) and not re.search(r"\d{3}\.\d{3}\.\d{3}-\d{2}", s)
        assert (
            s in rotulos
            or s in colunas
            or re.fullmatch(r"[0-9a-f]{40}|\d{4}-\d{2}-\d{2}", s)
            or re.fullmatch(r"[A-Za-z0-9_]+", s)  # tabela ou coluna de texto livre
            or "/" in s
            or "." in s  # caminho de arquivo
        ), s


def test_os_documentos_saem_do_json() -> None:
    d = vn.le()
    for lang, caminho in vn.DOCS.items():
        assert (vn.RAIZ / caminho).read_text(encoding="utf-8") == vn.documento(d, lang)
