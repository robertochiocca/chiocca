"""O setor financeiro que entra como não financeiro no Brasil (pedido de Roberto de 01/01/2027, item 3).

Para o v1, uma companhia só é financeira se o setor dela é um dos dez da regra (`chiocca.grupos`) e a demonstração está
no plano de contas de banco ou de seguradora. As outras do setor financeiro, como as securitizadoras, usam o plano comum
e entram como não financeiras. Este grupo são elas: entre as não financeiras, as que têm um destes setores na CVM, ou o
da holding que só tem companhias dele.

Ele não muda quem entra nos dois braços, nem as listas, nem a leitura que decide. Serve só para a descrição da seção 7
do texto: a mesma conta sem ele.
"""

from __future__ import annotations

import re
from typing import Any

SETORES = (
    "Bancos", "Intermediação Financeira", "Arrendamento Mercantil", "Seguradoras e Corretoras", "Crédito Imobiliário",
    "Securitização de Recebíveis", "Factoring", "Bolsas de Valores/Mercadorias e Futuros",
)  # fmt: skip
COLUNA = "do_setor_financeiro"
_HOLDING = re.compile(r"^Emp\. Adm\. Part\. ?- ?")  # a CVM escreve com e sem os espaços


def sem_a_holding(setor: str) -> str:
    """O setor das companhias da holding; o das outras fica como está."""
    return _HOLDING.sub("", setor)


def e_do_setor(setor: Any) -> bool:
    return isinstance(setor, str) and sem_a_holding(setor) in SETORES
