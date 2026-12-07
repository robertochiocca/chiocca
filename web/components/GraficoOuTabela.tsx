"use client";

// "Ver como tabela" em todo gráfico (acessibilidade da mudança 10 da proposta de UX, decisão de Roberto de 07/12/2026):
// um botão troca o desenho por uma tabela com os mesmos números, com cabeçalhos de coluna e de linha para o leitor de
// tela, e volta ao gráfico. Os números da tabela são os mesmos do desenho; nada é escrito à mão.
import { useId, useState, type ReactNode } from "react";
import type { Textos } from "@/lib/textos";

export default function GraficoOuTabela({
  legenda,
  cabecalhos,
  linhas,
  t,
  children,
}: {
  legenda: string;
  cabecalhos: string[];
  linhas: string[][];
  t: Textos;
  children: ReactNode;
}) {
  const [tabela, setTabela] = useState(false);
  const id = useId();
  return (
    <div className="grafico-ou-tabela">
      <div id={id}>
        {tabela ? (
          <div className="tabela">
            <table>
              <caption className="rotulo">{legenda}</caption>
              <thead>
                <tr>
                  {cabecalhos.map((c) => (
                    <th key={c} scope="col">
                      {c}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {linhas.map((l, i) => (
                  <tr key={i}>
                    {l.map((c, j) =>
                      j === 0 ? (
                        <th key={j} scope="row">
                          {c}
                        </th>
                      ) : (
                        <td key={j}>{c}</td>
                      ),
                    )}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          children
        )}
      </div>
      <button type="button" className="botao leve botao-tabela" aria-controls={id} onClick={() => setTabela(!tabela)}>
        {tabela ? t.ver_grafico : t.ver_tabela}
      </button>
    </div>
  );
}
