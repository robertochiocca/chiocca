# Origem das fontes embutidas · Origin of the embedded fonts

> Decisão de Roberto de 07/12/2026: embutir Source Serif 4 e Inter no site, só os pesos usados e o subconjunto latino, sem dependência nova e sem download de fonte no build. Usado só na prévia até a republicação oficial pedida por Roberto. O teste `web/tests/regras.test.mjs` confere o SHA-256 de cada `.woff2` contra a tabela abaixo.
>
> Roberto's decision of 2026-12-07: embed Source Serif 4 and Inter in the site, only the weights in use and the Latin subset, with no new dependency and no font download at build time. Used only in the preview until the official republication Roberto asks for. The test `web/tests/regras.test.mjs` checks the SHA-256 of each `.woff2` against the table below.

## Português

**De onde vieram.** Baixados uma vez, em 07/12/2026, do repositório oficial do Google Fonts (`google/fonts`), no commit `1179807583d55291a13604e30b6affd988d08bb4`, para um diretório separado, fora do repositório, tratados como não confiáveis: só lidos, nada executado.

| Arquivo baixado | URL | Versão interna | SHA-256 |
|---|---|---|---|
| `Inter[opsz,wght].ttf` | `https://raw.githubusercontent.com/google/fonts/1179807583d55291a13604e30b6affd988d08bb4/ofl/inter/Inter%5Bopsz,wght%5D.ttf` | Inter 4.001 (git-66647c0bb) | `29160a80ff49ddcab2c97711247e08b1fab27a484a329ce8b813d820dc559031` |
| `SourceSerif4[opsz,wght].ttf` | `https://raw.githubusercontent.com/google/fonts/1179807583d55291a13604e30b6affd988d08bb4/ofl/sourceserif4/SourceSerif4%5Bopsz,wght%5D.ttf` | Source Serif 4 4.004 | `97b2d4da6e3cb494b5a1e66ae176914d852ccabef49e0c02c0df25f3e39aca0b` |
| `OFL-Inter.txt` | `https://raw.githubusercontent.com/google/fonts/1179807583d55291a13604e30b6affd988d08bb4/ofl/inter/OFL.txt` | — | `5b9321a4298cfeb6b34354164a1c3afc3db114569984c502b9b35d988fd58c57` |
| `OFL-SourceSerif4.txt` | `https://raw.githubusercontent.com/google/fonts/1179807583d55291a13604e30b6affd988d08bb4/ofl/sourceserif4/OFL.txt` | — | `5f94c3fd3a23131a417ab5a0c8452de57e70c3cfb9f604d88241f7065ebf9fd9` |

**Como foram gerados.** Com o fontTools 4.55.3 e o brotli 1.1.0, no Python 3.13, num ambiente virtual separado, fora do repositório: ferramenta local, não é dependência do projeto, e o build não roda nada disso. Para cada peso: a fonte variável fixada no peso e no tamanho óptico (Inter em `opsz` 14, o do texto; Source Serif 4 em `opsz` 20, o padrão da fonte), o subconjunto latino com os acentos do português (o intervalo "latin" do Google Fonts mais Δ, →, ↗, ≤ e ≥, os símbolos que o site usa), os recursos tipográficos padrão do fontTools mais os algarismos tabulares (`tnum`), sem hinting, em WOFF2. A data interna fica a do arquivo de origem, e o resultado é reprodutível: rodado duas vezes, deu os mesmos SHA-256. O script está no fim deste arquivo.

**O nome reservado do Source Serif 4.** O aviso de direitos dentro da fonte declara o nome reservado "Source" ("with Reserved Font Name ‘Source’"). Pela OFL e pelo seu FAQ (versão 1.1-update8, itens 2.6 e 3.1), o subconjunto de uma fonte para a web é uma versão modificada, que não pode usar o nome reservado. Por isso, os dois arquivos derivados do Source Serif 4 têm outro nome de família, **Chiocca Serif**, por dentro e no CSS; o desenho é o do Source Serif 4, e o aviso de direitos e a licença ficam como estão (no arquivo e em `OFL-SourceSerif4.txt`). A alternativa sem renomear seria embutir a fonte inteira, sem subconjunto: 417 KiB, contra 43 KiB dos dois pesos. A Inter não declara nome reservado e fica com o nome dela.

**No site.** `@font-face` locais em `web/app/globals.css`, com `font-display: swap` e o `unicode-range` do subconjunto; Georgia e as fontes do sistema ficam como alternativa. A política de conteúdo continua `font-src 'self'`.

## English

**Where they came from.** Downloaded once, on 2026-12-07, from the official Google Fonts repository (`google/fonts`), at commit `1179807583d55291a13604e30b6affd988d08bb4` (URLs and SHA-256 in the table above), into a separate directory outside the repository, treated as untrusted: only read, nothing executed.

**How they were generated.** With fontTools 4.55.3 and brotli 1.1.0, on Python 3.13, in a separate virtual environment outside the repository: a local tool, not a project dependency, and the build runs none of it. For each weight: the variable font pinned at the weight and the optical size (Inter at `opsz` 14, the text size; Source Serif 4 at `opsz` 20, the font's default), the Latin subset with the Portuguese accents (Google Fonts' "latin" range plus Δ, →, ↗, ≤ and ≥, the symbols the site uses), fontTools' default layout features plus tabular figures (`tnum`), no hinting, as WOFF2. The internal date stays that of the source file, and the result is reproducible: run twice, it gave the same SHA-256. The script is at the end of this file.

**Source Serif 4's reserved name.** The copyright notice inside the font declares the reserved name "Source" ("with Reserved Font Name ‘Source’"). Under the OFL and its FAQ (version 1.1-update8, items 2.6 and 3.1), a web subset of a font is a modified version, which may not use the reserved name. So the two files derived from Source Serif 4 have another family name, **Chiocca Serif**, inside and in the CSS; the design is Source Serif 4's, and the copyright notice and the license stay as they are (in the file and in `OFL-SourceSerif4.txt`). The alternative without renaming would be to embed the whole font, without a subset: 417 KiB, against 43 KiB for the two weights. Inter declares no reserved name and keeps its name.

**In the site.** Local `@font-face` rules in `web/app/globals.css`, with `font-display: swap` and the subset's `unicode-range`; Georgia and the system fonts stay as fallback. The content policy stays `font-src 'self'`.

## Arquivos gerados · Generated files

| Arquivo · File | Família no CSS · CSS family | Peso · Weight | Bytes | SHA-256 |
|---|---|---|---|---|
| `inter-400.woff2` | Inter | 400 | 21544 | `c542343b3d3c9c91b283d0ac70638758a484af46879ce93251c0b107f6abb28f` |
| `inter-600.woff2` | Inter | 600 | 22424 | `9b501e428a23a46f8d72f2b3af1ae0be53268b4819ea563c1ad5deeead7f29a2` |
| `inter-700.woff2` | Inter | 700 | 22324 | `65835e1933d1ee98c25501995b070ccb9d4e01d99d2c4f7b54a78332b9556b08` |
| `chiocca-serif-600.woff2` | Chiocca Serif (Source Serif 4) | 600 | 21788 | `4813617d9626c1f945fbcfe7efb09ce9d1640475bae841f5df0c1d6ae0d3b9f2` |
| `chiocca-serif-700.woff2` | Chiocca Serif (Source Serif 4) | 700 | 22172 | `2ee7b4aaf2f9aff4ecf943449eda02e8a64500a1ee68408780a6410cc9321f52` |

Total: 110252 bytes (107,7 KiB · 107.7 KiB).

## Comandos e script · Commands and script

```
python -I gera.py "Inter[opsz,wght].ttf" inter-400.woff2 400 14 Inter Regular
python -I gera.py "Inter[opsz,wght].ttf" inter-600.woff2 600 14 Inter SemiBold
python -I gera.py "Inter[opsz,wght].ttf" inter-700.woff2 700 14 Inter Bold
python -I gera.py "SourceSerif4[opsz,wght].ttf" chiocca-serif-600.woff2 600 20 "Chiocca Serif" SemiBold
python -I gera.py "SourceSerif4[opsz,wght].ttf" chiocca-serif-700.woff2 700 20 "Chiocca Serif" Bold
```

```python
"""Gera os woff2 estáticos, só os pesos usados e o subconjunto latino. Uso:
python -I gera.py <ttf variável> <saída.woff2> <wght> <opsz> <família interna ou -> <estilo>
Os arquivos baixados são só lidos; nada deles é executado."""
import sys
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools import subset

UNICODES = (
    "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,"
    "U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD,"
    "U+0394,U+2192,U+2197,U+2264-2265"
)

def main(origem, destino, wght, opsz, familia, estilo):
    f = TTFont(origem)
    f = instancer.instantiateVariableFont(f, {"wght": float(wght), "opsz": float(opsz)})
    if familia != "-":
        # Os nomes internos de cada peso. No Source Serif 4, pelo nome reservado da OFL ('Source'), a versão
        # modificada (instância e subconjunto) usa outro nome de família.
        ps = familia.replace(" ", "") + "-" + estilo.replace(" ", "")
        nomes = {1: familia, 2: "Regular", 3: ps + ";subconjunto web", 4: f"{familia} {estilo}", 6: ps,
                 16: familia, 17: estilo}
        tabela = f["name"]
        for r in list(tabela.names):
            if r.nameID in (1, 2, 3, 4, 6, 16, 17, 21, 22, 25) or r.nameID >= 256:
                tabela.removeNames(nameID=r.nameID)
        for nid, texto in nomes.items():
            tabela.setName(texto, nid, 3, 1, 0x409)
    opcoes = subset.Options()
    opcoes.flavor = "woff2"
    opcoes.layout_features = subset.Options().layout_features + ["tnum", "lnum", "case"]
    opcoes.name_IDs = [0, 1, 2, 3, 4, 5, 6, 13, 14, 16, 17]
    opcoes.hinting = False
    opcoes.notdef_outline = True
    sub = subset.Subsetter(opcoes)
    sub.populate(unicodes=subset.parse_unicodes(UNICODES))
    sub.subset(f)
    f.recalcTimestamp = False  # a data interna fica a do arquivo de origem: o resultado é reprodutível
    subset.save_font(f, destino, opcoes)

if __name__ == "__main__":
    main(*sys.argv[1:7])
```
