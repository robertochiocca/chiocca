# Mapa do dinheiro: as regras (mudança 5)

> Descritivo, não é alerta nem acusação. O mapa mostra de onde veio e para onde foi o caixa do ano, como a companhia o declarou na DFC. Não vira sinal, não entra no motor, não compara companhias e não tem ranking.

Este documento vem antes do código (passo (b) da mudança 5, [`ux-proposta.md`](ux-proposta.md)). O desenho visual está lá; aqui ficam os dados, a conferência, a classificação das linhas e as contas da tela. O R1 do [rastro do dinheiro](rastro-do-dinheiro.md) (seção 8) é o mesmo mapa, do lado da pesquisa.

**Emendas de 09/12/2026 (aprovadas por Roberto, escritas aqui antes do código que as aplica):** o plural `intangiveis`; o termo do ativo sozinho na regra do investimento; captações, amortização e pagamento de principal como dívida; a classe própria das aplicações financeiras e resgates, pelo valor líquido; o sentido esperado de cada classe, com a linha de sinal oposto em "outras entradas" ou "outras saídas"; a conferência com o balanço dita em palavras, com a diferença em reais; e a citação da emenda 8 do estudo 1 na regra das linhas repetidas.

**Emenda de 09/12/2026, depois da primeira cobertura (aprovada por Roberto, escrita aqui antes do código que a aplica):** o plural `aquisicoes de controlad` na regra 2, como foi feito com `intangiveis`.

## 1. Os dados

- **Só pelo armazém, com o lacre:** os dados vêm do armazém temporal (`chiocca/v2/armazem.py`), montado só com exercícios até 2023, e só versões entregues até 31/12/2024 trazem contas. Os arquivos `dfp_cia_aberta_2024.zip` e `dfp_cia_aberta_2025.zip` nunca são abertos. Nenhum dado bruto entra no Git.
- **Os arquivos:** os exercícios de 2010 a 2021 (DFP e FCA) vêm de `data/brutos/cvm`, com o SHA-256 igual ao de `data/manifesto_brutos.csv` (o manifesto do BR-03, que não muda). Os exercícios de 2022 e 2023 (DFP e FCA) e o cadastro foram baixados de novo em 08/12/2026 e estão no manifesto próprio da mudança 5, [`data/mudanca5_manifesto.csv`](../data/mudanca5_manifesto.csv), com o SHA-256, o tamanho, a data do download e o SHA-256 antigo do BR-03 ao lado. Antes de montar o armazém, o código confere o SHA-256 de cada arquivo com o manifesto correspondente e recusa qualquer arquivo de exercício acima de 2023.

### 1.1 A regra da conferência (decisão de Roberto de 08/12/2026)

Quando um arquivo da CVM é baixado de novo para uso no produto, as versões entregues até 31/12/2024 são comparadas entre a cópia antiga e a nova, só com agregados por arquivo (versões, linhas, iguais e diferentes):
- **Não impede:** uma diferença só em colunas de cadastro (`DENOM_CIA`, o nome da companhia). Ela é anotada no manifesto, só com a contagem, sem o nome nem o CNPJ da companhia.
- **Impede:** qualquer diferença em conta, descrição, valor, escala, versão, data de entrega, CNPJ ou `CD_CVM`. Nesse caso nenhum dos dois conjuntos é usado, e a diferença é relatada a Roberto.

A conferência de 08/12/2026 (DFC pelos métodos indireto e direto, consolidada e individual, exercícios de 2022 e 2023): a única diferença foi o `DENOM_CIA` de 1 versão de 1 companhia, nos dois exercícios (114 linhas da DFC individual pelo método indireto e 1 linha do índice em cada um), com o mesmo CNPJ e o mesmo `CD_CVM`. Está anotada no manifesto.

## 2. O que entra em cada empresa-ano

- **A versão:** a dos dados abertos (a última versão de cada documento), desde que entregue até 31/12/2024. Se ela foi entregue depois, o armazém só guarda a estrutura, sem valores, e a tela diz "versão dos dados abertos entregue depois de 31/12/2024: sem mapa".
- **A demonstração:** a DFC consolidada, se existir; senão, a individual. O método (indireto ou direto) é o que a companhia entregou. Só a coluna do exercício (`ÚLTIMO`).
- **O nome:** o nome empresarial da época, do FCA: a última versão do FCA entregue até a data de entrega da DFP. Nunca o `DENOM_CIA` da DFP nem o nome atual do cadastro. Sem FCA até essa data, a tela diz "nome do FCA não disponível na data", sem trocar por outro nome.
- **A fonte de cada número:** a DFP, o exercício, a versão, a data de entrega, o arquivo dos dados abertos e o SHA-256 dele, do manifesto do armazém.
- **As linhas repetidas:** os arquivos dos dados abertos às vezes repetem uma linha da DFC, sobretudo nos exercícios de 2021 a 2023. Linhas com a mesma conta, a mesma descrição e o mesmo valor contam uma vez, e a fonte diz quantas foram juntadas. Se a mesma conta aparece mais de uma vez com descrição ou valor diferentes, não há como saber qual vale: a empresa-ano fica sem mapa, e a tela diz "Sem mapa para este exercício: a DFC tem a mesma conta mais de uma vez, com descrição ou valor diferentes." No caixa do balanço (`1.01.01`), valores diferentes na mesma coluna deixam a empresa-ano sem a conferência com o balanço. Esta regra entrou em 09/12/2026, depois da primeira cobertura, que somava essas linhas em dobro (correção de erro, relatada a Roberto). É a mesma regra da base do estudo 1 (emenda 8, [`base.md`](base.md)): conta repetida com o mesmo conteúdo fica uma; com conteúdo diferente, a empresa-ano não é calculada. Uma diferença de detalhe: a base compara só o valor da conta repetida, e o mapa compara também a descrição; a mesma conta com o mesmo valor e outra descrição fica uma na base e deixa a empresa-ano sem mapa aqui.

## 3. A classificação das linhas

As linhas fixas da DFC da CVM entram pelo código da conta; as linhas livres das atividades de investimento e de financiamento entram pelo texto.

**Linhas fixas:**

| Conta | Classe | Lado |
|---|---|---|
| `6.01` (total das atividades operacionais) | caixa das operações | fonte se positivo; uso ("caixa consumido nas operações") se negativo |
| `6.04` (variação cambial sobre o caixa) | variação cambial | fonte se positivo; uso se negativo |
| `6.05` (aumento ou redução do caixa) | variação do caixa | uso ("aumento de caixa") se positivo; fonte ("redução de caixa") se negativo |

As linhas abaixo de `6.01` não entram nesta versão: a ponte do lucro ao caixa fica para depois.

**Linhas livres:** só as filhas diretas de `6.02` e de `6.03` (códigos `6.02.XX` e `6.03.XX`); as netas são detalhe das filhas e não são somadas de novo. O texto comparado é o `DS_CONTA` em minúsculas, sem acento e com espaços simples, como nos padrões da DFC da Emenda 5 (`scripts/fase0/dfc.py`, que não muda). Uma linha casa com uma regra quando tem pelo menos um termo de cada grupo de "todos" e nenhum termo de "nenhum". As regras são lidas na ordem da tabela, e a primeira que casa decide; depois, o sentido esperado da classe (abaixo) decide se a linha fica nela.

| Ordem | Seção | Classe | Todos (um termo de cada grupo) | Nenhum |
|---|---|---|---|---|
| 1 | `6.02` | aplicações financeiras e resgates | [aplicac, resgate, valores mobiliarios, tvm, fundos de investimento] | imobilizado, intangivel, intangiveis, ativo biologico, ativos biologicos, propriedade para investimento, propriedades para investimento, diferido, controlad, coligad, participac |
| 2 | `6.02` | aquisições e participações | [aquisicao de controlad, aquisicoes de controlad, aquisicao de participac, aquisicao de empresa, aquisicao de sociedade, aquisicao de investimento, aquisicao de subsidiaria, combinacao de negocio, aporte de capital em, aumento de capital em, adiantamento para futuro aumento de capital em, afac em] | venda, alienac |
| 3 | `6.02` | venda de ativos | [venda, alienac] | — |
| 4 | `6.02` | investimento | [imobilizado, intangivel, intangiveis, ativo biologico, ativos biologicos, propriedade para investimento, propriedades para investimento, diferido] | venda, alienac, baixa |
| 5 | `6.03` | recompra de ações | [acoes em tesouraria, recompra, acoes proprias] | venda, alienac |
| 6 | `6.03` | dividendos e JCP | [dividendo, juros sobre capital proprio, juros sobre o capital proprio, jcp] | recebid |
| 7 | `6.03` | emissão de ações | [aumento de capital, emissao de acoes, integralizacao de capital, subscricao de acoes, aporte de capital, adiantamento para futuro aumento de capital, afac] | — |
| 8 | `6.03` | dívida | [emprestimo, financiamento, debenture, divida, arrendamento, nota promissoria, notas promissorias, bond, cedula de credito, mutuo, titulos a pagar, captacao, captacoes, amortizacao, pagamento de principal] | — |

- **As aplicações financeiras e resgates (regra 1) entram pelo valor líquido:** é a movimentação da tesouraria, e pelo bruto ela inflaria as fontes e os usos. No desenho, a classe aparece uma vez só, com o valor líquido (as aplicações menos os resgates, isto é, a soma das linhas com o sinal), do lado das fontes se o líquido é positivo e do lado dos usos se é negativo; a tabela das linhas mostra cada linha com o valor bruto. A regra vem antes das outras de `6.02` para que "aquisição de títulos e valores mobiliários" e "venda de aplicações financeiras" não caiam em aquisições ou em venda de ativos.
- **O investimento (regra 4) casa com o termo do ativo sozinho:** "Imobilizado", "Em intangível" ou "Aquisição de ativos intangíveis" bastam; "venda", "alienação" e "baixa" continuam de fora.
- **A dívida (regra 8) se divide pelo sinal:** a linha que casa com a regra 8 vai para "dívida nova" se o valor for positivo e para "pagamento de dívida" se for negativo. Assim, uma linha só "empréstimos e financiamentos", "captações" ou "amortização", com o valor líquido, cai no lado certo, e os juros pagos de dívida, quando ficam no financiamento, entram no pagamento de dívida.
- **O sentido esperado de cada classe:** aquisições e participações, investimento, recompra de ações e dividendos e JCP são saídas (valor negativo); venda de ativos e emissão de ações são entradas (valor positivo). Uma linha com o sinal oposto ao da sua classe não leva o rótulo dela: vai para "outras entradas" (se positiva) ou "outras saídas" (se negativa) do mesmo grupo, do investimento se é de `6.02` e do financiamento se é de `6.03`, e a tabela mostra a descrição original da companhia e a classe que o texto indicava. A dívida não tem sinal oposto, porque se divide pelo sinal; as aplicações financeiras e resgates também não, porque entram pelo líquido. Uma linha com valor zero fica na classe do texto.
- **Exemplo feito à mão, a aquisição positiva:** uma linha de `6.02` com o texto "Aquisição de participação em controlada" e valor positivo de R$ 50 casa com a regra 2 pelo texto, mas aquisições é uma saída: a linha vai para "outras entradas do investimento", com o texto da companhia e a classe "aquisições e participações" indicada na tabela, e a faixa de aquisições não recebe nada. O exemplo está nos testes (`tests/test_mapa_do_dinheiro.py`), com os números conferidos à mão.
- **Exemplo feito à mão, o plural de aquisições:** uma linha de `6.02` com o texto "Aquisições de controladas, líquido do caixa adquirido" e valor negativo de R$ 80 casa com a regra 2 pelo plural e vai para "aquisições e participações", do lado dos usos, com R$ 80 na faixa; antes da emenda, nenhuma regra a classificava, e ela ia para "outras saídas do investimento". O exemplo também está nos testes, com os números conferidos à mão.
- **Fora as aplicações financeiras e resgates, o lado de toda linha é o sinal:** positivo é fonte, negativo é uso. A classe vem do texto e do sentido esperado; o lado, do valor.
- **"Outras entradas" e "outras saídas", sempre visíveis:** a linha de `6.02.XX` ou de `6.03.XX` que nenhuma regra classifica, ou que tem o sinal oposto ao da sua classe, fica em "outros" do investimento ou do financiamento: do lado das fontes, com o nome "outras entradas"; do lado dos usos, "outras saídas"; sempre com o texto da linha na tabela. Nada é escondido.
- **A diferença entre o total e as linhas:** se a soma das linhas de `6.02.XX` (ou de `6.03.XX`) não for igual ao total `6.02` (ou `6.03`), a diferença entra em "outros" daquela seção, com o rótulo "diferença entre o total da seção e as linhas". Se a seção não tiver linhas, o total inteiro vai para "outros".
- **A diferença dentro da DFC:** se `6.01 + 6.02 + 6.03 + 6.04` não for igual a `6.05`, a diferença aparece como "diferença dentro da DFC" do lado que fecha a conta. Sem `6.05`, a variação do caixa é essa soma.

Com essas regras, a soma das fontes é sempre igual à soma dos usos: é o "caixa do ano", a coluna do meio.

## 4. Os quatro números em destaque

- **Gerado nas operações:** `6.01`.
- **Captado de terceiros:** dívida nova + emissão de ações (as linhas positivas dessas classes).
- **Devolvido aos acionistas:** dividendos e JCP + recompra de ações (as linhas negativas dessas classes, em valor absoluto).
- **A variação do caixa, conferida com o balanço:** `6.05`, comparada com a variação de `1.01.01` (caixa e equivalentes de caixa) entre as colunas `ÚLTIMO` e `PENÚLTIMO` do balanço da mesma DFP e do mesmo tipo (consolidado ou individual). Se a diferença passar de R$ 1, a tela diz isso em palavras, junto dos números em destaque: "A variação do caixa na DFC não fecha com a do balanço: diferença de R$ x.", com x em reais. O texto não sugere causa.

## 5. A minibarra de cada linha

Para cada classe, o valor líquido da classe (soma das linhas, com sinal) nos 5 exercícios até o exercício da tela, cada um pela DFP daquele exercício e com as mesmas regras. Exercício sem DFP com contas fica vazio, com "sem dado".

## 6. A cobertura

Antes da tela, a cobertura agregada por exercício, de 2010 a 2023, em todas as companhias do armazém: quantas empresas-anos têm DFC com contas, quantas têm mapa, em quantas o arquivo repete linhas iguais e em quantas a mesma conta se repete com conteúdo diferente, quanto do valor das linhas livres (em valor absoluto, linha a linha, também nas aplicações financeiras e resgates) cai em cada classe e em "outros", quanto de "outros" vem de linhas com o sinal oposto ao da classe, e em quantas a conferência com o balanço fecha. Só contagens e frações, sem nome de companhia, sem lista e sem ordem; os números da cobertura vêm de um JSON gerado, com teste, e estão em [`mapa-do-dinheiro-cobertura.md`](mapa-do-dinheiro-cobertura.md).

## 7. Os limites

- O mapa é o que a companhia declarou; a classificação por texto pode errar, e o erro fica visível na tabela, com o texto de cada linha.
- Bancos, seguradoras e outras financeiras têm DFC com outra lógica: muito do valor delas tende a cair em "outros".
- A versão é a dos dados abertos; versões anteriores, do ENET, ficam fora desta versão do mapa.
