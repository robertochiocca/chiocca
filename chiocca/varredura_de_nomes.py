"""Varredura de nomes e contatos de pessoas físicas no que é público (decisão de Roberto de 21/12/2026, item 2a).

A regra: nenhum nome nem contato de pessoa física (nome, CPF, e-mail ou telefone pessoal) em nada que seja público: o
main, o site (gh-pages), o `dados-brutos` e qualquer outro branch, inclusive dentro dos arquivos brutos da CVM. Esta
varredura vem antes de qualquer mudança e diz só onde e quanto: arquivo, tabela, coluna e número de linhas. Nenhum nome,
CPF, e-mail ou telefone sai daqui: nem no JSON, nem nos documentos, nem no log.

Onde ela olha, sempre pelo Git e só para leitura, sem gravar nenhum arquivo lido:

- os arquivos versionados do main (o commit varrido), os do `gh-pages` (inclusive o texto dos PDFs gerados), os do
  `dados-brutos` e os do `estudo-2-dados`;
- nos zips da CVM (DFP, FCA, FRE e IPE), cada tabela pelo leitor versionado com o lacre (`chiocca.v2.tabelas_cvm`): o
  zip de exercício lacrado não é aberto e entra como não varrido, e as linhas entregues depois de 31/12/2024 são
  descartadas logo depois de ler, antes de qualquer conta. No índice do IPE, que não passa pelo `tabelas_cvm` (não tem
  DT_RECEB), o descarte é pela Data_Entrega, logo depois de ler. O cadastro não tem versões e é lido inteiro. A regra do
  lacre no CLAUDE.md (corrigida em 21/12/2026) está também em `NUNCA_ABERTOS`, conferida antes do leitor: os zips da DFP
  e do ITR de 2024 em diante e os do FCA, do FRE e do IPE de 2025 em diante nunca são abertos; o FCA, o FRE e o IPE de
  2024 são lidos só com as linhas entregues até 31/12/2024, como o leitor já faz.

Como ela conta:

- **colunas de pessoa** (`REGRAS`): as colunas de nome, CPF, e-mail e telefone de pessoa física de cada tabela; a linha
  conta se o campo não está vazio. Nas colunas que trazem pessoa física ou jurídica (acionista, parte relacionada,
  pessoa relacionada, auditor), só as linhas de pessoa física: tipo "PF" ou, sem tipo, documento com 11 dígitos (CPF);
  as linhas sem tipo e sem documento contam à parte, como indeterminadas;
- **texto livre** (as outras colunas com letras, menos as de nome de companhia, e os arquivos de texto, JSON e PDF):
  nome conhecido (a sequência de palavras igual ao nome completo de uma pessoa física das colunas de nome acima, com
  duas palavras ou mais, fora os que também aparecem dentro de um nome de companhia ou num valor de coluna de
  categoria, como os cargos; um piso), nome possível (o detector de nomes do leitor, `chiocca.v2.leitor.nomes`, que erra
  para o lado de marcar; um teto), CPF, e-mail, telefone e registro no CRC (a assinatura de contador ou de firma de
  auditoria). Nos arquivos, a unidade é a linha (nos JSON, o campo de texto); nas tabelas, a linha da tabela.

Os nomes das pessoas ficam só na memória, durante a varredura, para o detector de nome conhecido. O nome do autor do
projeto (Roberto Chiocca), que assina a direção do projeto por decisão dele, não conta como achado; quantas vezes ele
aparece fica à parte.

Uso: `python -I -m chiocca.varredura_de_nomes varrer` (grava `docs/auditoria/varredura_de_nomes.json`) e
`python -m chiocca.varredura_de_nomes --documentos` (regera os documentos PT e EN a partir do JSON).
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import re
import subprocess
import sys
import unicodedata
import zipfile
from collections.abc import Callable, Iterable, Iterator, Mapping
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

import pandas as pd

from chiocca.v2 import lacre, tabelas_cvm
from chiocca.v2.leitor import nomes as detector_do_leitor

RAIZ = Path(__file__).resolve().parents[1]
JSON = Path("docs/auditoria/varredura_de_nomes.json")
DOCS = {"pt": Path("docs/auditoria/varredura-de-nomes.md"), "en": Path("docs/en/audit/name-scan.md")}
LOCAIS = {"main": "HEAD", "gh-pages": "origin/gh-pages", "dados-brutos": "origin/dados-brutos",
          "estudo-2-dados": "origin/estudo-2-dados"}  # fmt: skip
DATA_MAXIMA = lacre.DATA_REFERENCIA_MAXIMA.isoformat()
AUTOR = ("ROBERTO", "CHIOCCA")
SINAIS = ("nome_conhecido", "nome_possivel", "cpf", "email", "telefone", "crc")
# A regra do lacre no CLAUDE.md (corrigida em 21/12/2026): os zips da DFP e do ITR de 2024 em diante nunca são abertos
# (salvo pelo script do estudo 2 nas datas de avaliação); os do FCA, do FRE e do IPE de 2025 em diante, nunca; os de
# 2024 só com as linhas entregues até 31/12/2024. É o que o leitor versionado já faz; aqui fica explícito, antes dele.
NUNCA_ABERTOS = {"dfp": 2024, "itr": 2024, "fca": 2025, "fre": 2025, "ipe": 2025}
MAIOR_NOME = 8  # palavras: os nomes mais longos não entram no detector
CATEGORIA_MAXIMA = 300  # valores distintos: a coluna com até tantos, numa tabela com mil linhas ou mais, é de categoria

# ----------------------------------------------------------------------------------------------------------------------
# As colunas de pessoa


@dataclass(frozen=True)
class Regra:
    """Uma coluna de pessoa física. `tipo` é nome, cpf, email ou telefone. Nas colunas que trazem pessoa física ou
    jurídica, `pf_tipo` é a coluna do tipo de pessoa ("PF"/"PJ") e `pf_documento` a do CPF ou CNPJ: a linha é de
    pessoa física com tipo "PF" ou, sem tipo, com documento de 11 dígitos."""

    coluna: str
    tipo: str
    pf_tipo: str | None = None
    pf_documento: str | None = None

    @property
    def mista(self) -> bool:
        return self.pf_tipo is not None or self.pf_documento is not None


def _pessoa(colunas: Iterable[tuple[str, str]], pf_tipo: str | None = None,
            pf_documento: str | None = None) -> tuple[Regra, ...]:  # fmt: skip
    return tuple(Regra(c, t, pf_tipo, pf_documento) for c, t in colunas)


TELEFONES = (("DDI_Telefone", "telefone"), ("DDD_Telefone", "telefone"), ("Telefone", "telefone"),
             ("DDI_Fax", "telefone"), ("DDD_Fax", "telefone"), ("Fax", "telefone"), ("Email", "email"))  # fmt: skip
REGRAS: dict[str, tuple[Regra, ...]] = {
    "cad_cia_aberta": (
        _pessoa(
            (
                ("RESP", "nome"),
                ("DDD_TEL_RESP", "telefone"),
                ("TEL_RESP", "telefone"),
                ("DDD_FAX_RESP", "telefone"),
                ("FAX_RESP", "telefone"),
                ("EMAIL_RESP", "email"),
            )
        )
        + _pessoa((("AUDITOR", "nome"), ("CNPJ_AUDITOR", "cpf")), pf_documento="CNPJ_AUDITOR")
    ),
    "fca_cia_aberta_auditor": (
        _pessoa((("Auditor", "nome"), ("CPF_CNPJ_Auditor", "cpf")), pf_documento="CPF_CNPJ_Auditor")
        + _pessoa((("Responsavel_Tecnico", "nome"), ("CPF_Responsavel_Tecnico", "cpf")))
    ),
    "fca_cia_aberta_departamento_acionistas": _pessoa((("Contato", "nome"), *TELEFONES)),
    "fca_cia_aberta_dri": _pessoa((("Responsavel", "nome"), ("CPF_Responsavel", "cpf"), *TELEFONES)),
    "fre_cia_aberta_administrador_membro_conselho_fiscal": _pessoa((("Nome", "nome"), ("CPF", "cpf"))),
    "fre_cia_aberta_membro_comite": _pessoa((("Nome", "nome"), ("CPF", "cpf"))),
    "fre_cia_aberta_auditor": _pessoa((("Auditor", "nome"), ("CPF_Auditor", "cpf")), pf_documento="CPF_Auditor"),
    "fre_cia_aberta_auditor_responsavel": _pessoa(
        (("Responsavel_Tecnico", "nome"), ("CPF_Responsavel_Tecnico", "cpf"), *TELEFONES)
    ),
    "fre_cia_aberta_posicao_acionaria": (
        _pessoa((("Acionista", "nome"), ("CPF_CNPJ_Acionista", "cpf")), "Tipo_Pessoa_Acionista", "CPF_CNPJ_Acionista")
        + _pessoa(
            (("Acionista_Relacionado", "nome"), ("CPF_CNPJ_Acionista_Relacionado", "cpf")),
            "Tipo_Pessoa_Acionista_Relacionado",
            "CPF_CNPJ_Acionista_Relacionado",
        )
        + _pessoa(
            (("Representante_Legal", "nome"), ("CPF_CNPJ_Representante_legal", "cpf")),
            "Tipo_Pessoa_Representante_Legal",
            "CPF_CNPJ_Representante_legal",
        )
    ),
    "fre_cia_aberta_relacao_familiar": _pessoa(
        (
            ("Nome_Administrador", "nome"),
            ("CPF_Administrador", "cpf"),
            ("Nome_Pessoa_Relacionada", "nome"),
            ("CPF_Pessoa_Relacionada", "cpf"),
        )
    ),
    "fre_cia_aberta_relacao_subordinacao": (
        _pessoa((("Nome_Administrador", "nome"), ("CPF_Administrador", "cpf")))
        + _pessoa(
            (("Nome_Pessoa_Relacionada", "nome"), ("Documento_Pessoa_Relacionada", "cpf")),
            "Tipo_Pessoa_Relacionada",
            "Documento_Pessoa_Relacionada",
        )
    ),
    "fre_cia_aberta_responsavel": _pessoa((("Nome_Responsavel", "nome"),)),
    "fre_cia_aberta_transacao_parte_relacionada": _pessoa(
        (("Parte_Relacionada", "nome"), ("Documento_Parte_Relacionada", "cpf")),
        "Tipo_Pessoa",
        "Documento_Parte_Relacionada",
    ),
}
# Colunas de nome de companhia, fundo ou instituição: fora do texto livre (um nome de companhia pode ter o nome de uma
# pessoa, e isso não é dado da pessoa).
COLUNAS_DE_EMPRESA = frozenset({
    "DENOM_CIA", "DENOM_SOCIAL", "DENOM_COMERC", "Nome_Companhia", "Nome_Empresarial", "Nome_Empresarial_Anterior",
    "Razao_Social", "Escriturador", "Nome_Emissor", "Nome_Emissor_Pessoa_Relacionada", "Entidade_Administradora",
    "Entidade_Administradora_Mercado", "Administradora", "Descricao_Banco_Depositario",
    "Descricao_Instituicao_Custodiante", "Sigla_Entidade_Administradora",
})  # fmt: skip


def tabela_base(nome_do_membro: str) -> str:
    """`fre_cia_aberta_auditor_2020.csv` -> `fre_cia_aberta_auditor`; `cad_cia_aberta.csv` -> `cad_cia_aberta`."""
    return re.sub(r"(_\d{4})?\.csv$", "", nome_do_membro)


def digitos(valor: str) -> str:
    return re.sub(r"\D", "", valor or "")


def mascara_pf(df: pd.DataFrame, r: Regra) -> tuple[pd.Series, pd.Series]:
    """(linhas de pessoa física, linhas indeterminadas) da coluna `r`, com o campo preenchido."""
    cheio = df[r.coluna].astype(str).str.strip() != ""
    if not r.mista:
        return cheio, pd.Series(False, index=df.index)
    tipo = df[r.pf_tipo].astype(str).str.strip().str.upper() if r.pf_tipo and r.pf_tipo in df else None
    doc = df[r.pf_documento].astype(str).map(digitos) if r.pf_documento and r.pf_documento in df else None
    sem_tipo = tipo.eq("") if tipo is not None else pd.Series(True, index=df.index)
    pf = tipo.eq("PF") if tipo is not None else pd.Series(False, index=df.index)
    if doc is not None:
        pf = pf | (sem_tipo & doc.str.len().eq(11))
        indeterminada = sem_tipo & doc.str.len().eq(0)
    else:
        indeterminada = sem_tipo
    return cheio & pf, cheio & indeterminada & ~pf


def colunas_de_pessoa(base: str, df: pd.DataFrame) -> list[dict[str, Any]]:
    """Linhas com o campo de pessoa física preenchido, coluna por coluna (só contagens)."""
    out = []
    for r in REGRAS.get(base, ()):
        if r.coluna not in df:
            continue
        pf, indeterminada = mascara_pf(df, r)
        item: dict[str, Any] = {"coluna": r.coluna, "tipo": r.tipo, "linhas": int(pf.sum())}
        if r.mista:
            item["indeterminadas"] = int(indeterminada.sum())
        out.append(item)
    return out


# ----------------------------------------------------------------------------------------------------------------------
# Os detectores de texto livre


def normaliza(texto: str) -> list[str]:
    """As palavras do texto, em maiúsculas e sem acento, sem pontuação."""
    t = unicodedata.normalize("NFKD", texto)
    t = "".join(c for c in t if not unicodedata.combining(c)).upper()
    return re.findall(r"[A-Z]+", t)


CONECTORES = frozenset({"DE", "DA", "DO", "DAS", "DOS", "E", "D"})
# Palavras que não são de nome de pessoa: o "nome" com alguma delas fica fora da lista de nomes conhecidos.
NAO_PESSOA = frozenset("""
SA LTDA LIMITADA PARTICIPACOES PARTICIPACAO HOLDING HOLDINGS INC LLC LTD LIMITED CORP CORPORATION GMBH BV NV PLC
EIRELI CIA COMPANHIA FUNDO FUNDOS FUNDACAO ASSOCIACAO INSTITUTO COOPERATIVA GROUP GRUPO BANCO CAIXA AUDITORES AUDITORIA
AUDITOR CONTADORES CONSULTORES ASSOCIADOS INVESTIMENTOS INVESTIMENTO CAPITAL TESOURARIA OUTROS ACOES ACIONISTAS
CONSELHO DIRETORIA ADMINISTRACAO FISCAL COMITE NAO APLICAVEL INFORMADO GOVERNO ESTADO UNIAO FEDERAL MUNICIPIO
PREFEITURA SECRETARIA MINISTERIO TRUST TRUSTEES PARTNERS SERVICOS ENGENHARIA COMERCIO INDUSTRIA EMPREENDIMENTOS
DIRETOR DIRETORA DIRETORES PRESIDENTE VICE RELACOES INVESTIDORES INVESTIDOR MEMBRO MEMBROS EFETIVO EFETIVA SUPLENTE
CONSELHEIRO CONSELHEIRA GERENTE SUPERINTENDENTE CONTADOR CONTADORA SOCIO SOCIA RESPONSAVEL TECNICO EXECUTIVO FINANCEIRO
JURIDICO SECRETARIO ADMINISTRADOR ADMINISTRADORA CONTROLADORIA DEPARTAMENTO SETOR AREA OUTRO OUTRA INDEPENDENTE TITULAR
CARGO DIRETORIA PROCURADOR ADVOGADO ADVOGADOS ESCRITORIO INDEPENDENTES
""".split())  # fmt: skip


def chave_de_nome(valor: str) -> tuple[str, ...] | None:
    """O nome de pessoa como tupla de palavras, ou None se não serve para o detector (menos de duas palavras fora dos
    conectores, ou alguma palavra de companhia ou de instituição)."""
    p = tuple(normaliza(valor))
    nucleo = [x for x in p if x not in CONECTORES]
    if len(nucleo) < 2 or len(p) > MAIOR_NOME or any(x in NAO_PESSOA for x in p) or any(len(x) == 1 for x in nucleo):
        return None
    return p


class NaoPessoa:
    """As sequências de palavras dos nomes de companhia e dos valores das colunas de categoria (como os cargos): um nome
    de pessoa que aparece dentro de uma delas não conta como nome conhecido (o nome de uma companhia pode ter o nome do
    fundador, e alguns campos de nome trazem o cargo)."""

    def __init__(self) -> None:
        self.sequencias: set[tuple[str, ...]] = set()

    def add(self, valor: str) -> None:
        p = tuple(normaliza(valor))
        for i in range(len(p)):
            for k in range(2, min(MAIOR_NOME, len(p) - i) + 1):
                self.sequencias.add(p[i : i + k])

    def __contains__(self, chave: object) -> bool:
        return chave in self.sequencias


class Nomes:
    """Os nomes completos de pessoas físicas das colunas de nome (só na memória)."""

    def __init__(self, chaves: Iterable[tuple[str, ...]] = ()) -> None:
        self.chaves: set[tuple[str, ...]] = set()
        self.primeiras: set[str] = set()
        self.tamanhos: set[int] = set()
        for c in chaves:
            self.add(c)

    def add(self, chave: tuple[str, ...]) -> None:
        if chave == AUTOR:
            return
        self.chaves.add(chave)
        self.primeiras.add(chave[0])
        self.tamanhos.add(len(chave))

    def __len__(self) -> int:
        return len(self.chaves)

    def acha(self, palavras: list[str]) -> int:
        """Quantos nomes conhecidos aparecem na sequência de palavras."""
        n, i = 0, 0
        tamanhos = sorted(self.tamanhos, reverse=True)
        while i < len(palavras):
            if palavras[i] in self.primeiras:
                for k in tamanhos:
                    if tuple(palavras[i : i + k]) in self.chaves:
                        n += 1
                        i += k - 1
                        break
            i += 1
        return n


EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
TELEFONE = re.compile(r"\(\s?\d{2}\s?\)\s?\d{4,5}[-\s]?\d{4}\b|\b\d{2}\s\d{4,5}-\d{4}\b")
CRC = re.compile(r"\bCRC\b")
AUTOR_NO_TEXTO = re.compile(r"Roberto\s+Chiocca", re.IGNORECASE)


def sinais(texto: str, nomes: Nomes) -> dict[str, int]:
    """Os sinais de pessoa física num texto (1 se houver, 0 se não), sem guardar o que foi achado. O nome do autor do
    projeto é tirado antes."""
    t = AUTOR_NO_TEXTO.sub(" ", texto)
    return {
        "nome_conhecido": int(nomes.acha(normaliza(t)) > 0) if nomes.chaves else 0,
        "nome_possivel": int(detector_do_leitor.tem_nome_de_pessoa(t)),
        "cpf": int(bool(detector_do_leitor.CPF.search(t))),
        "email": int(bool(EMAIL.search(t))),
        "telefone": int(bool(TELEFONE.search(t))),
        "crc": int(bool(CRC.search(t))),
    }


def soma(contagens: Iterable[Mapping[str, int]]) -> dict[str, int]:
    out = dict.fromkeys(SINAIS, 0)
    for c in contagens:
        for k in SINAIS:
            out[k] += int(c.get(k, 0))
    return out


def texto_livre(df: pd.DataFrame, base: str, nomes: Nomes, cache: dict[str, dict[str, int]]) -> list[dict[str, Any]]:
    """Os sinais nas colunas de texto livre da tabela (sem as de pessoa e as de companhia), linha a linha, pelos
    valores distintos."""
    pessoa = {r.coluna for r in REGRAS.get(base, ())}
    out = []
    for col in df.columns:
        if col in pessoa or col in COLUNAS_DE_EMPRESA:
            continue
        contagem = df[col].astype(str).value_counts()
        contagem = contagem[contagem.index.str.contains(r"[A-Za-zÀ-ÿ]", regex=True)]
        if contagem.empty:
            continue
        total = dict.fromkeys(SINAIS, 0)
        for valor, n in contagem.items():
            s = cache.get(valor)
            if s is None:
                s = cache[valor] = sinais(valor, nomes)
            for k in SINAIS:
                total[k] += s[k] * int(n)
        if any(total.values()):
            out.append({"coluna": col, **total})
    return out


# ----------------------------------------------------------------------------------------------------------------------
# A leitura pelo Git e pelos leitores com o lacre


def _git(raiz: Path, *args: str) -> bytes:
    return subprocess.run(["git", "-C", str(raiz), *args], capture_output=True, check=True).stdout


def arquivos_do_ref(raiz: Path, ref: str) -> list[tuple[str, int]]:
    """(caminho, bytes) de cada arquivo do ref."""
    out = []
    for linha in _git(raiz, "ls-tree", "-r", "-l", ref).decode("utf-8").splitlines():
        meta, caminho = linha.split("\t", 1)
        partes = meta.split()
        if partes[1] == "blob":
            out.append((caminho, int(partes[3]) if partes[3] != "-" else 0))
    return out


def conteudo(raiz: Path, ref: str, caminho: str) -> bytes:
    return _git(raiz, "cat-file", "blob", f"{ref}:{caminho}")


ZIP_DA_CVM = re.compile(r"^(dfp|itr|fca|fre|ipe)_cia_aberta_(\d{4})\.zip$")


def _csv(bruto: bytes) -> pd.DataFrame:
    return pd.read_csv(io.StringIO(bruto.decode("latin1")), sep=";", dtype=str, quoting=csv.QUOTE_NONE,
                       keep_default_na=False)  # fmt: skip


def tabelas_da_cvm(nome: str, bruto: bytes) -> Iterator[tuple[str, pd.DataFrame]]:
    """(tabela, linhas entregues até a data máxima) de um arquivo da CVM, pelos leitores com o lacre. O zip lacrado é
    recusado antes de abrir (`tabelas_cvm.ArquivoLacrado`)."""
    if nome == "cad_cia_aberta.csv":
        yield "cad_cia_aberta", _csv(bruto)
        return
    m = ZIP_DA_CVM.match(nome)
    if not m:
        return
    prefixo, ano = m.group(1), int(m.group(2))
    if prefixo in NUNCA_ABERTOS and ano >= NUNCA_ABERTOS[prefixo]:
        raise tabelas_cvm.ArquivoLacrado(f"{nome}: pela regra do lacre, este zip nunca é aberto")
    tabelas_cvm.garantir_ano(prefixo, ano)  # antes de abrir
    with zipfile.ZipFile(io.BytesIO(bruto)) as z:
        for membro in z.namelist():
            if prefixo == "ipe":
                df = _csv(z.read(tabelas_cvm._membro(prefixo, ano, membro)))
                yield tabela_base(membro), df[df["Data_Entrega"].str[:10] <= DATA_MAXIMA].reset_index(drop=True)
            elif membro == f"{prefixo}_cia_aberta_{ano}.csv":
                idx = tabelas_cvm.indice(z, prefixo, ano)
                yield tabela_base(membro), idx[idx["entregue_ate_a_data"]].reset_index(drop=True)
            else:
                yield tabela_base(membro), tabelas_cvm.tabela(z, prefixo, ano, membro)


def nao_pessoa(df: pd.DataFrame, base: str) -> Iterator[str]:
    """Os valores que não são nome de pessoa: os das colunas de nome de companhia, os das colunas mistas nas linhas de
    pessoa jurídica (o tipo "PJ" ou o documento com 14 dígitos) e os das colunas de categoria."""
    pessoa = {r.coluna for r in REGRAS.get(base, ())}
    for col in df.columns:
        if col in COLUNAS_DE_EMPRESA:
            yield from df[col].astype(str).unique()
        elif col not in pessoa and len(df) >= 1000:
            unicos = df[col].astype(str).unique()
            if len(unicos) <= CATEGORIA_MAXIMA:
                yield from unicos
    for r in REGRAS.get(base, ()):
        if r.tipo != "nome" or not r.mista or r.coluna not in df:
            continue
        pj = pd.Series(False, index=df.index)
        if r.pf_tipo and r.pf_tipo in df:
            pj |= df[r.pf_tipo].astype(str).str.strip().str.upper().eq("PJ")
        if r.pf_documento and r.pf_documento in df:
            pj |= df[r.pf_documento].astype(str).map(digitos).str.len().eq(14)
        yield from df.loc[pj, r.coluna].astype(str).unique()


def companhias() -> list[str]:
    """Os nomes de companhia da lista de exceções do detector do leitor (`data/leitor/companhias_cadastro.txt`)."""
    caminho = detector_do_leitor.ARQUIVO_COMPANHIAS
    if not caminho.exists():
        return []
    return [x for x in caminho.read_text(encoding="utf-8").splitlines() if x and not x.startswith("#")]


def nomes_de_pessoa(df: pd.DataFrame, base: str) -> Iterator[tuple[str, ...]]:
    """As chaves dos nomes de pessoa física das colunas de nome da tabela (linhas de pessoa física)."""
    for r in REGRAS.get(base, ()):
        if r.tipo != "nome" or r.coluna not in df:
            continue
        pf, _ = mascara_pf(df, r)
        for valor in df.loc[pf, r.coluna].astype(str).unique():
            c = chave_de_nome(valor)
            if c:
                yield c


# ----------------------------------------------------------------------------------------------------------------------
# Os arquivos de texto, JSON, PDF e docx

BINARIOS = (".png", ".jpg", ".jpeg", ".gif", ".ico", ".woff", ".woff2", ".ttf", ".otf", ".ots", ".parquet", ".pyc",
            ".gz", ".xz")  # fmt: skip


def unidades_de_texto(caminho: str, bruto: bytes) -> tuple[str, list[str]] | None:
    """(unidade, textos) de um arquivo: linhas de texto, campos de texto do JSON, linhas do texto de cada página do PDF
    ou parágrafos do docx. None para binários e zips (os da CVM vão pelos leitores com o lacre)."""
    baixo = caminho.lower()
    if baixo.endswith(BINARIOS) or baixo.endswith(".zip"):
        return None
    if baixo.endswith(".pdf"):
        from pypdf import PdfReader

        linhas: list[str] = []
        for pagina in PdfReader(io.BytesIO(bruto)).pages:
            linhas += (pagina.extract_text() or "").splitlines()
        return "linhas do texto do PDF", linhas
    if baixo.endswith(".docx"):
        with zipfile.ZipFile(io.BytesIO(bruto)) as z:
            xml = z.read("word/document.xml").decode("utf-8", errors="replace")
        paragrafos = [re.sub(r"<[^>]+>", "", p) for p in re.split(r"</w:p>", xml)]
        return "parágrafos", [p for p in paragrafos if p.strip()]
    if b"\x00" in bruto[:4096]:
        return None
    try:
        texto = bruto.decode("utf-8")
    except UnicodeDecodeError:
        texto = bruto.decode("latin1")
    if baixo.endswith(".json"):
        try:
            return "campos de texto", list(_strings(json.loads(texto)))
        except ValueError:
            pass
    return "linhas", texto.splitlines()


def _strings(x: Any) -> Iterator[str]:
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for k, v in x.items():
            yield from _strings(v)
            if isinstance(k, str) and not k.isidentifier():
                yield k
    elif isinstance(x, list):
        for v in x:
            yield from _strings(v)


def sinais_do_arquivo(
    unidades: list[str], nomes: Nomes, cache: dict[str, dict[str, int]]
) -> tuple[int, dict[str, int]]:
    """(unidades com o nome do autor, sinais por unidade somados)."""
    autor, total = 0, dict.fromkeys(SINAIS, 0)
    for u in unidades:
        if not u.strip():
            continue
        if AUTOR_NO_TEXTO.search(u):
            autor += 1
        s = cache.get(u)
        if s is None:
            s = sinais(u, nomes)
            if len(u) < 2000:
                cache[u] = s
        for k in SINAIS:
            total[k] += s[k]
    return autor, total


# ----------------------------------------------------------------------------------------------------------------------
# A varredura


def _e_dado_da_cvm(caminho: str) -> bool:
    nome = caminho.rsplit("/", 1)[-1]
    return nome == "cad_cia_aberta.csv" or bool(ZIP_DA_CVM.match(nome))


def varrer(raiz: Path = RAIZ, locais: Mapping[str, str] = LOCAIS, log: Callable[[str], None] = print) -> dict[str, Any]:
    """A varredura inteira, em duas passadas: os nomes das colunas de pessoa dos dados da CVM (só na memória) e depois
    todos os arquivos. Só contagens saem daqui."""
    shas = {loc: _git(raiz, "rev-parse", ref).decode().strip() for loc, ref in locais.items()}
    locais = shas  # cada lugar lido no commit resolvido no início, mesmo que o ref ande durante a varredura
    arquivos = {loc: arquivos_do_ref(raiz, ref) for loc, ref in locais.items()}
    chaves: set[tuple[str, ...]] = set()
    corpus = NaoPessoa()
    for companhia in companhias():
        corpus.add(companhia)
    lacrados: dict[tuple[str, str], str] = {}
    for loc, ref in locais.items():  # 1ª passada: os nomes conhecidos e o que não é nome de pessoa
        for caminho, _ in arquivos[loc]:
            if not _e_dado_da_cvm(caminho):
                continue
            nome = caminho.rsplit("/", 1)[-1]
            try:
                for base, df in tabelas_da_cvm(nome, conteudo(raiz, ref, caminho)):
                    chaves.update(nomes_de_pessoa(df, base))
                    for valor in nao_pessoa(df, base):
                        corpus.add(valor)
            except tabelas_cvm.ArquivoLacrado as e:
                lacrados[(loc, caminho)] = str(e)
    fora = sum(1 for c in chaves if c in corpus)
    nomes = Nomes(c for c in chaves if c not in corpus)
    log(f"nomes conhecidos de pessoas físicas (só na memória): {len(nomes)}; fora do detector: {fora}")
    cache: dict[str, dict[str, int]] = {}
    dados: list[dict[str, Any]] = []
    textos: list[dict[str, Any]] = []
    for loc, ref in locais.items():  # 2ª passada: as contagens
        log(f"varrendo {loc} ({len(arquivos[loc])} arquivos)")
        for caminho, tamanho in arquivos[loc]:
            if (loc, caminho) in lacrados:
                dados.append({"local": loc, "arquivo": caminho, "bytes": tamanho, "situacao": "lacrado"})
                continue
            bruto = conteudo(raiz, ref, caminho)
            if _e_dado_da_cvm(caminho):
                tabelas = []
                for base, df in tabelas_da_cvm(caminho.rsplit("/", 1)[-1], bruto):
                    pessoa, livre = colunas_de_pessoa(base, df), texto_livre(df, base, nomes, cache)
                    if any(c["linhas"] or c.get("indeterminadas") for c in pessoa) or livre:
                        tabelas.append({"tabela": base, "linhas_lidas": len(df), "colunas_de_pessoa": pessoa,
                                        "texto_livre": livre})  # fmt: skip
                dados.append({"local": loc, "arquivo": caminho, "bytes": tamanho, "situacao": "varrido",
                              "tabelas": tabelas})  # fmt: skip
                continue
            u = unidades_de_texto(caminho, bruto)
            if u is None:
                continue
            unidade, lista = u
            autor, total = sinais_do_arquivo(lista, nomes, cache)
            if any(total.values()) or autor:
                textos.append({"local": loc, "arquivo": caminho, "unidade": unidade, "unidades": len(lista),
                               "autor": autor, **total})  # fmt: skip
    return {"data": date.today().isoformat(), "commits": shas, "nomes_conhecidos": len(nomes), "nomes_fora": fora,
            "dados_cvm": dados,
            "textos": textos, "resumo": resumo(dados, textos)}  # fmt: skip


def _tem_pessoa(t: Mapping[str, Any]) -> bool:
    return any(c["linhas"] for c in t["colunas_de_pessoa"]) or any(
        c["nome_conhecido"] or c["cpf"] for c in t["texto_livre"]
    )


def _arquivo_com_pessoa(x: Mapping[str, Any]) -> bool:
    return x["situacao"] == "varrido" and any(_tem_pessoa(y) for y in x["tabelas"])


def resumo(dados: list[dict[str, Any]], textos: list[dict[str, Any]]) -> dict[str, Any]:
    """Por local: arquivos da CVM com coluna de pessoa preenchida, lacrados, e arquivos com cada sinal."""
    out: dict[str, Any] = {}
    for loc in LOCAIS:
        d = [x for x in dados if x["local"] == loc]
        t = [x for x in textos if x["local"] == loc]
        out[loc] = {
            "arquivos_da_cvm_varridos": sum(x["situacao"] == "varrido" for x in d),
            "arquivos_da_cvm_com_pessoa": sum(_arquivo_com_pessoa(x) for x in d),
            "arquivos_da_cvm_lacrados": sum(x["situacao"] == "lacrado" for x in d),
            "arquivos_de_texto_com": {k: sum(bool(x[k]) for x in t) for k in SINAIS},
            "arquivos_com_o_autor": sum(bool(x["autor"]) for x in t),
        }
    return out


# ----------------------------------------------------------------------------------------------------------------------
# O JSON e os documentos


def le(raiz: Path = RAIZ) -> dict[str, Any]:
    return json.loads((raiz / JSON).read_text(encoding="utf-8"))


def grava(dados: Mapping[str, Any], raiz: Path = RAIZ) -> None:
    (raiz / JSON).write_text(json.dumps(dados, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def _n(x: int, lang: str) -> str:
    s = f"{x:,}"
    return s.replace(",", ".") if lang == "pt" else s


TEXTO: dict[str, dict[str, Any]] = {
    "pt": {
        "titulo": "# Varredura de nomes e contatos de pessoas físicas",
        "intro": (
            "Decisão de Roberto de 21/12/2026 (item 2a): antes de mudar qualquer coisa, varrer o main, o site "
            "(`gh-pages`, inclusive o texto dos PDFs gerados), o `dados-brutos` e o `estudo-2-dados` à procura de "
            "nomes e contatos de pessoas físicas (nome, CPF, e-mail ou telefone pessoal). Este documento diz só onde e "
            "quanto: arquivo, tabela, coluna e número de linhas. Nenhum nome, CPF, e-mail ou telefone aparece aqui, no "
            "JSON ou no log. Gerado de `docs/auditoria/varredura_de_nomes.json` por `python -m "
            "chiocca.varredura_de_nomes --documentos`; a varredura (`python -I -m chiocca.varredura_de_nomes varrer`) "
            "rodou em {data}, nos commits {commits}."
        ),
        "metodo": "## Como foi feita",
        "metodo_itens": [
            "Tudo pelo Git e só para leitura: nenhum arquivo lido foi gravado.",
            "Nos zips da CVM, cada tabela pelo leitor versionado com o lacre (`chiocca.v2.tabelas_cvm`): os zips de "
            "exercício lacrado não foram abertos e estão na seção dos não varridos: pela regra do lacre, os da DFP e "
            "do ITR de 2024 em diante e os do FCA, do FRE e do IPE de 2025 em diante nunca são abertos. No FCA, no FRE "
            "e no IPE de 2024 e antes, as linhas entregues depois de 31/12/2024 foram descartadas logo depois de ler, "
            "antes de qualquer conta (no índice do IPE, pela data de entrega). As contagens são das linhas entregues "
            "até 31/12/2024; o arquivo tem mais linhas, não lidas. O cadastro não tem versões e foi lido inteiro.",
            "**O FCA de 2024.** A primeira execução, de 21/12/2026, abriu as duas cópias do `fca_cia_aberta_2024.zip` "
            "(no `dados-brutos` e no `estudo-2-dados`) pelo leitor versionado, lendo só as linhas entregues até "
            "31/12/2024 e contando só os campos de pessoa. Ela ficou dentro do lacre verdadeiro: a regra do CLAUDE.md, "
            "que dizia que os zips da DFP e do FCA de 2024 em diante nunca são abertos, estava errada e foi corrigida "
            "em 21/12/2026 (só os da DFP e do ITR). A segunda execução, do mesmo dia, seguiu a regra errada e não "
            "abriu o FCA de 2024; os números da primeira foram descartados, e a contagem do FCA de 2024, com as linhas "
            "até 31/12/2024, é refeita na atualização seguinte desta varredura.",
            "**Colunas de pessoa:** as colunas de nome, CPF, e-mail e telefone de pessoa física de cada tabela "
            "(lista fixa no código, `REGRAS`); a linha conta se o campo está preenchido. Nas colunas que trazem pessoa "
            "física ou jurídica (acionista, parte relacionada, pessoa relacionada, auditor), só as linhas de pessoa "
            'física: tipo "PF" ou, sem tipo, documento de 11 dígitos (CPF). As linhas sem tipo e sem documento '
            "contam à parte, como indeterminadas. Endereço, data de nascimento e experiência profissional não entram "
            "nas colunas de pessoa (a regra fala de nome, CPF, e-mail e telefone).",
            "**Texto livre:** nas outras colunas com letras (menos as de nome de companhia) e nos arquivos de texto, "
            "JSON, PDF e docx. Seis sinais: nome conhecido (a sequência de palavras igual ao nome completo, com duas "
            "palavras ou mais, de uma das {nomes} pessoas físicas das colunas de nome acima, fora {fora} que também "
            "aparecem dentro de um nome de companhia ou num valor de coluna de categoria, como os cargos: um piso, "
            "porque um nome escrito de outro jeito, de pessoa que não está nos dados ou que também é nome de "
            "companhia não é achado), nome possível (o detector de "
            "nomes do leitor, que erra para o lado de marcar e conta também nomes de lugares, de instituições e de "
            "autores citados: um teto), CPF, e-mail (pessoal ou da companhia, sem distinção), telefone (idem) e "
            "registro no CRC (a assinatura de contador ou de firma de auditoria). Nos arquivos, a unidade é a linha "
            "(nos JSON, o campo de texto; nos PDF, a linha do texto extraído); nas tabelas, a linha da tabela.",
            "O nome do autor do projeto (Roberto Chiocca), que assina a direção do projeto por decisão dele, não conta "
            "como achado; os arquivos em que ele aparece contam à parte.",
        ],
        "resumo": "## Resumo por lugar",
        "cab_resumo": "| | main | gh-pages | dados-brutos | estudo-2-dados |\n| --- | ---: | ---: | ---: | ---: |",
        "linhas_resumo": {
            "arquivos_da_cvm_varridos": "Arquivos da CVM varridos (zips e cadastro)",
            "arquivos_da_cvm_com_pessoa": "… com coluna de pessoa preenchida, nome conhecido ou CPF",
            "arquivos_da_cvm_lacrados": "Arquivos da CVM não abertos (lacre)",
            "nome_conhecido": "Outros arquivos com nome conhecido",
            "nome_possivel": "Outros arquivos com nome possível",
            "cpf": "Outros arquivos com CPF",
            "email": "Outros arquivos com e-mail",
            "telefone": "Outros arquivos com telefone",
            "crc": "Outros arquivos com registro no CRC",
            "arquivos_com_o_autor": "Arquivos com o nome do autor (não é achado)",
        },
        "cvm": "## Dados da CVM: colunas de pessoa",
        "cvm_intro": (
            "Linhas com o campo preenchido, por tabela e coluna, somadas sobre os arquivos de cada lugar (o arquivo de "
            "cada ano e cada cópia contam). A lista arquivo por arquivo está no JSON."
        ),
        "cab_cvm": "| Lugar | Tabela | Coluna | Tipo | Arquivos | Linhas | Indeterminadas |\n"
        "| --- | --- | --- | --- | ---: | ---: | ---: |",
        "livre": "## Dados da CVM: texto livre",
        "livre_intro": "Linhas com cada sinal nas colunas de texto livre, somadas da mesma forma; só as colunas com "
        "nome conhecido, CPF, e-mail ou telefone.",
        "cab_livre": "| Lugar | Tabela | Coluna | Arquivos | Nome conhecido | Nome possível | CPF | E-mail | Telefone "
        "| CRC |\n| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        "lacrados": "## Não varridos (lacre)",
        "lacrados_intro": "Zips de exercício lacrado, guardados sem abrir; o leitor recusa antes de abrir. Pelo tipo "
        "de arquivo, têm as mesmas tabelas dos anos varridos.",
        "cab_lacrados": "| Lugar | Arquivo | Bytes |\n| --- | --- | ---: |",
        "textos": "## Outros arquivos",
        "textos_intro": (
            "Arquivos com algum sinal (fora os dados da CVM acima), por lugar. Nos lugares com muitos arquivos, a "
            "tabela agrupa por pasta, trocando os números de documento e de companhia por `N`; a lista arquivo por "
            "arquivo está no JSON."
        ),
        "cab_textos": "| Lugar | Arquivo ou grupo | Arquivos | Unidade | Nome conhecido | Nome possível | CPF | "
        "E-mail | Telefone | CRC |\n| --- | --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    },
    "en": {
        "titulo": "# Scan for names and contacts of natural persons",
        "intro": (
            "Roberto's decision of 2026-12-21 (item 2a): before changing anything, scan main, the site (`gh-pages`, "
            "including the text of the generated PDFs), `dados-brutos` and `estudo-2-dados` for names and contacts of "
            "natural persons (name, CPF, personal e-mail or phone). This document only says where and how much: file, "
            "table, column and number of rows. No name, CPF, e-mail or phone appears here, in the JSON or in the log. "
            "Generated from `docs/auditoria/varredura_de_nomes.json` by `python -m chiocca.varredura_de_nomes "
            "--documentos`; the scan (`python -I -m chiocca.varredura_de_nomes varrer`) ran on {data}, at commits "
            "{commits}."
        ),
        "metodo": "## How it was done",
        "metodo_itens": [
            "Everything through Git and read-only: no file that was read was written.",
            "In the CVM zips, each table through the versioned reader with the seal (`chiocca.v2.tabelas_cvm`): the "
            "zips of sealed fiscal years were not opened and are in the section on what was not scanned: under the "
            "seal rule, the DFP and ITR zips from 2024 on and the FCA, FRE and IPE zips from 2025 on are never opened. "
            "In the FCA, FRE and IPE of 2024 and earlier, rows filed after 2024-12-31 were dropped right after "
            "reading, before any count (in the IPE index, by the filing date). The counts are of rows filed up to "
            "2024-12-31; the file has more rows, not read. The company register has no versions and was read in full.",
            "**The 2024 FCA.** The first run, of 2026-12-21, opened both copies of `fca_cia_aberta_2024.zip` (in "
            "`dados-brutos` and in `estudo-2-dados`) through the versioned reader, reading only the rows filed up to "
            "2024-12-31 and counting only the person fields. It stayed within the true seal: the CLAUDE.md rule, which "
            "said the DFP and FCA zips from 2024 on are never opened, was wrong and was corrected on 2026-12-21 (only "
            "the DFP and ITR ones). The second run, of the same day, followed the wrong rule and did not open the 2024 "
            "FCA; the numbers of the first were discarded, and the count of the 2024 FCA, with the rows up to "
            "2024-12-31, is redone in the next update of this scan.",
            "**Person columns:** the name, CPF, e-mail and phone columns of natural persons in each table (a fixed "
            "list in the code, `REGRAS`); a row counts if the field is filled. In columns that hold a natural or legal "
            'person (shareholder, related party, related person, auditor), only the natural-person rows: type "PF" '
            "or, with no type, an 11-digit document (CPF). Rows with no type and no document count separately, as "
            "undetermined. Address, date of birth and professional experience are not person columns (the rule speaks "
            "of name, CPF, e-mail and phone).",
            "**Free text:** in the other columns with letters (except company-name columns) and in text, JSON, PDF "
            "and docx files. Six signals: known name (a word sequence equal to the full name, with two words or more, "
            "of one of the {nomes} natural persons in the name columns above, except {fora} that also appear inside a "
            "company name or in a value of a category column, such as job titles: a floor, because a name written "
            "another way, of a person not in the data or that is also a company name is not found), possible name "
            "(the reader's name detector, which errs on the side of flagging and also counts names of places, "
            "institutions and cited authors: a ceiling), "
            "CPF, e-mail (personal or the company's, not distinguished), phone (likewise) and CRC registration (the "
            "signature of an accountant or an audit firm). In files, the unit is the line (in JSON, the text field; "
            "in PDF, the line of the extracted text); in tables, the table row.",
            "The name of the project's author (Roberto Chiocca), who signs the project's direction by his own "
            "decision, does not count as a finding; the files where it appears count separately.",
        ],
        "resumo": "## Summary by place",
        "cab_resumo": "| | main | gh-pages | dados-brutos | estudo-2-dados |\n| --- | ---: | ---: | ---: | ---: |",
        "linhas_resumo": {
            "arquivos_da_cvm_varridos": "CVM files scanned (zips and company register)",
            "arquivos_da_cvm_com_pessoa": "… with a filled person column, a known name or a CPF",
            "arquivos_da_cvm_lacrados": "CVM files not opened (seal)",
            "nome_conhecido": "Other files with a known name",
            "nome_possivel": "Other files with a possible name",
            "cpf": "Other files with a CPF",
            "email": "Other files with an e-mail",
            "telefone": "Other files with a phone",
            "crc": "Other files with a CRC registration",
            "arquivos_com_o_autor": "Files with the author's name (not a finding)",
        },
        "cvm": "## CVM data: person columns",
        "cvm_intro": (
            "Rows with the field filled, by table and column, summed over the files in each place (each year's file "
            "and each copy count). The file-by-file list is in the JSON."
        ),
        "cab_cvm": "| Place | Table | Column | Type | Files | Rows | Undetermined |\n"
        "| --- | --- | --- | --- | ---: | ---: | ---: |",
        "livre": "## CVM data: free text",
        "livre_intro": "Rows with each signal in the free-text columns, summed the same way; only columns with a known "
        "name, CPF, e-mail or phone.",
        "cab_livre": "| Place | Table | Column | Files | Known name | Possible name | CPF | E-mail | Phone | CRC |\n"
        "| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        "lacrados": "## Not scanned (seal)",
        "lacrados_intro": "Zips of sealed fiscal years, kept without opening; the reader refuses them before opening. "
        "By file type, they have the same tables as the scanned years.",
        "cab_lacrados": "| Place | File | Bytes |\n| --- | --- | ---: |",
        "textos": "## Other files",
        "textos_intro": (
            "Files with some signal (other than the CVM data above), by place. In places with many files, the table "
            "groups by folder, replacing document and company numbers with `N`; the file-by-file list is in the JSON."
        ),
        "cab_textos": "| Place | File or group | Files | Unit | Known name | Possible name | CPF | E-mail | Phone | "
        "CRC |\n| --- | --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    },
}
UNIDADES_EN = {"linhas": "lines", "campos de texto": "text fields", "linhas do texto do PDF": "PDF text lines",
               "parágrafos": "paragraphs"}  # fmt: skip


def grupo(caminho: str) -> str:
    """O caminho com os números de documento, de companhia e as datas trocados por N (para agrupar)."""
    return re.sub(r"\d+", "N", caminho)


def documento(d: Mapping[str, Any], lang: str) -> str:
    t = TEXTO[lang]
    commits = ", ".join(f"{loc} `{sha[:7]}`" for loc, sha in d["commits"].items())
    data = d["data"] if lang == "en" else "/".join(reversed(d["data"].split("-")))
    out = [t["titulo"], "", t["intro"].format(data=data, commits=commits), "", t["metodo"], ""]
    out += [
        f"- {x.format(nomes=_n(d['nomes_conhecidos'], lang), fora=_n(d['nomes_fora'], lang))}"
        for x in t["metodo_itens"]
    ]
    out += ["", t["resumo"], "", t["cab_resumo"]]
    for chave, rotulo in t["linhas_resumo"].items():
        valores = []
        for loc in LOCAIS:
            r = d["resumo"][loc]
            v = r["arquivos_de_texto_com"][chave] if chave in SINAIS else r[chave]
            valores.append(_n(v, lang))
        out.append(f"| {rotulo} | " + " | ".join(valores) + " |")
    pessoa: dict[tuple[str, str, str, str], list[int]] = {}
    livre: dict[tuple[str, str, str], list[int]] = {}
    for x in d["dados_cvm"]:
        for tab in x.get("tabelas", []):
            for c in tab["colunas_de_pessoa"]:
                k = (x["local"], tab["tabela"], c["coluna"], c["tipo"])
                v = pessoa.setdefault(k, [0, 0, 0])
                v[0] += int(bool(c["linhas"] or c.get("indeterminadas")))
                v[1] += c["linhas"]
                v[2] += c.get("indeterminadas", 0)
            for c in tab["texto_livre"]:
                if not (c["nome_conhecido"] or c["cpf"] or c["email"] or c["telefone"]):
                    continue
                k2 = (x["local"], tab["tabela"], c["coluna"])
                w = livre.setdefault(k2, [0] * (1 + len(SINAIS)))
                w[0] += 1
                for i, s in enumerate(SINAIS):
                    w[1 + i] += c[s]
    out += ["", t["cvm"], "", t["cvm_intro"], "", t["cab_cvm"]]
    for (loc, tab, col, tipo), (arqs, linhas, ind) in sorted(pessoa.items()):
        if arqs:
            ind_txt = _n(ind, lang) if any(r.coluna == col and r.mista for r in REGRAS.get(tab, ())) else "—"
            out.append(f"| {loc} | `{tab}` | `{col}` | {tipo} | {_n(arqs, lang)} | {_n(linhas, lang)} | {ind_txt} |")
    out += ["", t["livre"], "", t["livre_intro"], "", t["cab_livre"]]
    for (loc, tab, col), w in sorted(livre.items()):
        out.append(f"| {loc} | `{tab}` | `{col}` | " + " | ".join(_n(v, lang) for v in w) + " |")
    out += ["", t["lacrados"], "", t["lacrados_intro"], "", t["cab_lacrados"]]
    for x in d["dados_cvm"]:
        if x["situacao"] == "lacrado":
            out.append(f"| {x['local']} | `{x['arquivo']}` | {_n(x['bytes'], lang)} |")
    out += ["", t["textos"], "", t["textos_intro"], "", t["cab_textos"]]
    grupos: dict[tuple[str, str, str], list[int]] = {}
    for x in d["textos"]:
        if not any(x[s] for s in SINAIS):
            continue
        g = grupo(x["arquivo"]) if x["local"] in ("gh-pages", "dados-brutos", "estudo-2-dados") else x["arquivo"]
        unidade = x["unidade"] if lang == "pt" else UNIDADES_EN[x["unidade"]]
        v = grupos.setdefault((x["local"], g, unidade), [0] * (1 + len(SINAIS)))
        v[0] += 1
        for i, s in enumerate(SINAIS):
            v[1 + i] += x[s]
    for (loc, g, unidade), v in sorted(grupos.items()):
        out.append(f"| {loc} | `{g}` | {_n(v[0], lang)} | {unidade} | " + " | ".join(_n(n, lang) for n in v[1:]) + " |")
    return "\n".join(out) + "\n"


def escreve_documentos(raiz: Path = RAIZ) -> None:
    d = le(raiz)
    for lang, caminho in DOCS.items():
        (raiz / caminho).write_text(documento(d, lang), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("comando", nargs="?", choices=["varrer"])
    p.add_argument("--documentos", action="store_true")
    a = p.parse_args(argv)
    if a.comando == "varrer":
        grava(varrer(log=lambda s: print(s, file=sys.stderr)))
    if a.comando == "varrer" or a.documentos:
        escreve_documentos()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
