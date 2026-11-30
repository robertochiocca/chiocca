"""A montagem da base fora dos scripts dos estudos (pedido de 24/11/2026, depois do desvio de 23/11/2026, registrado
no plano do v2): `chiocca/montar_base.py` é congelado e, sem anos, usa o padrão de 2010 a 2025, que processa exercícios
lacrados. Por isso:

- os comandos documentados usam o ponto de entrada `python -m chiocca.montar_base_ate_2023`, fora dos registros, que só
  monta de 2010 a 2023 e não aceita anos (achado BR-01 da auditoria, decisão de Roberto de 30/11/2026), e o aviso fica
  no topo do como-reproduzir, em PT e EN;
- todo comando documentado ou de automação que ainda chame `python -m chiocca.montar_base` traz os anos de 2010 a 2023;
- nenhum código não congelado chama o script sem os anos (`main`, o padrão `ANOS_PADRAO` ou o módulo por subprocesso),
  e toda chamada direta a `montar_base.monta` passa um intervalo que termina antes de 2024.

Os arquivos congelados (os registros de SHA-256 em `docs/*congelado*.json`) ficam de fora: não mudam.
"""

from __future__ import annotations

import json
import re
import subprocess

import pandas as pd
import pytest

from chiocca import montar_base, montar_base_ate_2023
from chiocca.base import RAIZ

COMANDO = re.compile(r"python -m chiocca\.montar_base(?!\w)(?P<resto>[^\n`]*)")
PONTO_DE_ENTRADA = "python -m chiocca.montar_base_ate_2023"
DOCUMENTOS = ("docs/como-reproduzir.md", "docs/en/how-to-reproduce.md", "README.md", "README.en.md", "Makefile")


def _versionados() -> list[str]:
    return subprocess.run(["git", "ls-files"], cwd=RAIZ, capture_output=True, text=True, check=True).stdout.split()


def _congelados() -> set[str]:
    out: set[str] = set()
    for registro in sorted((RAIZ / "docs").glob("*congelado*.json")):
        texto = registro.read_text(encoding="utf-8")
        out |= set(re.findall(r'"((?:chiocca|tests|data)/[^"]+)"', texto))
        json.loads(texto)  # o registro continua sendo um JSON válido
    return out


def test_comandos_documentados_com_os_anos() -> None:
    arquivos = [a for a in _versionados() if a in DOCUMENTOS or a.startswith((".github/", "scripts/"))]
    achados = 0
    for a in arquivos:
        texto = (RAIZ / a).read_text(encoding="utf-8", errors="ignore")
        for m in COMANDO.finditer(texto):
            if texto[texto.rfind("\n", 0, m.start()) + 1 :].startswith(">"):
                continue  # o aviso cita o comando sem anos para dizer que ele não se chama direto
            achados += 1
            assert m.group("resto").split()[:2] == ["2010", "2023"], f"{a}: {m.group(0)}"
    assert achados >= 0


def test_como_reproduzir_usa_o_ponto_de_entrada_com_o_aviso_no_topo() -> None:
    for doc in ("docs/como-reproduzir.md", "docs/en/how-to-reproduce.md"):
        linhas = (RAIZ / doc).read_text(encoding="utf-8").splitlines()
        topo = next(x for x in linhas[1:] if x.strip())  # a primeira linha depois do título
        assert topo.startswith("> **") and PONTO_DE_ENTRADA in topo and "2010" in topo and "2023" in topo, doc
        comandos = [x for x in linhas if x.startswith("python -m chiocca.montar_base")]
        assert len(comandos) == 2 and all(x.startswith(PONTO_DE_ENTRADA + " ") for x in comandos), doc


def test_ponto_de_entrada_so_monta_de_2010_a_2023(monkeypatch: pytest.MonkeyPatch) -> None:
    chamadas: list[range] = []

    def monta(fontes: object, exercicios: range) -> pd.DataFrame:
        chamadas.append(exercicios)
        return pd.DataFrame({"exercicio": [2010], "status": ["ok"]})

    monkeypatch.setattr(montar_base, "monta", monta)
    assert montar_base_ate_2023.main([]) == 0
    assert chamadas == [range(2010, 2024)]
    with pytest.raises(SystemExit, match="não aceita anos"):
        montar_base_ate_2023.main(["2010", "2025"])
    monkeypatch.setattr(montar_base_ate_2023, "ULTIMO_EXERCICIO_LIBERADO", 2022)
    with pytest.raises(SystemExit, match="lacre"):
        montar_base_ate_2023.main([])


def test_codigo_nao_congelado_nunca_chama_a_montagem_sem_os_anos() -> None:
    congelados = _congelados()
    assert "chiocca/montar_base.py" in congelados
    proibido = re.compile(r"montar_base\.(main|ANOS_PADRAO)\b|[\"']chiocca\.montar_base[\"']")
    chamada = re.compile(r"montar_base\.monta\((?P<args>[^)]*\))")
    for a in _versionados():
        if not a.endswith(".py") or a in congelados or a == "tests/test_montar_base_anos.py":
            continue
        texto = (RAIZ / a).read_text(encoding="utf-8")
        assert not proibido.search(texto), a
        for m in chamada.finditer(texto):
            assert "range(" in m.group("args"), f"{a}: montar_base.monta sem um intervalo explícito: {m.group(0)}"
            for fim in re.findall(r"range\([^,]+,\s*(\d{4})\)", m.group("args")):
                assert int(fim) <= 2024, f"{a}: {m.group(0)}"  # range(a, 2024) termina em 2023
