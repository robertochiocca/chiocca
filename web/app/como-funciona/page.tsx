"use client";

// Como funciona (aprovada por Roberto em 26/12/2026: a prévia vira página do site): o caminho de um alerta, do balanço
// à resposta, para quem nunca leu um balanço, com um exemplo só, a Americanas. O texto e os números vêm de
// lib/como_funciona.json, escrito por script (chiocca/v2/como_funciona.py) e conferido por teste; nada é escrito à mão
// aqui. Ele não passa pela API, porque a página diz "Um alerta não prova fraude", e essa palavra não sai na API.
import TextoEmBlocos from "@/components/TextoEmBlocos";
import conteudo from "@/lib/como_funciona.json";
import { useIdioma } from "@/lib/idioma";
import type { ComoFunciona } from "@/lib/tipos";

const { texto, fonte } = conteudo as ComoFunciona;

export default function PaginaComoFunciona() {
  const { idioma } = useIdioma();
  return (
    <article className="texto-corrido">
      <TextoEmBlocos blocos={texto[idioma]} />
      <div className="discreto fonte-do-texto">
        <TextoEmBlocos blocos={fonte[idioma]} />
      </div>
    </article>
  );
}
