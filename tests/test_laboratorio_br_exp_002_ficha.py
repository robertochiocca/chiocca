"""A ficha do BR-EXP-002 (desenho aprovado por Roberto em 25/12/2026, item 6b): as palavras da aprovação, o que o
desenho não diz e nenhuma forma escolhida pelo agente (item 6c), a leitura escrita antes, igual à do módulo, e os
números, que saem de JSON ou da função citada."""

from __future__ import annotations

import inspect
import json
import re
from typing import Any

from chiocca.base import RAIZ
from chiocca.confirmacao_eua import calculo
from chiocca.laboratorio import brasil, ficha_br, registro
from chiocca.laboratorio.brasil import br_exp_002 as x
from chiocca.laboratorio.brasil import br_exp_002_textos as textos
from chiocca.v2 import estudo2_numeros
from tests.test_v2_docs import numeros

FICHA = ficha_br.PASTA / "BR-EXP-002-v1.json"
CONTAGEM = json.loads((RAIZ / "docs" / "republicacoes_numeros.json").read_text(encoding="utf-8"))["contagem"]


def _ficha() -> dict[str, Any]:
    return registro.le(FICHA)


def _texto(lingua: str) -> str:
    f = _ficha()
    partes = [f[c][lingua] for c in registro.TEXTOS]
    partes += [y[lingua] for c in registro.LISTAS for y in f[c]]
    partes += [y[k][lingua] for y in f["decisoes"] for k in ("tema", "decisao")]
    return "\n".join(partes)


def _decisao(tema: str) -> str:
    (d,) = [y["decisao"]["pt"] for y in _ficha()["decisoes"] if y["tema"]["pt"] == tema]
    return str(d)


def test_a_ficha_e_valida_e_a_aprovacao_e_do_desenho() -> None:
    f = _ficha()
    assert ficha_br.problemas_da_ficha(f, FICHA.name) == []
    assert (f["id"], f["versao"], f["sequencia"]) == ("BR-EXP-002", 1, 3)
    assert f["exercicios"] == {"de": x.EXERCICIOS[0], "ate": x.EXERCICIOS[1]}
    assert f["usa_desfecho"] is True and f["usa_aaer"] is False
    assert (f["semente"], f["reamostragens"]) == (20261225, 10000)
    assert set(f["entradas"]) == set(ficha_br.GUARDADAS)
    a = f["aprovacao"]
    assert a["data"] == "2026-12-25" and a["mensagem"]["pt"].startswith("o desenho, com estas palavras: ")
    for frase in (
        "Aprovo este desenho, e ela roda nesta sessão, depois de enviada",
        "dentro do mesmo exercício e do mesmo decil de alavancagem, as companhias em alerta do v1 republicam mais?",
        "a DR dentro dos decis, nas quedas, com bootstrap por companhia que refaz os decis, 10.000 reamostragens, "
        "unilateral de 95%, pelo método da confirmação dos EUA, com a semente escrita na ficha",
        "como descrição: quedas e aumentos juntos; a conta sem os decis; o v2; a regra boba",
        "Se o alerta se liga a eles tanto quanto às quedas, ele mede instabilidade, não resultado inflado",
        "nenhum sinal sozinho e nenhuma candidata do BR-EXP-003 depois de 2016",
        "ligado dentro dos decis, o v3 parte do v1; ligado só sem os decis, o v1 repete o endividamento; não ligado, o "
        "v3 precisa de outros sinais",
        "em nenhum caso mudam o v1, o estudo 2, a política de sinais ou o produto",
        "Se faltar no desenho uma escolha que possa mudar o resultado, não rode: relate a escolha que falta.",
    ):
        assert frase in a["mensagem"]["pt"], frase
    assert brasil.EXPERIMENTOS["BR-EXP-002"] == "br_exp_002"


def test_o_que_o_desenho_nao_diz_esta_escrito_e_nenhuma_forma_e_escolhida() -> None:
    aberto = _decisao("O que o desenho não diz")
    for n in range(1, 5):
        assert f"({n}) " in aberto
    assert "a ficha não roda se faltar no desenho uma escolha que possa mudar o resultado" in aberto
    assert "o agente não escolhe: calcula todas as formas, e a leitura só vale se for a mesma em todas" in aberto
    assert "Se não for, nenhum número sai, nem para o agente" in aberto
    assert "a escolha que falta é relatada a Roberto antes de alguém ver o resultado" in aberto
    assert len(x.EM_ABERTO) == len(re.findall(r"\(\d\) ", aberto)) == 4
    formas = _decisao("As quatro formas de contar a principal")
    assert len(x.FORMAS) == len(re.findall(r"\(\d\) ", formas)) == 4
    assert "(1) A da confirmação dos EUA" in formas and x.FORMAS[0] == "como_nos_eua"
    fator = _decisao("O fator que divide z")
    assert "1,08 na leitura intermediária e por 1,06 na final" in fator
    assert (x.pc.DECISAO["intermediaria"], x.pc.DECISAO["final"]) == (1.08, 1.06)
    assert "o maior entre 1,08 e esse desvio" in fator.replace("pelo", "o") and x.FATOR_DOS_EUA == 1.08
    pt = _texto("pt")
    assert f"em {x.REPLICAS} réplicas com {x.INTERNAS:,} reamostragens cada e a mesma semente".replace(",", ".") in pt
    assert "(`confirmacao_eua.calculo.dr_nos_decis`)" in pt and callable(calculo.dr_nos_decis)


def test_a_leitura_da_ficha_e_a_do_modulo() -> None:
    leitura = _decisao("Leitura escrita antes")
    for estado, frase, no_documento in (
        ("ligado_dentro_dos_decis", "Ligado dentro dos decis (as quatro formas ligadas): o v3 parte do v1.",
         "o v3 parte do v1"),
        ("ligado_so_sem_os_decis", "Ligado só sem os decis (as quatro formas não ligadas e as duas contas sem os decis "
         "ligadas): o v1 repete o endividamento.", "o v1 repete o endividamento"),
        ("nao_ligado", "Não ligado (as seis não ligadas): o v3 precisa de outros sinais.",
         "o v3 precisa de outros sinais"),
    ):  # fmt: skip
        assert frase in leitura and no_documento in textos.LEITURAS["pt"][estado]
    assert "Qualquer outra combinação está no limite: nenhuma das três leituras vale, e nada sai." in leitura
    assert set(textos.LEITURAS["pt"]) == {"ligado_dentro_dos_decis", "ligado_so_sem_os_decis", "nao_ligado"}
    sim, nao = x.LIGADO, x.NAO_LIGADO
    assert x.leitura_principal([sim] * 4, [nao] * 2) == "ligado_dentro_dos_decis"
    assert x.leitura_principal([nao] * 4, [sim] * 2) == "ligado_so_sem_os_decis"
    assert x.leitura_principal([nao] * 4, [nao] * 2) == "nao_ligado"
    controle = _decisao("O controle, escrito antes")
    assert "a DR deles dividida pela taxa deles é igual à das quedas ou maior" in controle
    assert "o controle não decide" in controle and set(textos.CONTROLES["pt"]) == {
        "instabilidade", "mais_as_quedas", "nao_decide"}  # fmt: skip


def test_os_numeros_da_ficha_saem_do_json_e_da_funcao() -> None:
    pt, periodo = _texto("pt"), CONTAGEM["de_2010_a_2022"]
    g, por = periodo["grupos"], CONTAGEM["por_exercicio"]

    def n(v: int) -> str:
        return f"{v:,}".replace(",", ".")

    assert (
        f"São as {n(periodo['comparadas'])} do docs/republicacoes_numeros.json, de {CONTAGEM['companhias']} "
        f"companhias, com {g['queda']} quedas, {g['so_aumento']} só aumentos e {g['erro_de_escala']} erros de escala. "
        f"Das {n(CONTAGEM['avaliadas_pelo_v1'])} avaliadas, {CONTAGEM['sem_a_dfp_seguinte_comparavel']} ficam de fora"
    ) in pt
    assert f"{por['2012']['republicacoes']} das {periodo['republicacoes']} são de 2012" in pt
    assert f"porque são só {g['so_aumento']} aumentos" in pt

    def poder(eventos: int) -> list[int]:
        r = estudo2_numeros.poder_secundario(eventos / periodo["comparadas"], periodo["comparadas"], (1.5, 1.3))
        return [round(100 * r["por_razao"][k]["poder"]) for k in ("1.5", "1.3")]

    a, b = poder(g["queda"])
    c, d = poder(g["so_aumento"])
    assert f"em {a}% das vezes uma taxa de quedas 1,5 vez a das outras, e em {b}% das vezes uma de 1,3 vez" in pt
    assert f"Nos só aumentos, em {c}% e em {d}%." in pt


def test_as_duas_linguas_dizem_o_mesmo_e_sem_a_palavra() -> None:
    pt, en = _texto("pt"), _texto("en")
    assert numeros(pt, "pt") == numeros(en, "en")
    a = _ficha()["aprovacao"]["mensagem"]
    assert numeros(a["pt"], "pt") == numeros(a["en"], "en")
    assert not re.search("fraud", pt + en + a["pt"] + a["en"], re.IGNORECASE)
    for lingua, documento in {k: ficha_br.documento(_ficha(), k) for k in ("pt", "en")}.items():
        caminho = ficha_br.caminhos_dos_documentos(_ficha())[lingua]
        assert caminho.read_text(encoding="utf-8") == documento


def test_a_ficha_nao_promete_sinal_nem_candidata() -> None:
    texto = _decisao("O que não é medido nem lido")
    assert "Nenhum sinal sozinho (o juro implícito, o DPO e o M-score), nenhuma candidata do BR-EXP-003" in texto
    assert "nem nenhuma DFP de 2024 em diante" in texto
    assert "alerta_juro" not in inspect.getsource(x) and "us_exp_008" not in inspect.getsource(x)
