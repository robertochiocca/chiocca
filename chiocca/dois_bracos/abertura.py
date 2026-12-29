"""O lacre dos dois braços do Brasil (rascunho do pré-registro, seção 11).

Os dados de 2024 em diante continuam fechados. Os dois programas só os abrem com o registro e o carimbo conferidos
(`registro.confere_o_congelamento`), e cada um, só no que é dele:

- **a lista:** a DFP e o FCA de um exercício de 2026 a 2030, a partir do dia seguinte ao último corte dele (30 de abril
  do ano seguinte). Até 2023, ela roda sem o registro: é o ensaio, dentro do lacre de hoje;
- **a leitura:** as DFPs e os ITRs, só depois de 30/04/2030 e de 30/04/2032.

O dia vem do relógio, nos comandos, e não de uma opção. `chiocca/v2/lacre.py` não muda.
"""

from __future__ import annotations

from datetime import date

from chiocca.dois_bracos import registro
from chiocca.v2 import lacre

EXERCICIOS = range(2026, 2031)
# cada leitura: só depois deste dia, com as listas destes exercícios
LEITURAS = {"primeira": (date(2030, 4, 30), range(2026, 2029)), "segunda": (date(2032, 4, 30), range(2026, 2031))}


def corte(exercicio: int) -> date:
    """O último corte do exercício: o de quem fecha em dezembro."""
    return date(int(exercicio) + 1, 4, 30)


def garante_a_lista(exercicio: int, hoje: date) -> int:
    """O exercício, se a lista dele pode ser feita hoje; senão, a recusa, antes de abrir qualquer arquivo."""
    ano = int(exercicio)
    if lacre.liberado(ano):
        return ano
    if ano not in EXERCICIOS:
        raise lacre.ExercicioLacrado(ano)
    registro.confere_o_congelamento()
    if hoje <= corte(ano):
        raise SystemExit(f"dois braços: a lista de {ano} só depois do corte, {corte(ano):%d/%m/%Y}")
    return ano


def garante_a_leitura(leitura: str, hoje: date) -> range:
    """Os exercícios das listas da leitura, se ela pode ser feita hoje; senão, a recusa, antes de abrir qualquer
    arquivo."""
    if leitura not in LEITURAS:
        raise SystemExit(f"dois braços: as leituras são duas, {' e '.join(LEITURAS)}")
    registro.confere_o_congelamento()
    depois_de, exercicios = LEITURAS[leitura]
    if hoje <= depois_de:
        raise SystemExit(f"dois braços: a {leitura} leitura só depois de {depois_de:%d/%m/%Y}")
    return exercicios
