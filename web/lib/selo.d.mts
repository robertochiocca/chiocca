import type { SeloDeProva } from "./tipos";
export const SELO_DA_REGRA: Readonly<Record<string, SeloDeProva>>;
export const SELOS_QUE_GERAM_ALERTA: readonly SeloDeProva[];
export const DATA_DA_AVALIACAO_SECUNDARIA: string;
export function seloDaRegra(sinal: string): SeloDeProva | null;
export function geraAlerta(sinal: string): boolean;
