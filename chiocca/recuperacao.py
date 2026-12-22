"""Recuperação dos perdidos do inventário que não mudam com o tempo (decisão de Roberto de 15/12/2026).

Baixa de novo, numa pasta nova, os documentos perdidos que são estáticos e compara o SHA-256 com o registrado:

- os três documentos do IPE da explicação da Americanas (`docs/fontes.md`, 07/11/2026), pelo `Link_Download` do índice
  do IPE de 2021 igual ao de 07/11/2026, que tem dado de pessoa e, desde 22/12/2026 (BR-19, opção A), é lido só da
  cópia do `chiocca-dados-privados` (`--privados`), com o SHA-256 conferido;
- as notas explicativas e o relatório do auditor da DFP de 2021 da Americanas (documento 112049 do ENET), pelas funções
  versionadas do leitor (`chiocca.v2.leitor.enet_documentos`);
- o `submissions.zip` do EDGAR da Fase 0 dos EUA: a SEC regera esse arquivo todo dia, e por isso só o tamanho anunciado
  pelo servidor é conferido (um pedido HEAD, sem baixar); se o tamanho for outro, os bytes não podem ser os registrados.

O que bater é marcado como "recuperado" no inventário e guardado (PDF no repositório privado, o resto no
`dados-brutos`); o que não bater continua perdido. Uma base que muda com o tempo não conta como recuperação.

Com `--dados-brutos` e `--privados` (mudança e do mapa dos arquivos, decisão de Roberto de 15/12/2026), o que bater é
guardado no mesmo dia, direto nas pastas de conjunto: os PDFs do IPE em `cvm/ipe-documentos/<data do download>/` e os
do ENET em `cvm/enet-documentos/<data do download>/` do `chiocca-dados-privados`, o texto do relatório do auditor, que
traz o nome do auditor pessoa física, em `cvm/enet-textos/<data do download>/` também do privado (desde 22/12/2026,
BR-19, opção A; até então, `cvm/enet/textos/` do `dados-brutos`); cada arquivo ganha a linha no manifesto da pasta e
a linha no manifesto do `dados-brutos`, que diz onde está. A marca de recuperado no inventário continua feita à mão.

Os documentos do leitor (decisão de Roberto de 21/12/2026): com `--leitor`, baixa uma vez, pelas funções versionadas
do leitor, as notas explicativas e o relatório do auditor dos 96 documentos da demonstração publicada no gh-pages e
compara cada SHA-256 com o da leitura documental dela, a lista dos bytes de 11/11/2026. O que bater é guardado como
recuperado, nas mesmas pastas de conjunto; o que já está guardado (o documento 112049, de 15/12/2026) não é guardado
de novo. A lista vai para o inventário, de onde o job manual do BR-03 confere os documentos.

Uso: `python -m chiocca.recuperacao PASTA [--leitor DEMO] [--privados CLONE [--dados-brutos CLONE]]` (grava
`PASTA/recuperacao.json`; DEMO é a pasta `demo/` do gh-pages).
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import os
import re
import sys
import urllib.request
import zipfile
from collections.abc import Mapping, Sequence
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

RAIZ = Path(__file__).resolve().parents[1]
INDICE_IPE_2021 = "brutos/2026-11-23/ipe_cia_aberta_2021.zip"  # bytes iguais aos da cópia de 07/11/2026
SHA_INDICE_IPE_2021 = "b5ad4dcc2c0376027a23ed372469feaea11bf0dfd7ac75e2bbe99fd6b8f78ee7"
AGENTE_CVM = "Mozilla/5.0 (compatible; leitor-documentos-publicos/1.0)"
EDGAR_SUBMISSIONS = "https://www.sec.gov/Archives/edgar/daily-index/bulkdata/submissions.zip"
_PROTOCOLO = re.compile(r"numProtocolo=(\d+)")

ALVOS: list[dict[str, Any]] = [
    {"sha256": "b908c6b35f161c86fc632faf0e4750fed6813be06c4cae7d1591c359cce1e877", "fonte": "ipe",
     "protocolo": "833599", "versao": 1, "nome": "ipe_833599.pdf"},
    {"sha256": "298cc4babae20cc142626d33ad1b01ec38ba17b3f87b1a4a58802d32eabbd638", "fonte": "ipe",
     "protocolo": "858751", "versao": 2, "nome": "ipe_858751_v2.pdf"},
    {"sha256": "fbd901da26543fe9d1aeee4e829ac88fd2ec7db8c28da31d70a883ba1bb71b7c", "fonte": "ipe",
     "protocolo": "875411", "versao": 1, "nome": "ipe_875411.pdf"},
    {"sha256": "a8a14bde47a708a265bcf406a3916b006777f96fa80609bf6055e6714c807f6f", "fonte": "enet_notas",
     "num_doc": "112049"},
    {"sha256": "aa25acf7fd620df9090c9683853be37693384f7492e939836f9bc9bc2059d787", "fonte": "enet_relatorio",
     "num_doc": "112049"},
    {"sha256": "399ad6356833045b3687152e80a87055131a65addbb91099a66bec926fb5e044", "fonte": "edgar",
     "bytes": 1577451757},
]  # fmt: skip


def _agora() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def linhas_do_ipe(indice: bytes, protocolos: Sequence[str]) -> list[dict[str, str]]:
    """As linhas do índice do IPE (só categoria, data, versão e link; o assunto não é lido) dos protocolos pedidos."""
    with zipfile.ZipFile(io.BytesIO(indice)) as z:
        nome = next(n for n in z.namelist() if n.endswith(".csv"))
        texto = z.read(nome).decode("latin1")
    out = []
    for r in csv.DictReader(io.StringIO(texto), delimiter=";"):
        m = _PROTOCOLO.search(r.get("Link_Download") or "")
        if m and m.group(1) in protocolos:
            out.append({"protocolo": m.group(1), "versao": r["Versao"].strip(), "categoria": r["Categoria"].strip(),
                        "data_entrega": r["Data_Entrega"].strip(), "link": r["Link_Download"].strip()})  # fmt: skip
    return out


def escolhe_link(linhas: Sequence[Mapping[str, str]], protocolo: str, versao: int) -> str:
    links = sorted({r["link"] for r in linhas if r["protocolo"] == protocolo and r["versao"] == str(versao)})
    if len(links) != 1:
        raise SystemExit(f"recuperação: o protocolo {protocolo}, versão {versao}, tem {len(links)} links no índice")
    return links[0]


def _baixa(url: str, agente: str) -> bytes:
    pedido = urllib.request.Request(url, headers={"User-Agent": agente})
    with urllib.request.urlopen(pedido, timeout=120) as r:
        dados: bytes = r.read()
    return dados


def _tamanho_anunciado(url: str, agente: str) -> int | None:
    pedido = urllib.request.Request(url, method="HEAD", headers={"User-Agent": agente})
    with urllib.request.urlopen(pedido, timeout=60) as r:
        n = r.headers.get("Content-Length")
    return int(n) if n else None


def compara(alvo: Mapping[str, Any], dados: bytes | None, **extra: Any) -> dict[str, Any]:
    out = {k: v for k, v in alvo.items()} | extra
    if dados is not None:
        out |= {"bytes_baixados": len(dados), "sha256_baixado": _sha(dados), "bate": _sha(dados) == alvo["sha256"]}
    return out


def recupera(pasta: Path, raiz: Path = RAIZ, privados: Path | None = None) -> list[dict[str, Any]]:
    from chiocca.sem_nomes import no_privado
    from chiocca.v2.leitor import enet_documentos

    if pasta.exists() and any(pasta.iterdir()):
        raise SystemExit(f"recuperação: {pasta} não está vazia")
    if privados is None:
        raise SystemExit("recuperação: o índice do IPE de 2021 tem dado de pessoa e fica só no chiocca-dados-privados "
                         "(BR-19): passe --privados com o clone do privado")  # fmt: skip
    p = privados / no_privado(INDICE_IPE_2021)
    indice = p.read_bytes() if p.is_file() else None
    if indice is None or _sha(indice) != SHA_INDICE_IPE_2021:
        raise SystemExit("recuperação: o índice do IPE de 2021 do privado não é o de 07/11/2026")
    pasta.mkdir(parents=True, exist_ok=True)
    linhas = linhas_do_ipe(indice, [a["protocolo"] for a in ALVOS if a["fonte"] == "ipe"])
    out = []
    for a in ALVOS:
        if a["fonte"] == "ipe":
            url = escolhe_link(linhas, a["protocolo"], a["versao"])
            quando = _agora()
            dados = _baixa(url, AGENTE_CVM)
            (pasta / a["nome"]).write_bytes(dados)
            out.append(compara(a, dados, url=url, baixado_em_utc=quando, arquivo=a["nome"]))
        elif a["fonte"] in ("enet_notas", "enet_relatorio"):
            cache = pasta / "enet_documentos"
            conteudo: bytes | None
            if a["fonte"] == "enet_notas":
                conteudo, meta = enet_documentos.notas(a["num_doc"], pasta=cache)
            else:
                texto, meta = enet_documentos.relatorio_do_auditor(a["num_doc"], pasta=cache)
                conteudo = None if texto is None else texto.encode("utf-8")
            arquivo = f"enet_documentos/{a['num_doc']}/{meta.get('arquivo', '')}"
            out.append(compara(a, conteudo, url=meta.get("url"), baixado_em_utc=meta.get("baixado_em_utc"),
                               arquivo=arquivo))  # fmt: skip
        else:
            agente = os.environ.get("SEC_USER_AGENT")
            if not agente:
                raise SystemExit("recuperação: falta a variável SEC_USER_AGENT")
            n = _tamanho_anunciado(EDGAR_SUBMISSIONS, agente)
            out.append(compara(a, None, url=EDGAR_SUBMISSIONS, consultado_em_utc=_agora(), bytes_anunciados=n,
                               bate=n == a["bytes"] and None))  # fmt: skip
    (pasta / "recuperacao.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return out


TIPOS_DO_LEITOR = {"notas": "enet_notas", "relatorio": "enet_relatorio"}


def lista_da_demonstracao(demo: Path) -> list[dict[str, str]]:
    """(número do documento, tipo, SHA-256) de cada documento do leitor, da leitura documental das investigações da
    demonstração publicada no gh-pages (`leitura_documental.documento`): os bytes baixados em 11/11/2026."""
    por: dict[tuple[str, str], str] = {}
    for arq in sorted(demo.glob("investigacoes/*/*/*/*.json")):
        doc = (json.loads(arq.read_text(encoding="utf-8")).get("leitura_documental") or {}).get("documento") or {}
        num = str(doc.get("num_doc") or "")
        for tipo in TIPOS_DO_LEITOR:
            s = (doc.get(tipo) or {}).get("sha256")
            if num and s and por.setdefault((num, tipo), s) != s:
                raise SystemExit(f"recuperação: a demonstração tem dois SHA-256 para o documento {num} ({tipo})")
    return [
        {"num_doc": n, "tipo": t, "sha256": s}
        for (n, t), s in sorted(por.items(), key=lambda x: (int(x[0][0]), x[0][1]))
    ]


def recupera_leitor(pasta: Path, demo: Path) -> list[dict[str, Any]]:
    """Baixa uma vez cada documento da lista, pelas funções versionadas do leitor, e compara com o SHA-256 da lista.

    Uma execução interrompida é retomada na mesma pasta: o cache do leitor que ficou nela (`enet_documentos/`) é
    reaproveitado pelas próprias funções do leitor, que conferem cada arquivo pelo SHA-256 do meta; o que já veio não é
    baixado de novo. Qualquer outro arquivo na pasta (como o `recuperacao.json` de uma execução que terminou) recusa."""
    from chiocca.v2.leitor import enet_documentos

    if pasta.exists() and any(x.name != "enet_documentos" for x in pasta.iterdir()):
        raise SystemExit(f"recuperação: {pasta} não está vazia")
    pasta.mkdir(parents=True, exist_ok=True)
    cache = pasta / "enet_documentos"
    out = []
    for d in lista_da_demonstracao(demo):
        alvo = {"sha256": d["sha256"], "fonte": TIPOS_DO_LEITOR[d["tipo"]], "num_doc": d["num_doc"], "tipo": d["tipo"]}
        conteudo: bytes | None
        try:
            if d["tipo"] == "notas":
                conteudo, meta = enet_documentos.notas(d["num_doc"], pasta=cache)
            else:
                texto, meta = enet_documentos.relatorio_do_auditor(d["num_doc"], pasta=cache)
                conteudo = None if texto is None else texto.encode("utf-8")
        except enet_documentos.FalhaDocumento as e:
            out.append(compara(alvo, None, bate=False, motivo=f"falha no download ({type(e).__name__})"))
            continue
        if conteudo is None:
            out.append(compara(alvo, None, bate=False, motivo="o ENET não tem o grupo"))
            continue
        arquivo = f"enet_documentos/{d['num_doc']}/{meta.get('arquivo', '')}"
        out.append(compara(alvo, conteudo, url=meta.get("url"), baixado_em_utc=meta.get("baixado_em_utc"),
                           arquivo=arquivo))  # fmt: skip
    (pasta / "recuperacao.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return out


def ja_guardados(dados_brutos: Path) -> set[str]:
    """Os SHA-256 que o manifesto do `dados-brutos` já tem (no branch ou no privado): não são guardados de novo."""
    with (dados_brutos / "manifesto.csv").open(encoding="utf-8", newline="") as f:
        return {r["sha256"] for r in csv.DictReader(f)}


def destino(r: Mapping[str, Any]) -> tuple[str, str]:
    """O repositório e o caminho de um recuperado nas pastas de conjunto do mapa dos arquivos (mudança e)."""
    from chiocca.enet_guardado import DOCUMENTOS_DO_ENET, DOCUMENTOS_DO_IPE, PRIVADOS
    from chiocca.sem_nomes import TEXTOS_NO_PRIVADO

    data = str(r["baixado_em_utc"])[:10]
    if r["fonte"] == "ipe":
        return PRIVADOS, f"{DOCUMENTOS_DO_IPE}/{data}/{r['nome']}"
    if r["fonte"] == "enet_notas":
        return PRIVADOS, f"{DOCUMENTOS_DO_ENET}/{data}/enet_{r['num_doc']}_notas.pdf"
    if r["fonte"] == "enet_relatorio":  # o texto traz o nome do auditor pessoa física: só no privado (BR-19)
        return PRIVADOS, f"{TEXTOS_NO_PRIVADO}/{data}/enet_{r['num_doc']}_relatorio.txt"
    raise ValueError(f"recuperação: {r['fonte']} não tem cópia para guardar")


def guarda_recuperados(resultados: Sequence[Mapping[str, Any]], pasta: Path, dados_brutos: Path, privados: Path,
                       hoje: str | None = None) -> list[dict[str, str]]:  # fmt: skip
    """Guarda no mesmo dia, nas pastas de conjunto, cada recuperado que bate com o SHA-256 registrado."""
    from chiocca.enet_guardado import COLUNAS_DA_PASTA, COLUNAS_DADOS_BRUTOS, PRIVADOS, JaGuardado, acrescenta

    if not (dados_brutos / "manifesto.csv").exists():
        raise SystemExit(f"recuperação: {dados_brutos} não é uma cópia de trabalho do dados-brutos")
    hoje = hoje or _agora()[:10]
    guardar = [r for r in resultados if r.get("bate") is True and r["fonte"] != "edgar"]
    for r in guardar:  # tudo conferido antes de gravar qualquer coisa
        if str(r["baixado_em_utc"])[:10] != hoje:
            raise SystemExit(f"recuperação: {r['arquivo']} foi baixado em {str(r['baixado_em_utc'])[:10]}; a guarda "
                             "roda no mesmo dia do download")  # fmt: skip
        if _sha((pasta / r["arquivo"]).read_bytes()) != r["sha256"]:
            raise SystemExit(f"recuperação: {r['arquivo']} não tem mais o SHA-256 baixado; nada foi guardado")
        repositorio, caminho = destino(r)
        if ((privados if repositorio == PRIVADOS else dados_brutos) / caminho).exists():
            raise JaGuardado(caminho)
    out = []
    for r in guardar:
        repositorio, caminho = destino(r)
        b = (pasta / r["arquivo"]).read_bytes()
        alvo = (privados if repositorio == PRIVADOS else dados_brutos) / caminho
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_bytes(b)
        arquivo = alvo.name
        da_pasta = {"arquivo": arquivo, "url": r["url"], "baixado_em_utc": r["baixado_em_utc"], "bytes": len(b),
                    "sha256": r["sha256"]}  # fmt: skip
        acrescenta(alvo.parent.parent / "manifesto.csv", COLUNAS_DA_PASTA, da_pasta)
        linha = {**da_pasta, "caminho": caminho if repositorio == "dados-brutos" else "",
                 "fonte_da_hora": "baixado_em_utc gravado por chiocca.recuperacao no download",
                 "onde": "dados-brutos" if repositorio == "dados-brutos" else f"{PRIVADOS}: {caminho}",
                 "registrado_em": "docs/auditoria/inventario_dados_brutos.json",
                 "nota": f"recuperado por chiocca.recuperacao: os mesmos bytes da cópia perdida "
                 f"({r['fonte']})"}  # fmt: skip
        acrescenta(dados_brutos / "manifesto.csv", COLUNAS_DADOS_BRUTOS, linha)
        out.append({k: str(v) for k, v in linha.items()})
    return out


def main(argv: list[str] | None = None) -> int:
    import argparse

    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("pasta", type=Path)
    ap.add_argument("--dados-brutos", type=Path, help="cópia de trabalho do dados-brutos, para guardar o que bater")
    ap.add_argument("--privados", type=Path, help="cópia de trabalho do chiocca-dados-privados, para os PDFs")
    ap.add_argument("--leitor", type=Path, help="a pasta demo/ do gh-pages: os documentos do leitor da lista dela")
    a = ap.parse_args(sys.argv[1:] if argv is None else argv)
    if a.dados_brutos is not None and a.privados is None:
        ap.error("--dados-brutos vai junto com --privados")
    pasta = a.pasta.resolve()
    privados = None if a.privados is None else a.privados.resolve()
    resultados = recupera(pasta, privados=privados) if a.leitor is None else recupera_leitor(pasta, a.leitor.resolve())
    for r in resultados:
        estado = "bate" if r.get("bate") else ("não bate" if r.get("bate") is False else "—")
        print(r["sha256"][:12], r["fonte"], r.get("num_doc", ""), estado)
    if a.dados_brutos is not None:
        guardar = resultados
        if a.leitor is not None:  # o que já está guardado não é guardado de novo
            ja = ja_guardados(a.dados_brutos)
            guardar = [r for r in resultados if r["sha256"] not in ja]
        for linha in guarda_recuperados(guardar, pasta, a.dados_brutos, a.privados):
            print("guardado:", linha["caminho"] or linha["onde"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
