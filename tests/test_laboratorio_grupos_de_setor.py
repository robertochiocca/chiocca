"""O tamanho dos grupos de setor da ficha em rascunho do BR-EXP-009: só conta companhias, sem o acontecimento e sem a
nota. Aqui, só dados inventados e o arquivo já gravado."""

from __future__ import annotations

import ast
import json
from typing import Any

import pandas as pd
import pytest

from chiocca.base import RAIZ
from chiocca.laboratorio.brasil import grupos_de_setor as x


def _t(*grupos: tuple[int, str | None, int]) -> pd.DataFrame:
    """`n` companhias de um setor num exercício, cada uma com um código só dela."""
    linhas = [(a, s) for a, s, n in grupos for _ in range(n)]
    t = pd.DataFrame(linhas, columns=["exercicio", "setor"])
    return t.assign(cd_cvm=range(len(t)))


@pytest.mark.parametrize(
    ("no_cadastro", "junto"),
    [
        ("Emp. Adm. Part. - Energia Elétrica", "Energia Elétrica"),
        ("Energia Elétrica", "Energia Elétrica"),
        ("Const. Civil, Mat. Const. e Decoração", "Construção Civil, Mat. Constr. e Decoração"),
        ("Emp. Adm. Part. - Máqs., Equip., Veíc. e Peças", "Máquinas, Equipamentos, Veículos e Peças"),
        ("Serviços Médicos", "Serviços médicos"),
        (None, None),
    ],
)
def test_a_holding_entra_no_setor_dela_e_cada_setor_tem_um_nome_so(no_cadastro: str | None, junto: str | None) -> None:
    assert x.junta(no_cadastro) == junto


def test_o_tamanho_dos_grupos_a_mao() -> None:
    """Num exercício, A tem 12 companhias, B tem 10 e C tem 2; no outro, A tem 11, e 4 não têm setor."""
    t = _t((2010, "A", 12), (2010, "B", 10), (2010, "C", 2), (2011, "A", 11), (2011, None, 4))
    r = x.tamanhos(t, [10, 12, 20])
    assert [i["minimo"] for i in r] == [10, 12, 20]
    de_10, de_12, de_20 = r
    assert de_10 == {
        "minimo": 10,
        "empresa_anos_com_grupo": 33,
        "parte": round(33 / 39, 4),
        "grupos_por_exercicio": [1, 2],
        "sem_grupo_por_exercicio": [2, 4],
    }
    assert (de_12["empresa_anos_com_grupo"], de_12["grupos_por_exercicio"]) == (12, [0, 1])
    assert (de_12["sem_grupo_por_exercicio"], de_20["parte"]) == ([12, 15], 0.0)


def test_a_mesma_companhia_com_duas_datas_conta_uma_vez_no_grupo() -> None:
    t = _t((2010, "A", 9))
    assert x.tamanhos(pd.concat([t, t.head(1)]), [10])[0]["empresa_anos_com_grupo"] == 0


def test_o_modulo_nao_le_acontecimento_nem_calcula_ingrediente() -> None:
    arvore = ast.parse((RAIZ / "chiocca/laboratorio/brasil/grupos_de_setor.py").read_text(encoding="utf-8"))
    importados = {a.name for n in ast.walk(arvore) if isinstance(n, ast.ImportFrom | ast.Import) for a in n.names}
    assert not importados & {"indice_de_pesos", "br_exp_008", "acontecimentos", "reservas", "para_o_br_exp_008"}
    atributos = {n.attr for n in ast.walk(arvore) if isinstance(n, ast.Attribute)}
    assert not atributos & {"le_acontecimentos", "le_aprendizado", "le_republicacoes", "le_indice_congelado"}
    assert not set(x.DOS_EUA) & {"positiva"}


def _json() -> dict[str, Any]:
    r: dict[str, Any] = json.loads(x.DESTINO.read_text(encoding="utf-8"))
    return r


def test_o_arquivo_gravado_tem_o_universo_das_fichas_e_so_agregados() -> None:
    r = _json()
    resultado = json.loads((RAIZ / "docs/laboratorio/brasil/resultados/BR-EXP-008-v1.json").read_text("utf-8"))
    paises = resultado["aprendizado"]["paises"]
    assert r["brasil"]["2010-2016"]["empresa_anos"] == paises["brasil"]["empresa_anos"] == 3014
    assert r["eua"]["2011-2016"]["empresa_anos"] == paises["eua"]["empresa_anos"] == 15638
    assert set(r) == {"gerado_por", "o_que_e", "brasil", "eua"}
    for pais, periodos in (("brasil", {"2010-2016", "2017-2022"}), ("eua", {"2011-2016"})):
        assert set(r[pais]) == periodos
        for p in r[pais].values():
            assert [i["minimo"] for i in p["por_minimo"]] == list(x.MINIMOS)
            partes = [i["parte"] for i in p["por_minimo"]]
            assert partes == sorted(partes, reverse=True) and 0 < partes[-1] < partes[0] < 1
            for i in p["por_minimo"]:
                menor, maior = i["sem_grupo_por_exercicio"]
                assert menor <= maior and (menor == 0 or menor >= 5)  # nenhuma célula de 1 a 4 companhias
