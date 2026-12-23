// A fonte do caso do gabarito (decisão de Roberto de 22/12/2026, opção a): endereço vira link; citação (o processo
// pelo número e pela data, BR-19) aparece como texto, sem link, em PT e EN. Quais casos do gabarito têm citação:
// tests/test_v2_gh_pages.py, pela leitura da demonstração.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";
import { ehEndereco } from "../lib/fonte.mjs";

const WEB = join(dirname(fileURLToPath(import.meta.url)), "..");
const fonte = (p) => readFileSync(join(WEB, p), "utf-8");

test("endereço é http ou https sem espaço; citação e vazio não são", () => {
  assert.ok(ehEndereco("https://conteudo.cvm.gov.br/x.pdf"));
  assert.ok(ehEndereco("http://exemplo.com/a?b=1"));
  for (const x of ["PAS CVM 19957.000000/2000-00 (voto, julgado em 01/01/2020)", "", " https://x", "https://a b", null, undefined, 3]) {
    assert.equal(ehEndereco(x), false, String(x));
  }
});

test("o cartão do caso só faz link de endereço; a citação aparece como texto, com rótulo em PT e EN", () => {
  const r = fonte("components/Resumo.tsx");
  assert.ok(r.includes('import { ehEndereco } from "@/lib/fonte.mjs";'));
  assert.ok(r.includes("{c.fonte && ehEndereco(c.fonte) && ("));
  assert.ok(r.includes("{c.fonte && !ehEndereco(c.fonte) && ("));
  assert.equal(r.match(/<a href=\{c\.fonte\}/g).length, 1);
  const citacao = r.slice(r.indexOf("{c.fonte && !ehEndereco(c.fonte) && ("));
  assert.ok(!citacao.slice(0, citacao.indexOf(")}")).includes("<a"), "a citação não vira link");
  const t = fonte("lib/textos.ts");
  assert.ok(t.includes('    caso_fonte_citacao: "Fonte do caso",') && t.includes('    caso_fonte_citacao: "Case source",'));
});
