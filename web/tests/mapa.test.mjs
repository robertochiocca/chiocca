// O mapa do dinheiro (mudança 5, docs/mapa-do-dinheiro-regras.md) conferido no código da interface.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const raiz = join(dirname(fileURLToPath(import.meta.url)), "..");
const fonte = (p) => readFileSync(join(raiz, p), "utf-8");

test("a tela mostra o nome da época, do FCA (nome_da_epoca), nunca o nome atual do cadastro", () => {
  const c = fonte("components/MapaDoDinheiro.tsx");
  assert.match(c, /m\.nome_da_epoca \?\? t\.mapa_sem_nome/);
  // nenhum outro nome entra no mapa: nem o da DFP, nem o do cadastro, nem o da busca
  assert.ok(!/denominacao|DENOM_|cadastro|nome_do_caso|empresa\.nome/i.test(c.replace(/^\/\/.*$/gm, "")));
});

test("o mapa no build normal (aprovado por Roberto em 09/12/2026), com a faixa 'descritivo, não é alerta nem acusação'", () => {
  // a seção e o item do índice na investigação, sem depender do build da prévia; o desenho só na investigação
  const p = fonte("app/investigacao/page.tsx");
  assert.ok(!/PREVIA/.test(p), "a investigação ainda depende do build da prévia");
  assert.equal((p.match(/<MapaDoDinheiro /g) ?? []).length, 1);
  assert.match(p, /\n\s+<Secao id="mapa" titulo=\{t\.sec_mapa\} sub=\{t\.sub_mapa\}>/);
  assert.match(p, /\["mapa", t\.idx_mapa\],/);
  // a empresa: o link de cada exercício com mapa para a seção do mapa na investigação, sem desenhar o mapa
  const e = fonte("app/empresa/page.tsx");
  assert.ok(!/PREVIA|<MapaDoDinheiro /.test(e));
  assert.match(e, /const mapas = useMapas\(cd\);/);
  assert.match(e, /\{temMapa\(ex\) && \(\s*<Link className="link-mapa" href=\{`\/investigacao\?cd=\$\{e\.cd_cvm\}&ex=\$\{ex\}&data=\$\{r\.data_referencia\}#mapa`\}>\s*\{t\.idx_mapa\}/);
  // o componente lê o JSON publicado em mapa/ (o mesmo caminho do build normal e da prévia)
  const c = fonte("components/MapaDoDinheiro.tsx");
  assert.ok(!/NEXT_PUBLIC_PREVIA/.test(c));
  assert.match(c, /fetch\(`\$\{PREFIXO\}\/mapa\/\$\{cd\}\.json`\)/);
  // noindex e a faixa da prévia continuam só no build da prévia: NEXT_PUBLIC_PREVIA só no layout (e no texto da api)
  for (const f of ["app/investigacao/page.tsx", "app/empresa/page.tsx", "components/MapaDoDinheiro.tsx"]) {
    assert.ok(!/NEXT_PUBLIC_PREVIA/.test(fonte(f)), f);
  }
  const layout = fonte("app/layout.tsx");
  assert.match(layout, /\.\.\.\(PREVIA \? \{ robots: \{ index: false, follow: false \} \} : \{\}\)/);
  // os textos do mapa: a faixa, nenhum "prévia" (o site oficial) e nenhum "fraude"
  const t = fonte("lib/textos.ts");
  assert.match(t, /mapa_faixa: "Descritivo, não é alerta nem acusação\."/);
  assert.match(t, /mapa_faixa: "Descriptive, not an alert nor an accusation\."/);
  const doMapa = [...t.matchAll(/^\s+(?:sec_mapa|sub_mapa|idx_mapa|mapa_\w+): "([^"]*)"/gm)].map((m) => m[1]);
  assert.ok(doMapa.length >= 2 * 25, String(doMapa.length));
  for (const x of doMapa) assert.ok(!/prévia|previa|preview|fraud|suspeit|suspect/i.test(x), x);
});

test("a conferência com o balanço: a frase da regra (seção 4), em reais, junto dos números em destaque", () => {
  const t = fonte("lib/textos.ts");
  const docs = join(raiz, "..", "docs");
  const regras = { pt: readFileSync(join(docs, "mapa-do-dinheiro-regras.md"), "utf-8"), en: readFileSync(join(docs, "en", "money-map-rules.md"), "utf-8") };
  const frases = [...t.matchAll(/mapa_nao_fecha: "([^"]+)"/g)].map((m) => m[1]);
  assert.equal(frases.length, 2);
  assert.ok(regras.pt.includes(`"${frases[0].replace("{x}", "x")}"`), frases[0]);
  assert.ok(regras.en.includes(`"${frases[1].replace("{x}", "x")}"`), frases[1]);
  const c = fonte("components/MapaDoDinheiro.tsx");
  assert.match(c, /fmt\(t\.mapa_nao_fecha, \{ x: inteiro\(c\.diferenca, idioma\) \}\)/); // em reais, sem "mi"
  assert.match(c, /\{i === 3 && \(\s*<p className="mapa-conferencia">/); // dentro do cartão da variação do caixa
  for (const f of frases) assert.ok(!/restrit|descontinu|restricted|discontinued/i.test(f)); // sem sugerir causa
});

test("a linha com o sinal oposto mostra a classe que o texto indicava, e as aplicações têm a nota do líquido", () => {
  const c = fonte("components/MapaDoDinheiro.tsx");
  assert.match(c, /<td>\{rotuloLinha\(l, t\)\}<\/td>/);
  // a descrição da DFC é texto da companhia, literal e em português (como os trechos dos documentos), também em EN
  assert.match(c, /<td lang="pt">\{l\.ds_conta \?\? "—"\}<\/td>/);
  assert.match(c, /fmt\(t\.mapa_sinal_oposto, \{ c: c\[l\.classe_pelo_texto\]/);
  assert.match(c, /m\.linhas\.some\(\(l\) => l\.classe === "aplicacoes_financeiras"\) && <p className="discreto">\{t\.mapa_nota_aplicacoes\}<\/p>/);
  const t = fonte("lib/textos.ts");
  assert.equal((t.match(/^\s+mapa_sinal_oposto: "[^"]*\{c\}[^"]*"/gm) ?? []).length, 2);
  assert.equal((t.match(/^\s+mapa_nota_aplicacoes: "/gm) ?? []).length, 2);
});

test("todas as classes do mapa têm rótulo em PT e EN", () => {
  const classes = ["operacoes_fonte", "operacoes_uso", "divida_nova", "emissao_acoes", "venda_ativos", "investimento",
    "aquisicoes", "aplicacoes_financeiras", "pagamento_divida", "dividendos_jcp", "recompra", "variacao_cambial",
    "outros_investimento_fonte", "outros_investimento_uso", "outros_financiamento_fonte", "outros_financiamento_uso",
    "diferenca_dfc", "variacao_caixa_uso", "variacao_caixa_fonte"];
  const t = fonte("lib/textos.ts");
  for (const c of classes) assert.equal((t.match(new RegExp(`^\\s+${c}: "`, "gm")) ?? []).length, 2, c);
  // as mesmas classes do código Python (chiocca/v2/mapa_do_dinheiro.py, CLASSES)
  const py = readFileSync(join(raiz, "..", "chiocca", "v2", "mapa_do_dinheiro.py"), "utf-8");
  const bloco = py.slice(py.indexOf("CLASSES = ("), py.indexOf(")", py.indexOf("CLASSES = (")));
  const doPython = [...bloco.matchAll(/"(\w+)"/g)].map((m) => m[1]);
  const peloLado = ["operacoes", "variacao_caixa", "outros_investimento", "outros_financiamento"];
  const esperado = doPython.flatMap((c) => (peloLado.includes(c) ? [`${c}_fonte`, `${c}_uso`] : [c]));
  assert.deepEqual([...esperado].sort(), [...classes].sort());
});

test("o aviso da conta repetida é o mesmo da regra (seção 2) e do código Python, em PT e EN", () => {
  const t = fonte("lib/textos.ts");
  const py = readFileSync(join(raiz, "..", "chiocca", "v2", "mapa_do_dinheiro.py"), "utf-8");
  const bloco = py.slice(py.indexOf("TELA_CONTA_REPETIDA = {"), py.indexOf("}", py.indexOf("TELA_CONTA_REPETIDA = {")));
  const pt = /"pt": "([^"]+)"/.exec(bloco)[1];
  const en = [.../"en": "([^"]+)"\s*"([^"]+)"/.exec(bloco).slice(1)].join("");
  assert.ok(t.includes(`mapa_conta_repetida: "${pt}"`), pt);
  assert.ok(t.includes(`mapa_conta_repetida: "${en}"`), en);
  const c = fonte("components/MapaDoDinheiro.tsx");
  assert.match(c, /exercicios_sem_mapa_conta_repetida_com_conteudo_diferente\.includes\(exercicio\)/);
  assert.match(c, /m\.linhas_repetidas_contadas_uma_vez > 0/);
});

test("a faixa fica logo abaixo do aviso fixo do site, e no celular o desenho rola dentro da própria caixa", () => {
  const c = fonte("components/MapaDoDinheiro.tsx");
  assert.match(c, /document\.querySelector\("\.aviso"\)/);
  assert.match(c, /<p className="mapa-faixa" role="note" style=\{\{ top: topoFaixa \}\}>/);
  // a caixa que rola recebe o foco do teclado (axe, scrollable-region-focusable), com o nome da seção
  assert.match(c, /<div className="mapa-rolagem" tabIndex=\{0\} role="region" aria-label=\{t\.sec_mapa\}>\s*<Desenho /);
  assert.match(c, /viewBox=\{`-60 0 760 \$\{H\}`\}/);
  const css = fonte("app/globals.css");
  assert.match(css, /\.mapa-rolagem\{overflow-x:auto\}/);
  assert.match(css, /\.mapa-fonte\{overflow-wrap:anywhere\}/);
});
