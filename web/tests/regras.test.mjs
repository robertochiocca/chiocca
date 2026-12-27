// Regras da Fase E conferidas no código da interface (pedido de 09/11/2026).
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync, readdirSync, statSync } from "node:fs";
import { createHash } from "node:crypto";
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

test("textos em PT e EN com as mesmas chaves e, com a palavra 'fraude', só as frases do tema, uma a uma", async () => {
  const t = fonte("lib/textos.ts");
  const pt = t.slice(t.indexOf("  pt: {"), t.indexOf("  en: {"));
  const en = t.slice(t.indexOf("  en: {"));
  const chaves = (s) => [...s.matchAll(/^ {4}(\w+):/gm)].map((m) => m[1]).sort();
  assert.deepEqual(chaves(pt), chaves(en));
  // A palavra só aparece no site como tema do projeto (decisão de Roberto de 25/12/2026): nas frases da lista, cada
  // uma na sua chave e na sua língua. Fora delas, nenhum texto exibido a diz (achado BR-02 da auditoria, decisão de
  // Roberto de 30/11/2026). Só sobra o identificador fraude_confirmada, código interno herdado do gabarito
  // registrado do estudo 1, nunca exibido.
  const tema = JSON.parse(fonte("tests/contrato/frases_do_tema.json"));
  assert.deepEqual(Object.keys(tema.pt), Object.keys(tema.en));
  for (const [bloco, frases] of [[pt, tema.pt], [en, tema.en]]) {
    for (const [chave, frase] of Object.entries(frases)) assert.ok(bloco.includes(`    ${chave}: "${frase}`), `frase do tema sem uso: ${chave}`);
  }
  const semTema = (bloco, frases) =>
    bloco
      .split("\n")
      .map((linha) => {
        const frase = frases[linha.match(/^ {4}(\w+): "/)?.[1]];
        return frase ? linha.replace(frase, "") : linha; // só a primeira vez: repetida, a palavra sobra e o teste cai
      })
      .join("\n");
  const resto = [t.slice(0, t.indexOf("  pt: {")), semTema(pt, tema.pt), semTema(en, tema.en)].join("\n");
  assert.ok(!/fraude|fraud|suspeit|suspect/i.test(resto.replaceAll("fraude_confirmada:", "")));
  // as frases do tema nunca saem ao lado de uma companhia: só as páginas da lista as usam (a inicial e a "Estado")
  assert.deepEqual(tema.paginas, ["app/page.tsx", "app/estado-do-chiocca/page.tsx"]);
  for (const p of codigo) {
    if (tema.paginas.includes(p) || p === "lib/textos.ts") continue;
    for (const chave of Object.keys(tema.pt)) assert.ok(!new RegExp(`\\bt\\.${chave}\\b`).test(fonte(p)), `${p} usa ${chave}`);
    assert.ok(!/fraude|fraud|suspeit|suspect/i.test(fonte(p).replaceAll("fraude_confirmada", "").replace(/\/\/.*$/gm, "")), p);
  }
  assert.match(t, /fraude_confirmada: "Irregularidade admitida pela companhia"/);
  assert.match(t, /fraude_confirmada: "Irregularity admitted by the company"/);
});

test('"Como funciona": no menu e na página inicial, sem passar pela API, e com a palavra só na frase aprovada', () => {
  // Aprovada por Roberto em 26/12/2026. O texto vem de lib/como_funciona.json (chiocca/v2/como_funciona.py).
  const { como_funciona: frase } = JSON.parse(fonte("tests/contrato/frases_do_tema.json"));
  const { texto, fonte: linha } = JSON.parse(fonte("lib/como_funciona.json"));
  for (const i of ["pt", "en"]) {
    const tudo = JSON.stringify([texto[i], linha[i]]);
    assert.ok(tudo.toLowerCase().includes(frase[i]), i);
    assert.ok(!/fraude|fraud|suspeit|suspect/i.test(tudo.replace(new RegExp(frase[i], "gi"), "")), i);
  }
  const topo = fonte("components/Topo.tsx");
  assert.equal([...topo.matchAll(/href="\/como-funciona"/g)].length, 2, "no menu do computador e no do celular");
  assert.match(topo, /startsWith\("\/como-o-motor"\)/, "o item de Como o motor foi testado não acende nela");
  assert.match(fonte("app/page.tsx"), /href="\/como-funciona">\{t\.nav_como_funciona\}/);
  const pagina = fonte("app/como-funciona/page.tsx");
  assert.ok(!/@\/lib\/api/.test(pagina), "a página não pede nada à API");
  assert.ok(!/como-funciona|como_funciona/.test(fonte("lib/api.ts")));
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

test("identidade visual de 07/12/2026: só preto, branco e cinzas; o preto preenchido só no selo de alerta; sem fonte baixada, gradiente, sombra nem emoji", () => {
  const css = fonte("app/globals.css").replace(/\/\*[\s\S]*?\*\//g, "");
  // a paleta (mudança 10 da proposta de UX): no claro, #0A0A0A, #FFFFFF, #F5F5F5, #D9D9D9 e #595959; no escuro, a mesma
  // paleta invertida, com três cinzas escuros; nenhuma outra cor, nem em rgb() ou hsl()
  const paleta = new Set(["#0a0a0a", "#ffffff", "#f5f5f5", "#d9d9d9", "#595959", "#141414", "#3d3d3d", "#b3b3b3"]);
  for (const [cor] of css.matchAll(/#[0-9a-fA-F]{3,8}\b/g)) assert.ok(paleta.has(cor.toLowerCase()), `cor fora da paleta: ${cor}`);
  assert.ok(!/\b(rgba?|hsla?)\(/.test(css), "cor em rgb() ou hsl()");
  for (const p of codigo) assert.ok(!/#[0-9a-fA-F]{6}\b|\b(rgba?|hsla?)\(/.test(fonte(p)), `${p}: cor escrita fora do CSS`);
  // o selo "Em alerta" é o único preenchido de preto; a etiqueta da faixa fica em cinza claro, como "Só contexto"
  const usos = [...css.matchAll(/([^{}]+)\{([^{}]*var\(--selo-alerta-[^{}]*)\}/g)].map((m) => m[1].trim());
  assert.deepEqual(usos, [".selo-alerta"]);
  for (const p of codigo) assert.ok(!/amber|--selo-alerta-/.test(fonte(p)), `${p} usa a cor do selo de alerta fora do CSS`);
  assert.match(css, /\.etiqueta-faixa\{[^}]*background:var\(--brand-soft\);color:var\(--brand\)/);
  // as fontes (Source Serif 4, como Chiocca Serif no subconjunto, e Inter; OFL) embutidas de web/fontes/, sem download
  // no build nem de servidor externo (decisão de Roberto de 07/12/2026)
  assert.match(css, /--serif:"Chiocca Serif","Source Serif 4",Georgia,/);
  assert.match(css, /--sans:Inter,/);
  assert.match(css, /font-variant-numeric:tabular-nums/);
  assert.ok(!/@import|https?:|\/\//.test(css.replace(/\/\*[\s\S]*?\*\//g, "")), "importação ou endereço externo no CSS");
  const urls = [...css.matchAll(/url\(([^)]*)\)/g)].map((m) => m[1]);
  const faces = [...css.matchAll(/@font-face\{([^}]*)\}/g)].map((m) => m[1]);
  assert.equal(urls.length, faces.length, "url() só dentro de @font-face");
  const pesos = [...new Set([...css.matchAll(/font-weight:(\d+)/g)].map((m) => m[1]))].sort();
  assert.deepEqual(pesos, ["400", "600", "700"], "só os pesos embutidos");
  const declaradas = faces.map((f) => {
    assert.match(f, /font-display:swap/);
    assert.match(f, /unicode-range:U\+0000-00FF,/);
    const [, familia, peso, arquivo] = f.match(/font-family:("Chiocca Serif"|Inter);.*font-weight:(\d+);.*src:url\("\.\.\/fontes\/([a-z0-9-]+\.woff2)"\) format\("woff2"\)/);
    return `${familia} ${peso} ${arquivo}`;
  });
  assert.deepEqual(declaradas, [
    "Inter 400 inter-400.woff2", "Inter 600 inter-600.woff2", "Inter 700 inter-700.woff2",
    '"Chiocca Serif" 600 chiocca-serif-600.woff2', '"Chiocca Serif" 700 chiocca-serif-700.woff2',
  ]);
  // cada arquivo de fonte tem a origem e o SHA-256 em web/fontes/ORIGEM.md, e as duas licenças estão ao lado
  const origem = fonte("fontes/ORIGEM.md");
  const woff2 = readdirSync(join(raiz, "fontes")).filter((n) => n.endsWith(".woff2")).sort();
  assert.deepEqual(woff2, declaradas.map((d) => d.split(" ").at(-1)).sort(), "arquivo de fonte sem uso ou sem arquivo");
  for (const n of woff2) {
    const sha = createHash("sha256").update(readFileSync(join(raiz, "fontes", n))).digest("hex");
    assert.ok(new RegExp(`\\| \`${n}\` \\|[^\\n]*\`${sha}\` \\|`).test(origem), `${n}: SHA-256 diferente do de ORIGEM.md`);
  }
  for (const l of ["OFL-Inter.txt", "OFL-SourceSerif4.txt"]) assert.match(fonte(`fontes/${l}`), /SIL Open Font License, Version 1\.1/);
  assert.match(origem, /google\/fonts\/1179807583d55291a13604e30b6affd988d08bb4\//);
  for (const p of codigo) assert.ok(!/next\/font|fonts\.googleapis|fonts\.gstatic/.test(fonte(p)), `${p} baixa fonte`);
  // sem sombra decorativa e sem gradiente: o único é a hachura da régua
  assert.match(css, /--shadow:none/);
  assert.ok(!/box-shadow:(?!var\(--shadow\))/.test(css), "sombra fora do token");
  const gradientes = [...css.matchAll(/([^{}]+)\{[^{}]*gradient\([^{}]*\}/g)].map((m) => m[1].trim());
  assert.deepEqual(gradientes, [".regua-faixa"]);
  // sem emoji nem símbolo pictográfico no código e nos textos
  for (const p of codigo) assert.ok(!/[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}\u{2B50}\u{FE0F}]/u.test(fonte(p)), `${p} tem emoji`);
});

test("nas saídas do produto, a única exceção a 'fraude': o assunto de documento público, citado entre aspas com data e link (BR-02)", () => {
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

test("o limite da régua do resumo em 30 segundos sai do texto da regra e bate com o estudo 1 (mudança 2 da UX)", async () => {
  // A régua mostra o valor contra o limite escrito antes. O limite é lido do texto da regra que a API manda, e os do
  // M-score e do juro implícito são as constantes do estudo 1 (chiocca/sinais_amostra.py); o das regras de decil é o
  // corte na data, que só existe no texto.
  const { limiteDaRegra, numeroDoTexto, posicoesNaRegua } = await import("../lib/limiar.mjs");
  const sinais = readFileSync(join(raiz, "..", "chiocca", "sinais_amostra.py"), "utf-8");
  const corteM = Number(sinais.match(/^CORTE_M = (-?[\d.]+)$/m)[1]);
  const spread = Number(sinais.match(/^SPREAD_PP = ([\d.]+)$/m)[1]);
  const exemplos = join(raiz, "..", "docs", "exemplos");
  for (const arq of readdirSync(exemplos).filter((a) => a.endsWith(".json"))) {
    const idioma = arq.endsWith("_pt.json") ? "pt" : "en";
    const regras = JSON.parse(readFileSync(join(exemplos, arq), "utf-8")).achados.possivel_manipulacao.filter(
      (a) => a.regra && !a.componente_de && a.alerta_v1 !== undefined,
    );
    const limite = Object.fromEntries(regras.map((a) => [a.sinal, limiteDaRegra(a.sinal, a.regra, idioma)]));
    assert.equal(limite.mscore, corteM, arq);
    assert.equal(limite.juro, spread, arq);
    assert.ok(Number.isFinite(limite.dpo) && limite.dpo > 0, `${arq}: corte do DPO na data`);
  }
  assert.equal(limiteDaRegra("dpo", "sem número no texto", "pt"), null);
  assert.equal(numeroDoTexto("1.234,5", "pt"), 1234.5);
  assert.equal(numeroDoTexto("−1.78", "en"), -1.78);
  const p = posicoesNaRegua(-0.24, -1.78);
  assert.ok(p.limite < p.valor && p.limite > 0 && p.valor < 100);
});

test("a página Método linka destinos que existem, e o menu a mostra (mudança 4 da UX)", () => {
  const textos = fonte("lib/textos.ts");
  for (const caminho of [...textos.matchAll(/COMO_REPRODUZIR = \{ pt: "([^"]+)", en: "([^"]+)" \}/g)].flatMap((m) => [m[1], m[2]])) {
    assert.ok(statSync(join(raiz, "..", caminho)).isFile(), caminho);
  }
  assert.match(textos, /COMO_REPRODUZIR = \{ pt: "docs\/como-reproduzir\.md", en: "docs\/en\/how-to-reproduce\.md" \}/);
  const topo = fonte("components/Topo.tsx");
  assert.equal([...topo.matchAll(/href="\/metodo"/g)].length, 2, "Método no menu do computador e no do celular");
  // o resultado honesto vem antes dos destinos, e os números vêm do JSON de "Como o motor foi testado"
  const metodo = fonte("app/metodo/page.tsx");
  assert.ok(metodo.indexOf('id="resultado"') < metodo.indexOf('id="titulo-destinos"'));
  assert.match(metodo, /c\.acerto\.acertados_boba/);
});

test("a prévia da proposta de UX: fora dos buscadores, com a faixa fixa e os dados da demonstração oficial", () => {
  // Decisão de Roberto de 30/11/2026: a prévia vai para /chiocca/previa/ no gh-pages, com a faixa "prévia, não é o site
  // oficial", marcada noindex e sem link do site oficial. Tudo depende de NEXT_PUBLIC_PREVIA=1 no build.
  const layout = fonte("app/layout.tsx");
  assert.match(layout, /const PREVIA = process\.env\.NEXT_PUBLIC_PREVIA === "1";/);
  assert.match(layout, /\.\.\.\(PREVIA \? \{ robots: \{ index: false, follow: false \} \} : \{\}\)/);
  assert.match(layout, /\{PREVIA && <FaixaPrevia \/>\}/);
  assert.match(fonte("lib/api.ts"), /const DEMO = process\.env\.NEXT_PUBLIC_DEMO_PATH \?\? `\$\{PREFIXO\}\/demo`;/);
  assert.match(fonte("lib/textos.ts"), /previa: "Prévia, não é o site oficial/);
  assert.match(fonte("app/globals.css"), /\.faixa-previa\{position:fixed;/);
  // nenhuma tela do site linka a prévia
  for (const p of codigo) {
    const sem = fonte(p).replace(/\/\/.*$/gm, "").replace(/\/\*[\s\S]*?\*\//g, "");
    assert.ok(!/["'`/]previa\b/.test(sem), `${p} linka a prévia`);
  }
});
