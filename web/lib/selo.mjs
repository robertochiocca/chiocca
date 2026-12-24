// O selo de cada regra do estudo 1 nas telas da investigação (decisões de Roberto de 24/12/2026; política de sinais,
// seção 4): as três regras das não financeiras estão na avaliação secundária do estudo 2 ("em_teste"); a regra das
// financeiras não está em nenhum teste pré-registrado com critério ("exploratorio") e não gera alerta. A fonte é a
// rota /estado-do-chiocca (chiocca/v2/estado.py); estas constantes ficam no site para que nenhuma tela dependa de um
// segundo arquivo para não chamar de alerta a regra das financeiras, e um teste (tests/selo.test.mjs) as confere com
// a resposta guardada da rota (tests/contrato/estado.json), que o Python confere com a rota.

export const SELO_DA_REGRA = Object.freeze({
  mscore: "em_teste",
  dpo: "em_teste",
  juro: "em_teste",
  peso_nao_recorrente: "exploratorio",
});

/** Só a regra que está num teste pré-registrado com critério gera alerta. */
export const SELOS_QUE_GERAM_ALERTA = Object.freeze(["em_teste", "testado"]);

/** A data da avaliação secundária do estudo 2 (pré-registro, seção 6), na frase do selo "em teste". */
export const DATA_DA_AVALIACAO_SECUNDARIA = "2027-05-31";

/** O selo da regra de um sinal; null para o que não tem regra (componentes do M-score, lucro sem caixa, contexto). */
export function seloDaRegra(sinal) {
  return Object.hasOwn(SELO_DA_REGRA, sinal) ? SELO_DA_REGRA[sinal] : null;
}

/** Se a regra do sinal pode gerar alerta no produto. */
export function geraAlerta(sinal) {
  return SELOS_QUE_GERAM_ALERTA.includes(seloDaRegra(sinal));
}
