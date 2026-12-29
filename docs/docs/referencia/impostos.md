---
description: Alíquotas, isenções e prazos de cada imposto do simulador, da renda variável à renda fixa e à conta em dólar.
---

# Impostos

Esta página reúne todas as alíquotas do jogo num lugar só. Os valores abaixo são os padrão; uma medida do Congresso, na partida com a expansão Governo & Política, pode mudar algumas alíquotas e isenções (veja [Governo](../como-usar/governo.md)).

## Renda variável

O Imposto de Renda (IR) incide sobre o **lucro** de cada venda, calculado sobre o preço médio da posição, e é apurado por mês: o resultado de todas as vendas do mês entra numa conta só.

| Ativo | Alíquota | Isenção |
| --- | --- | --- |
| Ações | 15% | Some se as vendas de ações no mês somam até R$ 20.000 |
| FIIs | 20% | Nenhuma |
| Day trade (compra e venda do mesmo ativo no mesmo dia) | 20% | Nenhuma |
| ETFs e BDRs | 15% | Nenhuma |
| Cripto | 15% | Some se as vendas de cripto no mês somam até R$ 35.000 |

Dois exemplos com ações, para ler a isenção:

- Você vende R$ 15.000 em ações com lucro de R$ 3.000. As vendas do mês ficaram abaixo de R$ 20.000, então o IR é zero.
- Você vende R$ 30.000 em ações com lucro de R$ 3.000. Passou dos R$ 20.000, então o lucro inteiro paga 15%: R$ 450.

A isenção olha o **valor vendido** no mês, não o lucro. Vender pouco e várias vezes não ajuda: o limite soma todas as vendas do mês.

**Prejuízo.** Uma venda com prejuízo não paga imposto e abate o lucro dos meses seguintes. Ex.: um prejuízo de R$ 2.000 em março reduz em R$ 2.000 o lucro tributável de abril.

**Quando sai o dinheiro.** O imposto de um mês sai do caixa no último dia útil do mês seguinte, como um lançamento de **Imposto de renda** no [Extrato](../como-usar/extrato.md). Se o valor devido é menor que R$ 10, ele se soma ao do mês seguinte. O card **Imposto de renda** da [Carteira](../como-usar/carteira.md) mostra o que já foi pago e o que está a pagar.

**Venda a descoberto.** Vender e recomprar no mesmo dia é day trade (20%). Recomprar em outro dia leva o resultado para o mês da recompra, onde o volume conta para a isenção de R$ 20.000 e a alíquota é 15%. Mais em [Tipos de ordem](./tipos-de-ordem.md#venda-a-descoberto-e-compra-com-margem).

**Proventos.** Dividendos e outros proventos são isentos no simulador. O JCP (juros sobre capital próprio) é tratado como dividendo; na vida real ele paga 15% retidos na fonte, e o simulador não cobra.

## Opções e contratos futuros

O lucro de opções e contratos futuros paga **15%**, ou **20%** no day trade (compra e venda da mesma série no mesmo dia), sem isenção por volume. Ex.: um ganho de R$ 1.000 numa put paga R$ 150, mesmo que você não tenha vendido ação nenhuma no mês.

O resultado entra na conta do mês junto com o das ações, FIIs, ETFs e BDRs: o prejuízo de um abate o lucro do outro, comum com comum e day trade com day trade. Ele conta quando a posição é encerrada ou vence.

## Renda fixa

O IR é **regressivo**: quanto mais tempo o dinheiro fica aplicado, menor a alíquota. Ele incide só sobre o **rendimento**, nunca sobre o valor aplicado, e o prazo conta desde a primeira aplicação no título.

| Tempo aplicado | Alíquota |
| --- | --- |
| Até 180 dias | 22,5% |
| De 181 a 360 dias | 20% |
| De 361 a 720 dias | 17,5% |
| Acima de 720 dias | 15% |

Ex.: R$ 10.000 rendem R$ 1.000. Resgatados com 100 dias, pagam 22,5% de IR (R$ 225) e ficam com R$ 10.775. Resgatados depois de dois anos e meio, pagam 15% (R$ 150) e ficam com R$ 10.850.

- **LCI e LCA** são isentas: não pagam IR de pessoa física. Por isso uma LCI com taxa nominal menor pode render mais, depois do imposto, que um CDB.
- **Perda não paga imposto:** se o título rendeu menos que zero, não há IR a pagar.
- **Tesouro Direto** segue a mesma tabela regressiva; veja [Tesouro](../como-usar/tesouro.md).

### IOF

O IOF cobra de quem resgata **antes de 30 dias** e incide sobre o rendimento, não sobre o valor aplicado. Começa em 96% do rendimento no 1º dia e cai até 3% no 29º; do 30º dia em diante é zero.

| Dia do resgate | IOF sobre o rendimento |
| --- | --- |
| 1º | 96% |
| 5º | 83% |
| 10º | 66% |
| 15º | 50% |
| 20º | 33% |
| 25º | 16% |
| 29º | 3% |
| A partir do 30º | 0% |

Ex.: um título que rendeu R$ 10 e é resgatado no 1º dia perde R$ 9,60 de IOF. O IR vem depois, sobre o que sobrou do rendimento: R$ 0,40 pagariam 22,5%, ou R$ 0,09.

## Conta em dólar

- **IOF de câmbio:** 1,1% do valor aplicado, descontado na entrada, antes de comprar os dólares. No resgate não há IOF.
- **IR:** 15% sobre o **ganho em reais**, que junta o juro americano e a variação do dólar, retido na hora do resgate. Se o valor em reais está abaixo do que você aplicou, não há imposto.

Como ler o empate entre a conta em dólar e o CDI está em [Renda fixa](../como-usar/renda-fixa.md#conta-em-dólar).

## Bancos

Com a expansão [Banco](../como-usar/bancos.md), o banco paga o imposto dele e o dono e os clientes pagam o deles.

**O banco** paga **45%** sobre o resultado de cada mês que deu lucro, com o dinheiro do próprio caixa, na virada do mês. São os 34% das empresas mais 11 pontos de CSLL dos bancos, e com a expansão Governo o presidente muda as duas parcelas ([a conta](../como-funciona/governo-medidas-e-economia.md#o-imposto-da-empresa-e-do-banco-do-jogador)). Um mês de prejuízo não paga, e o prejuízo fica guardado para abater os lucros seguintes, até 30% do lucro de cada mês.

Ex.: o banco tem R$ 500 de prejuízo guardado e lucra R$ 1.000. Abate R$ 300 (30% de 1.000) e paga 45% de R$ 700, ou R$ 315. Sobram R$ 200 de prejuízo para depois. Outro exemplo está em [Banco](../como-funciona/bancos.md#imposto-e-prejuízo-acumulado).

**O dono e os clientes:**

- A parte do lucro que o dono retira é um dividendo e não paga IR.
- Os títulos dos bancos da sala seguem a [renda fixa](#renda-fixa): o CDB paga a tabela regressiva, a LCI e a LCA são isentas.
- No título de um banco quebrado, o imposto sai no [pagamento do FGC e do rateio](../como-usar/bancos.md#o-fgc-cobre), conta os dias até a quebra e só incide sobre o que o recebido passar do aplicado.
- A ação de banco negociada na bolsa segue o imposto de ação.
- Se o banco quebra, as ações saem a R$ 0,00 e contam como uma venda a zero, para o dono e para os outros acionistas. O prejuízo entra na conta do mês junto com o das ações.

## Onde o imposto aparece

- No resgate de renda fixa e do Tesouro, a conta mostra o IOF e o IR antes de você confirmar.
- Na boleta de venda de renda variável, o card mostra o **IR estimado nessa venda**.
- O IR de renda variável sai do caixa uma vez por mês; os demais saem na hora do resgate.
