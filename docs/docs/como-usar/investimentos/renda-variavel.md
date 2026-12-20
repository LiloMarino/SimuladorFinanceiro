---
sidebar_position: 1
---

# Renda Variável

Aprenda a investir em ações, FIIs, ETFs e cripto no simulador.

![A lista de ativos da renda variável](/demo/screens/stocks.png)

## O que é Renda Variável?

**Renda Variável** são investimentos cujo retorno não é fixo e varia conforme o desempenho do mercado. No Brasil, os principais ativos de renda variável são:

- **Ações:** Partes de uma empresa negociadas na bolsa (ex: VALE3, PETR4, BBAS3)
- **FIIs (Fundos Imobiliários):** Fundos que investem em imóveis ou títulos imobiliários (ex: XPML11, HGLG11)
- **ETFs (Exchange Traded Funds):** Fundos que replicam índices de mercado (ex: BOVA11 replica o Ibovespa)
- **Cripto:** Criptomoedas importadas pelo Yahoo Finance (ex: BTC-USD), com o preço convertido de dólar para real pela PTAX do dia. É a única classe que se compra em fração, como 0,5 ou 0,001 de uma unidade, com até oito casas decimais

**Características:**
- 💹 Retorno varia conforme mercado
- 📊 Maior potencial de ganho
- ⚠️ Maior risco (volatilidade)
- 💰 Possibilidade de dividendos/proventos

### Ativos nacionais e internacionais

Cada ativo é **Nacional** ou **Internacional**, e a listagem mostra a bandeira dos Estados Unidos ao lado do código dos internacionais (ex.: um BDR, uma ação cotada em dólar, o `IVVB11`). O filtro **Nacional** / **Internacional** acima da tabela separa os grupos; sem nenhum marcado, aparecem todos.

Na partida com a expansão Governo, a diferença pesa no preço. O ativo nacional anda com a bolsa daqui: SELIC, prêmio de risco, PIB e impostos. O internacional anda só com o **dólar da partida** (veja [A economia interligada](../governo.md#a-economia-interligada)): quando um governo irresponsável faz o prêmio de risco subir, o dólar sobe e o ativo de fora se valoriza em reais, enquanto a bolsa daqui cai. Ex.: com o dólar 20% acima da história, um ativo internacional vale 20% mais em reais do que valeria sem o governo. Sem a expansão Governo, o preço é o da história, e a origem só serve de rótulo. O host troca a origem de um ativo na [Central de dados](../importacao-ativos.md#origem-do-ativo).

---

## Sistema de Ordens

O simulador utiliza um sistema realista de ordens para compra e venda de ativos de renda variável.

![O card Nova ordem com 300 ações de PETR4](/demo/screens/stock-order.png)

### Tipos de Ordem

#### Ordem a Mercado

Uma **ordem a mercado** é executada imediatamente ao **melhor preço disponível** no momento.

**Quando usar:**
- Quando você quer garantir a execução imediata
- Quando o preço não é tão importante quanto a velocidade
- Em ativos com alta liquidez

**Como funciona:**
1. Você coloca uma ordem de compra/venda a mercado
2. O sistema busca a melhor oferta disponível no livro de ofertas
3. A ordem é executada instantaneamente ao preço da melhor oferta

Se o preço subir entre o clique e a execução e o caixa não pagar mais a quantidade pedida, a compra a mercado leva a maior quantidade que cabe no caixa. Só é recusada, com "Saldo insuficiente", se nem uma unidade couber.

**Vantagens:**
- ✅ Execução garantida (se houver liquidez)
- ✅ Imediata

**Desvantagens:**
- ⚠️ Você não controla o preço exato
- ⚠️ Pode ser executada a um preço pior que o esperado em ativos com baixa liquidez

**Exemplo:**
```
Ativo: VALE3
Melhor oferta de venda: R$ 65,50
Sua ordem: Comprar 100 VALE3 a mercado
Resultado: Compra executada a R$ 65,50 (ou próximo)
```

---

#### Ordem Limitada

Uma **ordem limitada** só é executada se o preço atingir o valor **especificado por você** (ou melhor).

**Quando usar:**
- Quando você quer controlar o preço máximo de compra (ou mínimo de venda)
- Quando você não tem pressa e pode esperar o preço ideal
- Para aproveitar movimentos de preço específicos

**Como funciona:**
1. Você especifica um preço limite
2. A ordem fica no livro de ofertas aguardando
3. Só é executada quando há uma contrapartida ao seu preço (ou melhor)

**Vantagens:**
- ✅ Controle total sobre o preço
- ✅ Pode conseguir preços melhores
- ✅ Não há surpresas

**Desvantagens:**
- ⚠️ Pode nunca ser executada se o preço não for atingido
- ⚠️ Pode ser executada apenas parcialmente, deixando você com uma posição incompleta

:::info
**Execução parcial** significa que apenas parte da quantidade solicitada é negociada.

Exemplo:  
Você envia uma ordem para comprar 100 ações a R$ 10,00, mas só existem 30 ações disponíveis nesse preço.  
Resultado: você compra 30 ações e as outras 70 ficam aguardando no livro de ofertas.

Isso pode exigir ajustes manuais e impactar sua estratégia.
:::

**Exemplo:**
```
Ativo: VALE3
Preço atual: R$ 65,50
Sua ordem: Comprar 100 VALE3 com limite de R$ 65,00
Resultado: Ordem aguarda no livro até VALE3 cair para R$ 65,00 ou menos
```

---

### Diferenças Entre Ordem a Mercado e Ordem Limitada

| Característica           | Ordem a Mercado           | Ordem Limitada                |
| ------------------------ | ------------------------- | ----------------------------- |
| **Execução**             | Imediata                  | Quando preço atingir o limite |
| **Controle de Preço**    | Não                       | Sim                           |
| **Garantia de Execução** | Alta (se houver liquidez) | Não garantida                 |
| **Melhor para**          | Urgência, ativos líquidos | Controle de preço, estratégia |

---

### Impacto de Preço

Quando o host liga o **Impacto de preço das ordens** no [lobby](/como-usar/lobby#impacto-de-preço-das-ordens), as ordens dos jogadores passam a mover o preço dos pregões seguintes, como no mercado real: comprar muito de um ativo pouco negociado encarece esse ativo. Desligado, os preços seguem exatamente o histórico.

**Quanto o preço se move:**

```
impacto = k × √(quantidade líquida do dia ÷ volume médio diário)
```

- **Quantidade líquida do dia:** compras menos vendas de todos os jogadores naquele ativo, naquele dia. Comprar sobe o preço; vender desce.
- **Volume médio diário:** a média de ações negociadas por dia nos últimos 20 pregões. Serve de régua: 1.000 ações é muito para um ativo que negocia 5.000 por dia e quase nada para um que negocia 50 milhões.
- **k (intensidade):** configurado no lobby. O modo **Realista** usa 0,02, próximo do que se mede no mercado real, e o **Forte** usa 0,05.

Exemplos com k = 0,02 num ativo com volume médio de 1.000.000 de ações por dia:

| Compra no dia | Parcela do volume médio | Preço no pregão seguinte |
| ------------- | ----------------------- | ------------------------ |
| 100 ações     | 0,01%                   | +0,02%                   |
| 100.000 ações | 10%                     | +0,63%                   |
| 1.000.000     | 100%                    | +2,00%                   |

A raiz quadrada faz o impacto crescer menos que a ordem: quadruplicar a compra só dobra o impacto. E como a conta usa o total do dia, dividir uma ordem em várias menores no mesmo dia dá o mesmo resultado; se um jogador vende para outro a mesma quantidade, uma ordem anula a outra.

**Como o preço volta ao histórico:**

A ordem não mexe no preço do próprio dia, onde o custo dela já aparece ao consumir as ofertas do livro. O impacto vale cheio no pregão seguinte e diminui pela curva (1 − t/T)², em que t conta os pregões a partir desse primeiro (que tem t = 0) e T é o valor configurado no lobby (20 no modo Realista, 40 no Forte):

| Pregão depois da ordem | 1º   | 5º  | 10º | 15º | 20º  | 21º |
| ---------------------- | ---- | --- | --- | --- | ---- | --- |
| Impacto que resta      | 100% | 64% | 30% | 9%  | 0,3% | 0%  |

Impactos de dias diferentes se somam, cada um sumindo no seu ritmo. Se ninguém operar mais o ativo, o preço converge de volta ao histórico: o efeito de uma ordem dura T pregões.

O preço com impacto é o mesmo em toda a simulação: na lista de ativos, no gráfico, no livro de ofertas, na carteira e no ranking.

---

## Operações Básicas

### Abrir um ativo e enviar ordens

1. Acesse **Renda Variável** para ver a lista de ativos.
2. Encontre o ticker desejado e clique na linha dele.
3. Na tela de detalhes do ativo, use o card **Nova ordem** para:
   - Escolher entre **Comprar** e **Vender**.
   - Escolher o tipo de ordem: **A mercado** ou **Limitada**.
   - Informar a **Quantidade** (use **Máx** para preencher o limite disponível). Na compra a mercado, o **Máx** troca o campo para **Valor** e preenche o caixa inteiro em reais, e você ainda pode editar antes de enviar.
   - Na compra a mercado, alternar entre **Quantidade** e **Valor** no rótulo do campo. Por valor, a boleta mostra a quantidade como estimada (≈) e a compra leva o que o valor paga ao preço da execução, sem passar dele; 25% e 50% valem em reais, como parte do caixa.
   - Informar o **Preço limite** quando a ordem for **Limitada**.
   - Ligar **Esperar um gatilho (stop)** para a ordem só ir ao livro quando o preço tocar o **Preço do gatilho**; com a ordem **Limitada**, o **Preço limite depois do gatilho** vale a partir daí. O cabeçalho do card mostra o selo **Stop** ou **Stop limitada**, e a ordem fica no livro até executar ou ser cancelada.
   - Na compra pela conta pessoal, ligar **Comprar com margem** para a corretora emprestar o que o caixa não cobre. O botão vira **Comprar com margem**, e o resumo mostra o caixa agora e depois, o empréstimo, os juros de um mês e o preço da chamada de margem.
4. Clique no botão de confirmação, que traz a conta: **Comprar 300 PETR4** ou **Vender 300 PETR4**.

### Vender ações

A venda é feita no mesmo card **Nova ordem**. Ao selecionar **Vender**, o botão **Máx** considera apenas a quantidade que você já possui na posição. O card mostra também o **IR estimado nessa venda**.

Quem vende ações livres encontra no card a terceira opção de tipo, **Alvo e proteção**: a boleta mostra uma escada com o **Alvo** no alto, o preço de hoje no meio e a **Proteção** embaixo, cada um com a distância até hoje. Logo depois de comprar, a faixa **Comprou N TICKER a R$ X** traz o atalho **Programar saída**, que leva a boleta direto a essa opção. Na lista **Suas ordens**, o par aparece como uma entrada só, com o selo **OCO** e o botão **Cancelar par**.

Quem está vendido a descoberto encontra a mesma opção na aba **Comprar**, para recomprar: a escada fica invertida, com a **Proteção** no alto (recompra a mercado se o preço subir), o preço de hoje no meio e o **Alvo** embaixo (recompra mais barato se o preço cair). A boleta abre com a quantidade vendida que ainda não tem recompra aberta, e você pode digitar menos. Logo depois de uma venda que abre ou aumenta a posição vendida, a faixa **Vendeu N TICKER a R$ X** traz o atalho **Programar saída**. Na lista **Suas ordens**, o par de recompra aparece com o selo **Compra**.

### Proteger uma posição com alvo e proteção (ordem OCO)

A ordem **OCO** envia duas saídas da mesma posição de uma vez: o **alvo**, que vende quando o preço sobe até onde você quer realizar o ganho, e a **proteção**, que vende quando o preço cai até o limite de perda que você aceita. Quando uma executa, a outra é cancelada.

Exemplo: você comprou 100 ações a R$ 40,00. Com o alvo em R$ 45,00 e a proteção em R$ 38,00, o par fica no livro:

- Se o preço chega a R$ 45,00 e o alvo vende as 100, a proteção é cancelada e as ações saem com ganho de R$ 5,00 cada.
- Se o preço cai a R$ 38,00, a proteção vende a mercado e o alvo é cancelado: a perda fica perto de R$ 2,00 por ação (a venda a mercado pode sair um pouco abaixo do gatilho se o preço andar rápido).

Como o par funciona:

- **Uma reserva só.** As duas ordens protegem as mesmas ações; elas ficam reservadas uma vez, e o que sobra volta para a posição livre quando o par termina.
- **Alvo e proteção ficam de lados opostos do preço atual**: o alvo acima e a proteção abaixo na posição comprada, o contrário na posição vendida a descoberto.
- **A OCO é para quem já tem posição.** Na posição comprada o par é de duas vendas; na vendida, de duas recompras, que usam a garantia da venda como qualquer ordem de recompra. A quantidade é informada em unidades (sem valor em reais), e a ordem não usa margem. Pela boleta, o par de venda vem com todas as ações livres já preenchidas, e o par de recompra com o vendido que ainda não tem recompra aberta; você pode digitar menos.
- **A proteção fica do lado de cá da chamada de margem.** Na posição vendida a proteção (que recompra na alta) fica abaixo do preço da chamada de margem; na posição comprada com margem, a proteção (que vende na queda) fica acima dele. Do outro lado a chamada encerra a posição antes, e a proteção nunca dispararia: o campo mostra o preço da chamada e a ordem não sai.
- **Os ganhos da recompra se medem sobre o preço médio da venda.** Recomprar no alvo, abaixo dele, é lucro; a proteção que dispara é prejuízo aproximado, porque a recompra é a mercado e, numa alta forte, sai acima do gatilho.
- **O par entra inteiro ou não entra.** Se uma das duas ordens for inválida (lado errado do preço, quantidade acima da posição), nenhuma é enviada.
- **Cancelar uma cancela as duas.**
- **No pregão que toca o alvo e a proteção, a proteção vence.** A vela passa pelos dois preços e não há como saber qual veio primeiro, então o jogo escolhe o caso prudente: a proteção dispara e o alvo é cancelado.
- **Execução parcial.** Se o alvo vende só parte (digamos 40 de 100), a proteção passa a cobrir as 60 que sobraram. Se a proteção dispara a mercado e vende só parte, o alvo encolhe na mesma quantidade e continua no livro com o resto, como uma ordem limitada comum.
- **Proteção stop limitada.** Ao disparar, ela vira uma ordem limitada no preço informado, o alvo é cancelado e as ações reservadas passam a ser dela.

### Acompanhar posição e ordens

Na tela de detalhes do ativo, você encontra:
- **Posição**: a quantidade em carteira, o preço médio e o resultado.
- **Ordens**: as abas **Abertas** e **Histórico**, com o status de cada ordem e a opção de cancelar as suas ordens que ainda estão pendentes.

### Gráfico em tela cheia

No card **Histórico de Preços**, o botão **Tela cheia** abre o gráfico do ativo ocupando a janela, com a boleta numa coluna estreita ao lado: dá para analisar e enviar a ordem sem sair do gráfico. A tela cabe inteira na janela, sem rolagem: o gráfico usa o espaço que sobra e divide a altura entre o preço e os painéis de indicador. **Esc** fecha a tela cheia.

**Cabeçalho e controles.** No topo ficam o ativo, com nome, cotação e variação do dia, e a legenda da vela sob o cursor. Abaixo, a faixa de controles reúne o período, **Linha | Velas**, **Normal | Log** e a comparação à esquerda, e os botões de camada **Padrões de vela** e **Indicadores** à direita; cada botão mostra quantos itens estão ligados e abre o seu painel. Sobre o gráfico, os chips mostram o preço, as médias e o aviso dos padrões de vela, e a legenda dos selos de provento, desdobramento ou grupamento e notícia fica na mesma linha, à direita. **Ir pro dia de hoje** (**Hoje**) fica no canto onde o eixo do tempo encontra a escala de preço.

**Ferramentas de desenho** (coluna à esquerda do gráfico, com o nome e a tecla de cada uma, em dois grupos: **Desenhar** e **Medir**). O botão no topo da coluna recolhe os nomes e deixa só os ícones; nesse caso, a dica ao passar o mouse mostra o nome e a tecla:

| Ferramenta         | Tecla | Como desenhar                                                |
| ------------------ | ----- | ------------------------------------------------------------ |
| Linha de tendência | T     | Clique no ponto de partida e no de chegada                   |
| Linha horizontal   | H     | Um clique marca o preço                                      |
| Canal              | C     | Dois cliques traçam a linha; o terceiro define a paralela    |
| Retângulo          | R     | Clique em dois cantos opostos                                |
| Fibonacci          | F     | Clique no início e no fim do movimento: os níveis aparecem   |
| Texto              | A     | Clique onde a nota fica, escreva e confirme com **Enter**    |
| Régua              | M     | Clique em dois pontos: mostra a variação em % e os pregões   |

- **Esc** cancela o desenho em andamento ou a ferramenta escolhida.
- Para mexer num desenho, clique nele: arraste o corpo para mover tudo ou um ponto para ajustar. **Delete**, **Backspace** ou o clique direito apagam o desenho.
- O **ímã** (tecla **I**) gruda o ponto no valor da vela mais próximo (abertura, máxima, mínima ou fechamento).
- A **régua** não é salva: ela some no próximo clique ou com **Esc**.
- **Apagar todos**, no pé da coluna, pede confirmação antes de limpar o ativo.
- Os desenhos são por partida e por ativo: ficam salvos ao voltar ao gráfico. No gráfico, eles aparecem em grafite, para não se confundir com as médias.

**Escala e comparação.** O grupo **Normal | Log** troca o eixo de preço entre a escala comum e a logarítmica, que mostra variações iguais em % com a mesma altura. O seletor **Comparar com** coloca outro ativo ou o Ibovespa no mesmo gráfico; a comparação usa a escala em %, então a escolha da escala fica travada enquanto ela estiver ligada e volta ao que era quando você escolhe **Sem comparação**.

Ao passar o mouse sobre o gráfico, a legenda do cabeçalho mostra o dia, a abertura, a máxima, a mínima, o fechamento com a variação contra o pregão anterior e o volume do pregão sob o cursor. Sem o cursor sobre o gráfico, ela mostra o último pregão.

---

## Dividendos e desdobramentos

Nas ações, FIIs e ETFs com histórico importado pelo Yahoo Finance, a partida aplica o que a empresa fez, no dia em que o mercado real aplicou (a data ex).

### Dividendos

O **dividendo** é a parte do lucro que a empresa reparte entre os acionistas. Na data ex, o caixa de cada jogador recebe **dividendo por ação × quantidade que ele tinha na abertura do dia**, truncado ao centavo. Ex.: um dividendo de R$ 0,45 e 150 ações dão R$ 67,50. Quem não tem a ação não recebe nada.

- O dividendo acompanha o preço da partida: o valor guardado de cada provento é multiplicado pelo mesmo fator da bolsa que escala o preço da ação naquele dia. Com a bolsa a metade da história, a ação vale metade e o provento também, e o DY continua o mesmo. Ex.: um dividendo de R$ 0,44 numa ação que o governo levou de R$ 4,40 a R$ 2,20 paga R$ 0,22.
- O preço da ação cai, na data ex, mais ou menos o valor pago. É por isso que receber dividendo não é ganho de graça: o patrimônio sobe no caixa e desce na ação.
- O dividendo aparece no extrato do caixa com o nome do ativo.
- **Todo provento é isento de IR no simulador.** O JCP (juros sobre capital próprio) é tratado como dividendo: na vida real ele paga 15% de IR retido na fonte, e o simulador não cobra isso. É uma simplificação.
- O **dividend yield (DY)** é o dividendo de 12 meses sobre o preço de hoje: R$ 1,40 pagos em um ano por uma ação de R$ 29,85 dão 4,7% ao ano. Acima de uns 6% é um pagador alto; perto de 0%, a ação quase não paga.
- O **yield on cost (YoC)** é o mesmo provento sobre o **seu preço médio**: se você pagou R$ 20,00 e a ação rendeu R$ 1,40, são 7,0%, mesmo com o DY de 4,7%.
- Na página do ativo, o card **Proventos e eventos** lista cada provento e desdobramento até hoje da partida, com as ações que você tinha e o que caiu no caixa. Eventos de antes de a partida começar aparecem com "—", porque você ainda não podia receber. O gráfico marca a data de cada um com **P** (provento) e **D** (desdobramento ou grupamento).
- As manchetes do Jornal que citam o ativo aparecem no gráfico como um selo **N** na base, no pregão em que saíram, com ou sem as dicas de análise técnica e tanto no gráfico do card quanto na tela cheia. O selo é verde quando a manchete é de alta e vermelho quando é de queda; sem variação, fica cinza. Com mais de uma manchete no dia, o selo mostra quantas são e a cor vem da que mais mexeu no preço. No dia que também tem provento ou desdobramento, o selo da notícia fica acima do outro. Ao passar o mouse sobre o pregão, uma caixa lista até 3 manchetes do dia e resume o resto em "mais N". O selo segue as preferências do Jornal: o tipo de manchete que você desligou não aparece, e o tipo marcado como "só para ativos da carteira" aparece só se você tem o ativo.
- A cada pregão com proventos você recebe **um aviso só**, somando tudo. Ele e o aviso de desdobramento se ligam e desligam em **Proventos e desdobramentos**, nas preferências de avisos.

### Desdobramentos

O **desdobramento** divide cada ação em várias, sem mudar o valor da empresa nem o da sua posição. Num 2 para 1, 100 ações a R$ 10 (R$ 1.000) viram 200 ações a R$ 5 (R$ 1.000). O **preço médio** da posição acompanha: de R$ 10 para R$ 5, e o custo total continua R$ 1.000.

- O DY de 12 meses ajusta os proventos de antes de um desdobramento: R$ 1,00 pago antes de um 2 para 1 conta como R$ 0,50 na quantidade de hoje.
- O **agrupamento** é o inverso: num 10 para 1, 100 ações a R$ 2 viram 10 a R$ 20.
- Na **bonificação** (como 10% de ações novas), a conta pode sobrar uma fração de ação: 15 ações com 10% a mais dão 16,5. Ações, FIIs e ETFs só existem em quantidade inteira, então a fração (0,5) é vendida ao preço de fechamento do dia e o dinheiro vai ao caixa. Essa venda aparece no histórico como **venda de fração** e entra na conta do imposto como uma venda. A cripto guarda a fração.
- As **ordens abertas** da ação são canceladas no dia do desdobramento, porque o preço limite delas deixa de fazer sentido com o preço novo.
- Quando há dividendo e desdobramento no mesmo dia, o dividendo é pago sobre a quantidade já desdobrada.

---

## Venda a descoberto e compra com margem

Na boleta de **ações, FIIs, ETFs e BDRs**, a conta pessoal pode operar com dinheiro ou ações emprestados. Cripto, estratégias, bots e fundos não usam essa opção.

- **Venda a descoberto:** você vende ações que não tem, esperando recomprá-las mais baratas. Com **Vender** e quantidade acima do que você possui, a boleta troca o botão para **Vender a descoberto**. A posição passa a ser **negativa** (ex.: -100 PETR4) e o ganho é a diferença entre o preço da venda e o da recompra.
- **Compra com margem:** você compra com dinheiro emprestado. Ligue **Comprar com margem** na compra: metade do valor é sua e o resto é emprestado, com juro da Selic do dia mais o acréscimo definido no [lobby](../lobby.md#alavancagem).

Essas operações só vão com a **confirmação explícita** da boleta, que mostra a garantia, o custo por mês e o preço da chamada de margem antes de você enviar.

### Sua parte na operação

A **Sua parte** mede quanto do valor da posição é seu, e não do mercado:

```
Sua parte = (garantia + valor comprado − empréstimo − valor vendido) ÷ valor da posição
```

Ela abre em **50%**. Quando o preço anda contra você, a parte cai; quando anda a favor, sobe.

**Venda a descoberto, 100 ações a R$ 50:**

```
Venda: R$ 5.000
Garantia: R$ 5.000 da venda + R$ 2.500 do seu caixa (50% de complemento) = R$ 7.500
Sua parte ao abrir: (7.500 − 5.000) ÷ 5.000 = 50%
Se a ação sobe a R$ 57,69: (7.500 − 5.769) ÷ 5.769 = 30%  → chamada de margem
Se a ação cai a R$ 40:    (7.500 − 4.000) ÷ 4.000 = 87,5% → você ganha R$ 1.000
```

**Compra com margem, 100 ações a R$ 50:**

```
Compra: R$ 5.000 = R$ 2.500 do seu caixa + R$ 2.500 emprestados
Sua parte ao abrir: (5.000 − 2.500) ÷ 5.000 = 50%
Se a ação cai a R$ 35,71: (3.571 − 2.500) ÷ 3.571 = 30%  → chamada de margem
```

### Garantia

Na venda a descoberto, a garantia é **100% do valor da venda** mais o **complemento de 50%**; na compra com margem, é a **sua metade** da compra. A parte que é sua sai primeiro do caixa livre e depois da renda fixa de liquidez diária, que fica **bloqueada**: continua rendendo, e o resgate alcança só o que passa do bloqueio. Ao fechar parte da posição, a garantia volta na mesma proporção.

Uma ordem limitada ou stop de venda a descoberto já reserva o complemento de 50% enquanto espera.

### Chamada de margem

Quando a parte fecha o pregão **abaixo de 30%**, você recebe um aviso e uma pendência. Até a abertura do pregão seguinte você pode reduzir ou fechar a operação por conta própria. Na abertura, a parte é medida de novo com o **preço de abertura**. Se continua abaixo de 30%, o simulador **fecha a operação inteira** a esse preço: recompra a venda a descoberto toda ou vende toda a posição comprada com margem. Uma abertura pior que o fechamento (a ação abre mais baixa na compra com margem, ou mais alta na venda a descoberto) aumenta o prejuízo.

Seu caixa livre e sua renda fixa não são tocados para sustentar a operação. O que a venda não cobrir sai do caixa, que pode **ficar negativo**. O aviso do corte diz o preço da abertura e quanto a operação rendeu ou custou.

Se a ação abre de volta acima do gatilho, ou você reduziu a operação o bastante, a parte passa de 30%, nada fecha e a pendência some.

### Custos

Todos os custos são por **pregão que passa** (base de 252 dias úteis por ano) e nada se cobra no dia em que a operação abre e fecha.

| Operação             | Custo                                                  | Exemplo                               |
| -------------------- | ------------------------------------------------------ | ------------------------------------- |
| Venda a descoberto   | aluguel de 3% ao ano sobre o valor vendido             | R$ 10.000 vendidos: cerca de R$ 25 em 21 pregões |
| Compra com margem    | Selic do dia + 4 pontos ao ano sobre o empréstimo      | Selic 10%: 14% ao ano, ou R$ 117 em 21 pregões sobre R$ 10.000 |

As taxas de 3% e 4 pontos são as padrão e o host muda no lobby. Os juros saem do caixa livre; se ele não bastar, da garantia e, por fim, somam ao empréstimo.

### Emprestar minhas ações

Na **Carteira**, a coluna **Empréstimo** mostra uma chave para cada posição de ações, FIIs, ETFs e BDRs, com o quanto ela **rende por mês** ("rende R$ 3,33/mês"). Emprestadas, as ações rendem aluguel a quem vende a descoberto: o padrão é **1% ao ano** sobre o valor atual das ações emprestadas, no máximo o aluguel que o vendido paga, e os proventos chegam como sempre. Clicar na chave não abre a tela da ação.

A célula diz em que estado a posição está:

| Na célula | O que significa |
| --- | --- |
| Chave desligada, **Emprestar** e "rende R$ X/mês" | Há ações livres: ligar as empresta e começa a render. |
| Chave ligada, "N emprestadas" e "rende R$ X/mês" | As ações estão emprestadas; desligar a chave pede a devolução. |
| **Devolução pedida** e "pode vender em 19 mar" | As ações voltam no pregão indicado. |
| **Sem ações livres** e "N na ordem de venda" | Todas as ações estão reservadas por ordens abertas, e não há o que emprestar. |
| **Não se empresta** e "comprada com margem" ou "venda a descoberto" | Posição alavancada não empresta. |

- **O que fica emprestado:** as ações da posição que nenhuma ordem aberta reserva, inclusive as que você comprar depois. As ações de ordens abertas ficam de fora.
- **Emprestadas não saem:** não entram no Máx da venda, não armam ordem stop, não se vendem na hora nem reservam ordem limite. A boleta recusa com "N ações estão emprestadas; peça a devolução".
- **Devolução:** desligar a chave pede a devolução, que leva um pregão. No dia do pedido as ações seguem emprestadas e rendendo, a célula mostra "Devolução pedida · pode vender em" com o dia, e elas voltam a ser suas nesse pregão. Até lá a chave não liga de novo.
- **Sem ações livres:** emprestar com todas as ações reservadas em ordens abertas é recusado.
- **Margem:** comprar com margem numa posição emprestada encerra o empréstimo na hora, no mesmo pregão, e as ações ficam livres; a boleta avisa antes de confirmar. A posição com margem não empresta.
- **Por posição:** a escolha vale para o ativo, na partida e para o jogador, e se perde quando a posição zera. Contas de gestora não emprestam.

### Dividendos e desdobramentos

- Quem está **vendido paga** o dividendo, no caixa, por ação vendida. O valor não passa a quem emprestou: quem empresta segue recebendo o dividendo normal das ações que tem e ganha, por cima, só o aluguel.
- Na compra com margem, o dividendo cai normalmente no caixa.
- Num desdobramento de 1 para 2 (100 para 200), a posição vendida dobra a quantidade e o **preço médio de venda cai à metade**.

### Imposto de renda

- Venda e recompra no **mesmo dia** são day trade: **20%** sobre o lucro.
- Recompra em **outro dia**: o resultado entra no mês da recompra, com o volume contando para a isenção de R$ 20.000 de vendas no mês, e paga **15%**. O prejuízo vai para o mesmo saldo de prejuízos a compensar.

### Comprar o que está vendido

Uma compra do ativo que você tem vendido recompra primeiro; o que passar da posição vendida abre uma compra normal. Numa venda de uma posição comprada com margem, o dinheiro paga o empréstimo antes de cair no caixa.

---

## Estratégias Comuns

As estratégias abaixo se fazem à mão, com ordens manuais. As estratégias automáticas ainda não existem: o menu **Estratégias** está marcado como "Em breve".

### Buy and Hold
Compre e mantenha o investimento por longo prazo. Ideal para quem acredita no crescimento da empresa.

### Swing Trade
Mantém posições por alguns dias/semanas para capturar tendências de médio prazo.

---

## Próximos Passos

- [Análise técnica](./analise-tecnica) - Indicadores do gráfico e o Resumo técnico
- [Renda Fixa](./renda-fixa) - Investimentos de menor risco
- [Carteira](../carteira) - Acompanhe seu portfólio
