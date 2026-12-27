"""Estado do Chiocca (decisões de Roberto de 24/12/2026): os números da página, o selo de cada regra e as datas.

Os números saem dos JSON versionados, os mesmos da proposta (`docs/estado-do-chiocca-proposta.md`, seção a):
`docs/invariante_numeros.json`, `docs/auditoria/reproducao_estudo_1.json`, `docs/resultados_numeros.json` (pela
ficha do motor, `chiocca.v2.ficha_do_motor`) e `docs/estudo_2_lista_lacrada.json`. Desde 25/12/2026 (decisão de
Roberto), também o teste exploratório BR-EXP-002 (`docs/laboratorio/brasil/resultados/BR-EXP-002-v1.json`), a
simulação do estudo 2 (`docs/republicacoes_numeros.json`) e as candidatas a sinal novo do BR-EXP-003
(`docs/laboratorio/brasil/resultados/BR-EXP-003-v2.json`). Desde 26/12/2026 (decisão de Roberto), também as candidatas
do BR-EXP-006 e do BR-EXP-007, da mesma pasta. As datas e a contagem que não estavam em JSON ficam em
`docs/estado_do_chiocca_datas.json`, com o documento, a seção e o trecho literal de cada uma; o teste
`tests/test_v2_estado.py` confere cada trecho no documento.

O selo de cada regra do estudo 1 segue a política de sinais, seção 4: as três regras das não financeiras estão na
avaliação secundária do estudo 2 ("em teste"); a regra das financeiras não está em nenhum teste pré-registrado com
critério ("exploratório") e não gera alerta. Os 534 JSON das investigações não mudam (decisão 5): o selo fica nesta
rota e no arquivo próprio da demonstração (`demo/estado-do-chiocca.json`).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from chiocca.base import RAIZ

DOCS = RAIZ / "docs"
DATAS = DOCS / "estado_do_chiocca_datas.json"
INVARIANTE = DOCS / "invariante_numeros.json"
REPRODUCAO = DOCS / "auditoria" / "reproducao_estudo_1.json"
RESULTADOS = DOCS / "resultados_numeros.json"
LISTA_LACRADA = DOCS / "estudo_2_lista_lacrada.json"
BR_EXP_002 = DOCS / "laboratorio" / "brasil" / "resultados" / "BR-EXP-002-v1.json"
BR_EXP_003 = DOCS / "laboratorio" / "brasil" / "resultados" / "BR-EXP-003-v2.json"
BR_EXP_006 = DOCS / "laboratorio" / "brasil" / "resultados" / "BR-EXP-006-v2.json"
BR_EXP_007 = DOCS / "laboratorio" / "brasil" / "resultados" / "BR-EXP-007-v2.json"
REPUBLICACOES = DOCS / "republicacoes_numeros.json"
# A linha da simulação do estudo 2 que a página cita: a taxa refeita de todas as republicações, o dobro nas empresas em
# alerta e a regra boba sem efeito próprio (a mesma do item 1 da emenda 7). Ao lado, a mesma linha com a regra boba
# também ligada às republicações, com o mesmo tamanho (decisão de Roberto de 25/12/2026).
LINHA_DA_SIMULACAO = {"taxa": "todas", "razao": 2.0, "regra_boba": "sem_efeito_proprio"}
COM_A_REGRA_BOBA_LIGADA = {**LINHA_DA_SIMULACAO, "regra_boba": "com_o_mesmo_efeito_do_motor"}
RIVAIS_DO_BR_EXP_003 = {"regra_boba", "historico"}  # as outras regras dele são as candidatas
POR_EXTENSO = {2: {"pt": "dois", "en": "two"}, 3: {"pt": "três", "en": "three"}}  # testes e candidatas

# A política de sinais, seção 4: o selo de cada grupo do estudo 1. "testado" fica para depois da avaliação secundária
# do estudo 2, se as duas conclusões saírem juntas (decisão 3); em outro resultado, o v1 fica sem selo (decisão 4).
SELO_POR_GRUPO = {"nao_financeira": "em_teste", "financeira": "exploratorio"}
SELOS = ("em_teste", "exploratorio", "testado")
SELOS_QUE_GERAM_ALERTA = ("em_teste", "testado")

DOCUMENTOS = {
    "pt": {"pagina": "docs/estado-do-chiocca-proposta.md", "politica": "docs/politica-de-sinais.md",
           "pre_registro_estudo_2": "docs/pre-registro-estudo-2.md", "datas": "docs/estado_do_chiocca_datas.json"},
    "en": {"pagina": "docs/en/state-of-chiocca-proposal.md", "politica": "docs/en/signal-policy.md",
           "pre_registro_estudo_2": "docs/en/study-2-preregistration.md", "datas": "docs/estado_do_chiocca_datas.json"},
}  # fmt: skip

FONTES = {
    "invariante": "docs/invariante_numeros.json (exercicios.*.empresa_anos_iguais e empresa_anos_estudo)",
    "reproducao_do_estudo_1": "docs/auditoria/reproducao_estudo_1.json (emenda.resultado)",
    "estudo_1": "docs/resultados_numeros.json, pela ficha do motor (chiocca.v2.ficha_do_motor)",
    "estudo_1.regra_boba.percentil_superior": "chiocca/sinais_amostra.py (PERCENTIL)",
    "estudo_2.exercicios": "docs/estudo_2_lista_lacrada.json (exercicios)",
    "estudo_2.lista_lacrada_em": "docs/estudo_2_lista_lacrada.json (calculada_em)",
    "estudo_2.republicacoes_vistas_antes_do_lacre": "docs/estado_do_chiocca_datas.json",
    "estudo_2.simulacao": "docs/republicacoes_numeros.json (poder.simulacao.resultados: taxa todas, razao 2,0, "
    "regra_boba sem_efeito_proprio e com_o_mesmo_efeito_do_motor)",
    "teste_exploratorio": "docs/laboratorio/brasil/resultados/BR-EXP-002-v1.json (execucao.fim, "
    "universo.empresa_anos e exercicios)",
    "candidatas_a_sinal_novo": "docs/laboratorio/brasil/resultados/BR-EXP-003-v2.json (execucao.fim, "
    "escolha.medidas.celulas e medida.exercicios)",
    "candidatas_medidas_depois": "docs/laboratorio/brasil/resultados/BR-EXP-006-v2.json (candidatas) e "
    "BR-EXP-007-v2.json (leitura e medida): execucao.fim, medida.exercicios e medida.medidas.celulas",
    "datas": "docs/estado_do_chiocca_datas.json",
}


def _json(caminho: Path) -> Any:
    return json.loads(caminho.read_text(encoding="utf-8"))


def selo_da_regra(sinal: str) -> str | None:
    """O selo de uma regra do estudo 1 pelo nome do sinal; None para o que não tem regra (componentes do M-score,
    lucro sem caixa, contexto)."""
    from chiocca.v2.investigacao import REGRAS_DO_ESTUDO_1

    grupos = {s: g for s, g in REGRAS_DO_ESTUDO_1}
    return SELO_POR_GRUPO[grupos[sinal]] if sinal in grupos else None


def gera_alerta(sinal: str) -> bool:
    """Se a regra do sinal pode gerar alerta no produto: só as que estão num teste pré-registrado com critério."""
    return selo_da_regra(sinal) in SELOS_QUE_GERAM_ALERTA


def regras() -> list[dict[str, Any]]:
    """As quatro regras do estudo 1 com o selo e se geram alerta (os mesmos rótulos e textos da investigação)."""
    from chiocca.v2.investigacao import regras_do_estudo_1

    return [r | {"selo": selo, "gera_alerta": selo in SELOS_QUE_GERAM_ALERTA}
            for r in regras_do_estudo_1() for selo in [SELO_POR_GRUPO[r["grupo"]]]]  # fmt: skip


def datas(caminho: Path = DATAS) -> list[dict[str, Any]]:
    """As datas da página, com o documento, a seção e o trecho de cada uma, nas duas línguas."""
    lista: list[dict[str, Any]] = _json(caminho)["datas"]
    return lista


def vistas_antes_do_lacre() -> dict[str, Any]:
    """Quantas republicações de 2024 foram vistas em documentos públicos antes do lacre (emenda 7, item 3(a)), com o
    número por extenso nas duas línguas."""
    vistas = _json(DATAS)["republicacoes_vistas_antes_do_lacre"]
    return {"quantas": vistas["quantas"], "por_extenso": {lang: vistas[lang]["por_extenso"] for lang in ("pt", "en")}}


def simulacao_do_estudo_2() -> dict[str, float]:
    """A chance de as duas conclusões do teste saírem juntas, nas duas linhas da simulação que a página cita: com a
    regra boba sem ligação própria com as republicações e com uma ligação do mesmo tamanho da do motor."""
    resultados = _json(REPUBLICACOES)["poder"]["simulacao"]["resultados"]
    juntas = []
    for linha in (LINHA_DA_SIMULACAO, COM_A_REGRA_BOBA_LIGADA):
        achadas = [r for r in resultados if all(r[k] == v for k, v in linha.items())]
        if len(achadas) != 1:
            raise SystemExit("a simulação do estudo 2 não tem uma linha só para a da página")
        juntas.append(achadas[0]["as_duas_juntas"])
    return {"razao_das_taxas": float(str(LINHA_DA_SIMULACAO["razao"])), "as_duas_conclusoes_juntas": juntas[0],
            "com_a_regra_boba_tambem_ligada": juntas[1]}  # fmt: skip


def teste_exploratorio() -> dict[str, Any]:
    """Os números do BR-EXP-002 que a página cita; ela só diz "não apareceu ligação" se essa foi a leitura dele."""
    r = _json(BR_EXP_002)
    if r["leitura"]["principal"] != "nao_ligado":
        raise SystemExit("a leitura do BR-EXP-002 não é a que a página diz")
    return {"data": r["execucao"]["fim"][:10], "empresa_anos": r["universo"]["empresa_anos"],
            "primeiro_exercicio": r["exercicios"][0], "ultimo_exercicio": r["exercicios"][-1]}  # fmt: skip


def candidatas_a_sinal_novo() -> dict[str, Any]:
    """Os números do BR-EXP-003 que a página cita. Ela só diz que a melhor das candidatas não passou e acertou menos que
    o sorteio se foi isso que saiu: a leitura "nenhuma" e, com a contagem mascarada como "menos de 5", um sorteio que
    acertaria mais de 4."""
    r = _json(BR_EXP_003)
    escolhida = r["escolha"]["escolhida"]
    candidatas = {c["regra"] for c in r["escolha"]["medidas"]["celulas"]} - RIVAIS_DO_BR_EXP_003
    [celula] = [c for c in r["medida"]["medidas"]["celulas"] if (c["regra"], c["desfecho"]) == (escolhida, "queda")]
    acertou = 4 if celula["eventos_em_alerta"] == "menos de 5" else celula["eventos_em_alerta"]
    if r["leitura"] != "nenhuma" or acertou >= celula["em_alerta"] * celula["taxa_de_base"]:
        raise SystemExit("o resultado do BR-EXP-003 não é a que a página diz")
    a, b = r["medida"]["exercicios"]
    return {"data": r["execucao"]["fim"][:10], "quantas": len(candidatas), "por_extenso": POR_EXTENSO[len(candidatas)],
            "primeiro_exercicio": a, "ultimo_exercicio": b}  # fmt: skip


def candidatas_medidas_depois() -> dict[str, Any]:
    """Os números dos outros dois testes de candidatas (BR-EXP-006 e BR-EXP-007) que a página cita. Ela só diz que as
    candidatas não passaram e acertaram mais que o sorteio se foi isso que saiu em cada uma: a leitura "nenhuma" e, no
    mesmo dia e nos mesmos exercícios, mais acertos do que um sorteio com a mesma quantidade de alertas teria."""
    r6, r7 = _json(BR_EXP_006), _json(BR_EXP_007)
    medidas = [(c["leitura"], c["medida"], c["candidata"]) for c in r6["candidatas"].values()]
    medidas.append((r7["leitura"], r7["medida"], r7["escolha"]["escolhida"]))
    certas = []
    for leitura, medida, regra in medidas:
        [celula] = [c for c in medida["medidas"]["celulas"] if c["regra"] == regra]
        acertou = 0 if celula["eventos_em_alerta"] == "menos de 5" else celula["eventos_em_alerta"]
        certas.append(leitura == "nenhuma" and acertou > celula["em_alerta"] * celula["taxa_de_base"])
    dias = {r["execucao"]["fim"][:10] for r in (r6, r7)}
    exercicios = {tuple(medida["exercicios"]) for _, medida, _ in medidas}
    if not all(certas) or len(dias) != 1 or len(exercicios) != 1:
        raise SystemExit("os resultados do BR-EXP-006 e do BR-EXP-007 não são os que a página diz")
    [(a, b)] = exercicios
    return {"data": dias.pop(), "testes": 2, "testes_por_extenso": POR_EXTENSO[2], "quantas": len(medidas),
            "por_extenso": POR_EXTENSO[len(medidas)], "primeiro_exercicio": a, "ultimo_exercicio": b}  # fmt: skip


def numeros() -> dict[str, Any]:
    """Os números da página Estado do Chiocca, todos lidos dos JSON versionados e das constantes que os testes já
    conferem contra os pré-registros."""
    from chiocca.sinais_amostra import PERCENTIL
    from chiocca.v2 import ficha_do_motor

    inv = _json(INVARIANTE)["exercicios"]
    rep = _json(REPRODUCAO)["emenda"]["resultado"]
    res = _json(RESULTADOS)
    ficha = ficha_do_motor.numeros()
    por_id = {d["id"]: d["data"] for d in datas()}
    anos = sorted(int(a) for a in res["taxa"]["nf"])
    # Os exercícios do estudo 2 saem do registro da lista lacrada, não da constante da abertura, que só o script do
    # estudo usa (tests/test_v2_estudo2_script.py).
    lacrada = _json(LISTA_LACRADA)
    return {
        "invariante": {"data": por_id["invariante"],
                       "empresa_anos_iguais": sum(v["empresa_anos_iguais"] for v in inv.values()),
                       "empresa_anos": sum(v["empresa_anos_estudo"] for v in inv.values())},
        "reproducao_do_estudo_1": {"data": rep["inicio_utc"][:10], "comparados": rep["comparacao"]["comparadas"],
                                   "iguais": rep["comparacao"]["iguais"]},
        "estudo_1": {
            "primeiro_exercicio": anos[0], "ultimo_exercicio": anos[-1],
            "acertados": ficha["acerto"]["acertados"], "acertaveis": ficha["acerto"]["acertaveis"],
            "esperado_ao_acaso": ficha["acaso"]["esperado_sem_independencia"],
            "p_ao_acaso": ficha["acaso"]["p_sem_independencia"],
            "taxa_de_alerta_nao_financeiras": ficha["taxa_de_alerta"]["nao_financeiras"],
            "alarmes_por_acerto_nf": ficha["alarmes_por_acerto_nf"]["periodo_inteiro"],
            "regra_boba": {"percentil_superior": round(1 - PERCENTIL, 10),
                           "acertados": ficha["acerto"]["acertados_boba"],
                           "alarmes_por_acerto": res["alarmes"]["nf_boba"]["inteiro"]["alarmes_por_acerto"]},
        },
        "estudo_2": {"exercicios": list(lacrada["exercicios"]),
                     "ano_das_demonstracoes_seguintes": lacrada["exercicios"][-1] + 1,
                     "lista_lacrada_em": lacrada["calculada_em"],
                     "republicacoes_vistas_antes_do_lacre": vistas_antes_do_lacre(),
                     "simulacao": simulacao_do_estudo_2()},
        "teste_exploratorio": teste_exploratorio(),
        "candidatas_a_sinal_novo": candidatas_a_sinal_novo(),
        "candidatas_medidas_depois": candidatas_medidas_depois(),
        "regras": regras(),
        "datas": datas(),
    }  # fmt: skip


def dados_da_rota() -> dict[str, Any]:
    """O JSON da rota `/api/v1/estado-do-chiocca` e do arquivo `demo/estado-do-chiocca.json`."""
    from chiocca.v2.investigacao import AVISO

    return numeros() | {"selos": list(SELOS), "documentos": DOCUMENTOS, "fontes": FONTES, "aviso": AVISO}
