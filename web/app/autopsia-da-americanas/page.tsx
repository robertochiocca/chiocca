"use client";

// A autópsia da Americanas (decisão de Roberto de 25/12/2026: a prévia vira página do site): o que o Chiocca mostra com
// o que era público em 30/04/2022, e o que mudou depois. O texto inteiro vem da rota /autopsia-da-americanas (na
// demonstração estática, demo/autopsia-da-americanas.json), que o monta dos números do JSON versionado
// (chiocca/v2/autopsia_pagina.py); nada é escrito à mão aqui.
import { useEffect, useState } from "react";
import TextoEmBlocos from "@/components/TextoEmBlocos";
import { api, FalhaApi } from "@/lib/api";
import { useIdioma } from "@/lib/idioma";
import type { AutopsiaDaAmericanas } from "@/lib/tipos";

/** O arquivo no repositório, num commit: o endereço abre sempre o mesmo conteúdo. */
const endereco = (n: AutopsiaDaAmericanas["numeros"]) => `https://github.com/robertochiocca/chiocca/blob/${n.commit}/${n.arquivo}`;

export default function PaginaAutopsia() {
  const { idioma, t } = useIdioma();
  const [a, setA] = useState<AutopsiaDaAmericanas | null>(null);
  const [erro, setErro] = useState<string | null>(null);
  useEffect(() => {
    api
      .autopsia()
      .then(setA)
      .catch((x) => setErro(x instanceof FalhaApi ? x.message : t.erro));
  }, [t]);
  if (erro) return <p className="erro">{erro}</p>;
  if (!a) return <p className="discreto">{t.carregando}</p>;
  const [antes, depois] = t.autopsia_fonte.split("{link}");
  return (
    <article className="texto-corrido">
      <TextoEmBlocos blocos={a.texto[idioma]} />
      <p className="discreto fonte-do-texto">
        {antes}
        <a href={endereco(a.numeros)} rel="noopener noreferrer" target="_blank">
          {t.autopsia_fonte_link}
        </a>
        {depois}
      </p>
    </article>
  );
}
