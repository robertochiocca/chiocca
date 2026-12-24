"use client";

// O selo de prova de cada regra do estudo 1 (decisões de Roberto de 24/12/2026; política de sinais, seção 4): "Em
// teste" (as regras das não financeiras, na avaliação secundária do estudo 2), "Exploratório" (a regra das
// financeiras, que não gera alerta) e "Testado" (para quando houver). Ao tocar no selo, abre a frase aprovada logo
// abaixo, com o link para a página "Estado do Chiocca"; ao passar o mouse, a mesma frase aparece no título. Não se
// confunde com o `Selo` (o estado do alerta: "Em alerta", "Sem alerta", "Descrição"...).
import Link from "next/link";
import { useEffect, useId, useState } from "react";
import { data as fdata } from "@/lib/formato";
import { useIdioma } from "@/lib/idioma";
import { DATA_DA_AVALIACAO_SECUNDARIA } from "@/lib/selo.mjs";
import { fmt } from "@/lib/textos";
import type { SeloDeProva as Tipo } from "@/lib/tipos";

export default function SeloDeProva({ selo }: { selo: Tipo }) {
  const { idioma, t } = useIdioma();
  const [aberto, setAberto] = useState(false);
  const id = useId();
  useEffect(() => {
    if (!aberto) return;
    const aoTeclar = (e: KeyboardEvent) => e.key === "Escape" && setAberto(false);
    document.addEventListener("keydown", aoTeclar);
    return () => document.removeEventListener("keydown", aoTeclar);
  }, [aberto]);
  const rotulo = t.selo_prova[selo];
  const frase = fmt(t.selo_prova_frase[selo], { d: fdata(DATA_DA_AVALIACAO_SECUNDARIA, idioma) });
  return (
    <span className="selo-prova-envolto">
      <button
        type="button"
        className={`selo-prova selo-prova-${selo}`}
        aria-expanded={aberto}
        aria-controls={id}
        aria-label={fmt(t.selo_prova_rotulo, { s: rotulo })}
        title={frase}
        onClick={() => setAberto(!aberto)}
      >
        <span>{rotulo}</span>
      </button>
      {aberto && (
        <span id={id} role="note" className="ajuda-caixa">
          {frase} <Link href="/estado-do-chiocca">{t.nav_estado}</Link>{" "}
          <button type="button" className="botao leve pequeno" onClick={() => setAberto(false)}>
            {t.fechar}
          </button>
        </span>
      )}
    </span>
  );
}
