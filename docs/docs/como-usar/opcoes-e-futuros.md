---
description: Como proteger ações, apostar na alta ou na queda, vender uma promessa e negociar os minicontratos da bolsa e do dólar.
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
| **Vender uma promessa** | Venda de call ou de put | Você recebe o prêmio na hora e paga a conta se o preço passar do combinado |

Não é preciso ter a ação para apostar na alta ou na queda, e não há empréstimo: quem compra paga só o preço da opção.

Depois escolha **Até quando** (um dos três próximos vencimentos), o **Preço combinado** e a **Quantidade**, em lotes de 100 opções. A ordem é sempre a mercado.

O preço combinado fica na tela até você trocar. Se a ação andar, ele continua na lista, com a distância para o preço de hoje, e segue à venda até o vencimento. O prêmio é recalculado a cada pregão. Quando o prazo escolhido vence, a tela passa para o seguinte e mantém o preço.

A boleta mostra, antes de você confirmar:

- quanto você paga ou recebe agora e o preço por ação;
- a perda máxima. Se você já tem opções da mesma série, uma linha à parte mostra a perda máxima de todas juntas;
- o preço a partir do qual o resultado vira: na compra, **Só dá lucro acima de** (ou **abaixo de**); na venda, **Dá prejuízo acima de** (ou **abaixo de**), com a conta escrita embaixo;
- uma chance, medida pela oscilação da ação nos últimos 3 meses (30% quer dizer 30 de cada 100 vezes). Na compra para ganhar é a **chance de dar lucro**; na venda sem as ações, a **chance de dar prejuízo**; quando as ações entram na conta, a de a ação terminar além do preço combinado;
- a garantia que fica presa, quando há, e o caixa depois.

### O resultado no vencimento

O card **Quanto você ganha ou perde em** (seguido da data do vencimento) diz em uma frase o que precisa acontecer, desenha o resultado para cada preço da ação e faz a conta numa tabela.

Exemplo: a ação está a R$ 30,00 e você compra 100 puts com preço combinado de R$ 28,50, a R$ 0,60 cada. Você paga R$ 60,00, e a frase do card é: só dá lucro se a ação cair abaixo de R$ 27,90; acima de R$ 28,50 você perde os R$ 60 que pagou, e nada além disso.

| Se a ação terminar em | A opção paga | Você pagou | Resultado |
| --- | ---: | ---: | ---: |
| cai 15% · R$ 25,50 | +R$ 300,00 | −R$ 60,00 | +R$ 240,00 |
| no empate · R$ 27,90 | +R$ 60,00 | −R$ 60,00 | R$ 0,00 |
| no combinado · R$ 28,50 | R$ 0,00 | −R$ 60,00 | −R$ 60,00 |
| no preço de hoje · R$ 30,00 | R$ 0,00 | −R$ 60,00 | −R$ 60,00 |
| sobe 15% · R$ 34,50 | R$ 0,00 | −R$ 60,00 | −R$ 60,00 |

A primeira e a última linha são uma queda e uma alta do mesmo tamanho, de pelo menos 10% e sempre além do preço combinado e do empate.

No gráfico, o eixo deitado é o preço da ação no dia do vencimento, mais barata à esquerda e mais cara à direita, e o eixo em pé é quanto você ganha ou perde, em reais. Acima da linha do R$ 0 é lucro, em verde; abaixo, prejuízo, em vermelho. As marcas no alto são o preço de hoje e o do empate. O ponto azul é um final: mova o mouse pelo gráfico, ou por uma linha da tabela, e a frase acima dele diz quanto você ganha ou perde se a ação terminar naquele preço.

Na proteção e na venda de call coberta, as ações entram na conta: a tabela ganha a coluna **As ações**, com o que elas ganham ou perdem desde hoje, e o gráfico traça em tracejado o resultado só delas.

### Proteger as ações

As puts que você já tem contam como proteção. A escolha **Proteger as ações** sugere a quantidade de ações ainda sem proteção e fica indisponível quando todas já estão protegidas.

Com mais de uma put da mesma ação, cada ação é contada uma vez só: primeiro na put que vence antes e, no mesmo vencimento, na de menor preço combinado.

### Vender uma promessa

Ao vender, o prêmio entra no caixa na hora e o compromisso fica até o vencimento. Em **O que você promete**, escolha **Que não vai subir (call)** ou **Que não vai cair (put)**.

- **Vender call com as ações em carteira.** Se você tem ações livres suficientes, elas ficam presas e não saem até a opção ser encerrada ou vencer. Se a ação passar do preço combinado, você paga a diferença, e o ganho das ações fica limitado ali.
- **Vender put, ou call sem as ações.** Uma parte do caixa fica presa como **garantia**, e ela é refeita a cada pregão. A perda pode passar muito do prêmio recebido, e numa call sem as ações ela não tem limite. A boleta pede uma confirmação antes dessa venda.

### Acompanhar e encerrar

Enquanto há posição na ação, o card **Suas opções de** (seguido do código dela) fica no alto da aba. Cada posição mostra o resultado em reais e em percentual, quanto vale hoje e quanto custou (na vendida, quanto custa fechar hoje e quanto você recebeu), o que acontece no vencimento, a partir de que preço dá lucro ou prejuízo, quantos pregões faltam e o botão **Fechar posição**, que negocia ao preço do momento. Uma ordem no sentido contrário faz o mesmo, e o que passar da posição abre uma nova.

As posições que já saíram ficam em **Encerradas**, no fim da aba, com a conta de cada uma.

No vencimento o jogo acerta a diferença em dinheiro. A opção que vale alguma coisa paga ao comprador a diferença entre o preço da ação e o preço combinado, e quem vendeu paga esse valor. As ações continuam na carteira.

### O código da opção

Cada opção tem um código, como na bolsa, formado por três partes: a raiz da ação (o código dela sem o número), a letra do mês do vencimento e o preço combinado vezes 10, sem a vírgula. As letras de **A** a **L** são calls de janeiro a dezembro, e as de **M** a **X** são puts de janeiro a dezembro.

Exemplo: **PETRB70** é uma opção de PETR4 (**PETR**), call de fevereiro (**B**), com preço combinado de R$ 7,00 (**70**). A put de fevereiro com o mesmo preço é a **PETRN70**.

## Futuros

A página **Futuros** tem dois minicontratos.

- **Bolsa** (código WIN): cada ponto do Ibovespa vale R$ 0,20. Com o índice em 120.000 pontos, um contrato movimenta R$ 24.000, e 1% de variação vale R$ 240.
- **Dólar** (código WDO): cada contrato é de US$ 10 mil. Com o dólar a R$ 5,30, ele movimenta R$ 53.000, e 1% de variação vale R$ 530.

Quem **compra** ganha quando o preço sobe, e quem **vende** ganha quando ele cai. Para abrir, você só separa a garantia, de 15% do valor movimentado. Na bolsa do exemplo, são R$ 3.600 para movimentar R$ 24.000.

O ganho e a perda não esperam o vencimento. A cada pregão vem o **acerto**: o que o preço andou a seu favor entra no caixa, e o que andou contra sai. O card **Acerto de cada dia** mostra os últimos pregões. A garantia volta quando você fecha o contrato ou quando ele vence. Os contratos já encerrados ficam em **Encerradas**, na mesma página.

### Quanto o caixa aguenta

Antes de confirmar, a boleta diz quanto o preço pode andar contra você: **O caixa aguenta uma queda de** (na compra) ou **uma alta de** (na venda). A conta junta o caixa depois da ordem, a renda fixa que já pode ser resgatada e a garantia do contrato, e desconta o acerto e a garantia refeita com o preço novo.

Exemplo: você compra um contrato de bolsa de R$ 24.000 e sobram R$ 1.020 no caixa. Uma queda de 5% tira R$ 1.200 no acerto, e a garantia pedida diminui R$ 180. Os R$ 1.020 pagam a diferença, então a boleta diz que o caixa aguenta uma queda de 5%.

A conta olha só o contrato da boleta: o acerto das outras posições sai do mesmo caixa. Abaixo de 5% a linha fica em destaque, e acima de 50% a boleta diz "mais de 50%". Passar do limite abre a chamada de garantia.

## Chamada de garantia

Quando a garantia precisa subir e o caixa e a renda fixa não cobrem, o jogo avisa com uma **chamada de garantia**: uma faixa no topo com o valor e o prazo, o pregão seguinte. Se o dinheiro aparecer no caixa até a abertura desse pregão, a garantia é completada. Senão, a posição é fechada inteira ao preço da abertura. Para se antecipar, venda algum ativo, resgate renda fixa ou feche a posição. Na conta da posição encerrada assim, o jogo diz que fechou porque o caixa não cobria a garantia.

## Na Carteira

A aba [**Opções e futuros**](./carteira.md#opções-e-futuros) lista as posições abertas, com o valor, o que prendem e o resultado, e as que já foram encerradas. No patrimônio, a opção comprada soma, a vendida subtrai, o contrato futuro soma o que ainda falta acertar e a garantia continua sendo sua.

O lucro com opções e futuros paga imposto sem a isenção de R$ 20.000 das ações. Veja [Impostos](../referencia/impostos.md#opções-e-contratos-futuros).

## Pela gestora

Com a gestora escolhida no seletor de caixa da barra de cima, as mesmas telas operam o dinheiro dela. Só a gestora do tipo **Multimercado** abre posição; nas outras a boleta explica por que não pode. As posições entram na carteira que o cotista vê, e o que a gestora prende nelas conta no limite do [tipo de risco](./gestoras.md#alavancar-pela-gestora).
