"""BR-EXP-007, versão 2: a virada do ano que os trimestres mostram, contra o problema no documento seguinte, com 10% de
alertas em cada exercício (docs/laboratorio/brasil/BR-EXP-007-v2.json, aprovada por Roberto em 25/12/2026, com a emenda
do motivo da DFP entregue de novo). Exploratório, não registrado.

A ordem de `rodar`:
1. as entradas pelo SHA-256 e as conferências: as avaliadas são as do estudo 1, a alavancagem refeita das contas lidas é
   a dele, e os acontecimentos, antes e depois da regra dos motivos, são os das contagens públicas;
2. as três candidatas, só com as contas da DFP e do ITR que eram públicas no corte (`com_as_candidatas`);
3. as listas de alerta das cinco regras, entre todas as avaliadas de cada exercício, sem ler nenhum acontecimento do
   próprio exercício (o histórico só usa o de exercício anterior);
4. a escolha, em 2012 a 2016, e a medida única da escolhida, em 2018 a 2022 (`medida_unica`).

Os dados chegam só pela reserva do laboratório (`reserva_br`).

Uso: python -m chiocca.laboratorio.brasil BR-EXP-007 --versao 2 --rodar
     python -m chiocca.laboratorio.brasil.br_exp_007 --documentos
"""

from __future__ import annotations

import json
import math
import sys
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from chiocca import variaveis
from chiocca.base import RAIZ
from chiocca.laboratorio import ficha_br, registro, reserva_br, saida
from chiocca.laboratorio.brasil import br_exp_001 as e1
from chiocca.laboratorio.brasil import br_exp_003 as e3
from chiocca.laboratorio.brasil import medida_unica as mu

ID, VERSAO = "BR-EXP-007", 2
EXERCICIOS = range(2012, 2023)
CHAVE = e1.CHAVE
DIVIDA, FORNECEDORES, RECEBER = "divida_liquida", "fornecedores", "contas_a_receber"
CANDIDATAS = (DIVIDA, FORNECEDORES, RECEBER)  # na ordem do desempate da escolha
PLANO = mu.Plano(desfecho="problema_no_documento", com_a_medida="sem_anual", candidatas=CANDIDATAS,
                 escolha=(2012, 2016), medida=(2018, 2022))  # fmt: skip
CONTAS_DO_FIM = ("ativo_total", "caixa_equivalentes", "aplicacoes_financeiras", "contas_a_receber", "fornecedores",
                 "emprestimos_cp", "emprestimos_lp")  # fmt: skip
INTERMEDIARIA = f"{ID}-v{VERSAO}_empresa_anos.csv"
DOCUMENTOS = {
    "pt": ficha_br.RESULTADOS / f"{ID}-v{VERSAO}.md",
    "en": ficha_br.RESULTADOS_EN / f"{ID}-v{VERSAO}.md",
}
RELATORIOS = {"pt": ficha_br.RELATORIOS / f"{ID}-v{VERSAO}.md", "en": ficha_br.RELATORIOS_EN / f"{ID}-v{VERSAO}.md"}
SIMULACAO = ficha_br.PASTA / "simulacoes" / f"{ID}-v{VERSAO}.json"

Contas = Mapping[str, float | None]
Fins = Mapping[tuple[str, str], tuple[str, Contas]]  # (companhia, data) -> o tipo da DFP e as contas do fim


# ---- as três candidatas ----


def divida_liquida(c: Contas) -> float | None:
    cp, lp = c.get("emprestimos_cp"), c.get("emprestimos_lp")
    caixa, aplicacoes = c.get("caixa_equivalentes"), c.get("aplicacoes_financeiras")
    if cp is None or lp is None or caixa is None or aplicacoes is None:
        return None
    return cp + lp - caixa - aplicacoes


SALDOS: dict[str, Callable[[Contas], float | None]] = {
    DIVIDA: divida_liquida,
    FORNECEDORES: lambda c: c.get("fornecedores"),
    RECEBER: lambda c: c.get("contas_a_receber"),
}
SINAL = {DIVIDA: -1.0, FORNECEDORES: 1.0, RECEBER: 1.0}  # a queda da dívida; a alta das outras duas


@dataclass(frozen=True)
class Exercicio:
    """As contas do fim do exercício, pela DFP dele, e as dos trimestres dele que já eram públicos no corte de t."""

    fim: Contas | None
    trimestres: tuple[Contas, ...]


def virada(saldo: Callable[[Contas], float | None], fim: Contas, trimestres: Sequence[Contas]) -> float | None:
    """(o saldo no fim do exercício − a média dos três trimestres) ÷ o ativo total do fim do exercício. Sem algum dos
    três trimestres, sem a conta em alguma das datas ou sem ativo, None."""
    ativo, no_fim, antes = fim.get("ativo_total"), saldo(fim), [s for t in trimestres if (s := saldo(t)) is not None]
    if ativo is None or ativo <= 0 or no_fim is None or len(trimestres) != 3 or len(antes) != 3:
        return None
    return (no_fim - math.fsum(antes) / 3) / ativo


def candidatas(t: Exercicio, t1: Exercicio) -> dict[str, float]:
    """A virada de t menos a de t−1, com a dívida líquida de sinal trocado: o maior valor é o mais suspeito."""
    out = {}
    for c in CANDIDATAS:
        v = [None if e.fim is None else virada(SALDOS[c], e.fim, e.trimestres) for e in (t, t1)]
        out[c] = math.nan if v[0] is None or v[1] is None else SINAL[c] * (v[0] - v[1])
    return out


def _sem_nan(linha: Mapping[str, Any]) -> dict[str, float | None]:
    return {c: None if pd.isna(v := linha[c]) else float(v) for c in CONTAS_DO_FIM}


def com_as_candidatas(u: pd.DataFrame, fins: Fins, itr: pd.DataFrame) -> pd.DataFrame:
    """As candidatas de cada empresa-ano (com o corte dela em `data_corte`). O tipo é o da DFP de t, nas oito datas; o
    trimestre só vale na versão guardada se ela foi entregue até o corte de t."""
    saldos = {(d["cd_cvm"], d["dt_refer"], d["tipo"]): (str(d["receb"]), _sem_nan(d)) for d in itr.to_dict("records")}

    def exercicio(cd: str, fim: str, tipo: str, corte: str) -> Exercicio:
        do_tipo, contas = fins.get((cd, fim), ("", None))
        vistos = [saldos[k] for q in reserva_br.datas_do_exercicio(fim)[0] if (k := (cd, q, tipo)) in saldos]
        return Exercicio(contas if do_tipo == tipo else None, tuple(c for receb, c in vistos if receb <= corte))

    linhas = []
    for e in u.itertuples():
        cd, fim, corte = str(e.cd_cvm), str(e.dt_refer), str(e.data_corte)
        tipo = fins[cd, fim][0]
        antes = reserva_br.datas_do_exercicio(fim)[1]
        linhas.append(candidatas(exercicio(cd, fim, tipo, corte), exercicio(cd, antes, tipo, corte)))
    return pd.concat([u[CHAVE].reset_index(drop=True), pd.DataFrame(linhas, columns=list(CANDIDATAS))], axis=1)


# ---- a tabela, as conferências e a medida ----


def tabela(acontecimentos: pd.DataFrame, estudo_1: pd.DataFrame, valores: pd.DataFrame) -> pd.DataFrame:
    """Uma linha por empresa-ano avaliada de 2012 a 2022, na ordem da companhia e da data: a alavancagem do estudo 1, as
    candidatas, o acontecimento e se a companhia já o tinha tido em algum exercício anterior, de 2010 em diante."""
    t = acontecimentos[[*CHAVE, PLANO.com_a_medida, PLANO.desfecho]]
    t = t.merge(estudo_1[[*CHAVE, "alavancagem"]], on=CHAVE, how="left", validate="one_to_one")
    t = t.assign(codigo=t.cd_cvm.astype(int)).sort_values(["codigo", "dt_refer"], kind="stable")
    teve = t[PLANO.desfecho].to_numpy(bool)
    t[mu.JA_TEVE] = e3.historico(t.exercicio.to_numpy(np.int64), t.codigo.to_numpy(np.int64), teve)
    t = t[t.exercicio.isin(list(EXERCICIOS))]
    return t.merge(valores, on=CHAVE, how="left", validate="one_to_one").reset_index(drop=True)


def confere(acontecimentos: pd.DataFrame, estudo_1: pd.DataFrame, refeita: pd.Series) -> list[str]:
    """As avaliadas são as do estudo 1, de 2010 a 2022, e a alavancagem refeita das contas lidas (de 2012 a 2022) é a
    dele."""
    avaliadas = e1.universo_da_ficha(estudo_1)
    dele = estudo_1.iloc[avaliadas]
    dele = dele[dele.exercicio.isin(set(acontecimentos.exercicio))].set_index(CHAVE)
    if set(dele.index) != set(acontecimentos.set_index(CHAVE).index):
        return ["as empresa-anos dos acontecimentos não são as avaliadas do estudo 1"]
    da_ficha = dele[dele.index.get_level_values("exercicio").isin(list(EXERCICIOS))].alavancagem.astype(float)
    minha = refeita.reindex(da_ficha.index).astype(float)
    if not np.array_equal(minha.to_numpy(), da_ficha.to_numpy(), equal_nan=True):
        return ["a alavancagem refeita das contas lidas não é a do estudo 1"]
    return []


def totais_visiveis(contagem: Mapping[str, Any]) -> dict[str, bool]:
    """O total de acontecimentos de cada período só sai no resultado se as contagens públicas também o mostram."""
    periodos = contagem[PLANO.desfecho]["periodos"]
    return {p: isinstance(periodos[f"{a}-{b}"]["acontecimentos"], int)
            for p, (a, b) in (("escolha", PLANO.escolha), ("medida", PLANO.medida))}  # fmt: skip


def experimento(
    u: pd.DataFrame, reamostragens: int, semente: int, visiveis: Mapping[str, bool]
) -> tuple[list[str], dict[str, Any], pd.DataFrame]:
    """As listas, a escolha e a medida única. Devolve os problemas (vazio: tudo bateu), o resultado agregado e a tabela
    por empresa-ano, sem o acontecimento do próprio exercício (fora do Git)."""
    alertas = mu.listas(u, PLANO)
    escolhida, escolha = mu.faz_a_escolha(u, alertas, PLANO, visiveis["escolha"])
    print(f"{ID}: a escolhida em {PLANO.escolha[0]} a {PLANO.escolha[1]} é {escolhida}; a medida única, só dela")
    so_dela = {r: alertas[r] for r in (escolhida, *mu.A_VENCER)}
    problemas, medido = mu.mede(u, so_dela, escolhida, PLANO, reamostragens, semente, visiveis["medida"])
    if problemas:
        return problemas, {}, pd.DataFrame()
    com = u[PLANO.com_a_medida].astype(bool)
    por_exercicio = [{"exercicio": int(a), "avaliadas": len(g), "orcamento": e3.orcamento(len(g)),
                      "com_a_medida": int(com[g.index].sum()), "ja_tiveram": e1.conta(int(g[mu.JA_TEVE].sum()))}
                     for a, g in u.groupby("exercicio")]  # fmt: skip
    resultado = {
        "usa_desfecho": True,
        "exercicios": [EXERCICIOS.start, EXERCICIOS.stop - 1],
        "universo": {
            "empresa_anos": len(u), "companhias": int(u.codigo.nunique()), "com_a_medida": int(com.sum()),
            "sem_alavancagem": e1.conta(int(u.alavancagem.isna().sum())), "por_exercicio": por_exercicio,
            "sem_valor": {c: e1.conta(int(u[c].isna().sum())) for c in CANDIDATAS},
            "maiores_que_o_ativo": {c: e1.conta(int((u[c].abs() > 1).sum())) for c in CANDIDATAS},
        },
        "conferencias": {k: "bate" for k in ("entradas", "avaliadas_e_alavancagem_do_estudo_1",
                                             "contagem_dos_acontecimentos", "decis_e_erro_da_confirmacao_dos_eua")},
        "escolha": escolha,
        **medido,
    }  # fmt: skip
    guardada = u[[*CHAVE, "alavancagem", *CANDIDATAS, mu.JA_TEVE]]
    return [], resultado, guardada.assign(**{f"alerta_{r}": a for r, a in alertas.items()})


# ---- a execução ----


def os_fins(datas: set[tuple[str, str]]) -> tuple[Fins, pd.Series]:
    """As contas do fim de cada exercício pedido, pela DFP dele na versão pública no corte dele, só no plano não
    financeiro, e a alavancagem refeita (pela função do estudo 1)."""
    meta = reserva_br.le_empresa_ano()
    meta = meta[(meta.status == "ok") & (meta.plano == "nao_financeiro")]
    pedidas = pd.MultiIndex.from_frame(meta[["cd_cvm", "dt_refer"]].astype(str)).isin(datas)
    fins: dict[tuple[str, str], tuple[str, Contas]] = {}
    refeita: dict[tuple[int, str, str], float | None] = {}
    for ano, m in meta[pedidas].groupby("exercicio"):
        por = {k: g for k, g in reserva_br.le_contas(int(ano), m).groupby(["cd_cvm", "dt_refer"])}
        for e in m.itertuples():
            contas, chave = por[e.cd_cvm, e.dt_refer], (str(e.cd_cvm), str(e.dt_refer))
            fins[chave] = str(e.tipo), variaveis.le_ordem(contas, variaveis.ULTIMO).valores
            refeita[int(ano), *chave] = variaveis.alavancagem(contas).valor
    s = pd.Series(refeita, dtype=float)
    return fins, s.rename_axis(CHAVE)


def _para(problemas: Sequence[str]) -> None:
    if problemas:
        raise SystemExit(f"{ID}: uma conferência não bateu; nada é medido: {'; '.join(problemas)}")


def os_dados() -> tuple[pd.DataFrame, dict[str, bool]]:
    """A tabela do experimento, só pela reserva, com todas as conferências de antes de medir, e os totais que podem
    sair."""
    t, contagem = reserva_br.le_acontecimentos(("dfp",), conduta=False)
    da_ficha = t[t.exercicio.isin(list(EXERCICIOS))].reset_index(drop=True)
    datas = {(str(c), d) for c, f in zip(da_ficha.cd_cvm, da_ficha.dt_refer, strict=True)
             for d in (str(f), reserva_br.datas_do_exercicio(str(f))[1])}  # fmt: skip
    fins, refeita = os_fins(datas)
    estudo_1 = reserva_br.le_sinais_do_estudo_1()
    _para(confere(t, estudo_1, refeita))
    itr = pd.concat([reserva_br.le_saldos_do_itr(a) for a in range(EXERCICIOS.start - 1, EXERCICIOS.stop)])
    return tabela(t, estudo_1, com_as_candidatas(da_ficha, fins, itr)), totais_visiveis(contagem)


def rodar(caminho_ficha: Path) -> int:
    inicio = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    ficha = registro.le(caminho_ficha)
    entradas = ficha_br.entradas_vigentes(ficha)
    if problemas := reserva_br.confere_entradas(entradas):
        raise SystemExit(f"{ID}: as entradas locais não têm os SHA-256 da ficha; nada é lido: {problemas}")
    r, semente = int(ficha["reamostragens"]), int(ficha["semente"])
    u, visiveis = os_dados()
    problemas, medido, por_empresa_ano = experimento(u, r, semente, visiveis)
    _para(problemas)
    resultado: dict[str, Any] = {"id": ID, "versao_da_ficha": VERSAO, "rotulo": ficha["rotulo"], **medido}
    resultado["execucao"] = e1._execucao(inicio, semente, r, {k: {"sha256": v} for k, v in entradas.items()})
    saida.grava_intermediario(por_empresa_ano, INTERMEDIARIA)
    destino = saida.grava(resultado, ficha_br.resultado_de(ficha))
    gera_documentos(relatorio_curto=False)
    print(f"{ID}: resultado gravado em {destino.relative_to(RAIZ)}")
    return 0


# ---- os documentos gerados do resultado (PT e EN) ----


def documento(res: Mapping[str, Any], lang: str) -> str:
    from chiocca.laboratorio.brasil import br_exp_007_textos as textos

    return textos.documento(res, lang)


def relatorio(res: Mapping[str, Any], lang: str) -> str:
    """O relatório curto, escrito depois do resultado, com os números do JSON e os da simulação da ficha; as afirmações
    que não são só números são conferidas no resultado (`premissas_da_leitura`)."""
    from chiocca.laboratorio.brasil import br_exp_007_textos as textos

    if falhas := textos.premissas_da_leitura(res):
        raise ValueError("a leitura do relatório não vale para este resultado: " + "; ".join(falhas))
    return textos.relatorio(res, json.loads(SIMULACAO.read_text(encoding="utf-8"))["linhas"], lang)


def gera_documentos(relatorio_curto: bool = True) -> list[Path]:
    res = json.loads((ficha_br.RESULTADOS / f"{ID}-v{VERSAO}.json").read_text(encoding="utf-8"))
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
