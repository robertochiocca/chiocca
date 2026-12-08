"""As análises da confirmação e as datas de cada uma (rascunho do pré-registro, seções 2, 3, 8 e 9.3).

Cada análise abre só os exercícios dela; os 8-K até o fim da última janela desses exercícios (o último dia do mesmo mês
do ano seguinte ao último corte: 30/04/(t+2) para o exercício t); os trimestres dos Financial Statement Data Sets do
primeiro trimestre do primeiro exercício ao segundo trimestre do ano seguinte ao último (que traz as entregas até o
último corte); e nunca antes da data do cálculo, o primeiro dia útil depois do fim da última janela. O ensaio (seção
9.3) é o mesmo calendário deslocado 7 anos para trás, nos exercícios de 2018 a 2022, que já foram lidos: os números
dele não são evidência e só conferem o código.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import date, timedelta

from chiocca.corte import data_corte
from chiocca.eua import estudo

DESCRICAO, INTERMEDIARIA, FINAL = "descricao", "intermediaria", "final"
EXERCICIOS = (2025, 2026, 2027, 2028, 2029)
EXERCICIOS_DA_INTERMEDIARIA = EXERCICIOS[:3]
DESLOCAMENTO_DO_ENSAIO = 7
PLANEJADAS = range(2020, 2025)  # a média de empresa-anos avaliadas pelo v1 nesses exercícios, vezes 5 (seção 3)


def ultima_janela(exercicio: int) -> date:
    """O fim da última janela de um exercício: a de fim em dezembro, com o corte em 30/04 do ano seguinte."""
    return estudo.fim_da_janela(data_corte(date(exercicio, 12, 31)))


def primeiro_dia_util_depois(d: date) -> date:
    """O primeiro dia de segunda a sexta depois de `d`."""
    d += timedelta(days=1)
    while d.weekday() >= 5:
        d += timedelta(days=1)
    return d


def trimestres(primeiro: str, ultimo: str) -> tuple[str, ...]:
    """Os trimestres de `primeiro` a `ultimo` (no formato AAAAqN), em ordem."""
    a0, q0 = int(primeiro[:4]), int(primeiro[5])
    a1, q1 = int(ultimo[:4]), int(ultimo[5])
    return tuple(f"{a}q{q}" for a in range(a0, a1 + 1) for q in range(1, 5) if (a0, q0) <= (a, q) <= (a1, q1))


@dataclass(frozen=True)
class Analise:
    """Uma análise: o nome, o papel (descrição, intermediária ou final), os exercícios e se é do ensaio."""

    nome: str
    papel: str
    exercicios: tuple[int, ...]
    ensaio: bool = False

    @property
    def ultima_data_8k(self) -> str:
        return ultima_janela(max(self.exercicios)).isoformat()

    @property
    def primeiro_trimestre(self) -> str:
        return f"{min(self.exercicios)}q1"

    @property
    def ultimo_trimestre(self) -> str:
        return f"{max(self.exercicios) + 1}q2"

    @property
    def trimestres(self) -> tuple[str, ...]:
        return trimestres(self.primeiro_trimestre, self.ultimo_trimestre)

    @property
    def data_do_calculo(self) -> date:
        return primeiro_dia_util_depois(ultima_janela(max(self.exercicios)))

    @property
    def intervalo(self) -> range:
        """Os exercícios como `range`, o parâmetro das leituras congeladas (`estudo.le_trimestre`)."""
        return range(min(self.exercicios), max(self.exercicios) + 1)


def _calendario() -> dict[str, Analise]:
    out = {f"leitura_{a}": Analise(f"leitura_{a}", DESCRICAO, (a,)) for a in EXERCICIOS}
    out[INTERMEDIARIA] = Analise(INTERMEDIARIA, INTERMEDIARIA, EXERCICIOS_DA_INTERMEDIARIA)
    out[FINAL] = Analise(FINAL, FINAL, EXERCICIOS)
    return out


ANALISES = _calendario()


def do_ensaio(a: Analise) -> Analise:
    """A mesma análise deslocada 7 anos para trás (seção 9.3); a leitura anual leva o nome do exercício do ensaio."""
    exercicios = tuple(x - DESLOCAMENTO_DO_ENSAIO for x in a.exercicios)
    nome = f"ensaio_leitura_{exercicios[0]}" if a.papel == DESCRICAO else f"ensaio_{a.nome}"
    return replace(a, nome=nome, exercicios=exercicios, ensaio=True)


ENSAIO = {e.nome: e for e in map(do_ensaio, ANALISES.values())}
PLANEJADAS_DO_ENSAIO = range(PLANEJADAS.start - DESLOCAMENTO_DO_ENSAIO, PLANEJADAS.stop - DESLOCAMENTO_DO_ENSAIO)
