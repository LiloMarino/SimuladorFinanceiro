---
description: Os cinco tipos de partida (Clássica, Corrida à meta, Viver de renda, Política e Aquisição hostil), como cada um termina e quem vence, e o critério de vitória da Clássica.
---

# Tipos de partida

O tipo de partida define como a partida se decide: na data final, pelo critério de vitória, ou quando alguém chega a uma meta de patrimônio, a uma maioria política ou ao fim de uma disputa por gestoras. O host escolhe o tipo na janela de [regras da partida](./regras-da-partida.md#tipo-de-partida), antes de começar, e a escolha fica gravada na simulação.

| Tipo | Como termina | Quem vence | Equipes |
| --- | --- | --- | --- |
| Clássica | Na data final | Pelo critério de vitória | Sim |
| Corrida à meta | Quando alguém chega à meta, ou na data final | Quem chega primeiro, ou o mais perto | Sim |
| Viver de renda | Quando alguém chega à meta, ou na data final | Quem chega primeiro, ou o mais perto | Sim |
| Política | Na data final | O partido com mais capital político | Não |
| Aquisição hostil | Quando resta um jogador, ou na data final | O último de pé, ou o maior patrimônio | Sim, a equipe é a gestora |

Viver de renda, Política e Aquisição hostil só se escolhem com a expansão correspondente ligada: Vida e profissão, Governo & Política e Gestoras.

## Clássica

É o jogo de sempre: a partida vai até a data final, e quem vence é decidido pelo [critério de vitória](#critério-de-vitória). Esse critério só existe na Clássica; nos outros tipos, a vitória vem da meta ou da disputa própria do tipo.

## Corrida à meta

Vence quem chega primeiro a um patrimônio-alvo, a meta. O host escolhe a meta com atalhos de 5×, 10× e 20× o saldo inicial, e o padrão é 10×. Com saldo inicial de R$ 10.000 e meta de 10×, a meta é R$ 100.000. A meta precisa ser maior que o saldo inicial.

A partida termina sozinha no dia em que alguém chega à meta, e esse dia é processado inteiro antes de a partida acabar. Se dois jogadores chegam no mesmo dia, vence o maior patrimônio. Se ninguém chega até a data final, vence quem ficou mais perto, ou seja, quem tem o maior percentual da meta (patrimônio ÷ meta). Com meta de R$ 100.000 e patrimônio de R$ 62.000, o jogador está em 62% e faltam R$ 38.000.

Em equipes, conta a média do patrimônio dos membros: a equipe chega à meta quando a média chega. O aporte mensal continua valendo; com a expansão [Vida e profissão](./regras-da-partida.md#vida-e-profissão), o salário menos a despesa toma o lugar dele.

Na barra do topo aparece a trilha da corrida, com um marcador por jogador (ou um escudo por equipe) e o seu percentual. Clicar nela abre a lista. A página [Meta](../como-usar/meta.md) mostra o seu progresso e a corrida de todos.

A meta não acompanha a inflação: ela é um valor em reais do dia em que a partida começa, mesmo com a correção pelo IPCA ligada.

## Viver de renda

É uma corrida à meta em que a meta é a independência financeira: ter um patrimônio que paga a despesa do ano retirando só uma fração dele por ano. O tipo exige a expansão [Vida e profissão](./regras-da-partida.md#vida-e-profissão), em que o host define o salário e a despesa mensais, e o campo de aporte some.

A meta é

> meta = 12 × despesa mensal ÷ taxa de retirada

A taxa de retirada é a porcentagem do patrimônio que se tira por ano. O padrão é 4%, e o campo aceita de 1% a 10%. Com despesa de R$ 5.000 por mês (R$ 60.000 por ano) e taxa de 4%, a meta é R$ 1.500.000, ou 25 vezes a despesa anual. Com taxa de 3%, a meta sobe para R$ 2.000.000 (cerca de 33 vezes). Taxa menor deixa a meta maior e mais segura.

:::info[A regra dos 4%]
Ela vem do estudo Trinity, feito com dados dos Estados Unidos. O estudo viu que retirar 4% do patrimônio no primeiro ano, e corrigir essa retirada pela inflação nos anos seguintes, durou 30 anos na maior parte dos períodos analisados. É uma referência histórica, não uma garantia.
:::

A taxa de retirada fica na aba Regras, junto do tipo; o salário e a despesa, na aba Expansões. No primeiro pregão de cada mês o salário entra e a despesa sai, e a sobra é o que dá para investir. O padrão é salário de R$ 8.000 e despesa de R$ 5.000, e a despesa maior que o salário é permitida, só com um aviso na janela de regras.

O modo de salário da sala decide se todos ganham o mesmo salário ou se cada um tem uma profissão. A mecânica das profissões está em [Profissões](../como-funciona/profissoes.md), e as regras de imprevistos e correção pelo IPCA estão em [Regras da partida](./regras-da-partida.md#vida-e-profissão).

## Política

Tipo da expansão [Governo & Política](../como-usar/governo.md), disponível só com ela ligada. Os jogadores se organizam em partidos e disputam eleições. A partida acaba na data final, e vence o partido com mais [capital político](../como-funciona/governo-eleicao.md#o-capital-político), que soma as cadeiras, a presidência e as promessas cumpridas. Em caso de empate em pontos, vence o partido com mais cadeiras.

O critério de vitória não se aplica, e o modo de jogo é individual: na Política a equipe é o partido. O ranking individual da partida continua aparecendo, mas só informa o patrimônio de cada um; quem decide é o partido. Desligar a expansão volta o tipo para Clássica.

## Aquisição hostil

Tipo da expansão [Gestoras](../como-usar/gestoras.md), disponível só com ela ligada. Ao escolher o tipo, a chave da expansão fica ligada e travada até você escolher outro.

Todos começam com a carteira dentro da própria gestora. Quem perde a gestora que fundou, para a [assembleia](../como-usar/gestoras.md#troca-de-gestor-pela-assembleia) ou porque ela [quebrou](../como-usar/gestoras.md#quebra), sai da partida e passa a assistir. Quando resta só um jogador de pé, a partida acaba no dia seguinte e ele vence. Se a data final chegar com mais de um de pé, vence o maior patrimônio. A partida precisa de pelo menos dois jogadores, e o critério de vitória não se aplica.

Em equipes, a equipe é a gestora: cada jogador funda uma gestora ou é co-gestor de uma, e a equipe leva o nome dela. Tomar a gestora de outra equipe, ou a quebra da gestora, elimina a equipe inteira. Vence a última de pé, ou a de maior patrimônio médio na data final, e a sala precisa de pelo menos duas gestoras.

Duas regras aparecem embaixo do tipo, e as duas estão detalhadas em [Regras da partida](./regras-da-partida.md#carência):

- A Carência (padrão de 12 meses) é o tempo, desde o início, em que ninguém pode convocar a assembleia. Com início em 01/01 e carência de 12 meses, a primeira assembleia abre em 01/01 do ano seguinte.
- O Mínimo de cotas no mercado (padrão de 50%) é a fatia que o gestor não pode passar. Com 50%, o gestor de 1.000 cotas fica com até 500, e se tinha 800, as 300 a mais vão à venda.

## Critério de vitória

O critério decide quem vence a partida Clássica. Ele ordena o ranking durante a partida e o pódio do fechamento. Nos outros tipos o campo some, porque a vitória vem da meta, do partido ou da disputa por gestoras.

| Critério | O que mede |
| --- | --- |
| Nota geral (padrão) | Retorno, risco, consistência e eficiência num número só. |
| Rentabilidade | O maior retorno sobre o capital aportado, sem olhar o risco. |
| Patrimônio final | O maior patrimônio no último dia. |
| Índice de Sharpe | O maior retorno acima do CDI por unidade de oscilação. |

A Nota geral está explicada em [Nota da partida](../como-funciona/nota-da-partida.md). Quem ainda não tem nota, nos primeiros 63 pregões, fica atrás de quem já tem. O Patrimônio final, com aportes iguais para todos, dá o mesmo resultado que a Rentabilidade.

O Índice de Sharpe mede quanto o jogador ganhou acima do CDI para cada ponto de oscilação que aguentou no caminho. Um jogador que rendeu 4 pontos acima do CDI oscilando 8 pontos tem Sharpe de 0,5; outro que rendeu os mesmos 4 pontos oscilando 4 tem Sharpe de 1,0 e leva a melhor. Acima de 1 já é bom, e abaixo de 0 quer dizer que o CDI rendeu mais que a carteira. Premia ganhar sem sobressaltos.

Em todos os critérios o retorno desempata. Em equipes, vale a média dos membros (a seção da janela de regras diz "Quem vence (em equipes: a média dos membros)"), e duas equipes empatadas se decidem pelo maior patrimônio médio.
