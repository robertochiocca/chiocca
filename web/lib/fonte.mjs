// A fonte do caso do gabarito (decisão de Roberto de 22/12/2026, opção a): um endereço vira link; uma citação (o
// processo pelo número e pela data, quando o endereço traz nome de pessoa e fica só no repositório privado, BR-19)
// aparece como texto, sem link.

/** A fonte é um endereço (http ou https, sem espaço)? */
export function ehEndereco(fonte) {
  return typeof fonte === "string" && /^https?:\/\/\S+$/.test(fonte);
}
