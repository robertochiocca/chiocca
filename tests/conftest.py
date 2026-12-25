"""O que vale para todos os testes: como eles leem os branches de dados (decisão de Roberto de 25/12/2026).

Os testes leem o `dados-brutos` no commit que o inventário registra (`dados_brutos.commit`), não na ponta do branch. Sem
o branch no clone, os testes que o leem são pulados, com o motivo escrito. No CI, que baixa o histórico inteiro, a falta
do branch é erro: um teste pulado ali esconderia a falha.
"""

from __future__ import annotations

import os
from collections.abc import Generator
from typing import Any

import pytest

from chiocca import inventario_dados_brutos as inventario

inventario.PRESOS["dados-brutos"] = inventario.le_inventario()["dados_brutos"]["commit"]


def pula_sem_o_branch(erro: BaseException | None, no_ci: bool) -> None:
    """Pula o teste que parou porque o branch de dados não está no clone; no CI, deixa o erro aparecer."""
    if isinstance(erro, inventario.BranchAusente) and not no_ci:
        pytest.skip(str(erro))


def _le_ou_pula() -> Generator[None, Any, Any]:
    try:
        return (yield)
    except inventario.BranchAusente as erro:
        pula_sem_o_branch(erro, no_ci=bool(os.environ.get("CI")))
        raise


@pytest.hookimpl(wrapper=True)
def pytest_runtest_setup(item: pytest.Item) -> Generator[None, Any, Any]:
    return (yield from _le_ou_pula())


@pytest.hookimpl(wrapper=True)
def pytest_runtest_call(item: pytest.Item) -> Generator[None, Any, Any]:
    return (yield from _le_ou_pula())
