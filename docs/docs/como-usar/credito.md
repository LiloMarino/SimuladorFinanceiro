---
description: Como pedir empréstimo, o que a nota de risco decide, o consignado do Servidor, a amortização, o atraso e o crédito em nome de uma gestora.
---

# Crédito

A tela **Crédito** deixa você pegar dinheiro emprestado para investir e acompanhar o que deve. O empréstimo entra no caixa na hora e vira parcelas fixas, debitadas do caixa na data de cada uma.

![A tela Crédito, com a dívida atual, a nota AAA e um empréstimo novo sendo montado](/demo/screens/credit.png)

A dívida pesa no ranking: o **patrimônio líquido** é tudo o que você tem investido e em caixa menos o que ainda deve.

## A nota de risco

Sua **nota de risco** vai de **AAA** (a melhor) até **D** e vem de uma pontuação de 0 a 100, que soma três partes.

![A nota AAA, 93 de 100, com os pontos de alavancagem, volatilidade e pagamentos em dia](/demo/screens/credit-rating.png)

A **alavancagem** vale até 40 pontos e mede quanto da sua riqueza é dívida. Sem dívida vale 40, e cada 10% de dívida sobre o patrimônio líquido tira 4 pontos. Ex.: R$ 100 mil de dívida com R$ 400 mil de patrimônio é 25% e dá 30 pontos. Entram na dívida o crédito, o empréstimo da compra com margem e o valor das ações vendidas a descoberto: com R$ 10 mil seus e R$ 20 mil emprestados na margem, a dívida é o dobro do patrimônio e esta parte da nota vai a zero.

A **volatilidade** vale até 30 pontos e mede o quanto o patrimônio balança, pelo tamanho típico das oscilações diárias levado para um ano. De 0% a 45% ao ano a nota perde pontos aos poucos, e a partir de 45% vale zero. Ex.: um patrimônio com volatilidade de 15% ao ano fica com 20 dos 30 pontos. Com menos de 21 pregões de histórico, a volatilidade conta como 0%, e ninguém perde ponto por estar começando.

Os **pagamentos em dia** valem até 30 pontos, e cada parcela atrasada tira 10. Contam as parcelas atrasadas nos últimos 12 meses e também as que seguem vencidas e sem pagar, por mais antigas que sejam.

A alavancagem e a volatilidade são recalculadas no fim de cada mês. Uma parcela atrasada derruba a nota na hora.

| Nota | Pontos | Juro | Dívida até |
| --- | --- | --- | --- |
| AAA | 90 a 100 | Selic + 3 | 100% do patrimônio |
| AA | 80 a 89 | Selic + 4 | 80% |
| A | 70 a 79 | Selic + 5 | 60% |
| BBB | 60 a 69 | Selic + 6,5 | 45% |
| BB | 50 a 59 | Selic + 8 | 30% |
| B | 40 a 49 | Selic + 10 | 20% |
| CCC | 30 a 39 | Selic + 13 | 10% |
| D | 0 a 29 | sem crédito novo | 0% |

A **Selic** é a taxa básica de juros da economia, definida pelo Banco Central ([como ela se move](../como-funciona/governo-medidas-e-economia.md#a-selic-no-copom)). O "+ 3", "+ 5" e os demais são pontos percentuais por ano somados a ela. Ex.: nota A com a Selic em 4,25% paga 4,25% + 5 = **9,25% ao ano**. Se a renda fixa mais cara do dia rende mais que isso, o juro sobe para essa taxa mais 0,5 ponto, para que pegar emprestado e aplicar em renda fixa nunca seja ganho garantido. Os títulos dos [bancos da sala](./bancos.md) não entram nessa comparação.

## Contratar um empréstimo

Preencha **Quanto você quer**, até o limite que a sua nota permite, e escolha o **prazo**, de 6 a 60 parcelas. Os botões abaixo do campo somam R$ 1.000, R$ 5.000 ou R$ 10.000 ao valor, e **Máx** pede o limite inteiro. Segurando Shift, eles viram 25%, 50% e 75% do limite. A tela mostra a **parcela**, o **juro total** e um aviso comparando o juro com o que a sua carteira rendeu em 12 meses.

![Pedindo um empréstimo pela Carteira: valor, revisão, assinatura e o empréstimo na lista](/demo/gifs/credit.gif)

O bloco **Se você assinar** mostra, de hoje para depois do empréstimo, a **dívida**, as **parcelas por mês**, a **alavancagem** (a dívida dividida pelo patrimônio) e a **sobra do limite**, com a barra do limite logo abaixo. Ex.: com R$ 30.000 de dívida, um empréstimo de R$ 50.000 leva a dívida a R$ 80.000. Clique em **Revisar e assinar**: o dinheiro cai no caixa e o juro fica travado até o fim do contrato.

As parcelas seguem a **Tabela Price**: o valor é sempre o mesmo, mas no começo a maior parte é juro e, a cada mês, o juro cai e a parte que abate a dívida cresce. Ex.: R$ 50.000 em 24 parcelas a 9,25% ao ano dá parcela de **R$ 2.281,48** e **R$ 4.755,40** de juro no total.

### Pegar no banco de um amigo

Numa sala em que algum [banco](./bancos.md#emprestar-a-quem-joga) empresta a jogadores, o empréstimo ganha a linha **Onde pegar**. Ela já vem com a melhor oferta para o valor e o prazo pedidos: a que devolve menos no total e, no empate, a que empresta mais. O selo diz o que ela tem de melhor, **Mais barata** ou **Maior limite**.

Clicar na linha, em **comparar**, abre as ofertas, o **Crédito comum** e a de cada banco, cada uma com o juro ao ano e até quanto empresta. Clicar numa delas escolhe quem vai assinar o empréstimo, e o juro, a parcela e o total da tela passam a ser os dela.

Ex.: nota A com a SELIC a 12% ao ano, R$ 2.000 em 12 parcelas:

| Quem empresta | Juro ao ano | Parcela | Você devolve |
| --- | --- | --- | --- |
| Crédito comum | 17% | R$ 181,28 | R$ 2.175,31 |
| Banco cobrando 2 pontos abaixo do mercado | 15% | R$ 179,63 | R$ 2.155,54 |

Uma oferta que não dá para pegar diz o motivo na própria linha: o banco é seu, ele não empresta à sua nota, não tem caixa livre nem crédito da sua nota para tanto, está abaixo da Basileia mínima ou o valor passa do que ele empresta a uma pessoa só.

A nota de risco e o limite de dívida são os mesmos em qualquer credor, e as dívidas somam. Parcela, amortização, quitação e atraso funcionam igual, e **Seus empréstimos** mostra o **Credor** de cada um. O consignado e o crédito automático das estratégias são sempre do crédito comum.

### Consignado do Servidor

Quem tem a profissão Servidor ganha, ao lado do empréstimo **Comum**, a opção **Consignado**, exclusiva da conta pessoal. O consignado paga a Selic mais 2 pontos ao ano, sem depender da nota, e a parcela sai junto com o salário, na virada do mês, então nunca atrasa. A primeira parcela vem na primeira virada de mês depois de 30 dias da assinatura.

![Um consignado de R$ 5.000 em 12 meses, com o valor da parcela e a margem por mês](/demo/screens/credit-payroll.png)

O limite é a margem consignável: as parcelas de todos os seus consignados somam no máximo 35% do salário líquido. Ex.: com salário líquido de R$ 6.000, as parcelas somam até R$ 2.100 por mês. O consignado usa o mesmo limite de dívida do empréstimo comum. O diálogo **Assinar o consignado** mostra o custo e o efeito na margem antes de você confirmar, e a tela diz quanto de juro o consignado poupa em relação ao comum.

## Crédito em nome da gestora

O gestor principal também pede empréstimo no nome de uma gestora. Na página da gestora, o botão **Pedir empréstimo** troca a conta ativa para ela e abre o crédito. A tela segue a **conta ativa da barra de cima**: com a gestora selecionada, tudo ali (nota, limite, empréstimos, parcelas) é dela, e o nome dela aparece no topo.

O dinheiro entra no caixa da gestora e as parcelas saem dele. A nota de risco da gestora sai do histórico diário dela, não do seu. Se a gestora deve taxa ao gestor, o empréstimo quita essa dívida primeiro. Ex.: R$ 200.000,00 de empréstimo numa gestora com R$ 18.420,00 de taxa a pagar: R$ 18.420,00 quitam a taxa e R$ 181.580,00 entram no caixa. A dívida aparece em duas partes no resumo, o saldo dos **empréstimos** e a **taxa a pagar**, somadas na dívida total. Na página da gestora, as duas descontam do patrimônio.

O diálogo de revisão mostra o que pesa para os cotistas, porque o juro sai do patrimônio deles. Mostra quanto o primeiro mês de juros custa e quanto isso é por cota: R$ 2.452,63 de juro num mês numa gestora com 36.740 cotas dão cerca de R$ 0,07 por cota. Mostra também a dívida dividida pelo patrimônio da gestora, hoje e depois do empréstimo, com a nota recalculada. Ex.: R$ 180.000,00 de dívida sobre R$ 2.368.000,00 de patrimônio dão 7,6%, e quanto menor esse número, melhor a nota.

### Tela travada

Duas contas não pedem crédito, e a tela diz por quê. O **Fundo Soberano** mostra "Você está controlando o Fundo Soberano", porque ele não toma crédito. O **co-gestor** mostra "Você é co-gestor desta gestora": o crédito em nome dela é do gestor principal, e o co-gestor opera a carteira, mas não contrata dívida por ela. Na tela travada, **Usar a conta pessoal** volta para a sua conta, e há um botão por gestora que você gere como principal.

## Pagar antes

Em **Seus empréstimos**, **Amortizar** paga uma parte e **Quitar** paga tudo. Como o juro só corre sobre o que falta, pagar antes abate os juros que ainda não correram. Ao amortizar, você escolhe se a economia reduz o **prazo** (a mesma parcela, em menos meses) ou a **parcela** (os mesmos meses, com parcela menor).

## Parcela atrasada

Na data da parcela, se o caixa não cobre, a conta vende renda fixa por conta própria para completar o valor, como descreve o [resgate automático](../como-funciona/renda-fixa-e-tesouro.md#resgate-automático). O cheque especial não entra nessa conta. Só quando nem isso basta a parcela fica **em atraso**: cobra-se uma multa única de 2% e uma mora de 1% ao mês (simples, por dia corrido) sobre a parcela. Ex.: uma parcela de R$ 1.000 paga com 30 dias de atraso custa R$ 20 de multa e R$ 10 de mora.

A linha do empréstimo fica destacada com o botão **Pagar**, e a nota cai na hora. Um aviso chega 7 dias antes de uma parcela sem caixa. Quando o patrimônio líquido fica negativo, ou seja, a dívida passa do que você tem, você aparece como **Negativado** nas estatísticas e no ranking.

## Crédito automático das estratégias

Estratégias e bots que suportam alavancagem têm o parâmetro **Alavancar**. Ligado, a conta toma empréstimo sozinha quando o Ibovespa sobe 2% acima da média dos últimos 200 pregões, até a **Dívida-alvo**, que por padrão é 20% do patrimônio (aceita de 5% a 50%) e respeita o teto da sua nota. Quando o Ibovespa cai 2% abaixo da média, a conta vende ações e quita a dívida. Entre os dois pontos ela fica como estava, para não entrar e sair por uma oscilação perto da média. O caixa parado amortiza o empréstimo mais caro, e o atraso é pago assim que há caixa.

Cada contratação, amortização, quitação e pagamento de atraso vira uma linha no registro da estratégia, com o motivo, e as parcelas cobradas todo mês ficam de fora. Para a estratégia, o caixa já vem sem as parcelas dos próximos 30 dias, em toda conta que tem empréstimo. Os parâmetros estão no [Catálogo de estratégias](../referencia/catalogo-de-estrategias.md#alavancagem). No lobby, a aba **Em lote** tem o botão **Alavancar os bots que suportam**: os bots sorteados nascem com a alavancagem ligada e a dívida-alvo padrão.

## Onde a dívida aparece

Na [Carteira](./carteira.md), o patrimônio vira **Patrimônio líquido**, com o detalhe de ativos, dívida e quanto dos ativos é financiado. Nas [Estatísticas](./estatisticas.md), a aba Risco tem a tabela **Dívida na sala**, e a aba Rentabilidade mostra o juro pago e o custo da dívida, o juro médio dos seus empréstimos com mais peso para os de maior saldo, ao lado do retorno do período. No menu, o item **Crédito** ganha um ponto vermelho quando há parcela em atraso.
