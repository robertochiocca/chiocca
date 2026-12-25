"""A contagem das republicações de 2010 a 2022 e o poder do teste de 2027 (decisão de Roberto de 25/12/2026, item 5).

As companhias daqui são fictícias. A contagem é conferida com a função registrada do estudo 2 (`secundaria`)."""

from __future__ import annotations

import inspect
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from chiocca import base, reproducao_estudo_1
from chiocca.cvm import Fontes
from chiocca.v2 import estudo2_numeros, lacre
from chiocca.v2 import republicacoes as rp
from chiocca.v2.estudo2 import secundaria
from tests import fixtures_cvm as fx

R = json.loads(rp.DESTINO.read_text(encoding="utf-8"))
JANELAS = ("de_2010_a_2022", "de_2013_a_2022")

# cd -> (patrimônio, lucro, receita) na DFP de 2020 e no comparativo da DFP de 2021, em mil reais; ativo total de 1.000,
# que só muda (mil vezes) na 21
MUNDO = {
    "21": ((400, 50, 500), (400_000, 50_000, 500_000)),  # tudo muda mil vezes
    "22": ((400, 50, 500), (400_000, 50_000, 300)),  # as duas contas mudam mil vezes, e a receita, não
    "23": ((400, 50, 500), (400_000, 30, 500)),  # só o patrimônio muda mil vezes, e o lucro cai
    "24": ((400, 50, 500), (380, 50, 500)),  # o patrimônio cai
    "25": ((400, 50, 500), (430, 30, 500)),  # o patrimônio sobe e o lucro cai
    "26": ((400, 50, 500), (430, 50, 500)),  # só aumento
    "27": ((400, 50, 500), (400, 50, 470)),  # só a receita: republicação larga
    "28": ((400, 50, 500), (395, 50, 500)),  # abaixo de 1% do ativo
    "29": ((400, 50, 500), (399_800, 50_000, 500_000)),  # quase mil vezes: não é exato
}
GRUPO = {"21": rp.ESCALA, "22": rp.ESCALA, "23": rp.QUEDA, "24": rp.QUEDA, "25": rp.QUEDA, "26": rp.SO_AUMENTO,
         "27": None, "28": None, "29": rp.SO_AUMENTO}  # fmt: skip
CONTAS = {
    "BPP_con": ("2.03", "Patrimônio Líquido Consolidado"),
    "DRE_con": ("3.11", "Lucro/Prejuízo Consolidado do Período"),
}
RECEITA = ("3.01", "Receita de Venda de Bens e/ou Serviços")


def _linhas(cd: str, dt: str, ordem: str, valores: tuple[int, int, int]) -> dict[str, list[dict[str, object]]]:
    pl, ll, receita = valores
    ativo = 1_000_000 if cd == "21" and ordem == "PENÚLTIMO" else 1000
    return {
        "BPA_con": [fx.linha(cd, dt, 1, ordem, "1", "Ativo Total", ativo)],
        "BPP_con": [fx.linha(cd, dt, 1, ordem, *CONTAS["BPP_con"], pl)],
        "DRE_con": [fx.linha(cd, dt, 1, ordem, *CONTAS["DRE_con"], ll), fx.linha(cd, dt, 1, ordem, *RECEITA, receita)],
    }


@pytest.fixture(scope="module")
def fontes(tmp_path_factory: pytest.TempPathFactory) -> Fontes:
    pasta = tmp_path_factory.mktemp("cvm")
    for ano, ordem, qual in ((2020, "ÚLTIMO", 0), (2021, "PENÚLTIMO", 1)):
        dt = f"{ano}-12-31"
        indice = [fx.doc(cd, dt, 1, f"{ano + 1}-03-10", int(cd) * 100 + ano - 2019) for cd in MUNDO]
        arquivos: dict[str, list[dict[str, object]]] = {"BPA_con": [], "BPP_con": [], "DRE_con": []}
        for cd, valores in MUNDO.items():
            for nome, linhas in _linhas(cd, dt, ordem, valores[qual]).items():
                arquivos[nome] += linhas
        fx.escreve_dfp(pasta, ano, indice, arquivos)
    return Fontes(pasta, pasta / "enet")


def _lista(fontes: Fontes) -> pd.DataFrame:
    lidas = {cd: base.como_era(fontes, cd, 2020) for cd in MUNDO}
    return pd.DataFrame({
        "exercicio": 2020, "cd_cvm": list(MUNDO), "dt_refer": "2020-12-31", "amostra": "nao_financeira",
        "avaliada": True, "em_alerta": False, "alerta_regra_boba": False, "n_sinais": 0, "mscore": float("nan"),
        "alavancagem": float("nan"), "versao": [lt.versao for lt in lidas.values()],
        "num_doc": [lt.num_doc for lt in lidas.values()],
    })  # fmt: skip


def test_a_regra_e_a_registrada_no_estudo_2() -> None:
    assert set(rp.LINHAS_ESTREITAS) == secundaria.LINHAS_ESTREITAS
    assert rp.PERCENTIL_INFERIOR == secundaria.PERCENTIL_INFERIOR


def test_mil_vezes_e_exato_e_nos_dois_sentidos() -> None:
    assert rp.mil_vezes(5.0, 5000.0) and rp.mil_vezes(-5000.0, -5.0)
    assert not rp.mil_vezes(5.0, 5001.0) and not rp.mil_vezes(5.0, -5000.0) and not rp.mil_vezes(5.0, 0.0)
    assert rp.mil_vezes(5.0, 5001.0, folga=0.005) and not rp.mil_vezes(5.0, 5100.0, folga=0.005)


def test_a_contagem_sai_igual_a_da_funcao_registrada(fontes: Fontes) -> None:
    registrada = secundaria.republicacoes(fontes, _lista(fontes)).set_index("cd_cvm")
    for cd in MUNDO:
        linha = rp.compara(base.como_era(fontes, cd, 2020), base.como_era(fontes, cd, 2021))
        assert linha["republicada"] == bool(registrada.at[cd, "estreita"]), cd
        assert linha["larga"] == bool(registrada.at[cd, "larga"]), cd
        assert linha["grupo"] == GRUPO[cd], cd


def test_as_outras_leituras_do_erro_de_escala(fontes: Fontes) -> None:
    linhas = pd.DataFrame(
        [rp.compara(base.como_era(fontes, cd, 2020), base.como_era(fontes, cd, 2021)) for cd in MUNDO])  # fmt: skip
    o = rp.outras_leituras(linhas[linhas.republicada])
    assert o["todas_as_contas_das_demonstracoes"] == {rp.ESCALA: 1, rp.QUEDA: 3, rp.SO_AUMENTO: 3}
    assert o["patrimonio_e_lucro_com_folga_de_0,5%"][rp.ESCALA] == 3  # com a folga, a de quase mil vezes entra


def _grava_base(pasta: Path, fontes: Fontes) -> None:
    """A base do estudo 1 em miniatura: as DFPs de 2020 e 2021, e os outros exercícios sem nenhuma companhia."""
    tabela: list[dict[str, object]] = []
    contas: dict[int, list[pd.DataFrame]] = {a: [] for a in range(rp.EXERCICIOS.start, rp.EXERCICIOS.stop + 1)}
    for ano in (2020, 2021):
        for cd in MUNDO:
            lt = base.como_era(fontes, cd, ano)
            linha: dict[str, object] = {"exercicio": ano, "cd_cvm": cd, "num_doc": lt.num_doc, "dt_refer": lt.dt_refer}
            tabela.append(linha | {"dt_receb": str(lt.dt_receb), "status": lt.status, "tipo": lt.tipo})
            contas[ano].append(lt.contas.assign(cd_cvm=cd, dt_refer=lt.dt_refer))
    tabela += [tabela[0] | {"exercicio": 2024}, tabela[0] | {"exercicio": 2023, "dt_receb": "2025-01-02"}]
    pd.DataFrame(tabela).to_csv(pasta / "empresa_ano.csv", index=False)
    vazia = pd.DataFrame(columns=[*base.COLUNAS, "cd_cvm", "dt_refer"])
    for ano, partes in contas.items():
        (pd.concat(partes) if partes else vazia).to_csv(pasta / f"contas_{ano}.csv.gz", index=False)


def test_da_base_guardada_a_contagem(fontes: Fontes, tmp_path: Path) -> None:
    _grava_base(tmp_path, fontes)
    tabela = rp.le_empresa_ano(tmp_path)
    assert set(tabela.exercicio) == {2020, 2021}  # 2024 e o que foi entregue depois de 31/12/2024 ficam fora
    avaliadas = pd.DataFrame({"exercicio": 2020, "cd_cvm": list(MUNDO), "dt_refer": "2020-12-31"})
    ea = rp.empresa_anos(avaliadas, tabela, tmp_path)
    assert {cd: g if isinstance(g, str) else None for cd, g in zip(ea.cd_cvm, ea.grupo)} == GRUPO
    c = rp.contagem(ea)
    assert c["avaliadas_pelo_v1"] == c["de_2010_a_2022"]["comparadas"] == 9 and c["regra_larga"] == 8
    assert c["de_2010_a_2022"]["grupos"] == {rp.ESCALA: 2, rp.QUEDA: 3, rp.SO_AUMENTO: 2}
    assert len(rp._comparaveis(avaliadas, tabela)) == 9
    sem_seguinte = rp.empresa_anos(avaliadas, tabela[tabela.exercicio == 2020], tmp_path)
    assert set(sem_seguinte.situacao) == {base.SEM_DOCUMENTO}


def test_o_lacre_vale_na_leitura(tmp_path: Path) -> None:
    assert rp.EXERCICIOS.stop == lacre.ULTIMO_EXERCICIO_LIBERADO  # a DFP seguinte da última é a do último liberado
    with pytest.raises(lacre.ExercicioLacrado):
        rp.leituras_do_exercicio(2024, pd.DataFrame(), tmp_path)


def test_nenhum_alerta_entra_na_contagem_e_nenhuma_republicacao_entra_na_simulacao(tmp_path: Path) -> None:
    """O item 5 não cruza alerta com republicação."""
    caminho = tmp_path / "sinais.csv"
    pd.DataFrame({"exercicio": [2021, 2021, 2009], "cd_cvm": ["1", "2", "3"], "dt_refer": "2021-12-31",
                  "amostra": "nao_financeira", "avaliada": [True, False, True], "em_alerta": [True, True, True],
                  "alerta_regra_boba": [False, False, False]}).to_csv(caminho, index=False)  # fmt: skip
    a = rp.le_avaliadas(caminho)
    assert list(a.columns) == ["exercicio", "cd_cvm", "dt_refer"] and list(a.cd_cvm) == ["1"]
    assert rp.estrutura(a, caminho).to_dict("list") == {"cd_cvm": ["1"], "motor": [True], "boba": [False]}
    with pytest.raises(ValueError, match="só a identificação"):
        rp.estrutura(a.assign(republicada=True), caminho)
    for f in (rp.compara, rp.empresa_anos, rp.contagem):
        assert "em_alerta" not in inspect.getsource(f) and "regra_boba" not in inspect.getsource(f)


COM_A_BASE = (rp.BASE / "empresa_ano.csv").exists() and rp.SINAIS.exists()


@pytest.mark.skipif(not COM_A_BASE, reason="a base e a saída empresa a empresa do estudo 1 ficam no privado")
def test_com_os_dados_do_estudo_1_a_contagem_de_2021_sai_igual_a_da_funcao_registrada(tmp_path: Path) -> None:
    """Uma lê a base guardada; a outra, as DFPs de 2021 e 2022 registradas na reprodução do estudo 1."""
    dados = reproducao_estudo_1.le(rp.RAIZ)
    cadeia = reproducao_estudo_1.cadeia_sem_nomes(rp.RAIZ)
    for e in dados["entradas"]:
        if e["arquivo"] in ("dfp_cia_aberta_2021.zip", "dfp_cia_aberta_2022.zip"):
            reproducao_estudo_1.copia_da_entrada(rp.RAIZ, e, cadeia, tmp_path / "brutos" / e["arquivo"])
    for e in dados["emenda"]["enet"]:
        destino = tmp_path / "enet" / Path(e["caminho"]).name
        reproducao_estudo_1.copia_do_branch(rp.RAIZ, e["caminho"], e["sha256"], destino)
    tabela, avaliadas = rp.le_empresa_ano(), rp.le_avaliadas()
    avaliadas = avaliadas[avaliadas.exercicio == 2021]
    ea = rp.empresa_anos(avaliadas, tabela)
    lista = avaliadas.merge(tabela[["exercicio", "cd_cvm", "dt_refer", "versao", "num_doc"]])
    lista = lista.assign(amostra="nao_financeira", avaliada=True, em_alerta=False, alerta_regra_boba=False, n_sinais=0,
                         mscore=float("nan"), alavancagem=float("nan"))  # fmt: skip
    registrada = secundaria.republicacoes(Fontes(tmp_path / "brutos", tmp_path / "enet"), lista)
    assert registrada.cd_cvm.tolist() == ea.cd_cvm.tolist()
    assert registrada.avaliada.tolist() == (ea.situacao == base.OK).tolist()
    for aqui, la in (("republicada", "estreita"), ("larga", "larga")):
        assert registrada[la].tolist() == ea[aqui].fillna(False).astype(bool).tolist()
    assert int(registrada.estreita.sum()) == R["contagem"]["por_exercicio"]["2021"]["republicacoes"]


# ---- a simulação do teste ----


def test_o_sorteio_e_o_do_bootstrap_registrado() -> None:
    rng = np.random.default_rng(1)
    companhia = np.repeat(np.arange(1, 41).astype(str), 3)
    alerta, y = rng.random(120) < 0.5, rng.random(120) < 0.3
    registrado = secundaria.bootstrap_por_companhia(
        companhia, {"dr": lambda i: secundaria.dr(alerta[i], y[i])}, reamostragens=200, semente=7)["dr"]  # fmt: skip
    grupo = companhia.astype(int) - 1
    pesos = rp.pesos_do_sorteio(np.random.default_rng(7), 40, 200)
    aqui = rp._drs(pesos, grupo, alerta, y[:, None].astype(float), 40)[:, 0]
    np.testing.assert_allclose(aqui, registrado)


def test_as_chances_tem_a_taxa_e_a_razao_pedidas() -> None:
    motor, boba = np.array([True, True, False, False]), np.array([True, False, True, False])
    p = rp.chances(motor, boba, 0.04, 2.0, 1.0)
    assert p.mean() == pytest.approx(0.04) and p[0] == pytest.approx(2 * p[2]) and p[0] == p[1]
    q = rp.chances(motor, boba, 0.04, 2.0, 3.0)
    assert q.mean() == pytest.approx(0.04) and q[0] == pytest.approx(3 * q[1])
    with pytest.raises(ValueError, match="100%"):
        rp.chances(motor, boba, 0.9, 5.0, 1.0)


def test_a_simulacao_acha_o_efeito_quando_ele_existe() -> None:
    e = pd.DataFrame({"cd_cvm": [str(i) for i in range(1, 401)], "motor": [i % 2 == 0 for i in range(400)],
                      "boba": [i % 10 == 0 for i in range(400)]})  # fmt: skip
    sem = rp.simula(e, 0.10, 1.0, 1.0, simulacoes=300, reamostragens=200)
    com = rp.simula(e, 0.10, 5.0, 1.0, simulacoes=300, reamostragens=200)
    assert sem["associacao_positiva"] < 0.12 and com["associacao_positiva"] > 0.95
    assert com["as_duas_juntas"] <= min(com["associacao_positiva"], com["separa_melhor_que_a_regra_boba"])
    assert com == rp.simula(e, 0.10, 5.0, 1.0, simulacoes=300, reamostragens=200)  # mesma semente, mesmo resultado


# ---- os números gravados ----


@pytest.mark.parametrize("janela", JANELAS)
def test_os_grupos_e_as_taxas_fecham(janela: str) -> None:
    j = R["contagem"][janela]
    assert sum(j["grupos"].values()) == j["republicacoes"] and tuple(j["grupos"]) == rp.GRUPOS
    t, n = j["taxas"], j["comparadas"]
    assert t["todas"] == pytest.approx(j["republicacoes"] / n) and t[rp.QUEDA] == pytest.approx(
        j["grupos"][rp.QUEDA] / n
    )
    assert t["sem_erro_de_escala"] == pytest.approx((j["republicacoes"] - j["grupos"][rp.ESCALA]) / n)
    anos = range(j["exercicios"][0], j["exercicios"][1] + 1)
    por = [R["contagem"]["por_exercicio"][str(a)] for a in anos]
    assert sum(x["comparadas"] for x in por) == n and sum(x["republicacoes"] for x in por) == j["republicacoes"]


def test_a_referencia_da_revisao_externa_e_as_diferencas() -> None:
    """O total bate; os três grupos, não: a referência aceitava uma folga no "mil vezes" (relatado a Roberto)."""
    c, ref = R["contagem"]["de_2010_a_2022"], R["referencia_da_revisao_externa"]
    assert ref == rp.REFERENCIA
    assert (c["comparadas"], c["republicacoes"]) == (ref["comparadas"], ref["republicacoes"])
    assert c["grupos"] == {rp.ESCALA: 35, rp.QUEDA: 169, rp.SO_AUMENTO: 71}
    com_folga = R["contagem"]["outras_leituras_do_erro_de_escala"]["patrimonio_e_lucro_com_folga_de_0,5%"]
    assert com_folga == {g: ref[g] for g in rp.GRUPOS}
    for grupos in R["contagem"]["outras_leituras_do_erro_de_escala"].values():
        assert sum(grupos.values()) == c["republicacoes"]


def test_o_poder_parte_do_que_o_pre_registro_escreveu() -> None:
    p, escrito = R["poder"], json.loads(rp.ESTUDO_2_NUMEROS.read_text(encoding="utf-8"))["derivados"]
    assert p["escrito_no_pre_registro"]["taxa"] == escrito["taxas_2013_2022"]["pl_ou_lucro"] == 0.047
    assert p["escrito_no_pre_registro"]["por_razao"] == escrito["poder_secundario"]["pl_ou_lucro"]["por_razao"]
    taxas = R["contagem"]["de_2013_a_2022"]["taxas"]
    for nome, conta in p["mesma_conta_com_a_taxa_refeita"].items():
        assert conta == json.loads(json.dumps(estudo2_numeros.poder_secundario(taxas[nome])))
    s = p["simulacao"]
    assert (s["semente"], s["simulacoes"], s["reamostragens"]) == (rp.SEMENTE, rp.SIMULACOES, rp.REAMOSTRAGENS)
    assert [(r["taxa"], r["razao"], r["regra_boba"]) for r in s["resultados"]] == [
        (nome, razao, boba) for nome, _, razao, boba, _ in rp.cenarios(taxas)
    ]
    for r in s["resultados"]:
        assert r["as_duas_juntas"] <= min(r["associacao_positiva"], r["separa_melhor_que_a_regra_boba"])


def test_so_agregados_no_json() -> None:
    """Nenhuma companhia, nenhum código e nenhuma contagem de 1 a 4."""
    texto = json.dumps(R["contagem"], ensure_ascii=False)
    assert "cd_cvm" not in texto and "companhia_" not in texto

    def contagens(x: object) -> list[int]:
        if isinstance(x, dict):
            return [n for v in x.values() for n in contagens(v)]
        return [x] if isinstance(x, int) and not isinstance(x, bool) else []

    assert not [n for n in contagens(R["contagem"]) if 0 < n < 5]
    assert R["entradas"] == rp.entradas_guardadas()
