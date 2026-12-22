"""Endereços sem nome de pessoa no ramo de trabalho (resposta de Roberto ao relatório de 22/12/2026, item 2).

Os anexos da CVM com o nome de quem assina (voto, relatório ou manifestação de diretor, diretora, presidente ou relator)
passam a ser citados pelo número do processo e pela data; o endereço fica só no README do repositório privado. A única
exceção é o gabarito do estudo 1, que tem SHA-256 registrado e não é escrito pelo agente: os mesmos endereços continuam
lá e estão listados aqui, para não sumirem da vista.
"""

from __future__ import annotations

import csv
import re
import subprocess
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
URL = re.compile(r"https?://[^\s)>\]|,\"'`]+")
# O nome do arquivo com o cargo de quem assina seguido de mais palavras (o nome): "voto_diretor_x_y",
# "relatorio-presidente-x-y", "diretor-x-y-voto", "manifestacao_de_voto_diretora_x_y".
ASSINATURA = re.compile(r"(?:^|[-_/])(?:diretor|diretora|presidente|relator|relatora)[-_][a-z]+[-_][a-z]+", re.I)
GABARITO = {"data/gabarito_casos.csv": 5, "data/gabarito_candidatos.csv": 5}
CITACAO = {
    "docs/fontes.md": ("endereço só no README do repositório privado, porque traz nome de pessoa", 8),
    "docs/en/sources.md": ("address only in the private repository's README, because it carries a person's name", 8),
    "docs/reconhecimento.md": ("endereço só no README do repositório privado, porque traz nome de pessoa", 2),
    "docs/en/reconnaissance.md": (
        "address only in the private repository's README, because it carries a person's name",
        2,
    ),
    "data/casos_em_observacao.csv": ("endereço só no README do repositório privado, porque traz nome de pessoa", 1),
}


def _versionados() -> list[str]:
    saida = subprocess.run(["git", "-C", str(RAIZ), "ls-files", "-z"], capture_output=True, text=True, check=True)
    return [a for a in saida.stdout.split("\0") if a]


def _com_assinatura(texto: str) -> list[str]:
    return [u for u in URL.findall(texto) if ASSINATURA.search(u.rsplit("/", 1)[-1])]


def test_nenhum_endereco_com_quem_assina_fora_do_gabarito() -> None:
    achados: dict[str, int] = {}
    for a in _versionados():
        if a == "tests/test_enderecos_sem_nome.py":  # os endereços sintéticos do teste da regra, abaixo
            continue
        p = RAIZ / a
        if not p.is_file() or p.stat().st_size > 5_000_000:
            continue
        try:
            texto = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        n = len(_com_assinatura(texto))
        if n:
            achados[a] = n
    assert achados == GABARITO


def test_as_citacoes_com_virgula_nao_mudam_as_colunas_dos_casos_em_observacao() -> None:
    with (RAIZ / "data" / "casos_em_observacao.csv").open(encoding="utf-8", newline="") as f:
        linhas = list(csv.reader(f))
    assert {len(x) for x in linhas} == {len(linhas[0])}


@pytest.mark.parametrize("arquivo", sorted(CITACAO))
def test_os_documentos_citam_pelo_numero_e_pela_data(arquivo: str) -> None:
    frase, n = CITACAO[arquivo]
    assert (RAIZ / arquivo).read_text(encoding="utf-8").count(frase) == n


def test_a_assinatura_pega_as_formas_dos_anexos_da_cvm() -> None:
    sinteticos = [
        "https://exemplo.gov.br/anexos/2020/20200130_pas_cvm_rj2014_1_voto_diretor_fulano_beltrano.pdf",
        "https://exemplo.gov.br/anexos/2021/20210315-pas-cvm-1-relatorio-presidente-fulana-beltrana.pdf",
        "https://exemplo.gov.br/anexos/2026/20261006-pas-cvm-1-diretor-fulano-beltrano-voto.pdf",
        "https://exemplo.gov.br/anexos/2022/20220621_PAS_CVM_1_manifestacao_de_voto_diretora_fulana_beltrana.pdf",
    ]
    assert all(_com_assinatura(u) for u in sinteticos)
    sem_nome = [
        "https://exemplo.gov.br/anexos/2023/20230101-pas-cvm-1-relatorio-area-tecnica.pdf",
        "https://exemplo.gov.br/anexos/2023/20230101-pas-cvm-1-relatorio-da-area-tecnica.pdf",
        "https://exemplo.gov.br/noticias/cvm-condena-ex-diretores-da-companhia",
    ]
    assert not any(_com_assinatura(u) for u in sem_nome)
