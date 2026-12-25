"""Varredura de nomes e contatos de pessoas físicas no que é público (decisão de Roberto de 21/12/2026, item 2a).

A regra: nenhum nome nem contato de pessoa física (nome, CPF, e-mail ou telefone pessoal) em nada que seja público: o
main, o site (gh-pages), o `dados-brutos` e qualquer outro branch, inclusive dentro dos arquivos brutos da CVM. Esta
varredura vem antes de qualquer mudança e diz só onde e quanto: arquivo, tabela, coluna e número de linhas. Nenhum nome,
CPF, e-mail ou telefone sai daqui: nem no JSON, nem nos documentos, nem no log.

Onde ela olha, sempre pelo Git e só para leitura, sem gravar nenhum arquivo lido:

- todos os branches e todas as tags do repositório remoto, na lista que sai do próprio remoto (`git ls-remote`), e não
  de uma lista fixa (decisão de Roberto de 21/12/2026, resposta ao relatório da noite, item 2); em cada tag, o conteúdo
  do commit, que é o que vai no zip automático da release. Cada arquivo (blob) é lido uma vez só, mesmo que esteja em
  muitos lugares. Os lugares já varridos numa execução anterior (pelo nome) não são varridos de novo; dela, só são
  refeitos os zips não abertos que a regra do lacre agora libera. Os anexos das releases são conferidos pelo SHA-256
  contra os arquivos varridos;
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

Uso: `python -I -m chiocca.varredura_de_nomes varrer` (grava `docs/auditoria/varredura_de_nomes.json`),
`python -I -m chiocca.varredura_de_nomes citacoes` (refaz só as citações, sobre os lugares já varridos) e
`python -m chiocca.varredura_de_nomes --documentos` (regera os documentos PT e EN a partir do JSON).
"""

from __future__ import annotations

import argparse
import csv
import hashlib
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


def arquivos_do_ref(raiz: Path, ref: str) -> list[tuple[str, int, str]]:
    """(caminho, bytes, blob) de cada arquivo do ref."""
    out = []
    for linha in _git(raiz, "-c", "core.quotepath=off", "ls-tree", "-r", "-l", ref).decode("utf-8").splitlines():
        meta, caminho = linha.split("\t", 1)
        partes = meta.split()
        if partes[1] == "blob":
            out.append((caminho, int(partes[3]) if partes[3] != "-" else 0, partes[2]))
    return out


def conteudo(raiz: Path, ref: str, caminho: str) -> bytes:
    return _git(raiz, "cat-file", "blob", f"{ref}:{caminho}")


def blob(raiz: Path, objeto: str) -> bytes:
    return _git(raiz, "cat-file", "blob", objeto)


def refs_do_remoto(raiz: Path, remoto: str = "origin") -> dict[str, tuple[str, str]]:
    """rótulo → (tipo, commit) de cada branch e de cada tag do remoto. O rótulo do branch é o nome dele; o da tag,
    `tags/<nome>`. Os objetos precisam estar no clone (git fetch dos branches e das tags)."""
    out: dict[str, tuple[str, str]] = {}
    pelados: dict[str, str] = {}
    for linha in _git(raiz, "ls-remote", "--heads", "--tags", remoto).decode().splitlines():
        sha, ref = linha.split("\t", 1)
        if ref.startswith("refs/heads/"):
            out[ref[len("refs/heads/") :]] = ("branch", sha)
        elif ref.startswith("refs/tags/"):
            nome = ref[len("refs/tags/") :]
            if nome.endswith("^{}"):
                pelados[nome[:-3]] = sha  # a tag anotada aponta para este commit
            else:
                out[f"tags/{nome}"] = ("tag", sha)
    for nome, sha in pelados.items():
        out[f"tags/{nome}"] = ("tag", sha)
    return dict(sorted(out.items(), key=lambda kv: (kv[1][0] == "tag", kv[0])))


def releases_do_github(repo: str = "robertochiocca/chiocca") -> list[dict[str, Any]]:
    """As releases (tag, título, corpo e anexos com o SHA-256 que o GitHub dá), pelo `gh api`. Só a leitura."""
    bruto = subprocess.run(["gh", "api", f"repos/{repo}/releases", "--paginate"], capture_output=True, check=True)
    out = []
    for r in json.loads(bruto.stdout.decode("utf-8").replace("][", ",")):
        anexos = [{"nome": a["name"], "bytes": a["size"], "sha256": (a.get("digest") or "").removeprefix("sha256:")}
                  for a in r["assets"]]  # fmt: skip
        out.append({"tag": r["tag_name"], "titulo": r["name"], "corpo": r.get("body") or "", "anexos": anexos})
    return out


def prs_do_github(repo: str = "robertochiocca/chiocca") -> dict[str, list[int]]:
    """Branch -> os números dos PRs que saíram dele (no próprio repositório), pelo `gh api`. Só a leitura."""
    bruto = subprocess.run(["gh", "api", f"repos/{repo}/pulls?state=all&per_page=100", "--paginate"],
                           capture_output=True, check=True)  # fmt: skip
    out: dict[str, list[int]] = {}
    for r in json.loads(bruto.stdout.decode("utf-8").replace("][", ",")):
        if (r["head"].get("repo") or {}).get("full_name") == repo:
            out.setdefault(r["head"]["ref"], []).append(int(r["number"]))
    return {k: sorted(v) for k, v in out.items()}


def historico_dos_lugares(raiz: Path, commits: Mapping[str, str], prs: Mapping[str, list[int]],
                          main: str = "origin/main") -> dict[str, dict[str, Any]]:  # fmt: skip
    """Para cada lugar: se o commit dele está no histórico do `main` (então apagar o branch ou a tag não tira nada do
    que é público) e os PRs que saíram dele."""
    out = {}
    for loc, sha in commits.items():
        r = subprocess.run(["git", "-C", str(raiz), "merge-base", "--is-ancestor", sha, main], capture_output=True)
        out[loc] = {"no_historico_do_main": r.returncode == 0, "prs": list(prs.get(loc, []))}
    return out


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
    motivo = lacrado(nome)
    if motivo:
        raise tabelas_cvm.ArquivoLacrado(motivo)  # antes de abrir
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


def lacrado(nome: str) -> str | None:
    """O motivo pelo qual o zip da CVM nunca é aberto, ou None (decidido só pelo nome, antes de abrir)."""
    m = ZIP_DA_CVM.match(nome)
    if not m:
        return None
    prefixo, ano = m.group(1), int(m.group(2))
    if prefixo in NUNCA_ABERTOS and ano >= NUNCA_ABERTOS[prefixo]:
        return f"{nome}: pela regra do lacre, este zip nunca é aberto"
    try:
        tabelas_cvm.garantir_ano(prefixo, ano)
    except tabelas_cvm.ArquivoLacrado as e:
        return str(e)
    return None


def _e_dado_da_cvm(caminho: str) -> bool:
    nome = caminho.rsplit("/", 1)[-1]
    return nome == "cad_cia_aberta.csv" or bool(ZIP_DA_CVM.match(nome))


def migra(anterior: Mapping[str, Any]) -> dict[str, Any]:
    """O JSON de uma varredura anterior no formato de agora. No de 21/12/2026, o lugar "main" era o ramo de trabalho
    (`claude/zen-ride-miwbut`, que Roberto chama de main); aqui ele leva o nome do branch, e o `main` do GitHub é outro
    lugar."""
    d = json.loads(json.dumps(anterior))
    if "varreduras" in d:
        return d
    novo_nome = {"main": "claude/zen-ride-miwbut"}
    d["commits"] = {novo_nome.get(k, k): v for k, v in d["commits"].items()}
    d["resumo"] = {novo_nome.get(k, k): v for k, v in d["resumo"].items()}
    for x in d["dados_cvm"] + d["textos"]:
        x["local"] = novo_nome.get(x["local"], x["local"])
    d["varreduras"] = [{"data": d["data"], "lugares": list(d["commits"]), "refeitos": [],
                        "nomes_conhecidos": d["nomes_conhecidos"], "nomes_fora": d["nomes_fora"]}]  # fmt: skip
    d["tipos"] = {k: "branch" for k in d["commits"]}
    d["datas"] = {k: d["data"] for k in d["commits"]}
    d.setdefault("releases", [])
    d.setdefault("citacoes", {})
    return d


def _contagem_vazia() -> dict[str, Any]:
    return {"arquivos_de_texto_com": dict.fromkeys(SINAIS, 0), "arquivos_com_o_autor": 0}


def varrer(
    raiz: Path = RAIZ,
    locais: Mapping[str, str] | None = None,
    log: Callable[[str], None] = print,
    anterior: Mapping[str, Any] | None = None,
    releases: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """A varredura, em duas passadas: os nomes das colunas de pessoa dos dados da CVM de todos os lugares (só na
    memória) e depois os arquivos. `locais`: rótulo → ref; sem ele, todos os branches e tags do remoto. Com `anterior`,
    os lugares já varridos nele ficam como estão (no commit varrido), salvo os zips não abertos que a regra do lacre
    agora libera, que são refeitos. Só contagens saem daqui."""
    tipos: dict[str, str] = {}
    if locais is None:
        remoto = refs_do_remoto(raiz)
        locais = {r: sha for r, (_, sha) in remoto.items()}
        tipos = {r: tipo for r, (tipo, _) in remoto.items()}
    ant = migra(anterior) if anterior else None
    shas = {loc: _git(raiz, "rev-parse", f"{ref}^{{commit}}").decode().strip() for loc, ref in locais.items()}
    ja = {loc: ant["commits"][loc] for loc in shas if ant and loc in ant["commits"]}
    novos = {loc: sha for loc, sha in shas.items() if loc not in ja}
    todos = {**ja, **novos}
    arquivos = {loc: arquivos_do_ref(raiz, sha) for loc, sha in todos.items()}
    refazer = {(x["local"], x["arquivo"]) for x in (ant["dados_cvm"] if ant else []) if x["local"] in ja
               and x["situacao"] == "lacrado" and not lacrado(x["arquivo"].rsplit("/", 1)[-1])}  # fmt: skip
    chaves: set[tuple[str, ...]] = set()
    corpus = NaoPessoa()
    for companhia in companhias():
        corpus.add(companhia)
    lidos: set[str] = set()
    for loc in todos:  # 1ª passada: os nomes conhecidos e o que não é nome de pessoa, em todos os lugares
        for caminho, _, obj in arquivos[loc]:
            nome = caminho.rsplit("/", 1)[-1]
            if not _e_dado_da_cvm(caminho) or lacrado(nome) or obj in lidos:
                continue
            lidos.add(obj)
            for base, df in tabelas_da_cvm(nome, blob(raiz, obj)):
                chaves.update(nomes_de_pessoa(df, base))
                for valor in nao_pessoa(df, base):
                    corpus.add(valor)
    fora = sum(1 for c in chaves if c in corpus)
    nomes = Nomes(c for c in chaves if c not in corpus)
    log(f"nomes conhecidos de pessoas físicas (só na memória): {len(nomes)}; fora do detector: {fora}")
    cache: dict[str, dict[str, int]] = {}
    por_blob_cvm: dict[str, list[dict[str, Any]]] = {}
    por_blob_texto: dict[tuple[str, str], tuple[str, int, int, dict[str, int]] | None] = {}
    sha256_dos_blobs: dict[str, str] = {}

    def entrada_cvm(loc: str, caminho: str, tamanho: int, obj: str) -> dict[str, Any]:
        nome = caminho.rsplit("/", 1)[-1]
        if lacrado(nome):
            return {"local": loc, "arquivo": caminho, "bytes": tamanho, "situacao": "lacrado"}
        if obj not in por_blob_cvm:
            tabelas = []
            for base, df in tabelas_da_cvm(nome, blob(raiz, obj)):
                pessoa, livre = colunas_de_pessoa(base, df), texto_livre(df, base, nomes, cache)
                if any(c["linhas"] or c.get("indeterminadas") for c in pessoa) or livre:
                    tabelas.append({"tabela": base, "linhas_lidas": len(df), "colunas_de_pessoa": pessoa,
                                    "texto_livre": livre})  # fmt: skip
            por_blob_cvm[obj] = tabelas
        return {"local": loc, "arquivo": caminho, "bytes": tamanho, "situacao": "varrido",
                "tabelas": json.loads(json.dumps(por_blob_cvm[obj]))}  # fmt: skip

    dados: list[dict[str, Any]] = []
    textos: list[dict[str, Any]] = []
    contagem: dict[str, dict[str, Any]] = {}
    for loc in novos:  # 2ª passada: as contagens dos lugares novos
        log(f"varrendo {loc} ({len(arquivos[loc])} arquivos)")
        c = contagem[loc] = _contagem_vazia()
        for caminho, tamanho, obj in arquivos[loc]:
            if _e_dado_da_cvm(caminho):
                dados.append(entrada_cvm(loc, caminho, tamanho, obj))
                continue
            chave = (obj, caminho.rsplit(".", 1)[-1].lower() if "." in caminho else "")
            if chave not in por_blob_texto:
                bruto = blob(raiz, obj)
                sha256_dos_blobs[obj] = hashlib.sha256(bruto).hexdigest()
                u = unidades_de_texto(caminho, bruto)
                if u is None:
                    por_blob_texto[chave] = None
                else:
                    autor, total = sinais_do_arquivo(u[1], nomes, cache)
                    por_blob_texto[chave] = (u[0], len(u[1]), autor, total)
            r = por_blob_texto[chave]
            if r is None:
                continue
            unidade, n, autor, total = r
            for k in SINAIS:
                c["arquivos_de_texto_com"][k] += bool(total[k])
            c["arquivos_com_o_autor"] += bool(autor)
            # nos lugares do remoto, só os arquivos com sinal que não seja o teto (o nome possível e o autor ficam nas
            # contagens do lugar); com uma lista explícita de lugares, todos os arquivos com algum sinal
            if any(total[k] for k in SINAIS if k != "nome_possivel") or (not tipos and (any(total.values()) or autor)):
                textos.append({"local": loc, "arquivo": caminho, "blob": obj, "unidade": unidade, "unidades": n,
                               "autor": autor, **total})  # fmt: skip
    refeitos = []
    for x in ant["dados_cvm"] if ant else []:
        if x["local"] not in ja:
            continue
        if (x["local"], x["arquivo"]) in refazer:
            obj = next(o for cam, _, o in arquivos[x["local"]] if cam == x["arquivo"])
            log(f"refazendo {x['local']}: {x['arquivo']}")
            dados.append(entrada_cvm(x["local"], x["arquivo"], x["bytes"], obj))
            refeitos.append(f"{x['local']}:{x['arquivo']}")
        else:
            dados.append(x)
    textos = [x for x in (ant["textos"] if ant else []) if x["local"] in ja] + textos
    resumo_ = resumo(dados, list(todos), {**(ant["resumo"] if ant else {}), **contagem})
    hoje = date.today().isoformat()
    esta = {
        "data": hoje,
        "lugares": list(novos),
        "refeitos": refeitos,
        "nomes_conhecidos": len(nomes),
        "nomes_fora": fora,
    }
    varreduras = (ant["varreduras"] if ant else []) + [esta]
    datas = {loc: (ant["datas"][loc] if loc in ja and ant else hoje) for loc in todos}
    tipos_ = {loc: tipos.get(loc) or (ant["tipos"].get(loc) if ant else None) or "branch" for loc in todos}
    rels = [{"tag": r["tag"], "anexos": [
        {**a, "igual_a": sorted(f"{loc}:{cam}" for loc in novos for cam, _, o in arquivos[loc]
                                if sha256_dos_blobs.get(o) == a["sha256"])} for a in r["anexos"]]}
        for r in (releases or [])]  # fmt: skip
    out = {"data": hoje, "datas": datas, "tipos": tipos_, "commits": todos, "nomes_conhecidos": len(nomes),
           "nomes_fora": fora, "varreduras": varreduras, "dados_cvm": dados, "textos": textos, "resumo": resumo_,
           "releases": rels}  # fmt: skip
    out["citacoes"] = citacoes(raiz, out, releases or [], arquivos)
    return out


def _tem_pessoa(t: Mapping[str, Any]) -> bool:
    return any(c["linhas"] for c in t["colunas_de_pessoa"]) or any(
        c["nome_conhecido"] or c["cpf"] for c in t["texto_livre"]
    )


def _arquivo_com_pessoa(x: Mapping[str, Any]) -> bool:
    return x["situacao"] == "varrido" and any(_tem_pessoa(y) for y in x["tabelas"])


def com_pessoa(r: Mapping[str, Any]) -> bool:
    """O lugar tem dado de pessoa: arquivo da CVM com coluna de pessoa preenchida, nome conhecido ou CPF, ou outro
    arquivo com nome conhecido. CPF, e-mail, telefone e CRC fora dos dados da CVM pedem diagnóstico à mão (no ramo de
    trabalho, em 21/12/2026, eram números de exemplo e endereços sintéticos dos testes)."""
    return bool(r["arquivos_da_cvm_com_pessoa"] or r["arquivos_de_texto_com"]["nome_conhecido"])


def resumo(dados: list[dict[str, Any]], locais: list[str], textos: Mapping[str, Any]) -> dict[str, Any]:
    """Por lugar: arquivos da CVM varridos, com dado de pessoa e não abertos (dos dados) e arquivos com cada sinal
    (`textos`: lugar → contagens dos outros arquivos)."""
    out: dict[str, Any] = {}
    for loc in locais:
        d = [x for x in dados if x["local"] == loc]
        out[loc] = {
            "arquivos_da_cvm_varridos": sum(x["situacao"] == "varrido" for x in d),
            "arquivos_da_cvm_com_pessoa": sum(_arquivo_com_pessoa(x) for x in d),
            "arquivos_da_cvm_lacrados": sum(x["situacao"] == "lacrado" for x in d),
            "arquivos_de_texto_com": dict(textos[loc]["arquivos_de_texto_com"]),
            "arquivos_com_o_autor": textos[loc]["arquivos_com_o_autor"],
        }
    return out


REGISTROS = ("docs/*congelado*.json", "docs/*lista_lacrada*.json", "docs/carimbos/*.txt", "docs/pre-registro*.md",
             "docs/en/pre-registration*.md", "docs/*emenda*.md", "docs/en/*amendment*.md")  # fmt: skip


CAMINHO_CITADO = re.compile(r"(?<![\w/.-])((?:data|docs)/[\w./-]+\.(?:csv|json|md|txt))")


def citacoes(raiz: Path, d: Mapping[str, Any], releases: list[dict[str, Any]],
             arquivos: Mapping[str, list[tuple[str, int, str]]]) -> dict[str, Any]:  # fmt: skip
    """Para cada lugar com dado de pessoa: os registros (congelamentos, listas lacradas, carimbos, pré-registros e
    emendas, na árvore de trabalho, e os arquivos de dados e documentos que eles citam pelo caminho) e as releases que
    citam o nome do lugar, os caminhos dos arquivos com dado de pessoa ou só o SHA-256 deles."""
    textos_reg = {}
    for padrao in REGISTROS:
        for f in sorted(raiz.glob(padrao)):
            textos_reg[f.relative_to(raiz).as_posix()] = f.read_text(encoding="utf-8", errors="replace")
    # Um nível a mais: os arquivos de dados e documentos que os registros citam pelo caminho (por exemplo, o manifesto
    # do estudo 2, registrado pela lista lacrada), porque é por eles que o SHA-256 de um arquivo baixado é citado.
    # Esses só contam para o SHA-256: o nome de um lugar (como "main") e um caminho num arquivo de dados não são
    # citação.
    textos_reg.update({f"releases/{r['tag']}": r["corpo"] for r in releases})
    citados_pelo_caminho = {c for v in textos_reg.values() for c in CAMINHO_CITADO.findall(v)}
    textos_sha = dict(textos_reg)
    for c in sorted(citados_pelo_caminho - set(textos_reg)):
        f = raiz / c
        if f.is_file():
            textos_sha[c] = f.read_text(encoding="utf-8", errors="replace")
    pessoa: dict[str, set[str]] = {}
    for x in d["dados_cvm"]:
        if _arquivo_com_pessoa(x):
            pessoa.setdefault(x["local"], set()).add(x["arquivo"])
    for x in d["textos"]:
        if x["nome_conhecido"]:
            pessoa.setdefault(x["local"], set()).add(x["arquivo"])
    out: dict[str, Any] = {}
    for loc, caminhos in sorted(pessoa.items()):
        nome = loc.removeprefix("tags/")
        busca = re.compile(rf"(?<![\w/.-]){re.escape(nome)}(?![\w-])")
        objs = {cam: o for cam, _, o in arquivos.get(loc, []) if cam in caminhos}
        shas = {cam: hashlib.sha256(blob(raiz, o)).hexdigest() for cam, o in objs.items()}
        out[loc] = {
            "nome": sorted(k for k, v in textos_reg.items() if busca.search(v)),
            "caminhos": sorted(k for k, v in textos_reg.items() if any(c in v for c in caminhos)),
            "sha256": sorted(k for k, v in textos_sha.items() if any(s in v for s in shas.values())),
            "arquivos_com_pessoa": len(caminhos),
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
            "Decisões de Roberto de 21/12/2026: antes de mudar qualquer coisa, varrer o que é público à procura de "
            "nomes e contatos de pessoas físicas (nome, CPF, e-mail ou telefone pessoal). Primeiro o ramo de trabalho, "
            "o site (`gh-pages`, inclusive o texto dos PDFs gerados), o `dados-brutos` e o `estudo-2-dados` (item 2a); "
            "depois, tudo o que o repositório remoto tem: {branches} branches e {tags} tags, na lista que sai do "
            "próprio remoto (resposta ao relatório da noite, item 2). Este documento diz só onde e quanto: arquivo, "
            "tabela, coluna e número de linhas. Nenhum nome, CPF, e-mail ou telefone aparece aqui, no JSON ou no log, "
            "e nada mudou nos lugares varridos. Gerado de `docs/auditoria/varredura_de_nomes.json` por `python -m "
            "chiocca.varredura_de_nomes --documentos`; a varredura (`python -I -m chiocca.varredura_de_nomes varrer`) "
            "rodou em {datas}."
        ),
        "metodo": "## Como foi feita",
        "metodo_itens": [
            "Tudo pelo Git e só para leitura: nenhum arquivo lido foi gravado.",
            "**Os lugares:** todos os branches e todas as tags do remoto, na lista do próprio remoto (`git "
            "ls-remote`). Em cada tag, o conteúdo do commit, que é o que vai no zip automático da release. Cada "
            "arquivo (blob) foi lido uma vez só, mesmo que esteja em muitos lugares. Os quatro lugares varridos em "
            "21/12/2026 não foram varridos de novo e ficam no commit de então; o que o relatório daquele dia chamou de "
            "`main` é o ramo de trabalho (`claude/zen-ride-miwbut`, no commit `9a6e04e`), e aqui leva esse nome; o "
            "`main` do GitHub foi varrido à parte, em 22/12/2026. Os anexos das releases foram conferidos pelo SHA-256 "
            "que o GitHub dá, contra os arquivos varridos.",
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
            "até 31/12/2024, foi refeita em 22/12/2026 e é a que está aqui (os nomes do FCA de 2024 entram no detector "
            "de nome conhecido desde então).",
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
        "resumo": "## Lugares",
        "resumo_intro": (
            "Um lugar por linha: arquivos da CVM varridos, com dado de pessoa e não abertos (lacre); depois, os outros "
            "arquivos com cada sinal e com o nome do autor (que não é achado). A última coluna diz se o lugar tem dado "
            "de pessoa: arquivo da CVM com coluna de pessoa preenchida, nome conhecido ou CPF, ou outro arquivo com "
            "nome conhecido. CPF, e-mail, telefone e CRC fora dos dados da CVM pedem diagnóstico à mão (no ramo de "
            "trabalho, em 21/12/2026, eram números de exemplo e endereços sintéticos dos testes)."
        ),
        "cab_resumo": "| Lugar | Tipo | Commit | Varrido em | CVM varridos | CVM com pessoa | CVM não abertos | Nome "
        "conhecido | Nome possível | CPF | E-mail | Telefone | CRC | Autor | Dado de pessoa |\n| --- | --- | --- | "
        "--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
        "tipos": {"branch": "branch", "tag": "tag"},
        "sim": "**sim**",
        "nao": "não",
        "nenhum": "nenhum arquivo varrido",
        "ninguem": "ninguém",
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
            "Arquivos com nome conhecido, CPF, e-mail, telefone ou CRC (fora os dados da CVM acima; o nome possível, "
            "que é um teto, fica só na tabela dos lugares). Nos lugares de dados e no site, a tabela agrupa por pasta, "
            "trocando os números por `N`. Uma linha junta os lugares em que o mesmo arquivo (ou grupo) tem as mesmas "
            "contagens; a lista arquivo por arquivo e lugar por lugar está no JSON."
        ),
        "cab_textos": "| Arquivo ou grupo | Lugares | Arquivos | Unidade | Nome conhecido | CPF | E-mail | Telefone | "
        "CRC |\n| --- | --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |",
        "releases": "## Releases",
        "releases_intro": (
            "{n} releases, uma por tag. O zip automático de cada release é o conteúdo da tag, varrido acima. Só as "
            "releases com anexo aparecem aqui: cada anexo e o arquivo varrido com o mesmo SHA-256."
        ),
        "cab_releases": "| Release | Anexo | Bytes | Igual a |\n| --- | --- | ---: | --- |",
        "historico": "## Os branches, o histórico do main e os PRs",
        "historico_intro": (
            "Se o commit de cada branch está no histórico do `main` (então apagar o branch não tira nada do que é "
            "público, porque o `main` continua com os mesmos commits) e os PRs que saíram dele. Das {tags} tags, {no} "
            "estão no histórico do `main`."
        ),
        "cab_historico": "| Branch | Commit | No histórico do main | PRs que saíram dele |\n| --- | --- | --- | --- |",
        "novo": "## O histórico novo do `dados-brutos` ({data})",
        "novo_intro": (
            "Por exceção de Roberto à regra de nunca reescrever, só para este branch e só daquela vez, o histórico do "
            "`dados-brutos` foi refeito em {data} sem os {fora} originais com dado de pessoa (BR-19, no [registro de "
            "achados](registro-de-achados.md)). Antes do envio, a mesma varredura rodou nos {n} commits novos "
            "inteiros, arquivo por arquivo, e nas mensagens deles, com os {nomes} nomes conhecidos: nenhuma coluna de "
            "pessoa preenchida e nenhum nome conhecido, CPF, e-mail ou telefone. Os arquivos com CRC são tabelas do "
            'ENET com a conta "Repasse CRC ao Governo", que não é registro de contador. O nome possível é um teto e '
            "marca nomes de contas."
        ),
        "novo_lugar": (
            "O `dados-brutos` da tabela dos lugares foi varrido no commit `{antigo}`, de antes da reescrita, que não "
            "está mais no branch; no lugar dele ficou o `{novo}`."
        ),
        "cab_novo": (
            "| Commit antigo | Commit novo | Arquivos antes | Arquivos depois | CVM varridos | CVM com pessoa | "
            "Nome conhecido | Nome possível | CPF | E-mail | Telefone | CRC | Sinais na mensagem |\n"
            "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"
        ),
        "citacoes": "## Quem cita os lugares com dado de pessoa",
        "citacoes_intro": (
            "Para cada lugar com dado de pessoa: os registros (congelamentos, listas lacradas, carimbos, pré-registros "
            "e emendas, no ramo de trabalho) e as releases que citam o nome do lugar, os caminhos dos arquivos com "
            "dado de pessoa ou só o SHA-256 deles. Para o SHA-256 contam também os arquivos de dados e documentos que "
            "esses registros citam pelo caminho (como o manifesto do estudo 2, registrado pela lista lacrada). O nome "
            'é procurado como palavra: "main" conta também quando o texto usa a palavra inglesa. Uma linha junta os '
            "lugares com as mesmas citações."
        ),
        "cab_citacoes": (
            "| Lugares | Arquivos com dado de pessoa | Citam o nome | Citam os caminhos | Citam o SHA-256 |\n"
            "| --- | ---: | --- | --- | --- |"
        ),
    },
    "en": {
        "titulo": "# Scan for names and contacts of natural persons",
        "intro": (
            "Roberto's decisions of 2026-12-21: before changing anything, scan what is public for names and contacts "
            "of natural persons (name, CPF, personal e-mail or phone). First the working branch, the site "
            "(`gh-pages`, including the text of the generated PDFs), `dados-brutos` and `estudo-2-dados` (item 2a); "
            "then everything the remote repository has: {branches} branches and {tags} tags, in the list that comes "
            "from the remote itself (reply to the evening report, item 2). This document only says where and how "
            "much: file, table, column and number of rows. No name, CPF, e-mail or phone appears here, in the JSON or "
            "in the log, and nothing changed in the scanned places. Generated from "
            "`docs/auditoria/varredura_de_nomes.json` by `python -m chiocca.varredura_de_nomes --documentos`; the scan "
            "(`python -I -m chiocca.varredura_de_nomes varrer`) ran on {datas}."
        ),
        "metodo": "## How it was done",
        "metodo_itens": [
            "Everything through Git and read-only: no file that was read was written.",
            "**The places:** all branches and all tags of the remote, in the list from the remote itself (`git "
            "ls-remote`). In each tag, the content of the commit, which is what goes into the release's automatic zip. "
            "Each file (blob) was read only once, even if it is in many places. The four places scanned on 2026-12-21 "
            "were not scanned again and stay at the commit of that day; what that day's report called `main` is the "
            "working branch (`claude/zen-ride-miwbut`, at commit `9a6e04e`), and here it takes that name; GitHub's "
            "`main` was scanned separately, on 2026-12-22. The release attachments were checked by the SHA-256 GitHub "
            "gives, against the scanned files.",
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
            "2024-12-31, was redone on 2026-12-22 and is the one here (the names of the 2024 FCA have been in the "
            "known-name detector since then).",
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
        "resumo": "## Places",
        "resumo_intro": (
            "One place per row: CVM files scanned, with person data and not opened (seal); then the other files with "
            "each signal and with the author's name (not a finding). The last column says whether the place has person "
            "data: a CVM file with a filled person column, a known name or a CPF, or another file with a known name. "
            "CPF, e-mail, phone and CRC outside the CVM data need a diagnosis by hand (in the working branch, on "
            "2026-12-21, they were example numbers and synthetic test addresses)."
        ),
        "cab_resumo": "| Place | Type | Commit | Scanned on | CVM scanned | CVM with person | CVM not opened | Known "
        "name | Possible name | CPF | E-mail | Phone | CRC | Author | Person data |\n| --- | --- | --- | --- | ---: | "
        "---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
        "tipos": {"branch": "branch", "tag": "tag"},
        "sim": "**yes**",
        "nao": "no",
        "nenhum": "no scanned file",
        "ninguem": "none",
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
            "Files with a known name, CPF, e-mail, phone or CRC (other than the CVM data above; the possible name, "
            "which is a ceiling, is only in the table of places). In the data places and the site, the table groups by "
            "folder, replacing numbers with `N`. A row joins the places where the same file (or group) has the same "
            "counts; the file-by-file and place-by-place list is in the JSON."
        ),
        "cab_textos": "| File or group | Places | Files | Unit | Known name | CPF | E-mail | Phone | CRC |\n"
        "| --- | --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |",
        "releases": "## Releases",
        "releases_intro": (
            "{n} releases, one per tag. Each release's automatic zip is the content of the tag, scanned above. Only "
            "releases with attachments appear here: each attachment and the scanned file with the same SHA-256."
        ),
        "cab_releases": "| Release | Attachment | Bytes | Same as |\n| --- | --- | ---: | --- |",
        "historico": "## The branches, main's history and the PRs",
        "historico_intro": (
            "Whether each branch's commit is in `main`'s history (so deleting the branch removes nothing public, "
            "because `main` keeps the same commits) and the PRs that came from it. Of the {tags} tags, {no} are in "
            "`main`'s history."
        ),
        "cab_historico": "| Branch | Commit | In main's history | PRs from it |\n| --- | --- | --- | --- |",
        "novo": "## The new history of `dados-brutos` ({data})",
        "novo_intro": (
            "As Roberto's exception to the never-rewrite rule, for this branch only and that time only, the history "
            "of `dados-brutos` was remade on {data} without the {fora} originals with personal data (BR-19, in the "
            "[findings register](findings-register.md)). Before the push, the same scan ran over the {n} new commits "
            "in full, file by file, and over their messages, with the {nomes} known names: no filled person column "
            "and no known name, CPF, e-mail or phone. The files with CRC are ENET tables with the account "
            '"Repasse CRC ao Governo" (a transfer to the state government), which is not an accountant\'s '
            "registration. The possible name is a ceiling and marks account names."
        ),
        "novo_lugar": (
            "The `dados-brutos` in the table of places was scanned at commit `{antigo}`, from before the rewrite, "
            "which is no longer in the branch; `{novo}` took its place."
        ),
        "cab_novo": (
            "| Old commit | New commit | Files before | Files after | CVM scanned | CVM with person | Known name | "
            "Possible name | CPF | E-mail | Phone | CRC | Signals in the message |\n"
            "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"
        ),
        "citacoes": "## Who cites the places with person data",
        "citacoes_intro": (
            "For each place with person data: the registries (freezes, sealed lists, timestamps, pre-registrations and "
            "amendments, in the working branch) and the releases that cite the place's name, the paths of the files "
            "with person data or only their SHA-256. For the SHA-256, the data files and documents those registries "
            "cite by path (such as the study 2 manifest, registered by the sealed list) also count. The name is "
            'searched as a word: "main" also counts when the text uses the English word. One row joins the places '
            "with the same citations."
        ),
        "cab_citacoes": "| Places | Files with person data | Cite the name | Cite the paths | Cite the SHA-256 |\n"
        "| --- | ---: | --- | --- | --- |",
    },
}
UNIDADES_EN = {"linhas": "lines", "campos de texto": "text fields", "linhas do texto do PDF": "PDF text lines",
               "parágrafos": "paragraphs"}  # fmt: skip


def grupo(caminho: str) -> str:
    """O caminho com os números de documento, de companhia e as datas trocados por N (para agrupar)."""
    return re.sub(r"\d+", "N", caminho)


def _data(iso: str, lang: str) -> str:
    return iso if lang == "en" else "/".join(reversed(iso.split("-")))


def _lugares(locs: list[str], lang: str) -> str:
    if len(locs) <= 4:
        return ", ".join(locs)
    return f"{len(locs)} {'lugares' if lang == 'pt' else 'places'}"


SEM_GRUPO = ("gh-pages", "dados-brutos", "estudo-2-dados")


def documento(d: Mapping[str, Any], lang: str) -> str:
    t = TEXTO[lang]
    runs = d["varreduras"]
    datas = (" e " if lang == "pt" else " and ").join(_data(v["data"], lang) for v in runs)
    nomes = (" e " if lang == "pt" else " and ").join(
        f"{_n(v['nomes_conhecidos'], lang)} ({_data(v['data'], lang)})" for v in runs
    )
    foras = (" e " if lang == "pt" else " and ").join(f"{_n(v['nomes_fora'], lang)}" for v in runs)
    n_branches = sum(1 for k in d["commits"] if d["tipos"][k] == "branch")
    n_tags = len(d["commits"]) - n_branches
    out = [t["titulo"], "", t["intro"].format(datas=datas, branches=n_branches, tags=n_tags), "", t["metodo"], ""]
    out += [f"- {x.format(nomes=nomes, fora=foras)}" for x in t["metodo_itens"]]
    out += ["", t["resumo"], "", t["resumo_intro"], "", t["cab_resumo"]]
    for loc, sha in d["commits"].items():
        r = d["resumo"][loc]
        tipo = t["tipos"][d["tipos"][loc]]
        vals = [r["arquivos_da_cvm_varridos"], r["arquivos_da_cvm_com_pessoa"], r["arquivos_da_cvm_lacrados"]]
        vals += [r["arquivos_de_texto_com"][s] for s in SINAIS] + [r["arquivos_com_o_autor"]]
        marca = t["sim"] if com_pessoa(r) else t["nao"]
        out.append(f"| {loc} | {tipo} | `{sha[:7]}` | {_data(d['datas'][loc], lang)} | "
                   + " | ".join(_n(v, lang) for v in vals) + f" | {marca} |")  # fmt: skip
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
    fortes = [s for s in SINAIS if s != "nome_possivel"]
    por_lugar: dict[tuple[str, str, str], list[int]] = {}
    for x in d["textos"]:
        if not any(x[s] for s in fortes):
            continue
        g = grupo(x["arquivo"]) if x["local"] in SEM_GRUPO else x["arquivo"]
        acc = por_lugar.setdefault((x["local"], g, x["unidade"]), [0] * (1 + len(fortes)))
        acc[0] += 1
        for i, s in enumerate(fortes):
            acc[1 + i] += x[s]
    linhas_txt: dict[tuple[str, str, tuple[int, ...]], list[str]] = {}
    for (loc, g, unidade), acc in por_lugar.items():
        linhas_txt.setdefault((g, unidade, tuple(acc)), []).append(loc)
    for (g, unidade, soma_), locs in sorted(linhas_txt.items()):
        un = unidade if lang == "pt" else UNIDADES_EN[unidade]
        out.append(f"| `{g}` | {_lugares(locs, lang)} | {_n(soma_[0], lang)} | {un} | "
                   + " | ".join(_n(n, lang) for n in soma_[1:]) + " |")  # fmt: skip
    out += ["", t["releases"], "", t["releases_intro"].format(n=_n(len(d["releases"]), lang)), "", t["cab_releases"]]
    for r in d["releases"]:
        for a in r["anexos"]:
            igual = ", ".join(f"`{x}`" for x in a["igual_a"][:2]) + (" …" if len(a["igual_a"]) > 2 else "")
            out.append(f"| {r['tag']} | `{a['nome']}` | {_n(a['bytes'], lang)} | {igual or t['nenhum']} |")
    h = d.get("historico") or {}
    if h:
        tags = [loc for loc, tipo in d["tipos"].items() if tipo == "tag"]
        no = sum(1 for loc in tags if h[loc]["no_historico_do_main"])
        out += ["", t["historico"], "", t["historico_intro"].format(tags=_n(len(tags), lang), no=_n(no, lang)), "",
                t["cab_historico"]]  # fmt: skip
        for loc, tipo in d["tipos"].items():
            if tipo == "branch":
                prs = ", ".join(f"#{n}" for n in h[loc]["prs"]) or "—"
                sim = t["sim"].strip("*") if h[loc]["no_historico_do_main"] else t["nao"]
                out.append(f"| {loc} | `{d['commits'][loc][:7]}` | {sim} | {prs} |")
    if hn := d.get("historico_novo"):  # a reescrita do histórico do dados-brutos (exceção de Roberto de 25/12/2026)
        out += ["", t["novo"].format(data=_data(hn["data"], lang)), "", t["novo_intro"].format(
            data=_data(hn["data"], lang), fora=_n(hn["originais_fora"], lang), n=_n(len(hn["commits"]), lang),
            nomes=_n(hn["nomes_conhecidos"], lang),
        )]  # fmt: skip
        antigo = d["commits"].get(hn["branch"], "")
        if novo := {c["antigo"]: c["novo"] for c in hn["commits"]}.get(antigo):
            out += ["", t["novo_lugar"].format(antigo=antigo[:7], novo=novo[:7])]
        out += ["", t["cab_novo"]]
        for c in hn["commits"]:
            vals = [c["arquivos_antes"], c["arquivos_depois"], c["arquivos_da_cvm_varridos"],
                    c["arquivos_da_cvm_com_pessoa"]]  # fmt: skip
            vals += [c["arquivos_de_texto_com"][s] for s in SINAIS] + [c["sinais_na_mensagem"]]
            out.append(f"| `{c['antigo'][:7]}` | `{c['novo'][:7]}` | " + " | ".join(_n(v, lang) for v in vals) + " |")
    out += ["", t["citacoes"], "", t["citacoes_intro"], "", t["cab_citacoes"]]
    grupos: dict[tuple[Any, ...], list[str]] = {}
    for loc, c in d["citacoes"].items():
        chave = (c["arquivos_com_pessoa"], *(tuple(c[k]) for k in ("nome", "caminhos", "sha256")))
        grupos.setdefault(chave, []).append(loc)
    for (n, *listas), locs in grupos.items():
        cols = [", ".join(f"`{x}`" for x in lista) or t["ninguem"] for lista in listas]
        out.append(f"| {', '.join(locs)} | {_n(n, lang)} | " + " | ".join(cols) + " |")
    return "\n".join(out) + "\n"


def escreve_documentos(raiz: Path = RAIZ) -> None:
    d = le(raiz)
    for lang, caminho in DOCS.items():
        (raiz / caminho).write_text(documento(d, lang), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("comando", nargs="?", choices=["varrer", "citacoes"])
    p.add_argument("--documentos", action="store_true")
    a = p.parse_args(argv)
    if a.comando == "varrer":
        _git(RAIZ, "fetch", "-q", "origin", "+refs/heads/*:refs/remotes/origin/*", "+refs/tags/*:refs/tags/*")
        anterior = le() if (RAIZ / JSON).exists() else None
        d = varrer(log=lambda s: print(s, file=sys.stderr), anterior=anterior, releases=releases_do_github())
        d["historico"] = historico_dos_lugares(RAIZ, d["commits"], prs_do_github())
        if anterior and "historico_novo" in anterior:  # a varredura do histórico reescrito, feita uma vez
            d["historico_novo"] = anterior["historico_novo"]
        grava(d)
    if a.comando == "citacoes":  # só as citações, sobre os lugares já varridos (cada um no commit em que foi varrido)
        d = le()
        arquivos = {loc: arquivos_do_ref(RAIZ, sha) for loc, sha in d["commits"].items()}
        d["citacoes"] = citacoes(RAIZ, d, releases_do_github(), arquivos)
        d["historico"] = historico_dos_lugares(RAIZ, d["commits"], prs_do_github())
        grava(d)
    if a.comando in ("varrer", "citacoes") or a.documentos:
        escreve_documentos()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
