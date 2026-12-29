"""Quantas listas lacradas até um teste dos dois braços próprios dizer alguma coisa: os números da proposta de
docs/laboratorio/brasil/proposta-dos-bracos.md, pedida por Roberto em 26/12/2026. Exploratório, não registrado.

Nenhum arquivo de demonstrações de 2024 em diante é aberto, e nada é cruzado com correções. As listas e as correções são
sorteadas, pelo desenho das simulações do BR-EXP-006 (`simulacao_v2`), sem mudar nenhuma conta: as mesmas três condições
e os cortes mais duros dele, porque são dois braços. De verdade, só as companhias avaliadas no estudo 1 com a
alavancagem delas, que fazem o papel das futuras, e contagens já publicadas. O exercício de 2022 faz o papel de uma
lista, os de 2020 a 2022, o de três, e os de 2018 a 2022, o de cinco. A chance sorteada para cada braço é a que ele
teve no BR-EXP-006, pelas contagens publicadas, e, ao lado, nenhuma ligação.

Em 26/12/2026 (a segunda mensagem da noite), Roberto pediu mais duas contas, também só com simulação, que ficam noutro
arquivo (`duas-leituras`):

- duas leituras, com três e com cinco listas, e o corte ajustado para olhar duas vezes: o mesmo nas duas, tão alto que,
  sem ligação, a chance de passar em alguma é a de passar numa leitura só com 1,96. As três primeiras listas são os
  exercícios de 2020 a 2022, como na conta de três listas, e as outras duas repetem as companhias de 2018 e de 2019;
- a chance de cada leitura se o acontecimento for qualquer um dos três: a queda do ano, o trimestre para menos ou o
  problema no documento que não seja só forma. A taxa dele não é contada nos dados: sai das contagens já publicadas de
  cada um e da parte dos trimestres que também tinha o problema no documento. A ligação das listas com o problema no
  documento nunca foi medida: a conta é feita com a mesma força nos três e, ao lado, sem ligação nenhuma com ele.

Em 28/12/2026 (à noite), Roberto pediu a chance da lista do motor v2, no mesmo teste (`motor-v2`): a conta é a das duas
leituras, sem mudar nada, e só a força da lista é outra, a de quem acerta 1,5 e 2 vezes o que um sorteio acertaria. O v2
não é medido em nenhum exercício. O que já tinha sido publicado dele, no BR-EXP-002, só é lido, para comparar.

Uso: python -m chiocca.laboratorio.brasil.bracos_proprios [duas-leituras | motor-v2]
"""

from __future__ import annotations

import json
import math
import os
import sys
from collections.abc import Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from chiocca.base import RAIZ
from chiocca.laboratorio import ficha_br, reserva_br, saida
from chiocca.laboratorio.brasil import br_exp_003 as e3
from chiocca.laboratorio.brasil import simulacao_dados_novos as v1
from chiocca.laboratorio.brasil import simulacao_v2 as v2

DO_008 = ficha_br.RESULTADOS / "BR-EXP-008-v1.json"
DO_006 = ficha_br.RESULTADOS / "BR-EXP-006-v2.json"
DESTINO = ficha_br.PASTA / "simulacoes" / "bracos-proprios.json"
LISTAS = (1, 3, 5)
BRACOS = {"demora": ("conduta", "demora"), "indice": ("indice", "indice")}  # a candidata e a regra no BR-EXP-006
CONDICOES = ("ligacao", "acima_da_regra_boba", "acima_do_historico")
JANELA = e3.MEDIDA[1] - e3.MEDIDA[0] + 1
SEMENTE = 20261227
DAS_DUAS = ficha_br.PASTA / "simulacoes" / "bracos-proprios-duas-leituras.json"
DUAS = (3, 5)  # quantas listas em cada uma das duas leituras
CORRECAO, QUALQUER = "correcao_do_ano_ou_de_um_trimestre", "qualquer_dos_tres"
DO_MOTOR_V2 = ficha_br.PASTA / "simulacoes" / "motor-v2-duas-leituras.json"
DO_002 = ficha_br.RESULTADOS / "BR-EXP-002-v1.json"
VEZES_O_SORTEIO = (1.5, 2.0)  # o que se supõe da lista do motor v2 (pedido de Roberto de 28/12/2026)


def publicados() -> dict[str, Any]:
    """As contagens já publicadas de que a conta parte."""
    r = json.loads(DO_008.read_text(encoding="utf-8"))["aprendizado"]["paises"]["brasil"]
    r6 = json.loads(DO_006.read_text(encoding="utf-8"))
    ultimo, corte = r6["universo"]["por_exercicio"][-1], r6["candidatas"]["indice"]["medida"]
    return {
        "acontecimentos": r["acontecimentos"],
        "empresa_anos": r["com_a_medida"],
        "taxa": r["acontecimentos"] / r["com_a_medida"],
        "cobertura": r["com_a_medida"] / r["empresa_anos"],
        "avaliadas_por_exercicio": ultimo["avaliadas"],
        "na_lista_por_exercicio": ultimo["orcamento"],
        "de_que_exercicio": ultimo["exercicio"],
        "corte_de_z": corte["corte_de_z"],
        "percentil": corte["percentil"],
        "bracos": {
            k: _do_braco(r6["candidatas"][c]["medida"]["medidas"]["celulas"], v) for k, (c, v) in BRACOS.items()
        },
    }


def _do_braco(celulas: Sequence[Mapping[str, Any]], regra: str) -> dict[str, Any]:
    """O que o braço acertou no BR-EXP-006, e quantas vezes a chance dos outros a lista dele teve."""
    (c,) = [x for x in celulas if x["regra"] == regra]
    acertos, em_alerta = c["eventos_em_alerta"], c["em_alerta"]
    fora = (c["eventos"] - acertos) / (c["empresa_anos"] - em_alerta)
    return {
        "acertos": acertos,
        "em_alerta": em_alerta,
        "acontecimentos": c["eventos"],
        "empresa_anos": c["empresa_anos"],
        "um_sorteio_acertaria": round(em_alerta * c["eventos"] / c["empresa_anos"], 1),
        "vezes_a_chance_dos_outros": round(acertos / em_alerta / fora, 2),
    }


def tabela(p: Mapping[str, Any], listas: Sequence[int] = LISTAS) -> list[dict[str, Any]]:
    """O que se espera com cada número de listas, com o tamanho do último exercício avaliado no estudo 1."""
    return [
        {
            "listas": q,
            "avaliadas": q * p["avaliadas_por_exercicio"],
            "na_lista": q * p["na_lista_por_exercicio"],
            "correcoes_esperadas": round(q * p["avaliadas_por_exercicio"] * p["taxa"]),
            "um_sorteio_acertaria": round(q * p["na_lista_por_exercicio"] * p["taxa"], 1),
        }
        for q in listas
    ]


def outras(dados: Mapping[str, Any], taxa: float) -> float:
    """O que só entra no histórico: toda reapresentação e toda republicação anual, menos as correções que contam."""
    t = dados["itr"]["com_a_republicacao_anual"]["todas"]
    qualquer = t["reapresentou_o_itr"] + t["republicou_o_ano"] - t["tambem_republicou_o_ano"]
    return float(qualquer / t["empresa_anos"] - taxa)


def estrutura(estudo_1: pd.DataFrame, cobertura: Mapping[int, float], listas: int, rng: np.random.Generator) -> Any:
    """Como `simulacao_dados_novos.estrutura`, com os últimos `listas` exercícios no lugar da medida: o ano é só um
    rótulo, e a conta mede os que caem na janela do BR-EXP-003."""
    e = v1.estrutura(estudo_1, cobertura, rng)
    return e.assign(exercicio=e.exercicio - (JANELA - listas))


def _um_lote(x: tuple[pd.DataFrame, v2.Caso, v1.Taxas, int, int, np.random.SeedSequence]) -> np.ndarray:
    return v2.condicoes_do_lote(*x)[:, 0]


def simula(
    estudo_1: pd.DataFrame,
    taxas: Mapping[str, float],
    cobertura: Mapping[int, float],
    cortes: tuple[float, float],
    persistencias: Sequence[float],
    efeitos: Sequence[float],
    listas: Sequence[int] = LISTAS,
    simulacoes: int = e3.SIMULACOES,
    reamostragens: int = e3.REAMOSTRAGENS_DA_SIMULACAO,
    semente: int = SEMENTE,
    processos: int = 1,
) -> list[dict[str, Any]]:
    """A chance de um braço cumprir cada uma das três condições do BR-EXP-006, e as três juntas, com os `cortes` (o de z
    e o percentil) de quando são dois. O outro braço não entra na conta: cada um tem a própria leitura. O resultado não
    depende do número de processos."""
    casos = [(q, p, f) for q in listas for p in persistencias for f in efeitos]
    lotes = [min(e3.LOTE, simulacoes - i) for i in range(0, simulacoes, e3.LOTE)]
    sementes = iter(np.random.SeedSequence(semente).spawn(2 * len(casos) * len(lotes)))
    por_ano = {a: dict(taxas) for a in range(min(cobertura) - JANELA, max(cobertura) + 1)}  # o rótulo pode recuar
    pedidos = []
    for q, p, f in casos:
        for k in lotes:
            e = estrutura(estudo_1, cobertura, q, np.random.default_rng(next(sementes)))
            pedidos.append((e, v2.Caso((v1.SORTEADA,), (f,), p, *cortes), por_ano, k, reamostragens, next(sementes)))
    if processos == 1:
        feitos = [_um_lote(x) for x in pedidos]
    else:
        with ProcessPoolExecutor(processos, mp_context=get_context("spawn")) as ex:
            feitos = list(ex.map(_um_lote, pedidos))
    out = []
    for i, (q, p, f) in enumerate(casos):
        cumpre = np.concatenate(feitos[i * len(lotes) : (i + 1) * len(lotes)])[:, : len(CONDICOES)]
        chances = {c: round(float(cumpre[:, j].mean()), 3) for j, c in enumerate(CONDICOES)}
        vence = round(float(cumpre.all(axis=1).mean()), 3)
        out.append({"listas": q, "persistencia": round(p, 2), "efeito": f, **chances, e3.VENCE: vence})
    return out


# ---- duas leituras e o acontecimento mais largo ----


def _passa_em_alguma(corte: float, fracao: float) -> float:
    """Sem ligação, a chance de passar do `corte` em alguma das duas leituras, quando a primeira tem a `fracao` dos
    acontecimentos da segunda: dois números normais com a correlação √fracao, integrados pela quadratura de Gauss."""
    r = math.sqrt(fracao)
    x, peso = np.polynomial.legendre.leggauss(200)
    x, peso = (corte + 9) / 2 * x + (corte - 9) / 2, (corte + 9) / 2 * peso
    densidade = np.exp(-x * x / 2) / math.sqrt(2 * math.pi)
    outra = np.array([_acima((r * v - corte) / math.sqrt(1 - r * r)) for v in x.tolist()])
    return 1 - float((peso * densidade * outra).sum())


def _acima(z: float) -> float:
    return 0.5 * math.erfc(z / math.sqrt(2))


def corte_de_duas(corte: float, fracao: float) -> float:
    """O corte, igual nas duas leituras, que sem ligação passa em alguma delas tanto quanto uma leitura só passa do
    `corte` (com a mesma quantidade de acontecimentos em cada metade, é o 2,178 de Pocock)."""
    de, ate = corte, corte + 1
    for _ in range(60):
        meio = (de + ate) / 2
        de, ate = (meio, ate) if _passa_em_alguma(meio, fracao) > _acima(corte) else (de, meio)
    return ate


def dos_tres(p: Mapping[str, Any]) -> dict[str, Any]:
    """A taxa de "qualquer um dos três", pelas contagens publicadas: a do ano ou do trimestre mais a do problema no
    documento em 2018 a 2022, menos a parte que tem os dois (a dos trimestres para menos que também o tinham)."""
    documento = json.loads(v2.CONTAGEM.read_text(encoding="utf-8"))["problema_no_documento"]["periodos"]
    juntos = json.loads(v1.CONTAGEM.read_text(encoding="utf-8"))["desfechos_novos"]["os_dois_juntos"]
    d = documento[f"{e3.MEDIDA[0]}-{e3.MEDIDA[1]}"]
    do_documento, parte = d["acontecimentos"] / d["empresa_anos"], juntos["os_dois"] / juntos["trimestre_para_menos"]
    return {
        "problema_no_documento": {k: d[k] for k in ("acontecimentos", "empresa_anos")},
        "trimestres_para_menos": juntos["trimestre_para_menos"],
        "trimestres_com_o_problema_no_documento": juntos["os_dois"],
        "taxa": p["taxa"] + do_documento - parte * p["taxa"],
    }


def diluido(efeito: float, com_ligacao: float, taxa: float, na_lista: float) -> float:
    """Quantas vezes a chance dos outros a lista tem no acontecimento inteiro (`taxa`), quando ela só tem `efeito` vezes
    na parte com ligação (`com_ligacao`) e a mesma chance dos outros no resto."""
    dos_outros = com_ligacao / (1 + na_lista * (efeito - 1))
    return (dos_outros * efeito + taxa - com_ligacao) / (dos_outros + taxa - com_ligacao)


def com_mais_duas(estudo_1: pd.DataFrame) -> pd.DataFrame:
    """Os exercícios até 2022 e, depois deles, uma cópia de 2018 e outra de 2019, com o ano e a data adiante."""
    ultimo, novos = e3.MEDIDA[1], DUAS[1] - DUAS[0]
    partes = [estudo_1[estudo_1.exercicio <= ultimo]]
    for i in range(novos):
        copia = estudo_1[estudo_1.exercicio == e3.MEDIDA[0] + i]
        datas = copia.dt_refer.str.replace(r"^\d{4}", str(ultimo + 1 + i), regex=True)
        partes.append(copia.assign(exercicio=ultimo + 1 + i, dt_refer=datas))
    return pd.concat(partes, ignore_index=True)


def _duas_de_um_lote(x: tuple[pd.DataFrame, v2.Caso, v1.Taxas, int, int, np.random.SeedSequence]) -> np.ndarray:
    """As três condições em cada simulação e em cada uma das duas leituras: a primeira só com as primeiras listas."""
    e, caso, por_ano, k, reamostragens, semente = x
    rng = np.random.default_rng(semente)
    s = v2.sorteia_o_lote(e, caso, por_ano, k, rng)
    out = []
    for listas in DUAS:
        na_leitura = e.exercicio.between(e3.MEDIDA[0], e3.MEDIDA[0] + listas - 1) & e.comparavel
        linhas = np.flatnonzero(na_leitura.to_numpy(bool))
        [m] = v2.medidas_do_lote(e, caso.candidatas, s, linhas, (caso.percentil,), reamostragens, rng)
        out.append(np.stack([m.z >= caso.z, m.contra_a_regra_boba[0] > 0, m.contra_o_historico[0] > 0], axis=1))
    return np.stack(out, axis=1)


def simula_duas(
    estudo_1: pd.DataFrame,
    taxas: Mapping[str, float],
    cobertura: float,
    cortes: tuple[float, float],
    persistencias: Sequence[float],
    efeitos: Sequence[float],
    simulacoes: int = e3.SIMULACOES,
    reamostragens: int = e3.REAMOSTRAGENS_DA_SIMULACAO,
    semente: int = SEMENTE,
    processos: int = 1,
) -> list[dict[str, Any]]:
    """A chance de um braço cumprir a primeira condição, e as três juntas, já na primeira leitura e até a segunda. O
    resultado não depende do número de processos."""
    casos = [(p, f) for p in persistencias for f in efeitos]
    lotes = [min(e3.LOTE, simulacoes - i) for i in range(0, simulacoes, e3.LOTE)]
    sementes = iter(np.random.SeedSequence((semente, len(DUAS))).spawn(2 * len(casos) * len(lotes)))
    anos = range(2010, e3.MEDIDA[1] + 1 + DUAS[1] - DUAS[0])
    por_ano = {a: dict(taxas) for a in range(anos[0] - JANELA, anos[-1] + 1)}  # o rótulo recua
    mundo, cobre = com_mais_duas(estudo_1), {a: cobertura for a in anos}
    pedidos = []
    for p, f in casos:
        for k in lotes:
            # as cinco listas caem na janela da medida: os rótulos recuam os dois exercícios a mais
            e = estrutura(mundo, cobre, DUAS[0], np.random.default_rng(next(sementes)))
            pedidos.append((e, v2.Caso((v1.SORTEADA,), (f,), p, *cortes), por_ano, k, reamostragens, next(sementes)))
    if processos == 1:
        feitos = [_duas_de_um_lote(x) for x in pedidos]
    else:
        with ProcessPoolExecutor(processos, mp_context=get_context("spawn")) as ex:
            feitos = list(ex.map(_duas_de_um_lote, pedidos))
    out = []
    for i, (p, f) in enumerate(casos):
        cumpre = np.concatenate(feitos[i * len(lotes) : (i + 1) * len(lotes)])
        em_cada = {CONDICOES[0]: cumpre[:, :, 0], e3.VENCE: cumpre.all(axis=2)}
        na_primeira = {c: round(float(v[:, 0].mean()), 3) for c, v in em_cada.items()}
        ate_a_segunda = {c: round(float(v.any(axis=1).mean()), 3) for c, v in em_cada.items()}
        out.append({"persistencia": round(p, 2), "efeito": f,
                    "na_primeira": na_primeira, "ate_a_segunda": ate_a_segunda})  # fmt: skip
    return out


def _os_cortes_de_duas(p: Mapping[str, Any]) -> tuple[float, float]:
    """O corte de z e o percentil de cada uma das duas leituras."""
    z = round(corte_de_duas(p["corte_de_z"], DUAS[0] / DUAS[1]), 2)
    return z, round(100 * _acima(z), 1)


# ---- a lista do motor v2 ----


def contra_as_outras(vezes_o_sorteio: float, na_lista: float) -> float:
    """Quantas vezes a chance das outras têm as companhias da lista, quando ela acerta `vezes_o_sorteio` o que uma
    lista sorteada do mesmo tamanho acertaria. `na_lista` é a parte das companhias que está na lista."""
    return vezes_o_sorteio * (1 - na_lista) / (1 - vezes_o_sorteio * na_lista)


def diferenca_suposta(vezes_o_sorteio: float, taxa: float, na_lista: float) -> float:
    """A taxa de acontecimentos na lista menos a das outras, com a mesma suposição."""
    das_outras = taxa * (1 - vezes_o_sorteio * na_lista) / (1 - na_lista)
    return vezes_o_sorteio * taxa - das_outras


def publicado_do_v2() -> dict[str, Any]:
    """O que o BR-EXP-002 já publicou do v2 (as quedas anuais de 2010 a 2022, dentro dos decis de alavancagem) e a
    diferença que cada suposição teria dado ali. Só lê o resultado publicado."""
    r = json.loads(DO_002.read_text(encoding="utf-8"))
    qual = {"regra": "v2", "desfecho": "queda", "comparacao": "nos_decis"}
    (c,) = [i for i in r["medidas"]["celulas"] if {k: i[k] for k in qual} == qual]
    taxa, na_lista = c["eventos"] / c["empresa_anos"], c["em_alerta"] / c["empresa_anos"]
    return {
        "em_alerta": c["em_alerta"],
        "acertos": c["eventos_em_alerta"],
        "acontecimentos": c["eventos"],
        "empresa_anos": c["empresa_anos"],
        "um_sorteio_acertaria": round(c["em_alerta"] * taxa, 1),
        "diferenca_pp": round(100 * c["dr"], 2),
        "intervalo_95_pp": [round(100 * v, 2) for v in c["intervalo_95"]],
        "estado": c["estado"],
        "a_suposicao_daria_pp": {str(v): round(100 * diferenca_suposta(v, taxa, na_lista), 2) for v in VEZES_O_SORTEIO},
    }


def tamanhos(estudo_1: pd.DataFrame, listas: Sequence[int] = LISTAS) -> dict[str, int]:
    """Quantas empresa-anos avaliadas a simulação tem com cada número de listas (as dos últimos exercícios)."""
    s = estudo_1[estudo_1.amostra.eq("nao_financeira") & estudo_1.avaliada.astype(bool)]
    return {str(q): int(s.exercicio.between(e3.MEDIDA[1] - q + 1, e3.MEDIDA[1]).sum()) for q in listas}


def _o_que_entra() -> tuple[dict[str, str], pd.DataFrame, dict[int, float], tuple[float, float]]:
    """O arquivo do estudo 1, conferido pelo SHA-256 registrado antes de ler, a parte que dá para medir em cada
    exercício e quantas vezes a chance dos outros tem quem já corrigiu."""
    entradas = {"sinais_do_estudo_1": ficha_br.sha_registrado("sinais_do_estudo_1")}
    if problemas := reserva_br.confere_entradas(entradas):
        raise SystemExit(f"a entrada local não tem o SHA-256 registrado; nada é lido: {problemas}")
    dados = json.loads(v1.CONTAGEM.read_text(encoding="utf-8"))
    cobertura = {int(a): publicados()["cobertura"] for a in dados["universo"]["por_exercicio"]}
    return entradas, reserva_br.le_sinais_do_estudo_1(), cobertura, (v1.persistencia_anual(), v1.OUTRA_PERSISTENCIA)


def grava_as_duas() -> Path:
    p = publicados()
    entradas, estudo_1, cobertura, persistencias = _o_que_entra()
    so_historico = outras(json.loads(v1.CONTAGEM.read_text(encoding="utf-8")), p["taxa"])
    tres, na_lista = dos_tres(p), p["na_lista_por_exercicio"] / p["avaliadas_por_exercicio"]
    cortes = _os_cortes_de_duas(p)
    forca = {k: b["vezes_a_chance_dos_outros"] for k, b in p["bracos"].items()}
    so_nas_correcoes = {k: round(diluido(f, p["taxa"], tres["taxa"], na_lista), 2) for k, f in forca.items()}
    taxas = {q: {e3.QUEDA: x, "outras": so_historico} for q, x in ((CORRECAO, p["taxa"]), (QUALQUER, tres["taxa"]))}
    efeitos = {CORRECAO: (1.0, *forca.values()), QUALQUER: (1.0, *forca.values(), *so_nas_correcoes.values())}
    processos = os.cpu_count() or 1
    uma = simula(estudo_1, taxas[QUALQUER], cobertura, (p["corte_de_z"], p["percentil"]), persistencias,
                 efeitos[QUALQUER], semente=SEMENTE + 1, processos=processos)  # fmt: skip
    duas = {q: simula_duas(estudo_1, taxas[q], p["cobertura"], cortes, persistencias, efeitos[q], processos=processos)
            for q in (CORRECAO, QUALQUER)}  # fmt: skip
    resultado = {
        "gerado_por": "python -m chiocca.laboratorio.brasil.bracos_proprios duas-leituras",
        "o_que_e": "a chance de cada leitura dos dois braços próprios com duas leituras e com um acontecimento mais "
        "largo, com listas e acontecimentos sorteados e contagens já publicadas; nenhum arquivo de demonstrações de "
        "2024 em diante é aberto, e nada é cruzado com correções",
        "empresa_anos_avaliadas": tamanhos(estudo_1),
        "cobertura": p["cobertura"],
        "qualquer_dos_tres": tres,
        "forca": {"igual_nos_tres": forca, "so_nas_correcoes": so_nas_correcoes},
        "duas_leituras": {"listas": list(DUAS), "corte_de_z": cortes[0], "percentil": cortes[1]},
        "simulacoes": e3.SIMULACOES,
        "reamostragens": e3.REAMOSTRAGENS_DA_SIMULACAO,
        "semente": SEMENTE,
        "taxas": {q: {k: round(v, 5) for k, v in x.items()} for q, x in taxas.items()},
        "quem_ja_teve_tem_quantas_vezes_a_chance": [round(x, 2) for x in persistencias],
        "uma_leitura_qualquer_dos_tres": uma,
        "linhas_das_duas": duas,
        "entradas": entradas,
    }
    return saida.grava(resultado, DAS_DUAS)


def grava_a_do_motor_v2() -> Path:
    p = publicados()
    entradas, estudo_1, _, persistencias = _o_que_entra()
    so_historico = outras(json.loads(v1.CONTAGEM.read_text(encoding="utf-8")), p["taxa"])
    taxas, cortes = {e3.QUEDA: p["taxa"], "outras": so_historico}, _os_cortes_de_duas(p)
    na_lista = p["na_lista_por_exercicio"] / p["avaliadas_por_exercicio"]
    efeitos = {str(v): round(contra_as_outras(v, na_lista), 2) for v in VEZES_O_SORTEIO}
    linhas = simula_duas(estudo_1, taxas, p["cobertura"], cortes, persistencias, (1.0, *efeitos.values()),
                         processos=os.cpu_count() or 1)  # fmt: skip
    resultado = {
        "gerado_por": "python -m chiocca.laboratorio.brasil.bracos_proprios motor-v2",
        "o_que_e": "a chance de cada leitura da lista do motor v2, no mesmo teste dos dois braços próprios, se ela "
        "acertar 1,5 e 2 vezes o que um sorteio acertaria, com listas e correções sorteadas; o v2 não é medido em "
        "nenhum exercício, e o que já estava publicado dele só é lido",
        "empresa_anos_avaliadas": tamanhos(estudo_1),
        "cobertura": p["cobertura"],
        "na_lista": round(na_lista, 4),
        "vezes_a_chance_das_outras": efeitos,
        "duas_leituras": {"listas": list(DUAS), "corte_de_z": cortes[0], "percentil": cortes[1]},
        "publicado_do_v2": publicado_do_v2(),
        "simulacoes": e3.SIMULACOES,
        "reamostragens": e3.REAMOSTRAGENS_DA_SIMULACAO,
        "semente": SEMENTE,
        "taxas": {k: round(v, 5) for k, v in taxas.items()},
        "quem_ja_teve_tem_quantas_vezes_a_chance": [round(x, 2) for x in persistencias],
        "linhas": linhas,
        "entradas": entradas,
    }
    return saida.grava(resultado, DO_MOTOR_V2)


def grava() -> Path:
    p = publicados()
    entradas, estudo_1, cobertura, persistencias = _o_que_entra()
    taxas = {e3.QUEDA: p["taxa"], "outras": outras(json.loads(v1.CONTAGEM.read_text(encoding="utf-8")), p["taxa"])}
    efeitos = (1.0, *(b["vezes_a_chance_dos_outros"] for b in p["bracos"].values()))
    linhas = simula(estudo_1, taxas, cobertura, (p["corte_de_z"], p["percentil"]), persistencias, efeitos,
                    processos=os.cpu_count() or 1)  # fmt: skip
    resultado = {
        "gerado_por": "python -m chiocca.laboratorio.brasil.bracos_proprios",
        "o_que_e": "quantas listas lacradas até um teste do índice de pesos iguais e da demora dizer alguma coisa, com "
        "listas e correções sorteadas e contagens já publicadas; nenhum arquivo de demonstrações de 2024 em diante é "
        "aberto, e nada é cruzado com correções",
        "publicados": p,
        "tabela": tabela(p),
        "simulacoes": e3.SIMULACOES,
        "reamostragens": e3.REAMOSTRAGENS_DA_SIMULACAO,
        "semente": SEMENTE,
        "taxas": {k: round(v, 5) for k, v in taxas.items()},
        "quem_ja_teve_tem_quantas_vezes_a_chance": [round(x, 2) for x in persistencias],
        "linhas": linhas,
        "entradas": entradas,
    }
    return saida.grava(resultado, DESTINO)


if __name__ == "__main__":
    if sys.argv[1:] == ["duas-leituras"]:
        print(grava_as_duas().relative_to(RAIZ))
    elif sys.argv[1:] == ["motor-v2"]:
        print(grava_a_do_motor_v2().relative_to(RAIZ))
    elif len(sys.argv) > 1:
        print(__doc__)
    else:
        print(grava().relative_to(RAIZ))
