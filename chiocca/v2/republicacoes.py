"""As republicações de 2010 a 2022 contadas pela regra do estudo 2, e o poder do teste de 2027 (item 5 da decisão de
Roberto de 25/12/2026). Nada aqui cruza alerta com republicação.

    python -m chiocca.v2.republicacoes            # a contagem e o poder; grava docs/republicacoes_numeros.json
    python -m chiocca.v2.republicacoes --poder    # refaz só a taxa e o poder, com a contagem já gravada

**A contagem.** Nas não financeiras avaliadas pelo motor v1 no estudo 1, de 2010 a 2022, a republicação relevante é a da
seção 7.2 do pré-registro do estudo 2 (definição na seção 4.2): na DFP de t+1, na versão pública no corte de t+1, o
comparativo de t tem diferença destacada (`chiocca.v2.comparativo`: acima da tolerância e de 1% do ativo total) no
patrimônio líquido ou no lucro líquido, em relação à versão de t usada pelo motor. O pré-registro tinha contado a taxa
em todas as companhias e com a última versão (`chiocca.v2.estudo2_numeros.republicacoes`).

**Os três grupos**, pelas duas contas que a regra compara (o patrimônio e o lucro):
- erro de escala: as duas mudam exatamente mil vezes (conta zerada nas duas versões não conta;
  decisão de Roberto de 25/12/2026: fica a conta exata, sem folga);
- queda: a diferença destacada diminui o patrimônio ou o lucro;
- só aumento: as outras.

**O poder.** A conta aproximada do pré-registro com a taxa refeita, e uma simulação do próprio teste: as empresa-anos de
2021 e 2022 (os dois últimos exercícios com o seguinte dentro do lacre), com os alertas do v1 e da regra boba que elas
tiveram, e republicações sorteadas por nós; o teste é o da seção 7.2 (DR, bootstrap por companhia, percentil 5). Dá a
chance de sair "associação positiva" e a de sair também "o motor separa melhor que a regra boba", as duas conclusões que
a política de sinais exige juntas.

Lê a base do estudo 1 (`data/base/`) e a saída empresa a empresa dele (`resultados/sinais_empresa_ano.csv`), guardadas
no `chiocca-dados-privados`, só com o SHA-256 do inventário. Só contagens saem daqui, nunca uma companhia.
"""

from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter
from collections.abc import Iterator, Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from chiocca import base
from chiocca.sinais_amostra import AMOSTRA_NF
from chiocca.v2 import comparativo, lacre
from chiocca.v2.estudo2_numeros import poder_secundario

RAIZ = base.RAIZ
BASE = RAIZ / "data" / "base"
SINAIS = RAIZ / "resultados" / "sinais_empresa_ano.csv"
DESTINO = RAIZ / "docs" / "republicacoes_numeros.json"
INVENTARIO = RAIZ / "docs" / "auditoria" / "inventario_dados_brutos.json"
ESTUDO_2_NUMEROS = RAIZ / "docs" / "estudo_2_numeros.json"
GUARDADOS = {"base": "resultados/base/2026-12-15/", "sinais": "estudo-1/2026-12-15/sinais_empresa_ano.csv"}

EXERCICIOS = range(2010, lacre.ULTIMO_EXERCICIO_LIBERADO)  # 2010 a 2022: a DFP seguinte vai até 2023
JANELA_DO_PRE_REGISTRO = range(2013, 2023)  # a da taxa de 4,7% (seção 4.2 do pré-registro do estudo 2)
PATRIMONIO, LUCRO = ("BPP", "2.03"), ("DRE", "3.11")
LINHAS_ESTREITAS = (PATRIMONIO, LUCRO)  # as da avaliação secundária registrada (um teste confere)
MIL = 1000.0
ESCALA, QUEDA, SO_AUMENTO = "erro_de_escala", "queda", "so_aumento"
GRUPOS = (ESCALA, QUEDA, SO_AUMENTO)
FOLGA_DA_REFERENCIA = 0.005  # a menor folga com que o erro de escala dá os 40 da revisão externa
REFERENCIA = {"comparadas": 5623, "republicacoes": 275, ESCALA: 40, QUEDA: 166, SO_AUMENTO: 69}

ANOS_DA_SIMULACAO = (2021, 2022)
RAZOES = (1.0, 1.5, 2.0, 3.0)
SIMULACOES = 4000
REAMOSTRAGENS = 2000
SEMENTE = 20261225
PERCENTIL_INFERIOR = 5.0  # o da seção 7.2
LOTE = 500


# ----------------------------------------------------------------------------------------------------------------------
# A leitura, dentro do lacre


def _sha256(caminho: Path) -> str:
    return hashlib.sha256(caminho.read_bytes()).hexdigest()


def entradas_guardadas() -> dict[str, str]:
    """Os arquivos lidos aqui, com o SHA-256 das cópias do privado (pelo inventário)."""
    itens = json.loads(INVENTARIO.read_text(encoding="utf-8"))["itens"]
    por_arquivo = {str(i["arquivo"]): str(i["sha256"]) for i in itens}
    nomes = ["empresa_ano.csv", *(f"contas_{a}.csv.gz" for a in range(EXERCICIOS.start, EXERCICIOS.stop + 1))]
    out = {f"data/base/{n}": por_arquivo[GUARDADOS["base"] + n] for n in nomes}
    return out | {"resultados/sinais_empresa_ano.csv": por_arquivo[GUARDADOS["sinais"]]}


def confere_entradas(esperadas: Mapping[str, str], raiz: Path = RAIZ) -> None:
    for nome, sha in esperadas.items():
        if not (raiz / nome).exists() or _sha256(raiz / nome) != sha:
            raise SystemExit(f"republicações: {nome} não é a cópia guardada (SHA-256 {sha[:12]}…)")


def le_empresa_ano(pasta: Path = BASE) -> pd.DataFrame:
    """A tabela das empresa-anos da base, só até o último exercício liberado e com versão entregue até 31/12/2024."""
    t = lacre.so_liberados(pd.read_csv(pasta / "empresa_ano.csv", dtype={"cd_cvm": str, "num_doc": str}))
    entregue = t.dt_receb.astype("string").str[:10]
    return t[entregue.isna() | (entregue <= lacre.DATA_REFERENCIA_MAXIMA.isoformat())].reset_index(drop=True)


def le_avaliadas(caminho: Path = SINAIS) -> pd.DataFrame:
    """As não financeiras avaliadas pelo v1 no estudo 1, de 2010 a 2022: só a identificação, sem nenhum alerta."""
    s = pd.read_csv(caminho, dtype={"cd_cvm": str}, usecols=["exercicio", "cd_cvm", "dt_refer", "amostra", "avaliada"])
    s = s[s.exercicio.isin(list(EXERCICIOS)) & (s.amostra == AMOSTRA_NF)]
    return s[s.avaliada.astype(str).str.lower().eq("true")][["exercicio", "cd_cvm", "dt_refer"]].reset_index(drop=True)


def leituras_do_exercicio(ano: int, tabela: pd.DataFrame, pasta: Path = BASE) -> dict[tuple[str, str], base.Leitura]:
    """As DFPs do exercício na versão pública no corte dele (a do motor), por companhia e data de referência."""
    lacre.garantir_liberado(ano)
    contas = pd.read_csv(pasta / f"contas_{ano}.csv.gz", dtype={"cd_cvm": str, "cd_conta": str, "ds_conta": str})
    por = {k: g for k, g in contas.groupby(["cd_cvm", "dt_refer"])}
    vazia = pd.DataFrame(columns=base.COLUNAS)
    out = {}
    for e in tabela[tabela.exercicio == ano].itertuples():
        tipo = str(e.tipo) if isinstance(e.tipo, str) else None
        out[(str(e.cd_cvm), str(e.dt_refer))] = base.Leitura(
            str(e.cd_cvm), str(e.dt_refer), None, str(e.status), tipo=tipo,
            contas=por.get((e.cd_cvm, e.dt_refer), vazia))  # fmt: skip
    return out


# ----------------------------------------------------------------------------------------------------------------------
# A contagem


def mil_vezes(valor: float, comparativo_: float, folga: float = 0.0) -> bool:
    """A conta mudou mil vezes, para mais ou para menos; com folga, até essa fração de diferença."""
    if folga == 0.0:
        return comparativo_ == MIL * valor or valor == MIL * comparativo_
    if valor == 0.0 or comparativo_ == 0.0:
        return valor == comparativo_
    razao = comparativo_ / valor
    return abs(razao / MIL - 1) <= folga or abs(razao * MIL - 1) <= folga


def _pares(juntas: pd.DataFrame, chaves: Sequence[Any] | None = None) -> list[tuple[float, float]]:
    """Os valores (na versão usada, no comparativo) das contas pedidas; conta zerada nas duas versões fica fora."""
    t = juntas if chaves is None else juntas[juntas.index.isin(list(chaves))]
    pares = zip(t.valor.astype(float), t.comparativo.astype(float))
    return [(v, c) for v, c in pares if v != 0.0 or c != 0.0]


def _todas(pares: Sequence[tuple[float, float]], folga: float = 0.0) -> bool:
    return bool(pares) and all(mil_vezes(v, c, folga) for v, c in pares)


def compara(lt: base.Leitura, seg: base.Leitura) -> dict[str, Any]:
    """A republicação de uma empresa-ano pela regra 7.2 (estreita), a larga, e o grupo dela."""
    destacadas = {(d.demonstracao, d.cd_conta): d.diferenca for d in comparativo.comparar(lt, seg) if d.destacada}
    estreitas = {k: destacadas[k] for k in LINHAS_ESTREITAS if k in destacadas}
    linha: dict[str, Any] = {"republicada": bool(estreitas), "larga": bool(destacadas), "grupo": None}
    if not estreitas:
        return linha
    juntas = comparativo._juntas(lt, seg)
    assert juntas is not None
    em_escala = _todas(_pares(juntas, LINHAS_ESTREITAS))
    chave_das_destacadas = [("DFC" if d.startswith("DFC") else d, c) for d, c in destacadas]
    linha |= {
        "grupo": ESCALA if em_escala else QUEDA if min(estreitas.values()) < 0 else SO_AUMENTO,
        "cai": min(estreitas.values()) < 0,
        "escala_em_todas_as_contas": _todas(_pares(juntas)),
        "escala_nas_destacadas": _todas(_pares(juntas, chave_das_destacadas)),
        "escala_com_folga": _todas(_pares(juntas, list(estreitas)), FOLGA_DA_REFERENCIA),
    }
    return linha


def empresa_anos(
    avaliadas: pd.DataFrame, tabela: pd.DataFrame, pasta: Path = BASE, exercicios: range = EXERCICIOS
) -> pd.DataFrame:
    """Uma linha por empresa-ano avaliada: se há a DFP seguinte do mesmo tipo no corte dela e, se houver, a republicação
    e o grupo. Fica só na memória: por companhia, nada é gravado. Com menos exercícios, as DFPs dos outros nem são
    abertas."""
    linhas = []
    atual = leituras_do_exercicio(exercicios.start, tabela, pasta)
    for ano in exercicios:
        seguinte = leituras_do_exercicio(ano + 1, tabela, pasta)
        ultima: dict[str, str] = {}  # como em `base.como_era`: a maior data de referência do exercício
        for cd, dt in seguinte:
            ultima[cd] = max(ultima.get(cd, ""), dt)
        for e in avaliadas[avaliadas.exercicio == ano].itertuples():
            lt = atual[(str(e.cd_cvm), str(e.dt_refer))]
            if lt.status != base.OK:
                raise ValueError("empresa-ano avaliada pelo v1 sem versão na data de corte")
            seg = seguinte.get((str(e.cd_cvm), ultima.get(str(e.cd_cvm), "")))
            situacao = base.SEM_DOCUMENTO if seg is None else seg.status
            if situacao == base.OK and seg is not None and seg.tipo != lt.tipo:
                situacao = "tipo_diferente"
            linha = {"exercicio": ano, "cd_cvm": str(e.cd_cvm), "dt_refer": str(e.dt_refer), "situacao": situacao}
            if situacao == base.OK and seg is not None:
                linha |= compara(lt, seg)
            linhas.append(linha)
        atual = seguinte
    return pd.DataFrame(linhas)


def _janela(d: pd.DataFrame, anos: range) -> dict[str, Any]:
    c = d[d.exercicio.isin(list(anos))]
    r = c[c.republicada.astype(bool)]
    grupos = {g: int((r.grupo == g).sum()) for g in GRUPOS}
    n = len(c)
    taxas = {"todas": len(r) / n, "sem_erro_de_escala": (len(r) - grupos[ESCALA]) / n, QUEDA: grupos[QUEDA] / n}
    return {"exercicios": [anos.start, anos.stop - 1], "comparadas": n, "republicacoes": len(r), "grupos": grupos,
            "taxas": taxas}  # fmt: skip


def outras_leituras(r: pd.DataFrame) -> dict[str, dict[str, int]]:
    """Os três grupos por outras leituras do erro de escala, só como descrição."""
    leituras = {"todas_as_contas_das_demonstracoes": "escala_em_todas_as_contas",
                "todas_as_contas_destacadas": "escala_nas_destacadas",
                "patrimonio_e_lucro_com_folga_de_0,5%": "escala_com_folga"}  # fmt: skip
    out = {}
    for nome, coluna in leituras.items():
        esc, cai = r[coluna].astype(bool), r.cai.astype(bool)
        out[nome] = {ESCALA: int(esc.sum()), QUEDA: int((~esc & cai).sum()), SO_AUMENTO: int((~esc & ~cai).sum())}
    return out


def persistencia(d: pd.DataFrame) -> dict[str, Any]:
    """Quanto a republicação se repete na mesma companhia no exercício seguinte (só entre as comparadas nos dois)."""
    x = d.groupby(["exercicio", "cd_cvm"], as_index=False).agg(republicada=("republicada", "any"))
    p = x.merge(x.assign(exercicio=x.exercicio + 1), on=["exercicio", "cd_cvm"], suffixes=("", "_antes"))
    antes, agora = p.republicada_antes.astype(bool), p.republicada.astype(bool)
    return {"pares": len(p), "republicada_antes": int(antes.sum()), "nos_dois": int((antes & agora).sum()),
            "taxa_se_republicada_antes": float(agora[antes].mean()),
            "taxa_se_nao_republicada_antes": float(agora[~antes].mean())}  # fmt: skip


def contagem(ea: pd.DataFrame) -> dict[str, Any]:
    d = ea[ea.situacao == base.OK].reset_index(drop=True)
    r = d[d.republicada.astype(bool)]
    por_exercicio = {str(a): {"comparadas": len(g), "republicacoes": int(g.republicada.astype(bool).sum())}
                     for a, g in d.groupby("exercicio")}  # fmt: skip
    fora = Counter(ea.situacao[ea.situacao != base.OK])
    return {
        "avaliadas_pelo_v1": len(ea), "sem_a_dfp_seguinte_comparavel": sum(fora.values()),
        "companhias": int(d.cd_cvm.nunique()), "companhias_com_republicacao": int(r.cd_cvm.nunique()),
        "regra_larga": int(d.larga.astype(bool).sum()),
        "de_2010_a_2022": _janela(d, EXERCICIOS), "de_2013_a_2022": _janela(d, JANELA_DO_PRE_REGISTRO),
        "por_exercicio": por_exercicio, "outras_leituras_do_erro_de_escala": outras_leituras(r),
        "persistencia": persistencia(d),
    }  # fmt: skip


# ----------------------------------------------------------------------------------------------------------------------
# O poder do teste de 2027


def estrutura(comparadas: pd.DataFrame, caminho: Path = SINAIS) -> pd.DataFrame:
    """As empresa-anos da simulação, com os alertas do v1 e da regra boba. A coluna da republicação nunca entra aqui."""
    if set(comparadas.columns) != {"exercicio", "cd_cvm", "dt_refer"}:
        raise ValueError("a estrutura da simulação recebe só a identificação das empresa-anos")
    s = pd.read_csv(caminho, dtype={"cd_cvm": str},
                    usecols=["exercicio", "cd_cvm", "dt_refer", "em_alerta", "alerta_regra_boba"])  # fmt: skip
    x = comparadas[comparadas.exercicio.isin(ANOS_DA_SIMULACAO)].merge(s, on=["exercicio", "cd_cvm", "dt_refer"])
    sim = {c: x[c].astype(str).str.lower().eq("true") for c in ("em_alerta", "alerta_regra_boba")}
    return pd.DataFrame({"cd_cvm": x.cd_cvm, "motor": sim["em_alerta"], "boba": sim["alerta_regra_boba"]})


def chances(motor: np.ndarray, boba: np.ndarray, taxa: float, razao: float, razao_da_boba: float) -> np.ndarray:
    """A chance de republicação de cada empresa-ano: multiplicada por `razao` em alerta do v1 e por `razao_da_boba` no
    decil mais endividado, com a média igual à taxa."""
    peso = np.where(motor, razao, 1.0) * np.where(boba, razao_da_boba, 1.0)
    p: np.ndarray = taxa * peso / peso.mean()
    if p.max() > 1:
        raise ValueError("a razão pedida passa de 100% de chance")
    return p


def pesos_do_sorteio(rng: np.random.Generator, companhias: int, reamostragens: int) -> np.ndarray:
    """Quantas vezes cada companhia sai em cada reamostragem, no mesmo sorteio do bootstrap da avaliação secundária
    registrada (um teste confere)."""
    out = np.empty((reamostragens, companhias))
    for b in range(reamostragens):
        out[b] = np.bincount(rng.integers(0, companhias, size=companhias), minlength=companhias)
    return out


def _drs(pesos: np.ndarray, grupo: np.ndarray, alerta: np.ndarray, y: np.ndarray, n: int) -> np.ndarray:
    """A DR de cada simulação (coluna de `y`) em cada reamostragem (linha de `pesos`)."""

    def soma(linhas: np.ndarray) -> np.ndarray:
        por = np.zeros((n, linhas.shape[1]))
        np.add.at(por, grupo, linhas)
        out: np.ndarray = pesos @ por
        return out

    a = alerta[:, None].astype(float)
    dentro: np.ndarray = soma(y * a) / soma(a) - soma(y * (1 - a)) / soma(1 - a)
    return dentro


def simula(e: pd.DataFrame, taxa: float, razao: float, razao_da_boba: float, simulacoes: int = SIMULACOES,
           reamostragens: int = REAMOSTRAGENS, semente: int = SEMENTE) -> dict[str, float]:  # fmt: skip
    """A fração das simulações em que o teste da seção 7.2 dá cada conclusão."""
    motor, boba = e.motor.to_numpy(bool), e.boba.to_numpy(bool)
    codigos = sorted(set(e.cd_cvm), key=int)
    grupo = np.array([codigos.index(c) for c in e.cd_cvm])
    p = chances(motor, boba, taxa, razao, razao_da_boba)
    rng = np.random.default_rng(semente)
    positiva = melhor = juntas = 0
    for inicio in range(0, simulacoes, LOTE):
        k = min(LOTE, simulacoes - inicio)
        y = (rng.random((len(p), k)) < p[:, None]).astype(float)
        w = pesos_do_sorteio(rng, len(codigos), reamostragens)
        dr_motor, dr_boba = _drs(w, grupo, motor, y, len(codigos)), _drs(w, grupo, boba, y, len(codigos))
        ok_motor = np.percentile(dr_motor, PERCENTIL_INFERIOR, axis=0) > 0
        ok_dif = np.percentile(dr_motor - dr_boba, PERCENTIL_INFERIOR, axis=0) > 0
        positiva, melhor, juntas = positiva + ok_motor.sum(), melhor + ok_dif.sum(), juntas + (ok_motor & ok_dif).sum()
    return {"associacao_positiva": round(float(positiva) / simulacoes, 3),
            "separa_melhor_que_a_regra_boba": round(float(melhor) / simulacoes, 3),
            "as_duas_juntas": round(float(juntas) / simulacoes, 3)}  # fmt: skip


def cenarios(taxas: Mapping[str, float]) -> Iterator[tuple[str, float, float, str, float]]:
    for nome, taxa in taxas.items():
        for razao in RAZOES:
            yield nome, taxa, razao, "sem_efeito_proprio", 1.0
            if razao > 1:
                yield nome, taxa, razao, "com_o_mesmo_efeito_do_motor", razao


def poder(c: Mapping[str, Any], e: pd.DataFrame) -> dict[str, Any]:
    """A conta do pré-registro com a taxa refeita e a simulação do teste."""
    escrito = json.loads(ESTUDO_2_NUMEROS.read_text(encoding="utf-8"))["derivados"]
    taxas = c["de_2013_a_2022"]["taxas"]
    linhas = [{"taxa": nome, "razao": razao, "regra_boba": boba, **simula(e, taxa, razao, rb)}
              for nome, taxa, razao, boba, rb in cenarios(taxas)]  # fmt: skip
    m, b = e.motor.astype(bool), e.boba.astype(bool)
    return {
        "escrito_no_pre_registro": {"taxa": escrito["taxas_2013_2022"]["pl_ou_lucro"],
                                    **escrito["poder_secundario"]["pl_ou_lucro"]},
        "mesma_conta_com_a_taxa_refeita": {k: poder_secundario(v) for k, v in taxas.items()},
        "simulacao": {
            "exercicios": list(ANOS_DA_SIMULACAO), "empresa_anos": len(e), "companhias": int(e.cd_cvm.nunique()),
            "em_alerta_do_v1": int(m.sum()), "na_regra_boba": int(b.sum()),
            "em_alerta_do_v1_entre_as_da_regra_boba": float(m[b].mean()),
            "em_alerta_do_v1_entre_as_outras": float(m[~b].mean()),
            "simulacoes": SIMULACOES, "reamostragens": REAMOSTRAGENS, "semente": SEMENTE, "resultados": linhas},
    }  # fmt: skip


# ----------------------------------------------------------------------------------------------------------------------


def calcula(so_o_poder: bool = False) -> dict[str, Any]:
    esperadas = entradas_guardadas()
    confere_entradas(esperadas)
    tabela, avaliadas = le_empresa_ano(), le_avaliadas()
    if so_o_poder:
        gravado = json.loads(DESTINO.read_text(encoding="utf-8"))
        c = gravado["contagem"]
        comparadas = _comparaveis(avaliadas, tabela)
    else:
        ea = empresa_anos(avaliadas, tabela)
        c = contagem(ea)
        comparadas = ea.loc[ea.situacao == base.OK, ["exercicio", "cd_cvm", "dt_refer"]]
    return {
        "gerado_por": "python -m chiocca.v2.republicacoes",
        "o_que_e": "as republicações de 2010 a 2022 nas não financeiras avaliadas pelo v1, pela regra da seção 7.2 do "
        "pré-registro do estudo 2, e o poder do teste de 2027; nada cruza alerta com republicação",
        "pedido": "decisão de Roberto de 25/12/2026, item 5",
        "entradas": esperadas,
        "referencia_da_revisao_externa": REFERENCIA,
        "contagem": c,
        "poder": poder(c, estrutura(comparadas)),
    }


def _comparaveis(avaliadas: pd.DataFrame, tabela: pd.DataFrame) -> pd.DataFrame:
    """As empresa-anos da simulação com a DFP seguinte do mesmo tipo no corte dela, sem ler nenhuma conta."""
    t = tabela.sort_values("dt_refer").groupby(["exercicio", "cd_cvm"], as_index=False).last()
    seguinte = t.assign(exercicio=t.exercicio - 1)[["exercicio", "cd_cvm", "status", "tipo"]]
    atual = tabela[["exercicio", "cd_cvm", "dt_refer", "tipo"]].rename(columns={"tipo": "tipo_atual"})
    x = avaliadas.merge(atual, on=["exercicio", "cd_cvm", "dt_refer"]).merge(seguinte, on=["exercicio", "cd_cvm"])
    return x.loc[(x.status == base.OK) & (x.tipo == x.tipo_atual), ["exercicio", "cd_cvm", "dt_refer"]]


def main(argv: list[str]) -> None:
    r = calcula(so_o_poder="--poder" in argv)
    DESTINO.write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in r.items() if k != "entradas"}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
