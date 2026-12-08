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
            "decil_alavancagem": calculo.e5.decis(u, "alavancagem") + 1,  # como o US-EXP-005 grava (0 sem valor)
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
    f, _ = calculo.e5.dr_nos_decis(tabela.decil_alavancagem.to_numpy(np.int64) - 1, u.em_alerta.to_numpy(bool),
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
    assert {"onde": "2020", "contra": "registrado", "campo": "fora_spac", "explicada": False} in c["diferencas"]
    simples = c["por_exercicio"]["2021"]["bate_com_o_registrado"]["dr_simples"]
    assert simples in (False, None)  # None quando uma contagem do ensaio aparece como "menos de 5"
    outra = tabela.assign(positiva=tabela.positiva.to_numpy() ^ (tabela.exercicio == 2022).to_numpy())
    c = ensaio.compara(out, registrado, outra, dr)
    assert {"onde": "2022", "contra": "us_exp_005", "campo": "dr_decis", "explicada": False} in c["diferencas"]


def _resumo(rodado: tuple, painel: tuple) -> dict[str, Any]:
    out = rodado[0]
    u = _positivas(out, painel)
    tabela = _laboratorio(u)
    f, _ = calculo.e5.dr_nos_decis(tabela.decil_alavancagem.to_numpy(np.int64) - 1, u.em_alerta.to_numpy(bool),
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
    r["comparacao"]["diferencas"] = [{"onde": "2020", "contra": "registrado", "campo": "fora_spac", "explicada": False}]
    texto = ensaio.documento_curto(r, "pt")
    assert "- 2020, SPAC, contra o registrado: sem explicação, a explicar antes do congelamento." in texto


def test_a_dr_publicada_do_us_exp_005_e_a_do_v1() -> None:
    dr = ensaio._dr_publicada_do_005()
    assert math.isclose(dr, 0.01446388114171934, rel_tol=0, abs_tol=1e-15)


# ---- a tabela do US-EXP-005 e o diagnóstico dos trimestres ----


def test_a_tabela_do_us_exp_005_grava_o_decil_mais_1() -> None:
    """Achado do ensaio de 08/12/2026: o US-EXP-005 grava o decil mais 1 (0 sem alavancagem); a comparação o devolve a
    −1 e 0 a 9 antes de chamar `us_exp_005.dr_nos_decis`, e recusa o que estiver fora de 0 a 10."""
    t = pd.DataFrame(
        {
            "exercicio": [2018] * 4,
            "decil_alavancagem": [0, 1, 1, 10],
            "positiva": [True, False, True, False],
            "alerta_mscore": [True, True, False, False],
            "alerta_dpo": [False] * 4,
            "alerta_juro": [False] * 4,
        }
    )
    r = ensaio.do_laboratorio(t, [2018])
    assert r["dr_decis"] == -1.0 and r["decis_fora"] == 9  # o sem valor fica fora; o decil 10 só tem quem não alerta
    with pytest.raises(ValueError, match="fora de 0 a 10"):
        ensaio.do_laboratorio(t.assign(decil_alavancagem=[0, 1, 1, 11]), [2018])


def test_a_leitura_ate_o_fim_do_estudo_nao_toca_a_reserva() -> None:
    a = ensaio.AteOFimDoEstudo("diagnostico_2018", analises.DESCRICAO, (2018,), ensaio=True)
    assert a.trimestres[0] == "2018q1" and a.trimestres[-1] == "2025q4" and len(a.trimestres) == 32
    assert not calculo.reserva.toca_a_reserva(a) and a.ultima_data_8k == "2020-04-30"


def _tardias(s: pd.DataFrame, ano: int, n: int, amostra: str) -> pd.DataFrame:
    base = s[(s.exercicio == ano)].head(n)
    return base.assign(cd_cvm=[f"9{i:03d}" for i in range(n)], amostra=amostra)


def test_diagnostico_dos_trimestres_a_mao(painel: tuple) -> None:
    s = painel[0]
    sem = calculo.estudo.FORA_SEM_VERSAO
    longa = pd.concat([s, _tardias(s, 2019, 6, sem)], ignore_index=True)
    d = ensaio.diferenca_de_trimestres(s, longa, 2019)
    assert d["explica"] is True and d["so_depois_da_leitura_anual"] == 6 and d["so_na_leitura_anual"] == 0
    assert d["exclusao_das_que_so_aparecem_depois"] == {sem: 6} and d["colunas_diferentes_nas_nao_financeiras"] == []
    assert d["empresa_anos_ate_2025q4"] == d["empresa_anos_na_leitura_anual"] + 6
    nf = longa.index[(longa.exercicio == 2019) & (longa.amostra == calculo.estudo.AMOSTRA_NF)][0]
    outra = longa.copy()
    outra.loc[nf, "em_alerta"] = not bool(outra.loc[nf, "em_alerta"])
    outra.loc[nf, "alavancagem"] = 99.0
    d = ensaio.diferenca_de_trimestres(s, outra, 2019)
    assert d["explica"] is False and d["colunas_diferentes_nas_nao_financeiras"] == ["em_alerta", "alavancagem"]
    d = ensaio.diferenca_de_trimestres(s, pd.concat([s, _tardias(s, 2019, 6, calculo.estudo.FORA_FINANCEIRA)]), 2019)
    assert d["explica"] is False
    d = ensaio.diferenca_de_trimestres(pd.concat([s, _tardias(s, 2019, 6, sem)]), s, 2019)
    assert d["explica"] is False and d["so_na_leitura_anual"] == 6


def test_a_diferenca_explicada_tem_de_fechar_a_soma(rodado: tuple, painel: tuple) -> None:
    out = rodado[0]
    u = _positivas(out, painel)
    tabela = _laboratorio(u)
    registrado = _registrado(painel, u)
    sem = calculo.estudo.FORA_SEM_VERSAO
    registrado["por_exercicio"]["2020"]["empresa_anos"] += 6
    assert ensaio.a_explicar(out, registrado) == [2020]
    dr = ensaio.do_laboratorio(tabela, range(2018, 2023))["dr_decis"]
    explica = {"explica": True, "so_depois_da_leitura_anual": 6}
    c = ensaio.compara(out, registrado, tabela, dr, {"2020": explica})
    assert c["tudo_bate"] is False and c["toda_diferenca_explicada"] is True
    assert c["diferencas"] == [{"onde": "2020", "contra": "registrado", "campo": "empresa_anos", "explicada": True}]
    com_sem_versao = json.loads(json.dumps(registrado))  # nos dados sintéticos, nenhuma sem versão no ensaio
    com_sem_versao["por_exercicio"]["2020"][sem] += 6
    assert out["ensaio_leitura_2020"]["leitura_anual"][sem] == 0  # o zero aparece como 0 e fecha a soma
    c = ensaio.compara(out, com_sem_versao, tabela, dr, {"2020": explica})
    assert c["toda_diferenca_explicada"] is True
    assert {"onde": "2020", "contra": "registrado", "campo": sem, "explicada": True} in c["diferencas"]
    mascarada = json.loads(json.dumps(out))  # de 1 a 4, "menos de 5": a soma não fecha
    mascarada["ensaio_leitura_2020"]["leitura_anual"][sem] = calculo.MENOS_DE_5
    c = ensaio.compara(mascarada, com_sem_versao, tabela, dr, {"2020": explica})
    assert c["toda_diferenca_explicada"] is False and {"onde": "2020", "contra": "registrado", "campo": sem,
                                                       "explicada": False} in c["diferencas"]  # fmt: skip
    for errado in (
        {"explica": True, "so_depois_da_leitura_anual": 5},
        {"explica": False, "so_depois_da_leitura_anual": 6},
    ):
        c = ensaio.compara(out, registrado, tabela, dr, {"2020": errado})
        assert c["toda_diferenca_explicada"] is False and not any(d["explicada"] for d in c["diferencas"])
    c = ensaio.compara(out, registrado | {"por_exercicio": registrado["por_exercicio"]}, tabela, dr)
    assert c["toda_diferenca_explicada"] is False and c["explicacoes"] == {}


def test_o_relatorio_curto_com_as_diferencas_explicadas(rodado: tuple, painel: tuple) -> None:
    r = _resumo(rodado, painel)
    c = r["comparacao"]
    sem = calculo.estudo.FORA_SEM_VERSAO
    c["tudo_bate"], c["toda_diferenca_explicada"] = False, True
    c["diferencas"] = [
        {"onde": "2020", "contra": "registrado", "campo": k, "explicada": True} for k in ("empresa_anos", sem)
    ]
    c["explicacoes"] = {
        "2020": {
            "explica": True,
            "so_depois_da_leitura_anual": 130,
            "nao_financeiras_comuns": 3437,
            "trimestres": {"leitura_anual": ["2020q1", "2021q2"], "ate_o_fim_do_estudo": ["2020q1", "2025q4"]},
        }
    }
    r["execucao"]["commit_da_comparacao"] = "1" * 40
    pt, en = ensaio.documento_curto(r, "pt"), ensaio.documento_curto(r, "en")
    assert numeros(pt, "pt") == numeros(en, "en")
    assert "- 2020, Sem versão, contra o registrado: explicada abaixo." in pt
    assert "- 2020, No version, against the registered result: explained below." in en
    assert "130 empresa-anos do exercício só aparecem nos trimestres depois de 2021q2" in pt
    assert "nas 3.437 não financeiras comuns" in pt and "in the 3,437 common non-financials" in en
    assert "Todas as diferenças estão explicadas" in pt and "All the differences are explained" in en
    assert "Commit da comparação e do diagnóstico: `1111111`" in pt
    c["toda_diferenca_explicada"] = False
    c["explicacoes"]["2020"]["explica"] = False
    assert "o diagnóstico dos trimestres não explica a diferença" in ensaio.documento_curto(r, "pt")


# ---- a regeneração com a máscara nova, sem nova execução ----


def _saidas_guardadas(rodado: tuple, pasta: Path, trocar_mascaradas: bool = True) -> dict[str, dict]:
    """Uma cópia das saídas do ensaio sintético, com a execução, como as guardadas fora do Git; sem as contagens
    mascaradas (como as saídas reais de 577d24c), se pedido."""
    pasta.mkdir()
    out = {}
    for nome in ensaio.NOMES:
        texto = (rodado[2] / f"{nome}.json").read_text(encoding="utf-8")
        out[nome] = json.loads(texto.replace('"menos de 5"', "7") if trocar_mascaradas else texto)
        (pasta / f"{nome}.json").write_text(json.dumps(out[nome]), encoding="utf-8")
    execucao = {"commit": "0" * 40, "data_do_ensaio": "2026-12-08", "reamostragens": 10000, "semente": 20270430}
    (pasta / "execucao.json").write_text(json.dumps(execucao), encoding="utf-8")
    return out


def test_a_regeneracao_refaz_o_resumo_so_das_saidas_guardadas(rodado: tuple, painel: tuple, tmp_path: Path) -> None:
    """O resumo e os relatórios refeitos das saídas guardadas e do diagnóstico do resumo anterior, com a máscara nova:
    o "menos de 5" de uma explicação que explica volta a 0 (explicar exige zero); nada é recalculado dos dados."""
    out = _saidas_guardadas(rodado, tmp_path / "saida")
    u = _positivas(out, painel)
    tabela = _laboratorio(u)
    registrado = _registrado(painel, u)
    registrado["por_exercicio"]["2020"]["empresa_anos"] += 6
    dr = ensaio.do_laboratorio(tabela, range(2018, 2023))["dr_decis"]
    trimestres = {"leitura_anual": ["2020q1", "2021q2"], "ate_o_fim_do_estudo": ["2020q1", "2025q4"]}
    antiga = {"explica": True, "so_depois_da_leitura_anual": 6, "so_na_leitura_anual": "menos de 5",
              "nao_financeiras_comuns": 150, "trimestres": trimestres}  # fmt: skip
    execucao = json.loads((tmp_path / "saida" / "execucao.json").read_text(encoding="utf-8"))
    execucao |= {"commit_da_comparacao": "1" * 40, "entradas": {ensaio.TABELA_DO_005: "b" * 64}}
    anterior = tmp_path / "anterior.json"
    ant = ensaio.resumo(out, ensaio.compara(out, registrado, tabela, dr, {"2020": antiga}), execucao)
    anterior.write_text(json.dumps(ant), encoding="utf-8")
    destinos = {"pt": tmp_path / "pt.md", "en": tmp_path / "en.md"}
    opcoes = {"registrado": registrado, "tabela": (tabela, "b" * 64), "dr_do_005": dr}
    r = ensaio.regenera(tmp_path / "saida", anterior, HOJE, tmp_path / "r.json", destinos, **opcoes)
    assert r["comparacao"]["explicacoes"]["2020"]["so_na_leitura_anual"] == 0
    assert r["comparacao"]["toda_diferenca_explicada"] is True and r["analises"] == ant["analises"]
    g = r["execucao"]["regeneracao"]
    assert g["data"] == "2026-12-08" and g["resumo_anterior"] == ensaio.sha256(anterior)
    assert re.fullmatch(r"[0-9a-f]{40}", g["base"]) and r["execucao"]["commit_da_comparacao"] == "1" * 40
    assert json.loads((tmp_path / "r.json").read_text(encoding="utf-8")) == r
    for lang, caminho in destinos.items():
        assert caminho.read_text(encoding="utf-8") == ensaio.documento_curto(r, lang)
    assert "Regenerado sem nova execução em 08/12/2026" in destinos["pt"].read_text(encoding="utf-8")
    assert "Regenerated without a new run on 2026-12-08" in destinos["en"].read_text(encoding="utf-8")
    # as recusas: a explicação que não explica, a tabela trocada, os exercícios a explicar e as saídas mascaradas
    for errada in ({**antiga, "explica": False}, {**antiga, "nao_financeiras_comuns": "menos de 5"}):
        ant_e = ensaio.resumo(out, ensaio.compara(out, registrado, tabela, dr, {"2020": errada}), execucao)
        anterior.write_text(json.dumps(ant_e), encoding="utf-8")
        with pytest.raises(SystemExit, match="explicação guardada"):
            ensaio.regenera(tmp_path / "saida", anterior, HOJE, tmp_path / "r.json", destinos, **opcoes)
    anterior.write_text(json.dumps(ant), encoding="utf-8")
    with pytest.raises(SystemExit, match="tabela do US-EXP-005"):
        ensaio.regenera(tmp_path / "saida", anterior, HOJE, tmp_path / "r.json", destinos,
                        **(opcoes | {"tabela": (tabela, "c" * 64)}))  # fmt: skip
    registrado["por_exercicio"]["2020"]["empresa_anos"] -= 6
    with pytest.raises(SystemExit, match="exercícios a explicar"):
        ensaio.regenera(tmp_path / "saida", anterior, HOJE, tmp_path / "r.json", destinos, **opcoes)
    _saidas_guardadas(rodado, tmp_path / "mascaradas", trocar_mascaradas=False)
    with pytest.raises(SystemExit, match="saídas guardadas"):
        ensaio.regenera(tmp_path / "mascaradas", anterior, HOJE, tmp_path / "r.json", destinos, **opcoes)


# ---- os arquivos versionados do ensaio de 08/12/2026 (rodado fora do CI, nos arquivos já baixados) ----


def test_a_referencia_versionada_de_2020_a_2024() -> None:
    """A referência de cobertura (seção 5, itens 1 e 2): os exercícios de 2020 a 2024, os trimestres até 2025q2, só as
    contas do mapa congelado, a média refeita da cobertura de cada exercício e as não financeiras iguais às do resultado
    registrado."""
    r = json.loads(ensaio.REFERENCIA.read_text(encoding="utf-8"))
    assert r["exercicios"] == list(range(2020, 2025)) and r["trimestres"] == ["2020q1", "2025q2"]
    assert re.fullmatch(r"[0-9a-f]{40}", r["execucao"]["commit"])
    assert r["execucao"]["dff"] == ensaio.sha256(ensaio.dff.ARQUIVO)
    contas = set(calculo.mapa.contas({}, "20201231")[0])
    assert set(r["media"]) == contas and all(set(c) <= contas for c in r["por_exercicio"].values())
    assert all(0 <= v <= 1 for c in r["por_exercicio"].values() for v in c.values() if v is not None)
    media = ensaio.media_da_cobertura(r["por_exercicio"])
    assert r["media"] == {k: pytest.approx(v, abs=1e-15) for k, v in media.items()}
    assert ensaio.le_referencia() == r["media"]
    por = json.loads(decisao.RESULTADO.read_text(encoding="utf-8"))["por_exercicio"]
    assert r["nao_financeiras"] == {str(a): por[str(a)]["nao_financeiras"] for a in range(2020, 2025)}


def test_o_resumo_versionado_do_ensaio() -> None:
    """O resumo agregado: o rótulo, o commit do código que rodou, as entradas com o SHA-256 (a referência é a
    versionada), as sete análises com os trimestres e os 8-K de cada uma, as planejadas de 2013 a 2017 e a comparação
    refeita dos próprios números do resumo, com o diagnóstico de cada exercício com diferença; sem a estatística e sem
    a decisão da final (a final guarda, antes do desfecho dela, só se a intermediária parou e o c2)."""
    r = json.loads(ensaio.RESUMO.read_text(encoding="utf-8"))
    assert r["rotulo"] == ensaio.ROTULO and r["secao"] == "9.3"
    ex = r["execucao"]
    assert re.fullmatch(r"[0-9a-f]{40}", ex["commit"]) and ex["reamostragens"] == 10000 and ex["semente"] == 20270430
    assert re.fullmatch(r"[0-9a-f]{40}", ex["commit_da_comparacao"])
    assert ex["data_da_comparacao"] >= ex["data_do_ensaio"]
    if "regeneracao" in ex:  # a máscara nova (decisão de Roberto de 08/12/2026), sem nova execução
        g = ex["regeneracao"]
        assert re.fullmatch(r"[0-9a-f]{40}", g["base"]) and re.fullmatch(r"[0-9a-f]{64}", g["resumo_anterior"])
        assert g["data"] >= ex["data_da_comparacao"]
    assert ensaio.mascaradas(r) == []  # no ensaio, nenhuma contagem publicada de 1 a 4; o zero aparece como 0
    assert ex["entradas"][ensaio.REFERENCIA.name] == ensaio.sha256(ensaio.REFERENCIA)
    assert ex["entradas"]["eua_dff.csv"] == ensaio.sha256(ensaio.dff.ARQUIVO)
    manifesto = {x["arquivo"]: x["sha256"] for x in calculo.sec.le_manifesto(calculo.sec.MANIFESTO)}
    assert ex["entradas"]["submissions.zip"] == manifesto["edgar/submissions.zip"]
    nomes = [f"ensaio_leitura_{a}" for a in range(2018, 2023)] + ["ensaio_intermediaria", "ensaio_final"]
    assert list(r["analises"]) == nomes
    for nome, a in r["analises"].items():
        x = analises.ENSAIO[nome]
        assert a["exercicios"] == list(x.exercicios) and a["ultima_data_8k"] == x.ultima_data_8k
        assert a["trimestres"] == [x.primeiro_trimestre, x.ultimo_trimestre]
    assert r["planejadas"] == decisao.planejadas(range(2013, 2018)) and r["anos_das_planejadas"] == [2013, 2017]
    inter = r["analises"]["ensaio_intermediaria"]
    fr = decisao.fronteira_intermediaria(decisao.fracao(inter["observadas"], r["planejadas"]))
    assert inter["guardado_antes_do_desfecho"]["fronteira"] == fr.para_json()
    final = r["analises"]["ensaio_final"]
    assert final["observadas"] == sum(r["analises"][f"ensaio_leitura_{a}"]["observadas"] for a in range(2018, 2023))
    assert inter["observadas"] == sum(r["analises"][f"ensaio_leitura_{a}"]["observadas"] for a in range(2018, 2021))
    texto = json.dumps(r)
    assert '"z"' not in texto and "rejeita" not in texto and "z_corrigida" not in texto
    assert set(r["analises"]["ensaio_final"]["guardado_antes_do_desfecho"]) == {
        "observadas_da_intermediaria",
        "c2",
        "parou_na_intermediaria",
    }
    c = r["comparacao"]
    assert c["diferencas"] == ensaio.diferencas(c)
    assert c["tudo_bate"] == (not c["diferencas"] and bool(c["us_exp_005_de_2011_a_2024"]["bate"]))
    ok = bool(c["us_exp_005_de_2011_a_2024"]["bate"])
    assert c["toda_diferenca_explicada"] == (ok and all(d["explicada"] for d in c["diferencas"]))
    explicaveis = ensaio.EXPLICAVEIS
    com_diferenca = [
        a for a, x in c["por_exercicio"].items() if any(x["ensaio"][k] != x["registrado"][k] for k in explicaveis)
    ]
    assert sorted(c["explicacoes"]) == com_diferenca
    for a, e in c["explicacoes"].items():
        assert e["exercicio"] == int(a) and e["trimestres"]["ate_o_fim_do_estudo"] == [f"{a}q1", "2025q4"]
        assert e["trimestres"]["leitura_anual"] == r["analises"][f"ensaio_leitura_{a}"]["trimestres"]
    assert c["us_exp_005_de_2011_a_2024"]["dr_decis_publicada"] == ensaio._dr_publicada_do_005()
    por = json.loads(decisao.RESULTADO.read_text(encoding="utf-8"))["por_exercicio"]
    for ano, x in c["por_exercicio"].items():
        reg = {k: v for k, v in ensaio.do_registrado(por[ano]).items() if k != "_bruto"}
        assert x["registrado"] == reg
        assert x["bate_com_o_registrado"] == ensaio.confere(x["ensaio"], reg, ensaio.CONTAGENS, ["dr_simples"])
        assert x["bate_com_o_us_exp_005"] == ensaio.confere(
            x["ensaio"], x["us_exp_005"], ensaio.DO_LABORATORIO, ["dr_decis"]
        )
        assert x["ensaio"]["avaliadas_v1"] == r["analises"][f"ensaio_leitura_{ano}"]["observadas"]


def test_o_relatorio_curto_versionado_sai_do_resumo() -> None:
    r = json.loads(ensaio.RESUMO.read_text(encoding="utf-8"))
    for lang, caminho in ensaio.RELATORIOS.items():
        assert caminho.read_text(encoding="utf-8") == ensaio.documento_curto(r, lang), lang
