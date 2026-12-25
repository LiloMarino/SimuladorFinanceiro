# Meta

A tela **Meta** existe nas partidas de corrida à meta e de viver de renda, tipos de partida escolhidos no [lobby](./lobby.md). Na partida Clássica não há meta, e o menu não mostra a tela.

![A tela Meta durante uma corrida à meta](/demo/screens/goal.png)

Ela responde a três perguntas: quanto falta, quem está na frente e, no viver de renda, como está a sua vida financeira.

## O topo: a sua corrida

O topo mostra o seu progresso até a meta:

- O seu patrimônio e a meta, com o percentual em destaque (ex.: "R$ 62.000 de R$ 100.000" e 62%). Nas partidas em equipes, o rótulo vira **A corrida da sua equipe · média dos membros**. No viver de renda, o rótulo traz também a meta em múltiplos da despesa anual.
- Uma barra, **Seu progresso até a meta**.
- **Falta para a meta** e a sua colocação: "2.º lugar, R$ 5.000 atrás de Ana", ou à frente de quem vem logo atrás.
- **No ritmo atual, chega em** um mês e ano: a previsão de quando a meta sai.

A previsão é uma conta em linha reta: pega quanto o patrimônio cresceu nos últimos 12 meses, aportes incluídos, e vê em quantos meses esse ritmo cobre o que falta. Exemplo: de R$ 700.000 para R$ 940.000 em 12 meses são R$ 20.000 por mês; faltando R$ 560.000, são 28 meses. Mercado, imprevistos e a meta subindo com o IPCA mudam o resultado, então ela serve de bússola, não de promessa. Não aparece antes de 12 meses de partida, sem crescimento, com a meta já batida nem nas partidas em equipes.

## Corrida

O card **Corrida** mostra a classificação de todos e lembra a regra do tipo de partida: ela termina no dia em que alguém chega à meta. Nas equipes, cada equipe vale a média do patrimônio dos membros.

## Vida financeira

Aqui o bloco aparece só no viver de renda. Nos outros tipos de partida com a expansão [Vida e profissão](../referencia/regras-da-partida.md#vida-e-profissão), o mesmo card, a reserva e o histórico ficam na página **Vida financeira**, no menu, no grupo **Expansões**. O card **Vida financeira** resume o mês da partida: **Salário** (**Renda**, quando a partida tem profissões), **Despesa** e **Sobra para investir**.

Abaixo, a **Reserva de emergência**, em meses de despesa: por quanto tempo o que você tem de caixa e de renda fixa de liquidez diária paga as contas sem salário. A barra tem uma marca em 3 meses; abaixo disso a reserva é frágil, de 3 a 6 meses pede atenção e a partir de 6 meses é boa. Sem caixa, a despesa do mês vende sozinha a liquidez diária e o Tesouro Selic; um link leva ao Tesouro para ajustar. Caixa no cheque especial gera um alerta.

![O card Vida financeira de um Servidor, com renda, despesa e a reserva em meses de despesa](/demo/screens/emergency-reserve.png)

Se você perde a renda (demissão, fim do bico ou vacância), o card avisa a data. Em dezembro, quem tem [13º salário](../como-funciona/profissoes.md#13º-salário) recebe um aviso e o lançamento no extrato. Com profissões, o card mostra também a sua profissão, o que ela sente e os números do governo que mexem na sua renda.

## Histórico

A lista do que aconteceu na sua vida financeira. O filtro tem as opções Tudo, Imprevistos, Demissões, Cheque especial, Orçamento e Profissão. O Orçamento lista cada reajuste de salário e despesa, mudança do imposto de renda das pessoas e do juro do cheque especial, com a origem (ex.: "IPCA de 4,5% e PIB de 3,1%" ou "Selic de 10,5% ao ano"); a demissão mostra o desemprego do dia e a perda de renda diz o mês, como em "Renda de março não entrou".

As colunas são Data na partida, Tipo, O que foi, Valor e Seu caixa depois, e cada uma ordena a lista. Sem nada ainda, a lista diz "Nada aconteceu ainda".

## Ver também

- [Lobby](./lobby.md): como escolher o tipo de partida, a meta e as regras de vida financeira.
- [Estatísticas](./estatisticas.md): o ranking com **% da meta** e **Falta para a meta**.
