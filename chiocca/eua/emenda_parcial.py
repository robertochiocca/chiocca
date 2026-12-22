"""A emenda parcial (achado EUA-19; decisão de Roberto de 13/12/2026): uma contagem descritiva, sem o desfecho.

A regra (iii) do estudo registrado fica como está: a versão usada é a última entrega até o corte entre o 10-K original e
os 10-K/A com pelo menos um valor de uma tag do mapa na data de referência, e os valores de t e de t-1 vêm só dela.
Este módulo só mede o caso, chamando as funções congeladas sem mudar nenhuma linha (`estudo.versoes`,
`estudo.empresa_anos`, `estudo.motores` e `mapa.contas`): entre as empresa-anos cuja versão usada é uma 10-K/A, quantas
não têm alguma conta do mapa que o 10-K original entregue até o corte tinha na data de referência, conta por conta, e
quantas mudariam de situação nas exclusões (4) (sem receita) e (5) (não financeira sem nenhum sinal calculável, nem do
v1 nem do v2) se a versão fosse o 10-K original, e quantas são avaliáveis pelo v1 por uma versão e não pela outra (a
amostra das três perguntas da confirmação é a das avaliadas pelo v1; decisão de Roberto de 14/12/2026). Essa última
mudança pode não estar na (4) nem na (5): a empresa-ano avaliada pelo v1 por uma versão pode ser avaliada só pelo v2
(pelo Benford) pela outra.

A versão original é a que a regra (iii) escolheria sem as 10-K/A daquela empresa-ano: o último 10-K entregue até o
corte; sem nenhum, a empresa-ano ficaria sem versão pública (exclusão (1)), e nenhuma conta conta como faltando. A
situação de cada versão sai das colunas que as funções congeladas devolvem: as exclusões (1) a (4) do
`estudo.empresa_anos`; a avaliação do v1, algum dos três sinais do v1 calculável (`SINAIS_DO_V1`), que é a regra do
motor (o alerta de cada sinal só existe com o sinal, `sinais_amostra.alertas`); a do v2, isso ou o Benford, que no
universo inteiro existe quando a empresa-ano é elegível (com a faixa de números do `estudo.motores`): o Benford
padronizado depende das outras empresas do exercício, e com milhares delas cada faixa tem desvio-padrão, o que a
contagem do estudo registrado confere contra a tabela gravada (`chiocca.eua.contagem_eua_19`). Sem nenhum número do
Benford, o `estudo.motores` congelado não roda (a seleção das contas por uma lista vazia escolhe colunas), e nenhuma
empresa-ano é elegível.

Só agregados saem daqui (`resumo`), mascarados pela função de contagem dada: nenhuma lista nem ordem de companhias.
Alerta, não acusação.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from chiocca.eua import estudo, mapa

EMENDA = "10-K/A"
ORIGINAL = "10-K"
CONTAS = tuple(sorted(mapa.contas({}, None)[0]))
EXCLUSAO_4 = estudo.FORA_SEM_RECEITA
EXCLUSAO_5 = "nao_financeira_sem_sinal_calculavel"
AVALIADA_V1 = "avaliada_v1"
SINAIS_DO_V1 = ("mscore", "dpo", "juro")
SO_V2 = "avaliada_so_pelo_v2"
CHAVE = ["cd_cvm", "dt_refer"]
COLUNAS = [*CHAVE, "exercicio", "versao_usada", "versao_original", "situacao_usada", "situacao_original",
           "original_no_corte", "faltam"]  # fmt: skip


def so(e: estudo.Entregas, manter: pd.Series) -> estudo.Entregas:
    """As entregas de `e` marcadas em `manter` (alinhada a `e.sub`), com os valores, as datas de t-1 e os números do
    Benford só delas; cada uma fica com os mesmos números, porque tudo é guardado por entrega."""
    sub = e.sub[manter.to_numpy(bool)].reset_index(drop=True)
    a = set(sub.adsh)
    return estudo.Entregas(
        sub=sub,
        valores={k: v for k, v in e.valores.items() if k in a},
        anterior={k: v for k, v in e.anterior.items() if k in a},
        benford=e.benford[e.benford.adsh.isin(a)].reset_index(drop=True),
    )


def situacao(e: estudo.Entregas, taxa: Path = estudo.TAXA) -> pd.DataFrame:
    """Uma linha por empresa-ano de `e`: a versão, o formulário, a situação (as exclusões (1) a (5), avaliada pelo v1 ou
    só pelo v2) e as contas de t da versão (`None` sem versão)."""
    ea = estudo.empresa_anos(e, taxa)
    m = ea.s
    if m.empty:
        return pd.DataFrame(columns=[*CHAVE, "exercicio", "versao", "form", "situacao", "contas_t"])
    nf = (m.amostra == estudo.AMOSTRA_NF).to_numpy(bool)
    v1 = m[list(SINAIS_DO_V1)].notna().any(axis=1).to_numpy(bool)
    benford = np.zeros(len(m), dtype=bool)
    if not ea.contas.empty:
        b, _ = estudo.motores(ea)
        benford = b.faixa_benford.notna().to_numpy(bool)
    situacoes = [
        str(a) if not n else AVALIADA_V1 if x1 else SO_V2 if x2 else EXCLUSAO_5
        for a, n, x1, x2 in zip(m.amostra, nf, v1, benford, strict=True)
    ]
    contas_t = [ea.detalhe.get((str(c), str(d)), {}).get("contas_t") for c, d in zip(m.cd_cvm, m.dt_refer, strict=True)]
    return pd.DataFrame(
        {
            "cd_cvm": m.cd_cvm.astype(str).to_numpy(),
            "dt_refer": m.dt_refer.astype(str).to_numpy(),
            "exercicio": m.exercicio.astype(int).to_numpy(),
            "versao": m.versao.to_numpy(),
            "form": m.form.to_numpy(),
            "situacao": situacoes,
            "contas_t": contas_t,
        }
    )


def faltam(original: dict[str, float | None] | None, usada: dict[str, float | None] | None) -> tuple[str, ...]:
    """As contas do mapa que a versão original tem na data de referência e a usada não tem."""
    if not original:
        return ()
    return tuple(k for k in CONTAS if original.get(k) is not None and (usada or {}).get(k) is None)


def compara(e: estudo.Entregas, taxa: Path = estudo.TAXA, exercicios: Iterable[int] | None = None) -> pd.DataFrame:
    """As empresa-anos (dos exercícios pedidos) cuja versão usada pela regra (iii) é uma 10-K/A, com as duas versões
    (as entregas, que nunca saem do processo), a situação pela usada e pela original, se a original estava entregue até
    o corte e as contas que faltam na usada."""
    v = estudo.versoes(e)
    if v.empty:
        return pd.DataFrame(columns=COLUNAS)
    if exercicios is not None:
        v = v[v.exercicio.astype(int).isin(list(exercicios))]
    alvo = v[v.form == EMENDA]
    chaves = set(zip(alvo.cik.astype(str), alvo.periodo.astype(str), strict=True))
    if not chaves:
        return pd.DataFrame(columns=COLUNAS)
    nas_chaves = pd.Series(
        [(c, p) in chaves for c, p in zip(e.sub.cik.astype(str), e.sub.period.astype(str), strict=True)],
        index=e.sub.index,
    )
    usada = situacao(so(e, nas_chaves), taxa).set_index(CHAVE)
    original = situacao(so(e, nas_chaves & (e.sub.form == ORIGINAL)), taxa).set_index(CHAVE)
    chaves_alvo = list(zip(alvo.cd_cvm.astype(str), alvo.dt_refer.astype(str), strict=True))
    if usada.loc[chaves_alvo, "form"].ne(EMENDA).any():
        raise SystemExit("emenda parcial: a versão usada no subconjunto não é a mesma do universo")
    linhas = []
    for k in chaves_alvo:
        u, o = usada.loc[k], original.loc[k]
        no_corte = o["situacao"] != estudo.FORA_SEM_VERSAO
        linhas.append(
            {
                "cd_cvm": k[0],
                "dt_refer": k[1],
                "exercicio": int(u["exercicio"]),
                "versao_usada": u["versao"],
                "versao_original": o["versao"] if no_corte else None,
                "situacao_usada": u["situacao"],
                "situacao_original": o["situacao"],
                "original_no_corte": bool(no_corte),
                "faltam": faltam(o["contas_t"] if no_corte else None, u["contas_t"]),
            }
        )
    return pd.DataFrame(linhas, columns=COLUNAS)


def _agrega(g: pd.DataFrame, conta: Callable[[int], int | str]) -> dict[str, Any]:
    def n(x: Any) -> int | str:
        return conta(int(x))

    u4, o4 = g.situacao_usada == EXCLUSAO_4, g.situacao_original == EXCLUSAO_4
    u5, o5 = g.situacao_usada == EXCLUSAO_5, g.situacao_original == EXCLUSAO_5
    u1, o1 = g.situacao_usada == AVALIADA_V1, g.situacao_original == AVALIADA_V1
    com_falta = g.faltam.map(bool) if len(g) else pd.Series(dtype=bool)
    return {
        "versao_usada_e_emenda": n(len(g)),
        "original_depois_do_corte": n((~g.original_no_corte.astype(bool)).sum()),
        "sem_conta_do_original": n(com_falta.sum()),
        "por_conta": {k: n(sum(k in f for f in g.faltam)) for k in CONTAS},
        "exclusao_4": {"sairia": n((u4 & ~o4).sum()), "entraria": n((~u4 & o4).sum())},
        "exclusao_5": {"sairia": n((u5 & ~o5).sum()), "entraria": n((~u5 & o5).sum())},
        "muda_4_ou_5": n(((u4 != o4) | (u5 != o5)).sum()),
        "avaliada_v1": {"sairia": n((u1 & ~o1).sum()), "entraria": n((~u1 & o1).sum())},
        "muda_v1": n((u1 != o1).sum()),
        "muda_v1_fora_da_4_e_da_5": n(((u1 != o1) & (u4 == o4) & (u5 == o5)).sum()),
        "muda_4_5_ou_v1": n(((u4 != o4) | (u5 != o5) | (u1 != o1)).sum()),
    }


def resumo(c: pd.DataFrame, exercicios: Iterable[int], conta: Callable[[int], int | str]) -> dict[str, Any]:
    """As contagens por exercício e no total dos exercícios, cada uma passada pela função de contagem dada (a máscara
    de "menos de 5", ou `int` para as contagens sem máscara, que não saem do processo). "sairia" e "entraria" são pela
    versão original: "sairia" está na exclusão pela versão usada e não pela original; "entraria", o contrário. Na
    avaliação do v1 (`avaliada_v1`), "sairia" é avaliada pelo v1 pela versão usada e não pela original, e "entraria",
    o contrário; `muda_v1_fora_da_4_e_da_5` são as que mudam na avaliação do v1 sem mudar na (4) nem na (5), e
    `muda_4_5_ou_v1`, as que mudam em alguma das três."""
    anos = [int(a) for a in exercicios]
    ex = c.exercicio.astype(int) if len(c) else pd.Series(dtype=int)
    return {
        "por_exercicio": {str(a): _agrega(c[(ex == a).to_numpy(bool)], conta) for a in anos},
        "total": _agrega(c[ex.isin(anos).to_numpy(bool)], conta),
    }
