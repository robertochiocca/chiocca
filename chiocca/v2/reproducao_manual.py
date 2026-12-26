"""Reprodução manual dos estudos brasileiros (achado BR-03 da auditoria; decisões de Roberto de 30/11/2026).

Roda só pelo workflow `.github/workflows/reproducao-manual.yml`, acionado à mão (`workflow_dispatch`), nunca no CI
automático. Os limites, conferidos por `tests/test_v2_reproducao_manual.py`:

- **Quem decide o que entra é o lacre do produto (`chiocca/v2/lacre.py`), não uma lista nova.** O pedido continua sendo
  o último exercício 2023 (`guarda`). Os documentos por exercício (DFP e FCA) vão até `ULTIMO_EXERCICIO_LIBERADO`
  (2023); os documentos por entrega (índice do IPE e FRE), até o ano de `DATA_REFERENCIA_MAXIMA` (2024), como o
  produto e o registro do leitor já usaram (segunda execução: o índice do IPE de 2024 e o FRE de 2024 liberados).
- **Continua barrado, e o job falha se aparecer** (`guarda-arquivos`): DFP ou ITR de exercício de 2024 em diante, FCA
  de 2024 em diante, qualquer arquivo de 2025 em diante, conteúdo do IPE entregue depois de 31/12/2024, exercício de
  2024 em diante na base ou nos sinais, e investigação da demonstração fora do lacre. O FRE dos dados abertos só tem a
  última versão de cada formulário; as versões recebidas depois de 31/12/2024 ficam no arquivo, o produto não as usa
  (`leitor/formulario.py` recusa versão recebida depois da data de referência), e o log mostra quantas são.
- **Repositório público.** O job não guarda artefato. A saída de cada passo vai para um arquivo do runner, que não é
  publicado; o log só traz "ok" ou o código de saída, contagens agregadas (por exercício e situação, nunca por
  companhia), os nomes das seções dos exemplos que diferem (sem valores) e o resultado dos testes, sem traceback.
- **O que roda:** a base pelo ponto de entrada de 2010 a 2023, as versões da época do ENET (só consolidado), os sinais
  do estudo 1, o armazém, a busca do que a data máxima do produto precisa, a demonstração pública do gh-pages (para a
  lista do leitor e os testes da demonstração), os documentos do leitor, o diagnóstico dos exemplos e os testes.
- **Sempre os mesmos bytes (decisão de Roberto de 21/12/2026, BR-03 e BR-18).** O job não baixa os dados abertos da
  CVM do dia: copia as cópias guardadas no branch `dados-brutos` (`copiar`), escolhidas pela regra da conferência de
  reprodução do estudo 1 (a cópia com os bytes de 07/11/2026, se houver; senão, a de 23/11/2026), com o SHA-256 de
  cada uma conferido com o manifesto do branch; se faltar alguma ou alguma não bater, nada é copiado e o passo diz
  quais. As tabelas do ENET também vêm do `dados-brutos` (mudança c do mapa dos arquivos). Os documentos do leitor
  (PDF das notas e texto do relatório do auditor) não podem ir para o Git público e nenhum workflow lê o repositório
  privado: o job os baixa do ENET e confere cada um (`conferir-leitor`) com o SHA-256 da lista do inventário
  (`documentos_do_leitor` em `docs/auditoria/inventario_dados_brutos.json`, decisão de Roberto de 21/12/2026: os
  documentos baixados de novo em 21/12/2026 com os bytes de 11/11/2026, guardados no `chiocca-dados-privados` e no
  `dados-brutos`); se algum não bater ou não estiver na lista, o passo falha e diz qual (número do documento e tipo).
- **Cada documento do leitor por uma conexão só (decisão de Roberto de 25/12/2026).** O site da CVM recusa parte das
  conexões na hora, e na 6ª execução (25/12/2026) 47 dos 192 arquivos não vieram. `baixar_leitor` pede cada um como as
  100 notas explicativas do mesmo dia foram pedidas (`enet_guardado.uma_conexao_por_sessao`): uma conexão só, pausa
  entre um e outro, e o que for recusado volta no fim da lista, até `VOLTAS` passadas. O leitor registrado
  (`chiocca.v2.leitor.enet_documentos`: o que ele pede, lê e confere) não muda. O log diz o motivo de cada falha.
- **Sem dado de pessoa no Actions (BR-19, opção A, decisão de Roberto em resposta ao relatório de 21/12/2026, à
  noite).** O `dados-brutos` só tem a versão sem nomes da DFP, do FCA e do cadastro (as colunas de pessoa, de contato e
  de texto livre esvaziadas, `chiocca/sem_nomes.py`); os originais, o FRE e o IPE ficam só no `chiocca-dados-privados`.
  No Actions, `copiar` usa a versão sem nomes, pela cadeia do inventário (o SHA-256 do original, o script e o SHA-256
  da versão sem nomes), e deixa o FRE e o IPE de fora. As partes que leem o parecer (`TXT_PARECER_DECL`), o auditor
  do FCA, o assunto do IPE ou o FRE (o diagnóstico dos exemplos e os testes que comparam a demonstração e os exemplos
  com a API) só rodam no ambiente do agente, com `copiar <cópia> --privados <clone do privado>`, que copia os
  originais do privado com o SHA-256 conferido. Sem eles, `copiar` grava a marca `MARCA_SEM_NOMES` na pasta dos
  brutos, o diagnóstico diz que só roda no ambiente do agente e os testes que dependem deles são pulados.
- **Dados do dia (modo à parte).** `dados-do-dia` só baixa os arquivos do dia da CVM (os mesmos de `urls()`, pelo
  lacre), calcula o SHA-256 em memória e diz quais mudaram em relação às cópias guardadas; não grava os arquivos nem
  calcula nada com eles.
- **BR-12:** a contagem fica em `chiocca/v2/motor_v2_br12.py`; na primeira execução (30/11/2026) deu zero.

Uso (no workflow):
  python -m chiocca.v2.reproducao_manual guarda 2023
  python -m chiocca.v2.reproducao_manual copiar <cópia do branch dados-brutos> [--privados <clone do privado>]
  python -m chiocca.v2.reproducao_manual conferir
  python -m chiocca.v2.reproducao_manual passo montar|enet|sinais|armazem|buscar_enet|leitor
  python -m chiocca.v2.reproducao_manual baixar-leitor   (o passo `leitor`)
  python -m chiocca.v2.reproducao_manual conferir-leitor
  python -m chiocca.v2.reproducao_manual dados-do-dia <cópia do branch dados-brutos>   (o modo à parte)
  python -m chiocca.v2.reproducao_manual demonstracao <pasta demo/ do gh-pages>
  python -m chiocca.v2.reproducao_manual diagnostico-exemplos   (os exemplos e a amostra da demonstração)
  python -m chiocca.v2.reproducao_manual guarda-arquivos
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile
from collections import Counter
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any

import pandas as pd

from chiocca import base, dados, enet_guardado, sem_nomes
from chiocca.reproducao_estudo_1 import DATA_DAS_TROCAS, cadeia_sem_nomes
from chiocca.v2.lacre import DATA_REFERENCIA_MAXIMA, ULTIMO_EXERCICIO_LIBERADO

PRIMEIRO, ULTIMO = 2010, ULTIMO_EXERCICIO_LIBERADO
EXERCICIOS = range(PRIMEIRO, ULTIMO + 1)
ULTIMO_ANO_DE_ENTREGA = DATA_REFERENCIA_MAXIMA.year
# O último ano de arquivo de cada documento, pelo lacre: por exercício (DFP, ITR e FCA) ou por entrega (IPE e FRE).
LIMITE_DO_ANO = {"dfp": ULTIMO, "itr": ULTIMO, "fca": ULTIMO, "fre": ULTIMO_ANO_DE_ENTREGA,
                 "ipe": ULTIMO_ANO_DE_ENTREGA}  # fmt: skip
BAIXADOS = ("dfp", "fca", "fre", "ipe")
ANO_NO_NOME = re.compile(r"_(\d{4})\.(?:zip|csv)$")
DOC_NO_NOME = re.compile(r"^(dfp|itr|fca|fre|ipe)_cia_aberta_(\d{4})\.zip$")
INVESTIGACAO = re.compile(r"investigacoes/[^/]+/(\d{4})/(\d{4}-\d{2}-\d{2})/")
SINAIS = base.RAIZ / "resultados" / "sinais_empresa_ano.csv"
EMPRESA_ANO = base.RAIZ / "data" / "base" / "empresa_ano.csv"
PENDENTES = base.RAIZ / "data" / "cache" / "enet" / "pendentes.txt"
DEMO = base.RAIZ / "web" / "public" / "demo"
LOGS = Path(os.environ.get("CHIOCCA_LOGS", Path(tempfile.gettempdir()) / "chiocca-reproducao"))
# As tabelas do ENET vêm das cópias guardadas no `dados-brutos` (mudança c do mapa dos arquivos): o job não tem
# permissão de escrita para guardar o que baixasse, e por isso não baixa tabela do ENET; se faltar alguma, o passo falha
# e conta as que faltam, que são baixadas e guardadas fora do job (python -m chiocca.enet_guardado) antes de rodar de
# novo.
DADOS_BRUTOS_DO_JOB = "dados-brutos"  # cópia só de leitura do branch, feita pelo workflow
TIPOS_DO_LEITOR = ("notas", "relatorio")  # o PDF das notas explicativas e o texto do relatório do auditor
PASSOS: dict[str, list[str]] = {
    "montar": ["-m", "chiocca.montar_base_ate_2023"],
    "enet": ["-m", "chiocca.enet_guardado", "tabelas", "data/cache/enet/pendentes.txt", "--dados-brutos",
             DADOS_BRUTOS_DO_JOB, "--cache", "data/cache/enet", "--so-guardadas"],  # fmt: skip
    "sinais": ["-m", "chiocca.sinais_amostra"],
    "armazem": ["-m", "chiocca.v2.armazem"],
    "buscar_enet": ["-m", "chiocca.v2.buscar_enet", DATA_REFERENCIA_MAXIMA.isoformat(), *(str(a) for a in EXERCICIOS),
                    "--dados-brutos", DADOS_BRUTOS_DO_JOB, "--so-guardadas"],  # fmt: skip
    "leitor": ["-m", "chiocca.v2.reproducao_manual", "baixar-leitor"],
}
FALHAS_DO_LEITOR = "falhas.txt"  # na pasta do cache: número, tipo e motivo de cada documento do leitor que não veio
LIMITE_DO_LEITOR = 4 * 3600.0  # segundos: o job tem 6 horas, e os testes ainda rodam depois deste passo
MAIOR_MOTIVO = 160


def guarda(ultimo: str) -> None:
    """O pedido do workflow: só o último exercício 2023 (a base é sempre de 2010 a 2023)."""
    if ultimo.strip() != str(ULTIMO):
        raise SystemExit(f"o job só reproduz os exercícios de {PRIMEIRO} a {ULTIMO}: pedido {ultimo!r} recusado")


def urls() -> list[str]:
    """Os arquivos da CVM: DFP e FCA de 2010 a 2023, índice do IPE e FRE de 2010 a 2024 (pelo lacre), o cadastro e os
    dicionários."""
    b = dados.BASE
    fixos = [f"{b}/DOC/DFP/META/meta_dfp_cia_aberta_txt.zip", f"{b}/DOC/FCA/META/fca_cia_aberta.zip",
             f"{b}/CAD/DADOS/cad_cia_aberta.csv", f"{b}/CAD/META/meta_cad_cia_aberta.txt"]  # fmt: skip
    por_ano = [f"{b}/DOC/{doc.upper()}/DADOS/{doc}_cia_aberta_{a}.zip" for doc in BAIXADOS
               for a in range(PRIMEIRO, LIMITE_DO_ANO[doc] + 1)]  # fmt: skip
    lista = fixos + por_ano
    for u in lista:
        m = DOC_NO_NOME.match(u.rsplit("/", 1)[1])
        if m and not PRIMEIRO <= int(m.group(2)) <= LIMITE_DO_ANO[m.group(1)]:
            raise SystemExit(f"arquivo fora do lacre: {u}")
    return lista


def nomes() -> list[str]:
    """Os nomes dos arquivos de `urls()`, na mesma ordem."""
    return [u.rsplit("/", 1)[1] for u in urls()]


def _linhas(caminho: Path) -> list[dict[str, str]]:
    with caminho.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def copias_escolhidas(
    linhas: Sequence[Mapping[str, str]], registro: Mapping[str, str]
) -> tuple[list[dict[str, Any]], list[str]]:
    """A cópia guardada de cada arquivo de `urls()` no `dados-brutos`, pela regra da conferência de reprodução do estudo
    1 (`chiocca.reproducao_estudo_1.entradas`): a de bytes iguais aos de 07/11/2026 (`registro`), se houver; senão, a
    de 23/11/2026. Devolve (escolhidas, nomes sem cópia guardada)."""
    escolhidas, faltam = [], []
    for nome in nomes():
        copias = sorted((r for r in linhas if r["arquivo"] == nome and r["caminho"] and "/enet/" not in r["caminho"]),
                        key=lambda r: r["caminho"])  # fmt: skip
        antigo = registro.get(nome)
        iguais = [r for r in copias if antigo is not None and r["sha256"] == antigo]
        trocas = [r for r in copias if r["caminho"] == f"brutos/{DATA_DAS_TROCAS}/{nome}"]
        e = iguais[0] if iguais else (trocas[0] if trocas else None)
        if e is None:
            faltam.append(nome)
            continue
        escolhidas.append({"arquivo": nome, "caminho": e["caminho"], "sha256": e["sha256"],
                           "igual_a_07_11": bool(iguais)})  # fmt: skip
    return escolhidas, faltam


MARCA_SEM_NOMES = "versoes_sem_nomes.json"  # na pasta dos brutos, quando o job roda sem os originais (BR-19)


def sem_os_originais(pasta: Path | None = None) -> bool:
    """Os brutos vieram das versões sem nomes, sem o FRE e o IPE (o Actions): o que lê o parecer, o auditor, o assunto
    do IPE ou o FRE só roda no ambiente do agente."""
    return ((pasta or dados.BRUTOS) / MARCA_SEM_NOMES).exists()


def origens(
    escolhidas: Sequence[Mapping[str, Any]],
    dados_brutos: Path,
    cadeia: Mapping[str, Mapping[str, Any]],
    privados: Path | None,
) -> tuple[list[dict[str, Any]], list[str]]:
    """De onde vem cada cópia escolhida: o original do privado, com `privados` (o ambiente do agente), para todo
    arquivo com dado de pessoa; senão, a versão sem nomes pela cadeia; senão, a cópia do `dados-brutos` se o arquivo
    não tem dado de pessoa. O FRE e o IPE, sem `privados`, ficam de fora (devolvidos à parte)."""
    out, fora = [], []
    for e in escolhidas:
        elo = cadeia.get(e["sha256"])
        if privados is not None and sem_nomes.com_pessoa(e["caminho"]):
            origem, sha, de = privados / sem_nomes.no_privado(e["caminho"]), e["sha256"], "privado"
        elif elo is not None:
            origem, sha, de = dados_brutos / elo["caminho"], elo["sha256"], "sem_nomes"
        elif sem_nomes.com_pessoa(e["caminho"]):
            fora.append(e["arquivo"])
            continue
        else:
            origem, sha, de = dados_brutos / e["caminho"], e["sha256"], "dados_brutos"
        out.append({**e, "origem": origem, "sha256_da_origem": sha, "de": de})
    return out, fora


def copiar(
    dados_brutos: Path,
    pasta: Path = dados.BRUTOS,
    registro: Path = dados.MANIFESTO,
    privados: Path | None = None,
    cadeia: Mapping[str, Mapping[str, Any]] | None = None,
) -> dict[str, int]:
    """Copia para os brutos as cópias guardadas (a do branch `dados-brutos` feita pelo workflow e, no ambiente do
    agente, o clone do privado), sem baixar nada, depois de conferir o SHA-256 de todas; se faltar alguma ou alguma
    não bater, nada é copiado e o passo diz quais. Sem `privados`, a DFP, o FCA e o cadastro vêm da versão sem nomes e
    o FRE e o IPE ficam de fora, com a marca `MARCA_SEM_NOMES` na pasta."""
    escolhidas, faltam = copias_escolhidas(_linhas(dados_brutos / "manifesto.csv"),
                                           {x["arquivo"]: x["sha256"] for x in _linhas(registro)})  # fmt: skip
    cadeia = cadeia_sem_nomes() if cadeia is None else cadeia
    copias, fora = origens(escolhidas, dados_brutos, cadeia, privados)
    problemas = [f"{n}: sem cópia guardada no dados-brutos" for n in faltam]
    for e in copias:
        if not e["origem"].is_file():
            problemas.append(f"{e['arquivo']}: {e['origem'].name} não está na cópia ({e['de']})")
        elif dados.sha256(e["origem"]) != e["sha256_da_origem"]:
            problemas.append(f"{e['arquivo']}: a cópia ({e['de']}) não confere com o SHA-256 guardado")
    if problemas:
        raise SystemExit("cópias guardadas: nada foi copiado\n" + "\n".join(problemas))
    pasta.mkdir(parents=True, exist_ok=True)
    total = 0
    for e in copias:
        shutil.copyfile(e["origem"], pasta / e["arquivo"])
        total += (pasta / e["arquivo"]).stat().st_size
    n_sem_nomes = sum(e["de"] == "sem_nomes" for e in copias)
    marca = pasta / MARCA_SEM_NOMES
    if n_sem_nomes or fora:
        marca.write_text(json.dumps({"sem_nomes": sorted(e["arquivo"] for e in copias if e["de"] == "sem_nomes"),
                                     "fora": sorted(fora)}, indent=1) + "\n", encoding="utf-8")  # fmt: skip
    elif marca.exists():
        marca.unlink()
    iguais = sum(e["igual_a_07_11"] for e in copias)
    return {"arquivos": len(copias), "bytes": total, "com_os_bytes_de_07_11": iguais,
            f"de_{DATA_DAS_TROCAS.replace('-', '_')}": len(copias) - iguais, "sem_nomes": n_sem_nomes,
            "do_privado": sum(e["de"] == "privado" for e in copias), "so_no_ambiente_do_agente": len(fora)}  # fmt: skip


def dados_do_dia(
    dados_brutos: Path, registro: Path = dados.MANIFESTO, baixa: Callable[[str], bytes] = dados._baixa
) -> dict[str, list[str]]:
    """O modo à parte: baixa os arquivos do dia da CVM (os de `urls()`, pelo lacre) só para o SHA-256, em memória, e diz
    quais mudaram em relação à cópia guardada que o job usa; não grava os arquivos nem calcula nada com eles."""
    escolhidas, faltam = copias_escolhidas(_linhas(dados_brutos / "manifesto.csv"),
                                           {x["arquivo"]: x["sha256"] for x in _linhas(registro)})  # fmt: skip
    guardada = {e["arquivo"]: e["sha256"] for e in escolhidas}
    out: dict[str, list[str]] = {"iguais": [], "mudaram": [], "sem_copia_guardada": list(faltam)}
    for url in urls():
        nome = url.rsplit("/", 1)[1]
        if nome in guardada:
            s = hashlib.sha256(baixa(url)).hexdigest()
            out["iguais" if s == guardada[nome] else "mudaram"].append(nome)
    return out


def conferir(pasta: Path = dados.BRUTOS, manifesto: Path = dados.MANIFESTO) -> dict[str, Any]:
    """Os arquivos dos brutos contra o manifesto versionado (a CVM regera os arquivos: um hash pode ter mudado). Sem os
    originais (BR-19), o que a marca do `copiar` declara sai à parte: a versão sem nomes tem outro SHA-256, o da cadeia
    do inventário, já conferido na cópia, e o FRE e o IPE não entram no job. O que falta sem estar na marca para o
    passo."""
    with manifesto.open(encoding="utf-8", newline="") as f:
        linhas = {x["arquivo"]: x["sha256"] for x in csv.DictReader(f)}
    marca = pasta / MARCA_SEM_NOMES
    declarados = json.loads(marca.read_text(encoding="utf-8")) if marca.exists() else {}
    derivados, fora = set(declarados.get("sem_nomes", [])), set(declarados.get("fora", []))
    iguais, sem_nomes_, de_fora, diferentes, sem_linha, faltam = 0, 0, 0, [], [], []
    for nome in nomes():
        if not (pasta / nome).is_file():
            if nome in fora:
                de_fora += 1
            else:
                faltam.append(nome)
        elif nome in derivados:
            sem_nomes_ += 1
        elif nome not in linhas:
            sem_linha.append(nome)
        elif dados.sha256(pasta / nome) == linhas[nome]:
            iguais += 1
        else:
            diferentes.append(nome)
    if faltam:
        raise SystemExit("conferência: falta nos brutos, sem estar na marca do copiar: " + ", ".join(faltam))
    return {"iguais_ao_manifesto": iguais, "diferentes_do_manifesto": diferentes, "sem_linha_no_manifesto": sem_linha,
            "versoes_sem_nomes": sem_nomes_, "so_no_ambiente_do_agente": de_fora}  # fmt: skip


def _csv_do_zip(caminho: Path, escolhe: Any) -> list[dict[str, str]]:
    with zipfile.ZipFile(caminho) as z:
        nome = next(n for n in z.namelist() if escolhe(n))
        texto = z.read(nome).decode("latin1")
    return list(csv.DictReader(io.StringIO(texto), delimiter=";"))


def ipe_depois_da_data_maxima(caminho: Path) -> int:
    """Linhas do índice do IPE entregues depois de 31/12/2024 (o job falha se houver alguma)."""
    linhas = _csv_do_zip(caminho, lambda n: n.endswith(".csv"))
    return sum(x["Data_Entrega"][:10] > DATA_REFERENCIA_MAXIMA.isoformat() for x in linhas)


def fre_depois_da_data_maxima(caminho: Path) -> tuple[int, int]:
    """(versões no índice do FRE, quantas recebidas depois de 31/12/2024): ficam no arquivo e o produto não as usa."""
    linhas = _csv_do_zip(caminho, lambda n: n.startswith("fre_cia_aberta_2") and n.count("_") == 3)
    return len(linhas), sum(x["DT_RECEB"][:10] > DATA_REFERENCIA_MAXIMA.isoformat() for x in linhas)


def guarda_arquivos(pasta: Path = dados.BRUTOS, demo: Path = DEMO) -> list[str]:
    """Problemas: arquivo fora do lacre nos brutos, conteúdo do IPE entregue depois de 31/12/2024, exercício de 2024 em
    diante na base ou nos sinais, ou investigação da demonstração fora do lacre."""
    problemas = []
    for p in sorted(pasta.glob("*")):
        m, ano = DOC_NO_NOME.match(p.name), ANO_NO_NOME.search(p.name)
        if m and int(m.group(2)) > LIMITE_DO_ANO[m.group(1)]:
            problemas.append(f"bruto fora do lacre: {p.name}")
        elif not m and ano and int(ano.group(1)) > ULTIMO:
            problemas.append(f"bruto fora do lacre: {p.name}")
        elif m and m.group(1) == "ipe" and (n := ipe_depois_da_data_maxima(p)):
            problemas.append(f"{p.name}: {n} linhas entregues depois de {DATA_REFERENCIA_MAXIMA.isoformat()}")
    for tabela in (EMPRESA_ANO, SINAIS):
        if tabela.exists():
            ex = pd.read_csv(tabela, usecols=["exercicio"]).exercicio
            if (ex > ULTIMO).any() or (ex < PRIMEIRO).any():
                problemas.append(f"{tabela.relative_to(base.RAIZ)} tem exercício fora de {PRIMEIRO} a {ULTIMO}")
    return problemas + demonstracao_fora_do_lacre(demo)


def demonstracao_fora_do_lacre(demo: Path = DEMO) -> list[str]:
    """Investigação da demonstração com exercício acima do lacre ou data depois de 31/12/2024 (a primeira achada)."""
    for p in sorted(demo.rglob("*.json")) if demo.exists() else []:
        m = INVESTIGACAO.search(p.relative_to(demo).as_posix() + "/")
        if m and (int(m.group(1)) > ULTIMO or m.group(2) > DATA_REFERENCIA_MAXIMA.isoformat()):
            return [f"investigação da demonstração fora do lacre: {m.group(1)} em {m.group(2)}"]
    return []


def arquivos_do_ano(ano: int, pasta: Path = dados.BRUTOS) -> list[str]:
    """Os arquivos dos brutos com um ano no nome (para conferir quais de 2024 entraram)."""
    return sorted(p.name for p in pasta.glob("*") if (m := ANO_NO_NOME.search(p.name)) and int(m.group(1)) == ano)


def demonstracao(origem: Path, destino: Path = DEMO) -> dict[str, int]:
    """Copia a pasta demo/ do gh-pages (a demonstração pública) para `web/public/demo/`, conferindo cada arquivo pelo
    SHA-256 do manifesto do próprio gh-pages e que nenhuma investigação fica fora do lacre."""
    manifesto = json.loads((origem.parent / "manifesto.json").read_text(encoding="utf-8"))["arquivos"]
    arquivos = sorted(p for p in origem.rglob("*") if p.is_file())
    for p in arquivos:
        nome = "demo/" + p.relative_to(origem).as_posix()
        if manifesto.get(nome) != hashlib.sha256(p.read_bytes()).hexdigest():
            raise SystemExit(f"a demonstração do gh-pages não confere com o manifesto dele: {nome}")
    if len(arquivos) != sum(a.startswith("demo/") for a in manifesto):
        raise SystemExit("a demonstração do gh-pages não tem todos os arquivos do manifesto dele")
    if destino.exists():
        shutil.rmtree(destino)
    shutil.copytree(origem, destino)
    if problemas := demonstracao_fora_do_lacre(destino):
        shutil.rmtree(destino)
        raise SystemExit(problemas[0])
    investigacoes = len(list(destino.glob("investigacoes/*/*/*/pt.json")))
    return {"arquivos": len(arquivos), "investigacoes": investigacoes}


INVENTARIO = "docs/auditoria/inventario_dados_brutos.json"


def documentos_esperados(raiz: Path = base.RAIZ) -> dict[str, dict[str, str]]:
    """A lista do SHA-256 dos documentos do leitor no inventário (`documentos_do_leitor`, decisão de Roberto de
    21/12/2026): os bytes de 11/11/2026, guardados. Número -> {tipo: SHA-256}."""
    inv = json.loads((raiz / INVENTARIO).read_text(encoding="utf-8"))
    out: dict[str, dict[str, str]] = {}
    for d in inv["documentos_do_leitor"]["documentos"]:
        out[str(d["num_doc"])] = {tipo: d[tipo] for tipo in TIPOS_DO_LEITOR if d.get(tipo)}
    return out


def motivo_da_falha(erro: Exception) -> str:
    """O motivo que o log pode mostrar, numa linha só: o do leitor registrado; de um erro de outro lugar, só o tipo."""
    from chiocca.v2.leitor import enet_documentos

    if not isinstance(erro, enet_documentos.FalhaDocumento):
        return f"erro do programa ({type(erro).__name__})"
    texto = " ".join(str(erro).split())
    return "o site da CVM recusou o pedido (HTTP 403)" if texto == "HTTP 403" else texto[:MAIOR_MOTIVO]


def grava_falhas(falhas: Mapping[tuple[str, str], str], cache: Path) -> None:
    """O motivo de cada documento que não veio, para a conferência seguinte dizer; vazio, se todos vieram."""
    cache.mkdir(parents=True, exist_ok=True)
    texto = "".join(f"{num}\t{tipo}\t{motivo}\n" for (num, tipo), motivo in falhas.items())
    (cache / FALHAS_DO_LEITOR).write_text(texto, encoding="utf-8")


def falhas_do_leitor(cache: Path) -> dict[tuple[str, str], str]:
    arquivo = cache / FALHAS_DO_LEITOR
    linhas = arquivo.read_text(encoding="utf-8").splitlines() if arquivo.exists() else []
    return {(num, tipo): motivo for num, tipo, motivo in (x.split("\t", 2) for x in linhas)}


def baixar_leitor(demo: Path = DEMO, cache: Path | None = None, espera: Callable[[float], None] = time.sleep,
                  relogio: Callable[[], float] = time.monotonic) -> dict[str, Any]:  # fmt: skip
    """Os documentos do leitor da demonstração, com o leitor registrado, cada um por uma conexão só, com pausa e novas
    tentativas (o que é recusado volta no fim da lista). Devolve só contagens; o motivo de cada falha fica no cache."""
    from chiocca.v2.leitor import baixar, enet_documentos

    cache = enet_documentos.CACHE if cache is None else cache
    pede = {"notas": enet_documentos.notas, "relatorio": enet_documentos.relatorio_do_auditor}
    nums = baixar.documentos_da_demonstracao(demo)
    contas = dict.fromkeys(("notas", "relatorio", "sem_notas", "sem_relatorio"), 0)
    faltam = [(num, tipo) for num in nums for tipo in TIPOS_DO_LEITOR]
    falhas: dict[tuple[str, str], str] = {}
    fim, passadas = relogio() + LIMITE_DO_LEITOR, 0
    nao_pedido = f"não chegou a ser pedido: o passo passou do limite de {LIMITE_DO_LEITOR / 3600:.0f} horas"
    while faltam and passadas < enet_guardado.VOLTAS and relogio() <= fim:
        passadas, antes, falhas = passadas + 1, falhas, {}
        for num, tipo in faltam:
            if relogio() > fim:
                falhas[num, tipo] = antes.get((num, tipo), nao_pedido)
                continue
            try:
                with enet_guardado.uma_conexao_por_sessao(espera):
                    conteudo, _ = pede[tipo](num, cache)
            except Exception as e:  # um documento com erro não para a lista: o motivo vai para o log
                falhas[num, tipo] = motivo_da_falha(e)
                espera(enet_guardado.PAUSA_DA_RECUSA)
                continue
            contas[tipo if conteudo is not None else f"sem_{tipo}"] += 1
            espera(enet_guardado.PAUSA_DAS_NOTAS)
        faltam = list(falhas)
    grava_falhas(falhas, cache)
    return {"documentos": len(nums), **contas, "falhas": len(falhas), "passadas": passadas,
            "motivos": dict(Counter(falhas.values()))}  # fmt: skip


def conferir_leitor(demo: Path = DEMO, cache: Path | None = None, raiz: Path = base.RAIZ) -> tuple[int, list[str]]:
    """Cada documento que o passo do leitor baixou, conferido com o SHA-256 da lista do inventário
    (`documentos_esperados`): (quantos conferem, os que não conferem, com o número do documento, o tipo e, no que não
    foi baixado, o motivo)."""
    from chiocca.v2.leitor import baixar, enet_documentos

    cache = enet_documentos.CACHE if cache is None else cache
    esperados, falhas = documentos_esperados(raiz), falhas_do_leitor(cache)
    conferem, problemas = 0, []
    for num in baixar.documentos_da_demonstracao(demo):
        for tipo in TIPOS_DO_LEITOR:
            esperado, meta_arq = esperados.get(num, {}).get(tipo), cache / num / f"{tipo}.json"
            meta = json.loads(meta_arq.read_text(encoding="utf-8")) if meta_arq.exists() else None
            if esperado is None:
                problemas.append(f"documento {num} ({tipo}): sem SHA-256 no inventário")
            elif meta is None or not (cache / num / str(meta.get("arquivo", ""))).is_file():
                falha = falhas.get((num, tipo), "o passo do leitor não guardou o motivo")
                motivo = "o ENET não tem o grupo" if meta and meta.get("sem_conteudo") else f"não baixado ({falha})"
                problemas.append(f"documento {num} ({tipo}): {motivo}")
            elif dados.sha256(cache / num / meta["arquivo"]) != esperado:
                problemas.append(f"documento {num} ({tipo}): SHA-256 diferente do do inventário")
            else:
                conferem += 1
    return conferem, problemas


def diferencas(a: Any, b: Any, prefixo: str = "", profundidade: int = 4) -> list[str]:
    """Os nomes (caminhos de chaves) em que dois JSON diferem, sem nenhum valor; listas viram `[]`."""
    if a == b:
        return []
    if profundidade == 0 or type(a) is not type(b) or not isinstance(a, (dict, list)):
        return [prefixo or "(raiz)"]
    if isinstance(a, dict):
        out = []
        for k in sorted(set(a) | set(b)):
            caminho = f"{prefixo}.{k}" if prefixo else str(k)
            out += [caminho] if k not in a or k not in b else diferencas(a[k], b[k], caminho, profundidade - 1)
        return out
    if len(a) != len(b):
        return [f"{prefixo}[] (tamanho)"]
    return sorted({d for x, y in zip(a, b, strict=True) for d in diferencas(x, y, f"{prefixo}[]", profundidade - 1)})


# Os dois campos que mudam a cada download dos documentos do leitor, ignorados só na comparação dos testes dos exemplos
# e da amostra da demonstração (decisão de Roberto de 30/11/2026, BR-03): a hora do download e o parâmetro `Hash=` do
# link da CVM, gerado a cada acesso. Os exemplos versionados e os arquivos gerados não mudam.
CAMPOS_VOLATEIS = ("baixado_em_utc",)
_HASH = re.compile(r"([?&])Hash=[^&#]*(&?)")


def sem_hash(url: str) -> str:
    """O link sem o parâmetro `Hash=`, tirado só ele; o resto do link fica como está."""
    return _HASH.sub(lambda m: m.group(1) if m.group(2) else "", url)


def sem_campos_volateis(x: Any) -> Any:
    """A mesma estrutura sem a hora do download (`baixado_em_utc`) e sem o `Hash=` dos links (`url`); o resto do link,
    o SHA-256, o tamanho e as páginas de cada documento e todos os números continuam na comparação."""
    if isinstance(x, dict):
        return {
            k: sem_hash(v) if k == "url" and isinstance(v, str) else sem_campos_volateis(v)
            for k, v in x.items()
            if k not in CAMPOS_VOLATEIS
        }
    if isinstance(x, list):
        return [sem_campos_volateis(v) for v in x]
    return x


def _linha_do_diagnostico(rotulo: str, guardado: Any, novo: Any) -> str:
    d = diferencas(guardado, novo)
    if not d:
        return f"{rotulo}: igual ao guardado"
    v = diferencas(sem_campos_volateis(guardado), sem_campos_volateis(novo))
    resto = "igual" if not v else "difere em " + ", ".join(v)
    return f"{rotulo}: difere em {', '.join(d)}; sem os campos voláteis do download: {resto}"


def diagnostico_exemplos() -> list[str]:
    """Para cada exemplo guardado (docs/exemplos/), os nomes das seções que diferem do regenerado, sem valores, com e
    sem os campos voláteis do download."""
    from chiocca.v2 import exemplos

    linhas = []
    for data, lang in exemplos.PARES:
        guardado = json.loads((exemplos.PASTA / f"{exemplos.nome(lang, data)}.json").read_text(encoding="utf-8"))
        try:
            novo = exemplos.gerar(lang, gerado_em=guardado["gerado_em"], data=data)
        except Exception as e:  # noqa: BLE001 - o diagnóstico mostra só o tipo do erro, nunca a mensagem
            linhas.append(f"exemplo {data} {lang}: não gerado ({type(e).__name__})")
            continue
        linhas.append(_linha_do_diagnostico(f"exemplo {data} {lang}", guardado, novo))
    return linhas


def entradas_da_amostra(indice: Mapping[str, Any]) -> list[tuple[str, str, int]]:
    """As três entradas fixas da amostra da demonstração (a primeira, a do meio e a última do índice, sem sorteio), as
    mesmas do teste `test_amostra_da_demonstracao_real_igual_a_api`."""
    entradas = [(e["cd_cvm"], d, exs[-1]) for e in indice["empresas"] for d, exs in e["datas"].items()]
    return [entradas[0], entradas[len(entradas) // 2], entradas[-1]]


def diagnostico_amostra(
    demo: Path | None = None, gerar: Callable[[str, int, str, str], Any] | None = None
) -> list[str]:
    """Para cada entrada da amostra da demonstração, nas duas línguas, os nomes dos campos que diferem da investigação
    da API, sem valores e sem identificar a companhia (só a posição na amostra), com e sem os campos voláteis."""
    from chiocca.v2 import demonstracao_estatica

    demo = demonstracao_estatica.DESTINO if demo is None else demo
    indice = json.loads((demo / "indice.json").read_text(encoding="utf-8"))
    amostra = entradas_da_amostra(indice)
    if gerar is None:
        gerar = _gerador_da_api()
    linhas = []
    for i, (cd, data, ex) in enumerate(amostra, 1):
        for lang in ("pt", "en"):
            rotulo = f"amostra da demonstração {i}/{len(amostra)} {lang}"
            pasta = demo / f"investigacoes/{cd}/{ex}/{data}"
            guardado = demonstracao_estatica._sem_carimbos(
                json.loads((pasta / f"{lang}.json").read_text(encoding="utf-8"))
            )
            try:
                novo = demonstracao_estatica._sem_carimbos(gerar(cd, ex, data, lang))
            except Exception as e:  # noqa: BLE001 - só o tipo do erro, nunca a mensagem
                linhas.append(f"{rotulo}: não gerada ({type(e).__name__})")
                continue
            linhas.append(_linha_do_diagnostico(rotulo, guardado, novo))
    return linhas


def _gerador_da_api() -> Callable[[str, int, str, str], Any]:
    """A investigação pela mesma API, em processo, como no teste da amostra."""
    from fastapi.testclient import TestClient

    from chiocca import base
    from chiocca.v2 import api, armazem
    from chiocca.v2.linhagem import Localizador

    fa = armazem.FontesArmazem()
    loc = Localizador(base.BRUTOS, fa.cache_enet, base.RAIZ / "data" / "manifesto_brutos.csv")
    cliente = TestClient(api.criar_app(lambda: fa, loc, modo_demonstracao=True))

    def gerar(cd: str, ex: int, data: str, lang: str) -> Any:
        return cliente.get(f"/api/v1/investigacoes/{cd}/{ex}", params={"data_referencia": data, "idioma": lang}).json()

    return gerar


def resumo(nome: str) -> str:
    """O que o log pode mostrar depois de cada passo: só contagens agregadas."""
    if nome == "montar" and EMPRESA_ANO.exists():
        m = pd.read_csv(EMPRESA_ANO, usecols=["exercicio", "status"])
        return m.groupby(["exercicio", "status"]).size().unstack(fill_value=0).to_string()
    if nome == "sinais" and SINAIS.exists():
        s = pd.read_csv(SINAIS, usecols=["exercicio", "amostra"])
        return s.groupby(["exercicio", "amostra"]).size().unstack(fill_value=0).to_string()
    if nome == "enet" and PENDENTES.exists():
        n = len([x for x in PENDENTES.read_text(encoding="utf-8").splitlines() if x.strip()])
        return f"versões da época pedidas ao ENET: {n}"
    return ""


def passo(nome: str) -> int:
    """Roda um passo com a saída num arquivo do runner (não publicado) e imprime só o resultado e o resumo agregado."""
    LOGS.mkdir(parents=True, exist_ok=True)
    with (LOGS / f"{nome}.log").open("w", encoding="utf-8") as log:
        codigo = subprocess.run([sys.executable, *PASSOS[nome]], cwd=base.RAIZ, stdout=log, stderr=subprocess.STDOUT,
                                check=False).returncode  # fmt: skip
    print(f"passo {nome}: " + ("ok" if codigo == 0 else f"falhou (código {codigo}; o log do passo não é publicado)"))
    if codigo == 0 and (texto := resumo(nome)):
        print(texto)
    if nome == "enet":  # só as contagens do download guardado (nenhum número de documento)
        contagem = [x for x in (LOGS / "enet.log").read_text(encoding="utf-8").splitlines() if x.startswith("pedidas ")]
        print(contagem[-1] if contagem else "o download guardado não informou contagens")
    if nome == "leitor" and codigo == 0:
        ultima = [x for x in (LOGS / "leitor.log").read_text(encoding="utf-8").splitlines() if x.startswith("{")]
        print(ultima[-1] if ultima else "o leitor não informou contagens")  # só contagens: documentos, notas, falhas
    return codigo


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    comando, resto = (argv[0], argv[1:]) if argv else ("", [])
    if comando == "guarda" and len(resto) == 1:
        guarda(resto[0])
        maxima = DATA_REFERENCIA_MAXIMA.isoformat()
        print(f"pedido conferido: exercícios de {PRIMEIRO} a {ULTIMO}; entregas até {maxima}")
        return 0
    if comando == "copiar" and len(resto) in (1, 3) and (len(resto) == 1 or resto[1] == "--privados"):
        privados = Path(resto[2]) if len(resto) == 3 else None
        print("cópias guardadas, conferidas e copiadas:", json.dumps(copiar(Path(resto[0]), privados=privados)))
        return 0
    if comando == "baixar-leitor" and not resto:
        print(json.dumps(baixar_leitor(), ensure_ascii=False))
        return 0
    if comando == "conferir-leitor" and not resto:
        conferem, problemas = conferir_leitor()
        print(f"documentos do leitor com o SHA-256 do inventário: {conferem}")
        if problemas:
            print("não conferem (o passo para):\n" + "\n".join(problemas))
        return 1 if problemas else 0
    if comando == "dados-do-dia" and len(resto) == 1:
        r = dados_do_dia(Path(resto[0]))
        for chave in ("mudaram", "sem_copia_guardada"):
            print(f"{chave}: " + (", ".join(r[chave]) if r[chave] else "nenhum"))
        print(json.dumps({k: len(v) for k, v in r.items()}))
        return 0
    if comando == "conferir" and not resto:
        print(json.dumps(conferir(), ensure_ascii=False, indent=1))
        return 0
    if comando == "demonstracao" and len(resto) == 1:
        print("demonstração pública copiada e conferida:", json.dumps(demonstracao(Path(resto[0]))))
        return 0
    if comando == "diagnostico-exemplos" and not resto:
        if sem_os_originais():
            print("diagnóstico dos exemplos: só no ambiente do agente (lê o parecer, o auditor, o assunto do IPE e o "
                  "FRE, que não estão nas versões sem nomes; BR-19)")  # fmt: skip
            return 0
        print("\n".join(diagnostico_exemplos() + diagnostico_amostra()))
        return 0
    if comando == "guarda-arquivos" and not resto:
        problemas = guarda_arquivos()
        print(f"arquivos de {ULTIMO_ANO_DE_ENTREGA} nos brutos: {arquivos_do_ano(ULTIMO_ANO_DE_ENTREGA)}")
        fre = dados.BRUTOS / f"fre_cia_aberta_{ULTIMO_ANO_DE_ENTREGA}.zip"
        if fre.exists():
            total, depois = fre_depois_da_data_maxima(fre)
            print(f"FRE de {ULTIMO_ANO_DE_ENTREGA}: {depois} de {total} versões recebidas depois de "
                  f"{DATA_REFERENCIA_MAXIMA.isoformat()} (ficam no arquivo; o produto não as usa)")  # fmt: skip
        print("\n".join(problemas) if problemas else "nada fora do lacre")
        return 1 if problemas else 0
    if comando == "passo" and len(resto) == 1 and resto[0] in PASSOS:
        return passo(resto[0])
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
