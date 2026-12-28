---
description: Por que um governo endividado paga juro mais alto, como o prêmio de risco é calculado na partida e o que ele encarece.
---

# Prêmio de risco

Quem empresta a um governo que deve muito teme não receber, ou receber um dinheiro que vale menos. Para emprestar assim mesmo, pede um juro maior. Esse juro extra é o **prêmio de risco**.

## Como ler

O prêmio é medido em pontos ao ano: um título que pagaria 10% paga 11,64% com prêmio de 1,64 ponto. A régua é a **dívida sobre o PIB**: o que o governo deve dividido pelo que o país produz em um ano.

| Dívida ÷ PIB | Prêmio por ano | Faixa do termômetro |
| --- | --- | --- |
| Até 50% | 0 | Sem prêmio |
| 60% | + 0,44 ponto | Moderado |
| 80% | + 1,64 ponto | Moderado |
| 100% | + 3,44 pontos | Alto |
| Acima de 100% | Cresce sem teto | Crítico |

As faixas vão até 50% (Sem prêmio), até 80% (Moderado), até 100% (Alto) e dali em diante (Crítico).

![O Termômetro do risco, com prêmio de 1,72 ponto, na faixa Alto, e dívida de 81% do PIB](/demo/screens/treasury-risk.png)

## No jogo

O prêmio existe com a expansão Governo. Sem ela não há dívida no jogo, e o prêmio é zero.

$$
\text{prêmio} = 2 \text{ pontos} \times \left( e^{\,0{,}02 \times \text{pontos de dívida acima de 50\%}} - 1 \right)
$$

A curva sobe devagar no começo e depois cada vez mais rápido. A [credibilidade](./credibilidade.md) perdida soma até 2 pontos por cima.

### O que ele encarece

- **Tesouro:** a taxa de todos os títulos soma o prêmio inteiro (veja [Renda fixa e Tesouro](../renda-fixa-e-tesouro.md#o-prêmio-de-risco-do-país)).
- **Dívida:** os títulos novos do governo pagam o prêmio, e a [dívida](./divida.md) cresce mais depressa.

O prêmio **acima do que a história teria** mexe também no resto, por ponto:

- o dólar sobe 4%, porque o investidor de fora foge;
- a bolsa cai 2,9% no trimestre;
- os empréstimos encarecem na mesma medida;
- o crescimento perde 0,75 ponto, pelo [crédito encarecido](./curva-is.md#as-seis-parcelas-do-crescimento).

Ex.: 5 pontos de prêmio acima da história sobem o dólar uns 22% (de R$ 5,00 para uns R$ 6,10). O efeito sobre o dólar tem teto: no máximo 4,5 vezes o dólar da história.

## O que o jogo simplifica

- O prêmio de verdade depende de muita coisa: reservas em dólar, nota de crédito, cenário externo, política. O jogo olha a dívida e a credibilidade.
- A forma da curva é calibragem do jogo. Entre 50% e 100% de dívida, ela cobra em média de 0,04 a 0,07 ponto por ponto de dívida. Para comparar, um estudo para os Estados Unidos achou de 0,03 a 0,04.

## Referências

Conferidas em 23/12/2026.

- Laubach, T. (2009). *New evidence on the interest rate effects of budget deficits and debt*. Journal of the European Economic Association, 7(4), 858–885. [DOI](https://doi.org/10.1162/JEEA.2009.7.4.858). Nos Estados Unidos, cada ponto de dívida sobre o PIB soma de 0,03 a 0,04 ponto ao juro de longo prazo.
