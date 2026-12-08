"""A confirmação dos EUA (rascunho do pré-registro em docs/pre-registro-confirmacao-eua-rascunho.md, seção 9; decisão
de Roberto de 08/12/2026: o pacote fica fora do laboratório, que é exploratório).

Nada daqui está congelado nem carimbado: o texto e o código só são registrados com a aprovação de Roberto, até
31/03/2027. O pacote chama as funções congeladas do estudo dos EUA (`chiocca.eua`) e as do laboratório citadas por
commit na seção 4 do rascunho, sem mudar nenhuma linha delas, e acrescenta só o que falta: as análises e as datas
(`analises`), a leitura das entregas com a data-limite como parâmetro (`entregas`), a reserva por análise
(`reserva`), que recusa qualquer dado reservado (exercício de 2025 em diante, 8-K depois de 30/04/2026, trimestre
depois de 2025q4) antes do registro, do carimbo e da data do cálculo, a fração de informação, as fronteiras, a
correção de escala e Holm (`decisao`), o cálculo de cada análise (`calculo`), o relatório em PT e EN gerado do
JSON da análise (`relatorio`) e os downloads datados (`baixar`), o único módulo que usa a rede, que recusa antes da
data da tabela e nunca foi rodado.

Só agregados; nenhuma lista nem ordem de companhias por alerta. Alerta, não acusação.
"""
