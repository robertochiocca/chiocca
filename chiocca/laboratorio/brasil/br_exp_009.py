"""BR-EXP-009: o índice de pesos iguais, versão 2 (docs/laboratorio/brasil/BR-EXP-009-v1.json, aprovada por Roberto em
27/12/2026, com dois acréscimos). Exploratório, não registrado. Só escolhe, não prova: os exercícios são os do
aprendizado do BR-EXP-008 (2010 a 2016 no Brasil e 2011 a 2016 nos EUA), e nenhum de 2017 em diante é lido com o
acontecimento.

A ordem da execução (`rodar`), uma vez só:
1. as entradas e o índice congelado, pelo SHA-256;
2. as empresa-anos dos dois países, lidas como no BR-EXP-008, com os ingredientes de antes de o negativo virar zero e o
   setor;
3. as conferências: as contas são as da conferência do BR-EXP-008; o percentil 99 e o desvio-padrão, refeitos, são os
   congelados; e a versão 1 e a regra boba acertam no Brasil o que já está publicado. Se algo não bater, nada é medido;
4. as quatro variantes (`indice_v2`), a escolha e a porta;
5. se a escolhida passar, a fórmula fica congelada em docs/laboratorio/brasil/congelados/, com o SHA-256 no resultado.
   Nada mais é medido.

Os dados chegam só pelas reservas do laboratório, pelos leitores do BR-EXP-008 e da contagem dos setores.

Uso: python -m chiocca.laboratorio.brasil BR-EXP-009 --versao 1 --rodar
     python -m chiocca.laboratorio.brasil.br_exp_009 --documentos
"""

from __future__ import annotations

import json
import math
import sys
from collections.abc import Mapping, Sequence
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from chiocca.base import RAIZ
from chiocca.laboratorio import ficha_br, procedencia, registro, reserva_br, saida
from chiocca.laboratorio.brasil import br_exp_001 as e1
from chiocca.laboratorio.brasil import br_exp_002 as e2
from chiocca.laboratorio.brasil import br_exp_003 as e3
from chiocca.laboratorio.brasil import br_exp_008 as b8
from chiocca.laboratorio.brasil import grupos_de_setor as gs
from chiocca.laboratorio.brasil import indice_de_pesos as ip
from chiocca.laboratorio.brasil import indice_v2 as v2
from chiocca.laboratorio.eua import para_o_br_exp_008 as eua_008
from chiocca.laboratorio.eua import us_exp_006_v2 as e6

ID, VERSAO = "BR-EXP-009", 1
CHAVE = b8.CHAVE
ACONTECIMENTO, COM_A_MEDIDA = b8.ACONTECIMENTO, b8.COM_A_MEDIDA
BRASIL, EUA = ip.PAISES
INTERVALO = (2.5, 97.5)  # os percentis das reamostragens
RESULTADO = ficha_br.RESULTADOS / f"{ID}-v{VERSAO}.json"
CONGELADO = b8.CONGELADO.with_name("indice_de_pesos_iguais_v2.json")
INTERMEDIARIA = f"{ID}-v{VERSAO}_empresa_anos.csv"
DOCUMENTOS = {
    "pt": ficha_br.RESULTADOS / f"{ID}-v{VERSAO}.md",
    "en": ficha_br.RESULTADOS_EN / f"{ID}-v{VERSAO}.md",
}
RELATORIOS = {"pt": ficha_br.RELATORIOS / f"{ID}-v{VERSAO}.md", "en": ficha_br.RELATORIOS_EN / f"{ID}-v{VERSAO}.md"}
SIMULACAO = ficha_br.PASTA / "simulacoes" / f"{ID}-v{VERSAO}.json"  # gravada antes de rodar; o relatório a cita
CONFERENCIAS = ("entradas", "avaliadas_e_alavancagem_do_estudo_1", "contagem_dos_acontecimentos", "contagens_dos_eua",
                "conferencia_das_contas", "constantes_congeladas", "versao_1_e_regra_boba_no_brasil")  # fmt: skip


# ---- a leitura ----


def antes(com_caixa: bool) -> b8.AMais:
    """As colunas dos ingredientes antes de o negativo virar zero, das contas de uma empresa-ano (NaN onde falta)."""

    def colunas(t: ip.Contas, t1: ip.Contas, taxa: float | None) -> dict[str, float]:
        x = v2.com_sinal(t, t1, taxa, com_caixa) or {}
        valores = [x.get(k) for k in ip.INGREDIENTES]
        return {c: math.nan if v is None else v for c, v in zip(v2.ANTES, valores, strict=True)}

    return colunas


def setor_do_sic(sic: Any) -> str | None:
    """Os dois primeiros dígitos do SIC. Sem ele não há setor, e a comparação é com todas as do exercício."""
    s = e6.setor(sic)
    return None if s == "sem_setor" else s


def do_brasil(com_acontecimento: bool = True) -> pd.DataFrame:
    """As avaliadas do Brasil, com o setor da contagem. Sem `com_acontecimento` (a simulação), ele nem é lido."""
    t = b8.das_contas(reserva_br.anos_do_aprendizado(), antes(True))
    setores = gs.do_brasil()[[*CHAVE, "setor"]]
    if not set(map(tuple, t[CHAVE].to_numpy())) <= set(map(tuple, setores[CHAVE].to_numpy())):
        raise SystemExit(f"{ID}: há empresa-ano sem linha na contagem dos setores")
    t = t.merge(setores, on=CHAVE, how="left", validate="one_to_one")
    if not com_acontecimento:
        return t
    com, visivel = b8.com_o_acontecimento(t)
    if not visivel:
        raise SystemExit(f"{ID}: o total do Brasil não pode sair, e a medida depende dele")
    return com


def dos_eua(com_desfecho: bool = True) -> pd.DataFrame:
    """As avaliadas dos EUA, com o setor. Sem `com_desfecho` (a simulação), o desfecho nem é lido."""
    t = eua_008.le(com_desfecho, antes(False), ("sic",))
    return t.assign(setor=[setor_do_sic(s) for s in t.sic]).drop(columns="sic")


# ---- as conferências de antes de medir ----


def publicado_no_008() -> dict[str, Any]:
    caminho = ficha_br.RESULTADOS / f"{b8.ID}-v{b8.VERSAO}.json"
    return dict(json.loads(caminho.read_text(encoding="utf-8")))


def _medidas(t: pd.DataFrame, listas: Mapping[str, np.ndarray]) -> dict[str, v2.Medida]:
    y, visivel = t[ACONTECIMENTO].to_numpy(bool), t[COM_A_MEDIDA].to_numpy(bool)
    return {r: v2.mede(x, y, visivel, t.exercicio.to_numpy()) for r, x in listas.items()}


def confere_as_constantes(paises: Mapping[str, pd.DataFrame], indice: Mapping[str, Any]) -> list[str]:
    """O percentil 99 e o desvio-padrão, refeitos sem o acontecimento, são os do índice congelado."""
    out = []
    for p, t in paises.items():
        for k, refeita in ip.constantes(t[list(ip.INGREDIENTES)].to_numpy(float)).items():
            congelada = np.array([indice["constantes"][p][k][i] for i in ip.INGREDIENTES])
            if not np.allclose(refeita, congelada, rtol=1e-12, atol=0):
                out.append(f"as constantes refeitas ({p}, {k}) não são as do índice congelado")
    return out


def confere_antes_de_medir(
    paises: Mapping[str, pd.DataFrame], indice: Mapping[str, Any], publicado: Mapping[str, Any]
) -> list[str]:
    """As constantes são as congeladas; e a versão 1 e a regra boba acertam no Brasil o que o resultado do BR-EXP-008
    publicou. Nenhuma variante é medida aqui."""
    out = confere_as_constantes(paises, indice)
    br = paises[BRASIL]
    nota = ip.nota_congelada(br[list(ip.INGREDIENTES)].to_numpy(float), indice, BRASIL)
    minhas = _medidas(br, v2.listas(br, {v2.VERSAO_1: nota}))
    por = {c["regra"]: c for c in publicado["fora_da_dobra"]["medidas"]["celulas"]}
    total = {"empresa_anos": int(br[COM_A_MEDIDA].sum()), "eventos": int((br[COM_A_MEDIDA] & br[ACONTECIMENTO]).sum())}
    for r, nome, quem in ((v2.VERSAO_1, ip.SIMPLES, "versão 1"), (v2.BOBA, v2.BOBA, "regra boba")):
        minha = {**total, "em_alerta": minhas[r].em_alerta, "eventos_em_alerta": e1.conta(minhas[r].acertos)}
        if minha != {k: por[nome][k] for k in minha}:
            out.append(f"no Brasil, a {quem} não repete o resultado publicado do {b8.ID}")
    return out


# ---- o experimento ----


def _celula(regra: str, m: v2.Medida, companhias: int, eventos: int, dif: Sequence[float] | None) -> dict[str, Any]:
    """As contagens de uma lista. De 1 a 4 acertos (ou acontecimentos fora da lista) aparecem como "menos de 5", e o que
    os revelaria fica ausente. `dif` é a diferença de precisão para a versão 1 e o intervalo dela, se puder sair."""
    visivel = e2._visivel(m.acertos) and e2._visivel(eventos - m.acertos)
    out: dict[str, Any] = {
        "regra": regra, "companhias": companhias, "em_alerta": m.em_alerta, "acertos": e1.conta(m.acertos),
        "precisao": float(m.precisao) if visivel else None, "sorteio_acertaria": float(m.sorteio),
        "vezes_o_sorteio": float(m.vezes) if visivel else None,
    }  # fmt: skip
    if regra in v2.VARIANTES:
        out |= dict(zip(("dif_da_versao_1", "dif_de", "dif_ate"), dif if visivel and dif else (None,) * 3, strict=True))
    return out


def _do_pais(
    t: pd.DataFrame, indice: Mapping[str, Any], pais: str, reamostragens: int, semente: int
) -> tuple[dict[str, Any], dict[str, v2.Medida], pd.DataFrame]:
    """As seis listas de um país: o que sai, as medidas exatas (para a escolha e a porta) e a tabela por empresa-ano,
    sem o acontecimento."""
    notas = v2.notas(t, indice, pais)
    listas = v2.listas(t, notas)
    medidas = _medidas(t, listas)
    com, y = t[COM_A_MEDIDA].to_numpy(bool), t[ACONTECIMENTO].to_numpy(bool)
    eventos, codigo = int((com & y).sum()), t.codigo.to_numpy()
    # a precisão nas reamostragens de companhias, com as listas de verdade e o mesmo sorteio para todas
    precisoes = e3.precisoes_reamostradas(b8._amostra(t, listas), ACONTECIMENTO, reamostragens, semente)
    base = medidas[v2.VERSAO_1]
    base_visivel = e2._visivel(base.acertos) and e2._visivel(eventos - base.acertos)
    celulas = []
    for r, m in medidas.items():
        dif = None
        if base_visivel:
            de, ate = np.nanpercentile(precisoes[r] - precisoes[v2.VERSAO_1], INTERVALO)
            dif = (float(m.precisao - base.precisao), float(de), float(ate))
        celulas.append(_celula(r, m, len(set(codigo[listas[r] & com])), eventos, dif))
    sai = {
        "exercicios": [int(t.exercicio.min()), int(t.exercicio.max())], "empresa_anos": len(t),
        "companhias": int(t.codigo.nunique()), "com_a_medida": int(com.sum()), "acontecimentos": eventos,
        "sem_nota": e1.conta(int(np.isnan(notas[v2.VERSAO_1]).sum())),
        "sem_setor": e1.conta(int(t.setor.isna().sum())),
        "por_exercicio": [{"exercicio": int(a), "avaliadas": len(g), "orcamento": e3.orcamento(len(g)),
                           "com_a_medida": int(g[COM_A_MEDIDA].sum())} for a, g in t.groupby("exercicio")],
        "medidas": e3._tabela(celulas),
    }  # fmt: skip
    colunas = ["exercicio", "codigo", "setor", v2.ALAVANCAGEM, *ip.INGREDIENTES, *v2.ANTES]
    por_linha = t[colunas].assign(
        **{f"nota_{r}": n for r, n in notas.items()}, **{f"alerta_{r}": x for r, x in listas.items()}
    )
    por_linha.insert(0, "pais", pais)
    return sai, medidas, por_linha


def experimento(
    paises: Mapping[str, pd.DataFrame], indice: Mapping[str, Any], reamostragens: int, semente: int
) -> tuple[dict[str, Any], pd.DataFrame]:
    """As quatro variantes, a versão 1 e a regra boba nos dois países, a escolha e a porta. Devolve o resultado agregado
    e a tabela por empresa-ano (fora do Git)."""
    feitos = {p: _do_pais(paises[p], indice, p, reamostragens, semente) for p in ip.PAISES}
    medidas = {p: m for p, (_, m, _) in feitos.items()}
    escolhida, medias = v2.escolhe(medidas), v2.medias(medidas)
    por = {p: {c["regra"]: c for c in r["medidas"]["celulas"]} for p, (r, _, _) in feitos.items()}
    visiveis = {v: all(por[p][v]["vezes_o_sorteio"] is not None for p in ip.PAISES) for v in v2.VARIANTES}
    resultado = {
        "usa_desfecho": True, "exercicios": feitos[BRASIL][0]["exercicios"],
        "paises": {p: r for p, (r, _, _) in feitos.items()},
        "escolha": {"media_de_vezes_o_sorteio": {v: float(medias[v]) if visiveis[v] else None for v in v2.VARIANTES},
                    "escolhida": escolhida},
        "porta": v2.porta(medidas, escolhida),
    }  # fmt: skip
    return resultado, pd.concat([x for _, _, x in feitos.values()], ignore_index=True)


def a_congelar(variante: str, paises: Mapping[str, pd.DataFrame]) -> dict[str, Any]:
    """A fórmula da escolhida: o que basta para refazer a nota e a lista dela, sem olhar de novo para estes dados."""
    f = v2.formula(variante, paises)
    mudancas = set(f["mudancas"])
    regras = ["os seis ingredientes são os do BR-EXP-008, em parte do ativo médio, antes de o negativo virar zero"]
    if v2.SETOR in mudancas:
        regras.append(
            f"de cada ingrediente sai a mediana das avaliadas do mesmo setor e exercício, com pelo menos "
            f"{v2.MINIMO_DO_GRUPO} companhias com o ingrediente; senão, ou sem setor, a de todas as avaliadas do "
            "exercício no país"
        )
    regras.append("o negativo vira zero; o ingrediente sem a conta vale zero e fica fora da mediana")
    if v2.COM_ALAVANCAGEM in mudancas:
        regras.append("a alavancagem é o sétimo item; sem ela, o item vale zero")
    if v2.FILA in mudancas:
        regras.append("cada item vira a posição dele na fila do exercício no país, de 0 a 1: a parte das empresa-anos "
                      "com valor menor, mais metade das que têm o mesmo valor")  # fmt: skip
    else:
        regras.append("cada item é limitado ao percentil 99 e dividido pelo desvio-padrão do país (constantes)")
    regras += [
        "a nota é a soma dos itens, cada um com o peso 1; sem lucro líquido, caixa operacional ou ativo, não há nota",
        "a lista de cada exercício e país são as ⌈10% × n⌉ de maior nota, com n = as avaliadas; no empate, a maior "
        "alavancagem e, depois, o menor código da CVM ou o menor CIK",
    ]
    return {
        "id": ID, "versao_da_ficha": VERSAO,
        "o_que_e": "a fórmula do índice de pesos iguais, versão 2, escolhida e congelada pelo BR-EXP-009; nada foi "
        "medido com ela depois da escolha",
        "exercicios_da_escolha": {p: [int(t.exercicio.min()), int(t.exercicio.max())] for p, t in paises.items()},
        **f, "peso_de_cada_item": 1, "regras": regras,
        "codigo": "chiocca/laboratorio/brasil/indice_v2.py (com_sinal, formula e nota_da_formula)",
    }  # fmt: skip


# ---- a execução ----


def _para(problemas: Sequence[str]) -> None:
    if problemas:
        raise SystemExit(f"{ID}: uma conferência não bateu; nada é medido: {'; '.join(problemas)}")


def _caminho(p: Path) -> str:
    return p.relative_to(RAIZ).as_posix()


def rodar(caminho_ficha: Path) -> int:
    inicio = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    ficha = registro.le(caminho_ficha)
    entradas = ficha_br.entradas_vigentes(ficha)
    if problemas := b8.confere_entradas(entradas):
        raise SystemExit(f"{ID}: as entradas locais não têm os SHA-256 da ficha; nada é lido: {problemas}")
    for p in (RESULTADO, CONGELADO):
        if p.exists():
            raise SystemExit(f"{ID}: {_caminho(p)} já existe; a ficha roda uma vez só")
    indice = reserva_br.le_indice_congelado()
    paises = {BRASIL: do_brasil(), EUA: dos_eua()}
    _para(b8.confere_a_conferencia(registro.le(b8.CONFERENCIA), paises[BRASIL], paises[EUA]))
    _para(confere_antes_de_medir(paises, indice, publicado_no_008()))
    semente, reamostragens = int(ficha["semente"]), int(ficha["reamostragens"])
    medido, por_empresa_ano = experimento(paises, indice, reamostragens, semente)
    resultado: dict[str, Any] = {"id": ID, "versao_da_ficha": VERSAO, "rotulo": ficha["rotulo"], **medido}
    resultado["conferencias"] = dict.fromkeys(CONFERENCIAS, "bate")
    formula = a_congelar(medido["escolha"]["escolhida"], paises) if medido["porta"]["passa"] else None
    if problemas := saida.problemas(resultado) + saida.problemas(formula or {}):
        raise SystemExit(f"{ID}: o resultado não pode ser publicado: {'; '.join(problemas)}")
    saida.grava_intermediario(por_empresa_ano, INTERMEDIARIA)
    resultado["formula_congelada"] = None
    if formula:
        congelada = saida.grava(formula, CONGELADO)
        resultado["formula_congelada"] = {"arquivo": _caminho(congelada), "sha256": procedencia.sha256(congelada)}
    resultado["execucao"] = e1._execucao(inicio, semente, reamostragens,
                                         {k: {"sha256": v} for k, v in entradas.items()})  # fmt: skip
    destino = saida.grava(resultado, RESULTADO)
    gera_documentos()
    print(f"{ID}: resultado gravado em {_caminho(destino)}")
    return 0


# ---- os documentos gerados do resultado (PT e EN) ----


def relatorio(res: Mapping[str, Any], lang: str) -> str:
    """O relatório curto, escrito depois do resultado, com os números do JSON dele e da simulação feita antes.
    As afirmações que não são só números são conferidas neles (`premissas_da_leitura`)."""
    from chiocca.laboratorio.brasil import br_exp_009_textos as textos

    sim = registro.le(SIMULACAO)
    if falhas := textos.premissas_da_leitura(res, sim):
        raise ValueError("a leitura do relatório não vale para este resultado: " + "; ".join(falhas))
    return textos.relatorio(res, sim, lang)


def gera_documentos(relatorio_curto: bool = False) -> list[Path]:
    from chiocca.laboratorio.brasil import br_exp_009_textos as textos

    res = json.loads(RESULTADO.read_text(encoding="utf-8"))
    feitos = [saida.grava_documento(textos.documento(res, lang), destino) for lang, destino in DOCUMENTOS.items()]
    if relatorio_curto:
        feitos += [saida.grava_documento(relatorio(res, lang), destino) for lang, destino in RELATORIOS.items()]
    return feitos


if __name__ == "__main__":
    if sys.argv[1:] == ["--documentos"]:
        for p in gera_documentos(relatorio_curto=True):
            print(p.relative_to(RAIZ))
    else:
        print(__doc__)
