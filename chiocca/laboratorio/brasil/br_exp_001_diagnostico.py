"""BR-EXP-001: o diagnóstico do controle negativo que falhou em 15/12/2026 (o salto do DPO na margem), sem medir nada.

A segunda execução do BR-EXP-001 (commit `63b88b0`, 15/12/2026) parou no controle negativo do salto do DPO na margem:
valores e alertas mudaram em cada tamanho. Este diagnóstico, rodado no mesmo dia sobre o mesmo commit, refaz a execução
limpa e a injeção da margem como o módulo do experimento e conta, sem identificar companhia, as empresa-anos em que o
salto do DPO muda mais que a tolerância e quantas delas têm a margem mediana m acima de 1 e o custo das vendas trocando
de sinal (|custo| + (G − X) < 0, com G = X ÷ m). Não mede sensibilidade nenhuma.

Por decisão de Roberto de 15/12/2026, o script e o log da execução parada ficam no repositório: o script aqui, e o log
e a saída do diagnóstico, que só têm contagens, em `docs/laboratorio/brasil/resultados/` (`LOG` e `SAIDA`). Depois da
emenda 3 à ficha (as empresa-anos com m ≥ 1 ficam fora da margem), a elegibilidade do módulo muda, e rodar este script
de novo dá outras contagens; as de 15/12/2026 são as gravadas em `SAIDA` (a saída do comando como saiu, com a última
linha `EXIT 0` gravada pelo ambiente).

A base só é lida pela reserva do Brasil (`reserva_br`, com o lacre do produto), como no experimento.

Uso: python -m chiocca.laboratorio.brasil.br_exp_001_diagnostico
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

import numpy as np

from chiocca.laboratorio import ficha_br, saida

LOG = ficha_br.RESULTADOS / "BR-EXP-001-v1-execucao-parada-2026-12-15.log"
LOG_DAS_ENTRADAS = ficha_br.RESULTADOS / "BR-EXP-001-v1-execucao-parada-nas-entradas-2026-12-15.log"
SAIDA = ficha_br.RESULTADOS / "BR-EXP-001-v1-diagnostico-2026-12-15.log"  # a saída do comando, com a linha do EXIT


def custo_troca_de_sinal(custo: float, ativo_anterior: float, tamanho: float, m: float) -> bool:
    """Se a receita fictícia G = X ÷ m com o custo dela (G − X) faz o custo das vendas trocar de sinal: com m > 1, G − X
    é negativo e, maior que o custo em valor absoluto, passa dele (|custo| + (G − X) < 0)."""
    x = tamanho * ativo_anterior
    return bool(abs(custo) + (x / m - x) < 0)


def _conta(contas: Mapping[str, float | None], conta: str) -> float:
    """Uma conta que a elegibilidade da margem garante (o custo das vendas em t e o ativo total em t−1)."""
    v = contas.get(conta)
    if v is None:
        raise SystemExit(f"diagnóstico: {conta} ausente numa elegível da margem")
    return float(v)


def contagens(
    limpo: np.ndarray,
    novos: np.ndarray,
    muda: np.ndarray,
    m: np.ndarray,
    troca: np.ndarray,
) -> dict[str, Any]:
    """As contagens de um tamanho: os valores que mudam (`muda`), quantos deles têm m > 1 e o custo trocando de sinal
    (`troca`), quantas elegíveis trocam de sinal no total e o tamanho das mudanças, em dias."""
    d = np.abs(np.asarray(novos, dtype=float) - np.asarray(limpo, dtype=float))
    muda, troca, m = np.asarray(muda, dtype=bool), np.asarray(troca, dtype=bool), np.asarray(m, dtype=float)
    finita = np.where(np.isfinite(d), d, 0.0)
    return {
        "valores_que_mudam": int(muda.sum()),
        "dos_que_mudam_com_m_acima_de_1": int((muda & (m > 1)).sum()),
        "dos_que_mudam_com_o_custo_trocando_de_sinal": int((muda & troca).sum()),
        "com_o_custo_trocando_de_sinal_no_total": int(troca.sum()),
        "maior_mudanca_dias": float(np.nanmax(np.where(muda, d, np.nan))) if muda.any() else 0.0,
        "menor_mudanca_dias": float(np.nanmin(np.where(muda, d, np.nan))) if muda.any() else 0.0,
        "maior_mudanca_entre_os_que_nao_trocam_de_sinal": float(np.max(np.where(~troca, finita, 0.0), initial=0.0)),
    }


def diagnostico(tamanhos: Sequence[float] | None = None) -> Mapping[str, Any]:
    """Refaz a execução limpa e a injeção da margem, como o módulo do experimento, e devolve as contagens."""
    from chiocca import sinais_amostra
    from chiocca.laboratorio import reserva_br
    from chiocca.laboratorio.brasil import br_exp_001 as x

    meta = reserva_br.le_empresa_ano()
    s, eas_todas = x.execucao_limpa(meta, reserva_br.le_contas)
    s, _ = sinais_amostra.alertas(s)
    universo = np.flatnonzero(s.avaliada.to_numpy(bool))
    u = s.iloc[universo].reset_index(drop=True)
    eas = [e for e in (eas_todas[k] for k in universo) if e is not None]
    if len(eas) != len(universo):
        raise SystemExit("diagnóstico: uma empresa-ano avaliada sem as contas; nada é contado")
    cd, ex = u.cd_cvm.to_numpy(str), u.exercicio.to_numpy(int)
    idx = np.arange(len(eas))
    m = x.margens_medianas(cd, ex, x._serie(eas, idx, "lucro_liquido"), x._serie(eas, idx, "receita_liquida"))
    i = np.array([k for k, e in enumerate(eas) if x.motivo("margem", e.t, e.t1, m[k]) is None], dtype=int)
    limpo = np.array([x.valores(eas[k].t, eas[k].t1, eas[k].taxa_cdi)["dpo"] for k in i])
    out: dict[str, Any] = {"elegiveis_da_margem": int(len(i)), "com_m_acima_de_1": int((m[i] > 1).sum())}
    for p in tamanhos or x.TAMANHOS:
        novos = x.injetadas(eas, "margem", i, p, m)["dpo"]
        muda = ~x._iguais(x.dpo_da_margem(novos, limpo), limpo)
        troca = np.asarray([custo_troca_de_sinal(_conta(eas[j].t, "custo_vendas"), _conta(eas[j].t1, "ativo_total"),
                                                  p, m[j]) for j in i], dtype=bool)  # fmt: skip
        out[f"{p:.0%}"] = contagens(limpo, novos, muda, m[i], troca)
    return out


def main() -> int:
    print(saida.mostra(diagnostico()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
