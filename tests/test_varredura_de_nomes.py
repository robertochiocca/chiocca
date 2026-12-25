"""A varredura de nomes e contatos de pessoas físicas (decisão de Roberto de 21/12/2026, item 2a), com dados sintéticos:
as colunas de pessoa (só as linhas de pessoa física nas colunas mistas), os detectores de texto livre, o lacre (o zip
de exercício lacrado e os da DFP e do ITR de 2024 em diante não são abertos; o FCA de 2024, só até 31/12/2024), o nome
de pessoa que também está num nome de companhia (fora do detector) e, sobretudo, que nenhum nome, CPF, e-mail ou
telefone sai no JSON ou nos documentos. Todos os nomes daqui são inventados."""

from __future__ import annotations

import hashlib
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
    rotulos |= set(d["commits"]) | {"branch", "tag"} | {r["tag"] for r in d["releases"]}  # os lugares e as releases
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
            or re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}|\d{4}-\d{2}-\d{2}", s)
            or re.fullmatch(r"[A-Za-z0-9_]+", s)  # tabela ou coluna de texto livre
            or "/" in s
            or "." in s  # caminho de arquivo
        ), s


def test_os_documentos_saem_do_json() -> None:
    d = vn.le()
    for lang, caminho in vn.DOCS.items():
        assert (vn.RAIZ / caminho).read_text(encoding="utf-8") == vn.documento(d, lang)


@pytest.mark.skipif(shutil.which("git") is None, reason="sem git")
def test_os_lugares_saem_do_remoto_branches_e_tags(tmp_path: Path) -> None:
    """A lista do que varrer sai do remoto: todos os branches e todas as tags (a anotada aponta para o commit)."""
    origem, clone = tmp_path / "origem", tmp_path / "clone"
    origem.mkdir()
    _git(origem, "init", "-q", "-b", "main")
    (origem / "a.txt").write_text("a\n", encoding="utf-8")
    _git(origem, "add", ".")
    _git(origem, "commit", "-q", "-m", "a")
    _git(origem, "branch", "outro")
    _git(origem, "tag", "leve")
    _git(origem, "tag", "-a", "anotada", "-m", "x")
    _git(tmp_path, "clone", "-q", str(origem), str(clone))
    refs = vn.refs_do_remoto(clone)
    commit = _git(origem, "rev-parse", "HEAD").strip()
    assert refs == {"main": ("branch", commit), "outro": ("branch", commit), "tags/anotada": ("tag", commit),
                    "tags/leve": ("tag", commit)}  # fmt: skip
    h = vn.historico_dos_lugares(clone, {loc: sha for loc, (_, sha) in refs.items()}, {"outro": [3]})
    assert h["outro"] == {"no_historico_do_main": True, "prs": [3]} and h["tags/leve"]["prs"] == []


@pytest.mark.skipif(shutil.which("git") is None, reason="sem git")
def test_aproveita_a_varredura_anterior_e_refaz_o_que_a_regra_libera(tmp_path: Path) -> None:
    """O lugar já varrido fica como estava, salvo o zip que a regra corrigida do lacre libera (refeito); o lugar novo é
    varrido; o anexo da release é ligado ao arquivo de mesmo SHA-256; e quem cita o lugar com dado de pessoa aparece."""
    repo = tmp_path / "r"
    repo.mkdir()
    _git(repo, "init", "-q", "-b", "claude/zen-ride-miwbut")
    indice = ("CNPJ_CIA;DT_REFER;VERSAO;DENOM_CIA;CD_CVM;CATEG_DOC;ID_DOC;DT_RECEB;LINK_DOC\n"
              "x;2024-01-01;1;ACME;1;FCA;10;2024-05-01;l\n")  # fmt: skip
    dri = ("CNPJ_Companhia;Data_Referencia;Versao;ID_Documento;Responsavel;CPF_Responsavel\n"
           f"x;2024-01-01;1;10;{NOME};{CPF}\n")  # fmt: skip
    (repo / "fca_cia_aberta_2024.zip").write_bytes(
        _zip({"fca_cia_aberta_2024.csv": indice, "fca_cia_aberta_dri_2024.csv": dri})
    )
    _git(repo, "add", ".")
    _git(repo, "commit", "-q", "-m", "x")
    _git(repo, "checkout", "-q", "-b", "outro")
    (repo / "notas.md").write_text(f"Linha com {NOME}.\n", encoding="utf-8")
    (repo / "docs").mkdir()
    (repo / "docs" / "pre-registro.md").write_text("Os dados ficam no branch outro.\n", encoding="utf-8")
    _git(repo, "add", ".")
    _git(repo, "commit", "-q", "-m", "y")
    primeiro = _git(repo, "rev-parse", "claude/zen-ride-miwbut").strip()
    anterior = {"data": "2026-12-21", "commits": {"main": primeiro}, "nomes_conhecidos": 0, "nomes_fora": 0,
                "dados_cvm": [{"local": "main", "arquivo": "fca_cia_aberta_2024.zip", "bytes": 1,
                               "situacao": "lacrado"}],
                "textos": [{"local": "main", "arquivo": "velho.md", "unidade": "linhas", "unidades": 1, "autor": 0,
                            **dict.fromkeys(vn.SINAIS, 0), "nome_possivel": 1}],
                "resumo": {"main": {"arquivos_de_texto_com": {**dict.fromkeys(vn.SINAIS, 0), "nome_possivel": 1},
                                    "arquivos_com_o_autor": 0}}}  # fmt: skip
    notas = (repo / "notas.md").read_bytes()
    releases = [
        {
            "tag": "t1",
            "titulo": "x",
            "corpo": "Release do branch outro.",
            "anexos": [{"nome": "n.md", "bytes": len(notas), "sha256": hashlib.sha256(notas).hexdigest()}],
        }
    ]
    d = vn.varrer(repo, {"claude/zen-ride-miwbut": "claude/zen-ride-miwbut", "outro": "outro"},
                  log=lambda s: None, anterior=anterior, releases=releases)  # fmt: skip
    assert (
        d["commits"]["claude/zen-ride-miwbut"] == primeiro and [v["data"] for v in d["varreduras"]][0] == "2026-12-21"
    )
    assert d["varreduras"][-1]["lugares"] == ["outro"]
    assert d["varreduras"][-1]["refeitos"] == ["claude/zen-ride-miwbut:fca_cia_aberta_2024.zip"]
    fca = [x for x in d["dados_cvm"] if x["local"] == "claude/zen-ride-miwbut"]
    assert len(fca) == 1 and fca[0]["situacao"] == "varrido"
    assert d["resumo"]["claude/zen-ride-miwbut"]["arquivos_da_cvm_com_pessoa"] == 1
    assert d["resumo"]["claude/zen-ride-miwbut"]["arquivos_de_texto_com"]["nome_possivel"] == 1  # o anterior
    assert d["resumo"]["outro"]["arquivos_de_texto_com"]["nome_conhecido"] == 1
    assert d["releases"][0]["anexos"][0]["igual_a"] == ["outro:notas.md"]
    assert d["citacoes"]["outro"]["nome"] == ["docs/pre-registro.md", "releases/t1"]
    texto = json.dumps(d, ensure_ascii=False) + vn.documento(d, "pt") + vn.documento(d, "en")
    for proibido in (NOME, "ZULMIRA", CPF):
        assert proibido not in texto


REGISTROS = {"pt": Path("docs/auditoria/registro-de-achados.md"), "en": Path("docs/en/audit/findings-register.md")}


def _bloco_br19(lang: str) -> str:
    texto = (vn.RAIZ / REGISTROS[lang]).read_text(encoding="utf-8")
    i = texto.index("### BR-19 ·")
    return texto[i : texto.index("\n## ", i)]


@pytest.mark.parametrize("lang", ["pt", "en"])
def test_o_achado_br19_tem_os_numeros_da_varredura(lang: str) -> None:
    """O BR-19 (decisão de Roberto de 21/12/2026) com os números do JSON da varredura, sem nome, CPF nem e-mail."""
    d = json.loads((vn.RAIZ / vn.JSON).read_text(encoding="utf-8"))
    bloco = _bloco_br19(lang)
    db = [x for x in d["dados_cvm"] if x["local"] == "dados-brutos"]
    conj: dict[str, int] = {}
    for x in db:
        if x["situacao"] != "lacrado":
            k = x["arquivo"].rsplit("/", 1)[-1].split("_")[0]
            conj[k] = conj.get(k, 0) + 1
    com_nome = [x for x in d["textos"] if x["local"] == "dados-brutos" and x["nome_conhecido"]]
    enet = sum(1 for x in com_nome if x["arquivo"].startswith("cvm/enet/textos/2026-12-21/"))
    lugares: dict[str, set[str]] = {}
    for x in d["textos"]:
        if x["nome_conhecido"]:
            lugares.setdefault(x["arquivo"], set()).add(x["local"])

    def tipos(arq: str) -> tuple[int, int, int]:
        ls = lugares[arq]
        return len(ls), sum(d["tipos"][x] == "tag" for x in ls), sum(d["tipos"][x] == "branch" for x in ls)

    gab, rec = tipos("data/gabarito_casos.csv"), tipos("docs/reconhecimento.md")
    assert tipos("docs/en/reconnaissance.md") == rec
    e2d = [x for x in d["dados_cvm"] if x["local"] == "estudo-2-dados"]
    no_main = [loc for loc, h in d["historico"].items() if h["no_historico_do_main"] and loc != "main"]
    tags = [loc for loc, t in d["tipos"].items() if t == "tag"]
    n = {
        "cvm": d["resumo"]["dados-brutos"]["arquivos_da_cvm_com_pessoa"],
        "lac_db": sum(x["situacao"] == "lacrado" for x in db),
        "lac_e2d": sum(x["situacao"] == "lacrado" for x in e2d),
        "branches": sum(t == "branch" for t in d["tipos"].values()),
    }
    assert n["cvm"] == sum(conj.values()) == d["resumo"]["dados-brutos"]["arquivos_da_cvm_varridos"]
    assert d["resumo"]["estudo-2-dados"]["arquivos_da_cvm_com_pessoa"] == 2 and set(tags) <= set(no_main)
    assert {"congelamento-v2", "congelamento-v8", "estudo-1-final", "claude/new-session-jviosu"} <= set(no_main)
    anexos = sum(len(r["anexos"]) for r in d["releases"])
    if lang == "pt":
        frases = [
            f"os {n['cvm']} arquivos da CVM varridos têm coluna de pessoa preenchida ({conj['fca']} do FCA, "
            f"{conj['dfp']} da DFP, {conj['fre']} do FRE, {conj['ipe']} do IPE e {conj['cad']} do cadastro)",
            f"Mais {len(com_nome)} outros arquivos com nome conhecido: {enet} textos do relatório do auditor do ENET",
            f"Os {n['lac_db']} zips lacrados do branch",
            f"Os {n['lac_e2d']} zips lacrados",
            f"está em {gab[0]} lugares (as {gab[1]} tags e {gab[2]} branches)",
            f"em {rec[0]} ({rec[1]} tags e {rec[2]} branches)",
            f"em todos os {n['branches']} branches e {len(tags)} tags do repositório remoto",
            f"cada uma das {len(d['releases'])} releases",
            f"Os {anexos} anexos",
            "**Gravidade: ALTA (decisão de Roberto de 21/12/2026).**",
            "o histórico dos branches, as tags, as releases e os PRs continuam com os nomes, porque reescrever "
            "é proibido",
        ]
    else:
        frases = [
            f"the {n['cvm']} scanned CVM files have a filled person column ({conj['fca']} FCA, {conj['dfp']} DFP, "
            f"{conj['fre']} FRE, {conj['ipe']} IPE and {conj['cad']} registry files)",
            f"Plus {len(com_nome)} other files with a known name: {enet} texts of ENET auditor reports",
            f"The branch's {n['lac_db']} sealed zips",
            f"The {n['lac_e2d']} sealed zips",
            f"is in {gab[0]} places (the {gab[1]} tags and {gab[2]} branches)",
            f"in {rec[0]} ({rec[1]} tags and {rec[2]} branches)",
            f"over all {n['branches']} branches and {len(tags)} tags of the remote repository",
            f"each of the {len(d['releases'])} releases",
            f"The {anexos} attachments",
            "**Severity: HIGH (Roberto's decision of 2026-12-21).**",
            "the history of the branches, the tags, the releases and the PRs keep the names, because rewriting "
            "is forbidden",
        ]
    for f in frases:
        assert f in bloco, f
    assert not re.search(r"\d{3}\.\d{3}\.\d{3}-\d{2}|@", bloco)


def test_o_historico_novo_do_dados_brutos_deu_zero() -> None:
    """A varredura que rodou nos commits novos antes do envio (exceção de Roberto de 25/12/2026): nenhuma coluna de
    pessoa, nenhum nome conhecido, CPF, e-mail nem telefone, nos arquivos e nas mensagens."""
    hn = vn.le()["historico_novo"]
    reescrita = json.loads((vn.RAIZ / "docs/auditoria/inventario_dados_brutos.json").read_text(encoding="utf-8"))[
        "dados_brutos"
    ]["reescrita"]
    campos = ("antigo", "novo", "arquivos_antes", "arquivos_depois")
    assert [{k: c[k] for k in campos} for c in hn["commits"]] == reescrita["commits"]
    assert hn["originais_fora"] == reescrita["originais_fora"] and hn["data"] == reescrita["data"]
    assert hn["nomes_conhecidos"] == vn.le()["varreduras"][-1]["nomes_conhecidos"]
    for c in hn["commits"]:
        assert c["arquivos_da_cvm_com_pessoa"] == 0 == c["sinais_na_mensagem"], c["novo"]
        assert not [k for k in ("nome_conhecido", "cpf", "email", "telefone") if c["arquivos_de_texto_com"][k]]


@pytest.mark.parametrize("lang", ["pt", "en"])
def test_a_tabela_do_commit_antigo_para_o_novo_esta_no_br19(lang: str) -> None:
    hn = vn.le()["historico_novo"]
    bloco = _bloco_br19(lang)
    linhas = [
        f"| `{c['antigo'][:7]}` | `{c['novo'][:7]}` | {c['arquivos_antes']} | {c['arquivos_depois']} |"
        for c in hn["commits"]
    ]
    achadas = [x.strip() for x in bloco.splitlines() if re.match(r"\s*\| `[0-9a-f]{7}` \|", x)]
    assert achadas == linhas
    # um commit antigo citado em qualquer outro lugar do registro diz que é o de antes da reescrita
    texto = (vn.RAIZ / REGISTROS[lang]).read_text(encoding="utf-8")
    antes = {"pt": "antes da reescrita", "en": "before the rewrite"}[lang]
    for linha in texto.splitlines():
        if linha.strip() in linhas:
            continue
        citados = [c["antigo"][:7] for c in hn["commits"] if f"`{c['antigo'][:7]}`" in linha]
        assert not citados or antes in linha, (lang, citados)
