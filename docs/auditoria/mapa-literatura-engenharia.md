# Mapa literatura → engenharia (CHIOCCA_LITERATURE_TO_ENGINEERING_MAP)

> Passada 2 da auditoria da Fase 0. Feito só com os resumos verificados por Roberto e pelo Claude (claude.ai) a partir dos quatro PDFs, que não estão neste ambiente; o que vai além deles está marcado como "não verificado no texto". Nenhuma referência justifica mudar uma fórmula congelada, e nenhuma entra agora como sinal novo: todos os diagnósticos são exploratórios e só depois dos portões 2a, 2b e 3. Os accruals discricionários ficaram de fora de propósito (pré-registro do motor v2, seção 10, "O que fica de fora"); a literatura de accruals entra aqui como diagnóstico de confusão estrutural, não como modelo. Ordem de leitura: Collins, Young, Wells e Al-Khouri.

## 1. Collins, Pungaliya e Vijh, efeitos do crescimento e da especificação nos testes de gestão de resultados trimestrais

- **O que diz (versão de trabalho de dezembro de 2012, a do PDF):** 203.090 empresa-trimestres da Compustat, de 1991T1 a 2007T4 (seção 3.1), com accruals correntes pela DFC; o crescimento das vendas domina ROA, tamanho, MB e EP como fonte de erro, numa relação não linear; o Jones modificado com pareamento por ROA rejeita a nula em até 72% e 63% das vezes nos quintis de crescimento baixo e alto (nominal de 5%); pareando por ROA e crescimento dentro do SIC de 2 dígitos, com os ajustes de Ball e Shivakumar (2006), os testes ficam bem especificados, com poder de 70% ou mais (teste t) e 90% ou mais (Wilcoxon) para manipulação de 0,25% do ativo (pp. 36–37); parear por crescimento quase não enviesa quando a manipulação é pela receita.
- **O que não diz, e os limites:** a ressalva dos autores (p. 37): não é a melhor medida em todo contexto; se empresas de crescimento alto manipulam sistematicamente, as estimativas ficam enviesadas para zero. É trimestral e americano. Os dados da versão publicada não foram conferidos: confirmar antes de citar.
- **Componente do Chiocca:** o SGI do M-score e o TATA (pelo crescimento das vendas e pelos accruals da DFC); o escore do v2.
- **Diagnóstico testável:** a taxa de alerta e a distribuição de cada sinal e do escore por quintil de crescimento das vendas e de ROA, dentro do exercício e do setor.
- **Dado exigido:** receita de t e t-1, lucro e ativo (já na base); setor (FCA no Brasil, SIC nos EUA).
- **Fase:** laboratório (portão 3). **Classificação:** exploratório.

## 2. Young (1999), erro sistemático na estimação dos accruals discricionários

- **O que diz:** companhias abertas não financeiras do Reino Unido (Datastream), exercícios de 1993 a 1995, depois da FRS 3: 1.987 empresa-anos, 758 empresas e 46 grupos de setor (p. 846). Compara Healy (accruals totais ÷ ativo de t-1), DeAngelo, DeAngelo modificado, Jones e Jones modificado (pp. 836–839), com os accruals pelo balanço. Regride cada medida em caixa operacional, crescimento das vendas, intensidade do imobilizado (imobilizado líquido ÷ valor de mercado) e vida média do imobilizado (bruto ÷ depreciação), controlando alavancagem, participação dos diretores, tamanho e suavização (pp. 839–845 e 848). As cinco medidas têm erro sistemático ligado ao caixa, ao crescimento e à estrutura de ativos (pp. 856–857); em Healy, as quatro variáveis explicam mais de 60% (R² ajustado de 0,61), e cerca de 20% nas outras (pp. 849–850, tabela 2); o coeficiente do caixa é grande e negativo em todas (p. 852); Jones e Jones modificado não erram menos que DeAngelo (p. 849); sem a depreciação, o efeito da vida do imobilizado some e o da intensidade cai muito (p. 856). Sem controlar o erro, as conclusões sobre suavização e participação dos diretores mudam (p. 853).
- **O que não diz, e os limites:** parte das associações pode ser manipulação de verdade, sobretudo na intensidade do imobilizado (pp. 857–858). É do Reino Unido de 1993 a 1995, com medidas diferentes das do Chiocca: sugere diagnóstico, não prova nada sobre os motores.
- **Componente do Chiocca:** o lucro que não vira caixa e o TATA (Healy é o parente mais próximo; o Chiocca usa a DFC, Young o balanço); o escore do v2; o DEPI.
- **Diagnóstico testável:** quanto da variação do lucro que não vira caixa, do TATA e do escore do v2 é explicada por caixa operacional ÷ ativo, crescimento das vendas, intensidade e vida do imobilizado; a taxa de alerta por quintil dessas variáveis. Brasil com 2010 a 2023; EUA só depois dos portões 2a, 2b e 3.
- **Cuidados que ficam registrados:** (1) a relação com o caixa é em parte mecânica, porque o lucro que não vira caixa é lucro menos caixa; (2) a intensidade de Young usa valor de mercado, que não está nas DFP nem nos Financial Statement Data Sets, e trocar por imobilizado ÷ ativo é um desvio da definição dele, a declarar; (3) Young trata a depreciação como sobretudo não discricionária, e o DEPI lê a desaceleração dela como possível manipulação (o v2 ainda a calcula pela DVA): ponto de atenção, não erro; (4) as diferenças de país, período e medida.
- **Dado exigido:** caixa operacional, receita, imobilizado líquido e bruto, depreciação, ativo (na base); o bruto do imobilizado e o valor de mercado não estão na base (não verificado no texto se há alternativa equivalente).
- **Fase:** laboratório (portão 3). **Classificação:** exploratório.

## 3. Wells, Corporate Fraud Handbook, 4ª ed., capítulo 13

- **O que diz:** cinco categorias de manipulação das demonstrações: receitas fictícias, diferenças de período, passivos e despesas ocultos, divulgações impróprias e avaliação imprópria de ativos; pela partida dobrada, cada lançamento afeta pelo menos duas contas (p. 345). Na pesquisa ACFE de 2011: 37,1%, 35,2% (avaliação de ativos), 35,2% (passivos ocultos), 22,9% (divulgações) e 14,3% (diferenças de período) dos casos (p. 332). Sinais de receita fictícia: crescimento rápido ou lucratividade fora do comum frente ao setor; caixa operacional negativo recorrente com lucro crescente; aumento incomum dos dias de recebíveis (p. 348). Análise vertical, horizontal e por índices (pp. 375–379): uma mudança de índice não prova nada sozinha, e essas análises não pegam casos pequenos ou imateriais.
- **O que não diz, e os limites:** é taxonomia e prática de investigação, não evidência de eficácia de um sinal.
- **Componente do Chiocca:** o mapa sinal → mecanismo: lucro que não vira caixa e TATA ↔ caixa negativo com lucro; DSRI ↔ dias de recebíveis; juro implícito e DPO ↔ passivos ocultos e risco sacado; leitor ↔ divulgações.
- **Diagnóstico testável:** organizar as hipóteses do laboratório por categoria (qual sinal cobre qual mecanismo e quais categorias ficam sem sinal), sem medir eficácia.
- **Dado exigido:** nenhum novo. **Fase:** documentação do laboratório. **Classificação:** exploratório.

## 4. Al-Khouri, Bajleda e Al Shorman (2006), reação dos investidores à discricionariedade sobre os accruals (Jordânia)

- **O que diz:** indústrias da Bolsa de Amã, 1999 a 2003, 55 empresas e 275 empresa-anos (p. 420), com o Jones modificado em corte transversal; os accruals totais trazem informação além do caixa operacional; os investidores estão fixados no lucro líquido; a relação entre accruals discricionários e retorno não é significativa; o poder explicativo é baixo (p. 426).
- **O que não diz, e os limites:** amostra pequena, de um país e um período; exige preços.
- **Componente do Chiocca:** nenhum direto; prioridade secundária.
- **Diagnóstico testável:** nenhum agora: preços não estão nas DFP da CVM nem nos Financial Statement Data Sets.
- **Fase:** só se houver dado de preço. **Classificação:** exploratório.

## 5. Duas tensões

- **Crescimento:** em Collins e em Young é fonte de erro das medidas de accruals; em Wells e no M-score (SGI) é sinal de alerta.
- **Depreciação:** em Young é sobretudo não discricionária; no DEPI, a desaceleração é sinal de alerta.

O diagnóstico certo é mostrar como cada sinal e o escore se comportam por quintil de crescimento, caixa operacional, ROA, tamanho, intensidade e vida do imobilizado. Nada é tirado dos motores congelados.

## 6. A pergunta que o resultado dos EUA deixa (só hipótese, nada calculado)

O v1 e a regra boba separaram quase igual nos EUA (diferença de +0,07 p.p.). Mecanismos possíveis, a testar só no laboratório: (1) dificuldade financeira, que se associa tanto ao endividamento quanto às republicações; (2) a composição do v1 americano: o M-score só existe nas empresas com as tags da dívida de longo prazo e da SG&A, e os alertas vêm sobretudo do DPO e do juro implícito (EUA-03), que também carregam dívida e prazos de pagamento; (3) o crescimento, que entra no SGI e nos accruals; (4) um M-score que meça parte do mesmo que o endividamento (o LVGI é um componente dele).

## 7. Referências que talvez faltem (só proposta, nada acrescentado)

- Beneish, Lee e Nichols (2013), para o TATA pela DFC (já citado no código; conferir se está em `docs/referencias.md`).
- Dechow, Ge, Larson e Sloan (2011), para o F-score e a base de AAERs (citado na seção 10 do pré-registro do v2).
- Hribar e Collins (2002), sobre accruals pela DFC contra o balanço (citado por Collins; não verificado no texto aqui).
- Ball e Shivakumar (2006), citado por Collins.
