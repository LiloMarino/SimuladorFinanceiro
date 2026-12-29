---
description: "A conta da empresa por dentro: o mês na ordem, o preço e a fatia do mercado, o custo da unidade e o estoque, o lucro e o caixa, a qualidade, as fábricas, o contrato de fornecimento, dívida ou sócios, a quebra e como o empresário bot decide."
---

# Empresas, por dentro

Esta página traz as contas e os números da empresa de jogador. Para aprender a usar a tela, comece em [Empresas](../como-usar/empresas.md).

Os exemplos usam uma sala que começa com R$ 100.000 de caixa por jogador, o que dá o **capital mínimo** de R$ 50.000, e o dinheiro que a sala pôs no jogo somando R$ 400.000. Preços e custos estão em reais da **data-base da partida**, o primeiro dia dela, e andam com o IPCA acumulado desde então.

## O mês, na ordem

A empresa fecha um mês por vez, na virada do mês:

1. **Compra o material**: primeiro o que um [contrato](#contrato-de-fornecimento) entrega, depois o do fornecedor do computador.
2. **Produz** até o primeiro destes limites: o plano do dono, o que as fábricas prontas fazem e o que o caixa paga depois da folha.
3. **Guarda no estoque** o que produziu, pelo custo.
4. **Vende** a parte do mercado que lhe cabe, até onde o estoque alcança. A indústria entrega primeiro os contratos.
5. **Paga os custos** fora do estoque: a qualidade, o desgaste das fábricas, os juros da dívida e as multas.
6. **Fecha o lucro**, paga o imposto e o dono retira a parte que escolheu.

O plano novo que o dono salva vale a partir do mês seguinte.

## Os setores

| | Varejo | Construtora | Exportadora | Indústria |
| --- | --- | --- | --- | --- |
| Indicador que move a procura | desemprego | juro real (SELIC menos IPCA) | dólar | PIB de 12 meses |
| Preço médio na data-base | R$ 20 | R$ 50 | 4 dólares | R$ 10 |
| Material no preço médio | 65% | 45% | 40% | 45% |
| Folha no preço médio, com a fábrica cheia | 20% | 28% | 20% | 30% |
| Peso do preço na escolha de quem compra | 4 | 2,5 | 6 | 5 |
| Peso da qualidade | 0,5 | 1 | 0,3 | 0,4 |
| Unidades por mês de uma fábrica, na sala do exemplo | 460 | 100 | 260 | 600 |
| Unidades por mês do setor inteiro, na procura normal | 1.360 | 304 | 780 | 1.720 |

**A procura** muda com o indicador, para cima e para baixo do ponto neutro, e fica entre 40% e 160% da normal:

- **Varejo:** perde 5% a cada ponto de desemprego acima de 8%. Com desemprego de 12%, vende 80% do normal.
- **Construtora:** perde 6% a cada ponto de juro real acima de 7%. Com a SELIC a 15% e o IPCA a 4,5%, o juro real é 10,5% e ela vende 79% do normal.
- **Indústria:** ganha 10% a cada ponto de PIB acima de 1,5%, e perde o mesmo abaixo disso. Com o PIB crescendo 0,5%, vende 90% do normal.
- **Exportadora:** vende sempre o mesmo volume, em dólar, e gasta em real. Com o dólar mais caro, cada unidade rende mais reais com o mesmo custo.

O tamanho de cada setor acompanha o dinheiro que a sala pôs no jogo e o PIB real desde a data-base; a exportadora não cresce com o PIB.

**O material.** O varejo e a construtora compram unidades da indústria. O fornecedor do computador cobra o preço médio da indústria mais 8%, R$ 10,80 na data-base, e nunca falta. Cada unidade do varejo gasta 1,2 unidade da indústria, e cada uma da construtora, 2,1. A exportadora e a indústria compram um material próprio, pelo preço médio vezes a parte do material.

## Preço e fatia do mercado

Quem compra escolhe pela qualidade e pelo preço. Cada empresa tem um **peso**:

$$
\text{peso} = \text{qualidade}^{q} \times \left(\frac{\text{preço médio}}{\text{preço}}\right)^{e}
$$

em que `q` e `e` são os pesos do setor. Os **concorrentes do computador** entram juntos com peso 2. A fatia de cada um é o peso dele sobre a soma.

Ex.: no varejo, uma empresa sozinha com qualidade 1 cobrando o preço médio tem peso 1 e fica com 1 ÷ (1 + 2), um terço das 1.360 unidades: 453, a fábrica quase cheia. Se ela cobrar R$ 19, o peso vai a 1,23 e a fatia a 38%. Se cobrar R$ 21 com qualidade 1,2, o peso fica em 0,90.

A procura que uma empresa não atende, por falta de estoque, vai para as outras. Os concorrentes do computador nunca faltam.

## Custo, estoque e lucro

O **custo da unidade** é o material mais a folha das fábricas dividida pelo que elas produziram. Fábrica parada encarece cada unidade, e o mês sem nenhuma unidade produzida põe a folha inteira no custo do mês. O estoque sai pelo **custo médio**.

Ex.: a empresa compra 1.000 unidades de material a R$ 40 e paga R$ 25.000 de folha. Cada unidade custou R$ 65. Ela vende 900 a R$ 100:

| | |
| --- | --- |
| Receita | R$ 90.000 |
| Custo do que vendeu, 900 × R$ 65 | −R$ 58.500 |
| Qualidade | −R$ 8.000 |
| Desgaste das fábricas | −R$ 5.000 |
| Juros | −R$ 3.500 |
| **Lucro antes do imposto** | **R$ 15.000** |
| Imposto de 34% | −R$ 5.100 |
| **Lucro** | **R$ 9.900** |

Sobram 100 unidades no estoque, que valem R$ 6.500.

**Lucro não é caixa.** O caixa do mesmo mês sobe R$ 8.400, e não R$ 9.900: as 100 unidades do estoque já foram pagas, mas só viram custo quando venderem; o desgaste é custo, mas não sai do caixa. Em todo mês, o lucro menos a retirada é a variação do **patrimônio**: o caixa, o estoque, o material guardado e as fábricas, menos a dívida.

**O imposto** é 34% do lucro do mês. Com a expansão Governo, a alíquota é a que o presidente mantém para a sua empresa: o IR das empresas, mais ou menos o que o setor dela paga, ou zero se o setor estiver isento ([Governo](./governo-medidas-e-economia.md#o-imposto-da-empresa-e-do-banco-do-jogador)). O prejuízo de meses anteriores abate até 30% do lucro de cada mês seguinte, até se esgotar.

## Qualidade

Qualidade 1 é a média do setor. O **gasto de referência**, o que sustenta a qualidade 1, é 4% do que as fábricas cheias faturam ao preço médio. No varejo, com uma fábrica, R$ 368 por mês.

$$
\text{qualidade que o gasto sustenta} = 0{,}3 + 0{,}7 \times \frac{\text{gasto}}{\text{gasto de referência}}
$$

Sem gasto, ela vai a 0,3, o piso, e o teto é 2. Ex.: gastar o dobro da referência sustenta 1,7. A qualidade anda **um décimo do caminho por mês** até esse nível, então cortar o gasto só aparece aos poucos, meses depois, e voltar a gastar também.

## Fábricas

- Custa 40% do capital mínimo, corrigido pelo IPCA: R$ 20.000 na sala do exemplo.
- Fica pronta em 6 meses. A primeira vem com a fundação e já funciona.
- Paga a folha todo mês depois de pronta, produzindo ou não.
- Desgasta em 10 anos: o custo dividido por 120 meses vai para o desgaste de cada mês, até o valor no balanço zerar.
- **Fechar** devolve metade do valor que ela ainda tem no balanço e paga 3 folhas de rescisão. A outra metade entra no desgaste do mês. A fábrica em obra não tem folha a rescindir.

## Contrato de fornecimento

A indústria pode fornecer ao varejo ou à construtora por um contrato com preço e quantidade fixos por 6 meses.

- O preço fica a até 30% do **preço de mercado**, que é o preço médio da indústria. Na data-base, entre R$ 7 e R$ 13.
- A indústria entrega do estoque no começo do mês. O comprador paga na entrega, e o material que sobra fica para o mês seguinte.
- **Entrega faltando:** a indústria paga 20% do que faltou, pelo preço do contrato, e o comprador completa no fornecedor do computador.
- **Comprador sem caixa:** ele leva o que o caixa paga e deve 20% do resto, e o material que falta vem do fornecedor do computador. A mercadoria que sobrou fica com a indústria. Quem não consegue pagar nem a multa quebra.
- **Romper:** quem rompe paga 20% de tudo o que falta entregar. Ex.: 500 unidades por mês a R$ 10 com 4 meses pela frente dão R$ 4.000 de multa.
- Se o fornecedor quebra, o contrato acaba sem multa, e o comprador volta ao fornecedor do computador no mês seguinte.

Contra o fornecedor do computador, um contrato a R$ 10 economiza R$ 0,80 por unidade, R$ 400 por mês em 500 unidades.

## Dívida ou sócios

Para crescer além do caixa, a empresa capta. Os dois caminhos têm preços diferentes.

### Dívida: a debênture

A empresa vende um título que rende o CDI mais um adicional e vence em 2 a 5 anos. O juro de cada mês diminui o lucro e se soma à dívida, sem sair do caixa: a empresa paga o que captou e todo o juro de uma vez, no vencimento. A dívida vai até **2 vezes o patrimônio**. O adicional sai da **nota**, que vem do balanço: quantas vezes o lucro operacional de 12 meses (antes dos juros e do imposto) paga os juros de 12 meses.

| Cobertura dos juros | Nota | Adicional ao ano sobre o CDI |
| --- | --- | --- |
| 8 vezes ou mais | AAA | 0,5% |
| 6 | AA | 0,9% |
| 4 | A | 1,5% |
| 2,5 | BBB | 2,5% |
| 1,5 | BB | 3,5% |
| 1 | B | 4,8% |
| menos de 1 | CCC | 6% |

Com menos de 12 meses de vida, a nota sai da dívida sobre o patrimônio: até 0,25, A; até 0,5, BBB; até 1, BB; acima, B. Sem dívida, conta a que ela está para emitir. Empresa em CCC não emite.

A emissão fica à venda até o fim do mês. A sala compra primeiro; no fechamento de cada pregão, os **investidores de fora da sala** levam a parte deles do que a sala deixou, em passos iguais até o último pregão do mês. A parte sai da nota com que a emissão nasceu:

| Nota | Parte do que a sala deixou |
| --- | --- |
| AAA | 95% |
| AA | 85% |
| A | 70% |
| BBB | 50% |
| BB | 30% |
| B | 10% |

Ex.: emissão de R$ 20.000 com nota A e R$ 5.000 vendidos à sala: os investidores levam até R$ 10.500 no mês. Cada compra deles é de pelo menos R$ 1.000, a compra mínima da debênture. O dinheiro é o mesmo bolso que compra as ações das empresas e as cotas das gestoras: o que vai para a dívida não vai para elas, e o que a empresa paga no vencimento, ou o que a quebra reparte a eles como credores, volta para o bolso.

O adicional se compõe com o CDI:

$$
\text{juro ao ano} = (1 + \text{CDI}) \times (1 + \text{adicional}) - 1
$$

Ex.: com o CDI a 12% e a nota A, R$ 20.000 em debêntures custam 13,68% ao ano, cerca de R$ 215 no primeiro mês. Em 2 anos, a empresa devolve cerca de R$ 25.850.

### Sócios: abrir o capital

A empresa vende ações novas na bolsa. O dinheiro entra no caixa e não vence, mas os novos sócios ficam com parte do lucro e do voto. A ação vale o **patrimônio por ação** mais um prêmio de duas vezes a distância entre o retorno sobre o patrimônio de 12 meses e a SELIC, até 20% para cima ou para baixo. Ex.: patrimônio de R$ 100 por ação, retorno de 20% e SELIC de 12% dão R$ 116.

## Quebra

A empresa quebra em três casos:

- **Falta caixa para as contas do mês**, no fechamento dele.
- **Falta caixa no vencimento da debênture.** Ou todos os credores recebem inteiro naquele dia, ou a empresa quebra antes de pagar o primeiro.
- **O patrimônio fica negativo**, ou seja, ela deve mais do que tem. É conferido no fechamento de cada pregão.

As fábricas e o estoque são vendidos por metade do valor no balanço, e o que render vai no mesmo dia para os credores, na proporção do que cada um tem a receber. Ex.: com R$ 100.000 devidos e R$ 40.000 de liquidação, quem tem R$ 10.000 a receber leva R$ 4.000. O dono perde o capital e espera 6 meses para fundar outra.

## Empresas de bot

A regra **Bots fundam empresas** do [lobby](../como-usar/lobby.md) vai de 0 a 3. Os bots que viram empresários são sorteados entre os da sala com a semente da partida: a mesma partida sorteia sempre os mesmos. Quem já foi sorteado para fundar banco vai para o fim da fila, e só funda empresa quando faltam outros bots.

### A fundação

Na primeira virada do mês, que é o primeiro pregão do segundo mês, cada bot sorteado funda uma empresa com o **capital mínimo**, metade do caixa inicial da sala, num setor que nenhum outro bot ocupa. Até fundar, ele guarda esse valor fora da estratégia. Quem não tiver o caixa tenta de novo na virada seguinte, e quem perder a empresa numa quebra espera 6 meses, como um jogador. Os nomes são inventados, de pedras (Quartzo S.A., Opala S.A.).

Depois que a empresa de um bot abre o capital, um jogador sem empresa pode tomar o comando dela numa assembleia, como na de qualquer dono. Com a empresa nas mãos de um jogador, o bot para de decidir por ela.

### Os três estilos

Na virada do mês, o empresário bot olha o balanço, o mês que fechou e o setor, e decide o plano do mês que começa, a fábrica, a dívida e a abertura do capital. Ele usa as mesmas operações de um dono jogador, com as mesmas travas. A fábrica que a dívida paga espera a emissão vender: o bot a abre quando o caixa cobre o preço dela.

| | Briga por preço | Aposta em qualidade | Cauteloso |
| --- | --- | --- | --- |
| Preço de partida, sobre o médio | 95% | 105% | 100% |
| Preço mais baixo que aceita | 80% | 95% | 85% |
| Passo do preço por mês, para cima e para baixo | 1% e 3% | 2% e 2% | 2% e 2% |
| Gasto com qualidade, sobre o de partida do setor | 80% | 125% | 100% |
| Caixa guardado antes de retirar | 2 meses de custo | 2 meses | 4 meses |
| Retirada com o caixa guardado | todo o lucro | todo o lucro | 60% do lucro |
| Estoque de folga | 20% da venda | 20% | 10% |
| Fábrica nova | cheia por 4 meses, a 115% do preço médio | por 6 meses, a 130% | por 9 meses, a 120%, até 2 fábricas |
| A fábrica nova sai de | caixa ou debênture, até metade do patrimônio e com juro até 20% ao ano | caixa ou abertura de capital | só caixa |

Um **mês de custo** é a folha e o material das fábricas cheias. Todos têm um teto de 160% do preço médio e cobram pelo menos o custo da unidade mais 5%.

### O que todos fazem

| O que ele vê | O que ele faz |
| --- | --- |
| A fábrica cheia vendeu quase tudo (sobrou até um décimo do que vendeu) | Sobe o preço um passo e produz a fábrica cheia |
| Sobrou mais de dois quintos do que vendeu | Baixa o preço um passo |
| Na exportadora, a fábrica sobrou e o estoque acabou | Baixa o preço um passo para encher a fábrica |
| Nenhum dos casos acima | Mantém o preço e produz o que vendeu mais a folga, menos o estoque |
| O setor piora: a procura caiu 5 pontos no ano ou está abaixo de 90% (3 pontos e 95% no cauteloso) | Não retira lucro, não abre fábrica e produz só o que vendeu, menos o estoque; se vendeu tudo, produz o que vendeu mais a folga, para a venda não ficar presa no estoque |
| Mais de uma fábrica e, em 6 meses, a venda média coube em quatro quintos das outras | Fecha uma |
| Uma debênture vence nos próximos 3 meses e o caixa, guardada a reserva, não paga | Emite outra para pagar, se couber na dívida |
| Proposta de contrato como comprador | Aceita se sai mais barata que o fornecedor do computador, até o material das fábricas cheias |
| Proposta de contrato como fornecedor | Aceita se paga pelo menos o preço de mercado, até o que a fábrica produz além do que vendeu |
| Indústria sem contrato e com mais de um décimo da fábrica sobrando | Propõe ao varejo ou à construtora, ao preço de mercado, o que sobra da fábrica, até o material que as fábricas da outra gastam cheias |
| Varejo ou construtora sem contrato | Propõe à indústria, ao preço de mercado, o material que as fábricas cheias gastam |

O bot responde na hora a proposta que recebe. Ele faz um contrato por vez, e a empresa que recusou uma proposta dele só recebe outra 6 meses depois.

A debênture que vence nos próximos 3 meses entra na conta com o que captou e todo o juro até o vencimento, que é o que a empresa paga nele.

**Abrir fábrica** pede, além da fábrica cheia e do preço do estilo, procura que encha a nova: o que a empresa venderia ao preço médio, pela força do preço no setor, precisa encher 90% das fábricas com a nova. Ex.: no varejo, vendendo as 460 unidades da fábrica a 120% do preço médio, a procura ao preço médio seria de 460 × 1,2⁴, cerca de 954 unidades, mais que as 828 que são 90% de duas fábricas: ela abre. Na construtora, com o preço pesando 2,5, vender tudo a 120% dá só 1,2 elevado a 2,5, que é 1,58 vez a venda, e ela espera.

Na exportadora, que vende sempre o mesmo volume, a procura dessas contas é o dólar descontado o IPCA desde a data-base, porque é ele que dá a receita em reais.

## Regras que existem para equilibrar o jogo

Estes números não vêm da vida real. Eles existem para o mercado ter tamanho, a escolha ter peso e nenhum plano fixo vencer o bem cuidado.

| Regra | Valor | Para quê |
| --- | --- | --- |
| Concorrentes do computador | peso 2, como duas empresas médias | Sozinha no setor, a empresa ao preço médio vende a fábrica cheia |
| Tamanho do setor | uma fração do dinheiro que a sala pôs no jogo | A sala grande tem mercado grande |
| Procura | entre 40% e 160% da normal | Nenhum indicador zera ou explode um setor |
| Fornecedor do computador | preço médio da indústria mais 8%, e nunca falta | O contrato entre amigos ganha no máximo a margem dele |
| Faixa do preço do contrato | até 30% do preço de mercado | Ninguém passa dinheiro ao amigo vendendo quase de graça |
| Qualidade | piso 0,3, teto 2, anda um décimo por mês | Gastar sem fim não compra o mercado, e cortar não sai de graça |
| Fábrica | 40% do capital mínimo, fatura por mês de 25% a 46% do que custou | A empresa cuidadosa rende perto de 20% ao ano |
| Gasto de partida com qualidade do bot | 220% da referência no varejo e na construtora, 60% na exportadora, 120% na indústria | Os três estilos se equilibram no mesmo setor |
| Bot só baixa o preço para encher a fábrica na exportadora | onde o preço pesa 6 | A unidade a mais só paga a baixa onde o preço decide a compra |
| Investidores de fora compram a debênture | de 95% (AAA) a 10% (B) do que a sala deixou, até o fim do mês | A empresa de uma sala pequena capta, e a nota pesa no quanto |

## Valores em vigor

| Regra | Valor |
| --- | --- |
| Capital mínimo para fundar | metade do caixa inicial da sala |
| Empresas por jogador | 1 |
| Espera para fundar de novo depois de uma quebra | 6 meses |
| Fábrica | 40% do capital mínimo, pronta em 6 meses, desgaste em 10 anos |
| Fechar fábrica | devolve metade do valor no balanço e paga 3 folhas de rescisão |
| Imposto sobre o lucro | 34% (muda com o presidente, na partida com governo) |
| Abatimento do prejuízo | até 30% do lucro do mês |
| Gasto de referência da qualidade | 4% do que as fábricas cheias faturam ao preço médio |
| Contrato de fornecimento | 6 meses, preço a até 30% do de mercado |
| Multa da entrega que falta | 20% do que faltou |
| Multa de romper | 20% do que falta entregar |
| Dívida | até 2 vezes o patrimônio, prazo de 2 a 5 anos; CCC não emite |
| Aviso de caixa curto | caixa para menos de 3 meses |
| Empresas de bot | de 0 a 3, em setores diferentes |

## Na vida real e no jogo

| Assunto | Na vida real | No jogo |
| --- | --- | --- |
| Imposto sobre o lucro | IRPJ de 15%, mais 10% sobre o lucro que passa de R$ 20 mil por mês, e CSLL de 9% | 34% sobre o lucro inteiro, como se todo ele passasse dos R$ 20 mil |
| Prejuízo de anos anteriores | Abate até 30% do lucro ajustado | Até 30% do lucro do mês |
| Debênture | Título que dá a quem compra um crédito contra a empresa, nas condições da escritura | CDI mais o adicional da nota, sem garantia |
| Concorrência | Milhares de empresas, cada uma com custo e marca próprios | As empresas da sala e um peso fixo para todo o resto |
| Rescisão | Aviso prévio, verbas e a multa do FGTS, que variam com cada empregado | 3 folhas da fábrica |
| Quebra | A falência passa por um juiz, e a lei separa os credores em classes | O que a liquidação render vai a todos os credores na proporção do que cada um tem a receber |

## Referências

Conferidas em 27/12/2026. A empresa do jogo é uma versão simplificada, com os números de mercado, qualidade e fábrica próprios do jogo.

- Brasil. *Lei 9.249/1995*, art. 3º. [Planalto](https://www.planalto.gov.br/ccivil_03/leis/l9249.htm). A alíquota de 15% do IRPJ e o adicional de 10% sobre o lucro que passa de R$ 20 mil por mês.
- Brasil. *Lei 7.689/1988*, art. 3º, inciso III. [Planalto](https://www.planalto.gov.br/ccivil_03/leis/l7689.htm). A CSLL de 9% das empresas que não são instituições financeiras.
- Brasil. *Lei 9.065/1995*, art. 15. [Planalto](https://www.planalto.gov.br/ccivil_03/leis/l9065.htm). A compensação do prejuízo fiscal, limitada a 30% do lucro ajustado.
- Brasil. *Lei 6.404/1976*, art. 52. [Planalto](https://www.planalto.gov.br/ccivil_03/leis/l6404consol.htm). A debênture como direito de crédito contra a companhia.
- Brasil. *Lei 11.101/2005*. [Planalto](https://www.planalto.gov.br/ccivil_03/_ato2004-2006/2005/lei/l11101.htm). A recuperação judicial e a falência, com os credores separados em classes.
