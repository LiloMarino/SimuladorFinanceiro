# Estatísticas da simulação

:::tip[Procurando outra coisa?]
Como a nota geral é calculada está em [Nota da partida](../como-funciona/nota-da-partida.md). O que cada métrica mede, com exemplos e valores bons e ruins, está em [Métricas das Estatísticas](../referencia/metricas.md).
:::

A tela de **Estatísticas** mostra o desempenho de cada jogador por assunto, como a tela de fim de partida de um jogo de estratégia: uma aba por dimensão, cada uma com gráficos ao longo do tempo e uma tabela por jogador.

![A aba Geral das estatísticas, com o resumo da partida e o ranking](/demo/screens/statistics.png)

Enquanto a [Carteira](./carteira.md) mostra os seus ativos, as Estatísticas respondem quem está indo melhor, quanto risco cada um correu para chegar lá e de onde veio o resultado.

O mesmo relatório aparece em três lugares:

- Durante a partida, pelo menu **Estatísticas**, no grupo Você. Ele se atualiza a cada virada de mês.
- Na comparação entre simulações, pelo botão **Comparar simulações** do lobby. Cada série leva a letra da sua simulação: `Nick · A`, e `Você · A` para o seu próprio jogador.
- No fechamento da partida, com o título **Relatório da partida** (veja abaixo).

Cada métrica tem um ícone ⓘ com a definição, um exemplo e como ler o número. As abas são Geral, Rentabilidade, Risco, Composição e Operações; durante a partida há também a aba Retrospectivas.

:::info[A cota: retorno sem contar aportes]
Várias métricas usam a cota, como a de um fundo de investimento: um valor que começa em 1 e só se move com o que os investimentos renderam. O aporte mensal entra como capital, não como ganho. Se o patrimônio foi de R$ 10.000 para R$ 22.000, mas R$ 12.000 vieram de aportes, a cota continua em 1,00 e o retorno é zero. Detalhes em [Métricas](../referencia/metricas.md#cota).
:::

---

## Fechamento da partida

![A tela de fim de partida, com o pódio](/demo/screens/match-result.png)

Quando a partida chega à data final ou o host a encerra, todos os jogadores vão para a tela **Fim de partida**:

- O pódio traz os três primeiros pelo critério de vitória escolhido no [lobby](./lobby.md) e o valor que decidiu cada posição (ex.: "212 pts" pela nota geral). Na Corrida à meta e no Viver de renda, o pódio vai pelo % da meta (ex.: "91% · R$ 1,37 mi").
- Uma faixa de destaques mostra seis cards: maior retorno, menor queda, mais negócios, mais IR pago, mais proventos (com a fatia do resultado dele, ex.: R$ 5.610,20, ou 61%) e o seu melhor mês.
- As conquistas que saíram na partida aparecem na mesma tela. A lista está em [Conquistas](./conquistas.md).
- O **Relatório da partida** vem em abas, sobre a partida toda.
- **Voltar ao lobby** leva de volta ao lobby, para a próxima partida, e **Comparar com outras partidas** abre a comparação entre simulações.

O conteúdo do fechamento depende do tipo de partida:

- Corrida à meta, com chegada: a tela anuncia quem chegou primeiro.
- Corrida à meta, sem chegada: a partida acaba na data final, e vence quem ficou mais perto, ou seja, quem tem o maior % da meta. Como ler o % está em [Ranking na Corrida à meta e no Viver de renda](#ranking-na-corrida-à-meta-e-no-viver-de-renda).
- Aquisição hostil: vence quem sobrou depois das assembleias. Se a data final chegar com mais de um de pé, vence o maior patrimônio.
- Viver de renda: mostra quem alcançou a meta de independência financeira.

![A nota de 293 pontos, com as partes de retorno, risco, consistência e eficiência](/demo/screens/match-score.png)

A mesma tela abre depois, para qualquer partida salva, pelo botão **Resultado** na lista de simulações salvas do lobby. O backtest de estratégias tem um resultado próprio, descrito em [Backtest](./backtest.md).

---

## Partida em equipes

Quando a partida é em equipes, as telas agrupam os jogadores por equipe e mostram o valor da equipe como a média simples dos membros em cada métrica. Volume negociado, IR pago e número de negócios são a soma, porque são totais, não desempenho.

- Geral: o ranking é por equipe, com os membros abaixo, e a coluna "Na média da equipe" diz quanto cada um puxa a média da equipe para cima ou para baixo (ex.: "+16 na média"). A nota da equipe aparece em quatro eixos, com a comparação de todas as equipes em cada eixo e os membros eixo a eixo. Um botão volta ao ranking individual, por jogador.
- Rentabilidade: o gráfico tem três visões. **Equipes** mostra uma linha por equipe, a média dos membros. **Jogadores** é o gráfico de sempre. **Dentro da equipe** mostra os membros e a média da equipe, com as outras equipes finas e apagadas. Nos meses acima do CDI, a equipe mostra a média arredondada e, entre parênteses, a exata.
- Risco, Composição e Operações: os jogadores ficam agrupados por equipe. No risco × retorno, o losango é a média da equipe e o tracejado liga cada membro a ela.
- Fechamento: o pódio é de equipes, e cada equipe ganha um cartão de quem mais puxou a média dela, com quanto cada membro puxou.

---

## Geral

- O resumo da partida mostra a sua posição, o seu retorno, a média da sala e o melhor e o pior retorno.
- O card Ranking ordena os jogadores pela nota geral. As colunas são a posição, o jogador, a nota, o patrimônio, o retorno sobre o capital aportado (saldo inicial mais aportes), quantos pregões foram simulados e a distância do líder. Quem ainda não tem nota vem depois, e o retorno desempata. Os cabeçalhos ordenam a tabela. Quando há bots na partida, o botão **Só pessoas** tira os bots do ranking. Na comparação entre simulações, os botões **Nota**, **Retorno** e **Patrimônio** mudam a ordem.
- O card Nota mostra a decomposição da nota de cada jogador, eixo por eixo e métrica por métrica (ex.: "Queda máxima 13,65% → 72,7 pts"), ou seja, o que puxou a nota para baixo. Como ela é calculada está em [Nota da partida](../como-funciona/nota-da-partida.md).
- O card Nota ao longo da partida mostra a nota de cada jogador no fim de cada mês. As linhas se cruzam quando alguém ultrapassa alguém.
- O card Você contra você, na comparação entre simulações, mostra os seus eixos da nota em cada partida, com a diferença contra a partida usada como base.

### Ranking na Corrida à meta e no Viver de renda

Nessas modalidades, o ranking troca a nota por duas colunas de progresso até a meta:

- % da meta: patrimônio ÷ meta. Meta de R$ 100.000 e patrimônio de R$ 62.000 dão 62%, ou seja, falta pouco mais de um terço do caminho. Quanto maior, mais perto; 100% significa que o jogador chegou.
- Falta para a meta: quanto de patrimônio ainda falta, em reais. No mesmo exemplo, R$ 38.000.

Nesse ranking, a coluna de retorno aparece como Rentabilidade, e as colunas de pregões e de distância do líder saem.

![Abas Geral, Rentabilidade e Risco das estatísticas](/demo/gifs/statistics.gif)

---

## Rentabilidade

- Retorno acumulado: a variação da cota desde o primeiro dia, uma linha por jogador. Os botões acima do gráfico alternam **Retorno %** e **Patrimônio R$**, e o eixo do tempo vai **Desde o início** da partida ou por **Data real**. As linhas tracejadas são as referências do mesmo período: o CDI (o que um título de 100% do CDI teria rendido) e o Ibovespa. Acima das duas, a carteira bateu tanto a renda fixa quanto a bolsa.
- Patrimônio: caixa mais investimentos, dia a dia, com os aportes. Na Corrida à meta e no Viver de renda, uma linha tracejada mostra a meta, e quando a linha do patrimônio encosta nela, o jogador chegou. Se a meta sobe pelo IPCA, a linha tracejada sobe em degraus, a cada reajuste anual.
- De onde veio o retorno: uma cascata que parte o retorno em valorização, proventos, juro da renda fixa e IR pago, com opções e futuros, juro de dívida e gastos de campanha para quem teve. O botão **R$ / % do aporte** troca o valor pela fração do capital aportado.
- Origem do retorno por jogador: a mesma divisão, uma barra por jogador, para ver quem ganhou com preço e quem ganhou com proventos. Nas partidas em equipes ela continua mostrando jogadores.
- O custo do crédito aparece num card próprio para quem tomou empréstimo (veja [Crédito](./credito.md)).
- A tabela traz o capital aportado, o retorno anual, os meses acima do CDI e os meses no positivo (ex.: "9 de 12"). As linhas do CDI e do Ibovespa trazem o retorno anual de cada referência para comparar.

O que cada número significa está em [Métricas](../referencia/metricas.md#cota), a partir de Cota e Retorno acumulado.

---

## Risco

- Distância do pico: quanto a cota de cada jogador está abaixo do maior valor que já alcançou, dia a dia. Zero é estar no topo.
- Volatilidade · 63 pregões: a volatilidade anual calculada só com os últimos 63 pregões (cerca de 3 meses). Mostra os períodos agitados e os calmos. Um botão alterna entre este gráfico e o da distância do pico.
- Risco × retorno: um ponto por jogador. Para a direita é mais oscilação; para cima, mais retorno. Quanto mais para cima e para a esquerda, melhor. O ponto CDI marca o retorno de quem ficou sem oscilar.
- A tabela traz queda máxima, volatilidade anual, Sharpe, Sortino, maior tempo abaixo do pico, pior mês e a amostra (quantos pregões entraram na conta).

![O gráfico Distância do pico, com o quanto cada um dos seis jogadores está abaixo do próprio pico](/demo/screens/drawdown.png)

Cada uma dessas métricas está explicada do zero, com exemplo, em [Métricas](../referencia/metricas.md#queda-máxima). Abaixo de cerca de 63 pregões, as métricas de risco mudam muito de um dia para o outro.

---

## Composição

- Como cada um dividiu o dinheiro: caixa, renda variável e renda fixa empilhados, dia a dia, com todos os jogadores lado a lado. Os botões **Em %** e **Em R$** trocam a unidade.
- Em que setores cada um apostou: uma barra por jogador, dividida pela fração da renda variável em cada setor no último dia. Ao lado, o número efetivo de setores: quanto maior, mais espalhada a carteira, e abaixo de 2 é uma carteira concentrada.
- De onde veio o resultado em ações: o resultado da renda variável de cada jogador, setor a setor, antes do IR. Verde é lucro, vermelho é prejuízo.

O setor e o segmento de cada ação vêm da [Central de dados](./central-de-dados.md). A conta do número efetivo de setores e do lucro por setor está em [Métricas](../referencia/metricas.md#número-efetivo-de-setores).

---

## Operações

- Quando cada um negociou: uma grade de jogador por mês. Quanto mais escura a célula, mais dinheiro girou naquele mês; cinza é um mês só segurando.
- Como cada um operou: a tabela com compras e vendas (cada execução conta uma vez; uma ordem preenchida em partes conta várias), volume negociado, giro, IR pago e custo de impacto. O giro vem com um selo de estilo: Segura, Moderado, Ativo ou Muito ativo.

As definições e os exemplos estão em [Métricas](../referencia/metricas.md#giro).

### Bots

O nome de um bot nas tabelas abre o cartão dele, com a estratégia, os parâmetros e quem o adicionou. O log das ordens do bot abre para todos no fim da partida; até lá o cartão mostra "Log das ordens · abre para todos no fim da partida". Depois, o botão **Ver o log das ordens** abre "O que \{bot\} fez", a lista de ordens da partida, cada uma com o motivo.

![O que Cruzado fez, com as 22 ordens do bot e o motivo de cada uma](/demo/screens/bot-log.png)

---

## Retrospectivas

A aba **Retrospectivas** existe só na tela de Estatísticas, durante a partida. Na virada de cada ano, ela ganha um resumo do ano que passou. Antes disso, mostra "Nada por aqui ainda", e a primeira retrospectiva chega no primeiro pregão do ano seguinte.

![A retrospectiva de 2022, com o retorno do ano contra o CDI e o Ibovespa e as barras de cada mês](/demo/screens/retrospectives.png)

Cada linha da lista abre o resumo do ano: o patrimônio do começo ao fim do ano, a rentabilidade comparada com o CDI e o Ibovespa, o gráfico de rentabilidade mês a mês, o melhor mês, a maior queda ou o pior mês e os aportes do ano.
