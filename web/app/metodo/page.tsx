"use client";

// "Método", a página para pesquisadores (mudança 4 da proposta de UX, docs/ux-proposta.md, aprovada por Roberto em
// 30/11/2026): o resultado honesto do estudo 1 primeiro, em linguagem simples (os acertos do motor e os da regra
// simples, o teste contra o acaso, a taxa de alerta e o pré-registro), e seis destinos a um clique. Os números vêm do
// mesmo JSON de "Como o motor foi testado" (a API lê docs/resultados_numeros.json); nada é escrito à mão.
import Link from "next/link";
import { useEffect, useState } from "react";
import { api, FalhaApi } from "@/lib/api";
import { data, decimal, inteiro, pct } from "@/lib/formato";
import { useIdioma } from "@/lib/idioma";
import { COMO_REPRODUZIR, fmt, REPOSITORIO } from "@/lib/textos";
import type { ComoTestado } from "@/lib/tipos";

export default function PaginaMetodo() {
  const { idioma, t } = useIdioma();
  const [c, setC] = useState<ComoTestado | null>(null);
  const [erro, setErro] = useState<string | null>(null);
  useEffect(() => {
    api
      .comoTestado()
      .then(setC)
      .catch((x) => setErro(x instanceof FalhaApi ? x.message : t.erro));
  }, [t]);
  if (erro) return <p className="erro">{erro}</p>;
  if (!c) return <p className="discreto">{t.carregando}</p>;
  const i = (v: number) => inteiro(v, idioma);
  const doc = c.documentos[idioma];
  const externo = (caminho: string, rotulo: string) => (
    <a href={`${REPOSITORIO}${caminho}`} rel="noopener noreferrer" target="_blank">
      {rotulo} ↗
    </a>
  );
  return (
    <>
      <h1>{t.metodo_titulo}</h1>
      <p className="rotulo">{t.metodo_intro}</p>

      <section id="resultado" className="secao" aria-labelledby="titulo-resultado">
        <h2 id="titulo-resultado">{t.metodo_resultado}</h2>
        <div className="cartao resultado-honesto">
          <p className="resultado-principal">
            {fmt(t.metodo_acertos, { a: i(c.acerto.acertados), n: i(c.acerto.acertaveis), b: i(c.acerto.acertados_boba) })}
          </p>
          <p>
            {fmt(t.metodo_acaso, {
              e: decimal(c.acaso.esperado_sem_independencia, idioma, 2),
              obs: i(c.acaso.observados),
              p: pct(c.acaso.p_sem_independencia, idioma),
            })}
          </p>
          <p>
            {fmt(t.metodo_taxa, {
              t: pct(c.taxa_de_alerta.nao_financeiras, idioma),
              a: c.dados.primeiro_exercicio,
              b: c.dados.ultimo_exercicio,
            })}
          </p>
          <p>{fmt(t.metodo_publicado, { d: data(c.pre_registro.assinatura, idioma), e: i(c.pre_registro.emendas) })}</p>
        </div>
      </section>

      <section className="secao" aria-labelledby="titulo-destinos">
        <h2 id="titulo-destinos">{t.metodo_destinos}</h2>
        <ul className="destinos">
          <li>
            <Link href="/como-o-motor-foi-testado">{t.destino_testado} →</Link>
          </li>
          <li>{externo(doc.pre_registro, t.destino_pre_registro)}</li>
          <li>{externo(doc.resumo, t.destino_resumo)}</li>
          <li>{externo(doc.ficha_do_motor, t.destino_ficha)}</li>
          <li>{externo(doc.analises, t.destino_analises)}</li>
          <li>{externo(COMO_REPRODUZIR[idioma], t.destino_reproduzir)}</li>
        </ul>
      </section>
    </>
  );
}
