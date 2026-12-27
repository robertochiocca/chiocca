"""US-EXP-011 v1: o índice de pesos iguais medido uma vez nos EUA (desenho aprovado por Roberto em 26/12/2026; ficha
docs/laboratorio/experimentos/US-EXP-011-v1.json). Exploratório, não registrado; usa o desfecho.

O índice é o congelado pelo BR-EXP-008, na versão que segue (pesos iguais), com as constantes dos EUA do próprio
arquivo: nada é reajustado aqui. Os ingredientes saem das mesmas contas do aprendizado (`para_o_br_exp_008.calcula`).

1. Confere, antes de medir o índice: o arquivo congelado; o universo e as DR registradas; as empresa-anos, as positivas
   e as que têm o R2a em cada exercício; e, nos 5% do topo, a precisão, a DR dentro dos decis e os limites inferiores do
   R2a, da C1, do v1 e da alavancagem, que têm de ser os do US-EXP-006 v2. Se uma falhar, nada é medido.
2. Mede, em 2018 a 2024: a lista do índice (em cada exercício, os 10% com a maior nota) contra a da alavancagem, com o
   mesmo orçamento, e a DR dessa lista dentro dos decis de alavancagem. O limite inferior é o do US-EXP-005 e do
   US-EXP-006 v2: o percentil 5 do bootstrap por companhia, com a lista refeita em cada reamostragem na precisão e com a
   lista e os decis fixos na DR.
3. Só com os dois limites acima de zero a leitura é "acrescenta". O resto é descrição.
Só agregados vão para `docs/laboratorio/resultados/`; a tabela por empresa-ano fica em `resultados/laboratorio/`.

Uso: python -m chiocca.laboratorio.eua US-EXP-011 --rodar
     python -m chiocca.laboratorio.eua.us_exp_011 --documentos
"""

from __future__ import annotations

import json
import math
import sys
from collections.abc import Callable, Iterable, Mapping, Sequence
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from chiocca.base import RAIZ
from chiocca.eua import mapa
from chiocca.laboratorio import procedencia, registro, reserva, reserva_br, saida
from chiocca.laboratorio.brasil import indice_de_pesos as ip
from chiocca.laboratorio.brasil.br_exp_003 import orcamento
from chiocca.laboratorio.eua import para_o_br_exp_008 as contas
from chiocca.laboratorio.eua import us_exp_005 as e5
from chiocca.laboratorio.eua import us_exp_008 as e8
from chiocca.laboratorio.eua import us_exp_009 as e9
from chiocca.v2.dados_novos import mascara_da_serie
from chiocca.v2.estudo2 import secundaria

ID, VERSAO = "US-EXP-011", 1
PAIS = ip.PAISES[1]
INDICE_SHA256 = "a694fe23d59992eccf60a9609409854fe02b36772e4a2f23d51bed42f8e5598c"
TRIMESTRES = tuple(t for t in reserva.TRIMESTRES if t >= "2018q1")
INDICE, SEM_FORNECEDORES, ALAVANCAGEM = "indice", "sem_fornecedores", "alavancagem"
# As ordenações que o US-EXP-006 v2 já mediu nestes exercícios, com o nome delas lá.
PUBLICADAS = {"r2a": "escolhida", "c1": "c1", "v1": "v1", ALAVANCAGEM: ALAVANCAGEM}
ACRESCENTA, NAO_ACRESCENTA = "acrescenta", "nao_acrescenta"
RESULTADO_006 = registro.RESULTADOS / "US-EXP-006-v2.json"
INTERMEDIARIA = f"{ID}-v{VERSAO}_empresa_anos.csv"
DOCUMENTOS = {
    "pt": registro.RESULTADOS / f"{ID}-v{VERSAO}.md",
    "en": RAIZ / "docs" / "en" / "lab" / "results" / f"{ID}-v{VERSAO}.md",
}
RELATORIOS = {"pt": registro.RELATORIOS / f"{ID}-v{VERSAO}.md", "en": registro.RELATORIOS_EN / f"{ID}-v{VERSAO}.md"}

Ordens = Mapping[str, np.ndarray]


# ---- as peças, testadas com dados inventados ----


def congelado() -> dict[str, Any]:
    """O índice do BR-EXP-008: o arquivo com o SHA-256 da ficha, na versão de pesos iguais, com o caixa que não rende
    valendo zero nos EUA. Recusa qualquer outro."""
    if procedencia.sha256(reserva_br.INDICE_CONGELADO) != INDICE_SHA256:
        raise SystemExit(f"{ID}: o índice congelado não é o da ficha; nada é lido")
    indice = reserva_br.le_indice_congelado()
    iguais = set(indice["pesos"][ip.SIMPLES].values()) == {1.0}
    if indice["segue"] != ip.SIMPLES or not iguais or indice["constantes"][PAIS]["desvio"][ip.CAIXA] != 0:
        raise SystemExit(f"{ID}: o índice congelado não é o de pesos iguais sem o caixa nos EUA; nada é lido")
    return indice


def notas(x: np.ndarray, indice: Mapping[str, Any]) -> dict[str, np.ndarray]:
    """A nota congelada e, só na descrição, a mesma soma sem a parcela dos fornecedores."""
    pesos = {**indice["pesos"], indice["segue"]: {**indice["pesos"][indice["segue"]], ip.FORNECEDORES: 0.0}}
    return {
        INDICE: ip.nota_congelada(x, indice, PAIS),
        SEM_FORNECEDORES: ip.nota_congelada(x, {**indice, "pesos": pesos}, PAIS),
    }


def posicoes(nota: np.ndarray, alavancagem: np.ndarray, cik: np.ndarray) -> np.ndarray:
    """A posição de cada empresa-ano (0 = topo): a maior nota, depois a maior alavancagem, depois o menor CIK; sem nota,
    no fim."""
    ordem = np.lexsort((cik, *(-np.nan_to_num(np.asarray(v, dtype=float), nan=-np.inf) for v in (alavancagem, nota))))
    pos = np.empty(len(ordem), dtype=np.int64)
    pos[ordem] = np.arange(len(ordem))
    return pos


def escolhidas(pos: np.ndarray, ex: np.ndarray, idx: np.ndarray) -> np.ndarray:
    """As linhas da lista numa reamostragem (`idx`, com repetição): em cada exercício, as ⌈10% × n⌉ primeiras das linhas
    sorteadas dele, pela posição."""
    e, p, partes = ex[idx], pos[idx], []
    for a in np.unique(e):
        i = np.flatnonzero(e == a)
        k = orcamento(len(i))
        partes.append(idx[i[np.argpartition(p[i], k - 1)[:k]]])
    out: np.ndarray = np.concatenate(partes)
    return out


def lista(pos: np.ndarray, ex: np.ndarray) -> np.ndarray:
    """Quem está na lista: em cada exercício, as ⌈10% × n⌉ primeiras."""
    out = np.zeros(len(pos), dtype=bool)
    out[escolhidas(pos, ex, np.arange(len(pos)))] = True
    return out


def precisao_da_lista(pos: np.ndarray, ex: np.ndarray, y: np.ndarray) -> Callable[[np.ndarray], float]:
    """A parte da lista com o desfecho numa reamostragem, com a lista refeita dentro dela: o que
    `us_exp_005.precisao_no_topo` faz no período inteiro, exercício por exercício."""
    return lambda idx: float(y[escolhidas(pos, ex, idx)].mean())


def ordens(m: pd.DataFrame) -> dict[str, np.ndarray]:
    """A posição de cada empresa-ano em cada ordenação: o índice e ele sem os fornecedores, pelo desempate da ficha; o
    R2a, a C1, o v1 e a alavancagem, como no US-EXP-006 v2."""
    alav, cik = m.alavancagem.to_numpy(float), m.cd_cvm.to_numpy(np.int64)
    return {
        INDICE: posicoes(m[INDICE].to_numpy(float), alav, cik),
        SEM_FORNECEDORES: posicoes(m[SEM_FORNECEDORES].to_numpy(float), alav, cik),
        "r2a": e5.posicoes(m.r2a.to_numpy(float), m),
        "c1": e5.posicoes(m.c1.to_numpy(float), m),
        "v1": secundaria.ordem_do_motor(m),
        ALAVANCAGEM: secundaria.ordem_da_regra_boba(m),
    }


def leitura(dif_limite: float | None, dr_limite: float | None) -> str:
    """A leitura escrita antes: "acrescenta" só com os dois limites inferiores acima de zero."""
    return ACRESCENTA if e5._positivo(dif_limite) and e5._positivo(dr_limite) else NAO_ACRESCENTA


def com_e_sem(tem: np.ndarray, com: str, sem: str) -> dict[str, int | str]:
    """Quantas têm e quantas não têm, com a máscara da série: o número de 1 a 4 não sai nem pela diferença do total."""
    n = int(tem.sum())
    return mascara_da_serie({com: n, sem: len(tem) - n})


def _amostra(m: pd.DataFrame) -> dict[str, int]:
    return {
        "companhias": int(m.cd_cvm.nunique()),
        "empresa_anos": len(m),
        "positivas": int(m.positiva.sum()),
    }


# ---- as medidas ----


def _estatisticas(
    m: pd.DataFrame, estat: dict[str, Callable[[np.ndarray], float]], reamostragens: int, semente: int
) -> tuple[dict[str, float], dict[str, np.ndarray]]:
    pontual = {k: f(np.arange(len(m))) for k, f in estat.items()}
    return pontual, secundaria.bootstrap_por_companhia(m.cd_cvm.to_numpy(str), estat, reamostragens, semente)


def topo_do_periodo(m: pd.DataFrame, o: Ordens, reamostragens: int, semente: int) -> list[dict[str, Any]]:
    """Os 5% do topo do período inteiro, com a medida do US-EXP-005 e do US-EXP-006 v2: a precisão contra a alavancagem
    e a DR dentro dos decis de alavancagem. `o` tem a alavancagem."""
    y, dec = m.positiva.to_numpy(bool), e5.decis(m, ALAVANCAGEM)
    k = secundaria.topo(e5.DECIDE, len(m))
    estat = {f"prec_{n}": e5.precisao_no_topo(pos, y, e5.DECIDE) for n, pos in o.items()}
    estat |= {f"decis_{n}": e5.dr_nos_decis(dec, pos < k, y)[0] for n, pos in o.items() if n != ALAVANCAGEM}
    pontual, b = _estatisticas(m, estat, reamostragens, semente)
    celulas = []
    for n in o:
        cel = {
            "ordenacao": n,
            **_amostra(m),
            "precisao_5%": pontual[f"prec_{n}"],
            "lift_5%": pontual[f"prec_{n}"] / float(y.mean()),
        }
        if n != ALAVANCAGEM:
            cel |= {
                "dif_precisao_5_contra_alavancagem": pontual[f"prec_{n}"] - pontual[f"prec_{ALAVANCAGEM}"],
                "dif_precisao_5_limite_inferior": e5._lim(b[f"prec_{n}"] - b[f"prec_{ALAVANCAGEM}"]),
                "dr_decis_topo_5": pontual[f"decis_{n}"],
                "dr_decis_topo_5_limite_inferior": e5._lim(b[f"decis_{n}"]),
            }
        celulas.append(cel)
    return celulas


def da_lista(m: pd.DataFrame, o: Ordens, reamostragens: int, semente: int) -> dict[str, Any]:
    """A medida que decide: a lista de cada ordenação, com os 10% de cada exercício, contra a da alavancagem; e a DR da
    lista do índice dentro dos decis de alavancagem (que decide), de ROA e de crescimento das vendas (descrição)."""
    y, ex = m.positiva.to_numpy(bool), m.exercicio.to_numpy(np.int64)
    listas = {n: lista(pos, ex) for n, pos in o.items()}
    for n, coluna in {INDICE: INDICE, SEM_FORNECEDORES: SEM_FORNECEDORES, "r2a": "r2a", "c1": "c1"}.items():
        if m[coluna].isna().to_numpy()[listas[n]].any():
            raise ValueError(f"a lista de {n} tem empresa-ano sem valor")
    dec = {v: e5.decis(m, v) for v in e9.VARIAVEIS}
    estat = {f"lista_{n}": precisao_da_lista(pos, ex, y) for n, pos in o.items()}
    dentro = {v: e5.dr_nos_decis(d, listas[INDICE], y) for v, d in dec.items()}
    estat |= {f"dr_{v}": f for v, (f, _) in dentro.items()}
    pontual, b = _estatisticas(m, estat, reamostragens, semente)
    na_lista, taxa = int(listas[INDICE].sum()), float(y.mean())
    por = m.assign(k=listas[INDICE]).groupby("exercicio").agg(k=("k", "sum"), taxa=("positiva", "mean"))
    celulas = []
    for n in o:
        cel: dict[str, Any] = {
            "ordenacao": n,
            "companhias": int(m.cd_cvm[listas[n]].nunique()),
            "empresa_anos": int(listas[n].sum()),
            "acertos": e9.conta(int(y[listas[n]].sum())),
            "precisao": pontual[f"lista_{n}"],
            "lift": pontual[f"lista_{n}"] / taxa,
        }
        if n != ALAVANCAGEM:
            cel["dif_contra_alavancagem"] = pontual[f"lista_{n}"] - pontual[f"lista_{ALAVANCAGEM}"]
            cel["dif_limite_inferior"] = e5._lim(b[f"lista_{n}"] - b[f"lista_{ALAVANCAGEM}"])
        celulas.append(cel)
    drs: list[dict[str, Any]] = [
        {
            "variavel": v,
            "companhias": int(m.cd_cvm[dec[v] >= 0].nunique()),
            **com_e_sem(dec[v] >= 0, "empresa_anos", "sem_valor"),
            **com_e_sem(dec[v][listas[INDICE]] >= 0, "na_lista", "na_lista_sem_valor"),
            "dr": pontual[f"dr_{v}"],
            "dr_limite_inferior": e5._lim(b[f"dr_{v}"]),
            "decis_fora": fora(),
        }
        for v, (_, fora) in dentro.items()
    ]
    limites = celulas[0]["dif_limite_inferior"], drs[0]["dr_limite_inferior"]  # o índice; os decis de alavancagem
    return {
        "lista": {
            "empresa_anos": na_lista,
            "taxa_de_base": taxa,
            "sorteio_acertaria": float((por.k * por.taxa).sum()),
            "ordenacoes": e5._tabela(celulas),
        },
        "dentro_dos_decis": e5._tabela(drs),
        "criterio": {
            "dif_limite_inferior": limites[0],
            "dr_limite_inferior": limites[1],
            "leitura": leitura(*limites),
        },
    }


def cobertura(m: pd.DataFrame) -> dict[str, Any]:
    """As empresa-anos com e sem nota e, entre as que têm, em quantas cada ingrediente é maior que zero, em quantas
    conta zero com todas as contas e em quantas conta zero porque falta uma."""
    com = m[m[INDICE].notna()]
    partes = {}
    for k in ip.INGREDIENTES:
        acima, falta = com[k] > 0, com[f"falta_{k}"].astype(bool)
        contagens = {"acima_de_zero": acima, "zero_com_as_contas": ~acima & ~falta, "zero_por_falta": ~acima & falta}
        partes[k] = mascara_da_serie({n: int(v.sum()) for n, v in contagens.items()})
    return {
        "empresa_anos": len(m),
        **com_e_sem(m[INDICE].notna().to_numpy(), "com_nota", "sem_nota"),
        "por_ingrediente": partes,
    }


def por_exercicio(m: pd.DataFrame, na_lista: np.ndarray) -> dict[str, Any]:
    """Sem nenhum acerto por exercício: a lista de cada um tem poucos, e a soma os revelaria."""
    return e5._tabela(
        [
            {
                "exercicio": int(str(a)),
                **_amostra(g),
                "na_lista": int(na_lista[g.index.to_numpy()].sum()),
            }
            for a, g in m.groupby("exercicio")
        ]
    )


def mede(m: pd.DataFrame, publicadas: Iterable[Mapping[str, Any]], reamostragens: int, semente: int) -> dict[str, Any]:
    """Tudo o que a ficha mede. Os 5% do topo do índice saem ao lado dos já publicados (`publicadas`)."""
    o = ordens(m)
    do_indice = topo_do_periodo(m, {n: o[n] for n in (INDICE, ALAVANCAGEM)}, reamostragens, semente)[0]
    return {
        "universo": {
            "exercicios": [int(m.exercicio.min()), int(m.exercicio.max())],
            **_amostra(m),
        },
        "por_exercicio": por_exercicio(m, lista(o[INDICE], m.exercicio.to_numpy(np.int64))),
        **da_lista(m, o, reamostragens, semente),
        "topo_5_do_periodo": {
            "k": secundaria.topo(e5.DECIDE, len(m)),
            "ordenacoes": e5._tabela([do_indice, *(dict(x) for x in publicadas)]),
        },
        "cobertura": cobertura(m),
    }


# ---- as conferências antes de medir ----


def ja_publicadas(resultado_006: Mapping[str, Any]) -> list[dict[str, Any]]:
    """Os 5% do topo do R2a, da C1, do v1 e da alavancagem, como o US-EXP-006 v2 os publicou."""
    por = {c["ordenacao"]: c for c in resultado_006["parte_b"]["medida"]["celulas"]}
    campos = ("companhias", "empresa_anos", "positivas", "precisao_5%", "lift_5%", "dif_precisao_5_contra_alavancagem",
              "dif_precisao_5_limite_inferior", "dr_decis_topo_5", "dr_decis_topo_5_limite_inferior")  # fmt: skip
    return [{"ordenacao": n, **{c: por[la][c] for c in campos if c in por[la]}} for n, la in PUBLICADAS.items()]


def confere_universo(m: pd.DataFrame) -> list[str]:
    """As empresa-anos, as positivas e as que têm o R2a em cada exercício são as já publicadas. Sem o desfecho lido (a
    simulação de antes da ficha), só as outras duas."""
    feito, certo = {}, contas.publicado(e5.MEDIDA)
    for a, g in m.groupby("exercicio"):
        feito[str(a)] = {"empresa_anos": len(g), "r2a": int(g.r2a.notna().sum())}
        if "positiva" in m:
            feito[str(a)]["positivas"] = int(g.positiva.sum())
    certo = {a: {k: v for k, v in x.items() if k != "positivas" or "positiva" in m} for a, x in certo.items()}
    return [] if feito == certo else ["as empresa-anos, as positivas ou o R2a por exercício não são os já publicados"]


def confere_topo(refeitas: Sequence[Mapping[str, Any]], publicadas: Sequence[Mapping[str, Any]]) -> list[str]:
    """A medida dos 5% do topo, refeita aqui, é a publicada, também nos limites inferiores: a conta e o sorteio das
    companhias são os mesmos."""
    out = []
    for nova, velha in zip(refeitas, publicadas, strict=True):
        if set(nova) != set(velha) or nova["ordenacao"] != velha["ordenacao"]:
            out.append(f"{velha['ordenacao']}: outras medidas")
            continue
        out += [
            f"{velha['ordenacao']}: {k} difere do US-EXP-006 v2"
            for k in velha
            if k != "ordenacao" and not math.isclose(nova[k], velha[k], rel_tol=0, abs_tol=1e-12)
        ]
    return out


# ---- a execução ----


def com_valores(m: pd.DataFrame, num: pd.DataFrame, indice: Mapping[str, Any]) -> pd.DataFrame:
    """As empresa-anos com os ingredientes, a nota, a nota sem os fornecedores, o R2a, a C1, o ROA e o crescimento das
    vendas, na mesma ordem."""
    com_desfecho = m if "positiva" in m else m.assign(positiva=False)
    x = contas.calcula(com_desfecho, num)
    v = e9.calcula(m, mapa.valores_do_mapa(num))
    return m.assign(
        **{k: x[k].to_numpy() for k in (*ip.INGREDIENTES, *(f"falta_{k}" for k in ip.INGREDIENTES))},
        **notas(x[list(ip.INGREDIENTES)].to_numpy(float), indice),
        r2a=v.R2a.to_numpy(float),
        c1=e8.c1(m),
        **{n: v[n].to_numpy(float) for n in e9.DESEMPENHO},
    )


def da_medida(s: pd.DataFrame) -> pd.DataFrame:
    return s[s.exercicio.isin(list(e5.MEDIDA))].reset_index(drop=True)


def le_os_numeros(m: pd.DataFrame) -> pd.DataFrame:
    return reserva.le_tags(contas.TAGS, entregas=set(m.versao), escolhidos=TRIMESTRES)


def rodar(caminho_ficha: Path) -> int:
    ficha = registro.le(caminho_ficha)
    r, semente = int(ficha["reamostragens"]), int(ficha["semente"])
    inicio = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    indice = congelado()
    origem = procedencia.arquivo("tabela_eua")
    s = e8.no_universo(reserva.le_tabela(contas.COLUNAS, usa_desfecho=True, caminho=origem.caminho))
    if problemas := e5.confere_registrado(s):
        print(f"{ID}: o universo ou as DR não batem com o resultado registrado; nada é medido: {problemas}")
        return 1
    m = da_medida(s)
    m = com_valores(m, le_os_numeros(m), indice)
    print(f"{ID}: 10-K lidos")
    publicadas = ja_publicadas(json.loads(RESULTADO_006.read_text(encoding="utf-8")))
    o = ordens(m)
    problemas = confere_universo(m)
    problemas += confere_topo(topo_do_periodo(m, {n: o[n] for n in PUBLICADAS}, r, semente), publicadas)
    if problemas:
        print(f"{ID}: {problemas}; nada é medido")
        return 1
    print(f"{ID}: o índice congelado, o universo, as DR registradas e os 5% do topo do US-EXP-006 v2 conferidos")
    resultado: dict[str, Any] = {
        "id": ID,
        "versao_da_ficha": VERSAO,
        "rotulo": ficha["rotulo"],
        "usa_desfecho": True,
        "indice": {"sha256": INDICE_SHA256, "versao": indice["segue"], "constantes_de": PAIS},
        **mede(m, publicadas, r, semente),
    }
    entradas = {
        "tabela_eua": {"sha256": origem.sha256, "origem": origem.origem},
        "fsds": {"sha256": procedencia.sha_registrado("fsds"), "origem": "local", "trimestres": len(TRIMESTRES)},
        "indice_congelado": {"sha256": INDICE_SHA256, "origem": "local"},
    }
    resultado["execucao"] = e8._execucao(inicio, semente, r, entradas)
    saida.grava_intermediario(por_empresa_ano(m), INTERMEDIARIA)
    destino = saida.grava(resultado, registro.resultado_de(ficha))
    gera_documentos(relatorio_curto=False)
    print(f"{ID}: resultado gravado em {destino.relative_to(RAIZ)}")
    return 0


def por_empresa_ano(m: pd.DataFrame) -> pd.DataFrame:
    """A tabela que fica fora do Git, sem o desfecho (que está na tabela do estudo, pela coluna `linha`)."""
    colunas = [*ip.INGREDIENTES, *(f"falta_{k}" for k in ip.INGREDIENTES), INDICE, SEM_FORNECEDORES, "r2a", "c1",
               *e9.DESEMPENHO, ALAVANCAGEM]  # fmt: skip
    t = m.assign(cik=m.cd_cvm.astype(int), na_lista=lista(ordens(m)[INDICE], m.exercicio.to_numpy(np.int64)))
    return t[["linha", "cik", "exercicio", *colunas, "na_lista"]]


# ---- os documentos gerados do resultado (PT e EN) ----


def gera_documentos(resultado: Path | None = None, relatorio_curto: bool = True) -> list[Path]:
    from chiocca.laboratorio.eua import us_exp_011_textos as textos

    caminho = resultado or registro.RESULTADOS / f"{ID}-v{VERSAO}.json"
    res = json.loads(caminho.read_text(encoding="utf-8"))
    feitos = [saida.grava_documento(textos.documento(res, lang), destino) for lang, destino in DOCUMENTOS.items()]
    if relatorio_curto:
        feitos += [saida.grava_documento(textos.relatorio(res, lang), destino) for lang, destino in RELATORIOS.items()]
    return feitos


if __name__ == "__main__":
    if sys.argv[1:] == ["--documentos"]:
        for p in gera_documentos():
            print(p.relative_to(RAIZ))
    else:
        print(__doc__)
