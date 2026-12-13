// Varredura da demonstração estática real, para rodar antes de publicar (npm run varrer:demo): abre no navegador,
// nas duas línguas, a página de cada companhia e cada investigação gerada, no site exportado (out/, com os dados de
// public/demo/ gerados por python -m chiocca.v2.demonstracao_estatica), e confere que a tela abre sem erro, sem
// código interno no texto, sem hífen no lugar do sinal de menos e com o PDF no lugar; na lista e na página da
// companhia, o período afetado (um ano só sem intervalo) e a etiqueta de caso anterior ao início da base (2010). Serve o site debaixo do mesmo
// prefixo do build (o do GitHub Pages, se for o caso). Não roda no CI: os dados ficam fora do git.
// O mapa do dinheiro (mudança 5, aprovado para o site oficial em 09/12/2026; JSON em public/mapa/ gerado por
// python -m chiocca.v2.mapa_do_dinheiro site): em cada investigação, a seção do mapa, desenhada quando o JSON tem o
// exercício, com o nome da época do FCA, e nenhum "fraude"; na página da companhia, o link "Mapa do dinheiro" só nos
// exercícios com mapa; e nenhuma página com noindex (que é só da prévia).
import { existsSync, readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { chromium } from "playwright";
import { PRIMEIRO_EXERCICIO } from "../../lib/limites.mjs";
import { codigosInternos, hifensComoSinal, pontosDuplos, textoDaTela } from "./comum.mjs";
import { prefixoDoBuild, servir } from "./servidor.mjs";

const out = join(dirname(fileURLToPath(import.meta.url)), "..", "..", "out");
if (!existsSync(join(out, "demo", "manifesto.json"))) {
  console.error("sem demonstração no site exportado: gere com python -m chiocca.v2.demonstracao_estatica e rode npm run build:estatico");
  process.exit(2);
}
if (!existsSync(join(out, "mapa", "manifesto.json"))) {
  console.error("sem o mapa do dinheiro no site exportado: gere com python -m chiocca.v2.mapa_do_dinheiro site e rode npm run build:estatico");
  process.exit(2);
}
const indice = JSON.parse(readFileSync(join(out, "demo", "indice.json"), "utf-8"));
const mapaDe = (cd) => JSON.parse(readFileSync(join(out, "mapa", `${cd}.json`), "utf-8"));
const SEM_NOME_DA_EPOCA = { pt: "nome do FCA não disponível na data", en: "FCA name not available on the date" };
// o prefixo do build (NEXT_PUBLIC_BASE_PATH), lido do próprio site exportado: "/chiocca" no GitHub Pages
const prefixo = prefixoDoBuild(out);
const { url, fechar } = await servir(out, prefixo);
const navegador = await chromium.launch();
const problemas = {};
const anota = (chave, x) => (problemas[chave] ??= []).push(x);
let investigacoes = 0;
let comAviso = 0;
let mapasDesenhados = 0;
let linksDoMapa = 0;
const noindex = async (p) => /noindex/i.test((await p.evaluate(() => document.querySelector('meta[name="robots"]')?.getAttribute("content"))) ?? "");
// casos que terminam antes do primeiro exercício da base: a lista e a página da companhia levam a etiqueta
const anteriores = (e) => e.casos.filter((c) => c.periodo_afetado && c.periodo_afetado[1] < PRIMEIRO_EXERCICIO).length;
const intervaloDeUmAno = /\b(\d{4})–\1\b/;
// página inicial: as companhias em ordem alfabética, as dez primeiras e o botão para ver todas; busca no plural
{
  const contexto = await navegador.newContext();
  await contexto.addInitScript(() => localStorage.setItem("chiocca-idioma", "pt"));
  const p = await contexto.newPage();
  await p.goto(`${url}/`);
  await p.locator(".linha-companhia").first().waitFor();
  const n = indice.empresas.length;
  if ((await p.locator(".linha-companhia").count()) !== Math.min(10, n)) anota("página inicial", "não mostra as dez primeiras");
  const botao = p.locator("button", { hasText: `Ver as ${n} companhias` });
  if (n > 10) {
    if (!(await botao.count())) anota("página inicial", `sem o botão "Ver as ${n} companhias"`);
    else {
      await botao.click();
      if ((await p.locator(".linha-companhia").count()) !== n) anota("página inicial", "o botão não mostra todas");
    }
  }
  const nomes = await p.locator(".linha-companhia > a").allInnerTexts();
  if (nomes.join("|") !== indice.empresas.map((e) => e.nome_do_caso ?? e.denominacao).join("|")) anota("página inicial", "fora da ordem do índice");
  const etiquetas = await p.locator(".linha-companhia").evaluateAll((ls) => ls.map((l) => l.querySelectorAll(".etiqueta-info").length));
  indice.empresas.forEach((e, k) => {
    if (etiquetas[k] !== anteriores(e)) anota("página inicial", `${e.cd_cvm}: ${etiquetas[k]} etiqueta(s) de caso anterior a 2010, esperado ${anteriores(e)}`);
  });
  const lista = await p.locator("#lista-companhias").innerText();
  if (intervaloDeUmAno.test(lista)) anota("página inicial", `período de um ano como intervalo: ${intervaloDeUmAno.exec(lista)[0]}`);
  await p.locator("form[role=search] input").fill("s.a");
  await p.locator("form[role=search] button[type=submit]").click();
  const rotulo = await p.locator(".resultados .rotulo").innerText();
  if (!/^\d+ empresas encontradas/.test(rotulo)) anota("busca", `concordância: ${rotulo}`);
  await contexto.close();
}

for (const idioma of ["pt", "en"]) {
  const contexto = await navegador.newContext();
  await contexto.addInitScript((i) => localStorage.setItem("chiocca-idioma", i), idioma);
  const p = await contexto.newPage();
  p.on("pageerror", (e) => anota(`erro de página (${idioma})`, String(e)));
  for (const e of indice.empresas) {
    const mapas = mapaDe(e.cd_cvm);
    await p.goto(`${url}/empresa/?cd=${e.cd_cvm}`);
    await p.locator("nav.datas, .erro").first().waitFor();
    if (await p.locator(".erro").count()) anota(`empresa ${e.cd_cvm} ${idioma}`, await p.locator(".erro").innerText());
    else {
      if (await noindex(p)) anota(`empresa ${e.cd_cvm} ${idioma}`, "noindex fora da prévia");
      // o link do mapa só nos exercícios da data inicial com mapa (o JSON é carregado depois da lista)
      const esperados = e.datas[e.data_inicial].filter((ex) => String(ex) in mapas.exercicios).map(String).sort();
      if (esperados.length) await p.locator("a.link-mapa").first().waitFor({ timeout: 30000 });
      const links = await p.locator("a.link-mapa").evaluateAll((as) => as.map((a) => a.getAttribute("href")));
      const exs = links.map((h) => /[?&]ex=(\d{4})/.exec(h)?.[1]).sort();
      if (exs.join() !== esperados.join()) anota(`empresa ${e.cd_cvm} ${idioma}`, `links do mapa ${exs.join()} em vez de ${esperados.join()}`);
      for (const h of links) if (!h.endsWith("#mapa")) anota(`empresa ${e.cd_cvm} ${idioma}`, `link do mapa sem #mapa: ${h}`);
      linksDoMapa += links.length;
      const n = await p.locator(".cartao-caso .etiqueta-info").count();
      if (n !== anteriores(e)) anota(`empresa ${e.cd_cvm} ${idioma}`, `${n} etiqueta(s) de caso anterior a 2010, esperado ${anteriores(e)}`);
      const caso = await p.locator(".cartao-caso").innerText();
      if (intervaloDeUmAno.test(caso)) anota(`empresa ${e.cd_cvm} ${idioma}`, `período de um ano como intervalo: ${intervaloDeUmAno.exec(caso)[0]}`);
    }
    for (const [data, exercicios] of Object.entries(e.datas)) {
      for (const ex of exercicios) {
        investigacoes++;
        const chave = `${e.cd_cvm} ${ex} ${data} ${idioma}`;
        await p.goto(`${url}/investigacao/?cd=${e.cd_cvm}&ex=${ex}&data=${data}`);
        await p.locator("#mudancas, .erro").first().waitFor({ timeout: 30000 });
        if (await p.locator(".erro").count()) {
          anota(chave, `erro: ${await p.locator(".erro").innerText()}`);
          continue;
        }
        comAviso += await p.locator(".aviso-topo").count();
        // o mapa do dinheiro: desenhado quando o JSON tem o exercício, com o nome da época do FCA; senão, a frase
        const m = mapas.exercicios[String(ex)];
        const secao = p.locator("#mapa");
        if (!(await secao.count())) anota(chave, "sem a seção do mapa do dinheiro");
        else if (m) {
          await secao.locator(".mapa").waitFor({ timeout: 30000 });
          const nome = m.nome_da_epoca ?? SEM_NOME_DA_EPOCA[idioma];
          if (!(await secao.innerText()).includes(nome)) anota(chave, "o mapa sem o nome da época do FCA");
          mapasDesenhados++;
        } else {
          await secao.getByText(idioma === "pt" ? "Sem mapa para este exercício" : "No map for this fiscal year").waitFor({ timeout: 30000 });
        }
        if (await secao.count() && /fraud/i.test(await secao.innerText())) anota(chave, "fraude no mapa");
        if (await noindex(p)) anota(chave, "noindex fora da prévia");
        const texto = await textoDaTela(p);
        for (const c of codigosInternos(texto)) anota(chave, c);
        for (const h of hifensComoSinal(texto)) anota(chave, `hífen como sinal de menos: ${h}`);
        for (const h of pontosDuplos(texto)) anota(chave, `ponto duplo: ${h}`);
        const pdf = await p.request.get(`${url}/demo/investigacoes/${e.cd_cvm}/${ex}/${data}/${idioma}.pdf`);
        if (pdf.status() !== 200) anota(chave, `PDF: HTTP ${pdf.status()}`);
      }
    }
  }
  await contexto.close();
}
await navegador.close();
await fechar();
const resumo = {
  prefixo,
  empresas: indice.empresas.length,
  investigacoes_abertas: investigacoes,
  com_aviso_de_diferenca: comAviso,
  mapas_desenhados: mapasDesenhados,
  links_do_mapa_nas_empresas: linksDoMapa,
  com_caso_anterior_a_2010: indice.empresas.filter(anteriores).map((e) => `${e.cd_cvm} ${e.nome_do_caso ?? e.denominacao}`),
};
console.log(JSON.stringify({ ...resumo, problemas }, null, 1));
process.exit(Object.keys(problemas).length ? 1 : 0);
