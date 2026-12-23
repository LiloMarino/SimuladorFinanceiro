---
description: O que é a correlação entre ativos, como o simulador a calcula e por que ela decide se uma carteira está mesmo diversificada.
---

# Correlação e diversificação

Diversificar é não pôr tudo no mesmo lugar: quando um ativo cai, os outros seguram a carteira. Só que isso depende de os ativos não caírem ao mesmo tempo. Cinco ações que sobem e descem juntas valem quase como uma só. A correlação é a medida que separa uma coisa da outra, e a tela de [Correlação](../como-usar/correlacao.md) a calcula para os ativos que você escolher.

## Por que diversificar funciona

Exemplo com R$ 10.000:

1. Numa ação só, que cai 40%, sobram R$ 6.000.
2. Em cinco ações, R$ 2.000 em cada, a mesma ação cai 40% e os R$ 2.000 dela viram R$ 1.200.
3. As outras quatro vão de −10% a +15% e viram R$ 1.800, R$ 2.100, R$ 2.200 e R$ 2.300.
4. No total, R$ 9.600: uma perda de 4%, contra 40% com tudo numa ação só.

O que salvou a carteira foi as outras quatro não terem caído junto. Se todas dependessem do mesmo fator, como os juros ou o preço do petróleo, as cinco teriam caído e a diversificação não teria protegido nada.

## O que é a correlação

A correlação compara os retornos diários de dois ativos: a variação de cada pregão sobre o pregão anterior. Ela responde se, nos dias em que um sobe mais que o normal, o outro também sobe. O resultado vai de −1 a 1:

$$
\rho_{AB} = \frac{\operatorname{cov}(r_A,\ r_B)}{\sigma_A \cdot \sigma_B}
$$

em que $$r_A$$ e $$r_B$$ são os retornos diários dos dois ativos, $$\operatorname{cov}$$ é a covariância (o quanto os dois se movem na mesma direção) e $$\sigma$$ é o desvio-padrão de cada um (o tamanho típico da oscilação). Dividir por $$\sigma_A \sigma_B$$ tira o tamanho da oscilação da conta e deixa só a direção comum. O simulador usa a correlação de Pearson, a mais comum.

![O par VALE3 e WEGE3 fixado, com correlação 0,16, na faixa Quase independentes](/demo/screens/correlation-pinned.png)

| Valor | Leitura |
| --- | --- |
| 0,7 a 1 | Andam muito juntos |
| 0,3 a 0,7 | Andam juntos em parte |
| −0,3 a 0,3 | Quase independentes |
| −1 a −0,3 | Tendem a ir em direções opostas |

Exemplo: dois bancos, como ITUB4 e BBDC4, ficam perto de +0,8: respondem às mesmas notícias de juros e de crédito. Um banco e uma petroleira costumam ficar bem mais abaixo, porque respondem, na maior parte dos dias, a notícias diferentes.

Correlação 1 não quer dizer que os dois sobem o mesmo tanto, e sim que sobem e descem nos mesmos dias. Um ativo pode ter o dobro da oscilação do outro e ainda assim correlação 1.

## O que a correlação faz com o risco da carteira

O risco de uma carteira de dois ativos depende da oscilação de cada um e, principalmente, da correlação entre eles. Com metade do dinheiro em cada ativo e volatilidade de 20% ao ano para os dois (a volatilidade é explicada em [Métricas](../referencia/metricas.md)):

| Correlação | Volatilidade da carteira |
| --- | --- |
| 1 | 20,0% |
| 0,5 | 17,3% |
| 0 | 14,1% |
| −1 | 0% |

Com correlação 1 não há ganho nenhum em dividir o dinheiro. Com correlação 0, a oscilação cai quase 30% sem mexer no retorno esperado. Correlação −1 é o caso de livro: um ativo sobe exatamente quando o outro cai, e a oscilação some. Na prática ela quase não existe entre ações.

Para diversificar, quanto mais baixa a correlação, melhor. Duas ações com 0,9 somam praticamente o mesmo risco; duas com 0,2 se compensam em parte: quando uma cai, a outra muitas vezes não cai.

:::info[Correlação não é causa]
Uma correlação alta diz que os dois ativos se movem juntos, não que um move o outro. Normalmente os dois respondem à mesma coisa: juros, câmbio, o humor da bolsa.
:::

:::note[A correlação muda com o tempo]
O número vale para a janela medida. Em crises, ativos que normalmente andavam separados costumam cair juntos. Por isso a tela deixa escolher a janela (6 meses, 1 ano, 3 anos ou 5 anos): uma correlação baixa num ano calmo não garante proteção no ano seguinte.
:::

## Como o simulador calcula

A tela usa a mesma conta para todos os pares:

- Janela: 6, 12, 36 ou 60 meses até a data final. Na partida, a data final é sempre a data da simulação, para a ferramenta não revelar o futuro.
- Retornos diários: a variação de cada pregão sobre o anterior.
- Pregões em comum: cada par usa só os dias em que os dois ativos negociaram, então a amostra muda de célula para célula. Uma ação listada há pouco tempo tem menos dias em comum com as outras.
- Amostra mínima: com menos de 63 pregões em comum (cerca de 3 meses), a célula mostra um traço em vez do número. Com menos dias que isso, a correlação muda muito de uma janela para outra e o número seria ruído.
- Série parada: se um dos dois ficou sem variar a janela inteira, também não há número: sem variação, não dá para medir se andam juntos.
- Preço inválido: um dia sem preço válido no banco conta como dia sem pregão, e o retorno seguinte cobre os dois dias.

## Por que o CDI não entra como referência

O retorno diário do CDI é a taxa do dia, que só muda quando o Copom mexe na Selic. Comparado com uma ação, que varia todo dia, ele quase não se move. Por isso a correlação com o CDI fica perto de 0 e não ensina nada. Numa janela em que a Selic não mudou, ela nem existe: não há como medir se dois ativos andam juntos quando um deles ficou parado. A referência de mercado da matriz é o Ibovespa.
