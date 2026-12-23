---
description: Como comprar e vender os títulos do Tesouro (Selic, Prefixado e IPCA+), ler as taxas e acompanhar o risco do país.
---

# Tesouro

O **Tesouro** reúne os títulos do governo: dinheiro que você empresta ao país em troca de juros. Fica no menu **Mercado**, em **Tesouro**, e também no link **Tesouro →** da tela de [Renda fixa](./renda-fixa.md). São seis títulos, sempre à venda:

| Tipo | Quanto rende | Títulos |
| --- | --- | --- |
| **Selic** | A Selic de cada dia, mais um acréscimo pequeno e fixo | 1 título, de 3 anos |
| **Prefixado** | Uma taxa fixa, travada na compra | 2 títulos, de 3 e 7 anos |
| **IPCA+** | A inflação do período, mais uma taxa fixa travada na compra | 3 títulos, de 5, 10 e 20 anos |

![A tela do Tesouro, com os seis títulos em Selic, Prefixado e IPCA+](/demo/screens/treasury.png)

A **Selic** é a taxa básica de juros do país, e o **IPCA** é a inflação oficial. Como cada uma é calculada, e por que a taxa de um título de 20 anos muda menos que a de um de 3, está em [Renda fixa e Tesouro](../como-funciona/renda-fixa-e-tesouro.md).

## Ler a lista de títulos

O card **Títulos à venda** traz os seis títulos em três grupos (Selic, Prefixado, IPCA+). Cada linha mostra:

- **Título**, com a data de vencimento e o prazo ("vence 01/03/2029 · 3 anos").
- **Taxa de hoje.** A barra divide a taxa em duas partes: a **taxa base**, que segue os juros e a inflação, e o **prêmio de risco do país**, um acréscimo que só existe na partida com a expansão Governo & Política e cresce com a dívida do governo.
- **Equivale hoje**, quando a taxa tem uma versão comparável: a taxa ao ano já somada à inflação, para você comparar um IPCA+ com um Prefixado.
- **À venda até**, a data em que o título sai da loja. Alguns trazem a etiqueta "sai no fechamento de dezembro · entra o ...", que diz qual título o substitui.

A taxa de todos é revista no fechamento de cada mês; o card mostra a data das taxas e quando é a próxima revisão. **Quem compra trava a taxa do dia da compra**: se a taxa mudar no mês seguinte, o seu título continua com a que você pagou.

## Comprar um título

1. Na linha do título, clique em **Investir**.
2. No diálogo **Investir no \{título\}**, informe **Quanto investir**. Os atalhos, que alternam entre **%** e **R$**, preenchem uma fração do caixa (25%, 50%, 75% ou Tudo) ou somam um valor fixo (+R$ 1 mil, +R$ 5 mil ou +R$ 10 mil).
3. Confira o bloco **Taxa travada na compra** e, no bloco **Se esperar até \{data\}**, o **Valor no vencimento**, o **IR** e quanto **você recebe** no fim.
4. Clique em **Investir R$ valor**.

![Investindo R$ 3.000 no Tesouro Prefixado 2026, que aparece em Seus títulos do Tesouro](/demo/gifs/treasury.gif)

O diálogo avisa que **dá para vender antes, pelo preço do dia**. A compra sai do caixa; com uma gestora ativa, sai do caixa dela.

![O diálogo de compra do Tesouro Prefixado 2030, com R$ 5.000 a 9,65% ao ano e o valor a receber](/demo/screens/treasury-buy-dialog.png)

## Seus títulos

O card **Seus títulos do Tesouro** lista o que você tem. Em cima, três números: **Aplicado** (o que você pôs), **Marcação** (quanto o preço de hoje está acima ou abaixo da curva) e **Vale hoje**. Cada linha mostra o título, a taxa a que você **comprou**, quanto ele **rendeu**, quanto o título **paga hoje**, o valor **aplicado**, a **marcação** e o que **vale hoje**.

### Vender antes do vencimento

Dá para vender em qualquer dia, inteiro ou em parte, pelo **preço de hoje**. O que decide o preço é a taxa:

- Se a taxa do mercado **subiu** desde a sua compra, o título que você tem, de taxa menor, vale **menos** que a curva (o valor que teria até o vencimento). A venda antecipada realiza essa perda.
- Se a taxa **caiu**, o seu título vale **mais** que a curva.

Esse efeito se chama **marcação a mercado**. Ex.: você comprou um Prefixado a 10% e hoje o mercado paga 12% pelo mesmo prazo: se vender agora, recebe uns 3,5% a menos do que a curva indica. Se segurar até o vencimento, recebe a curva inteira. O **Tesouro Selic** não tem esse efeito: vale sempre o que acumulou. A conta completa está em [Renda fixa e Tesouro](../como-funciona/renda-fixa-e-tesouro.md#marcação-a-mercado).

Para vender, clique em **Vender** na linha do título. O diálogo de venda pede **Quanto vender**, com os mesmos atalhos da compra (as frações valem sobre o que você tem no título) e, se for só uma parte, avisa quanto fica. No Tesouro Selic, o diálogo mostra o valor vendido, o IR sobre o ganho dessa parte e **Você recebe**. Nos demais, ele compara os dois caminhos lado a lado:

- **Vender hoje:** o aplicado, o rendimento, a marcação, o IOF, o IR e o que você recebe.
- **Esperar até \{data\}:** o valor no vencimento, o IR e o que você recebe, com o prazo que falta.

O botão confirma com o valor: **Vender por R$ X**. O IR segue a tabela regressiva (veja [Impostos](../referencia/impostos.md#renda-fixa)).

### Cobrir despesas com o Tesouro

Quando o caixa não cobre uma despesa, um imposto ou uma parcela, o simulador resgata sozinho a renda fixa que não dá perda (liquidez diária e Tesouro Selic) antes de usar o cheque especial. A chave **Cobrir despesas também com Prefixado e IPCA+**, no card dos seus títulos, estende isso ao Prefixado e ao IPCA+, **a preço de mercado**, o que pode realizar perda de marcação. Ela vem desligada.

## O risco do país

Dois cards mostram o que move as taxas.

![O Termômetro do risco, com o prêmio de risco na faixa Alto e a dívida sobre o PIB](/demo/screens/treasury-risk.png)

**A taxa e a dívida** é o gráfico dos fechamentos de mês: as linhas coloridas são as taxas dos títulos mais curtos, na versão "equivale hoje" e, com um governo na partida, a linha de baixo mostra a dívida do governo sobre o PIB, sobre as faixas do prêmio. O gráfico começa no fim do primeiro mês.

**Termômetro do risco** responde a uma pergunta: quanto o país deve decide o juro extra que o Tesouro paga. Ele mostra o **Prêmio de risco hoje** (com a faixa: Sem prêmio, Moderado, Alto ou Crítico), a régua com as marcas de 50%, 80% e 100% da dívida, a **Dívida ÷ PIB** de hoje e a **Próxima faixa**.

Enquanto a dívida fica abaixo de 50% do PIB (tudo o que o país produz num ano), não há prêmio. Na prática, um governo que gasta demais encarece o crédito para todos: o prêmio sobe, os títulos novos pagam mais e os títulos prefixados que você já tem valem menos. Sem a expansão Governo & Política, o termômetro avisa "Sem prêmio nesta partida": não há governo nem dívida no jogo, e as taxas seguem só a Selic e o IPCA. Mais sobre o governo em [Governo](./governo.md).
