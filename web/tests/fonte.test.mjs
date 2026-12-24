// A fonte do caso do gabarito (decisão de Roberto de 22/12/2026, opção a): endereço vira link; citação (o processo
// pelo número e pela data, BR-19) aparece como texto, sem link, em PT e EN. Quais casos do gabarito têm citação:
// tests/test_v2_gh_pages.py, pela leitura da demonstração.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";
import { ehEndereco, partesDaCitacao } from "../lib/fonte.mjs";

const WEB = join(dirname(fileURLToPath(import.meta.url)), "..");
const fonte = (p) => readFileSync(join(WEB, p), "utf-8");

test("endereço é http ou https sem espaço; citação e vazio não são", () => {
  assert.ok(ehEndereco("https://conteudo.cvm.gov.br/x.pdf"));
  assert.ok(ehEndereco("http://exemplo.com/a?b=1"));
  for (const x of ["PAS CVM 19957.000000/2000-00 (voto, julgado em 01/01/2020)", "", " https://x", "https://a b", null, undefined, 3]) {
    assert.equal(ehEndereco(x), false, String(x));
  }
});

test("a citação do gabarito se parte em processo e data; o resto não é citação", () => {
  assert.deepEqual(partesDaCitacao("PAS CVM SEI 19957.009140/2018-18, julgado em 21/06/2022"), {
    processo: "PAS CVM SEI 19957.009140/2018-18",
    data: "2022-06-21",
  });
  assert.deepEqual(partesDaCitacao("PAS CVM SEI 19957.003864/2016-88 (RJ2016/5786), julgado em 22/06/2021"), {
    processo: "PAS CVM SEI 19957.003864/2016-88 (RJ2016/5786)",
    data: "2021-06-22",
  });
  for (const x of [
    "PAS CVM 1 (voto, julgado em 21/06/2022; nota)",
    "PAS CVM 1, julgado em 2022-06-21",
    "https://conteudo.cvm.gov.br/x.pdf",
    "",
    null,
    3,
  ]) {
    assert.equal(partesDaCitacao(x), null, String(x));
  }
});

test("a citação aparece na língua da página: julgado em dd/mm/aaaa em PT, decided on aaaa-mm-dd em EN", () => {
  const r = fonte("components/Resumo.tsx");
  assert.ok(r.includes('import { ehEndereco, partesDaCitacao } from "@/lib/fonte.mjs";'));
  assert.ok(r.includes("{t.caso_fonte_citacao}: {citacaoNaLingua(c.fonte, t.caso_fonte_julgado, idioma)}"));
  assert.ok(r.includes("return partes ? `${partes.processo}, ${julgado} ${fdata(partes.data, idioma)}` : fonte;"));
  const t = fonte("lib/textos.ts");
  assert.ok(t.includes('    caso_fonte_julgado: "julgado em",') && t.includes('    caso_fonte_julgado: "decided on",'));
  // a data no formato do site (web/lib/formato.ts): dd/mm/aaaa em PT, aaaa-mm-dd em EN
  const f = fonte("lib/formato.ts");
  assert.ok(f.includes('return idioma === "pt" ? `${d}/${m}/${a}` : `${a}-${m}-${d}`;'));
});

test("o cartão do caso só faz link de endereço; a citação aparece como texto, com rótulo em PT e EN", () => {
  const r = fonte("components/Resumo.tsx");
  assert.ok(r.includes('import { ehEndereco, partesDaCitacao } from "@/lib/fonte.mjs";'));
  assert.ok(r.includes("{c.fonte && ehEndereco(c.fonte) && ("));
  assert.ok(r.includes("{c.fonte && !ehEndereco(c.fonte) && ("));
  assert.equal(r.match(/<a href=\{c\.fonte\}/g).length, 1);
  const citacao = r.slice(r.indexOf("{c.fonte && !ehEndereco(c.fonte) && ("));
  assert.ok(!citacao.slice(0, citacao.indexOf(")}")).includes("<a"), "a citação não vira link");
  const t = fonte("lib/textos.ts");
  assert.ok(t.includes('    caso_fonte_citacao: "Fonte do caso",') && t.includes('    caso_fonte_citacao: "Case source",'));
});
