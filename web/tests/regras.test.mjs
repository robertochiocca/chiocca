// Regras da Fase E conferidas no código da interface (pedido de 09/11/2026).
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync, readdirSync, statSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join, relative } from "node:path";
import { DATA_MAXIMA, DATA_MINIMA, ULTIMO_EXERCICIO_LIBERADO, dataValida, exercicioValido } from "../lib/limites.mjs";

const raiz = join(dirname(fileURLToPath(import.meta.url)), "..");
const fonte = (p) => readFileSync(join(raiz, p), "utf-8");
function arquivos(pasta) {
  return readdirSync(join(raiz, pasta)).flatMap((n) => {
    const p = join(pasta, n);
    return statSync(join(raiz, p)).isDirectory() ? arquivos(p) : /\.(tsx?|mjs)$/.test(n) ? [p] : [];
  });
}
const codigo = [...arquivos("app"), ...arquivos("components"), ...arquivos("lib")];

test("limites de data e exercício iguais aos da API (chiocca/v2/lacre.py)", () => {
  const lacre = readFileSync(join(raiz, "..", "chiocca", "v2", "lacre.py"), "utf-8");
  const iso = (nome) => {
    const m = lacre.match(new RegExp(`${nome} = date\\((\\d+), (\\d+), (\\d+)\\)`));
    return `${m[1]}-${m[2].padStart(2, "0")}-${m[3].padStart(2, "0")}`;
  };
  assert.equal(DATA_MINIMA, iso("DATA_REFERENCIA_MINIMA"));
  assert.equal(DATA_MAXIMA, iso("DATA_REFERENCIA_MAXIMA"));
  assert.equal(ULTIMO_EXERCICIO_LIBERADO, Number(lacre.match(/ULTIMO_EXERCICIO_LIBERADO = (\d+)/)[1]));
  assert.ok(dataValida("2011-04-30") && dataValida("2024-12-31") && !dataValida("2025-01-01") && !dataValida("2011-04-29"));
  assert.ok(exercicioValido(2023) && !exercicioValido(2024));
});

test("nenhuma tela ordena empresas: sem sort no código e sem rota de ranking", () => {
  for (const p of codigo) {
    const t = fonte(p);
    assert.ok(!/\.sort\(/.test(t), `${p} reordena uma lista`);
    assert.ok(!/ranking|top10|maiores_alertas/i.test(relative(raiz, p)), p);
  }
  const busca = fonte("app/page.tsx");
  assert.ok(busca.includes("r.resultados.map"), "a busca mostra os resultados na ordem da API (alfabética)");
});

test("aviso fixo em todas as telas e informação de hoje separada", () => {
  assert.ok(fonte("app/layout.tsx").includes("<Topo />"));
  assert.ok(fonte("components/Topo.tsx").includes("AVISO[idioma]"));
  for (const p of ["app/investigacao/page.tsx", "app/empresa/page.tsx"]) {
    const t = fonte(p);
    const i = t.lastIndexOf("<InformacaoDeHoje");
    // nada é desenhado depois dela: só o fechamento dos blocos
    const depois = t.slice(i).split("\n").slice(1).map((l) => l.trim());
    const fim = depois.findIndex((l) => l.startsWith(");"));
    assert.ok(i > 0 && depois.slice(0, fim).every((l) => /^<\/(div|>)?>?$/.test(l) || l === "</>"), `${p}: informação de hoje no fim`);
  }
});

test("comparação com o setor só agregada: os gráficos não recebem nomes de outras empresas", () => {
  for (const p of ["components/Histograma.tsx", "components/LinhaDoTempo.tsx"]) {
    const t = fonte(p);
    assert.ok(!/denominacao|cd_cvm|cnpj/.test(t), p);
  }
});

test("textos em PT e EN com as mesmas chaves e sem 'fraude'", async () => {
  const t = fonte("lib/textos.ts");
  const pt = t.slice(t.indexOf("  pt: {"), t.indexOf("  en: {"));
  const en = t.slice(t.indexOf("  en: {"));
  const chaves = (s) => [...s.matchAll(/^ {4}(\w+):/gm)].map((m) => m[1]).sort();
  assert.deepEqual(chaves(pt), chaves(en));
  // Nenhum texto exibido diz "fraude" (achado BR-02 da auditoria, decisão de Roberto de 30/11/2026). Só sobra o
  // identificador fraude_confirmada, código interno herdado do gabarito registrado do estudo 1, nunca exibido.
  const semIdentificador = t.replaceAll("fraude_confirmada:", "");
  assert.ok(!/fraude|fraud|suspeit|suspect/i.test(semIdentificador));
  assert.match(t, /fraude_confirmada: "Irregularidade admitida pela companhia"/);
  assert.match(t, /fraude_confirmada: "Irregularity admitted by the company"/);
});

test("documentos gerados que o produto linka, sem 'fraude' (complemento do BR-02, decisão de Roberto de 30/11/2026)", () => {
  // Os documentos de "Como o motor foi testado" (chiocca/v2/api.py, como_o_motor_foi_testado), gerados por script.
  const documentos = ["docs/ficha-do-motor.md", "docs/en/engine-card.md", "docs/resumo.md", "docs/summary.md",
    "docs/analises-pos-estudo-1.md", "docs/en/post-study-1-analyses.md"];
  const api = readFileSync(join(raiz, "..", "chiocca", "v2", "api.py"), "utf-8");
  for (const d of documentos) {
    assert.ok(api.includes(`"${d}"`), `${d} não é mais um documento linkado pela API`);
    assert.ok(!/fraude|fraud|suspeit|suspect/i.test(readFileSync(join(raiz, "..", d), "utf-8")), d);
  }
  const ficha = readFileSync(join(raiz, "..", "docs", "ficha-do-motor.md"), "utf-8");
  assert.match(ficha, /condenação da CVM ou irregularidade admitida pela companhia/);
  assert.match(readFileSync(join(raiz, "..", "docs", "en", "engine-card.md"), "utf-8"),
    /CVM conviction or irregularity admitted by the company/);
});

test("âmbar só no selo de alerta: no CSS, as cores âmbar só aparecem na regra .selo-alerta (pedido de 11/11/2026)", () => {
  const css = fonte("app/globals.css").replace(/\/\*[\s\S]*?\*\//g, "");
  const usos = [...css.matchAll(/([^{}]+)\{([^{}]*var\(--amber-[^{}]*)\}/g)].map((m) => m[1].trim());
  assert.deepEqual(usos, [".selo-alerta"]);
  for (const p of codigo) assert.ok(!/amber/.test(fonte(p)), `${p} usa âmbar fora do CSS do selo`);
  assert.match(css, /\.etiqueta-faixa\{[^}]*background:var\(--brand-soft\);color:var\(--brand\)/);
});

test("a única exceção a 'fraude': o assunto de documento público, citado entre aspas com data e link (BR-02)", () => {
  // Os exemplos (docs/exemplos/) trazem a palavra só no assunto de um fato relevante, como a companhia o entregou à
  // CVM: é citação de documento público, não texto do Chiocca (decisão de Roberto de 30/11/2026). Na tela, o assunto
  // sai entre aspas (<q>), na tabela com a data de entrega e o link do documento; no PDF, entre aspas, com a data.
  const exemplos = join(raiz, "..", "docs", "exemplos");
  const ondeAparece = [];
  const varre = (x, caminho) => {
    if (typeof x === "string") {
      if (/fraude|fraud|suspeit|suspect/i.test(x)) ondeAparece.push(caminho);
    } else if (Array.isArray(x)) x.forEach((y) => varre(y, `${caminho}[]`));
    else if (x && typeof x === "object") for (const [k, v] of Object.entries(x)) varre(v, `${caminho}.${k}`);
  };
  for (const arq of readdirSync(exemplos).filter((a) => a.endsWith(".json"))) {
    varre(JSON.parse(readFileSync(join(exemplos, arq), "utf-8")), "");
  }
  assert.ok(ondeAparece.length > 0);
  assert.deepEqual([...new Set(ondeAparece)], [".o_que_se_sabia.fatos_e_comunicados.itens[].assunto"]);
  const componente = fonte("components/FatosEComunicados.tsx");
  assert.match(componente, /<q className="citacao">\{x\.assunto\}<\/q>/);
  assert.match(componente, /t\.ipe_col_data/);
  assert.match(fonte("lib/textos.ts"), /ipe_col_assunto: "Assunto \(citação do documento\)"/);
});
