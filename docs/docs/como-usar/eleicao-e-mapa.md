---
description: Guia da eleição dentro da partida, com o calendário, os partidos, a chapa, as federações, a pesquisa, o Mapa e o ranking.
---

# Eleição e Mapa

Com a expansão Governo & Política ligada (veja [Governo & Política](./governo.md)), os jogadores fundam partidos, montam chapas e disputam a presidência. Esta página é o guia das telas **Eleição** e **Mapa**: o que você decide e quando. Como os votos são contados, o que cada ação de campanha rende e como funcionam o 2º turno e a margem de erro está em [A eleição por dentro](../como-funciona/governo-eleicao.md).

## O calendário da eleição

O host escolhe nas regras da partida a data do 1º turno da primeira eleição; por padrão, é 7 de outubro do ano seguinte ao início. Dali, vem uma eleição a cada 4 anos. Se o início ou o fim da partida mudar e a data ficar fora dela, o lobby leva a eleição para o primeiro domingo de outubro do primeiro ano eleitoral dentro da partida e avisa onde ela foi parar. A votação acontece no dia útil seguinte ao domingo.

![A Eleição de out 2022 em campanha, com as datas do 1º turno, do 2º turno e da posse](/demo/screens/election-calendar.png)

| Marco | Quando |
| --- | --- |
| Abertura da campanha | 1 ano antes do 1º turno (ou no início da partida, se for depois) |
| Fim da inscrição de chapas | Último dia do mês anterior ao 1º turno |
| 1º turno | A data das regras (se não for dia útil, passa para o próximo) |
| 2º turno | 3 semanas depois do 1º |
| Posse | 1º de janeiro do ano seguinte; o mandato dura 4 anos |

Quem governa pode concorrer a uma reeleição; depois de dois mandatos seguidos, não concorre de novo.

Os dois turnos pausam a partida quando o resultado sai: todos veem a edição extra do **Diário do Pregão**, com o placar, o mapa e o que vem até o 2º turno ou até a posse. **Continuar a partida** fecha a edição e volta a correr na última velocidade; **Fechar** só fecha, e a partida segue pausada. Na sala, a edição continua aberta para quem ainda lê, mesmo que outro jogador solte a partida. Recarregar a página com a partida ainda pausada pelo resultado abre a edição de novo. A abertura da campanha também pausa a partida e aparece numa janela no centro da tela, que não dá para desligar nas notificações. As outras datas (chapas fecham, chapas fechadas, véspera do turno) são manchetes do Jornal e seguem o nível de notificação que você escolher.

## As abas da Eleição

A tela **Eleição** (a página "Eleição de `<mês/ano>`") tem três abas para quem é de partido:

- **Suas ações**: o que você pode fazer agora, em grupos conforme o seu papel: "Decida agora", "Na campanha", "Depois da posse, se o seu partido vencer" e "Como fundador". Cada linha abre o diálogo certo; um selo conta as decisões com prazo.
- **Corrida**: a pesquisa, o ranking e, entre os turnos, o resultado do 1º turno e a pesquisa do 2º.
- **Campanha do `<sigla>`**: a contribuição do partido, as ações de campanha e o histórico.

![Fundando um partido, fazendo uma ação de campanha e acompanhando a corrida até a edição extra do jornal com o resultado do 1º turno](/demo/gifs/government.gif)

## Partidos

Só se concorre por partido, e o partido pode ser fundado desde o 1º dia da partida.

- **Fundar**: você escolhe o nome, a sigla de 2 a 8 letras, a cor, as bandeiras (os valores que o partido defende), as promessas e a contribuição mensal. Nome, sigla e cor não podem repetir os de outro partido. Quem funda é o fundador.
- **Filiar-se**: você escolhe um partido de jogadores e quanto contribui por mês. Cada jogador fica em um partido só; para trocar, é preciso sair antes.
- **Contribuir**: cada filiado define a própria contribuição mensal, que pode ser zero e não tem teto. O dinheiro entra no caixa do partido, junto com o fundo público. O último valor que você escolheu fica salvo no perfil: ao fundar ou entrar num partido, inclusive pela preparação do lobby, você começa com ele.
- **Sair e expulsar**: quem sai para de contribuir na hora, e o que já saiu do caixa não volta. Só o fundador expulsa, e a expulsão é pública.

Os bots não entram em partido. Quem joga sozinho fundou um partido de um filiado, e vale igual. Um partido fundado no meio do mandato fica sem cadeira no Congresso até a eleição seguinte.

Fundar, filiar-se e sair valem desde o 1º dia da partida; entre os turnos só se doa. Três coisas esperam a campanha abrir: a inscrição da chapa, a cobrança da contribuição (que começa no 1º dia do mês seguinte à abertura; antes disso o valor fica marcado e nada sai do caixa) e as ações de campanha, que saem do caixa do partido.

Para concorrer, como candidato ou vice, é preciso estar filiado 6 meses antes do 1º turno, como manda a lei eleitoral. Quem se filia depois do prazo contribui e vota com o partido normalmente, mas só entra numa chapa na eleição seguinte. Numa partida que já começa depois do prazo, vale quem se filiou no 1º dia.

## A chapa

A chapa é o candidato e o vice, e a inscrição vai até o fim do prazo de inscrição de chapas. Por padrão o candidato é o fundador e a chapa vai sem vice. O fundador pode escolher outro filiado como candidato e convidar um vice.

Escolher o vice no seletor não convida ninguém: o convite sai pelo botão **Convidar**, e **Inscrever a chapa** só grava o candidato. A chapa mostra o estado do convite (aguardando, aceito ou recusado), e o fundador pode retirar o convite; convidar outra pessoa ocupa o lugar do convite anterior.

O vice pode ser qualquer jogador da sala, de outro partido ou sem partido, como numa coligação; ele continua filiado ao próprio partido. Não vale convidar quem já aceitou ser vice ou é candidato de outra chapa. O vice só conta depois de aceitar o convite, que aparece na tela dele; sem resposta, a chapa concorre sem vice.

Um jogador pode receber convites de vice de várias chapas ao mesmo tempo e comparar os convites lado a lado. Aceitar um recusa os outros na hora, e os fundadores das outras chapas recebem o aviso.

## As promessas

A promessa é uma medida concreta com alvo que a chapa anuncia na campanha, como "imposto geral até 12%" ou "isentar o setor de energia". O fundador a monta em **Escolher promessas** (depois, **Editar promessas**), com até 3 por chapa na campanha e 4 no 2º turno. Quem promete só acrescenta: não retira nem troca depois, e voltar atrás custa rejeição. Como cada promessa atrai votos e o que acontece quando o governo cumpre ou descumpre está em [As promessas](../como-funciona/governo-eleicao.md#as-promessas); depois da posse, o andamento aparece na aba Mandato do [Governo](./governo.md).

![As promessas da chapa do POUPA, com o efeito em cada grupo de eleitores e o botão Anunciar promessas](/demo/screens/party-promises.png)

## Federações

Dois partidos podem se unir numa federação: uma chapa só na eleição e uma lista só no Congresso. Serve para quem, sozinho, ficaria abaixo da barreira de votos para ter cadeira. O fundador propõe a federação pelo diálogo **Propor federação** (de Suas ações), escolhendo o partido, o candidato da chapa e o nome; o fundador do partido convidado responde, e os dois lados recebem avisos em tempo real. A proposta vence em 7 dias. A federação também pode ser proposta no lobby: veja [Lobby](./lobby.md). Como a federação soma votos, divide cadeiras e orienta a bancada está em [Federações](../como-funciona/governo-eleicao.md#federações).

## Onde ver a pesquisa

Com a campanha aberta, a aba **Corrida** mostra a pesquisa de intenção de voto, com a margem de erro, e os perfis dos partidos. O resultado só vale na apuração: a pesquisa traz uma margem de erro, que vale para cerca de 95 em cada 100 números (com margem de 3 pontos, 40% costuma ser de 37% a 43%), e uma diferença de até duas margens é um empate técnico. Entre os dois turnos, a aba mostra o resultado do 1º turno e a pesquisa semanal do 2º. Os filiados de partidos que ficaram de fora podem usar **Doar a um finalista**, a favor de quem lidera ou contra: a doação é pública, sai do patrimônio de quem doa e vale até a véspera do 2º turno.

## O Mapa

A tela **Mapa** divide o Brasil em 27 estados e 5 regiões e pinta cada lugar conforme a lente escolhida. O cartão **Lentes do mapa** tem o seletor **Dividir por** (Região ou Estado) e a lista de lentes:

| Lente | Atalho | O que pinta |
| --- | --- | --- |
| Quem lidera | 1 | O partido na frente em cada lugar (no resultado, vira "Quem venceu") |
| Desempenho | 2 | A intenção de voto do partido em foco |
| Variação | 3 | Quantos pontos o partido em foco subiu ou caiu desde a pesquisa anterior; precisa de 2 pesquisas |
| Rejeição | 4 | Quanto do eleitorado rejeita o partido em foco |
| Aprovação | 5 | A aprovação do governo em cada lugar |
| Onde vive cada grupo | 6 | Onde cada grupo de eleitores pesa mais |

![O Mapa trocando de lente: quem venceu, desempenho, variação e onde vive cada grupo](/demo/gifs/map.gif)

Desempenho, Variação e Rejeição usam um partido em foco, que você escolhe no próprio cartão. A lente que ainda não tem dados aparece com um cadeado, com o motivo escrito ("abre em 7 out", "precisa de 2 pesquisas"), e o cartão **Indisponíveis agora** lista todas. As teclas 1 a 6 trocam de lente e as setas esquerda e direita percorrem a linha do tempo das pesquisas.

![O Mapa na lente Desempenho do POUPA, com a linha do tempo e o painel de São Paulo](/demo/screens/map-lenses.png)

Um lugar listrado é um empate técnico: as faixas de erro do 1º e do 2º se cruzam (a diferença é de até duas margens), e a pesquisa não consegue dizer quem lidera. Ex.: num estado de margem de ±4, 41% contra 33% têm diferença de 8 pontos e o estado é listrado; com 42% contra 33%, o 1º lidera. Lugar pequeno recebe menos entrevistas e tem margem maior. Os estados somam o número do país, então o mapa e o painel da eleição apontam o mesmo líder. Na apuração não existe margem: vence quem tem mais voto, e a cor é cheia. De onde vêm a mistura de eleitores por estado e a conta da margem está em [Por estado e por região](../como-funciona/governo-eleicao.md#por-estado-e-por-região).

Com **Dividir por** em Região, o cartão da região mostra quantas das 101 cadeiras da Câmara ela elege e quantas cada partido tem nela. Como as cadeiras são repartidas está em [O Congresso eleito](../como-funciona/governo-eleicao.md#o-congresso-eleito).

## O ranking

A tela **Eleição** traz o ranking: o patrimônio de cada jogador e o capital político de cada partido, em pontos, com as parcelas (cadeiras, presidência, promessas e, quando houve, ministério e impeachment) logo abaixo do total. Quem não é de partido fica fora do ranking de partidos, e o patrimônio dos filiados não entra na conta do partido. Como os pontos são somados está em [O capital político](../como-funciona/governo-eleicao.md#o-capital-político).

## Partidos do computador

Três partidos do computador estão sempre na disputa, ao lado dos de jogadores. A dificuldade do computador, nas regras da partida, define o quanto cada um gasta na campanha. O que eles fazem na eleição está em [Partidos do computador](../como-funciona/governo-eleicao.md#partidos-do-computador).

## Tipo de partida Política

No tipo de partida Política, vence o partido com mais capital político, e não o critério de vitória das outras partidas. Ela só aparece quando a expansão está ligada. A conta está em [O capital político](../como-funciona/governo-eleicao.md#o-capital-político), e os tipos de partida, em [Tipos de partida](../referencia/tipos-de-partida.md).
