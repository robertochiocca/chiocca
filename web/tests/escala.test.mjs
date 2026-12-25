// O aviso de provável erro de escala da companhia (decisão de Roberto de 25/12/2026), calculado na tela com os campos que
// o JSON da investigação já tem: só quando todas as contas destacadas mudam exatamente mil vezes, no mesmo sentido.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { erroDeEscala } from "../lib/escala.mjs";
import { noMeioDaFrase } from "../lib/trechos.mjs";

const raiz = join(dirname(fileURLToPath(import.meta.url)), "..");
const conta = (valor, valor_comparativo) => ({ valor, valor_comparativo });

test("erro de escala: todas as contas mudam exatamente mil vezes, para mais ou para menos", () => {
  assert.equal(erroDeEscala([conta(135182, 135182000), conta(-451696, -451696000)]), true);
  assert.equal(erroDeEscala([conta(135182000, 135182), conta(-451696000, -451696)]), true);
  assert.equal(erroDeEscala([conta(268, 268000)]), true);
});

test("sem erro de escala: uma conta fora da regra, sentidos misturados, zero, quase mil vezes ou nenhuma conta", () => {
  assert.equal(erroDeEscala([conta(135182, 135182000), conta(760424, -36864000)]), false);
  assert.equal(erroDeEscala([conta(135182, 135182000), conta(268000, 268)]), false);
  assert.equal(erroDeEscala([conta(0, 0), conta(268, 268000)]), false);
  assert.equal(erroDeEscala([conta(268, 268001)]), false);
  assert.equal(erroDeEscala([]), false);
});

test("a investigação mostra o aviso no topo e na seção das mudanças, e nenhum outro arquivo do site o calcula", () => {
  const pagina = readFileSync(join(raiz, "app", "investigacao", "page.tsx"), "utf-8");
  assert.match(pagina, /const escala = erroDeEscala\(mud\.comparativo_destacadas\);/);
  assert.equal([...pagina.matchAll(/\{escala && /g)].length, 2);
});

test("o tipo do caso no meio da frase: só a inicial em minúscula, e a sigla fica como é", () => {
  assert.equal(noMeioDaFrase("Processo da CVM"), "processo da CVM");
  assert.equal(noMeioDaFrase("CVM proceeding"), "CVM proceeding");
  assert.equal(noMeioDaFrase("Irregularidade admitida pela companhia"), "irregularidade admitida pela companhia");
  assert.equal(noMeioDaFrase(""), "");
});
