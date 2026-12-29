---
description: Por que desemprego baixo empurra a inflação, o quanto isso pesa na partida e onde aparece na tela.
---

# Curva de Phillips: o desemprego e a inflação

Quando pouca gente procura emprego, as empresas pagam mais para contratar, os salários sobem e os preços vão junto. A **curva de Phillips** é essa relação: desemprego baixo empurra a inflação para cima, desemprego alto a segura.

## Como ler

O **IPCA** é a inflação oficial: o IPCA de 12 meses em 4,5% quer dizer que os preços subiram 4,5% no último ano.

No jogo, cada ponto de desemprego abaixo da história soma **0,35 ponto** ao IPCA de 12 meses; cada ponto acima tira o mesmo. Com desemprego de 7,4% contra 9,4% na história, são 2 pontos abaixo, e o IPCA ganha 0,7 ponto.

## No jogo

$$
\text{efeito no IPCA} = -0{,}35 \times (\text{desemprego da partida} - \text{desemprego da história})
$$

O efeito usa o desemprego do último mês fechado e vale a partir do mês seguinte. Na tela [Economia](../../como-usar/economia.md#efeitos-do-governo-na-economia) ele aparece na linha **Desemprego** dos efeitos do governo.

O [Banco Central autônomo](./banco-central.md) lê essa inflação a mais e sobe a Selic 1,5 vez o tanto: os 0,7 ponto do exemplo pedem cerca de 1 ponto de Selic. Do outro lado, o desemprego segue o crescimento pela [lei de Okun](./lei-de-okun.md): gastar para aquecer a economia baixa o desemprego e, por aqui, volta como inflação.

## O que o jogo simplifica

- A comparação é com o desemprego da história. Os manuais comparam com o **desemprego de equilíbrio** (a taxa em que a inflação nem acelera nem cai), que ninguém observa e precisa ser estimada: uma estimativa de 2022 punha a do Brasil perto de 8,5%.
- Não há expectativa de inflação. Na vida real, a troca entre desemprego baixo e inflação é passageira: quando todos passam a esperar preços mais altos, o desemprego volta e a inflação fica. No jogo, o efeito dura enquanto o desemprego ficar abaixo do da história, e esse desvio se fecha sozinho aos poucos.

## Referências

Conferidas em 23/12/2026.

- Phillips, A. W. (1958). *The relation between unemployment and the rate of change of money wage rates in the United Kingdom, 1861–1957*. Economica, 25(100), 283–299. [DOI](https://doi.org/10.1111/j.1468-0335.1958.tb00003.x). Desemprego baixo e salários subindo mais depressa.
- Friedman, M. (1968). *The role of monetary policy*. American Economic Review, 58(1), 1–17. A troca entre desemprego e inflação é passageira.
- Borges, B. (2022). *Taxa de desemprego de equilíbrio brasileira está mais próxima dos 8,5% da PEA*. Blog do Ibre, FGV, 18 de julho. [Texto](https://blogdoibre.fgv.br/posts/taxa-de-desemprego-de-equilibrio-brasileira-esta-mais-proxima-dos-85-da-pea). Uma estimativa brasileira do desemprego de equilíbrio.
