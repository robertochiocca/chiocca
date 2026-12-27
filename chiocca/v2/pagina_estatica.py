"""A moldura das prévias estáticas: uma página por idioma, sem JavaScript, com as cores e as letras do site, tiradas do
CSS dele, fora dos buscadores e com a faixa "Prévia, não é o site oficial" fixa no pé.

O corpo vem de um texto simples (`chiocca.v2.texto_em_blocos`). As páginas aprovadas viram páginas do site, em `web/`: a
prévia só existe até lá. As duas primeiras, a autópsia da Americanas e "Como funciona", já são páginas do site.
"""

from __future__ import annotations

import html
import re
import shutil
from collections.abc import Mapping, Sequence
from pathlib import Path

from chiocca.base import RAIZ
from chiocca.v2 import texto_em_blocos
from chiocca.v2.investigacao import AVISO

CSS_DO_SITE = RAIZ / "web" / "app" / "globals.css"
FONTES = RAIZ / "web" / "fontes"
ARQUIVOS_DAS_FONTES = ("inter-400.woff2", "inter-600.woff2", "inter-700.woff2", "chiocca-serif-600.woff2",
                       "chiocca-serif-700.woff2", "OFL-Inter.txt", "OFL-SourceSerif4.txt")  # fmt: skip
GITHUB = "https://github.com/robertochiocca/chiocca"
ODBL = "https://opendatacommons.org/licenses/odbl/"


def _do_css_do_site(pasta_das_fontes: str) -> str:
    """As fontes e as cores do site, do CSS dele; o tema escuro segue a preferência do aparelho."""
    css = CSS_DO_SITE.read_text(encoding="utf-8")
    fontes = [f.replace("../fontes/", pasta_das_fontes) for f in re.findall(r"@font-face\{[^}]*\}", css)]
    claro, escuro = (re.search(p, css, re.S | re.M) for p in (r"^:root\{(.*?)^\}", r'^\[data-theme="dark"\]\{(.*?)^\}'))
    if len(fontes) != 5 or not claro or not escuro:
        raise ValueError("o CSS do site mudou: confira as fontes e as cores da página")
    cores = [":root{" + claro.group(1) + "}", "@media (prefers-color-scheme:dark){:root{" + escuro.group(1) + "}}"]
    return "\n".join([*fontes, *(re.sub(r"\s*\n\s*", "", re.sub(r"/\*.*?\*/", "", c, flags=re.S)) for c in cores)])


CSS = """
*{box-sizing:border-box;margin:0;padding:0}
html{-webkit-text-size-adjust:100%;color-scheme:light dark}
body{background:var(--card);color:var(--ink);font-family:var(--sans);font-variant-numeric:tabular-nums;line-height:1.6;
  -webkit-font-smoothing:antialiased;padding-bottom:64px}
.wrap{max-width:780px;margin:0 auto;padding:0 16px}
a{color:var(--ink);text-underline-offset:3px}
:focus-visible{outline:3px solid var(--foco);outline-offset:2px}
.topo{background:var(--faixa);color:var(--faixa-texto);border-bottom:1px solid var(--cinza-borda)}
.topo :focus-visible{outline-color:var(--faixa-texto)}
.topo .wrap{display:flex;align-items:center;justify-content:space-between;min-height:60px}
.topo a{color:var(--faixa-texto);text-decoration:none;display:inline-flex;align-items:center;justify-content:center;
  min-height:44px}
.logo{font-family:var(--serif);font-weight:700;font-size:1.08rem;gap:.45em}
.ovo{display:inline-block;width:.8em;height:1em;border-radius:50% 50% 46% 46%/60% 60% 40% 40%;background:currentColor}
.idiomas{display:flex;border:1px solid var(--faixa-texto);border-radius:var(--radius)}
.idiomas a{min-width:46px;font-weight:600}
.idiomas a[aria-current]{background:var(--faixa-texto);color:var(--faixa)}
.aviso{background:var(--paper);border-bottom:1px solid var(--line);font-size:.8rem;line-height:1.35;padding:6px 0}
h1,h2{font-family:var(--serif);font-weight:600;line-height:1.25}
h1{font-size:2rem;margin:36px 0 12px}
h2{font-size:1.35rem;margin:40px 0 12px;padding-top:16px;border-top:1px solid var(--line)}
p{margin:12px 0}
p>em:only-child{color:var(--ink-2);font-size:.92rem}
ul{padding-left:20px;margin:12px 0}
li{margin:8px 0}
.resumo{background:var(--paper);border-left:4px solid var(--ink);padding:14px 18px;margin:20px 0}
.resumo p,.resumo ul{margin:0}
table{border-collapse:collapse;width:100%;font-size:.92rem;margin:16px 0}
th,td{border-bottom:1px solid var(--line);padding:9px 10px 9px 0;text-align:left;vertical-align:top}
thead th{border-bottom:2px solid var(--ink);font-weight:600}
td em{color:var(--ink-2);font-size:.82rem;font-style:normal}
.num{text-align:right;white-space:nowrap;padding-right:0;padding-left:10px}
footer{border-top:1px solid var(--line);margin-top:48px;padding:18px 0;color:var(--ink-2);font-size:.88rem}
footer p{margin:6px 0}
.faixa-previa{position:fixed;left:0;right:0;bottom:0;background:var(--ink);color:var(--card);text-align:center;
  font-weight:600;font-size:.9rem;line-height:1.3;padding:8px 16px}
@media (max-width:640px){
  h1{font-size:1.55rem;margin-top:26px}
  h2{font-size:1.2rem}
  .fichas,.fichas tbody,.fichas tr,.fichas td{display:block}
  .fichas thead{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
  .fichas tr{border-bottom:1px solid var(--line);padding:10px 0}
  .fichas td{border:0;padding:2px 0}
  .fichas td:first-child{font-weight:600}
  .fichas td:nth-child(n+3)::before{content:attr(data-rotulo) " ";color:var(--ink-2)}
}
@media (max-width:380px){table{font-size:.8rem}.num{padding-left:6px}}
@media print{.faixa-previa{position:static}body{padding-bottom:0}}
"""
POLITICA = "default-src 'none'; style-src 'unsafe-inline'; font-src 'self'; base-uri 'none'; form-action 'none'"
MOLDURA: dict[str, dict[str, str]] = {
    "pt": {
        "codigo": "pt-BR",
        "idioma": "Idioma",
        "inicio": "Chiocca: o site oficial",
        "aviso": "Aviso",
        "previa": "Prévia, não é o site oficial: um texto à espera de aprovação.",
        "licenca": 'Dados abertos da CVM, sob a licença <a href="{odbl}">ODbL</a>. Achou um erro? '
        '<a href="{github}/issues">Abra uma Issue no GitHub</a>.',
    },
    "en": {
        "codigo": "en",
        "idioma": "Language",
        "inicio": "Chiocca: the official site",
        "aviso": "Notice",
        "previa": "Preview, not the official site: a text awaiting approval.",
        "licenca": 'CVM open data, under the <a href="{odbl}">ODbL</a> license. Found an error? '
        '<a href="{github}/issues">Open an issue on GitHub</a>.',
    },
}


def pagina(titulo: str, resumo: str, texto: str, lang: str, fonte: str = "") -> str:
    """A página inteira no idioma, a partir do texto simples. `fonte` é uma linha do rodapé, em texto simples, com o
    endereço de onde os números saem."""
    raiz = "" if lang == "pt" else "../"
    t = MOLDURA[lang]
    outros = "\n".join(
        f'<a href="{endereco}" lang="{MOLDURA[x]["codigo"]}" hreflang="{MOLDURA[x]["codigo"]}"{atual}>{x.upper()}</a>'
        for x, endereco, atual in (
            ("pt", raiz or "./", ' aria-current="page"' if lang == "pt" else ""),
            ("en", "./" if raiz else "en/", ' aria-current="page"' if lang == "en" else ""),
        )
    )
    rodape = "<p>" + t["licenca"].format(odbl=ODBL, github=GITHUB) + "</p>"
    if fonte:
        rodape += "\n" + texto_em_blocos.html(texto_em_blocos.blocos(fonte))
    return f"""<!DOCTYPE html>
<html lang="{t["codigo"]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<meta http-equiv="Content-Security-Policy" content="{POLITICA}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<title>{html.escape(titulo)} · Chiocca</title>
<meta name="description" content="{html.escape(resumo)}">
<style>
{_do_css_do_site(f"{raiz}fontes/")}
{CSS.strip()}
</style>
</head>
<body>
<header class="topo"><div class="wrap">
<a class="logo" href="{raiz}../" aria-label="{t["inicio"]}"><span class="ovo" aria-hidden="true"></span>Chiocca</a>
<nav class="idiomas" aria-label="{t["idioma"]}">
{outros}
</nav>
</div></header>
<div class="aviso" role="note"><div class="wrap"><strong>{t["aviso"]}:</strong> {html.escape(AVISO[lang])}</div></div>
<main class="wrap">
{texto_em_blocos.html(texto_em_blocos.blocos(texto))}
</main>
<footer><div class="wrap">
{rodape}
</div></footer>
<div class="faixa-previa" role="note">{t["previa"]}</div>
</body>
</html>
"""


def escreve(paginas: Mapping[str, str], pasta: Path) -> list[str]:
    """Escreve a prévia em `pasta` (o português na raiz, o inglês em `en/`) e devolve os arquivos, com o caminho a
    partir dela. A pasta só pode ter a prévia."""
    if sorted(paginas) != ["en", "pt"]:
        raise ValueError("a prévia tem uma página em português e uma em inglês")
    textos = {"index.html": paginas["pt"], "en/index.html": paginas["en"]}
    fontes = {f"fontes/{a}": FONTES / a for a in ARQUIVOS_DAS_FONTES}
    esperados: Sequence[str] = sorted([*textos, *fontes])
    a_mais = [p for p in pasta.rglob("*") if p.is_file() and p.relative_to(pasta).as_posix() not in esperados]
    if a_mais:
        raise SystemExit(f"{pasta} tem {len(a_mais)} arquivos que não são da prévia")
    for nome, conteudo in textos.items():
        (pasta / nome).parent.mkdir(parents=True, exist_ok=True)
        (pasta / nome).write_text(conteudo, encoding="utf-8")
    (pasta / "fontes").mkdir(exist_ok=True)
    for nome, origem in fontes.items():
        shutil.copyfile(origem, pasta / nome)
    return list(esperados)
