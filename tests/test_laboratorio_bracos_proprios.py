"""Os números da proposta dos dois braços próprios: a conta é a das simulações já aprovadas, com os últimos exercícios
do estudo 1 no lugar dos futuros. Aqui, só dados inventados e contagens já publicadas."""

from __future__ import annotations

import ast
import hashlib
import json
import re
from pathlib import Path
from typing import Any

import numpy as np
import pytest

from chiocca.base import RAIZ
from chiocca.laboratorio import registro
from chiocca.laboratorio.brasil import br_exp_003 as e3
from chiocca.laboratorio.brasil import bracos_proprios as x
from chiocca.laboratorio.brasil import simulacao_dados_novos as v1
from chiocca.laboratorio.brasil import simulacao_v2 as v2
from tests.test_laboratorio_simulacao_dados_novos import _estudo_1

TAXAS = {e3.QUEDA: 0.08, "outras": 0.02}
COBERTURA = {a: 0.95 for a in range(2010, 2023)}


def test_as_contagens_sao_as_ja_publicadas() -> None:
    p = x.publicados()
    assert (p["acontecimentos"], p["empresa_anos"]) == (139, 2947)
    assert (p["avaliadas_por_exercicio"], p["na_lista_por_exercicio"], p["de_que_exercicio"]) == (597, 60, 2022)
    assert (p["corte_de_z"], p["percentil"]) == (1.96, 2.5)
    assert 0.97 < p["cobertura"] < 1
    demora, indice = p["bracos"]["demora"], p["bracos"]["indice"]
    assert (demora["acertos"], demora["em_alerta"], demora["um_sorteio_acertaria"]) == (13, 195, 6.0)
    assert (indice["acertos"], indice["em_alerta"], indice["um_sorteio_acertaria"]) == (11, 214, 6.6)
    assert demora["acontecimentos"] == indice["acontecimentos"] == 71
    assert demora["vezes_a_chance_dos_outros"] == round((13 / 195) / (58 / 2116), 2) == 2.43
    assert indice["vezes_a_chance_dos_outros"] == round((11 / 214) / (60 / 2097), 2) == 1.8


def test_a_tabela_soma_as_listas() -> None:
    p = {"taxa": 0.05, "avaliadas_por_exercicio": 600, "na_lista_por_exercicio": 60}
    uma, tres = x.tabela(p, (1, 3))
    assert (uma["avaliadas"], uma["na_lista"], uma["correcoes_esperadas"]) == (600, 60, 30)
    assert (tres["avaliadas"], tres["na_lista"], tres["correcoes_esperadas"]) == (1800, 180, 90)
    assert (uma["um_sorteio_acertaria"], tres["um_sorteio_acertaria"]) == (3.0, 9.0)


@pytest.mark.parametrize("listas", [1, 3, 5])
def test_a_medida_pega_so_os_ultimos_exercicios(listas: int) -> None:
    d = _estudo_1(80)
    antes = v1.estrutura(d, COBERTURA, np.random.default_rng(3))
    e = x.estrutura(d, COBERTURA, listas, np.random.default_rng(3))
    de_verdade = antes.exercicio[e.exercicio.between(*e3.MEDIDA)]
    assert sorted(set(de_verdade)) == list(range(2023 - listas, 2023))
    assert e.drop(columns="exercicio").equals(antes.drop(columns="exercicio"))


def test_mais_listas_e_mais_efeito_dao_mais_chance_e_o_resultado_se_repete() -> None:
    d = _estudo_1(400)
    caso = (d, TAXAS, COBERTURA, (1.96, 2.5), (1.2,), (1.0, 4.0), (3, 5))
    opcoes: dict[str, Any] = {"simulacoes": 24, "reamostragens": 60, "semente": 5}
    r = x.simula(*caso, **opcoes)
    assert [(i["listas"], i["efeito"]) for i in r] == [(3, 1.0), (3, 4.0), (5, 1.0), (5, 4.0)]
    for nome, sem_ligacao in (("ligacao", 0.2), ("vence", 0.1)):
        sem_3, com_3, sem_5, com_5 = (i[nome] for i in r)
        assert max(sem_3, sem_5) < sem_ligacao < com_3 <= com_5
    assert all(i["vence"] <= min(i[c] for c in x.CONDICOES) for i in r)
    assert r == x.simula(*caso, **opcoes, processos=2)


def test_a_chance_de_vencer_e_a_da_simulacao_aprovada() -> None:
    """As três condições juntas são a leitura "vence" que a simulação do BR-EXP-006 dá, no mesmo sorteio."""
    d, semente = _estudo_1(300), np.random.SeedSequence(8)
    e = x.estrutura(d, COBERTURA, 5, np.random.default_rng(3))
    por_ano = {a: TAXAS for a in COBERTURA}
    c = v2.Caso((v1.SORTEADA,), (2.2,), 1.2, 1.96, 2.5)
    condicoes = v2.condicoes_do_lote(e, c, por_ano, 30, 60, semente)[:, 0]
    lidas = v2.leituras_do_lote(e, c, por_ano, 30, 60, semente)[:, 0]
    assert (condicoes[:, :3].all(axis=1) == (lidas == e3.LEITURAS.index(e3.VENCE))).all()
    assert 0 < condicoes[:, :3].all(axis=1).sum() < 30
    assert not condicoes[condicoes[:, :3].all(axis=1), 3].any()  # a quarta só é calculada quando decide


def test_o_que_so_entra_no_historico_e_o_resto_das_republicacoes() -> None:
    todas = {"empresa_anos": 1000, "reapresentou_o_itr": 150, "republicou_o_ano": 70, "tambem_republicou_o_ano": 20}
    dados = {"itr": {"com_a_republicacao_anual": {"todas": todas}}}
    assert x.outras(dados, 0.05) == pytest.approx(0.2 - 0.05)


def test_nenhuma_demonstracao_e_aberta() -> None:
    arvore = ast.parse(Path(x.__file__).read_text(encoding="utf-8"))
    importados = {a.name for n in ast.walk(arvore) if isinstance(n, ast.ImportFrom | ast.Import) for a in n.names}
    assert not importados & {"zipfile", "tabelas_cvm", "ipe", "acontecimentos", "motivos", "lacre"}


# ---- as duas páginas da proposta ----

PAGINAS = {
    "pt": RAIZ / "docs" / "laboratorio" / "brasil" / "proposta-dos-bracos.md",
    "en": RAIZ / "docs" / "en" / "lab" / "brazil" / "own-arms-proposal.md",
}
FILA = {"pt": RAIZ / "docs" / "laboratorio-brasil.md", "en": RAIZ / "docs" / "en" / "brazil-lab.md"}
DATAS = {1: ("30/04/2028", "2028-04-30"), 3: ("30/04/2030", "2030-04-30"), 5: ("30/04/2032", "2032-04-30")}
IDIOMAS = pytest.mark.parametrize("lang", ["pt", "en"])


def _json() -> dict[str, Any]:
    r: dict[str, Any] = json.loads(x.DESTINO.read_text(encoding="utf-8"))
    return r


def _faixa(valores: list[float], lang: str) -> str:
    menor, maior = round(100 * min(valores)), round(100 * max(valores))
    return f"{menor}%" if menor == maior else f"{menor}% {'a' if lang == 'pt' else 'to'} {maior}%"


def _n(v: float, casas: int, lang: str) -> str:
    s = f"{v:,.{casas}f}"
    return s.translate(str.maketrans(",.", ".,")) if lang == "pt" else s


def test_o_json_e_o_do_codigo_e_das_contagens_publicadas() -> None:
    r, p = _json(), x.publicados()
    assert r["publicados"] == json.loads(json.dumps(p)) and r["tabela"] == x.tabela(p)
    assert (r["semente"], r["simulacoes"], r["reamostragens"]) == (20261227, 2000, 1000)
    assert r["quem_ja_teve_tem_quantas_vezes_a_chance"] == [round(v1.persistencia_anual(), 2), v1.OUTRA_PERSISTENCIA]
    efeitos = [1.0, *(b["vezes_a_chance_dos_outros"] for b in p["bracos"].values())]
    persistencias = r["quem_ja_teve_tem_quantas_vezes_a_chance"]
    esperadas = [(q, y, f) for q in x.LISTAS for y in persistencias for f in efeitos]
    assert [(i["listas"], i["persistencia"], i["efeito"]) for i in r["linhas"]] == esperadas


@IDIOMAS
def test_cada_numero_da_proposta_sai_do_json(lang: str) -> None:
    r, texto = _json(), PAGINAS[lang].read_text(encoding="utf-8")
    p, pt = r["publicados"], lang == "pt"
    demora, indice = p["bracos"]["demora"], p["bracos"]["indice"]

    def chance(listas: int, efeito: float, leitura: str) -> str:
        return _faixa([i[leitura] for i in r["linhas"] if (i["listas"], i["efeito"]) == (listas, efeito)], lang)

    for i in r["tabela"]:
        celulas = [chance(i["listas"], b["vezes_a_chance_dos_outros"], c)
                   for b in (demora, indice) for c in ("ligacao", "vence")]  # fmt: skip
        data = DATAS[i["listas"]][0 if pt else 1]
        assert f"| {i['listas']} | {data} | {i['correcoes_esperadas']} | {' | '.join(celulas)} |" in texto
    assert len([x for x in texto.splitlines() if x.startswith("| ")]) == 2 + len(x.LISTAS)
    d, k = demora, indice
    frases = {
        "pt": [
            f"acertou {d['acertos']} das {d['acontecimentos']} correções de trimestres em {d['em_alerta']} alertas",
            f"o índice de pesos iguais, {k['acertos']} em {k['em_alerta']}",
            f"Um sorteio acertaria {_n(d['um_sorteio_acertaria'], 1, lang)} e {_n(k['um_sorteio_acertaria'], 1, lang)}",
            f"supõe {p['avaliadas_por_exercicio']} companhias avaliadas e {p['na_lista_por_exercicio']} na lista",
            f"{_n(100 * p['taxa'], 2, lang)}% de correções, como em 2010 a 2016 ({p['acontecimentos']} em "
            f"{_n(p['empresa_anos'], 0, lang)} empresa-anos)",
            f"tiveram {_n(d['vezes_a_chance_dos_outros'], 1, lang)} vezes a chance das outras",
            f"as da lista do índice, {_n(k['vezes_a_chance_dos_outros'], 1, lang)} vez",
            f"com o corte de {_n(p['corte_de_z'], 2, lang)}",
            f"tem de {_n(min(r['quem_ja_teve_tem_quantas_vezes_a_chance']), 1, lang)} a "
            f"{_n(max(r['quem_ja_teve_tem_quantas_vezes_a_chance']), 0, lang)} vezes a chance dos outros",
            f"em cerca de {chance(5, 1.0, 'ligacao')} das vezes",
        ],
        "en": [
            f"hit {d['acertos']} of the {d['acontecimentos']} corrections of quarters in {d['em_alerta']} alerts",
            f"the equal-weights index, {k['acertos']} in {k['em_alerta']}",
            f"A draw would hit {_n(d['um_sorteio_acertaria'], 1, lang)} and {_n(k['um_sorteio_acertaria'], 1, lang)}",
            f"assumes {p['avaliadas_por_exercicio']} evaluated companies and {p['na_lista_por_exercicio']} on each",
            f"{_n(100 * p['taxa'], 2, lang)}% of corrections, as in 2010 to 2016 ({p['acontecimentos']} in "
            f"{_n(p['empresa_anos'], 0, lang)} company-years)",
            f"had {_n(d['vezes_a_chance_dos_outros'], 1, lang)} times the others' chance",
            f"those on the index's list, {_n(k['vezes_a_chance_dos_outros'], 1, lang)} times",
            f"with the {_n(p['corte_de_z'], 2, lang)} cut",
            f"has {_n(min(r['quem_ja_teve_tem_quantas_vezes_a_chance']), 1, lang)} to "
            f"{_n(max(r['quem_ja_teve_tem_quantas_vezes_a_chance']), 0, lang)} times the others' chance",
            f"about {chance(5, 1.0, 'ligacao')} of the time",
        ],
    }
    assert not [f for f in frases[lang] if f not in texto]
    congelado = x.ficha_br.PASTA / "congelados" / "indice_de_pesos_aprendidos.json"
    assert f"`{hashlib.sha256(congelado.read_bytes()).hexdigest()[:12]}…`" in texto


@IDIOMAS
def test_a_proposta_diz_que_nada_esta_decidido(lang: str) -> None:
    texto, fila = PAGINAS[lang].read_text(encoding="utf-8"), FILA[lang].read_text(encoding="utf-8")
    nada = {"pt": "Nada aqui está decidido, e nada roda por causa dela.",
            "en": "Nothing here is decided, and nothing runs because of it."}  # fmt: skip
    assert nada[lang] in texto and registro.ROTULO[lang] in texto
    assert f"({'laboratorio/brasil' if lang == 'pt' else 'lab/brazil'}/{PAGINAS[lang].name})" in fila
    alvos = re.findall(r"\]\(([^)#\s]+)\)", texto)
    assert alvos and all((PAGINAS[lang].parent / a).resolve().is_file() for a in alvos)
