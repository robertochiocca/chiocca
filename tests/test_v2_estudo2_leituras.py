"""As três leituras só descritivas do estudo 2 (emenda 7, itens 4 e 5; decisão de Roberto de 25/12/2026): o script
próprio, testado só com dados fictícios e registrado pelo SHA-256. Ele não rodou: o teste da seção 7.2 é de 2027."""

from __future__ import annotations

import json
import subprocess
from collections.abc import Callable
from datetime import date
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np
import pandas as pd
import pytest

from chiocca import base
from chiocca.base import RAIZ
from chiocca.cvm import Fontes
from chiocca.laboratorio.brasil import br_exp_002
from chiocca.laboratorio.eua import poder_alerta
from chiocca.sinais_amostra import AMOSTRA_FIN, AMOSTRA_NF
from chiocca.v2 import estudo2_leituras as le
from chiocca.v2 import republicacoes
from chiocca.v2.estudo2 import secundaria
from chiocca.v2.motor_v2 import avaliacao
from tests import fixtures_cvm as fx

REAMOSTRAGENS = 200
SEM_VALOR = float("nan")

# cd -> (patrimônio, lucro) na DFP de 2020 e no comparativo da DFP de 2021, em mil reais; ativo total de 1.000
MUNDO = {
    "21": ((400, 50), (400_000, 50_000)),  # as duas mudam mil vezes, para mais
    "22": ((400_000, 50_000), (400, 50)),  # mil vezes para menos: diminui, mas é erro de escala
    "23": ((400, 50), (400_000, 30)),  # só o patrimônio muda mil vezes, e o lucro cai
    "24": ((400, 50), (380, 50)),  # o patrimônio cai
    "25": ((400, 50), (430, 30)),  # o patrimônio sobe e o lucro cai
    "26": ((400, 50), (430, 50)),  # só aumento
    "27": ((400, 0), (400_000, 0)),  # o lucro é zero nas duas versões: conta só o patrimônio
    "28": ((400, 50), (395, 50)),  # abaixo de 1% do ativo: não é republicação relevante
    "29": ((400, 50), (399_800, 50_000)),  # quase mil vezes: a conta é a exata, sem folga
}
GRUPO = {"21": le.ESCALA, "22": le.ESCALA, "23": le.QUEDA, "24": le.QUEDA, "25": le.QUEDA, "26": le.SO_AUMENTO,
         "27": le.ESCALA, "28": None, "29": le.SO_AUMENTO}  # fmt: skip


@pytest.fixture(scope="module")
def fontes(tmp_path_factory: pytest.TempPathFactory) -> Fontes:
    pasta = tmp_path_factory.mktemp("cvm")
    for ano, ordem, qual in ((2020, "ÚLTIMO", 0), (2021, "PENÚLTIMO", 1)):
        dt = f"{ano}-12-31"
        indice = [fx.doc(cd, dt, 1, f"{ano + 1}-03-10", int(cd) * 100 + ano - 2019) for cd in MUNDO]
        linhas: dict[str, list[dict[str, object]]] = {"BPA_con": [], "BPP_con": [], "DRE_con": []}
        for cd, valores in MUNDO.items():
            pl, ll = valores[qual]
            linhas["BPA_con"].append(fx.linha(cd, dt, 1, ordem, "1", "Ativo Total", 1000))
            linhas["BPP_con"].append(fx.linha(cd, dt, 1, ordem, "2.03", "Patrimônio Líquido Consolidado", pl))
            linhas["DRE_con"].append(fx.linha(cd, dt, 1, ordem, "3.11", "Lucro/Prejuízo Consolidado do Período", ll))
        fx.escreve_dfp(pasta, ano, indice, linhas)
    return Fontes(pasta, pasta / "enet")


def _listas() -> tuple[pd.DataFrame, pd.DataFrame]:
    """As duas listas do mundo de DFPs fictícias: o v1 em alerta nas ímpares e o v2 nas múltiplas de três."""
    cds = list(MUNDO)
    comum = {"exercicio": 2020, "cd_cvm": cds, "dt_refer": "2020-12-31", "amostra": AMOSTRA_NF, "avaliada": True}
    v1 = pd.DataFrame(comum | {"em_alerta": [int(c) % 2 == 1 for c in cds], "n_sinais": 1, "mscore": 0.0,
                               "alerta_regra_boba": [c == "24" for c in cds], "alavancagem": np.arange(len(cds)) / 10,
                               "versao": 1, "num_doc": [str(int(c) * 100 + 1) for c in cds]})  # fmt: skip
    v2 = pd.DataFrame(comum | {"em_alerta": [int(c) % 3 == 0 for c in cds], "escore": 0.5})
    tipos = {"avaliada": "boolean", "em_alerta": "boolean"}
    return v1.astype(tipos), v2.astype(tipos)


def _sintetico() -> pd.DataFrame:
    """Republicações sintéticas com o grupo e o alerta dos dois motores: 90 companhias em dois exercícios, mais uma
    financeira e uma sem a DFP seguinte."""
    rng = np.random.default_rng(7)
    linhas = []
    for c in range(1, 91):
        for ano in (2024, 2025):
            grupo = rng.choice([None, le.ESCALA, le.QUEDA, le.SO_AUMENTO], p=[0.7, 0.08, 0.14, 0.08])
            linhas.append({"exercicio": ano, "cd_cvm": str(c), "amostra": AMOSTRA_NF, "avaliada": True,
                           "em_alerta": bool(rng.random() < 0.5), "em_alerta_v2": bool(rng.random() < 0.2),
                           "alerta_regra_boba": bool(rng.random() < 0.1), "estreita": grupo is not None,
                           "grupo": grupo, "alavancagem": SEM_VALOR if c % 11 == 0 else round(float(rng.random()), 1),
                           "n_sinais": 1, "mscore": 0.0, "larga": grupo is not None,
                           "situacao_seguinte": "ok"})  # fmt: skip
    fora = linhas[0] | {"estreita": True, "grupo": le.QUEDA, "em_alerta": True}
    linhas += [fora | {"cd_cvm": "900", "amostra": AMOSTRA_FIN}, fora | {"cd_cvm": "901", "avaliada": False}]
    return pd.DataFrame(linhas)


def test_os_grupos_sao_os_da_contagem_publicada(fontes: Fontes) -> None:
    for cd in MUNDO:
        lt, seg = base.como_era(fontes, cd, 2020), base.como_era(fontes, cd, 2021)
        assert le.grupo(lt, seg) == republicacoes.compara(lt, seg)["grupo"] == GRUPO[cd], cd
    assert (le.ESCALA, le.QUEDA, le.SO_AUMENTO) == republicacoes.GRUPOS and le.MIL == republicacoes.MIL


def test_o_grupo_entra_nas_republicacoes_do_teste(fontes: Fontes) -> None:
    lista_1, _ = _listas()
    rep = le.com_os_grupos(fontes, avaliacao.com_dt_refer(secundaria.republicacoes(fontes, lista_1), lista_1))
    assert {c: None if pd.isna(g) else g for c, g in zip(rep.cd_cvm, rep.grupo)} == GRUPO
    assert (rep.grupo.notna() == rep.estreita).all()  # as relevantes são as do código congelado
    with pytest.raises(ValueError, match="sem grupo"):  # uma relevante que a comparação não acha: a base é outra
        le.com_os_grupos(fontes, rep.assign(estreita=True))


def test_a_dr_nos_decis_e_a_do_br_exp_002() -> None:
    rng = np.random.default_rng(11)
    for n in (40, 400):
        ex, alav = rng.choice([2024, 2025], n), np.round(rng.random(n), 1)  # com empates
        alav[rng.random(n) < 0.1] = np.nan
        alerta, y = rng.random(n) < 0.4, rng.random(n) < 0.2
        dec = le.decis(ex, alav)
        assert (dec == poder_alerta.decis(ex, alav)).all() and set(dec.tolist()) == set(range(-1, 10))
        assert le.dr_nos_decis(dec, alerta, y) == br_exp_002.dr_nos_estratos(dec, 10, alerta, y)
    assert np.isnan(le.dr_nos_decis(np.zeros(3, dtype=np.int64), np.ones(3, bool), np.ones(3, bool))[0])
    assert (
        br_exp_002.PRINCIPAL[2] == br_exp_002.DECIS
    )  # a conta principal da ficha: dez decis, com os exercícios juntos


def _limite(cds: np.ndarray, conta: Callable[[np.ndarray], float]) -> float | None:
    """O limite inferior pelo bootstrap congelado do estudo 2, uma conta de cada vez."""
    return secundaria.limite_inferior(secundaria.bootstrap_por_companhia(cds, {"x": conta}, REAMOSTRAGENS)["x"])


def _dr(a: np.ndarray, d: np.ndarray) -> Callable[[np.ndarray], float]:
    return lambda i: secundaria.dr(a[i], d[i])


def _dr_nos_decis(
    ex: np.ndarray, alav: np.ndarray, a: np.ndarray, y: np.ndarray
) -> Callable[[np.ndarray], tuple[float, int]]:
    """A conta do BR-EXP-002, com os decis refeitos nas linhas pedidas."""
    return lambda i: br_exp_002.dr_nos_estratos(poder_alerta.decis(ex[i], alav[i]), 10, a[i], y[i])


def _primeiro(conta: Callable[[np.ndarray], tuple[float, int]]) -> Callable[[np.ndarray], float]:
    return lambda i: conta(i)[0]


def test_as_tres_leituras_calculadas_a_parte() -> None:
    rep = _sintetico()
    r = le.medidas(rep, REAMOSTRAGENS)
    nf = rep[(rep.amostra == AMOSTRA_NF) & rep.avaliada].reset_index(drop=True)
    assert (r["empresa_anos"], r["companhias"]) == (180, 90)
    assert (r["reamostragens"], r["semente"]) == (REAMOSTRAGENS, secundaria.SEMENTE)
    assert set(r["leituras"]) == {"sem_erro_de_escala", "so_as_quedas", "dentro_dos_decis"}
    alertas = {"v1": nf.em_alerta, "v2": nf.em_alerta_v2, "regra_boba": nf.alerta_regra_boba}
    desfechos = {"sem_erro_de_escala": nf.grupo.isin([le.QUEDA, le.SO_AUMENTO]), "so_as_quedas": nf.grupo == le.QUEDA}
    cds = nf.cd_cvm.to_numpy(str)
    for leitura, y in desfechos.items():
        assert set(r["leituras"][leitura]) == set(alertas)  # a regra boba ao lado
        for braco, alerta in alertas.items():
            a, d = alerta.to_numpy(bool), y.to_numpy(bool)
            feito = r["leituras"][leitura][braco]
            assert {k: v for k, v in feito.items() if k != "dr_limite_inferior_95"} == secundaria.taxas(a, d)
            assert feito["dr_limite_inferior_95"] == _limite(cds, _dr(a, d))
    decis = r["leituras"]["dentro_dos_decis"]
    assert set(decis) == {"empresa_anos_com_decil", "v1", "v2"}  # sem a regra boba, que é o próprio decil
    assert decis["empresa_anos_com_decil"] == int(nf.alavancagem.notna().sum()) == 164
    ex, alav, y = nf.exercicio.to_numpy(), nf.alavancagem.to_numpy(float), nf.estreita.to_numpy(bool)
    for braco in ("v1", "v2"):
        conta = _dr_nos_decis(ex, alav, alertas[braco].to_numpy(bool), y)
        assert (decis[braco]["dr"], decis[braco]["decis_sem_comparacao"]) == conta(np.arange(len(nf)))
        assert decis[braco]["dr_limite_inferior_95"] == _limite(cds, _primeiro(conta))


def test_so_descricao_sem_criterio_de_resultado() -> None:
    """Emenda 7, item 4: sem critério de resultado e sem a expressão "associação positiva"."""
    texto = json.dumps(le.medidas(_sintetico(), 20), ensure_ascii=False)
    for proibido in ("resultado", "associação", "vencedor", "separa melhor"):
        assert proibido not in texto, proibido


def _registrados(rep: pd.DataFrame, reamostragens: int = REAMOSTRAGENS) -> tuple[dict[str, Any], dict[str, Any]]:
    nf = rep[(rep.amostra == AMOSTRA_NF) & rep.avaliada]
    v2 = nf.assign(escore_v2=0.5)
    return secundaria.avaliar(rep, reamostragens), {"total": avaliacao.medidas(v2, reamostragens)}


def test_o_teste_principal_refeito_tem_de_ser_o_registrado() -> None:
    rep = _sintetico()
    v1, v2 = _registrados(rep)
    principal = le.medidas(rep, REAMOSTRAGENS)["principal_refeito"]
    assert le.confere_o_principal(principal, v1, v2) is True
    assert principal["v1"]["dr_limite_inferior_95"] == v1["motor"]["dr_limite_inferior_95"]
    outro = json.loads(json.dumps(v1))
    outro["motor"]["dr_limite_inferior_95"] += 1e-6  # o sorteio de outra versão do NumPy: fica anotado
    assert le.confere_o_principal(principal, outro, v2) is False
    outro["motor"]["em_alerta"]["republicacoes"] += 1  # outra base: para
    with pytest.raises(SystemExit, match="não são as registradas"):
        le.confere_o_principal(principal, outro, v2)


def _git(raiz: Path, *args: str) -> None:
    subprocess.run(["git", "-c", "user.name=teste", "-c", "user.email=teste@example.invalid", *args], cwd=raiz,
                   check=True, capture_output=True)  # fmt: skip


def test_so_roda_com_o_resultado_gravado_num_commit(tmp_path: Path) -> None:
    _git(tmp_path, "init", "-q")
    arquivo = tmp_path / "docs" / "resultado.json"
    arquivo.parent.mkdir()
    for conteudo in (None, "{}"):  # não existe; existe, mas fora de qualquer commit
        if conteudo is not None:
            arquivo.write_text(conteudo, encoding="utf-8")
        with pytest.raises(SystemExit, match="gravado num commit"):
            le.commit_do_resultado(arquivo, tmp_path)
    _git(tmp_path, "add", "docs/resultado.json")
    with pytest.raises(SystemExit, match="gravado num commit"):
        le.commit_do_resultado(arquivo, tmp_path)
    _git(tmp_path, "commit", "-q", "-m", "resultado")
    assert len(le.commit_do_resultado(arquivo, tmp_path)) == 40
    arquivo.write_text('{"mudou": 1}', encoding="utf-8")
    with pytest.raises(SystemExit, match="gravado num commit"):
        le.commit_do_resultado(arquivo, tmp_path)


def _no_python(monkeypatch: pytest.MonkeyPatch, *versao: int) -> None:
    """O script como se rodasse nessa versão do Python: a suíte também roda no 3.12, e o estudo só aceita o 3.13."""
    monkeypatch.setattr(le, "sys", SimpleNamespace(version_info=versao))


def test_nao_roda_antes_de_2027_nem_em_outro_python_nem_sem_o_resultado(monkeypatch: pytest.MonkeyPatch) -> None:
    assert le.hoje() == date.today() and not le.SAIDA.exists()
    monkeypatch.setattr(le, "hoje", lambda: date(2027, 5, 30))
    with pytest.raises(SystemExit, match="2027-05-31"):
        le.main([])
    monkeypatch.setattr(le, "hoje", lambda: date(2027, 5, 31))
    _no_python(monkeypatch, 3, 12)
    with pytest.raises(SystemExit, match="Python 3.13"):
        le.main([])
    _no_python(monkeypatch, 3, 13)
    assert not secundaria.SAIDA.exists()  # a avaliação secundária ainda não rodou
    with pytest.raises(SystemExit, match="gravado num commit"):
        le.main([])


def test_a_execucao_inteira_com_dados_ficticios(
    fontes: Fontes, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Do começo ao fim: as listas conferidas pelo SHA-256 dos resultados, as DFPs fictícias e a saída gravada."""
    monkeypatch.setattr(secundaria, "REAMOSTRAGENS", REAMOSTRAGENS)
    lista_1, lista_2 = _listas()
    rep = avaliacao.com_o_v2(avaliacao.com_dt_refer(secundaria.republicacoes(fontes, lista_1), lista_1), lista_2)
    v1, v2 = _registrados(rep)
    arquivos = {}
    for nome in ("v1", "v2"):
        arquivos[nome] = tmp_path / f"lista_{nome}.csv"
        arquivos[nome].write_bytes(f"lista fictícia do {nome}\n".encode())
    sha = {n: le.sha256(a) for n, a in arquivos.items()}
    resultados = {"v1": v1 | {"lista_sha256": sha["v1"]},
                  "v2": v2 | {"lista_v1_sha256": sha["v1"], "lista_v2_sha256": sha["v2"]}}  # fmt: skip
    for nome, r in resultados.items():
        (tmp_path / f"{nome}.json").write_text(json.dumps(r), encoding="utf-8")
    monkeypatch.setattr(le, "hoje", lambda: date(2027, 6, 1))
    _no_python(monkeypatch, 3, 13)
    monkeypatch.setattr(le, "RESULTADOS", {n: tmp_path / f"{n}.json" for n in ("v1", "v2")})
    monkeypatch.setattr(le, "commit_do_resultado", lambda arquivo: "a" * 40)
    monkeypatch.setattr(le.lista_v1, "ler", lambda conteudo: lista_1)
    monkeypatch.setattr(le.lista_v2, "ler", lambda conteudo: lista_2)
    monkeypatch.setattr(le, "Fontes", lambda *args: fontes)
    saida = tmp_path / "leituras.json"
    argumentos = ["--lista-v1", str(arquivos["v1"]), "--lista-v2", str(arquivos["v2"]), "--saida", str(saida)]
    assert le.main(argumentos) == 0
    r = json.loads(saida.read_text(encoding="utf-8"))
    assert r["commits_dos_resultados"] == {"v1": "a" * 40, "v2": "a" * 40}
    assert r["limites_do_principal_iguais_aos_registrados"] is True
    assert r["leituras"]["so_as_quedas"]["v1"]["em_alerta"]["republicacoes"] == 2  # a 23 e a 25
    assert r["leituras"]["sem_erro_de_escala"]["v1"]["em_alerta"]["republicacoes"] == 3  # e a 29
    assert {k: r[k] for k in ("lista_v1_sha256", "lista_v2_sha256")} == {
        "lista_v1_sha256": sha["v1"], "lista_v2_sha256": sha["v2"]}  # fmt: skip
    arquivos["v2"].write_bytes(b"outra lista\n")
    with pytest.raises(SystemExit, match="SHA-256"):
        le.main(argumentos)


def test_o_script_esta_registrado_e_o_que_ele_importa_ja_estava_congelado() -> None:
    gravado = json.loads(le.REGISTRO.read_text(encoding="utf-8"))
    assert gravado == le.registro_do_script() | {"python": "3.13"}  # a suíte também roda no 3.12
    assert gravado["congelado_em"] == "2026-12-25" and date.fromisoformat(gravado["congelado_em"]) < date(2027, 5, 31)
    congelados: dict[str, str] = {}
    for nome in ("estudo_2_codigo_congelado.json", "motor_v2_codigo_congelado.json"):
        for conjunto in json.loads((RAIZ / "docs" / nome).read_text(encoding="utf-8"))["conjuntos"].values():
            congelados |= conjunto
    (conjunto,) = gravado["conjuntos"].values()
    script = "chiocca/v2/estudo2_leituras.py"
    assert script in conjunto and script not in congelados
    assert {c: h for c, h in conjunto.items() if c != script}.items() <= congelados.items()
