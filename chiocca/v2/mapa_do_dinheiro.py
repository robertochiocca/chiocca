"""Mapa do dinheiro (mudança 5 da proposta de UX): fontes e usos do caixa de cada empresa-ano, só descritivo.

As regras estão em `docs/mapa-do-dinheiro-regras.md` (PT) e `docs/en/money-map-rules.md` (EN), escritas antes deste
código. Descritivo, não é alerta nem acusação: nada daqui vira sinal, entra no motor ou compara companhias.

Os dados vêm só do armazém (`chiocca.v2.armazem`), com o lacre: exercícios até `ULTIMO_EXERCICIO_LIBERADO`, contas só
de versões entregues até `DATA_REFERENCIA_MAXIMA`. As fontes do armazém da mudança 5 são conferidas pelo SHA-256:
2010 a 2021 contra `data/manifesto_brutos.csv` (o manifesto do BR-03, que não muda) e os arquivos baixados em
08/12/2026 contra `data/mudanca5_manifesto.csv`.

Uso:
    python -m chiocca.v2.mapa_do_dinheiro armazem            # fontes conferidas e armazém em data/armazem_mudanca5
    python -m chiocca.v2.mapa_do_dinheiro cobertura          # docs/mapa_do_dinheiro_cobertura.json (agregados)
    python -m chiocca.v2.mapa_do_dinheiro site INDICE DESTINO   # um JSON por companhia do indice.json da demonstração

O comando `site` escreve os JSON que o site publica em `mapa/` (aprovado por Roberto para o site oficial em
09/12/2026), com `manifesto.json` ao lado: o SHA-256 de cada JSON, do `indice.json` e do manifesto do armazém. A
montagem do gh-pages (`chiocca.v2.gh_pages`) confere esse manifesto antes de publicar. Uso na publicação:
`python -m chiocca.v2.mapa_do_dinheiro site web/public/demo/indice.json web/public/mapa`.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import unicodedata
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pandas as pd

from chiocca.base import BRUTOS, CACHE_ENET, RAIZ
from chiocca.cvm import Fontes
from chiocca.v2 import armazem
from chiocca.v2.lacre import DATA_REFERENCIA_MAXIMA, ULTIMO_EXERCICIO_LIBERADO, garantir_liberado

MANIFESTO_BRUTOS = RAIZ / "data" / "manifesto_brutos.csv"
MANIFESTO_MUDANCA5 = RAIZ / "data" / "mudanca5_manifesto.csv"
PASTA_HOJE = BRUTOS.parent / "cvm_2026-12-08"  # os arquivos baixados em 08/12/2026 (fora do git)
PASTA_FONTES = BRUTOS.parent / "mudanca5"  # links para os arquivos conferidos (fora do git)
PASTA_ARMAZEM = RAIZ / "data" / "armazem_mudanca5"
COBERTURA = RAIZ / "docs" / "mapa_do_dinheiro_cobertura.json"
DESCRICAO_DIFERENCA_SECAO = "diferença entre o total da seção e as linhas"
TOLERANCIA = 1.0  # R$ 1: a conferência com o balanço fecha se a diferença não passar disso
TOLERANCIA_SOMA = 0.5  # diferenças de arredondamento nas somas da própria DFC
ANOS_MINIBARRA = 5

# As regras da seção 3 do documento, na ordem: (seção, classe, grupos "todos", termos "nenhum").
ATIVOS = ["imobilizado", "intangivel", "intangiveis", "ativo biologico", "ativos biologicos",
          "propriedade para investimento", "propriedades para investimento", "diferido"]  # fmt: skip
REGRAS: list[tuple[str, str, list[list[str]], list[str]]] = [
    ("6.02", "aplicacoes_financeiras", [["aplicac", "resgate", "valores mobiliarios", "tvm",
                                         "fundos de investimento"]], [*ATIVOS, "controlad", "coligad", "participac"]),
    ("6.02", "aquisicoes", [["aquisicao de controlad", "aquisicoes de controlad", "aquisicao de participac",
                             "aquisicao de empresa", "aquisicao de sociedade", "aquisicao de investimento",
                             "aquisicao de subsidiaria", "combinacao de negocio", "aporte de capital em",
                             "aumento de capital em", "adiantamento para futuro aumento de capital em",
                             "afac em"]], ["venda", "alienac"]),
    ("6.02", "venda_ativos", [["venda", "alienac"]], []),
    ("6.02", "investimento", [ATIVOS], ["venda", "alienac", "baixa"]),
    ("6.03", "recompra", [["acoes em tesouraria", "recompra", "acoes proprias"]], ["venda", "alienac"]),
    ("6.03", "dividendos_jcp", [["dividendo", "juros sobre capital proprio", "juros sobre o capital proprio", "jcp"]],
     ["recebid"]),
    ("6.03", "emissao_acoes", [["aumento de capital", "emissao de acoes", "integralizacao de capital",
                                "subscricao de acoes", "aporte de capital",
                                "adiantamento para futuro aumento de capital", "afac"]], []),
    ("6.03", "divida", [["emprestimo", "financiamento", "debenture", "divida", "arrendamento", "nota promissoria",
                         "notas promissorias", "bond", "cedula de credito", "mutuo", "titulos a pagar", "captacao",
                         "captacoes", "amortizacao", "pagamento de principal"]], []),
]  # fmt: skip
# O sentido esperado de cada classe (seção 3): -1 é saída (valor negativo), +1 é entrada (valor positivo). A linha com
# o sinal oposto vai para "outros" do mesmo grupo. A dívida se divide pelo sinal e as aplicações entram pelo líquido:
# nenhuma das duas tem sinal oposto.
SENTIDO = {"aquisicoes": -1, "investimento": -1, "recompra": -1, "dividendos_jcp": -1, "venda_ativos": 1,
           "emissao_acoes": 1}  # fmt: skip
OUTROS = {"6.02": "outros_investimento", "6.03": "outros_financiamento"}
CLASSES = ("operacoes", "divida_nova", "emissao_acoes", "venda_ativos", "investimento", "aquisicoes",
           "aplicacoes_financeiras", "pagamento_divida", "dividendos_jcp", "recompra", "variacao_cambial",
           "outros_investimento", "outros_financiamento", "diferenca_dfc", "variacao_caixa")  # fmt: skip
CLASSES_LIVRES = ("divida_nova", "emissao_acoes", "venda_ativos", "investimento", "aquisicoes",
                  "aplicacoes_financeiras", "pagamento_divida", "dividendos_jcp", "recompra", "outros_investimento",
                  "outros_financiamento")  # fmt: skip
FILHA = re.compile(r"^6\.0[23]\.\d{2}$")


def norm(texto: object) -> str:
    """Minúsculas, sem acento e com espaços simples (o texto comparado pelas regras)."""
    t = unicodedata.normalize("NFKD", str(texto))
    return " ".join("".join(c for c in t if not unicodedata.combining(c)).lower().split())


def classe_pelo_texto(cd_conta: str, ds_conta: str) -> str | None:
    """A classe que o texto de uma linha livre (`6.02.XX` ou `6.03.XX`) indica: a primeira regra que casa, com a dívida
    ainda sem o sinal ("divida"); sem regra, None."""
    secao = cd_conta[:4]
    texto = norm(ds_conta)
    for sec, classe, todos, nenhum in REGRAS:
        if sec != secao:
            continue
        if all(any(t in texto for t in grupo) for grupo in todos) and not any(t in texto for t in nenhum):
            return classe
    return None


def classe_da_linha(cd_conta: str, ds_conta: str, valor: float) -> str:
    """Classe de uma linha livre: a do texto, com a dívida dividida pelo sinal; sem regra, ou com o sinal oposto ao
    sentido esperado da classe, "outros" do mesmo grupo (do lado das fontes, "outras entradas"; dos usos, "outras
    saídas"). Valor zero fica na classe do texto."""
    secao = cd_conta[:4]
    classe = classe_pelo_texto(cd_conta, ds_conta)
    if classe is None:
        return OUTROS[secao]
    if classe == "divida":
        return "divida_nova" if valor >= 0 else "pagamento_divida"
    if classe in SENTIDO and valor * SENTIDO[classe] < 0:
        return OUTROS[secao]
    return classe


def _valor(contas: pd.DataFrame, cd: str) -> float | None:
    v = contas.loc[contas.cd_conta == cd, "valor"]
    return None if v.empty else float(v.iloc[0])


TELA_CONTA_REPETIDA = {
    "pt": "Sem mapa para este exercício: a DFC tem a mesma conta mais de uma vez, com descrição ou valor diferentes.",
    "en": "No map for this fiscal year: the cash flow statement has the same account more than once, with a different "
    "description or value.",
}  # o texto da tela (seção 2 das regras); o teste da tela confere que é o mesmo


class ContaRepetida(ValueError):
    """A DFC tem a mesma conta mais de uma vez, com descrição ou valor diferentes: a empresa-ano fica sem mapa."""


def linhas_unicas(dfc: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Linhas repetidas iguais (mesma conta, mesma descrição e mesmo valor) contam uma vez. Devolve as linhas e quantas
    foram juntadas; se a mesma conta ainda aparece mais de uma vez, levanta `ContaRepetida` (seção 2 das regras)."""
    unicas = dfc.drop_duplicates(["cd_conta", "ds_conta", "valor"])
    if unicas.cd_conta.duplicated().any():
        raise ContaRepetida("a DFC tem a mesma conta mais de uma vez com descrição ou valor diferentes: sem mapa")
    return unicas, len(dfc) - len(unicas)


def calcula(dfc: pd.DataFrame, caixa_bp: tuple[float, float] | None) -> dict[str, Any]:
    """O mapa de uma DFC (linhas `cd_conta`, `ds_conta`, `valor` da coluna do exercício, em reais).

    `caixa_bp`: (saldo de `1.01.01` no fim do exercício, no fim do anterior), do balanço da mesma DFP e tipo."""
    dfc, repetidas = linhas_unicas(dfc[["cd_conta", "ds_conta", "valor"]].astype({"valor": float}))
    linhas: list[dict[str, Any]] = []
    v601 = _valor(dfc, "6.01") or 0.0
    linhas.append({"classe": "operacoes", "cd_conta": "6.01", "ds_conta": _ds(dfc, "6.01"), "valor": v601})
    totais = {}
    for sec in ("6.02", "6.03"):
        filhas = dfc[dfc.cd_conta.str.match(FILHA) & dfc.cd_conta.str.startswith(sec + ".")]
        for r in filhas.itertuples(index=False):
            linha = {"classe": classe_da_linha(r.cd_conta, r.ds_conta, r.valor), "cd_conta": r.cd_conta,
                     "ds_conta": r.ds_conta, "valor": float(r.valor)}  # fmt: skip
            pelo_texto = classe_pelo_texto(r.cd_conta, r.ds_conta)
            if pelo_texto in SENTIDO and linha["classe"] != pelo_texto:
                linha["classe_pelo_texto"] = pelo_texto  # sinal oposto: a tabela mostra a classe que o texto indicava
            linhas.append(linha)
        soma = float(filhas.valor.sum())
        total = _valor(dfc, sec)
        totais[sec] = soma if total is None else total
        if total is not None and abs(total - soma) > TOLERANCIA_SOMA:
            descricao = DESCRICAO_DIFERENCA_SECAO if len(filhas) else _ds(dfc, sec)
            linhas.append({"classe": OUTROS[sec], "cd_conta": sec, "ds_conta": descricao, "valor": total - soma})
    v604 = _valor(dfc, "6.04") or 0.0
    if v604:
        linhas.append({"classe": "variacao_cambial", "cd_conta": "6.04", "ds_conta": _ds(dfc, "6.04"), "valor": v604})
    soma_atividades = v601 + totais["6.02"] + totais["6.03"] + v604
    v605_dfc = _valor(dfc, "6.05")
    v605 = soma_atividades if v605_dfc is None else v605_dfc
    if abs(v605 - soma_atividades) > TOLERANCIA_SOMA:
        linhas.append({"classe": "diferenca_dfc", "cd_conta": None, "ds_conta": "diferença dentro da DFC",
                       "valor": v605 - soma_atividades})  # fmt: skip
    faixas: dict[tuple[str, str], float] = defaultdict(float)
    aplicacoes = [x for x in linhas if x["classe"] == "aplicacoes_financeiras"]
    liquido = sum(x["valor"] for x in aplicacoes)
    for x in linhas:
        if x["classe"] == "aplicacoes_financeiras":
            x["lado"] = "fonte" if liquido >= 0 else "uso"  # uma faixa só, pelo líquido; a tabela mostra o bruto
        else:
            x["lado"] = "fonte" if x["valor"] >= 0 else "uso"
            faixas[(x["classe"], x["lado"])] += abs(x["valor"])
    if aplicacoes:
        faixas[("aplicacoes_financeiras", aplicacoes[0]["lado"])] += abs(liquido)
    lado_caixa = "uso" if v605 >= 0 else "fonte"
    faixas[("variacao_caixa", lado_caixa)] += abs(v605)
    fontes = sum(v for (_, lado), v in faixas.items() if lado == "fonte")
    usos = sum(v for (_, lado), v in faixas.items() if lado == "uso")
    por_classe = {c: sum(x["valor"] for x in linhas if x["classe"] == c) for c in CLASSES}
    por_classe["variacao_caixa"] = v605
    conferencia: dict[str, Any] = {"variacao_dfc": v605, "variacao_balanco": None, "diferenca": None, "fecha": None}
    if caixa_bp is not None:
        variacao_bp = caixa_bp[0] - caixa_bp[1]
        conferencia.update(variacao_balanco=variacao_bp, diferenca=v605 - variacao_bp,
                           fecha=abs(v605 - variacao_bp) <= TOLERANCIA)  # fmt: skip
    return {
        "caixa_do_ano": fontes,
        "fecha_fontes_e_usos": abs(fontes - usos) <= TOLERANCIA_SOMA,
        "linhas_repetidas_contadas_uma_vez": repetidas,
        "faixas": [{"classe": c, "lado": lado, "valor": v} for (c, lado), v in sorted(faixas.items(), key=_ordem) if v],
        "linhas": linhas,
        "por_classe": por_classe,
        "destaques": {
            "gerado_nas_operacoes": v601,
            "captado_de_terceiros": sum(x["valor"] for x in linhas
                                        if x["classe"] in ("divida_nova", "emissao_acoes") and x["valor"] > 0),
            "devolvido_aos_acionistas": sum(-x["valor"] for x in linhas
                                            if x["classe"] in ("dividendos_jcp", "recompra") and x["valor"] < 0),
            "variacao_do_caixa": conferencia,
        },  # fmt: skip
    }


def _ds(dfc: pd.DataFrame, cd: str) -> str | None:
    v = dfc.loc[dfc.cd_conta == cd, "ds_conta"]
    return None if v.empty else str(v.iloc[0])


def _ordem(item: tuple[tuple[str, str], float]) -> tuple[int, int]:
    (classe, lado), _ = item
    return (0 if lado == "fonte" else 1, CLASSES.index(classe))


# ---- o armazém ----


@dataclass(frozen=True)
class Documento:
    cd_cvm: str
    dt_refer: str
    versao: int
    tipo: str
    metodo: str


@dataclass
class Exercicio:
    grupos: dict[tuple[str, str, int], pd.DataFrame]
    depois: set[str]  # companhias com DFC só em versão entregue depois da data máxima (sem valores)
    entregas: dict[tuple[str, str], pd.DataFrame]


class Leitor:
    """Lê do armazém as DFCs e o caixa do balanço de um exercício, só versões com contas (entregues até a data
    máxima) e só exercícios liberados."""

    def __init__(self, arm: armazem.Armazem) -> None:
        self.arm = arm
        manifesto = json.loads((arm.pasta / "manifesto.json").read_text(encoding="utf-8"))
        self.sha = manifesto["arquivos_sha256"]
        self._cache: dict[int, Exercicio] = {}

    def exercicio(self, ano: int) -> Exercicio:
        garantir_liberado(ano)
        if ano not in self._cache:
            contas = self.arm.consulta(
                """
                SELECT cd_cvm, dt_refer, versao, tipo, demonstracao, ordem, cd_conta, ds_conta, valor FROM contas
                WHERE exercicio = ? AND origem = 'dados_abertos'
                  AND (demonstracao IN ('DFC_MI', 'DFC_MD') AND ordem = 'ÚLTIMO'
                       OR demonstracao = 'BPA' AND cd_conta = '1.01.01')
                """,
                [ano],
            )
            contas["versao"] = contas.versao.astype(int)
            depois = self.arm.consulta(
                """SELECT DISTINCT cd_cvm FROM contas WHERE exercicio = ? AND origem = ?
                   AND demonstracao IN ('DFC_MI', 'DFC_MD')""",
                [ano, armazem.SO_METADADOS],
            )
            entregas = self.arm.consulta(
                """SELECT cd_cvm, DT_REFER AS dt_refer, versao, CAST(dt_receb AS DATE) AS dt_receb FROM versoes
                   WHERE exercicio = ?""",
                [ano],
            )
            entregas["versao"] = entregas.versao.astype(int)
            grupos = {(str(k[0]), str(k[1]), int(k[2])): g for k, g in contas.groupby(["cd_cvm", "dt_refer", "versao"])}
            self._cache = {
                ano: Exercicio(
                    grupos=grupos,
                    depois=set(depois.cd_cvm.astype(str)),
                    entregas={(str(k[0]), str(k[1])): g for k, g in entregas.groupby(["cd_cvm", "dt_refer"])},
                )
            }
        return self._cache[ano]

    def documentos(self, ano: int) -> list[Documento]:
        """Uma DFC por companhia e data de referência: a consolidada, se houver; senão, a individual."""
        docs = []
        for (cd, dt, versao), g in sorted(self.exercicio(ano).grupos.items()):
            dfc = g[g.demonstracao.isin(["DFC_MI", "DFC_MD"])]
            if dfc.empty:
                continue
            tipo = "con" if (dfc.tipo == "con").any() else "ind"
            docs.append(Documento(cd, dt, versao, tipo, str(dfc[dfc.tipo == tipo].demonstracao.iloc[0])))
        return docs

    def mapa(self, ano: int, doc: Documento) -> dict[str, Any]:
        ex = self.exercicio(ano)
        g = ex.grupos[(doc.cd_cvm, doc.dt_refer, doc.versao)]
        g = g[g.tipo == doc.tipo]
        dfc = g[g.demonstracao == doc.metodo]
        bp = g[g.demonstracao == "BPA"]
        ult = bp[bp.ordem == "ÚLTIMO"].valor.astype(float).unique()
        pen = bp[bp.ordem == "PENÚLTIMO"].valor.astype(float).unique()
        # caixa do balanço com valores diferentes na mesma coluna: sem a conferência com o balanço
        caixa = (float(ult[0]), float(pen[0])) if len(ult) == 1 and len(pen) == 1 else None
        m = calcula(dfc, caixa)
        e = ex.entregas[(doc.cd_cvm, doc.dt_refer)]
        receb = pd.Timestamp(e[e.versao == doc.versao].dt_receb.max()).date()
        arquivo = f"dfp_cia_aberta_{ano}.zip"
        m.update(
            exercicio=ano, cd_cvm=doc.cd_cvm, dt_refer=doc.dt_refer, tipo=doc.tipo, metodo=doc.metodo,
            nome_da_epoca=self.arm.nome_na_data(doc.cd_cvm, receb),
            fonte={"documento": "DFP", "versao": doc.versao, "entregue_em": receb.isoformat(),
                   "primeira_entrega": pd.Timestamp(e.dt_receb.min()).date().isoformat(),
                   "arquivo": arquivo, "sha256": self.sha.get(arquivo)},
        )  # fmt: skip
        return m


def mapas_das_companhias(leitor: Leitor, cds: list[str], anos: range | None = None) -> dict[str, dict[str, Any]]:
    """Os mapas de cada companhia, de 2010 ao lacre, com as minibarras dos 5 exercícios até cada um. O exercício é o
    laço de fora: cada exercício é lido do armazém uma vez só."""
    anos = anos or range(armazem.PRIMEIRO_EXERCICIO, ULTIMO_EXERCICIO_LIBERADO + 1)
    por_ano: dict[str, dict[int, dict[str, Any]]] = {cd: {} for cd in cds}
    sem_valores: dict[str, list[int]] = {cd: [] for cd in cds}
    conta_repetida: dict[str, list[int]] = {cd: [] for cd in cds}
    for ano in anos:
        docs: dict[str, Documento] = {}
        for d in leitor.documentos(ano):
            if d.cd_cvm in por_ano:
                docs[d.cd_cvm] = d  # a última data de referência do exercício
        for cd in cds:
            if cd in docs:
                try:
                    por_ano[cd][ano] = leitor.mapa(ano, docs[cd])
                except ContaRepetida:
                    conta_repetida[cd].append(ano)
            elif cd in leitor.exercicio(ano).depois:
                sem_valores[cd].append(ano)
    saida = {}
    for cd in cds:
        for ano, m in por_ano[cd].items():
            janela = range(ano - ANOS_MINIBARRA + 1, ano + 1)
            m["minibarras"] = {c: [por_ano[cd][a]["por_classe"][c] if a in por_ano[cd] else None for a in janela]
                               for c in CLASSES}  # fmt: skip
            m["minibarras_exercicios"] = list(janela)
        saida[cd] = {
            "cd_cvm": cd,
            "aviso": "descritivo, não é alerta nem acusação",
            "data_maxima_das_versoes": DATA_REFERENCIA_MAXIMA.isoformat(),
            "exercicios": {str(a): por_ano[cd][a] for a in sorted(por_ano[cd])},
            "exercicios_entregues_depois_da_data_maxima": sem_valores[cd],
            "exercicios_sem_mapa_conta_repetida_com_conteudo_diferente": conta_repetida[cd],
        }
    return saida


# ---- a cobertura (agregados por exercício) ----


def mascara(n: int) -> int | str:
    """Contagens de empresas-anos de 1 a 4 não aparecem (regra das células pequenas)."""
    return "menos de 5" if 0 < n < 5 else n


def cobertura(leitor: Leitor, anos: range | None = None) -> dict[str, Any]:
    anos = anos or range(armazem.PRIMEIRO_EXERCICIO, ULTIMO_EXERCICIO_LIBERADO + 1)
    saida: dict[str, Any] = {}
    for ano in anos:
        depois = leitor.exercicio(ano).depois
        docs = leitor.documentos(ano)
        valor = dict.fromkeys(CLASSES_LIVRES, 0.0)
        com_classe = dict.fromkeys(CLASSES_LIVRES, 0)
        linhas = dict.fromkeys(CLASSES_LIVRES, 0)
        oposto = dict.fromkeys(OUTROS.values(), 0.0)
        com_oposto = dict.fromkeys(SENTIDO, 0)
        metodo = {"DFC_MI": 0, "DFC_MD": 0}
        tipo = {"con": 0, "ind": 0}
        fecha = {"fecha": 0, "nao_fecha": 0, "sem_balanco": 0}
        diferenca_secao = diferenca_dfc = repetida = juntadas = 0
        for d in docs:
            try:
                m = leitor.mapa(ano, d)
            except ContaRepetida:
                repetida += 1
                continue
            juntadas += m["linhas_repetidas_contadas_uma_vez"] > 0
            metodo[d.metodo] += 1
            tipo[d.tipo] += 1
            conf = m["destaques"]["variacao_do_caixa"]["fecha"]
            fecha["sem_balanco" if conf is None else "fecha" if conf else "nao_fecha"] += 1
            vistas = set()
            opostas = set()
            for x in m["linhas"]:
                if x["classe"] in valor:
                    valor[x["classe"]] += abs(x["valor"])
                    linhas[x["classe"]] += 1
                    vistas.add(x["classe"])
                if "classe_pelo_texto" in x:
                    oposto[x["classe"]] += abs(x["valor"])
                    opostas.add(x["classe_pelo_texto"])
            for c in opostas:
                com_oposto[c] += 1
                diferenca_secao += x["ds_conta"] == DESCRICAO_DIFERENCA_SECAO
                diferenca_dfc += x["classe"] == "diferenca_dfc"
            for c in vistas:
                com_classe[c] += 1
        total = sum(valor.values())
        saida[str(ano)] = {
            "empresas_anos_com_mapa": len(docs) - repetida,
            "empresas_anos_sem_valores_versao_depois_da_data_maxima": mascara(int(len(depois))),
            "empresas_anos_sem_mapa_conta_repetida_com_conteudo_diferente": mascara(repetida),
            "empresas_anos_com_linhas_repetidas_iguais_contadas_uma_vez": mascara(juntadas),
            "por_metodo": {k: mascara(v) for k, v in metodo.items()},
            "por_tipo": {k: mascara(v) for k, v in tipo.items()},
            "conferencia_com_o_balanco": {k: mascara(v) for k, v in fecha.items()},
            "empresas_anos_com_diferenca_entre_total_e_linhas": mascara(diferenca_secao),
            "empresas_anos_com_diferenca_dentro_da_dfc": mascara(diferenca_dfc),
            "linhas_livres": {c: linhas[c] for c in CLASSES_LIVRES},
            "empresas_anos_com_a_classe": {c: mascara(com_classe[c]) for c in CLASSES_LIVRES},
            "fracao_do_valor_das_linhas_livres": {c: round(valor[c] / total, 4) if total else None
                                                  for c in CLASSES_LIVRES},  # fmt: skip
            "fracao_do_valor_das_linhas_livres_em_outros_por_sinal_oposto": {
                c: round(v / total, 4) if total else None for c, v in oposto.items()},  # fmt: skip
            "empresas_anos_com_linha_de_sinal_oposto_por_classe_do_texto": {
                c: mascara(n) for c, n in com_oposto.items()},  # fmt: skip
        }
    return {
        "descricao": "Cobertura do mapa do dinheiro por exercício, em todas as companhias do armazém da mudança 5. "
        "Só agregados: sem nome de companhia, sem lista e sem ordem. Descritivo, não é alerta nem acusação.",
        "ultimo_exercicio": ULTIMO_EXERCICIO_LIBERADO,
        "data_maxima_das_versoes": DATA_REFERENCIA_MAXIMA.isoformat(),
        "manifesto_do_armazem_sha256": hashlib.sha256((leitor.arm.pasta / "manifesto.json").read_bytes()).hexdigest(),
        "exercicios": saida,
    }


# ---- as fontes conferidas ----


class ArquivoNaoConfere(ValueError):
    """Arquivo ausente ou com SHA-256 diferente do manifesto: o armazém da mudança 5 não é montado."""


def _sha256(caminho: Path) -> str:
    h = hashlib.sha256()
    with caminho.open("rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def _manifesto(caminho: Path) -> dict[str, str]:
    with caminho.open(encoding="utf-8", newline="") as f:
        return {r["arquivo"]: r["sha256"] for r in csv.DictReader(f)}


def _ano(nome: str) -> int | None:
    m = re.search(r"_(\d{4})\.zip$", nome)
    return int(m.group(1)) if m else None


def fontes_da_mudanca5(brutos: Path = BRUTOS, hoje: Path = PASTA_HOJE, destino: Path = PASTA_FONTES,
                       manifesto_brutos: Path = MANIFESTO_BRUTOS,
                       manifesto_mudanca5: Path = MANIFESTO_MUDANCA5) -> Path:  # fmt: skip
    """Pasta de links com os arquivos do armazém da mudança 5, cada um conferido pelo SHA-256 antes do link.

    Os arquivos do manifesto da mudança 5 vêm de `hoje`; os exercícios anteriores, de `brutos`, pelo manifesto do
    BR-03. Nenhum arquivo de exercício acima do lacre é aberto nem ligado."""
    novos = _manifesto(manifesto_mudanca5)
    br03 = _manifesto(manifesto_brutos)
    escolhidos: dict[str, tuple[Path, str]] = {}
    for nome, sha in novos.items():
        ano = _ano(nome)
        if ano is not None:
            garantir_liberado(ano)
        escolhidos[nome] = (hoje / nome, sha)
    for ano in range(armazem.PRIMEIRO_EXERCICIO, ULTIMO_EXERCICIO_LIBERADO + 1):
        for tipo in ("dfp", "fca"):
            nome = f"{tipo}_cia_aberta_{ano}.zip"
            if nome not in escolhidos and nome in br03:
                escolhidos[nome] = (brutos / nome, br03[nome])
    destino.mkdir(parents=True, exist_ok=True)
    for velho in destino.iterdir():
        velho.unlink()
    for nome, (origem, sha) in sorted(escolhidos.items()):
        if not origem.is_file() or _sha256(origem) != sha:
            raise ArquivoNaoConfere(f"{origem}: ausente ou com SHA-256 diferente do manifesto")
        (destino / nome).symlink_to(origem.resolve())
    return destino


def monta_armazem(destino: Path = PASTA_ARMAZEM) -> dict[str, Any]:
    pasta = fontes_da_mudanca5()
    return armazem.montar(Fontes(pasta, CACHE_ENET), destino)


MANIFESTO_DO_SITE = "manifesto.json"


def escreve_mapas(
    mapas: dict[str, dict[str, Any]], destino: Path, indice: Path, manifesto_armazem: Path
) -> dict[str, Any]:
    """Escreve um JSON por companhia em `destino` (só esses e o manifesto: o que havia antes sai) e o `manifesto.json`
    com o SHA-256 de cada um. O manifesto não tem data nem commit: os mesmos dados dão os mesmos bytes."""
    destino.mkdir(parents=True, exist_ok=True)
    for velho in destino.glob("*.json"):
        velho.unlink()
    arquivos = {}
    for cd in sorted(mapas, key=int):
        f = destino / f"{cd}.json"
        f.write_text(json.dumps(mapas[cd], ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
        arquivos[f.name] = _sha256(f)
    arm = json.loads(manifesto_armazem.read_text(encoding="utf-8"))
    manifesto = {
        "gerado_por": "python -m chiocca.v2.mapa_do_dinheiro site",
        "aviso": "descritivo, não é alerta nem acusação",
        "regras": {"pt": "docs/mapa-do-dinheiro-regras.md", "en": "docs/en/money-map-rules.md"},
        "armazem": {"ultimo_exercicio_liberado": arm["ultimo_exercicio_liberado"],
                    "data_referencia_maxima": arm["data_referencia_maxima"],
                    "manifesto_sha256": _sha256(manifesto_armazem)},
        "indice_sha256": _sha256(indice),
        "companhias": len(arquivos),
        "empresas_anos_com_mapa": sum(len(m["exercicios"]) for m in mapas.values()),
        "arquivos": arquivos,
    }  # fmt: skip
    texto = json.dumps(manifesto, ensure_ascii=False, indent=1) + "\n"
    (destino / MANIFESTO_DO_SITE).write_text(texto, encoding="utf-8")
    return manifesto


def site(indice: Path, destino: Path, pasta_armazem: Path = PASTA_ARMAZEM) -> dict[str, Any]:
    """Os JSON do mapa que o site publica em `mapa/`: um por companhia do `indice.json` da demonstração, com o
    manifesto de SHA-256 (os dados ficam fora do git; vão para o site pela montagem do gh-pages)."""
    leitor = Leitor(armazem.Armazem(pasta_armazem))
    empresas = [str(e["cd_cvm"]) for e in json.loads(indice.read_text(encoding="utf-8"))["empresas"]]
    return escreve_mapas(mapas_das_companhias(leitor, empresas), destino, indice, pasta_armazem / "manifesto.json")


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="comando", required=True)
    sub.add_parser("armazem")
    sub.add_parser("cobertura")
    pv = sub.add_parser("site")
    pv.add_argument("indice", type=Path)
    pv.add_argument("destino", type=Path)
    a = p.parse_args(argv)
    if a.comando == "armazem":
        m = monta_armazem()
        print(json.dumps({k: v for k, v in m.items() if k != "arquivos_sha256"}, ensure_ascii=False, indent=1))
    elif a.comando == "cobertura":
        c = cobertura(Leitor(armazem.Armazem(PASTA_ARMAZEM)))
        COBERTURA.write_text(json.dumps(c, ensure_ascii=False, indent=1, allow_nan=False) + "\n", encoding="utf-8")
        print(COBERTURA)
    else:
        m = site(a.indice, a.destino)
        print(json.dumps({k: v for k, v in m.items() if k != "arquivos"}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
