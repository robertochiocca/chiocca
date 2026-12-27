"""A página "Estado do Chiocca" e o selo de cada regra (decisões de Roberto de 24/12/2026).

Confere que os números saem dos JSON versionados, que cada data está no documento e na seção indicados (decisão 6),
que o selo de cada regra segue a política de sinais (seção 4), que a regra das financeiras não gera alerta, a linha
do PDF (opção A') e que os textos da página no site são os aprovados na proposta, com os números da rota.
"""

from __future__ import annotations

import copy
import json
import re
from pathlib import Path
from typing import Any

import pytest

from chiocca import formato
from chiocca.base import RAIZ
from chiocca.v2 import estado, pdf_investigacao, textos_readme
from chiocca.v2.estudo2 import secundaria

PROPOSTA = {"pt": RAIZ / "docs/estado-do-chiocca-proposta.md", "en": RAIZ / "docs/en/state-of-chiocca-proposal.md"}
POLITICA = {"pt": RAIZ / "docs/politica-de-sinais.md", "en": RAIZ / "docs/en/signal-policy.md"}
TEXTOS = RAIZ / "web/lib/textos.ts"
EXEMPLO = RAIZ / "docs/exemplos/americanas_2021_em_2024-12-31_{lang}.json"


def _json(caminho: Path) -> Any:
    return json.loads(caminho.read_text(encoding="utf-8"))


def test_numeros_iguais_aos_json_versionados() -> None:
    n = estado.numeros()
    inv = _json(estado.INVARIANTE)["exercicios"]
    assert n["invariante"]["empresa_anos_iguais"] == sum(v["empresa_anos_iguais"] for v in inv.values()) == 9474
    assert n["invariante"]["empresa_anos"] == sum(v["empresa_anos_estudo"] for v in inv.values()) == 9474
    rep = _json(estado.REPRODUCAO)["emenda"]["resultado"]
    assert n["reproducao_do_estudo_1"]["comparados"] == rep["comparacao"]["comparadas"] == 3884
    assert n["reproducao_do_estudo_1"]["iguais"] == n["reproducao_do_estudo_1"]["comparados"]
    assert n["reproducao_do_estudo_1"]["data"] == rep["inicio_utc"][:10] == "2026-12-15"
    e1, res = n["estudo_1"], _json(estado.RESULTADOS)
    assert (e1["primeiro_exercicio"], e1["ultimo_exercicio"]) == (2010, 2023)
    assert (e1["acertados"], e1["acertaveis"], e1["regra_boba"]["acertados"]) == (7, 13, 6)
    assert e1["regra_boba"]["alarmes_por_acerto"] == res["alarmes"]["nf_boba"]["inteiro"]["alarmes_por_acerto"]
    assert e1["regra_boba"]["percentil_superior"] == 0.1
    lang = "pt"
    assert formato.decimal(e1["esperado_ao_acaso"], lang, 2) == "7,37"
    assert formato.pct(e1["p_ao_acaso"], lang) == "69,3%"
    assert formato.pct(e1["taxa_de_alerta_nao_financeiras"], lang) == "49,9%"
    assert formato.decimal(e1["alarmes_por_acerto_nf"], lang, 1) == "108,3"
    assert formato.decimal(e1["regra_boba"]["alarmes_por_acerto"], lang, 1) == "26,8"
    assert n["estudo_2"] == {
        "exercicios": [2024, 2025], "ano_das_demonstracoes_seguintes": 2026,
        "lista_lacrada_em": _json(estado.LISTA_LACRADA)["calculada_em"],
        "republicacoes_vistas_antes_do_lacre": {"quantas": 2, "por_extenso": {"pt": "Duas", "en": "Two"}},
        "simulacao": {"razao_das_taxas": 2.0, "as_duas_conclusoes_juntas": 0.244,
                      "com_a_regra_boba_tambem_ligada": 0.023},
    }  # fmt: skip


def test_o_teste_exploratorio_e_a_simulacao_saem_dos_json_registrados() -> None:
    """As frases novas de 25/12/2026: "não apareceu ligação" é a leitura do BR-EXP-002; "um efeito grande" é o menor
    efeito que ele veria; "o dobro" e 24% são da simulação do teste, com a taxa refeita e a regra boba sem efeito."""
    br, n = _json(estado.BR_EXP_002), estado.numeros()
    assert n["teste_exploratorio"] == {"data": "2026-12-25", "empresa_anos": 5623, "primeiro_exercicio": 2010,
                                       "ultimo_exercicio": 2022}  # fmt: skip
    assert br["execucao"]["fim"][:10] == "2026-12-25" and br["exercicios"] == [2010, 2022]
    assert br["universo"]["empresa_anos"] == 5623
    assert br["leitura"]["principal"] == "nao_ligado"  # o código da ficha para "não apareceu ligação"
    assert br["calibracao_sem_efeito"]["menor_efeito_visto_em_8_de_10"]["razao"] > 1.5
    casos = [r for r in _json(estado.REPUBLICACOES)["poder"]["simulacao"]["resultados"]
             if (r["taxa"], r["razao"], r["regra_boba"]) == ("todas", 2.0, "sem_efeito_proprio")]  # fmt: skip
    assert [r["as_duas_juntas"] for r in casos] == [0.244]
    assert formato.pct(n["estudo_2"]["simulacao"]["as_duas_conclusoes_juntas"], "pt", 0) == "24%"
    for lang, dobro in (("pt", "o dobro das outras"), ("en", "twice as often as the others")):
        assert dobro in _textos(lang)["estado_et_sim"]
    assert n["estudo_2"]["simulacao"]["razao_das_taxas"] == 2


def test_as_candidatas_a_sinal_novo_saem_do_resultado_do_laboratorio(monkeypatch: pytest.MonkeyPatch) -> None:
    """A frase de Roberto da noite de 25/12/2026 só vale se a melhor das três não passou e acertou menos que o acaso."""
    n = estado.numeros()["candidatas_a_sinal_novo"]
    assert n == {"data": "2026-12-25", "quantas": 3, "por_extenso": {"pt": "três", "en": "three"},
                 "primeiro_exercicio": 2018, "ultimo_exercicio": 2022}  # fmt: skip
    r = _json(estado.BR_EXP_003)
    escolhida = r["escolha"]["escolhida"]
    [celula] = [c for c in r["medida"]["medidas"]["celulas"] if (c["regra"], c["desfecho"]) == (escolhida, "queda")]
    assert celula["eventos_em_alerta"] == "menos de 5" and celula["em_alerta"] * celula["taxa_de_base"] > 5
    outro = copy.deepcopy(r)
    outro["leitura"] = "vence"
    monkeypatch.setattr(estado, "_json", lambda p: outro if p == estado.BR_EXP_003 else _json(p))
    with pytest.raises(SystemExit, match="não é a que a página diz"):
        estado.candidatas_a_sinal_novo()
    outro["leitura"] = "nenhuma"
    for c in outro["medida"]["medidas"]["celulas"]:
        c["em_alerta"] = 100  # o sorteio acertaria 2,2: "menos de 5" não diz se ela acertou menos
    with pytest.raises(SystemExit, match="não é a que a página diz"):
        estado.candidatas_a_sinal_novo()


def test_as_outras_candidatas_saem_dos_dois_resultados_do_laboratorio(monkeypatch: pytest.MonkeyPatch) -> None:
    """A frase aprovada por Roberto em 26/12/2026 só vale se as três candidatas dos dois testes, medidas uma a uma, não
    passaram e, mesmo assim, acertaram mais do que o acaso."""
    n = estado.numeros()["candidatas_medidas_depois"]
    assert n == {
        "data": "2026-12-26", "testes": 2, "testes_por_extenso": {"pt": "dois", "en": "two"},
        "quantas": 3, "por_extenso": {"pt": "três", "en": "three"},
        "primeiro_exercicio": 2018, "ultimo_exercicio": 2022,
    }  # fmt: skip
    r6, r7 = _json(estado.BR_EXP_006), _json(estado.BR_EXP_007)
    medidas = [(c["leitura"], c["medida"]["medidas"]["celulas"][0]) for c in r6["candidatas"].values()]
    medidas.append((r7["leitura"], r7["medida"]["medidas"]["celulas"][0]))
    assert [c["regra"] for _, c in medidas] == ["demora", "indice", "divida_liquida"]
    for leitura, c in medidas:
        assert leitura == "nenhuma" and c["eventos_em_alerta"] > c["em_alerta"] * c["taxa_de_base"]

    def com(muda: Any) -> None:
        a, b = copy.deepcopy(r6), copy.deepcopy(r7)
        muda(a, b)
        trocados = {estado.BR_EXP_006: a, estado.BR_EXP_007: b}
        monkeypatch.setattr(estado, "_json", lambda p: trocados[p] if p in trocados else _json(p))
        with pytest.raises(SystemExit, match="não são os que a página diz"):
            estado.candidatas_medidas_depois()

    com(lambda a, b: b.update(leitura="acrescenta"))  # uma que passou
    com(lambda a, b: a["candidatas"]["indice"].update(leitura="acrescenta"))
    com(lambda a, b: b["medida"]["medidas"]["celulas"][0].update(eventos_em_alerta=12))  # o sorteio acertaria 12,1
    com(lambda a, b: b["medida"]["medidas"]["celulas"][0].update(eventos_em_alerta="menos de 5"))
    com(lambda a, b: b["medida"].update(exercicios=[2017, 2022]))
    com(lambda a, b: b["execucao"].update(fim="2026-12-27T00:00:00+00:00"))


def test_as_republicacoes_vistas_antes_do_lacre_estao_na_emenda_7() -> None:
    vistas = _json(estado.DATAS)["republicacoes_vistas_antes_do_lacre"]
    assert vistas["quantas"] == 2
    for lang, palavra in (("pt", "duas"), ("en", "two")):
        ref = vistas[lang]
        assert ref["trecho"] in _secao((RAIZ / ref["documento"]).read_text(encoding="utf-8"), ref["secao"])
        assert f" {palavra} " in ref["trecho"] and ref["por_extenso"].lower() == palavra


def _secao(texto: str, titulo: str) -> str:
    """O trecho do documento sob o título dado, até o próximo título do mesmo nível ou acima."""
    nivel = len(titulo) - len(titulo.lstrip("#"))
    linhas = texto.splitlines()
    inicio = linhas.index(titulo)
    fim = next((i for i in range(inicio + 1, len(linhas))
                if re.match(r"^#{1,%d} " % nivel, linhas[i])), len(linhas))  # fmt: skip
    return "\n".join(linhas[inicio:fim])


def test_cada_data_esta_no_documento_e_na_secao_indicados() -> None:
    lista = estado.datas()
    assert [d["id"] for d in lista] == ["invariante", "corte_das_demonstracoes_de_2026", "avaliacao_secundaria",
                                        "ultimo_dia_dos_casos", "gabarito_parte_2"]  # fmt: skip
    for d in lista:
        for lang in ("pt", "en"):
            ref = d[lang]
            secao = _secao((RAIZ / ref["documento"]).read_text(encoding="utf-8"), ref["secao"])
            assert ref["trecho"] in secao, (d["id"], lang)
            assert formato.data(d["data"], lang) in ref["trecho"], (d["id"], lang)


def test_datas_iguais_as_constantes_que_ja_tem_teste() -> None:
    por_id = {d["id"]: d["data"] for d in estado.datas()}
    assert por_id["avaliacao_secundaria"] == secundaria.DATA_MINIMA.isoformat()
    assert por_id["invariante"] == textos_readme.DATA_DO_INVARIANTE


def test_selos_seguem_a_politica_de_sinais_e_a_regra_das_financeiras_nao_gera_alerta() -> None:
    assert estado.SELO_POR_GRUPO == {"nao_financeira": "em_teste", "financeira": "exploratorio"}
    regras = {r["sinal"]: r for r in estado.regras()}
    assert {s: (r["grupo"], r["selo"], r["gera_alerta"]) for s, r in regras.items()} == {
        "mscore": ("nao_financeira", "em_teste", True),
        "dpo": ("nao_financeira", "em_teste", True),
        "juro": ("nao_financeira", "em_teste", True),
        "peso_nao_recorrente": ("financeira", "exploratorio", False),
    }
    assert not estado.gera_alerta("peso_nao_recorrente")
    assert all(estado.gera_alerta(s) for s in ("mscore", "dpo", "juro"))
    assert estado.selo_da_regra("DSRI") is None and estado.selo_da_regra("lucro_sem_caixa") is None
    # a política, seção 4: a linha das financeiras diz "exploratório"; a das não financeiras está no estudo 2
    for lang, financeiras, exploratorio in (("pt", "Motor v1, financeiras", "exploratório"),
                                            ("en", "Engine v1, financial companies", "exploratory")):  # fmt: skip
        texto = POLITICA[lang].read_text(encoding="utf-8")
        titulo = next(x for x in texto.splitlines() if x.startswith("## 4. "))
        linhas = [x for x in _secao(texto, titulo).splitlines() if x.startswith("| ")]
        fin = [x for x in linhas if x.startswith(f"| {financeiras}:")]
        assert len(fin) == 1 and f'"{exploratorio}"' in fin[0], lang
        assert any(x.startswith("| Motor v1, não financeiras") or x.startswith("| Engine v1, non-financial")
                   for x in linhas)  # fmt: skip


def _financeira_acima_do_corte(lang: str) -> dict[str, Any]:
    """O exemplo guardado, com o grupo e o achado trocados: uma financeira com a regra acima do corte."""
    inv = _json(Path(str(EXEMPLO).format(lang=lang)))
    base = next(a for a in inv["achados"]["possivel_manipulacao"] if a["sinal"] == "mscore")
    inv["empresa"]["grupo"] = "financeira"
    inv["achados"]["possivel_manipulacao"] = [
        copy.deepcopy(base) | {"sinal": "peso_nao_recorrente", "alerta_v1": True, "componente_de": None,
                               "rotulo": "Peso não recorrente (financeiras)"}  # fmt: skip
    ]
    return inv


def test_pdf_opcao_a_linha_da_regra_exploratoria_e_o_resto_igual() -> None:
    esperado = {
        "pt": "  Alerta pela regra do estudo 1: acima do corte da regra exploratória (não gera alerta)",
        "en": "  Alert by the study 1 rule: above the exploratory rule's cut-off (raises no alert)",
    }
    for lang in ("pt", "en"):
        linhas = pdf_investigacao.linhas(_financeira_acima_do_corte(lang))
        assert esperado[lang] in linhas, lang
        assert pdf_investigacao.T[lang]["alerta"] + ": " + pdf_investigacao.T[lang]["sim"] not in " ".join(linhas)
        # as não financeiras continuam como antes: o M-score acima do limite diz "sim"
        original = pdf_investigacao.linhas(_json(Path(str(EXEMPLO).format(lang=lang))))
        assert f"  {pdf_investigacao.T[lang]['alerta']}: {pdf_investigacao.T[lang]['sim']}" in original
        assert esperado[lang] not in original


def _textos(lang: str) -> dict[str, str]:
    """Os textos da página e dos selos em web/lib/textos.ts (chaves estado_* e selo_prova*), com o caminho das chaves
    aninhadas (por exemplo, estado_datas.avaliacao_secundaria.quando)."""
    fonte = TEXTOS.read_text(encoding="utf-8")
    parte = fonte[fonte.index("  pt: {") : fonte.index("  en: {")] if lang == "pt" else fonte[fonte.index("  en: {") :]
    saida: dict[str, str] = {}
    pilha: list[tuple[int, str]] = []
    for linha in parte.splitlines():
        m = re.match(r"^( +)(\w+): (.*)$", linha)
        if not m:
            continue
        recuo, chave, resto = len(m.group(1)), m.group(2), m.group(3)
        while pilha and pilha[-1][0] >= recuo:
            pilha.pop()
        caminho = ".".join([p[1] for p in pilha][1:] + [chave])
        if resto.startswith("{"):
            for sub, valor in re.findall(r'(\w+): "((?:[^"\\]|\\.)*)"', resto):
                saida[f"{caminho}.{sub}"] = valor
        literal = re.match(r'"((?:[^"\\]|\\.)*)",?$', resto)
        if literal:
            saida[caminho] = literal.group(1)
        if resto.endswith("{"):
            pilha.append((recuo, chave))
    return {k: v.replace('\\"', '"') for k, v in saida.items() if k.startswith(("estado_", "selo_prova"))}


def _valores(lang: str) -> dict[str, dict[str, Any]]:
    """Os números de cada texto, como a página os preenche (web/app/estado-do-chiocca/page.tsx)."""
    n = estado.numeros()
    e1, e2, lab, cand = n["estudo_1"], n["estudo_2"], n["teste_exploratorio"], n["candidatas_a_sinal_novo"]
    outras = n["candidatas_medidas_depois"]
    q = {d["id"]: d["data"] for d in n["datas"]}

    def i(v: int) -> str:
        return formato.inteiro(v, lang)

    def d(s: str) -> str:
        return formato.data(s, lang)

    return {
        "estado_comprovado_1": {"d": d(n["invariante"]["data"]), "i": i(n["invariante"]["empresa_anos_iguais"]),
                                "n": i(n["invariante"]["empresa_anos"])},
        "estado_comprovado_2": {"d": d(n["reproducao_do_estudo_1"]["data"]),
                                "n": i(n["reproducao_do_estudo_1"]["comparados"])},
        "estado_nao_comprovado": {"a": e1["primeiro_exercicio"], "b": e1["ultimo_exercicio"]},
        "estado_nc_1": {"a": i(e1["acertados"]), "n": i(e1["acertaveis"])},
        "estado_nc_2": {"e": formato.decimal(e1["esperado_ao_acaso"], lang, 2), "a": i(e1["acertados"]),
                        "p": formato.pct(e1["p_ao_acaso"], lang)},
        "estado_nc_3": {"t": formato.pct(e1["taxa_de_alerta_nao_financeiras"], lang)},
        "estado_nc_4": {"x": formato.decimal(e1["alarmes_por_acerto_nf"], lang, 1),
                        "q": formato.pct(e1["regra_boba"]["percentil_superior"], lang, 0),
                        "b": i(e1["regra_boba"]["acertados"]),
                        "y": formato.decimal(e1["regra_boba"]["alarmes_por_acerto"], lang, 1)},
        "estado_nc_teste": {"d": d(lab["data"]), "n": i(lab["empresa_anos"]), "a": lab["primeiro_exercicio"],
                          "b": lab["ultimo_exercicio"]},
        "estado_et_1": {"a": e2["exercicios"][0], "b": e2["exercicios"][-1], "c": e2["ano_das_demonstracoes_seguintes"],
                        "d": d(e2["lista_lacrada_em"]),
                        "v": e2["republicacoes_vistas_antes_do_lacre"]["por_extenso"][lang]},
        "estado_nc_candidatas": {"d": d(cand["data"]), "v": cand["por_extenso"][lang], "a": cand["primeiro_exercicio"],
                               "b": cand["ultimo_exercicio"]},
        "estado_nc_outras": {"t": outras["testes_por_extenso"][lang], "d": d(outras["data"]),
                             "v": outras["por_extenso"][lang], "a": outras["primeiro_exercicio"],
                             "b": outras["ultimo_exercicio"]},
        "estado_et_sim": {"p": formato.pct(e2["simulacao"]["as_duas_conclusoes_juntas"], lang, 0),
                          "q": formato.pct(e2["simulacao"]["com_a_regra_boba_tambem_ligada"], lang, 0)},
        "estado_et_2": {"d": d(q["avaliacao_secundaria"])},
        "estado_et_5": {"d": d(q["gabarito_parte_2"]), "f": d(q["ultimo_dia_dos_casos"])},
        "selo_prova_frase.em_teste": {"d": d(q["avaliacao_secundaria"])},
        "selo_prova_rotulo": {"s": {"pt": "Em teste", "en": "Under test"}[lang]},
        **{f"estado_datas.{k}.quando": {"d": d(q[k])} for k in q},
        **{f"estado_datas.{k}.texto": {"b": e2["exercicios"][-1], "c": e2["ano_das_demonstracoes_seguintes"]}
           for k in q},
    }  # fmt: skip


def _sem_marcacao(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"\*\*|`", "", s)).strip()


def test_textos_da_pagina_no_site_sao_os_aprovados_na_proposta_com_os_numeros_da_rota() -> None:
    pt, en = _textos("pt"), _textos("en")
    assert set(pt) == set(en) and len(pt) >= 50
    for lang, textos in (("pt", pt), ("en", en)):
        doc = _sem_marcacao(PROPOSTA[lang].read_text(encoding="utf-8"))
        valores = _valores(lang)
        for chave, texto in textos.items():
            for a, b in valores.get(chave, {}).items():
                texto = texto.replace("{" + a + "}", str(b))
            assert not re.search(r"\{\w+\}", texto.replace("{link}", "")), (lang, chave, texto)
            for pedaco in texto.split("{link}"):  # o nome da outra página vira link no site e na proposta
                assert _sem_marcacao(pedaco) in doc, (lang, chave)


def test_a_frase_ao_lado_do_selo_do_v1_bate_com_os_numeros_do_estudo_1() -> None:
    """ "Cerca de metade" e "não superou o acaso" (decisão de Roberto de 25/12/2026) saem dos JSON do estudo 1."""
    e1 = estado.numeros()["estudo_1"]
    assert 0.45 < e1["taxa_de_alerta_nao_financeiras"] < 0.55
    assert e1["acertados"] < e1["esperado_ao_acaso"]
    frase = {
        "pt": "Cerca de metade das empresas avaliadas fica em alerta, e o motor não superou o acaso no estudo 1.",
        "en": "About half of the evaluated companies are in alert, and the engine did not beat chance in study 1.",
    }
    for lang, texto in frase.items():
        assert _textos(lang)["selo_prova_v1"] == texto
        assert texto in POLITICA[lang].read_text(encoding="utf-8")


def test_textos_da_pagina_com_fraude_so_nas_frases_do_tema_sem_eua_sem_data_escrita_e_com_os_mesmos_algarismos() -> (
    None
):
    # A palavra só nas frases do tema, listadas uma a uma, cada uma na sua chave (decisão de Roberto de 25/12/2026).
    tema = json.loads((RAIZ / "web/tests/contrato/frases_do_tema.json").read_text(encoding="utf-8"))
    pt, en = _textos("pt"), _textos("en")
    for lang, textos in (("pt", pt), ("en", en)):
        sem_tema = [texto.replace(tema[lang].get(chave, "\0"), "", 1) for chave, texto in textos.items()]
        assert not re.search(r"fraude|fraud|suspeit|suspect", " ".join(sem_tema), re.I)
        juntos = " ".join(textos.values())
        assert not re.search(r"\bEUA\b|\bSEC\b|Estados Unidos|United States|\bUS\b", juntos)
        assert not re.search(r"\d{2}/\d{2}/\d{4}|\d{4}-\d{2}-\d{2}", juntos), "data escrita à mão"
    for chave in pt:
        assert re.findall(r"\d+", pt[chave]) == re.findall(r"\d+", en[chave]), chave


def test_as_frases_de_roberto_de_25_12_2026_estao_na_pagina() -> None:
    """As frases de Roberto de 25/12/2026 (as três do item 2 e, à noite, a das candidatas e a ressalva dos 24%), com os
    números, na proposta e no site."""
    frases = {
        "pt": (
            "As republicações de 2024 já eram públicas nessa data. Duas delas foram vistas em documentos públicos "
            "durante a busca de casos, antes do lacre, e nenhuma foi calculada. As de 2025 só aparecem nas "
            "demonstrações de 2026.",
            "Num teste exploratório de 25/12/2026, com 5.623 empresa-anos de 2010 a 2022, não apareceu ligação entre "
            "o alerta e as republicações que diminuem o patrimônio ou o lucro. O teste só veria um efeito grande.",
            "Pela simulação feita depois do pré-registro, mesmo que as empresas em alerta republiquem o dobro das "
            "outras, a chance de as duas conclusões saírem juntas é de 24%. Se a regra boba também tiver ligação "
            "própria com as republicações, a chance é menor: cerca de 2% quando a ligação dela é do mesmo tamanho. O "
            "mais provável é o v1 deixar de ser alerta.",
            "Num teste exploratório de 25/12/2026, a melhor de três candidatas a novo sinal não passou: em 2018 a "
            "2022, acertou menos do que um sorteio acertaria em média.",
        ),
        "en": (
            "The 2024 restatements were already public on that date. Two of them were seen in public documents during "
            "the search for cases, before the sealing, and none was computed. Those of 2025 only appear in the 2026 "
            "financial statements.",
            "In an exploratory test of 2026-12-25, with 5,623 company-years from 2010 to 2022, no link appeared "
            "between the alert and the restatements that reduce equity or net income. The test would only see a large "
            "effect.",
            "By the simulation made after the pre-registration, even if the companies in alert restate twice as often "
            "as the others, the chance that the two conclusions come out together is 24%. If the naive rule also has "
            "a link of its own with the restatements, the chance is smaller: about 2% when its link is of the same "
            "size. The most likely outcome is that v1 stops being an alert.",
            "In an exploratory test of 2026-12-25, the best of three candidates for a new signal did not pass: from "
            "2018 to 2022, it got fewer right than a random draw would get on average.",
        ),
    }
    for lang in ("pt", "en"):
        doc = PROPOSTA[lang].read_text(encoding="utf-8")
        textos, valores = _textos(lang), _valores(lang)
        chaves = ("estado_et_1", "estado_nc_teste", "estado_et_sim", "estado_nc_candidatas")
        for chave, frase in zip(chaves, frases[lang], strict=True):
            texto = textos[chave]
            for a, b in valores[chave].items():
                texto = texto.replace("{" + a + "}", str(b))
            assert frase in texto and frase in doc, (lang, chave)


def test_a_frase_aprovada_em_26_12_2026_esta_na_pagina_e_na_proposta() -> None:
    frases = {
        "pt": "Em outros dois testes exploratórios, de 26/12/2026, as três candidatas medidas também não passaram: em "
        "2018 a 2022, acertaram mais do que um sorteio acertaria em média, mas não cumpriram as condições escritas "
        "antes.",
        "en": "In two other exploratory tests, of 2026-12-26, the three candidates measured did not pass either: from "
        "2018 to 2022, they got more right than a random draw would get on average, but did not meet the conditions "
        "written beforehand.",
    }
    for lang, frase in frases.items():
        texto = _textos(lang)["estado_nc_outras"]
        for a, b in _valores(lang)["estado_nc_outras"].items():
            texto = texto.replace("{" + a + "}", str(b))
        assert texto == frase and frase in PROPOSTA[lang].read_text(encoding="utf-8"), lang
    # na página, logo depois da frase do teste anterior, na mesma seção
    pagina = (RAIZ / "web/app/estado-do-chiocca/page.tsx").read_text(encoding="utf-8")
    lugares = [pagina.index(x) for x in ("t.estado_nc_candidatas", "t.estado_nc_outras", 'id="titulo-em-teste"')]
    assert lugares == sorted(lugares)
