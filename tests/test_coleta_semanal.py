"""A coleta semanal do Brasil (decisão de Roberto de 25/12/2026): só o cabeçalho dos arquivos da CVM e a lista de
conjuntos do portal; o resumo só com nomes de arquivo e de conjunto; e a sessão guarda o que mudou, sem abrir o que o
lacre fecha."""

from __future__ import annotations

import ast
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pytest

from chiocca import coleta_semanal as x
from chiocca import dados
from chiocca.enet_guardado import COLUNAS_DADOS_BRUTOS

RAIZ = Path(__file__).resolve().parents[1]
WORKFLOW = RAIZ / ".github" / "workflows" / "coleta-semanal.yml"
AGORA = datetime(2027, 1, 11, 9, 17, tzinfo=timezone.utc)
BASE = dados.BASE


def _url(nome: str) -> str:
    return f"{BASE}/DOC/{nome.split('_')[0].upper()}/DADOS/{nome}"


def _linha(nome: str, baixado: str, bytes_: int, **mais: str) -> dict[str, str]:
    return {"arquivo": nome, "url": _url(nome), "baixado_em_utc": baixado, "bytes": str(bytes_)} | mais


def _c(status: int, bytes_: int | None = None, modificado: str | None = None) -> x.Cabecalho:
    m = datetime.fromisoformat(modificado).replace(tzinfo=timezone.utc) if modificado else None
    return x.Cabecalho(status, bytes_, m)


def test_os_arquivos_olhados_sao_os_cinco_conjuntos_ate_o_ano_corrente() -> None:
    lista = x.enderecos(AGORA.date())
    assert lista[0] == _url("dfp_cia_aberta_2010.zip") and lista[-1] == _url("ipe_cia_aberta_2027.zip")
    assert _url("itr_cia_aberta_2011.zip") in lista and _url("itr_cia_aberta_2010.zip") not in lista
    assert len(lista) == len(set(lista)) == 5 * 18 - 1
    assert {u.split("/")[-3] for u in lista} == {"DFP", "ITR", "FCA", "FRE", "IPE"}
    assert x.BASE == dados.BASE and x.AGENTE == dados.AGENTE


def test_a_copia_guardada_que_vale_e_a_ultima_baixada_da_cvm() -> None:
    linhas = [
        _linha("dfp_cia_aberta_2022.zip", "2026-11-23T21:59:24Z", 10),
        _linha("dfp_cia_aberta_2022.zip", "2026-12-08T18:41:40Z", 11),
        _linha("dfp_cia_aberta_2022.zip", "2026-12-25T15:46:47Z", 99, url=""),  # a versão sem nomes não é download
    ]
    [(url, (bytes_, quando))] = x.guardadas(linhas).items()
    assert (url, bytes_) == (_url("dfp_cia_aberta_2022.zip"), 11)
    assert quando == datetime(2026, 12, 8, 18, 41, 40, tzinfo=timezone.utc)


@pytest.mark.parametrize(
    ("cabecalho", "guardada", "situacao"),
    [
        (_c(200, 11, "2027-01-10T10:00:00"), 10, x.TAMANHO),
        (_c(200, 11, "2026-12-01T10:00:00"), 10, x.TAMANHO),
        (_c(200, 10, "2027-01-10T10:00:00"), 10, x.DATA),
        (_c(200, 10, "2026-12-01T10:00:00"), 10, x.IGUAL),
        (_c(200, 10, None), 10, x.IGUAL),
        (_c(200, None, None), 10, x.SEM_RESPOSTA),
        (_c(200, 10, "2027-01-10T10:00:00"), None, x.SEM_COPIA),
        (_c(404), None, x.FORA),
        (_c(404), 10, x.SAIU),
        (_c(0), 10, x.SEM_RESPOSTA),
        (_c(403), None, x.SEM_RESPOSTA),
    ],
)
def test_a_situacao_de_cada_arquivo(cabecalho: x.Cabecalho, guardada: int | None, situacao: str) -> None:
    copia = None if guardada is None else (guardada, datetime(2026, 12, 25, tzinfo=timezone.utc))
    assert x.situacao(cabecalho, copia) == situacao


def _resumo(conjuntos: list[str] | None = None) -> tuple[str, dict[str, Any]]:
    respostas = {
        _url("dfp_cia_aberta_2010.zip"): _c(200, 5, "2024-08-05T00:00:00"),
        _url("dfp_cia_aberta_2025.zip"): _c(200, 8, "2027-01-10T10:37:00"),
        _url("itr_cia_aberta_2026.zip"): _c(200, 9, "2027-01-10T10:50:46"),
        _url("dfp_cia_aberta_2027.zip"): _c(404),
        _url("fre_cia_aberta_2024.zip"): _c(0),
        _url("fca_cia_aberta_2023.zip"): _c(200, 4, "2027-01-10T10:37:00"),
    }
    copias = x.guardadas([
        _linha("dfp_cia_aberta_2010.zip", "2026-11-23T21:59:16Z", 5),
        _linha("dfp_cia_aberta_2025.zip", "2026-11-23T21:59:26Z", 7),
        _linha("fre_cia_aberta_2024.zip", "2026-11-23T21:59:51Z", 3),
        _linha("fca_cia_aberta_2023.zip", "2026-12-08T18:41:42Z", 4),
    ])  # fmt: skip
    anterior = {"lido_em": "2027-01-04T09:17:00Z", "conjuntos": ["cadastro", "distrpubl", "fi-cad"]}
    return x.resumo(respostas, copias, conjuntos, anterior, AGORA)


def test_o_resumo_diz_o_que_mudou_e_os_conjuntos_novos() -> None:
    texto, lista = _resumo(["cadastro", "distrpubl", "leilao-novo"])
    assert "arquivos olhados: 6" in texto
    assert "com tamanho diferente do da última cópia guardada: 1\n  dfp_cia_aberta_2025.zip: 8 bytes" in texto
    assert "com data nova e o mesmo tamanho: 1\n  fca_cia_aberta_2023.zip" in texto
    assert "sem cópia guardada: 1\n  itr_cia_aberta_2026.zip" in texto
    assert "não responderam: 1\n  fre_cia_aberta_2024.zip" in texto
    assert "ainda não publicados: 1" in texto and "iguais à última cópia guardada: 1" in texto
    assert "conjuntos de dados do portal: 3 (a lista anterior é de 04/01/2027)" in texto
    assert "novos: 1\n  leilao-novo" in texto and "que saíram: 1\n  fi-cad" in texto
    assert lista == {"lido_em": "2027-01-11T09:17:00Z", "conjuntos": ["cadastro", "distrpubl", "leilao-novo"]}
    # a lista que o portal não deu não é trocada por uma vazia: a da semana anterior continua valendo
    texto, lista = _resumo(None)
    assert "a lista do portal não respondeu" in texto and lista["lido_em"] == "2027-01-04T09:17:00Z"


def test_a_sessao_acha_no_resumo_os_arquivos_a_guardar() -> None:
    texto, _ = _resumo(["cadastro"])
    assert x.a_guardar(texto) == [_url("dfp_cia_aberta_2025.zip"), _url("fca_cia_aberta_2023.zip"),
                                  _url("itr_cia_aberta_2026.zip")]  # fmt: skip


def test_o_ultimo_resumo_sai_do_log_da_execucao() -> None:
    texto, _ = _resumo(["cadastro"])
    log = "\n".join(
        f"2027-01-11T09:18:00.1234567Z {v}" for v in ["antes", x.INICIO, *texto.split("\n"), x.FIM, "depois"]
    )
    pedidos: list[str] = []

    def gh(caminho: str) -> str:
        pedidos.append(caminho)
        if "/workflows/" in caminho:
            return json.dumps({"workflow_runs": [{"id": 7, "created_at": "2027-01-11T09:17:02Z"}]})
        return json.dumps({"jobs": [{"id": 9}]}) if caminho.endswith("/jobs") else log

    assert x.ultimo(gh) == texto
    assert [p.split("chiocca/actions/")[1] for p in pedidos] \
        == ["workflows/coleta-semanal.yml/runs?status=completed&per_page=1", "runs/7/jobs", "jobs/9/logs"]  # fmt: skip
    with pytest.raises(SystemExit, match="nenhuma execução"):
        x.ultimo(lambda _: json.dumps({"workflow_runs": []}))


def test_guarda_o_que_mudou_no_privado_sem_abrir(tmp_path: Path) -> None:
    """De 2024 em diante, o arquivo é guardado sem abrir: um conteúdo que nem é zip passa."""
    db, pv = tmp_path / "db", tmp_path / "pv"
    db.mkdir()
    (db / "manifesto.csv").write_text(",".join(COLUNAS_DADOS_BRUTOS) + "\n", encoding="utf-8")
    feitos = x.guarda([_url("dfp_cia_aberta_2025.zip"), _url("itr_cia_aberta_2026.zip")], db, pv,
                      lambda url: url.encode(), lambda: AGORA, lambda _: None)  # fmt: skip
    assert [f["caminho"] for f in feitos] == ["cvm/dados-abertos/dfp/2027-01-11/dfp_cia_aberta_2025.zip",
                                              "cvm/dados-abertos/itr/2027-01-11/itr_cia_aberta_2026.zip"]  # fmt: skip
    assert (pv / feitos[0]["caminho"]).read_bytes() == _url("dfp_cia_aberta_2025.zip").encode()
    linhas = (db / "manifesto.csv").read_text(encoding="utf-8").splitlines()
    assert len(linhas) == 3 and all("chiocca-dados-privados: cvm/dados-abertos/" in v for v in linhas[1:])
    assert not any("sem_nomes" in f for f in feitos) and not list(db.rglob("*.zip"))


def test_so_olha_o_cabecalho() -> None:
    """O módulo só faz pedidos HEAD aos arquivos; a única página que lê é a lista de conjuntos do portal."""
    arvore = ast.parse(Path(x.__file__).read_text(encoding="utf-8"))
    pedidos = [n for n in ast.walk(arvore) if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "Request"]
    metodos = [k.value.value for n in pedidos for k in n.keywords if k.arg == "method"
               and isinstance(k.value, ast.Constant)]  # fmt: skip
    assert len(pedidos) == 2 and metodos == ["HEAD"]
    topo = {a.name.split(".")[0] for n in arvore.body if isinstance(n, ast.Import) for a in n.names}
    topo |= {(n.module or "").split(".")[0] for n in arvore.body if isinstance(n, ast.ImportFrom)}
    assert not topo & {"chiocca", "pandas", "numpy", "zipfile"}  # o job semanal não abre arquivo nem instala nada


def _corpo() -> str:
    texto = WORKFLOW.read_text(encoding="utf-8")
    return "\n".join(v for v in texto.splitlines() if not v.lstrip().startswith("#"))


def test_o_workflow_roda_uma_vez_por_semana_so_com_leitura() -> None:
    corpo = _corpo()
    cron = corpo.split('cron: "', 1)[1].split('"', 1)[0].split()
    assert corpo.count("cron:") == 1 and cron[2:4] == ["*", "*"] and cron[4] == "1" and int(cron[0]) not in (0, 30)
    assert "\npermissions:\n  contents: read\n  actions: read\n\njobs:" in corpo and corpo.count("permissions") == 1
    for proibido in ("chiocca-dados-privados", "secrets.", "git push", "write", "gh-pages", "baixar", "pip install"):
        assert proibido not in corpo, proibido
    assert corpo.count("uses: actions/checkout") == corpo.count("persist-credentials: false") == 2
    assert "ref: dados-brutos" in corpo and "/manifesto.csv" in corpo
    assert "python -m chiocca.coleta_semanal olhar" in corpo


def test_a_primeira_lista_do_portal_esta_no_repositorio() -> None:
    d = json.loads((RAIZ / x.PRIMEIRA_LISTA).read_text(encoding="utf-8"))
    assert d["lido_em"].startswith("2026-12-25T") and d["conjuntos"] == sorted(d["conjuntos"])
    assert "cia_aberta-doc-dfp" in d["conjuntos"] and len(d["conjuntos"]) == 56
