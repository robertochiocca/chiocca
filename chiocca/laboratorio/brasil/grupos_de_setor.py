"""O tamanho dos grupos de setor no Brasil e nos EUA, para a ficha em rascunho do índice de pesos iguais, versão 2
(BR-EXP-009, pedido de Roberto de 26/12/2026: "com que tamanho de grupo o setor funciona no Brasil").

Só conta companhias por setor e exercício. Não lê nenhum acontecimento, não calcula ingrediente nem nota e não escolhe
nada. Os universos são os das fichas do índice: as não financeiras avaliadas pelo v1, de 2010 a 2016 no Brasil e de 2011
a 2016 nos EUA. No Brasil, conta também 2017 a 2022, para ver se os grupos encolheram.

O setor do Brasil é o da base: o do FCA entregue até o corte ou, sem ele, o do cadastro da CVM, que é o de hoje. As
holdings têm uma categoria própria por setor ("Emp. Adm. Part. - Energia Elétrica"); aqui, cada uma entra no setor dela.
Três setores aparecem com dois nomes, e aqui cada um tem um só. Nos EUA, o setor são os dois primeiros dígitos do SIC.

Uso: `python -m chiocca.laboratorio.brasil.grupos_de_setor` (grava `DESTINO`, só com contagens; recusa se já existir)
"""

from __future__ import annotations

import sys
from collections.abc import Sequence
from typing import Any

import pandas as pd

from chiocca.base import RAIZ
from chiocca.laboratorio import reserva, reserva_br, saida
from chiocca.laboratorio.brasil import br_exp_001 as e1
from chiocca.laboratorio.eua.us_exp_006_v2 import setor as setor_do_sic

DESTINO = RAIZ / "docs" / "laboratorio" / "brasil" / "conferencias" / "BR-EXP-009-v1.json"
MINIMOS = (10, 15, 20, 30)
BRASIL, EUA = ((2010, 2016), (2017, 2022)), (2011, 2016)
HOLDING = "Emp. Adm. Part. - "
DOIS_NOMES = {
    "Const. Civil, Mat. Const. e Decoração": "Construção Civil, Mat. Constr. e Decoração",
    "Máqs., Equip., Veíc. e Peças": "Máquinas, Equipamentos, Veículos e Peças",
    "Serviços Médicos": "Serviços médicos",
}
CHAVE = ["exercicio", "cd_cvm", "dt_refer"]
DOS_EUA = ("cd_cvm", "amostra", "avaliada", "sic")


def junta(setor: str | None) -> str | None:
    """O setor da holding é o das companhias dela, e cada setor tem um nome só."""
    if not isinstance(setor, str):
        return None
    nome = setor.removeprefix(HOLDING)
    return DOIS_NOMES.get(nome, nome)


def tamanhos(t: pd.DataFrame, minimos: Sequence[int] = MINIMOS) -> list[dict[str, Any]]:
    """Para cada tamanho mínimo de grupo: quantas empresa-anos têm um grupo desse tamanho no próprio exercício, quantos
    grupos há e quantas ficam sem grupo (o menor e o maior número entre os exercícios)."""
    por = t.groupby(["exercicio", "setor"]).cd_cvm
    companhias, no_grupo = por.nunique(), por.transform("nunique").fillna(0)
    out = []
    for k in minimos:
        com, exercicios = no_grupo >= k, sorted(set(t.exercicio))
        grupos = (companhias >= k).groupby("exercicio").sum().reindex(exercicios, fill_value=0)
        sem = (~com).groupby(t.exercicio).sum()
        out.append({
            "minimo": k,
            "empresa_anos_com_grupo": int(com.sum()),
            "parte": round(float(com.mean()), 4),
            "grupos_por_exercicio": [int(grupos.min()), int(grupos.max())],
            "sem_grupo_por_exercicio": [int(sem.min()), int(sem.max())],
        })  # fmt: skip
    return out


def do_brasil() -> pd.DataFrame:
    s = reserva_br.le_sinais_do_estudo_1()
    s = s.iloc[e1.universo_da_ficha(s)][CHAVE]
    t = s.merge(reserva_br.le_empresa_ano()[[*CHAVE, "setor", "origem_setor"]], on=CHAVE, how="left",
                validate="one_to_one")  # fmt: skip
    return t.assign(setor=t.setor.map(junta))


def dos_eua() -> pd.DataFrame:
    t = reserva.le_tabela(DOS_EUA)
    t = t[(t.amostra == "nao_financeira") & t.avaliada.astype(bool) & t.exercicio.between(*EUA)].reset_index(drop=True)
    return t.assign(setor=t.sic.map(setor_do_sic))


def conta(brasil: pd.DataFrame, eua: pd.DataFrame) -> dict[str, Any]:
    def periodo(t: pd.DataFrame, de: int, ate: int) -> tuple[pd.DataFrame, dict[str, Any]]:
        p = t[t.exercicio.between(de, ate)]
        return p, {"empresa_anos": len(p), "setores": int(p.setor.nunique()), "por_minimo": tamanhos(p)}

    out: dict[str, Any] = {
        "gerado_por": "python -m chiocca.laboratorio.brasil.grupos_de_setor",
        "o_que_e": "o tamanho dos grupos de setor por exercício, sem acontecimento, sem ingrediente e sem nota",
        "brasil": {},
        "eua": {},
    }
    for de, ate in BRASIL:
        p, r = periodo(brasil, de, ate)
        origem = p.origem_setor.value_counts()
        r["setor_do_cadastro_de_hoje"] = int(origem.get("cadastro", 0))
        out["brasil"][f"{de}-{ate}"] = r
    out["eua"][f"{EUA[0]}-{EUA[1]}"] = periodo(eua, *EUA)[1]
    return out


def main() -> int:
    print(saida.grava(conta(do_brasil(), dos_eua()), DESTINO).relative_to(RAIZ))
    return 0


if __name__ == "__main__":
    sys.exit(main())
