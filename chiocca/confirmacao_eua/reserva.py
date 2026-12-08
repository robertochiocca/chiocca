"""A reserva por análise da confirmação (rascunho do pré-registro, seção 9.2, item 3): cada análise só abre os
exercícios, os 8-K e os trimestres dela, e recusa o resto, com a conferência depois da leitura, como a reserva do
laboratório (`chiocca.laboratorio.reserva`).

Os dados reservados são os 10-K e 10-K/A de exercício de 2025 em diante, os 8-K e 8-K/A entregues depois de
30/04/2026 e os trimestres dos Financial Statement Data Sets depois de 2025q4. Uma análise que toca qualquer um deles
só é aberta depois do registro e do carimbo do texto e do código (o registro de SHA-256 da confirmação e o carimbo
`docs/carimbos/confirmacao-eua-registro.txt`, que ainda não existem: nada é congelado nem carimbado antes de 31/03/2027
e da aprovação de Roberto), conferidos arquivo por arquivo, com o Python e o carimbo, antes de ler qualquer dado
(`registro.confere_congelamento`), e a partir da data do cálculo da análise (seção 8). Antes disso, recusa, sem abrir
nenhum arquivo. O ensaio (seção 9.3) nunca toca os dados reservados: só os arquivos já baixados, os 68 trimestres até
2025q4 e o `submissions.zip` do cálculo único, com os 8-K até 30/04/2026.

O filtro vem antes da leitura, pelas leituras congeladas: nos trimestres, `estudo.le_trimestre` filtra o índice
`sub.txt` pelos exercícios da análise antes de abrir `num.txt` e `pre.txt`; no `submissions.zip`, a leitura com a
data-limite (`entregas.entregas`) descarta cada 8-K posterior ao fim da última janela da análise. Depois, o que a
leitura devolve é conferido de novo; se aparecer algo fora da análise, recusa.
"""

from __future__ import annotations

import io
import re
import zipfile
from collections.abc import Iterable, Mapping
from datetime import date
from pathlib import Path
from typing import Any

import pandas as pd

from chiocca.base import RAIZ
from chiocca.confirmacao_eua import entregas
from chiocca.confirmacao_eua import registro as congelamento
from chiocca.confirmacao_eua.analises import Analise
from chiocca.eua import estudo, fsds, itens, mapa, sec
from chiocca.laboratorio import procedencia

ULTIMO_EXERCICIO_LIDO = 2024  # o último exercício do estudo registrado e do laboratório
ULTIMA_DATA_8K_LIDA = itens.ULTIMA_DATA  # 2026-04-30
ULTIMO_TRIMESTRE_LIDO = fsds.TRIMESTRES[-1]  # 2025q4
FORMULARIOS_8K = ("8-K", "8-K/A")
# Só a data da entrega, para contar as companhias que não entregaram nada depois do corte (seção 5, item 4).
FORMULARIOS_DA_CONTINUIDADE = ("10-K", "10-K/A", "10-Q", "10-Q/A", "8-K", "8-K/A")
REGISTRO = congelamento.REGISTRO  # ainda não existe: só no congelamento
# O manifesto dos downloads datados da confirmação (`baixar`): os trimestres depois de 2025q4, e o `submissions.zip` e a
# DFF de cada análise. Os 68 trimestres até 2025q4 ficam no manifesto do estudo registrado, que a confirmação só lê.
MANIFESTO_DA_CONFIRMACAO = RAIZ / "data" / "confirmacao_eua_manifesto.csv"
# A conferência de formato (seção 5, item 3): as colunas que as leituras congeladas exigem em cada arquivo do trimestre.
COLUNAS_DO_TRIMESTRE = {"sub.txt": estudo.COLUNAS_SUB, "num.txt": mapa.COLUNAS_NUM, "pre.txt": mapa.COLUNAS_PRE}
NOME_NO_SUBMISSIONS = re.compile(r"CIK\d{10}(-submissions-\d{3})?\.json")


def _trimestre(t: str) -> tuple[int, int]:
    return int(t[:4]), int(t[5])


def toca_a_reserva(a: Analise) -> bool:
    """Se a análise abre algum dado reservado: exercício depois de 2024, 8-K depois de 30/04/2026 ou trimestre depois
    de 2025q4."""
    return (
        max(a.exercicios) > ULTIMO_EXERCICIO_LIDO
        or a.ultima_data_8k > ULTIMA_DATA_8K_LIDA
        or _trimestre(a.ultimo_trimestre) > _trimestre(ULTIMO_TRIMESTRE_LIDO)
    )


def autoriza(a: Analise, hoje: date, registro: Path = REGISTRO) -> None:
    """Recusa a análise que toca a reserva antes do registro com o carimbo, com um arquivo, o Python ou o carimbo
    diferentes do registro (`registro.confere_congelamento`), e antes da data do cálculo; o ensaio nunca pode tocá-la.
    """
    if not toca_a_reserva(a):
        return
    if a.ensaio:
        raise SystemExit(f"reserva da confirmação: o ensaio {a.nome} não pode abrir dados reservados")
    if not congelamento.congelado(registro):
        raise SystemExit(
            f"reserva da confirmação: {a.nome} abre dados reservados, e o texto e o código ainda não estão registrados "
            "e carimbados"
        )
    congelamento.confere_congelamento(registro)  # os SHA-256, o Python e o carimbo, antes de ler qualquer dado
    if hoje < a.data_do_calculo:
        raise SystemExit(f"reserva da confirmação: {a.nome} só pode ser calculada a partir de {a.data_do_calculo}")


def confere_exercicios(valores: Iterable[Any], a: Analise) -> None:
    fora = sorted({int(v) for v in valores} - set(a.exercicios))
    if fora:
        raise SystemExit(f"reserva da confirmação: exercício fora de {a.nome} no que foi lido: {fora[:5]}")


def confere_datas_8k(datas: Iterable[str], a: Analise) -> None:
    fora = sorted({str(d)[:10] for d in datas if str(d)[:10] > a.ultima_data_8k})
    if fora:
        raise SystemExit(f"reserva da confirmação: {len(fora)} datas de 8-K depois de {a.ultima_data_8k} em {a.nome}")


def shas_dos_trimestres(
    a: Analise, manifesto: Path = sec.MANIFESTO, confirmacao: Path = MANIFESTO_DA_CONFIRMACAO
) -> dict[str, str]:
    """O SHA-256 de cada trimestre da análise: os até 2025q4 pelo manifesto do estudo registrado, os depois de 2025q4
    pelo manifesto da confirmação (baixados pela primeira análise que os lê); recusa se faltar algum ou se um trimestre
    estiver no manifesto errado."""

    def fsds_de(caminho: Path) -> dict[str, str]:
        linhas = sec.le_manifesto(caminho)
        return {x["arquivo"][5:-4]: x["sha256"] for x in linhas if re.fullmatch(r"fsds/\d{4}q[1-4]\.zip", x["arquivo"])}

    do_estudo, da_confirmacao = fsds_de(manifesto), fsds_de(confirmacao)
    depois = _trimestre(ULTIMO_TRIMESTRE_LIDO)
    trocados = [t for t in do_estudo if _trimestre(t) > depois] + [t for t in da_confirmacao if _trimestre(t) <= depois]
    if trocados:
        raise SystemExit(f"reserva da confirmação: trimestres no manifesto errado: {sorted(trocados)[:5]}")
    linhas = {f"fsds/{t}.zip": h for t, h in (do_estudo | da_confirmacao).items()}
    faltam = [t for t in a.trimestres if f"fsds/{t}.zip" not in linhas]
    if faltam:
        raise SystemExit(f"reserva da confirmação: trimestres de {a.nome} fora do manifesto: {faltam[:5]}")
    return {t: linhas[f"fsds/{t}.zip"] for t in a.trimestres}


def confere_trimestres_do_estudo(pasta: Path = fsds.PASTA, manifesto: Path = sec.MANIFESTO) -> int:
    """A trava antes de cada análise (decisão de 08/12/2026; rascunho, seção 2): o SHA-256 de cada um dos 68
    trimestres até 2025q4 é conferido contra o manifesto do estudo registrado, leia a análise esse trimestre ou não.
    Se algum faltar ou não bater, o cálculo para, e isso vai para os desvios (seção 6). Devolve quantos conferiu."""
    linhas = {x["arquivo"]: x["sha256"] for x in sec.le_manifesto(manifesto)} if manifesto.exists() else {}
    ruins = []
    for t in fsds.TRIMESTRES:
        caminho, esperado = pasta / f"{t}.zip", linhas.get(f"fsds/{t}.zip")
        if esperado is None or not caminho.exists() or sec.sha256(caminho) != esperado:
            ruins.append(t)
    if ruins:
        raise SystemExit(
            f"confirmação: {len(ruins)} dos {len(fsds.TRIMESTRES)} trimestres até {ULTIMO_TRIMESTRE_LIDO} não batem"
            f" com o SHA-256 do manifesto do estudo ({', '.join(ruins[:5])}); o cálculo para e isso vai para os desvios"
        )
    return len(fsds.TRIMESTRES)


def le_fsds(
    a: Analise,
    hoje: date,
    pasta: Path = fsds.PASTA,
    manifesto: Path = sec.MANIFESTO,
    registro: Path = REGISTRO,
    confirmacao: Path = MANIFESTO_DA_CONFIRMACAO,
) -> estudo.Entregas:
    """As entregas dos 10-K e 10-K/A dos exercícios da análise, dos trimestres dela, pela leitura congelada: o índice
    é filtrado pelos exercícios antes de qualquer número ser lido."""
    autoriza(a, hoje, registro)
    shas = shas_dos_trimestres(a, manifesto, confirmacao)
    partes = []
    for t in a.trimestres:
        caminho = pasta / f"{t}.zip"
        procedencia.confere_sha(caminho, shas[t])
        partes.append(estudo.le_trimestre(caminho, a.intervalo))
    e = estudo.junta(partes)
    confere_exercicios(e.sub.period.astype(str).str[:4], a)
    if (sobra := set(e.valores) - set(e.sub.adsh)) or set(e.benford.adsh) - set(e.sub.adsh):
        raise SystemExit(f"reserva da confirmação: números de entregas fora de {a.nome} no que foi lido ({len(sobra)})")
    return e


def datas_8k(a: Analise, hoje: date, arquivo: Path, registro: Path = REGISTRO) -> Mapping[str, list[str]]:
    """Por companhia, as datas dos 8-K e 8-K/A com o item 4.02 até o fim da última janela da análise, desde 2004
    (`estudo.datas_dos_8k`), pela leitura com a data-limite."""
    autoriza(a, hoje, registro)
    linhas = []
    for x in entregas.entregas(arquivo, FORMULARIOS_8K, estudo.PRIMEIRO_ANO_DO_ITEM, a.ultima_data_8k):
        if x["form"] not in FORMULARIOS_8K:
            raise SystemExit(f"reserva da confirmação: formulário {x['form']!r} no que foi lido")
        confere_datas_8k([x["data"]], a)
        linhas.append(x)
    datas = estudo.datas_dos_8k(linhas)
    confere_datas_8k((d for ds in datas.values() for d in ds), a)
    return datas


def le_tags(
    a: Analise,
    hoje: date,
    tags: Iterable[str],
    versoes: Iterable[str],
    pasta: Path = fsds.PASTA,
    manifesto: Path = sec.MANIFESTO,
    registro: Path = REGISTRO,
    bloco: int = 1_000_000,
    confirmacao: Path = MANIFESTO_DA_CONFIRMACAO,
) -> pd.DataFrame:
    """As linhas de `num.txt` das tags pedidas, só das versões usadas da análise (as descrições do Z'' e da variante
    (d), com tags fora do mapa). Como na leitura congelada, o índice `sub.txt` é filtrado pelos exercícios da análise
    (`estudo.do_exercicio`) antes de abrir `num.txt`, e as linhas das outras entregas saem a cada bloco lido (a mesma
    leitura de `chiocca.laboratorio.reserva.le_tags`, com os exercícios e os trimestres da análise)."""
    autoriza(a, hoje, registro)
    tags, pedidas = set(tags), set(versoes)
    shas = shas_dos_trimestres(a, manifesto, confirmacao)
    partes, periodos = [], []
    for t in a.trimestres:
        caminho = pasta / f"{t}.zip"
        procedencia.confere_sha(caminho, shas[t])
        with zipfile.ZipFile(caminho) as z:
            sub = pd.read_csv(io.BytesIO(z.read("sub.txt")), sep="\t", dtype=str, keep_default_na=False)
            fsds.exige(sub.columns, estudo.COLUNAS_SUB, f"{t}.zip/sub.txt")
            sub = estudo.do_exercicio(sub, a.intervalo)
            alvo = set(sub.adsh) & pedidas
            periodos += list(sub.loc[sub.adsh.isin(alvo), "period"])
            with z.open("num.txt") as f:
                cabecalho = f.readline().decode("utf-8").rstrip("\r\n").split("\t")
            fsds.exige(cabecalho, mapa.COLUNAS_NUM, f"{t}.zip/num.txt")
            for b in pd.read_csv(z.open("num.txt"), sep="\t", dtype=str, keep_default_na=False,
                                 usecols=mapa.COLUNAS_NUM, chunksize=bloco, quoting=3):  # fmt: skip
                partes.append(b[b.adsh.isin(alvo) & b.tag.isin(tags)][mapa.COLUNAS_NUM])
    confere_exercicios([str(p)[:4] for p in periodos], a)
    num = pd.concat(partes, ignore_index=True) if partes else pd.DataFrame(columns=mapa.COLUNAS_NUM)
    if sobra := set(num.adsh) - pedidas:
        raise SystemExit(f"reserva da confirmação: números de entregas fora de {a.nome} no que foi lido ({len(sobra)})")
    return num


def ultimas_entregas(a: Analise, hoje: date, arquivo: Path, registro: Path = REGISTRO) -> dict[str, str]:
    """Por companhia, a data da última entrega de 10-K, 10-Q ou 8-K (e emendas) até o fim da última janela da análise,
    para a contagem da seção 5, item 4. Só o formulário e a data, pela leitura com a data-limite; nenhum número."""
    autoriza(a, hoje, registro)
    ultima: dict[str, str] = {}
    for x in entregas.entregas(arquivo, FORMULARIOS_DA_CONTINUIDADE, min(a.exercicios), a.ultima_data_8k):
        confere_datas_8k([x["data"]], a)
        cik, d = str(int(x["cik"])), str(x["data"])[:10]
        if d > ultima.get(cik, ""):
            ultima[cik] = d
    return ultima


def confere_formato(trimestres: Iterable[Path], submissions: Path) -> dict[str, Any]:
    """A conferência de formato antes de cada cálculo (seção 5, item 3): só os nomes dos arquivos e as linhas de
    cabeçalho dos trimestres novos, e só os nomes dos arquivos do `submissions.zip` (um JSON por companhia, sem linha de
    cabeçalho), sem nenhuma linha de dados. Se o formato mudou, recusa: uma emenda de formato (seção 6) adapta só a
    leitura das colunas, carimbada antes de qualquer número ser lido."""
    out: dict[str, Any] = {}
    erros: list[str] = []
    for caminho in trimestres:
        with zipfile.ZipFile(caminho) as z:
            nomes = set(z.namelist())
            for nome, colunas in COLUNAS_DO_TRIMESTRE.items():
                if nome not in nomes:
                    erros.append(f"{caminho.name}: falta {nome}")
                    continue
                with z.open(nome) as f:
                    cabecalho = f.readline().decode("utf-8").rstrip("\r\n").split("\t")
                try:
                    fsds.exige(cabecalho, colunas, f"{caminho.name}/{nome}")
                except fsds.ColunaAusente as e:
                    erros.append(str(e))
            out[caminho.name] = sorted(nomes)
    with zipfile.ZipFile(submissions) as z:
        jsons = [n for n in z.namelist() if n.endswith(".json")]
    fora = [n for n in jsons if not NOME_NO_SUBMISSIONS.fullmatch(n)]
    principais = sum(bool(NOME_NO_SUBMISSIONS.fullmatch(n)) and "-submissions-" not in n for n in jsons)
    if fora or principais <= 0:
        erros.append(f"{submissions.name}: nomes fora do formato CIK##########[-submissions-NNN].json: {fora[:3]}")
    out[submissions.name] = {"json": len(jsons), "principais": principais}
    if erros:
        emenda = "só uma emenda de formato carimbada (seção 6) adapta a leitura das colunas"
        raise SystemExit(f"confirmação: o formato dos arquivos mudou; {emenda}: {erros}")
    return out
