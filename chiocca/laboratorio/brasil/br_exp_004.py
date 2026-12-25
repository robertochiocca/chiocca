"""BR-EXP-004: a dívida escondida e o atraso a fornecedor, injetados por nós (ficha
docs/laboratorio/brasil/BR-EXP-004-v1.json, com o desenho aprovado por Roberto em 25/12/2026). Exploratório, não
registrado; nenhum caso nem republicação é lido.

O universo, as funções congeladas do v1, os limites da população limpa e as conferências são os do BR-EXP-001. Cada
empresa-ano recebe cada injeção sozinha:
- Dívida escondida (`esconde`): 10%, 20%, 40%, 60% ou 80% da dívida declarada passa para outro passivo, com a despesa
  financeira igual, só em t (um ano) ou em t−1 e em t (dois anos seguidos, com o alerta do segundo).
- Atraso a fornecedor (`atrasa`): fornecedores sobem 5, 10, 20, 30 ou 60 dias do custo de t, e o caixa sobe o mesmo.

O desenho deixou duas escolhas em aberto (item 6c da mesma decisão), e nenhuma é feita aqui:
- Qual é o outro passivo: saem lado a lado o não circulante, o circulante e fornecedores. O juro implícito é igual nos
  três; o M-score só vê o que vai para o não circulante, e o DPO, o que vai para fornecedores. De qual linha de
  empréstimos a parte sai não muda nenhum sinal: só a soma e o destino contam.
- O que é reagir: a hipótese é lida em três marcas (1 em cada 10, 1 em cada 4 e metade das que não disparavam).

Uso: python -m chiocca.laboratorio.brasil BR-EXP-004 --rodar
     python -m chiocca.laboratorio.brasil.br_exp_004 --documentos
"""

from __future__ import annotations

import json
import sys
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, NamedTuple

import numpy as np
import pandas as pd

from chiocca import sinais_amostra
from chiocca.base import RAIZ
from chiocca.laboratorio import ficha_br, registro, reserva_br, saida
from chiocca.laboratorio.brasil import br_exp_001 as e1

ID, VERSAO = "BR-EXP-004", 1
DIVIDA, ATRASO = "divida_escondida", "atraso_a_fornecedor"
NAO_CIRCULANTE, CIRCULANTE, FORNECEDORES = "outro_nao_circulante", "outro_circulante", "fornecedores"
DESTINOS = (NAO_CIRCULANTE, CIRCULANTE, FORNECEDORES)
PARTES = (0.10, 0.20, 0.40, 0.60, 0.80)
DIAS = (5, 10, 20, 30, 60)
MARCAS = (0.10, 0.25, 0.50)  # 1 em cada 10, 1 em cada 4 e metade das que não disparavam
GRANDE = 0.40  # a parte escondida que a leitura da hipótese chama de grande
TOLERANCIA = 1e-9  # do que é igual por construção, a menos do arredondamento da soma
MINIMO = saida.MINIMO_DE_COMPANHIAS
INTERMEDIARIA = f"{ID}-v{VERSAO}_empresa_anos.csv"
DOCUMENTOS = {
    "pt": ficha_br.RESULTADOS / f"{ID}-v{VERSAO}.md",
    "en": ficha_br.RESULTADOS_EN / f"{ID}-v{VERSAO}.md",
}
RELATORIOS = {"pt": ficha_br.RELATORIOS / f"{ID}-v{VERSAO}.md", "en": ficha_br.RELATORIOS_EN / f"{ID}-v{VERSAO}.md"}

Series = dict[str, np.ndarray]


class Variante(NamedTuple):
    """Uma injeção: a mecânica, o destino da dívida ("" no atraso), por quantos anos e o tamanho (parte ou dias)."""

    mecanica: str
    destino: str
    anos: int
    tamanho: float

    def com(self, tamanho: float) -> Variante:
        return self._replace(tamanho=tamanho)


VARIANTES = (
    *(Variante(DIVIDA, d, anos, p) for d in DESTINOS for anos in (1, 2) for p in PARTES),
    *(Variante(ATRASO, "", 1, d) for d in DIAS),
)

# Os controles negativos: o que não muda por construção, exatamente ou a menos do arredondamento da soma.
SEM_A_LVGI = tuple(k for k in e1.COMPONENTES if k != "LVGI")
IGUAIS = {
    NAO_CIRCULANTE: ("dpo", *SEM_A_LVGI),
    CIRCULANTE: ("dpo", *SEM_A_LVGI),
    FORNECEDORES: SEM_A_LVGI,
    "": ("juro", *(k for k in e1.COMPONENTES if k not in ("AQI", "TATA", "LVGI"))),
}
ARREDONDAM = {CIRCULANTE: ("LVGI", "mscore"), FORNECEDORES: ("LVGI", "mscore")}


# ---- as duas injeções e quem as recebe ----


def _soma(d: dict[str, float | None], conta: str, x: float) -> None:
    """Soma x à conta; uma conta ausente continua ausente."""
    if (atual := d.get(conta)) is not None:
        d[conta] = atual + x


def esconde(v: e1.Contas, parte: float, destino: str) -> dict[str, float | None]:
    """Uma cópia das contas com a parte da dívida declarada fora das linhas de empréstimos, a mesma em cada uma. O que
    muda de prazo sai do passivo circulante para o não circulante, ou o contrário. O passivo total, o ativo, o resultado
    e a despesa financeira não mudam."""
    d, cp, lp = dict(v), v["emprestimos_cp"], v["emprestimos_lp"]
    if cp is None or lp is None or destino not in DESTINOS:
        raise ValueError("a dívida escondida precisa das duas linhas de empréstimos e de um dos três destinos")
    d["emprestimos_cp"], d["emprestimos_lp"] = cp - parte * cp, lp - parte * lp
    ao_circulante = -parte * cp if destino == NAO_CIRCULANTE else parte * lp
    _soma(d, "passivo_circulante", ao_circulante)
    _soma(d, "passivo_nao_circulante", -ao_circulante)
    if destino == FORNECEDORES:
        _soma(d, "fornecedores", parte * cp + parte * lp)
    return d


def atrasa(v: e1.Contas, dias: float) -> dict[str, float | None]:
    """Uma cópia das contas com os fornecedores `dias` de custo acima. O valor não pago fica no caixa, no ativo e no
    passivo circulantes e no ativo total, e o caixa operacional sobe o mesmo, porque pagar a fornecedor é operacional.
    O custo e o resultado não mudam."""
    custo = v["custo_vendas"]
    if custo is None:
        raise ValueError("o atraso precisa do custo das vendas")
    d, x = dict(v), dias / 365 * abs(custo)
    for conta in ("fornecedores", "passivo_circulante", "caixa_equivalentes", "ativo_circulante", "ativo_total",
                  "caixa_operacional"):  # fmt: skip
        _soma(d, conta, x)
    return d


MOTIVOS = {
    DIVIDA: ("emprestimos_ausentes", "emprestimos_negativos", "sem_divida_em_t", "sem_divida_em_t1",
             "saldo_ficaria_negativo"),
    ATRASO: ("fornecedores_ou_custo_ausentes", "custo_zero", "fornecedores_negativos"),
}  # fmt: skip


def motivo(mecanica: str, e: e1.EmpresaAno) -> str:
    """Por que a empresa-ano não recebe a mecânica (vazio se recebe). A dívida é exigida nos dois anos, para as mesmas
    empresa-anos receberem a injeção de um e de dois anos, e nenhum saldo pode ficar negativo na maior parte."""
    if mecanica == DIVIDA:
        dividas = [(v["emprestimos_cp"], v["emprestimos_lp"]) for v in (e.t, e.t1)]
        if any(x is None for par in dividas for x in par):
            return "emprestimos_ausentes"
        if any((x or 0.0) < 0 for par in dividas for x in par):
            return "emprestimos_negativos"
        em_t, em_t1 = ((cp or 0.0) + (lp or 0.0) for cp, lp in dividas)
        if em_t == 0 or em_t1 == 0:
            return "sem_divida_em_t" if em_t == 0 else "sem_divida_em_t1"
        negativos = (e1.saldos_que_ficam_negativos(v, esconde(v, PARTES[-1], d)) for v in (e.t, e.t1) for d in DESTINOS)
        return "saldo_ficaria_negativo" if any(negativos) else ""
    fornecedores, custo = e.t["fornecedores"], e.t["custo_vendas"]
    if fornecedores is None or custo is None:
        return "fornecedores_ou_custo_ausentes"
    return "custo_zero" if custo == 0 else "fornecedores_negativos" if fornecedores < 0 else ""


def _series(linhas: Iterable[Mapping[str, float]]) -> Series:
    d = pd.DataFrame(linhas, columns=list(e1.VALORES))
    return {k: d[k].to_numpy(float) for k in e1.VALORES}


def injetadas(eas: Sequence[e1.EmpresaAno], v: Variante) -> Series:
    """Os sinais de cada empresa-ano com a injeção, pelas funções congeladas do v1."""

    def uma(e: e1.EmpresaAno) -> dict[str, float]:
        if v.mecanica == ATRASO:
            return e1.valores(atrasa(e.t, v.tamanho), e.t1, e.taxa_cdi)
        t1 = esconde(e.t1, v.tamanho, v.destino) if v.anos == 2 else e.t1
        return e1.valores(esconde(e.t, v.tamanho, v.destino), t1, e.taxa_cdi)

    return _series(uma(e) for e in eas)


# ---- os controles negativos ----


def _perto(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Iguais a menos do arredondamento, em proporção ao tamanho do valor."""
    with np.errstate(invalid="ignore"):
        out: np.ndarray = np.abs(a - b) <= TOLERANCIA * np.maximum(1.0, np.abs(b))
    return out


def sem_arredondamento(v: Variante, novos: Mapping[str, np.ndarray], limpos: Mapping[str, np.ndarray]) -> Series:
    """O que é igual por construção e difere só no arredondamento volta ao valor limpo (como na emenda de 15/12/2026 do
    BR-EXP-001); uma diferença maior fica, e o controle a acusa."""
    out = dict(novos)
    for k in ARREDONDAM.get(v.destino, ()):
        out[k] = np.where(_perto(novos[k], limpos[k]), limpos[k], novos[k])
    return out


def confere_controles(v: Variante, novos: Mapping[str, np.ndarray], limpos: Mapping[str, np.ndarray]) -> list[str]:
    """O que não pode mudar com a injeção (já sem o arredondamento) e, no atraso, o salto do DPO, que sobe exatamente os
    dias injetados."""
    out = [f"{k} muda em {v}" for k in (*IGUAIS[v.destino], *ARREDONDAM.get(v.destino, ()))
           if not np.array_equal(novos[k], limpos[k], equal_nan=True)]  # fmt: skip
    if v.mecanica == ATRASO:
        com = np.isfinite(limpos["dpo"])
        certo = np.array_equal(np.isfinite(novos["dpo"]), com)
        if not (certo and _perto(novos["dpo"][com], limpos["dpo"][com] + v.tamanho).all()):
            out.append(f"o salto do DPO não sobe os dias injetados em {v}")
    return out


# ---- as medidas e a leitura ----


def mede(antes: np.ndarray, depois: np.ndarray, cd: np.ndarray, reamostragens: int, semente: int) -> dict[str, Any]:
    """Quantas empresa-anos passam a disparar e quantas deixam, e a fração das que não disparavam que passa, com os
    percentis 2,5 e 97,5 do bootstrap por companhia. A fração que revelaria uma contagem de 1 a 4 não sai."""
    fora = ~antes
    entram, saem, n = fora & depois, int((antes & ~depois).sum()), int(fora.sum())
    k = int(entram.sum())
    visivel = n > 0 and (k == 0 or k >= MINIMO)
    dist = np.empty(0)
    if visivel and k:
        _, dist = e1.bootstrap(cd, np.zeros(len(cd)), entram, fora, reamostragens, semente)
        dist = dist[np.isfinite(dist)]
    return {
        "empresa_anos": len(antes),
        "companhias": int(len(np.unique(cd))),
        "nao_disparavam": e1.conta(n),
        "passam_a_disparar": e1.conta(k),
        "fracao": k / n if visivel else None,
        "intervalo_95": [float(np.percentile(dist, q)) for q in (2.5, 97.5)] if len(dist) else None,
        "deixam_de_disparar": e1.conta(saem),
    }


def menor_tamanho(celulas: Sequence[Mapping[str, Any]], anos: int, marca: float) -> float | None:
    """A menor parte escondida em que a fração que passa a disparar o juro implícito chega à marca (None: nenhuma)."""
    tamanhos = [c["tamanho"] for c in celulas if (c["destino"], c["anos"], c["sinal"]) == (NAO_CIRCULANTE, anos, "juro")
                and (c["fracao"] or 0.0) >= marca]  # fmt: skip
    return min(tamanhos, default=None)


def leitura(marcas: Sequence[Mapping[str, Any]]) -> str:
    """A hipótese (o juro implícito só reage quando a parte escondida é grande) em cada marca e duração: vale se ela só
    é atingida com 40% ou mais, ou nem com 80%."""
    so_grande = {m["menor_parte"] is None or m["menor_parte"] >= GRANDE for m in marcas}
    if len(so_grande) == 2:
        return "depende_da_marca"
    return "se_sustenta" if so_grande == {True} else "nao_se_sustenta"


# ---- o experimento ----


@dataclass(frozen=True)
class Limpa:
    """A execução limpa, já conferida: o universo do BR-EXP-001, as leituras e os sinais de cada empresa-ano."""

    u: pd.DataFrame
    eas: list[e1.EmpresaAno]
    valores: Series
    alertas: Series
    limite_dpo: dict[int, float | None]
    nao_financeiras: int


def limpa(
    meta: pd.DataFrame, ler_contas: e1.LerContas, registrado: Mapping[str, Mapping[str, int]], estudo_1: pd.DataFrame
) -> tuple[list[str], Limpa | None]:
    """As conferências do BR-EXP-001 antes de injetar: a execução limpa contra o estudo 1, por exercício e empresa-ano
    por empresa-ano, e os sinais refeitos contra ela."""
    s, leituras = e1.execucao_limpa(meta, ler_contas)
    s, limiares = sinais_amostra.alertas(s)
    if problemas := e1.confere_estudo_1(s, registrado):
        return ["a execução limpa não reproduz o resultado registrado do estudo 1: " + "; ".join(problemas)], None
    if problemas := e1.confere_empresa_a_empresa(s, estudo_1):
        return ["a execução limpa não é igual ao estudo 1 empresa-ano por empresa-ano: " + "; ".join(problemas)], None
    universo = e1.universo_da_ficha(s)
    u = s.iloc[universo].reset_index(drop=True)
    eas = [e for k in universo if (e := leituras[k]) is not None]
    if len(eas) != len(u):
        return ["uma empresa-ano avaliada sem as leituras do plano não financeiro"], None
    limites = e1.limites_do_dpo(limiares)
    v = _series(e1.valores(e.t, e.t1, e.taxa_cdi) for e in eas)
    if problemas := e1.confere_limpo(u, v, limites):
        return ["os sinais refeitos não reproduzem a execução limpa: " + "; ".join(problemas)], None
    alertas = e1.alertas_do_v1(v, u.exercicio.to_numpy(int), limites)
    return [], Limpa(u, eas, v, alertas, limites, int((s.amostra == e1.NF).sum()))


def injeta_e_confere(b: Limpa, elegiveis: Mapping[str, np.ndarray]) -> tuple[list[str], dict[Variante, Series]]:
    """Cada injeção nas elegíveis, com a de tamanho zero, que tem de reproduzir cada sinal e cada alerta, os controles
    negativos e o juro implícito igual nos três destinos."""
    problemas: list[str] = []
    depois: dict[Variante, Series] = {}
    ex = b.u.exercicio.to_numpy(int)
    for v in VARIANTES:
        i = elegiveis[v.mecanica]
        eas, limpos = [b.eas[k] for k in i], {k: x[i] for k, x in b.valores.items()}
        if v.tamanho in (PARTES[0], DIAS[0]):
            alertas = {k: x[i] for k, x in b.alertas.items()}
            problemas += e1.confere_zero(limpos, alertas, ex[i], injetadas(eas, v.com(0.0)), b.limite_dpo, str(v))
        depois[v] = sem_arredondamento(v, injetadas(eas, v), limpos)
        problemas += confere_controles(v, depois[v], limpos)
        if v.destino in (CIRCULANTE, FORNECEDORES):
            nao_circulante = depois[v._replace(destino=NAO_CIRCULANTE)]["juro"]
            if not np.array_equal(depois[v]["juro"], nao_circulante, equal_nan=True):
                problemas.append(f"o juro implícito muda com o destino em {v}")
    return problemas, depois


def experimento(
    meta: pd.DataFrame,
    ler_contas: e1.LerContas,
    registrado: Mapping[str, Mapping[str, int]],
    estudo_1: pd.DataFrame,
    reamostragens: int,
    semente: int,
) -> tuple[list[str], dict[str, Any], pd.DataFrame]:
    """O experimento inteiro, na ordem da ficha: as conferências, as injeções com os controles negativos e, só se tudo
    bater, as medidas. Devolve os problemas (vazio: tudo bateu), o resultado agregado e a tabela por empresa-ano."""
    problemas, b = limpa(meta, ler_contas, registrado, estudo_1)
    if problemas or b is None:
        return problemas, {}, pd.DataFrame()
    print(f"{ID}: a execução limpa é a do estudo 1; injetando")
    motivos = {m: np.array([motivo(m, e) for e in b.eas], dtype=object) for m in (DIVIDA, ATRASO)}
    elegiveis = {m: np.flatnonzero(x == "") for m, x in motivos.items()}
    problemas, depois = injeta_e_confere(b, elegiveis)
    if problemas:
        falha = "a injeção de zero ou um controle negativo falhou: " + "; ".join(problemas[:5])
        return [falha], {}, pd.DataFrame()
    print(f"{ID}: a injeção de zero e os controles negativos conferidos; medindo")
    cd, ex = b.u.cd_cvm.to_numpy(str), b.u.exercicio.to_numpy(int)
    por_empresa_ano: dict[str, Any] = {
        **{k: b.u[k] for k in e1.CHAVE},
        **{k: b.valores[k] for k in e1.PARTES_DO_V1},
        **{f"alerta_{k}": b.alertas[k] for k in e1.SINAIS},
        **{f"motivo_{m}": x for m, x in motivos.items()},
    }
    celulas = []
    for v, novos in depois.items():
        i = elegiveis[v.mecanica]
        validas, _ = e1.medidas_validas({k: b.valores[k][i] for k in e1.PARTES_DO_V1}, novos)
        alertas = e1.alertas_do_v1(novos, ex[i], b.limite_dpo)
        for k in e1.SINAIS:
            sel = validas[k]
            m = mede(b.alertas[k][i][sel], alertas[k][sel], cd[i][sel], reamostragens, semente)
            celulas.append({"mecanica": v.mecanica, "destino": v.destino, "anos": v.anos, "tamanho": v.tamanho,
                            "sinal": k, **m})  # fmt: skip
            coluna = pd.array([pd.NA] * len(cd), dtype="boolean")
            coluna[i[sel]] = alertas[k][sel]
            por_empresa_ano["_".join(str(x) for x in (k, *v) if x != "")] = coluna
    marcas = [{"anos": a, "marca": m, "menor_parte": menor_tamanho(celulas, a, m)} for a in (1, 2) for m in MARCAS]
    boas = [c for c in celulas if c["companhias"] >= MINIMO]
    resultado = {
        "usa_desfecho": False,
        "exercicios": [int(ex.min()), int(ex.max())],
        "universo": {
            "empresa_anos": len(b.u),
            "companhias": int(len(np.unique(cd))),
            "em_alerta": {k: int(x.sum()) for k, x in b.alertas.items()},
        },
        "conferencias": {
            **{k: "bate" for k in ("entradas", "estudo_1_por_exercicio", "estudo_1_empresa_a_empresa",
                                   "sinais_refeitos", "injecao_de_zero", "controles_negativos")},
            "nao_financeiras_comparadas_com_o_estudo_1": b.nao_financeiras,
        },
        "elegibilidade": {
            m: {"empresa_anos": len(i), "companhias": int(len(np.unique(cd[i]))),
                "fora": {x: e1.conta(int((motivos[m] == x).sum())) for x in MOTIVOS[m]}}
            for m, i in elegiveis.items()
        },
        "leitura": {"hipotese": leitura(marcas), "marcas": marcas},
        "medidas": {"celulas": boas, "celulas_em_outros": 0, "celulas_suprimidas": len(celulas) - len(boas)},
    }  # fmt: skip
    return [], resultado, pd.DataFrame(por_empresa_ano)


def rodar(caminho_ficha: Path) -> int:
    ficha = registro.le(caminho_ficha)
    r, semente = int(ficha["reamostragens"]), int(ficha["semente"])
    inicio = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    entradas = ficha_br.entradas_vigentes(ficha)
    if problemas := reserva_br.confere_entradas(entradas):
        print(f"{ID}: as entradas locais não têm os SHA-256 da ficha; nada é lido: {problemas}")
        return 1
    registrado = json.loads(e1.REGISTRADO.read_text(encoding="utf-8"))["taxa"]["nf"]
    problemas, medido, por_empresa_ano = experimento(
        reserva_br.le_empresa_ano(), reserva_br.le_contas, registrado, reserva_br.le_sinais_do_estudo_1(), r, semente
    )
    if problemas:
        print(f"{ID}: uma conferência não bateu; nada é medido: {'; '.join(problemas)}")
        return 1
    resultado: dict[str, Any] = {"id": ID, "versao_da_ficha": VERSAO, "rotulo": ficha["rotulo"], **medido}
    resultado["execucao"] = e1._execucao(inicio, semente, r, {k: {"sha256": v} for k, v in entradas.items()})
    saida.grava_intermediario(por_empresa_ano, INTERMEDIARIA)
    destino = saida.grava(resultado, ficha_br.resultado_de(ficha))
    gera_documentos(relatorio_curto=False)
    print(f"{ID}: resultado gravado em {destino.relative_to(RAIZ)}")
    return 0


# ---- os documentos gerados do resultado (PT e EN) ----


def documento(res: Mapping[str, Any], lang: str) -> str:
    from chiocca.laboratorio.brasil import br_exp_004_textos as textos

    return textos.documento(res, lang)


def relatorio(res: Mapping[str, Any], lang: str) -> str:
    """O relatório curto, escrito depois do resultado, com os números do JSON; as afirmações que não são só números são
    conferidas no resultado (`premissas_da_leitura`)."""
    from chiocca.laboratorio.brasil import br_exp_004_textos as textos

    if falhas := textos.premissas_da_leitura(res):
        raise ValueError("a leitura do relatório não vale para este resultado: " + "; ".join(falhas))
    return textos.relatorio(res, lang)


def gera_documentos(resultado: Path | None = None, relatorio_curto: bool = True) -> list[Path]:
    caminho = resultado or ficha_br.RESULTADOS / f"{ID}-v{VERSAO}.json"
    res = json.loads(caminho.read_text(encoding="utf-8"))
    feitos = [saida.grava_documento(documento(res, lang), destino) for lang, destino in DOCUMENTOS.items()]
    if relatorio_curto:
        feitos += [saida.grava_documento(relatorio(res, lang), destino) for lang, destino in RELATORIOS.items()]
    return feitos


if __name__ == "__main__":
    if sys.argv[1:] == ["--documentos"]:
        for p in gera_documentos():
            print(p.relative_to(RAIZ))
    else:
        print(__doc__)
