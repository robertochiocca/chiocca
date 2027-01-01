"""O programa da lista dos dois braços do Brasil (rascunho do pré-registro, seções 2 a 4, 7 e 11).

Roda uma vez por ano, de 2027 a 2031, nos cinco primeiros dias úteis depois do fim de abril. Para as não financeiras que
o motor v1 avalia no exercício, ele calcula os dois braços e faz a lista de cada um:

- **as avaliadas:** o motor v1 sem nenhuma mudança, pelo caminho do estudo 2 (`chiocca.v2.estudo2.lista`), com a DFP na
  versão pública no corte, achada entre as cópias guardadas (`copias`);
- **o índice de pesos iguais, versão 1:** a conta do BR-EXP-006 (`indice_de_pesos.nota_congelada`), com o arquivo
  congelado e as constantes do Brasil. O ano e o anterior saem da mesma DFP;
- **a demora para entregar:** os dias até a primeira entrega da DFP, como no BR-EXP-006;
- **as listas:** os 10% com o maior valor entre todas as avaliadas, arredondados para cima, com o desempate do texto
  (`medida_unica.listas`).

Ele só lê a DFP e o FCA do exercício, o cadastro e a taxa do CDI. Não abre nenhum ITR, não compara o ano anterior com
nada e não sabe de nenhuma correção.

**As cópias que valem** são as guardadas até o quinto dia útil, mesmo que a lista atrase. Uma da DFP tem de ter sido
refeita pela CVM depois do corte, e o FCA e o cadastro têm de ser de depois dele. A versão do corte que não está em
nenhuma é procurada no ENET antes da lista; se não vier, a companhia sai daquele exercício nos dois braços.

**O arquivo** traz todas as avaliadas, em formato fixo, e vai só para Roberto. Em público ficam o SHA-256 dele e o dos
arquivos lidos, e contagens (`docs/dois_bracos_listas.json`). Na leitura, `refaz` faz a mesma lista outra vez, com as
cópias daquele dia, e recusa se o SHA-256 não for o registrado.

    python -m chiocca.dois_bracos.guarda corte --dados-brutos CLONE --privados CLONE     # se a CVM já refez os arquivos
    python -m chiocca.dois_bracos.guarda lista --dados-brutos CLONE --privados CLONE     # o FCA, o cadastro e o CDI
    python -m chiocca.dois_bracos.lista 2026 --dados-brutos CLONE --privados CLONE --pendentes ARQUIVO
    python -m chiocca.enet_guardado tabelas ARQUIVO --dados-brutos CLONE      # as versões do corte que faltam
    python -m chiocca.dois_bracos.lista 2026 --dados-brutos CLONE --privados CLONE [--perdidas ARQUIVO] --saida CSV
    python -m chiocca.dois_bracos.lista 2026 --dados-brutos CLONE --privados CLONE --conferir
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import tempfile
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from chiocca import base, cdi, enet, sinais_amostra, variaveis
from chiocca.cvm import Fontes
from chiocca.dois_bracos import abertura, copias, registro
from chiocca.laboratorio.brasil import indice_de_pesos as ip
from chiocca.laboratorio.brasil import medida_unica as mu
from chiocca.sinais import juro_implicito
from chiocca.v2 import acontecimentos, dados_novos
from chiocca.v2.estudo2 import lista as do_estudo_2

DEMORA, INDICE = "demora", "indice"
BRACOS = (DEMORA, INDICE)
INDICE_CONGELADO = base.RAIZ / "docs" / "laboratorio" / "brasil" / "congelados" / "indice_de_pesos_aprendidos.json"
INDICE_SHA256 = "a694fe23d59992eccf60a9609409854fe02b36772e4a2f23d51bed42f8e5598c"
# O plano das duas leituras. A escolha não existe aqui: 2025 só ocupa o lugar dela, que a função do laboratório pede.
PLANO = mu.Plano("correcao", "da_para_ver", BRACOS, escolha=(2025, 2025), medida=(2026, 2030), z=2.16, percentil=1.5)

REGISTRO_DAS_LISTAS = base.RAIZ / "docs" / "dois_bracos_listas.json"
SAIDA = base.RAIZ / "resultados" / "dois_bracos"
TITULO = "# chiocca: lista dos dois braços do Brasil"
COLUNAS = ("exercicio", "cd_cvm", "dt_refer", "data_corte", "versao", "dt_receb", "num_doc", "alavancagem", DEMORA,
           "lista_demora", INDICE, "lista_indice")  # fmt: skip
FORMATO = {DEMORA: "versao", INDICE: "alavancagem", "lista_demora": "avaliada", "lista_indice": "avaliada"}
DIAS_UTEIS, FOLGA_DO_CDI, MINIMO_DE_TAXAS = 5, timedelta(days=10), 240
SEM_A_VERSAO = (base.PENDENTE_ENET, base.INDISPONIVEL_ENET, base.INDISPONIVEL_INDIVIDUAL)

Guardadas = dict[tuple[str, int | None], tuple[copias.Copia, ...]]


def _para(texto: str) -> SystemExit:
    return SystemExit(f"dois braços: {texto}")


def _hoje() -> date:
    return date.today()


def prazo(exercicio: int) -> date:
    """O quinto dia útil depois de 30 de abril do ano seguinte; o primeiro de maio não conta."""
    dia, uteis = abertura.corte(exercicio), 0
    while uteis < DIAS_UTEIS:
        dia += timedelta(days=1)
        uteis += dia.weekday() < 5 and (dia.month, dia.day) != (5, 1)
    return dia


# ----------------------------------------------------------------------------------------------------------------------
# A conta


def le_o_indice() -> dict[str, Any]:
    """O índice congelado pelo BR-EXP-008, só se o arquivo for o do texto."""
    b = INDICE_CONGELADO.read_bytes()
    if hashlib.sha256(b).hexdigest() != INDICE_SHA256:
        raise _para("o arquivo do índice congelado não é o do texto")
    out: dict[str, Any] = json.loads(b)
    return out


def taxas_do_cdi(serie: Path, fins: Iterable[str]) -> dict[str, float]:
    """O CDI médio dos 12 meses até cada data, pela conta do motor (`cdi.medio`), que não avisa quando a série não cobre
    o período; aqui, ela é recusada."""
    s, out = cdi.serie(serie), {}
    for fim in sorted(set(fins)):
        f = date.fromisoformat(fim)
        dentro = s.data[(s.data > f - timedelta(days=365)) & (s.data <= f)]
        cobre = len(dentro) >= MINIMO_DE_TAXAS and dentro.min() <= f - timedelta(days=365) + FOLGA_DO_CDI
        media = cdi.medio(f, serie)
        if not cobre or dentro.max() < f - FOLGA_DO_CDI or media is None:
            raise _para(f"a série do CDI não cobre os 12 meses até {f:%d/%m/%Y}")
        out[fim] = media
    return out


def com_o_cdi(s: pd.DataFrame, taxas: Mapping[str, float]) -> pd.DataFrame:
    """O juro implícito contra o CDI da série dada, pela conta de `sinais_amostra.sinais_nao_financeira`, que só conhece
    a série registrada no projeto."""
    s = s.copy()
    for i in s.index[s.dt_refer.isin(list(taxas))]:
        s.loc[i, "cdi_medio"] = taxas[str(s.at[i, "dt_refer"])]
        if pd.notna(implicito := s.at[i, "juro_implicito"]):
            s.loc[i, "juro"] = juro_implicito.spread_pp(float(str(implicito)), taxas[str(s.at[i, "dt_refer"])])
            s.loc[i, "juro_motivo"] = None
    return s


def _notas(avaliadas: pd.DataFrame, contas: pd.DataFrame, taxas: Mapping[str, float]) -> np.ndarray:
    """A nota do índice de cada avaliada; sem o ativo, o lucro ou o caixa da operação, sem nota."""
    por = {k: g for k, g in contas.groupby(["cd_cvm", "dt_refer"])}
    x = np.full((len(avaliadas), len(ip.INGREDIENTES)), np.nan)
    for i, e in enumerate(avaliadas.itertuples()):
        c = por[str(e.cd_cvm), str(e.dt_refer)]
        t, t1 = (variaveis.le_ordem(c, ordem).valores for ordem in (variaveis.ULTIMO, variaveis.PENULTIMO))
        if (v := ip.ingredientes(t, t1, taxas[str(e.dt_refer)])) is not None:
            x[i] = [v[k] for k in ip.INGREDIENTES]
    return ip.nota_congelada(x, le_o_indice())


def _demoras(avaliadas: pd.DataFrame, indice: pd.DataFrame) -> np.ndarray:
    """Os dias entre o fim do exercício e a primeira entrega da DFP. Nenhum ITR entra."""
    entregas = pd.DataFrame({"cd_cvm": indice.cd_cvm, "dt_refer": indice.DT_REFER, "versao": indice.versao,
                             "receb": [d.isoformat() for d in indice.dt_receb]})  # fmt: skip
    universo = avaliadas[["cd_cvm", "dt_refer"]].assign(data_corte=[str(d) for d in avaliadas.data_corte])
    out: np.ndarray = acontecimentos.demora_e_reentregas(universo, entregas, entregas.iloc[:0]).demora.to_numpy(float)
    return out


def calcula(fontes: Fontes, exercicio: int, serie_do_cdi: Path, hoje: date) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Todas as DFPs do exercício, com a situação de cada uma no corte e os sinais do v1; e as avaliadas, na ordem do
    código e da data, com o valor de cada braço e as duas listas. O lacre vem antes de qualquer leitura."""
    ano = abertura.garante_a_lista(exercicio, hoje)
    meta, contas = do_estudo_2._meta_e_contas(fontes, ano)
    with tempfile.TemporaryDirectory() as pasta:  # o motor v1 lê as contas de um CSV, como em data/base
        arquivo = Path(pasta) / f"contas_{ano}.csv.gz"
        contas.to_csv(arquivo, index=False)
        s = sinais_amostra.calcula(meta, Path(pasta), range(ano, ano + 1))
        contas = pd.read_csv(arquivo, dtype={"cd_cvm": str, "cd_conta": str, "ds_conta": str})
    for col in ("mscore", "dpo", "juro", "juro_implicito", "peso_nao_recorrente", "alavancagem"):  # o grupo vazio
        if col not in s.columns:
            s[col] = float("nan")
    com_sinais = (s.amostra == sinais_amostra.AMOSTRA_NF) & (s.plano == "nao_financeiro")
    taxas = taxas_do_cdi(serie_do_cdi, s.dt_refer[com_sinais])
    s = pd.concat([com_o_cdi(s[com_sinais], taxas), s[~com_sinais]]).loc[s.index]
    s, _ = sinais_amostra.alertas(s)
    for col in ("versao", "ultima_versao", "num_doc", "setor"):  # o setor, o do corte, só para a descrição da leitura
        s[col] = meta[col].values
    s = s.assign(codigo=s.cd_cvm.astype(int)).sort_values(["codigo", "dt_refer"], kind="stable", ignore_index=True)

    a = s[(s.amostra == sinais_amostra.AMOSTRA_NF) & s.avaliada.astype(bool)].reset_index(drop=True)
    a = a.assign(**{DEMORA: _demoras(a, fontes.indice_dfp(ano)), INDICE: _notas(a, contas, taxas)})
    return s, a.assign(**{f"lista_{b}": x for b, x in mu.listas(a, PLANO, BRACOS).items()})


# ----------------------------------------------------------------------------------------------------------------------
# O arquivo


def texto(avaliadas: pd.DataFrame, linhas: Sequence[str]) -> bytes:
    """O arquivo da lista, em bytes: o cabeçalho e o CSV em formato fixo, como o do estudo 2 (LF, 6 casas, 1 ou 0)."""
    buf = io.StringIO()
    buf.write("".join(f"{x}\n" for x in linhas))
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(COLUNAS)
    for r in avaliadas[list(COLUNAS)].itertuples(index=False):
        w.writerow([do_estudo_2.celula(FORMATO.get(c, c), v) for c, v in zip(COLUNAS, r, strict=True)])
    return buf.getvalue().encode("utf-8")


def le(conteudo: bytes) -> pd.DataFrame:
    """A lista lida de volta, com o tipo de cada coluna."""
    linhas = [x for x in conteudo.decode("utf-8").split("\n") if x and not x.startswith("#")]
    d = pd.read_csv(io.StringIO("\n".join(linhas)), dtype={"cd_cvm": str, "num_doc": str})
    return d.astype({"alavancagem": float, DEMORA: int, INDICE: float, "lista_demora": bool, "lista_indice": bool})


@dataclass(frozen=True)
class Feita:
    """Uma lista calculada, ainda sem gravar nada."""

    conteudo: bytes
    avaliadas: pd.DataFrame
    pendentes: list[str]  # "documento versão": as versões do corte que não estão nas cópias nem nas tabelas do ENET
    entradas: list[tuple[str, str]]
    contagens: dict[str, int | str]

    @property
    def sha256(self) -> str:
        return hashlib.sha256(self.conteudo).hexdigest()


def as_guardadas(exercicio: int, dados_brutos: Path, privados: Path, ate: date) -> Guardadas:
    """As cópias dos arquivos da CVM que a lista lê, guardadas até o dia dado."""
    quais = (("dfp", exercicio), ("fca", exercicio), (copias.CADASTRO, None))
    return {(c, a): copias.guardadas(dados_brutos, privados, c, a, ate) for c, a in quais}


def das_copias(exercicio: int, guardadas: Guardadas, dados_brutos: Path, serie: tuple[str, Path, str], ate: date,
               hoje: date) -> tuple[pd.DataFrame, pd.DataFrame, list[tuple[str, str]]]:  # fmt: skip
    """A conta de `calcula` com as cópias dadas, a série do CDI (o nome, o arquivo e o SHA-256) e as tabelas do ENET
    guardadas até o dia dado; e o nome e o SHA-256 de tudo o que foi lido."""
    nome_do_cdi, arquivo_do_cdi, sha_do_cdi = serie
    with tempfile.TemporaryDirectory() as pasta:
        cache = Path(pasta)
        fontes = copias.FontesDoCorte(guardadas, cache)
        _, e = fontes.escolhas(exercicio)
        copias.traz_do_enet(dados_brutos, cache, sorted(e.num_doc[~e.na_copia & e.num_doc.notna()], key=int), ate)
        todas, a = calcula(fontes, exercicio, arquivo_do_cdi, hoje)
        do_enet = sorted(todas.num_doc[todas.fonte == "enet"], key=int)
        tabelas = [(f"enet/{n}_con.csv", copias.sha256(enet.caminho_cache(cache, n))) for n in do_enet]
    return todas, a, [
        *((c.nome, c.sha256) for c in guardadas["dfp", exercicio]),
        *((c.nome, c.sha256) for k in (("fca", exercicio), (copias.CADASTRO, None)) for c in guardadas[k][-1:]),
        (nome_do_cdi, sha_do_cdi), (INDICE_CONGELADO.relative_to(base.RAIZ).as_posix(), INDICE_SHA256), *tabelas,
    ]  # fmt: skip


def cabecalho(commit: str, feita_em: date, entradas: Iterable[tuple[str, str]], avaliadas: int) -> list[str]:
    return [TITULO, f"# commit: {commit}", f"# python: {registro.versao_do_python()}",
            f"# requirements-lock.txt: {copias.sha256(do_estudo_2.LOCK)}", f"# feita_em: {feita_em}",
            *(f"# entrada: {nome} {sha}" for nome, sha in entradas), f"# avaliadas: {avaliadas}"]  # fmt: skip


def gera(exercicio: int, dados_brutos: Path, privados: Path, feita_em: date, commit: str, hoje: date) -> Feita:
    """A lista do exercício como no dia `feita_em`: só com o que estava guardado nele e, das cópias da CVM, só com as do
    prazo. Tudo o que é lido tem o SHA-256 do manifesto conferido."""
    abertura.garante_a_lista(exercicio, hoje)
    guardadas = as_guardadas(exercicio, dados_brutos, privados, min(feita_em, prazo(exercicio)))
    copias.confere_que_cobre(guardadas["dfp", exercicio], abertura.corte(exercicio))
    for (conjunto, ano), c in guardadas.items():  # no estudo 2, os dois também eram do dia da lista
        if not c or c[-1].guardada_em < abertura.corte(exercicio):
            nome = copias.nome_do_arquivo(conjunto, ano)
            raise _para(f"a cópia mais nova de {nome} é de antes do corte: guarde outra")
    serie = copias.serie_do_cdi(dados_brutos, feita_em)
    todas, a, entradas = das_copias(exercicio, guardadas, dados_brutos, serie, feita_em, hoje)
    mascara = dados_novos.mascara
    contagens: dict[str, int | str] = {
        "avaliadas": len(a), "na_lista_da_demora": int(a.lista_demora.sum()),
        "na_lista_do_indice": int(a.lista_indice.sum()), "sem_nota_do_indice": mascara(int(a[INDICE].isna().sum())),
        "sem_a_versao_do_corte": mascara(int(todas.status.isin(SEM_A_VERSAO).sum())),
    }  # fmt: skip
    conteudo = texto(a, cabecalho(commit, feita_em, entradas, len(a)))
    return Feita(conteudo, a, do_estudo_2.pendentes_enet(todas), entradas, contagens)


# ----------------------------------------------------------------------------------------------------------------------
# O registro público e o comando


def registradas() -> dict[str, dict[str, Any]]:
    """O registro público das listas, por exercício (vazio antes da primeira)."""
    if not REGISTRO_DAS_LISTAS.exists():
        return {}
    out: dict[str, dict[str, Any]] = json.loads(REGISTRO_DAS_LISTAS.read_text(encoding="utf-8"))
    return out


def _de_novo(exercicio: int, dados_brutos: Path, privados: Path, hoje: date) -> tuple[Feita, str]:
    """A lista registrada, feita outra vez com o que estava guardado naquele dia, e o SHA-256 do registro."""
    if (r := registradas().get(str(exercicio))) is None:
        raise _para(f"a lista de {exercicio} não está registrada")
    feita = gera(exercicio, dados_brutos, privados, date.fromisoformat(r["feita_em"]), r["commit"], hoje)
    return feita, r["sha256"]


def refaz(exercicio: int, dados_brutos: Path, privados: Path, hoje: date) -> Feita:
    """A lista registrada, refeita; se o SHA-256 do arquivo não for o registrado, a leitura para aqui."""
    feita, esperado = _de_novo(exercicio, dados_brutos, privados, hoje)
    if feita.sha256 != esperado:
        raise _para(f"a lista de {exercicio} refeita não é o registrado; nada é cruzado")
    return feita


def sem_mudanca_local(*caminhos: str) -> None:
    """Tudo o que está nestes caminhos já está num commit."""
    if do_estudo_2._git("status", "--porcelain", "--", *caminhos):
        raise _para(f"há mudança fora de um commit em {', '.join(caminhos)}")


def _commit_limpo() -> str:
    sem_mudanca_local("chiocca", "requirements-lock.txt", INDICE_CONGELADO.relative_to(base.RAIZ).as_posix())
    return do_estudo_2._git("rev-parse", "HEAD")


def main(argv: Sequence[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    p.add_argument("exercicio", type=int, help="de 2026 a 2030")
    p.add_argument("--dados-brutos", type=Path, required=True, help="um clone do ramo dados-brutos")
    p.add_argument("--privados", type=Path, required=True, help="um clone do chiocca-dados-privados")
    p.add_argument("--saida", type=Path, help="padrão: resultados/dois_bracos/lista_<exercício>.csv")
    p.add_argument("--pendentes", type=Path, help="só grava as versões do corte que vêm do ENET e para")
    p.add_argument("--perdidas", type=Path, help="as versões do corte já procuradas no ENET e não achadas")
    p.add_argument("--conferir", action="store_true", help="refaz a lista registrada, confere o SHA-256 e não grava")
    a = p.parse_args(argv)
    ano, hoje = a.exercicio, _hoje()
    if ano not in abertura.EXERCICIOS:
        raise _para("as listas do texto são as dos exercícios de 2026 a 2030")
    if a.conferir:
        feita, esperado = _de_novo(ano, a.dados_brutos, a.privados, hoje)
        igual = feita.sha256 == esperado
        print(f"lista de {ano} refeita: SHA-256 {feita.sha256}, {'igual ao' if igual else 'DIFERENTE do'} registrado")
        return 0 if igual else 1
    if str(ano) in registradas():
        raise _para(f"a lista de {ano} já está registrada e não é gravada de novo")
    commit = _commit_limpo()
    feita = gera(ano, a.dados_brutos, a.privados, hoje, commit, hoje)
    if a.pendentes:
        a.pendentes.parent.mkdir(parents=True, exist_ok=True)
        a.pendentes.write_text("".join(f"{x}\n" for x in feita.pendentes), encoding="utf-8")
        print(f"versões do corte a procurar no ENET: {len(feita.pendentes)}")
        return 0
    procuradas = set(a.perdidas.read_text(encoding="utf-8").splitlines()) if a.perdidas else set()
    if faltam := set(feita.pendentes) - procuradas:
        raise _para(f"{len(faltam)} versões do corte não estão nas cópias nem foram procuradas no ENET (--pendentes)")
    if gera(ano, a.dados_brutos, a.privados, hoje, commit, hoje).conteudo != feita.conteudo:
        raise _para("a conta não deu o mesmo arquivo duas vezes; nada foi gravado")
    saida = a.saida or SAIDA / f"lista_{ano}.csv"
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_bytes(feita.conteudo)
    todas = registradas() | {str(ano): {
        "feita_em": hoje.isoformat(), "no_prazo": hoje <= prazo(ano), "commit": commit,
        "python": registro.versao_do_python(), "requirements_lock_sha256": copias.sha256(do_estudo_2.LOCK),
        "sha256": feita.sha256, "bytes": len(feita.conteudo), "entradas": [list(x) for x in feita.entradas],
        "contagens": feita.contagens,
    }}  # fmt: skip
    REGISTRO_DAS_LISTAS.write_text(json.dumps(todas, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"lista de {ano} gravada, igual nas duas vezes: SHA-256 {feita.sha256}")
    print(", ".join(f"{k.replace('_', ' ')}: {v}" for k, v in feita.contagens.items()))
    print("O arquivo vai só para Roberto, e a cópia sai do ambiente nesta sessão.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
