# Auditoria forense da Fase 0: registro de achados

> Um bloco por achado, ordenado por gravidade. Classificação e gravidade pelas definições do pedido de 29/11/2026: ALTA pode mudar um resultado registrado; MÉDIA afeta a reprodutibilidade, a interpretação ou um resultado não registrado; BAIXA é documentação ou engenharia, sem efeito em resultado. Suspeita não é bug confirmado. Passada 1: o estudo dos EUA (EUA-nn). A passada 2 acrescenta os demais. Nenhuma companhia é citada. Atualizado em 29/11/2026 com as decisões de Roberto na revisão da passada 1 (portão 2a): EUA-02, EUA-03, EUA-04, EUA-05, EUA-06, EUA-09 e EUA-18, e a varredura das regras importadas (anexo B). Atualizado em 13/12/2026 com a leitura de código do mapa congelado contra a documentação dos Financial Statement Data Sets da SEC, pedida por Roberto em 09/12/2026, sem abrir dados nem rodar nada: EUA-19 e EUA-20; e com a decisão de Roberto de 13/12/2026 sobre o EUA-19 (gravidade MÉDIA, sem desvio, opção (a), e o dimensionamento de 2011 a 2024), e com o resultado desse dimensionamento, com o número exato da exclusão (5) pelo `pre.txt` dos 10-K originais (resposta de Roberto da noite de 13/12/2026); e com a contagem das empresa-anos avaliáveis pelo v1 por uma versão e não pela outra (decisão de Roberto de 14/12/2026).

## Gravidade ALTA

### EUA-01 · Restrição não escrita na descrição dos AAERs

- **Classificação:** CONFIRMED METHODOLOGICAL DEVIATION, mais DOCUMENTATION GAP (decisão de Roberto de 29/11/2026).
- **Onde:** `chiocca/eua/estudo.py`, função `aaers`, linhas 493 a 497 (iguais no commit congelado `dd9b662`).
- **Descrição e evidência:** a função só conta o alerta do v2 e o da regra boba nas empresa-anos avaliadas pelo v1 (`if r.amostra == AMOSTRA_NF and bool(r.avaliada)`). A seção 8 do pré-registro pede "quantos casos o v1, o v2 e a regra boba alertaram em pelo menos um exercício afetado", sobre os 25 casos (47 empresa-anos), sem essa restrição, que também não estava nas notas de procedimento. Pela calculabilidade (sem olhar alertas), 5 empresa-anos de 2 casos são avaliadas só pelo v2.
- **Esperado:** v2 e regra boba contados onde cada um existe. **Observado:** contados só nas avaliadas pelo v1.
- **Exemplo reproduzível:** `tests/test_eua_depois_do_resultado.py::test_restricao_do_codigo_congelado_e_regra_de_roberto` (dados sintéticos).
- **Como verificar:** `python -m chiocca.eua.depois_do_resultado --reproduzir` (com a tabela de `resultados/eua/` e o era-py) reproduz os números registrados com a restrição ligada.
- **Impacto:** só para cima, e só nas contagens do v2 e da regra boba. A contagem corrigida, autorizada por Roberto com a regra fixada antes de olhar, saiu igual à registrada (57, 25, 20, 3, 2 e 0): sem efeito numérico. É descrição sem teste: não muda a DR, as comparações nem a marcação de nenhuma previsão.
- **Correção:** feita à parte, sem mudar o código congelado, em [`docs/eua-depois-do-resultado.md`](../eua-depois-do-resultado.md) (commits `5acedb9` e `a32a1a4`).
- **Estudos congelados afetados:** só a descrição dos AAERs do estudo dos EUA, sem mudança de número.

### EUA-02 · Juros pagos no caixa operacional dos EUA

- **Classificação:** DOCUMENTATION GAP, gravidade ALTA para a interpretação, sem mudar o resultado (decisão de Roberto de 29/11/2026; antes, POTENTIAL ISSUE — REQUIRES INVESTIGATION).
- **Onde:** `chiocca/eua/mapa.py`, `FLUXO["caixa_operacional"]` (linhas 47 a 51) e `contas` (congelados em `dd9b662`); comparar com `chiocca/variaveis.py`, linhas 154 a 160 (v1).
- **Descrição e evidência:** o pré-registro do estudo 1 (seção 4.1) decide "Juros pagos na DFC: mover para financiamento em todas as empresas", e o v1 tira do caixa operacional os juros pagos de 6.01. O pré-registro dos EUA importa "as regras da seção 4 do pré-registro do estudo 1" (seção 2) e diz que as adaptações da seção 3 são "as únicas", mas o mapa da seção 3.1 define o caixa operacional só pelas tags do caixa líquido, sem ajuste. O texto cita os juros pagos uma vez, na seção 3.1.3, para tirá-los das candidatas da despesa financeira ("outros conceitos"); não põe ajuste no caixa operacional. A Fase 0 tinha `InterestPaidNet` e `InterestPaid` na proposta (`docs/eua-fase-0.md`, linha 100), que sumiram do mapa registrado sem aparecer como adaptação. No US GAAP, os juros pagos ficam sempre no caixa operacional. A escolha foi do agente, sem registro.
- **Esperado (pela seção 2):** caixa operacional sem os juros pagos. **Observado (pela seção 3.1):** caixa como apresentado.
- **Exemplo reproduzível:** qualquer empresa-ano com juros pagos: TATA = (lucro das operações continuadas − caixa operacional) ÷ ativo fica maior em juros pagos ÷ ativo do que pela regra do v1.
- **Como verificar:** comparar `mapa.contas` com `variaveis.le_ordem`; em `docs/pre-registro-eua.md`, "juros pagos" aparece uma vez (seção 3.1.3, linha 114, na lista do que fica fora das candidatas da despesa financeira) e "InterestPaid" não aparece. **Correção de 29/11/2026:** a passada 1 dizia "nenhuma ocorrência", e estava errado; o erro foi do agente e não muda a decisão.
- **Impacto:** pela regra do v1, o caixa operacional subiria e o TATA, o M-score e o lucro que não vira caixa cairiam, com menos alertas do M-score, concentrados nas empresas com dívida (o M-score já exige a dívida de longo prazo). Mudaria os alertas do v1 pelo M-score, os percentis do v2 e as DRs, em sentido que só um recálculo diria. Nada foi recalculado.
- **Decisão de Roberto (29/11/2026):** opção 1. Vale o texto registrado e, dentro dele, a regra específica prevalece sobre a geral: o mapa da seção 3.1 é a regra americana. A menção da seção 3.1.3 mostra que o texto conhecia o conceito e não pôs ajuste no caixa operacional, o que é coerente com essa leitura. O v1 americano usa o caixa como apresentado, com os juros pagos dentro, e o brasileiro os move para o financiamento: a definição do TATA e a do lucro que não vira caixa diferem entre os países, e o resultado dos EUA não mede exatamente o mesmo v1. Direção provável com o ajuste: caixa maior, TATA e M-score menores, menos alertas do M-score; o efeito na DR não é estimado, e nada foi recalculado. A análise de sensibilidade é candidata a experimento exploratório do laboratório (portão 3), com as decisões escritas antes e o rótulo "exploratório, não registrado".
- **Correção:** registrada em [`docs/eua-depois-do-resultado.md`](../eua-depois-do-resultado.md), seção 3; também na autoanálise (a escolha foi do agente, sem registro).
- **Estudos congelados afetados:** o resultado dos EUA (sinais do M-score e do lucro que não vira caixa). Nenhum estudo brasileiro.

### EUA-06e · Reserva do passivo total sem os minoritários de patrimônio

- **Classificação:** CONFIRMED METHODOLOGICAL DEVIATION, mais DOCUMENTATION GAP; gravidade ALTA pela definição (pode mudar um número registrado). Desvio documentado, sem recálculo (decisão de Roberto de 29/11/2026).
- **Onde:** `chiocca/eua/mapa.py`, `contas`, linha 216 (`EQUITY_COM_MINORITARIOS`, congelado em `dd9b662`).
- **Descrição e evidência:** a seção 3.1 manda tirar de `LiabilitiesAndStockholdersEquity` "o patrimônio líquido com minoritários"; quando falta a tag com minoritários, o código usa `StockholdersEquity`, o patrimônio da controladora. Das 50.255 não financeiras de 2011 a 2024: 37.765 pelo `Liabilities`, 4.728 pela diferença com o patrimônio com minoritários, 6.961 pela reserva e 801 não calculáveis. Das 6.961, no máximo 132 informam minoritários em outra tag (as oito tags foram escritas no script antes da contagem): 39 com minoritário dentro do patrimônio líquido e 93 só com patrimônio temporário ("redeemable"). Por tag: `MinorityInterest` (39); `RedeemableNoncontrollingInterestEquityCarryingAmount` (67); `RedeemableNoncontrollingInterestEquityCommonCarryingAmount` (11); `RedeemableNoncontrollingInterestEquityPreferredCarryingAmount` (16). Só contagens, sem alerta e sem desfecho.
- **Esperado:** passivo = total − (patrimônio da controladora + minoritários de patrimônio). **Observado:** passivo = total − patrimônio da controladora, com os minoritários dentro do passivo.
- **Como verificar:** `python -m chiocca.eua.contagens_depois` e `--minoritarios` (commits `b0f3d24`, `c7391e9` e `6e7a04c`, antes de rodar), com a tabela de `resultados/eua/`; saídas em `docs/eua_depois_do_resultado_contagens.json` e `docs/eua_depois_do_resultado_minoritarios.json`.
- **Impacto:** nessas companhias, a alavancagem fica maior que pelo texto. Poderiam mudar o alerta da regra boba e o corte do decil, a DR dela, as diferenças pareadas v1 − regra boba e v2 − regra boba e a contagem da regra boba nos AAERs. O tamanho do efeito não é conhecido, porque não houve recálculo. O v1 e o v2 não usam o passivo total.
- **Decisão de Roberto (29/11/2026):** é desvio, porque o texto fixa o conceito; não há recálculo, porque corrigir exigiria decidir depois do resultado quais tags contam como minoritário de patrimônio (as "redeemable" são patrimônio temporário, fora do patrimônio líquido), e uma correção depois do resultado só entra quando o texto já fixa a regra, sem decisão nova. Não foi contado quantas estão no universo da medida ou no alerta.
- **Correção:** registrada em [`docs/eua-depois-do-resultado.md`](../eua-depois-do-resultado.md), seção 6, item (e). A análise de sensibilidade (a regra boba com o patrimônio com minoritários, por tags escritas antes de rodar) é candidata a experimento exploratório do laboratório (portão 3), com o rótulo "exploratório, não registrado".
- **Estudos congelados afetados:** o resultado dos EUA (a regra boba e as comparações com ela). Nenhum estudo brasileiro.

## Gravidade MÉDIA

### EUA-03 · Cobertura do M-score e composição do alerta do v1 americano

- **Classificação:** EMPIRICAL LIMITATION, mais DOCUMENTATION GAP.
- **Onde:** `chiocca/eua/mapa.py` (o mapa registrado) e as regras congeladas de conta ausente (`chiocca/sinais/resultado.py`, `conta`).
- **Descrição e evidência:** só pela tabela por empresa-ano, sem o desfecho: o M-score é calculável em 8.406 das 50.255 não financeiras (16,7%; 77,7% no Brasil), faltando sobretudo o LVGI (dívida de longo prazo ausente em 25.427) e o SGAI (SG&A ausente em 26.653). Dos 4.798 alertas do v1, 2.867 vêm só do DPO, 1.268 só do juro implícito, 429 só do M-score e 234 de mais de um; o M > -1,78 dispara em 6,7% das calculáveis.
- **Esperado e escrito antes:** a cobertura de cada conta estava escrita (pré-registro, seção 3.1.2: dívida de longo prazo em 39,9%, SG&A em 39,6%) e é coerente com o observado; a cobertura conjunta do M-score não estava escrita em lugar nenhum, e a previsão 1 dizia que o M-score marcaria "parte relevante das companhias americanas".
- **Impacto:** interpretação. A DR do v1 americano mede sobretudo o salto do DPO e o juro implícito; o M-score entra em menos de 12% dos alertas, e só nas empresas com as tags da dívida de longo prazo e da SG&A. A falta de tag não separa "não tem a conta" de "usou outra tag".
- **Correção:** nenhuma no código. Registrada por decisão de Roberto (29/11/2026) em [`docs/eua-depois-do-resultado.md`](../eua-depois-do-resultado.md), seção 4, com o rótulo "depois do resultado, não pré-registrado", e os números de `docs/eua_depois_do_resultado_contagens.json`, que refazem os desta passada. O diagnóstico por conta ausente e por quintil fica para o laboratório (portão 3).
- **Estudos congelados afetados:** nenhum número muda; muda a leitura do resultado do v1 nos EUA.

### EUA-05 · Cópia dos dados do dia do cálculo só no ambiente efêmero

- **Classificação:** ENGINEERING WEAKNESS.
- **Onde:** `data/eua/edgar/submissions.zip` (29/11/2026, SHA-256 no manifesto) e `resultados/eua/empresa_anos.csv.gz` (SHA-256 em `docs/eua_depois_do_resultado.json`), ambos fora do Git.
- **Descrição e evidência:** o `submissions.zip` é um retrato do dia, e a SEC não guarda retratos antigos; os 68 trimestres são estáveis (idênticos aos da Fase 0). O manifesto prova qual arquivo foi usado, mas o arquivo em si e a tabela por empresa-ano só existem neste ambiente, que é reciclado.
- **Impacto:** sem a cópia, o desfecho e a tabela não podem ser refeitos nem conferidos depois; o resultado continua provado pelos SHA-256 e pelo carimbo.
- **Situação: resolvido (29/11/2026).** A cópia durável é a do repositório privado do projeto (`chiocca-dados-privados`, commit `360bb0a`), fora deste repositório; os originais continuam em `data/eua/` e `resultados/eua/`, para o laboratório, e a cópia de conferência foi apagada depois de os SHA-256 baterem: o `submissions.zip` em Git LFS (1.578.485.771 bytes) e a tabela num commit comum (10.612.646 bytes). Uma cópia nova, baixada do repositório privado, tem os SHA-256 registrados (`ea44648f…` e `01b03656…`). A tabela nunca vai para repositório público, release pública ou documento. Registrado em [`docs/eua-depois-do-resultado.md`](../eua-depois-do-resultado.md), seção 2.
- **Estudos congelados afetados:** a reprodutibilidade do estudo dos EUA.

### EUA-19 · A 10-K/A parcial vira a versão usada, sem os valores do 10-K original

- **Classificação:** EMPIRICAL LIMITATION da regra escrita, sem desvio (decisão de Roberto de 13/12/2026). A parte POTENTIAL ISSUE — REQUIRES INVESTIGATION (o tamanho não tinha sido medido) foi fechada pelo dimensionamento aprovado na mesma data, com o número exato (abaixo). Leitura de código de 13/12/2026, pedida por Roberto em 09/12/2026, sem abrir dados nem rodar nada.
- **Onde:** `chiocca/eua/estudo.py`, `versoes` (linhas 185 a 212: as candidatas nas linhas 190 e 191, a escolha na linha 206) e `empresa_anos` (linhas 278 e 279: os valores de t e de t-1 vêm só da versão usada); `chiocca/eua/mapa.py`, `tem_numero_do_mapa` (linhas 120 a 122); todos congelados no registro dos EUA. A confirmação reusa as mesmas funções (`chiocca/confirmacao_eua/calculo.py`, função `calcula`, que chama `estudo.empresa_anos` e `estudo.motores`; rascunho do pré-registro, seção 6).
- **Descrição e evidência:** a regra (iii), escrita antes do código (o docstring de `estudo.py` e o exemplo à mão), põe entre as candidatas o 10-K original e os 10-K/A "com pelo menos um valor de uma tag do mapa nessa data", e a versão usada é a última entregue até o corte. Os valores de t e de t-1 vêm só dela: nenhuma conta é completada pelo 10-K original nem por outra emenda. Uma 10-K/A que traz só parte das demonstrações (por exemplo, só o resultado ou só o fluxo de caixa, emendados) e sai antes do corte vira a versão usada, e as contas que ela não traz ficam ausentes, mesmo que o 10-K original as tenha. Pela documentação dos Financial Statement Data Sets, o `num.txt` traz, por entrega, os números das demonstrações apresentadas nela, "as filed": a emenda não traz os números da entrega original. O texto registrado (seção 3.3: "a última entrega até a data entre o 10-K original e os 10-K/A com números das contas") não diz se "com números das contas" quer dizer alguma conta ou todas. O exemplo à mão (`tests/referencia/gerar_exemplo_eua.py`) tem uma emenda só com a capa, que não muda a versão, e emendas com todas as contas; nenhuma emenda parcial.
- **Esperado (pelo texto):** a versão pública no corte. **Observado:** a versão pública no corte, inteira, mesmo quando é parcial; as contas que faltam nela ficam ausentes. Nenhum valor é misturado entre entregas.
- **Impacto:** só para menos dados, nunca para valores trocados. Numa empresa-ano assim, a receita ausente leva à exclusão (4), "sem receita"; nenhum sinal calculável, à exclusão (5); nos outros casos, os sinais que dependem das contas que faltam ficam não calculáveis, e o Benford fica com menos números. Pode mudar quais empresa-anos são avaliadas e, por isso, a DR e as outras medidas registradas, em sentido que só uma contagem diria; o desfecho não entra na escolha da versão. O tamanho foi medido no dimensionamento de 2011 a 2024 (abaixo). A seção 2.3 da Fase 0 dá uma ordem de grandeza, com outra contagem (o exercício declarado, a proposta do mapa da Fase 0 e a data no fim do ano seguinte, depois do corte do estudo): de 2011 a 2023, de 113 a 376 companhias por exercício tinham como versão pública uma emenda com números. Quantas dessas emendas são parciais, e quantas já eram a versão no corte, não foi contado nessa seção.
- **Gravidade: MÉDIA, sem desvio (decisão de Roberto de 13/12/2026).** Vale o texto registrado e, dentro dele, a regra escrita antes do código ("pelo menos um valor de uma tag do mapa"). A leitura de "com números das contas" como alguma conta, não todas, fica como a do estudo registrado. Não é desvio: é limitação empírica da regra. O achado afeta a interpretação do resultado dos EUA e a confirmação, que ainda não foi registrada.
- **Como verificar:** `sed -n 185,212p chiocca/eua/estudo.py`, `sed -n 271,290p chiocca/eua/estudo.py` e `sed -n 120,122p chiocca/eua/mapa.py`; no exemplo à mão, a função `entregas` (`tests/referencia/gerar_exemplo_eua.py`, linhas 376 a 403).
- **Correção (decisão de Roberto de 13/12/2026, opção (a)):** nada muda no código congelado nem em arquivo registrado. Na confirmação, a regra fica igual à do estudo registrado e do ensaio, e o rascunho (seção 1.3 e seção 7, item (i)) e o código trazem uma contagem descritiva, sem o desfecho, antes do congelamento da confirmação (31/03/2027): as empresa-anos cuja versão usada é uma 10-K/A e, delas, quantas não têm alguma conta do mapa que o 10-K original entregue até o corte tinha na data de referência, conta por conta, quantas mudariam de situação nas exclusões (4) e (5) pela versão original e quantas são avaliáveis pelo v1 por uma versão e não pela outra (decisão de Roberto de 14/12/2026) (`chiocca/eua/emenda_parcial.py`, chamado por `chiocca/confirmacao_eua/calculo.py`, função `calcula`, antes do desfecho; teste sintético feito à mão em `tests/test_eua_emenda_parcial.py`). A versão original é a que a regra (iii) escolheria sem as 10-K/A: o último 10-K entregue até o corte.
- **Dimensionamento de 2011 a 2024 (aprovado por Roberto em 13/12/2026; não é experimento do laboratório):** a mesma contagem no estudo registrado, só com o `num.txt` e o `sub.txt` já baixados, nenhum desfecho, nenhuma DR, só agregados por exercício, com a máscara de "menos de 5" (`chiocca/eua/contagem_eua_19.py`, teste sintético em `tests/test_eua_contagem_eua_19.py`; resultado em `docs/auditoria/contagem_eua_19.json`), e, pela resposta de Roberto da noite de 13/12/2026, o `pre.txt` dos mesmos zips, conferidos pelo manifesto, só para os 10-K originais dessas empresa-anos, para saber se cada original seria elegível pela regra do Benford (as demonstrações em que cada número aparece). Pela versão usada, a situação vem da tabela registrada, lida sem a coluna do desfecho e conferida contra a leitura; pela original, das funções congeladas, com o Benford lido do `pre.txt`. **Resultado:** 975 empresa-anos têm uma 10-K/A como versão usada, e todas têm o 10-K original entregue até o corte; 11 não têm alguma conta do mapa que a original tinha. Pela original, 8 mudariam de situação nas exclusões (4) ou (5), 0,02% das 34.984 avaliadas pelo v1: 6 estão na (4) pela versão usada e não estariam pela original, menos de 5 estariam na (4) só pela original, e nenhuma muda na (5). Por exercício, a mudança é 0 em 2011, 2012, de 2017 a 2022 e em 2024, e menos de 5 em 2013, 2014, 2015, 2016 e 2023; nenhum exercício passa de 1%. As 193 originais que, sem o `pre.txt`, ficavam indeterminadas entre a (5) e a avaliação só pelo Benford (não financeiras sem sinal do v1 e com pelo menos 20 números possíveis) são todas elegíveis pelo Benford: pela original, seriam avaliadas só pelo v2, e nenhuma entraria na (5). **A avaliação do v1 (decisão de Roberto de 14/12/2026):** a amostra das três perguntas da confirmação é a das avaliadas pelo v1, e a contagem traz também as empresa-anos avaliáveis pelo v1 por uma versão e não pela outra, porque, sem elas, as 8 podiam ser lidas como todas as mudanças: 5, das quais menos de 5 sairiam dessa amostra pela original e menos de 5 entrariam. As que entrariam estão entre as 8 (sem receita pela versão usada). As que sairiam, menos de 5, todas em 2019, não estão na (4) nem na (5): avaliadas pelo v1 pela versão usada, não seriam pela original (por exemplo, avaliadas só pelo Benford). É o mesmo tipo de mudança das 8, por outro caminho, e na direção contrária à do achado: aqui a 10-K/A traz contas que o original não tinha. Contadas uma vez, as que mudam na (4), na (5) ou na avaliação do v1 são 9, 0,03% das 34.984 avaliadas pelo v1; por exercício, 0 em 2011, 2012, 2017, 2018, de 2020 a 2022 e em 2024, e menos de 5 em 2013, 2014, 2015, 2016, 2019 e 2023; nenhum exercício passa de 1%. A gravidade continua MÉDIA, e o resultado registrado não é recalculado. **Antes do `pre.txt`** (guardado no JSON como registro do que se sabia): de 8 (0,02%, o limite inferior, igual ao número exato) a 199 (0,57%, o limite superior) mudando nas exclusões (4) ou (5), com o limite superior acima de 1% só em 2012 (29 de 2.733 avaliadas, 1,06%). Pela decisão de Roberto de 13/12/2026, que cobre até o limite superior, nada muda: a regra fica igual na confirmação (opção (a)), o resultado registrado não é recalculado e a gravidade continua MÉDIA.
- **Estudos congelados afetados:** nenhum arquivo muda. Afeta a leitura do resultado dos EUA (quais empresa-anos são avaliadas) e a confirmação, que reusa a regra.

## Gravidade BAIXA

### EUA-06 · Restrições de implementação não escritas no pré-registro nem nas notas

- **Classificação:** DOCUMENTATION GAP (cada item). Varredura completa no anexo A.
- **Itens:**
  - (a) os 10-KT (relatório de transição) ficam fora do universo (`estudo.py`, linha 118; `FORMULARIOS`); o texto diz "10-K originais", e o 10-KT é outro formulário: leitura coerente com o texto. De 2011 a 2024, 332 entregas de 10-KT e 10-KT/A, de 308 pares de companhia e data; 302 pares não têm 10-K original na mesma data e ficam fora da amostra;
  - (b) SIC vazia ou não numérica conta como não financeira (`estudo.financeira`, linhas 181 e 182): 385 empresa-anos de 2011 a 2024 com versão usada; 6 ficaram entre as não financeiras;
  - (c) um valor que não é número conta como ausente (`mapa.proprios`, linha 106; escrito no docstring de `mapa.py`, regra (i), mas não no exemplo nem nas notas);
  - (d) um 8-K de várias companhias conta para cada CIK (`itens.entregas`, linha 54, docstring da Fase 0): 51 das 9.297 entregas de 8-K e 8-K/A com o item 4.02 (de 2004 a 30/04/2026), com 199 pares de companhia e entrega;
  - (e) na reserva do passivo total, se o patrimônio com minoritários falta, entra o patrimônio sem minoritários (`mapa.py`, linha 216): virou o bloco próprio EUA-06e, de gravidade ALTA (39 das 132 com minoritário dentro do patrimônio líquido);
  - (f) na medida, a regra boba sem alavancagem calculável fica fora de alerta (`estudo.py`, linhas 406 e 464), a prática registrada do estudo 2, sem estar no texto dos EUA;
  - (g) os critérios das previsões (arredondamento e denominadores) estão no gerador do relatório, commitado antes do cálculo (`4f2b1aa`), não no pré-registro.
- **Impacto:** nenhum número registrado muda pelos itens (a) a (d), (f) e (g); (g) não decidiu nenhuma marcação (EUA-14). O item (e) está no bloco EUA-06e.
- **Correção:** por decisão de Roberto (29/11/2026), registradas numa seção própria e datada de [`docs/eua-depois-do-resultado.md`](../eua-depois-do-resultado.md) (seção 6, "restrições do código que o texto não escrevia, achadas depois do resultado"), e não nas notas de procedimento, com as contagens de `docs/eua_depois_do_resultado_contagens.json` (sem o desfecho).

### EUA-07 · Exemplo à mão com um dado incoerente

- **Classificação:** ENGINEERING WEAKNESS.
- **Onde:** `tests/referencia/gerar_exemplo_eua.py`, linha 396 (congelado).
- **Descrição:** na versão usada da companhia fictícia 9000006, a emenda muda a receita e não o lucro bruto: `GrossProfit` (880.000) difere de receita menos custo (580.000). O mapa usa o `GrossProfit` quando ele existe, e o código também; a regra de reserva não é exercitada nessa companhia (é exercitada na 9000002).
- **Impacto:** nenhum; achado pela conferência independente.
- **Correção proposta:** só registrar (o script está congelado).

### EUA-08 · Marca de depreciação combinada não posta nos EUA

- **Classificação:** DOCUMENTATION GAP.
- **Onde:** `chiocca/eua/mapa.py` (não há a marca do v1 de "depreciação e amortização numa linha só"; pré-registro do estudo 1, seção 4.1).
- **Impacto:** a marca não muda número; a tag `DepreciationDepletionAndAmortization` junta as duas por definição.

### EUA-09 · Frase ambígua na seção 3.2 em PT

- **Classificação:** DOCUMENTATION GAP.
- **Onde:** `docs/pre-registro-eua.md`, linha 146: "O arquivo da série entra no repositório, como `data/cdi_sgs4389.csv`" (o EN diz "like", e o arquivo é `data/eua_dff.csv`).
- **Impacto:** nenhum; o texto registrado não muda. Nota em [`docs/eua-depois-do-resultado.md`](../eua-depois-do-resultado.md), seção 7 (decisão de Roberto).

### EUA-10 · Lacunas na proteção do resultado dos EUA

- **Classificação:** ENGINEERING WEAKNESS.
- **Onde:** `tests/test_eua_relatorio.py`, linha 113 (os testes do resultado pulam se o JSON sumir); `chiocca/eua/estudo.py`, `main` (a recusa da segunda execução depende de o arquivo existir); `chiocca/eua/relatorio.py` e `depois_do_resultado.py` fora de qualquer registro de SHA-256.
- **Impacto:** apagar o JSON faria pular os testes do relatório (o do carimbo falharia) e reabriria o cálculo; mudar o gerador mudaria o texto do relatório, que o teste de igualdade acompanharia.
- **Situação: feito (29/11/2026, decisão de Roberto no portão 2b), em três commits, sem tocar arquivo registrado.** `45313f9`: os testes do resultado falham, em vez de pular, com o carimbo no lugar. `8d30ebc`: a recusa do segundo cálculo também pelo carimbo, em `chiocca/eua/protecao.py`, fora dos registros (o `main` congelado e o `__init__` do pacote estão no registro e não mudam; a recusa pelo carimbo age pelo teste no CI). `f81c772`: o registro de SHA-256 do gerador do relatório, dos scripts da contagem corrigida e das contagens, dos três JSON depois do resultado e do carimbo como âncora (`docs/eua_protecao_registro.json`).

### EUA-18 · Marca do ano de adoção da norma de arrendamentos não posta nos EUA

- **Classificação:** DOCUMENTATION GAP, BAIXA, sem efeito em número (decisão de Roberto de 29/11/2026), como o EUA-08.
- **Onde:** a escolha "Ano de adoção do CPC 06 (R2), 2019: manter e marcar" (pré-registro do estudo 1, seção 4.1), importada pela seção 2 dos EUA; no Brasil, `chiocca/sinais_amostra.py`, `cpc06` (linha 64); nos EUA, nenhuma marca do ASC 842 (a tabela só tem as marcas da despesa financeira e de fornecedores).
- **Descrição:** "manter" vale nos EUA (nenhum exercício sai); "marcar" não foi aplicado nem escrito no texto dos EUA. A marca não muda nenhum cálculo, no Brasil nem nos EUA.
- **Correção proposta:** só registrar; se for útil, uma marca por exercício de adoção pode entrar como descrição no laboratório.

## Sem achado (o que foi conferido e passou)

- **EUA-04 · "Cada exercício separado" nas descritivas:** a frase da seção 6 vem da avaliação secundária do estudo 2 (seção 7.2: "a regra larga do produto, as financeiras e cada exercício separado"), em que são as descritivas de cada exercício, como o código fez (`por_exercicio`). NO ISSUE IDENTIFIED (decisão de Roberto de 29/11/2026; antes, POTENTIAL ISSUE). Registrado em [`docs/eua-depois-do-resultado.md`](../eua-depois-do-resultado.md), seção 5.
- **EUA-11 · Registros de SHA-256:** os oito registros batem com os arquivos atuais; as duas diferenças aparentes (`chiocca/v2/leitor/secao.py` e `chiocca/v2/ipe.py`) seguem as regras escritas dos registros do leitor (a linha do interruptor e a conferência "até a medida"). NO ISSUE IDENTIFIED.
- **EUA-12 · Carimbos:** o do registro dos EUA tem três atestações do Bitcoin conferidas com a raiz de Merkle dos blocos; o do resultado bate com o JSON e espera as confirmações. NO ISSUE IDENTIFIED.
- **EUA-13 · Conferência independente:** o subagente, só com o texto registrado e os números de entrada, refez o mapa, a versão pública, o corte, a taxa, os sinais de quatro companhias e o Benford de uma; diferença máxima de 3,6e-15. NO ISSUE IDENTIFIED.
- **EUA-14 · Marcação das previsões:** confere com o texto literal da seção 9, com os 25 casos como denominador da previsão 8; nenhuma marcação muda sem o arredondamento (v2 de 10,00% a 10,03%; RR do v1 1,903; AAERs 12% e 8%). NO ISSUE IDENTIFIED.
- **EUA-15 · Integridade temporal:** versão até o corte, t-1 do mesmo 10-K, SIC da entrega, desfecho depois do corte; nenhum dado posterior nos sinais. NO ISSUE IDENTIFIED (com a ressalva de EUA-02, que é de especificação).
- **EUA-16 · Números da revisão de 28/11 (EUA):** 68/68, 5,5 GB, 1,6 GB e 3.308 batem com o JSON da Fase 0. NO ISSUE IDENTIFIED.
- **EUA-17 · Ajustes de testes depois do cálculo (`9be6a97`):** o do manifesto e o da recusa foram descritos no commit e são coerentes com o estado depois do cálculo. NO ISSUE IDENTIFIED.
- **EUA-20 · O mapa congelado contra a documentação dos Financial Statement Data Sets (leitura de código de 13/12/2026, pedida por Roberto em 09/12/2026, sem dados):** (1) **segmentos e co-registrantes:** `mapa.proprios` (linhas 102 a 106) fica só com `coreg` e `segments` vazios, que a documentação define como a entidade consolidada, sem eixo nem membro; `estudo.le_trimestre` (linhas 145 a 171) confere as colunas com `fsds.exige` antes de ler e para com erro se faltar `segments` ou `coreg`; a contagem das datas de t-1 (`mapa.contagem_de_datas`, regra (ii)) usa todas as linhas, inclusive as de segmento, só para achar a data. (2) **emendas e `prevrpt`:** `estudo.COLUNAS_SUB` não lê `prevrpt` nem `fy`; a versão sai das datas de entrega até o corte (`versoes`), e `prevrpt`, que marca a entrega emendada depois, olharia o futuro; o exercício é o ano de `period` (seção 4), e `fy` fica só nas contagens da Fase 0 (`fsds.versao_publica`). A emenda parcial é o EUA-19. (3) **a mesma tag repetida na mesma data:** pela documentação, a chave do `num.txt` é a entrega, a tag, a versão da taxonomia, a data, `qtrs`, a unidade, `segments` e `coreg`; depois dos filtros, `mapa.valores_do_mapa` (linhas 109 a 117) fica com o primeiro valor de cada tag, data e `qtrs` (regra (i), escrita antes do código), e nenhuma versão usada tem tag do mapa repetida com valores diferentes em t ou t-1 (0, `docs/eua_depois_do_resultado_contagens.json`; anexo B). (4) **tags próprias (custom):** pela documentação, a versão de uma tag própria é o número da entrega; o filtro da versão que começa por "us-gaap" (linha 112) as deixa fora do mapa, como manda o texto registrado ("na taxonomia us-gaap", seção 3.1); a conta que a companhia informa por tag própria fica ausente, a limitação já registrada no EUA-03 ("a falta de tag não separa"), sem medida nova. O Benford (`mapa.numeros_do_benford`, regra (iv)) não filtra a taxonomia e conta também as tags próprias, como pede a seção 3.1 (os valores das demonstrações). (5) **datas arredondadas:** a SEC arredonda `ddate` e `period` ao fim de mês mais próximo, e a comparação de `ddate` com `period` (`mapa.tem_numero_do_mapa` e `estudo.le_trimestre`) usa as duas no mesmo arredondamento. NO ISSUE IDENTIFIED, com as ressalvas do EUA-19 e do EUA-03.

## Anexo A · Varredura de filtros, universos e exclusões do estudo dos EUA

Fonte: P = escrito no pré-registro dos EUA (ou importado por ele); N = escrito nas notas de procedimento ou nas regras de implementação documentadas antes do código, a que as notas remetem; — = não escrito (entra em EUA-06 ou é o achado citado).

| Função (arquivo, linha) | Filtro, universo ou exclusão | Fonte |
| --- | --- | --- |
| `do_exercicio` (`estudo.py`, 118) | 10-K e 10-K/A | P (seções 3.3 e 4) |
| `do_exercicio` (118) | 10-KT fora | — (EUA-06a) |
| `do_exercicio` (118) | exercício = ano da data de referência; 2011 a 2024 | P (seção 4) |
| `do_exercicio` (118) | 2009 e 2010 calculados só para os AAERs | N (viii) |
| `le_trimestre` (162 a 166) | linhas de `num` guardadas só se a tag é do mapa ou a data é a de referência (a contagem de t-1 usa todas) | técnico, sem efeito |
| `versoes` (189) | empresa-ano = CIK e data de referência de um 10-K original | P (seção 4); N (iii) |
| `versoes` (190) | 10-K/A só com valor de tag do mapa na data de referência; a emenda parcial vira a versão usada | P (seção 3.3); N (iii) (EUA-19) |
| `versoes` (199) | entregue até o corte, inclusive | P (seção 3.3) |
| `versoes` (206) | no mesmo dia, a de maior número de entrega | N (iii) |
| `versoes` / `financeira` (181, 209) | SIC de 6000 a 6999, exceto 6770; SIC 6770; SIC da versão usada | P (seção 4) |
| `financeira` (182) | SIC vazia ou não numérica = não financeira | — (EUA-06b) |
| `empresa_anos` (289) | sem receita: ausente ou zero (receita negativa fica) | P (seção 4); estudo 1, emenda 10 |
| `calcula` (527) e `por_exercicio` | exclusão (5): nem o v1 nem o v2 avaliam | N (ix) |
| `motores` | v1 com as três mudanças desligadas; v2 sem o DEPI pela DVA | P (seções 2 e 3.1) |
| `episodios` (341) | 8-K até 30/04/2026 | P (seção 5) |
| `episodios` (342) | episódio de 365 dias a partir da abertura | P (seção 5) |
| `datas_dos_8k` (377) | 8-K e 8-K/A com o item 4.02 | P (seção 5) |
| `datas_dos_8k` / `itens.entregas` (66) | desde 2004 | N (x) |
| `itens.entregas` (54) | 8-K de várias companhias conta para cada CIK | — (EUA-06d) |
| `desfecho` (363) | janela: depois do corte até o último dia do mesmo mês do ano seguinte | P (seção 5); N (vii) |
| `desfecho` (365) | janelas que se cruzam: o corte mais recente | N (vii) |
| `desfecho` (chamada em `calcula`, 519) | janelas só das não financeiras da amostra | N (vii) |
| `medidas` (chamada em `calcula`, 525) | não financeiras avaliadas pelo v1, todos os exercícios | P (seção 6) |
| `medidas` (406) e `por_exercicio` (464) | regra boba sem alavancagem = fora de alerta | estudo 2 (importado pela seção 6); — no texto dos EUA (EUA-06f) |
| `medidas` | alerta do v2 de todas as que o v2 avalia | P (seção 6) |
| `aaers` (493 a 497) | v2 e regra boba só nas avaliadas pelo v1 | — (EUA-01) |
| `aaers` | anos de 2009 a 2014; ano pela convenção da Compustat; ligação gvkey–CIK pela data | P (seção 8), Fase 0 (seção 4.1) |
| `mapa.proprios` (102 a 106) | própria companhia, sem segmento, `qtrs` 0 ou 4 | P (seção 3.1); N (i) |
| `mapa.proprios` (106) | valor não numérico = ausente | — (EUA-06c) |
| `mapa.valores_do_mapa` | us-gaap, USD, o primeiro de cada tag e data | P (seção 3.1); N (i) |
| `mapa.datas_anteriores` | t-1: a data mais frequente entre 330 e 400 dias | N (ii) |
| `mapa.contas` | ordens de preferência, reservas e marcas | P (seção 3.1) |
| `mapa.contas` (216) | passivo pela diferença com o patrimônio sem minoritários, se o com minoritários falta | — (EUA-06e, desvio documentado) |
| `mapa.contas` | caixa operacional como apresentado (sem tirar juros pagos) | P (seção 3.1, a regra específica, pela decisão de Roberto) contra estudo 1, 4.1 (EUA-02) |
| `mapa.numeros_do_benford` | BS, IS e CF; fora de parênteses; unidades USD; data de referência; diferente de zero; cada número uma vez | P (seção 3.1); N (iv) |
| `relatorio.previsoes` | arredondamento à precisão escrita; denominadores; todas as partes | — no pré-registro; escrito antes do cálculo (EUA-06g) |

## Anexo B · Regras importadas no estudo dos EUA (portão 2a, 29/11/2026)

A seção 2 do pré-registro dos EUA importa as regras da seção 4 do estudo 1, com as emendas. Cada escolha da seção 4.1 e cada regra de dados das emendas, classificada como: **aplicada nos EUA** (pelas funções congeladas do v1 ou pelo script dos EUA); **adaptada no texto dos EUA** (a seção 3, ou a 4 para a amostra, troca a regra por outra, escrita); **sem objeto nos EUA** (a regra trata de algo que não existe nos dados americanos: DFP, ENET, FCA, financeiras, gabarito brasileiro); **não aplicada e não escrita** (vai para o registro com a leitura proposta). Conferido no código, sem calcular sinal.

| Regra (origem) | Nos EUA | Onde, e a leitura |
| --- | --- | --- |
| Versão do TATA pelo fluxo de caixa (4.1) | aplicada | `mscore` congelado; TATA = (lucro das operações continuadas − caixa operacional) ÷ ativo |
| Conta faltante ou denominador zero: "não calculável" (4.1) | aplicada | funções congeladas; repetida na seção 3.1 |
| Valores extremos: não mexer (4.1) | aplicada | nenhuma função do v1, do v2 ou dos EUA apara valores (`grep` de corte, aparo e quantil); o v2 usa percentis |
| Depreciação e amortização numa linha só: usar o total e marcar (4.1; emenda 5) | adaptada (seção 3.1), a marca não aplicada nem escrita | as tags da depreciação na ordem da Fase 0, a primeira já combinada; a marca falta (EUA-08), sem efeito em número |
| Juros pagos na DFC: mover para o financiamento (4.1) | adaptada (seção 3.1, pela decisão de Roberto) | o caixa como apresentado; a seção 3.1.3 cita os juros pagos como outro conceito (EUA-02) |
| Ano de adoção do CPC 06 (R2): manter e marcar (4.1) | manter, aplicada; marcar, não aplicada e não escrita | nenhum exercício sai; a marca do ASC 842 falta (EUA-18), sem efeito em número |
| Risco sacado em nota: ignorar (4.1) | aplicada | nenhuma nota é lida |
| Decil do salto do DPO dentro do ano (4) | aplicada | `sinais_amostra.alertas` congelado, dentro do exercício |
| Juro implícito acima do CDI médio + 10 p.p. (4) | adaptada (seção 3.2) | a DFF do FRED no lugar do CDI, com o mesmo corte |
| Sem receita fora; receita negativa fica, com os índices pela receita não calculáveis (2; emenda 10) | adaptada (seção 4) e aplicada | `empresa_anos`, linha 289: sai só a receita ausente ou zero; denominador ≤ 0 = não calculável nas funções congeladas |
| Canceladas depois ficam na amostra (2) | aplicada | o universo são todos os 10-K originais dos Financial Statement Data Sets |
| Versões da época, com o ENET quando os dados abertos são posteriores ao corte (emenda 5) | adaptada (seção 3.3) | a última entrega até o corte entre o 10-K e os 10-K/A com números das contas |
| t-1 do comparativo da própria DFP (emenda 5) | adaptada (seção 3.1) | t-1 do mesmo 10-K |
| Consolidado, ou individual se não houver (emenda 5) | adaptada (seção 3.1) | valores da própria companhia, sem co-registrante nem segmento |
| Corte de exercício que não termina em 31/12 (emenda 5) | adaptada (seção 3.3) | a mesma regra, `corte.data_corte` |
| Empresa-ano sem versão até o corte: fora e contada (emenda 5) | adaptada (seções 3.3 e 4) | a exclusão (1) |
| Quem é financeira, pelo FCA; versão do FCA da época (emendas 5 e 7) | adaptada (seção 4) | SIC de 6000 a 6999, exceto 6770, da versão usada |
| Fórmula e numerador das financeiras (emendas 2, 4, 5 e 7) | sem objeto | as financeiras ficam fora (seção 3.4) |
| Regra boba: (ativo − patrimônio com não controladores) ÷ ativo, decil do ano no grupo (emendas 5 e 7) | adaptada (seções 3.1 e 6) | `Liabilities`, ou o total menos o patrimônio com minoritários; a reserva sem minoritários é o EUA-06e |
| Linhas de emissão da DFC (emenda 5) | sem objeto | não entram nos sinais do v1 (só no contexto do produto, `chiocca/v2/contexto.py`) |
| Comparação de texto sem maiúsculas, acentos e espaços (emenda 7) | sem objeto | o mapa é por tag |
| Rota HTML do ENET só no consolidado; célula vazia no HTML vale 0 (emenda 8) | sem objeto | não há rota HTML; nos EUA, valor não numérico é ausente (EUA-06c) |
| Conta repetida: valores iguais, fica uma; diferentes, não calculável (emenda 8) | não aplicada; vale o primeiro valor na ordem do arquivo (regra (i), escrita antes do código) | nenhuma versão usada tem tag do mapa repetida com valores diferentes em t ou t-1 (0, `docs/eua_depois_do_resultado_contagens.json`): a regra não muda número. Leitura proposta: registrar, sem efeito |
| Alarmes por acerto; versões guardadas (emenda 10) | sem objeto | as métricas são as do estudo 2; os Financial Statement Data Sets guardam todas as versões |
| Gabarito, datas e casos em observação (emendas 1, 3, 6, 8, 9 e 11) | sem objeto | o desfecho é o 8-K com o item 4.02 (seção 5) |

Nenhuma regra da última categoria pode mudar um número registrado: a conta repetida não ocorre, e as marcas não entram em cálculo.

---

# Passada 2: o resto (BR-nn)

Nenhum achado da passada 2 tem gravidade ALTA: nada do que foi conferido muda um resultado registrado do Brasil. BR-12 não pôde ser verificado neste ambiente (sem a base brasileira). As varreduras do portão 2a estão no anexo C. BR-14 a BR-16 vêm da leitura de código pedida por Roberto em 09/12/2026: se todos os caminhos do v2 e do estudo 2 que leem BPA, BPP, DRE e DFC passam pela regra das contas repetidas (emenda 8 do estudo 1), sem abrir dados nem rodar nada sobre eles. BR-14 e BR-15 foram lidos e contados no mesmo dia, também a pedido de Roberto, só com leitura e contagem de 2010 a 2023 (na seção de cada um): nenhum caso muda um número, e as gravidades BAIXA do BR-14 e do BR-15 foram aceitas por Roberto no mesmo dia. BR-17, de 14/12/2026, é uma quebra de procedimento do lacre numa exploração, relatada pelo agente e registrada por decisão de Roberto, com a gravidade BAIXA dada por Roberto. BR-18, de 15/12/2026, vem da conferência de reprodução do estudo 1 pedida por Roberto no mesmo dia: as tabelas do ENET usadas em 07/11/2026 nunca foram guardadas; a gravidade MÉDIA foi dada por Roberto no mesmo dia.

## Gravidade MÉDIA

### BR-01 · O padrão do `montar_base` ainda lê os exercícios de 2024 e 2025

- **Classificação:** CONFIRMED TEMPORAL INTEGRITY PROBLEM (histórico, documentado; risco residual).
- **Onde:** `chiocca/montar_base.py`, linha 25: `ANOS_PADRAO = (2010, 2025)` (arquivo congelado).
- **Descrição e evidência:** em 23/11/2026, a montagem rodou com o padrão e processou 2024 e 2025; o registro de desvios de `docs/plano-v2.md` descreve o caso (só contagens no terminal, arquivos apagados, montagem refeita de 2010 a 2023; as duas listas já estavam lacradas e carimbadas). O aviso em `docs/como-reproduzir.md` e o teste `tests/test_montar_base_anos.py` existem, mas nada impede uma chamada manual sem anos.
- **Impacto:** nenhum resultado registrado foi afetado (as listas foram lacradas antes); uma repetição leria de novo dados de 2024 e 2025 fora do script do estudo.
- **Como verificar:** `grep -n ANOS_PADRAO chiocca/montar_base.py`.
- **Correção proposta:** não mexer no arquivo congelado; um ponto de entrada fora do registro que chame a montagem só com 2010 a 2023, e o aviso no topo do como-reproduzir (decisão de Roberto).
- **Situação: feito (30/11/2026, portão 2b, `431b76e`).** `python -m chiocca.montar_base_ate_2023` só monta de 2010 a 2023 e não aceita anos; o aviso está no topo do como-reproduzir (PT e EN), os comandos documentados usam o ponto de entrada, e o teste confere. O arquivo congelado não mudou.
- **Estudos congelados afetados:** nenhum, pelo registro do desvio.

### BR-02 · "Fraude admitida" no contrato e na demonstração

- **Classificação:** POTENTIAL ISSUE — REQUIRES INVESTIGATION.
- **Onde:** `chiocca/v2/modelos.py`, linha 529, e `chiocca/v2/demonstracao.py`, linha 24 (`tipo_evento` com o valor `fraude_confirmada`); `web/lib/textos.ts`, linhas 683 e 684 ("Fraude admitida", "Admitted fraud"); `web/public/demo/indice.json`.
- **Descrição e evidência:** `docs/contratos.md`, linha 11, diz que "nenhum campo, rótulo ou texto diz 'fraude'", e a regra de sempre é nunca chamar nada de fraude; a demonstração mostra o tipo de caso público "Fraude admitida". O rótulo descreve um critério do gabarito (a companhia admitiu publicamente), não um alerta do motor.
- **Impacto:** nenhum resultado; comunicação do produto publicado.
- **Correção proposta:** Roberto decide se o rótulo dos casos públicos fica, com uma exceção escrita no contrato, ou se muda para um texto neutro (por exemplo, "Reconhecimento público da companhia").
- **Situação: feito (30/11/2026, portão 2b, `ba53d91`).** O texto exibido passou a PT "Irregularidade admitida pela companhia" e EN "Irregularity admitted by the company", também na frase do modo demonstração e no contrato (PT e EN). O identificador `fraude_confirmada` ficou, porque está no gabarito do estudo 1 (`data/gabarito_casos.csv`), que não muda e a que os registros do estudo 2 remetem; o contrato diz que é um código interno, nunca exibido. Testes de regras e de tela atualizados; a demonstração não foi publicada.
- **Complemento, gravidade BAIXA (30/11/2026, decisão de Roberto, `b4d8446`):** a mesma expressão restava na ficha do motor, gerada por `chiocca/v2/ficha_do_motor.py` e linkada pela página "Como o motor foi testado" (`docs/ficha-do-motor.md` e `docs/en/engine-card.md`), e em duas docstrings de `chiocca/v2/api.py`; a passada 2 não a pegou. A troca é a mesma, com os dois documentos regerados, e o teste de regras do site confere agora também os documentos gerados que o produto linka. Os trechos literais de documentos públicos, como o assunto de um fato relevante citado num exemplo, são dado citado, não texto do produto, e ficam fora da regra.
- **Estudos congelados afetados:** nenhum.

### BR-03 · Estudo 1 sem reprodução ao vivo neste ambiente

- **Classificação:** ENGINEERING WEAKNESS.
- **Onde:** `resultados/sinais_empresa_ano.csv` e `data/armazem/` ausentes; sete testes pulam por falta de dados (`tests/test_v2_motor_v2.py:256`, `test_v2_estudo2_script.py:463`, `test_v2_armazem.py:194`, `test_v2_investigacao.py:95` e `230`, `test_v2_demonstracao_estatica.py:123`, `test_v2_leitor_f1_2.py:309`).
- **Descrição:** o invariante (9.474 empresa-anos iguais, `docs/motor_v2_invariante.json`, commit `e6d308b`) e a descrição do v2 dentro da amostra só são conferidos pelos JSON gravados; refazer exige montar a base e o armazém de 2010 a 2023.
- **Impacto:** a reprodução depende de quem tem os dados; o CI nunca roda esses testes.
- **Correção proposta:** um job manual, fora do CI, que monta a base de 2010 a 2023 e roda os testes que pulam, com o relatório job por job.
- **Situação: job escrito e testado, não acionado (30/11/2026, portão 2b, `770bf67`).** `.github/workflows/reproducao-manual.yml`: só `workflow_dispatch`, só 2010 a 2023 (nenhum arquivo de 2024 em diante baixado; guarda que falha), sem artefato, log só agregado, testes teste por teste sem traceback, e a contagem do BR-12. Ficam fora três testes que dependem do FRE e do índice do IPE de 2024. O job confere a consistência com os arquivos baixados no dia; nove arquivos locais de 2022 e 2023 já diferem do manifesto (a CVM regera os arquivos), e o passo de conferência lista o que diferir no runner.
- **Situação: executado quatro vezes (30/11/2026, 01/12/2026 e 07/12/2026).**
  - **1ª execução** (run 14, `78e9ac2`, na main): a base, os sinais e a amostra registrada foram refeitos (6.938 empresa-anos não financeiras e 517 financeiras, as do estudo 1); 60 arquivos baixados, 51 iguais ao manifesto e 9 diferentes (os de 2022 e 2023 que a CVM regera); 693 testes passaram, 8 pularam e 3 falharam: os dois exemplos de 30/04/2022 e a auditoria do assunto, que pedia o índice do IPE de 2024, ainda fora do pedido.
  - **2ª execução** (run 15, `ad46700`, no branch, com o FRE e o índice do IPE de 2024 pelo lacre, a demonstração conferida pelo manifesto do gh-pages e o diagnóstico dos exemplos): os 19 passos antes dos testes passaram, com as mesmas tabelas de montagem e de sinais da 1ª; 62 arquivos baixados, 52 iguais ao manifesto e 10 diferentes (os 9 de antes e o FRE de 2024, que a CVM também regera); a guarda do lacre não achou nada fora dele (no FRE de 2024, 1.897 das 5.115 versões foram recebidas depois de 31/12/2024 e ficam no arquivo, sem uso pelo produto); a demonstração pública (1.299 arquivos, 267 investigações) e os 96 documentos do leitor, sem falha. Nos testes, 757 passaram, 6 pularam (sem dado fora do Git, sinal de fase futura ou sem o `yaml`) e 5 falharam: os quatro exemplos da Americanas e a amostra da demonstração real. Os testes que pulavam por falta de dados passaram, entre eles o invariante do v2 sobre os sinais do estudo 1, a lista de 2023 igual à do estudo 1, o invariante do armazém e a auditoria do assunto, que falhou na 1ª.
  - **Causa das 5 falhas: externa, sem diferença de número.** O diagnóstico mostra que os quatro exemplos diferem só em `leitura_documental.documento.notas` e `leitura_documental.documento.relatorio`, nos campos `baixado_em_utc` (a hora do download, que muda a cada execução) e `url` (o link da CVM, que leva um `Hash=` gerado a cada acesso); o SHA-256, o tamanho e as páginas dos documentos não diferem, e nenhum número da investigação muda. As três entradas da amostra da demonstração também trazem a leitura documental; o diagnóstico não cobre a amostra, e a causa provável, não confirmada, é a mesma (aqui, com os documentos do cache original, o teste passa). Nenhuma falha vem do FRE de 2024.
  - **Correção proposta, para Roberto decidir:** comparar os exemplos e a amostra sem os dois campos de procedência do download (a hora e o `Hash=` do link), mantendo o SHA-256 do documento, e estender o diagnóstico à amostra da demonstração.
  - **Correção aplicada (30/11/2026, aprovada por Roberto):** nos testes dos quatro exemplos da Americanas e da amostra da demonstração, a comparação passou a ignorar só dois campos: `baixado_em_utc` (a hora do download dos documentos do leitor, que muda a cada execução) e o parâmetro `Hash=` do link da CVM (gerado a cada acesso), tirado só ele, com o resto do link ainda comparado. O SHA-256, o tamanho e as páginas de cada documento e todos os números continuam conferidos. A normalização fica só na comparação (`reproducao_manual.sem_campos_volateis`); os exemplos versionados e os arquivos gerados não mudam. O diagnóstico do job cobre agora também a amostra da demonstração, com só os nomes dos campos que diferem, antes e depois de ignorar os dois campos, sem valores e sem identificar a companhia. O FRE de 2024 regerado pela CVM fica anotado como causa externa sem efeito. A terceira execução, que Roberto aciona pelo branch, fecha o BR-03 como resolvido se passar inteira.
  - **3ª execução** (run 16, `d05a81b`, no branch, 01/12/2026): os 19 passos antes dos testes passaram, com as mesmas tabelas de montagem e de sinais (6.938 empresa-anos não financeiras e 517 financeiras); 62 arquivos baixados, 52 iguais ao manifesto e 10 diferentes (os mesmos da 2ª); a guarda do lacre não achou nada fora dele; a demonstração pública (1.299 arquivos, 267 investigações) e os 96 documentos do leitor, sem falha; a contagem do BR-12, igual às anteriores. O diagnóstico mostra os quatro exemplos e as três entradas da amostra da demonstração iguais aos guardados depois de ignorar os dois campos voláteis. Nos testes, 819 passaram, 6 pularam (os mesmos motivos da 2ª) e 1 falhou: `test_amostra_da_demonstracao_real_igual_a_api`. Os quatro exemplos da Americanas passaram, e seis dos sete testes que pulavam por falta de dados passaram; o sétimo é o que falhou.
  - **Causa da falha: os PDFs publicados são anteriores a uma mudança aprovada do PDF, sem diferença de número.** No teste, a comparação dos JSON da amostra passou; falhou a comparação byte a byte do PDF guardado na demonstração com o PDF gerado agora do mesmo JSON guardado, em duas das três entradas (na 2ª execução, o teste parava antes, nos JSON). Conferido neste ambiente, sem dado da CVM: com o código de `3b54353`, que gerou a demonstração publicada em 13/11/2026, e com o anterior a `038fd2d`, os seis PDFs da amostra (três entradas, PT e EN) saem iguais byte a byte aos guardados; com `038fd2d` (BR-02: o assunto dos fatos relevantes entre aspas, como citação do documento, no PDF), os das entradas 1 e 3, que têm fatos relevantes, mudam. As republicações seguintes da demonstração reaproveitaram as investigações sem regenerar, e a republicação oficial ficou para depois do merge do PR (decisão de Roberto); por isso os PDFs publicados ainda não trazem as aspas.
  - **Correção proposta, para Roberto decidir:** manter o teste como está (ele acusa, corretamente, que os PDFs publicados não são os que o código atual gera) e acionar a 4ª execução depois da republicação oficial da demonstração, que regera os PDFs com o código atual. Se a 4ª passar inteira, o BR-03 fecha como resolvido, com o FRE de 2024 regerado pela CVM anotado como causa externa sem efeito.
  - **4ª execução** (run 17, `903e782`, na main, 07/12/2026, depois da republicação oficial da demonstração, gh-pages `00231b9`): os 19 passos antes dos testes passaram, com as mesmas tabelas de montagem, do ENET e de sinais da 3ª (6.938 empresa-anos não financeiras e 517 financeiras); 62 arquivos baixados, 52 iguais ao manifesto e 10 diferentes (os mesmos da 2ª e da 3ª); a guarda do lacre não achou nada fora dele (no FRE de 2024, as mesmas 1.897 de 5.115 versões recebidas depois de 31/12/2024, sem uso pelo produto); a demonstração pública (1.299 arquivos, 267 investigações) e os 96 documentos do leitor, sem falha; a contagem do BR-12, igual às anteriores. O diagnóstico mostra os quatro exemplos e as três entradas da amostra da demonstração iguais aos guardados depois de ignorar os dois campos voláteis. Nos testes, 821 passaram, 6 pularam (os mesmos motivos da 2ª e da 3ª) e nenhum falhou; os sete testes que pulavam por falta de dados passaram, entre eles `test_amostra_da_demonstracao_real_igual_a_api`, que falhou na 3ª.
- **Situação: fechado, resolvido (07/12/2026), pela 4ª execução (run 17, `903e782`, na main), que passou inteira.** O FRE de 2024 regerado pela CVM fica anotado como causa externa sem efeito. O CI automático continua sem os dados do estudo 1, e os sete testes seguem pulando nele; a reprodução fica com o job manual, que continua no repositório.

### BR-18 · As tabelas do ENET usadas pelo estudo 1 em 07/11/2026 nunca foram guardadas

- **Classificação:** ENGINEERING WEAKNESS. Gravidade MÉDIA, decisão de Roberto de 15/12/2026: nenhum número registrado muda, mas a reprodução do estudo 1 a partir de cópias guardadas fica afetada.
- **Onde:** a conferência de reprodução do estudo 1 pedida por Roberto em 15/12/2026 ([`reproducao-estudo-1.md`](reproducao-estudo-1.md) e `docs/auditoria/reproducao_estudo_1.json`); o branch `dados-brutos` (commit `939c2fb`).
- **Descrição e evidência:**
  - Em 15/12/2026, a conferência montou a base de 2010 a 2023 com o código congelado do estudo 1 (`891d599`), sobre as entradas escritas antes de rodar: as cópias iguais às de 07/11/2026 e, no lugar das perdidas, as de 23/11/2026. A montagem saiu com as mesmas empresa-anos por exercício do estudo 1 (de 663 em 2010 a 733 em 2023) e pediu 364 versões do ENET, as versões da época que os dados abertos não trazem.
  - Só 154 dessas 364 estão no `dados-brutos` (cópias de 23/11/2026 e 24/11/2026). As outras 210 não estão em lugar nenhum guardado: nem no `dados-brutos`, nem no `estudo-2-dados`, nem no cache deste ambiente. Faltam, por exercício: 6 de 53 em 2010, 14 de 42 em 2011, 9 de 23 em 2012, 10 de 21 em 2013, 6 de 13 em 2014, 15 de 21 em 2015, todas de 2016 a 2021 (22, 20, 18, 19, 15 e 22), 17 de 46 em 2022 e 17 de 29 em 2023.
  - As tabelas do ENET baixadas em 07/11/2026 nunca tiveram SHA-256 registrado: o manifesto daquele dia (`data/manifesto_brutos.csv`) só tem arquivos de dados abertos. As execuções do job manual do BR-03 baixavam tudo no dia, sem guardar.
  - A trava dos dados brutos de 14/12/2026 olhava só os SHA-256 citados no repositório; as tabelas do ENET não tinham SHA-256 citado em lugar nenhum, e por isso a trava não as via. Foi assim que as 210 escaparam.
  - Busca das cópias de 07/11/2026, em 15/12/2026, pedida por Roberto (curta e sem insistir), para as entradas perdidas que o estudo 1 e o leitor usam (DFP e FCA de 2022 e 2023, o cadastro e o FRE de 2022 a 2024), pelo SHA-256 registrado: o Internet Archive (web.archive.org) não foi alcançado deste ambiente (a conexão foi recusada); no Kaggle, nenhuma base pública tem esses arquivos com os mesmos nomes e tamanhos; no GitHub, a busca de código deste ambiente só alcança o repositório do projeto, e a de repositórios achou três nomes parecidos, que a sessão não tem permissão de abrir; uma busca na web pelo SHA-256 da DFP de 2022 não achou nada. Nenhuma cópia foi recuperada e nada foi baixado. A CVM regera esses arquivos (o FCA de 2022 baixado em 08/12/2026 tem o mesmo tamanho do de 07/11/2026 e outro SHA-256), e só uma cópia baixada na mesma janela teria os mesmos bytes. As cópias lacradas (DFP e FCA de 2024 a 2026) não foram procuradas.
  - A conferência parou antes dos sinais, como manda a regra escrita antes de rodar (o código congelado não baixa nada). Nenhum sinal foi calculado e nenhum número foi comparado. Foram duas tentativas, as duas em 15/12/2026 e as duas paradas no mesmo ponto, com o mesmo log da montagem e a mesma lista: a primeira, com o código do commit `56cedb2`, parava sem gravar; a segunda, numa pasta nova, com o código do commit deste registro, grava a parada e a lista no JSON.
- **Impacto:** até a correção, o estudo 1 não podia ser refeito só com as cópias guardadas. Nenhum número registrado muda, e o estudo 1 continua como foi registrado. O BR-03 continua fechado: ele refez o estudo 1 com os dados baixados no dia de cada execução, não com cópias guardadas. O BR-EXP-001 ficou parado até esta conferência bater, porque a conferência dele com o resultado regerado depende desta (item 5 do pedido de 15/12/2026).
- **Como verificar:** a lista das 210 versões está em `docs/auditoria/reproducao_estudo_1.json` (`resultado.parou.faltam`); `python -m pytest tests/test_reproducao_estudo_1.py` confere o JSON e os documentos; `python -m pytest tests/test_enet_guardado.py tests/test_inventario_dados_brutos.py` confere o download guardado e a trava do ENET.
- **Correção (decisão de Roberto de 15/12/2026):**
  - procurar as cópias de 07/11/2026 antes de baixar (feito, acima: nenhuma achada);
  - baixar as 210 versões (exercícios até 2023, versões até o corte de cada exercício), guardar no `dados-brutos` no mesmo dia, antes de usar, e rodar a conferência de novo numa pasta nova, com a mesma regra e uma emenda escrita antes, em commit próprio. Essa segunda tentativa mostra se as cópias guardadas hoje reproduzem cada número registrado do estudo 1, e não que as cópias de 07/11/2026 reproduziriam;
  - todo download do ENET passa a ter SHA-256 registrado e ser guardado no `dados-brutos` no mesmo dia, antes de ser usado, e a trava passa a cobrir os documentos do ENET, com teste.
- **Feito no commit deste registro:** o download guardado do ENET (`python -m chiocca.enet_guardado`), que baixa pelo leitor congelado (tabelas) ou pelo leitor registrado (notas e relatório do auditor), grava na pasta do dia de uma cópia de trabalho do `dados-brutos` (o PDF das notas no `chiocca-dados-privados`), acrescenta a linha no manifesto do branch e no manifesto versionado `data/enet_manifesto.csv`, e só depois copia para o cache de uso. A trava (`chiocca/inventario_dados_brutos.py`) confere cada linha desse manifesto com o do `dados-brutos` (mesmo caminho, SHA-256, bytes e hora; a pasta e a entrada no branch no dia do download) e confere que, fora do código registrado, só as rotas da lista fixa `ROTAS_DO_ENET`, que só diminui, chamam o download do ENET. Os testes estão em `tests/test_enet_guardado.py`. O comando de [como reproduzir](../como-reproduzir.md) passou a usar o download guardado.
- **Feito depois, em 15/12/2026:** as 210 versões foram baixadas por `python -m chiocca.enet_guardado` e guardadas no `dados-brutos` no mesmo dia, antes de qualquer uso (commit `ebda3ff` do branch), com o SHA-256 de cada uma em `data/enet_manifesto.csv`. O download foi interrompido uma vez, em 86 de 210, por um reinício do ambiente, e retomado no mesmo dia; as 86 já guardadas foram conferidas pelo SHA-256 e não foram baixadas de novo.
- **Resultado da segunda execução (15/12/2026):** com a emenda escrita e enviada antes, em commit próprio (`96a71a4`), a conferência rodou de novo numa pasta nova e bateu em tudo: as 3.884 folhas comparadas de `docs/resultados_numeros.json`, inclusive os acertos, saíram iguais ([conferência](reproducao-estudo-1.md)). Isso mostra que as cópias guardadas hoje reproduzem cada número registrado do estudo 1, e não que as cópias de 07/11/2026 reproduziriam. O resultado empresa a empresa regerado (SHA-256 `c79867082585e57b288b20a991f77fda7b898422c581d27e74b0ea5e4b84e9b1`) está guardado no `chiocca-dados-privados` (commit `f006e91`) e no [inventário](inventario-dados-brutos.md).
- **Pontos abertos, para Roberto decidir:** duas rotas da lista baixam do ENET sem guardar no `dados-brutos`: a busca do armazém (`python -m chiocca.v2.buscar_enet`, comando local e passo do job manual) e o job manual do BR-03 no Actions, que roda os downloads do código registrado (`python -m chiocca.enet` e o `baixar` do leitor) no runner e guarda o que baixou como artefato do Actions. O código registrado não muda, e o `python -m chiocca.enet` continua existindo; fora do job manual, o caminho é o download guardado.
- **Feito depois (mudança c do [mapa dos arquivos](../mapa-dos-arquivos.md), decisão de Roberto de 15/12/2026):** a busca do armazém (`python -m chiocca.v2.buscar_enet`) passa pelo download guardado: a tabela e a escala da página são guardadas no `dados-brutos` antes do uso, e uma versão já guardada só é copiada para o cache, com o SHA-256 conferido. O job manual do BR-03 só tem permissão de leitura e não usa segredo, por isso não baixa mais tabela do ENET: os passos `enet` e `buscar_enet` copiam as tabelas guardadas, lidas do branch `dados-brutos` só para leitura e sem credencial guardada, e falham contando as versões que faltam, que são guardadas fora do job antes de rodar de novo. A busca saiu da lista de rotas do ENET, que ficou com cinco. Correção do ponto aberto acima: o job nunca guardou artefato do Actions (o workflow não tem upload, e um teste confere); o que ele baixava ficava só no runner, apagado no fim. Continua aberto o passo do leitor do job, que baixa os documentos do leitor no runner sem guardar: os PDFs iriam para o `chiocca-dados-privados`, que o job não alcança sem segredo.
- **Situação:** aberto; a correção decidida por Roberto foi feita em 15/12/2026, e o fechamento fica para a decisão dele sobre os pontos abertos.
- **Estudos congelados afetados:** nenhum arquivo muda.

## Gravidade BAIXA

### BR-04 · Regras de cálculo só no catálogo ou no docstring

- **Classificação:** DOCUMENTATION GAP.
- **Itens (achados pela conferência independente):** a fórmula dos oito componentes do M-score (o pré-registro remete ao catálogo); o lucro que não vira caixa sobre o ativo médio (o estudo 1 cita o sinal sem fórmula); o grupo com uma empresa-ano só no Benford (faixa 0, sem padronização); "contém deprecia" sem diferenciar maiúsculas e acentos; a escala da DVA convertida para reais.
- **Impacto:** nenhum: o código bate com o catálogo e com os exemplos à mão, que fixavam essas regras antes do código.
- **Correção proposta:** citar o catálogo e os exemplos à mão como parte das regras nos próximos pré-registros.
- **Situação:** aceito por Roberto como prática dos próximos pré-registros (30/11/2026); nada muda agora.

### BR-05 · Confirmação da frase da seção 12 do pré-registro do v2

- **Classificação:** DOCUMENTATION GAP.
- **Onde:** `docs/pre-registro-motor-v2.md`, seção 12 ("Roberto leu o texto inteiro…"), escrita no commit de registro `313c52d`.
- **Descrição:** a frase foi escrita no registro; a confirmação de Roberto, que veio depois, não aparece no repositório.
- **Correção proposta:** uma linha no plano do v2 com a data da confirmação (o texto registrado não muda).
- **Situação: feito (30/11/2026, `50d73ab`).** A linha está no plano do v2, em PT e EN.

### BR-12 · A conta da depreciação da DVA escolhida coluna por coluna

- **Classificação:** DOCUMENTATION GAP; gravidade BAIXA pela evidência disponível, **não verificada neste ambiente** (sem a base brasileira, BR-03).
- **Onde:** `chiocca/v2/motor_v2/dva.py`, `depreciacao`, linhas 58 a 64 (congelado no registro do v2): a ordem de preferência 7.04.01, 7.05.01 e 7.07.01 é aplicada separadamente em t (ÚLTIMO) e em t-1 (PENÚLTIMO).
- **Descrição:** o pré-registro do v2 (seção 3.1) diz "a conta 7.04.01, 7.05.01 ou 7.07.01 cujo nome contém 'deprecia', nessa ordem de preferência, do mesmo tipo e da mesma DFP, nas colunas de t e t-1", o que se lê melhor como uma conta só para as duas colunas. O docstring diz que a escolha por coluna segue as descrições sem rótulo; o texto não diz isso.
- **Impacto:** as duas colunas de uma conta da DFP vêm da mesma linha do plano de contas, com o mesmo código e o mesmo nome; as duas escolhas só divergem se a conta preferida faltar numa coluna e outra candidata existir nela. Se isso acontecer, o DEPI pela DVA do v2 muda naquela empresa-ano. Não contado: exige a base de 2010 a 2023, que não está aqui, e a lista do v2 de 2024 e 2025 é lacrada.
- **Correção proposta:** uma contagem, sem rótulo e só de 2010 a 2023, das empresa-anos do DEPI pela DVA com contas diferentes em t e t-1, no job manual de BR-03; até lá, só registrar.
- **Situação:** a contagem está no job (`chiocca/v2/motor_v2_br12.py`), que Roberto aciona; sem leitura antes do resultado dela.
- **Situação: fechado, NO ISSUE IDENTIFIED (30/11/2026).** A contagem rodou nas duas execuções do job do BR-03, com o mesmo resultado: 1.272 empresa-anos candidatas ao DEPI pela DVA, 1.252 com a DVA em t e em t-1 e 0 com contas diferentes nas duas colunas. A escolha coluna por coluna não mudou nenhuma empresa-ano de 2010 a 2023. O texto registrado do pré-registro não muda; a nota do docstring basta.

### BR-13 · Rótulo prospectivo do v2 pela data, sem a hora

- **Classificação:** DOCUMENTATION GAP, BAIXA.
- **Onde:** `chiocca/v2/motor_v2/avaliacao.py`, `prospectiva`, linha 173: a empresa-ano de 2025 é prospectiva se a primeira entrega da DFP de 2026 é estritamente depois do dia do commit da lista do v2.
- **Descrição:** a emenda 5 do estudo 2 (item 8) diz "posterior ao commit"; o `DT_RECEB` é uma data, sem hora, e o código trata a entrega no próprio dia do commit como não prospectiva (a leitura conservadora). A granularidade não está escrita.
- **Impacto:** nenhum esperado: o commit da lista do v2 é de 23/11/2026, e as DFP de 2026 saem em 2027 (só um exercício que termina antes de novembro poderia ter a DFP no mesmo dia). A avaliação ainda não rodou, e o índice da DFP de 2026 não foi lido.
- **Correção proposta:** só registrar; se Roberto quiser, a leitura pode ser fixada antes da avaliação de 2027.
- **Situação: leitura fixada (30/11/2026, `bdbb839`),** numa nota datada nas notas para o relatório da avaliação secundária (plano do v2, PT e EN), antes de qualquer leitura do índice da DFP de 2026: "posterior ao commit" se lê por dia, e a entrega no próprio dia 23/11/2026 não é prospectiva, como o código congelado faz. Não é emenda.

### BR-14 · A DVA do v2 fora da regra das contas repetidas (emenda 8)

- **Classificação:** DOCUMENTATION GAP; NO ISSUE IDENTIFIED de 2010 a 2023, pela contagem de 09/12/2026; gravidade BAIXA proposta de novo (era MÉDIA).
- **Onde:** `chiocca/v2/motor_v2/dva.py`, congelado no registro do v2: `le` (linhas 42 a 53) lê os arquivos da DVA direto do zip da DFP, sem passar por `chiocca.base.como_era`; `depreciacao` (linha 64) fica com a primeira linha de cada empresa-ano, tipo, versão e coluna (`sort_values("preferencia", kind="stable").drop_duplicates([*CHAVE, "ordem"])`), sem comparar valores. O docstring (linha 9) escreve a regra: "Se a mesma conta e coluna aparecem mais de uma vez, vale a primeira linha do arquivo". Chamada em `chiocca/v2/motor_v2/lista.py`, linha 116, e usada por `motor.aplica_depi_dva`.
- **Descrição:** pela emenda 8 do estudo 1 (`docs/base.md`), a conta repetida na mesma demonstração fica uma se os valores são iguais e deixa a empresa-ano não calculável se são diferentes. BPA, BPP, DRE e DFC passam por essa regra em `base._deduplica`; a DVA, que só o v2 lê, não passa. O pré-registro do v2 (seção 3.1) não trata do caso; a regra da primeira linha está só no docstring do código congelado.
- **Leitura do código (09/12/2026, pedida por Roberto):** com a mesma conta da DVA mais de uma vez na mesma demonstração, `dva.le` não trata o caso: junta as linhas dos arquivos consolidado e individual do zip, na ordem do arquivo, sem somar, deduplicar nem dar erro. `dva.depreciacao` separa as linhas das contas 7.04.01, 7.05.01 e 7.07.01 com "deprecia" no nome, nas colunas ÚLTIMO e PENÚLTIMO, ordena pela preferência das contas com uma ordenação estável, que mantém a ordem do arquivo dentro de cada conta, e fica com uma linha por empresa-ano, tipo, versão e coluna: **pega a primeira linha, na ordem do arquivo, da conta preferida presente**, em módulo. Não soma, não pega a última e não dá erro; as linhas das contas menos preferidas não entram. Conferido com dados sintéticos em `tests/test_v2_motor_v2_br14_br15.py`: com a conta repetida com -10 e -12, nessa ordem, a depreciação é 10 (nem a soma, 22, nem a última, 12); com a ordem trocada, 12.
- **Contagem (09/12/2026, só leitura e contagem, pedida por Roberto, feita aqui e não no job do BR-03):** `python -m chiocca.v2.motor_v2_br14_br15`, com a saída em `docs/auditoria/contagem_br14_br15.json`. A DVA não está no armazém, que guarda BPA, BPP, DRE e as duas DFCs: é lida pelo leitor congelado (`dva.le`), e a contagem usa as linhas que `dva.depreciacao` lê. Empresa-ano é o código CVM no exercício, com consolidado e individual juntos; repetição é a mesma conta e coluna mais de uma vez no mesmo tipo e versão. A contagem cobre todas as empresa-anos com essas contas na DVA, um conjunto maior que o das candidatas ao DEPI pela DVA: sem caso no maior, não há caso no menor. Exercícios de 2010 a 2023, com o lacre (`garantir_liberado`) e só as versões entregues até 31/12/2024, pelo filtro do armazém (a data de recebimento no índice da DFP do mesmo zip). Cada zip foi conferido pelo SHA-256 antes de ser lido. De 2010 a 2021, são os bytes do lacre do v2 (o manifesto do BR-03, `data/manifesto_brutos.csv`). Em 2022 e 2023, os bytes do lacre não estão aqui (a CVM regerou os arquivos, como registrado no BR-03): a contagem foi feita nas cópias de 23/11/2026, com o SHA-256 registrado no JSON, e nas de 08/12/2026, conferidas pelo manifesto `data/mudanca5_manifesto.csv`; elas não são os bytes do lacre, e as duas deram a mesma contagem. Máscara de "menos de 5"; sem nome, CNPJ, código nem valor. Nenhum arquivo de 2024 em diante foi aberto, nenhum escore, alerta ou lista foi calculado, e nada do estudo 2 rodou.

| Exercício | Arquivos | Empresas-anos com a DVA lida | Com repetição só de valores iguais | Com repetição de valores diferentes | Com valores diferentes na conta escolhida |
|---|---|---:|---:|---:|---:|
| 2010 | bytes do lacre do v2 (manifesto do BR-03) | 662 | 0 | 0 | 0 |
| 2011 | bytes do lacre do v2 (manifesto do BR-03) | 678 | 0 | 0 | 0 |
| 2012 | bytes do lacre do v2 (manifesto do BR-03) | 660 | 0 | 0 | 0 |
| 2013 | bytes do lacre do v2 (manifesto do BR-03) | 648 | 0 | 0 | 0 |
| 2014 | bytes do lacre do v2 (manifesto do BR-03) | 650 | 0 | 0 | 0 |
| 2015 | bytes do lacre do v2 (manifesto do BR-03) | 633 | 0 | 0 | 0 |
| 2016 | bytes do lacre do v2 (manifesto do BR-03) | 624 | 0 | 0 | 0 |
| 2017 | bytes do lacre do v2 (manifesto do BR-03) | 631 | 0 | 0 | 0 |
| 2018 | bytes do lacre do v2 (manifesto do BR-03) | 627 | 0 | 0 | 0 |
| 2019 | bytes do lacre do v2 (manifesto do BR-03) | 668 | 0 | 0 | 0 |
| 2020 | bytes do lacre do v2 (manifesto do BR-03) | 729 | 0 | 0 | 0 |
| 2021 | bytes do lacre do v2 (manifesto do BR-03) | 766 | menos de 5 | 0 | 0 |
| 2022 | cópias de 23/11/2026 e de 08/12/2026, não os bytes do lacre (a mesma contagem nas duas) | 729 | 11 | 0 | 0 |
| 2023 | cópias de 23/11/2026 e de 08/12/2026, não os bytes do lacre (a mesma contagem nas duas) | 718 | 20 | 0 | 0 |

- **Resultado:** nenhuma empresa-ano de 2010 a 2023 tem a conta da DVA repetida na mesma coluna com valores diferentes. As repetições só de valores iguais aparecem a partir de 2021 e crescem em 2022 e 2023; nelas, a primeira linha tem o valor das outras, e a depreciação sai a mesma pela emenda 8 e pelo código. A contagem de 2022 e 2023 não foi feita nos bytes do lacre, que não estão aqui, e as duas cópias disponíveis, a de 23/11/2026 e a de 08/12/2026, deram o mesmo resultado.
- **Impacto:** o caso que mudaria um número é o da conta escolhida repetida na mesma coluna com valores diferentes numa empresa-ano do DEPI pela DVA (não financeiras do plano não financeiro, versão dos dados abertos, DEPI do v1 não calculável): pela emenda 8, a depreciação da DVA ficaria não calculável e o DEPI ficaria como no v1; pelo código, entra o primeiro valor, e o M-score do v2 pode ser outro. O código congelado não desvia do texto registrado do v2, que não trata do caso: a diferença é entre duas regras do projeto. De 2010 a 2023, nos arquivos e nas versões contados, o caso não ocorre. Os exercícios de 2024 e 2025, os da lista lacrada do v2, não são lidos, e o caso não está medido neles.
- **Gravidade proposta de novo: BAIXA (era MÉDIA).** Pelo critério de Roberto (ALTA se a leitura soma as repetidas e há ao menos um caso no universo do v2), não é ALTA: a leitura não soma, fica com a primeira linha, e nenhum caso de valores diferentes apareceu de 2010 a 2023. Fica a lacuna de documentação: a regra da primeira linha está só no docstring do código congelado, não no pré-registro do v2.
- **Como verificar:** `sed -n 1,10p chiocca/v2/motor_v2/dva.py` e `sed -n 56,64p chiocca/v2/motor_v2/dva.py`; `python -m pytest tests/test_v2_motor_v2_br14_br15.py`, que confere a leitura com dados sintéticos e os números desta seção e da do BR-15 com o JSON; com os zips de 2010 a 2023, `python -m chiocca.v2.motor_v2_br14_br15`.
- **Correção proposta:** nada muda no código congelado, na lista lacrada nem em arquivo registrado, e nenhum recálculo de lista é proposto. A forma de tratar o efeito na avaliação do braço do v2 fica para uma decisão de Roberto antes de 31/05/2027.
- **Situação:** gravidade BAIXA aceita por Roberto (09/12/2026). A lacuna de documentação da regra da primeira linha fica registrada neste achado, sem mudança no código congelado. Aberto só até a decisão de Roberto sobre o tratamento na avaliação do braço do v2, antes de 31/05/2027.
- **Estudos congelados afetados:** nenhum arquivo muda.

### BR-15 · As duas DFCs numa chave só, depois da regra das contas repetidas

- **Classificação:** NO ISSUE IDENTIFIED de 2010 a 2023, pela contagem de 09/12/2026; gravidade BAIXA proposta de novo (a mesma de antes, agora contada).
- **Onde:** `chiocca/v2/comparativo.py`, `_coluna` (linhas 57 a 60), congelado no registro do v2 (conjunto da avaliação) e no do estudo 2 (conjunto da secundária): `DFC_MI` e `DFC_MD` viram `DFC`, e `drop_duplicates(["dem", "cd_conta"])` fica com a primeira linha de cada código, sem comparar valores. Usada por `chiocca/v2/estudo2/secundaria.py`, `republicacoes` (linha 83), na versão usada de t e na de t+1. No mesmo caso, `chiocca/v2/motor_v2/benford.py`, `contagens` (linhas 42 a 60), conta os números das duas DFCs.
- **Descrição:** a emenda 8 compara contas da mesma demonstração (`base._deduplica`, com a chave demonstração, coluna e código), e `DFC_MI` e `DFC_MD` são demonstrações diferentes. Se a versão usada dos dados abertos tiver as duas DFCs (`cvm.Fontes.contas_abertas` junta, por empresa-ano e tipo, as linhas de todos os arquivos), elas passam pela regra e, no comparativo, viram uma chave só, em que vale a DFC pelo método indireto, lida antes. O caso fica fora da regra por construção, não por um erro dela.
- **Leitura do código (09/12/2026, pedida por Roberto):** `cvm.Fontes.contas_abertas` lê os arquivos na ordem BPA, BPP, DRE, `DFC_MI` e `DFC_MD`. Em `comparativo._coluna`, as duas DFCs viram a chave `DFC`, e `drop_duplicates(["dem", "cd_conta"])` **pega a primeira linha** de cada código, a da `DFC_MI`: não soma, não compara valores e não dá erro, e a linha da `DFC_MD` com o mesmo código fica de fora. No caminho do Benford (`motor.aplica_benford`, que chama `benford.contagens`), **os números das duas DFCs entram juntos** na contagem dos primeiros dígitos e no desvio da empresa-ano: nada é escolhido, não há erro, e a mesma conta nas duas conta duas vezes. Dentro de cada DFC, a conta repetida já passou pela emenda 8 em `base.como_era`. No ENET, a DFC vem numa demonstração só, a que `base.como_era` dá um método, e o caso não existe. Conferido com dados sintéticos em `tests/test_v2_motor_v2_br14_br15.py`: com a conta 6.01 em 100 na `DFC_MI` e em 200 na `DFC_MD`, o comparativo fica com 100, e o Benford conta 2 números.
- **Contagem (09/12/2026, só leitura e contagem):** no mesmo script do BR-14, com os mesmos arquivos, o mesmo lacre e o mesmo filtro de versões, nas contas lidas por `cvm.Fontes.contas_abertas`, a leitura com que o armazém é montado: em cada exercício de 2010 a 2023, e nas duas cópias de 2022 e 2023, nenhuma empresa-ano tem as duas DFCs na mesma versão e tipo, e nenhuma tem a mesma conta nas duas. A conferência no armazém da mudança 5 (`data/armazem_mudanca5`, 2010 a 2023, montado com o lacre e o mesmo filtro de data) dá o mesmo: das 9.435 empresa-anos com DFC nos dados abertos e das 139 com DFC do ENET, nenhuma tem as duas DFCs na mesma versão e tipo.
- **Impacto:** no cálculo dos sinais das não financeiras do plano não financeiro, `variaveis.metodo_dfc` (linhas 137 a 141) para o cálculo com erro quando a empresa-ano tem as duas DFCs. Ficam sem essa barreira as financeiras (o Benford do v2) e a versão de t+1 na republicação da secundária do estudo 2, que ainda não rodou. Na secundária, só contam as diferenças destacadas, do grupo (a), e, da DFC, só o total 6.01, que é o mesmo pelos dois métodos numa demonstração coerente. No Benford, os números das duas DFCs mudariam a contagem e o desvio da empresa-ano. De 2010 a 2023, o caso não ocorre, nem nas financeiras. Os exercícios de 2024 em diante, os da lista lacrada do v2 e os da avaliação do estudo 2, não são lidos, e o caso não está medido neles.
- **Gravidade proposta de novo: BAIXA (a mesma).** Pelo critério de Roberto, o caminho do Benford soma as duas DFCs na contagem, e um caso no universo do v2 faria a gravidade proposta subir para ALTA; nenhum caso apareceu de 2010 a 2023, e o ENET traz uma DFC só por documento.
- **Como verificar:** `sed -n 57,60p chiocca/v2/comparativo.py` e `sed -n 42,60p chiocca/v2/motor_v2/benford.py`; o teste e o script do BR-14.
- **Correção proposta:** nada muda no código congelado, na lista lacrada nem em arquivo registrado, e nenhum recálculo de lista é proposto. O tratamento na avaliação do braço do v2, se houver algum, fica para a mesma decisão de Roberto do BR-14, antes de 31/05/2027.
- **Situação:** gravidade BAIXA aceita por Roberto (09/12/2026), sem mudança no código congelado. Aberto só até a mesma decisão do BR-14, antes de 31/05/2027.
- **Estudos congelados afetados:** nenhum arquivo muda.

### BR-06 · Produção

- **Classificação:** ENGINEERING WEAKNESS.
- **Descrição:** API só local, sem autenticação nem limite de pedidos; quase nenhum log; sem backup além dos manifestos; deploy da API adiado (decisão registrada).
- **Correção proposta:** só quando o deploy for decidido (confirmado por Roberto em 30/11/2026).

### BR-17 · A exploração do número de empregados fora de um leitor com o lacre

- **Classificação:** CONFIRMED TEMPORAL INTEGRITY PROBLEM, de procedimento, sem efeito em número. É uma quebra de procedimento do lacre.
- **Onde:** os scripts de rascunho da verificação do número de empregados (item 5 do pedido de Roberto de 14/12/2026), fora do git e não guardados; e `chiocca/v2/funcionarios_fre.py`, `outros_conjuntos`, no commit `3dc59df`.
- **Descrição e evidência:**
  - Na exploração, antes do código enviado, scripts de rascunho contaram linhas e somaram sobre a tabela de empregados do FRE de 2024 (o formulário que traz o exercício de 2023) inteira, antes do filtro pela data de entrega, e versões entregues depois de 31/12/2024 entraram nessas contas. Só resultados já filtrados apareceram na tela, e nada foi guardado nem usado. O agente relatou o caso a Roberto no relatório de 14/12/2026, sem pergunta.
  - O código enviado em `3dc59df` filtra antes de qualquer soma: `totais` fica só com os documentos entregues até 31/12/2024 e só depois soma.
  - Na revisão do código para este achado, mais um ponto: a busca do mesmo commit (`outros_conjuntos`) abria também o zip da DFP de 2024, um exercício lacrado, para ler os nomes dos arquivos e a primeira linha de cada um, isto é, os nomes das colunas, sem nenhum valor. O documento dos empregados contava 15 arquivos da DFP; agora conta 14, de 2010 a 2023. Esse ponto foi achado depois da decisão de Roberto de 14/12/2026 sobre a gravidade, na revisão do código para este registro, e ficou só neste achado, fora do texto do relatório daquele dia; Roberto confirmou a gravidade BAIXA também para ele em 14/12/2026: só nomes de arquivos e de colunas, nenhum valor, e nenhum número registrado ou publicado muda.
  - É a segunda exploração fora do código versionado: a observação de 2019 do EUA-19 também veio de um rascunho.
- **Impacto:** nenhum número registrado nem publicado muda. As tabelas de empregados não entram no estudo 1, no estudo 2 nem no produto, e as listas lacradas foram calculadas em 21/11/2026 e 23/11/2026. Pelo leitor novo, os números do documento dos empregados (`docs/funcionarios_fre_numeros.json`) são os mesmos; só a contagem de arquivos da DFP na busca passa de 15 para 14.
- **Gravidade: BAIXA (decisão de Roberto de 14/12/2026).** Ainda assim, é uma quebra de procedimento do lacre. A parte da DFP de 2024 (os nomes dos arquivos e das colunas), achada depois dessa decisão, também é BAIXA, confirmada por Roberto em 14/12/2026.
- **Como verificar:** `python -m pytest tests/test_tabelas_cvm.py tests/test_funcionarios_fre.py`; com os zips, `python -m chiocca.v2.funcionarios_fre` refaz `docs/funcionarios_fre_numeros.json`.
- **Correção (de procedimento, decisão de Roberto de 14/12/2026):** nenhum script, nem de rascunho, lê tabela da CVM com versão fora de um leitor versionado que descarte as linhas entregues depois de 31/12/2024 logo depois de ler, antes de qualquer conta. A exploração continua permitida, pelo mesmo caminho: a partir de 14/12/2026, toda exploração passa pelos leitores versionados.
  - **O leitor:** o que já existia, o armazém (`chiocca/v2/armazem.py`), faz esse descarte nas contas da DFP, no FCA e no cadastro, mas não lê as tabelas do FRE nem as outras tabelas dos zips. Por isso foi criado `chiocca/v2/tabelas_cvm.py`, com teste (`tests/test_tabelas_cvm.py`).
  - `tabela` descarta, logo depois de ler, as linhas de documento entregue depois de 31/12/2024, pela data de recebimento no índice do mesmo zip, e recusa a tabela sem como se ligar ao índice.
  - O zip de exercício lacrado é recusado antes de abrir: a DFP e o ITR depois de 2023, o FRE depois do formulário de 2024 e o FCA e o IPE depois de 2024.
  - `indice` devolve só metadados de todas as versões (quando e qual versão foi entregue, sem nenhum valor), como a tabela `versoes` do armazém (decisão de 07/11/2026); `cabecalho` devolve só os nomes das colunas.
  - `chiocca/v2/funcionarios_fre.py` passou a ler tudo por ele, e o documento dos empregados (PT e EN) diz que a busca abria o zip da DFP de 2024 até 14/12/2026.
- **Situação:** corrigido em 14/12/2026, no commit deste registro: o leitor está no código, com teste, e a regra está no docstring dele e neste achado.
- **Estudos congelados afetados:** nenhum arquivo muda.

## Sem achado (passada 2)

- **BR-07 · Leitura de 2024 em diante:** além de BR-01 e do script do estudo 2 (com o bloco do lacre, registrado), os caminhos conferidos respeitam o lacre ou leem só metadados autorizados. NO ISSUE IDENTIFIED.
- **BR-08 · Conferência independente do Brasil:** v1 (M = -1,7932; DPO; juro; regra boba), Benford (diferença de 2e-13, faixas iguais) e DEPI pela DVA (0,8333; M = -1,9403) iguais aos exemplos à mão que o código reproduz. NO ISSUE IDENTIFIED.
- **BR-09 · Invariante:** registrado com 9.474 de 9.474 empresa-anos iguais e nenhuma coluna diferente. NO ISSUE IDENTIFIED (conferido pelo registro).
- **BR-10 · Números da revisão de 28/11 (Brasil):** 49,9%, 10,1%, 7/13, 3/13, 108,3 e 121 batem com os documentos. NO ISSUE IDENTIFIED.
- **BR-11 · Fórmulas do v1 e do v2:** M-score, DPO, juro, peso, regra boba, DVA, Benford e escore batem com o texto registrado. NO ISSUE IDENTIFIED.
- **BR-16 · Emenda 8 nos caminhos de BPA, BPP, DRE e DFC do v2 e do estudo 2 (leitura de código de 09/12/2026, sem dados):** os arquivos brutos são lidos por `cvm.Fontes.contas_abertas`, sem regra própria, e o cache do ENET por `enet.le_cache`; as duas leituras passam por `base.como_era`, que aplica `base._deduplica` (chave demonstração, coluna e código; compara só o valor) e põe o status `nao_calculavel_conta_repetida` quando os valores diferem. Só as empresa-anos com status ok seguem: `montar_base.monta` e `estudo2.lista._meta_e_contas` guardam só as contas delas; `sinais_amostra.calcula` lê essas contas e deixa fora da amostra quem não tem status ok; `motor_v2.lista.calcular` relê as mesmas contas para `motor.calcula` (DEPI pela DVA e Benford); `comparativo.diferencas`, `comparativo.contagem` e `estudo2.secundaria.republicacoes` chamam `como_era` e exigem status ok. `estudo2.gabarito` e `motor_v2.avaliacao` leem do índice só metadados; `motor_v2.escore` e os dois `registro` não leem contas. O teste `tests/test_base.py::test_conta_repetida` cobre os dois casos da regra. Fora da regra: a DVA (BR-14) e as duas DFCs numa chave só depois dela (BR-15). No resto, NO ISSUE IDENTIFIED.

## Anexo C · Varredura do v2 e do estudo 2 (portão 2a, 29/11/2026)

Os dois pedidos da passada 1 aplicados ao v2 e ao estudo 2. Fonte: **texto** = escrito no pré-registro (do v2 ou do estudo 2, com as emendas) ou importado por ele; **notas** = escrito antes do código em outro documento (reconhecimento, descrições sem rótulo); **não escrito** = só no código ou no docstring. Conferido no código registrado, sem dado (a base brasileira não está neste ambiente, BR-03).

### C.1 Filtros, universos e exclusões

| Função (arquivo, linha) | Filtro, universo ou exclusão | Fonte |
| --- | --- | --- |
| amostra, versões e exclusões (`sinais_amostra`, `base`) | as do v1, pelo mesmo código | texto (v2, seção 2: "como no v1"; estudo 2, seções 2 e 3), com o invariante de 9.474 empresa-anos (BR-09) |
| `motor.aplica_depi_dva` (`motor_v2/motor.py`, 63) | DEPI pela DVA só nas não financeiras, da versão dos dados abertos, com o DEPI do v1 não calculável | texto (v2, 3.1) |
| `motor.aplica_depi_dva` (63) | só no plano de contas não financeiro | notas (reconhecimento 1.4: nas não financeiras de outro plano, todos os sinais do v1 já são não calculáveis); sem efeito em número |
| `motor.aplica_depi_dva` (71) | DVA de t e de t-1 presentes | texto (v2, 3.1) |
| `dva.depreciacao` (59 a 71) | 7.04.01, 7.05.01 e 7.07.01 com "deprecia", nessa ordem, em módulo, mesmo tipo e versão | texto (v2, 3.1) |
| `dva.depreciacao` (58 e 64) | a conta escolhida coluna por coluna | não escrito (BR-12) |
| `benford.numeros` (48) | BPA, BPP, DRE e DFC (direta ou indireta), coluna do exercício, valor finito e diferente de zero | texto (v2, 3.3) |
| `benford.padroniza` (66 a 77) | pelo menos 20 números; faixas por quintil dentro do exercício e do grupo; desvio-padrão da faixa maior que zero (faixa de um membro só fica não calculável) | texto (v2, 3.3) |
| `motor.calcula` (95) e `escore` (22 e 46) | dois grupos e os sinais de cada um; percentil e quantil dentro do exercício e do grupo; o lucro que não vira caixa fora do escore | texto (v2, seções 3 e 4) |
| `escore` (51 a 60) | avaliada com pelo menos um sinal calculável; alerta com escore maior ou igual ao quantil de 90% das avaliadas | texto (v2, 4) |
| `estudo2.lista` (119) | uma linha por empresa-ano do índice da DFP, avaliadas e fora da amostra, com a situação | texto (estudo 2, seção 2; emenda 2, 3(d)) |
| `estudo2.lista` (137) | sem receita: ausente ou zero (a negativa fica) | texto (estudo 2, 2: as exclusões do estudo 1; emenda 10 do estudo 1) |
| `secundaria.republicacoes` (71) | não financeiras e financeiras avaliadas pelo motor | texto (estudo 2, 2 e 4.2) |
| `secundaria.republicacoes` (82) | desfecho só com versão de t+1 no corte de t+1, do mesmo tipo | texto (estudo 2, 4.2) |
| `comparativo.comparar` (106) | destacada: linha do grupo (a), acima da tolerância e de 1% do ativo | texto (estudo 2, 4.2, pela regra do produto em `comparativo.py`, registrado) |
| `comparativo.leitura_seguinte` (113 e 131) | t+1 só dentro do lacre (com o bloco do estudo) | texto (estudo 2, seção 5; `lacre.py`) |
| `secundaria.avaliar` (196 e 223) | medidas nas não financeiras avaliadas; financeiras só no descritivo | texto (estudo 2, 2 e 7.2) |
| `secundaria` (regra boba) | sem endividamento calculável, fora de alerta | texto (estudo 2, emenda 2, 3(c)) |
| `secundaria` (ranking) | ordem do motor; empate pela companhia e pelo exercício; k = ⌈p × n⌉ | texto (estudo 2, 7.2; emenda 2, 3(a) e (b)) |
| `motor_v2.avaliacao` (185 e 211) | alerta do v2 de todas as que o v2 avalia; medidas nas avaliadas pelo v1 | texto (estudo 2, emenda 5, item 3) |
| `motor_v2.avaliacao.prospectiva` (173) | 2025 com a primeira entrega da DFP de 2026 estritamente depois do dia do commit | texto (emenda 5, item 8), sem a granularidade de dia (BR-13) |

### C.2 Regras importadas

| Regra importada | No v2 | No estudo 2 |
| --- | --- | --- |
| Seção 4 e escolhas da 4.1 do estudo 1 (TATA pela DFC; não calculável; não mexer nos extremos; depreciação combinada com a marca; juros pagos para o financiamento; CPC 06 (R2) mantido e marcado; risco sacado ignorado) | texto (v2, 3.1: "com os componentes e as escolhas de cálculo do v1"), aplicadas pelo mesmo código | texto (estudo 2, seção 3), aplicadas pelo mesmo código, sem mudança |
| Regras de dados das emendas do estudo 1 (versão da época e ENET só no consolidado; t-1 do comparativo; financeira pelo FCA; fórmula das financeiras; conta repetida; célula vazia; receita negativa) | texto (v2, seção 2: "como no v1"), aplicadas | texto (estudo 2, 3: "as regras das emendas 1 a 11 que tratam de dados"), aplicadas |
| Regra boba do estudo 1 | a do v1, com o mesmo limiar | lado a lado, como no estudo 1 (7.2; emenda 2, 3(c)) |
| CDI médio (SGS 4389) | texto (v2, 3.2) | texto (estudo 2, 3) |

Nenhuma regra importada fica não aplicada e não escrita no v2 ou no estudo 2: os dois usam o código do v1 sem mudança, e o invariante registrado (9.474 de 9.474) confere que, com as três mudanças desligadas, o v2 é o v1. Os dois únicos pontos não escritos da varredura são de implementação (BR-12 e BR-13), sem efeito conhecido.

## Testes que verificam a execução, não a correção (seção 4.7)

| Tipo | Exemplos | O que falta | Teste proposto (não escrito) |
| --- | --- | --- | --- |
| Igualdade documento × gerador | `test_documento_igual_a_saida_do_script`, `test_documentos_iguais_a_saida_do_gerador` | provam que o texto é a saída do código, não que os números estão certos | conferências à mão de alguns números de cada documento, como as desta auditoria |
| Registros gravados | `test_invariante_registrado`, testes das descrições do v2 | conferem a coerência do JSON, não recalculam | o job manual de BR-03 |
| Testes que pulam sem dados | os sete de BR-03; os do resultado dos EUA se o JSON sumir (EUA-10) | silêncio em vez de falha | falhar quando o carimbo ou o registro dizem que o dado devia existir |
| Lacre | testes do lacre do v2 | não cobrem os leitores do estudo 1 | um teste que troca o leitor de DFP por um que falha em ano acima de 2023 e roda os caminhos do produto |
| Exemplo à mão escrito pelo mesmo agente | testes de referência e dos EUA | mesma fonte das duas implementações | a conferência independente por subagente, como nesta auditoria |

## Decisões históricas dos agentes (seção 4.8)

| Ponto | Situação | Documentado | Avaliação |
| --- | --- | --- | --- |
| Desvio do `montar_base` (23/11) | apagado e refeito; listas já lacradas | registro de desvios do plano do v2, aviso e teste | bem documentado; risco residual (BR-01) |
| Atualização do manifesto revertida | `6621f4b` (23/11) revertido por `cf3589a` (24/11), a pedido de Roberto | nas mensagens dos dois commits | resolvido; não está no registro de desvios |
| Republicação da demonstração | `c250005`: a demonstração já publicada, conferida byte a byte | no commit e no relatório da rodada | resolvido |
| Frase da seção 12 do pré-registro do v2 | escrita no registro (`313c52d`), confirmada depois | não há registro da confirmação | BR-05 |
| Dois testes dos EUA ajustados no `9be6a97` | o do manifesto e o da recusa | no commit | coerente (EUA-17) |
| Restrição dos AAERs, juros pagos e reserva do passivo | escolhas do agente sem registro | só agora, pela auditoria | EUA-01 (desvio, sem efeito numérico), EUA-02 (lacuna, regra americana pela decisão de Roberto) e EUA-06e |
| Exploração do número de empregados (14/12) | rascunhos somaram a tabela do FRE de 2024 antes do filtro pela data de entrega, sem guardar nem usar nada; o código enviado lia os cabeçalhos da DFP de 2024 | relatado pelo agente no relatório de 14/12; BR-17 | quebra de procedimento do lacre, sem efeito em número; leitor com o lacre criado (BR-17) |
