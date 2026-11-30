// O limite escrito antes de cada regra do estudo 1, lido do texto da regra que a API manda (o campo `regra` do achado,
// gerado no Python a partir do pré-registro): o M-score (M > −1,78), o juro implícito (CDI médio + 10 p.p.) e as regras
// de decil (≥ percentil 90 dos calculáveis na data: o valor do corte na data, quando a API o traz). Sem número no texto,
// nada é inventado: volta null e a tela mostra só a frase. Usado pela barra do "Resumo em 30 segundos" (mudança 2 da
// proposta de UX, aprovada por Roberto em 30/11/2026).

/** Um número escrito em PT (1.234,5) ou EN (1,234.5), com o sinal de menos tipográfico ou o hífen. */
export function numeroDoTexto(s, idioma) {
  let x = s.replace("−", "-").trim();
  x = idioma === "pt" ? x.replace(/\.(?=\d{3}\b)/g, "").replace(",", ".") : x.replace(/,(?=\d{3}\b)/g, "");
  const n = Number(x);
  return Number.isFinite(n) ? n : null;
}

const NUMERO = "([−-]?\\d[\\d.,]*\\d|[−-]?\\d)";
const PADROES = {
  mscore: new RegExp(`M > ${NUMERO}`),
  juro: new RegExp(`\\+ ${NUMERO} p\\.p\\.`),
};
// regras de decil: o último ": número" antes do fecho do parêntese ("na data: 30,3 dias)")
const DECIL = new RegExp(`: ${NUMERO}[^:()]*\\)\\s*$`);

/** O limite da regra de um sinal, ou null se o texto não traz o número. Todas as regras do estudo 1 alertam acima do
 * limite (o valor maior é o mais incomum). */
export function limiteDaRegra(sinal, regra, idioma) {
  if (typeof regra !== "string") return null;
  const m = regra.match(PADROES[sinal] ?? DECIL);
  return m ? numeroDoTexto(m[1], idioma) : null;
}

/** As posições (0 a 100) do valor e do limite numa régua que mostra os dois, com folga dos dois lados. */
export function posicoesNaRegua(valor, limite) {
  const lo = Math.min(valor, limite);
  const hi = Math.max(valor, limite);
  const folga = (hi - lo || Math.abs(limite) || 1) * 0.5;
  const a = lo - folga;
  const b = hi + folga;
  const pos = (x) => Math.round(((x - a) / (b - a)) * 1000) / 10;
  return { valor: pos(valor), limite: pos(limite) };
}
