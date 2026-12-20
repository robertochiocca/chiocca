"""O job manual de reprodução (achado BR-03; segunda execução pelo lacre do produto) e a contagem do BR-12, sem rede
e sem dados reais."""

from __future__ import annotations

import hashlib
import json
import re
import sys
import zipfile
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


def test_arquivos_pelo_lacre_do_produto() -> None:
    """DFP e FCA de 2010 a 2023 (por exercício); índice do IPE e FRE de 2010 a 2024 (por entrega); nada de 2025, sem
    ITR."""
    urls = r.urls()
    por_doc = {doc: sorted(int(m.group(2)) for u in urls if (m := r.DOC_NO_NOME.match(u.rsplit("/", 1)[1]))
                           and m.group(1) == doc) for doc in ("dfp", "fca", "fre", "ipe", "itr")}  # fmt: skip
    assert por_doc["dfp"] == por_doc["fca"] == list(range(2010, 2024))
    assert por_doc["fre"] == por_doc["ipe"] == list(range(2010, 2025)) and por_doc["itr"] == []
    assert r.LIMITE_DO_ANO == {"dfp": 2023, "itr": 2023, "fca": 2023, "fre": 2024, "ipe": 2024}
    assert all(u.startswith("https://dados.cvm.gov.br/") for u in urls)
    assert [u for u in urls if "_2024." in u] == [u for u in urls if re.search(r"/(fre|ipe)_cia_aberta_2024\.zip$", u)]


def _zip(caminho: Path, nome: str, linhas: list[dict[str, str]]) -> Path:
    texto = ";".join(linhas[0]) + "\n" + "".join(";".join(x.values()) + "\n" for x in linhas)
    with zipfile.ZipFile(caminho, "w") as z:
        z.writestr(nome, texto.encode("latin1"))
    return caminho


def test_guarda_dos_arquivos(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(r, "EMPRESA_ANO", tmp_path / "empresa_ano.csv")
    monkeypatch.setattr(r, "SINAIS", tmp_path / "sinais.csv")
    brutos, demo = tmp_path / "brutos", tmp_path / "demo"
    brutos.mkdir()
    (brutos / "dfp_cia_aberta_2023.zip").write_bytes(b"")
    (brutos / "fre_cia_aberta_2024.zip").write_bytes(b"")
    _zip(brutos / "ipe_cia_aberta_2024.zip", "ipe_cia_aberta_2024.csv",
         [{"Data_Entrega": "2024-01-02"}, {"Data_Entrega": "2024-12-31"}])  # fmt: skip
    assert r.guarda_arquivos(brutos, demo) == []
    assert r.arquivos_do_ano(2024, brutos) == ["fre_cia_aberta_2024.zip", "ipe_cia_aberta_2024.zip"]
    for nome in ("dfp_cia_aberta_2024.zip", "itr_cia_aberta_2024.zip", "fca_cia_aberta_2024.zip",
                 "fre_cia_aberta_2025.zip", "ipe_cia_aberta_2025.zip", "outro_2024.csv"):  # fmt: skip
        (brutos / nome).write_bytes(b"")
        assert r.guarda_arquivos(brutos, demo) == [f"bruto fora do lacre: {nome}"], nome
        (brutos / nome).unlink()
    _zip(brutos / "ipe_cia_aberta_2024.zip", "ipe_cia_aberta_2024.csv",
         [{"Data_Entrega": "2024-12-31"}, {"Data_Entrega": "2025-01-02"}])  # fmt: skip
    assert r.guarda_arquivos(brutos, demo) == ["ipe_cia_aberta_2024.zip: 1 linhas entregues depois de 2024-12-31"]
    (brutos / "ipe_cia_aberta_2024.zip").unlink()
    for caminho in ("investigacoes/9512/2024/2024-12-31/pt.json", "investigacoes/9512/2023/2025-01-02/pt.json"):
        (demo / caminho).parent.mkdir(parents=True)
        (demo / caminho).write_text("{}", encoding="utf-8")
        assert r.guarda_arquivos(brutos, demo)[0].startswith("investigação da demonstração fora do lacre")
        (demo / caminho).unlink()


def test_fre_conta_as_versoes_recebidas_depois(tmp_path: Path) -> None:
    z = _zip(tmp_path / "fre_cia_aberta_2024.zip", "fre_cia_aberta_2024.csv",
             [{"DT_RECEB": "2024-05-31"}, {"DT_RECEB": "2025-03-01"}, {"DT_RECEB": "2026-10-07"}])  # fmt: skip
    assert r.fre_depois_da_data_maxima(z) == (3, 2)


def _gh_pages(raiz: Path, arquivos: dict[str, bytes]) -> Path:
    for nome, conteudo in arquivos.items():
        (raiz / nome).parent.mkdir(parents=True, exist_ok=True)
        (raiz / nome).write_bytes(conteudo)
    manifesto = {"arquivos": {n: hashlib.sha256(c).hexdigest() for n, c in arquivos.items()}}
    (raiz / "manifesto.json").write_text(json.dumps(manifesto), encoding="utf-8")
    return raiz / "demo"


def test_demonstracao_do_gh_pages_conferida_pelo_manifesto(tmp_path: Path) -> None:
    arquivos = {"demo/manifesto.json": b"{}", "demo/investigacoes/9512/2023/2024-12-31/pt.json": b"{}",
                "demo/investigacoes/9512/2023/2024-12-31/pt.pdf": b"%PDF"}  # fmt: skip
    origem, destino = _gh_pages(tmp_path / "gh", arquivos), tmp_path / "web" / "demo"
    assert r.demonstracao(origem, destino) == {"arquivos": 3, "investigacoes": 1}
    assert (destino / "investigacoes/9512/2023/2024-12-31/pt.pdf").read_bytes() == b"%PDF"
    (origem / "investigacoes/9512/2023/2024-12-31/pt.pdf").write_bytes(b"outro")
    with pytest.raises(SystemExit, match="não confere"):
        r.demonstracao(origem, destino)
    fora = _gh_pages(tmp_path / "gh2", {"demo/investigacoes/1/2024/2024-12-31/pt.json": b"{}"})
    with pytest.raises(SystemExit, match="fora do lacre"):
        r.demonstracao(fora, tmp_path / "web2" / "demo")
    assert not (tmp_path / "web2" / "demo").exists()


def test_diferencas_so_com_nomes() -> None:
    a = {"x": 1, "secao": {"lista": [{"valor": "segredo 123"}], "igual": 2}, "so_a": 1}
    b = {"x": 1, "secao": {"lista": [{"valor": "outro 456"}], "igual": 2}}
    d = r.diferencas(a, b)
    assert d == ["secao.lista[].valor", "so_a"]
    assert not any("segredo" in x or "123" in x or "456" in x for x in d)
    assert r.diferencas({"l": [1, 2]}, {"l": [1]}) == ["l[] (tamanho)"]


def test_diagnostico_dos_exemplos_sem_valores(monkeypatch: pytest.MonkeyPatch) -> None:
    from chiocca.v2 import exemplos

    def gera(lang: str, gerado_em: str | None = None, data: str = exemplos.DATAS[0]) -> dict[str, object]:
        guardado = json.loads((exemplos.PASTA / f"{exemplos.nome(lang, data)}.json").read_text(encoding="utf-8"))
        if data == exemplos.DATAS[1]:
            raise ValueError("mensagem com dado 999")
        return guardado | {"leitura_documental": guardado["leitura_documental"] | {"nota": "valor secreto"}}

    monkeypatch.setattr(exemplos, "gerar", gera)
    linhas = r.diagnostico_exemplos()
    assert linhas[0] == (
        "exemplo 2022-04-30 pt: difere em leitura_documental.nota; sem os campos voláteis do download: difere em "
        "leitura_documental.nota"
    )
    assert linhas[-1] == "exemplo 2024-12-31 en: não gerado (ValueError)"
    assert not any("secreto" in x or "999" in x for x in linhas)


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
    assert "--tb=no" in texto and "-rA" in texto and "--deselect" not in texto  # os 4 testes de 2024 voltaram
    passos_ordem = [x.strip() for x in texto.splitlines() if x.strip().startswith(("run:", "ref:", "sparse-checkout:"))]
    ordem = [next(i for i, x in enumerate(passos_ordem) if chave in x) for chave in
             ("ref: gh-pages", "sparse-checkout: demo", "demonstracao gh-pages-demo/demo", "passo leitor",
              "guarda-arquivos", "diagnostico-exemplos", "motor_v2_br12", "pytest")]  # fmt: skip
    assert ordem == sorted(ordem)
    assert "persist-credentials: false" in texto
    # as tabelas do ENET vêm das cópias guardadas no dados-brutos, lidas antes dos passos do ENET e apagadas depois
    # (mudança c do mapa dos arquivos); o job não baixa tabela do ENET
    blocos = texto.split("\n      - ")
    [copia] = [b for b in blocos if "ref: dados-brutos" in b]
    assert "persist-credentials: false" in copia and "path: dados-brutos" in copia
    padroes = copia.split("sparse-checkout: |", 1)[1].splitlines()
    assert {x.strip() for x in padroes if x.strip().startswith("/")} == {"/manifesto.csv", "/brutos/*/enet/",
                                                                        "/cvm/enet/tabelas/"}  # fmt: skip
    ordem_enet = [next(i for i, b in enumerate(blocos) if chave in b) for chave in
                  ("ref: dados-brutos", "passo enet", "passo buscar_enet", "rm -rf dados-brutos")]  # fmt: skip
    assert ordem_enet == sorted(ordem_enet)
    for nome in ("enet", "buscar_enet"):
        comando = r.PASSOS[nome]
        assert comando[comando.index("--dados-brutos") + 1] == r.DADOS_BRUTOS_DO_JOB == "dados-brutos"
        assert comando[-1] == "--so-guardadas"
    assert r.PASSOS["enet"][:2] == ["-m", "chiocca.enet_guardado"]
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


def test_sem_campos_volateis_ignora_so_a_hora_do_download_e_o_hash_do_link() -> None:
    # decisão de Roberto de 30/11/2026 (BR-03): só esses dois campos saem da comparação
    url = "https://www.rad.cvm.gov.br/ENET/frmExibirArquivoFRE.aspx?NumeroSequencialDocumento=1&Tipo=PDF&Hash=AbC123"
    doc = {
        "notas": {"url": url, "sha256": "a" * 64, "bytes": 10, "paginas": 3, "baixado_em_utc": "2026-11-11T15:34:03Z"}
    }
    outro = {"notas": doc["notas"] | {"url": url.replace("AbC123", "XyZ789"), "baixado_em_utc": "2026-11-30T18:00:00Z"}}
    assert r.sem_campos_volateis(doc) == r.sem_campos_volateis(outro)
    assert r.sem_campos_volateis(doc)["notas"]["url"].endswith("&Tipo=PDF")
    assert r.sem_hash("x?Hash=1&b=2") == "x?b=2" and r.sem_hash("x?a=1&Hash=1&b=2") == "x?a=1&b=2"
    # o resto continua: o SHA-256, o tamanho, as páginas, o resto do link e os números
    for campo, valor in (
        ("sha256", "b" * 64),
        ("bytes", 11),
        ("paginas", 4),
        ("url", url.replace("Tipo=PDF", "Tipo=TXT")),
    ):
        mudado = {"notas": doc["notas"] | {campo: valor}}
        assert r.sem_campos_volateis(doc) != r.sem_campos_volateis(mudado), campo
    assert r.sem_campos_volateis([{"valor": 1.5}]) == [{"valor": 1.5}]


def test_diagnostico_da_amostra_da_demonstracao_sem_valores_nem_companhia(tmp_path: Path) -> None:
    indice = {
        "empresas": [
            {"cd_cvm": "111", "datas": {"2022-04-30": [2021]}},
            {"cd_cvm": "222", "datas": {"2024-12-31": [2023]}},
        ]
    }
    (tmp_path / "indice.json").write_text(json.dumps(indice), encoding="utf-8")
    base = {
        "numero": 7,
        "leitura_documental": {"documento": {"notas": {"url": "a?x=1&Hash=h1", "baixado_em_utc": "t1"}}},
    }
    for cd, ex, data in (("111", 2021, "2022-04-30"), ("222", 2023, "2024-12-31")):
        pasta = tmp_path / f"investigacoes/{cd}/{ex}/{data}"
        pasta.mkdir(parents=True)
        for lang in ("pt", "en"):
            (pasta / f"{lang}.json").write_text(json.dumps(base | {"gerado_em": "x"}), encoding="utf-8")

    def gerar(cd: str, ex: int, data: str, lang: str) -> dict[str, object]:
        volatil = {"leitura_documental": {"documento": {"notas": {"url": "a?x=1&Hash=h2", "baixado_em_utc": "t2"}}}}
        if cd == "222" and lang == "en":
            raise ValueError("mensagem com valor 999")
        return base | volatil | ({"numero": 8} if cd == "222" else {})

    assert r.entradas_da_amostra(indice) == [
        ("111", "2022-04-30", 2021),
        ("222", "2024-12-31", 2023),
        ("222", "2024-12-31", 2023),
    ]
    linhas = r.diagnostico_amostra(tmp_path, gerar)
    assert linhas[0] == (
        "amostra da demonstração 1/3 pt: difere em leitura_documental.documento.notas.baixado_em_utc, "
        "leitura_documental.documento.notas.url; sem os campos voláteis do download: igual"
    )
    assert linhas[2].endswith("sem os campos voláteis do download: difere em numero")
    assert linhas[3] == "amostra da demonstração 2/3 en: não gerada (ValueError)"
    texto = "\n".join(linhas)
    assert not any(x in texto for x in ("111", "222", "999", "h1", "h2", "t1", "t2"))
