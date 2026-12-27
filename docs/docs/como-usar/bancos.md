---
description: Fundar um banco, captar com CDB, LCI e LCA, emprestar ao público, acompanhar a Basileia, retirar lucro e aplicar no banco de um amigo.
---

# Bancos

Um **banco** pega dinheiro pagando um juro e empresta cobrando um juro maior. A diferença entre os dois é o **spread**. Ex.: o banco paga 12% ao ano a quem aplica nele e cobra 17% de quem toma emprestado, um spread de 5 pontos, ou R$ 5 por ano a cada R$ 100. Desse spread ainda saem o custo de operar, o **calote** (o que emprestou e não volta) e o imposto.

Os bancos existem na partida com a expansão **Banco**, ligada pelo host no [lobby](./lobby.md). As contas dia a dia, as tabelas e as normas estão em [Bancos, por dentro](../como-funciona/bancos.md).

O menu **Bancos** lista os bancos da sala, com o dono, a Basileia, o crédito dado e o que cada um paga. O seu vem primeiro, e a página dele tem quatro abas: **Visão geral**, **Crédito**, **Captação** e **Resultado**. Só o dono entra nela e mexe no banco.

## Fundar um banco

Cada jogador tem um banco por vez. Para fundar, escolha:

- o **nome**, de 3 a 40 letras;
- o **ticker** da ação, com quatro letras e o 3 (ex.: AURA3);
- o **capital**, que sai do seu caixa pessoal. O mínimo é metade do caixa inicial da sala, e nunca menos de R$ 100. Ex.: numa sala que começa com R$ 10.000, o mínimo é R$ 5.000.

O capital vira **ações do seu banco**, a R$ 100 cada. Ex.: com R$ 10.000 você fica com 100 ações. O troco que não completa uma ação fica no banco, a seu favor.

A ação não é negociada na bolsa. Ela fica na sua carteira e vale o **patrimônio por ação**: tudo o que o banco tem, menos o que deve, dividido pelas ações. Assim o banco conta no seu patrimônio e no ranking.

Quem perde o banco numa [quebra](#quebra) só funda outro depois de 6 meses. Bots não fundam banco, e quem foi eliminado da partida também não.

## Aportar

O dono pode pôr mais dinheiro do próprio bolso no banco a qualquer momento, pelo botão da aba **Visão geral**. O aporte vira ações inteiras, ao patrimônio por ação do dia. Ex.: com a ação a R$ 100,64, um aporte de R$ 2.000 compra 19 ações, e o troco de R$ 87,92 fica no banco.

## Captar

Captar é vender título: o banco recebe o dinheiro agora e devolve depois, com juros. São quatro títulos:

| Título | Quando o dinheiro volta a quem aplicou | Taxa máxima | Imposto de quem aplica |
| --- | --- | --- | --- |
| CDB de liquidez diária | A qualquer dia | 130% do CDI | IR, como em todo CDB |
| CDB de 24 meses | No vencimento | 130% do CDI | IR, como em todo CDB |
| LCI, de 12 meses | No vencimento | 110% do CDI | Isento |
| LCA, de 12 meses | No vencimento | 110% do CDI | Isento |

A taxa é dada em **% do CDI**. O CDI é a taxa de referência das aplicações e anda junto com a SELIC. Ex.: com o CDI a 11,9% ao ano, um título a 100% do CDI paga R$ 119 por ano a cada R$ 1.000, e um a 110% paga cerca de R$ 132.

Na aba **Captação**, cada título tem um cartão: ligar ou desligar, a taxa e o **volume por mês**. Um banco novo começa com os quatro desligados.

- **Quem paga mais atrai mais dinheiro.** A tela mostra quanto o público quer ter no título à taxa que você está escolhendo.
- **O dinheiro chega aos poucos.** A cada mês o público aplica cerca de um quarto do que ainda falta para chegar onde quer.
- **O volume é o limite do mês**, dividido entre o público e os jogadores da sala. O que não vender não passa para o mês seguinte.
- **LCI e LCA precisam de lastro.** O banco só emite LCI até o que emprestou em crédito imobiliário, e LCA até o que emprestou em crédito rural. Por isso um banco novo começa captando por CDB.
- **A liquidez diária sai quando quer.** Se você baixar a taxa, o público vai sacando. O dinheiro dos títulos com prazo só sai no vencimento.

Uma mudança vale a partir do próximo pregão, com uma emissão nova.

## Emprestar

O banco empresta ao público sozinho, a cada pregão. Você não escolhe clientes: escolhe **como dividir o crédito**.

- **Por linha:** pessoal, imobiliário e rural.
- **Por nota:** AAA, AA, A, BBB, BB, B e CCC. A nota mede o bom pagador: AAA é o melhor, CCC o pior.

Cada divisão precisa somar 100%. Quanto pior a nota, maior o juro e maior o **calote esperado**: a parte do que você emprestou que costuma não voltar em um ano. Com a SELIC a 12% ao ano, numa economia normal, o crédito pessoal fica assim:

| Nota | Juro cobrado ao ano | Calote esperado ao ano |
| --- | --- | --- |
| AAA | 15% | 0,3% (R$ 0,30 a cada R$ 100) |
| BBB | 18,5% | 2,5% (R$ 2,50 a cada R$ 100) |
| CCC | 25% | 14% (R$ 14 a cada R$ 100) |

O juro menos o calote decide. Numa recessão o calote sobe muito mais nas notas ruins, e o que dava lucro passa a dar prejuízo.

Na aba **Crédito** você também escolhe a **Basileia mirada** (explicada abaixo) e o **caixa guardado**, uma parte do CDB de liquidez diária que não é emprestada, para pagar quem sacar.

O crédito novo de cada pregão para no primeiro de três limites, e a **Visão geral** diz qual é o de hoje, em **O que segura o crédito hoje**:

| Segura o crédito | O que fazer |
| --- | --- |
| A Basileia | Aportar ou retirar menos lucro |
| O caixa | Captar mais |
| A procura | Mudar a divisão entre notas ou linhas |

A procura tem limite porque o público da sala é um só, e os bancos o disputam.

## Acompanhar a Basileia

A **Basileia** responde: de cada R$ 100 emprestados, já pesados pelo risco, quanto é dinheiro do próprio banco? A conta é o patrimônio dividido pelo crédito pesado.

O peso depende da linha. Cada R$ 100 de crédito imobiliário contam como R$ 30, porque o imóvel garante a dívida. No pessoal e no rural, contam como R$ 75. O caixa não pesa nada.

Ex.: um banco com patrimônio de R$ 10.000 e crédito pesado de R$ 45.600 tem Basileia de 10.000 ÷ 45.600 = 21,9%.

- **15% ou mais:** folgado. Um mês ruim não aperta.
- **Entre 10,5% e 15%:** apertado. Um calote maior pode derrubar o índice abaixo do mínimo.
- **Abaixo de 10,5%:** o banco para de emprestar, de pagar lucro ao dono e de receber dinheiro novo do público.

Para voltar acima do mínimo, aporte ou espere os lucros. O banco novo mira 15%, e o mínimo que você pode mirar é 10,5%. Mirar mais baixo empresta mais, com menos folga.

## Um exemplo do começo ao fim

Uma sala de 4 jogadores começa com R$ 10.000 cada. A SELIC está em 12% ao ano, o CDI em 11,9% e a economia anda normal.

**1. Capital.** Você funda o Banco Aurora (AURA3) com R$ 10.000 e fica com 100 ações.

**2. Captação.** Depois de alguns meses vendendo títulos, o banco tem:

| Título | Taxa | Aplicado nele |
| --- | --- | --- |
| CDB de liquidez diária | 100% do CDI | R$ 25.000 |
| CDB de 24 meses | 108% do CDI | R$ 35.000 |
| LCI | 95% do CDI | R$ 20.000 |

São R$ 80.000 de dinheiro dos outros.

**3. Crédito.** O banco tem R$ 80.000 emprestados: 40% no pessoal (R$ 32.000), 40% no imobiliário (R$ 32.000) e 20% no rural (R$ 16.000). A LCI de R$ 20.000 cabe no lastro de R$ 32.000 do imobiliário. A divisão por nota é a de um banco novo: 10% em AAA, 15% em AA, 25% em A, 30% em BBB e 20% em BB.

**4. O balanço.** Sobram R$ 10.000 no caixa. O patrimônio é o que o banco tem menos o que deve:

R$ 10.000 (caixa) + R$ 80.000 (crédito) − R$ 80.000 (depósitos) = **R$ 10.000**

**5. Basileia.** O crédito pesado é 32.000 × 0,75 + 32.000 × 0,30 + 16.000 × 0,75 = R$ 45.600. A Basileia é 10.000 ÷ 45.600 = **21,9%**.

**6. O lucro de um mês**, com o banco repondo o crédito que vence:

| | Valor no mês |
| --- | --- |
| Juros recebidos do crédito | + R$ 1.021,22 |
| Rendimento do caixa, pela SELIC | + R$ 94,46 |
| Juros pagos a quem aplicou | − R$ 770,12 |
| Custo de operar (1,5% ao ano sobre o crédito) | − R$ 99,26 |
| Perdas com calote | − R$ 53,60 |
| **Lucro antes do imposto** | **R$ 192,70** |
| Imposto de 45% | − R$ 86,72 |
| **Lucro do mês** | **R$ 105,98** |

**7. A retirada.** Um banco novo retira 40% do lucro: R$ 42,39 caem na sua conta como dividendo, sem imposto. Os outros R$ 63,59 ficam no banco.

**8. No fim do mês**, o patrimônio vai a R$ 10.063,59, a ação a R$ 100,64 e a Basileia a 22,1%.

O lucro de R$ 105,98 sobre R$ 10.000 dá 1,06% no mês, ou perto de 12,7% em um ano. A Basileia de 21,9% mostra folga para emprestar mais. O lucro cresce quando o banco capta barato e empresta bem, e cada ponto a mais pago na captação come o spread.

## Resultado e retirada do lucro

A aba **Resultado** mostra o mês até agora, linha por linha, e a tabela dos meses fechados.

O **ROE** é quanto o banco lucra para cada R$ 100 do dono. A tela soma o lucro, já sem imposto, dos últimos meses fechados (até 12), divide pelo patrimônio médio deles e diz quantos meses entraram na conta. Ex.: R$ 1.700 de lucro em 12 meses sobre um patrimônio médio de R$ 10.000 dá 17%. Um número de 3 meses não se compara com um de 12. Um bom ano fica perto de 17%, o de um banco grande; abaixo do CDI, o dinheiro renderia mais parado numa aplicação.

Você também escolhe **quanto do lucro retirar**, de 0% a 100%. A retirada sai na virada do mês, como dividendo. O banco paga menos, ou nada, quando falta caixa acima do guardado ou quando pagar levaria a Basileia abaixo de 10,5%. Mês de prejuízo não paga. O que fica no banco vira patrimônio, e patrimônio deixa emprestar mais.

## Comprar título do banco de um amigo

Os títulos à venda dos bancos da sala aparecem na tela de [Renda fixa](./renda-fixa.md), com o banco emissor, a Basileia dele e quanto resta. O dinheiro da compra entra no banco, e é o banco que paga o resgate e o vencimento.

- O imposto é o de todo CDB, LCI e LCA (veja [Impostos](../referencia/impostos.md#renda-fixa)).
- A taxa da compra vale até o fim, mesmo que o dono mude a dele.
- A emissão acaba. Quando o que resta não cobre o seu valor, a tela diz quanto ainda cabe.
- Na LCI e na LCA, a venda também para no lastro do banco.
- O dono pode aplicar no próprio banco com a conta pessoal. A gestora não aplica no banco de quem a gere.
- As estratégias automáticas e os bots não compram título de banco.

Ex.: a Ana aplica R$ 1.000 no CDB de 24 meses do Banco Aurora, a 108% do CDI. Com o CDI parado em 11,9%, o título vale R$ 1.274,89 no vencimento. O IR de 15% sobre os R$ 274,89 de rendimento é R$ 41,23, e ela recebe R$ 1.233,65.

Se o banco quebrar, o título que você já comprou continua na sua carteira, rendendo e sendo pago.

## Quebra

O banco quebra quando o que ele deve passa do que ele tem, ou seja, quando o patrimônio fica negativo. O calote numa recessão é o caminho mais comum.

Na quebra, a ação passa a valer R$ 0,00 e o banco fecha. O dono perde o que pôs no banco e nada além disso, e a perda entra no imposto de renda dele como uma venda a zero. Uma manchete avisa a sala. O dono só funda outro banco depois de 6 meses.

## Dono que vira presidente

Quem vira [presidente](./governo.md) e tem banco deixa o banco no automático até o fim do mandato. O banco segue com o último plano: capta, empresta, cobra e paga a parte do lucro como estava. As três alavancas (captação, crédito e retirada do lucro) e o aporte ficam travados. As decisões voltam no dia seguinte ao fim do mandato, ou no impeachment. Quem tem título do banco não sente diferença.
