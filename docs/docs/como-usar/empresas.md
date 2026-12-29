---
description: Fundar uma empresa num dos quatro setores, decidir o preço, a produção, a qualidade e as fábricas, fechar contratos de fornecimento, captar com dívida ou sócios e entender a quebra.
---

# Empresas

Uma **empresa** compra material, produz, guarda em estoque e vende. O lucro é a conta do mês: o que ela vendeu menos o que custou o que foi vendido, os gastos do mês e o imposto. Ex.: vender 900 unidades a R$ 100 que custaram R$ 65 cada, gastando R$ 16.500 no mês, dá R$ 15.000 antes do imposto e R$ 9.900 depois dele.

As empresas existem na partida com a expansão **Empresas**, ligada pelo host no [lobby](./lobby.md). As contas, as tabelas e os números estão em [Empresas, por dentro](../como-funciona/empresas.md).

A aba **Empresas** de **Negócios da sala**, no grupo **Mercado** do menu, lista as empresas de todos os jogadores, da de maior patrimônio para a menor, com o dono, o setor, a nota de risco e a **fatia**: quanto do mercado do setor cada uma vendeu no último mês. As quebradas ficam no fim da tabela, e o ranking de cada setor vem depois. A sua também tem uma linha própria em **Meus negócios**, no menu.

## A página da empresa

No alto ficam o nome, a sigla, o setor, se o capital é aberto ou fechado e quatro números: o **lucro do último mês**, o **caixa**, a **fatia do mercado** e a [nota de risco](#captar-dívida-ou-sócios). Abaixo vêm as abas do dono:

| Aba | O que tem |
| --- | --- |
| **Suas ações** | o que pede uma decisão agora, o plano do mês seguinte, as fábricas, o que você pode fazer como dono e o setor hoje |
| **Resultado** | a conta do último mês, o balanço e os meses fechados |
| **Contratos** | as propostas e os contratos de fornecimento (a exportadora não tem) |
| **Captação** | a dívida ao lado dos sócios, as debêntures e o limite de dívida |
| **Acionistas** | o preço da ação, quem tem quanto e os dividendos |
| **Assembleia** | as votações que trocam o dono |

Quem não é o dono vê a fatia, a nota, o patrimônio, a data de fundação e se o capital é aberto ou fechado, com as abas **Suas ações** (comprar e vender a ação e ver o setor), **Acionistas** e **Assembleia**. Com o capital fechado, o preço e a conta das ações ficam com o dono.

## Fundar uma empresa

Dá para deixar a empresa pronta antes da partida, na aba [Meus negócios](./lobby.md#meus-negócios) do lobby, e o formulário daqui abre com o que você salvou lá.

Cada jogador tem uma empresa por vez. Quem tem gestora ou banco também pode ter. A fundação começa em **Fundar negócio**, no grupo **Meus negócios** do menu, no card **Empresa**. Para fundar, escolha:

- o **setor**, que decide o que mexe com a sua venda;
- o **nome**, de 3 a 40 letras;
- o **ticker** da ação, com quatro letras e o 3 (ex.: TECA3);
- o **capital**, que sai do seu caixa pessoal. O mínimo é metade do caixa inicial da sala. Ex.: numa sala que começa com R$ 100.000, o mínimo é R$ 50.000.

A primeira fábrica vem com a fundação e já produz no primeiro mês. Ela custa 40% do capital mínimo, R$ 20.000 no exemplo, que saem do capital: a empresa começa com a fábrica e R$ 30.000 de caixa.

| Setor | Vende menos quando | Compra o material de | Preço médio na data-base |
| --- | --- | --- | --- |
| Varejo | o desemprego sobe | a indústria | R$ 20 |
| Construtora | o juro real (SELIC menos IPCA) sobe | a indústria | R$ 50 |
| Exportadora | o dólar cai | fornecedor próprio | 4 dólares |
| Indústria | o PIB cresce pouco | fornecedor próprio | R$ 10 |

A exportadora vende sempre o mesmo volume, em dólar, e gasta em real. A indústria vende para o mercado e, por [contrato](#contratos-de-fornecimento), para o varejo e a construtora.

Quem perde a empresa numa [quebra](#quebra) só funda outra depois de 6 meses.

## Operar

A aba **Suas ações** tem as quatro decisões. Cada uma mostra a prévia do mês antes de salvar, e a mudança vale a partir do mês seguinte.

- **Preço:** quanto cobrar por unidade. Mais barato que o preço médio do setor, a empresa vende mais; mais caro, vende menos. O preço pesa mais na exportadora e na indústria, e menos na construtora.
- **Produção:** quantas unidades fazer por mês, até o que as fábricas prontas produzem e o que o caixa paga. Produzir mais do que vende enche o estoque, que já foi pago e só vira custo quando vender.
- **Qualidade:** quanto gastar por mês. Mais qualidade atrai quem compra pelo mesmo preço, ou deixa cobrar mais. Ela muda devagar: um décimo do caminho por mês, então cortar o gasto só aparece meses depois.
- **Fábricas:** abrir uma nova, que fica pronta em 6 meses, ou fechar uma, que devolve metade do valor dela e paga 3 meses de folha de rescisão. A fábrica paga a folha todo mês, produzindo ou não.

O dono escolhe também quanto do lucro do mês retirar para o caixa pessoal.

## Acompanhar

A aba **Resultado** mostra o que segurou a venda no último mês:

- **Procura:** o mercado levou menos do que havia no estoque. Baixar o preço ou subir a qualidade traz mais gente.
- **Fábrica:** vendeu tudo o que as fábricas fizeram. Dá para subir o preço ou pensar em outra fábrica.
- **Caixa:** faltou dinheiro para o material. O caixa precisa de folga.

O lucro e o caixa andam diferente: o estoque parado já saiu do caixa e ainda não é custo, e o desgaste da fábrica é custo que não sai do caixa. A mesma aba traz a conta do mês linha a linha, da receita ao lucro, o balanço de hoje e o histórico.

Em **Suas ações**, o cartão **Para decidir agora** avisa quando o caixa paga menos de 3 meses no ritmo do último mês, quando uma fábrica vai ficar parada e quando a fábrica segurou a venda, com o botão que resolve. As propostas de contrato e as votações que esperam você aparecem no mesmo cartão.

## Contratos de fornecimento

A indústria pode fornecer ao varejo ou à construtora de outro jogador. A exportadora não tem contratos.

- Um lado propõe o **preço** e a **quantidade por mês**, e o outro aceita ou recusa. O contrato prende os dois por 6 meses.
- O preço fica a até 30% do preço de mercado da indústria. Na data-base, entre R$ 7 e R$ 13.
- O preço é fixo: se o mercado sobe de R$ 10 para R$ 11,50, o comprador ganhou a aposta.
- **Entrega faltando:** a indústria paga 20% do que faltou, e o comprador completa no fornecedor do computador.
- **Comprador sem caixa:** ele leva o que o caixa paga e deve 20% do resto. A mercadoria que sobrou fica com a indústria.
- **Romper:** quem rompe paga 20% de tudo o que falta entregar. Ex.: 500 unidades por mês a R$ 10 com 4 meses pela frente dão R$ 4.000.

Sem contrato, o varejo e a construtora compram do **fornecedor do computador**, que cobra o preço médio da indústria mais 8% e nunca falta. Um contrato a R$ 10 economiza R$ 0,80 por unidade contra ele.

## Captar: dívida ou sócios

Para crescer além do caixa, há três caminhos:

- **Aportar:** pôr mais dinheiro do seu bolso, a qualquer hora.
- **Dívida:** emitir uma debênture, que rende o CDI mais um adicional. O juro diminui o lucro todo mês e se soma à dívida, e a empresa paga tudo de uma vez no vencimento, de 2 a 5 anos depois. O adicional sai da nota da empresa, que vem do balanço: quanto mais o lucro cobre os juros, menor ele é. A dívida vai até 2 vezes o patrimônio, e empresa com a nota CCC não emite. A aba **Captação** mostra a nota, quanto ainda dá para dever, a prévia do juro antes de emitir e o próximo vencimento, com o valor a pagar e quanto falta no caixa.
- **Sócios:** abrir o capital na bolsa e vender ações novas. O dinheiro não vence, mas os sócios ficam com parte do lucro e do voto, e numa assembleia os votos podem trocar quem comanda. As ofertas de ações de empresas aparecem em [Ofertas públicas](./gestoras.md#comprar-cotas-de-uma-gestora).

A dívida cobra juro e precisa ser paga mesmo no ano ruim. Os sócios não cobram juro, mas levam parte de todo lucro que vier.

## Quebra

A empresa quebra em três casos:

- **Falta caixa para as contas do mês**, no fechamento dele.
- **Falta caixa no vencimento da debênture.** Ou todos os credores recebem inteiro naquele dia, ou a empresa quebra antes de pagar o primeiro.
- **O patrimônio fica negativo**, ou seja, ela deve mais do que tem. É conferido no fechamento de cada pregão.

As fábricas e o estoque são vendidos por metade do valor no balanço, e o que render vai no mesmo dia para os credores, na proporção do que cada um tem a receber. Ex.: com R$ 100.000 devidos e R$ 40.000 de liquidação, quem tem R$ 10.000 a receber leva R$ 4.000.

O dono perde o capital e espera 6 meses para fundar outra.

## Empresas de bot

No lobby, o host escolhe em **Bots fundam empresas** quantos bots da sala viram empresários, de nenhum a 3, em setores diferentes entre si. Os bots fundam no segundo mês da partida, com o capital mínimo. A empresa de um bot é como a sua: disputa o mercado do setor, propõe e aceita contratos, emite dívida, abre o capital e pode quebrar. Se ela estiver na bolsa, você pode tomar o comando dela numa assembleia, desde que não tenha empresa.

Cada bot empresário tem um estilo: o que **briga por preço**, cobrando abaixo do médio e crescendo com dívida; o que **aposta em qualidade**, cobrando mais e crescendo com sócios; e o **cauteloso**, que guarda mais caixa e só cresce com o que tem. Todos seguram o lucro quando o setor piora e produzem menos quando o estoque sobe. Como cada um decide está em [Empresas, por dentro](../como-funciona/empresas.md#empresas-de-bot).
