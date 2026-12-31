"""A guarda do dia do corte e a dos arquivos da lista (rascunho do pré-registro, seção 4), sem rede: os downloads são
inventados e nem são zips, porque nada pode ser aberto."""

from __future__ import annotations

from datetime import date, datetime, timezone
from pathlib import Path

import pandas as pd
import pytest

from chiocca import cdi
from chiocca.dois_bracos import copias, guarda
from chiocca.enet_guardado import le_csv
from tests import fixtures_dois_bracos as fd

NO_CORTE = datetime(2027, 4, 30, 11, 0, tzinfo=timezone.utc)
NA_LISTA = datetime(2027, 5, 3, 11, 0, tzinfo=timezone.utc)


@pytest.fixture
def guardados(tmp_path: Path) -> fd.Guardados:
    return fd.Guardados(tmp_path)


def _serie(ano_ini: int, ano_fim: int) -> pd.DataFrame:
    return pd.DataFrame({"data": pd.bdate_range(f"{ano_ini}-01-01", f"{ano_fim}-12-31").date, "valor": 12.0})


def test_no_dia_do_corte_a_dfp_e_o_itr_do_exercicio_sao_guardados_mesmo_sem_mudar(guardados: fd.Guardados) -> None:
    pedidos = []

    def baixa(url: str) -> bytes:
        pedidos.append(url.rsplit("/", 1)[1])
        return b"igual ao de antes, e nao e um zip"

    horas = [datetime(2027, 4, 24, 11, 0, tzinfo=timezone.utc), NO_CORTE]
    guarda.corte(guardados.dados_brutos, guardados.privados, baixa, lambda: horas[0], lambda s: None)
    guarda.corte(guardados.dados_brutos, guardados.privados, baixa, lambda: horas[1], lambda s: None)
    assert pedidos == ["dfp_cia_aberta_2026.zip", "itr_cia_aberta_2026.zip"] * 2
    for conjunto in ("dfp", "itr"):
        c = copias.guardadas(guardados.dados_brutos, guardados.privados, conjunto, 2026, date(2027, 4, 30))
        assert [x.guardada_em for x in c] == [date(2027, 4, 24), date(2027, 4, 30)]
        assert copias.confere(c[-1]).caminho.read_bytes().startswith(b"igual ao de antes")


def test_o_que_ja_foi_guardado_no_dia_nao_e_baixado_de_novo(guardados: fd.Guardados) -> None:
    guarda.corte(guardados.dados_brutos, guardados.privados, lambda url: b"x", lambda: NO_CORTE, lambda s: None)

    def nao(url: str) -> bytes:
        raise AssertionError("baixou de novo")

    guarda.corte(guardados.dados_brutos, guardados.privados, nao, lambda: NO_CORTE, lambda s: None)
    assert len(le_csv(guardados.manifesto)) == 2


def test_um_arquivo_que_nao_vem_e_dito_e_nao_impede_o_outro(guardados: fd.Guardados) -> None:
    def baixa(url: str) -> bytes:
        if "/dfp_" in url:
            raise OSError("sem resposta")
        return b"x"

    with pytest.raises(SystemExit, match="dfp_cia_aberta_2026.zip"):
        guarda.corte(guardados.dados_brutos, guardados.privados, baixa, lambda: NO_CORTE, lambda s: None)
    assert [r["arquivo"] for r in le_csv(guardados.manifesto)] == ["itr_cia_aberta_2026.zip"]


def test_no_dia_da_lista_vem_o_fca_o_cadastro_e_a_serie_do_cdi(guardados: fd.Guardados) -> None:
    anos = []

    def serie(ano_ini: int, ano_fim: int) -> pd.DataFrame:
        anos.append((ano_ini, ano_fim))
        return _serie(ano_ini, ano_fim)

    d, p = guardados.dados_brutos, guardados.privados
    guarda.da_lista(d, p, lambda url: b"x", serie, lambda: NA_LISTA, lambda s: None)
    assert copias.guardadas(d, p, "fca", 2026, date(2027, 5, 3)) and copias.guardadas(
        d, p, copias.CADASTRO, None, date(2027, 5, 3)
    )
    nome, caminho, _ = copias.serie_do_cdi(d, date(2027, 5, 3))
    assert nome == "bcb/sgs-4389/2027-05-03/cdi_sgs4389.csv" and anos == [(2009, 2026)]
    assert cdi.medio("2026-12-31", caminho) == pytest.approx(0.12)
    linha = next(r for r in le_csv(guardados.manifesto) if r["caminho"] == nome)
    assert linha["url"].startswith("https://api.bcb.gov.br/dados/serie/bcdata.sgs.4389/dados")
    assert linha["baixado_em_utc"] == "2027-05-03T11:00:00Z" and linha["onde"] == "dados-brutos"
    # de novo no mesmo dia: nada muda
    guarda.da_lista(d, p, lambda url: b"y", serie, lambda: NA_LISTA, lambda s: None)
    assert len(anos) == 1 and len(le_csv(guardados.manifesto)) == 3


def test_os_dois_comandos(guardados: fd.Guardados, monkeypatch: pytest.MonkeyPatch) -> None:
    feitos: list[str] = []
    monkeypatch.setattr(guarda, "corte", lambda d, p: feitos.append(f"corte {d.name} {p.name}"))
    monkeypatch.setattr(guarda, "da_lista", lambda d, p: feitos.append(f"lista {d.name} {p.name}"))
    for comando in ("corte", "lista"):
        onde = ["--dados-brutos", str(guardados.dados_brutos), "--privados", str(guardados.privados)]
        assert guarda.main([comando, *onde]) == 0
    assert feitos == [f"{c} dados-brutos {fd.PRIVADOS}" for c in ("corte", "lista")]
