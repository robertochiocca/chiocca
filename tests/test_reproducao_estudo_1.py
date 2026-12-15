"""A conferência de reprodução do estudo 1 (decisão de Roberto de 15/12/2026): a regra escrita antes de rodar, as
entradas tiradas do `dados-brutos`, a comparação folha a folha e os documentos PT e EN gerados do JSON."""

from __future__ import annotations

import ast
import json
from pathlib import Path
from typing import Any

import pytest

from chiocca import reproducao_estudo_1 as rep
from chiocca.inventario_dados_brutos import manifesto_dados_brutos
from tests.test_v2_docs import PARES, numeros

RAIZ = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def dados() -> dict[str, Any]:
    return rep.le()


@pytest.mark.parametrize("lang", ["pt", "en"])
def test_documentos_sao_os_gerados_do_json(dados: dict[str, Any], lang: str) -> None:
    assert (RAIZ / rep.DOCUMENTOS[lang]).read_text(encoding="utf-8") == rep.documento(dados, lang)


def test_o_par_esta_na_lista_dos_documentos_em_pt_e_en() -> None:
    assert (rep.DOCUMENTOS["pt"], rep.DOCUMENTOS["en"]) in PARES


def test_a_regra_do_json_e_a_que_o_codigo_calcula(dados: dict[str, Any]) -> None:
    """O que foi escrito antes de rodar confere com o registro, os manifestos e o JSON dos números."""
    esperado = rep.regra()
    sem = {k: v for k, v in dados.items() if k != "resultado"}
    assert sem == {k: v for k, v in esperado.items() if k != "resultado"}


def test_o_commit_e_o_da_execucao_registrada() -> None:
    numeros_registrados = json.loads((RAIZ / rep.NUMEROS).read_text(encoding="utf-8"))
    assert numeros_registrados["execucao"]["commit"] == rep.COMMIT
    assert numeros_registrados["execucao"]["codigo_sem_alteracao_local"] is True


def test_as_entradas_sao_so_de_2010_a_2023_e_estao_no_dados_brutos(dados: dict[str, Any]) -> None:
    nomes = rep.nomes_das_entradas()
    assert len(nomes) == 29
    anos = {int(n.rsplit("_", 1)[1].split(".")[0]) for n in nomes if not n.startswith("cad_")}
    assert anos == set(range(2010, 2024))
    caminhos = {r["caminho"]: r["sha256"] for r in manifesto_dados_brutos()}
    for e in dados["entradas"]:
        assert caminhos[e["caminho"]] == e["sha256"]
        assert e["igual_a_07_11"] == (e["sha256"] == e["sha256_07_11"])
    trocas = sorted(e["arquivo"] for e in dados["entradas"] if not e["igual_a_07_11"])
    assert trocas == ["cad_cia_aberta.csv", "dfp_cia_aberta_2022.zip", "dfp_cia_aberta_2023.zip",
                      "fca_cia_aberta_2022.zip", "fca_cia_aberta_2023.zip"]  # fmt: skip


def test_as_52_copias_iguais_somam_as_lidas_e_as_nao_lidas(dados: dict[str, Any]) -> None:
    m = dados["manifesto_07_11"]
    assert m["iguais_guardadas"] == 52
    assert m["iguais_lidas"] + len(m["iguais_nao_lidas"]) == m["iguais_guardadas"]
    assert all(a.startswith(("fre_", "ipe_", "meta_")) for a in m["iguais_nao_lidas"])


def test_o_modulo_nao_usa_nada_do_br_exp_001() -> None:
    arvore = ast.parse((RAIZ / "chiocca" / "reproducao_estudo_1.py").read_text(encoding="utf-8"))
    importados = set()
    for no in ast.walk(arvore):
        if isinstance(no, ast.ImportFrom) and no.module:
            importados.add(no.module)
        elif isinstance(no, ast.Import):
            importados.update(a.name for a in no.names)
    assert not any("laboratorio" in m for m in importados)
    assert "BR-EXP" not in (RAIZ / "chiocca" / "reproducao_estudo_1.py").read_text(encoding="utf-8").replace(
        "BR-EXP-001", ""
    )


# ----------------------------------------------------------------------------------------------------------------------
# Sintéticos


def _linha(caminho: str, sha: str) -> dict[str, str]:
    return {"caminho": caminho, "arquivo": caminho.rsplit("/", 1)[1], "sha256": sha}


def test_entradas_prefere_a_copia_igual_a_de_07_11_e_senao_a_da_troca(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(rep, "nomes_das_entradas", lambda: ["a.zip", "b.zip"])
    db = [_linha("brutos/2026-12-08/a.zip", "1" * 64), _linha("brutos/2026-11-23/a.zip", "2" * 64),
          _linha("brutos/2026-11-23/b.zip", "3" * 64), _linha("brutos/2026-12-08/b.zip", "4" * 64),
          _linha("brutos/2026-11-23/enet/b.zip", "4" * 64)]  # fmt: skip
    e = rep.entradas(db, {"a.zip": "1" * 64, "b.zip": "9" * 64})
    assert [(x["caminho"], x["igual_a_07_11"]) for x in e] == [
        ("brutos/2026-12-08/a.zip", True),
        ("brutos/2026-11-23/b.zip", False),
    ]
    with pytest.raises(SystemExit):
        rep.entradas(db[:1], {"a.zip": "0" * 64})


def test_enet_guardado_e_pendentes() -> None:
    db = [_linha("brutos/2026-11-24/enet/7_con.csv", "b" * 64), _linha("brutos/2026-11-23/enet/7_con.csv", "a" * 64),
          _linha("brutos/2026-11-23/dfp_cia_aberta_2010.zip", "c" * 64)]  # fmt: skip
    g = rep.enet_guardado(db)
    assert list(g) == ["7"] and g["7"]["sha256"] == "a" * 64
    assert rep.pendentes("12 1\n\n34 2\n") == [("12", 1), ("34", 2)]


def test_compara_exige_mesmo_tipo_e_mesmo_valor() -> None:
    reg: dict[str, Any] = {
        "execucao": {"inicio_utc": "x", "fim_utc": "y", "commit": "c"},
        "a": [1, 2.5, True, None, [], "t"],
    }
    assert rep.compara(reg, json.loads(json.dumps(reg)))["diferentes"] == []
    hora = json.loads(json.dumps(reg))
    hora["execucao"]["inicio_utc"] = "outra"
    hora["execucao"]["fim_utc"] = "outra"
    c = rep.compara(reg, hora)
    assert c["diferentes"] == [] and c["excluidas"] == 2 and c["comparadas"] == c["folhas"] - 2
    for troca in (2.5000000000000004, 2, "2.5", None, True):
        novo = json.loads(json.dumps(reg))
        novo["a"][1] = troca
        assert [d["caminho"] for d in rep.compara(reg, novo)["diferentes"]] == [["a", "1"]]
    inteiro = json.loads(json.dumps(reg))
    inteiro["a"][2] = 1  # verdadeiro e 1 não são a mesma folha
    assert rep.compara(reg, inteiro)["diferentes"][0]["caminho"] == ["a", "2"]
    falta = json.loads(json.dumps(reg))
    falta["execucao"].pop("commit")
    falta["b"] = 0
    d = rep.compara(reg, falta)["diferentes"]
    assert {tuple(x["caminho"]) for x in d} == {("execucao", "commit"), ("b",)}
    commit = json.loads(json.dumps(reg))
    commit["execucao"]["commit"] = "outro"
    assert rep.compara(reg, commit)["diferentes"][0]["caminho"] == ["execucao", "commit"]


def test_compara_pega_a_diferenca_no_ultimo_digito() -> None:
    reg = {"x": 0.1 + 0.2}
    assert rep.compara(reg, {"x": 0.3})["diferentes"] == [{"caminho": ["x"], "registrado": 0.1 + 0.2, "regerado": 0.3}]


def _resultado(bate: bool) -> dict[str, Any]:
    dif = [] if bate else [{"caminho": ["taxa", "nf", "2022", "em_alerta"], "registrado": 320, "regerado": 321}]
    enet = [{"num_doc": "1", "versao": 2, "caminho": "c", "sha256": "s"}]
    return {"inicio_utc": "2026-12-15T10:00:00+00:00", "fim_utc": "2026-12-15T10:30:00+00:00",
            "arquivos_registrados_conferidos": 19, "enet": enet,
            "comparacao": {"folhas": 3886, "excluidas": 2, "comparadas": 3884, "iguais": 3884 - len(dif),
                           "diferentes": dif},
            "bate": bate,
            "saida": {"arquivo": rep.SAIDA, "sha256": "f" * 64, "bytes": 1234567, "linhas": 9474,
                      "guardada_em": {"repositorio": "chiocca-dados-privados", "caminho": "estudo-1/x.csv",
                                      "commit": "abc"}}}  # fmt: skip


@pytest.mark.parametrize("bate", [True, False])
def test_o_resultado_entra_no_documento_com_os_mesmos_numeros_em_pt_e_en(dados: dict[str, Any], bate: bool) -> None:
    d = dict(dados, resultado=_resultado(bate))
    pt, en = rep.documento(d, "pt"), rep.documento(d, "en")
    assert numeros(pt, "pt") == numeros(en, "en")
    assert ("Bateu em tudo" in pt) == bate and ("Não bateu" in pt) == (not bate)
    assert ("Everything matched" in en) == bate and ("Did not match" in en) == (not bate)
    assert ("chiocca-dados-privados" in pt.split("## Resultado")[1]) == bate


def _parou() -> dict[str, Any]:
    faltam = [{"num_doc": "5656", "versao": 1}, {"num_doc": "5914", "versao": 2}]
    return {"inicio_utc": "2026-12-15T10:00:00+00:00", "fim_utc": "2026-12-15T10:03:00+00:00",
            "arquivos_registrados_conferidos": 19,
            "parou": {"etapa": "enet", "pedidas": 364, "guardadas": 362, "faltam": faltam}}  # fmt: skip


def test_a_parada_no_enet_entra_no_documento_sem_numero_comparado(dados: dict[str, Any]) -> None:
    d = dict(dados, resultado=_parou())
    pt, en = rep.documento(d, "pt"), rep.documento(d, "en")
    assert numeros(pt, "pt") == numeros(en, "en")
    rpt, ren = pt.split("## Resultado")[1], en.split("## Result")[1]
    assert "Parou antes dos sinais" in rpt and "364 versões do ENET; 362" in rpt and "2 não estavam" in rpt
    assert "Stopped before the signals" in ren and "364 ENET versions; 362" in ren and "2 were not" in ren
    for texto in (rpt, ren):
        assert "chiocca-dados-privados" not in texto and "Bateu" not in texto and "matched" not in texto


def test_rodar_recusa_pasta_com_arquivos_e_resultado_ja_registrado(tmp_path: Path, dados: dict[str, Any]) -> None:
    raiz = tmp_path / "raiz"
    (raiz / "docs" / "auditoria").mkdir(parents=True)
    for resultado in (_resultado(True), _parou()):
        rep.grava(dict(dados, resultado=resultado), raiz)
        with pytest.raises(SystemExit, match="roda uma vez"):
            rep.rodar(tmp_path / "pasta", raiz)
    rep.grava(dict(dados, resultado=None), raiz)
    (tmp_path / "cheia").mkdir()
    (tmp_path / "cheia" / "x").write_text("x")
    with pytest.raises(SystemExit, match="não está vazia"):
        rep.rodar(tmp_path / "cheia", raiz)
