"""A simulação das fichas BR-EXP-006 e BR-EXP-007 na versão 2: com uma candidata e os cortes do BR-EXP-003, a conta é a
dele; as taxas são as das contagens de depois da regra dos motivos; nada de verdade é lido."""

from __future__ import annotations

import ast
import json
from pathlib import Path
from typing import Any

import numpy as np
import pytest

from chiocca.laboratorio.brasil import br_exp_003 as e3
from chiocca.laboratorio.brasil import simulacao_dados_novos as v1
from chiocca.laboratorio.brasil import simulacao_v2 as x
from tests.test_laboratorio_simulacao_dados_novos import _estudo_1

TAXAS = {a: {e3.QUEDA: 0.08, "outras": 0.02} for a in range(2010, 2023)}
COBERTURA = {a: 0.95 for a in TAXAS}


def _contagem(depois: Any = 120) -> dict[str, Any]:
    def periodo(n: int, antes: int, k: Any) -> dict[str, Any]:
        return {"empresa_anos": n, "antes": antes, "acontecimentos": k}

    por = {str(a): 80 for a in range(2010, 2023)}
    periodos = {"2010-2011": periodo(160, 40, 40), "2012-2016": periodo(400, 100, depois), "2017": periodo(80, 20, 16),
                "2018-2022": periodo(400, 60, 50)}  # fmt: skip
    return {"problema_no_documento": {"empresa_anos_por_exercicio": por, "periodos": periodos}}


def test_as_taxas_sao_as_de_depois_da_regra_pela_media_de_cada_janela_da_versao_1() -> None:
    avaliadas = {str(a): 100 for a in range(2010, 2023)}
    taxas, cobertura = x.taxas(_contagem(88), avaliadas, "problema_no_documento", outras=0.01)
    assert taxas[2010] == taxas[2012] == taxas[2016] == {e3.QUEDA: (40 + 88) / 560, "outras": 0.01}
    assert taxas[2017][e3.QUEDA] == 16 / 80 and taxas[2022][e3.QUEDA] == 50 / 400
    assert set(cobertura.values()) == {0.8} and set(cobertura) == set(range(2010, 2023))
    # a contagem escondida pela máscara difere da de antes em menos de 5: vale a de antes
    escondida, _ = x.taxas(_contagem("oculto"), avaliadas, "problema_no_documento", outras=0.0)
    assert escondida[2012][e3.QUEDA] == (40 + 100) / 560


@pytest.mark.skipif(not x.CONTAGEM.exists(), reason="as contagens de depois da regra ainda não foram gravadas")
@pytest.mark.parametrize("ficha", ["BR-EXP-006", "BR-EXP-007"])
def test_com_as_contagens_publicadas_nenhuma_chance_passa_de_100_por_cento(ficha: str) -> None:
    """O maior efeito e a maior persistência da ficha cabem nas taxas dela; as empresa-anos são inventadas."""
    contagem, dados_novos = (json.loads(p.read_text(encoding="utf-8")) for p in (x.CONTAGEM, v1.CONTAGEM))
    avaliadas = dados_novos["universo"]["por_exercicio"]
    do_007 = ficha == "BR-EXP-007"
    taxas, cobertura = x.do_007(contagem, avaliadas) if do_007 else x.do_006(contagem, avaliadas, dados_novos)
    e = v1.estrutura(_estudo_1(300), cobertura, np.random.default_rng(1))
    fator = np.where(e[v1.SORTEADA].to_numpy(bool), max(e3.EFEITOS), 1.0)
    if not do_007:  # as duas candidatas juntas, na mesma empresa-ano
        outra = v1.estrutura(_estudo_1(300), cobertura, np.random.default_rng(2))[v1.SORTEADA].to_numpy(bool)
        fator = fator * np.where(outra, max(e3.EFEITOS), 1.0)
    eventos, _ = x.sorteia(e, fator, taxas, v1.OUTRA_PERSISTENCIA, 200, np.random.default_rng(4))
    assert eventos.any()


def test_o_sorteio_com_um_fator_e_o_do_br_exp_003() -> None:
    e = v1.estrutura(_estudo_1(120), COBERTURA, np.random.default_rng(1))
    alerta = e[v1.SORTEADA].to_numpy(bool)
    dele = e3.sorteia(e, alerta, 3.0, TAXAS, 2.7, 5, np.random.default_rng(4))
    meu = x.sorteia(e, np.where(alerta, 3.0, 1.0), TAXAS, 2.7, 5, np.random.default_rng(4))
    assert np.array_equal(dele[0], meu[0]) and np.array_equal(dele[1], meu[1])


@pytest.mark.parametrize("efeito", [1.0, 4.0])
def test_com_uma_candidata_e_os_cortes_de_la_a_conta_e_a_do_br_exp_003(efeito: float) -> None:
    e = v1.estrutura(_estudo_1(150), COBERTURA, np.random.default_rng(1))
    dele = e3._lote((e, v1.SORTEADA, efeito, TAXAS, 2.7, 12, 80, np.random.SeedSequence(8)))
    c = x.Caso((v1.SORTEADA,), (efeito,), 2.7, z=1.645, percentil=5)
    leituras = x.leituras_do_lote(e, c, TAXAS, 12, 80, np.random.SeedSequence(8))
    assert leituras.shape == (12, 1)
    assert [int((leituras[:, 0] == i).sum()) for i in range(3)] == dele.tolist()


def test_o_corte_mais_duro_so_tira_leituras() -> None:
    e = v1.estrutura(_estudo_1(150), COBERTURA, np.random.default_rng(1))
    e[x.SEGUNDA] = v1.estrutura(_estudo_1(150), COBERTURA, np.random.default_rng(2))[v1.SORTEADA]
    duas = (v1.SORTEADA, x.SEGUNDA)
    solto, duro = (
        x.leituras_do_lote(e, x.Caso(duas, (3.0, 1.0), 2.7, z, p), TAXAS, 30, 80, np.random.SeedSequence(8))
        for z, p in ((1.645, 5.0), (1.96, 2.5))
    )
    assert solto.shape == duro.shape == (30, 2)
    vence = e3.LEITURAS.index(e3.VENCE)
    assert set(np.flatnonzero(duro[:, 0] == vence)) <= set(np.flatnonzero(solto[:, 0] == vence))
    assert (solto[:, 0] == vence).sum() > (solto[:, 1] == vence).sum()


# ---- o BR-EXP-006: uma ou duas candidatas ----


def test_no_006_o_que_so_entra_no_historico_e_o_resto_das_republicacoes() -> None:
    """Toda reapresentação e toda republicação anual contam no histórico, também as que a regra dos motivos tirou do
    acontecimento."""
    periodos = {"2011-2016": {"empresa_anos": 500, "antes": 60, "acontecimentos": 40},
                "2017": {"empresa_anos": 100, "antes": 12, "acontecimentos": 12},
                "2018-2022": {"empresa_anos": 400, "antes": 30, "acontecimentos": "oculto"}}  # fmt: skip
    cobertura = {str(a): 80 for a in range(2011, 2023)}
    contagem = {"trimestre_para_menos": {"empresa_anos_por_exercicio": cobertura, "periodos": periodos}}
    todas = {"empresa_anos": 1000, "reapresentou_o_itr": 150, "republicou_o_ano": 70, "tambem_republicou_o_ano": 20}
    dados_novos = {"itr": {"com_a_republicacao_anual": {"todas": todas}}}
    taxas, cob = x.do_006(contagem, {str(a): 100 for a in range(2010, 2023)}, dados_novos)
    assert taxas[2012][e3.QUEDA] == 40 / 500 and taxas[2020][e3.QUEDA] == 30 / 400
    [outras] = {t["outras"] for t in taxas.values()}
    assert outras == pytest.approx((150 + 70 - 20 - 40 - 12 - 30) / 1000)
    assert set(cob) == set(range(2011, 2023)) and set(cob.values()) == {0.8}


def test_com_uma_candidata_a_simulacao_e_a_da_versao_1() -> None:
    d = _estudo_1(120)
    opcoes: dict[str, Any] = {"efeitos": (1.0, 3.0), "simulacoes": 6, "reamostragens": 40, "semente": 9}
    dela = v1.simula(d, TAXAS, COBERTURA, (2.7,), **opcoes)
    minha = x.simula(d, TAXAS, COBERTURA, (2.7,), x.Cortes(1, 1.645, 5), **opcoes)
    assert [{k: v for k, v in i.items() if k != "alguma_vence"} for i in minha] == dela
    assert all(i["alguma_vence"] == i["vence"] for i in minha)


def test_com_duas_a_chance_de_cada_uma_e_a_media_e_a_de_alguma_vencer_nao_e_menor() -> None:
    d = _estudo_1(120)
    opcoes: dict[str, Any] = {"efeitos": (2.5,), "simulacoes": 20, "reamostragens": 40, "semente": 9}
    [r] = x.simula(d, TAXAS, COBERTURA, (2.7,), x.Cortes(2, 1.96, 2.5), **opcoes)
    assert r["vence"] + r["acrescenta"] + r["nenhuma"] == pytest.approx(1, abs=0.002)
    assert r["vence"] <= r["alguma_vence"] <= 2 * r["vence"] + 0.001
    [de_novo] = x.simula(d, TAXAS, COBERTURA, (2.7,), x.Cortes(2, 1.96, 2.5), **opcoes, processos=2)
    assert de_novo == r  # não depende do número de processos


def test_os_cortes_do_006_dependem_da_porta() -> None:
    assert x.cortes_do_006(passou=True) == x.Cortes(2, 1.96, 2.5)
    assert x.cortes_do_006(passou=False) == x.Cortes(1, 1.645, 5)


def test_nenhum_dado_novo_e_lido() -> None:
    arvore = ast.parse(Path(x.__file__).read_text(encoding="utf-8"))
    importados = {a.name for n in ast.walk(arvore) if isinstance(n, ast.ImportFrom | ast.Import) for a in n.names}
    assert not importados & {"dados_novos", "zipfile", "tabelas_cvm", "ipe", "acontecimentos", "motivos"}
    lidos = {n.attr for n in ast.walk(arvore) if isinstance(n, ast.Attribute) and n.attr.startswith("le_")}
    assert lidos == {"le_sinais_do_estudo_1", "le_indice_congelado"}  # do índice, só se passou pela porta
