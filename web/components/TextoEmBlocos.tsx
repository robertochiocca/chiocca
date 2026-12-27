// Um texto em blocos (chiocca/v2/texto_em_blocos.py), como o da autópsia da Americanas: títulos, parágrafos, listas,
// tabelas e o quadro do resumo, com negrito, ênfase e links. Tudo é texto: nada do JSON é lido como HTML.
import Link from "next/link";
import { Fragment } from "react";
import type { BlocoDoTexto, TrechoDoTexto } from "@/lib/tipos";

/** O site oficial: um link do texto para outra página dele abre nesta aba; os outros abrem numa aba nova. */
const SITE = "https://robertochiocca.github.io/chiocca/";

function Trechos({ trechos }: { trechos: TrechoDoTexto[] }) {
  return trechos.map((x, i) => {
    let no: React.ReactNode = x.texto;
    if (x.link?.startsWith(SITE)) no = <Link href={`/${x.link.slice(SITE.length).replace(/\/$/, "")}`}>{no}</Link>;
    else if (x.link)
      no = (
        <a href={x.link} rel="noopener noreferrer" target="_blank">
          {no}
        </a>
      );
    if (x.enfase) no = <em>{no}</em>;
    if (x.forte) no = <strong>{no}</strong>;
    return <Fragment key={i}>{no}</Fragment>;
  });
}

/** A tabela do texto: com números, rola dentro da caixa; só de texto, vira fichas no celular (cada linha, uma ficha, com
 * o nome da coluna antes de cada valor). */
function Tabela({ bloco }: { bloco: Extract<BlocoDoTexto, { tipo: "tabela" }> }) {
  const numeros = bloco.colunas.some((c) => c.numero);
  const classe = (i: number) => (bloco.colunas[i].numero ? "num" : undefined);
  return (
    <div className="tabela">
      <table className={numeros ? undefined : "fichas"}>
        <thead>
          <tr>
            {bloco.colunas.map((c, i) => (
              <th key={i} scope="col" className={classe(i)}>
                <Trechos trechos={c.trechos} />
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {bloco.linhas.map((linha, n) => (
            <tr key={n}>
              {linha.map((celula, i) => (
                <td key={i} className={classe(i)} data-rotulo={`${bloco.colunas[i].trechos.map((x) => x.texto).join("")}:`}>
                  <Trechos trechos={celula} />
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default function TextoEmBlocos({ blocos }: { blocos: BlocoDoTexto[] }) {
  return blocos.map((b, i) => {
    switch (b.tipo) {
      case "titulo": {
        const Titulo = b.nivel === 1 ? "h1" : "h2";
        return (
          <Titulo key={i}>
            <Trechos trechos={b.trechos} />
          </Titulo>
        );
      }
      case "paragrafo":
        return (
          <p key={i}>
            <Trechos trechos={b.trechos} />
          </p>
        );
      case "lista":
        return (
          <ul key={i}>
            {b.itens.map((item, n) => (
              <li key={n}>
                <Trechos trechos={item} />
              </li>
            ))}
          </ul>
        );
      case "tabela":
        return <Tabela key={i} bloco={b} />;
      case "resumo":
        return (
          <div key={i} className="quadro">
            <TextoEmBlocos blocos={b.blocos} />
          </div>
        );
    }
  });
}
