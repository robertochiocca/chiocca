// Capturas do site atual para o diagnóstico da proposta de UX (docs/ux-proposta.md, pedido de Roberto de 30/11/2026).
// Rascunho, fora do gh-pages: serve o site exportado (web/out, o mesmo publicado, com a demonstração real) debaixo de
// /chiocca e fotografa as páginas no celular, no tablet e no computador, em PT, tema claro, só a primeira tela (o que a
// pessoa vê ao chegar), em resolução 2x. Uso, da raiz do repositório, depois de construir o site como no gh-pages:
//   node rascunhos/ux/capturar.mjs [pasta do site] [pasta de destino] [base do caminho]
import { mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { chromium } from "../../web/node_modules/playwright/index.mjs";
import { servir } from "../../web/tests/tela/servidor.mjs";

const aqui = dirname(fileURLToPath(import.meta.url));
const site = process.argv[2] ?? join(aqui, "..", "..", "web", "out");
const destino = process.argv[3] ?? join(aqui, "atual");
const base = process.argv[4] ?? "/chiocca";
mkdirSync(destino, { recursive: true });

const PAGINAS = [
  ["inicio", "/", "main"],
  ["empresa", "/empresa/?cd=20990", "main"],
  ["investigacao", "/investigacao/?cd=20990&ex=2021&data=2024-12-31", "#mudancas"],
  ["como-testado", "/como-o-motor-foi-testado/", "main h1"],
];
const APARELHOS = {
  celular: { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true },
  tablet: { viewport: { width: 820, height: 1180 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true },
  computador: { viewport: { width: 1280, height: 800 }, deviceScaleFactor: 2 },
};

const servidor = await servir(site, base);
const navegador = await chromium.launch();
for (const [aparelho, opcoes] of Object.entries(APARELHOS)) {
  const contexto = await navegador.newContext(opcoes);
  await contexto.addInitScript(() => {
    localStorage.setItem("chiocca-idioma", "pt");
    localStorage.setItem("chiocca-tema", "light");
  });
  const p = await contexto.newPage();
  for (const [pagina, caminho, esperar] of PAGINAS) {
    await p.goto(servidor.url + caminho);
    await p.locator(esperar).first().waitFor();
    await p.waitForTimeout(300);
    await p.screenshot({ path: join(destino, `${pagina}_${aparelho}.png`) });
  }
  await contexto.close();
}
await navegador.close();
await servidor.fechar();
console.log(`capturas em ${destino}`);
