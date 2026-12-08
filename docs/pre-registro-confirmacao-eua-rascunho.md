# Rascunho do pré-registro da confirmação dos EUA

> **Rascunho, não registrado: nada aqui está congelado nem carimbado.** Proposto por Claude em 08/12/2026, a pedido de Roberto (07/12/2026), juntando a seção 10 do [laboratório dos EUA](laboratorio-eua.md) e as decisões de Roberto até 07/12/2026; atualizado com as decisões de Roberto de 08/12/2026 (seção 10), com as limitações herdadas do estudo registrado (seção 7) e com as decisões de Roberto de 08/12/2026 sobre o código da confirmação (seções 0, 1.1 a 1.3, 2 a 6 e 11 e anexo A). O texto, o código e o carimbo só são registrados com a aprovação de Roberto, até 31/03/2027; até lá, este arquivo pode mudar. Não substitui nem muda o [pré-registro do estudo dos EUA](pre-registro-eua.md) (registrado em 24/11/2026) nem o [rascunho registrado dele](pre-registro-eua-rascunho.md). Os números citados vêm dos resultados do laboratório (exploratório, não registrado) e do resultado registrado do estudo dos EUA, e o teste `tests/test_pre_registro_confirmacao_eua.py` confere os que saem de arquivos versionados. A frente dos EUA fica fora do README e do produto. Alerta, não acusação: um 8-K com o item 4.02 é uma declaração de que demonstrações publicadas não valem mais, e nenhum alerta por companhia é publicado.

Base: o [estudo dos EUA](pre-registro-eua.md) (commit de registro `a527b9eca9ab0f087b04f1c97ed737bc63188456`), o [resultado dele](eua-resultado.md), as seções 4, 6, 8 e 10 do [laboratório dos EUA](laboratorio-eua.md) e os resultados do laboratório em `docs/laboratorio/resultados/`.

## 0. Rótulo e escopo

- **Rótulo: confirmatório, nos dados reservados.** Parte desses dados já é pública (os 10-K de exercício de 2025 entregues até hoje e os 8-K entregues depois de 30/04/2026), mas nenhum foi lido: a reserva do laboratório (seção 4 do laboratório) impede a leitura de qualquer 10-K ou 10-Q de exercício de 2025 em diante e de qualquer 8-K posterior a 30/04/2026; nenhum deles é lido antes do registro e do carimbo deste texto e do código.
- **Só não financeiras, só agregados.** As regras de amostra, de exclusão, da versão pública no corte e do desfecho são as do estudo dos EUA registrado (seções 3 a 5 dele), sem mudança, aplicadas aos exercícios de 2025 a 2029.
- **Nenhuma ordem nem lista de companhias por alerta** em nenhum documento; nenhuma célula publicada com menos de 5 companhias; nenhuma recomendação de investimento.
- **A máscara (decisões de Roberto de 08/12/2026):** em todo relatório e JSON publicado, uma contagem de 1 a 4 aparece como "menos de 5", e o zero aparece como 0 ("nenhuma" no texto); uma taxa fica ausente só quando o numerador vai de 1 a 4, e com numerador 0 a taxa é 0. A máscara protege células pequenas, e um zero não identifica nenhuma companhia.

## 1. As perguntas (a)

### 1.1 A pergunta principal (única, sem correção para várias perguntas)

**"O alerta do v1 congelado se liga às republicações dentro dos decis de alavancagem."**

- **População:** as empresa-anos não financeiras avaliadas pelo v1, com a versão pública no corte, nos exercícios da análise (seção 2).
- **Alerta:** o do v1 congelado (M-score acima de −1,78; salto do DPO no decil superior do exercício; juro implícito acima da taxa de referência média do ano mais 10 p.p.; alerta quando pelo menos um sinal dispara), pelas funções registradas, sem mudar nenhuma linha (seção 4).
- **Decis de alavancagem:** a alavancagem é o passivo total sobre o ativo total (`estudo.alavancagem`, congelada); o decil (1 a 10) é calculado dentro de cada exercício, por `qcut` de 10 sobre o rank com o método "first"; a empresa-ano sem alavancagem fica fora da estatística e é contada no relatório.
- **Estatística:** a DR dentro dos decis: em cada um dos 10 decis (juntando os exercícios da análise), a taxa do desfecho entre as empresa-anos em alerta menos a taxa entre as fora de alerta; a média dessas DR, ponderada pelo número de empresa-anos de cada decil; o decil sem nenhuma empresa-ano em alerta ou sem nenhuma fora de alerta fica de fora e é contado no relatório (`us_exp_005.dr_nos_decis`).
- **Erro:** o desvio-padrão (com ddof = 1) da DR dentro dos decis em 10.000 reamostragens de um bootstrap por companhia (cada companhia sorteada com reposição, com todas as suas empresa-anos da análise), que refaz os decis de alavancagem dentro de cada reamostragem, com a semente 20270430 (`poder_alerta.erro_bootstrap`, a mesma regra das simulações que deram os fatores de escala).
- **Estatística z:** z = DR dentro dos decis ÷ erro. **Correção de escala (decisão de Roberto de 07/12/2026, opção (a)):** antes da comparação com a fronteira, z é dividida por **1,08** na intermediária e por **1,06** na final. Os fatores vêm do [`PODER-CALIBRACAO-v1.json`](laboratorio/resultados/PODER-CALIBRACAO-v1.json) (os desvios de z sem efeito, 1,0784 e 1,0615, arredondados a duas casas) e não são estimados de novo.
- **A dependência que o erro cobre e a que não cobre (Gow, Ormazabal e Taylor, 2010; decisão de Roberto de 08/12/2026):** (a) o bootstrap por companhia cobre a dependência da mesma empresa ao longo do tempo; (b) a dependência entre empresas no mesmo exercício (choques comuns, como ondas de republicação) não fica coberta pelo sorteio por companhia, e o desvio de z sem efeito acima de 1 nas simulações (1,0784 na intermediária e 1,0615 na final) é compatível com essa sobra; (c) a solução clássica do artigo, agrupar também por exercício, não é usada porque a intermediária terá 3 exercícios e a final 5, poucos grupos para um erro agrupado por exercício confiável; a correção de escala medida por simulação em 2011 a 2024 é o substituto escolhido, pelo mesmo motivo do artigo: não deixar o erro subestimado gerar falso positivo; (d) as secundárias continuam sem fator, pela decisão de 08/12/2026 (seção 1.2, que manteve a de 07/12/2026). **Outras explicações prováveis para o desvio, que não se excluem (decisão de Roberto de 08/12/2026):** (i) o nulo da simulação sorteia o desfecho de novo dentro de cada exercício e decil de alavancagem, depois de sortear as companhias com reposição: guarda o número de positivas de cada exercício, mas não a ligação entre companhias do mesmo exercício (do mesmo setor, por exemplo), e por isso a sobra de (b) talvez nem esteja na simulação; o desvio pode vir do próprio erro do bootstrap, uma estimativa feita com poucas positivas entre as em alerta em cada decil (676 positivas em 34.984 empresa-anos de 2011 a 2024), o que dá à z caudas mais largas que as da normal; (ii) o ruído de Monte Carlo: cada desvio foi medido em 500 réplicas sem efeito, com erro de cerca de 0,034 (o diagnóstico da calibração deu "anticonservador", no limite). Se (i) estiver certa, a correção de escala não mede a dependência entre empresas que os exercícios de 2025 a 2029 venham a ter.
- **Decisão:** a hipótese nula (nenhuma ligação, DR ≤ 0) é rejeitada, só por eficácia, se a z corrigida ficar igual ou acima da fronteira da análise (seção 3). Se a principal rejeitar na intermediária, o resultado dela fica decidido ali: na final, a DR da principal só é descrita.
- **Referência, sem valor de previsão:** +1,45 p.p. de 2011 a 2024, com limite inferior de +0,98 p.p. (US-EXP-005); o efeito de 2025 em diante pode ser outro.

### 1.2 As secundárias: a família {C1, R2a}, com Holm a 5% (decisão de Roberto de 07/12/2026)

As duas só são testadas na análise final, com os exercícios de 2025 a 2029, **mesmo que a principal pare na intermediária**; nenhuma leitura anterior as testa. **Sem fator de escala** (decisão de Roberto de 07/12/2026): os fatores foram estimados para a estatística da principal, e a família {C1, R2a} rejeitou em 3,0% e 3,2% das réplicas sem efeito. O pré-registro diz que nenhuma das duas, sozinha, é conclusiva.

**Correção de uma frase (decisão de Roberto de 08/12/2026).** A frase original da decisão de 07/12/2026 foi: "Decisão: a correção de escala vale só para a pergunta principal. As secundárias {C1, R2a} usam o erro do bootstrap sem fator." A parte sobre "o erro do bootstrap" estava errada para a C1. Vale o erro de cada teste, como nas simulações de poder que deram as taxas acima: na C1, o erro pela linearização (sanduíche, agrupado por companhia); no R2a, o erro do bootstrap por companhia que refaz os decis. A frase original fica registrada aqui, sem ser apagada; a parte sobre a correção de escala só na principal continua valendo.

- **C1, "a C1 supera a alavancagem":** a C1 é o maior percentil, dentro do exercício, entre o TATA, o DSRI e o salto do DPO, como no US-EXP-005; a estatística é o coeficiente do percentil da C1 (÷ 100) numa logística com as dummies dos decis de alavancagem, com o erro agrupado por companhia pela linearização (sanduíche); z = coeficiente ÷ erro; p unilateral = 1 − Φ(z) (a medida (iii) do PODER v2).
- **R2a, "o alerta do R2a se liga às republicações dentro dos decis de alavancagem":** R2a = [(fornecedores em t − fornecedores em t−1) − fornecedores em t−1 × (custo em t − custo em t−1) ÷ custo em t−1] ÷ ativo médio; o alerta é o decil superior do R2a dentro de exercício × setor (SIC de 2 dígitos; setores com menos de 5 companhias com o R2a juntados em "outros" dentro do exercício), entre as avaliadas pelo v1 que têm o R2a; a direção é a do valor maior. A estatística é a DR dentro dos decis de alavancagem, com o erro do bootstrap por companhia que refaz os decis (10.000 reamostragens, semente 20270430); z = DR ÷ erro; p unilateral = 1 − Φ(z).
- **Holm a 5%:** ordenados os dois p, rejeita-se a do menor se ele for no máximo 0,025; só então a outra, se o p dela for no máximo 0,05.
- **Com um dos dois p ausente (decisão de Roberto de 08/12/2026):** se um dos dois p não puder ser calculado (por exemplo, z não finita), a outra secundária é testada a 0,025 (Bonferroni para a família de 2), e a ausente é relatada como não calculada. Se os dois faltarem, nenhuma é testada, e as duas são relatadas como não calculadas.
- **Poder, com 5 exercícios (bloco gerado do R2a, seção 10 do laboratório):** alguma das duas rejeita em 75% das réplicas com efeito na moldura de 2011 a 2024 e em 92% na de 2018 a 2024; sem efeito, em 3,0% e 3,2%. As ressalvas do bloco valem aqui.

### 1.3 As descrições (sem teste, sem decidir nada)

- **O intervalo das descrições (decisão de Roberto de 08/12/2026):** DR ± 1,96 × o erro do bootstrap por companhia que refaz os decis (10.000 reamostragens, semente 20270430), o mesmo erro da principal; só descrição, sem teste.
- **O jackknife por exercício da principal (decisão de Roberto de 08/12/2026):** a DR dentro dos decis de alavancagem refeita tirando um exercício de cada vez, na intermediária (3 valores: sem 2025, sem 2026 e sem 2027) e na final (5 valores), pela mesma função da principal e com os decis de cada exercício, que não mudam quando outro sai (`calculo.jackknife_por_exercicio`). Mostra se um único exercício carrega o resultado, porque a correção de escala pode não medir a dependência entre companhias de 2025 a 2029 (explicação (i), seção 1.1). Só descrição: não decide nada e não muda as fronteiras. O ensaio não o traz: as saídas guardadas não têm as contagens por exercício e decil, e ele não roda de novo por isso.
- **A variante (d) do US-EXP-008:** o alerta do M-score da variante (d) (M > −1,78) dentro dos decis de alavancagem, pela mesma DR, na final, com o intervalo do bootstrap só como descrição.
- **As leituras anuais:** quando a janela de cada exercício fechar (seção 8), as contagens da amostra e das exclusões, a taxa de alerta do v1, a taxa do desfecho e a DR dentro dos decis do v1 daquele exercício, com o intervalo como descrição. Não decidem nada e não mudam o desenho, o número de exercícios nem as perguntas.
- **Fora, também como descrição (decisão de Roberto de 08/12/2026):** o v2 e a regra boba, que a seção 10 do laboratório listava entre os candidatos de 30/11/2026. A função congelada dos motores (`estudo.motores`) também os calcula, mas nenhum relatório, JSON ou tabela de nenhuma análise os traz, e um teste confere a ausência dos dois em todas as saídas.
- **As contagens das limitações herdadas (seção 7):** os minoritários na alavancagem e a composição do alerta do v1, por exercício.
- **Os decis do Z'':** a DR do alerta do v1 dentro dos decis do Z'' de Altman (a fórmula do produto, como no US-EXP-006 v2), na intermediária e na final, para ver se a ligação com o v1 se mantém dentro de uma medida de saúde financeira (o US-EXP-007 mostrou que a DR do logit não se manteve dentro desses decis).

## 2. Os dados reservados, o desfecho e as datas (b)

- **Os dados reservados:** os 10-K e 10-K/A com data de referência nos exercícios de 2025 a 2029 (o exercício é o ano da data de referência); os 8-K e 8-K/A entregues depois de 30/04/2026; e os 10-Q dos mesmos exercícios. Nenhuma das perguntas usa os 10-Q: o conteúdo deles continua reservado e não é lido; só as datas de entrega deles, que são metadados do `submissions.zip`, entram na contagem da seção 5, item 4.
- **As fontes, com o SHA-256 no manifesto da confirmação (`data/confirmacao_eua_manifesto.csv`):** os trimestres dos Financial Statement Data Sets até o segundo trimestre do ano seguinte ao último exercício da análise (que traz as entregas até o último corte); o `submissions.zip` do EDGAR, com o campo de itens dos 8-K; e a série DFF do FRED até o fim do último exercício (a taxa de referência do juro implícito, como na seção 3.2 do estudo registrado).
- **Os downloads, duas regras (decisão de Roberto de 08/12/2026):** (1) só os trimestres depois de 2025q4 são baixados, uma vez, no dia do cálculo da primeira análise que os lê, e as análises seguintes os reaproveitam pelo SHA-256 do manifesto; os 68 trimestres até 2025q4 não são baixados de novo, e nada sobrescreve os arquivos do estudo registrado. (2) O `submissions.zip` e a DFF são baixados no dia de cada cálculo, numa pasta própria da análise, `data/eua/confirmacao/<análise>/`. A DFF de cada análise é versionada no Git (`data/eua/confirmacao/<análise>/dff.csv`), como a do estudo, com o manifesto; o `submissions.zip` e os trimestres ficam fora do Git, só com o manifesto.
- **A trava dos 68 trimestres (decisão de Roberto de 08/12/2026):** antes de cada análise, o ensaio inclusive, o SHA-256 de cada um dos 68 trimestres até 2025q4 é conferido contra o manifesto do estudo registrado (`data/eua_manifesto.csv`), leia a análise esse trimestre ou não. Se algum faltar ou não bater, o cálculo para, e isso vai para os desvios (seção 6).
- **Arquivo de outro dia:** o `submissions.zip` e a DFF só servem para o cálculo do dia em que foram baixados; um arquivo baixado em outro dia, ou já baixado sem o SHA-256 do manifesto, é recusado, e a recusa vai para os desvios (seção 6).
- **O desfecho:** o episódio de 8-K com o item 4.02 da seção 5 do estudo registrado (o primeiro 8-K 4.02 da companhia abre um episódio; os 8-K e 8-K/A 4.02 dela nos 365 dias seguintes pertencem a ele; cada episódio conta uma vez). A empresa-ano t é positiva se um episódio se abre depois do corte de t e até 12 meses depois dele.
- **O corte e a janela:** o corte é o último dia do quarto mês depois do fim do exercício (`chiocca.corte.data_corte`); a janela vai até o último dia do mesmo mês do ano seguinte (`estudo.fim_da_janela`). Como o exercício é o ano da data de referência, os cortes de um exercício t vão de 31/05/t (fim do exercício em janeiro de t) a 30/04/(t+1) (fim em dezembro), e a última janela fecha em 30/04/(t+2).

| Exercício | cortes, do primeiro ao último | a última janela fecha em | Financial Statement Data Sets até | papel |
| --- | --- | --- | --- | --- |
| 2025 | 31/05/2025 a 30/04/2026 | 30/04/2027 | 2026q2 | leitura anual (descrição) |
| 2026 | 31/05/2026 a 30/04/2027 | 30/04/2028 | 2027q2 | leitura anual (descrição) |
| 2027 | 31/05/2027 a 30/04/2028 | 30/04/2029 | 2028q2 | intermediária (2025 a 2027) e leitura anual |
| 2028 | 31/05/2028 a 30/04/2029 | 30/04/2030 | 2029q2 | leitura anual (descrição) |
| 2029 | 31/05/2029 a 30/04/2030 | 30/04/2031 | 2030q2 | final (2025 a 2029) e leitura anual |

## 3. O desenho sequencial (c)

- **Duas análises da principal:** a intermediária com os exercícios de 2025 a 2027, depois de 30/04/2029, e a final com os de 2025 a 2029, depois de 30/04/2031 (decisão de Roberto de 07/12/2026).
- **Fronteiras:** O'Brien-Fleming pelo gasto de alfa de Lan-DeMets, α(t) = 2 − 2Φ(z₀,₉₇₅ ÷ √t), unilateral de 5%, só para eficácia, sem fronteira de futilidade. Pocock fica só como comparação no texto.
- **A fração de informação, medida sem o desfecho:** t = empresa-anos observadas ÷ empresa-anos planejadas. Observadas: as empresa-anos avaliadas pelo v1, com a versão pública no corte, nos exercícios de 2025 a 2027, contadas antes de qualquer contagem com o desfecho. Planejadas: **12.084**, a média das empresa-anos avaliadas pelo v1 por exercício de 2020 a 2024 vezes 5, do resultado registrado do estudo dos EUA ([`eua_resultado.json`](eua_resultado.json), `por_exercicio`, `avaliadas_v1`), fixada agora, sem olhar nenhum dado reservado.
- **As fronteiras recalculadas com a fração observada:** na intermediária, c₁ = Φ⁻¹(1 − α(t₁)), com t₁ observado. Na final, a fração da intermediária é refeita com as empresa-anos observadas nos 5 exercícios, t₁′ = observadas de 2025 a 2027 ÷ observadas de 2025 a 2029, e a fronteira final c₂ gasta todo o alfa que sobrou, dado que a intermediária não parou: P(Z₁ < c₁ e Z₂ ≥ c₂) = 0,05 − α(t₁), com (Z₁, Z₂) normal bivariada e correlação √t₁′ (`poder_sequencial.fronteiras` e `continua_e_rejeita`). Com a fração planejada da simulação (0,607), c₁ = 2,262 e c₂ = 1,681.
- **Uma regra de borda (decisão de Roberto de 08/12/2026):** se t₁ ficar em 0,95 ou acima (cobertura muito acima da planejada), a intermediária não testa, só descreve, e a final usa a fronteira de 1,645, que é Φ⁻¹(0,95) = 1,64485, sem arredondar.
- **A correção de escala, só na principal:** a z da intermediária é dividida por 1,08, e a da final, por 1,06, antes da comparação com c₁ e c₂ (seção 1.1).
- **Poder do desenho, por simulação (seção 10 do laboratório):** 80,6% com a correção, com 38,8% de chance de parar na intermediária, no efeito de referência; sem efeito, 4,0%. As ressalvas do bloco da calibração valem aqui.

## 4. As definições congeladas, citadas por commit e SHA-256 (d)

Cada definição é chamada sem mudar nenhuma linha. Os arquivos do estudo registrado estão no registro de SHA-256 dele; os do laboratório são citados pelo commit do resultado que os usou, exceto `us_exp_005.py`, `us_exp_006_v2.py` e `us_exp_008.py`, citados pelo commit atual (decisão de Roberto de 08/12/2026): desde o commit do resultado, o diff deles mudou só texto de relatório (anexo A), e as funções que a confirmação chama dão a mesma saída nos dois commits, em dados sintéticos (`tests/test_confirmacao_eua_equivalencia.py`).

| O quê | Arquivo | Commit | SHA-256 do arquivo nesse commit |
| --- | --- | --- | --- |
| Registro do código do estudo dos EUA | `docs/eua_codigo_congelado.json` | `dd9b662` | `90144581d635f8c9a30529a5e7f4565e534567fc334fbc48ce6b80d525e3d355` |
| O mapa congelado das contas para as tags us-gaap | `chiocca/eua/mapa.py` | `dd9b662` | `978ac768d29f1b0a44c7b7bd9fb20c16b1cd201045a8a7bd8516dac42fe8c374` |
| A amostra, a versão pública no corte, a alavancagem, os sinais, o episódio e a janela | `chiocca/eua/estudo.py` | `dd9b662` | `6440c49a6ede796e51f2b6c3d7e1c2b63201bd939afe1507feb87c652b0f4ffa` |
| As entregas e os itens dos 8-K | `chiocca/eua/itens.py` | `dd9b662` | `33e827bf1a7739ca9d680616bdbda5b159daff80be004016d2bb3c4b46a6ee53` |
| O v1 (registro do estudo 2 do Brasil) | `docs/estudo_2_codigo_congelado.json` | `dd9b662` | `e2cc43d657370351821c8820218d6e1bb4e6fcbd105888dcbc6e998b0a8f20bf` |
| O bootstrap por companhia e a DR | `chiocca/v2/estudo2/secundaria.py` | `dd9b662` | `78dc24103da04f150112750d2e965371441baa2698334e33f40f876646531329` |
| A DR dentro dos decis, os decis e a C1 | `chiocca/laboratorio/eua/us_exp_005.py` | `771813d` | `08eddf85c501b0b4b98875af9fc03554dd53def97a4d02b3e3d11d3c34920c72` |
| A medida (iii) da C1 (logística com o erro por linearização) | `chiocca/laboratorio/eua/poder.py` | `a8e47d2` | `cf8ac7495bd7c4fa04d3584ac04acf37dc1794099eba7c8353bc29f989503ed4` |
| O erro do bootstrap que refaz os decis | `chiocca/laboratorio/eua/poder_alerta.py` | `a8e47d2` | `94eb5911d14ccdefcf753ad9ffe1625a8f87526404a7d13614b062efeee0fb25` |
| O R2a, as tags dele, o alerta por exercício × setor e o Z'' | `chiocca/laboratorio/eua/us_exp_006_v2.py` | `3b52f57` | `527b7f2c449028a5d1ba5f6bb4eccd9a595df3f9967010fe4eea42fc14506a1c` |
| A variante (d) do M-score | `chiocca/laboratorio/eua/us_exp_008.py` | `0dd7115` | `5a87c5c3acfe63fdf440703329fc78ef6e263d773fbfd920bce9b827592b4de4` |
| As fronteiras de Lan-DeMets | `chiocca/laboratorio/eua/poder_sequencial.py` | `49c1211` | `fb1e54f2d8eeefe7696230b6df70d16323c360bc561ff8b3cee5e75cbf40dd68` |
| A correção de Holm | `chiocca/laboratorio/eua/poder_r2a.py` | `f55b7fc` | `38b7f5c6e45feb1baa79e7dea0748e9d7d41056e09fe926b08c83ca971439867` |
| Os fatores de escala | `docs/laboratorio/resultados/PODER-CALIBRACAO-v1.json` | `1d521d5` | `61ee64a991aa447d5e31c409278795bbe16495ed09b1e4aaec0faf3df3340e84` |

- **As tags:** as do mapa congelado para o v1 (seções 3.1 a 3.1.3 do estudo registrado) e as do R2a no `us_exp_006_v2.py` acima. Nenhuma tag nova entra, nem para cobrir tag que a taxonomia nova troque (seção 5).
- **A semente:** 20270430, em todo sorteio.
- **O código da confirmação** (seção 9) entra num registro de SHA-256 próprio, com estes arquivos e com todos os arquivos do laboratório que o cálculo chama e tudo o que eles importam (decisão de Roberto de 08/12/2026), antes do carimbo. A partir do congelamento, esses arquivos do laboratório não mudam, e trabalho novo do laboratório vai para arquivos novos (seção 2 do [laboratório dos EUA](laboratorio-eua.md)).

## 5. Regras escritas agora para problemas previsíveis nos dados (e)

1. **Mudança da taxonomia XBRL a partir de 2025.** As tags do mapa e do R2a não mudam. Uma conta que a companhia passe a declarar só com uma tag fora do mapa fica ausente, e o sinal que depende dela fica não calculável, pelas regras congeladas. O relatório traz, por exercício, a cobertura de cada conta do mapa ao lado da média de 2020 a 2024; uma queda é limite declarado, nunca motivo para trocar a tag.
2. **Tags que desaparecem.** A mesma regra: nenhuma substituta; a cobertura vai para o relatório. Se uma conta necessária ao alerta do v1 cair abaixo de metade da cobertura de 2020 a 2024 num exercício, o relatório diz isso no resumo, ao lado do resultado.
3. **Mudança de formato dos arquivos da SEC.** Antes de cada cálculo, uma conferência de formato lê só os nomes dos arquivos e as linhas de cabeçalho dos trimestres novos e do `submissions.zip`, sem nenhuma linha de dados, como as leituras de formato do estudo registrado. Se o formato mudou, uma emenda de formato (seção 6) adapta só a leitura das colunas, nunca as tags, as regras ou as estatísticas, e é carimbada antes de qualquer número ser lido.
4. **Companhias que saem da bolsa ou deixam de entregar.** A empresa-ano entra se tem a versão pública no corte, como no estudo registrado; a saída da bolsa, a fusão ou o fim das entregas durante a janela não a tiram da amostra nem viram desfecho: só um episódio de 8-K 4.02 na janela faz dela positiva. O relatório conta, por exercício, as empresa-anos cuja companhia não entregou nenhum 10-K, 10-Q ou 8-K depois do corte. A contagem lê do `submissions.zip` só o formulário e a data de cada entrega, que são metadados, sem abrir o conteúdo de nenhuma delas (decisão de Roberto de 08/12/2026).
5. **Janelas que não fecham na data.** O cálculo nunca vem antes da data da tabela (seção 8); se os dados que cobrem a janela inteira não estiverem disponíveis no dia (um trimestre dos Financial Statement Data Sets não publicado, o `submissions.zip` fora do ar), o cálculo espera até que estejam, e a data real vai para o relatório. Um trimestre ainda não publicado faz o download falhar: os arquivos já baixados ficam no manifesto, e o cálculo espera até o trimestre sair (decisão de Roberto de 08/12/2026). As janelas não mudam. Se a final não puder ser calculada até 30/04/2032, ela é relatada como não feita: o resultado da intermediária, se houver, fica sozinho, e as secundárias ficam sem teste.
6. **Cobertura menor que a esperada.** O desenho não muda: a fração de informação mede a cobertura, e as fronteiras são recalculadas com ela (seção 3). O relatório traz a fração observada e diz, em palavras, que um nulo com cobertura menor diz menos. A fração esperada, contra a qual a observada é comparada, é 0,607 na intermediária (a planejada da simulação) e 1 na final; a frase aparece quando a observada fica abaixo da esperada (decisão de Roberto de 08/12/2026). Se a fração da intermediária ficar abaixo de 0,30, a intermediária testa do mesmo jeito (a fronteira de O'Brien-Fleming fica alta e gasta pouco alfa). Com uma fração tão baixa que o alfa gasto arredonda para zero no cálculo (t₁ abaixo de cerca de 0,0565), a fronteira c1 fica infinita: a intermediária testa, mas não pode parar, e a final gasta os 5% inteiros (c2 = 1,64485); essa leitura do limite saiu do teste sintético do ensaio (decisão de Roberto de 08/12/2026).
7. **A série DFF.** Baixada do FRED no dia do cálculo; se o FRED deixar de publicá-la, a mesma série da publicação H.15 do Federal Reserve, com a troca anotada como desvio.
8. **O item 4.02.** Se a SEC renumerar ou trocar os itens do 8-K, uma emenda de formato liga o item novo ao 4.02 pelo texto da regra da SEC, antes de qualquer leitura dos 8-K da análise.

## 6. Desvios e emendas (f)

- **Desvio** é qualquer diferença entre o que foi feito e este texto, depois de registrado: uma data, um dado, uma linha de código, uma regra. Cada desvio vai para a seção "Desvios" do relatório da análise em que aconteceu, com o quê, por quê, quando e o efeito esperado no resultado, e para um registro em JSON versionado, com o commit.
- **Emenda antes de qualquer leitura dos dados reservados** (até a leitura anual de 2025): escrita em PT e EN, com o motivo, aprovada por Roberto, num commit próprio e carimbada com o OpenTimestamps antes da leitura. Pode mudar qualquer regra.
- **Depois da primeira leitura dos dados reservados:** só emendas de formato (seção 5, itens 3 e 8), carimbadas antes da leitura dos dados que elas afetam. Nenhuma emenda muda as perguntas, as estatísticas, as fronteiras, os fatores, a semente nem as definições da seção 4. Se uma mudança dessas for inevitável, o resultado é relatado pelas duas regras, a registrada como a principal.
- **Publicação de qualquer resultado:** a intermediária, a final e as leituras anuais são publicadas em PT e EN, positivas ou nulas, até 30 dias depois de cada cálculo, fora do README e do produto até decisão de Roberto.
- **Os caminhos (decisão de Roberto de 08/12/2026):** um JSON único e completo por análise, só com agregados, e o relatório em PT dela em `docs/confirmacao-eua/` (`<análise>.json` e `<análise>.md`), e o relatório em EN em `docs/en/us-confirmation/` (`<análise>.md`); o registro de desvios em `docs/confirmacao-eua/desvios.json`, criado vazio no congelamento. Nenhum desses arquivos é criado antes do congelamento: o código recusa escrever nessas pastas antes do registro com o carimbo, e o ensaio nunca escreve nelas.

## 7. Limitações herdadas do estudo registrado

O código do estudo dos EUA está congelado (seção 4), e a confirmação o chama sem mudar nenhuma linha: as ressalvas registradas ao lado do resultado, em [`eua-depois-do-resultado.md`](eua-depois-do-resultado.md), passam para a confirmação sem correção (decisão de Roberto de 08/12/2026). As contagens abaixo são só descrição, sem o desfecho: nenhuma é teste, e nenhuma muda as perguntas. Contagem de 1 a 4 empresa-anos aparece como "menos de 5", e o zero, como 0.

- **(a) Os minoritários na alavancagem (EUA-06e).** A alavancagem, que define os decis da pergunta principal e das secundárias, usa o passivo total do mapa congelado: `Liabilities`; se falta, o passivo mais o patrimônio menos o patrimônio com minoritários; se este também falta, a alternativa, o passivo mais o patrimônio menos o patrimônio sem minoritários (`StockholdersEquity`), que pode pôr os minoritários no passivo e deixar a alavancagem maior que pelo texto registrado. No estudo registrado, de 2011 a 2024, a alternativa entrou em 6.961 das 50.255 empresa-anos não financeiras, e no máximo 132 delas informavam minoritários em outra tag. Em cada análise, o relatório conta, por exercício, as empresa-anos em que a alternativa foi usada, pela origem do passivo total que o mapa congelado devolve.
- **(b) A cobertura do M-score e a composição do alerta do v1 (EUA-03).** No estudo registrado, o M-score foi calculável em 16,7% das não financeiras de 2011 a 2024, e o alerta do v1 americano veio quase todo do salto do DPO e do juro implícito: dos 4.798 alertas, 2.867 só pelo DPO, 1.268 só pelo juro implícito, 429 só pelo M-score e 234 por mais de um sinal. A DR da pergunta principal mede, então, sobretudo o DPO e o juro implícito. Em cada análise, o relatório conta, por exercício, as empresa-anos com o M-score calculável e quantos alertas vêm de cada sinal: só o M-score, só o DPO, só o juro implícito e mais de um.
- **(c) Os juros pagos (EUA-02).** Vale a interpretação do mapa congelado: o caixa operacional é o apresentado, com os juros pagos dentro, como no US GAAP, sem o ajuste do v1 brasileiro, que os move para o financiamento. Isso muda o TATA, que entra no M-score: a confirmação não mede exatamente o mesmo v1 do Brasil, e nada é ajustado.
- **(d) A descrição dos AAERs (EUA-01).** Não se aplica: o desvio estava no universo do v2 e da regra boba na descrição dos casos de AAER, que a confirmação não tem, e não toca o episódio de 8-K com o item 4.02 nem o código dele.

## 8. Calendário (g)

| Data | Etapa |
| --- | --- |
| 26/02/2027 (sexta) | Os candidatos do laboratório escolhidos (feito em 07/12/2026: a C1 e o R2a como secundárias). |
| até 15/03/2027 (decisão de Roberto de 08/12/2026) | O código da confirmação pronto, testado em dados sintéticos e no ensaio (seção 9), e este texto revisto por Roberto. |
| até 31/03/2027 (quarta) | O texto registrado (o commit de registro), o código congelado (o registro de SHA-256) e os dois carimbados com o OpenTimestamps. |
| 03/05/2027 (segunda) | Leitura anual de 2025 (descrição): o primeiro dia útil depois de 30/04/2027; baixar o `submissions.zip`, os trimestres até 2026q2 e a DFF nesse dia. |
| 01/05/2028 (segunda) | Leitura anual de 2026 (descrição); trimestres até 2027q2. |
| 01/05/2029 (terça) | A intermediária (2025 a 2027) da principal e a leitura anual de 2027; trimestres até 2028q2. |
| 01/05/2030 (quarta) | Leitura anual de 2028 (descrição); trimestres até 2029q2. |
| 01/05/2031 (quinta) | A final (2025 a 2029): a principal, se não parou, as secundárias com Holm e as descrições; trimestres até 2030q2. |

Até a final, a reserva do laboratório continua: nenhum experimento do laboratório lê os dados reservados.

## 9. Plano do código da confirmação

### 9.1 O que já existe e pode ser reaproveitado

- **Do estudo registrado (congelado):** a leitura dos trimestres com o filtro do exercício antes de abrir os números (`estudo.le_trimestre`, que recebe os exercícios como parâmetro), a versão pública no corte (`estudo.versoes`), as empresa-anos (`estudo.empresa_anos`, com a série DFF como parâmetro), os motores (`estudo.motores`), a alavancagem, o episódio (`estudo.episodios`, com a última data como parâmetro), a janela (`estudo.fim_da_janela`) e o desfecho (`estudo.desfecho`), e o bootstrap por companhia do estudo 2.
- **Do laboratório:** a DR dentro dos decis, os decis e a C1 (`us_exp_005`), a logística com o erro por linearização (`poder`), o erro do bootstrap que refaz os decis (`poder_alerta`), o R2a e o Z'' (`us_exp_006_v2`), a variante (d) (`us_exp_008`), as fronteiras (`poder_sequencial`), Holm (`poder_r2a`), a procedência e o manifesto (`procedencia`), e a reserva (`reserva`), que hoje filtra só até 2024.

### 9.2 O que falta

1. **Um pacote próprio, fora do laboratório (`chiocca/confirmacao_eua/`, decisão de Roberto de 08/12/2026),** que chama as funções acima sem mudar nenhuma linha delas e acrescenta só o que falta.
2. **A leitura das entregas depois de 30/04/2026:** `itens.entregas` (congelada) descarta toda entrega posterior a 30/04/2026 por uma constante, e os trimestres de `fsds.TRIMESTRES` vão até 2025q4. A confirmação precisa de uma leitura com a data-limite como parâmetro, com um teste que mostra a saída idêntica à da congelada com o limite de 30/04/2026 (nos dados sintéticos, no CI, e no `submissions.zip` local do cálculo único, fora do CI).
3. **Uma reserva por análise:** cada análise só abre os exercícios e as datas dela (por exemplo, na intermediária, os exercícios até 2027 e os 8-K até 30/04/2029) e recusa o resto, com a conferência depois da leitura, como a reserva do laboratório.
4. **Os downloads datados:** o `submissions.zip`, os trimestres e a DFF baixados só a partir da data da tabela da seção 8 (recusa antes), com o SHA-256 no manifesto.
5. **A fração de informação, as fronteiras, a correção de escala e a decisão** da principal; Holm na final; as descrições; as contagens das limitações herdadas (seção 7); e o relatório em PT e EN gerado do JSON, com teste.
6. **O registro de SHA-256 da confirmação** e o teste que falha com qualquer mudança, como `tests/test_eua_congelado.py`. O módulo que gera e confere o registro já existe (`chiocca/confirmacao_eua/registro.py`, decisão de Roberto de 08/12/2026), mas o registro e o teste do congelamento só são gravados no congelamento ([lista de verificação](confirmacao-eua-congelamento.md)).
7. **O comando do cálculo de verdade de cada análise** (`python -m chiocca.confirmacao_eua.comando <análise>`, decisão de Roberto de 08/12/2026): uma análise por vez, pelo nome da tabela da seção 8 (as leituras anuais, a intermediária e a final), que recusa rodar antes do registro, do carimbo e da data da tabela, sem criar o cliente da SEC nem pedir nada, e nunca sobrescreve o JSON de uma análise. Já existe, testado só com dados sintéticos e um cliente falso, e nunca rodou de verdade.

### 9.3 Como testar só com os dados de 2011 a 2024

- **No CI:** só dados sintéticos, com um caso montado à mão para cada regra (a janela, o episódio, a fração, as fronteiras, a correção, Holm, a recusa da reserva), como o exemplo à mão do estudo registrado.
- **O ensaio, fora do CI:** o pipeline inteiro com os exercícios de 2018 a 2022 no lugar dos de 2025 a 2029, deslocando tudo 7 anos: a intermediária com 2018 a 2020 "depois de 30/04/2022", só com os trimestres até 2021q2 e os 8-K até 30/04/2022; a final com 2018 a 2022 "depois de 30/04/2024", com os trimestres até 2023q2 e os 8-K até 30/04/2024; as planejadas pela média de 2013 a 2017 vezes 5. Os dados de 2018 a 2022 já foram vistos no laboratório e no resultado registrado: os números do ensaio não são evidência e só conferem o código. As contagens de empresa-anos e as DR de cada exercício do ensaio têm de bater com as do resultado registrado e do US-EXP-005 nos mesmos exercícios; a diferença, se houver, é explicada antes do congelamento. Por desenho, as empresa-anos e as sem versão pública de cada exercício contam só as entregas dentro dos trimestres da análise e não se comparam com uma leitura posterior, que abre mais trimestres (decisão de Roberto de 08/12/2026; no ensaio, as diferenças contra o resultado registrado, que abriu todos os trimestres até 2025q4, ficaram explicadas assim, e a amostra avaliada não mudou).
- **Nenhum dado reservado é lido antes do registro e do carimbo:** o ensaio usa só os arquivos já baixados (os 68 trimestres até 2025q4, com o SHA-256 conferido contra o manifesto do estudo, o `submissions.zip` do cálculo único e a DFF do estudo), pela reserva da confirmação (`chiocca.confirmacao_eua.reserva`), que recusa ao ensaio qualquer exercício de 2025 em diante, qualquer 8-K posterior a 30/04/2026 e qualquer trimestre depois de 2025q4, como a reserva do laboratório.
- **As saídas do ensaio (decisão de Roberto de 08/12/2026):** só agregados. As saídas inteiras de cada análise ficam fora do Git; no Git, só o resumo da comparação e um relatório curto, em PT e EN, rotulado "ensaio do código, não é resultado" (`python -m chiocca.confirmacao_eua.ensaio`). A referência de cobertura da seção 5 (a média de 2020 a 2024) é calculada antes do ensaio, com dados reais e os exercícios só até 2024, e fica versionada.
- **Prazo:** o código pronto, congelado e carimbado junto com o texto até 31/03/2027.

## 10. Decisões de Roberto de 08/12/2026

Roberto aceitou, em 08/12/2026, as 12 recomendações de Claude; abaixo, cada decisão e o que foi escolhido.

1. **O nome deste arquivo:** `docs/pre-registro-confirmacao-eua-rascunho.md`, com o EN em `docs/en/us-confirmation-preregistration-draft.md`; no registro, sem o "-rascunho".
2. **O erro das secundárias:** a linearização (sanduíche, agrupado por companhia) na C1 e o bootstrap por companhia que refaz os decis no R2a, como nas simulações de poder. A frase de 07/12/2026 sobre "o erro do bootstrap" estava errada para a C1; a correção, com a frase original, está na seção 1.2.
3. **As reamostragens:** 10.000, com a semente 20270430, na principal e no R2a.
4. **A estatística z da principal:** pelo desvio do bootstrap, e não pelo percentil.
5. **As empresa-anos planejadas:** 12.084, a média de 2020 a 2024 vezes 5.
6. **A regra de borda da fração:** com t₁ em 0,95 ou acima, a intermediária só descreve, e a final usa a fronteira de 1,645.
7. **O v2 e a regra boba:** ficam fora, também como descrição.
8. **O prazo final para dados atrasados:** 30/04/2032.
9. **O ensaio:** com os exercícios de 2018 a 2022 e as planejadas pela média de 2013 a 2017 vezes 5 (seção 9.3).
10. **A publicação:** todo resultado, positivo ou nulo, em PT e EN, em até 30 dias depois de cada cálculo.
11. **O lugar do código:** o pacote `chiocca/confirmacao_eua/`, fora do laboratório, porque o laboratório é exploratório.
12. **As datas:** o código e o texto prontos para a revisão de Roberto até 15/03/2027; o registro, o congelamento e o carimbo até 31/03/2027.

Na mesma data, Roberto pediu a seção 7 (as limitações herdadas do estudo registrado) e o código da confirmação, a começar pela lista da seção 9.2.

## 11. Referências

Só citação: nenhum código nem dado dessas fontes entra no repositório. As referências do laboratório estão na seção 11 do [laboratório dos EUA](laboratorio-eua.md).

- Gow, I. D., Ormazabal, G. e Taylor, D. J. (2010). Correcting for Cross-Sectional and Time-Series Dependence in Accounting Research. *The Accounting Review* 85(2):483-512. DOI `10.2308/accr.2010.85.2.483`.

## Anexo A. Os arquivos do laboratório citados pelo commit atual (seção 4)

Decisão de Roberto de 08/12/2026. Para cada arquivo, o diff desde o commit do resultado, definição por definição do nível de cima do arquivo, pela árvore sintática: tudo o que mudou só gera o relatório curto ou a nota posterior, e nada do que a confirmação chama mudou, nem o que essas definições usam dentro do arquivo. O teste `tests/test_confirmacao_eua_equivalencia.py` refaz esta tabela a partir do Git e confere que as funções chamadas pela confirmação dão a mesma saída nos dois commits, em dados sintéticos.

| Arquivo | Commit do resultado | Commit atual | Linhas | O que mudou (só texto de relatório) | O que a confirmação chama (igual nos dois commits) |
| --- | --- | --- | --- | --- | --- |
| `us_exp_005.py` | `e664e85` | `771813d` | +175 −1 | a docstring do módulo, `__doc__` (o uso da opção da nota posterior); `gera_documentos`, que passa a gravar o relatório curto; o bloco `__main__`, com a nota posterior; e, novos, `RELATORIOS`, `_lista`, `premissas_da_leitura`, `relatorio`, `NOTA_HISTORICO`, `COMANDO_DA_NOTA`, `nota_do_historico` e `le_nota` | `decis` e `dr_nos_decis` |
| `us_exp_006_v2.py` | `c8e40fe` | `3b52f57` | +121 −2 | uma linha do texto de `documento` (o nome da unidade na nota dos "outros"); `gera_documentos`, que passa a gravar o relatório curto; e, novos, `RELATORIOS`, `DR_REGISTRADA_DO_V1`, `ORDEM_DA_PARTE_A`, `premissas_da_leitura` e `relatorio` | `r2a`, `z2`, `RETIDOS`, `EBIT` e `IMPOSTO` |
| `us_exp_008.py` | `7ae0257` | `0dd7115` | +123 −1 | `gera_documentos`, que passa a gravar o relatório curto; e, novos, `RELATORIOS`, `_cel`, `premissas_da_leitura` e `relatorio` | `calcula_variantes`, `CANDIDATAS` e `TAGS` |
