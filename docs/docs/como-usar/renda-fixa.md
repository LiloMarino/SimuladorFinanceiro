---
description: Como aplicar e resgatar em CDB, LCI, LCA e na conta em dólar, ler a lista de títulos e entender o que o título rende.
---

# Renda fixa

Na renda fixa você empresta dinheiro e recebe de volta o valor aplicado mais juros, com a regra de remuneração conhecida desde o dia da aplicação. O preço não oscila como o de uma ação, e por isso o resultado é mais previsível. Esta página mostra os títulos da tela **Renda fixa**, como aplicar, como resgatar e o que muda no bolso. As debêntures, o empréstimo a empresas, aparecem na mesma lista e têm a página delas em [Debêntures](./debentures.md). Os títulos do governo ficam na tela própria, descrita em [Tesouro](./tesouro.md).

![A lista de títulos de renda fixa](/demo/screens/fixed-income.png)

## Os títulos

Três deles são emitidos por bancos, que usam o seu dinheiro para emprestar a outros clientes.

O **CDB** (Certificado de Depósito Bancário) é o empréstimo mais direto ao banco. Pode ser prefixado, pós-fixado ou híbrido, pode ter liquidez diária ou prazo fixo, e paga Imposto de Renda sobre o rendimento.

A **LCI** (Letra de Crédito Imobiliário) e a **LCA** (Letra de Crédito do Agronegócio) funcionam como o CDB, mas financiam o crédito imobiliário e o agrícola. A diferença que pesa para o jogador é que não pagam IR. Por isso uma letra com taxa nominal menor pode render mais, depois do imposto, que um CDB com taxa maior. A tabela do imposto e um exemplo com os dois lado a lado estão em [Impostos](../referencia/impostos.md#renda-fixa).

Na vida real os três têm a proteção do FGC (Fundo Garantidor de Créditos) até R$ 250.000 por CPF e por instituição, pela regra do [FGC](https://www.fgc.org.br) conferida em 23/12/2026.

Quem joga com a profissão **Bancário** recebe todo mês CDBs exclusivos, os CDBs da casa, descritos em [Renda fixa e Tesouro](../como-funciona/renda-fixa-e-tesouro.md#cdb-da-casa).

## Títulos dos bancos da sala

Numa partida com a expansão [Banco](./bancos.md), os bancos da sala, de jogadores e de [bots](./bancos.md#bancos-de-bot), também vendem CDB, LCI e LCA. Eles aparecem na mesma lista, com o banco emissor, e a página de cada título mostra a Basileia dele e quanto ainda cabe aplicar.

A **Basileia** mede o colchão do banco: quanto há de dinheiro dos sócios para cada R$ 100 de crédito, pesado pelo risco. Com Basileia de 22%, são R$ 22 para cada R$ 100. Quanto maior, mais prejuízo o banco aguenta. O mínimo é 10,5%: abaixo dele o banco para de emprestar e de receber dinheiro novo, e o público começa a sacar, o que pode levar à quebra. A boleta avisa.

- O dono escolhe a taxa, em % do CDI, até 130% no CDB e 110% na LCI e na LCA. Um CDB de 108% com o CDI a 10% ao ano rende cerca de 10,8% ao ano.
- O volume é limitado, e o público disputa o mesmo. Se restam R$ 3.000, você aplica no máximo isso.
- A taxa da compra vale até o fim, mesmo que o dono mude a dele.
- O CDB de liquidez diária se resgata em qualquer pregão. Os outros pagam no vencimento.

Se o banco quebrar, o título para de render e vira um valor a receber: o FGC cobre até R$ 250 mil por conta em cada banco, e o resto depende do que sobrar. O quadro **A receber de banco quebrado** desta tela mostra o dia do pagamento. As regras estão em [Banco](./bancos.md#o-fgc-cobre).

## Como o título rende

A forma de remuneração é o que mais diferencia um título do outro.

No **prefixado** a taxa é travada na compra. Um CDB prefixado de 10% ao ano transforma R$ 10.000 em R$ 11.000 depois de um ano, antes do IR, se você segurar até o vencimento. Você sabe o resultado de antemão, mas, se os juros do mercado subirem depois, o seu título fica pagando menos que os novos.

No **pós-fixado** a taxa acompanha um indicador. O CDI é a taxa de juros dos empréstimos entre bancos, muito próxima da Selic. Um CDB de 100% do CDI rende o que o CDI render: com o CDI a 10% ao ano, você ganha 10%; se ele subir para 12%, você passa a ganhar 12%. Um título de 110% do CDI rende 1,1 vez o CDI. Não há surpresa de preço, mas também não há como saber o ganho total de antemão.

No **IPCA+** o título paga a inflação do período mais uma taxa fixa. Com IPCA + 5% ao ano, uma inflação de 4% rende 9% e uma de 6% rende 11%. O ganho acima da inflação é o que sobra de poder de compra.

Como esses indicadores são lidos dia a dia e quais são os valores da partida está em [Renda fixa e Tesouro](../como-funciona/renda-fixa-e-tesouro.md#como-o-rendimento-é-calculado). Os indicadores e as séries de cada um estão na [Central de dados](./central-de-dados.md#indicadores-econômicos).

### Juros compostos

O rendimento de cada dia entra no saldo e passa a render no dia seguinte. Por isso o ganho de um ano é maior que a soma simples dos dias: R$ 1.000 a 0,0551% ao dia, durante 252 dias úteis, viram R$ 1.148,91, e não R$ 1.138,85. O efeito cresce com o tempo, e é por isso que deixar o dinheiro aplicado, sem resgatar o rendimento, compensa. Numa dívida, o mesmo efeito trabalha contra você.

### Inflação e poder de compra

A inflação encarece o que você compra, então um rendimento de 10% ao ano com inflação de 4% não aumenta o seu poder de compra em 10%. O ganho real é a diferença entre os dois: 1,10 ÷ 1,04 = 1,0577, ou cerca de 5,8% ao ano. Se a inflação subir para 10%, o ganho real é zero: o dinheiro cresceu, mas compra o mesmo. Rendimento abaixo da inflação é perda de poder de compra, mesmo com o saldo subindo. O IPCA+ existe para travar esse ganho real.

## Aplicar

![Aplicando R$ 3.000 num título de renda fixa](/demo/screens/fixed-income-bond.png)

1. Abra **Renda fixa** para ver a lista, com CDB, LCI, LCA e debênture na mesma tabela. O catálogo muda a cada mês, e dois títulos ficam abertos a partida inteira: o CDB de 100% do CDI e a **Conta em dólar**.
2. Filtre na coluna ao lado, que mostra quantos títulos cada opção tem: **Na carteira**, **Tipo** (CDB, LCI, LCA ou Debênture), **Rende por** (CDI, IPCA ou Taxa fixa) e **Só com** (Proteção do FGC, Resgate livre ou Isenção de IR). A busca, acima da tabela, procura pelo nome e pelo emissor.
3. Leia as colunas: **Título**, **Rentabilidade**, **Equivale hoje** (a taxa por ano, já combinada com o CDI e o IPCA do dia, para comparar títulos de indexadores diferentes), **Vencimento**, **Proteção** (**FGC** ou, na debênture, a nota de risco) e **IR**. Clique no título de uma coluna para ordenar. A coluna **Equivale hoje** some se o host desligar a taxa equivalente.
4. Clique na linha do título para abrir a página dele.
5. Em **Quanto investir**, informe o valor. O controle **R$ | %** escolhe os atalhos: em **R$**, **+R$ 1 mil**, **+R$ 5 mil** e **+R$ 10 mil** somam ao campo e **Limpar** o zera; em **%**, **25%**, **50%**, **75%** e **Máx** (ou **Tudo**, quando a oferta não tem teto) preenchem uma fração do que dá para aplicar. Um atalho em R$ que passaria do máximo para no máximo e avisa abaixo do campo.
6. Confira o **Resgate líquido** na data de vencimento e clique em **Investir R$ valor**.

![Abrindo o CDB Nubank Liquidez Diária na lista da renda fixa e investindo R$ 3.000](/demo/gifs/fixed-income.gif)

Na tela do título você acompanha o caminho do dinheiro (valor aplicado, rendimento, imposto e valor de resgate projetado), a **Rentabilidade**, o **Vencimento**, o **IR nesse prazo** e o **Equivale hoje**. O card **IR cai com o tempo** mostra a alíquota em cada faixa, para você ver quanto vale esperar. A projeção na compra supõe que o indicador fica onde está no dia da compra; como ele muda, o resultado real pode ser diferente.

Depois da aplicação, o título aparece na [Carteira](./carteira.md) e, na própria tela dele, em cards com o **Aplicado**, o **Valor hoje** (bruto, antes do IR), o **Rendimento** e o **Vence em**.

Na lista, **Na carteira** mostra tudo o que você tem, com o valor de hoje, inclusive o título que já não está à venda, marcado com **saiu do catálogo**. A página dele mostra o que você tem e o resgate, quando o título permite.

## Liquidez diária

Os títulos com liquidez diária se resgatam em qualquer pregão, pelo valor corrigido até o dia, sem esperar o vencimento, e o dinheiro volta ao caixa no mesmo pregão. Os outros só pagam no vencimento.

1. Abra o título e vá à aba **Resgatar** (ou clique em **Resgatar** na linha da Carteira).
2. Informe quanto quer receber no caixa. O controle **R$ | %** funciona como na aplicação; em **%**, **25%**, **50%**, **75%** e **Tudo** preenchem uma fração do que dá para receber hoje, já sem o imposto.
3. Confira a conta: quanto sai do título, o rendimento dessa parte, o IR e, nos primeiros 30 dias, o IOF. Depois clique em **Receber R$ valor no caixa**.

O IOF cobra de quem resgata antes de 30 dias, sobre o rendimento: começa em 96% no 1º dia e cai até 3% no 29º. Um título que rendeu R$ 10 e é resgatado no 1º dia perde R$ 9,60. Do 30º dia em diante é zero. O IR vem depois, sobre o que sobrou, com o prazo contado desde a primeira aplicação. As tabelas estão em [Impostos](../referencia/impostos.md#renda-fixa).

De vez em quando o catálogo do mês traz uma oferta rara: liquidez diária acima de 100% do CDI, com um teto por jogador. Quando o mês vira ela sai da lista, e quem já tem segue resgatando. Já o CDB de 100% do CDI, marcado na lista como **sempre disponível**, fica aberto a partida inteira, como a reserva que rende.

A reserva de emergência da [Meta](./meta.md) soma o caixa e a liquidez diária, porque os dois saem no mesmo dia. Quando o caixa não cobre uma despesa, o imposto ou a parcela de um empréstimo, o simulador resgata sozinho a liquidez diária antes de recorrer ao cheque especial; a ordem dos resgates está em [Renda fixa e Tesouro](../como-funciona/renda-fixa-e-tesouro.md#resgate-automático). Quem prende o dinheiro das próximas contas num título sem liquidez corre o risco de cair no cheque especial.

## Conta em dólar

A **Conta em dólar**, uma linha da lista da renda fixa, é a forma de ter dólar na carteira. O seu dinheiro vira dólar ao câmbio do dia, rende o juro americano (Fed Funds, a taxa básica dos Estados Unidos) todo dia útil e volta ao caixa em qualquer pregão. A linha mostra o juro do Fed, o dólar do dia (`US$ 1 = R$ 5,46`, por exemplo) e o quanto o dólar precisa subir em um ano para a conta empatar com o CDI.

O saldo é em dólar e só cresce com o juro; o valor em reais é o saldo vezes o dólar do dia. Com US$ 2.000 e o dólar a R$ 5,00, a conta vale R$ 10.000; com o dólar a R$ 5,50, vale R$ 11.000, sem o saldo mudar. É por isso que a conta protege em crise, quando o dólar costuma subir, e perde quando ele cai.

Na entrada há IOF de câmbio de 1,1% do valor aplicado, descontado antes de comprar os dólares: R$ 10.000 a R$ 5,00 pagam R$ 110 e compram US$ 1.978,00. No resgate não há IOF, mas há IR de 15% sobre o ganho em reais (juro do Fed mais a variação do dólar), retido na hora; se o valor em reais está abaixo do que você aplicou, não há imposto. A alíquota é fixa e não muda com medida do governo.

Para decidir, olhe o **empate** da linha: ele diz quanto o dólar precisa subir em 12 meses para a conta render o mesmo que um CDB de 100% do CDI. Com o empate em 7,6%, um dólar que sobe 10% faz a conta ganhar do CDI; um dólar que sobe 3% faz o CDI ganhar. O IOF soma uns 1,1 ponto ao empate. A conta e o exemplo completo estão em [Conta em dólar](../como-funciona/renda-fixa-e-tesouro.md#conta-em-dólar).

Algumas regras práticas: o resgate leva o valor do dia, parcial ou total; o resgate automático da reserva também vende a conta em dólar quando o caixa não cobre uma despesa; a conta não serve de garantia nem se empresta em dólar.

## Imposto de renda

O IR da renda fixa é regressivo: quanto mais tempo o dinheiro fica aplicado, menor a alíquota, de 22,5% até 180 dias a 15% acima de 720 dias. Incide só sobre o rendimento, e perda não paga imposto. A tabela, o IOF e o exemplo estão em [Impostos](../referencia/impostos.md#renda-fixa).

O simulador desconta o IR sozinho no resgate e mostra o valor na conta antes de você confirmar.
