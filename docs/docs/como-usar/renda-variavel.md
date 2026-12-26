---
description: Como comprar e vender ações, FIIs, ETFs e cripto, abrir a boleta, acompanhar a posição e receber proventos.
---

# Renda variável

Renda variável é o investimento cujo retorno não é fixo: o preço sobe e desce com o mercado, e a empresa ou o fundo ainda pode pagar proventos. Esta página mostra como abrir um ativo, enviar uma ordem, acompanhar a posição e receber dividendos.

![A lista de ativos da renda variável](/demo/screens/stocks.png)

## O que se negocia aqui

A lista da **Renda Variável** reúne quatro classes de ativos:

- ações, partes de uma empresa negociadas na bolsa (VALE3, PETR4, BBAS3);
- FIIs, fundos imobiliários que investem em imóveis ou em títulos imobiliários (XPML11, HGLG11);
- ETFs, fundos que replicam um índice (o BOVA11 replica o Ibovespa);
- cripto, importada do Yahoo Finance (BTC-USD), com o preço convertido de dólar para real pela PTAX do dia. É a única classe que se compra em fração, como 0,5 ou 0,001 de uma unidade, com até oito casas decimais.

Ações, FIIs e ETFs só existem em quantidade inteira.

### Ativos nacionais e internacionais

Cada ativo é **Nacional** ou **Internacional**, e a lista mostra a bandeira dos Estados Unidos ao lado do código dos internacionais (um BDR, uma ação cotada em dólar, o `IVVB11`). O filtro **Nacional** / **Internacional** acima da tabela separa os grupos; sem nenhum marcado, aparecem todos.

Na partida com a expansão Governo, a origem pesa no preço. O ativo nacional anda com a bolsa daqui, que sofre com a Selic, o prêmio de risco, o PIB e os impostos. O internacional anda só com o dólar da partida: quando um governo irresponsável faz o prêmio de risco subir, o dólar sobe, o ativo de fora se valoriza em reais e a bolsa daqui cai. Com o dólar 20% acima da história, um ativo internacional vale 20% mais em reais do que valeria sem o governo. Sem a expansão Governo, o preço é o da história e a origem serve só de rótulo.

O encadeamento entre governo, dólar e bolsa está em [Medidas e economia](../como-funciona/governo-medidas-e-economia.md). O host ou um promovido troca a origem de um ativo na [Central de dados](./central-de-dados.md#origem-do-ativo).

## Enviar uma ordem

![O card Nova ordem com uma compra de R$ 3.000 em PETR4](/demo/screens/stock-order.png)

1. Abra **Renda Variável** e clique na linha do ticker.
2. Na tela do ativo, use o card **Nova ordem** e escolha **Comprar** ou **Vender**.
3. Escolha o tipo: **A mercado** executa já, ao melhor preço do livro; **Limitada** espera o preço que você fixou. A explicação de cada tipo, com exemplos, está em [Tipos de ordem](../referencia/tipos-de-ordem.md).
4. Informe a **Quantidade**. O atalho **Máx** preenche o que o caixa paga ou, na venda, o que você tem na posição.
5. Na ordem **Limitada**, informe o **Preço limite**.
6. Clique no botão de confirmação, que já traz a conta: **Comprar 300 PETR4** ou **Vender 300 PETR4**.

Alguns detalhes da compra a mercado:

- O campo alterna entre **Quantidade** e **Valor**. Por valor, a boleta mostra a quantidade como estimada (≈) e a compra leva o que o valor paga ao preço da execução, sem passar dele. Com **Máx**, o campo troca para **Valor** e preenche o caixa inteiro em reais, e você ainda edita antes de enviar. Os atalhos de 25% e 50% valem em reais, como parte do caixa.
- Se o preço subir entre o clique e a execução e o caixa não pagar mais a quantidade pedida, a compra leva a maior quantidade que cabe. Só é recusada, com "Saldo insuficiente", se nem uma unidade couber.

![O Livro de ofertas de um ativo, com a melhor compra, a melhor venda e a ordem a mercado](/demo/screens/order-book.png)

Para a ordem só ir ao livro quando o preço tocar um nível, ligue **Esperar um gatilho (stop)** e informe o **Preço do gatilho**. Com a ordem **Limitada**, o **Preço limite depois do gatilho** vale a partir daí. O cabeçalho do card mostra o selo **Stop** ou **Stop limitada**, e a ordem fica no livro até executar ou ser cancelada.

Na compra pela conta pessoal ou pela [gestora](./gestoras.md#alavancar-pela-gestora), **Comprar com margem** faz a corretora emprestar o que o caixa não cobre. O botão vira **Comprar com margem**, e o resumo mostra o caixa agora e depois, o empréstimo, os juros de um mês e o preço da chamada de margem. Como a margem e a venda a descoberto funcionam, e o que custam, está em [Venda a descoberto e compra com margem](../referencia/tipos-de-ordem.md#venda-a-descoberto-e-compra-com-margem); o acréscimo de juro sobre a Selic é definido no [lobby](../referencia/regras-da-partida.md#alavancagem).

## Vender

A venda usa o mesmo card **Nova ordem**. Com **Vender** selecionado, o **Máx** considera só a quantidade que você tem na posição, e o card mostra o **IR estimado nessa venda**. As regras do imposto estão em [Impostos](../referencia/impostos.md#renda-variável).

Ações que você emprestou na Carteira não saem enquanto não voltarem: a boleta recusa com "N ações estão emprestadas; peça a devolução". O empréstimo está em [Emprestar minhas ações](./carteira.md#emprestar-minhas-ações).

### Alvo e proteção

Quem tem ações livres encontra no card a terceira opção de tipo, **Alvo e proteção**: a boleta mostra uma escada com o **Alvo** no alto, o preço de hoje no meio e a **Proteção** embaixo, cada um com a distância até hoje. O alvo vende quando o preço sobe até onde você quer realizar o ganho; a proteção vende quando ele cai até a perda que você aceita. Quando uma executa, a outra é cancelada.

![Programando alvo e proteção para 100 PETR4 e vendo o par em Suas ordens](/demo/gifs/target-stop.gif)

Há dois atalhos para chegar a esse par. Na compra e na venda a descoberto, o interruptor **Com alvo e proteção** arma o par assim que a ordem de entrada executar. E, logo depois de comprar, a faixa **Comprou N TICKER a R$ X** traz o botão **Programar saída**, que leva a boleta direto à opção. Quem está vendido a descoberto vê a mesma opção na aba **Comprar**, com a escada invertida, e a faixa **Vendeu N TICKER a R$ X** traz o mesmo atalho. Na lista **Suas ordens**, o par aparece como uma entrada só, com o selo **OCO** e o botão **Cancelar par**; o par de recompra leva o selo **Compra**.

As regras do par (reserva única das ações, o que acontece no pregão que toca os dois preços, execução parcial) estão em [Alvo e proteção](../referencia/tipos-de-ordem.md#alvo-e-proteção-oco).

## Acompanhar a posição e as ordens

Na tela do ativo, os cards que mais importam depois de comprar são:

- **Sua posição**, com a quantidade em carteira, o preço médio e o resultado. Quando a operação usa margem, o card mostra a **Chamada de margem** assim que ela chega.
- **Livro de ofertas**, com as ofertas de compra e de venda abertas e o spread. Quem põe as ofertas ali e o que o spread significa estão em [Preço e ofertas](../como-funciona/preco-e-ofertas.md).
- **Suas ordens**, com as abas **Abertas** e **Histórico**, o status de cada ordem e o botão de cancelar as que ainda estão pendentes.

Ativos de empresa estatal e cotas de gestora ganham cards próprios. A estatal fundada na partida mostra o valor justo, os dividendos dos 12 últimos meses, o lucro e o dividendo de um ano por vez (um seletor troca o ano, e a barra de cada mês diz por que o dividendo foi aquele), o preço contra o valor justo desde a fundação, os acionistas e a política de dividendos. A que já existia na bolsa mostra os dividendos de 12 meses e a política. Quem escolhe a política é o presidente, que a muda no botão **Mudar** da própria página. A cota mostra a gestora, os rendimentos pagos e, quando há emissão aberta, a oferta pública em andamento; os detalhes estão em [Gestoras](./gestoras.md).

Quando o host liga o impacto de preço no lobby, as ordens dos jogadores movem os preços dos pregões seguintes. Como isso funciona está em [Impacto de preço](../como-funciona/preco-e-ofertas.md#impacto-de-preço).

## Gráfico em tela cheia

No card **Histórico de Preços**, o botão **Tela cheia** abre o gráfico ocupando a janela, com a boleta numa coluna estreita ao lado: dá para analisar e enviar a ordem sem sair do gráfico. **Esc** fecha a tela cheia.

No topo ficam o ativo, com nome, cotação e variação do dia, e a legenda da vela sob o cursor (dia, abertura, máxima, mínima, fechamento com a variação contra o pregão anterior e volume; sem o cursor, mostra o último pregão). Abaixo, a faixa de controles reúne o período, **Linha | Velas**, **Normal | Log** e a comparação, mais os botões **Padrões de vela** e **Indicadores**, cada um com a contagem de itens ligados. **Ir pro dia de hoje** volta o gráfico ao pregão atual. Os indicadores e o **Resumo técnico** estão em [Indicadores técnicos](../referencia/indicadores-tecnicos.md).

O grupo **Normal | Log** troca o eixo de preço entre a escala comum e a logarítmica, em que variações iguais em % têm a mesma altura. O seletor **Comparar com** coloca outro ativo ou o Ibovespa no mesmo gráfico, em escala de %; a escala fica travada enquanto a comparação estiver ligada e volta ao que era com **Sem comparação**.

### Ferramentas de desenho

A coluna à esquerda do gráfico traz as ferramentas, em dois grupos, **Desenhar** e **Medir**. O botão no topo da coluna recolhe os nomes e deixa só os ícones; a dica ao passar o mouse mostra nome e tecla.

| Ferramenta         | Tecla | Como desenhar                                                |
| ------------------ | ----- | ------------------------------------------------------------ |
| Linha de tendência | T     | Clique no ponto de partida e no de chegada                   |
| Linha horizontal   | H     | Um clique marca o preço                                      |
| Canal              | C     | Dois cliques traçam a linha; o terceiro define a paralela    |
| Retângulo          | R     | Clique em dois cantos opostos                                |
| Fibonacci          | F     | Clique no início e no fim do movimento: os níveis aparecem   |
| Texto              | A     | Clique onde a nota fica, escreva e confirme com **Enter**    |
| Régua              | M     | Clique em dois pontos: mostra a variação em % e os pregões   |

**Esc** cancela o desenho em andamento ou a ferramenta escolhida. Para mexer num desenho, clique nele: arraste o corpo para mover tudo ou um ponto para ajustar; **Delete**, **Backspace** ou o clique direito o apagam. O ímã (tecla **I**) gruda o ponto no valor da vela mais próximo. A régua não é salva e some no próximo clique ou com **Esc**. **Apagar todos**, no pé da coluna, pede confirmação. Os desenhos são por partida e por ativo e ficam salvos ao voltar ao gráfico.

## Proventos e desdobramentos

Nas ações, FIIs e ETFs com histórico importado pelo Yahoo Finance, a partida aplica o que a empresa fez, no dia em que o mercado real aplicou (a data ex).

### Dividendos

O dividendo é a parte do lucro que a empresa reparte entre os acionistas. Na data ex, o caixa recebe o dividendo por ação vezes a quantidade que você tinha na abertura do dia, truncado ao centavo: um dividendo de R$ 0,45 e 150 ações dão R$ 67,50. Quem não tem a ação não recebe nada.

O dividendo acompanha o preço da partida. Com a bolsa na metade da história, a ação vale metade e o provento também, e o rendimento continua o mesmo: um dividendo de R$ 0,44 numa ação que o governo levou de R$ 4,40 a R$ 2,20 paga R$ 0,22.

Na data ex, o preço da ação cai mais ou menos o valor pago. Por isso receber dividendo não é ganho de graça: o patrimônio sobe no caixa e desce na ação. O valor entra no [Extrato](./extrato.md) com o nome do ativo.

Todo provento é isento de IR no simulador. O JCP (juros sobre capital próprio) é tratado como dividendo, embora na vida real pague 15% retidos na fonte; é uma simplificação.

Dois números ajudam a comparar pagadores:

- O dividend yield (DY) é o dividendo dos últimos 12 meses sobre o preço de hoje. R$ 1,40 pagos em um ano por uma ação de R$ 29,85 dão 4,7% ao ano. Acima de uns 6% é um pagador alto; perto de 0%, a ação quase não paga.
- O yield on cost (YoC) é o mesmo provento sobre o seu preço médio. Se você pagou R$ 20,00 e a ação rendeu R$ 1,40, são 7,0%, mesmo com o DY de 4,7%.

Na tela do ativo, o card **Proventos e eventos** lista cada provento e desdobramento até hoje da partida, com as ações que você tinha e o que caiu no caixa. Eventos de antes da partida aparecem com "—", porque você ainda não podia receber. O gráfico marca cada data com **P** (provento) e **D** (desdobramento ou grupamento). A cada pregão com proventos, você recebe um aviso só, somando tudo; ele e o aviso de desdobramento se ligam e desligam em **Proventos e desdobramentos**, nas preferências de avisos.

As manchetes do [Jornal](./jornal.md) que citam o ativo aparecem como um selo **N** na base do gráfico, no pregão em que saíram. Verde é manchete de alta, vermelho é de queda e cinza é sem variação. Com mais de uma manchete no dia, o selo mostra quantas são, e ao passar o mouse uma caixa lista até 3 e resume o resto em "mais N". O selo segue as preferências do Jornal: o tipo de manchete desligado não aparece.

### Desdobramentos

O desdobramento divide cada ação em várias, sem mudar o valor da empresa nem o da sua posição. Num 2 para 1, 100 ações a R$ 10 (R$ 1.000) viram 200 ações a R$ 5 (R$ 1.000). O preço médio acompanha, de R$ 10 para R$ 5, e o custo total continua R$ 1.000. O agrupamento é o inverso: num 10 para 1, 100 ações a R$ 2 viram 10 a R$ 20.

Na bonificação (como 10% de ações novas) a conta pode deixar uma fração: 15 ações com 10% a mais dão 16,5. Como ações, FIIs e ETFs só existem em quantidade inteira, a fração (0,5) é vendida ao preço de fechamento do dia e o dinheiro vai ao caixa. A venda aparece no histórico como **venda de fração** e entra na conta do imposto como venda. A cripto guarda a fração.

No dia do desdobramento, as ordens abertas da ação são canceladas, porque o preço limite delas deixa de fazer sentido com o preço novo. Quando há dividendo e desdobramento no mesmo dia, o dividendo é pago sobre a quantidade já desdobrada. O DY de 12 meses ajusta os proventos de antes do desdobramento: R$ 1,00 pago antes de um 2 para 1 conta como R$ 0,50 na quantidade de hoje.

## Opções

Na partida com a regra **Opções e futuros** ligada, a página de cada ação e ETF ganha a aba **Opções**, para proteger o que você tem, apostar na alta ou na queda e receber um valor na hora. Veja [Opções e futuros](./opcoes-e-futuros.md).

## Estratégias automáticas

Quem prefere que o jogo opere por regra, e não ordem a ordem, encontra a página **Estratégias**, descrita em [Estratégias](./estrategias.md). Para ver o que cada ativo rende ao longo do tempo, use a [Carteira](./carteira.md); para guardar o caixa com risco menor, veja a [Renda fixa](./renda-fixa.md).
