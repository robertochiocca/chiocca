"""As barreiras do laboratório dos EUA (seção 2 da proposta aprovada em 30/11/2026), conferidas no código: nada fora
dele o importa; nada dele aparece no README, no site ou na API; só a reserva abre os dados americanos; nenhum módulo
baixa nada; só a saída grava; o repositório privado nunca no GitHub Actions nem no CI; e os arquivos do laboratório
ficam fora dos registros, exceto os que o registro da confirmação dos EUA congela, que, a partir do congelamento, não
mudam (decisões de Roberto de 08/12/2026 e de 31/12/2026: os nove que fazem a conta dela e a reserva), e os oito que
fazem a conta dos dois braços do Brasil, no dia do registro deles (decisão de Roberto de 29/12/2026)."""

from __future__ import annotations

import ast
import hashlib
import json
import re
from pathlib import Path

from chiocca.base import RAIZ

LAB = RAIZ / "chiocca" / "laboratorio"
DOIS_BRACOS = RAIZ / "chiocca" / "dois_bracos"
MODULOS = sorted(LAB.rglob("*.py"))
REGISTROS = ["docs/estudo_2_codigo_congelado.json", "docs/motor_v2_codigo_congelado.json",
             "docs/eua_codigo_congelado.json", "docs/leitor_congelado.json", "docs/leitor_congelado_f1_2.json",
             "docs/estudo_2_gabarito_parte_1_congelado.json", "docs/eua_protecao_registro.json"]  # fmt: skip


def _nomes(caminho: Path) -> tuple[set[str], set[str]]:
    """Os módulos importados e os nomes e atributos usados num arquivo."""
    arvore = ast.parse(caminho.read_text(encoding="utf-8"))
    importados, usados = set(), set()
    for no in ast.walk(arvore):
        if isinstance(no, ast.Import):
            importados |= {a.name for a in no.names}
        elif isinstance(no, ast.ImportFrom):
            importados |= {f"{no.module}.{a.name}" for a in no.names} | {no.module or ""}
        elif isinstance(no, ast.Attribute):
            usados.add(no.attr)
        elif isinstance(no, ast.Name):
            usados.add(no.id)
    return importados, usados


def _rel(p: Path) -> str:
    return p.relative_to(RAIZ).as_posix()


def test_o_pacote_existe_com_a_estrutura_comum() -> None:
    nomes = {_rel(p) for p in MODULOS}
    for m in (
        "__init__",
        "reserva",
        "procedencia",
        "saida",
        "registro",
        "eua/__init__",
        "eua/__main__",
        "ficha_br",
        "reserva_br",
        "brasil/__init__",
        "brasil/__main__",
    ):
        assert f"chiocca/laboratorio/{m}.py" in nomes


def test_nada_fora_do_laboratorio_o_importa() -> None:
    """As exceções são dois códigos que chamam as funções do laboratório sem mudar nenhuma linha delas e que também
    ficam fora do produto: nada fora de cada um o importa.

    - o da confirmação dos EUA (decisão de Roberto de 08/12/2026; rascunho do pré-registro, seção 9;
      tests/test_eua_fase0.py);
    - os dois programas dos braços do Brasil, que Roberto mandou escrever em 28/12/2026 pelo rascunho do pré-registro: a
      seção 7 dele usa as funções do BR-EXP-003 e do BR-EXP-006 (`test_os_dois_bracos_ficam_fora_do_produto`)."""
    padrao = re.compile(r"chiocca\.laboratorio|from chiocca import laboratorio")
    excecoes = {RAIZ / "chiocca" / "confirmacao_eua", DOIS_BRACOS}
    fora = [p for p in (RAIZ / "chiocca").rglob("*.py") if LAB not in p.parents and not excecoes & set(p.parents)]
    fora += list((RAIZ / "scripts").rglob("*.py"))
    for pasta in ("app", "lib", "components", "tests"):
        fora += [p for p in (RAIZ / "web" / pasta).rglob("*") if p.suffix in (".ts", ".tsx", ".mjs", ".js")]
    assert [_rel(p) for p in fora if padrao.search(p.read_text(encoding="utf-8"))] == []


def test_os_dois_bracos_ficam_fora_do_produto() -> None:
    """Nenhum outro módulo importa os programas dos dois braços do Brasil, e o README, o site e a API não os citam."""
    padrao = re.compile(r"chiocca\.dois_bracos|from chiocca import [^\n]*\bdois_bracos\b")
    fora = [p for p in (RAIZ / "chiocca").rglob("*.py") if DOIS_BRACOS not in p.parents]
    assert [_rel(p) for p in fora if padrao.search(p.read_text(encoding="utf-8"))] == []
    lugares = [RAIZ / "README.md", RAIZ / "README.en.md"]
    for pasta in ("app", "lib", "components"):
        lugares += [p for p in (RAIZ / "web" / pasta).rglob("*") if p.suffix in (".ts", ".tsx", ".json")]
    assert [_rel(p) for p in lugares if re.search(r"dois[-_]bracos", p.read_text(encoding="utf-8"))] == []


def test_fora_do_readme_do_site_e_da_api() -> None:
    lugares = [RAIZ / x for x in ("README.md", "README.en.md", "chiocca/v2/api.py", "chiocca/v2/textos_readme.py")]
    for pasta in ("app", "lib", "components"):
        lugares += [p for p in (RAIZ / "web" / pasta).rglob("*") if p.suffix in (".ts", ".tsx", ".css", ".json")]
    padrao = re.compile(r"laborat|us-lab|\blab\b", re.IGNORECASE)
    assert [_rel(p) for p in lugares if padrao.search(p.read_text(encoding="utf-8"))] == []


def test_so_a_reserva_abre_os_dados_americanos() -> None:
    leituras = {"read_csv", "read_parquet", "read_table", "read_json", "le_trimestre", "entregas", "datas_dos_8k",
                "submissoes", "ZipFile"}  # fmt: skip
    for p in MODULOS:
        if p.name in ("reserva.py", "reserva_br.py"):
            continue
        importados, usados = _nomes(p)
        assert "zipfile" not in importados and not usados & leituras, _rel(p)


def test_a_reserva_do_brasil_so_le_a_base_brasileira() -> None:
    """A exceção do Brasil (ajuste 2 da aprovação de Roberto de 14/12/2026 na ficha do BR-EXP-001): a reserva do Brasil
    só lê, com `read_csv`, a tabela das empresa-anos e as contas da base brasileira montada pelo caminho do produto e,
    pela emenda de 15/12/2026, o resultado do estudo 1; não abre zip nem nada dos EUA. O lacre dela é testado em
    tests/test_laboratorio_reserva_br.py."""
    leituras = {"read_csv", "read_parquet", "read_table", "read_json", "le_trimestre", "entregas", "datas_dos_8k",
                "submissoes", "ZipFile"}  # fmt: skip
    importados, usados = _nomes(LAB / "reserva_br.py")
    assert "zipfile" not in importados and not [m for m in importados if "eua" in m.split(".")]
    assert usados & leituras == {"read_csv"}


def test_nenhum_modulo_baixa_nada() -> None:
    rede = ("urllib.request", "requests", "http", "httpx", "socket", "ftplib")  # urllib.parse só separa um endereço
    for p in MODULOS:
        importados, usados = _nomes(p)
        assert not [m for m in importados if m == "urllib" or m.startswith(rede)], _rel(p)
        assert not usados & {"baixar", "baixar_de_novo", "Cliente", "urlopen", "agente", "grava_manifesto"}, _rel(p)


def test_so_a_saida_grava() -> None:
    escrita = {"write_text", "write_bytes", "to_csv", "to_json", "to_parquet", "dump", "mkdir", "unlink", "rmtree",
               "rename", "touch", "copy", "copyfile", "copytree", "move"}  # fmt: skip
    for p in MODULOS:
        arvore = ast.parse(p.read_text(encoding="utf-8"))
        for no in ast.walk(arvore):
            if isinstance(no, ast.Call) and getattr(no.func, "attr", getattr(no.func, "id", "")) == "open":
                textos = [a.value for a in [*no.args, *(k.value for k in no.keywords if k.arg == "mode")]
                          if isinstance(a, ast.Constant) and isinstance(a.value, str)]  # fmt: skip
                modos = [m for m in textos if re.fullmatch(r"[rwxabt+]{1,3}", m)]  # o nome do arquivo não é modo
                assert all(set(m) <= {"r", "b", "t"} for m in modos), _rel(p)
        if p.name != "saida.py":
            assert not _nomes(p)[1] & escrita, _rel(p)


def test_repositorio_privado_nunca_no_actions_nem_no_ci() -> None:
    workflows = [p for p in (RAIZ / ".github").rglob("*") if p.is_file()]
    padrao = re.compile(r"chiocca-dados-privados|laboratorio|data/privado", re.IGNORECASE)
    assert workflows and [_rel(p) for p in workflows if padrao.search(p.read_text(encoding="utf-8"))] == []
    texto = (LAB / "procedencia.py").read_text(encoding="utf-8")
    assert 'VARIAVEIS_DE_CI = ("CI", "GITHUB_ACTIONS")' in texto


REGRA_DOS_REGISTROS = {
    "docs/laboratorio-eua.md": "os arquivos do laboratório ficam fora dos registros, exceto os que o registro da "
    "confirmação congela; a partir do congelamento, eles não mudam, e trabalho novo do laboratório vai para arquivos "
    "novos",
    "docs/en/us-lab.md": "the lab's files stay outside the registries, except those that the confirmation registry "
    "freezes; from the freeze on, they do not change, and new lab work goes into new files",
}
SO_A_CONTA = {  # decisão de Roberto de 31/12/2026
    "docs/laboratorio-eua.md": "o registro de SHA-256 da confirmação dos EUA inclui, do laboratório, só os arquivos "
    "que fazem a conta e a reserva",
    "docs/en/us-lab.md": "the US confirmation's SHA-256 registry includes, of the laboratory, only the files that do "
    "the calculation and the reserve",
}
REGRA_DOS_DOIS_BRACOS = {
    "docs/laboratorio-eua.md": "no dia do registro dos dois braços do Brasil, são congelados também os oito arquivos "
    "que fazem a conta deles, e nenhum outro",
    "docs/en/us-lab.md": "on the registration day of the two arms of Brazil, the eight files that do their calculation "
    "are frozen too, and no other",
}


def _shas(valor: object) -> dict[str, str]:
    """Os pares caminho → SHA-256 em qualquer nível de um registro."""
    out: dict[str, str] = {}
    if isinstance(valor, dict):
        for k, v in valor.items():
            if isinstance(v, str) and re.fullmatch(r"[0-9a-f]{64}", v):
                out[str(k)] = v
            else:
                out |= _shas(v)
    elif isinstance(valor, list):
        for v in valor:
            out |= _shas(v)
    return out


def _do_laboratorio(registro: object) -> set[str]:
    """Os arquivos do laboratório num registro, cada um com o SHA-256 de hoje."""
    lab = {c: sha for c, sha in _shas(registro).items() if c.startswith("chiocca/laboratorio/")}
    assert lab == {c: hashlib.sha256((RAIZ / c).read_bytes()).hexdigest() for c in lab}
    return set(lab)


def test_fora_dos_registros_exceto_os_da_confirmacao_e_os_dos_dois_bracos() -> None:
    """Regra de Roberto de 08/12/2026: os arquivos do laboratório ficam fora dos registros, exceto os que o registro da
    confirmação congela (desde 31/12/2026, só os que fazem a conta dela e a reserva); a partir do congelamento, eles não
    mudam, e trabalho novo do laboratório vai para arquivos novos. A segunda exceção é de 29/12/2026: o registro dos
    dois braços do Brasil, só com os arquivos que fazem a conta deles. Nenhum outro registro em docs/ cita o
    laboratório; estes dois, quando existirem, só com o SHA-256 de hoje."""
    from chiocca.confirmacao_eua import registro as da_confirmacao
    from chiocca.confirmacao_eua import reserva
    from chiocca.dois_bracos import registro as dois_bracos

    for regra in (REGRA_DOS_REGISTROS, SO_A_CONTA, REGRA_DOS_DOIS_BRACOS):
        for caminho, frase in regra.items():
            texto = (RAIZ / caminho).read_text(encoding="utf-8").replace("**", "")
            assert frase.casefold() in texto.casefold(), caminho
    confirmacao, dos_dois_bracos = _rel(reserva.REGISTRO), _rel(dois_bracos.REGISTRO)
    registros = set(REGISTROS) | {
        _rel(p) for p in (RAIZ / "docs").glob("*.json") if re.search(r"congelad|registro", p.name)
    }
    assert not {confirmacao, dos_dois_bracos} & set(REGISTROS)
    for r in sorted(registros - {confirmacao, dos_dois_bracos}):
        texto = (RAIZ / r).read_text(encoding="utf-8")
        json.loads(texto)
        assert "laboratorio" not in texto, r
    # os dois, como sairiam hoje e como estiverem depois da aprovação de Roberto
    for modulo in (da_confirmacao, dois_bracos):
        congelados = set(modulo.DO_LABORATORIO)
        assert _do_laboratorio({c: modulo.sha256_de(c) for c in modulo.fecho()}) == congelados
        if modulo.REGISTRO.exists():
            assert _do_laboratorio(json.loads(modulo.REGISTRO.read_text(encoding="utf-8"))) == congelados
