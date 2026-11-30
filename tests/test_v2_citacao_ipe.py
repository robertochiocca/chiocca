"""O assunto dos fatos relevantes no PDF da investigação sai como citação do documento entregue à CVM, entre aspas e
com a data de entrega (complemento do BR-02, decisão de Roberto de 30/11/2026): é o texto da companhia, não do Chiocca,
e é a única exceção à regra de nenhum texto exibido dizer "fraude"."""

from __future__ import annotations

import json

from chiocca.v2 import exemplos, pdf_investigacao


def test_assunto_entre_aspas_com_a_data_no_pdf() -> None:
    for lang in ("pt", "en"):
        inv = json.loads((exemplos.PASTA / f"{exemplos.nome(lang, '2024-12-31')}.json").read_text(encoding="utf-8"))
        linhas = pdf_investigacao._fatos(inv["o_que_se_sabia"]["fatos_e_comunicados"], inv["data_referencia"], lang)
        citadas = [x for x in linhas if "fraude" in x.lower()]
        assert citadas, lang
        data = "13/06/2023" if lang == "pt" else "2023-06-13"
        assert all(x.startswith(f"- {data}: “") and "”" in x for x in citadas), citadas
        assert any("citação do documento" in x or "quoted from the filing" in x for x in linhas)
