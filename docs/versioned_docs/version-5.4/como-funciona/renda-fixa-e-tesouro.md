---
description: Como o simulador calcula o rendimento da renda fixa, a taxa e o prêmio de risco do Tesouro, a marcação a mercado, a conta em dólar e o resgate automático.
---

# Renda fixa e Tesouro

Esta página explica as contas por trás da [Renda fixa](../como-usar/renda-fixa.md) e do [Tesouro](../como-usar/tesouro.md). Os impostos estão em [Impostos](../referencia/impostos.md).

## Como o rendimento é calculado

No simulador, CDI, Selic e IPCA são as **taxas reais publicadas pelo Banco Central**, e não números fixos: cada título rende com a taxa do dia (ou do mês) em que o dinheiro estava aplicado.

- A **Selic** é a taxa básica de juros do país, definida pelo Banco Central.
- O **CDI** é a taxa de juros dos empréstimos entre bancos. Anda colado na Selic, uma fração de ponto abaixo.
- O **IPCA** é a inflação oficial: quanto os preços subiram no mês.

### CDI e Selic: uma taxa por dia

Essas taxas são publicadas por dia útil, em % ao dia. Ex.: uma taxa de 0,0551% num dia faz R$ 1.000 virarem R$ 1.000,55 naquela noite.

- Um título de **110% do CDI** rende 1,1 vez a taxa do dia. Com o CDI de 0,0551%, rende 1,1 × 0,0551% = 0,06061% naquele dia.
- A taxa de um dia útil vale para a noite até o próximo dia útil. O fim de semana não conta: a taxa da sexta-feira rende uma única vez, de sexta para segunda.
- Em feriados, dias em que o Banco Central não publica CDI nem Selic, o título não rende nada.

### IPCA: uma taxa por mês

O IPCA é publicado por mês, em % ao mês. O simulador espalha a inflação de cada mês pelos dias úteis daquele mês, de modo que o mês inteiro soma exatamente a inflação publicada. Ex.: se o IPCA do mês é 0,5%, um título atrelado ao IPCA rende 0,5% no mês inteiro.

Um título **IPCA+** soma uma parte fixa, o *spread*, combinada na compra, por cima do índice. Ex.: IPCA + 5% a.a. (ao ano) rende a inflação do período mais 5% ao ano, proporcionalmente ao tempo.

### Juros compostos

O rendimento de cada dia entra no saldo e passa a render no dia seguinte. É por isso que o rendimento de um ano não é a simples soma dos dias: R$ 1.000 a 0,0551% ao dia, durante 252 dias úteis, viram R$ 1.148,91, e não R$ 1.138,85 (que seria o rendimento do primeiro dia repetido 252 vezes, sem juros sobre juros).

### Depois do último dado real

Depois do último dia com dado real, o simulador usa o [futuro gerado](./futuro-gerado.md), quando ele existe. Sem futuro gerado, ou depois que ele acaba, repete o último valor conhecido. É a mesma regra usada para os preços das ações.

### Projeção na compra

A projeção mostrada na compra assume que o indexador (CDI, Selic ou IPCA) continua no valor que se conhece no dia. Como essas taxas mudam, o resultado real pode ser diferente.

### Exemplo conferido

Um CDB de 100% do CDI comprado em 02/01/2020 e resgatado em 31/12/2020 rende **2,750141%** antes do IR: R$ 1.000 viram R$ 1.027,50. É exatamente o resultado da "Calculadora do Cidadão", do Banco Central, para o mesmo período.

## O Tesouro: taxa de cada título

O Tesouro vende seis títulos: um Selic (3 anos), dois Prefixados (3 e 7 anos) e três IPCA+ (5, 10 e 20 anos). A taxa de cada um é a soma de duas partes, a **taxa base** e o **prêmio de risco do país**, e é revista no fechamento de cada mês. Quem compra trava a taxa do dia da compra.

### A taxa base e o prazo

A taxa base depende do prazo do título. O título curto acompanha o juro de hoje; o longo se aproxima de um juro de longo prazo estável, cerca de 4,5% ao ano acima da inflação, que quase não sai do lugar. Cada prazo mistura os dois com um peso:

```
peso do juro de hoje = 2,5 ÷ (2,5 + anos até o vencimento)
```

Um título de 2,5 anos pesa meio a meio; um de 20 anos pesa só 11% no juro de hoje e 89% no de longo prazo. Daí a conta de cada tipo:

- **Selic:** a taxa base é 0,10% por ano, somada à Selic do dia. Ele rende a Selic de cada dia mais esse acréscimo.
- **Prefixado:** peso × (Selic − 1 ponto) + (1 − peso) × (4,5% + IPCA) + 0,15 ponto por ano de prazo.
- **IPCA+:** peso × (Selic − IPCA) + (1 − peso) × 4,5% + 0,10 ponto por ano de prazo. Aqui só entra o juro real, a parte acima da inflação: a inflação em si o título já soma sozinho.

Exemplos com a Selic a 10% e o IPCA a 4%:

| Título | Peso do juro de hoje | Taxa base |
| --- | --- | --- |
| Prefixado de 3 anos | 45% | 9,2% ao ano |
| IPCA+ de 10 anos | 20% | IPCA + 5,8% ao ano |

Por isso a taxa do título longo muda pouco quando a Selic muda, e a marcação a mercado dele pesa menos.

### O prêmio de risco do país

Na partida com a expansão Governo & Política, a taxa de todos os títulos soma o **prêmio de risco** do país, que cresce com a dívida do governo: zero até 50% do PIB (o que o país produz em um ano), 1,64 ponto com 80% e 3,44 pontos com 100%. Ex.: com a dívida a 80% do PIB e um Prefixado de base 9,2%, a taxa do título vira 10,84% ao ano. Sem a expansão, não há governo nem dívida no jogo, e as taxas seguem só a Selic e o IPCA. A conta, as faixas do termômetro e o que mais o prêmio encarece estão em [Prêmio de risco](./conceitos/premio-de-risco.md).

### Quando um título sai da loja

Os vencimentos são fixos (Selic em 1º de março, Prefixado em 1º de janeiro, IPCA+ em 15 de maio). No fechamento de dezembro, o título cujo prazo restante cai abaixo do piso (Selic 2 anos, Prefixado 2 e 5, IPCA+ 3, 7 e 15) deixa a loja, e outro, mais longo, entra no lugar. Quem já tem o título que saiu o mantém até o vencimento.

## Marcação a mercado

Dá para vender um título do Tesouro em qualquer dia, pelo **preço de mercado de hoje**. Se a taxa subiu desde a sua compra, o título vale menos que a curva (o valor que ele teria se você o carregasse até o vencimento); se a taxa caiu, vale mais. O fator é:

```
fator = ((1 + taxa da compra) ÷ (1 + taxa de hoje)) ^ (dias úteis que faltam ÷ 252)
```

Valor de mercado = valor da curva × fator. O Tesouro Selic e os títulos de banco não têm marcação: valem o que acumularam. No IPCA+, a taxa da conta é só o juro real.

Ex.: você comprou um Prefixado a 10% ao ano e hoje o mesmo prazo paga 12%. Faltam 504 dias úteis (dois anos). O fator é (1,10 ÷ 1,12)² = 0,9646: o título vale 3,5% menos que a curva. Se a taxa de hoje fosse 8%, o fator seria (1,10 ÷ 1,08)² = 1,0374, e o título valeria 3,7% mais. A diferença só vira dinheiro se você vender antes do vencimento: segurando até lá, você recebe a curva.

Quanto mais longo o prazo que falta, mais o fator reage à taxa. Com as mesmas taxas e um só ano restante, o fator seria 0,9821.

## Conta em dólar

A conta em dólar rende 100% do **juro americano** (Fed Funds, a taxa básica dos Estados Unidos) todo dia útil e tem liquidez diária. O valor em reais é o saldo em dólar vezes o dólar do dia: com US$ 2.000 e o dólar a R$ 5,00, a conta vale R$ 10.000; com o dólar a R$ 5,50, vale R$ 11.000, sem o saldo mudar.

O que decide se vale a pena é o dólar contra a diferença entre o CDI e o juro americano. O **empate** é quanto o dólar precisa subir em 12 meses para a conta render o mesmo que o CDI:

```
empate = (1 + CDI) ÷ (1 + juro do Fed) − 1
```

Ex.: com CDI de 13% e Fed de 5%, o empate é 7,6%. R$ 10.000 aplicados a R$ 5,00 viram US$ 1.978,00 (depois do IOF de 1,1%); em um ano, com o Fed a 5%, são US$ 2.076,90. Com o dólar a R$ 5,50 (alta de 10%), valem R$ 11.422,95, contra os R$ 11.300 de um CDB de 100% do CDI, antes do IR. Com o dólar a R$ 5,20, valem R$ 10.799,88 e o CDI ganha. O IOF soma uns 1,1 ponto ao empate, e o IR de 15% corta o ganho dos dois lados.

**O juro americano na partida.** A história é a série do Fed publicada pelo FRED (veja [Indicadores econômicos](../como-usar/central-de-dados.md#indicadores-econômicos)). Depois do último dado real, o juro volta para 3% ao ano, o patamar de longo prazo que o jogo adota (a projeção do próprio Fed, em dezembro de 2026, é de 3,4%), perdendo metade da distância a cada 2 anos: com o Fed a 5%, ele passa a uns 4% em 2 anos e a uns 3,5% em 4. O juro americano não depende do governo da partida.

## Resgate automático

Quando o caixa não cobre uma despesa, o imposto, a parcela de um empréstimo ou outro débito automático (veja os motivos na lista abaixo), o simulador resgata renda fixa antes de recorrer ao cheque especial ou atrasar a parcela. A ordem é:

1. Primeiro, os títulos que resgatam **sem perda**: os de liquidez diária e o Tesouro Selic, do que rende menos para o que rende mais, para você abrir mão antes do que paga menos.
2. Só se a chave **Cobrir despesas também com Prefixado e IPCA+** do [Tesouro](../como-usar/tesouro.md) estiver ligada, o Prefixado e o IPCA+, a preço de mercado, pela menor perda por real obtido. Isso pode realizar perda de marcação.

Cada resgate vira um aviso: "Resgatado R$ X de \{título\}", com "Para cobrir \{motivo\}". Dá para desligar o aviso nas preferências de notificação; o resgate acontece de qualquer jeito.

Os débitos cobertos são: despesa mensal, imprevisto, imposto de renda, parcela de empréstimo ou de consignado, contribuição de festa, taxas e rendimento de gestora, saída de fusão de fundo, aluguel de venda a descoberto, juros de margem, dividendos de posição vendida e recompra forçada. Se, mesmo assim, o caixa não cobre, a parcela de empréstimo vira atraso e o cheque especial cobre o resto das despesas.

## CDB da casa

Quem tem a profissão **Bancário** recebe todo mês três CDBs prefixados exclusivos, de 1, 2 e 3 anos, que pagam 1 ponto acima do Tesouro Prefixado do mesmo prazo, sem liquidez diária e com teto de um salário líquido mensal por CDB. Mais em [Profissão](../como-usar/profissao.md).

## Títulos de banco da sala

Com a expansão [Banco](../como-usar/bancos.md), os bancos dos jogadores emitem CDB, LCI e LCA em % do CDI. O rendimento segue a mesma conta dos outros pós-fixados. O que muda é a emissão:

- cada título ligado tem um volume por mês, escolhido pelo dono e disputado pelos jogadores e pelo público;
- a taxa vai até 130% do CDI no CDB e 110% na LCI e na LCA;
- LCI e LCA só se vendem até o lastro, que é o crédito imobiliário ou rural do banco;
- quem paga o resgate e o vencimento é o caixa do banco.

As contas estão em [Banco](./bancos.md#os-títulos-dos-jogadores).

## Referências

Conferidas em 23/12/2026.

- Banco Central do Brasil. *Calculadora do Cidadão*, correção de valores pelo CDI. [Página](https://www3.bcb.gov.br/CALCIDADAO/publico/exibirFormCorrecaoValores.do?aba=5&method=exibirFormCorrecaoValores). A conta usada no exemplo conferido.
- Federal Reserve Bank of St. Louis. *Federal Funds Effective Rate (DFF)*. [FRED](https://fred.stlouisfed.org/series/DFF). A série do juro americano.
- Federal Reserve (2026). *Summary of Economic Projections*, 9 de dezembro. [Página](https://www.federalreserve.gov/monetarypolicy/fomcprojtabl20261209.htm). A projeção de longo prazo do juro americano.
