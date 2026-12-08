"use client";

// A página "não encontrada" (404), em PT e EN, na identidade visual da mudança 10 da proposta de UX (decisão de
// Roberto de 07/12/2026): o título, uma frase e dois caminhos de volta. Na exportação estática, vira o 404.html.
import Link from "next/link";
import { useIdioma } from "@/lib/idioma";

export default function NaoEncontrada() {
  const { t } = useIdioma();
  return (
    <section className="nao-encontrada" aria-labelledby="titulo-404">
      <p className="rotulo">404</p>
      <h1 id="titulo-404">{t.nao_encontrada_titulo}</h1>
      <p>{t.nao_encontrada_txt}</p>
      <p className="nao-encontrada-acoes">
        <Link href="/" className="botao">
          {t.nao_encontrada_voltar}
        </Link>
        <Link href="/metodo" className="botao leve">
          {t.nao_encontrada_metodo}
        </Link>
      </p>
    </section>
  );
}
