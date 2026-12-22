"""A contagem da emenda parcial (achado EUA-19; decisão de Roberto de 13/12/2026), num exemplo feito à mão: sete
companhias não financeiras inventadas (SIC 3571), exercício de 2022, corte em 30/04/2023. Só dados sintéticos e as
funções congeladas, sem mudar nenhuma linha delas; nenhum arquivo da SEC é lido.

- A (20): o 10-K tem o ativo e a receita; a 10-K/A de 10/04 só o ativo. Usada: (4) sem receita; original: (5).
- B (30): o 10-K tem o ativo, a receita, o custo e os fornecedores em t e em t-1 (o DPO é calculável: avaliada pelo
  v1); a 10-K/A de 15/04 só o ativo e a receita: (5). Faltam o custo, os fornecedores e o resultado bruto (receita menos
  custo).
- C (40): a 10-K/A sai em 01/06, depois do corte: a versão usada é o 10-K, e a empresa-ano fica fora da contagem.
- D (50): a 10-K/A de 10/04 só tem uma tag fora do mapa: não é candidata, e a versão usada é o 10-K.
- E (60): a 10-K/A de 10/04 repete o ativo e a receita: nenhuma conta falta, (5) nas duas versões.
- F (70): o 10-K sai em 05/05, depois do corte, e a 10-K/A de 10/04 tem o ativo e a receita: pela original, sem versão
  pública (1).
- G (80): o 10-K tem o ativo, a receita e 20 números do balanço em tags próprias (elegível ao Benford: avaliada só pelo
  v2); a 10-K/A de 10/04 só o ativo e a receita: (5). Nenhuma conta do mapa falta, mas a situação muda pelo Benford.
"""

from __future__ import annotations

import pandas as pd

from chiocca.confirmacao_eua import calculo
from chiocca.eua import emenda_parcial as ep
from chiocca.eua import estudo, mapa

T, T1 = "20221231", "20211231"
SIC = "3571"


def _n(adsh: str, tag: str, valor: float, ddate: str = T, qtrs: str = "0", versao: str = "us-gaap/2022") -> tuple:
    return (adsh, tag, versao, ddate, qtrs, "USD", "", "", str(valor))


def _dados() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """O `sub.txt`, o `num.txt` e o `pre.txt` do exemplo, como a SEC os traz (só as colunas lidas)."""
    sub = [
        ("a1", "20", SIC, "10-K", T, "20230301"),
        ("a2", "20", SIC, "10-K/A", T, "20230410"),
        ("b1", "30", SIC, "10-K", T, "20230301"),
        ("b2", "30", SIC, "10-K/A", T, "20230415"),
        ("c1", "40", SIC, "10-K", T, "20230301"),
        ("c2", "40", SIC, "10-K/A", T, "20230601"),
        ("d1", "50", SIC, "10-K", T, "20230301"),
        ("d2", "50", SIC, "10-K/A", T, "20230410"),
        ("e1", "60", SIC, "10-K", T, "20230301"),
        ("e2", "60", SIC, "10-K/A", T, "20230410"),
        ("f1", "70", SIC, "10-K", T, "20230505"),
        ("f2", "70", SIC, "10-K/A", T, "20230410"),
        ("g1", "80", SIC, "10-K", T, "20230301"),
        ("g2", "80", SIC, "10-K/A", T, "20230410"),
    ]
    num = [_n("a1", "Assets", 100), _n("a1", "Revenues", 50, qtrs="4"), _n("a2", "Assets", 100)]
    num += [_n("b1", "Assets", 200), _n("b1", "Revenues", 80, qtrs="4")]
    num += [_n("b1", "CostOfGoodsAndServicesSold", 40, qtrs="4"), _n("b1", "AccountsPayableCurrent", 10)]
    num += [_n("b1", "CostOfGoodsAndServicesSold", 30, T1, "4"), _n("b1", "AccountsPayableCurrent", 5, T1)]
    num += [_n("b2", "Assets", 200), _n("b2", "Revenues", 80, qtrs="4")]
    for a in ("c1", "c2", "d1", "e1", "e2", "f1", "f2", "g1", "g2"):
        if a != "c2":
            num += [_n(a, "Assets", 300), _n(a, "Revenues", 90, qtrs="4")]
    num += [_n("c2", "Assets", 300)]
    num += [_n("d2", "EntityCommonStockSharesOutstanding", 1000)]
    proprias = [f"Linha{i:02d}" for i in range(20)]
    num += [_n("g1", tag, 11 + 7 * i, versao="0000000080-23-000001") for i, tag in enumerate(proprias)]
    pre = [("g1", "2", str(i), "BS", "0", "H", tag, "0000000080-23-000001", tag, "0") for i, tag in enumerate(proprias)]
    return (
        pd.DataFrame(sub, columns=estudo.COLUNAS_SUB),
        pd.DataFrame(num, columns=mapa.COLUNAS_NUM),
        pd.DataFrame(pre, columns=mapa.COLUNAS_PRE),
    )


def _exemplo() -> estudo.Entregas:
    sub, num, pre = _dados()
    return estudo.extrai(estudo.do_exercicio(sub), num, pre)


def test_as_versoes_do_exemplo_pela_regra_congelada() -> None:
    v = estudo.versoes(_exemplo()).set_index("cik")
    assert v.versao.to_dict() == {"20": "a2", "30": "b2", "40": "c1", "50": "d1", "60": "e2", "70": "f2", "80": "g2"}
    assert set(v.data_corte) == {"2023-04-30"}


def test_compara_a_mao() -> None:
    c = ep.compara(_exemplo()).set_index("cd_cvm")
    assert list(c.index) == ["20", "30", "60", "70", "80"]  # C e D ficam fora: a versão usada é o 10-K
    assert c.situacao_usada.to_dict() == {
        "20": estudo.FORA_SEM_RECEITA,
        "30": ep.EXCLUSAO_5,
        "60": ep.EXCLUSAO_5,
        "70": ep.EXCLUSAO_5,
        "80": ep.EXCLUSAO_5,
    }
    assert c.situacao_original.to_dict() == {
        "20": ep.EXCLUSAO_5,
        "30": ep.AVALIADA_V1,
        "60": ep.EXCLUSAO_5,
        "70": estudo.FORA_SEM_VERSAO,
        "80": ep.SO_V2,
    }
    assert c.original_no_corte.to_dict() == {"20": True, "30": True, "60": True, "70": False, "80": True}
    assert c.versao_usada.to_dict() == {"20": "a2", "30": "b2", "60": "e2", "70": "f2", "80": "g2"}
    assert c.versao_original.dropna().to_dict() == {"20": "a1", "30": "b1", "60": "e1", "80": "g1"}  # F: nenhuma
    assert c.faltam.to_dict() == {
        "20": ("receita_liquida",),
        "30": ("custo_vendas", "fornecedores", "resultado_bruto"),
        "60": (),
        "70": (),
        "80": (),
    }


def test_resumo_a_mao_sem_e_com_a_mascara() -> None:
    c = ep.compara(_exemplo())
    r = ep.resumo(c, [2021, 2022], int)
    assert set(r["por_exercicio"]) == {"2021", "2022"}
    ano = r["por_exercicio"]["2022"]
    assert ano["versao_usada_e_emenda"] == 5 and ano["original_depois_do_corte"] == 1
    assert ano["sem_conta_do_original"] == 2
    falta = {k: v for k, v in ano["por_conta"].items() if v}
    assert falta == {"receita_liquida": 1, "custo_vendas": 1, "fornecedores": 1, "resultado_bruto": 1}
    assert set(ano["por_conta"]) == set(ep.CONTAS) and len(ep.CONTAS) == 20
    assert ano["exclusao_4"] == {"sairia": 1, "entraria": 0}  # A
    assert ano["exclusao_5"] == {"sairia": 3, "entraria": 1}  # B, F e G saem; A entra
    assert ano["muda_4_ou_5"] == 4  # A, B, F e G
    # a avaliação do v1 (decisão de Roberto de 14/12/2026): só B, que entraria e também sai da (5)
    assert ano["avaliada_v1"] == {"sairia": 0, "entraria": 1} and ano["muda_v1"] == 1
    assert ano["muda_v1_fora_da_4_e_da_5"] == 0 and ano["muda_4_5_ou_v1"] == 4
    assert r["total"] == ano
    vazio = r["por_exercicio"]["2021"]
    assert vazio["versao_usada_e_emenda"] == 0 and vazio["exclusao_5"] == {"sairia": 0, "entraria": 0}
    m = ep.resumo(c, [2022], calculo.conta)["por_exercicio"]["2022"]  # a máscara da confirmação
    assert m["versao_usada_e_emenda"] == 5 and m["sem_conta_do_original"] == calculo.MENOS_DE_5
    assert m["exclusao_4"] == {"sairia": calculo.MENOS_DE_5, "entraria": 0}
    assert m["muda_4_ou_5"] == calculo.MENOS_DE_5


def test_a_mudanca_na_avaliacao_do_v1_dentro_e_fora_da_4_e_da_5() -> None:
    """A amostra das três perguntas da confirmação é a das avaliadas pelo v1 (decisão de Roberto de 14/12/2026): a
    empresa-ano avaliada pelo v1 por uma versão e só pelo Benford pela outra muda essa amostra sem mudar na (4) nem na
    (5); a que sai da (4) para avaliada pelo v1 muda nas duas e conta uma vez em alguma das três."""
    linhas = [
        ("1", ep.AVALIADA_V1, ep.SO_V2),  # sairia da avaliação do v1, fora da (4) e da (5)
        ("2", estudo.FORA_SEM_RECEITA, ep.AVALIADA_V1),  # sai da (4) e entraria na avaliação do v1
        ("3", ep.AVALIADA_V1, ep.AVALIADA_V1),  # nada muda
        ("4", ep.EXCLUSAO_5, ep.SO_V2),  # sai da (5), sem mudar a avaliação do v1
        ("5", ep.SO_V2, ep.AVALIADA_V1),  # entraria na avaliação do v1, fora da (4) e da (5)
    ]
    c = pd.DataFrame([(k, "2019-12-31", 2019, "x", "y", u, o, True, ()) for k, u, o in linhas], columns=ep.COLUNAS)
    t = ep.resumo(c, [2019], int)["total"]
    assert t["avaliada_v1"] == {"sairia": 1, "entraria": 2} and t["muda_v1"] == 3
    assert t["muda_v1_fora_da_4_e_da_5"] == 2 and t["muda_4_ou_5"] == 2 and t["muda_4_5_ou_v1"] == 4
    m = ep.resumo(c, [2019], calculo.conta)["total"]
    assert m["avaliada_v1"] == {"sairia": calculo.MENOS_DE_5, "entraria": calculo.MENOS_DE_5}
    assert m["muda_4_5_ou_v1"] == calculo.MENOS_DE_5


def test_a_avaliacao_do_v1_e_a_do_motor_e_o_benford_pela_faixa() -> None:
    """A avaliação do v1 lida linha a linha é a do `estudo.motores`; o Benford conta pela faixa de números. Só com os
    10-K originais, onde G tem os números do Benford (o motor congelado não roda sem nenhum número)."""
    e = _exemplo()
    originais = ep.so(e, e.sub.form == "10-K")
    s = ep.situacao(originais).set_index(ep.CHAVE)
    m, _ = estudo.motores(estudo.empresa_anos(originais))
    m = m.set_index(ep.CHAVE)
    nf = m.index[m.amostra == estudo.AMOSTRA_NF]
    assert len(nf) == 6  # F fica sem versão pública
    assert ((s.loc[nf, "situacao"] == ep.AVALIADA_V1) == m.loc[nf, "avaliada"].astype(bool)).all()
    assert s.situacao.value_counts().to_dict() == {
        ep.EXCLUSAO_5: 4,
        ep.AVALIADA_V1: 1,
        ep.SO_V2: 1,
        estudo.FORA_SEM_VERSAO: 1,
    }
    # G sozinha na faixa: neste exemplo, o Benford padronizado não existe (faixa de um membro, sem desvio-padrão), e o
    # motor não a avalia; no universo, com milhares de empresas por exercício, ele existe, e a contagem lê pela faixa
    g = m.loc[("80", "2022-12-31")]
    assert g.faixa_benford == 0 and pd.isna(g.benford) and not bool(g.avaliada_v2)
    usadas = ep.situacao(e)
    assert (usadas.situacao == ep.SO_V2).sum() == 0  # pela versão usada, G não tem os números do Benford


def test_sem_emenda_e_fora_dos_exercicios_nada_e_comparado() -> None:
    e = _exemplo()
    assert ep.compara(e, exercicios=[2021]).empty
    sem = ep.so(e, e.sub.form == "10-K")
    c = ep.compara(sem)
    assert c.empty and list(c.columns) == ep.COLUNAS
    assert ep.resumo(c, [2022], calculo.conta)["total"]["versao_usada_e_emenda"] == 0
    assert ep.situacao(ep.so(e, e.sub.adsh == "nenhuma")).empty


def test_o_subconjunto_guarda_os_numeros_de_cada_entrega() -> None:
    e = _exemplo()
    s = ep.so(e, e.sub.cik == "30")
    assert sorted(s.sub.adsh) == ["b1", "b2"] and set(s.valores) == {"b1", "b2"}
    assert s.valores["b1"] == e.valores["b1"] and s.anterior == {"b1": T1, "b2": None}
