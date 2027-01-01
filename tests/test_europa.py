"""O reconhecimento dos dados da Europa (chiocca.europa), só com dados inventados: a regra de docs/europa-reserva.md
vira código sem mudar nada, o índice é lido inteiro, e da amostra só sai se a conta existe."""

from __future__ import annotations

import http.client
import json
import random
import urllib.error
import urllib.request
import zipfile
from datetime import date, datetime, timezone
from email.message import Message
from pathlib import Path
from typing import Any

import pytest

from chiocca import europa as e
from chiocca.enet_guardado import COLUNAS_DADOS_BRUTOS, le_csv
from chiocca.laboratorio.brasil import indice_de_pesos as ip

AGORA = datetime(2026, 12, 28, 21, 0, 0, tzinfo=timezone.utc)
CONTAS = e.contas_da_regra()
DO_INDICE = {
    "Ativo total": "ativo_total", "Caixa e equivalentes": "caixa_equivalentes", "Estoques": "estoques",
    "Aplicações financeiras": "aplicacoes_financeiras", "Contas a receber": "contas_a_receber",
    "Fornecedores": "fornecedores", "Empréstimos de curto prazo": "emprestimos_cp",
    "Empréstimos de longo prazo": "emprestimos_lp", "Receita líquida": "receita_liquida",
    "Custo das vendas": "custo_vendas", "Receitas financeiras": "receitas_financeiras",
    "Despesas financeiras": "despesas_financeiras", "Lucro líquido": "lucro_liquido",
    "Caixa operacional": "caixa_operacional",
}  # fmt: skip
SEGREDO = 987654321


def _lei(i: int) -> str:
    return f"{i:018d}00"


def _linha(i: int, lei: str, fim: str, pais: str = "DE", recebido: str = "2023-01-01", dados: bool = True) -> Any:
    a = {"fxo_id": f"{lei}-{fim}-ESEF-{pais}-0", "period_end": fim, "country": pais, "date_added": recebido,
         "json_url": f"/{lei}/{i}.json" if dados else None}  # fmt: skip
    return {"id": str(i), "type": "filing", "attributes": a}


def _fato(nome: str, periodo: str, valor: Any = SEGREDO, **dimensoes: str) -> Any:
    d = {"concept": nome, "entity": "scheme:x", "period": periodo, "unit": "iso4217:EUR"}
    return {"value": str(valor) if valor is not None else None, "decimals": 0, "dimensions": {**d, **dimensoes}}


def _relatorio(*fatos: Any) -> Any:
    espacos = {"ifrs-full": "https://xbrl.ifrs.org/taxonomy/2022-03-24/ifrs-full", "minha": "https://x.example/minha"}
    return {"documentInfo": {"namespaces": espacos}, "facts": {f"f{i}": f for i, f in enumerate(fatos)}}


ANO, ANTES = "2022-01-01T00:00:00/2023-01-01T00:00:00", "2021-01-01T00:00:00/2022-01-01T00:00:00"
FIM, FIM_ANTES = "2023-01-01T00:00:00", "2022-01-01T00:00:00"


# ---- a regra ----


def test_as_contas_sao_as_da_pagina_e_os_ingredientes_pedem_o_que_o_indice_pede() -> None:
    assert len(CONTAS) == 15 and CONTAS["Ativo total"] == ("Assets",) and all(CONTAS.values())
    assert set(e.INGREDIENTES) == set(ip.INGREDIENTES) and set(DO_INDICE) < set(CONTAS)
    cheias = {v: 100.0 for v in DO_INDICE.values()}
    assert not any(ip.faltas(cheias, cheias, 0.1).values())
    for ingrediente, (no_ano, nos_dois) in e.INGREDIENTES.items():
        for conta, chave in DO_INDICE.items():
            sem = {**cheias, chave: None}
            assert ip.faltas(sem, cheias, 0.1)[ingrediente] == (conta in no_ano or conta in nos_dois)
            assert ip.faltas(cheias, sem, 0.1)[ingrediente] == (conta in nos_dois)
    for conta, chave in DO_INDICE.items():  # sem estas, a companhia fica sem nota
        sem = {**cheias, chave: None}
        assert (ip.ingredientes(sem, cheias, 0.1) is None) == (conta in {*e.NOTA[0], *e.NOTA[1]})
        assert (ip.ingredientes(cheias, sem, 0.1) is None) == (conta in e.NOTA[1])


def test_o_contato_e_o_link_do_repositorio_e_a_semente_e_a_da_regra() -> None:
    regra = (e.RAIZ / e.REGRA).read_text(encoding="utf-8")
    assert "https://github.com/robertochiocca/chiocca" in e.CONTATO and "@" not in e.CONTATO
    assert f"{e.SORTEADOS} relatórios" in regra and f"a semente {e.SEMENTE}" in regra


# ---- o download e a guarda ----


ARQUIVO = "https://filings.xbrl.org/indexes/filings-{}.json"


def _do_ano(linhas: list[Any], quantos: int | None = None) -> bytes:
    """Um arquivo pronto do índice: os relatórios, as companhias à parte e quantos relatórios ele diz ter."""
    companhia = {"type": "entity", "id": "1", "attributes": {"name": "COMPANHIA INVENTADA"}}
    return json.dumps({"data": linhas, "included": [companhia],
                       "meta": {"count": len(linhas) if quantos is None else quantos}}).encode()  # fmt: skip


def _site(arquivos: dict[int, bytes], pedidos: list[str] | None = None) -> e.Pede:
    """O site inventado: só os arquivos prontos, um por ano; o ano sem relatório dá 404, e nada mais existe."""
    por_url = {ARQUIVO.format(ano): corpo for ano, corpo in arquivos.items()}

    def pede(url: str) -> bytes:
        if pedidos is not None:
            pedidos.append(url)
        if url not in por_url:
            raise urllib.error.HTTPError(url, 404, "não achei", Message(), None)
        return por_url[url]

    return pede


def _guarda_o_indice(pasta: Path, linhas: list[Any]) -> None:
    por_ano: dict[int, list[Any]] = {}
    for x in linhas:
        por_ano.setdefault(int(x["attributes"]["period_end"][:4]), []).append(x)
    e.baixa_o_indice(pasta, _site({ano: _do_ano(x) for ano, x in por_ano.items()}), lambda: AGORA)


def test_o_indice_vem_dos_arquivos_prontos_um_por_ano_e_nao_da_api(tmp_path: Path) -> None:
    """Os donos do site pediram, em 22/10/2026, que o índice próprio saia dos arquivos prontos (pedido de Roberto de
    31/12/2026). Cada um fica guardado como veio, com o nome dele."""
    vieram = {ano: _do_ano([_linha(ano, _lei(ano), f"{ano}-12-31")]) for ano in (2019, 2020, 2021, 2022)}
    pedidos: list[str] = []
    e.baixa_o_indice(tmp_path, _site(vieram, pedidos), lambda: AGORA)
    # de 2020, o primeiro exercício do ESEF, ao ano seguinte ao do download, e para trás até um ano sem arquivo
    assert pedidos == [ARQUIVO.format(ano) for ano in (*range(2020, 2028), 2019, 2018)]
    caminho, linha = e.guardado(tmp_path, e.INDICE)
    with zipfile.ZipFile(caminho) as z:
        assert {nome: z.read(nome) for nome in z.namelist()} == {f"filings-{a}.json": c for a, c in vieram.items()}
    assert linha["url"] == "https://filings.xbrl.org/indexes/ (filings-ANO.json, de 2019 a 2022)"
    assert [r.exercicio for r in e.le_o_indice(caminho)[0]] == [2019, 2020, 2021, 2022]
    assert e.anos_do_indice(caminho, linha) == {"com_arquivo": [2019, 2020, 2021, 2022],
                                                "sem_arquivo": [2018, 2023, 2024, 2025, 2026, 2027]}  # fmt: skip


def test_o_indice_e_guardado_inteiro_antes_de_ser_lido(tmp_path: Path) -> None:
    linhas = [_linha(i, _lei(i), "2022-12-31") for i in range(5)]
    _guarda_o_indice(tmp_path, [*linhas, _linha(9, "x", "2022-12-31")])
    caminho, linha = e.guardado(tmp_path, e.INDICE)
    assert caminho == tmp_path / "2026-12-28" / "indice.zip" and linha["baixado_em_utc"] == "2026-12-28T21:00:00Z"
    rs, sem = e.le_o_indice(caminho)
    assert (len(rs), sem) == (5, {"DE": 1}) and rs[0].exercicio == 2022 and rs[0].fim == date(2022, 12, 31)
    with pytest.raises(SystemExit, match="já existe"):
        _guarda_o_indice(tmp_path, [_linha(1, _lei(1), "2022-12-31")])
    caminho.write_bytes(b"outro")
    with pytest.raises(SystemExit, match="SHA-256"):
        e.guardado(tmp_path, e.INDICE)


def test_as_condicoes_de_uso_sao_guardadas_como_vieram(tmp_path: Path) -> None:
    pedidos: list[str] = []

    def pede(url: str) -> bytes:
        pedidos.append(url)
        return b"<h2>Terms of use</h2>"

    e.baixa_as_condicoes(tmp_path, pede, lambda: AGORA)
    caminho, linha = e.guardado(tmp_path, e.CONDICOES)
    assert pedidos == ["https://filings.xbrl.org/docs/about"] == [linha["url"]]
    assert caminho.read_bytes() == b"<h2>Terms of use</h2>" and linha["bytes"] == "21"


def test_cada_arquivo_ganha_a_linha_no_manifesto_do_dados_brutos(tmp_path: Path) -> None:
    pasta, brutos = tmp_path / "privado", tmp_path / "brutos"
    brutos.mkdir()
    (brutos / "manifesto.csv").write_text(",".join(COLUNAS_DADOS_BRUTOS) + "\n", encoding="utf-8")
    e.baixa_as_condicoes(pasta, lambda url: b"x", lambda: AGORA)
    e.registra(pasta, e.CONDICOES, brutos)
    (linha,) = le_csv(brutos / "manifesto.csv")
    assert linha["caminho"] == "" and linha["sha256"] == e.guardado(pasta, e.CONDICOES)[1]["sha256"]
    assert linha["onde"] == "chiocca-dados-privados: europa/filings-xbrl-org/2026-12-28/condicoes-de-uso.html"
    assert set(e.NOTAS) == {e.CONDICOES, e.INDICE, e.AMOSTRA} and all(linha[c] for c in COLUNAS_DADOS_BRUTOS[1:])


def test_o_indice_incompleto_ou_com_buraco_para(tmp_path: Path) -> None:
    def do_ano(ano: int, quantos: int | None = None) -> bytes:
        return _do_ano([_linha(ano, _lei(ano), "2022-12-31")], quantos)

    for i, (corpo, aviso) in enumerate((
        (do_ano(2022, 2), "filings-2022.json diz 2 relatórios, e tem 1"),
        (b'{"data": []}', "filings-2022.json diz None relatórios, e tem 0"),
        (_do_ano([_linha(1, _lei(1), "2022-12-31")] * 2), "filings-2022.json diz 2 relatórios, e tem 1"),
    )):  # fmt: skip
        e.baixa_o_indice(tmp_path / str(i), _site({2022: corpo}), lambda: AGORA)
        with pytest.raises(SystemExit, match=aviso):
            e.le_o_indice(e.guardado(tmp_path / str(i), e.INDICE)[0])
    e.baixa_o_indice(tmp_path / "troca", _site({2021: do_ano(2021)}), lambda: AGORA)
    with pytest.raises(SystemExit, match="filings-2021.json tem 1 relatório de outro ano"):
        e.le_o_indice(e.guardado(tmp_path / "troca", e.INDICE)[0])
    with pytest.raises(SystemExit, match=r"falta o arquivo do índice de \[2021\]"):
        e.baixa_o_indice(tmp_path / "buraco", _site({2020: do_ano(2020), 2022: do_ano(2022)}), lambda: AGORA)
    with pytest.raises(SystemExit, match="nenhum arquivo do índice"):
        e.baixa_o_indice(tmp_path / "nada", _site({}), lambda: AGORA)

    def nega(url: str) -> bytes:
        raise urllib.error.HTTPError(url, 403, "não", Message(), None)

    with pytest.raises(urllib.error.HTTPError):  # só o 404 é um ano sem relatório
        e.baixa_o_indice(tmp_path / "nega", nega, lambda: AGORA)
    assert not any((tmp_path / x).exists() for x in ("buraco", "nada", "nega"))


def test_o_pedido_leva_o_contato_e_insiste_so_quando_o_site_cai(monkeypatch: pytest.MonkeyPatch) -> None:
    pedidos: list[urllib.request.Request] = []
    pausas: list[float] = []

    class Resposta:
        def __enter__(self) -> Resposta:
            return self

        def __exit__(self, *_: object) -> None: ...

        def read(self) -> bytes:
            if len(pedidos) == 3:  # a conexão caiu no meio do arquivo
                raise http.client.IncompleteRead(b"o", 1)
            return b"ok"

    def abre(pedido: urllib.request.Request, timeout: float) -> Resposta:
        pedidos.append(pedido)
        if len(pedidos) == 1:
            raise ConnectionResetError
        if len(pedidos) == 2:
            raise urllib.error.HTTPError(pedido.full_url, 503, "caiu", Message(), None)
        return Resposta()

    monkeypatch.setattr(urllib.request, "urlopen", abre)
    assert e.pede_do_site("https://filings.xbrl.org/x", pausas.append) == b"ok"
    assert [p.get_header("User-agent") for p in pedidos] == [e.CONTATO] * 4 and pausas == sorted(pausas)

    def nega(pedido: urllib.request.Request, timeout: float) -> Resposta:
        pedidos.append(pedido)
        raise urllib.error.HTTPError(pedido.full_url, 403, "não", Message(), None)

    monkeypatch.setattr(urllib.request, "urlopen", nega)
    with pytest.raises(urllib.error.HTTPError):
        e.pede_do_site("https://filings.xbrl.org/x", pausas.append)
    assert len(pedidos) == 5  # o 403 não é pedido de novo


def test_o_download_que_para_no_meio_continua_de_onde_parou(tmp_path: Path) -> None:
    pedidos: list[str] = []

    def cai(url: str) -> bytes:
        pedidos.append(url)
        if len(pedidos) == 2:
            raise ConnectionResetError
        return url.encode()

    pede = e.com_parcial(cai, tmp_path / "parcial")
    assert pede("a") == b"a"
    with pytest.raises(ConnectionResetError):
        pede("b")
    assert [pede("a"), pede("b"), pede("b")] == [b"a", b"b", b"b"] and pedidos == ["a", "b", "b"]


# ---- a contagem ----


def _rs(*linhas: Any) -> list[e.Relatorio]:
    lidos = [e.le_relatorio(x) for x in linhas]
    return [r for r in lidos if r is not None]


def test_o_primeiro_recebido_vale_e_no_empate_o_menor_identificador() -> None:
    a = _rs(
        _linha(7, _lei(1), "2022-12-31", "DE", "2023-05-01"),
        _linha(9, _lei(1), "2022-12-31", "FR", "2023-04-01"),
        _linha(8, _lei(1), "2022-06-30", "AT", "2023-04-01"),
        _linha(3, _lei(1), "2021-12-31", "DE", "2023-09-01"),
    )
    assert [(r.pais, r.exercicio, r.id) for r in e.sem_repetidos(a)] == [("AT", 2022, 8), ("DE", 2021, 3)]


def test_a_contagem_deixa_a_ucrania_a_parte_e_mascara_o_pequeno() -> None:
    linhas = [_linha(100 * c + a, _lei(c), f"{a}-12-31") for c in range(1, 7) for a in (2021, 2022)]
    linhas += [_linha(901, _lei(90), "2022-12-31", "IS"), _linha(902, _lei(91), "2022-12-31", "LI")]
    linhas += [_linha(1000 + c, _lei(c), "2022-12-31", "UA") for c in range(200, 230)]
    c = e.contagem(_rs(*linhas))
    assert c["ucrania"]["companhias"] == 30 and c["sem_a_ucrania"]["relatorios"] == 14 and c["repetidos"] == 0
    assert [p["pais"] for p in c["paises"]] == ["DE", "outros"] and c["paises_em_outros"] == 2
    assert c["paises"][1] == {"pais": "outros", "companhias": e.MENOS_DE_5, "relatorios": e.MENOS_DE_5,
                              "por_exercicio": {"2021": 0, "2022": e.MENOS_DE_5}}  # fmt: skip
    assert c["dois_exercicios_seguidos"] == {
        "empresa_anos": 6,
        "companhias": 6,
        "por_exercicio": {"2021": 0, "2022": 6},
    }


def test_o_exercicio_e_o_do_nome_do_arquivo_quando_o_ultimo_fato_e_depois() -> None:
    fim, pasta = date(2023, 12, 31), "/x/2023-12-31/ESEF/FI/0/"
    assert e.fim_do_periodo(fim, f"{pasta}{_lei(1)}-2022-12-31-en.zip") == date(2022, 12, 31)
    assert e.fim_do_periodo(fim, f"{pasta}{_lei(1)}-2024-04-28-en.zip") == fim  # a data da publicação
    for sem_data in ("", f"{pasta}relatorio.zip", f"{pasta}{_lei(1)}-2022-13-45-en.zip"):
        assert e.fim_do_periodo(fim, sem_data) == fim
    linha = _linha(1, _lei(1), "2023-12-31")
    linha["attributes"]["package_url"] = f"{pasta}{_lei(1)}-2022-12-31-en.zip"
    rs = _rs(linha, *(_linha(i, _lei(i), "2022-12-31") for i in range(2, 9)))
    assert {r.exercicio for r in rs} == {2022} and e.contagem(rs)["ultimo_fato_em_outro_ano"] == e.MENOS_DE_5


def test_os_pares_pedem_o_exercicio_de_antes() -> None:
    rs = _rs(*(_linha(a, _lei(1), f"{a}-12-31") for a in (2020, 2021, 2023, 2024)))
    assert e.pares(rs) == [(_lei(1), 2021), (_lei(1), 2024)]


def test_o_sorteio_e_o_da_regra() -> None:
    linhas = [_linha(c, _lei(c), "2022-12-31", "FR" if c % 2 else "DE") for c in range(1, 300)]
    linhas += [_linha(1000 + c, _lei(1000 + c), "2022-12-31", "UA") for c in range(50)]
    a = e.sorteia(_rs(*linhas))
    assert len({r.id for r in a}) == 200 and all(r.pais != "UA" for r in a)
    ordem = sorted((r for r in _rs(*linhas) if r.pais != "UA"), key=lambda r: (r.pais, r.lei, r.exercicio))
    assert a == random.Random(20261227).sample(ordem, 200)


# ---- a amostra ----


def test_a_conta_existe_no_total_da_companhia_e_com_o_mesmo_nome_no_ano_anterior() -> None:
    r = _relatorio(
        _fato("ifrs-full:ProfitLoss", ANO),
        _fato("ifrs-full:ProfitLoss", ANTES),
        _fato("ifrs-full:Assets", FIM),
        _fato("ifrs-full:Assets", FIM_ANTES),
        _fato("ifrs-full:Inventories", FIM),  # só no exercício
        _fato("ifrs-full:TradeReceivables", FIM),  # um nome no exercício e outro no anterior
        _fato("ifrs-full:TradeAndOtherReceivables", FIM_ANTES),
        _fato("ifrs-full:Equity", FIM, **{"ifrs-full:ComponentsOfEquityAxis": "ifrs-full:IssuedCapitalMember"}),
        _fato("minha:CostOfSales", ANO),  # o nome é da companhia, e não da taxonomia
        _fato("ifrs-full:FinanceCosts", ANO, None),  # sem valor
        _fato("ifrs-full:FinanceIncome", ANO, "ver a nota"),  # não é número
        _fato("ifrs-full:Revenue", "2022-07-01T00:00:00/2023-01-01T00:00:00"),  # só o semestre
        _fato("ifrs-full:LongtermBorrowings", "2021-01-01T00:00:00"),  # dois anos antes
    )
    x = e.existencia(r, date(2022, 12, 31), CONTAS)
    assert {c for c, v in x.items() if v == (True, True)} == {"Lucro líquido", "Ativo total"}
    assert {c for c, v in x.items() if v == (True, False)} == {"Estoques", "Contas a receber"}
    assert sum(v == (False, False) for v in x.values()) == 11


def test_o_exercicio_de_52_semanas_e_o_de_outro_tamanho_valem() -> None:
    semanas = _relatorio(_fato("ifrs-full:Revenue", "2022-01-02T00:00:00/2023-01-01T00:00:00"),
                         _fato("ifrs-full:Revenue", "2021-01-03T00:00:00/2022-01-02T00:00:00"),
                         _fato("ifrs-full:Assets", "2022-01-02T00:00:00"), _fato("ifrs-full:Assets", FIM))  # fmt: skip
    x = e.existencia(semanas, date(2022, 12, 31), CONTAS)
    assert x["Receita líquida"] == x["Ativo total"] == (True, True)
    longo = _relatorio(_fato("ifrs-full:Revenue", "2021-07-01T00:00:00/2023-01-01T00:00:00"),
                       _fato("ifrs-full:Revenue", "2020-07-01T00:00:00/2021-07-01T00:00:00"))  # fmt: skip
    assert e.existencia(longo, date(2022, 12, 31), CONTAS)["Receita líquida"] == (True, True)


def test_da_amostra_so_sai_se_a_conta_existe(tmp_path: Path) -> None:
    linhas = [_linha(c, _lei(c), "2022-12-31", dados=c != 1) for c in range(1, 201)]
    _guarda_o_indice(tmp_path, linhas)
    no_ano = ("Receita líquida", "Custo das vendas", "Receitas financeiras", "Despesas financeiras", "Lucro líquido",
              "Caixa operacional")  # fmt: skip
    fatos = []
    for conta, nomes in CONTAS.items():
        fatos += [_fato(f"ifrs-full:{nomes[0]}", p) for p in ((ANO, ANTES) if conta in no_ano else (FIM, FIM_ANTES))]
    cheio = _relatorio(*fatos)
    sem_estoque = _relatorio(*(f for f in cheio["facts"].values() if "Inventories" not in f["dimensions"]["concept"]),
                             _fato("ifrs-full:OutroNome", FIM))  # fmt: skip

    def pede(url: str) -> bytes:
        i = int(url.rsplit("/", 1)[1].split(".")[0])
        if i == 2:
            raise urllib.error.HTTPError(url, 404, "não achei", Message(), None)
        return json.dumps(sem_estoque if i <= 20 else cheio).encode()

    e.baixa_a_amostra(tmp_path, pede, lambda: AGORA)
    r = e.reconhece(tmp_path)
    a = r["amostra"]
    assert a["relatorios"] == 200 and a["sem_formato_de_dados"] == e.MENOS_DE_5 and a["com_nota"] == 198
    assert a["sem_nenhum_fluxo_no_exercicio"] == 0
    assert a["contas"]["Estoques"] == {"no_exercicio": 180, "tambem_no_anterior": 180}
    assert a["ingredientes"]["estoques"] == {"com_as_contas": 180, "contaria_zero": 18}
    assert a["ingredientes"]["juros"] == {"com_as_contas": 198, "contaria_zero": 0}
    assert a["outros_nomes_mais_comuns"] == {"OutroNome": 18} and a["com_alavancagem"] == 198
    assert str(SEGREDO) not in json.dumps(r) and r["indice"]["sem_lei_ou_pais"] == {}
    assert r["indice"]["anos"]["com_arquivo"] == [2022] and "COMPANHIA INVENTADA" not in json.dumps(r)
    assert "API" not in r["fonte"]


@pytest.mark.parametrize(
    "caminho, frase",
    [
        ("docs/roadmap.md", "conta os relatórios pelos arquivos prontos do índice, e não pela API"),
        ("docs/en/roadmap.md", "counts the reports from the ready-made index files, and not through the API"),
    ],
)
def test_a_rotina_do_roadmap_usa_os_arquivos_prontos(caminho: str, frase: str) -> None:
    assert (e.RAIZ / caminho).read_text(encoding="utf-8").count(frase) == 1
