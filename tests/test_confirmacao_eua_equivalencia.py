"""Os arquivos do laboratório citados pelo commit atual no anexo A do rascunho do pré-registro da confirmação dos EUA
(decisão de Roberto de 08/12/2026): em `us_exp_005.py`, `us_exp_006_v2.py` e `us_exp_008.py`, o diff desde o commit do
resultado mudou só texto de relatório (a tabela da seção 6 da lista de verificação, refeita aqui a partir do Git,
definição por definição pela árvore sintática), e as funções chamadas pela confirmação dão a mesma saída nos dois
commits, em dados sintéticos. Precisa do histórico do Git (o CI clona com fetch-depth: 0)."""

from __future__ import annotations

import ast
import hashlib
import re
import subprocess
import sys
import types
from collections.abc import Iterator
from typing import Any

import numpy as np
import pandas as pd
import pytest

from chiocca.base import RAIZ
from chiocca.confirmacao_eua import calculo
from tests.test_confirmacao_eua_calculo import FINAL, INTER, POUCAS, _no_intervalo, _tabela
from tests.test_laboratorio_us_exp_006_v2 import _contas
from tests.test_laboratorio_us_exp_008 import _valores

PT = RAIZ / "docs" / "pre-registro-confirmacao-eua-rascunho.md"
EN = RAIZ / "docs" / "en" / "us-confirmation-preregistration-draft.md"
LISTA = {
    "pt": RAIZ / "docs" / "confirmacao-eua-congelamento.md",
    "en": RAIZ / "docs" / "en" / "us-confirmation-freeze-checklist.md",
}
PASTA = "chiocca/laboratorio/eua"
# arquivo: (o commit do resultado, o commit atual, o nome do módulo dentro de calculo.py)
ARQUIVOS = {
    "us_exp_005.py": ("e664e85", "771813d", "e5"),
    "us_exp_006_v2.py": ("c8e40fe", "3b52f57", "v2"),
    "us_exp_008.py": ("7ae0257", "0dd7115", "e8"),
}
T, T1 = "20201231", "20191231"


def _git(*args: str) -> str:
    r = subprocess.run(["git", *args], cwd=RAIZ, capture_output=True, text=True)
    if r.returncode != 0:
        pytest.fail(f"git {' '.join(args)}: {r.stderr.strip()} (o teste precisa do histórico inteiro do Git)")
    return r.stdout


def _fonte(commit: str, arquivo: str) -> str:
    return _git("show", f"{commit}:{PASTA}/{arquivo}")


def _definicoes(fonte: str) -> dict[str, ast.AST]:
    """As definições do nível de cima de um arquivo, pelo nome: funções, classes, atribuições, importações, a
    docstring do módulo (`__doc__`) e o bloco `if __name__ == "__main__"` (`__main__`)."""
    out: dict[str, ast.AST] = {}
    for i, no in enumerate(ast.parse(fonte).body):
        if i == 0 and isinstance(no, ast.Expr) and isinstance(no.value, ast.Constant):
            out["__doc__"] = no
        elif isinstance(no, (ast.FunctionDef, ast.ClassDef)):
            out[no.name] = no
        elif isinstance(no, (ast.Assign, ast.AnnAssign)):
            alvos = no.targets if isinstance(no, ast.Assign) else [no.target]
            out |= {x.id: no for a in alvos for x in ast.walk(a) if isinstance(x, ast.Name)}
        elif isinstance(no, ast.If):
            out["__main__"] = no
        elif isinstance(no, (ast.Import, ast.ImportFrom)):
            out |= {f"import {a.asname or a.name}": no for a in no.names}
        else:
            pytest.fail(f"definição sem nome no nível de cima: {ast.dump(no)[:80]}")
    return out


def _mudaram(arquivo: str) -> tuple[set[str], set[str]]:
    """As definições novas e as mudadas desde o commit do resultado (nenhuma foi removida)."""
    resultado, atual, _ = ARQUIVOS[arquivo]
    antes, depois = _definicoes(_fonte(resultado, arquivo)), _definicoes(_fonte(atual, arquivo))
    assert set(antes) <= set(depois), arquivo
    mudadas = {k for k in antes if ast.dump(antes[k]) != ast.dump(depois[k])}
    return set(depois) - set(antes), mudadas


def _chamadas() -> dict[str, set[str]]:
    """O que calculo.py usa de cada módulo do laboratório (pelo nome com que ele o importa)."""
    arvore = ast.parse((RAIZ / "chiocca" / "confirmacao_eua" / "calculo.py").read_text(encoding="utf-8"))
    apelidos = {a: arquivo for arquivo, (_, _, a) in ARQUIVOS.items()}
    out: dict[str, set[str]] = {arquivo: set() for arquivo in ARQUIVOS}
    for no in ast.walk(arvore):
        if isinstance(no, ast.Attribute) and isinstance(no.value, ast.Name) and no.value.id in apelidos:
            out[apelidos[no.value.id]].add(no.attr)
    return out


def _fechamento(defs: dict[str, ast.AST], nomes: set[str]) -> set[str]:
    """Os nomes e tudo o que as definições deles usam dentro do arquivo, de novo e de novo."""
    feito: set[str] = set()
    fila = list(nomes)
    while fila:
        n = fila.pop()
        if n in feito or n not in defs:
            continue
        feito.add(n)
        fila += [x.id for x in ast.walk(defs[n]) if isinstance(x, ast.Name)]
    return feito


def _diferencas(lista: str) -> dict[str, tuple[str, str, str, set[str], set[str]]]:
    """As linhas da tabela da seção 6 da lista de verificação: commits, linhas (+ e −), o que mudou e o que a
    confirmação chama."""
    secao = lista[lista.index("\n## 6. ") : lista.index("\n## 7. ")]
    out = {}
    for linha in secao.splitlines():
        m = re.fullmatch(r"\| `(us_exp_\w+\.py)` \| `(\w{7})` \| `(\w{7})` \| \+(\d+) −(\d+) \| (.+) \| (.+) \|", linha)
        if m:
            nomes = [set(re.findall(r"`([^`]+)`", m.group(i))) for i in (6, 7)]
            out[m.group(1)] = (m.group(2), m.group(3), f"{m.group(4)}\t{m.group(5)}", nomes[0], nomes[1])
    return out


def test_os_commits_atuais_do_anexo_a_e_a_tabela_das_diferencas_refeita_do_git() -> None:
    chamadas = _chamadas()
    assert chamadas == {
        "us_exp_005.py": {"decis", "dr_nos_decis"},
        "us_exp_006_v2.py": {"r2a", "z2", "RETIDOS", "EBIT", "IMPOSTO"},
        "us_exp_008.py": {"calcula_variantes", "CANDIDATAS", "TAGS"},
    }
    for lingua, caminho in (("pt", PT), ("en", EN)):
        texto = caminho.read_text(encoding="utf-8")
        diferencas = _diferencas(LISTA[lingua].read_text(encoding="utf-8"))
        assert set(diferencas) == set(ARQUIVOS), lingua
        for arquivo, (resultado, atual, _) in ARQUIVOS.items():
            caminho_do_arquivo = f"{PASTA}/{arquivo}"
            # nada mudou no arquivo depois do commit atual, e o anexo A cita esse commit com o SHA-256 de hoje
            # pelo hash completo: o curto do Git cresce com o número de objetos do clone (7 aqui, 8 no CI)
            completo = _git("log", "-1", "--format=%H", "--", caminho_do_arquivo).strip()
            assert len(atual) >= 7 and completo.startswith(atual), arquivo
            sha = hashlib.sha256((RAIZ / caminho_do_arquivo).read_bytes()).hexdigest()
            assert f"| `{caminho_do_arquivo}` | `{atual}` | `{sha}` |" in texto, (lingua, arquivo)
            numstat = _git("diff", "--numstat", resultado, atual, "--", caminho_do_arquivo).split("\t")[:2]
            novas, mudadas = _mudaram(arquivo)
            assert diferencas[arquivo] == (resultado, atual, "\t".join(numstat), novas | mudadas, chamadas[arquivo])


def test_nada_do_que_a_confirmacao_chama_mudou_desde_o_commit_do_resultado() -> None:
    for arquivo, (resultado, atual, _) in ARQUIVOS.items():
        novas, mudadas = _mudaram(arquivo)
        usadas = _fechamento(_definicoes(_fonte(atual, arquivo)), _chamadas()[arquivo])
        assert usadas >= _chamadas()[arquivo], arquivo
        assert not usadas & (novas | mudadas), (arquivo, usadas & (novas | mudadas))
        assert not any(n.startswith("import ") for n in novas | mudadas), arquivo  # nenhuma importação mudou


@pytest.fixture(scope="module")
def versoes() -> Iterator[dict[str, dict[str, types.ModuleType]]]:
    """Cada arquivo nos dois commits, como módulos separados (o atual é também o de hoje, conferido acima)."""
    out: dict[str, dict[str, types.ModuleType]] = {}
    nomes = []
    for arquivo, (resultado, atual, apelido) in ARQUIVOS.items():
        out[apelido] = {}
        for papel, commit in (("resultado", resultado), ("atual", atual)):
            nome = f"_equivalencia_{commit}_{arquivo[:-3]}"
            mod = types.ModuleType(nome)
            mod.__file__ = str(RAIZ / PASTA / arquivo)
            sys.modules[nome] = mod  # as dataclasses procuram o módulo pelo nome
            nomes.append(nome)
            exec(compile(_fonte(commit, arquivo), f"{commit}:{PASTA}/{arquivo}", "exec"), mod.__dict__)
            out[apelido][papel] = mod
    yield out
    for nome in nomes:
        sys.modules.pop(nome, None)


def _iguais(a: Any, b: Any) -> None:
    if isinstance(a, pd.DataFrame):
        pd.testing.assert_frame_equal(a, b)
    elif isinstance(a, np.ndarray):
        np.testing.assert_array_equal(a, b)
    else:
        assert a == b or (isinstance(a, float) and np.isnan(a) and np.isnan(b))


def test_decis_e_dr_nos_decis_dao_a_mesma_saida(versoes: dict[str, dict[str, types.ModuleType]]) -> None:
    rng = np.random.default_rng(20270430)
    n = 600
    s = pd.DataFrame({"exercicio": rng.integers(2018, 2023, n), "alavancagem": rng.uniform(0, 2, n)})
    s.loc[rng.uniform(size=n) < 0.1, "alavancagem"] = np.nan
    alerta, y = rng.uniform(size=n) < 0.2, rng.uniform(size=n) < 0.05
    idx = [np.arange(n), *(rng.integers(n, size=n) for _ in range(20))]  # as mesmas reamostragens nas duas versões
    saidas = {}
    for papel, e5 in versoes["e5"].items():
        dec = e5.decis(s, "alavancagem")
        f, fora = e5.dr_nos_decis(dec, alerta, y)
        saidas[papel] = (dec, [f(i) for i in idx], fora())
    _iguais(saidas["resultado"][0], saidas["atual"][0])
    assert saidas["resultado"][1:] == saidas["atual"][1:]
    assert len(set(saidas["atual"][1])) > 1  # as reamostragens mudam a DR: a comparação não é trivial


def test_r2a_z2_e_as_tags_dao_a_mesma_saida(versoes: dict[str, dict[str, types.ModuleType]]) -> None:
    antes, depois = versoes["v2"]["resultado"], versoes["v2"]["atual"]
    assert (antes.RETIDOS, antes.EBIT, antes.IMPOSTO) == (depois.RETIDOS, depois.EBIT, depois.IMPOSTO)
    rng = np.random.default_rng(7)
    contas = ("ativo_total", "ativo_circulante", "passivo_circulante", "patrimonio_liquido", "passivo_total",
              "fornecedores", "custo_vendas", "lucro_liquido", "despesas_financeiras")  # fmt: skip
    for _ in range(300):
        c, c1 = (
            _contas(**{k: (None if rng.uniform() < 0.1 else float(rng.normal(500, 300))) for k in contas})
            for _ in range(2)
        )
        vn = {
            k: float(rng.normal(100, 80))
            for k in ((depois.RETIDOS, T, "0"), (depois.EBIT, T, "4"), (depois.IMPOSTO, T, "4"))
            if rng.uniform() < 0.7
        }
        _iguais(antes.r2a(c, c1), depois.r2a(c, c1))
        _iguais(antes.z2(c, vn, T), depois.z2(c, vn, T))
        _iguais(antes.z2(c, vn, None), depois.z2(c, vn, None))


def test_calcula_variantes_e_as_tags_da_d_dao_a_mesma_saida(versoes: dict[str, dict[str, types.ModuleType]]) -> None:
    antes, depois = versoes["e8"]["resultado"], versoes["e8"]["atual"]
    assert antes.CANDIDATAS == depois.CANDIDATAS and antes.TAGS == depois.TAGS
    rng = np.random.default_rng(11)
    tags = sorted({t for t, _, _ in _valores()})
    versao = [f"0000-{i:04d}" for i in range(80)]
    nf = pd.DataFrame({"versao": versao, "periodo": T, "data_anterior": T1}, index=np.arange(80) * 3)
    v_mapa = {v: _valores(sem=tuple(t for t in tags if rng.uniform() < 0.15)) for v in versao[:70]}
    v_cand = {
        v: {(t, d, q): float(rng.normal(200, 100)) for t in sorted(depois.CANDIDATAS) for d, q in ((T, "0"), (T, "4"))
            if rng.uniform() < 0.3}
        for v in versao[10:]
    }  # fmt: skip
    _iguais(antes.calcula_variantes(nf, v_mapa, v_cand), depois.calcula_variantes(nf, v_mapa, v_cand))


def test_a_analise_inteira_da_a_mesma_saida_com_as_duas_versoes(
    versoes: dict[str, dict[str, types.ModuleType]], monkeypatch: pytest.MonkeyPatch
) -> None:
    """De ponta a ponta, em dados sintéticos: a intermediária e a final da confirmação com os três arquivos de cada
    commit dão o mesmo JSON."""
    s, detalhe, datas = _tabela(range(2018, 2023), n=200)
    saidas = {}
    for papel in ("resultado", "atual"):
        for apelido, mods in versoes.items():
            monkeypatch.setattr(calculo, apelido, mods[papel])
        r1 = calculo.analisa(
            INTER, _no_intervalo(s, INTER), detalhe, lambda: datas, planejadas=700, reamostragens=POUCAS
        )
        inter = calculo.decisao.Intermediaria.de_json(r1["decisao"]["fronteira"])
        r2 = calculo.analisa(
            FINAL, s, detalhe, lambda: datas, planejadas=700, intermediaria=inter, parou=False, reamostragens=POUCAS
        )
        saidas[papel] = (r1, r2)
    assert saidas["resultado"] == saidas["atual"]
