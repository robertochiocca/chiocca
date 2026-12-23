"""Conferência de reprodução do estudo 1 (decisão de Roberto de 15/12/2026).

Não é um experimento do laboratório: refaz o estudo 1 com o código congelado, sem mudar nenhuma linha, sobre as cópias
guardadas no branch `dados-brutos`, e confere cada número de `docs/resultados_numeros.json`. Roda sozinha, antes do
BR-EXP-001, e não usa nada do módulo dele. A regra está em `docs/auditoria/reproducao_estudo_1.json`, escrita antes de
rodar, e nos documentos gerados dele (PT e EN).

Passos de `rodar`, numa pasta nova fora do repositório:
1. checkout do commit da execução do estudo 1 (`COMMIT`) com `git worktree`, sem mudança local; confere o SHA-256 dos
   arquivos do estudo 1 registrados em `docs/estudo_2_codigo_congelado.json` e o do CDI versionado;
2. copia para `data/brutos/cvm/` do checkout as entradas (DFP e FCA de 2010 a 2023 e o cadastro) do `dados-brutos`,
   com o SHA-256 conferido no manifesto do branch; nenhum arquivo de exercício de 2024 em diante entra na pasta;
3. monta a base com a função congelada (`montar_base.monta`) e os exercícios de 2010 a 2023;
4. copia do `dados-brutos` as versões do ENET que a montagem pediu (`pendentes.txt`), com o SHA-256 conferido; se faltar
   alguma, para antes dos sinais (o código congelado não baixa nada) e grava a parada, com a lista, no JSON;
5. monta de novo, confere que nada ficou pendente e roda os sinais, a secundária da emenda 5, a Americanas e o
   relatório;
6. compara cada folha do JSON regerado com a do registrado (mesmo tipo e mesmo valor, sem tolerância); só ficam fora a
   hora do início e a do fim da execução.

A primeira execução parou no passo 4: 210 versões do ENET nunca tinham sido guardadas. A emenda de Roberto de 15/12/2026
(`emenda` no JSON, escrita por `python -m chiocca.reproducao_estudo_1 emenda` e enviada num commit próprio antes da
segunda execução) fixa as versões do ENET: as 154 cópias de 23 e 24/11/2026 e as 210 baixadas e guardadas em 15/12/2026
por `chiocca.enet_guardado`. A segunda execução usa só essa lista, com a mesma regra, e grava o resultado na emenda; o
da primeira fica como foi gravado.

A checagem mensal (decisão de Roberto de 21/12/2026): `conferir PASTA` refaz os mesmos passos, com as entradas e as
versões do ENET registradas na emenda, e compara cada número de `docs/resultados_numeros.json` e o SHA-256 registrado da
saída empresa a empresa, sem gravar nada no JSON e sem mostrar nenhum valor; sai com 1 se algum não bater. Roda no
workflow agendado `.github/workflows/checagem-mensal.yml`.

As versões sem nomes (BR-19, opção A, decisão de Roberto em resposta ao relatório de 21/12/2026, à noite): os originais
das entradas têm dado de pessoa e ficam só no `chiocca-dados-privados`; no `dados-brutos` fica a versão sem nomes de
cada um (`chiocca/sem_nomes.py`). A checagem mensal aceita a versão sem nomes pela cadeia do inventário dos dados brutos
(`sem_nomes` em `docs/auditoria/inventario_dados_brutos.json`: o SHA-256 do original, o script e o SHA-256 da versão
sem nomes): para cada entrada registrada cujo original está na cadeia, copia a versão sem nomes, com o SHA-256 dela
conferido. Antes de qualquer envio, o estudo 1 com as versões sem nomes saiu com as 3.884 folhas iguais e o mesmo
SHA-256 da saída empresa a empresa (`sem_nomes` em `docs/auditoria/reproducao_estudo_1.json`).

A correção de privacidade do gabarito (BR-19, exceção decidida por Roberto no item 5 da mesma resposta): só as colunas
`notas` e `notas_en` da linha 3 de `data/gabarito_casos.csv` mudaram, com os nomes trocados pelo cargo que a própria
nota cita. O código do estudo 1 lê o gabarito da cópia do commit da execução; `conferir-gabarito` roda a checagem uma
vez com o gabarito do `main` posto nessa cópia e grava o resultado em `gabarito` no JSON (só contagens e SHA-256).

A segunda correção de privacidade do gabarito (BR-19, exceção decidida por Roberto no item 1 da resposta ao relatório
de 22/12/2026, à tarde, pela mesma regra): em `data/gabarito_casos.csv` e `data/gabarito_candidatos.csv`, os endereços
com o nome de quem assina passaram a citar o processo pelo número e pela data, e o nome de um diretor nas notas passou
ao cargo que a própria nota cita (`TROCAS_DO_GABARITO`). `conferir-trocas-do-gabarito` confere que só esses campos
mudaram desde a primeira correção, roda a checagem uma vez com o gabarito do ramo posto na cópia do commit e grava o
resultado em `gabarito_trocas` no JSON (só contagens e SHA-256).

A terceira correção do gabarito, a citação pública (BR-19, exceção decidida por Roberto no item 2 da resposta ao
relatório de 22/12/2026, à noite, pela mesma exceção mecânica): só a fonte principal dos dois casos cuja fonte o site
mostra como citação, nos dois arquivos, passou a trazer só o processo pelo número e a data (`CITACOES_DO_GABARITO`).
`conferir-citacoes-do-gabarito` confere que só esses campos mudaram desde a segunda correção, roda a checagem uma vez
com o gabarito do ramo posto na cópia do commit e grava o resultado em `gabarito_citacoes` no JSON.

Uso: `python -m chiocca.reproducao_estudo_1 rodar PASTA`, `python -m chiocca.reproducao_estudo_1 emenda`,
`python -m chiocca.reproducao_estudo_1 conferir PASTA`,
`python -m chiocca.reproducao_estudo_1 conferir-sem-nomes PASTA`,
`python -m chiocca.reproducao_estudo_1 conferir-gabarito PASTA`,
`python -m chiocca.reproducao_estudo_1 conferir-trocas-do-gabarito PASTA`,
`python -m chiocca.reproducao_estudo_1 conferir-citacoes-do-gabarito PASTA` e
`python -m chiocca.reproducao_estudo_1 --documentos`
(regera os documentos PT e EN a partir do JSON).
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import subprocess
import sys
from collections.abc import Iterator, Mapping, Sequence
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

RAIZ = Path(__file__).resolve().parents[1]
JSON = "docs/auditoria/reproducao_estudo_1.json"
DOCUMENTOS = {"pt": "docs/auditoria/reproducao-estudo-1.md", "en": "docs/en/audit/study-1-reproduction.md"}
NUMEROS = "docs/resultados_numeros.json"
MANIFESTO_07_11 = "data/manifesto_brutos.csv"
REGISTRO_DO_CODIGO = "docs/estudo_2_codigo_congelado.json"
COMMIT = "891d5994a47645ba2f6b1da87db3bcd0bc5aac96"  # execucao.commit em docs/resultados_numeros.json
PRIMEIRO, ULTIMO = 2010, 2023
DATA_DAS_TROCAS = "2026-11-23"  # as cópias guardadas no lugar das de 07/11/2026 que se perderam
EXCLUIDAS = (("execucao", "inicio_utc"), ("execucao", "fim_utc"))  # a hora da execução, não um resultado
SAIDA = "resultados/sinais_empresa_ano.csv"  # o resultado empresa a empresa (alerta por companhia: nunca público)
DATA_DA_EMENDA = "2026-12-15"  # a emenda de Roberto depois da parada no ENET
DATAS_DO_ENET = ("2026-11-23", "2026-11-24")  # as cópias do ENET guardadas antes da primeira execução
MANIFESTO_DO_ENET = "data/enet_manifesto.csv"  # o SHA-256 de cada download guardado do ENET (chiocca.enet_guardado)
INVENTARIO = "docs/auditoria/inventario_dados_brutos.json"  # a cadeia das versões sem nomes (`sem_nomes`)
GABARITO = "data/gabarito_casos.csv"  # lido pelo código do estudo 1 na cópia do commit da execução
NOTAS_DO_GABARITO = [(3, "notas"), (3, "notas_en")]  # a correção de privacidade (BR-19): linha do arquivo e coluna
GABARITO_CANDIDATOS = "data/gabarito_candidatos.csv"  # não é lido pelo código do estudo 1
# A segunda correção de privacidade (BR-19, exceção decidida por Roberto no item 1 da resposta ao relatório de
# 22/12/2026, à tarde): os endereços com o nome de quem assina e o nome de um diretor nas notas (PT e EN), a partir dos
# arquivos do commit abaixo (o merge do PR 25, com a primeira correção); linha do arquivo e coluna de cada campo.
COMMIT_DA_PRIMEIRA_CORRECAO = "d092d7f997a15a2c40f8f5f4d1f957d461e518fe"
TROCAS_DO_GABARITO = {
    GABARITO: [(5, "fonte_secundaria_url"), (16, "fonte_secundaria_url"), (22, "notas"), (22, "notas_en"),
               (26, "fonte_principal_url"), (26, "fonte_secundaria_url"), (34, "fonte_principal_url")],
    GABARITO_CANDIDATOS: [(3, "fonte_secundaria_url"), (14, "fonte_secundaria_url"), (20, "notas"), (20, "notas_en"),
                          (24, "fonte_principal_url"), (24, "fonte_secundaria_url"), (32, "fonte_principal_url")],
}  # fmt: skip
# A terceira correção (BR-19, exceção decidida por Roberto no item 2 da resposta ao relatório de 22/12/2026, à noite):
# a fonte principal de `fibam` e de `jb_duarte`, a partir dos arquivos do commit da segunda correção, passou a trazer só
# o processo pelo número e a data, sem a nota interna; linha do arquivo e coluna de cada campo.
COMMIT_DA_SEGUNDA_CORRECAO = "4944ba0f4b1c677ec07bb1da5e641406b46494b0"
CITACOES_DO_GABARITO = {
    GABARITO: [(26, "fonte_principal_url"), (34, "fonte_principal_url")],
    GABARITO_CANDIDATOS: [(24, "fonte_principal_url"), (32, "fonte_principal_url")],
}
PASTA_SEM_NOMES = "cvm/sem-nomes"  # as versões sem nomes no `dados-brutos` (chiocca/sem_nomes.py)
# As palavras de Roberto na emenda (PT, como ele escreveu; EN, a tradução, com as datas em dia/mês como no original).
PALAVRAS_DA_EMENDA = {
    "pt": [
        "as entradas são as cópias guardadas: as de 07/11 que sobraram ou foram recuperadas; no lugar das outras, as "
        "de 23/11; as 154 versões do ENET de 23 e 24/11; e as 210 de 15/12",
        "o que o teste mostra: se as cópias guardadas hoje reproduzem cada número registrado do estudo 1, e não que as "
        "cópias de 07/11 reproduziriam",
        "a evidência a favor de os documentos do ENET não mudarem: no item 3, o documento 112049 do ENET e os três do "
        "IPE voltaram com os mesmos bytes. É evidência, não prova.",
    ],
    "en": [
        "the inputs are the kept copies: the ones of 07/11 that remained or were recovered; in place of the others, "
        "the ones of 23/11; the 154 ENET versions of 23 and 24/11; and the 210 of 15/12",
        "what the test shows: whether the copies kept today reproduce every registered number of study 1, and not "
        "that the copies of 07/11 would",
        "the evidence in favour of the ENET documents not changing: in item 3, ENET document 112049 and the three IPE "
        "ones came back with the same bytes. It is evidence, not proof.",
    ],
}
# a montagem do ponto de entrada de 2010 a 2023 (chiocca/montar_base_ate_2023.py), que não existia no commit
MONTAGEM = ["-c", "from chiocca import base, montar_base; from chiocca.cvm import Fontes; "
            "f = Fontes(base.BRUTOS, base.CACHE_ENET); m = montar_base.monta(f, range(2010, 2024)); "
            "print(m.groupby(['exercicio', 'status']).size().unstack(fill_value=0).to_string())"]  # fmt: skip
DEPOIS_DA_MONTAGEM = (["-m", "chiocca.sinais_amostra"], ["-m", "chiocca.emenda5"], ["-m", "chiocca.americanas"],
                      ["-m", "chiocca.relatorio_resultados"])  # fmt: skip


# ----------------------------------------------------------------------------------------------------------------------
# As entradas


def nomes_das_entradas() -> list[str]:
    anos = range(PRIMEIRO, ULTIMO + 1)
    dfp, fca = [f"dfp_cia_aberta_{a}.zip" for a in anos], [f"fca_cia_aberta_{a}.zip" for a in anos]
    return dfp + fca + ["cad_cia_aberta.csv"]


def _manifesto_dados_brutos(raiz: Path) -> list[dict[str, str]]:
    from chiocca.inventario_dados_brutos import manifesto_dados_brutos

    return manifesto_dados_brutos(raiz)


def manifesto_07_11(raiz: Path = RAIZ) -> dict[str, str]:
    with (raiz / MANIFESTO_07_11).open(encoding="utf-8") as f:
        return {r["arquivo"]: r["sha256"] for r in csv.DictReader(f)}


def _download(caminho: str) -> bool:
    """Uma cópia de download no `dados-brutos`: não a linha do privado, nem o ENET, nem a versão sem nomes."""
    return bool(caminho) and "/enet/" not in caminho and not caminho.startswith(PASTA_SEM_NOMES + "/")


def entradas(dados_brutos: Sequence[Mapping[str, str]], registro: Mapping[str, str]) -> list[dict[str, Any]]:
    """A cópia de cada entrada no `dados-brutos`: a de bytes iguais aos de 07/11/2026, se houver; senão, a da troca.
    Só as linhas dos downloads (não as do privado nem as das versões sem nomes, que entram pela cadeia)."""
    out = []
    for nome in nomes_das_entradas():
        copias = sorted((r for r in dados_brutos if r["arquivo"] == nome and _download(r["caminho"])),
                        key=lambda r: r["caminho"])  # fmt: skip
        antigo = registro.get(nome)
        iguais = [r for r in copias if antigo is not None and r["sha256"] == antigo]
        trocas = [r for r in copias if r["caminho"] == f"brutos/{DATA_DAS_TROCAS}/{nome}"]
        escolhida = iguais[0] if iguais else (trocas[0] if trocas else None)
        if escolhida is None:
            raise SystemExit(f"reprodução do estudo 1: {nome} não está guardado no dados-brutos")
        out.append({"arquivo": nome, "caminho": escolhida["caminho"], "sha256": escolhida["sha256"],
                    "sha256_07_11": antigo, "igual_a_07_11": bool(iguais)})  # fmt: skip
    return out


def enet_guardado(dados_brutos: Sequence[Mapping[str, str]]) -> dict[str, dict[str, str]]:
    """NumeroSequencialDocumento -> a cópia da tabela do ENET no `dados-brutos` (a mais antiga, se houver duas)."""
    out: dict[str, dict[str, str]] = {}
    for r in sorted(dados_brutos, key=lambda r: r["caminho"]):
        if "/enet/" in r["caminho"] and r["arquivo"].endswith("_con.csv"):
            out.setdefault(r["arquivo"].removesuffix("_con.csv"), dict(r))
    return out


def pendentes(texto: str) -> list[tuple[str, int]]:
    return [(p[0], int(p[1])) for p in (linha.split() for linha in texto.splitlines()) if p]


def enet_da_emenda(
    dados_brutos: Sequence[Mapping[str, str]], faltam: Sequence[Mapping[str, Any]]
) -> list[dict[str, str]]:
    """As versões do ENET da emenda: as cópias de 23 e 24/11/2026 e, das que faltaram, as guardadas em 15/12/2026."""
    pedidas = {str(f["num_doc"]) for f in faltam}
    out = []
    for n, r in enet_guardado(dados_brutos).items():
        data = r["caminho"].split("/")[1]
        if data in DATAS_DO_ENET or (n in pedidas and data == DATA_DA_EMENDA):
            out.append({"num_doc": n, "caminho": r["caminho"], "sha256": r["sha256"]})
    sem = pedidas - {e["num_doc"] for e in out}
    if sem:
        raise SystemExit(
            f"reprodução do estudo 1: {len(sem)} das versões que faltaram não estão guardadas de {DATA_DA_EMENDA}"
        )
    return sorted(out, key=lambda e: int(e["num_doc"]))


# ----------------------------------------------------------------------------------------------------------------------
# A comparação


def folhas(x: Any, caminho: tuple[Any, ...] = ()) -> Iterator[tuple[tuple[Any, ...], Any]]:
    """Cada valor final do JSON, com o caminho; um dicionário ou uma lista vazios também são folhas."""
    if isinstance(x, dict) and x:
        for k, v in x.items():
            yield from folhas(v, caminho + (k,))
    elif isinstance(x, list) and x:
        for i, v in enumerate(x):
            yield from folhas(v, caminho + (i,))
    else:
        yield caminho, x


def _igual(a: Any, b: Any) -> bool:
    return type(a) is type(b) and a == b


def compara(registrado: Any, regerado: Any, excluidas: Sequence[tuple[Any, ...]] = EXCLUIDAS) -> dict[str, Any]:
    """Folha a folha: mesmo tipo e mesmo valor, sem tolerância; folha a mais ou a menos também é diferença."""
    a, b = dict(folhas(registrado)), dict(folhas(regerado))
    fora = {tuple(e) for e in excluidas}
    diferentes = []
    for c in sorted(set(a) | set(b), key=lambda c: [str(x) for x in c]):
        if c in fora:
            continue
        if c not in a or c not in b or not _igual(a[c], b[c]):
            diferentes.append({"caminho": [str(x) for x in c], "registrado": a.get(c, "(falta)"),
                               "regerado": b.get(c, "(falta)")})  # fmt: skip
    comparadas = len((set(a) | set(b)) - fora)
    return {"folhas": len(a), "excluidas": len(fora & set(a)), "comparadas": comparadas,
            "iguais": comparadas - len(diferentes), "diferentes": diferentes}  # fmt: skip


# ----------------------------------------------------------------------------------------------------------------------
# A execução


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _git(raiz: Path, *args: str) -> bytes:
    return subprocess.run(["git", "-C", str(raiz), *args], capture_output=True, check=True).stdout


def copia_do_branch(raiz: Path, caminho: str, sha256: str, destino: Path) -> None:
    """Copia um arquivo do `dados-brutos` sem abrir o conteúdo, só conferindo o SHA-256."""
    b = None
    for ref in ("origin/dados-brutos", "dados-brutos"):
        try:
            b = _git(raiz, "show", f"{ref}:{caminho}")
            break
        except subprocess.CalledProcessError:
            continue
    if b is None:
        raise SystemExit(f"reprodução do estudo 1: {caminho} não está no dados-brutos deste clone")
    if _sha(b) != sha256:
        raise SystemExit(f"reprodução do estudo 1: {caminho} tem SHA-256 {_sha(b)}, e o manifesto diz {sha256}")
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_bytes(b)


def cadeia_sem_nomes(raiz: Path = RAIZ) -> dict[str, dict[str, Any]]:
    """SHA-256 do original -> a versão sem nomes no `dados-brutos` (caminho e SHA-256), pela cadeia do inventário."""
    p = raiz / INVENTARIO
    sem = json.loads(p.read_text(encoding="utf-8")).get("sem_nomes") if p.exists() else None
    return {e["original"]["sha256"]: e["sem_nomes"] for e in (sem or {}).get("cadeia", [])}


def copia_da_entrada(raiz: Path, e: Mapping[str, Any], cadeia: Mapping[str, Mapping[str, Any]], destino: Path) -> bool:
    """Copia uma entrada registrada: a versão sem nomes, se o original estiver na cadeia; senão, o original. Devolve se
    foi a versão sem nomes."""
    elo = cadeia.get(e["sha256"])
    if elo is None:
        copia_do_branch(raiz, e["caminho"], e["sha256"], destino)
        return False
    copia_do_branch(raiz, elo["caminho"], elo["sha256"], destino)
    return True


def arquivos_do_estudo_1_registrados(raiz: Path = RAIZ) -> dict[str, str]:
    """Os arquivos do estudo 1 (fora de `chiocca/v2/`) no registro do código congelado, com o SHA-256."""
    reg = json.loads((raiz / REGISTRO_DO_CODIGO).read_text(encoding="utf-8"))
    out: dict[str, str] = {}
    for conjunto in reg["conjuntos"].values():
        out.update({a: s for a, s in conjunto.items() if not a.startswith("chiocca/v2/")})
    out.update(reg["entradas_versionadas"])
    return dict(sorted(out.items()))


def confere_checkout(raiz: Path, codigo: Path) -> int:
    if _git(codigo, "rev-parse", "HEAD").decode().strip() != COMMIT:
        raise SystemExit("reprodução do estudo 1: o checkout não está no commit da execução")
    if _git(codigo, "status", "--porcelain", "--untracked-files=no").strip():
        raise SystemExit("reprodução do estudo 1: o checkout tem mudança local")
    registrados = arquivos_do_estudo_1_registrados(raiz)
    for arq, sha in registrados.items():
        if _sha((codigo / arq).read_bytes()) != sha:
            raise SystemExit(f"reprodução do estudo 1: {arq} no checkout não tem o SHA-256 registrado")
    onde = subprocess.run([sys.executable, "-c", "import chiocca.base as b; print(b.__file__)"], cwd=codigo,
                          env=_ambiente(codigo), capture_output=True, text=True, check=True).stdout.strip()  # fmt: skip
    if Path(onde).resolve() != (codigo / "chiocca" / "base.py").resolve():
        raise SystemExit(f"reprodução do estudo 1: o Python importa o código de {onde}, não o do checkout")
    return len(registrados)


def _ambiente(codigo: Path) -> dict[str, str]:
    return dict(os.environ, PYTHONPATH=str(codigo), PYTHONDONTWRITEBYTECODE="1")


def _roda(codigo: Path, argumentos: Sequence[str], log: Path) -> None:
    env = _ambiente(codigo)
    with log.open("a", encoding="utf-8") as f:
        f.write(f"\n$ python {' '.join(argumentos)}\n")
        f.flush()
        r = subprocess.run([sys.executable, *argumentos], cwd=codigo, env=env, stdout=f, stderr=subprocess.STDOUT)
    if r.returncode != 0:
        raise SystemExit(f"reprodução do estudo 1: python {' '.join(argumentos)} saiu com {r.returncode} (veja {log})")


def vaga(dados: Mapping[str, Any]) -> str:
    """Onde entra o resultado: o da primeira execução, ou o da emenda, se a primeira parou no ENET e a emenda existe."""
    if dados.get("resultado") is None:
        return "primeira"
    emenda = dados.get("emenda")
    if emenda is not None and emenda.get("resultado") is None and "parou" in dados["resultado"]:
        return "emenda"
    raise SystemExit("reprodução do estudo 1: o resultado já está registrado; a conferência roda uma vez por regra")


def rodar(pasta: Path, raiz: Path = RAIZ) -> int:
    dados = le(raiz)
    onde = vaga(dados)
    alvo = dados if onde == "primeira" else dados["emenda"]
    if pasta.exists() and any(pasta.iterdir()):
        raise SystemExit(f"reprodução do estudo 1: {pasta} não está vazia")
    pasta.mkdir(parents=True, exist_ok=True)
    codigo, log = pasta / "codigo", pasta / "execucao.log"
    db = _manifesto_dados_brutos(raiz)
    esperadas = entradas(db, manifesto_07_11(raiz))
    if esperadas != dados["entradas"]:
        raise SystemExit("reprodução do estudo 1: as entradas do dados-brutos não são as escritas antes de rodar")
    inicio = datetime.now(timezone.utc).isoformat(timespec="seconds")
    _git(raiz, "worktree", "add", "--detach", str(codigo), COMMIT)
    n_registrados = confere_checkout(raiz, codigo)
    brutos, cache = codigo / "data" / "brutos" / "cvm", codigo / "data" / "cache" / "enet"
    for e in esperadas:
        copia_do_branch(raiz, e["caminho"], e["sha256"], brutos / e["arquivo"])
    _roda(codigo, MONTAGEM, log)
    pedidos = pendentes((cache / "pendentes.txt").read_text(encoding="utf-8"))
    guardado: Mapping[str, Mapping[str, str]] = (
        enet_guardado(db) if onde == "primeira" else {e["num_doc"]: e for e in dados["emenda"]["enet"]}
    )
    faltam: list[dict[str, Any]] = [{"num_doc": n, "versao": v} for n, v in pedidos if n not in guardado]
    if faltam:
        alvo["resultado"] = {
            "inicio_utc": inicio,
            "fim_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "arquivos_registrados_conferidos": n_registrados,
            "parou": {"etapa": "enet", "pedidas": len(pedidos), "guardadas": len(pedidos) - len(faltam),
                      "faltam": sorted(faltam, key=lambda e: int(e["num_doc"]))},
        }  # fmt: skip
        grava(dados, raiz)
        grava_documentos(raiz)
        print(f"parou antes dos sinais: {len(faltam)} das {len(pedidos)} versões do ENET pedidas não estão no "
              "dados-brutos (lista no JSON)")  # fmt: skip
        return 2
    enet: list[dict[str, Any]] = []
    for n, versao in pedidos:
        g = guardado[n]
        copia_do_branch(raiz, g["caminho"], g["sha256"], cache / Path(g["caminho"]).name)
        enet.append({"num_doc": n, "versao": versao, "caminho": g["caminho"], "sha256": g["sha256"]})
    _roda(codigo, MONTAGEM, log)
    if pendentes((cache / "pendentes.txt").read_text(encoding="utf-8")):
        raise SystemExit("reprodução do estudo 1: ainda há versões pendentes do ENET depois da segunda montagem")
    for m in DEPOIS_DA_MONTAGEM:
        _roda(codigo, m, log)
    registrado = json.loads((raiz / NUMEROS).read_text(encoding="utf-8"))
    regerado = json.loads((codigo / NUMEROS).read_text(encoding="utf-8"))
    comp = compara(registrado, regerado)
    saida = (codigo / SAIDA).read_bytes()
    alvo["resultado"] = {
        "inicio_utc": inicio,
        "fim_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "arquivos_registrados_conferidos": n_registrados,
        "enet": sorted(enet, key=lambda e: int(e["num_doc"])),
        "comparacao": comp,
        "bate": not comp["diferentes"],
        "saida": {"arquivo": SAIDA, "sha256": _sha(saida), "bytes": len(saida),
                  "linhas": saida.count(b"\n") - 1, "guardada_em": None},  # fmt: skip
    }
    grava(dados, raiz)
    grava_documentos(raiz)
    print(f"folhas comparadas: {comp['comparadas']}; iguais: {comp['iguais']}; diferentes: {len(comp['diferentes'])}")
    return 0 if alvo["resultado"]["bate"] else 1


# ----------------------------------------------------------------------------------------------------------------------
# A checagem mensal (decisão de Roberto de 21/12/2026)


def resumo_da_checagem(
    n_registrados: int, n_entradas: int, n_enet: int, comp: Mapping[str, Any], saida_igual: bool, n_sem_nomes: int = 0
) -> tuple[str, bool]:
    """O texto da checagem mensal, sem nenhum valor (só contagens e os nomes das folhas que diferem), e se bateu."""
    linhas = [
        "Checagem mensal do estudo 1 (python -m chiocca.reproducao_estudo_1 conferir)",
        f"arquivos do estudo 1 conferidos pelo SHA-256 registrado: {n_registrados}",
        f"entradas copiadas do dados-brutos, com o SHA-256 conferido: {n_entradas}",
        f"  das quais na versão sem nomes, pela cadeia do inventário: {n_sem_nomes}",
        f"versões do ENET da emenda de 15/12/2026, com o SHA-256 conferido: {n_enet}",
        f"folhas de {NUMEROS} comparadas: {comp['comparadas']}; iguais: {comp['iguais']}; "
        f"diferentes: {len(comp['diferentes'])}",
    ]
    linhas += [f"  difere: {'.'.join(d['caminho'])}" for d in comp["diferentes"]]
    linhas.append(f"saída empresa a empresa com o SHA-256 registrado: {'sim' if saida_igual else 'não'}")
    ok = not comp["diferentes"] and saida_igual
    linhas.append("bate: todos os números registrados" if ok else "NÃO BATE")
    return "\n".join(linhas), ok


def conferir(pasta: Path, raiz: Path = RAIZ) -> tuple[str, bool]:
    """A checagem mensal: `_confere` e o texto sem nenhum valor."""
    r = _confere(pasta, raiz)
    return resumo_da_checagem(r["arquivos_registrados"], r["entradas"], r["enet"], r["comparacao"], r["saida_igual"],
                              r["sem_nomes"])  # fmt: skip


def _confere(pasta: Path, raiz: Path = RAIZ, gabarito: bytes | None = None) -> dict[str, Any]:
    """Refaz o estudo 1 como `rodar`, com as entradas e as versões do ENET registradas na emenda de 15/12/2026, e
    compara com `docs/resultados_numeros.json` e com o SHA-256 registrado da saída empresa a empresa. Não grava nada no
    JSON nem nos documentos, e não mostra nenhum valor: é a checagem mensal do GitHub. Cada entrada cujo original está
    na cadeia das versões sem nomes entra pela versão sem nomes (BR-19), com o SHA-256 dela conferido. Com `gabarito`,
    esses bytes substituem o gabarito na cópia do commit antes de qualquer passo (`conferir_gabarito`)."""
    dados = le(raiz)
    registrado_da_emenda = (dados.get("emenda") or {}).get("resultado") or {}
    if not registrado_da_emenda.get("bate"):
        raise SystemExit("checagem mensal: a reprodução registrada (a da emenda de 15/12/2026) não está gravada")
    if pasta.exists() and any(pasta.iterdir()):
        raise SystemExit(f"checagem mensal: {pasta} não está vazia")
    pasta.mkdir(parents=True, exist_ok=True)
    codigo, log = pasta / "codigo", pasta / "execucao.log"
    esperadas = entradas(_manifesto_dados_brutos(raiz), manifesto_07_11(raiz))
    if esperadas != dados["entradas"]:
        raise SystemExit("checagem mensal: as entradas do dados-brutos não são as registradas")
    _git(raiz, "worktree", "add", "--detach", str(codigo), COMMIT)
    try:
        n_registrados = confere_checkout(raiz, codigo)
        if gabarito is not None:  # a correção de privacidade do gabarito (BR-19): o arquivo do main na cópia do commit
            (codigo / GABARITO).write_bytes(gabarito)
        brutos, cache = codigo / "data" / "brutos" / "cvm", codigo / "data" / "cache" / "enet"
        cadeia = cadeia_sem_nomes(raiz)
        n_sem_nomes = sum(copia_da_entrada(raiz, e, cadeia, brutos / e["arquivo"]) for e in esperadas)
        _roda(codigo, MONTAGEM, log)
        guardado = {e["num_doc"]: e for e in dados["emenda"]["enet"]}
        pedidos = pendentes((cache / "pendentes.txt").read_text(encoding="utf-8"))
        faltam = [n for n, _ in pedidos if n not in guardado]
        if faltam:
            raise SystemExit(f"checagem mensal: {len(faltam)} versões do ENET pedidas não estão na lista da emenda")
        for n, _ in pedidos:
            copia_do_branch(raiz, guardado[n]["caminho"], guardado[n]["sha256"],
                            cache / Path(guardado[n]["caminho"]).name)  # fmt: skip
        _roda(codigo, MONTAGEM, log)
        if pendentes((cache / "pendentes.txt").read_text(encoding="utf-8")):
            raise SystemExit("checagem mensal: ainda há versões pendentes do ENET depois da segunda montagem")
        for m in DEPOIS_DA_MONTAGEM:
            _roda(codigo, m, log)
        registrado = json.loads((raiz / NUMEROS).read_text(encoding="utf-8"))
        regerado = json.loads((codigo / NUMEROS).read_text(encoding="utf-8"))
        saida = _sha((codigo / SAIDA).read_bytes())
        return {"arquivos_registrados": n_registrados, "entradas": len(esperadas), "sem_nomes": n_sem_nomes,
                "enet": len(pedidos), "comparacao": compara(registrado, regerado), "saida_sha256": saida,
                "saida_igual": saida == registrado_da_emenda["saida"]["sha256"],
                "gabarito_sha256": _sha((codigo / GABARITO).read_bytes())}  # fmt: skip
    finally:
        subprocess.run(["git", "-C", str(raiz), "worktree", "remove", "--force", str(codigo)], capture_output=True,
                       check=False)  # fmt: skip


# ----------------------------------------------------------------------------------------------------------------------
# O JSON e os documentos


def le(raiz: Path = RAIZ) -> dict[str, Any]:
    dados: dict[str, Any] = json.loads((raiz / JSON).read_text(encoding="utf-8"))
    return dados


def _agora() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def conferir_sem_nomes(pasta: Path, raiz: Path = RAIZ) -> tuple[str, bool]:
    """Uma vez, antes de apagar os originais do `dados-brutos` (BR-19, opção A): a checagem mensal com todas as
    entradas pela versão sem nomes, gravada em `sem_nomes` no JSON (só contagens e SHA-256, nenhum valor)."""
    dados = le(raiz)
    if "sem_nomes" in dados:
        raise SystemExit("sem nomes: o resultado com as versões sem nomes já está gravado")
    inicio = _agora()
    r = _confere(pasta, raiz)
    if r["sem_nomes"] != len(dados["entradas"]):
        raise SystemExit(f"sem nomes: só {r['sem_nomes']} das {len(dados['entradas'])} entradas têm versão sem nomes")
    comp = r["comparacao"]
    dados = dict(dados)
    dados["sem_nomes"] = {
        "decisao": "resposta de Roberto ao relatório de 21/12/2026, à noite (BR-19, opção A)",
        "cadeia": INVENTARIO, "inicio": inicio, "fim": _agora(), "entradas_sem_nomes": r["sem_nomes"],
        "comparacao": {"comparadas": comp["comparadas"], "iguais": comp["iguais"],
                       "diferentes": [".".join(map(str, d["caminho"])) for d in comp["diferentes"]]},
        "saida_sha256": r["saida_sha256"], "saida_igual": r["saida_igual"],
        "bate": not comp["diferentes"] and r["saida_igual"],
    }  # fmt: skip
    grava(dados, raiz)
    grava_documentos(raiz)
    return resumo_da_checagem(r["arquivos_registrados"], r["entradas"], r["enet"], comp, r["saida_igual"],
                              r["sem_nomes"])  # fmt: skip


def gabarito_do_commit(raiz: Path = RAIZ) -> bytes:
    """O gabarito que o código do estudo 1 lê na cópia do commit da execução."""
    return _git(raiz, "show", f"{COMMIT}:{GABARITO}")


def colunas_mudadas(antes: bytes, depois: bytes) -> list[tuple[int, str]]:
    """(linha do arquivo, coluna) de cada campo que mudou entre dois gabaritos com o mesmo cabeçalho e as mesmas
    linhas; a linha 1 é o cabeçalho."""
    a = list(csv.reader(antes.decode("utf-8").splitlines()))
    d = list(csv.reader(depois.decode("utf-8").splitlines()))
    if a[0] != d[0] or len(a) != len(d):
        raise SystemExit("gabarito: o cabeçalho ou o número de linhas mudou")
    return [(i + 1, a[0][j]) for i in range(1, len(a)) for j in range(len(a[0])) if a[i][j] != d[i][j]]


def conferir_gabarito(pasta: Path, raiz: Path = RAIZ) -> tuple[str, bool]:
    """Uma vez, depois da correção de privacidade do gabarito (BR-19, exceção decidida por Roberto no item 5 da resposta
    ao relatório de 21/12/2026, à noite): a checagem mensal com o gabarito do `main` posto na cópia do commit da
    execução, gravada em `gabarito` no JSON (só contagens e SHA-256, nenhum valor)."""
    dados = le(raiz)
    if "gabarito" in dados:
        raise SystemExit("gabarito: o resultado com o gabarito corrigido já está gravado")
    antes, depois = gabarito_do_commit(raiz), (raiz / GABARITO).read_bytes()
    mudou = colunas_mudadas(antes, depois)
    if mudou != NOTAS_DO_GABARITO:
        raise SystemExit(f"gabarito: a exceção só cobre as notas da linha 3, e mudou {mudou}")
    inicio = _agora()
    r = _confere(pasta, raiz, gabarito=depois)
    comp = r["comparacao"]
    dados = dict(dados)
    dados["gabarito"] = {
        "decisao": "exceção decidida por Roberto, item 5 da resposta ao relatório de 21/12/2026, à noite (BR-19)",
        "arquivo": GABARITO, "linha": NOTAS_DO_GABARITO[0][0], "colunas": [c for _, c in NOTAS_DO_GABARITO],
        "sha256_antes": _sha(antes), "sha256_depois": _sha(depois), "sha256_lido": r["gabarito_sha256"],
        "inicio": inicio, "fim": _agora(), "entradas_sem_nomes": r["sem_nomes"],
        "comparacao": {"comparadas": comp["comparadas"], "iguais": comp["iguais"],
                       "diferentes": [".".join(map(str, d["caminho"])) for d in comp["diferentes"]]},
        "saida_sha256": r["saida_sha256"], "saida_igual": r["saida_igual"],
        "bate": not comp["diferentes"] and r["saida_igual"] and r["gabarito_sha256"] == _sha(depois),
    }  # fmt: skip
    grava(dados, raiz)
    grava_documentos(raiz)
    return resumo_da_checagem(r["arquivos_registrados"], r["entradas"], r["enet"], comp, r["saida_igual"],
                              r["sem_nomes"])  # fmt: skip


def gabarito_da_primeira_correcao(raiz: Path, arquivo: str) -> bytes:
    """O arquivo do gabarito como estava depois da primeira correção (o do merge do PR 25)."""
    return _git(raiz, "show", f"{COMMIT_DA_PRIMEIRA_CORRECAO}:{arquivo}")


def conferir_trocas_do_gabarito(pasta: Path, raiz: Path = RAIZ) -> tuple[str, bool]:
    """Uma vez, depois da segunda correção de privacidade do gabarito (BR-19, exceção decidida por Roberto no item 1 da
    resposta ao relatório de 22/12/2026, à tarde): confere que, desde a primeira correção, só os campos de
    `TROCAS_DO_GABARITO` mudaram nos dois arquivos, roda a checagem mensal com o gabarito do ramo posto na cópia do
    commit da execução e grava o resultado em `gabarito_trocas` no JSON (só contagens e SHA-256, nenhum valor)."""
    dados = le(raiz)
    if "gabarito_trocas" in dados:
        raise SystemExit("gabarito: o resultado da segunda correção já está gravado")
    if "gabarito" not in dados:
        raise SystemExit("gabarito: a primeira correção não está gravada")
    arquivos = {}
    for arquivo, esperadas in TROCAS_DO_GABARITO.items():
        antes, depois = gabarito_da_primeira_correcao(raiz, arquivo), (raiz / arquivo).read_bytes()
        mudou = colunas_mudadas(antes, depois)
        if mudou != esperadas:
            raise SystemExit(
                f"gabarito: a exceção só cobre os campos da segunda correção, e em {arquivo} mudou {mudou}"
            )
        arquivos[arquivo] = {"sha256_antes": _sha(antes), "sha256_depois": _sha(depois),
                             "campos": [[linha, coluna] for linha, coluna in mudou]}  # fmt: skip
    if arquivos[GABARITO]["sha256_antes"] != dados["gabarito"]["sha256_depois"]:
        raise SystemExit("gabarito: o ponto de partida não é o gabarito da primeira correção")
    depois = (raiz / GABARITO).read_bytes()
    inicio = _agora()
    r = _confere(pasta, raiz, gabarito=depois)
    comp = r["comparacao"]
    dados = dict(dados)
    dados["gabarito_trocas"] = {
        "decisao": "exceção decidida por Roberto, item 1 da resposta ao relatório de 22/12/2026, à tarde (BR-19)",
        "arquivos": arquivos, "lido_pelo_estudo_1": GABARITO, "sha256_lido": r["gabarito_sha256"],
        "inicio": inicio, "fim": _agora(), "entradas_sem_nomes": r["sem_nomes"],
        "comparacao": {"comparadas": comp["comparadas"], "iguais": comp["iguais"],
                       "diferentes": [".".join(map(str, d["caminho"])) for d in comp["diferentes"]]},
        "saida_sha256": r["saida_sha256"], "saida_igual": r["saida_igual"],
        "bate": not comp["diferentes"] and r["saida_igual"] and r["gabarito_sha256"] == _sha(depois),
    }  # fmt: skip
    grava(dados, raiz)
    grava_documentos(raiz)
    return resumo_da_checagem(r["arquivos_registrados"], r["entradas"], r["enet"], comp, r["saida_igual"],
                              r["sem_nomes"])  # fmt: skip


def gabarito_da_segunda_correcao(raiz: Path, arquivo: str) -> bytes:
    """O arquivo do gabarito como estava depois da segunda correção (commit 4944ba0)."""
    return _git(raiz, "show", f"{COMMIT_DA_SEGUNDA_CORRECAO}:{arquivo}")


def conferir_citacoes_do_gabarito(pasta: Path, raiz: Path = RAIZ) -> tuple[str, bool]:
    """Uma vez, depois da terceira correção do gabarito, a citação pública (BR-19, exceção decidida por Roberto no item
    2 da resposta ao relatório de 22/12/2026, à noite): confere que, desde a segunda correção, só os campos de
    `CITACOES_DO_GABARITO` mudaram nos dois arquivos, roda a checagem mensal com o gabarito do ramo posto na cópia do
    commit da execução e grava o resultado em `gabarito_citacoes` no JSON (só contagens e SHA-256, nenhum valor)."""
    dados = le(raiz)
    if "gabarito_citacoes" in dados:
        raise SystemExit("gabarito: o resultado da terceira correção já está gravado")
    if "gabarito_trocas" not in dados:
        raise SystemExit("gabarito: a segunda correção não está gravada")
    arquivos = {}
    for arquivo, esperadas in CITACOES_DO_GABARITO.items():
        antes, depois = gabarito_da_segunda_correcao(raiz, arquivo), (raiz / arquivo).read_bytes()
        mudou = colunas_mudadas(antes, depois)
        if mudou != esperadas:
            raise SystemExit(
                f"gabarito: a exceção só cobre os campos da terceira correção, e em {arquivo} mudou {mudou}"
            )
        if _sha(antes) != dados["gabarito_trocas"]["arquivos"][arquivo]["sha256_depois"]:
            raise SystemExit("gabarito: o ponto de partida não é o gabarito da segunda correção")
        arquivos[arquivo] = {"sha256_antes": _sha(antes), "sha256_depois": _sha(depois),
                             "campos": [[linha, coluna] for linha, coluna in mudou]}  # fmt: skip
    depois = (raiz / GABARITO).read_bytes()
    inicio = _agora()
    r = _confere(pasta, raiz, gabarito=depois)
    comp = r["comparacao"]
    dados = dict(dados)
    dados["gabarito_citacoes"] = {
        "decisao": "exceção decidida por Roberto, item 2 da resposta ao relatório de 22/12/2026, à noite (BR-19)",
        "arquivos": arquivos, "lido_pelo_estudo_1": GABARITO, "sha256_lido": r["gabarito_sha256"],
        "inicio": inicio, "fim": _agora(), "entradas_sem_nomes": r["sem_nomes"],
        "comparacao": {"comparadas": comp["comparadas"], "iguais": comp["iguais"],
                       "diferentes": [".".join(map(str, d["caminho"])) for d in comp["diferentes"]]},
        "saida_sha256": r["saida_sha256"], "saida_igual": r["saida_igual"],
        "bate": not comp["diferentes"] and r["saida_igual"] and r["gabarito_sha256"] == _sha(depois),
    }  # fmt: skip
    grava(dados, raiz)
    grava_documentos(raiz)
    return resumo_da_checagem(r["arquivos_registrados"], r["entradas"], r["enet"], comp, r["saida_igual"],
                              r["sem_nomes"])  # fmt: skip


def grava(dados: Mapping[str, Any], raiz: Path = RAIZ) -> None:
    (raiz / JSON).write_text(json.dumps(dados, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def regra(raiz: Path = RAIZ) -> dict[str, Any]:
    """A parte do JSON escrita antes de rodar: o código, as entradas e o que é comparado."""
    numeros = json.loads((raiz / NUMEROS).read_text(encoding="utf-8"))
    todas = dict(folhas(numeros))
    secoes: dict[str, int] = {}
    for c in todas:
        secoes[str(c[0])] = secoes.get(str(c[0]), 0) + 1
    registro = manifesto_07_11(raiz)
    db = _manifesto_dados_brutos(raiz)
    ent = entradas(db, registro)
    lidos = {e["arquivo"] for e in ent}
    guardado = {r["sha256"] for r in db}
    return {
        "decisao": "2026-12-15",
        "commit": COMMIT,
        "numeros": NUMEROS,
        "folhas": len(todas),
        "secoes": secoes,
        "excluidas": [list(e) for e in EXCLUIDAS],
        "arquivos_registrados": len(arquivos_do_estudo_1_registrados(raiz)),
        "manifesto_07_11": {
            "copias": len(registro),
            "iguais_guardadas": sum(s in guardado for s in registro.values()),
            "iguais_lidas": sum(e["igual_a_07_11"] for e in ent),
            "iguais_nao_lidas": sorted(a for a, s in registro.items() if s in guardado and a not in lidos),
        },
        "entradas": ent,
        "resultado": None,
    }


def regra_da_emenda(dados: Mapping[str, Any], raiz: Path = RAIZ) -> dict[str, Any]:
    """A emenda de 15/12/2026, escrita antes da segunda execução: as palavras de Roberto e as versões do ENET."""
    primeira = dados.get("resultado") or {}
    if "parou" not in primeira:
        raise SystemExit("reprodução do estudo 1: a emenda só vale depois da parada da primeira execução no ENET")
    enet = enet_da_emenda(_manifesto_dados_brutos(raiz), primeira["parou"]["faltam"])
    por_data: dict[str, int] = {}
    for e in enet:
        data = e["caminho"].split("/")[1]
        por_data[data] = por_data.get(data, 0) + 1
    return {"decisao": DATA_DA_EMENDA, "palavras": PALAVRAS_DA_EMENDA, "manifesto_do_enet": MANIFESTO_DO_ENET,
            "enet_por_data": dict(sorted(por_data.items())), "enet": enet, "resultado": None}  # fmt: skip


def escreve_emenda(raiz: Path = RAIZ) -> None:
    dados = le(raiz)
    if "emenda" in dados:
        raise SystemExit("reprodução do estudo 1: a emenda já está escrita")
    dados["emenda"] = regra_da_emenda(dados, raiz)
    grava(dados, raiz)
    grava_documentos(raiz)


T: dict[str, dict[str, str]] = {
    "pt": {
        "titulo": "# Conferência de reprodução do estudo 1",
        "aviso": (
            "> Decisão de Roberto de 15/12/2026. Não é um experimento do laboratório: é uma conferência de "
            "reprodução. Roda sozinha, antes do BR-EXP-001, com comando e commit próprios, sem nada do módulo do "
            "BR-EXP-001. A regra abaixo foi escrita e enviada antes de rodar; o resultado entra na última seção. "
            "Gerado de `docs/auditoria/reproducao_estudo_1.json` por `python -m chiocca.reproducao_estudo_1 "
            "--documentos`."
        ),
        "por_que": "## Por quê",
        "por_que_1": (
            "O resultado empresa a empresa do estudo 1, de 07/11/2026 (`resultados/sinais_empresa_ano.csv`), nunca "
            "foi versionado nem teve SHA-256 registrado, e não está guardado em lugar nenhum. Das {copias} cópias do "
            "manifesto do estudo 1 (`data/manifesto_brutos.csv`), {iguais} estão no `dados-brutos` com os mesmos "
            "bytes, e as outras se perderam ([inventário](inventario-dados-brutos.md)). A conferência refaz o estudo "
            "1 com o que está guardado e confere se os números registrados saem iguais."
        ),
        "codigo": "## O código",
        "codigo_1": (
            "- O do commit `{commit}`, o da execução registrada em `docs/resultados_numeros.json` "
            "(`execucao.commit`), num checkout à parte (`git worktree`), sem nenhuma linha mudada. O código do "
            "estudo 1 é o mesmo na tag `estudo-1`, que depois disso só mudou documentos."
        ),
        "codigo_2": (
            "- Antes de rodar, o comando confere que o checkout está nesse commit e limpo, e que os {n} arquivos do "
            "estudo 1 registrados em `docs/estudo_2_codigo_congelado.json` (o código fora de `chiocca/v2/` e o CDI "
            "versionado) têm o SHA-256 registrado."
        ),
        "codigo_3": (
            "- Python 3.13, com as dependências do `requirements-lock.txt` (pandas e numpy nas versões do estudo)."
        ),
        "entradas": "## As entradas",
        "entradas_1": (
            "- {n} arquivos, a DFP e o FCA de {a0} a {a1} e o cadastro, copiados do `dados-brutos` com o SHA-256 "
            "conferido:"
        ),
        "entradas_iguais": "  - {n} com os mesmos bytes das cópias de 07/11/2026;",
        "entradas_trocas": (
            "  - {n} trocados pelas cópias de {data}, porque os de 07/11/2026 se perderam: {lista}. O cadastro de "
            "{data} tem os bytes registrados em 20/11/2026 no manifesto do estudo 2."
        ),
        "entradas_2": (
            "- As outras {n} cópias iguais às registradas não são lidas pelo código do estudo 1: o dicionário do "
            "cadastro, o FRE (baixado em 11/11/2026) e o IPE (baixado em 12/11/2026), os dois depois da execução."
        ),
        "entradas_3": (
            "- Nenhum arquivo de exercício de 2024 em diante entra na pasta, nem o FRE e o IPE. A montagem roda só "
            "de {a0} a {a1}."
        ),
        "entradas_4": (
            "- As versões da época que vêm do ENET são as que a montagem pedir na lista de pendências do próprio "
            "código, tiradas das cópias de 23/11/2026 e 24/11/2026 do `dados-brutos`, com o SHA-256 conferido. As "
            "cópias do ENET de 07/11/2026 nunca tiveram SHA-256 registrado. O código congelado não baixa nada; se "
            "faltar alguma versão, a conferência para antes dos sinais."
        ),
        "tabela": "| Arquivo | Cópia | SHA-256 | Igual à de 07/11/2026 |",
        "sim": "sim",
        "nao": "não",
        "passos": "## Os passos",
        "passos_1": "No checkout, pelo comando `python -m chiocca.reproducao_estudo_1 rodar PASTA`:",
        "passos_2": (
            "1. a montagem da base com a função congelada `montar_base.monta` e os exercícios de {a0} a {a1} "
            "(`range(2010, 2024)`), o mesmo que faz hoje o ponto de entrada `chiocca.montar_base_ate_2023`, que não "
            "existia no commit;"
        ),
        "passos_3": "2. as versões do ENET pedidas, copiadas do `dados-brutos`;",
        "passos_4": "3. a mesma montagem de novo, conferindo que nada ficou pendente;",
        "passos_5": (
            "4. `python -m chiocca.sinais_amostra`, `python -m chiocca.emenda5`, `python -m chiocca.americanas` e "
            "`python -m chiocca.relatorio_resultados`, que regera `docs/resultados_numeros.json` no checkout."
        ),
        "regra": "## O que é comparado e a regra",
        "regra_1": (
            "- Cada folha de `docs/resultados_numeros.json`: {n} folhas (números, sim e não, textos, valores vazios "
            "e listas vazias) em {s} seções. Entram os casos do gabarito e os acertos (`casos`, `acerto`, `alarmes`, "
            "`robustez`, `secundaria`, `emenda_1`, `emenda_3`, `observacao` e `previsoes`), a amostra, as marcas, as "
            "taxas, os sinais, a emenda 5, a Americanas e a ficha de exemplo."
        ),
        "regra_2": (
            "- A regra: cada folha tem de sair exatamente igual, com o mesmo tipo e o mesmo valor, sem tolerância "
            "nenhuma, e nenhuma folha pode faltar nem sobrar. `execucao.commit` tem de sair o commit acima, e "
            "`execucao.codigo_sem_alteracao_local`, verdadeiro."
        ),
        "regra_3": "- Só {n} folhas ficam fora, por serem a hora da execução e não um resultado: {lista}.",
        "regra_4": (
            "- Se tudo bater: este documento diz isso, e o resultado empresa a empresa regerado "
            "(`resultados/sinais_empresa_ano.csv`) vai para o repositório privado `chiocca-dados-privados`, nunca "
            "para um lugar público (ele tem alerta por companhia), com o SHA-256 registrado aqui e no inventário."
        ),
        "regra_5": (
            "- Se algum número não bater: a conferência para; os números que não bateram são relatados a Roberto "
            "(quais, quanto e por quê, se der para saber) e registrados como achado. O estudo 1 continua como foi "
            "registrado, e nada é substituído."
        ),
        "resultado": "## Resultado",
        "nao_rodou": "Ainda não rodou.",
    },
    "en": {
        "titulo": "# Study 1 reproduction check",
        "aviso": (
            "> Roberto's decision of 2026-12-15. This is not a lab experiment: it is a reproduction check. It runs "
            "on its own, before BR-EXP-001, with its own command and commit, using nothing from the BR-EXP-001 "
            "module. The rule below was written and sent before running; the result goes in the last section. "
            "Generated from `docs/auditoria/reproducao_estudo_1.json` by `python -m chiocca.reproducao_estudo_1 "
            "--documentos`."
        ),
        "por_que": "## Why",
        "por_que_1": (
            "Study 1's company-by-company result, of 2026-11-07 (`resultados/sinais_empresa_ano.csv`), was never "
            "versioned and never had its SHA-256 registered, and it is not kept anywhere. Of the {copias} copies in "
            "the study 1 manifest (`data/manifesto_brutos.csv`), {iguais} are in `dados-brutos` with the same bytes, "
            "and the others were lost ([inventory](raw-data-inventory.md)). The check redoes study 1 with what is "
            "kept and checks whether the registered numbers come out the same."
        ),
        "codigo": "## The code",
        "codigo_1": (
            "- The code of commit `{commit}`, the one of the run registered in `docs/resultados_numeros.json` "
            "(`execucao.commit`), in a separate checkout (`git worktree`), with no line changed. Study 1's code is "
            "the same at the `estudo-1` tag, which after that only changed documents."
        ),
        "codigo_2": (
            "- Before running, the command checks that the checkout is at that commit and clean, and that the {n} "
            "study 1 files registered in `docs/estudo_2_codigo_congelado.json` (the code outside `chiocca/v2/` and "
            "the versioned CDI) have the registered SHA-256."
        ),
        "codigo_3": (
            "- Python 3.13, with the dependencies in `requirements-lock.txt` (pandas and numpy at the study's "
            "versions)."
        ),
        "entradas": "## The inputs",
        "entradas_1": (
            "- {n} files, the DFP and the FCA from {a0} to {a1} and the company register, copied from `dados-brutos` "
            "with the SHA-256 checked:"
        ),
        "entradas_iguais": "  - {n} with the same bytes as the 2026-11-07 copies;",
        "entradas_trocas": (
            "  - {n} replaced by the {data} copies, because the 2026-11-07 ones were lost: {lista}. The {data} "
            "register has the bytes registered on 2026-11-20 in the study 2 manifest."
        ),
        "entradas_2": (
            "- The other {n} copies equal to the registered ones are not read by study 1's code: the register's data "
            "dictionary, the FRE (downloaded on 2026-11-11) and the IPE (downloaded on 2026-11-12), both after the "
            "run."
        ),
        "entradas_3": (
            "- No file of a fiscal year from 2024 on goes into the folder, nor the FRE or the IPE. The build runs "
            "only from {a0} to {a1}."
        ),
        "entradas_4": (
            "- The as-of versions that come from ENET are the ones the build asks for in the code's own pending "
            "list, taken from the 2026-11-23 and 2026-11-24 copies in `dados-brutos`, with the SHA-256 checked. The "
            "2026-11-07 ENET copies never had a SHA-256 registered. The frozen code downloads nothing; if a version "
            "is missing, the check stops before the signals."
        ),
        "tabela": "| File | Copy | SHA-256 | Same as 2026-11-07 |",
        "sim": "yes",
        "nao": "no",
        "passos": "## The steps",
        "passos_1": "In the checkout, through the command `python -m chiocca.reproducao_estudo_1 rodar PASTA`:",
        "passos_2": (
            "1. the base build with the frozen function `montar_base.monta` and the fiscal years from {a0} to {a1} "
            "(`range(2010, 2024)`), the same as the `chiocca.montar_base_ate_2023` entry point does today, which did "
            "not exist at the commit;"
        ),
        "passos_3": "2. the requested ENET versions, copied from `dados-brutos`;",
        "passos_4": "3. the same build again, checking that nothing is left pending;",
        "passos_5": (
            "4. `python -m chiocca.sinais_amostra`, `python -m chiocca.emenda5`, `python -m chiocca.americanas` and "
            "`python -m chiocca.relatorio_resultados`, which regenerates `docs/resultados_numeros.json` in the "
            "checkout."
        ),
        "regra": "## What is compared and the rule",
        "regra_1": (
            "- Every leaf of `docs/resultados_numeros.json`: {n} leaves (numbers, yes and no, texts, empty values "
            "and empty lists) in {s} sections. This includes the answer-key cases and the hits (`casos`, `acerto`, "
            "`alarmes`, `robustez`, `secundaria`, `emenda_1`, `emenda_3`, `observacao` and `previsoes`), the sample, "
            "the flags, the rates, the signals, amendment 5, Americanas and the example card."
        ),
        "regra_2": (
            "- The rule: every leaf must come out exactly the same, with the same type and the same value, with no "
            "tolerance at all, and no leaf may be missing or extra. `execucao.commit` must come out as the commit "
            "above, and `execucao.codigo_sem_alteracao_local` as true."
        ),
        "regra_3": "- Only {n} leaves are left out, because they are the time of the run and not a result: {lista}.",
        "regra_4": (
            "- If everything matches: this document says so, and the regenerated company-by-company result "
            "(`resultados/sinais_empresa_ano.csv`) goes to the private repository `chiocca-dados-privados`, never to "
            "a public place (it has alerts per company), with its SHA-256 registered here and in the inventory."
        ),
        "regra_5": (
            "- If any number does not match: the check stops; the numbers that did not match are reported to Roberto "
            "(which, by how much and why, if it can be known) and registered as a finding. Study 1 stays as it was "
            "registered, and nothing is replaced."
        ),
        "resultado": "## Result",
        "nao_rodou": "Not run yet.",
    },
}

NOMES = {
    "pt": {"dfp": "a DFP de {a}", "fca": "o FCA de {a}", "cad": "o cadastro"},
    "en": {"dfp": "the {a} DFP", "fca": "the {a} FCA", "cad": "the company register"},
}


def _n(x: int, lang: str) -> str:
    s = f"{x:,}"
    return s.replace(",", ".") if lang == "pt" else s


def _d(iso: str, lang: str) -> str:
    return f"{iso[8:10]}/{iso[5:7]}/{iso[:4]}" if lang == "pt" else iso


def _lista(itens: Sequence[str], lang: str) -> str:
    if len(itens) <= 1:
        return "".join(itens)
    e = " e " if lang == "pt" else " and "
    return ", ".join(itens[:-1]) + ("," if lang == "en" and len(itens) > 2 else "") + e + itens[-1]


def _nome(arquivo: str, lang: str) -> str:
    if arquivo.startswith("cad_"):
        return NOMES[lang]["cad"]
    tipo = "dfp" if arquivo.startswith("dfp_") else "fca"
    return NOMES[lang][tipo].format(a=arquivo.rsplit("_", 1)[1].split(".")[0])


def documento(dados: Mapping[str, Any], lang: str) -> str:
    t = T[lang]
    m = dados["manifesto_07_11"]
    ent = dados["entradas"]
    trocas = [e for e in ent if not e["igual_a_07_11"]]
    a0, a1 = str(PRIMEIRO), str(ULTIMO)
    linhas = [t["titulo"], "", t["aviso"], "", t["por_que"], "",
              t["por_que_1"].format(copias=m["copias"], iguais=m["iguais_guardadas"]), "",
              t["codigo"], "", t["codigo_1"].format(commit=dados["commit"]),
              t["codigo_2"].format(n=dados["arquivos_registrados"]), t["codigo_3"], "",
              t["entradas"], "", t["entradas_1"].format(n=len(ent), a0=a0, a1=a1),
              t["entradas_iguais"].format(n=m["iguais_lidas"]),
              t["entradas_trocas"].format(n=len(trocas), data=_d(DATA_DAS_TROCAS, lang),
                                          lista=_lista([_nome(e["arquivo"], lang) for e in trocas], lang)),
              t["entradas_2"].format(n=len(m["iguais_nao_lidas"])), t["entradas_3"].format(a0=a0, a1=a1),
              t["entradas_4"], "", t["tabela"], "|---|---|---|---|"]  # fmt: skip
    for e in ent:
        linhas.append(f"| `{e['arquivo']}` | `{e['caminho']}` | `{e['sha256'][:16]}` | "
                      f"{t['sim'] if e['igual_a_07_11'] else t['nao']} |")  # fmt: skip
    fora = ", ".join(f"`{'.'.join(e)}`" for e in dados["excluidas"])
    linhas += ["", t["passos"], "", t["passos_1"], "", t["passos_2"].format(a0=a0, a1=a1), t["passos_3"],
               t["passos_4"].format(a0=a0, a1=a1), t["passos_5"], "", t["regra"], "",
               t["regra_1"].format(n=_n(dados["folhas"], lang), s=len(dados["secoes"])), t["regra_2"],
               t["regra_3"].format(n=len(dados["excluidas"]), lista=fora), t["regra_4"], t["regra_5"], "",
               t["resultado"], ""]  # fmt: skip
    r = dados.get("resultado")
    if r is None:
        linhas.append(t["nao_rodou"])
    else:
        linhas += _resultado(r, lang)
    if "emenda" in dados:
        linhas += ["", *_emenda(dados, lang)]
    if "sem_nomes" in dados:
        linhas += ["", *_sem_nomes(dados["sem_nomes"], lang)]
    if "gabarito" in dados:
        linhas += ["", *_gabarito(dados["gabarito"], lang)]
    if "gabarito_trocas" in dados:
        linhas += ["", *_trocas(dados["gabarito_trocas"], lang)]
    if "gabarito_citacoes" in dados:
        linhas += ["", *_trocas(dados["gabarito_citacoes"], lang, CITACOES)]
    return "\n".join(linhas) + "\n"


def _sem_nomes(sn: Mapping[str, Any], lang: str) -> list[str]:
    t, comp = SN[lang], sn["comparacao"]
    out = [t["titulo"], "", t["texto"].format(cadeia=sn["cadeia"]), "",
           t["rodou"].format(data=_d(sn["inicio"][:10], lang), inicio=sn["inicio"], fim=sn["fim"],
                             n=sn["entradas_sem_nomes"])]  # fmt: skip
    if sn["bate"]:
        out.append(t["bate"].format(n=_n(comp["comparadas"], lang), sha=sn["saida_sha256"]))
    else:
        out.append(t["nao_bate"].format(d=len(comp["diferentes"]), n=_n(comp["comparadas"], lang),
                                        saida=t["sim"] if sn["saida_igual"] else t["nao"]))  # fmt: skip
    return out


def _gabarito(g: Mapping[str, Any], lang: str) -> list[str]:
    t, comp = GAB[lang], g["comparacao"]
    out = [t["titulo"], "", t["texto"].format(arquivo=g["arquivo"], linha=g["linha"]), "",
           t["sha"].format(antes=g["sha256_antes"], depois=g["sha256_depois"]),
           t["rodou"].format(data=_d(g["inicio"][:10], lang), inicio=g["inicio"], fim=g["fim"],
                             lido=t["sim"] if g["sha256_lido"] == g["sha256_depois"] else t["nao"])]  # fmt: skip
    if g["bate"]:
        out.append(t["bate"].format(n=_n(comp["comparadas"], lang), sha=g["saida_sha256"]))
    else:
        out.append(t["nao_bate"].format(d=len(comp["diferentes"]), n=_n(comp["comparadas"], lang),
                                        saida=t["sim"] if g["saida_igual"] else t["nao"]))  # fmt: skip
    return out


def _trocas(g: Mapping[str, Any], lang: str, textos: Mapping[str, Mapping[str, str]] | None = None) -> list[str]:
    t, comp = (textos or TROCAS)[lang], g["comparacao"]
    depois = g["arquivos"][g["lido_pelo_estudo_1"]]["sha256_depois"]
    out = [t["titulo"], "", t["texto"], "", t["leitores"], ""]
    for arquivo, a in g["arquivos"].items():
        linhas = sorted({linha for linha, _ in a["campos"]})
        out.append(t["sha"].format(arquivo=arquivo, antes=a["sha256_antes"], depois=a["sha256_depois"],
                                   n=len(a["campos"]), linhas=", ".join(map(str, linhas))))  # fmt: skip
    out.append(t["rodou"].format(data=_d(g["inicio"][:10], lang), inicio=g["inicio"], fim=g["fim"],
                                 lido=t["sim"] if g["sha256_lido"] == depois else t["nao"]))  # fmt: skip
    if g["bate"]:
        out.append(t["bate"].format(n=_n(comp["comparadas"], lang), sha=g["saida_sha256"]))
    else:
        out.append(t["nao_bate"].format(d=len(comp["diferentes"]), n=_n(comp["comparadas"], lang),
                                        saida=t["sim"] if g["saida_igual"] else t["nao"]))  # fmt: skip
    return out


TROCAS: dict[str, dict[str, str]] = {
    "pt": {
        "titulo": "## A segunda correção de privacidade do gabarito (BR-19)",
        "texto": (
            "Por exceção decidida por Roberto (item 1 da resposta ao relatório de 22/12/2026, à tarde), pela mesma "
            "regra de 21/12/2026, só mudaram, em `data/gabarito_casos.csv` e `data/gabarito_candidatos.csv`, os "
            "endereços com o nome de quem assina, que passaram a citar o processo pelo número e pela data (o endereço "
            "fica só no README do `chiocca-dados-privados`), e o nome de um diretor nas notas (PT e EN), que passou ao "
            "cargo que a própria nota cita. Nenhum outro campo nem caso mudou. É uma correção de privacidade, sem "
            "efeito em nenhum número. Nenhum registro de congelamento, pré-registro ou carimbo traz o SHA-256 do "
            "gabarito."
        ),
        "leitores": (
            "Quem lê as colunas que mudaram: `fonte_principal_url` só é lida por `chiocca/v2/demonstracao.py` (a fonte "
            "do caso na rota da demonstração e no `demo/indice.json` do site) e pelo servidor do teste de tela "
            "(`web/tests/tela/servidor.mjs`, só a linha `americanas`, que não mudou); `fonte_secundaria_url`, `notas` "
            "e `notas_en` não são lidas por nenhum código. O código do estudo 1 não lê nenhuma delas e só lê "
            "`data/gabarito_casos.csv`, da cópia do commit da execução; a checagem rodou uma vez com o gabarito do "
            "ramo posto nessa cópia antes de qualquer passo "
            "(`python -m chiocca.reproducao_estudo_1 conferir-trocas-do-gabarito PASTA`), com as entradas pela versão "
            "sem nomes."
        ),
        "sha": (
            "- `{arquivo}`: SHA-256 antes `{antes}` (o do merge do PR 25), depois `{depois}`; {n} campos mudaram, nas "
            "linhas {linhas}."
        ),
        "rodou": "- Rodou em {data}, de `{inicio}` a `{fim}`; o gabarito lido na cópia era o corrigido: {lido}.",
        "bate": (
            "- **Tudo bateu:** as {n} folhas comparadas de `docs/resultados_numeros.json` saíram iguais, e a saída "
            "empresa a empresa saiu com o mesmo SHA-256 (`{sha}`)."
        ),
        "nao_bate": (
            "- **Não bateu:** {d} das {n} folhas comparadas saíram diferentes; saída com o mesmo SHA-256: {saida}."
        ),
        "sim": "sim",
        "nao": "não",
    },
    "en": {
        "titulo": "## The second privacy correction of the ground truth (BR-19)",
        "texto": (
            "As an exception decided by Roberto (item 1 of the reply to the report of 2026-12-22, afternoon), under "
            "the same rule of 2026-12-21, the only changes in `data/gabarito_casos.csv` and "
            "`data/gabarito_candidatos.csv` were the addresses carrying the signer's name, which now cite the "
            "proceeding by number and date (the address is only in the README of `chiocca-dados-privados`), and a "
            "commissioner's name in the notes (PT and EN), which gave way to the role the note itself cites. No other "
            "field or case changed. It is a privacy correction, with no effect on any number. No freeze record, "
            "pre-registration or timestamp carries the SHA-256 of the ground truth."
        ),
        "leitores": (
            "Who reads the changed columns: `fonte_principal_url` is read only by `chiocca/v2/demonstracao.py` (the "
            "case source in the demonstration route and in the site's `demo/indice.json`) and by the screen-test "
            "server (`web/tests/tela/servidor.mjs`, only the `americanas` row, which did not change); "
            "`fonte_secundaria_url`, `notas` and `notas_en` are read by no code. The study 1 code reads none of them "
            "and reads only `data/gabarito_casos.csv`, from the copy of the run commit; the check ran once with the "
            "branch's ground truth placed in that copy before any step "
            "(`python -m chiocca.reproducao_estudo_1 conferir-trocas-do-gabarito PASTA`), with the inputs through the "
            "name-free versions."
        ),
        "sha": (
            "- `{arquivo}`: SHA-256 before `{antes}` (PR 25's merge), after `{depois}`; {n} fields changed, on lines "
            "{linhas}."
        ),
        "rodou": (
            "- Ran on {data}, from `{inicio}` to `{fim}`; the ground truth read in the copy was the corrected one: "
            "{lido}."
        ),
        "bate": (
            "- **Everything matched:** the {n} compared leaves of `docs/resultados_numeros.json` came out the same, "
            "and the company-by-company output came out with the same SHA-256 (`{sha}`)."
        ),
        "nao_bate": (
            "- **Did not match:** {d} of the {n} compared leaves came out different; output with the same SHA-256: "
            "{saida}."
        ),
        "sim": "yes",
        "nao": "no",
    },
}


GAB: dict[str, dict[str, str]] = {
    "pt": {
        "titulo": "## A correção de privacidade do gabarito (BR-19)",
        "texto": (
            "Por exceção decidida por Roberto (item 5 da resposta ao relatório de 21/12/2026, à noite), só as colunas "
            "`notas` e `notas_en` da linha {linha} de `{arquivo}` mudaram: os nomes de dois ex-diretores deram lugar "
            "ao cargo que a própria nota cita. Nenhum outro campo nem caso mudou, e nenhum código lê as colunas de "
            "notas. É uma correção de privacidade, sem efeito em nenhum número. O código do estudo 1 lê o gabarito da "
            "cópia do commit da execução; a checagem rodou uma vez com o gabarito corrigido posto nessa cópia antes de "
            "qualquer passo (`python -m chiocca.reproducao_estudo_1 conferir-gabarito PASTA`), com as entradas pela "
            "versão sem nomes."
        ),
        "sha": "- SHA-256 do gabarito: antes `{antes}` (o do commit da execução), depois `{depois}`.",
        "rodou": "- Rodou em {data}, de `{inicio}` a `{fim}`; o gabarito lido na cópia era o corrigido: {lido}.",
        "bate": (
            "- **Tudo bateu:** as {n} folhas comparadas de `docs/resultados_numeros.json` saíram iguais, e a saída "
            "empresa a empresa saiu com o mesmo SHA-256 (`{sha}`)."
        ),
        "nao_bate": (
            "- **Não bateu:** {d} das {n} folhas comparadas saíram diferentes; saída com o mesmo SHA-256: {saida}."
        ),
        "sim": "sim",
        "nao": "não",
    },
    "en": {
        "titulo": "## The privacy correction of the ground truth (BR-19)",
        "texto": (
            "As an exception decided by Roberto (item 5 of the reply to the report of 2026-12-21, evening), only the "
            "`notas` and `notas_en` columns of line {linha} of `{arquivo}` changed: the names of two former officers "
            "gave way to the role the note itself cites. No other field or case changed, and no code reads the note "
            "columns. It is a privacy correction, with no effect on any number. The study 1 code reads the ground "
            "truth from the copy of the run commit; the check ran once with the corrected ground truth placed in that "
            "copy before any step (`python -m chiocca.reproducao_estudo_1 conferir-gabarito PASTA`), with the inputs "
            "through the name-free versions."
        ),
        "sha": "- SHA-256 of the ground truth: before `{antes}` (the run commit's), after `{depois}`.",
        "rodou": (
            "- Ran on {data}, from `{inicio}` to `{fim}`; the ground truth read in the copy was the corrected one: "
            "{lido}."
        ),
        "bate": (
            "- **Everything matched:** the {n} compared leaves of `docs/resultados_numeros.json` came out the same, "
            "and the company-by-company output came out with the same SHA-256 (`{sha}`)."
        ),
        "nao_bate": (
            "- **Did not match:** {d} of the {n} compared leaves came out different; output with the same SHA-256: "
            "{saida}."
        ),
        "sim": "yes",
        "nao": "no",
    },
}


SN: dict[str, dict[str, str]] = {
    "pt": {
        "titulo": "## As versões sem nomes (BR-19, opção A)",
        "texto": (
            "Decisão de Roberto em resposta ao relatório de 21/12/2026, à noite: os originais das entradas têm dado "
            "de pessoa física e ficam só no `chiocca-dados-privados`; no `dados-brutos` fica a versão sem nomes de "
            "cada um, com as colunas de pessoa, de contato e de texto livre esvaziadas, no mesmo formato "
            "(`chiocca/sem_nomes.py`). A checagem mensal aceita a versão sem nomes pela cadeia de `{cadeia}` (o "
            "SHA-256 do original, o script e o SHA-256 da versão sem nomes). Antes de apagar qualquer original do "
            "`dados-brutos`, a checagem rodou uma vez com todas as entradas pela versão sem nomes "
            "(`python -m chiocca.reproducao_estudo_1 conferir-sem-nomes PASTA`), sem nenhuma outra mudança."
        ),
        "rodou": "- Rodou em {data}, de `{inicio}` a `{fim}`, com as {n} entradas pela versão sem nomes.",
        "bate": (
            "- **Tudo bateu:** as {n} folhas comparadas de `docs/resultados_numeros.json` saíram iguais, e a saída "
            "empresa a empresa saiu com o mesmo SHA-256 (`{sha}`). Nenhum número depende das colunas esvaziadas."
        ),
        "nao_bate": (
            "- **Não bateu:** {d} das {n} folhas comparadas saíram diferentes; saída com o mesmo SHA-256: {saida}. "
            "Nenhum original foi apagado."
        ),
        "sim": "sim",
        "nao": "não",
    },
    "en": {
        "titulo": "## The name-free versions (BR-19, option A)",
        "texto": (
            "Roberto's decision in reply to the report of 2026-12-21, evening: the originals of the inputs contain "
            "personal data and stay only in `chiocca-dados-privados`; `dados-brutos` keeps the name-free version of "
            "each one, with the personal, contact and free-text columns emptied, in the same format "
            "(`chiocca/sem_nomes.py`). The monthly check accepts the name-free version through the chain in "
            "`{cadeia}` (the SHA-256 of the original, the script and the SHA-256 of the name-free version). Before "
            "deleting any original from `dados-brutos`, the check ran once with every input through its name-free "
            "version (`python -m chiocca.reproducao_estudo_1 conferir-sem-nomes PASTA`), with no other change."
        ),
        "rodou": "- Ran on {data}, from `{inicio}` to `{fim}`, with the {n} inputs through the name-free version.",
        "bate": (
            "- **Everything matched:** the {n} compared leaves of `docs/resultados_numeros.json` came out the same, "
            "and the company-by-company output came out with the same SHA-256 (`{sha}`). No number depends on the "
            "emptied columns."
        ),
        "nao_bate": (
            "- **Did not match:** {d} of the {n} compared leaves came out different; output with the same SHA-256: "
            "{saida}. No original was deleted."
        ),
        "sim": "yes",
        "nao": "no",
    },
}


def _emenda(dados: Mapping[str, Any], lang: str) -> list[str]:
    t, em = E[lang], dados["emenda"]
    por = em["enet_por_data"]
    antes, novas = sum(n for d, n in por.items() if d in DATAS_DO_ENET), por.get(DATA_DA_EMENDA, 0)
    data = _d(em["decisao"], lang)
    out = [t["titulo"].format(data=data), "", t["aviso"], ""]
    out += [f"> - {frase}" for frase in em["palavras"][lang]]
    out += ["", t["item_3"].format(data=data), t["entradas"].format(n=len(dados["entradas"]), data=data),
            t["enet"].format(n=len(em["enet"]), antes=antes, novas=novas, data=data), t["regra"], "",
            t["resultado"], ""]  # fmt: skip
    r = em.get("resultado")
    return out + ([T[lang]["nao_rodou"]] if r is None else _resultado(r, lang))


E: dict[str, dict[str, str]] = {
    "pt": {
        "titulo": "## Emenda de {data} (decisão de Roberto), antes da segunda execução",
        "aviso": (
            "A primeira execução parou no ENET, como a regra manda. A emenda foi escrita e enviada num commit "
            "próprio, antes da segunda execução. Nas palavras de Roberto:"
        ),
        "item_3": (
            "- O item 3 é o da recuperação dos documentos citados, de {data}, que está no "
            "[inventário](inventario-dados-brutos.md)."
        ),
        "entradas": (
            "- Nenhuma cópia de 07/11/2026 foi recuperada na busca curta de {data} (o resultado está no "
            "[BR-18](registro-de-achados.md)): as entradas da DFP, do FCA e do cadastro são as {n} da tabela acima, "
            "as mesmas da primeira execução."
        ),
        "enet": (
            "- As {n} versões do ENET: as {antes} cópias de 23/11/2026 e 24/11/2026 e as {novas} que faltaram na "
            "primeira execução, baixadas em {data} por `python -m chiocca.enet_guardado` e guardadas no "
            "`dados-brutos` antes de rodar, com o SHA-256 em `data/enet_manifesto.csv`. O caminho e o SHA-256 de cada "
            "uma estão no JSON. A segunda execução só copia versões dessa lista; se a montagem pedir outra, a "
            "conferência para de novo antes dos sinais."
        ),
        "regra": (
            "- A regra é a mesma da primeira execução: cada folha de `docs/resultados_numeros.json`, inclusive os "
            "acertos, tem de sair exatamente igual. Se algum número diferir, a conferência para, o que diferiu é "
            "relatado a Roberto (qual, quanto e por quê), e o estudo 1 continua como foi registrado."
        ),
        "resultado": "## Resultado da segunda execução",
    },
    "en": {
        "titulo": "## Amendment of {data} (Roberto's decision), before the second run",
        "aviso": (
            "The first run stopped at ENET, as the rule requires. The amendment was written and sent in its own "
            "commit, before the second run. In Roberto's words (translated; the dates are day/month, as in the "
            "original):"
        ),
        "item_3": (
            "- Item 3 is the recovery of the cited documents, of {data}, which is in the "
            "[inventory](raw-data-inventory.md)."
        ),
        "entradas": (
            "- No copy of 2026-11-07 was recovered in the short search of {data} (the result is in "
            "[BR-18](findings-register.md)): the DFP, FCA and company register inputs are the {n} in the table "
            "above, the same as in the first run."
        ),
        "enet": (
            "- The {n} ENET versions: the {antes} copies of 2026-11-23 and 2026-11-24 and the {novas} that were "
            "missing in the first run, downloaded on {data} by `python -m chiocca.enet_guardado` and kept in "
            "`dados-brutos` before running, with the SHA-256 in `data/enet_manifesto.csv`. The path and SHA-256 of "
            "each one are in the JSON. The second run only copies versions from this list; if the build asks for "
            "another, the check stops again before the signals."
        ),
        "regra": (
            "- The rule is the same as in the first run: every leaf of `docs/resultados_numeros.json`, including the "
            "hits, must come out exactly the same. If any number differs, the check stops, what differed is "
            "reported to Roberto (which, by how much and why), and study 1 stays as it was registered."
        ),
        "resultado": "## Result of the second run",
    },
}


def _resultado(r: Mapping[str, Any], lang: str) -> list[str]:
    t = R[lang]
    out = [t["rodou"].format(data=_d(r["inicio_utc"][:10], lang), inicio=r["inicio_utc"], fim=r["fim_utc"]),
           t["checkout"].format(n=r["arquivos_registrados_conferidos"])]  # fmt: skip
    if "parou" in r:
        p = r["parou"]
        return out + [t["parou"].format(pedidas=p["pedidas"], guardadas=p["guardadas"], faltam=len(p["faltam"]))]
    c = r["comparacao"]
    out.append(t["enet"].format(n=len(r["enet"])))
    if r["bate"]:
        out.append(t["bate"].format(n=_n(c["comparadas"], lang)))
        s = r["saida"]
        g = s.get("guardada_em")
        if g:
            out.append(t["guardada"].format(linhas=_n(s["linhas"], lang), bytes=_n(s["bytes"], lang), sha=s["sha256"],
                                            caminho=g["caminho"], commit=g["commit"]))  # fmt: skip
        else:
            out.append(t["nao_guardada"].format(sha=s["sha256"]))
    else:
        out.append(t["nao_bate"].format(d=_n(len(c["diferentes"]), lang), n=_n(c["comparadas"], lang)))
        out += ["", t["tabela"], "|---|---|---|"]
        for d in c["diferentes"]:
            reg, nov = json.dumps(d["registrado"], ensure_ascii=False), json.dumps(d["regerado"], ensure_ascii=False)
            out.append(f"| `{'.'.join(d['caminho'])}` | `{reg}` | `{nov}` |")
    return out


R: dict[str, dict[str, str]] = {
    "pt": {
        "rodou": "- Rodou em {data}, de `{inicio}` a `{fim}`.",
        "checkout": (
            "- O checkout estava no commit e limpo, o Python importou o código dele, e os {n} arquivos registrados "
            "tinham o SHA-256 registrado."
        ),
        "enet": (
            "- A montagem pediu {n} versões do ENET; todas estavam no `dados-brutos` e foram copiadas com o SHA-256 "
            "conferido (a lista está no JSON). Depois da segunda montagem, nada ficou pendente."
        ),
        "bate": (
            "- **Bateu em tudo:** as {n} folhas comparadas de `docs/resultados_numeros.json` saíram iguais, com o "
            "mesmo tipo e o mesmo valor, inclusive os acertos com o gabarito do estudo 1."
        ),
        "guardada": (
            "- O resultado empresa a empresa regerado (`resultados/sinais_empresa_ano.csv`, {linhas} linhas, {bytes} "
            "bytes, SHA-256 `{sha}`) está guardado no repositório privado `chiocca-dados-privados`, em `{caminho}`, "
            "no commit `{commit}`."
        ),
        "nao_guardada": (
            "- O resultado empresa a empresa regerado (SHA-256 `{sha}`) ainda não está guardado no repositório "
            "privado."
        ),
        "nao_bate": (
            "- **Não bateu:** {d} das {n} folhas comparadas saíram diferentes. O estudo 1 continua como foi "
            "registrado, e nada foi substituído."
        ),
        "tabela": "| Folha | Registrado | Regerado |",
        "parou": (
            "- **Parou antes dos sinais, como a regra manda:** a montagem pediu {pedidas} versões do ENET; {guardadas} "
            "estavam no `dados-brutos` e {faltam} não estavam. Nenhuma versão foi copiada, nenhum sinal foi calculado "
            "e nenhum número foi comparado. A lista das {faltam} versões que faltam está no JSON. O estudo 1 continua "
            "como foi registrado, e nada foi substituído."
        ),
    },
    "en": {
        "rodou": "- Ran on {data}, from `{inicio}` to `{fim}`.",
        "checkout": (
            "- The checkout was at the commit and clean, Python imported its code, and the {n} registered files had "
            "the registered SHA-256."
        ),
        "enet": (
            "- The build asked for {n} ENET versions; all of them were in `dados-brutos` and were copied with the "
            "SHA-256 checked (the list is in the JSON). After the second build, nothing was left pending."
        ),
        "bate": (
            "- **Everything matched:** the {n} compared leaves of `docs/resultados_numeros.json` came out the same, "
            "with the same type and the same value, including the hits against study 1's answer key."
        ),
        "guardada": (
            "- The regenerated company-by-company result (`resultados/sinais_empresa_ano.csv`, {linhas} rows, "
            "{bytes} bytes, SHA-256 `{sha}`) is kept in the private repository `chiocca-dados-privados`, at "
            "`{caminho}`, in commit `{commit}`."
        ),
        "nao_guardada": (
            "- The regenerated company-by-company result (SHA-256 `{sha}`) is not yet kept in the private repository."
        ),
        "nao_bate": (
            "- **Did not match:** {d} of the {n} compared leaves came out different. Study 1 stays as it was "
            "registered, and nothing was replaced."
        ),
        "tabela": "| Leaf | Registered | Regenerated |",
        "parou": (
            "- **Stopped before the signals, as the rule requires:** the build asked for {pedidas} ENET versions; "
            "{guardadas} were in `dados-brutos` and {faltam} were not. No version was copied, no signal was computed "
            "and no number was compared. The list of the {faltam} missing versions is in the JSON. Study 1 stays as "
            "it was registered, and nothing was replaced."
        ),
    },
}


def grava_documentos(raiz: Path = RAIZ) -> None:
    dados = le(raiz)
    for lang, caminho in DOCUMENTOS.items():
        (raiz / caminho).write_text(documento(dados, lang), encoding="utf-8")


# A terceira correção, a citação pública: o resto dos textos é o da segunda.
CITACOES: dict[str, dict[str, str]] = {
    "pt": {
        **TROCAS["pt"],
        "titulo": "## A terceira correção do gabarito: a citação pública (BR-19)",
        "texto": (
            "Por exceção decidida por Roberto (item 2 da resposta ao relatório de 22/12/2026, à noite), pela mesma "
            "exceção mecânica de 21/12/2026, só mudou, em `data/gabarito_casos.csv` e `data/gabarito_candidatos.csv`, "
            "a fonte principal dos dois casos cuja fonte o site mostra como citação (`fibam` e `jb_duarte`): a "
            "citação passou a trazer só o processo pelo número e a data do julgamento, sem o tipo do documento e sem "
            "a nota interna sobre o endereço, que fica nos documentos do BR-19. Nenhum outro campo nem caso mudou; as "
            "fontes secundárias trocadas em 22/12/2026 ficaram como estavam. É uma correção de texto, sem efeito em "
            "nenhum número. Nenhum registro de congelamento, pré-registro ou carimbo traz o SHA-256 do gabarito."
        ),
        "leitores": (
            "Quem lê a coluna que mudou: `fonte_principal_url` só é lida por `chiocca/v2/demonstracao.py` (a fonte do "
            "caso no `demo/indice.json` do site, também pela rota das fontes citadas do gh-pages) e pelo servidor do "
            "teste de tela (`web/tests/tela/servidor.mjs`, só a linha `americanas`, que não mudou). O código do "
            "estudo 1 não a lê e só lê `data/gabarito_casos.csv`, da cópia do commit da execução; a checagem rodou "
            "uma vez com o gabarito do ramo posto nessa cópia antes do envio "
            "(`python -m chiocca.reproducao_estudo_1 conferir-citacoes-do-gabarito PASTA`), com as entradas pela "
            "versão sem nomes."
        ),
        "sha": (
            "- `{arquivo}`: SHA-256 antes `{antes}` (o da segunda correção, commit 4944ba0), depois `{depois}`; {n} "
            "campos mudaram, nas linhas {linhas}."
        ),
    },
    "en": {
        **TROCAS["en"],
        "titulo": "## The third correction of the ground truth: the public citation (BR-19)",
        "texto": (
            "As an exception decided by Roberto (item 2 of the reply to the report of 2026-12-22, evening), under the "
            "same mechanical exception of 2026-12-21, the only change in `data/gabarito_casos.csv` and "
            "`data/gabarito_candidatos.csv` was the main source of the two cases whose source the site shows as a "
            "citation (`fibam` and `jb_duarte`): the citation now carries only the proceeding by number and the date "
            "of the judgment, without the document type and without the internal note about the address, which stays "
            "in the BR-19 documents. No other field or case changed; the secondary sources swapped on 2026-12-22 "
            "stayed as they were. It is a text correction, with no effect on any number. No freeze record, "
            "pre-registration or timestamp carries the SHA-256 of the ground truth."
        ),
        "leitores": (
            "Who reads the changed column: `fonte_principal_url` is read only by `chiocca/v2/demonstracao.py` (the "
            "case source in the site's `demo/indice.json`, also through the gh-pages cited-sources route) and by the "
            "screen-test server (`web/tests/tela/servidor.mjs`, only the `americanas` row, which did not change). The "
            "study 1 code does not read it and reads only `data/gabarito_casos.csv`, from the copy of the run commit; "
            "the check ran once with the branch's ground truth placed in that copy before sending "
            "(`python -m chiocca.reproducao_estudo_1 conferir-citacoes-do-gabarito PASTA`), with the inputs through "
            "the name-free versions."
        ),
        "sha": (
            "- `{arquivo}`: SHA-256 before `{antes}` (the second correction's, commit 4944ba0), after `{depois}`; {n} "
            "fields changed, on lines {linhas}."
        ),
    },
}


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="python -m chiocca.reproducao_estudo_1")
    p.add_argument("--documentos", action="store_true", help="regera os documentos PT e EN a partir do JSON")
    sub = p.add_subparsers(dest="comando")
    r = sub.add_parser("rodar", help="refaz o estudo 1 numa pasta nova e compara com o registrado")
    r.add_argument("pasta", type=Path)
    sub.add_parser("emenda", help="escreve a emenda de 15/12/2026 no JSON, antes da segunda execução")
    c = sub.add_parser("conferir", help="a checagem mensal: refaz numa pasta nova e compara, sem gravar nada")
    c.add_argument("pasta", type=Path)
    s = sub.add_parser("conferir-sem-nomes", help="a checagem com as versões sem nomes, gravada uma vez no JSON")
    s.add_argument("pasta", type=Path)
    g = sub.add_parser("conferir-gabarito", help="a checagem com o gabarito corrigido (BR-19), gravada uma vez no JSON")
    g.add_argument("pasta", type=Path)
    tg = sub.add_parser(
        "conferir-trocas-do-gabarito", help="a checagem com a segunda correção do gabarito (BR-19), gravada uma vez"
    )
    tg.add_argument("pasta", type=Path)
    cg = sub.add_parser(
        "conferir-citacoes-do-gabarito", help="a checagem com a terceira correção do gabarito (BR-19), gravada uma vez"
    )
    cg.add_argument("pasta", type=Path)
    a = p.parse_args(argv)
    if a.comando == "conferir-citacoes-do-gabarito":
        texto, ok = conferir_citacoes_do_gabarito(a.pasta.resolve())
        print(texto)
        return 0 if ok else 1
    if a.comando == "conferir-trocas-do-gabarito":
        texto, ok = conferir_trocas_do_gabarito(a.pasta.resolve())
        print(texto)
        return 0 if ok else 1
    if a.comando == "conferir-gabarito":
        texto, ok = conferir_gabarito(a.pasta.resolve())
        print(texto)
        return 0 if ok else 1
    if a.comando == "conferir-sem-nomes":
        texto, ok = conferir_sem_nomes(a.pasta.resolve())
        print(texto)
        return 0 if ok else 1
    if a.comando == "rodar":
        return rodar(a.pasta.resolve())
    if a.comando == "conferir":
        texto, ok = conferir(a.pasta.resolve())
        print(texto)
        return 0 if ok else 1
    if a.comando == "emenda":
        escreve_emenda()
        return 0
    if a.documentos:
        grava_documentos()
        return 0
    p.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
