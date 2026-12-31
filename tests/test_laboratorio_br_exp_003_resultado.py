"""O resultado do BR-EXP-003, versão 2: os documentos e o relatório curto iguais aos gerados, em PT e EN, a fila e o
roadmap com os números do JSON, e a republicação anual de 2018 a 2022 gasta (decisão de Roberto de 25/12/2026)."""

from __future__ import annotations

import ast
import copy
import json
import re
from pathlib import Path
from typing import Any

import pytest

from chiocca.base import RAIZ
from chiocca.laboratorio import ficha_br, registro, reserva_br, saida
from chiocca.laboratorio.brasil import br_exp_003 as x
from chiocca.laboratorio.brasil import br_exp_003_textos as textos
from tests.test_laboratorio_br_exp_003 import sem_a_ressalva
from tests.test_v2_docs import numeros

EXECUCAO = "eb918c3b9359a588db3b725762c39b644d378fbb"  # o commit da ficha aprovada, já no GitHub quando rodou
FILA = {"pt": RAIZ / "docs" / "laboratorio-brasil.md", "en": RAIZ / "docs" / "en" / "brazil-lab.md"}
ROADMAP = {"pt": RAIZ / "docs" / "roadmap.md", "en": RAIZ / "docs" / "en" / "roadmap.md"}


@pytest.fixture(scope="module")
def res() -> Any:
    return json.loads((ficha_br.RESULTADOS / f"{x.ID}-v{x.VERSAO}.json").read_text(encoding="utf-8"))


def _quedas(res: Any, parte: str) -> dict[str, Any]:
    celulas = res["escolha" if parte == "escolha" else "medida"]["medidas"]["celulas"]
    return {c["regra"]: c for c in celulas if c["desfecho"] == "queda"}


def test_o_resultado_e_o_da_ficha_aprovada_e_rodou_uma_vez(res: Any) -> None:
    assert saida.problemas(res) == [] and res["usa_desfecho"]
    assert res["execucao"]["commit"] == EXECUCAO
    ficha = registro.le(ficha_br.PASTA / f"{x.ID}-v{x.VERSAO}.json")
    assert (res["execucao"]["semente"], res["execucao"]["reamostragens"]) == (ficha["semente"], ficha["reamostragens"])
    assert {k: v["sha256"] for k, v in res["execucao"]["entradas"].items()} == ficha_br.entradas_vigentes(ficha)
    logs = sorted(p.name for p in ficha_br.RESULTADOS.glob(f"{x.ID}-*.log"))
    assert logs == ["BR-EXP-003-v2-execucao-2026-12-25.log"]
    log = (ficha_br.RESULTADOS / logs[0]).read_text(encoding="utf-8").splitlines()
    assert log == [
        "BR-EXP-003: a escolhida em 2010 a 2016 é r2a; a medida única, só dela",
        "BR-EXP-003: resultado gravado em docs/laboratorio/brasil/resultados/BR-EXP-003-v2.json",
        "EXIT 0",
    ]


def test_a_leitura_e_a_escrita_antes(res: Any) -> None:
    condicoes = list(res["condicoes"].values())
    assert res["leitura"] == x.leitura(*condicoes) == x.NENHUMA
    escolhas = _quedas(res, "escolha")
    assert res["escolha"]["escolhida"] == max(x.CANDIDATAS, key=lambda c: escolhas[c]["precisao"]) == "r2a"
    # só a escolhida e as duas regras a vencer foram medidas em 2018 a 2022
    assert set(_quedas(res, "medida")) == {"r2a", *x.A_VENCER}


def test_documento_e_relatorio_curto_iguais_aos_gerados_em_pt_e_en(res: Any) -> None:
    for gera, destinos in ((x.documento, x.DOCUMENTOS), (x.relatorio, x.RELATORIOS)):
        for lang, destino in destinos.items():
            texto = gera(res, lang)
            assert destino.read_text(encoding="utf-8") == texto, destino.name
            assert sem_a_ressalva(texto, lang) == [] and not re.search("fraud", texto, re.IGNORECASE)
            assert not re.search(r"\bnan\b|\bNone\b|[{}]|cd_cvm", texto), destino.name
        assert numeros(gera(res, "pt"), "pt") == numeros(gera(res, "en"), "en")


def test_o_que_a_mascara_esconde_nao_sai(res: Any) -> None:
    for parte in ("escolha", "medida"):
        for c in res["escolha" if parte == "escolha" else "medida"]["medidas"]["celulas"]:
            if c["eventos_em_alerta"] in (None, "menos de 5"):
                assert all(c[k] is None for k in ("precisao", "alarmes_por_acerto", "parte_dos_eventos")), c["regra"]
    m = res["medida"]
    assert m["dentro_dos_decis"]["dr"] is None and m["contra"]["historico"]["diferenca"] is None


def test_os_acertos_esperados_a_mao(res: Any) -> None:
    # 100 empresa-anos, 10 em alerta e 20 eventos: no sorteio, 2; com o dobro, 20 × 20/110
    assert textos.acertos_esperados(100, 10, 20, 1) == pytest.approx(2)
    assert textos.acertos_esperados(100, 10, 20, 2) == pytest.approx(20 * 20 / 110)
    c = _quedas(res, "medida")["r2a"]
    assert textos.acertos_esperados(c["empresa_anos"], c["em_alerta"], c["eventos"], 1) == pytest.approx(
        c["em_alerta"] * c["taxa_de_base"]
    )


def test_as_limitacoes_achadas_depois_do_resultado(res: Any) -> None:
    """Decisões de Roberto de 25/12/2026: o estoque comprado a prazo entra duas vezes na D1, e 2012 concentra as
    republicações. A ficha aprovada e o resultado não mudam."""
    # R$ 100 a mais de estoque, comprados a prazo: fornecedores + 100, com o mesmo lucro, caixa e custo
    partes = textos.estoque_a_prazo()
    assert partes == {"J": 0.0, "F": 100.0, "R": 0.0, "L": 100.0} and sum(partes.values()) == 200.0
    d = json.loads((RAIZ / "docs" / "republicacoes_numeros.json").read_text(encoding="utf-8"))
    por = d["contagem"]["por_exercicio"]
    outros = [v["republicacoes"] for a, v in por.items() if a != "2012"]
    n = textos.republicacoes_de_2012()
    assert n == {"de_2012": 60, "todas": 275, "menor": min(outros), "maior": max(outros)}
    frases = {
        "pt": ("F = 100 e L = 100, ou seja, 200", "2012 tem 60 das 275 republicações; os outros têm de 11 a 25"),
        "en": ("F = 100 and L = 100, that is, 200", "2012 has 60 of the 275 restatements; the others have 11 to 25"),
    }
    for lang, esperadas in frases.items():
        texto = x.relatorio(res, lang)
        assert all(f in texto for f in esperadas), lang
    # a causa de 2012, conferida depois nas notas explicativas (complemento de Roberto de 25/12/2026, item 1)
    anual = json.loads((RAIZ / "docs" / "motivos_numeros.json").read_text(encoding="utf-8"))
    anual = anual["numero_corrigido"]["conjuntos"]["anual_2010_2016"]
    quedas, por_norma = anual["casos_por_exercicio"]["2012"], anual["por_exercicio"]["2012"]["norma_ou_politica_nova"]
    assert textos.quedas_de_2012() == {"quedas": quedas, "por_norma": por_norma}
    conferida = {
        "pt": (f"das {quedas} quedas desse exercício, {por_norma} têm como única razão uma norma", "motivos.md"),
        "en": (f"of that fiscal year's {quedas} falls, {por_norma} have a new accounting standard", "reasons.md"),
    }
    for lang, esperadas in conferida.items():
        texto = x.relatorio(res, lang)
        assert all(f in texto for f in esperadas) and not re.search("causa provável|likely cause", texto), lang
    # a ficha aprovada continua com a frase, porque só muda por emenda
    ficha = (ficha_br.PASTA / f"{x.ID}-v{x.VERSAO}.md").read_text(encoding="utf-8")
    assert "Cada real entra uma vez só" in ficha


def test_o_relatorio_so_sai_se_as_afirmacoes_valerem_no_resultado(res: Any) -> None:
    assert textos.premissas_da_leitura(res) == []
    outro = copy.deepcopy(res)
    [c] = [c for c in outro["medida"]["medidas"]["celulas"] if (c["regra"], c["desfecho"]) == ("historico", "queda")]
    c["precisao"] = 0.09
    assert textos.premissas_da_leitura(outro) == ["em 2018 a 2022 o histórico acertou menos que o sorteio"]
    with pytest.raises(ValueError, match="acertou menos que o sorteio"):
        x.relatorio(outro, "pt")


@pytest.mark.parametrize("lang", ["pt", "en"])
def test_a_fila_e_o_roadmap_dizem_o_resultado_com_os_numeros_do_json(res: Any, lang: str) -> None:
    medida = _quedas(res, "medida")
    r2a, historico = medida["r2a"], medida["historico"]
    por_cento = {k: f"{100 * v:.2f}%" for k, v in (("h", historico["precisao"]), ("s", r2a["taxa_de_base"]))}
    if lang == "pt":
        por_cento = {k: v.replace(".", ",") for k, v in por_cento.items()}
    fila = FILA[lang].read_text(encoding="utf-8")
    bloco = re.split(r"\n(?=- |\n|#)", fila.split("\n- **BR-EXP-003 · ")[1])[0]
    frases = {
        "pt": (f"pôs {r2a['em_alerta']} empresa-anos em alerta e acertou menos de 5 das {r2a['eventos']} quedas",
               f"acertou {historico['eventos_em_alerta']} com {historico['em_alerta']} alertas, menos que um sorteio "
               f"({por_cento['h']} contra {por_cento['s']})", "o v3 não parte da R2a, e espera os dados novos",
               "(laboratorio/brasil/resultados/BR-EXP-003-v2.md)", "(laboratorio/brasil/relatorios/BR-EXP-003-v2.md)"),
        "en": (f"put {r2a['em_alerta']} company-years in alert and hit fewer than 5 of the {r2a['eventos']} falls",
               f"hit {historico['eventos_em_alerta']} with {historico['em_alerta']} alerts, less than a draw "
               f"({por_cento['h']} against {por_cento['s']})", "v3 does not start from R2a, and waits for the new data",
               "(lab/brazil/results/BR-EXP-003-v2.md)", "(lab/brazil/reports/BR-EXP-003-v2.md)"),
    }[lang]  # fmt: skip
    assert all(f in bloco for f in frases)
    frase = {
        "pt": "a melhor de três candidatas não venceu a regra boba nem o histórico de republicações",
        "en": "the best of three candidates beat neither the naive rule nor the restatement history",
    }
    assert frase[lang] in ROADMAP[lang].read_text(encoding="utf-8")


def _chamadas(p: Path) -> set[str]:
    nos = ast.walk(ast.parse(p.read_text(encoding="utf-8")))
    return {ast.unparse(n.func) for n in nos if isinstance(n, ast.Call)}


def test_a_republicacao_anual_de_2018_a_2022_esta_gasta() -> None:
    """Item 4d da decisão de Roberto de 25/12/2026: nenhum outro sinal é medido contra ela. No laboratório, só os dois
    experimentos que já mediram a leem. Fora da própria contagem, a leitura versionada só é chamada pela reserva e pela
    contagem dos dados novos, que não importa alerta nem sinal (`test_nenhum_alerta_sinal_ou_candidata_e_cruzado`): ela
    só mede quanto as reapresentações do ITR repetem as republicações anuais (item 5e). A leitura dos motivos
    (complemento de 25/12/2026, item 2) compara só os exercícios de 2010 a 2016, sem alerta nem sinal
    (`test_a_republicacao_anual_so_e_comparada_nos_anos_do_aprendizado`). A tabela dos acontecimentos das fichas
    BR-EXP-006 a BR-EXP-008 a usa para tirar da conta quem republicou o ano e para o histórico; de 2018 a 2022, ela não
    diz se o número caiu ou subiu (`test_da_republicacao_anual_gasta_so_sai_quem_republicou`). A leitura dos dois braços
    do Brasil (`chiocca/dois_bracos/leitura.py`, escrita em 28/12/2026) mede as correções dos exercícios de 2026 em
    diante; as de antes só entram no histórico de republicações, e a tabela dela só tem as companhias das listas
    (tests/test_dois_bracos_leitura.py)."""
    pasta = RAIZ / "chiocca" / "laboratorio"
    leem = sorted(p.stem for p in pasta.rglob("*.py") if any("le_republicacoes" in c for c in _chamadas(p)))
    assert leem == list(reserva_br.JA_MEDIRAM_A_REPUBLICACAO_ANUAL) == ["br_exp_002", "br_exp_003"]
    direto = sorted(p.relative_to(RAIZ).as_posix() for p in (RAIZ / "chiocca").rglob("*.py")
                    if _chamadas(p) & {"republicacoes.empresa_anos", "republicacoes.compara"})  # fmt: skip
    assert direto == ["chiocca/dois_bracos/leitura.py", "chiocca/laboratorio/reserva_br.py",
                      "chiocca/v2/acontecimentos.py", "chiocca/v2/dados_novos.py", "chiocca/v2/motivos.py"]  # fmt: skip
    gasta = {
        "pt": "**A republicação anual de 2018 a 2022 está gasta** (decisão de Roberto de 25/12/2026)",
        "en": "**The annual restatement of 2018 to 2022 is spent** (Roberto's decision of 2026-12-25)",
    }
    for lang, frase in gasta.items():
        assert frase in FILA[lang].read_text(encoding="utf-8"), lang
        assert frase in x.RELATORIOS[lang].read_text(encoding="utf-8"), lang
