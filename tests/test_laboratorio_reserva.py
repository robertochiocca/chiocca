"""A reserva de dados americanos do laboratório (acréscimo a da aprovação de Roberto, 30/11/2026), com dados
sintéticos: só os exercícios de 2011 a 2024 (2009 e 2010 só para os AAERs), só os 8-K até 30/04/2026, o filtro antes da
leitura dos números e só os 68 trimestres do manifesto."""

from __future__ import annotations

import csv
import gzip
import hashlib
import json
import zipfile
from pathlib import Path

import pandas as pd
import pytest

from chiocca.eua import estudo, fsds, itens, mapa
from chiocca.laboratorio import reserva

# (adsh, cik, form, period): exercícios de 2008 a 2025, um 10-Q e um 10-K/A do exercício de 2025
ENTREGAS = [
    ("a-2008", "1", "10-K", "20081231"),
    ("a-2009", "1", "10-K", "20091231"),
    ("a-2010", "1", "10-K", "20101231"),
    ("a-2011", "1", "10-K", "20111231"),
    ("a-2024", "2", "10-K", "20241231"),
    ("a-2024a", "2", "10-K/A", "20241231"),
    ("a-2025", "3", "10-K", "20250630"),
    ("a-2025a", "3", "10-K/A", "20250630"),
    ("q-2024", "2", "10-Q", "20240930"),
]


def _zip_fsds(caminho: Path, entregas: list[tuple[str, str, str, str]] = ENTREGAS) -> Path:
    sub = ["\t".join(["adsh", "cik", "sic", "form", "period", "filed"])]
    num = ["\t".join(mapa.COLUNAS_NUM)]
    pre = ["\t".join(mapa.COLUNAS_PRE)]
    for adsh, cik, form, period in entregas:
        sub.append("\t".join([adsh, cik, "2834", form, period, period]))
        anterior = str(int(period[:4]) - 1) + period[4:]
        for ddate, valor in ((period, "1000"), (anterior, "900")):
            num.append("\t".join([adsh, "Assets", "us-gaap/2024", ddate, "0", "USD", "", "", valor]))
        num.append("\t".join([adsh, "OutraConta", "us-gaap/2024", period, "0", "USD", "", "", "123"]))
        for tag in ("Assets", "OutraConta"):
            pre.append("\t".join([adsh, "2", "1", "BS", "0", "H", tag, "us-gaap/2024", tag, "0"]))
    with zipfile.ZipFile(caminho, "w") as z:
        for nome, linhas in (("sub.txt", sub), ("num.txt", num), ("pre.txt", pre)):
            z.writestr(nome, "\n".join(linhas) + "\n")
    return caminho


def _manifesto(caminho: Path, shas: dict[str, str], extra: list[str] | None = None) -> Path:
    with caminho.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["arquivo", "url", "bytes", "sha256", "baixado_em_utc"])
        for t in [*fsds.TRIMESTRES, *(extra or [])]:
            w.writerow([f"fsds/{t}.zip", "u", "1", shas.get(t, "0" * 64), "2026-11-29T00:00:00Z"])
    return caminho


def _sha(caminho: Path) -> str:
    return hashlib.sha256(caminho.read_bytes()).hexdigest()


@pytest.fixture
def trimestre(tmp_path: Path) -> tuple[Path, Path]:
    pasta = tmp_path / "fsds"
    pasta.mkdir()
    z = _zip_fsds(pasta / "2025q4.zip")
    return pasta, _manifesto(tmp_path / "manifesto.csv", {"2025q4": _sha(z)})


def test_a_janela_e_os_limites_sao_os_registrados() -> None:
    assert reserva.exercicios() == range(2011, 2025)
    assert reserva.exercicios(aaer=True) == range(2009, 2025)
    assert reserva.ULTIMA_DATA_8K == "2026-04-30" == itens.ULTIMA_DATA
    assert reserva.FORMULARIOS_8K == ("8-K", "8-K/A")
    assert reserva.COLUNAS_DO_DESFECHO == ("positiva",)


def test_os_68_trimestres_do_manifesto_versionado() -> None:
    shas = reserva.trimestres()
    assert len(shas) == 68 and list(shas)[0] == "2009q1" and list(shas)[-1] == "2025q4"
    assert list(shas) == list(fsds.TRIMESTRES)


def test_nenhum_trimestre_novo(tmp_path: Path, trimestre: tuple[Path, Path]) -> None:
    pasta, manifesto = trimestre
    with pytest.raises(SystemExit, match="exatamente os 68"):
        reserva.trimestres(_manifesto(tmp_path / "m69.csv", {}, extra=["2026q1"]))
    with pytest.raises(SystemExit, match="fora dos 68"):
        reserva.le_fsds(escolhidos=["2026q1"], pasta=pasta, manifesto=manifesto)
    with pytest.raises(SystemExit, match="não baixa"):  # um trimestre que falta não é baixado
        reserva.le_fsds(escolhidos=["2025q3"], pasta=pasta, manifesto=manifesto)
    with pytest.raises(SystemExit, match="SHA-256"):
        reserva.le_fsds(escolhidos=["2025q4"], pasta=pasta, manifesto=_manifesto(tmp_path / "m.csv", {}))


def test_fsds_so_da_janela_com_o_filtro_antes_dos_numeros(
    trimestre: tuple[Path, Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    pasta, manifesto = trimestre
    pedidos: list[range] = []
    original = estudo.le_trimestre

    def espia(caminho: Path, exercicios: range = estudo.EXERCICIOS_CALCULADOS, bloco: int = 1_000_000):  # type: ignore[no-untyped-def]
        pedidos.append(exercicios)
        return original(caminho, exercicios, bloco)

    monkeypatch.setattr(estudo, "le_trimestre", espia)
    e = reserva.le_fsds(escolhidos=["2025q4"], pasta=pasta, manifesto=manifesto)
    assert pedidos == [range(2011, 2025)]  # a leitura congelada recebe só a janela
    assert set(e.sub.adsh) == {"a-2011", "a-2024", "a-2024a"}
    lidos = set(e.valores) | set(e.anterior) | set(e.benford.adsh)
    assert lidos <= {"a-2011", "a-2024", "a-2024a"}  # nenhum número do exercício de 2025, de 2008 a 2010 ou do 10-Q
    assert e.valores["a-2024"][("Assets", "20241231", "0")] == 1000.0

    e = reserva.le_fsds(aaer=True, escolhidos=["2025q4"], pasta=pasta, manifesto=manifesto)
    assert pedidos[-1] == range(2009, 2025)
    assert set(e.sub.adsh) == {"a-2009", "a-2010", "a-2011", "a-2024", "a-2024a"}


def test_fsds_recusa_o_que_escapar_da_janela(trimestre: tuple[Path, Path], monkeypatch: pytest.MonkeyPatch) -> None:
    pasta, manifesto = trimestre
    original = estudo.le_trimestre
    monkeypatch.setattr(estudo, "le_trimestre", lambda c, ex, bloco=1_000_000: original(c, range(2008, 2026), bloco))
    with pytest.raises(SystemExit, match="exercício fora"):
        reserva.le_fsds(escolhidos=["2025q4"], pasta=pasta, manifesto=manifesto)


def _submissions(caminho: Path) -> Path:
    recentes = {
        "accessionNumber": ["1", "2", "3", "4", "5", "6"],
        "filingDate": ["2026-04-30", "2026-05-01", "2026-11-28", "2025-09-01", "2020-01-15", "2019-03-01"],
        "form": ["8-K/A", "8-K", "8-K", "10-K", "8-K", "8-K"],
        "items": ["4.02", "4.02", "4.02,9.01", "", "2.02", "4.02"],
    }
    antigas = {
        "accessionNumber": ["7", "8"],
        "filingDate": ["2003-06-01", "2004-09-01"],
        "form": ["8-K", "8-K"],
        "items": ["4.02", "4.02"],
    }
    with zipfile.ZipFile(caminho, "w") as z:
        z.writestr("CIK0000000001.json", json.dumps({"cik": "1", "filings": {"recent": recentes}}))
        z.writestr("CIK0000000001-submissions-001.json", json.dumps(antigas))
    return caminho


def test_8k_so_ate_30_04_2026_e_sem_os_10k(tmp_path: Path) -> None:
    z = _submissions(tmp_path / "submissions.zip")
    lidos = list(reserva.entregas_8k(z))
    assert sorted(x["data"] for x in lidos) == ["2004-09-01", "2019-03-01", "2020-01-15", "2026-04-30"]
    assert {x["form"] for x in lidos} == {"8-K", "8-K/A"}  # nem os metadados dos 10-K
    assert reserva.datas_dos_8k_com_4_02(z) == {"1": ["2026-04-30", "2019-03-01", "2004-09-01"]}


def test_confere_recusa_o_que_estiver_fora() -> None:
    with pytest.raises(SystemExit, match="depois de 2026-04-30"):
        reserva.confere_datas_8k(["2026-04-30", "2026-05-01"])
    with pytest.raises(SystemExit, match="exercício fora"):
        reserva.confere_exercicios([2011, 2025])
    with pytest.raises(SystemExit, match="exercício fora"):
        reserva.confere_exercicios([2010])
    reserva.confere_exercicios([2009, 2024], aaer=True)
    reserva.confere_datas_8k(["2004-09-01", "2026-04-30T00:00:00"])


def _tabela(caminho: Path) -> Path:
    t = pd.DataFrame({"exercicio": list(range(2008, 2026)), "cik": list(range(18)), "mscore": [0.5] * 18,
                      "positiva": [False] * 18})  # fmt: skip
    with gzip.open(caminho, "wt", encoding="utf-8") as f:
        f.write(t.to_csv(index=False))
    return caminho


def test_tabela_so_da_janela_e_sem_o_desfecho(tmp_path: Path) -> None:
    caminho = _tabela(tmp_path / "empresa_anos.csv.gz")
    t = reserva.le_tabela(["cik", "mscore"], caminho=caminho, bloco=5)
    assert sorted(t.exercicio) == list(range(2011, 2025)) and "positiva" not in t
    t = reserva.le_tabela(["cik"], aaer=True, caminho=caminho, bloco=5)
    assert sorted(t.exercicio) == list(range(2009, 2025))
    with pytest.raises(SystemExit, match="não usa o desfecho"):
        reserva.le_tabela(["cik", "positiva"], caminho=caminho)
    assert "positiva" in reserva.le_tabela(["positiva"], usa_desfecho=True, caminho=caminho)


def test_le_tags_so_da_janela_das_entregas_e_das_tags(trimestre: tuple[Path, Path]) -> None:
    pasta, manifesto = trimestre
    num = reserva.le_tags(["Assets"], escolhidos=["2025q4"], pasta=pasta, manifesto=manifesto)
    assert set(num.adsh) == {"a-2011", "a-2024", "a-2024a"} and set(num.tag) == {"Assets"}
    assert list(num.columns) == mapa.COLUNAS_NUM
    num = reserva.le_tags(["Assets", "OutraConta"], entregas={"a-2024", "a-2025"}, escolhidos=["2025q4"], pasta=pasta,
                          manifesto=manifesto)  # fmt: skip
    assert set(num.adsh) == {"a-2024"} and set(num.tag) == {"Assets", "OutraConta"}  # a do exercício de 2025 não vem
    num = reserva.le_tags(["Assets"], aaer=True, escolhidos=["2025q4"], pasta=pasta, manifesto=manifesto)
    assert set(num.adsh) == {"a-2009", "a-2010", "a-2011", "a-2024", "a-2024a"}


def test_le_intermediario_com_o_sha_e_so_na_janela(tmp_path: Path) -> None:
    from chiocca.laboratorio import procedencia

    (tmp_path / "x.csv").write_text("exercicio,v\n2018,1\n2024,2\n", encoding="utf-8")
    t, sha = reserva.le_intermediario("x.csv", tmp_path)
    assert list(t.v) == [1, 2] and sha == procedencia.sha256(tmp_path / "x.csv")
    (tmp_path / "y.csv").write_text("exercicio,v\n2025,1\n", encoding="utf-8")
    with pytest.raises(SystemExit):
        reserva.le_intermediario("y.csv", tmp_path)


# ---- os 10-Q (extensão da reserva aprovada por Roberto em 30/11/2026, na ficha do US-EXP-006) ----

# (adsh, cik, form, period, fy, fp, fye): o que entra e o que fica de fora
DEZ_Q = [
    ("q-ok", "2", "10-Q", "20240930", "2024", "Q3", "1231"),  # exercício de 2024, casa com a empresa-ano de 2024
    ("q-jan", "4", "10-Q", "20241031", "2024", "Q3", "0131"),  # exercício que termina em 31/01/2025: 2025
    ("q-53", "5", "10-Q", "20241003", "2024", "Q3", "1231"),  # 52/53 semanas, exercício que termina em 03/01/2025
    ("q-fy25", "2", "10-Q", "20240930", "2025", "Q3", "1231"),  # fy 2025
    ("q-2025", "2", "10-Q", "20250331", "2025", "Q1", "1231"),  # data em 2025
    ("q-sem-fye", "2", "10-Q", "20240630", "2024", "Q2", ""),  # sem fye
    ("q-2010", "1", "10-Q", "20100930", "2010", "Q3", "1231"),  # exercício de 2010
    ("k-2024", "2", "10-K", "20241231", "2024", "FY", "1231"),  # não é 10-Q
]
# as datas de referência das empresa-anos da tabela, por CIK (a de 52/53 semanas só tem o exercício de 2023)
TABELA_10Q = {"2": ["20241231", "20231231"], "4": ["20240131"], "5": ["20231229"], "1": ["20111231"]}


def _zip_10q(caminho: Path) -> Path:
    sub = ["\t".join(["adsh", "cik", "sic", "form", "period", "fy", "fp", "fye", "filed"])]
    num = ["\t".join(mapa.COLUNAS_NUM)]
    for adsh, cik, form, period, fy, fp, fye in DEZ_Q:
        sub.append("\t".join([adsh, cik, "2834", form, period, fy, fp, fye, period]))
        num.append("\t".join([adsh, "Revenues", "us-gaap/2024", period, "3", "USD", "", "", "100"]))
    with zipfile.ZipFile(caminho, "w") as z:
        for nome, linhas in (("sub.txt", sub), ("num.txt", num), ("pre.txt", ["\t".join(mapa.COLUNAS_PRE)])):
            z.writestr(nome, "\n".join(linhas) + "\n")
    return caminho


def test_fim_do_exercicio_do_10q() -> None:
    from datetime import date

    assert reserva.fim_do_exercicio_do_10q("20240930", "1231") == date(2024, 12, 31)
    assert reserva.fim_do_exercicio_do_10q("20241031", "0131") == date(2025, 1, 31)
    assert reserva.fim_do_exercicio_do_10q("20241003", "0102") == date(2025, 1, 2)
    assert reserva.fim_do_exercicio_do_10q("20230930", "0229") == date(2024, 2, 29)
    assert reserva.fim_do_exercicio_do_10q("20240930", "") is None
    assert reserva.fim_do_exercicio_do_10q("2024093", "1231") is None


def test_nenhum_10q_de_2025_em_diante_e_lido(tmp_path: Path) -> None:
    sub = pd.DataFrame(DEZ_Q, columns=["adsh", "cik", "form", "period", "fy", "fp", "fye"]).assign(filed="20250101")
    assert list(reserva.dos_10q(sub, TABELA_10Q).adsh) == ["q-ok"]
    pasta = tmp_path / "fsds"
    pasta.mkdir()
    z = _zip_10q(pasta / "2025q4.zip")
    manifesto = _manifesto(tmp_path / "manifesto.csv", {"2025q4": _sha(z)})
    num, indice = reserva.le_tags_10q(["Revenues"], TABELA_10Q, escolhidos=["2025q4"], pasta=pasta, manifesto=manifesto)
    assert set(num.adsh) == {"q-ok"} and list(indice.fim_do_exercicio) == ["20241231"]
    with pytest.raises(SystemExit, match="fora da janela"):
        reserva.confere_10q(["20250131"], ["20241031"])
    with pytest.raises(SystemExit, match="depois de 31/12/2024"):
        reserva.confere_10q(["20241231"], ["20250131"])
