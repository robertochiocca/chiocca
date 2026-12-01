"""A reserva de dados americanos para um teste confirmatório futuro (acréscimo a da aprovação de Roberto, 30/11/2026;
docs/laboratorio-eua.md, seções 1 e 4). Este é o único módulo do laboratório que abre os dados americanos.

O laboratório só lê:
- os exercícios de 2011 a 2024 (o ano da data de referência, como no estudo); 2009 e 2010 só para os AAERs, quando a
  ficha declara, como na seção 8 do pré-registro dos EUA;
- os 8-K e 8-K/A entregues até 30/04/2026, o horizonte registrado (desde 2004, quando o item 4.02 passou a existir,
  como os episódios do estudo);
- os 10-Q e 10-Q/A de exercícios de 2011 a 2024, só para o R5 do US-EXP-006 (extensão aprovada por Roberto em
  30/11/2026; `le_tags_10q`).

Nenhum 10-K, 10-K/A, 10-Q ou 10-Q/A de exercício de 2025 em diante e nenhum 8-K posterior a 30/04/2026 é lido, nem do
`submissions.zip` de 29/11/2026. O filtro vem antes da leitura, pelas leituras congeladas do estudo:
- nos Financial Statement Data Sets, `estudo.le_trimestre` com os exercícios da janela filtra o índice `sub.txt` antes
  de abrir `num.txt` e `pre.txt`: os números das entregas fora da janela nunca são lidos; os 10-Q passam pelo mesmo
  índice (`dos_10q`) antes de abrir o `num.txt`;
- no `submissions.zip`, `itens.entregas` só com os formulários 8-K e 8-K/A descarta cada entrega posterior a
  30/04/2026 ao percorrer o arquivo, antes de devolvê-la (nem os metadados dos 10-K são pedidos);
- na tabela do cálculo único, as linhas fora da janela saem a cada bloco lido, e a coluna do desfecho só é lida quando
  a ficha usa o desfecho.
Depois, o que a leitura devolve é conferido de novo; se aparecer algo fora da janela, recusa.

Só os 68 trimestres do manifesto (de 2009q1 a 2025q4, os de `fsds.TRIMESTRES`): o laboratório não baixa nada da SEC, e
um trimestre que falte ou cujo SHA-256 não bata com o manifesto faz a leitura recusar.
"""

from __future__ import annotations

import io
import re
import zipfile
from collections.abc import Iterable, Iterator, Mapping
from datetime import date
from pathlib import Path
from typing import Any

import pandas as pd

from chiocca.eua import estudo, fsds, itens, mapa, sec
from chiocca.laboratorio import procedencia

EXERCICIOS = range(2011, 2025)
EXERCICIOS_AAER = range(2009, 2011)
ULTIMA_DATA_8K = itens.ULTIMA_DATA  # 2026-04-30
PRIMEIRO_ANO_8K = estudo.PRIMEIRO_ANO_DO_ITEM  # 2004
FORMULARIOS_8K = ("8-K", "8-K/A")
TRIMESTRES = tuple(fsds.TRIMESTRES)
PRIMEIRO_TRIMESTRE, ULTIMO_TRIMESTRE, N_TRIMESTRES = "2009q1", "2025q4", 68
COLUNAS_DO_DESFECHO = ("positiva",)


def exercicios(aaer: bool = False) -> range:
    """A janela de exercícios: de 2011 a 2024, ou de 2009 a 2024 quando a ficha usa 2009 e 2010 para os AAERs."""
    return range(EXERCICIOS_AAER.start, EXERCICIOS.stop) if aaer else EXERCICIOS


def confere_exercicios(valores: Iterable[Any], aaer: bool = False) -> None:
    janela = exercicios(aaer)
    fora = sorted({int(v) for v in valores} - set(janela))
    if fora:
        raise SystemExit(f"reserva: exercício fora de {janela.start} a {janela.stop - 1} no que foi lido: {fora[:5]}")


def confere_datas_8k(datas: Iterable[str]) -> None:
    fora = sorted({str(d)[:10] for d in datas if str(d)[:10] > ULTIMA_DATA_8K})
    if fora:
        raise SystemExit(f"reserva: {len(fora)} datas de 8-K depois de {ULTIMA_DATA_8K} no que foi lido")


def trimestres(manifesto: Path = sec.MANIFESTO) -> dict[str, str]:
    """Os 68 trimestres do manifesto, com o SHA-256 de cada um; recusa se o manifesto ou a lista tiver outros."""
    if len(TRIMESTRES) != N_TRIMESTRES or (TRIMESTRES[0], TRIMESTRES[-1]) != (PRIMEIRO_TRIMESTRE, ULTIMO_TRIMESTRE):
        raise SystemExit("reserva: a lista de trimestres não é a de 2009q1 a 2025q4")
    linhas = {x["arquivo"]: x["sha256"] for x in sec.le_manifesto(manifesto) if x["arquivo"].startswith("fsds/")}
    if set(linhas) != {f"fsds/{t}.zip" for t in TRIMESTRES}:
        raise SystemExit("reserva: o manifesto não tem exatamente os 68 trimestres de 2009q1 a 2025q4")
    return {t: linhas[f"fsds/{t}.zip"] for t in TRIMESTRES}


def le_fsds(aaer: bool = False, escolhidos: Iterable[str] | None = None, pasta: Path = fsds.PASTA,
            manifesto: Path = sec.MANIFESTO) -> estudo.Entregas:  # fmt: skip
    """As entregas dos 10-K e 10-K/A da janela, dos 68 trimestres (ou dos escolhidos entre eles), pela leitura
    congelada: o índice é filtrado pelos exercícios antes de qualquer número ser lido."""
    shas = trimestres(manifesto)
    lista = list(TRIMESTRES if escolhidos is None else escolhidos)
    if fora := [t for t in lista if t not in shas]:
        raise SystemExit(f"reserva: trimestre fora dos 68 do manifesto: {fora[:5]}")
    partes = []
    for t in lista:
        caminho = pasta / f"{t}.zip"
        procedencia.confere_sha(caminho, shas[t])
        partes.append(estudo.le_trimestre(caminho, exercicios(aaer)))
    e = estudo.junta(partes)
    confere_exercicios(e.sub.period.astype(str).str[:4], aaer)
    if (sobra := set(e.valores) - set(e.sub.adsh)) or set(e.benford.adsh) - set(e.sub.adsh):
        raise SystemExit(f"reserva: números de entregas fora da janela no que foi lido ({len(sobra)})")
    return e


def le_tags(tags: Iterable[str], entregas: Iterable[str] | None = None, aaer: bool = False,
            escolhidos: Iterable[str] | None = None, pasta: Path = fsds.PASTA, manifesto: Path = sec.MANIFESTO,
            bloco: int = 1_000_000) -> pd.DataFrame:  # fmt: skip
    """As linhas de `num.txt` das tags pedidas, só das entregas da janela (e, se dadas, só destas entregas), dos 68
    trimestres ou dos escolhidos entre eles. Como na leitura congelada, o índice `sub.txt` é filtrado pelos exercícios
    (`estudo.do_exercicio`) antes de abrir `num.txt`, e as linhas das outras entregas saem a cada bloco lido (ficha do
    EUA-03, aprovada por Roberto em 30/11/2026)."""
    tags, pedidas = set(tags), None if entregas is None else set(entregas)
    shas = trimestres(manifesto)
    lista = list(TRIMESTRES if escolhidos is None else escolhidos)
    if fora := [t for t in lista if t not in shas]:
        raise SystemExit(f"reserva: trimestre fora dos 68 do manifesto: {fora[:5]}")
    partes, periodos = [], []
    for t in lista:
        caminho = pasta / f"{t}.zip"
        procedencia.confere_sha(caminho, shas[t])
        with zipfile.ZipFile(caminho) as z:
            sub = pd.read_csv(io.BytesIO(z.read("sub.txt")), sep="\t", dtype=str, keep_default_na=False)
            fsds.exige(sub.columns, estudo.COLUNAS_SUB, f"{t}.zip/sub.txt")
            sub = estudo.do_exercicio(sub, exercicios(aaer))
            alvo = set(sub.adsh) if pedidas is None else set(sub.adsh) & pedidas
            periodos += list(sub.loc[sub.adsh.isin(alvo), "period"])
            with z.open("num.txt") as f:
                cabecalho = f.readline().decode("utf-8").rstrip("\r\n").split("\t")
            fsds.exige(cabecalho, mapa.COLUNAS_NUM, f"{t}.zip/num.txt")
            for b in pd.read_csv(z.open("num.txt"), sep="\t", dtype=str, keep_default_na=False,
                                 usecols=mapa.COLUNAS_NUM, chunksize=bloco, quoting=3):  # fmt: skip
                partes.append(b[b.adsh.isin(alvo) & b.tag.isin(tags)][mapa.COLUNAS_NUM])
    confere_exercicios([p[:4] for p in periodos], aaer)
    num = pd.concat(partes, ignore_index=True) if partes else pd.DataFrame(columns=mapa.COLUNAS_NUM)
    return num


def entregas_8k(arquivo: Path | None = None) -> Iterator[dict[str, Any]]:
    """Os 8-K e 8-K/A do `submissions.zip` até 30/04/2026, pela leitura congelada, que descarta os posteriores."""
    caminho = procedencia.arquivo("submissions").caminho if arquivo is None else arquivo
    for x in itens.entregas(caminho, FORMULARIOS_8K, PRIMEIRO_ANO_8K):
        if x["form"] not in FORMULARIOS_8K:
            raise SystemExit(f"reserva: formulário {x['form']!r} no que foi lido do submissions.zip")
        confere_datas_8k([x["data"]])
        yield x


def datas_dos_8k_com_4_02(arquivo: Path | None = None) -> dict[str, list[str]]:
    """Por companhia, as datas dos 8-K e 8-K/A com o item 4.02 até 30/04/2026 (`estudo.datas_dos_8k`)."""
    datas = estudo.datas_dos_8k(entregas_8k(arquivo))
    confere_datas_8k(d for ds in datas.values() for d in ds)
    return datas


def le_tabela(colunas: Iterable[str], usa_desfecho: bool = False, aaer: bool = False, caminho: Path | None = None,
              bloco: int = 200_000) -> pd.DataFrame:  # fmt: skip
    """As colunas pedidas da tabela do cálculo único, só nos exercícios da janela; sem o desfecho, a coluna dele não é
    lida. A tabela é por companhia: fica em memória e nunca vai para documento, log ou JSON versionado."""
    pedidas = list(dict.fromkeys(["exercicio", *colunas]))
    if not usa_desfecho and (proibidas := sorted(set(pedidas) & set(COLUNAS_DO_DESFECHO))):
        raise SystemExit(f"reserva: a ficha não usa o desfecho; as colunas {proibidas} não são lidas")
    caminho = procedencia.arquivo("tabela_eua").caminho if caminho is None else caminho
    janela = list(exercicios(aaer))
    partes = [b[b.exercicio.isin(janela)] for b in pd.read_csv(caminho, usecols=pedidas, chunksize=bloco)]
    t = pd.concat(partes, ignore_index=True) if partes else pd.DataFrame(columns=pedidas)
    confere_exercicios(t.exercicio, aaer)
    return t


def le_intermediario(nome: str, pasta: Path | None = None) -> tuple[pd.DataFrame, str]:
    """Uma tabela intermediária que um experimento gravou em `resultados/laboratorio/` (fora do Git, por companhia),
    com o SHA-256 do arquivo; a reserva continua a única que lê dados: a tabela só vale nos exercícios da janela."""
    from chiocca.laboratorio import saida

    pasta = saida.INTERMEDIARIOS if pasta is None else pasta
    caminho = pasta / Path(nome).name
    t = pd.read_csv(caminho)
    if "exercicio" in t:
        confere_exercicios(t.exercicio)
    return t, procedencia.sha256(caminho)


# ---- os 10-Q (extensão da reserva aprovada por Roberto em 30/11/2026, na ficha do US-EXP-006) ----

FORMULARIOS_10Q = ("10-Q", "10-Q/A")
ULTIMA_DATA_10Q = "20241231"
FOLGA_DO_FIM_DO_EXERCICIO = 10  # dias entre o fim do exercício do 10-Q e a data de referência da empresa-ano


def _dia(texto: str) -> date | None:
    try:
        return date(int(texto[:4]), int(texto[4:6]), int(texto[6:8])) if re.fullmatch(r"\d{8}", texto) else None
    except ValueError:
        return None


def fim_do_exercicio_do_10q(period: str, fye: str) -> date | None:
    """A data de fim do exercício a que um 10-Q pertence: a primeira data, a partir da data do 10-Q, com o mês e o dia
    do `fye` do sub.txt (29/02 vira 28/02 nos anos sem ele); sem `fye` válido, None."""
    d = _dia(str(period))
    if d is None or not re.fullmatch(r"\d{4}", str(fye)):
        return None
    mes, dia = int(str(fye)[:2]), int(str(fye)[2:])
    for ano in (d.year, d.year + 1):
        try:
            fim = date(ano, mes, dia)
        except ValueError:
            if (mes, dia) != (2, 29):
                return None
            fim = date(ano, 2, 28)
        if fim >= d:
            return fim
    return None


def dos_10q(sub: pd.DataFrame, exercicios_da_tabela: Mapping[str, Iterable[str]]) -> pd.DataFrame:
    """Os 10-Q e 10-Q/A que a reserva deixa ler, com o fim do exercício de cada um, antes de qualquer número: o
    exercício (o ano do fim do exercício, como o ano da data de referência do 10-K no estudo) de 2011 a 2024, o `fy` até
    2024, a data do 10-Q até 31/12/2024 e, ainda, o fim do exercício a até 10 dias da data de referência de uma
    empresa-ano da tabela (2011 a 2024) da mesma companhia, o que deixa de fora os exercícios de 52 ou 53 semanas que
    terminam em janeiro de 2025."""
    datas = {str(int(c)): [d for x in v if (d := _dia(str(x))) is not None] for c, v in exercicios_da_tabela.items()}
    linhas = []
    for r in sub.itertuples(index=False):
        if r.form not in FORMULARIOS_10Q or not str(r.period) <= ULTIMA_DATA_10Q:
            continue
        fy = int(r.fy) if str(r.fy).isdigit() else None
        fim = fim_do_exercicio_do_10q(str(r.period), str(r.fye))
        if fim is None or fy is None or fy > EXERCICIOS.stop - 1 or fim.year not in EXERCICIOS:
            continue
        refs = datas.get(str(int(r.cik)), [])
        if not any(abs((fim - x).days) <= FOLGA_DO_FIM_DO_EXERCICIO for x in refs):
            continue
        linhas.append({"adsh": r.adsh, "cik": str(int(r.cik)), "period": str(r.period), "fp": str(r.fp),
                       "fim_do_exercicio": fim.strftime("%Y%m%d"), "filed": str(r.filed)})  # fmt: skip
    return pd.DataFrame(linhas, columns=["adsh", "cik", "period", "fp", "fim_do_exercicio", "filed"])


def confere_10q(fins: Iterable[str], periodos: Iterable[str]) -> None:
    """Recusa se aparecer algum 10-Q de exercício fora de 2011 a 2024 ou com data depois de 31/12/2024."""
    if fora := sorted({f[:4] for f in fins if int(f[:4]) not in EXERCICIOS}):
        raise SystemExit(f"reserva: 10-Q de exercícios fora da janela: {fora}")
    if any(p > ULTIMA_DATA_10Q for p in periodos):
        raise SystemExit("reserva: 10-Q com data depois de 31/12/2024")


def le_tags_10q(
    tags: Iterable[str],
    exercicios_da_tabela: Mapping[str, Iterable[str]],
    escolhidos: Iterable[str] | None = None,
    pasta: Path = fsds.PASTA,
    manifesto: Path = sec.MANIFESTO,
    bloco: int = 1_000_000,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """As linhas de `num.txt` das tags pedidas, só dos 10-Q que `dos_10q` deixa, e o índice desses 10-Q. O sub.txt é
    filtrado antes de abrir o num.txt, como na leitura dos 10-K."""
    tags = set(tags)
    shas = trimestres(manifesto)
    lista = list(TRIMESTRES if escolhidos is None else escolhidos)
    if fora := [t for t in lista if t not in shas]:
        raise SystemExit(f"reserva: trimestre fora dos 68 do manifesto: {fora[:5]}")
    partes, indices = [], []
    for t in lista:
        caminho = pasta / f"{t}.zip"
        procedencia.confere_sha(caminho, shas[t])
        with zipfile.ZipFile(caminho) as z:
            sub = pd.read_csv(io.BytesIO(z.read("sub.txt")), sep="\t", dtype=str, keep_default_na=False)
            fsds.exige(sub.columns, ["adsh", "cik", "form", "period", "fy", "fp", "fye", "filed"], f"{t}.zip/sub.txt")
            q = dos_10q(sub, exercicios_da_tabela)
            indices.append(q)
            alvo = set(q.adsh)
            if not alvo:
                continue
            for b in pd.read_csv(z.open("num.txt"), sep="\t", dtype=str, keep_default_na=False,
                                 usecols=mapa.COLUNAS_NUM, chunksize=bloco, quoting=3):  # fmt: skip
                partes.append(b[b.adsh.isin(alvo) & b.tag.isin(tags)][mapa.COLUNAS_NUM])
    indice = pd.concat(indices, ignore_index=True) if indices else pd.DataFrame(columns=["adsh"])
    confere_10q(indice.get("fim_do_exercicio", pd.Series(dtype=str)), indice.get("period", pd.Series(dtype=str)))
    num = pd.concat(partes, ignore_index=True) if partes else pd.DataFrame(columns=mapa.COLUNAS_NUM)
    return num, indice
