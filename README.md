# dados-brutos

Branch órfão com as cópias dos arquivos baixados da CVM e do Banco Central, por decisão de Roberto de 14/12/2026: o projeto registrava o SHA-256 de cada arquivo baixado, mas não guardava os bytes, e a CVM serve só a versão do dia. Não tem código.

- Só se acrescenta: nada é substituído nem apagado, e o envio é sem force push.
- `brutos/<data do download>/<nome>`: cada arquivo guardado até 15/12/2026, na pasta da data (UTC) do seu download. As tabelas do ENET ficam em `enet/` dentro da pasta da data.
- Por fonte e conjunto, para os downloads de agora em diante (mapa dos arquivos do projeto, `docs/mapa-dos-arquivos.md`, decisão de Roberto de 15/12/2026; o que já está em `brutos/<data>/` fica onde está): os dados abertos da CVM em `cvm/dados-abertos/<conjunto>/<data do download>/` (mudança b), as tabelas consolidadas do ENET em `cvm/enet/tabelas/<data do download>/` e o texto dos relatórios dos auditores em `cvm/enet/textos/<data do download>/` (mudança a). Cada pasta de conjunto tem o seu `manifesto.csv` (nome, endereço, data e hora do download, bytes e SHA-256), só com acréscimos.
- Um download novo do mesmo arquivo entra numa pasta de data nova, ao lado do antigo.
- `manifesto.csv` da raiz, o índice de tudo: para cada arquivo, o caminho, o nome, o endereço, a data e hora do download (UTC) e de onde ela vem, o tamanho, o SHA-256, onde a cópia está e onde esse SHA-256 já está registrado no repositório.
- Nenhum PDF entra no Git: os PDFs ficam no repositório privado `chiocca-dados-privados`, e a coluna `onde` do manifesto diz o caminho.
- Os dados da SEC usados pelo estudo dos EUA (os 68 trimestres do FSDS e o pacote Python do manifesto dos EUA) ficam no `chiocca-dados-privados`, pelo Git LFS, desde 15/12/2026 (decisão de Roberto do mesmo dia); cada arquivo tem uma linha no manifesto, e a coluna `onde` diz o caminho.
- A partir de 14/12/2026, todo download é guardado aqui no mesmo dia, antes de ser usado.

Primeira entrada (15/12/2026): todas as cópias de entradas da CVM e do Banco Central que existiam no ambiente de trabalho em 15/12/2026, copiadas sem abrir, com o SHA-256 conferido depois da cópia. Os arquivos de exercícios lacrados (2024 em diante) foram guardados sem abrir, como no `estudo-2-dados`. As cópias de 07/11/2026 que não estavam mais no ambiente não puderam ser guardadas; quando a cópia de 23/11/2026 tem os mesmos bytes, a nota do manifesto diz.

Recuperação (15/12/2026, decisão de Roberto do mesmo dia): cinco documentos perdidos que não mudam com o tempo foram baixados de novo e saíram com os mesmos bytes das cópias perdidas. O relatório do auditor do documento 112049 do ENET (texto) está em `brutos/2026-12-15/`; os quatro PDFs (três documentos do IPE e as notas explicativas do mesmo documento do ENET) ficam no `chiocca-dados-privados`, e a coluna `onde` diz o caminho. A nota do manifesto diz "recuperado".

Versões do ENET (15/12/2026, decisão de Roberto do mesmo dia, achado BR-18): as 210 tabelas consolidadas do ENET que o estudo 1 pede e que nunca tinham sido guardadas foram baixadas por `python -m chiocca.enet_guardado` e guardadas aqui no mesmo dia, antes de qualquer uso, em `brutos/2026-12-15/enet/`; o SHA-256 de cada uma também está em `data/enet_manifesto.csv`, no repositório do projeto.

Arquivos gerados sem valor por companhia (21/12/2026, decisão de Roberto do mesmo dia): um arquivo gerado pelo código só é regerável se já foi refeito pelo menos uma vez com o mesmo SHA-256, com a conferência registrada no inventário dos dados brutos do projeto; o que não sai igual é guardado no mesmo dia em que é gerado, no `chiocca-dados-privados` se tiver valor por companhia e aqui se não tiver, em `gerados/<conjunto>/<data em que foi gerado>/`, com o `manifesto.csv` do conjunto (arquivo, origem no ambiente, data e hora da gravação, data em que foi guardado, bytes e SHA-256) e uma linha no manifesto da raiz. O primeiro é o manifesto do armazém da mudança 5 (`gerados/armazem-mudanca5/2026-12-09/manifesto.json`, gerado em 09/12/2026): refeito em 21/12/2026, saiu com outro SHA-256, e foi guardado em 21/12/2026 pela exceção única à regra do mesmo dia aprovada por Roberto naquele dia (o SHA-256 do inventário garante que os bytes são os mesmos). Na linha do manifesto da raiz, a data e hora é a da gravação do arquivo no ambiente, não a de um download.

Para conferir: `sha256sum` de cada arquivo e comparação com a coluna `sha256` do manifesto.

---

Orphan branch with the copies of the files downloaded from the CVM and from the Central Bank of Brazil, by Roberto's decision of 2026-12-14: the project recorded the SHA-256 of each downloaded file but did not keep the bytes, and the CVM serves only the version of the day. It has no code.

- Append only: nothing is replaced or deleted, and it is pushed without force push.
- `brutos/<download date>/<name>`: each file kept up to 2026-12-15, in the folder of the (UTC) date of its download. The ENET tables are in `enet/` inside the date folder.
- By source and set, for downloads from now on (the project's file map, `docs/en/file-map.md`, Roberto's decision of 2026-12-15; what is already in `brutos/<date>/` stays where it is): the CVM open data in `cvm/dados-abertos/<conjunto>/<download date>/` (change b), the consolidated ENET tables in `cvm/enet/tabelas/<download date>/` and the text of the auditors' reports in `cvm/enet/textos/<download date>/` (change a). Each set folder has its own `manifesto.csv` (name, address, download date and time, bytes and SHA-256), append only.
- A new download of the same file goes into a new date folder, next to the old one.
- The root `manifesto.csv`, the index of everything: for each file, the path, the name, the address, the date and time of the download (UTC) and where it comes from, the size, the SHA-256, where the copy is and where that SHA-256 is already registered in the repository.
- No PDF goes into Git: PDFs stay in the private repository `chiocca-dados-privados`, and the `onde` column of the manifest gives the path.
- The SEC data used by the US study (the 68 FSDS quarters and the Python package in the US manifest) are in `chiocca-dados-privados`, through Git LFS, since 2026-12-15 (Roberto's decision of the same day); each file has a line in the manifest, and the `onde` column gives the path.
- From 2026-12-14 on, every download is kept here on the same day, before it is used.

First entry (2026-12-15): all the copies of CVM and Central Bank inputs that existed in the working environment on 2026-12-15, copied without opening, with the SHA-256 checked after copying. The files of sealed fiscal years (2024 on) were kept without opening, as in `estudo-2-dados`. The 2026-11-07 copies that were no longer in the environment could not be kept; when the 2026-11-23 copy has the same bytes, the manifest note says so.

Recovery (2026-12-15, Roberto's decision of the same day): five lost documents that do not change over time were downloaded again and came out with the same bytes as the lost copies. The auditor's report of ENET document 112049 (text) is in `brutos/2026-12-15/`; the four PDFs (three IPE documents and the notes of the same ENET document) are in `chiocca-dados-privados`, and the `onde` column gives the path. The manifest note says "recuperado" (recovered).

ENET versions (2026-12-15, Roberto's decision of the same day, finding BR-18): the 210 consolidated ENET tables that study 1 asks for and that had never been kept were downloaded by `python -m chiocca.enet_guardado` and kept here on the same day, before any use, in `brutos/2026-12-15/enet/`; the SHA-256 of each one is also in `data/enet_manifesto.csv`, in the project repository.

Generated files with no per-company value (2026-12-21, Roberto's decision of the same day): a file generated by the code is regenerable only if it has already been rebuilt at least once with the same SHA-256, with the check recorded in the project's raw data inventory; what does not come out the same is kept on the day it is generated, in `chiocca-dados-privados` if it has per-company values and here if it does not, in `gerados/<conjunto>/<date it was generated>/`, with the set's `manifesto.csv` (file, origin in the environment, date and time it was written, date it was kept, bytes and SHA-256) and a line in the root manifest. The first one is the manifest of the change 5 store (`gerados/armazem-mudanca5/2026-12-09/manifesto.json`, generated on 2026-12-09): rebuilt on 2026-12-21, it came out with another SHA-256, and it was kept on 2026-12-21 under the one-off exception to the same-day rule approved by Roberto on that day (the inventory's SHA-256 guarantees that the bytes are the same). In the root manifest line, the date and time is when the file was written in the environment, not a download.

To check: `sha256sum` of each file, compared with the `sha256` column of the manifest.
