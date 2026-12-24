---
description: Como ligar uma estratégia automática que compra e vende por você, o que muda na sua conta enquanto ela roda e como acompanhar o que ela fez.
---

# Estratégias

Uma **estratégia** é um jogador automático: uma regra que, a cada dia da partida, olha o mercado e manda as ordens de compra e venda no seu lugar. Você escolhe a regra, ajusta os parâmetros e liga. A tela **Estratégias**, no grupo **Ferramentas** do menu, reúne a lista, o ajuste e o registro do que ela fez.

![Ligando a estratégia Momentum: parâmetros, confirmação e o relatório do que ela fez](/demo/gifs/strategies.gif)

Quem prefere programar a própria regra fora do jogo usa o [bot pela API](./bot-pela-api.md). Para saber qual estratégia rende mais antes de ligar uma na partida, o [backtest](./backtest.md) roda várias sobre anos de mercado sem esperar o relógio. Cada estratégia, com os parâmetros, os padrões e os limites, está no [catálogo de estratégias](../referencia/catalogo-de-estrategias.md).

## Manual e automático

Cada conta joga em um de dois modos, escolhidos no cartão **Modo de jogo**, no alto da tela: **Manual** ou **Automático**.

Com o **Manual** você manda as ordens pelas boletas. Com o **Automático** a estratégia ligada compra e vende por você a cada dia, a partir do próximo dia da partida. Enquanto ela está ligada as boletas ficam travadas: um aviso (**O automático está ligado**) aparece no lugar delas, com o botão **Desligar o automático** e o link **Ir para Estratégias**. Para operar à mão, volte ao manual.

O cartão mostra, em cada modo:

- No manual, **Você joga no manual**: escolha uma estratégia na lista e ligue.
- No automático, **\{Estratégia\} opera por você**, com a data em que ligou, e a etiqueta **Só você vê** na conta pessoal: os outros jogadores não sabem que você está no automático.

![O modo automático com o Momentum de 12 meses operando, as ordens e o resultado desde que ligou](/demo/screens/strategies-auto.png)

Com o automático ligado, o cartão traz três números desde o dia em que você ligou:

- **Ordens desde que ligou**: quantas ordens a estratégia mandou.
- **Patrimônio desde que ligou**: quanto o patrimônio subiu ou caiu no período, sem contar os aportes, ao lado do **Ibovespa no mesmo período**. Ex.: de R$ 100.000 para R$ 103.820 aparece como +3,82%. Se o Ibovespa fez +2% no mesmo intervalo, a estratégia ficou 1,82 ponto percentual à frente.
- **Última ordem**: o que foi feito por último, ou **Nenhuma ordem ainda**.

### Ligar, trocar e voltar ao manual

Toda mudança de modo passa por uma confirmação, que mostra o efeito antes de você aceitar:

- **Ligar o automático?** diz que a estratégia passa a operar a partir do próximo dia da partida.
- **Trocar de estratégia?** vale quando já há uma ligada: a nova assume e a anterior deixa de operar.
- **Voltar ao manual?** avisa que a estratégia deixa de operar, e que o que ela já comprou continua na carteira.

![A confirmação Ligar o automático?, com o aviso sobre as ordens abertas](/demo/screens/strategies-confirm.png)

O diálogo lista duas linhas: **Suas ordens abertas** (nenhuma, ou quantas serão canceladas) e **Boletas** (travadas enquanto estiver ligado, ou liberadas para operar à mão). Qualquer mudança de modo cancela as ordens abertas da conta; o botão de confirmar já diz quantas, por exemplo **Voltar ao manual e cancelar 2 ordens**.

Enquanto o automático está ligado, o painel **Minhas ordens** da Renda Variável avisa que a estratégia cuida das ordens, cancelando e refazendo a cada pregão, e leva para a estratégia pelo link **Ver estratégia**. O botão **Desligar o automático** da boleta volta ao manual na hora, sem a confirmação da tela Estratégias, e também cancela as ordens abertas.

### Partida retomada e erro

Ao retomar uma partida salva com o automático ligado, a tela avisa em **Partida retomada com o automático ligado** que a estratégia voltou com os mesmos parâmetros e relê o histórico do mercado para recalcular o que precisa.

Se a estratégia dá erro, o jogo devolve a conta ao manual para não deixar a carteira sem dono. O item **Estratégias** do menu ganha um ponto vermelho e a tela abre com o aviso **Voltou ao manual em \{dia\}: a estratégia deu erro**. Os botões **Mudar parâmetros** e **Ligar de novo** levam direto ao conserto, e o cartão **Detalhes técnicos**, com o botão **Copiar**, traz o texto do erro para relatar. Abrir a tela marca o erro como visto e apaga o ponto vermelho.

## Escolher e ajustar a estratégia

A lista da esquerda separa as estratégias em dois grupos. **Referências** são regras simples, que servem de régua para comparar: comprar e segurar, ficar na renda fixa, manter uma divisão fixa. **Táticas** reagem ao preço, e os parâmetros delas valem ser ajustados. Cada linha mostra se é **Referência** ou **Tática**, uma marca na estratégia ligada e a etiqueta **Ajustada** quando os parâmetros diferem do padrão.

Ao escolher uma estratégia, o painel da direita mostra o estado dela (**Desligada**, ou **desde** a data em que ligou), o bloco **O que ela olha** e o formulário de parâmetros.

### O que ela olha

Cada estratégia mostra o que está usando para decidir, e o que aparece muda com a regra:

- O **Comprar e segurar** e as táticas de sinal (cruzamento de médias, IFR, Bollinger, rompimento) mostram o gráfico do ativo com as compras (▲) e vendas (▼) que a regra teria feito. A lista **Ação do gráfico** troca o ativo. Se o ativo tem menos dias de histórico na partida do que a estratégia precisa, um aviso diz quantos tem e quantos faltam.
- O **Termômetro do mercado** mostra uma tabela com a nota de cada ação e os quatro indicadores que a compõem (IFR, média de 200 dias, Bollinger e MACD). Veja o significado deles em [indicadores técnicos](../referencia/indicadores-tecnicos.md).
- O **Momentum de 12 meses** mostra o ranking das ações pelo **Retorno em 12 meses**.
- O **Rebalanceamento por meta** mostra, para cada item, a fatia **Atual** e a **Meta**, e o quanto a carteira está desbalanceada.

### Parâmetros

O formulário traz os parâmetros da estratégia com o padrão de cada um, e ajustar um deles redesenha o gráfico na hora, com a etiqueta **Prévia · ainda não salva**. A prévia mostra o que a regra faria no histórico da partida até hoje, sem mexer na carteira. Os botões são:

- **Salvar parâmetros**, ativo quando há alguma mudança (sem mudança aparece **Mude algum parâmetro para salvar.**).
- **Restaurar padrão**, que volta ao padrão e, com uma prévia aberta, vira **Descartar**.
- **Ligar esta estratégia**, que abre a confirmação.

![Os parâmetros do Momentum, com a tabela do ranking e o botão Salvar parâmetros](/demo/screens/strategy-parameters.png)

Com a estratégia ligada, o aviso **Vale a partir do próximo dia da partida** lembra que o ajuste salvo só vale daqui para a frente: o que ela já fez não muda. Se um ticker salvo nos parâmetros não existe na partida, a tela avisa qual é.

Toda estratégia de ações escolhe os ativos por uma regra (as mais negociadas, a maior alta em 12 meses e outras) ou por uma lista sua. Em sala com as Gestoras, a regra escolhe também [cotas de gestoras](../referencia/catalogo-de-estrategias.md#cotas-de-gestoras-nas-regras), com a opção **Incluir cotas de gestoras** ligada. A estratégia ainda pode **Alavancar**, tomando crédito para investir mais do que o patrimônio. Essas opções estão descritas no [catálogo](../referencia/catalogo-de-estrategias.md).

## O que a estratégia fez

O cartão **O que a estratégia fez** guarda a partida inteira: cada ordem com o motivo, e os momentos em que a estratégia ligou, desligou ou deu erro. O filtro alterna entre **Tudo**, **Ordens** e **Ligou e desligou**. As colunas são Dia, O que fez, Ativo, Qtd., Preço, Por quê e Situação, e o rodapé conta **Mostrando N de total**. Sem ordens, a tela diz **Nenhuma ordem ainda**.

![A tabela O que a estratégia fez, com o motivo de cada ordem e o filtro por tipo](/demo/screens/strategy-report.png)

A coluna **Por quê** é a que mais ajuda a entender a estratégia: diz, por exemplo, que a média de 50 dias cruzou acima da de 200, ou que a ação saiu da lista da regra e foi vendida.

## Contas de gestora e Fundo Soberano

O automático vale para a conta ativa. Quem gere uma [gestora](./gestoras.md) escolhe, no topo da tela, qual carteira opera: a pessoal (**Automático da sua conta pessoal**) ou a da gestora (**Automático da \{gestora\}**, com o aviso de que a estratégia opera a carteira dela, não a sua). A gestora tem a estratégia dela, independente da conta pessoal, e a tela também abre pelo botão **Abrir em Estratégias**, na aba de configurações da gestora.

Na conta da gestora a lista não traz as estratégias que ela não pode usar, como as **Cotas de gestoras**, e a estratégia não alavanca. Quando o gestor é presidente, voltar ao manual **congela a carteira até o fim do mandato**: o aviso aparece no cartão e na confirmação. O Fundo Soberano, a carteira do governo descrita em [Governo & Política](./governo.md), não tem automático: a tela oferece o botão **Usar minha carteira**.

As **Cotas de gestoras** têm o parâmetro **Público**. Em **Só desempenho e ágio**, o padrão, o valor da cota sai do quanto ela rendeu contra o CDI e do ágio. Em **Renda** ou **Crescimento**, o bot também olha quanto a gestora agrada aquele [público](../como-funciona/gestoras.md#o-formador-de-mercado-nas-cotas-novas) e só compra a que rendeu acima do CDI. O nome sorteado de um bot acompanha o parâmetro: **Dona Cota** busca renda, **Cotista** busca crescimento e **Caçador de Ágio** olha só desempenho e ágio. O nome digitado à mão fica como está.

## Preparar as estratégias no lobby

Antes da partida, a aba **Estratégias** de **Minha preparação**, no [lobby](./lobby.md), mostra a mesma lista e o mesmo formulário para deixar os parâmetros prontos. Eles valem para o automático em toda partida, e a aba mostra quantas estratégias estão **ajustadas**. O ajuste é salvo sozinho. Se um ticker salvo não existe nas ações cadastradas da partida, o campo volta ao padrão e a tela avisa.
