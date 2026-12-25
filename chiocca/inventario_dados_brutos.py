"""O inventário dos SHA-256 citados no repositório e a trava dos dados brutos.

Decisão de Roberto de 14/12/2026: o projeto registrava o SHA-256 de cada arquivo baixado, mas não guardava os bytes, e
a CVM serve só a versão do dia; as cópias de 07/11/2026 de cinco entradas do BR-EXP-001 se perderam assim. Desde então:

- todo download é guardado no branch órfão `dados-brutos` no mesmo dia, antes de ser usado, com o manifesto
  (`manifesto.csv`): os guardados até 15/12/2026 em `brutos/<data do download>/<nome>`; os de agora em diante, na
  estrutura por fonte e conjunto do mapa dos arquivos (`docs/mapa_dos_arquivos.json`), à medida que cada comando passa
  a gravar nela (os dados abertos da CVM em `cvm/dados-abertos/<conjunto>/<data do download>/`, mudança b; o ENET em
  `cvm/enet/tabelas/` e `cvm/enet/textos/`, mudança a); os PDFs ficam no repositório privado `chiocca-dados-privados`
  (desde a mudança e, em `cvm/ipe-documentos/` e `cvm/enet-documentos/`), e o manifesto diz onde;
- o inventário (`docs/auditoria/inventario_dados_brutos.json`, com os documentos em PT e EN gerados daqui) diz, para
  cada SHA-256 citado no repositório, onde está a cópia ou se ela se perdeu, e o que cada perdido afeta;
- a trava (`problemas_da_trava`, chamada pelo teste) falha se um arquivo versionado citar um SHA-256 que não esteja no
  manifesto do `dados-brutos` nem nos do `estudo-2-dados`, a não ser que ele seja de um arquivo versionado no próprio
  Git (código, listas, documentos), esteja na lista fixa de exceções de antes de 14/12/2026, que só diminui, ou esteja
  declarado no inventário como gerado pelo código ou como lista lacrada. Os manifestos (`data/*manifesto*.csv`) não
  aceitam declaração: todo SHA-256 deles é de arquivo baixado;
- um perdido que não muda com o tempo, baixado de novo com os mesmos bytes (`chiocca.recuperacao`, decisão de Roberto
  de 15/12/2026), é guardado no mesmo dia, marcado como recuperado (`recuperado_em`) e sai da lista de exceções.
- o ENET (achado BR-18, decisão de Roberto de 15/12/2026): todo download do ENET passa pelo `chiocca.enet_guardado`,
  que guarda no `dados-brutos` no mesmo dia, antes do uso, e registra no manifesto versionado `data/enet_manifesto.csv`;
  a trava confere cada linha dele com o manifesto do branch (mesmo caminho, SHA-256, bytes e hora, a pasta e o commit
  que trouxe o arquivo no dia do download) e confere que, fora do código registrado, só as rotas de `ROTAS_DO_ENET`
  chamam o download do ENET.
- o privado (mudança d do mapa dos arquivos, decisão de Roberto de 15/12/2026): o que os comandos congelados gravam no
  ambiente (os downloads da SEC e o resultado por companhia) é guardado no mesmo dia por `chiocca.guarda_privado`, que
  põe os downloads da SEC no manifesto do `dados-brutos` e o resultado por companhia neste inventário.
- o regerável (decisão de Roberto de 21/12/2026): um arquivo gerado só é declarado regerável (`regeravel`) se já foi
  refeito pelo menos uma vez com o mesmo SHA-256 e a conferência está registrada no item (`conferencia`: o arquivo, o
  comando, o dia, o commit e `mesmo_sha256`). O que não sai igual é guardado no mesmo dia em que é gerado: no privado
  se tiver valor por companhia, no `dados-brutos` se não tiver. A trava não aceita mais um gerado só no ambiente
  (`so-no-ambiente`), nem um regerável sem a conferência; os que eram assim em 21/12/2026 foram refeitos uma vez, e os
  que não saíram iguais foram guardados pela exceção única daquele dia (`chiocca.guarda_privado excecao`).

Só lê o Git (os manifestos dos branches e os arquivos versionados); não abre nenhum arquivo de dados.

Uso: `python -m chiocca.inventario_dados_brutos --documentos` (regera os documentos a partir do JSON) e
`--conferir` (a trava e a conferência do JSON com os branches).
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import subprocess
from collections.abc import Iterable, Mapping
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

RAIZ = Path(__file__).resolve().parents[1]
JSON = "docs/auditoria/inventario_dados_brutos.json"
DOCUMENTOS = {"pt": "docs/auditoria/inventario-dados-brutos.md", "en": "docs/en/audit/raw-data-inventory.md"}
RX = re.compile(r"(?<![0-9a-fA-F])[0-9a-f]{64}(?![0-9a-fA-F])")
FORA_DO_ESCOPO = ("tests/", "web/tests/")  # dados sintéticos dos testes
BINARIOS = (".pdf", ".png", ".jpg", ".jpeg", ".woff2", ".woff", ".ttf", ".zip", ".gz", ".parquet", ".ots", ".ico",
            ".webp", ".pyc")  # fmt: skip
BRANCHES = {"dados-brutos": ("manifesto.csv",),
            "estudo-2-dados": ("estudo_2_manifesto.csv", "contingencia/enet-2026-11-07/manifesto.csv")}  # fmt: skip
MANIFESTOS = re.compile(r"^data/[^/]*manifesto[^/]*\.csv$")
SITUACOES = ("dados-brutos", "estudo-2-dados", "chiocca-dados-privados", "git", "regeravel", "so-no-ambiente",
             "com-roberto", "nao-guardada", "perdida")  # fmt: skip
TIPOS = ("download-cvm", "download-bcb", "download-sec", "download-outro", "gerado", "lista", "versionado")
DECLARAVEIS = ("gerado", "lista")  # tipos que a trava aceita por declaração no inventário (nunca nos manifestos)
ENET_MANIFESTO = "data/enet_manifesto.csv"
DATA = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")  # a pasta do dia, em qualquer estrutura do mapa dos arquivos
# O download do ENET: as funções do leitor congelado (chiocca.enet), o leitor registrado dos documentos
# (chiocca.v2.leitor.enet_documentos, chamado ou passado adiante) e o comando `python -m chiocca.enet`.
CHAMADAS_DO_ENET = re.compile(
    r"\bbaixa_consolidado\b|\bbaixa_para_cache\b|\b_baixa_(?:notas|relatorio)\b|\benet_documentos\b"
    r"|[\"']chiocca\.enet[\"']|-m chiocca\.enet(?![\w.])|\bchiocca\.v2\.leitor\.baixar\b"
)
# Fora do código registrado (que não muda), as únicas rotas que chamam o download do ENET (achado BR-18, 15/12/2026). A
# lista só diminui: uma rota nova passa pelo `chiocca.enet_guardado`.
ROTAS_DO_ENET = {
    "chiocca/enet_guardado.py": (
        "o download guardado: guarda no dados-brutos no mesmo dia, antes do uso, e registra no manifesto versionado do "
        "ENET"
    ),
    "chiocca/recuperacao.py": (
        "a recuperação de 15/12/2026: baixa para comparar com o SHA-256 registrado; o que bateu foi guardado no mesmo "
        "dia"
    ),
    "chiocca/v2/leitura_real.py": "só lê o cache do leitor (rede=False)",
    "chiocca/v2/leitura_secao.py": (
        "repassa o parâmetro rede do leitor registrado, falso por padrão; nenhum código passa rede=True"
    ),
    "chiocca/v2/reproducao_manual.py": (
        "o passo do leitor do job manual do BR-03 no Actions: baixa os documentos do leitor no runner, sem guardar "
        "(não podem ir para o público, e o job não lê o privado), e confere cada um com o SHA-256 da lista do "
        "inventário (os bytes de 11/11/2026, guardados), parando se algum não bater (decisões de Roberto de "
        "21/12/2026). As tabelas do ENET e os dados abertos da CVM do job vêm das cópias guardadas"
    ),
}


# ----------------------------------------------------------------------------------------------------------------------
# Git


def _git(raiz: Path, *args: str, entrada: bytes | None = None) -> bytes | None:
    r = subprocess.run(["git", "-C", str(raiz), *args], input=entrada, capture_output=True, check=False)
    return r.stdout if r.returncode == 0 else None


class BranchAusente(SystemExit):
    """O branch de dados não está neste clone (por exemplo, `git clone --single-branch`)."""


# Branch de dados -> o commit em que ele é lido neste repositório, no lugar da ponta. A trava lê a ponta; os testes
# (tests/conftest.py) prendem o `dados-brutos` ao commit que o inventário registra, para um commit antigo ou uma tag
# continuarem passando depois que o branch andar (decisão de Roberto de 25/12/2026).
PRESOS: dict[str, str] = {}


def refs_do_branch(raiz: Path, branch: str) -> list[str]:
    """A ordem em que um branch de dados é lido: o local primeiro quando ele contém o remoto (igual ou à frente). Se o
    branch está preso a um commit, só ele."""
    if raiz == RAIZ and branch in PRESOS:
        return [PRESOS[branch]]
    refs = [f"origin/{branch}", branch]
    if _git(raiz, "merge-base", "--is-ancestor", f"origin/{branch}", branch) is not None:
        refs.reverse()
    return refs


def arquivos_do_branch(raiz: Path, branch: str) -> set[str]:
    """Os caminhos que estão hoje na ponta do branch de dados (a mesma ref de `do_branch`)."""
    for ref in refs_do_branch(raiz, branch):
        b = _git(raiz, "ls-tree", "-r", "--name-only", ref)
        if b is not None:
            return set(b.decode("utf-8").splitlines())
    raise BranchAusente(f"inventário: o branch {branch} não está neste clone; clone o histórico todo")


def do_branch(raiz: Path, branch: str, caminho: str) -> str:
    """Um arquivo de um branch de dados: o do remoto; o do local quando o local tem o remoto inteiro e está à frente
    (os commits que o scripts/envia.sh envia antes do commit do main, decisão de Roberto de 21/12/2026); sem remoto, o
    do local. Sem o branch, a trava não roda."""
    for ref in refs_do_branch(raiz, branch):
        b = _git(raiz, "show", f"{ref}:{caminho}")
        if b is not None:
            return b.decode("utf-8")
    raise BranchAusente(f"inventário: o branch {branch} não está neste clone (falta {caminho}); clone o histórico todo")


def manifesto_dados_brutos(raiz: Path = RAIZ) -> list[dict[str, str]]:
    return list(csv.DictReader(io.StringIO(do_branch(raiz, "dados-brutos", "manifesto.csv"))))


def movidos(inv: Mapping[str, Any]) -> set[str]:
    """Os caminhos do `dados-brutos` que saíram do branch para o `chiocca-dados-privados` (BR-19, opção A): a linha
    do manifesto fica (só acréscimos) e a cópia que vale é a do privado, que tem a sua própria linha."""
    sem = inv.get("sem_nomes") or {}
    return {c["caminho"] for c in sem.get("copiados", [])} if sem.get("apagados") else set()


def fora_da_vista_do_estudo_2(inv: Mapping[str, Any]) -> set[str]:
    """Os caminhos do `estudo-2-dados` que saíram da vista (emenda 6 do estudo 2, BR-19): o `estudo_2_manifesto.csv`
    não muda e continua com a linha, e a cópia que vale é a do privado."""
    e2 = (inv.get("sem_nomes") or {}).get("estudo_2_dados") or {}
    return {x["caminho"] for x in e2.get("fora_da_vista", [])}


def entraram_no_estudo_2(inv: Mapping[str, Any]) -> list[str]:
    """Os caminhos que entraram no `estudo-2-dados` pela emenda 6 (a versão sem nomes do cadastro e a cadeia), fora
    dos manifestos do estudo, que não mudam."""
    e2 = (inv.get("sem_nomes") or {}).get("estudo_2_dados") or {}
    return [x["caminho"] for x in e2.get("entraram", [])]


def caminho_no_estudo_2(arquivo: str) -> str:
    """O caminho no `estudo-2-dados` de uma linha do `estudo_2_manifesto.csv`: os brutos vêm só pelo nome, as tabelas
    do ENET com a pasta."""
    return arquivo if "/" in arquivo else f"brutos/{arquivo}"


def no_branch(linhas: Iterable[Mapping[str, str]], fora: set[str]) -> list[Mapping[str, str]]:
    """As linhas do manifesto do `dados-brutos` cujo arquivo está no branch (nem no privado, nem movido)."""
    return [r for r in linhas if r["onde"] == "dados-brutos" and r["caminho"] not in fora]


def guardados(raiz: Path = RAIZ) -> dict[str, str]:
    """SHA-256 -> onde está a cópia, de todo arquivo nos manifestos do dados-brutos e do estudo-2-dados: o branch, ou o
    `chiocca-dados-privados` quando a linha do manifesto aponta para lá (os PDFs e, desde 22/12/2026, os originais com
    dado de pessoa, cujas linhas antigas no `dados-brutos` não contam: `movidos`; nem a do cadastro original no
    `estudo-2-dados`, que saiu da vista pela emenda 6 do estudo 2: `fora_da_vista_do_estudo_2`)."""
    out: dict[str, str] = {}
    inv = le_inventario(raiz)
    fora, fora_e2 = movidos(inv), fora_da_vista_do_estudo_2(inv)
    for branch, caminhos in BRANCHES.items():
        for caminho in caminhos:
            for linha in csv.DictReader(io.StringIO(do_branch(raiz, branch, caminho))):
                if branch == "dados-brutos" and linha.get("caminho") in fora:
                    continue
                if caminho == "estudo_2_manifesto.csv" and caminho_no_estudo_2(linha.get("arquivo") or "") in fora_e2:
                    continue
                onde = linha.get("onde") or ""
                lugar = "chiocca-dados-privados" if onde.startswith("chiocca-dados-privados") else branch
                for chave, valor in linha.items():
                    if chave and chave.startswith("sha256") and valor and RX.fullmatch(valor):
                        out.setdefault(valor, lugar)
    return out


def historico(raiz: Path = RAIZ) -> set[str]:
    """O SHA-256 de cada arquivo que já esteve versionado no histórico do HEAD (código, listas, documentos)."""
    objetos = (_git(raiz, "rev-list", "--objects", "HEAD") or b"").decode().splitlines()
    nomes = "\n".join(linha.split(" ", 1)[0] for linha in objetos).encode()
    tipos = (_git(raiz, "cat-file", "--batch-check=%(objecttype) %(objectname)", entrada=nomes) or b"").decode()
    blobs = [x.split()[1] for x in tipos.splitlines() if x.startswith("blob ")]
    proc = subprocess.Popen(["git", "-C", str(raiz), "cat-file", "--batch"], stdin=subprocess.PIPE,
                            stdout=subprocess.PIPE)  # fmt: skip
    assert proc.stdin is not None and proc.stdout is not None
    out = set()
    for blob in blobs:
        proc.stdin.write(f"{blob}\n".encode())
        proc.stdin.flush()
        tamanho = int(proc.stdout.readline().split()[2])
        out.add(hashlib.sha256(proc.stdout.read(tamanho)).hexdigest())
        proc.stdout.read(1)
    proc.stdin.close()
    proc.wait()
    return out


def arquivos_no_escopo(raiz: Path = RAIZ) -> list[str]:
    todos = (_git(raiz, "ls-files") or b"").decode().splitlines()
    return [a for a in todos if not a.startswith(FORA_DO_ESCOPO) and not a.lower().endswith(BINARIOS)]


def citados(raiz: Path = RAIZ, arquivos: Iterable[str] | None = None) -> dict[str, list[str]]:
    """SHA-256 -> arquivos versionados que o citam (o conteúdo da árvore de trabalho)."""
    out: dict[str, set[str]] = {}
    for a in arquivos if arquivos is not None else arquivos_no_escopo(raiz):
        p = raiz / a
        if not p.is_file():
            continue
        for s in set(RX.findall(p.read_bytes().decode("utf-8", "replace"))):
            out.setdefault(s, set()).add(a)
    return {s: sorted(v) for s, v in out.items()}


# ----------------------------------------------------------------------------------------------------------------------
# A trava


def le_inventario(raiz: Path = RAIZ) -> dict[str, Any]:
    return dict(json.loads((raiz / JSON).read_text(encoding="utf-8")))


def sem_copia(cit: Mapping[str, Iterable[str]], guardado: Iterable[str], versionado: Iterable[str],
              excecoes: Iterable[str], declarados: Iterable[str]) -> list[str]:  # fmt: skip
    """Os SHA-256 citados que não estão guardados, nem versionados, nem nas exceções, nem declarados."""
    ok = set(guardado) | set(versionado) | set(excecoes) | set(declarados)
    return [f"{s} sem cópia guardada, citado em {', '.join(sorted(a))}" for s, a in sorted(cit.items()) if s not in ok]


def manifestos_sem_copia(cit: Mapping[str, Iterable[str]], guardado: Iterable[str], versionado: Iterable[str],
                         excecoes: Iterable[str]) -> list[str]:  # fmt: skip
    """Nos manifestos de download, todo SHA-256 é de arquivo baixado: a declaração de gerado não vale."""
    ok = set(guardado) | set(versionado) | set(excecoes)
    out = []
    for s, arqs in sorted(cit.items()):
        nos_manifestos = sorted(a for a in arqs if MANIFESTOS.match(a))
        if nos_manifestos and s not in ok:
            out.append(f"{s} está em {', '.join(nos_manifestos)} sem cópia guardada")
    return out


def excecoes_so_diminuem(versoes: list[set[str]]) -> list[str]:
    """`versoes` da mais nova para a mais velha; cada uma tem de caber na anterior."""
    out = []
    for i in range(len(versoes) - 1):
        novas = versoes[i] - versoes[i + 1]
        if novas:
            out.append(f"a lista de exceções cresceu: {', '.join(sorted(novas))}")
    return out


def versoes_das_excecoes(raiz: Path = RAIZ) -> list[set[str]]:
    """A lista da árvore de trabalho e a de cada commit que mudou o JSON, da mais nova para a mais velha."""
    versoes = [set(le_inventario(raiz)["excecoes"])]
    commits = (_git(raiz, "log", "--format=%H", "--", JSON) or b"").decode().split()
    for c in commits:
        b = _git(raiz, "show", f"{c}:{JSON}")
        if b is not None:
            versoes.append(set(json.loads(b.decode("utf-8"))["excecoes"]))
    return versoes


def conferido(item: Mapping[str, Any]) -> bool:
    """Regerável com a conferência registrada: refeito pelo menos uma vez com o mesmo SHA-256 (regra de 21/12/2026)."""
    c = item.get("conferencia")
    return (
        item.get("tipo") == "gerado"
        and item.get("situacao") == "regeravel"
        and isinstance(c, Mapping)
        and c.get("mesmo_sha256") is True
        and bool(DATA.fullmatch(str(c.get("refeito_em", ""))))
        and bool(c.get("comando"))
        and bool(c.get("arquivo"))
        and bool(re.fullmatch(r"[0-9a-f]{40}", str(c.get("commit", ""))))
    )


def declarado(item: Mapping[str, Any]) -> bool:
    """O que a trava aceita por declaração: uma lista lacrada, ou um gerado guardado, regerável com a conferência
    registrada ou que nunca foi arquivo (`nao-guardada`); um gerado só no ambiente não vale desde 21/12/2026."""
    if item["tipo"] == "lista":
        return True
    if item["tipo"] != "gerado" or item["situacao"] == "so-no-ambiente":
        return False
    return item["situacao"] != "regeravel" or conferido(item)


def problemas_do_inventario(inv: Mapping[str, Any], guardado: Mapping[str, str], versionado: set[str]) -> list[str]:
    """O JSON confere com os branches e com o Git: cada situação é a que dá para conferir daqui."""
    out = []
    vistos = set()
    for item in inv["itens"]:
        s, situacao, tipo = item["sha256"], item["situacao"], item["tipo"]
        if s in vistos:
            out.append(f"{s} repetido no inventário")
        vistos.add(s)
        if situacao not in SITUACOES or tipo not in TIPOS:
            out.append(f"{s}: situação {situacao!r} ou tipo {tipo!r} desconhecido")
        if situacao in ("dados-brutos", "estudo-2-dados") and s not in guardado:
            out.append(f"{s} marcado como {situacao}, mas não está no manifesto desse branch")
        if situacao == "git" and s not in versionado:
            out.append(f"{s} marcado como versionado, mas não está no histórico do Git")
        if s in guardado and guardado[s] != situacao:
            out.append(f"{s} marcado como {situacao}, mas está no {guardado[s]}")
        if item.get("recuperado_em") and guardado.get(s) != situacao:
            out.append(f"{s} recuperado sem a linha no manifesto do dados-brutos")
        if situacao not in ("dados-brutos", "estudo-2-dados", "git") and s in versionado:
            out.append(f"{s} marcado como {situacao}, mas está no histórico do Git")
        if situacao == "perdida" and not item.get("afeta"):
            out.append(f"{s} perdido sem o que afeta")
        if tipo == "gerado" and situacao == "so-no-ambiente":
            out.append(
                f"{s} gerado e só no ambiente: desde 21/12/2026, ou é regerável com a conferência registrada, ou "
                "é guardado no mesmo dia (no privado, se tiver valor por companhia; no dados-brutos, se não)"
            )
        if situacao == "regeravel" and not conferido(item):
            out.append(f"{s} regerável sem a conferência registrada (refeito com o mesmo SHA-256)")
    excecoes = set(inv["excecoes"])
    if sorted(excecoes) != list(inv["excecoes"]):
        out.append("a lista de exceções não está em ordem ou tem repetidos")
    por_sha = {i["sha256"]: i for i in inv["itens"]}
    for s in sorted(excecoes):
        item = por_sha.get(s)
        if (item is None or not item["tipo"].startswith("download") or item["situacao"] in ("dados-brutos", "git")
                or s in guardado):  # fmt: skip
            out.append(f"{s} nas exceções sem ser download sem cópia no dados-brutos")
    return out


def registrados(raiz: Path = RAIZ) -> set[str]:
    """Os arquivos de código registrados (`docs/*congelad*.json`), que não mudam."""
    out: set[str] = set()
    for p in sorted((raiz / "docs").glob("*congelad*.json")):
        out |= set(re.findall(r'"((?:chiocca|scripts)/[^"]+\.py)": "[0-9a-f]{64}"', p.read_text(encoding="utf-8")))
    return out


def rotas_do_enet(raiz: Path = RAIZ) -> set[str]:
    """Os arquivos de código versionados fora do registro que chamam o download do ENET."""
    reg = registrados(raiz) | {"chiocca/inventario_dados_brutos.py"}  # esta trava cita os nomes para procurá-los
    todos = (_git(raiz, "ls-files", "chiocca", "scripts") or b"").decode().splitlines()
    return {a for a in todos if a.endswith(".py") and a not in reg and (raiz / a).is_file()
            and CHAMADAS_DO_ENET.search((raiz / a).read_text(encoding="utf-8"))}  # fmt: skip


def problemas_das_rotas(achadas: Iterable[str], lista: Mapping[str, str] = ROTAS_DO_ENET) -> list[str]:
    a = set(achadas)
    fora = [
        f"{x} chama o download do ENET fora do download guardado (chiocca.enet_guardado)"
        for x in sorted(a - set(lista))
    ]
    sobra = [
        f"{x} está nas rotas do ENET, mas não chama mais o download: tire da lista" for x in sorted(set(lista) - a)
    ]
    return fora + sobra


def le_manifesto_do_enet(raiz: Path = RAIZ) -> list[dict[str, str]]:
    p = raiz / ENET_MANIFESTO
    return list(csv.DictReader(io.StringIO(p.read_text(encoding="utf-8")))) if p.exists() else []


def entradas_no_branch(raiz: Path = RAIZ, branch: str = "dados-brutos") -> dict[str, str]:
    """Caminho -> data UTC do commit que trouxe o arquivo para o branch (a mesma ref de `do_branch`)."""
    for ref in refs_do_branch(raiz, branch):
        b = _git(raiz, "log", "--format=@%ct", "--name-only", "--diff-filter=A", ref)
        if b is not None:
            break
    else:
        raise BranchAusente(f"inventário: o branch {branch} não está neste clone; clone o histórico todo")
    out: dict[str, str] = {}
    data = ""
    for linha in b.decode().splitlines():
        if linha.startswith("@"):
            data = datetime.fromtimestamp(int(linha[1:]), timezone.utc).date().isoformat()
        elif linha.strip():
            out[linha.strip()] = data  # o log vem do mais novo para o mais velho: fica a entrada mais antiga
    return out


def problemas_do_enet(linhas: Iterable[Mapping[str, str]], dados_brutos: Iterable[Mapping[str, str]],
                      entradas: Mapping[str, str]) -> list[str]:  # fmt: skip
    """Cada download do ENET registrado está guardado: a linha do manifesto do `dados-brutos` tem o mesmo caminho,
    SHA-256, bytes e hora; a pasta é a da data do download; e o arquivo entrou no branch no dia do download (os PDFs,
    no repositório privado, que o CI não lê, só pela pasta)."""
    por_sha: dict[str, list[Mapping[str, str]]] = {}
    for r in dados_brutos:
        por_sha.setdefault(r["sha256"], []).append(r)
    out = []
    for e in linhas:
        privado = e["onde"] != "dados-brutos"
        onde = f"chiocca-dados-privados: {e['caminho']}" if privado else e["caminho"]
        iguais = [r for r in por_sha.get(e["sha256"], []) if (r["onde"] if privado else r["caminho"]) == onde]
        if not iguais:
            out.append(f"{e['caminho']} ({e['sha256']}) está no manifesto do ENET e não no do dados-brutos")
        elif not any(r["bytes"] == e["bytes"] and r["baixado_em_utc"] == e["baixado_em_utc"] for r in iguais):
            out.append(f"{e['caminho']}: bytes ou hora diferentes nos dois manifestos")
        dia = e["baixado_em_utc"][:10]
        if [x for x in e["caminho"].split("/") if DATA.fullmatch(x)][:1] != [dia]:
            out.append(f"{e['caminho']}: a pasta não é a da data do download ({dia})")
        if not privado and entradas.get(e["caminho"]) != dia:
            quando = entradas.get(e["caminho"])
            out.append(f"{e['caminho']}: entrou no dados-brutos em {quando}, não no dia do download")
    return out


def problemas_de_pessoa(linhas: Iterable[Mapping[str, str]], fora: set[str], arquivos: Iterable[str]) -> list[str]:
    """BR-19, opção A (decisão de Roberto em resposta ao relatório de 21/12/2026, à noite): todo arquivo com dado de
    pessoa física vai direto para o privado, e só a versão sem nomes vai para o `dados-brutos`. Fora os originais que
    saíram do branch para o privado (`movidos`, a linha antiga fica no manifesto), nenhuma linha do manifesto no branch
    e nenhum arquivo na ponta do branch pode ter dado de pessoa (`chiocca.sem_nomes.com_pessoa`)."""
    from chiocca.sem_nomes import com_pessoa

    out = [f"{r['caminho']}: linha do manifesto com dado de pessoa física no dados-brutos (vai só para o privado, "
           "BR-19)" for r in no_branch(linhas, fora) if r["caminho"] and com_pessoa(r["caminho"])]  # fmt: skip
    out += [f"{c}: arquivo com dado de pessoa física na ponta do dados-brutos (vai só para o privado, BR-19)"
            for c in sorted(arquivos) if com_pessoa(c)]  # fmt: skip
    return out


def problemas_da_trava(raiz: Path = RAIZ) -> list[str]:
    inv = le_inventario(raiz)
    guardado = guardados(raiz)
    versionado = historico(raiz)
    cit = citados(raiz)
    excecoes = set(inv["excecoes"])
    declarados = {i["sha256"] for i in inv["itens"] if declarado(i)}
    return (sem_copia(cit, guardado, versionado, excecoes, declarados)
            + manifestos_sem_copia(cit, guardado, versionado, excecoes)
            + excecoes_so_diminuem(versoes_das_excecoes(raiz))
            + problemas_do_inventario(inv, guardado, versionado)
            + problemas_do_enet(le_manifesto_do_enet(raiz), manifesto_dados_brutos(raiz), entradas_no_branch(raiz))
            + problemas_das_rotas(rotas_do_enet(raiz))
            + problemas_de_pessoa(manifesto_dados_brutos(raiz), movidos(inv),
                                  arquivos_do_branch(raiz, "dados-brutos")))  # fmt: skip


# ----------------------------------------------------------------------------------------------------------------------
# Os documentos

ROTULOS = {
    "pt": {
        "dados-brutos": "guardada no `dados-brutos`",
        "estudo-2-dados": "guardada no `estudo-2-dados`",
        "chiocca-dados-privados": "no `chiocca-dados-privados`",
        "git": "versionada no Git (o próprio arquivo)",
        "regeravel": "regerável, refeito com o mesmo SHA-256",
        "so-no-ambiente": "só no ambiente de trabalho",
        "com-roberto": "com Roberto (lista lacrada)",
        "nao-guardada": "não guardada (gerada pelo código)",
        "perdida": "perdida",
        "download-cvm": "download da CVM",
        "download-bcb": "download do Banco Central",
        "download-sec": "download da SEC",
        "download-outro": "outro download",
        "gerado": "gerado pelo código",
        "lista": "lista lacrada",
        "versionado": "arquivo versionado",
    },
    "en": {
        "dados-brutos": "kept in `dados-brutos`",
        "estudo-2-dados": "kept in `estudo-2-dados`",
        "chiocca-dados-privados": "in `chiocca-dados-privados`",
        "git": "versioned in Git (the file itself)",
        "regeravel": "regenerable, rebuilt with the same SHA-256",
        "so-no-ambiente": "only in the working environment",
        "com-roberto": "with Roberto (sealed list)",
        "nao-guardada": "not kept (generated by the code)",
        "perdida": "lost",
        "download-cvm": "CVM download",
        "download-bcb": "Central Bank download",
        "download-sec": "SEC download",
        "download-outro": "other download",
        "gerado": "generated by the code",
        "lista": "sealed list",
        "versionado": "versioned file",
    },
}


def _n(x: int, lang: str) -> str:
    s = f"{x:,}"
    return s.replace(",", ".") if lang == "pt" else s


def _d(iso: str, lang: str) -> str:
    if not iso:
        return "—"
    return f"{iso[8:10]}/{iso[5:7]}/{iso[:4]}" if lang == "pt" else iso


def _citado(item: Mapping[str, Any], lang: str) -> str:
    arqs = [a for a in item["citado_em"] if not a.startswith("docs/en/")] or list(item["citado_em"])
    mais = len(item["citado_em"]) - 1
    extra = (f" e mais {mais}" if lang == "pt" else f" and {mais} more") if mais > 0 else ""
    return f"`{arqs[0]}`{extra}"


def _tabela(itens: list[Mapping[str, Any]], lang: str, afeta: bool) -> list[str]:
    if lang == "pt":
        cab = ["Arquivo", "Baixado em", "SHA-256", "Citado em"] + (["O que afeta"] if afeta else [])
    else:
        cab = ["File", "Downloaded on", "SHA-256", "Cited in"] + (["What it affects"] if afeta else [])
    out = ["| " + " | ".join(cab) + " |", "|" + " --- |" * len(cab)]
    for i in itens:
        linha = [f"`{i['arquivo']}`", _d(i.get("baixado_em", ""), lang), f"`{i['sha256']}`", _citado(i, lang)]
        if afeta:
            linha.append(i["afeta"][lang] if i.get("afeta") else "—")
        out.append("| " + " | ".join(linha) + " |")
    return out


TEXTO: dict[str, dict[str, Any]] = {
    "pt": {
        "titulo": "# Inventário dos dados brutos ({data})",
        "intro": (
            "Decisão de Roberto de 14/12/2026. O projeto registrava o SHA-256 de cada arquivo baixado, mas não "
            "guardava os bytes, e a CVM serve só a versão do dia: as cópias de 07/11/2026 de cinco entradas do "
            "BR-EXP-001 se perderam assim. Este inventário diz, para cada SHA-256 citado no repositório, onde está a "
            "cópia ou se ela se perdeu, e o que cada perdido afeta. Gerado de `{json}` por "
            "`python -m chiocca.inventario_dados_brutos --documentos`; a varredura foi feita no commit `{commit}`, em "
            "todos os arquivos versionados, menos os dos testes (`tests/` e `web/tests/`, com dados sintéticos) e os "
            "binários."
        ),
        "arquivo": "## O arquivo dos dados brutos",
        "branch": (
            "- **Branch órfão `dados-brutos`** (commit `{commit}`): só se acrescenta, nada é substituído nem apagado, "
            "e o envio é sem force push (a única exceção é a do item seguinte). Os arquivos guardados até 15/12/2026 "
            "ficam em `brutos/<data do download>/<nome>`; os de agora em diante, na estrutura por fonte e conjunto do "
            "[mapa dos arquivos](../mapa-dos-arquivos.md): os dados abertos da CVM em "
            "`cvm/dados-abertos/<conjunto>/<data do download>/` e as tabelas e os textos do ENET em "
            "`cvm/enet/tabelas/<data do download>/` e `cvm/enet/textos/<data do download>/`, cada pasta de conjunto "
            "com o seu manifesto. O manifesto da raiz (`manifesto.csv`: nome, endereço, data e hora do download, "
            "tamanho, SHA-256, onde está e onde já está registrado) é o índice de tudo. Tem {arquivos} arquivos, "
            "{bytes} bytes; o maior é `{maior}`, com {maior_bytes} bytes. Na primeira entrada, de {data}, todos foram "
            "copiados sem abrir, com o SHA-256 conferido depois da cópia; os exercícios lacrados foram guardados sem "
            "abrir."
        ),
        "reescrita": (
            "- **A reescrita do histórico de {data}:** por exceção de Roberto à regra de nunca reescrever, só para "
            "este branch e só daquela vez, os {n} commits do `dados-brutos` foram refeitos sem os {fora} originais com "
            "dado de pessoa que já tinham saído da ponta em 22/12/2026, com as mesmas mensagens e datas. A árvore da "
            "ponta saiu idêntica. A cópia completa de antes está no `chiocca-dados-privados` (`{copia}`, SHA-256 "
            "`{sha}`). A tabela do commit antigo para o novo está no BR-19 do [registro de "
            "achados](registro-de-achados.md)."
        ),
        "por_data": "- Por data do download: {lista}.",
        "gerados_db": (
            "- Gerados pelo código, sem valor por companhia, em `gerados/<conjunto>/<data em que foi gerado>/` "
            "(desde 21/12/2026, regra do regerável): {n}."
        ),
        "iguais": (
            "- Das {total} cópias de `data/manifesto_brutos.csv` que estavam no ambiente (baixadas de novo em "
            "23/11/2026), {iguais} têm os mesmos bytes da cópia registrada; as outras {diferentes} têm bytes "
            "diferentes, e a cópia registrada está na lista dos perdidos."
        ),
        "privados": (
            "- **Repositório privado**: nenhum PDF entra no Git público, nem os dados da SEC. Os {arquivos} arquivos "
            "({bytes} bytes) com linha no manifesto do `dados-brutos`, os PDFs da Resolução CVM 80, os recuperados "
            "(seção abaixo) e os dados da SEC (abaixo), estão no repositório privado `chiocca-dados-privados` (commit "
            "`{commit}`), e o manifesto diz onde."
        ),
        "ambiente": (
            "- **O ambiente Python**: por decisão de Roberto de 25/12/2026, o Python {python} e os {pacotes} pacotes "
            "do `requirements-lock.txt` (SHA-256 `{lock}`) estão no `chiocca-dados-privados`, em `{pasta}`: {arquivos} "
            "arquivos, {bytes} bytes, já contados acima. No mesmo dia, num ambiente novo montado só com essas cópias, "
            "`{comando}` refez o estudo 1: {iguais} de {comparadas} folhas comparadas iguais, e o resultado por "
            "companhia com o SHA-256 registrado ([registro do ensaio](ensaio-ambiente-python-2026-12-25.log)). Nenhuma "
            "lista lacrada foi refeita."
        ),
        "sec": (
            "- **Dados da SEC**: no `chiocca-dados-privados`, pelo Git LFS, por decisão de Roberto. São {arquivos} "
            "arquivos, {bytes} bytes: os {fsds} trimestres do FSDS ({fsds_bytes} bytes), guardados em {guardado}, e o "
            "histórico de entregas do EDGAR de 29/11/2026 ({sub_bytes} bytes), guardado antes. O pacote Python do "
            "manifesto dos EUA ({era_bytes} bytes), que não é dado da SEC, foi guardado junto com os trimestres. "
            "Nenhum workflow do GitHub Actions lê o repositório privado nem o seu LFS."
        ),
        "regra": (
            "- **Daqui em diante**: todo download é guardado no `dados-brutos` no mesmo dia, antes de ser usado (um "
            "download novo do mesmo arquivo entra numa pasta de data nova, ao lado do antigo)."
        ),
        "resumo": "## Resumo",
        "resumo_cab": ["Situação da cópia", "SHA-256 citados"],
        "total": "Total",
        "perdidos": "## Os perdidos",
        "perdidos_intro": (
            "Arquivos baixados cuja cópia não está em lugar nenhum. Ficam na lista fixa de exceções da trava, que só "
            "diminui."
        ),
        "perdidos_cvm": "### Entradas da CVM",
        "recuperados": "## Os recuperados",
        "recuperados_intro": (
            "Perdidos que não mudam com o tempo, baixados de novo em {data} por decisão de Roberto do mesmo dia "
            "(`python -m chiocca.recuperacao`): {n} de {alvos} saíram com os mesmos bytes, isto é, com o SHA-256 "
            "registrado, e foram guardados no mesmo dia, o texto no `dados-brutos` e os PDFs no "
            "`chiocca-dados-privados`; saíram da lista de exceções. Os documentos do IPE foram baixados pelo endereço "
            "do índice do IPE de 2021 guardado no `dados-brutos`, com os mesmos bytes do de 07/11/2026; os do ENET, "
            "pelo leitor versionado. O `submissions.zip` do EDGAR da Fase 0 continua perdido: a SEC regera o arquivo "
            "todo dia, e em {data} o servidor anunciou {anunciados} bytes, não os {registrados} da cópia registrada; "
            "ele não foi baixado. Uma base que muda com o tempo não conta como recuperação: uma cópia nova dela entra "
            "com a data do dia, como cópia nova."
        ),
        "cab_recuperados": ["Arquivo", "Recuperado em", "SHA-256", "Onde está", "Citado em"],
        "leitor": "## Os documentos do leitor",
        "leitor_intro": (
            "Decisão de Roberto de 21/12/2026: os {docs} documentos do leitor da demonstração publicada no gh-pages "
            "(commit `{gh}`), {arquivos} arquivos (as notas explicativas em PDF e o texto do relatório do auditor), "
            "foram baixados uma vez em {data}, pelas funções versionadas do leitor "
            "(`python -I -m chiocca.recuperacao PASTA --leitor DEMO`), e o SHA-256 de cada um foi conferido com o da "
            "leitura documental da demonstração, que tem os bytes baixados em 11/11/2026. {bateram} arquivos bateram "
            "({distintos} SHA-256 distintos: três pares de documentos têm os mesmos bytes). São os bytes de "
            "11/11/2026, guardados no mesmo dia como recuperados, nas pastas de conjunto do mapa dos arquivos: as "
            "notas no `chiocca-dados-privados`, em `cvm/enet-documentos/<data>/enet_<documento>_notas.pdf`, e o texto "
            "do relatório no `dados-brutos`, em `cvm/enet/textos/<data>/enet_<documento>_relatorio.txt`, cada um com "
            "a linha no manifesto do `dados-brutos`; os dois do documento 112049 já estavam guardados desde "
            "15/12/2026 (seção acima). É por esta lista que o job manual do BR-03 confere os documentos que baixa "
            "(`conferir-leitor`): um documento fora dela, ou com outro SHA-256, faz o passo falhar."
        ),
        "leitor_todos": "Todos os {arquivos} arquivos bateram: a lista tem os {docs} documentos.",
        "leitor_nao": "{n} não bateram e ficam fora da lista (número do documento, tipo e motivo): {lista}.",
        "leitor_detalhes": "A lista: {n} documentos",
        "cab_leitor": ["Documento", "Notas explicativas (SHA-256)", "Relatório do auditor (SHA-256)"],
        "perdidos_outros": "### Outros downloads",
        "sec_titulo": "## Os dados da SEC, no repositório privado",
        "sec_intro": (
            "Os trimestres do FSDS e o pacote Python têm uma linha cada no manifesto do `dados-brutos`, que diz onde "
            "estão, e saíram da lista de exceções. O `submissions.zip` de 29/11/2026 está no mesmo repositório, mas "
            "sem linha no manifesto do `dados-brutos`, e continua na lista."
        ),
        "gerados": "## Gerados pelo código e listas lacradas",
        "gerados_intro": (
            "Não são arquivos baixados: saem do código a partir das entradas, ou são as listas que ficam com Roberto. "
            "A trava aceita um SHA-256 desses só se ele estiver declarado aqui, e nunca num manifesto de download. "
            "Pela regra de Roberto de 21/12/2026, um arquivo gerado só é regerável se já foi refeito pelo menos uma "
            "vez com o mesmo SHA-256, com a conferência registrada aqui (o dia, o comando e o commit vêm na última "
            "coluna); o que não sai igual é guardado no mesmo dia em que é gerado, no privado se tiver valor por "
            "companhia e no `dados-brutos` se não tiver. Os que eram só do ambiente em 21/12/2026 foram refeitos uma "
            "vez: os iguais ficaram regeráveis; os outros foram guardados pela exceção única daquele dia, aprovada por "
            "Roberto, com o SHA-256 do inventário garantindo que os bytes são os mesmos."
        ),
        "sem_nomes": "## As versões sem nomes (BR-19, opção A)",
        "sem_nomes_intro": (
            "Decisão de Roberto em resposta ao relatório de 21/12/2026, à noite (opção A do achado BR-19): o "
            "`dados-brutos` fica só com uma versão sem nomes dos arquivos que o estudo 1 lê (a DFP e o FCA de 2010 a "
            "2023 e o cadastro), com as colunas de pessoa, de contato e de texto livre achadas pela varredura dos "
            "nomes esvaziadas, inclusive as linhas indeterminadas e os logradouros, no mesmo formato. Os originais e "
            "os outros arquivos com dado de pessoa (o FRE, o IPE, os textos dos relatórios do ENET e a resolução em "
            ".docx) ficam só no `chiocca-dados-privados`. A cadeia: o SHA-256 do original (no privado), o script "
            "(`{script}`, SHA-256 `{script_sha}`) e o SHA-256 da versão sem nomes (no `dados-brutos`, em "
            "`cvm/sem-nomes/<conjunto>/{data}/`). Em {data_br}: {n} versões sem nomes geradas e {copiados} originais "
            "copiados para o privado, cada um com o SHA-256 conferido. A conferência do estudo 1 aceita a versão sem "
            "nomes pela cadeia; com as versões sem nomes, o estudo 1 saiu com {iguais} de {comparadas} folhas iguais "
            "e a saída empresa a empresa com o mesmo SHA-256 (`{saida}`)."
        ),
        "sem_nomes_apagados": (
            "Em {data_br}, depois de conferido o SHA-256 de cada cópia no privado, os {n} originais saíram do "
            "`dados-brutos` num commit novo (`{commit}`, que antes da reescrita era o `{antigo}`), naquele dia sem "
            "reescrever o histórico e sem force push; o manifesto continua com as linhas antigas (só acréscimos). Em "
            "{reescrita}, o histórico do branch foi reescrito sem eles (o item da reescrita, no começo). Os "
            '{itens} itens cuja cópia guardada era a do `dados-brutos` passaram a "no `chiocca-dados-privados`".'
        ),
        "sem_nomes_estudo_2": (
            "Em {data_br}, pela {emenda} (decisão de Roberto de 22/12/2026, opção (b)), a versão sem nomes do "
            "cadastro entrou no `estudo-2-dados` ({entraram}) e o original ({fora}) saiu da vista num commit novo "
            "(`{commit}`), sem reescrever o histórico e sem force push, depois de conferido o SHA-256 da cópia no "
            "privado; o `estudo_2_manifesto.csv` não muda e continua citando o original."
        ),
        "sem_nomes_detalhes": "A cadeia: {n} arquivos",
        "cab_sem_nomes": ["Arquivo", "Original (SHA-256)", "Sem nomes (SHA-256)", "Colunas esvaziadas"],
        "guarda_privado": (
            "Desde a mudança d do mapa dos arquivos (decisão de Roberto de 15/12/2026), o que os comandos congelados "
            "gravam no ambiente é guardado no mesmo dia pelo `python -m chiocca.guarda_privado`, que copia para a "
            "pasta de função do `chiocca-dados-privados` e confere o SHA-256 da cópia: os downloads da SEC em "
            "`sec/<conjunto>/<data do download>/`, pelo Git LFS, com uma linha no manifesto do `dados-brutos` que diz "
            "onde estão; o resultado por companhia em `resultados/<estudo, conferência ou experimento>/<data da "
            "execução>/`, com o SHA-256 posto nesta tabela pelo próprio comando. Desde a mudança e, os PDFs da CVM vão "
            "para `cvm/ipe-documentos/<data do download>/` e `cvm/enet-documentos/<data do download>/`, cada pasta com "
            "o seu manifesto. Na mudança f, as 8 tabelas por empresa-ano do laboratório dos EUA rodadas até "
            "14/12/2026 foram guardadas em `resultados/laboratorio/<experimento>/<data da execução>/` pelo "
            "`python -m chiocca.guarda_privado laboratorio`, que só aceita arquivo gravado dentro da execução "
            "registrada no JSON do experimento. Os guardados antes continuam nas pastas de antes (`eua/`, `estudo-1/` "
            "e `cvm/<data>/`)."
        ),
        "trava": "## A trava",
        "trava_texto": (
            "O teste `tests/test_inventario_dados_brutos.py` falha se um arquivo versionado (menos os dos testes) "
            "citar um SHA-256 que não esteja no manifesto do `dados-brutos` nem nos do `estudo-2-dados`, a não ser "
            "que: (1) seja de um arquivo versionado no próprio Git (código, listas, documentos); (2) esteja na lista "
            "fixa de exceções de antes de 14/12/2026, que só diminui (o teste compara com cada versão anterior do "
            "JSON) e tem hoje {excecoes}: os perdidos e o `submissions.zip` da SEC; ou (3) esteja declarado neste "
            "inventário como lista lacrada ou como gerado pelo código, guardado, regerável com a conferência "
            "registrada ou nunca gravado como arquivo (desde 21/12/2026, um gerado só no ambiente ou um regerável "
            "sem a conferência faz a trava falhar). Nos manifestos de download "
            "(`data/*manifesto*.csv`), a declaração (3) não vale. O teste lê os manifestos dos dois branches pelo "
            "Git; sem eles no clone, falha."
        ),
        "trava_enet": (
            "Desde 15/12/2026 (achado BR-18, decisão de Roberto), a trava cobre também os documentos do ENET, que "
            "antes não tinham SHA-256 citado em lugar nenhum e por isso escapavam dela. Todo download do ENET passa "
            "pelo `python -m chiocca.enet_guardado`, que guarda cada tabela, relatório ou PDF de notas no mesmo dia, "
            "antes do uso, e registra o SHA-256 no manifesto versionado `data/enet_manifesto.csv`. O teste falha se "
            "uma linha desse manifesto não estiver no manifesto do `dados-brutos` com o mesmo caminho, SHA-256, bytes "
            "e hora, se a pasta não for a da data do download ou se o arquivo não tiver entrado no branch no dia do "
            "download. E falha se, fora do código registrado, algum arquivo chamar o download do ENET sem estar na "
            "lista fixa de rotas (`ROTAS_DO_ENET` em `chiocca/inventario_dados_brutos.py`), que só diminui. Desde a "
            "mudança c do mapa dos arquivos, a busca do armazém (`chiocca.v2.buscar_enet`) passa pelo download "
            "guardado e saiu da lista, e o job manual do BR-03 copia as tabelas guardadas em vez de baixá-las. O "
            "passo do leitor do job baixa sem guardar e confere cada documento com o SHA-256 da lista deste "
            "inventário (seção dos documentos do leitor, abaixo), e para se algum não bater (decisões de Roberto de "
            "21/12/2026)."
        ),
        "todos": "## Os outros SHA-256 citados",
        "todos_intro": "Cada SHA-256 citado que tem cópia guardada, por situação.",
        "detalhes": "{rotulo}: {n}",
        "cab_git": ["Arquivo no Git", "SHA-256", "Citado em"],
    },
    "en": {
        "titulo": "# Raw data inventory ({data})",
        "intro": (
            "Roberto's decision of 2026-12-14. The project recorded the SHA-256 of each downloaded file but did not "
            "keep the bytes, and the CVM serves only the version of the day: the 2026-11-07 copies of five BR-EXP-001 "
            "inputs were lost that way. This inventory says, for each SHA-256 cited in the repository, where the copy "
            "is or whether it was lost, and what each lost one affects. Generated from `{json}` by "
            "`python -m chiocca.inventario_dados_brutos --documentos`; the scan was made on commit `{commit}`, in all "
            "versioned files except the test ones (`tests/` and `web/tests/`, with synthetic data) and the binaries."
        ),
        "arquivo": "## The raw data archive",
        "branch": (
            "- **Orphan branch `dados-brutos`** (commit `{commit}`): append only, nothing is replaced or deleted, and "
            "it is pushed without force push (the only exception is the one in the next item). The files kept up to "
            "2026-12-15 are in `brutos/<download date>/<name>`; "
            "those from now on, in the structure by source and set of the [file map](../file-map.md): the CVM open "
            "data in `cvm/dados-abertos/<conjunto>/<download date>/` and the ENET tables and texts in "
            "`cvm/enet/tabelas/<download date>/` and `cvm/enet/textos/<download date>/`, each set folder with its own "
            "manifest. The root manifest (`manifesto.csv`: name, address, download date and time, size, SHA-256, "
            "where it is and where it is already registered) is the index of everything. It has {arquivos} files, "
            "{bytes} bytes; the largest is `{maior}`, with {maior_bytes} bytes. In the first entry, of {data}, all "
            "were copied without opening, with the SHA-256 checked after copying; the sealed fiscal years were kept "
            "without opening."
        ),
        "reescrita": (
            "- **The history rewrite of {data}:** as Roberto's exception to the never-rewrite rule, for this branch "
            "only and that time only, the {n} commits of `dados-brutos` were remade without the {fora} originals with "
            "personal data that had already left the tip on 2026-12-22, with the same messages and dates. The tree of "
            "the tip came out identical. The full copy from before is in `chiocca-dados-privados` (`{copia}`, SHA-256 "
            "`{sha}`). The table from old to new commit is in BR-19 of the [findings "
            "register](findings-register.md)."
        ),
        "por_data": "- By download date: {lista}.",
        "gerados_db": (
            "- Generated by the code, with no per-company value, in `gerados/<conjunto>/<date it was generated>/` "
            "(since 2026-12-21, regenerable rule): {n}."
        ),
        "iguais": (
            "- Of the {total} copies of `data/manifesto_brutos.csv` that were in the environment (downloaded again on "
            "2026-11-23), {iguais} have the same bytes as the registered copy; the other {diferentes} have different "
            "bytes, and the registered copy is in the list of lost files."
        ),
        "privados": (
            "- **Private repository**: no PDF goes into the public Git, nor the SEC data. The {arquivos} files "
            "({bytes} bytes) with a line in the `dados-brutos` manifest, the CVM Resolution 80 PDFs, the recovered "
            "ones (section below) and the SEC data (below), are in the private repository `chiocca-dados-privados` "
            "(commit `{commit}`), and the manifest says where."
        ),
        "ambiente": (
            "- **The Python environment**: by Roberto's decision of 2026-12-25, Python {python} and the {pacotes} "
            "packages of `requirements-lock.txt` (SHA-256 `{lock}`) are in `chiocca-dados-privados`, in `{pasta}`: "
            "{arquivos} files, {bytes} bytes, already counted above. On the same day, in a new environment built only "
            "from these copies, `{comando}` redid study 1: {iguais} of {comparadas} compared leaves equal, and the "
            "per-company result with the registered SHA-256 ([rehearsal log]"
            "(../../auditoria/ensaio-ambiente-python-2026-12-25.log), in Portuguese). No sealed list was redone."
        ),
        "sec": (
            "- **SEC data**: in `chiocca-dados-privados`, through Git LFS, by Roberto's decision. They are {arquivos} "
            "files, {bytes} bytes: the {fsds} FSDS quarters ({fsds_bytes} bytes), kept on {guardado}, and the EDGAR "
            "submissions history of 2026-11-29 ({sub_bytes} bytes), kept earlier. The Python package of the US "
            "manifest ({era_bytes} bytes), which is not SEC data, was kept together with the quarters. No GitHub "
            "Actions workflow reads the private repository or its LFS."
        ),
        "regra": (
            "- **From now on**: every download is kept in `dados-brutos` on the same day, before it is used (a new "
            "download of the same file goes into a new date folder, next to the old one)."
        ),
        "resumo": "## Summary",
        "resumo_cab": ["Status of the copy", "SHA-256 cited"],
        "total": "Total",
        "perdidos": "## The lost files",
        "perdidos_intro": (
            "Downloaded files whose copy is nowhere. They are in the lock's fixed list of exceptions, which only "
            "shrinks."
        ),
        "perdidos_cvm": "### CVM inputs",
        "recuperados": "## The recovered files",
        "recuperados_intro": (
            "Lost files that do not change over time, downloaded again on {data} by Roberto's decision of the same day "
            "(`python -m chiocca.recuperacao`): {n} of {alvos} came out with the same bytes, that is, with the "
            "registered SHA-256, and were kept on the same day, the text in `dados-brutos` and the PDFs in "
            "`chiocca-dados-privados`; they left the list of exceptions. The IPE documents were downloaded from the "
            "address in the 2021 IPE index kept in `dados-brutos`, with the same bytes as the 2026-11-07 one; the "
            "ENET ones, by the versioned reader. The EDGAR `submissions.zip` of Phase 0 stays lost: the SEC "
            "regenerates the file every day, and on {data} the server announced {anunciados} bytes, not the "
            "{registrados} of the registered copy; it was not downloaded. A base that changes over time does not count "
            "as a recovery: a new copy of it enters with the day's date, as a new copy."
        ),
        "cab_recuperados": ["File", "Recovered on", "SHA-256", "Where it is", "Cited in"],
        "leitor": "## The reader documents",
        "leitor_intro": (
            "Roberto's decision of 2026-12-21: the {docs} reader documents of the demonstration published on gh-pages "
            "(commit `{gh}`), {arquivos} files (the notes as PDF and the auditor report text), were downloaded once "
            "on {data}, by the reader's versioned functions (`python -I -m chiocca.recuperacao PASTA --leitor DEMO`), "
            "and the SHA-256 of each one was checked against the one in the demonstration's document reading, which "
            "has the bytes downloaded on 2026-11-11. {bateram} files matched ({distintos} distinct SHA-256: three "
            "pairs of documents have the same bytes). They are the bytes of 2026-11-11, kept on the same day as "
            "recovered, in the set folders of the file map: the notes in `chiocca-dados-privados`, in "
            "`cvm/enet-documentos/<date>/enet_<document>_notas.pdf`, and the report text in `dados-brutos`, in "
            "`cvm/enet/textos/<date>/enet_<document>_relatorio.txt`, each with its row in the `dados-brutos` "
            "manifest; the two of document 112049 had been kept since 2026-12-15 (section above). This is the list "
            "the BR-03 manual job uses to check the documents it downloads (`conferir-leitor`): a document outside it, "
            "or with another SHA-256, makes the step fail."
        ),
        "leitor_todos": "All {arquivos} files matched: the list has the {docs} documents.",
        "leitor_nao": "{n} did not match and stay out of the list (document number, kind and reason): {lista}.",
        "leitor_detalhes": "The list: {n} documents",
        "cab_leitor": ["Document", "Notes (SHA-256)", "Auditor report (SHA-256)"],
        "perdidos_outros": "### Other downloads",
        "sec_titulo": "## The SEC data, in the private repository",
        "sec_intro": (
            "The FSDS quarters and the Python package have one line each in the `dados-brutos` manifest, which says "
            "where they are, and left the list of exceptions. The 2026-11-29 `submissions.zip` is in the same "
            "repository, but without a line in the `dados-brutos` manifest, and stays on the list."
        ),
        "gerados": "## Generated by the code and sealed lists",
        "gerados_intro": (
            "They are not downloaded files: they come out of the code from the inputs, or they are the lists that stay "
            "with Roberto. The lock accepts such a SHA-256 only if it is declared here, and never in a download "
            "manifest. Under Roberto's rule of 2026-12-21, a generated file is regenerable only if it has already been "
            "rebuilt at least once with the same SHA-256, with the check recorded here (the day, the command and the "
            "commit are in the last column); what does not come out the same is kept on the day it is generated, in "
            "the private repository if it has per-company values and in `dados-brutos` if it does not. The ones that "
            "were only in the environment on 2026-12-21 were rebuilt once: the equal ones stayed regenerable; the "
            "others were kept under that day's one-off exception, approved by Roberto, with the inventory's SHA-256 "
            "guaranteeing that the bytes are the same."
        ),
        "sem_nomes": "## The name-free versions (BR-19, option A)",
        "sem_nomes_intro": (
            "Roberto's decision in reply to the report of 2026-12-21, evening (option A of finding BR-19): "
            "`dados-brutos` keeps only a name-free version of the files study 1 reads (the DFP and FCA from 2010 to "
            "2023 and the register), with the personal, contact and free-text columns found by the name scan emptied, "
            "including the undetermined rows and the street addresses, in the same format. The originals and the "
            "other files with personal data (the FRE, the IPE, the ENET report texts and the resolution in .docx) stay "
            "only in `chiocca-dados-privados`. The chain: the SHA-256 of the original (in the private repository), the "
            "script (`{script}`, SHA-256 `{script_sha}`) and the SHA-256 of the name-free version (in `dados-brutos`, "
            "under `cvm/sem-nomes/<conjunto>/{data}/`). On {data_br}: {n} name-free versions generated and {copiados} "
            "originals copied to the private repository, each with its SHA-256 checked. The study 1 check accepts the "
            "name-free version through the chain; with the name-free versions, study 1 came out with {iguais} of "
            "{comparadas} leaves equal and the company-by-company output with the same SHA-256 (`{saida}`)."
        ),
        "sem_nomes_apagados": (
            "On {data_br}, after the SHA-256 of each private copy was checked, the {n} originals left `dados-brutos` "
            "in a new commit (`{commit}`, which before the rewrite was `{antigo}`), on that day without rewriting "
            "history and without force push; the manifest keeps the old rows (append only). On {reescrita}, the branch "
            "history was rewritten without them (the rewrite item, at the top). The {itens} items whose kept copy "
            'was the `dados-brutos` one moved to "in `chiocca-dados-privados`".'
        ),
        "sem_nomes_estudo_2": (
            "On {data_br}, under {emenda} (Roberto's decision of 2026-12-22, option (b)), the name-free version of "
            "the register went into `estudo-2-dados` ({entraram}) and the original ({fora}) left the view in a new "
            "commit (`{commit}`), without rewriting history and without force push, after the SHA-256 of the private "
            "copy was checked; `estudo_2_manifesto.csv` does not change and still cites the original."
        ),
        "sem_nomes_detalhes": "The chain: {n} files",
        "cab_sem_nomes": ["File", "Original (SHA-256)", "Name-free (SHA-256)", "Emptied columns"],
        "guarda_privado": (
            "Since change d of the file map (Roberto's decision of 2026-12-15), what the frozen commands write to the "
            "environment is kept on the same day by `python -m chiocca.guarda_privado`, which copies it to the "
            "function folder of `chiocca-dados-privados` and checks the SHA-256 of the copy: the SEC downloads in "
            "`sec/<conjunto>/<data do download>/`, through Git LFS, with a line in the `dados-brutos` manifest that "
            "says where they are; the per-company result in `resultados/<estudo, conferência ou experimento>/<data da "
            "execução>/`, with the SHA-256 put in this table by the command itself. Since change e, the CVM PDFs go "
            "to `cvm/ipe-documentos/<data do download>/` and `cvm/enet-documentos/<data do download>/`, each folder "
            "with its own manifest. In change f, the 8 company-year tables of the US lab run up to 2026-12-14 were "
            "kept in `resultados/laboratorio/<experimento>/<data da execução>/` by "
            "`python -m chiocca.guarda_privado laboratorio`, which only accepts a file written inside the run "
            "registered in the experiment's JSON. The ones kept before stay in the earlier folders (`eua/`, "
            "`estudo-1/` and `cvm/<data>/`)."
        ),
        "trava": "## The lock",
        "trava_texto": (
            "The test `tests/test_inventario_dados_brutos.py` fails if a versioned file (except the test ones) cites a "
            "SHA-256 that is not in the `dados-brutos` manifest nor in the `estudo-2-dados` ones, unless: (1) it "
            "belongs to a file versioned in Git itself (code, lists, documents); (2) it is in the fixed list of "
            "exceptions from before 2026-12-14, which only shrinks (the test compares it with each earlier version of "
            "the JSON) and today has {excecoes}: the lost files and the SEC `submissions.zip`; or (3) it is declared "
            "in this inventory as a sealed list or as generated by the code, kept, regenerable with the check recorded "
            "or never written as a file (since 2026-12-21, a generated file only in the environment, or a regenerable "
            "one without the check, makes the lock fail). In the download manifests "
            "(`data/*manifesto*.csv`), declaration (3) does not count. The test reads the manifests of both branches "
            "through Git; without them in the clone, it fails."
        ),
        "trava_enet": (
            "Since 2026-12-15 (audit finding BR-18, Roberto's decision), the lock also covers the ENET documents, "
            "which had no SHA-256 cited anywhere before and so escaped it. Every ENET download goes through "
            "`python -m chiocca.enet_guardado`, which keeps each table, report or notes PDF on the same day, before "
            "use, and records the SHA-256 in the versioned manifest `data/enet_manifesto.csv`. The test fails if a "
            "line of that manifest is not in the `dados-brutos` manifest with the same path, SHA-256, bytes and time, "
            "if the folder is not the download date's, or if the file did not enter the branch on the download day. "
            "And it fails if, outside the registered code, any file calls the ENET download without being on the "
            "fixed list of routes (`ROTAS_DO_ENET` in `chiocca/inventario_dados_brutos.py`), which only shrinks. Since "
            "change c of the file map, the store fetch (`chiocca.v2.buscar_enet`) goes through the guarded download "
            "and left the list, and the BR-03 manual job copies the kept tables instead of downloading them. The "
            "job's reader step downloads without keeping and checks each document against the SHA-256 of the list "
            "in this inventory (reader documents section, below), and stops if one does not match (Roberto's "
            "decisions of 2026-12-21)."
        ),
        "todos": "## The other cited SHA-256",
        "todos_intro": "Each cited SHA-256 that has a kept copy, by status.",
        "detalhes": "{rotulo}: {n}",
        "cab_git": ["File in Git", "SHA-256", "Cited in"],
    },
}


def _conferencia(item: Mapping[str, Any], lang: str) -> str:
    """A conferência do regerável, do próprio item: o dia, o comando e o commit em que saiu o mesmo SHA-256."""
    c = item.get("conferencia")
    if not c:
        return ""
    if lang == "pt":
        return (f" Conferência: refeito em {_d(c['refeito_em'], lang)} por `{c['comando']}`, no commit "
                f"`{c['commit'][:7]}`, com o mesmo SHA-256.")  # fmt: skip
    return (f" Check: rebuilt on {_d(c['refeito_em'], lang)} by `{c['comando']}`, at commit `{c['commit'][:7]}`, "
            "with the same SHA-256.")  # fmt: skip


def documento(inv: Mapping[str, Any], lang: str) -> str:
    t, r = TEXTO[lang], ROTULOS[lang]
    db, pv, amb, sec = inv["dados_brutos"], inv["privados"], inv["ambiente"], inv["sec"]
    itens = list(inv["itens"])
    por = {s: [i for i in itens if i["situacao"] == s] for s in SITUACOES}
    linhas = [t["titulo"].format(data=_d(inv["data"], lang)), "",
              t["intro"].format(json=JSON, commit=inv["commit_varrido"]), "", t["arquivo"], ""]  # fmt: skip
    datas = ", ".join(f"{_d(d, lang)}: {_n(n, lang)}" for d, n in sorted(db["por_data"].items()))
    copias, iguais = db["copias_do_manifesto_de_07_11"], db["iguais_ao_registro"]
    linhas += [
        t["branch"].format(
            commit=db["commit"],
            data=_d(inv["data"], lang),
            arquivos=_n(db["arquivos"], lang),
            bytes=_n(db["bytes"], lang),
            maior=db["maior"]["caminho"],
            maior_bytes=_n(db["maior"]["bytes"], lang),
        ),
        t["reescrita"].format(
            data=_d(db["reescrita"]["data"], lang),
            n=_n(len(db["reescrita"]["commits"]), lang),
            fora=_n(db["reescrita"]["originais_fora"], lang),
            copia=db["reescrita"]["copia"]["caminho"],
            sha=db["reescrita"]["copia"]["sha256"],
        ),
        t["por_data"].format(lista=datas),
        t["gerados_db"].format(n=_n(db["gerados"], lang)),
        t["iguais"].format(total=_n(copias, lang), iguais=_n(iguais, lang), diferentes=_n(copias - iguais, lang)),
        t["privados"].format(arquivos=_n(pv["arquivos"], lang), bytes=_n(pv["bytes"], lang), commit=pv["commit"]),
        t["ambiente"].format(
            python=amb["python"],
            pacotes=_n(amb["pacotes"], lang),
            lock=amb["requirements_lock_sha256"],
            pasta=amb["pasta"],
            arquivos=_n(amb["arquivos"], lang),
            bytes=_n(amb["bytes"], lang),
            comando=amb["ensaio"]["comando"],
            iguais=_n(amb["ensaio"]["iguais"], lang),
            comparadas=_n(amb["ensaio"]["comparadas"], lang),
        ),
        t["sec"].format(
            arquivos=_n(sec["arquivos"], lang),
            bytes=_n(sec["bytes"], lang),
            fsds=_n(sec["fsds_arquivos"], lang),
            fsds_bytes=_n(sec["fsds_bytes"], lang),
            sub_bytes=_n(sec["submissions_bytes"], lang),
            era_bytes=_n(sec["pacote_python_bytes"], lang),
            guardado=_d(sec["guardado_em"], lang),
        ),
        t["regra"],
        "",
        t["resumo"],
        "",
        "| " + " | ".join(t["resumo_cab"]) + " |",
        "| --- | ---: |",
    ]
    for s in SITUACOES:
        if por[s]:
            linhas.append(f"| {r[s]} | {_n(len(por[s]), lang)} |")
    linhas += [f"| **{t['total']}** | **{_n(len(itens), lang)}** |", ""]
    perdidos = por["perdida"]
    cvm = [i for i in perdidos if i["tipo"] in ("download-cvm", "download-bcb")]
    outros = [i for i in perdidos if i not in cvm]
    linhas += [t["perdidos"], "", t["perdidos_intro"], "", t["perdidos_cvm"], ""]
    linhas += _tabela(cvm, lang, afeta=True)
    linhas += ["", t["perdidos_outros"], ""]
    linhas += _tabela(outros, lang, afeta=True)
    rec = inv["recuperacao"]
    recuperados = [i for i in itens if i.get("recuperado_em") == rec["data"]]
    linhas += ["", t["recuperados"], "", t["recuperados_intro"].format(
        data=_d(rec["data"], lang), n=_n(len(recuperados), lang), alvos=_n(rec["alvos"], lang),
        anunciados=_n(rec["edgar"]["bytes_anunciados"], lang), registrados=_n(rec["edgar"]["bytes_registrados"], lang),
    ), ""]  # fmt: skip
    linhas += ["| " + " | ".join(t["cab_recuperados"]) + " |", "|" + " --- |" * len(t["cab_recuperados"])]
    for i in recuperados:
        onde = f"{r[i['situacao']]}: `{i['guardado_em']}`"
        linhas.append(f"| `{i['arquivo']}` | {_d(i['recuperado_em'], lang)} | `{i['sha256']}` | {onde} | "
                      f"{_citado(i, lang)} |")  # fmt: skip
    linhas += _leitor(inv, lang)
    secs = [i for i in itens if i["tipo"] == "download-sec" and i["situacao"] != "perdida"]
    secs += [i for i in itens if i["tipo"] == "download-outro" and i["arquivo"].startswith("era_py/")]
    linhas += ["", t["sec_titulo"], "", t["sec_intro"], ""]
    linhas += _tabela(secs, lang, afeta=True)
    gerados = [i for i in itens if i["tipo"] in DECLARAVEIS]
    linhas += ["", t["gerados"], "", t["gerados_intro"], ""]
    cab = ["Arquivo", "Situação", "SHA-256", "O que é"] if lang == "pt" else ["File", "Status", "SHA-256", "What it is"]
    linhas += ["| " + " | ".join(cab) + " |", "|" + " --- |" * len(cab)]
    for i in gerados:
        linhas.append(f"| `{i['arquivo']}` | {r[i['situacao']]} | `{i['sha256']}` | {i['afeta'][lang]}"
                      f"{_conferencia(i, lang)} |")  # fmt: skip
    linhas += _sem_nomes(inv, lang)
    linhas += ["", t["guarda_privado"]]
    linhas += ["", t["trava"], "", t["trava_texto"].format(excecoes=_n(len(inv["excecoes"]), lang)), "",
               t["trava_enet"], ""]  # fmt: skip
    linhas += [t["todos"], "", t["todos_intro"], ""]
    for s in ("dados-brutos", "estudo-2-dados", "chiocca-dados-privados", "git"):
        grupo = [i for i in por[s] if i["tipo"] not in DECLARAVEIS and i not in secs]
        if not grupo:
            continue
        linhas += ["<details>", f"<summary>{t['detalhes'].format(rotulo=r[s], n=_n(len(grupo), lang))}</summary>", ""]
        if s == "git":
            linhas += ["| " + " | ".join(t["cab_git"]) + " |", "| --- | --- | --- |"]
            linhas += [f"| `{i['arquivo']}` | `{i['sha256']}` | {_citado(i, lang)} |" for i in grupo]
        else:
            linhas += _tabela(grupo, lang, afeta=False)
        linhas += ["", "</details>", ""]
    return "\n".join(linhas).rstrip("\n") + "\n"


def _sem_nomes(inv: Mapping[str, Any], lang: str) -> list[str]:
    """A seção das versões sem nomes (BR-19, opção A), se a cadeia estiver no inventário."""
    sn = inv.get("sem_nomes")
    if not sn:
        return []
    t = TEXTO[lang]
    comp = sn["estudo_1"]["comparacao"]
    linhas = ["", t["sem_nomes"], "", t["sem_nomes_intro"].format(
        script=sn["script"]["caminho"], script_sha=sn["script"]["sha256"], data=sn["data"],
        data_br=_d(sn["data"], lang),
        n=_n(len(sn["cadeia"]), lang), copiados=_n(len(sn["copiados"]), lang), iguais=_n(comp["iguais"], lang),
        comparadas=_n(comp["comparadas"], lang), saida=sn["estudo_1"]["saida_sha256"],
    ), ""]  # fmt: skip
    if ap := sn.get("apagados"):
        linhas += [t["sem_nomes_apagados"].format(
            data_br=_d(ap["data"], lang), n=_n(ap["arquivos"], lang), commit=ap["commit"][:7],
            antigo=ap["commit_antes_da_reescrita"][:7], reescrita=_d(inv["dados_brutos"]["reescrita"]["data"], lang),
            itens=_n(ap["itens_no_privado"], lang),
        ), ""]  # fmt: skip
    if e2 := sn.get("estudo_2_dados"):
        emenda = {"pt": "emenda 6 ao pré-registro do estudo 2", "en": "amendment 6 to the study 2 pre-registration"}
        linhas += [t["sem_nomes_estudo_2"].format(
            data_br=_d(e2["data"], lang), emenda=emenda[lang], commit=e2["commit"][:7],
            entraram=", ".join(f"`{x['caminho']}`" for x in e2["entraram"]),
            fora=", ".join(f"`{x['caminho']}`" for x in e2["fora_da_vista"]),
        ), ""]  # fmt: skip
    linhas += ["<details>", f"<summary>{t['sem_nomes_detalhes'].format(n=_n(len(sn['cadeia']), lang))}</summary>", ""]
    linhas += ["| " + " | ".join(t["cab_sem_nomes"]) + " |", "| --- | --- | --- | --- |"]
    for e in sn["cadeia"]:
        colunas = ", ".join(f"`{c}`" for tab in sorted(e["esvaziados"]) for c in e["esvaziados"][tab])
        linhas.append(f"| `{e['arquivo']}` | `{e['original']['sha256']}` | `{e['sem_nomes']['sha256']}` | {colunas} |")
    return [*linhas, "", "</details>"]


def _leitor(inv: Mapping[str, Any], lang: str) -> list[str]:
    """A seção dos documentos do leitor (decisão de Roberto de 21/12/2026), se a lista estiver no inventário."""
    dl = inv.get("documentos_do_leitor")
    if not dl:
        return []
    t = TEXTO[lang]
    docs = dl["documentos"]
    shas = [d[k] for d in docs for k in ("notas", "relatorio") if d.get(k)]
    linhas = ["", t["leitor"], "", t["leitor_intro"].format(
        docs=_n(dl["documentos_na_demonstracao"], lang), gh=dl["gh_pages"],
        arquivos=_n(dl["arquivos_na_demonstracao"], lang),
        data=_d(dl["data"], lang), bateram=_n(len(shas), lang), distintos=_n(len(set(shas)), lang),
    ), ""]  # fmt: skip
    if dl["nao_bateram"]:
        lista = "; ".join(f"{x['num_doc']} ({x['tipo']}, {x['motivo']})" for x in dl["nao_bateram"])
        linhas += [t["leitor_nao"].format(n=_n(len(dl["nao_bateram"]), lang), lista=lista), ""]
    else:
        linhas += [t["leitor_todos"].format(arquivos=_n(dl["arquivos_na_demonstracao"], lang),
                                            docs=_n(len(docs), lang)), ""]  # fmt: skip
    linhas += ["<details>", f"<summary>{t['leitor_detalhes'].format(n=_n(len(docs), lang))}</summary>", ""]
    linhas += ["| " + " | ".join(t["cab_leitor"]) + " |", "| ---: | --- | --- |"]
    for d in docs:
        celulas = [f"`{d[k]}`" if d.get(k) else "—" for k in ("notas", "relatorio")]
        linhas.append(f"| {d['num_doc']} | " + " | ".join(celulas) + " |")
    return [*linhas, "", "</details>"]


def grava_documentos(raiz: Path = RAIZ) -> None:
    inv = le_inventario(raiz)
    for lang, caminho in DOCUMENTOS.items():
        (raiz / caminho).write_text(documento(inv, lang), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--documentos", action="store_true", help="regera os documentos PT e EN a partir do JSON")
    ap.add_argument("--conferir", action="store_true", help="roda a trava e confere o JSON com os branches")
    a = ap.parse_args(argv)
    if a.documentos:
        grava_documentos()
    if a.conferir:
        problemas = problemas_da_trava()
        for p in problemas:
            print(p)
        print(f"{len(problemas)} problemas")
        return 1 if problemas else 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
