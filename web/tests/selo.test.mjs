// O selo de cada regra e a página "Estado do Chiocca" (decisões de Roberto de 24/12/2026): as constantes do site
// iguais à resposta guardada da rota (que o Python confere com a rota), o contrato do JSON novo, a regra das
// financeiras nunca como "Em alerta" nas telas e as frases dos selos iguais às aprovadas na proposta.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { validaEstado } from "../lib/contrato.mjs";
import { DATA_DA_AVALIACAO_SECUNDARIA, SELO_DA_REGRA, geraAlerta, seloDaRegra } from "../lib/selo.mjs";

const raiz = join(dirname(fileURLToPath(import.meta.url)), "..");
const fonte = (p) => readFileSync(join(raiz, p), "utf-8");
const estado = JSON.parse(fonte("tests/contrato/estado.json"));

test("o JSON da rota /estado-do-chiocca segue o contrato, e o contrato recusa a regra exploratória que gera alerta", () => {
  assert.deepEqual(validaEstado(estado), []);
  const copia = JSON.parse(JSON.stringify(estado));
  copia.regras.find((r) => r.sinal === "peso_nao_recorrente").gera_alerta = true;
  assert.ok(validaEstado(copia).some((p) => p.includes("peso_nao_recorrente")));
  const semAviso = { ...estado, aviso: { pt: "outro", en: "other" } };
  assert.ok(validaEstado(semAviso).length > 0);
});

test("as constantes do selo no site são as da rota: o selo de cada regra e a data da avaliação secundária", () => {
  assert.deepEqual(Object.fromEntries(estado.regras.map((r) => [r.sinal, r.selo])), { ...SELO_DA_REGRA });
  for (const r of estado.regras) assert.equal(geraAlerta(r.sinal), r.gera_alerta, r.sinal);
  assert.equal(estado.datas.find((d) => d.id === "avaliacao_secundaria").data, DATA_DA_AVALIACAO_SECUNDARIA);
  assert.equal(seloDaRegra("peso_nao_recorrente"), "exploratorio");
  assert.equal(geraAlerta("peso_nao_recorrente"), false);
  assert.equal(seloDaRegra("lucro_sem_caixa"), null); // sem regra própria, sem selo
  assert.equal(seloDaRegra("dsri"), null); // componente do M-score
});

test("a regra das financeiras nunca aparece como \"Em alerta\": o estado e as contagens só usam as regras em teste", () => {
  const sinais = fonte("components/Sinais.tsx");
  const descricao = sinais.indexOf('if (!geraAlerta(a.sinal)) return "descricao";');
  assert.ok(descricao > 0 && descricao < sinais.indexOf('return "alerta";'), "Sinais: descrição antes de alerta");
  const resumo = fonte("components/Resumo.tsx");
  assert.match(resumo, /const regras = todas\.filter\(\(a\) => geraAlerta\(a\.sinal\)\);/);
  assert.match(resumo, /const disparou = regras\.filter\(\(a\) => a\.alerta_v1 === true\);/);
  const r30 = fonte("components/Resumo30.tsx");
  assert.match(r30, /const comAlerta = regras\.filter\(\(a\) => geraAlerta\(a\.sinal\)\);/);
  assert.match(r30, /const passaram = comAlerta\.filter\(\(a\) => a\.alerta_v1 === true\);/);
  assert.match(r30, /a\.alerta_v1 && geraAlerta\(a\.sinal\) \? "regua-sinal passou"/);
});

/** Os textos de um bloco aninhado de lib/textos.ts (por exemplo, selo_prova_frase), na língua pedida. */
function bloco(nome, lang) {
  const t = fonte("lib/textos.ts");
  const parte = lang === "pt" ? t.slice(t.indexOf("  pt: {"), t.indexOf("  en: {")) : t.slice(t.indexOf("  en: {"));
  const inicio = parte.indexOf(`    ${nome}: {`);
  const corpo = parte.slice(inicio, parte.indexOf("\n    },", inicio));
  return Object.fromEntries([...corpo.matchAll(/^ {6}(\w+): "((?:[^"\\]|\\.)*)",?$/gm)].map((m) => [m[1], m[2]]));
}

test("as frases dos selos são as aprovadas por Roberto (proposta, seção b), com a data da avaliação secundária", () => {
  const datas = { pt: "31/05/2027", en: "2027-05-31" };
  const docs = { pt: "docs/estado-do-chiocca-proposta.md", en: "docs/en/state-of-chiocca-proposal.md" };
  for (const lang of ["pt", "en"]) {
    const doc = readFileSync(join(raiz, "..", docs[lang]), "utf-8");
    const frases = bloco("selo_prova_frase", lang);
    assert.deepEqual(Object.keys(frases).sort(), ["em_teste", "exploratorio", "testado"]);
    for (const [selo, frase] of Object.entries(frases)) {
      assert.ok(doc.includes(`"${frase.replace("{d}", datas[lang])}"`), `${lang} ${selo}`);
    }
  }
});

test("ao lado do selo do v1, a frase do estudo 1: só com o selo dele, e nos lugares em que ele aparece (25/12/2026)", () => {
  const selo = fonte("components/SeloDeProva.tsx");
  assert.match(selo, /selos\.includes\("em_teste"\) \? <span className="nota-do-selo">\{t\.selo_prova_v1\}<\/span> : null/);
  assert.match(selo, /const nota = selo === "em_teste" \? ` \$\{t\.selo_prova_v1\}` : "";/);
  for (const p of ["components/Resumo30.tsx", "components/Resumo.tsx", "app/estado-do-chiocca/page.tsx"]) {
    assert.match(fonte(p), /<NotaDoSelo selos=\{(selos|\[s\])\} \/>/, p);
  }
});

test("a página nova está no menu (computador e celular), no rodapé e em \"Como o motor foi testado\"; o PDF tem a linha", () => {
  assert.equal([...fonte("components/Topo.tsx").matchAll(/href="\/estado-do-chiocca"/g)].length, 2);
  assert.match(fonte("components/Rodape.tsx"), /href="\/estado-do-chiocca"/);
  assert.match(fonte("app/como-o-motor-foi-testado/page.tsx"), /texto=\{t\.estado_link_testado\} href="\/estado-do-chiocca"/);
  assert.match(fonte("components/CabecalhoEmpresa.tsx"), /texto=\{t\.estado_pdf\} href="\/estado-do-chiocca"/);
  // a página lê os números do JSON da rota, nunca escritos à mão
  const pagina = fonte("app/estado-do-chiocca/page.tsx");
  assert.match(pagina, /api\s*\.estado\(\)/);
  assert.ok(!/\b(9\.?474|3\.?884|108[,.]3|26[,.]8|7[,.]37|69[,.]3|49[,.]9)\b/.test(pagina), "número escrito à mão na página");
});
