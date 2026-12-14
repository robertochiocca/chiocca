"""O dimensionamento do achado EUA-19 no estudo registrado (aprovado por Roberto em 13/12/2026, como dimensionamento do
achado, não como experimento do laboratório): a contagem da emenda parcial (`chiocca.eua.emenda_parcial`) nos exercícios
de 2011 a 2024.

Escopo aprovado: o `sub.txt` e o `num.txt` dos 68 trimestres já baixados, conferidos pelo manifesto antes de qualquer
leitura, e, desde a resposta de Roberto da noite de 13/12/2026, o `pre.txt` dos mesmos zips só para os 10-K originais
das empresa-anos cuja versão usada é uma 10-K/A; nenhum desfecho, nenhuma DR, só agregados por exercício, com a máscara
de "menos de 5" (de 1 a 4 empresa-anos; o zero fica 0). A tabela registrada (`resultados/eua/empresa_anos.csv.gz`) é
lida sem a coluna do desfecho, só para a situação pela versão usada, para conferir a leitura e para o denominador (as
avaliadas pelo v1 de cada exercício).

A contagem tem duas passadas:

- a primeira, sem o `pre.txt`: pela versão usada, a situação vem da tabela registrada; a lida aqui
  (`emenda_parcial.compara`, com as entregas lidas do `num.txt` como em `estudo.le_trimestre`) tem de bater com ela nas
  exclusões (1) a (4), nas contas que levam à (4) e na avaliação do v1, e a não financeira sem sinal do v1 lida aqui na
  (5) só pode estar na (5) ou avaliada só pelo Benford na tabela; senão, nada é gravado. Pela versão original, as
  exclusões (1) a (4), a avaliação do v1 e as contas que faltam são exatas; a não financeira sem sinal do v1 está na (5)
  se não for elegível ao Benford (pelo menos `MINIMO_DO_BENFORD` números), o que só o `pre.txt` diz. Com menos de 20
  valores próprios em dólar, diferentes de zero, na data de referência (o teto dos números do Benford:
  `mapa.numeros_do_benford` com todas as tags tomadas como do balanço), ela não é elegível; com 20 ou mais, fica
  indeterminada, e a primeira passada dá os dois limites (`limite_inferior` e `limite_superior`), guardados no
  resultado como o que se sabia antes do `pre.txt`;
- a segunda lê o `num.txt` e o `pre.txt` só dos 10-K originais, como `estudo.le_trimestre` (as demonstrações em que
  cada número aparece), e refaz a comparação com os números do Benford deles: a situação pela original fica exata. Só
  a situação de uma original indeterminada pode mudar, da (5) para avaliada só pelo Benford; qualquer outra diferença
  para a primeira passada para a contagem.

A regra de Roberto: se a contagem mostrar que mais de 1% das empresa-anos avaliadas pelo v1 de algum exercício mudaria
de situação nas exclusões (4) ou (5), isso é registrado no achado (`acima_de_1_por_cento`; pela resposta da noite de
13/12/2026, a decisão de 13/12 já cobre esse caso).

Desde a decisão de Roberto de 14/12/2026, a contagem também diz quantas empresa-anos são avaliáveis pelo v1 por uma
versão e não pela outra (`avaliada_v1`, as que sairiam e as que entrariam da amostra das três perguntas da
confirmação), quantas dessas não mudam na (4) nem na (5), e quantas mudam em alguma das três; a mesma regra de 1% vale
para estas (`acima_de_1_por_cento_4_5_ou_v1`). A avaliação do v1 não depende do `pre.txt`: é a mesma no número exato e
nos dois limites. O JSON já gravado só é refeito com `--refaz`, e só se todos os números que ele tinha continuarem
iguais (`contem`).

Uso: python -m chiocca.eua.contagem_eua_19   (grava docs/auditoria/contagem_eua_19.json; só agregados)
"""

from __future__ import annotations

import argparse
import io
import json
import zipfile
from collections.abc import Iterable, Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

from chiocca.base import RAIZ
from chiocca.eua import emenda_parcial, estudo, fsds, mapa, sec

SAIDA = RAIZ / "docs" / "auditoria" / "contagem_eua_19.json"
MINIMO_DO_BENFORD = 20  # o mínimo de números do Benford do v2 (o teste confere com o do motor congelado)
LIMITE = 0.01  # a regra de Roberto de 13/12/2026: mais de 1% das avaliadas pelo v1 de algum exercício
MINIMO = 5
MENOS_DE_5 = "menos de 5"
CODIGO = ("chiocca/eua/contagem_eua_19.py", "chiocca/eua/emenda_parcial.py")  # o SHA-256 de cada um vai no resultado
COLUNAS_DA_TABELA = ["cd_cvm", "dt_refer", "exercicio", "versao", "form", "amostra", "avaliada", "avaliada_v2"]


def conta(n: int) -> int | str:
    """A máscara: de 1 a 4 empresa-anos aparecem como "menos de 5"; o zero fica 0 (a mesma regra da confirmação)."""
    return int(n) if n == 0 or n >= MINIMO else MENOS_DE_5


def fracao(numerador: int, denominador: int) -> float | None:
    """A fração publicada; ausente sem denominador ou com o numerador de 1 a 4, que aparece como "menos de 5"."""
    return None if denominador == 0 or 0 < numerador < MINIMO else numerador / denominador


# ---- a leitura: só o sub.txt e o num.txt ----


def confere_trimestres(pasta: Path = fsds.PASTA, manifesto: Path = sec.MANIFESTO,
                       trimestres: Sequence[str] = fsds.TRIMESTRES) -> int:  # fmt: skip
    """O SHA-256 de cada trimestre contra o manifesto do estudo, antes de qualquer leitura; para com erro se faltar um
    trimestre no manifesto ou na pasta, ou se um SHA-256 não bater."""
    registrados = {r["arquivo"]: r["sha256"] for r in sec.le_manifesto(manifesto)}
    for q in trimestres:
        chave, caminho = f"fsds/{q}.zip", pasta / f"{q}.zip"
        if chave not in registrados or not caminho.exists():
            raise SystemExit(f"contagem do EUA-19: {chave} fora do manifesto ou da pasta")
        if sec.sha256(caminho) != registrados[chave]:
            raise SystemExit(f"contagem do EUA-19: {chave} com SHA-256 diferente do manifesto")
    return len(trimestres)


def le_sub(caminho: Path, exercicios: range = estudo.EXERCICIOS) -> pd.DataFrame:
    """Os 10-K e 10-K/A de um trimestre com data de referência nos exercícios, como em `estudo.le_trimestre`."""
    with zipfile.ZipFile(caminho) as z:
        sub = pd.read_csv(io.BytesIO(z.read("sub.txt")), sep="\t", dtype=str, keep_default_na=False)
    fsds.exige(sub.columns, estudo.COLUNAS_SUB, f"{caminho.name}/sub.txt")
    return estudo.do_exercicio(sub, exercicios)


def chaves_com_emenda(sub: pd.DataFrame) -> set[tuple[str, str]]:
    """As empresa-anos (CIK e data de referência) com um 10-K original e pelo menos uma 10-K/A: as únicas em que a
    versão usada pode ser uma 10-K/A."""
    forms = sub.groupby(["cik", "period"]).form.agg(set)
    return {k for k, f in forms.items() if emenda_parcial.ORIGINAL in f and emenda_parcial.EMENDA in f}


def le_num(caminho: Path, sub: pd.DataFrame, bloco: int = 1_000_000, com_pre: bool = False
           ) -> tuple[estudo.Entregas, dict[str, int]]:  # fmt: skip
    """As entregas de `sub` (de um trimestre) com os números do `num.txt`, lidos como em `estudo.le_trimestre` (as
    mesmas colunas, a mesma contagem das datas de t-1 e o mesmo filtro das linhas), e o teto dos números do Benford de
    cada entrega. Sem `com_pre`, o `pre.txt` nem é aberto e as entregas ficam sem os números do Benford; com ele, as
    linhas do `pre.txt` só das entregas de `sub` entram como em `estudo.le_trimestre`."""
    alvo, periodos = set(sub.adsh), dict(zip(sub.adsh, sub.period, strict=True))
    partes: list[pd.DataFrame] = []
    partes_pre: list[pd.DataFrame] = []
    contagens: list[pd.Series] = []
    with zipfile.ZipFile(caminho) as z:
        with z.open("num.txt") as f:
            cabecalho = f.readline().decode("utf-8").rstrip("\r\n").split("\t")
        fsds.exige(cabecalho, mapa.COLUNAS_NUM, f"{caminho.name}/num.txt")
        for b in pd.read_csv(z.open("num.txt"), sep="\t", dtype=str, keep_default_na=False, usecols=mapa.COLUNAS_NUM,
                             chunksize=bloco, quoting=3):  # fmt: skip
            b = b[b.adsh.isin(alvo)]
            contagens.append(mapa.contagem_de_datas(b))
            na_data = b.ddate.to_numpy() == b.adsh.map(periodos).to_numpy()
            partes.append(b[b.tag.isin(mapa.TAGS_DO_MAPA) | na_data][mapa.COLUNAS_NUM])
        if com_pre:
            with z.open("pre.txt") as f:
                cabecalho = f.readline().decode("utf-8").rstrip("\r\n").split("\t")
            fsds.exige(cabecalho, mapa.COLUNAS_PRE, f"{caminho.name}/pre.txt")
            for b in pd.read_csv(z.open("pre.txt"), sep="\t", dtype=str, keep_default_na=False,
                                 usecols=mapa.COLUNAS_PRE, chunksize=bloco, quoting=3):  # fmt: skip
                partes_pre.append(b[b.adsh.isin(alvo)][mapa.COLUNAS_PRE])
    num = pd.concat(partes, ignore_index=True) if partes else pd.DataFrame(columns=mapa.COLUNAS_NUM)
    pre = pd.concat(partes_pre, ignore_index=True) if partes_pre else pd.DataFrame(columns=mapa.COLUNAS_PRE)
    contagem = pd.concat(contagens).groupby(level=[0, 1]).sum() if contagens else pd.Series(dtype=int)
    e = estudo.extrai(sub, num, pre, contagem)
    return e, teto_do_benford(num, periodos)


def teto_do_benford(num: pd.DataFrame, periodos: Mapping[str, str]) -> dict[str, int]:
    """O teto dos números do Benford de cada entrega: `mapa.numeros_do_benford` com todas as tags tomadas como do
    balanço (os números de verdade são os desses valores que o `pre.txt` põe no balanço, no resultado ou no fluxo)."""
    p = num[["adsh", "tag", "version"]].drop_duplicates()
    pre = pd.DataFrame({c: "" for c in mapa.COLUNAS_PRE}, index=p.index)
    pre[["adsh", "tag", "version"]] = p
    pre["stmt"], pre["inpth"] = "BS", "0"
    n = mapa.numeros_do_benford(num, pre[mapa.COLUNAS_PRE], periodos).groupby("adsh").size()
    return {str(a): int(x) for a, x in n.items()}


def _um_trimestre(args: tuple[Path, pd.DataFrame, bool]) -> tuple[estudo.Entregas, dict[str, int]]:
    caminho, sub, com_pre = args
    return le_num(caminho, sub, com_pre=com_pre)


def _le(tarefas: list[tuple[Path, pd.DataFrame, bool]], processos: int) -> list[tuple[estudo.Entregas, dict[str, int]]]:
    if processos > 1:
        with ProcessPoolExecutor(max_workers=processos) as ex:
            return list(ex.map(_um_trimestre, tarefas))
    return [_um_trimestre(x) for x in tarefas]


def le_entregas(pasta: Path, trimestres: Sequence[str], processos: int = 3
                ) -> tuple[estudo.Entregas, dict[str, int]]:  # fmt: skip
    """A primeira passada: as entregas das empresa-anos com 10-K/A de 2011 a 2024 (o 10-K e as 10-K/A de cada uma), de
    todos os trimestres, sem o `pre.txt`, e o teto dos números do Benford de cada entrega."""
    subs = {q: le_sub(pasta / f"{q}.zip") for q in trimestres}
    chaves = chaves_com_emenda(pd.concat(subs.values(), ignore_index=True))
    tarefas = []
    for q, s in subs.items():
        nas = [(c, p) in chaves for c, p in zip(s.cik, s.period, strict=True)]
        if any(nas):
            tarefas.append((pasta / f"{q}.zip", s[nas].reset_index(drop=True), False))
    partes = _le(tarefas, processos)
    teto: dict[str, int] = {}
    for _, t in partes:
        teto.update(t)
    return estudo.junta(e for e, _ in partes), teto


def le_originais(pasta: Path, trimestres: Sequence[str], originais: Iterable[str], processos: int = 3) -> pd.DataFrame:
    """A segunda passada: os números do Benford (`estudo.extrai`, com as demonstrações do `pre.txt`) só dos 10-K
    originais pedidos, cada um lido no trimestre em que foi entregue; para com erro se algum não for achado, ou se for
    achado em dois trimestres."""
    pedidos = set(map(str, originais))
    tarefas, achados = [], []
    for q in trimestres:
        s = le_sub(pasta / f"{q}.zip")
        s = s[s.adsh.isin(pedidos) & (s.form == emenda_parcial.ORIGINAL)]
        if len(s):
            tarefas.append((pasta / f"{q}.zip", s.reset_index(drop=True), True))
            achados += list(s.adsh)
    if sorted(achados) != sorted(pedidos):
        raise SystemExit("contagem do EUA-19: um 10-K original não foi achado, ou foi achado duas vezes")
    partes = _le(tarefas, processos)
    benford = [e.benford for e, _ in partes]
    return pd.concat(benford, ignore_index=True) if benford else estudo.Entregas(sub=pd.DataFrame()).benford


# ---- a situação pela tabela registrada e a conferência ----


def le_tabela(caminho: Path = estudo.TABELA) -> pd.DataFrame:
    """A tabela registrada, sem a coluna do desfecho (`usecols`)."""
    t = pd.read_csv(caminho, usecols=COLUNAS_DA_TABELA, dtype={"cd_cvm": str, "versao": str}, low_memory=False)
    if "positiva" in t.columns:
        raise SystemExit("contagem do EUA-19: a tabela trouxe o desfecho")
    return t


def _sim(x: pd.Series) -> pd.Series:
    return x.map(lambda v: str(v).strip().lower() == "true")


def situacao_da_tabela(t: pd.DataFrame) -> pd.Series:
    """A situação de cada empresa-ano pela versão usada, pela tabela registrada, nos rótulos de `emenda_parcial`."""
    nf = t.amostra == estudo.AMOSTRA_NF
    v1, v2 = _sim(t.avaliada), _sim(t.avaliada_v2)
    s = t.amostra.astype(str).where(~nf, emenda_parcial.EXCLUSAO_5)
    s = s.mask(nf & v2, emenda_parcial.SO_V2)
    return s.mask(nf & v1, emenda_parcial.AVALIADA_V1)


def confere_com_a_tabela(c: pd.DataFrame, t: pd.DataFrame, exercicios: Iterable[int]) -> pd.Series:
    """As mesmas empresa-anos e a mesma situação pela versão usada que a tabela registrada, menos o Benford, que só o
    `pre.txt` diz; devolve a situação pela tabela, alinhada a `c`. Para com erro em qualquer diferença."""
    anos = list(exercicios)
    da_tabela = t[(t.form == emenda_parcial.EMENDA) & t.exercicio.astype(int).isin(anos)]
    chaves_c = set(zip(c.cd_cvm, c.dt_refer, strict=True))
    chaves_t = set(zip(da_tabela.cd_cvm.astype(str), da_tabela.dt_refer.astype(str), strict=True))
    if chaves_c != chaves_t:
        raise SystemExit(f"contagem do EUA-19: {len(chaves_c ^ chaves_t)} empresa-anos com 10-K/A diferentes da tabela")
    s = situacao_da_tabela(da_tabela)
    s.index = pd.MultiIndex.from_arrays([da_tabela.cd_cvm.astype(str), da_tabela.dt_refer.astype(str)])
    versoes = pd.Series(da_tabela.versao.astype(str).to_numpy(), index=s.index)
    pares = pd.MultiIndex.from_arrays([c.cd_cvm, c.dt_refer])
    registrada = s.reindex(pares)
    if (versoes.reindex(pares).to_numpy() != c.versao_usada.astype(str).to_numpy()).any():
        raise SystemExit("contagem do EUA-19: versão usada diferente da tabela")
    lida = c.situacao_usada.to_numpy()
    so_benford = (lida == emenda_parcial.EXCLUSAO_5) & (registrada.to_numpy() == emenda_parcial.SO_V2)
    diferentes = (lida != registrada.to_numpy()) & ~so_benford
    if diferentes.any():
        raise SystemExit(
            f"contagem do EUA-19: {int(diferentes.sum())} situações pela versão usada diferentes da tabela"
        )
    return pd.Series(registrada.to_numpy(), index=c.index)


# ---- os limites, o número exato e o resumo ----


def indeterminadas(c: pd.DataFrame, teto: Mapping[str, int]) -> pd.Series:
    """A original não financeira sem sinal do v1 com o teto do Benford de pelo menos `MINIMO_DO_BENFORD`: sem o
    `pre.txt`, ela pode estar na (5) ou ser avaliada só pelo Benford."""
    n = c.versao_original.map(lambda a: teto.get(str(a), 0) if isinstance(a, str) else 0)
    out: pd.Series = (c.situacao_original == emenda_parcial.EXCLUSAO_5) & (n >= MINIMO_DO_BENFORD)
    return out


def limites(c: pd.DataFrame, registrada: pd.Series, teto: Mapping[str, int]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """As duas tabelas dos limites: a situação pela usada é a registrada; pela original, a indeterminada
    (`indeterminadas`) fica do lado que muda menos (inferior) ou mais (superior) na (5)."""
    c = c.assign(situacao_usada=registrada.to_numpy())
    ind = indeterminadas(c, teto)
    usada_5 = c.situacao_usada == emenda_parcial.EXCLUSAO_5
    # a original na (5) muda a (5) quando a usada não está nela; avaliada só pelo Benford, quando está
    menos = c.situacao_original.mask(ind & ~usada_5, emenda_parcial.SO_V2)
    mais = c.situacao_original.mask(ind & usada_5, emenda_parcial.SO_V2)
    return c.assign(situacao_original=menos, indeterminada=ind), c.assign(situacao_original=mais, indeterminada=ind)


def exato(c: pd.DataFrame, c2: pd.DataFrame, registrada: pd.Series, teto: Mapping[str, int],
          benford: pd.DataFrame) -> pd.DataFrame:  # fmt: skip
    """A tabela exata: a segunda passada (`c2`, com os números do Benford dos 10-K originais) com a situação pela usada
    registrada. Para com erro se ela mudar alguma coisa além da situação pela original, se mudar a de uma original que
    não estava indeterminada, ou para outro lado que não da (5) para avaliada só pelo Benford, ou se alguma original
    tiver mais números do Benford que o teto."""
    a, b = c.reset_index(drop=True), c2.reset_index(drop=True)
    fixas = [x for x in emenda_parcial.COLUNAS if x != "situacao_original"]
    if len(a) != len(b) or not a[fixas].astype(str).equals(b[fixas].astype(str)):
        raise SystemExit("contagem do EUA-19: a segunda passada mudou mais que a situação pela original")
    ind = indeterminadas(a, teto)
    mudou = a.situacao_original.to_numpy() != b.situacao_original.to_numpy()
    if (mudou & ~(ind & (b.situacao_original == emenda_parcial.SO_V2)).to_numpy(bool)).any():
        raise SystemExit("contagem do EUA-19: a situação pela original mudou fora das indeterminadas")
    reais = benford.groupby("adsh").size()
    if any(int(reais.get(str(x), 0)) > teto.get(str(x), 0) for x in a.versao_original.dropna()):
        raise SystemExit("contagem do EUA-19: um 10-K original com mais números do Benford que o teto")
    out = b.assign(situacao_usada=registrada.to_numpy(), indeterminada=ind.to_numpy())
    return out.set_axis(c.index)


def avaliadas_v1(t: pd.DataFrame, exercicios: Iterable[int]) -> dict[str, int]:
    """O denominador: as não financeiras avaliadas pelo v1 em cada exercício, pela tabela registrada."""
    nf = t[(t.amostra == estudo.AMOSTRA_NF) & _sim(t.avaliada)]
    n = nf.exercicio.astype(int).value_counts()
    return {str(a): int(n.get(a, 0)) for a in exercicios}


def resumo(certo: pd.DataFrame, baixo: pd.DataFrame, alto: pd.DataFrame, denominador: Mapping[str, int],
           exercicios: Iterable[int]) -> dict[str, Any]:  # fmt: skip
    """Só agregados, com a máscara: por exercício e no total, o número exato, as avaliadas pelo v1 e a fração das
    avaliadas que muda na (4) ou na (5), na avaliação do v1 e em alguma das três; ao lado (`antes_do_pre`), as
    indeterminadas da primeira passada, quantas delas o `pre.txt` mostrou elegíveis ao Benford e os dois limites; e os
    exercícios acima de 1%, no exato e em cada limite, e, no exato, em alguma das três."""
    anos = [int(a) for a in exercicios]
    tabelas = {"exato": certo, "inferior": baixo, "superior": alto}
    cru = {k: emenda_parcial.resumo(x, anos, int) for k, x in tabelas.items()}
    com = {k: emenda_parcial.resumo(x, anos, conta) for k, x in tabelas.items()}
    ex = certo.exercicio.astype(int)
    elegivel = certo.indeterminada & (certo.situacao_original == emenda_parcial.SO_V2)
    out: dict[str, Any] = {
        "por_exercicio": {},
        "acima_de_1_por_cento": [],
        "acima_de_1_por_cento_4_5_ou_v1": [],
        "antes_do_pre": {"acima_de_1_por_cento": {"inferior": [], "superior": []}},
    }
    for a in [*map(str, anos), "total"]:
        total = a == "total"
        den = sum(denominador.values()) if total else denominador[a]
        sel = ex.isin(anos) if total else ex == int(a)

        def de(k: str, x: dict[str, Any], ano: str = a) -> Any:
            return x[k]["total"] if ano == "total" else x[k]["por_exercicio"][ano]

        antes: dict[str, Any] = {
            "indeterminadas_na_5": conta(int(certo.indeterminada[sel].sum())),
            "indeterminadas_elegiveis_pelo_pre": conta(int(elegivel[sel].sum())),
        }
        for k in ("inferior", "superior"):
            antes[f"limite_{k}"] = de(k, com)
            antes[f"fracao_das_avaliadas_{k}"] = fracao(de(k, cru)["muda_4_ou_5"], den)
            if not total and den and de(k, cru)["muda_4_ou_5"] / den > LIMITE:
                out["antes_do_pre"]["acima_de_1_por_cento"][k].append(a)
        linha = {
            "avaliadas_v1": conta(den),
            "exato": de("exato", com),
            "fracao_das_avaliadas": fracao(de("exato", cru)["muda_4_ou_5"], den),
            "fracao_das_avaliadas_v1": fracao(de("exato", cru)["muda_v1"], den),
            "fracao_das_avaliadas_4_5_ou_v1": fracao(de("exato", cru)["muda_4_5_ou_v1"], den),
            "antes_do_pre": antes,
        }
        if not total and den and de("exato", cru)["muda_4_ou_5"] / den > LIMITE:
            out["acima_de_1_por_cento"].append(a)
        if not total and den and de("exato", cru)["muda_4_5_ou_v1"] / den > LIMITE:
            out["acima_de_1_por_cento_4_5_ou_v1"].append(a)
        if total:
            out["total"] = linha
        else:
            out["por_exercicio"][a] = linha
    return out


def calcular(pasta: Path = fsds.PASTA, manifesto: Path = sec.MANIFESTO, tabela: Path = estudo.TABELA,
             trimestres: Sequence[str] = fsds.TRIMESTRES, exercicios: range = estudo.EXERCICIOS,
             taxa: Path = estudo.TAXA, processos: int = 3) -> dict[str, Any]:  # fmt: skip
    inicio = datetime.now(timezone.utc).isoformat(timespec="seconds")
    n = confere_trimestres(pasta, manifesto, trimestres)
    e, teto = le_entregas(pasta, trimestres, processos)
    c = emenda_parcial.compara(e, taxa, exercicios)
    t = le_tabela(tabela)
    registrada = confere_com_a_tabela(c, t, exercicios)
    baixo, alto = limites(c, registrada, teto)
    originais = set(c.versao_original.dropna().astype(str))
    benford = le_originais(pasta, trimestres, originais, processos)
    com_pre = estudo.Entregas(sub=e.sub, valores=e.valores, anterior=e.anterior,
                              benford=pd.concat([e.benford, benford], ignore_index=True))  # fmt: skip
    certo = exato(c, emenda_parcial.compara(com_pre, taxa, exercicios), registrada, teto, benford)
    return {
        "o_que_e": "dimensionamento do achado EUA-19 no estudo registrado, de 2011 a 2024 (aprovado por Roberto em "
        "13/12/2026; não é experimento do laboratório): as empresa-anos cuja versão usada é uma 10-K/A e, delas, "
        "quantas não têm alguma conta do mapa que o 10-K original entregue até o corte tinha na data de referência, "
        "conta por conta, quantas mudariam de situação nas exclusões (4) e (5) pela versão original e quantas são "
        "avaliáveis pelo v1 por uma versão e não pela outra (decisão de Roberto de 14/12/2026); sem o desfecho e sem a "
        "DR",
        "escopo": "o sub.txt e o num.txt dos trimestres já baixados, conferidos pelo manifesto, e o pre.txt dos mesmos "
        "zips só para os 10-K originais das empresa-anos cuja versão usada é uma 10-K/A (resposta de Roberto da noite "
        "de 13/12/2026); a tabela registrada sem a coluna do desfecho; só agregados por exercício, com a máscara de "
        "menos de 5",
        "exato": "com o pre.txt dos 10-K originais, a elegibilidade de cada original pela regra do Benford (as "
        "demonstrações em que cada número aparece) é a do estudo, e a situação pela original é exata",
        "antes_do_pre": "o que se sabia antes do pre.txt, guardado como registro: a original não financeira sem sinal "
        f"do v1 e com o teto do Benford de pelo menos {MINIMO_DO_BENFORD} números ficava indeterminada entre a (5) e "
        "avaliada só pelo Benford; o limite inferior e o superior escolhiam o lado que muda menos e o que muda mais "
        "na (5)",
        "minimo_do_benford": MINIMO_DO_BENFORD,
        "limite_de_roberto": LIMITE,
        "originais_lidos_com_o_pre": conta(len(originais)),
        **resumo(certo, baixo, alto, avaliadas_v1(t, exercicios), exercicios),
        "execucao": {"inicio_utc": inicio, "trimestres_conferidos": n, "tabela_sha256": sec.sha256(tabela),
                     "manifesto_sha256": sec.sha256(manifesto),
                     "codigo_sha256": {c: sec.sha256(RAIZ / c) for c in CODIGO}},  # fmt: skip
    }


TEXTOS = ("o_que_e", "escopo", "exato", "execucao")  # o que muda ao refazer: os textos e a execução


def contem(velho: Any, novo: Any, caminho: str = "") -> list[str]:
    """Onde o resultado novo não tem, igual, um número do já gravado (as chaves novas podem entrar; os textos e a
    execução, que dizem o que é e de onde veio, podem mudar)."""
    if isinstance(velho, dict):
        if not isinstance(novo, dict):
            return [caminho or "/"]
        return [x for k, v in velho.items() if not (caminho == "" and k in TEXTOS)
                for x in (contem(v, novo[k], f"{caminho}/{k}") if k in novo else [f"{caminho}/{k}"])]  # fmt: skip
    return [] if velho == novo else [caminho]


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Dimensionamento do achado EUA-19 (só agregados).")
    p.add_argument("--processos", type=int, default=3)
    p.add_argument("--refaz", action="store_true", help="refaz o JSON já gravado, se os números dele não mudarem")
    args = p.parse_args(argv)
    if SAIDA.exists() and not args.refaz:
        raise SystemExit(f"contagem do EUA-19: {SAIDA.name} já existe e não é sobrescrito")
    d = calcular(processos=args.processos)
    if SAIDA.exists() and (diferentes := contem(json.loads(SAIDA.read_text(encoding="utf-8")), d)):
        raise SystemExit("contagem do EUA-19: o refeito muda números já gravados: " + ", ".join(diferentes[:10]))
    SAIDA.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: d[k] for k in ("acima_de_1_por_cento", "acima_de_1_por_cento_4_5_ou_v1", "total")},
                     ensure_ascii=False, indent=1))  # fmt: skip
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
