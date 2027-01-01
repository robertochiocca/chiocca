"""O rascunho do pré-registro dos dois braços do Brasil (mensagens de Roberto de 28/12/2026): o que já foi decidido está
escrito com as mesmas palavras nas duas línguas, cada número sai dos JSONs já publicados, as datas saem da regra do
corte, e nada está congelado."""

from __future__ import annotations

import hashlib
import json
import re
from datetime import date, timedelta
from typing import Any

from chiocca.base import RAIZ
from chiocca.confirmacao_eua import registro as confirmacao
from chiocca.corte import data_corte
from chiocca.dois_bracos import abertura, copias, ensaio, leitura, lista, registro, setor_financeiro
from chiocca.laboratorio.brasil import bracos_proprios as x
from tests.test_laboratorio_bracos_proprios import FILA, IDIOMAS, PAGINAS, _faixa, _json, _n

RASCUNHO = {
    "pt": RAIZ / "docs" / "pre-registro-dois-bracos-rascunho.md",
    "en": RAIZ / "docs" / "en" / "two-arms-preregistration-draft.md",
}
ROADMAP = {"pt": RAIZ / "docs" / "roadmap.md", "en": RAIZ / "docs" / "en" / "roadmap.md"}
PRIMEIRA, ULTIMA = 2026, 2030  # os exercícios das cinco listas
DECIDIDO = {
    "pt": ("a versão 1 do índice, a congelada, e a demora para entregar",
           "depois de 30/04/2030 e depois de 30/04/2032",
           "é a correção para menos do ano ou de um trimestre",
           "vale como leitura, com esse nome, e nunca como \"venceu\"",
           "lê até 28/02/2027 e aprova junto com os dois programas"),
    "en": ("version 1 of the index, the frozen one, and the delay in filing",
           "after 2030-04-30 and after 2032-04-30",
           "is the downward correction of the year or of a quarter",
           "counts as a reading, under that name, and never as \"it won\"",
           "reads it by 2027-02-28 and approves it together with the two programs"),
}  # fmt: skip
SETE = {  # as sete respostas da mensagem de 28/12/2026, à noite
    "pt": ("O texto continua em rascunho.",
           "só nas duas leituras e só para tirar o que é norma nova",
           "Nada é contado em 2028, 2029 e 2031.",
           "Os dois programas são escritos já, pelo texto como está.",
           "A emenda de formato fica como está na seção 10, e cada uma ainda passa por Roberto.",
           "A frase do lacre está aceita e só entra no CLAUDE.md no dia do registro:",
           "A lista do motor v2 continua de pé"),
    "en": ("The text stays a draft.",
           "only at the two readings and only to take out what is a new standard",
           "Nothing is counted in 2028, 2029 and 2031.",
           "The two programs are written now, by the text as it is.",
           "The format amendment stays as it is in section 10, and each one still goes through Roberto.",
           "The seal's sentence is accepted and only enters CLAUDE.md on the day of the registration:",
           "Engine v2's list still stands"),
}  # fmt: skip

CONGELADOS = {  # a exceção do laboratório, da mensagem de 29/12/2026
    "pt": ("(exceção aprovada por Roberto em 29/12/2026)", "os oito são congelados, e só eles",
           "nada muda, nem um comentário, do dia do registro até a segunda leitura, depois de 30/04/2032",
           "ela vai para um arquivo novo, e os dois braços continuam com o antigo"),
    "en": ("(exception approved by Roberto on 2026-12-29)", "the eight are frozen, and only them",
           "nothing changes, not even a comment, from the registration day to the second reading, after 2032-04-30",
           "it goes into a new file, and the two arms stay with the old one"),
}  # fmt: skip


def _texto(lang: str) -> str:
    return RASCUNHO[lang].read_text(encoding="utf-8")


def _data(d: date, lang: str) -> str:
    return d.strftime("%d/%m/%Y") if lang == "pt" else d.isoformat()


def _le(caminho: str) -> dict[str, Any]:
    r: dict[str, Any] = json.loads((RAIZ / caminho).read_text(encoding="utf-8"))
    return r


@IDIOMAS
def test_e_rascunho_e_nada_esta_congelado(lang: str) -> None:
    inicio = _texto(lang).split("\n## ", 1)[0]
    rotulo = {"pt": "**Rascunho, não registrado: nada aqui está congelado nem carimbado.**",
              "en": "**Draft, not registered: nothing here is frozen or timestamped.**"}  # fmt: skip
    assert rotulo[lang] in inicio
    nome = RASCUNHO[lang].name
    registros = [p for p in (RAIZ / "docs").rglob("*.json") if re.search(r"congelad|registro", p.name)]
    assert registros and not [p.name for p in registros if nome in p.read_text(encoding="utf-8")]
    assert not [p for p in (RAIZ / "docs" / "carimbos").rglob("*") if "dois-bracos" in p.name]


@IDIOMAS
def test_o_que_roberto_decidiu_esta_no_rascunho_e_na_proposta(lang: str) -> None:
    decisao = {"pt": "## O que Roberto decidiu, em 28/12/2026", "en": "## What Roberto decided, on 2026-12-28"}[lang]
    da_proposta = PAGINAS[lang].read_text(encoding="utf-8").split(decisao, 1)[1]
    inicio = _texto(lang).split("\n## ", 1)[0]
    for frase in DECIDIDO[lang]:
        assert frase in da_proposta, frase
        assert frase in inicio, frase
    for pagina in (FILA, ROADMAP):  # as duas páginas apontam para o rascunho e dizem quando ele é lido
        texto = pagina[lang].read_text(encoding="utf-8")
        assert f"]({RASCUNHO[lang].name})" in texto and _data(date(2027, 2, 28), lang) in texto


def _secao(lang: str, n: int) -> str:
    return _texto(lang).split(f"\n## {n}. ", 1)[1].split("\n## ", 1)[0]


@IDIOMAS
def test_as_sete_respostas_estao_numeradas_na_secao_13(lang: str) -> None:
    linhas = [v for v in _secao(lang, 13).splitlines() if re.match(r"\d+\. ", v)]
    assert [v[:3] for v in linhas] == [f"{n}. " for n in range(1, 8)]
    assert not [f for f, linha in zip(SETE[lang], linhas, strict=True) if f not in linha]


@IDIOMAS
def test_o_arquivo_da_lista_fica_fechado_ate_a_segunda_leitura(lang: str) -> None:
    """O primeiro acréscimo da noite de 28/12/2026. A primeira leitura usa a lista refeita, e não o arquivo."""
    frase = {"pt": "só Roberto, sem abrir até a segunda leitura",
             "en": "only Roberto, without opening it until the second reading"}[lang]  # fmt: skip
    assert frase in _secao(lang, 4) and callable(lista.refaz)


@IDIOMAS
def test_a_guarda_do_dia_do_corte(lang: str) -> None:
    """O segundo acréscimo: em cada corte, do primeiro ao que a segunda leitura espera, a DFP e o ITR são guardados."""
    cortes = [data_corte(date(a, 12, 31)) for a in range(PRIMEIRA, ULTIMA + 2)]
    assert {(d.day, d.month) for d in cortes} == {(30, 4)} and [cortes[0].year, cortes[-1].year] == [2027, 2032]
    dia = {"pt": "30 de abril, de 2027 a 2032", "en": "April 30, from 2027 to 2032"}[lang]
    assert dia in _texto(lang).split("\n## ", 1)[0] and dia in _secao(lang, 4) and dia in _secao(lang, 12)
    script = (RAIZ / "scripts" / "guarda_a_coleta.sh").read_text(encoding="utf-8")
    assert "`scripts/guarda_a_coleta.sh --corte`" in _secao(lang, 4) and "--corte)" in script
    # a CVM refaz os arquivos aos domingos: há sempre um depois do corte e até o quinto dia útil
    for a in abertura.EXERCICIOS:
        dias = [data_corte(date(a, 12, 31)) + timedelta(days=n) for n in range(1, 15)]
        assert [d for d in dias if d.weekday() == 6 and d <= lista.prazo(a)]


@IDIOMAS
def test_a_tarefa_da_guarda_roda_em_30_de_abril_e_em_7_de_maio(lang: str) -> None:
    """A sessão agendada que Roberto pediu em 29/12/2026. Um dia só tem de servir nos seis anos: depois que a CVM refaz
    os arquivos, no domingo seguinte ao corte, e até o último dia da lista. A sessão roda no fim da tarde."""
    de_novo = (5, 7)
    for a in range(PRIMEIRA, ULTIMA + 2):
        corte = data_corte(date(a, 12, 31))
        (domingo,) = [d for n in range(1, 8) if (d := corte + timedelta(days=n)).weekday() == 6]
        assert domingo <= date(a + 1, *de_novo)
        assert a > ULTIMA or date(a + 1, *de_novo) <= lista.prazo(a)
    dia = {"pt": "7 de maio", "en": "May 7"}[lang]
    linhas = [v for v in _secao(lang, 12).splitlines() if v.startswith("| ") and dia in v]
    assert dia in _secao(lang, 4) and len(linhas) == 1
    frases = {
        "pt": ("A tarefa agendada foi criada em 31/12/2026", "a sessão da lista roda o mesmo comando antes"),
        "en": ("The scheduled task was created on 2026-12-31", "the list's session runs the same command first"),
    }  # fmt: skip
    assert not [f for f in frases[lang] if f not in _secao(lang, 4)]
    falta = {"pt": "Juntar os dois repositórios à tarefa", "en": "Attaching the two repositories to the task"}[lang]
    assert falta in _secao(lang, 13)
    assert not re.search("Ela só é criada se Roberto pedir|only created if Roberto asks", _texto(lang))
    como = {"pt": "docs/como-reproduzir.md", "en": "docs/en/how-to-reproduce.md"}[lang]
    texto = (RAIZ / como).read_text(encoding="utf-8")
    assert dia in texto and "scripts/guarda_a_coleta.sh --corte" in texto


@IDIOMAS
def test_em_7_de_abril_a_tarefa_so_confere_os_repositorios(lang: str) -> None:
    """Pedido de Roberto de 31/12/2026: falta tempo para ligar o que faltar, e nesse dia nada é guardado."""
    dia, pedido = {"pt": ("7 de abril", "a pedido de Roberto (31/12/2026)"),
                   "en": ("April 7", "at Roberto's request (2026-12-31)")}[lang]  # fmt: skip
    nada = {"pt": "Nesse dia, não guarda nada", "en": "On that day, it stores nothing"}[lang]
    assert not [f for f in (dia, pedido, nada, "`--confere`") if f not in _secao(lang, 4)]
    (linha,) = [v for v in _secao(lang, 12).splitlines() if v.startswith("| ") and dia in v]
    assert {"pt": "sem guardar nada", "en": "storing nothing"}[lang] in linha
    como = {"pt": "docs/como-reproduzir.md", "en": "docs/en/how-to-reproduce.md"}[lang]
    (paragrafo,) = [v for v in (RAIZ / como).read_text(encoding="utf-8").splitlines() if "--corte" in v]
    assert not [f for f in (dia, pedido, nada, "`--confere`") if f not in paragrafo]
    assert "--confere)" in (RAIZ / "scripts" / "guarda_a_coleta.sh").read_text(encoding="utf-8")


@IDIOMAS
def test_o_que_acontece_se_a_versao_do_corte_se_perder(lang: str) -> None:
    frases = {
        "pt": ("a companhia sai daquele exercício nos dois braços, antes de a lista ser feita",
               "aquele trimestre não é comparado", "Nenhuma outra versão entra no lugar."),
        "en": ("the company leaves that fiscal year in both arms, before the list is made",
               "that quarter is not compared", "No other version takes its place."),
    }  # fmt: skip
    assert not [f for f in frases[lang] if f not in _secao(lang, 4)] and callable(copias.no_corte)


@IDIOMAS
def test_a_leitura_le_a_dfp_das_mesmas_copias_da_lista(lang: str) -> None:
    """Sem isso, uma data que a CVM mudasse anos depois numa só companhia pararia a leitura inteira."""
    frase = {"pt": "é lida das mesmas cópias que a lista usou",
             "en": "is read from the same copies the list used"}[lang]  # fmt: skip
    assert frase in _secao(lang, 11) and callable(leitura.dias_das_listas)


@IDIOMAS
def test_os_dois_programas_existem_sem_registro_e_o_ensaio_deu_igual(lang: str) -> None:
    r, texto = _le("docs/dois_bracos_ensaio.json"), _secao(lang, 11)
    assert ensaio.RESULTADO == RAIZ / "docs" / "dois_bracos_ensaio.json" and r["igual"] is True
    assert not registro.REGISTRO.exists()
    for modulo in (lista, leitura):
        assert f"/chiocca/dois_bracos/{modulo.__name__.rsplit('.', 1)[1]}.py)" in texto
    anos, dia = [i["exercicio"] for i in r["por_exercicio"]], _data(date.fromisoformat(r["feito_em"]), lang)
    avaliadas = _n(sum(i["avaliadas"]["no_programa"] for i in r["por_exercicio"]), 0, lang)
    lugares, do_indice = (sum(i[b]["na_lista"] for i in r["por_exercicio"]) for b in lista.BRACOS)
    assert lugares == do_indice
    frases = {
        "pt": (f"em {dia}, o programa da lista rodou nos exercícios de {anos[0]} a {anos[-1]}",
               f"{avaliadas} empresa-anos e {lugares} lugares em cada lista"),
        "en": (f"on {dia}, the list's program ran on fiscal years {anos[0]} to {anos[-1]}",
               f"{avaliadas} company-years and {lugares} places on each list"),
    }  # fmt: skip
    assert not [f for f in frases[lang] if f not in texto]


@IDIOMAS
def test_os_arquivos_do_laboratorio_que_serao_congelados(lang: str) -> None:
    """Os que fazem a conta, um por linha, com o programa que usa cada um. Os que só são importados ficam livres neste
    registro; o da confirmação dos EUA congela seis deles, e deixa livres a fila, as fichas e a reserva do Brasil."""
    secao, sim = _secao(lang, 11), {"pt": "sim", "en": "yes"}[lang]
    assert not [f for f in CONGELADOS[lang] if f not in secao]
    linhas = re.findall(r"^\| \[`\S+`\]\((?:\.\./)+(\S+)\) \|[^|]+\| (\w+) \| (\w+) \|$", secao, re.M)
    assert [a for a, _, _ in linhas] == list(registro.DO_LABORATORIO)
    assert [na_lista == sim for _, na_lista, _ in linhas] == [True] * 4 + [False] * 4  # os quatro que a lista roda
    assert all(na_leitura == sim for _, _, na_leitura in linhas)
    livres, dos_eua = ({a for a in arquivos if a.startswith(registro.LABORATORIO)} - fora for arquivos, fora in (
        (registro.importados(), set(registro.DO_LABORATORIO)), (confirmacao.fecho(), set())))  # fmt: skip
    n, na_confirmacao, comuns = len(livres), len(dos_eua), len(livres & dos_eua)
    frases = {
        "pt": (f"importam mais {n} arquivos do laboratório",
               f"{na_confirmacao} arquivos do laboratório, {comuns} deles entre esses {n}"),
        "en": (f"import {n} more files of the laboratory",
               f"{na_confirmacao} files of the laboratory, {comuns} of them among those {n}"),
    }  # fmt: skip
    assert not [f for f in frases[lang] if f not in secao]
    assert set(registro.DO_LABORATORIO) & dos_eua == {a for a in registro.DO_LABORATORIO if "/eua/" in a}
    nos_dois = {registro.LABORATORIO + a for a in ("registro.py", "ficha_br.py", "reserva_br.py", "saida.py")}
    assert nos_dois <= livres - dos_eua
    assert {"pt": "ficam livres nos dois", "en": "stay free in both"}[lang] in secao
    # e a seção 13 já não a espera
    decidido = {
        "pt": "aprovou a exceção do laboratório, só para os arquivos que fazem a conta (seção 11)",
        "en": "approved the laboratory's exception, only for the files that do the calculation (section 11)",
    }
    assert decidido[lang] in _secao(lang, 13)
    assert {"pt": "Uma exceção numa regra", "en": "An exception to a rule"}[lang] not in _secao(lang, 13)


@IDIOMAS
def test_a_versao_1_para_nos_exercicios_ja_usados(lang: str) -> None:
    """Item 1 da mesma mensagem: nenhuma outra mudança na fórmula nos exercícios já usados."""
    frase = {
        "pt": "enhuma outra mudança na fórmula do índice é testada nos exercícios já usados do Brasil e dos EUA",
        "en": "o other change to the index's formula is tested in the fiscal years already used, of Brazil and of "
        "the US",
    }[lang]
    assert FILA[lang].read_text(encoding="utf-8").count(frase) == 2  # na regra e no BR-EXP-009
    assert ROADMAP[lang].read_text(encoding="utf-8").count(frase) == 1


@IDIOMAS
def test_o_indice_e_o_congelado(lang: str) -> None:
    congelado = "docs/laboratorio/brasil/congelados/indice_de_pesos_aprendidos.json"
    sha = hashlib.sha256((RAIZ / congelado).read_bytes()).hexdigest()
    assert f"`{sha}`" in _texto(lang) and _le(congelado)["segue"] == "simples"
    assert sha in json.dumps(_le("docs/laboratorio/brasil/resultados/BR-EXP-008-v1.json"))


@IDIOMAS
def test_as_datas_saem_da_regra_do_corte(lang: str) -> None:
    texto, duas = _texto(lang), _json(x.DAS_DUAS)["duas_leituras"]
    # cada leitura espera o corte do exercício seguinte ao da última lista dela
    leituras = [data_corte(date(PRIMEIRA + n, 12, 31)) for n in duas["listas"]]
    assert leituras == [date(2030, 4, 30), date(2032, 4, 30)] and ULTIMA == PRIMEIRA + max(duas["listas"]) - 1
    for d in leituras:
        assert texto.count(_data(d, lang)) >= 4
    assert _data(data_corte(date(PRIMEIRA + 1, 12, 31)), lang) in texto  # até quando vale a correção da lista de 2026
    assert f" {leituras[0]:%Y%m%d}." in texto  # a semente
    corte = data_corte(date(PRIMEIRA, 12, 31))
    uteis = [d for n in range(1, 15) if (d := corte + timedelta(days=n)).weekday() < 5][:5]
    de, ate = _data(uteis[0], lang), _data(uteis[-1], lang)
    assert (f"de {de} a {ate}" if lang == "pt" else f"from {de} to {ate}") in texto
    # o ITR do primeiro trimestre vence 45 dias depois do fim dele, já com a lista gravada
    vence = date(PRIMEIRA + 1, 3, 31) + timedelta(days=45)
    assert uteis[-1] < vence and _data(vence, lang) in texto


@IDIOMAS
def test_a_tabela_das_chances_sai_do_json(lang: str) -> None:
    r, duas = _json(), _json(x.DAS_DUAS)
    forca = duas["forca"]["igual_nos_tres"]
    linhas = duas["linhas_das_duas"][x.CORRECAO]

    def chance(quando: str, braco: str, leitura: str) -> str:
        return _faixa([i[quando][leitura] for i in linhas if i["efeito"] == forca[braco]], lang)

    nomes = {"pt": ("A primeira, com 3 listas", "Uma das duas, com 5 listas"),
             "en": ("The first, with 3 lists", "Either of the two, with 5 lists")}[lang]  # fmt: skip
    esperadas = []
    for nome, n, quando in zip(nomes, duas["duas_leituras"]["listas"], ("na_primeira", "ate_a_segunda"), strict=True):
        correcoes = round(duas["empresa_anos_avaliadas"][str(n)] * duas["cobertura"] * r["publicados"]["taxa"])
        quatro = " | ".join(chance(quando, b, c) for b in ("demora", "indice") for c in ("ligacao", "vence"))
        esperadas.append(f"| {nome} | {_data(data_corte(date(PRIMEIRA + n, 12, 31)), lang)} | {correcoes} | {quatro} |")
    texto = _texto(lang)
    assert [v for v in texto.splitlines() if v.startswith(tuple(f"| {n}" for n in nomes))] == esperadas
    sem = _faixa([i["ate_a_segunda"]["ligacao"] for i in linhas if i["efeito"] == 1.0], lang)
    assert (
        f"cada braço diria que há em {sem} das vezes" if lang == "pt" else f"say there is one {sem} of the time"
    ) in texto


@IDIOMAS
def test_os_outros_numeros_saem_dos_json(lang: str) -> None:
    p, duas = _json()["publicados"], _json(x.DAS_DUAS)
    d, k = p["bracos"]["demora"], p["bracos"]["indice"]
    z, percentil = duas["duas_leituras"]["corte_de_z"], duas["duas_leituras"]["percentil"]
    antes = _le("docs/acontecimentos_numeros.json")["aprendizado"]["periodos"]["2010-2016"]
    assert (antes["acontecimentos"], antes["empresa_anos"]) == (p["acontecimentos"], p["empresa_anos"])
    # os casos a ler: as correções de antes da regra dos motivos, na proporção de 2010 a 2016
    taxa_de_antes, vistas = antes["antes"] / antes["empresa_anos"], duas["empresa_anos_avaliadas"]
    casos = [round(vistas[str(n)] * duas["cobertura"] * taxa_de_antes, -1) for n in duas["duas_leituras"]["listas"]]
    us = _le("docs/laboratorio/resultados/US-EXP-011-v1.json")
    acertos = {c["ordenacao"]: c["acertos"] for c in us["lista"]["ordenacoes"]["celulas"]}
    positivas = us["universo"]["positivas"]
    assert us["criterio"]["leitura"] == "nao_acrescenta" and us["universo"]["exercicios"] == [2018, 2024]
    frases = {
        "pt": [
            f"pelo menos {_n(z, 2, lang)} vezes o erro da conta",
            f"o percentil {_n(percentil, 1, lang)} da diferença",
            f"**De onde vem o {_n(z, 2, lang)}:** com dois braços e uma leitura só, o corte é "
            f"{_n(p['corte_de_z'], 2, lang)}",
            f"O percentil desce de {_n(p['percentil'], 1, lang)} para {_n(percentil, 1, lang)}",
            f"Ela supõe {_n(100 * p['taxa'], 2, lang)}% de correções",
            f"{_n(d['vezes_a_chance_dos_outros'], 1, lang)} vezes a chance das outras na lista da demora",
            f"e {_n(k['vezes_a_chance_dos_outros'], 1, lang)} vez na do índice",
            f"acertou {d['acertos']} das {d['acontecimentos']} correções de trimestres em {d['em_alerta']} alertas",
            f"e o índice, {k['acertos']} em {k['em_alerta']}",
            f"acertaria {_n(d['um_sorteio_acertaria'], 1, lang)} e {_n(k['um_sorteio_acertaria'], 1, lang)}",
            f"cerca de {casos[0]:.0f} casos na primeira leitura e de {casos[1]:.0f} até a segunda",
            f"{antes['sairam']} das {antes['antes']} correções eram só norma nova",
            f"o índice acertou {acertos['indice']} das {positivas} positivas, a alavancagem acertou "
            f"{acertos['alavancagem']}, e a leitura foi \"não acrescenta\"",
        ],
        "en": [
            f"at least {_n(z, 2, lang)} times the calculation's error",
            f"the {_n(percentil, 1, lang)} percentile of the",
            f"**Where {_n(z, 2, lang)} comes from:** with two arms and a single reading, the cut is "
            f"{_n(p['corte_de_z'], 2, lang)}",
            f"The percentile goes from {_n(p['percentil'], 1, lang)} down to {_n(percentil, 1, lang)}",
            f"It assumes {_n(100 * p['taxa'], 2, lang)}% of corrections",
            f"{_n(d['vezes_a_chance_dos_outros'], 1, lang)} times the others' chance on the delay's list",
            f"and {_n(k['vezes_a_chance_dos_outros'], 1, lang)} times on the index's",
            f"hit {d['acertos']} of the {d['acontecimentos']} corrections of quarters in {d['em_alerta']} alerts",
            f"and the index, {k['acertos']} in {k['em_alerta']}",
            f"would hit {_n(d['um_sorteio_acertaria'], 1, lang)} and {_n(k['um_sorteio_acertaria'], 1, lang)}",
            f"about {casos[0]:.0f} cases at the first reading and {casos[1]:.0f} by the second",
            f"{antes['sairam']} of the {antes['antes']} corrections were only a new standard",
            f"the index hit {acertos['indice']} of the {positivas} positives, leverage hit {acertos['alavancagem']}, "
            f'and the reading was "does not add"',
        ],
    }
    texto = _texto(lang)
    assert not [f for f in frases[lang] if f not in texto]


@IDIOMAS
def test_o_setor_financeiro_so_entra_como_descricao(lang: str) -> None:
    """Pedido de Roberto de 01/01/2027: a mesma conta sem esse grupo, nas duas leituras, sem decidir nada. Os números
    são os da contagem, feita sem ler nenhuma correção."""
    r = _le("docs/dois_bracos_setor_financeiro.json")
    a, b = r["avaliadas"], r["listas"]
    do_ano = {x["exercicio"]: x["do_setor_financeiro"] for x in a["por_exercicio"]}
    maior = max(do_ano, key=lambda n: do_ano[n])

    def parte(n: int, total: int) -> str:
        de = {"pt": "de", "en": "of"}[lang]
        return f"{n} {de} {_n(total, 0, lang)} ({_n(100 * n / total, 1, lang)}%)"

    divida = {k: f"{_n(100 * v, 1, lang)}%" for k, v in b["mediana_da_alavancagem"].items()}
    partes = {k: parte(v["do_setor_financeiro"], v["lugares"]) for k, v in b["por_lista"].items()}
    das_avaliadas = parte(b["do_setor_financeiro"], b["avaliadas"])
    grupo, todas = a["do_setor_financeiro"], _n(a["empresa_anos"], 0, lang)
    na_conta = {
        "pt": ("**Sem o setor financeiro, só como descrição:** nas duas leituras, a mesma conta é refeita sem as",
               "com as holdings de cada um. O setor é o do FCA que valia no corte ou, sem ele, o do cadastro da CVM",
               "As listas são montadas de novo, com 10% das que ficam",
               "Isso não decide nada: as companhias dos dois braços e os nomes da seção 6 continuam os mesmos",
               "de 1 a 4, sai só se cada condição passou"),
        "en": ("**Without the financial sector, only as a description:** at both readings, the same calculation",
               "The sector is the one in the FCA in force at the cutoff or, without it, in the CVM register",
               "The lists are built again, with 10% of those that stay",
               "This decides nothing: the companies of the two arms and the names of section 6 stay the same",
               "from 1 to 4, only whether each condition passed is shown"),
    }[lang]  # fmt: skip
    nos_problemas = {
        "pt": (f"De {a['exercicios'][0]} a {a['exercicios'][1]}, são {grupo} das {todas} empresa-anos de não",
               f"das avaliadas: {das_avaliadas}", f"da lista da regra boba: {partes['regra_boba']}",
               f"da lista do índice: {partes['indice']}", f"da lista da demora: {partes['demora']}",
               f"a alavancagem delas é de {divida['do_setor_financeiro']}, contra {divida['das_outras']} das outras",
               f"{do_ano[maior]} em {maior} e {do_ano[2023]} em 2023",
               "Nenhuma correção foi lida", "Nada muda nas listas nem na leitura que decide",
               "foi medida em listas que já tinham essas companhias"),
        "en": (f"From {a['exercicios'][0]} to {a['exercicios'][1]}, they are {grupo} of the {todas} non-financial",
               f"of those assessed: {das_avaliadas}", f"of the naive rule's list: {partes['regra_boba']}",
               f"of the index's list: {partes['indice']}", f"of the delay's list: {partes['demora']}",
               f"their leverage is {divida['do_setor_financeiro']}, against {divida['das_outras']} for the others",
               f"{do_ano[maior]} in {maior} and {do_ano[2023]} in 2023",
               "No correction was read", "Nothing changes in the lists or in the reading that decides",
               "was measured on lists that already had these companies"),
    }[lang]  # fmt: skip
    pedido = {
        "pt": "Em 01/01/2027, Roberto pediu a conta sem o setor financeiro, só como descrição, e manteve as",
        "en": "On 2027-01-01, Roberto asked for the calculation without the financial sector, only as a description",
    }[lang]
    assert not [f for f in na_conta if f not in _secao(lang, 7)]
    assert not [f for f in nos_problemas if f not in _secao(lang, 10)]
    assert pedido in _secao(lang, 13)
    if lang == "pt":  # os setores do texto são os do programa, um por um
        assert not [s for s in setor_financeiro.SETORES if s.lower() not in _secao(lang, 7).lower()]
    # as duas listas dos braços têm mais delas do que a regra boba, e é isso que o texto diz
    n = {k: v["do_setor_financeiro"] for k, v in b["por_lista"].items()}
    fatia = b["do_setor_financeiro"] / b["avaliadas"]
    assert n["regra_boba"] / 266 < fatia < n["indice"] / 266 < n["demora"] / 266


@IDIOMAS
def test_os_links_existem(lang: str) -> None:
    alvos = [a for a in re.findall(r"\]\(([^)#\s]+)\)", _texto(lang)) if not a.startswith("https://")]
    assert len(alvos) >= 8 and all((RASCUNHO[lang].parent / a).resolve().is_file() for a in alvos)
