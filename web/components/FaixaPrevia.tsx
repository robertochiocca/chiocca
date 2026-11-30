"use client";

// A faixa fixa da prévia da proposta de UX (só no build com NEXT_PUBLIC_PREVIA=1, publicado em /chiocca/previa/):
// "prévia, não é o site oficial", sempre visível no pé da tela. Decisão de Roberto de 30/11/2026, para o teste com 3
// tarefas (docs/ux-proposta.md, seção f).
import { useIdioma } from "@/lib/idioma";

export default function FaixaPrevia() {
  const { t } = useIdioma();
  return (
    <div className="faixa-previa" role="note">
      {t.previa}
    </div>
  );
}
