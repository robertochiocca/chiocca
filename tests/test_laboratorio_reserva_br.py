"""A reserva do laboratório do Brasil (ajuste 2 da aprovação de Roberto de 14/12/2026 na ficha do BR-EXP-001): o
experimento só lê a base pelo leitor com o lacre do produto (exercícios até 2023, versões entregues até 31/12/2024) e
o leitor recusa o resto, como a reserva do laboratório dos EUA. Só dados sintéticos."""

from __future__ import annotations

import ast
import hashlib
from pathlib import Path
from typing import Any

import pandas as pd
import pytest

from chiocca.base import RAIZ
from chiocca.laboratorio import ficha_br, reserva_br
from chiocca.laboratorio.brasil import br_exp_001
from chiocca.laboratorio.eua import para_o_br_exp_008
from chiocca.v2 import lacre

COLUNAS = ["dt_refer", "cd_cvm", "demonstracao", "ordem", "cd_conta", "ds_conta", "valor"]


def _meta(linhas: list[tuple[Any, ...]]) -> pd.DataFrame:
    t = pd.DataFrame(linhas, columns=["exercicio", "cd_cvm", "dt_refer", "dt_receb", "status"])
    return t.assign(grupo="nao_financeira", plano="nao_financeiro", sem_receita=False, num_doc="")


def _base(tmp_path: Path) -> Path:
    """Uma base sintética com uma empresa-ano de exercício lacrado, uma versão entregue depois de 31/12/2024, uma
    pendente do ENET (sem versão) e as contas de 2024 num arquivo que não pode ser aberto."""
    meta = _meta(
        [
            (2023, "100", "2023-12-31", "2024-03-28", "ok"),
            (2023, "200", "2023-12-31", "2025-01-10", "ok"),  # entregue depois do lacre
            (2024, "100", "2024-12-31", "2025-03-27", "ok"),  # exercício lacrado
            (2011, "300", "2011-12-31", None, "pendente_enet"),
        ]
    )
    meta.to_csv(tmp_path / "empresa_ano.csv", index=False)
    contas = pd.DataFrame(
        [
            ("2023-12-31", "100", "BPA", "ÚLTIMO", "1", "Ativo Total", 10.0),
            ("2023-12-31", "200", "BPA", "ÚLTIMO", "1", "Ativo Total", 20.0),
        ],
        columns=COLUNAS,
    )
    contas.to_csv(tmp_path / "contas_2023.csv.gz", index=False)
    (tmp_path / "contas_2024.csv.gz").write_bytes(b"lacrado: nunca aberto")
    return tmp_path


def _registra_leituras(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Troca o `read_csv` da reserva por um que anota o nome de cada arquivo aberto antes de abri-lo."""
    abertos: list[str] = []
    original = pd.read_csv

    def le(caminho: Any, *a: Any, **k: Any) -> Any:
        abertos.append(Path(caminho).name)
        return original(caminho, *a, **k)

    monkeypatch.setattr(reserva_br.pd, "read_csv", le)
    return abertos


def test_o_lacre_da_reserva_do_brasil_e_o_do_produto() -> None:
    assert reserva_br.EXERCICIOS == range(2010, lacre.ULTIMO_EXERCICIO_LIBERADO + 1) == range(2010, 2024)
    assert reserva_br.DATA_MAXIMA == lacre.DATA_REFERENCIA_MAXIMA.isoformat() == "2024-12-31"
    assert reserva_br.EXERCICIOS == ficha_br.ANOS
    assert reserva_br.BASE == RAIZ / "data" / "base"


def test_a_tabela_das_empresa_anos_so_dentro_do_lacre(tmp_path: Path) -> None:
    t = reserva_br.le_empresa_ano(_base(tmp_path))
    assert sorted(zip(t.exercicio, t.cd_cvm)) == [(2011, "300"), (2023, "100")]
    assert all(isinstance(x, str) for x in t.cd_cvm) and t.dt_receb.dropna().max() <= "2024-12-31"


@pytest.mark.parametrize("ano", [2009, 2024, 2025])
def test_exercicio_fora_do_lacre_e_recusado_antes_de_abrir(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, ano: int
) -> None:
    base = _base(tmp_path)
    abertos = _registra_leituras(monkeypatch)
    with pytest.raises(SystemExit, match="exercício fora de 2010 a 2023"):
        reserva_br.le_contas(ano, _meta([]), base)
    assert abertos == []


def test_as_contas_so_das_empresa_anos_do_lacre(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    base = _base(tmp_path)
    meta = reserva_br.le_empresa_ano(base)
    abertos = _registra_leituras(monkeypatch)
    contas = reserva_br.le_contas(2023, meta[meta.exercicio == 2023], base)
    assert list(contas.cd_cvm) == ["100"]  # a versão entregue em 2025 não entra
    assert abertos == ["contas_2023.csv.gz"]
    with pytest.raises(SystemExit, match="não são todas do exercício 2023"):
        reserva_br.le_contas(2023, meta, base)
    tardia = _meta([(2023, "200", "2023-12-31", "2025-01-10", "ok")])
    with pytest.raises(SystemExit, match="datas de entrega depois de 2024-12-31"):
        reserva_br.le_contas(2023, tardia, base)
    lacrada = _meta([(2024, "100", "2024-12-31", "2025-03-27", "ok")])
    with pytest.raises(SystemExit, match="exercício fora"):
        reserva_br.le_contas(2023, lacrada, base)
    assert abertos == ["contas_2023.csv.gz"]


def test_as_entradas_conferidas_sem_abrir_o_conteudo(tmp_path: Path) -> None:
    brutos = tmp_path / "brutos"
    brutos.mkdir()
    (brutos / "dfp_cia_aberta_2010.zip").write_bytes(b"dfp")
    cdi = tmp_path / "cdi.csv"
    cdi.write_bytes(b"cdi")
    sha = {"dfp": hashlib.sha256(b"dfp").hexdigest(), "cdi": hashlib.sha256(b"cdi").hexdigest()}
    assert reserva_br.arquivo_da_entrada("fca_2023", brutos, cdi) == brutos / "fca_cia_aberta_2023.zip"
    assert reserva_br.arquivo_da_entrada("cad_cia_aberta", brutos, cdi) == brutos / "cad_cia_aberta.csv"
    assert reserva_br.confere_entradas({"dfp_2010": sha["dfp"], "cdi_sgs4389": sha["cdi"]}, brutos, cdi) == []
    assert reserva_br.confere_entradas({"dfp_2010": sha["cdi"]}, brutos, cdi) == [
        "dfp_cia_aberta_2010.zip não tem o SHA-256 da ficha"
    ]
    assert reserva_br.confere_entradas({"fca_2011": sha["dfp"]}, brutos, cdi) == ["falta fca_cia_aberta_2011.zip"]
    for entrada in ("dfp_2024", "fca_2025", "dfp_2009"):
        with pytest.raises(SystemExit, match="exercício fora"):
            reserva_br.arquivo_da_entrada(entrada, brutos, cdi)
    for entrada in ("fre_2023", "ipe_2020", "dfp_x"):
        with pytest.raises(SystemExit, match="entrada desconhecida"):
            reserva_br.arquivo_da_entrada(entrada, brutos, cdi)


def test_o_resultado_do_estudo_1_so_de_2010_a_2023_e_recusado_se_falta(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Emenda de 15/12/2026 à ficha do BR-EXP-001: a reserva lê o resultado do estudo 1 para a conferência empresa-ano
    por empresa-ano; as linhas fora de 2010 a 2023 saem logo depois da leitura, e sem o arquivo nada roda."""
    assert reserva_br.SINAIS_DO_ESTUDO_1 == RAIZ / "resultados" / "sinais_empresa_ano.csv"
    caminho = tmp_path / "sinais_empresa_ano.csv"
    valores = [0.1 + 0.2, 1 / 3, 2.0 / 7.0, 7.1e-5]  # o float volta exatamente como foi gravado
    pd.DataFrame({"exercicio": [2009, 2010, 2023, 2024], "cd_cvm": ["001", "002", "003", "004"],
                  "dpo": valores}).to_csv(caminho, index=False)  # fmt: skip
    abertos = _registra_leituras(monkeypatch)
    t = reserva_br.le_sinais_do_estudo_1(caminho)
    assert list(t.exercicio) == [2010, 2023] and list(t.cd_cvm) == ["002", "003"]
    assert list(t.dpo) == valores[1:3]
    assert abertos == ["sinais_empresa_ano.csv"]
    with pytest.raises(SystemExit, match="falta sinais_empresa_ano.csv"):
        reserva_br.le_sinais_do_estudo_1(tmp_path / "sinais_empresa_ano.csv.nao")


def test_o_alerta_do_v2_so_de_2010_a_2023_e_recusado_se_falta(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """O BR-EXP-002 (25/12/2026) lê o alerta do v2 de um arquivo guardado: o laboratório não importa o código do v2."""
    assert reserva_br.ALERTAS_DO_V2 == RAIZ / "resultados" / "motor_v2_por_empresa_ano.csv"
    caminho = tmp_path / "motor_v2_por_empresa_ano.csv"
    pd.DataFrame({"exercicio": [2009, 2010, 2023, 2024], "cd_cvm": ["001", "002", "003", "004"],
                  "em_alerta": [True, False, True, True]}).to_csv(caminho, index=False)  # fmt: skip
    abertos = _registra_leituras(monkeypatch)
    t = reserva_br.le_alertas_do_v2(caminho)
    assert list(t.exercicio) == [2010, 2023] and list(t.cd_cvm) == ["002", "003"]
    assert list(t.em_alerta) == [False, True] and abertos == ["motor_v2_por_empresa_ano.csv"]
    with pytest.raises(SystemExit, match="falta nao_ha.csv"):
        reserva_br.le_alertas_do_v2(tmp_path / "nao_ha.csv")


def test_a_republicacao_so_com_a_dfp_seguinte_dentro_do_lacre(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A contagem versionada (`republicacoes.empresa_anos`) recebe só as empresa-anos do lacre; um exercício de 2023 em
    diante, cuja DFP seguinte é lacrada, é recusado antes de abrir qualquer arquivo."""
    base = _base(tmp_path)
    abertos = _registra_leituras(monkeypatch)
    colunas = ["exercicio", "cd_cvm", "dt_refer"]
    for ano in (2009, 2023, 2024):
        with pytest.raises(SystemExit, match="sem a DFP seguinte dentro do lacre"):
            reserva_br.le_republicacoes(pd.DataFrame([(ano, "100", f"{ano}-12-31")], columns=colunas), base)
    assert abertos == []
    recebido: dict[str, Any] = {}

    def conta(avaliadas: pd.DataFrame, tabela: pd.DataFrame, pasta: Path) -> pd.DataFrame:
        recebido.update(avaliadas=avaliadas, tabela=tabela, pasta=pasta)
        return avaliadas.assign(situacao="ok")

    monkeypatch.setattr(reserva_br.republicacoes, "empresa_anos", conta)
    dada = pd.DataFrame([(2022, "100", "2022-12-31")], columns=colunas)
    assert list(reserva_br.le_republicacoes(dada, base).situacao) == ["ok"]
    assert recebido["avaliadas"] is dada and recebido["pasta"] == base
    assert sorted(recebido["tabela"].exercicio) == [2011, 2023] and "200" not in set(recebido["tabela"].cd_cvm)
    assert abertos == ["empresa_ano.csv"]


def test_as_copias_e_as_leituras_dos_motivos_como_entrada(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """As fichas BR-EXP-006 a BR-EXP-008 leem as cópias guardadas da CVM e as tabelas das leituras dos motivos: cada uma
    é uma entrada, na pasta do privado, e a leitura é a que as contagens públicas registram."""
    assert reserva_br.arquivo_da_entrada("copia_dfp_2010").as_posix().endswith(
        "cvm/dados-abertos/dfp/2026-11-23/dfp_cia_aberta_2010.zip")  # fmt: skip
    nomes = set(reserva_br.COPIAS)
    assert {"copia_itr_2011", "copia_itr_2023", "copia_fca_2024", "copia_ipe_2024", "copia_cadastro"} < nomes
    for fora in ("copia_dfp_2024", "copia_itr_2024", "copia_itr_2010", "copia_fca_2025", "copia_ipe_2025"):
        assert fora not in nomes
        with pytest.raises(SystemExit, match="entrada desconhecida"):
            reserva_br.arquivo_da_entrada(fora)
    registro = tmp_path / "motivos_numeros.json"
    registro.write_text('{"leituras": {"dfp": {"arquivo": "resultados/motivos/2026-12-25/dfp.csv", "sha256": "0"}}}')
    monkeypatch.setattr(reserva_br, "MOTIVOS", registro)
    monkeypatch.setattr(reserva_br, "PRIVADOS", tmp_path)
    assert reserva_br.arquivo_da_entrada("leitura_dfp") == tmp_path / "resultados/motivos/2026-12-25/dfp.csv"
    with pytest.raises(SystemExit, match="leitura de correcoes ainda não"):
        reserva_br.arquivo_da_entrada("leitura_correcoes")


def test_os_acontecimentos_com_as_leituras_registradas(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Só com a leitura registrada, com as mesmas contagens públicas, e nunca com o exercício de 2023."""
    recebido: list[Any] = []

    def tabela(privados: Path, leituras: dict[str, Path], conduta: bool) -> tuple[pd.DataFrame, dict[str, bool]]:
        recebido.append((privados, leituras, conduta))
        return pd.DataFrame({"exercicio": [2010, ultimo], "problema_no_documento": [True, False]}), {"dfp": True}

    motivos, contagem = tmp_path / "motivos_numeros.json", tmp_path / "acontecimentos_numeros.json"
    motivos.write_text('{"leituras": {"dfp": {"arquivo": "a/dfp.csv", "sha256": "0"}}}')
    contagem.write_text('{"leituras": {"dfp": {"serve": true}}, "problema_no_documento": {"n": 1}}')
    monkeypatch.setattr(reserva_br, "MOTIVOS", motivos)
    monkeypatch.setattr(reserva_br, "ACONTECIMENTOS", contagem)
    monkeypatch.setattr(reserva_br, "PRIVADOS", tmp_path)
    monkeypatch.setattr(reserva_br.acontecimentos, "tabela", tabela)
    monkeypatch.setattr(reserva_br.acontecimentos, "conta_o_desfecho", lambda t, nome: {"n": int(t[nome].sum())})
    ultimo = 2022
    t, publicado = reserva_br.le_acontecimentos(("dfp",), conduta=False)
    assert recebido == [(tmp_path, {"dfp": tmp_path / "a/dfp.csv"}, False)]
    assert publicado["problema_no_documento"] == {"n": 1} and len(t) == 2
    ultimo = 2023  # o desfecho de 2023 depende de documentos lacrados: a reserva recusa
    with pytest.raises(SystemExit, match="exercício sem o ano seguinte"):
        reserva_br.le_acontecimentos(("dfp",), conduta=False)
    ultimo = 2022
    for errado in ('{"leituras": {"dfp": {"serve": true}}, "problema_no_documento": {"n": 2}}',
                   '{"leituras": {"dfp": {"serve": false}}, "problema_no_documento": {"n": 1}}'):  # fmt: skip
        contagem.write_text(errado)
        with pytest.raises(SystemExit, match="não são os das contagens públicas"):
            reserva_br.le_acontecimentos(("dfp",), conduta=False)


def test_o_aprendizado_so_com_os_exercicios_dele_e_as_contagens_publicas(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """De 2010 a 2016, sem 2012 se a leitura das correções não servir; outra contagem, e nada sai."""
    recebido: list[Any] = []
    aco = reserva_br.acontecimentos

    def monta(privados: Path, leitura: Path, serve: bool) -> pd.DataFrame:
        recebido.append((privados, leitura, serve))
        anos = [2010, 2012, ultimo]
        return pd.DataFrame({"exercicio": anos, "cd_cvm": "1", "dt_refer": [f"{a}-12-31" for a in anos],
                             "aprendizado": True, "com_um_dos_dois": [True, serve, True],
                             "queda_anual": True})  # fmt: skip

    motivos, contagem = tmp_path / "motivos_numeros.json", tmp_path / "acontecimentos_numeros.json"
    motivos.write_text('{"leituras": {"correcoes": {"arquivo": "a/correcoes.csv", "sha256": "0"}}}')
    contagem.write_text('{"leituras": {"correcoes": {"serve": true}}, "aprendizado": {"n": 3}}')
    monkeypatch.setattr(reserva_br, "MOTIVOS", motivos)
    monkeypatch.setattr(reserva_br, "ACONTECIMENTOS", contagem)
    monkeypatch.setattr(reserva_br, "PRIVADOS", tmp_path)
    monkeypatch.setattr(aco, "monta_o_aprendizado", monta)
    monkeypatch.setattr(aco, "conta_o_desfecho", lambda t, nome: {"n": int(t[nome].sum())})
    ultimo = 2016
    assert reserva_br.anos_do_aprendizado() == list(range(2010, 2017))
    t, publicado = reserva_br.le_aprendizado()
    assert recebido == [(tmp_path, tmp_path / "a/correcoes.csv", True)]
    assert list(t.columns) == ["exercicio", "cd_cvm", "dt_refer", "com_um_dos_dois", "aprendizado"] and len(t) == 3
    assert publicado == {"n": 3}
    contagem.write_text('{"leituras": {"correcoes": {"serve": false}}, "aprendizado": {"n": 3}}')
    assert reserva_br.anos_do_aprendizado() == [2010, 2011, 2013, 2014, 2015, 2016]
    assert reserva_br.le_aprendizado()[0].exercicio.tolist() == [2010, 2016]
    contagem.write_text('{"leituras": {"correcoes": {"serve": true}}, "aprendizado": {"n": 2}}')
    with pytest.raises(SystemExit, match="não são os das contagens públicas"):
        reserva_br.le_aprendizado()
    ultimo = 2017
    contagem.write_text('{"leituras": {"correcoes": {"serve": true}}, "aprendizado": {"n": 3}}')
    with pytest.raises(SystemExit, match="fora do aprendizado"):
        reserva_br.le_aprendizado()
    contagem.write_text('{"leituras": {}}')
    with pytest.raises(SystemExit, match="ainda não"):
        reserva_br.anos_do_aprendizado()


def test_os_saldos_dos_trimestres_so_de_2011_a_2023(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    pedidos: list[tuple[int, Path]] = []

    def le_saldos(ano: int, pasta: Path) -> pd.DataFrame:
        pedidos.append((ano, pasta))
        return pd.DataFrame({"receb": [entregue]})

    monkeypatch.setattr(reserva_br, "PRIVADOS", tmp_path)
    monkeypatch.setattr(reserva_br.saldos_do_itr, "le_saldos", le_saldos)
    entregue = "2024-12-31"
    reserva_br.le_saldos_do_itr(2012)
    assert pedidos == [(2012, tmp_path / "cvm/dados-abertos/itr/2026-12-25")]
    for ano in (2010, 2024):
        with pytest.raises(SystemExit, match="não há ITR"):
            reserva_br.le_saldos_do_itr(ano)
    assert len(pedidos) == 1
    entregue = "2025-01-02"
    with pytest.raises(SystemExit, match="datas de entrega depois"):
        reserva_br.le_saldos_do_itr(2023)


def _nomes(caminho: Path) -> tuple[set[str], set[str], set[str]]:
    """Os módulos importados; os nomes usados (com os atributos qualificados, como `sinais_amostra.calcula`); e os
    textos."""
    arvore = ast.parse(caminho.read_text(encoding="utf-8"))
    importados, usados, textos = set(), set(), set()
    for no in ast.walk(arvore):
        if isinstance(no, ast.Import):
            importados |= {a.name for a in no.names}
        elif isinstance(no, ast.ImportFrom):
            importados |= {f"{no.module}.{a.name}" for a in no.names} | {no.module or ""}
        elif isinstance(no, ast.Attribute):
            usados.add(no.attr)
            if isinstance(no.value, ast.Name):
                usados.add(f"{no.value.id}.{no.attr}")
        elif isinstance(no, ast.Name):
            usados.add(no.id)
        elif isinstance(no, ast.Constant) and isinstance(no.value, str):
            textos.add(no.value)
    return importados, usados, textos


PASTA = RAIZ / "chiocca" / "laboratorio" / "brasil"
EXPERIMENTO = [PASTA / n for n in ("br_exp_001.py", "br_exp_001_textos.py")]
EXPERIMENTO_2 = [PASTA / n for n in ("br_exp_002.py", "br_exp_002_textos.py")]
EXPERIMENTO_4 = [PASTA / n for n in ("br_exp_004.py", "br_exp_004_textos.py")]
EXPERIMENTO_6 = [PASTA / n for n in ("br_exp_006.py", "br_exp_006_textos.py", "medida_unica_textos.py")]
EXPERIMENTO_7 = [PASTA / n for n in ("br_exp_007.py", "br_exp_007_textos.py", "medida_unica.py")]
EXPERIMENTO_8 = [PASTA / n for n in ("br_exp_008.py", "br_exp_008_textos.py", "indice_de_pesos.py")]


def test_o_experimento_so_le_a_base_pela_reserva_do_brasil() -> None:
    """Ajuste 2: nenhum outro caminho para a base (nem a leitura de `sinais_amostra.calcula`, nem a montagem, o armazém,
    o leitor das tabelas da CVM ou os zips), e a leitura pela reserva."""
    proibidos = {"read_csv", "read_parquet", "read_table", "read_json", "ZipFile", "sinais_amostra.calcula",
                 "sinais_amostra.main", "sinais_amostra.BASE", "monta", "BASE", "BRUTOS", "Fontes", "armazem",
                 "tabelas_cvm", "montar_base", "montar_base_ate_2023", "como_era"}  # fmt: skip
    for p in [*EXPERIMENTO, *EXPERIMENTO_2, *EXPERIMENTO_4, *EXPERIMENTO_6, *EXPERIMENTO_7, *EXPERIMENTO_8]:
        importados, usados, textos = _nomes(p)
        assert not usados & proibidos, (p.name, usados & proibidos)
        assert "zipfile" not in importados and not any("data/base" in x or "brutos" in x for x in textos), p.name
        de_fora = [m for m in importados if m.startswith(("chiocca.cvm", "chiocca.base.", "chiocca.v2"))]
        assert de_fora in ([], ["chiocca.base.RAIZ"]), p.name  # da base do produto, só a raiz do repositório
    _, usados, _ = _nomes(EXPERIMENTO[0])
    assert {"reserva_br.le_empresa_ano", "reserva_br.le_contas", "reserva_br.confere_entradas",
            "reserva_br.sha_da_base", "reserva_br.le_sinais_do_estudo_1"} <= usados  # fmt: skip
    _, usados, _ = _nomes(EXPERIMENTO_2[0])
    assert {"reserva_br.confere_entradas", "reserva_br.le_sinais_do_estudo_1", "reserva_br.le_alertas_do_v2",
            "reserva_br.le_republicacoes"} <= usados  # fmt: skip
    _, usados, _ = _nomes(EXPERIMENTO_4[0])
    assert {"reserva_br.le_empresa_ano", "reserva_br.le_contas", "reserva_br.confere_entradas",
            "reserva_br.le_sinais_do_estudo_1"} <= usados  # fmt: skip
    assert "reserva_br.le_republicacoes" not in usados  # só injeção: sem cruzar com nenhum caso nem republicação
    _, usados, _ = _nomes(EXPERIMENTO_6[0])
    assert {"reserva_br.confere_entradas", "reserva_br.le_sinais_do_estudo_1", "reserva_br.le_acontecimentos",
            "reserva_br.le_indice_congelado"} <= usados  # fmt: skip
    assert "reserva_br.le_republicacoes" not in usados  # a republicação anual de 2018 a 2022 está gasta
    _, usados, _ = _nomes(EXPERIMENTO_7[0])
    assert {"reserva_br.le_empresa_ano", "reserva_br.le_contas", "reserva_br.confere_entradas",
            "reserva_br.le_sinais_do_estudo_1", "reserva_br.le_acontecimentos",
            "reserva_br.le_saldos_do_itr"} <= usados  # fmt: skip
    assert "reserva_br.le_republicacoes" not in usados  # a republicação anual de 2018 a 2022 está gasta
    _, usados, _ = _nomes(EXPERIMENTO_8[0])
    assert {"reserva_br.le_empresa_ano", "reserva_br.le_contas", "reserva_br.confere_entradas",
            "reserva_br.le_sinais_do_estudo_1", "reserva_br.le_aprendizado",
            "reserva_br.anos_do_aprendizado"} <= usados  # fmt: skip
    # nada de 2017 em diante é lido com o acontecimento: só a leitura do aprendizado
    assert not {"reserva_br.le_republicacoes", "reserva_br.le_acontecimentos"} & usados


def test_o_aprendizado_dos_eua_so_le_pela_reserva_dos_eua_e_so_de_2011_a_2016() -> None:
    caminho = RAIZ / "chiocca" / "laboratorio" / "eua" / "para_o_br_exp_008.py"
    importados, usados, _ = _nomes(caminho)
    assert {"reserva.le_tabela", "reserva.le_tags"} <= usados
    assert not {"read_csv", "ZipFile", "reserva.le_trimestre"} & usados and "zipfile" not in importados
    assert (min(para_o_br_exp_008.EXERCICIOS), max(para_o_br_exp_008.EXERCICIOS)) == (2011, 2016)


def test_o_experimento_nao_importa_o_estudo_2_nem_o_motor_v2() -> None:
    """Ficha, decisão 1: o módulo do experimento não importa nada do estudo 2 (chiocca.v2.estudo2) nem do motor v2."""
    reserva = RAIZ / "chiocca" / "laboratorio" / "reserva_br.py"
    todos = [*EXPERIMENTO, *EXPERIMENTO_2, *EXPERIMENTO_4, *EXPERIMENTO_6, *EXPERIMENTO_7, *EXPERIMENTO_8]
    for p in [*todos, reserva]:
        importados, _, _ = _nomes(p)
        assert not [m for m in importados if "estudo2" in m or "motor_v2" in m or m.startswith("chiocca.eua")], p.name


def test_a_execucao_limpa_le_pela_reserva_e_nunca_abre_o_lacrado(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    base = _base(tmp_path)
    abertos = _registra_leituras(monkeypatch)
    meta = reserva_br.le_empresa_ano(base)
    meta = meta.assign(plano="outro")  # sem as contas do plano não financeiro, os sinais ficam sem valor

    def ler(ano: int, ea: pd.DataFrame) -> pd.DataFrame:
        return reserva_br.le_contas(ano, ea, base)

    s, leituras = br_exp_001.execucao_limpa(meta, ler)
    assert list(zip(s.exercicio, s.cd_cvm)) == [(2023, "100")] and leituras == [None]
    assert abertos == ["empresa_ano.csv", "contas_2023.csv.gz"]
