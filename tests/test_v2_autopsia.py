"""A autópsia da Americanas (decisões de Roberto de 25/12/2026): os números saem do JSON, as frases dele estão no texto,
as citações são as conferidas com os documentos, e o texto vira uma página do site, em blocos, sem aviso de prévia."""

from __future__ import annotations

import copy
import json
import re
from pathlib import Path
from typing import Any

import pytest

from chiocca.base import RAIZ
from chiocca.inventario_dados_brutos import _git
from chiocca.v2 import autopsia, autopsia_pagina, modelos
from tests.test_v2_docs import AVISO_EN, AVISO_PT, numeros

N: dict[str, Any] = json.loads(autopsia.DESTINO.read_text(encoding="utf-8"))
TEXTO = {lang: autopsia_pagina.texto(N, autopsia.CITADOS, lang) for lang in ("pt", "en")}
AVISO = {"pt": AVISO_PT, "en": AVISO_EN}


# ----------------------------------------------------------------------------------------------------------------------
# Os números


def test_os_numeros_guardados_sao_os_dos_arquivos_versionados() -> None:
    agora = json.loads(json.dumps(autopsia.numeros_versionados()))
    assert {k: N[k] for k in agora} == agora
    for p in (autopsia.EPOCA, autopsia.DEPOIS, autopsia.ESTUDO_1):
        assert N["fontes"][p.relative_to(RAIZ).as_posix()] == autopsia._sha256(p.read_bytes())
    somas = [x for x in N["fontes"].values() if isinstance(x, str)]
    assert len(N["fontes"]) == 5 and len(somas) == 4 and all(re.fullmatch("[0-9a-f]{64}", x) for x in somas)


def test_o_mapa_do_dinheiro_e_o_do_site_publicado() -> None:
    f = N["fontes"][f"gh-pages:{autopsia.MAPA}"]
    assert sorted(f) == ["blob", "commit"]
    mapa = _git(RAIZ, "cat-file", "blob", f["blob"])
    assert mapa is not None, "este clone não tem o ramo gh-pages"
    assert _git(RAIZ, "show", f"{f['commit']}:{autopsia.MAPA}") == mapa
    assert json.loads(json.dumps(autopsia.numeros_do_mapa(json.loads(mapa)))) == N["mapa_do_dinheiro"]


def test_o_mapa_do_dinheiro_fecha() -> None:
    m = N["mapa_do_dinheiro"]
    entrou = sum(m[k] for k in ("caixa_da_fusao", "saldo_de_caixa", "aplicacoes", "outras_entradas"))
    saiu = sum(m[k] for k in ("liquidacoes", "aquisicoes", "investimento", "operacoes", "arrendamentos_e_tesouraria"))
    assert entrou == pytest.approx(m["caixa_do_ano"]) == pytest.approx(saiu)
    assert m["operacoes"] == -N["contas"]["caixa_das_operacoes"]
    faixas = [("fonte", "outros_investimento", 5.0), ("fonte", "variacao_caixa", 3.0), ("fonte", "divida_nova", 1.0),
              ("fonte", "aplicacoes_financeiras", 2.0), ("fonte", "emissao_acoes", 0.5),
              ("fonte", "outros_financiamento", 0.5), ("uso", "aquisicoes", 2.0), ("uso", "investimento", 1.0),
              ("uso", "operacoes", 1.0), ("uso", "pagamento_divida", 1.0),
              ("uso", "outros_financiamento", 7.0)]  # fmt: skip
    ano = {"caixa_do_ano": 12.0, "faixas": [dict(zip(("lado", "classe", "valor"), f, strict=True)) for f in faixas],
           "linhas": [{"ds_conta": "Liquidações", "valor": -6.0}]}  # fmt: skip
    r = autopsia.numeros_do_mapa({"exercicios": {"2021": ano}})
    assert (r["outras_entradas"], r["liquidacoes"], r["arrendamentos_e_tesouraria"]) == (2.0, 6.0, 2.0)
    with pytest.raises(ValueError, match="não fecha"):
        autopsia.numeros_do_mapa({"exercicios": {"2021": {**ano, "caixa_do_ano": 20.0}}})


def test_os_exercicios_em_alerta_saem_do_resultado_do_estudo_1(tmp_path: Path) -> None:
    cabeca = "exercicio,cd_cvm,avaliada,alerta_mscore,alerta_dpo,alerta_juro,outra\n"
    linhas = ["2019,20990,True,True,False,True,x", "2018,20990,True,False,False,False,x",
              "2021,20990,True,True,False,False,x", "2019,1,True,False,True,False,x"]  # fmt: skip
    p = tmp_path / "s.csv"
    p.write_text(cabeca + "\n".join(linhas) + "\n", encoding="utf-8")
    assert autopsia.exercicios_em_alerta(p) == {"2018": [], "2019": ["mscore", "juro"]}
    p.write_text(cabeca + "2018,20990,False,False,False,False,x\n", encoding="utf-8")
    with pytest.raises(ValueError, match="sem avaliação"):
        autopsia.exercicios_em_alerta(p)


def test_os_exercicios_em_alerta_conferem_com_a_investigacao_guardada() -> None:
    """A investigação guardada mostra os cinco exercícios antes do de 2021; o estudo 1, todos desde 2010."""
    antes, serie, limites = N["sinais_em_alerta_antes"], N["serie_da_investigacao"], N["limites"]
    assert sorted(antes) == [str(a) for a in range(2010, 2021)] and [a for a, s in antes.items() if not s] == ["2018"]
    assert sorted(serie["mscore"]) == sorted(serie["juro"]) == [str(a) for a in range(2016, 2021)]
    for sinal in ("mscore", "juro"):
        assert {a: v > limites[sinal] for a, v in serie[sinal].items()} == {a: sinal in antes[a] for a in serie[sinal]}
    assert autopsia_pagina.exercicios_em_alerta(antes, "pt") == "em todos os exercícios de 2010 a 2020, menos o de 2018"
    assert autopsia_pagina.exercicios_em_alerta(antes, "en") == "in every fiscal year from 2010 to 2020 except 2018"
    for outro in ({**antes, "2017": []}, {a: s for a, s in antes.items() if a != "2015"}):
        with pytest.raises(ValueError, match="reescreva"):
            autopsia_pagina.exercicios_em_alerta(outro, "pt")


def test_quanto_cada_indice_somou() -> None:
    neutro = {
        k: {"valor": 0.0 if k == "TATA" else 1.0} for k in ("DSRI", "GMI", "AQI", "SGI", "DEPI", "SGAI", "TATA", "LVGI")
    }
    assert set(autopsia.quanto_cada_indice_somou(neutro).values()) == {0.0}
    assert autopsia.quanto_cada_indice_somou({**neutro, "SGI": {"valor": 2.0}})["SGI"] == 0.892
    somou = N["quanto_cada_indice_somou_ao_mscore"]
    assert sorted(somou, key=lambda k: -somou[k])[:2] == ["SGI", "DSRI"] and somou["TATA"] < 0.2


# ----------------------------------------------------------------------------------------------------------------------
# O texto


def test_as_frases_decididas_por_roberto() -> None:
    pt, en = TEXTO["pt"], TEXTO["en"]
    assert pt.startswith("# Americanas: o que os balanços mostravam oito meses antes\n")
    assert en.startswith("# Americanas: what the statements showed eight months earlier\n")
    parte_2 = pt[pt.index("## 2. ") : pt.index("## 3. ")]
    assert (
        "O Chiocca também leu as notas explicativas de 2021 e não encontrou menção a risco sacado, o financiamento "
        "de compras por bancos. A ausência de menção não prova a ausência da operação."
    ) in parte_2
    parte_6 = pt[pt.index("## 6. ") :].replace("**", "")
    assert (
        "Acertou por outro motivo. O pré-registro esperava que o M-score disparasse pelo lucro que não virou caixa e "
        "pela piora na qualidade dos ativos. Ele disparou principalmente pela receita e pelas contas a receber, em "
        "parte por causa da fusão."
    ) in parte_6
    assert 'found no mention of "risco sacado" (supplier finance)' in en[en.index("## 2. ") : en.index("## 3. ")]
    assert (
        "It was right for another reason.** The pre-registration expected the M-score to fire because of net income "
        "that had not turned into cash and because of a decline in asset quality. It fired mainly"
    ) in en[en.index("## 6. ") :]
    assert "já tinha ficado em alerta em todos os exercícios de 2010 a 2020, menos o de 2018" in pt
    assert "had already been in alert in every fiscal year from 2010 to 2020 except 2018" in en


def test_em_ingles_os_termos_da_contabilidade() -> None:
    en = TEXTO["en"].lower()
    assert not re.search(r"\bredon|\bredid|\bprofit|result for the year", en)
    assert en.count("restated") >= 4 and "| net income |" in en and "| net income (loss) |" in en


def test_pt_e_en_com_os_mesmos_numeros() -> None:
    mes = {m: i for i, m in enumerate(autopsia_pagina.MESES_EN, 1)}
    en = re.sub(rf"(\d{{1,2}}) ({'|'.join(mes)}) (\d{{4}})",
                lambda d: f"{d.group(3)}-{mes[d.group(2)]:02d}-{int(d.group(1)):02d}", TEXTO["en"])  # fmt: skip
    assert numeros(TEXTO["pt"], "pt") == numeros(en, "en") and len(numeros(en, "en")) > 100


def test_as_citacoes_sao_as_conferidas_com_os_documentos() -> None:
    assert {lang: autopsia.citacoes(TEXTO[lang]) for lang in TEXTO} == {k: N["citacoes"][k] for k in ("pt", "en")}
    assert sorted(N["citacoes"]["documentos"]) == ["1049072", "1050925", "1112823", "1260378"]


def test_a_palavra_so_aparece_na_citacao_da_companhia() -> None:
    for lang, palavra in (("pt", "fraude contábil"), ("en", "accounting fraud")):
        dentro = [c for c in autopsia.citacoes(TEXTO[lang]) if "fraud" in c.lower()]
        assert len(dentro) == 1 and palavra in dentro[0]
        assert "fraud" not in re.sub(r'"[^"]+"', "", TEXTO[lang]).lower()
        linha = next(x for x in TEXTO[lang].split("\n") if "fraud" in x)
        assert N["avisos"]["1260378"]["link"] in linha  # com o documento e a data
        assert linha.startswith(f"| {autopsia_pagina.dia(N['avisos']['1260378']['data'], lang)} |")


def test_nenhuma_candidata_do_laboratorio_e_nada_de_acusacao() -> None:
    for t in TEXTO.values():
        assert not re.search(r"BR-EXP|laborat|\blab\b|\bR2a\b|\bC1\b|\bD1\b|alavancagem|leverage", t)
        assert not re.search(r"manipulou|culpad|criminos|guilty|\bcomprar\b|\bvender\b|\bbuy\b|\bsell\b", t.lower())


def test_o_texto_nao_sai_se_os_numeros_o_desmentirem() -> None:
    assert autopsia_pagina.desmentidos(N) == []
    trocas: list[tuple[tuple[str, ...], Any]] = [
        (("meses_antes",), 7), (("auditor_sem_ressalva",), False), (("contas", "lucro"), -1.0),
        (("sinais", "na_epoca", "juro", "alerta"), True), (("risco_sacado_nas_notas", "encontrado"), True),
        (("quanto_cada_indice_somou_ao_mscore", "TATA"), 5.0), (("sinais", "refeitos", "juro", "alerta"), False),
        (("vezes_o_ano_anterior", "contas_a_receber"), 1.0), (("contas_refeitas", "2.01", "diferenca"), -1.0),
    ]  # fmt: skip
    for caminho, valor in trocas:
        n = copy.deepcopy(N)
        alvo = n
        for k in caminho[:-1]:
            alvo = alvo[k]
        alvo[caminho[-1]] = valor
        assert len(autopsia_pagina.desmentidos(n)) >= 1, caminho
        with pytest.raises(ValueError, match="não sustentam"):
            autopsia_pagina.texto(n, autopsia.CITADOS, "pt")


def test_a_conferencia_das_citacoes_acusa_o_que_nao_esta_no_documento() -> None:
    assuntos = {a["assunto"] for a in N["avisos"].values()}  # os que vêm da lista da CVM, e não dos PDFs
    fiel = "\n".join(c for lang in ("pt", "en") for c in N["citacoes"][lang] if c not in assuntos)
    documentos = {p: fiel for p in N["citacoes"]["documentos"]}
    documentos["1049072"] += " da dimensão de R$ 20 bilhões, in the magnitude of R$ 20 billion"
    documentos["1112823"] += " R$ 21,7 bilhões R$ 18,4 bilhões R$ 2,2 bilhões"
    documentos["1112823"] += " BRL 21.7 billion BRL 18.4 billion BRL 2.2 billion"
    assert autopsia.confere_citacoes(TEXTO, documentos, N) == []
    falso = {"pt": TEXTO["pt"] + '\nA companhia disse "isto nunca foi escrito".', "en": TEXTO["en"]}
    [problema] = autopsia.confere_citacoes(falso, documentos, N)
    assert problema.startswith("pt: citação que não está em nenhum documento")
    [problema] = autopsia.confere_citacoes(TEXTO, {**documentos, "1112823": fiel + " R$ 18,4 bilhões"}, N)[:1]
    assert problema == "propaganda: R$ 21,7 bilhões não está no documento 1112823"
    nome = "Fulano Beltrano de Tal"  # inventado: a conferência conta, sem mostrar
    com_nome = {"pt": TEXTO["pt"] + f"\n{nome} assina.", "en": TEXTO["en"]}
    [problema] = autopsia.confere_citacoes(com_nome, {**documentos, "1260378": fiel + f"\n{nome}\nDiretor\n"}, N)
    assert problema == "pt: 1 sequências de nome próprio dos documentos no texto"


# ----------------------------------------------------------------------------------------------------------------------
# A página do site


def test_o_que_o_pre_registro_esperava_da_americanas() -> None:
    """A frase de Roberto: o lucro que não virou caixa (TATA) e a qualidade dos ativos (AQI)."""
    registro = (RAIZ / "docs" / "pre-registro.md").read_text(encoding="utf-8")
    assert "espero que o M-score dispare em pelo menos um ano antes de 2023, puxado por TATA e AQI" in registro
    somou = N["quanto_cada_indice_somou_ao_mscore"]
    assert max(somou["TATA"], somou["AQI"]) < min(somou["SGI"], somou["DSRI"])


def test_a_rota_devolve_o_texto_em_blocos_sem_aviso_de_previa() -> None:
    r = autopsia.dados_da_rota()
    assert modelos.AutopsiaApi.model_validate(r).model_dump(mode="json") == r and r["aviso"] == AVISO
    assert r["data"] == "2022-04-30" and r["titulo"]["pt"].startswith("Americanas: o que os balanços mostravam oito")
    for lang, blocos in r["texto"].items():
        tipos = [b["tipo"] for b in blocos]
        assert tipos.count("tabela") == 4 and tipos.count("resumo") == 1
        assert [b["nivel"] for b in blocos if b["tipo"] == "titulo"] == [1, *[2] * 6]
        assert "".join(x["texto"] for x in blocos[0]["trechos"]) == r["titulo"][lang]
        assert blocos[1]["trechos"][0] == {
            "texto": {"pt": "Um alerta diz onde olhar; não é acusação.",
                      "en": "An alert says where to look; it is not an accusation."}[lang],
            "forte": False, "enfase": True, "link": None,
        }  # fmt: skip
        inteiro = json.dumps(blocos, ensure_ascii=False)
        assert not re.search(r"prévia|preview|à espera|awaiting", inteiro, re.IGNORECASE) and "**" not in inteiro
        externos = {re.sub(r"^(https?://[^/]+).*", r"\1", x) for x in re.findall(r'"link": "([^"]+)"', inteiro)}
        assert externos == {"http://www.rad.cvm.gov.br", "https://www.rad.cvm.gov.br"}


def test_o_link_dos_numeros_abre_o_arquivo_de_agora() -> None:
    """O link é por commit, para abrir desde já e não mudar: o arquivo nesse commit tem de ser o de agora."""
    r = autopsia.dados_da_rota()["numeros"]
    assert r["arquivo"] == autopsia.DESTINO.relative_to(RAIZ).as_posix()
    no_commit = _git(RAIZ, "show", f"{r['commit']}:{r['arquivo']}")
    assert no_commit is not None, "este clone não tem o commit dos números"
    assert no_commit == autopsia.DESTINO.read_bytes()
