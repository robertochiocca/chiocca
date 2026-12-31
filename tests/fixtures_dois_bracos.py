"""As duas pastas de dados dos programas dos dois braços (o `dados-brutos` e o privado), com cópias inventadas da DFP,
do ITR, do FCA e do cadastro, no formato dos arquivos da CVM (`tests/fixtures_cvm.py`). Nenhum valor real entra aqui."""

from __future__ import annotations

import copy
import csv
import hashlib
import shutil
import sys
import zipfile
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date
from pathlib import Path
from types import CodeType
from typing import Any

import pandas as pd

from chiocca import variaveis
from chiocca.base import RAIZ
from chiocca.enet_guardado import COLUNAS_DADOS_BRUTOS
from tests import fixtures_cvm as fx

PRIVADOS = "chiocca-dados-privados"
LABORATORIO = f"{RAIZ / 'chiocca' / 'laboratorio'}/"


@contextmanager
def o_que_roda_do_laboratorio() -> Iterator[set[str]]:
    """Os arquivos do laboratório com alguma função chamada dentro do bloco. Importar um arquivo não conta."""
    achados: set[str] = set()
    m = sys.monitoring

    def comeca(codigo: CodeType, _: int) -> object:
        if codigo.co_filename.startswith(LABORATORIO) and codigo.co_name != "<module>":
            achados.add(Path(codigo.co_filename).relative_to(RAIZ).as_posix())
        return m.DISABLE  # uma vez por função basta

    m.use_tool_id(m.PROFILER_ID, "dois_bracos")
    m.register_callback(m.PROFILER_ID, m.events.PY_START, comeca)
    m.restart_events()
    m.set_events(m.PROFILER_ID, m.events.PY_START)
    try:
        yield achados
    finally:
        m.set_events(m.PROFILER_ID, m.events.NO_EVENTS)
        m.register_callback(m.PROFILER_ID, m.events.PY_START, None)
        m.free_tool_id(m.PROFILER_ID)


def com_a_data(caminho: Path, dia: date) -> None:
    """Regrava o zip com a data de dentro dele igual a `dia`: a CVM refaz os arquivos aos domingos, de manhã."""
    with zipfile.ZipFile(caminho) as z:
        partes = [(i.filename, z.read(i)) for i in z.infolist()]
    with zipfile.ZipFile(caminho, "w") as z:
        for nome, b in partes:
            z.writestr(zipfile.ZipInfo(nome, (dia.year, dia.month, dia.day, 7, 30, 0)), b)


def escreve_itr(pasta: Path, ano: int, indice: list[dict[str, object]], arquivos: dict[str, list[dict[str, object]]]
                ) -> None:  # fmt: skip
    """O zip do ITR: os oito demonstrativos que a comparação lê, vazios se não forem dados."""
    colunas = [*fx.COLS_DEM, "COLUNA_DF"]
    with zipfile.ZipFile(pasta / f"itr_cia_aberta_{ano}.zip", "w") as z:
        z.writestr(f"itr_cia_aberta_{ano}.csv", fx._csv(pd.DataFrame(indice, columns=fx.COLS_IDX)))
        for dem in ("BPA", "BPP", "DMPL", "DRE"):
            for tipo in ("con", "ind"):
                d = pd.DataFrame(arquivos.get(f"{dem}_{tipo}", []), columns=colunas)
                z.writestr(f"itr_cia_aberta_{dem}_{tipo}_{ano}.csv", fx._csv(d))


def itr(cd: str, fim: str, versao: int, ativo: float, pl: float, lucro: float, pl_ant: float, lucro_ant: float,
        tipo: str = "con") -> dict[str, list[dict[str, object]]]:  # fmt: skip
    """As linhas de um ITR (em milhares de reais): o ativo, o patrimônio e o lucro acumulado, e os do ano anterior."""
    ano, antes = int(fim[:4]), f"{int(fim[:4]) - 1}{fim[4:]}"
    coluna = "Patrimônio Líquido Consolidado" if tipo == "con" else "Patrimônio Líquido"

    def dmpl(ordem: str, ate: str, valor: float) -> dict[str, object]:
        x = fx.linha(cd, fim, versao, ordem, "5.07", "Saldos Finais", valor, dt_ini=f"{ate[:4]}-01-01")
        return x | {"DT_FIM_EXERC": ate, "COLUNA_DF": coluna}

    def dre(ordem: str, ate: str, valor: float) -> dict[str, object]:
        x = fx.linha(cd, fim, versao, ordem, "3.11", "Lucro/Prejuízo Consolidado do Período", valor,
                     dt_ini=f"{ate[:4]}-01-01")  # fmt: skip
        return x | {"DT_FIM_EXERC": ate}

    assert ano > 2000
    return {
        f"BPA_{tipo}": [fx.linha(cd, fim, versao, "ÚLTIMO", "1", "Ativo Total", ativo)],
        f"BPP_{tipo}": [fx.linha(cd, fim, versao, "ÚLTIMO", "2.03", "Patrimônio Líquido Consolidado", pl)],
        f"DMPL_{tipo}": [dmpl("ÚLTIMO", fim, pl), dmpl("PENÚLTIMO", antes, pl_ant)],
        f"DRE_{tipo}": [dre("ÚLTIMO", fim, lucro), dre("PENÚLTIMO", antes, lucro_ant)],
    }


def junta(*partes: dict[str, list[dict[str, object]]]) -> dict[str, list[dict[str, object]]]:
    out: dict[str, list[dict[str, object]]] = {}
    for p in partes:
        for nome, linhas in p.items():
            out.setdefault(nome, []).extend(linhas)
    return out


class Guardados:
    """O `dados-brutos` (o manifesto e as tabelas do ENET) e o privado (as cópias da CVM), como a coleta os deixa."""

    def __init__(self, raiz: Path) -> None:
        self.dados_brutos, self.privados = raiz / "dados-brutos", raiz / PRIVADOS
        self.dados_brutos.mkdir(parents=True)
        self.privados.mkdir(parents=True)
        self.manifesto = self.dados_brutos / "manifesto.csv"
        with self.manifesto.open("w", encoding="utf-8", newline="") as f:
            csv.DictWriter(f, fieldnames=list(COLUNAS_DADOS_BRUTOS), lineterminator="\n").writeheader()

    def copia(self, raiz: Path) -> Guardados:
        """A mesma árvore noutra pasta, para um teste acrescentar cópias sem mexer na dos outros."""
        nova = copy.copy(self)
        nova.dados_brutos = Path(shutil.copytree(self.dados_brutos, raiz / "dados-brutos"))
        nova.privados = Path(shutil.copytree(self.privados, raiz / PRIVADOS))
        nova.manifesto = nova.dados_brutos / "manifesto.csv"
        return nova

    def _anota(self, **linha: object) -> None:
        with self.manifesto.open("a", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(COLUNAS_DADOS_BRUTOS), restval="", lineterminator="\n")
            w.writerow(linha)

    def pasta(self, conjunto: str, dia: str) -> Path:
        p = self.privados / "cvm" / "dados-abertos" / conjunto / dia
        p.mkdir(parents=True, exist_ok=True)
        return p

    def anota(self, conjunto: str, dia: str, nome: str, refeita: str | None = None) -> Path:
        """Registra uma cópia já escrita na pasta do dia, como a coleta registra."""
        p = self.pasta(conjunto, dia) / nome
        if refeita:
            com_a_data(p, date.fromisoformat(refeita))
        onde = p.relative_to(self.privados).as_posix()
        self._anota(arquivo=nome, baixado_em_utc=f"{dia}T12:00:00Z", bytes=p.stat().st_size,
                    sha256=hashlib.sha256(p.read_bytes()).hexdigest(), onde=f"{PRIVADOS}: {onde}")  # fmt: skip
        return p

    def no_dados_brutos(self, caminho: str, conteudo: bytes) -> Path:
        p = self.dados_brutos / caminho
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(conteudo)
        self._anota(caminho=caminho, arquivo=p.name, bytes=len(conteudo), onde="dados-brutos",
                    sha256=hashlib.sha256(conteudo).hexdigest())  # fmt: skip
        return p

    def tabela_do_enet(self, num: int, linhas: list[tuple[str, str, str, str, float]], dia: str) -> Path:
        colunas = ["demonstracao", "ordem", "cd_conta", "ds_conta", "valor"]
        texto = pd.DataFrame(linhas, columns=colunas).to_csv(index=False)
        return self.no_dados_brutos(f"cvm/enet/tabelas/{dia}/{num}_con.csv", texto.encode("utf-8"))


# ---- companhias inventadas, com as contas que os sinais e o índice leem ----

# por conta: o valor do ano e o do anterior, em milhares de reais
CONTAS_PADRAO: dict[str, tuple[float, float]] = {
    "ativo_total": (1000, 900), "ativo_circulante": (500, 450), "caixa_equivalentes": (50, 40),
    "aplicacoes_financeiras": (30, 30), "contas_a_receber": (100, 90), "estoques": (80, 70), "imobilizado": (200, 190),
    "passivo_circulante": (300, 280), "fornecedores": (60, 50), "emprestimos_cp": (90, 80),
    "passivo_nao_circulante": (200, 190), "emprestimos_lp": (150, 140), "patrimonio_liquido": (500, 430),
    "receita_liquida": (1200, 1000), "custo_vendas": (-800, -700), "resultado_bruto": (400, 300),
    "despesas_vendas": (-60, -50), "despesas_gerais_adm": (-70, -60), "receitas_financeiras": (5, 4),
    "despesas_financeiras": (-40, -30), "lucro_operacoes_continuadas": (70, 50), "lucro_liquido": (70, 50),
    "caixa_operacional_apresentado": (60, 55),
}  # fmt: skip
DESCRICOES = {"receita_liquida": "Receita de Venda de Bens e/ou Serviços",
              "patrimonio_liquido": "Patrimônio Líquido Consolidado"}  # fmt: skip


def contas(cd: str, fim: str, versao: int = 1, tipo: str = "con", **muda: Any) -> dict[str, list[dict[str, object]]]:
    """As linhas da DFP de uma companhia: as contas padrão, com as trocadas em `muda` (None: a conta falta)."""
    out: dict[str, list[dict[str, object]]] = {}
    for nome, par in (CONTAS_PADRAO | muda).items():
        if par is None:
            continue
        dem, codigo = variaveis.CONTAS[nome]
        arquivo = f"{'DFC_MI' if dem == 'DFC' else dem}_{tipo}"
        descricao = DESCRICOES[nome] if nome in DESCRICOES else nome
        for ordem, valor in zip(("ÚLTIMO", "PENÚLTIMO"), par, strict=True):
            linha = fx.linha(cd, fim, versao, ordem, str(codigo), descricao, valor)
            out.setdefault(arquivo, []).append(linha)
    return out
