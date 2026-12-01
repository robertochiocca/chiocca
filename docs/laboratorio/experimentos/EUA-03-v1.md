# Ficha EUA-03, versão 1: conta ausente ou outra tag no M-score

> **exploratório, não registrado.** Gerada por `python -m chiocca.laboratorio.registro --documentos` a partir de `EUA-03-v1.json`; ficha 1 da fila do [laboratório dos EUA](../../laboratorio-eua.md). Aprovada por Roberto em 30/11/2026: aprovada como está (EUA-03-v1); primeiro passo, refazer as contagens registradas e parar se uma não bater; só contagens, sem o desfecho; a leitura dos grupos pequenos confirmada.

- **Classificação:** exploratório
- **Usa o desfecho:** não
- **Exercícios:** de 2011 a 2024
- **Universo:** As empresa-anos da tabela do cálculo único com amostra igual a não financeira e exercício de 2011 a 2024 (50.255 no registro do EUA-03), na versão pública usada pelo cálculo único; as contas ausentes são as dos motivos congelados (conta_ausente:emprestimos_lp no LVGI, 25.427, e conta_ausente:despesas_vendas no SGAI, 26.653).

## Objetivo

Nas não financeiras de 2011 a 2024 em que o M-score não é calculável porque falta a dívida de longo prazo (LVGI) ou a SG&A (SGAI), saber quantas trazem a conta em outra tag us-gaap, do mesmo conceito ou de conceito próximo, e quantas não trazem nenhuma; e como a cobertura do M-score varia por quintil de tamanho e por setor. Sem o desfecho.

## Hipótese

Parte das contas ausentes está em outras tags (a dívida de longo prazo pela total menos a parcela corrente; a SG&A pela soma das despesas gerais e administrativas e das de vendas); outra parte é de companhias que não têm a conta (sem dívida, ou sem SG&A separada). A cobertura do M-score cresce com o tamanho.

## Linhas de base

- Antes de qualquer contagem nova, a execução refaz da tabela as contagens registradas do EUA-03 (50.255 não financeiras, 8.406 com o M-score calculável, 25.427 sem a dívida de longo prazo e 26.653 sem a SG&A); se uma não bater, para e não conta mais nada.

## Métricas

- Para cada conta ausente, o número e a fração de empresa-anos em cada grupo da classificação (decisões abaixo), no período todo e por quintil de tamanho.
- Quantas empresa-anos ausentes trazem cada tag candidata (contagem por tag, sem companhia), e quantas dessas trazem o valor zero.
- A cobertura do M-score (fração de empresa-anos com o M-score calculável) por quintil de tamanho e por setor, no período todo, e por exercício só como descrição.

## Parâmetros e sementes

- **Semente:** nenhuma
- **Reamostragens:** nenhuma
- Quintis de tamanho: 5, dentro de cada exercício.
- Setor: SIC de 2 dígitos da versão usada.
- Mínimo de 5 companhias distintas por célula publicada (regra dos grupos pequenos).

## Decisões escritas antes de rodar

- **Colunas da tabela:** Só cik, exercicio, amostra, sic, versao, periodo, data_anterior, mscore, LVGI_motivo e SGAI_motivo; a coluna do desfecho não é lida (a reserva recusa).
- **Leitura das tags candidatas:** Uma função nova da reserva, escrita com teste só depois da aprovação desta ficha, lê dos 68 trimestres, só nas entregas da janela (o índice filtrado antes dos números, como a leitura congelada), as linhas de num.txt das tags candidatas, da própria companhia (sem co-registrante nem segmento), em dólar, na taxonomia us-gaap, como o mapa congelado (regra (i)); só na versão usada de cada empresa-ano.
- **Valor e data:** Saldos (dívida) na data de referência e na de t-1 do mesmo 10-K (qtrs 0); despesas (SG&A) anuais, de quatro trimestres (qtrs 4), terminando nessas datas. A busca é nas datas em que a conta do mapa falta (t, t-1 ou as duas), pela própria leitura congelada. Presença é um valor numérico, zero incluído; os zeros são contados à parte.
- **Tags candidatas da dívida de longo prazo, escritas antes de qualquer contagem:** Grupo 1, o mesmo conceito pela diferença: LongTermDebt ou LongTermDebtAndCapitalLeaseObligationsIncludingCurrentMaturities (a dívida total, com a parcela corrente) menos LongTermDebtCurrent ou LongTermDebtAndCapitalLeaseObligationsCurrent, com as duas presentes, ou a total presente e igual a zero. Grupo 2, só partes não circulantes da dívida: LongTermNotesPayable, LongTermLineOfCredit, SeniorLongTermNotes, ConvertibleLongTermNotesPayable, LongTermLoansPayable, SecuredLongTermDebt, UnsecuredLongTermDebt, OtherLongTermDebtNoncurrent, NotesPayableRelatedPartiesNoncurrent e FinanceLeaseLiabilityNoncurrent. Grupo 3, só um conceito mais largo, sem a parcela corrente para descontar: LongTermDebt, LongTermDebtAndCapitalLeaseObligationsIncludingCurrentMaturities, DebtLongtermAndShorttermCombinedAmount e DebtInstrumentCarryingAmount. Grupo 4: nenhuma delas; à parte, quantas também não têm nenhuma tag de juros do mapa congelado no exercício, o que é coerente com não ter dívida.
- **Tags candidatas da SG&A, escritas antes de qualquer contagem:** Grupo 1, o mesmo conceito pela soma das duas linhas que o v1 soma na DFP: GeneralAndAdministrativeExpense mais uma tag de vendas (SellingAndMarketingExpense, SellingExpense, MarketingAndAdvertisingExpense ou MarketingExpense, nessa ordem), as duas presentes. Grupo 2, só uma das partes: só GeneralAndAdministrativeExpense, só uma tag de vendas, ou só OtherSellingGeneralAndAdministrativeExpense. Grupo 3, só um conceito mais largo: OperatingExpenses ou CostsAndExpenses. Grupo 4: nenhuma delas.
- **Classificação:** Cada empresa-ano ausente conta uma vez, no primeiro grupo que se aplica (1, 2, 3, 4), nas datas em que falta; a lista de candidatas é a final: nenhuma tag entra depois de vista a contagem, e uma tag que não aparecer nos dados conta zero.
- **Quintis de tamanho:** O tamanho é o ativo total do mapa congelado (Assets) na data de referência da versão usada; quintis dentro do exercício, nas 50.255 não financeiras, por qcut sobre rank(method="first"); a empresa-ano sem ativo fica fora dos quintis e é contada.
- **Setor e grupos pequenos:** SIC de 2 dígitos da versão usada; o setor com menos de 5 companhias distintas entra em "outros", e a célula com menos de 5 é suprimida, com a contagem das células em "outros" e suprimidas; sem o cruzamento de setor e quintil nesta versão.
- **Saída:** Só agregados, num JSON em docs/laboratorio/resultados/ e num documento gerado em PT e EN; a tabela por empresa-ano das tags fica em resultados/laboratorio/, fora do Git; nenhuma lista de companhias, nem no log.

## Entradas

| Entrada | SHA-256 registrado |
| --- | --- |
| `fsds` | `6f8cc3e704d4b53d08a37591ea7721d3b527d3bc8ac730559590b46086072f0c` |
| `tabela_eua` | `01b036563b7994fb95bd3c01aded0a97db1b5eb032e5031274665795e333bc64` |

## Ambiente

- Python `3.13`
- `requirements-lock.txt`: `86cae631e337d1bf1e9388acbc87e93db22098ccb267e58c489938a29e39b148`

## O que o resultado não pode dizer

- A presença de uma tag não prova o mesmo conceito, e a soma das partes pode estar incompleta; o grupo 4 é coerente com não ter a conta, mas não a prova.
- Sem o desfecho, nada aqui diz se o M-score separaria melhor com outras tags.
- O mapa congelado não muda: qualquer ampliação só entra num pré-registro novo, testado com os dados reservados.
- Exploratório, sobre os mesmos dados do cálculo único; não confirma nada.
