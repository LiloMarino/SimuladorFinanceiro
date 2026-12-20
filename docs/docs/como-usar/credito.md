---
sidebar_position: 8.5
---

# Crédito

A tela **Crédito** deixa você pegar dinheiro emprestado para investir e acompanhar o que deve. O empréstimo entra no caixa na hora e vira parcelas fixas, debitadas do caixa na data de cada uma.

A dívida pesa no ranking: o **patrimônio líquido** é tudo o que você tem investido e em caixa **menos** o que ainda deve.

## A nota de risco

Sua **nota de risco** vai de **AAA** (a melhor) até **D** e vem de uma pontuação de 0 a 100, que soma três partes:

- **Alavancagem (até 40 pontos):** quanto da sua riqueza é dívida. Sem dívida vale 40; cada 10% de dívida sobre o patrimônio líquido tira 4 pontos. Ex.: R$ 100 mil de dívida com R$ 400 mil de patrimônio é 25% e dá 30 pontos. Entram na dívida o crédito, o empréstimo da compra com margem e o valor das ações vendidas a descoberto: com R$ 10 mil seus e R$ 20 mil emprestados na margem, a dívida é o dobro do patrimônio e esta parte da nota vai a zero.
- **Volatilidade (até 30 pontos):** o quanto o patrimônio balança, medido pelo tamanho típico das oscilações diárias levado para um ano. De 0% a 45% ao ano a nota perde pontos aos poucos; a partir de 45% vale zero. Com menos de 21 pregões de histórico, conta como 0%.
- **Pagamentos em dia (até 30 pontos):** cada parcela atrasada nos últimos 12 meses tira 10 pontos.

A alavancagem e a volatilidade são recalculadas no fim de cada mês. Parcela atrasada derruba a nota na hora.

| Nota | Pontos | Juro | Dívida até |
| --- | --- | --- | --- |
| AAA | 90 a 100 | SELIC + 3 | 100% do patrimônio |
| AA | 80 a 89 | SELIC + 4 | 80% |
| A | 70 a 79 | SELIC + 5 | 60% |
| BBB | 60 a 69 | SELIC + 6,5 | 45% |
| BB | 50 a 59 | SELIC + 8 | 30% |
| B | 40 a 49 | SELIC + 10 | 20% |
| CCC | 30 a 39 | SELIC + 13 | 10% |
| D | 0 a 29 | sem crédito novo | 0% |

O "+ 3", "+ 5" e os demais são pontos percentuais por ano somados à SELIC. Ex.: nota A com a SELIC em 4,25% paga 4,25% + 5 = **9,25% ao ano**. Se a renda fixa mais cara do dia rende mais que isso, o juro sobe para essa taxa mais 0,5 ponto, para que pegar emprestado e aplicar em renda fixa nunca seja ganho garantido.

## Contratar um empréstimo

1. Digite o **valor** (até o limite que a sua nota permite) e escolha o **prazo**, de 6 a 60 parcelas.
2. A tela mostra a **parcela**, o **juro total** e um aviso comparando o juro com o que a sua carteira rendeu em 12 meses.
3. O bloco **Se você assinar** mostra, de hoje para depois do empréstimo, a **dívida**, as **parcelas por mês**, a **alavancagem** (dívida dividida pelo patrimônio) e a **sobra do limite**, com a barra do limite logo abaixo. Ex.: com R$ 30.000 de dívida, um empréstimo de R$ 50.000 leva a dívida a R$ 80.000.
4. Clique em **Revisar e assinar**. O dinheiro cai no caixa e o juro fica travado até o fim do contrato.

As parcelas seguem a **Tabela Price**: o valor é sempre o mesmo, mas no começo a maior parte é juro e, a cada mês, o juro cai e a parte que abate a dívida cresce. Ex.: R$ 50.000 em 24 parcelas a 9,25% ao ano dá parcela de **R$ 2.281,48** e **R$ 4.755,40** de juro no total.

## Crédito em nome da gestora

O gestor principal também pede empréstimo **no nome de uma gestora**. Na página da gestora, o botão **Pedir empréstimo** troca a conta ativa para ela e abre o crédito. A tela do crédito segue a **conta ativa da barra de cima**: com a gestora selecionada, tudo ali (nota, limite, empréstimos, parcelas) é dela, e o nome dela aparece no topo.

- **O dinheiro entra no caixa da gestora** e as parcelas saem dele. A nota de risco da gestora sai do histórico diário dela, não do seu.
- **Taxa a pagar primeiro:** se a gestora deve taxa ao gestor, o empréstimo quita essa dívida antes de sobrar caixa. Ex.: R$ 200.000,00 de empréstimo numa gestora com R$ 18.420,00 de taxa a pagar: R$ 18.420,00 quitam a taxa e R$ 181.580,00 entram no caixa.
- **A dívida aparece em duas partes** no resumo: o saldo dos **empréstimos** e a **taxa a pagar**, somados na dívida total. Na página da gestora, o saldo dos empréstimos aparece ao lado da taxa a pagar e desconta do patrimônio.
- **Juros do primeiro mês:** o diálogo de revisão mostra quanto o primeiro mês de juros custa à gestora e quanto isso é por cota, porque o juro sai do patrimônio dos cotistas. Ex.: R$ 2.452,63 de juro num mês numa gestora com 36.740 cotas dão cerca de R$ 0,07 por cota.
- **Dívida sobre o patrimônio:** a revisão mostra a dívida dividida pelo patrimônio da gestora, hoje e depois do empréstimo, e a nota é recalculada com o número novo. Ex.: R$ 180.000,00 de dívida sobre R$ 2.368.000,00 de patrimônio dão 7,6%; quanto menor, melhor para a nota.

### Tela travada

Duas contas não pedem crédito, e a tela diz por quê:

- **Fundo Soberano:** "Você está controlando o Fundo Soberano". Ele não toma crédito.
- **Co-gestor:** "Você é co-gestor desta gestora". O crédito em nome dela é do gestor principal; o co-gestor opera a carteira, mas não contrata dívida por ela.

Na tela travada, **Usar a conta pessoal** volta para a sua conta e há um botão por gestora que você gere como principal.

## Pagar antes

Em **Seus empréstimos**, **Amortizar** paga uma parte e **Quitar** paga tudo. Como o juro só corre sobre o que falta, pagar antes abate os juros que ainda não correram. Ao amortizar, você escolhe se a economia reduz o **prazo** (mesma parcela, menos meses) ou a **parcela** (mesmos meses, parcela menor).

## Crédito automático das estratégias

Estratégias e bots que suportam alavancagem têm o parâmetro **Alavancar**. Ligado, a conta toma empréstimo sozinha quando o Ibovespa sobe 2% acima da média dos últimos 200 pregões, até a **Dívida-alvo** (por padrão 20% do patrimônio, de 5% a 50%), respeitando o teto da sua nota. Quando o Ibovespa cai 2% abaixo da média, vende ações e quita a dívida; entre os dois, a conta fica como estava, sem entrar nem sair por uma oscilação perto da média; o caixa parado amortiza o empréstimo mais caro e o atraso é pago assim que há caixa.

Cada contratação, amortização, quitação e pagamento de atraso vira uma linha no registro da estratégia, com o motivo. As parcelas cobradas todo mês não entram. Para a estratégia, o caixa já vem sem as parcelas dos próximos 30 dias, em toda conta que tem empréstimo, alavancada ou não.

No lobby, a aba **Em lote** tem o botão **Alavancar os bots que suportam**: os bots sorteados nascem com a alavancagem ligada e a dívida-alvo padrão.

## Parcela atrasada

Se não houver caixa na data, a parcela fica **em atraso**: cobra-se uma multa única de 2% e uma mora de 1% ao mês (simples, por dia corrido) sobre a parcela. A linha do empréstimo fica destacada com o botão **Pagar** e a nota cai na hora. Um aviso chega 7 dias antes de uma parcela sem caixa.

Quando o patrimônio líquido fica negativo (a dívida passa do que você tem), você aparece como **Negativado** nas estatísticas e no ranking.

## Onde a dívida aparece

- **Carteira:** o patrimônio vira **Patrimônio líquido**, com o detalhe de ativos, dívida e quanto dos ativos é financiado.
- **Estatísticas:** a aba Risco tem a tabela **Dívida na sala** e a aba Rentabilidade mostra o juro pago e o custo da dívida (o juro médio dos seus empréstimos, dando mais peso aos de maior saldo) ao lado do retorno do período.
- **Menu:** o item **Crédito** ganha um ponto vermelho quando há parcela em atraso.
