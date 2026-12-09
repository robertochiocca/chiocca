# Mapa do dinheiro: as regras (mudança 5)

> Descritivo, não é alerta nem acusação. O mapa mostra de onde veio e para onde foi o caixa do ano, como a companhia o declarou na DFC. Não vira sinal, não entra no motor, não compara companhias e não tem ranking.

Este documento vem antes do código (passo (b) da mudança 5, [`ux-proposta.md`](ux-proposta.md)). O desenho visual está lá; aqui ficam os dados, a conferência, a classificação das linhas e as contas da tela. O R1 do [rastro do dinheiro](rastro-do-dinheiro.md) (seção 8) é o mesmo mapa, do lado da pesquisa.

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
- **As linhas repetidas:** os arquivos dos dados abertos às vezes repetem uma linha da DFC, sobretudo nos exercícios de 2021 a 2023. Linhas com a mesma conta, a mesma descrição e o mesmo valor contam uma vez, e a fonte diz quantas foram juntadas. Se a mesma conta aparece mais de uma vez com descrição ou valor diferentes, não há como saber qual vale: a empresa-ano fica sem mapa, e a tela diz "Sem mapa para este exercício: a DFC tem a mesma conta mais de uma vez, com descrição ou valor diferentes." No caixa do balanço (`1.01.01`), valores diferentes na mesma coluna deixam a empresa-ano sem a conferência com o balanço. Esta regra entrou em 09/12/2026, depois da primeira cobertura, que somava essas linhas em dobro (correção de erro, relatada a Roberto).

## 3. A classificação das linhas

As linhas fixas da DFC da CVM entram pelo código da conta; as linhas livres das atividades de investimento e de financiamento entram pelo texto.

**Linhas fixas:**

| Conta | Classe | Lado |
|---|---|---|
| `6.01` (total das atividades operacionais) | caixa das operações | fonte se positivo; uso ("caixa consumido nas operações") se negativo |
| `6.04` (variação cambial sobre o caixa) | variação cambial | fonte se positivo; uso se negativo |
| `6.05` (aumento ou redução do caixa) | variação do caixa | uso ("aumento de caixa") se positivo; fonte ("redução de caixa") se negativo |

As linhas abaixo de `6.01` não entram nesta versão: a ponte do lucro ao caixa fica para depois.

**Linhas livres:** só as filhas diretas de `6.02` e de `6.03` (códigos `6.02.XX` e `6.03.XX`); as netas são detalhe das filhas e não são somadas de novo. O texto comparado é o `DS_CONTA` em minúsculas, sem acento e com espaços simples, como nos padrões da DFC da Emenda 5 (`scripts/fase0/dfc.py`, que não muda). Uma linha casa com uma regra quando tem pelo menos um termo de cada grupo de "todos" e nenhum termo de "nenhum". As regras são lidas na ordem da tabela, e a primeira que casa decide.

| Ordem | Seção | Classe | Todos (um termo de cada grupo) | Nenhum |
|---|---|---|---|---|
| 1 | `6.02` | aquisições e participações | [aquisicao de controlad, aquisicao de participac, aquisicao de empresa, aquisicao de sociedade, aquisicao de investimento, aquisicao de subsidiaria, combinacao de negocio, aporte de capital em, aumento de capital em, adiantamento para futuro aumento de capital em, afac em] | venda, alienac |
| 2 | `6.02` | venda de ativos | [venda, alienac] | — |
| 3 | `6.02` | investimento | [aquisic, adic, compra, investimento, aplicac, desembolso, pagamento] e [imobilizado, intangivel, ativo biologico, ativos biologicos, propriedade para investimento, propriedades para investimento, diferido] | venda, alienac, baixa |
| 4 | `6.03` | recompra de ações | [acoes em tesouraria, recompra, acoes proprias] | venda, alienac |
| 5 | `6.03` | dividendos e JCP | [dividendo, juros sobre capital proprio, juros sobre o capital proprio, jcp] | recebid |
| 6 | `6.03` | emissão de ações | [aumento de capital, emissao de acoes, integralizacao de capital, subscricao de acoes, aporte de capital, adiantamento para futuro aumento de capital, afac] | — |
| 7 | `6.03` | dívida | [emprestimo, financiamento, debenture, divida, arrendamento, nota promissoria, notas promissorias, bond, cedula de credito, mutuo, titulos a pagar] | — |

- **A dívida se divide pelo sinal:** a linha que casa com a regra 7 vai para "dívida nova" se o valor for positivo e para "pagamento de dívida" se for negativo. Assim, uma linha só "empréstimos e financiamentos", com o valor líquido, cai no lado certo, e os juros pagos de dívida, quando ficam no financiamento, entram no pagamento de dívida.
- **O lado de toda linha é o sinal:** positivo é fonte, negativo é uso. A classe vem do texto; o lado, do valor.
- **"Outros", sempre visível:** a linha de `6.02.XX` ou de `6.03.XX` que nenhuma regra classifica fica em "outros do investimento" ou "outros do financiamento", com o texto da linha na tabela. Nada é escondido.
- **A diferença entre o total e as linhas:** se a soma das linhas de `6.02.XX` (ou de `6.03.XX`) não for igual ao total `6.02` (ou `6.03`), a diferença entra em "outros" daquela seção, com o rótulo "diferença entre o total da seção e as linhas". Se a seção não tiver linhas, o total inteiro vai para "outros".
- **A diferença dentro da DFC:** se `6.01 + 6.02 + 6.03 + 6.04` não for igual a `6.05`, a diferença aparece como "diferença dentro da DFC" do lado que fecha a conta. Sem `6.05`, a variação do caixa é essa soma.

Com essas regras, a soma das fontes é sempre igual à soma dos usos: é o "caixa do ano", a coluna do meio.

## 4. Os quatro números em destaque

- **Gerado nas operações:** `6.01`.
- **Captado de terceiros:** dívida nova + emissão de ações (as linhas positivas dessas classes).
- **Devolvido aos acionistas:** dividendos e JCP + recompra de ações (as linhas negativas dessas classes, em valor absoluto).
- **A variação do caixa, conferida com o balanço:** `6.05`, comparada com a variação de `1.01.01` (caixa e equivalentes de caixa) entre as colunas `ÚLTIMO` e `PENÚLTIMO` do balanço da mesma DFP e do mesmo tipo (consolidado ou individual). Se a diferença passar de R$ 1, ela aparece como "diferença não explicada pelos dados públicos", com o valor. Ela pode vir de caixa restrito, de caixa de operação descontinuada ou de outra definição de caixa; não é irregularidade.

## 5. A minibarra de cada linha

Para cada classe, o valor líquido da classe (soma das linhas, com sinal) nos 5 exercícios até o exercício da tela, cada um pela DFP daquele exercício e com as mesmas regras. Exercício sem DFP com contas fica vazio, com "sem dado".

## 6. A cobertura

Antes da tela, a cobertura agregada por exercício, de 2010 a 2023, em todas as companhias do armazém: quantas empresas-anos têm DFC com contas, quantas têm mapa, em quantas o arquivo repete linhas iguais e em quantas a mesma conta se repete com conteúdo diferente, quanto do valor das linhas livres (em valor absoluto) cai em cada classe e em "outros", e em quantas a conferência com o balanço fecha. Só contagens e frações, sem nome de companhia, sem lista e sem ordem; os números da cobertura vêm de um JSON gerado, com teste, e estão em [`mapa-do-dinheiro-cobertura.md`](mapa-do-dinheiro-cobertura.md).

## 7. Os limites

- O mapa é o que a companhia declarou; a classificação por texto pode errar, e o erro fica visível na tabela, com o texto de cada linha.
- Bancos, seguradoras e outras financeiras têm DFC com outra lógica: muito do valor delas tende a cair em "outros".
- A versão é a dos dados abertos; versões anteriores, do ENET, ficam fora desta versão do mapa.
