"""O setor financeiro que entra como não financeiro no Brasil (pedido de Roberto de 01/01/2027, item 3): quem é do
grupo, a contagem dele entre as avaliadas e nas três listas, com linhas inventadas, e o resultado gravado."""

from __future__ import annotations

import ast
import json
from datetime import date
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest

from chiocca import grupos
from chiocca.dois_bracos import contagem_do_setor as contagem
from chiocca.dois_bracos import ensaio, lista, registro, setor_financeiro
from chiocca.laboratorio import amostra_do_artigo
from chiocca.laboratorio.brasil import medida_unica as mu

DAS_TABELAS = {"bancos_seguros_e_credito", "securitizadoras_e_bolsas"}


# ---- quem é do grupo ----


def test_o_grupo_e_o_das_tabelas_do_artigo_com_as_holdings() -> None:
    for grupo, nomes in amostra_do_artigo.SETORES_DA_CVM.items():
        for nome in nomes:
            assert setor_financeiro.e_do_setor(nome) is (grupo in DAS_TABELAS), nome
            if not nome.startswith("Emp. Adm. Part."):
                assert setor_financeiro.e_do_setor(f"Emp. Adm. Part. - {nome}") is (grupo in DAS_TABELAS), nome


def test_os_dez_candidatos_da_regra_do_estudo_1_sao_do_grupo() -> None:
    assert len(grupos.SETORES_CANDIDATOS) == 10 and all(map(setor_financeiro.e_do_setor, grupos.SETORES_CANDIDATOS))


@pytest.mark.parametrize("setor", [None, float("nan"), "", "Cooperativas", "Securitização", "Sem Setor Principal",
                                   "Emp. Adm. Part. - Sem Setor Principal"])  # fmt: skip
def test_sem_setor_ou_com_outro_nome_nao_e_do_grupo(setor: object) -> None:
    assert setor_financeiro.e_do_setor(setor) is False


def test_a_regra_do_grupo_entra_no_registro_e_a_contagem_nao() -> None:
    """A leitura usa a regra; a contagem de 01/01/2027 nenhum dos dois programas importa."""
    fecho = registro.fecho()
    assert "chiocca/dois_bracos/setor_financeiro.py" in fecho
    assert "chiocca/dois_bracos/contagem_do_setor.py" not in fecho


# ---- a contagem ----


def _avaliadas() -> pd.DataFrame:
    """Dois exercícios de 100 avaliadas: as 20 de maior alavancagem são do setor financeiro, mais duas das primeiras da
    demora em 2020. Na lista do índice, nenhuma."""
    k = np.arange(100)
    partes = []
    for ano in (2020, 2021):
        do_setor = (k >= 80) | ((k < 2) & (ano == 2020))
        partes.append(pd.DataFrame({
            "exercicio": ano, "cd_cvm": [str(1000 + i) for i in k], "dt_refer": f"{ano}-12-31",
            "alavancagem": 0.2 + k / 100, "setor": np.where(do_setor, "Securitização de Recebíveis", "Comércio"),
            "lista_demora": k < 10, "lista_indice": (k >= 10) & (k < 20),
        }))  # fmt: skip
    return pd.concat(partes, ignore_index=True)


def test_quantas_sao_em_cada_exercicio() -> None:
    linhas = contagem.por_exercicio(_avaliadas())
    assert linhas == [{"exercicio": 2020, "avaliadas": 100, "do_setor_financeiro": 22},
                      {"exercicio": 2021, "avaliadas": 100, "do_setor_financeiro": 20}]  # fmt: skip


def test_os_lugares_em_cada_lista_com_a_mascara() -> None:
    """A lista da regra boba é a da leitura: a maior alavancagem, 10% de todas as avaliadas."""
    r = contagem.nas_listas(_avaliadas())
    assert (r["avaliadas"], r["do_setor_financeiro"]) == (200, 42)
    assert r["por_lista"] == {lista.INDICE: {"lugares": 20, "do_setor_financeiro": 0},
                              lista.DEMORA: {"lugares": 20, "do_setor_financeiro": "menos de 5"},
                              mu.BOBA: {"lugares": 20, "do_setor_financeiro": 20}}  # fmt: skip
    de_2020, de_2021 = r["por_exercicio"]
    assert de_2020[lista.DEMORA] == {"lugares": 10, "do_setor_financeiro": "menos de 5"}
    assert de_2021[lista.DEMORA] == {"lugares": 10, "do_setor_financeiro": 0}
    assert de_2020[mu.BOBA] == de_2021[mu.BOBA] == {"lugares": 10, "do_setor_financeiro": 10}


def test_um_ano_escondido_nao_sai_pelo_total() -> None:
    """Na demora, 2 em 2020 e 9 em 2021, com o total de 11 ao lado: os dois ficam escondidos."""
    a = _avaliadas()
    a.loc[(a.exercicio == 2021) & a.cd_cvm.isin([str(1000 + i) for i in range(9)]), "setor"] = "Factoring"
    r = contagem.nas_listas(a)
    assert r["por_lista"][lista.DEMORA]["do_setor_financeiro"] == 11
    assert [x[lista.DEMORA]["do_setor_financeiro"] for x in r["por_exercicio"]] == ["menos de 5", "oculto"]


def test_cada_setor_junta_a_holding_dele() -> None:
    a = _avaliadas()
    a.loc[a.cd_cvm == "1099", "setor"] = "Emp. Adm. Part. - Bancos"
    a.loc[a.cd_cvm.between("1080", "1085"), "setor"] = "Emp. Adm. Part. - Securitização de Recebíveis"
    por = contagem.por_setor(a)
    assert por["Bancos"] == "menos de 5" and por["Factoring"] == 0
    assert por["Securitização de Recebíveis"] == "oculto"  # o único visível: com o total, daria o escondido


def test_a_mediana_da_alavancagem_do_grupo_e_a_das_outras() -> None:
    r = contagem.nas_listas(_avaliadas())["mediana_da_alavancagem"]
    assert r["do_setor_financeiro"] > 1.0 > r["das_outras"]


# ---- as conferências ----


def test_o_setor_do_programa_da_lista_tem_de_ser_o_da_base() -> None:
    a = _avaliadas()
    da_base = pd.concat([a[::-1], a.assign(exercicio=2019)])  # outra ordem e mais um exercício: não faz diferença
    contagem.confere_o_setor(a, da_base)
    with pytest.raises(SystemExit, match="não são os da base"):
        contagem.confere_o_setor(a.assign(setor=["Comércio", *a.setor[1:]]), da_base)
    with pytest.raises(SystemExit, match="não são os da base"):
        contagem.confere_o_setor(a.iloc[1:], da_base)


def test_sem_a_tabela_guardada_do_ensaio_nada_roda(tmp_path: Path) -> None:
    guardada = tmp_path / contagem.DO_ENSAIO
    guardada.parent.mkdir(parents=True)
    guardada.write_bytes(b"exercicio\n")
    with pytest.raises(SystemExit, match="não é a tabela do ensaio"):
        contagem.do_programa_da_lista(tmp_path, tmp_path, date(2027, 1, 2))


# ---- nenhuma correção é lida ----


def test_a_contagem_nao_conhece_as_correcoes() -> None:
    arvore = ast.parse(Path(contagem.__file__).read_text(encoding="utf-8"))
    importados = {a.name for n in ast.walk(arvore) if isinstance(n, ast.ImportFrom | ast.Import) for a in n.names}
    assert not importados & {"republicacoes", "motivos", "leitura", "comparativo", "acontecimentos"}
    usados = {n.attr for n in ast.walk(arvore) if isinstance(n, ast.Attribute)
              and isinstance(n.value, ast.Name) and n.value.id == "reserva_br"}  # fmt: skip
    assert usados == {"le_empresa_ano", "le_sinais_do_estudo_1", "BASE", "SINAIS_DO_ESTUDO_1"}
    assert set(contagem.DO_ESTUDO_1) == {"exercicio", "cd_cvm", "dt_refer", "amostra", "avaliada"}  # nenhum alerta


def _publicada() -> dict[str, Any]:
    r: dict[str, Any] = json.loads(contagem.RESULTADO.read_text(encoding="utf-8"))
    return r


def test_a_contagem_publicada_bate_com_as_tabelas_do_artigo() -> None:
    """As do setor financeiro que entram, menos as que usam o plano dos bancos ou das seguradoras, dão o grupo."""
    a = _publicada()["avaliadas"]
    brasil = json.loads(amostra_do_artigo.DESTINO.read_text(encoding="utf-8"))["paises"]["brasil"]
    do_setor = {s["setor"]: s["entra"] for s in brasil["por_setor"]}
    celulas = {c["grupo"]: c for c in brasil["tamanho_e_divida"]["todas"]["celulas"]}
    sem, todas = celulas["nao_financeiras"], celulas["todas"]
    assert (a["empresa_anos"], a["companhias"]) == (sem["empresa_anos"], sem["companhias"])
    do_plano_dos_bancos = todas["empresa_anos"] - sem["empresa_anos"]
    assert a["do_setor_financeiro"] == sum(do_setor[s] for s in DAS_TABELAS) - do_plano_dos_bancos
    for campo in ("avaliadas", "do_setor_financeiro"):
        total = a["empresa_anos" if campo == "avaliadas" else campo]
        assert sum(x[campo] for x in a["por_exercicio"]) == total, campo
    assert [x["exercicio"] for x in a["por_exercicio"]] == list(range(a["exercicios"][0], a["exercicios"][1] + 1))


def test_os_lugares_publicados_sao_os_do_ensaio() -> None:
    r, do_ensaio = _publicada(), json.loads(ensaio.RESULTADO.read_text(encoding="utf-8"))["por_exercicio"]
    b, anos = r["listas"], [x["exercicio"] for x in do_ensaio]
    assert [x["exercicio"] for x in b["por_exercicio"]] == anos == list(range(*b["exercicios"])) + [b["exercicios"][1]]
    assert b["avaliadas"] == sum(x["avaliadas"]["no_programa"] for x in do_ensaio)
    lugares = sum(x["demora"]["na_lista"] for x in do_ensaio)
    assert {v["lugares"] for v in b["por_lista"].values()} == {lugares}
    dos_anos = [x for x in r["avaliadas"]["por_exercicio"] if x["exercicio"] in anos]
    assert b["do_setor_financeiro"] == sum(x["do_setor_financeiro"] for x in dos_anos)


def test_nenhum_numero_publicado_de_1_a_4_e_as_entradas_estao_guardadas() -> None:
    r = _publicada()

    def contagens(x: Any) -> list[int]:
        if isinstance(x, dict):
            return [n for k, v in x.items() if not k.startswith("exercicio") for n in contagens(v)]
        return [x] if isinstance(x, int) else []

    def celulas(x: Any) -> list[int]:
        return [n for c in x for n in contagens(c)]

    numeros = contagens(r["avaliadas"]) + contagens(r["listas"])
    numeros += celulas(r["avaliadas"]["por_exercicio"]) + celulas(r["listas"]["por_exercicio"])
    assert len(numeros) > 60 and not [n for n in numeros if 1 <= n <= 4]
    inventario = json.loads((contagem.base.RAIZ / "docs/auditoria/inventario_dados_brutos.json").read_text("utf-8"))
    guardados = {i.get("sha256") for i in inventario["itens"] if i["situacao"] == "chiocca-dados-privados"}
    assert len(r["entradas"]) == 3 and set(r["entradas"].values()) <= guardados
