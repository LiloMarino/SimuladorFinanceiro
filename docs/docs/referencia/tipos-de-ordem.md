---
description: "Ordem a mercado, limitada, stop, alvo e proteção (OCO), venda a descoberto e compra com margem: o que cada uma faz e quais são as regras."
---

# Tipos de ordem

A boleta (o card **Nova ordem** na página de cada ativo) aceita os tipos abaixo. Como usá-la, passo a passo, está em [Renda variável](../como-usar/renda-variavel.md).

| Tipo | Quando executa | Você controla o preço | Execução garantida |
| --- | --- | --- | --- |
| A mercado | Na hora, pela melhor oferta do livro | Não | Alta, se houver oferta |
| Limitada | Quando alguém aceita o seu preço ou um melhor | Sim | Não |
| Stop (gatilho) | Quando o preço toca o gatilho; depois vira mercado ou limitada | Só o gatilho | Não |
| Alvo e proteção (OCO) | Quando o preço toca o alvo ou a proteção; uma cancela a outra | Os dois preços | Não |

## Ordem a mercado

A ordem a mercado executa na hora pela melhor oferta do [livro](../como-funciona/preco-e-ofertas.md). Serve quando a execução importa mais que o preço exato, em ativos com muita negociação.

Ex.: a melhor oferta de venda de VALE3 está em R$ 65,50 e você manda comprar 100 a mercado. A compra sai a R$ 65,50, ou perto disso se a oferta não cobrir as 100.

Se o preço subir entre o clique e a execução e o caixa não pagar mais a quantidade pedida, a compra a mercado leva a maior quantidade que cabe no caixa. Só é recusada, com "Saldo insuficiente", se nem uma unidade couber.

Na compra a mercado, o campo alterna entre **Quantidade** e **Valor**. Por valor, a boleta mostra a quantidade como estimada (≈) e a compra leva o que o valor paga ao preço da execução, sem passar dele.

## Ordem limitada

A ordem limitada só executa ao preço que você escolheu ou a um melhor: um limite de compra abaixo do preço de hoje espera o preço cair, e um limite de venda acima espera ele subir. Enquanto isso, ela fica no livro de ofertas.

Ex.: VALE3 está a R$ 65,50 e você manda comprar 100 com limite de R$ 65,00. A ordem espera no livro até a ação cair a R$ 65,00 ou menos.

A ordem pode nunca executar, se o preço não chega, e pode executar só em parte. Execução parcial é quando só parte da quantidade encontra comprador ou vendedor: você manda comprar 100 ações a R$ 10,00, só existem 30 nesse preço, e as 70 restantes ficam esperando no livro.

## Ordem stop

Ligue **Esperar um gatilho (stop)** para a ordem só ir ao livro quando o preço tocar o **Preço do gatilho**. Com a ordem a mercado, ela executa assim que o gatilho dispara. Com a **Limitada**, o **Preço limite depois do gatilho** vale a partir daí. O cabeçalho do card mostra o selo **Stop** ou **Stop limitada**, e a ordem fica ativa até executar ou ser cancelada.

O uso típico é limitar a perda: com ações compradas a R$ 40,00, uma venda stop com gatilho em R$ 38,00 sai se o preço cair até lá.

Quando o stop a mercado executa só uma parte, a ordem termina ali e o aviso diz quanto saiu e por quê: "O stop executou 4 de 10. Acabou a oferta de venda no mercado".

## Alvo e proteção (OCO)

A ordem **OCO** envia duas saídas da mesma posição de uma vez: o **alvo**, que realiza o ganho quando o preço chega onde você quer, e a **proteção**, que corta a perda quando o preço cai ao limite que você aceita. Quando uma executa, a outra é cancelada.

![O Alvo e proteção de 971 PETR4, com o alvo 10% acima, a proteção 7% abaixo e o resultado de cada um](/demo/screens/target-stop.png)

Ex.: você comprou 100 ações a R$ 40,00. Com o alvo em R$ 45,00 e a proteção em R$ 38,00, o par fica no livro. Se o preço chega a R$ 45,00, o alvo vende as 100 com ganho de R$ 5,00 por ação e a proteção é cancelada. Se cai a R$ 38,00, a proteção vende a mercado e o alvo é cancelado: a perda fica perto de R$ 2,00 por ação (a venda a mercado pode sair um pouco abaixo do gatilho se o preço andar rápido).

Há duas formas de armar o par:

- Pela terceira opção do tipo de ordem, **Alvo e proteção**, para quem já tem posição. A boleta mostra uma escada com o alvo no alto, o preço de hoje no meio e a proteção embaixo, cada um com a distância até hoje. Logo depois de uma compra ou venda a descoberto, a faixa **Comprou N TICKER a R$ X** (ou **Vendeu**) traz o atalho **Programar saída**, que leva a boleta direto a essa opção.
- Pela chave **Com alvo e proteção**, ao enviar uma ordem de entrada que vai ao livro. O par nasce quando a entrada executa, para a quantidade executada; cancelar a entrada cancela a saída.

Regras do par:

- As duas ordens protegem as mesmas ações. Elas ficam reservadas uma vez só, e o que sobra volta para a posição livre quando o par termina.
- Alvo e proteção ficam de lados opostos do preço atual: na posição comprada, o alvo acima e a proteção abaixo; na posição vendida a descoberto, o contrário, e o par é de recompras.
- A quantidade é em unidades, sem valor em reais, e a ordem não usa margem. A boleta preenche o par de venda com todas as ações livres e o de recompra com o vendido que ainda não tem recompra aberta; você pode digitar menos.
- A proteção fica do lado de cá da chamada de margem. Na posição vendida, a proteção (que recompra na alta) tem de ficar abaixo do preço da chamada; na comprada com margem, a proteção (que vende na queda) tem de ficar acima. Do outro lado a chamada encerra a posição antes, e a proteção nunca dispararia: o campo mostra o preço da chamada e a ordem não sai.
- O par entra inteiro ou não entra: se uma das duas ordens for inválida (lado errado do preço, quantidade acima da posição), nenhuma é enviada.
- Cancelar uma cancela as duas. Na lista **Suas ordens**, o par é uma entrada só, com o selo **OCO** (ou **Compra**, no par de recompra) e o botão **Cancelar par**.
- Num pregão que toca o alvo e a proteção, a proteção vence. A vela passa pelos dois preços e não há como saber qual veio primeiro, então o jogo escolhe o caso prudente.
- Se o alvo executa só em parte (digamos 40 de 100), a proteção passa a cobrir as 60 que sobraram. Se a proteção dispara a mercado e vende só parte, o alvo encolhe na mesma quantidade e segue no livro como ordem limitada comum.
- Uma proteção stop limitada vira, ao disparar, uma ordem limitada no preço informado; o alvo é cancelado e as ações reservadas passam a ser dela.
- Nos ganhos de uma posição vendida, o resultado se mede sobre o preço médio da venda: recomprar no alvo, abaixo dele, é lucro.

## Venda a descoberto e compra com margem

Na boleta de **ações, FIIs, ETFs e BDRs**, a conta pessoal e a da [gestora](../como-usar/gestoras.md#alavancar-pela-gestora) podem operar com dinheiro ou ações emprestados. Cripto, estratégias, bots e o Fundo Soberano não usam essa opção. Na gestora, o [tipo de risco](../como-funciona/gestoras.md#operações-alavancadas) limita quanto dinheiro dela fica preso nessas operações.

A **venda a descoberto** é vender ações que você não tem, esperando recomprá-las mais baratas. Com **Vender** e quantidade acima do que você possui, a boleta troca o botão para **Vender a descoberto**. A posição passa a ser **negativa** (ex.: -100 PETR4), e o ganho é a diferença entre o preço da venda e o da recompra.

A **compra com margem** é comprar com dinheiro emprestado. Ligue **Comprar com margem** na compra: metade do valor é seu e o resto é emprestado, com juro da Selic do dia mais um acréscimo definido no [lobby](./regras-da-partida.md#alavancagem). O botão vira **Comprar com margem**, e o resumo mostra o caixa agora e depois, o empréstimo, os juros de um mês e o preço da chamada de margem.

As duas só vão com a confirmação explícita da boleta, que mostra a garantia, o custo por mês e o preço da chamada de margem antes de você enviar.

### Sua parte na operação

A **Sua parte** mede quanto do valor da posição é seu, e não do mercado. É a conta que decide se a operação sobrevive:

```
Sua parte = (garantia + valor comprado − empréstimo − valor vendido) ÷ valor da posição
```

Ela abre em 50%. Quando o preço anda contra você, a parte cai; quando anda a favor, sobe. Abaixo de 30% há chamada de margem.

Venda a descoberto de 100 ações a R$ 50:

```
Venda: R$ 5.000
Garantia: R$ 5.000 da venda + R$ 2.500 do seu caixa (50% de complemento) = R$ 7.500
Sua parte ao abrir: (7.500 − 5.000) ÷ 5.000 = 50%
Se a ação sobe a R$ 57,69: (7.500 − 5.769) ÷ 5.769 = 30%  → chamada de margem
Se a ação cai a R$ 40:    (7.500 − 4.000) ÷ 4.000 = 87,5% → você ganha R$ 1.000
```

Compra com margem de 100 ações a R$ 50:

```
Compra: R$ 5.000 = R$ 2.500 do seu caixa + R$ 2.500 emprestados
Sua parte ao abrir: (5.000 − 2.500) ÷ 5.000 = 50%
Se a ação cai a R$ 35,71: (3.571 − 2.500) ÷ 3.571 = 30%  → chamada de margem
```

### Garantia

Na venda a descoberto, a garantia é 100% do valor da venda mais um complemento de 50%. Na compra com margem, é a sua metade da compra. A parte que é sua sai primeiro do caixa livre e depois da renda fixa de liquidez diária, que fica **bloqueada**: continua rendendo, e o resgate alcança só o que passa do bloqueio. Ao fechar parte da posição, a garantia volta na mesma proporção.

Uma ordem limitada ou stop de venda a descoberto já reserva o complemento de 50% enquanto espera.

### Chamada de margem

Quando a sua parte fecha o pregão abaixo de 30%, você recebe um aviso e uma pendência. Até a abertura do pregão seguinte você pode reduzir ou fechar a operação por conta própria. Na abertura, a parte é medida de novo com o preço de abertura. Se continua abaixo de 30%, o simulador fecha a operação inteira a esse preço: recompra a venda a descoberto toda ou vende toda a posição comprada com margem. Uma abertura pior que o fechamento (a ação abre mais baixa na compra com margem, ou mais alta na venda a descoberto) aumenta o prejuízo.

O caixa livre e a renda fixa não são tocados para sustentar a operação. O que a venda não cobrir sai do caixa, que pode ficar negativo. O aviso do corte diz o preço da abertura e quanto a operação rendeu ou custou.

Se a ação abre de volta acima do gatilho, ou você reduziu a operação o bastante, a parte passa de 30%, nada fecha e a pendência some.

### Custos

Todos os custos correm por pregão (base de 252 dias úteis por ano), e nada se cobra no dia em que a operação abre e fecha.

| Operação | Custo | Exemplo |
| --- | --- | --- |
| Venda a descoberto | Aluguel de 3% ao ano sobre o valor vendido | R$ 10.000 vendidos: cerca de R$ 25 em 21 pregões |
| Compra com margem | Selic do dia + 4 pontos ao ano sobre o empréstimo | Selic a 10%: 14% ao ano, ou R$ 117 em 21 pregões sobre R$ 10.000 |

Os 3% e os 4 pontos são os valores padrão; o host os muda no lobby. Os juros saem do caixa livre; se ele não bastar, da garantia e, por fim, somam ao empréstimo.

### Dividendos e desdobramentos

- Quem está vendido paga o dividendo, no caixa, por ação vendida. O valor não passa a quem emprestou as ações: quem empresta segue recebendo o dividendo normal das que tem e ganha, por cima, só o aluguel.
- Na compra com margem, o dividendo cai normalmente no caixa.
- Num desdobramento de 1 para 2 (100 para 200), a posição vendida dobra a quantidade e o preço médio de venda cai à metade.

### Imposto de renda

Venda e recompra no mesmo dia são day trade, com 20% sobre o lucro. Recompra em outro dia entra no mês da recompra e paga 15%. Mais em [Impostos](./impostos.md#renda-variável).

### Comprar o que está vendido

Uma compra do ativo que você tem vendido recompra primeiro; o que passar da posição vendida abre uma compra normal. Numa venda de uma posição comprada com margem, o dinheiro paga o empréstimo antes de cair no caixa.

Para ganhar um aluguel emprestando as suas ações a quem vende a descoberto, veja [Carteira](../como-usar/carteira.md#emprestar-minhas-ações).
