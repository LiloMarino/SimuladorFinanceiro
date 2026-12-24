---
description: Como ler a tela Economia, com os números de juros, inflação, crescimento, desemprego, dólar e dívida da partida.
---

# Economia

A tela **Economia** (grupo Mercado do menu) mostra os números do país ao longo da partida. Ela não depende de expansão: vale na história real e no [futuro gerado](../como-funciona/futuro-gerado.md), onde o PIB e o desemprego seguem as séries do IBGE (o instituto de estatística do país). Com a expansão Governo, a partida soma a essas séries o que as medidas aprovadas e a dívida mudam, e a tela passa a mostrar também o que veio do governo e o que veio da história.

![A tela Economia, com Selic, PIB, IPCA, dólar, juro real, desemprego e o gráfico de juros e inflação](/demo/screens/economy.png)

Se a intensidade do governo da partida não for Real, um aviso no topo lembra o fator; ele multiplica o efeito das medidas na economia (veja [a intensidade do governo](../como-funciona/governo-medidas-e-economia.md#a-intensidade-do-governo)).

## Os números de hoje

A faixa de cartões no alto traz sete números (seis sem a expansão Governo, que acrescenta o Ibovespa). Cada cartão tem um **(i)** com a definição e um exemplo. Com o governo ativo, a linha pequena de cada cartão diz quanto o governo somou: "+0,55 pelo governo" no IPCA, por exemplo, quer dizer que a inflação está 0,55 ponto acima do que seria na história.

| Número | O que mede | Como ler |
| --- | --- | --- |
| **Selic** | O juro básico do país. Só muda nas reuniões do Copom (o comitê do Banco Central que decide o juro). A 10% ao ano, R$ 100 aplicados viram R$ 110. | Quanto mais alta, mais cara a dívida e mais atraente a renda fixa. |
| **Crescimento do PIB** | Quanto a produção do país (o PIB) cresceu em 12 meses. Um PIB de R$ 7 tri que passa a R$ 7,14 tri cresceu 2%. | Perto de 2% é normal; acima de 3% é economia aquecida; abaixo de 0 é recessão. |
| **Ibovespa** | O índice da bolsa. Passar de 78.800 para 75.700 é uma queda de 3,9%. Só aparece com o Governo. | Cada ponto a mais de Selic ou de prêmio de risco tira cerca de 2,9% da bolsa no trimestre. |
| **IPCA 12m** | A inflação dos últimos 12 meses. Com 5%, o que custava R$ 100 passa a custar R$ 105. | Dentro da meta do Banco Central é bom; acima, corrói o dinheiro parado. |
| **Dólar** | Quantos reais vale um dólar. | Sobe com o prêmio de risco e cai com o juro real alto. |
| **Juro real** | A Selic menos o IPCA. Com Selic de 10% e IPCA de 4%, o juro real é 6%. | Acima de uns 7% esfria a economia; perto de zero aquece. |
| **Desemprego** | A parcela da força de trabalho sem emprego. Com 10%, são 10 pessoas em cada 100. | Até uns 8% é bom; acima de 12% é ruim. |

O **prêmio de risco** é o juro extra que o mercado cobra do país por desconfiar da dívida. Um ponto a mais de prêmio faz um título que pagaria 10% pagar 11%. Ele aparece de novo mais abaixo, na dívida.

## Juros e inflação

O gráfico **Juros e inflação** mostra a Selic e o IPCA lado a lado. O seletor escolhe o recorte: **Desde o início** da partida ou os **12 meses** mais recentes. O **(i)** "Como ler o gráfico" explica as linhas. Quando a Selic fica acima da inflação por um bom tempo, o juro real alto esfria o crescimento e o emprego; quando fica abaixo, a economia aquece e a inflação tende a subir.

Saiba mais: [juro real](../como-funciona/conceitos/juro-real.md), [meta de inflação](../como-funciona/conceitos/meta-de-inflacao.md) e [a reação do Banco Central](../como-funciona/conceitos/banco-central.md).

## Efeitos do governo na economia

Esse cartão só existe com a expansão Governo. Ele soma o que cada medida aprovada e cada ligação da economia (dívida, desemprego, dólar) acrescenta hoje à inflação, à Selic e à bolsa. Uma tabela lista cada medida ou ligação, onde o efeito está e quanto vale. O efeito de uma medida chega depois de ela valer, fica cheio por um tempo e cai pela metade a cada 12 meses.

Um exemplo de leitura: se a tabela soma +0,55 ponto à inflação e o IPCA da história está em 2,40%, o cartão mostra 2,95% como o **IPCA com a pressão de hoje valendo o ano inteiro**, e a Selic sobe junto para responder a isso. O **IPCA atual** aparece à parte e pode ser outro número: é o acumulado dos últimos 12 meses, e cada mês levou só a pressão que havia nele. A linha **Tudo junto** soma cada coluna da tabela. Quando o governo soma 2 pontos ou mais à inflação, um aviso amarelo no topo do cartão compara o IPCA com essa pressão ao da história.

Sem nenhum efeito, o cartão mostra "Nada do governo mexe na economia agora", com o atalho **Propor no Governo ›** para a tela de [Governo](./governo.md). Como cada efeito nasce de uma medida ou de uma ligação está em [a economia interligada](../como-funciona/governo-medidas-e-economia.md#a-economia-interligada).

Saiba mais: [curva de Phillips](../como-funciona/conceitos/curva-de-phillips.md), [defasagem](../como-funciona/conceitos/defasagem.md) e [prêmio de risco](../como-funciona/conceitos/premio-de-risco.md).

## Crescimento, desemprego e dólar

Três cartões ficam lado a lado, cada um com um gráfico e uma conta de **"Por que"** o número está onde está.

- **Crescimento do PIB, em 12 meses.** O quadro "Por que X%" parte do crescimento da história e soma, com a expansão Governo, o que o juro real e a bolsa mudaram contra a história, as obras e o impulso fiscal, e tira o que a inflação acima de 12% e o crédito encarecido pelo prêmio de risco custam. A última linha, "Crescimento hoje", é o resultado.
- **Desemprego.** Mostra o desemprego da história, o que a partida somou e o desemprego de hoje. Cada ponto de crescimento acima da história baixa o desemprego em cerca de meio ponto em um ano: crescendo 3% contra os 2% da história, o desemprego fica uns 0,5 ponto abaixo do da história em 12 meses.
- **Dólar, em reais.** "Por que R$ X" parte do dólar da história (a PTAX, a cotação média do dólar que o Banco Central publica) e soma o efeito do prêmio de risco e do juro real: cada ponto de prêmio soma 4% ao dólar, e cada ponto de juro real tira 2%. Com o dólar da história a R$ 5,00 e 3 pontos de prêmio, o dólar vai a cerca de R$ 5,64. O **Repasse ao IPCA** mostra o quanto a alta do dólar contra a história encarece o importado e empurra a inflação.

Saiba mais: [curva IS](../como-funciona/conceitos/curva-is.md) e [lei de Okun](../como-funciona/conceitos/lei-de-okun.md).

## Dívida ÷ PIB

Esse cartão também só aparece com o Governo. A dívida dividida pelo PIB compara o que o governo deve com o que o país produz em um ano: R$ 5 tri de dívida para um PIB de R$ 10 tri são 50%. A linha de referência do gráfico, "50%: o prêmio começa", marca onde o prêmio de risco passa a subir. Com a dívida a 80% do PIB, o prêmio vai a cerca de 1,64 ponto; a 90%, a cerca de 2,45.

Ao lado do gráfico, o cartão traz:

- a dívida na história, a taxa média que ela paga, o valor da dívida, o PIB em 12 meses e o resultado do mês com juros;
- o **primário que estabiliza a dívida**: o saldo do orçamento (antes dos juros) necessário para a dívida parar de crescer em relação ao PIB. Com dívida de 80% do PIB, juros de 12% e PIB nominal crescendo 8%, são necessários 3% do PIB;
- **De onde veio a dívida**: o que mexeu na dívida nos últimos meses. Os juros a aumentam; o crescimento e a inflação a encolhem (o PIB maior dilui a dívida); o resultado primário a abate, se sobra dinheiro, ou a aumenta, se há déficit. Por exemplo, +8,0 de juro, −1,3 de crescimento, −3,0 de inflação e +1,5 de déficit somam +5,2 pontos do PIB.

O link **Ver o orçamento no Governo ›** leva à aba Contas, onde estão as receitas, as despesas e as medidas que mexem nesse resultado. A taxa média da dívida mistura a Selic do dia (45% da dívida) com títulos travados nos últimos 36 meses: com Selic de 10% e títulos a 12%, a taxa média é 11,1%.

Saiba mais: [dívida, juro e crescimento](../como-funciona/conceitos/divida.md) e [primário que estabiliza a dívida](../como-funciona/conceitos/primario-estabilizador.md).

## Onde isso entra nas decisões

A Selic e o IPCA mexem no rendimento da [renda fixa](./renda-fixa.md) e do [Tesouro](./tesouro.md); o Ibovespa, o dólar e o prêmio de risco mexem na [renda variável](./renda-variavel.md). As séries de PIB e desemprego da história vêm da [Central de dados](./central-de-dados.md). A expectativa do mercado para a Selic (o relatório Focus) fica no cartão "SELIC no Copom" da aba Contas do [Governo](./governo.md).
