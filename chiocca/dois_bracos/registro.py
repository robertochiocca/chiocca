"""O registro de SHA-256 dos dois braços do Brasil (rascunho do pré-registro, seções 11 e 14).

**Ainda não foi usado para registrar nada.** Ele só é gravado depois que Roberto ler e aprovar o texto e os dois
programas. O registro guarda o SHA-256:
- do texto registrado, em PT e EN, e o commit dele;
- do código: o que os dois programas importam, medido num processo novo, mais este módulo (o `chiocca/v2/lacre.py`
  entra sem o bloco da abertura do estudo 2, como nos registros anteriores). Do laboratório, só entram os oito arquivos
  que fazem a conta (`DO_LABORATORIO`, decisão de Roberto de 29/12/2026). Os outros que eles importam ficam livres para
  os experimentos novos, e o único valor que a conta tira deles, o 5 da máscara, é guardado e conferido;
- das entradas fixas: o índice congelado pelo BR-EXP-008, a regra dos motivos e o requirements-lock.txt.

O carimbo é o do OpenTimestamps, como nos registros anteriores: `docs/carimbos/dois-bracos-registro.txt`, com o commit
do texto e o SHA-256 do registro, e o `.ots` dele. Antes de abrir qualquer arquivo de 2026 em diante, os dois programas
conferem tudo isso (`confere_o_congelamento`), e não só que os arquivos existem.

    python -m chiocca.dois_bracos.registro --commit HASH --data AAAA-MM-DD            # só mostra
    python -m chiocca.dois_bracos.registro --commit HASH --data AAAA-MM-DD --gravar   # só no dia do registro
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from collections.abc import Iterable, Mapping, Sequence
from datetime import date
from pathlib import Path
from typing import Any

from chiocca.base import RAIZ
from chiocca.laboratorio import saida
from chiocca.v2.estudo2.registro import sha256_registrado

REGISTRO = RAIZ / "docs" / "dois_bracos_congelado.json"  # ainda não existe: só depois da aprovação de Roberto
CARIMBO = RAIZ / "docs" / "carimbos" / "dois-bracos-registro.txt"  # idem
TEXTOS = ("docs/pre-registro-dois-bracos.md", "docs/en/two-arms-preregistration.md")  # os nomes depois do registro
ENTRADAS = ("docs/laboratorio/brasil/congelados/indice_de_pesos_aprendidos.json", "docs/regra-dos-motivos.md",
            "requirements-lock.txt")  # fmt: skip
MODULOS = ("chiocca.dois_bracos.lista", "chiocca.dois_bracos.leitura")
ESTE_MODULO = "chiocca/dois_bracos/registro.py"
LABORATORIO = "chiocca/laboratorio/"
# os arquivos do laboratório que fazem a conta dos dois braços: os quatro primeiros, a da lista e a da leitura; os
# outros, só a da leitura
DO_LABORATORIO = tuple(f"{LABORATORIO}{a}.py" for a in (
    "brasil/indice_de_pesos", "brasil/medida_unica", "brasil/br_exp_003", "eua/us_exp_006_v2",
    "brasil/br_exp_002", "brasil/br_exp_001", "eua/us_exp_005", "eua/poder_alerta"))  # fmt: skip
PRIMEIRA_LISTA = date(2027, 5, 3)
CABECALHO_OTS = b"\x00OpenTimestamps\x00\x00Proof\x00\xbf\x89\xe2\xe8\x84\xe8\x92\x94"


def _para(texto: str) -> SystemExit:
    return SystemExit(f"dois braços: {texto}")


def sha256_de(caminho: str, raiz: Path = RAIZ) -> str:
    """O SHA-256 de um arquivo: no repositório, pela função dos registros anteriores; numa árvore dos testes, o dos
    bytes."""
    if raiz.resolve() == RAIZ.resolve():
        return sha256_registrado(caminho)
    return hashlib.sha256((raiz / caminho).read_bytes()).hexdigest()


def importados(modulos: Sequence[str] = MODULOS, raiz: Path = RAIZ) -> set[str]:
    """Os arquivos do pacote chiocca que os dois programas importam, num processo novo."""
    codigo = (
        "import sys\n"
        f"for m in {list(modulos)!r}: __import__(m)\n"
        "for n, m in sorted(sys.modules.items()):\n"
        "    f = getattr(m, '__file__', None)\n"
        "    if f and (n == 'chiocca' or n.startswith('chiocca.')): print(f)\n"
    )
    feito = subprocess.run([sys.executable, "-c", codigo], cwd=raiz, capture_output=True, text=True, check=True)
    return {Path(x).resolve().relative_to(raiz.resolve()).as_posix() for x in feito.stdout.splitlines()}


def fecho(modulos: Sequence[str] = MODULOS, raiz: Path = RAIZ) -> list[str]:
    """O código que entra no registro: os importados, menos os do laboratório que não fazem a conta, e este módulo."""
    arquivos = importados(modulos, raiz)
    fora = {a for a in arquivos if a.startswith(LABORATORIO)} - set(DO_LABORATORIO)
    return sorted(arquivos - fora | {ESTE_MODULO})


def versao_do_python() -> str:
    return f"{sys.version_info[0]}.{sys.version_info[1]}"


def calcula(commit_do_texto: str, congelado_em: str, raiz: Path = RAIZ, codigo: Iterable[str] | None = None
            ) -> dict[str, Any]:  # fmt: skip
    """O registro, com o commit do texto e a data dados; não grava nada."""
    if not re.fullmatch(r"[0-9a-f]{40}", commit_do_texto):
        raise ValueError(f"o commit do texto tem de ser o hash inteiro: {commit_do_texto!r}")
    if date.fromisoformat(congelado_em) >= PRIMEIRA_LISTA:
        raise ValueError(f"o registro é antes da primeira lista ({PRIMEIRA_LISTA}): {congelado_em}")
    if faltam := [t for t in TEXTOS if not (raiz / t).is_file()]:
        raise _para(f"o texto ainda não foi registrado: falta {', '.join(faltam)}")
    arquivos = fecho(raiz=raiz) if codigo is None else sorted(set(codigo))
    return {
        "o_que_e": "registro de SHA-256 dos dois braços do Brasil: o texto, os dois programas e as entradas fixas",
        "commit_do_texto": commit_do_texto, "congelado_em": congelado_em, "python": versao_do_python(),
        "mascara": saida.MINIMO_DE_COMPANHIAS,
        "textos": {t: sha256_de(t, raiz) for t in TEXTOS},
        "entradas": {e: sha256_de(e, raiz) for e in ENTRADAS},
        "codigo": {c: sha256_de(c, raiz) for c in arquivos},
    }  # fmt: skip


def grava(r: Mapping[str, Any], destino: Path = REGISTRO, raiz: Path = RAIZ) -> None:
    if destino.exists():
        raise _para(f"{destino.name} já existe e não é sobrescrito")
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def carimbo_de(registro: Path) -> Path:
    return registro.parent / "carimbos" / CARIMBO.name


def ots_de(carimbo: Path) -> Path:
    return carimbo.with_name(carimbo.name + ".ots")


def texto_do_carimbo(r: Mapping[str, Any], registro: Path, dia: date) -> str:
    """O arquivo carimbado: o commit do texto e o SHA-256 do registro, que já traz o dos textos e o do código."""
    sha = hashlib.sha256(registro.read_bytes()).hexdigest()
    return (
        f"# Os dois braços do Brasil: registro carimbado com o OpenTimestamps em {dia:%d/%m/%Y}\n"
        f"{r['commit_do_texto']}  commit do texto registrado\n"
        f"{sha}  docs/{registro.name}\n"
    )


def confere(registro: Path = REGISTRO, raiz: Path = RAIZ) -> dict[str, Any]:
    """Cada arquivo registrado, o Python e a máscara são os do registro. Devolve o registro."""
    r: dict[str, Any] = json.loads(registro.read_text(encoding="utf-8"))
    if r["python"] != versao_do_python():
        raise _para(f"os programas usam o Python {r['python']}, o do registro; este é o {versao_do_python()}")
    if r["mascara"] != saida.MINIMO_DE_COMPANHIAS:
        raise _para(f"a máscara do registro é {r['mascara']}, e a de hoje, {saida.MINIMO_DE_COMPANHIAS}")
    arquivos = {**r["textos"], **r["entradas"], **r["codigo"]}
    mudaram = sorted(c for c, h in arquivos.items() if not (raiz / c).is_file() or sha256_de(c, raiz) != h)
    if mudaram:
        raise _para(f"arquivos diferentes do registro: {mudaram[:10]}")
    return r


def confere_o_congelamento(registro: Path = REGISTRO, raiz: Path = RAIZ) -> dict[str, Any]:
    """O que os dois programas conferem antes de abrir qualquer arquivo de 2026 em diante: o registro e o carimbo
    existem, nada mudou desde o registro, e o carimbo é o dele."""
    carimbo = carimbo_de(registro)
    if not (registro.is_file() and carimbo.is_file() and ots_de(carimbo).is_file()):
        raise _para("o texto e os programas ainda não estão registrados e carimbados; nada foi aberto")
    r = confere(registro, raiz)
    prova, n = ots_de(carimbo).read_bytes(), len(CABECALHO_OTS)
    digest = hashlib.sha256(carimbo.read_bytes()).digest()
    if not (prova.startswith(CABECALHO_OTS) and prova[n : n + 2] == b"\x01\x08" and prova[n + 2 : n + 34] == digest):
        raise _para(f"{ots_de(carimbo).name} não é o carimbo de {carimbo.name}")
    esperada = f"{hashlib.sha256(registro.read_bytes()).hexdigest()}  docs/{registro.name}"
    if esperada not in carimbo.read_text(encoding="utf-8").splitlines():
        raise _para(f"{registro.name} está diferente do carimbado")
    return r


def main(argv: Sequence[str] | None = None) -> None:
    p = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    p.add_argument("--commit", required=True, help="o hash inteiro do commit do texto registrado")
    p.add_argument("--data", required=True, help="a data do registro, AAAA-MM-DD")
    p.add_argument("--gravar", action="store_true", help="grava o registro (só no dia do registro)")
    a = p.parse_args(argv)
    r = calcula(a.commit, a.data)
    if a.gravar:
        grava(r)
    print(json.dumps(r, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
