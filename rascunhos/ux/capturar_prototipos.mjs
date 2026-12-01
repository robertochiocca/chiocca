// Capturas dos protótipos de UX (rascunho, docs/ux-proposta.md), no celular e no computador, só a primeira tela, em 2x.
// Uso, da raiz do repositório: node rascunhos/ux/capturar_prototipos.mjs
import { mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { chromium } from "../../web/node_modules/playwright/index.mjs";

const aqui = dirname(fileURLToPath(import.meta.url));
const destino = join(aqui, "prototipos", "capturas");
mkdirSync(destino, { recursive: true });
const APARELHOS = {
  celular: { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true },
  computador: { viewport: { width: 1280, height: 800 }, deviceScaleFactor: 2 },
};
const navegador = await chromium.launch();
for (const [aparelho, opcoes] of Object.entries(APARELHOS)) {
  const p = await (await navegador.newContext(opcoes)).newPage();
  for (const pagina of ["inicio", "investigacao", "pesquisadores"]) {
    await p.goto(pathToFileURL(join(aqui, "prototipos", `${pagina}.html`)).href);
    await p.screenshot({ path: join(destino, `${pagina}_${aparelho}.png`) });
  }
}
await navegador.close();
console.log(`capturas em ${destino}`);
