"""O job manual de reprodução de 2010 a 2023 (achado BR-03) e a contagem do BR-12, sem rede e sem dados reais."""

from __future__ import annotations

import re
import sys
from pathlib import Path

import pandas as pd
import pytest

from chiocca.base import RAIZ
from chiocca.v2 import motor_v2_br12
from chiocca.v2 import reproducao_manual as r

WORKFLOW = RAIZ / ".github" / "workflows" / "reproducao-manual.yml"


def test_guarda_so_aceita_2023() -> None:
    r.guarda("2023")
    for pedido in ("2024", "2025", "2022", "2010-2024", ""):
        with pytest.raises(SystemExit, match="2010 a 2023"):
            r.guarda(pedido)


def test_nenhum_arquivo_de_2024_em_diante() -> None:
    urls = r.urls()
    anos = [int(m.group(1)) for u in urls if (m := r.ANO_NO_NOME.search(u))]
    assert min(anos) == 2010 and max(anos) == 2023 and len(anos) == 4 * 14
    for doc in ("dfp", "fca", "fre", "ipe"):
        assert sum(f"/{doc}_cia_aberta_" in u for u in urls) == 14, doc
    assert all(u.startswith("https://dados.cvm.gov.br/") for u in urls)


def test_guarda_dos_arquivos(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(r, "EMPRESA_ANO", tmp_path / "empresa_ano.csv")
    monkeypatch.setattr(r, "SINAIS", tmp_path / "sinais.csv")
    (tmp_path / "dfp_cia_aberta_2023.zip").write_bytes(b"")
    assert r.guarda_arquivos(tmp_path) == []
    (tmp_path / "dfp_cia_aberta_2024.zip").write_bytes(b"")
    assert r.guarda_arquivos(tmp_path) == ["bruto fora de 2010 a 2023: dfp_cia_aberta_2024.zip"]


def test_contagem_do_br12() -> None:
    sinais = pd.DataFrame({"exercicio": [2015, 2016, 2017, 2018, 2019], "cd_cvm": ["1", "2", "3", "4", "5"],
                           "dt_refer": ["2015-12-31", "2016-12-31", "2017-12-31", "2018-12-31", "2019-12-31"],
                           "amostra": ["nao_financeira"] * 4 + ["financeira"], "plano": ["nao_financeiro"] * 5,
                           "fonte": ["dados_abertos"] * 3 + ["enet", "dados_abertos"], "tipo": ["con"] * 5,
                           "DEPI": [None, None, None, None, None]})  # fmt: skip
    meta = pd.DataFrame(
        {"cd_cvm": ["1", "2", "3", "4", "5"], "dt_refer": list(sinais.dt_refer), "versao": [1, 2, 1, 1, 1]}
    )
    dep = pd.DataFrame({"cd_cvm": ["1", "2", "3"], "dt_refer": ["2015-12-31", "2016-12-31", "2017-12-31"],
                        "tipo": ["con"] * 3, "versao": [1, 2, 1], "conta_dva_t": ["7.04.01", "7.04.01", "7.04.01"],
                        "depreciacao_dva_t": [10.0, 10.0, 10.0], "conta_dva_t1": ["7.04.01", "7.05.01", None],
                        "depreciacao_dva_t1": [9.0, 9.0, None]})  # fmt: skip
    assert motor_v2_br12.contar_br12(sinais, meta, dep) == {"candidatas_ao_depi_pela_dva": 3, "com_a_dva_em_t_e_t1": 2,
                                                "com_contas_diferentes_em_t_e_t1": 1,
                                                "diferentes_por_exercicio": {"2016": 1}}  # fmt: skip


def test_passo_guarda_a_saida_fora_do_log(tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
                                          capsys: pytest.CaptureFixture[str]) -> None:  # fmt: skip
    monkeypatch.setattr(r, "LOGS", tmp_path)
    monkeypatch.setitem(r.PASSOS, "teste", ["-c", "print('companhia 12345: valor 1.0')"])
    assert r.passo("teste") == 0
    assert capsys.readouterr().out == "passo teste: ok\n"
    assert "12345" in (tmp_path / "teste.log").read_text(encoding="utf-8")
    monkeypatch.setitem(r.PASSOS, "falha", ["-c", "import sys; sys.exit(3)"])
    assert r.passo("falha") == 3
    assert "falhou (código 3" in capsys.readouterr().out
    assert sys.executable  # o passo roda no mesmo Python do job


def test_workflow_so_manual_sem_artefato_e_com_os_limites() -> None:
    texto = WORKFLOW.read_text(encoding="utf-8")
    gatilhos = texto[texto.index("\non:") : texto.index("\npermissions:")]
    assert "workflow_dispatch:" in gatilhos
    assert not re.search(r"^\s+(push|pull_request|schedule|workflow_run|repository_dispatch):", gatilhos, re.M)
    assert "upload-artifact" not in texto and "secrets." not in texto
    assert "permissions:\n  contents: read" in texto
    assert "--tb=no" in texto and "-rA" in texto
    passos = [linha for linha in texto.splitlines() if "reproducao_manual" in linha and "run:" in linha]
    assert passos[0].strip().endswith('guarda "$ULTIMO_EXERCICIO"')  # o pedido conferido antes de tudo
    assert not re.search(r"run:.*\$\{\{\s*inputs", texto)  # o pedido entra por variável de ambiente, não no comando
    assert "python -m chiocca.montar_base " not in texto and "dados baixar" not in texto
    # O env do job só aceita os contextos github, needs, strategy, matrix, vars, secrets e inputs; com outro (como
    # runner), o GitHub não valida o arquivo e registra uma execução com falha a cada push.
    env_do_job = texto[texto.index("    env:\n") : texto.index("    steps:")]
    assert set(re.findall(r"\$\{\{\s*(\w+)\.", env_do_job)) <= {
        "github",
        "needs",
        "strategy",
        "matrix",
        "vars",
        "secrets",
        "inputs",
    }
