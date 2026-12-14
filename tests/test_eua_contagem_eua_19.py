"""O dimensionamento do EUA-19 (aprovado por Roberto em 13/12/2026) em dois trimestres sintéticos feitos à mão, com o
exemplo de `tests/test_eua_emenda_parcial.py`: a primeira passada só com o `sub.txt` e o `num.txt` (os zips nem precisam
do `pre.txt`), a conferência pelo manifesto e pela tabela registrada (lida sem o desfecho), os limites da (5) sem o
Benford; a segunda, com o `pre.txt` só dos 10-K originais (resposta de Roberto da noite de 13/12/2026), o número exato,
que só pode mudar a situação das originais indeterminadas; e a regra de 1%. Nenhum arquivo da SEC é lido.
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


def _zips(pasta: Path, com_pre: bool = False, sem_no_pre: tuple[str, ...] = ()) -> Path:
    """Os dois trimestres (o primeiro com o que saiu em março; o segundo, o resto) e o manifesto deles; `sem_no_pre`
    tira tags do `pre.txt`."""
    sub_todo, num, pre = _dados()
    pre = pre[~pre.tag.isin(sem_no_pre)]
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
        com_pre, _ = ce.le_num(caminho, ce.le_sub(caminho), com_pre=True)  # a segunda passada: igual à do estudo
        assert com_pre.valores == do_estudo.valores and com_pre.anterior == do_estudo.anterior
        assert com_pre.benford.equals(do_estudo.benford)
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


def test_le_originais_so_os_pedidos(tmp_path: Path) -> None:
    _zips(tmp_path, com_pre=True)
    b = ce.le_originais(tmp_path, TRIMESTRES, {"g1", "a1"}, processos=1)
    assert set(b.adsh) == {"g1"} and len(b) == 20  # a1 não tem nenhuma tag no pre.txt do exemplo
    with pytest.raises(SystemExit, match="não foi achado"):
        ce.le_originais(tmp_path, TRIMESTRES, {"g2"}, processos=1)  # a 10-K/A não é original
    with pytest.raises(SystemExit, match="não foi achado"):
        ce.le_originais(tmp_path, TRIMESTRES, {"zz"}, processos=1)


def test_calcular_a_mao(tmp_path: Path) -> None:
    """Pela versão usada, a tabela; pela original: A e E na (5) exata (teto 2), B avaliada pelo v1, F sem versão e G
    indeterminada (teto 22). Limite inferior: A sai da (4) e entra na (5), E entra na (5), B e F saem da (5): 4 mudam.
    Limite superior: G também sai da (5): 5 mudam. Com 450 avaliadas pelo v1: 0,89% e 1,11%. O pre.txt da G tem as 20
    tags próprias no balanço: ela é elegível, e o exato é o limite superior."""
    manifesto = _zips(tmp_path, com_pre=True)
    tabela = _tabela(tmp_path / "t.csv.gz")
    d = ce.calcular(tmp_path, manifesto, tabela, TRIMESTRES, processos=1)
    a = d["por_exercicio"]["2022"]
    antes = a["antes_do_pre"]
    assert a["avaliadas_v1"] == 450 and antes["indeterminadas_na_5"] == ce.MENOS_DE_5
    assert antes["indeterminadas_elegiveis_pelo_pre"] == ce.MENOS_DE_5
    baixo, alto, certo = antes["limite_inferior"], antes["limite_superior"], a["exato"]
    for lim in (baixo, alto, certo):
        assert lim["versao_usada_e_emenda"] == 5 and lim["exclusao_4"] == {"sairia": ce.MENOS_DE_5, "entraria": 0}
        assert lim["por_conta"]["receita_liquida"] == ce.MENOS_DE_5 and lim["por_conta"]["ativo_total"] == 0
    assert baixo["exclusao_5"] == {"sairia": ce.MENOS_DE_5, "entraria": ce.MENOS_DE_5}
    assert baixo["muda_4_ou_5"] == ce.MENOS_DE_5 and alto["muda_4_ou_5"] == 5 and certo == alto
    assert antes["fracao_das_avaliadas_inferior"] is None
    assert antes["fracao_das_avaliadas_superior"] == pytest.approx(5 / 450) == a["fracao_das_avaliadas"]
    assert d["acima_de_1_por_cento"] == ["2022"]
    assert d["antes_do_pre"]["acima_de_1_por_cento"] == {"inferior": [], "superior": ["2022"]}
    # a avaliação do v1 (decisão de Roberto de 14/12/2026): só B entraria, e ela já muda na (5); não depende do pre.txt
    for lim in (baixo, alto, certo):
        assert lim["avaliada_v1"] == {"sairia": 0, "entraria": ce.MENOS_DE_5} and lim["muda_v1_fora_da_4_e_da_5"] == 0
    assert certo["muda_4_5_ou_v1"] == 5 and a["fracao_das_avaliadas_v1"] is None  # 1 de 450: a máscara esconde
    assert a["fracao_das_avaliadas_4_5_ou_v1"] == pytest.approx(5 / 450)
    assert d["acima_de_1_por_cento_4_5_ou_v1"] == ["2022"]
    assert d["originais_lidos_com_o_pre"] == ce.MENOS_DE_5  # a1, b1, e1 e g1
    assert set(d["por_exercicio"]) == {str(x) for x in estudo.EXERCICIOS}
    vazio = d["por_exercicio"]["2011"]
    assert vazio["avaliadas_v1"] == 0 and vazio["fracao_das_avaliadas"] is None
    assert d["total"]["exato"] == certo and d["total"]["antes_do_pre"]["limite_superior"] == alto
    assert d["execucao"]["trimestres_conferidos"] == 2
    texto = json.dumps({k: v for k, v in d.items() if k != "execucao"})
    for ident in ('"a1"', '"a2"', '"g1"', '"20"', '"80"', "positiva"):
        assert ident not in texto  # só agregados, sem o desfecho
    d2 = ce.calcular(tmp_path, manifesto, _tabela(tmp_path / "t2.csv.gz", 600), TRIMESTRES, processos=1)
    assert d2["acima_de_1_por_cento"] == [] and d2["antes_do_pre"]["acima_de_1_por_cento"]["superior"] == []
    assert d2["acima_de_1_por_cento_4_5_ou_v1"] == []


def test_calcular_a_mao_com_a_original_nao_elegivel(tmp_path: Path) -> None:
    """Sem uma das 20 tags próprias no pre.txt, a G fica com 19 números do Benford: não é elegível, fica na (5) pela
    original como pela usada, e o exato é o limite inferior (4 mudam, abaixo de 1% das 450)."""
    manifesto = _zips(tmp_path, com_pre=True, sem_no_pre=("Linha19",))
    d = ce.calcular(tmp_path, manifesto, _tabela(tmp_path / "t.csv.gz"), TRIMESTRES, processos=1)
    a = d["por_exercicio"]["2022"]
    assert a["exato"] == a["antes_do_pre"]["limite_inferior"] and a["exato"]["muda_4_ou_5"] == ce.MENOS_DE_5
    assert a["antes_do_pre"]["indeterminadas_elegiveis_pelo_pre"] == 0
    assert d["acima_de_1_por_cento"] == [] and d["antes_do_pre"]["acima_de_1_por_cento"]["superior"] == ["2022"]


def test_exato_so_muda_as_indeterminadas() -> None:
    """A segunda passada só pode levar uma original indeterminada da (5) para avaliada só pelo Benford."""
    c = pd.DataFrame(
        [("1", "2022-12-31", 2022, "u1", "o1", ep.EXCLUSAO_5, ep.EXCLUSAO_5, True, ()),
         ("2", "2022-12-31", 2022, "u2", "o2", ep.EXCLUSAO_5, ep.EXCLUSAO_5, True, ())],
        columns=ep.COLUNAS,
    )  # fmt: skip
    registrada = pd.Series([ep.SO_V2, ep.EXCLUSAO_5])
    teto = {"o1": 25, "o2": 3}
    numeros = pd.DataFrame({"adsh": ["o1"] * 21, "demonstracao": "BP", "valor": 1.0})
    certo = ce.exato(c, c.assign(situacao_original=[ep.SO_V2, ep.EXCLUSAO_5]), registrada, teto, numeros)
    assert certo.situacao_original.tolist() == [ep.SO_V2, ep.EXCLUSAO_5]
    assert certo.indeterminada.tolist() == [True, False]
    with pytest.raises(SystemExit, match="fora das indeterminadas"):  # o2 tem teto 3: não estava indeterminada
        ce.exato(c, c.assign(situacao_original=ep.SO_V2), registrada, teto, numeros)
    with pytest.raises(SystemExit, match="fora das indeterminadas"):  # só para avaliada só pelo Benford
        ce.exato(c, c.assign(situacao_original=[ep.AVALIADA_V1, ep.EXCLUSAO_5]), registrada, teto, numeros)
    with pytest.raises(SystemExit, match="mudou mais"):
        ce.exato(c, c.assign(faltam=[("ativo_total",), ()]), registrada, teto, numeros)
    with pytest.raises(SystemExit, match="mais números do Benford que o teto"):
        ce.exato(c, c, registrada, {"o1": 20, "o2": 3}, numeros)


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


def test_refaz_so_se_os_numeros_gravados_nao_mudam(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Com --refaz, o JSON já gravado é refeito pelo código atual só se cada número dele continuar igual; as chaves
    novas entram, e os textos e a execução podem mudar."""
    saida = tmp_path / "contagem.json"
    velho = {"o_que_e": "antigo", "acima_de_1_por_cento": [], "total": {"exato": {"muda_4_ou_5": 8}}, "execucao": {}}
    saida.write_text(json.dumps(velho), encoding="utf-8")
    monkeypatch.setattr(ce, "SAIDA", saida)
    novo = {"o_que_e": "novo", "acima_de_1_por_cento": [], "acima_de_1_por_cento_4_5_ou_v1": [],
            "total": {"exato": {"muda_4_ou_5": 8, "muda_v1": 1}}, "execucao": {"inicio_utc": "x"}}  # fmt: skip
    monkeypatch.setattr(ce, "calcular", lambda **_: novo)
    assert ce.main(["--refaz"]) == 0 and json.loads(saida.read_text(encoding="utf-8")) == novo
    monkeypatch.setattr(ce, "calcular", lambda **_: {**novo, "total": {"exato": {"muda_4_ou_5": 9}}})
    with pytest.raises(SystemExit, match="/total/exato/muda_4_ou_5"):
        ce.main(["--refaz"])
    assert json.loads(saida.read_text(encoding="utf-8")) == novo
    assert ce.contem({"a": [1], "b": 2}, {"b": 2}) == ["/a"] and ce.contem({"a": {"b": 1}}, {"a": 1}) == ["/a"]


def test_fora_do_registro_da_confirmacao_e_do_estudo() -> None:
    from chiocca.base import RAIZ

    registro = json.loads((RAIZ / "docs" / "eua_codigo_congelado.json").read_text(encoding="utf-8"))
    assert "chiocca/eua/contagem_eua_19.py" not in registro["codigo"]
    assert "chiocca/eua/emenda_parcial.py" not in registro["codigo"]
    assert ep.EMENDA == "10-K/A"


def test_o_resultado_guardado_e_do_codigo_versionado() -> None:
    """O JSON guardado em docs/auditoria/ saiu do código versionado (o SHA-256 de cada arquivo, gravado na execução),
    leu os 68 trimestres conferidos pelo manifesto e só tem agregados: o número exato e, ao lado, os limites antigos."""
    from chiocca.base import RAIZ

    d = json.loads(ce.SAIDA.read_text(encoding="utf-8"))
    assert d["execucao"]["codigo_sha256"] == {c: sec.sha256(RAIZ / c) for c in ce.CODIGO}
    assert d["execucao"]["trimestres_conferidos"] == 68 and d["limite_de_roberto"] == ce.LIMITE
    assert d["minimo_do_benford"] == ce.MINIMO_DO_BENFORD
    for a, x in d["por_exercicio"].items():
        assert set(x) == {"avaliadas_v1", "exato", "fracao_das_avaliadas", "fracao_das_avaliadas_v1",
                          "fracao_das_avaliadas_4_5_ou_v1", "antes_do_pre"}, a  # fmt: skip
        assert x["exato"]["avaliada_v1"] == x["antes_do_pre"]["limite_superior"]["avaliada_v1"], a  # sem o pre.txt
    assert not {"cik", "cd_cvm", "adsh", "versao"} & set(json.dumps(d).replace('"', " ").split())
