// Teste de tela (navegador de verdade, Playwright + Chromium) contra o site estático exportado (npm run build:estatico),
// com dados de teste montados dos exemplos versionados (docs/exemplos/: Americanas, exercício 2021, em 30/04/2022 e em
// 31/12/2024) e das respostas da API guardadas (tests/contrato/). Confere a experiência da Fase E2 nas duas línguas:
// cabeçalho (PT | EN, tema, só o aviso fixo), página inicial, empresa, investigação (resumo, índice, cartões, selos,
// ajuda, mudanças), "Como o motor foi testado", o menu do celular, nenhum código interno nem hífen como sinal de menos
// na tela, e a acessibilidade (axe, sem violação séria ou crítica, nos temas claro e escuro).
import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { after, before, test } from "node:test";
import { fileURLToPath } from "node:url";
import AxeBuilder from "@axe-core/playwright";
import { chromium } from "playwright";
import { abrirTudo, codigosInternos, hifensComoSinal, pontosDuplos, textoDaTela } from "./comum.mjs";
import { INV_FIXTURE, INV_LEITURA, subir } from "./servidor.mjs";

let servidor;
let navegador;

before(async () => {
  servidor = await subir();
  navegador = await chromium.launch();
});

after(async () => {
  await navegador?.close();
  await servidor?.fechar();
});

const INV_2024 = "/investigacao/?cd=20990&ex=2021&data=2024-12-31";
const INV_2022 = "/investigacao/?cd=20990&ex=2021&data=2022-04-30";
const EMPRESA = "/empresa/?cd=20990";
const TESTADO = "/como-o-motor-foi-testado/";
const ESTADO = "/estado-do-chiocca/";
const AUTOPSIA = "/autopsia-da-americanas/";
const COMO_FUNCIONA = "/como-funciona/";
const METODO = "/metodo/";
const REPOSITORIO = "https://github.com/robertochiocca/chiocca/blob/main/";
const RAIZ = join(dirname(fileURLToPath(import.meta.url)), "..", "..", "..");
const TEMA = JSON.parse(readFileSync(join(RAIZ, "web", "tests", "contrato", "frases_do_tema.json"), "utf-8"));
const CELULAR = { viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true };
const COMPUTADOR = { viewport: { width: 1280, height: 900 } };
const TAGS_AXE = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"];

async function pagina(idioma, opcoes = COMPUTADOR, tema = "light") {
  const contexto = await navegador.newContext(opcoes);
  await contexto.addInitScript(
    ([i, t]) => {
      localStorage.setItem("chiocca-idioma", i);
      localStorage.setItem("chiocca-tema", t);
    },
    [idioma, tema],
  );
  const p = await contexto.newPage();
  const erros = [];
  p.on("pageerror", (e) => erros.push(String(e)));
  // a política de conteúdo da <meta> (site estático) não pode bloquear nada do próprio site
  p.on("console", (m) => m.type() === "error" && /Content Security Policy/i.test(m.text()) && erros.push(m.text()));
  return { p, contexto, erros };
}

async function abrir(p, caminho, esperar) {
  await p.goto(servidor.url + caminho);
  await p.locator(esperar).first().waitFor();
}

const texto = async (loc) => (await loc.innerText()).replace(/\s+/g, " ").trim();
// os itens do caminho de navegação (os separadores "›" são desenhados pelo CSS)
const itensDoCaminho = async (p) => (await p.locator("nav.migalhas li").allInnerTexts()).map((x) => x.trim());

async function violacoesSerias(p, onde) {
  const r = await new AxeBuilder({ page: p }).withTags(TAGS_AXE).analyze();
  return r.violations
    .filter((v) => ["serious", "critical"].includes(v.impact))
    .map((v) => `${onde}: ${v.id} (${v.impact}) ${v.nodes.slice(0, 3).map((n) => n.target.join(" ")).join(" | ")}`);
}

for (const idioma of ["pt", "en"]) {
  const pt = idioma === "pt";

  test(`nenhum código interno nem hífen como sinal de menos na tela (${idioma})`, async () => {
    const { p, contexto, erros } = await pagina(idioma);
    const telas = [
      [INV_2024, "#mudancas"],
      [INV_2022, "#mudancas"],
      [INV_LEITURA, "#trechos"],
      [EMPRESA, "nav.datas"],
      [TESTADO, "table"],
      [AUTOPSIA, "table"],
      [COMO_FUNCIONA, "table"],
      ["/", ".linha-companhia"],
      ...(pt ? [[INV_FIXTURE, "#mudancas"]] : []), // a resposta guardada da fixture só existe em PT
    ];
    for (const [caminho, esperar] of telas) {
      await abrir(p, caminho, esperar);
      const t = await textoDaTela(p);
      assert.deepEqual(codigosInternos(t), [], `${caminho} (${idioma}) mostra código interno`);
      assert.deepEqual(hifensComoSinal(t), [], `${caminho} (${idioma}) usa hífen como sinal de menos`);
      assert.deepEqual(pontosDuplos(t), [], `${caminho} (${idioma}) com ponto duplo no fim da frase`);
    }
    await abrir(p, INV_2024, "#mudancas");
    assert.match(await texto(p.locator(".documento-usado")), pt ? /dados abertos · consolidado/ : /open data · consolidated/);
    const csp = await p.locator('meta[http-equiv="Content-Security-Policy"]').getAttribute("content");
    assert.match(csp, /default-src 'self'/);
    assert.deepEqual(erros, []);
    await contexto.close();
  });

  test(`cabeçalho: PT | EN lado a lado, tema com rótulo e só o aviso fixo (${idioma})`, async () => {
    const { p, contexto } = await pagina(idioma);
    await abrir(p, INV_2024, "#mudancas");
    const grupo = p.locator(".topo .segmentado");
    const [botaoPt, botaoEn] = [grupo.getByRole("button", { name: "PT" }), grupo.getByRole("button", { name: "EN" })];
    assert.equal(await botaoPt.getAttribute("aria-pressed"), String(pt));
    assert.equal(await botaoEn.getAttribute("aria-pressed"), String(!pt));
    const tema = p.locator(".topo button.botao-icone");
    assert.equal(await tema.getAttribute("aria-label"), pt ? "Tema escuro" : "Dark theme");
    await tema.click();
    assert.equal(await p.evaluate(() => document.documentElement.dataset.theme), "dark");
    assert.equal(await tema.getAttribute("aria-label"), pt ? "Tema claro" : "Light theme");
    await (pt ? botaoEn : botaoPt).click();
    assert.equal(await p.evaluate(() => document.documentElement.lang), pt ? "en" : "pt-BR");
    // a nota da demonstração na mesma linha do aviso, sem faixa separada (mudança 1 da proposta de UX), já na outra língua
    assert.equal(await p.locator(".faixa-demo").count(), 0);
    assert.match(await texto(p.locator(".aviso .aviso-longo")), pt ? /advice\. · Demo with fixed data\.$/ : /investimento\. · Demonstração com dados fixos\.$/);
    // rolando a página, o cabeçalho sai; o aviso fica no topo
    await p.evaluate(() => window.scrollTo(0, 2500));
    await p.waitForFunction(() => window.scrollY > 1500);
    const aviso = await p.locator(".aviso").boundingBox();
    const topo = await p.locator("header.topo").boundingBox();
    assert.ok(Math.abs(aviso.y) < 1, `aviso no topo: ${aviso.y}`);
    assert.ok(topo.y + topo.height <= 0, "o cabeçalho rola");
    // no computador, o aviso inteiro numa linha; a versão curta do celular fica escondida
    assert.equal(await p.locator(".aviso .aviso-longo").isVisible(), true);
    assert.equal(await p.locator(".aviso .aviso-curto").isVisible(), false);
    assert.ok(aviso.height < 40, `aviso em mais de uma linha no computador: ${aviso.height}`);
    // rodapé com o aviso completo (destino do "Saiba mais" do celular; já na outra língua, trocada acima), o
    // repositório e a ficha do motor
    assert.match(await texto(p.locator("footer #aviso-completo")), pt ? /Not an accusation, not investment advice\./ : /Não é acusação, não é recomendação de investimento\./);
    const rodape = await p.locator("footer a").evaluateAll((as) => as.map((a) => a.getAttribute("href")));
    assert.ok(rodape.includes("https://github.com/robertochiocca/chiocca"));
    assert.ok(rodape.some((h) => /ficha-do-motor\.md|engine-card\.md/.test(h)));
    // a licença dos dados e o pedido para avisar de erros (25/12/2026), com os dois links
    assert.equal(
      await texto(p.locator("footer .rodape-licenca")),
      pt
        ? "CVM open data, under the ODbL license. Found an error? Open an issue on GitHub."
        : "Dados abertos da CVM, sob a licença ODbL. Achou um erro? Abra uma Issue no GitHub.",
    );
    assert.ok(rodape.includes("https://github.com/robertochiocca/chiocca/issues"));
    assert.ok(rodape.includes("https://opendatacommons.org/licenses/odbl/"));
    await contexto.close();
  });

  test(`página inicial (${idioma})`, async () => {
    const { p, contexto } = await pagina(idioma);
    await abrir(p, "/", ".linha-companhia");
    await p.locator(".cartao-comece").nth(3).waitFor();
    assert.equal(
      await texto(p.locator("h1")),
      pt ? "Veja como uma companhia aberta estava numa data, pelos números que ela mesma publicou" : "See how a listed company stood on a date, from the numbers it published itself",
    );
    // o tema do projeto logo abaixo do título, e por que estas companhias (decisão de Roberto de 25/12/2026)
    assert.equal(await texto(p.locator(".abertura p")), TEMA[idioma].busca_tema);
    assert.match(
      await texto(p.locator("section[aria-labelledby=titulo-lista]")),
      pt ? /Estas 2 companhias foram escolhidas porque tiveram caso público\./ : /These 2 companies were chosen because they had a public case\./,
    );
    // mudança 1 da proposta de UX: a busca logo abaixo do título, com a nota da demonstração, e "o que é um alerta" em
    // três passos, os dois na primeira tela do computador
    assert.match(await texto(p.locator(".cartao-busca .nota-demo")), pt ? /^Demonstração: 2 companhias com caso público, em datas fixas/ : /^Demo: 2 companies/);
    assert.match(await texto(p.locator(".cartao-busca")), pt ? /Nada é ordenado por alerta/ : /Nothing is ranked by alert/);
    const passos = (await p.locator("ol.passos li").allInnerTexts()).map((x) => x.replace(/\s+/g, " ").trim());
    assert.equal(passos.length, 3);
    assert.match(passos[0], pt ? /^1\. Números públicos .*só as que já existiam naquela data\.$/ : /^1\. Public numbers .*only those that already existed on that date\.$/);
    assert.match(passos[2], pt ? /^3\. Alerta quer dizer onde olhar .*Não é prova de irregularidade\.$/ : /^3\. An alert means where to look .*It is not proof of irregularity\.$/);
    for (const sel of [".cartao-busca form", "ol.passos"]) {
      const caixa = await p.locator(sel).boundingBox();
      assert.ok(caixa.y + caixa.height <= 900, `${sel} fora da primeira tela: ${caixa.y + caixa.height}`);
    }
    const comece = (await p.locator(".cartao-comece").allInnerTexts()).map((x) => x.replace(/\s+/g, " "));
    assert.match(comece[0], pt ? /^Ver um exemplo AMERICANAS S\.A\., exercício 2021, como era em 31\/12\/2024\./ : /^See an example AMERICANAS S\.A\., fiscal year 2021, as it was on 2024-12-31\./);
    assert.match(
      comece[0],
      pt ? /patrimônio líquido de 2021 passa de R\$ 15,9 bilhões para −R\$ 12,6 bilhões no comparativo/ : /2021 equity goes from R\$15\.9 billion to −R\$12\.6 billion/,
    );
    // o exemplo em um clique: a investigação depois da revelação
    assert.match(await p.locator(".cartao-exemplo a").getAttribute("href"), /\/investigacao\/?\?cd=20990&ex=2021&data=2024-12-31$/);
    assert.match(comece[1], pt ? /AMERICANAS S\.A\., exercício 2021, em 30\/04\/2022\./ : /AMERICANAS S\.A\., fiscal year 2021, on 2022-04-30\./);
    assert.match(comece[2], pt ? /acertou 7 de 13; uma regra simples, só pelo endividamento, acertou 6\. O resultado não superou o acaso/ : /caught 7 of 13; a simple rule, based on debt alone, caught 6\. The result did not beat chance/);
    assert.match(comece[3], pt ? /^Para pesquisadores/ : /^For researchers/);
    // companhias da demonstração: ordem alfabética pelo nome do caso no gabarito, o caso público (tipo com inicial
    // maiúscula, data pública e período afetado, um ano só sem intervalo) e nada de sinal
    const linhas = (await p.locator(".linha-companhia").allInnerTexts()).map((x) => x.replace(/\s+/g, " ").trim());
    assert.equal(linhas.length, 2);
    assert.equal(
      linhas[0],
      pt ? "Americanas S.A. Irregularidade admitida pela companhia Data pública: 11/01/2023 Período afetado: 2021" : "Americanas S.A. Irregularity admitted by the company Public date: 2023-01-11 Affected period: 2021",
    );
    assert.match(linhas[1], pt ? /^Empresa Cem S\.A\. Processo da CVM .*Período afetado: / : /^Empresa Cem S\.A\. CVM proceeding .*Affected period: /);
    assert.equal(await p.locator(".linha-companhia .etiqueta-info").count(), 0, "nenhum caso da fixture termina antes de 2010");
    assert.doesNotMatch(linhas.join(" "), /alerta|alert|percentil|percentile|escore|score/i);
    // busca: concordância no singular
    await p.locator("form[role=search] input").fill("americanas");
    await p.locator("form[role=search] button[type=submit]").click();
    await p.locator(".resultados").waitFor();
    assert.match(await texto(p.locator(".resultados .rotulo")), pt ? /^1 empresa encontrada/ : /^1 company found/);
    await p.locator(".resultados a", { hasText: /AMERICANAS/ }).click();
    await p.waitForURL(/empresa/);
    await contexto.close();
  });

  test(`empresa: caminho, nome na data, histórico de nome, datas com rótulo e o nome de hoje só no fim (${idioma})`, async () => {
    const { p, contexto } = await pagina(idioma);
    await abrir(p, EMPRESA, "nav.datas");
    assert.deepEqual(await itensDoCaminho(p), pt ? ["Buscar", "AMERICANAS S.A."] : ["Search", "AMERICANAS S.A."]);
    assert.equal(await texto(p.locator("h1")), "AMERICANAS S.A.");
    assert.equal(await texto(p.locator(".linha-data")), pt ? "como era em 30/04/2022" : "as it was on 2022-04-30"); // a data inicial
    assert.match(
      await texto(p.locator(".historico-nome")),
      pt
        ? /^Antes de 2021, a companhia se chamava B2W - COMPANHIA DIGITAL; antes de 2013, B2W - COMPANHIA GLOBAL DO VAREJO\.$/
        : /^Before 2021, the company was called B2W - COMPANHIA DIGITAL/,
    );
    // o cartão da companhia logo abaixo do título, antes das datas; o caso do gabarito antes da lista de exercícios
    const antes = (a, b) => p.evaluate(([x, y]) => !!(document.querySelector(x).compareDocumentPosition(document.querySelector(y)) & 4), [a, b]);
    assert.match(await texto(p.locator(".cartao-companhia")), pt ? /^Código CVM 20990 · CNPJ / : /^CVM code 20990 · CNPJ /);
    assert.ok(await antes("h1", ".cartao-companhia"), "cartão da companhia depois do título");
    assert.ok(await antes(".cartao-companhia", "nav.datas"), "cartão da companhia antes das datas");
    assert.ok(await antes("nav.datas", ".cartao-caso"), "caso depois das datas");
    assert.ok(await antes(".cartao-caso", "#titulo-exercicios"), "caso antes da lista de exercícios");
    assert.match(await texto(p.locator(".cartao-caso")), pt ? /Irregularidade admitida pela companhia Data pública: 11\/01\/2023 Período afetado: 2021( |$)/ : /Irregularity admitted by the company Public date: 2023-01-11 Affected period: 2021( |$)/);
    const datas = (await p.locator("a.data-botao").allInnerTexts()).map((d) => d.replace(/\s+/g, " ").trim());
    assert.deepEqual(datas, pt ? ["30/04/2022 período afetado do caso", "31/12/2024 depois da revelação"] : ["2022-04-30 case's affected period", "2024-12-31 after it came to light"]);
    assert.equal(await p.locator('a.data-botao[aria-current="true"]').count(), 1);
    assert.match(await texto(p.locator('a.data-botao[aria-current="true"]')), pt ? /30\/04\/2022/ : /2022-04-30/);
    assert.match(await texto(p.locator("main")), pt ? /Demonstração estática: só estas datas/ : /Static demo: only these dates/);
    // o nome de hoje aparece só na "Informação de hoje"
    const hoje = "AMERICANAS S.A. - EM RECUPERAÇÃO JUDICIAL";
    assert.ok((await texto(p.locator("#hoje"))).includes(hoje));
    const semHoje = await p.evaluate(() => {
      const copia = document.querySelector("main").cloneNode(true);
      copia.querySelector("#hoje").remove();
      return copia.textContent;
    });
    assert.ok(!semHoje.includes(hoje));
    await p.locator("a.data-botao").nth(1).click();
    await p.waitForURL(/data=2024-12-31/);
    await p.locator(".linha-data", { hasText: pt ? "31/12/2024" : "2024-12-31" }).waitFor();
    await p.locator(".linha-exercicio a").first().click();
    await p.waitForURL(/investigacao/);
    await p.locator("#mudancas").waitFor();
    await contexto.close();
  });

  test(`investigação: aviso, resumo, como ler e índice (${idioma})`, async () => {
    const { p, contexto } = await pagina(idioma);
    await abrir(p, INV_2024, ".cartao-caso");
    assert.deepEqual(
      await itensDoCaminho(p),
      pt ? ["Buscar", "AMERICANAS S.A. - em Recuperação Judicial", "Exercício 2021"] : ["Search", "AMERICANAS S.A. - em Recuperação Judicial", "Fiscal year 2021"],
    );
    assert.equal(await texto(p.locator(".linha-data")), pt ? "Exercício 2021 · como era em 31/12/2024" : "Fiscal year 2021 · as it was on 2024-12-31");
    // "Resumo em 30 segundos" (mudança 2 da proposta de UX), no cabeçalho, antes das datas e do PDF: o selo e a frase,
    // uma régua por sinal com limite (o valor contra o limite escrito antes, com o texto ao lado) e "o que quer dizer /
    // o que não quer dizer"
    const r30 = p.locator("header.cabecalho-empresa .resumo-30");
    assert.equal(await texto(r30.locator("h2")), pt ? "Resumo em 30 segundos" : "Summary in 30 seconds");
    assert.equal(await r30.evaluate((n) => n.nextElementSibling?.className), "datas-e-acoes");
    assert.equal(
      await texto(r30.locator(".resumo-30-frase")),
      // o selo da prova da regra ("Em teste") vem ao lado do selo do estado (decisões de Roberto de 24/12/2026), com a
      // frase do estudo 1 (decisão de 25/12/2026)
      pt
        ? "Em alerta Em teste 1 dos 3 sinais com limite escrito antes passou do limite. Cerca de metade das empresas avaliadas fica em alerta, e o motor não superou o acaso no estudo 1."
        : "Alert Under test 1 of the 3 signals with a limit written beforehand crossed its limit. About half of the evaluated companies are in alert, and the engine did not beat chance in study 1.",
    );
    assert.deepEqual(
      (await r30.locator(".regua-sinal").allInnerTexts()).map((x) => x.replace(/\s+/g, " ").trim()),
      pt
        ? [
            "M-score de Beneish −0,24 · limite −1,78 · passou do limite",
            "Salto do prazo de pagamento a fornecedores (DPO) −6,8 dias · limite 30,3 dias · dentro do limite",
            "Juro implícito menos CDI médio 9,42 p.p. · limite 10,00 p.p. · dentro do limite",
          ]
        : [
            "Beneish M-score −0.24 · limit −1.78 · crossed the limit",
            "DPO jump −6.8 days · limit 30.3 days · within the limit",
            "Implied interest rate minus average CDI 9.42 p.p. · limit 10.00 p.p. · within the limit",
          ],
    );
    // na régua, o ponto do valor do M-score fica à direita da linha do limite; os do DPO e do juro, à esquerda
    const lados = await r30.locator(".regua-sinal").evaluateAll((ns) =>
      ns.map((n) => n.querySelector(".regua-valor").getBoundingClientRect().left > n.querySelector(".regua-limite").getBoundingClientRect().left),
    );
    assert.deepEqual(lados, [true, false, false]);
    assert.match(await texto(r30.locator(".quer")), pt ? /^O que quer dizer Vale olhar estas contas com mais cuidado/ : /^What it means These accounts deserve a closer look/);
    assert.match(await texto(r30.locator(".nao-quer")), pt ? /Não é prova de irregularidade, nem acusação, nem recomendação de investimento\.$/ : /It is not proof of irregularity, an accusation or investment advice\.$/);
    assert.equal(
      await texto(r30.locator(".resumo-30-caso")),
      pt
        ? "Caso público desde 11/01/2023: irregularidade admitida pela companhia. O exercício 2021 está dentro do período afetado."
        : "Public case since 2023-01-11: irregularity admitted by the company. Fiscal year 2021 is inside the affected period.",
    );
    assert.equal(await r30.locator('a[href="#resumo"]').count(), 1);
    // o aviso de diferenças logo abaixo do cabeçalho, com link para a seção
    const aviso = p.locator(".aviso-topo");
    assert.match(
      await texto(aviso),
      pt
        ? /^6 contas com diferença destacada no comparativo da DFP 2022, entregue em 16\/11\/2023\. /
        : /^6 accounts with a highlighted difference in the comparative of the 2022 DFP, filed on 2023-11-16\. /,
    );
    assert.equal(await aviso.evaluate((n) => n.previousElementSibling?.tagName), "HEADER");
    assert.equal(await aviso.locator("a").getAttribute("href"), "#mudancas");
    // resumo: quatro cartões
    const manip = await texto(p.locator(".resumo-manip"));
    assert.match(manip, pt ? /Em alerta/ : /Alert/);
    assert.match(manip, pt ? /Disparou: M-score de Beneish\. Abaixo do corte: Salto do prazo de pagamento/ : /Fired: Beneish M-score\. Below the cut-off:/);
    // risco e qualidade: rótulo pequeno em caixa alta (com "só contexto" uma vez só, sem selo), o número grande numa
    // linha própria e uma linha curta embaixo
    const linhasDe = async (sel) => (await p.locator(`${sel} > *`).allInnerTexts()).map((x) => x.replace(/\s+/g, " ").trim());
    assert.deepEqual(
      await linhasDe(".resumo-risco"),
      pt
        ? ["RISCO FINANCEIRO · SÓ CONTEXTO", "Z'' = 2,05", "Percentil 46 no setor (45 empresas). Sem zona de corte."]
        : ["FINANCIAL RISK · CONTEXT ONLY", "Z'' = 2.05", "Percentile 46 in the sector (45 companies). No cut-off zone."],
    );
    assert.deepEqual(
      await linhasDe(".resumo-qualidade"),
      pt
        ? ["QUALIDADE FINANCEIRA · SÓ CONTEXTO", "F = 5/9", "8 dos 9 sinais calculáveis. Mede força financeira, não qualidade do lucro."]
        : ["FINANCIAL QUALITY · CONTEXT ONLY", "F = 5/9", "8 of the 9 signals computable. Measures financial strength, not earnings quality."],
    );
    for (const sel of [".resumo-risco", ".resumo-qualidade"]) {
      assert.equal(await p.locator(`${sel} .selo`).count(), 0, `${sel}: sem selo repetindo "só contexto"`);
      assert.equal(await p.locator(`${sel} .rotulo-cartao`).evaluate((n) => getComputedStyle(n).textTransform), "uppercase");
      // espaços sem quebra no rótulo: o "·" não abre linha e "só contexto" não se separa
      assert.match(await p.locator(`${sel} .rotulo-cartao`).textContent(), /\u00a0· \S+\u00a0\S+$/);
      const [rotulo, numero] = await p.locator(`${sel} > *`).evaluateAll((ns) => ns.slice(0, 2).map((n) => parseFloat(getComputedStyle(n).fontSize)));
      assert.ok(numero > 1.8 * rotulo, `${sel}: número grande (${numero}px) e rótulo pequeno (${rotulo}px)`);
    }
    assert.match(
      await texto(p.locator(".cartao-caso")),
      pt
        ? /Irregularidade admitida pela companhia Data pública: 11\/01\/2023 Período afetado: 2021 O exercício 2021 está dentro do período afetado\./
        : /Irregularity admitted by the company Public date: 2023-01-11 Affected period: 2021 Fiscal year 2021 is inside the affected period\./,
    );
    const fundoCaso = await p.locator(".cartao-caso").evaluate((n) => getComputedStyle(n).backgroundColor);
    const cinzaClaro = await p.evaluate(() => {
      const n = document.body.appendChild(document.createElement("div"));
      n.style.background = "var(--brand-soft)";
      const cor = getComputedStyle(n).backgroundColor;
      n.remove();
      return cor;
    });
    assert.equal(fundoCaso, cinzaClaro, "caso do gabarito em fundo cinza claro");
    assert.match(await texto(p.locator(".nao-somam")), pt ? /não se somam/ : /do not add up/);
    await p.locator("details.como-ler summary").click();
    assert.match(
      await texto(p.locator("details.como-ler")),
      pt
        ? /testadas de 2010 a 2023; alertaram 49,9% das empresas-ano não financeiras e acertaram 7 de 13 casos/
        : /tested from 2010 to 2023; they flagged 49\.9% of non-financial company-years and caught 7 of 13 cases/,
    );
    // índice "Nesta página" com as âncoras; o título não fica debaixo do aviso fixo
    const ancoras = await p.locator("nav.indice a").evaluateAll((as) => as.map((a) => a.getAttribute("href")));
    // "Notas explicativas" (Fase F1) vem depois de "Parecer e auditor", com a seção ligada
    assert.deepEqual(ancoras, ["#resumo", "#manipulacao", "#risco", "#qualidade", "#mapa", "#parecer", "#trechos", "#mudancas", "#limites", "#hoje"]);
    for (const a of ancoras) assert.equal(await p.locator(a).count(), 1, a);
    await p.locator('nav.indice a[href="#qualidade"]').click();
    await p.waitForFunction(() => Math.abs(document.querySelector("#qualidade").getBoundingClientRect().top) < 200);
    const titulo = await p.locator("#titulo-qualidade").boundingBox();
    const fixo = await p.locator(".aviso").boundingBox();
    assert.ok(titulo.y >= fixo.y + fixo.height, `título escondido: ${titulo.y} < ${fixo.y + fixo.height}`);
    assert.match(await texto(p.locator("#manipulacao .subtitulo")), pt ? /É a única família que dispara alerta/ : /only family that triggers alerts/);
    assert.match(await texto(p.locator("#risco .subtitulo")), pt ? /não manipulação/ : /not manipulation/);
    await contexto.close();
  });

  // O mapa do dinheiro (mudança 5), aprovado por Roberto para o site oficial em 09/12/2026: no build normal (este, sem
  // NEXT_PUBLIC_PREVIA), sem noindex nem faixa de prévia, com o nome da época do FCA e nenhum "fraude".
  test(`mapa do dinheiro no build normal: seção, sem noindex, sem "fraude" (${idioma})`, async () => {
    const { p, contexto, erros } = await pagina(idioma);
    const semNoindex = async () => {
      const robots = await p.evaluate(() => document.querySelector('meta[name="robots"]')?.getAttribute("content") ?? "");
      assert.ok(!/noindex/i.test(robots), `noindex fora da prévia: ${robots}`);
      assert.equal(await p.locator(".faixa-previa").count(), 0);
    };
    // a Americanas não tem mapa nos dados de teste: a seção aparece com a frase de quando não há mapa
    await abrir(p, INV_2024, "#mapa");
    await p.locator("#mapa").getByText(pt ? "Sem mapa para este exercício" : "No map for this fiscal year").waitFor();
    assert.equal(await texto(p.locator("#titulo-mapa")), pt ? "Mapa do dinheiro" : "Money map");
    assert.equal(
      await texto(p.locator("#mapa .subtitulo")),
      pt
        ? "De onde veio e para onde foi o caixa do ano, como a companhia declarou na DFC."
        : "Where the year's cash came from and where it went, as the company declared it in the cash flow statement.",
    );
    assert.ok(!/fraud|prévia|preview/i.test(await texto(p.locator("#mapa"))));
    await semNoindex();
    if (pt) {
      // a companhia fictícia 100: o mapa desenhado, com o nome da época do FCA, nunca o do índice ("EMPRESA 100")
      await abrir(p, INV_FIXTURE, "#mapa .mapa");
      const mapa = await texto(p.locator("#mapa"));
      assert.equal(await texto(p.locator("#mapa .mapa-faixa")), "Descritivo, não é alerta nem acusação.");
      assert.match(mapa, /Nome da época \(FCA\): COMPANHIA FICTÍCIA DA ÉPOCA S\.A\. · DFP 2020/);
      assert.ok(!mapa.includes("EMPRESA 100"), "o mapa mostra o nome do índice da DFP");
      assert.ok(!/fraud/i.test(mapa));
      assert.equal(await p.locator("#mapa svg.mapa-desenho").count(), 1);
      await semNoindex();
      // a página da empresa: o link "Mapa do dinheiro" só no exercício com mapa, para a seção do mapa na investigação
      await abrir(p, "/empresa/?cd=100&data=2022-04-30", ".linha-exercicio");
      const links = await p.locator(".linha-exercicio").evaluateAll((ls) =>
        ls.map((l) => [l.querySelector("span")?.textContent?.trim(), l.querySelector("a.link-mapa")?.getAttribute("href") ?? null]),
      );
      assert.deepEqual(links.map(([ex, href]) => [ex, href === null]), [["Exercício 2021", true], ["Exercício 2020", false]]);
      assert.match(links[1][1], /\/investigacao\/?\?cd=100&ex=2020&data=2022-04-30#mapa$/);
      assert.equal(await texto(p.locator("a.link-mapa")), "Mapa do dinheiro");
      await semNoindex();
      await p.locator("a.link-mapa").click();
      await p.waitForURL(/ex=2020.*#mapa$/);
      await p.locator("#mapa .mapa").waitFor();
      await p.waitForFunction(() => Math.abs(document.querySelector("#mapa").getBoundingClientRect().top) < 200);
    }
    assert.deepEqual(erros, []);
    await contexto.close();
  });

  test(`investigação: cartões, selos, M-score expandido, F, Z'' e ajuda (${idioma})`, async () => {
    const { p, contexto } = await pagina(idioma);
    await abrir(p, INV_2024, ".cartao-mscore");
    const m = p.locator(".cartao-mscore");
    assert.match(await texto(m), pt ? /O que mede.*Por que pode indicar manipulação/ : /What it measures.*Why it may indicate manipulation/);
    assert.match(await texto(m.locator(".valor-grande")), /^−0[,.]240/);
    assert.match(await texto(m.locator(".regra")), pt ? /Regra do estudo 1: M > −1,78/ : /Study 1 rule: M > −1\.78/);
    assert.ok(await m.locator("details.detalhes").evaluate((d) => d.open), "M-score abre expandido no computador");
    assert.ok(await m.locator(".quadro").isVisible(), "explicação alternativa num quadro");
    assert.equal(await m.locator(".grade-componentes > li.componente").count(), 8);
    assert.match(await texto(m.locator(".componentes h4")), pt ? /não têm regra própria; entram juntos no M-score/ : /no rule of their own/);
    assert.match(await texto(m.locator("li.componente").first()), pt ? /^DSRI, índice de dias de recebimento .*Recebíveis em relação às vendas/ : /^DSRI.*Receivables relative to sales/);
    assert.equal(await m.locator("li.componente .barra-percentil").count(), 8);
    // selos: "Sem alerta" em cinza neutro (nunca verde) e "Só contexto"
    const sem = p.locator(".cartao-sinal .selo-sem_alerta").first();
    assert.equal(await texto(sem), pt ? "Sem alerta" : "No alert");
    const [r, g, b] = (await sem.evaluate((n) => getComputedStyle(n).backgroundColor)).match(/\d+/g).map(Number);
    assert.ok(Math.max(r, g, b) - Math.min(r, g, b) < 16, `"sem alerta" não é cinza: ${r},${g},${b}`);
    assert.ok((await p.locator(".cartao-sinal .selo-contexto").count()) >= 3);
    // os outros cartões ficam fechados, com "Ver detalhes"
    const dpo = p.locator("#manipulacao .grade .cartao-sinal").first();
    assert.equal(await dpo.locator("details.detalhes").evaluate((d) => d.open), false);
    // F: os nove sinais com rótulos e resultado em texto
    const f = await texto(p.locator("#qualidade .cartao-sinal"));
    const sinaisF = pt
      ? ["Lucro sobre o ativo (ROA) sim", "Caixa operacional sobre o ativo (CFO) não", "Sem emissão de ações (EQ_OFFER) não calculável"]
      : ["Return on assets (ROA) yes", "Operating cash flow on assets (CFO) no", "No equity issuance (EQ_OFFER) not computable"];
    for (const x of sinaisF) assert.ok(f.includes(x), `F: falta ${x}`);
    assert.match(f, pt ? /"sim" soma 1 ponto ao F/ : /"yes" adds 1 point to F/);
    // Z'': componentes com nomes legíveis
    assert.match(await texto(p.locator("#risco .cartao-sinal")), pt ? /X1 capital de giro \/ ativo/ : /X1 working capital \/ assets/);
    // ajuda: o "?" da regra do M-score abre o verbete do glossário e fecha com Esc
    const ajuda = m.locator(".regra .ajuda-btn");
    assert.equal(await ajuda.getAttribute("aria-label"), pt ? "Ajuda sobre Regra do estudo 1" : "Help on Study 1 rule");
    await ajuda.click();
    assert.match(
      await texto(m.locator(".regra .ajuda-caixa")),
      pt ? /Vem do artigo de Beneish \(1999\), estimado nos EUA, e nunca foi recalibrado para o Brasil/ : /Beneish \(1999\), estimated in the US, and was never recalibrated for Brazil/,
    );
    await p.keyboard.press("Escape");
    assert.equal(await m.locator(".regra .ajuda-caixa").count(), 0);
    await contexto.close();
  });

  for (const tema of ["light", "dark"]) {
    test(`só o selo "Em alerta" é preenchido de preto; a etiqueta da faixa em cinza claro (${idioma}, ${tema})`, async () => {
      // Identidade visual de 07/12/2026: entre os selos e as etiquetas, o preenchimento preto (no escuro, o claro, a
      // paleta invertida) fica só no "Em alerta"; a faixa do topo e os botões pretos são navegação, não estado.
      const { p, contexto } = await pagina(idioma, COMPUTADOR, tema);
      await abrir(p, INV_2024, ".cartao-mscore");
      await abrirTudo(p);
      const alerta = p.locator(".selo-alerta").first();
      const [fundoAlerta, letraAlerta] = await alerta.evaluate((n) => [getComputedStyle(n).backgroundColor, getComputedStyle(n).color]);
      assert.notEqual(fundoAlerta, letraAlerta);
      const contextoCor = await p.locator(".selo-contexto").first().evaluate((n) => [getComputedStyle(n).backgroundColor, getComputedStyle(n).color]);
      // "Acima da faixa da própria empresa": cinza claro, como "Só contexto"
      const faixa = p.locator(".etiqueta-faixa");
      assert.ok((await faixa.count()) > 0, "a investigação de teste tem a etiqueta da faixa");
      assert.deepEqual(await faixa.first().evaluate((n) => [getComputedStyle(n).backgroundColor, getComputedStyle(n).color]), contextoCor);
      // nenhum outro selo ou etiqueta tem o fundo do "Em alerta", em nenhuma tela
      for (const [caminho, esperar] of [[INV_2024, ".cartao-mscore"], ["/", ".linha-companhia"], [EMPRESA, "nav.datas"]]) {
        if (caminho !== INV_2024) {
          await abrir(p, caminho, esperar);
          await abrirTudo(p);
        }
        const fora = await p.evaluate((fundo) => {
          const out = [];
          for (const n of document.querySelectorAll('.selo, [class*="etiqueta"], [class*="selo-"]')) {
            if (n.closest(".selo-alerta")) continue;
            if (getComputedStyle(n).backgroundColor === fundo) out.push(`${n.tagName.toLowerCase()}.${[...n.classList].join(".")}`);
          }
          return out;
        }, fundoAlerta);
        assert.deepEqual(fora, [], `${caminho}: outro selo ou etiqueta preenchido como o "Em alerta"`);
      }
      await contexto.close();
    });
  }

  test(`trechos dos documentos (Fase F1): título, subseções, página, omissão de nome, como foi testado e nenhum selo (${idioma})`, async () => {
    const { p, contexto } = await pagina(idioma);
    await abrir(p, INV_LEITURA, "#trechos");
    const ancoras = await p.locator("nav.indice a").evaluateAll((as) => as.map((a) => a.getAttribute("href")));
    assert.ok(ancoras.includes("#trechos") && ancoras.indexOf("#trechos") === ancoras.indexOf("#parecer") + 1);
    const secao = p.locator("#trechos");
    assert.equal(await texto(secao.locator("h2")), pt ? "Trechos dos documentos (copiados; não gera alerta)" : "Document excerpts (copied; no alert)");
    assert.deepEqual(await secao.locator(".cartao > h3").allInnerTexts(),
      pt ? ["Notas explicativas", "Relatório do auditor", "Formulário de Referência"] : ["Explanatory notes", "Auditor's report", "Reference Form"]);
    const tudo = await texto(secao);
    assert.match(tudo, pt ? /Ausência de menção não prova ausência\./ : /Absence of mention does not prove absence\./);
    // como o leitor foi testado: os números da saída da medida do leitor em uso (leitor-f1-2, docs/leitor_medida_f1_2.json)
    const saida = JSON.parse(readFileSync(join(RAIZ, "docs", "leitor_medida_f1_2.json"), "utf-8"));
    const medida = saida.leitor.f1_2.totais;
    const dec = (x) => (pt ? x.toFixed(3).replace(".", ",") : x.toFixed(3));
    const congelado = saida.commit.slice(0, 7);
    assert.ok(tudo.includes(pt
      ? `Como o leitor foi testado: ${medida.casos} casos guardados, medida única com o leitor congelado (${congelado}): precisão ${dec(medida.precisao)}, cobertura ${dec(medida.cobertura)}, conferência literal em ${medida.conferidos} de ${medida.trechos_mostrados} trechos, nenhum nome de pessoa física (docs/leitor_medida_f1_2.json).`
      : `How the reader was tested: ${medida.casos} held-out cases, a single measurement with the frozen reader (${congelado}): precision ${dec(medida.precisao)}, coverage ${dec(medida.cobertura)}, literal check on ${medida.conferidos} of ${medida.trechos_mostrados} excerpts, no natural-person name (docs/leitor_medida_f1_2.json).`), "como o leitor foi testado");
    // trecho mostrado: literal, em português, com os rótulos e a página (e "trecho original" na interface em inglês)
    const primeiro = secao.locator("figure.trecho").first();
    assert.match(await texto(primeiro.locator("blockquote")), /A controladora prestou aval em empréstimos/);
    assert.equal(await primeiro.locator("blockquote").getAttribute("lang"), "pt");
    assert.match(await texto(primeiro.locator(".rotulos-trecho")), /^\[[^\]]+\]$/);
    assert.equal(await texto(primeiro.locator("figcaption")), pt ? "página 1" : "page 1 · original excerpt in Portuguese");
    // trecho com nome de pessoa física: omitido, com a página; nome nenhum na tela
    assert.match(await texto(secao.locator(".trecho-omitido").first()), pt ? /^Trecho omitido; ver página 1 do documento$/ : /^Excerpt omitted; see page 1 of the document$/);
    assert.ok(!/Ernesto|Barbosa|Paulo Fictício/.test(tudo), "nome de pessoa física na tela");
    // só fato: nenhum selo, nenhum alerta
    assert.equal(await secao.locator(".selo").count(), 0);
    assert.match(tudo, pt ? /Tipo de opinião: Com ressalva/ : /Type of opinion: Qualified/);
    assert.match(tudo, /operações de risco sacado com bancos de primeira linha/);
    const partes = await secao.locator(".tabela tbody tr td:first-child").allInnerTexts();
    assert.deepEqual(partes, ["Exemplo Holding S.A.", pt ? "parte relacionada (nome omitido)" : "related party (name omitted)"]);
    assert.match(tudo, pt ? /É a única versão disponível nos dados abertos; as versões anteriores não estão lá\./ : /It is the only version available in the open data; earlier versions are not there\./);
    assert.equal(await secao.locator(".limites-leitura li").count(), 2);
    await contexto.close();
  });

  test(`fatos relevantes e comunicados (Fase F2a): contagem, listas recolhidas, fatos relevantes primeiro, link e nada depois da data (${idioma})`, async () => {
    const { p, contexto } = await pagina(idioma);
    const inv = JSON.parse(readFileSync(join(RAIZ, "docs", "exemplos", `americanas_2021_em_2024-12-31_${idioma}.json`), "utf-8"));
    const fc = inv.o_que_se_sabia.fatos_e_comunicados;
    await abrir(p, INV_2024, "#mudancas");
    const bloco = p.locator(".fatos-e-comunicados");
    assert.equal(await texto(bloco.locator("h4")), pt ? "Fatos relevantes e comunicados ao mercado" : "Material facts and market notices");
    const n = (x) => x.toLocaleString(pt ? "pt-BR" : "en-US");
    assert.deepEqual(await bloco.locator("summary").allInnerTexts(),
      pt ? [`Fatos relevantes (${n(fc.contagem.fato_relevante)} documentos)`, `Comunicados ao mercado (${n(fc.contagem.comunicado_ao_mercado)} documentos)`]
        : [`Material facts (${n(fc.contagem.fato_relevante)} documents)`, `Market notices (${n(fc.contagem.comunicado_ao_mercado)} documents)`]);
    // recolhidas: a tabela só é montada quando a lista é aberta
    assert.equal(await bloco.locator(".tabela-ipe").count(), 0);
    await bloco.locator("summary").first().click();
    const linhas = bloco.locator(".tabela-ipe tbody tr");
    await linhas.first().waitFor();
    const fatos = fc.itens.filter((x) => x.categoria === "fato_relevante");
    assert.equal(await linhas.count(), new Set(fatos.map((x) => x.grupo)).size);  // versões e repetidos numa linha só
    assert.ok(new Set(fatos.map((x) => x.grupo)).size < fatos.length);
    assert.equal(await texto(linhas.first().locator("td").nth(0)), pt ? fatos[0].data_entrega.split("-").reverse().join("/") : fatos[0].data_entrega);
    const links = await bloco.locator(".tabela-ipe a").evaluateAll((as) => as.map((a) => a.getAttribute("href")));
    assert.ok(links.length > 0 && links.every((h) => h.startsWith("https://www.rad.cvm.gov.br/")));
    assert.ok(fc.itens.every((x) => x.data_entrega <= inv.data_referencia));
    const omitidos = await bloco.locator(".tabela-ipe td.trecho-omitido").allInnerTexts();
    assert.ok(omitidos.length > 0 && omitidos.every((x) => (pt
      ? /^(assunto omitido \(possível nome de pessoa\)|sem assunto nos dados abertos); ver o documento na CVM/
      : /^(subject omitted \(possible person's name\)|no subject in the open data); see the document at the CVM/).test(x)));
    assert.ok(omitidos.some((x) => (pt ? /^sem assunto nos dados abertos/ : /^no subject in the open data/).test(x)));
    assert.ok((await texto(bloco.locator(".tabela-ipe"))).includes(pt ? "versões 1 e 2" : "versions 1 and 2"));
    // o endereço com #fatos-relevantes abre a lista
    await p.goto(`${servidor.url}${INV_2024}#fatos-relevantes`);
    await p.locator("#fatos-relevantes .tabela-ipe tbody tr").first().waitFor();
    assert.equal(await p.locator("#fatos-relevantes").getAttribute("open"), "");
    await contexto.close();
  });

  test(`investigação na época: sem DFP seguinte, o link para o que se soube depois (${idioma})`, async () => {
    const { p, contexto } = await pagina(idioma);
    await abrir(p, INV_2022, "#mudancas");
    assert.equal(await p.locator(".aviso-topo").count(), 0);
    assert.match(await texto(p.locator("#mudancas")), pt ? /a DFP de 2022 ainda não tinha sido entregue/ : /the 2022 DFP had not been filed yet/);
    await p.locator("#mudancas a", { hasText: pt ? "Ver a mesma investigação em 31/12/2024" : "See the same investigation on 2024-12-31" }).click();
    await p.waitForURL(/data=2024-12-31/);
    await p.locator(".aviso-topo").waitFor();
    await contexto.close();
  });

  test(`faixa de Tukey com a unidade uma vez só (${idioma})`, async () => {
    const { p, contexto } = await pagina(idioma);
    await abrir(p, INV_2024, "#mudancas");
    const t = await textoDaTela(p);
    const faixa = pt
      ? /faixa de Tukey \(1,5 × IQR\): de (\S+) a (\S+) \(([^)]+)\); valor/g
      : /Tukey range \(1\.5 × IQR\): from (\S+) to (\S+) \(([^)]+)\); value/g;
    const achadas = [...t.matchAll(faixa)];
    assert.ok(achadas.length > 0, "nenhuma faixa de Tukey na tela");
    const numero = pt ? /^−?\d{1,3}(\.\d{3})*(,\d+)?$/ : /^−?\d{1,3}(,\d{3})*(\.\d+)?$/;
    for (const [frase, a, b, unidade] of achadas) {
      assert.match(a, numero, frase);
      assert.match(b, numero, frase);
      assert.ok(unidade.length > 0 && frase.split(unidade).length === 2, `unidade repetida: ${frase}`);
    }
    await contexto.close();
  });

  test(`caminhos do repositório viram links para arquivos que existem (${idioma})`, async () => {
    const { p, contexto } = await pagina(idioma);
    await abrir(p, INV_2024, "#mudancas");
    await abrirTudo(p);
    const caminho = pt ? "docs/resultados.md" : "docs/en/results.md";
    const link = p.locator("a", { hasText: new RegExp(`^${caminho.replace(/[./]/g, "\\$&")}$`) }).first();
    assert.equal(await link.getAttribute("href"), REPOSITORIO + caminho);
    const alvos = await p.locator(`a[href^="${REPOSITORIO}"]`).evaluateAll((as) => as.map((a) => a.getAttribute("href")));
    assert.ok(alvos.length > 0);
    for (const alvo of alvos) assert.ok(existsSync(join(RAIZ, alvo.slice(REPOSITORIO.length))), `link quebrado: ${alvo}`);
    await contexto.close();
  });

  test(`"Como o motor foi testado" explica o estudo (${idioma})`, async () => {
    const { p, contexto } = await pagina(idioma);
    await abrir(p, TESTADO, "table");
    const regras = await p.locator("table").first().locator("tbody tr").allInnerTexts();
    assert.equal(regras.length, 4);
    assert.match(regras[0].replace(/\s+/g, " "), pt ? /M-score de Beneish.*não financeiras.*M > −1,78/ : /Beneish M-score.*non-financial.*M > −1\.78/);
    const main = await texto(p.locator("main"));
    assert.match(main, pt ? /Exercícios de 2010 a 2023/ : /Fiscal years 2010 to 2023/);
    assert.match(main, pt ? /7 de 13 casos acertáveis/ : /7 of 13/);
    assert.ok(await p.locator('main a[href$="docs/pre-registro.md"]').count());
    assert.ok(await p.locator('main a[href$="ficha-do-motor.md"], main a[href$="engine-card.md"]').count());
    await contexto.close();
  });

  test(`"Estado do Chiocca": números do JSON, selos por grupo, próximas datas, menu e sem violação séria (${idioma})`, async () => {
    const { p, contexto, erros } = await pagina(idioma);
    await abrir(p, ESTADO, "table");
    assert.equal(await texto(p.locator("main h1")), pt ? "Estado do Chiocca" : "State of Chiocca");
    assert.equal(await texto(p.locator('nav.nav-principal a[aria-current="page"]')), pt ? "Estado do Chiocca" : "State of Chiocca");
    const main = await texto(p.locator("main"));
    assert.match(main, pt ? /9\.474 de 9\.474/ : /9,474 of 9,474/);
    assert.match(main, pt ? /3\.884/ : /3,884/);
    assert.match(main, pt ? /o motor acertou 7 de 13/ : /the engine detected 7 of 13/);
    assert.match(main, pt ? /69,3%/ : /69\.3%/);
    // a palavra do tema só nas frases listadas (web/tests/contrato/frases_do_tema.json), uma vez cada
    const semTema = Object.values(TEMA[idioma]).reduce((s, frase) => s.replace(frase, ""), main);
    assert.doesNotMatch(semTema, /fraude|fraud|\{[a-z]\}/i);
    // as duas frases de Roberto da noite de 25/12/2026, com os números do JSON
    assert.ok(main.includes(
      pt
        ? "Num teste exploratório de 25/12/2026, a melhor de três candidatas a novo sinal não passou: em 2018 a 2022, acertou menos do que um sorteio acertaria em média."
        : "In an exploratory test of 2026-12-25, the best of three candidates for a new signal did not pass: from 2018 to 2022, it got fewer right than a random draw would get on average.",
    ));
    assert.ok(main.includes(
      pt
        ? "saírem juntas é de 24%. Se a regra boba também tiver ligação própria com as republicações, a chance é menor: cerca de 2% quando a ligação dela é do mesmo tamanho."
        : "come out together is 24%. If the naive rule also has a link of its own with the restatements, the chance is smaller: about 2% when its link is of the same size.",
    ));
    assert.match(main, pt ? /O objetivo Chegar a um detector comprovado/ : /The goal To reach a proven detector/);
    // o caso de borda da política, com a frase dele
    assert.match(
      main,
      pt
        ? /sem "associação positiva", a frase é outra: "Não foi comprovado que as empresas em alerta republicam as demonstrações mais que as outras\."/
        : /without "positive association", the sentence is different: "It was not shown that the companies in alert restate their financial statements more than the others\."/,
    );
    // os selos: a regra das financeiras é "Exploratório", nunca "Em teste"; "Testado" em nenhum alerta, hoje
    const selos = (await p.locator("table").first().locator("tbody tr").allInnerTexts()).map((x) => x.replace(/\s+/g, " "));
    assert.equal(selos.length, 3);
    assert.match(
      selos[0],
      pt
        ? /^Em teste .*não financeiras Cerca de metade das empresas avaliadas fica em alerta, e o motor não superou o acaso no estudo 1\./
        : /^Under test .*non-financial companies About half of the evaluated companies are in alert, and the engine did not beat chance in study 1\./,
    );
    assert.doesNotMatch(selos.slice(1).join(" "), pt ? /Cerca de metade/ : /About half/);
    assert.match(selos[1], pt ? /^Exploratório .*financeiras/ : /^Exploratory .*financial/);
    assert.doesNotMatch(selos[1], pt ? /não financeiras/ : /non-financial/);
    assert.match(selos[2], pt ? /^Testado Nenhum alerta, hoje/ : /^Tested No alert, today/);
    const datas = await p.locator("table").nth(1).locator("tbody tr").allInnerTexts();
    assert.equal(datas.length, 4);
    assert.match(datas[1], pt ? /31\/05\/2027/ : /2027-05-31/);
    assert.ok(await p.locator('main a[href$="/como-o-motor-foi-testado/"], main a[href$="/como-o-motor-foi-testado"]').count());
    assert.ok(await p.locator('footer a[href$="/estado-do-chiocca/"], footer a[href$="/estado-do-chiocca"]').count());
    assert.deepEqual(await violacoesSerias(p, ESTADO), []);
    assert.deepEqual(erros, []);
    await contexto.close();
  });

  test(`"A autópsia da Americanas": o texto da rota, os links do rodapé e da página inicial, sem aviso de prévia (${idioma})`, async () => {
    const { p, contexto, erros } = await pagina(idioma);
    const nome = pt ? "A autópsia da Americanas" : "The Americanas autopsy";
    // o link do rodapé e o do cartão "Na época", que é o da Americanas; no menu de cima ela não entra
    await abrir(p, "/", ".linha-companhia");
    assert.equal(await p.locator("header.topo").getByText(nome).count(), 0);
    assert.equal(await p.locator('footer a[href$="/autopsia-da-americanas/"], footer a[href$="/autopsia-da-americanas"]').count(), 1);
    await p.locator(".cartao-comece a", { hasText: nome }).click();
    await p.waitForURL(/autopsia-da-americanas/);
    await p.locator("main table").first().waitFor();
    assert.equal(
      await texto(p.locator("main h1")),
      pt ? "Americanas: o que os balanços mostravam oito meses antes" : "Americanas: what the statements showed eight months earlier",
    );
    assert.equal(await p.locator("main h1").count(), 1);
    assert.equal(await p.locator("main h2").count(), 6);
    assert.equal(await p.locator("main table").count(), 4);
    assert.equal(await p.locator("main .quadro").count(), 1);
    const main = await texto(p.locator("main"));
    assert.ok(main.includes(
      pt
        ? "O pré-registro esperava que o M-score disparasse pelo lucro que não virou caixa e pela piora na qualidade dos ativos. Ele disparou principalmente pela receita"
        : "The pre-registration expected the M-score to fire because of net income that had not turned into cash and because of a decline in asset quality. It fired mainly",
    ));
    assert.ok(main.includes(pt ? "Um alerta diz onde olhar; não é acusação." : "An alert says where to look; it is not an accusation."));
    assert.doesNotMatch(main, /prévia|preview|\*\*|\{\w+\}/i);
    // a palavra só dentro de aspas, na citação da companhia
    assert.doesNotMatch(main.replace(/"[^"]*"/g, ""), /fraude|fraud|suspeit|suspect/i);
    // os links dos documentos são da CVM e abrem fora; o dos números é o do repositório, por commit
    const links = await p.locator("main a").evaluateAll((as) => as.map((a) => [a.href, a.target, a.rel]));
    assert.ok(links.length > 8);
    for (const [href, alvo, rel] of links) {
      assert.match(href, /^https?:\/\/www\.rad\.cvm\.gov\.br\/|^https:\/\/github\.com\/robertochiocca\/chiocca\/blob\/[0-9a-f]{40}\/docs\/autopsia_americanas_numeros\.json$/);
      assert.equal(alvo, "_blank");
      assert.equal(rel, "noopener noreferrer");
    }
    assert.deepEqual(erros, []);
    await contexto.close();
    // no celular, nada passa da largura, e a tabela só de texto vira fichas, com o rótulo de cada coluna
    for (const width of [390, 320]) {
      const c = await pagina(idioma, { ...CELULAR, viewport: { width, height: 844 } });
      await abrir(c.p, AUTOPSIA, "main table");
      assert.ok((await c.p.evaluate(() => document.documentElement.scrollWidth)) <= width, `a página passa da largura em ${width} px`);
      const cabecalho = c.p.locator("main table.fichas thead").first();
      assert.ok((await cabecalho.boundingBox()).width <= 1);
      const rotulo = await c.p.locator("main table.fichas tbody tr").first().locator("td").nth(2)
        .evaluate((n) => getComputedStyle(n, "::before").content);
      assert.match(rotulo, /[A-Za-z]/);
      await c.contexto.close();
    }
  });

  test(`"Como funciona": do menu e da página inicial, o texto aprovado, sem aviso de prévia (${idioma})`, async () => {
    const { p, contexto, erros } = await pagina(idioma);
    const nome = pt ? "Como funciona" : "How it works";
    const chamada = pt ? "Para quem nunca leu um balanço. Um exemplo só, do começo ao fim: a Americanas." : "For anyone who has never read a balance sheet. One example only, from beginning to end: Americanas.";
    await abrir(p, "/", ".linha-companhia");
    assert.equal(await texto(p.locator("section[aria-labelledby=titulo-passos] .como-funciona")), `${nome} ${chamada}`);
    await p.locator(".como-funciona a").click();
    await p.waitForURL(/como-funciona/);
    await p.locator("main table").first().waitFor();
    // no menu, só o item dela acende (o de "Como o motor foi testado", que também começa com "como", não)
    assert.equal(await texto(p.locator('nav.nav-principal a[aria-current="page"]')), nome);
    assert.equal(await texto(p.locator("main h1")), nome);
    assert.deepEqual([await p.locator("main h1").count(), await p.locator("main h2").count()], [1, 6]);
    assert.deepEqual([await p.locator("main table").count(), await p.locator("main .quadro").count()], [3, 1]);
    const main = await texto(p.locator("main"));
    assert.ok(main.startsWith(`${nome} ${chamada}`));
    assert.ok(main.includes(pt ? "Ninguém recebeu este alerta na época: a conta foi feita em 2026, com o caso já conhecido." : "Nobody received this alert at the time: the calculation was made in 2026, with the case already known."));
    assert.ok(main.includes(pt ? "não está comprovado que ele acerte mais que o acaso" : "it is not proven that it does better than chance"));
    assert.doesNotMatch(await texto(p.locator("body")), /prévia|preview|\*\*|\{\w+\}/i);
    assert.equal(await p.locator('meta[name="robots"]').count(), 0);
    // a palavra só na frase "um alerta não prova fraude"
    assert.doesNotMatch(main.replace(new RegExp(TEMA.como_funciona[idioma], "gi"), ""), /fraude|fraud|suspeit|suspect/i);
    // o nome técnico, entre parênteses, menor que a pergunta
    const tamanhos = await p.locator("main td em").first().evaluate((n) => [n, n.parentElement].map((x) => parseFloat(getComputedStyle(x).fontSize)));
    assert.ok(tamanhos[0] < tamanhos[1], `nome técnico do tamanho do texto: ${tamanhos}`);
    // os links para o próprio site abrem nesta aba; os da CVM e do repositório, em outra
    const links = await p.locator("main a").evaluateAll((as) => as.map((a) => [new URL(a.href), a.target, a.rel]).map(([u, alvo, rel]) => [u.host, u.pathname, alvo, rel]));
    const aqui = new URL(servidor.url).host;
    const internos = links.filter(([host]) => host === aqui).map(([, caminho, alvo]) => [caminho.split("/").filter(Boolean).at(-1), alvo]);
    assert.deepEqual(internos, [["autopsia-da-americanas", ""], ["metodo", ""], ["estado-do-chiocca", ""]]);
    const externos = links.filter(([host]) => host !== aqui);
    assert.equal(externos.length, 3);
    for (const [host, , alvo, rel] of externos) assert.deepEqual([/^www\.rad\.cvm\.gov\.br$|^github\.com$/.test(host), alvo, rel], [true, "_blank", "noopener noreferrer"]);
    await p.locator("main a", { hasText: pt ? "Método" : "Method" }).click();
    await p.waitForURL(/metodo/);
    await p.locator(".destinos").waitFor();
    assert.deepEqual(erros, []);
    await contexto.close();
    for (const width of [390, 320]) {
      const c = await pagina(idioma, { ...CELULAR, viewport: { width, height: 844 } });
      await abrir(c.p, COMO_FUNCIONA, "main table");
      assert.ok((await c.p.evaluate(() => document.documentElement.scrollWidth)) <= width, `a página passa da largura em ${width} px`);
      await c.contexto.close();
    }
  });

  test(`no computador, o topo numa linha só em todas as páginas, com os seis itens do menu (${idioma})`, async () => {
    // o item da página em que se está fica em negrito, mais largo: por isso, cada página do menu; e, abaixo de 1121 px,
    // as duas linhas do tablet
    for (const [width, altura] of [[1041, 112], [1120, 112], [1121, 64], [1280, 64]]) {
      const { p, contexto } = await pagina(idioma, { viewport: { width, height: 900 } });
      for (const [caminho, esperar] of [["/", ".linha-companhia"], [COMO_FUNCIONA, "table"], [METODO, ".destinos"], [TESTADO, "table"], [ESTADO, "table"]]) {
        await abrir(p, caminho, esperar);
        const topo = await p.locator("header.topo").boundingBox();
        assert.ok(topo.height <= altura, `${caminho}: topo com ${topo.height} px em ${width} px`);
        assert.ok((await p.evaluate(() => document.documentElement.scrollWidth)) <= width, `${caminho} passa da largura em ${width} px`);
      }
      await contexto.close();
    }
  });

  test(`a regra das financeiras acima do corte nunca aparece como "Em alerta": selo "Exploratório" e "Descrição" (${idioma})`, async () => {
    // Nenhuma financeira da demonstração publicada está acima do corte; a tela recebe uma investigação feita para o
    // teste (a do exemplo, com o grupo e o achado trocados), servida no lugar do arquivo da demonstração.
    const { p, contexto, erros } = await pagina(idioma, CELULAR);
    const inv = JSON.parse(readFileSync(join(RAIZ, "docs", "exemplos", `americanas_2021_em_2024-12-31_${idioma}.json`), "utf-8"));
    const base = inv.achados.possivel_manipulacao.find((a) => a.sinal === "mscore");
    inv.empresa.grupo = "financeira";
    inv.achados.possivel_manipulacao = [
      {
        ...base,
        id: "teste-financeira",
        sinal: "peso_nao_recorrente",
        rotulo: pt ? "Peso não recorrente (financeiras)" : "Non-recurring weight (financial companies)",
        valor: { valor: 4.2, status: "ok", motivo: null, codigo: null },
        unidade: pt ? "índice" : "index",
        regra: pt
          ? "peso não recorrente no decil superior do ano entre as financeiras (≥ percentil 90 dos calculáveis na data: 3,460)"
          : "non-recurring weight in the top decile of the year among financial companies (≥ 90th percentile of those computable on the date: 3.460)",
        alerta_v1: true,
        componente_de: null,
      },
    ];
    await p.route(`**/investigacoes/20990/2021/2024-12-31/${idioma}.json`, (r) =>
      r.fulfill({ contentType: "application/json", body: JSON.stringify(inv) }),
    );
    await abrir(p, INV_2024, ".resumo-30");
    await abrirTudo(p);
    assert.equal(await p.locator(".selo-alerta").count(), 0, "a regra das financeiras apareceu como \"Em alerta\"");
    assert.ok((await p.locator(".selo-descricao").count()) >= 1);
    assert.ok((await p.locator(".selo-prova-exploratorio").count()) >= 1);
    assert.equal(await p.locator(".selo-prova-em_teste").count(), 0);
    assert.equal(await p.locator(".nota-do-selo").count(), 0, "a frase do selo do v1 numa financeira");
    assert.match(
      await texto(p.locator(".resumo-30 .resumo-30-frase")),
      pt ? /A regra das financeiras não gera alerta/ : /The financial companies' rule raises no alert/,
    );
    const main = await texto(p.locator("main"));
    assert.match(main, pt ? /acima do corte da regra exploratória/ : /above the exploratory rule's cut-off/);
    assert.doesNotMatch(main, pt ? /passou do limite/ : /crossed its limit/);
    // o selo, aberto (abrirTudo), mostra a frase aprovada, com o link para a página "Estado do Chiocca"
    const nota = p.locator(".resumo-30 .selo-prova-envolto [role=note]").first();
    assert.ok(await nota.locator('a[href$="/estado-do-chiocca"], a[href$="/estado-do-chiocca/"]').count());
    assert.match(
      await texto(nota),
      pt ? /^Exploratório: nenhum teste pré-registrado cobre esta regra\./ : /^Exploratory: no pre-registered test covers this rule\./,
    );
    assert.deepEqual(await violacoesSerias(p, "financeira"), []);
    assert.deepEqual(erros, []);
    await contexto.close();
  });

  test(`no tablet, o topo em no máximo duas linhas, com a navegação inteira (${idioma})`, async () => {
    for (const width of [768, 820, 1024]) {
      const { p, contexto } = await pagina(idioma, { viewport: { width, height: 1180 } });
      await abrir(p, "/", ".linha-companhia");
      const partes = await p
        .locator("header.topo .logo, header.topo .nav-principal a, header.topo .controles > *")
        .evaluateAll((ns) => ns.map((n) => n.getBoundingClientRect()).map((r) => Math.round((r.top + r.bottom) / 2)));
      assert.equal(partes.length, 1 + 6 + 2);
      const linhas = partes.sort((a, b) => a - b).filter((y, i, ys) => i === 0 || y - ys[i - 1] > 12).length;
      assert.ok(linhas <= 2, `topo em ${linhas} linhas em ${width} px`);
      const topo = await p.locator("header.topo").boundingBox();
      assert.ok(topo.height <= 112, `topo com ${topo.height} px em ${width} px`);
      assert.ok((await p.evaluate(() => document.documentElement.scrollWidth)) <= width, `a página passa da largura em ${width} px`);
      await contexto.close();
    }
  });

  test(`o provável erro de escala da companhia: o aviso no topo e na seção das mudanças, só quando todas as contas mudam mil vezes (${idioma})`, async () => {
    // a investigação do exemplo, com as contas destacadas trocadas: todas mil vezes; depois, uma delas fora da regra
    const { p, contexto, erros } = await pagina(idioma);
    const inv = JSON.parse(readFileSync(join(RAIZ, "docs", "exemplos", `americanas_2021_em_2024-12-31_${idioma}.json`), "utf-8"));
    const mil = inv.mudancas.comparativo_destacadas.map((x) => ({ ...x, valor_comparativo: x.valor * 1000, diferenca: x.valor * 999 }));
    const aviso = pt
      ? "Provável erro de escala da companhia: os valores mudam exatamente mil vezes entre as duas demonstrações."
      : "Probable scale error by the company: the values change exactly a thousand times between the two sets of statements.";
    let destacadas = mil;
    await p.route(`**/investigacoes/20990/2021/2024-12-31/${idioma}.json`, (r) =>
      r.fulfill({ contentType: "application/json", body: JSON.stringify({ ...inv, mudancas: { ...inv.mudancas, comparativo_destacadas: destacadas } }) }),
    );
    await abrir(p, INV_2024, "#mudancas");
    assert.ok((await texto(p.locator(".aviso-topo"))).includes(aviso));
    assert.equal(await texto(p.locator("#mudancas .aviso-escala")), aviso);
    destacadas = [...mil.slice(1), inv.mudancas.comparativo_destacadas[0]];
    await abrir(p, INV_2024, "#mudancas");
    assert.ok(!(await texto(p.locator("main"))).includes(aviso));
    assert.deepEqual(erros, []);
    await contexto.close();
  });

  test(`um sinal só com limite: "o único sinal", nunca "nenhum dos 1 sinais" (${idioma})`, async () => {
    const { p, contexto } = await pagina(idioma);
    const inv = JSON.parse(readFileSync(join(RAIZ, "docs", "exemplos", `americanas_2021_em_2024-12-31_${idioma}.json`), "utf-8"));
    let sinal = "dpo"; // dentro do limite; o M-score passou
    await p.route(`**/investigacoes/20990/2021/2024-12-31/${idioma}.json`, (r) => {
      const so = inv.achados.possivel_manipulacao.filter((a) => a.componente_de || !a.regra || a.sinal === sinal);
      return r.fulfill({ contentType: "application/json", body: JSON.stringify({ ...inv, achados: { ...inv.achados, possivel_manipulacao: so } }) });
    });
    await abrir(p, INV_2024, ".resumo-30");
    assert.match(
      await texto(p.locator(".resumo-30 .resumo-30-frase")),
      pt ? /O único sinal com limite escrito antes não passou do limite\./ : /The only signal with a limit written beforehand did not cross its limit\./,
    );
    sinal = "mscore";
    await abrir(p, INV_2024, ".resumo-30");
    assert.match(
      await texto(p.locator(".resumo-30 .resumo-30-frase")),
      pt ? /O único sinal com limite escrito antes passou do limite\./ : /The only signal with a limit written beforehand crossed its limit\./,
    );
    await contexto.close();
  });

  test(`Método: o resultado honesto primeiro e seis destinos; "Como o motor foi testado" sem caminho na primeira linha (${idioma})`, async () => {
    const { p, contexto } = await pagina(idioma);
    await abrir(p, METODO, ".destinos");
    assert.equal(await texto(p.locator("main h1")), pt ? "Método" : "Method");
    assert.equal(await texto(p.locator('nav.nav-principal a[aria-current="page"]')), pt ? "Método" : "Method");
    assert.equal(
      await texto(p.locator("#resultado .resultado-principal")),
      pt
        ? "O motor acertou 7 dos 13 casos que dava para acertar; a regra simples, só pelo endividamento, acertou 6."
        : "The engine caught 7 of the 13 cases it could catch; the simple rule, based on debt alone, caught 6.",
    );
    assert.match(await texto(p.locator("#resultado")), pt ? /o resultado não superou o acaso/ : /the result did not beat chance/);
    const destinos = await p.locator(".destinos a").evaluateAll((as) => as.map((a) => a.getAttribute("href")));
    assert.equal(destinos.length, 6);
    assert.match(destinos[0], /como-o-motor-foi-testado/);
    for (const alvo of destinos.slice(1)) assert.ok(existsSync(join(RAIZ, alvo.slice(REPOSITORIO.length))), `link quebrado: ${alvo}`);
    assert.ok(destinos.includes(REPOSITORIO + (pt ? "docs/como-reproduzir.md" : "docs/en/how-to-reproduce.md")));
    await abrir(p, TESTADO, "table");
    assert.doesNotMatch(await texto(p.locator("main p.rotulo").first()), /\.json|docs\//);
    await contexto.close();
  });

  test(`investigação no celular: o resumo em 30 segundos começa na primeira tela (${idioma})`, async () => {
    const { p, contexto } = await pagina(idioma, CELULAR);
    await abrir(p, INV_2024, ".resumo-30");
    const frase = await p.locator(".resumo-30 .resumo-30-frase").boundingBox();
    assert.ok(frase.y + frase.height <= 844, `a frase do resumo fora da primeira tela: ${frase.y + frase.height}`);
    const largura = await p.evaluate(() => document.documentElement.scrollWidth);
    assert.ok(largura <= 390, `a página passa da largura da tela: ${largura}`);
    await contexto.close();
  });

  test(`menu do celular e o layout no celular (${idioma})`, async () => {
    const { p, contexto } = await pagina(idioma, CELULAR);
    await abrir(p, INV_2024, ".cartao-mscore");
    assert.equal(await p.locator("nav.nav-principal").isVisible(), false);
    const botao = p.locator("button.menu-btn");
    await botao.click();
    const menu = p.locator("#menu-celular");
    assert.equal(await menu.getAttribute("role"), "dialog");
    assert.match(await menu.evaluate((n) => getComputedStyle(n).backgroundColor), /^rgb\(/, "fundo sólido");
    const caixa = await menu.boundingBox();
    assert.ok(caixa.x <= 0 && caixa.y <= 0 && caixa.width >= 390 && caixa.height >= 844, JSON.stringify(caixa));
    const itens = (await menu.locator(".menu-celular-itens a").allInnerTexts()).map((x) => x.replace(" ↗", "").trim());
    assert.deepEqual(
      itens,
      pt
        ? ["Buscar", "Como funciona", "Método", "Como o motor foi testado", "Estado do Chiocca", "Ficha do motor"]
        : ["Search", "How it works", "Method", "How the engine was tested", "State of Chiocca", "Engine card"],
    );
    assert.match(await texto(menu.locator(".aviso-menu")), pt ? /Não é acusação/ : /Not an accusation/);
    // idioma e tema como seletores lado a lado, com aria-pressed
    const portugues = menu.getByRole("button", { name: "Português" });
    const english = menu.getByRole("button", { name: "English" });
    assert.equal(await portugues.getAttribute("aria-pressed"), String(pt));
    await (pt ? english : portugues).click();
    assert.equal(await (pt ? english : portugues).getAttribute("aria-pressed"), "true");
    await (pt ? portugues : english).click(); // volta à língua do teste
    const escuro = menu.getByRole("button", { name: pt ? "Escuro" : "Dark", exact: true });
    await escuro.click();
    assert.equal(await escuro.getAttribute("aria-pressed"), "true");
    assert.equal(await p.evaluate(() => document.documentElement.dataset.theme), "dark");
    await menu.getByRole("button", { name: pt ? "Claro" : "Light", exact: true }).click();
    // tocar fora dos itens fecha; Esc fecha; navegar fecha
    await p.mouse.click(195, 620);
    assert.equal(await menu.count(), 0);
    await botao.click();
    await p.keyboard.press("Escape");
    assert.equal(await p.locator("#menu-celular").count(), 0);
    await botao.click();
    await p.locator("#menu-celular .menu-celular-itens a").nth(3).click();
    await p.waitForURL(/como-o-motor-foi-testado/);
    assert.equal(await p.locator("#menu-celular").count(), 0);
    assert.equal(await p.evaluate(() => document.documentElement.classList.contains("menu-aberto")), false);
    // datas em fila com rolagem, resumo com manipulação na largura toda, cartões fechados e índice em fila
    await abrir(p, INV_2024, ".cartao-mscore");
    assert.equal(await p.locator("nav.datas").evaluate((n) => getComputedStyle(n).overflowX), "auto");
    const manip = await p.locator(".resumo-manip").boundingBox();
    const risco = await p.locator(".resumo-risco").boundingBox();
    const qualidade = await p.locator(".resumo-qualidade").boundingBox();
    const caso = await p.locator(".cartao-caso").boundingBox();
    assert.ok(manip.width > 300 && Math.abs(risco.y - qualidade.y) < 2 && risco.x < qualidade.x, "risco e qualidade lado a lado");
    assert.ok(caso.y > risco.y && caso.width > 300, "o caso embaixo, na largura toda");
    assert.equal(await p.locator(".cartao-mscore details.detalhes").evaluate((d) => d.open), false);
    assert.equal(await p.locator("nav.indice ul").evaluate((n) => getComputedStyle(n).flexDirection), "row");
    // aviso no celular: a linha curta fixa, numa linha só, com "Saiba mais" levando ao texto completo no rodapé
    assert.equal(await p.locator(".aviso .aviso-longo").isVisible(), false);
    assert.equal(
      await texto(p.locator(".aviso .aviso-curto")),
      pt ? "Sinal estatístico. Não é acusação nem recomendação. Saiba mais" : "Statistical signal. Not an accusation or advice. Learn more",
    );
    const fixo = await p.locator(".aviso").boundingBox();
    assert.ok(fixo.height < 32, `aviso do celular em mais de uma linha: ${fixo.height}`);
    // "Saiba mais" inteiro na tela, em qualquer fonte (se a frase não couber, o fim dela vira "…")
    const saiba = await p.locator(".aviso .aviso-curto a").boundingBox();
    assert.ok(saiba.x + saiba.width <= 390 && saiba.y >= fixo.y && saiba.y + saiba.height <= fixo.y + fixo.height, JSON.stringify(saiba));
    assert.equal(await p.evaluate(() => document.documentElement.scrollWidth), 390, "sem rolagem horizontal");
    // nem no celular estreito (320 px): o aviso continua numa linha e nada passa da largura da tela
    await p.setViewportSize({ width: 320, height: 640 });
    assert.equal(await p.evaluate(() => document.documentElement.scrollWidth), 320, "rolagem horizontal em 320 px");
    assert.ok((await p.locator(".aviso").boundingBox()).height < 32, "aviso em mais de uma linha em 320 px");
    await p.setViewportSize({ width: 390, height: 844 });
    // nenhum título fica debaixo do aviso fixo: cada âncora do índice
    const ancoras = await p.locator("nav.indice a").evaluateAll((as) => as.map((a) => a.getAttribute("href")));
    assert.ok(ancoras.length >= 8);
    for (const a of ancoras) {
      await p.locator(`nav.indice a[href="${a}"]`).click();
      await p.waitForFunction((x) => Math.abs(document.querySelector(x).getBoundingClientRect().top) < 300, a);
      await p.waitForTimeout(150);
      const titulo = await p.locator(`${a} h2`).first().boundingBox();
      const aviso = await p.locator(".aviso").boundingBox();
      assert.ok(titulo.y >= aviso.y + aviso.height, `${a}: título escondido (${titulo.y} < ${aviso.y + aviso.height})`);
      await p.evaluate(() => window.scrollTo(0, 0));
    }
    await p.locator(".aviso .aviso-curto a").click();
    await p.waitForURL(/#aviso-completo$/);
    const completo = await p.locator("#aviso-completo").boundingBox();
    const aviso = await p.locator(".aviso").boundingBox();
    assert.ok(completo.y >= aviso.y + aviso.height && completo.y < 844, "o texto completo aparece, sem ficar debaixo do aviso");
    assert.match(await texto(p.locator("#aviso-completo")), pt ? /Não é acusação, não é recomendação de investimento\./ : /Not an accusation, not investment advice\./);
    await contexto.close();
  });

  for (const tema of ["light", "dark"]) {
    test(`identidade visual: faixa preta, marca oval, fontes, ícone desenhado, toque de 44 px e "ver como tabela" (${idioma}, ${tema})`, async () => {
      // mudança 10 da proposta de UX (decisão de Roberto de 07/12/2026)
      const { p, contexto, erros } = await pagina(idioma, COMPUTADOR, tema);
      await abrir(p, INV_2024, ".cartao-mscore");
      const faixa = await p.locator("header.topo").evaluate((n) => [getComputedStyle(n).backgroundColor, getComputedStyle(n).color]);
      assert.deepEqual(faixa, ["rgb(10, 10, 10)", "rgb(255, 255, 255)"], "a faixa superior é preta, com o texto branco, nos dois temas");
      const ovo = p.locator("header.topo .logo .ovo");
      assert.equal(await ovo.count(), 1, "a marca oval ao lado do nome");
      assert.equal(await ovo.getAttribute("aria-hidden"), "true");
      assert.equal(await texto(p.locator("header.topo .logo")), "Chiocca");
      assert.match(await p.locator("h1").first().evaluate((n) => getComputedStyle(n).fontFamily), /^"Chiocca Serif", "Source Serif 4"/);
      // as fontes embutidas (web/fontes/) carregam do próprio site, pela política font-src 'self', sem erro
      const fontes = await p.evaluate(async () => {
        await document.fonts.ready;
        return [...document.fonts].map((f) => `${f.family.replace(/"/g, "")} ${f.weight} ${f.status}`);
      });
      for (const f of ["Inter 400", "Chiocca Serif 600", "Chiocca Serif 700"]) assert.ok(fontes.includes(`${f} loaded`), `${f} não carregou: ${fontes}`);
      assert.deepEqual(fontes.filter((f) => f.endsWith(" error")), [], "fonte com erro de carga");
      const [familia, algarismos] = await p.evaluate(() => [getComputedStyle(document.body).fontFamily, getComputedStyle(document.body).fontVariantNumeric]);
      assert.match(familia, /^Inter/);
      assert.equal(algarismos, "tabular-nums");
      const botaoTema = p.locator(".topo button.botao-icone");
      assert.equal(await botaoTema.locator("svg").count(), 1, "o ícone do tema é um desenho, não um caractere");
      assert.equal((await botaoTema.innerText()).trim(), "");
      // todo botão visível tem área de toque de pelo menos 44 px
      await abrirTudo(p);
      const pequenos = await p.evaluate(() =>
        [...document.querySelectorAll("button, .botao, summary")]
          .map((n) => [n, n.getBoundingClientRect()])
          .filter(([, r]) => r.width > 0 && r.height > 0 && (r.width < 44 || r.height < 44))
          .map(([n, r]) => `${n.tagName.toLowerCase()}.${[...n.classList].join(".")} ${Math.round(r.width)}×${Math.round(r.height)}`),
      );
      assert.deepEqual(pequenos, [], "área de toque menor que 44 px");
      const verTabela = pt ? "Ver como tabela" : "See as table";
      const verGrafico = pt ? "Ver como gráfico" : "See as chart";
      // a régua do resumo em 30 segundos vira uma tabela com cabeçalhos, e volta
      const regua = p.locator(".resumo-30 .grafico-ou-tabela");
      await regua.getByRole("button", { name: verTabela }).click();
      assert.equal(await regua.locator(".reguas").count(), 0);
      assert.deepEqual(await regua.locator("thead th").allInnerTexts(), pt ? ["Sinal", "Valor", "Limite", "Situação"] : ["Signal", "Value", "Limit", "Status"]);
      const linhas = await regua.locator("tbody tr").count();
      assert.ok(linhas > 0 && (await regua.locator('tbody th[scope="row"]').count()) === linhas);
      await regua.getByRole("button", { name: verGrafico }).click();
      assert.equal(await regua.locator(".reguas").count(), 1);
      // o histograma do setor: as mesmas faixas do desenho, mais as de fora, e a soma igual ao total escrito embaixo
      // o desenho some ao virar tabela: o gráfico é achado pela posição, que não muda
      const graficos = p.locator(".grafico-ou-tabela");
      const posicao = (seletor) => graficos.evaluateAll((ns, sel) => ns.findIndex((n) => n.querySelector(sel)), seletor);
      const hist = graficos.nth(await posicao("rect.barra"));
      const barras = await hist.locator("rect.barra").count();
      const total = Number((await hist.locator("xpath=following-sibling::p[1]").innerText()).match(/\d[\d.,]*/)[0].replace(/\D/g, ""));
      await hist.getByRole("button", { name: verTabela }).click();
      assert.deepEqual(await hist.locator("thead th").allInnerTexts(), pt ? ["Faixa", "Empresas"] : ["Range", "Companies"]);
      const faixas = await hist.locator("tbody th").allInnerTexts();
      assert.equal(faixas.length, barras + 2);
      assert.match(faixas[0], pt ? /^abaixo de / : /^below /);
      assert.match(faixas.at(-1), pt ? /^acima de / : /^above /);
      const contagens = (await hist.locator("tbody td").allInnerTexts()).map((x) => Number(x.replace(/\D/g, "")));
      assert.equal(contagens.reduce((a, b) => a + b, 0), total);
      // a linha do tempo da própria empresa
      const linha = graficos.nth(await posicao("polyline.linha"));
      await linha.getByRole("button", { name: verTabela }).click();
      assert.equal(await linha.locator("thead th").first().innerText(), pt ? "Exercício" : "Fiscal year");
      assert.ok((await linha.locator("tbody tr").count()) >= 2);
      assert.deepEqual(erros, []);
      await contexto.close();
    });
  }

  test(`página não encontrada (404): título, frase, dois caminhos de volta e a faixa preta (${idioma})`, async () => {
    const { p, contexto, erros } = await pagina(idioma);
    const resposta = await p.goto(servidor.url + "/nao-existe/");
    assert.equal(resposta.status(), 404);
    await p.locator(".nao-encontrada").waitFor();
    await p.waitForFunction((l) => document.documentElement.lang === l, pt ? "pt-BR" : "en");
    assert.equal(await texto(p.locator(".nao-encontrada h1")), pt ? "Página não encontrada" : "Page not found");
    const destinos = await p.locator(".nao-encontrada a.botao").evaluateAll((as) => as.map((a) => [a.textContent.trim(), new URL(a.href).pathname]));
    // com o prefixo do GitHub Pages, quando o site é montado com ele (como no CI)
    const base = new URL(servidor.url).pathname.replace(/\/$/, "");
    const [busca, metodo] = [`${base}/`, `${base}/metodo/`];
    assert.deepEqual(destinos, pt ? [["Voltar à busca", busca], ["Ver o método", metodo]] : [["Back to search", busca], ["See the method", metodo]]);
    assert.equal(await p.locator("header.topo .logo .ovo").count(), 1);
    assert.deepEqual(await violacoesSerias(p, "404"), []);
    assert.deepEqual(erros, []);
    await contexto.close();
  });

  for (const tema of ["light", "dark"]) {
    test(`acessibilidade: axe sem violação séria ou crítica (${idioma}, ${tema})`, async () => {
      const telas = [
        ["/", ".linha-companhia", COMPUTADOR],
        [EMPRESA, "nav.datas", COMPUTADOR],
        [INV_2024, ".cartao-mscore", COMPUTADOR],
        [INV_2022, ".cartao-mscore", COMPUTADOR],
        [INV_LEITURA, "#trechos", COMPUTADOR],
        [TESTADO, "table", COMPUTADOR],
        [AUTOPSIA, "table", COMPUTADOR],
        [COMO_FUNCIONA, "table", COMPUTADOR],
        [METODO, ".destinos", COMPUTADOR],
        [AUTOPSIA, "table", CELULAR],
        [COMO_FUNCIONA, "table", CELULAR],
        ["/", ".linha-companhia", CELULAR],
        [INV_2024, ".cartao-mscore", CELULAR],
        // o mapa do dinheiro desenhado e o link da empresa (a companhia fictícia 100, só em PT)
        ...(pt
          ? [
              [INV_FIXTURE, "#mapa .mapa", COMPUTADOR],
              ["/empresa/?cd=100&data=2022-04-30", "a.link-mapa", COMPUTADOR],
              [INV_FIXTURE, "#mapa .mapa", CELULAR],
            ]
          : []),
      ];
      const problemas = [];
      for (const [caminho, esperar, aparelho] of telas) {
        const { p, contexto } = await pagina(idioma, aparelho, tema);
        const onde = `${caminho} ${aparelho === CELULAR ? "celular" : "computador"}`;
        await abrir(p, caminho, esperar);
        problemas.push(...(await violacoesSerias(p, `${onde} fechado`)));
        await abrirTudo(p);
        problemas.push(...(await violacoesSerias(p, `${onde} aberto`)));
        if (aparelho === CELULAR) {
          await p.evaluate(() => window.scrollTo(0, 0));
          await p.locator("button.menu-btn").click();
          await p.locator("#menu-celular").waitFor();
          problemas.push(...(await violacoesSerias(p, "menu do celular")));
        }
        await contexto.close();
      }
      assert.deepEqual(problemas, []);
    });
  }
}
