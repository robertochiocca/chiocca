"""A simulação das fichas BR-EXP-006 e BR-EXP-007 na versão 2: com uma candidata e os cortes do BR-EXP-003, a conta é a
dele; as taxas são as das contagens de depois da regra dos motivos; nada de verdade é lido."""

from __future__ import annotations

import ast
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


def test_as_taxas_sao_as_de_depois_da_regra() -> None:
    avaliadas = {str(a): 100 for a in range(2010, 2023)}
    taxas, cobertura = x.taxas(_contagem(88), avaliadas, "problema_no_documento", outras=0.01)
    assert taxas[2010] == taxas[2011] == {e3.QUEDA: 40 / 160, "outras": 0.01}
    assert taxas[2012] == taxas[2016] == {e3.QUEDA: 88 / 400, "outras": 0.01}
    assert taxas[2017][e3.QUEDA] == 16 / 80 and taxas[2022][e3.QUEDA] == 50 / 400
    assert set(cobertura.values()) == {0.8} and set(cobertura) == set(range(2010, 2023))
    # a contagem escondida pela máscara difere da de antes em menos de 5: vale a de antes
    escondida, _ = x.taxas(_contagem("oculto"), avaliadas, "problema_no_documento", outras=0.0)
    assert escondida[2012][e3.QUEDA] == 100 / 400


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


def test_nenhum_dado_novo_e_lido() -> None:
    arvore = ast.parse(Path(x.__file__).read_text(encoding="utf-8"))
    importados = {a.name for n in ast.walk(arvore) if isinstance(n, ast.ImportFrom | ast.Import) for a in n.names}
    assert not importados & {"dados_novos", "zipfile", "tabelas_cvm", "ipe", "acontecimentos", "motivos"}
    lidos = {n.attr for n in ast.walk(arvore) if isinstance(n, ast.Attribute) and n.attr.startswith("le_")}
    assert lidos == {"le_sinais_do_estudo_1"}
