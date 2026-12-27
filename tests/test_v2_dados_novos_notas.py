"""A amostra das notas explicativas (item 5b da decisão de Roberto de 25/12/2026): o sorteio pela semente escrita antes
e a contagem do que o leitor lê. Dados sintéticos; nenhum teste usa a rede nem os documentos guardados."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

import pandas as pd
import pytest

from chiocca.v2 import dados_novos_notas as notas

RAIZ = Path(__file__).resolve().parents[1]


def _populacao(n: int = 400) -> pd.DataFrame:
    return pd.DataFrame([{"exercicio": 2010 + i % 13, "cd_cvm": str(1000 + i), "dt_refer": f"{2010 + i % 13}-12-31",
                          "num_doc": str(5000 + 7 * i)} for i in range(n)])  # fmt: skip


def test_a_amostra_sao_as_100_de_menor_sha256_da_semente_com_o_documento() -> None:
    assert (notas.SEMENTE, notas.TAMANHO) == (20261225, 100)
    p = _populacao()
    por_fora = sorted(p.num_doc, key=lambda n: hashlib.sha256(f"20261225|{n}".encode()).hexdigest())[:100]
    a = notas.sorteia(p)
    assert set(a.num_doc) == set(por_fora) and len(a) == 100
    embaralhada = notas.sorteia(p.sample(frac=1, random_state=1))
    assert a.num_doc.tolist() == embaralhada.num_doc.tolist()  # a ordem das linhas não muda nada
    with pytest.raises(ValueError, match="repetido"):
        notas.sorteia(pd.concat([p, p.head(1)]))


def test_a_populacao_para_em_2022_e_so_tem_a_identificacao() -> None:
    """Os exercícios de 2023 em diante são os novos: nenhuma nota deles entra. Sem alerta e sem republicação."""
    tabela = _populacao(20).assign(status="ok", denominacao="X")
    avaliadas = tabela[["exercicio", "cd_cvm", "dt_refer"]]
    p = notas.populacao(avaliadas, tabela)
    assert list(p.columns) == ["exercicio", "cd_cvm", "dt_refer", "num_doc"] and len(p) == 20
    novo = pd.DataFrame([{"exercicio": 2023, "cd_cvm": "1", "dt_refer": "2023-12-31"}])
    with pytest.raises(ValueError, match="2022"):
        notas.populacao(novo, tabela)
    with pytest.raises(ValueError, match="sem o número do documento"):
        notas.populacao(avaliadas, tabela.assign(num_doc=None))
    fonte = Path(notas.__file__).read_text(encoding="utf-8")
    assert not re.search(r"em_alerta|alerta_regra|republicada|empresa_anos\(|sinais_brutos|laboratorio", fonte)


def _leitura(**k: Any) -> dict[str, Any]:
    base: dict[str, Any] = {
        "notas_explicativas": {"status": "lido", "paginas": 50},
        "partes_relacionadas": {"motivo": None, "nota": {"titulo": "x"}, "campos_cpc05_18": [],
                                "condicoes_de_mercado": []},
        "risco_sacado": {"encontrado": False, "trechos": []},
    }  # fmt: skip
    return base | k


def test_o_resumo_de_um_documento_so_leva_contagens() -> None:
    r = _leitura(
        partes_relacionadas={"motivo": None, "nota": {"titulo": "NOTA 9 PESSOA FICTICIA"}, "condicoes_de_mercado": [{}],
                             "campos_cpc05_18": [{"rotulo": "saldos"}, {"rotulo": "saldos"}, {"rotulo": "montante"}]},
        risco_sacado={"encontrado": True, "trechos": [{"negacao": True}, {"negacao": False}]},
    )  # fmt: skip
    x = notas.resumo(r, ["o texto da nota com as partes  relacionadas"])
    assert x == {"lida": True, "motivo": None, "paginas": 50, "legivel": True, "nota_de_partes": True,
                 "expressao_no_texto": True, "campos": ["montante", "saldos"], "condicoes": True,
                 "risco": "afirmada"}  # fmt: skip
    so_nega = _leitura(risco_sacado={"encontrado": True, "trechos": [{"negacao": True}]})
    assert notas.resumo(so_nega, [])["risco"] == "so_negada"
    nao_lida = notas.resumo(
        _leitura(notas_explicativas={"status": "nao_lido", "paginas": 0},
                 partes_relacionadas={"motivo": "PDF sem camada de texto", "nota": None, "campos_cpc05_18": [],
                                      "condicoes_de_mercado": []}), [])  # fmt: skip
    assert (nao_lida["lida"], nao_lida["motivo"], nao_lida["risco"]) == (False, "PDF sem camada de texto", None)


def test_o_texto_com_as_letras_trocadas_e_ilegivel() -> None:
    """O leitor chama de lido qualquer PDF com texto. Se a fonte do arquivo troca as letras, ninguém lê o que sai."""
    frase = "A companhia mantém saldos a receber de partes relacionadas, em condições de mercado, no fim do exercício. "
    assert notas.legivel([frase * 20])
    trocadas = "".join(chr((ord(c) - 97 + 7) % 26 + 97) if c.isascii() and c.islower() else c for c in frase.lower())
    assert not notas.legivel([trocadas * 20])
    assert not notas.legivel(["", " "]) and not notas.legivel([])


def test_a_contagem_soma_a_amostra_inteira_com_a_mascara() -> None:
    lida = {"lida": True, "motivo": None, "paginas": 40, "legivel": True, "nota_de_partes": True,
            "expressao_no_texto": True, "campos": ["saldos"], "condicoes": False, "risco": None}  # fmt: skip
    linhas = [{"exercicio": 2011, "situacao": "guardada", "leitura": lida} for _ in range(60)]
    linhas += [{"exercicio": 2020, "situacao": "guardada", "leitura": {**lida, "risco": "afirmada"}} for _ in range(20)]
    linhas += [{"exercicio": 2020, "situacao": "guardada", "leitura": {**lida, "nota_de_partes": False, "campos": []}}
               for _ in range(6)]  # fmt: skip
    linhas += [{"exercicio": 2015, "situacao": "guardada",
                "leitura": {**lida, "lida": False, "motivo": "PDF sem camada de texto"}} for _ in range(3)]  # fmt: skip
    linhas += [{"exercicio": 2015, "situacao": "sem_o_grupo", "leitura": None} for _ in range(5)]
    linhas += [{"exercicio": 2015, "situacao": "recusada", "leitura": None} for _ in range(6)]
    c = notas.conta(linhas)
    assert c["documentos"] == 100 and c["situacoes"] == {"guardada": 89, "sem_o_grupo": 5, "recusada": 6}
    assert c["lidas"]["n"] == 86 and c["lidas"]["parte"] == 0.86
    baixo, alto = c["lidas"]["intervalo_95"]
    assert baixo == pytest.approx(0.779, abs=0.002) and alto == pytest.approx(0.915, abs=0.002)  # Wilson
    assert c["nao_lidas_por_motivo"] == {"PDF sem camada de texto": 3}
    assert c["com_a_nota_de_partes_relacionadas"]["n"] == 80
    assert c["sem_a_nota_mas_com_a_expressao_no_texto"] == 6
    assert c["campos_do_item_18"] == {"saldos": 80}
    assert c["risco_sacado"] == {"com_mencao": 20, "so_negada": 0}
    linhas[0] = {**linhas[0], "leitura": {**lida, "risco": "so_negada"}}
    linhas[1] = {**linhas[1], "leitura": {**lida, "legivel": False, "campos": ["saldos", "garantias"]}}
    outra = notas.conta(linhas)
    assert outra["risco_sacado"] == {"com_mencao": 21, "so_negada": "menos de 5"}
    assert outra["campos_do_item_18"] == {"garantias": "menos de 5", "saldos": 80}
    assert (c["lidas_com_o_texto_ilegivel"], outra["lidas_com_o_texto_ilegivel"]) == (0, 1)  # medida do leitor
    assert c["por_periodo"]["2010-2013"] == {"documentos": 60, "lidas": 60, "com_a_nota_de_partes_relacionadas": 60}
    assert c["por_periodo"]["2014-2018"] == {"documentos": 14, "lidas": 0, "com_a_nota_de_partes_relacionadas": 0}
    assert not re.search(r"cd_cvm|cnpj|denominacao|num_doc", json.dumps(c))


@pytest.mark.parametrize(
    ("pagina", "frase"),
    [
        ("docs/dados-novos.md", "Em 26/12/2026, depois dele, Roberto decidiu não baixar mais notas."),
        ("docs/en/new-data.md", "On 2026-12-26, after it, Roberto decided to download no more notes."),
        ("docs/roadmap.md", "Em 26/12/2026, Roberto decidiu não baixar mais notas explicativas"),
        ("docs/en/roadmap.md", "On 2026-12-26, Roberto decided to download no more notes to the statements"),
    ],
)
def test_nenhuma_outra_nota_e_baixada(pagina: str, frase: str) -> None:
    """Item 5 da mensagem de Roberto de 26/12/2026: "Não baixe mais."."""
    assert frase in (RAIZ / pagina).read_text(encoding="utf-8")
