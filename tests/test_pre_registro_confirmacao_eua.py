"""O rascunho curto do pré-registro da confirmação dos EUA (pedido de Roberto de 01/01/2027; nada congelado nem
carimbado): os números que saem de arquivos versionados e do código, nas duas línguas, os SHA-256 da tabela dos arquivos
(anexo A) e a conferência contra a versão longa, que continua no histórico do Git: nenhum número, data nem nome de
código se perdeu ou entrou."""

from __future__ import annotations

import hashlib
import inspect
import json
import math
import re
import subprocess
from datetime import date
from pathlib import Path
from statistics import NormalDist
from typing import Any

import pytest

from chiocca.base import RAIZ

PT = RAIZ / "docs" / "pre-registro-confirmacao-eua-rascunho.md"
EN = RAIZ / "docs" / "en" / "us-confirmation-preregistration-draft.md"
LISTA = {
    "pt": RAIZ / "docs" / "confirmacao-eua-congelamento.md",
    "en": RAIZ / "docs" / "en" / "us-confirmation-freeze-checklist.md",
}
VERSAO_CURTA = {
    "pt": RAIZ / "docs" / "confirmacao-eua-versao-curta.md",
    "en": RAIZ / "docs" / "en" / "us-confirmation-short-version.md",
}
LAB = {"pt": RAIZ / "docs" / "laboratorio-eua.md", "en": RAIZ / "docs" / "en" / "us-lab.md"}
VERSAO_LONGA = "d9cf38a3230d01e8c266e354820b908d0181c5a9"  # o último commit com a versão longa
RESULTADOS = RAIZ / "docs" / "laboratorio" / "resultados"
LINHA = re.compile(r"^\| [^|\n]+ \| `([^`]+)` \| `([0-9a-f]{7})` \| `([0-9a-f]{64})` \|$", re.M)
TITULOS = {
    "pt": ["O que Roberto aprova ao assinar", "0. Rótulo e escopo", "1. As perguntas", "2. Os dados e o desfecho",
           "3. As duas análises da principal", "4. As definições congeladas",
           "5. Regras para problemas previsíveis nos dados", "6. Desvios, emendas e publicação", "7. Limitações",
           "8. Calendário", "9. O código", "10. Referências", "Anexo A. Os arquivos congelados",
           "Anexo B. Quem decidiu o quê, e quando"],
    "en": ["What Roberto approves by signing", "0. Label and scope", "1. The questions", "2. The data and the outcome",
           "3. The two analyses of the main question", "4. The frozen definitions",
           "5. Rules for foreseeable data problems", "6. Deviations, amendments and publication", "7. Limitations",
           "8. Calendar", "9. The code", "10. References", "Annex A. The frozen files",
           "Annex B. Who decided what, and when"],
}  # fmt: skip
DECISOES = [date(2026, 12, d) for d in (7, 8, 9, 13, 14, 25, 31)] + [date(2027, 1, 1), date(2027, 1, 2)]


def _json(caminho: Path) -> Any:
    return json.loads(caminho.read_text(encoding="utf-8"))


def _num(x: float, casas: int, lingua: str) -> str:
    s = f"{x:,.{casas}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".") if lingua == "pt" else s


def _data(d: date | str, lingua: str) -> str:
    d = date.fromisoformat(d) if isinstance(d, str) else d
    return d.strftime("%d/%m/%Y") if lingua == "pt" else d.isoformat()


def _textos() -> dict[str, str]:
    return {"pt": PT.read_text(encoding="utf-8"), "en": EN.read_text(encoding="utf-8")}


def _secao(texto: str, titulo: str) -> str:
    i = texto.index(titulo)
    fim = texto.find("\n## ", i + 1)
    return texto[i : fim if fim >= 0 else len(texto)]


def _sub(texto: str, inicio: str, fim: str) -> str:
    return texto[texto.index(inicio) : texto.index(fim)]


def _linha(texto: str, inicio: str) -> str:
    """A única linha que começa assim."""
    (linha,) = [x for x in texto.splitlines() if x.startswith(inicio)]
    return linha


def _faltam(texto: str, frases: tuple[str, ...] | list[str]) -> list[str]:
    return [f for f in frases if f not in texto]


# --- o aviso, o começo, a ordem e a história --------------------------------------------------------------------------


def test_rascunho_marcado_nas_duas_linguas_e_sem_a_palavra_proibida() -> None:
    t = _textos()
    assert "**Rascunho, não registrado: nada aqui está congelado nem carimbado.**" in t["pt"]
    assert "**Draft, not registered: nothing here is frozen or stamped.**" in t["en"]
    # a única exceção: o título e o endereço do artigo que Roberto mandou citar (item 10b da decisão de 25/12/2026)
    citado = ("Detecting Accounting Fraud with AI.", "/papers/detecting-accounting-fraud-with-ai.pdf")
    for lingua, texto in t.items():
        aviso = texto.splitlines()[2]
        assert f"]({VERSAO_CURTA[lingua].name})" in aviso and _data("2027-03-31", lingua) in aviso
        assert [texto.count(x) for x in citado] == [1, 1]
        for x in citado:
            texto = texto.replace(x, "")
        assert not re.search(r"fraud", texto, re.I)
        assert not re.search(r"causado por|caused by|Recomendação|Recommendation", texto)


def test_a_primeira_secao_diz_em_ate_dez_linhas_o_que_se_aprova_e_o_que_trava() -> None:
    """Pedido de Roberto de 01/01/2027, item 4d. As datas, os limites e o número de arquivos são os do código."""
    from chiocca.confirmacao_eua import analises, decisao, registro

    primeira = min(a.data_do_calculo for a in analises.ANALISES.values())
    janelas = [analises.ANALISES[n].ultima_data_8k for n in (analises.INTERMEDIARIA, analises.FINAL)]
    assert decisao.ALFA == 0.05 and len(registro.DO_LABORATORIO) == 10
    for lingua, texto in _textos().items():
        secao = _secao(texto, "## " + TITULOS[lingua][0])
        linhas = [x for x in secao.splitlines()[1:] if x.strip()]
        itens = re.findall(r"^(\d+)\. \*\*", secao, re.M)
        assert itens == [str(i) for i in range(1, len(linhas) + 1)] and len(linhas) <= 10
        datas = (_data(primeira, lingua), *(_data(j, lingua) for j in janelas))
        frases = {
            "pt": ("5% de chance de falso positivo na principal, e 5% nas duas secundárias juntas",
                   "dez deles do laboratório", "em até 30 dias", "pode mudar qualquer regra", "não mudam mais",
                   "as perguntas, as estatísticas, as fronteiras, os fatores, a semente e as definições",
                   "o resultado sai pelas duas regras"),
            "en": ("5% chance of a false positive on the main question, and 5% on the two secondary ones together",
                   "ten of them from the laboratory", "within 30 days", "may change any rule", "no longer change",
                   "the questions, the statistics, the boundaries, the factors, the seed and the definitions",
                   "the result comes out under both rules"),
        }[lingua]  # fmt: skip
        assert not _faltam(secao, (*datas, *frases)), lingua
        seis = _secao(texto, "## 6. ")
        depois = {"pt": "até 30 dias depois de cada cálculo", "en": "within 30 days after each calculation"}[lingua]
        assert depois in seis


def test_as_secoes_na_ordem_e_a_historia_so_no_anexo_do_fim() -> None:
    """Pedido de Roberto de 01/01/2027, item 4b: quem decidiu o quê e quando fica num anexo no fim."""
    for lingua, texto in _textos().items():
        assert re.findall(r"^## (.+)$", texto, re.M) == TITULOS[lingua]
        corpo, anexo = texto.split("\n## " + TITULOS[lingua][-1])
        assert not re.search(r"(decis\S+|plano) de Roberto|Roberto's (decision|plan)", corpo), lingua
        for d in DECISOES:
            assert _data(d, lingua) not in corpo and f"\n| {_data(d, lingua)} | " in anexo, (lingua, d)
        doze = {"pt": "As 12 recomendações de Claude, aceitas", "en": "Claude's 12 recommendations, accepted"}[lingua]
        caminho = PT if lingua == "pt" else EN
        assert doze in anexo and f"/blob/{VERSAO_LONGA}/{caminho.relative_to(RAIZ).as_posix()})" in anexo


FRASE_ORIGINAL = (
    '"Decisão: a correção de escala vale só para a pergunta principal. As secundárias {C1, R2a} usam o erro do '
    'bootstrap sem fator."'
)


def test_correcao_da_frase_do_erro_sem_apagar_a_original() -> None:
    """Decisão de Roberto de 08/12/2026: a frase original fica guardada (anexo B), e a regra que vale está na 1.2."""
    for lingua, texto in _textos().items():
        anexo = _secao(texto, "## " + TITULOS[lingua][-1])
        assert FRASE_ORIGINAL in anexo and texto.count(FRASE_ORIGINAL) == 1
        erro = _linha(_sub(texto, "### 1.2 ", "### 1.3 "), {"pt": "| Erro |", "en": "| Error |"}[lingua])
        assert {
            "pt": "| pela linearização (sanduíche, agrupado por companhia) | o mesmo bootstrap da principal |",
            "en": "| by linearization (sandwich, clustered by company) | the same bootstrap as the main question's |",
        }[lingua] in erro


# --- nada se perdeu e nada entrou -------------------------------------------------------------------------------------


def _pecas(texto: str) -> set[str]:
    """Os pedaços de um texto que trazem número (sem a pontuação em volta, o plural e o possessivo) e os nomes de código
    e de arquivo, pelas partes do caminho, também os dos links."""
    texto = texto.translate(str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789"))
    destinos = re.findall(r"\]\(([^)\s]+)\)", texto)
    texto = re.sub(r"\]\([^)\s]*\)", "]", texto)
    nomes = {parte for x in [*re.findall(r"`([^`\n]+)`", texto), *destinos] for parte in x.split("/") if parte}
    soltas = (x.strip(".,;:()[]{}*|\"'<>") for x in re.sub(r"`[^`\n]+`", " ", texto).split())
    numeros = {re.sub(r"(?<=\w)'s$|(?<=[KA])s$|(?<=^\d\d)-[a-z]+$", "", x) for x in soltas if re.search(r"\d", x)}
    return nomes | numeros


def _longa(lingua: str) -> str:
    """A versão longa, do histórico do Git."""
    caminho = (PT if lingua == "pt" else EN).relative_to(RAIZ).as_posix()
    r = subprocess.run(["git", "show", f"{VERSAO_LONGA}:{caminho}"], cwd=RAIZ, capture_output=True)
    assert r.returncode == 0, "o teste precisa do histórico inteiro do Git"
    return r.stdout.decode("utf-8")


@pytest.mark.parametrize("lingua", ["pt", "en"])
def test_nenhum_numero_data_nem_nome_se_perdeu_ou_entrou_na_versao_curta(lingua: str) -> None:
    """Pedido de Roberto de 01/01/2027, item 4a: nenhuma regra, número, data, corte ou decisão muda. Cada um da versão
    longa está no texto curto, na lista de verificação ou na lista do que foi movido e cortado; e o texto curto não traz
    nenhum que a longa não tinha, salvo as datas dos dois pedidos e os endereços novos. Uma decisão posterior que traga
    um número novo entra em `novos`."""
    caminho = PT if lingua == "pt" else EN
    longa, curta = _pecas(_longa(lingua)), _pecas(caminho.read_text(encoding="utf-8"))
    outras = [_pecas(x[lingua].read_text(encoding="utf-8")) for x in (LISTA, VERSAO_CURTA)]
    assert len(longa) > 300
    assert sorted(longa - curta - outras[0] - outras[1]) == []
    do_repositorio = {"https:", "github.com", "robertochiocca", "chiocca", "blob", "docs", "en", caminho.name}
    enderecos = {VERSAO_CURTA[lingua].name, VERSAO_LONGA, *do_repositorio}
    novos = {_data("2027-01-01", lingua), _data("2027-01-02", lingua), *enderecos}
    assert sorted(curta - longa - novos) == []


@pytest.mark.parametrize("lingua", ["pt", "en"])
def test_as_duas_frases_que_voltaram_estao_no_texto_e_nao_mais_entre_os_cortes(lingua: str) -> None:
    """Pedido de Roberto de 02/01/2027, item 2: a sobra que talvez nem esteja na simulação (1.1) e o US-EXP-009, que já
    mediu as secundárias dentro desses decis (1.3)."""
    texto, lista = _textos()[lingua], VERSAO_CURTA[lingua].read_text(encoding="utf-8")
    da_simulacao, da_resposta = {
        "pt": ("A simulação não guarda a ligação entre companhias do mesmo exercício, e por isso essa sobra talvez nem "
               "esteja nela.",
               "O US-EXP-009 já mediu isso de 2011 a 2024, e por isso a resposta tem de vir de exercícios ainda não "
               "vistos"),
        "en": ("The simulation does not keep the link between companies of the same fiscal year, and so that remainder "
               "may not even be in it.",
               "US-EXP-009 already measured this from 2011 to 2024, and so the answer has to come from fiscal years "
               "not yet seen"),
    }[lingua]  # fmt: skip
    assert da_simulacao in _linha(_sub(texto, "### 1.1 ", "### 1.2 "), "- **(i)**")
    secundarias = {"pt": "| As secundárias nos decis de ROA", "en": "| The secondary questions within ROA"}[lingua]
    assert da_resposta in _linha(_sub(texto, "### 1.3 ", "\n## 2. "), secundarias)
    cortes = [x.split(" | ")[0] for x in _secao(lista, "## 4. ").splitlines() if x.startswith("| ")]
    nao_mais = {"pt": ("talvez nem esteja", "US-EXP-009", "ainda não vistos"),
                "en": ("may not even be", "US-EXP-009", "not yet seen")}[lingua]  # fmt: skip
    assert len(cortes) > 20 and not [x for x in cortes if any(v in x for v in nao_mais)]
    volta = {"pt": "**Duas frases voltaram em 02/01/2027, a pedido de Roberto:**",
             "en": "**Two sentences came back on 2027-01-02, at Roberto's request:**"}[lingua]  # fmt: skip
    assert volta in _secao(lista, "## 1. ")


def test_a_lista_do_movido_e_do_cortado_tem_motivo_em_cada_linha() -> None:
    """Pedido de Roberto de 01/01/2027, item 4e. Cada linha diz o quê, de onde e o motivo; cada destino existe; e cada
    trecho citado como cortado estava na versão longa e não está na curta."""
    linhas = {}
    for lingua, caminho in VERSAO_CURTA.items():
        texto = caminho.read_text(encoding="utf-8")
        assert {"pt": "**Nenhuma regra, número, data, corte ou decisão mudou.**",
                "en": "**No rule, number, date, cutoff or decision changed.**"}[lingua] in texto  # fmt: skip
        assert f"/blob/{VERSAO_LONGA}/" in texto
        curta, lista = _textos()[lingua], LISTA[lingua].read_text(encoding="utf-8")
        tabelas = []
        for n, colunas in ((2, 4), (3, 2), (4, 3)):
            celulas = [[c.strip() for c in re.split(r" \| ", x.strip("| "))] for x in _secao(texto, f"## {n}. ")
                       .splitlines() if x.startswith("| ") and "---" not in x][1:]  # fmt: skip
            assert celulas and all(len(c) == colunas and all(c) for c in celulas), (lingua, n)
            tabelas.append(celulas)
        linhas[lingua] = [len(t) for t in tabelas]
        longa, no_curto = (re.sub(r"\s+", " ", x).casefold() for x in (_longa(lingua), curta))
        citados = [q.casefold() for c in tabelas[2] for q in re.findall(r'"([^"]{9,})"', c[0])]
        assert len(citados) >= 9 and all(q in longa and q not in no_curto for q in citados), lingua
        for celula in (*(c[2] for c in tabelas[0]), *(c[1] for c in tabelas[1])):
            da_lista, do_texto = (celula, "") if {"pt": "lista", "en": "checklist"}[lingua] in celula else ("", celula)
            if ";" in da_lista:  # "lista de verificação, seção 6; os nomes dos dez estão também no anexo A"
                da_lista, do_texto = da_lista.split(";", 1)
            for n in re.findall(r"(?<![\d.])\d+(?:\.\d+)?", da_lista):
                assert f"\n## {n}. " in lista, (lingua, celula)
            for n in re.findall(r"(?<![\d.])\d+(?:\.\d+)?", do_texto):
                assert f"\n{'###' if '.' in n else '##'} {n}{' ' if '.' in n else '. '}" in curta, (lingua, celula)
            for letra in re.findall(r"(?:anexo|annex) ([AB])", do_texto):
                assert f"\n## {'Anexo' if lingua == 'pt' else 'Annex'} {letra}. " in curta
    assert linhas["pt"] == linhas["en"]


# --- a pergunta principal, as fronteiras e os fatores -----------------------------------------------------------------


def test_empresa_anos_planejadas_do_resultado_registrado() -> None:
    por_exercicio = _json(RAIZ / "docs" / "eua_resultado.json")["por_exercicio"]
    planejadas = sum(por_exercicio[str(a)]["avaliadas_v1"] for a in range(2020, 2025))
    for lingua, texto in _textos().items():
        assert f"**{_num(planejadas, 0, lingua)}**" in _secao(texto, "## 3. ")


def test_fatores_fronteiras_e_poder_dos_resultados_do_laboratorio() -> None:
    """Cada número na linha da tabela que o nomeia, e não só em algum lugar do texto."""
    cal = _json(RESULTADOS / "PODER-CALIBRACAO-v1.json")
    seq = _json(RESULTADOS / "PODER-SEQUENCIAL-v1.json")
    r2a = [c for c in _json(RESULTADOS / "PODER-R2A-v1.json")["desenhos"]["celulas"] if len(c["exercicios"]) == 5]
    familia = {c["moldura"]: c["familias"]["c1_r2a"] for c in r2a}
    of, calibrado = seq["fronteiras"]["obrien_fleming"], cal["com_efeito"]["calibrado"]
    fatores = cal["escala_da_calibracao"]
    for lingua, texto in _textos().items():
        escala = _linha(texto, {"pt": "| Correção de escala |", "en": "| Scale correction |"}[lingua])
        assert [_num(round(v, 2), 2, lingua) for v in fatores.values()] == re.findall(r"\*\*([\d.,]+)\*\*", escala)
        factores = _linha(texto, {"pt": "**Os fatores**", "en": "**The factors**"}[lingua])
        assert not _faltam(factores, [_num(v, 4, lingua) for v in fatores.values()])
        tres = _secao(texto, "## 3. ")
        valores = {
            {"pt": "| t₁ planejada |", "en": "| Planned t₁ |"}[lingua]: _num(
                seq["fracao_de_informacao_planejada"], 3, lingua
            ),
            "| c₁ |": _num(of["c1"], 3, lingua),
            "| c₂ |": _num(of["c2"], 3, lingua),
            {"pt": "| Chance de rejeitar, com", "en": "| Chance of rejecting, with"}[lingua]: _num(
                100 * calibrado["obrien_fleming"]["taxa"], 1, lingua
            )
            + "%",
            {"pt": "| Chance de parar", "en": "| Chance of stopping"}[lingua]: _num(
                100 * calibrado["obrien_fleming_intermediaria"]["taxa"], 1, lingua
            )
            + "%",
            {"pt": "| Chance de rejeitar sem", "en": "| Chance of rejecting without"}[lingua]: _num(
                100 * cal["sem_efeito_calibrado"]["obrien_fleming"]["taxa"], 1, lingua
            )
            + "%",
        }
        for inicio, valor in valores.items():
            assert _linha(tres, inicio).endswith(f"| {valor} |"), (lingua, inicio)
        dois = _sub(texto, "### 1.2 ", "### 1.3 ")
        molduras = ("2011_2024", "2018_2024")
        com = [f"{100 * familia[m]['alguma']:.0f}%" for m in molduras]
        sem = [_num(100 * familia[m]["alguma_sem_efeito"], 1, lingua) + "%" for m in molduras]
        efeito = {"pt": ("| Com o efeito |", "| Sem efeito |"), "en": ("| With the effect |", "| Without an effect |")}
        for inicio, par in zip(efeito[lingua], (com, sem), strict=True):
            assert _linha(dois, inicio).endswith(f"| {par[0]} | {par[1]} |"), (lingua, inicio)


REFERENCIA_GOW = (
    "Gow, I. D., Ormazabal, G. {e} Taylor, D. J. (2010). Correcting for Cross-Sectional and Time-Series Dependence in "
    "Accounting Research. *The Accounting Review* 85(2):483-512. DOI `10.2308/accr.2010.85.2.483`."
)


def test_dependencia_no_erro_gow_ormazabal_taylor_na_secao_1_1() -> None:
    """Decisão de Roberto de 08/12/2026: na seção 1.1, a dependência que o bootstrap por companhia cobre e a que não
    cobre, com "compatível com" (nunca "causado por"), os 3 e 5 exercícios e as outras explicações; a referência no
    rascunho e na lista do laboratório."""
    from chiocca.confirmacao_eua import analises

    cal = _json(RESULTADOS / "PODER-CALIBRACAO-v1.json")
    n, pop = cal["replicas_nulas"], cal["populacao"]
    erros = {round(v / (2 * (n - 1)) ** 0.5, 3) for v in cal["escala_da_calibracao"].values()}
    assert len(erros) == 1  # o erro de Monte Carlo de cada desvio, cerca de 0,034
    assert (len(analises.EXERCICIOS_DA_INTERMEDIARIA), len(analises.EXERCICIOS)) == (3, 5)
    frases = {
        "pt": ("**O que o erro cobre (Gow, Ormazabal e Taylor, 2010).**", "é compatível com essa sobra",
               "3 exercícios na intermediária e 5 na final são poucos grupos",
               "para o erro subestimado não gerar falso positivo", "**O desvio pode ter outras explicações,**",
               f"{n} réplicas sem efeito", "a correção não mede a dependência que 2025 a 2029 venham a ter",
               '"anticonservador", no limite'),
        "en": ("**What the error covers (Gow, Ormazabal and Taylor, 2010).**", "is compatible with that remainder",
               "3 fiscal years at the interim and 5 at the final are too few groups",
               "so that an underestimated error does not produce a false positive",
               "**The deviation may have other explanations,**", f"{n} replicates without an effect",
               "the correction does not measure the dependence that 2025 to 2029 may have",
               '"anti-conservative", at the limit'),
    }  # fmt: skip
    for lingua, texto in _textos().items():
        s11 = _sub(texto, "### 1.1 ", "### 1.2 ")
        numeros = [
            _num(next(iter(erros)), 3, lingua),
            *(_num(pop[k], 0, lingua) for k in ("positivas", "empresa_anos")),
        ]
        assert not _faltam(s11, (*frases[lingua], *numeros)), lingua
        ref = "- " + REFERENCIA_GOW.format(e="e" if lingua == "pt" else "and")
        assert ref in _secao(texto, "## 10. ") and ref in _secao(LAB[lingua].read_text(encoding="utf-8"), "## 11. ")


def test_as_regras_de_decisao_com_os_numeros_do_codigo() -> None:
    """Holm com um p ausente (1.2), a regra de borda (3), a fração esperada e o limite da fração baixa (5, item 6), os
    downloads e a trava dos 68 trimestres (2) e os caminhos (6), com os números e os caminhos tirados do código."""
    from chiocca.confirmacao_eua import analises, calculo, decisao, relatorio, reserva
    from chiocca.eua import fsds, sec

    lo, hi = 0.04, 0.07
    for _ in range(60):
        meio = (lo + hi) / 2
        lo, hi = (meio, hi) if decisao.ps.gasto(meio, decisao.ALFA, decisao.TIPO) == 0 else (lo, meio)
    assert f"{lo:.4f}" == "0.0565" and math.isinf(decisao.fronteira_intermediaria(lo * 0.999).c1)
    c2 = NormalDist().inv_cdf(1 - decisao.ALFA)
    assert decisao.fronteira_final(decisao.fronteira_intermediaria(0.05), 0.4) == c2
    assert len(fsds.TRIMESTRES) == 68 and decisao.BONFERRONI == decisao.ALFA / 2
    frases = {
        "pt": {"0. ": [f'uma contagem de 1 a 4 aparece como "{relatorio.MENOS_DE_5}"',
                       'O zero aparece como 0 ("nenhuma" no texto), porque não identifica nenhuma companhia',
                       "Uma taxa só fica ausente quando o numerador vai de 1 a 4; com numerador 0, ela é 0"],
               "1.2": ["(Bonferroni para a família de 2)", "relatada como não calculada",
                       "Se faltarem os dois, nenhuma é testada"],
               "2. ": ["**Os 68 trimestres até 2025q4**", "o cálculo para, e isso vai para os desvios",
                       "Um arquivo de outro dia", "(`dff.csv`)", "Só as datas de entrega deles contam"],
               "3. ": ["a intermediária não testa, só descreve", "sem arredondar"],
               "5. ": ["só pelo formulário e pela data", "Se faltar um trimestre", "na intermediária e 1 na final",
                       "a intermediária testa, mas não pode parar", "a intermediária testa do mesmo jeito"],
               "6. ": ["Sem o registro e o carimbo, o código recusa escrever nessas pastas"]},
        "en": {"0. ": ['a count from 1 to 4 is shown as "fewer than 5"',
                       'Zero is shown as 0 ("none" in the text), because it identifies no company',
                       "A rate is left out only when its numerator is from 1 to 4; with a numerator of 0, it is 0"],
               "1.2": ["(Bonferroni for the family of 2)", "reported as not calculated",
                       "If both are missing, neither is tested"],
               "2. ": ["**The 68 quarters up to 2025q4**", "the calculation stops, and this goes into the deviations",
                       "A file from another day", "(`dff.csv`)", "Only their filing dates count"],
               "3. ": ["the interim does not test, it only describes", "unrounded"],
               "5. ": ["only by the form and the date", "If a quarter", "at the interim and 1 at the final",
                       "the interim tests but cannot stop", "the interim tests all the same"],
               "6. ": ["Without the registry and the stamp, the code refuses to write into these folders"]},
    }  # fmt: skip
    pasta = {"pt": "`data/eua/confirmacao/<análise>/`", "en": "`data/eua/confirmacao/<analysis>/`"}
    for lingua, texto in _textos().items():
        secoes = {k: _secao(texto, f"## {k}") for k in ("0. ", "2. ", "3. ", "5. ", "6. ")}
        secoes["1.2"] = _sub(texto, "### 1.2 ", "### 1.3 ")
        for chave, lista in frases[lingua].items():
            assert not _faltam(secoes[chave], lista), (lingua, chave)
        assert _num(decisao.BONFERRONI, 3, lingua) in secoes["1.2"] and pasta[lingua] in secoes["2. "]
        assert _num(decisao.BORDA, 2, lingua) in secoes["3. "]
        assert f"= {_num(c2, 5, lingua)}," in secoes["3. "]  # Φ⁻¹(0,95), sem arredondar
        esperada = _num(decisao.fracao_esperada(analises.INTERMEDIARIA), 3, lingua)
        seis = _linha(secoes["5. "], "| 6 |")
        assert not _faltam(seis, (esperada, _num(lo, 4, lingua), f"(c₂ = {_num(c2, 5, lingua)})", _num(0.3, 2, lingua)))
        assert calculo.METADE == 0.5 and {"pt": "abaixo de metade", "en": "below half"}[lingua] in secoes["5. "]
        manifestos = [p.relative_to(RAIZ).as_posix() for p in (reserva.MANIFESTO_DA_CONFIRMACAO, sec.MANIFESTO)]
        assert not _faltam(secoes["2. "], manifestos)
        pastas = [p.relative_to(RAIZ).as_posix() for p in (*relatorio.PASTAS.values(), relatorio.DESVIOS)]
        assert not _faltam(secoes["6. "], pastas), lingua


# --- as descrições ----------------------------------------------------------------------------------------------------

REFERENCIAS_DOS_DECIS_DE_DESEMPENHO = (
    "Kothari, S. P., Leone, A. J. {e} Wasley, C. E. (2005). Performance matched discretionary accrual measures. "
    "*Journal of Accounting and Economics* 39(1):163-197. DOI `10.1016/j.jacceco.2004.11.002`.",
    "Collins, D. W., Pungaliya, R. S. {e} Vijh, A. M. (2017). The Effects of Firm Growth and Model Specification "
    "Choices on Tests of Earnings Management in Quarterly Settings. *The Accounting Review* 92(2):69-100. DOI "
    "`10.2308/accr-51551`.",
)


def test_as_descricoes_dizem_que_nao_decidem_e_citam_as_funcoes_do_codigo() -> None:
    """A seção 1.3: nenhuma descrição decide nada; a DR simples é a da principal sem reamostragens e sem tabela ano a
    ano; e cada descrição decidida por Roberto de 08/12 a 14/12/2026 tem a linha dela, com a função do código."""
    from chiocca.confirmacao_eua import analises, calculo
    from chiocca.eua import mapa

    assert callable(calculo.nos_decis_de_desempenho) and list(calculo.DESEMPENHO) == ["roa", "crescimento_das_vendas"]
    assert calculo.DESEMPENHO["roa"] is calculo.roa
    assert calculo.DESEMPENHO["crescimento_das_vendas"] is calculo.crescimento_das_vendas
    assert mapa.FLUXO["lucro_liquido"] == ("NetIncomeLoss", "ProfitLoss")
    assert callable(calculo.jackknife_por_exercicio) and callable(calculo.secundarias_nos_decis_de_desempenho)
    assert inspect.signature(calculo.teste_c1).parameters["valor"].default == "alavancagem"
    assert callable(calculo.partes_do_v1)
    assert calculo.PARTES_DO_V1 == dict(zip(("mscore", "dpo", "juro"), calculo.SINAIS_DO_V1, strict=True))
    n_inter, n_final = (len(analises.ANALISES[n].exercicios) for n in (analises.INTERMEDIARIA, analises.FINAL))
    linhas = {
        "pt": {
            "| Jackknife por exercício |": (
                f"intermediária ({n_inter} valores: sem 2025, sem 2026 e sem 2027) e final ({n_final} valores)",
                "`calculo.jackknife_por_exercicio`", "com os mesmos decis"),
            "| v1 nos decis do Z'' de Altman |": ("intermediária e final", "DR simples"),
            "| v1 nos decis de ROA e, à parte, nos de crescimento das vendas |": (
                "intermediária e final", "DR simples", "Kothari, Leone e Wasley, 2005", "Collins, Pungaliya e Vijh"),
            "| Cada parte do v1 |": (
                "intermediária e final", "DR simples do alerta do M-score, do DPO e do juro implícito",
                "pelo corte congelado", "`calculo.partes_do_v1`",
                "só onde ele é calculável, com os decis refeitos ali e a contagem ao lado"),
            "| As secundárias nos decis de ROA e, à parte, nos de crescimento |": (
                "final, fora do Holm", "o R2a pela DR simples", "a C1 pelo coeficiente ± 1,96 × erro, sem z",
                "`calculo.secundarias_nos_decis_de_desempenho`", "se a ligação é só desempenho"),
            "| Variante (d) do M-score": ("| final |", "M > −1,78", "com intervalo"),
            "| Leitura anual |": ("todo ano", "com intervalo"),
        },
        "en": {
            "| Jackknife by fiscal year |": (
                f"interim ({n_inter} values: without 2025, without 2026 and without 2027) and final ({n_final} values)",
                "`calculo.jackknife_por_exercicio`", "with the same deciles"),
            "| v1 within the deciles of Altman's Z'' |": ("interim and final", "simple RD"),
            "| v1 within ROA deciles and, separately, within sales-growth deciles |": (
                "interim and final", "simple RD", "Kothari, Leone and Wasley, 2005", "Collins, Pungaliya and Vijh"),
            "| Each part of v1 |": (
                "interim and final",
                "simple RD of the alert of the M-score, of the DPO and of the implied interest rate",
                "by the frozen cutoff", "`calculo.partes_do_v1`",
                "only where it is computable, with the deciles recomputed there and the count beside it"),
            "| The secondary questions within ROA deciles and, separately, within growth deciles |": (
                "final, outside Holm", "R2a by the simple RD", "C1 by the coefficient ± 1.96 × error, with no z",
                "`calculo.secundarias_nos_decis_de_desempenho`", "whether the link is only performance"),
            "| Variant (d) of the M-score": ("| final |", "M > −1.78", "with an interval"),
            "| Annual reading |": ("every year", "with an interval"),
        },
    }  # fmt: skip
    comuns = ("`calculo.nos_decis_de_desempenho`", "`calculo.roa`", "`calculo.crescimento_das_vendas`",
              "`lucro_liquido` (`NetIncomeLoss`, ", "`ProfitLoss`)", "`receita_liquida`",
              "`estudo.motores`")  # fmt: skip
    frases = {
        "pt": ("Nenhuma tem teste, decide alguma coisa ou muda o desenho, as fronteiras, o número de exercícios ou as "
               "perguntas.", "pela mesma função, mas sem reamostragens",
               "sem tabela ano a ano, porque as células ficam pequenas",
               '"Com intervalo" quer dizer ± 1,96 × o erro do bootstrap da principal',
               "÷ [(ativo total em t + ativo total em t−1) ÷ 2]", "(receita em t − receita em t−1) ÷ receita em t−1",
               "com o ativo médio ≤ 0 ou com a receita em t−1 ≤ 0", "o v2 e a regra boba", "nenhuma saída os traz"),
        "en": ("None has a test, decides anything or changes the design, the boundaries, the number of fiscal years or "
               "the questions.", "by the same function, but without resamples", "with no year-by-year table, because "
               "the cells become small", "\"With an interval\" means ± 1.96 × the main question's bootstrap error",
               "÷ [(total assets in t + total assets in t−1) ÷ 2]", "(revenue in t − revenue in t−1) ÷ revenue in t−1",
               "with average assets ≤ 0 or with revenue in t−1 ≤ 0", "v2 and the simple rule",
               "no output carries them"),
    }  # fmt: skip
    for lingua, texto in _textos().items():
        secao = _sub(texto, "### 1.3 ", "## 2. ")
        assert not _faltam(secao, (*comuns, *frases[lingua])), lingua
        for inicio, pedacos in linhas[lingua].items():
            assert not _faltam(_linha(secao, inicio), pedacos), (lingua, inicio)
        for ref in REFERENCIAS_DOS_DECIS_DE_DESEMPENHO:
            assert f"- {ref.format(e='e' if lingua == 'pt' else 'and')}" in _secao(texto, "## 10. ")
        # o motivo de medir cada parte do v1 (item (b) da seção 7) aponta para a medida
        item_b = _linha(_secao(texto, "## 7. "), "- **(b) ")
        assert {"pt": "A seção 1.3 mede cada parte sozinha.", "en": "Section 1.3 measures each part alone."}[
            lingua
        ] in item_b


def test_a_contagem_da_emenda_parcial_e_a_limitacao_da_regra_das_versoes() -> None:
    """Decisões de Roberto de 13/12 e 14/12/2026 (EUA-19): a regra das versões fica a do estudo, e cada relatório conta,
    sem o desfecho, o que a emenda parcial muda, pela função que o código chama."""
    from chiocca.confirmacao_eua import calculo
    from chiocca.eua import emenda_parcial

    assert calculo.emenda_parcial is emenda_parcial and callable(emenda_parcial.compara)
    frases = {
        "pt": (["não usam o desfecho (`chiocca/eua/emenda_parcial.py`)",
                "A versão original é o último 10-K entregue até o corte",
                "na data de referência, conta por conta", "(4), sem receita, e (5), sem nenhum sinal calculável",
                "na amostra das três perguntas, a das avaliadas pelo v1",
                "as que têm o 10-K original entregue depois do corte"],
               ["- **(i) A 10-K/A parcial como versão usada (EUA-19).**", '"pelo menos um valor de uma tag do mapa"',
                "só para menos dados, nunca para valores trocados",
                "Não é desvio: é uma limitação da regra, de gravidade média"]),
        "en": (["do not use the outcome (`chiocca/eua/emenda_parcial.py`)",
                "The original version is the last 10-K filed by the cutoff",
                "on the reference date, account by account", "(4), no revenue, and (5), no computable signal",
                "the sample of the three questions, that of the company-years evaluated by v1",
                "those whose original 10-K was filed after the cutoff"],
               ["- **(i) The partial 10-K/A as the version used (EUA-19).**", '"at least one value of a map tag"',
                "only toward less data, never toward swapped values",
                "It is not a deviation: it is a limitation of the rule, of medium severity"]),
    }  # fmt: skip
    for lingua, texto in _textos().items():
        descricao, limitacao = frases[lingua]
        assert not _faltam(_sub(texto, "### 1.3 ", "## 2. "), descricao), lingua
        assert not _faltam(_secao(texto, "## 7. "), limitacao), lingua


# --- as limitações ----------------------------------------------------------------------------------------------------


def test_limitacoes_herdadas_com_os_numeros_registrados_depois_do_resultado() -> None:
    """Seção 7: as ressalvas EUA-06e, EUA-03, EUA-02 e EUA-01, cada número na linha dele, do JSON das contagens depois
    do resultado (docs/eua_depois_do_resultado_contagens.json), e a frase de que as contagens não são teste."""
    c = _json(RAIZ / "docs" / "eua_depois_do_resultado_contagens.json")
    e, v1 = c["e_passivo_e_repetidas"], c["composicao_do_v1"]
    assert v1["so_dpo"] + v1["so_juro"] + v1["so_mscore"] + v1["mais_de_um"] == v1["em_alerta_v1"]
    esperado = [
        (e["nao_financeiras_na_amostra"], 0, ""),
        (e["regra_do_passivo_total"]["diferenca_sem_minoritarios"], 0, ""),
        (e["reserva_sem_minoritarios_com_minoritarios_em_outra_tag"], 0, ""),
        (100 * v1["mscore_calculavel"] / v1["nao_financeiras"], 1, "%"),
        *((v1[k], 0, "") for k in ("em_alerta_v1", "so_dpo", "so_juro", "so_mscore", "mais_de_um")),
    ]
    frase = {"pt": "Nenhuma limitação é testada nem muda as perguntas, as definições, as fronteiras ou o código.",
             "en": "No limitation is tested or changes the questions, the definitions, the boundaries or the "
                   "code."}  # fmt: skip
    for lingua, texto in _textos().items():
        secao = _secao(texto, "## 7. ")
        assert not _faltam(secao, [f"({x})" for x in ("EUA-06e", "EUA-03", "EUA-02", "EUA-01")]), lingua
        assert frase[lingua] in secao.splitlines()[2]
        valores = re.findall(r"^\| \([ab]\) .+ \| (?:no máximo |at most )?([\d.,]+%?) \|$", secao, re.M)
        assert valores == [_num(x, casas, lingua) + fim for x, casas, fim in esperado], lingua
        assert re.findall(r"^- \*\*\(([a-z])\) ", secao, re.M) == list("abcdefghij")


REFERENCIAS_DAS_LIMITACOES = {
    "karpoff": "Karpoff, J. M., Koester, A., Lee, D. S. {e} Martin, G. S. (2017). Proxies and Databases in Financial "
    "Misconduct Research. *The Accounting Review* 92(6):129-163. DOI `10.2308/accr-51766`.",
    "hribar": "Hribar, P. {e} Collins, D. W. (2002). Errors in estimating accruals: implications for empirical "
    "research. *Journal of Accounting Research* 40(1):105-134.",
    "dyck": "Dyck, A., Morse, A. {e} Zingales, L. (2024). How pervasive is corporate fraud? *Review of Accounting "
    "Studies* 29(1):736-769. DOI `10.1007/s11142-022-09738-5`.",
}


def test_limitacoes_do_desfecho_e_das_medidas_do_plano_de_09_12() -> None:
    """Plano de Roberto de 09/12/2026, item 2: na seção 7, só texto, o desfecho como uma declaração (Karpoff et al.,
    2017), os negativos com casos não descobertos (Dyck, Morse e Zingales), a descoberta entre as empresas em
    dificuldade e o TATA com Hribar e Collins (2002). O TATA do código congelado é pelo fluxo de caixa, e o caixa
    operacional do mapa congelado começa pelo total: o texto diz isso, e o teste confere no código. A referência de
    Dyck, Morse e Zingales, que traz no título a palavra proibida, fica só na lista do laboratório."""
    from chiocca.eua import mapa
    from chiocca.sinais import mscore

    fonte = inspect.getsource(mscore.tata)
    assert 'conta(t, "lucro_operacoes_continuadas") - conta(t, "caixa_operacional")' in fonte
    assert 'conta(t, "ativo_total")' in fonte
    assert mapa.FLUXO["caixa_operacional"][0] == "NetCashProvidedByUsedInOperatingActivities"
    frases = {
        "pt": ("**(e) O desfecho é uma declaração, e não má conduta.**", "Karpoff, Koester, Lee e Martin (2017)",
               "Audit Analytics", "Dyck, Morse e Zingales (2024", "é um piso",
               "(ressalva de interpretação, não um teste)", "(Hribar e Collins, 2002)", "sai do fluxo de caixa",
               "aquisições, operações descontinuadas e conversão cambial", "leitura nossa"),
        "en": ("**(e) The outcome is a statement, and not misconduct.**", "Karpoff, Koester, Lee and Martin (2017)",
               "Audit Analytics", "Dyck, Morse and Zingales (2024", "is a floor",
               "(an interpretation caveat, not a test)", "(Hribar and Collins, 2002)",
               "comes from the cash flow statement", "acquisitions, discontinued operations and currency translation",
               "our reading"),
    }  # fmt: skip
    numeros = {"pt": ("1.243", "| 109 | 1.008 |", "| 2,6% | 42,6% |", "| 13% | 61% |"),
               "en": ("1,243", "| 109 | 1,008 |", "| 2.6% | 42.6% |", "| 13% | 61% |")}  # fmt: skip
    for lingua, texto in _textos().items():
        secao = _secao(texto, "## 7. ")
        codigo = ("`chiocca/sinais/mscore.py`", "`NetCashProvidedByUsedInOperatingActivities`")
        assert not _faltam(secao, (*frases[lingua], *numeros[lingua], *codigo)), lingua
        e, referencias = ("e" if lingua == "pt" else "and"), _secao(texto, "## 10. ")
        for chave in ("karpoff", "hribar"):
            assert "- " + REFERENCIAS_DAS_LIMITACOES[chave].format(e=e) in referencias, (lingua, chave)
        assert "Dyck" not in referencias
        lista = _secao(LAB[lingua].read_text(encoding="utf-8"), "## 11. ")
        assert "- " + REFERENCIAS_DAS_LIMITACOES["dyck"].format(e=e) in lista


def test_limitacao_j_da_injecao_sintetica_com_os_numeros_do_us_exp_010() -> None:
    """Decisão de Roberto de 14/12/2026, item 2: na seção 7, o item (j), só interpretação. Os números citados vêm de
    US-EXP-010-v1.json, cada um na célula dele, e as leituras que a tabela afirma (o v1 sensível à receita desde 1% e só
    em 10% na despesa, a C1 sensível às duas desde 1%, o R2a contrário nas duas, o M-score calculável em cerca de um
    quarto) são conferidas no resultado; a margem não entra."""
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
    frases = {
        "pt": ("não mostra que o v1 detecta manipulação por accruals em geral",
               "só interpretação, escrita antes de ver os dados reservados",
               "quando a tag de fornecedores inclui as despesas a pagar",
               "Os da margem não entram", "](laboratorio/resultados/US-EXP-010-v1.md)", "cerca de um quarto"),
        "en": ("does not show that v1 detects accrual manipulation in general", "interpretation only, written before "
               "seeing the reserved data", "when the payables tag includes accrued expenses",
               "The margin ones do not go in", "](lab/results/US-EXP-010-v1.md)", "about a quarter"),
    }  # fmt: skip
    for lingua, texto in _textos().items():
        secao = _secao(texto, "## 7. ")
        j = secao[secao.index("- **(j) ") :]
        assert not _faltam(j, frases[lingua]), lingua
        pp = {k: e5._pp(med[k]["diferenca"], lingua) for k in med}
        celulas = {
            "| v1 |": (pp[("receita", "v1", 0.01)], pp[("despesa", "v1", 0.1)]),
            "| C1 |": (pp[("receita", "C1", 0.01)], pp[("despesa", "C1", 0.01)]),
        }
        for inicio, pares in celulas.items():
            _, _, receita, despesa, _ = _linha(j, inicio).split("|")
            assert pares[0] in receita and pares[1] in despesa, (lingua, inicio)
        contagens = (med[("despesa", "mscore", 0.01)]["empresa_anos"], elegiveis, textos._tag_larga(res))
        assert not _faltam(j, [e5._n(x, lingua) for x in contagens])
        assert not re.search(r"86[.,]55|66[.,]9", j)  # os números da margem


# --- o anexo A, os arquivos do laboratório e a lista de verificação ---------------------------------------------------


def _registro_dos_eua() -> dict[str, str]:
    reg = _json(RAIZ / "docs" / "eua_codigo_congelado.json")
    out: dict[str, str] = {}
    for valor in reg.values():
        if isinstance(valor, dict):
            out.update({k: v for k, v in valor.items() if isinstance(v, str) and re.fullmatch(r"[0-9a-f]{64}", v)})
    return out


def test_sha256_da_tabela_dos_arquivos_no_anexo_a() -> None:
    t = _textos()
    linhas = LINHA.findall(_secao(t["pt"], "## Anexo A. "))
    assert len(linhas) == 14 and linhas == LINHA.findall(t["pt"])
    assert LINHA.findall(_secao(t["en"], "## Annex A. ")) == LINHA.findall(t["en"]) == linhas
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


@pytest.mark.parametrize("lingua", ["pt", "en"])
def test_os_arquivos_do_laboratorio_que_entram_no_registro_e_os_que_saem(lingua: str) -> None:
    """Decisão de Roberto de 31/12/2026: do laboratório, o registro congela só o que faz a conta, e a reserva entra pela
    proteção. As duas listas da lista de verificação (seção 6) são as do código; o texto traz os números, a regra, o
    valor guardado (seção 4.1) e os nomes dos dez (anexo A)."""
    from chiocca.confirmacao_eua import registro
    from chiocca.laboratorio import saida

    texto, lista = _textos()[lingua], LISTA[lingua].read_text(encoding="utf-8")
    secao = _secao(lista, "## 6. ")
    linhas = re.findall(r"^\| \[`(\S+)`\]\((?:\.\./)+(\S+)\) \| [^|]+ \|$", secao, re.M)
    arquivos = [link for _, link in linhas]
    assert arquivos == [registro.LABORATORIO + nome for nome, _ in linhas]
    importados = {a for a in registro.importados() if a.startswith(registro.LABORATORIO)}
    entram, total = len(registro.DO_LABORATORIO), len(importados)
    assert arquivos[:entram] == list(registro.DO_LABORATORIO)
    assert len(arquivos) == total and set(arquivos) == importados
    quatro_um, anexo = _sub(texto, "### 4.1 ", "## 5. "), _secao(texto, "## " + TITULOS[lingua][12])
    no_texto = {Path(c).name for c, _, _ in LINHA.findall(anexo)} | set(re.findall(r"`(\w+\.py)`", anexo))
    assert {Path(a).name for a in registro.DO_LABORATORIO} <= no_texto
    minimo = saida.MINIMO_DE_COMPANHIAS
    frases = {
        "pt": ((f"importa {total} arquivos do laboratório: {entram} entram, e {total - entram} saem",
                f"o {minimo} de `saida.py`", "Sem ele no registro, ela ficaria menos protegida"),
               (f"importa {total} arquivos do laboratório: {entram} entram, e {total - entram} saem",
                "no lugar da regra de 08/12/2026", f"menos de {minimo} companhias",
                "Sem ele, ela ficaria menos protegida", "`tests/test_confirmacao_eua_inteira.py`")),
        "en": ((f"imports {total} files of the laboratory: {entram} enter, and {total - entram} stay out",
                f"the {minimo} of `saida.py`", "Without it in the registry, the reserve would be less protected"),
               (f"imports {total} files of the laboratory: {entram} enter, and {total - entram} stay out",
                "in place of the rule of 2026-12-08", f"fewer than {minimo} companies",
                "Without it, the reserve would be less protected", "`tests/test_confirmacao_eua_inteira.py`")),
    }[lingua]  # fmt: skip
    assert not _faltam(quatro_um, frases[0]) and not _faltam(secao, frases[1])
    fora = {"pt": "**oito arquivos do laboratório que o cálculo só importa**",
            "en": "**eight files of the laboratory that the calculation only imports**"}[lingua]  # fmt: skip
    assert total - entram == 8 and fora in lista and "| `minimo_de_companhias` |" in lista
    assert _data("2026-12-31", lingua) in secao


def test_o_ensaio_em_detalhe_na_lista_de_verificacao() -> None:
    """O que saiu da seção 9.3 (item 4 do pedido de 01/01/2027): as análises do ensaio, as planejadas, a reserva que o
    protege e as saídas só agregadas, na seção 7 da lista, com as datas e o rótulo do código. O texto guarda a regra."""
    from chiocca.confirmacao_eua import analises, ensaio

    assert ensaio.ROTULO["pt"].casefold().rstrip(".") == "ensaio do código, não é resultado"
    assert ensaio.ROTULO["en"].casefold().rstrip(".") == "code rehearsal, not a result"
    inter, final = (analises.ENSAIO[n] for n in ("ensaio_intermediaria", "ensaio_final"))
    planejadas = analises.PLANEJADAS_DO_ENSAIO
    frases = {
        "pt": ("pela reserva da confirmação (`chiocca.confirmacao_eua.reserva`)", "qualquer trimestre depois de 2025q4",
               '"ensaio do código, não é resultado"', "`python -m chiocca.confirmacao_eua.ensaio`",
               "calculada antes do ensaio, com dados reais e os exercícios só até 2024",
               f"a média de {planejadas[0]} a {planejadas[-1]} vezes 5", "o ensaio não o traz"),
        "en": ("through the confirmation reserve (`chiocca.confirmacao_eua.reserva`)", "any quarter after 2025q4",
               '"code rehearsal, not a result"', "`python -m chiocca.confirmacao_eua.ensaio`",
               "computed before the rehearsal, with real data and fiscal years only up to 2024",
               f"the {planejadas[0]} to {planejadas[-1]} mean times 5", "the rehearsal does not include it"),
    }  # fmt: skip
    regra = {
        "pt": ("não é evidência, só confere o código", "Nenhum dado reservado é lido",
               "têm de bater com as do resultado registrado e do US-EXP-005", "roda de novo no commit a congelar"),
        "en": ("is not evidence, it only checks the code", "No reserved data is read",
               "must match those of the registered result and of US-EXP-005", "runs again on the commit to be frozen"),
    }  # fmt: skip
    for lingua, texto in _textos().items():
        secao = _secao(LISTA[lingua].read_text(encoding="utf-8"), "## 7. ")
        datas = [x for a in (inter, final) for x in (_data(a.ultima_data_8k, lingua), a.ultimo_trimestre)]
        assert not _faltam(secao, (*frases[lingua], *datas)), lingua
        nove = _sub(texto, "### 9.3 ", "## 10. ")
        assert not _faltam(nove, regra[lingua]), lingua
        assert f"{final.exercicios[0]} {'a' if lingua == 'pt' else 'to'} {final.exercicios[-1]}" in nove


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
    for lang, aviso in (("pt", "nada aqui foi feito"), ("en", "nothing here has been done")):
        texto = LISTA[lang].read_text(encoding="utf-8")
        datas = (_data(primeira, lang), _data("2027-03-31", lang), _data("2027-03-15", lang))
        assert aviso in texto and not _faltam(texto, datas), lang
        assert f"`{registro}.ots`" not in texto  # um carimbo só, em docs/carimbos (decisão de 08/12/2026)
        for caminho in (registro, carimbo, f"{carimbo}.ots", desvios, "chiocca/confirmacao_eua/registro.py",
                        "chiocca/confirmacao_eua/comando.py",
                        "tests/test_confirmacao_eua_congelado.py", PT.relative_to(RAIZ).as_posix()):  # fmt: skip
            assert f"`{caminho}`" in texto, (lang, caminho)
        # a tabela dos arquivos saiu da seção 4 do texto para o anexo A
        assert not re.search(r"tabela da seção 4|section 4 table|table of the text's section 4", texto)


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
        assert not _faltam(linha, frases), lang
        assert linha in _secao(texto, "## 5. ")
