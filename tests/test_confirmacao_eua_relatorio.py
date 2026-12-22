"""O relatório da confirmação dos EUA em PT e EN, gerado do JSON da análise (rascunho do pré-registro, seção 9.2,
item 5): cada número sai do JSON, nas convenções de cada língua; as duas línguas têm os mesmos números, na mesma
ordem; só agregados; "menos de 5" vira "fewer than 5"; alerta, não acusação. Só dados sintéticos."""

from __future__ import annotations

import copy
import json
import math
import re
from functools import cache
from pathlib import Path
from typing import Any

import pandas as pd
import pytest

from chiocca.confirmacao_eua import analises, calculo, decisao, relatorio, reserva
from chiocca.eua import emenda_parcial, estudo
from tests import fixtures_confirmacao_eua
from tests.test_confirmacao_eua_calculo import FINAL, INTER, POUCAS, _no_intervalo, _tabela

PLAN = 700
REFERENCIA = {"fornecedores": 0.9, "ativo_total": 0.95, "receita_liquida": 0.8}


def _emendas() -> Any:
    """Uma contagem da emenda parcial feita à mão (EUA-19): em 2018, sete empresa-anos com a 10-K/A como versão usada,
    cinco sem a receita do original (da (4) para avaliada); em 2020, uma com o 10-K original depois do corte (da (5)
    para sem versão) e uma sem os fornecedores (avaliada pelas duas)."""
    sem_receita = ("2018", estudo.FORA_SEM_RECEITA, emenda_parcial.AVALIADA_V1, True, ("receita_liquida",))
    linhas = [sem_receita] * 5 + [("2018", emenda_parcial.AVALIADA_V1, emenda_parcial.AVALIADA_V1, True, ())] * 2
    linhas += [("2020", emenda_parcial.EXCLUSAO_5, estudo.FORA_SEM_VERSAO, False, ())]
    linhas += [("2020", emenda_parcial.AVALIADA_V1, emenda_parcial.AVALIADA_V1, True, ("fornecedores",))]
    return pd.DataFrame(
        [{"cd_cvm": f"e{i}", "dt_refer": f"{x[0]}-12-31", "exercicio": int(x[0]), "situacao_usada": x[1],
          "situacao_original": x[2], "original_no_corte": x[3], "faltam": x[4]} for i, x in enumerate(linhas)],
        columns=emenda_parcial.COLUNAS,
    )  # fmt: skip


@cache
def _analises() -> dict[str, Any]:
    """A intermediária, a final, a final depois de a intermediária parar e uma leitura anual, todas do ensaio, num
    painel sintético (o mesmo do teste do cálculo)."""
    s, detalhe, datas = _tabela(range(2018, 2023), n=200)
    r1 = calculo.analisa(INTER, _no_intervalo(s, INTER), detalhe, lambda: datas, planejadas=PLAN, reamostragens=POUCAS)
    inter = decisao.Intermediaria.de_json(r1["decisao"]["fronteira"])
    opcoes: dict[str, Any] = {"planejadas": PLAN, "intermediaria": inter, "reamostragens": POUCAS}
    ultimas = {"1000": "2030-01-01"}
    r2 = calculo.analisa(
        FINAL,
        s,
        detalhe,
        lambda: datas,
        le_ultimas=lambda: ultimas,
        referencia_cobertura=REFERENCIA,
        emendas=_emendas(),
        **opcoes,
    )
    r3 = calculo.analisa(FINAL, s, detalhe, lambda: datas, parou=True, **opcoes)
    leitura = analises.ENSAIO["ensaio_leitura_2019"]
    r4 = calculo.analisa(leitura, _no_intervalo(s, leitura), detalhe, lambda: datas, reamostragens=POUCAS)
    ids = set(s.cd_cvm) | set(s.cik) | set(s.versao)
    return {
        "inter": r1,
        "final": r2,
        "parou": r3,
        "leitura": r4,
        "ids": ids,
        "s": s,
        "detalhe": detalhe,
        "datas": datas,
    }


def _r(nome: str) -> dict[str, Any]:
    """Pela ida e volta do JSON, como o relatório lê."""
    return json.loads(json.dumps(_analises()[nome], allow_nan=False))


def _inter(planejadas: int) -> dict[str, Any]:
    """A intermediária do ensaio com outras planejadas (outra fração de informação)."""
    a = _analises()
    s = _no_intervalo(a["s"], INTER)
    r = calculo.analisa(INTER, s, a["detalhe"], lambda: a["datas"], planejadas=planejadas, reamostragens=POUCAS)
    return json.loads(json.dumps(r, allow_nan=False))


def _docs(r: dict[str, Any], desvios: list[dict[str, Any]] | None = None) -> dict[str, str]:
    return {lang: relatorio.documento(r, lang, desvios or []) for lang in relatorio.LINGUAS}


def _numeros(texto: str, lang: str) -> list[str]:
    """Os números de um texto na forma canônica (sem separador de milhar, ponto decimal). O item 4.02 do 8-K é um nome,
    não um número."""
    out = []
    for x in re.findall(r"\d[\d.,]*", texto.replace("4.02", "")):
        x = x.rstrip(".,")
        out.append(x.replace(".", "").replace(",", ".") if lang == "pt" else x.replace(",", ""))
    return out


# ---- os números ----


def test_numeros_nas_convencoes_de_cada_lingua() -> None:
    assert relatorio.numero(12084, 0, "pt") == "12.084" and relatorio.numero(12084, 0, "en") == "12,084"
    assert relatorio.numero(1.0784, 2, "pt") == "1,08" and relatorio.numero(1.0784, 2, "en") == "1.08"
    assert relatorio.numero(-1234.56, 1, "pt") == "-1.234,6" and relatorio.numero(-1234.56, 1, "en") == "-1,234.6"
    assert relatorio.numero(None, 3, "pt") == relatorio.numero(None, 3, "en") == "—"
    assert relatorio.contagem("menos de 5", "pt") == "menos de 5"
    assert relatorio.contagem("menos de 5", "en") == "fewer than 5"
    assert relatorio.contagem(5, "pt") == "5" and relatorio.contagem(13003, "en") == "13,003"
    assert relatorio.pontos(0.15468, "pt") == "15,47 p.p." and relatorio.pontos(0.15468, "en") == "15.47 pp"
    assert relatorio.porcento(0.225, "pt") == "22,5%" and relatorio.porcento(0.225, "en") == "22.5%"
    with pytest.raises(ValueError, match="língua"):
        relatorio.documento(_r("inter"), "es")


def test_os_numeros_saem_do_json() -> None:
    for nome in ("inter", "final"):
        r = _r(nome)
        docs = _docs(r)
        for lang, doc in docs.items():
            p = r["principal"]
            for esperado in (
                relatorio.contagem(r["observadas"], lang),
                relatorio.pontos(p["dr"], lang),
                relatorio.pontos(p["erro"], lang),
                relatorio.numero(p["z"], 3, lang),
                relatorio.numero(r["decisao"]["principal"]["z_corrigida"], 3, lang),
                relatorio.numero(r["decisao"]["principal"]["fronteira"], 3, lang),
                relatorio.numero(r["fracao"]["observada"], 3, lang),
                relatorio.numero(r["fracao"]["esperada"], 3, lang),
                relatorio.porcento(r["leitura_anual"]["taxa_de_alerta_v1"], lang),
            ):
                assert esperado in doc, (nome, lang, esperado)
            for ano, v in r["limitacoes"].items():
                linha = f"| {ano} | " + " | ".join(relatorio.contagem(v[c], lang) for c in relatorio.LIMITACOES) + " |"
                assert linha in doc
            jk = r["descricoes"]["jackknife_por_exercicio"]  # o jackknife por exercício, só descrição
            assert len(jk) == len(r["exercicios"]) and relatorio.T[lang]["jackknife"] in doc
            for tirado, dr in jk.items():
                assert f"| {tirado.removeprefix('sem_')} | {relatorio.pontos(dr, lang)} |" in doc
            for nome in ("roa", "crescimento_das_vendas"):  # ao lado dos decis do Z'', só descrição
                m = r["descricoes"][f"v1_nos_decis_de_{nome}"]
                assert relatorio.T[lang][nome] in doc and m["erro"] is None and m["z"] is None
            t = relatorio.T[lang]  # cada parte do v1 sozinha (decisão de Roberto de 14/12/2026), só descrição
            partes = doc[doc.index(t["partes_do_v1"]) :]
            assert t["partes_do_v1_nota"] in partes and list(r["descricoes"]["partes_do_v1"]) == [
                "mscore",
                "dpo",
                "juro",
            ]
            for parte, m in r["descricoes"]["partes_do_v1"].items():
                tabela = partes[partes.index(t[f"parte_{parte}"]) :]
                tabela = tabela[: tabela.index("\n#", 1)]
                assert f"| {t['empresa_anos']} | {relatorio.contagem(m['empresa_anos'], lang)} |" in tabela
                assert f"| {t['dr']} | {relatorio.pontos(m['dr'], lang)} |" in tabela and m["z"] is None
    assert relatorio.T["pt"]["jackknife"] not in relatorio.documento(_r("leitura"), "pt")
    assert relatorio.T["pt"]["roa"] not in relatorio.documento(_r("leitura"), "pt")
    assert relatorio.T["pt"]["partes_do_v1"] not in relatorio.documento(_r("leitura"), "pt")
    r = _r("final")
    s = r["decisao"]["secundarias"]
    for lang, doc in _docs(r).items():
        assert relatorio.numero(s["C1"]["p"], 4, lang) in doc and relatorio.numero(s["R2a"]["p"], 4, lang) in doc
        assert relatorio.numero(r["decisao"]["t1_linha"], 3, lang) in doc
    # um número trocado no JSON muda o relatório: nada é recalculado nem escrito à mão
    trocado = copy.deepcopy(r)
    trocado["principal"]["dr"] = 0.123456
    assert "12,35 p.p." in relatorio.documento(trocado, "pt") and "12,35 p.p." not in relatorio.documento(r, "pt")
    assert "12.35 pp" in relatorio.documento(trocado, "en")


def test_a_emenda_parcial_no_relatorio() -> None:
    """A contagem da emenda parcial (EUA-19) vem do JSON, por exercício e no total, com as contas que faltam em alguma
    empresa-ano; sem a contagem no JSON (as saídas guardadas do ensaio), a seção não aparece."""
    r = _r("final")
    ep = r["emenda_parcial"]
    assert ep["por_exercicio"]["2018"]["versao_usada_e_emenda"] == 7 and ep["total"]["versao_usada_e_emenda"] == 9
    assert ep["por_exercicio"]["2018"]["exclusao_4"]["sairia"] == 5
    assert ep["por_exercicio"]["2020"]["exclusao_5"]["sairia"] == calculo.MENOS_DE_5
    # a avaliação do v1 (decisão de Roberto de 14/12/2026): as cinco de 2018 entrariam, e também saem da (4)
    assert ep["por_exercicio"]["2018"]["avaliada_v1"] == {"sairia": 0, "entraria": 5}
    assert ep["por_exercicio"]["2018"]["muda_4_5_ou_v1"] == 5 and ep["total"]["muda_v1_fora_da_4_e_da_5"] == 0
    for lang, doc in _docs(r).items():
        t = relatorio.T[lang]
        assert t["emenda_parcial"] in doc and t["emenda_parcial_nota"] in doc and t["emenda_por_conta"] in doc
        for ano, v in [*ep["por_exercicio"].items(), (t["total"], ep["total"])]:
            celulas = [v[c] for c in relatorio.EMENDA_PARCIAL] + [v[e][x] for e, x in relatorio.MUDANCAS]
            celulas += [v["muda_4_ou_5"], *(v[e][x] for e, x in relatorio.MUDANCAS_V1), v["muda_4_5_ou_v1"]]
            linha = f"| {ano} | " + " | ".join(relatorio.contagem(x, lang) for x in celulas)
            assert linha + " |" in doc, (lang, ano)
        assert "| `receita_liquida` | 5 | 0 | 0 | 0 | 0 | 5 |" in doc
        menos = relatorio.contagem(calculo.MENOS_DE_5, lang)
        assert f"| `fornecedores` | 0 | 0 | {menos} | 0 | 0 | {menos} |" in doc
        assert "`ativo_total`" not in doc.split(t["emenda_por_conta"])[1].split("##")[0]
        assert not re.search(r"\bv2\b", doc)
    for nome in ("inter", "parou", "leitura"):
        assert _r(nome)["emenda_parcial"] is None
        assert relatorio.T["pt"]["emenda_parcial"] not in relatorio.documento(_r(nome), "pt")
    sem = copy.deepcopy(r)
    for v in [*sem["emenda_parcial"]["por_exercicio"].values(), sem["emenda_parcial"]["total"]]:
        v["por_conta"] = {k: 0 for k in v["por_conta"]}
    assert relatorio.T["en"]["sem_contas_faltando"] in relatorio.documento(sem, "en")


def test_pt_e_en_com_os_mesmos_numeros_na_mesma_ordem() -> None:
    desvios = [
        {
            "analise": "ensaio_final",
            "quando": "2024-05-03",
            "commit": "abc1234",
            "pt": {"o_que": "A DFF da H.quinze.", "por_que": "O FRED parou.", "efeito": "Nenhum."},
            "en": {"o_que": "DFF from H.fifteen.", "por_que": "FRED stopped.", "efeito": "None."},
        }
    ]
    for nome in ("inter", "final", "parou", "leitura"):
        docs = _docs(_r(nome), desvios)
        pt, en = docs["pt"], docs["en"]
        assert _numeros(pt, "pt") == _numeros(en, "en"), nome
        assert len(pt.splitlines()) == len(en.splitlines())
        for marca in ("#", "|", "- **"):
            assert sum(x.startswith(marca) for x in pt.splitlines()) == sum(
                x.startswith(marca) for x in en.splitlines()
            )


def test_regras_de_texto() -> None:
    for nome in ("inter", "final", "parou", "leitura"):
        r = _r(nome)
        docs = _docs(r)
        assert "Alerta, não acusação." in docs["pt"] and "Alert, not accusation." in docs["en"]
        for doc in docs.values():
            assert not re.search(r"fraud|fraude", doc, re.IGNORECASE)
            assert not re.search(r"\bv2\b|boba|dummy", doc, re.IGNORECASE)  # fora, também como descrição
            assert "Ensaio do código" in doc or "Code rehearsal" in doc  # o ensaio diz que não é evidência
        assert "menos de 5" not in docs["en"].split("Alert, not accusation.")[1]
        assert "fewer than" not in docs["pt"]
        mascaradas = json.dumps(r).count('"menos de 5"')
        assert mascaradas > 0  # o painel sintético tem contagens pequenas
        # cada contagem mascarada, mais a frase da regra (que diz "menos de 5" uma vez em PT e "fewer than 5" uma vez em
        # EN); o zero aparece como 0
        assert docs["en"].count("fewer than 5") == mascaradas + 1 and docs["pt"].count("menos de 5") == mascaradas + 1
        assert "o zero, como 0" in docs["pt"] and "zero as 0" in docs["en"]


def test_so_agregados_no_json_e_no_relatorio() -> None:
    """Nenhum identificador de companhia no JSON da análise (a fonte do relatório): nem como valor, nem como chave."""
    ids = _analises()["ids"]

    def folhas(x: Any) -> list[str]:
        if isinstance(x, dict):
            return [str(k) for k in x] + [f for v in x.values() for f in folhas(v)]
        if isinstance(x, list):
            return [f for v in x for f in folhas(v)]
        return [str(x)]

    for nome in ("inter", "final", "parou", "leitura"):
        r = _r(nome)
        assert not set(folhas(r)) & ids, nome
        for doc in _docs(r).values():
            assert not re.search(r"\bcik\b|cd_cvm|adsh", doc, re.IGNORECASE)


def test_regra_de_borda_e_final_depois_de_parar() -> None:
    docs = _docs(_inter(_r("inter")["observadas"]))  # t₁ = 1
    assert "pela regra de borda" in docs["pt"] and "só descrição, sem teste" in docs["pt"]
    assert "by the edge rule" in docs["en"] and "description only, no test" in docs["en"]
    docs = _docs(_r("parou"))
    assert "A principal parou na intermediária" in docs["pt"] and "stopped at the interim" in docs["en"]
    assert "c₂" not in docs["pt"] and "Holm a 5%" in docs["pt"]  # as secundárias são testadas mesmo assim


def test_cobertura_menor_que_a_esperada_diz_que_o_nulo_diz_menos() -> None:
    docs = _docs(_inter(3000))  # t₁ perto de 0,17, abaixo da esperada (0,607)
    assert "Com cobertura menor que a esperada, um nulo diz menos." in docs["pt"]
    assert "With lower coverage than expected, a null result says less." in docs["en"]
    assert _r("inter")["fracao"]["observada"] > _r("inter")["fracao"]["esperada"]
    assert "um nulo diz menos" not in _docs(_r("inter"))["pt"]


def test_quedas_de_cobertura_no_resumo_ao_lado_do_resultado() -> None:
    """Seção 5, item 2: uma conta abaixo de metade da cobertura de 2020 a 2024 aparece no resumo, antes das tabelas."""
    r = _r("final")
    assert {q["conta"] for q in r["cobertura"]["abaixo_de_metade"]} == {"receita_liquida"}
    docs = _docs(r)
    resumo_pt = docs["pt"].split("## A pergunta principal")[0]
    resumo_en = docs["en"].split("## The main question")[0]
    assert "`receita_liquida` (2018)" in resumo_pt and "`receita_liquida` (2022)" in resumo_en
    assert "nenhuma tag trocada" in resumo_pt and "no tag replaced" in resumo_en
    assert "A referência de 2020 a 2024 não foi dada" in _docs(_r("inter"))["pt"]


def test_desvios_da_analise_e_data_real() -> None:
    desvios = [
        {
            "analise": "ensaio_final",
            "quando": "2024-05-03",
            "commit": "abc1234",
            "pt": {"o_que": "A série DFF pela H.15.", "por_que": "O FRED parou.", "efeito": "Nenhum."},
            "en": {"o_que": "The DFF series from H.15.", "por_que": "FRED stopped.", "efeito": "None."},
        },
        {
            "analise": "ensaio_intermediaria",
            "quando": "2022-05-03",
            "commit": "def5678",
            "pt": {"o_que": "Outra.", "por_que": "Outro.", "efeito": "Nenhum."},
            "en": {"o_que": "Other.", "por_que": "Other.", "efeito": "None."},
        },
    ]
    r = _r("final")
    r["data_real_do_calculo"] = "2024-05-03"
    docs = _docs(r, desvios)
    assert "| 2024-05-03 | A série DFF pela H.15. | O FRED parou. | Nenhum. | `abc1234` |" in docs["pt"]
    assert "| 2024-05-03 | The DFF series from H.15. | FRED stopped. | None. | `abc1234` |" in docs["en"]
    assert "def5678" not in docs["pt"] + docs["en"]  # só os desvios desta análise
    assert "Data real do cálculo:** 2024-05-03" in docs["pt"] and "Actual calculation date:** 2024-05-03" in docs["en"]
    assert "Nenhum desvio registrado" in _docs(_r("inter"))["pt"]


def test_gera_as_duas_linguas_juntas(tmp_path: Path) -> None:
    r = _r("leitura")
    (tmp_path / "r.json").write_text(json.dumps(r), encoding="utf-8")
    destinos = {"pt": tmp_path / "pt" / "r.md", "en": tmp_path / "en" / "r.md"}
    relatorio.gera(tmp_path / "r.json", destinos)
    for lang, destino in destinos.items():
        assert destino.read_text(encoding="utf-8") == relatorio.documento(r, lang)
    with pytest.raises(ValueError, match="duas línguas"):
        relatorio.gera(tmp_path / "r.json", {"pt": tmp_path / "so.md"})
    assert "leitura anual (descrição)" in destinos["pt"].read_text(encoding="utf-8")
    assert "annual reading (description)" in destinos["en"].read_text(encoding="utf-8")


def test_secundaria_com_p_ausente_relatada_como_nao_calculada() -> None:
    """Decisão de Roberto de 08/12/2026: com um p ausente, a outra a 0,025 (Bonferroni) e a ausente "não calculada"."""
    r = _r("final")
    r["decisao"]["secundarias"] = decisao.secundarias(math.nan, 3.0)
    docs = _docs(r)
    assert "C1 com p = — (não calculada); R2a com p = 0,0013 (rejeita)" in docs["pt"]
    assert "uma não calculada, a outra a 0,025 (Bonferroni para a família de 2)" in docs["pt"]
    assert "C1 with p = — (not calculated); R2a with p = 0.0013 (rejects)" in docs["en"]
    assert "one not calculated, the other at 0.025 (Bonferroni for the family of 2)" in docs["en"]
    assert _numeros(docs["pt"], "pt") == _numeros(docs["en"], "en")
    assert "Holm a 5%" not in docs["pt"].split("## A pergunta principal")[0]


def test_caminhos_da_secao_6_e_nada_antes_do_congelamento(tmp_path: Path) -> None:
    """Decisão de 08/12/2026: relatórios e JSON em docs/confirmacao-eua/ (PT) e docs/en/us-confirmation/ (EN); desvios
    em docs/confirmacao-eua/desvios.json, criado vazio no congelamento; nenhum desses arquivos antes do congelamento, e
    o ensaio nunca escreve neles."""
    raiz = Path(__file__).resolve().parents[1]
    assert relatorio.PASTAS == {"pt": raiz / "docs/confirmacao-eua", "en": raiz / "docs/en/us-confirmation"}
    assert relatorio.DESVIOS == raiz / "docs/confirmacao-eua/desvios.json"
    c = relatorio.caminhos(analises.ANALISES["intermediaria"])
    assert c == {"json": raiz / "docs/confirmacao-eua/intermediaria.json",
                 "pt": raiz / "docs/confirmacao-eua/intermediaria.md",
                 "en": raiz / "docs/en/us-confirmation/intermediaria.md"}  # fmt: skip
    assert not any(p.exists() for p in relatorio.PASTAS.values()) and not reserva.REGISTRO.exists()
    r = _r("final") | {"ensaio": False}  # como se fosse a final de verdade
    (tmp_path / "r.json").write_text(json.dumps(r), encoding="utf-8")
    sem = tmp_path / "sem.json"  # nem registro nem carimbo
    destinos = {k: v for k, v in c.items() if k in relatorio.LINGUAS}
    with pytest.raises(SystemExit, match="antes do congelamento"):
        relatorio.gera(tmp_path / "r.json", destinos, registro=sem)
    sem.write_text("{}", encoding="utf-8")  # registro sem o carimbo também recusa
    with pytest.raises(SystemExit, match="antes do congelamento"):
        relatorio.gera(tmp_path / "r.json", destinos, registro=sem)
    sem.with_name("sem.json.ots").write_bytes(b"carimbo")  # um .ots ao lado do registro não é o carimbo
    with pytest.raises(SystemExit, match="antes do congelamento"):
        relatorio.gera(tmp_path / "r.json", destinos, registro=sem)
    sem = fixtures_confirmacao_eua.congela(tmp_path / "congelado")
    relatorio.confere_destinos(destinos.values(), ensaio=False, registro=sem)  # depois do congelamento, pode
    r_sem = json.loads(sem.read_text(encoding="utf-8"))
    sem.write_text(json.dumps({**r_sem, "python": "3.11"}), encoding="utf-8")
    with pytest.raises(SystemExit, match="Python 3.11"):  # e confere o registro, não só que ele existe
        relatorio.confere_destinos(destinos.values(), ensaio=False, registro=sem)
    sem.write_text(json.dumps(r_sem), encoding="utf-8")
    with pytest.raises(SystemExit, match="o ensaio não escreve"):
        relatorio.confere_destinos(destinos.values(), ensaio=True, registro=sem)
    relatorio.confere_destinos([tmp_path / "x.md", raiz / "docs/confirmacao-eua-ensaio.md"], ensaio=True)  # fora
    assert not any(p.exists() for p in relatorio.PASTAS.values())


def test_as_secundarias_nos_decis_de_desempenho_so_na_final_e_so_descricao() -> None:
    """As duas secundárias dentro dos decis de ROA e de crescimento das vendas (decisão de Roberto de 14/12/2026): só
    na final, ao lado do v1, com a nota de que são só descrição, e os números do JSON; a C1 sem z e sem p."""
    r = _r("final")
    for lang, doc in _docs(r).items():
        t = relatorio.T[lang]
        assert t["secundarias_desempenho"] in doc and t["secundarias_desempenho_nota"] in doc
        assert doc.index(t["crescimento_das_vendas"]) < doc.index(t["secundarias_desempenho"])
        for nome in ("roa", "crescimento_das_vendas"):
            assert t[f"r2a_{nome}"] in doc and t[f"c1_{nome}"] in doc
            c1 = doc[doc.index(t[f"c1_{nome}"]) :]
            c1 = c1[: c1.index("\n#", 1)]
            assert f"| {t['z']} |" not in c1 and f"| {t['p']} |" not in c1 and f"| {t['coeficiente']} |" in c1
    for nome in ("inter", "leitura"):
        assert relatorio.T["pt"]["secundarias_desempenho"] not in relatorio.documento(_r(nome), "pt")
    trocado = copy.deepcopy(r)
    novo_c1 = {"coeficiente": 0.5635, "erro": 0.1, "intervalo_95": [0.3675, 0.7595]}
    trocado["descricoes"]["c1_nos_decis_de_roa"] |= novo_c1
    trocado["descricoes"]["r2a_nos_decis_de_crescimento_das_vendas"]["dr"] = 0.012345
    pt, en = relatorio.documento(trocado, "pt"), relatorio.documento(trocado, "en")
    assert "| Coeficiente do percentil da C1 | 0,5635 |" in pt and "| 0,3675 a 0,7595 |" in pt
    assert "| Coefficient of the C1 percentile | 0.5635 |" in en and "0.3675 to 0.7595" in en
    assert "1,23 p.p." in pt and "1.23 pp" in en and "1,23 p.p." not in relatorio.documento(r, "pt")
