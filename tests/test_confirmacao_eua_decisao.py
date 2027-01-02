"""As regras de decisão da confirmação dos EUA (rascunho do pré-registro, seções 1.1, 1.2 e 3), com casos montados à
mão: a fração, as fronteiras, a regra de borda, a correção de escala e Holm. Nada aqui lê dado nenhum; nada congelado
nem carimbado."""

from __future__ import annotations

import json
import math
from statistics import NormalDist

import numpy as np
import pytest

from chiocca.base import RAIZ
from chiocca.confirmacao_eua import analises, decisao
from chiocca.laboratorio.eua import poder_sequencial as ps

RESULTADOS = RAIZ / "docs" / "laboratorio" / "resultados"
N = NormalDist()


def _json(nome: str) -> dict:
    return json.loads((RESULTADOS / nome).read_text(encoding="utf-8"))


def _textos() -> dict[str, str]:
    return {
        "pt": (RAIZ / "docs" / "pre-registro-confirmacao-eua-rascunho.md").read_text(encoding="utf-8"),
        "en": (RAIZ / "docs" / "en" / "us-confirmation-preregistration-draft.md").read_text(encoding="utf-8"),
    }


def test_planejadas_do_resultado_registrado_e_do_ensaio() -> None:
    por = json.loads((RAIZ / "docs" / "eua_resultado.json").read_text(encoding="utf-8"))["por_exercicio"]
    assert decisao.planejadas() == sum(por[str(a)]["avaliadas_v1"] for a in range(2020, 2025)) == 12084
    assert decisao.planejadas(analises.PLANEJADAS_DO_ENSAIO) == sum(
        por[str(a)]["avaliadas_v1"] for a in range(2013, 2018)
    )
    assert decisao.planejadas_da(analises.ANALISES["intermediaria"]) == 12084
    assert decisao.planejadas_da(analises.ENSAIO["ensaio_intermediaria"]) == decisao.planejadas(range(2013, 2018))
    for lingua, texto in _textos().items():
        assert ("**12.084**" if lingua == "pt" else "**12,084**") in texto


def test_fracao_esperada_de_cada_analise() -> None:
    """A fração esperada da frase da seção 5, item 6: a planejada da simulação (0,607) na intermediária e 1 na final."""
    assert (
        decisao.fracao_esperada(analises.INTERMEDIARIA)
        == _json("PODER-SEQUENCIAL-v1.json")["fracao_de_informacao_planejada"]
    )
    assert round(decisao.fracao_esperada(analises.INTERMEDIARIA), 3) == 0.607
    assert decisao.fracao_esperada(analises.FINAL) == 1.0
    with pytest.raises(ValueError, match="leitura anual"):
        decisao.fracao_esperada(analises.DESCRICAO)


def test_fracao_so_com_contagens() -> None:
    assert decisao.fracao(7334, 12084) == 7334 / 12084
    assert decisao.fracao(13000, 12084) > 1  # cobertura acima da planejada: a regra de borda decide
    for obs, plan in ((0, 12084), (-1, 12084), (100, 0)):
        with pytest.raises(ValueError):
            decisao.fracao(obs, plan)


def test_gasto_e_fronteira_da_intermediaria_a_mao() -> None:
    """α(t) = 2 − 2Φ(z₀,₉₇₅/√t) e c1 = Φ⁻¹(1 − α(t)), com valores calculados à parte; t = 1 gasta os 5% inteiros."""
    for t, gasto, c1 in (
        (0.5, 0.005574596680784527, 2.537987603442782),
        (0.2, 1.1726446842441618e-05, 4.22919505930145),  # fração baixa (abaixo de 0,30): testa do mesmo jeito
    ):
        f = decisao.fronteira_intermediaria(t)
        assert f.testa and f.gasto == pytest.approx(gasto, abs=1e-12) and f.c1 == pytest.approx(c1, abs=1e-9)
    assert ps.gasto(1.0, 0.05, "obrien_fleming") == pytest.approx(0.05, abs=1e-12)
    for t in (0.0, -0.1, math.nan):
        with pytest.raises(ValueError):
            decisao.fronteira_intermediaria(t)


def test_fronteiras_da_simulacao_e_do_rascunho() -> None:
    """Com a fração planejada da simulação (0,607) e t1′ = t1, as fronteiras são as do PODER-SEQUENCIAL-v1.json e as do
    rascunho (2,262 e 1,681), pela mesma bisseção de `poder_sequencial.fronteiras`."""
    seq = _json("PODER-SEQUENCIAL-v1.json")
    t1, of = seq["fracao_de_informacao_planejada"], seq["fronteiras"]["obrien_fleming"]
    f = decisao.fronteira_intermediaria(t1)
    c2 = decisao.fronteira_final(f, t1)
    assert f.c1 == pytest.approx(of["c1"], abs=1e-12) and f.gasto == pytest.approx(of["gasto_intermediaria"], abs=1e-15)
    assert c2 == pytest.approx(of["c2"], abs=1e-12)
    assert c2 == ps.fronteiras(t1, 0.05, "obrien_fleming")["c2"]
    assert f"{f.c1:.3f}" == "2.262" and f"{c2:.3f}" == "1.681"
    for lingua, texto in _textos().items():
        linhas = texto.splitlines()
        for nome, valor in (("c₁", f"{f.c1:.3f}"), ("c₂", f"{c2:.3f}")):  # a tabela da seção 3
            assert linhas.count(f"| {nome} | {valor.replace('.', ',') if lingua == 'pt' else valor} |") == 1


def test_fronteira_final_com_t1_linha_diferente_gasta_o_resto_do_alfa() -> None:
    """Com t1 = 0,55 na intermediária e t1′ = 0,62 na final, P(Z1 < c1 e Z2 ≥ c2) = 0,05 − α(t1): conferido por uma
    simulação à parte, com 2 milhões de pares normais de correlação √t1′ (erro-padrão de Monte Carlo ≈ 0,00014)."""
    f = decisao.fronteira_intermediaria(0.55)
    c2 = decisao.fronteira_final(f, 0.62)
    rho = math.sqrt(0.62)
    rng = np.random.default_rng(20270430)
    x, y = rng.standard_normal((2, 2_000_000))
    z2 = rho * x + math.sqrt(1 - rho**2) * y
    conjunta = float(np.mean((x < f.c1) & (z2 >= c2)))
    assert conjunta == pytest.approx(0.05 - f.gasto, abs=6e-4)
    assert float(np.mean((x >= f.c1) | (z2 >= c2))) == pytest.approx(0.05, abs=6e-4)  # o erro tipo I total
    assert c2 != pytest.approx(decisao.fronteira_final(f, 0.55), abs=1e-6)  # t1′ entra na correlação
    for t1_linha in (0.0, 1.0, 1.2):
        with pytest.raises(ValueError):
            decisao.fronteira_final(f, t1_linha)


def test_regra_de_borda() -> None:
    """t1 ≥ 0,95: a intermediária não testa (nenhum alfa gasto, `rejeita` ausente) e a final usa Φ⁻¹(0,95) ≈ 1,645,
    qualquer que seja t1′; logo abaixo de 0,95, testa."""
    for t1 in (0.95, 1.10):
        f = decisao.fronteira_intermediaria(t1)
        assert not f.testa and f.gasto == 0 and math.isinf(f.c1)
        assert decisao.fronteira_final(f, 0.6) == decisao.fronteira_final(f, 0.9) == N.inv_cdf(0.95)
        assert f"{decisao.fronteira_final(f, 0.6):.3f}" == "1.645"
    r = decisao.intermediaria(z=9.0, observadas=11480, planejadas=12084)  # t1 = 0,950...
    assert r["fronteira"]["testa"] is False and r["fronteira"]["c1"] is None and r["principal"]["rejeita"] is None
    assert decisao.fronteira_intermediaria(0.9499).testa


def test_fracao_tao_baixa_que_o_alfa_gasto_arredonda_para_zero() -> None:
    """Achado do teste sintético do ensaio (08/12/2026): com t1 abaixo de cerca de 0,056, 2 − 2Φ(1,95996 ÷ √t1) é zero
    em ponto flutuante; a intermediária testa (seção 5, item 6), com c1 infinita, e não pode parar; a final gasta os 5%
    inteiros. Logo acima, c1 é finita e alta, e os valores de antes não mudam."""
    for t1 in (0.01, 0.04, 0.055):
        f = decisao.fronteira_intermediaria(t1)
        assert f.testa and f.gasto == 0.0 and math.isinf(f.c1)
        assert f.para_json()["c1"] is None and decisao.Intermediaria.de_json(f.para_json()) == f
        assert decisao.fronteira_final(f, 0.3) == N.inv_cdf(0.95)
        r = decisao.intermediaria(z=50.0, observadas=round(t1 * 12084), planejadas=12084)
        assert r["fronteira"]["testa"] is True and r["principal"]["rejeita"] is False
    f = decisao.fronteira_intermediaria(0.06)
    assert f.testa and 0 < f.gasto < 1e-12 and 7 < f.c1 < 10 and f.c1 == N.inv_cdf(1 - f.gasto)
    assert decisao.fronteira_intermediaria(0.6).c1 == N.inv_cdf(1 - ps.gasto(0.6, 0.05, "obrien_fleming"))


def test_correcao_de_escala_so_na_principal() -> None:
    """Os fatores são os desvios de z sem efeito do PODER-CALIBRACAO-v1.json arredondados a duas casas. Casos à mão com
    as fronteiras planejadas (c1 = 2,2615, c2 = 1,6809): z = 2,40 passa c1 sem a correção, mas 2,40 ÷ 1,08 = 2,222 não;
    2,45 ÷ 1,08 = 2,269 passa. Na final, 1,75 ÷ 1,06 = 1,651 não passa c2; 1,80 ÷ 1,06 = 1,698 passa."""
    cal = _json("PODER-CALIBRACAO-v1.json")["escala_da_calibracao"]
    assert decisao.ESCALA == {"intermediaria": round(cal["intermediaria"], 2), "final": round(cal["final"], 2)}
    seq = _json("PODER-SEQUENCIAL-v1.json")["fronteiras"]["obrien_fleming"]
    c1, c2 = seq["c1"], seq["c2"]
    for papel, z, fronteira, esperado in (
        (analises.INTERMEDIARIA, 2.40, c1, False),
        (analises.INTERMEDIARIA, 2.45, c1, True),
        (analises.FINAL, 1.75, c2, False),
        (analises.FINAL, 1.80, c2, True),
    ):
        d = decisao.decide_principal(z, papel, fronteira)
        assert d["z_corrigida"] == pytest.approx(z / decisao.ESCALA[papel]) and d["rejeita"] is esperado
    assert decisao.decide_principal(2.40, analises.INTERMEDIARIA, c1)["z"] >= c1  # sem a correção, teria rejeitado
    assert decisao.decide_principal(math.nan, analises.FINAL, c2)["rejeita"] is False  # z ausente nunca rejeita
    # nas secundárias, nenhum fator: z = 1,97 (p = 0,0244) rejeita no primeiro passo de Holm; com 1,06, não rejeitaria
    s = decisao.secundarias(1.97, 1.70)
    assert s["C1"]["p"] == pytest.approx(0.5 * math.erfc(1.97 / math.sqrt(2))) and s["C1"]["rejeita"]
    assert decisao.p_unilateral(1.97 / 1.06) > 0.025


@pytest.mark.parametrize(
    ("p_c1", "p_r2a", "esperado"),
    [
        (0.02, 0.04, (True, True)),  # o menor ≤ 0,025, e o outro ≤ 0,05
        (0.03, 0.04, (False, False)),  # o menor acima de 0,025: nenhuma
        (0.01, 0.06, (True, False)),  # o outro acima de 0,05
        (0.06, 0.01, (False, True)),  # a ordem é a dos p, não a dos nomes
        (0.0249999, 0.0499999, (True, True)),
        (0.0250001, 0.0100000, (True, True)),  # o menor é o do R2a; depois, o da C1 (≤ 0,05) também rejeita
        (0.0250001, 0.0250002, (False, False)),
    ],
)
def test_holm_a_5_por_cento_nas_secundarias(p_c1: float, p_r2a: float, esperado: tuple[bool, bool]) -> None:
    s = decisao.secundarias(N.inv_cdf(1 - p_c1), N.inv_cdf(1 - p_r2a))
    assert s["C1"]["p"] == pytest.approx(p_c1, abs=1e-12) and s["R2a"]["p"] == pytest.approx(p_r2a, abs=1e-12)
    assert (s["C1"]["rejeita"], s["R2a"]["rejeita"]) == esperado


def test_com_um_p_ausente_a_outra_a_0_025_e_a_ausente_nao_calculada(monkeypatch: pytest.MonkeyPatch) -> None:
    """Decisão de Roberto de 08/12/2026: com um dos dois p ausente, a outra secundária é testada a 0,025 (Bonferroni
    para a família de 2), e a ausente é relatada como não calculada. Casos feitos à mão."""
    s = decisao.secundarias(math.nan, 5.0)  # p do R2a = 2,9e-7: rejeita a 0,025
    assert s["C1"] == {"z": None, "p": None, "calculada": False, "regra": "bonferroni", "rejeita": None}
    assert s["R2a"]["calculada"] and s["R2a"]["regra"] == "bonferroni" and s["R2a"]["rejeita"] is True
    # z = 2,00: p = 0,02275, abaixo de 0,025, rejeita; z = 1,90: p = 0,02872, entre 0,025 e 0,05, não rejeita (com
    # os dois p, o mesmo 0,02872 rejeitaria no segundo passo de Holm, depois de um p menor que 0,025)
    assert decisao.secundarias(2.00, math.nan)["C1"]["rejeita"] is True
    assert decisao.p_unilateral(2.00) == pytest.approx(0.02275013194817921)
    assert decisao.secundarias(1.90, math.nan)["C1"]["rejeita"] is False
    assert decisao.p_unilateral(1.90) == pytest.approx(0.028716559816001803)
    assert (
        decisao.secundarias(1.90, 3.0)["C1"]["rejeita"] is True
        and decisao.secundarias(1.90, 3.0)["C1"]["regra"] == "holm"
    )
    with monkeypatch.context() as m:  # no limite exato, p = 0,025 rejeita (p ≤ 0,025)
        m.setattr(decisao, "p_unilateral", lambda z: 0.025 if math.isfinite(z) else math.nan)
        assert decisao.secundarias(math.nan, 1.96)["R2a"]["rejeita"] is True
        m.setattr(decisao, "p_unilateral", lambda z: 0.025 + 1e-12 if math.isfinite(z) else math.nan)
        assert decisao.secundarias(math.nan, 1.96)["R2a"]["rejeita"] is False
    nenhum = decisao.secundarias(math.nan, math.inf)  # z infinita: p ausente também
    assert all(v["rejeita"] is None and not v["calculada"] and v["regra"] is None for v in nenhum.values())
    assert decisao.BONFERRONI == 0.025
    assert decisao.decide_principal(math.nan, analises.FINAL, 1.7)["z_corrigida"] is None


def test_intermediaria_e_final_de_ponta_a_ponta() -> None:
    """A intermediária guarda t1, α(t1) e c1 no JSON; a final os relê, refaz t1′ com as contagens dela e decide. Se a
    principal parou na intermediária, na final ela só é descrita, e as secundárias são testadas do mesmo jeito."""
    plan = 12084
    r1 = decisao.intermediaria(z=2.0, observadas=7000, planejadas=plan)
    assert r1["fronteira"]["t1"] == 7000 / plan and r1["principal"]["rejeita"] is False
    inter = decisao.Intermediaria.de_json(json.loads(json.dumps(r1["fronteira"])))
    assert inter == decisao.fronteira_intermediaria(7000 / plan)
    r2 = decisao.final(
        inter, parou=False, z=1.9, observadas_da_intermediaria=7010, observadas=11900, z_c1=1.0, z_r2a=2.2
    )
    assert r2["t1_linha"] == 7010 / 11900
    assert r2["principal"]["fronteira"] == decisao.fronteira_final(inter, 7010 / 11900)
    assert r2["principal"]["rejeita"] is (1.9 / 1.06 >= r2["principal"]["fronteira"])
    assert (r2["secundarias"]["C1"]["rejeita"], r2["secundarias"]["R2a"]["rejeita"]) == (False, True)

    parou = decisao.intermediaria(z=3.0, observadas=7000, planejadas=plan)
    assert parou["principal"]["rejeita"] is True
    r3 = decisao.final(
        inter, parou=True, z=0.1, observadas_da_intermediaria=7010, observadas=11900, z_c1=2.5, z_r2a=0.0
    )
    assert (
        r3["principal"]["testa"] is False
        and r3["principal"]["rejeita"] is None
        and r3["principal"]["fronteira"] is None
    )
    assert r3["secundarias"]["C1"]["rejeita"] is True and r3["secundarias"]["R2a"]["rejeita"] is False
    json.dumps(r3, allow_nan=False)  # o JSON da análise não leva nan: os ausentes viram None


def test_regra_de_borda_de_ponta_a_ponta() -> None:
    r1 = decisao.intermediaria(z=1.0, observadas=12000, planejadas=12084)
    inter = decisao.Intermediaria.de_json(r1["fronteira"])
    r2 = decisao.final(inter, parou=False, z=1.75, observadas_da_intermediaria=12000, observadas=20000, z_c1=0, z_r2a=0)
    assert r2["principal"]["fronteira"] == N.inv_cdf(0.95)
    assert r2["principal"]["rejeita"] is True  # 1,75 ÷ 1,06 = 1,651 ≥ 1,645
