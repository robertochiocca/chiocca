"""O ensaio do programa da lista nos exercícios de 2018 a 2022, contra as listas do BR-EXP-006 (pedido de Roberto de
28/12/2026, item 4b): a conta da comparação, com linhas inventadas, e o resultado gravado."""

from __future__ import annotations

import ast
import json
import re
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from chiocca import cdi
from chiocca.base import RAIZ
from chiocca.dois_bracos import ensaio, lista
from tests import fixtures_dois_bracos as fd
from tests.test_dois_bracos_lista import COMPANHIAS, HOJE, _docs, _escreve


def _linhas(n: int = 12) -> pd.DataFrame:
    """Linhas inventadas, com as colunas da lista."""
    k = np.arange(n)
    return pd.DataFrame({
        "exercicio": 2020, "cd_cvm": [str(100 + i) for i in k], "dt_refer": "2020-12-31", "alavancagem": 0.5 + k / 10,
        "demora": 60 + k, "indice": np.where(k == 3, np.nan, 10.0 - k), "lista_demora": k >= n - 2,
        "lista_indice": k < 2,
    })  # fmt: skip


def _da_ficha(d: pd.DataFrame) -> pd.DataFrame:
    return d.rename(columns={"lista_demora": "alerta_demora", "lista_indice": "alerta_indice"})


# ---- a comparação ----


def test_tudo_igual() -> None:
    minhas = _linhas()
    r = ensaio.compara(minhas, _da_ficha(minhas))
    assert r["igual"] is True
    assert r["avaliadas"] == {"no_programa": 12, "na_ficha": 12, "so_no_programa": 0, "so_na_ficha": 0}
    assert r["demora"] == {"na_lista": 2, "na_lista_da_ficha": 2, "so_no_programa": 0, "so_na_ficha": 0,
                           "valores_diferentes": 0}  # fmt: skip
    assert r["indice"]["valores_diferentes"] == r["alavancagem"]["valores_diferentes"] == 0


def test_o_arredondamento_da_maquina_nao_e_diferenca_mas_a_sexta_casa_e() -> None:
    minhas = _linhas()
    outra = _da_ficha(minhas).assign(indice=minhas.indice + 1e-13)
    assert ensaio.compara(minhas, outra)["igual"] is True
    outra.loc[1, "indice"] += 2e-6
    r = ensaio.compara(minhas, outra)
    assert r["igual"] is False and r["indice"]["valores_diferentes"] == "menos de 5"
    vazio = _da_ficha(minhas)
    vazio.loc[0, "indice"] = np.nan  # num lado há valor, no outro não
    assert ensaio.compara(minhas, vazio)["indice"]["valores_diferentes"] == "menos de 5"


def test_uma_lista_diferente_e_uma_companhia_a_mais_aparecem_com_a_mascara() -> None:
    minhas = _linhas()
    trocada = _da_ficha(minhas)
    trocada.loc[[0, 11], "alerta_demora"] = [True, False]
    r = ensaio.compara(minhas, trocada)
    assert r["igual"] is False and r["demora"]["so_no_programa"] == r["demora"]["so_na_ficha"] == "menos de 5"
    r = ensaio.compara(minhas, _da_ficha(minhas).iloc[:-6])
    assert r["igual"] is False and r["avaliadas"]["so_no_programa"] == 6 and r["avaliadas"]["so_na_ficha"] == 0


# ---- nenhuma correção é lida ----


def test_da_ficha_so_saem_as_colunas_dos_dois_bracos(tmp_path: Path) -> None:
    """`ja_teve` e a lista do histórico vêm das correções: nem são lidas. As outras colunas nem precisam existir."""
    assert not {"ja_teve", "alerta_historico"} & set(ensaio.COLUNAS_DA_FICHA)
    p = tmp_path / "ficha.csv"
    _da_ficha(_linhas()).assign(ja_teve=True, alerta_historico=True).to_csv(p, index=False)
    lida = ensaio.le_a_ficha(p, ensaio.copias.sha256(p))
    assert sorted(lida.columns) == sorted(ensaio.COLUNAS_DA_FICHA) and lida.cd_cvm.tolist()[0] == "100"
    with pytest.raises(SystemExit, match="não é o arquivo"):
        ensaio.le_a_ficha(p, "0" * 64)


def test_o_ensaio_nao_conhece_as_correcoes() -> None:
    arvore = ast.parse(Path(ensaio.__file__).read_text(encoding="utf-8"))
    importados = {a.name for n in ast.walk(arvore) if isinstance(n, ast.ImportFrom | ast.Import) for a in n.names}
    assert not importados & {"republicacoes", "motivos", "leitura", "comparativo", "reserva_br", "medida_unica"}
    assert ensaio.EXERCICIOS == range(2018, 2023)  # todos dentro do lacre de hoje


# ---- o caminho é o da lista de verdade ----


def test_o_ensaio_faz_a_lista_pelo_mesmo_caminho_da_de_2026(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    g = fd.Guardados(tmp_path)
    molde = tmp_path / "molde"
    molde.mkdir()
    _escreve(molde, 2022, _docs(2022, c105="2023-04-28"))
    for conjunto, nome in (("dfp", "dfp_cia_aberta_2022.zip"), ("fca", "fca_cia_aberta_2022.zip"),
                           ("cadastro", "cad_cia_aberta.csv")):  # fmt: skip
        (g.pasta(conjunto, "2026-11-23") / nome).write_bytes((molde / nome).read_bytes())
        g.anota(conjunto, "2026-11-23", nome)
    chamadas = []
    original = lista.das_copias

    def das_copias(*a: object, **k: object) -> object:
        chamadas.append(a)
        return original(*a, **k)  # type: ignore[arg-type]

    monkeypatch.setattr(lista, "das_copias", das_copias)
    a, entradas = ensaio.do_programa(2022, g.dados_brutos, g.privados, date(2026, 12, 29))
    assert chamadas and a.cd_cvm.tolist() == list(COMPANHIAS) and a.lista_demora.sum() == 2
    assert {n for n, _ in entradas} >= {"dfp/2026-11-23/dfp_cia_aberta_2022.zip", "data/cdi_sgs4389.csv"}
    assert dict(entradas)["data/cdi_sgs4389.csv"] == ensaio.copias.sha256(cdi.SNAPSHOT)
    with pytest.raises(SystemExit, match="refeita depois do corte"):  # a lista de verdade pede mais: uma cópia da época
        lista.gera(2022, g.dados_brutos, g.privados, HOJE, "a" * 40, HOJE)


# ---- o resultado gravado ----


def test_o_resultado_gravado_diz_que_deu_igual_nos_cinco_exercicios() -> None:
    r = json.loads(ensaio.RESULTADO.read_text(encoding="utf-8"))
    assert r["igual"] is True and [x["exercicio"] for x in r["por_exercicio"]] == list(ensaio.EXERCICIOS)
    da_ficha = json.loads((RAIZ / "docs/laboratorio/brasil/resultados/BR-EXP-006-v2.json").read_text(encoding="utf-8"))
    publicos = {x["exercicio"]: x for x in da_ficha["universo"]["por_exercicio"]}
    for x in r["por_exercicio"]:
        p = publicos[x["exercicio"]]
        assert x["igual"] is True and x["avaliadas"]["no_programa"] == x["avaliadas"]["na_ficha"] == p["avaliadas"]
        for braco in ("demora", "indice"):
            assert x[braco]["na_lista"] == x[braco]["na_lista_da_ficha"] == p["orcamento"]
            assert x[braco]["so_no_programa"] == x[braco]["so_na_ficha"] == x[braco]["valores_diferentes"] == 0
    # os mesmos arquivos da CVM que a ficha leu
    entradas = {n.rsplit("/", 1)[-1]: sha for x in r["por_exercicio"] for n, sha in x["entradas"] if "2026-11-23" in n}
    for ano in ensaio.EXERCICIOS:
        esperado = da_ficha["execucao"]["entradas"][f"copia_dfp_{ano}"]["sha256"]
        assert entradas[f"dfp_cia_aberta_{ano}.zip"] == esperado
    assert r["ficha"]["sha256"] == ensaio.FICHA_SHA256


def test_o_resultado_gravado_so_traz_contagens_e_o_nome_dos_arquivos_lidos() -> None:
    r = json.loads(ensaio.RESULTADO.read_text(encoding="utf-8"))
    assert set(r) == {"o_que_e", "feito_em", "commit", "python", "ficha", "igual", "por_exercicio"}
    lidos = re.compile(
        r"(dfp|fca|cadastro)/[0-9-]{10}/[a-z_]+(_20[0-9]{2})?\.(zip|csv)|enet/[0-9]+_con\.csv|(data|docs)/.+"
    )
    for x in r["por_exercicio"]:
        comparadas = ("avaliadas", "alavancagem", "demora", "indice")
        assert set(x) == {"exercicio", "igual", "entradas", *comparadas}
        assert all(isinstance(v, int) or v == "menos de 5" for c in comparadas for v in x[c].values())
        assert all(lidos.fullmatch(nome) and len(sha) == 64 for nome, sha in x["entradas"])
