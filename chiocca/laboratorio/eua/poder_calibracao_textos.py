"""Os textos do bloco gerado da calibração do erro do desenho sequencial na seção 10 (PT e EN), com os campos que
`poder_calibracao.campos` preenche."""

from typing import Any

TEXTOS: dict[str, dict[str, Any]] = {
    "pt": {
        "titulo": "Calibração do erro do desenho sequencial: {rn} réplicas sem efeito com {i} reamostragens internas (cálculo por simulação; exploratório, não registrado)",
        "aviso": "Gerado por `python -m chiocca.laboratorio.eua.poder_calibracao --documentos` a partir de [`PODER-CALIBRACAO-v{v}.json`](laboratorio/resultados/PODER-CALIBRACAO-v{v}.json), a pedido de Roberto (07/12/2026): só plano, antes do pré-registro. Nenhum dado novo: só os exercícios de 2011 a 2024 ({ea} empresa-anos avaliadas pelo v1, {c} companhias, {p} positivas).",
        "como": "**Como foi simulado:** o desenho sequencial do bloco anterior (blocos de 5 exercícios seguidos de 2011 a 2024, a intermediária com os 3 primeiros, O'Brien-Fleming pelo gasto de Lan-DeMets, unilateral de 5%), agora com {i} reamostragens internas do bootstrap por companhia em cada análise de cada réplica, em {rn} réplicas sem efeito e {r} com efeito, com a semente {s}. As primeiras {pr} reamostragens de cada réplica refazem o erro do bloco anterior nas mesmas réplicas. No bloco anterior, com {ra} réplicas sem efeito e {pr} reamostragens, as taxas sem efeito foram {a0} no fixo de 5 exercícios e {a1} no O'Brien-Fleming.",
        "sem_efeito": "Sem efeito",
        "fixo_5": "fixo de 5 exercícios",
        "obf": "O'Brien-Fleming, total",
        "obf_inter": "O'Brien-Fleming, na intermediária",
        "media_z": "média de z na final",
        "desvio_z": "desvio de z na final",
        "com_100": "erro com as primeiras {pr} reamostragens",
        "com_1000": "erro com as {i} reamostragens",
        "monte_carlo": "**Erro de Monte Carlo:** com {rn} réplicas, uma taxa de 5% tem erro de {mc}, e o intervalo de 95% vai a cerca de {mc2} para cada lado; as taxas da tabela, sozinhas, não separam 4% de 5%. Por isso a regra do diagnóstico, escrita antes de rodar, usa as razões abaixo, que são mais precisas.",
        "razoes": "**As razões, na final:** o desvio das estimativas dentro de cada bloco sobre a média do erro com {i} reamostragens é {r0} sem efeito (intervalo de 95%: {l0} a {u0}) e {r1} com efeito ({l1} a {u1}); na intermediária, sem efeito, {ri}. Perto de 1, o erro está calibrado; abaixo de 1, o erro é maior que a variação real, e o teste fica conservador. Nas mesmas réplicas sem efeito, o erro com as primeiras {pr} reamostragens é, em média, {q} vezes o erro com {i}.",
        "diagnostico": {
            "teste": "**Diagnóstico: o conservadorismo vem do teste.** Com mais reamostragens, o erro do bootstrap continua maior que o desvio das estimativas, sem efeito e com efeito (as duas razões com o intervalo inteiro abaixo de 1): o teste é conservador por si, não pela simulação.",
            "nulo": "**Diagnóstico: o conservadorismo vem da simulação, pelo mecanismo do nulo.** Sem efeito, o erro do bootstrap fica acima do desvio das estimativas (a razão com o intervalo inteiro abaixo de 1); com efeito, não (a razão com 1 dentro do intervalo ou acima): o desfecho sorteado de novo dentro de cada exercício e decil varia menos que os dados com efeito. O erro não precisa de calibração.",
            "sem_conservadorismo": "**Diagnóstico: o conservadorismo vem da simulação.** Com mais reamostragens, a razão sem efeito tem 1 dentro do intervalo: o teste não é conservador, e as taxas do bloco anterior vieram do ruído da simulação (as poucas reamostragens ou o número de réplicas). O erro não precisa de calibração.",
            "anticonservador": "**Diagnóstico: o teste é anticonservador.** Com mais reamostragens, a razão sem efeito tem o intervalo inteiro acima de 1: o erro do bootstrap fica abaixo do desvio das estimativas. Antes do pré-registro, o teste precisa de outra calibração.",
        },
        "calibrado": "**O poder com o teste calibrado:** z dividido pelo desvio de z sem efeito ({e1} na intermediária e {e2} na final). Nas mesmas {r} réplicas com efeito, o poder fica em {pf} no fixo de 5 exercícios e em {po} no O'Brien-Fleming (parar na intermediária: {pi}), contra {f0} e {o0} sem calibrar. Sem efeito, as taxas calibradas são {t0} e {t1}, perto de 5% por construção: a calibração usa as mesmas réplicas sem efeito, o que a deixa otimista.",
        "sem_calibrar": "**O poder, sem calibração:** nas {r} réplicas com efeito, com {i} reamostragens, {f0} no fixo de 5 exercícios e {o0} no O'Brien-Fleming, contra {fa} e {oa} no bloco anterior, com {pr} reamostragens.",
        "ressalva": "**Ressalvas:** o nulo por sorteio dentro de exercício × decil é o do bloco anterior; o intervalo das razões usa a aproximação normal do desvio; de 2011 a 2024 cabem só {b} blocos de 5 exercícios, que se sobrepõem. Nada aqui é pré-registro; a escolha do desenho e das secundárias é de Roberto, até 26/02/2027.",
    },
    "en": {
        "titulo": "Calibration of the error of the sequential design: {rn} replicates without an effect with {i} internal resamples (simulation; exploratory, not registered)",
        "aviso": "Generated by `python -m chiocca.laboratorio.eua.poder_calibracao --documentos` from [`PODER-CALIBRACAO-v{v}.json`](../laboratorio/resultados/PODER-CALIBRACAO-v{v}.json), at Roberto's request (2026-12-07): a plan only, before the pre-registration. No new data: only fiscal years 2011 to 2024 ({ea} company-years evaluated by v1, {c} companies, {p} positives).",
        "como": "**How it was simulated:** the sequential design of the previous block (blocks of 5 consecutive fiscal years from 2011 to 2024, the interim with the first 3, O'Brien-Fleming from the Lan-DeMets spending, one-sided 5%), now with {i} internal resamples of the bootstrap by company in each analysis of each replicate, in {rn} replicates without an effect and {r} with an effect, with seed {s}. The first {pr} resamples of each replicate redo the error of the previous block on the same replicates. In the previous block, with {ra} replicates without an effect and {pr} resamples, the rates without an effect were {a0} in the fixed 5-fiscal-year design and {a1} in O'Brien-Fleming.",
        "sem_efeito": "No effect",
        "fixo_5": "fixed, 5 fiscal years",
        "obf": "O'Brien-Fleming, total",
        "obf_inter": "O'Brien-Fleming, at the interim",
        "media_z": "mean of z at the final",
        "desvio_z": "standard deviation of z at the final",
        "com_100": "error with the first {pr} resamples",
        "com_1000": "error with the {i} resamples",
        "monte_carlo": "**Monte Carlo error:** with {rn} replicates, a 5% rate has an error of {mc}, and the 95% interval reaches about {mc2} on each side; the rates in the table alone do not separate 4% from 5%. That is why the diagnosis rule, written before running, uses the ratios below, which are more precise.",
        "razoes": "**The ratios, at the final:** the standard deviation of the estimates within each block over the mean error with {i} resamples is {r0} without an effect (95% interval: {l0} to {u0}) and {r1} with an effect ({l1} to {u1}); at the interim, without an effect, {ri}. Near 1, the error is calibrated; below 1, the error is larger than the real variation, and the test becomes conservative. On the same replicates without an effect, the error with the first {pr} resamples is, on average, {q} times the error with {i}.",
        "diagnostico": {
            "teste": "**Diagnosis: the conservatism comes from the test.** With more resamples, the bootstrap error is still larger than the standard deviation of the estimates, without and with an effect (both ratios with the whole interval below 1): the test is conservative in itself, not because of the simulation.",
            "nulo": "**Diagnosis: the conservatism comes from the simulation, through the null mechanism.** Without an effect, the bootstrap error is above the standard deviation of the estimates (the ratio with the whole interval below 1); with an effect, it is not (the ratio with 1 inside the interval or above): the outcome redrawn within each fiscal year and decile varies less than the data with an effect. The error needs no calibration.",
            "sem_conservadorismo": "**Diagnosis: the conservatism comes from the simulation.** With more resamples, the ratio without an effect has 1 inside its interval: the test is not conservative, and the rates of the previous block came from simulation noise (the few resamples or the number of replicates). The error needs no calibration.",
            "anticonservador": "**Diagnosis: the test is anti-conservative.** With more resamples, the ratio without an effect has its whole interval above 1: the bootstrap error is below the standard deviation of the estimates. Before the pre-registration, the test needs another calibration.",
        },
        "calibrado": "**Power with the calibrated test:** z divided by the standard deviation of z without an effect ({e1} at the interim and {e2} at the final). On the same {r} replicates with an effect, the power is {pf} in the fixed 5-fiscal-year design and {po} in O'Brien-Fleming (stopping at the interim: {pi}), against {f0} and {o0} uncalibrated. Without an effect, the calibrated rates are {t0} and {t1}, near 5% by construction: the calibration uses the same replicates without an effect, which makes it optimistic.",
        "sem_calibrar": "**Power, with no calibration:** on the {r} replicates with an effect, with {i} resamples, {f0} in the fixed 5-fiscal-year design and {o0} in O'Brien-Fleming, against {fa} and {oa} in the previous block, with {pr} resamples.",
        "ressalva": "**Caveats:** the null by redrawing within fiscal year × decile is that of the previous block; the interval of the ratios uses the normal approximation of the standard deviation; from 2011 to 2024 there are only {b} blocks of 5 fiscal years, which overlap. Nothing here is a pre-registration; the choice of design and of the secondary questions is Roberto's, by 2027-02-26.",
    },
}
