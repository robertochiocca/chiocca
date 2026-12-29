"""A versão que era pública no corte, achada entre as cópias guardadas (rascunho do pré-registro, seção 4).

A CVM só mantém os números da última versão de cada documento, com as datas de entrega de todas. Quem entrega de novo
depois do corte apaga do arquivo dela a versão que valia. Por isso a DFP e o ITR são guardados a cada duas semanas, no
dia do corte e nos dias seguintes, até a lista. Aqui, para cada documento (companhia e data de referência):

- **a versão do corte** é a mais nova das entregues até o corte, em qualquer cópia. A mesma versão com duas datas vale
  pela mais tardia, como em `chiocca.base`;
- **os números** vêm da cópia em que ela ainda é a última: a primeira guardada a partir do corte; se não houver, a mais
  nova de antes dele;
- **se ela não é a última em nenhuma cópia,** está perdida nelas, e `chiocca.base.como_era` a procura no ENET, pelo
  número do documento (só o consolidado, como nos estudos 1 e 2). Sem ela, a companhia fica sem versão da época. Uma
  versão mais antiga ou mais nova nunca entra no lugar;
- **os números de uma versão entregue depois do corte não saem daqui:** só quais demonstrações ela tem.

As cópias são as do manifesto do `dados-brutos`, e cada uma só é aberta com o SHA-256 dele. Este módulo não sabe do
lacre: quem o chama passa antes por `chiocca.dois_bracos.abertura`.
"""

from __future__ import annotations

import csv
import hashlib
import io
import re
import zipfile
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from functools import lru_cache
from pathlib import Path
from typing import Any

import pandas as pd

from chiocca import enet, enet_guardado
from chiocca.corte import data_corte
from chiocca.cvm import Fontes, cd_texto
from chiocca.v2 import dados_novos

PASTA = "cvm/dados-abertos"  # no chiocca-dados-privados: <conjunto>/<data do download>/
CADASTRO = "cadastro"
CDI = re.compile(r"bcb/sgs-4389/([0-9]{4}-[0-9]{2}-[0-9]{2})/cdi_sgs4389\.csv")  # no dados-brutos
DIA = re.compile(r"/([0-9]{4}-[0-9]{2}-[0-9]{2})/")  # a pasta do dia, no caminho de um arquivo guardado
ESCALAS = {"MIL": 1000.0, "UNIDADE": 1.0}
# as contas que a comparação dos trimestres usa, como em `dados_novos.le_itr`
QUADRO: tuple[tuple[str, str, str, dict[str, str]], ...] = (
    ("BPA", "1", "ÚLTIMO", {"valor": "ativo"}),
    ("BPP", "2.03", "ÚLTIMO", {"valor": "pl"}),
    ("DMPL", "5.07", "ÚLTIMO", {"valor": "pl_dmpl"}),
    ("DMPL", "5.07", "PENÚLTIMO", {"valor": "pl_ant", "fim": "pl_ant_fim"}),
    ("DRE", "3.11", "ÚLTIMO", {"valor": "lucro", "ini": "ini"}),
    ("DRE", "3.11", "PENÚLTIMO", {"valor": "lucro_ant", "ini": "ini_ant", "fim": "fim_ant"}),
)
DO_ITR = ["cd_cvm", "dt_refer", *(c for *_, d in QUADRO for c in d.values()), "tipo", "receb", "versao", "num_doc"]

Corte = Callable[[str, str], date | None]  # (companhia, data de referência) -> o corte, ou None: nem é olhado


def _para(texto: str) -> SystemExit:
    return SystemExit(f"dois braços: {texto}")


def sha256(caminho: Path) -> str:
    return hashlib.sha256(caminho.read_bytes()).hexdigest()


def nome_do_arquivo(conjunto: str, ano: int | None) -> str:
    return "cad_cia_aberta.csv" if conjunto == CADASTRO else f"{conjunto}_cia_aberta_{ano}.zip"


# ----------------------------------------------------------------------------------------------------------------------
# As cópias


@dataclass(frozen=True)
class Copia:
    """Um arquivo da CVM guardado no privado, num dia."""

    conjunto: str  # dfp, itr, fca ou cadastro
    ano: int | None
    guardada_em: date
    caminho: Path
    sha256: str

    @property
    def nome(self) -> str:
        return f"{self.conjunto}/{self.guardada_em}/{self.caminho.name}"


def guardadas(dados_brutos: Path, privados: Path, conjunto: str, ano: int | None, ate: date) -> tuple[Copia, ...]:
    """As cópias de um arquivo guardadas até o dia dado, da mais antiga para a mais nova. Nada é aberto."""
    onde = re.compile(rf"{enet_guardado.PRIVADOS}: ({PASTA}/{conjunto}/([0-9]{{4}}-[0-9]{{2}}-[0-9]{{2}})/"
                      rf"{re.escape(nome_do_arquivo(conjunto, ano))})")  # fmt: skip
    out = {}
    for r in enet_guardado.le_csv(dados_brutos / "manifesto.csv"):
        if (m := onde.fullmatch(r["onde"])) and (dia := date.fromisoformat(m[2])) <= ate:
            out[dia] = Copia(conjunto, ano, dia, privados / m[1], r["sha256"])
    return tuple(out[d] for d in sorted(out))


def confere(copia: Copia) -> Copia:
    if not copia.caminho.is_file() or sha256(copia.caminho) != copia.sha256:
        raise _para(f"{copia.nome} não tem o SHA-256 do manifesto; nada foi aberto")
    return copia


def refeita_em(copia: Copia) -> date:
    """O dia em que a CVM refez o arquivo, pela data de dentro do zip. Ela o refaz aos domingos: a cópia de uma sexta só
    traz o que foi entregue até o domingo anterior."""
    with zipfile.ZipFile(confere(copia).caminho) as z:
        return max(date(*i.date_time[:3]) for i in z.infolist())


def confere_que_cobre(copias: Sequence[Copia], corte: date) -> None:
    """Alguma cópia foi refeita pela CVM depois do corte. Sem isso, quem entregou nos últimos dias não estaria nela."""
    if not any(refeita_em(c) > corte for c in reversed(copias)):
        raise _para(f"nenhuma cópia guardada foi refeita depois do corte ({corte:%d/%m/%Y}): guarde outra")


@lru_cache(maxsize=None)  # a leitura olha as mesmas cópias várias vezes, e são dezenas por exercício
def indice(copia: Copia) -> pd.DataFrame:
    """Todas as versões que a cópia lista, com a data de entrega de cada uma: as colunas de `cvm.Fontes.indice_dfp`."""
    confere(copia)
    if copia.conjunto == "dfp":
        assert copia.ano is not None
        return Fontes(copia.caminho.parent)._indice_dfp(copia.ano)
    with zipfile.ZipFile(copia.caminho) as z:
        d = _le(z, f"{copia.conjunto}_cia_aberta_{copia.ano}.csv").drop_duplicates()
    return d.assign(cd_cvm=cd_texto(d.CD_CVM), versao=d.VERSAO.astype(int), num_doc=d.ID_DOC.str.strip(),
                    dt_receb=pd.to_datetime(d.DT_RECEB).dt.date)  # fmt: skip


# ----------------------------------------------------------------------------------------------------------------------
# A versão do corte


def no_corte(copias: Sequence[Copia], indices: Sequence[pd.DataFrame], corte: Corte) -> pd.DataFrame:
    """Uma linha por documento com corte: a versão do corte (vazia se não havia nenhuma), a data de entrega e o número
    dela, a cópia de onde vêm os números e se ela tem essa versão (`na_copia`); se não tem, a cópia é a mais nova em que
    o documento está."""
    linhas = []
    tudo = pd.concat([i.assign(copia=k) for k, i in enumerate(indices)], ignore_index=True)
    for (cd, fim), g in tudo.groupby(["cd_cvm", "DT_REFER"]):
        dia = corte(str(cd), str(fim))
        if dia is None:
            continue
        entregas = g.groupby("versao").dt_receb.max()
        ate = entregas[entregas <= dia]
        versao = None if ate.empty else int(ate.index.max())
        ultima = g.groupby("copia").versao.max()

        def ordem(k: int, dia: date = dia) -> tuple[bool, int]:
            guardada = copias[k].guardada_em
            return guardada < dia, abs((guardada - dia).days)  # a partir do corte, a primeira; antes dele, a mais nova

        com_ela = sorted((int(k) for k in ultima.index[ultima == versao]), key=ordem)
        dela = g[g.versao == versao]
        linhas.append({
            "cd_cvm": str(cd), "dt_refer": str(fim), "versao": versao, "receb": None if ate.empty else ate.iloc[-1],
            "num_doc": None if dela.empty else str(dela.num_doc.iloc[-1]),
            "copia": com_ela[0] if com_ela else int(ultima.index.max()), "na_copia": bool(com_ela),
        })  # fmt: skip
    colunas = ["cd_cvm", "dt_refer", "versao", "receb", "num_doc", "copia", "na_copia"]
    return pd.DataFrame(linhas, columns=colunas).astype({"na_copia": bool})


class FontesDoCorte(Fontes):
    """As fontes do motor v1 (`chiocca.cvm.Fontes`), com a versão do corte de cada DFP achada entre as cópias. O FCA e o
    cadastro vêm da cópia mais nova, como no estudo 2: a regra do setor já olha a data de entrega de cada FCA."""

    def __init__(self, copias: Mapping[tuple[str, int | None], Sequence[Copia]], cache_enet: Path) -> None:
        super().__init__(Path(), cache_enet)
        self.copias = copias
        self.escolhas = lru_cache(maxsize=None)(self._escolhas)

    def do(self, conjunto: str, ano: int | None) -> Sequence[Copia]:
        if not (c := self.copias.get((conjunto, ano))):
            raise _para(f"falta a cópia guardada de {nome_do_arquivo(conjunto, ano)}")
        return c

    def _escolhas(self, ano: int) -> tuple[list[pd.DataFrame], pd.DataFrame]:
        copias = self.do("dfp", ano)
        indices = [indice(c) for c in copias]
        return indices, no_corte(copias, indices, lambda cd, fim: data_corte(fim))

    def _indice_dfp(self, ano: int) -> pd.DataFrame:
        indices, e = self.escolhas(ano)
        chave = ["cd_cvm", "DT_REFER"]
        e = e.rename(columns={"dt_refer": "DT_REFER"})
        partes = [i.merge(e.loc[e.na_copia & (e.copia == k), chave], on=chave) for k, i in enumerate(indices)]
        # sem a versão do corte em nenhuma cópia, valem as datas de todas: é por elas que `como_era` vai ao ENET
        partes += [i.merge(e.loc[~e.na_copia, chave], on=chave) for i in indices]
        return pd.concat(partes, ignore_index=True).drop_duplicates(ignore_index=True)

    def _contas_abertas(self, ano: int) -> dict[tuple[str, str, str], pd.DataFrame]:
        _, e = self.escolhas(ano)
        out = {}
        for k, copia in enumerate(self.do("dfp", ano)):
            daqui = {(str(x.cd_cvm), str(x.dt_refer)): bool(x.na_copia) for x in e[e.copia == k].itertuples()}
            if not daqui:
                continue
            for (cd, fim, tipo), contas in Fontes(confere(copia).caminho.parent)._contas_abertas(ano).items():
                if (cd, fim) in daqui:
                    out[cd, fim, tipo] = contas if daqui[cd, fim] else contas.assign(valor=float("nan"))
        return out

    def _fca(self, ano: int) -> pd.DataFrame:
        return Fontes(confere(self.do("fca", ano)[-1]).caminho.parent)._fca(ano)

    def _cadastro(self) -> pd.DataFrame:
        return Fontes(confere(self.do(CADASTRO, None)[-1]).caminho.parent)._cadastro()


# ----------------------------------------------------------------------------------------------------------------------
# Os ITRs


def _le(z: zipfile.ZipFile, nome: str) -> pd.DataFrame:
    """Sem tratamento de aspas, como em `chiocca.v2.tabelas_cvm`."""
    texto = io.StringIO(z.read(nome).decode("latin1"))
    return pd.read_csv(texto, sep=";", dtype=str, quoting=csv.QUOTE_NONE, keep_default_na=False)


def _conta(z: zipfile.ZipFile, ano: int, demonstracao: str, tipo: str, codigo: str) -> pd.DataFrame:
    """Uma conta de um demonstrativo, em reais, no período mais longo, como em `dados_novos._conta`; a mesma conta com
    dois valores fica fora."""
    t = _le(z, f"itr_cia_aberta_{demonstracao}_{tipo}_{ano}.csv")
    t = t[t.CD_CONTA == codigo]
    if demonstracao == "DMPL":
        t = t[t.COLUNA_DF == dados_novos.PATRIMONIO_NA_DMPL[tipo]]
    escala = t.ESCALA_MOEDA.map(ESCALAS)
    if escala.isna().any():
        raise ValueError(f"itr {ano} {demonstracao}: escala desconhecida")
    out = pd.DataFrame({"cd_cvm": cd_texto(t.CD_CVM), "dt_refer": t.DT_REFER, "ordem": t.ORDEM_EXERC,
                        "ini": t.DT_INI_EXERC if "DT_INI_EXERC" in t else "", "fim": t.DT_FIM_EXERC,
                        "valor": pd.to_numeric(t.VL_CONTA) * escala}).drop_duplicates()  # fmt: skip
    chave = ["cd_cvm", "dt_refer", "ordem"]
    out = out[out.ini == out.groupby(chave).ini.transform("min")]
    return out[out.groupby(chave).valor.transform("size") == 1]


@lru_cache(maxsize=None)
def _quadro(copia: Copia) -> pd.DataFrame:
    """Os números de cada ITR da cópia, na última versão dela, por tipo: a tabela de `dados_novos.le_itr`, que só abre
    até o exercício de 2023, sem a data de entrega."""
    assert copia.ano is not None
    partes = []
    with zipfile.ZipFile(confere(copia).caminho) as z:
        for tipo in ("con", "ind"):
            junto: pd.DataFrame | None = None
            for dem, codigo, ordem, colunas in QUADRO:
                c = _conta(z, copia.ano, dem, tipo, codigo)
                c = c[c.ordem == ordem].set_index(["cd_cvm", "dt_refer"])[list(colunas)].rename(columns=colunas)
                junto = c if junto is None else junto.join(c, how="outer")
            assert junto is not None
            partes.append(junto.assign(tipo=tipo))
    return pd.concat(partes).reset_index()


def le_itr(copias: Sequence[Copia], corte: Corte) -> pd.DataFrame:
    """Uma linha por ITR e tipo, na versão do corte, com a data de entrega dela: o que `dados_novos.compara_trimestres`
    recebe. O documento sem corte, sem versão até o corte ou com essa versão perdida nas cópias fica fora."""
    partes: list[Any] = [pd.DataFrame(columns=DO_ITR)]
    if copias:
        e = no_corte(copias, [indice(c) for c in copias], corte)
        for k, daqui in e[e.na_copia].groupby("copia"):
            t = _quadro(copias[int(str(k))]).merge(daqui, on=["cd_cvm", "dt_refer"])
            partes.append(t.assign(receb=[d.isoformat() for d in t.receb])[DO_ITR])
    com = [p for p in partes if not p.empty]
    return pd.concat(com, ignore_index=True) if com else partes[0]


# ----------------------------------------------------------------------------------------------------------------------
# O ENET


def traz_do_enet(dados_brutos: Path, cache: Path, numeros: Sequence[str], ate: date) -> list[str]:
    """Põe no cache as tabelas do ENET dos documentos pedidos, das guardadas até o dia dado, com o SHA-256 do manifesto.
    Devolve os documentos sem tabela guardada até lá."""
    guardados = enet_guardado._guardados(dados_brutos, enet_guardado.TABELA)
    faltam = []
    for num in numeros:
        r = guardados.get(num)
        if r is None or date.fromisoformat(DIA.findall(r["caminho"])[-1]) > ate:
            faltam.append(num)
            continue
        origem = dados_brutos / r["caminho"]
        if not origem.is_file() or sha256(origem) != r["sha256"]:
            raise _para(f"{r['caminho']} não tem o SHA-256 do manifesto; nada foi aberto")
        destino = enet.caminho_cache(cache, num)
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_bytes(origem.read_bytes())
    return faltam


# ----------------------------------------------------------------------------------------------------------------------
# O CDI


def serie_do_cdi(dados_brutos: Path, ate: date) -> tuple[str, Path, str]:
    """A série do CDI mais nova guardada até o dia dado: o caminho no `dados-brutos`, o arquivo e o SHA-256, conferido.
    A série registrada no projeto (`data/cdi_sgs4389.csv`) para em 2025 e não muda."""
    dias = {date.fromisoformat(m[1]): r for r in enet_guardado.le_csv(dados_brutos / "manifesto.csv")
            if (m := CDI.fullmatch(r["caminho"]))}  # fmt: skip
    if not (validos := [d for d in dias if d <= ate]):
        raise _para("falta a série do CDI guardada: python -m chiocca.dois_bracos.guarda lista")
    r = dias[max(validos)]
    caminho = dados_brutos / r["caminho"]
    if not caminho.is_file() or sha256(caminho) != r["sha256"]:
        raise _para(f"{r['caminho']} não tem o SHA-256 do manifesto; nada foi aberto")
    return r["caminho"], caminho, r["sha256"]
