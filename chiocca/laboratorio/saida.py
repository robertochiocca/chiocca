"""A saída do laboratório: a única gravação, só de agregados (docs/laboratorio-eua.md, seção 2).

- No Git, só agregados, em `docs/laboratorio/` (as fichas, os resultados e os documentos gerados deles); as tabelas
  intermediárias ficam em `resultados/laboratorio/`, fora do Git. Nenhum outro destino é aceito: o laboratório não
  escreve em arquivo registrado, em `docs/eua_*`, em `docs/carimbos/` nem em `resultados/eua/`.
- Nenhuma chave por companhia (CIK, código, versão da entrega, nome) em nenhum nível de um resultado.
- Grupos pequenos (acréscimo b da aprovação de Roberto, 30/11/2026): nenhuma célula publicada, no JSON ou no log, com
  menos de 5 companhias distintas (CIK). O setor com menos de 5 entra em "outros"; a célula de quintil, ou de setor
  cruzado com quintil, com menos de 5 (inclusive "outros") é suprimida; cada tabela diz quantas células entraram em
  "outros" e quantas foram suprimidas.
"""

from __future__ import annotations

import json
import math
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any

import pandas as pd

from chiocca.base import RAIZ

MINIMO_DE_COMPANHIAS = 5
OUTROS = "outros"
PUBLICADOS = (RAIZ / "docs" / "laboratorio", RAIZ / "docs" / "en" / "lab")
INTERMEDIARIOS = RAIZ / "resultados" / "laboratorio"
CHAVES_POR_COMPANHIA = frozenset({"cik", "cd_cvm", "codigo_cvm", "cnpj", "adsh", "ticker", "nome", "empresa",
                                  "companhia", "denominacao", "entregas"})  # fmt: skip
CHAVES_DA_CELULA = frozenset({"versao", "periodo", "dt_refer", "data_corte"})  # identificam a entrega dentro da célula


def _valor(x: Any) -> Any:
    """Um valor de célula em tipo do JSON (numpy e NaN viram int, float, str ou None)."""
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return None
    if hasattr(x, "item"):
        x = x.item()
    if isinstance(x, float) and math.isnan(x):
        return None
    return x


Medida = Callable[[pd.DataFrame], Any]


def tabela(
    linhas: pd.DataFrame,
    por: Sequence[str],
    medidas: Mapping[str, Medida],
    cik: str = "cik",
    setor: str | None = None,
    minimo: int = MINIMO_DE_COMPANHIAS,
) -> dict[str, Any]:
    """Agrega `linhas` pelas colunas `por`, com o número de companhias distintas de cada célula. Com `setor`, o setor
    com menos de `minimo` companhias entra em "outros" antes da agregação; depois, a célula com menos de `minimo`
    companhias é suprimida."""
    por = list(por)
    em_outros = 0
    if setor is not None:
        linhas = linhas.copy()
        n = linhas.groupby(setor)[cik].nunique()
        pequenos = sorted(n[n < minimo].index)
        if pequenos:
            linhas[setor] = linhas[setor].astype(object).where(~linhas[setor].isin(pequenos), OUTROS)
            em_outros = len(pequenos)
    celulas, suprimidas = [], 0
    for chave, g in linhas.groupby(por, dropna=False, sort=True):
        companhias = int(g[cik].nunique())
        if companhias < minimo:
            suprimidas += 1
            continue
        valores = chave if isinstance(chave, tuple) else (chave,)
        celula = {p: _valor(v) for p, v in zip(por, valores, strict=True)}
        celula["companhias"] = companhias
        celula.update({m: _valor(f(g)) for m, f in medidas.items()})
        celulas.append(celula)
    return {"por": por, "celulas": celulas, "celulas_em_outros": em_outros, "celulas_suprimidas": suprimidas}


def problemas(resultado: Any, onde: str = "") -> list[str]:
    """O que impede publicar: chave por companhia em qualquer nível; célula sem o número de companhias ou com menos de
    5; tabela sem as contagens de células em "outros" e suprimidas."""
    out: list[str] = []
    if isinstance(resultado, Mapping):
        for k, v in resultado.items():
            if str(k).lower() in CHAVES_POR_COMPANHIA:
                out.append(f"{onde}/{k}: chave por companhia")
            out += problemas(v, f"{onde}/{k}")
        if "celulas" in resultado:
            out += _problemas_da_tabela(resultado, onde)
    elif isinstance(resultado, list):
        for i, v in enumerate(resultado):
            out += problemas(v, f"{onde}[{i}]")
    return out


def _problemas_da_tabela(t: Mapping[str, Any], onde: str) -> list[str]:
    out = []
    for k in ("celulas_em_outros", "celulas_suprimidas"):
        if not isinstance(t.get(k), int) or t[k] < 0:
            out.append(f"{onde}: falta a contagem {k}")
    if not isinstance(t["celulas"], list):
        return out + [f"{onde}/celulas: não é uma lista"]
    for i, c in enumerate(t["celulas"]):
        n = c.get("companhias") if isinstance(c, Mapping) else None
        if not isinstance(n, int) or isinstance(n, bool) or n < MINIMO_DE_COMPANHIAS:
            out.append(f"{onde}/celulas[{i}]: menos de {MINIMO_DE_COMPANHIAS} companhias ou sem a contagem")
        if isinstance(c, Mapping) and (chaves := sorted(set(map(str, c)) & CHAVES_DA_CELULA)):
            out.append(f"{onde}/celulas[{i}]: chave da entrega {chaves}")
    return out


def _confere_destino(destino: Path, permitidos: Sequence[Path]) -> Path:
    destino = destino.resolve()
    if not any(destino.is_relative_to(p.resolve()) for p in permitidos):
        raise SystemExit(f"saída: destino fora do laboratório: {destino}")
    return destino


def grava(resultado: Mapping[str, Any], destino: Path, permitidos: Sequence[Path] = PUBLICADOS) -> Path:
    """Grava um resultado agregado em `docs/laboratorio/`: recusa outro destino, um resultado que já existe e qualquer
    problema de `problemas`."""
    destino = _confere_destino(destino, permitidos)
    if destino.exists():
        raise SystemExit(f"saída: {destino.name} já existe; uma nova versão exige uma ficha nova")
    if p := problemas(resultado):
        raise SystemExit("saída: o resultado não pode ser publicado: " + "; ".join(p[:5]))
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(json.dumps(resultado, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return destino


def grava_documento(texto: str, destino: Path, permitidos: Sequence[Path] = PUBLICADOS) -> Path:
    """Grava um documento gerado (de uma ficha ou de um resultado) em `docs/laboratorio/` ou `docs/en/lab/`."""
    destino = _confere_destino(destino, permitidos)
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(texto, encoding="utf-8")
    return destino


PROPOSTAS = (RAIZ / "docs" / "laboratorio-eua.md", RAIZ / "docs" / "en" / "us-lab.md")


def grava_bloco(bloco: str, destino: Path, inicio: str, fim: str, permitidos: Sequence[Path] = PROPOSTAS) -> Path:
    """Troca, numa das duas propostas do laboratório (PT e EN), o bloco gerado entre as marcas `inicio` e `fim` (que
    precisam existir, uma vez cada) pelo `bloco` novo, que começa e termina com elas; o resto do texto não muda."""
    destino = destino.resolve()
    if destino not in [x.resolve() for x in permitidos]:
        raise SystemExit(f"saída: o bloco só vai para as propostas do laboratório, não para {destino}")
    texto = destino.read_text(encoding="utf-8")
    if texto.count(inicio) != 1 or texto.count(fim) != 1 or not (bloco.startswith(inicio) and bloco.endswith(fim)):
        raise SystemExit(f"saída: as marcas do bloco gerado não estão em {destino.name} (uma vez cada) ou no bloco")
    antes, resto = texto.split(inicio)
    destino.write_text(antes + bloco + resto.split(fim)[1], encoding="utf-8")
    return destino


def grava_intermediario(t: pd.DataFrame, nome: str, pasta: Path = INTERMEDIARIOS) -> Path:
    """Uma tabela intermediária em `resultados/laboratorio/`, fora do Git (pode ser por companhia; nunca publicada)."""
    destino = _confere_destino(pasta / nome, [pasta])
    destino.parent.mkdir(parents=True, exist_ok=True)
    t.to_csv(destino, index=False)
    return destino


def mostra(resultado: Mapping[str, Any]) -> str:
    """O texto que o log pode mostrar: o resultado, só se ele puder ser publicado."""
    if p := problemas(resultado):
        raise SystemExit("saída: o log não mostra isto: " + "; ".join(p[:5]))
    return json.dumps(resultado, ensure_ascii=False, indent=1)
