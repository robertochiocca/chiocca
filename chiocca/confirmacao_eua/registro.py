"""O registro de SHA-256 da confirmação dos EUA (rascunho do pré-registro, seções 4 e 9.2, item 6; lista de
verificação do congelamento, `docs/confirmacao-eua-congelamento.md`, seções 1 a 3).

Este módulo gera e confere o registro, mas não foi executado para gravar o registro de verdade: nada é congelado nem
carimbado antes de 31/03/2027 e da aprovação de Roberto. O registro guarda, como o do estudo dos EUA
(`chiocca.eua.registro`):
- `pre_registro`: o texto registrado em PT e o hash do commit de registro;
- `congelado_em`, `prazo` (31/03/2027) e `primeira_leitura` (a data da primeira análise, `analises.ANALISES`);
- `python` e `requirements_lock_sha256`;
- `codigo`: o que o comando do cálculo importa (`chiocca.confirmacao_eua.comando`, que importa o cálculo, os downloads
  e o relatório), medido num processo novo, mais este módulo; o `chiocca/v2/lacre.py` entra sem o bloco da abertura,
  como nos registros anteriores (`sha256_registrado`, pelo registro do estudo dos EUA). Do laboratório, só entram os
  arquivos que fazem a conta (`DA_CONTA`, decisão de Roberto de 31/12/2026) e a reserva dele. Ela não faz a conta, mas
  é o único arquivo do laboratório que abre os dados americanos: no registro, se ela mudar, a confirmação recusa rodar;
- `minimo_de_companhias`: o único valor que a conta tira de um arquivo do laboratório fora do registro, o 5 de
  `chiocca/laboratorio/saida.py`: no R2a, os setores com menos companhias do que isso vão juntos para "outros";
- `entradas_versionadas`: os arquivos versionados que o cálculo lê ou que o anexo A do texto cita: a referência de
  cobertura de 2020 a 2024, o manifesto do estudo (decisão de Roberto de 08/12/2026), o resultado registrado do estudo
  dos EUA (as planejadas), a simulação sequencial (a fração esperada) e a calibração (os fatores de escala);
- `registros_anteriores`: o SHA-256 dos registros do v1, do v2 e do estudo dos EUA, só para conferência.

Antes de gravar (`confere_antes_de_gravar`), cada arquivo que também está num registro anterior tem de ter o SHA-256
dele, e cada arquivo da tabela do anexo A do texto registrado tem de estar no registro com o SHA-256 da tabela. A
gravação (`grava`) só aceita um commit de registro que já traga o texto registrado, que ainda não existe, e nunca
sobrescreve um registro. A conferência (`confere`) compara o registro gravado com os arquivos e o Python de agora.

O carimbo é um só, como no estudo dos EUA (decisão de Roberto de 08/12/2026):
`docs/carimbos/confirmacao-eua-registro.txt` (`texto_do_carimbo`: o hash do commit de registro, o SHA-256 do texto
registrado em PT e o SHA-256 do registro de código) e o `.ots` dele. Antes de abrir qualquer dado reservado, de
baixar e de escrever nas pastas da confirmação, o cálculo confere o registro inteiro e esse carimbo
(`confere_congelamento`), e não só que eles existem.

Uso: python -m chiocca.confirmacao_eua.registro --commit <hash> --data <AAAA-MM-DD>            (só mostra)
     python -m chiocca.confirmacao_eua.registro --commit <hash> --data <AAAA-MM-DD> --gravar   (só no congelamento)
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
from chiocca.confirmacao_eua import analises
from chiocca.eua import registro as registro_dos_eua
from chiocca.laboratorio import saida

REGISTRO = RAIZ / "docs" / "confirmacao_eua_codigo_congelado.json"  # ainda não existe: só no congelamento
CARIMBO = RAIZ / "docs" / "carimbos" / "confirmacao-eua-registro.txt"  # ainda não existe: só no congelamento
CABECALHO_OTS = b"\x00OpenTimestamps\x00\x00Proof\x00\xbf\x89\xe2\xe8\x84\xe8\x92\x94"
ROTULO_DO_COMMIT = "registro do pré-registro da confirmação dos EUA"
TEXTO_REGISTRADO = "docs/pre-registro-confirmacao-eua.md"  # o nome do texto depois do registro (lista, seção 4)
RASCUNHO = "docs/pre-registro-confirmacao-eua-rascunho.md"
PRAZO = "2027-03-31"
PRIMEIRA_LEITURA = min(a.data_do_calculo for a in analises.ANALISES.values()).isoformat()
MODULOS = ("chiocca.confirmacao_eua.comando",)  # importa o cálculo, os downloads e o relatório
ESTE_MODULO = "chiocca/confirmacao_eua/registro.py"
LABORATORIO = "chiocca/laboratorio/"
DA_CONTA = tuple(f"{LABORATORIO}{a}.py" for a in (
    "eua/us_exp_005", "eua/poder_alerta", "eua/poder_sequencial", "eua/poder_r2a", "eua/us_exp_006_v2",
    "eua/us_exp_006", "eua/us_exp_008", "eua/eua_03", "procedencia"))  # fmt: skip
DO_LABORATORIO = (*DA_CONTA, f"{LABORATORIO}reserva.py")
ENTRADAS = (
    "docs/confirmacao_eua_referencia_cobertura.json",
    "data/eua_manifesto.csv",
    "docs/eua_resultado.json",
    "docs/laboratorio/resultados/PODER-SEQUENCIAL-v1.json",
    "docs/laboratorio/resultados/PODER-CALIBRACAO-v1.json",
)
REGISTROS_ANTERIORES = (
    "docs/estudo_2_codigo_congelado.json",
    "docs/motor_v2_codigo_congelado.json",
    "docs/eua_codigo_congelado.json",
)
LOCK = "requirements-lock.txt"
O_QUE_E = (
    "registro de SHA-256 da confirmação dos EUA (rascunho do pré-registro, seções 4 e 9.2; lista de verificação do "
    "congelamento): o teste do congelamento falha com qualquer mudança; o lacre entra sem o bloco da abertura"
)
LINHA_DA_TABELA = re.compile(r"^\| [^|\n]+ \| `([^`]+)` \| `([0-9a-f]{7})` \| `([0-9a-f]{64})` \|$", re.M)


def sha256_de(caminho: str, raiz: Path = RAIZ) -> str:
    """O SHA-256 de um arquivo: no repositório, pela função dos registros anteriores (`sha256_registrado`, a mesma do
    registro do estudo dos EUA: o lacre sem o bloco da abertura); numa árvore sintética dos testes, o dos bytes."""
    if raiz.resolve() == RAIZ.resolve():
        return registro_dos_eua.sha256_registrado(caminho)
    return hashlib.sha256((raiz / caminho).read_bytes()).hexdigest()


def importados(modulos: Sequence[str] = MODULOS, raiz: Path = RAIZ) -> set[str]:
    """Os arquivos do pacote chiocca carregados ao importar os módulos, num processo novo."""
    codigo = (
        "import sys\n"
        f"for m in {list(modulos)!r}: __import__(m)\n"
        "for n, m in sorted(sys.modules.items()):\n"
        "    f = getattr(m, '__file__', None)\n"
        "    if n == 'chiocca' or n.startswith('chiocca.'): print(f)\n"
    )
    feito = subprocess.run([sys.executable, "-c", codigo], cwd=raiz, capture_output=True, text=True, check=True)
    return {Path(x).resolve().relative_to(raiz.resolve()).as_posix() for x in feito.stdout.split()}


def fecho(modulos: Sequence[str] = MODULOS, raiz: Path = RAIZ) -> list[str]:
    """O código do registro: os importados, menos os do laboratório fora de `DO_LABORATORIO`, mais este módulo."""
    arquivos = importados(modulos, raiz)
    fora = {a for a in arquivos if a.startswith(LABORATORIO)} - set(DO_LABORATORIO)
    return sorted(arquivos - fora | {ESTE_MODULO})


def versao_do_python() -> str:
    return f"{sys.version_info[0]}.{sys.version_info[1]}"


def calcular(
    commit_de_registro: str,
    congelado_em: str,
    raiz: Path = RAIZ,
    codigo: Iterable[str] | None = None,
    texto: str = TEXTO_REGISTRADO,
) -> dict[str, Any]:
    """O registro, com o commit de registro do texto e a data do congelamento dados; não grava nada."""
    if not re.fullmatch(r"[0-9a-f]{40}", commit_de_registro):
        raise ValueError(f"o commit de registro tem de ser o hash inteiro: {commit_de_registro!r}")
    if not date.fromisoformat(congelado_em) <= date.fromisoformat(PRAZO) < date.fromisoformat(PRIMEIRA_LEITURA):
        raise ValueError(f"o congelamento é até {PRAZO}, antes de {PRIMEIRA_LEITURA}: {congelado_em}")
    arquivos = fecho(raiz=raiz) if codigo is None else sorted(set(codigo))
    return {
        "o_que_e": O_QUE_E,
        "pre_registro": {"arquivo": texto, "commit_de_registro": commit_de_registro},
        "congelado_em": congelado_em,
        "prazo": PRAZO,
        "primeira_leitura": PRIMEIRA_LEITURA,
        "python": versao_do_python(),
        "requirements_lock_sha256": sha256_de(LOCK, raiz),
        "minimo_de_companhias": saida.MINIMO_DE_COMPANHIAS,
        "registros_anteriores": {c: sha256_de(c, raiz) for c in REGISTROS_ANTERIORES},
        "entradas_versionadas": {c: sha256_de(c, raiz) for c in ENTRADAS},
        "codigo": {c: sha256_de(c, raiz) for c in arquivos},
    }


def arquivos_registrados(r: Mapping[str, Any]) -> dict[str, str]:
    """Cada arquivo do registro com o SHA-256 dele: o código, as entradas e os registros anteriores."""
    return {**r["registros_anteriores"], **r["entradas_versionadas"], **r["codigo"]}


def dos_registros_anteriores(raiz: Path = RAIZ) -> dict[str, str]:
    """Os arquivos dos registros do v1, do v2 e do estudo dos EUA, com o SHA-256 gravado em cada um."""
    out: dict[str, str] = {}
    for caminho in REGISTROS_ANTERIORES:
        r = json.loads((raiz / caminho).read_text(encoding="utf-8"))
        for conjunto in r.get("conjuntos", {}).values():
            out.update(conjunto)
        for chave in ("codigo", "exemplo_calculado_a_mao", "entradas_versionadas"):
            out.update(r.get(chave, {}))
    return out


def da_tabela_do_texto(texto: str) -> dict[str, str]:
    """Os arquivos da tabela do anexo A do texto (o quê, arquivo, commit, SHA-256), com o SHA-256 de cada um."""
    linhas = LINHA_DA_TABELA.findall(texto)
    if not linhas:
        raise SystemExit("registro da confirmação: o texto não traz a tabela do anexo A")
    return {arquivo: sha for arquivo, _, sha in linhas}


def confere_antes_de_gravar(r: Mapping[str, Any], texto: str, raiz: Path = RAIZ) -> None:
    """Recusa o registro com um arquivo diferente do registro anterior que também o traz, ou com um arquivo da tabela
    do anexo A do texto registrado fora do registro ou com outro SHA-256."""
    meus = arquivos_registrados(r)
    anteriores = dos_registros_anteriores(raiz)
    diferentes = sorted(c for c in set(meus) & set(anteriores) if meus[c] != anteriores[c])
    if diferentes:
        raise SystemExit(f"registro da confirmação: diferente dos registros anteriores: {diferentes}")
    tabela = da_tabela_do_texto(texto)
    fora = sorted(set(tabela) - set(meus))
    if fora:
        raise SystemExit(f"registro da confirmação: arquivos do anexo A fora do registro: {fora}")
    outros = sorted(c for c in tabela if meus[c] != tabela[c])
    if outros:
        raise SystemExit(f"registro da confirmação: SHA-256 diferente da tabela do anexo A: {outros}")


def no_commit(commit: str, caminho: str, raiz: Path = RAIZ) -> str | None:
    """O texto de um arquivo num commit, ou None se ele não existe nesse commit."""
    p = subprocess.run(["git", "show", f"{commit}:{caminho}"], cwd=raiz, capture_output=True)
    return p.stdout.decode("utf-8") if p.returncode == 0 else None


def grava(r: Mapping[str, Any], destino: Path = REGISTRO, raiz: Path = RAIZ) -> None:
    """Grava o registro, só no congelamento: o commit de registro tem de trazer o texto registrado (não o rascunho), a
    conferência antes de gravar tem de passar, e um registro já gravado nunca é sobrescrito."""
    if destino.exists():
        raise SystemExit(f"registro da confirmação: {destino.name} já existe e não é sobrescrito")
    p = r["pre_registro"]
    if p["arquivo"] != TEXTO_REGISTRADO:
        raise SystemExit(f"registro da confirmação: o texto registrado é {TEXTO_REGISTRADO}, não {p['arquivo']}")
    texto = no_commit(p["commit_de_registro"], p["arquivo"], raiz)
    if texto is None:
        raise SystemExit(f"registro da confirmação: o texto não foi registrado ({p['arquivo']} fora do commit)")
    confere_antes_de_gravar(r, texto, raiz)
    destino.write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def confere(registro: Path = REGISTRO, raiz: Path = RAIZ) -> dict[str, Any]:
    """O registro gravado tem de existir, o Python e o mínimo de companhias têm de ser os dele, e cada arquivo
    registrado (o código, as entradas, os registros anteriores e o lock) tem de ter o SHA-256 gravado. Devolve o
    registro."""
    if not registro.exists():
        raise SystemExit(f"registro da confirmação: o código ainda não foi congelado (sem {registro.name})")
    r: dict[str, Any] = json.loads(registro.read_text(encoding="utf-8"))
    campos = {
        "pre_registro",
        "python",
        "requirements_lock_sha256",
        "minimo_de_companhias",
        "registros_anteriores",
        "entradas_versionadas",
        "codigo",
    }
    if campos - set(r):
        raise SystemExit(f"registro da confirmação: registro incompleto, sem {sorted(campos - set(r))}")
    if r["python"] != versao_do_python():
        raise SystemExit(f"registro da confirmação: o cálculo usa o Python {r['python']} (registro de congelamento)")
    if (minimo := r["minimo_de_companhias"]) != saida.MINIMO_DE_COMPANHIAS:
        raise SystemExit(
            f"registro da confirmação: o mínimo de companhias do registro é {minimo}, e o de hoje, "
            f"{saida.MINIMO_DE_COMPANHIAS} (chiocca/laboratorio/saida.py)"
        )
    arquivos = {**arquivos_registrados(r), LOCK: r["requirements_lock_sha256"]}
    faltam = sorted(c for c in arquivos if not (raiz / c).is_file())
    diferentes = sorted(c for c in set(arquivos) - set(faltam) if sha256_de(c, raiz) != arquivos[c])
    if faltam or diferentes:
        raise SystemExit(f"registro da confirmação: arquivos diferentes do registro: {(faltam + diferentes)[:10]}")
    return r


def carimbo_de(registro: Path) -> Path:
    """O carimbo de um registro: `carimbos/confirmacao-eua-registro.txt` na pasta do registro (o `.ots` ao lado)."""
    return registro.parent / "carimbos" / CARIMBO.name


def ots_de(carimbo: Path) -> Path:
    return carimbo.with_name(carimbo.name + ".ots")


def congelado(registro: Path = REGISTRO) -> bool:
    """Se o registro, o carimbo e o `.ots` existem; o resto da conferência está em `confere_congelamento`."""
    carimbo = carimbo_de(registro)
    return registro.is_file() and carimbo.is_file() and ots_de(carimbo).is_file()


def texto_do_carimbo(
    commit_de_registro: str,
    sha_do_texto: str,
    sha_do_registro: str,
    dia: date,
    registro: str = "docs/confirmacao_eua_codigo_congelado.json",
) -> str:
    """O arquivo carimbado, no formato dos carimbos anteriores (`docs/carimbos/eua-registro.txt`)."""
    return (
        f"# Confirmação dos EUA: registro carimbado com o OpenTimestamps em {dia:%d/%m/%Y}\n"
        "# Commit de registro do texto (git rev-parse):\n"
        f"{commit_de_registro}  {ROTULO_DO_COMMIT}\n"
        "# SHA-256 do texto registrado em PT, como está no commit de registro"
        " (git show <commit>:<arquivo> | sha256sum):\n"
        f"{sha_do_texto}  {TEXTO_REGISTRADO}\n"
        "# SHA-256 do registro de código, como está no commit do congelamento:\n"
        f"{sha_do_registro}  {registro}\n"
    )


def le_carimbo_texto(texto: str) -> tuple[str, dict[str, str]]:
    """O commit de registro e o SHA-256 de cada arquivo carimbado, do texto do carimbo."""
    linhas = [x.split("  ", 1) for x in texto.splitlines() if x and not x.startswith("#")]
    if not linhas or any(len(x) != 2 for x in linhas):
        raise SystemExit("registro da confirmação: o carimbo está fora do formato")
    return linhas[0][0], {c: h for h, c in linhas[1:]}


def confere_carimbo(registro: Path, r: Mapping[str, Any]) -> None:
    """O `.ots` guarda o SHA-256 do arquivo carimbado (como nos testes dos carimbos anteriores), e o arquivo carimbado
    traz o commit de registro do registro, o texto registrado e o SHA-256 do registro como ele está agora."""
    carimbo = carimbo_de(registro)
    prova, n = ots_de(carimbo).read_bytes(), len(CABECALHO_OTS)
    digest = hashlib.sha256(carimbo.read_bytes()).digest()
    if not (prova.startswith(CABECALHO_OTS) and prova[n : n + 2] == b"\x01\x08" and prova[n + 2 : n + 34] == digest):
        raise SystemExit(f"registro da confirmação: {ots_de(carimbo).name} não é o carimbo de {carimbo.name}")
    commit, shas = le_carimbo_texto(carimbo.read_text(encoding="utf-8"))
    if commit != r["pre_registro"]["commit_de_registro"] or r["pre_registro"]["arquivo"] not in shas:
        raise SystemExit("registro da confirmação: o carimbo não é o do commit de registro do texto")
    do_registro = [h for c, h in shas.items() if Path(c).name == registro.name]
    if do_registro != [hashlib.sha256(registro.read_bytes()).hexdigest()]:
        raise SystemExit(f"registro da confirmação: {registro.name} diferente do carimbado")


def confere_congelamento(registro: Path = REGISTRO, raiz: Path = RAIZ) -> dict[str, Any]:
    """Antes de ler qualquer dado reservado: o registro e o carimbo existem, cada arquivo registrado e o Python batem
    com o registro (`confere`), e o carimbo é o do registro (`confere_carimbo`). Devolve o registro."""
    if not congelado(registro):
        raise SystemExit("registro da confirmação: o texto e o código ainda não estão registrados e carimbados")
    r = confere(registro, raiz)
    confere_carimbo(registro, r)
    return r


def main(argv: Sequence[str] | None = None) -> None:
    p = argparse.ArgumentParser(prog="python -m chiocca.confirmacao_eua.registro", description=__doc__.splitlines()[0])
    p.add_argument("--commit", required=True, help="o hash inteiro do commit de registro do texto")
    p.add_argument("--data", required=True, help="a data do congelamento, AAAA-MM-DD")
    p.add_argument("--gravar", action="store_true", help="grava o registro (só no congelamento)")
    a = p.parse_args(argv)
    r = calcular(a.commit, a.data)
    if a.gravar:
        grava(r)
    print(json.dumps(r, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
