"""BR-EXP-009: a leitura dos dois países, só pelas reservas, as conferências de antes de medir, o experimento inteiro, a
porta, a fórmula congelada e os documentos. Só dados inventados."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest

from chiocca.laboratorio import ficha_br, reserva, reserva_br, saida
from chiocca.laboratorio.brasil import br_exp_001 as e1
from chiocca.laboratorio.brasil import br_exp_008 as b8
from chiocca.laboratorio.brasil import br_exp_009 as x
from chiocca.laboratorio.brasil import br_exp_009_textos as textos
from chiocca.laboratorio.brasil import grupos_de_setor as gs
from chiocca.laboratorio.brasil import indice_de_pesos as ip
from chiocca.laboratorio.brasil import indice_v2 as v2
from chiocca.laboratorio.eua import para_o_br_exp_008 as eua_008
from tests.test_laboratorio_indice_v2 import _indice, _pais
from tests.test_laboratorio_para_o_br_exp_008 import _contas, _tabela
from tests.test_v2_docs import numeros

BRASIL, EUA = ip.PAISES
CONTAS: dict[str, float | None] = {c: 100.0 for c in b8.CONTAS_LIDAS}


# ---- a leitura: as mesmas linhas do BR-EXP-008, com os ingredientes de antes de zerar e o setor ----


def _ea(t: dict[str, float | None] | None = None) -> e1.EmpresaAno:
    return e1.EmpresaAno({**CONTAS, **(t or {})}, dict(CONTAS), 0.1)


def test_as_linhas_do_brasil_ganham_os_ingredientes_antes_de_zerar() -> None:
    eas = {(2012, "9", "2012-12-31"): _ea({"fornecedores": 60.0, "estoques": None}),
           (2013, "9", "2013-12-31"): _ea({"lucro_liquido": None})}  # fmt: skip
    com, sem = b8.linhas(eas, x.antes(True)), b8.linhas(eas)
    assert com.drop(columns=list(v2.ANTES)).equals(sem) and not set(v2.ANTES) & set(sem)
    assert com.loc[0, "antes_fornecedores"] == -0.4 and np.isnan(com.loc[0, "antes_estoques"])
    assert com.loc[1, list(v2.ANTES)].isna().all()


def test_as_linhas_dos_eua_ganham_os_ingredientes_antes_de_zerar_e_o_setor(monkeypatch: pytest.MonkeyPatch) -> None:
    pedidos: dict[str, Any] = {}
    num = pd.DataFrame(_contas("a-13-1", "20121231") + _contas("a-13-1", "20131231", AccountsPayableCurrent=60))

    def le_tabela(colunas: list[str], usa_desfecho: bool, caminho: Path) -> pd.DataFrame:
        pedidos.update(colunas=colunas, usa_desfecho=usa_desfecho)
        return _tabela(sic=2834.0)[list(dict.fromkeys(["exercicio", *colunas]))]

    monkeypatch.setattr(reserva, "le_tabela", le_tabela)
    monkeypatch.setattr(reserva, "le_tags", lambda *_, **__: num)
    monkeypatch.setattr(eua_008, "origem_da_tabela", lambda: Path("tabela.csv.gz"))
    monkeypatch.setattr(eua_008, "publicado", lambda: {"2013": {"empresa_anos": 1, "positivas": 1, "r2a": 1}})
    t = x.dos_eua()
    assert pedidos["usa_desfecho"] and "sic" in pedidos["colunas"]
    assert t.setor.tolist() == ["28"] and t.antes_fornecedores.tolist() == [-0.04] and t.fornecedores.tolist() == [0]
    assert t.antes_caixa.isna().all()  # nos EUA, o caixa que não rende não tem a conta
    assert t[list(eua_008.le().columns)].equals(eua_008.le())  # as colunas do BR-EXP-008 não mudam
    sem = x.dos_eua(com_desfecho=False)  # a simulação: o desfecho nem é lido
    assert not pedidos["usa_desfecho"] and "positiva" not in pedidos["colunas"] and "acontecimento" not in sem


def test_sem_sic_nao_ha_setor() -> None:
    assert [x.setor_do_sic(s) for s in (2834.0, 100.0, None, np.nan)] == ["28", "01", None, None]


def _das_contas(anos: Any, a_mais: Any = None) -> pd.DataFrame:
    a = list(anos)
    t = pd.DataFrame({"exercicio": a, "cd_cvm": "1", "dt_refer": [f"{y}-12-31" for y in a], "codigo": 1})
    assert a_mais is not None
    return t.assign(alavancagem=0.5, **{k: 0.0 for k in (*ip.INGREDIENTES, *v2.ANTES)})


def test_o_setor_do_brasil_e_o_da_contagem_e_a_simulacao_nao_le_o_acontecimento(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    anos = [2010, 2011, 2012]
    setores = pd.DataFrame({"exercicio": anos, "cd_cvm": "1", "dt_refer": [f"{a}-12-31" for a in anos],
                            "setor": ["Energia Elétrica", None, "Outro"], "origem_setor": "fca"})  # fmt: skip
    monkeypatch.setattr(gs, "do_brasil", lambda: setores)
    monkeypatch.setattr(b8, "das_contas", _das_contas)
    monkeypatch.setattr(reserva_br, "anos_do_aprendizado", lambda: [2010, 2011])

    def nao_le() -> Any:
        raise AssertionError("a simulação leu o acontecimento")

    monkeypatch.setattr(reserva_br, "le_aprendizado", nao_le)
    t = x.do_brasil(com_acontecimento=False)
    assert t.exercicio.tolist() == [2010, 2011] and t.setor.tolist()[0] == "Energia Elétrica"
    assert t.setor.isna().tolist() == [False, True] and b8.ACONTECIMENTO not in t
    y = _das_contas([2010, 2011], 1)[b8.CHAVE].assign(com_um_dos_dois=True, aprendizado=[True, False])
    publicado = {"periodos": {"2010-2016": {"acontecimentos": 7}}}
    monkeypatch.setattr(reserva_br, "le_aprendizado", lambda: (y, publicado))
    assert x.do_brasil()[b8.ACONTECIMENTO].tolist() == [True, False]
    monkeypatch.setattr(
        reserva_br, "le_aprendizado", lambda: (y, {"periodos": {"p": {"acontecimentos": "menos de 5"}}})
    )
    with pytest.raises(SystemExit, match="o total do Brasil não pode sair"):
        x.do_brasil()
    monkeypatch.setattr(gs, "do_brasil", lambda: setores[setores.exercicio == 2010])
    with pytest.raises(SystemExit, match="sem linha na contagem dos setores"):
        x.do_brasil(com_acontecimento=False)


# ---- o experimento ----


def _paises(forte: bool = True) -> dict[str, pd.DataFrame]:
    out = {}
    for p, n, semente in ((BRASIL, 2800, 5), (EUA, 3600, 6)):
        t = _pais(n, semente, eua=p == EUA)
        g = np.random.default_rng(semente + 10)
        base = np.nan_to_num(t[list(ip.INGREDIENTES)].to_numpy(float)).sum(axis=1)
        chance = 0.04 + (0.05 * base + 0.08 * np.nan_to_num(t.alavancagem.to_numpy(float)) if forte else 0)
        com = g.random(len(t)) < (1.0 if p == EUA else 0.96)
        t[b8.COM_A_MEDIDA], t[b8.ACONTECIMENTO] = com, com & (g.random(len(t)) < chance)
        out[p] = t
    return out


def _dos_dois(paises: dict[str, pd.DataFrame]) -> dict[str, Any]:
    br, eua = _indice(paises[BRASIL], BRASIL), _indice(paises[EUA], EUA)
    return {**br, "constantes": {**br["constantes"], **eua["constantes"]}}


@pytest.fixture(scope="module")
def feito() -> tuple[dict[str, Any], pd.DataFrame, dict[str, pd.DataFrame]]:
    paises = _paises()
    return (*x.experimento(paises, _dos_dois(paises), 300, 20261227), paises)


def test_o_resultado_e_agregado_com_as_seis_listas_nos_dois_paises(feito: Any) -> None:
    r, guardada, paises = feito
    assert saida.problemas(r) == []
    json.dumps(r)
    for p, t in paises.items():
        d = r["paises"][p]
        assert [c["regra"] for c in d["medidas"]["celulas"]] == [v2.VERSAO_1, v2.BOBA, *v2.VARIANTES]
        assert (d["empresa_anos"], d["com_a_medida"]) == (len(t), int(t[b8.COM_A_MEDIDA].sum()))
        assert d["acontecimentos"] == int(t[b8.ACONTECIMENTO].sum())
        assert d["sem_nota"] == int(t[ip.JUROS].isna().sum())
    assert b8.ACONTECIMENTO not in guardada and b8.COM_A_MEDIDA not in guardada
    assert len(guardada) == sum(map(len, paises.values())) and set(guardada.pais) == set(ip.PAISES)


def test_os_numeros_de_cada_lista_sao_os_da_conta_direta(feito: Any) -> None:
    r, guardada, paises = feito
    for p, t in paises.items():
        y, visivel = t[b8.ACONTECIMENTO].to_numpy(bool), t[b8.COM_A_MEDIDA].to_numpy(bool)
        ex = t.exercicio.to_numpy()
        g = guardada[guardada.pais == p]
        for c in r["paises"][p]["medidas"]["celulas"]:
            lista = g[f"alerta_{c['regra']}"].to_numpy(bool)
            m = v2.mede(lista, y, visivel, ex)
            assert (c["acertos"], c["em_alerta"]) == (m.acertos, m.em_alerta)
            assert c["sorteio_acertaria"] == float(m.sorteio) and c["vezes_o_sorteio"] == float(m.vezes)
            assert c["precisao"] == m.acertos / m.em_alerta
            assert c["companhias"] == t.codigo[lista & visivel].nunique()
            if c["regra"] in v2.VARIANTES:
                assert c["dif_de"] <= c["dif_da_versao_1"] <= c["dif_ate"]
            else:
                assert "dif_da_versao_1" not in c


def test_a_escolha_e_a_porta_sao_as_da_ficha(feito: Any) -> None:
    r = feito[0]
    por = {p: {c["regra"]: c for c in r["paises"][p]["medidas"]["celulas"]} for p in ip.PAISES}
    media = {v: (por[BRASIL][v]["vezes_o_sorteio"] + por[EUA][v]["vezes_o_sorteio"]) / 2 for v in v2.VARIANTES}
    e = r["escolha"]
    assert e["media_de_vezes_o_sorteio"] == pytest.approx(media) and e["escolhida"] == max(media, key=media.__getitem__)
    for p in ip.PAISES:
        dela, porta = por[p][e["escolhida"]], r["porta"][p]
        assert porta["mais_que_a_versao_1"] == (dela["acertos"] > por[p][v2.VERSAO_1]["acertos"])
        assert porta["mais_que_a_regra_boba"] == (dela["acertos"] > por[p][v2.BOBA]["acertos"])
        assert porta["mais_que_o_sorteio"] == (dela["acertos"] > dela["sorteio_acertaria"])
    assert r["porta"]["passa"] == all(all(r["porta"][p].values()) for p in ip.PAISES)


def test_o_experimento_repete_com_a_mesma_semente() -> None:
    paises = _paises()
    a, b = (x.experimento(paises, _dos_dois(paises), 50, 7)[0] for _ in range(2))
    assert a == b


def test_a_contagem_pequena_nao_sai_nem_pelo_que_a_revela() -> None:
    paises = _paises()
    br = paises[BRASIL]
    br[b8.ACONTECIMENTO] = False
    br.loc[br.index[br[b8.COM_A_MEDIDA].to_numpy(bool)][:6], b8.ACONTECIMENTO] = True  # 6 acontecimentos no país
    r, _ = x.experimento(paises, _dos_dois(paises), 20, 7)
    vistas = 0
    for c in r["paises"][BRASIL]["medidas"]["celulas"]:
        if c["acertos"] == "menos de 5":
            vistas += 1
            assert c["precisao"] is None and c["vezes_o_sorteio"] is None and c.get("dif_da_versao_1") is None
            if c["regra"] in v2.VARIANTES:
                assert r["escolha"]["media_de_vezes_o_sorteio"][c["regra"]] is None
    assert vistas


# ---- as conferências de antes de medir ----


def _publicado(paises: dict[str, pd.DataFrame], indice: dict[str, Any]) -> dict[str, Any]:
    r = x.experimento(paises, indice, 5, 1)[0]
    t = paises[BRASIL]
    por = {c["regra"]: c for c in r["paises"][BRASIL]["medidas"]["celulas"]}
    celulas = [
        {"regra": nome, "empresa_anos": int(t[b8.COM_A_MEDIDA].sum()), "eventos": int(t[b8.ACONTECIMENTO].sum()),
         "em_alerta": por[r_]["em_alerta"], "eventos_em_alerta": por[r_]["acertos"]}
        for nome, r_ in ((ip.SIMPLES, v2.VERSAO_1), (v2.BOBA, v2.BOBA))
    ]  # fmt: skip
    return {"fora_da_dobra": {"medidas": {"celulas": celulas}}}


def test_a_versao_1_e_a_regra_boba_repetem_o_brasil_publicado() -> None:
    paises = _paises()
    indice = _dos_dois(paises)
    publicado = _publicado(paises, indice)
    assert x.confere_antes_de_medir(paises, indice, publicado) == []
    publicado["fora_da_dobra"]["medidas"]["celulas"][0]["eventos_em_alerta"] += 1
    [problema] = x.confere_antes_de_medir(paises, indice, publicado)
    assert "a versão 1 não repete" in problema


def test_as_constantes_refeitas_sao_as_congeladas() -> None:
    paises = _paises()
    indice = _dos_dois(paises)
    publicado = _publicado(paises, indice)
    indice["constantes"][EUA]["desvio"][ip.JUROS] *= 1.001
    [problema] = x.confere_antes_de_medir(paises, indice, publicado)
    assert "constantes" in problema and EUA in problema


# ---- a execução inteira, com tudo trocado por dados inventados ----


@pytest.fixture
def bancada(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> tuple[dict[str, pd.DataFrame], Path]:
    paises = _paises()
    indice = _dos_dois(paises)
    grava, documento = saida.grava, saida.grava_documento
    monkeypatch.setattr(saida, "grava", lambda r, d: grava(r, tmp_path / d.name, [tmp_path]))
    monkeypatch.setattr(saida, "grava_documento", lambda t, d: documento(t, tmp_path / f"{d.parts[-4]}-{d.name}",
                                                                         [tmp_path]))  # fmt: skip
    monkeypatch.setattr(saida, "grava_intermediario", lambda t, n: t.to_csv(tmp_path / n, index=False))
    monkeypatch.setattr(x, "CONGELADO", tmp_path / "formula.json")
    monkeypatch.setattr(ficha_br, "resultado_de", lambda f: tmp_path / "resultado.json")
    monkeypatch.setattr(x, "RESULTADO", tmp_path / "resultado.json")
    monkeypatch.setattr(b8, "confere_entradas", lambda e: [])
    monkeypatch.setattr(reserva_br, "le_indice_congelado", lambda: indice)
    monkeypatch.setattr(x, "do_brasil", lambda: paises[BRASIL])
    monkeypatch.setattr(x, "dos_eua", lambda: paises[EUA])
    monkeypatch.setattr(b8, "confere_a_conferencia", lambda feita, br, eua: [])
    monkeypatch.setattr(x, "publicado_no_008", lambda: _publicado(paises, indice))
    monkeypatch.setattr(x, "_caminho", lambda p: p.name)
    ficha = {"id": x.ID, "versao": 1, "rotulo": "exploratório, não registrado", "semente": 3, "reamostragens": 40,
             "entradas": {"tabela_eua": "a" * 64}}  # fmt: skip
    (tmp_path / "ficha.json").write_text(json.dumps(ficha), encoding="utf-8")
    return paises, tmp_path


@pytest.mark.parametrize("passa", [True, False])
def test_a_execucao_congela_a_formula_so_se_a_escolhida_passa(
    bancada: tuple[dict[str, pd.DataFrame], Path], monkeypatch: pytest.MonkeyPatch, passa: bool
) -> None:
    paises, pasta = bancada
    porta = v2.porta

    def forcada(m: Any, escolhida: str) -> dict[str, Any]:
        p = porta(m, escolhida)
        for pais in ip.PAISES:
            p[pais] = dict.fromkeys(p[pais], passa)
        return {**p, "passa": passa}

    monkeypatch.setattr(v2, "porta", forcada)
    assert x.rodar(pasta / "ficha.json") == 0
    r = json.loads((pasta / "resultado.json").read_text(encoding="utf-8"))
    assert r["porta"]["passa"] is passa and r["execucao"]["reamostragens"] == 40 and r["rotulo"]
    assert (pasta / "formula.json").exists() is passa and (r["formula_congelada"] is not None) is passa
    assert (pasta / x.INTERMEDIARIA).exists()
    docs = {lang: next(pasta.glob(f"*{x.DOCUMENTOS[lang].parts[-4]}-*.md")).read_text("utf-8") for lang in ("pt", "en")}
    assert numeros(docs["pt"], "pt") == numeros(docs["en"], "en")
    if passa:
        f = json.loads((pasta / "formula.json").read_text(encoding="utf-8"))
        assert f["variante"] == r["escolha"]["escolhida"] and saida.problemas(f) == []
        refeita = v2.nota_da_formula(paises[EUA], f, EUA)
        assert np.allclose(refeita, v2.notas(paises[EUA], _dos_dois(paises), EUA)[f["variante"]], equal_nan=True)
    with pytest.raises(SystemExit):  # roda uma vez só
        x.rodar(pasta / "ficha.json")


def test_a_execucao_para_antes_de_medir_se_algo_nao_bate(
    bancada: tuple[dict[str, pd.DataFrame], Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    _, pasta = bancada
    monkeypatch.setattr(b8, "confere_a_conferencia", lambda feita, br, eua: ["os ingredientes não são os da conta"])
    monkeypatch.setattr(x, "experimento", lambda *a: pytest.fail("mediu sem as conferências"))
    with pytest.raises(SystemExit, match="nada é medido"):
        x.rodar(pasta / "ficha.json")
    assert not (pasta / "resultado.json").exists()
    monkeypatch.setattr(b8, "confere_entradas", lambda e: ["tabela_eua não tem o SHA-256 registrado"])
    monkeypatch.setattr(x, "do_brasil", lambda: pytest.fail("leu com a entrada errada"))
    with pytest.raises(SystemExit, match="nada é lido"):
        x.rodar(pasta / "ficha.json")


# ---- o documento gerado, em PT e EN, para cada resultado possível ----

EXECUCAO = {"commit": "a" * 40, "python": "3.13.0", "lock_sha256": "b" * 64, "semente": 20261227,
            "inicio": "2026-12-27T20:00:00+00:00", "fim": "2026-12-27T20:05:00+00:00", "reamostragens": 10000,
            "entradas": {}}  # fmt: skip


@pytest.mark.parametrize("escolhida", v2.VARIANTES)
def test_o_documento_de_cada_resultado_em_pt_e_en_com_os_mesmos_numeros(feito: Any, escolhida: str) -> None:
    condicoes = ("mais_que_a_versao_1", "mais_que_a_regra_boba", "mais_que_o_sorteio")
    vistos = set()
    for falta in (None, *condicoes):
        for onde in (None,) if falta is None else (*ip.PAISES, "os_dois"):
            porta: dict[str, Any] = {
                p: {c: not (c == falta and onde in (p, "os_dois")) for c in condicoes} for p in ip.PAISES
            }
            porta["passa"] = falta is None
            formula = {"arquivo": "docs/laboratorio/brasil/f.json", "sha256": "c" * 64} if falta is None else None
            res = {"id": x.ID, "versao_da_ficha": x.VERSAO, **feito[0], "porta": porta, "execucao": EXECUCAO,
                   "formula_congelada": formula}  # fmt: skip
            res["escolha"] = {**res["escolha"], "escolhida": escolhida}
            feitos = {lang: textos.documento(res, lang) for lang in ("pt", "en")}
            assert numeros(feitos["pt"], "pt") == numeros(feitos["en"], "en")
            for texto in feitos.values():
                assert not re.search(r"\bnan\b|\bNone\b|[{}]", texto)
                assert not re.search("fraud|Índice Chiocca|Chiocca Index", texto, re.IGNORECASE)
            assert ("passou pela porta.**" in feitos["pt"]) == (falta is None) == ("passed the gate.**" in feitos["en"])
            assert ("para aqui" in feitos["pt"]) == (falta is not None) == ("stops here" in feitos["en"])
            vistos.add(feitos["pt"].split("## A resposta")[1].split("##")[0])
    assert len(vistos) == 10  # a condição que falhou e o país dela mudam a resposta


def test_o_modulo_nao_le_nada_fora_das_reservas() -> None:
    texto = Path(x.__file__).read_text(encoding="utf-8")
    assert "chiocca.v2" not in texto and "read_csv" not in texto and "chiocca.eua" not in texto
