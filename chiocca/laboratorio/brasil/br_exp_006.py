"""BR-EXP-006, versão 2: a conduta da companhia antes do corte e o índice de pesos aprendidos, medidos juntos, uma vez
só, contra o trimestre reapresentado para menos, com 10% de alertas em cada exercício
(docs/laboratorio/brasil/BR-EXP-006-v2.json, aprovada por Roberto em 25/12/2026 com as mudanças do item 4).
Exploratório, não registrado.

A ordem de `rodar`:
1. as entradas pelo SHA-256 e as conferências: as avaliadas são as do estudo 1; os acontecimentos, antes e depois da
   regra dos motivos, e o que se sabia até o corte são os das contagens públicas; o índice é o congelado pelo
   BR-EXP-008, e as contas dele dão a alavancagem do estudo 1;
2. as listas de alerta, entre todas as avaliadas de cada exercício, sem ler nenhum acontecimento do próprio exercício;
3. a candidata A, a melhor das três de conduta em 2011 a 2016 (sem 2012, se a leitura das correções não serviu);
4. a medida única, em 2018 a 2022: a A e, se o índice passou pela porta do BR-EXP-008, a B, que é ele. São duas medidas
   na mesma execução, e por isso o corte é mais duro para cada uma: z de 1,96 e o percentil 2,5. Se o índice não passou,
   a A é medida sozinha, com os cortes da versão 1.

Os dados chegam só pela reserva do laboratório (`reserva_br`), e a conta é a de `medida_unica`.

Uso: python -m chiocca.laboratorio.brasil BR-EXP-006 --versao 2 --rodar
     python -m chiocca.laboratorio.brasil.br_exp_006 --documentos
"""

from __future__ import annotations

import json
import sys
from collections.abc import Mapping, Sequence
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

from chiocca.base import RAIZ
from chiocca.laboratorio import ficha_br, registro, reserva_br, saida
from chiocca.laboratorio.brasil import br_exp_001 as e1
from chiocca.laboratorio.brasil import br_exp_003 as e3
from chiocca.laboratorio.brasil import br_exp_008 as e8
from chiocca.laboratorio.brasil import indice_de_pesos as ip
from chiocca.laboratorio.brasil import medida_unica as mu

ID, VERSAO = "BR-EXP-006", 2
CHAVE = e1.CHAVE
EXERCICIOS = range(2011, 2023)
ESCOLHA, MEDIDA = (2011, 2016), (2018, 2022)
REFEITO = 2012  # sai inteiro da escolha se a leitura das correções não servir (complemento de Roberto, item 2e)
DEMORA, REENTREGA, MARCAS, INDICE = "demora", "reentregas", "marcas", "indice"
CONDUTA = (DEMORA, REENTREGA, MARCAS)  # na ordem do desempate da escolha
DESFECHO, COM_A_MEDIDA = "trimestre_para_menos", "com_a_medida"
CORTES_DE_DUAS = {"z": 1.96, "percentil": 2.5}  # item 4c: com duas candidatas, o corte de cada uma é mais duro
INTERMEDIARIA = f"{ID}-v{VERSAO}_empresa_anos.csv"
DOCUMENTOS = {
    "pt": ficha_br.RESULTADOS / f"{ID}-v{VERSAO}.md",
    "en": ficha_br.RESULTADOS_EN / f"{ID}-v{VERSAO}.md",
}
RELATORIOS = {"pt": ficha_br.RELATORIOS / f"{ID}-v{VERSAO}.md", "en": ficha_br.RELATORIOS_EN / f"{ID}-v{VERSAO}.md"}
SIMULACAO = ficha_br.PASTA / "simulacoes" / f"{ID}-v{VERSAO}.json"


def plano(com_o_indice: bool) -> mu.Plano:
    """O que a ficha fixa: os períodos, as três de conduta, o desempate da reentrega e das marcas pela demora e, depois,
    pela alavancagem (item 4d), e os cortes."""
    return mu.Plano(desfecho=DESFECHO, com_a_medida=COM_A_MEDIDA, candidatas=CONDUTA, escolha=ESCOLHA, medida=MEDIDA,
                    desempates={REENTREGA: (DEMORA,), MARCAS: (DEMORA,)},
                    **(CORTES_DE_DUAS if com_o_indice else {}))  # fmt: skip


# ---- a tabela ----


def a_nota(contas: pd.DataFrame, indice: Mapping[str, Any]) -> pd.DataFrame:
    """A nota do índice em cada empresa-ano, com os pesos e as constantes congelados; sem ingrediente, sem nota."""
    return contas[CHAVE].assign(**{INDICE: ip.nota_congelada(contas[list(ip.INGREDIENTES)].to_numpy(float), indice)})


def tabela(
    acontecimentos: pd.DataFrame, estudo_1: pd.DataFrame, nota: pd.DataFrame | None, serve: bool
) -> pd.DataFrame:
    """Uma linha por empresa-ano avaliada de 2011 a 2022, na ordem da companhia e da data: a alavancagem do estudo 1, o
    que se sabia até o corte, a nota do índice (só nos exercícios da medida), se a companhia já tinha republicado, se dá
    para medir (algum trimestre comparável e o ano não republicado) e o acontecimento."""
    visivel = acontecimentos.com_o_trimestre.astype(bool) & acontecimentos.sem_anual.astype(bool)
    if not serve:
        visivel &= acontecimentos.exercicio.ne(REFEITO)
    t = acontecimentos[[*CHAVE, DESFECHO, *CONDUTA]].assign(
        **{COM_A_MEDIDA: visivel, mu.JA_TEVE: acontecimentos.ja_republicou.astype(bool)}
    )
    t = t[t.exercicio.isin(list(EXERCICIOS))]
    t = t.merge(estudo_1[[*CHAVE, "alavancagem"]], on=CHAVE, how="left", validate="one_to_one")
    if nota is not None:
        da_medida = t[t.exercicio.between(*MEDIDA)].set_index(CHAVE).index
        if set(nota.set_index(CHAVE).index) != set(da_medida):
            raise SystemExit(f"{ID}: as empresa-anos do índice não são as avaliadas da medida; nada é medido")
        t = t.merge(nota, on=CHAVE, how="left", validate="one_to_one")
    t = t.assign(codigo=t.cd_cvm.astype(int)).sort_values(["codigo", "dt_refer"], kind="stable")
    return t.reset_index(drop=True)


def confere(acontecimentos: pd.DataFrame, estudo_1: pd.DataFrame) -> list[str]:
    """As empresa-anos dos acontecimentos são as avaliadas do estudo 1, de 2010 a 2022."""
    dele = estudo_1.iloc[e1.universo_da_ficha(estudo_1)]
    dele = dele[dele.exercicio.isin(set(acontecimentos.exercicio))]
    if set(dele.set_index(CHAVE).index) != set(acontecimentos.set_index(CHAVE).index):
        return ["as empresa-anos dos acontecimentos não são as avaliadas do estudo 1"]
    return []


def totais_visiveis(contagem: Mapping[str, Any]) -> dict[str, bool]:
    """O total de acontecimentos de cada período só sai no resultado se as contagens públicas também o mostram."""
    periodos = contagem[DESFECHO]["periodos"]
    return {p: isinstance(periodos[f"{a}-{b}"]["acontecimentos"], int)
            for p, (a, b) in (("escolha", ESCOLHA), ("medida", MEDIDA))}  # fmt: skip


# ---- o experimento ----


def experimento(
    u: pd.DataFrame, reamostragens: int, semente: int, visiveis: Mapping[str, bool]
) -> tuple[list[str], dict[str, Any], pd.DataFrame]:
    """As listas, a escolha da candidata de conduta e a medida única dela e do índice (quando a tabela traz a nota
    dele). Devolve os problemas (vazio: tudo bateu), o resultado agregado e a tabela por empresa-ano, sem o
    acontecimento (fora do Git)."""
    p, com_indice = plano(INDICE in u), INDICE in u
    alertas = mu.listas(u, p, (*CONDUTA, *([INDICE] if com_indice else []), *mu.A_VENCER))
    da_conduta = {r: a for r, a in alertas.items() if r != INDICE}
    escolhida, escolha = mu.faz_a_escolha(u, da_conduta, p, visiveis["escolha"])
    print(f"{ID}: a de conduta escolhida em {ESCOLHA[0]} a {ESCOLHA[1]} é {escolhida}")
    candidatas = {}
    for nome, candidata in (("conduta", escolhida), *([("indice", INDICE)] if com_indice else [])):
        so_dela = {r: alertas[r] for r in (candidata, *mu.A_VENCER)}
        problemas, medido = mu.mede(u, so_dela, candidata, p, reamostragens, semente, visiveis["medida"])
        if problemas:
            return problemas, {}, pd.DataFrame()
        candidatas[nome] = {"candidata": candidata, **medido}
    com, na_medida = u[COM_A_MEDIDA].astype(bool), u.exercicio.between(*MEDIDA)
    por_exercicio = [{"exercicio": int(a), "avaliadas": len(g), "orcamento": e3.orcamento(len(g)),
                      "com_a_medida": int(com[g.index].sum()), "ja_tiveram": e1.conta(int(g[mu.JA_TEVE].sum()))}
                     for a, g in u.groupby("exercicio")]  # fmt: skip
    sem_valor = {c: e1.conta(int(u[c].isna().sum())) for c in CONDUTA}
    if com_indice:
        sem_valor[INDICE] = e1.conta(int((na_medida & u[INDICE].isna()).sum()))
    resultado = {
        "usa_desfecho": True,
        "exercicios": [EXERCICIOS.start, EXERCICIOS.stop - 1],
        "universo": {
            "empresa_anos": len(u), "companhias": int(u.codigo.nunique()), "com_a_medida": int(com.sum()),
            "sem_alavancagem": e1.conta(int(u.alavancagem.isna().sum())), "por_exercicio": por_exercicio,
            "sem_valor": sem_valor,
        },
        "escolha": escolha,
        "candidatas": candidatas,
    }  # fmt: skip
    guardada = u[[*CHAVE, "alavancagem", *CONDUTA, *([INDICE] if com_indice else []), mu.JA_TEVE]]
    return [], resultado, guardada.assign(**{f"alerta_{r}": a for r, a in alertas.items()})


# ---- a execução ----


def _para(problemas: Sequence[str]) -> None:
    if problemas:
        raise SystemExit(f"{ID}: uma conferência não bateu; nada é medido: {'; '.join(problemas)}")


def os_dados() -> tuple[pd.DataFrame, dict[str, bool], dict[str, Any]]:
    """A tabela do experimento, só pela reserva, os totais que podem sair e o que se diz do índice e de 2012."""
    indice = reserva_br.le_indice_congelado()
    entra = bool(indice["passou_pela_porta"])
    nota = a_nota(e8.das_contas(range(MEDIDA[0], MEDIDA[1] + 1)), indice) if entra else None
    t, contagem = reserva_br.le_acontecimentos(("correcoes",), conduta=True)
    estudo_1 = reserva_br.le_sinais_do_estudo_1()
    _para(confere(t, estudo_1))
    serve = bool(contagem["leituras"]["correcoes"]["serve"])
    dito = {"sem_2012": not serve, "indice": {"entra": entra, "versao": indice["segue"]}}
    return tabela(t, estudo_1, nota, serve), totais_visiveis(contagem), dito


def rodar(caminho_ficha: Path) -> int:
    inicio = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    ficha = registro.le(caminho_ficha)
    entradas = ficha_br.entradas_vigentes(ficha)
    if problemas := reserva_br.confere_entradas(entradas):
        raise SystemExit(f"{ID}: as entradas locais não têm os SHA-256 da ficha; nada é lido: {problemas}")
    r, semente = int(ficha["reamostragens"]), int(ficha["semente"])
    u, visiveis, dito = os_dados()
    problemas, medido, por_empresa_ano = experimento(u, r, semente, visiveis)
    _para(problemas)
    resultado: dict[str, Any] = {"id": ID, "versao_da_ficha": VERSAO, "rotulo": ficha["rotulo"], **dito, **medido}
    resultado["conferencias"] = {k: "bate" for k in ("entradas", "avaliadas_do_estudo_1", "contagem_dos_acontecimentos",
                                 "indice_congelado", "decis_e_erro_da_confirmacao_dos_eua")}  # fmt: skip
    resultado["execucao"] = e1._execucao(inicio, semente, r, {k: {"sha256": v} for k, v in entradas.items()})
    saida.grava_intermediario(por_empresa_ano, INTERMEDIARIA)
    destino = saida.grava(resultado, ficha_br.resultado_de(ficha))
    gera_documentos(relatorio_curto=False)
    print(f"{ID}: resultado gravado em {destino.relative_to(RAIZ)}")
    return 0


# ---- os documentos gerados do resultado (PT e EN) ----


def documento(res: Mapping[str, Any], lang: str) -> str:
    from chiocca.laboratorio.brasil import br_exp_006_textos as textos

    return textos.documento(res, lang)


def relatorio(res: Mapping[str, Any], lang: str) -> str:
    """O relatório curto, escrito depois do resultado, com os números do JSON e os da simulação da ficha.
    As afirmações que não são só números são conferidas no resultado (`premissas_da_leitura`)."""
    from chiocca.laboratorio.brasil import br_exp_006_textos as textos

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
        for d in gera_documentos():
            print(d.relative_to(RAIZ))
    else:
        print(__doc__)
