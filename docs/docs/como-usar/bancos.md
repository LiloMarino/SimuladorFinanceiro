---
description: Fundar um banco, captar com CDB, LCI e LCA, emprestar ao público e a quem joga, acompanhar a Basileia, retirar lucro, abrir o capital na bolsa, trocar o dono em assembleia e aplicar no banco de um amigo.
---

# Bancos

Um **banco** pega dinheiro pagando um juro e empresta cobrando um juro maior. A diferença entre os dois é o **spread**. Ex.: o banco paga 12% ao ano a quem aplica nele e cobra 17% de quem toma emprestado, um spread de 5 pontos, ou R$ 5 por ano a cada R$ 100. Desse spread ainda saem o custo de operar, o **calote** (o que emprestou e não volta) e o imposto.

Os bancos existem na partida com a expansão **Banco**, ligada pelo host no [lobby](./lobby.md). As contas dia a dia, as tabelas e as normas estão em [Bancos, por dentro](../como-funciona/bancos.md).

O menu **Bancos** lista os bancos da sala, com o dono, a Basileia, o crédito dado e o que cada um paga. Os que [quebraram](#quebra) aparecem embaixo até pagar quem aplicou neles. O seu vem primeiro, e a página dele tem cinco abas: **Visão geral**, **Crédito**, **Captação**, **Resultado** e **Ações**. Só o dono mexe no banco. Os outros jogadores abrem a página e veem a aba [**Ações**](#ações-na-bolsa).

## Ranking de crédito

Abaixo da lista, o **ranking de crédito** põe os bancos da sala ao lado de 14 **bancões**, os grandes bancos do Brasil, do maior crédito para o menor. Cada linha mostra a posição, o nome, o crédito dado em reais, no tamanho da sua sala, e a **fatia**: quanto do mercado da sala está com aquele banco. O seu banco aparece destacado, e o dos amigos leva o nome do dono.

Ex.: numa sala de 4 jogadores com R$ 10.000 cada, o mercado é de R$ 400.000. Um banco com R$ 20.000 emprestados tem 5% de fatia e fica em 6º. Para passar a Caixa, a maior, ele precisa emprestar cerca de R$ 73.100, pouco mais de 18% do mercado.

Os bancões dividem o que os bancos da sala não emprestaram. Eles não têm balanço, não quebram e não têm página. Empatados dividem a mesma posição. A conta está em [Bancos, por dentro](../como-funciona/bancos.md#o-ranking-de-crédito).

Três [conquistas](../referencia/catalogo-de-conquistas.md#banco) saem dos bancos: fundar um, chegar ao 1º lugar do ranking e atravessar uma recessão inteira com a Basileia em dia.

## Fundar um banco

Cada jogador tem um banco por vez. Para fundar, escolha:

- o **nome**, de 3 a 40 letras;
- o **ticker** da ação, com quatro letras e o 3 (ex.: AURA3);
- o **capital**, que sai do seu caixa pessoal. O mínimo é metade do caixa inicial da sala, e nunca menos de R$ 100. Ex.: numa sala que começa com R$ 10.000, o mínimo é R$ 5.000.

O capital vira **ações do seu banco**, a R$ 100 cada. Ex.: com R$ 10.000 você fica com 100 ações. O troco que não completa uma ação fica no banco, a seu favor.

Até o banco [abrir o capital](#ações-na-bolsa), a ação não é negociada. Ela fica na sua carteira e vale o **patrimônio por ação**: tudo o que o banco tem, menos o que deve, dividido pelas ações. Assim o banco conta no seu patrimônio e no ranking.

Quem perde o banco numa [quebra](#quebra) só funda outro depois de 6 meses; quem perde o comando numa [assembleia](#assembleia-trocar-o-dono) pode fundar outro na hora. Quem foi eliminado da partida não funda.

## Bancos de bot

No lobby, o host escolhe em **Bots fundam bancos** quantos bots da sala viram banqueiros, de nenhum (o padrão) a 3. No segundo mês, cada um abre o banco com o capital mínimo, e quem não tiver o dinheiro tenta no mês seguinte. Numa sala com menos bots que o número, fundam os que houver.

O banco de um bot é um banco como o seu: aparece na lista e no ranking, disputa o dinheiro e o crédito do público, vende título que você pode comprar e pode quebrar, com o FGC cobrindo até R$ 250 mil. A diferença é que ele não empresta a quem joga.

Cada bot banqueiro tem um estilo (equilibrado, cauteloso ou ousado), que muda a folga de capital que ele guarda e o risco do crédito que dá. Depois de um ano de lucro, o banco abre o capital e você pode comprar [ações](#ações-na-bolsa) dele. Com ações que bastem, e sem ter banco, você toma o comando numa [assembleia](#assembleia-trocar-o-dono). Como o bot decide está em [Bancos, por dentro](../como-funciona/bancos.md#bancos-de-bot).

Os bots que aplicam em renda fixa também compram título dos bancos da sala, inclusive do seu, quando ele paga mais depois do IR que as ofertas do mercado. Se o seu banco cair abaixo de 10,5% de Basileia, eles sacam o CDB de liquidez diária na hora.

## Aportar

O dono pode pôr mais dinheiro do próprio bolso no banco a qualquer momento, pelo botão da aba **Visão geral**. O aporte vira ações inteiras, ao patrimônio por ação do dia. Ex.: com a ação a R$ 100,64, um aporte de R$ 2.000 compra 19 ações, e o troco de R$ 87,92 fica no banco.

Com a ação na bolsa, cada ação nova sai pelo que ela **passa a valer depois do aporte**: o [preço de referência](#o-preço-da-ação) de hoje mais o prêmio sobre o dinheiro que entra, dividido pelas ações que já existem. Ex.: 1.000 ações, patrimônio de R$ 100 por ação e prêmio de 16%, ou seja, preço de referência de R$ 116. Num aporte de R$ 20.000, o prêmio sobre ele é R$ 3.200, ou R$ 3,20 por ação: cada ação nova sai a R$ 119,20, e o diálogo mostra esse preço enquanto você digita. Assim aportar e vender em seguida não dá lucro, e os outros acionistas não têm a parte deles diluída. Com prêmio zero ou negativo, o preço é o patrimônio por ação.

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
- **Os vencimentos ficam guardados.** O banco não empresta nem paga como lucro o caixa dos títulos de jogadores que vencem nos próximos 30 dias, e a aba **Captação** mostra quanto é. Ex.: um amigo tem R$ 20.000 num título que vence em 3 semanas; esses R$ 20.000 ficam em caixa até lá.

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

Na aba **Crédito** você também escolhe a **Basileia mirada** (explicada abaixo) e o **caixa guardado**, uma parte do CDB de liquidez diária que não é emprestada, para pagar quem sacar. O imposto do mês e os títulos do público que vencem na virada também ficam guardados, sozinhos.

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
- **Abaixo de 10,5%:** o banco para de emprestar, de pagar lucro ao dono e de receber dinheiro novo do público, e começa a [corrida para sacar](#corrida-para-sacar).
- **Abaixo de 8%:** a corrida fica mais forte, e o Banco Central dá 3 meses para o banco voltar.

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

Você também escolhe **quanto do lucro retirar**, de 0% a 100%. A retirada sai na virada do mês, como dividendo, para todos os acionistas na proporção das ações. O banco paga menos, ou nada, quando falta caixa acima do guardado para saques e do reservado a quem joga, ou quando pagar levaria a Basileia abaixo de 10,5%. Mês de prejuízo não paga. O que fica no banco vira patrimônio, e patrimônio deixa emprestar mais.

## Ações na bolsa

O dono **abre o capital** pela aba **Ações**: põe ações novas à venda, por 5 pregões, ao patrimônio por ação do dia. Só nascem as ações vendidas, e a oferta abre uma vez só. O dinheiro entra no caixa e no patrimônio do banco no mesmo dia, então a Basileia sobe na hora. Abrir o capital vale também com a Basileia abaixo de 10,5%: levantar capital é um dos remédios.

Depois a ação é negociada na [Renda variável](./renda-variavel.md) como a de qualquer empresa, com o imposto de ação, sem aluguel para venda a descoberto e fora das [estratégias automáticas](./estrategias.md).

Ex.: a Aurora tem 100 ações de R$ 100 e abre o capital com mais 100. O formador de mercado (quem sempre tem ordem de compra e de venda) compra 20 no dia da abertura, um décimo do total. Se a sala comprar as 100, o banco termina com 220 ações e R$ 12.000 a mais no caixa.

### O preço da ação

O **preço de referência** é o valor em torno do qual o formador de mercado compra e vende. Ele sai do patrimônio por ação e de um **prêmio**:

> preço de referência = patrimônio por ação x (1 + prêmio)
>
> prêmio = 2 x (ROE ao ano − SELIC do ano), entre −20% e +20%

O **ROE** é o lucro dividido pelo patrimônio, e a **SELIC** é o juro básico do país. O ROE usado é o dos últimos 12 meses fechados; com menos de 12, o dos que houver, convertido para um ano. Com menos de 3 meses fechados o prêmio é zero.

| Patrimônio por ação | ROE | SELIC | Prêmio | Preço de referência |
| --- | --- | --- | --- | --- |
| R$ 100 | 20% | 12% | +16% | R$ 116 |
| R$ 100 | 12% | 12% | 0% | R$ 100 |
| R$ 100 | 6% | 12% | −12% | R$ 88 |

A aba **Ações** mostra o ROE, a SELIC e a conta do prêmio com os números do dia. O preço da bolsa anda perto da referência, mas quem decide o valor de cada negócio são as ordens.

### Quem compra

Compram as ações os jogadores e o formador de mercado; os bots compram título de banco, mas não ação. O formador de mercado compra com o **dinheiro dos investidores**, de quem investe de fora da sala: R$ 2 para cada R$ 1 que a sala aportou. É o mesmo dinheiro que compra cotas de [gestora](./gestoras.md): o que um banco leva falta para as gestoras, e o contrário. Sem dinheiro livre, ele não compra cotas nem ações novas.

Na oferta de abertura, o formador subscreve a parte dele com esse dinheiro. Na sobra de uma emissão, o público de fora só compra quando o prêmio é maior que zero, ou seja, quando o banco rende acima da SELIC, e quanto maior o prêmio, mais ele pede. Ex.: com 100 ações de sobra e a SELIC em 8%, ele pede 37 com prêmio de 10% e 75 com prêmio de 20%, o máximo.

### Emitir e recomprar

- **Emissão:** ações novas ao patrimônio por ação do dia, até dobrar o número de ações. Por 10 pregões, só quem já tem ação compra, na proporção das que tem. Nos 5 pregões seguintes a sobra abre a todos.
- **Recompra:** o banco compra as próprias ações no livro, com o caixa dele, até o preço máximo que o dono escolher, e elas deixam de existir. O banco só gasta o que mantém a Basileia em 10,5% ou mais e deixa o caixa guardado para saques, para a virada do mês, para os títulos de jogadores que vencem em 30 dias e para o que você reservou a empréstimos. A recompra que deixa de caber é cancelada, e o que já foi comprado fica.

## Assembleia: trocar o dono

Com o capital aberto, quem tem **10% das ações** pode convocar uma assembleia para trocar o dono, indicando a si mesmo ou outro jogador. O indicado aceita pela lista de pendências em até 5 pregões, e a votação dura outros 5.

Cada ação vale um voto. O dono conta contra com as dele; o formador de mercado e os bots não votam. A troca acontece se as ações a favor passarem as contra no fechamento do último pregão. Empate, ou nenhum voto, mantém o dono. Entre duas assembleias do mesmo banco passam 3 meses.

Quem já tem um banco não pode ser indicado, porque é um banco por jogador. Bots e gestoras também não.

Quando o dono muda:

- o novo dono passa a decidir tudo: o crédito, a captação, a retirada, o aporte, a emissão e a recompra;
- o antigo continua com as ações e pode fundar outro banco sem esperar;
- o plano em vigor segue até o novo dono mudar;
- os empréstimos já feitos continuam;
- o [FGC](#o-fgc-cobre) passa a não cobrir os títulos de quem é dono no dia da quebra, e o antigo dono volta a ter cobertura;
- o banco conta para o ranking e as conquistas do novo dono a partir do dia da troca.

## Comprar título do banco de um amigo

Os títulos à venda dos bancos da sala aparecem na tela de [Renda fixa](./renda-fixa.md), com o banco emissor, a Basileia dele e quanto resta. O dinheiro da compra entra no banco, e é o banco que paga o resgate e o vencimento.

- O imposto é o de todo CDB, LCI e LCA (veja [Impostos](../referencia/impostos.md#renda-fixa)).
- A taxa da compra vale até o fim, mesmo que o dono mude a dele.
- A emissão acaba. Quando o que resta não cobre o seu valor, a tela diz quanto ainda cabe.
- Na LCI e na LCA, a venda também para no lastro do banco.
- O dono pode aplicar no próprio banco com a conta pessoal. A gestora não aplica no banco de quem a gere.
- As estratégias automáticas dos jogadores e das gestoras não compram título de banco. Os [bots da sala](#bancos-de-bot) compram, com limites.

Ex.: a Ana aplica R$ 1.000 no CDB de 24 meses do Banco Aurora, a 108% do CDI. Com o CDI parado em 11,9%, o título vale R$ 1.274,89 no vencimento. O IR de 15% sobre os R$ 274,89 de rendimento é R$ 41,23, e ela recebe R$ 1.233,65.

Você ainda pode comprar título de um banco abaixo de 10,5%: a boleta avisa do risco. Ela também diz até quanto o [FGC cobre](#o-fgc-cobre) e quanto do que você está aplicando passa disso.

## Corrida para sacar

Quando o banco fica com pouco dinheiro próprio, o público se assusta e saca o CDB de liquidez diária. A Basileia é medida no fechamento de cada pregão, e são dois degraus:

| Basileia | O público saca por medo, a cada pregão | Ex.: com R$ 25.000 no CDB de liquidez diária |
| --- | --- | --- |
| Abaixo de 10,5% | 1% do saldo | R$ 250 |
| Abaixo de 8% | 5% do saldo | R$ 1.250 |

Esse saque é a mais: o que o público já tiraria por achar a taxa baixa continua saindo, e os dois juntos param no saldo.

O primeiro fechamento abaixo de 8% abre um prazo de **3 meses**. Voltando a 8% ou mais, o prazo zera; se cair de novo, começa outro. Se o prazo vencer, o Banco Central liquida o banco.

A página do banco mostra no topo quanto sai por dia, quanto aportar para voltar a 10,5% e, abaixo de 8%, até que dia. Ex.: um banco com crédito pesado de R$ 45.600 precisa de R$ 4.788 de patrimônio para ficar em 10,5%. Com R$ 4.000, o aporte que falta é de R$ 788.

## Emprestar a quem joga

O banco também pode emprestar aos jogadores e às gestoras da sala. Começa desligado. Na aba **Crédito**, o cartão **Empréstimo aos jogadores** tem:

- **Emprestar a quem joga:** liga e desliga. Desligar vale para os pedidos novos; o que já foi emprestado segue até o fim.
- **Desconto sobre a taxa da nota:** quantos pontos ao ano você tira do juro que a pessoa pagaria no crédito comum, de 0 a 11.
- **Caixa reservado a quem joga:** a parte do patrimônio que fica em caixa só para esses pedidos, de 0% a 50%, de 5 em 5 pontos. Começa em 25%.

A tabela **O juro que cada nota paga hoje** mostra o efeito do desconto. O juro do seu banco para num mínimo, a **SELIC mais 2 pontos**, ou mais quando há renda fixa à venda pagando perto disso. Ex.: com a SELIC a 12% ao ano, quem tem nota A paga 17% no crédito comum. Com 2 pontos de desconto, paga 15% no seu banco, e com 5 pontos paga 14%, o mínimo.

O dinheiro sai do caixa do banco na hora, e as parcelas, a multa, a mora e a quitação voltam para ele. Os juros entram no resultado dia a dia.

O banco empresta até o menor destes limites:

- o limite de dívida de quem pede, que soma o que ele deve a qualquer credor;
- **25% do patrimônio do banco** por pessoa, somando o que ela e as gestoras que ela gere já devem ali. Ex.: com patrimônio de R$ 10.000, cada pessoa deve no máximo R$ 2.500;
- o caixa acima do guardado para saques, para a virada do mês e para os títulos de jogadores que vencem em 30 dias. É a reserva mais o que sobrar fora dela;
- o que cabe sem a Basileia ficar abaixo de 10,5%. Cada R$ 100 emprestados a um jogador contam como R$ 75, como no crédito pessoal.

**A reserva.** O crédito ao público sai do mesmo caixa, a cada pregão, e deixa a reserva de lado. Ex.: com patrimônio de R$ 10.000 e reserva de 25%, R$ 2.500 ficam no caixa. Depois que um amigo pega R$ 2.000, faltam R$ 500 para completar a reserva, porque o que os jogadores já devem conta dentro dela. O cartão mostra quanto **já está reservado** e quanto **falta reservar**.

Reservar tem custo: o dinheiro parado rende só a SELIC, no lugar do juro que o público pagaria, que é mais alto. Ex.: com a SELIC a 12% ao ano, R$ 2.500 reservados rendem perto de R$ 300 no ano. A retirada do lucro também não gasta a reserva. Saque, resgate e título vencido continuam saindo do caixa inteiro, reserva incluída.

Se o público já tomou o caixa quando você liga o empréstimo ou aumenta a reserva, ela se forma aos poucos, com as parcelas que voltam: o banco empresta menos ao público até completar, e nenhum crédito é vendido para isso. Com 0% de reserva, o público leva o que há de livre, e quem joga só acha dinheiro enquanto a procura do público não o absorve.

O banco não empresta ao próprio dono, à gestora que o dono gere ou co-gere, a quem é da equipe dele numa partida de equipes, nem a bots.

A tabela **Quem deve ao banco** mostra o nome, o saldo, o juro, a próxima parcela e o atraso de cada empréstimo.

**Se a pessoa não paga.** Parcela vencida há mais de 90 dias faz o saldo daquele empréstimo virar **perda** no resultado do banco, e o mesmo vale para o que falta de quem é eliminado. Para quem deve, a dívida continua igual, com multa e mora. O que for pago depois entra como resultado do banco.

## Quebra

O banco quebra por um de três motivos:

- **Faltou caixa.** Em qualquer pagamento a quem aplicou nele (saque do público, vencimento ou resgate de um título), o banco que não tem o valor inteiro quebra na hora. O mesmo vale para o imposto e o custo de operar. Se o pedido for um resgate seu, a tela explica que o banco quebrou e que o dinheiro entrou na fila do FGC.
- **O prazo venceu** sem a Basileia voltar a 8%.
- **O patrimônio ficou negativo**, ou seja, o que ele deve passou do que ele tem. É conferido no fechamento do pregão.

Na quebra, a ação passa a valer R$ 0,00, sai da bolsa e o banco fecha. Quem tem ação perde o que pagou por ela e nada além disso, sem FGC, e a perda entra no imposto de renda como uma venda a zero. Quem pegou dinheiro emprestado no banco continua devendo, com o mesmo juro e as mesmas parcelas, agora no crédito comum, que compra esses empréstimos na hora por 80% do saldo em dia e 30% do atrasado. Uma emissão em andamento é desfeita, e uma assembleia aberta termina sem efeito. Uma manchete conta o motivo à sala. O dono só funda outro banco depois de 6 meses.

## O FGC cobre

Na quebra, o seu título sai da renda fixa e vira um **valor a receber**: o que ele valia naquele dia, sem render mais. O valor continua no seu patrimônio e aparece na [Renda fixa](./renda-fixa.md), com o dia do pagamento, até cair no caixa. O pagamento sai no primeiro pregão a partir de **2 meses** depois da quebra, em duas partes:

1. **O FGC** (Fundo Garantidor de Créditos) paga até **R$ 250 mil por conta em cada banco**, somando os títulos que ela tem nele. A conta da gestora tem o limite dela. O dono não tem cobertura nos títulos do próprio banco.
2. **O rateio** divide o que sobrou do banco. Quem passou dos R$ 250 mil recebe uma parte do que passou; o dono, a mesma parte de tudo o que aplicou.

A parte do rateio é a mesma para todos. No dia do pagamento, o crédito em dia do banco é vendido por 80% do saldo, e o atrasado vale o que se recupera na linha dele. Essa venda, somada ao caixa, é dividida por tudo o que o banco devia a quem aplicou.

Ex.: o banco devia R$ 1.000.000. Sobraram R$ 108.000 em caixa, R$ 350.000 de crédito em dia (vendido por R$ 280.000) e R$ 40.000 atrasados no pessoal (recuperam 30%, ou R$ 12.000). São R$ 400.000, ou **40%** do que devia. Quem tinha R$ 400.000 nele recebe:

| Parte | Conta | Valor |
| --- | --- | --- |
| FGC | até o limite | R$ 250.000 |
| Rateio | 40% dos R$ 150.000 que passam | R$ 60.000 |
| **Total** | | **R$ 310.000** |

Quem tinha até R$ 250.000 recebe tudo. O dono recebe no máximo o que aplicou em títulos: o que sobrar depois de todos fica com a liquidação, e o capital dele não volta.

O imposto é o do título (o CDB pela tabela regressiva, contando os dias até a quebra; a LCI e a LCA são isentas) e só incide sobre o que você receber além do que aplicou. Ex.: aplicou R$ 300.000 num CDB 200 dias antes da quebra e recebeu R$ 310.000: o IR é 20% dos R$ 10.000, ou R$ 2.000.

Duas coisas são regra do jogo. Na vida real o FGC costuma pagar em poucos dias, e não em 2 meses. E a norma não tira o dono do banco da cobertura.

## Dono que vira presidente

Quem vira [presidente](./governo.md) e tem banco deixa o banco no automático até o fim do mandato. O banco segue com o último plano: capta, empresta, cobra e paga a parte do lucro como estava. A captação, o crédito, o empréstimo aos jogadores, a retirada do lucro, o aporte, a oferta, a emissão e a recompra ficam travados. Uma assembleia contra o dono pode correr. As decisões voltam no dia seguinte ao fim do mandato, ou no impeachment. Quem tem título do banco não sente diferença. A corrida para sacar e o prazo dos 3 meses correm igual: com o aporte travado, resta o que o banco já tem.
