// A fonte do caso do gabarito (decisão de Roberto de 22/12/2026, opção a): um endereço vira link; uma citação (o
// processo pelo número e pela data, quando o endereço traz nome de pessoa e fica só no repositório privado, BR-19)
// aparece como texto, sem link. A citação traz só o processo e a data do julgamento (decisão de Roberto de 23/12/2026),
// no formato "PAS CVM <processo>, julgado em dd/mm/aaaa"; o site a mostra na língua da página.

/** A fonte é um endereço (http ou https, sem espaço)? */
export function ehEndereco(fonte) {
  return typeof fonte === "string" && /^https?:\/\/\S+$/.test(fonte);
}

/** O processo e a data do julgamento (aaaa-mm-dd) de uma citação no formato do gabarito; null se não for uma. */
export function partesDaCitacao(fonte) {
  const m = typeof fonte === "string" ? /^(PAS CVM \S.*), julgado em (\d{2})\/(\d{2})\/(\d{4})$/.exec(fonte) : null;
  return m ? { processo: m[1], data: `${m[4]}-${m[3]}-${m[2]}` } : null;
}
