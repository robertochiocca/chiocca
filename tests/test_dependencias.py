"""Versões travadas: o pyproject.toml fixa as dependências de execução, e o requirements-lock.txt, todas, inclusive as
transitivas. Pedido de 09/11/2026: o estudo 1 foi gerado com pandas 3.0.5 e numpy 2.5.3, e o CI instala do lock."""

from __future__ import annotations

import hashlib
import json
import re
import tomllib
from importlib.metadata import PackageNotFoundError, version

from packaging.utils import canonicalize_name

from chiocca.base import RAIZ


def _lock() -> dict[str, str]:
    linhas = (RAIZ / "requirements-lock.txt").read_text(encoding="utf-8").splitlines()
    return {canonicalize_name(n): v for n, v in (x.split("==") for x in linhas if x and not x.startswith("#"))}


def test_pyproject_fixa_as_versoes_do_estudo_1_e_o_lock_concorda() -> None:
    deps = tomllib.loads((RAIZ / "pyproject.toml").read_text(encoding="utf-8"))["project"]["dependencies"]
    fixadas: dict[str, str] = {}
    for d in deps:
        if m := re.fullmatch(r"([A-Za-z0-9_.-]+)==([0-9][^\s;]*)", d):
            fixadas[canonicalize_name(m.group(1))] = m.group(2)
    assert fixadas == {"pandas": "3.0.5", "numpy": "2.5.3", "duckdb": "2.0.0", "pyarrow": "26.0.1",
                       "fastapi": "0.162.2", "pydantic": "2.13.5", "uvicorn": "0.54.0",
                       "pypdf": "6.21.4"}  # fmt: skip  # pypdf: Fase F1, decisão de 11/11/2026
    lock = _lock()
    assert all(lock[n] == v for n, v in fixadas.items())
    assert {"pytest", "ruff", "black", "mypy", "httpx"} <= set(lock)  # httpx: o TestClient da API (Fase D)


def test_pacotes_instalados_nas_versoes_do_lock() -> None:
    """No CI tudo vem do lock; aqui, só o que está instalado neste Python (os verificadores rodam isolados)."""
    conferidos = 0
    for nome, esperada in _lock().items():
        try:
            assert version(nome) == esperada, nome
            conferidos += 1
        except PackageNotFoundError:
            continue
    assert conferidos >= 8


def test_a_auditoria_de_dependencias_ignora_so_a_vulnerabilidade_do_br20() -> None:
    """BR-20 (decisão de Roberto de 22/12/2026): o pypdf 6.21.4 fica, porque o SHA-256 do lock está nos três registros
    de congelamento; o pip-audit ignora só a CVE-2026-150312, pelo identificador, e qualquer outra derruba o job."""
    ci = (RAIZ / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    auditoria = [linha.strip() for linha in ci.splitlines() if linha.strip().startswith("run: pip-audit")]
    assert auditoria == [
        "run: pip-audit -r requirements-lock.txt --no-deps --disable-pip --progress-spinner off"
        " --ignore-vuln CVE-2026-150312"
    ]
    assert (
        ci.count("--ignore-vuln") == 1
        and "continue-on-error" not in ci.split("auditoria-python:")[1].split("\n  web:")[0]
    )
    assert _lock()["pypdf"] == "6.21.4"
    lock = hashlib.sha256((RAIZ / "requirements-lock.txt").read_bytes()).hexdigest()
    for registro in ("estudo_2_codigo_congelado.json", "eua_codigo_congelado.json", "motor_v2_codigo_congelado.json"):
        assert json.loads((RAIZ / "docs" / registro).read_text(encoding="utf-8"))["requirements_lock_sha256"] == lock
    for caminho, frases in (
        ("docs/auditoria/registro-de-achados.md",
         ("### BR-20 ·", "--ignore-vuln CVE-2026-150312", "GHSA-vxwm-8m4v-3m2w", "fixed: 7.2.0",
          "This requires loading the cmaps of the file", "Por que não atualizar (decisão de Roberto de 22/12/2026)",
          "até 31/03/2027", "**Gravidade: BAIXA (decisão de Roberto de 23/12/2026).**", lock)),
        ("docs/en/audit/findings-register.md",
         ("### BR-20 ·", "--ignore-vuln CVE-2026-150312", "GHSA-vxwm-8m4v-3m2w", "fixed: 7.2.0",
          "This requires loading the cmaps of the file", "Why not update (Roberto's decision of 2026-12-22)",
          "by 2027-03-31", "**Severity: LOW (Roberto's decision of 2026-12-23).**", lock)),
    ):  # fmt: skip
        texto = (RAIZ / caminho).read_text(encoding="utf-8")
        for frase in frases:
            assert frase in texto, (caminho, frase)
