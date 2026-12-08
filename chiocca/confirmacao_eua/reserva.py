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

from collections.abc import Iterable, Mapping
from datetime import date
from pathlib import Path
from typing import Any

from chiocca.base import RAIZ
from chiocca.confirmacao_eua import entregas
from chiocca.confirmacao_eua.analises import Analise
from chiocca.eua import estudo, fsds, itens, sec
from chiocca.laboratorio import procedencia

ULTIMO_EXERCICIO_LIDO = 2024  # o último exercício do estudo registrado e do laboratório
ULTIMA_DATA_8K_LIDA = itens.ULTIMA_DATA  # 2026-04-30
ULTIMO_TRIMESTRE_LIDO = fsds.TRIMESTRES[-1]  # 2025q4
FORMULARIOS_8K = ("8-K", "8-K/A")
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
