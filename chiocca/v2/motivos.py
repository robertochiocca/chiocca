"""Os motivos: por que uma DFP foi entregue de novo e por que um número foi corrigido (decisões de Roberto de
25/12/2026). A regra, escrita e enviada antes de ler qualquer caso, está em docs/regra-dos-motivos.md; aqui ficam as
contas dela, os casos de cada leitura e os trechos que o agente lê.

    python -m chiocca.v2.motivos casos --privados CLONE     # quantos casos e documentos há em cada conjunto
    python -m chiocca.v2.motivos baixar dfp|correcoes --privados CLONE --dados-brutos PASTA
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
import re
import zipfile
from collections.abc import Iterable, Mapping, Sequence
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
Conta = tuple[list[Celula], Celula | None, int, int]  # a soma das células, menos o total delas, cai entre os dois


def _presas(out: Mapping[str, Mapping[str, int | str]], contas: Sequence[Conta], teto: int) -> set[Celula]:
    """As células "menos de 5" que as contas da tabela deixam deduzir."""
    faixas = {(i, j): [v, v] if isinstance(v, int) else [1, 4] if v == MENOS_DE_5 else [5, max(5, teto)]
              for i, linha in out.items() for j, v in linha.items()}  # fmt: skip
    mudou = True
    while mudou:
        mudou = False
        for celulas, total, menor, maior in contas:
            sinais = [(k, 1) for k in celulas] + ([(total, -1)] if total else [])
            for k, s in sinais:
                resto = [(faixas[x], y) for x, y in sinais if x != k]
                baixo = menor - sum(f[1] if y > 0 else -f[0] for f, y in resto)
                alto = maior - sum(f[0] if y > 0 else -f[1] for f, y in resto)
                nova = [max(faixas[k][0], baixo if s > 0 else -alto), min(faixas[k][1], alto if s > 0 else -baixo)]
                if nova != faixas[k]:
                    faixas[k], mudou = nova, True
    return {(i, j) for (i, j), (a, b) in faixas.items() if a == b and out[i][j] == MENOS_DE_5}


def mascara_da_tabela(t: Mapping[str, Mapping[str, int]]) -> dict[str, dict[str, int | str]]:
    """A tabela com uma linha a mais, a dos totais (`TOTAL`), e a máscara: de 1 a 4 vira "menos de 5". Quem lê já sabe
    quantos casos há em cada exercício. Enquanto um dos escondidos puder ser deduzido, um dos visíveis também é
    escondido ("oculto", que é 5 ou mais): o menor dos que resolvem ou, se nenhum resolve sozinho, o menor de todos."""
    linhas, colunas = list(t), list(next(iter(t.values())))
    cheia = {**{i: dict(t[i]) for i in linhas}, TOTAL: {j: sum(t[i][j] for i in linhas) for j in colunas}}
    out: dict[str, dict[str, int | str]] = {
        i: {j: dados_novos.mascara(n) for j, n in c.items()} for i, c in cheia.items()
    }
    contas: list[Conta] = []
    for i, c in cheia.items():  # o número de casos de cada linha; de 1 a 4, só se sabe isso
        n = sum(c.values())
        contas.append(([(i, j) for j in colunas], None, *((1, 4) if 0 < n < 5 else (n, n))))
    contas += [([(i, j) for i in linhas], (TOTAL, j), 0, 0) for j in colunas]
    teto = sum(cheia[TOTAL].values())
    while presas := _presas(out, contas, teto):
        visiveis = sorted((n, i, j) for i, c in cheia.items() for j, n in c.items() if out[i][j] == n and n >= 5)
        if not visiveis:
            raise ValueError("motivos: a máscara não consegue esconder uma contagem de 1 a 4")
        for _, i, j in visiveis:
            tentativa = {x: {**c, j: OCULTO} if x == i else c for x, c in out.items()}
            if len(_presas(tentativa, contas, teto)) < len(presas):
                break
        else:
            _, i, j = visiveis[0]
        out[i][j] = OCULTO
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
    return mascara_da_tabela(contagem)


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
    casos = _por_caso(leituras)
    tabela = _tabela(casos, anos, classes)
    nao_lidos, sem_motivo = tabela[TOTAL][NAO_LIDO], tabela[TOTAL][NAO_DECLARADO]
    n = len(casos)
    return (int(casos.classe.notna().sum()), n), {
        "casos": n, "documentos": len(leituras), "nao_lidos": nao_lidos, "parte_lida": _parte([nao_lidos], n),
        "parte_com_motivo_declarado": _parte([nao_lidos, sem_motivo], n),
        "duas_leituras": _duas_leituras(leituras), "por_exercicio": tabela,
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
    return d


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("comando", choices=("casos", "baixar", "registrar", "contar"))
    ap.add_argument("o_que", nargs="?", choices=LEITURAS_DE)
    ap.add_argument("--privados", type=Path, required=True)
    ap.add_argument("--dados-brutos", type=Path)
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
    if a.o_que is None or (a.dados_brutos if a.comando == "baixar" else a.escolhas) is None:
        ap.error("diga qual leitura (dfp ou correcoes) e passe --dados-brutos PASTA (baixar) ou --escolhas CSV")
    da_leitura = casos[(casos.conjunto == DFP) == (a.o_que == "dfp")].reset_index(drop=True)
    if a.comando == "registrar":
        destino = registra(a.o_que, a.privados, a.escolhas, da_leitura)
        print(f"gravado no ambiente: {destino.relative_to(RAIZ)}; guarde no privado com chiocca.guarda_privado")
        return 0
    guarda = enet_guardado.guarda_motivos if a.o_que == "dfp" else enet_guardado.guarda_notas
    r = guarda(da_leitura.num_doc.tolist(), a.dados_brutos, a.privados)
    print(json.dumps({k: len(v) if isinstance(v, list) else v for k, v in r.items()}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
