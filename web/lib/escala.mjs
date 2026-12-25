// O provável erro de escala da companhia (decisão de Roberto de 25/12/2026): quando todas as contas destacadas no
// comparativo da DFP seguinte mudam exatamente mil vezes, no mesmo sentido (todas mil vezes maiores ou todas mil vezes
// menores), a diferença é da escala em que a companhia entregou uma das duas demonstrações (reais ou mil reais), não do
// resultado. Calculado na tela, com os campos que o JSON da investigação já tem; nem o JSON nem o PDF mudam.

/** @param {Array<{valor: number, valor_comparativo: number}>} destacadas */
export function erroDeEscala(destacadas) {
  const mil = (de, para) => destacadas.every((x) => x[de] !== 0 && x[para] === x[de] * 1000);
  return destacadas.length > 0 && (mil("valor", "valor_comparativo") || mil("valor_comparativo", "valor"));
}
