"""A fração de informação, as fronteiras, a correção de escala e as decisões da confirmação (rascunho do pré-registro,
seções 1.1, 1.2 e 3; seção 9.2, item 5).

Só aritmética sobre números já calculados: nada aqui lê dado nenhum. A fração recebe só contagens de empresa-anos,
feitas antes de qualquer contagem com o desfecho. O gasto de alfa e a probabilidade conjunta são os do laboratório
(`poder_sequencial.gasto` e `continua_e_rejeita`), e Holm é o do `poder_r2a`, chamados sem mudar nenhuma linha.
"""

from __future__ import annotations

import json
import math
from dataclasses import asdict, dataclass
from pathlib import Path
from statistics import NormalDist
from typing import Any

from chiocca.base import RAIZ
from chiocca.confirmacao_eua import analises
from chiocca.laboratorio.eua import poder_r2a
from chiocca.laboratorio.eua import poder_sequencial as ps

ALFA = 0.05
TIPO = "obrien_fleming"
# Os desvios de z sem efeito do PODER-CALIBRACAO-v1.json (1,0784 e 1,0615), arredondados a duas casas; só na principal.
ESCALA = {analises.INTERMEDIARIA: 1.08, analises.FINAL: 1.06}
BONFERRONI = ALFA / 2  # com um dos dois p das secundárias ausente, a outra é testada a 0,025 (decisão de 08/12)
BORDA = 0.95  # t1 a partir daqui: a intermediária só descreve, e a final usa a fronteira de 1,645 (decisão de 08/12)
RESULTADO = RAIZ / "docs" / "eua_resultado.json"
SEQUENCIAL = RAIZ / "docs" / "laboratorio" / "resultados" / "PODER-SEQUENCIAL-v1.json"
N = NormalDist()


def planejadas(anos: range = analises.PLANEJADAS, resultado: Path = RESULTADO) -> int:
    """As empresa-anos planejadas: a média das avaliadas pelo v1 por exercício nos anos dados, vezes o número de
    exercícios da final (5), do resultado registrado do estudo dos EUA (`por_exercicio`, `avaliadas_v1`). Com 2020 a
    2024, 12.084; no ensaio, com 2013 a 2017."""
    por = json.loads(resultado.read_text(encoding="utf-8"))["por_exercicio"]
    total = sum(int(por[str(a)]["avaliadas_v1"]) for a in anos)
    return round(total / len(anos) * len(analises.EXERCICIOS))


def planejadas_da(a: analises.Analise, resultado: Path = RESULTADO) -> int:
    """As planejadas da análise: as de 2020 a 2024, ou as de 2013 a 2017 no ensaio (tudo deslocado 7 anos)."""
    return planejadas(analises.PLANEJADAS_DO_ENSAIO if a.ensaio else analises.PLANEJADAS, resultado)


def fracao(observadas: int, planejadas: int) -> float:
    """A fração de informação, t = empresa-anos observadas ÷ planejadas (seção 3). Recebe só contagens."""
    if observadas <= 0 or planejadas <= 0:
        raise ValueError(f"contagens sem sentido para a fração: {observadas} observadas, {planejadas} planejadas")
    return observadas / planejadas


def fracao_esperada(papel: str, sequencial: Path = SEQUENCIAL) -> float:
    """A fração esperada de cada análise, para a frase da seção 5, item 6 (com cobertura menor, um nulo diz menos): na
    intermediária, a fração planejada da simulação (0,607, `fracao_de_informacao_planejada` do
    PODER-SEQUENCIAL-v1.json); na final, 1 (as planejadas inteiras)."""
    if papel == analises.FINAL:
        return 1.0
    if papel == analises.INTERMEDIARIA:
        return float(json.loads(sequencial.read_text(encoding="utf-8"))["fracao_de_informacao_planejada"])
    raise ValueError(f"a leitura anual não tem fração de informação: {papel}")


def _finito(x: float) -> float | None:
    """O número para o JSON da análise: o ausente (nan ou infinito) vira None."""
    return x if math.isfinite(x) else None


def p_unilateral(z: float) -> float:
    """1 − Φ(z), o p unilateral das secundárias; ausente (nan) quando z não é finita."""
    return 0.5 * math.erfc(z / math.sqrt(2)) if math.isfinite(z) else math.nan


@dataclass(frozen=True)
class Intermediaria:
    """A fronteira da intermediária, guardada no JSON dela para a final: a fração observada t1, se a intermediária
    testa (t1 < 0,95), o alfa gasto α(t1) e a fronteira c1 = Φ⁻¹(1 − α(t1)) (infinita quando só descreve)."""

    t1: float
    testa: bool
    gasto: float
    c1: float

    def para_json(self) -> dict[str, Any]:
        d = asdict(self)
        d["c1"] = None if math.isinf(self.c1) else self.c1
        return d

    @classmethod
    def de_json(cls, d: dict[str, Any]) -> Intermediaria:
        return cls(float(d["t1"]), bool(d["testa"]), float(d["gasto"]), math.inf if d["c1"] is None else float(d["c1"]))


def fronteira_intermediaria(t1: float) -> Intermediaria:
    """c1 = Φ⁻¹(1 − α(t1)) pelo gasto de O'Brien-Fleming de Lan-DeMets com a fração observada; com t1 ≥ 0,95, a
    intermediária não testa (nenhum alfa gasto). Uma fração baixa (abaixo de 0,30) testa do mesmo jeito (seção 5,
    item 6); com t1 abaixo de cerca de 0,056, o alfa gasto arredonda para zero, e c1 fica infinita: a intermediária
    testa, mas não pode parar (achado do teste sintético do ensaio, 08/12/2026)."""
    if not (math.isfinite(t1) and t1 > 0):
        raise ValueError(f"fração da intermediária sem sentido: {t1}")
    if t1 >= BORDA:
        return Intermediaria(t1, False, 0.0, math.inf)
    a1 = ps.gasto(t1, ALFA, TIPO)
    return Intermediaria(t1, True, a1, N.inv_cdf(1 - a1) if a1 > 0 else math.inf)


def fronteira_final(inter: Intermediaria, t1_linha: float) -> float:
    """c2 gasta todo o alfa que sobrou, dado que a intermediária não parou: P(Z1 < c1 e Z2 ≥ c2) = 0,05 − α(t1), com
    correlação √t1′, t1′ = observadas de 2025 a 2027 ÷ observadas de 2025 a 2029, ambas contadas na final. A mesma
    bisseção de `poder_sequencial.fronteiras`, que a reproduz quando t1′ = t1. Pela regra de borda, Φ⁻¹(0,95). Com c1
    infinita (nenhum alfa gasto), P(Z1 < c1 e Z2 ≥ c2) = P(Z2 ≥ c2), e c2 = Φ⁻¹(1 − 0,05), sem integração."""
    if not inter.testa:
        return N.inv_cdf(1 - ALFA)
    if not 0 < t1_linha < 1:
        raise ValueError(f"t1′ fora de (0, 1): {t1_linha}")
    resto, rho = ALFA - inter.gasto, math.sqrt(t1_linha)
    if math.isinf(inter.c1):
        return N.inv_cdf(1 - resto)
    lo, hi = 0.0, 8.0
    for _ in range(80):
        meio = (lo + hi) / 2
        lo, hi = (meio, hi) if ps.continua_e_rejeita(inter.c1, meio, rho) > resto else (lo, meio)
    return (lo + hi) / 2


def decide_principal(z: float, papel: str, fronteira: float, testa: bool = True) -> dict[str, Any]:
    """A decisão da principal: z dividida pelo fator de escala da análise (1,08 na intermediária, 1,06 na final) e
    comparada com a fronteira; rejeita só por eficácia, se a z corrigida for igual ou maior. Quando a análise não testa
    (a regra de borda, ou a final depois de a intermediária ter parado), só descreve: `rejeita` fica ausente."""
    corrigida = z / ESCALA[papel]
    rejeita = (math.isfinite(corrigida) and corrigida >= fronteira) if testa else None
    return {
        "papel": papel,
        "z": _finito(z),
        "fator_de_escala": ESCALA[papel],
        "z_corrigida": _finito(corrigida),
        "fronteira": _finito(fronteira),
        "testa": testa,
        "rejeita": rejeita,
    }


def secundarias(z_c1: float, z_r2a: float) -> dict[str, dict[str, Any]]:
    """A família {C1, R2a}, só na final, sem fator de escala: p = 1 − Φ(z) de cada uma e Holm a 5% (o menor p rejeita
    se for no máximo 0,025; só então o outro, se for no máximo 0,05). Se um dos dois p estiver ausente (decisão de
    Roberto de 08/12/2026), a outra é testada a 0,025 (Bonferroni para a família de 2), e a ausente é relatada como não
    calculada (`calculada` falso, `rejeita` None); sem nenhum dos dois, nenhuma é testada. Os ausentes vão para o JSON
    como None, e `regra` diz qual correção valeu."""
    p = [p_unilateral(z_c1), p_unilateral(z_r2a)]
    ok = [math.isfinite(x) for x in p]
    rejeita: list[bool | None]
    if all(ok):
        regra: str | None = "holm"
        rejeita = list(poder_r2a.holm(p, ALFA))
    elif any(ok):
        regra = "bonferroni"
        rejeita = [x <= BONFERRONI if calculada else None for x, calculada in zip(p, ok)]
    else:
        regra = None
        rejeita = [None, None]
    nomes = ("C1", "R2a")
    return {
        nome: {"z": _finito(z), "p": _finito(pv), "calculada": c, "regra": regra, "rejeita": r}
        for nome, z, pv, c, r in zip(nomes, (z_c1, z_r2a), p, ok, rejeita)
    }


def intermediaria(z: float, observadas: int, planejadas: int) -> dict[str, Any]:
    """A intermediária da principal: a fração com as observadas de 2025 a 2027, a fronteira e a decisão."""
    f = fronteira_intermediaria(fracao(observadas, planejadas))
    return {
        "observadas": observadas,
        "planejadas": planejadas,
        "fronteira": f.para_json(),
        "principal": decide_principal(z, analises.INTERMEDIARIA, f.c1, f.testa),
    }


def final(
    inter: Intermediaria,
    parou: bool,
    z: float,
    observadas_da_intermediaria: int,
    observadas: int,
    z_c1: float,
    z_r2a: float,
) -> dict[str, Any]:
    """A final: c2 com t1 e c1 guardados na intermediária e t1′ com as observadas contadas na final; a principal só é
    testada se a intermediária não parou; as secundárias são testadas sempre, mesmo que a principal tenha parado."""
    t1_linha = fracao(observadas_da_intermediaria, observadas)
    c2 = fronteira_final(inter, t1_linha) if not parou else math.nan
    return {
        "observadas_da_intermediaria": observadas_da_intermediaria,
        "observadas": observadas,
        "t1_linha": t1_linha,
        "intermediaria": inter.para_json(),
        "parou_na_intermediaria": parou,
        "principal": decide_principal(z, analises.FINAL, c2, testa=not parou),
        "secundarias": secundarias(z_c1, z_r2a),
    }
