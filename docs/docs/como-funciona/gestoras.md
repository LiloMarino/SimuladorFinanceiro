---
description: Como a gestora calcula o valor da cota, emite e recompra cotas, paga rendimento, cobra taxas, alavanca e decide em assembleia.
---

# Gestoras

Esta página explica as contas e as regras por trás das gestoras. O passo a passo de fundar, emitir cotas, convocar assembleia e convidar co-gestores está em [Gestoras](../como-usar/gestoras.md).

## Patrimônio por cota

O valor de uma cota é o **patrimônio por cota**: tudo o que a gestora tem (caixa, ações e renda fixa), menos o que ela deve, dividido pelo número de cotas em circulação. Ex.: uma gestora com R$ 1.000.000 de patrimônio e 10.000 cotas tem patrimônio por cota de R$ 100,00.

![A página da gestora Aurora Gestão, com o patrimônio por cota e a distância do preço até ele](/demo/screens/fund-details.png)

A cota também negocia no livro de ofertas, e o preço do livro pode ficar acima do patrimônio por cota (**ágio**) ou abaixo (**deságio**). Um ágio de 5% quer dizer que o mercado paga R$ 105,00 por uma cota que vale R$ 100,00 de patrimônio.

### Como o preço da cota se move

O **preço no mercado** é o último negócio do dia. Sem negócio, a cota fecha no **preço de referência**, que sai de três partes:

- **o patrimônio por cota do dia**;
- **o desempenho sobre o CDI**: cada 1 ponto que a gestora rende acima do CDI nos últimos 126 pregões (cerca de 6 meses) soma 2% ao preço, e cada ponto abaixo tira 2%, até o limite de 20% para cada lado. Vale a média do último mês (21 pregões), e uma fase boa ou ruim entra no preço aos poucos;
- **a oscilação do dia**: uma variação sorteada, em geral de até 1,2%, que se desfaz com o tempo. Metade do que ela afastou o preço some em 30 pregões.

Ex.: com patrimônio por cota de R$ 100,00 e a gestora 3 pontos acima do CDI durante o mês inteiro, a referência fica em torno de R$ 106,00. Se alguém compra muitas cotas de uma vez e leva o preço a R$ 125,00, ele volta para perto da referência no pregão seguinte sem negócio.

O **[formador de mercado](./preco-e-ofertas.md#formador-de-mercado-em-cotas-e-empresas-estatais)** põe as ofertas dele em volta dessa referência todos os dias. Enquanto a gestora vende cotas a preço fixo, na oferta pública ou na sobra de uma emissão, a referência não passa desse preço.

### Preço de ranking

O **preço de ranking** é o que o mercado paga pela cota hoje, sem depender de um único negócio. É a média dos preços dos últimos 20 pregões, ponderada pela quantidade negociada (cada negócio pesa pelo número de cotas que trocou de mãos). Essa média nunca sai de uma faixa de 30% para cima ou para baixo do patrimônio por cota do dia: com patrimônio por cota de R$ 100,00, o preço de ranking fica entre R$ 70,00 e R$ 130,00. Sem negócio nos 20 pregões, a cota vale o patrimônio por cota. É por esse preço que a cota conta no patrimônio de quem a tem, no ranking inclusive; o gráfico da aba **Resultado** da gestora o mostra como **Preço no ranking**.

## Emissão de cotas

O gestor pode emitir cotas novas depois da oferta pública inicial. A emissão tem três regras de preço e de prazo.

O preço é fixo: é o patrimônio por cota do dia do anúncio e não muda até o fim, mesmo que o patrimônio por cota ande. Nos 10 primeiros pregões só compra quem já é cotista, até a proporção que tinha no anúncio: com 20% das cotas numa emissão de 1.000, o direito é de 200 cotas, e comprar cotas no mercado depois do anúncio não aumenta esse direito. Nos 5 pregões seguintes, a sobra abre a todos pelo livro de ofertas, ao mesmo preço, e cada bot compra no máximo 20% da gestora. Se alguém vende cota mais barata no livro, a compra leva essas primeiro: com a cota em deságio, a emissão tende a vender menos. Ao fim dos 15 pregões, as cotas que ninguém comprou deixam de existir.

O dinheiro entra no caixa da gestora, menos a comissão dos Banqueiros de ofertas: cada oferta pública e cada emissão paga **1% do valor captado**, em partes iguais, aos jogadores com a profissão Banqueiro de ofertas, e o 1% sai do caixa da gestora, não de quem compra. Ex.: uma captação de R$ 100.000,00 deixa R$ 99.000,00 na gestora e paga R$ 1.000,00 ao Banqueiro; com dois, cada um recebe R$ 500,00. Sem Banqueiro na sala, nada é descontado.

Quem não compra não perde valor: como o preço é o patrimônio por cota do dia, o patrimônio por cota de quem ficou de fora é o mesmo antes e depois. O que diminui é a parte dele no total, e com ela o peso do voto em assembleia.

### O formador de mercado nas cotas novas

O formador de mercado também compra cotas novas. Na oferta pública inicial, ele subscreve 10% do total (o que já existe mais o que vai à venda), ao patrimônio por cota. Na emissão, ele chega no último pregão da sobra, depois dos jogadores e dos bots, e compra com o dinheiro de dois públicos de fora da sala.

**O desempenho abre a porta.** Gestora que rendeu o mesmo que o CDI ou menos nos últimos 126 pregões não vende nada a ele, mesmo com ágio. Acima do CDI, a **atratividade** dela é o maior entre o prêmio do desempenho (o dobro do que rendeu acima do CDI, até 20%) e o ágio.

O ágio que vale na emissão sai da média dos fechamentos dos 20 pregões antes do anúncio (com menos pregões, dos que houver), e por isso um dia isolado de preço alto pesa 1/20. Ex.: a cota, com patrimônio de R$ 100,00 por cota, fechou a R$ 100,00 em 19 pregões e a R$ 140,00 no último. A média é R$ 102,00, e o ágio é de 2%.

#### Os dois públicos

Cada público tem um **fator** de até 1,5, que diz o quanto a gestora o agrada:

- **Quem busca crescimento** quer pagar pouca taxa e ver o lucro guardado na gestora. O fator é 1,5 menos a média de três frações de 0 a 1: a taxa de administração dividida pelo teto da sala, a taxa de performance dividida pelo teto da sala e a parte do lucro distribuída. Com o teto em zero, a fração daquela taxa é zero. Valem as taxas e a parte em vigor no dia: a mudança anunciada conta a partir do mês em que passa a valer.
- **Quem busca renda** quer rendimento todo mês. O fator é 0,5 mais o produto de duas frações: o rendimento do período dividido pelo CDI do período (até 1) e os meses que pagaram divididos pelos meses do período. O período são os últimos 12 meses fechados desde a estreia da cota; com menos de 12, os que houver, a partir do terceiro. Antes disso o fator é 1. O rendimento do período é a soma do pago por cota sobre o patrimônio por cota de hoje. Com o CDI do período em zero, a primeira fração é 1 se a gestora pagou algo e 0 se não pagou. Parte do dinheiro desse público só entra em gestora que alavanca pouco: é o que o [dinheiro dos investidores](#o-dinheiro-dos-investidores) divide em grupos.

O dinheiro se divide pela **SELIC** (o juro básico do país) do dia. Com a SELIC em até 2% ao ano, 65% são de quem busca renda; de 14% para cima, 35%; entre as duas pontas a parte anda em linha reta, e com 8% é metade. O resto é de quem busca crescimento. A direção vem da vida real: a SELIC chegou a 2% ao ano em agosto de 2020 ([Banco Central, ata da 232ª reunião do Copom](https://www.bcb.gov.br/content/copom/atascopom/Copom232-not20200805232.pdf)), e o número de investidores com fundos imobiliários, que pagam rendimento periódico, passou de 645 mil em dezembro de 2019 para 1,17 milhão em dezembro de 2020 ([B3, Boletim Mensal de Fundos Imobiliários de dezembro de 2020](https://www.b3.com.br/data/files/F7/B1/01/2B/81707710FB5A3B67AC094EA8/Boletim%20FII%20-%20Dados%20para%20o%20Mercado%20-%20Dez20.pdf)). Os 65% e 35% são calibragem do jogo, não uma medida do mercado.

#### Quanto cada público compra

> cotas = sobra × parte do grupo no dinheiro × (atratividade × fator do público do grupo ÷ 20%, até 1)

A conta se faz para cada [grupo](#o-dinheiro-dos-investidores) que o tipo da gestora alcança; as cotas dos grupos se somam e o total é arredondado para baixo. A Conservadora alcança todos: com a atratividade vezes o fator em 20% ou mais nos dois públicos, o formador de mercado leva a sobra inteira dela. Depois disso vale o limite do dinheiro de cada grupo; com a regra desligada, os grupos compram do mesmo jeito, sem limite.

Ex.: a Aurora e a Boreal são do tipo Conservadora, renderam 5% acima do CDI e não têm ágio, então a atratividade das duas é de 10%. Cada uma tem 1.000 cotas sobrando, o teto da sala é de 2% e 20%, a SELIC está em 8% (metade do dinheiro de cada público) e o CDI do período foi de 10%.

| | Aurora | Boreal |
| --- | --- | --- |
| Taxa de administração | 2% | 0,5% |
| Taxa de performance | 20% | 0% |
| Parte do lucro distribuída | 95% | 20% |
| Meses que pagaram | 12 de 12 | 4 de 12 |
| Rendimento em 12 meses | 8% | 2% |
| Fator de quem busca crescimento | 0,52 | 1,35 |
| Fator de quem busca renda | 1,30 | 0,57 |
| Cotas compradas por quem busca crescimento | 129,2 | 337,5 |
| Cotas compradas por quem busca renda | 325,0 | 141,7 |
| **Total** | **454** | **479** |

A Boreal cobra pouco e vende 337,5 cotas a quem busca crescimento, contra 129,2 da Aurora; a Aurora paga todo mês e vende 325 a quem busca renda, contra 141,7 da Boreal. A SELIC muda qual das duas leva mais: a 2% ao ano, a Aurora vende 512 cotas e a Boreal, 420; a 14%, a Aurora vende 395 e a Boreal, 537.

O tipo de risco também pesa: com a SELIC em 8%, a mesma Aurora vende 372 cotas no tipo Ações, que alcança 75% do dinheiro de quem busca renda, e 291 no Multimercado, que alcança metade.

### O dinheiro dos investidores

O que o formador de mercado paga por cotas novas sai do **dinheiro dos investidores**: o dinheiro de quem investe de fora da sala, um só para todas as gestoras da partida e para as [ações dos bancos](bancos.md#a-ação-na-bolsa). A regra vem ligada e é uma das [regras da partida](../referencia/regras-da-partida.md#dinheiro-dos-investidores).

Esse dinheiro se divide em quatro grupos, conforme o que o investidor busca e o [tipo de risco](#tipo-de-risco) que ele aceita. Cada grupo compra só dos tipos que aceita, com a parte dele. Na tabela, o exemplo é a SELIC em 8% (metade para cada público) e R$ 100.000,00 ainda sem aplicar:

| Grupo | Aceita | Parte do dinheiro | No exemplo |
| --- | --- | --- | --- |
| Busca crescimento | qualquer tipo | a parte de quem busca crescimento | R$ 50.000,00 |
| Busca renda | qualquer tipo | metade da parte de quem busca renda | R$ 25.000,00 |
| Busca renda, até o tipo Ações | Conservadora e Ações | um quarto da parte de quem busca renda | R$ 12.500,00 |
| Busca renda, só Conservadora | Conservadora | um quarto da parte de quem busca renda | R$ 12.500,00 |

No exemplo, a Conservadora alcança R$ 100.000,00, a Ações R$ 87.500,00 e a Multimercado R$ 75.000,00. Se gestoras Multimercado gastam os R$ 75.000,00 delas, uma Conservadora ainda tem R$ 25.000,00 livres, dos dois grupos que as Multimercado não alcançam. Um grupo sem dinheiro fica sem comprar, e o que falta nele não sai dos outros. As partes são calibragem do jogo.

- **Tamanho:** R$ 2,00 para cada R$ 1,00 que as pessoas e os bots da partida aportaram: o capital inicial mais os aportes e, com profissões, o salário menos a despesa. Quem sai da partida ou é eliminado continua contando.
- **Crescimento:** a cada virada de mês, o que já entrou cresce 1/12 da soma do PIB em 4 trimestres (com o efeito do governo, quando houver) com o IPCA em 12 meses, sempre entre 0% e 15% ao ano. Ex.: PIB de 3% e IPCA de 5% somam 8% ao ano, cerca de 0,67% no mês. O aporte do próprio mês começa a crescer no mês seguinte.
- **Livre de cada grupo:** a parte do grupo no total, menos o que ele tem aplicado em cotas de gestora e em ações de banco. A divisão acompanha a SELIC do dia: o grupo cuja parte encolhe abaixo do aplicado fica sem dinheiro livre.
- **Rendimentos:** o que as gestoras pagam às cotas do formador de mercado entra no total, que os quatro grupos dividem.
- **Venda de cota:** quando um jogador ou um bot compra cota de gestora do formador de mercado, ou a gestora a recompra dele, o valor volta aos grupos que o tipo dela alcança. O que passa do que eles tinham aplicado, o lucro da venda, entra no total.
- **Compra no livro:** quando o formador de mercado compra cota de gestora de um jogador ou de um bot, o valor sai dos grupos que o tipo dela alcança. A compra acontece mesmo sem dinheiro livre: o grupo fica com mais aplicado do que tem e volta a comprar cota nova quando o dinheiro volta. Ex.: ele compra 100 cotas a R$ 100,00 e depois vende as mesmas 100 a R$ 100,00: saem R$ 10.000,00 e voltam R$ 10.000,00.
- **Falta de dinheiro:** ele compra as cotas inteiras que o dinheiro livre dos grupos alcançados paga; sem nenhum, não compra. A oferta ou a emissão segue, com o resto à venda para os jogadores e os bots.
- **Mesmo dia:** emissões que fecham juntas dividem o dinheiro livre de cada grupo na proporção do que cada uma venderia a ele. Ofertas públicas entram por ordem de chegada.
- **Fora da conta:** a oferta automática da [aquisição hostil](../referencia/tipos-de-partida.md#aquisição-hostil) não gasta esse dinheiro, e as ações de empresas estatais não o movem.

Ex.: quatro participantes com R$ 10.000,00 e R$ 500,00 por mês começam com R$ 80.000,00 de dinheiro dos investidores e, só pelos aportes, chegam a R$ 320.000,00 em 5 anos.

### Emissão dirigida

Na emissão dirigida, o dinheiro novo vem do gestor principal ou de um co-gestor, sem abrir a emissão à sala. O preço é o **maior entre o patrimônio por cota e o preço de ranking**. Ex.: com patrimônio por cota de R$ 100,00 e ranking de R$ 120,00, a cota sai a R$ 120,00; com ranking de R$ 90,00, sai a R$ 100,00. Como ninguém entra abaixo do patrimônio por cota, quem já tem cota não perde valor.

O dinheiro quita primeiro a taxa que a gestora deve ao gestor ("taxa a pagar") e o resto vai para o caixa. Ex.: R$ 110.440,00 numa gestora com R$ 18.420,00 de taxa a pagar: R$ 18.420,00 quitam a taxa e R$ 92.020,00 ficam no caixa.

O teto de cotas novas é o total que já existe (com 10.000 cotas, até 10.000 novas). Na partida de [aquisição hostil](../referencia/tipos-de-partida.md#aquisição-hostil), o gestor principal e os co-gestores, somados, não passam da fatia que a regra de mínimo de cotas no mercado permite.

## Recompra

Na recompra, a gestora põe uma ordem de compra das próprias cotas no livro, paga com o caixa dela, e as cotas compradas deixam de existir. O efeito depende do preço pago.

Com **deságio**, o patrimônio por cota de quem ficou sobe. Ex.: com patrimônio de R$ 1.000.000 e 10.000 cotas (R$ 100,00 cada), recomprar 1.000 cotas a R$ 90,00 gasta R$ 90.000,00; sobram R$ 910.000,00 para 9.000 cotas, ou R$ 101,11 por cota.

Com **ágio**, o patrimônio por cota de quem ficou cai, e o **custo do ágio** é o quanto a gestora pagou acima do valor justo: quantidade x (preço máximo - patrimônio por cota). Ex.: recomprar 1.000 cotas a R$ 110,00, com patrimônio por cota de R$ 100,00, custa R$ 10.000,00 de ágio. Esse valor sai do patrimônio dos cotistas que ficam.

A gestora não compra cotas do próprio gestor, porque negócio entre contas do mesmo dono não existe. Emissão e recompra não correm juntas: enquanto uma está aberta, a outra espera.

## Rendimento mensal

No último pregão do mês, a gestora apura o **lucro realizado**: dividendos recebidos, mais juros da renda fixa resgatada, mais o ganho nas vendas e recompras de ações, menos o custo das [operações alavancadas](#operações-alavancadas) (aluguel, juro de margem e dividendo pago por quem está vendido), menos as taxas pagas ao gestor. A valorização do que segue na carteira fica na cota e não entra na conta. O gestor escolhe a **parte distribuída** desse lucro, e o rendimento é pago no primeiro pregão do mês seguinte, saindo do caixa da gestora.

O valor por cota é a parte distribuída do lucro dividida por **todas** as cotas em circulação, e é o mesmo para todos os cotistas. O formador de mercado é um cotista como os outros: recebe pelas cotas que tem, e esse dinheiro fica no caixa dele. A parte que não se distribui fica no patrimônio da gestora.

Ex.: lucro realizado de R$ 100.000, 50% distribuído e 10.000 cotas: R$ 50.000 viram rendimento, R$ 5,00 por cota. Quem tem 200 cotas recebe R$ 1.000,00; o formador de mercado, com 9.000 cotas, recebe R$ 45.000,00, e o cotista de fora recebe só a fatia dele.

Quando o caixa não cobre o rendimento, a gestora vende renda fixa de liquidez diária para cobrir. Se ainda faltar, o valor por cota é o caixa dividido por todas as cotas, e o que faltou não é devido nos meses seguintes.

## As cotas nas regras dos bots

Quem usa uma [regra de escolha de ações](../referencia/catalogo-de-estrategias.md#cotas-de-gestoras-nas-regras), seja bot ou jogador no automático, também escolhe cotas. Duas coisas que o gestor controla pesam:

- **Distribuir:** a regra Mais proventos compara o rendimento pago por cota em 12 meses, sobre o preço, com os dividendos das ações. Ex.: R$ 12 pagos numa cota de R$ 100 são 12%, acima de uma ação que pagou 4%. A cota precisa de 12 meses de mercado.
- **Negociar:** a cota nova entra depois de 60 pregões e só se a posição couber em 5 pregões do volume médio dela. Cota que quase não troca de mãos fica de fora, qualquer que seja o rendimento.

O rendimento conta uma vez no caixa de quem tem a cota e aparece como provento de 12 meses na Carteira e na página do ativo.

## Taxas

As duas taxas incidem sobre o patrimônio inteiro, as cotas do formador de mercado inclusive. O limite que o anfitrião da sala permite é, por padrão, 2% ao ano para a administração e 20% para a performance.

A **taxa de administração** é cobrada todo mês: taxa anual / 12 x patrimônio por cota x todas as cotas, arredondada para baixo no centavo. Ex.: 2% ao ano, patrimônio por cota de R$ 120,00 e 10.000 cotas: 0,02 / 12 x 120 x 10.000 = R$ 2.000,00 por mês. O que o caixa não alcança vira **taxa a pagar**, uma dívida da gestora com o gestor.

A **taxa de performance** é cobrada a cada semestre, e só sobre o que a gestora rendeu **acima do CDI** (a taxa de juros de referência da renda fixa, que é a régua do que dá para ganhar sem risco). O cálculo segue três passos:

1. O retorno total por cota é o patrimônio por cota mais o que os rendimentos já tiraram da cota. Por isso, distribuir mais ou menos lucro não muda a taxa.
2. A **linha d'água** é a **marca d'água** (o retorno total por cota logo depois da última cobrança) corrigida pelo CDI acumulado desde então.
3. A taxa é a alíquota x o quanto o retorno total passou da linha d'água x todas as cotas.

Ex.: a marca d'água é R$ 100,00 e o CDI acumulou 6% no semestre, então a linha d'água é R$ 106,00. O retorno total por cota chegou a R$ 112,00: passou R$ 6,00. Com 20% de alíquota e 10.000 cotas, a taxa é 0,20 x 6 x 10.000 = R$ 12.000,00. Depois da cobrança, a marca d'água passa a ser o retorno por cota já descontada a taxa (R$ 110,80). Quem rendeu menos que o CDI não paga performance, e a marca d'água só muda quando há cobrança.

## Operações alavancadas

O gestor principal e os co-gestores podem [vender a descoberto e comprar com margem](../referencia/tipos-de-ordem.md#venda-a-descoberto-e-compra-com-margem) pela boleta, com o dinheiro da gestora. A garantia, os custos, a chamada de margem e o corte são os da conta pessoal, e o alvo com proteção na ordem de entrada também vale. A estratégia automática e o Fundo Soberano não abrem essas operações.

### Tipo de risco

Cada gestora tem um **tipo**, que limita quanto do dinheiro dela pode ficar preso em operações alavancadas. O tipo é escolhido na fundação, durante a partida ou na preparação do lobby, e o padrão é Conservadora.

| Tipo | Dinheiro da gestora preso em operações | Alcança do dinheiro de quem busca renda | Classe na regra dos fundos |
| --- | --- | --- | --- |
| Conservadora | até 20% do patrimônio | todo | Renda Fixa |
| Ações | até 40% do patrimônio | 75% | Cambial e Ações |
| Multimercado | até 70% do patrimônio | metade | Multimercado |

Poder alavancar mais tem um custo: parte de quem busca renda quer dinheiro previsível e só compra gestora que alavanca pouco. A gestora que alcança menos [dinheiro dos investidores](#o-dinheiro-dos-investidores) vende menos cotas ao formador de mercado na sobra das emissões e tem menos dinheiro livre para ele comprar na oferta. Vale o tipo do dia, com ou sem operação aberta. As frações são calibragem do jogo.

O jogo mede o **dinheiro da gestora preso em operações** pela parte própria posta em cada operação aberta, que é 50% do valor alavancado na abertura: o complemento na venda a descoberto e a metade paga pela gestora na compra com margem. A conta é sobre o patrimônio líquido de agora. A oscilação do preço não muda o valor preso, mas muda o patrimônio, e com ele o limite em reais. Na compra com margem, o que uma venda parcial abate do empréstimo sai do valor preso, e o juro que se soma ao empréstimo entra nele. As ordens alavancadas pendentes já contam.

Ex.: uma gestora do tipo Ações com R$ 1.000.000 de patrimônio prende até R$ 400.000, o que sustenta operações de até R$ 800.000, ou 0,8 vez o patrimônio. No Multimercado, com 70%, são até 1,4 vez. Se o patrimônio cai para R$ 700.000, o limite do tipo Ações passa a R$ 280.000: o que está aberto continua aberto, e nada novo abre enquanto o valor preso não couber no limite.

A regra real limita a **margem bruta**, que é a soma das coberturas e das garantias que o fundo entrega, requeridas e potenciais: o art. 73 fala da garantia. Na venda a descoberto, o jogo conta só o complemento pago pela gestora, e o valor da venda, que também fica na garantia, fica fora do limite.

### Quem abre e quando

- Para abrir uma operação alavancada, o gestor principal e os co-gestores precisam ter juntos pelo menos **10% das cotas**. Ex.: numa gestora com 10.000 cotas, 1.000.
- Reduzir, recomprar e encerrar são sempre livres, inclusive abaixo dos 10% ou acima do limite.
- A ordem que passa do limite é recusada com a conta na mensagem. A ordem a mercado que encontra um preço pior no caminho executa até onde o limite alcança, e a sobra é cancelada.
- A ordem pendente é conferida de novo na hora de executar. Se deixou de caber, ela sai do livro com o motivo.

### Custo, chamada e corte

O aluguel, o juro de margem e o dividendo pago por quem está vendido correm por pregão também nas contas de gestora, inclusive na que ainda não abriu a oferta. Eles saem do patrimônio e diminuem o [lucro realizado](#rendimento-mensal) do mês. Quando a parte própria numa operação fecha o pregão abaixo de 30% do valor dela, o aviso e a pendência chegam a todos que operam a carteira. Na abertura seguinte, o simulador encerra a operação que continuar abaixo.

### Mudar o tipo

Antes de a cota ser negociada no mercado, o gestor principal muda o tipo na hora. Depois, toda mudança vai à [assembleia](#assembleias), também a que diminui o limite. Uma operação aberta acima do limite novo continua aberta.

## Quebra

A conta é o patrimônio líquido: o caixa (inclusive o reservado em ordens), as ações, as cotas e a renda fixa, menos o que a gestora deve. Com ele abaixo de zero, ou zerado com cotas em circulação, a gestora quebra no fechamento do pregão ou na virada do mês, antes da taxa, do rendimento e das votações do dia. Qualquer dívida maior que os ativos conta, com ou sem alavancagem: uma taxa a pagar que a carteira não cobre, por exemplo.

A cota da quebrada passa a valer zero na carteira de quem a tinha, outras gestoras inclusive. A que fica sem patrimônio por isso quebra junto, no mesmo fechamento.

A baixa da dívida fica na conta da gestora: ela não vira inadimplência nem mexe na nota de crédito de quem a geria. A sigla continua ocupada até o fim da partida.

## Assembleias

Há quatro pautas que vão a voto. Em todas, o peso do voto é o número de cotas, a votação dura 5 pregões e vence quem tem **mais cotas a favor que contra**: empate mantém tudo como está.

**Troca de gestor.** Convoca quem tem 10% das cotas ou mais, indicando quem assume (ele mesmo ou um aliado jogador). Se o indicado é um aliado, ele tem 5 pregões para aceitar; recusa, silêncio ou cancelamento encerram o convite, sem contar no intervalo entre assembleias. O convocador começa a favor; o gestor não vota e as cotas dele contam contra; os co-gestores votam como qualquer cotista; quem não votou, os bots e o formador de mercado abstêm. Cada gestora tem no máximo uma assembleia de troca a cada 3 meses. O gestor afastado vira cotista comum, perde a operação e as taxas futuras, e só funda outra gestora depois de 6 meses.

**Aumento de taxa.** Só o gestor principal propõe, e só quando alguma taxa sobe: baixar vale sem votação. O gestor e os co-gestores não votam. Os bots cotistas e o formador de mercado votam todos juntos, com todas as suas cotas: a favor se a gestora rendeu mais que o CDI nos últimos 126 pregões (cerca de 6 meses), contra se rendeu igual ou menos. Esse voto acompanha o desempenho até o fechamento. A taxa nova vale a partir do mês seguinte.

**Troca de tipo de risco.** Só o gestor principal propõe, depois que a cota vai ao mercado. A votação segue a do aumento de taxa: o gestor e os co-gestores não votam, e os bots cotistas e o formador de mercado votam juntos pelo desempenho contra o CDI. Aprovado, o [tipo novo](#tipo-de-risco) vale no fechamento do resultado.

**Fusão.** Só o gestor principal das duas gestoras propõe. Uma delas **incorpora** a outra (a incorporada deixa o mercado, e tudo o que ela tem passa à incorporadora). A proposta abre nas duas assembleias no mesmo dia, o proponente já vota a favor nas duas, e as duas fecham no mesmo pregão. O gestor e os co-gestores votam como qualquer cotista; bots e formador de mercado abstêm. A fusão só passa se **as duas aprovam**. Uma operação alavancada aberta, ou uma ordem alavancada pendente, em qualquer das duas impede a proposta: encerre antes, para a dívida de uma não se misturar com a carteira da outra. Enquanto a fusão está em votação, nenhuma das duas abre operação alavancada.

A troca de cotas segue o patrimônio por cota de cada lado: a razão de troca é o patrimônio por cota da incorporada dividido pelo da incorporadora, calculado no dia da aprovação. Ex.: incorporada a R$ 50,00 e incorporadora a R$ 100,00 dão razão 0,5, e 2 cotas da primeira viram 1 da segunda. Só entram cotas inteiras: o que não fecha uma cota vem em dinheiro. Ex.: 5 cotas a R$ 50,00 valem R$ 250,00 e rendem 2 cotas a R$ 100,00 (R$ 200,00), com R$ 50,00 pagos em dinheiro.

Quem votou contra na incorporada pode sair, vendendo as cotas ao patrimônio por cota do dia. O caixa da incorporada paga primeiro e a incorporadora completa o que faltar. Se o caixa das duas, somado à renda fixa de liquidez diária que a cobertura venderia, não paga todas as saídas, a fusão não acontece, e o placar mostra quanto faltou. Quando uma gestora tem cotas da outra na carteira, a fusão as cancela, uma de cada lado.

## Valores em vigor

| Regra | Valor |
| --- | --- |
| Cotas para convocar a troca de gestor | 10% do total |
| Votação de cada assembleia | 5 pregões |
| Convite a um aliado para a troca de gestor | 5 pregões |
| Intervalo entre assembleias de troca de gestor | 3 meses |
| Espera para fundar de novo depois de afastado | 6 meses |
| Desempenho que decide o voto automático do aumento de taxa e da troca de tipo | 126 pregões |
| Convite de co-gestor e oferta da emissão dirigida | 7 dias |
| Co-gestores por gestora | até 3 |
| Preferência da emissão, e depois a sobra | 10 e 5 pregões |
| Janela e faixa do preço de ranking | 20 pregões, 30% do patrimônio por cota |
| Comissão do Banqueiro de ofertas | 1% do captado |
| Dinheiro da gestora preso em operações | 20%, 40% ou 70% do patrimônio, conforme o tipo |
| Dinheiro de quem busca renda que a gestora alcança | todo, 75% ou metade, conforme o tipo |
| Cotas dos gestores para abrir operação alavancada | 10% do total |

## Referências

Conferidas em 23/12/2026. As gestoras do jogo juntam ideias de fundos e de companhias abertas, com regras e prazos próprios.

- Comissão de Valores Mobiliários. *Resolução CVM 175*, Anexo Normativo I, art. 28. [Texto](https://www.legisweb.com.br/legislacao/?id=440511), na reprodução do portal LegisWeb. A taxa de performance dos fundos e a "cota base", que o mercado chama de linha d'água. No jogo, a linha d'água é corrigida pelo CDI.
- Comissão de Valores Mobiliários. *Resolução CVM 175*, arts. 50 e 70. [Texto](https://www.legisweb.com.br/legislacao/?id=440511). A assembleia de cotistas decide as mudanças no regulamento, a troca de quem administra ou gere o fundo e a fusão.
- Comissão de Valores Mobiliários. *Resolução CVM 175*, Anexo Normativo I, art. 73. [Texto](https://conteudo.cvm.gov.br/export/sites/cvm/legislacao/resolucoes/anexos/100/resol175consolid_Anexo01.pdf), conferido em 24/12/2026. A margem bruta da classe de Renda Fixa vai até 20% do patrimônio líquido, a Cambial e a de Ações até 40% e a Multimercado até 70%, e o regulamento pode fixar menos. No jogo, os três limites valem para o dinheiro da gestora preso em operações.
- Brasil. *Lei 8.668/1993*, art. 10. [Planalto](https://www.planalto.gov.br/ccivil_03/leis/l8668.htm). O fundo imobiliário distribui no mínimo 95% do lucro, apurado a cada semestre. No jogo, o gestor escolhe a parte distribuída e o pagamento é mensal.
- Brasil. *Lei 6.404/1976* (Lei das S.A.), art. 171. [Planalto](https://www.planalto.gov.br/ccivil_03/leis/l6404consol.htm). O acionista tem preferência para comprar as ações novas, com prazo de pelo menos 30 dias. No jogo, a preferência da cota dura 10 pregões.
