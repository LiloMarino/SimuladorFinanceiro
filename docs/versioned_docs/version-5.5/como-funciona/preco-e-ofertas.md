---
description: Como o livro de ofertas se forma a cada pregão, de onde vem o preço de execução e como as ordens dos jogadores movem o preço.
---

# Preço e ofertas

Cada ativo de renda variável tem um **livro de ofertas**: a lista de quem quer comprar (ofertas de compra, ou "bids") e de quem quer vender (ofertas de venda, ou "asks"), cada um com preço e quantidade. Uma ordem executa quando encontra do outro lado alguém que aceita o seu preço. Esta página explica de onde vêm essas ofertas e como o preço se forma. Para enviar ordens, veja [Renda variável](../como-usar/renda-variavel.md); para os tipos de ordem, [Tipos de ordem](../referencia/tipos-de-ordem.md).

## Quem põe as ofertas no livro

O livro tem três tipos de participante: os outros jogadores da sala, os bots e o **Mercado**. O Mercado é o participante que garante que sempre haja com quem negociar: a cada pregão ele põe ofertas no livro a partir do candle do dia (a vela com abertura, máxima, mínima, fechamento e volume daquele pregão).

![O Livro de ofertas, com a melhor compra a R$ 29,89 e a melhor venda a R$ 29,91](/demo/screens/order-book.png)

O ponto de partida é o **preço típico** do dia:

```
preço típico = (máxima + mínima + fechamento) ÷ 3
```

O preço típico é um preço "do meio" do pregão, mais representativo que o fechamento sozinho. Ex.: com máxima de R$ 12,00, mínima de R$ 10,00 e fechamento de R$ 11,00, o preço típico é R$ 11,00.

Daí o Mercado distribui o **volume** negociado no dia entre vários níveis de preço, entre a mínima e a máxima. As ofertas de **compra** ficam **abaixo** do preço típico e as de **venda**, **acima**. A quantidade se concentra perto do centro e rareia nas pontas: perto do preço típico há muita oferta, e nos extremos do dia há pouca. Nenhuma oferta fica exatamente no preço típico, para as duas pontas não se cruzarem sozinhas.

Um pregão em que máxima e mínima são iguais (volume todo num único preço) ganha só duas ofertas, uma centavo abaixo e uma centavo acima do fechamento, cada uma com metade do volume.

No dia seguinte, o Mercado tira as ofertas antigas e monta as novas, a partir do candle novo. As ofertas dos jogadores continuam no livro até executar ou serem canceladas.

## Spread

O **spread** é a distância entre a melhor oferta de compra (a mais alta) e a melhor oferta de venda (a mais baixa). Quem compra a mercado paga o preço de venda mais baixo disponível, e quem vende a mercado recebe o de compra mais alto: a diferença entre os dois é o custo de executar na hora.

Ex.: a melhor compra está em R$ 10,98 e a melhor venda em R$ 11,02. O spread é R$ 0,04. Comprar a mercado custa R$ 11,02 por ação; vender na mesma hora rende R$ 10,98. Uma ordem limitada que fique entre os dois (R$ 11,00) fica esperando no livro, e quem a aceitar paga ou recebe o preço que você escolheu.

Se a sua ordem a mercado é maior que a quantidade na melhor oferta, ela consome essa e segue para a seguinte, a um preço pior. Por isso, em ativo pouco negociado, uma ordem grande executa a um preço médio pior que o primeiro da fila.

## Formador de mercado em cotas e empresas estatais

Cotas de gestora e ações de empresas estatais não vêm de um histórico de candles. Nelas, um **formador de mercado** refaz a cada dia uma escada de 10 níveis de ofertas de compra e 10 de venda em volta do preço de referência do papel, abrangendo até 20% para cada lado, e cada lado oferece até 2% dos papéis em circulação. As ofertas mais perto da referência são as maiores. A venda sai do estoque do formador; a compra no livro não tem limite. As cotas novas que ele compra nas ofertas e nas emissões saem do [dinheiro dos investidores](./gestoras.md#o-dinheiro-dos-investidores), e quanto ele compra na sobra de uma emissão depende de quanto a gestora agrada [os dois públicos dela](./gestoras.md#o-formador-de-mercado-nas-cotas-novas). A cota de gestora que ele compra ou vende no livro também tira desse dinheiro ou o devolve.

A referência muda a cada pregão: na cota, ela parte do [patrimônio por cota](./gestoras.md#como-o-preço-da-cota-se-move); na estatal, do valor justo da ação. No dia sem negócio, o papel fecha nela. No livro de ofertas, o Mercado aparece com a sigla **MC** e o formador de mercado, com **FM**.

## Impacto de preço

Com o **Impacto de preço das ordens** ligado no [lobby](../referencia/regras-da-partida.md#impacto-de-preço-das-ordens), o que os jogadores compram e vendem passa a mover o preço dos pregões seguintes, como no mercado real: comprar muito de um ativo pouco negociado encarece esse ativo. Desligado, os preços seguem exatamente o histórico.

### Quanto o preço se move

```
impacto = k × √(quantidade líquida do dia ÷ volume médio diário)
```

- **Quantidade líquida do dia:** compras menos vendas de todos os jogadores naquele ativo, naquele dia. Comprar sobe o preço; vender desce.
- **Volume médio diário:** a média de ações negociadas por dia nos últimos 20 pregões. Serve de régua: 1.000 ações é muito para um ativo que negocia 5.000 por dia e quase nada para um que negocia 50 milhões.
- **k (intensidade):** configurado no lobby. O modo **Realista** usa 0,02, perto do que se mede no mercado real, e o **Forte** usa 0,05.

Exemplos com k = 0,02, num ativo com volume médio de 1.000.000 de ações por dia:

| Compra no dia | Parcela do volume médio | Preço no pregão seguinte |
| --- | --- | --- |
| 100 ações | 0,01% | +0,02% |
| 100.000 ações | 10% | +0,63% |
| 1.000.000 ações | 100% | +2,00% |

A raiz quadrada faz o impacto crescer menos que a ordem: quadruplicar a compra só dobra o impacto. Como a conta usa o total do dia, dividir uma ordem em várias menores no mesmo dia dá o mesmo resultado, e se um jogador vende a outro a mesma quantidade, uma ordem anula a outra.

### Como o preço volta ao histórico

A ordem não mexe no preço do próprio dia, onde o custo dela já aparece ao consumir as ofertas do livro. O impacto vale cheio no pregão seguinte e diminui pela curva (1 − t/T)², em que t conta os pregões a partir desse primeiro (que tem t = 0) e T é o valor configurado no lobby (20 no modo Realista, 40 no Forte):

| Pregão depois da ordem | 1º | 5º | 10º | 15º | 20º | 21º |
| --- | --- | --- | --- | --- | --- | --- |
| Impacto que resta | 100% | 64% | 30% | 9% | 0,3% | 0% |

Impactos de dias diferentes se somam, cada um sumindo no seu ritmo. Se ninguém operar mais o ativo, o preço converge de volta ao histórico: o efeito de uma ordem dura T pregões.

O preço com impacto é o mesmo em toda a simulação: na lista de ativos, no gráfico, no livro de ofertas, na carteira e no ranking.

## Referências

Conferidas em 23/12/2026.

- Tóth, B.; Lempérière, Y.; Deremble, C.; de Lataillade, J.; Kockelkoren, J.; Bouchaud, J.-P. (2011). *Anomalous price impact and the critical nature of liquidity in financial markets*. Physical Review X, 1, 021006. [arXiv](https://arxiv.org/abs/1105.1694). O preço se move com a raiz quadrada do tamanho da ordem contra o volume negociado. No jogo, a intensidade e o ritmo da volta ao histórico são calibragem própria.
