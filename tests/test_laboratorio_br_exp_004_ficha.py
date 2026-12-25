"""A ficha do BR-EXP-004 (desenho aprovado por Roberto em 25/12/2026, item 7): as palavras da aprovação, o que o desenho
não diz e nenhuma escolha do agente (a regra do item 6c), os tamanhos e a leitura iguais aos do módulo e os números, que
saem de JSON."""

from __future__ import annotations

import json
import re
from typing import Any

from chiocca import sinais_amostra
from chiocca.base import RAIZ
from chiocca.laboratorio import brasil, ficha_br, registro
from chiocca.laboratorio.brasil import br_exp_001 as e1
from chiocca.laboratorio.brasil import br_exp_004 as x
from chiocca.laboratorio.brasil import br_exp_004_textos as textos
from tests.test_v2_docs import numeros

FICHA = ficha_br.PASTA / "BR-EXP-004-v1.json"
RESULTADO_001 = ficha_br.RESULTADOS / "BR-EXP-001-v1.json"
ESTUDO_1 = json.loads((RAIZ / "docs" / "resultados_numeros.json").read_text(encoding="utf-8"))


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
    assert (f["id"], f["versao"], f["sequencia"]) == ("BR-EXP-004", 1, 4)
    assert f["exercicios"] == {"de": 2010, "ate": 2023} == {"de": min(ficha_br.ANOS), "ate": max(ficha_br.ANOS)}
    assert f["usa_desfecho"] is False and f["usa_aaer"] is False
    assert (f["semente"], f["reamostragens"]) == (20261225, 10000)
    assert set(f["entradas"]) == {"base_empresa_ano", "sinais_do_estudo_1", "cdi_sgs4389",
                                  *(f"base_contas_{a}" for a in ficha_br.ANOS)}  # fmt: skip
    a = f["aprovacao"]
    assert a["data"] == "2026-12-25" and a["mensagem"]["pt"].startswith("o desenho, com estas palavras: ")
    for frase in (
        "Só injeção sintética, sem cruzar com nenhum caso nem republicação. Aprovo este desenho, e ela roda depois do "
        "BR-EXP-002 terminar e a ficha ser enviada",
        "o mesmo universo e as mesmas conferências do BR-EXP-001",
        "dívida escondida: 10%, 20%, 40%, 60% e 80% da dívida declarada saem da linha de empréstimos para outro "
        "passivo, com a despesa financeira igual, por um ano e por dois anos seguidos",
        "atraso a fornecedor: fornecedores sobem o equivalente a 5, 10, 20, 30 e 60 dias de custo, com o caixa subindo "
        "o mesmo valor",
        "medida: quantas empresa-anos passam a disparar o juro implícito, o DPO, o M-score e o v1, em cada tamanho",
        "hipótese escrita antes: o juro implícito só reage quando a parte escondida é grande",
        "leitura: mostra o que cada sinal enxerga. Não escolhe, não descarta e não muda sinal nenhum",
        "Vale a mesma regra do item 6c.",
    ):
        assert frase in a["mensagem"]["pt"], frase
    assert brasil.EXPERIMENTOS["BR-EXP-004"] == "br_exp_004"


def test_os_tamanhos_os_limites_e_os_sinais_sao_os_do_modulo() -> None:
    pt = _texto("pt")
    partes = [f"{100 * p:.0f}%" for p in x.PARTES]
    dias = [str(d) for d in x.DIAS]
    assert "Dívida escondida: " + ", ".join(partes[:-1]) + f" e {partes[-1]} da dívida declarada" in pt
    assert "Atraso a fornecedor: " + ", ".join(dias[:-1]) + f" e {dias[-1]} dias × |custo das vendas em t| ÷ 365" in pt
    corte = str(sinais_amostra.CORTE_M).replace(".", ",").replace("-", "−")
    assert f"o M-score acima de {corte}, o salto do DPO no percentil {100 * sinais_amostra.PERCENTIL:.0f}" in pt
    assert f"acima do CDI médio do ano mais {sinais_amostra.SPREAD_PP:.0f} p.p." in pt
    assert set(e1.SINAIS) == {"v1", "juro", "dpo", "mscore"}
    assert "para cada sinal (o juro implícito, o DPO, o M-score e o v1)" in pt
    assert f"tolerância de `{x.TOLERANCIA:.0e}`".replace("e-09", "e-9") in pt


def test_o_que_o_desenho_nao_diz_esta_escrito_e_sai_de_todas_as_formas() -> None:
    aberto = _decisao("O que o desenho não diz")
    assert "a ficha não roda se faltar no desenho uma escolha que possa mudar o resultado" in aberto
    assert "o agente não escolhe em nenhum" in aberto and len(re.findall(r"\(\d\) ", aberto)) == 2
    assert "Saem lado a lado o não circulante, o circulante e fornecedores" in aberto and len(x.DESTINOS) == 3
    assert "não importa de qual linha de empréstimos a parte sai" in aberto
    assert "Saem as três marcas, com todos os números" in aberto and x.MARCAS == (0.10, 0.25, 0.50)
    assert "grande é 40% ou mais, o meio dos cinco tamanhos do desenho" in aberto
    assert x.GRANDE == x.PARTES[len(x.PARTES) // 2] == 0.40
    marcas = "em que 1 em cada 10, 1 em cada 4 e metade das que não disparavam o juro implícito passam a disparar"
    assert marcas in _texto("pt")


def test_a_leitura_da_ficha_e_a_do_modulo() -> None:
    leitura = _decisao("Leitura escrita antes")
    assert "Não escolhe, não descarta e não muda sinal nenhum." in leitura
    assert "a marca só é atingida com 40% da dívida escondida ou mais, ou nem com 80%" in leitura
    for frase, partes, estado in (
        ("Se vale em todas, a hipótese se sustenta.", [0.4, None, 0.8], "se_sustenta"),
        ("Se não vale em nenhuma, não se sustenta.", [0.2, 0.1, 0.2], "nao_se_sustenta"),
        ("Senão, depende do que se chama de reagir.", [0.2, 0.4, 0.8], "depende_da_marca"),
    ):
        assert frase in leitura and x.leitura([{"menor_parte": p} for p in partes]) == estado
        assert estado in textos.LEITURAS["pt"]


def test_os_numeros_da_ficha_saem_do_estudo_1() -> None:
    pt, nf = _texto("pt"), ESTUDO_1["taxa"]["nf"]
    alerta, avaliadas = (sum(a[k] for a in nf.values()) for k in ("em_alerta", "avaliadas"))
    assert f"({alerta:,} em alerta de {avaliadas:,} avaliadas; ".replace(",", ".") in pt
    linhas = json.loads(RESULTADO_001.read_text(encoding="utf-8"))["universo"]["empresa_anos"]
    a_mais = linhas - avaliadas
    assert f"São {linhas:,} linhas, porque {a_mais} pares de companhia e exercício".replace(",", ".", 1) in pt
    so_juro = sum(a["so_juro"] for a in ESTUDO_1["descritiva"]["juro"]["por_ano"].values())
    assert "mais da metade dos alertas do v1 vinha só do juro implícito" in pt and so_juro / alerta > 0.5


def test_as_duas_linguas_dizem_o_mesmo_e_sem_a_palavra() -> None:
    pt, en = _texto("pt"), _texto("en")
    assert numeros(pt, "pt") == numeros(en, "en")
    a = _ficha()["aprovacao"]["mensagem"]
    assert numeros(a["pt"], "pt") == numeros(a["en"], "en")
    assert not re.search("fraud", pt + en + a["pt"] + a["en"], re.IGNORECASE)
    for lingua, documento in {k: ficha_br.documento(_ficha(), k) for k in ("pt", "en")}.items():
        caminho = ficha_br.caminhos_dos_documentos(_ficha())[lingua]
        assert caminho.read_text(encoding="utf-8") == documento
