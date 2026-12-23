"""A checagem mensal no GitHub (decisão de Roberto de 21/12/2026): o workflow agendado só com leitura, sem o
repositório privado, sem gravar em branch e sem publicar nada; e o resumo da checagem do estudo 1, sem nenhum valor."""

from __future__ import annotations

import hashlib
import json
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


def test_o_resumo_conta_as_entradas_pela_versao_sem_nomes() -> None:
    texto, ok = r1.resumo_da_checagem(19, 29, 364, _comparacao([]), True, 29)
    assert ok and "  das quais na versão sem nomes, pela cadeia do inventário: 29" in texto


def test_a_entrada_vem_da_versao_sem_nomes_pela_cadeia(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Com o original na cadeia do inventário, copia a versão sem nomes (com o SHA-256 dela); sem, o original."""
    feitas: list[tuple[str, str]] = []
    monkeypatch.setattr(r1, "copia_do_branch", lambda raiz, caminho, sha, destino: feitas.append((caminho, sha)))
    cadeia = {"a" * 64: {"caminho": "cvm/sem-nomes/dfp/2026-12-22/dfp_cia_aberta_2010.zip", "sha256": "b" * 64}}
    e1 = {
        "arquivo": "dfp_cia_aberta_2010.zip",
        "caminho": "brutos/2026-11-23/dfp_cia_aberta_2010.zip",
        "sha256": "a" * 64,
    }
    e2 = {
        "arquivo": "dfp_cia_aberta_2011.zip",
        "caminho": "brutos/2026-11-23/dfp_cia_aberta_2011.zip",
        "sha256": "c" * 64,
    }
    assert r1.copia_da_entrada(tmp_path, e1, cadeia, tmp_path / "x") is True
    assert r1.copia_da_entrada(tmp_path, e2, cadeia, tmp_path / "y") is False
    assert feitas == [("cvm/sem-nomes/dfp/2026-12-22/dfp_cia_aberta_2010.zip", "b" * 64),
                      ("brutos/2026-11-23/dfp_cia_aberta_2011.zip", "c" * 64)]  # fmt: skip


def test_a_cadeia_do_inventario_e_lida_pelo_sha_do_original(tmp_path: Path) -> None:
    assert r1.cadeia_sem_nomes(tmp_path) == {}
    (tmp_path / "docs/auditoria").mkdir(parents=True)
    elo = {
        "arquivo": "cad_cia_aberta.csv",
        "original": {"sha256": "a" * 64},
        "sem_nomes": {"caminho": "cvm/sem-nomes/cadastro/2026-12-22/cad_cia_aberta.csv", "sha256": "b" * 64},
    }
    (tmp_path / r1.INVENTARIO).write_text(json.dumps({"sem_nomes": {"cadeia": [elo]}}), encoding="utf-8")
    assert r1.cadeia_sem_nomes(tmp_path) == {"a" * 64: elo["sem_nomes"]}


def test_as_linhas_do_privado_e_as_versoes_sem_nomes_nao_viram_entrada(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(r1, "nomes_das_entradas", lambda: ["cad_cia_aberta.csv"])
    linha = {"arquivo": "cad_cia_aberta.csv", "sha256": "a" * 64}
    db = [{**linha, "caminho": "brutos/2026-11-23/cad_cia_aberta.csv"}, {**linha, "caminho": ""},
          {**linha, "caminho": "cvm/sem-nomes/cadastro/2026-12-22/cad_cia_aberta.csv", "sha256": "b" * 64}]  # fmt: skip
    [e] = r1.entradas(db, {"cad_cia_aberta.csv": "a" * 64})
    assert e["caminho"] == "brutos/2026-11-23/cad_cia_aberta.csv"


def test_o_resultado_sem_nomes_so_e_gravado_uma_vez(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    dados = json.loads((RAIZ / r1.JSON).read_text(encoding="utf-8"))
    (tmp_path / r1.JSON).parent.mkdir(parents=True)
    for doc in r1.DOCUMENTOS.values():
        (tmp_path / doc).parent.mkdir(parents=True, exist_ok=True)
    (tmp_path / r1.JSON).write_text(json.dumps({**dados, "sem_nomes": {}}), encoding="utf-8")
    with pytest.raises(SystemExit, match="já está gravado"):
        r1.conferir_sem_nomes(tmp_path / "pasta", tmp_path)
    dados.pop("sem_nomes", None)
    (tmp_path / r1.JSON).write_text(json.dumps(dados), encoding="utf-8")
    n = len(dados["entradas"])
    volta = {"arquivos_registrados": 19, "entradas": n, "sem_nomes": n - 1, "enet": 364,
             "comparacao": _comparacao([]), "saida_sha256": "c" * 64, "saida_igual": True}  # fmt: skip
    monkeypatch.setattr(r1, "_confere", lambda pasta, raiz: volta)
    with pytest.raises(SystemExit, match=f"só {n - 1} das {n} entradas"):
        r1.conferir_sem_nomes(tmp_path / "pasta", tmp_path)
    volta["sem_nomes"] = n
    texto, ok = r1.conferir_sem_nomes(tmp_path / "pasta", tmp_path)
    gravado = json.loads((tmp_path / r1.JSON).read_text(encoding="utf-8"))["sem_nomes"]
    assert ok and gravado["bate"] and gravado["comparacao"] == {"comparadas": 8, "iguais": 8, "diferentes": []}
    for lang, doc in r1.DOCUMENTOS.items():
        texto_doc = (tmp_path / doc).read_text(encoding="utf-8")
        assert r1.SN[lang]["titulo"] in texto_doc and "c" * 64 in texto_doc


def test_o_resultado_com_o_gabarito_corrigido_so_e_gravado_uma_vez(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`conferir_gabarito` (BR-19, item 5): recusa o que já foi gravado e qualquer mudança fora das notas da linha 3, e
    grava o SHA-256 antes e depois com a checagem feita com o gabarito corrigido."""
    dados = json.loads((RAIZ / r1.JSON).read_text(encoding="utf-8"))
    dados.pop("gabarito", None)
    (tmp_path / r1.JSON).parent.mkdir(parents=True)
    for doc in r1.DOCUMENTOS.values():
        (tmp_path / doc).parent.mkdir(parents=True, exist_ok=True)
    (tmp_path / r1.JSON).write_text(json.dumps({**dados, "gabarito": {}}), encoding="utf-8")
    with pytest.raises(SystemExit, match="já está gravado"):
        r1.conferir_gabarito(tmp_path / "pasta", tmp_path)
    (tmp_path / r1.JSON).write_text(json.dumps(dados), encoding="utf-8")
    cab = "caso_id,notas,notas_en,data_publica\n"
    antes = (cab + "a,x,y,2020\nb,n1,n2,2021\n").encode()
    monkeypatch.setattr(r1, "gabarito_do_commit", lambda raiz: antes)
    (tmp_path / "data").mkdir()
    (tmp_path / r1.GABARITO).write_bytes((cab + "a,x,y,2020\nb,c1,c2,2022\n").encode())
    with pytest.raises(SystemExit, match="só cobre as notas da linha 3"):
        r1.conferir_gabarito(tmp_path / "pasta", tmp_path)
    depois = (cab + "a,x,y,2020\nb,c1,c2,2021\n").encode()
    (tmp_path / r1.GABARITO).write_bytes(depois)
    sha = hashlib.sha256(depois).hexdigest()
    n = len(dados["entradas"])
    volta = {"arquivos_registrados": 19, "entradas": n, "sem_nomes": n, "enet": 364, "comparacao": _comparacao([]),
             "saida_sha256": "c" * 64, "saida_igual": True, "gabarito_sha256": sha}  # fmt: skip
    recebido: list[bytes | None] = []

    def confere(pasta: Path, raiz: Path, gabarito: bytes | None = None) -> dict[str, Any]:
        recebido.append(gabarito)
        return volta

    monkeypatch.setattr(r1, "_confere", confere)
    texto, ok = r1.conferir_gabarito(tmp_path / "pasta", tmp_path)
    gravado = json.loads((tmp_path / r1.JSON).read_text(encoding="utf-8"))["gabarito"]
    assert ok and recebido == [depois] and gravado["bate"] and gravado["sha256_depois"] == sha
    assert gravado["sha256_antes"] == hashlib.sha256(antes).hexdigest() and gravado["colunas"] == ["notas", "notas_en"]
    for lang, doc in r1.DOCUMENTOS.items():
        texto_doc = (tmp_path / doc).read_text(encoding="utf-8")
        assert r1.GAB[lang]["titulo"] in texto_doc and sha in texto_doc


def test_o_resultado_da_segunda_correcao_do_gabarito_so_e_gravado_uma_vez(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`conferir_trocas_do_gabarito` (BR-19, item 1 da resposta ao relatório de 22/12/2026, à tarde): recusa o que já
    foi gravado, a falta da primeira correção e qualquer campo fora das trocas, e grava o SHA-256 antes e depois de cada
    arquivo, com a checagem feita com o gabarito do ramo posto na cópia do commit."""
    dados = json.loads((RAIZ / r1.JSON).read_text(encoding="utf-8"))
    dados.pop("gabarito_trocas", None)
    (tmp_path / r1.JSON).parent.mkdir(parents=True)
    for doc in r1.DOCUMENTOS.values():
        (tmp_path / doc).parent.mkdir(parents=True, exist_ok=True)
    (tmp_path / r1.JSON).write_text(json.dumps({**dados, "gabarito_trocas": {}}), encoding="utf-8")
    with pytest.raises(SystemExit, match="já está gravado"):
        r1.conferir_trocas_do_gabarito(tmp_path / "pasta", tmp_path)
    sem_primeira = {k: v for k, v in dados.items() if k != "gabarito"}
    (tmp_path / r1.JSON).write_text(json.dumps(sem_primeira), encoding="utf-8")
    with pytest.raises(SystemExit, match="a primeira correção não está gravada"):
        r1.conferir_trocas_do_gabarito(tmp_path / "pasta", tmp_path)
    cab = "caso_id,fonte_principal_url,notas,notas_en\n"
    antes = {r1.GABARITO: (cab + "a,https://x/anexo-1,n,m\nb,https://y,o,p\n").encode(),
             r1.GABARITO_CANDIDATOS: (cab + "a,https://x/anexo-1,n,m\n").encode()}  # fmt: skip
    trocas = {r1.GABARITO: [(2, "fonte_principal_url")], r1.GABARITO_CANDIDATOS: [(2, "fonte_principal_url")]}
    monkeypatch.setattr(r1, "TROCAS_DO_GABARITO", trocas)
    monkeypatch.setattr(r1, "gabarito_da_primeira_correcao", lambda raiz, arquivo: antes[arquivo])
    dados["gabarito"] = {**dados["gabarito"], "sha256_depois": hashlib.sha256(antes[r1.GABARITO]).hexdigest()}
    (tmp_path / r1.JSON).write_text(json.dumps(dados), encoding="utf-8")
    (tmp_path / "data").mkdir()
    citacao = '"PAS CVM 1 (voto, julgado em 01/01/2020; endereço só no README)"'
    depois = {r1.GABARITO: (cab + f"a,{citacao},n,m\nb,https://y,o,p\n").encode(),
              r1.GABARITO_CANDIDATOS: (cab + f"a,{citacao},n,m\n").encode()}  # fmt: skip
    (tmp_path / r1.GABARITO_CANDIDATOS).write_bytes(depois[r1.GABARITO_CANDIDATOS])
    (tmp_path / r1.GABARITO).write_bytes((cab + f"a,{citacao},n,m\nb,https://y,o,outra\n").encode())
    with pytest.raises(SystemExit, match="só cobre os campos da segunda correção"):
        r1.conferir_trocas_do_gabarito(tmp_path / "pasta", tmp_path)
    (tmp_path / r1.GABARITO).write_bytes(depois[r1.GABARITO])
    sha = hashlib.sha256(depois[r1.GABARITO]).hexdigest()
    n = len(dados["entradas"])
    volta = {"arquivos_registrados": 19, "entradas": n, "sem_nomes": n, "enet": 364, "comparacao": _comparacao([]),
             "saida_sha256": "c" * 64, "saida_igual": True, "gabarito_sha256": sha}  # fmt: skip
    recebido: list[bytes | None] = []

    def confere(pasta: Path, raiz: Path, gabarito: bytes | None = None) -> dict[str, Any]:
        recebido.append(gabarito)
        return volta

    monkeypatch.setattr(r1, "_confere", confere)
    texto, ok = r1.conferir_trocas_do_gabarito(tmp_path / "pasta", tmp_path)
    gravado = json.loads((tmp_path / r1.JSON).read_text(encoding="utf-8"))["gabarito_trocas"]
    assert ok and recebido == [depois[r1.GABARITO]] and gravado["bate"] and gravado["sha256_lido"] == sha
    for arquivo in trocas:
        a = gravado["arquivos"][arquivo]
        assert a["sha256_antes"] == hashlib.sha256(antes[arquivo]).hexdigest()
        assert a["sha256_depois"] == hashlib.sha256(depois[arquivo]).hexdigest()
        assert a["campos"] == [[2, "fonte_principal_url"]]
    for lang, doc in r1.DOCUMENTOS.items():
        texto_doc = (tmp_path / doc).read_text(encoding="utf-8")
        assert r1.TROCAS[lang]["titulo"] in texto_doc and sha in texto_doc


def test_o_resultado_da_terceira_correcao_do_gabarito_so_e_gravado_uma_vez(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`conferir_citacoes_do_gabarito` (BR-19, item 2 da resposta ao relatório de 22/12/2026, à noite): recusa o que já
    foi gravado, a falta da segunda correção, um ponto de partida que não é o da segunda correção e qualquer campo fora
    das citações, e grava o SHA-256 antes e depois de cada arquivo, com a checagem feita com o gabarito do ramo posto na
    cópia do commit."""
    dados = json.loads((RAIZ / r1.JSON).read_text(encoding="utf-8"))
    dados.pop("gabarito_citacoes", None)
    (tmp_path / r1.JSON).parent.mkdir(parents=True)
    for doc in r1.DOCUMENTOS.values():
        (tmp_path / doc).parent.mkdir(parents=True, exist_ok=True)
    (tmp_path / r1.JSON).write_text(json.dumps({**dados, "gabarito_citacoes": {}}), encoding="utf-8")
    with pytest.raises(SystemExit, match="já está gravado"):
        r1.conferir_citacoes_do_gabarito(tmp_path / "pasta", tmp_path)
    sem_segunda = {k: v for k, v in dados.items() if k != "gabarito_trocas"}
    (tmp_path / r1.JSON).write_text(json.dumps(sem_segunda), encoding="utf-8")
    with pytest.raises(SystemExit, match="a segunda correção não está gravada"):
        r1.conferir_citacoes_do_gabarito(tmp_path / "pasta", tmp_path)
    cab = "caso_id,fonte_principal_url,notas\n"
    velha = '"PAS CVM 1 (voto, julgado em 01/01/2020; endereço só no README)"'
    antes = {r1.GABARITO: (cab + f"a,{velha},n\nb,https://y,o\n").encode(),
             r1.GABARITO_CANDIDATOS: (cab + f"a,{velha},n\n").encode()}  # fmt: skip
    citacoes = {r1.GABARITO: [(2, "fonte_principal_url")], r1.GABARITO_CANDIDATOS: [(2, "fonte_principal_url")]}
    monkeypatch.setattr(r1, "CITACOES_DO_GABARITO", citacoes)
    monkeypatch.setattr(r1, "gabarito_da_segunda_correcao", lambda raiz, arquivo: antes[arquivo])
    nova = '"PAS CVM 1, julgado em 01/01/2020"'
    depois = {r1.GABARITO: (cab + f"a,{nova},n\nb,https://y,o\n").encode(),
              r1.GABARITO_CANDIDATOS: (cab + f"a,{nova},n\n").encode()}  # fmt: skip
    (tmp_path / "data").mkdir()
    (tmp_path / r1.GABARITO_CANDIDATOS).write_bytes(depois[r1.GABARITO_CANDIDATOS])
    (tmp_path / r1.GABARITO).write_bytes(depois[r1.GABARITO])
    (tmp_path / r1.JSON).write_text(json.dumps(dados), encoding="utf-8")  # a segunda gravada com outro SHA-256
    with pytest.raises(SystemExit, match="não é o gabarito da segunda correção"):
        r1.conferir_citacoes_do_gabarito(tmp_path / "pasta", tmp_path)
    trocas = dados["gabarito_trocas"]
    trocas["arquivos"] = {a: {**trocas["arquivos"][a], "sha256_depois": hashlib.sha256(antes[a]).hexdigest()}
                          for a in antes}  # fmt: skip
    (tmp_path / r1.JSON).write_text(json.dumps(dados), encoding="utf-8")
    (tmp_path / r1.GABARITO).write_bytes((cab + f"a,{nova},n\nb,https://y,outra\n").encode())
    with pytest.raises(SystemExit, match="só cobre os campos da terceira correção"):
        r1.conferir_citacoes_do_gabarito(tmp_path / "pasta", tmp_path)
    (tmp_path / r1.GABARITO).write_bytes(depois[r1.GABARITO])
    sha = hashlib.sha256(depois[r1.GABARITO]).hexdigest()
    n = len(dados["entradas"])
    volta = {"arquivos_registrados": 19, "entradas": n, "sem_nomes": n, "enet": 364, "comparacao": _comparacao([]),
             "saida_sha256": "c" * 64, "saida_igual": True, "gabarito_sha256": sha}  # fmt: skip
    recebido: list[bytes | None] = []

    def confere(pasta: Path, raiz: Path, gabarito: bytes | None = None) -> dict[str, Any]:
        recebido.append(gabarito)
        return volta

    monkeypatch.setattr(r1, "_confere", confere)
    texto, ok = r1.conferir_citacoes_do_gabarito(tmp_path / "pasta", tmp_path)
    gravado = json.loads((tmp_path / r1.JSON).read_text(encoding="utf-8"))["gabarito_citacoes"]
    assert ok and recebido == [depois[r1.GABARITO]] and gravado["bate"] and gravado["sha256_lido"] == sha
    for arquivo in citacoes:
        a = gravado["arquivos"][arquivo]
        assert a["sha256_antes"] == hashlib.sha256(antes[arquivo]).hexdigest()
        assert a["sha256_depois"] == hashlib.sha256(depois[arquivo]).hexdigest()
        assert a["campos"] == [[2, "fonte_principal_url"]]
    for lang, doc in r1.DOCUMENTOS.items():
        texto_doc = (tmp_path / doc).read_text(encoding="utf-8")
        assert r1.CITACOES[lang]["titulo"] in texto_doc and sha in texto_doc
