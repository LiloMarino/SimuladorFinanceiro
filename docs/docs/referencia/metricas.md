---
description: O que cada número das Estatísticas mede, como ler com um exemplo e o que é um valor bom ou ruim.
---

# Métricas das Estatísticas

Consulta rápida das métricas das abas Rentabilidade, Risco, Composição e Operações da tela de [Estatísticas](../como-usar/estatisticas.md). Cada uma traz o que mede, um exemplo com números, o que conta como valor bom ou ruim e, quando o número é um percentual, o tamanho da amostra que o sustenta. Um "100%" vindo de 3 meses não vale o mesmo que um "100%" vindo de 80.

A nota geral, que junta várias destas métricas num número só, está em [Nota da partida](../como-funciona/nota-da-partida.md).

As duas métricas do painel do [banco](../como-usar/bancos.md), Basileia e ROE, estão em [Banco](#banco), no fim da página.

Todas as métricas das Estatísticas partem do patrimônio de cada dia útil (pregão) da partida. Dentro do jogo, cada uma tem um ícone ⓘ com esta mesma definição.

## Rentabilidade

### Cota

A cota é o jeito de medir o desempenho sem que o seu aporte mensal pareça lucro. Funciona como a cota de um fundo de investimento: começa em 1,00 e só se move com o que os investimentos renderam. Aporte entra como capital, não como ganho.

Exemplo: o patrimônio foi de R$ 10.000 para R$ 22.000, mas R$ 12.000 vieram de aportes. A cota continua em 1,00 e o retorno é zero. Se o patrimônio fosse R$ 25.000 com os mesmos aportes, os R$ 3.000 a mais teriam vindo do rendimento, e a cota subiria.

Retorno acumulado, retorno anual, volatilidade, queda máxima, Sharpe e Sortino usam a cota, e não o patrimônio bruto.

### Retorno acumulado

A variação da cota desde o primeiro dia. Cota de 1,00 que chega a 1,15 é um retorno acumulado de +15%.

É o número do gráfico principal da aba Rentabilidade, em Retorno %. Quanto maior, melhor. O que importa é compará-lo com as linhas do CDI e do Ibovespa do mesmo período (veja [CDI e Ibovespa como referência](#cdi-e-ibovespa-como-referência)).

Amostra: o acumulado de uma partida de 3 meses e o de uma de 5 anos não se comparam diretamente; para isso serve o retorno anual.

### Retorno anual

O retorno acumulado levado para o ritmo de um ano, pela fórmula:

$$
\text{retorno anual} = \text{cota final}^{\,252/n} - 1
$$

em que $$n$$ é o número de pregões da partida e 252 é o número de pregões de um ano.

Exemplo: +2% em 63 pregões (~3 meses) equivale a cerca de +8,2% ao ano. A conta repete o ritmo do período até fechar um ano, então ela só diz o que aconteceria se o ritmo continuasse.

Como ler: acima do CDI e do Ibovespa é bom. Amostra: com poucos pregões, anualizar engana (10 dias com +2% viram ~64% ao ano). Por isso a nota só passa a existir depois de 63 pregões.

### Capital aportado

O saldo inicial mais todos os aportes mensais feitos até o dia. Exemplo: R$ 10.000 de saldo inicial e 12 aportes de R$ 1.000 dão R$ 22.000.

### Retorno sobre o capital aportado

É o retorno que aparece no ranking da aba Geral:

$$
\text{retorno} = \frac{\text{patrimônio}}{\text{saldo inicial} + \text{aportes até o último pregão registrado}} - 1
$$

Exemplo: patrimônio de R$ 102.270 para R$ 100.000 aportados dá +2,27%. Esse retorno não é anualizado, então serve para comparar jogadores da mesma partida, que têm o mesmo período, e não partidas de durações diferentes.

Diferença para o retorno acumulado: este divide o patrimônio pelo que foi aportado e não depende da cota, uma conta mais simples, boa para o ranking. O aporte feito perto do fim entra no denominador sem ter tido tempo de render, e isso puxa o número para baixo.

### CDI e Ibovespa como referência

O CDI é a taxa de juros de referência da renda fixa brasileira, quase igual à Selic. A linha do CDI no gráfico mostra o que um título que paga 100% do CDI teria rendido no mesmo período: é o retorno de quem não correu risco. O Ibovespa é o índice da bolsa: mostra o que a bolsa como um todo rendeu.

Como ler: a carteira acima da linha do CDI bateu a renda fixa; acima da linha do Ibovespa, bateu a bolsa. Acima das duas, bateu ambas. Abaixo do CDI, o jogador teria feito melhor deixando o dinheiro parado num título simples.

### Retorno acima do CDI e do Ibovespa

A diferença entre o seu retorno anual e o da referência, em pontos percentuais (p.p.).

Exemplos: 18% ao ano com CDI de 10% dá +8 p.p. acima do CDI. Ibovespa de +12% e carteira de +15% dá +3 p.p. acima do Ibovespa.

Como ler: positivo é bom. São as duas métricas do eixo Retorno da nota; chegam ao máximo de pontos em +10 p.p. (CDI) e +15 p.p. (Ibovespa).

### De onde veio o retorno

Parte o retorno em dinheiro (patrimônio menos capital aportado) nas peças que o formaram:

- Valorização: a variação de preço dos ativos. É o que sobra depois das outras peças, então as barras sempre somam o retorno.
- Proventos: dividendos e demais proventos recebidos.
- Juro da renda fixa, antes do IR.
- Opções e futuros, para quem operou: os prêmios, acertos e liquidações que entraram e saíram do caixa, mais o que as posições abertas valem hoje. A garantia presa continua sendo sua e não é ganho nem perda. Exemplo: você pagou R$ 400 numa put que hoje vale R$ 500: entram +R$ 100.
- IR pago: o da renda variável, o das opções e futuros e o retido nos resgates da renda fixa. Entra como valor negativo.
- Juro de dívida e gastos de campanha: aparecem só para quem teve.

Exemplo: com R$ 10.000 aportados e R$ 3.000 de retorno, podem ser +R$ 2.200 de valorização, +R$ 500 de proventos, +R$ 400 de juro e −R$ 100 de IR. Somam R$ 3.000, ou +30% do aporte.

Como ler: mostra se o resultado veio de acertar o preço, de receber proventos ou de juro. Se os proventos foram R$ 2.340 de um retorno de R$ 12.480, eles pesaram 19% do resultado. Quem depende só da valorização está mais exposto a uma queda de preço.

Amostra: a fração do aporte (botão % do aporte) só compara bem jogadores de uma mesma partida.

### Meses acima do CDI

Em quantos meses da partida a cota rendeu mais que o CDI do mesmo mês. Exemplo: "9 de 12" são 75% dos meses.

Como ler: mede a regularidade, e não o tamanho do ganho. Perto de 100% é uma carteira que bate a renda fixa quase sempre; abaixo de 50% perde para ela mais vezes do que ganha.

Amostra: 3 de 4 meses também dá 75%, mas diz muito menos do que 9 de 12. A tela mostra sempre a contagem ("9 de 12") ao lado do percentual. O mês em andamento conta.

### Meses no positivo

Em quantos meses a cota fechou acima de onde começou o mês. Mesma leitura e mesmo cuidado com a amostra dos meses acima do CDI. Num mercado em queda, bater o CDI é raro, mas fechar no positivo ainda é possível, então a comparação entre as duas diz se o ganho veio de ir bem ou só de o mercado estar subindo.

## Risco

### Queda máxima

Também chamada de drawdown. É a maior queda do patrimônio, medido pela cota, a partir de um pico.

Exemplo: o patrimônio subiu a R$ 15.000 e depois caiu a R$ 12.000. A queda foi de R$ 3.000 sobre R$ 15.000: 20%. Se depois ele caiu mais, a queda máxima passa a ser a do fundo mais fundo.

Como ler: quanto menor, melhor. Acima de ~30% é uma queda que a maioria das pessoas não aguenta sem vender, e vender no fundo transforma a perda em definitiva. Zero é estar sempre no topo.

No gráfico Distância do pico, a mesma conta é feita dia a dia: zero é estar no topo e, quanto maior o número, mais fundo na queda.

![O gráfico Distância do pico de seis jogadores, em que o zero é o topo](/demo/screens/drawdown.png)

Na nota, 50% de queda vale 0 ponto e 0% vale 100 pontos.

### Volatilidade anual

Mede o quanto o patrimônio oscila, em percentual por ano. Funciona como o tamanho do "solavanco" típico do dia a dia.

Calcula-se o desvio-padrão (o quanto os retornos diários se afastam da média) e leva-se para o ritmo de um ano multiplicando por √252 (cerca de 15,9):

$$
\text{volatilidade anual} = \sigma_{\text{diário}} \cdot \sqrt{252}
$$

Exemplo: se a carteira costuma variar cerca de 1,6% para cima ou para baixo por dia, a volatilidade anual é cerca de 1,6% × 15,9 = 25%. Os retornos são medidos numa escala em que queda e alta do mesmo tamanho se anulam: cair 50% e subir 100% deixam o patrimônio igual, e a média dos dois dias é 0.

Como ler: ~1% é a oscilação de uma renda fixa; ~25% é a de uma carteira só de ações. Menor é mais tranquilo, mas não é melhor por si só: uma carteira com volatilidade baixa e retorno baixo perde para outra com volatilidade um pouco maior e retorno bem maior. É para isso que servem o Sharpe e o Sortino.

Amostra: precisa de pelo menos 2 retornos diários, e só é confiável com algumas dezenas de pregões.

Na nota, 40% vale 0 ponto e 0% vale 100 pontos.

### Volatilidade em 63 pregões

A mesma volatilidade, mas calculada só com os últimos 63 pregões (~3 meses) em cada dia, formando uma linha ao longo da partida. Mostra os períodos agitados e os calmos: a linha sobe quando o mercado ou a sua carteira passam por uma fase de sustos e desce quando fica quieto.

### Índice de Sharpe

Responde: quanto de retorno acima do CDI cada unidade de oscilação rendeu? É o retorno extra, descontado o que a renda fixa daria sem risco nenhum, dividido pela volatilidade:

$$
\text{Sharpe} = \frac{\text{retorno anual} - \text{CDI anual}}{\text{volatilidade anual}}
$$

Exemplo: retorno de 18%, CDI de 10% e volatilidade de 16%. O retorno extra é 8 p.p., e 8 ÷ 16 = 0,50. Cada ponto de oscilação rendeu meio ponto de retorno extra.

Como ler:

| Sharpe | Leitura |
| --- | --- |
| Abaixo de 0 | Perdeu para o CDI: o risco não foi pago |
| Perto de 1 | Bom |
| Acima de 2 | Raro, e vale desconfiar da sorte |

A conta usa os retornos diários na escala em que −50% e +100% se anulam, a mesma da volatilidade. Se o patrimônio não oscila (volatilidade zero), o índice não existe e sai da nota.

Na nota, −1 vale 0 ponto e 2 vale 100 pontos.

### Índice de Sortino

Parecido com o Sharpe, mas só conta como risco a oscilação ruim: os dias em que a carteira rendeu menos que o CDI. Oscilar para cima não é o que tira o sono de ninguém, e o Sharpe pune os dois lados igualmente.

Exemplo: 8 p.p. acima do CDI, com uma oscilação para baixo de 10% ao ano, dá 8 ÷ 10 = 0,80.

Como ler: a mesma leitura do Sharpe (abaixo de 0 perdeu para o CDI; perto de 1 é bom). O Sortino fica acima do Sharpe quando a maior parte da oscilação foi para cima, e abaixo dele quando os sustos pesaram. Sem nenhum dia abaixo do CDI ou com menos de 2 retornos, o índice não existe e sai da nota.

Na nota, −1 vale 0 ponto e 3 vale 100 pontos.

### Maior tempo abaixo do pico

A maior sequência de pregões que a cota levou para voltar ao seu topo anterior. Exemplo: caiu em março e só recuperou em setembro: cerca de 126 pregões.

Como ler: quanto menor, melhor. 252 pregões é um ano inteiro abaixo do topo. Mesmo uma queda pequena pode demorar a ser recuperada, e esse tempo parado é dinheiro que não rendeu.

Na nota, 252 pregões valem 0 ponto e 0 vale 100 pontos.

### Pior mês

O pior retorno mensal da cota, contando o mês em andamento. Exemplo: −5% significa que cada R$ 1.000 virou R$ 950 naquele mês.

Como ler: quanto mais perto de zero, melhor. Abaixo de −10% é um tombo forte. Mostra o tamanho do pior susto de curto prazo, que a queda máxima, medida sobre um período mais longo, pode esconder.

Na nota, −20% vale 0 ponto e 0% vale 100 pontos.

### Amostra

Quantos retornos diários entraram no cálculo de cada métrica de risco. Abaixo de ~63 pregões, as métricas mudam muito de um dia para o outro: um único dia ruim pesa demais. Leia os números de risco de uma partida recém-começada com cautela.

### Risco × retorno

Um ponto por jogador. Para a direita está a volatilidade (mais oscilação) e para cima o retorno anual. Quanto mais para cima e para a esquerda, melhor: mais retorno com menos susto. O ponto CDI marca o retorno de quem ficou sem oscilar.

Como ler: um jogador à direita do CDI e abaixo dele correu risco e ainda perdeu da renda fixa. Dois jogadores com o mesmo retorno não são iguais se um deles chegou lá com metade da volatilidade.

## Composição

### Número efetivo de setores

Quantos setores a sua renda variável "vale" de verdade, olhando como o dinheiro está repartido:

$$
\text{setores efetivos} = \frac{1}{\sum_{i} f_i^{\,2}}
$$

em que $$f_i$$ é a fração da renda variável no setor $$i$$.

Exemplos: tudo num setor dá 1; dividido igual em 4 setores dá 4; 70% num setor e 10% em cada um de outros três dá cerca de 1,9, quase um setor só, apesar de a carteira ter quatro.

Como ler: quanto maior, mais espalhada a carteira. Abaixo de 2 é concentrada. Ações sem setor cadastrado contam como um setor só.

### Lucro por setor

De onde veio o resultado da renda variável, setor a setor: o que entrou nas vendas, menos o que saiu nas compras, mais o valor do que ainda está na carteira, antes do IR.

Exemplo: comprou R$ 3.000 de um setor, vendeu R$ 1.280 e ainda tem R$ 2.100 na carteira. O resultado é 1.280 + 2.100 − 3.000 = +R$ 380. Verde é lucro, vermelho é prejuízo.

Como ler: mostra em quais setores você acertou e em quais perdeu, e se o ganho está concentrado num setor só.

## Operações

### Volume negociado

A soma do valor de tudo que foi comprado e vendido em renda variável. As cotas recebidas ao integralizar numa gestora, a fusão de gestoras e o desdobramento mudam a carteira sem compra nem venda e ficam de fora. Exemplo: R$ 5.000 comprados e R$ 3.000 vendidos dão R$ 8.000. Compras e vendas contam por execução: uma ordem preenchida em partes conta várias vezes.

### Giro

Quantas vezes o patrimônio médio foi negociado na partida:

$$
\text{giro} = \frac{\text{volume negociado}}{\text{patrimônio médio}}
$$

Exemplo: R$ 300 mil negociados com patrimônio médio de R$ 100 mil dão giro de 3,00.

A tabela rotula o estilo pelo giro:

| Giro | Estilo |
| --- | --- |
| Abaixo de 0,5 | Segura |
| De 0,5 a 2 | Moderado |
| De 2 a 4 | Ativo |
| 4 ou mais | Muito ativo |

Não há giro certo ou errado: o que importa é se o estilo se pagou. Giro alto sem retorno alto significa pagar IR e custo de impacto à toa.

### IR pago

O imposto de renda pago sobre a renda variável durante a partida. Na renda variável, as ações pagam 15% sobre o lucro das vendas quando o total vendido no mês passa de R$ 20 mil; FIIs e day trade pagam 20%. Exemplo: R$ 5.000 de lucro num mês com R$ 30.000 vendidos em ações dá R$ 750 de IR. As regras completas estão em [Impostos](./impostos.md).

### Custo de impacto

Com o impacto de preço ligado, uma ordem grande move o preço dos pregões seguintes, e quem continua comprando paga mais caro. O custo de impacto soma, em cada negócio a mercado, a diferença entre o preço executado e o que seria pago sem o impacto.

Exemplo: você compra 2.000 ações, 25% do volume do dia, e o preço do pregão seguinte sobe 1%. Mais 1.000 ações nesse pregão saem por R$ 10.129 em vez de R$ 10.029: R$ 100 de custo de impacto.

Como ler: quanto menor, melhor. Aparece vazio quando o impacto de preço está desligado.

## Banco

Com a expansão [Banco](../como-usar/bancos.md), a página de cada banco traz duas métricas.

### Basileia

Quanto há de dinheiro do próprio banco para cada R$ 100 de crédito, pesado pelo risco:

$$
\text{Basileia} = \frac{\text{patrimônio}}{\text{crédito pesado pelo risco}}
$$

Cada linha de crédito pesa uma fração do valor emprestado: crédito pessoal 75%, imobiliário 30% e rural 75%. O **crédito pesado** (ativo ponderado) é a soma dos valores já multiplicados. Ex.: patrimônio de R$ 10.000 e crédito pesado de R$ 45.600 dão 10.000 ÷ 45.600 = 21,9%.

Como ler: quanto maior, mais prejuízo o banco aguenta antes de quebrar. De 15% para cima há folga; entre 10,5% e 15% está apertado; abaixo de 10,5%, o mínimo, o banco para de emprestar, de retirar lucro e de receber dinheiro novo do público, que começa a [sacar por medo](../como-usar/bancos.md#corrida-para-sacar). Abaixo de 8%, o Banco Central dá 3 meses antes de liquidá-lo. Uma Basileia muito alta também diz que há dinheiro dos sócios parado, sem virar crédito. A conta passo a passo está em [Banco](../como-funciona/bancos.md#basileia-passo-a-passo).

### Spread do banco

A diferença, em pontos percentuais ao ano, entre o juro médio que o banco cobra de quem pega emprestado e o que ele paga a quem aplica nele:

$$
\text{spread} = \text{juro cobrado ao ano} - \text{juro pago ao ano}
$$

O juro cobrado de um mês é o juro recebido dos empréstimos dividido pelo crédito médio (o do fim do mês anterior com o do próprio mês). O pago é o juro de quem aplicou dividido pelo saldo médio aplicado. Os dois vão para um ano por juro composto. Ex.: receber R$ 1.800 no mês sobre um crédito médio de R$ 100.000 é cobrar 1,8% no mês, ou 23,9% ao ano. Pagar R$ 950 sobre R$ 100.000 aplicados é 0,95% no mês, ou 12% ao ano. O spread é de 11,9 pontos.

Como ler: quanto maior, mais sobra para o calote, o custo de funcionamento e o imposto, desde que o juro alto não espante quem pega. O bom é o que passa do calote somado ao custo, de 1,5% ao ano sobre o crédito: com 1% de calote, 5 pontos ainda deixam lucro e 2 pontos já não cobrem as duas contas. Negativo quer dizer que o banco paga mais do que cobra. A conta exata do lucro, com o rendimento do caixa e o dinheiro próprio emprestado, é a da aba [Resultado](../como-usar/bancos.md#resultado-e-dividendos). Amostra: cada ponto do gráfico é um mês fechado levado para um ano, e o primeiro mês do banco fica sem número.

### ROE

Quanto o banco lucra, depois do imposto, para cada R$ 100 de dinheiro próprio (do inglês *return on equity*, retorno sobre o patrimônio):

$$
\text{ROE} = \frac{\text{lucro dos meses fechados, até 12}}{\text{patrimônio médio desses meses}}
$$

Ex.: R$ 1.700 de lucro em 12 meses sobre um patrimônio médio de R$ 10.000 dá 17%.

Como ler: quanto maior, melhor. Perto de 17% ao ano é o de um banco grande; abaixo do CDI, o dinheiro renderia mais numa aplicação; negativo é prejuízo. Amostra: a conta soma só os meses que já fecharam, sem levar para um ano, e a tela diz quantos entraram. Um ROE de 5% em 3 meses não se compara com 5% em 12 meses. Sem mês fechado, não há número.
