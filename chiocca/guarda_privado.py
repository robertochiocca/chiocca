"""Guarda no repositório privado o que os comandos congelados gravam no ambiente (mudança d do mapa dos arquivos).

Decisão de Roberto de 15/12/2026. Os comandos congelados não podem mudar (`chiocca/eua/sec.py`, `chiocca/eua/fsds.py`,
`chiocca/sinais_amostra.py` e os outros registrados) e gravam onde o pré-registro diz, no ambiente. Este comando roda no
mesmo dia, depois deles: copia cada arquivo para a pasta de função de uma cópia de trabalho do `chiocca-dados-privados`
e confere o SHA-256 da cópia. A cópia de trabalho é enviada à parte, sem force push.

- `sec`: um download da SEC já registrado no manifesto dos EUA (`data/eua_manifesto.csv`, gravado pelo código
  congelado), com o tamanho e o SHA-256 conferidos com o manifesto, vai para `sec/<conjunto>/<data do download>/`
  (`fsds`, os trimestres; `submissions`, o histórico de entregas do EDGAR), pelo Git LFS do privado. Ganha uma linha no
  manifesto da pasta do conjunto (`sec/<conjunto>/manifesto.csv`) e outra no manifesto do `dados-brutos`, que diz onde
  está (`chiocca-dados-privados: <caminho>`). Só no dia do download.
- `resultado`: o resultado por companhia de um comando congelado ou de um experimento (como
  `resultados/sinais_empresa_ano.csv`) vai para `resultados/<estudo, conferência ou experimento>/<data da execução>/`.
  Ganha uma linha no manifesto da pasta (`resultados/<...>/manifesto.csv`) e o SHA-256 entra no inventário dos dados
  brutos (`docs/auditoria/inventario_dados_brutos.json`, com os documentos PT e EN regerados) como gerado e guardado no
  `chiocca-dados-privados`, com o que o arquivo é, em PT e EN. Só no dia em que o arquivo foi gravado. Tem alerta por
  companhia: nunca vai para repositório público.
- `laboratorio` (mudança f, aprovada por Roberto em 15/12/2026): a tabela por empresa-ano de um experimento dos EUA já
  rodado (`resultados/laboratorio/<experimento>_empresa_anos.csv`) vai para
  `resultados/laboratorio/<experimento>/<data da execução>/`. É a única guarda de arquivo de outro dia, e só para
  estes: o arquivo tem de ter sido gravado dentro da execução registrada no JSON do experimento
  (`docs/laboratorio/resultados/<experimento>.json`, do início até 60 segundos depois do fim, porque a tabela é gravada
  logo depois do fim). Se o SHA-256 já está no inventário como só no ambiente, com o mesmo arquivo, a linha passa a
  dizer guardado no privado; qualquer outra linha com o mesmo SHA-256 faz a guarda recusar.

- `excecao` (a exceção única de 21/12/2026, aprovada por Roberto): um arquivo gerado que o inventário declarava só no
  ambiente (`so-no-ambiente`, com o mesmo caminho), guardado depois do dia em que foi gerado. O SHA-256 do inventário
  garante que os bytes são os mesmos; os da base (`data/base/`) têm também de ter o SHA-256 citado pelo resultado do
  BR-EXP-001. Com valor por companhia, vai para `resultados/<conjunto>/<data em que foi gerado>/` do privado; sem,
  para `gerados/<conjunto>/<data em que foi gerado>/` do `dados-brutos`, com a linha no manifesto da raiz. Cada pasta de
  conjunto tem o seu manifesto, com a data em que foi gerado e a data em que foi guardado. Tudo é conferido antes de
  copiar qualquer um: se um não bater, nada é guardado. Depois dela, a trava não aceita outro gerado só no ambiente,
  e a exceção não tem mais a que se aplicar.

O destino já existente é recusado: o privado só recebe arquivo novo. Não abre nenhum arquivo: lê os bytes só para o
SHA-256 e a cópia. Nada é baixado.

Uso: python -m chiocca.guarda_privado sec ARQUIVO... --privados CLONE --dados-brutos CLONE
     python -m chiocca.guarda_privado resultado ARQUIVO --pasta NOME --privados CLONE --o-que TEXTO --what TEXT
     python -m chiocca.guarda_privado laboratorio ARQUIVO... --privados CLONE
     python -m chiocca.guarda_privado excecao ARQUIVO... --conjunto NOME (--privados CLONE | --dados-brutos CLONE)
     ARQUIVO do `sec` é o caminho do manifesto dos EUA, relativo a `data/eua/` (por exemplo, fsds/2024q4.zip).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
from collections.abc import Callable, Mapping, Sequence
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from chiocca import inventario_dados_brutos as inventario
from chiocca.enet_guardado import COLUNAS_DA_PASTA, COLUNAS_DADOS_BRUTOS, JaGuardado, acrescenta, le_csv

RAIZ = Path(__file__).resolve().parents[1]
PRIVADOS = "chiocca-dados-privados"
MANIFESTO_DOS_EUA = "data/eua_manifesto.csv"  # gravado pelo código congelado da frente dos EUA (chiocca/eua/sec.py)
DADOS_DOS_EUA = "data/eua"
CONJUNTOS_DA_SEC = {"fsds": "fsds", "edgar": "submissions"}  # a pasta em data/eua -> o conjunto do mapa dos arquivos
PASTA = re.compile(r"[a-z0-9][a-z0-9-]*(?:/[A-Za-z0-9][A-Za-z0-9-]*)?")  # estudo-1, laboratorio/BR-EXP-001-v1, ...
COLUNAS_DO_RESULTADO = ("arquivo", "origem", "gravado_em_utc", "bytes", "sha256")
FONTE_DA_HORA = f"baixado_em_utc do {MANIFESTO_DOS_EUA}, gravado pelo código congelado da frente dos EUA"
LABORATORIO = "resultados/laboratorio"  # onde a saída do laboratório grava as tabelas intermediárias
RESULTADOS_DO_LABORATORIO = "docs/laboratorio/resultados"  # o JSON de cada experimento, com o início e o fim
TABELA_DO_LABORATORIO = re.compile(r"(?P<id>(?:EUA|US-EXP)-[0-9]+)-v(?P<versao>[0-9]+)_empresa_anos\.csv")
SEGUNDOS_DEPOIS_DO_FIM = 60
# A exceção única de 21/12/2026 (decisão de Roberto): os gerados que o inventário declarava só no ambiente.
EXCECAO = "2026-12-21"
RESULTADO_DO_BR_EXP_001 = "docs/laboratorio/brasil/resultados/BR-EXP-001-v1.json"  # cita o SHA-256 de cada arquivo
BASE = "data/base/"  # a base que o BR-EXP-001 leu
GERADOS = "gerados"  # no dados-brutos: os gerados sem valor por companhia
CONJUNTO = re.compile(r"[a-z0-9][a-z0-9-]*")
COLUNAS_DA_EXCECAO = ("arquivo", "origem", "gerado_em_utc", "guardado_em", "bytes", "sha256", "nota")


def _hoje() -> date:
    return datetime.now(timezone.utc).date()


def _iso(t: datetime) -> str:
    return t.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def no_lfs(privados: Path, caminho: str) -> bool:
    """Se o `.gitattributes` da cópia de trabalho do privado manda o caminho para o Git LFS."""
    r = subprocess.run(["git", "-C", str(privados), "check-attr", "filter", "--", caminho], capture_output=True,
                       text=True, check=False)  # fmt: skip
    return r.returncode == 0 and r.stdout.strip().endswith(": filter: lfs")


def _copia(origem: Path, privados: Path, caminho: str, sha: str) -> Path:
    destino = privados / caminho
    if destino.exists():
        raise JaGuardado(caminho)
    destino.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(origem, destino)
    if sha256(destino) != sha:
        destino.unlink()
        raise SystemExit(f"guarda no privado: a cópia de {origem} não tem o SHA-256 do original; nada foi guardado")
    return destino


def _exige_copia_de_trabalho(privados: Path) -> None:
    if not (privados / ".git").exists():
        raise SystemExit(f"guarda no privado: {privados} não é uma cópia de trabalho do {PRIVADOS}")


# ----------------------------------------------------------------------------------------------------------------------
# Downloads da SEC


def guarda_sec(arquivo: str, privados: Path, dados_brutos: Path, raiz: Path = RAIZ,
               hoje: Callable[[], date] = _hoje) -> dict[str, str]:  # fmt: skip
    """Copia um download da SEC registrado no manifesto dos EUA para `sec/<conjunto>/<data do download>/` do privado."""
    _exige_copia_de_trabalho(privados)
    if not (dados_brutos / "manifesto.csv").exists():
        raise SystemExit(f"guarda no privado: {dados_brutos} não é uma cópia de trabalho do dados-brutos")
    conjunto = CONJUNTOS_DA_SEC.get(arquivo.split("/", 1)[0])
    if conjunto is None:
        raise SystemExit(f"guarda no privado: {arquivo} não é download da SEC (só {', '.join(CONJUNTOS_DA_SEC)})")
    linhas = [r for r in le_csv(raiz / MANIFESTO_DOS_EUA) if r["arquivo"] == arquivo]
    if not linhas:
        raise SystemExit(f"guarda no privado: {arquivo} não está no {MANIFESTO_DOS_EUA}")
    r = linhas[-1]  # o download mais recente do arquivo
    dia = r["baixado_em_utc"][:10]
    if dia != hoje().isoformat():
        raise SystemExit(f"guarda no privado: {arquivo} foi baixado em {dia}; a guarda roda no mesmo dia do download")
    origem = raiz / DADOS_DOS_EUA / arquivo
    if not origem.is_file() or origem.stat().st_size != int(r["bytes"]) or sha256(origem) != r["sha256"]:
        raise SystemExit(f"guarda no privado: {origem} não tem o tamanho e o SHA-256 do {MANIFESTO_DOS_EUA}")
    caminho = f"sec/{conjunto}/{dia}/{origem.name}"
    if not no_lfs(privados, caminho):
        raise SystemExit(f"guarda no privado: o .gitattributes do {PRIVADOS} não manda {caminho} para o Git LFS")
    _copia(origem, privados, caminho, r["sha256"])
    da_pasta = {"arquivo": origem.name, "url": r["url"], "baixado_em_utc": r["baixado_em_utc"], "bytes": r["bytes"],
                "sha256": r["sha256"]}  # fmt: skip
    acrescenta(privados / f"sec/{conjunto}/manifesto.csv", COLUNAS_DA_PASTA, da_pasta)
    linha = {**da_pasta, "caminho": "", "fonte_da_hora": FONTE_DA_HORA, "onde": f"{PRIVADOS}: {caminho}",
             "registrado_em": MANIFESTO_DOS_EUA,
             "nota": f"download da SEC ({conjunto}) gravado pelo código congelado da frente dos EUA e copiado no mesmo "
             f"dia para o {PRIVADOS} (Git LFS) por chiocca.guarda_privado"}  # fmt: skip
    acrescenta(dados_brutos / "manifesto.csv", COLUNAS_DADOS_BRUTOS, linha)
    return linha


# ----------------------------------------------------------------------------------------------------------------------
# Resultados por companhia


def guarda_resultado(arquivo: Path, pasta: str, privados: Path, o_que: Mapping[str, str], raiz: Path = RAIZ,
                     hoje: Callable[[], date] = _hoje) -> dict[str, Any]:  # fmt: skip
    """Copia o resultado por companhia para `resultados/<pasta>/<data da execução>/` do privado e põe o SHA-256 no
    inventário dos dados brutos, como gerado e guardado no privado."""
    _exige_copia_de_trabalho(privados)
    if not PASTA.fullmatch(pasta):
        raise SystemExit(f"guarda no privado: pasta {pasta!r} fora do formato <estudo ou experimento>[/<versão>]")
    if not (o_que.get("pt") and o_que.get("en")):
        raise SystemExit("guarda no privado: diga o que o arquivo é em PT e EN (--o-que e --what)")
    if not arquivo.is_file():
        raise SystemExit(f"guarda no privado: {arquivo} não existe")
    gravado = datetime.fromtimestamp(arquivo.stat().st_mtime, timezone.utc)
    if gravado.date() != hoje():
        raise SystemExit(f"guarda no privado: {arquivo} foi gravado em {gravado.date().isoformat()}; a guarda roda no "
                         "mesmo dia da execução")  # fmt: skip
    sha = sha256(arquivo)
    caminho = f"resultados/{pasta}/{gravado.date().isoformat()}/{arquivo.name}"
    inv = inventario.le_inventario(raiz)
    if any(i["sha256"] == sha for i in inv["itens"]):
        raise SystemExit(f"guarda no privado: o SHA-256 de {arquivo} já está no inventário; mude a linha à mão")
    _copia(arquivo, privados, caminho, sha)
    try:
        origem = arquivo.resolve().relative_to(raiz.resolve()).as_posix()
    except ValueError:
        origem = arquivo.name
    acrescenta(privados / f"resultados/{pasta}/manifesto.csv", COLUNAS_DO_RESULTADO,
               {"arquivo": arquivo.name, "origem": origem, "gravado_em_utc": _iso(gravado),
                "bytes": arquivo.stat().st_size, "sha256": sha})  # fmt: skip
    item = {"sha256": sha, "citado_em": inventario.citados(raiz).get(sha, []), "situacao": PRIVADOS, "tipo": "gerado",
            "arquivo": caminho, "baixado_em": "", "afeta": {"pt": o_que["pt"], "en": o_que["en"]}}  # fmt: skip
    inv["itens"] = sorted([*inv["itens"], item], key=lambda i: str(i["sha256"]))
    (raiz / inventario.JSON).write_text(json.dumps(inv, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    inventario.grava_documentos(raiz)
    return item


# ----------------------------------------------------------------------------------------------------------------------
# Tabelas por empresa-ano do laboratório dos EUA já rodadas (mudança f)


def guarda_do_laboratorio(arquivo: Path, privados: Path, raiz: Path = RAIZ,
                          hoje: Callable[[], date] = _hoje) -> dict[str, Any]:  # fmt: skip
    """Copia a tabela por empresa-ano de um experimento dos EUA para `resultados/laboratorio/<experimento>/<data da
    execução>/` do privado, se ela foi gravada dentro da execução registrada, e põe o SHA-256 no inventário."""
    _exige_copia_de_trabalho(privados)
    m = TABELA_DO_LABORATORIO.fullmatch(arquivo.name)
    if m is None or arquivo.resolve().parent != (raiz / LABORATORIO).resolve():
        raise SystemExit(f"guarda no privado: {arquivo} não é tabela por empresa-ano do laboratório dos EUA em "
                         f"{LABORATORIO}/")  # fmt: skip
    if not arquivo.is_file():
        raise SystemExit(f"guarda no privado: {arquivo} não existe")
    experimento = f"{m['id']}-v{m['versao']}"
    registro = raiz / RESULTADOS_DO_LABORATORIO / f"{experimento}.json"
    if not registro.is_file():
        raise SystemExit(
            f"guarda no privado: {experimento} não tem resultado registrado em {RESULTADOS_DO_LABORATORIO}/"
        )
    execucao = json.loads(registro.read_text(encoding="utf-8"))["execucao"]
    inicio, fim = datetime.fromisoformat(execucao["inicio"]), datetime.fromisoformat(execucao["fim"])
    gravado = datetime.fromtimestamp(arquivo.stat().st_mtime, timezone.utc)
    if not inicio <= gravado <= fim + timedelta(seconds=SEGUNDOS_DEPOIS_DO_FIM):
        raise SystemExit(f"guarda no privado: {arquivo} foi gravado em {_iso(gravado)}, fora da execução registrada do "
                         f"{experimento} ({_iso(inicio)} a {_iso(fim)}); nada foi guardado")  # fmt: skip
    sha = sha256(arquivo)
    origem = f"{LABORATORIO}/{arquivo.name}"
    inv = inventario.le_inventario(raiz)
    iguais = [i for i in inv["itens"] if i["sha256"] == sha]
    if any(i["situacao"] != "so-no-ambiente" or i["arquivo"] != origem for i in iguais):
        raise SystemExit(f"guarda no privado: o SHA-256 de {arquivo} já está no inventário com outra situação ou outro "
                         "arquivo; mude a linha à mão")  # fmt: skip
    dia, commit = gravado.date().isoformat(), str(execucao["commit"])[:7]
    caminho = f"{LABORATORIO}/{experimento}/{dia}/{arquivo.name}"
    _copia(arquivo, privados, caminho, sha)
    acrescenta(privados / f"{LABORATORIO}/{experimento}/manifesto.csv", COLUNAS_DO_RESULTADO,
               {"arquivo": arquivo.name,
                "origem": f"{origem}, da execução registrada em {RESULTADOS_DO_LABORATORIO}/{experimento}.json "
                f"(commit {commit}, {_iso(inicio)} a {_iso(fim)})",
                "gravado_em_utc": _iso(gravado), "bytes": arquivo.stat().st_size, "sha256": sha})  # fmt: skip
    nome = f"{m['id']} v{m['versao']}"
    guardado = hoje().isoformat()
    item = {"sha256": sha, "citado_em": inventario.citados(raiz).get(sha, []), "situacao": PRIVADOS, "tipo": "gerado",
            "arquivo": caminho, "baixado_em": "",
            "afeta": {"pt": f"Tabela por empresa-ano do {nome}, gerada pelo laboratório dos EUA na execução de {dia} "
                      f"(commit {commit}); guardada no {PRIVADOS} em {guardado} (mudança f do mapa dos arquivos), "
                      "com a data de gravação dentro da execução registrada.",
                      "en": f"Company-year table of {nome}, generated by the US lab in the run of {dia} (commit "
                      f"{commit}); kept in {PRIVADOS} on {guardado} (change f of the file map), with the write date "
                      "inside the registered run."}}  # fmt: skip
    outros = [i for i in inv["itens"] if i["sha256"] != sha]
    inv["itens"] = sorted([*outros, item], key=lambda i: str(i["sha256"]))
    (raiz / inventario.JSON).write_text(json.dumps(inv, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    inventario.grava_documentos(raiz)
    return item


# ----------------------------------------------------------------------------------------------------------------------
# A exceção única de 21/12/2026


def citados_pelo_br_exp_001(raiz: Path = RAIZ) -> dict[str, str]:
    """O SHA-256 de cada arquivo da base, como o resultado do BR-EXP-001 cita (nome do arquivo -> SHA-256)."""
    res = json.loads((raiz / RESULTADO_DO_BR_EXP_001).read_text(encoding="utf-8"))
    return {str(k): str(v) for k, v in res["execucao"]["entradas"]["base"]["sha256"].items()}


def guarda_pela_excecao(arquivos: Sequence[Path], conjunto: str, destino: Path, por_companhia: bool,
                        raiz: Path = RAIZ, hoje: Callable[[], date] = _hoje) -> list[dict[str, Any]]:  # fmt: skip
    """Guarda, pela exceção única de 21/12/2026, os gerados que o inventário declarava só no ambiente: no privado
    (`destino`, com valor por companhia) ou no `dados-brutos` (`destino`, sem). Confere tudo antes de copiar."""
    if por_companhia:
        _exige_copia_de_trabalho(destino)
    elif not (destino / "manifesto.csv").exists():
        raise SystemExit(f"guarda pela exceção: {destino} não é uma cópia de trabalho do dados-brutos")
    if not CONJUNTO.fullmatch(conjunto):
        raise SystemExit(f"guarda pela exceção: conjunto {conjunto!r} fora do formato")
    inv = inventario.le_inventario(raiz)
    por_sha = {i["sha256"]: i for i in inv["itens"]}
    base = citados_pelo_br_exp_001(raiz)
    pasta = f"resultados/{conjunto}" if por_companhia else f"{GERADOS}/{conjunto}"
    planos: list[tuple[Path, str, str, datetime, str]] = []
    problemas: list[str] = []
    for arquivo in arquivos:
        try:
            origem = arquivo.resolve().relative_to(raiz.resolve()).as_posix()
        except ValueError:
            problemas.append(f"{arquivo}: fora do repositório")
            continue
        if not arquivo.is_file() or arquivo.is_symlink():
            problemas.append(f"{origem}: não existe ou não é arquivo")
            continue
        sha = sha256(arquivo)
        item = por_sha.get(sha)
        if item is None or (item["tipo"], item["situacao"], item["arquivo"]) != ("gerado", "so-no-ambiente", origem):
            problemas.append(
                f"{origem}: o SHA-256 não está no inventário como gerado e só no ambiente, com este arquivo"
            )
        if origem.startswith(BASE) and base.get(arquivo.name) != sha:
            problemas.append(f"{origem}: o SHA-256 não é o citado pelo resultado do BR-EXP-001")
        gerado = datetime.fromtimestamp(arquivo.stat().st_mtime, timezone.utc)
        caminho = f"{pasta}/{gerado.date().isoformat()}/{arquivo.name}"
        if (destino / caminho).exists() or any(x[4] == caminho for x in planos):
            problemas.append(f"{caminho}: já existe no destino")
        planos.append((arquivo, origem, sha, gerado, caminho))
    if problemas:
        raise SystemExit("guarda pela exceção de 21/12/2026: nada foi guardado.\n" + "\n".join(problemas))
    guardado, onde = hoje().isoformat(), (PRIVADOS if por_companhia else "dados-brutos")
    nota = (f"gerado no ambiente e guardado depois do dia em que foi gerado, pela exceção única aprovada por Roberto "
            f"em {EXCECAO} (o SHA-256 do inventário garante que os bytes são os mesmos)")  # fmt: skip
    novos = {}
    for arquivo, origem, sha, gerado, caminho in planos:
        _copia(arquivo, destino, caminho, sha)
        linha = {"arquivo": arquivo.name, "origem": origem, "gerado_em_utc": _iso(gerado), "guardado_em": guardado,
                 "bytes": arquivo.stat().st_size, "sha256": sha, "nota": nota}  # fmt: skip
        acrescenta(destino / f"{pasta}/manifesto.csv", COLUNAS_DA_EXCECAO, linha)
        if not por_companhia:
            acrescenta(destino / "manifesto.csv", COLUNAS_DADOS_BRUTOS,
                       {"caminho": caminho, "arquivo": arquivo.name, "url": "", "baixado_em_utc": _iso(gerado),
                        "fonte_da_hora": "a hora de gravação do arquivo gerado no ambiente (não é download)",
                        "bytes": arquivo.stat().st_size, "sha256": sha, "onde": "dados-brutos",
                        "registrado_em": inventario.JSON, "nota": f"{origem}, {nota}"})  # fmt: skip
        dia = gerado.date().isoformat()
        item = dict(por_sha[sha])
        afeta = item["afeta"]
        item.update({
            "situacao": onde, "arquivo": caminho, "excecao": {"gerado_em": dia, "guardado_em": guardado},
            "afeta": {"pt": f"{afeta['pt']} Guardado em {guardado} no `{onde}` (`{caminho}`), pela exceção única à "
                      f"regra do mesmo dia aprovada por Roberto em {EXCECAO}; gerado em {dia}.",
                      "en": f"{afeta['en']} Kept on {guardado} in `{onde}` (`{caminho}`), under the one-off exception "
                      f"to the same-day rule approved by Roberto on {EXCECAO}; generated on {dia}."},
        })  # fmt: skip
        novos[sha] = item
    inv["itens"] = [novos.get(i["sha256"], i) for i in inv["itens"]]
    (raiz / inventario.JSON).write_text(json.dumps(inv, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    inventario.grava_documentos(raiz)
    return list(novos.values())


# ----------------------------------------------------------------------------------------------------------------------


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    sub = ap.add_subparsers(dest="o_que_guardar", required=True)
    s = sub.add_parser("sec", help="downloads da SEC registrados no manifesto dos EUA")
    s.add_argument("arquivos", nargs="+")
    s.add_argument("--privados", type=Path, required=True)
    s.add_argument("--dados-brutos", type=Path, required=True)
    r = sub.add_parser("resultado", help="o resultado por companhia de um comando congelado ou de um experimento")
    r.add_argument("arquivo", type=Path)
    r.add_argument("--pasta", required=True, help="estudo, conferência ou experimento (por exemplo, estudo-1)")
    r.add_argument("--privados", type=Path, required=True)
    r.add_argument("--o-que", required=True, help="o que o arquivo é, em PT (vai para o inventário)")
    r.add_argument("--what", required=True, help="what the file is, in EN (goes to the inventory)")
    lab = sub.add_parser("laboratorio", help="as tabelas por empresa-ano dos experimentos dos EUA já rodados (f)")
    lab.add_argument("arquivos", nargs="+", type=Path)
    lab.add_argument("--privados", type=Path, required=True)
    ex = sub.add_parser("excecao", help="a exceção única de 21/12/2026: os gerados declarados só no ambiente")
    ex.add_argument("arquivos", nargs="+", type=Path)
    ex.add_argument("--conjunto", required=True, help="a pasta do conjunto (por exemplo, base)")
    para = ex.add_mutually_exclusive_group(required=True)
    para.add_argument("--privados", type=Path, help="com valor por companhia: o clone do privado")
    para.add_argument("--dados-brutos", type=Path, help="sem valor por companhia: o clone do dados-brutos")
    a = ap.parse_args(argv)
    if a.o_que_guardar == "excecao":
        por_companhia = a.privados is not None
        itens = guarda_pela_excecao(a.arquivos, a.conjunto, a.privados or a.dados_brutos, por_companhia)
        for item in itens:
            print(f"guardado pela exceção: {item['situacao']}: {item['arquivo']}")
        return 0
    if a.o_que_guardar == "sec":
        for arquivo in a.arquivos:
            linha = guarda_sec(arquivo, a.privados, a.dados_brutos)
            print(f"guardado: {linha['onde']} ({linha['bytes']} bytes)")
        return 0
    if a.o_que_guardar == "laboratorio":
        for arquivo in a.arquivos:
            item = guarda_do_laboratorio(arquivo, a.privados)
            print(f"guardado: {PRIVADOS}: {item['arquivo']}; SHA-256 no inventário")
        return 0
    item = guarda_resultado(a.arquivo, a.pasta, a.privados, {"pt": a.o_que, "en": a.what})
    print(f"guardado: {PRIVADOS}: {item['arquivo']}; SHA-256 no inventário")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
