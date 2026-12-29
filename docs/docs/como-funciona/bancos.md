---
description: "A conta do banco por dentro: o que acontece a cada pregão e na virada do mês, juros, calote, recessão, o mercado do público, Basileia, imposto e o que muda em relação à vida real."
---

# Bancos, por dentro

Esta página traz as contas e os números do banco de jogador. Para aprender a usar a tela, comece em [Bancos](../como-usar/bancos.md).

As contas abaixo usam um ano de 252 pregões e um mês de 21. Uma taxa anual vira diária por juros compostos:

$$
\text{taxa do dia} = (1 + \text{taxa do ano})^{1/252} - 1
$$

## O que acontece quando

**No fim de cada pregão**, nesta ordem:

1. O banco com patrimônio negativo [quebra](../como-usar/bancos.md#quebra).
2. Os juros do dia dos empréstimos a jogadores entram no resultado. O crédito ao público paga juros e custa para operar, uma parte dele atrasa e outra volta como amortização.
3. O dinheiro aplicado no banco rende, e o caixa dele rende a SELIC.
4. O público aplica ou saca, e o banco abaixo da Basileia mínima paga a [corrida](../como-usar/bancos.md#corrida-para-sacar).
5. O banco empresta o que couber.
6. A Basileia do fechamento é comparada com 10,5% e 8%. A primeira vez abaixo de cada um vai ao [Jornal](../como-usar/jornal.md), e o prazo de 3 meses abre, zera ou vence.

Os juros usam a SELIC e o CDI do pregão anterior.

**Antes do pregão**, o banco quebrado há 2 meses ou mais [paga o FGC e o rateio](../como-usar/bancos.md#o-fgc-cobre).

**Na virada do mês**, antes do primeiro pregão:

1. O atraso mais antigo vira perda, e a parte recuperada volta ao caixa.
2. Vence uma fatia dos títulos com prazo que o público tem no banco.
3. O banco paga o imposto do mês.
4. O dono recebe a retirada.
5. Cada título ligado ganha uma emissão nova, com o volume do mês.

## Crédito

### As linhas

Cada linha tem o seu risco, o seu preço e o seu ritmo:

| | Pessoal | Imobiliário | Rural |
| --- | --- | --- | --- |
| Peso na Basileia | 75% | 30% | 75% |
| Spread, sobre o da nota | 100% | 60% | 80% |
| Calote, sobre o da nota | 100% | 30% | 60% |
| Prazo médio | 24 meses | 120 meses | 12 meses |
| Volta ao caixa por mês, sobre o saldo | 4,2% | 0,8% | 8,3% |
| Recuperado do calote | 30% | 70% | 50% |
| Fatia da procura do público | 40% | 40% | 20% |

### As notas

| Nota | Spread ao ano | Calote por ano, economia normal | Calote multiplicado na recessão forte | Fatia da procura |
| --- | --- | --- | --- | --- |
| AAA | 3 pontos | 0,3% | 1,5 | 10% |
| AA | 4 pontos | 0,7% | 1,65 | 12% |
| A | 5 pontos | 1,3% | 1,8 | 18% |
| BBB | 6,5 pontos | 2,5% | 1,95 | 22% |
| BB | 8 pontos | 4,5% | 2,15 | 18% |
| B | 10 pontos | 8% | 2,3 | 12% |
| CCC | 13 pontos | 14% | 2,5 | 8% |

Os spreads são os mesmos do [crédito](../como-usar/credito.md) que os jogadores tomam. Ninguém empresta a quem tem a nota D.

### O juro cobrado

$$
\text{juro ao ano} = \text{SELIC} + \text{spread da nota} \times \text{parte da linha}
$$

Essa é a taxa de **mercado**, a que o banco cobra com o juro do banco em zero. Ela acompanha a SELIC, inclusive no que já foi emprestado. Com a SELIC a 12% ao ano:

| Nota | Pessoal | Imobiliário | Rural |
| --- | --- | --- | --- |
| AAA | 15% | 13,8% | 14,4% |
| AA | 16% | 14,4% | 15,2% |
| A | 17% | 15% | 16% |
| BBB | 18,5% | 15,9% | 17,2% |
| BB | 20% | 16,8% | 18,4% |
| B | 22% | 18% | 20% |
| CCC | 25% | 19,8% | 22,4% |

Ex.: R$ 9.600 emprestados no pessoal a BBB, a 18,5% ao ano, rendem R$ 6,47 por pregão.

### O juro do banco

O dono soma ao juro de mercado de todas as linhas e notas um valor de −2 a +2 pontos ao ano, de 0,25 em 0,25. Ele vale para o público e para quem joga.

$$
\text{juro do contrato} = \text{juro de mercado} + \text{juro do banco no dia do empréstimo}
$$

A parte somada fica travada. Mudar o juro do banco vale para o crédito novo, e o que já foi emprestado segue com o que tinha. Cada linha e nota guarda a média, pelo saldo em dia, do que os empréstimos somaram. Ex.: R$ 9.000 dados com 0 e R$ 1.000 dados com −2 pontos somam, na média, −0,2 ponto: a célula rende 18,3% no lugar de 18,5%.

### O calote

O **calote esperado** é a parte do crédito que deixa de ser paga em um ano. Ex.: 2,5% quer dizer que, de cada R$ 100 emprestados, R$ 2,50 costumam não voltar. Na economia normal, por linha:

| Nota | Pessoal | Imobiliário | Rural |
| --- | --- | --- | --- |
| AAA | 0,3% | 0,09% | 0,18% |
| AA | 0,7% | 0,21% | 0,42% |
| A | 1,3% | 0,39% | 0,78% |
| BBB | 2,5% | 0,75% | 1,5% |
| BB | 4,5% | 1,35% | 2,7% |
| B | 8% | 2,4% | 4,8% |
| CCC | 14% | 4,2% | 8,4% |

A cada pregão, uma fração do crédito em dia passa para o atraso. O atrasado não paga juros. Depois de três meses inteiros em atraso ele vira perda, e o banco recupera uma parte pela linha. Ex.: de R$ 100 em atraso no pessoal, voltam R$ 30 e os outros R$ 70 são perda.

### Recessão e bonança

O calote muda com a economia. A **força da recessão** vai de 0 (normal) a 1 (forte) e vem 60% do desemprego e 40% do PIB:

| | Sem efeito | Força máxima |
| --- | --- | --- |
| Desemprego | 9% ou menos | 14% ou mais |
| Crescimento do PIB em 12 meses | 2% ou mais | −4% ou menos |

$$
\text{calote de hoje} = \text{calote normal} \times \big(1 + (\text{multiplicador da nota} - 1) \times \text{força}\big)
$$

Ex.: com desemprego de 11,5% e PIB de −1%, a força é 0,5. O calote de um BBB pessoal vai de 2,5% para cerca de 3,7% ao ano. Na recessão forte ele chega a 4,9%, e o de um CCC a 35%.

Na **bonança** o calote cai. Com desemprego de 6% ou menos e PIB crescendo 4% ou mais, ele fica 20% menor.

O desemprego e o PIB são os da tela [Economia](../como-usar/economia.md).

Para a conquista **Teste de estresse**, **recessão** é uma sequência de pelo menos 3 meses fechados com o PIB de 12 meses negativo, e acaba no primeiro mês fechado sem PIB negativo.

### Juro contra calote

A tabela abaixo mostra o que sobra, ao ano, de cada R$ 100 emprestados no pessoal, depois da perda com o calote (o que não se recupera) e do custo de operar de 1,5%. A SELIC está em 12%.

| Nota | Economia normal | Recessão forte, com a mesma SELIC |
| --- | --- | --- |
| AAA | R$ 13,29 | R$ 13,19 |
| BBB | R$ 15,25 | R$ 13,59 |
| CCC | R$ 13,70 | −R$ 1,00 |

Dessa sobra o banco ainda paga quem aplicou nele, perto de R$ 12 por R$ 100 quando a captação custa 100% do CDI. Por isso uma carteira de notas ruins rende mais na bonança e dá prejuízo na recessão.

### Quanto o banco empresta em um pregão

O banco empresta até o primeiro destes limites:

1. **A Basileia.** O crédito que ainda cabe sem passar da Basileia mirada.
2. **O caixa.** O caixa livre menos o que fica guardado:
   - a parte do CDB de liquidez diária que o plano guarda para saques;
   - a conta da próxima virada do mês: o imposto do mês até agora e os títulos do público que vencem nela;
   - os títulos de jogadores que vencem nos próximos 30 dias.
3. **A procura** do público ao [preço do banco](#a-procura-de-crédito).

O valor é repartido pelas notas e linhas do plano. A tela diz que a procura segura o crédito quando o público recusa mais da metade do que o banco oferece no pregão. Com a metade ou mais aceita, o limite mostrado é a Basileia ou o caixa, o que for menor. Ex.: de R$ 20.000 oferecidos, sobram R$ 2.750 de uma nota sem tomador. O resto saiu, então mais dinheiro captado vira mais empréstimo: quem segura é o caixa.

O banco com a Basileia abaixo de 10,5% não empresta.

### Crédito pausado

O dono pode pausar o crédito. O banco não empresta ao público nem a quem joga, e não entra na divisão da procura, que fica para os outros bancos. Os contratos em aberto seguem até vencer: juros, amortização, atraso e perda como antes. Ao retomar, a divisão e o juro são os de antes.

## Empréstimo a quem joga

O contrato é o do [crédito comum](../como-usar/credito.md): parcelas pela Tabela Price, juro travado na assinatura, multa de 2% e mora de 1% ao mês. O que muda é o credor: o dinheiro sai do caixa do banco e volta para ele.

O banco empresta a quem joga com as notas que o plano atende: a nota da pessoa e a linha pessoal precisam estar acima de 0%.

### O juro

$$
\text{juro} = \max\big(\text{juro da nota} + \text{juro do banco},\ \text{SELIC} + 2,\ \text{renda fixa mais cara do dia} + 0{,}5\big)
$$

O **juro da nota** é a SELIC mais o spread da nota e, com o governo na partida, o prêmio de risco do dia. O **juro do banco** é [o mesmo do público](#o-juro-do-banco). A renda fixa mais cara é a do mercado comum: os títulos de banco da sala ficam fora, e a taxa que um banco paga neles não muda o juro de nenhum empréstimo a jogador.

### Os limites

| Limite | Regra |
| --- | --- |
| Nota e patrimônio de quem pede | o do crédito comum, somando a dívida com qualquer credor |
| Por pessoa | 25% do patrimônio do banco, somando a conta pessoal e as gestoras de que ela é o gestor principal |
| Dinheiro | o caixa livre, até onde a Basileia de 10,5% deixa, mais o crédito pessoal em dia que o banco deu ao público na nota de quem pede |
| Basileia | o banco abaixo de 10,5% não empresta |

O caixa livre é o que passa do guardado para saques, para a virada do mês e para os títulos de jogadores que vencem em 30 dias.

### A troca de devedor

Quando o caixa livre não cobre o pedido, o público da mesma nota quita antes a parte que falta, e o banco empresta o valor inteiro a quem pediu. O banco troca um devedor por outro: o crédito pessoal pesa o mesmo na Basileia, então a parte trocada não a muda. O caixa guardado fica onde está.

No banco do [exemplo](../como-usar/bancos.md#um-exemplo-do-começo-ao-fim), o patrimônio é R$ 10.000, o caixa livre é 10.000 − 35% de 25.000 = R$ 1.250 e o crédito pessoal a BBB é 30% de R$ 32.000 = R$ 9.600. Um amigo BBB pede R$ 2.500, o teto por pessoa: R$ 1.250 saem do caixa livre, o público quita R$ 1.250 e o amigo recebe os R$ 2.500. O crédito a BBB vai a R$ 8.350.

### No balanço

Cada empréstimo vale o que falta pagar, com os juros corridos até o dia. A alta desse valor é juro recebido no resultado do mês, e o banco paga [imposto](#imposto-e-prejuízo-acumulado) sobre ele como sobre o resto. No ativo ponderado, pesa 75%.

Com uma parcela vencida há mais de 90 dias, ou com o devedor eliminado, o empréstimo passa a valer zero no banco, e a diferença é perda do mês. A dívida segue igual para quem deve, e cada pagamento que chegar depois entra inteiro como resultado. Se o banco quebra, o empréstimo é vendido na hora ao crédito comum e segue nas mesmas condições para quem deve: o que está em dia, por 80% do saldo, e o atrasado, por 30%. O dinheiro entra na [massa](#a-massa-e-o-rateio) e no rateio.

### Pegar emprestado para aplicar

O mínimo do juro impede o ganho certo no mercado comum: nenhuma renda fixa à venda rende, depois do imposto, o que o empréstimo custa.

O título de banco da sala fica fora desse mínimo, e com a SELIC alta um título no teto pode render mais do que o empréstimo custa. Ex.: com a SELIC a 20% ao ano, o CDB de 24 meses a 130% do CDI rende, já sem o IR, perto de 1 ponto ao ano acima do juro mínimo; com a SELIC a 30%, perto de 3 pontos, ou R$ 30 por ano a cada R$ 1.000. Quem paga essa diferença é o dono do banco que escolheu a taxa, e o título só se paga se esse banco continuar de pé.

## O mercado do público

Os bancos da sala disputam um só público, e ele tem tamanho.

A **base** é o dinheiro que a sala aportou: o caixa inicial e os aportes de jogadores e bots, ou o salário menos a despesa na partida com [Vida e profissão](../como-usar/profissao.md). Na virada do mês ela cresce um doze avos do PIB em 4 trimestres somado ao IPCA em 12 meses, entre 0% e 15% ao ano.

A sala conta no mínimo **4 lugares**: cada lugar vazio vale um caixa inicial. Com menos gente, o mercado seria pequeno demais para o banco ter a quem emprestar e de quem captar. Quem entra depois ocupa um lugar vazio, e quem sai continua contado. Ex.: sozinho, com caixa inicial de R$ 10.000, a base é R$ 40.000; com um aporte de mais R$ 2.000, R$ 42.000.

### A procura de crédito

O máximo que o público deve, somando todos os bancos, é 10 vezes a base. Essa procura se divide pelas linhas e notas das tabelas acima:

$$
\text{teto da célula} = \text{base} \times 10 \times \text{fatia da linha} \times \text{fatia da nota}
$$

Ex.: numa sala de 4 jogadores com R$ 10.000 cada, a base é R$ 40.000. O pessoal a BBB vai até 40.000 × 10 × 40% × 22% = R$ 35.200.

Esse é o teto ao juro de mercado. O público sente o preço: o juro do banco multiplica a procura por

$$
\text{fator} = \frac{2}{1 + e^{\,\text{juro do banco} \div 0{,}5 \text{ ponto}}}
$$

| Juro do banco | Fator | Teto do pessoal a BBB no exemplo |
| --- | --- | --- |
| −2 pontos | 1,96 | R$ 69.134 |
| −1 ponto | 1,76 | R$ 62.008 |
| −0,5 ponto | 1,46 | R$ 51.467 |
| 0 | 1 | R$ 35.200 |
| +0,5 ponto | 0,54 | R$ 18.933 |
| +1 ponto | 0,24 | R$ 8.392 |
| +2 pontos | 0,04 | R$ 1.266 |

O teto de um banco vale sobre o que todos já emprestaram. Ex.: com R$ 10.000 já emprestados na sala ao pessoal a BBB, o banco a +1 ponto não acha procura ali, e o banco a 0 ainda acha.

O público não toma tudo de uma vez: a cada pregão pede no máximo um 252 avos do teto (R$ 139,68 no exemplo, ao juro de mercado). Cada banco leva no máximo o que quer e o que o público pede ao preço dele, e a soma vai até o que o público pede ao menor juro entre os bancos que querem emprestar ali. Quando isso não cobre todos, cada um leva uma parte proporcional ao que quer vezes o fator. Ex.: dois bancos querem os mesmos R$ 500, um a 0 e outro a +0,5 ponto: o público pede R$ 139,68, o primeiro leva R$ 90,83 e o segundo R$ 48,85.

### Os depósitos

O bolso do público é 5 vezes a base, repartido entre os títulos:

| Título | Fatia do bolso | Taxa em que o público quer metade dela |
| --- | --- | --- |
| CDB de liquidez diária | 35% | 100% do CDI |
| CDB de 24 meses | 35% | 108% do CDI |
| LCI | 15% | 90% do CDI |
| LCA | 15% | 90% do CDI |

Quanto maior a taxa, mais ele quer:

| Taxa em relação à do meio | Quanto da fatia o público quer |
| --- | --- |
| 10 pontos abaixo | 12% |
| 5 pontos abaixo | 27% |
| Na do meio | 50% |
| 5 pontos acima | 73% |
| 10 pontos acima | 88% |

Com mais de um banco, o total que o público quer é o da melhor taxa, dividido conforme o que cada taxa atrai. Ex.: a base é R$ 40.000, a fatia do CDB diário é R$ 70.000, um banco paga 100% e outro 105% do CDI. O público quer 73% de R$ 70.000, cerca de R$ 51.174: R$ 20.785 no primeiro e R$ 30.389 no segundo.

A cada mês ele fecha cerca de um quarto da distância entre o que tem e o que quer. A aplicação para no volume da emissão e, na LCI e na LCA, no lastro.

O público compra uma emissão aos poucos: por pregão, no máximo 13,3% do que resta dela. Em um mês de 21 pregões isso chega a 95% do volume, e o resto fica para quem joga. Ex.: numa emissão de R$ 100.000, o público compra até R$ 13.295 no primeiro pregão, R$ 50.996 em 5, R$ 75.986 em 10 e R$ 95.000 no mês. No CDB de liquidez diária o público também saca quando quer ter menos, e a taxa de agora vale para todo o saldo. Nos títulos com prazo não há saque antecipado: vence 1/24 do saldo por mês no CDB e 1/12 na LCI e na LCA. A taxa deles é a média das contratadas.

O banco abaixo da Basileia mínima não recebe dinheiro novo do público. Ele ainda paga a corrida: por pregão, 1% do saldo do CDB de liquidez diária abaixo de 10,5% e 5% abaixo de 8%, somados ao que o público já sacaria pela taxa, até o saldo acabar.

## O ranking de crédito

O **mercado** do ranking é o máximo que o público pode dever, 10 vezes a base da sala. Se os bancos da sala emprestarem mais que isso, o mercado passa a ser a soma do que emprestaram.

$$
\text{fatia do banco} = \frac{\text{crédito em dia} + \text{atrasado}}{\text{mercado}}
$$

O que os bancos da sala não emprestaram é dividido entre os 14 bancões, cada um na proporção da carteira de crédito que tem de verdade. O jogo usa estes valores, de setembro de 2026:

| Banco | Carteira de crédito real | Parte do que sobra |
| --- | --- | --- |
| Caixa | R$ 1.412,32 bi | 22,4% |
| Itaú | R$ 1.259,92 bi | 19,9% |
| Banco do Brasil | R$ 1.119,63 bi | 17,7% |
| Bradesco | R$ 942,40 bi | 14,9% |
| Santander | R$ 552,07 bi | 8,7% |
| Sicredi | R$ 283,37 bi | 4,5% |
| BTG Pactual | R$ 194,72 bi | 3,1% |
| Nubank | R$ 159,68 bi | 2,5% |
| Banco Safra | R$ 130,40 bi | 2,1% |
| C6 Bank | R$ 105,31 bi | 1,7% |
| Banco Inter | R$ 48,83 bi | 0,8% |
| XP | R$ 43,59 bi | 0,7% |
| Banco Pan | R$ 34,63 bi | 0,5% |
| PicPay | R$ 29,19 bi | 0,5% |

Os dados são do [IF.data](https://www3.bcb.gov.br/ifdata/), do Banco Central, relatório Resumo, conta Carteira de Crédito, por conglomerado. Dois ajustes: o Banco Pan faz parte do conglomerado do BTG Pactual, e o jogo os mostra separados, com o valor do Pan tirado do total do BTG; o Sicredi é a soma do banco cooperativo com as cooperativas que levam o nome Sicredi.

Ex.: numa sala com base de R$ 40.000, o mercado é de R$ 400.000. Um banco com R$ 20.000 emprestados tem 5%. Sobram R$ 380.000 para os bancões, e a Caixa fica com 380.000 × 1.412,32 ÷ 6.316,06 = R$ 84.970,94, 21,2% do mercado.

O banco do jogador leva a conquista **Grande demais para quebrar** quando, na virada do mês, está em 1º no ranking e com mais crédito que o maior bancão. As fatias aparecem arredondadas de forma que a soma continua em 100%.

## Os títulos dos jogadores

Cada título ligado tem uma emissão por mês, com o volume que o dono escolheu. O público e os jogadores disputam o mesmo volume. Mudar a captação no meio do mês abre outra emissão, com o que ainda não foi vendido no mês.

- O dinheiro da compra entra no caixa do banco, e o resgate ou o vencimento sai dele, com o imposto junto.
- O que o título rende a cada pregão é despesa do banco.
- A taxa da compra vale até o fim.
- LCI e LCA só se emitem até o crédito da linha (em dia mais atrasado) menos o que o banco já deve naquele título.
- Com a captação pausada, a emissão à venda se encerra no pregão seguinte e nenhuma abre, para o público e para a sala. Saques e vencimentos seguem, e o que o dono escolheu em cada título fica guardado. Retomar no mesmo mês põe à venda o que ainda não tinha sido vendido.

### Tetos de taxa

| Título | Teto |
| --- | --- |
| CDB | 130% do CDI |
| LCI e LCA | 110% do CDI |

Os tetos impedem que um banco pague qualquer taxa para atrair dinheiro. Pelo mesmo motivo, a taxa que um banco paga não muda o juro dos empréstimos dos jogadores, o banco não compra ações nem títulos de outro banco, e o caixa parado rende só a SELIC.

## Basileia, passo a passo

$$
\text{Basileia} = \frac{\text{patrimônio}}{\text{ativo ponderado}}
$$

1. **Patrimônio**: o caixa mais o crédito (em dia e atrasado) e os empréstimos a jogadores, menos os depósitos do público, os títulos em mãos de jogadores e o imposto do mês até agora.
2. **Ativo ponderado**: cada real emprestado vezes o peso da linha, e o emprestado a jogadores vezes 75%. O caixa pesa zero.
3. **Basileia**: um dividido pelo outro. A tela arredonda para baixo.

No exemplo de [Bancos](../como-usar/bancos.md#um-exemplo-do-começo-ao-fim), o patrimônio é R$ 10.000 e o ativo ponderado R$ 45.600:

| Conta | Valor |
| --- | --- |
| Basileia: 10.000 ÷ 45.600 | 21,9% |
| Patrimônio exigido no mínimo: 10,5% de 45.600 | R$ 4.788 |
| Folga antes de ficar abaixo do mínimo | R$ 5.212 |
| Ativo ponderado que caberia na mirada de 15%: 10.000 ÷ 15% | R$ 66.667 |
| Crédito novo que a Basileia deixa: (66.667 − 45.600) ÷ 0,57 | R$ 36.959 |
| Guardado para saques: 35% de 25.000 | R$ 8.750 |
| Guardado para a virada do mês: 35.000 ÷ 24 + 20.000 ÷ 12 | R$ 3.125 |
| Crédito novo que o caixa deixa: 10.000 não cobrem os 11.875 guardados | R$ 0 |

O 0,57 é o peso médio da divisão 40% pessoal, 40% imobiliário e 20% rural. No começo do mês ainda não há imposto a guardar. Neste banco, quem segura o crédito é o caixa: ele volta a emprestar quando as parcelas do crédito ou uma captação nova passarem do guardado.

Trazer mais dinheiro custa. Emprestar R$ 110.000 em vez de R$ 80.000, pagando 111% do CDI no CDB de 24 meses e 100% na LCI, leva o lucro do mês de R$ 105,98 para R$ 119,08 e a Basileia de 21,9% para 15,9%: o crédito cresce quase 40%, e o lucro, 12%.

## A conta do mês

$$
\text{resultado} = \text{juros do crédito} + \text{rendimento do caixa} - \text{custo} - \text{juros pagos} - \text{perdas}
$$

O custo de operar é de 1,5% ao ano sobre o crédito em dia.

### Imposto e prejuízo acumulado

O banco paga **45%** sobre o resultado de cada mês que deu lucro: os 34% que as empresas pagam mais 11 pontos de CSLL dos bancos (a CSLL é a contribuição sobre o lucro que toda empresa paga, e nos bancos ela é maior). Com a expansão Governo, o presidente muda as duas parcelas ([Governo](./governo-medidas-e-economia.md#o-imposto-da-empresa-e-do-banco-do-jogador)), e o banco paga a alíquota que vale no último pregão do mês que fechou. Mês com prejuízo não paga, e o prejuízo fica guardado para abater os lucros seguintes, até 30% do lucro de cada mês.

Ex.: o banco perdeu R$ 1.000 em um mês e lucrou R$ 600 no seguinte. O abatimento vai até 30% de 600, ou R$ 180. O imposto é 45% de 420, ou R$ 189, em vez de R$ 270. Sobram R$ 820 de prejuízo para os próximos meses.

### A retirada

O dono escolhe a parte do lucro depois do imposto que quer retirar. O banco paga o menor destes três valores:

- a parte escolhida do lucro;
- o caixa acima do que o plano manda guardar e dos títulos de jogadores que vencem nos próximos 30 dias;
- o patrimônio acima de 10,5% do ativo ponderado.

A retirada é um dividendo, pago por ação e sem imposto.

## Ações, aporte e quebra

O banco emite ações ao patrimônio por ação: R$ 100 na fundação e o do dia no aporte. Só se emitem ações inteiras, e o troco fica no banco. Até o dono abrir o capital, a ação não é negociada.

### A ação na bolsa

A oferta de abertura, a emissão e a recompra seguem os prazos e os tamanhos das [gestoras](gestoras.md). O que muda é o preço de referência, o teto da recompra e quem de fora compra.

**Preço.** O preço de referência é o patrimônio por ação vezes (1 + prêmio), arredondado ao centavo, e o prêmio é 2 x (ROE ao ano − SELIC), limitado a 20% para cada lado. O ROE ao ano é o lucro dos últimos meses fechados (até 12) dividido pelo patrimônio médio deles, vezes 12, dividido pelo número de meses. Ex.: R$ 1.000 de lucro em 6 meses sobre um patrimônio médio de R$ 10.000 dá 1.000 ÷ 10.000 x 12 ÷ 6 = 20% ao ano. Com a SELIC em 12%, o prêmio é 16%, e um patrimônio por ação de R$ 100 dá referência de R$ 116.

**Público de fora.** O banco alcança o [dinheiro dos investidores](gestoras.md#o-dinheiro-dos-investidores) dos grupos que uma gestora Multimercado alcança: quem busca crescimento e quem busca renda em qualquer tipo. O dinheiro é um só: o que os bancos aplicam sai do livre das gestoras. O formador de mercado nunca compra sem dinheiro para pagar uma ação nova de banco, mesmo com a regra do dinheiro dos investidores desligada nas gestoras e em partida sem gestoras. Com mais de um banco na bolsa, o dinheiro livre que as ordens de compra usam se divide entre eles.

Na sobra de uma emissão, cada grupo pede:

> ações = sobra x parte do grupo no dinheiro x (prêmio ÷ 20%, até 1)

Ex.: com a SELIC em 8% (metade do dinheiro para cada público), 100 ações na sobra e prêmio de 10%, quem busca crescimento pede 100 x 50% x 50% = 25 ações e quem busca renda em qualquer tipo pede 100 x 25% x 50% = 12,5. O formador de mercado compra 37, se o dinheiro alcançar. Com prêmio zero ou negativo, ele não compra.

**Recompra.** O banco gasta no máximo o menor entre o patrimônio acima de 10,5% do ativo ponderado e o caixa além do guardado para saques, para a virada do mês e para os títulos de jogadores que vencem em 30 dias. Uma recompra aberta que deixa de caber é cancelada no fechamento do pregão. Com o [crédito pausado](#crédito-pausado), os empréstimos pagos viram caixa e pesam menos na Basileia, e essa folga cresce.

**Troca de dono.** A assembleia segue a votação da [troca de gestor](gestoras.md): 10% das ações para convocar, 5 pregões, maioria das ações que votaram e 3 meses entre duas. Só o dono muda: o plano, os empréstimos, os títulos e o caixa do banco ficam como estão. O banco deixa de emprestar ao novo dono, à gestora e à equipe dele.

O banco quebra quando falta caixa para um pagamento, quando vence o prazo para voltar a 8% de Basileia ou quando o patrimônio fica negativo. O caixa nunca fica negativo: antes de desistir de um pagamento, o banco cancela as ordens abertas de recompra das cotas dele e usa o dinheiro reservado nelas. A ação sai a zero, e a perda entra no [imposto de renda](../referencia/impostos.md#bancos) do dono como uma venda a zero.

### A massa e o rateio

Do dia da quebra ao do pagamento, o que sobrou do banco (a **massa**) fica parado, menos o crédito: ele continua rendendo, atrasando, virando perda e amortizando, sem crédito novo. A massa não paga custo de operar nem imposto, e o dinheiro aplicado nela deixa de render.

$$
\text{fração} = \min\left(1,\ \frac{\text{caixa} + 80\% \times \text{crédito em dia} + \text{atrasado recuperável}}{\text{tudo o que o banco deve a quem aplicou}}\right)
$$

Cada conta recebe do FGC até R$ 250 mil e, do rateio, a fração do que passar disso. Quem é dono no dia da quebra recebe a fração de tudo. O FGC ocupa o lugar de quem ele pagou e fica com a parte do rateio que caberia à quantia garantida. O público recebe a fração do que tinha aplicado. O exemplo está em [O FGC cobre](../como-usar/bancos.md#o-fgc-cobre).

## Bancos de bot

A regra **Bots fundam bancos** do [lobby](../como-usar/lobby.md) vai de 0 a 3. Os bots que viram banqueiros são sorteados entre os da sala com a semente da partida: a mesma partida sorteia sempre os mesmos.

### A fundação

Na primeira virada do mês, que é o primeiro pregão do segundo mês, cada bot sorteado funda um banco com o **capital mínimo**, metade do caixa inicial da sala. Até fundar, ele guarda esse valor fora da estratégia. Quem não tiver o caixa tenta de novo na virada seguinte, e quem perder o banco numa quebra espera 6 meses, como um jogador. Os nomes são inventados, de árvores, frutas e pássaros (Banco Jequitibá, Banco Sabiá).

### As decisões do mês

Em cada virada o banqueiro olha o próprio banco e a economia e refaz o plano, pelas mesmas operações e travas que um jogador usa. Cada um tem um estilo, pela ordem do sorteio: o primeiro é o equilibrado, o segundo o cauteloso e o terceiro o ousado.

| | Equilibrado | Cauteloso | Ousado |
| --- | --- | --- | --- |
| Basileia que mira | 15% | 17% | 13% |
| Notas com desemprego até 10% e sem subir | até BB | até BBB | até BB |
| Notas com desemprego acima de 10%, ou mais de 0,5 ponto acima do de um ano antes | até BBB | até BBB | até BB |
| Caixa guardado, sobre o CDB de liquidez diária | 25% | 35% | 25% |
| Aporta quando a Basileia cai abaixo de | 12,5% | 12,5% | 11,5% |

O crédito **até BB** se divide em 10% AAA, 15% AA, 25% A, 30% BBB e 20% BB. O crédito **até BBB** fica só nas melhores notas: 15% AAA, 20% AA, 30% A e 35% BBB.

| O que ele vê | O que ele faz |
| --- | --- |
| Basileia abaixo da que mira | Não retira lucro |
| Basileia abaixo do ponto de aporte, com o banco fora da bolsa | Aporta do caixa livre dele o que falta para voltar à meta, no máximo 10% do capital mínimo por mês |
| Crédito preso pela procura do público (sobra capital) | Retira todo o lucro |
| Nenhum dos casos acima | Retira 30% do lucro |

Os três dividem o crédito em 40% pessoal, 40% imobiliário e 20% rural.

A **captação** pede o crédito que cabe na meta de Basileia, menos o caixa que sobra: primeiro LCI e LCA, até o crédito que as lastreia, depois o CDB de liquidez diária (40% do que falta) e o de 24 meses, um cobrindo o que o outro não atrai. A taxa sobe 0,5 ponto do CDI quando o público traz pelo menos 10% menos do que o banco pediu, e desce 0,5 quando o caixa parado passa do dobro do guardado, sempre dentro da faixa:

| Título | Faixa do banqueiro bot |
| --- | --- |
| CDB de liquidez diária | 97% a 103% do CDI |
| CDB de 24 meses | 105% a 111% do CDI |
| LCI e LCA | 88% a 93% do CDI |

O banco de bot entra na lista, no ranking de crédito, no patrimônio do bot, no jornal e no FGC como qualquer outro, e pode quebrar. Ele cobra o juro de mercado, com o juro do banco em 0, e empresta a quem joga nas notas do plano dele.

### As ações do banco de bot

Com 12 meses fechados e lucro somado positivo nos últimos 12, o banco **abre o capital**: põe à venda ações novas que são 40% do total com elas, e o bot segue com a maioria. Ex.: num banco de 500 ações vão à venda 333, e o formador de mercado subscreve a parte dele como em qualquer abertura.

Na bolsa, o dono deixa de aportar e o dinheiro novo vem de **emissão**. Ela sai quando, na virada do mês, falta dinheiro para o crédito: havia procura, e o último pregão emprestou menos porque faltou capital (a Basileia) ou caixa. A emissão traz os dois, porque o que os compradores pagam vira caixa para emprestar e capital que sustenta o crédito. Quando o que falta é procura, a emissão espera: o dinheiro novo ficaria parado. Ela vale um quarto das ações em circulação e acontece no máximo uma vez a cada 12 meses, contando a abertura.

O bot não compra ações da própria emissão, e a parte dele no banco encolhe. Ex.: 500 ações de 916 são 54,6% do banco; depois de uma emissão de 229 que o bot não compra, as mesmas 500 de 1.145 são 43,7%.

Um jogador sem banco pode tomar o comando numa [assembleia](../como-usar/bancos.md#assembleia-trocar-o-dono), quando os votos a favor passam das ações do bot, que contam contra. O bot começa com a maioria, então a tomada só cabe depois que uma emissão levar a parte dele abaixo da metade. Com a troca, o banco passa a seguir só as decisões do novo dono. O bot fica com as ações que tinha e, sem esperar, funda outro banco na virada seguinte em que tiver o capital mínimo.

## Os bots que aplicam em banco

Um bot cuja estratégia aplica em renda fixa leva o dinheiro a um CDB, LCI ou LCA de banco da sala, de jogador ou de bot, quando o título rende mais, **depois do IR**, que a melhor oferta de CDI do mercado, sem prender o dinheiro por mais tempo que o título que a estratégia escolheu. Vale com a regra de bancos de bot em qualquer número, inclusive 0.

- No máximo **R$ 250 mil por banco**, o que o FGC cobre.
- Somados, os bots levam no máximo **20% de cada emissão**. Ex.: numa emissão de R$ 100.000, R$ 20.000.
- Nunca no próprio banco, e só com o banco em **10,5% de Basileia ou mais**.
- O que passar dos limites vai para o título do mercado.

Com o banco abaixo de 10,5%, o bot resgata na hora o que tem liquidez diária, e o título com prazo espera o vencimento. As estratégias automáticas dos jogadores e das gestoras não compram título de banco.

## Valores em vigor

| Regra | Valor |
| --- | --- |
| Capital mínimo para fundar | metade do caixa inicial da sala, e pelo menos R$ 100 |
| Bancos por jogador | 1 |
| Espera para fundar de novo depois de uma quebra | 6 meses |
| Basileia mínima | 10,5% |
| Basileia do prazo de liquidação | 8% |
| Saque por medo abaixo de 10,5% | 1% do CDB de liquidez diária por pregão |
| Saque por medo abaixo de 8% | 5% por pregão |
| Prazo para voltar a 8% | 3 meses |
| Cobertura do FGC | R$ 250 mil por conta em cada banco |
| Pagamento do FGC e do rateio | 2 meses depois da quebra |
| Venda do crédito em dia no rateio | 80% do saldo |
| Caixa guardado para vencimentos de jogadores | os próximos 30 dias |
| Basileia mirada de um banco novo | 15% |
| Caixa guardado de um banco novo | 35% do CDB de liquidez diária |
| Retirada do lucro de um banco novo | 40% |
| Divisão por nota de um banco novo | 10% AAA, 15% AA, 25% A, 30% BBB, 20% BB |
| Divisão por linha de um banco novo | 40% pessoal, 40% imobiliário, 20% rural |
| Custo de operar | 1,5% ao ano sobre o crédito em dia |
| Imposto sobre o lucro | 45% (muda com o presidente, na partida com governo) |
| Abatimento do prejuízo | até 30% do lucro do mês |
| Lugares contados no mercado do público | no mínimo 4; o lugar vazio vale um caixa inicial |
| Procura de crédito e bolso dos depósitos | 10 e 5 vezes a base da sala |
| Juro do banco | de −2 a +2 pontos ao ano, de 0,25 em 0,25; um banco novo começa em 0 |
| Compra do público numa emissão | até 95% do volume em 21 pregões |
| Juro mínimo do empréstimo a quem joga | SELIC + 2 pontos, ou a renda fixa mais cara do mercado comum + 0,5 |
| Empréstimo a uma pessoa só | até 25% do patrimônio do banco |
| Empréstimo que vira perda | parcela vencida há mais de 90 dias, ou devedor eliminado |

## Na vida real e no jogo

| Assunto | Na vida real | No jogo |
| --- | --- | --- |
| Basileia mínima | 8% de capital regulatório mais um adicional de conservação de 2,5% | Dois degraus: 10,5% e 8% |
| Abaixo do adicional | O dividendo fica restrito em faixas, de 40% a 100% do valor | Nada é pago, o banco para de emprestar e de receber do público, e o público saca por medo |
| Peso no imobiliário | De 20% a 70% em imóvel residencial, conforme o quanto o empréstimo cobre do valor do imóvel (30% quando cobre de 60% a 80%) | 30% fixo |
| Peso no rural | A norma não tem peso próprio para crédito rural | 75%, o do varejo |
| Tipos de capital | O capital é separado em níveis, e há outros adicionais | Uma conta só: o patrimônio |
| LCI e LCA | Prazo mínimo de 6 meses, ou mais quando corrigidas por índice de preços | Prazo de 12 meses |
| FGC | Cobre CDB, LCI e LCA até R$ 250 mil por pessoa em cada instituição ou grupo financeiro, com teto de R$ 1 milhão a cada 4 anos | R$ 250 mil por conta em cada banco, sem o teto de R$ 1 milhão |
| Dono do banco no FGC | A norma não o tira da cobertura | Sem cobertura no próprio banco |
| Prazo do FGC | A norma fala em até três dias úteis depois do decreto, e o FGC informa até 48 horas úteis após o pedido assinado | 2 meses |
| Quebra | O Banco Central decreta a liquidação, e os bens dos administradores ficam indisponíveis | O banco fecha por falta de caixa, prazo vencido ou patrimônio negativo, e o dono perde só o que pôs |
| Imposto | IRPJ de 15%, mais 10% sobre o lucro que passa de R$ 20 mil por mês, e CSLL de 20% | 45% sobre o lucro inteiro |
| Participação no crédito | Os 14 bancos do ranking têm cerca de 85% do crédito do país | Eles ficam com tudo o que os bancos da sala não emprestaram |
| Depósito compulsório | Parte dos depósitos fica presa no Banco Central | Não existe |
| Agências e marketing | Custam dinheiro e atraem clientes | Não existem: só o custo de 1,5% sobre o crédito |
| Crédito | Um contrato por cliente, com limite para cada um | Um saldo por linha e nota; só o dado a quem joga tem contrato |
| Limite por cliente | 25% do capital de Nível I | 25% do patrimônio por pessoa, no empréstimo a quem joga |
| Crédito ao dono | A lei veda crédito a parte relacionada, com exceções em condições de mercado e dentro de limites | O dono não pega no próprio banco |

## Referências

Conferidas em 26/12/2026. O banco do jogo é uma versão simplificada, com os números de calote, procura e captação próprios do jogo.

- Conselho Monetário Nacional. *Resolução CMN 4.958/2021*, arts. 4º, 8º e 9º. [Banco Central](https://www.bcb.gov.br/api/conteudo/app/normativos/exibenormativo?p1=Resolu%C3%A7%C3%A3o%20CMN&p2=4958). O mínimo de 8%, o adicional de 2,5% e as restrições a dividendos de quem fica abaixo dele.
- Banco Central do Brasil. *Resolução BCB 229/2022*, arts. 23, 46, 48 e 50. [Banco Central](https://www.bcb.gov.br/api/conteudo/app/normativos/exibenormativo?p1=Resolu%C3%A7%C3%A3o%20BCB&p2=229). Os pesos de risco. O jogo usa o do varejo no crédito pessoal e no rural, e zero no caixa.
- Conselho Monetário Nacional. *Resolução CMN 4.677/2018*, art. 3º. [Banco Central](https://normativos.bcb.gov.br/Lists/Normativos/Attachments/50629/Res_4677_v9_L.pdf). O limite de exposição a um mesmo cliente.
- Brasil. *Lei 4.595/1964*, art. 34, com a redação da *Lei 13.506/2017*. [Planalto](https://www.planalto.gov.br/ccivil_03/leis/l4595.htm). O crédito a parte relacionada.
- Conselho Monetário Nacional. *Resolução CMN 4.222/2013*, Anexo II, art. 2º. [FGC](https://normativos.bcb.gov.br/Lists/Normativos/Attachments/48942/Res_4222_v19_L.pdf). A cobertura do Fundo Garantidor de Créditos (§§ 1º a 3º e 11), com o prazo de pagamento no § 12 e no art. 9º, § 2º.
- Fundo Garantidor de Créditos. *Material de apoio ao atendimento*. [FGC](https://www.fgc.org.br/documents/d/guest/fgc_material-de-apoio-ao-atendimento). O prazo que o fundo informa para pagar.
- Conselho Monetário Nacional. *Resolução CMN 4.410/2015*, art. 4º (LCI). [Texto](https://normativos.bcb.gov.br/Lists/Normativos/Attachments/48547/Res_4410_v7_P.pdf).
- Conselho Monetário Nacional. *Resolução CMN 5.006/2022*, art. 2º (LCA). [Texto](https://www.bcb.gov.br/api/conteudo/app/normativos/exibenormativo?p1=Resolu%C3%A7%C3%A3o%20CMN&p2=5006).
- Brasil. *Lei 6.024/1974*, arts. 1º, 15 e 36. [Planalto](https://www.planalto.gov.br/ccivil_03/leis/l6024.htm). A intervenção e a liquidação de instituições financeiras.
- Brasil. *Lei 9.249/1995*, art. 3º. [Planalto](https://www.planalto.gov.br/ccivil_03/leis/l9249.htm). A alíquota e o adicional do IRPJ.
- Brasil. *Lei 7.689/1988*, art. 3º, inciso II-A, com a redação da *Lei Complementar 224/2025*. [Planalto](https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp224.htm). A CSLL de 20% dos bancos.
