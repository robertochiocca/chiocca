"""O campo opcional `simulacao` das fichas do Brasil (pedido de Roberto de 25/12/2026, item 3f): a simulação feita antes
de rodar, com a explicação, a tabela e o arquivo inteiro pelo SHA-256. Só fichas sintéticas, copiadas da do BR-EXP-001,
e um arquivo fictício."""

from __future__ import annotations

import copy
from pathlib import Path
from typing import Any

import pytest

from chiocca.laboratorio import ficha_br, procedencia, registro
from tests.test_v2_docs import numeros


@pytest.fixture
def ficha(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> dict[str, Any]:
    monkeypatch.setattr(ficha_br, "RAIZ_DAS_SIMULACOES", tmp_path)
    pasta = tmp_path / "docs" / "laboratorio" / "brasil" / "simulacoes"
    pasta.mkdir(parents=True)
    (pasta / "X.json").write_text("{}\n", encoding="utf-8")
    f = copy.deepcopy(registro.le(ficha_br.PASTA / "BR-EXP-001-v1.json"))
    f["simulacao"] = {
        "arquivo": "docs/laboratorio/brasil/simulacoes/X.json",
        "sha256": procedencia.sha256(pasta / "X.json"),
        "explicacao": [{"pt": "Sorteio com 1.000 simulações.", "en": "Draw with 1,000 simulations."}],
        "colunas": [{"pt": "Sinal", "en": "Signal"}, {"pt": "vence", "en": "wins"}, {"pt": "nenhuma", "en": "none"}],
        "linhas": [{"rotulo": [{"pt": "2,5 vezes", "en": "2.5 times"}], "valores": [0.125, 0.875]}],
    }
    return f


def test_a_simulacao_sai_no_documento_antes_das_entradas(ficha: dict[str, Any]) -> None:
    assert ficha_br.problemas_da_ficha(ficha) == []
    pt, en = ficha_br.documento(ficha, "pt"), ficha_br.documento(ficha, "en")
    assert "| Sinal | vence | nenhuma |\n| --- | --- | --- |\n| 2,5 vezes | 12,5% | 87,5% |" in pt
    assert "| Signal | wins | none |\n| --- | --- | --- |\n| 2.5 times | 12.5% | 87.5% |" in en
    for texto, titulo, entradas in ((pt, "## Simulação feita antes de rodar", "## Entradas"),
                                    (en, "## Simulation made before running", "## Inputs")):  # fmt: skip
        assert texto.index(titulo) < texto.index("1.000" if texto is pt else "1,000") < texto.index(f"\n{entradas}\n")
        assert f"`{ficha['simulacao']['sha256']}`" in texto and "simulacoes/X.json" in texto
    assert numeros(pt, "pt") == numeros(en, "en")


@pytest.mark.parametrize(
    "muda",
    [
        lambda s: s.pop("sha256"),
        lambda s: s.update(sha256="0" * 64),
        lambda s: s.update(arquivo="docs/laboratorio/brasil/simulacoes/Y.json"),
        lambda s: s.update(arquivo="docs/laboratorio/brasil/simulacoes/../X.json"),
        lambda s: s.update(explicacao=[]),
        lambda s: s.update(explicacao=[{"pt": "só em português"}]),
        lambda s: s.update(colunas=s["colunas"][:2]),
        lambda s: s["linhas"][0].update(valores=[0.1, 1.2]),
        lambda s: s["linhas"][0].update(valores=[0.1, "0.9"]),
        lambda s: s["linhas"][0].update(rotulo=[]),
        lambda s: s.update(linhas=[]),
    ],
)
def test_a_simulacao_malfeita_e_recusada(ficha: dict[str, Any], muda: Any) -> None:
    muda(ficha["simulacao"])
    (problema,) = ficha_br.problemas_da_ficha(ficha)
    assert problema.startswith("simulacao: ")


def test_uma_ficha_sem_simulacao_fica_como_estava() -> None:
    f = registro.le(ficha_br.PASTA / "BR-EXP-001-v1.json")
    assert "simulacao" not in f and "Simulação feita antes de rodar" not in ficha_br.documento(f, "pt")
