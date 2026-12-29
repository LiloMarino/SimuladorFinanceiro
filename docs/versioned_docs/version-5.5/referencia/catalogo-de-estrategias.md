---
description: As doze estratégias automáticas, os parâmetros com padrão e limite, as regras de escolha de ações, a alavancagem e a nota de cada configuração pronta.
---

# Catálogo de estratégias

Consulta rápida das estratégias do modo automático. Como ligar e acompanhar uma está em [Estratégias](../como-usar/estrategias.md), e como comparar várias sobre anos de mercado está em [Backtest](../como-usar/backtest.md). Os mesmos nomes valem para os bots da sala e para o [bot pela API](../como-usar/bot-pela-api.md).

## As doze estratégias

| Estratégia | Grupo | O que faz |
| --- | --- | --- |
| Comprar e segurar | Referência | Põe o caixa em ações e nunca vende |
| Renda fixa | Referência | Aplica o caixa em renda fixa pelo indexador e prazo escolhidos |
| Rebalanceamento por meta | Referência | Mantém a carteira nas fatias definidas e corrige quando ela se afasta |
| Cruzamento de médias 50/200 | Tática | Compra quando a média curta cruza acima da longa e vende quando cruza abaixo |
| IFR (RSI) | Tática | Compra quando o preço caiu demais e vende quando subiu demais |
| Bandas de Bollinger | Tática | Compra abaixo da banda de baixo e vende acima da banda de cima |
| Termômetro do mercado | Tática | Junta quatro indicadores numa nota e age quando ela passa do limite |
| Rompimento com volume | Tática | Compra quando o preço passa da máxima recente com volume alto |
| Momentum de 12 meses | Tática | Fica, todo mês, com as ações que mais subiram em 12 meses |
| Dividendos | Tática | Fica com as ações que mais pagaram proventos em 12 meses |
| Cotas de gestoras | Tática, exige as Gestoras | Compra cotas de gestoras negociadas abaixo do valor justo |
| Estatais | Tática, exige o Governo | Compra estatais negociadas abaixo do valor justo |

Referências são a régua de comparação, e táticas reagem ao preço. Todas, menos a Renda fixa, aceitam [alavancagem](#alavancagem). **Cotas de gestoras** não opera uma conta de gestora e só existe em sala com as Gestoras ligadas; **Estatais** só existe com o Governo ligado. Nenhuma das duas entra no [backtest](../como-usar/backtest.md).

## Parâmetros

Os limites abaixo são os aceitos pelo formulário. Os parâmetros de escolha de ações e de alavancagem, comuns a quase todas, vêm nas seções seguintes.

### Comprar e segurar

| Parâmetro | Padrão | Limite |
| --- | --- | --- |
| Como escolher o ativo | Lista própria | ver [regras de escolha](#regras-de-escolha-de-ações) |
| Quantidade de ações | 1 | 1 a 15, em partes iguais |
| Incluir cotas de gestoras | Ligado | liga e desliga; ver [cotas nas regras](#cotas-de-gestoras-nas-regras) |
| Ativo | BOVA11 | qualquer ativo da partida |

A escolha é feita uma vez, no primeiro dia de negociação. BOVA11 é um ETF, um fundo que reproduz um índice (aqui, o Ibovespa). Se a partida não tem BOVA11, o padrão vira a ação mais negociada.

### Renda fixa

| Parâmetro | Padrão | Opções |
| --- | --- | --- |
| Indexador | CDI | CDI, SELIC (o Tesouro Selic), IPCA+, Prefixado |
| Vencimento | Qualquer (a melhor taxa líquida de imposto) | Liquidez diária, 1, 2, 3, 5, 10 ou 20 anos |

Sem oferta no dia, o caixa fica parado. Um título que vence devolve o dinheiro, que é reaplicado no dia seguinte. Numa partida com [Banco](../como-usar/bancos.md#bancos-de-bot), os bots que usam esta ou outra estratégia com renda fixa em CDI também compram título dos bancos da sala quando ele paga mais depois do IR. Com CDI e qualquer vencimento, é a régua de comparação das outras. Não aceita alavancagem.

### Rebalanceamento por meta

| Parâmetro | Padrão | Limite |
| --- | --- | --- |
| Alvos | 60% em BOVA11, o resto em renda fixa de liquidez diária | cada alvo de 1% a 100% |
| Desvio máximo de um item | 5 pontos percentuais | 1 a 20 |
| Desbalanceamento máximo | 8 pontos percentuais | 1 a 30 |
| Aplicar o caixa quando passar de | R$ 1.000 | R$ 1 a R$ 1.000.000 |
| Incluir cotas de gestoras | Ligado | liga e desliga; vale para os alvos de ações pela regra |

Os tipos de alvo são ações (uma, ou uma lista pela regra), CDI de liquidez diária, Tesouro Selic, Tesouro prefixado, Tesouro IPCA+ e conta em dólar. A renda fixa de liquidez diária recebe o que falta para 100%: com BOVA11 a 40%, um FII a 20% e uma ação a 10%, ficam 30% em renda fixa.

O **desvio máximo** olha um item por vez: com meta de 60% e limite de 5 pontos, a estratégia age acima de 65% ou abaixo de 55%. O **desbalanceamento máximo** olha a carteira inteira, pela raiz da soma dos quadrados dos desvios: com desvios de +4, +3 e -5, a conta dá raiz de 50, cerca de 7,1. Com limite de 8, a estratégia fica quieta; com limite de 7, age. O **caixa** só é aplicado acima do valor definido: R$ 400 esperam, R$ 1.230 são aplicados.

### Cruzamento de médias 50/200

| Parâmetro | Padrão | Limite |
| --- | --- | --- |
| Média curta | 50 dias | 5 a 100 |
| Média longa | 200 dias | 50 a 400, maior que a curta |
| Quanto do caixa por compra | 20% | 5% a 100% |

Compra no cruzamento para cima e vende tudo daquele ativo no cruzamento para baixo. Ex.: a média de 50 dias a R$ 32 cruza acima da de 200 dias, a R$ 31: compra. Com R$ 10.000 de caixa e 20%, cada compra gasta até R$ 2.000.

### IFR (RSI)

| Parâmetro | Padrão | Limite |
| --- | --- | --- |
| Período | 14 dias | 2 a 50 |
| Comprar abaixo de | 30 | 5 a 50 |
| Vender acima de | 70 | 50 a 95, maior que o nível de compra |
| Quanto do caixa por compra | 20% | 5% a 100% |

O IFR vai de 0 a 100 e mede quanto do movimento recente foi de alta. Perto de 25 houve uma queda forte (compra); perto de 75, uma alta forte (venda). A explicação completa está em [indicadores técnicos](./indicadores-tecnicos.md).

### Bandas de Bollinger

| Parâmetro | Padrão | Limite |
| --- | --- | --- |
| Janela da média | 20 dias | 10 a 60 |
| Largura da banda | 2,0 desvios (20 décimos) | 1,0 a 3,0 (10 a 30 décimos) |
| Quanto do caixa por compra | 20% | 5% a 100% |

Com média de R$ 20, desvio de R$ 1 e largura de 2 desvios, a banda vai de R$ 18 a R$ 22. Compra abaixo da banda de baixo e vende acima da de cima.

### Termômetro do mercado

| Parâmetro | Padrão | Limite |
| --- | --- | --- |
| Comprar com nota acima de | 30 centésimos (0,30) | 0 a 100 |
| Vender com nota abaixo de | -30 centésimos (-0,30) | -100 a 0 |
| Quanto do caixa por compra | 20% | 5% a 100% |

Quatro indicadores votam de -1 a +1, e a nota do ativo é a média dos votos. IFR até 30 dá +1 e a partir de 70 dá -1; o preço 10% acima da média de 200 dias dá +1 e 10% abaixo dá -1; o preço na banda de Bollinger de baixo (janela de 20 dias) dá +1 e na de cima dá -1; a linha do MACD 1% do preço acima do sinal dá +1 e abaixo dá -1. Votos de +1, +0,5, 0 e -0,5 dão nota 0,25. Com limite de compra de 0,30, a nota 0,25 espera e a 0,40 compra; com limite de venda de -0,30, a nota -0,20 segura e a -0,40 vende.

### Rompimento com volume

| Parâmetro | Padrão | Limite |
| --- | --- | --- |
| Máxima de | 20 dias | 5 a 100 |
| Volume mínimo | 150% do volume médio | 100% a 500% |
| Mínima de saída | 10 dias | 5 a 50 |
| Quanto do caixa por compra | 20% | 5% a 100% |

Compra quando o fechamento passa da máxima recente (sem contar hoje) com volume acima do mínimo, e vende quando cai abaixo da mínima de saída. Ex.: máxima de 20 dias a R$ 30, fechamento a R$ 31 e volume de 150% da média: compra.

### Momentum de 12 meses

| Parâmetro | Padrão | Limite |
| --- | --- | --- |
| Quantas ações | 3 | 1 a 10 |

Todo mês, no primeiro dia de negociação, fica com as ações de maior retorno em 12 meses (252 pregões; de R$ 20 para R$ 25 são 25%), em partes iguais. Ações que caíram no ano ficam de fora, e a sobra fica em caixa. Com 3 ações e R$ 30.000, cada uma recebe até R$ 10.000.

### Dividendos

| Parâmetro | Padrão | Opções |
| --- | --- | --- |
| Quantidade de ações | 5 | 3 a 10 |
| Incluir cotas de gestoras | Ligado | liga e desliga; ver [cotas nas regras](#cotas-de-gestoras-nas-regras) |
| Revisão da lista | Anual, contada do dia em que ligou | Semestral ou anual |

Fica, em partes iguais, com as ações de maior rendimento de proventos em 12 meses (dividend yield: R$ 1 de dividendo numa ação de R$ 10 é 10%; numa de R$ 50 é 2%). Reaplica os proventos na menor posição. Se nenhuma pagou, tenta de novo no mês seguinte. O rendimento olha o passado e não garante o futuro.

### Cotas de gestoras

| Parâmetro | Padrão | Limite |
| --- | --- | --- |
| Público | Só desempenho e ágio | Só desempenho e ágio, Renda ou Crescimento |
| Parte do patrimônio em cotas | 40% | 5% a 100% |
| Teto por gestora | 15% | 1% a 100% |

Opera até um quarto do teto por dia, e o resto vai para renda fixa de liquidez diária. Estima o valor da cota pelo patrimônio por cota mais ou menos um prêmio (o dobro do que a gestora rendeu acima do CDI nos últimos 126 pregões, limitado a 20%, mais uma opinião do dia de até 5%) e nunca paga mais de 1,2 vez o patrimônio por cota. Na sobra de uma emissão, o ágio que a cota tinha antes do anúncio também conta como valor.

Com o **Público** em Renda ou Crescimento, o prêmio positivo e o ágio são multiplicados pelo [fator daquele público](../como-funciona/gestoras.md#os-dois-públicos), de até 1,5, antes de virarem valor; a opinião do dia soma depois e o teto de 1,2 vez continua. Ex.: cota de R$ 100,00 que rendeu 5% acima do CDI tem prêmio de 10%; numa gestora com fator 1,3 para o público escolhido, o prêmio vira 13% e a cota vale R$ 113,00. Sem desempenho acima do CDI, esse bot não compra, e vende pela mesma regra do padrão.

P/VP de 1,10 quer dizer ágio de 10% sobre o patrimônio por cota. Veja [Gestoras](../como-usar/gestoras.md).

### Estatais

| Parâmetro | Padrão | Limite |
| --- | --- | --- |
| Parte do patrimônio em estatais | 30% | 5% a 100% |
| Teto por estatal | 10% | 1% a 100% |

Opera até um quarto do teto por dia e compara o preço com o valor justo por ação, mais ou menos uma opinião do dia de até 5%. Ex.: valor justo de R$ 25,10 e preço de R$ 23,00 é um desconto de 8%: compra. O resto vai para renda fixa de liquidez diária. Veja [Governo & Política](../como-usar/governo.md).

## Regras de escolha de ações

Cruzamento de médias, IFR, Bollinger, Termômetro do mercado, Rompimento com volume, Momentum de 12 meses e Comprar e segurar escolhem as ações por uma regra, com os parâmetros abaixo.

| Parâmetro | Padrão | Limite |
| --- | --- | --- |
| Como escolher as ações | Mais negociadas | uma das regras da tabela seguinte |
| Tamanho da lista | 10 | 3 a 15 |
| Incluir cotas de gestoras | Ligado | liga e desliga |
| Ações da lista própria | as 10 mais negociadas da partida | até 30 tickers |

| Regra | Escolhe |
| --- | --- |
| Mais negociadas | O maior volume financeiro médio por dia nos últimos 60 pregões |
| Maior alta em 12 meses | Preço de hoje contra o de 252 pregões atrás; quem tem menos histórico fica de fora |
| Menor oscilação | O menor desvio-padrão da variação diária em 252 pregões |
| Mais proventos | O maior rendimento de dividendos em 12 meses; quem não pagou fica de fora, então a lista pode ficar menor |
| Uma por setor | A ação mais negociada de cada setor |
| Lista própria | Os tickers que você escolher |

As regras escolhem ações e, com **Incluir cotas de gestoras** ligado, cotas de gestoras: FIIs, ETFs, BDRs e cripto ficam de fora. A lista própria aceita qualquer ativo. A lista é refeita todo mês, no primeiro dia de negociação, com os dados até o dia anterior, e o que sai da lista é vendido (o registro diz **Saiu da lista da regra**).

### Cotas de gestoras nas regras

A opção **Incluir cotas de gestoras** vem ligada e aparece nas sete estratégias acima, na Dividendos e no Rebalanceamento por meta (nos alvos de ações pela regra). Ela só existe em sala com as Gestoras ligadas, e fica fora do [backtest](../como-usar/backtest.md) e das contas de gestora. Com a lista própria, quem decide o que entra é a lista.

Cada regra mede a cota como mede uma ação, com estas particularidades:

- **Mais proventos** conta o rendimento pago por cota em 12 meses, e a cota listada há menos de 12 meses fica de fora dessa regra.
- **Uma por setor** trata as cotas como um setor só, Gestoras, e entra a mais negociada dele.
- **Liquidez:** a cota nova entra depois de 60 pregões negociada e só se a posição que a estratégia abriria cabe em 5 pregões do volume médio dela (a média dos últimos 60). Ex.: numa cota que negocia R$ 10.000 por dia cabe uma posição de até R$ 50.000; uma de R$ 80.000 fica de fora. A cota barrada não ocupa vaga: entra o próximo da lista. A que a conta já tem continua enquanto estiver entre as escolhidas da regra, mesmo que o volume caia.

A posição que a estratégia abriria é:

| Estratégia | Posição de um ativo novo |
| --- | --- |
| Cruzamento de médias, IFR, Bollinger, Termômetro e Rompimento | o percentual do caixa por compra sobre o caixa mais a renda variável da conta |
| Momentum de 12 meses, Comprar e segurar e Dividendos | a parte igual: caixa e investimentos divididos pela quantidade |
| Rebalanceamento por meta | a meta do alvo em reais dividida pela quantidade da lista |

A cota que entra no meio do mês e tira uma ação da lista faz essa ação ser vendida como qualquer outra que sai. No **Comprar e segurar**, cota nova só entra no momento da escolha, no começo; na **Dividendos**, só na revisão da lista.

## Alavancagem

| Parâmetro | Padrão | Limite |
| --- | --- | --- |
| Alavancar | Desligado | liga e desliga |
| Dívida-alvo | 20% do patrimônio | 5% a 50%, vale com Alavancar ligado |

A estratégia toma crédito até a dívida-alvo quando o Ibovespa está 2% acima da média de 200 pregões, sai da dívida quando ele cai 2% abaixo dela, e entre os dois mantém a decisão anterior. O empréstimo é de 60 meses, a dívida só aumenta quando falta mais de 20% da meta, a operação mínima é de R$ 500 e o limite de crédito da conta também vale.

Alavancar amplia ganhos e perdas. Ex.: com patrimônio de R$ 100.000 e dívida de R$ 20.000, a carteira vale R$ 120.000. Uma queda de 10% na carteira tira R$ 12.000, e o patrimônio cai 12%, para R$ 88.000. Na conta da gestora a estratégia não alavanca: a gestora opera alavancada só pela boleta, com [venda a descoberto e compra com margem](../como-usar/gestoras.md#alavancar-pela-gestora). Veja [Crédito](../como-usar/credito.md).

## Configurações prontas

No diálogo de bot da sala e do backtest, o campo **Configuração** oferece conjuntos de parâmetros prontos para cada estratégia, com o **Padrão** sempre disponível. Mudar qualquer parâmetro troca a configuração para **Personalizado**. A tela Estratégias do modo automático não tem esse seletor: lá os parâmetros se ajustam um a um.

### Como ler a nota

A nota compara a configuração com deixar o dinheiro no 100% CDI. Cada configuração foi medida em **100 futuros de 5 anos**, gerados pelo [gerador de futuros](../como-funciona/futuro-gerado.md) com temperatura 1 e sem impacto de preço, e em cada futuro se dividiu o patrimônio final dela pelo do 100% CDI. A **razão mediana** é a do futuro do meio dessa fila de 100: 1,42 quer dizer que, no futuro do meio, terminou com 42% a mais que o CDI. A **nota** é a razão vezes 10, então 10 é render igual ao CDI e 18 é terminar com 80% a mais.

A **faixa de 95%** diz o quanto a nota pode oscilar só pela sorte dos 100 futuros sorteados: em 95 de 100 novas medições, a nota cai dentro dela. Ex.: nota 9,1, faixa de 8,2 a 9,7. Faixa larga é bot que arrisca mais, porque o resultado depende muito do futuro sorteado. As configurações "Melhor nos testes" foram ajustadas em futuros de treino e medidas em futuros diferentes, de teste, para a nota não ser fruto de ajuste ao mesmo futuro.

### Níveis

O nível é a nota agrupada em faixas, usada no diálogo de bot ("Nível pela nota nos testes") e no sorteio de bots do lobby (**Pelo nível** ou **Pela nota**).

| Nível | Nota | Contra o 100% CDI |
| --- | --- | --- |
| Fácil | abaixo de 10 | perde para o CDI |
| Médio | de 10 a menos de 13 | igual ao CDI, até 30% a mais |
| Difícil | de 13 a menos de 16 | de 30% a 60% a mais |
| Muito difícil | de 16 a menos de 20 | de 60% a 100% a mais |
| Lendário | 20 ou mais | o dobro do CDI ou mais |

Nenhuma configuração do catálogo chega a Lendário hoje: a maior nota é 18,0.

### Notas medidas

Razão mediana contra o 100% CDI, nota e faixa de 95%, medidas em 100 futuros de 5 anos. Cotas de gestoras e Estatais foram medidas com a expansão correspondente ligada. As três configurações de Cotas de gestoras foram medidas com um só bot de cotas na partida, porque bots de cotas na mesma partida disputam as mesmas cotas.

| Estratégia | Configuração | Nota | Faixa de 95% | Nível |
| --- | --- | --- | --- | --- |
| Comprar e segurar | Padrão | 8,7 | 8,0 a 9,8 | Fácil |
| Comprar e segurar | Melhor nos testes | 17,6 | 14,5 a 20,1 | Muito difícil |
| Comprar e segurar | Melhor por setor | 18,0 | 13,5 a 22,4 | Muito difícil |
| Renda fixa | 100% CDI | 10,0 | 10,0 a 10,0 | Médio |
| Renda fixa | Melhor nos testes | 10,6 | 10,2 a 11,0 | Médio |
| Rebalanceamento por meta | Padrão | 9,4 | 9,0 a 10,0 | Fácil |
| Rebalanceamento por meta | Carteira permanente | 10,2 | 9,9 a 10,5 | Médio |
| Rebalanceamento por meta | Melhor nos testes | 14,2 | 13,3 a 15,3 | Difícil |
| Rebalanceamento por meta | Melhor por setor | 11,7 | 11,0 a 13,4 | Médio |
| Cruzamento de médias 50/200 | Padrão | 9,5 | 9,0 a 10,2 | Fácil |
| Cruzamento de médias 50/200 | Melhor nos testes | 11,3 | 10,1 a 12,4 | Médio |
| Cruzamento de médias 50/200 | Melhor por setor | 9,4 | 8,6 a 11,4 | Fácil |
| IFR (RSI) | Padrão | 8,3 | 7,8 a 8,8 | Fácil |
| IFR (RSI) | Melhor nos testes | 16,1 | 13,9 a 18,8 | Muito difícil |
| IFR (RSI) | Melhor por setor | 13,9 | 11,3 a 17,7 | Difícil |
| Bandas de Bollinger | Padrão | 8,0 | 7,6 a 8,5 | Fácil |
| Bandas de Bollinger | Melhor nos testes | 9,1 | 8,2 a 9,7 | Fácil |
| Bandas de Bollinger | Melhor em proventos | 9,1 | 7,8 a 9,8 | Fácil |
| Termômetro do mercado | Padrão | 11,0 | 10,2 a 12,1 | Médio |
| Termômetro do mercado | Melhor nos testes | 14,2 | 12,1 a 16,4 | Difícil |
| Termômetro do mercado | Melhor por setor | 13,8 | 10,8 a 18,0 | Difícil |
| Termômetro do mercado | Giro alto | 7,6 | 7,0 a 8,5 | Fácil |
| Rompimento com volume | Padrão | 7,8 | 7,7 a 8,3 | Fácil |
| Rompimento com volume | Melhor nos testes | 13,0 | 11,3 a 14,8 | Difícil |
| Rompimento com volume | Melhor por setor | 10,1 | 9,1 a 11,0 | Médio |
| Momentum de 12 meses | Padrão | 12,8 | 11,2 a 15,6 | Médio |
| Momentum de 12 meses | Melhor nos testes | 11,3 | 10,0 a 13,2 | Médio |
| Dividendos | Padrão | 10,0 | 8,7 a 11,3 | Médio |
| Dividendos | Giro alto | 9,5 | 9,1 a 10,4 | Fácil |
| Cotas de gestoras | Padrão | 9,4 | 9,1 a 9,6 | Fácil |
| Cotas de gestoras | Público de renda | 8,9 | 8,8 a 9,1 | Fácil |
| Cotas de gestoras | Público de crescimento | 9,4 | 9,2 a 9,8 | Fácil |
| Estatais | Padrão | 8,8 | 8,7 a 8,9 | Fácil |

Os 100 futuros são uma amostra: uma nota de 13,0 com faixa de 11,3 a 14,8, como a do Rompimento com volume, está na fronteira entre Médio e Difícil, e uma nova rodada pode cair de um lado ou do outro.

### Parâmetros das configurações

Todas partem do padrão da estratégia, e as colunas mostram só o que mudou. As estratégias sem linha aqui usam o padrão em tudo.

| Estratégia | Configuração | O que muda |
| --- | --- | --- |
| Comprar e segurar | Melhor nos testes | Mais negociadas, 2 ações |
| Comprar e segurar | Melhor por setor | Uma por setor, 2 ações |
| Renda fixa | Melhor nos testes | IPCA+, 20 anos |
| Rebalanceamento por meta | Carteira permanente | 25% em ações (mais negociadas, 10), 25% Tesouro prefixado, 25% CDI de liquidez diária e 25% conta em dólar; desvio máximo 20 e desbalanceamento máximo 30 |
| Rebalanceamento por meta | Melhor nos testes | 63% em 4 ações mais negociadas, 1% CDI diário, 36% Tesouro IPCA+; desvio 2, desbalanceamento 30, caixa R$ 7 |
| Rebalanceamento por meta | Melhor por setor | 59% em 3 ações uma por setor, 41% CDI diário; desvio 3, desbalanceamento 7, caixa R$ 1 |
| Cruzamento de médias 50/200 | Melhor nos testes | Médias 5 e 152, 93% do caixa, 5 ações mais negociadas, alavancado com dívida de 11% |
| Cruzamento de médias 50/200 | Melhor por setor | Médias 96 e 100, 99% do caixa, 4 ações uma por setor |
| IFR (RSI) | Melhor nos testes | 21 dias, compra abaixo de 50, vende acima de 92, 91% do caixa, 4 ações mais negociadas |
| IFR (RSI) | Melhor por setor | 19 dias, compra abaixo de 46, vende acima de 95, 36% do caixa, 3 ações uma por setor |
| Bandas de Bollinger | Melhor nos testes | Janela 45, largura 2,8, 91% do caixa, 14 ações mais negociadas, alavancado com dívida de 7% |
| Bandas de Bollinger | Melhor em proventos | Janela 45, largura 3,0, 52% do caixa, 15 ações de mais proventos |
| Termômetro do mercado | Melhor nos testes | Compra acima de 0,12, vende abaixo de -0,55, 87% do caixa, 3 ações mais negociadas, alavancado com dívida de 7% |
| Termômetro do mercado | Melhor por setor | Compra acima de 0,14, vende abaixo de -0,75, 45% do caixa, 3 ações uma por setor, alavancado |
| Termômetro do mercado | Giro alto | Compra acima de 0,05, vende abaixo de -0,05, 50% do caixa, 10 ações mais negociadas |
| Rompimento com volume | Melhor nos testes | Máxima de 19 dias, volume 116%, saída em 39 dias, 98% do caixa, 5 ações mais negociadas, alavancado com dívida de 30% |
| Rompimento com volume | Melhor por setor | Máxima de 77 dias, volume 163%, saída em 47 dias, 95% do caixa, 9 ações uma por setor |
| Momentum de 12 meses | Melhor nos testes | 2 ações, lista das 11 de maior alta em 12 meses, alavancado com dívida de 32% |
| Dividendos | Giro alto | 10 ações, revisão semestral |
| Cotas de gestoras | Público de renda | Público: Renda |
| Cotas de gestoras | Público de crescimento | Público: Crescimento |
