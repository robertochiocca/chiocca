"""O ensaio do código da confirmação (rascunho do pré-registro, seção 9.3), a referência de cobertura e a comparação
com o resultado registrado e com o US-EXP-005, com dados sintéticos: o ensaio de verdade roda fora do CI, nos
arquivos já baixados."""

from __future__ import annotations

import json
import math
import re
from datetime import date
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest

from chiocca.confirmacao_eua import analises, calculo, decisao, ensaio, relatorio
from tests.test_confirmacao_eua_calculo import POUCAS, _no_intervalo, _tabela
from tests.test_v2_docs import numeros

HOJE = date(2026, 12, 8)


def test_media_da_cobertura_a_mao() -> None:
    cob: dict[str, dict[str, float | None]] = {
        "2020": {"a": 0.5, "b": 1.0},
        "2021": {"a": 0.7, "b": None},
        "2022": {"a": 0.9},
    }
    assert ensaio.media_da_cobertura(cob) == {"a": pytest.approx(0.7), "b": pytest.approx(1 / 3)}
    assert ensaio.media_da_cobertura({}) == {}


def test_a_referencia_e_de_2020_a_2024_sem_tocar_a_reserva() -> None:
    a = ensaio.ANALISE_DA_REFERENCIA
    assert a.exercicios == (2020, 2021, 2022, 2023, 2024) and a.trimestres[-1] == "2025q2"
    assert not calculo.reserva.toca_a_reserva(a) and not a.ensaio
    assert ensaio.EXERCICIOS == (2018, 2019, 2020, 2021, 2022)


def test_dr_simples_a_mao_e_ausente_com_menos_de_5() -> None:
    c = {"avaliadas_v1": 100, "em_alerta_v1": 20, "positivas": 10, "positivas_em_alerta": 6}
    assert ensaio.dr_simples(c) == pytest.approx(6 / 20 - 4 / 80)
    assert ensaio.dr_simples(c | {"positivas_em_alerta": "menos de 5"}) is None
    assert ensaio.dr_simples(c | {"em_alerta_v1": 0}) is None


# ---- o ensaio de ponta a ponta, com a tabela sintética e um cálculo falso ----


@pytest.fixture(scope="module")
def painel() -> tuple[pd.DataFrame, dict, dict[str, list[str]]]:
    return _tabela(range(2018, 2023), n=200)


def _calcula_falso(painel: tuple, chamadas: list[tuple[str, dict[str, Any]]]) -> Any:
    s, detalhe, datas = painel

    def calcula(a: analises.Analise, hoje: Any, submissions: Path, taxa: Path, **opcoes: Any) -> dict[str, Any]:
        chamadas.append((a.nome, opcoes))
        opcoes = {k: v for k, v in opcoes.items() if k != "reamostragens"}
        r = calculo.analisa(a, _no_intervalo(s, a), detalhe, lambda: datas, reamostragens=POUCAS, **opcoes)
        r["data_real_do_calculo"] = hoje.isoformat()
        return r

    return calcula


@pytest.fixture(scope="module")
def rodado(painel: tuple, tmp_path_factory: pytest.TempPathFactory) -> tuple[dict, list, Path]:
    chamadas: list[tuple[str, dict[str, Any]]] = []
    saida = tmp_path_factory.mktemp("ensaio")
    ref = {"fornecedores": 0.9, "ativo_total": 0.95}
    out = ensaio.roda(HOJE, saida, Path("s.zip"), Path("dff.csv"), ref, calcula=_calcula_falso(painel, chamadas))
    return out, chamadas, saida


def test_as_sete_analises_na_ordem_com_a_fronteira_guardada(rodado: tuple) -> None:
    out, chamadas, saida = rodado
    nomes = [f"ensaio_leitura_{a}" for a in range(2018, 2023)] + ["ensaio_intermediaria", "ensaio_final"]
    assert [n for n, _ in chamadas] == nomes == list(out)
    planejadas = decisao.planejadas_da(analises.ENSAIO["ensaio_intermediaria"])
    assert planejadas == decisao.planejadas(range(2013, 2018))
    opcoes = dict(chamadas)
    assert all("planejadas" not in opcoes[n] for n in nomes[:5])
    assert opcoes["ensaio_intermediaria"]["planejadas"] == opcoes["ensaio_final"]["planejadas"] == planejadas
    r1 = out["ensaio_intermediaria"]
    assert opcoes["ensaio_final"]["intermediaria"] == decisao.Intermediaria.de_json(r1["decisao"]["fronteira"])
    assert opcoes["ensaio_final"]["parou"] is (r1["decisao"]["principal"]["rejeita"] is True)
    assert all(o["referencia_cobertura"] == {"fornecedores": 0.9, "ativo_total": 0.95} for o in opcoes.values())
    for n in nomes:  # cada uma gravada assim que termina, com os relatórios nas duas línguas, rotulados como ensaio
        assert json.loads((saida / f"{n}.json").read_text(encoding="utf-8"))["ensaio"] is True
        pt, en = (saida / f"{n}.md").read_text(encoding="utf-8"), (saida / "en" / f"{n}.md").read_text(encoding="utf-8")
        assert relatorio.T["pt"]["ensaio"] in pt and relatorio.T["en"]["ensaio"] in en


def test_o_ensaio_nunca_escreve_nas_pastas_da_confirmacao(painel: tuple) -> None:
    with pytest.raises(SystemExit, match="o ensaio não escreve"):
        ensaio.roda(HOJE, relatorio.PASTAS["pt"] / "x", calcula=_calcula_falso(painel, []))
    assert not relatorio.PASTAS["pt"].exists() and not relatorio.PASTAS["en"].exists()


def _positivas(out: dict[str, dict], painel: tuple) -> pd.DataFrame:
    """As empresa-anos avaliadas de 2018 a 2022 com o desfecho de cada leitura anual (como o laboratório as teria)."""
    s, _, datas = painel
    partes = []
    for ano in ensaio.EXERCICIOS:
        a = analises.ENSAIO[f"ensaio_leitura_{ano}"]
        s_pos, _ = calculo.com_desfecho(_no_intervalo(s, a), a, datas)
        partes.append(calculo.universo(s_pos, a))
    return pd.concat(partes, ignore_index=True)


def _registrado(painel: tuple, u: pd.DataFrame) -> dict[str, Any]:
    """O `por_exercicio` de um resultado registrado montado dos mesmos dados."""
    s = painel[0]
    por = {}
    for ano in ensaio.EXERCICIOS:
        g, v = s[s.exercicio == ano], u[u.exercicio == ano]
        x, y = v.em_alerta.to_numpy(bool), v.positiva.to_numpy(bool)
        em, fora = {"empresa_anos": int(x.sum()), "republicacoes": int((x & y).sum())}, {
            "empresa_anos": int((~x).sum()),
            "republicacoes": int((~x & y).sum()),
        }
        dr = em["republicacoes"] / em["empresa_anos"] - fora["republicacoes"] / fora["empresa_anos"]
        por[str(ano)] = {
            "empresa_anos": len(g),
            **{k: int((g.amostra == k).sum()) for k in relatorio.EXCLUSOES},
            "nao_financeiras": int((g.amostra == calculo.estudo.AMOSTRA_NF).sum()),
            "avaliadas_v1": len(v),
            "v1": {"em_alerta": em, "fora_de_alerta": fora, "dr": dr},
        }
    return {"por_exercicio": por}


def _laboratorio(u: pd.DataFrame) -> pd.DataFrame:
    """A tabela por empresa-ano do US-EXP-005, com os decis de alavancagem dentro do exercício."""
    return pd.DataFrame(
        {
            "cik": u.cik.astype(int),
            "exercicio": u.exercicio.astype(int),
            "decil_alavancagem": calculo.e5.decis(u, "alavancagem"),
            "positiva": u.positiva.to_numpy(bool),
            "alerta_mscore": u.alerta_mscore.to_numpy(bool),
            "alerta_dpo": u.alerta_dpo.to_numpy(bool),
            "alerta_juro": u.alerta_juro.to_numpy(bool),
        }
    )


def test_a_comparacao_bate_com_os_mesmos_dados_e_acusa_a_diferenca(rodado: tuple, painel: tuple) -> None:
    out = rodado[0]
    u = _positivas(out, painel)
    registrado, tabela = _registrado(painel, u), _laboratorio(u)
    f, _ = calculo.e5.dr_nos_decis(tabela.decil_alavancagem.to_numpy(np.int64), u.em_alerta.to_numpy(bool),
                                   u.positiva.to_numpy(bool))  # fmt: skip
    dr = f(np.arange(len(u)))
    c = ensaio.compara(out, registrado, tabela, dr)
    assert c["us_exp_005_de_2011_a_2024"]["bate"] is True
    assert c["tudo_bate"] is True and c["diferencas"] == []
    x = c["por_exercicio"]["2019"]
    assert set(x["bate_com_o_registrado"]) == {*ensaio.CONTAGENS, "dr_simples"}
    assert x["bate_com_o_us_exp_005"]["dr_decis"] is True
    assert x["ensaio"]["dr_decis"] == out["ensaio_leitura_2019"]["leitura_anual"]["v1"]["dr"]
    juntos = c["juntos"]["ensaio_final"]
    assert juntos["exercicios"] == list(range(2018, 2023)) and juntos["bate_com_o_us_exp_005"]["dr_decis"] is True
    assert juntos["ensaio"]["avaliadas_v1"] == out["ensaio_final"]["observadas"]

    errado = json.loads(json.dumps(registrado))
    errado["por_exercicio"]["2020"]["fora_spac"] += 7
    errado["por_exercicio"]["2021"]["v1"]["dr"] += 0.01
    c = ensaio.compara(out, errado, tabela, dr + 1e-9)
    assert c["tudo_bate"] is False and c["us_exp_005_de_2011_a_2024"]["bate"] is False
    assert {"onde": "2020", "contra": "registrado", "campo": "fora_spac"} in c["diferencas"]
    simples = c["por_exercicio"]["2021"]["bate_com_o_registrado"]["dr_simples"]
    assert simples in (False, None)  # None quando uma contagem do ensaio aparece como "menos de 5"
    outra = tabela.assign(positiva=tabela.positiva.to_numpy() ^ (tabela.exercicio == 2022).to_numpy())
    c = ensaio.compara(out, registrado, outra, dr)
    assert {"onde": "2022", "contra": "us_exp_005", "campo": "dr_decis"} in c["diferencas"]


def _resumo(rodado: tuple, painel: tuple) -> dict[str, Any]:
    out = rodado[0]
    u = _positivas(out, painel)
    tabela = _laboratorio(u)
    f, _ = calculo.e5.dr_nos_decis(tabela.decil_alavancagem.to_numpy(np.int64), u.em_alerta.to_numpy(bool),
                                   u.positiva.to_numpy(bool))  # fmt: skip
    c = ensaio.compara(out, _registrado(painel, u), tabela, f(np.arange(len(u))))
    execucao = {
        "commit": "0" * 40,
        "data_do_ensaio": "2026-12-08",
        "inicio": "2026-12-08T10:00:00+00:00",
        "fim": "2026-12-08T11:00:00+00:00",
        "reamostragens": 10000,
        "semente": 20270430,
        "entradas": {"submissions.zip": "a" * 64},
    }
    return json.loads(json.dumps(ensaio.resumo(out, c, execucao), allow_nan=False))


def test_o_resumo_so_tem_agregados_e_nao_traz_a_estatistica_nem_a_decisao(rodado: tuple, painel: tuple) -> None:
    r = _resumo(rodado, painel)
    texto = json.dumps(r)
    ids = set(painel[0].cd_cvm) | set(painel[0].versao)
    assert not [i for i in ids if re.search(rf'"{re.escape(i)}"', texto)]
    assert '"z"' not in texto and "rejeita" not in texto and "z_corrigida" not in texto
    assert r["rotulo"] == ensaio.ROTULO and r["planejadas"] == decisao.planejadas(range(2013, 2018))
    assert r["anos_das_planejadas"] == [2013, 2017]
    assert r["analises"]["ensaio_final"]["chegou_a_decisao"] is True
    assert r["analises"]["ensaio_leitura_2018"]["chegou_a_decisao"] is None


def test_o_relatorio_curto_sai_do_resumo_nas_duas_linguas(rodado: tuple, painel: tuple) -> None:
    r = _resumo(rodado, painel)
    pt, en = ensaio.documento_curto(r, "pt"), ensaio.documento_curto(r, "en")
    assert "**Ensaio do código, não é resultado.**" in pt and "**Code rehearsal, not a result.**" in en
    assert numeros(pt, "pt") == numeros(en, "en")
    assert "Todas as contagens e todas as DR do ensaio batem" in pt and "All the rehearsal's counts" in en
    fr = r["analises"]["ensaio_intermediaria"]["guardado_antes_do_desfecho"]["fronteira"]
    assert relatorio.numero(fr["t1"], 3, "pt") in pt
    for texto in (pt, en):
        assert not re.search(r"fraud|fraude|recomenda", texto, re.IGNORECASE)
        assert "rejeita" not in texto and "rejects" not in texto
    r["comparacao"]["tudo_bate"] = False
    r["comparacao"]["diferencas"] = [{"onde": "2020", "contra": "registrado", "campo": "fora_spac"}]
    assert "- 2020, fora_spac, contra registrado." in ensaio.documento_curto(r, "pt")


def test_a_dr_publicada_do_us_exp_005_e_a_do_v1() -> None:
    dr = ensaio._dr_publicada_do_005()
    assert math.isclose(dr, 0.01446388114171934, rel_tol=0, abs_tol=1e-15)
