"""Download guardado do ENET e a trava que o cobre (achado BR-18, decisão de Roberto de 15/12/2026). Tudo sintético:
nenhum teste usa a rede."""

from __future__ import annotations

import contextlib
import csv
import hashlib
import http.server
import threading
import urllib.error
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd
import pytest

from chiocca import enet
from chiocca import enet_guardado as g
from chiocca import inventario_dados_brutos as inv_mod
from chiocca import mapa_dos_arquivos as mapa
from chiocca.v2.leitor import enet_documentos

CABECALHO_DB = ",".join(g.COLUNAS_DADOS_BRUTOS) + "\n"
HORA = datetime(2026, 12, 15, 14, 30, 5, tzinfo=timezone.utc)


def _tabela() -> pd.DataFrame:
    return pd.DataFrame({"demonstracao": ["BPA", "DRE"], "cd_conta": ["1", "3.01"],
                         "ds_conta": ["Ativo Total", "Receita"], "ordem": ["ÚLTIMO", "ÚLTIMO"],
                         "valor": [1000.0, 250.5]})  # fmt: skip


def _pastas(tmp_path: Path) -> tuple[Path, Path, Path]:
    db, raiz, priv = tmp_path / "dados-brutos", tmp_path / "repo", tmp_path / "privados"
    db.mkdir()
    (db / "manifesto.csv").write_text(CABECALHO_DB, encoding="utf-8")
    return db, raiz, priv


def _csv(p: Path) -> list[dict[str, str]]:
    with p.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def test_tabela_vai_para_a_pasta_do_dia_com_os_bytes_do_cache_do_estudo_1(tmp_path: Path, monkeypatch: Any) -> None:
    db, raiz, _ = _pastas(tmp_path)
    linha = g.guarda_tabela("123456", 2, db, raiz, baixa=lambda n, v: _tabela(), agora=lambda: HORA)
    caminho = "cvm/enet/tabelas/2026-12-15/123456_con.csv"
    assert linha["caminho"] == caminho and linha["conteudo"] == "tabela" and linha["versao"] == "2"
    # os mesmos bytes que o cache congelado do estudo 1 grava para a mesma tabela
    monkeypatch.setattr(enet, "baixa_consolidado", lambda n, v: _tabela())
    enet.baixa_para_cache(tmp_path / "cache", "123456", 2)
    assert (db / caminho).read_bytes() == (tmp_path / "cache" / "123456_con.csv").read_bytes()
    [r] = _csv(db / "manifesto.csv")
    assert r["caminho"] == caminho and r["onde"] == "dados-brutos" and r["baixado_em_utc"] == "2026-12-15T14:30:05Z"
    assert r["sha256"] == linha["sha256"] and int(r["bytes"]) == len((db / caminho).read_bytes())
    assert r["registrado_em"] == g.MANIFESTO and "versão 2" in r["nota"]
    assert r["url"].endswith("NumeroSequencialDocumento=123456&CodigoTipoInstituicao=2")
    assert _csv(raiz / g.MANIFESTO) == [linha]
    # o manifesto da pasta do conjunto (mudança a do mapa dos arquivos)
    assert _csv(db / "cvm/enet/tabelas/manifesto.csv") == [
        {"arquivo": "123456_con.csv", "url": r["url"], "baixado_em_utc": r["baixado_em_utc"], "bytes": r["bytes"],
         "sha256": r["sha256"]}]  # fmt: skip
    # o dados-brutos só recebe arquivo novo
    with pytest.raises(g.JaGuardado):
        g.guarda_tabela("123456", 2, db, raiz, baixa=lambda n, v: _tabela(), agora=lambda: HORA)


def test_tentativas_como_no_cache_e_falha_depois_da_terceira(tmp_path: Path) -> None:
    db, raiz, _ = _pastas(tmp_path)
    esperas: list[float] = []
    falhas = iter([enet.FalhaENET("x"), OSError("y")])

    def baixa(n: str, v: int) -> pd.DataFrame:
        e = next(falhas, None)
        if e is not None:
            raise e
        return _tabela()

    g.guarda_tabela("1", 1, db, raiz, baixa=baixa, agora=lambda: HORA, espera=esperas.append)
    assert esperas == [5, 10]

    def sempre_falha(n: str, v: int) -> pd.DataFrame:
        raise enet.FalhaENET("versão diferente")

    with pytest.raises(enet.FalhaENET):
        g.guarda_tabela("2", 1, db, raiz, baixa=sempre_falha, agora=lambda: HORA, espera=lambda s: None)
    assert not (db / "cvm/enet/tabelas/2026-12-15/2_con.csv").exists()
    assert [r["num_doc"] for r in _csv(raiz / g.MANIFESTO)] == ["1"]


def test_lista_pula_as_ja_guardadas_copia_para_o_cache_e_junta_as_falhas(tmp_path: Path) -> None:
    db, raiz, _ = _pastas(tmp_path)
    g.guarda_tabela("10", 1, db, raiz, baixa=lambda n, v: _tabela(), agora=lambda: HORA)

    def baixa(n: str, v: int) -> pd.DataFrame:
        if n == "30":
            raise enet.FalhaENET("sem página")
        return _tabela()

    r = g.guarda_tabelas(g.pedidos("10 1\n20 3\n30 2\n"), db, raiz, cache=tmp_path / "cache", baixa=baixa,
                         agora=lambda: HORA, espera=lambda s: None)  # fmt: skip
    assert r["pedidas"] == 3 and r["ja_guardadas"] == 1
    assert [x["num_doc"] for x in r["novas"]] == ["20"]
    assert r["falhas"] == [{"num_doc": "30", "versao": 2, "erro": "documento 30: sem página"}]
    guardada = (db / "cvm/enet/tabelas/2026-12-15/20_con.csv").read_bytes()
    assert (tmp_path / "cache" / "20_con.csv").read_bytes() == guardada
    assert set(g.tabelas_guardadas(db)) == {"10", "20"}


class _Leitor:
    def __init__(self, notas: bytes | None, relatorio: str | None) -> None:
        self._n, self._r = notas, relatorio
        self.chamadas: list[tuple[str, bool]] = []

    def _meta(self) -> dict[str, Any]:
        return {"baixado_em_utc": "2026-12-15T09:00:00Z", "url": "https://www.rad.cvm.gov.br/ENET/x"}

    def notas(self, num_doc: str, pasta: Path, rede: bool) -> tuple[bytes | None, dict[str, Any]]:
        self.chamadas.append(("notas", rede))
        return self._n, self._meta()

    def relatorio_do_auditor(self, num_doc: str, pasta: Path, rede: bool) -> tuple[str | None, dict[str, Any]]:
        self.chamadas.append(("relatorio", rede))
        return self._r, self._meta()


PAGINA_EM_MIL = ("<p>Valores (Reais Mil)</p><table><tr><td>Conta</td></tr>"
                 "<tr><td>1</td><td>Ativo Total</td><td>90</td><td>80</td></tr></table>")  # fmt: skip


def test_com_escala_guarda_a_escala_ao_lado_da_tabela(tmp_path: Path) -> None:
    db, raiz, _ = _pastas(tmp_path)
    g.guarda_tabela("7", 1, db, raiz, baixa=lambda n, v: enet.parse_tabela(PAGINA_EM_MIL, "BPA"), agora=lambda: HORA,
                    com_escala=True)  # fmt: skip
    assert (db / "cvm/enet/tabelas/2026-12-15/7_escala.json").read_text(encoding="utf-8") == '{"BPA": "MIL"}\n'
    assert enet.parse_tabela.__name__ == "parse_tabela"  # o leitor congelado volta como era
    assert [r["conteudo"] for r in _csv(raiz / g.MANIFESTO)] == ["tabela", "escala"]
    assert [r["arquivo"] for r in _csv(db / "manifesto.csv")] == ["7_con.csv", "7_escala.json"]
    assert [r["arquivo"] for r in _csv(db / "cvm/enet/tabelas/manifesto.csv")] == ["7_con.csv", "7_escala.json"]
    # sem a opção, só a tabela
    g.guarda_tabela("8", 1, db, raiz, baixa=lambda n, v: enet.parse_tabela(PAGINA_EM_MIL, "BPA"), agora=lambda: HORA)
    assert not (db / "cvm/enet/tabelas/2026-12-15/8_escala.json").exists()


def test_so_guardadas_nao_baixa_copia_as_guardadas_das_duas_estruturas_e_conta_as_que_faltam(tmp_path: Path) -> None:
    db, raiz, _ = _pastas(tmp_path)
    g.guarda_tabela("7", 1, db, raiz, baixa=lambda n, v: enet.parse_tabela(PAGINA_EM_MIL, "BPA"), agora=lambda: HORA,
                    com_escala=True)  # fmt: skip
    antiga = db / "brutos/2026-11-23/enet/5_con.csv"  # guardada antes da mudança a (estrutura de 23/11/2026)
    antiga.parent.mkdir(parents=True)
    antiga.write_bytes(b"demonstracao,valor\nBPA,1.0\n")
    g.acrescenta(db / "manifesto.csv", g.COLUNAS_DADOS_BRUTOS, {"caminho": "brutos/2026-11-23/enet/5_con.csv",
                 "arquivo": "5_con.csv", "sha256": g._sha(antiga.read_bytes()), "onde": "dados-brutos"})  # fmt: skip

    def nunca(n: str, v: int) -> pd.DataFrame:
        raise AssertionError("com so_guardadas nada é baixado")

    cache = tmp_path / "cache"
    r = g.guarda_tabelas([("7", 1), ("5", 2), ("9", 1)], db, raiz, cache=cache, so_guardadas=True, baixa=nunca)
    assert (r["pedidas"], r["ja_guardadas"], r["novas"], r["falhas"]) == (3, 2, [], [])
    assert r["nao_guardadas"] == [{"num_doc": "9", "versao": 1}] and r["copiadas_para_o_cache"] == 2
    assert sorted(p.name for p in cache.iterdir()) == ["5_con.csv", "7_con.csv", "7_escala.json"]
    assert (cache / "5_con.csv").read_bytes() == antiga.read_bytes()
    assert (cache / "7_escala.json").read_bytes() == (db / "cvm/enet/tabelas/2026-12-15/7_escala.json").read_bytes()
    # uma cópia guardada com outros bytes não chega ao cache
    (db / "cvm/enet/tabelas/2026-12-15/7_escala.json").write_text("{}\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="SHA-256"):
        g.guarda_tabelas([("7", 1)], db, raiz, cache=tmp_path / "cache2", so_guardadas=True)


def test_comando_com_so_guardadas_falha_quando_falta_versao(tmp_path: Path, capsys: Any) -> None:
    db, _, _ = _pastas(tmp_path)
    (tmp_path / "p.txt").write_text("9 1\n", encoding="utf-8")
    assert g.main(["tabelas", str(tmp_path / "p.txt"), "--dados-brutos", str(db), "--so-guardadas"]) == 1
    assert capsys.readouterr().out.splitlines()[-1] == ("pedidas 1; já guardadas 0; guardadas agora 0; falhas 0; não "
                                                        "guardadas 1; copiadas para o cache 0")  # fmt: skip


def test_documentos_pdf_e_texto_do_relatorio_no_privado(tmp_path: Path) -> None:
    """O PDF das notas e, desde 22/12/2026 (BR-19, opção A), o texto do relatório do auditor, que traz o nome do
    auditor pessoa física: só no privado, com a linha do manifesto do dados-brutos dizendo onde."""
    db, raiz, priv = _pastas(tmp_path)
    leitor = _Leitor(b"%PDF-1.7 notas %%EOF", "Relatório do auditor")
    n = g.guarda_documento("777", "notas", db, priv, raiz, leitor=leitor)
    r = g.guarda_documento("777", "relatorio", db, priv, raiz, leitor=leitor)
    assert n is not None and r is not None and leitor.chamadas == [("notas", True), ("relatorio", True)]
    pdf = "cvm/enet-documentos/2026-12-15/enet_777_notas.pdf"  # a pasta do conjunto no privado (mudança e)
    assert (priv / pdf).read_bytes() == b"%PDF-1.7 notas %%EOF"
    texto = "cvm/enet-textos/2026-12-15/enet_777_relatorio.txt"
    assert (priv / texto).read_text(encoding="utf-8") == "Relatório do auditor"
    linhas = _csv(db / "manifesto.csv")
    assert [x["caminho"] for x in linhas] == ["", ""]
    # cada pasta de conjunto tem o seu manifesto, no repositório onde o arquivo está
    assert [x["arquivo"] for x in _csv(priv / "cvm/enet-textos/manifesto.csv")] == ["enet_777_relatorio.txt"]
    [m] = _csv(priv / "cvm/enet-documentos/manifesto.csv")
    assert (m["arquivo"], m["sha256"], m["bytes"]) == ("enet_777_notas.pdf", linhas[0]["sha256"], linhas[0]["bytes"])
    assert not (db / "cvm/enet-documentos").exists() and not (db / "cvm/enet/textos").exists()
    assert [x["onde"] for x in linhas] == [f"chiocca-dados-privados: {pdf}", f"chiocca-dados-privados: {texto}"]
    assert "PDF, fora do Git público" in linhas[0]["nota"] and "dado de pessoa física" in linhas[1]["nota"]
    assert [(x["conteudo"], x["onde"]) for x in _csv(raiz / g.MANIFESTO)] == [
        ("notas", "chiocca-dados-privados"), ("relatorio", "chiocca-dados-privados")]  # fmt: skip
    assert g.guarda_documento("778", "notas", db, priv, raiz, leitor=_Leitor(None, None)) is None


class _Recusa(_Leitor):
    """Um ENET sintético: recusa alguns documentos nas primeiras vezes e não tem as notas de outros."""

    def __init__(self, recusas: dict[str, int], sem_grupo: tuple[str, ...] = ()) -> None:
        super().__init__(None, None)
        self.recusas, self.sem_grupo, self.pedidos = dict(recusas), sem_grupo, []  # type: ignore[var-annotated]

    def notas(self, num_doc: str, pasta: Path, rede: bool) -> tuple[bytes | None, dict[str, Any]]:
        self.pedidos.append(num_doc)
        if self.recusas.get(num_doc, 0) > 0:
            self.recusas[num_doc] -= 1
            raise enet_documentos.FalhaDocumento("HTTP 403")
        return (None if num_doc in self.sem_grupo else b"%PDF-" + num_doc.encode()), self._meta()


def test_as_notas_de_uma_lista_com_pausa_e_o_recusado_so_no_fim(tmp_path: Path) -> None:
    """Só as notas (o relatório do auditor não é pedido, BR-21); o que já está no privado não é baixado de novo; a
    recusa não para a lista: o documento volta no fim, com uma pausa maior, até o número de passadas."""
    db, raiz, priv = _pastas(tmp_path)
    antiga = priv / "cvm/2026-12-14/enet_1_notas.pdf"
    antiga.parent.mkdir(parents=True)
    antiga.write_bytes(b"%PDF-antiga")
    leitor, pausas = _Recusa({"3": 1, "5": 99}, sem_grupo=("4",)), []  # type: ignore[var-annotated]
    r = g.guarda_notas(["1", "2", "3", "4", "5", "2"], db, priv, raiz, leitor=leitor, espera=pausas.append)
    assert leitor.pedidos == ["2", "3", "4", "5", "3", "5", "5"] and leitor.chamadas == []
    assert r == {"pedidas": 5, "ja_guardadas": ["1"], "novas": ["2", "3"], "sem_o_grupo": ["4"],
                 "recusadas": [{"num_doc": "5", "erro": "HTTP 403"}]}  # fmt: skip
    assert pausas.count(g.PAUSA_DA_RECUSA) == 4 and pausas.count(g.PAUSA_DAS_NOTAS) == 3
    assert g.notas_guardadas(priv) == {"1": antiga, "2": priv / "cvm/enet-documentos/2026-12-15/enet_2_notas.pdf",
                                       "3": priv / "cvm/enet-documentos/2026-12-15/enet_3_notas.pdf"}  # fmt: skip
    assert [x["num_doc"] for x in _csv(raiz / g.MANIFESTO)] == ["2", "3"]


MENU = '<select name="cmbGrupo" id="cmbGrupo"><option value="201">Dados da Empresa</option></select>'
MARCA = '<input type="hidden" name="hdnReapresentacaoCancelamento" id="hdnReapresentacaoCancelamento" value="R" />'
CAMPO = '<span id="lblMotivoCancelamentoReapresentacao" class="motivoCancelamento">{}</span>'


def test_o_motivo_da_reapresentacao_na_primeira_pagina_do_documento() -> None:
    assert g.motivo_da_pagina(MENU + MARCA + CAMPO.format("Inclus&#227;o da <b>nota</b>\n inventada")) == (
        "Inclusão da nota inventada"
    )
    assert g.motivo_da_pagina(MENU + MARCA + CAMPO.format(" ")) == ""  # o campo vazio é um motivo não declarado
    # a primeira entrega e a página cancelada não têm motivo de reapresentação
    sem_marca = MARCA.replace('value="R" ', "")
    assert g.motivo_da_pagina(MENU + sem_marca + CAMPO.format("")) is None
    assert g.motivo_da_pagina(MENU + MARCA.replace('"R"', '"C"') + CAMPO.format("cancelado")) is None
    assert g.motivo_da_pagina(MENU + MARCA) is None


def test_os_motivos_de_uma_lista_vao_para_o_privado(tmp_path: Path) -> None:
    """Decisão de Roberto de 25/12/2026, item 2a: a página do motivo, guardada inteira só no privado, no mesmo dia."""
    db, raiz, priv = _pastas(tmp_path)
    pedidos: list[str] = []
    falhas, pausas = {"3": 1, "5": 99}, []  # type: ignore[var-annotated]

    def pagina(num: str) -> bytes:
        pedidos.append(num)
        if falhas.get(num, 0) > 0:
            falhas[num] -= 1
            raise enet_documentos.FalhaDocumento("HTTP 403")
        return (MENU + MARCA + CAMPO.format(f"motivo inventado {num}")).encode()

    r = g.guarda_motivos(["2", "3", "2", "5"], db, priv, raiz, pagina=pagina, espera=pausas.append, agora=lambda: HORA)
    assert pedidos == ["2", "3", "5", "3", "5", "5"]
    assert r == {"pedidas": 3, "ja_guardadas": [], "novas": ["2", "3"], "sem_o_grupo": [],
                 "recusadas": [{"num_doc": "5", "erro": "HTTP 403"}]}  # fmt: skip
    guardados = g.motivos_guardados(priv)
    assert guardados == {n: priv / f"cvm/enet-motivos/2026-12-15/enet_{n}_motivo.html" for n in ("2", "3")}
    assert g.motivo_da_pagina(guardados["3"].read_text(encoding="utf-8")) == "motivo inventado 3"
    linhas = _csv(raiz / g.MANIFESTO)
    assert [(x["num_doc"], x["conteudo"], x["onde"]) for x in linhas] == [("2", "motivo", g.PRIVADOS),
                                                                         ("3", "motivo", g.PRIVADOS)]  # fmt: skip
    # nada vai para o dados-brutos além da linha do manifesto, e o motivo não aparece nela
    assert [p.name for p in db.rglob("*") if p.is_file()] == ["manifesto.csv"]
    assert "inventado" not in (db / "manifesto.csv").read_text(encoding="utf-8")
    assert inv_mod.problemas_do_enet(linhas, _csv(db / "manifesto.csv"), {}) == []
    # o que já está guardado não é pedido de novo
    assert g.guarda_motivos(["2", "3"], db, priv, raiz, pagina=pagina)["ja_guardadas"] == ["2", "3"]


def test_a_pagina_sem_o_campo_do_motivo_e_pedida_de_novo(tmp_path: Path) -> None:
    """Em 26/12/2026 o ENET entregou páginas sem o campo do motivo, de documentos que na véspera o traziam. A página sem
    o campo é recusada, e o documento, pedido de novo; a que já estava guardada fica, e a boa entra ao lado dela."""
    _, raiz, priv = _pastas(tmp_path)
    sem_campo = (MENU + MARCA.replace('value="R" ', "") + CAMPO.format("")).encode()
    velha = priv / "cvm/enet-motivos/2026-12-15/enet_2_motivo.html"
    velha.parent.mkdir(parents=True)
    velha.write_bytes(sem_campo)
    assert g.motivos_guardados(priv) == {}
    vezes = {"2": 1, "3": 99}

    def pagina(num: str) -> bytes:
        if vezes[num] > 0:
            vezes[num] -= 1
            return sem_campo
        return (MENU + MARCA + CAMPO.format(f"motivo inventado {num}")).encode()

    r = g.guarda_motivos(["2", "3"], None, priv, raiz, pagina=pagina, espera=lambda s: None, agora=lambda: HORA)
    assert r["novas"] == ["2"] and r["recusadas"] == [{"num_doc": "3", "erro": "página sem o campo do motivo"}]
    boa = velha.with_name("enet_2_motivo_2.html")
    assert g.motivos_guardados(priv) == {"2": boa} and velha.read_bytes() == sem_campo
    [linha] = _csv(priv / "cvm/enet-motivos/manifesto.csv")
    assert (linha["arquivo"], linha["sha256"]) == (boa.name, hashlib.sha256(boa.read_bytes()).hexdigest())
    assert not (velha.parent / "enet_3_motivo.html").exists()


def test_a_primeira_pagina_incompleta_e_pedida_de_novo_na_hora(monkeypatch: pytest.MonkeyPatch) -> None:
    """O ENET entrega às vezes a página sem o menu ou sem o campo do motivo: cada uma é pedida de novo, numa sessão
    nova, com as esperas do leitor registrado."""
    sem_campo = MENU + MARCA.replace('value="R" ', "") + CAMPO.format("")
    boa = MENU + MARCA + CAMPO.format("motivo inventado")
    respostas, esperas = [MARCA + CAMPO.format("sem menu"), sem_campo, boa], []  # type: ignore[var-annotated]
    monkeypatch.setattr(enet_documentos, "_abre", lambda: "sessão")
    monkeypatch.setattr(enet_documentos, "_pede", lambda sessao, url: respostas.pop(0).encode())
    monkeypatch.setattr(enet_documentos.time, "sleep", esperas.append)
    assert g._primeira_pagina("2") == boa.encode()
    assert esperas == list(enet_documentos.ESPERAS[:2]) and respostas == []
    respostas += [sem_campo] * (len(enet_documentos.ESPERAS) + 1)
    with pytest.raises(enet_documentos.FalhaDocumento, match="sem o campo do motivo"):
        g._primeira_pagina("2")


def test_a_lista_dos_casos_fica_so_no_manifesto_da_pasta_do_privado(tmp_path: Path) -> None:
    """Item 2a da decisão de Roberto de 25/12/2026, "no público, só contagens": a linha de cada documento diria quais
    companhias são os casos. Sem o dados-brutos, o motivo e as notas ganham só a linha da pasta do privado."""
    db, raiz, priv = _pastas(tmp_path)
    antes = {p: p.read_bytes() for p in (*db.rglob("*"), *raiz.rglob("*")) if p.is_file()}
    boa = (MENU + MARCA + CAMPO.format("motivo inventado")).encode()
    g.guarda_motivos(["2"], None, priv, raiz, pagina=lambda num: boa, espera=lambda s: None, agora=lambda: HORA)
    g.guarda_notas(["3"], None, priv, raiz, leitor=_Recusa({}), espera=lambda s: None)
    assert {p: p.read_bytes() for p in (*db.rglob("*"), *raiz.rglob("*")) if p.is_file()} == antes
    for pasta, arquivo in (("cvm/enet-motivos", "enet_2_motivo.html"), ("cvm/enet-documentos", "enet_3_notas.pdf")):
        [linha] = _csv(priv / pasta / "manifesto.csv")
        b = (priv / pasta / linha["baixado_em_utc"][:10] / arquivo).read_bytes()
        assert linha["arquivo"] == arquivo and linha["url"].startswith("https://")
        assert (linha["bytes"], linha["sha256"]) == (str(len(b)), hashlib.sha256(b).hexdigest())


class _Servidor(http.server.BaseHTTPRequestHandler):
    """Um servidor local que recusa (403) as primeiras conexões e, em `/negado`, todos os pedidos."""

    protocol_version = "HTTP/1.1"
    recusadas = 0
    pedidos: list[tuple[int, str, str, int]] = []

    def handle(self) -> None:
        with contextlib.suppress(ConnectionError):  # o cliente fecha a conexão recusada
            super().handle()

    def _responde(self) -> None:
        corpo = self.rfile.read(int(self.headers.get("Content-Length") or 0)).decode()
        porta = self.client_address[1]
        portas = list(dict.fromkeys([p for p, *_ in _Servidor.pedidos] + [porta]))
        codigo = 403 if self.path == "/negado" or portas.index(porta) < _Servidor.recusadas else 200
        _Servidor.pedidos.append((porta, self.path, corpo, codigo))
        self.send_response(codigo)
        self.send_header("Content-Length", "2")
        self.end_headers()
        self.wfile.write(b"ok")

    do_GET = do_POST = _responde

    def log_message(self, format: str, *args: object) -> None:
        pass


def test_a_sessao_do_leitor_usa_uma_conexao_e_espera_quando_e_recusada(monkeypatch: pytest.MonkeyPatch) -> None:
    """O ENET recusa parte das conexões na hora e perde a sessão quando cada pedido sai por uma conexão nova. Os pedidos
    de um documento saem por uma só; se o primeiro é recusado, ela espera e abre outra, até `REPETICOES` vezes. Uma
    recusa no meio da sessão segue para o leitor. Fora do contexto, o leitor registrado é o de sempre."""
    monkeypatch.setattr(enet_documentos, "INTERVALO", 0.0)
    monkeypatch.setenv("no_proxy", "127.0.0.1")
    original, pausas = enet_documentos._abre, []  # type: ignore[var-annotated]
    servidor = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Servidor)
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    site = f"http://127.0.0.1:{servidor.server_port}"
    try:
        with g.uma_conexao_por_sessao(pausas.append):
            _Servidor.recusadas, _Servidor.pedidos = 2, []
            op = enet_documentos._abre()
            for caminho, dados in (("/menu", None), ("/grupo", b"cmbGrupo=notas"), ("/conteudo", None)):
                assert enet_documentos._pede(op, site + caminho, dados) == b"ok"
            assert [x[1:] for x in _Servidor.pedidos] == [
                ("/menu", "", 403),
                ("/menu", "", 403),
                ("/menu", "", 200),
                ("/grupo", "cmbGrupo=notas", 200),
                ("/conteudo", "", 200),
            ]
            assert len({x[0] for x in _Servidor.pedidos}) == 3 and len({x[0] for x in _Servidor.pedidos[2:]}) == 1
            assert pausas == [g.PAUSA_DO_PEDIDO] * 2
            with pytest.raises(urllib.error.HTTPError, match="403"):
                enet_documentos._pede(op, site + "/negado")
            assert len(pausas) == 2  # no meio da sessão não há repetição
            _Servidor.recusadas, _Servidor.pedidos = 99, []
            with pytest.raises(urllib.error.HTTPError, match="403"):
                enet_documentos._pede(enet_documentos._abre(), site + "/menu")
            assert len(_Servidor.pedidos) == g.REPETICOES + 1 and len(pausas) == 2 + g.REPETICOES
        assert enet_documentos._abre is original
    finally:
        servidor.shutdown()
        servidor.server_close()


def test_tabelas_guardadas_nas_duas_estruturas(tmp_path: Path) -> None:
    db = tmp_path / "dados-brutos"
    db.mkdir()
    linhas = [("brutos/2026-11-23/enet/1_con.csv", "1_con.csv"), ("cvm/enet/tabelas/2026-12-20/1_con.csv", "1_con.csv"),
              ("cvm/enet/tabelas/2026-12-20/2_con.csv", "2_con.csv"), ("brutos/2026-11-23/dfp_cia_aberta_2010.zip",
              "dfp_cia_aberta_2010.zip"), ("cvm/enet/textos/2026-12-20/enet_3_relatorio.txt", "enet_3_relatorio.txt"),
              ("cvm/enet/tabelas/2026-12-20/x/4_con.csv", "4_con.csv")]  # fmt: skip
    with (db / "manifesto.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(g.COLUNAS_DADOS_BRUTOS), lineterminator="\n")
        w.writeheader()
        w.writerows({"caminho": c, "arquivo": a, "onde": "dados-brutos"} for c, a in linhas)
    # a mais antiga fica (as de antes de 15/12/2026, em brutos/); textos e outras pastas não contam
    assert g.tabelas_guardadas(db) == {"1": "brutos/2026-11-23/enet/1_con.csv",
                                       "2": "cvm/enet/tabelas/2026-12-20/2_con.csv"}  # fmt: skip


def test_os_caminhos_novos_caem_numa_regra_so_do_indice_do_mapa(tmp_path: Path) -> None:
    db, raiz, priv = _pastas(tmp_path)
    t = g.guarda_tabela("9", 1, db, raiz, baixa=lambda n, v: _tabela(), agora=lambda: HORA)
    r = g.guarda_documento("9", "relatorio", db, priv, raiz, leitor=_Leitor(None, "texto"))
    assert r is not None
    linhas = mapa.classifica([("dados-brutos", t["caminho"]), ("chiocca-dados-privados", r["caminho"])],
                             mapa.le()["regras"])  # fmt: skip
    assert [x["conjunto"] for x in linhas] == ["enet-tabelas", "enet-textos"]


def test_manifesto_com_outras_colunas_e_recusado(tmp_path: Path) -> None:
    p = tmp_path / "m.csv"
    p.write_text("a,b\n1,2\n", encoding="utf-8")
    with pytest.raises(SystemExit):
        g.acrescenta(p, ("a", "c"), {"a": 1})
    p.write_text("a,b\n1,2", encoding="utf-8")
    with pytest.raises(SystemExit):
        g.acrescenta(p, ("a", "b"), {"a": 1})


# ----------------------------------------------------------------------------------------------------------------------
# A trava


def test_trava_aceita_o_que_o_download_guardado_grava_e_pega_cada_desvio(tmp_path: Path) -> None:
    db, raiz, priv = _pastas(tmp_path)
    t = g.guarda_tabela("5", 1, db, raiz, baixa=lambda n, v: _tabela(), agora=lambda: HORA)
    g.guarda_documento("5", "notas", db, priv, raiz, leitor=_Leitor(b"%PDF-x", None))
    linhas, branch = _csv(raiz / g.MANIFESTO), _csv(db / "manifesto.csv")
    entradas = {t["caminho"]: "2026-12-15"}
    assert inv_mod.problemas_do_enet(linhas, branch, entradas) == []
    # não guardada
    assert inv_mod.problemas_do_enet(linhas, branch[1:], entradas)[0].endswith("e não no do dados-brutos")
    # bytes ou hora diferentes
    outra = [dict(branch[0], baixado_em_utc="2026-12-15T14:30:06Z")] + branch[1:]
    assert inv_mod.problemas_do_enet(linhas, outra, entradas) == [f"{t['caminho']}: bytes ou hora diferentes nos dois "
                                                                  "manifestos"]  # fmt: skip
    # pasta de outra data
    errada = [dict(linhas[0], baixado_em_utc="2026-12-14T23:59:59Z")]
    assert any("a pasta não é a da data do download" in p for p in inv_mod.problemas_do_enet(errada, branch, entradas))
    # entrou no branch noutro dia
    assert inv_mod.problemas_do_enet(linhas, branch, {t["caminho"]: "2026-12-16"}) == [
        f"{t['caminho']}: entrou no dados-brutos em 2026-12-16, não no dia do download"]  # fmt: skip


@pytest.mark.parametrize("trecho", ["d = enet.baixa_para_cache(cache, n, v)", "f = enet.baixa_consolidado",
                                    "from chiocca.v2.leitor import enet_documentos", '["-m", "chiocca.enet", "p.txt"]',
                                    "# python -m chiocca.enet pendentes.txt", "x = _baixa_notas",
                                    '["-m", "chiocca.v2.leitor.baixar"]'])  # fmt: skip
def test_chamadas_do_enet_sao_achadas(trecho: str) -> None:
    assert inv_mod.CHAMADAS_DO_ENET.search(trecho)


@pytest.mark.parametrize("trecho", ["python -m chiocca.enet_guardado tabelas p.txt", "import chiocca.enetx",
                                    "from chiocca import enet_guardado"])  # fmt: skip
def test_o_download_guardado_nao_conta_como_rota_nova(trecho: str) -> None:
    assert not inv_mod.CHAMADAS_DO_ENET.search(trecho)


def test_rotas_do_enet_sao_so_as_da_lista_fixa() -> None:
    assert inv_mod.rotas_do_enet() == set(inv_mod.ROTAS_DO_ENET)
    assert inv_mod.problemas_das_rotas(set(inv_mod.ROTAS_DO_ENET) | {"chiocca/novo.py"}) == [
        "chiocca/novo.py chama o download do ENET fora do download guardado (chiocca.enet_guardado)"]  # fmt: skip
    assert inv_mod.problemas_das_rotas(set(inv_mod.ROTAS_DO_ENET) - {"chiocca/v2/leitura_secao.py"}) == [
        "chiocca/v2/leitura_secao.py está nas rotas do ENET, mas não chama mais o download: tire da lista"]  # fmt: skip
    assert "chiocca/v2/buscar_enet.py" not in inv_mod.ROTAS_DO_ENET  # passa pelo download guardado (mudança c)
    # a lista de 15/12/2026 só diminui
    assert set(inv_mod.ROTAS_DO_ENET) <= {"chiocca/enet_guardado.py", "chiocca/recuperacao.py",
                                          "chiocca/v2/leitura_real.py", "chiocca/v2/leitura_secao.py",
                                          "chiocca/v2/buscar_enet.py", "chiocca/v2/reproducao_manual.py"}  # fmt: skip


def test_codigo_registrado_fica_fora_das_rotas() -> None:
    reg = inv_mod.registrados()
    assert {"chiocca/enet.py", "chiocca/base.py", "chiocca/v2/leitor/enet_documentos.py",
            "chiocca/v2/leitor/baixar.py"} <= reg  # fmt: skip
    assert not reg & set(inv_mod.ROTAS_DO_ENET)


def test_manifesto_versionado_do_enet_tem_as_colunas() -> None:
    texto = (inv_mod.RAIZ / inv_mod.ENET_MANIFESTO).read_text(encoding="utf-8")
    assert texto.split("\n", 1)[0] == ",".join(g.COLUNAS)
    assert inv_mod.MANIFESTOS.match(inv_mod.ENET_MANIFESTO), "a trava não aceita declaração nos manifestos"
