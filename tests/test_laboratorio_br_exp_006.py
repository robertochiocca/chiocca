"""BR-EXP-006, versão 2: a conduta e o índice congelado medidos na mesma execução, os cortes mais duros quando são duas,
o desempate pela demora, a escolha sem 2012 quando a leitura das correções não serve e as conferências que param tudo.
Só dados inventados."""

from __future__ import annotations

import json
import math
import re
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest

from chiocca.laboratorio import reserva_br, saida
from chiocca.laboratorio.brasil import br_exp_003 as e3
from chiocca.laboratorio.brasil import br_exp_006 as x
from chiocca.laboratorio.brasil import br_exp_006_textos as textos
from chiocca.laboratorio.brasil import indice_de_pesos as ip
from chiocca.laboratorio.brasil import medida_unica as mu
from tests.test_laboratorio_br_exp_003 import frases
from tests.test_v2_docs import numeros

VISIVEIS = {"escolha": True, "medida": True}


def _mundo(semente: int = 3, companhias: int = 160) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """As avaliadas de 2010 a 2022 com o acontecimento e a conduta sorteados, o estudo 1 e a nota do índice."""
    g = np.random.default_rng(semente)
    linhas = [(str(c), a, f"{a}-12-31") for c in range(1, companhias + 1) for a in range(2010, 2023)]
    t = pd.DataFrame(linhas, columns=["cd_cvm", "exercicio", "dt_refer"])
    n = len(t)
    t = t.assign(com_o_trimestre=(g.random(n) < 0.95) & (t.exercicio > 2010), sem_anual=g.random(n) < 0.9,
                 trimestre_para_menos=(g.random(n) < 0.08) & (t.exercicio > 2010),
                 demora=g.integers(20, 121, n).astype(float), reentregas=g.poisson(0.5, n), marcas=g.integers(0, 3, n),
                 ja_republicou=g.random(n) < 0.2)  # fmt: skip
    chave = t[["cd_cvm", "exercicio", "dt_refer"]]
    estudo_1 = chave.assign(alavancagem=g.random(n), amostra="nao_financeira", avaliada=True)
    nota = chave[t.exercicio >= 2018].assign(
        indice=np.where(g.random(n) < 0.02, np.nan, g.random(n))[t.exercicio >= 2018]
    )
    return t, estudo_1, nota.reset_index(drop=True)


def _u(semente: int = 3, serve: bool = True, com_indice: bool = True) -> pd.DataFrame:
    t, estudo_1, nota = _mundo(semente)
    return x.tabela(t, estudo_1, nota if com_indice else None, serve)


# ---- o plano da ficha ----


def test_os_cortes_sao_mais_duros_so_quando_sao_duas() -> None:
    duas, uma = x.plano(com_o_indice=True), x.plano(com_o_indice=False)
    assert (duas.z, duas.percentil) == (1.96, 2.5)
    assert (uma.z, uma.percentil) == (1.645, 5)
    for p in (duas, uma):
        assert (p.escolha, p.medida) == ((2011, 2016), (2018, 2022))
        assert p.candidatas == ("demora", "reentregas", "marcas")  # a ordem do desempate da escolha
        assert dict(p.desempates) == {"reentregas": ("demora",), "marcas": ("demora",)}
        assert (p.desfecho, p.com_a_medida) == ("trimestre_para_menos", x.COM_A_MEDIDA)


def test_no_empate_da_reentrega_vem_a_demora_e_so_depois_a_alavancagem() -> None:
    """A lista não vira uma cópia da regra boba (decisão de Roberto de 25/12/2026, item 4d)."""
    u = pd.DataFrame({"exercicio": 2012, "codigo": range(1, 21), "alavancagem": np.linspace(0.05, 0.99, 20),
                      "reentregas": 1, "marcas": 1, "demora": [200.0, 199.0] + [90.0] * 18,
                      mu.JA_TEVE: False})  # fmt: skip
    listas = mu.listas(u, x.plano(com_o_indice=True))
    for r in ("reentregas", "marcas", "demora"):
        assert np.flatnonzero(listas[r]).tolist() == [0, 1], r
    assert np.flatnonzero(listas[mu.BOBA]).tolist() == [18, 19]
    u["demora"] = 90.0  # tudo empatado: aí, a alavancagem
    assert np.flatnonzero(mu.listas(u, x.plano(com_o_indice=True))["marcas"]).tolist() == [18, 19]


# ---- a tabela ----


def test_a_tabela_so_mede_quem_tem_o_trimestre_e_nao_republicou_o_ano() -> None:
    t, estudo_1, nota = _mundo()
    u = x.tabela(t, estudo_1, nota, serve=True)
    assert set(u.exercicio) == set(range(2011, 2023)) == set(x.EXERCICIOS)
    dela = t.set_index(["cd_cvm", "exercicio"]).loc[list(zip(u.cd_cvm, u.exercicio, strict=True))]
    assert np.array_equal(u[x.COM_A_MEDIDA], dela.com_o_trimestre & dela.sem_anual)
    assert np.array_equal(u[mu.JA_TEVE], dela.ja_republicou)
    assert list(u.codigo) == sorted(u.codigo) and u.groupby("codigo").exercicio.is_monotonic_increasing.all()
    assert u[u.exercicio < 2018][x.INDICE].isna().all() and u[u.exercicio >= 2018][x.INDICE].notna().mean() > 0.9
    assert x.INDICE not in x.tabela(t, estudo_1, None, serve=True)


def test_sem_a_leitura_das_correcoes_2012_sai_so_da_escolha() -> None:
    com, sem = _u(serve=True), _u(serve=False)
    assert com[(com.exercicio == 2012)][x.COM_A_MEDIDA].any() and not sem[sem.exercicio == 2012][x.COM_A_MEDIDA].any()
    fora = com.exercicio != 2012
    assert np.array_equal(com[fora][x.COM_A_MEDIDA], sem[fora][x.COM_A_MEDIDA])


def test_uma_empresa_ano_sem_a_nota_do_indice_para_tudo() -> None:
    t, estudo_1, nota = _mundo()
    with pytest.raises(SystemExit, match="índice"):
        x.tabela(t, estudo_1, nota.iloc[1:], serve=True)


def test_a_nota_do_indice_e_a_da_versao_congelada() -> None:
    """A soma de peso × min(valor, percentil 99) ÷ desvio, com as constantes do Brasil; sem valor, sem nota."""
    pesos = {ip.APRENDIDA: dict.fromkeys(ip.INGREDIENTES, 0.0) | {ip.JUROS: 2.0},
             ip.SIMPLES: dict.fromkeys(ip.INGREDIENTES, 1.0)}  # fmt: skip
    constantes = {"brasil": {"percentil_99": dict.fromkeys(ip.INGREDIENTES, 0.5),
                             "desvio": dict.fromkeys(ip.INGREDIENTES, 0.1)}}  # fmt: skip
    indice = {"segue": ip.APRENDIDA, "ingredientes": list(ip.INGREDIENTES), "pesos": pesos, "constantes": constantes}
    contas = pd.DataFrame({k: [0.2, 0.9, np.nan] for k in ip.INGREDIENTES}).assign(
        exercicio=2020, cd_cvm=["1", "2", "3"], dt_refer="2020-12-31"
    )
    d = x.a_nota(contas, indice)
    assert list(d.columns) == [*x.CHAVE, x.INDICE]
    assert d[x.INDICE].iloc[:2].tolist() == pytest.approx([4.0, 10.0]) and math.isnan(d[x.INDICE].iloc[2])
    simples = x.a_nota(contas, indice | {"segue": ip.SIMPLES})
    assert simples[x.INDICE].iloc[:2].tolist() == pytest.approx([12.0, 30.0])


# ---- o experimento ----


def test_as_listas_nao_olham_nenhum_acontecimento() -> None:
    u = _u()
    trocado = u.assign(trimestre_para_menos=~u.trimestre_para_menos, **{x.COM_A_MEDIDA: ~u[x.COM_A_MEDIDA]})
    regras = (*x.CONDUTA, x.INDICE, *mu.A_VENCER)
    a, b = (mu.listas(d, x.plano(com_o_indice=True), regras) for d in (u, trocado))
    for r in regras:
        assert np.array_equal(a[r], b[r]), r


@pytest.mark.parametrize("com_indice", [True, False])
def test_as_duas_sao_medidas_uma_vez_na_mesma_execucao(monkeypatch: pytest.MonkeyPatch, com_indice: bool) -> None:
    u, medidas = _u(com_indice=com_indice), []
    de_verdade = mu.mede

    def mede(u_: pd.DataFrame, alertas: Mapping[str, np.ndarray], candidata: str, p: mu.Plano, *resto: Any) -> Any:
        medidas.append((candidata, set(alertas), p.z, p.percentil))
        return de_verdade(u_, alertas, candidata, p, *resto)

    monkeypatch.setattr(mu, "mede", mede)
    problemas, r, guardada = x.experimento(u, 200, 5, VISIVEIS)
    assert problemas == []
    a, cortes = r["escolha"]["escolhida"], (1.96, 2.5) if com_indice else (1.645, 5)
    esperadas = [a, x.INDICE] if com_indice else [a]
    assert medidas == [(c, {c, mu.BOBA, mu.HISTORICO}, *cortes) for c in esperadas]
    assert a in x.CONDUTA and list(r["candidatas"]) == (["conduta", "indice"] if com_indice else ["conduta"])
    assert r["candidatas"]["conduta"]["candidata"] == a
    assert all(c["leitura"] in mu.LEITURAS and c["medida"]["corte_de_z"] == cortes[0] for c in r["candidatas"].values())
    assert r["exercicios"] == [2011, 2022] and saida.problemas({"id": "BR-EXP-006", **r}) == []
    assert not {"trimestre_para_menos", "sem_anual", "com_o_trimestre", x.COM_A_MEDIDA} & set(guardada)
    assert (f"alerta_{x.INDICE}" in guardada) == com_indice
    json.dumps(r)


def test_a_conta_de_uma_candidata_nao_muda_com_a_outra() -> None:
    """A conduta medida ao lado do índice dá o que daria sozinha, com os mesmos cortes; e as duas regras a vencer são as
    mesmas nas duas medidas."""
    u = _u()
    _, duas, _ = x.experimento(u, 100, 5, VISIVEIS)
    a, p = duas["escolha"]["escolhida"], x.plano(com_o_indice=True)
    alertas = mu.listas(u, p, (a, *mu.A_VENCER))
    _, sozinha = mu.mede(u, alertas, a, p, 100, 5)
    assert {"candidata": a, **sozinha} == duas["candidatas"]["conduta"]
    da_conduta, do_indice = (duas["candidatas"][k]["medida"]["medidas"]["celulas"] for k in ("conduta", "indice"))
    assert da_conduta[1:] == do_indice[1:]


def test_o_total_escondido_nas_contagens_fica_escondido_no_resultado() -> None:
    _, r, _ = x.experimento(_u(), 50, 5, {"escolha": False, "medida": False})
    tabelas = [r["escolha"]["medidas"], *(c["medida"]["medidas"] for c in r["candidatas"].values())]
    assert all(c["eventos"] is None and c["taxa_de_base"] is None for t in tabelas for c in t["celulas"])


def test_o_total_so_sai_se_a_contagem_publica_o_mostra() -> None:
    def contagem(escolha: Any, medida: Any) -> dict[str, Any]:
        periodos = {"2011-2016": {"acontecimentos": escolha}, "2018-2022": {"acontecimentos": medida}}
        return {"trimestre_para_menos": {"periodos": periodos}}

    assert x.totais_visiveis(contagem(40, 70)) == {"escolha": True, "medida": True}
    assert x.totais_visiveis(contagem("oculto", 70)) == {"escolha": False, "medida": True}
    assert x.totais_visiveis(contagem("menos de 5", 0)) == {"escolha": False, "medida": True}


# ---- o documento gerado, em PT e EN ----

EXECUCAO = {"commit": "a" * 40, "python": "3.13.0", "lock_sha256": "b" * 64, "semente": 20261225,
            "inicio": "2026-12-26T10:00:00+00:00", "fim": "2026-12-26T10:05:00+00:00", "reamostragens": 10000,
            "entradas": {}}  # fmt: skip
RESSALVA = {"pt": (r"(?i)\bacrescenta", "não venceu o histórico de republicações"),
            "en": (r"(?i)\badds\b", "did not beat the restatement history")}  # fmt: skip


def _forcada(r: dict[str, Any], leituras: tuple[str, ...], serve: bool, segue: str = ip.APRENDIDA) -> dict[str, Any]:
    candidatas = {k: {**c, "leitura": lida} for (k, c), lida in zip(r["candidatas"].items(), leituras, strict=True)}
    return {"id": x.ID, "versao_da_ficha": x.VERSAO, **r, "candidatas": candidatas, "execucao": EXECUCAO,
            "sem_2012": not serve, "indice": {"entra": len(candidatas) == 2, "versao": segue}}  # fmt: skip


@pytest.mark.parametrize("com_indice", [True, False])
def test_o_documento_de_cada_leitura_em_pt_e_en_com_os_mesmos_numeros(com_indice: bool) -> None:
    _, r, _ = x.experimento(_u(com_indice=com_indice), 60, 5, VISIVEIS)
    pares = [(a, b) for a in mu.LEITURAS for b in mu.LEITURAS] if com_indice else [(a,) for a in mu.LEITURAS]
    respostas = set()
    for leituras in pares:
        for serve in (True, False):
            for segue in (ip.APRENDIDA, ip.SIMPLES):
                res = _forcada(r, leituras, serve, segue)
                feitos = {lang: textos.documento(res, lang) for lang in ("pt", "en")}
                assert numeros(feitos["pt"], "pt") == numeros(feitos["en"], "en"), leituras
                for lang, texto in feitos.items():
                    assert not re.search(r"\bnan\b|\bNone\b|[{}]", texto), (leituras, lang)
                    assert not re.search("fraud|Índice Chiocca|Chiocca Index", texto, re.IGNORECASE)
                    usa, ressalva = RESSALVA[lang]
                    assert [f for f in frases(texto) if re.search(usa, f) and ressalva not in f] == []
                assert ("não são juntadas" in feitos["pt"]) == (leituras.count(mu.NENHUMA) == 0 and com_indice)
                respostas.add(feitos["pt"].split("## A resposta")[1].split("\n## ")[0])
    assert len(respostas) == len(pares) * (2 if com_indice else 1)


def test_o_titulo_e_a_pergunta_so_falam_do_que_foi_medido() -> None:
    """Se o índice parou na porta, o título e a pergunta do documento falam só da conduta."""
    dos_dois = {
        "pt": ("medidos juntos", "ou o índice de pesos aprendidos acha"),
        "en": ("measured together", "or the learned-weights index find"),
    }
    for com_indice in (True, False):
        _, r, _ = x.experimento(_u(com_indice=com_indice), 60, 5, VISIVEIS)
        res = _forcada(r, (mu.NENHUMA,) * (2 if com_indice else 1), True, ip.SIMPLES)
        for lang, (juntos, pergunta) in dos_dois.items():
            titulo, aviso = textos.documento(res, lang).split("\n\n")[:2]
            assert (juntos in titulo) == com_indice and (pergunta in aviso) == com_indice, (lang, com_indice)


def test_o_documento_mostra_os_cortes_de_cada_caso() -> None:
    for com_indice, z, percentil in ((True, "z de 1,96 ou mais", "(o percentil 2,5)"),
                                     (False, "z de 1,645 ou mais", "(o percentil 5)")):  # fmt: skip
        _, r, _ = x.experimento(_u(com_indice=com_indice), 60, 5, VISIVEIS)
        texto = textos.documento(_forcada(r, tuple([mu.NENHUMA] * (1 + com_indice)), True), "pt")
        assert z in texto and percentil in texto
        assert ("não passou pela porta" in texto) == (not com_indice)


# ---- as conferências e a leitura: só a reserva ----


def test_as_avaliadas_sao_as_do_estudo_1() -> None:
    t, estudo_1, _ = _mundo()
    assert x.confere(t, estudo_1) == []
    [falta] = x.confere(t.iloc[1:], estudo_1)
    assert "avaliadas" in falta
    fora = pd.concat([estudo_1, estudo_1.head(1).assign(exercicio=2023, dt_refer="2023-12-31")])
    assert x.confere(t, fora) == []  # 2023 não entra na ficha


def test_nada_da_cvm_e_lido_fora_da_reserva() -> None:
    texto = Path(x.__file__).read_text(encoding="utf-8")
    assert "chiocca.v2" not in texto and "read_csv" not in texto and "read_json" not in texto


def test_o_indice_congelado_so_com_o_sha_do_resultado_dele(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    congelado, resultado = tmp_path / "indice.json", tmp_path / "BR-EXP-008-v1.json"
    monkeypatch.setattr(reserva_br, "INDICE_CONGELADO", congelado)
    monkeypatch.setattr(reserva_br, "RESULTADO_DO_INDICE", resultado)
    with pytest.raises(SystemExit, match="BR-EXP-008"):
        reserva_br.sha_do_indice()
    congelado.write_text('{"passou_pela_porta": true, "segue": "simples"}')
    sha = reserva_br.procedencia.sha256(congelado)
    resultado.write_text(json.dumps({"indice_congelado": {"arquivo": "x", "sha256": sha}}))
    assert reserva_br.sha_do_indice() == sha and reserva_br.arquivo_da_entrada("indice_congelado") == congelado
    assert reserva_br.le_indice_congelado() == {"passou_pela_porta": True, "segue": "simples"}
    congelado.write_text('{"passou_pela_porta": false}')
    with pytest.raises(SystemExit, match="SHA-256"):
        reserva_br.le_indice_congelado()


def test_o_orcamento_e_de_10_por_cento_das_avaliadas() -> None:
    u = _u()
    _, r, guardada = x.experimento(u, 50, 5, VISIVEIS)
    for e in r["universo"]["por_exercicio"]:
        g = guardada[guardada.exercicio == e["exercicio"]]
        assert e["avaliadas"] == len(g) and e["orcamento"] == e3.orcamento(len(g))
        assert int(g.alerta_demora.sum()) == int(g.alerta_regra_boba.sum()) == e["orcamento"]
        if e["exercicio"] >= 2018:
            assert int(g[f"alerta_{x.INDICE}"].sum()) == e["orcamento"]
