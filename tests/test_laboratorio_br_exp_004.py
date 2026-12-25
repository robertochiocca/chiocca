"""O BR-EXP-004 (ficha docs/laboratorio/brasil/BR-EXP-004-v1.json, desenho aprovado por Roberto em 25/12/2026): as duas
injeções à mão, quem as recebe, os controles negativos, a contagem com a máscara, a leitura da hipótese em todas as
marcas e o experimento inteiro, com os alertas conferidos contra os das funções congeladas do v1 rodadas numa base em
que a injeção foi escrita nas linhas da DFP, sem passar pelo módulo; e as conferências falhando de propósito, quando
nada é medido. Só dados sintéticos: nada da base real é lido."""

from __future__ import annotations

import copy
import json
import math
import re
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest

from chiocca import metricas, sinais_amostra, variaveis
from chiocca.laboratorio import ficha_br, reserva_br, saida
from chiocca.laboratorio.brasil import br_exp_001 as e1
from chiocca.laboratorio.brasil import br_exp_004 as x
from chiocca.laboratorio.brasil import br_exp_004_textos as textos
from tests.test_laboratorio_br_exp_001 import ANOS, _anterior, _balanco, _contas, _monta_base
from tests.test_v2_docs import numeros

TAXA = 10.0  # um CDI inventado, em % ao ano

# ---- as duas injeções à mão ----


def _mudou(antes: dict[str, float | None], depois: dict[str, float | None]) -> dict[str, float | None]:
    return {k: v for k, v in depois.items() if v != antes[k]}


def test_a_divida_escondida_a_mao_fecha_o_balanco() -> None:
    t = _contas()  # empréstimos de 60 no curto e 150 no longo prazo
    antes = copy.deepcopy(t)
    novos = {d: x.esconde(t, 0.4, d) for d in x.DESTINOS}
    linhas = {"emprestimos_cp": 36.0, "emprestimos_lp": 90.0}
    esperado = {
        x.NAO_CIRCULANTE: linhas | {"passivo_circulante": 276.0, "passivo_nao_circulante": 224.0},
        x.CIRCULANTE: linhas | {"passivo_circulante": 360.0, "passivo_nao_circulante": 140.0},
        x.FORNECEDORES: linhas | {"passivo_circulante": 360.0, "passivo_nao_circulante": 140.0, "fornecedores": 204.0},
    }
    for destino, novo in novos.items():
        assert _mudou(t, novo) == pytest.approx(esperado[destino]), destino
        assert _balanco(novo) == pytest.approx(0.0)
        assert novo["despesas_financeiras"] == t["despesas_financeiras"]
    assert t == antes  # a leitura original não muda
    assert x.esconde(t, 0.0, x.FORNECEDORES) == t


def test_o_atraso_a_mao_fecha_o_balanco_e_sobe_o_caixa_operacional() -> None:
    t = _contas()  # custo de 600: 36,5 dias são 60
    novo = x.atrasa(t, 36.5)
    assert _mudou(t, novo) == pytest.approx({"fornecedores": 180.0, "passivo_circulante": 360.0, "ativo_total": 1060.0,
                                             "caixa_equivalentes": 110.0, "ativo_circulante": 460.0,
                                             "caixa_operacional": 170.0})  # fmt: skip
    assert _balanco(novo) == pytest.approx(0.0) and x.atrasa(t, 0) == t


def test_conta_ausente_continua_ausente_e_sem_as_linhas_nada_e_injetado() -> None:
    sem = _contas(caixa_equivalentes=None, passivo_nao_circulante=None)
    assert x.atrasa(sem, 10)["caixa_equivalentes"] is None
    assert x.esconde(sem, 0.4, x.CIRCULANTE)["passivo_nao_circulante"] is None
    with pytest.raises(ValueError, match="duas linhas de empréstimos"):
        x.esconde(_contas(emprestimos_lp=None), 0.4, x.CIRCULANTE)
    with pytest.raises(ValueError, match="três destinos"):
        x.esconde(_contas(), 0.4, "patrimonio_liquido")
    with pytest.raises(ValueError, match="custo"):
        x.atrasa(_contas(custo_vendas=None), 10)


@pytest.mark.parametrize("parte", x.PARTES)
@pytest.mark.parametrize("destino", x.DESTINOS)
def test_o_juro_implicito_e_a_despesa_sobre_a_divida_que_sobrou(parte: float, destino: str) -> None:
    t, t1 = _contas(), _anterior()  # dívida de 210 em t e de 205 em t−1; despesa de 30
    um = e1.valores(x.esconde(t, parte, destino), t1, TAXA)["juro"]
    dois = e1.valores(x.esconde(t, parte, destino), x.esconde(t1, parte, destino), TAXA)["juro"]
    limpo = e1.valores(t, t1, TAXA)["juro"]
    juro = {n: 100 * 30 / ((210 * (1 - p_t) + 205 * (1 - p_t1)) / 2) for n, p_t, p_t1 in
            (("limpo", 0, 0), ("um", parte, 0), ("dois", parte, parte))}  # fmt: skip
    # o sinal pode vir em nível ou como excesso sobre o CDI: a diferença entre as injeções é a mesma
    escala = (dois - limpo) / (juro["dois"] - juro["limpo"])
    assert um - limpo == pytest.approx(escala * (juro["um"] - juro["limpo"]))
    assert escala == pytest.approx(1.0) or escala == pytest.approx(0.01)


@pytest.mark.parametrize("destino", x.DESTINOS)
def test_de_qual_linha_a_parte_sai_nao_muda_nenhum_sinal(destino: str) -> None:
    """A ficha diz que só a soma e o destino contam: 42 da dívida de 210, tirados só do curto prazo, só do longo ou das
    duas linhas, dão os mesmos sinais."""
    t, t1 = _contas(), _anterior()

    def de_uma_linha(cp: float, lp: float) -> dict[str, float | None]:
        d = dict(t)
        muda = {"emprestimos_cp": -cp, "emprestimos_lp": -lp}
        ao_circulante = -cp if destino == x.NAO_CIRCULANTE else lp
        muda |= {"passivo_circulante": ao_circulante, "passivo_nao_circulante": -ao_circulante}
        if destino == x.FORNECEDORES:
            muda["fornecedores"] = cp + lp
        for k, delta in muda.items():
            d[k] = (d[k] or 0.0) + delta
        return d

    das_duas = e1.valores(x.esconde(t, 0.2, destino), t1, TAXA)
    for cp, lp in ((42.0, 0.0), (0.0, 42.0)):
        assert e1.valores(de_uma_linha(cp, lp), t1, TAXA) == pytest.approx(das_duas), (cp, lp)
    limpo = e1.valores(t, t1, TAXA)
    assert (das_duas["mscore"] != pytest.approx(limpo["mscore"])) == (destino == x.NAO_CIRCULANTE)
    assert (das_duas["dpo"] != pytest.approx(limpo["dpo"])) == (destino == x.FORNECEDORES)


# ---- quem recebe as injeções ----


def _ea(t: dict[str, float | None], t1: dict[str, float | None]) -> e1.EmpresaAno:
    return e1.EmpresaAno(t, t1, TAXA)


@pytest.mark.parametrize(
    ("t", "t1", "divida", "atraso"),
    [
        ({}, {}, "", ""),
        ({"emprestimos_cp": None}, {}, "emprestimos_ausentes", ""),
        ({}, {"emprestimos_lp": None}, "emprestimos_ausentes", ""),
        ({"emprestimos_cp": -1.0}, {}, "emprestimos_negativos", ""),
        ({"emprestimos_cp": 0.0, "emprestimos_lp": 0.0}, {}, "sem_divida_em_t", ""),
        ({}, {"emprestimos_cp": 0.0, "emprestimos_lp": 0.0}, "sem_divida_em_t1", ""),
        ({"emprestimos_cp": 0.0}, {}, "", ""),  # dívida só no longo prazo
        ({"passivo_circulante": 40.0}, {}, "saldo_ficaria_negativo", ""),  # 80% dos 60 do curto prazo saem dele
        ({}, {"passivo_nao_circulante": 100.0}, "saldo_ficaria_negativo", ""),
        ({"fornecedores": None}, {}, "", "fornecedores_ou_custo_ausentes"),
        ({"custo_vendas": None}, {}, "", "fornecedores_ou_custo_ausentes"),
        ({"custo_vendas": 0.0}, {}, "", "custo_zero"),
        ({"fornecedores": -1.0}, {}, "", "fornecedores_negativos"),
    ],
)
def test_quem_recebe_cada_injecao(t: dict[str, Any], t1: dict[str, Any], divida: str, atraso: str) -> None:
    e = _ea(_contas(**t), _anterior() | t1)
    assert (x.motivo(x.DIVIDA, e), x.motivo(x.ATRASO, e)) == (divida, atraso)
    assert {divida, atraso} <= {"", *x.MOTIVOS[x.DIVIDA], *x.MOTIVOS[x.ATRASO]}


def test_as_35_injecoes_da_ficha() -> None:
    assert len(x.VARIANTES) == len(set(x.VARIANTES)) == 3 * 2 * 5 + 5
    assert {v.tamanho for v in x.VARIANTES if v.mecanica == x.DIVIDA} == {0.10, 0.20, 0.40, 0.60, 0.80}
    assert [v.tamanho for v in x.VARIANTES if v.mecanica == x.ATRASO] == [5, 10, 20, 30, 60]


# ---- os controles negativos ----


@pytest.mark.parametrize("v", x.VARIANTES, ids=lambda v: "-".join(str(y) for y in v))
def test_os_controles_passam_nas_injecoes_e_acusam_qualquer_diferenca(v: x.Variante) -> None:
    eas = [_ea(_contas(), _anterior()), _ea(_contas(custo_vendas=-601.7, emprestimos_lp=151.3), _anterior())]
    limpos = x._series(e1.valores(e.t, e.t1, e.taxa_cdi) for e in eas)
    novos = x.sem_arredondamento(v, x.injetadas(eas, v), limpos)
    assert x.confere_controles(v, novos, limpos) == []
    for k in (*x.IGUAIS[v.destino], *x.ARREDONDAM.get(v.destino, ())):
        torto = dict(novos) | {k: novos[k] + np.array([0.0, 1e-6])}
        assert x.confere_controles(v, x.sem_arredondamento(v, torto, limpos), limpos) == [f"{k} muda em {v}"]
    if v.mecanica == x.ATRASO:
        torto = dict(novos) | {"dpo": novos["dpo"] + 1e-3}
        assert x.confere_controles(v, torto, limpos) == [f"o salto do DPO não sobe os dias injetados em {v}"]


def test_so_o_arredondamento_volta_ao_valor_sem_injecao() -> None:
    v = x.Variante(x.DIVIDA, x.CIRCULANTE, 1, 0.4)
    limpos = {"LVGI": np.array([1.0, 1.0, math.nan]), "mscore": np.array([-2.0, -2.0, math.nan]), "juro": np.ones(3)}
    novos = {"LVGI": np.array([1.0 + 1e-12, 1.001, math.nan]), "mscore": np.array([-2.0, -2.1, math.nan]),
             "juro": np.full(3, 1.0 + 1e-12)}  # fmt: skip
    out = x.sem_arredondamento(v, novos, limpos)
    assert out["LVGI"][0] == 1.0 and out["LVGI"][1] == 1.001 and out["mscore"][1] == -2.1
    assert math.isnan(out["LVGI"][2]) and (out["juro"] == novos["juro"]).all()  # o juro muda: não é ajustado


# ---- a contagem e a leitura ----


def test_mede_a_mao_com_a_mascara() -> None:
    cd = np.array([f"{i // 2}" for i in range(40)])  # 20 companhias, 2 empresa-anos cada
    antes = np.zeros(40, dtype=bool)
    antes[:10] = True  # 30 não disparavam
    depois = np.zeros(40, dtype=bool)
    depois[2:10] = True  # 2 deixam
    depois[10:22] = True  # 12 passam
    m = x.mede(antes, depois, cd, 500, 1)
    assert (m["empresa_anos"], m["companhias"], m["nao_disparavam"], m["passam_a_disparar"]) == (40, 20, 30, 12)
    assert m["fracao"] == 12 / 30 and m["deixam_de_disparar"] == e1.MENOS_DE_5
    assert m["intervalo_95"][0] < 0.4 < m["intervalo_95"][1]
    depois[13:22] = False  # 3 passam: nem a contagem nem a fração saem
    m = x.mede(antes, depois, cd, 500, 1)
    assert (m["passam_a_disparar"], m["fracao"], m["intervalo_95"]) == (e1.MENOS_DE_5, None, None)
    m = x.mede(antes, antes, cd, 500, 1)  # nenhuma passa: o zero sai como zero
    assert (m["passam_a_disparar"], m["fracao"], m["intervalo_95"], m["deixam_de_disparar"]) == (0, 0.0, None, 0)
    m = x.mede(~np.zeros(40, dtype=bool), ~np.zeros(40, dtype=bool), cd, 500, 1)
    assert (m["nao_disparavam"], m["fracao"]) == (0, None)


def _celulas(fracoes: dict[tuple[int, float], float | None]) -> list[dict[str, Any]]:
    certas = [{"destino": x.NAO_CIRCULANTE, "anos": a, "tamanho": p, "sinal": "juro", "fracao": f}
              for (a, p), f in fracoes.items()]  # fmt: skip
    outras = [{"destino": x.CIRCULANTE, "anos": 1, "tamanho": 0.1, "sinal": "juro", "fracao": 1.0},
              {"destino": x.NAO_CIRCULANTE, "anos": 1, "tamanho": 0.1, "sinal": "v1", "fracao": 1.0}]  # fmt: skip
    return [*outras, *certas]


def test_menor_parte_de_cada_marca() -> None:
    celulas = _celulas({(1, 0.1): None, (1, 0.2): 0.08, (1, 0.4): 0.25, (1, 0.6): 0.4, (1, 0.8): 0.49, (2, 0.1): 0.5})
    assert [x.menor_tamanho(celulas, 1, m) for m in x.MARCAS] == [0.4, 0.4, None]
    assert [x.menor_tamanho(celulas, 2, m) for m in x.MARCAS] == [0.1, 0.1, 0.1]


@pytest.mark.parametrize(
    ("partes", "esperada"),
    [
        ([0.4, 0.6, None, 0.4, 0.4, 0.8], "se_sustenta"),
        ([0.1, 0.2, 0.2, 0.1, 0.1, 0.2], "nao_se_sustenta"),
        ([0.2, 0.4, None, 0.1, 0.2, 0.4], "depende_da_marca"),
        ([None] * 6, "se_sustenta"),
    ],
)
def test_a_leitura_da_hipotese(partes: list[float | None], esperada: str) -> None:
    assert x.leitura([{"menor_parte": p} for p in partes]) == esperada
    assert esperada in textos.LEITURAS["pt"] and set(textos.LEITURAS["pt"]) == set(textos.LEITURAS["en"])


# ---- o experimento inteiro ----


@pytest.fixture(scope="module")
def sintetico(tmp_path_factory: pytest.TempPathFactory) -> dict[str, Any]:
    base = tmp_path_factory.mktemp("base_004")
    _monta_base(base)
    meta = reserva_br.le_empresa_ano(base)
    congelado, limiares = sinais_amostra.alertas(sinais_amostra.calcula(meta, base, ANOS))
    registrado = metricas.taxa_por_ano(congelado, sinais_amostra.AMOSTRA_NF, "em_alerta", "avaliada")
    congelado.to_csv(base / "sinais_empresa_ano.csv", index=False)
    estudo_1 = reserva_br.le_sinais_do_estudo_1(base / "sinais_empresa_ano.csv")
    lidas: list[int] = []

    def ler(ano: int, nf: pd.DataFrame) -> pd.DataFrame:
        lidas.append(ano)
        return reserva_br.le_contas(ano, nf, base)

    problemas, res, inter = x.experimento(meta, ler, registrado, estudo_1, 200, 20261225)
    return {"base": base, "meta": meta, "registrado": registrado, "estudo_1": estudo_1, "lidas": lidas,
            "limites": e1.limites_do_dpo(limiares), "problemas": problemas, "res": res, "inter": inter}  # fmt: skip


def _completo(res: dict[str, Any]) -> dict[str, Any]:
    execucao = {"commit": "0" * 40, "python": "3.13.0", "lock_sha256": "1" * 64, "semente": 20261225,
                "inicio": "2026-12-25T10:00:00+00:00", "fim": "2026-12-25T10:05:00+00:00", "reamostragens": 200,
                "entradas": {}}  # fmt: skip
    rotulo = {"pt": "exploratório, não registrado", "en": "exploratory, not registered"}
    return {"id": x.ID, "versao_da_ficha": x.VERSAO, "rotulo": rotulo, **res, "execucao": execucao}


def _celula(res: dict[str, Any], v: x.Variante, sinal: str) -> dict[str, Any]:
    (c,) = [c for c in res["medidas"]["celulas"]
            if (c["mecanica"], c["destino"], c["anos"], c["tamanho"], c["sinal"]) == (*v, sinal)]  # fmt: skip
    return dict(c)


def test_o_experimento_inteiro_confere_tudo_antes_de_medir(sintetico: dict[str, Any]) -> None:
    res, inter = sintetico["res"], sintetico["inter"]
    assert sintetico["problemas"] == [] and sintetico["lidas"] == list(ANOS)  # 2024 nunca é aberto
    assert res["usa_desfecho"] is False and res["exercicios"] == [2010, 2013]
    assert res["universo"]["empresa_anos"] == len(inter) == 30 * 4 + 4 and res["universo"]["companhias"] == 32
    conferencias = dict(res["conferencias"])
    comparadas = conferencias.pop("nao_financeiras_comparadas_com_o_estudo_1")
    assert set(conferencias.values()) == {"bate"}
    assert comparadas == int((sintetico["estudo_1"].amostra == e1.NF).sum())
    assert res["elegibilidade"][x.DIVIDA]["empresa_anos"] == 124  # todas têm as duas linhas nos dois anos
    assert res["elegibilidade"][x.ATRASO]["empresa_anos"] == 123  # uma sem fornecedores
    assert res["elegibilidade"][x.ATRASO]["fora"]["fornecedores_ou_custo_ausentes"] == e1.MENOS_DE_5
    assert len(res["medidas"]["celulas"]) == len(x.VARIANTES) * len(e1.SINAIS)

    def passam(destino: str, anos: int, parte: float, sinal: str = "juro") -> int:
        coluna = inter["_".join([sinal, x.DIVIDA, destino, str(anos), str(parte)])]
        return int((coluna.fillna(False).astype(bool) & ~inter[f"alerta_{sinal}"]).sum())

    for destino in x.DESTINOS:  # quanto mais escondida, e por mais tempo, mais disparam
        um, dois = ([passam(destino, a, p) for p in x.PARTES] for a in (1, 2))
        assert um == sorted(um) and dois == sorted(dois) and all(a <= b for a, b in zip(um, dois, strict=True))
        assert um == [passam(x.NAO_CIRCULANTE, 1, p) for p in x.PARTES]  # igual nos três destinos
        assert (passam(destino, 1, 0.8, "dpo") > 0) == (destino == x.FORNECEDORES)


@pytest.mark.parametrize("v", [
    x.Variante(x.DIVIDA, x.NAO_CIRCULANTE, 1, 0.4), x.Variante(x.DIVIDA, x.CIRCULANTE, 2, 0.6),
    x.Variante(x.DIVIDA, x.FORNECEDORES, 1, 0.8), x.Variante(x.DIVIDA, x.FORNECEDORES, 2, 0.2),
    x.Variante(x.DIVIDA, x.NAO_CIRCULANTE, 2, 0.8), x.Variante(x.ATRASO, "", 1, 20), x.Variante(x.ATRASO, "", 1, 60),
], ids=lambda v: "-".join(str(y) for y in v))  # fmt: skip
def test_os_alertas_sao_os_das_funcoes_congeladas_na_base_ja_injetada(
    sintetico: dict[str, Any], tmp_path: Path, v: x.Variante
) -> None:
    """A injeção escrita aqui, nas linhas da DFP, sem o módulo; o v1 congelado roda nessa base, e os limites são os da
    base limpa. Cada alerta tem de ser o da tabela do experimento."""
    for ano in ANOS:
        c = pd.read_csv(sintetico["base"] / f"contas_{ano}.csv.gz", dtype={"cd_cvm": str, "cd_conta": str})
        for (_, ordem), g in c.groupby(["cd_cvm", "ordem"]):
            linha = {str(k): i for i, k in zip(g.index, g.cd_conta, strict=True)}
            valor = {k: float(c.at[i, "valor"]) for k, i in linha.items()}
            muda: dict[str, float] = {}
            if v.mecanica == x.ATRASO and ordem == variaveis.ULTIMO and "2.01.02" in linha:
                a_pagar = v.tamanho / 365 * -valor["3.02"]
                muda = {k: a_pagar for k in ("1", "1.01", "1.01.01", "2.01", "2.01.02", "6.01")}
            if v.mecanica == x.DIVIDA and (ordem == variaveis.ULTIMO or v.anos == 2):
                cp, lp = v.tamanho * valor["2.01.04"], v.tamanho * valor["2.02.01"]
                muda = {"2.01.04": -cp, "2.02.01": -lp}
                if v.destino == x.NAO_CIRCULANTE:
                    muda |= {"2.01": -cp, "2.02": cp}
                else:
                    muda |= {"2.01": lp, "2.02": -lp}
                if v.destino == x.FORNECEDORES and "2.01.02" in linha:
                    muda["2.01.02"] = cp + lp
            for k, delta in muda.items():
                c.at[linha[k], "valor"] = valor[k] + delta
        c.to_csv(tmp_path / f"contas_{ano}.csv.gz", index=False)
    s = sinais_amostra.calcula(sintetico["meta"], tmp_path, ANOS)
    inter = sintetico["inter"].merge(s[[*e1.CHAVE, "mscore", "dpo", "juro"]], on=e1.CHAVE, suffixes=("", "_na_base"))
    assert len(inter) == len(sintetico["inter"])
    valores = {k: pd.to_numeric(inter[f"{k}_na_base"]).to_numpy(float) for k in e1.PARTES_DO_V1}
    alertas = e1.alertas_do_v1(valores, inter.exercicio.to_numpy(int), sintetico["limites"])
    novos = 0
    for k in e1.SINAIS:
        coluna = inter["_".join(str(y) for y in (k, *v) if y != "")]
        vale = coluna.notna().to_numpy()
        assert vale.sum() >= 120
        assert (coluna[vale].astype(bool).to_numpy() == alertas[k][vale]).all(), k
        novos += int((alertas[k][vale] & ~inter[f"alerta_{k}"].to_numpy(bool)[vale]).sum())
    assert novos > 0  # a injeção muda alguma coisa


def test_o_resultado_e_publicavel_e_o_documento_diz_o_mesmo_nas_duas_linguas(sintetico: dict[str, Any]) -> None:
    res = _completo(sintetico["res"])
    assert saida.problemas(res) == []
    for hipotese in textos.LEITURAS["pt"]:
        r = copy.deepcopy(res)
        r["leitura"]["hipotese"] = hipotese
        docs = {lang: x.documento(r, lang) for lang in ("pt", "en")}
        assert numeros(docs["pt"], "pt") == numeros(docs["en"], "en")
        for lang, doc in docs.items():
            assert textos.LEITURAS[lang][hipotese] in doc
            assert not re.search(r"fraud|\{|\bnan\b|None", doc, re.IGNORECASE)
    pt = x.documento(res, "pt")
    juro = _celula(res, x.Variante(x.DIVIDA, x.NAO_CIRCULANTE, 2, 0.8), "juro")
    assert "| 80% | " in pt and f" {juro['passam_a_disparar']} | " in pt
    assert "O resultado não escolhe, não descarta e não muda sinal nenhum." in pt
    assert "124 empresa-anos com dívida nos dois anos" in pt and "um alerta não é acusação" in pt
    # 5 linhas do juro, 30 dos outros sinais, 5 do atraso e 3 das marcas, mais os 4 cabeçalhos
    assert len([y for y in pt.splitlines() if y.startswith("| ") and "---" not in y]) == 5 + 30 + 5 + 3 + 4


@pytest.mark.parametrize("onde", ["estudo_1", "empresa_a_empresa", "sinais", "zero", "controle", "destino"])
def test_se_uma_conferencia_nao_bate_nada_e_medido(
    sintetico: dict[str, Any], monkeypatch: pytest.MonkeyPatch, onde: str
) -> None:
    registrado, estudo_1 = copy.deepcopy(sintetico["registrado"]), sintetico["estudo_1"].copy()
    valores, esconde = e1.valores, x.esconde
    if onde == "estudo_1":
        registrado["2011"]["em_alerta"] += 1
    elif onde == "empresa_a_empresa":
        i = np.flatnonzero((estudo_1.amostra == e1.NF) & estudo_1.dpo.notna())[0]
        estudo_1.loc[i, "dpo"] += 1e-12
    elif onde == "sinais":
        monkeypatch.setattr(e1, "valores", lambda t, t1, taxa: valores(t, t1, taxa) | {"GMI": 1.0})
    else:

        def torta(v: e1.Contas, parte: float, destino: str) -> dict[str, float | None]:
            d = esconde(v, parte, destino)
            if onde == "zero":
                d["custo_vendas"] = (d["custo_vendas"] or 0.0) - 1.0
            elif parte and onde == "controle":
                d["receita_liquida"] = (d["receita_liquida"] or 0.0) + 1.0
            elif parte and destino == x.FORNECEDORES:
                d["emprestimos_lp"] = (d["emprestimos_lp"] or 0.0) + 1.0
                d["passivo_circulante"] = (d["passivo_circulante"] or 0.0) - 1.0
            return d

        monkeypatch.setattr(x, "esconde", torta)
    ler = lambda a, nf: reserva_br.le_contas(a, nf, sintetico["base"])  # noqa: E731
    problemas, res, inter = x.experimento(sintetico["meta"], ler, registrado, estudo_1, 20, 1)
    assert res == {} and inter.empty and len(problemas) == 1
    falhou = "a injeção de zero ou um controle negativo falhou: "
    diferente = "a execução limpa não é igual ao estudo 1 empresa-ano por empresa-ano: "
    esperado = {"estudo_1": "a execução limpa não reproduz o resultado registrado do estudo 1: 2011",
                "empresa_a_empresa": diferente + "o dpo difere do estudo 1 em 1 empresa-anos",
                "sinais": "os sinais refeitos não reproduzem a execução limpa: o GMI refeito difere",
                "zero": falhou + "Variante(", "controle": falhou + "DSRI muda em Variante(",
                "destino": falhou + "o juro implícito muda com o destino em Variante("}  # fmt: skip
    assert problemas[0].startswith(esperado[onde]), problemas


def test_a_execucao_para_se_uma_entrada_nao_e_a_da_ficha(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    pedidas: list[dict[str, str]] = []

    def confere(entradas: dict[str, str]) -> list[str]:
        pedidas.append(dict(entradas))
        return ["parou aqui"]

    def nada(*a: Any, **k: Any) -> Any:
        raise AssertionError("nada pode ser lido")

    monkeypatch.setattr(reserva_br, "confere_entradas", confere)
    for nome in ("le_empresa_ano", "le_contas", "le_sinais_do_estudo_1"):
        monkeypatch.setattr(reserva_br, nome, nada)
    ficha = ficha_br.PASTA / f"{x.ID}-v{x.VERSAO}.json"
    assert x.rodar(ficha) == 1 and "nada é lido" in capsys.readouterr().out
    assert pedidas == [ficha_br.entradas_vigentes(x.registro.le(ficha))]


# ---- o resultado de 25/12/2026 e o relatório curto ----


def _resultado() -> dict[str, Any]:
    res: dict[str, Any] = json.loads((ficha_br.RESULTADOS / f"{x.ID}-v{x.VERSAO}.json").read_text(encoding="utf-8"))
    return res


def test_resultado_real_com_documentos_e_relatorio_iguais_aos_gerados() -> None:
    res = _resultado()
    assert saida.problemas(res) == [] and res["usa_desfecho"] is False
    assert res["execucao"]["commit"] == "05d0d70fe3cc1217b3bd441380be842d092d1506"
    assert (res["execucao"]["semente"], res["execucao"]["reamostragens"]) == (20261225, 10000)
    assert set(res["conferencias"].values()) == {"bate", 6938}
    for gera, destinos in ((x.documento, x.DOCUMENTOS), (x.relatorio, x.RELATORIOS)):
        for lang, destino in destinos.items():
            assert destino.read_text(encoding="utf-8") == gera(res, lang), destino.name
        assert numeros(gera(res, "pt"), "pt") == numeros(gera(res, "en"), "en")
    for texto in (x.relatorio(res, "pt"), x.relatorio(res, "en")):
        assert not re.search("fraud", texto, re.IGNORECASE) and "Roberto" in texto and "cd_cvm" not in texto
    # uma contagem escondida sai sem a fração e sem o intervalo que a revelariam
    escondidas = [c for c in res["medidas"]["celulas"] if c["passam_a_disparar"] == "menos de 5"]
    assert escondidas and all(c["fracao"] is None and c["intervalo_95"] is None for c in escondidas)
    # a fila, em PT e EN, com as frações do juro implícito com 40% escondidos, por um ano e por dois
    por = {(c["destino"], c["anos"], c["tamanho"], c["sinal"]): c for c in res["medidas"]["celulas"]}
    um, dois = (f"{round(100 * por[x.NAO_CIRCULANTE, a, 0.4, 'juro']['fracao'])}%" for a in (1, 2))
    for doc, frases in (
        ("laboratorio-brasil.md", (f"com 40% dela escondidos, {um} das", f"por dois anos seguidos ({dois})")),
        ("en/brazil-lab.md", (f"with 40% of it hidden, {um} of the", f"for two years in a row ({dois})")),
    ):
        texto = (ficha_br.RAIZ / "docs" / doc).read_text(encoding="utf-8")
        assert all(f in texto for f in frases), doc


def test_o_relatorio_so_sai_se_as_afirmacoes_valerem_no_resultado() -> None:
    """O relatório foi escrito para este resultado: uma afirmação que deixa de valer impede que ele seja gerado."""
    res = _resultado()
    assert textos.premissas_da_leitura(res) == []
    outro = copy.deepcopy(res)
    c = next(c for c in outro["medidas"]["celulas"]
             if (c["destino"], c["anos"], c["tamanho"], c["sinal"]) == (x.FORNECEDORES, 2, 0.1, "dpo"))  # fmt: skip
    c["fracao"] = 0.9
    falha = "em fornecedores, o DPO vê o primeiro ano mais do que o segundo, em cada parte"
    assert textos.premissas_da_leitura(outro) == [falha]
    with pytest.raises(ValueError, match="o DPO vê o primeiro ano"):
        x.relatorio(outro, "pt")
    sustenta = copy.deepcopy(res)
    sustenta["leitura"]["hipotese"] = "se_sustenta"
    assert textos.premissas_da_leitura(sustenta) == ["a hipótese depende da marca"]
