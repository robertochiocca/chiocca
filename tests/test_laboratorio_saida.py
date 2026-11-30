"""A saída do laboratório: só agregados, sem chave por companhia, sem célula com menos de 5 companhias (acréscimo b
da aprovação de Roberto, 30/11/2026) e só nas pastas do laboratório."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from chiocca.base import RAIZ
from chiocca.laboratorio import saida


def _linhas(por_setor: dict[str, int]) -> pd.DataFrame:
    """Duas empresa-anos por companhia; `por_setor`: quantas companhias em cada setor."""
    linhas, cik = [], 0
    for setor, n in por_setor.items():
        for _ in range(n):
            cik += 1
            for exercicio in (2020, 2021):
                linhas.append({"cik": cik, "setor": setor, "exercicio": exercicio, "quintil": cik % 2 + 1,
                               "sem_conta": cik % 3 == 0})  # fmt: skip
    return pd.DataFrame(linhas)


def test_setor_pequeno_vai_para_outros_e_outros_pequeno_e_suprimido() -> None:
    medidas = {"empresa_anos": len, "sem_conta": lambda g: int(g.sem_conta.sum())}
    t = saida.tabela(_linhas({"28": 6, "35": 3, "73": 1}), ["setor"], medidas, setor="setor")
    assert [c["setor"] for c in t["celulas"]] == ["28"]  # "outros" com 4 companhias é suprimido
    assert (t["celulas_em_outros"], t["celulas_suprimidas"]) == (2, 1)
    assert t["celulas"][0] == {"setor": "28", "companhias": 6, "empresa_anos": 12, "sem_conta": 4}
    t = saida.tabela(_linhas({"28": 6, "35": 3, "73": 2}), ["setor"], medidas, setor="setor")
    assert [(c["setor"], c["companhias"]) for c in t["celulas"]] == [("28", 6), ("outros", 5)]
    assert (t["celulas_em_outros"], t["celulas_suprimidas"]) == (2, 0)
    assert saida.problemas(t) == []


def test_cruzamento_de_setor_e_quintil_suprime_a_celula_pequena() -> None:
    t = saida.tabela(_linhas({"28": 10, "35": 6}), ["setor", "quintil"], {"n": len}, setor="setor")
    assert all(c["companhias"] >= 5 for c in t["celulas"])
    assert [(c["setor"], c["quintil"]) for c in t["celulas"]] == [("28", 1), ("28", 2)]
    assert (t["celulas_em_outros"], t["celulas_suprimidas"]) == (0, 2)  # 35 x 1 e 35 x 2, com 3 cada


def test_problemas_impedem_publicar() -> None:
    boa = {"celulas": [{"setor": "28", "companhias": 5}], "celulas_em_outros": 0, "celulas_suprimidas": 0}
    assert saida.problemas({"tabelas": {"x": boa}}) == []
    assert saida.problemas({"celulas": [{"companhias": 4}], "celulas_em_outros": 0, "celulas_suprimidas": 0})
    assert saida.problemas({"celulas": [{"companhias": True}], "celulas_em_outros": 0, "celulas_suprimidas": 0})
    assert saida.problemas({"celulas": [{"n": 9}], "celulas_em_outros": 0, "celulas_suprimidas": 0})
    assert saida.problemas({"celulas": [{"companhias": 9}]})  # sem as contagens de células
    assert saida.problemas({"x": [{"cik": 1}]}) and saida.problemas({"CD_CVM": 1})
    assert saida.problemas({"celulas": [{"companhias": 9, "versao": 2}], "celulas_em_outros": 0,
                            "celulas_suprimidas": 0})  # fmt: skip


def test_so_grava_nas_pastas_do_laboratorio(tmp_path: Path) -> None:
    ok = {"celulas": [{"companhias": 5}], "celulas_em_outros": 0, "celulas_suprimidas": 0}
    for proibido in ("docs/eua_resultado.json", "docs/carimbos/x.json", "resultados/eua/x.json",
                     "docs/estudo_2_codigo_congelado.json", "docs/laboratorio/../eua_x.json"):  # fmt: skip
        with pytest.raises(SystemExit, match="fora do laboratório"):
            saida.grava(ok, RAIZ / proibido)
        with pytest.raises(SystemExit, match="fora do laboratório"):
            saida.grava_documento("x", RAIZ / proibido)
    with pytest.raises(SystemExit, match="fora do laboratório"):
        saida.grava_intermediario(pd.DataFrame({"a": [1]}), "../eua/x.csv", tmp_path / "lab")
    destino = saida.grava(ok, tmp_path / "r.json", [tmp_path])
    assert destino.exists()
    with pytest.raises(SystemExit, match="já existe"):
        saida.grava(ok, tmp_path / "r.json", [tmp_path])
    with pytest.raises(SystemExit, match="não pode ser publicado"):
        saida.grava({"cik": 1}, tmp_path / "s.json", [tmp_path])
    assert not (tmp_path / "s.json").exists()


def test_o_log_so_mostra_o_que_pode_ser_publicado() -> None:
    assert '"companhias": 5' in saida.mostra({"celulas": [{"companhias": 5}], "celulas_em_outros": 0,
                                               "celulas_suprimidas": 0})  # fmt: skip
    with pytest.raises(SystemExit, match="o log não mostra"):
        saida.mostra({"celulas": [{"companhias": 2}], "celulas_em_outros": 0, "celulas_suprimidas": 0})


def test_grava_bloco_so_nas_propostas_e_entre_as_marcas(tmp_path: Path) -> None:
    doc = tmp_path / "proposta.md"
    doc.write_text("antes\n<!-- i -->\nvelho\n<!-- f -->\ndepois\n", encoding="utf-8")
    saida.grava_bloco("<!-- i -->\nnovo\n<!-- f -->", doc, "<!-- i -->", "<!-- f -->", permitidos=[doc])
    assert doc.read_text(encoding="utf-8") == "antes\n<!-- i -->\nnovo\n<!-- f -->\ndepois\n"
    with pytest.raises(SystemExit, match="só vai para as propostas"):
        saida.grava_bloco("<!-- i -->x<!-- f -->", tmp_path / "outro.md", "<!-- i -->", "<!-- f -->", permitidos=[doc])
    with pytest.raises(SystemExit, match="marcas"):
        saida.grava_bloco("sem marcas", doc, "<!-- i -->", "<!-- f -->", permitidos=[doc])
    assert [x.name for x in saida.PROPOSTAS] == ["laboratorio-eua.md", "us-lab.md"]
