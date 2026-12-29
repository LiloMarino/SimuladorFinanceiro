---
description: Fundar e gerir uma gestora, operar alavancado por ela, emitir e recomprar cotas, levar propostas à assembleia, dividir a gestão com co-gestores e comprar cotas de outras gestoras.
---

# Gestoras

Uma **gestora** é um fundo da sala: o gestor investe o dinheiro dela e os cotistas compram **cotas**. O valor de uma cota é o patrimônio por cota, que é tudo o que a gestora tem menos o que ela deve, dividido pelo número de cotas. Ex.: R$ 1.000.000 de patrimônio e 10.000 cotas dão R$ 100,00 por cota. A conta completa, com o preço de ranking, as taxas e as regras de voto, está em [Gestoras, por dentro](../como-funciona/gestoras.md).

Cada gestora tem uma página com abas: **Suas ações**, **Resultado**, **Carteira**, **Cotas**, **Assembleia** e, só para o gestor, **Configurações**. O que cada jogador pode fazer fica na aba **Suas ações**, em grupos como **Como gestor**, **Como co-gestor** e **Como cotista**, e as pendências (um convite, uma votação, uma preferência de compra) aparecem no topo, em **Para decidir agora**.

![A página da gestora Aurora Gestão vista pelo gestor, com o patrimônio por cota, o rendimento e o retorno em 12 meses e o lucro por cota mês a mês](/demo/screens/fund-details.png)

## Fundar uma gestora

Só funda quem não tem gestora: quem já gere uma não funda outra, e a gestora em licença pela presidência conta como dele. Quem perdeu a gestora numa assembleia ou numa [quebra](#quebra) pode fundar outra, mas só depois de 6 meses. A fundação começa em **Fundar negócio**, no grupo **Meus negócios** do menu, no card **Gestora**, pelo botão **Fundar uma gestora**. Durante a espera, o card mostra o dia em que libera. Ser co-gestor não conta como ter uma.

Cada gestora que você gere ou em que é co-gestor ganha uma linha própria em **Meus negócios**, que leva direto à página dela; a linha do co-gestor traz o selo **Co-gestor**, e um ponto avisa que há algo a decidir.

A página **Fundar uma gestora** pede quatro coisas: o **nome e a sigla** da cota, que não mudam depois; **o que sai da carteira**, em caixa e ações, que você também pode levar mais tarde; as **taxas**, até o teto da partida; e o [**tipo de risco**](#alavancar-pela-gestora). O cartão **Como a gestora nasce** mostra quantas cotas você recebe.

![Fundando a Aurora Gestão, do nome e do caixa às taxas, e vendo a gestora na lista da sala](/demo/gifs/fund.gif)

A gestora nasce fechada: só você é cotista. Para a sala poder comprar, a aba **Suas ações** mostra três passos, nesta ordem:

1. **Levar da carteira.** Você leva caixa e ações da sua carteira em troca de cotas, a R$ 100,00 cada na primeira vez. O botão vira **Levar mais** depois.
2. **Conferir as taxas.** A administração e a performance (a parte do lucro que passa do CDI) saem do patrimônio da gestora, e o diálogo mostra o teto que a sala permite.
3. **Abrir a oferta.** Qualquer investidor compra cotas ao patrimônio por cota enquanto a oferta durar. Quando ela fecha, a cota passa a ser negociada no mercado. O diálogo mostra, com a regra ligada, quanto há de [dinheiro dos investidores](../como-funciona/gestoras.md#o-dinheiro-dos-investidores) livre, de onde o formador de mercado paga a parte dele; o ⓘ ao lado mostra o total dos investidores e quanto dele está livre para a gestora.

Quem liga a gestora na aba **Meus negócios** da [preparação](./lobby.md#meus-negócios) do lobby já começa a partida com ela pronta, com o capital que escolheu já em cotas e as taxas valendo desde o 1º mês, e pode convidar até 3 co-gestores entre os jogadores da sala, cada um com a sua parte das taxas. Ex.: Ana funda a Aurora Gestão e convida o Caio com 20%; ele aceita na preparação e, no 1º dia, já opera a carteira da Aurora. O convidado aceita ou recusa na própria preparação; aceitar não impede de fundar a sua gestora. Convite sem resposta quando a partida começa cai.

## Operar pela gestora

Ao escolher a gestora no seletor de caixa da barra de cima, a boleta de renda variável inteira troca para a cor da expansão Gestoras: o cabeçalho passa a dizer **Operando pela** e o nome da gestora, e o botão diz **Comprar** ou **Vender** o ativo **pela gestora**. A conta pessoal não muda. Quem é co-gestor vê o papel dele no cabeçalho.

A gestora do tipo **Multimercado** também opera [opções e contratos futuros](./opcoes-e-futuros.md#pela-gestora), na partida com essa regra ligada.

## Alavancar pela gestora

Operando a gestora, a boleta oferece **Comprar com margem** e a venda a descoberto como na conta pessoal. O **tipo de risco** diz quanto do patrimônio pode ficar preso nessas operações: 20% na Conservadora, 40% na Ações e 70% na Multimercado. Ex.: uma gestora de Ações com R$ 1.000.000 prende até R$ 400.000 do próprio dinheiro, o que sustenta operações de até R$ 800.000.

Poder alavancar mais tem um custo: parte dos investidores que buscam renda só compra gestora que alavanca pouco. A Conservadora alcança todo o dinheiro deles, a de Ações 75% e a Multimercado metade. Ex.: com R$ 100.000,00 livres, metade para renda e metade para crescimento, a Conservadora alcança os R$ 100.000,00, a de Ações R$ 87.500,00 e a Multimercado R$ 75.000,00. Quem alcança menos vende menos cotas nas emissões.

A boleta mostra quanto do limite está em uso. Quando a gestora não pode abrir, o campo aparece travado com o motivo: o limite já está cheio, os gestores somam menos de 10% das cotas ou há uma fusão em votação. Reduzir e encerrar o que está aberto é sempre possível. Os custos saem do patrimônio da gestora, e a chamada de margem avisa todos que operam a carteira. A aba **Carteira** mostra a qualquer cotista o tipo, o limite e o quanto está em uso.

O gestor principal escolhe o tipo ao fundar e o muda pelo botão **Mudar o tipo**, na aba **Configurações**. Antes de a cota ir ao mercado, a troca vale na hora; depois, vai à assembleia. A conta completa está em [Gestoras, por dentro](../como-funciona/gestoras.md#operações-alavancadas).

## Quebra

A gestora quebra quando o patrimônio dela fecha um pregão em zero ou menos. Ex.: uma alta forte contra uma venda a descoberto pode custar mais do que ela tem, mesmo depois do corte forçado.

Na quebra:

- as ordens da gestora e as da cota são canceladas, as ofertas e os convites encerram, o dinheiro reservado volta a quem reservou, e as votações abertas terminam sem resultado;
- as posições são encerradas ao preço do dia, e a corretora absorve o empréstimo, a margem e a taxa que a carteira não paga;
- a cota sai do mercado a R$ 0,00: o cotista perde o que pôs e nada além, e a perda entra na apuração de IR dele como uma venda a zero;
- o gestor e o co-gestor não ficam com dívida, e a nota de crédito deles continua a mesma;
- o gestor só funda outra gestora depois de 6 meses. Na [aquisição hostil](../referencia/tipos-de-partida.md#aquisição-hostil), ele sai da partida e passa a assistir (em equipes, a equipe dele).

A página da gestora fica só para consulta, como a da incorporada: o que aconteceu, o dia, quem geria, o que você perdeu ou recebeu e o histórico da cota. O caminho até ela é o cartão **Gestoras encerradas**, no fim da aba **Gestoras** de **Negócios da sala**.

## Emitir cotas

Depois da oferta pública, o gestor pode pôr dinheiro novo na gestora de dois jeitos. O botão **Abrir emissão** (cartão **Emissão pública**) oferece cotas novas à sala, e o **Emitir cotas** (cartão **Emissão dirigida**) vende cotas só a um co-gestor.

### Emissão pública

No diálogo, o gestor escolhe a quantidade, até o total de cotas que existem hoje, e vê antes de confirmar quanto entra no caixa, o que acontece com o controle e, com a regra ligada, quanto há de [dinheiro dos investidores](../como-funciona/gestoras.md#o-dinheiro-dos-investidores) livre. O preço é o patrimônio por cota do dia do anúncio e não muda até o fim. Nos 10 primeiros pregões só compra quem já é cotista, até a proporção que tinha; nos 5 seguintes a sobra abre a todos, pelo livro de ofertas. Ao fim dos 15 pregões, o que ninguém comprou deixa de existir. O dinheiro entra no caixa da gestora, menos a comissão de 1% dos [Banqueiros de ofertas](./lobby.md), se a sala tiver algum; o diálogo mostra a comissão antes de confirmar.

Na sobra, o formador de mercado só compra de gestora que rendeu acima do CDI, e compra mais de quem agrada os dois públicos dele: quem busca renda quer rendimento todo mês, e parte dele só compra gestora que alavanca pouco; quem busca crescimento quer taxa baixa e lucro guardado na gestora. O cartão **Público das emissões** (aba **Configurações** para o gestor, aba **Resultado** para os demais) tem uma rosca com a conta do dinheiro dos investidores: o total, menos o que já está em cotas de gestoras e em ações de bancos, menos o de quem não aceita o tipo da gestora, dá o que está livre para ela. Em **Geral**, a rosca mostra o tamanho de cada grupo de investidores e quanto do dinheiro todo o tipo da gestora alcança, com o que fica de fora em listras. Passar o mouse numa fatia mostra o valor dela. Com a regra do dinheiro dos investidores desligada, a rosca não aparece.

Embaixo da rosca, o cartão diz quanto os investidores comprariam de cada R$ 100 que sobrarem numa emissão, a parte de cada público e o que mais atrai ou afasta cada um. Por isso mudar uma taxa ou a parte distribuída muda quanto a próxima emissão vende. Na aba **Configurações** o cartão fica ao lado da régua da parte distribuída: ao movê-la, ele mostra, antes de salvar, quanto eles comprariam com a parte nova. O público de renda olha o que a cota pagou nos últimos 12 meses, então esse lado só muda conforme saem os próximos rendimentos.

O cartão aparece já com a gestora fechada, quando dá para acertar as taxas, a parte distribuída e o tipo de risco sem assembleia. Como ela ainda não tem desempenho, ele mostra a conta para o caso de ela render 5% acima do CDI, com as taxas e a parte distribuída que você já pediu, mesmo as que só valem a partir do mês seguinte. Ex.: com a SELIC em 2%, uma Conservadora que cobra 2% e 20%, o teto da sala, e distribui 95% venderia até R$ 42 de cada R$ 100 que sobrassem. Depois que a cota vai ao mercado, vale o desempenho de verdade. A conta está em [Gestoras, por dentro](../como-funciona/gestoras.md#o-formador-de-mercado-nas-cotas-novas).

Quem não compra não perde valor, mas perde peso: a parte dele no total diminui. Por isso o gestor vê um aviso de controle: com menos de 50% das cotas, os outros cotistas podem juntar mais votos que ele numa assembleia.

### Emissão dirigida

Na emissão dirigida, as cotas novas vão para o próprio gestor principal ou para um co-gestor ativo, e o dinheiro sai do caixa pessoal de quem compra e entra no caixa da gestora. O diálogo mostra o preço e o máximo de cotas antes de confirmar. Se o comprador é o gestor, a compra liquida na hora, desde que o caixa pessoal cubra. Se é um co-gestor, ele recebe uma oferta na aba **Suas ações** e em **Pendências**, válida por 7 dias: ao aceitar, o preço e o teto são os do dia do aceite e o dinheiro sai do caixa pessoal dele naquele momento; ao recusar ou deixar vencer, nada acontece. O gestor pode cancelar a oferta enquanto ela espera, e só existe uma por vez. O preço e o teto estão em [Gestoras, por dentro](../como-funciona/gestoras.md#emissão-dirigida).

## Recomprar cotas

Pelo botão **Recomprar**, o gestor informa a **quantidade** de cotas e o **preço máximo** por cota. A gestora põe uma ordem de compra no livro, paga com o próprio caixa, e as cotas compradas deixam de existir. O diálogo mostra o **custo do ágio** (o quanto a gestora paga acima do valor justo da cota) antes de confirmar. Quem vende para a recompra recebe o preço da ordem, e a gestora não compra cotas do próprio gestor. O gestor pode cancelar o resto da recompra; o que já foi comprado continua cancelado. Emissão e recompra não correm juntas: enquanto uma está aberta, a outra espera. O efeito do deságio e do ágio no valor da cota está em [Gestoras, por dentro](../como-funciona/gestoras.md#recompra).

## Rendimento e taxas

No último pregão do mês, a gestora apura o lucro realizado, e o gestor escolhe a **parte distribuída** dele; o rendimento cai no primeiro pregão do mês seguinte, igual por cota para todos os cotistas. A aba **Resultado** mostra o lucro e o rendimento por cota mês a mês, o retorno da gestora contra o CDI, o preço no mercado contra o patrimônio por cota e o rendimento que está por vir. No mesmo gráfico fica o **preço no ranking**, quanto a cota conta no patrimônio de quem a tem, com o valor de hoje e a faixa de 30% acima e abaixo do patrimônio por cota. A aba **Carteira** traz, para todos os cotistas, a composição, as posições, as operações e as taxas de cada mês fechado; a carteira de hoje é só do gestor principal.

Para mudar as taxas, use **Mudar taxas** (ou **Conferir taxas**, antes de abrir a oferta), que abre o diálogo **Taxas de** e o nome da gestora. Baixar uma taxa vale a partir do mês seguinte, sem votação. Subir uma taxa vai à assembleia: o diálogo avisa **Subir a taxa vai à assembleia**, e o botão vira **Levar à assembleia**. Os cartões da aba **Configurações** mostram quanto a gestora rende por mês em média, a performance que seria cobrada se o semestre fechasse hoje, a data da próxima cobrança e o total recebido em 12 meses. As fórmulas das duas taxas estão em [Gestoras, por dentro](../como-funciona/gestoras.md#taxas).

## Assembleia

A aba **Assembleia** reúne as votações e o cartão **Convocar uma votação**, com as quatro pautas: **Trocar o gestor**, **Fusão**, **Aumento de taxa** e **Troca de tipo de risco**. Cada pauta mostra o motivo quando você não pode convocá-la (por exemplo, "Convocar exige 10% das cotas da gestora"). Cada votação dura 5 pregões, o placar aparece ao vivo, e cada cotista pode mudar o voto até o fim. As cotas que você tem no fechamento do último pregão são o peso do seu voto, e vence quem tem mais cotas a favor que contra. Quem ainda não votou vê a linha **Votação** em **Para decidir agora**, com o botão **Votar**. Os cotistas recebem um aviso quando a votação abre e quando sai o resultado, e a assembleia vira manchete no [Jornal](./jornal.md).

### Troca de gestor pela assembleia

Quem tem 10% das cotas ou mais convoca pelo botão **Convocar**, indicando quem assume: ele mesmo ou um aliado jogador (bots não entram). Se for um aliado, ele tem 5 pregões para aceitar o convite. O gestor não vota, e as cotas dele contam contra; o co-gestor com cotas vota como qualquer cotista. O gestor afastado vira cotista comum, perde a operação e as taxas futuras, e só pode fundar outra gestora depois de 6 meses. Cada gestora tem no máximo uma assembleia de troca a cada 3 meses. Do convite ao resultado a gestora não emite cotas, e a recompra segue liberada: é a defesa do gestor, porque as cotas recompradas saem do total e do placar.

### Aumento de taxa

Só o gestor principal leva a proposta, pelo diálogo de taxas. Ele e os co-gestores não votam; os bots e o formador de mercado votam a favor se a gestora rendeu mais que o CDI nos últimos 126 pregões. A taxa nova vale a partir do mês seguinte à aprovação.

### Troca de tipo de risco

Só o gestor principal leva a proposta, também quando o limite diminui. A votação segue a do aumento de taxa, e o tipo aprovado vale no fechamento do resultado. Uma operação já aberta acima do limite novo continua aberta.

### Fusão

Só o gestor principal das duas gestoras propõe, pelo botão **Propor fusão** (o cartão **Propor fusão** só aparece quando ele gere outra gestora). No diálogo **Propor fusão** ele escolhe **Com qual das suas gestoras** e **Qual gestora incorpora**, e vê a **Relação de troca**, a **Votação** (5 pregões em cada assembleia, e a fusão sai só se as duas aprovam), o que acontece com **Quem votar contra** na incorporada (sai pelo patrimônio por cota) e a gestora que incorpora **depois** da fusão. Só cotista da incorporada pode sair, e, se o caixa e a renda fixa de liquidez diária das duas não pagarem as saídas, a fusão trava e o placar mostra quanto falta. A incorporada deixa o mercado, e a página dela fica para consulta, pelo cartão **Gestoras encerradas**. As contas estão em [Gestoras, por dentro](../como-funciona/gestoras.md#assembleias).

Com operação alavancada aberta ou ordem alavancada pendente em uma delas, a fusão não pode ser proposta, e durante a votação nenhuma das duas abre operação alavancada.

## Co-gestores

O gestor principal pode chamar até 3 co-gestores pelo botão **Convidar co-gestor** (cartão **Convidar co-gestor**, botão **Convidar**). O co-gestor opera a carteira (compra e vende ações e renda fixa em nome da gestora) e divide as taxas com o principal. Taxas, tipo de risco, ofertas, emissões, recompras e a escolha de co-gestores seguem só com o principal. Bots não são convidados.

O principal escolhe quantos por cento das taxas de administração e de performance vão para cada co-gestor, e fica sempre com pelo menos 1%. Ex.: com a administração rendendo R$ 2.000,00 por mês e 20% para um co-gestor, ele recebe R$ 400,00 e o principal fica com R$ 1.600,00. O convite vale 7 dias e já reserva a parte oferecida; o convidado responde pelo aviso da página ou pelas pendências, e ao aceitar o acesso à carteira abre na hora. A parte nova, ou a parte mudada de quem já opera, entra nas taxas do mês seguinte, e o cartão mostra a mudança agendada.

O co-gestor pode sair da gestão e o principal pode remover um co-gestor: o acesso à carteira acaba no mesmo pregão, e a parte volta ao principal na próxima divisão de taxas.

Se uma assembleia troca o gestor, o co-gestor de maior parte (no empate, o mais antigo) assume como principal e herda a parte de quem saiu. Sem co-gestor, a gestora fica congelada. Qualquer troca do gestor principal desliga a estratégia da carteira, e quem assume volta ao manual.

### Gestor que vira presidente

O gestor que vira presidente deixa a gestora em licença, e ela continua sendo dele: ele não pode fundar outra. O co-gestor de maior parte assume enquanto durar o mandato. Sem co-gestor, a carteira segue a estratégia ligada e, sem estratégia, fica congelada, até o presidente ligar uma estratégia ou convidar um co-gestor, que assume na hora ao aceitar. Contribuição, oferta, taxas e convocação de assembleia seguem congeladas durante o mandato, e as taxas não correm.

No fim do mandato sem reeleição, ou no impeachment, a gestora volta ao ex-presidente, desde que o gestor atual ainda seja quem assumiu na posse. O co-gestor que assumiu volta como co-gestor, com a parte que tinha, se houver vaga: com a lista cheia (3 co-gestores) ou sem parte sobrando ao principal, ele não volta. Se uma assembleia trocou o gestor nesse meio-tempo, a gestora fica com quem assumiu, e o ex-presidente pode fundar outra, no mesmo prazo. Na reeleição nada volta. O papel do presidente está em [Governo & Política](./governo.md).

## Automático da carteira

O gestor principal e os co-gestores ativos podem pôr uma estratégia para operar a carteira da gestora, na página [Estratégias](./estrategias.md), com a gestora como conta ativa no topo. A aba **Configurações** traz um resumo e o botão **Abrir em Estratégias**, que troca a conta ativa. A lista é a mesma da conta pessoal, sem as estratégias que a gestora não pode usar. Cada gestora tem a estratégia dela, independente da conta pessoal, e ao ligar na gestora os parâmetros também ficam salvos no seu perfil.

Com o automático ligado, as boletas da gestora travam e a estratégia opera a cada pregão, e o registro da página **Estratégias** mostra as últimas ordens, cada uma com o motivo. Desligado, a carteira volta ao manual. Na presidência, o automático solta só a carteira, e desligá-lo congela a carteira até o fim do mandato.

## Comprar cotas de uma gestora

A página **Ofertas públicas**, no grupo **Mercado** do menu, reúne as vendas de cotas novas de gestora e de ações novas de [banco](./bancos.md) e de [empresa](./empresas.md), a preço fixo e por tempo limitado. Ela aparece quando a partida tem gestoras, bancos ou empresas. Cada oferta leva a cor e o ícone de quem vende, e o filtro **Todas, Gestoras, Bancos, Empresas** mostra um tipo por vez, entre os ligados na partida. A debênture é dívida e fica na renda fixa.

O número ao lado do nome, no menu, soma as ofertas abertas que ainda têm o que comprar e as emissões em que você ainda pode usar a preferência. A página tem três blocos:

- **Sua preferência** lista as emissões em que você já é cotista ou acionista e ainda pode comprar antes dos outros, com a quantidade a que você tem direito, o custo, o prazo e quanto os sócios já compraram. Só aparece quando você tem direito. O botão **Comprar até N cotas** (ou **ações**) abre o diálogo de compra: você escolhe a quantidade, vê o preço fixo, o total e o prazo, e a compra sai direto de quem emite, fora do livro. A sobra da emissão se compra depois, pelo livro.
- **Abertas a qualquer investidor** traz a oferta de abertura e a sobra de uma emissão, com o preço fixo, quanto ainda está à venda e até quando vai. A de gestora mostra também as taxas. Se o seu caixa compra menos do que resta, o cartão avisa quanto ele alcança. A gestora ativa não compra cota de gestora e o [Fundo Soberano](./governo.md) não compra ação de banco nem de empresa: nesses casos, o cartão explica e oferece voltar para a carteira pessoal.
- **Encerradas** mostra as ofertas que já fecharam, com o preço pago na oferta ao lado do preço de hoje e a diferença. Ex.: uma oferta a R$ 100,00 com o papel hoje a R$ 101,80 aparece como "1,8% acima da oferta".

A compra de uma oferta aberta sai pelo detalhe do papel, na renda variável, aonde leva o botão **Comprar na oferta**. O outro botão abre a página da gestora, do banco ou da empresa. Quando uma gestora abre oferta pública, o [Jornal](./jornal.md) mostra a manchete numa janela central, com o botão **Comprar cotas**.

Na página da cota, um quadro responde se a gestora dá lucro, se ganha do CDI, onde o dinheiro está e quanto custa, e o link **Mês a mês na gestora** leva à aba **Resultado**.

## Os bots que compram a sua cota

Os bots que escolhem ações por uma regra também compram cotas. A gestora atrai esses bots pelo que faz: **distribuir rendimento** a leva para a lista de Mais proventos (depois de 12 meses de cota no mercado), e **ter a cota negociada** a leva para as listas e permite posições maiores. Ex.: com R$ 2.000 negociados por dia, um bot abre nela até R$ 10.000. Os critérios estão em [Gestoras, por dentro](../como-funciona/gestoras.md#as-cotas-nas-regras-dos-bots).

## A lista da sala

A aba **Gestoras** de **Negócios da sala**, no grupo **Mercado** do menu, lista as gestoras de todos os jogadores, da de maior patrimônio para a menor, com a etapa (**Fechada**, **Oferta aberta** ou **Negociada**), o patrimônio por cota, o preço no mercado e a sua parte. A linha da gestora que você opera vem destacada, com os co-gestores e o selo "N para decidir" quando há convite, votação ou oferta esperando você; a gestora em licença traz o aviso de que volta no fim do mandato. Se a assembleia tirou de você a gestora que fundou, um aviso no topo conta quando foi. No fim da aba, o cartão **Gestoras encerradas** lista as que [quebraram](#quebra) e as que foram incorporadas, cada uma com o link para a página de consulta.

![A aba Gestoras de Negócios da sala, com a que você gere e a gestora em que você tem cotas](/demo/screens/funds-room.png)

Nas partidas de [aquisição hostil](../referencia/tipos-de-partida.md#aquisição-hostil), a gestora tem regras próprias de carência e de mínimo de cotas no mercado, descritas lá.
