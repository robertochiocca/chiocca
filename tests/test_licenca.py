"""A licença do código: AGPL-3.0-only desde a decisão de Roberto de 25/12/2026; as versões publicadas até a release
estado-do-chiocca continuam MIT. As licenças dos dados, das fontes e do código de origem não mudam."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
# O texto inteiro da licença, igual ao que projetos públicos distribuem e, palavra por palavra, ao da lista da SPDX.
TEXTO = "0d96a4ff68ad6d4b6f1f30f713b18d5184912ba8dd389f86aa7710db079abcb0"
LICENCA = "[AGPL-3.0-only](LICENSE); "
README = {
    "README.md": LICENCA + "as versões publicadas até a release `estado-do-chiocca` continuam MIT.",
    "README.en.md": LICENCA + "the versions published up to the `estado-do-chiocca` release remain MIT.",
}


def _le(caminho: str) -> str:
    return (RAIZ / caminho).read_text(encoding="utf-8")


def test_o_texto_da_licenca_e_o_oficial_inteiro() -> None:
    assert hashlib.sha256((RAIZ / "LICENSE").read_bytes()).hexdigest() == TEXTO
    assert _le("LICENSE").split()[:7] == ["GNU", "AFFERO", "GENERAL", "PUBLIC", "LICENSE", "Version", "3,"]


def test_a_interface_e_o_readme_dizem_a_mesma_licenca() -> None:
    pacote, trava = json.loads(_le("web/package.json")), json.loads(_le("web/package-lock.json"))
    assert pacote["license"] == trava["packages"][""]["license"] == "AGPL-3.0-only"
    for arquivo, frase in README.items():
        assert _le(arquivo).count(frase) == 1, arquivo


def test_as_outras_licencas_nao_mudam() -> None:
    """O cabeçalho do código de origem registra a licença da época, e os dados da CVM e as fontes têm a deles."""
    origem = _le("docs/origem-do-codigo.md")
    assert "todos de Roberto Chiocca, licença MIT" in origem and "licença MIT" in _le("web/app/layout.tsx")
    assert "/licenses/odbl/" in _le("web/components/Rodape.tsx") and list((RAIZ / "web" / "fontes").glob("*OFL*"))
