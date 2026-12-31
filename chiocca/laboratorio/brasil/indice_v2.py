"""O índice de pesos iguais, versão 2 (BR-EXP-009, ficha aprovada por Roberto em 27/12/2026): a conta, sem ler nenhum
dado. A versão 1 é a nota congelada pelo BR-EXP-008. São três mudanças, cada uma sozinha e as três juntas:

a) o setor: de cada ingrediente é subtraída a mediana das avaliadas do mesmo setor e exercício, e só depois o negativo
   vira zero (`com_sinal`, `tira_a_mediana`);
b) a alavancagem entra na soma como um sétimo item, com o peso de um ingrediente;
c) no lugar do valor de cada item entra a posição dele na fila do exercício (`posicao_na_fila`).

Sem a (c), cada item é limitado ao percentil 99 e dividido pelo desvio-padrão, refeitos por país nos exercícios da
escolha. Nenhum peso é aprendido, e nada aqui usa o acontecimento, fora a medida das listas (`mede`), a escolha
(`escolhe`) e a porta (`porta`), escritas na ficha antes de rodar. A mediana, o percentil 99, o desvio-padrão e a fila
são feitos entre as avaliadas que têm nota: sem lucro líquido, caixa operacional ou ativo, não há nota.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from fractions import Fraction
from typing import Any

import numpy as np
import pandas as pd

from chiocca.laboratorio.brasil import br_exp_003 as e3
from chiocca.laboratorio.brasil import indice_de_pesos as ip
from chiocca.laboratorio.brasil import medida_unica as mu
from chiocca.laboratorio.eua import us_exp_006_v2 as e6

VERSAO_1, BOBA = "versao_1", mu.BOBA
SETOR, COM_ALAVANCAGEM, FILA, AS_TRES = "setor", "com_a_alavancagem", "fila", "as_tres"
# Na ordem do desempate da escolha: primeiro as que mudam uma coisa só, na ordem da ficha.
VARIANTES = (SETOR, COM_ALAVANCAGEM, FILA, AS_TRES)
MUDANCAS = {SETOR: (SETOR,), COM_ALAVANCAGEM: (COM_ALAVANCAGEM,), FILA: (FILA,),
            AS_TRES: (SETOR, COM_ALAVANCAGEM, FILA)}  # fmt: skip
MINIMO_DO_GRUPO = 10
ANTES = tuple(f"antes_{k}" for k in ip.INGREDIENTES)  # as colunas dos ingredientes antes de o negativo virar zero
ALAVANCAGEM = "alavancagem"

# ----------------------------------------------------------------------------------------------------------------------
# Os ingredientes antes de o negativo virar zero


def com_sinal(
    t: ip.Contas, t1: ip.Contas, taxa: float | None, com_caixa: bool = True
) -> dict[str, float | None] | None:
    """Os seis, ÷ ativo médio, com o valor negativo; None onde falta a conta (nos EUA, sem `com_caixa`, o sexto sempre).
    Zerado o negativo, cada um é o ingrediente da versão 1 (`indice_de_pesos.ingredientes`): as parcelas de dentro do
    estoque e do resto do lucro contam só o que passa de zero, como lá."""
    partes, medio = e3.partes_da_d1(t, t1, taxa), e6._medio(t, t1)
    lucro, operacional, despesa = t["lucro_liquido"], t["caixa_operacional"], t["despesas_financeiras"]
    if partes is None or medio is None or lucro is None or operacional is None:
        return None
    f, r, bruto = partes["F"], partes["R"], ip._estoque_bruto(t, t1)
    d, d1 = e3._divida(t), e3._divida(t1)
    sem_juros = despesa is None or taxa is None or d is None or d1 is None
    em_reais = {
        ip.JUROS: None if sem_juros else abs(despesa) - taxa * (d + d1) / 2,  # type: ignore[arg-type,operator]
        ip.FORNECEDORES: e3._alem(t["fornecedores"], t1["fornecedores"], t["custo_vendas"], t1["custo_vendas"]),
        ip.RECEBIVEIS: e3._alem(t["contas_a_receber"], t1["contas_a_receber"], t["receita_liquida"],
                                t1["receita_liquida"]),
        ip.ESTOQUES: None if bruto is None else bruto - f,
        ip.RESTO: lucro - operacional + f - r - e3._acima(bruto),
        ip.CAIXA: ip._que_nao_rende(t, t1, taxa) if com_caixa else None,
    }  # fmt: skip
    return {k: None if v is None else v / medio for k, v in em_reais.items()}


# ----------------------------------------------------------------------------------------------------------------------
# As três mudanças


def tira_a_mediana(
    antes: np.ndarray, ex: np.ndarray, setor: np.ndarray, codigo: np.ndarray, minimo: int = MINIMO_DO_GRUPO
) -> np.ndarray:
    """De cada ingrediente (uma coluna de `antes`, NaN onde falta a conta), a mediana das avaliadas do mesmo setor e
    exercício, se pelo menos `minimo` companhias têm o ingrediente; senão, ou sem setor, a de todas as do exercício.
    Depois, o negativo vira zero. Quem não tem a conta fica com zero e fora da mediana."""
    out = np.zeros_like(antes)
    for j in range(antes.shape[1]):
        q = pd.DataFrame({"ex": ex, "setor": setor, "codigo": codigo, "v": antes[:, j]})
        q = q[q.v.notna()]
        grupo = q.groupby(["ex", "setor"])  # sem setor, a linha não está em nenhum grupo
        do_grupo = grupo.v.transform("median").where(grupo.codigo.transform("nunique") >= minimo)
        mediana = do_grupo.fillna(q.groupby("ex").v.transform("median"))
        out[q.index.to_numpy(), j] = np.maximum(q.v - mediana, 0.0)
    return out


def posicao_na_fila(v: np.ndarray, ex: np.ndarray) -> np.ndarray:
    """A posição de cada valor na fila do exercício, de 0 a 1: a parte das empresa-anos com valor menor, mais metade das
    que têm o mesmo valor (a própria inclusive). Sem valor, fora da fila (NaN)."""
    por = pd.Series(np.asarray(v, dtype=float)).groupby(np.asarray(ex))
    out: np.ndarray = ((por.rank(method="average") - 0.5) / por.transform("count")).to_numpy(float)
    return out


def _itens(t: pd.DataFrame, mudancas: Sequence[str]) -> np.ndarray:
    """As parcelas da nota antes do tratamento, uma coluna por item: os seis ingredientes, comparados com o setor se for
    o caso, e a alavancagem, se ela entra. NaN na linha inteira de quem não tem nota."""
    x = t[list(ip.INGREDIENTES)].to_numpy(float)
    com = ~np.isnan(x).any(axis=1)
    if SETOR in mudancas:
        antes = np.where(com[:, None], t[list(ANTES)].to_numpy(float), np.nan)
        x = tira_a_mediana(antes, t.exercicio.to_numpy(), t.setor.to_numpy(object), t.codigo.to_numpy())
        x[~com] = np.nan
    if COM_ALAVANCAGEM in mudancas:
        x = np.column_stack([x, np.where(com, t[ALAVANCAGEM].to_numpy(float), np.nan)])
    return x


def _constantes(itens: np.ndarray) -> dict[str, np.ndarray]:
    """O percentil 99 e o desvio-padrão de cada item, como os da versão 1, nas linhas que têm o item."""
    por = [ip.constantes(coluna[~np.isnan(coluna)][:, None]) for coluna in itens.T]
    return {k: np.array([c[k][0] for c in por]) for k in por[0]}


def _soma(itens: np.ndarray, ex: np.ndarray, constantes: Mapping[str, np.ndarray] | None) -> np.ndarray:
    """A nota: a soma dos itens, cada um com o peso 1, pela posição na fila ou, com as constantes, pelo valor tratado.
    A alavancagem que falta conta zero; quem não tem nota continua sem nota."""
    if constantes is None:
        z = np.column_stack([posicao_na_fila(coluna, ex) for coluna in itens.T])
    else:
        z = ip.trata(itens, constantes)
    sem_nota = np.isnan(itens[:, : len(ip.INGREDIENTES)]).any(axis=1)
    out: np.ndarray = np.where(sem_nota, np.nan, np.nan_to_num(z).sum(axis=1))
    return out


def notas(t: pd.DataFrame, indice: Mapping[str, Any], pais: str) -> dict[str, np.ndarray]:
    """A nota de cada versão entre as avaliadas de um país: a versão 1, congelada, e as quatro variantes. NaN sem
    nota."""
    ex = t.exercicio.to_numpy()
    out = {VERSAO_1: ip.nota_congelada(t[list(ip.INGREDIENTES)].to_numpy(float), indice, pais)}
    for v, mudancas in MUDANCAS.items():
        itens = _itens(t, mudancas)
        out[v] = _soma(itens, ex, None if FILA in mudancas else _constantes(itens))
    return out


def listas(t: pd.DataFrame, das_notas: Mapping[str, np.ndarray]) -> dict[str, np.ndarray]:
    """Em cada exercício, as ⌈10% × n⌉ de maior nota, com n = as avaliadas; no empate, a maior alavancagem e, depois, o
    menor código. E a regra boba, a maior alavancagem, com uma lista do mesmo tamanho."""
    ex, alav, codigo = t.exercicio.to_numpy(), t[ALAVANCAGEM].to_numpy(float), t.codigo.to_numpy(np.int64)
    feitas = {r: mu.no_orcamento(ex, [n, alav], codigo) for r, n in das_notas.items()}
    feitas[BOBA] = mu.no_orcamento(ex, [alav], codigo)
    return {r: feitas[r] for r in (VERSAO_1, BOBA, *VARIANTES) if r in feitas}


# ----------------------------------------------------------------------------------------------------------------------
# A medida, a escolha e a porta


@dataclass(frozen=True)
class Medida:
    """Uma lista num país, só com as empresa-anos em que dá para ver o acontecimento: os acertos, o tamanho e os acertos
    que um sorteio com uma lista do mesmo tamanho teria."""

    acertos: int
    em_alerta: int
    sorteio: Fraction

    @property
    def vezes(self) -> Fraction:
        return Fraction(self.acertos) / self.sorteio if self.sorteio else Fraction(0)

    @property
    def precisao(self) -> Fraction:
        return Fraction(self.acertos, self.em_alerta)


def mede(lista: np.ndarray, y: np.ndarray, visivel: np.ndarray, ex: np.ndarray) -> Medida:
    """O sorteio é a soma, nos exercícios, do tamanho da lista vezes a taxa do exercício: conta exata, sem semente."""
    sorteio = Fraction(0)
    for a in np.unique(ex[visivel]):
        i = visivel & (ex == a)
        sorteio += Fraction(int((lista & i).sum()) * int((y & i).sum()), int(i.sum()))
    com = lista & visivel
    return Medida(acertos=int((com & y).sum()), em_alerta=int(com.sum()), sorteio=sorteio)


Medidas = Mapping[str, Mapping[str, Medida]]  # por país e por lista


def medias(m: Medidas) -> dict[str, Fraction]:
    """De cada variante, a média simples de "vezes o sorteio" nos dois países: o número que escolhe."""
    return {v: sum((m[p][v].vezes for p in ip.PAISES), Fraction(0)) / len(ip.PAISES) for v in VARIANTES}


def escolhe(m: Medidas) -> str:
    """A variante de maior média. No empate, a que muda menos coisas; depois, a ordem da ficha (a de `VARIANTES`)."""
    media = medias(m)
    return max(VARIANTES, key=lambda v: (media[v], -VARIANTES.index(v)))


def porta(m: Medidas, escolhida: str) -> dict[str, Any]:
    """A escolhida só segue se, em cada um dos dois países, acertar mais que a versão 1, mais que a regra boba e mais
    que o sorteio. Nenhuma outra entra no lugar dela."""
    out: dict[str, Any] = {}
    for p in ip.PAISES:
        dela = m[p][escolhida]
        out[p] = {
            "mais_que_a_versao_1": dela.acertos > m[p][VERSAO_1].acertos,
            "mais_que_a_regra_boba": dela.acertos > m[p][BOBA].acertos,
            "mais_que_o_sorteio": dela.acertos > dela.sorteio,
        }
    return {**out, "passa": all(all(out[p].values()) for p in ip.PAISES)}


# ----------------------------------------------------------------------------------------------------------------------
# A fórmula a congelar, se a escolhida passar pela porta


def formula(variante: str, paises: Mapping[str, pd.DataFrame]) -> dict[str, Any]:
    """O que basta para refazer a nota da variante: as mudanças dela, os itens, o mínimo do grupo e, sem a fila, o
    percentil 99 e o desvio-padrão de cada item em cada país."""
    mudancas = MUDANCAS[variante]
    itens = [*ip.INGREDIENTES, *([ALAVANCAGEM] if COM_ALAVANCAGEM in mudancas else [])]
    constantes = None
    if FILA not in mudancas:
        constantes = {
            p: {k: dict(zip(itens, map(float, v), strict=True)) for k, v in _constantes(_itens(t, mudancas)).items()}
            for p, t in paises.items()
        }
    return {"variante": variante, "mudancas": list(mudancas), "itens": itens, "minimo_do_grupo": MINIMO_DO_GRUPO,
            "constantes": constantes}  # fmt: skip


def nota_da_formula(t: pd.DataFrame, f: Mapping[str, Any], pais: str) -> np.ndarray:
    """A nota pela fórmula congelada, sem refazer o percentil 99 nem o desvio-padrão."""
    c = f["constantes"]
    das_colunas = None if c is None else {k: np.array([v[i] for i in f["itens"]]) for k, v in c[pais].items()}
    return _soma(_itens(t, f["mudancas"]), t.exercicio.to_numpy(), das_colunas)
