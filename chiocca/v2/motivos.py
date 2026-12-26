"""Os motivos: por que uma DFP foi entregue de novo e por que um número foi corrigido (decisões de Roberto de
25/12/2026). A regra, escrita e enviada antes de ler qualquer caso, está em docs/regra-dos-motivos.md; aqui ficam as
contas dela, os casos de cada leitura e os trechos que o agente lê.

    python -m chiocca.v2.motivos casos --privados CLONE     # quantos casos e documentos há em cada conjunto
    python -m chiocca.v2.motivos baixar dfp|correcoes --privados CLONE   # a linha de cada um fica só no privado
    python -m chiocca.v2.motivos registrar dfp|correcoes --privados CLONE --escolhas CSV   # confere a leitura
    python -m chiocca.v2.motivos contar --privados CLONE    # as contagens públicas, das tabelas das leituras

Nenhum sinal, alerta ou ingrediente entra aqui: do estudo 1 vem só a lista das empresa-anos avaliadas. Os documentos,
as páginas do site e as tabelas das leituras (com o trecho literal, conferido na página dita) ficam no
`chiocca-dados-privados`; daqui só saem contagens, com a máscara do projeto.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import zipfile
from collections.abc import Collection, Iterable, Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import pandas as pd

from chiocca import base, enet_guardado
from chiocca.v2 import dados_novos, dados_novos_notas, lacre, republicacoes, tabelas_cvm
from chiocca.v2.leitor_f1_2 import ler

RAIZ = base.RAIZ
DESTINO = RAIZ / "docs" / "motivos_numeros.json"
REGRA = RAIZ / "docs" / "regra-dos-motivos.md"
MINIMO_LIDO = 0.80
MENOS_DE_5, OCULTO = dados_novos.MENOS_DE_5, dados_novos.OCULTO

MUDA, SO_FORMA, NAO_DECLARADO = "muda_numero_nota_ou_relatorio", "so_forma", "nao_declarado"
NORMA, ERRO, OUTRO = "norma_ou_politica_nova", "correcao_de_erro", "outro_motivo"
CLASSES_DA_DFP = (MUDA, SO_FORMA, NAO_DECLARADO)
CLASSES_DA_CORRECAO = (NORMA, ERRO, OUTRO, NAO_DECLARADO)
DEIXAM_DE_CONTAR = (SO_FORMA, NORMA)
REFEITO = 2012  # o exercício refeito para comparação quando as normas de 2013 entraram
NAO_LIDO, TOTAL = "nao_lido", "total"
NOMES = {
    "pt": {MUDA: "Muda número, nota ou relatório do auditor", SO_FORMA: "Só forma",
           NAO_DECLARADO: "Motivo não declarado", NORMA: "Norma ou política contábil nova", ERRO: "Correção de erro",
           OUTRO: "Outro motivo", NAO_LIDO: "Não lido"},
    "en": {MUDA: "Changes a number, a note or the auditor's report", SO_FORMA: "Form only",
           NAO_DECLARADO: "Reason not stated", NORMA: "New accounting standard or policy", ERRO: "Error correction",
           OUTRO: "Another reason", NAO_LIDO: "Not read"},
}  # fmt: skip

DFP, ANUAL = "dfp", "anual_2010_2016"
TRIMESTRE_ANTES, TRIMESTRE_DEPOIS = "trimestre_2011_2016", "trimestre_2018_2022"
CORRECOES = {ANUAL: range(2010, 2017), TRIMESTRE_ANTES: range(2011, 2017), TRIMESTRE_DEPOIS: range(2018, 2023)}
EXERCICIOS_DA_DFP = range(2012, 2023)
COLUNAS_DOS_CASOS = ["conjunto", "cd_cvm", "exercicio", "num_doc"]
LEITURAS = "resultados/motivos"  # no privado: <data>/dfp.csv e <data>/correcoes.csv, uma linha por documento
LEITURAS_DE = ("dfp", "correcoes")
COLUNAS_DAS_LEITURAS = [*COLUNAS_DOS_CASOS, "classe", "pagina", "trecho", "por_palavras"]


# ----------------------------------------------------------------------------------------------------------------------
# As contas da regra


def classe_do_caso(classes: Sequence[str | None]) -> str | None:
    """A classe de uma empresa-ano com uma ou mais versões novas da DFP (None: a versão não abriu)."""
    if not classes:
        raise ValueError("caso sem versão nova")
    if MUDA in classes:
        return MUDA
    if None in classes:
        return None
    return NAO_DECLARADO if NAO_DECLARADO in classes else SO_FORMA


def conta_como_acontecimento(classe: str | None) -> bool:
    """Só uma classe de cada leitura deixa de contar; o que não foi lido continua contando."""
    if classe is not None and classe not in (*CLASSES_DA_DFP, *CLASSES_DA_CORRECAO):
        raise ValueError(f"classe fora da regra: {classe!r}")
    return classe not in DEIXAM_DE_CONTAR


def serve(lidos: Mapping[str, tuple[int, int]]) -> bool:
    """Os 80%: em todos os conjuntos, os casos lidos e classificados são pelo menos 80% dos casos."""
    if any(casos == 0 for _, casos in lidos.values()):
        raise ValueError("conjunto sem caso")
    return all(100 * n >= round(100 * MINIMO_LIDO) * casos for n, casos in lidos.values())


# ----------------------------------------------------------------------------------------------------------------------
# Os casos


def le_versoes(prefixo: str, ano: int, pasta: Path) -> pd.DataFrame:
    """As versões entregues até 31/12/2024, pelo índice, com o número do documento no ENET."""
    with zipfile.ZipFile(tabelas_cvm.arquivo(prefixo, ano, pasta)) as z:
        idx = tabelas_cvm.indice(z, prefixo, ano)
    idx = idx[idx.entregue_ate_a_data]
    return pd.DataFrame({"cd_cvm": idx.CD_CVM.str.strip().str.lstrip("0"), "dt_refer": idx.DT_REFER,
                         "versao": idx.versao, "receb": idx.receb,
                         "num_doc": idx.ID_DOC.str.strip()}).drop_duplicates()  # fmt: skip


def casos_da_dfp(universo: pd.DataFrame, versoes: pd.DataFrame) -> pd.DataFrame:
    """As versões novas da DFP entregues nos 12 meses depois do corte, pela conta de `dados_novos` (a primeira entrega
    não é reentrega)."""
    por = {k: g.sort_values(["versao", "receb"]).iloc[1:] for k, g in versoes.groupby(["cd_cvm", "dt_refer"])}
    linhas = []
    for e in universo[universo.exercicio.isin(list(EXERCICIOS_DA_DFP))].itertuples():
        corte, limite = str(e.data_corte), dados_novos.um_ano_depois(str(e.data_corte))
        novas = por.get((str(e.cd_cvm), str(e.dt_refer)))
        if novas is not None:
            linhas += [(DFP, e.cd_cvm, e.exercicio, v.num_doc) for v in novas.itertuples()
                       if corte < str(v.receb) <= limite]  # fmt: skip
    return pd.DataFrame(linhas, columns=COLUNAS_DOS_CASOS)


def casos_do_trimestre(universo: pd.DataFrame, pares: pd.DataFrame, versoes: pd.DataFrame) -> pd.DataFrame:
    """Em cada empresa-ano com trimestre reapresentado para menos, o ITR do ano seguinte do primeiro que caiu, na última
    versão entregue (a que a CVM guarda)."""
    caiu: dict[str, list[str]] = {}
    for p in pares[pares.grupo == dados_novos.QUEDA].itertuples():
        caiu.setdefault(str(p.cd_cvm), []).append(str(p.dt_refer))
    ultima = versoes.sort_values(["versao", "receb"]).drop_duplicates(["cd_cvm", "dt_refer"], keep="last")
    documento = {(str(v.cd_cvm), str(v.dt_refer)[:7]): str(v.num_doc) for v in ultima.itertuples()}
    linhas = []
    for e in universo.itertuples():
        conjunto = next((c for c in (TRIMESTRE_ANTES, TRIMESTRE_DEPOIS) if e.exercicio in CORRECOES[c]), None)
        meus = sorted(set(caiu.get(str(e.cd_cvm), ())) & set(dados_novos.trimestres(str(e.dt_refer))))
        if conjunto is None or not meus:
            continue
        mes = f"{int(meus[0][:4]) + 1}{meus[0][4:7]}"
        linhas.append((conjunto, e.cd_cvm, e.exercicio, documento[(str(e.cd_cvm), mes)]))
    return pd.DataFrame(linhas, columns=COLUNAS_DOS_CASOS)


def casos_anuais(anual: pd.DataFrame, tabela: pd.DataFrame) -> pd.DataFrame:
    """Em cada queda da republicação anual de 2010 a 2016, a DFP seguinte usada na contagem: a de maior data de
    referência do exercício seguinte, na versão pública no corte dele."""
    ultima = tabela.sort_values("dt_refer").drop_duplicates(["cd_cvm", "exercicio"], keep="last")
    documento = {(str(v.cd_cvm), int(str(v.exercicio))): str(v.num_doc) for v in ultima.itertuples()}
    quedas = anual[(anual.grupo == republicacoes.QUEDA) & anual.exercicio.isin(list(CORRECOES[ANUAL]))]
    linhas = [(ANUAL, str(e.cd_cvm), int(str(e.exercicio)), documento[(str(e.cd_cvm), int(str(e.exercicio)) + 1)])
              for e in quedas.itertuples()]  # fmt: skip
    return pd.DataFrame(linhas, columns=COLUNAS_DOS_CASOS)


def quedas_anuais(avaliadas: pd.DataFrame, tabela: pd.DataFrame) -> pd.DataFrame:
    """Os casos anuais, comparando só os exercícios de 2010 a 2016 (a republicação anual de 2018 a 2022 está gasta)."""
    dos_anos = avaliadas[avaliadas.exercicio.isin(list(CORRECOES[ANUAL]))]
    return casos_anuais(republicacoes.empresa_anos(dos_anos, tabela), tabela)


def le_casos(privados: Path) -> pd.DataFrame:
    """Todos os casos das duas leituras, das cópias guardadas: só a identificação e o número do documento."""
    republicacoes.confere_entradas(republicacoes.entradas_guardadas())
    avaliadas, tabela = republicacoes.le_avaliadas(), republicacoes.le_empresa_ano()
    universo = avaliadas.merge(tabela, on=["exercicio", "cd_cvm", "dt_refer"], how="left")[dados_novos.UNIVERSO]
    universo = universo.astype({"cd_cvm": str}).reset_index(drop=True)
    pastas = {k: privados / v for k, v in dados_novos.COPIAS.items()}
    ultimo = lacre.ULTIMO_EXERCICIO_LIBERADO
    dfp = pd.concat([le_versoes("dfp", a, pastas["dfp"]) for a in EXERCICIOS_DA_DFP])
    anos = range(dados_novos.PRIMEIRO_ITR, ultimo + 1)
    itrs = dict(zip(anos, dados_novos._todos(dados_novos.le_itr, anos, pastas["itr"]), strict=True))
    pares = pd.concat([dados_novos.compara_trimestres(itrs[a], itrs[a + 1]) for a in anos if a < ultimo])
    itr = pd.concat([le_versoes("itr", a, pastas["itr"]) for a in anos])
    return pd.concat([casos_da_dfp(universo, dfp), quedas_anuais(avaliadas, tabela),
                      casos_do_trimestre(universo, pares, itr)], ignore_index=True)  # fmt: skip


# ----------------------------------------------------------------------------------------------------------------------
# Os trechos das notas e a classificação só por palavras (a que não decide nada)

_REFEITO = (r"re-?\s?apresenta\w*|republica\w*|(?:originalmente|anteriormente|previamente|inicialmente)\s+"
            r"(?:apresentad|divulgad|publicad|reportad|emitid|registrad)\w*")  # fmt: skip
ONDE_PROCURAR = tuple(
    re.compile(x, re.IGNORECASE)
    for x in (
        _REFEITO,
        r"(?:corre[çc][ãa]o|retifica[çc][ãa]o|ajustes?)\s+(?:d[eo]s?\s+)?(?:erros?|exerc[íi]cios?\s+anterior\w*)",
        r"\berros?\b[^.]{0,80}(?:exerc[íi]cio|per[íi]odo|anterior|demonstra)",
        r"retrospectiv\w*",
        r"(?:mudan[çc]a|altera[çc]\w+|troca)[^.]{0,40}(?:pol[íi]tica|pr[áa]tica|crit[ée]rio)s?\s+cont[áa]b\w+",
        r"(?:pol[íi]tica|pr[áa]tica|crit[ée]rio)s?\s+cont[áa]b\w+[^.]{0,60}(?:mudan[çc]a|altera[çc]|alterad|nov[ao]s?\b)",
        r"ado[çc][ãa]o\s+(?:inicial\s+)?d[oae]s?[^.]{0,60}(?:CPC|IFRS|IAS|ICPC|OCPC|norma|pronunciamento)",
        r"(?:saldos?|valores|informa[çc][õo]es|cifras|demonstra[çc][õo]es)[^.]{0,80}compar\w+[^.]{0,80}"
        r"(?:ajustad|reclassificad|refeit|modificad|alterad|corrigid)\w*",
        r"(?:ajustad|reclassificad|refeit|modificad|alterad|corrigid)\w*[^.]{0,80}compara\w+",
        r"\bCPC\s?(?:n[ºo°.]*\s?)?23\b",
    )
)  # fmt: skip
PALAVRAS = {
    NORMA: r"\b(?:CPC|IFRS|IAS|ICPC|OCPC)\b|nov[ao]s?\s+(?:norma|pronunciamento|pol[íi]tica|pr[áa]tica)|"
    r"(?:pol[íi]tica|pr[áa]tica|crit[ée]rio)s?\s+cont[áa]b",
    ERRO: r"\berros?\b|equ[íi]voc|incorret|indevid",
    OUTRO: r"incorpora[çc]|\bcis[ãa]o|reorganiza[çc]|combina[çc](?:[ãa]o|[õo]es)\s+de\s+neg|descontinuad|"
    r"aloca[çc][ãa]o\s+do\s+pre[çc]o|\baquisi[çc]|\baliena[çc]",
}
PALAVRAS_DA_DFP = {
    MUDA: r"\bbalan[çc]o|\bDRE\b|\bDFC\b|\bDMPL\b|\bDVA\b|\bDRA\b|\bBP[AP]\b|"
    r"demonstra[çc](?:[ãa]o|[õo]es)\s+(?:d[oae]s?\s+)?(?:resultado|fluxo|muta|valor|financeira|cont[áa]b)|"
    r"\bnotas?\b|(?:relat[óo]rio|parecer|opini[ãa]o)\s+d[oe]s?\s+audit|audit\w+\s+independente|\bsaldos?\b|"
    r"\bvalor(?:es)?\b|n[úu]mero|\blucro|preju[íi]zo|patrim[ôo]nio|\bcontas?\b",
    SO_FORMA: r"assina|declara[çc]|anexo|proposta|or[çc]amento\s+de\s+capital|conselho\s+fiscal|comit[êe]\s+de\s+audit|"
    r"relat[óo]rio\s+d[ae]\s+administra|coment[áa]rio\s+d[oe]\s+desempenho|composi[çc][ãa]o\s+do\s+capital|provento|"
    r"cadastr|\bCNPJ\b|formata|ileg[íi]vel|arquivo",
}
MARGEM, TAMANHO_DO_TRECHO = 260, 900


def trechos(paginas: Sequence[str]) -> list[dict[str, Any]]:
    """Os trechos das notas com palavra de correção, com a página: primeiro os que têm mais das expressões."""
    out = []
    for n, pagina in enumerate(paginas, 1):
        texto = re.sub(r"\s+", " ", pagina)
        achados = sorted((a.start(), a.end(), k) for k, p in enumerate(ONDE_PROCURAR) for a in p.finditer(texto))
        janelas: list[list[Any]] = []
        for ini, fim, k in achados:
            if janelas and ini - MARGEM <= janelas[-1][1] and fim + MARGEM - janelas[-1][0] <= TAMANHO_DO_TRECHO:
                janelas[-1][1] = max(janelas[-1][1], min(len(texto), fim + MARGEM))
                janelas[-1][2].add(k)
            else:
                janelas.append([max(0, ini - MARGEM), min(len(texto), fim + MARGEM), {k}])
        out += [{"pagina": n, "texto": texto[i:f][:TAMANHO_DO_TRECHO].strip(), "expressoes": len(ks)}
                for i, f, ks in janelas]  # fmt: skip
    return sorted(out, key=lambda t: (-t["expressoes"], t["pagina"]))


def _tem(padrao: str, texto: str) -> bool:
    return re.search(padrao, texto, re.IGNORECASE) is not None


def por_palavras_da_dfp(texto: str) -> str:
    if _tem(PALAVRAS_DA_DFP[MUDA], texto):
        return MUDA
    return SO_FORMA if _tem(PALAVRAS_DA_DFP[SO_FORMA], texto) else NAO_DECLARADO


def por_palavras_da_correcao(textos: Iterable[str]) -> str:
    """Só os trechos que dizem que algo foi refeito contam; neles, o erro vale mais que o outro motivo, e este, mais que
    a norma."""
    refeitos = [t for t in textos if _tem(_REFEITO, t)]
    return next((c for c in (ERRO, OUTRO, NORMA) if any(_tem(PALAVRAS[c], t) for t in refeitos)), NAO_DECLARADO)


# ----------------------------------------------------------------------------------------------------------------------
# As tabelas das leituras (só no privado)


def _escolhas(casos: pd.DataFrame, escolhas: pd.DataFrame, lidos: set[str], classes: Sequence[str]
              ) -> dict[str, dict[str, Any]]:  # fmt: skip
    """A leitura do agente por documento, conferida: todos os dos casos, uma vez cada, com uma classe da regra em cada
    um que abriu e nenhuma nos outros."""
    if sorted(map(str, escolhas.num_doc)) != sorted(map(str, casos.num_doc)):
        raise ValueError("motivos: os documentos da leitura não são os dos casos")
    out = {}
    for e in escolhas.to_dict("records"):
        num, classe = str(e["num_doc"]), e["classe"] if isinstance(e["classe"], str) and e["classe"] else None
        if classe is None and num in lidos:
            raise ValueError(f"motivos: documento {num} sem classe")
        if classe is not None and num not in lidos:
            raise ValueError(f"motivos: documento {num} com classe, mas não abriu")
        if classe is not None and classe not in classes:
            raise ValueError(f"motivos: classe fora da regra no documento {num}: {classe!r}")
        out[num] = {str(k): v for k, v in e.items()} | {"classe": classe}
    return out


def junta_dfp(casos: pd.DataFrame, escolhas: pd.DataFrame, textos: Mapping[str, str | None]) -> pd.DataFrame:
    """A tabela da primeira leitura: a classe de cada documento, com o texto literal do campo e a classe só por
    palavras. `textos` traz o campo de cada um (None: não abriu)."""
    por = _escolhas(casos, escolhas, {n for n, t in textos.items() if t is not None}, CLASSES_DA_DFP)
    linhas = []
    for c in casos.itertuples():
        num = str(c.num_doc)
        texto, classe = textos[num], por[num]["classe"]
        if texto is not None and not texto.strip() and classe != NAO_DECLARADO:
            raise ValueError(f"motivos: documento {num} com o campo vazio e outra classe")
        palavras = None if texto is None else por_palavras_da_dfp(texto)
        linhas.append((c.conjunto, c.cd_cvm, c.exercicio, num, classe, "", texto or "", palavras))
    return pd.DataFrame(linhas, columns=COLUNAS_DAS_LEITURAS)


def _numa_linha(texto: str) -> str:
    return re.sub(r"\s+", " ", texto).strip()


def junta_correcoes(casos: pd.DataFrame, escolhas: pd.DataFrame, paginas: Mapping[str, Sequence[str] | None]
                    ) -> pd.DataFrame:  # fmt: skip
    """A tabela da segunda leitura: a classe de cada caso, com o trecho, que tem de estar na página dita, e a classe só
    por palavras. `paginas` traz o texto das notas de cada documento (None: sem o arquivo ou sem texto legível)."""
    por = _escolhas(casos, escolhas, {n for n, p in paginas.items() if p is not None}, CLASSES_DA_CORRECAO)
    linhas = []
    for c in casos.itertuples():
        num = str(c.num_doc)
        texto, e = paginas[num], por[num]
        trecho = e["trecho"] if isinstance(e["trecho"], str) else ""
        pagina = str(int(e["pagina"])) if trecho else ""
        if e["classe"] not in (None, NAO_DECLARADO) and not trecho:
            raise ValueError(f"motivos: documento {num} sem o trecho que dá o motivo")
        if trecho:
            assert texto is not None
            n = int(pagina)
            if not 1 <= n <= len(texto) or _numa_linha(trecho) not in _numa_linha(texto[n - 1]):
                raise ValueError(f"motivos: documento {num}: o trecho não está na página {n}")
        palavras = None if texto is None else por_palavras_da_correcao(t["texto"] for t in trechos(texto))
        linhas.append((c.conjunto, c.cd_cvm, c.exercicio, num, e["classe"], pagina, trecho, palavras))
    return pd.DataFrame(linhas, columns=COLUNAS_DAS_LEITURAS)


def textos_da_dfp(privados: Path, numeros: Iterable[str]) -> dict[str, str | None]:
    """O campo do motivo em cada página guardada (None: página que não foi guardada ou sem o campo)."""
    guardadas = enet_guardado.motivos_guardados(privados)
    return {n: enet_guardado.motivo_da_pagina(guardadas[n].read_text(encoding="utf-8", errors="replace"))
            if n in guardadas else None for n in numeros}  # fmt: skip


def _paginas(caminho: Path) -> list[str] | None:
    ps = ler.paginas_lidas(caminho.read_bytes())
    return ps if any(p.strip() for p in ps) and dados_novos_notas.legivel(ps) else None


def paginas_das_notas(privados: Path, numeros: Sequence[str]) -> dict[str, list[str] | None]:
    """O texto de cada página das notas guardadas, pelo leitor em uso (None: sem o arquivo ou sem texto legível)."""
    guardadas = enet_guardado.notas_guardadas(privados)
    com = [n for n in numeros if n in guardadas]
    with ProcessPoolExecutor() as ex:
        lidas = dict(zip(com, ex.map(_paginas, [guardadas[n] for n in com]), strict=True))
    return {n: lidas.get(n) for n in numeros}


# ----------------------------------------------------------------------------------------------------------------------
# A contagem, com a máscara


Celula = tuple[str, str]
# as duas perguntas de Roberto: o que explicou as DFPs de 2022 entregues de novo e as correções do exercício de 2012
PERGUNTAS: tuple[Celula, ...] = (("2022", SO_FORMA), (str(REFEITO), NORMA))
Contagens = Mapping[str, Mapping[str, int]]


def com_os_totais(t: Contagens) -> dict[str, dict[str, int]]:
    """A tabela com uma linha a mais, a dos totais."""
    return {
        **{i: dict(c) for i, c in t.items()},
        TOTAL: {j: sum(c[j] for c in t.values()) for j in next(iter(t.values()))},
    }


def deduzidas(cheia: Contagens, out: Mapping[str, Mapping[str, int | str]]) -> set[Celula]:
    """As contagens de 1 a 4 que a tabela com a máscara deixa deduzir, juntando todas as contas dela.

    A tabela é uma rede: os casos de cada linha se dividem pelas colunas, e os de cada coluna somam o total dela. Outra
    tabela que caiba no que está à vista é a verdadeira mais voltas fechadas nessa rede, cada uma somando 1 num trecho e
    tirando 1 de outro. A contagem por onde não passa nenhuma volta só pode ter o valor que tem."""
    linhas = [i for i in cheia if i != TOTAL]
    casos = {i: sum(cheia[i].values()) for i in cheia}

    def faixa(e: int | str) -> tuple[float, float]:
        return (e, e) if isinstance(e, int) else (1, 4) if e == MENOS_DE_5 else (5, math.inf)

    arcos: list[tuple[str, str, int, tuple[float, float], Celula]] = []  # de, para, quanto passa, a faixa e a célula
    for i in linhas:  # quem lê sabe quantos casos há na linha; de 1 a 4, só sabe isso
        arcos.append(("todos", f"l {i}", casos[i], faixa(dados_novos.mascara(casos[i])), (i, "")))
        arcos += [(f"l {i}", f"c {j}", n, faixa(out[i][j]), (i, j)) for j, n in cheia[i].items()]
    arcos += [(f"c {j}", "total", n, faixa(out[TOTAL][j]), (TOTAL, j)) for j, n in cheia[TOTAL].items()]
    arcos.append(("total", "todos", casos[TOTAL], faixa(dados_novos.mascara(casos[TOTAL])), (TOTAL, "")))

    vizinhos: dict[str, list[tuple[str, int]]] = {}  # por onde dá para somar 1 ou tirar 1
    for x, (de, para, n, (menor, maior), _) in enumerate(arcos):
        if n < maior:
            vizinhos.setdefault(de, []).append((para, x))
        if n > menor:
            vizinhos.setdefault(para, []).append((de, x))

    def fecha(de: str, ate: str, sem: int) -> bool:
        vistos, fila = {de}, [de]
        while fila:
            for y, x in vizinhos.get(fila.pop(), []):
                if x != sem and y not in vistos:
                    vistos.add(y)
                    fila.append(y)
        return ate in vistos

    presas = set()
    for x, (de, para, n, faixa_dela, celula) in enumerate(arcos):
        menor, maior = faixa_dela
        if (menor, maior) == (1, 4) and not ((n < maior and fecha(para, de, x)) or (n > menor and fecha(de, para, x))):
            presas.add(celula)
    return presas


def _esconde(cheia: Contagens, fora: Collection[Celula]) -> dict[str, dict[str, int | str]] | None:
    """A máscara de uma tabela, sem esconder nenhuma célula de `fora` com 5 ou mais (None: assim não dá)."""
    out: dict[str, dict[str, int | str]] = {
        i: {j: dados_novos.mascara(n) for j, n in c.items()} for i, c in cheia.items()
    }

    def com(celula: Celula, v: int | str) -> dict[str, dict[str, int | str]]:
        return {i: {**c, celula[1]: v} if i == celula[0] else c for i, c in out.items()}

    celulas = [(n, (i, j)) for i, c in cheia.items() for j, n in c.items() if n >= 5]
    while presas := deduzidas(cheia, out):
        visiveis = sorted((n, k) for n, k in celulas if out[k[0]][k[1]] == n and k not in fora)
        if not visiveis:
            return None
        resolvem = (k for _, k in visiveis if len(deduzidas(cheia, com(k, OCULTO))) < len(presas))
        out = com(next(resolvem, visiveis[0][1]), OCULTO)
    for n, k in sorted(celulas, reverse=True):  # o que foi escondido no caminho e não faz falta volta a aparecer
        if out[k[0]][k[1]] == OCULTO and not deduzidas(cheia, com(k, n)):
            out = com(k, n)
    return out


def mascara_da_tabela(
    t: Mapping[str, Mapping[str, int]], por_ultimo: Collection[Celula] = ()
) -> dict[str, dict[str, int | str]]:
    """A tabela com uma linha a mais, a dos totais (`TOTAL`), e a máscara: de 1 a 4 vira "menos de 5". Quem lê já sabe
    quantos casos há em cada exercício. Enquanto um dos escondidos puder ser deduzido, um dos visíveis também é
    escondido ("oculto", que é 5 ou mais): o menor dos que resolvem ou, se nenhum resolve sozinho, o menor de todos. As
    células de `por_ultimo`, que respondem à pergunta da página, só são escondidas se de outro jeito não der."""
    cheia = com_os_totais(t)
    out = _esconde(cheia, por_ultimo) or _esconde(cheia, ())
    if out is None:
        raise ValueError("motivos: a máscara não consegue esconder uma contagem de 1 a 4")
    return out


def _por_caso(leituras: pd.DataFrame, coluna: str = "classe") -> pd.DataFrame:
    """Uma linha por caso (a empresa-ano no conjunto), com a classe dele; sem classe, não lido."""
    linhas = []
    for (conjunto, cd, ano), g in leituras.groupby(["conjunto", "cd_cvm", "exercicio"], sort=False):
        classes = [c if isinstance(c, str) and c else None for c in g[coluna]]
        if conjunto != DFP and len(classes) != 1:
            raise ValueError("nas correções, cada caso tem um documento só")
        linhas.append((conjunto, cd, ano, classe_do_caso(classes) if conjunto == DFP else classes[0]))
    return pd.DataFrame(linhas, columns=["conjunto", "cd_cvm", "exercicio", "classe"])


def _tabela(casos: pd.DataFrame, anos: Iterable[int], classes: Sequence[str]) -> dict[str, dict[str, int | str]]:
    colunas = [*classes, NAO_LIDO]
    contagem = {str(a): dict.fromkeys(colunas, 0) for a in anos}
    for c in casos.itertuples():
        contagem[str(c.exercicio)][str(c.classe) if isinstance(c.classe, str) else NAO_LIDO] += 1
    return mascara_da_tabela(contagem, PERGUNTAS)


def _parte(menos: Sequence[int | str], total: int) -> float | None:
    """A parte dos casos que sobra sem os da linha dos totais; nada, se um deles está escondido nela."""
    return None if any(isinstance(n, str) for n in menos) else round(1 - sum(map(int, menos)) / total, 3)


def _duas_leituras(leituras: pd.DataFrame) -> dict[str, Any]:
    """Em quantos casos lidos a leitura só por palavras põe outra classe, e em quantos isso muda se o caso conta."""
    agente, palavras = _por_caso(leituras).classe, _por_caso(leituras, "por_palavras").classe
    pares = [
        (a, p if isinstance(p, str) else None) for a, p in zip(agente, palavras, strict=True) if isinstance(a, str)
    ]
    outra = sum(a != p for a, p in pares)
    visivel = not (0 < outra < 5 or 0 < len(pares) - outra < 5)
    return {"discordam": dados_novos.mascara(outra),
            "parte_que_concorda": round(1 - outra / len(pares), 2) if visivel and pares else None,
            "discordam_sobre_contar": dados_novos.mascara(
                sum(conta_como_acontecimento(a) != conta_como_acontecimento(p) for a, p in pares))}  # fmt: skip


def _conta(
    leituras: pd.DataFrame, anos: Iterable[int], classes: Sequence[str]
) -> tuple[tuple[int, int], dict[str, Any]]:
    """Os casos lidos e os casos (só para os 80%) e o que é público. O resumo sai todo da linha dos totais da tabela."""
    casos, anos = _por_caso(leituras), list(anos)
    tabela = _tabela(casos, anos, classes)
    nao_lidos, sem_motivo = tabela[TOTAL][NAO_LIDO], tabela[TOTAL][NAO_DECLARADO]
    n = len(casos)
    return (int(casos.classe.notna().sum()), n), {
        "casos": n, "documentos": len(leituras), "nao_lidos": nao_lidos, "parte_lida": _parte([nao_lidos], n),
        "parte_com_motivo_declarado": _parte([nao_lidos, sem_motivo], n),
        "duas_leituras": _duas_leituras(leituras),
        "casos_por_exercicio": {str(a): dados_novos.mascara(int((casos.exercicio == a).sum())) for a in anos},
        "por_exercicio": tabela,
    }  # fmt: skip


def conta_dfp(leituras: pd.DataFrame) -> dict[str, Any]:
    """As contagens da primeira leitura: os 80% e as classes por exercício."""
    lidos, d = _conta(leituras[leituras.conjunto == DFP], EXERCICIOS_DA_DFP, CLASSES_DA_DFP)
    return {"serve": serve({DFP: lidos}), **d}


def conta_correcoes(leituras: pd.DataFrame) -> dict[str, Any]:
    """As contagens da segunda leitura, nos três conjuntos."""
    feitas = {c: _conta(leituras[leituras.conjunto == c], anos, CLASSES_DA_CORRECAO) for c, anos in CORRECOES.items()}
    return {"serve": serve({c: lidos for c, (lidos, _) in feitas.items()}),
            "conjuntos": {c: d for c, (_, d) in feitas.items()}}  # fmt: skip


# ----------------------------------------------------------------------------------------------------------------------
# A causa comum das reentregas de 2022 (decisão de Roberto de 25/12/2026, item 2e)

COMITE, BOLSA = r"comit[êe] de auditoria", r"\bB3\b"
CORTE_DE_2022, DE_AGOSTO_A_NOVEMBRO = "2023-04-30", ("2023-08-01", "2023-11-30")


def _linha(partes: Mapping[str, int], total_visivel: bool = True) -> dict[str, int | str]:
    """Contagens que somam um total. Com ele à vista, nenhuma de 1 a 4 sai pela diferença; com ele escondido, também não
    saem as de 5 ou mais, porque a soma o mostraria."""
    if total_visivel:
        return mascara_da_tabela({"": partes})[""]
    return {k: OCULTO if n >= 5 else dados_novos.mascara(n) for k, n in partes.items()}


def causa_de_2022(leituras: pd.DataFrame, versoes: pd.DataFrame) -> dict[str, Any]:
    """Em quantos casos de 2022 da classe "só forma" o motivo cita o relatório do comitê de auditoria e a bolsa, e
    quando essas DFPs foram entregues; ao lado, as entregas novas de todas as companhias no índice público."""
    t = leituras[(leituras.conjunto == DFP) & (leituras.exercicio == 2022)]
    casos = _por_caso(t)
    forma = set(casos[casos.classe == SO_FORMA].cd_cvm)
    citam = t[t.cd_cvm.isin(forma) & t.trecho.fillna("").str.contains(COMITE, case=False)]
    com = citam.cd_cvm.nunique()
    da_bolsa = citam[citam.trecho.str.contains(BOLSA)].cd_cvm.nunique()
    na_tabela = conta_dfp(leituras)["por_exercicio"]["2022"][SO_FORMA]  # se ela o esconde, aqui também não sai
    so_forma = _linha({"citam_o_comite": com, "nao_citam": len(forma) - com}, isinstance(na_tabela, int))
    a_vista = isinstance(so_forma["citam_o_comite"], int)

    do_ano = versoes[versoes.dt_refer.astype(str) == "2022-12-31"].sort_values(["cd_cvm", "versao", "receb"])
    novas = do_ano[do_ano.duplicated("cd_cvm")]
    novas = novas[novas.receb.astype(str).between(CORTE_DE_2022, dados_novos.um_ano_depois(CORTE_DE_2022))]
    novas = novas[novas.receb.astype(str) > CORTE_DE_2022]
    no_periodo = novas.receb.astype(str).between(*DE_AGOSTO_A_NOVEMBRO)
    delas = novas.num_doc.isin(set(citam.num_doc))
    return {
        "so_forma": so_forma,
        "maior_parte_dos_casos": bool(2 * com > len(casos)),
        "dos_que_citam": _linha({"citam_a_b3": da_bolsa, "nao_citam": com - da_bolsa}, a_vista),
        "entregas_dos_que_citam": _linha({"de_agosto_a_novembro_de_2023": int((delas & no_periodo).sum()),
                                          "noutros_meses": int((delas & ~no_periodo).sum())}, a_vista),
        "indice_publico": {"entregas_novas": len(novas), "de_agosto_a_novembro_de_2023": int(no_periodo.sum())},
    }  # fmt: skip


# ----------------------------------------------------------------------------------------------------------------------
# A causa comum de 2012 (complemento de Roberto de 25/12/2026, item 1)

NORMAS_DE_2013 = {  # que a CVM mandou usar nos exercícios iniciados a partir de 1º de janeiro de 2013
    "beneficios_a_empregados": r"\bCPC\s*(?:n[ºo.]{0,2}\s*)?33\b|\bIAS\s*19\b",
    "negocios_em_conjunto": r"\bCPC\s*(?:n[ºo.]{0,2}\s*)?19\b|\bIFRS\s*11\b",
    "demonstracoes_consolidadas": r"\bCPC\s*(?:n[ºo.]{0,2}\s*)?36\b|\bIFRS\s*10\b",
    "coligadas": r"\bCPC\s*(?:n[ºo.]{0,2}\s*)?18\b|\bIAS\s*28\b",
}


def causa_de_2012(leituras: pd.DataFrame, paginas: Mapping[str, list[str] | None]) -> dict[str, Any]:
    """Dos casos de 2012 por norma ou política nova, em quantos a nota cita, na página do trecho ou numa vizinha, a
    norma de benefícios a empregados e uma das quatro normas que passaram a valer em 2013."""
    out: dict[str, Any] = {}
    for conjunto in (ANUAL, TRIMESTRE_ANTES):
        t = leituras[leituras.conjunto == conjunto]
        na_tabela = _tabela(_por_caso(t), CORRECOES[conjunto], CLASSES_DA_CORRECAO)[str(REFEITO)][NORMA]
        textos = []
        for c in t[(t.exercicio == REFEITO) & (t.classe == NORMA)].itertuples():
            n = int(str(c.pagina))
            textos.append(" ".join((paginas[str(c.num_doc)] or [])[max(0, n - 2) : n + 1]))
        conta = {
            "citam_a_de_beneficios_a_empregados": NORMAS_DE_2013["beneficios_a_empregados"],
            "citam_uma_das_quatro": "|".join(NORMAS_DE_2013.values()),
        }
        out[conjunto] = {}
        for nome, padrao in conta.items():
            citam = sum(re.search(padrao, x) is not None for x in textos)
            partes = {"citam": citam, "nao_citam": len(textos) - citam}
            out[conjunto][nome] = _linha(partes, isinstance(na_tabela, int))
    return out


# ----------------------------------------------------------------------------------------------------------------------


def _sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def tabela_das_leituras(privados: Path, qual: str) -> Path | None:
    """A tabela mais nova de uma das duas leituras, no privado."""
    return max((privados / LEITURAS).glob(f"*/{qual}.csv"), default=None)


def le_leituras(caminho: Path) -> pd.DataFrame:
    t = pd.read_csv(caminho, dtype={c: str for c in COLUNAS_DAS_LEITURAS if c != "exercicio"})
    if list(t.columns) != COLUNAS_DAS_LEITURAS:
        raise ValueError("motivos: colunas inesperadas na tabela das leituras")
    return t


def registra(qual: str, privados: Path, escolhas: Path, casos: pd.DataFrame, raiz: Path = RAIZ) -> Path:
    """Confere a leitura do agente contra os documentos guardados e grava a tabela dela no ambiente, em
    `resultados/motivos/`; quem a guarda no privado, no mesmo dia, é `python -m chiocca.guarda_privado resultado`."""
    lidas = pd.read_csv(escolhas, dtype={"num_doc": str, "classe": str, "trecho": str})
    if qual == "dfp":
        t = junta_dfp(casos, lidas, textos_da_dfp(privados, casos.num_doc))
    else:
        t = junta_correcoes(casos, lidas, paginas_das_notas(privados, casos.num_doc.tolist()))
    destino = raiz / LEITURAS / f"{qual}.csv"
    destino.parent.mkdir(parents=True, exist_ok=True)
    t.to_csv(destino, index=False)
    return destino


def conta(privados: Path) -> dict[str, Any]:
    """As contagens públicas das leituras que já existem."""
    d: dict[str, Any] = {
        "o_que_e": "por que as DFPs foram entregues de novo e por que os números foram corrigidos, contado pela regra "
        "de docs/regra-dos-motivos.md; nenhum sinal, alerta ou ingrediente entra na conta",
        "gerado_por": "python -m chiocca.v2.motivos contar",
        "regra": {"arquivo": REGRA.relative_to(RAIZ).as_posix(), "sha256": _sha256(REGRA)}, "leituras": {},
    }  # fmt: skip
    for qual, nome, f in (
        ("dfp", "dfp_entregue_de_novo", conta_dfp), ("correcoes", "numero_corrigido", conta_correcoes),
    ):  # fmt: skip
        caminho = tabela_das_leituras(privados, qual)
        if caminho is not None:
            d["leituras"][qual] = {"arquivo": caminho.relative_to(privados).as_posix(), "sha256": _sha256(caminho)}
            d[nome] = f(le_leituras(caminho))
    if "dfp" in d["leituras"]:
        versoes = le_versoes("dfp", 2022, privados / dados_novos.COPIAS["dfp"])
        d["causa_de_2022"] = causa_de_2022(le_leituras(privados / d["leituras"]["dfp"]["arquivo"]), versoes)
    if "correcoes" in d["leituras"]:
        t = le_leituras(privados / d["leituras"]["correcoes"]["arquivo"])
        de_2012 = t[(t.exercicio == REFEITO) & (t.classe == NORMA)].num_doc.tolist()
        d["causa_de_2012"] = causa_de_2012(t, paginas_das_notas(privados, de_2012))
    return d


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("comando", choices=("casos", "baixar", "registrar", "contar"))
    ap.add_argument("o_que", nargs="?", choices=LEITURAS_DE)
    ap.add_argument("--privados", type=Path, required=True)
    ap.add_argument("--escolhas", type=Path)
    a = ap.parse_args(argv)
    if a.comando == "contar":
        DESTINO.write_text(json.dumps(conta(a.privados), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"gravado: {DESTINO.relative_to(RAIZ)}")
        return 0
    casos = le_casos(a.privados)
    if a.comando == "casos":
        for conjunto, g in casos.groupby("conjunto", sort=False):
            print(f"{conjunto}: {len(g.drop_duplicates(['cd_cvm', 'exercicio']))} casos, {len(g)} documentos")
        return 0
    if a.o_que is None or (a.comando == "registrar" and a.escolhas is None):
        ap.error("diga qual leitura (dfp ou correcoes) e, para registrar, passe --escolhas CSV")
    da_leitura = casos[(casos.conjunto == DFP) == (a.o_que == "dfp")].reset_index(drop=True)
    if a.comando == "registrar":
        destino = registra(a.o_que, a.privados, a.escolhas, da_leitura)
        print(f"gravado no ambiente: {destino.relative_to(RAIZ)}; guarde no privado com chiocca.guarda_privado")
        return 0
    guarda = enet_guardado.guarda_motivos if a.o_que == "dfp" else enet_guardado.guarda_notas
    r = guarda(da_leitura.num_doc.tolist(), None, a.privados)  # no público, só contagens: nenhuma linha por documento
    print(json.dumps({k: len(v) if isinstance(v, list) else v for k, v in r.items()}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
