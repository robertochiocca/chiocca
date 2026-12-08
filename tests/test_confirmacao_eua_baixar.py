"""Os downloads datados da confirmação dos EUA (rascunho do pré-registro, seção 9.2, item 4) e a conferência de formato
(seção 5, item 3), só com um cliente falso e arquivos sintéticos: nenhum pedido sai para a rede, e nenhum arquivo do
estudo registrado é tocado."""

from __future__ import annotations

import json
import subprocess
import zipfile
from datetime import date
from pathlib import Path
from typing import Any

import pytest

from chiocca.base import RAIZ
from chiocca.confirmacao_eua import analises as an
from chiocca.confirmacao_eua import baixar, calculo, reserva
from chiocca.eua import fsds, itens, sec, taxa
from tests.test_laboratorio_reserva import _sha, _zip_fsds

CSV_DO_FRED = "observation_date,DFF\n2025-01-02,4.33\n2025-01-03,.\n2025-12-31,3.64\n"


NOMES = ("CIK0000000001.json", "CIK0000000001-submissions-001.json")


def _submissions(caminho: Path, nomes: tuple[str, ...] = NOMES) -> Path:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(caminho, "w") as z:
        for nome in nomes:
            z.writestr(nome, json.dumps({"cik": "1", "filings": {"recent": {}}}))
        z.writestr("placeholder.txt", "")  # como no submissions.zip de verdade: a leitura congelada o ignora
    return caminho


class ClienteFalso:
    """No lugar de `sec.Cliente`: grava um arquivo sintético e devolve a linha do manifesto, sem rede."""

    def __init__(self, dia: str, falha: str | None = None) -> None:
        self.dia, self.falha = dia, falha
        self.pedidos: list[str] = []

    def baixar(self, url: str, destino: Path) -> dict[str, Any]:
        self.pedidos.append(url)
        if self.falha and self.falha in url:
            raise RuntimeError(f"{url}: HTTP 404")
        destino.parent.mkdir(parents=True, exist_ok=True)
        if url == itens.URL:
            _submissions(destino)
        else:
            _zip_fsds(destino, [])
        return {"arquivo": destino.name, "url": url, "bytes": destino.stat().st_size, "sha256": _sha(destino),
                "baixado_em_utc": f"{self.dia}T13:00:00Z"}  # fmt: skip


class Ambiente:
    """data/eua/ num diretório temporário, com o registro e o carimbo falsos e os arquivos do estudo registrado."""

    def __init__(self, raiz: Path, registrado: bool = True) -> None:
        self.dados = raiz / "eua"
        self.fsds = self.dados / "fsds"
        self.fsds.mkdir(parents=True)
        self.manifesto = raiz / "confirmacao_eua_manifesto.csv"
        self.registro = raiz / "registro.json"
        if registrado:
            self.registro.write_text("{}", encoding="utf-8")
            self.registro.with_name("registro.json.ots").write_bytes(b"carimbo")
        # os arquivos do estudo registrado, que nada pode tocar
        self.do_estudo = [
            _zip_fsds(self.fsds / "2025q4.zip", []),
            _submissions(self.dados / "edgar" / "submissions.zip"),
        ]
        self.antes = {p: p.read_bytes() for p in self.do_estudo}
        self.buscas: list[str] = []

    def busca(self, url: str) -> str:
        self.buscas.append(url)
        return CSV_DO_FRED

    def baixa(self, a: an.Analise, hoje: date, cliente: ClienteFalso) -> list[dict[str, Any]]:
        return baixar.baixa(a, hoje, cliente, self.busca, self.registro, self.manifesto, self.fsds,
                            agora=lambda: f"{cliente.dia}T13:05:00Z")  # fmt: skip

    def intacto(self) -> bool:
        return all(p.read_bytes() == b for p, b in self.antes.items())


def test_destinos_e_url_da_dff() -> None:
    a = an.ANALISES["leitura_2025"]
    assert baixar.novos_trimestres(a) == ["2026q1", "2026q2"]  # os de 2025 já foram baixados
    d = baixar.destinos(a)
    assert d.submissions == sec.DADOS / "confirmacao" / "leitura_2025" / "submissions.zip" != itens.ARQUIVO
    assert d.dff == sec.DADOS / "confirmacao" / "leitura_2025" / "dff.csv" != taxa.ARQUIVO
    assert list(d.trimestres.values()) == [fsds.PASTA / "2026q1.zip", fsds.PASTA / "2026q2.zip"]
    final = an.ANALISES["final"]
    assert baixar.novos_trimestres(final)[0] == "2026q1" and baixar.novos_trimestres(final)[-1] == "2030q2"
    assert baixar.url_da_dff(final).endswith("id=DFF&cosd=2009-01-01&coed=2029-12-31")
    for e in an.ENSAIO.values():
        assert baixar.novos_trimestres(e) == []  # o ensaio só usa os 68 trimestres já baixados


def test_recusa_antes_de_qualquer_pedido(tmp_path: Path) -> None:
    sem = Ambiente(tmp_path / "sem", registrado=False)
    for nome in ("leitura_2025", "intermediaria", "final"):
        a = an.ANALISES[nome]
        cliente = ClienteFalso("2040-01-01")
        with pytest.raises(SystemExit, match="registrados e carimbados"):
            sem.baixa(a, date(2040, 1, 1), cliente)
        assert cliente.pedidos == [] and sem.buscas == []
    com = Ambiente(tmp_path / "com")
    for nome in ("leitura_2025", "intermediaria", "final"):
        a = an.ANALISES[nome]
        cliente = ClienteFalso("2027-05-02")
        dia_antes = date.fromordinal(a.data_do_calculo.toordinal() - 1)
        with pytest.raises(SystemExit, match=f"a partir de {a.data_do_calculo}"):
            com.baixa(a, dia_antes, cliente)
        assert cliente.pedidos == [] and com.buscas == []
    for e in an.ENSAIO.values():
        cliente = ClienteFalso("2040-01-01")
        with pytest.raises(SystemExit, match="o ensaio .* não baixa nada"):
            com.baixa(e, date(2040, 1, 1), cliente)
        assert cliente.pedidos == []
    assert not com.manifesto.exists() and not (com.dados / "confirmacao").exists()
    assert sem.intacto() and com.intacto()
    assert not reserva.REGISTRO.exists() and not reserva.MANIFESTO_DA_CONFIRMACAO.exists()  # nada baixado até hoje


def test_baixa_no_dia_so_os_trimestres_novos_e_o_proprio_submissions_e_dff(tmp_path: Path) -> None:
    amb = Ambiente(tmp_path)
    a = an.ANALISES["leitura_2025"]
    cliente = ClienteFalso("2027-05-03")
    linhas = amb.baixa(a, date(2027, 5, 3), cliente)
    assert cliente.pedidos == [fsds.URL.format(t="2026q1"), fsds.URL.format(t="2026q2"), itens.URL]
    assert amb.buscas == [baixar.url_da_dff(a)]
    nomes = ["fsds/2026q1.zip", "fsds/2026q2.zip", "confirmacao/leitura_2025/submissions.zip",
             "confirmacao/leitura_2025/dff.csv"]  # fmt: skip
    assert [x["arquivo"] for x in linhas] == nomes
    no_manifesto = {x["arquivo"]: x for x in sec.le_manifesto(amb.manifesto)}
    assert sorted(no_manifesto) == sorted(nomes)
    for nome in nomes:
        assert no_manifesto[nome]["sha256"] == _sha(amb.dados / nome)
    dff = amb.dados / "confirmacao" / "leitura_2025" / "dff.csv"
    assert (
        dff.read_text(encoding="utf-8")
        == taxa.converte(CSV_DO_FRED)
        == "data,valor\n2025-01-02,4.33\n2025-12-31,3.64\n"
    )
    assert amb.intacto()  # o 2025q4 e o submissions.zip do estudo registrado ficam como estão


def test_a_analise_seguinte_reaproveita_os_trimestres_ja_baixados(tmp_path: Path) -> None:
    amb = Ambiente(tmp_path)
    amb.baixa(an.ANALISES["leitura_2025"], date(2027, 5, 3), ClienteFalso("2027-05-03"))
    cliente = ClienteFalso("2028-05-01")
    linhas = amb.baixa(an.ANALISES["leitura_2026"], date(2028, 5, 1), cliente)
    trimestres = [fsds.URL.format(t=t) for t in ("2026q3", "2026q4", "2027q1", "2027q2")]
    assert cliente.pedidos == [*trimestres, itens.URL]  # o 2026q1 e o 2026q2 já estão no manifesto
    assert {x["arquivo"] for x in linhas} >= {
        "confirmacao/leitura_2026/submissions.zip",
        "confirmacao/leitura_2026/dff.csv",
    }
    # um trimestre na pasta sem a linha do manifesto (ou com outro SHA-256) não é aceito nem baixado por cima
    _zip_fsds(amb.fsds / "2027q3.zip", [("x", "1", "10-K", "20271231")])
    with pytest.raises(SystemExit, match="sem o SHA-256 do manifesto"):
        amb.baixa(an.ANALISES["intermediaria"], date(2029, 5, 1), ClienteFalso("2029-05-01"))
    assert amb.intacto()


def test_download_que_falha_deixa_os_anteriores_no_manifesto_e_o_cálculo_espera(tmp_path: Path) -> None:
    amb = Ambiente(tmp_path)
    a = an.ANALISES["leitura_2025"]
    with pytest.raises(RuntimeError, match="HTTP 404"):  # o 2026q2 ainda não publicado (seção 5, item 5)
        amb.baixa(a, date(2027, 5, 3), ClienteFalso("2027-05-03", falha="2026q2"))
    assert [x["arquivo"] for x in sec.le_manifesto(amb.manifesto)] == ["fsds/2026q1.zip"]
    cliente = ClienteFalso("2027-05-10")
    amb.baixa(a, date(2027, 5, 10), cliente)  # dias depois, só o que faltou, e o submissions.zip e a DFF desse dia
    assert cliente.pedidos == [fsds.URL.format(t="2026q2"), itens.URL]
    # baixados num dia, recusados no outro: um download novo por cima seria um desvio (seção 6)
    depois = ClienteFalso("2027-05-11")
    with pytest.raises(SystemExit, match="outro dia"):
        amb.baixa(a, date(2027, 5, 11), depois)
    assert depois.pedidos == [] and amb.intacto()


def test_confere_do_dia_antes_do_calculo(tmp_path: Path) -> None:
    amb = Ambiente(tmp_path)
    a, hoje = an.ANALISES["leitura_2025"], date(2027, 5, 3)
    d = baixar.destinos(a, amb.fsds)

    def confere(dia: date = hoje, submissions: Path = d.submissions) -> dict[str, Any]:
        return baixar.confere_do_dia(a, dia, submissions, d.dff, amb.manifesto, amb.fsds)

    with pytest.raises(SystemExit, match="ainda não foi baixado"):
        confere()
    amb.baixa(a, hoje, ClienteFalso("2027-05-03"))
    formato = confere()
    assert formato["submissions.zip"] == {"json": 2, "principais": 1} and set(formato) >= {"2026q1.zip", "2026q2.zip"}
    with pytest.raises(SystemExit, match="lê só o submissions.zip e a DFF baixados para ela"):
        confere(submissions=amb.dados / "edgar" / "submissions.zip")  # o do estudo registrado, nunca
    with pytest.raises(SystemExit, match="outro dia"):
        confere(dia=date(2027, 5, 4))
    _zip_fsds(d.trimestres["2026q2"], [("x", "1", "10-K", "20251231")])  # outro conteúdo, outro SHA-256
    with pytest.raises(SystemExit, match="sem o SHA-256 do manifesto"):
        confere()


def test_conferencia_de_formato_so_com_nomes_e_cabecalhos(tmp_path: Path) -> None:
    bom = _zip_fsds(tmp_path / "2026q1.zip", [])
    sub = _submissions(tmp_path / "submissions.zip")
    assert reserva.confere_formato([bom], sub)["2026q1.zip"] == ["num.txt", "pre.txt", "sub.txt"]
    sem_num = tmp_path / "2026q2.zip"
    with zipfile.ZipFile(sem_num, "w") as z, zipfile.ZipFile(bom) as b:
        for nome in ("sub.txt", "pre.txt"):
            z.writestr(nome, b.read(nome))
    with pytest.raises(SystemExit, match="falta num.txt"):
        reserva.confere_formato([sem_num], sub)
    outra_coluna = tmp_path / "2026q3.zip"
    with zipfile.ZipFile(outra_coluna, "w") as z, zipfile.ZipFile(bom) as b:
        z.writestr("sub.txt", b.read("sub.txt").replace(b"period", b"periodo"))
        for nome in ("num.txt", "pre.txt"):
            z.writestr(nome, b.read(nome))
    with pytest.raises(SystemExit, match=r"emenda de formato.*faltam as colunas \['period'\]"):
        reserva.confere_formato([outra_coluna], sub)
    for nomes in (("cik1.json",), ("CIK0000000001-submissions-001.json",)):  # outro nome; nenhum arquivo principal
        with pytest.raises(SystemExit, match="nomes fora do formato"):
            reserva.confere_formato([], _submissions(tmp_path / "s.zip", nomes))


LOCAL = (fsds.PASTA / "2025q4.zip", itens.ARQUIVO)


@pytest.mark.skipif(not all(p.exists() for p in LOCAL), reason="sem os arquivos já baixados (fora do CI)")
def test_conferencia_de_formato_passa_nos_arquivos_ja_baixados() -> None:
    """Fora do CI: o formato de hoje passa na conferência (só nomes e cabeçalhos, nenhuma linha de dados)."""
    formato = reserva.confere_formato([LOCAL[0]], LOCAL[1])
    assert formato["submissions.zip"]["principais"] > 0


def test_shas_dos_trimestres_pelos_dois_manifestos(tmp_path: Path) -> None:
    a = an.ANALISES["leitura_2025"]
    estudo_m, conf_m = tmp_path / "estudo.csv", tmp_path / "conf.csv"

    def linhas(caminho: Path, trimestres: list[str]) -> None:
        caminho.unlink(missing_ok=True)
        sec.grava_manifesto([{"arquivo": f"fsds/{t}.zip", "url": "u", "bytes": 1, "sha256": t * 10,
                              "baixado_em_utc": "x"} for t in trimestres], caminho)  # fmt: skip

    linhas(estudo_m, [t for t in a.trimestres if t <= "2025q4"])
    linhas(conf_m, ["2026q1", "2026q2"])
    shas = reserva.shas_dos_trimestres(a, estudo_m, conf_m)
    assert list(shas) == list(a.trimestres) and shas["2026q2"] == "2026q2" * 10
    linhas(conf_m, ["2026q1"])
    with pytest.raises(SystemExit, match="fora do manifesto"):
        reserva.shas_dos_trimestres(a, estudo_m, conf_m)
    linhas(conf_m, ["2025q4", "2026q1", "2026q2"])
    with pytest.raises(SystemExit, match="manifesto errado"):
        reserva.shas_dos_trimestres(a, estudo_m, conf_m)
    linhas(conf_m, ["2026q2"])
    linhas(estudo_m, [*[t for t in a.trimestres if t <= "2025q4"], "2026q1"])
    with pytest.raises(SystemExit, match="manifesto errado"):
        reserva.shas_dos_trimestres(a, estudo_m, conf_m)


def test_calcula_de_verdade_confere_os_downloads_depois_da_reserva(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    amb = Ambiente(tmp_path)
    travas: list[Path] = []  # a trava dos 68 trimestres tem teste próprio; aqui só se confere que vem antes

    def trava(pasta: Path, manifesto: Path) -> int:
        travas.append(pasta)
        return 68

    monkeypatch.setattr(reserva, "confere_trimestres_do_estudo", trava)
    a, hoje = an.ANALISES["leitura_2025"], date(2027, 5, 3)
    d = baixar.destinos(a, amb.fsds)
    opcoes: dict[str, Any] = {"pasta": amb.fsds, "manifesto": tmp_path / "estudo.csv", "registro": amb.registro,
                              "confirmacao": amb.manifesto}  # fmt: skip
    with pytest.raises(SystemExit, match="lê só o submissions.zip"):
        calculo.calcula(a, hoje, itens.ARQUIVO, taxa.ARQUIVO, **opcoes)  # os arquivos do estudo registrado, nunca
    with pytest.raises(SystemExit, match="ainda não foi baixado"):
        calculo.calcula(a, hoje, d.submissions, d.dff, **opcoes)
    assert travas == [amb.fsds, amb.fsds]
    with pytest.raises(SystemExit, match="registrados e carimbados"):  # a reserva vem antes de tudo, até da trava
        calculo.calcula(a, hoje, d.submissions, d.dff, **(opcoes | {"registro": tmp_path / "outro.json"}))
    assert len(travas) == 2


def test_trava_dos_68_trimestres_do_estudo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Decisão de 08/12/2026: antes de cada análise, o SHA-256 de cada um dos 68 trimestres até 2025q4 é conferido
    contra o manifesto do estudo; se algum faltar ou não bater, o cálculo para (e vai para os desvios)."""
    assert len(fsds.TRIMESTRES) == 68 and fsds.TRIMESTRES[0] == "2009q1" and fsds.TRIMESTRES[-1] == "2025q4"
    pasta = tmp_path / "eua" / "fsds"
    pasta.mkdir(parents=True)
    linhas = []
    for t in fsds.TRIMESTRES:
        (pasta / f"{t}.zip").write_bytes(t.encode())
        linhas.append({"arquivo": f"fsds/{t}.zip", "url": fsds.URL.format(t=t), "bytes": 6,
                       "sha256": _sha(pasta / f"{t}.zip"), "baixado_em_utc": "2026-11-24T00:00:00Z"})  # fmt: skip
    manifesto = tmp_path / "estudo.csv"
    sec.grava_manifesto(linhas, manifesto)
    assert reserva.confere_trimestres_do_estudo(pasta, manifesto) == 68
    (pasta / "2013q2.zip").write_bytes(b"outro")  # um arquivo trocado
    with pytest.raises(SystemExit, match="1 dos 68 trimestres até 2025q4 não batem .*2013q2.*desvios"):
        reserva.confere_trimestres_do_estudo(pasta, manifesto)
    (pasta / "2013q2.zip").write_bytes(b"2013q2")
    (pasta / "2025q4.zip").unlink()  # um arquivo que falta
    with pytest.raises(SystemExit, match="2025q4"):
        reserva.confere_trimestres_do_estudo(pasta, manifesto)
    (pasta / "2025q4.zip").write_bytes(b"2025q4")
    sec.grava_manifesto([x for x in linhas if x["arquivo"] != "fsds/2009q1.zip"], tmp_path / "curto.csv")
    with pytest.raises(SystemExit, match="2009q1"):  # fora do manifesto
        reserva.confere_trimestres_do_estudo(pasta, tmp_path / "curto.csv")
    with pytest.raises(SystemExit, match="68 dos 68"):  # sem manifesto
        reserva.confere_trimestres_do_estudo(pasta, tmp_path / "nenhum.csv")
    # e o cálculo de qualquer análise, o ensaio inclusive, para na trava, antes de ler qualquer trimestre
    monkeypatch.setattr(reserva, "le_fsds", lambda *_: pytest.fail("leu os trimestres antes da trava"))
    (pasta / "2013q2.zip").write_bytes(b"outro")
    with pytest.raises(SystemExit, match="não batem"):
        calculo.calcula(an.ENSAIO["ensaio_final"], date(2026, 12, 8), tmp_path / "s.zip", tmp_path / "d.csv",
                        pasta=pasta, manifesto=manifesto)  # fmt: skip


def test_so_a_dff_de_cada_analise_entra_no_git(tmp_path: Path) -> None:
    """Decisão de 08/12/2026: a DFF de cada análise é versionada, como a do estudo (data/eua/confirmacao/<análise>/
    dff.csv), com o manifesto; o resto de data/eua/ (os trimestres, o submissions.zip de cada análise) fica fora do Git.
    Conferido com o .gitignore do repositório num repositório temporário (no clone, data/eua/ pode ser um link)."""
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    (tmp_path / ".gitignore").write_bytes((RAIZ / ".gitignore").read_bytes())
    fora = [
        "data/eua/fsds/2026q1.zip",
        "data/eua/edgar/submissions.zip",
        "data/eua/confirmacao/final/submissions.zip",
        "data/eua/confirmacao/leitura_2025/outro.csv",
        "data/eua/confirmacao/solto.csv",
        "data/eua/taxa.csv",
    ]
    dentro = ["data/eua/confirmacao/leitura_2025/dff.csv", "data/eua/confirmacao/final/dff.csv",
              "data/confirmacao_eua_manifesto.csv", "data/eua_manifesto.csv", "data/eua_dff.csv"]  # fmt: skip
    for nome in fora + dentro:
        (tmp_path / nome).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / nome).write_text("x", encoding="utf-8")
    r = subprocess.run(["git", "-C", str(tmp_path), "status", "--porcelain", "--untracked-files=all"],
                       capture_output=True, text=True, check=True)  # fmt: skip
    vistos = {linha[3:] for linha in r.stdout.splitlines()}
    assert vistos == set(dentro) | {".gitignore"}
    for a in an.ANALISES.values():
        assert baixar.destinos(a).dff.relative_to(RAIZ).as_posix() == f"data/eua/confirmacao/{a.nome}/dff.csv"
