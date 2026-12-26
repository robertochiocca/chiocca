"""As três leituras só descritivas da avaliação secundária do estudo 2 (emenda 7 do estudo 2, itens 4 e 5; decisão de
Roberto de 25/12/2026).

Elas saem ao lado do teste da seção 7.2, sem critério nenhum: não mudam a conclusão dele nem servem para reabri-la. Só
contagens agregadas saem daqui.

- **Sem erro de escala:** a DR da seção 7.2, contando como sem republicação a empresa-ano em que o patrimônio e o lucro
  mudam exatamente mil vezes, para mais ou para menos (conta zerada nas duas versões não conta).
- **Só as quedas:** a mesma DR, só com as republicações que diminuem o patrimônio ou o lucro. Os grupos são os da
  contagem publicada (`chiocca.v2.republicacoes.compara`; um teste confere): o erro de escala é um grupo à parte e não
  conta como queda.
- **Dentro dos decis:** a DR da republicação relevante (todas, como no teste) dentro dos decis de alavancagem de cada
  exercício, pela conta principal do BR-EXP-002 (um teste confere): os decis são de cada exercício, as empresa-anos dos
  dois exercícios se juntam em dez decis, e a DR é a média das DR deles, ponderada pelas empresa-anos. Os decis são
  refeitos em cada reamostragem. Sem alavancagem calculável, a empresa-ano fica fora desta leitura.

Cada leitura sai com a DR e o limite inferior do intervalo unilateral de 95%, pelas funções congeladas de
`chiocca/v2/estudo2/secundaria.py`: as mesmas empresa-anos, a mesma semente e as mesmas reamostragens por companhia. Nas
duas primeiras, a regra boba sai ao lado; na terceira não, porque ela é o próprio decil mais endividado. No braço do v2
(emenda 5) saem as mesmas três, no total do braço.

**Quando roda:** a partir de 31/05/2027, só depois de o resultado do v1 e o do braço do v2 estarem gravados num commit.
As listas lacradas são conferidas pelo SHA-256 que está nesses resultados. O teste principal é refeito aqui: se as
contagens não forem as registradas, para.

O registro de SHA-256 (`docs/estudo_2_leituras_codigo_congelado.json`) tem este arquivo e tudo o que ele importa, que já
estava nos registros do estudo 2. `tests/test_v2_estudo2_leituras.py` falha com qualquer mudança.

Uso: python -m chiocca.v2.estudo2_leituras                         (roda; grava docs/estudo_2_leituras.json)
     python -m chiocca.v2.estudo2_leituras --registro              (mostra o registro calculado)
     python -m chiocca.v2.estudo2_leituras --registro --gravar     (grava o registro)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import subprocess
import sys
from collections.abc import Callable, Mapping
from datetime import date
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from chiocca import base
from chiocca.cvm import Fontes
from chiocca.sinais_amostra import AMOSTRA_NF
from chiocca.v2 import comparativo
from chiocca.v2.estudo2 import abertura, registro, secundaria
from chiocca.v2.estudo2 import lista as lista_v1
from chiocca.v2.motor_v2 import avaliacao
from chiocca.v2.motor_v2 import lista as lista_v2

ARQUIVO = "chiocca/v2/estudo2_leituras.py"
RESULTADOS = {"v1": secundaria.SAIDA, "v2": avaliacao.SAIDA}
SAIDA = base.RAIZ / "docs" / "estudo_2_leituras.json"
REGISTRO = base.RAIZ / "docs" / "estudo_2_leituras_codigo_congelado.json"
CONGELADO_EM = "2026-12-25"
MIL = 1000.0
ESCALA, QUEDA, SO_AUMENTO = "erro_de_escala", "queda", "so_aumento"
SEM_ESCALA, SO_QUEDAS, NOS_DECIS = "sem_erro_de_escala", "so_as_quedas", "dentro_dos_decis"
DECIS = 10
ALERTAS = {"v1": "em_alerta", "v2": "em_alerta_v2", "regra_boba": "alerta_regra_boba"}
BRACOS = ("v1", "v2")
LIMITE = "dr_limite_inferior_95"


# ---- o grupo de cada republicação relevante ----


def _mil_vezes(valor: float, depois: float) -> bool:
    return depois == MIL * valor or valor == MIL * depois


def grupo(lt: base.Leitura, seg: base.Leitura) -> str | None:
    """O grupo da republicação relevante (seção 7.2), pelas duas contas que ela compara; None se não é relevante."""
    destacadas = {(d.demonstracao, d.cd_conta): d.diferenca for d in comparativo.comparar(lt, seg) if d.destacada}
    estreitas = [dif for conta, dif in destacadas.items() if conta in secundaria.LINHAS_ESTREITAS]
    if not estreitas:
        return None
    juntas = comparativo._juntas(lt, seg)
    assert juntas is not None
    duas = juntas[juntas.index.isin(list(secundaria.LINHAS_ESTREITAS))]
    pares = [(float(v), float(c)) for v, c in zip(duas.valor, duas.comparativo) if v != 0.0 or c != 0.0]
    if pares and all(_mil_vezes(v, c) for v, c in pares):
        return ESCALA
    return QUEDA if min(estreitas) < 0 else SO_AUMENTO


def com_os_grupos(fontes: Fontes, rep: pd.DataFrame) -> pd.DataFrame:
    """O grupo de cada republicação relevante, com as mesmas versões que `secundaria.republicacoes` leu."""
    grupos: list[str | None] = []
    for r in rep.itertuples():
        g = None
        if bool(r.avaliada) and bool(r.estreita):
            cd, t = str(r.cd_cvm), int(str(r.exercicio))
            abertura.garantir_seguinte(t + 1)
            g = grupo(base.como_era(fontes, cd, t, dt_refer=str(r.dt_refer)), base.como_era(fontes, cd, t + 1))
            if g is None:
                raise ValueError(f"empresa-ano de {t}: republicação relevante sem grupo; a base não é a do teste")
        grupos.append(g)
    return rep.assign(grupo=grupos)


# ---- as medidas ----


def decis(exercicio: np.ndarray, valor: np.ndarray) -> np.ndarray:
    """O decil (0 a 9) dentro de cada exercício, pelo rank estável e pelos quantis lineares dos ranks; -1 sem valor."""
    out = np.full(len(valor), -1, dtype=np.int64)
    for a in np.unique(exercicio):
        i = np.flatnonzero((exercicio == a) & ~np.isnan(valor))
        n = len(i)
        if n == 0:
            continue
        r = np.empty(n)
        r[np.argsort(valor[i], kind="stable")] = np.arange(1, n + 1)
        bordas = np.quantile(np.arange(1, n + 1, dtype=float), np.linspace(0, 1, DECIS + 1))
        out[i] = np.clip(np.searchsorted(bordas[1:-1], r, side="left"), 0, DECIS - 1)
    return out


def dr_nos_decis(dec: np.ndarray, alerta: np.ndarray, y: np.ndarray) -> tuple[float, int]:
    """A média das DR dos decis, ponderada pelas empresa-anos de cada um, e quantos decis ficam de fora por não terem
    alguém em alerta e alguém fora."""
    m = dec >= 0
    c = np.bincount(dec[m] * 4 + alerta[m] * np.int64(2) + y[m], minlength=4 * DECIS).reshape(DECIS, 4)
    n0, n1 = c[:, 0] + c[:, 1], c[:, 2] + c[:, 3]
    ok = (n0 > 0) & (n1 > 0)
    if not ok.any():
        return math.nan, DECIS
    dr = c[ok, 3] / n1[ok] - c[ok, 1] / n0[ok]
    peso = (n0 + n1)[ok]
    return float((dr * peso).sum() / peso.sum()), int((~ok & (n0 + n1 > 0)).sum())


def _dr(alerta: np.ndarray, y: np.ndarray) -> Callable[[np.ndarray], float]:
    return lambda i: secundaria.dr(alerta[i], y[i])


def _dr_refazendo_os_decis(
    ex: np.ndarray, alav: np.ndarray, alerta: np.ndarray, y: np.ndarray
) -> Callable[[np.ndarray], float]:
    return lambda i: dr_nos_decis(decis(ex[i], alav[i]), alerta[i], y[i])[0]


def medidas(rep: pd.DataFrame, reamostragens: int | None = None, semente: int = secundaria.SEMENTE) -> dict[str, Any]:
    """As três leituras nas empresa-anos da seção 7.2, com o teste principal refeito para a conferência. O sorteio das
    companhias é um só, o da avaliação registrada."""
    n = secundaria.REAMOSTRAGENS if reamostragens is None else reamostragens
    nf = rep[(rep.amostra == AMOSTRA_NF) & rep.avaliada.astype(bool)].reset_index(drop=True)
    relevante, grupos = nf.estreita.to_numpy(bool), nf.grupo.fillna("").to_numpy(str)
    alerta = {b: nf[coluna].to_numpy(bool) for b, coluna in ALERTAS.items()}
    desfecho = {"": relevante, SEM_ESCALA: relevante & (grupos != ESCALA), SO_QUEDAS: grupos == QUEDA}
    ex, alav = nf.exercicio.to_numpy(np.int64), nf.alavancagem.to_numpy(float)
    estat = {(d, b): _dr(alerta[b], y) for d, y in desfecho.items() for b in ALERTAS}
    estat |= {(NOS_DECIS, b): _dr_refazendo_os_decis(ex, alav, alerta[b], relevante) for b in BRACOS}
    sorteios = secundaria.bootstrap_por_companhia(
        nf.cd_cvm.to_numpy(str), {"/".join(k): f for k, f in estat.items()}, n, semente
    )
    limite = {k: secundaria.limite_inferior(sorteios["/".join(k)]) for k in estat}
    contas = {d: {b: secundaria.taxas(alerta[b], y) | {LIMITE: limite[(d, b)]} for b in ALERTAS}
              for d, y in desfecho.items()}  # fmt: skip
    dec = decis(ex, alav)
    nos_decis: dict[str, Any] = {"empresa_anos_com_decil": int((dec >= 0).sum())}
    for b in BRACOS:
        dr, sem = dr_nos_decis(dec, alerta[b], relevante)
        nos_decis[b] = {"dr": dr, LIMITE: limite[(NOS_DECIS, b)], "decis_sem_comparacao": sem}
    saida: dict[str, Any] = secundaria._num({
        "empresa_anos": len(nf), "companhias": int(nf.cd_cvm.nunique()), "reamostragens": n, "semente": semente,
        "principal_refeito": contas.pop(""), "leituras": contas | {NOS_DECIS: nos_decis},
    })  # fmt: skip
    return saida


# ---- as conferências antes de rodar ----


def hoje() -> date:
    return date.today()


def sha256(arquivo: Path) -> str:
    return hashlib.sha256(arquivo.read_bytes()).hexdigest()


def commit_do_resultado(arquivo: Path, raiz: Path = base.RAIZ) -> str:
    """O commit em que o resultado foi gravado; para se ele não existe, não está num commit ou mudou depois."""
    caminho = arquivo.resolve().relative_to(raiz.resolve()).as_posix()

    def git(*args: str) -> str:
        return subprocess.run(["git", *args, "--", caminho], cwd=raiz, capture_output=True, text=True).stdout.strip()

    commit = git("log", "-1", "--format=%H")
    if not commit or git("status", "--porcelain") or not arquivo.exists():
        raise SystemExit(f"{caminho} ainda não está gravado num commit: as leituras só rodam depois (emenda 7, item 5)")
    return commit


def confere_o_principal(refeito: Mapping[str, Any], v1: Mapping[str, Any], v2: Mapping[str, Any]) -> bool:
    """Para se as contagens do teste principal refeito aqui não são as registradas. Devolve se os limites também são."""
    registrado = {"v1": v1["motor"], "regra_boba": v1["regra_boba"], "v2": v2["total"]["v2"]}
    lados = ("em_alerta", "fora_de_alerta")
    for b, r in registrado.items():
        if any(refeito[b][lado][k] != r[lado][k] for lado in lados for k in ("empresa_anos", "republicacoes")):
            raise SystemExit(f"as contagens do teste principal ({b}) não são as registradas: a base não é a do teste")
    return all(refeito[b][LIMITE] == r[LIMITE] for b, r in registrado.items())


# ---- o registro de SHA-256 ----


def registro_do_script() -> dict[str, Any]:
    return {
        "o_que_e": "registro de SHA-256 do script das três leituras só descritivas (emenda 7 do estudo 2, item 5): "
        "tests/test_v2_estudo2_leituras.py falha com qualquer mudança; o lacre entra sem o bloco da abertura",
        "congelado_em": CONGELADO_EM,
        "python": f"{sys.version_info[0]}.{sys.version_info[1]}",
        "requirements_lock_sha256": sha256(base.RAIZ / "requirements-lock.txt"),
        "conjuntos": {
            "leituras": {c: registro.sha256_registrado(c) for c in registro.fecho(("chiocca.v2.estudo2_leituras",))}
        },
    }


def main(argv: list[str] | None = None) -> int:
    a = argparse.ArgumentParser(description="As três leituras só descritivas do estudo 2 (emenda 7).")
    a.add_argument("--registro", action="store_true", help="mostra o registro de SHA-256 do script, sem rodar")
    a.add_argument("--gravar", action="store_true", help="com --registro, grava o registro")
    a.add_argument("--lista-v1", type=Path, default=lista_v1.LISTA)
    a.add_argument("--lista-v2", type=Path, default=lista_v2.LISTA)
    a.add_argument("--brutos", type=Path, default=base.BRUTOS)
    a.add_argument("--cache-enet", type=Path, default=base.CACHE_ENET)
    a.add_argument("--saida", type=Path, default=SAIDA)
    args = a.parse_args(argv)
    if args.registro:
        texto = json.dumps(registro_do_script(), ensure_ascii=False, indent=1) + "\n"
        if args.gravar:
            REGISTRO.write_text(texto, encoding="utf-8")
        print(texto, end="")
        return 0
    if hoje() < secundaria.DATA_MINIMA:
        raise SystemExit(f"as três leituras só rodam a partir de {secundaria.DATA_MINIMA.isoformat()} (emenda 7)")
    if sys.version_info[:2] != lista_v1.PYTHON:
        raise SystemExit("o estudo usa o Python 3.13 (seção 8)")
    commits = {b: commit_do_resultado(arquivo) for b, arquivo in RESULTADOS.items()}
    v1, v2 = (json.loads(RESULTADOS[b].read_text(encoding="utf-8")) for b in BRACOS)
    if sha256(args.lista_v1) != v1["lista_sha256"] or v1["lista_sha256"] != v2["lista_v1_sha256"]:
        raise SystemExit("a lista do v1 não tem o SHA-256 dos resultados registrados")
    if sha256(args.lista_v2) != v2["lista_v2_sha256"]:
        raise SystemExit("a lista do v2 não tem o SHA-256 do resultado registrado")
    lista_1, lista_2 = lista_v1.ler(args.lista_v1.read_bytes()), lista_v2.ler(args.lista_v2.read_bytes())
    fontes = Fontes(args.brutos, args.cache_enet)
    rep = secundaria.republicacoes(fontes, lista_1)
    if secundaria.pendentes_enet(rep):
        raise SystemExit("há versões de t+1 pendentes do ENET: busque-as antes (secundaria --pendentes)")
    rep = com_os_grupos(fontes, avaliacao.com_o_v2(avaliacao.com_dt_refer(rep, lista_1), lista_2))
    r = medidas(rep)
    r["limites_do_principal_iguais_aos_registrados"] = confere_o_principal(r["principal_refeito"], v1, v2)
    r |= {"o_que_e": "três leituras só descritivas, ao lado do teste da seção 7.2 (emenda 7 do estudo 2, item 4)",
          "commits_dos_resultados": commits, "lista_v1_sha256": v1["lista_sha256"],
          "lista_v2_sha256": v2["lista_v2_sha256"]}  # fmt: skip
    args.saida.write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"as três leituras descritivas gravadas em {args.saida}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
