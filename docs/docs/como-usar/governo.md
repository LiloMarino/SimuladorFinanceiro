# Governo & Política

:::tip[Procurando outra coisa?]
Como o Congresso vota, a aprovação e o impeachment: [Congresso, aprovação e impeachment](../como-funciona/governo-congresso-e-impeachment.md). O que cada medida faz na economia, o Fundo Soberano e as estatais: [Medidas e economia do governo](../como-funciona/governo-medidas-e-economia.md). Como a eleição é decidida: [A eleição por dentro](../como-funciona/governo-eleicao.md). Partidos, chapa e Mapa: [Eleição e Mapa](./eleicao-e-mapa.md).
:::

Governo & Política é uma expansão opcional: os jogadores fundam partidos, disputam a eleição para presidente dentro da partida e, quem vence, governa o país. Ela se liga no lobby, na aba **Expansões** das regras da partida, e acrescenta ao menu lateral, no grupo **Expansões**, as telas **Eleição**, **Mapa** e **Governo**. Com ela ligada você pode jogar a partida normalmente e tratar a política como um extra, ou escolher o tipo de partida **Política**, em que o vencedor é o partido (veja [O capital político](../como-funciona/governo-eleicao.md#o-capital-político)).

Quem vence a eleição toma posse em 1º de janeiro e governa por 4 anos. Até a primeira posse, um governo neutro do computador conduz o país e não muda impostos. Esta página é o guia da tela Governo; a campanha e o Mapa estão em [Eleição e Mapa](./eleicao-e-mapa.md).

## Quando o jogo usa as regras do lobby

Cinco regras do lobby mudam como o governo joga: a intensidade do governo, a dificuldade do computador, a margem de erro na pesquisa, a conta inicial do governo e quem decide a Selic. Cada uma está descrita em [Regras da partida](../referencia/regras-da-partida.md).

![A aba Expansões das regras, com Governo & Política ligado, a data da primeira eleição e a dificuldade](/demo/screens/lobby-expansions.png)

## As abas do Governo

A tela tem cinco abas. **Suas ações** reúne o que você pode fazer agora, cada linha abrindo o diálogo certo ou levando à aba onde a ação mora; um selo amarelo conta as decisões com prazo. As outras abas servem para acompanhar:

| Aba | O que mostra |
| --- | --- |
| Mandato | A aprovação do governo (geral e por grupo de eleitores), as promessas da chapa, o que o presidente ganha e a carteira congelada dele, mais a carteira de cada ministro |
| Contas | Impostos e receita, gasto público, dívida, a base do governo, os ministérios e o cartão da Selic no Copom |
| Estatais | As empresas do governo e o Fundo Soberano |
| Congresso | A fila de medidas e o placar de cada votação |

A aba Suas ações organiza as ações pelo seu papel: **Como presidente** (Nova medida, Mudar um imposto, Mudar um gasto, Cumprir as promessas da chapa, Decidir a Selic no Copom, Negociar apoio no Congresso), **Como ministro** (propor as medidas da sua pasta), **Como filiado** do seu partido, **Como líder** do seu partido (orientar uma votação, orientação padrão da bancada, pedir o impeachment, propor federação) e **Estatais** (fundar, comandar, privatizar e aportar no Fundo Soberano).

## Propor uma medida

O presidente propõe medidas pelo botão **Nova medida**, e a medida vai para a fila do Congresso. O [ministro](#os-ministérios) usa o mesmo botão para as medidas da pasta dele. Há três tipos:

- Imposto geral: muda a alíquota de um dos impostos do jogo, como o do lucro de ações, o teto de isenção de ações, a tabela da renda fixa, um dos impostos que pagam o gasto do país (consumo, empresas, pessoas e folha) ou a CSLL dos bancos, o que o banco paga sobre o lucro além do IR das empresas. O IR das empresas e o imposto por setor também mudam o que a empresa e o banco dos jogadores pagam ([como](../como-funciona/governo-medidas-e-economia.md#o-imposto-da-empresa-e-do-banco-do-jogador)).
- Por setor ou segmento: define uma alíquota própria para os ativos de um setor, numa régua que vai de 0% (isento) até a alíquota geral mais 20 pontos. A régua começa na alíquota de hoje do setor.
- Gasto público: muda o auxílio, as obras e o custeio (em % do PIB por ano) ou o reajuste dos servidores e o das aposentadorias.

![Propondo uma medida sobre o IR das empresas e acompanhando a votação no Congresso](/demo/gifs/president.gif)

As obras aceitam um setor como endereço, e o auxílio e as obras aceitam um nome de programa. Os limites de cada passo, a memória dos programas (extinguir, rebatizar, manter o nome) e as contas por trás estão em [O que cada medida faz](../como-funciona/governo-medidas-e-economia.md#o-que-cada-medida-faz).

Antes de enviar, o diálogo mostra a prévia: o que a medida faz na carteira de cada jogador e o efeito esperado na aprovação. Só pode haver uma medida igual na fila por vez, e o presidente pode retirar uma medida enquanto ela espera a votação.

## Acompanhar o Congresso e a aprovação

Na aba **Congresso**, o cartão **Medidas a caminho** vem no topo, com a data da próxima votação e uma linha por medida: o que ela custa ou rende ao governo por ano, o que faz na inflação, a chance de passar e o voto do seu partido. A chance é uma porcentagem que já conta o voto que vale hoje (62% quer dizer que, em 62 de cada 100 votações assim, a medida passa): verde com 90% ou mais, vermelha com 10% ou menos, laranja no meio. Para quem orienta o partido, uma frase embaixo diz o que muda com o outro voto quando a diferença é de 10 pontos percentuais ou mais, como “Votando Não, cai para 18%”. Clicar na linha abre a votação. Embaixo, **Já votadas** mostra quanto falta para a aprovada valer e o placar da rejeitada, e **Ver votações anteriores** abre o histórico. O hemiciclo mostra as 101 cadeiras por partido (cada região elege um número fixo delas, como está em [O Congresso eleito](../como-funciona/governo-eleicao.md#o-congresso-eleito)), com marcas nos 51 votos que aprovam uma medida e nos 68 que derrubam um presidente. Em cada votação, a tela mostra a chance de passar, o placar provável em faixa e quantos deputados de cada partido devem desobedecer. Quem lidera um partido compara a chance dos dois caminhos antes de orientar. "Com o governo" é a fatia de votos Sim que o governo teve nas votações passadas, ao lado do número de votações.

![A aba Congresso, com as 101 cadeiras, as bancadas e a medida a caminho](/demo/screens/government-congress.png)

A aba **Mandato** mostra a aprovação do governo de 0 a 100, em geral e por grupo de eleitores, e o que a puxa para cima ou para baixo no mês. Num grupo, acima de 55 conta como aprovação; abaixo de 45, como reprovação. Como a conta é feita está em [A aprovação](../como-funciona/governo-congresso-e-impeachment.md#a-aprovação).

## A Selic no Copom

O cartão **SELIC no Copom**, na aba Contas, mostra a Selic de hoje e, se o presidente decide a taxa, a data da próxima reunião e o campo para marcar a decisão. Duas leituras ficam à vista:

- Mercado espera: a Selic que bancos e consultorias esperam para a próxima reunião, segundo a pesquisa Focus do Banco Central. A bolsa já tem esse número no preço; com o presidente decidindo, o que mexe nela é a decisão contra o esperado. Ex.: o mercado espera 13,25% e o Copom decide 12,25%. A decisão veio 1 ponto abaixo e a bolsa sobe uns 3% no dia seguinte.
- Credibilidade do Banco Central, de 0 a 100: acima de 80 é boa; abaixo de 50, a dívida e a inflação já sentem.

![O cartão da Selic no Copom, com a Selic de hoje, o que o mercado espera, o juro real e a credibilidade](/demo/screens/selic-copom.png)

A decisão pode ser trocada ou desmarcada até o dia da reunião, e a Selic nova vale a partir do dia seguinte. Sem decisão marcada, a taxa fica onde está. As regras do teto e do piso estão em [A Selic no Copom](../como-funciona/governo-medidas-e-economia.md#a-selic-no-copom), e a [credibilidade](../como-funciona/conceitos/credibilidade.md) tem página própria; os números de juro e inflação ao longo da partida estão na tela [Economia](./economia.md).

## O Fundo Soberano na tela

O Fundo Soberano é a carteira do governo na bolsa, e quem opera por ele é o presidente. O fundo nasce sem dinheiro: o aporte vem de uma medida aprovada pelo Congresso, pela ação **Aportar no Fundo Soberano** (de R$ 1 a R$ 500 bi por medida), e só depois disso há o que comprar. O que o fundo é e quais são os limites dele está em [O Fundo Soberano](../como-funciona/governo-medidas-e-economia.md#o-fundo-soberano).

O presidente escolhe cada compra: troque o caixa da barra de cima para **Fundo Soberano**, e uma faixa na cor do governo avisa que as ordens saem do fundo. A boleta inteira, com borda, cabeçalho "Operando pelo Fundo Soberano" e botão, também leva a cor do governo. Compra e venda são as de sempre da [Renda variável](./renda-variavel.md): o fundo compra ações (inclusive as estatais) e cotas de gestora; renda fixa e Tesouro Direto ficam fora. Cada compra e venda vira manchete no Jornal.

Quem não é presidente lê a carteira do fundo, o que o Tesouro aportou e o que voltou a ele, na aba **Estatais**.

## As estatais

Na aba **Estatais**, o resumo mostra o que as estatais devolveram ao Tesouro em 12 meses e a inflação que o controle de preço está represando, que volta ao IPCA quando o controle sai. A tabela traz, em cada linha, as ações do presidente:

- Fundar: cria uma estatal de um dos portes (pequeno, médio ou grande). A fundação vai a votação no Congresso e é paga com dívida; 51% fica com o governo e 49% vai à bolsa.
- Comandar: escolhe quanto da empresa vai ao Tesouro em dividendos, se ela segura o preço do que vende e se ela cresce ou encolhe. O mesmo diálogo abre pelo botão **Mudar** da página da ação.
- Privatizar: vende a parte do governo na bolsa. O diálogo avisa quando a oferta custa mais que a bolsa. Quem quer comprar reserva ações durante 5 pregões e paga no fechamento. Um desdobramento no meio converte a reserva: num 1 para 2, 100 ações viram 200 pela metade do preço; num grupamento de 10 para 1, 105 viram 10, sem a fração.

Os movimentos recentes aparecem numa lista na própria aba. O que cada ação faz na economia está em [As estatais](../como-funciona/governo-medidas-e-economia.md#as-estatais).

## Orientar a bancada

O líder de um partido com cadeiras orienta o voto da bancada. Na aba Congresso, cada medida a caminho traz **Sim** e **Não** na própria linha, com a chance de passar em cada caso. Nada fica marcado até você escolher; na medida que o seu partido propôs, o Sim já vem marcado. Abrindo a votação, o quadro **Você orienta o X** compara os dois cenários, "Se orientar Sim" e "Se ficar Não", cada um com a faixa de Sim esperada e até quantos deputados do partido votariam contra a orientação. Se o seu partido tem acordo com o governo e você orienta Não numa medida dele, a tela avisa que isso rompe o acordo e pede confirmação. Quem é filiado e não lidera o partido lê na mesma linha como a bancada vota e quem decidiu.

Sem orientação sua, a bancada vota pela **Orientação padrão da bancada**, uma lista de Sim ou Não para cada valor que a medida pode puxar; só o líder muda essa lista. Quando há votação marcada sem orientação, a pendência "Sem você, o X vota pelo padrão" aparece em Suas ações e a aba Congresso ganha um selo.

## A base do governo e as emendas

O presidente propõe um acordo a um partido com bancada pelo cartão da base, na aba Contas, e negocia o valor da emenda no diálogo. O cartão mostra em alertas quando só um partido sustenta o governo e quando um partido sozinho tem maioria. O partido de jogador responde ao acordo em 15 dias. Preço, apoio, emenda com endereço e o que acontece ao romper estão em [A base do governo e as emendas](../como-funciona/governo-congresso-e-impeachment.md#a-base-do-governo-e-as-emendas).

### Os ministérios

O acordo com um partido de jogador pode incluir um ministério. No diálogo do acordo, o presidente escolhe **Sem ministério** ou uma de 4 pastas, e o líder aliado aceita ou recusa o acordo inteiro. Aceito, o líder vira o ministro e passa a propor as medidas da pasta, com os mesmos limites de sempre e a votação do Congresso. Enquanto a pasta está com ele, o presidente fica sem propor essas medidas. Impostos, medidas por setor e a Selic seguem com o presidente.

| Pasta | O que o ministro propõe |
| --- | --- |
| Infraestrutura | Obras, com o valor e o endereço de setor ou segmento |
| Desenvolvimento Social | Auxílio e o nome do programa |
| Gestão | Custeio e reajuste dos servidores |
| Previdência | Reajuste das aposentadorias |

Na vitória política, cada ministério leva 15% dos pontos que a presidência rende no mês: saem do partido do presidente e vão para o do ministro. Ex.: com aprovação 60 e dois ministérios, o presidente soma 42 pontos no mês e cada partido ministro soma 9. São os mesmos 60 pontos de um governo sem ministério, divididos. Em 48 meses com essa aprovação, o presidente fecha com 2.016 pontos em vez de 2.880, e cada ministro com 432, além das cadeiras.

Os freios:

- Cada partido leva no máximo uma pasta, e o governo entrega no máximo duas.
- O presidente demite o ministro quando quiser, no cartão da base. A pasta volta a ele, o partido segue na base, e o partido do presidente soma 4 pontos de rejeição nos grupos de eleitores do aliado.
- O ministro pode entregar o cargo e seguir na base, sem rejeição para ninguém.
- O presidente não veta a medida do ministro: ele orienta a bancada contra ou demite.
- A medida do ministro é do partido dele: a bancada dele vota Sim, e a do presidente vota pela orientação padrão enquanto o presidente não orienta.
- A carteira do ministro continua livre para comprar e vender, e fica pública na aba Mandato. Se ele aponta uma obra para um setor em que tem ações, o governo perde aprovação: 6 pontos vezes a fatia do setor na carteira dele. Ex.: com 50% em Energia, uma obra em Energia tira 3 pontos, e a conta acompanha a fatia enquanto ele segura as ações.

O ministério acaba junto com o acordo: no rompimento, no corte da emenda ou no fim do mandato.

## O impeachment

Qualquer líder de partido com cadeira na casa, que não seja o partido do presidente, pode pedir o impeachment enquanto a aprovação do presidente estiver abaixo de 25. O pedido sai da aba Congresso (**Pedir o impeachment**) ou de Suas ações, e o diálogo explica o custo antes de confirmar: se a casa rejeitar o pedido, o seu partido perde apoio. O presidente vê o aviso de impeachment quando a aprovação está perto do piso, com o número de meses seguidos abaixo dele. Quando o pedido abre sozinho, quem vota e quem assume está em [O impeachment](../como-funciona/governo-congresso-e-impeachment.md#o-impeachment).

Com o pedido aprovado, a partida pausa e todos veem a edição extra do **Diário do Pregão**, com o voto da casa, o plenário e quem passa a governar.

## O que o presidente ganha

A aba Mandato mostra, em resumo, o que a presidência paga:

- Salário: 3 vezes o salário da partida por mês, no lugar da renda da profissão.
- Legado: um bônus pago no fim do mandato, que cresce com cada mês de aprovação acima de 40 e se perde no impeachment.
- Obra com endereço: as ações do setor que recebe a obra sobem, e apontar a obra para um setor em que o presidente tem ações custa aprovação.

Os números, as rampas e o teto de alta por setor estão em [O que o presidente ganha](../como-funciona/governo-congresso-e-impeachment.md#o-que-o-presidente-ganha). Enquanto governa, a carteira do presidente fica congelada e pública, e o cartão da carteira na aba Mandato mostra os ativos parados. Se o presidente tem [banco](./bancos.md#dono-que-vira-presidente), ele segue no automático, com o último plano, e as alavancas e o aporte ficam travados.

## A profissão de Comissionado

Com as profissões ligadas, o jogador pode ser Comissionado: ao escolher a profissão, indica um partido (do computador ou fundado na sala), e a renda segue esse partido. Com ele na presidência ou na base do governo (acordo de emenda vigente), a renda é 1,5 vez o salário; fora do governo, 0,6. Ex.: com salário de R$ 8.000, são R$ 12.000 por mês no governo e R$ 4.800 fora. A renda é paga no 1º pregão do mês, então a posse de um novo governo só aparece no mês seguinte. Um partido de jogador que não chegou a ser fundado no 1º dia da partida conta como fora do governo. Os bots não são Comissionados.
