"""O laboratório dos EUA (docs/laboratorio-eua.md, aprovado por Roberto em 30/11/2026, com quatro acréscimos).

Experimentos exploratórios sobre os dados do cálculo único do estudo dos EUA, com o rótulo "exploratório, não
registrado". Nenhum muda o resultado registrado, os motores congelados, os estudos brasileiros ou o produto; nada do
laboratório aparece no README, no site ou na API, e nenhum código congelado, do produto ou dos estudos o importa.

A estrutura comum (portão 4):
- `reserva`: o único caminho de leitura dos dados americanos, com a reserva para um teste confirmatório futuro
  (exercícios de 2011 a 2024, 2009 e 2010 só para os AAERs, 8-K até 30/04/2026, nenhum trimestre novo);
- `procedencia`: de onde vem cada dado e o SHA-256 conferido; o repositório privado só neste ambiente, nunca no GitHub
  Actions nem no CI, e nenhuma credencial em log;
- `saida`: a única gravação, só de agregados, sem chave por companhia e sem célula com menos de 5 companhias;
- `registro`: as fichas dos experimentos e a regra de um experimento por vez;
- `eua`: o comando por experimento, que recusa rodar sem a ficha aprovada e commitada.

A fila do Brasil (docs/laboratorio/brasil/, separada da dos EUA; a regra de um experimento por vez vale para as duas):
- `ficha_br`: as fichas, a fila e quando uma pode rodar;
- `reserva_br`: o único caminho de leitura da base brasileira no laboratório, com o lacre do produto (exercícios até
  2023, versões entregues até 31/12/2024);
- `brasil`: o comando por experimento, com a mesma recusa.

Alerta, não acusação; nada é chamado de fraude.
"""
