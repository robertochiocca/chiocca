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
    assert n["estudo_2"] == {"exercicios": [2024, 2025], "ano_das_demonstracoes_seguintes": 2026,
                             "lista_lacrada_em": _json(estado.LISTA_LACRADA)["calculada_em"]}  # fmt: skip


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
    e1, e2 = n["estudo_1"], n["estudo_2"]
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
        "estado_et_1": {"a": e2["exercicios"][0], "b": e2["exercicios"][-1], "c": e2["ano_das_demonstracoes_seguintes"],
                        "d": d(e2["lista_lacrada_em"])},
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
