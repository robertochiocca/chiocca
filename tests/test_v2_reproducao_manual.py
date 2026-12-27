"""O job manual de reprodução (achado BR-03; segunda execução pelo lacre do produto) e a contagem do BR-12, sem rede
e sem dados reais."""

from __future__ import annotations

import fnmatch
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path
from typing import Any

import pandas as pd
import pytest

from chiocca import enet_guardado, sem_nomes
from chiocca.base import RAIZ
from chiocca.formato import inteiro
from chiocca.v2 import motor_v2_br12
from chiocca.v2 import reproducao_manual as r
from chiocca.v2.leitor import enet_documentos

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
    reproducao = texto[texto.index("\n  reproducao:") : texto.index("\n  dados-do-dia:")]
    assert "    if: inputs.modo == 'reproducao'" in reproducao
    assert "fetch-depth: 0" in reproducao.split("\n      - ")[1]  # o histórico inteiro, como no CI, para os testes
    blocos = reproducao.split("\n      - ")
    [copia] = [b for b in blocos if "ref: dados-brutos" in b]
    assert "persist-credentials: false" in copia and "path: dados-brutos" in copia
    padroes = _padroes(copia)
    assert {"/manifesto.csv", "/brutos/*/enet/", "/cvm/enet/tabelas/", "/cvm/sem-nomes/"} <= padroes
    # os dados abertos da CVM também vêm das cópias guardadas (decisão de Roberto de 21/12/2026): só os nomes do lacre,
    # e nenhum arquivo com dado de pessoa (BR-19, opção A): a DFP, o FCA e o cadastro pela versão sem nomes, e nem o FRE
    # nem o IPE
    assert {n for n in r.nomes() if _no_padrao(f"brutos/2026-11-23/{n}", padroes)} == {
        "meta_dfp_cia_aberta_txt.zip", "fca_cia_aberta.zip", "meta_cad_cia_aberta.txt"}  # fmt: skip
    com_versao = [n for n in r.nomes() if re.fullmatch(r"cad_cia_aberta\.csv|(dfp|fca)_cia_aberta_\d{4}\.zip", n)]
    assert len(com_versao) == 29
    assert all(_no_padrao(sem_nomes.caminho_sem_nomes(n, "2026-12-22"), padroes) for n in com_versao)
    fora = [f"{d}_cia_aberta_{a}.zip" for d in ("dfp", "fca", "itr", "fre", "ipe") for a in range(2009, 2031)]
    fora += ["cad_cia_aberta.csv"]
    assert not [n for n in fora if _no_padrao(f"brutos/2026-11-23/{n}", padroes)]
    ordem_enet = [next(i for i, b in enumerate(blocos) if chave in b) for chave in
                  ("ref: dados-brutos", "copiar dados-brutos", "reproducao_manual conferir", "passo montar",
                   "passo enet", "passo buscar_enet", "rm -rf dados-brutos")]  # fmt: skip
    assert ordem_enet == sorted(ordem_enet)
    assert "reproducao_manual baixar" not in texto and not hasattr(r, "baixar")  # o job não baixa os dados do dia
    # os documentos do leitor: conferidos pelo SHA-256 da lista do inventário; se algum não bater, o passo para
    [leitor] = [i for i, b in enumerate(blocos) if "passo leitor" in b]
    assert "conferir-leitor" in blocos[leitor + 1] and "continue-on-error" not in blocos[leitor + 1]
    # o modo à parte: só o manifesto do dados-brutos, e o comando que só diz quais arquivos do dia mudaram
    dia = texto[texto.index("\n  dados-do-dia:") :]
    assert "    if: inputs.modo == 'dados-do-dia'" in dia and "persist-credentials: false" in dia
    assert 'guarda "$ULTIMO_EXERCICIO"' in dia and "reproducao_manual dados-do-dia dados-brutos" in dia
    [manifesto] = [b for b in dia.split("\n      - ") if "ref: dados-brutos" in b]
    assert _padroes(manifesto) == {"/manifesto.csv"}
    assert "options:\n          - reproducao\n          - dados-do-dia" in gatilhos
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


def _padroes(bloco: str) -> set[str]:
    linhas = bloco.split("sparse-checkout: |", 1)[1].splitlines()
    return {x.strip() for x in linhas if x.strip().startswith("/")}


def _no_padrao(caminho: str, padroes: set[str]) -> bool:
    """O caminho dentro de algum padrão do sparse-checkout (sem cone: `*` não passa de uma pasta)."""
    partes = caminho.split("/")
    for padrao in padroes:
        p = padrao.strip("/").split("/")
        if len(p) <= len(partes) and all(fnmatch.fnmatchcase(a, b) for a, b in zip(partes, p, strict=False)):
            if len(p) == len(partes) or padrao.endswith("/"):
                return True
    return False


def test_copias_escolhidas_pela_regra_da_reproducao_do_estudo_1(monkeypatch: pytest.MonkeyPatch) -> None:
    """A cópia com os bytes de 07/11/2026, se houver; senão, a de 23/11/2026; nada do ENET; sem cópia, o nome falta."""
    from chiocca import reproducao_estudo_1

    assert r.DATA_DAS_TROCAS == reproducao_estudo_1.DATA_DAS_TROCAS == "2026-11-23"
    monkeypatch.setattr(r, "urls", lambda: [f"https://x/{n}" for n in ("a.zip", "b.zip", "c.zip", "d.zip")])
    linhas = [
        {"caminho": "brutos/2026-11-23/a.zip", "arquivo": "a.zip", "sha256": "1"},
        {"caminho": "brutos/2026-12-08/a.zip", "arquivo": "a.zip", "sha256": "0"},  # os bytes de 07/11
        {"caminho": "brutos/2026-11-23/b.zip", "arquivo": "b.zip", "sha256": "2"},
        {"caminho": "brutos/2026-12-08/b.zip", "arquivo": "b.zip", "sha256": "3"},
        {"caminho": "brutos/2026-11-23/enet/c.zip", "arquivo": "c.zip", "sha256": "4"},  # do ENET: não conta
        {"caminho": "", "arquivo": "d.zip", "sha256": "5"},  # fora do branch (no privado)
    ]
    escolhidas, faltam = r.copias_escolhidas(linhas, {"a.zip": "0", "b.zip": "9"})
    assert [(e["arquivo"], e["caminho"], e["igual_a_07_11"]) for e in escolhidas] == [
        ("a.zip", "brutos/2026-12-08/a.zip", True), ("b.zip", "brutos/2026-11-23/b.zip", False)]  # fmt: skip
    assert faltam == ["c.zip", "d.zip"]


def _branch(raiz: Path, arquivos: dict[str, bytes]) -> Path:
    raiz.mkdir()
    linhas = ["caminho,arquivo,sha256"]
    for caminho, conteudo in arquivos.items():
        (raiz / caminho).parent.mkdir(parents=True, exist_ok=True)
        (raiz / caminho).write_bytes(conteudo)
        linhas.append(f"{caminho},{caminho.rsplit('/', 1)[1]},{hashlib.sha256(conteudo).hexdigest()}")
    (raiz / "manifesto.csv").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    return raiz


def test_copiar_confere_tudo_antes_e_nao_baixa_nada(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(r, "urls", lambda: ["https://x/a.zip", "https://x/b.csv"])
    monkeypatch.setattr(r.dados, "_baixa", lambda url: pytest.fail("o job não baixa os dados do dia"))
    db = _branch(tmp_path / "db", {"brutos/2026-11-23/a.zip": b"A", "brutos/2026-11-23/b.csv": b"B"})
    registro = tmp_path / "manifesto_brutos.csv"
    registro.write_text(f"arquivo,sha256\na.zip,{hashlib.sha256(b'A').hexdigest()}\nb.csv,velho\n", encoding="utf-8")
    brutos = tmp_path / "brutos"
    assert r.copiar(db, brutos, registro, cadeia={}) == {"arquivos": 2, "bytes": 2, "com_os_bytes_de_07_11": 1,
                                                         "de_2026_11_23": 1, "sem_nomes": 0, "do_privado": 0,
                                                         "so_no_ambiente_do_agente": 0}  # fmt: skip
    assert (brutos / "a.zip").read_bytes() == b"A" and (brutos / "b.csv").read_bytes() == b"B"
    assert not r.sem_os_originais(brutos)
    # uma cópia que não confere com o manifesto do branch, ou que falta: nada é copiado, e o passo diz quais
    (db / "brutos/2026-11-23/b.csv").write_bytes(b"outro")
    outra = tmp_path / "outra"
    with pytest.raises(SystemExit, match=r"b\.csv: a cópia \(dados_brutos\) não confere com o SHA-256"):
        r.copiar(db, outra, registro, cadeia={})
    (db / "brutos/2026-11-23/a.zip").unlink()
    with pytest.raises(SystemExit, match=r"(?s)a\.zip: a\.zip não está na cópia \(dados_brutos\).*b\.csv"):
        r.copiar(db, outra, registro, cadeia={})
    assert not outra.exists()


def test_copiar_sem_dado_de_pessoa_no_actions_e_com_os_originais_no_ambiente_do_agente(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """BR-19, opção A: no Actions, a versão sem nomes pela cadeia e nada do FRE nem do IPE (com a marca); com o clone
    do privado, os originais, com o SHA-256 conferido (e sem a marca)."""
    nomes = ["cad_cia_aberta.csv", "fre_cia_aberta_2020.zip", "meta_cad_cia_aberta.txt"]
    monkeypatch.setattr(r, "urls", lambda: [f"https://x/{n}" for n in nomes])
    db = _branch(tmp_path / "db", {"brutos/2026-11-23/cad_cia_aberta.csv": b"CAD",
                                   "brutos/2026-11-23/fre_cia_aberta_2020.zip": b"FRE",
                                   "brutos/2026-11-23/meta_cad_cia_aberta.txt": b"META",
                                   "cvm/sem-nomes/cadastro/2026-12-22/cad_cia_aberta.csv": b"SEM"})  # fmt: skip
    for n in ("cad_cia_aberta.csv", "fre_cia_aberta_2020.zip"):
        (db / "brutos/2026-11-23" / n).unlink()  # os originais saíram do branch
    sha = {x: hashlib.sha256(x).hexdigest() for x in (b"CAD", b"FRE", b"META", b"SEM")}
    registro = tmp_path / "manifesto_brutos.csv"
    registro.write_text("arquivo,sha256\n" + "".join(f"{n},{s}\n" for n, s in zip(nomes, sha.values(), strict=False)),
                        encoding="utf-8")  # fmt: skip
    cadeia = {sha[b"CAD"]: {"caminho": "cvm/sem-nomes/cadastro/2026-12-22/cad_cia_aberta.csv", "sha256": sha[b"SEM"]}}
    brutos = tmp_path / "brutos"
    c = r.copiar(db, brutos, registro, cadeia=cadeia)
    assert (c["arquivos"], c["sem_nomes"], c["do_privado"], c["so_no_ambiente_do_agente"]) == (2, 1, 0, 1)
    assert (brutos / "cad_cia_aberta.csv").read_bytes() == b"SEM" and not (brutos / "fre_cia_aberta_2020.zip").exists()
    assert r.sem_os_originais(brutos)
    assert json.loads((brutos / r.MARCA_SEM_NOMES).read_text(encoding="utf-8")) == {
        "sem_nomes": ["cad_cia_aberta.csv"], "fora": ["fre_cia_aberta_2020.zip"]}  # fmt: skip
    # o passo seguinte do job, com o que o copiar deixou (os dois em sequência, como a execução de 25/12/2026 pedia)
    assert r.conferir(brutos, registro) == {"iguais_ao_manifesto": 1, "diferentes_do_manifesto": [],
                                            "sem_linha_no_manifesto": [], "versoes_sem_nomes": 1,
                                            "so_no_ambiente_do_agente": 1}  # fmt: skip
    priv = tmp_path / "privados"
    for n, b in (("cvm/dados-abertos/cadastro/2026-11-23/cad_cia_aberta.csv", b"CAD"),
                 ("cvm/dados-abertos/fre/2026-11-23/fre_cia_aberta_2020.zip", b"FRE")):  # fmt: skip
        (priv / n).parent.mkdir(parents=True, exist_ok=True)
        (priv / n).write_bytes(b)
    c = r.copiar(db, brutos, registro, privados=priv, cadeia=cadeia)
    assert (c["arquivos"], c["sem_nomes"], c["do_privado"], c["so_no_ambiente_do_agente"]) == (3, 0, 2, 0)
    assert (brutos / "cad_cia_aberta.csv").read_bytes() == b"CAD" and not r.sem_os_originais(brutos)
    assert r.conferir(brutos, registro)["iguais_ao_manifesto"] == 3
    (priv / "cvm/dados-abertos/fre/2026-11-23/fre_cia_aberta_2020.zip").write_bytes(b"outro")
    with pytest.raises(SystemExit, match=r"fre_cia_aberta_2020\.zip: a cópia \(privado\) não confere"):
        r.copiar(db, tmp_path / "outra", registro, privados=priv, cadeia=cadeia)


def test_conferir_sem_os_originais_conta_a_parte_o_que_o_copiar_declarou(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """A falha da execução de 25/12/2026: sem os originais (BR-19), o FRE e o IPE não entram no job, e o `conferir`
    pedia os dois. O que a marca do `copiar` declara sai à parte; o que falta sem estar na marca ainda para o passo."""
    nomes = ["cad_cia_aberta.csv", "fre_cia_aberta_2010.zip", "meta_cad_cia_aberta.txt", "meta_dfp_cia_aberta_txt.zip"]
    monkeypatch.setattr(r, "urls", lambda: [f"https://x/{n}" for n in nomes])
    brutos, manifesto = tmp_path / "brutos", tmp_path / "manifesto_brutos.csv"
    brutos.mkdir()
    for n, b in ((nomes[0], b"SEM"), (nomes[2], b"META"), (nomes[3], b"OUTRO")):
        (brutos / n).write_bytes(b)
    sha = [hashlib.sha256(b).hexdigest() for b in (b"CAD", b"FRE", b"META", b"DFP")]
    linhas = [f"{n},{s}\n" for n, s in zip(nomes, sha, strict=True)]
    manifesto.write_text("arquivo,sha256\n" + "".join(linhas), encoding="utf-8")
    marca = brutos / r.MARCA_SEM_NOMES
    marca.write_text(json.dumps({"sem_nomes": nomes[:1], "fora": nomes[1:2]}), encoding="utf-8")
    esperado = {"iguais_ao_manifesto": 1, "diferentes_do_manifesto": nomes[3:], "sem_linha_no_manifesto": [],
                "versoes_sem_nomes": 1, "so_no_ambiente_do_agente": 1}  # fmt: skip
    assert r.conferir(brutos, manifesto) == esperado
    # o que falta sem estar na marca para o passo, com o nome e sem traceback
    marca.write_text(json.dumps({"sem_nomes": nomes[:1], "fora": []}), encoding="utf-8")
    with pytest.raises(SystemExit, match=r"fre_cia_aberta_2010\.zip"):
        r.conferir(brutos, manifesto)
    # com os originais (sem a marca), tudo é comparado, como antes
    marca.unlink()
    (brutos / nomes[1]).write_bytes(b"FRE")
    c = r.conferir(brutos, manifesto)
    assert (c["iguais_ao_manifesto"], c["diferentes_do_manifesto"]) == (2, [nomes[0], nomes[3]])
    assert (c["versoes_sem_nomes"], c["so_no_ambiente_do_agente"]) == (0, 0)


def test_o_diagnostico_dos_exemplos_so_roda_com_os_originais(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(r.dados, "BRUTOS", tmp_path)
    (tmp_path / r.MARCA_SEM_NOMES).write_text("{}", encoding="utf-8")
    monkeypatch.setattr(r, "diagnostico_exemplos", lambda: pytest.fail("lê o parecer, o IPE e o FRE"))
    assert r.main(["diagnostico-exemplos"]) == 0
    assert "só no ambiente do agente" in capsys.readouterr().out


def test_dados_do_dia_so_diz_quais_mudaram_sem_gravar(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(r, "urls", lambda: ["https://x/a.zip", "https://x/b.zip", "https://x/c.zip"])
    db = _branch(tmp_path / "db", {"brutos/2026-11-23/a.zip": b"A", "brutos/2026-11-23/b.zip": b"B"})
    registro = tmp_path / "manifesto_brutos.csv"
    registro.write_text("arquivo,sha256\n", encoding="utf-8")
    antes = sorted(tmp_path.rglob("*"))
    do_dia = {"https://x/a.zip": b"A", "https://x/b.zip": b"B2", "https://x/c.zip": b"C"}
    assert r.dados_do_dia(db, registro, do_dia.__getitem__) == {"iguais": ["a.zip"], "mudaram": ["b.zip"],
                                                                "sem_copia_guardada": ["c.zip"]}  # fmt: skip
    assert sorted(tmp_path.rglob("*")) == antes  # nada gravado


def _investigacao(demo: Path, cd: str, num: str, notas: str | None, relatorio: str | None) -> None:
    doc: dict = {"num_doc": num}
    doc |= {"notas": {"sha256": notas}} if notas else {}
    doc |= {"relatorio": {"sha256": relatorio}} if relatorio else {}
    pasta = demo / "investigacoes" / cd / "2020" / "2021-04-30"
    pasta.mkdir(parents=True)
    for lang in ("pt", "en"):
        inv = {"exercicios": [{"num_doc": num, "situacao": "ok"}], "leitura_documental": {"documento": doc}}
        (pasta / f"{lang}.json").write_text(json.dumps(inv), encoding="utf-8")


def _no_cache(cache: Path, num: str, tipo: str, conteudo: bytes | None) -> None:
    (cache / num).mkdir(parents=True, exist_ok=True)
    meta: dict = {"sem_conteudo": True} if conteudo is None else {"arquivo": f"{tipo}.bin"}
    if conteudo is not None:
        (cache / num / f"{tipo}.bin").write_bytes(conteudo)
    (cache / num / f"{tipo}.json").write_text(json.dumps(meta), encoding="utf-8")


def _inventario(raiz: Path, documentos: list[dict]) -> None:
    arq = raiz / "docs" / "auditoria" / "inventario_dados_brutos.json"
    arq.parent.mkdir(parents=True, exist_ok=True)
    arq.write_text(json.dumps({"documentos_do_leitor": {"documentos": documentos}}), encoding="utf-8")


def test_documentos_do_leitor_conferidos_pela_lista_do_inventario(tmp_path: Path) -> None:
    """Decisão de Roberto de 21/12/2026: a lista é a do inventário (os bytes de 11/11/2026, guardados), não a do
    gh-pages; o que o passo do leitor baixa sai da demonstração, mas o SHA-256 esperado sai do inventário."""
    h = lambda b: hashlib.sha256(b).hexdigest()  # noqa: E731
    demo, cache, raiz = tmp_path / "demo", tmp_path / "cache", tmp_path / "raiz"
    for i, num in enumerate(("10", "20", "30", "40"), start=1):
        _investigacao(demo, str(i), num, h(b"outro"), h(b"outro"))  # o SHA-256 da demonstração não conta
    _inventario(raiz, [{"num_doc": "10", "notas": h(b"n10"), "relatorio": h(b"r10")},
                       {"num_doc": "20", "notas": h(b"n20"), "relatorio": h(b"r20")},
                       {"num_doc": "30", "notas": h(b"n30")}])  # fmt: skip
    assert r.documentos_esperados(raiz) == {"10": {"notas": h(b"n10"), "relatorio": h(b"r10")},
                                            "20": {"notas": h(b"n20"), "relatorio": h(b"r20")},
                                            "30": {"notas": h(b"n30")}}  # fmt: skip
    _no_cache(cache, "10", "notas", b"n10")
    _no_cache(cache, "10", "relatorio", b"r10")
    _no_cache(cache, "20", "notas", b"outro PDF")
    _no_cache(cache, "20", "relatorio", None)
    _no_cache(cache, "30", "notas", b"n30")
    _no_cache(cache, "40", "notas", b"n40")
    assert r.conferir_leitor(demo, cache, raiz) == (3, [
        "documento 20 (notas): SHA-256 diferente do do inventário",
        "documento 20 (relatorio): o ENET não tem o grupo",
        "documento 30 (relatorio): sem SHA-256 no inventário",
        "documento 40 (notas): sem SHA-256 no inventário",
        "documento 40 (relatorio): sem SHA-256 no inventário"])  # fmt: skip
    (cache / "10" / "notas.json").unlink()
    nao_veio = "documento 10 (notas): não baixado"
    assert f"{nao_veio} (o passo do leitor não guardou o motivo)" in r.conferir_leitor(demo, cache, raiz)[1]
    r.grava_falhas({("10", "notas"): "o site da CVM recusou o pedido (HTTP 403)"}, cache)
    assert f"{nao_veio} (o site da CVM recusou o pedido (HTTP 403))" in r.conferir_leitor(demo, cache, raiz)[1]
    r.grava_falhas({}, cache)  # nada falhou: o motivo de uma execução antiga não fica
    assert not r.falhas_do_leitor(cache)


class _LeitorSintetico:
    """As duas funções do leitor registrado, sem rede: recusa cada arquivo nas primeiras vezes pedidas, e só vale dentro
    da conexão única (`enet_guardado.uma_conexao_por_sessao`)."""

    def __init__(self, recusas: dict[tuple[str, str], list[Exception]], sem_grupo: tuple[tuple[str, str], ...] = ()):
        self.recusas, self.sem_grupo, self.original = recusas, sem_grupo, enet_documentos._abre
        self.pedidos: list[tuple[str, str]] = []

    def pede(self, tipo: str) -> Any:
        def f(num: str, pasta: Path) -> tuple[bytes | None, dict[str, Any]]:
            assert enet_documentos._abre is not self.original, "o documento foi pedido fora da conexão única"
            self.pedidos.append((num, tipo))
            if self.recusas.get((num, tipo)):
                raise self.recusas[num, tipo].pop(0)
            _no_cache(pasta, num, tipo, None if (num, tipo) in self.sem_grupo else f"{tipo}{num}".encode())
            return (None if (num, tipo) in self.sem_grupo else b"x"), {}

        return f


def _demo_com(tmp_path: Path, *nums: str) -> Path:
    for i, num in enumerate(nums, start=1):
        _investigacao(tmp_path / "demo", str(i), num, "h", "h")
    return tmp_path / "demo"


def test_cada_documento_do_leitor_por_uma_conexao_so_com_pausa_e_novas_tentativas(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Item 1a da resposta de Roberto de 25/12/2026: como as 100 notas explicativas; o que o site recusa volta no fim da
    lista, até `VOLTAS` passadas, e o que não vier fica com o motivo. O leitor registrado não muda."""
    recusa = enet_documentos.FalhaDocumento
    leitor = _LeitorSintetico(
        {("10", "relatorio"): [recusa("HTTP 403")], ("20", "notas"): [recusa("HTTP 403")] * 99,
         ("20", "relatorio"): [OSError("a companhia tal"), recusa("página do documento sem o menu (sessão reduzida)")]},
        sem_grupo=(("30", "relatorio"),),
    )  # fmt: skip
    monkeypatch.setattr(enet_documentos, "notas", leitor.pede("notas"))
    monkeypatch.setattr(enet_documentos, "relatorio_do_auditor", leitor.pede("relatorio"))
    demo, cache, pausas = _demo_com(tmp_path, "10", "20", "30"), tmp_path / "cache", []  # type: ignore[var-annotated]
    contas = r.baixar_leitor(demo, cache, espera=pausas.append)
    primeira = [(n, t) for n in ("10", "20", "30") for t in ("notas", "relatorio")]
    assert leitor.pedidos == [*primeira, ("10", "relatorio"), ("20", "notas"), ("20", "relatorio"), ("20", "notas"),
                              ("20", "relatorio")]  # fmt: skip
    assert contas == {"documentos": 3, "notas": 2, "relatorio": 2, "sem_notas": 0, "sem_relatorio": 1, "falhas": 1,
                      "passadas": 3, "motivos": {"o site da CVM recusou o pedido (HTTP 403)": 1}}  # fmt: skip
    assert pausas.count(enet_guardado.PAUSA_DA_RECUSA) == 6 and pausas.count(enet_guardado.PAUSA_DAS_NOTAS) == 5
    assert r.falhas_do_leitor(cache) == {("20", "notas"): "o site da CVM recusou o pedido (HTTP 403)"}
    assert enet_documentos._abre is leitor.original


def test_o_motivo_da_falha_nao_leva_texto_de_fora(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """O log é público: o motivo é o do leitor registrado, numa linha só; de um erro de outro lugar, só o tipo."""
    recusa = enet_documentos.FalhaDocumento
    assert r.motivo_da_falha(recusa("HTTP 403")) == "o site da CVM recusou o pedido (HTTP 403)"
    assert r.motivo_da_falha(recusa("download incompleto: 10 de 20 bytes")) == "download incompleto: 10 de 20 bytes"
    assert r.motivo_da_falha(recusa("a\tb\nc" + "x" * 400)) == ("a b c" + "x" * 400)[: r.MAIOR_MOTIVO]
    assert r.motivo_da_falha(ValueError("companhia tal")) == "erro do programa (ValueError)"


def test_o_passo_do_leitor_para_antes_do_limite_do_job(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Se o site recusar tudo, o passo termina sozinho e o log diz o que nem chegou a ser pedido (o job tem 6 horas)."""
    leitor = _LeitorSintetico({("10", "notas"): [enet_documentos.FalhaDocumento("HTTP 403")] * 9})
    monkeypatch.setattr(enet_documentos, "notas", leitor.pede("notas"))
    monkeypatch.setattr(enet_documentos, "relatorio_do_auditor", leitor.pede("relatorio"))
    demo, cache = _demo_com(tmp_path, "10", "20"), tmp_path / "cache"
    pausas: list[float] = []  # o relógio do teste anda duas horas e meia em cada pausa
    contas = r.baixar_leitor(demo, cache, espera=pausas.append, relogio=lambda: 9000.0 * len(pausas))
    assert leitor.pedidos == [("10", "notas"), ("10", "relatorio")]
    nao_pedido = "não chegou a ser pedido: o passo passou do limite de 4 horas"
    assert r.falhas_do_leitor(cache) == {
        ("10", "notas"): "o site da CVM recusou o pedido (HTTP 403)",
        ("20", "notas"): nao_pedido,
        ("20", "relatorio"): nao_pedido,
    }
    assert contas["falhas"] == 3 and contas["passadas"] == 1
    minutos = int(re.findall(r"timeout-minutes: (\d+)", WORKFLOW.read_text(encoding="utf-8"))[0])
    assert r.LIMITE_DO_LEITOR == 4 * 3600 < 60 * minutos


def test_o_passo_do_job_baixa_pela_conexao_unica_e_os_textos_dizem() -> None:
    assert r.PASSOS["leitor"] == ["-m", "chiocca.v2.reproducao_manual", "baixar-leitor"]
    docs, horas, voltas = RAIZ / "docs", int(r.LIMITE_DO_LEITOR / 3600), {3: ("três", "three")}[enet_guardado.VOLTAS]
    assert "cada um por uma conexão só, com pausa e novas tentativas" in WORKFLOW.read_text(encoding="utf-8")
    for reproduzir, achados, frases in (
        (docs / "como-reproduzir.md", docs / "auditoria" / "registro-de-achados.md",
         ("por uma conexão só, com pausa e novas tentativas", f"até {voltas[0]} passadas", f"depois de {horas} horas")),
        (docs / "en" / "how-to-reproduce.md", docs / "en" / "audit" / "findings-register.md",
         ("over a single connection, with pauses and new attempts", f"up to {voltas[1]} passes",
          f"after {horas} hours")),
    ):  # fmt: skip
        assert frases[0] in reproduzir.read_text(encoding="utf-8")
        br_03 = achados.read_text(encoding="utf-8").split("### BR-03 · ")[1].split("\n### ")[0]
        assert all(x in br_03 for x in frases[1:]) and "`baixar_leitor`" in br_03


def test_a_lista_do_inventario_tem_os_documentos_guardados() -> None:
    """Cada documento da lista do inventário tem o SHA-256 guardado (no dados-brutos ou no privado, pelo manifesto)."""
    from chiocca import inventario_dados_brutos as inv_mod

    guardado = inv_mod.guardados()
    esperados = r.documentos_esperados()
    assert esperados and all(s in guardado for tipos in esperados.values() for s in tipos.values())
    assert all(guardado[t["notas"]] == "chiocca-dados-privados" for t in esperados.values() if "notas" in t)


def test_todo_arquivo_do_job_tem_copia_guardada_dentro_dos_padroes_do_workflow() -> None:
    """Com o manifesto do branch dados-brutos: os 62 arquivos do job têm cópia escolhida (52 com os bytes de 07/11/2026
    e 10 de 23/11/2026). No Actions (BR-19, opção A), 32 entram: 29 pela versão sem nomes da cadeia do inventário e 3
    sem dado de pessoa, cada um nos padrões do sparse-checkout do workflow; os 30 do FRE e do IPE só no ambiente do
    agente."""
    from chiocca import inventario_dados_brutos as inv_mod
    from chiocca.reproducao_estudo_1 import cadeia_sem_nomes

    escolhidas, faltam = r.copias_escolhidas(inv_mod.manifesto_dados_brutos(), dict(_registro_07_11()))
    assert faltam == [] and len(escolhidas) == len(r.nomes()) == 62
    assert sum(e["igual_a_07_11"] for e in escolhidas) == 52
    cadeia = cadeia_sem_nomes()
    if not cadeia:
        pytest.skip("a cadeia das versões sem nomes ainda não está no inventário")
    copias, fora = r.origens(escolhidas, Path("dados-brutos"), cadeia, None)
    assert len(fora) == 30 and {n.split("_")[0] for n in fora} == {"fre", "ipe"}
    assert [e["de"] for e in copias].count("sem_nomes") == 29 and len(copias) == 32
    texto = WORKFLOW.read_text(encoding="utf-8")
    [copia] = [b for b in texto.split("\n      - ") if "ref: dados-brutos" in b and "copiar" not in b
               and "/brutos/*/enet/" in b]  # fmt: skip
    assert all(_no_padrao(e["origem"].relative_to("dados-brutos").as_posix(), _padroes(copia)) for e in copias)


def _registro_07_11() -> list[tuple[str, str]]:
    import csv

    with r.dados.MANIFESTO.open(encoding="utf-8", newline="") as f:
        return [(x["arquivo"], x["sha256"]) for x in csv.DictReader(f)]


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


def _tabelas(log: str) -> list[list[str]]:
    """As linhas por exercício das tabelas de montagem e de sinais, na ordem em que o job as imprime."""
    blocos = [b.split("\n== ")[0].split("\n-- ")[0] for b in re.split(r"passo (?:montar|sinais): ok", log)[1:]]
    return [[" ".join(x.split()) for x in b.splitlines() if re.match(r"20\d\d +\d", x)] for b in blocos]


def test_a_execucao_de_25_12_2026_esta_no_achado_como_no_log() -> None:
    """A 6ª execução do job (run 19) parou porque o site da CVM não entregou parte dos documentos do leitor: o BR-03 e o
    "como reproduzir" contam isso com os números do log guardado, e as tabelas do estudo 1 são as do ensaio."""
    auditoria = RAIZ / "docs" / "auditoria"
    log = (auditoria / "job-manual-2026-12-25.log").read_text(encoding="utf-8")
    [vieram] = map(int, re.findall(r"SHA-256 do inventário: (\d+)", log))
    faltaram = re.findall(r"^documento (\d+) \((?:notas|relatorio)\): não baixado$", log, re.M)
    resumo = json.loads(next(x for x in log.splitlines() if x.startswith('{"documentos"')))
    assert (resumo["notas"] + resumo["relatorio"], resumo["falhas"]) == (vieram, len(faltaram))
    todos = 2 * resumo["documentos"]
    assert vieram + len(faltaram) == todos
    tabelas = _tabelas(log)
    assert [len(t) for t in tabelas] == [14, 14, 14]
    assert tabelas == _tabelas((auditoria / "ensaio-job-manual-2026-12-25.log").read_text(encoding="utf-8"))
    sinais = [[int(x) for x in linha.split()] for linha in tabelas[2]]
    assert (sum(x[-1] for x in sinais), sum(x[1] for x in sinais)) == (6938, 517)
    falta, dfps = len(faltaram), len(set(faltaram))
    frases = {
        "pt": (auditoria / "registro-de-achados.md", f"dos {todos} arquivos, vieram {vieram}, todos com o SHA-256 da "
               f"lista, e faltaram {falta}, de {dfps} DFPs", RAIZ / "docs" / "como-reproduzir.md",
               f"{falta} dos {todos} documentos do leitor não vieram do site da CVM"),
        "en": (RAIZ / "docs" / "en" / "audit" / "findings-register.md", f"of the {todos} files, {vieram} came, all "
               f"with the SHA-256 of the list, and {falta} were missing, from {dfps} annual filings",
               RAIZ / "docs" / "en" / "how-to-reproduce.md",
               f"{falta} of the {todos} reader documents did not come from the CVM site"),
    }  # fmt: skip
    for achados, no_achado, reproduzir, no_reproduzir in frases.values():
        br_03 = achados.read_text(encoding="utf-8").split("### BR-03 · ")[1].split("\n### ")[0]
        assert no_achado in br_03 and "job-manual-2026-12-25.log" in br_03
        assert no_reproduzir in reproduzir.read_text(encoding="utf-8")


def test_a_execucao_de_27_12_2026_passou_inteira_e_esta_no_achado_como_no_log() -> None:
    """A 7ª execução do job (run 20, item 6 da mensagem de Roberto de 26/12/2026): todos os passos passaram. O BR-03 e o
    "como reproduzir" contam isso com os números do log guardado; as tabelas do estudo 1 e a contagem do BR-12 são as
    do ensaio."""
    auditoria = RAIZ / "docs" / "auditoria"
    log = (auditoria / "job-manual-2026-12-27.log").read_text(encoding="utf-8")
    ensaio = (auditoria / "ensaio-job-manual-2026-12-25.log").read_text(encoding="utf-8")
    passos = re.findall(r"^== (\d+) .* · (\w+)$", log, re.M)
    assert [int(n) for n, _ in passos] == [5, *range(7, 15), *range(17, 24)] and {s for _, s in passos} == {"success"}
    resumo = json.loads(next(x for x in log.splitlines() if x.startswith('{"documentos"')))
    [vieram] = map(int, re.findall(r"SHA-256 do inventário: (\d+)", log))
    assert (resumo["falhas"], resumo["notas"] + resumo["relatorio"], 2 * resumo["documentos"]) == (0, vieram, vieram)
    tabelas = _tabelas(log)
    assert [len(t) for t in tabelas] == [14, 14, 14] and tabelas == _tabelas(ensaio)
    sinais = [[int(x) for x in linha.split()] for linha in tabelas[2]]
    nao_financeiras, financeiras = sum(x[-1] for x in sinais), sum(x[1] for x in sinais)

    def br_12(texto: str) -> list[int]:
        return [int(n) for n in re.findall(r'^ "(?:candidatas|com)_.*": (\d+),$', texto, re.M)]

    assert len(br_12(log)) == 3 and br_12(log) == br_12(ensaio) and "nada fora do lacre" in log
    conta = {k: int(n) for k, n in re.findall(r"^(PASSED|FAILED|ERROR|SKIPPED) (\d+)$", log, re.M)}
    assert (conta["FAILED"], conta["ERROR"]) == (0, 0)
    assert conta["SKIPPED"] == sum(map(int, re.findall(r"^SKIPPED \[(\d+)\]", log, re.M)))
    n = {k: (inteiro(v, "pt"), inteiro(v, "en")) for k, v in {
        "vieram": vieram, "nf": nao_financeiras, "f": financeiras, "passaram": conta["PASSED"],
        "pulados": conta["SKIPPED"], **dict(zip(("cand", "dva", "dif"), br_12(log), strict=True))}.items()}  # fmt: skip
    frases = {
        "pt": (0, auditoria / "registro-de-achados.md", RAIZ / "docs" / "como-reproduzir.md",
               ("Os {vieram} arquivos dos documentos do leitor vieram", "em %d passadas, todos com o SHA-256 da lista",
                "({nf} empresa-anos não financeiras e {f} financeiras)",
                "({cand} candidatas, {dva} com a DVA nos dois anos e {dif} com contas diferentes)",
                "{passaram} passaram, {pulados} foram pulados com o motivo escrito e nenhum falhou"),
               ("passou inteira no GitHub é a de 27/12/2026", "os {vieram} documentos do leitor vieram")),
        "en": (1, RAIZ / "docs" / "en" / "audit" / "findings-register.md", RAIZ / "docs" / "en" / "how-to-reproduce.md",
               ("The {vieram} files of the reader's documents came", "in %d passes, all with the SHA-256 of the list",
                "({nf} non-financial company-years and {f} financial)",
                "({cand} candidates, {dva} with the DVA in both years and {dif} with different accounts)",
                "{passaram} passed, {pulados} were skipped with the reason written and none failed"),
               ("passed entirely on GitHub is that of 2026-12-27", "the {vieram} reader documents came")),
    }  # fmt: skip
    for i, achados, reproduzir, no_achado, no_reproduzir in frases.values():
        valores = {k: v[i] for k, v in n.items()}
        br_03 = achados.read_text(encoding="utf-8").split("### BR-03 · ")[1].split("\n### ")[0]
        (setima,) = [x for x in br_03.splitlines() if x.startswith(("  - **7ª execução**", "  - **7th run**"))]
        assert "run 20, `8ecef48`" in setima and "job-manual-2026-12-27.log" in setima
        for frase in no_achado:
            pronta = (frase % resumo["passadas"] if "%d" in frase else frase).format(**valores)
            assert pronta in setima, pronta
        texto = reproduzir.read_text(encoding="utf-8")
        for frase in no_reproduzir:
            assert frase.format(**valores) in texto, frase
        # nenhuma página da auditoria nem de como reproduzir diz mais que falta uma execução inteira
        for pagina in (*achados.parent.glob("*.md"), reproduzir):
            texto = pagina.read_text(encoding="utf-8")
            assert "falta uma execução inteira" not in texto and "a whole run on GitHub is still" not in texto, pagina
