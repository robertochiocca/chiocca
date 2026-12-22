# estudo-2-dados

Branch órfão com os dados públicos da CVM usados pela lista lacrada do estudo 2 (pré-registro do estudo 2, seções 3.1 e
8, e emendas 2, 3 e 6). Não tem código nem lista: o código fica no branch de desenvolvimento, no commit anotado em
`docs/estudo_2_lista_lacrada.json` (o do cálculo), e a lista fica com Roberto.

- `brutos/`: os zips da DFP e do FCA de 2024 e 2025, da CVM, baixados em 20/11/2026. O cadastro de companhias abertas
  baixado no mesmo dia (`brutos/cad_cia_aberta.csv`) saiu da vista em 22/12/2026, pela emenda 6, porque tem colunas
  de pessoa física (achado BR-19): o original, com o mesmo SHA-256 do manifesto, fica no repositório privado
  `chiocca-dados-privados`, e o histórico deste branch continua com ele;
- `sem-nomes/`: a versão sem nomes do cadastro (`cad_cia_aberta.csv`), com as colunas de pessoa, de contato, de
  endereço e do auditor esvaziadas e o resto byte a byte igual, e `cadeia.csv`, com o SHA-256 do original, do script
  que gerou a versão sem nomes e da versão sem nomes (emenda 6);
- `enet/`: as 26 tabelas do ENET das versões da época (consolidado), baixadas de novo em 20 e 21/11/2026 por
  `chiocca.enet` (7 tentativas, registradas em `docs/estudo_2_enet_tentativas.json`);
- `estudo_2_manifesto.csv`: tamanho, SHA-256, endereço e hora de cada arquivo; para as tabelas do ENET, também o
  SHA-256 da cópia de 07/11/2026 (todas idênticas). O manifesto não muda com a emenda 6: ele continua citando o
  SHA-256 do cadastro original;
- `contingencia/enet-2026-11-07/`: as cópias de 07/11/2026 dessas 26 tabelas, arquivadas antes do cálculo para a
  contingência da emenda 4, que não foi usada.

Recálculo (seção 8 e emenda 6): no commit do cálculo, com Python 3.13 e o `requirements-lock.txt`, copie `brutos/` para
`data/brutos/estudo2/`, ponha nessa pasta um `cad_cia_aberta.csv` e copie `enet/` para `data/cache/enet/`.

- Prova principal (emenda 6, (a)): com o cadastro original, do privado, conferido pelo SHA-256 do manifesto,
  `python -m chiocca.v2.estudo2.lista --brutos data/brutos/estudo2 --conferir <SHA-256 da lista>` tem de dar
  exatamente o SHA-256 da lista lacrada.
- Conferência pública (emenda 6, (b)): com `sem-nomes/cad_cia_aberta.csv` no lugar do original, grave a lista
  (`python -m chiocca.v2.estudo2.lista --brutos data/brutos/estudo2 --saida <arquivo>`), troque no cabeçalho só a
  linha `# entrada: cad_cia_aberta.csv <SHA-256>` pela do original (o SHA-256 do manifesto) e calcule o SHA-256 do
  arquivo: ele também tem de ser o da lista lacrada. Se não for, vale a prova principal.
