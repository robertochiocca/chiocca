"""O comando do cálculo de verdade de cada análise da confirmação dos EUA (rascunho do pré-registro, seção 9.2, item
7; decisão de Roberto de 08/12/2026), só com dados sintéticos, um cliente falso e um cálculo falso: nenhum pedido sai
para a rede, nada é escrito nas pastas da confirmação do repositório, e o comando recusa rodar antes do registro, do
carimbo e da data da tabela, sem criar o cliente nem pedir nada."""

from __future__ import annotations

import inspect
import json
from collections.abc import Callable
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import pytest

from chiocca.confirmacao_eua import analises as an
from chiocca.confirmacao_eua import baixar, calculo, comando, decisao, relatorio, reserva
from chiocca.eua import fsds, itens
from tests import fixtures_confirmacao_eua
from tests.test_confirmacao_eua_baixar import Ambiente, ClienteFalso
from tests.test_confirmacao_eua_relatorio import _r

REFERENCIA = {"fornecedores": 0.9, "ativo_total": 0.95, "receita_liquida": 0.8}
SINTETICO = {"leitura_2025": "leitura", "intermediaria": "inter", "final": "final"}  # do teste do relatório


class Execucao:
    """O comando num diretório temporário: o congelamento sintético, data/eua/ do `Ambiente`, as pastas da confirmação
    (`relatorio.PASTAS`) trocadas por pastas temporárias, o registro de desvios vazio, a referência de cobertura e um
    cálculo falso, que guarda o que recebeu e devolve uma análise sintética do teste do relatório."""

    def __init__(self, raiz: Path, monkeypatch: pytest.MonkeyPatch, registrado: bool = True) -> None:
        self.amb = Ambiente(raiz, registrado=registrado)
        self.pastas = {"pt": raiz / "docs" / "confirmacao-eua", "en": raiz / "docs" / "en" / "us-confirmation"}
        monkeypatch.setattr(relatorio, "PASTAS", self.pastas)
        self.desvios = self.pastas["pt"] / "desvios.json"
        self.referencia = raiz / "referencia.json"
        self.referencia.write_text(json.dumps({"media": REFERENCIA}), encoding="utf-8")
        self.clientes: list[ClienteFalso] = []
        self.calculos: list[dict[str, Any]] = []

    def cria_desvios(self) -> None:
        self.desvios.parent.mkdir(parents=True, exist_ok=True)
        self.desvios.write_text("[]\n", encoding="utf-8")

    def cliente(self, dia: str) -> Callable[[], ClienteFalso]:
        def cria() -> ClienteFalso:
            c = ClienteFalso(dia)
            self.clientes.append(c)
            return c

        return cria

    def calcula(self, a: an.Analise, hoje: date, submissions: Path, taxa: Path, **kw: Any) -> dict[str, Any]:
        self.calculos.append({"analise": a.nome, "hoje": hoje, "submissions": submissions, "taxa": taxa, **kw})
        assert submissions.exists() and taxa.exists()  # os baixados hoje, antes do cálculo
        return _r(SINTETICO[a.nome]) | {"analise": a.nome, "ensaio": False, "data_real_do_calculo": hoje.isoformat()}

    def executa(self, nome: str, hoje: date | None = None) -> dict[str, Any]:
        a = an.ANALISES[nome]
        hoje = hoje or a.data_do_calculo
        return comando.executa(
            nome,
            hoje,
            self.cliente(hoje.isoformat()),
            registro=self.amb.registro,
            referencia=self.referencia,
            desvios=self.desvios,
            manifesto=self.amb.manifesto,
            pasta_fsds=self.amb.fsds,
            busca_dff=self.amb.busca,
            calcula=self.calcula,
        )

    def nada_pedido(self) -> bool:
        return self.clientes == [] and self.amb.buscas == [] and self.calculos == []

    def nada_escrito(self) -> bool:
        escritos = [p for pasta in self.pastas.values() if pasta.exists() for p in pasta.rglob("*")]
        return [p for p in escritos if p != self.desvios] == [] and not self.amb.manifesto.exists()


def test_so_as_analises_da_tabela_e_nunca_o_ensaio() -> None:
    for nome, a in an.ANALISES.items():
        assert comando.analise(nome) is a
    for nome in an.ENSAIO:
        with pytest.raises(SystemExit, match="comando próprio"):
            comando.analise(nome)
    for nome in ("leitura_2024", "intermediaria_2029", ""):
        with pytest.raises(SystemExit, match="não está na tabela da seção 8"):
            comando.analise(nome)
    padrao = {k: v.default for k, v in inspect.signature(comando.executa).parameters.items()}
    assert padrao["calcula"] is calculo.calcula  # o cálculo de verdade é o da reserva
    assert padrao["registro"] == reserva.REGISTRO and padrao["desvios"] == relatorio.DESVIOS


def test_recusa_antes_do_registro_e_do_carimbo_sem_criar_o_cliente(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ex = Execucao(tmp_path / "sem", monkeypatch, registrado=False)
    ex.cria_desvios()
    for nome in ("leitura_2025", "leitura_2029", "intermediaria", "final"):
        with pytest.raises(SystemExit, match="registrados e carimbados"):
            ex.executa(nome, date(2040, 1, 1))
    # o registro sem o carimbo, ou com um .ots ao lado em vez do carimbo em carimbos/, também recusa
    ex.amb.registro.write_text("{}", encoding="utf-8")
    ex.amb.registro.with_name("registro.json.ots").write_bytes(b"carimbo")
    with pytest.raises(SystemExit, match="registrados e carimbados"):
        ex.executa("leitura_2025", date(2040, 1, 1))
    assert ex.nada_pedido() and ex.nada_escrito() and ex.amb.intacto()


def test_confere_os_sha256_e_o_carimbo_antes_de_qualquer_pedido(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ex = Execucao(tmp_path, monkeypatch)
    ex.cria_desvios()
    original = ex.amb.registro.read_bytes()
    registro = json.loads(original)
    arquivo = fixtures_confirmacao_eua.ARQUIVOS[0]
    alterado = registro | {"codigo": {**registro["codigo"], arquivo: "0" * 64}}
    ex.amb.registro.write_text(json.dumps(alterado), encoding="utf-8")
    with pytest.raises(SystemExit, match=f"arquivos diferentes do registro: .*{arquivo}"):
        ex.executa("leitura_2025")
    ex.amb.registro.write_bytes(original + b" ")  # os SHA-256 batem, mas o registro não é o carimbado
    with pytest.raises(SystemExit, match="registro.json diferente do carimbado"):
        ex.executa("leitura_2025")
    ex.amb.registro.write_bytes(original)
    ex.executa("leitura_2025")  # com o registro carimbado, roda
    assert len(ex.clientes) == len(ex.calculos) == 1 and ex.amb.intacto()


def test_recusa_antes_da_data_da_tabela(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    ex = Execucao(tmp_path, monkeypatch)
    ex.cria_desvios()
    for nome in ("leitura_2025", "leitura_2027", "intermediaria", "final"):
        a = an.ANALISES[nome]
        with pytest.raises(SystemExit, match=f"a partir de {a.data_do_calculo}"):
            ex.executa(nome, a.data_do_calculo - timedelta(days=1))
    assert ex.nada_pedido() and ex.nada_escrito() and ex.amb.intacto()


def test_desvios_e_intermediaria_antes_de_qualquer_pedido(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    ex = Execucao(tmp_path, monkeypatch)
    with pytest.raises(SystemExit, match="registro de desvios"):  # criado vazio no congelamento
        ex.executa("leitura_2025")
    ex.cria_desvios()
    with pytest.raises(SystemExit, match="JSON da intermediária, que não existe"):
        ex.executa("final")
    assert ex.nada_pedido() and ex.nada_escrito() and ex.amb.intacto()


def test_leitura_anual_baixa_calcula_e_gera_json_e_relatorios(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    ex = Execucao(tmp_path, monkeypatch)
    ex.cria_desvios()
    a = an.ANALISES["leitura_2025"]
    r = ex.executa(a.nome)
    [cliente] = ex.clientes
    assert cliente.pedidos == [fsds.URL.format(t="2026q1"), fsds.URL.format(t="2026q2"), itens.URL]
    assert ex.amb.buscas == [baixar.url_da_dff(a)]
    d = baixar.destinos(a, ex.amb.fsds)
    [chamada] = ex.calculos
    assert chamada == {
        "analise": a.nome,
        "hoje": a.data_do_calculo,
        "submissions": d.submissions,
        "taxa": d.dff,
        "pasta": ex.amb.fsds,
        "registro": ex.amb.registro,
        "confirmacao": ex.amb.manifesto,
        "referencia_cobertura": REFERENCIA,
    }  # a leitura anual não recebe planejadas nem fronteira
    c = relatorio.caminhos(a)
    assert c["json"] == ex.pastas["pt"] / "leitura_2025.json"
    assert json.loads(c["json"].read_text(encoding="utf-8")) == r
    for lang in relatorio.LINGUAS:
        assert c[lang].read_text(encoding="utf-8") == relatorio.documento(r, lang, [])
    assert relatorio.T["pt"]["registrada"] in c["pt"].read_text(encoding="utf-8")
    assert relatorio.T["en"]["registrada"] in c["en"].read_text(encoding="utf-8")
    # o JSON nunca é sobrescrito: a segunda vez recusa antes de criar o cliente
    with pytest.raises(SystemExit, match="nunca é sobrescrito"):
        ex.executa(a.nome)
    assert len(ex.clientes) == 1 and len(ex.calculos) == 1 and ex.amb.intacto()


def test_intermediaria_e_final_com_planejadas_fronteira_e_parada(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ex = Execucao(tmp_path, monkeypatch)
    ex.cria_desvios()
    inter, final = an.ANALISES["intermediaria"], an.ANALISES["final"]
    r1 = ex.executa(inter.nome)
    assert ex.calculos[-1]["planejadas"] == decisao.planejadas_da(inter)
    assert "intermediaria" not in ex.calculos[-1] and "parou" not in ex.calculos[-1]
    r2 = ex.executa(final.nome)
    chamada = ex.calculos[-1]
    assert chamada["planejadas"] == decisao.planejadas_da(final)
    assert chamada["intermediaria"] == decisao.Intermediaria.de_json(r1["decisao"]["fronteira"])
    assert chamada["parou"] is (r1["decisao"]["principal"]["rejeita"] is True)
    assert relatorio.caminhos(final)["json"].exists() and r2["papel"] == an.FINAL
    # a intermediária que parou passa adiante a parada
    js = relatorio.caminhos(inter)["json"]
    parada = r1 | {"decisao": {**r1["decisao"], "principal": {**r1["decisao"]["principal"], "rejeita": True}}}
    js.write_text(json.dumps(parada), encoding="utf-8")
    assert comando.opcoes_da_analise(final)["parou"] is True
    assert comando.opcoes_da_analise(an.ANALISES["leitura_2026"]) == {}
    assert ex.amb.intacto()


def test_main_recusa_no_repositorio_antes_de_criar_o_cliente(monkeypatch: pytest.MonkeyPatch) -> None:
    """No repositório, sem o registro nem o carimbo (só existem no congelamento), o comando recusa toda análise antes de
    criar o cliente da SEC (que pediria a variável SEC_USER_AGENT) e de escrever qualquer coisa."""
    monkeypatch.delenv("SEC_USER_AGENT", raising=False)
    assert not reserva.REGISTRO.exists() and not relatorio.DESVIOS.exists()
    for nome in an.ANALISES:
        with pytest.raises(SystemExit, match="registrados e carimbados"):
            comando.main([nome])
    with pytest.raises(SystemExit, match="comando próprio"):
        comando.main(["ensaio_final"])
    assert not any(p.exists() for p in relatorio.PASTAS.values())
    assert not reserva.MANIFESTO_DA_CONFIRMACAO.exists()
