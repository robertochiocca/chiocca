"""As versões sem nomes dos arquivos da CVM que o estudo 1 lê (opção A do BR-19, decisão de Roberto em resposta ao
relatório de 21/12/2026, à noite).

Só a DFP, o FCA e o cadastro têm versão sem nomes, e só as cópias que o estudo 1 lê; desde 25/12/2026, também o ITR de
2011 a 2023 (os dados novos, item 5 da decisão de Roberto de 25/12/2026), que tem as tabelas da DFP, a mesma regra e
mais uma, a do nome das contas (abaixo). Em cada tabela, ficam vazias as colunas da lista fixa `REGRA`:

- as colunas de pessoa que a varredura de nomes conta (nome, CPF, e-mail e telefone), inteiras: inclusive as linhas de
  pessoa jurídica e as indeterminadas das colunas que trazem pessoa física ou jurídica (o auditor);
- o endereço de quem é pessoa (o responsável do cadastro, o diretor de relações com investidores e o contato do
  departamento de acionistas do FCA): logradouro, complemento, bairro e CEP;
- as colunas de texto livre em que a varredura achou nome conhecido, CPF, e-mail, telefone ou registro no CRC (o texto
  do parecer do auditor na DFP, os canais de divulgação, os e-mails das companhias e a página na internet);
- todo logradouro.

Fora da lista fica só o nome das contas da DFP (`DS_CONTA`): ali, o único sinal da varredura é a sigla CRC no nome de
contas ("Conta de Resultados a Compensar", "Repasse CRC ao Governo do Estado do Paraná"), conferido à mão; o estudo 1
lê as contas. No ITR, a varredura de 25/12/2026 achou nome de pessoa no nome de uma conta escrita pela companhia: ali, o
nome da conta só fica nas padronizadas da CVM (`REGRA_POR_LINHA`: `ST_CONTA_FIXA` igual a "S"), que são uma lista
fechada; o código e o valor de todas ficam.

Nada mais muda: as mesmas linhas, as mesmas colunas, o mesmo separador, a mesma quebra de linha e, em cada campo que
fica, os mesmos bytes (a codificação não é refeita); nos zips, os mesmos membros, na mesma ordem e com a mesma data.
O arquivo da CVM não usa aspas: cada linha tem exatamente os campos do cabeçalho, separados por ponto e vírgula, e uma
linha que não tenha para a geração. `confere` lê o original e a versão sem nomes como o estudo 1 lê (pandas, com o
padrão de aspas) e como os leitores versionados leem (sem aspas), e para se alguma coluna fora da lista mudar; o ITR,
que o estudo 1 não lê, só sem aspas, e as contas dele, linha a linha.

A cadeia (decisão de Roberto em resposta ao relatório de 21/12/2026, à noite): o original fica só no
`chiocca-dados-privados`; a versão sem nomes, no `dados-brutos`; e o inventário dos dados brutos registra, para cada
arquivo, o SHA-256 do original, este script (pelo SHA-256) e o SHA-256 da versão sem nomes. Os outros arquivos com
dado de pessoa (`com_pessoa`: o FRE, o IPE, o texto do relatório do auditor do ENET, a resolução em .docx e os
arquivos da DFP, do FCA e do cadastro que o estudo 1 não lê) vão só para o privado, sem versão pública.

Os arquivos baixados são dados não confiáveis: rodar com `python -I`, com os arquivos numa pasta separada.

    python -I -m chiocca.sem_nomes gerar ORIGINAL DESTINO
    python -I -m chiocca.sem_nomes guardar --dados-brutos CÓPIA --privados CLONE --data AAAA-MM-DD
    python -I -m chiocca.sem_nomes apagar --dados-brutos CÓPIA --privados CLONE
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
import zipfile
from collections.abc import Mapping, Sequence
from datetime import datetime, timezone
from fnmatch import fnmatchcase
from pathlib import Path, PurePosixPath
from typing import Any

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
CONJUNTOS = ("cad", "dfp", "fca", "itr")  # os que o estudo 1 lê e o ITR; o FRE, o IPE e o resto, só no privado
PASTA_SEM_NOMES = "cvm/sem-nomes"  # no `dados-brutos`: cvm/sem-nomes/<conjunto>/<data em que foi gerada>/
DADOS_ABERTOS_NO_PRIVADO = "cvm/dados-abertos"  # no privado: cvm/dados-abertos/<conjunto>/<data do download>/
TEXTOS_NO_PRIVADO = "cvm/enet-textos"  # no privado: o texto do relatório do auditor, por data do download
LEGISLACAO_NO_PRIVADO = "cvm/legislacao"
PASTA_DO_CONJUNTO = {"cad": "cadastro", "dfp": "dfp", "fca": "fca", "fre": "fre", "ipe": "ipe", "itr": "itr"}
INVENTARIO = "docs/auditoria/inventario_dados_brutos.json"
ESTUDO_1 = "docs/auditoria/reproducao_estudo_1.json"  # as entradas registradas do estudo 1
COLUNAS_DO_MANIFESTO = ("caminho", "arquivo", "url", "baixado_em_utc", "fonte_da_hora", "bytes", "sha256", "onde",
                        "registrado_em", "nota")  # fmt: skip
DATA = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
# Os arquivos com dado de pessoa física (varredura de nomes de 21/12/2026): os dados abertos da CVM com colunas de
# pessoa (não os metadados nem o dicionário do FCA), o texto do relatório do auditor do ENET e a resolução em .docx.
DADO_DA_CVM = re.compile(r"(?:^|/)(?:(cad)_cia_aberta\.csv|(dfp|fca|fre|ipe|itr)_cia_aberta_[0-9]{4}\.zip)$")
TEXTO_DO_ENET = re.compile(r"(?:^|/)enet_[0-9]+_relatorio\.txt$")
DOCX = re.compile(r"(?:^|/)[^/]+\.docx$")

# Tabela (o nome do membro sem o ano) -> as colunas que ficam vazias.
REGRA: dict[str, tuple[str, ...]] = {
    "cad_cia_aberta": (
        "LOGRADOURO", "EMAIL", "RESP", "LOGRADOURO_RESP", "COMPL_RESP", "BAIRRO_RESP", "CEP_RESP", "DDD_TEL_RESP",
        "TEL_RESP", "DDD_FAX_RESP", "FAX_RESP", "EMAIL_RESP", "CNPJ_AUDITOR", "AUDITOR",
    ),
    "dfp_cia_aberta_parecer": ("TXT_PARECER_DECL",),
    "fca_cia_aberta_auditor": ("Auditor", "CPF_CNPJ_Auditor", "Responsavel_Tecnico", "CPF_Responsavel_Tecnico"),
    "fca_cia_aberta_canal_divulgacao": ("Canal_Divulgacao",),
    "fca_cia_aberta_departamento_acionistas": (
        "Contato", "Logradouro", "Complemento", "Bairro", "CEP", "DDI_Telefone", "DDD_Telefone", "Telefone",
        "DDI_Fax", "DDD_Fax", "Fax", "Email",
    ),
    "fca_cia_aberta_dri": (
        "Responsavel", "CPF_Responsavel", "Logradouro", "Complemento", "Bairro", "CEP", "DDI_Telefone",
        "DDD_Telefone", "Telefone", "DDI_Fax", "DDD_Fax", "Fax", "Email",
    ),
    "fca_cia_aberta_endereco": ("Logradouro", "Email"),
    "fca_cia_aberta_escriturador": ("Logradouro", "Email"),
    "fca_cia_aberta_geral": ("Pagina_Web",),
    "itr_cia_aberta_parecer": ("TXT_PARECER_DECL",),
}  # fmt: skip
# Tabela -> (a coluna que fica vazia, a coluna da condição, o valor com que ela fica como está).
REGRA_POR_LINHA: dict[str, tuple[str, str, str]] = {"itr_cia_aberta_*": ("DS_CONTA", "ST_CONTA_FIXA", "S")}
# O sinal da varredura que não é dado de pessoa (conferido à mão): a sigla CRC no nome das contas da DFP.
FALSOS_POSITIVOS: dict[str, tuple[str, ...]] = {"dfp_cia_aberta_*": ("DS_CONTA",)}


class ArquivoForaDoFormato(ValueError):
    """Uma linha com outro número de campos que o cabeçalho, ou um arquivo sem versão sem nomes."""


def tabela(membro: str) -> str:
    """O nome da tabela, sem o ano nem a extensão: `fca_cia_aberta_dri_2015.csv` -> `fca_cia_aberta_dri`."""
    return re.sub(r"(_\d{4})?\.csv$", "", Path(membro).name)


def conjunto(nome: str) -> str:
    c = Path(nome).name.split("_")[0]
    if c not in CONJUNTOS:
        raise ArquivoForaDoFormato(f"{nome}: só a DFP, o ITR, o FCA e o cadastro têm versão sem nomes")
    return c


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _cabecalho(bruto: bytes) -> list[str]:
    return [c.decode("latin1") for c in bruto.split(b"\n", 1)[0].removesuffix(b"\r").split(b";")]


def regra_por_linha(membro: str, bruto: bytes) -> tuple[str, str, str] | None:
    """A regra por linha da tabela, se ela tiver a coluna e a condição (as contas do ITR; o resto do zip não tem)."""
    for padrao, regra in REGRA_POR_LINHA.items():
        if fnmatchcase(tabela(membro), padrao) and {regra[0], regra[1]} <= set(_cabecalho(bruto)):
            return regra
    return None


def esvazia(bruto: bytes, colunas: Sequence[str], nome: str = "",
            por_linha: tuple[str, str, str] | None = None) -> tuple[bytes, dict[str, int]]:  # fmt: skip
    """Esvazia as colunas pedidas (as que o cabeçalho tiver) e, com `por_linha`, a coluna dela nas linhas em que a
    condição não vale; devolve os bytes novos e, por coluna, quantos campos preenchidos ficaram vazios. Cada linha
    física é uma linha da tabela, com os campos separados por `;`."""
    linhas = bruto.split(b"\n")
    cab = linhas[0].removesuffix(b"\r").split(b";")
    nomes = [c.decode("latin1") for c in cab]
    idx = [i for i, c in enumerate(nomes) if c in colunas]
    contagem = {nomes[i]: 0 for i in idx}
    alvo = condicao = -1
    fica = b""
    if por_linha:
        alvo, condicao, fica = nomes.index(por_linha[0]), nomes.index(por_linha[1]), por_linha[2].encode("latin1")
        contagem[por_linha[0]] = 0
    out = [linhas[0]]
    for n, linha in enumerate(linhas[1:], start=2):
        if not linha:
            out.append(linha)
            continue
        cr = linha.endswith(b"\r")
        campos = linha.removesuffix(b"\r").split(b";")
        if len(campos) != len(cab):
            raise ArquivoForaDoFormato(f"{nome}: a linha {n} tem {len(campos)} campos, e o cabeçalho, {len(cab)}")
        for i in idx:
            if campos[i]:
                contagem[nomes[i]] += 1
                campos[i] = b""
        if por_linha and campos[condicao] != fica and campos[alvo]:
            contagem[nomes[alvo]] += 1
            campos[alvo] = b""
        out.append(b";".join(campos) + (b"\r" if cr else b""))
    return b"\n".join(out), contagem


def sem_nomes(nome: str, bruto: bytes) -> tuple[bytes, dict[str, dict[str, int]]]:
    """A versão sem nomes de um arquivo da DFP, do ITR, do FCA ou do cadastro, e o que ficou vazio (tabela -> coluna ->
    campos). Num zip, só os membros com regra mudam; os outros são copiados byte a byte."""
    conjunto(nome)
    if not nome.endswith(".zip"):
        novo, cont = esvazia(bruto, REGRA.get(tabela(nome), ()), nome)
        return novo, ({tabela(nome): cont} if cont else {})
    saida, relato = io.BytesIO(), {}
    with zipfile.ZipFile(io.BytesIO(bruto)) as zin, zipfile.ZipFile(saida, "w") as zout:
        for info in zin.infolist():
            dados = zin.read(info)
            regra, por_linha = REGRA.get(tabela(info.filename), ()), regra_por_linha(info.filename, dados)
            if regra or por_linha:
                dados, cont = esvazia(dados, regra, f"{nome}:{info.filename}", por_linha)
                relato[tabela(info.filename)] = cont
            membro = zipfile.ZipInfo(info.filename, date_time=info.date_time)
            membro.compress_type = info.compress_type
            membro.create_system = info.create_system
            membro.external_attr = info.external_attr
            membro.comment = info.comment
            zout.writestr(membro, dados)
    return saida.getvalue(), relato


def _membros(nome: str, bruto: bytes) -> dict[str, bytes]:
    if not nome.endswith(".zip"):
        return {Path(nome).name: bruto}
    with zipfile.ZipFile(io.BytesIO(bruto)) as z:
        return {i.filename: z.read(i) for i in z.infolist()}


def _le(b: bytes, aspas: int) -> pd.DataFrame:
    return pd.read_csv(io.BytesIO(b), sep=";", encoding="latin1", dtype=str, quoting=aspas, keep_default_na=False)


def _confere_linhas(membro: str, a: bytes, b: bytes, regra: tuple[str, str, str]) -> dict[str, Any]:
    """A tabela com regra por linha, conferida linha a linha: a coluna está vazia onde a condição não vale, igual onde
    vale, e nenhum outro byte mudou."""
    coluna, condicao, fica = regra
    la, lb, cab = a.split(b"\n"), b.split(b"\n"), _cabecalho(a)
    if len(la) != len(lb) or la[0] != lb[0]:
        raise AssertionError(f"{membro}: a linha do cabeçalho ou o número de linhas mudou")
    i, c, valor, linhas = cab.index(coluna), cab.index(condicao), fica.encode("latin1"), 0
    for n, (x, y) in enumerate(zip(la[1:], lb[1:], strict=True), start=2):
        if not x and not y:
            continue
        linhas += 1
        campos = x.removesuffix(b"\r").split(b";")
        if campos[c] != valor:
            campos[i] = b""
        if y != b";".join(campos) + (b"\r" if x.endswith(b"\r") else b""):
            raise AssertionError(f"{membro}: a linha {n} não é a do original com a regra por linha")
    return {"linhas": linhas, "colunas": len(cab), "vazias": [coluna]}


def confere(nome: str, original: bytes, novo: bytes) -> dict[str, Any]:
    """Para se a versão sem nomes não for o original com as colunas da regra vazias: os mesmos membros na mesma ordem,
    as mesmas linhas e colunas, as colunas da regra vazias e as outras iguais, lidas como o estudo 1 lê (pandas, com o
    padrão de aspas) e como os leitores versionados leem (sem aspas); o ITR, só sem aspas, e as contas dele, linha a
    linha. Devolve as contagens, sem nenhum valor."""
    a, b = _membros(nome, original), _membros(nome, novo)
    if list(a) != list(b):
        raise AssertionError(f"{nome}: os membros mudaram")
    out: dict[str, Any] = {}
    aspas_lidas = (csv.QUOTE_NONE,) if conjunto(nome) == "itr" else (csv.QUOTE_MINIMAL, csv.QUOTE_NONE)
    for membro in a:
        regra, por_linha = REGRA.get(tabela(membro), ()), regra_por_linha(membro, a[membro])
        if por_linha:
            out[tabela(membro)] = _confere_linhas(f"{nome}:{membro}", a[membro], b[membro], por_linha)
            continue
        if not regra:
            if a[membro] != b[membro]:
                raise AssertionError(f"{nome}:{membro} mudou sem regra")
            continue
        for aspas in aspas_lidas:
            x, y = _le(a[membro], aspas), _le(b[membro], aspas)
            if list(x.columns) != list(y.columns) or len(x) != len(y):
                raise AssertionError(f"{nome}:{membro}: as linhas ou as colunas mudaram")
            vazias = [c for c in x.columns if c in regra]
            fica = [c for c in x.columns if c not in regra]
            if not x[fica].equals(y[fica]):
                raise AssertionError(f"{nome}:{membro}: uma coluna fora da regra mudou")
            if vazias and (y[vazias] != "").any().any():
                raise AssertionError(f"{nome}:{membro}: uma coluna da regra não ficou vazia")
        out[tabela(membro)] = {"linhas": len(x), "colunas": len(x.columns), "vazias": vazias}
    return out


def gerar(original: Path, destino: Path) -> dict[str, Any]:
    """Gera, confere duas vezes (a mesma saída nas duas) e grava a versão sem nomes. Devolve só contagens e SHA-256."""
    bruto = original.read_bytes()
    novo, relato = sem_nomes(original.name, bruto)
    if sem_nomes(original.name, bruto)[0] != novo:
        raise AssertionError(f"{original.name}: a geração não deu os mesmos bytes duas vezes")
    tabelas = confere(original.name, bruto, novo)
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_bytes(novo)
    return {"arquivo": original.name, "sha256_original": sha256(bruto), "bytes_original": len(bruto),
            "sha256": sha256(novo), "bytes": len(novo), "esvaziados": relato, "tabelas": tabelas}  # fmt: skip


def com_pessoa(caminho: str) -> bool:
    """O arquivo traz dado de pessoa física e por isso só vai para o privado (a versão sem nomes, quando houver, vai
    para o `dados-brutos`, em `cvm/sem-nomes/`, e não conta aqui)."""
    if caminho.startswith(f"{PASTA_SEM_NOMES}/"):
        return False
    return bool(DADO_DA_CVM.search(caminho) or TEXTO_DO_ENET.search(caminho) or DOCX.search(caminho))


def no_privado(caminho: str) -> str:
    """Onde o original fica no `chiocca-dados-privados`, pela função (mapa dos arquivos), com a data do download."""
    nome = PurePosixPath(caminho).name
    datas = [x for x in caminho.split("/") if DATA.fullmatch(x)]
    if not datas or not com_pessoa(caminho):
        raise ArquivoForaDoFormato(f"{caminho}: sem a data do download ou sem dado de pessoa")
    if TEXTO_DO_ENET.search(caminho):
        return f"{TEXTOS_NO_PRIVADO}/{datas[0]}/{nome}"
    if DOCX.search(caminho):
        return f"{LEGISLACAO_NO_PRIVADO}/{datas[0]}/{nome}"
    m = DADO_DA_CVM.search(caminho)
    assert m is not None
    return f"{DADOS_ABERTOS_NO_PRIVADO}/{PASTA_DO_CONJUNTO[m.group(1) or m.group(2)]}/{datas[0]}/{nome}"


def caminho_sem_nomes(nome: str, data: str) -> str:
    """Onde a versão sem nomes fica no `dados-brutos`: pela função, com a data em que foi gerada."""
    return f"{PASTA_SEM_NOMES}/{PASTA_DO_CONJUNTO[conjunto(nome)]}/{data}/{nome}"


def _manifesto(dados_brutos: Path) -> list[dict[str, str]]:
    with (dados_brutos / "manifesto.csv").open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _acrescenta(dados_brutos: Path, linha: Mapping[str, Any]) -> None:
    p = dados_brutos / "manifesto.csv"
    texto = p.read_bytes()
    cabecalho = tuple(next(csv.reader([texto.split(b"\n", 1)[0].decode()])))
    if not texto.endswith(b"\n") or cabecalho != COLUNAS_DO_MANIFESTO:
        raise SystemExit("sem nomes: o manifesto do dados-brutos não tem as colunas esperadas")
    with p.open("a", encoding="utf-8", newline="") as f:
        csv.DictWriter(f, fieldnames=list(COLUNAS_DO_MANIFESTO), lineterminator="\n").writerow(
            {c: linha.get(c, "") for c in COLUNAS_DO_MANIFESTO}
        )


def _le_conferido(p: Path, sha: str) -> bytes:
    """Os bytes de um arquivo guardado, só com o SHA-256 conferido (guardar sem abrir não é ler)."""
    if not p.is_file():
        raise SystemExit(f"sem nomes: {p} não existe")
    b = p.read_bytes()
    if sha256(b) != sha:
        raise SystemExit(f"sem nomes: {p} não tem o SHA-256 do manifesto")
    return b


def guardar(dados_brutos: Path, privados: Path, data: str, entradas: Sequence[Mapping[str, Any]],
            agora: str | None = None) -> dict[str, Any]:  # fmt: skip
    """Copia para o privado, com o SHA-256 conferido, cada arquivo com dado de pessoa do `dados-brutos`, com a linha
    no manifesto do `dados-brutos` que diz onde está; e gera a versão sem nomes de cada entrada do estudo 1 no
    `dados-brutos`, com a linha no manifesto. Nada sai do `dados-brutos` aqui (isso é `apagar`, num commit novo).
    Devolve a cadeia (só caminhos, contagens e SHA-256)."""
    agora = agora or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    if agora[:10] != data:
        raise SystemExit(
            f"sem nomes: a pasta da versão sem nomes é a do dia em que é gerada ({agora[:10]}), não {data}"
        )
    linhas = _manifesto(dados_brutos)
    ja = {(r["sha256"], r["onde"]) for r in linhas}
    copiados = []
    for r in linhas:
        if r["onde"] != "dados-brutos" or not r["caminho"] or not com_pessoa(r["caminho"]):
            continue
        b = _le_conferido(dados_brutos / r["caminho"], r["sha256"])
        destino = no_privado(r["caminho"])
        p = privados / destino
        if p.exists():
            _le_conferido(p, r["sha256"])
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(b)
            _le_conferido(p, r["sha256"])
        onde = f"chiocca-dados-privados: {destino}"
        if (r["sha256"], onde) not in ja:
            _acrescenta(dados_brutos, {**r, "caminho": "", "onde": onde, "registrado_em": INVENTARIO,
                                       "nota": f"original de {r['caminho']} (dado de pessoa, BR-19): no privado desde "
                                               f"{data}, copiado com o SHA-256 conferido; sai do dados-brutos num "
                                               "commit novo, sem reescrever o histórico"})  # fmt: skip
            ja.add((r["sha256"], onde))
        copiados.append({"caminho": r["caminho"], "privado": destino, "sha256": r["sha256"], "bytes": int(r["bytes"])})
    por_caminho = {r["caminho"]: r for r in linhas if r["caminho"]}
    cadeia = []
    for e in entradas:
        r = por_caminho[e["caminho"]]
        original = dados_brutos / e["caminho"]
        _le_conferido(original, e["sha256"])
        destino = caminho_sem_nomes(e["arquivo"], data)
        g = gerar(original, dados_brutos / destino)
        if (g["sha256"], "dados-brutos") not in ja:
            _acrescenta(dados_brutos, {
                "caminho": destino, "arquivo": e["arquivo"], "url": "", "baixado_em_utc": agora,
                "fonte_da_hora": "a hora de gravação da versão sem nomes (não é download); o original foi baixado em "
                                 f"{r['baixado_em_utc']} de {r['url']}",
                "bytes": g["bytes"], "sha256": g["sha256"], "onde": "dados-brutos", "registrado_em": INVENTARIO,
                "nota": f"versão sem nomes de {e['caminho']} (SHA-256 {e['sha256']}), pela regra de "
                        "chiocca/sem_nomes.py (BR-19, opção A); o original fica só no chiocca-dados-privados",
            })  # fmt: skip
            ja.add((g["sha256"], "dados-brutos"))
        cadeia.append({"arquivo": e["arquivo"],
                       "original": {"sha256": e["sha256"], "bytes": g["bytes_original"], "dados_brutos": e["caminho"],
                                    "privado": no_privado(e["caminho"])},
                       "sem_nomes": {"caminho": destino, "sha256": g["sha256"], "bytes": g["bytes"]},
                       "esvaziados": g["esvaziados"]})  # fmt: skip
    return {"data": data, "script": script(), "cadeia": cadeia, "copiados": copiados}


def apagar(dados_brutos: Path, privados: Path) -> list[dict[str, Any]]:
    """Tira do `dados-brutos` (git rm, num commit novo, sem reescrever o histórico) cada arquivo com dado de pessoa que
    já tem a cópia no privado, com o SHA-256 conferido e a linha no manifesto que diz onde está."""
    linhas = _manifesto(dados_brutos)
    no_priv = {(r["sha256"], r["onde"].removeprefix("chiocca-dados-privados: "))
               for r in linhas if r["onde"].startswith("chiocca-dados-privados: ")}  # fmt: skip
    saem: list[dict[str, Any]] = []
    for r in linhas:
        if r["onde"] != "dados-brutos" or not r["caminho"] or not com_pessoa(r["caminho"]):
            continue
        if not (dados_brutos / r["caminho"]).exists():
            continue
        destino = no_privado(r["caminho"])
        if (r["sha256"], destino) not in no_priv:
            raise SystemExit(f"sem nomes: {r['caminho']} sem a linha do privado no manifesto; nada foi apagado")
        _le_conferido(privados / destino, r["sha256"])
        saem.append({"caminho": r["caminho"], "privado": destino, "sha256": r["sha256"], "bytes": int(r["bytes"])})
    for s in saem:
        subprocess.run(["git", "-C", str(dados_brutos), "rm", "-q", "--", s["caminho"]], check=True)
    return saem


def script() -> dict[str, str]:
    """Este script, pelo SHA-256 dos bytes, para a cadeia do inventário."""
    p = Path(__file__)
    return {"caminho": "chiocca/sem_nomes.py", "sha256": sha256(p.read_bytes())}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="comando", required=True)
    g = sub.add_parser("gerar", help="gera a versão sem nomes de um arquivo")
    g.add_argument("original", type=Path)
    g.add_argument("destino", type=Path)
    for nome in ("guardar", "apagar"):
        s = sub.add_parser(nome)
        s.add_argument("--dados-brutos", type=Path, required=True)
        s.add_argument("--privados", type=Path, required=True)
        if nome == "guardar":
            s.add_argument("--data", required=True)
            s.add_argument("--saida", type=Path, required=True, help="o JSON da cadeia (fora do repositório)")
    a = ap.parse_args(argv)
    if a.comando == "gerar":
        r = gerar(a.original, a.destino)
        print(f"{r['arquivo']}: {r['sha256_original']} -> {r['sha256']}")
    elif a.comando == "guardar":
        entradas = json.loads((RAIZ / ESTUDO_1).read_text(encoding="utf-8"))["entradas"]
        c = guardar(a.dados_brutos, a.privados, a.data, entradas)
        a.saida.write_text(json.dumps(c, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"{len(c['copiados'])} originais no privado; {len(c['cadeia'])} versões sem nomes no dados-brutos")
    else:
        saem = apagar(a.dados_brutos, a.privados)
        print(f"{len(saem)} arquivos saíram do dados-brutos (git rm, sem commit)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
