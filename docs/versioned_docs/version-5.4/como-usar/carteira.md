---
description: A tela que reúne o patrimônio, a alocação, os proventos, as posições e o imposto de renda da partida, e a chave para emprestar ações.
---

# Carteira

A **Carteira** é a tela inicial da partida. Ela reúne tudo o que você tem, quanto isso vale e quanto ainda falta pagar de imposto.

![A carteira com o patrimônio, a alocação e os indicadores do dia](/demo/screens/portfolio.png)

## Patrimônio e alocação

O card do topo mostra o patrimônio, com um selo verde ou vermelho com o retorno total e a linha "sobre R$ X aportados". O aportado é o dinheiro inicial mais os aportes que você fez. Ex.: aportou R$ 95.000 e tem R$ 123.255, então o ganho é de R$ 28.255, ou 29,7% sobre o aportado.

O rótulo é **Patrimônio total** quando você não deve nada e **Patrimônio líquido** quando há dívida, porque aí o que você deve em [Crédito](./credito.md) já foi descontado. Nas partidas de corrida à meta e de viver de renda, o card mostra também quanto da meta você já cumpriu, por exemplo "42% da meta de R$ 1.000.000". A tela [Meta](./meta.md) detalha essa corrida.

A faixa **Alocação** divide o patrimônio em **Renda variável**, **Renda fixa** e **Caixa**, cada uma com o valor e o percentual, e mostra quanto está fora do caixa. Enquanto um [banco quebrado](./bancos.md#o-fgc-cobre) não paga o seu título, o valor tem a linha **A receber de banco**. Se você tem patrimônio travado (FGTS, capital da empresa, previdência, Pé-de-Meia ou imóveis), ele ganha uma linha própria com a regra de saída: dinheiro que conta no patrimônio, mas que só vira caixa nas condições daquele ativo. O link **Ver extrato →** abre o [Extrato](./extrato.md), com cada movimentação do caixa.

Nas [operações alavancadas](../referencia/tipos-de-ordem.md#venda-a-descoberto-e-compra-com-margem), o patrimônio conta cada parte pelo que ela vale: a venda a descoberto subtrai o valor das ações que você deve, a garantia soma e a compra com margem entra pelo valor da posição menos o empréstimo. A posição vendida aparece nas tabelas com quantidade negativa.

Com dívida, o card ganha dois blocos, **Ativos** (ações, renda fixa e caixa) e **Dívida** (empréstimos em aberto), e uma barra que mostra quanto do que você tem é seu e quanto é financiado por dívida. O link **Ver crédito →** leva à tela de [Crédito](./credito.md).

### Indicadores hoje

Três taxas de referência do dia simulado. Cada uma tem um ícone **i** com a explicação resumida.

O **CDI** é a taxa dos empréstimos entre bancos e a base de muitos CDBs. O card mostra a taxa anual equivalente, que é quanto o CDI renderia em um ano se a taxa do dia se repetisse nos 252 dias úteis, com os ganhos rendendo também no dia seguinte. Ex.: a taxa diária de 0,0551% equivale a 14,9% ao ano. A **Selic** é a taxa básica de juros da economia, definida pelo Banco Central, e aparece do mesmo jeito. O **IPCA 12m** é a inflação dos últimos 12 meses até o mês simulado. Ex.: 4,5% significa que o que custava R$ 100 doze meses antes passou a custar R$ 104,50.

Em 02/01/2020, por exemplo, o card mostra CDI 4,40%, Selic 4,40% e IPCA 12m 4,19%. Para o jogador, o que importa é a comparação: um título que rende menos que o CDI perde para deixar o dinheiro no CDI, e um que rende menos que o IPCA perde para a inflação. A tela [Central de dados](./central-de-dados.md#indicadores-econômicos) mostra a série de cada indicador.

### Proventos recebidos

O total que as ações, os FIIs e os ETFs já pagaram no seu caixa na partida inteira e, ao lado, quanto disso veio nos últimos 12 meses. Ex.: R$ 5.610,20 na partida e R$ 3.100,00 nos últimos 12 meses. O dinheiro cai no caixa e não é reinvestido sozinho.

## Proventos nos últimos 12 meses

Um card com o que as suas posições pagaram: barras mês a mês, ou ano a ano no seletor **Por mês | Por ano**, empilhadas por classe de ativo (ação, FII, ETF, BDR). Ao lado, **Recebido em 12 meses**, a **Média por mês** e a lista **Quem mais pagou**, com a parte de cada ativo. A média é o recebido dividido por 12, contando os meses sem provento. Ex.: R$ 3.100,00 em 12 meses dão média de R$ 258,33 por mês.

Os 12 meses do card são os do calendário até o mês de hoje da partida, e o DY e o YoC da tabela usam 12 meses corridos até hoje.

## Evolução do patrimônio

Um gráfico do patrimônio ao longo do tempo simulado, com três modos no seletor do topo.

- **Ganho** mostra a diferença entre o patrimônio e o que você aportou. Acima de zero você está no ganho, abaixo está no prejuízo.
- **Por classe** empilha o patrimônio em Caixa, Renda fixa e Renda variável, e o topo da pilha é o total.
- **Por tipo** abre a renda variável em Ações, FII, ETF, BDR e Cripto, só com os tipos que você já teve. O modo só aparece quando há dados.

Os botões **6M**, **1A** e **Tudo** escolhem o período. Nas partidas de meta, uma linha marca a meta de cada dia. No modo Ganho ela só aparece quando o seu patrimônio passou de 10% da meta; abaixo disso a escala cresceria até a meta e a sua linha ficaria colada no zero.

Antes do primeiro pregão o gráfico fica vazio: cada dia que passa vira um ponto.

## Distribuição do patrimônio

Uma rosca com o que você tem hoje por classe, ao lado da lista dos **Maiores ativos**. Ela mostra também a dívida e o patrimônio líquido. Ex.: R$ 50.000 em ações, num total de R$ 200.000 em ativos, são 25%. O caixa vem marcado como "não rende", e o patrimônio travado traz a regra de saída.

## Renda variável por setor

Barras com a fração da renda variável em cada setor, e uma tabela com o valor e a fração de cada setor e de cada segmento dentro dele. Ex.: R$ 10.000 em bancos, num total de R$ 40.000 em ações, são 25% da renda variável. Concentrar tudo num setor deixa a carteira exposta ao que acontece só com ele.

Ações sem classificação aparecem como **Sem setor**, e a classificação se edita na [Central de dados](./central-de-dados.md#setor-e-segmento-das-ações). Sem nenhuma ação, o card diz "Nenhuma ação na carteira ainda."

## Imposto de renda

O card **Imposto de renda** acompanha o imposto sobre o lucro das suas vendas em renda variável. **Já pago** é o que já saiu do seu caixa, e **A pagar** é o que ainda vai sair, com o dia da cobrança e o mês das vendas. O imposto sai no último dia útil do mês seguinte à venda, e um valor abaixo de R$ 10 soma ao mês seguinte. O prejuízo de um mês abate o lucro dos meses seguintes.

Duas réguas mostram o quanto você vendeu no mês, porque o lucro é isento enquanto as vendas ficam abaixo do limite: **Vendas de ações no mês** (R$ 20.000) e **Vendas de cripto no mês** (R$ 35.000, que aparece no mês em que você vendeu cripto). O botão **Como funciona** abre o resumo das alíquotas. A tabela completa, por tipo de ativo, está em [Impostos](../referencia/impostos.md#renda-variável).

## Posições

O card de posições tem as abas **Renda variável** e **Renda fixa**, cada uma com a contagem de itens. Clicar numa linha abre a página do ativo ou do título, onde você negocia. Na partida com [Opções e futuros](./opcoes-e-futuros.md), há uma terceira aba com esse nome, e a alocação ganha a linha **Opções e futuros** enquanto houver posição.

### Renda variável

A tabela lista cada ação, FII, ETF, BDR ou cripto da carteira.

| Coluna | O que mostra |
|---|---|
| **Ativo** | O ticker, o selo "vendida" ou "com margem" nas operações alavancadas e o nome embaixo |
| **Qtd.** | A posição total |
| **Preço atual** | A cotação do dia simulado e, embaixo, o seu preço médio de compra |
| **Valor** | O valor de mercado da posição e, embaixo, o peso dela no total investido ("% do investido") |
| **Resultado** | O ganho ou a perda de preço em R$ e em %, em verde ou vermelho. Os proventos ficam de fora |
| **Proventos** | O quanto a posição já pagou em R$ e, embaixo, o DY e o YoC. "não paga" quando o ativo não distribuiu nada |
| **Sua parte** | Só aparece com operação alavancada: a parte da posição que é do seu dinheiro |
| **Empréstimo** | A chave de emprestar as ações livres e o que ela rende por mês |

O **DY** (dividend yield) é o quanto o ativo pagou em 12 meses dividido pelo preço de hoje. O **YoC** (yield on cost) é o mesmo provento dividido pelo seu preço médio de compra, então mede o quanto a sua compra rende. Uma ação que pagou R$ 1,20 em 12 meses, cotada hoje a R$ 20,00, tem DY de 6,0% (1,20 ÷ 20,00). Se você comprou a R$ 12,00, o YoC é de 10,0% (1,20 ÷ 12,00). Quanto mais o preço sobe depois da sua compra, mais o DY fica abaixo do YoC. Acima de uns 6% ao ano o DY é de um pagador alto, e perto de 0% a ação quase não paga. Ativo que não pagou nada nos 12 meses mostra 0,0%, e a cripto, que não paga provento, mostra "—". Quando houve desdobramento ou grupamento no período, o provento de antes é ajustado para a quantidade de hoje.

Sem nenhuma posição, a aba mostra "Nenhuma ação na carteira".

### Renda fixa

A tabela lista cada título aplicado.

| Coluna | O que mostra |
|---|---|
| **Título** | O nome do título |
| **Aplicado** | O valor que você aplicou |
| **Valor atual** | O valor corrigido até o dia simulado |
| **Taxa** | A rentabilidade contratada |
| **% do investido** | A participação no total investido |
| **Resultado** | O ganho ou a perda em R$ e em % |
| **Marcação** | Só aparece quando há Tesouro: o efeito, em R$ e com sinal, da [marcação a mercado](../como-funciona/renda-fixa-e-tesouro.md#marcação-a-mercado) sobre o título. Nos demais, "—" |

Acima da tabela, o card diz quanto está resgatável hoje, a soma dos títulos de liquidez diária. Sem nenhuma aplicação, a aba mostra "Nenhum título na carteira". Os detalhes de cada tipo estão em [Renda fixa](./renda-fixa.md) e [Tesouro](./tesouro.md).

### Opções e futuros

A tabela lista o que está aberto em opções e contratos futuros. Clicar numa opção abre a aba **Opções** da ação, onde a posição fica no alto; clicar num contrato abre a página **Futuros**.

| Coluna | O que mostra |
|---|---|
| **Ativo** | O código e, embaixo, o que ele é, como "Put de R$ 6,40 · comprada · protege 10.000 PETR4". O selo "fecha em" é o prazo de uma chamada de garantia |
| **Qtd.** | As opções ou os contratos da posição |
| **Vence** | O vencimento e quantos pregões faltam |
| **Preço atual** | O preço de hoje e, embaixo, o de entrada |
| **Valor** | O que a posição vale hoje e, embaixo, o que ela prende: a garantia em dinheiro ou as ações. A opção vendida aparece negativa, porque é o que custaria recomprá-la, e a comprada não prende nada |
| **Resultado** | Na opção, o ganho ou a perda sobre o preço de entrada, em R$ e em %. No futuro, a soma dos acertos de cada dia, só em R$, porque nada foi pago para abrir |

O botão **Fechar** negocia a posição inteira ao preço do momento. No fim da aba, **Encerradas** abre a conta de cada posição que já saiu: o preço, o que entrou ou saiu e o resultado. Sem nada aberto, a aba mostra "Nenhuma opção ou futuro aberto".

## Emprestar minhas ações

Na coluna **Empréstimo**, cada posição de ações, FIIs, ETFs e BDRs tem uma chave que empresta as ações livres. Emprestadas, elas rendem aluguel a quem vende a descoberto: o padrão é **1% ao ano** sobre o valor atual das ações emprestadas, no máximo o aluguel que o vendido paga. A célula mostra quanto isso rende por mês, como "rende R$ 3,33/mês". Os proventos continuam chegando como sempre: quem empresta recebe o dividendo normal das ações que tem e ganha, por cima, o aluguel. Clicar na chave não abre a página da ação.

A célula diz em que estado a posição está.

| Na célula | O que significa |
| --- | --- |
| Chave desligada, **Emprestar** e "rende R$ X/mês" | Há ações livres: ligar as empresta e começa a render. |
| Chave ligada, "N emprestadas" e "rende R$ X/mês" | As ações estão emprestadas; desligar a chave pede a devolução. |
| **Devolução pedida** e "pode vender em 19 mar" | As ações voltam no pregão indicado. |
| **Sem ações livres** e "N na ordem de venda" | Todas as ações estão reservadas por ordens abertas, e não há o que emprestar. |
| **Não se empresta** e "comprada com margem" ou "venda a descoberto" | Posição alavancada não empresta. |

A chave vale por posição. A devolução pedida volta no pregão seguinte, e só então as ações podem ser vendidas. Quem tenta vender ações emprestadas recebe o aviso "N ações estão emprestadas; peça a devolução". Uma compra com margem encerra o empréstimo daquela posição, e as contas de gestora não emprestam.
