---
description: Como o simulador gera o futuro depois do último dado real, com trechos reais da bolsa, e o quanto ele se parece com o mercado de verdade.
---

# Como o futuro é gerado

Os dados reais acabam no último pregão importado. Para a partida ir além do presente, o simulador gera um futuro plausível: preços das ações, Ibovespa, Selic, CDI e IPCA para os dias seguintes. Esse futuro é gravado na base como dado comum, marcado como "gerado", e a partida o lê como lê o histórico.

Esta página explica como ele é montado, de onde vem cada regra e o quanto ele se parece com o mercado de verdade. Para gerar e gravar um futuro, veja a [Central de dados](../como-usar/central-de-dados.md); para medir estratégias em muitos futuros, o [backtest](../como-usar/backtest.md).

---

## A ideia: montar o futuro com peças reais

Muitos jogos geram fases montando peças desenhadas à mão: o Spelunky sorteia salas prontas e as encaixa uma na outra. O gerador faz o mesmo, e as peças são trechos reais de 60 pregões (uns três meses) da bolsa brasileira desde 2000.

Para cada trimestre do futuro, ele sorteia um trimestre do passado e repete os movimentos diários daquele trecho a partir do último preço real. Se o trecho sorteado for o fim de 2008, o futuro terá uma crise com a forma da de 2008, partindo dos preços de hoje.

O mesmo trecho vale para todos os ativos e indicadores no mesmo dia. É isso que faz os bancos caírem juntos numa crise bancária, a Selic subir quando a inflação aperta e a bolsa sentir o juro alto: tudo vem do mesmo momento real.

Na estatística, isso se chama bootstrap em blocos (Künsch, 1989): reamostrar um histórico em pedaços contínuos, e não dia a dia, para preservar o que acontece ao longo de semanas.

**Por que não uma fórmula ou ruído?** Os geradores de terreno dos jogos (ruído de Perlin, ondas de seno) e o modelo clássico de finanças (o passeio aleatório com volatilidade constante) produzem curvas contínuas e bem-comportadas. A bolsa não é assim: fica meses parada e despenca 40% em duas semanas, e um dia ruim costuma vir seguido de outros. Medido, o passeio aleatório não teve nenhum dia brusco nem nenhum ativo andando junto com outro. As peças reais trazem tudo isso de graça.

---

## Os biomas: calmo, normal e agitado

Cada trecho do histórico tem um bioma, pela agitação do Ibovespa nele: o terço mais calmo, o do meio e o terço mais agitado. Como num mapa de jogo em que depois de deserto vem mais deserto ou savana, e raramente geleira, o bioma do próximo trecho depende do anterior, com as chances medidas no histórico:

| Depois de um trimestre… | calmo | normal | agitado |
| --- | --- | --- | --- |
| calmo | 58% | 26% | 16% |
| normal | 36% | 43% | 21% |
| agitado | 8% | 31% | 61% |

Crise tende a vir seguida de crise (61%), e a calmaria volta aos poucos. Na estatística, isso é um modelo de troca de regimes (Hamilton, 1989).

O futuro começa no bioma em que o mercado real está hoje. Começar numa crise dá uma crise que dura e sai aos poucos, como as do histórico.

---

## O encaixe de nível

Peça de mapa tem borda, e a borda precisa casar com a vizinha. Aqui a "borda" é o estado da economia: a Selic, a inflação dos últimos 12 meses e se a inflação está acelerando ou freando. Entre os trechos do bioma sorteado, o gerador prefere os que começam num estado parecido com o do ponto em que o futuro está.

Sem o encaixe, um trimestre de 2015 (inflação de 10%) podia cair num momento de Selic a 6%, uma combinação que quase não aconteceu. Com ele, juro e inflação seguem coerentes, e a Selic reage à inflação como o Banco Central reage: a inflação sobe e o juro sobe nos meses seguintes.

Na estatística, isso é o bootstrap do vizinho mais próximo (Lall e Sharma, 1996): o próximo pedaço é sorteado entre os que começam mais parecidos com o fim do anterior.

---

## A tendência de cada ativo chega pela metade

Copiar os dias da própria ação traz junto o que ela rendeu no passado: quem subiu muito desde 2000, como a NVDA, subiria muito em todo futuro. O gerador repete o jeito de cada ação oscilar (os dias bruscos, a agitação, o quanto anda junto com as outras), mas devolve só metade da vantagem que ela teve sobre os pares.

Os pares de uma ação são as outras ações da mesma origem: ação da B3 com ação da B3, ação americana com ação americana. A vantagem é quanto ela rendeu por dia a mais que a média dos pares, nos pregões em que ela negociou. Num exemplo: uma ação que rendeu 10 pontos por ano acima dos pares passa a render 5 acima nos futuros, e uma que rendeu 4 abaixo passa a render 2 abaixo. ETF, FII, BDR e cripto repetem o próprio histórico, sem desconto.

A oscilação, os tombos, as crises e o andar junto dos ativos não mudam: só a tendência de longo prazo da ação encolhe em direção aos pares.

---

## Os controles da geração

Os controles ficam no diálogo **Gerar dados futuros** da [Central de dados](../como-usar/central-de-dados.md), à esquerda; a prévia fica à direita.

![O diálogo Gerar dados futuros, com a prévia dos preços e a escolha da temperatura](/demo/gifs/future-data.gif)

**Até quando.** O fim do futuro, sempre num 31 de dezembro, com atalhos de +1, +2, +5 e +10 anos; o gerador aceita até 30 anos depois do último dado real. Cada série continua do dia útil seguinte ao seu último dado real.

**Semente.** Um número que fixa o sorteio. A mesma semente com os mesmos controles gera sempre o mesmo futuro, e outra semente gera outro futuro igualmente plausível.

**Temperatura**, de 0 a 3, padrão 1. Como a temperatura de uma IA que escreve texto: em 1, o sorteio respeita o histórico como foi; abaixo de 1, favorece trechos calmos; acima, favorece os agitados. A tabela mostra o que cada valor produz em 100 futuros de 5 anos. "Volatilidade anual" é o quanto o Ibovespa costuma oscilar num ano: 24% quer dizer que um ano típico sobe ou cai uns 24% em torno da média.

| Temperatura | Volatilidade anual (mediana) | Anos com queda de mais de 30% |
| --- | --- | --- |
| 0 | 17% | 5% |
| 1 | 24% | 28% |
| 2 | 43% | 64% |
| 3 | 68% | 96% |

O ano mais agitado desde 2000 foi 2008, com volatilidade de 52%. A temperatura 2 fica perto dele; a 3 é o "modo apocalipse": todo ano é pior que 2008.

**Nível da inflação**, de −5 a +20 pontos, padrão 0. Os trechos reais nunca passam do que já aconteceu desde 2000; o nível é o jeito de sair disso. Ele soma pontos à inflação anual de forma permanente: cresce em seis meses e fica. A Selic reage subindo 1,5 vez o que a inflação subiu, e depois assenta em 1 vez: o juro real (o juro descontado da inflação) fica perto do de hoje. Esse é o princípio de Taylor (Taylor, 1993): para conter a inflação, o Banco Central sobe o juro mais do que a inflação subiu, senão o juro descontado da inflação cai e a alta continua. A bolsa leva um tombo enquanto o juro real está alto, como sentiu no histórico (em média, o Ibovespa caiu 2,9% no trimestre para cada ponto de alta da Selic), e recupera quando a Selic assenta. Por cima disso, todo ativo sobe com a inflação somada, porque os preços das empresas sobem junto com os dos outros produtos: no longo prazo, inflação mais alta não deixa a bolsa mais rica nem mais pobre em poder de compra.

| Nível | Inflação média no ano | Selic média | Tombo da bolsa na transição | Volta em |
| --- | --- | --- | --- | --- |
| −5 | 1% | 9% | +7% | 3 anos |
| 0 | 6% | 14% | — | — |
| +10 | 16% | 24% | −13% | 4 anos |
| +20 | 26% | 35% | −24% | 4 anos |

Medianas de 50 futuros de 10 anos partindo de hoje, com a Selic em 13,65%. O tombo é o quanto o Ibovespa, descontada a inflação (em poder de compra), chega a ficar abaixo do mesmo futuro sem nível: −13% quer dizer que, no pior momento, a carteira de ações compra 13% a menos do que compraria sem a inflação extra. Ele chega no sexto mês, quando o juro real está no ponto mais alto, e "volta em" é quando a diferença cai para menos de 1%. Com −5 é o inverso: o juro cai e a bolsa sobe na transição. Em 10 anos a bolsa real fica parecida em qualquer nível, uns +19% no futuro do meio.

**Frequência dos surtos**, de 0 a 5 por década, padrão 0. Um surto é uma alta de inflação que passa: sobe em meio ano e perde metade da força a cada ano, como a de 2015. A Selic sobe 1,5 vez o que a inflação subiu e a bolsa leva o tombo do juro, sem a compensação do nível, porque o preço das empresas não fica mais alto de forma permanente. Os surtos são sorteados ano a ano e podem se somar. A frequência 1 quer dizer que, em média, 1 ano em 10 abre um surto; com 5, a chance sobe a 1 em 2. Com 0, não há surtos e a intensidade não conta.

**Intensidade dos surtos**, de 2 a 20 pontos, padrão 6. É o pico médio de cada surto; o de cada um é sorteado entre metade e uma vez e meia esse valor (com 6, de 3 a 9 pontos).

| Surtos por década | Anos com inflação de 12 meses acima de 10% |
| --- | --- |
| 0 | 0,8 |
| 1 | 1,8 |
| 3 | 3,1 |
| 5 | 4,9 |

Médias de 50 futuros de 10 anos, com intensidade 6. Mesmo com 0 surtos o histórico traz uns 0,8 ano acima de 10% em 10 anos, porque o futuro de hoje parte de uma inflação alta.

**PIB e desemprego na prévia.** A prévia também mostra o crescimento do PIB (em 12 meses) e o desemprego, para ver o que o nível e os surtos fazem com a economia. Eles não são sorteados nem gravados: saem de uma conta mês a mês, a partir do último valor real, com a Selic e a inflação do futuro e a alta da bolsa em 12 meses. Juro real alto (a Selic descontada a inflação, acima de 5% ao ano) freia o crescimento; bolsa em alta, também descontada a inflação, ajuda um pouco. O desemprego sobe quando o PIB cresce menos que 2% ao ano e cai quando cresce mais (a regra de Okun: quando a economia anda mais devagar que o normal, sobra gente sem emprego). A partida usa a mesma conta, mês a mês, e soma a ela os gastos e as decisões do governo do jogo; a prévia mostra a economia sem essa parte.

---

## Os indicadores, um por um

O Ibovespa repete os movimentos do trecho sorteado, como uma ação.

A Selic parte do valor real de hoje e soma as variações do trecho sorteado, sem passar do mínimo e do máximo vistos desde 2000 (1,9% a 26,4% ao ano). O nível e os surtos somam por cima.

O CDI acompanha a Selic, com a mesma diferença que os dois tinham no último dia real.

No IPCA, a inflação de cada mês é a do mês sorteado. A inflação mensal oscila em torno de uma média e não se acumula como a Selic; somar variações de IPCA levaria a inflações absurdas. O nível e os surtos somam por cima.

---

## Casos especiais

Ação que abriu capital depois do trecho sorteado: se o trecho é de 2008 e a ação só existe desde 2020, ela segue o movimento das ações do mesmo segmento naquele dia (ou do setor, ou do Ibovespa), na proporção do quanto costuma acompanhá-las, mais uma variação própria sorteada do histórico dela.

Erro de dado da fonte: alguns ativos têm, no histórico baixado, dias em que o preço vai a quase zero e volta no dia seguinte. Uma alta acima de 100% ou uma queda abaixo de 50% num dia é tratada como dia sem pregão, para o erro não ser copiado para o futuro.

Dividendos: o sorteio dos trechos usa o retorno total do ativo: o preço mais os dividendos, como se cada um fosse reinvestido na data ex. Assim a ação que pagava bem continua dando o mesmo retorno a quem a segura. O ativo que pagava continua pagando: o rendimento anual e os meses de pagamento vêm dos últimos cinco anos reais (até 12 meses completos cada um), com variação de até 30% de um ano para o outro, e cada data ex gerada tira do preço o valor pago. Um ativo que ficou os últimos dois anos sem pagar deixa de pagar, e a cripto não paga. O gerador não sorteia desdobramento.

Abertura, máxima, mínima e volume vêm do mesmo dia real sorteado, como proporção do fechamento e do volume típico do ativo naquela época.

---

## Quão realista é

Para cada critério, o histórico real (2000 a 2026, 37 ações e fundos imobiliários de 10 setores) comparado com 100 futuros gerados, com temperatura 1, nível 0 e sem surtos.

**Dias bruscos (curtose).** Mede o quanto aparecem dias extremos, como um −10% num pregão. Vale 0 numa curva em forma de sino perfeita, em que esses dias praticamente não existem; quanto maior, mais dias bruscos. Real: 53. Gerado: 23. Passeio aleatório: 0. Parte do 53 real ainda é erro de dado da fonte.

**Memória da agitação.** Correlação entre o tamanho do movimento de hoje e o de daqui a 20 pregões: 0 quer dizer que um dia agitado não diz nada sobre o mês seguinte. Real: 0,08. Gerado: 0,07. Passeio aleatório: 0.

**Ativos andando juntos.** Correlação média entre os retornos diários de dois ativos: 1 é andar idêntico, 0 é não ter relação. A tela de [Correlação entre Ativos](../como-usar/correlacao.md) explica a leitura. Real: 0,38 entre ativos do mesmo setor e 0,25 entre setores diferentes. Gerado: 0,35 e 0,20.

**Queda máxima no ano.** A maior queda do Ibovespa de um pico até o fundo dentro de um ano. Real: mediana de −20%, pior ano −60% (2008), e queda acima de 30% em 6 de 26 anos (23%). Gerado: −20%, pior −71%, e 28% de 500 anos.

**Indicadores reagindo uns aos outros** (por trimestre; real em 309 meses desde 2001):

| Relação | Real | Gerado |
| --- | --- | --- |
| A inflação acelera e a Selic sobe no trimestre seguinte | 0,37 | 0,33 |
| A Selic sobe e o Ibovespa cai no mesmo trimestre | −0,31 | −0,24 |
| Meses com juro abaixo da inflação | 6% | 4% |
| Inflação de 12 meses (do 5º ao 95º futuro) | 2,9% a 11,0% | 2,9% a 10,1% |

Uma correlação de 0,37 é uma tendência moderada, não uma regra: em 2008 a Selic caiu e a bolsa despencou junto, porque a crise derrubou os dois. Por isso o gerador copia as relações dos trechos reais em vez de impor uma regra fixa.

**Teste fora da amostra.** O teste mais duro: gerar 2020 a 2024 usando só o histórico até 2019 e ver se o que aconteceu de verdade cai dentro da faixa dos 100 futuros (do 5º ao 95º pior). O ideal é cair dentro em cerca de 90% das séries. Caiu em 23 de 36 séries no retorno e em 26 de 36 na queda máxima. O ciclo de 2020 a 2022, com a Selic a 2% e depois a alta mais rápida desde o Plano Real, ficou fora de todos os futuros, porque nada parecido existia no histórico até 2019.

---

## Limites

- Sem nível e sem surtos, o futuro nunca traz um tipo de crise que não aconteceu desde 2000. Uma pandemia ou um ciclo de juros inédito só aparece se você pedir, pela temperatura, pelo nível ou pelos surtos.
- O gerador não acerta o destino de uma empresa: ele reproduz a estrutura do mercado (crises, setores, juros), não as surpresas de uma empresa específica, como um escândalo contábil.
- Os futuros partem do momento atual e são coerentes com ele, o que também os deixa mais parecidos entre si do que o futuro real costuma ser.

---

## Referências

- Künsch, H. R. (1989). *The jackknife and the bootstrap for general stationary observations*. The Annals of Statistics, 17(3), 1217–1241. Bootstrap em blocos.
- Hamilton, J. D. (1989). *A new approach to the economic analysis of nonstationary time series and the business cycle*. Econometrica, 57(2), 357–384. Troca de regimes.
- Lall, U.; Sharma, A. (1996). *A nearest neighbor bootstrap for resampling hydrologic time series*. Water Resources Research, 32(3), 679–693. Bootstrap do vizinho mais próximo.
- Taylor, J. B. (1993). *Discretion versus policy rules in practice*. Carnegie-Rochester Conference Series on Public Policy, 39, 195–214. Princípio de Taylor.
