---
description: Como proteger ações, apostar na alta ou na queda, receber prêmio na hora e negociar os minicontratos da bolsa e do dólar.
---

# Opções e futuros

**Opções** e **contratos futuros** são acordos sobre um preço no futuro. Com eles dá para proteger o que você tem, apostar na queda ou na alta com menos dinheiro e receber um valor na hora por assumir um compromisso. As contas por trás de cada um estão em [Opções e futuros, por dentro](../como-funciona/opcoes-e-futuros.md).

A regra vem desligada. Quem cria a sala liga o interruptor **Opções e futuros** em **Editar regras**, na seção [Alavancagem](../referencia/regras-da-partida.md#alavancagem). Ligada, aparecem a aba **Opções** na página de cada ação e ETF, a página **Futuros** no menu **Mercado** e a aba **Opções e futuros** na Carteira.

## Opções

Uma opção é o direito de comprar ou vender uma ação por um **preço combinado** até um dia certo, o **vencimento**. Quem compra a opção paga o **prêmio** e escolhe se usa o direito. Quem vende recebe o prêmio e cumpre o combinado se o comprador quiser.

- A **call** é o direito de comprar. Ela ganha valor quando a ação sobe.
- A **put** é o direito de vender. Ela ganha valor quando a ação cai.

Na aba **Opções** de uma ação, escolha o que você quer fazer.

| Escolha | O que a boleta monta | Quando serve |
| --- | --- | --- |
| **Proteger as ações** | Compra de put | Você tem a ação e quer limitar a perda numa queda |
| **Ganhar com a alta** | Compra de call | Você espera alta e quer arriscar só o prêmio |
| **Ganhar com a queda** | Compra de put | Você espera queda e quer arriscar só o prêmio |
| **Receber agora** | Venda de call ou de put | Você aceita um compromisso em troca do prêmio |

Depois escolha **Até quando** (um dos três próximos vencimentos), o **Preço combinado** e a **Quantidade**, em lotes de 100 opções. A ordem é sempre a mercado.

A boleta mostra, antes de você confirmar, quanto você paga ou recebe agora, o preço por ação, a perda máxima, o preço com que você empata, a chance de a opção ser usada e o caixa depois. O card **Como termina** desenha o ganho e a perda no vencimento para cada preço da ação.

Exemplo: a ação está a R$ 30,00 e você compra 100 puts com preço combinado de R$ 28,50, a R$ 0,60 cada. Você paga R$ 60,00. Se a ação terminar a R$ 25,00, cada opção vale R$ 3,50 (28,50 − 25,00) e você recebe R$ 350,00. Se terminar acima de R$ 28,50, a opção vence sem valor e os R$ 60,00 são o custo da proteção.

### Receber agora

Ao vender, o prêmio entra no caixa na hora e o compromisso fica até o vencimento.

- **Vender call com as ações em carteira.** Se você tem ações livres suficientes, elas ficam presas e não saem até a opção ser encerrada ou vencer. Se a ação passar do preço combinado, você paga a diferença, e o ganho das ações fica limitado ali.
- **Vender put, ou call sem as ações.** Uma parte do caixa fica presa como **garantia**, e ela é refeita a cada pregão. A perda pode passar muito do prêmio recebido, e numa call sem as ações ela não tem limite. A boleta pede uma confirmação antes dessa venda.

### Acompanhar e encerrar

O card **Suas opções** mostra cada posição com o resultado e o botão **Fechar posição**, que negocia ao preço do momento. Uma ordem no sentido contrário faz o mesmo, e o que passar da posição abre uma nova.

No vencimento o jogo acerta a diferença em dinheiro. A opção que vale alguma coisa paga ao comprador a diferença entre o preço da ação e o preço combinado, e quem vendeu paga esse valor. As ações continuam na carteira.

## Futuros

A página **Futuros** tem dois minicontratos.

- **Bolsa** (código WIN): cada ponto do Ibovespa vale R$ 0,20. Com o índice em 120.000 pontos, um contrato movimenta R$ 24.000, e 1% de variação vale R$ 240.
- **Dólar** (código WDO): cada contrato é de US$ 10 mil. Com o dólar a R$ 5,30, ele movimenta R$ 53.000, e 1% de variação vale R$ 530.

Quem **compra** ganha quando o preço sobe, e quem **vende** ganha quando ele cai. Para abrir, você só separa a garantia, de 15% do valor movimentado. Na bolsa do exemplo, são R$ 3.600 para movimentar R$ 24.000.

O ganho e a perda não esperam o vencimento. A cada pregão vem o **acerto**: o que o preço andou a seu favor entra no caixa, e o que andou contra sai. O card **Acerto de cada dia** mostra os últimos pregões. A garantia volta quando você fecha o contrato ou quando ele vence.

## Chamada de garantia

Quando a garantia precisa subir e o caixa e a renda fixa não cobrem, o jogo avisa com uma **chamada de garantia**: uma faixa no topo com o valor e o prazo, o pregão seguinte. Se o dinheiro aparecer no caixa até a abertura desse pregão, a garantia é completada. Senão, a posição é fechada inteira ao preço da abertura. Para se antecipar, venda algum ativo, resgate renda fixa ou feche a posição.

## Na Carteira

A aba **Opções e futuros** lista as posições abertas, com o valor, a garantia e o resultado, e as que já foram encerradas. No patrimônio, a opção comprada soma, a vendida subtrai, o contrato futuro soma o que ainda falta acertar e a garantia continua sendo sua.

O lucro com opções e futuros paga imposto sem a isenção de R$ 20.000 das ações. Veja [Impostos](../referencia/impostos.md#opções-e-contratos-futuros).

## Pela gestora

Com a gestora escolhida no seletor de caixa da barra de cima, as mesmas telas operam o dinheiro dela. Só a gestora do tipo **Multimercado** abre posição; nas outras a boleta explica por que não pode. As posições entram na carteira que o cotista vê, e o que a gestora prende nelas conta no limite do [tipo de risco](./gestoras.md#alavancar-pela-gestora).
