"""O rascunho do pré-registro da confirmação dos EUA (pedido de Roberto de 07/12/2026; nada congelado nem carimbado): os
números que saem de arquivos versionados, nas duas línguas, e os SHA-256 da tabela das definições (seção 4)."""

from __future__ import annotations

import hashlib
import json
import math
import re
import subprocess
from pathlib import Path
from typing import Any

import pytest

from chiocca.base import RAIZ

PT = RAIZ / "docs" / "pre-registro-confirmacao-eua-rascunho.md"
EN = RAIZ / "docs" / "en" / "us-confirmation-preregistration-draft.md"
RESULTADOS = RAIZ / "docs" / "laboratorio" / "resultados"
LINHA = re.compile(r"^\| [^|\n]+ \| `([^`]+)` \| `([0-9a-f]{7})` \| `([0-9a-f]{64})` \|$", re.M)


def _json(caminho: Path) -> Any:
    return json.loads(caminho.read_text(encoding="utf-8"))


def _num(x: float, casas: int, lingua: str) -> str:
    s = f"{x:,.{casas}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".") if lingua == "pt" else s


def _textos() -> dict[str, str]:
    return {"pt": PT.read_text(encoding="utf-8"), "en": EN.read_text(encoding="utf-8")}


def test_rascunho_marcado_nas_duas_linguas_e_sem_a_palavra_proibida() -> None:
    t = _textos()
    assert "**Rascunho, não registrado: nada aqui está congelado nem carimbado.**" in t["pt"]
    assert "**Draft, not registered: nothing here is frozen or stamped.**" in t["en"]
    # a única exceção: o título e o endereço do artigo que Roberto mandou citar (item 10b da decisão de 25/12/2026)
    citado = ("Detecting Accounting Fraud with AI.", "/papers/detecting-accounting-fraud-with-ai.pdf")
    for texto in t.values():
        assert [texto.count(x) for x in citado] == [1, 1]
        for x in citado:
            texto = texto.replace(x, "")
        assert not re.search(r"fraud", texto, re.I)
        assert "31/03/2027" in texto or "2027-03-31" in texto


def test_empresa_anos_planejadas_do_resultado_registrado() -> None:
    por_exercicio = _json(RAIZ / "docs" / "eua_resultado.json")["por_exercicio"]
    planejadas = sum(por_exercicio[str(a)]["avaliadas_v1"] for a in range(2020, 2025))
    for lingua, texto in _textos().items():
        assert f"**{_num(planejadas, 0, lingua)}**" in texto


def test_fatores_fronteiras_e_poder_dos_resultados_do_laboratorio() -> None:
    cal = _json(RESULTADOS / "PODER-CALIBRACAO-v1.json")
    seq = _json(RESULTADOS / "PODER-SEQUENCIAL-v1.json")
    r2a = [c for c in _json(RESULTADOS / "PODER-R2A-v1.json")["desenhos"]["celulas"] if len(c["exercicios"]) == 5]
    familia = {c["moldura"]: c["familias"]["c1_r2a"] for c in r2a}
    of = seq["fronteiras"]["obrien_fleming"]
    for lingua, texto in _textos().items():
        for v in cal["escala_da_calibracao"].values():
            assert f"**{_num(round(v, 2), 2, lingua)}**" in texto
            assert _num(v, 4, lingua) in texto
        assert _num(seq["fracao_de_informacao_planejada"], 3, lingua) in texto
        assert _num(of["c1"], 3, lingua) in texto and _num(of["c2"], 3, lingua) in texto
        calibrado = cal["com_efeito"]["calibrado"]
        assert _num(100 * calibrado["obrien_fleming"]["taxa"], 1, lingua) + "%" in texto
        assert _num(100 * calibrado["obrien_fleming_intermediaria"]["taxa"], 1, lingua) + "%" in texto
        assert _num(100 * cal["sem_efeito_calibrado"]["obrien_fleming"]["taxa"], 1, lingua) + "%" in texto
        for moldura in ("2011_2024", "2018_2024"):
            assert f"{100 * familia[moldura]['alguma']:.0f}%" in texto
            assert _num(100 * familia[moldura]["alguma_sem_efeito"], 1, lingua) + "%" in texto


def _registro_dos_eua() -> dict[str, str]:
    reg = _json(RAIZ / "docs" / "eua_codigo_congelado.json")
    out: dict[str, str] = {}
    for valor in reg.values():
        if isinstance(valor, dict):
            out.update({k: v for k, v in valor.items() if isinstance(v, str) and re.fullmatch(r"[0-9a-f]{64}", v)})
    return out


def test_sha256_da_tabela_das_definicoes() -> None:
    t = _textos()
    linhas = LINHA.findall(t["pt"])
    assert len(linhas) == 14
    assert LINHA.findall(t["en"]) == linhas
    registro = _registro_dos_eua()
    conferidas = 0
    for caminho, commit, sha in linhas:
        r = subprocess.run(["git", "show", f"{commit}:{caminho}"], cwd=RAIZ, capture_output=True)
        if r.returncode == 0:
            assert hashlib.sha256(r.stdout).hexdigest() == sha, caminho
            conferidas += 1
        elif caminho in registro:  # sem o histórico (o CI clona raso): pelo registro congelado do estudo dos EUA
            assert registro[caminho] == sha, caminho
            conferidas += 1
        elif caminho == "docs/eua_codigo_congelado.json":
            assert hashlib.sha256((RAIZ / caminho).read_bytes()).hexdigest() == sha
            conferidas += 1
    if conferidas < len(linhas):
        pytest.skip(f"{len(linhas) - conferidas} linhas sem o commit no clone (só o histórico completo as confere)")


def _secao(texto: str, titulo: str) -> str:
    i = texto.index(titulo)
    fim = texto.find("\n## ", i + 1)
    return texto[i : fim if fim >= 0 else len(texto)]


TITULOS = {
    "pt": ("## 7. Limitações herdadas do estudo registrado", "## 8. Calendário (g)",
           "## 9. Plano do código da confirmação", "## 10. Decisões de Roberto de 08/12/2026"),
    "en": ("## 7. Limitations inherited from the registered study", "## 8. Calendar (g)",
           "## 9. Plan for the confirmation code", "## 10. Roberto's decisions of 2026-12-08"),
}  # fmt: skip
FRASE_ORIGINAL = (
    '"Decisão: a correção de escala vale só para a pergunta principal. As secundárias {C1, R2a} usam o erro do '
    'bootstrap sem fator."'
)


def test_secoes_na_ordem_e_as_12_decisoes_de_08_12() -> None:
    """Decisões de Roberto de 08/12/2026: a seção das limitações herdadas antes do calendário, a seção 10 com as 12
    decisões e o que foi escolhido, e nenhuma decisão ainda em aberto."""
    for lingua, texto in _textos().items():
        posicoes = [texto.index(t) for t in TITULOS[lingua]]
        assert posicoes == sorted(posicoes)
        assert texto.index("## 6. ") < posicoes[0]
        decisoes = _secao(texto, TITULOS[lingua][3])
        assert re.findall(r"^(\d+)\. \*\*", decisoes, re.M) == [str(i) for i in range(1, 13)]
        assert "Recomendação" not in texto and "Recommendation" not in texto
        assert "### 9.2 " in texto and "### 8.2 " not in texto


def test_correcao_da_frase_do_erro_sem_apagar_a_original() -> None:
    t = _textos()
    for lingua, texto in t.items():
        secao_1_2 = texto[texto.index("### 1.2 ") : texto.index("### 1.3 ")]
        assert FRASE_ORIGINAL in secao_1_2
        assert "08/12/2026" in secao_1_2 or "2026-12-08" in secao_1_2
    assert "na C1, o erro pela linearização (sanduíche, agrupado por companhia)" in t["pt"]
    assert "no R2a, o erro do bootstrap por companhia que refaz os decis" in t["pt"]
    assert "for C1, the linearization error (sandwich, clustered by company)" in t["en"]
    assert "for R2a, the bootstrap error by company that recomputes the deciles" in t["en"]


def test_limitacoes_herdadas_com_os_numeros_registrados_depois_do_resultado() -> None:
    """Seção 7: as ressalvas EUA-06e, EUA-03, EUA-02 e EUA-01, com os números do JSON das contagens depois do
    resultado (docs/eua_depois_do_resultado_contagens.json) e a frase de que as contagens não são teste."""
    c = _json(RAIZ / "docs" / "eua_depois_do_resultado_contagens.json")
    e, v1 = c["e_passivo_e_repetidas"], c["composicao_do_v1"]
    numeros = [
        (e["regra_do_passivo_total"]["diferenca_sem_minoritarios"], 0),
        (e["nao_financeiras_na_amostra"], 0),
        (e["reserva_sem_minoritarios_com_minoritarios_em_outra_tag"], 0),
        (100 * v1["mscore_calculavel"] / v1["nao_financeiras"], 1),
        (v1["em_alerta_v1"], 0),
        (v1["so_dpo"], 0),
        (v1["so_juro"], 0),
        (v1["so_mscore"], 0),
        (v1["mais_de_um"], 0),
    ]
    assert v1["so_dpo"] + v1["so_juro"] + v1["so_mscore"] + v1["mais_de_um"] == v1["em_alerta_v1"]
    for lingua, texto in _textos().items():
        secao = _secao(texto, TITULOS[lingua][0])
        for codigo in ("EUA-06e", "EUA-03", "EUA-02", "EUA-01"):
            assert f"({codigo})" in secao
        for x, casas in numeros:
            assert _num(x, casas, lingua) in secao, (lingua, x)
        assert ("nenhuma é teste, e nenhuma muda as perguntas" in secao) or (
            "none is a test, and none changes the questions" in secao
        )


REFERENCIAS_DAS_LIMITACOES = {
    "karpoff": "Karpoff, J. M., Koester, A., Lee, D. S. {e} Martin, G. S. (2017). Proxies and Databases in Financial "
    "Misconduct Research. *The Accounting Review* 92(6):129-163. DOI `10.2308/accr-51766`.",
    "hribar": "Hribar, P. {e} Collins, D. W. (2002). Errors in estimating accruals: implications for empirical "
    "research. *Journal of Accounting Research* 40(1):105-134.",
    "dyck": "Dyck, A., Morse, A. {e} Zingales, L. (2024). How pervasive is corporate fraud? *Review of Accounting "
    "Studies* 29(1):736-769. DOI `10.1007/s11142-022-09738-5`.",
}


def test_limitacoes_do_desfecho_e_das_medidas_do_plano_de_09_12() -> None:
    """Plano de Roberto de 09/12/2026, item 2: na seção 7, só texto, o desfecho como proxy de uma declaração (Karpoff et
    al., 2017), os negativos com casos não descobertos (Dyck, Morse e Zingales), a ressalva da descoberta entre as
    empresas em dificuldade e o TATA com Hribar e Collins (2002). O TATA do código congelado é pelo fluxo de caixa, e o
    caixa operacional do mapa congelado começa pelo total: o texto diz isso, e o teste confere no código. As referências
    com o título sem a palavra proibida ficam no rascunho; a de Dyck, Morse e Zingales, na lista do laboratório."""
    import inspect

    from chiocca.eua import mapa
    from chiocca.sinais import mscore

    fonte = inspect.getsource(mscore.tata)
    assert 'conta(t, "lucro_operacoes_continuadas") - conta(t, "caixa_operacional")' in fonte
    assert 'conta(t, "ativo_total")' in fonte
    assert mapa.FLUXO["caixa_operacional"][0] == "NetCashProvidedByUsedInOperatingActivities"
    frases = {
        "pt": ("**As limitações do desfecho e das medidas (plano de Roberto de 09/12/2026).**",
               "nenhuma muda as perguntas, as definições, as fronteiras nem o código congelado, e nenhuma é testada",
               "não de má conduta financeira", "Karpoff, Koester, Lee e Martin (2017)", "Audit Analytics",
               "Dyck, Morse e Zingales (2024", "é um piso", "(ressalva de interpretação, não um teste)",
               "Hribar e Collins (2002)", "pela demonstração dos fluxos de caixa, e não pelo balanço",
               "aquisições, operações descontinuadas e conversão cambial", "sem mudança no código congelado",
               "leitura nossa"),
        "en": ("**The limitations of the outcome and of the measures (Roberto's plan of 2026-12-09).**",
               "none changes the questions, the definitions, the boundaries or the frozen code, and none is tested",
               "not for financial misconduct", "Karpoff, Koester, Lee and Martin (2017)", "Audit Analytics",
               "Dyck, Morse and Zingales (2024", "is a floor", "(an interpretation caveat, not a test)",
               "Hribar and Collins (2002)", "from the cash flow statement, not from the balance sheet",
               "acquisitions, discontinued operations and currency translation", "with no change to the frozen code",
               "our reading"),
    }  # fmt: skip
    numeros = {"pt": ("1.243", "109 a 1.008 dias", "2,6% a 42,6%", "13% a 61%"),
               "en": ("1,243", "109 to 1,008 days", "2.6% to 42.6%", "13% to 61%")}  # fmt: skip
    lab = {"pt": RAIZ / "docs" / "laboratorio-eua.md", "en": RAIZ / "docs" / "en" / "us-lab.md"}
    for lingua, texto in _textos().items():
        secao = _secao(texto, TITULOS[lingua][0])
        for frase in (*frases[lingua], *numeros[lingua]):
            assert frase in secao, (lingua, frase)
        itens = re.findall(r"^- \*\*\(([a-z])\) ", secao, re.M)
        assert itens == list("abcdefghij")
        assert "`chiocca/sinais/mscore.py`" in secao and "`NetCashProvidedByUsedInOperatingActivities`" in secao
        e = "e" if lingua == "pt" else "and"
        referencias = _secao(texto, "## 11. ")
        for chave in ("karpoff", "hribar"):
            assert "- " + REFERENCIAS_DAS_LIMITACOES[chave].format(e=e) in referencias, (lingua, chave)
        assert "Dyck" not in referencias
        lista = _secao(lab[lingua].read_text(encoding="utf-8"), "## 11. ")
        assert "- " + REFERENCIAS_DAS_LIMITACOES["dyck"].format(e=e) in lista


def test_decisoes_de_08_12_sobre_o_codigo_escritas_cada_uma_no_seu_lugar() -> None:
    """Resposta de Roberto de 08/12/2026 (madrugada): Holm com um p ausente (seção 1.2), as interpretações aceitas, cada
    uma no seu lugar, as duas regras dos downloads e a trava dos 68 trimestres (seção 2) e os caminhos (seção 6), com
    os números e os caminhos tirados do código da confirmação."""
    from statistics import NormalDist

    from chiocca.confirmacao_eua import analises, decisao, relatorio, reserva
    from chiocca.eua import fsds, sec

    def rel(p: Path) -> str:
        return p.relative_to(RAIZ).as_posix()

    assert len(fsds.TRIMESTRES) == 68 and decisao.BONFERRONI == decisao.ALFA / 2
    frases = {
        "pt": {"0. ": [f'uma contagem de 1 a 4 aparece como "{relatorio.MENOS_DE_5}"',
                       'o zero aparece como 0 ("nenhuma"',
                       "fica ausente só quando o numerador vai de 1 a 4", "com numerador 0 a taxa é 0",
                       "um zero não identifica nenhuma companhia"],
               "1.2": ["(Bonferroni para a família de 2)", "relatada como não calculada"],
               "1.3": ["DR ± 1,96 × o erro do bootstrap por companhia que refaz os decis", "ausência dos dois"],
               "2. ": ["68 trimestres até 2025q4", "o cálculo para, e isso vai para os desvios", "baixado em outro dia",
                       "data/eua/confirmacao/<análise>/dff.csv", "só as datas de entrega deles"],
               "5. ": ["sem abrir o conteúdo", "Um trimestre ainda não publicado", "e 1 na final"],
               "6. ": ["criado vazio no congelamento", "Nenhum desses arquivos é criado antes do congelamento"]},
        "en": {"0. ": ['a count from 1 to 4 is shown as "fewer than 5"', 'zero is shown as 0 ("none"',
                       "left out only when its numerator is from 1 to 4", "with a numerator of 0 the rate is 0",
                       "a zero identifies no company"],
               "1.2": ["(Bonferroni for the family of 2)", "reported as not calculated"],
               "1.3": ["RD ± 1.96 × the error of the bootstrap by company that recomputes the deciles",
                       "both are absent"],
               "2. ": ["68 quarters up to 2025q4", "the calculation stops, and this goes into the deviations",
                       "downloaded on another day", "data/eua/confirmacao/<analysis>/dff.csv",
                       "only their filing dates"],
               "5. ": ["without opening the content", "A quarter not yet published", "and 1 at the final"],
               "6. ": ["created empty at the freeze", "None of these files is created before the freeze"]},
    }  # fmt: skip
    for lingua, texto in _textos().items():
        secoes = {
            "0. ": _secao(texto, "## 0. "),
            "1.2": texto[texto.index("### 1.2 ") : texto.index("### 1.3 ")],
            "1.3": texto[texto.index("### 1.3 ") : texto.index("## 2. ")],
            "2. ": _secao(texto, "## 2. "),
            "3. ": _secao(texto, "## 3. "),
            "5. ": _secao(texto, "## 5. "),
            "6. ": _secao(texto, "## 6. "),
        }
        for chave, lista in frases[lingua].items():
            for frase in lista:
                assert frase in secoes[chave], (lingua, chave, frase)
        assert _num(decisao.BONFERRONI, 3, lingua) in secoes["1.2"]
        assert _num(decisao.BORDA, 2, lingua) in secoes["3. "]
        assert _num(NormalDist().inv_cdf(1 - decisao.ALFA), 5, lingua) in secoes["3. "]  # Φ⁻¹(0,95), sem arredondar
        assert _num(decisao.fracao_esperada(analises.INTERMEDIARIA), 3, lingua) in secoes["5. "]
        assert rel(reserva.MANIFESTO_DA_CONFIRMACAO) in secoes["2. "] and rel(sec.MANIFESTO) in secoes["2. "]
        for p in (*relatorio.PASTAS.values(), relatorio.DESVIOS):
            assert rel(p) in secoes["6. "], (lingua, p)


REFERENCIA_GOW = (
    "Gow, I. D., Ormazabal, G. {e} Taylor, D. J. (2010). Correcting for Cross-Sectional and Time-Series Dependence in "
    "Accounting Research. *The Accounting Review* 85(2):483-512. DOI `10.2308/accr.2010.85.2.483`."
)


def test_dependencia_no_erro_gow_ormazabal_taylor_na_secao_1_1() -> None:
    """Decisão de Roberto de 08/12/2026: na seção 1.1, ao lado da correção de escala, o parágrafo sobre a dependência
    que o bootstrap por companhia cobre e a que não cobre, com "compatível com" (nunca "causado por"), os desvios de z
    sem efeito, os 3 e 5 exercícios e as outras explicações prováveis; a referência no rascunho e na lista do
    laboratório, nas duas línguas."""
    from chiocca.confirmacao_eua import analises

    cal = _json(RESULTADOS / "PODER-CALIBRACAO-v1.json")
    n = cal["replicas_nulas"]
    erros = {round(v / (2 * (n - 1)) ** 0.5, 3) for v in cal["escala_da_calibracao"].values()}
    assert len(erros) == 1  # o erro de Monte Carlo de cada desvio, cerca de 0,034
    assert (len(analises.EXERCICIOS_DA_INTERMEDIARIA), len(analises.EXERCICIOS)) == (3, 5)
    frases = {
        "pt": ("Gow, Ormazabal e Taylor, 2010", "é compatível com essa sobra",
               "a intermediária terá 3 exercícios e a final 5",
               "não deixar o erro subestimado gerar falso positivo", "as secundárias continuam sem fator",
               "Outras explicações prováveis", "500 réplicas sem efeito", "causado por"),
        "en": ("Gow, Ormazabal and Taylor, 2010", "is compatible with that remainder",
               "the interim will have 3 fiscal years and the final 5",
               "not letting an underestimated error produce a false positive",
               "the secondary questions remain without a factor", "Other likely explanations", "500 replicates without",
               "caused by"),
    }  # fmt: skip
    pop = cal["populacao"]
    for lingua, texto in _textos().items():
        s11 = texto[texto.index("### 1.1 ") : texto.index("### 1.2 ")]
        paragrafo = next(x for x in s11.splitlines() if "Gow, Ormazabal" in x)
        assert s11.index("Correção de escala" if lingua == "pt" else "Scale correction") < s11.index(paragrafo)
        *presentes, proibida = frases[lingua]
        for frase in presentes:
            assert frase in paragrafo, (lingua, frase)
        assert proibida not in texto
        for v in cal["escala_da_calibracao"].values():
            assert _num(v, 4, lingua) in paragrafo
        assert _num(next(iter(erros)), 3, lingua) in paragrafo
        assert _num(pop["positivas"], 0, lingua) in paragrafo and _num(pop["empresa_anos"], 0, lingua) in paragrafo
        ref = REFERENCIA_GOW.format(e="e" if lingua == "pt" else "and")
        assert f"- {ref}" in _secao(texto, "## 11. ")
    lab = {"pt": RAIZ / "docs" / "laboratorio-eua.md", "en": RAIZ / "docs" / "en" / "us-lab.md"}
    for lingua, caminho in lab.items():
        lista = _secao(caminho.read_text(encoding="utf-8"), "## 11. ")
        assert "- " + REFERENCIA_GOW.format(e="e" if lingua == "pt" else "and") in lista


def test_fracao_baixa_e_saidas_do_ensaio_escritas_no_rascunho() -> None:
    """O limite da fração baixa que o teste sintético do ensaio achou (seção 5, item 6: t1 abaixo de cerca de 0,0565, c1
    infinita, a final com os 5% inteiros) e o ensaio pela reserva da confirmação, com as saídas só agregadas e a
    referência de cobertura antes dele (seção 9.3; decisão de Roberto de 08/12/2026), com os números do código."""
    from statistics import NormalDist

    from chiocca.confirmacao_eua import decisao, ensaio

    lo, hi = 0.04, 0.07
    for _ in range(60):
        meio = (lo + hi) / 2
        lo, hi = (meio, hi) if decisao.ps.gasto(meio, decisao.ALFA, decisao.TIPO) == 0 else (lo, meio)
    assert f"{lo:.4f}" == "0.0565" and math.isinf(decisao.fronteira_intermediaria(lo * 0.999).c1)
    c2 = NormalDist().inv_cdf(1 - decisao.ALFA)
    assert decisao.fronteira_final(decisao.fronteira_intermediaria(0.05), 0.4) == c2
    frases = {
        "pt": {"5. ": ["(t₁ abaixo de cerca de 0,0565)", "a intermediária testa, mas não pode parar",
                       f"(c2 = {_num(c2, 5, 'pt')})",
                       "saiu do teste sintético do ensaio (decisão de Roberto de 08/12/2026)"],
               "9.3": ["pela reserva da confirmação (`chiocca.confirmacao_eua.reserva`)",
                       "qualquer trimestre depois de 2025q4", '"ensaio do código, não é resultado"',
                       "`python -m chiocca.confirmacao_eua.ensaio`",
                       "calculada antes do ensaio, com dados reais e os exercícios só até 2024"]},
        "en": {"5. ": ["(t₁ below about 0.0565)", "the interim tests but cannot stop", f"(c2 = {_num(c2, 5, 'en')})",
                       "came out of the rehearsal's synthetic test (Roberto's decision of 2026-12-08)"],
               "9.3": ["through the confirmation reserve (`chiocca.confirmacao_eua.reserva`)", "any quarter after "
                       "2025q4", '"code rehearsal, not a result"', "`python -m chiocca.confirmacao_eua.ensaio`",
                       "computed before the rehearsal, with real data and fiscal years only up to 2024"]},
    }  # fmt: skip
    assert ensaio.ROTULO["pt"].casefold().rstrip(".") == "ensaio do código, não é resultado"
    assert ensaio.ROTULO["en"].casefold().rstrip(".") == "code rehearsal, not a result"
    for lingua, texto in _textos().items():
        secoes = {"5. ": _secao(texto, "## 5. "), "9.3": texto[texto.index("### 9.3 ") : texto.index("## 10. ")]}
        for onde, lista in frases[lingua].items():
            for frase in lista:
                assert frase in secoes[onde], (lingua, onde, frase)
        assert "pela reserva do laboratório, que recusa" not in texto and "through the lab reserve, which" not in texto


REFERENCIAS_DOS_DECIS_DE_DESEMPENHO = (
    "Kothari, S. P., Leone, A. J. {e} Wasley, C. E. (2005). Performance matched discretionary accrual measures. "
    "*Journal of Accounting and Economics* 39(1):163-197. DOI `10.1016/j.jacceco.2004.11.002`.",
    "Collins, D. W., Pungaliya, R. S. {e} Vijh, A. M. (2017). The Effects of Firm Growth and Model Specification "
    "Choices on Tests of Earnings Management in Quarterly Settings. *The Accounting Review* 92(2):69-100. DOI "
    "`10.2308/accr-51551`.",
)


def test_decis_de_roa_e_de_crescimento_nas_descricoes() -> None:
    """Plano de Roberto de 09/12/2026, item 4: na seção 1.3, ao lado dos decis do Z'', a DR do v1 dentro dos decis de
    ROA e dentro dos decis de crescimento das vendas, só descrição, com as definições pelas contas que o mapa congelado
    já devolve; as funções citadas existem no código, as tags do lucro líquido são as do mapa, na mesma ordem, e as
    duas referências estão na seção 11."""
    from chiocca.confirmacao_eua import calculo
    from chiocca.eua import mapa

    assert callable(calculo.nos_decis_de_desempenho) and list(calculo.DESEMPENHO) == ["roa", "crescimento_das_vendas"]
    assert calculo.DESEMPENHO["roa"] is calculo.roa
    assert calculo.DESEMPENHO["crescimento_das_vendas"] is calculo.crescimento_das_vendas
    assert mapa.FLUXO["lucro_liquido"] == ("NetIncomeLoss", "ProfitLoss")
    comuns = ["`calculo.nos_decis_de_desempenho`", "`calculo.roa`", "`calculo.crescimento_das_vendas`",
              "`lucro_liquido`: `NetIncomeLoss`", "`ProfitLoss`", "`receita_liquida`"]  # fmt: skip
    frases = {
        "pt": [*comuns, "**Os decis de ROA e de crescimento das vendas (plano de Roberto de 09/12/2026; Kothari, Leone "
               "e Wasley, 2005; Collins, Pungaliya e Vijh, 2017):**", "ao lado dos decis do Z''",
               "na intermediária e na final", "sem reamostragens", "com o decil de cada exercício",
               "÷ ativo médio [(ativo total em t + ativo total em t−1) ÷ 2]",
               "(receita em t − receita em t−1) ÷ receita em t−1", "com o ativo médio ≤ 0 ou com a receita em t−1 ≤ 0",
               "Só descrição: sem teste, não decide nada e não muda as fronteiras.",
               "O ensaio do commit a congelar cobre a mudança."],
        "en": [*comuns, "**The ROA and sales-growth deciles (Roberto's plan of 2026-12-09; Kothari, Leone and Wasley, "
               "2005; Collins, Pungaliya and Vijh, 2017):**", "alongside the Z'' deciles",
               "at the interim and at the final", "without resamples", "with the decile of each fiscal year",
               "÷ average assets [(total assets in t + total assets in t−1) ÷ 2]",
               "(revenue in t − revenue in t−1) ÷ revenue in t−1",
               "with average assets ≤ 0 or with revenue in t−1 ≤ 0",
               "Description only: no test, it decides nothing and does not change the boundaries.",
               "The rehearsal of the commit to be frozen covers the change."],
    }  # fmt: skip
    for lingua, texto in _textos().items():
        secao = texto[texto.index("### 1.3 ") : texto.index("## 2. ")]
        for frase in frases[lingua]:
            assert frase in secao, (lingua, frase)
        assert secao.index("Z''") < secao.index("ROA")
        e = "e" if lingua == "pt" else "and"
        for ref in REFERENCIAS_DOS_DECIS_DE_DESEMPENHO:
            assert f"- {ref.format(e=e)}" in _secao(texto, "## 11. "), (lingua, ref[:20])


def test_jackknife_por_exercicio_nas_descricoes() -> None:
    """O jackknife por exercício da principal na seção 1.3 (decisão de Roberto de 08/12/2026): 3 valores na
    intermediária e 5 na final, só descrição, e o nome da função que o calcula, que existe no código."""
    from chiocca.confirmacao_eua import analises, calculo

    assert callable(calculo.jackknife_por_exercicio)
    n_inter, n_final = (len(analises.ANALISES[n].exercicios) for n in (analises.INTERMEDIARIA, analises.FINAL))
    frases = {
        "pt": [f"na intermediária ({n_inter} valores: sem 2025, sem 2026 e sem 2027) e na final ({n_final} valores)",
               "`calculo.jackknife_por_exercicio`", "não decide nada e não muda as fronteiras", "explicação (i)"],
        "en": [f"at the interim ({n_inter} values: without 2025, without 2026 and without 2027) and at the final "
               f"({n_final} values)", "`calculo.jackknife_por_exercicio`", "decides nothing and does not change the "
               "boundaries", "explanation (i)"],
    }  # fmt: skip
    for lingua, texto in _textos().items():
        secao = texto[texto.index("### 1.3 ") : texto.index("## 2. ")]
        for frase in frases[lingua]:
            assert frase in secao, (lingua, frase)


LISTA = {
    "pt": RAIZ / "docs" / "confirmacao-eua-congelamento.md",
    "en": RAIZ / "docs" / "en" / "us-confirmation-freeze-checklist.md",
}


@pytest.mark.parametrize("lingua", ["pt", "en"])
def test_os_arquivos_do_laboratorio_que_entram_no_registro_e_os_que_saem(lingua: str) -> None:
    """Decisão de Roberto de 31/12/2026: do laboratório, o registro congela só o que faz a conta, e a reserva entra pela
    proteção. As duas listas da seção 4.1 são as do código, e os números e o valor guardado também."""
    from chiocca.confirmacao_eua import registro
    from chiocca.laboratorio import saida

    texto, lista = _textos()[lingua], LISTA[lingua].read_text(encoding="utf-8")
    secao = texto[texto.index("### 4.1 ") : texto.index("## 5. ")]
    linhas = re.findall(r"^\| \[`(\S+)`\]\((?:\.\./)+(\S+)\) \| [^|]+ \|$", secao, re.M)
    arquivos = [link for _, link in linhas]
    assert arquivos == [registro.LABORATORIO + nome for nome, _ in linhas]
    importados = {a for a in registro.importados() if a.startswith(registro.LABORATORIO)}
    entram, total = len(registro.DO_LABORATORIO), len(importados)
    assert arquivos[:entram] == list(registro.DO_LABORATORIO)
    assert len(arquivos) == total and set(arquivos) == importados
    minimo = saida.MINIMO_DE_COMPANHIAS
    frases = {
        "pt": (
            f"importa {total} arquivos do laboratório: {entram} entram, e {total - entram} saem",
            "no lugar da regra de 08/12/2026",
            f"o {minimo} de `saida.py`",
            f"menos de {minimo} companhias",
            "Sem ele, ela ficaria menos protegida",
        ),
        "en": (
            f"imports {total} files of the laboratory: {entram} enter, and {total - entram} stay out",
            "in place of the rule of 2026-12-08",
            f"the {minimo} of `saida.py`",
            f"fewer than {minimo} companies",
            "Without it, the reserve would be less protected",
        ),
    }[lingua]
    assert not [f for f in (*frases, "`tests/test_confirmacao_eua_inteira.py`") if f not in secao]
    # a decisão, com a data, também na seção 10 e no aviso do começo; e a lista do congelamento aponta para a 4.1
    data = {"pt": "31/12/2026", "en": "2026-12-31"}[lingua]
    assert data in _secao(texto, "## 10. ") and data in texto.splitlines()[2]
    fora = {"pt": "**oito arquivos do laboratório que o cálculo só importa**",
            "en": "**eight files of the laboratory that the calculation only imports**"}[lingua]  # fmt: skip
    assert total - entram == 8 and fora in lista and "| `minimo_de_companhias` |" in lista and data in lista
    assert {"pt": "seção 4.1", "en": "section 4.1"}[lingua] in lista


def test_lista_de_verificacao_do_congelamento() -> None:
    """A lista de verificação do congelamento (pedido de 08/12/2026, item 4) cita os caminhos e as datas que o código
    usa, e nada foi gerado nem carimbado: o registro e o carimbo dele ainda não existem."""
    from chiocca.confirmacao_eua import analises, relatorio, reserva
    from chiocca.confirmacao_eua import registro as congelamento

    assert not reserva.REGISTRO.exists() and not congelamento.CARIMBO.exists() and not congelamento.congelado()
    registro = reserva.REGISTRO.relative_to(RAIZ).as_posix()
    carimbo = congelamento.CARIMBO.relative_to(RAIZ).as_posix()
    desvios = relatorio.DESVIOS.relative_to(RAIZ).as_posix()
    primeira = min(a.data_do_calculo for a in analises.ANALISES.values())
    for lang, aviso, datas in (
        ("pt", "nada aqui foi feito", (primeira.strftime("%d/%m/%Y"), "31/03/2027", "15/03/2027")),
        ("en", "nothing here has been done", (primeira.isoformat(), "2027-03-31", "2027-03-15")),
    ):
        texto = LISTA[lang].read_text(encoding="utf-8")
        assert aviso in texto and all(d in texto for d in datas), lang
        assert f"`{registro}.ots`" not in texto  # um carimbo só, em docs/carimbos (decisão de 08/12/2026)
        for caminho in (registro, carimbo, f"{carimbo}.ots", desvios, "chiocca/confirmacao_eua/registro.py",
                        "chiocca/confirmacao_eua/comando.py",
                        "tests/test_confirmacao_eua_congelado.py", PT.relative_to(RAIZ).as_posix()):  # fmt: skip
            assert f"`{caminho}`" in texto, (lang, caminho)


def test_lista_do_congelamento_confere_a_mascara_por_subtracao() -> None:
    """Decisão de Roberto de 14/12/2026: antes do registro, conferir se uma célula mascarada de uma saída com o desfecho
    ou o alerta pode ser recuperada por subtração de totais exatos da mesma saída, e relatar a Roberto. Só o item."""
    for lang, antes, frases in (
        ("pt", "| antes do registro | ",
         ("A conferência da máscara por subtração (decisão de Roberto de 14/12/2026)",
          "que traga o desfecho ou o alerta", "pode ser recuperada por subtração de totais exatos da mesma saída",
          "é relatado a Roberto antes do registro", "Só a conferência: nada muda agora",
          "`docs/auditoria/contagem_eua_19.json`")),
        ("en", "| before the registration | ",
         ("The check of masking by subtraction (Roberto's decision of 2026-12-14)",
          "that carries the outcome or the alert", "can be recovered by subtracting exact totals of the same output",
          "is reported to Roberto before the registration", "Only the check: nothing changes now",
          "`docs/auditoria/contagem_eua_19.json`")),
    ):  # fmt: skip
        texto = LISTA[lang].read_text(encoding="utf-8")
        linha = next(x for x in texto.splitlines() if x.startswith(antes) and frases[0] in x)
        assert all(f in linha for f in frases), lang
        secao = texto[texto.index("## 5.") :]
        assert linha in secao


def test_emenda_parcial_e_decis_sem_tabela_ano_a_ano_pelas_decisoes_de_13_12() -> None:
    """Resposta de Roberto de 13/12/2026: (1) o EUA-19 fica com a regra do estudo registrado, e a contagem da emenda
    parcial entra nas descrições (seção 1.3) e nas limitações (seção 7, item (i)), pela função que o código chama; (2)
    as descrições por ROA e crescimento ficam sem tabela ano a ano, com o motivo numa frase."""
    from chiocca.confirmacao_eua import calculo
    from chiocca.eua import emenda_parcial

    assert calculo.emenda_parcial is emenda_parcial and callable(emenda_parcial.compara)
    descricoes = {
        "pt": ("**A emenda parcial como versão usada (achado EUA-19; decisão de Roberto de 13/12/2026):**",
               "a regra das versões fica a do estudo registrado e do ensaio (seção 7, item (i))",
               "quantas não têm alguma conta do mapa que o 10-K original entregue até o corte tinha na data de "
               "referência, conta por conta",
               "nas exclusões (4), sem receita, e (5), sem nenhum sinal calculável, pela versão original, o último "
               "10-K entregue até o corte", "`chiocca/eua/emenda_parcial.py`",
               "quantas são avaliáveis pelo v1 por uma versão e não pela outra, as que sairiam e as que entrariam da "
               "amostra das três perguntas, que é a das avaliadas pelo v1 (decisão de Roberto de 14/12/2026; essa "
               "mudança pode não estar na (4) nem na (5)",
               "Os decis são os de cada exercício, e a DR junta os exercícios da análise, sem tabela ano a ano "
               "(decisão de Roberto de 13/12/2026): as células por exercício ficam pequenas, e o jackknife por "
               "exercício já mostra se um exercício carrega o resultado."),
        "en": ("**The partial amendment as the version used (finding EUA-19; Roberto's decision of 2026-12-13):**",
               "the version rule stays that of the registered study and of the rehearsal (section 7, item (i))",
               "how many lack some map account that the original 10-K filed by the cut-off had on the reference date, "
               "account by account", "in exclusions (4), no revenue, and (5), no computable signal, under the original "
               "version, the last 10-K filed by the cut-off", "`chiocca/eua/emenda_parcial.py`",
               "how many are evaluable by v1 under one version and not under the other, those that would leave and "
               "those that would enter the sample of the three questions, which is that of the company-years "
               "evaluated by v1 (Roberto's decision of 2026-12-14; this change may be in neither (4) nor (5)",
               "The deciles are those of each fiscal year, and the RD pools the fiscal years of the analysis, with no "
               "year-by-year table (Roberto's decision of 2026-12-13): the cells by fiscal year are small, and the "
               "jackknife by fiscal year already shows whether one fiscal year carries the result."),
    }  # fmt: skip
    limitacao = {
        "pt": ("**A limitação da regra das versões (achado EUA-19; decisão de Roberto de 13/12/2026).**",
               "- **(i) A 10-K/A parcial como versão usada (EUA-19).**", "(\"pelo menos um valor de uma tag do mapa\")",
               "quer dizer alguma conta, não todas", "Não é desvio: é uma limitação empírica da regra, de gravidade "
               "média (decisão de Roberto de 13/12/2026)", "só para menos dados, nunca para valores trocados"),
        "en": ("**The limitation of the version rule (finding EUA-19; Roberto's decision of 2026-12-13).**",
               "- **(i) The partial 10-K/A as the version used (EUA-19).**", "(\"at least one value of a map tag\")",
               "means some account, not all of them", "It is not a deviation: it is an empirical limitation of the "
               "rule, of medium severity (Roberto's decision of 2026-12-13)",
               "only toward less data, never toward swapped values"),
    }  # fmt: skip
    for lingua, texto in _textos().items():
        secao = texto[texto.index("### 1.3 ") : texto.index("## 2. ")]
        for frase in descricoes[lingua]:
            assert frase in secao, (lingua, frase)
        sete = _secao(texto, TITULOS[lingua][0])
        for frase in limitacao[lingua]:
            assert frase in sete, (lingua, frase)
        assert sete.index("(h)") < sete.index("EUA-19")


def test_secundarias_nos_decis_de_desempenho_nas_descricoes() -> None:
    """Decisão de Roberto de 14/12/2026: na final, ao lado das descrições do v1, as duas secundárias dentro dos decis de
    ROA e, à parte, dentro dos de crescimento das vendas (o R2a pela DR do alerta, sem reamostragens; a C1 pelo
    coeficiente na logística com as dummies desses decis, com o erro pela linearização), só descrição, fora do Holm,
    com o motivo escrito no rascunho; as funções citadas existem no código."""
    import inspect

    from chiocca.confirmacao_eua import calculo

    assert callable(calculo.secundarias_nos_decis_de_desempenho)
    assert inspect.signature(calculo.teste_c1).parameters["valor"].default == "alavancagem"
    frases = {
        "pt": [
            "**As secundárias dentro dos decis de ROA e de crescimento das vendas (decisão de Roberto de "
            "14/12/2026):**",
            "na final, ao lado das descrições do v1 nos decis do Z'', de ROA e de crescimento das vendas",
            "`calculo.secundarias_nos_decis_de_desempenho`",
            "o R2a pela DR do alerta, pela mesma função da principal, sem reamostragens",
            "a C1 pelo coeficiente do percentil na logística com as dummies desses decis, com o erro pela linearização",
            "`calculo.teste_c1`, trocando só a variável dos decis",
            "Só descrição: sem teste, fora do Holm; não decide nada e não muda as fronteiras.",
            "Motivo: se uma secundária passar em 2031, a primeira pergunta de quem ler será se a ligação é só "
            "desempenho, e a resposta deve vir de exercícios ainda não vistos",
        ],
        "en": [
            "**The secondary questions within ROA and sales-growth deciles (Roberto's decision of 2026-12-14):**",
            "at the final, alongside the v1 descriptions in the Z'', ROA and sales-growth deciles",
            "`calculo.secundarias_nos_decis_de_desempenho`",
            "R2a by the RD of the alert, by the same function as the main question, without resamples",
            "C1 by the coefficient of the percentile in the logistic regression with the dummies of these deciles, "
            "with the error by linearization",
            "`calculo.teste_c1`, changing only the decile variable",
            "Description only: no test, outside Holm; it decides nothing and does not change the boundaries.",
            "Reason: if a secondary question passes in 2031, the first question of whoever reads it will be whether "
            "the link is only performance, and the answer should come from fiscal years not yet seen",
        ],
    }
    v1 = {"pt": "**Os decis de ROA e de crescimento das vendas", "en": "**The ROA and sales-growth deciles"}
    for lingua, texto in _textos().items():
        secao = texto[texto.index("### 1.3 ") : texto.index("## 2. ")]
        for frase in frases[lingua]:
            assert frase in secao, (lingua, frase)
        assert secao.index(v1[lingua]) < secao.index(frases[lingua][0])  # ao lado das descrições do v1, depois delas


def test_limitacao_j_da_injecao_sintetica_com_os_numeros_do_us_exp_010() -> None:
    """Decisão de Roberto de 14/12/2026, item 2: na seção 7, o item (j), ao lado do (b), só interpretação (sem mudar o
    desenho, as fronteiras, os testes nem as secundárias). Os números citados vêm de US-EXP-010-v1.json, e as leituras
    que o texto afirma (o v1 sensível à receita desde 1% e só em 10% na despesa, a C1 sensível às duas desde 1%, o R2a
    contrário nas duas, o M-score calculável em cerca de um quarto) são conferidas no resultado; a margem não entra."""
    from chiocca.laboratorio.eua import us_exp_005 as e5
    from chiocca.laboratorio.eua import us_exp_010_textos as textos

    res = _json(RESULTADOS / "US-EXP-010-v1.json")
    med = {(c["mecanica"], c["sinal"], c["tamanho"]): c for c in res["medidas"]["celulas"]}
    tamanhos = (0.01, 0.02, 0.05, 0.1)
    s, z, c = "sensivel", "sem_diferenca_distinguivel", "na_direcao_contraria"
    assert [med[("receita", "v1", t)]["leitura"] for t in tamanhos] == [s] * 4
    assert [med[("despesa", "v1", t)]["leitura"] for t in tamanhos] == [z, c, z, s]
    assert med[("despesa", "C1", 0.01)]["leitura"] == med[("receita", "C1", 0.01)]["leitura"] == s
    assert all(med[(m, "R2a", t)]["leitura"] == c for m in ("despesa", "receita") for t in tamanhos)
    assert [med[("despesa", "dpo", t)]["leitura"] for t in tamanhos] == [c] * 4
    elegiveis = res["elegibilidade"]["despesa"]["empresa_anos"]
    assert 0.2 < med[("despesa", "mscore", 0.01)]["empresa_anos"] / elegiveis < 0.3
    titulos = {
        "pt": ("**A limitação de interpretação da injeção sintética, ao lado do (b) (US-EXP-010; decisão de Roberto de "
               "14/12/2026).** Só interpretação: não muda o desenho, as fronteiras, os testes nem as secundárias.",
               "- **(j) O que o v1 e as secundárias enxergam (US-EXP-010, exploratório, não registrado; decisão de "
               "Roberto de 14/12/2026).**",
               ("não mostra que o v1 detecta manipulação por accruals em geral", "ele mede o prazo de fornecedores",
                "escrita antes de ver os dados reservados", "quando a tag de fornecedores inclui as despesas a pagar",
                "os da margem não entram"),
               "](laboratorio/resultados/US-EXP-010-v1.md)"),
        "en": ("**The interpretation limitation from the synthetic injection, alongside (b) (US-EXP-010; Roberto's "
               "decision of 2026-12-14).** Interpretation only: it does not change the design, the boundaries, the "
               "tests or the secondary questions.",
               "- **(j) What v1 and the secondary questions see (US-EXP-010, exploratory, not registered; Roberto's "
               "decision of 2026-12-14).**",
               ("does not show that v1 detects accrual manipulation in general", "it measures the payables period",
                "written before seeing the reserved data", "when the payables tag includes accrued expenses",
                "the margin numbers do not go in"),
               "](lab/results/US-EXP-010-v1.md)"),
    }  # fmt: skip
    for lingua, texto in _textos().items():
        titulo, item, frases, link = titulos[lingua]
        secao = _secao(texto, TITULOS[lingua][0])
        assert titulo in secao and secao.index(titulo) < secao.index(item)
        j = next(x for x in secao.splitlines() if x.startswith(item))
        numeros = (
            *(e5._pp(med[k]["diferenca"], lingua) for k in (("receita", "v1", 0.01), ("despesa", "v1", 0.1))),
            e5._n(med[("despesa", "mscore", 0.01)]["empresa_anos"], lingua),
            e5._n(elegiveis, lingua),
            e5._n(textos._tag_larga(res), lingua),
            *(e5._pp(med[(m, "C1", 0.01)]["diferenca"], lingua) for m in ("despesa", "receita")),
        )
        esperado = {
            "pt": ("+0,62 p.p.", "+1,83 p.p.", "7.472", "29.138", "2.860", "+0,28 p.p.", "+3,40 p.p."),
            "en": ("+0.62 pp", "+1.83 pp", "7,472", "29,138", "2,860", "+0.28 pp", "+3.40 pp"),
        }
        assert numeros == esperado[lingua]
        assert all(x in j for x in (*numeros, *frases, link)), lingua
        assert "86,55" not in j and "86.55" not in j and "66,9" not in j and "66.9" not in j


def test_a_ligacao_de_cada_parte_do_v1_nas_descricoes() -> None:
    """Decisão de Roberto de 14/12/2026, item 3: na intermediária e na final, a DR do alerta de cada parte do v1 sozinha
    (o M-score, o salto do DPO e o juro implícito, pelo corte congelado) dentro dos decis de alavancagem, pela mesma
    função da principal, sem reamostragens; a do M-score só nas calculáveis, com a contagem ao lado; só descrição, com
    o motivo (o item (b) da seção 7), e o item (b) aponta para a medida. As colunas citadas são as da função."""
    from chiocca.confirmacao_eua import calculo

    assert calculo.PARTES_DO_V1 == dict(zip(("mscore", "dpo", "juro"), calculo.SINAIS_DO_V1, strict=True))
    frases = {
        "pt": [
            "**A ligação de cada parte do v1 (decisão de Roberto de 14/12/2026):** na intermediária e na final",
            "a DR do alerta de cada parte do v1 sozinha (o M-score, o salto do DPO e o juro implícito, cada uma pelo "
            "corte congelado",
            "`alerta_mscore`, `alerta_dpo` e `alerta_juro`",
            "dentro dos decis de alavancagem, pela mesma função da principal, sem reamostragens "
            "(`calculo.partes_do_v1`)",
            "A do M-score só nas empresa-anos em que ele é calculável, com os decis de cada exercício refeitos nelas e "
            "a contagem ao lado. Com a máscara de sempre.",
            "esta descrição troca a suposição por uma medida",
            "Só descrição: sem teste, fora do Holm; não decide nada e não muda as fronteiras.",
        ],
        "en": [
            "**The link of each v1 part (Roberto's decision of 2026-12-14):** in the interim and in the final",
            "the RD of the alert of each v1 part alone (the M-score, the DPO jump and the implied interest rate, each "
            "by the frozen cut-off",
            "`alerta_mscore`, `alerta_dpo` and `alerta_juro`",
            "within leverage deciles, by the same function as the main question, with no resamples "
            "(`calculo.partes_do_v1`)",
            "The M-score's only in the company-years in which it is computable, with each fiscal year's deciles redone "
            "in them and the count beside it. With the usual mask.",
            "this description replaces the assumption with a measure",
            "Description only: no test, outside Holm; it decides nothing and does not change the boundaries.",
        ],
    }
    b = {
        "pt": "Na intermediária e na final, a DR de cada parte sozinha é medida como descrição (seção 1.3; decisão de "
        "Roberto de 14/12/2026).",
        "en": "In the interim and in the final, the RD of each part alone is measured as description (section 1.3; "
        "Roberto's decision of 2026-12-14).",
    }
    for lingua, texto in _textos().items():
        secao = texto[texto.index("### 1.3 ") : texto.index("## 2. ")]
        for frase in frases[lingua]:
            assert frase in secao, (lingua, frase)
        item_b = next(x for x in _secao(texto, TITULOS[lingua][0]).splitlines() if x.startswith("- **(b) "))
        assert item_b.endswith(b[lingua])
