# O número de empregados nos dados abertos da CVM

Verificação pedida por Roberto em 14/12/2026. Só contagens agregadas de companhias: nenhum desfecho, gabarito, receita, sinal ou ficha, e nada daqui entra no produto. Regra dos dados: exercício até 2023 e só versões entregues até 31/12/2024. Os números vêm de [`docs/funcionarios_fre_numeros.json`](funcionarios_fre_numeros.json), gerado por `python -m chiocca.v2.funcionarios_fre`, e um teste confere este documento contra ele. Células de 1 a 4 companhias aparecem como "menos de 5". [English](en/employees-in-cvm-data.md)

## Resposta curta

- **Onde:** só o Formulário de Referência (FRE) traz o número de empregados de forma estruturada. Nos outros conjuntos que o projeto já tem (a DFP de 2010 a 2023, o FCA e o IPE de 2010 a 2024 e o cadastro), nenhum arquivo dentro dos zips e nenhuma coluna tem no nome "empreg", "funcion", "colaborador" ou "pessoal" (0 em 14, 15, 15 e 1 arquivos). Até 14/12/2026, a busca abria também o zip da DFP de 2024, só para os nomes dos arquivos e os cabeçalhos; desde então, todas as tabelas são lidas pelo leitor com o lacre, que não abre esse zip (achado BR-17 do [registro de achados](auditoria/registro-de-achados.md)). A DVA da DFP traz o gasto com pessoal em reais, como conta, não o número de pessoas. O ITR não foi baixado, e os outros conjuntos do portal não foram procurados.
- **Desde quando:** do formulário de 2023 em diante, isto é, do exercício de 2022. Os arquivos do formulário de 2010 a 2022 (13 anos) não têm nenhuma tabela de empregados.
- **Quantas companhias:** com total maior que zero, 492 no exercício de 2022 e 83 no de 2023; 65 têm o número nos dois exercícios.

## Arquivo e campo

- Arquivo `fre_cia_aberta_<ano>.zip` (já baixado, com SHA-256 no manifesto), com 8 tabelas `fre_cia_aberta_empregado_*_<ano>.csv`, do item 10.1 do Anexo C da Resolução CVM 80: posição por região, por gênero, por cor ou raça e por faixa etária; região por gênero, por cor ou raça e por faixa etária; e pessoas com deficiência por posição.
- Não há campo de total. O número é a soma das colunas `Quantidade_*` das linhas do documento. Na tabela de posição por região (`fre_cia_aberta_empregado_posicao_local_<ano>.csv`), as linhas são as posições "Liderança" e "Não-liderança", e as colunas são `Quantidade_Norte`, `Quantidade_Nordeste`, `Quantidade_Centro_Oeste`, `Quantidade_Sudeste`, `Quantidade_Sul` e `Quantidade_Exterior`.
- As 7 tabelas por posição e por região dão o mesmo total em todas as companhias com as tabelas: 499 de 499 no exercício de 2022 e 87 de 87 no de 2023. A de pessoas com deficiência quase não tem linhas: 0 companhias no exercício de 2022 e menos de 5 no de 2023.
- A versão e a data de entrega vêm do índice `fre_cia_aberta_<ano>.csv` (`ID_DOC`, `VERSAO` e `DT_RECEB`), ligado às tabelas por `ID_Documento`. As linhas das tabelas são filtradas pela data de entrega antes de qualquer soma.

## Por exercício

| | Exercício de 2022 (formulário de 2023) | Exercício de 2023 (formulário de 2024) |
|---|---:|---:|
| Companhias com alguma versão entregue até 31/12/2024 | 716 | 715 |
| Delas, com a última versão entregue depois de 31/12/2024 | 14 | 540 |
| Com as tabelas de empregados numa versão entregue até 31/12/2024 | 499 | 87 |
| Com o número (total maior que zero) | 492 | 83 |
| Categoria A: companhias / com o número | 492 / 455 | 470 / 68 |
| Categoria B: companhias / com o número | 217 / 33 | 225 / 13 |
| Sem formulário cadastral do ano até a data: companhias / com o número | 7 / menos de 5 | 20 / menos de 5 |

A categoria vem do formulário cadastral (FCA) do mesmo ano, na última versão entregue até 31/12/2024. O item 10.1 é facultativo para emissores da categoria B (Anexo C da Resolução CVM 80), o que explica a maior parte das companhias da categoria B sem o número.

## Por que o exercício de 2023 quase some

Os dados abertos guardam, em cada tabela do formulário, só a última versão de cada companhia, como já se tinha visto na tabela de transações com partes relacionadas (conferência do leitor de 11/11/2026). A companhia reentrega o formulário ao longo do ano: o de 2024 recebeu 1.897 versões depois de 31/12/2024, e o de 2023, 15. No formulário de 2024, 540 companhias têm a última versão entregue depois dessa data, e nenhuma delas tem linhas de empregados numa versão até a data (0). Pela regra, o número dessas companhias não está nos dados abertos: a versão entregue até 31/12/2024 não aparece nas tabelas. No formulário de 2023, isso atinge 14 companhias.

## A data do número

- A primeira versão do formulário do ano é a entrega anual, em até 5 meses depois do fim do exercício (Resolução CVM 80, art. 25, § 1º). A primeira versão saiu em maio de 2023 para 638 de 717 companhias no formulário de 2023, e em maio de 2024 para 630 de 721 no de 2024. Daí a convenção do leitor: o formulário do ano E + 1 traz o exercício E.
- As tabelas só trazem a data de referência do formulário (`Data_Referencia`), que é o fim do exercício em curso na primeira entrega. É 31 de dezembro do ano do formulário em 499 de 499 documentos no exercício de 2022 e em 78 de 88 no de 2023. As 9 companhias com exercício fora de dezembro entregaram a primeira versão no ano anterior (9 de 9), o que mantém a convenção.
- A nota do Anexo C que dizia que, na entrega anual, o item 10.1 se refere ao último exercício social foi revogada pela Resolução CVM 180, de 22/03/2023, e o texto atual não diz a data da contagem. Antes de qualquer uso, essa data (o fim do exercício anterior ou a data da versão) precisa ser conferida nos próprios formulários; esta verificação não abriu nenhum.

## Para a ideia de depois: parada

A comparação do crescimento da receita com o de medidas não financeiras (Brazel, Jones e Zimbelman, 2009, Journal of Accounting Research, 47(5)) pede o número em dois exercícios seguidos da mesma companhia. Com a regra dos dados, só há o par 2022 e 2023, com 65 companhias. Nada foi calculado com receita, e nenhuma ficha foi escrita.

**Decisão de Roberto de 14/12/2026:** o sinal de receita contra empregados fica parado, sem ficha. O número só existe desde o exercício de 2022; pela regra dos dados, só 65 companhias têm dois exercícios seguidos; e a data da contagem não é conhecida. Ele só volta a ser considerado quando a regra dos dados permitir pelo menos três exercícios seguidos com o número e a data da contagem tiver sido conferida nos próprios formulários. A decisão está também na fila do [laboratório do Brasil](laboratorio-brasil.md).
