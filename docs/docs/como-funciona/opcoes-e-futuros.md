---
description: De onde vêm o preço das opções e dos contratos futuros, quanto fica em garantia, o que muda com proventos, quando vencem e como são tributados.
---

# Opções e futuros, por dentro

Esta página mostra as contas por trás das [opções e dos futuros](../como-usar/opcoes-e-futuros.md). Quem negocia com você é o **Mercado**, o mesmo participante que põe ofertas no [livro de ofertas](./preco-e-ofertas.md), sempre ao preço calculado no momento.

## Quais séries existem

Cada combinação de call ou put, preço combinado e vencimento é uma **série**.

- Têm opções as ações e os ETFs com pelo menos 63 pregões de histórico, cerca de três meses.
- São três vencimentos à frente, cada um na terceira sexta-feira do mês. Sem pregão nesse dia, vale o anterior.
- Os preços combinados ficam 10% e 5% abaixo, no preço de hoje e 5% e 10% acima, arredondados para um número fácil de ler.
- A série que abriu continua à venda até vencer, para qualquer jogador: o preço combinado que esteve na lista de um vencimento segue valendo mesmo que a ação ande e ele fique fora das distâncias do dia. Depois de um desdobramento ou grupamento, valem os preços listados dali em diante.
- A série que você já tem continua negociável mesmo depois de sair da lista.

O código segue o da bolsa: a raiz do ativo, a letra do mês (de A a L para call, de M a X para put) e o preço combinado. PETRA300 é uma call de PETR4 que vence em janeiro, com preço combinado de R$ 30,00.

## O preço de uma opção

O preço sai do modelo de **Black-Scholes**, a fórmula mais usada para isso. Ela junta cinco coisas: o preço da ação, o preço combinado, o tempo que falta, o juro (o CDI) e a **oscilação** da ação.

A oscilação (ou volatilidade) mede o quanto o preço costuma balançar, calculada nos últimos 63 pregões e expressa por ano. Uma ação com 25% ao ano é calma para a bolsa, e uma com 60% balança muito. Quanto mais ela balança e quanto mais tempo falta, mais cara fica a opção, porque há mais chance de o preço chegar aonde ela paga.

O Mercado compra um pouco abaixo e vende um pouco acima desse preço: 2% para cada lado, com um centavo no mínimo. Uma opção calculada em R$ 0,60 é comprada por você a R$ 0,61 e vendida a R$ 0,59.

A **chance** que a boleta mostra é a do mesmo modelo, e não uma previsão. Chance de 25% quer dizer que, com essa oscilação, a ação termina além do preço combinado em cerca de 1 a cada 4 casos.

## Garantia das opções vendidas

A call vendida com as ações em carteira usa as próprias ações: elas ficam presas e não pedem dinheiro. A put vendida e a call sem as ações pedem garantia em dinheiro, por opção:

```
garantia = preço da opção + 20% do preço da ação
```

Com a ação a R$ 30,00 e uma put vendida a R$ 0,60, são R$ 6,60 por opção, ou R$ 660,00 num lote de 100. A conta é refeita a cada fechamento. Quem só reduz a posição nunca precisa pôr mais garantia.

## Vencimento das opções

No fechamento do vencimento, a diferença é acertada em dinheiro. A call vale o preço da ação menos o preço combinado, e a put, o preço combinado menos o da ação. Quando a conta dá zero ou menos, a opção vence sem valor. As ações presas são soltas. A ação que sai da bolsa antes do vencimento tem as opções acertadas pelo último preço.

## Proventos e desdobramentos

Na data ex, o preço da ação cai mais ou menos o valor do provento. Para a opção não ganhar nem perder com isso, o preço combinado cai o mesmo valor: uma série de R$ 30,00 numa ação que paga R$ 0,50 passa a R$ 29,50, em call e em put.

No desdobramento, o preço combinado é dividido e a quantidade é multiplicada pela mesma proporção. Num 2 para 1, 100 opções de R$ 30,00 viram 200 opções de R$ 15,00.

## Contratos futuros

| | Bolsa (WIN) | Dólar (WDO) |
| --- | --- | --- |
| Tamanho | R$ 0,20 por ponto do Ibovespa | US$ 10 mil, cotado em reais por US$ 1.000 |
| Passo de preço | 5 pontos | R$ 0,50 |
| Vencimento | Meses pares, na quarta-feira mais perto do dia 15 | Primeiro pregão de cada mês |
| Vencimentos à venda | 2 | 2 |

O preço do contrato é o preço de hoje corrigido pelo juro até o vencimento. Na bolsa o juro é o CDI. No dólar é o CDI menos o juro americano. Por isso o contrato costuma valer mais que o preço de hoje, e os dois se encontram no vencimento. Você compra um passo acima desse preço e vende um passo abaixo.

A garantia é 15% do valor do contrato, refeita a cada pregão. O acerto diário credita ou debita a variação do preço. Quando o caixa não cobre o débito, a renda fixa resgatável cobre, e depois a garantia da própria posição. Fechar um contrato é sempre permitido, mesmo com prejuízo.

O contrato de bolsa fica indisponível quando o Ibovespa está há mais de 10 dias sem dado, e o de dólar, antes do começo da série da cotação.

## Chamada de garantia

Se no fechamento a garantia precisa subir e o caixa e a renda fixa não cobrem, abre uma chamada com prazo no pregão seguinte. Na abertura desse pregão, o dinheiro disponível completa a garantia; faltando, o Mercado fecha a posição inteira.

## Imposto

O resultado entra no mesmo lote das ações, FIIs, ETFs e BDRs: 15% nas operações comuns e 20% no day trade, que é comprar e vender a mesma série no mesmo dia. Não há isenção por volume. O imposto conta quando a posição é encerrada ou vence, sobre o preço médio da série. A tabela está em [Impostos](../referencia/impostos.md#opções-e-contratos-futuros).

## Nas gestoras

Só a gestora Multimercado abre posição. A garantia e o que ela pagou pelas opções compradas contam no limite de 70% do patrimônio que pode ficar preso. Numa fusão, posições opostas na mesma série são fechadas e as demais passam para a gestora que fica. Numa quebra, todas são fechadas.
