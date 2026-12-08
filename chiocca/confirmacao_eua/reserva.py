"""A reserva por análise da confirmação (rascunho do pré-registro, seção 9.2, item 3): cada análise só abre os
exercícios, os 8-K e os trimestres dela, e recusa o resto, com a conferência depois da leitura, como a reserva do
laboratório (`chiocca.laboratorio.reserva`).

Os dados reservados são os 10-K e 10-K/A de exercício de 2025 em diante, os 8-K e 8-K/A entregues depois de
30/04/2026 e os trimestres dos Financial Statement Data Sets depois de 2025q4. Uma análise que toca qualquer um deles
só é aberta depois do registro e do carimbo do texto e do código (o registro de SHA-256 da confirmação e o carimbo
dele, que ainda não existem: nada é congelado nem carimbado antes de 31/03/2027 e da aprovação de Roberto) e a partir
da data do cálculo da análise (seção 8). Antes disso, recusa, sem abrir nenhum arquivo. O ensaio (seção 9.3) nunca toca
os dados reservados: só os arquivos já baixados, os 68 trimestres até 2025q4 e o `submissions.zip` do cálculo único,
com os 8-K até 30/04/2026.

O filtro vem antes da leitura, pelas leituras congeladas: nos trimestres, `estudo.le_trimestre` filtra o índice
`sub.txt` pelos exercícios da análise antes de abrir `num.txt` e `pre.txt`; no `submissions.zip`, a leitura com a
data-limite (`entregas.entregas`) descarta cada 8-K posterior ao fim da última janela da análise. Depois, o que a
leitura devolve é conferido de novo; se aparecer algo fora da análise, recusa.
"""

from __future__ import annotations

import io
import zipfile
from collections.abc import Iterable, Mapping
from datetime import date
from pathlib import Path
from typing import Any

import pandas as pd

from chiocca.base import RAIZ
from chiocca.confirmacao_eua import entregas
from chiocca.confirmacao_eua.analises import Analise
from chiocca.eua import estudo, fsds, itens, mapa, sec
from chiocca.laboratorio import procedencia

ULTIMO_EXERCICIO_LIDO = 2024  # o último exercício do estudo registrado e do laboratório
ULTIMA_DATA_8K_LIDA = itens.ULTIMA_DATA  # 2026-04-30
ULTIMO_TRIMESTRE_LIDO = fsds.TRIMESTRES[-1]  # 2025q4
FORMULARIOS_8K = ("8-K", "8-K/A")
# Só a data da entrega, para contar as companhias que não entregaram nada depois do corte (seção 5, item 4).
FORMULARIOS_DA_CONTINUIDADE = ("10-K", "10-K/A", "10-Q", "10-Q/A", "8-K", "8-K/A")
REGISTRO = RAIZ / "docs" / "confirmacao_eua_codigo_congelado.json"  # ainda não existe: só no congelamento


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
    """Recusa a análise que toca a reserva antes do registro com o carimbo e antes da data do cálculo; o ensaio nunca
    pode tocá-la."""
    if not toca_a_reserva(a):
        return
    if a.ensaio:
        raise SystemExit(f"reserva da confirmação: o ensaio {a.nome} não pode abrir dados reservados")
    carimbo = registro.with_name(registro.name + ".ots")
    if not (registro.exists() and carimbo.exists()):
        raise SystemExit(
            f"reserva da confirmação: {a.nome} abre dados reservados, e o texto e o código ainda não estão registrados "
            "e carimbados"
        )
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


def shas_dos_trimestres(a: Analise, manifesto: Path = sec.MANIFESTO) -> dict[str, str]:
    """O SHA-256 de cada trimestre da análise pelo manifesto; recusa se faltar algum."""
    linhas = {x["arquivo"]: x["sha256"] for x in sec.le_manifesto(manifesto)}
    faltam = [t for t in a.trimestres if f"fsds/{t}.zip" not in linhas]
    if faltam:
        raise SystemExit(f"reserva da confirmação: trimestres de {a.nome} fora do manifesto: {faltam[:5]}")
    return {t: linhas[f"fsds/{t}.zip"] for t in a.trimestres}


def le_fsds(a: Analise, hoje: date, pasta: Path = fsds.PASTA, manifesto: Path = sec.MANIFESTO,
            registro: Path = REGISTRO) -> estudo.Entregas:  # fmt: skip
    """As entregas dos 10-K e 10-K/A dos exercícios da análise, dos trimestres dela, pela leitura congelada: o índice
    é filtrado pelos exercícios antes de qualquer número ser lido."""
    autoriza(a, hoje, registro)
    shas = shas_dos_trimestres(a, manifesto)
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
) -> pd.DataFrame:
    """As linhas de `num.txt` das tags pedidas, só das versões usadas da análise (as descrições do Z'' e da variante
    (d), com tags fora do mapa). Como na leitura congelada, o índice `sub.txt` é filtrado pelos exercícios da análise
    (`estudo.do_exercicio`) antes de abrir `num.txt`, e as linhas das outras entregas saem a cada bloco lido (a mesma
    leitura de `chiocca.laboratorio.reserva.le_tags`, com os exercícios e os trimestres da análise)."""
    autoriza(a, hoje, registro)
    tags, pedidas = set(tags), set(versoes)
    shas = shas_dos_trimestres(a, manifesto)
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
