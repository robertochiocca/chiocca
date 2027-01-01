"""As tabelas da amostra para o artigo (pedido de Roberto de 31/12/2026, item 5): no Brasil, de 2010 a 2023, e nos EUA,
de 2011 a 2024, quantas companhias entram e quantas ficam de fora, com o motivo, o tamanho, a dívida e as contas que
faltam.

É só descrição, com os dados que os estudos já usaram. Não é experimento: nada é cruzado com correção, caso, alerta ou
índice, e as colunas deles nem são pedidas à leitura (teste). A página do artigo sai só do resultado gravado aqui.

- **Quem entra:** a empresa-ano que o v1 avalia, isto é, em que pelo menos um dos três sinais dele pode ser calculado.
  Nas financeiras do Brasil, o sinal é um só. As outras ficam de fora, cada uma por um motivo.
- **Setor:** o da CVM, no Brasil, e o SIC, nos EUA, juntados em grupos com o mesmo nome nos dois países. A holding vai
  para o setor das companhias dela. Um setor que não está na lista para o programa.
- **Tamanho e dívida:** o ativo total, na moeda de cada país, e a alavancagem de cada estudo. Nas tabelas por exercício,
  só as não financeiras, porque o balanço de um banco é outro.
- **Contas:** uma conta falta quando não está no documento no exercício ou, se os sinais a usam nos dois anos, no ano
  anterior, que vem do mesmo documento. A que vem com o valor zero é contada à parte.
- **Máscara:** de 1 a 4 sai como "menos de 5". Sai como "oculto" o número de 5 ou mais que vem de menos de 5
  companhias, ou que deixaria achar outro pela conta. O setor em que entram menos de 5 companhias é somado a Serviços.

As leituras passam pelas duas reservas. A alavancagem refeita aqui tem de ser a do estudo, empresa-ano por empresa-ano.

Uso: `python -m chiocca.laboratorio.amostra_do_artigo` (grava `DESTINO`, só com agregados, e as duas tabelas por
companhia em `resultados/laboratorio/`, fora do Git; recusa se o resultado já existir)
"""

from __future__ import annotations

import platform
import sys
from collections.abc import Callable, Iterable, Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

from chiocca import variaveis
from chiocca.base import RAIZ
from chiocca.eua import estudo, mapa
from chiocca.laboratorio import procedencia, reserva, reserva_br, saida
from chiocca.laboratorio.brasil.grupos_de_setor import junta
from chiocca.laboratorio.eua import eua_03
from chiocca.laboratorio.eua import us_exp_005 as e5
from chiocca.sinais.peso_nao_recorrente import PREFIXO_DENOMINADOR, PREFIXOS_NUMERADOR
from chiocca.texto import normaliza
from chiocca.v2.dados_novos import OCULTO, mascara, mascara_da_serie

DESTINO = RAIZ / "docs" / "laboratorio" / "amostra-do-artigo-v1.json"
INTERMEDIARIA = "amostra-do-artigo-v1"
BRASIL, EUA = PAISES = ("brasil", "eua")
NOMES = {BRASIL: "Brasil", EUA: "EUA"}
PROCESSOS = 4
MINIMO = saida.MINIMO_DE_COMPANHIAS
MILHAO = 1e6
TOLERANCIA = 1e-9

# ---- os setores ----

SEM_SETOR = "sem_setor"
SETORES_DA_CVM: dict[str, tuple[str, ...]] = {
    "agricultura_pesca_e_florestas": ("Agricultura (Açúcar, Álcool e Cana)", "Reflorestamento", "Pesca"),
    "mineracao": ("Extração Mineral",),
    "petroleo_e_gas": ("Petróleo e Gás",),
    "construcao": ("Construção Civil, Mat. Constr. e Decoração",),
    "alimentos_bebidas_e_roupas": ("Alimentos", "Bebidas e Fumo", "Têxtil e Vestuário"),
    "remedios_e_higiene": ("Farmacêutico e Higiene",),
    "quimica_e_borracha": ("Petroquímicos e Borracha",),
    "maquinas_metais_e_outras_industrias": (
        "Máquinas, Equipamentos, Veículos e Peças", "Metalurgia e Siderurgia", "Papel e Celulose", "Embalagens",
        "Gráficas e Editoras", "Brinquedos e Lazer"),
    "energia_agua_e_gas": ("Energia Elétrica", "Saneamento, Serv. Água e Gás"),
    "transporte": ("Serviços Transporte e Logística",),
    "telecomunicacoes": ("Telecomunicações",),
    "comercio": ("Comércio (Atacado e Varejo)",),
    "servicos": ("Comunicação e Informática", "Hospedagem e Turismo", "Educação", "Serviços médicos"),
    "bancos_seguros_e_credito": (
        "Bancos", "Intermediação Financeira", "Arrendamento Mercantil", "Seguradoras e Corretoras",
        "Crédito Imobiliário"),
    "securitizadoras_e_bolsas": (
        "Securitização de Recebíveis", "Factoring", "Bolsas de Valores/Mercadorias e Futuros",
        "Emp. Adm. Part.-Bolsas de Valores/Mercadorias e Futuros"),
}  # fmt: skip
SEM_SETOR_NA_CVM = ("Sem Setor Principal", "Cooperativas")
SIC: dict[str, tuple[tuple[int, int], ...]] = {
    "agricultura_pesca_e_florestas": ((100, 999),),
    "mineracao": ((1000, 1299), (1400, 1499)),
    "petroleo_e_gas": ((1300, 1399), (2900, 2999)),
    "construcao": ((1500, 1999),),
    "alimentos_bebidas_e_roupas": ((2000, 2399), (3100, 3199)),
    "remedios_e_higiene": ((2830, 2849),),
    "quimica_e_borracha": ((2800, 2829), (2850, 2899), (3000, 3099)),
    "maquinas_metais_e_outras_industrias": ((2400, 2799), (3200, 3999)),
    "energia_agua_e_gas": ((4900, 4999),),
    "transporte": ((4000, 4799),),
    "telecomunicacoes": ((4800, 4899),),
    "comercio": ((5000, 5999),),
    "servicos": ((7000, 8999),),
    "bancos_seguros_e_credito": ((6000, 6999),),
}
SETORES = (*SETORES_DA_CVM, SEM_SETOR)
_DA_CVM = {nome: grupo for grupo, nomes in SETORES_DA_CVM.items() for nome in nomes} | dict.fromkeys(
    SEM_SETOR_NA_CVM, SEM_SETOR
)


def setor_do_brasil(da_cvm: Any) -> str:
    nome = junta(da_cvm)
    if nome is None:
        return SEM_SETOR
    if nome not in _DA_CVM:
        raise SystemExit(f"amostra do artigo: setor da CVM sem grupo: {nome}")
    return _DA_CVM[nome]


def setor_dos_eua(sic: Any) -> str:
    """O grupo do SIC; sem SIC, ou com o 99xx (sem classificação), sem setor."""
    if sic is None or pd.isna(sic):
        return SEM_SETOR
    return next((g for g, faixas in SIC.items() if any(de <= int(sic) <= ate for de, ate in faixas)), SEM_SETOR)


# ---- as contas ----

DESPESAS = "despesas_vendas_e_administrativas"
JUNTAS = {DESPESAS: ("despesas_vendas", "despesas_gerais_adm")}
MSCORE, PRAZO, JURO, LUCRO, DIVIDA, INDICE = (
    "mscore",
    "prazo_dos_fornecedores",
    "juro",
    "lucro_sem_caixa",
    "divida",
    "indice",
)
# cada conta que os sinais e o índice do laboratório usam (teste), e se algum deles a usa também no ano anterior
USOS: dict[str, tuple[str, ...]] = {
    "ativo_total": (MSCORE, LUCRO, DIVIDA, INDICE),
    "receita_liquida": (MSCORE, INDICE),
    "contas_a_receber": (MSCORE, INDICE),
    "estoques": (INDICE,),
    "ativo_circulante": (MSCORE,),
    "imobilizado": (MSCORE,),
    "fornecedores": (PRAZO, INDICE),
    "passivo_circulante": (MSCORE,),
    "emprestimos_cp": (JURO, INDICE),
    "emprestimos_lp": (MSCORE, JURO, INDICE),
    "custo_vendas": (PRAZO, INDICE),
    "resultado_bruto": (MSCORE,),
    DESPESAS: (MSCORE,),
    "depreciacao": (MSCORE,),
    "despesas_financeiras": (JURO, INDICE),
    "lucro_operacoes_continuadas": (MSCORE,),
    "lucro_liquido": (LUCRO, INDICE),
    "caixa_operacional": (MSCORE, LUCRO, INDICE),
    "patrimonio_liquido": (DIVIDA,),
    "passivo_total": (DIVIDA,),
    "caixa_equivalentes": (INDICE,),
    "aplicacoes_financeiras": (INDICE,),
    "receitas_financeiras": (INDICE,),
}
SO_NO_ANO = {"despesas_financeiras", "lucro_operacoes_continuadas", "lucro_liquido", "caixa_operacional",
             "patrimonio_liquido", "passivo_total", "receitas_financeiras"}  # fmt: skip
DE_UM_PAIS = {BRASIL: {"patrimonio_liquido", "caixa_equivalentes", "aplicacoes_financeiras", "receitas_financeiras"},
              EUA: {"passivo_total"}}  # fmt: skip
CONTAS: dict[str, tuple[tuple[str, bool], ...]] = {
    pais: tuple((c, c not in SO_NO_ANO) for c in USOS if c not in DE_UM_PAIS[outro])
    for pais, outro in ((BRASIL, EUA), (EUA, BRASIL))
}
FALTA, ZERO, VALOR = "falta", "zero", "valor"
Contas = Mapping[str, float | None]


def estado(valores: Iterable[float | None]) -> str:
    lidos = list(valores)
    return FALTA if None in lidos else ZERO if 0 in lidos else VALOR


def _conta(contas: Contas, nome: str) -> float | None:
    partes = [contas.get(c) for c in JUNTAS.get(nome, (nome,))]
    return None if None in partes else sum(abs(p) for p in partes if p is not None)


def estados(t: Contas, t1: Contas, pais: str) -> dict[str, str]:
    """Se cada conta falta, vem zerada ou vem com valor, no exercício e, quando os sinais a usam, no ano anterior."""
    return {c: estado(_conta(x, c) for x in ((t, t1) if nos_dois else (t,))) for c, nos_dois in CONTAS[pais]}


# ---- a leitura ----

ENTRA, NENHUM_SINAL = "entra", "nenhum_sinal"
FORA: dict[str, dict[str, str]] = {
    BRASIL: {"fora_sem_versao_da_epoca": "sem_versao", "fora_sem_receita": "sem_receita"},
    EUA: {"fora_sem_versao_publica": "sem_versao", "fora_financeira": "financeira", "fora_spac": "spac",
          "fora_sem_receita": "sem_receita"},
}  # fmt: skip
MOTIVOS = {pais: (*fora.values(), NENHUM_SINAL) for pais, fora in FORA.items()}
NAO_FINANCEIRA, FINANCEIRA = "nao_financeira", "financeira"
CHAVE = ["exercicio", "cd_cvm", "dt_refer"]
COLUNAS_DO_BRASIL = (*CHAVE, "plano", "amostra", "avaliada", "alavancagem")
COLUNAS_DOS_EUA = ("exercicio", "cik", "sic", "amostra", "avaliada", "versao", "periodo", "data_anterior",
                   "alavancagem")  # fmt: skip
PRIMEIRO_TRIMESTRE = "2011q1"
TAGS = tuple(sorted(mapa.TAGS_DO_MAPA | {"InventoryNet"}))
DA_DRE = {"falta_outras_receitas": PREFIXOS_NUMERADOR, "falta_antes_dos_tributos": (PREFIXO_DENOMINADOR,)}
Linhas = dict[Any, dict[str, Any]]


def _em_paralelo(f: Callable[[Any], Linhas], pedidos: Sequence[Any], processos: int) -> Linhas:
    """O que cada leitura devolve, tudo junto: cada empresa-ano sai de uma leitura só."""
    if processos == 1:
        partes = [f(p) for p in pedidos]
    else:
        with ProcessPoolExecutor(processos) as ex:
            partes = list(ex.map(f, pedidos))
    return {i: linha for parte in partes for i, linha in parte.items()}


def _situacao(amostra: str, avaliada: bool, pais: str) -> str:
    if amostra in (NAO_FINANCEIRA, FINANCEIRA):
        return ENTRA if avaliada else NENHUM_SINAL
    return FORA[pais][amostra]


def _junta(t: pd.DataFrame, lidas: Linhas, pais: str) -> pd.DataFrame:
    """Uma linha por empresa-ano, com o que foi lido das contas; confere a alavancagem com a do estudo."""

    def coluna(nome: str, sem: Any = None) -> list[Any]:
        return [lidas.get(i, {}).get(nome, sem) for i in t.index]

    a, b = (pd.Series(v, index=t.index, dtype=float) for v in (t.alavancagem, coluna("refeita")))
    if n := int(((a.isna() != b.isna()) | ((a - b).abs() > TOLERANCIA * a.abs().clip(lower=1))).sum()):
        anos = "empresa-ano" if n == 1 else "empresa-anos"
        raise SystemExit(f"amostra do artigo, {NOMES[pais]}: a alavancagem de {n} {anos} não é a do estudo")
    nomes = [f"conta_{c}" for c, _ in CONTAS[pais]] + (list(DA_DRE) if pais == BRASIL else [])
    return pd.DataFrame({
        "codigo": t.codigo, "exercicio": t.exercicio, "setor": t.setor,
        "situacao": [_situacao(m, bool(v), pais) for m, v in zip(t.amostra, t.avaliada, strict=True)],
        "financeira": t.amostra == FINANCEIRA, "ativo_total": coluna("ativo_total"), "alavancagem": a,
        "com_as_contas": coluna("com_as_contas", False), "sem_ano_anterior": coluna("sem_ano_anterior", False),
        **{nome: coluna(nome) for nome in nomes},
    })  # fmt: skip


def _num_ano_do_brasil(pedido: tuple[int, pd.DataFrame]) -> Linhas:
    ano, pedidas = pedido
    contas = reserva_br.le_contas(ano, pedidas)
    por_empresa = {k: g for k, g in contas.groupby(["cd_cvm", "dt_refer"])}
    out: Linhas = {}
    for i, e in zip(pedidas.index, pedidas.itertuples(index=False), strict=True):
        c = por_empresa[(e.cd_cvm, e.dt_refer)]
        t = variaveis.le_ordem(c, variaveis.ULTIMO).valores
        out[i] = {"ativo_total": t["ativo_total"], "refeita": variaveis.alavancagem(c).valor}
        if e.amostra == FINANCEIRA:
            dre = [normaliza(ds) for _, ds, _ in variaveis.linhas_dre(c)]
            out[i] |= {nome: not any(ds.startswith(p) for ds in dre) for nome, p in DA_DRE.items()}
        elif e.plano == "nao_financeiro":
            t1 = variaveis.le_ordem(c, variaveis.PENULTIMO).valores
            out[i] |= {"com_as_contas": True, "sem_ano_anterior": not (c.ordem == variaveis.PENULTIMO).any(),
                       **{f"conta_{k}": v for k, v in estados(t, t1, BRASIL).items()}}  # fmt: skip
    return out


def do_brasil(processos: int = PROCESSOS) -> pd.DataFrame:
    """As empresa-anos do estudo 1, com o setor da base e as contas das que passam pela exclusão por documento."""
    s = reserva_br.le_sinais_do_estudo_1()[list(COLUNAS_DO_BRASIL)]
    setores = reserva_br.le_empresa_ano()[[*CHAVE, "setor", "dt_receb"]]
    t = s.merge(setores, on=CHAVE, how="left", validate="one_to_one")
    t = t.assign(codigo=t.cd_cvm, setor=t.setor.map(setor_do_brasil, na_action=None))
    pedidas = t[t.amostra.isin((NAO_FINANCEIRA, FINANCEIRA))]
    lidas = _em_paralelo(_num_ano_do_brasil, [(int(str(a)), g) for a, g in pedidas.groupby("exercicio")], processos)
    return _junta(t, lidas, BRASIL)


def _num_trimestre_dos_eua(pedido: tuple[str, pd.DataFrame]) -> Linhas:
    trimestre, pedidas = pedido
    num = reserva.le_tags(TAGS, entregas=set(pedidas.versao), escolhidos=[trimestre])
    do_mapa, estoques = mapa.valores_do_mapa(num), eua_03.valores_das_tags(num, {"InventoryNet"})

    def contas(versao: str, data: str | None) -> dict[str, float | None]:
        c, _, _ = mapa.contas(do_mapa[versao], data)
        return {**c, "estoques": None if data is None else estoques.get(versao, {}).get(("InventoryNet", data, "0"))}

    out: Linhas = {}
    for i, e in zip(pedidas.index, pedidas.itertuples(index=False), strict=True):
        if (versao := str(e.versao)) not in do_mapa:
            continue
        antes = eua_03._data(e.data_anterior)
        t, t1 = contas(versao, eua_03._data(e.periodo)), contas(versao, antes)
        out[i] = {"ativo_total": t["ativo_total"], "refeita": estudo.alavancagem(t).valor, "com_as_contas": True,
                  "sem_ano_anterior": antes is None,
                  **{f"conta_{k}": v for k, v in estados(t, t1, EUA).items()}}  # fmt: skip
    return out


def dos_eua(processos: int = PROCESSOS) -> pd.DataFrame:
    """As empresa-anos do estudo dos EUA, com as contas das não financeiras que têm receita. Cada 10-K está num
    trimestre só dos arquivos da SEC."""
    t = reserva.le_tabela(list(COLUNAS_DOS_EUA))
    t = t.assign(codigo=t.cik, setor=t.sic.map(setor_dos_eua, na_action=None))
    pedidas = t[t.amostra == NAO_FINANCEIRA]
    trimestres = [q for q in reserva.TRIMESTRES if q >= PRIMEIRO_TRIMESTRE]
    lidas = _em_paralelo(_num_trimestre_dos_eua, [(q, pedidas) for q in trimestres], processos)
    if faltam := len(pedidas) - len(lidas):
        raise SystemExit(f"amostra do artigo, EUA: {faltam} versão(ões) de 10-K sem nenhum número no que foi lido")
    return _junta(t, lidas, EUA)


# ---- as contagens, com a máscara ----


def _mascara(d: pd.DataFrame) -> int | str:
    """Um número sem o total ao lado: de 1 a 4, "menos de 5"; 5 ou mais, de menos de 5 companhias, "oculto"."""
    n = mascara(len(d))
    return OCULTO if isinstance(n, int) and 0 < d.codigo.nunique() < MINIMO else n


def _mascara_da_coluna(partes: Mapping[str, pd.DataFrame]) -> dict[str, int | str]:
    """Os números de uma coluna que tem o total embaixo. Se um só ficar escondido, o menor dos visíveis também fica,
    para ele não sair pela conta."""
    n = {k: len(d) for k, d in partes.items()}
    out = mascara_da_serie(n)
    out |= {k: OCULTO for k, d in partes.items() if isinstance(out[k], int) and 0 < d.codigo.nunique() < MINIMO}
    visiveis = [k for k, v in out.items() if isinstance(v, int) and v >= MINIMO]
    if visiveis and sum(isinstance(v, str) for v in out.values()) == 1:
        out[min(visiveis, key=lambda k: n[k])] = OCULTO
    return out


SERVICOS = "servicos"


def _poucas_em_servicos(t: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """O setor em que entram menos de 5 companhias é somado a Serviços: escondê-lo não bastaria, porque ele sairia pela
    conta do total. As que ficam de fora continuam no setor delas."""
    n = t[t.situacao == ENTRA].groupby("setor").codigo.nunique()
    poucos = [s for s in SETORES if s != SERVICOS and 0 < n.get(s, 0) < MINIMO]
    return t.assign(setor=t.setor.mask(t.setor.isin(poucos) & (t.situacao == ENTRA), SERVICOS)), poucos


def quem_entra(t: pd.DataFrame, pais: str, somados: Sequence[str]) -> dict[str, Any]:
    situacoes = (ENTRA, *MOTIVOS[pais])
    por_exercicio = [
        {"exercicio": int(str(a)), "todas": len(g), **{k: int((g.situacao == k).sum()) for k in situacoes}}
        for a, g in t.groupby("exercicio")
    ]
    if any(0 < v < MINIMO for linha in por_exercicio for v in linha.values()):
        raise SystemExit(f"amostra do artigo, {NOMES[pais]}: a tabela por exercício tem um número de 1 a 4")
    setores = [s for s in SETORES if (t.setor == s).any()]
    entram = {s: t[(t.setor == s) & (t.situacao == ENTRA)] for s in setores}
    if poucas := [s for s, d in entram.items() if 0 < d.codigo.nunique() < MINIMO]:
        raise SystemExit(f"amostra do artigo, {NOMES[pais]}, {', '.join(poucas)}: menos de 5 companhias entram")
    fora = {m: _mascara_da_coluna({s: t[(t.setor == s) & (t.situacao == m)] for s in setores}) for m in MOTIVOS[pais]}
    return {
        "por_exercicio": por_exercicio,
        "por_setor": [{"setor": s, ENTRA: None if s in somados else len(d),
                       "companhias": None if s in somados else int(d.codigo.nunique()),
                       **{m: fora[m][s] for m in MOTIVOS[pais]}} for s, d in entram.items()],
        "somados_a_servicos": list(somados),
        "total": {"todas": len(t), ENTRA: int((t.situacao == ENTRA).sum()),
                  "companhias": int(t[t.situacao == ENTRA].codigo.nunique()),
                  **{m: int((t.situacao == m).sum()) for m in MOTIVOS[pais]}},
    }  # fmt: skip


def _quartil(coluna: str, q: float, escala: float, casas: int) -> saida.Medida:
    def medida(d: pd.DataFrame) -> float | None:
        com = d[d[coluna].notna()]
        if com.codigo.nunique() < MINIMO:
            return None
        return round(float(com[coluna].astype(float).quantile(q)) / escala, casas)

    return medida


MEDIDAS: dict[str, saida.Medida] = {
    "empresa_anos": len,
    **{f"{nome}_{rotulo}": _quartil(coluna, q, escala, casas)
       for nome, coluna, escala, casas in (("ativo", "ativo_total", MILHAO, 1), ("alavancagem", "alavancagem", 1, 3))
       for rotulo, q in (("q1", 0.25), ("mediana", 0.5), ("q3", 0.75))},
}  # fmt: skip
# quantas não têm o número: só no total, porque numa linha escondida ele sairia pela conta
SEM_O_NUMERO: dict[str, saida.Medida] = {
    "sem_ativo": lambda d: _mascara(d[d.ativo_total.isna()]),
    "sem_alavancagem": lambda d: _mascara(d[d.alavancagem.isna()]),
}


def tamanho_e_divida(t: pd.DataFrame) -> dict[str, Any]:
    """A mediana e os quartis, só das que entram: por exercício e no total, as não financeiras; por setor, todas."""
    entram = t[t.situacao == ENTRA]
    nao_financeiras = entram[~entram.financeira.astype(bool)]
    todas = pd.concat([nao_financeiras.assign(grupo="nao_financeiras"), entram.assign(grupo="todas")])
    por_setor = saida.tabela(entram, ["setor"], MEDIDAS, cik="codigo")
    por_setor["celulas"].sort(key=lambda c: SETORES.index(c["setor"]))
    return {"por_exercicio": saida.tabela(nao_financeiras, ["exercicio"], MEDIDAS, cik="codigo"),
            "por_setor": por_setor,
            "todas": saida.tabela(todas, ["grupo"], MEDIDAS | SEM_O_NUMERO, cik="codigo")}  # fmt: skip


def _quantas_faltam(base: pd.DataFrame, conta: str, nos_dois_anos: bool) -> int | str:
    """Sem o ano anterior no documento, falta toda conta usada nos dois anos. Se, fora isso, ela falta de 1 a 4 vezes, o
    número também fica escondido, para elas não saírem pela conta."""
    sem, falta = base.sem_ano_anterior.astype(bool), base[f"conta_{conta}"] == FALTA
    n, das_sem, das_outras = (_mascara(base[d]) for d in (falta, sem, falta & ~sem))
    pela_conta = nos_dois_anos and isinstance(das_sem, int) and isinstance(das_outras, str)
    return OCULTO if isinstance(n, int) and pela_conta else n


def contas_que_faltam(t: pd.DataFrame, pais: str) -> dict[str, Any]:
    """Nas não financeiras com receita, entrem ou não, quantas vezes cada conta falta e quantas vem com zero. No Brasil,
    também as duas linhas da DRE do sinal das financeiras."""
    base = t[t.com_as_contas.astype(bool)]
    out: dict[str, Any] = {
        "base": len(base),
        "sem_ano_anterior": _mascara(base[base.sem_ano_anterior.astype(bool)]),
        "linhas": [{"conta": c, "usada_por": list(USOS[c]), "nos_dois_anos": nos_dois,
                    FALTA: _quantas_faltam(base, c, nos_dois), ZERO: _mascara(base[base[f"conta_{c}"] == ZERO])}
                   for c, nos_dois in CONTAS[pais]],
    }  # fmt: skip
    if set(DA_DRE) <= set(t.columns):
        financeiras = t[t[list(DA_DRE)].notna().all(axis=1)]
        out["financeiras"] = {"base": len(financeiras),
                              **{c: _mascara(financeiras[financeiras[c].astype(bool)]) for c in DA_DRE}}  # fmt: skip
    return out


def resume(t: pd.DataFrame, pais: str) -> dict[str, Any]:
    t, somados = _poucas_em_servicos(t)
    return {**quem_entra(t, pais, somados), "tamanho_e_divida": tamanho_e_divida(t),
            "contas": contas_que_faltam(t, pais)}  # fmt: skip


# ---- o comando ----


def _commit() -> str:
    """O commit do programa que fez a conta: nada do código pode estar fora de um commit."""
    if e5._git("status", "--porcelain", "--", "chiocca"):
        raise SystemExit("amostra do artigo: há mudança no código fora de um commit")
    return e5._git("rev-parse", "HEAD")


def _entradas() -> dict[str, Any]:
    """O SHA-256 de cada arquivo lido: no Brasil, a base e o resultado do estudo 1; nos EUA, a tabela do cálculo único e
    os trimestres da SEC, que as reservas conferem antes de ler."""
    return {
        BRASIL: {**{f"data/base/{n}": s for n, s in reserva_br.sha_da_base().items()},
                 "resultados/sinais_empresa_ano.csv": procedencia.sha256(reserva_br.SINAIS_DO_ESTUDO_1)},
        EUA: {"resultados/eua/empresa_anos.csv.gz": procedencia.sha_registrado("tabela_eua"),
              "fsds": procedencia.sha_registrado("fsds")},
    }  # fmt: skip


def roda(destino: Path = DESTINO, permitidos: Sequence[Path] = saida.PUBLICADOS,
         intermediarias: Path = saida.INTERMEDIARIOS) -> Path:  # fmt: skip
    if destino.exists():
        raise SystemExit(f"amostra do artigo: {destino.name} já existe; nada foi lido")
    commit, entradas = _commit(), _entradas()
    lidas, tabelas = {BRASIL: do_brasil(), EUA: dos_eua()}, {}
    for pais, t in lidas.items():
        arquivo = saida.grava_intermediario(t, f"{INTERMEDIARIA}_{pais}.csv", intermediarias)
        tabelas[pais] = {"arquivo": arquivo.name, "linhas": len(t), "sha256": procedencia.sha256(arquivo)}
    resultado = {
        "gerado_por": "python -m chiocca.laboratorio.amostra_do_artigo",
        "o_que_e": "quem entra e quem fica de fora, o tamanho, a dívida e as contas que faltam; só descrição, sem "
                   "correção, caso, alerta ou índice",
        "setores": {"da_cvm": {k: list(v) for k, v in SETORES_DA_CVM.items()},
                    "sem_setor_na_cvm": list(SEM_SETOR_NA_CVM),
                    "sic": {k: [list(f) for f in v] for k, v in SIC.items()}},
        "paises": {pais: resume(t, pais) for pais, t in lidas.items()},
        "execucao": {"commit": commit, "python": platform.python_version(),
                     "feito_em": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
                     "entradas": entradas, "tabelas": tabelas},
    }  # fmt: skip
    return saida.grava(resultado, destino, permitidos)


if __name__ == "__main__":
    if sys.argv[1:]:
        print(__doc__)
    else:
        print(f"gravado: {roda().relative_to(RAIZ)}")
