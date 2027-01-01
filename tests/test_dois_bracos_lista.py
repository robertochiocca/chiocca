"""O programa da lista dos dois braços (rascunho do pré-registro, seções 2 a 4, 7 e 11), com companhias inventadas."""

from __future__ import annotations

import ast
import hashlib
import io
import json
from datetime import date
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest

from chiocca import cdi, variaveis
from chiocca.cvm import Fontes
from chiocca.dois_bracos import abertura, copias, lista, registro
from chiocca.laboratorio.brasil import indice_de_pesos as ip
from chiocca.v2 import lacre
from chiocca.v2.estudo2 import lista as do_estudo_2
from tests import fixtures_cvm as fx
from tests import fixtures_dois_bracos as fd

HOJE = date(2027, 5, 4)


def _serie_do_cdi(p: Path, de: str = "2021-01-01", ate: str = "2027-04-30", valor: float = 12.0) -> Path:
    d = pd.DataFrame({"data": pd.bdate_range(de, ate).date, "valor": valor})
    p.parent.mkdir(parents=True, exist_ok=True)
    d.to_csv(p, index=False)
    return p


COMPANHIAS = tuple(str(100 + k) for k in range(12))
SECURITIZADORA = "Securitização de Recebíveis"  # do setor financeiro, com o plano de contas comum


def _escreve(pasta: Path, ano: int, docs: list[dict[str, object]], **muda: dict[str, Any]) -> None:
    """A DFP do ano com as doze companhias; o fornecedor de cada uma cresce com o código. `muda` troca contas de uma."""
    fim = f"{ano}-12-31"
    partes = []
    for k, cd in enumerate(COMPANHIAS):
        minhas = {"fornecedores": (60 + 5 * k, 50)}
        versao = max(int(str(d["VERSAO"])) for d in docs if str(d["CD_CVM"]).lstrip("0") == cd)
        partes.append(fd.contas(cd, fim, versao, **(minhas | muda.get(f"c{cd}", {}))))
    fx.escreve_dfp(pasta, ano, docs, fd.junta(*partes))
    fx.escreve_fca(pasta, ano, [(cd, 1, f"{ano}-05-20", "Comércio") for cd in COMPANHIAS])
    fx.escreve_cadastro(pasta, [(cd, "ATIVO", "Comércio") for cd in COMPANHIAS])


def _docs(ano: int, **entregas: str) -> list[dict[str, object]]:
    """Uma versão por companhia, entregue em março, salvo a data trocada."""
    return [fx.doc(cd, f"{ano}-12-31", 1, entregas.get(f"c{cd}", f"{ano + 1}-03-{10 + k:02d}"), 1000 + k)
            for k, cd in enumerate(COMPANHIAS)]  # fmt: skip


@pytest.fixture
def liberado(tmp_path: Path) -> Path:
    """O exercício de 2022, dentro do lacre, numa pasta como as do estudo 1."""
    pasta = tmp_path / "brutos"
    pasta.mkdir()
    sem_lucro = {"lucro_liquido": None}
    so_forn = {"estoques": None, "contas_a_receber": None}
    _escreve(pasta, 2022, _docs(2022, c105="2023-04-28", c103="2023-04-20"), c111=sem_lucro, c110=so_forn,
             c102={"patrimonio_liquido": (100, 430)})  # fmt: skip
    return pasta


def _calcula(pasta: Path, tmp: Path, **k: Any) -> tuple[pd.DataFrame, pd.DataFrame]:
    return lista.calcula(Fontes(pasta, tmp / "enet"), 2022, _serie_do_cdi(tmp / "cdi.csv"), HOJE, **k)


# ---- o que entra e os valores ----


def test_as_avaliadas_e_a_alavancagem_sao_as_do_motor_v1(liberado: Path, tmp_path: Path) -> None:
    """O mesmo caminho do estudo 2 (e, por ele, do estudo 1): as mesmas empresa-anos e os mesmos valores."""
    dele = do_estudo_2.calcular(Fontes(liberado, tmp_path / "enet"), [2022])
    dele = dele[(dele.amostra == "nao_financeira") & dele.avaliada.astype(bool)]
    _, a = _calcula(liberado, tmp_path)
    assert a.cd_cvm.tolist() == dele.cd_cvm.tolist() == sorted(COMPANHIAS, key=int)
    assert a.alavancagem.tolist() == dele.alavancagem.tolist() and a.versao.tolist() == dele.versao.tolist()


def test_o_indice_e_o_congelado_com_os_dois_anos_da_mesma_dfp(liberado: Path, tmp_path: Path) -> None:
    _, a = _calcula(liberado, tmp_path)
    contas = Fontes(liberado, tmp_path / "enet").contas_abertas(2022)[("104", "2022-12-31", "con")]
    t, t1 = (variaveis.le_ordem(contas, o).valores for o in (variaveis.ULTIMO, variaveis.PENULTIMO))
    x = ip.ingredientes(t, t1, 0.12)
    assert x is not None
    congelado = json.loads(lista.INDICE_CONGELADO.read_text(encoding="utf-8"))
    esperada = ip.nota_congelada(np.array([[x[k] for k in ip.INGREDIENTES]]), congelado)[0]
    assert a.set_index("cd_cvm").indice["104"] == pytest.approx(esperada, rel=1e-12) and esperada > 0


def test_sem_o_lucro_nao_ha_nota_e_a_conta_que_falta_conta_zero(liberado: Path, tmp_path: Path) -> None:
    _, a = _calcula(liberado, tmp_path)
    a = a.set_index("cd_cvm")
    assert np.isnan(a.indice["111"]) and not a.lista_indice["111"]
    assert np.isfinite(a.indice["110"])  # sem estoques e sem recebíveis: os dois ingredientes contam zero


def test_o_indice_congelado_e_o_do_texto(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    texto = Path(registro.RAIZ / "docs" / "pre-registro-dois-bracos-rascunho.md").read_text(encoding="utf-8")
    assert f"`{lista.INDICE_SHA256}`" in texto
    outro = tmp_path / "indice.json"
    outro.write_bytes(lista.INDICE_CONGELADO.read_bytes() + b"\n")
    monkeypatch.setattr(lista, "INDICE_CONGELADO", outro)
    with pytest.raises(SystemExit, match="índice congelado"):
        lista.le_o_indice()


def test_a_demora_e_a_da_primeira_entrega(tmp_path: Path) -> None:
    pasta = tmp_path / "brutos"
    pasta.mkdir()
    docs = [*_docs(2022, c105="2023-04-28"), fx.doc("101", "2022-12-31", 2, "2023-04-25", 2000)]
    _escreve(pasta, 2022, docs)
    _, a = _calcula(pasta, tmp_path)
    a = a.set_index("cd_cvm")
    assert a.demora["101"] == (date(2023, 3, 11) - date(2022, 12, 31)).days == 70 and a.versao["101"] == 2
    assert a.demora["105"] == a.demora.max() == 118 and a.lista_demora["105"]


# ---- as listas ----


def test_as_listas_sao_os_dez_por_cento_arredondados_para_cima(liberado: Path, tmp_path: Path) -> None:
    _, a = _calcula(liberado, tmp_path)
    assert len(a) == 12 and a.lista_demora.sum() == a.lista_indice.sum() == 2
    assert set(a[a.lista_demora].cd_cvm) == {"105", "103"}
    assert set(a[a.lista_indice].cd_cvm) == set(a.sort_values("indice", ascending=False).cd_cvm.head(2))


def test_no_empate_vale_a_alavancagem_e_depois_o_menor_codigo(tmp_path: Path) -> None:
    pasta = tmp_path / "brutos"
    pasta.mkdir()
    iguais = {f"c{cd}": "2023-03-31" for cd in COMPANHIAS}
    _escreve(pasta, 2022, _docs(2022, **iguais), c107={"patrimonio_liquido": (100, 430)})
    _, a = _calcula(pasta, tmp_path)
    assert a[a.lista_demora].cd_cvm.tolist() == ["100", "107"]  # a 107 deve mais; entre as outras, o menor código


# ---- o CDI ----


def test_o_juro_e_refeito_com_a_serie_guardada_e_com_a_registrada_nada_muda(liberado: Path, tmp_path: Path) -> None:
    fontes = Fontes(liberado, tmp_path / "enet")
    dele = do_estudo_2.calcular(fontes, [2022]).set_index("cd_cvm")
    todas, _ = lista.calcula(fontes, 2022, cdi.SNAPSHOT, HOJE)
    t = todas.set_index("cd_cvm").loc[dele.index]
    pd.testing.assert_series_equal(t.juro, dele.juro)
    pd.testing.assert_series_equal(t.cdi_medio, dele.cdi_medio)
    outra, _ = _calcula(liberado, tmp_path)
    o = outra.set_index("cd_cvm").loc[dele.index]
    assert (o.cdi_medio == 0.12).all() and (o.juro - (o.juro_implicito - 0.12) * 100).abs().max() < 1e-9


@pytest.mark.parametrize(("de", "ate"), [("2021-01-01", "2022-11-30"), ("2022-03-01", "2023-06-30")])
def test_uma_serie_que_nao_cobre_os_doze_meses_e_recusada(liberado: Path, tmp_path: Path, de: str, ate: str) -> None:
    serie = _serie_do_cdi(tmp_path / f"{de}.csv", de, ate)
    with pytest.raises(SystemExit, match="não cobre"):
        lista.calcula(Fontes(liberado, tmp_path / "enet"), 2022, serie, HOJE)


# ---- o lacre ----


class FontesProibidas(Fontes):
    """Falha em qualquer leitura: serve para ver que o lacre recusa antes de abrir."""

    def __init__(self) -> None:
        super().__init__(Path("/nada"))

    def _nao(self, *a: object) -> Any:
        raise AssertionError("abriu um arquivo antes do lacre")

    _indice_dfp = _contas_abertas = _fca = _cadastro = _nao  # type: ignore[assignment]


def test_o_lacre_recusa_antes_de_abrir_qualquer_arquivo(tmp_path: Path) -> None:
    for ano in (2024, 2025, 2031):
        with pytest.raises(lacre.ExercicioLacrado):
            lista.calcula(FontesProibidas(), ano, tmp_path / "nada.csv", date(2033, 1, 1))
    with pytest.raises(SystemExit, match="ainda não estão registrados"):
        lista.calcula(FontesProibidas(), 2026, tmp_path / "nada.csv", date(2033, 1, 1))


def test_o_programa_da_lista_nao_abre_itr_nem_compara(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    arvore = ast.parse(Path(lista.__file__).read_text(encoding="utf-8"))
    importados = {a.name for n in ast.walk(arvore) if isinstance(n, ast.ImportFrom | ast.Import) for a in n.names}
    assert not importados & {"republicacoes", "motivos", "leitura", "comparativo"}
    pedidos = []

    def guardadas(d: Path, p: Path, conjunto: str, ano: int | None, ate: date) -> tuple[copias.Copia, ...]:
        pedidos.append((conjunto, ano))
        return ()

    monkeypatch.setattr(copias, "guardadas", guardadas)
    monkeypatch.setattr(registro, "confere_o_congelamento", lambda: {})
    with pytest.raises(SystemExit):
        lista.gera(2026, tmp_path, tmp_path, HOJE, "a" * 40, HOJE)
    assert {c for c, _ in pedidos} <= {"dfp", "fca", "cadastro"} and {a for _, a in pedidos} <= {2026, None}


# ---- os dias ----


@pytest.mark.parametrize(
    ("ano", "dia"),
    [(2026, "2027-05-07"), (2027, "2028-05-08"), (2028, "2029-05-08"), (2029, "2030-05-08"), (2030, "2031-05-08")],
)
def test_o_quinto_dia_util_depois_do_fim_de_abril(ano: int, dia: str) -> None:
    assert lista.prazo(ano).isoformat() == dia  # o primeiro de maio não é dia útil


# ---- o comando inteiro, com um exercício de 2026 inventado ----


@pytest.fixture
def guardados(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> fd.Guardados:
    """As cópias de uma lista de 2026 inventada, com o registro aceito e o relógio parado em 04/05/2027."""
    g = fd.Guardados(tmp_path)
    antes = _docs(2026, c105="2027-04-28")
    for dia, refeita, docs in (
        ("2027-04-30", "2027-04-25", [d for d in antes if str(d["DT_RECEB"]) <= "2027-04-24"]),
        ("2027-05-02", "2027-05-02", [*antes, fx.doc("101", "2026-12-31", 2, "2027-05-01", 2000)]),
    ):
        dfp = g.pasta("dfp", dia)
        ultimas: dict[str, int] = {}
        for d in docs:
            cd = str(d["CD_CVM"]).lstrip("0")
            ultimas[cd] = max(ultimas.get(cd, 0), int(str(d["VERSAO"])))
        partes = [fd.contas(cd, "2026-12-31", ultimas[cd], fornecedores=(60 + 5 * k, 50))
                  for k, cd in enumerate(COMPANHIAS) if cd in ultimas]  # fmt: skip
        fx.escreve_dfp(dfp, 2026, docs, fd.junta(*partes))
        g.anota("dfp", dia, "dfp_cia_aberta_2026.zip", refeita)
    setores = [(cd, 1, "2026-05-20", SECURITIZADORA if cd == "107" else "Comércio") for cd in COMPANHIAS]
    fx.escreve_fca(g.pasta("fca", "2027-05-02"), 2026, setores)
    g.anota("fca", "2027-05-02", "fca_cia_aberta_2026.zip")
    fx.escreve_cadastro(g.pasta("cadastro", "2027-05-02"), [(cd, "ATIVO", "Comércio") for cd in COMPANHIAS])
    g.anota("cadastro", "2027-05-02", "cad_cia_aberta.csv")
    serie = _serie_do_cdi(tmp_path / "cdi_sgs4389.csv")
    g.no_dados_brutos("bcb/sgs-4389/2027-05-03/cdi_sgs4389.csv", serie.read_bytes())
    monkeypatch.setattr(registro, "confere_o_congelamento", lambda: {"python": registro.versao_do_python()})
    monkeypatch.setattr(lista, "_hoje", lambda: HOJE)
    monkeypatch.setattr(lista, "REGISTRO_DAS_LISTAS", tmp_path / "dois_bracos_listas.json")
    monkeypatch.setattr(lista, "_commit_limpo", lambda: "c" * 40)
    return g


def _roda(g: fd.Guardados, *opcoes: str) -> int:
    return lista.main(["2026", "--dados-brutos", str(g.dados_brutos), "--privados", str(g.privados), *opcoes])


def test_o_comando_grava_a_lista_e_em_publico_so_o_sha_e_as_contagens(
    guardados: fd.Guardados, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    saida = tmp_path / "lista_2026.csv"
    assert _roda(guardados, "--saida", str(saida)) == 0
    conteudo = saida.read_bytes()
    publico = json.loads(lista.REGISTRO_DAS_LISTAS.read_text(encoding="utf-8"))["2026"]
    assert publico["sha256"] == hashlib.sha256(conteudo).hexdigest() and publico["feita_em"] == "2027-05-04"
    assert publico["contagens"] == {"avaliadas": 12, "na_lista_da_demora": 2, "na_lista_do_indice": 2,
                                    "sem_nota_do_indice": 0, "sem_a_versao_do_corte": 0}  # fmt: skip
    assert publico["no_prazo"] is True
    nomes = [n for n, _ in publico["entradas"]]
    assert nomes[:2] == ["dfp/2027-04-30/dfp_cia_aberta_2026.zip", "dfp/2027-05-02/dfp_cia_aberta_2026.zip"]
    assert "bcb/sgs-4389/2027-05-03/cdi_sgs4389.csv" in nomes and any("indice_de_pesos" in n for n in nomes)
    # nem o registro público nem a tela dizem uma companhia
    codigos = set(COMPANHIAS)
    fora = capsys.readouterr().out + json.dumps(publico["contagens"])
    assert not codigos & set(fora.replace(":", " ").replace(",", " ").split())

    texto = conteudo.decode("utf-8")
    assert "\r" not in texto and texto.startswith(lista.TITULO + "\n# commit: " + "c" * 40 + "\n")
    linhas = [x for x in texto.splitlines() if not x.startswith("#")]
    t = pd.read_csv(io.StringIO("\n".join(linhas)), dtype=str)
    assert list(t.columns) == list(lista.COLUNAS) and t.cd_cvm.tolist() == list(COMPANHIAS)
    # a 101 entregou de novo em 01/05: vale a versão 1, da cópia do dia do corte; a 105 só está na do dia 02/05
    um = t.set_index("cd_cvm")
    assert um.versao["101"] == "1" and um.lista_demora["105"] == "1"
    lida = lista.le(conteudo)
    assert lida.lista_demora.sum() == 2 and lida.demora.dtype.kind == "i" and lida.lista_indice.dtype == bool


def test_da_conta_do_laboratorio_a_lista_so_roda_quatro_arquivos(guardados: fd.Guardados, tmp_path: Path) -> None:
    """E os quatro entram no registro (decisão de Roberto de 29/12/2026)."""
    with fd.o_que_roda_do_laboratorio() as arquivos:
        assert _roda(guardados, "--saida", str(tmp_path / "lista_2026.csv")) == 0
    assert arquivos == {f"chiocca/laboratorio/{a}.py" for a in ("brasil/indice_de_pesos", "brasil/medida_unica",
                                                               "brasil/br_exp_003", "eua/us_exp_006_v2")}  # fmt: skip
    assert arquivos <= set(registro.DO_LABORATORIO)


def test_refazer_depois_com_mais_copias_guardadas_da_o_mesmo_arquivo(
    guardados: fd.Guardados, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    saida = tmp_path / "lista_2026.csv"
    _roda(guardados, "--saida", str(saida))
    # três anos depois: outra cópia da DFP, em que quase tudo mudou, outro cadastro e outra série do CDI
    dfp = guardados.pasta("dfp", "2028-04-30")
    fx.escreve_dfp(dfp, 2026, [fx.doc("100", "2026-12-31", 2, "2028-01-10", 9)], fd.contas("100", "2026-12-31", 2))
    guardados.anota("dfp", "2028-04-30", "dfp_cia_aberta_2026.zip")
    fx.escreve_cadastro(guardados.pasta("cadastro", "2028-04-30"), [("100", "CANCELADA", "Bancos")])
    guardados.anota("cadastro", "2028-04-30", "cad_cia_aberta.csv")
    guardados.no_dados_brutos("bcb/sgs-4389/2028-05-01/cdi_sgs4389.csv", b"data,valor\n")
    monkeypatch.setattr(lista, "_hoje", lambda: date(2030, 5, 6))
    assert _roda(guardados, "--conferir") == 0
    refeita = lista.refaz(2026, guardados.dados_brutos, guardados.privados, date(2030, 5, 6))
    assert refeita.conteudo == saida.read_bytes()
    # o setor de cada uma é o do corte, e não o do cadastro de três anos depois; ele não está no arquivo da lista
    setor = dict(zip(refeita.avaliadas.cd_cvm, refeita.avaliadas.setor, strict=True))
    assert setor == dict.fromkeys(COMPANHIAS, "Comércio") | {"107": SECURITIZADORA}
    assert "setor" not in lista.COLUNAS and SECURITIZADORA.encode() not in refeita.conteudo
    r = json.loads(lista.REGISTRO_DAS_LISTAS.read_text(encoding="utf-8"))
    r["2026"]["sha256"] = "0" * 64
    lista.REGISTRO_DAS_LISTAS.write_text(json.dumps(r), encoding="utf-8")
    with pytest.raises(SystemExit, match="não é o registrado"):
        lista.refaz(2026, guardados.dados_brutos, guardados.privados, date(2030, 5, 6))
    assert _roda(guardados, "--conferir") == 1


def test_uma_lista_gravada_nao_e_gravada_de_novo(guardados: fd.Guardados, tmp_path: Path) -> None:
    _roda(guardados, "--saida", str(tmp_path / "a.csv"))
    with pytest.raises(SystemExit, match="já está registrada"):
        _roda(guardados, "--saida", str(tmp_path / "b.csv"))


def test_a_lista_atrasada_so_usa_as_copias_do_prazo(guardados: fd.Guardados, tmp_path: Path,
                                                    monkeypatch: pytest.MonkeyPatch) -> None:  # fmt: skip
    monkeypatch.setattr(lista, "_hoje", lambda: date(2027, 6, 1))
    dfp = guardados.pasta("dfp", "2027-05-24")
    fx.escreve_dfp(dfp, 2026, [fx.doc("100", "2026-12-31", 1, "2027-03-10", 9)], fd.contas("100", "2026-12-31"))
    guardados.anota("dfp", "2027-05-24", "dfp_cia_aberta_2026.zip")
    _roda(guardados, "--saida", str(tmp_path / "a.csv"))
    r = json.loads(lista.REGISTRO_DAS_LISTAS.read_text(encoding="utf-8"))["2026"]
    assert r["no_prazo"] is False and not any("2027-05-24" in n for n, _ in r["entradas"])


def test_sem_copia_refeita_depois_do_corte_e_no_prazo_nao_ha_lista(tmp_path: Path, guardados: fd.Guardados) -> None:
    _sem_a_copia(guardados, "dfp/2027-05-02")
    with pytest.raises(SystemExit, match="refeita depois do corte"):
        _roda(guardados, "--saida", str(tmp_path / "a.csv"))
    assert not (tmp_path / "a.csv").exists() and not lista.REGISTRO_DAS_LISTAS.exists()


def _sem_a_copia(g: fd.Guardados, nome: str) -> None:
    linhas = g.manifesto.read_text(encoding="utf-8").splitlines(keepends=True)
    g.manifesto.write_text("".join(x for x in linhas if nome not in x), encoding="utf-8")


@pytest.mark.parametrize(("conjunto", "ano"), [("fca", 2026), (copias.CADASTRO, None)])
def test_o_fca_e_o_cadastro_tambem_sao_de_depois_do_corte(
    guardados: fd.Guardados, tmp_path: Path, conjunto: str, ano: int | None
) -> None:
    nome = copias.nome_do_arquivo(conjunto, ano)
    novo = guardados.pasta(conjunto, "2027-05-02") / nome
    (guardados.pasta(conjunto, "2027-04-24") / nome).write_bytes(novo.read_bytes())
    guardados.anota(conjunto, "2027-04-24", nome)
    _sem_a_copia(guardados, f"{conjunto}/2027-05-02")
    with pytest.raises(SystemExit, match=f"{nome} é de antes do corte"):
        _roda(guardados, "--saida", str(tmp_path / "a.csv"))


def _perde_a_versao_da_104(g: fd.Guardados) -> None:
    """A versão 2 da 104 é de 29/04 e a 3, de 01/05: a 2, que vale, não é a última em nenhuma cópia."""
    dfp = g.pasta("dfp", "2027-05-04")
    docs = [*_docs(2026, c105="2027-04-28"), fx.doc("104", "2026-12-31", 2, "2027-04-29", 3000),
            fx.doc("104", "2026-12-31", 3, "2027-05-01", 3001)]  # fmt: skip
    partes = [fd.contas(cd, "2026-12-31", 3 if cd == "104" else 1) for cd in COMPANHIAS]
    fx.escreve_dfp(dfp, 2026, docs, fd.junta(*partes))
    g.anota("dfp", "2027-05-04", "dfp_cia_aberta_2026.zip", "2027-05-04")
    _sem_a_copia(g, "dfp/2027-05-02")


def test_a_versao_perdida_e_procurada_antes_e_so_entao_a_companhia_sai(guardados: fd.Guardados, tmp_path: Path) -> None:
    _perde_a_versao_da_104(guardados)
    saida, pendentes = tmp_path / "a.csv", tmp_path / "pendentes.txt"
    with pytest.raises(SystemExit, match="versões do corte"):
        _roda(guardados, "--saida", str(saida))
    assert _roda(guardados, "--pendentes", str(pendentes)) == 0
    assert pendentes.read_text(encoding="utf-8") == "3000 2\n" and not saida.exists()
    # procurada no ENET e não achada: a companhia sai dos dois braços, e só a contagem é dita, com a máscara
    assert _roda(guardados, "--perdidas", str(pendentes), "--saida", str(saida)) == 0
    r = json.loads(lista.REGISTRO_DAS_LISTAS.read_text(encoding="utf-8"))["2026"]
    assert r["contagens"]["sem_a_versao_do_corte"] == "menos de 5" and r["contagens"]["avaliadas"] == 11
    assert "104" not in lista.le(saida.read_bytes()).cd_cvm.tolist()


def test_a_versao_perdida_que_o_enet_ainda_tem_entra(guardados: fd.Guardados, tmp_path: Path) -> None:
    _perde_a_versao_da_104(guardados)
    do_enet = [(dem, ordem, codigo, fd.DESCRICOES.get(nome, nome), 1000.0 * v)
               for nome, par in fd.CONTAS_PADRAO.items() for dem, codigo in [variaveis.CONTAS[nome]]
               for ordem, v in zip(("ÚLTIMO", "PENÚLTIMO"), par, strict=True)]  # fmt: skip
    guardados.tabela_do_enet(3000, do_enet, "2027-05-04")
    saida = tmp_path / "a.csv"
    assert _roda(guardados, "--saida", str(saida)) == 0
    t = lista.le(saida.read_bytes()).set_index("cd_cvm")
    assert t.versao["104"] == 2 and t.demora["104"] == (date(2027, 3, 14) - date(2026, 12, 31)).days
    r = json.loads(lista.REGISTRO_DAS_LISTAS.read_text(encoding="utf-8"))["2026"]
    assert any(n.startswith("enet/3000_con.csv") for n, _ in r["entradas"])


def test_o_comando_so_faz_as_listas_do_texto(tmp_path: Path) -> None:
    for ano in ("2022", "2025", "2031"):
        with pytest.raises(SystemExit, match="2026 a 2030"):
            lista.main([ano, "--dados-brutos", str(tmp_path), "--privados", str(tmp_path), "--saida", "x"])
    assert abertura.EXERCICIOS == range(2026, 2031)
