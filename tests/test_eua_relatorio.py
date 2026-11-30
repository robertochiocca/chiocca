"""O gerador do relatório do estudo dos EUA e os critérios das previsões, escritos e testados antes do cálculo único,
só num resultado sintético (o estudo inteiro no exemplo calculado à mão, com 8-K fictícios)."""

from __future__ import annotations

import copy
import json
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import pandas as pd
import pytest

from chiocca.base import RAIZ
from chiocca.eua import estudo, relatorio
from tests.test_v2_docs import numeros


def _sintetico(tmp_path: Path) -> dict[str, Any]:
    ex = json.loads((RAIZ / "data" / "exemplo_eua.json").read_text(encoding="utf-8"))
    e = ex["entradas"]
    sub = pd.DataFrame(e["sub"], columns=e["colunas_sub"])
    num = pd.DataFrame(e["num"], columns=e["colunas_num"])
    pre = pd.DataFrame(e["pre"], columns=e["colunas_pre"])
    t = e["taxa"]
    dias, d = [], date.fromisoformat(t["de"])
    while d <= date.fromisoformat(t["ate"]):
        dias.append((d.isoformat(), t["valor"]))
        d += timedelta(days=1)
    taxa = tmp_path / "taxa.csv"
    taxa.write_text(
        "data,valor\n" + "".join(f"{x},{v}\n" for x, v in sorted(dias + [(x, v) for x, v in t["fora_da_janela"]])),
        "utf-8",
    )
    datas = {"9000008": ["2023-06-01"], "9000010": ["2024-04-30"], "9000003": ["2023-07-01"], "9999999": ["2019-01-01"]}
    vazio = pd.DataFrame(columns=["p_aaer", "gvkey", "min_year", "max_year"])
    lig = pd.DataFrame(columns=["gvkey", "cik", "first_date", "last_date"])
    r, _ = estudo.calcula(estudo.extrai(estudo.do_exercicio(sub), num, pre), datas, vazio, lig, taxa, reamostragens=50)
    r["execucao"] = {"commit": "0" * 40, "codigo_sem_alteracao_local": True, "python": "3.13",
                     "inicio_utc": "2027-01-31T10:00:00+00:00", "fim_utc": "2027-01-31T10:30:00+00:00",
                     "arquivos": {"a": "0" * 64, "b": "1" * 64}}  # fmt: skip
    return json.loads(json.dumps(r))  # como sai do JSON gravado


@pytest.mark.parametrize("lang", ["pt", "en"])
def test_relatorio_do_resultado_sintetico(tmp_path: Path, lang: str) -> None:
    r = _sintetico(tmp_path)
    texto = relatorio.render(r, lang)
    assert "900000" not in texto and "FICTICIA" not in texto  # nenhum CIK, nome ou lista por companhia
    for secao in range(1, 10):
        assert f"\n## {secao}. " in texto
    assert texto.count("**") == 2 * 8  # as oito previsões marcadas
    assert relatorio.COMMIT_DO_CONGELAMENTO in texto and "PR #18" in texto


def test_mesmos_numeros_em_pt_e_en(tmp_path: Path) -> None:
    r = _sintetico(tmp_path)
    assert numeros(relatorio.render(r, "pt"), "pt") == numeros(relatorio.render(r, "en"), "en")


def _base(tmp_path: Path) -> dict[str, Any]:
    return _sintetico(tmp_path)


def test_criterios_das_previsoes(tmp_path: Path) -> None:
    r = _base(tmp_path)

    def marca(x: dict[str, Any]) -> dict[int, bool]:
        return {p["n"]: p["confirmada"] for p in relatorio.previsoes(x)}

    q = copy.deepcopy(r)
    q["por_exercicio"] = {"2011": {"taxa_de_alerta_v1": 0.4449, "taxa_de_alerta_v2": 0.11049},
                          "2012": {"taxa_de_alerta_v1": 0.2450, "taxa_de_alerta_v2": 0.0995}}  # fmt: skip
    assert marca(q)[1] and marca(q)[2]  # 44,49% -> 44; 24,50% -> 25 (meio para cima); 11,049% -> 11,0; 9,95% -> 10,0
    q["por_exercicio"]["2012"] = {"taxa_de_alerta_v1": 0.4550, "taxa_de_alerta_v2": 0.1105}
    assert not marca(q)[1] and not marca(q)[2]  # 45,50% -> 46; 11,05% -> 11,1
    m = q["medidas"]
    m["v1"] |= {"dr": 0.01, "rr": 1.149, "resultado": "associação positiva"}
    m["v2"] |= {"dr": 0.02, "rr": 2.049, "resultado": "associação positiva"}
    assert marca(q)[4] and marca(q)[5]
    m["v1"]["resultado"] = "sem evidência de associação"
    m["v2"]["rr"] = 2.05
    assert not marca(q)[4] and not marca(q)[5]
    m["v2_menos_v1"] |= {"diferenca_dr": 0.01, "limite_inferior_95": 0.0}
    assert not marca(q)[6]  # o limite tem de ficar acima de zero
    m["v2_menos_v1"]["limite_inferior_95"] = 0.0001
    assert marca(q)[6]
    m["v2_menos_regra_boba"]["resultado"] = "o v2 separa melhor que a regra boba"
    assert not marca(q)[7]
    m["v2_menos_regra_boba"]["resultado"] = "sem vencedor declarado"
    assert marca(q)[7]
    q["aaers_2009_2014"] |= {"casos_em_alerta_v1": 15, "casos_em_alerta_v2": 7}  # 60% e 28%
    assert marca(q)[8]
    q["aaers_2009_2014"] |= {"casos_em_alerta_v1": 7, "casos_em_alerta_v2": 2}  # 28% e 8%
    assert not marca(q)[8]
    em, fora = m["v1"]["em_alerta"], m["v1"]["fora_de_alerta"]
    m["empresa_anos"] = 1000
    em["republicacoes"], fora["republicacoes"] = 10, 5  # 1,5%
    assert marca(q)[3]
    fora["republicacoes"] = 4  # 1,4%
    assert not marca(q)[3]


def test_arredondamento_meio_para_cima() -> None:
    assert str(relatorio.arred(2.5, 0)) == "3" and str(relatorio.arred(11.05, 1)) == "11.1"
    assert str(relatorio.arred(1.149, 1)) == "1.1" and str(relatorio.arred(-0.05, 1)) == "-0.1"


# ---- o resultado do cálculo único ----

CARIMBO = RAIZ / "docs" / "carimbos" / "eua-resultado.txt"
RESULTADO = json.loads(relatorio.RESULTADO.read_text(encoding="utf-8")) if relatorio.RESULTADO.exists() else None
# Só pula antes do cálculo único. Com o carimbo do resultado no repositório, o JSON tem de existir: se ele sumir, os
# testes falham em vez de pular (achado EUA-10 da auditoria, aprovado por Roberto).
pede_resultado = pytest.mark.skipif(RESULTADO is None and not CARIMBO.exists(), reason="antes do cálculo único")


@pede_resultado
@pytest.mark.parametrize("lang", ["pt", "en"])
def test_documentos_iguais_a_saida_do_gerador(lang: str) -> None:
    assert RESULTADO is not None
    assert relatorio.DOCS[lang].read_text(encoding="utf-8") == relatorio.render(RESULTADO, lang)


@pede_resultado
def test_resultado_so_com_agregados_e_a_execucao_registrada() -> None:
    from chiocca.eua import sec

    assert RESULTADO is not None
    texto = relatorio.RESULTADO.read_text(encoding="utf-8")
    assert '"cik"' not in texto and '"cd_cvm"' not in texto and '"versao"' not in texto  # nada por companhia
    assert RESULTADO["exercicios"] == [2011, 2024] and set(RESULTADO["por_exercicio"]) == {
        str(a) for a in range(2011, 2025)}  # fmt: skip
    e = RESULTADO["execucao"]
    assert e["codigo_sem_alteracao_local"] is True and e["python"] == "3.13" and len(e["commit"]) == 40
    manifesto = {x["arquivo"]: x for x in sec.le_manifesto()}
    for arquivo, h in e["arquivos"].items():
        if arquivo in manifesto:
            assert manifesto[arquivo]["sha256"] == h, arquivo
            if arquivo.startswith(("fsds/", "edgar/")):  # baixados de novo no dia do cálculo
                assert manifesto[arquivo]["baixado_em_utc"][:10] == e["inicio_utc"][:10], arquivo
    assert e["arquivos"]["data/eua_dff.csv"] == sec.sha256(RAIZ / "data" / "eua_dff.csv")
    assert len([a for a in e["arquivos"] if a.startswith("fsds/")]) == 68 and "edgar/submissions.zip" in e["arquivos"]


COMMIT_DO_RESULTADO = "9be6a9777f6994826f4aaeb38ae1c55e9d0733e8"


@pytest.mark.skipif(not CARIMBO.exists(), reason="antes do carimbo do resultado")
def test_carimbo_do_resultado() -> None:
    """O SHA-256 do JSON do resultado, como está no commit do resultado, carimbado com o OpenTimestamps."""
    import hashlib

    from tests.test_eua_fase0 import CABECALHO_OTS

    linhas = [x.split("  ", 1) for x in CARIMBO.read_text(encoding="utf-8").splitlines() if not x.startswith("#")]
    assert linhas[0][0] == COMMIT_DO_RESULTADO  # o commit que introduz o JSON; a execução rodou no commit anterior
    assert RESULTADO is not None and RESULTADO["execucao"]["commit"] != COMMIT_DO_RESULTADO
    assert {c: h for h, c in linhas[1:]} == {
        "docs/eua_resultado.json": hashlib.sha256(relatorio.RESULTADO.read_bytes()).hexdigest()
    }
    ots = CARIMBO.with_name(CARIMBO.name + ".ots").read_bytes()
    assert ots.startswith(CABECALHO_OTS) and ots[len(CABECALHO_OTS)] == 1 and ots[len(CABECALHO_OTS) + 1] == 0x08
    assert ots[len(CABECALHO_OTS) + 2 : len(CABECALHO_OTS) + 34] == hashlib.sha256(CARIMBO.read_bytes()).digest()
