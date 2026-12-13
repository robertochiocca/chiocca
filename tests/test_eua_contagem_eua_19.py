"""O dimensionamento do EUA-19 (aprovado por Roberto em 13/12/2026) em dois trimestres sintéticos feitos à mão, com o
exemplo de `tests/test_eua_emenda_parcial.py`: só o `sub.txt` e o `num.txt` (os zips nem precisam do `pre.txt`), a
conferência pelo manifesto e pela tabela registrada (lida sem o desfecho), os limites da (5) sem o Benford e a regra de
1%. Nenhum arquivo da SEC é lido.
"""

from __future__ import annotations

import csv
import io
import json
import zipfile
from pathlib import Path

import pandas as pd
import pytest

from chiocca.eua import contagem_eua_19 as ce
from chiocca.eua import emenda_parcial as ep
from chiocca.eua import estudo, sec
from chiocca.v2.motor_v2 import benford
from tests.test_eua_emenda_parcial import _dados

TRIMESTRES = ["2023q1", "2023q2"]


def _txt(df: pd.DataFrame) -> bytes:
    b = io.StringIO()
    df.to_csv(b, sep="\t", index=False, quoting=csv.QUOTE_NONE)
    return b.getvalue().encode("utf-8")


def _zips(pasta: Path, com_pre: bool = False) -> Path:
    """Os dois trimestres (o primeiro com o que saiu em março; o segundo, o resto) e o manifesto deles."""
    sub_todo, num, pre = _dados()
    pasta.mkdir(parents=True, exist_ok=True)
    linhas = []
    for q, no_trimestre in zip(TRIMESTRES, (sub_todo.filed < "20230401", sub_todo.filed >= "20230401"), strict=True):
        sub = sub_todo[no_trimestre]
        caminho = pasta / f"{q}.zip"
        with zipfile.ZipFile(caminho, "w") as z:
            z.writestr("sub.txt", _txt(sub.assign(fy="2022")))
            z.writestr("num.txt", _txt(num[num.adsh.isin(set(sub.adsh))]))
            if com_pre:
                z.writestr("pre.txt", _txt(pre[pre.adsh.isin(set(sub.adsh))]))
        linhas.append({"arquivo": f"fsds/{q}.zip", "url": "u", "bytes": "1", "sha256": sec.sha256(caminho),
                       "baixado_em_utc": "2026-11-28"})  # fmt: skip
    manifesto = pasta / "manifesto.csv"
    pd.DataFrame(linhas, columns=sec.COLUNAS).to_csv(manifesto, index=False)
    return manifesto


def _tabela(caminho: Path, avaliadas: int = 450) -> Path:
    """A tabela registrada falsa: as sete empresa-anos do exemplo pela versão usada (E avaliada só pelo Benford, que a
    leitura sem o `pre.txt` não vê) e outras `avaliadas` não financeiras avaliadas pelo v1, com a coluna do desfecho."""
    nf, sr = estudo.AMOSTRA_NF, estudo.FORA_SEM_RECEITA
    linhas = [("20", "a2", "10-K/A", sr, False, False), ("30", "b2", "10-K/A", nf, False, False),
              ("40", "c1", "10-K", nf, False, False), ("50", "d1", "10-K", nf, False, False),
              ("60", "e2", "10-K/A", nf, False, True), ("70", "f2", "10-K/A", nf, False, False),
              ("80", "g2", "10-K/A", nf, False, False)]  # fmt: skip
    linhas += [(str(1000 + i), f"x{i}", "10-K", nf, True, True) for i in range(avaliadas)]
    t = pd.DataFrame(linhas, columns=["cd_cvm", "versao", "form", "amostra", "avaliada", "avaliada_v2"])
    t = t.assign(dt_refer="2022-12-31", exercicio=2022, positiva=True)
    t.to_csv(caminho, index=False, compression="gzip")
    return caminho


def test_o_minimo_do_benford_e_o_do_motor_congelado() -> None:
    assert ce.MINIMO_DO_BENFORD == benford.MINIMO_NUMEROS


def test_a_leitura_sem_o_pre_da_os_mesmos_numeros_que_a_do_estudo(tmp_path: Path) -> None:
    _zips(tmp_path, com_pre=True)
    for q in TRIMESTRES:
        caminho = tmp_path / f"{q}.zip"
        do_estudo = estudo.le_trimestre(caminho, estudo.EXERCICIOS)
        lida, teto = ce.le_num(caminho, ce.le_sub(caminho))
        assert lida.valores == do_estudo.valores and lida.anterior == do_estudo.anterior
        assert lida.sub.equals(do_estudo.sub) and lida.benford.empty
        if q == "2023q1":
            assert teto["g1"] == 22 and teto["a1"] == 2 and teto["b1"] == 4  # B: t-1 fica fora do teto
            assert len(do_estudo.benford[do_estudo.benford.adsh == "g1"]) == 20  # os de verdade: só os do balanço


def test_confere_trimestres_pelo_manifesto(tmp_path: Path) -> None:
    manifesto = _zips(tmp_path)
    assert ce.confere_trimestres(tmp_path, manifesto, TRIMESTRES) == 2
    with pytest.raises(SystemExit, match="fora do manifesto"):
        ce.confere_trimestres(tmp_path, manifesto, [*TRIMESTRES, "2023q3"])
    (tmp_path / "2023q2.zip").write_bytes(b"outro")
    with pytest.raises(SystemExit, match="SHA-256 diferente"):
        ce.confere_trimestres(tmp_path, manifesto, TRIMESTRES)


def test_so_as_empresa_anos_com_emenda_sao_lidas(tmp_path: Path) -> None:
    _zips(tmp_path)  # sem o pre.txt: a leitura nunca o abre
    e, teto = ce.le_entregas(tmp_path, TRIMESTRES, processos=1)
    assert sorted(e.sub.adsh) == ["a1", "a2", "b1", "b2", "c1", "c2", "d1", "d2", "e1", "e2", "f1", "f2", "g1", "g2"]
    assert set(teto) <= set(e.sub.adsh)
    sub = pd.concat([ce.le_sub(tmp_path / f"{q}.zip") for q in TRIMESTRES])
    assert ce.chaves_com_emenda(sub) == {(c, "20221231") for c in ("20", "30", "40", "50", "60", "70", "80")}


def test_calcular_a_mao(tmp_path: Path) -> None:
    """Pela versão usada, a tabela; pela original: A e E na (5) exata (teto 2), B avaliada pelo v1, F sem versão e G
    indeterminada (teto 22). Limite inferior: A sai da (4) e entra na (5), E entra na (5), B e F saem da (5): 4 mudam.
    Limite superior: G também sai da (5): 5 mudam. Com 450 avaliadas pelo v1: 0,89% e 1,11%."""
    manifesto = _zips(tmp_path)
    tabela = _tabela(tmp_path / "t.csv.gz")
    d = ce.calcular(tmp_path, manifesto, tabela, TRIMESTRES, processos=1)
    a = d["por_exercicio"]["2022"]
    assert a["avaliadas_v1"] == 450 and a["indeterminadas_na_5"] == ce.MENOS_DE_5
    baixo, alto = a["limite_inferior"], a["limite_superior"]
    for lim in (baixo, alto):
        assert lim["versao_usada_e_emenda"] == 5 and lim["exclusao_4"] == {"sairia": ce.MENOS_DE_5, "entraria": 0}
        assert lim["por_conta"]["receita_liquida"] == ce.MENOS_DE_5 and lim["por_conta"]["ativo_total"] == 0
    assert baixo["exclusao_5"] == {"sairia": ce.MENOS_DE_5, "entraria": ce.MENOS_DE_5}
    assert baixo["muda_4_ou_5"] == ce.MENOS_DE_5 and alto["muda_4_ou_5"] == 5
    assert a["fracao_das_avaliadas_inferior"] is None and a["fracao_das_avaliadas_superior"] == pytest.approx(5 / 450)
    assert d["acima_de_1_por_cento"] == {"inferior": [], "superior": ["2022"]}
    assert set(d["por_exercicio"]) == {str(x) for x in estudo.EXERCICIOS}
    assert (
        d["por_exercicio"]["2011"]["avaliadas_v1"] == 0
        and d["por_exercicio"]["2011"]["fracao_das_avaliadas_inferior"] is None
    )
    assert d["total"]["limite_superior"] == alto and d["execucao"]["trimestres_conferidos"] == 2
    texto = json.dumps({k: v for k, v in d.items() if k != "execucao"})
    for ident in ('"a1"', '"a2"', '"g1"', '"20"', '"80"', "positiva"):
        assert ident not in texto  # só agregados, sem o desfecho
    d2 = ce.calcular(tmp_path, manifesto, _tabela(tmp_path / "t2.csv.gz", 600), TRIMESTRES, processos=1)
    assert d2["acima_de_1_por_cento"] == {"inferior": [], "superior": []}


def test_a_leitura_tem_de_bater_com_a_tabela(tmp_path: Path) -> None:
    manifesto = _zips(tmp_path)
    t = pd.read_csv(_tabela(tmp_path / "t.csv.gz"), dtype={"cd_cvm": str})
    t.loc[t.cd_cvm == "20", "amostra"] = estudo.AMOSTRA_NF  # A com receita na tabela
    t.to_csv(tmp_path / "errada.csv.gz", index=False, compression="gzip")
    with pytest.raises(SystemExit, match="situações pela versão usada diferentes"):
        ce.calcular(tmp_path, manifesto, tmp_path / "errada.csv.gz", TRIMESTRES, processos=1)
    t = pd.read_csv(_tabela(tmp_path / "t.csv.gz"), dtype={"cd_cvm": str})
    t.loc[t.cd_cvm == "60", "form"] = "10-K"
    t.to_csv(tmp_path / "errada2.csv.gz", index=False, compression="gzip")
    with pytest.raises(SystemExit, match="diferentes da tabela"):
        ce.calcular(tmp_path, manifesto, tmp_path / "errada2.csv.gz", TRIMESTRES, processos=1)


def test_a_tabela_e_lida_sem_o_desfecho(tmp_path: Path) -> None:
    t = ce.le_tabela(_tabela(tmp_path / "t.csv.gz"))
    assert "positiva" not in t.columns and set(t.columns) == set(ce.COLUNAS_DA_TABELA)


def test_o_resultado_nao_e_sobrescrito(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    saida = tmp_path / "contagem.json"
    saida.write_text("{}", encoding="utf-8")
    monkeypatch.setattr(ce, "SAIDA", saida)
    with pytest.raises(SystemExit, match="não é sobrescrito"):
        ce.main([])


def test_fora_do_registro_da_confirmacao_e_do_estudo() -> None:
    from chiocca.base import RAIZ

    registro = json.loads((RAIZ / "docs" / "eua_codigo_congelado.json").read_text(encoding="utf-8"))
    assert "chiocca/eua/contagem_eua_19.py" not in registro["codigo"]
    assert "chiocca/eua/emenda_parcial.py" not in registro["codigo"]
    assert ep.EMENDA == "10-K/A"
