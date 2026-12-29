---
description: Como o Congresso vota cada medida, o que move a aprovação do governo, o impeachment, a base e as emendas, e o que o presidente ganha.
---

# Congresso, aprovação e impeachment

Quem governa precisa de duas coisas: votos no Congresso para as medidas valerem e aprovação dos eleitores para não cair. Esta página explica as duas contas, o que acontece no impeachment e o que o cargo paga. Para usar as telas, veja o guia do [Governo](../como-usar/governo.md); o que cada medida faz com a economia está em [Medidas e economia](./governo-medidas-e-economia.md).

## O Congresso

A casa tem 101 cadeiras. Ela vota todas as medidas da fila no último dia útil de cada mês. Uma medida precisa de 51 votos Sim para passar; um pedido de impeachment precisa de 68, dois terços da casa. Se a medida for aprovada, ela passa a valer 90 dias depois da votação. Se for rejeitada, nada muda e o presidente pode propor de novo. Todos os jogadores recebem aviso da votação e de quando a medida passa a valer.

![A aba Congresso, com as 101 cadeiras, as bancadas e a medida a caminho](/demo/screens/government-congress.png)

### Como cada bancada vota

Cada partido com cadeiras forma uma bancada, e a bancada tem uma orientação, Sim ou Não. O líder do partido pode orientar a bancada em cada votação, até o dia da votação; numa federação, quem orienta é o líder do partido com mais cadeiras. Sem orientação do líder, a bancada segue:

- Sim, se for a bancada do partido que propôs a medida ou a de um partido com acordo de apoio com o governo (o acordo orienta Sim em tudo o que o governo propõe). Para o líder do partido que propôs, propor já vale como orientar Sim: a votação não fica pendente, e ele pode trocar para Não.
- A orientação padrão do partido, nos demais casos: uma lista de Sim ou Não para cada valor que a medida pode puxar (por exemplo, mercado livre ou justiça social). A medida vale pelo valor que ela mais avança, e Não se ela não puxa nenhum. Os partidos do computador seguem as bandeiras deles.

Nem todo deputado obedece. Cada bancada tem eleitores com opiniões sobre a medida, e quanto mais a orientação contraria o que esses eleitores querem, maior a chance de cada deputado votar contra o líder. Essa chance nunca passa de 1 em 3. Ex.: numa bancada de 15 deputados cujos eleitores rejeitam por completo a medida que o líder orientou Sim, devem votar Não cerca de 5 (um terço de 15); no dia podem ser mais ou menos. Se os eleitores só se incomodam um pouco, a fatia é proporcionalmente menor. O sorteio de quem desobedece é feito deputado a deputado, e a mesma partida sempre sorteia igual.

Por isso a tela mostra o placar provável em faixa e a chance de passar. A faixa vai do Sim com os deputados que devem desobedecer votando contra até o Sim sem nenhum desobediente; é o provável, não uma garantia. A chance se lê assim: 80% quer dizer que, em 80 de cada 100 votações como essa, a medida passa e, nas outras 20, cai. Perto das pontas a tela diz “mais de 99%” e “menos de 1%”; com o resultado certo, a votação aberta diz só “Passa” ou “Cai” e a fila mostra 100% ou 0%.

A aprovação do governo não decide o voto de cada medida. Ela pesa de outro jeito: governo fraco encarece o apoio da base e, abaixo de 25, abre o caminho do impeachment.

## A aprovação

A aprovação é quantos eleitores, em cada 100, aprovam o governo. O jogo guarda a satisfação de cada um dos seis grupos de eleitores (os mesmos da [eleição](./governo-eleicao.md)) e a aprovação geral é a média das seis, pesada pelo tamanho de cada grupo e arredondada. Ela só existe enquanto um jogador governa.

### A satisfação anda um terço do caminho por mês

Na posse, cada grupo começa com a satisfação igual à fatia dos votos válidos que deu ao presidente no turno que decidiu a eleição: quem ganhou com 54% entre os aposentados começa com 54 neles. Depois, a cada fechamento de mês (no dia da votação do Congresso), a satisfação de cada grupo anda um terço do caminho até um alvo. Ex.: satisfação 40 e alvo 70 vão a 50 no primeiro fechamento, depois a 57 e a 61. Por isso uma mudança brusca na economia aparece na aprovação aos poucos.

Acima de 55, o grupo aprova o mês e o apoio ao partido do presidente sobe nele; abaixo de 45, reprova e a rejeição sobe; entre 45 e 55, nada muda.

### De onde vem o alvo

O alvo de cada grupo parte de 50 e soma ou tira pontos de cinco leituras da economia e das medidas em vigor, sempre entre 0 e 100. Cada grupo pesa cada leitura de um jeito, pelo que importa para a vida dele.

| Leitura | Neutro | Como pesa | Quem mais sente |
| --- | --- | --- | --- |
| Inflação em 12 meses | meta do ano mais 1,5 ponto | pontos por ponto percentual de distância; lado bom com teto de 5, lado ruim com 5 inteiros e o que passa pela metade | Aposentados e quem depende de auxílio (peso 4); trabalhadores com carteira (3,5) |
| Juro real (Selic menos IPCA) | faixa de 2% a 7% | por ponto fora da faixa, até 6 pontos fora e o excesso pela metade | Abaixo de 2%: investidores e aposentados (1,5). Acima de 7%: empreendedores (2) e trabalhadores (1,5) |
| Bolsa em 12 meses | alta de 5% | por passo de 10%, até 3 passos e o excesso do lado ruim pela metade | Investidores (8), empreendedores (4) |
| Desemprego | 9% | por ponto percentual, até 4 para cada lado | Trabalhadores e quem depende de auxílio (1) |
| Prêmio de risco dos títulos novos | zero | por ponto percentual, até 6 | Investidores (2), aposentados (1) |

Exemplos, com meta de 3%. Inflação de 6%: a distância é 3 + 1,5 − 6 = −1,5 ponto, e os aposentados perdem 4 × 1,5 = 6 pontos no alvo, enquanto os investidores perdem 2 × 1,5 = 3. Bolsa com alta de 25% em 12 meses: são (25% − 5%) ÷ 10% = 2 passos, e os investidores ganham 8 × 2 = 16 pontos. Desemprego de 11%: 2 pontos acima do neutro, e os trabalhadores perdem 2. Inflação muito alta, juro real fora da faixa e bolsa em queda têm um limite de punição cheia, e do limite em diante cada ponto a mais tira com metade do peso, para a catástrofe pesar mais que uma crise comum. Ex.: com a meta em 3%, a inflação de 12% está 7,5 pontos acima do neutro (3 + 1,5): os 5 primeiros pesam inteiros e os 2,5 que passam pesam como 1,25.

### As medidas e o favorecimento

Cada medida aprovada pesa no alvo de cada grupo desde o dia em que passa a valer: 6 pontos multiplicados pela reação do grupo à medida (positiva se o grupo gosta, negativa se não gosta). O efeito começa cheio e cai pela metade a cada 6 meses. Ex.: uma medida que um grupo recebe com reação +1 soma 6 pontos ao alvo dele no dia em que vale, 3 pontos seis meses depois e 1,5 depois de um ano. A prévia da medida mostra, antes de propor, o que cada grupo sente. Rebatizar um programa tira 2 pontos do alvo de todos os grupos, com a mesma meia-vida.

Apontar uma obra para um setor em que o próprio presidente tem ações custa 6 pontos multiplicados pela fatia da carteira dele naquele setor, igual em todos os grupos, enquanto a obra valer. Ex.: com 40% da carteira em Energia, uma obra em Energia tira 6 × 0,4 = 2,4 pontos.

A obra proposta por um [ministro](#ministério) conta também as ações dele: vale a maior fatia entre a do presidente e a do ministro. A fatia do presidente é a do dia da proposta, com a carteira congelada. A carteira do ministro segue livre, e a fatia dele é lida de novo a cada conta, enquanto ele estiver no cargo. Ex.: o ministro com 50% em Energia aponta uma obra para Energia e o governo perde 6 × 0,5 = 3 pontos; se ele vende até ficar com 20%, a perda cai para 1,2.

## O impeachment

O impeachment começa com um pedido, que a casa vota no próximo dia de votação. O pedido abre sozinho quando a aprovação fecha 6 meses seguidos abaixo de 25%; a contagem só vale depois dos 12 primeiros meses de mandato, e a partir do primeiro mês abaixo do piso o presidente recebe um aviso. O governo do computador, que assume com o impeachment sem vice ou quando o computador vence a eleição, fica até o fim do mandato: para ele o piso não conta, e a tela mostra "não conta" no lugar do contador.

O pedido também pode ser aberto antes, pelo líder de um partido com pelo menos uma cadeira, que não seja o do presidente. Isso só vale enquanto a aprovação está abaixo de 25%, com um pedido aberto por vez e um pedido por partido em cada mandato. O pedido sai em manchete para a sala toda e em aviso ao presidente. Se a casa rejeitar, o partido de quem pediu ganha 5 pontos de rejeição entre os grupos que ainda aprovam o presidente, numa escala de 0 a 100; a tela explica isso antes de confirmar.

### Como a casa vota o impeachment

A votação segue a mesma conta das medidas, com 68 votos Sim para derrubar. O partido do presidente (e a federação que ele lidera) orienta Não. Nas demais bancadas, a orientação padrão é Sim quando a satisfação com o governo dos eleitores da bancada está abaixo de 25, e Não quando está acima; o líder pode mudar a orientação. O acordo de base não manda orientar Não no impeachment: a proteção do presidente é o humor dos eleitores de cada bancada, e o líder só protege quem quiser. Ex.: uma bancada cujos eleitores têm satisfação 30 com o governo orienta Não por padrão; com satisfação 20, orienta Sim. Quanto mais eleitores descontentes na casa, mais perto o pedido chega dos 68.

### Quem assume

Com o pedido aprovado, o presidente sofre o impeachment. Quem assume é o vice, se ainda estiver na partida, e governa até o fim do mandato. Sem vice, assume o partido do computador com mais cadeiras na casa, que governa até o fim do mandato propondo medidas pelos grupos de eleitores dele. A carteira de quem saiu volta a operar, e o impeachment perde o legado (veja abaixo). O efeito no capital político do partido está em [O capital político](./governo-eleicao.md#o-capital-político).

## A carteira do presidente

Enquanto governa, o presidente não compra nem vende: a carteira fica congelada até o fim do mandato, e a boleta mostra o aviso. A única conta em que ele opera é a do [Fundo Soberano](./governo-medidas-e-economia.md#o-fundo-soberano). A carteira é pública: todos os jogadores veem os ativos que o presidente tem e a fatia de cada um, para que ninguém governe em causa própria sem a sala saber. A prévia de uma medida setorial também mostra quanto cada jogador tem naquele setor.

Com a expansão [Banco](../como-usar/bancos.md), o banco do presidente fica no automático até o fim do mandato. Ele segue com o último plano: capta, empresta, cobra e paga a parte do lucro como estava. As três alavancas (captação, crédito e retirada do lucro) e o aporte ficam travados. As decisões voltam no dia seguinte ao fim do mandato, ou no impeachment.

## O que o presidente ganha

Governar paga de quatro jeitos.

### Salário

No lugar da renda da profissão, o presidente recebe 3 vezes o salário da partida por mês, e essa renda não cai por imprevisto. Ex.: numa partida com salário de R$ 8.000, ele recebe R$ 24.000 por mês. O dinheiro entra no caixa e fica lá, porque a carteira está congelada.

### Legado

Cada mês fechado do governo soma ao legado 5% de um salário por ponto de aprovação acima de 40:

| Aprovação do mês | Legado somado no mês | Com salário de R$ 8.000 |
| --- | --- | --- |
| 40 ou menos | 0 | R$ 0 |
| 60 | (60 − 40) × 5% = 1 salário | R$ 8.000 |
| 80 | (80 − 40) × 5% = 2 salários | R$ 16.000 |

O legado é pago inteiro, pelo salário da partida do dia, quando o mandato termina normalmente, inclusive o primeiro mandato de quem se reelege. Ex.: 48 meses com aprovação 60 rendem 48 salários, R$ 384.000 com salário de R$ 8.000. O impeachment perde o legado inteiro, e por isso a base que protege o presidente vale dinheiro.

### Obra com endereço

A medida de obras públicas aceita um setor (e um segmento) como endereço. As ações do alvo sobem enquanto a obra direcionada vale:

- A alta cheia é 2,5 vezes o tamanho das obras em % do PIB, até +7,5%. Ex.: obras de 0,7% do PIB dão +1,75%; de 1,2%, +3%; de 3% ou mais, +7,5%.
- A alta sobe em linha reta por 6 meses a partir do dia em que a obra passa a valer. Ex.: uma alta de +3% está em +1,5% no 3º mês e em +3% do 6º em diante.
- Se uma obra nova apontar para outro setor (ou para nenhum), o setor antigo perde a alta no mesmo dia.

A alta vale para todo mundo que tem ações do setor, e a sala vê o endereço na manchete da proposta. A intensidade do governo multiplica essa alta ([A intensidade do governo](./governo-medidas-e-economia.md#a-intensidade-do-governo)).

### Favorecimento

Apontar a obra para um setor em que o próprio presidente tem ações custa aprovação, como descrito em [As medidas e o favorecimento](#as-medidas-e-o-favorecimento). A fatia é medida no dia da proposta, sobre a carteira inteira (ações e caixa). A prévia da medida mostra a alta e o custo antes de propor, e a manchete diz a fatia do presidente no setor.

## A base do governo e as emendas

O presidente monta a base propondo um acordo a um partido com bancada: o governo paga uma emenda todo mês e, em troca, o líder do partido orienta Sim em tudo o que o governo propuser (parte da bancada ainda pode desobedecer, como em qualquer votação). A emenda custa 0,005% do PIB por ano por cadeira (a UPR, o centrão, cobra uma vez e meia), entra no gasto do governo. Ex.: uma bancada de 20 cadeiras custa 20 × 0,005% = 0,1% do PIB por ano. O acordo vale até o fim do mandato.

O partido de jogador tem 15 dias para responder, e o partido do computador aceita quando tem ao menos 2 das 3 bandeiras em comum com o governo. Depois de uma recusa, nova proposta ao mesmo partido só em 30 dias. Com o governo fraco (aprovação abaixo de 35), a bancada passa a cobrar 50% a mais do que já recebe, uma vez por queda: ela só cobra de novo depois que a aprovação fecha um mês acima de 45.

O partido que entra na base ganha duas coisas, e o partido de jogador pode ganhar também um [ministério](#ministério).

### Apoio

O acordo soma cerca de 1 ponto de apoio por mês ao aliado no grupo de eleitores em que ele é mais forte, e menos nos outros, na proporção da força dele em cada um. Pela conta de [Como a verba vira votos](./governo-eleicao.md#como-a-verba-vira-votos), 1 ponto num mês custaria (1 × 64)² = R$ 4.096 de verba de campanha. O apoio cai pela metade em 3 meses, como o do mandato, então 12 meses seguidos de acordo deixam cerca de 4,5 pontos, e não 12. Nenhum dinheiro entra no caixa do partido: a tela mostra o valor para dar o tamanho do ganho.

### Emenda com endereço

Ao aceitar, o líder aliado escolhe um setor (e um segmento) para a emenda, e as ações dele sobem enquanto o acordo vale:

- A alta cheia é 30 vezes o tamanho da emenda em % do PIB por ano, até +6%. Ex.: uma bancada de 20 cadeiras custa 0,1% do PIB por ano e dá +3%; de 40 cadeiras ou mais, +6%.
- A alta sobe em linha reta por 6 meses desde o começo do acordo e cai de uma vez quando o acordo acaba ou é rompido. A renovação mantém a alta já alcançada.
- O partido do computador escolhe sempre o mesmo setor, e a prévia do acordo mostra qual antes de o presidente propor.

### Ministério

O presidente pode incluir no acordo uma de 4 pastas, só para partido de jogador: o partido do computador aceita o acordo sem pasta. O líder aliado vira o ministro e é o único que propõe as medidas dela, pelos mesmos passos, limites, fila e votação de qualquer medida.

| Pasta | Medidas |
| --- | --- |
| Infraestrutura | Obras |
| Desenvolvimento Social | Auxílio |
| Gestão | Custeio e reajuste dos servidores |
| Previdência | Reajuste das aposentadorias |

Cada partido leva no máximo uma pasta, e o governo tem no máximo duas entregues ou oferecidas ao mesmo tempo. A pasta volta ao presidente quando o acordo acaba, quando ele demite o ministro ou quando o ministro entrega o cargo. Na demissão, o partido segue na base e o partido do presidente soma 4 pontos de rejeição nos grupos de eleitores do aliado, metade dos 8 de um rompimento. A entrega do cargo não soma rejeição. A medida que já está na fila continua lá e é votada.

Na vitória política, o ministro leva 15% dos pontos de presidência de cada mês que fecha no cargo ([O capital político](./governo-eleicao.md#o-capital-político)).

### Romper o acordo

Romper custa caro para quem rompe: se o aliado sai ou orienta Não numa medida, os grupos do governo somam 8 pontos de rejeição ao aliado; se o governo para de pagar, os grupos do aliado somam rejeição ao partido do presidente.

### O teto por setor

A isenção de imposto do setor (+10%), a obra e as emendas se somam, mas a alta total de um setor nunca passa de +20%. Ex.: isenção (+10%), obra (+7,5%) e emenda (+6%) no mesmo setor dariam +23,5% e ficam em +20%.
