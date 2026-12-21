"""A checagem mensal no GitHub (decisão de Roberto de 21/12/2026): o workflow agendado só com leitura, sem o
repositório privado, sem gravar em branch e sem publicar nada; e o resumo da checagem do estudo 1, sem nenhum valor."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from chiocca import reproducao_estudo_1 as r1

RAIZ = Path(__file__).resolve().parents[1]
WORKFLOW = RAIZ / ".github" / "workflows" / "checagem-mensal.yml"


def _corpo() -> str:
    """O workflow sem as linhas de comentário."""
    texto = WORKFLOW.read_text(encoding="utf-8")
    return "\n".join(x for x in texto.splitlines() if not x.lstrip().startswith("#"))


def _jobs() -> dict[str, list[str]]:
    """Cada job, com os blocos dos passos (o texto de cada `- ` dos steps); sem leitor de YAML, que o lock não tem."""
    import re

    jobs = _corpo().split("\njobs:\n", 1)[1]
    partes = re.split(r"^  ([\w-]+):$", jobs, flags=re.M)
    return {nome: corpo.split("\n      - ")[1:] for nome, corpo in zip(partes[1::2], partes[2::2], strict=True)}


def test_agendado_uma_vez_por_mes() -> None:
    corpo = _corpo()
    gatilhos = corpo.split("\non:\n", 1)[1].split("\n\n", 1)[0]
    assert gatilhos.splitlines()[0] == "  schedule:" and gatilhos.count("cron:") == 1
    assert {x.strip().rstrip(":") for x in gatilhos.splitlines() if x.startswith("  ") and not x.startswith("   ")} \
        == {"schedule", "workflow_dispatch"}  # fmt: skip
    cron = gatilhos.split('cron: "', 1)[1].split('"', 1)[0]
    minuto, hora, dia, mes, semana = cron.split()
    assert minuto.isdigit() and hora.isdigit() and dia.isdigit() and 1 <= int(dia) <= 28
    assert (mes, semana) == ("*", "*")
    assert "inputs:" not in gatilhos  # sem entradas: roda sempre o mesmo


def test_so_permissao_de_leitura_sem_privado_sem_gravar_e_sem_publicar() -> None:
    corpo = _corpo()
    assert "\npermissions:\n  contents: read\n\njobs:" in corpo and corpo.count("permissions") == 1
    for proibido in ("chiocca-dados-privados", "secrets.", "git push", "upload-artifact", "deploy-pages",
                     "upload-pages-artifact", "gh-pages", "write", "GITHUB_TOKEN", "repository:"):  # fmt: skip
        assert proibido not in corpo, proibido
    checkouts = [b for passos in _jobs().values() for b in passos if "uses: actions/checkout" in b]
    assert len(checkouts) == 3
    for b in checkouts:
        assert "persist-credentials: false" in b
        assert "ref:" not in b or "ref: dados-brutos" in b


def test_refaz_o_estudo_1_das_copias_guardadas_e_falha_se_nao_bater() -> None:
    passos = _jobs()["estudo-1"]
    run = "\n".join(passos)
    assert "python -m chiocca.reproducao_estudo_1 conferir" in run
    assert 'exit "$status"' in run and "set -o pipefail" in run  # o código de saída da conferência vale
    assert "fetch-depth: 0" in passos[0]  # o commit da execução e o branch dados-brutos


def test_dados_do_dia_lista_o_que_mudou_sem_calcular() -> None:
    passos = _jobs()["dados-do-dia"]
    assert "python -m chiocca.v2.reproducao_manual dados-do-dia dados-brutos" in "\n".join(passos)
    [copia] = [b for b in passos if "ref: dados-brutos" in b]
    linhas = copia.split("sparse-checkout: |", 1)[1].split()
    assert [x for x in linhas if x.startswith("/")] == ["/manifesto.csv"]  # só o manifesto das cópias guardadas


def test_o_resultado_sai_no_resumo_da_execucao() -> None:
    jobs = _jobs()
    assert set(jobs) == {"estudo-1", "dados-do-dia"}
    for passos in jobs.values():
        assert 'tee -a "$GITHUB_STEP_SUMMARY"' in "\n".join(passos)


def _comparacao(diferentes: list[dict[str, Any]]) -> dict[str, Any]:
    return {"folhas": 10, "excluidas": 2, "comparadas": 8, "iguais": 8 - len(diferentes), "diferentes": diferentes}


def test_o_resumo_da_checagem_bate_so_com_tudo_igual_e_nao_mostra_valores() -> None:
    texto, ok = r1.resumo_da_checagem(19, 30, 364, _comparacao([]), True)
    assert ok and texto.endswith("bate: todos os números registrados")
    assert "folhas de docs/resultados_numeros.json comparadas: 8; iguais: 8; diferentes: 0" in texto
    dif = [{"caminho": ["sinais", "auc"], "registrado": 0.6123, "regerado": 0.6124}]
    texto, ok = r1.resumo_da_checagem(19, 30, 364, _comparacao(dif), True)
    assert not ok and "  difere: sinais.auc" in texto and texto.endswith("NÃO BATE")
    assert "0.6123" not in texto and "0.6124" not in texto  # nenhum valor
    texto, ok = r1.resumo_da_checagem(19, 30, 364, _comparacao([]), False)
    assert not ok and "saída empresa a empresa com o SHA-256 registrado: não" in texto


def test_a_conferencia_nao_roda_em_pasta_com_arquivos_e_nao_grava_o_json(tmp_path: Path) -> None:
    (tmp_path / "x").write_text("x", encoding="utf-8")
    antes = (RAIZ / r1.JSON).read_bytes()
    with pytest.raises(SystemExit, match="não está vazia"):
        r1.conferir(tmp_path)
    assert (RAIZ / r1.JSON).read_bytes() == antes


def test_a_documentacao_da_checagem_mensal() -> None:
    assert "conferir PASTA" in (r1.__doc__ or "") and "checagem-mensal.yml" in (r1.__doc__ or "")
    texto = WORKFLOW.read_text(encoding="utf-8")
    assert "decisão de Roberto de 21/12/2026" in texto
    for doc in ("docs/como-reproduzir.md", "docs/en/how-to-reproduce.md"):  # PT e EN
        assert ".github/workflows/checagem-mensal.yml" in (RAIZ / doc).read_text(encoding="utf-8")
