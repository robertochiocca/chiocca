"""BR-EXP-008: o índice de pesos aprendidos (docs/laboratorio/brasil/BR-EXP-008-v1.json, desenho aprovado por Roberto
em 25/12/2026). Exploratório, não registrado. Só aprende, não mede: nada de 2017 em diante é lido com o acontecimento.

A ordem:
1. antes da ficha, a conferência das contas (`--conferencia`): em quantas empresa-anos avaliadas falta cada conta na
   DFP de 2010 a 2022, a repetição entre os ingredientes nos anos do aprendizado e em quantas cada ingrediente conta
   zero por falta de conta. Nenhum acontecimento é lido. O arquivo é
   docs/laboratorio/brasil/conferencias/BR-EXP-008-v1.json;
2. a execução (`rodar`): as entradas pelo SHA-256; as avaliadas e a alavancagem são as do estudo 1; os acontecimentos,
   os das contagens públicas; as contas, as da conferência. Depois, os pesos dos dois países
   (`indice_de_pesos.aprende`), as listas de 10% fora da dobra no Brasil, e a porta;
3. os pesos e as constantes ficam congelados em docs/laboratorio/brasil/congelados/indice_de_pesos_aprendidos.json, com
   o SHA-256 no resultado.

Os dados chegam só pelas reservas do laboratório (`reserva_br` e, nos EUA, `eua.para_o_br_exp_008`). A conta do modelo
está em `indice_de_pesos`.

Uso: python -m chiocca.laboratorio.brasil.br_exp_008 --conferencia
     python -m chiocca.laboratorio.brasil BR-EXP-008 --versao 1 --rodar
     python -m chiocca.laboratorio.brasil.br_exp_008 --documentos
"""

from __future__ import annotations

import itertools
import json
import sys
from collections.abc import Callable, Iterable, Mapping, Sequence
from datetime import datetime, timezone
from fractions import Fraction
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from chiocca import cdi, variaveis
from chiocca.base import RAIZ
from chiocca.laboratorio import ficha_br, procedencia, registro, reserva_br, saida
from chiocca.laboratorio.brasil import br_exp_001 as e1
from chiocca.laboratorio.brasil import br_exp_002 as e2
from chiocca.laboratorio.brasil import br_exp_003 as e3
from chiocca.laboratorio.brasil import indice_de_pesos as ip
from chiocca.laboratorio.brasil import medida_unica as mu
from chiocca.laboratorio.eua import para_o_br_exp_008 as eua_008

ID, VERSAO = "BR-EXP-008", 1
CHAVE = e1.CHAVE
ACONTECIMENTO, COM_A_MEDIDA = "acontecimento", "com_a_medida"
NOS_DOIS = ("ativo_total", "caixa_equivalentes", "aplicacoes_financeiras", "contas_a_receber", "estoques",
            "fornecedores", "emprestimos_cp", "emprestimos_lp", "receita_liquida", "custo_vendas")  # fmt: skip
SO_EM_T = ("receitas_financeiras", "despesas_financeiras", "lucro_liquido", "caixa_operacional")
CONTAS_LIDAS = (*NOS_DOIS, *SO_EM_T)
COBERTURA = range(2010, 2023)
CONFERENCIA = ficha_br.PASTA / "conferencias" / f"{ID}-v{VERSAO}.json"
CONGELADO = reserva_br.INDICE_CONGELADO  # fora da pasta das fichas, em que todo JSON é lido como ficha
INTERMEDIARIA = f"{ID}-v{VERSAO}_empresa_anos.csv"
DOCUMENTOS = {
    "pt": ficha_br.RESULTADOS / f"{ID}-v{VERSAO}.md",
    "en": ficha_br.RESULTADOS_EN / f"{ID}-v{VERSAO}.md",
}
RELATORIOS = {"pt": ficha_br.RELATORIOS / f"{ID}-v{VERSAO}.md", "en": ficha_br.RELATORIOS_EN / f"{ID}-v{VERSAO}.md"}
BRASIL, EUA = ip.PAISES
AMais = Callable[[ip.Contas, ip.Contas, float | None], Mapping[str, float]]  # colunas a mais, das mesmas contas


# ---- as linhas do Brasil ----


def linhas(eas: Mapping[tuple[int, str, str], e1.EmpresaAno], a_mais: AMais | None = None) -> pd.DataFrame:
    """Uma linha por empresa-ano: os seis ingredientes (NaN sem valor), o sétimo item, os que contam zero por falta e as
    contas que faltam. Com `a_mais` (o BR-EXP-009), também as colunas que ele tira das mesmas contas."""
    out = []
    for (ano, cd, fim), e in eas.items():
        x = ip.ingredientes(e.t, e.t1, e.taxa_cdi)
        out.append({
            "exercicio": ano, "cd_cvm": cd, "dt_refer": fim, "codigo": int(cd),
            **(x or dict.fromkeys(ip.INGREDIENTES)), ip.SETIMO: ip.setimo(e.t, e.t1) if x else None,
            **{f"falta_{k}": v for k, v in ip.faltas(e.t, e.t1, e.taxa_cdi).items()},
            **{f"sem_{c}": e.t[c] is None for c in CONTAS_LIDAS},
            **{f"sem_{c}_1": e.t1[c] is None for c in NOS_DOIS},
            **(a_mais(e.t, e.t1, e.taxa_cdi) if a_mais else {}),
        })  # fmt: skip
    return pd.DataFrame(out).astype({k: float for k in (*ip.INGREDIENTES, ip.SETIMO)})


def confere_as_avaliadas(do_estudo_1: pd.Series, refeita: pd.Series) -> list[str]:
    """As empresa-anos lidas são as avaliadas do estudo 1, e a alavancagem refeita das contas lidas é a dele."""
    if set(do_estudo_1.index) != set(refeita.index):
        return ["as empresa-anos lidas não são as avaliadas do estudo 1"]
    minha = refeita.reindex(do_estudo_1.index).to_numpy(float)
    if not np.array_equal(minha, do_estudo_1.to_numpy(float), equal_nan=True):
        return ["a alavancagem refeita das contas lidas não é a do estudo 1"]
    return []


def das_contas(anos: Iterable[int], a_mais: AMais | None = None) -> pd.DataFrame:
    """As avaliadas dos exercícios dados, na ordem da companhia e da data, com o que sai das contas da DFP do exercício
    (as de t e as de t−1) e a alavancagem. Nenhum acontecimento é lido."""
    s = reserva_br.le_sinais_do_estudo_1()
    s = s.iloc[e1.universo_da_ficha(s)]
    dele = s[s.exercicio.isin(list(anos))].set_index(CHAVE).alavancagem.astype(float)
    meta = reserva_br.le_empresa_ano()
    meta = meta[pd.MultiIndex.from_frame(meta[CHAVE]).isin(dele.index)]
    eas: dict[tuple[int, str, str], e1.EmpresaAno] = {}
    refeita: dict[tuple[int, str, str], float | None] = {}
    for ano, m in meta.groupby("exercicio"):
        por = {k: g for k, g in reserva_br.le_contas(int(ano), m).groupby(["cd_cvm", "dt_refer"])}
        for e in m.itertuples():
            contas, chave = por[e.cd_cvm, e.dt_refer], (int(ano), str(e.cd_cvm), str(e.dt_refer))
            eas[chave] = e1.EmpresaAno(
                variaveis.le_ordem(contas, variaveis.ULTIMO).valores,
                variaveis.le_ordem(contas, variaveis.PENULTIMO).valores,
                cdi.medio(chave[2]),
            )
            refeita[chave] = variaveis.alavancagem(contas).valor
    _para(confere_as_avaliadas(dele, pd.Series(refeita, dtype=float).rename_axis(CHAVE)))
    t = linhas(eas, a_mais).merge(dele.reset_index(), on=CHAVE, how="left", validate="one_to_one")
    return t.sort_values(["codigo", "dt_refer"], kind="stable").reset_index(drop=True)


def com_o_acontecimento(contas: pd.DataFrame) -> tuple[pd.DataFrame, bool]:
    """As avaliadas dos exercícios do aprendizado, com o acontecimento, e se o total dele pode sair (a máscara)."""
    y, publicado = reserva_br.le_aprendizado()
    y = y[CHAVE].assign(**{ACONTECIMENTO: y["aprendizado"], COM_A_MEDIDA: y["com_um_dos_dois"]})
    if set(map(tuple, y[CHAVE].to_numpy())) != set(map(tuple, contas[CHAVE].to_numpy())):
        raise SystemExit(f"{ID}: as empresa-anos dos acontecimentos não são as avaliadas das contas")
    (periodo,) = publicado["periodos"].values()
    return contas.merge(y, on=CHAVE, how="left", validate="one_to_one"), isinstance(periodo["acontecimentos"], int)


def brasil() -> tuple[pd.DataFrame, bool]:
    return com_o_acontecimento(das_contas(reserva_br.anos_do_aprendizado()))


# ---- a conferência de antes de aprender ----


def cobertura_das_contas(t: pd.DataFrame) -> dict[str, Any]:
    """Em quantas empresa-anos falta cada conta, em t e, nas que também entram por t−1, em t−1."""
    sem = {c: {"t": e1.conta(int(t[f"sem_{c}"].sum()))} for c in CONTAS_LIDAS}
    for c in NOS_DOIS:
        sem[c]["t_menos_1"] = e1.conta(int(t[f"sem_{c}_1"].sum()))
    return {"exercicios": [int(t.exercicio.min()), int(t.exercicio.max())], "empresa_anos": len(t), "sem_a_conta": sem}


def repeticao(t: pd.DataFrame) -> dict[str, Any]:
    """A correlação entre cada dois ingredientes: a de Pearson nos valores limitados ao percentil 99, como o modelo os
    usa, e a de Spearman. O ingrediente que é zero para todos não entra."""
    com = t[t[ip.JUROS].notna()]
    x = com[list(ip.INGREDIENTES)].to_numpy(float)
    limitado = pd.DataFrame(np.minimum(x, ip.constantes(x)["percentil_99"]), columns=list(ip.INGREDIENTES))
    postos = com[list(ip.INGREDIENTES)].rank()
    usam = [k for k in ip.INGREDIENTES if limitado[k].std() > 0]
    pares = [{"par": [a, b], "pearson": float(np.corrcoef(limitado[a], limitado[b])[0, 1]),
              "spearman": float(np.corrcoef(postos[a], postos[b])[0, 1])}
             for a, b in itertools.combinations(usam, 2)]  # fmt: skip
    maior = {m: max(pares, key=lambda p, m=m: p[m]) for m in ("pearson", "spearman")}  # type: ignore[misc]
    return {"exercicios": [int(t.exercicio.min()), int(t.exercicio.max())], "empresa_anos": len(com), "pares": pares,
            "maior": {m: {"par": p["par"], "valor": p[m]} for m, p in maior.items()}}  # fmt: skip


def ingredientes_que_contam(t: pd.DataFrame) -> dict[str, Any]:
    """Quantas empresa-anos não têm valor e, em cada ingrediente, em quantas ele conta zero porque falta uma conta ou o
    divisor é zero, e em quantas está acima de zero."""
    com = t[t[ip.JUROS].notna()]
    por = {k: {"zero_por_falta": e1.conta(int(com[f"falta_{k}"].sum())),
               "acima_de_zero": e1.conta(int((com[k] > 0).sum()))} for k in ip.INGREDIENTES}  # fmt: skip
    return {"exercicios": [int(t.exercicio.min()), int(t.exercicio.max())], "empresa_anos": len(t),
            "sem_valor": e1.conta(len(t) - len(com)), "por_ingrediente": por}  # fmt: skip


def confere_a_conferencia(feita: Mapping[str, Any], br: pd.DataFrame, eua: pd.DataFrame) -> list[str]:
    """As contas da execução são as da conferência de antes da ficha."""
    agora = {"ingredientes": {BRASIL: ingredientes_que_contam(br), EUA: ingredientes_que_contam(eua)},
             "repeticao": repeticao(br)}  # fmt: skip
    if json.loads(json.dumps(agora)) != {k: feita[k] for k in agora}:
        return ["os ingredientes não são os da conferência gravada antes da ficha"]
    return []


def grava_a_conferencia() -> Path:
    """A conferência das contas, sem ler nenhum acontecimento; recusa se já estiver gravada."""
    inicio = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    todas = das_contas(COBERTURA)
    br = todas[todas.exercicio.isin(reserva_br.anos_do_aprendizado())]
    eua = eua_008.le(com_desfecho=False)
    feita = {
        "id": ID, "versao_da_ficha": VERSAO, "usa_desfecho": False,
        "gerado_por": "python -m chiocca.laboratorio.brasil.br_exp_008 --conferencia", "inicio": inicio,
        "cobertura_das_contas": cobertura_das_contas(todas), "repeticao": repeticao(br),
        "ingredientes": {BRASIL: ingredientes_que_contam(br), EUA: ingredientes_que_contam(eua)},
    }  # fmt: skip
    return saida.grava(feita, CONFERENCIA)


# ---- o aprendizado e a porta ----


def _do_pais(t: pd.DataFrame, colunas: Sequence[str]) -> dict[str, np.ndarray]:
    return {"codigo": t.codigo.to_numpy(np.int64), "exercicio": t.exercicio.to_numpy(np.int64),
            "x": t[list(colunas)].to_numpy(float), "alavancagem": t.alavancagem.to_numpy(float),
            "com_a_medida": t[COM_A_MEDIDA].to_numpy(bool), "y": t[ACONTECIMENTO].to_numpy(bool)}  # fmt: skip


def _amostra(t: pd.DataFrame, alertas: Mapping[str, np.ndarray]) -> e2.Amostra:
    """As empresa-anos do Brasil em que dá para ver o acontecimento, já na ordem da companhia e da data."""
    com = t[COM_A_MEDIDA].to_numpy(bool)
    s = t[com]
    cd = s.codigo.to_numpy(np.int64)
    inicio = np.flatnonzero(np.r_[True, cd[1:] != cd[:-1]])
    if len(set(cd[inicio].tolist())) != len(inicio):
        raise ValueError("as empresa-anos de uma companhia não estão juntas")
    return e2.Amostra(ex=s.exercicio.to_numpy(np.int64), alav=s.alavancagem.to_numpy(float),
                      regras={r: a[com] for r, a in alertas.items()},
                      desfechos={ACONTECIMENTO: s[ACONTECIMENTO].to_numpy(bool)},
                      inicio=inicio, tamanho=np.diff(np.r_[inicio, len(cd)]))  # fmt: skip


def _precisao(a: e2.Amostra, regra: str) -> Fraction:
    p = e3.precisao(a.regras[regra], a.desfechos[ACONTECIMENTO])
    if p is None:
        raise ValueError(f"{regra}: nenhuma empresa-ano em alerta deixa ver o acontecimento")
    return p


def _pais(t: pd.DataFrame, d: Mapping[str, np.ndarray], i: int, total_visivel: bool) -> dict[str, Any]:
    """Quem entrou no aprendizado. O total de acontecimentos só sai se não mostrar, por diferença, de 1 a 4."""
    usa = d["usa"][d["pais"] == i]
    com, y = t[COM_A_MEDIDA].to_numpy(bool), t[ACONTECIMENTO].to_numpy(bool)
    todos, nas_usadas = int((com & y).sum()), int((usa & y).sum())
    mostra = total_visivel and not 0 < todos - nas_usadas < e1.MINIMO
    return {"exercicios": [int(t.exercicio.min()), int(t.exercicio.max())], "empresa_anos": len(t),
            "companhias": int(t.codigo.nunique()), "com_a_medida": int(com.sum()), "no_aprendizado": int(usa.sum()),
            "acontecimentos": e1.conta(nas_usadas) if mostra else None,
            "peso_de_cada_uma": float(d["peso"][d["pais"] == i].max())}  # fmt: skip


def _por_ingrediente(valores: np.ndarray, nomes: Sequence[str] = ip.INGREDIENTES) -> dict[str, float]:
    return {k: float(v) for k, v in zip(nomes, valores, strict=True)}


def experimento(
    br: pd.DataFrame, eua: pd.DataFrame, semente: int, total_visivel: bool = True
) -> tuple[dict[str, Any], dict[str, Any], pd.DataFrame]:
    """O aprendizado, a porta e a descrição do sétimo item. Devolve o resultado agregado, o índice a congelar e a tabela
    do Brasil por empresa-ano, sem o acontecimento (fora do Git)."""
    d = ip.junta({BRASIL: _do_pais(br, ip.INGREDIENTES), EUA: _do_pais(eua, ip.INGREDIENTES)}, semente)
    a = ip.aprende(d)
    aqui = d["pais"] == 0
    notas = {ip.APRENDIDA: a["nota_fora_da_dobra"][aqui], ip.SIMPLES: ip.nota(d["z"][aqui], ip.PESOS_IGUAIS)}
    ex, alav, codigo = (d[k][aqui] for k in ("exercicio", "alavancagem", "codigo"))
    alertas = {r: mu.no_orcamento(ex, [n, alav], codigo) for r, n in notas.items()}
    alertas[mu.BOBA] = mu.no_orcamento(ex, [alav], codigo)

    com_setimo = (*ip.INGREDIENTES, ip.SETIMO)
    d7 = ip.junta({BRASIL: _do_pais(br, com_setimo), EUA: _do_pais(eua, com_setimo)}, semente)
    a7 = ip.aprende(d7)
    com_o_setimo = "aprendida_com_o_setimo"
    alerta_7 = mu.no_orcamento(ex, [a7["nota_fora_da_dobra"][aqui], alav], codigo)

    am = _amostra(br, {**alertas, com_o_setimo: alerta_7})
    y = am.desfechos[ACONTECIMENTO]
    porta = ip.porta({r: _precisao(am, r) for r in notas}, _precisao(am, mu.BOBA), Fraction(int(y.sum()), len(y)))
    pesos = {ip.APRENDIDA: _por_ingrediente(a["pesos"]), ip.SIMPLES: _por_ingrediente(ip.PESOS_IGUAIS)}
    constantes = {p: {k: _por_ingrediente(v) for k, v in c.items()} for p, c in d["constantes"].items()}
    anos = {p: [int(t.exercicio.min()), int(t.exercicio.max())] for p, t in ((BRASIL, br), (EUA, eua))}
    por_exercicio = [{"exercicio": int(n), "avaliadas": len(g), "orcamento": e3.orcamento(len(g)),
                      "com_a_medida": int(g[COM_A_MEDIDA].sum())} for n, g in br.groupby("exercicio")]  # fmt: skip
    celulas = [e3.celula(am, r, ACONTECIMENTO, total_visivel) for r in alertas]
    resultado = {
        "usa_desfecho": True, "exercicios": anos[BRASIL], "sem_2012": 2012 not in set(br.exercicio),
        "aprendizado": {
            "paises": {BRASIL: _pais(br, d, 0, total_visivel), EUA: _pais(eua, d, 1, True)},
            "por_exercicio_no_brasil": por_exercicio,
            "ingredientes": {BRASIL: ingredientes_que_contam(br), EUA: ingredientes_que_contam(eua)},
            "validacao": a["validacao"], "lambda": a["lambda"], "violacao": a["violacao"],
            "pesos": pesos, "constantes": constantes,
            "pesos_por_dobra": [_por_ingrediente(p) for p in a["pesos_por_dobra"]],
        },
        "fora_da_dobra": {"exercicios": anos[BRASIL], "medidas": e3._tabela(celulas)},
        "porta": porta,
        "setimo_item": {
            "perda_media_sem": min(v["perda_media"] for v in a["validacao"]),
            "perda_media_com": min(v["perda_media"] for v in a7["validacao"]),
            "lambda": a7["lambda"], "pesos": _por_ingrediente(a7["pesos"], com_setimo),
            "medidas": e3._tabela([e3.celula(am, com_o_setimo, ACONTECIMENTO, total_visivel)]),
        },
    }  # fmt: skip
    indice = {
        "id": ID, "versao_da_ficha": VERSAO,
        "o_que_e": "os pesos e as constantes do índice de pesos aprendidos, congelados antes de qualquer medida "
        "(BR-EXP-008); a nota é a soma, nos seis ingredientes, de peso × min(valor, percentil 99) ÷ desvio-padrão",
        "segue": porta["segue"], "passou_pela_porta": porta["passa"], "anos_do_aprendizado": anos, "semente": semente,
        "lambda": a["lambda"], "ingredientes": list(ip.INGREDIENTES), "pesos": pesos, "constantes": constantes,
    }  # fmt: skip
    por_linha = br.drop(columns=[ACONTECIMENTO, COM_A_MEDIDA]).assign(
        dobra=d["dobra"][aqui], **{f"nota_{r}": n for r, n in notas.items()},
        **{f"alerta_{r}": v for r, v in alertas.items()},
    )  # fmt: skip
    return resultado, indice, por_linha


# ---- a execução ----


def _para(problemas: Sequence[str]) -> None:
    if problemas:
        raise SystemExit(f"{ID}: uma conferência não bateu; nada é aprendido: {'; '.join(problemas)}")


def confere_entradas(entradas: Mapping[str, str]) -> list[str]:
    """As do Brasil, pelo arquivo local; as dos EUA, pelo registro delas (os arquivos são conferidos na leitura, pela
    reserva dos EUA)."""
    dos_eua = {k: v for k, v in entradas.items() if k in ficha_br.DOS_EUA}
    outras = [f"{k} não tem o SHA-256 registrado" for k, v in dos_eua.items() if procedencia.sha_registrado(k) != v]
    return reserva_br.confere_entradas({k: v for k, v in entradas.items() if k not in dos_eua}) + outras


def rodar(caminho_ficha: Path) -> int:
    inicio = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    ficha = registro.le(caminho_ficha)
    entradas = ficha_br.entradas_vigentes(ficha)
    if problemas := confere_entradas(entradas):
        raise SystemExit(f"{ID}: as entradas locais não têm os SHA-256 da ficha; nada é lido: {problemas}")
    if CONGELADO.exists():
        raise SystemExit(f"{ID}: o índice já está congelado em {CONGELADO.relative_to(RAIZ)}")
    semente = int(ficha["semente"])
    (br, visivel), eua = brasil(), eua_008.le()
    _para(confere_a_conferencia(registro.le(CONFERENCIA), br, eua))
    medido, indice, por_empresa_ano = experimento(br, eua, semente, visivel)
    resultado: dict[str, Any] = {"id": ID, "versao_da_ficha": VERSAO, "rotulo": ficha["rotulo"], **medido}
    resultado["conferencias"] = {k: "bate" for k in ("entradas", "avaliadas_e_alavancagem_do_estudo_1",
                                 "contagem_dos_acontecimentos", "contagens_dos_eua",
                                 "conferencia_das_contas")}  # fmt: skip
    _para(saida.problemas(resultado) + saida.problemas(indice))
    saida.grava_intermediario(por_empresa_ano, INTERMEDIARIA)
    congelado = saida.grava(indice, CONGELADO)
    resultado["indice_congelado"] = {"arquivo": congelado.relative_to(RAIZ).as_posix(),
                                     "sha256": procedencia.sha256(congelado)}  # fmt: skip
    resultado["execucao"] = e1._execucao(inicio, semente, 0, {k: {"sha256": v} for k, v in entradas.items()})
    destino = saida.grava(resultado, ficha_br.resultado_de(ficha))
    gera_documentos(relatorio_curto=False)
    print(f"{ID}: resultado gravado em {destino.relative_to(RAIZ)}")
    return 0


# ---- os documentos gerados do resultado (PT e EN) ----


def documento(res: Mapping[str, Any], lang: str) -> str:
    from chiocca.laboratorio.brasil import br_exp_008_textos as textos

    return textos.documento(res, lang)


def relatorio(res: Mapping[str, Any], lang: str) -> str:
    """O relatório curto, escrito depois do resultado, com os números do JSON.
    As afirmações que não são só números são conferidas no resultado (`premissas_da_leitura`)."""
    from chiocca.laboratorio.brasil import br_exp_008_textos as textos

    if falhas := textos.premissas_da_leitura(res):
        raise ValueError("a leitura do relatório não vale para este resultado: " + "; ".join(falhas))
    return textos.relatorio(res, lang)


def gera_documentos(relatorio_curto: bool = True) -> list[Path]:
    res = json.loads((ficha_br.RESULTADOS / f"{ID}-v{VERSAO}.json").read_text(encoding="utf-8"))
    feitos = [saida.grava_documento(documento(res, lang), destino) for lang, destino in DOCUMENTOS.items()]
    if relatorio_curto:
        feitos += [saida.grava_documento(relatorio(res, lang), destino) for lang, destino in RELATORIOS.items()]
    return feitos


if __name__ == "__main__":
    if sys.argv[1:] == ["--conferencia"]:
        print(grava_a_conferencia().relative_to(RAIZ))
    elif sys.argv[1:] == ["--documentos"]:
        for p in gera_documentos():
            print(p.relative_to(RAIZ))
    else:
        print(__doc__)
