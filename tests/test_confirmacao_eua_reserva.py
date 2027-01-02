"""A confirmação dos EUA (rascunho do pré-registro, seção 9.2, itens 1 a 3), com dados sintéticos: o calendário das
análises igual ao do texto, o ensaio deslocado 7 anos, a leitura das entregas com a data-limite idêntica à congelada no
limite de 30/04/2026 e a reserva por análise, que recusa os dados reservados antes do registro, do carimbo e da data
do cálculo. Nenhum dado reservado é lido: os testes só usam arquivos sintéticos e, fora do CI, o `submissions.zip`
local do cálculo único com o limite de 30/04/2026."""

from __future__ import annotations

import ast
import csv
import itertools
import json
import re
import zipfile
from datetime import date
from pathlib import Path

import pytest

from chiocca.base import RAIZ
from chiocca.confirmacao_eua import analises as an
from chiocca.confirmacao_eua import entregas, reserva
from chiocca.confirmacao_eua import registro as registro_da_confirmacao
from chiocca.eua import itens
from tests import fixtures_confirmacao_eua
from tests.test_laboratorio_reserva import _sha, _zip_fsds

RASCUNHO = {
    "pt": RAIZ / "docs" / "pre-registro-confirmacao-eua-rascunho.md",
    "en": RAIZ / "docs" / "en" / "us-confirmation-preregistration-draft.md",
}
HOJE = date(2026, 12, 8)


def _na_lingua(d: date | str, lingua: str) -> str:
    d = date.fromisoformat(d) if isinstance(d, str) else d
    return d.strftime("%d/%m/%Y") if lingua == "pt" else d.isoformat()


@pytest.mark.parametrize("lingua", ["pt", "en"])
def test_calendario_igual_ao_da_tabela_do_rascunho(lingua: str) -> None:
    """A tabela da seção 8 (os cortes, a janela, os trimestres, a data do cálculo com o dia da semana e o que é feito)
    igual às análises do código, nas duas línguas."""
    padrao = r"^\| (\d{4}) \| (\S+) (?:a|to) (\S+) \| (\S+) \| (\d{4}q\d) \| (\S+) \((\S+)\) \| (.+) \|$"
    linhas = re.findall(padrao, RASCUNHO[lingua].read_text(encoding="utf-8"), re.M)
    assert [int(x[0]) for x in linhas] == list(an.EXERCICIOS)
    dias = {"pt": ("segunda", "terça", "quarta", "quinta", "sexta"),
            "en": ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday")}[lingua]  # fmt: skip
    nomes = {"pt": ("leitura anual de {}", "intermediária ({} a {})", "final ({} a {})"),
             "en": ("{} annual reading", "interim ({} to {})", "final ({} to {})")}[lingua]  # fmt: skip
    for ex, primeiro, ultimo, janela, trimestre, calculo, dia, etapa in linhas:
        a = an.ANALISES[f"leitura_{ex}"]
        assert (primeiro, ultimo) == tuple(_na_lingua(d, lingua) for d in (f"{ex}-05-31", f"{int(ex) + 1}-04-30"))
        assert janela == _na_lingua(a.ultima_data_8k, lingua) and trimestre == a.ultimo_trimestre
        assert calculo == _na_lingua(a.data_do_calculo, lingua) and dia == dias[a.data_do_calculo.weekday()]
        assert nomes[0].format(ex) in etapa
        for nome, texto in zip(("intermediaria", "final"), nomes[1:], strict=True):
            b = an.ANALISES[nome]
            no_mesmo_dia = b.data_do_calculo == a.data_do_calculo
            assert (texto.format(b.exercicios[0], b.exercicios[-1]) in etapa) == no_mesmo_dia, (ex, nome)
    assert an.ANALISES["intermediaria"].data_do_calculo == date(2029, 5, 1)
    assert an.ANALISES["final"].data_do_calculo == date(2031, 5, 1)
    assert an.ANALISES["leitura_2025"].data_do_calculo == date(2027, 5, 3)  # 01/05/2027 é sábado
    assert an.ANALISES["intermediaria"].exercicios == (2025, 2026, 2027)
    assert an.ANALISES["final"].trimestres[0] == "2025q1" and an.ANALISES["final"].trimestres[-1] == "2030q2"
    assert all(reserva.toca_a_reserva(a) for a in an.ANALISES.values())


def test_ensaio_deslocado_7_anos_so_com_os_arquivos_ja_baixados() -> None:
    e = an.ENSAIO
    assert e["ensaio_intermediaria"].exercicios == (2018, 2019, 2020)
    assert e["ensaio_intermediaria"].ultima_data_8k == "2022-04-30"
    assert e["ensaio_intermediaria"].ultimo_trimestre == "2021q2"
    assert e["ensaio_final"].exercicios == (2018, 2019, 2020, 2021, 2022)
    assert e["ensaio_final"].ultima_data_8k == "2024-04-30" and e["ensaio_final"].ultimo_trimestre == "2023q2"
    assert sorted(k for k in e if "leitura" in k) == [f"ensaio_leitura_{a}" for a in range(2018, 2023)]
    assert an.PLANEJADAS_DO_ENSAIO == range(2013, 2018)
    assert not any(reserva.toca_a_reserva(a) for a in e.values())
    for a in e.values():
        reserva.autoriza(a, HOJE, Path("/nao/existe.json"))  # não toca a reserva: não pede registro


def _submissions(caminho: Path) -> Path:
    recentes = {
        "accessionNumber": ["1", "2", "3", "4", "5", "6", "7", "8"],
        "filingDate": ["2026-04-30", "2026-05-01", "2026-11-28", "2025-09-01", "2020-01-15", "2019-03-01",
                       "2020-04-30", "2020-05-01"],
        "form": ["8-K/A", "8-K", "8-K", "10-K", "8-K", "8-K", "8-K", "8-K"],
        "items": ["4.02", "4.02", "4.02,9.01", "", "2.02", "4.02", "4.02", "4.02"],
    }  # fmt: skip
    antigas = {"accessionNumber": ["9", "10"], "filingDate": ["2003-06-01", "2008-09-01"], "form": ["8-K", "10-K/A"]}
    outra = {"cik": "22", "filings": {"recent": {"accessionNumber": ["11"], "filingDate": ["2021-02-02"],
                                                 "form": ["8-K"], "items": ["4.02"]}}}  # fmt: skip
    with zipfile.ZipFile(caminho, "w") as z:
        z.writestr("CIK0000000001.json", json.dumps({"cik": "1", "filings": {"recent": recentes}}))
        z.writestr("CIK0000000001-submissions-001.json", json.dumps(antigas))  # sem o campo de itens
        z.writestr("CIK0000000022.json", json.dumps(outra))
        z.writestr("leia-me.txt", "não é json")
    return caminho


def test_entregas_identicas_a_congelada_no_limite_de_30_04_2026(tmp_path: Path) -> None:
    z = _submissions(tmp_path / "submissions.zip")
    for formularios, primeiro in ((("8-K", "8-K/A", "10-K", "10-K/A"), 2009), (("8-K", "8-K/A"), 2004),
                                  (("10-K",), 2000)):  # fmt: skip
        congelada = list(itens.entregas(z, formularios, primeiro))
        assert list(entregas.entregas(z, formularios, primeiro, "2026-04-30")) == congelada
        assert list(entregas.entregas(z, formularios, primeiro)) == congelada  # o padrão é o limite congelado
    assert max(x["data"] for x in entregas.entregas(z)) == "2026-04-30"


def test_entregas_com_outro_limite_so_mudam_no_corte(tmp_path: Path) -> None:
    z = _submissions(tmp_path / "submissions.zip")
    ate_2020 = [x["adsh"] for x in entregas.entregas(z, ("8-K", "8-K/A"), 2004, "2020-04-30")]
    assert sorted(ate_2020) == ["5", "6", "7"]
    ate_2026_12 = [x["adsh"] for x in entregas.entregas(z, ("8-K", "8-K/A"), 2004, "2026-12-31")]
    assert sorted(ate_2026_12) == ["1", "11", "2", "3", "5", "6", "7", "8"]
    with pytest.raises(ValueError, match="AAAA-MM-DD"):
        list(entregas.entregas(z, ultima_data="30/04/2026"))


LOCAL = RAIZ / "data" / "eua" / "edgar" / "submissions.zip"


@pytest.mark.skipif(not LOCAL.exists(), reason="o submissions.zip do cálculo único fica fora do CI")
def test_entregas_identicas_no_submissions_local_com_o_limite_de_30_04_2026() -> None:
    """Fora do CI: no `submissions.zip` local do cálculo único, com o limite de 30/04/2026 (as entregas posteriores
    são descartadas ao percorrer o arquivo, nas duas leituras)."""
    n = 0
    pares = itertools.zip_longest(itens.entregas(LOCAL), entregas.entregas(LOCAL, ultima_data="2026-04-30"))
    for congelada, nova in pares:
        assert congelada == nova
        n += 1
    assert n > 0


def _manifesto(caminho: Path, shas: dict[str, str]) -> Path:
    with caminho.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["arquivo", "url", "bytes", "sha256", "baixado_em_utc"])
        for t, sha in shas.items():
            w.writerow([f"fsds/{t}.zip", "u", "1", sha, "2026-11-29T00:00:00Z"])
    return caminho


def _trimestres_do_ensaio(tmp_path: Path, a: an.Analise) -> tuple[Path, Path]:
    pasta = tmp_path / "fsds"
    pasta.mkdir()
    shas = {}
    for t in a.trimestres:
        linhas = []
        if t == a.trimestres[0]:
            linhas = [("e-2017", "1", "10-K", "20171231"), ("e-2018", "1", "10-K", "20181231"),
                      ("e-2018a", "1", "10-K/A", "20181231"), ("e-2019", "2", "10-K", "20190630"),
                      ("e-2025", "3", "10-K", "20250630"), ("q-2018", "1", "10-Q", "20180930")]  # fmt: skip
        shas[t] = _sha(_zip_fsds(pasta / f"{t}.zip", linhas))
    return pasta, _manifesto(tmp_path / "manifesto.csv", shas)


def test_le_fsds_do_ensaio_so_com_os_exercicios_dele(tmp_path: Path) -> None:
    a = an.ENSAIO["ensaio_leitura_2018"]
    pasta, manifesto = _trimestres_do_ensaio(tmp_path, a)
    e = reserva.le_fsds(a, HOJE, pasta, manifesto, tmp_path / "sem_registro.json")
    assert sorted(e.sub.adsh) == ["e-2018", "e-2018a"]
    assert set(e.valores) <= {"e-2018", "e-2018a"}


def test_le_fsds_recusa_trimestre_fora_do_manifesto_ou_com_outro_sha(tmp_path: Path) -> None:
    a = an.ENSAIO["ensaio_leitura_2018"]
    pasta, manifesto = _trimestres_do_ensaio(tmp_path, a)
    linhas = manifesto.read_text(encoding="utf-8").splitlines()
    manifesto.write_text("\n".join(x for x in linhas if "2019q2" not in x) + "\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="fora do manifesto"):
        reserva.le_fsds(a, HOJE, pasta, manifesto)
    _manifesto(manifesto, {t: "0" * 64 for t in a.trimestres})
    with pytest.raises(SystemExit, match="SHA-256"):
        reserva.le_fsds(a, HOJE, pasta, manifesto)


def test_datas_8k_do_ensaio_ate_o_fim_da_janela(tmp_path: Path) -> None:
    z = _submissions(tmp_path / "submissions.zip")
    datas = reserva.datas_8k(an.ENSAIO["ensaio_leitura_2018"], HOJE, z)
    assert datas == {"1": ["2019-03-01", "2020-04-30"]}  # o 8-K de 2020-05-01 fica fora da janela de 2018
    final = reserva.datas_8k(an.ENSAIO["ensaio_final"], HOJE, z)
    assert final == {"1": ["2019-03-01", "2020-04-30", "2020-05-01"], "22": ["2021-02-02"]}


def test_le_tags_do_ensaio_so_das_versoes_e_dos_exercicios_dele(tmp_path: Path) -> None:
    """As tags fora do mapa (descrições do Z'' e da variante (d)): só as linhas das tags pedidas, das versões pedidas e
    dos exercícios da análise; uma versão de outro exercício (2019, 2025) não entra, mesmo pedida."""
    a = an.ENSAIO["ensaio_leitura_2018"]
    pasta, manifesto = _trimestres_do_ensaio(tmp_path, a)
    num = reserva.le_tags(a, HOJE, {"OutraConta"}, {"e-2018", "e-2019", "e-2025"}, pasta, manifesto)
    assert num.adsh.tolist() == ["e-2018"] and num.tag.tolist() == ["OutraConta"]
    assert reserva.le_tags(a, HOJE, {"OutraConta"}, set(), pasta, manifesto).empty


def test_ultimas_entregas_so_ate_a_ultima_data_da_analise(tmp_path: Path) -> None:
    """A última entrega de 10-K, 10-Q ou 8-K de cada companhia, só a data, até o fim da última janela da análise."""
    z = _submissions(tmp_path / "submissions.zip")
    assert reserva.ultimas_entregas(an.ENSAIO["ensaio_leitura_2018"], HOJE, z) == {"1": "2020-04-30"}
    assert reserva.ultimas_entregas(an.ENSAIO["ensaio_final"], HOJE, z) == {"1": "2020-05-01", "22": "2021-02-02"}
    assert "10-Q" in reserva.FORMULARIOS_DA_CONTINUIDADE


def test_reserva_recusa_antes_do_registro_e_do_carimbo_sem_abrir_nenhum_arquivo(tmp_path: Path) -> None:
    a = an.ANALISES["leitura_2025"]
    nada = tmp_path / "nao_existe"
    with pytest.raises(SystemExit, match="registrados e carimbados"):
        reserva.le_fsds(a, date(2040, 1, 1), nada, nada / "manifesto.csv", tmp_path / "registro.json")
    with pytest.raises(SystemExit, match="registrados e carimbados"):
        reserva.datas_8k(an.ANALISES["final"], date(2040, 1, 1), nada / "submissions.zip", tmp_path / "registro.json")
    with pytest.raises(SystemExit, match="registrados e carimbados"):
        reserva.le_tags(a, date(2040, 1, 1), {"Assets"}, {"x"}, nada, nada / "m.csv", tmp_path / "registro.json")
    with pytest.raises(SystemExit, match="registrados e carimbados"):
        reserva.ultimas_entregas(a, date(2040, 1, 1), nada / "submissions.zip", tmp_path / "registro.json")
    registro = tmp_path / "registro.json"
    registro.write_text("{}", encoding="utf-8")
    with pytest.raises(SystemExit, match="registrados e carimbados"):  # o registro sem o carimbo
        reserva.autoriza(a, date(2040, 1, 1), registro)
    (tmp_path / "registro.json.ots").write_bytes(b"carimbo")  # um .ots ao lado do registro não é o carimbo
    with pytest.raises(SystemExit, match="registrados e carimbados"):
        reserva.autoriza(a, date(2040, 1, 1), registro)
    registro.unlink()
    registro = fixtures_confirmacao_eua.congela(tmp_path)  # o registro conferido e o carimbo em carimbos/
    with pytest.raises(SystemExit, match="a partir de 2027-05-03"):
        reserva.autoriza(a, date(2027, 5, 2), registro)
    reserva.autoriza(a, date(2027, 5, 3), registro)
    with pytest.raises(SystemExit, match="a partir de 2031-05-01"):
        reserva.autoriza(an.ANALISES["final"], date(2031, 4, 30), registro)
    assert not reserva.REGISTRO.exists()  # nada está registrado nem carimbado antes de 31/03/2027
    assert reserva.REGISTRO == registro_da_confirmacao.REGISTRO and not registro_da_confirmacao.CARIMBO.exists()


def test_reserva_confere_os_sha256_e_o_carimbo_antes_de_ler(tmp_path: Path) -> None:
    """Com o registro e o carimbo presentes, a reserva confere cada arquivo, o Python e o carimbo antes de qualquer
    leitura (os caminhos dos dados nem existem), e recusa qualquer diferença."""
    a = an.ANALISES["leitura_2025"]
    registro = fixtures_confirmacao_eua.congela(tmp_path)
    reserva.autoriza(a, date(2027, 5, 3), registro)
    r = json.loads(registro.read_text(encoding="utf-8"))
    for mudado, erro in (
        ({**r, "codigo": {**r["codigo"], "chiocca/confirmacao_eua/reserva.py": "0" * 64}}, "diferentes do registro"),
        ({**r, "python": "3.11"}, "Python 3.11"),
        ({**r, "o_que_e": "outro"}, "diferente do carimbado"),  # o registro mudou depois do carimbo
    ):
        registro.write_text(json.dumps(mudado), encoding="utf-8")
        with pytest.raises(SystemExit, match=erro):
            reserva.le_fsds(a, date(2027, 5, 3), tmp_path / "nada", tmp_path / "m.csv", registro)
    registro = fixtures_confirmacao_eua.congela(tmp_path / "outro")
    ots = registro_da_confirmacao.ots_de(registro_da_confirmacao.carimbo_de(registro))
    reserva.autoriza(a, date(2027, 5, 3), registro)
    ots.write_bytes(registro_da_confirmacao.CABECALHO_OTS + b"\x01\x08" + bytes(32))  # outro digest
    with pytest.raises(SystemExit, match="não é o carimbo"):
        reserva.autoriza(a, date(2027, 5, 3), registro)


def test_o_ensaio_nunca_abre_a_reserva() -> None:
    fora = an.Analise("ensaio_errado", an.DESCRICAO, (2024,), ensaio=True)  # a janela de 2024 vai até 2026-04-30
    reserva.autoriza(fora, HOJE)
    errado = an.Analise("ensaio_errado", an.DESCRICAO, (2025,), ensaio=True)
    with pytest.raises(SystemExit, match="não pode abrir dados reservados"):
        reserva.autoriza(errado, date(2040, 1, 1))


def test_confere_recusa_o_que_estiver_fora_da_analise() -> None:
    a = an.ENSAIO["ensaio_intermediaria"]
    reserva.confere_exercicios(["2018", 2019, "2020"], a)
    with pytest.raises(SystemExit, match="exercício fora"):
        reserva.confere_exercicios(["2018", "2021"], a)
    reserva.confere_datas_8k(["2022-04-30"], a)
    with pytest.raises(SystemExit, match="depois de 2022-04-30"):
        reserva.confere_datas_8k(["2022-04-30", "2022-05-01T00:00:00"], a)


def _nomes(caminho: Path) -> tuple[set[str], set[str]]:
    """Os módulos importados e os nomes e atributos usados num arquivo."""
    arvore = ast.parse(caminho.read_text(encoding="utf-8"))
    importados, usados = set(), set()
    for no in ast.walk(arvore):
        if isinstance(no, ast.Import):
            importados |= {a.name for a in no.names}
        elif isinstance(no, ast.ImportFrom):
            importados |= {f"{no.module}.{a.name}" for a in no.names} | {no.module or ""}
        elif isinstance(no, ast.Attribute):
            usados.add(no.attr)
        elif isinstance(no, ast.Name):
            usados.add(no.id)
    return importados, usados


def test_so_a_reserva_e_a_leitura_das_entregas_abrem_dados_e_so_os_downloads_usam_a_rede() -> None:
    """As barreiras do pacote, como as do laboratório: só `reserva.py` (pelas funções congeladas) e `entregas.py` (a
    leitura com a data-limite) abrem os dados americanos; só a reserva chama a leitura das entregas; só `baixar.py`
    (os downloads datados, seção 9.2, item 4) usa a rede, sem abrir nenhum dado, e nenhum outro módulo baixa nada. A
    única exceção é o comando do cálculo (`comando.py`, seção 9.2, item 7), que chama os downloads de `baixar.py` com o
    cliente da SEC depois da reserva: ele só nomeia `baixa`, `busca` e `Cliente` pelos módulos `baixar` e `sec`, não
    importa nenhum módulo de rede e não abre nenhum dado."""
    leituras = {"read_csv", "read_parquet", "read_table", "le_trimestre", "datas_dos_8k", "submissoes", "ZipFile"}
    rede = ("urllib.request", "requests", "http", "httpx", "socket", "ftplib")
    pacote = sorted((RAIZ / "chiocca" / "confirmacao_eua").glob("*.py"))
    assert {p.name for p in pacote} >= {"__init__.py", "analises.py", "entregas.py", "reserva.py", "baixar.py"}
    for p in pacote:
        importados, usados = _nomes(p)
        if p.name == "baixar.py":
            assert importados & {"urllib.request"} and "zipfile" not in importados and not usados & leituras
        else:
            assert not any(m == r or m.startswith(r + ".") for m in importados for r in rede), p.name
            downloads = {"baixa", "busca", "Cliente"} if p.name == "comando.py" else set()
            proibidos = {"urlopen", "baixa", "busca", "Cliente", "baixar_de_novo", "grava_manifesto"} - downloads
            assert not usados & proibidos, p.name
        if p.name not in ("reserva.py", "entregas.py"):
            assert "zipfile" not in importados and not usados & leituras, p.name
            assert "chiocca.confirmacao_eua.entregas" not in importados, p.name
    # no comando, os downloads só pelos módulos baixar e sec, nunca por um nome solto ou importado de outro lugar
    arvore = ast.parse((RAIZ / "chiocca" / "confirmacao_eua" / "comando.py").read_text(encoding="utf-8"))
    nomes = {"baixa", "busca", "Cliente"}
    pelos_modulos = {
        (no.value.id, no.attr)
        for no in ast.walk(arvore)
        if isinstance(no, ast.Attribute) and no.attr in nomes and isinstance(no.value, ast.Name)
    }
    assert pelos_modulos == {("baixar", "baixa"), ("baixar", "busca"), ("baixar", "Cliente"), ("sec", "Cliente")}
    assert not {no.id for no in ast.walk(arvore) if isinstance(no, ast.Name)} & nomes
