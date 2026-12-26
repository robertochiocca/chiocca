"""BR-EXP-008: o acontecimento do aprendizado, a conferência das contas sem desfecho, o experimento inteiro e o índice
congelado. Só dados inventados."""

from __future__ import annotations

import json
import math
import re
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest

from chiocca.laboratorio import reserva_br, saida
from chiocca.laboratorio.brasil import br_exp_001 as e1
from chiocca.laboratorio.brasil import br_exp_008 as x
from chiocca.laboratorio.brasil import br_exp_008_textos as textos
from chiocca.laboratorio.brasil import indice_de_pesos as ip
from chiocca.laboratorio.brasil import medida_unica as mu
from tests.test_v2_docs import numeros

CONTAS: dict[str, float | None] = {c: 100.0 for c in x.CONTAS_LIDAS}


def _ea(t: dict[str, float | None] | None = None, t1: dict[str, float | None] | None = None) -> e1.EmpresaAno:
    return e1.EmpresaAno({**CONTAS, **(t or {})}, {**CONTAS, **(t1 or {})}, 0.1)


# ---- as linhas do Brasil ----


def test_uma_linha_por_empresa_ano_com_o_que_falta() -> None:
    eas = {(2012, "9", "2012-12-31"): _ea({"fornecedores": 150.0, "custo_vendas": -100.0}, {"custo_vendas": -100.0}),
           (2013, "9", "2013-12-31"): _ea({"estoques": None}),
           (2014, "9", "2014-12-31"): _ea({"lucro_liquido": None})}  # fmt: skip
    t = x.linhas(eas).set_index("exercicio")
    assert t.loc[2012, "fornecedores"] == 0.5 and not t.loc[2012, [f"falta_{k}" for k in ip.INGREDIENTES]].any()
    assert t.loc[2013, "estoques"] == 0 and bool(t.loc[2013, "falta_estoques"])
    assert math.isnan(t.loc[2014, "fornecedores"]) and math.isnan(t.loc[2014, ip.SETIMO])
    assert t.loc[2013, "sem_estoques"] and not t.loc[2013, "sem_estoques_1"] and t.loc[2014, "sem_lucro_liquido"]


# ---- a conferência de antes de aprender: sem nenhum acontecimento ----


def _linhas(n: int = 400, semente: int = 2) -> pd.DataFrame:
    g = np.random.default_rng(semente)
    ex = np.tile(np.arange(2010, 2018), n // 8)
    d: dict[str, Any] = {"exercicio": ex, "cd_cvm": np.repeat(np.arange(n // 8) + 1, 8).astype(str)}
    for i, k in enumerate(ip.INGREDIENTES):
        d[k] = np.maximum(0, g.normal(size=n) + (d[ip.JUROS] if i == 1 else 0))
        d[f"falta_{k}"] = g.random(n) < 0.05
    d |= {ip.SETIMO: g.random(n), "alavancagem": g.random(n)}
    d |= {f"sem_{c}": np.zeros(n, dtype=bool) for c in x.CONTAS_LIDAS}
    d |= {f"sem_{c}_1": np.zeros(n, dtype=bool) for c in x.NOS_DOIS}
    d["sem_estoques"][:3] = True
    d["sem_estoques_1"][:7] = True
    return pd.DataFrame(d)


def test_a_conferencia_conta_o_que_falta_e_a_maior_correlacao() -> None:
    t = _linhas()
    c = x.cobertura_das_contas(t)
    assert (c["empresa_anos"], c["exercicios"]) == (400, [2010, 2017])
    assert c["sem_a_conta"]["estoques"] == {"t": "menos de 5", "t_menos_1": 7}
    assert c["sem_a_conta"]["ativo_total"] == {"t": 0, "t_menos_1": 0}
    assert c["sem_a_conta"]["lucro_liquido"] == {"t": 0}  # de t−1, ele não entra em nenhum ingrediente
    r = x.repeticao(t[t.exercicio <= 2016])
    assert r["maior"]["pearson"]["par"] == [ip.JUROS, ip.FORNECEDORES]
    m = t[t.exercicio <= 2016][list(ip.INGREDIENTES)].to_numpy(float)
    v = np.minimum(m, np.percentile(m, 99, axis=0))
    assert r["maior"]["pearson"]["valor"] == pytest.approx(np.corrcoef(v[:, 0], v[:, 1])[0, 1])
    assert len(r["pares"]) == 15 and saida.problemas(r) == []
    i = x.ingredientes_que_contam(t)
    assert (i["empresa_anos"], i["sem_valor"]) == (400, 0)
    juros = i["por_ingrediente"][ip.JUROS]
    assert juros["zero_por_falta"] == int(t[f"falta_{ip.JUROS}"].sum())
    assert juros["acima_de_zero"] == int((t[ip.JUROS] > 0).sum())


def test_o_ingrediente_que_e_sempre_zero_nao_tem_correlacao() -> None:
    t = _linhas().assign(**{ip.CAIXA: 0.0})
    r = x.repeticao(t)
    assert len(r["pares"]) == 10 and all(ip.CAIXA not in p["par"] for p in r["pares"])


# ---- o experimento ----


def _pais(n: int, semente: int, eua: bool) -> pd.DataFrame:
    g = np.random.default_rng(semente)
    anos = np.arange(2011 if eua else 2010, 2017)
    k = n // len(anos)
    d: dict[str, Any] = {"exercicio": np.tile(anos, k), "codigo": np.repeat(np.arange(k) + 1, len(anos))}
    n = len(d["exercicio"])
    m = np.maximum(0.0, g.normal(size=(n, 6)))
    if eua:
        m[:, 5] = 0
    m[g.random(n) < 0.02] = np.nan
    for i, nome in enumerate(ip.INGREDIENTES):
        d |= {nome: m[:, i], f"falta_{nome}": g.random(n) < 0.05}
    d |= {ip.SETIMO: np.where(np.isnan(m[:, 0]), np.nan, g.random(n)), "alavancagem": g.uniform(0.1, 1.2, n)}
    eta = -2.6 + 1.0 * np.nan_to_num(m[:, 0]) + 0.8 * np.nan_to_num(m[:, 3])
    y = g.random(n) < 1 / (1 + np.exp(-eta))
    d |= {x.COM_A_MEDIDA: g.random(n) < (1.0 if eua else 0.95)}
    return pd.DataFrame(d).assign(**{x.ACONTECIMENTO: lambda t: y & t[x.COM_A_MEDIDA]})


@pytest.fixture(scope="module")
def feito() -> tuple[dict[str, Any], dict[str, Any], pd.DataFrame, pd.DataFrame]:
    br = _pais(1400, 1, eua=False)
    return (*x.experimento(br, _pais(1800, 2, eua=True), 20261225), br)


def test_o_resultado_e_agregado_e_a_porta_e_a_da_ficha(feito: Any) -> None:
    r, indice, guardada, br = feito
    assert saida.problemas({"id": x.ID, **r}) == [] and saida.problemas(indice) == []
    json.dumps(r), json.dumps(indice)
    por = {c["regra"]: c for c in r["fora_da_dobra"]["medidas"]["celulas"]}
    assert list(por) == [ip.APRENDIDA, ip.SIMPLES, mu.BOBA]
    segue = r["porta"]["segue"]
    assert segue == (ip.APRENDIDA if por[ip.APRENDIDA]["precisao"] > por[ip.SIMPLES]["precisao"] else ip.SIMPLES)
    base = por[segue]["taxa_de_base"]
    assert r["porta"]["passa"] == (por[segue]["precisao"] > max(base, por[mu.BOBA]["precisao"]))
    assert r["usa_desfecho"] and r["exercicios"] == [2010, 2016]
    assert x.ACONTECIMENTO not in guardada and x.COM_A_MEDIDA not in guardada and len(guardada) == len(br)


def test_as_listas_sao_de_10_por_cento_entre_todas_as_avaliadas(feito: Any) -> None:
    _, _, guardada, br = feito
    for a, g in guardada.groupby("exercicio"):
        n = math.ceil(len(br[br.exercicio == a]) / 10)
        assert int(g[f"alerta_{ip.APRENDIDA}"].sum()) == int(g[f"alerta_{ip.SIMPLES}"].sum()) == n


def test_o_indice_congelado_refaz_a_nota(feito: Any) -> None:
    """O arquivo congelado basta para calcular a nota: os pesos, o percentil 99 e o desvio do Brasil."""
    r, indice, _, br = feito
    lido = json.loads(json.dumps(indice))
    m = br[list(ip.INGREDIENTES)].to_numpy(float)
    assert lido["segue"] == r["porta"]["segue"] and lido["passou_pela_porta"] == r["porta"]["passa"]
    esperado = ip.nota(ip.trata(m, ip.constantes(m)), np.array(list(lido["pesos"][lido["segue"]].values())))
    assert np.array_equal(ip.nota_congelada(m, lido), esperado, equal_nan=True)
    assert lido["pesos"][ip.SIMPLES] == dict.fromkeys(ip.INGREDIENTES, 1.0)
    assert set(lido["constantes"]) == set(ip.PAISES) and lido["lambda"] == r["aprendizado"]["lambda"]


def test_os_pesos_nao_mudam_com_o_que_nao_entra_no_aprendizado() -> None:
    """Quem não deixa ver o acontecimento não muda nenhum peso, mesmo com o acontecimento trocado."""
    br, eua = _pais(700, 3, eua=False), _pais(900, 4, eua=True)
    trocado = br.assign(**{x.ACONTECIMENTO: np.where(br[x.COM_A_MEDIDA], br[x.ACONTECIMENTO], True)})
    a, b = x.experimento(br, eua, 7)[1], x.experimento(trocado, eua, 7)[1]
    assert a["pesos"] == b["pesos"] and a["constantes"] == b["constantes"]


# ---- o documento gerado, em PT e EN, para cada resultado possível da porta ----

EXECUCAO = {"commit": "a" * 40, "python": "3.13.0", "lock_sha256": "b" * 64, "semente": 20261225,
            "inicio": "2026-12-26T10:00:00+00:00", "fim": "2026-12-26T10:05:00+00:00", "reamostragens": 0,
            "entradas": {}}  # fmt: skip


def test_o_documento_de_cada_resultado_em_pt_e_en_com_os_mesmos_numeros(feito: Any) -> None:
    base = {"id": x.ID, "versao_da_ficha": x.VERSAO, **feito[0], "execucao": EXECUCAO,
            "indice_congelado": {"arquivo": "docs/laboratorio/brasil/i.json", "sha256": "c" * 64}}  # fmt: skip
    vistos = set()
    for segue in (ip.APRENDIDA, ip.SIMPLES):
        for sorteio, boba in ((True, True), (True, False), (False, True), (False, False)):
            for sem_2012 in (True, False):
                porta = {"segue": segue, "acima_do_sorteio": sorteio, "acima_da_regra_boba": boba,
                         "passa": sorteio and boba}  # fmt: skip
                res = {**base, "porta": porta, "sem_2012": sem_2012}
                feitos = {lang: textos.documento(res, lang) for lang in ("pt", "en")}
                assert numeros(feitos["pt"], "pt") == numeros(feitos["en"], "en"), porta
                for texto in feitos.values():
                    assert not re.search(r"\bnan\b|\bNone\b|[{}]", texto)
                    assert not re.search("fraud|Índice Chiocca|Chiocca Index", texto, re.IGNORECASE)
                    assert "80%" in texto if sem_2012 else "80%" not in texto
                assert (
                    ("passou pela porta.**" in feitos["pt"]) == ("passed the gate.**" in feitos["en"]) == porta["passa"]
                )
                vistos.add(feitos["pt"].split("## A resposta")[1].split("##")[0])
    assert len(vistos) == 8  # a versão que segue e a parte da porta que falhou mudam a resposta


def test_o_documento_sem_o_total_do_brasil(feito: Any) -> None:
    """Quando o total deixaria deduzir uma contagem pequena, ele não sai em nenhuma tabela."""
    br, eua = _pais(700, 3, eua=False), _pais(900, 4, eua=True)
    r, _, _ = x.experimento(br, eua, 7, total_visivel=False)
    assert r["aprendizado"]["paises"]["brasil"]["acontecimentos"] is None
    assert all(c["eventos"] is None and c["taxa_de_base"] is None for c in r["fora_da_dobra"]["medidas"]["celulas"])
    res = {"id": x.ID, "versao_da_ficha": x.VERSAO, **r, "execucao": EXECUCAO,
           "indice_congelado": {"arquivo": "docs/laboratorio/brasil/i.json", "sha256": "c" * 64}}  # fmt: skip
    assert "O total deste período não aparece" in textos.documento(res, "pt")


# ---- a leitura do Brasil: só a reserva, e nada de 2017 em diante com o acontecimento ----


def _das_contas(anos: Any) -> pd.DataFrame:
    a = [x for x in (2010, 2012, 2016, 2017) if x in list(anos)]
    base = pd.DataFrame({"exercicio": a, "cd_cvm": "1", "dt_refer": [f"{x}-12-31" for x in a], "codigo": 1})
    return base.assign(alavancagem=0.5, **{k: 0.0 for k in (*ip.INGREDIENTES, ip.SETIMO)})


def _aprendizado(anos: list[int], total: Any = 7) -> tuple[pd.DataFrame, dict[str, Any]]:
    t = _das_contas(anos)[x.CHAVE].assign(com_um_dos_dois=True, aprendizado=[a == 2010 for a in anos])
    return t, {"periodos": {"2010-2016": {"acontecimentos": total}}}


def test_o_brasil_do_aprendizado_vem_da_reserva_e_para_em_2016(monkeypatch: pytest.MonkeyPatch) -> None:
    pedidos: list[list[int]] = []

    def das_contas(anos: Any) -> pd.DataFrame:
        pedidos.append(list(anos))
        return _das_contas(anos)

    monkeypatch.setattr(x, "das_contas", das_contas)
    monkeypatch.setattr(reserva_br, "anos_do_aprendizado", lambda: list(range(2010, 2017)))
    monkeypatch.setattr(reserva_br, "le_aprendizado", lambda: _aprendizado([2010, 2012, 2016]))
    t, visivel = x.brasil()
    assert t.exercicio.tolist() == [2010, 2012, 2016] and t[x.ACONTECIMENTO].tolist() == [True, False, False]
    assert pedidos == [list(range(2010, 2017))] and visivel
    monkeypatch.setattr(reserva_br, "le_aprendizado", lambda: _aprendizado([2010, 2012, 2016], "oculto"))
    assert not x.brasil()[1]
    monkeypatch.setattr(reserva_br, "le_aprendizado", lambda: _aprendizado([2010, 2012]))
    with pytest.raises(SystemExit, match="não são as avaliadas"):
        x.brasil()


def test_sem_2012_quando_a_leitura_dos_motivos_nao_serve(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(x, "das_contas", _das_contas)
    monkeypatch.setattr(reserva_br, "anos_do_aprendizado", lambda: [2010, 2011, 2013, 2014, 2015, 2016])
    monkeypatch.setattr(reserva_br, "le_aprendizado", lambda: _aprendizado([2010, 2016]))
    assert x.brasil()[0].exercicio.tolist() == [2010, 2016]


def test_a_conta_da_execucao_tem_de_ser_a_da_conferencia() -> None:
    br, eua = _linhas(400, 3), _linhas(400, 4)
    feita = {"ingredientes": {"brasil": x.ingredientes_que_contam(br), "eua": x.ingredientes_que_contam(eua)},
             "repeticao": x.repeticao(br)}  # fmt: skip
    assert x.confere_a_conferencia(json.loads(json.dumps(feita)), br, eua) == []
    outra = br.assign(**{f"falta_{ip.JUROS}": True})
    [problema] = x.confere_a_conferencia(feita, outra, eua)
    assert "conferência" in problema


def test_a_alavancagem_refeita_tem_de_ser_a_do_estudo_1() -> None:
    i = pd.MultiIndex.from_tuples([(2010, "1", "2010-12-31"), (2011, "1", "2011-12-31")], names=x.CHAVE)
    dele = pd.Series([0.5, np.nan], index=i)
    assert x.confere_as_avaliadas(dele, dele.iloc[::-1]) == []
    assert "alavancagem" in x.confere_as_avaliadas(dele, dele + 1e-9)[0]
    assert "avaliadas" in x.confere_as_avaliadas(dele, dele.iloc[:1])[0]


def test_o_modulo_nao_le_nada_fora_da_reserva() -> None:
    texto = Path(x.__file__).read_text(encoding="utf-8")
    assert "chiocca.v2" not in texto and "read_csv" not in texto and "chiocca.eua" not in texto
