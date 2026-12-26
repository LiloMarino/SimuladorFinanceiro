---
description: "A página Profissão: renda do mês, risco de demissão, o que mexe no seu salário e o histórico do que você fez."
---

# Profissão

A página **Profissão** mostra o que a sua profissão rende, o que ameaça essa renda e o que você pode fazer com ela. Ela existe nas partidas com a expansão [Vida e profissão](../referencia/regras-da-partida.md#vida-e-profissão) e o salário no modo **Uma profissão por jogador**, em qualquer tipo de partida, e fica no menu, no grupo **Expansões**. Sem a expansão, ou no modo **Salário igual**, em que todos recebem o mesmo, o item não aparece no menu; se você abrir o endereço da página mesmo assim, o jogo leva para a [Carteira](./carteira.md).

## Escolher a profissão

A escolha acontece no lobby, em **Minha preparação**, na aba **Profissão**. A aba fica desabilitada, com a marca "desligada nas regras", quando a sala não usa uma profissão por jogador. A profissão muda só o que entra por mês e o que o governo faz com a sua renda: a despesa e a meta da partida são as mesmas para todos.

Algumas profissões pedem uma escolha a mais. O Comissionado precisa de um partido, o que só existe com **Governo & Política** ligado, e o Banqueiro de ofertas precisa das **Gestoras** ligadas. A profissão fica no seu perfil e vale nas próximas salas; numa partida salva, vale a que foi guardada nela.

Como cada uma das profissões rende e quais regras ela traz estão em [Profissões](../como-funciona/profissoes.md). O lobby está em [Lobby](./lobby.md).

## O topo da página

O cabeçalho traz o nome, o ícone e a descrição da profissão, as marcas **Afetado por** (os indicadores da economia que mexem na sua renda) e quatro números.

![A página do Servidor, com a renda, o reajuste ao ano, o risco e a margem do consignado](/demo/screens/profession.png)

**Renda do mês** é o que entrou este mês. Para o CLT e o Servidor é o salário já reajustado; para quem tem hora extra ou comissão, o valor inclui essa parte; para o Aposentado, a renda vitalícia; para o Empreendedor, o lucro e o quanto dele volta para a empresa.

**Reajuste acima do IPCA** diz quanto o seu salário sobe por ano além da inflação. Com IPCA de 4% e reajuste 1,5% acima, o salário sobe 5,5%. Quanto maior, melhor; zero significa que a renda só repõe a inflação. Sem reajuste a mostrar, aparece "—".

**Chance de demissão** compara o seu risco com o normal, em "N× a normal". Com desemprego de 5,5%, o risco de 0,6× equivale a cerca de 4 demissões em cada 1.000 pessoas por mês, em vez de 6. Abaixo de 1× é melhor que o normal; profissões sem esse risco mostram "Sem risco".

**Imprevisto de saúde** diz quanto um imprevisto custa para você em relação ao custo padrão, em "N× o custo". Com 2× (caso de quem faz hora extra), um imprevisto de R$ 10.000 vira R$ 20.000.

## A mecânica da profissão

Logo abaixo do cabeçalho há um bloco com o título "Sua mecânica", seguido do nome do que é próprio da sua profissão: FGTS e hora extra no CLT, consignado no Servidor, reinvestimento no Empreendedor, previdência no Aposentado, imóveis no Locador, trava de câmbio e mix no Exportador, e assim por diante. É ali que ficam as ações da profissão, como matricular num curso, vender um imóvel, mudar o mix de produtos ou aplicar o que sobrou na Renda fixa. Cada profissão tem o seu bloco, com os botões que ela usa.

![O Locador comprando um kitnet, com o aluguel e a renda do mês subindo](/demo/gifs/profession.gif)

Mudar de profissão no meio da partida converte o que estava preso à anterior. O FGTS do CLT cai inteiro, sem multa; o capital do Empreendedor é vendido com desconto de 20%; a previdência do Aposentado é resgatada com Imposto de Renda regressivo.

## O que move a sua renda

A seção **O que move sua renda** mostra "Os indicadores que mexem no seu salário, nos últimos 12 meses", cada um num gráfico: PIB de 12 meses, desemprego, variação do dólar, Selic, IGP-M de 12 meses, aumento dos servidores e outros, conforme a profissão. Serve para ver de onde vem a mudança na renda do mês.

Se nenhum indicador mexe na sua renda, a seção avisa "Nenhum indicador mexe na sua renda"; se só a inflação mexe, avisa "Sua renda só sobe com o IPCA".

## Histórico de uso

O **Histórico de uso** lista "o que você fez e o que o jogo mudou na sua profissão". Os filtros **Tudo**, **Suas ações** e **Do jogo** separam o que foi decisão sua do que veio da partida. Enquanto não há nada, a lista diz "Nada aconteceu ainda", "Você ainda não mexeu na profissão" ou "O jogo ainda não mudou nada", conforme o filtro.
