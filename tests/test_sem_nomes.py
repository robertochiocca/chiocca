"""As versões sem nomes (BR-19, opção A): a regra cobre o que a varredura achou, a geração só esvazia as colunas da
regra, no mesmo formato, e a cadeia original -> script -> versão sem nomes fecha. Dados sintéticos, salvo a cobertura
(a varredura registrada) e a cadeia (o inventário dos dados brutos)."""

from __future__ import annotations

import csv
import io
import json
import subprocess
import zipfile
from fnmatch import fnmatchcase
from pathlib import Path

import pytest

from chiocca import inventario_dados_brutos as inv_mod
from chiocca import sem_nomes as sn
from chiocca import varredura_itr

RAIZ = Path(__file__).resolve().parents[1]
SINAIS = ("nome_conhecido", "cpf", "email", "telefone", "crc")


def _cad(linhas: list[list[str]]) -> bytes:
    cab = ["CNPJ_CIA", "DENOM_SOCIAL", "CD_CVM", "SIT", "SETOR_ATIV", "LOGRADOURO", "RESP", "EMAIL_RESP", "AUDITOR"]
    return ("\r\n".join(";".join(x) for x in [cab, *linhas]) + "\r\n").encode("latin1")


def _zip(membros: dict[str, bytes]) -> bytes:
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        for nome, dados in membros.items():
            info = zipfile.ZipInfo(nome, date_time=(2024, 5, 6, 7, 8, 10))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, dados)
    return b.getvalue()


def test_a_regra_cobre_as_colunas_de_pessoa_e_os_sinais_da_varredura() -> None:
    """Toda coluna de pessoa e toda coluna de texto livre com sinal (nome conhecido, CPF, e-mail, telefone ou CRC) que a
    varredura de 21/12/2026 achou na DFP, no FCA e no cadastro está na regra, fora o falso positivo conferido à mão."""
    varredura = json.loads((RAIZ / "docs/auditoria/varredura_de_nomes.json").read_text(encoding="utf-8"))
    achadas: dict[str, set[str]] = {}
    for arquivo in varredura["dados_cvm"]:
        for t in arquivo.get("tabelas", []):
            if not t["tabela"].startswith(("cad_", "dfp_", "fca_")):
                continue
            cols = achadas.setdefault(t["tabela"], set())
            cols.update(c["coluna"] for c in t["colunas_de_pessoa"])
            cols.update(c["coluna"] for c in t["texto_livre"] if any(c[k] for k in SINAIS))
    assert {"cad_cia_aberta", "dfp_cia_aberta_parecer", "fca_cia_aberta_dri"} <= set(achadas)
    for tabela, cols in achadas.items():
        falsos = {c for padrao, cs in sn.FALSOS_POSITIVOS.items() if fnmatchcase(tabela, padrao) for c in cs}
        assert cols - falsos <= set(sn.REGRA.get(tabela, ())), tabela
    # os logradouros todos, inclusive o do escriturador (sem sinal na varredura)
    for tabela in ("dri", "departamento_acionistas", "endereco", "escriturador"):
        assert "Logradouro" in sn.REGRA[f"fca_cia_aberta_{tabela}"]
    assert {"LOGRADOURO", "LOGRADOURO_RESP"} <= set(sn.REGRA["cad_cia_aberta"])


def test_a_regra_cobre_os_sinais_da_varredura_do_itr() -> None:
    """O mesmo para o ITR, na varredura de 25/12/2026, feita antes de a versão sem nomes ir para o público: todo sinal
    está no texto do relatório do auditor (vazio) ou no nome das contas (só o das padronizadas fica). A varredura lê só
    as linhas entregues até 31/12/2024; a regra vale para todas, também as que ela não leu."""
    d = json.loads((RAIZ / varredura_itr.JSON).read_text(encoding="utf-8"))
    assert [x["arquivo"] for x in d["arquivos"]] == [f"itr_cia_aberta_{a}.zip" for a in range(2011, 2024)]
    com_sinal = {(c["tabela"], c["coluna"]) for c in d["colunas"] if any(c[k] for k in SINAIS)}
    assert ("itr_cia_aberta_parecer", "TXT_PARECER_DECL") in com_sinal
    for tabela, coluna in com_sinal:
        por_linha = {r[0] for padrao, r in sn.REGRA_POR_LINHA.items() if fnmatchcase(tabela, padrao)}
        assert coluna in set(sn.REGRA.get(tabela, ())) | por_linha, (tabela, coluna)
    # o que decidiu a regra por linha: há nome conhecido no nome de uma conta
    assert sum(c["nome_conhecido"] for c in d["colunas"] if c["coluna"] == "DS_CONTA") > 0
    assert set(d) == {"o_que_e", "gerado_por", "data", "nomes_conhecidos", "linhas", "arquivos", "colunas"}


def test_a_varredura_do_itr_so_leva_contagens(tmp_path: Path) -> None:
    cab = b"CNPJ_CIA;DT_REFER;VERSAO;DENOM_CIA;CD_CVM;CATEG_DOC;ID_DOC;DT_RECEB;LINK_DOC\r\n"
    indice = cab + (b"1;2013-03-31;1;CIA FICTICIA;1;ITR;10;2013-05-10;x\r\n"
                    b"2;2013-03-31;2;CIA TARDIA;2;ITR;11;2025-02-01;x\r\n")  # fmt: skip
    contas = b"CNPJ_CIA;DT_REFER;VERSAO;DENOM_CIA;CD_CVM;CD_CONTA;DS_CONTA;VL_CONTA;ST_CONTA_FIXA\r\n" + (
        b"1;2013-03-31;1;CIA FICTICIA;1;2.03;Patrim\xf4nio L\xedquido;10;S\r\n"
        b"1;2013-03-31;1;CIA FICTICIA;1;2.02.09;M\xfatuo Pessoa Inventada Ficticia;3;N\r\n"
        b"2;2013-03-31;2;CIA TARDIA;2;2.02.09;M\xfatuo Pessoa Inventada Ficticia;3;N\r\n")  # fmt: skip
    z = tmp_path / "itr_cia_aberta_2013.zip"
    z.write_bytes(_zip({"itr_cia_aberta_2013.csv": indice, "itr_cia_aberta_BPP_ind_2013.csv": contas}))
    nomes = varredura_itr.varredura_de_nomes.Nomes([("PESSOA", "INVENTADA", "FICTICIA")])
    linhas, colunas = varredura_itr.varre(z, 2013, nomes)
    assert linhas == 3  # uma do índice e duas de contas: o documento entregue depois de 31/12/2024 não é lido
    alvo = [c for c in colunas if c["coluna"] == "DS_CONTA"]
    assert [(c["tabela"], c["nome_conhecido"], c["cpf"]) for c in alvo] == [("itr_cia_aberta_BPP_ind", 1, 0)]
    assert "INVENTADA" not in json.dumps(colunas).upper()


def test_esvazia_so_as_colunas_da_regra_no_mesmo_formato() -> None:
    bruto = _cad([["1", "CIA A", "10", "ATIVO", "Energia", "RUA X 1", "Fulano", "a@b.c", ""],
                  ["2", "CIA B", "20", "CANCELADA", "", "", "", "", "FIRMA"]])  # fmt: skip
    novo, cont = sn.esvazia(bruto, sn.REGRA["cad_cia_aberta"], "cad_cia_aberta.csv")
    assert novo == _cad([["1", "CIA A", "10", "ATIVO", "Energia", "", "", "", ""],
                         ["2", "CIA B", "20", "CANCELADA", "", "", "", "", ""]])  # fmt: skip
    assert cont == {"LOGRADOURO": 1, "RESP": 1, "EMAIL_RESP": 1, "AUDITOR": 1}
    assert novo.count(b"\r\n") == bruto.count(b"\r\n")
    with pytest.raises(sn.ArquivoForaDoFormato):
        sn.esvazia(bruto + b"3;a;b\r\n", sn.REGRA["cad_cia_aberta"])


def test_zip_mesmos_membros_ordem_data_e_bytes_fora_da_regra() -> None:
    parecer = (
        b"CNPJ_CIA;DT_REFER;VERSAO;DENOM_CIA;TP_RELAT_AUD;TP_PARECER_DECL;NUM_ITEM_PARECER_DECL;TXT_PARECER_DECL\r\n"
    )
    parecer += b"1;2023-12-31;1;CIA;x;y;1;assinado por Fulano\r\n"
    bpa = b"CNPJ_CIA;CD_CONTA;DS_CONTA;VL_CONTA\r\n1;1;Ativo Total;10\r\n"
    original = _zip({"dfp_cia_aberta_BPA_con_2023.csv": bpa, "dfp_cia_aberta_parecer_2023.csv": parecer})
    novo, relato = sn.sem_nomes("dfp_cia_aberta_2023.zip", original)
    assert sn.sem_nomes("dfp_cia_aberta_2023.zip", original)[0] == novo  # determinística
    assert relato == {"dfp_cia_aberta_parecer": {"TXT_PARECER_DECL": 1}}
    with zipfile.ZipFile(io.BytesIO(original)) as a, zipfile.ZipFile(io.BytesIO(novo)) as b:
        assert [(i.filename, i.date_time, i.compress_type) for i in a.infolist()] == [
            (i.filename, i.date_time, i.compress_type) for i in b.infolist()]  # fmt: skip
        assert b.read("dfp_cia_aberta_BPA_con_2023.csv") == bpa
        assert b.read("dfp_cia_aberta_parecer_2023.csv").endswith(b";1;CIA;x;y;1;\r\n")
    tabelas = sn.confere("dfp_cia_aberta_2023.zip", original, novo)
    assert tabelas["dfp_cia_aberta_parecer"]["vazias"] == ["TXT_PARECER_DECL"]


CAB_ITR = b"CNPJ_CIA;DT_REFER;CD_CONTA;DS_CONTA;VL_CONTA;ST_CONTA_FIXA\r\n"


def test_nas_contas_do_itr_so_fica_o_nome_das_padronizadas() -> None:
    """A varredura de 25/12/2026 achou nome de pessoa no nome de uma conta escrita pela companhia (ITR de 2013): na
    versão pública do ITR, o nome da conta só fica nas padronizadas da CVM (ST_CONTA_FIXA = S)."""
    contas = CAB_ITR + (b"1;2013-03-31;2.03;Patrim\xf4nio L\xedquido;10;S\r\n"
                        b'1;2013-03-31;2.02.09;Mutuo "PESSOA FICTICIA;3;N\r\n'
                        b"1;2013-03-31;2.02.10;;0;N\r\n")  # fmt: skip
    capital = b"CNPJ_CIA;DT_REFER;QT_ACAO_TOTAL_TESOURO\r\n1;2013-03-31;5\r\n"
    membros = {"itr_cia_aberta_BPP_ind_2013.csv": contas, "itr_cia_aberta_composicao_capital_2013.csv": capital}
    original = _zip(membros)
    novo, relato = sn.sem_nomes("itr_cia_aberta_2013.zip", original)
    assert relato == {"itr_cia_aberta_BPP_ind": {"DS_CONTA": 1}}
    with zipfile.ZipFile(io.BytesIO(novo)) as z:
        assert z.read("itr_cia_aberta_BPP_ind_2013.csv") == CAB_ITR + (
            b"1;2013-03-31;2.03;Patrim\xf4nio L\xedquido;10;S\r\n1;2013-03-31;2.02.09;;3;N\r\n"
            b"1;2013-03-31;2.02.10;;0;N\r\n")  # fmt: skip
        assert z.read("itr_cia_aberta_composicao_capital_2013.csv") == capital
    tabelas = sn.confere("itr_cia_aberta_2013.zip", original, novo)
    assert tabelas == {"itr_cia_aberta_BPP_ind": {"linhas": 3, "colunas": 6, "vazias": ["DS_CONTA"]}}
    # a conferência para se o nome ficar numa conta da companhia, se sair de uma padronizada ou se outro campo mudar
    ficou = _zip({**membros, "itr_cia_aberta_BPP_ind_2013.csv": contas})
    saiu = _zip({**membros, "itr_cia_aberta_BPP_ind_2013.csv": CAB_ITR + (
        b"1;2013-03-31;2.03;;10;S\r\n1;2013-03-31;2.02.09;;3;N\r\n1;2013-03-31;2.02.10;;0;N\r\n")})  # fmt: skip
    mudou = _zip({**membros, "itr_cia_aberta_BPP_ind_2013.csv": CAB_ITR + (
        b"1;2013-03-31;2.03;Patrim\xf4nio L\xedquido;11;S\r\n1;2013-03-31;2.02.09;;3;N\r\n"
        b"1;2013-03-31;2.02.10;;0;N\r\n")})  # fmt: skip
    for errado in (ficou, saiu, mudou):
        with pytest.raises(AssertionError, match="a linha"):
            sn.confere("itr_cia_aberta_2013.zip", original, errado)
    # a DFP, que o estudo 1 lê, continua com o nome de todas as contas (conferido na varredura de 21/12/2026)
    dfp = _zip({"dfp_cia_aberta_BPP_ind_2013.csv": contas})
    assert sn.sem_nomes("dfp_cia_aberta_2013.zip", dfp)[1] == {}


def test_confere_para_se_uma_coluna_fora_da_regra_mudar() -> None:
    bruto = _cad([["1", "CIA A", "10", "ATIVO", "Energia", "RUA X 1", "Fulano", "a@b.c", ""]])
    errado = _cad([["1", "CIA A", "11", "ATIVO", "Energia", "", "", "", ""]])
    with pytest.raises(AssertionError, match="fora da regra"):
        sn.confere("cad_cia_aberta.csv", bruto, errado)
    with pytest.raises(sn.ArquivoForaDoFormato):
        sn.sem_nomes("fre_cia_aberta_2020.zip", b"")  # o FRE não tem versão sem nomes


def test_o_que_tem_pessoa_e_onde_fica() -> None:
    assert sn.com_pessoa("brutos/2026-11-23/fre_cia_aberta_2020.zip")
    assert sn.com_pessoa("cvm/dados-abertos/itr/2026-12-25/itr_cia_aberta_2011.zip")
    assert not sn.com_pessoa("cvm/sem-nomes/itr/2026-12-25/itr_cia_aberta_2011.zip")
    assert sn.com_pessoa("cvm/enet/textos/2026-12-21/enet_5157_relatorio.txt")
    assert sn.com_pessoa("brutos/2026-12-14/resol080consolid.docx")
    assert not sn.com_pessoa("brutos/2026-11-23/fca_cia_aberta.zip")  # o dicionário do FCA
    assert not sn.com_pessoa("brutos/2026-11-23/meta_cad_cia_aberta.txt")
    assert not sn.com_pessoa("brutos/2026-11-23/enet/4728_con.csv")
    assert (
        sn.no_privado("brutos/2026-11-23/cad_cia_aberta.csv")
        == "cvm/dados-abertos/cadastro/2026-11-23/cad_cia_aberta.csv"
    )
    assert sn.no_privado("brutos/2026-12-15/enet_112049_relatorio.txt") == (
        "cvm/enet-textos/2026-12-15/enet_112049_relatorio.txt")  # fmt: skip
    assert sn.no_privado("brutos/2026-12-14/resol080consolid.docx") == "cvm/legislacao/2026-12-14/resol080consolid.docx"
    assert sn.caminho_sem_nomes("dfp_cia_aberta_2010.zip", "2026-12-22") == (
        "cvm/sem-nomes/dfp/2026-12-22/dfp_cia_aberta_2010.zip")  # fmt: skip
    assert sn.no_privado("cvm/dados-abertos/itr/2026-12-25/itr_cia_aberta_2011.zip") == (
        "cvm/dados-abertos/itr/2026-12-25/itr_cia_aberta_2011.zip")  # fmt: skip
    assert sn.REGRA["itr_cia_aberta_parecer"] == sn.REGRA["dfp_cia_aberta_parecer"] == ("TXT_PARECER_DECL",)


def _git(pasta: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(pasta), *args], capture_output=True, text=True, check=True).stdout


def test_guardar_e_apagar_num_branch_sintetico(tmp_path: Path) -> None:
    """guardar copia para o privado (SHA-256 conferido) e gera a versão sem nomes; apagar só tira do branch o que já
    está no privado, com git rm, sem commit e sem tocar no resto."""
    db, priv = tmp_path / "dados-brutos", tmp_path / "privados"
    db.mkdir()
    priv.mkdir()
    cad = _cad([["1", "CIA A", "10", "ATIVO", "Energia", "RUA X 1", "Fulano", "a@b.c", ""]])
    arquivos = {"brutos/2026-11-23/cad_cia_aberta.csv": cad, "brutos/2026-11-23/fre_cia_aberta_2020.zip": b"fre",
                "brutos/2026-11-23/meta_cad_cia_aberta.txt": b"meta"}  # fmt: skip
    linhas = []
    for caminho, b in arquivos.items():
        (db / caminho).parent.mkdir(parents=True, exist_ok=True)
        (db / caminho).write_bytes(b)
        linhas.append({"caminho": caminho, "arquivo": Path(caminho).name, "url": "u", "baixado_em_utc": "t",
                       "bytes": len(b), "sha256": sn.sha256(b), "onde": "dados-brutos"})  # fmt: skip
    with (db / "manifesto.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(sn.COLUNAS_DO_MANIFESTO), lineterminator="\n")
        w.writeheader()
        w.writerows(linhas)
    _git(db, "init", "-q")
    _git(db, "add", "-A")
    _git(db, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "x")
    entradas = [{"arquivo": "cad_cia_aberta.csv", "caminho": "brutos/2026-11-23/cad_cia_aberta.csv",
                 "sha256": sn.sha256(cad)}]  # fmt: skip
    with pytest.raises(SystemExit, match="sem a linha do privado"):
        sn.apagar(db, priv)  # nada sai antes da cópia no privado
    with pytest.raises(SystemExit, match="do dia em que é gerada"):
        sn.guardar(db, priv, "2026-12-21", entradas, agora="2026-12-22T10:00:00Z")
    c = sn.guardar(db, priv, "2026-12-22", entradas, agora="2026-12-22T10:00:00Z")
    assert sorted(x["privado"] for x in c["copiados"]) == [
        "cvm/dados-abertos/cadastro/2026-11-23/cad_cia_aberta.csv",
        "cvm/dados-abertos/fre/2026-11-23/fre_cia_aberta_2020.zip",
    ]
    assert (priv / "cvm/dados-abertos/fre/2026-11-23/fre_cia_aberta_2020.zip").read_bytes() == b"fre"
    [elo] = c["cadeia"]
    novo = (db / "cvm/sem-nomes/cadastro/2026-12-22/cad_cia_aberta.csv").read_bytes()
    assert elo["sem_nomes"]["sha256"] == sn.sha256(novo) and b"Fulano" not in novo
    assert elo["original"] == {"sha256": sn.sha256(cad), "bytes": len(cad),
                               "dados_brutos": "brutos/2026-11-23/cad_cia_aberta.csv",
                               "privado": "cvm/dados-abertos/cadastro/2026-11-23/cad_cia_aberta.csv"}  # fmt: skip
    assert c["script"] == sn.script()
    n = len(sn._manifesto(db))
    assert (
        sn.guardar(db, priv, "2026-12-22", entradas, agora="2026-12-22T11:00:00Z")["cadeia"] == c["cadeia"]
    )  # de novo: nada repetido
    assert len(sn._manifesto(db)) == n == 3 + 2 + 1
    saem = sn.apagar(db, priv)
    assert sorted(s["caminho"] for s in saem) == ["brutos/2026-11-23/cad_cia_aberta.csv",
                                                 "brutos/2026-11-23/fre_cia_aberta_2020.zip"]  # fmt: skip
    assert not (db / "brutos/2026-11-23/fre_cia_aberta_2020.zip").exists()
    assert (db / "brutos/2026-11-23/meta_cad_cia_aberta.txt").exists()
    assert "D  brutos/2026-11-23/fre_cia_aberta_2020.zip" in _git(db, "status", "--porcelain")


def test_a_cadeia_do_inventario_fecha() -> None:
    """Cada versão sem nomes do inventário: o original é a entrada registrada do estudo 1, o script é este (pelo
    SHA-256) e a versão sem nomes está no manifesto do dados-brutos com o mesmo SHA-256."""
    inv = inv_mod.le_inventario()
    if "sem_nomes" not in inv:
        pytest.skip("a cadeia ainda não está no inventário")
    sem = inv["sem_nomes"]
    # o script da geração: o de agora ou, se mudou depois, um que está no histórico do repositório
    assert sem["script"] == sn.script() or sem["script"]["sha256"] in inv_mod.historico()
    entradas = json.loads((RAIZ / sn.ESTUDO_1).read_text(encoding="utf-8"))["entradas"]
    assert [e["arquivo"] for e in sem["cadeia"]] == [e["arquivo"] for e in entradas]
    no_branch = {(r["caminho"], r["sha256"]) for r in inv_mod.manifesto_dados_brutos() if r["onde"] == "dados-brutos"}
    for elo, e in zip(sem["cadeia"], entradas, strict=True):
        assert elo["original"]["sha256"] == e["sha256"] and elo["original"]["dados_brutos"] == e["caminho"]
        assert elo["original"]["privado"] == sn.no_privado(e["caminho"])
        assert elo["sem_nomes"]["caminho"] == sn.caminho_sem_nomes(e["arquivo"], sem["data"])
        assert (elo["sem_nomes"]["caminho"], elo["sem_nomes"]["sha256"]) in no_branch


@pytest.mark.parametrize("lang", ["pt", "en"])
def test_o_br19_registra_a_parte_1_com_os_numeros_dos_json(lang: str) -> None:
    """O bloco do BR-19 (PT e EN) com o que a cadeia e a conferência do estudo 1 gravaram."""
    inv = inv_mod.le_inventario()
    if "sem_nomes" not in inv:
        pytest.skip("a cadeia ainda não está no inventário")
    sem = inv["sem_nomes"]
    rep = json.loads((RAIZ / sn.ESTUDO_1).read_text(encoding="utf-8"))["sem_nomes"]
    registro = {"pt": "docs/auditoria/registro-de-achados.md", "en": "docs/en/audit/findings-register.md"}[lang]
    texto = (RAIZ / registro).read_text(encoding="utf-8")
    i = texto.index("### BR-19 ·")
    bloco = texto[i : texto.index("\n## ", i)]
    n = (lambda x: f"{x:,}".replace(",", ".")) if lang == "pt" else (lambda x: f"{x:,}")
    comp = rep["comparacao"]
    assert rep["bate"] and comp["comparadas"] == comp["iguais"] and inv["sem_nomes"]["estudo_1"] == {
        "comparacao": comp, "saida_sha256": rep["saida_sha256"]}  # fmt: skip
    if lang == "pt":
        frases = [f"as {len(sem['cadeia'])} versões sem nomes", f"os {len(sem['copiados'])} originais",
                  f"{n(comp['iguais'])} de {n(comp['comparadas'])} folhas iguais"]  # fmt: skip
    else:
        frases = [f"the {len(sem['cadeia'])} name-free versions", f"the {len(sem['copiados'])} originals",
                  f"{n(comp['iguais'])} of {n(comp['comparadas'])} leaves equal"]  # fmt: skip
    for f in frases:
        assert f in bloco, f


def test_os_originais_sairam_do_branch_e_estao_no_privado() -> None:
    """Parte 2 (BR-19, opção A): depois da remoção, nenhum dos originais copiados está na ponta do dados-brutos, cada
    um tem a linha do privado no manifesto, com o mesmo SHA-256, e as versões sem nomes continuam no branch."""
    inv = inv_mod.le_inventario()
    sem = inv.get("sem_nomes") or {}
    if not sem.get("apagados"):
        pytest.skip("os originais ainda não saíram do dados-brutos")
    arquivos = inv_mod.arquivos_do_branch(RAIZ, "dados-brutos")
    linhas = inv_mod.manifesto_dados_brutos()
    no_priv = {(r["sha256"], r["onde"]) for r in linhas if r["onde"].startswith("chiocca-dados-privados: ")}
    assert sem["apagados"]["arquivos"] == len(sem["copiados"]) == len(inv_mod.movidos(inv))
    for c in sem["copiados"]:
        assert c["caminho"] not in arquivos
        assert (c["sha256"], f"chiocca-dados-privados: {c['privado']}") in no_priv
    assert all(elo["sem_nomes"]["caminho"] in arquivos for elo in sem["cadeia"])
    # os itens do inventário cuja cópia guardada era a do dados-brutos passaram ao privado (o número do documento)
    shas = {c["sha256"] for c in sem["copiados"]}
    no_privado = [i for i in inv["itens"] if i["sha256"] in shas and i["situacao"] == "chiocca-dados-privados"]
    assert sem["apagados"]["itens_no_privado"] == len(no_privado)
    assert all(i["guardado_em"] in {c["privado"] for c in sem["copiados"]} for i in no_privado)
    assert not [i for i in inv["itens"] if i["sha256"] in shas and i["situacao"] == "dados-brutos"]
    # nada com dado de pessoa ficou no branch (fora as versões sem nomes)
    assert not [c for c in arquivos if sn.com_pessoa(c)]


@pytest.mark.parametrize("lang", ["pt", "en"])
def test_o_br19_registra_a_parte_2(lang: str) -> None:
    inv = inv_mod.le_inventario()
    sem = inv.get("sem_nomes") or {}
    if not sem.get("apagados"):
        pytest.skip("os originais ainda não saíram do dados-brutos")
    registro = {"pt": "docs/auditoria/registro-de-achados.md", "en": "docs/en/audit/findings-register.md"}[lang]
    texto = (RAIZ / registro).read_text(encoding="utf-8")
    i = texto.index("### BR-19 ·")
    bloco = texto[i : texto.index("\n## ", i)]
    inventario = {"pt": "docs/auditoria/inventario-dados-brutos.md", "en": "docs/en/audit/raw-data-inventory.md"}[lang]
    doc = (RAIZ / inventario).read_text(encoding="utf-8")
    ap = sem["apagados"]
    if lang == "pt":
        frases = [f"os {ap['arquivos']} originais saíram do `dados-brutos`", f"`{ap['commit'][:7]}`",
                  "sem reescrever o histórico"]  # fmt: skip
    else:
        frases = [f"the {ap['arquivos']} originals left `dados-brutos`", f"`{ap['commit'][:7]}`",
                  "without rewriting history"]  # fmt: skip
    for f in frases:
        assert f in bloco and f in doc, f


@pytest.mark.parametrize("lang", ["pt", "en"])
def test_o_br19_registra_a_parte_3(lang: str) -> None:
    """A parte 3 (os comandos que guardam e a trava) no BR-19, com os nomes do código que o texto cita."""
    from chiocca import dados, enet_guardado, recuperacao

    registro = {"pt": "docs/auditoria/registro-de-achados.md", "en": "docs/en/audit/findings-register.md"}[lang]
    texto = (RAIZ / registro).read_text(encoding="utf-8")
    i = texto.index("### BR-19 ·")
    bloco = texto[i : texto.index("\n## ", i)]
    marca = {"pt": "opção A, parte 3", "en": "option A, part 3"}[lang]
    assert marca in bloco
    for f in (
        "`--privados`",
        f"`{sn.TEXTOS_NO_PRIVADO}/`",
        "`python -m chiocca.inventario_dados_brutos`",
        "`tests/test_dados.py`",
        "`tests/test_enet_guardado.py`",
        "`tests/test_inventario_dados_brutos.py`",
    ):
        assert f in bloco, f
    assert dados.ULTIMO_COM_VERSAO_SEM_NOMES == 2023 and ("até 2023" if lang == "pt" else "up to 2023") in bloco
    assert '"--privados"' in Path(dados.__file__).read_text("utf-8")
    assert "problemas_de_pessoa" in inv_mod.problemas_da_trava.__code__.co_names
    assert "TEXTOS_NO_PRIVADO" in Path(enet_guardado.__file__).read_text("utf-8")
    assert "TEXTOS_NO_PRIVADO" in Path(recuperacao.__file__).read_text("utf-8")
