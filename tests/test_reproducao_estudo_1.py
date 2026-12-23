"""A conferência de reprodução do estudo 1 (decisão de Roberto de 15/12/2026): a regra escrita antes de rodar, as
entradas tiradas do `dados-brutos`, a comparação folha a folha e os documentos PT e EN gerados do JSON."""

from __future__ import annotations

import ast
import csv
import hashlib
import io
import json
import re
from pathlib import Path
from typing import Any

import pytest

from chiocca import reproducao_estudo_1 as rep
from chiocca.enet_guardado import le_csv
from chiocca.inventario_dados_brutos import manifesto_dados_brutos
from tests.test_v2_docs import PARES, numeros

RAIZ = Path(__file__).resolve().parents[1]


# O que entrou no JSON depois da primeira execução: a emenda, as versões sem nomes e as três correções do gabarito.
CORRECOES = ("emenda", "sem_nomes", "gabarito", "gabarito_trocas", "gabarito_citacoes")


@pytest.fixture(scope="module")
def dados() -> dict[str, Any]:
    return rep.le()


@pytest.fixture(scope="module")
def primeira(dados: dict[str, Any]) -> dict[str, Any]:
    """O JSON sem a emenda, as versões sem nomes nem a correção do gabarito (BR-19): a regra e o resultado da primeira
    execução."""
    return {k: v for k, v in dados.items() if k not in CORRECOES}


@pytest.mark.parametrize("lang", ["pt", "en"])
def test_documentos_sao_os_gerados_do_json(dados: dict[str, Any], lang: str) -> None:
    assert (RAIZ / rep.DOCUMENTOS[lang]).read_text(encoding="utf-8") == rep.documento(dados, lang)


def test_o_par_esta_na_lista_dos_documentos_em_pt_e_en() -> None:
    assert (rep.DOCUMENTOS["pt"], rep.DOCUMENTOS["en"]) in PARES


def test_a_regra_do_json_e_a_que_o_codigo_calcula(dados: dict[str, Any]) -> None:
    """O que foi escrito antes de rodar confere com o registro, os manifestos e o JSON dos números."""
    esperado = rep.regra()
    sem = {k: v for k, v in dados.items() if k not in ("resultado", *CORRECOES)}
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
def test_o_resultado_entra_no_documento_com_os_mesmos_numeros_em_pt_e_en(primeira: dict[str, Any], bate: bool) -> None:
    d = dict(primeira, resultado=_resultado(bate))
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


def test_a_parada_no_enet_entra_no_documento_sem_numero_comparado(primeira: dict[str, Any]) -> None:
    d = dict(primeira, resultado=_parou())
    pt, en = rep.documento(d, "pt"), rep.documento(d, "en")
    assert numeros(pt, "pt") == numeros(en, "en")
    rpt, ren = pt.split("## Resultado")[1], en.split("## Result")[1]
    assert "Parou antes dos sinais" in rpt and "364 versões do ENET; 362" in rpt and "2 não estavam" in rpt
    assert "Stopped before the signals" in ren and "364 ENET versions; 362" in ren and "2 were not" in ren
    for texto in (rpt, ren):
        assert "chiocca-dados-privados" not in texto and "Bateu" not in texto and "matched" not in texto


def test_rodar_recusa_pasta_com_arquivos_e_resultado_ja_registrado(tmp_path: Path, primeira: dict[str, Any]) -> None:
    raiz = tmp_path / "raiz"
    (raiz / "docs" / "auditoria").mkdir(parents=True)
    for resultado in (_resultado(True), _parou()):
        rep.grava(dict(primeira, resultado=resultado), raiz)
        with pytest.raises(SystemExit, match="roda uma vez"):
            rep.rodar(tmp_path / "pasta", raiz)
    rep.grava(dict(primeira, resultado=None), raiz)
    (tmp_path / "cheia").mkdir()
    (tmp_path / "cheia" / "x").write_text("x")
    with pytest.raises(SystemExit, match="não está vazia"):
        rep.rodar(tmp_path / "cheia", raiz)


# ----------------------------------------------------------------------------------------------------------------------
# A emenda de 15/12/2026, depois da parada no ENET


def _emenda(resultado: dict[str, Any] | None = None) -> dict[str, Any]:
    return {"decisao": "2026-12-15", "palavras": rep.PALAVRAS_DA_EMENDA, "manifesto_do_enet": rep.MANIFESTO_DO_ENET,
            "enet_por_data": {"2026-11-23": 1, "2026-12-15": 1},
            "enet": [{"num_doc": "1", "caminho": "brutos/2026-11-23/enet/1_con.csv", "sha256": "a" * 64},
                     {"num_doc": "5656", "caminho": "brutos/2026-12-15/enet/5656_con.csv", "sha256": "b" * 64}],
            "resultado": resultado}  # fmt: skip


def test_a_emenda_e_a_que_o_codigo_calcula(dados: dict[str, Any]) -> None:
    """A emenda foi escrita antes da segunda execução e confere com o dados-brutos e com a parada da primeira."""
    sem = {k: v for k, v in dados["emenda"].items() if k != "resultado"}
    assert sem == {k: v for k, v in rep.regra_da_emenda(dados).items() if k != "resultado"}


def test_as_versoes_do_enet_da_emenda_sao_as_154_de_novembro_e_as_210_de_15_12(dados: dict[str, Any]) -> None:
    em, parou = dados["emenda"], dados["resultado"]["parou"]
    assert em["enet_por_data"] == {"2026-11-23": 117, "2026-11-24": 37, "2026-12-15": 210}
    assert len(em["enet"]) == parou["pedidas"] == 364 and parou["guardadas"] == 154
    caminhos = {r["caminho"]: r["sha256"] for r in manifesto_dados_brutos()}
    for e in em["enet"]:
        assert caminhos[e["caminho"]] == e["sha256"] and e["caminho"].endswith(f"/enet/{e['num_doc']}_con.csv")
    novas = {e["num_doc"]: e for e in em["enet"] if e["caminho"].startswith("brutos/2026-12-15/")}
    assert set(novas) == {f["num_doc"] for f in parou["faltam"]}
    # Cada uma das 210 está no manifesto do ENET, com a versão que faltou e o mesmo SHA-256, baixada em 15/12/2026.
    manifesto = {r["num_doc"]: r for r in le_csv(RAIZ / rep.MANIFESTO_DO_ENET) if r["conteudo"] == "tabela"}
    for f in parou["faltam"]:
        r = manifesto[f["num_doc"]]
        assert int(r["versao"]) == f["versao"] and r["sha256"] == novas[f["num_doc"]]["sha256"]
        assert r["caminho"] == novas[f["num_doc"]]["caminho"] and r["baixado_em_utc"].startswith("2026-12-15")


@pytest.mark.parametrize("lang", ["pt", "en"])
def test_as_palavras_de_roberto_estao_no_documento(dados: dict[str, Any], lang: str) -> None:
    texto = (RAIZ / rep.DOCUMENTOS[lang]).read_text(encoding="utf-8")
    for frase in rep.PALAVRAS_DA_EMENDA[lang]:
        assert f"> - {frase}\n" in texto
    assert dados["emenda"]["palavras"] == rep.PALAVRAS_DA_EMENDA


def test_enet_da_emenda_pega_novembro_e_as_que_faltaram_de_15_12() -> None:
    db = [_linha("brutos/2026-11-23/enet/7_con.csv", "a" * 64), _linha("brutos/2026-11-24/enet/8_con.csv", "b" * 64),
          _linha("brutos/2026-12-15/enet/9_con.csv", "c" * 64), _linha("brutos/2026-12-15/enet/10_con.csv", "d" * 64),
          _linha("brutos/2026-12-16/enet/11_con.csv", "e" * 64)]  # fmt: skip
    enet = rep.enet_da_emenda(db, [{"num_doc": "9", "versao": 1}])
    assert [e["num_doc"] for e in enet] == ["7", "8", "9"]
    with pytest.raises(SystemExit, match="não estão guardadas"):
        rep.enet_da_emenda(db, [{"num_doc": "11", "versao": 1}])


@pytest.mark.parametrize("bate", [True, False])
def test_o_resultado_da_emenda_entra_no_documento_depois_do_da_primeira(primeira: dict[str, Any], bate: bool) -> None:
    d = dict(primeira, resultado=_parou(), emenda=_emenda(_resultado(bate)))
    pt, en = rep.documento(d, "pt"), rep.documento(d, "en")
    assert numeros(pt, "pt") == numeros(en, "en")
    rpt, ept = pt.split("## Resultado da segunda execução")
    ren, een = en.split("## Result of the second run")
    assert "Parou antes dos sinais" in rpt and "Bateu" not in rpt and "Não bateu" not in rpt
    assert "Stopped before the signals" in ren and "matched" not in ren
    assert ("Bateu em tudo" in ept) == bate and ("Não bateu" in ept) == (not bate)
    assert ("Everything matched" in een) == bate and ("Did not match" in een) == (not bate)
    assert "## Emenda de 15/12/2026" in rpt and "## Amendment of 2026-12-15" in ren
    sem_resultado = rep.documento(dict(primeira, resultado=_parou(), emenda=_emenda()), "pt")
    assert sem_resultado.endswith("## Resultado da segunda execução\n\nAinda não rodou.\n")


def test_rodar_depois_da_parada_so_com_a_emenda_e_uma_vez(tmp_path: Path, primeira: dict[str, Any]) -> None:
    assert rep.vaga(dict(primeira, resultado=None)) == "primeira"
    assert rep.vaga(dict(primeira, resultado=_parou(), emenda=_emenda())) == "emenda"
    raiz = tmp_path / "raiz"
    (raiz / "docs" / "auditoria").mkdir(parents=True)
    for d in (dict(primeira, resultado=_parou()), dict(primeira, resultado=_resultado(True), emenda=_emenda()),
              dict(primeira, resultado=_parou(), emenda=_emenda(_resultado(False))),
              dict(primeira, resultado=_parou(), emenda=_emenda(_parou()))):  # fmt: skip
        rep.grava(d, raiz)
        with pytest.raises(SystemExit, match="roda uma vez por regra"):
            rep.rodar(tmp_path / "pasta", raiz)
    assert not (tmp_path / "pasta").exists()


def test_a_emenda_so_vale_depois_da_parada_e_e_escrita_uma_vez(tmp_path: Path, primeira: dict[str, Any]) -> None:
    with pytest.raises(SystemExit, match="só vale depois da parada"):
        rep.regra_da_emenda(dict(primeira, resultado=_resultado(True)))
    raiz = tmp_path / "raiz"
    (raiz / "docs" / "auditoria").mkdir(parents=True)
    rep.grava(dict(primeira, resultado=_parou(), emenda=_emenda()), raiz)
    with pytest.raises(SystemExit, match="já está escrita"):
        rep.escreve_emenda(raiz)


def test_a_correcao_do_gabarito_so_mudou_as_notas_da_linha_3(dados: dict[str, Any]) -> None:
    """A exceção decidida por Roberto (item 5 da resposta ao relatório de 21/12/2026, à noite; BR-19): só `notas` e
    `notas_en` da linha 3, com o SHA-256 antes e depois no JSON e a checagem com o gabarito corrigido gravada. O
    depois é o gabarito do merge do PR 25; a segunda correção (abaixo) parte dele."""
    antes, depois = rep.gabarito_do_commit(), rep.gabarito_da_primeira_correcao(RAIZ, rep.GABARITO)
    assert rep.colunas_mudadas(antes, depois) == rep.NOTAS_DO_GABARITO
    g = dados["gabarito"]
    assert g["sha256_antes"] == hashlib.sha256(antes).hexdigest()
    assert g["sha256_depois"] == hashlib.sha256(depois).hexdigest() == g["sha256_lido"]
    assert g["bate"] and g["saida_igual"] and not g["comparacao"]["diferentes"]
    assert g["comparacao"]["comparadas"] == g["comparacao"]["iguais"] == dados["sem_nomes"]["comparacao"]["comparadas"]
    assert g["saida_sha256"] == dados["emenda"]["resultado"]["saida"]["sha256"]
    assert g["entradas_sem_nomes"] == len(dados["entradas"])
    linha = list(csv.DictReader(io.StringIO(depois.decode("utf-8"))))[1]  # a linha 3 do arquivo
    assert linha["caso_id"] == "irb"
    assert "dois ex-diretores foram absolvidos" in linha["notas"]
    assert "two former officers were acquitted" in linha["notas_en"]


def test_nenhum_codigo_le_as_notas_do_gabarito() -> None:
    """A exceção do item 5 vale porque nenhum código lê as colunas de notas do gabarito (o site e a API também não)."""
    leitores = [p for p in (RAIZ / "chiocca").rglob("*.py") if "gabarito_casos" in p.read_text(encoding="utf-8")]
    assert len(leitores) >= 5
    padrao = re.compile(
        r"""\[["']notas(_en)?["']\]|\.get\(["']notas(_en)?["']|\b(caso|linha|row|r|g|x|c)\.notas(_en)?\b"""
    )
    assert [p.name for p in leitores if padrao.search(p.read_text(encoding="utf-8"))] == []
    codigo = [p for p in (RAIZ / "chiocca").rglob("*.py") if p.name != "reproducao_estudo_1.py"]
    codigo += [p for d in ("web/app", "web/lib", "web/components") for p in (RAIZ / d).rglob("*") if p.is_file()]
    assert [p.name for p in codigo if "notas_en" in p.read_text(encoding="utf-8", errors="ignore")] == []


CITACAO = "endereço só no README do repositório privado, porque traz nome de pessoa"


def test_a_segunda_correcao_so_mudou_os_campos_das_trocas(dados: dict[str, Any]) -> None:
    """A exceção decidida por Roberto (item 1 da resposta ao relatório de 22/12/2026, à tarde; BR-19): desde a primeira
    correção, só os endereços com o nome de quem assina e o nome de um diretor nas notas, nos dois arquivos, com o
    SHA-256 antes e depois no JSON e a checagem com o gabarito do ramo gravada (as 3.884 folhas e a mesma saída). O
    depois é o gabarito do commit da segunda correção; a terceira (abaixo) parte dele."""
    g = dados["gabarito_trocas"]
    assert set(g["arquivos"]) == set(rep.TROCAS_DO_GABARITO) == {rep.GABARITO, rep.GABARITO_CANDIDATOS}
    for arquivo, esperadas in rep.TROCAS_DO_GABARITO.items():
        antes = rep.gabarito_da_primeira_correcao(RAIZ, arquivo)
        depois = rep.gabarito_da_segunda_correcao(RAIZ, arquivo)
        assert rep.colunas_mudadas(antes, depois) == esperadas
        a = g["arquivos"][arquivo]
        assert a["sha256_antes"] == hashlib.sha256(antes).hexdigest()
        assert a["sha256_depois"] == hashlib.sha256(depois).hexdigest()
        assert [tuple(x) for x in a["campos"]] == esperadas
        linhas = list(csv.reader(io.StringIO(depois.decode("utf-8"))))
        cab = linhas[0]
        for linha, coluna in esperadas:
            valor = linhas[linha - 1][cab.index(coluna)]
            if coluna.startswith("fonte_"):
                assert not valor.startswith("http") and valor.startswith("PAS CVM ") and CITACAO in valor
            else:
                frase = {"notas": "acompanhado por um diretor;", "notas_en": "joined by a commissioner;"}[coluna]
                assert linhas[linha - 1][0] == "recrusul" and frase in valor
    assert g["arquivos"][rep.GABARITO]["sha256_antes"] == dados["gabarito"]["sha256_depois"]
    assert g["lido_pelo_estudo_1"] == rep.GABARITO
    assert g["sha256_lido"] == g["arquivos"][rep.GABARITO]["sha256_depois"]
    assert g["bate"] and g["saida_igual"] and not g["comparacao"]["diferentes"]
    assert g["comparacao"]["comparadas"] == g["comparacao"]["iguais"] == dados["sem_nomes"]["comparacao"]["comparadas"]
    assert g["saida_sha256"] == dados["emenda"]["resultado"]["saida"]["sha256"]
    assert g["entradas_sem_nomes"] == len(dados["entradas"])
    # desde o commit da execução, só as três correções (os campos da terceira são campos da segunda)
    juntas = sorted(
        {*rep.NOTAS_DO_GABARITO, *rep.TROCAS_DO_GABARITO[rep.GABARITO], *rep.CITACOES_DO_GABARITO[rep.GABARITO]}
    )
    assert set(rep.CITACOES_DO_GABARITO[rep.GABARITO]) <= set(rep.TROCAS_DO_GABARITO[rep.GABARITO])
    assert rep.colunas_mudadas(rep.gabarito_do_commit(), (RAIZ / rep.GABARITO).read_bytes()) == juntas


def test_a_terceira_correcao_so_mudou_a_citacao_publica(dados: dict[str, Any]) -> None:
    """A exceção decidida por Roberto (item 2 da resposta ao relatório de 22/12/2026, à noite; BR-19): desde a segunda
    correção, só a fonte principal dos dois casos cuja fonte o site mostra como citação, nos dois arquivos, que passou
    a trazer só o processo pelo número e a data, sem a nota interna; com o SHA-256 antes e depois no JSON e a checagem
    com o gabarito do ramo gravada (as 3.884 folhas e a mesma saída)."""
    g = dados["gabarito_citacoes"]
    assert set(g["arquivos"]) == set(rep.CITACOES_DO_GABARITO) == {rep.GABARITO, rep.GABARITO_CANDIDATOS}
    for arquivo, esperadas in rep.CITACOES_DO_GABARITO.items():
        antes, depois = rep.gabarito_da_segunda_correcao(RAIZ, arquivo), (RAIZ / arquivo).read_bytes()
        assert rep.colunas_mudadas(antes, depois) == esperadas
        a = g["arquivos"][arquivo]
        assert a["sha256_antes"] == hashlib.sha256(antes).hexdigest() == dados["gabarito_trocas"]["arquivos"][arquivo][
            "sha256_depois"]  # fmt: skip
        assert a["sha256_depois"] == hashlib.sha256(depois).hexdigest()
        assert [tuple(x) for x in a["campos"]] == esperadas
        velhas, novas = (list(csv.reader(io.StringIO(b.decode("utf-8")))) for b in (antes, depois))
        cab = novas[0]
        for linha, coluna in esperadas:
            velho, novo = velhas[linha - 1][cab.index(coluna)], novas[linha - 1][cab.index(coluna)]
            assert novas[linha - 1][0] in ("fibam", "jb_duarte")
            assert CITACAO in velho and CITACAO not in novo
            assert re.fullmatch(r"PAS CVM .+, julgado em \d{2}/\d{2}/\d{4}", novo), novo
            assert novo.split(",")[0].split(" (")[0] == velho.split(" (")[0]  # o mesmo processo
            data = re.search(r"julgado em (\d{2}/\d{2}/\d{4})", velho)
            assert data is not None and novo[-10:] == data.group(1)  # a mesma data
        for i, linha_ in enumerate(novas):  # as fontes secundárias ficaram como estavam
            assert linha_[cab.index("fonte_secundaria_url")] == velhas[i][cab.index("fonte_secundaria_url")]
    assert g["lido_pelo_estudo_1"] == rep.GABARITO
    assert g["sha256_lido"] == g["arquivos"][rep.GABARITO]["sha256_depois"]
    assert g["bate"] and g["saida_igual"] and not g["comparacao"]["diferentes"]
    assert g["comparacao"]["comparadas"] == g["comparacao"]["iguais"] == dados["sem_nomes"]["comparacao"]["comparadas"]
    assert g["saida_sha256"] == dados["emenda"]["resultado"]["saida"]["sha256"]
    assert g["entradas_sem_nomes"] == len(dados["entradas"])


def test_quem_le_as_colunas_trocadas_do_gabarito() -> None:
    """O que o documento da segunda correção diz: `fonte_principal_url` só é lida pela demonstração (e pelo servidor do
    teste de tela, só na linha `americanas`, que não mudou); `fonte_secundaria_url` não é lida por nenhum código."""
    codigo = [p for p in (RAIZ / "chiocca").rglob("*.py") if p.name != "reproducao_estudo_1.py"]
    codigo += [p for p in (RAIZ / "scripts").rglob("*") if p.is_file() and p.suffix in (".py", ".sh")]
    web = [
        p for d in ("web/app", "web/lib", "web/components", "web/tests") for p in (RAIZ / d).rglob("*") if p.is_file()
    ]

    def leem(coluna: str, arquivos: list[Path]) -> list[str]:
        return sorted(
            str(p.relative_to(RAIZ)) for p in arquivos if coluna in p.read_text(encoding="utf-8", errors="ignore")
        )

    assert leem("fonte_principal_url", codigo) == ["chiocca/v2/demonstracao.py"]
    assert leem("fonte_secundaria_url", codigo) == []
    assert leem("fonte_principal_url", web) == ["web/tests/tela/servidor.mjs"]
    assert leem("fonte_secundaria_url", web) == []
    assert 'caso_id === "americanas"' in (RAIZ / "web/tests/tela/servidor.mjs").read_text(encoding="utf-8")
    trocadas = {linha for linha, coluna in rep.TROCAS_DO_GABARITO[rep.GABARITO]}
    linhas = list(csv.DictReader(io.StringIO((RAIZ / rep.GABARITO).read_text(encoding="utf-8"))))
    americanas = [i + 2 for i, x in enumerate(linhas) if x["caso_id"] == "americanas"]
    assert len(americanas) == 1 and americanas[0] not in trocadas


@pytest.mark.parametrize("lang", ["pt", "en"])
def test_o_br19_e_os_documentos_registram_a_correcao_do_gabarito(dados: dict[str, Any], lang: str) -> None:
    g = dados["gabarito"]
    registro = {"pt": "docs/auditoria/registro-de-achados.md", "en": "docs/en/audit/findings-register.md"}[lang]
    texto = (RAIZ / registro).read_text(encoding="utf-8")
    i = texto.index("### BR-19 ·")
    bloco = texto[i : texto.index("\n## ", i)]
    doc = (RAIZ / rep.DOCUMENTOS[lang]).read_text(encoding="utf-8")
    for f in (g["sha256_antes"], g["sha256_depois"]):
        assert f in bloco and f in doc, f
    assert rep.GAB[lang]["titulo"] in doc
    for a in dados["gabarito_trocas"]["arquivos"].values():  # a segunda correção (22/12/2026, à tarde)
        for f in (a["sha256_antes"], a["sha256_depois"]):
            assert f in bloco and f in doc, f
    assert rep.TROCAS[lang]["titulo"] in doc
    for a in dados["gabarito_citacoes"]["arquivos"].values():  # a terceira (resposta ao relatório de 22/12, à noite)
        for f in (a["sha256_antes"], a["sha256_depois"]):
            assert f in bloco and f in doc, f
    assert rep.CITACOES[lang]["titulo"] in doc
    assert CITACAO in bloco  # a nota interna fica nos documentos do BR-19
    reconhecimento = {"pt": "docs/reconhecimento.md", "en": "docs/en/reconnaissance.md"}[lang]
    cargo = {
        "pt": "O então vice-presidente executivo, financeiro e de relações com investidores é absolvido",
        "en": "The then executive vice president for finance and investor relations is acquitted",
    }[lang]
    assert cargo in (RAIZ / reconhecimento).read_text(encoding="utf-8")
    papel = {
        "pt": "vice-presidente executivo, financeiro e de relações com investidores",
        "en": "executive vice president for finance and investor relations",
    }[lang]
    assert papel in cargo and papel in bloco
