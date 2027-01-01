"""Um congelamento sintético da confirmação dos EUA para os testes: um registro de SHA-256 com poucos arquivos de
verdade do repositório, o carimbo em `carimbos/` ao lado dele e um `.ots` falso, com o cabeçalho do OpenTimestamps e o
SHA-256 do carimbo. Nada daqui é o registro nem o carimbo de verdade, que só existem no congelamento."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Sequence
from datetime import date
from pathlib import Path

from chiocca.confirmacao_eua import registro

COMMIT = "c" * 40
ARQUIVOS = ("chiocca/confirmacao_eua/analises.py", "chiocca/confirmacao_eua/reserva.py")


def prova_ots(carimbo: Path) -> bytes:
    """Um `.ots` falso: o cabeçalho, a versão 1, a operação SHA-256 e o SHA-256 do arquivo carimbado."""
    return (
        registro.CABECALHO_OTS + b"\x01\x08" + hashlib.sha256(carimbo.read_bytes()).digest() + b"\xf0\x10" + bytes(16)
    )


def congela(pasta: Path, nome: str = "registro.json", arquivos: Sequence[str] = ARQUIVOS) -> Path:
    """Grava em `pasta` um registro sintético, o carimbo dele e o `.ots`; devolve o caminho do registro."""
    pasta.mkdir(parents=True, exist_ok=True)
    caminho = pasta / nome
    r = {
        "o_que_e": "registro sintético dos testes",
        "pre_registro": {"arquivo": registro.TEXTO_REGISTRADO, "commit_de_registro": COMMIT},
        "python": registro.versao_do_python(),
        "requirements_lock_sha256": registro.sha256_de(registro.LOCK),
        "minimo_de_companhias": 5,
        "registros_anteriores": {},
        "entradas_versionadas": {},
        "codigo": {c: registro.sha256_de(c) for c in arquivos},
    }
    caminho.write_text(json.dumps(r, ensure_ascii=False), encoding="utf-8")
    carimbo = registro.carimbo_de(caminho)
    carimbo.parent.mkdir(parents=True, exist_ok=True)
    sha = hashlib.sha256(caminho.read_bytes()).hexdigest()
    carimbo.write_text(
        registro.texto_do_carimbo(COMMIT, "b" * 64, sha, date(2027, 3, 20), f"docs/{nome}"), encoding="utf-8"
    )
    registro.ots_de(carimbo).write_bytes(prova_ots(carimbo))
    return caminho
