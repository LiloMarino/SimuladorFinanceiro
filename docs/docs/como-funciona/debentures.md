---
description: "A debênture por dentro: o que é emprestar a uma empresa, a comum e a incentivada, a nota de risco, a taxa, o preço do dia, o calote e a recuperação, a dívida da empresa de jogador, o imposto e a falta de FGC."
---

# Debêntures, por dentro

Esta página traz as contas e as regras da debênture. Para aprender a usar a tela, comece em [Debêntures](../como-usar/debentures.md).

## Emprestar para uma empresa

Uma **debênture** é um empréstimo que você faz a uma empresa. Ela recebe o dinheiro agora e devolve depois, com juros, nas condições da emissão. Pela lei, a debênture dá a quem a tem um direito de crédito contra a empresa (Lei 6.404/1976, art. 52).

Ela paga mais que um CDB porque o risco é outro:

- **Quem deve é uma empresa comum**, e não um banco. Se ela não pagar, não há fundo que cubra (veja [Sem FGC](#sem-fgc)).
- **O risco muda com a empresa.** Uma empresa que piora paga a mesma taxa de antes a quem já comprou, e o título perde valor (veja [O preço do dia](#o-preço-do-dia)).

Ex.: com o CDI a 12% ao ano, um CDB a 100% do CDI rende R$ 1.200 por ano a cada R$ 10.000. Uma debênture a CDI + 1,5% rende 13,68% ao ano, ou R$ 1.368. Os R$ 168 a mais pagam o risco de a empresa não devolver.

Na vida real, a escritura de emissão diz se a debênture tem garantia (um bem da empresa separado para pagar), se ela é sem preferência ou se ela fica atrás dos outros credores (Lei 6.404/1976, art. 58). O jogo não faz essa separação: toda debênture segue a mesma regra de [recuperação](#o-que-o-credor-recebe).

## A comum e a incentivada

| | Comum | Incentivada |
| --- | --- | --- |
| Taxa | CDI + adicional da nota | IPCA + taxa do Tesouro IPCA+ de prazo parecido + 60% do adicional da nota |
| Imposto de renda de pessoa física | Tabela regressiva | Isenta |
| Quem emite | Qualquer empresa com nota de AAA a B | Só empresas de energia, saneamento e transporte |

A **incentivada** existe para levar dinheiro a obras de infraestrutura. Na vida real, a Lei 12.431/2011 (art. 2º) zera o imposto de renda de pessoa física nas debêntures que financiam projetos de infraestrutura ou de pesquisa e inovação considerados prioritários pelo governo, emitidas até 31/12/2030. Como o investidor não paga imposto, a empresa consegue pagar uma taxa menor.

No jogo, isso aparece no adicional: a incentivada paga só 60% do adicional que a mesma nota pagaria na comum.

Ex.: suponha o CDI a 12%, o IPCA a 4% e o Tesouro IPCA+ de dois anos a 7% acima do IPCA. Numa empresa de nota AA, com adicional de 0,9%:

| | Comum | Incentivada |
| --- | --- | --- |
| Taxa | CDI + 0,9%, ou 13,01% ao ano | IPCA + 7,54%, ou 11,84% ao ano |
| R$ 10.000 em dois anos, antes do imposto | R$ 12.770,81 | R$ 12.508,54 |
| Imposto de renda | 15% de R$ 2.770,81 = R$ 415,62 | Zero |
| Você recebe | R$ 12.355,19 | R$ 12.508,54 |

A taxa menor da incentivada rende mais depois do imposto. Com a inflação mais baixa que a do exemplo, a conta pode virar: a incentivada acompanha o IPCA, e a comum, o CDI.

Desde 2024 existe também a **debênture de infraestrutura** (Lei 14.801/2024), em que o benefício vai para a empresa e o investidor pessoa física paga o imposto normal de renda fixa. As duas convivem na vida real. O jogo só tem a incentivada.

## Imposto

- **A comum** paga o imposto de renda da [renda fixa](../referencia/impostos.md#renda-fixa), pela tabela regressiva: 22,5% até 180 dias, 20% até 360, 17,5% até 720 e 15% acima disso, sempre sobre o rendimento (Lei 11.033/2004, art. 1º).
- **A incentivada** não paga imposto de renda de pessoa física.
- **Nenhuma das duas paga IOF**, nem no resgate antes de 30 dias. A alíquota do IOF é zero para debêntures desde 2011 (Decreto 6.306/2007, art. 32, § 2º, inciso VI).

Ex.: R$ 10.000 a CDI + 1,5%, com o CDI a 12% o tempo todo, viram R$ 12.923,14 em dois anos. O imposto é 15% de R$ 2.923,14, ou R$ 438,47, e você recebe R$ 12.484,67. No CDB a 100% do CDI você receberia R$ 12.162,40.

## A nota de risco

A **nota** diz o quanto a empresa parece capaz de pagar o que deve, de AAA (a mais segura) a CCC (perto do calote). Ela decide a taxa da emissão, o preço do título no dia e o risco de calote.

### A nota da empresa da bolsa

Na vida real, uma agência de classificação de risco dá a nota depois de ler o balanço da empresa. O jogo não tem o balanço das empresas da bolsa, então a nota lê o preço da ação. A ideia vem do modelo de Merton (1974): a dívida de uma empresa fica mais arriscada quando a ação oscila muito e quando o valor da empresa cai.

Os **pontos de risco** somam duas coisas, em pontos percentuais:

- a **oscilação** da ação: o quanto o preço variou nos últimos 12 meses, ao ano;
- a **queda desde o pico**: o quanto o preço de hoje está abaixo do maior preço dos últimos 12 meses.

| Pontos de risco | Nota |
| --- | --- |
| Até 30 | AAA |
| Até 40 | AA |
| Até 55 | A |
| Até 75 | BBB |
| Até 100 | BB |
| Até 125 | B |
| Acima de 125 | CCC |

Ex.: uma ação que oscila 30% ao ano e está 15% abaixo do pico soma 45 pontos, nota A. Uma que oscila 70% e caiu 60% soma 130, nota CCC.

A nota se refaz na virada de cada mês. A ação com menos de 6 meses de preço não tem nota, e a empresa dela não emite debênture. A ação de empresa de fora do Brasil também fica sem nota: debênture é título de companhia brasileira.

### A nota da empresa de jogador

Com a expansão Empresas, a empresa de um jogador também emite debênture. Ela tem balanço, então a nota vem dele: quantas vezes o lucro operacional dos últimos 12 meses paga os juros da dívida.

| Lucro operacional ÷ juros | Nota |
| --- | --- |
| 8 ou mais | AAA |
| De 6 a 8 | AA |
| De 4 a 6 | A |
| De 2,5 a 4 | BBB |
| De 1,5 a 2,5 | BB |
| De 1 a 1,5 | B |
| Abaixo de 1 | CCC |

Ex.: uma empresa que lucrou R$ 50.000 antes dos juros em 12 meses e pagou R$ 10.000 de juros cobre os juros 5 vezes, nota A.

Com menos de 12 meses de vida, a nota vem da dívida sobre o patrimônio:

| Dívida ÷ patrimônio | Nota |
| --- | --- |
| Até 0,25 | A |
| Até 0,5 | BBB |
| Até 1 | BB |
| Acima de 1 | B |

A empresa que ainda não deve nada é avaliada pela dívida que está para emitir.

## A taxa

Cada nota tem um **adicional** ao ano sobre o CDI:

| Nota | Adicional |
| --- | --- |
| AAA | 0,5% |
| AA | 0,9% |
| A | 1,5% |
| BBB | 2,5% |
| BB | 3,5% |
| B | 4,8% |
| CCC | 6% |

Na comum, o adicional se compõe com o CDI:

$$
\text{taxa ao ano} = (1 + \text{CDI}) \times (1 + \text{adicional}) - 1
$$

Ex.: com o CDI a 12% e a nota A, a taxa é 1,12 × 1,015 − 1 = 13,68% ao ano.

A taxa da compra fica travada até o vencimento. Se a nota da empresa mudar depois, quem já tem o título continua recebendo o adicional da compra.

## O preço do dia

O título tem dois valores:

- o **valor na curva**: o que ele acumulou pela taxa da compra, e o que vale se você o levar até o vencimento;
- o **preço do dia**: o que alguém pagaria por ele hoje, que é o que você recebe se vender agora.

O preço do dia usa a taxa que a empresa pagaria hoje, pela nota de hoje:

$$
\text{preço do dia} = \text{valor na curva} \times \left(\frac{1 + \text{taxa da compra}}{1 + \text{taxa de hoje}}\right)^{\text{dias úteis que faltam} \div 252}
$$

É a mesma conta da [marcação a mercado](renda-fixa-e-tesouro.md#marcação-a-mercado) do Tesouro. Quando a nota piora, a taxa de hoje sobe, e quem compra o título de você quer o desconto que deixa a sua taxa travada igual à de hoje. Por isso o preço cai. Quando a nota melhora, ele sobe.

Ex.: você tem R$ 10.000 na curva a CDI + 1,5%, comprados com a nota A, e faltam 504 dias úteis. A empresa cai para CCC, que paga CDI + 6%. O CDI aparece dos dois lados e se cancela:

$$
10.000 \times \left(\frac{1{,}015}{1{,}06}\right)^{2} = \text{R\$ } 9.168{,}97
$$

Vendendo hoje, você perde R$ 831,03 sobre a curva. Se a empresa pagar até o fim, a curva inteira volta. Com a nota caindo só de A para BBB, o título valeria R$ 9.805,83.

A incentivada segue a mesma conta, com a taxa real dela no lugar da taxa da comum.

## O calote

### Quando acontece

Só a empresa de nota **CCC** dá calote, e só depois de duas viradas de mês seguidas nessa nota: a primeira é o aviso, e quem tem o título ganha um mês para vender. As ações da mesma empresa contam juntas. Ex.: a Petrobras só pode dar calote com a PETR3 e a PETR4 em CCC, se as duas tiverem título em aberto.

A chance é de 2% ao mês na economia normal e sobe até 5% ao mês na recessão forte, pela mesma [força da recessão](bancos.md#recessão-e-bonança) do crédito dos bancos. Em 12 meses seguidos como CCC, 2% ao mês dão cerca de 21,5% de chance de calote no ano, e 5% ao mês, cerca de 46%.

O sorteio usa a semente da partida, a empresa e o mês. Refazer o mesmo mês dá o mesmo resultado.

O calote de uma empresa real da bolsa é ficção da partida: ele não aconteceu na vida real, e a empresa segue com o nome e as ações dela no jogo.

Na empresa de jogador, o calote vem da [quebra](#a-empresa-de-jogador-que-quebra) da empresa.

### O que o credor recebe

Na vida real, a empresa que não consegue pagar pede **recuperação judicial**, que existe para que ela supere a crise e continue funcionando (Lei 11.101/2005, art. 47). As cobranças ficam suspensas por 180 dias, prorrogáveis uma vez (art. 6º, § 4º), a empresa apresenta um plano em até 60 dias (art. 53), e os credores votam o plano em assembleia, separados em classes (art. 41). O debenturista sem garantia fica na classe dos quirografários. O plano costuma pagar menos do que a empresa devia, e em mais tempo.

Se o plano não se cumpre, vem a **falência**: os bens são vendidos e o dinheiro paga os credores numa ordem fixa. Antes de quem não tem garantia vêm os créditos trabalhistas, os que têm garantia real e os impostos (Lei 11.101/2005, art. 83). Por isso o credor sem garantia costuma receber pouco, e tarde.

Quanto se recupera varia muito. Num estudo do Banco Mundial de 2020, o credor recuperava no Brasil 18,2 centavos de cada dólar devido, num processo de 4 anos. No mundo, pelos dados da Moody's citados pelo banco central da Austrália, os títulos sem garantia que deram calote em 2009 recuperaram em média 38%.

No jogo, a recuperação de uma empresa da bolsa é um **acordo** que paga de 10% a 70% do que a empresa devia, com média de 40%, e sai **12 meses** depois do calote. Enquanto isso, o título vira um **crédito** contra a empresa, e você escolhe entre esperar o acordo e vender o crédito à vista, por um valor certo e menor. Como escolher está em [Calote](../como-usar/debentures.md#calote).

### A empresa de jogador que quebra

A empresa de jogador não tem acordo: quando ela quebra, os bens são vendidos e os credores recebem o que a venda render. Não há oferta à vista nem faixa de recuperação conhecida antes. A conta está em [A quebra com dívida](#a-quebra-com-dívida).

## Sem FGC

O FGC (Fundo Garantidor de Créditos) devolve até R$ 250 mil por pessoa em cada banco que quebra, mas só nos títulos da lista dele: depósitos, poupança, CDB, letras de câmbio, letras hipotecárias, LCI, LCA, LCD e algumas operações compromissadas. Debênture não está na lista (Resolução CMN 4.222/2013, Anexo II, art. 2º). No calote, o que você recebe é só o que a empresa pagar.

No jogo também não há FGC na debênture. A tela avisa na oferta.

## As emissões do mês

Na virada de cada mês, saem **3 emissões** de empresas da bolsa da partida:

- só empresas com nota de AAA a B;
- sem repetir uma empresa que tenha título em aberto emitido nos últimos 12 meses;
- uma empresa em calote só volta a emitir depois de pagar o acordo;
- prazo de 2 a 5 anos;
- volume somado de 5% a 15% do dinheiro que a sala aportou, dividido entre as três, com pelo menos R$ 5.000 em cada uma;
- à venda até o fim do mês, ou até esgotar, com compra mínima de R$ 1.000;
- a incentivada só em empresas de energia, saneamento e transporte, pelo setor de cada uma.

A empresa de jogador emite quando o dono decide, com prazo de 24 a 60 meses.

## A dívida da empresa de jogador

Com a expansão Empresas, o dono da empresa emite debênture quando quer: escolhe o volume e o prazo, de 24 a 60 meses, e a oferta fica à venda até o fim do mês. Compram os jogadores, os bots e as gestoras, e depois deles os [investidores de fora da sala](empresas.md), que levam uma parte do que sobrou: quanto melhor a nota, maior a parte. O dono e a gestora que ele administra não compram.

### O juro que se soma até o vencimento

A dívida é da emissão, e não de cada título: cada venda soma, e o conjunto rende a cada dia útil a taxa do título, o CDI mais o adicional da nota. A empresa não paga juro no meio do caminho. O juro do mês diminui o lucro dela e se soma à dívida, e ela paga o que captou e todo o juro de uma vez, no pregão do vencimento.

Ex.: com o CDI a 12% o tempo todo e a nota A, R$ 20.000 vendidos a CDI + 1,5% custam 13,68% ao ano. Em 2 anos, a empresa devolve cerca de R$ 25.850, e nada antes disso.

Na vida real, a escritura de emissão diz quando a debênture vence e se ela paga juro ou amortiza parte do principal antes, e pode dar à empresa o direito de resgatar antes (Lei 6.404/1976, art. 55). A debênture da empresa de jogador tem uma forma só: tudo no vencimento, sem resgate antecipado.

### A revenda

Quem comprou pode vender antes do vencimento, pelo [preço do dia](#o-preço-do-dia). O título vendido passa ao mercado de fora da sala, e a empresa segue devendo o mesmo: a revenda muda quem recebe, e não quanto ela deve. No vencimento, ela paga no mesmo dia quem ainda tem o título na sala e o mercado de fora.

Ex.: Beto e Carla compram R$ 10.000 cada de uma emissão, e Carla revende o dela no dia seguinte. A empresa continua devendo os R$ 20.000 e o juro deles. No vencimento, Beto recebe a parte dele, e a outra metade vai para o mercado de fora.

### O teto de 2 vezes o patrimônio

A dívida da empresa, somada ao que ainda está à venda, vai até **2 vezes o patrimônio**. Ex.: com R$ 100.000 de patrimônio e R$ 50.000 já vendidos, cabem mais R$ 150.000. A empresa em CCC não emite, e a emissão que levaria a nota a CCC é recusada.

Na vida real não há esse teto na lei: o limite antigo, de emitir até o valor do capital social, foi revogado em 2011 (Lei 6.404/1976, art. 60, revogado pela Lei 12.431/2011). Quem limita a dívida é o mercado, pela taxa que cobra e pelo quanto aceita comprar. No jogo, o teto faz esse papel.

### O dia do vencimento

A empresa paga com o caixa que tem no pregão do vencimento. Quando ele cai no primeiro pregão do mês, o pagamento sai antes de entrar o faturamento do mês que fechou: o dinheiro precisa estar no caixa antes da virada. Se o caixa estiver preso numa ordem da empresa na bolsa, a ordem é cancelada para pagar.

Ou todos os credores recebem inteiro naquele dia, ou a empresa quebra antes de pagar o primeiro. A aba **Captação** da empresa mostra o próximo vencimento, o valor a pagar com o juro até lá e quanto falta no caixa de hoje. A recompra de ações também guarda esse dinheiro: ela não gasta o caixa que a debênture que vence até o próximo fechamento vai pedir.

Pagar no vencimento uma debênture que a empresa emitiu dá a conquista **Bom pagador**. Quebrar no vencimento não dá.

### A quebra com dívida

Quando a empresa quebra, pelo vencimento, pelas contas do mês ou pelo patrimônio negativo, as fábricas e o estoque são vendidos. O que a venda render, mais o caixa, vai **no mesmo dia** para os credores, na proporção do que cada um tem a receber, sem sorteio e sem acordo. O que sobrar depois de todos receberem inteiro volta ao dono.

Ex.: a empresa deve R$ 100.000 e a liquidação junta R$ 40.000. Quem tem R$ 10.000 a receber leva R$ 4.000, 40% do que tinha.

Na vida real, a falência paga antes os créditos trabalhistas, os que têm garantia real e os impostos, e só depois quem não tem garantia (Lei 11.101/2005, art. 83). No jogo, a empresa de jogador não tem esses outros credores, e os debenturistas repartem tudo.

## Os bots que compram debênture

O bot que tem renda fixa na estratégia compara a debênture com o CDB que compraria e fica com o que rende mais ao ano depois do imposto. As travas:

- só emissões de nota **BBB ou melhor**. Quando a nota cai abaixo disso, ele vende tudo daquele título pelo preço do dia;
- cada bot põe até **10% do patrimônio** em debêntures;
- somados, os bots levam no máximo **20% de cada emissão**. Ex.: numa emissão de R$ 50.000, R$ 10.000.

No [backtest](../como-usar/backtest.md) não há debêntures.

## Valores em vigor

| Regra | Valor |
| --- | --- |
| Emissões de empresas da bolsa por mês | 3 |
| Notas que emitem | De AAA a B |
| Prazo | De 2 a 5 anos na bolsa, de 24 a 60 meses na empresa de jogador |
| Volume do mês | De 5% a 15% do que a sala aportou |
| Compra mínima | R$ 1.000 |
| Preço da ação para ter nota | Pelo menos 6 meses |
| Nota que pode dar calote | Só CCC, na segunda virada de mês seguida |
| Chance de calote | 2% ao mês na economia normal, até 5% na recessão forte |
| Oferta à vista no calote | 20% do devido, por 1 mês |
| Recuperação do acordo | De 10% a 70% do devido, com média de 40% |
| Prazo do acordo | 12 meses |
| Adicional da incentivada | 60% do adicional da nota |
| IOF | Zero |
| FGC | Não cobre |

## Na vida real e no jogo

| Assunto | Na vida real | No jogo |
| --- | --- | --- |
| Nota de risco | Uma agência lê o balanço, o setor e a dívida da empresa | Na bolsa, sai do preço da ação; na empresa de jogador, do balanço |
| Garantia | A escritura pode dar garantia real, garantia flutuante, nenhuma preferência ou subordinação | Não há garantia: toda debênture segue a mesma recuperação |
| Calote | Pode acontecer com empresa de qualquer nota | Só com nota CCC; o de uma empresa real da bolsa é ficção da partida |
| Recuperação | Recuperação judicial ou falência, que podem levar anos, e o valor recuperado varia muito | Um acordo de 10% a 70% em 12 meses, ou a liquidação da empresa de jogador |
| Juro e principal | A escritura diz quando paga juro, quando amortiza e se a empresa pode resgatar antes | Na empresa de jogador, tudo de uma vez no vencimento |
| Limite de emissão | Nenhum na lei desde 2011 | Até 2 vezes o patrimônio da empresa de jogador |
| Venda antes do vencimento | No mercado secundário, que costuma ter poucos negócios por título | Pelo preço do dia, em qualquer pregão |
| Incentivada | Isenta para pessoa física, em projetos prioritários de infraestrutura e de pesquisa e inovação | Isenta, em energia, saneamento e transporte |
| Debênture de infraestrutura | Existe desde 2024, com o benefício para a empresa | Não existe |
| IOF | Zero | Zero |
| FGC | Não cobre | Não cobre |

## Referências

Conferidas em 27/12/2026. A debênture do jogo é uma versão simplificada, com a nota, o calote e a recuperação próprios do jogo.

- Brasil. *Lei 6.404/1976*, arts. 52, 55, 58 e 60. [Planalto](https://planalto.gov.br/ccivil_03/leis/l6404consol.htm). O que é a debênture, o vencimento, a amortização e o resgate que a escritura define, as garantias que ela pode ter e o limite de emissão revogado pela Lei 12.431/2011.
- Brasil. *Lei 12.431/2011*, art. 2º, caput, inciso I, e §§ 1º e 1º-A. [Planalto](https://planalto.gov.br/ccivil_03/_Ato2011-2014/2011/Lei/L12431.htm). A alíquota zero de imposto de renda para pessoa física nas debêntures incentivadas, emitidas até 31/12/2030.
- Brasil. *Lei 14.801/2024*, arts. 2º, 3º e 6º. [Planalto](https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2024/lei/l14801.htm). A debênture de infraestrutura, com o benefício para a empresa.
- Brasil. *Lei 11.033/2004*, art. 1º. [Planalto](https://www.planalto.gov.br/ccivil_03/_ato2004-2006/2004/lei/l11033.htm). A tabela regressiva do imposto de renda.
- Brasil. *Decreto 6.306/2007*, art. 32, § 2º, inciso VI, incluído pelo *Decreto 7.487/2011*. [Planalto](https://planalto.gov.br/ccivil_03/_ato2007-2010/2007/decreto/d6306compilado.htm) e [Decreto 7.487/2011](https://planalto.gov.br/ccivil_03/_ato2011-2014/2011/decreto/d7487.htm). A alíquota zero de IOF nas debêntures.
- Brasil. *Lei 11.101/2005*, arts. 6º, § 4º, 41, 47 e 53. [Planalto](https://www.planalto.gov.br/ccivil_03/_ato2004-2006/2005/lei/l11101compilado.htm). A recuperação judicial.
- Brasil. *Lei 14.112/2020*, que deu a redação atual do art. 83 da *Lei 11.101/2005*. [Senado](https://legis.senado.leg.br/norma/32996385/publicacao/33001156). A ordem dos credores na falência.
- Conselho Monetário Nacional. *Resolução CMN 4.222/2013*, Anexo II, art. 2º. [Banco Central](https://normativos.bcb.gov.br/Lists/Normativos/Attachments/48942/Res_4222_v19_L.pdf). Os títulos que o FGC cobre.
- Banco Mundial. *Doing Business 2020: Brazil*, Resolving Insolvency. [Relatório](https://subnational.doingbusiness.org/content/dam/doingBusiness/country/b/brazil/BRA.pdf). A recuperação de 18,2 centavos por dólar devido, em 4 anos.
- Reserve Bank of Australia (2010). *Financial Stability Review*, março, Box A: Global Recovery Rates on Corporate Defaults. [RBA](https://www.rba.gov.au/publications/fsr/2010/mar/box-a.html). A recuperação média de 38% dos títulos sem garantia em 2009, com dados da Moody's.
- Merton, R. C. (1974). *On the Pricing of Corporate Debt: The Risk Structure of Interest Rates*. Journal of Finance, 29(2), 449–470. [MIT](https://dspace.mit.edu/handle/1721.1/1874). A ideia de ler o risco da dívida pelo valor e pela oscilação da empresa.
