"""A fila do laboratório do Brasil com as fichas em pacote (decisão de Roberto de 25/12/2026): várias fichas podem
esperar a aprovação ao mesmo tempo, e as aprovadas rodam uma por vez, na ordem da fila. Só fichas sintéticas, copiadas
da do BR-EXP-001."""

from __future__ import annotations

import copy
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest

from chiocca.base import RAIZ
from chiocca.laboratorio import ficha_br, procedencia, registro, reserva_br
from chiocca.laboratorio.brasil import br_exp_008

FILA = {"pt": RAIZ / "docs" / "laboratorio-brasil.md", "en": RAIZ / "docs" / "en" / "brazil-lab.md"}


@dataclass
class Fila:
    pasta: Path
    resultados: Path
    relatorios: Path
    relatorios_en: Path

    def ficha(self, numero: int, sequencia: int, aprovada: bool = True) -> dict[str, Any]:
        f = copy.deepcopy(registro.le(ficha_br.PASTA / "BR-EXP-001-v1.json"))
        f.pop("emendas")
        f |= {"id": f"BR-EXP-{numero:03d}", "sequencia": sequencia}
        if not aprovada:
            f["aprovacao"] = None
        (self.pasta / f"{f['id']}-v1.json").write_text(json.dumps(f), encoding="utf-8")
        return f

    def termina(self, f: dict[str, Any], com_relatorio: bool = True) -> None:
        ficha_br.resultado_de(f, self.resultados).write_text("{}", encoding="utf-8")
        if com_relatorio:
            for p in ficha_br.relatorios_de(f, self.relatorios, self.relatorios_en):
                p.write_text("x", encoding="utf-8")

    def problemas(self) -> list[str]:
        return ficha_br.problemas_da_fila(self.pasta, self.resultados)

    def pode_rodar(self, f: dict[str, Any], eua: list[str] | None = None) -> list[str]:
        return ficha_br.pode_rodar(f["id"], 1, pasta=self.pasta, resultados=self.resultados, git=lambda args: (0, ""),
                                   andamento_eua=lambda: eua or [], relatorios=self.relatorios,
                                   relatorios_en=self.relatorios_en)  # fmt: skip


@pytest.fixture
def fila(tmp_path: Path) -> Fila:
    pastas = [tmp_path / n for n in ("fichas", "resultados", "relatorios", "reports")]
    for p in pastas:
        p.mkdir()
    return Fila(*pastas)


def test_varias_fichas_podem_esperar_a_aprovacao_ao_mesmo_tempo(fila: Fila) -> None:
    a = fila.ficha(1, 1, aprovada=False)
    b = fila.ficha(2, 2, aprovada=False)
    assert fila.problemas() == []
    assert fila.pode_rodar(a) == fila.pode_rodar(b) == ["a ficha não tem a aprovação de Roberto registrada"]


def test_as_aprovadas_rodam_uma_por_vez_na_ordem_da_fila(fila: Fila) -> None:
    a, b = fila.ficha(1, 1), fila.ficha(2, 2)
    assert fila.problemas() == [] and fila.pode_rodar(a) == []
    espera = ["antes desta, falta o resultado ou o relatório curto de BR-EXP-001-v1.json"]
    assert fila.pode_rodar(b) == espera
    fila.termina(a, com_relatorio=False)
    assert fila.pode_rodar(b) == espera  # o resultado sem o relatório curto ainda é um experimento em andamento
    fila.termina(a)
    assert fila.pode_rodar(b) == [] and fila.problemas() == []
    assert fila.pode_rodar(b, eua=["US-EXP-011-v1.json"]) == [
        "um experimento em andamento na fila dos EUA: US-EXP-011-v1.json"
    ]


def test_uma_ficha_sem_aprovacao_nao_segura_as_aprovadas_depois_dela(fila: Fila) -> None:
    """O caso de 25/12/2026: o BR-EXP-003 entra na fila antes do BR-EXP-002 e espera a aprovação enquanto ele roda."""
    parada = fila.ficha(3, 1, aprovada=False)
    segunda, terceira = fila.ficha(2, 2), fila.ficha(4, 3)
    assert fila.pode_rodar(segunda) == []
    fila.termina(segunda)
    fila.termina(terceira, com_relatorio=False)
    # aprovada depois que as outras rodaram: roda, mas não no meio de outra
    parada = fila.ficha(3, 1)
    assert fila.problemas() == []
    assert fila.pode_rodar(parada) == ["antes desta, falta o resultado ou o relatório curto de BR-EXP-004-v1.json"]
    fila.termina(terceira)
    assert fila.pode_rodar(parada) == []


def test_resultado_so_de_ficha_aprovada_e_sequencias_de_1_a_n(fila: Fila) -> None:
    a = fila.ficha(1, 1)
    parada = fila.ficha(2, 2, aprovada=False)
    fila.termina(parada)
    assert fila.problemas() == ["BR-EXP-002-v1.json: resultado sem a aprovação de Roberto"]
    assert "BR-EXP-002-v1.json: resultado sem a aprovação de Roberto" in fila.pode_rodar(a)
    fila.ficha(3, 5)
    assert "as sequências das fichas não são 1, 2, ..., n" in fila.problemas()


def test_a_fila_de_verdade_nao_tem_problema() -> None:
    assert ficha_br.problemas_da_fila() == []


def test_as_entradas_guardadas_tem_o_sha_do_inventario() -> None:
    """Os gerados que uma ficha pode ter como entrada: a base e o resultado do estudo 1, guardados no privado."""
    itens = json.loads((RAIZ / ficha_br.INVENTARIO).read_text(encoding="utf-8"))["itens"]
    por_arquivo = {i["arquivo"]: i for i in itens}
    citados = json.loads((ficha_br.RESULTADOS / "BR-EXP-001-v1.json").read_text(encoding="utf-8"))
    base = citados["execucao"]["entradas"]["base"]["sha256"]
    for nome, (local, guardado) in reserva_br.GUARDADAS.items():
        item = por_arquivo[guardado]
        assert item["situacao"] == "chiocca-dados-privados" and item["tipo"] == "gerado", nome
        assert ficha_br.sha_registrado(nome) == item["sha256"], nome
        assert reserva_br.arquivo_da_entrada(nome) == RAIZ / local, nome
        if nome.startswith("base_"):  # a mesma base que o BR-EXP-001 leu
            assert base[Path(local).name] == item["sha256"], nome
    assert ficha_br.sha_registrado("sinais_do_estudo_1") == ficha_br.sha_do_resultado_regerado()
    assert not [n for n in reserva_br.GUARDADAS if n.endswith(("2024", "2025", "2026"))]


def test_os_dados_novos_so_entram_na_ficha_e_a_reserva_ainda_os_recusa() -> None:
    """O ITR e o IPE (item 5 da decisão de Roberto de 25/12/2026) podem ser entrada de uma ficha em rascunho, com o
    SHA-256 registrado; o laboratório só passa a abri-los com o código de uma ficha aprovada."""
    itr, ipe = [f"itr_{a}" for a in range(2011, 2024)], [f"ipe_{a}" for a in range(2010, 2025)]
    assert ficha_br.DADOS_NOVOS == (*itr, *ipe)
    numeros = json.loads((RAIZ / "docs" / "dados_novos_numeros.json").read_text(encoding="utf-8"))
    assert {ficha_br.sha_registrado(e) for e in itr} == set(numeros["itr"]["arquivos"].values())
    for e in ficha_br.DADOS_NOVOS:
        assert registro.SHA.match(ficha_br.sha_registrado(e)), e
        with pytest.raises(SystemExit, match="entrada desconhecida"):
            reserva_br.arquivo_da_entrada(e)


def test_as_copias_e_as_leituras_tem_o_sha_das_contagens(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """As cópias da CVM que as fichas novas leem e as tabelas das leituras dos motivos: o SHA-256 é o que o código das
    contagens gravou ao ler cada uma."""
    contagem, motivos = tmp_path / "acontecimentos.json", tmp_path / "motivos.json"
    contagem.write_text(json.dumps({"arquivos": {"copia_dfp_2022": "a" * 64}}))
    motivos.write_text(json.dumps({"leituras": {"dfp": {"arquivo": "x/dfp.csv", "sha256": "b" * 64}}}))
    monkeypatch.setattr(ficha_br, "CONTAGEM_DOS_ACONTECIMENTOS", contagem)
    monkeypatch.setattr(ficha_br.reserva_br, "MOTIVOS", motivos)
    assert ficha_br.sha_registrado("copia_dfp_2022") == "a" * 64
    assert ficha_br.sha_registrado("leitura_dfp") == "b" * 64
    for entrada in ("copia_dfp_2010", "leitura_correcoes"):
        with pytest.raises((KeyError, SystemExit)):
            ficha_br.sha_registrado(entrada)
    assert {"copia_dfp_2022", "copia_cadastro", "leitura_dfp", "leitura_correcoes"} < set(ficha_br.ENTRADAS_DE_FICHA)


def test_as_duas_entradas_dos_eua_tem_o_sha_dos_registros_deles() -> None:
    """O BR-EXP-008 aprende também com os EUA (decisão de Roberto de 25/12/2026, item 3d), e o BR-EXP-009 escolhe também
    com eles (pedido de 26/12/2026); nenhuma outra ficha. A reserva do Brasil recusa essas entradas: quem as lê é a dos
    EUA."""
    assert ficha_br.DOS_EUA == ("tabela_eua", "fsds") and set(ficha_br.DOS_EUA) < set(ficha_br.ENTRADAS_DE_FICHA)
    for e in ficha_br.DOS_EUA:
        assert ficha_br.sha_registrado(e) == procedencia.sha_registrado(e)
        with pytest.raises(SystemExit, match="entrada desconhecida"):
            ficha_br.reserva_br.arquivo_da_entrada(e)
    f = registro.le(ficha_br.PASTA / "BR-EXP-007-v1.json")
    com_os_eua = {**f, "entradas": {**f["entradas"], "tabela_eua": procedencia.sha_registrado("tabela_eua")}}

    def das_entradas(ident: str) -> list[str]:
        return [p for p in ficha_br.problemas_da_ficha({**com_os_eua, "id": ident}) if p.startswith("entradas")]

    assert das_entradas("BR-EXP-007") and ficha_br.COM_OS_EUA == ("BR-EXP-008", "BR-EXP-009")
    assert [das_entradas(i) for i in ficha_br.COM_OS_EUA] == [[], []]


def test_o_indice_congelado_tem_o_sha_do_resultado_do_br_exp_008(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Item 3j da decisão de Roberto de 25/12/2026: os pesos e as constantes ficam congelados num JSON com SHA-256."""
    resultado = tmp_path / "BR-EXP-008-v1.json"
    resultado.write_text(json.dumps({"indice_congelado": {"arquivo": "x.json", "sha256": "c" * 64}}))
    monkeypatch.setattr(ficha_br.reserva_br, "RESULTADO_DO_INDICE", resultado)
    assert "indice_congelado" in ficha_br.ENTRADAS_DE_FICHA
    assert ficha_br.sha_registrado("indice_congelado") == "c" * 64


def test_a_pasta_das_fichas_so_tem_fichas() -> None:
    """A fila lê todo JSON da pasta como ficha. O índice que o BR-EXP-008 congela não é uma: fica em outra pasta."""
    assert all({"id", "versao", "sequencia"} <= set(f) for _, f in ficha_br.fichas())
    assert br_exp_008.CONGELADO == reserva_br.INDICE_CONGELADO
    assert br_exp_008.CONGELADO.parent == ficha_br.PASTA / "congelados"


def test_as_regras_da_fila_no_documento() -> None:
    frases = {
        "pt": (
            "**As fichas vêm em pacote** (decisão de Roberto de 25/12/2026)",
            "uma ficha só roda depois do resultado e do relatório curto das aprovadas antes dela",
        ),
        "en": (
            "**Cards come in packages** (Roberto's decision of 2026-12-25)",
            "a card only runs after the result and the short report of the approved ones before it",
        ),
    }
    for lang, caminho in FILA.items():
        texto = caminho.read_text(encoding="utf-8")
        assert all(x in texto for x in frases[lang]), lang
        for p, f in ficha_br.fichas():  # cada ficha da fila está no documento, com o link dela
            assert f"**{f['id']} · " in texto and f"{p.stem}.md)" in texto, (lang, p.name)
