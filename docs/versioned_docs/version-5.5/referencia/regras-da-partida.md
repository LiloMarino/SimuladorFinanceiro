---
description: "Todos os campos da janela Regras da partida: o que cada um faz, os valores possíveis, o padrão, quem edita e quando trava."
---

# Regras da partida

As regras da partida ficam na janela **Regras da partida**, aberta pelo botão **Editar regras** do [lobby](../como-usar/lobby.md). Esta página é a consulta de cada campo: o que ele faz, os valores aceitos, o padrão, quem muda e quando ele trava. Para como cada tipo de partida se decide, veja [Tipos de partida](./tipos-de-partida.md); para a mecânica das profissões, veja [Profissões](../como-funciona/profissoes.md).

A janela tem duas abas, **Regras** e **Expansões**. Na aba Regras, as seções seguem a ordem desta página: Básico, Modo de jogo, Tipo de partida, Quem vence, Assistências, Mercado e Alavancagem.

## Quem edita e quando trava

- O host e os [jogadores promovidos](../como-usar/lobby.md#quem-pode-o-quê) mudam as regras. Os outros abrem a janela com o botão **Ver regras** e leem os mesmos campos, com o aviso "Só o host ou um jogador promovido muda as regras".
- Cada mudança salva sozinha e aparece na hora para todos da sala ("Mudanças salvam sozinhas e aparecem pra todos").
- Com uma partida salva escolhida, as regras dela não mudam. A janela mostra "Regras da partida salva não mudam" e todos os campos ficam travados.
- As **Expansões** travam quando a partida começa: a gestora e o governo guardam histórico desde o primeiro dia, então a janela mostra "A partida já começou: as expansões ficam como estão até o fim", com as expansões ligadas em destaque ou "Nenhuma expansão ligada".
- O lobby lembra as últimas regras usadas: ao fechar e abrir o app, a próxima partida nasce com elas (o nome é gerado de novo). O botão **Restaurar padrões**, no rodapé da janela, esquece as lembradas e volta aos valores de fábrica. O outro botão do rodapé é **Fechar**.

## Presets de partida

Um preset guarda as regras com um nome, para carregar de novo com um clique em vez de remontar tudo. O seletor **Preset** fica no topo da janela. O host e os promovidos escolhem e salvam presets; os outros jogadores veem o nome do preset da sala, com o selo **modificado** quando as regras mudaram depois de carregar.

Três presets vêm prontos com o app. Eles não se renomeiam nem se apagam.

| Preset | Período | Saldo e aporte | Tipo e vitória |
| --- | --- | --- | --- |
| Iniciante | 01/01/2018 a 31/12/2022 (5 anos) | R$ 10.000 e R$ 500 por mês | Clássica, vence o maior patrimônio final |
| Clássico | 01/01/2010 a 31/12/2024 (15 anos) | R$ 100.000 e R$ 1.000 por mês | Clássica, vence a maior nota geral |
| Realista | 01/01/2000 a 31/12/2024 (25 anos) | o padrão | Viver de renda, com impacto de preço ligado (k = 0,02 e T = 20) e as três assistências desligadas (Modo Especialista) |

O que o preset não traz vem do padrão de cada campo.

Para usar um preset:

- Escolher um preset aplica as regras na hora, para todos da sala, sem pedir confirmação.
- **Salvar como preset** dá um nome (até 60 letras, sem repetir) às regras de agora. O diálogo mostra o que entra antes de salvar.
- Depois de carregar, qualquer mudança faz o seletor mostrar **Modificado**, com a lista do que mudou. Num preset seu, **Salvar alterações** grava por cima e **Salvar como novo** cria outro. Nos prontos, só **Salvar como novo**.
- **Renomear ou apagar meus presets…** fica no fim da lista do seletor. Apagar um preset não muda nenhuma partida já criada.

Entram no preset o período (as datas, não a duração), o saldo e o aporte, o modo de jogo, o tipo de partida e as regras dele, quem vence, as assistências, o impacto de preço, os rumores, a alavancagem, as regras de vida real e as expansões. Não entram o nome da partida (gerado a cada uma), quem está em cada equipe e o futuro gerado, que continua na [Central de dados](../como-usar/central-de-dados.md). Com uma partida salva selecionada, o seletor fica desabilitado, mas **Salvar como preset** continua disponível.

## Básico

### Nome

O nome da partida. O lobby gera um a cada partida nova, e o host pode trocar.

### Início

A data em que a simulação começa no histórico de mercado. Os dados vão de 2000 até hoje, e o padrão é 01/01/2000. A janela oferece atalhos de duração ("N anos" e "Tudo") e uma linha do tempo com alças para arrastar as duas datas. O início precisa ser anterior ao fim ("Data de início deve ser antes da data de fim.").

### Fim

A data em que a simulação termina sozinha. O padrão é 01/01/2026. O fim precisa ser posterior ao início. Numa partida de Corrida à meta, a partida pode terminar antes, no dia em que alguém chega à meta.

### Alertas de cobertura dos dados

O lobby confere se os dados guardados cobrem o período escolhido. Os alertas aparecem embaixo das ações do lobby e na janela de regras, ao lado das datas.

O alerta vermelho "Não dá pra começar em" uma data aparece quando o CDI, a Selic ou o IPCA não tem dado na data inicial, como numa data de 1970 ou numa base sem indicadores porque o app nunca conseguiu acessar a internet. O alerta diz quais séries estão sem dado e, quando existe, a primeira data coberta. O botão **Iniciar nova simulação** fica desabilitado e o servidor também recusa a partida. Para resolver, use **Mudar a data** ou **Abrir Central de dados** para atualizar os indicadores.

O alerta amarelo "Depois de" uma data "não há preço" aparece quando a data final passa do fim dos dados de alguma série: o último dia real ou, com [futuro gerado](../como-funciona/futuro-gerado.md), o último dia gerado. Ele cita a data e as séries que passam a repetir o último valor conhecido, a mesma regra usada nos preços das ações. Com o último CDI real em 30/09/2026, sem futuro gerado, e a partida indo até 31/12/2026, o CDI de outubro a dezembro repete o último valor conhecido. O link **Ver séries** abre a Central de dados. Esse alerta é só um aviso: a partida pode começar.

### Saldo inicial

O capital que cada jogador tem no primeiro dia. É o mesmo para todos, precisa ser maior que zero e o padrão é R$ 10.000. Valores mais altos permitem diversificar desde o começo.

### Aporte mensal

O valor que entra no saldo de cada jogador todo mês simulado, igual para todos. Aceita R$ 0 (o padrão) e qualquer valor positivo. Com a expansão [Vida e profissão](#vida-e-profissão) ligada o campo some, porque o salário e a despesa tomam o lugar do aporte.

## Modo de jogo

### Modo de jogo

Como a sala compete. A escolha é do host ou de um promovido e fica gravada na simulação.

Em **Todos contra todos** (o padrão), cada um joga por si. Em **Em equipes**, cada um opera a própria carteira, mas o placar é da equipe e vence a equipe com a melhor média dos membros. A partida precisa de pelo menos duas equipes, e a sala comporta no máximo 10.

Ao ligar o modo, todos começam sem equipe e o botão **Iniciar** fica travado até todos escolherem. O host e os promovidos têm o botão **Distribuir quem falta**, que põe cada um sem equipe na equipe com menos gente. Equipes desiguais valem, com um aviso: a equipe maior não ganha por somar mais, porque o que conta é a média. Voltar para Todos contra todos apaga as equipes. Numa partida salva, quem já jogou não troca de equipe; quem é novo escolhe a sua antes de entrar.

O valor da equipe em cada critério é a média simples dos membros. Quem ainda não tem o valor (a nota antes de 63 pregões, por exemplo) fica fora daquela média, e a equipe mostra "2 de 3". Duas equipes empatadas se decidem pelo maior patrimônio médio, e uma equipe de uma pessoa vale o valor dela. A Política não aceita equipes, porque lá a equipe é o partido. A Aquisição hostil aceita, e então a equipe é a gestora (veja [Aquisição hostil](./tipos-de-partida.md#aquisição-hostil)).

### Nome das equipes

Muda só o rótulo das equipes: pelo nome da cor (Índigo, Carmim, Floresta e assim por diante) ou pelo número (Equipe 1, Equipe 2 e assim por diante). A cor da equipe aparece no escudo e na faixa dela, e a cor de cada jogador continua sendo a dele.

## Tipo de partida

### Tipo de partida

Como a partida se decide: **Clássica** (o padrão), **Corrida à meta** ou **Viver de renda**. **Política** e **Aquisição hostil** aparecem sempre, mas só se escolhem com a expansão correspondente ligada na aba Expansões. Cada tipo está explicado em [Tipos de partida](./tipos-de-partida.md). A escolha fica gravada na simulação.

### Meta de patrimônio

Aparece na Corrida à meta. A meta precisa ser maior que o saldo inicial ("A meta precisa ser maior que o saldo inicial."). Os atalhos são 5×, 10× e 20× o saldo inicial, e o padrão é 10×. O campo lembra que o valor é "em reais do dia, sem descontar a inflação".

### Taxa de retirada

Aparece no Viver de renda e define a meta de independência financeira (12 × despesa mensal ÷ taxa). Aceita de 1% a 10%, e o padrão é 4%. O campo mostra a meta calculada, "Meta de independência financeira".

### Meta mínima com Herdeiro

Com um Herdeiro na sala, jogador ou bot, a meta do Viver de renda e a da Corrida à meta com profissões precisam passar do capital com que ele começa; abaixo disso ele venceria no primeiro dia. Se o Herdeiro começa com R$ 1.580.000 e a despesa de R$ 5.000 com taxa de retirada de 5% dá uma meta de R$ 1.200.000, o lobby avisa "Meta mínima de R$ 1.580.000 por causa do Herdeiro", sugere subir a despesa para R$ 6.600 ou baixar a taxa de retirada para 3,7%, e o botão de iniciar fica travado até a meta passar. Na Corrida à meta o aviso fica no campo da meta, que se sobe direto. Sem Herdeiro, a meta só precisa passar do saldo inicial. O servidor confere a mesma regra ao iniciar a partida, e ela vale para a sala toda: se o Herdeiro entra depois, a meta é conferida de novo. Como a herança é calculada está em [Profissões](../como-funciona/profissoes.md#herdeiro).

### Carência

Aparece na Aquisição hostil. É o número de meses que a partida espera antes de aceitar uma assembleia de troca de gestor. Aceita de 1 a 120, e o padrão é 12.

### Mínimo de cotas no mercado

Aparece na Aquisição hostil. É a fatia das cotas de cada fundo que o gestor não pode passar: o resto precisa estar à venda. Aceita de 10% a 90%, e o padrão é 50%. Com 50%, o gestor de um fundo de 1.000 cotas fica com até 500; se tinha 800, as 300 a mais vão à venda.

## Quem vence

### Critério de vitória

Aparece só na Clássica. As quatro opções (Nota geral, Rentabilidade, Patrimônio final e Índice de Sharpe) estão em [Critério de vitória](./tipos-de-partida.md#critério-de-vitória). O padrão é Nota geral. O critério fica gravado na simulação. Em equipes, o título da seção diz "Quem vence (em equipes: a média dos membros)".

## Assistências (Modo Especialista)

Ajudas da interface que já dão a resposta. Ligar o **Modo Especialista** esconde todas e obriga o jogador a fazer as próprias contas. Só o host e os promovidos mudam, o valor vale para todos da sala, e a pausa e a visão dos outros jogadores seguem como no modo normal. Os campos ficam em **Editar regras**, na seção Assistências.

O interruptor **Modo Especialista** esconde todas as ajudas de uma vez. Em **Ajustar uma a uma**, cada ajuda tem o próprio interruptor; com só parte delas escondida, o modo aparece como **Personalizado**. Por padrão nenhuma ajuda está escondida.

| Ajuda | O que some |
| --- | --- |
| Esconder taxa equivalente | A coluna e o card **Equivale hoje** (a taxa por ano de cada título, combinada com o CDI e o IPCA do dia). A lista de [Renda fixa](../como-usar/renda-fixa.md) passa a ser ordenada por vencimento. |
| Esconder projeção no vencimento | O bloco **Quanto R$ X viram no vencimento** e o **Resgate líquido** da boleta de investimento. Ficam a rentabilidade, o vencimento, o imposto de renda e a tabela de IR por prazo. |
| Esconder dicas de análise técnica | Os [padrões de vela](./indicadores-tecnicos.md#padrões-de-vela) e as legendas dos indicadores. Ficam o gráfico, os indicadores e o Resumo técnico. O [Desafio da vela](../como-usar/lobby.md#desafio-da-vela) do lobby não é ajuda de partida e continua disponível. |

Durante a partida, o menu lateral mostra o selo **Especialista** sob o nome da partida. Os números escondidos não saem do servidor, então abrir as ferramentas do navegador não os revela. As ajudas ficam gravadas na simulação, que é retomada com a mesma configuração.

## Mercado

### Impacto de preço das ordens

Liga o deslocamento de preço causado pelas ordens dos jogadores. Desligado (o padrão), os preços seguem exatamente o histórico. Ligado, uma compra empurra o preço do ativo para cima nos pregões seguintes e uma venda empurra para baixo; o desvio volta sozinho ao preço histórico se ninguém operar de novo naquele ativo. O efeito vale para todos: a ordem de um move o preço que os outros veem. O modo fica gravado na simulação.

| Modo | Intensidade (k) | Volta ao histórico (T) |
| --- | --- | --- |
| Desligado (padrão) | sem efeito | sem efeito |
| Realista | 0,02 | 20 pregões |
| Forte | 0,05 | 40 pregões |
| Personalizado | você escolhe (0 ou mais) | você escolhe (1 pregão ou mais) |

No modo Personalizado aparecem dois campos. **Intensidade (k)** é quanto uma ordem move o preço: com 0,02, comprar 10% do volume médio diário do ativo sobe o preço cerca de 0,63%. **Volta ao histórico (T, em pregões)** é em quantos pregões o desvio some: com 20, o desvio some em cerca de um mês. O cálculo está detalhado em [Impacto de preço](../como-funciona/preco-e-ofertas.md#impacto-de-preço).

### Rumores

Desligado por padrão. Ligado, o [Jornal](../como-usar/jornal.md#rumores) avisa de 3 a 10 pregões antes de um movimento forte de uma ação ou de uma decisão do Copom fora do esperado. O rumor não é uma promessa: pode se cumprir, ser alarme falso ou virar para o outro lado. A opção vale para a sala inteira, fica gravada na partida e independe das assistências e do Modo Especialista.

## Alavancagem

As três taxas da [venda a descoberto e da compra com margem](./tipos-de-ordem.md#venda-a-descoberto-e-compra-com-margem) e a chave das opções e dos futuros. Ficam em **Editar regras**, na seção Alavancagem, valem para todos da sala, entram no preset e ficam gravadas na simulação.

### Aluguel da venda a descoberto

O que quem vende a descoberto paga sobre o valor vendido, por pregão. O padrão é 3% ao ano, e aceita de 0 a 100%. Com 3%, R$ 10.000 vendidos custam cerca de R$ 25 em 21 pregões.

### Ganho de quem empresta

O que recebe quem empresta as ações de uma posição. O padrão é 1% ao ano, e aceita de 0 a 100%, sem passar do aluguel pago ("O aluguel recebido por quem empresta não pode passar do aluguel pago por quem vende a descoberto."). Com 1%, R$ 10.000 emprestados rendem cerca de R$ 8 em 21 pregões.

### Acréscimo da compra com margem

Somado à Selic do dia no juro do empréstimo da compra com margem. O padrão é 4 pontos ao ano, e aceita de 0 a 20. Com a Selic a 10%, o empréstimo custa 14% ao ano.

### Opções e futuros

Desligado por padrão. Ligado, a partida ganha as [opções e os contratos futuros](../como-usar/opcoes-e-futuros.md). Desligado, a aba, o item do menu e a aba da Carteira não aparecem.

## Expansões

A aba **Expansões** liga as quatro expansões do jogo. Todas começam desligadas e travam quando a partida começa.

### Governo & Política

O interruptor **Ligar Governo & Política** adiciona o governo, as eleições, os partidos e a economia que responde às medidas. A expansão exige uma partida de pelo menos 5 anos: a campanha abre 1 ano antes da eleição e o mandato dura 4. Com menos, a janela alerta "A partida tem N anos; o Governo & Política pede 5". Ao ligar, a janela sugere a primeira eleição. Os efeitos estão em [Governo](../como-usar/governo.md).

#### Primeira eleição

A data da primeira eleição, que precisa cair dentro da partida (depois do início e até o fim). Ao ligar a expansão, o campo sugere 7 de outubro do ano seguinte ao início (ou o último dia da partida, se ela acabar antes). Se você muda as datas da partida e a eleição sai da janela, ela vai para o primeiro domingo de outubro do primeiro ano eleitoral real (2002, 2006, 2010 e assim por diante) que caia dentro da partida. A candidatura abre 1 ano antes da eleição.

#### Mandato

Fixo em 4 anos. O campo só informa.

#### Dificuldade do computador

Escala a verba do fundo público dos três partidos do computador (UPR, MNV e ACI). **Fácil** vale ×0,5, **Médio** (o padrão) ×1 e **Difícil** ×1,5. Quanto maior a verba, mais forte a campanha deles.

#### Margem de erro na pesquisa

Interruptor ligado por padrão. Com ele ligado, as pesquisas eleitorais mostram uma margem de erro, que chega a ±11 pontos no grupo dos investidores e a ±12 nos menores estados. A margem vale para cerca de 95 em cada 100 números: com margem de 3 pontos, 40% na pesquisa costuma ser de 37% a 43% na intenção de voto real. Dois candidatos com PRL 30% ±3 e FDS 32% ±3 estão em empate técnico: a diferença cabe dentro do erro. Desligado, a pesquisa mostra o número exato.

#### Conta inicial do governo

Define como o orçamento começa. **Jogável** (o padrão) parte de receita igual ao gasto, e o déficit só aparece quando alguém mexe nos impostos. **Realista** parte do déficit que o Brasil tinha no ano de início, com dados anuais do Banco Central; o [futuro gerado](../como-funciona/futuro-gerado.md) usa o último ano com dado.

#### Quem decide a Selic

**Banco Central autônomo** (o padrão) deixa a Selic seguir a história mais a reação do Banco Central à inflação que o governo soma. **Nas mãos do governo** passa a decisão ao presidente, nas oito reuniões do Copom por ano. As duas regras completas estão em [A Selic no Copom](../como-usar/governo.md#a-selic-no-copom). Nas mãos do governo exige a expansão ligada.

#### Intensidade do governo

Multiplica o efeito das medidas do governo na economia: **Suave** (×0,5), **Real** (×1, o padrão) ou **Exagerada** (×2). O fator vale para o gasto, os impostos e as estatais; a resposta da economia e o orçamento em reais não são multiplicados. Fora do Real, a partida não destrava conquistas, e o placar conta normalmente. A explicação completa está em [A intensidade do governo](../como-funciona/governo-medidas-e-economia.md#a-intensidade-do-governo). Uma intensidade diferente de Real exige a expansão ligada.

### Gestoras

O interruptor **Ligar Gestoras** adiciona os fundos geridos por jogadores. Os efeitos estão em [Gestoras](../como-usar/gestoras.md).

#### Taxa de administração máx.

O teto da taxa de administração que um gestor pode cobrar. O padrão é 2% ao ano, e aceita de 0 a 100%. Com 2% sobre R$ 1 milhão, a taxa cobra cerca de R$ 1.667 por mês.

#### Taxa de performance máx.

O teto da taxa que o gestor cobra sobre o que o fundo rendeu além do CDI. O padrão é 20% do que passar do CDI. Se o fundo rendeu 15% com o CDI em 10%, são 5 pontos acima, e a taxa de 20% cobra 1 ponto.

#### Dinheiro dos investidores

Limita o que o [formador de mercado](../como-funciona/gestoras.md#o-dinheiro-dos-investidores) compra de cotas novas ao dinheiro de quem investe de fora da sala, comum a todas as gestoras e às [ações de bancos](../como-usar/bancos.md#ações-na-bolsa), e dividido em grupos conforme o tipo de risco que cada um aceita. O dinheiro volta quando o investidor vende a cota. Ligado por padrão. Desligado, ele compra cotas sem limite e as telas das gestoras não mostram esse dinheiro; as ações de bancos continuam limitadas a ele. Partidas salvas criadas em versões sem essa regra continuam com ela desligada.

A Carência e o Mínimo de cotas no mercado, que também são regras de Gestoras, aparecem na seção de Tipo de partida quando o tipo é Aquisição hostil.

### Vida e profissão

O interruptor **Ligar Vida e profissão** faz o salário entrar e a despesa sair todo mês, no lugar do aporte, e traz os imprevistos e as profissões. Vale em qualquer tipo de partida, e o [Viver de renda](./tipos-de-partida.md#viver-de-renda) exige a expansão: desligá-la devolve a partida à Clássica. O sorteio de imprevistos e as correções pelo IPCA seguem as mesmas regras para todos da sala.

Sem dinheiro para a despesa, o jogo vende a renda fixa de liquidez diária e o que falta vai para o cheque especial. Ninguém é eliminado. A página [Vida financeira](../como-usar/meta.md#vida-financeira) mostra o mês, a reserva de emergência e o histórico.

#### Salário mensal

O que entra no primeiro pregão de cada mês. O padrão é R$ 8.000, e precisa ser maior que zero. Com o modo de salário **Uma profissão por jogador**, o salário é a base que cada profissão multiplica (o Servidor, por exemplo, recebe 0,95× dele, ou R$ 7.600 sobre R$ 8.000).

#### Despesa mensal

O que sai no primeiro pregão de cada mês. O padrão é R$ 5.000, e precisa ser maior que zero. A sobra entre o salário e a despesa é o que dá para investir. A despesa maior que o salário é permitida, e a janela só mostra um aviso.

#### Modo de salário

Define quem ganha o quê. **Uma profissão por jogador** (o padrão) deixa cada um escolher a sua: ela muda o que entra por mês e o que o governo e a economia fazem com a renda. **Salário igual** faz todos ganharem o salário acima, como CLT. A despesa continua a do host, e a meta, quando o tipo tem uma, é a mesma para todos. Só com uma profissão por jogador existe o [13º salário](../como-funciona/profissoes.md#13º-salário). A mecânica de cada profissão está em [Profissões](../como-funciona/profissoes.md), e a escolha da sua, em [Minha preparação](../como-usar/lobby.md#minha-preparação).

Ao adicionar um bot, o host ou um promovido escolhe a profissão dele ou deixa em **Sortear**. Num lote de bots, a profissão escolhida vale para todos, e **Sortear para cada bot** dá uma a cada um.

#### Imprevistos

A frequência dos imprevistos da vida real, em quantos caem por ano. Os imprevistos são sorteados iguais para todos os jogadores, nos mesmos dias.

| Frequência | Quantos por ano |
| --- | --- |
| Nenhum | 0 |
| Raros | 1 |
| Normais (padrão) | 3 |
| Frequentes | 6 |

O catálogo tem 21 tipos, em três famílias.

**Despesas (12 tipos).** Conserto do carro, despesa de saúde, conserto da casa, eletrodoméstico queimado, celular quebrado, multa de trânsito, veterinário, dentista de urgência, golpe no cartão, viagem de emergência, rateio extra do condomínio e ajuda a um parente. Tiram do caixa de 0,25× a 2× a despesa mensal. Com despesa de R$ 5.000, a multa tira R$ 1.250 e a saúde, R$ 10.000.

**Renda e emprego (2 tipos).** A demissão, em que o salário do mês seguinte não entra, e o revés da profissão, que tira 1× a despesa mensal com o nome da profissão (máquina quebrada para o Empreendedor, reforma entre inquilinos para o Locador, curso pago do bolso para o CLT). A chance da demissão segue o desemprego da partida: com o desemprego no neutro (9%), é a de sempre; com 18%, é o dobro; com 4,5%, a metade. Com imprevistos normais e desemprego de 18%, a demissão chega o dobro de vezes do que com 9%.

**Eventos bons (7 tipos).** Restituição do imposto de renda, bônus do trabalho, prêmio de sorteio, herança pequena, venda de um bem usado, presente de família e a boa fase da profissão. Põem dinheiro no caixa de 0,5× a 3× a despesa mensal. O bônus e a boa fase têm o texto da profissão (PLR para o CLT, gratificação para o Servidor, cliente que pagou adiantado para o Empreendedor, cota antiga do PIS/Pasep para o Aposentado, bico extra para o Auxílio, reajuste do aluguel para o Locador, bônus por metas de gestão para o Administrador). Com tudo em Normal, 1 em cada 4 imprevistos é bom.

O sorteio é um só para a partida: o mesmo dia traz o mesmo tipo para todos, e cada jogador lê o texto da própria profissão. Cada imprevisto aparece num aviso na tela, e o bom aparece em verde. O que a demissão faz em cada profissão está em [Profissões](../como-funciona/profissoes.md#demissão-e-imprevistos-da-profissão).

#### Tipos de imprevisto

O editor **Tipos de imprevisto** ajusta o catálogo por família.

- A frequência da família é Desligado, Raro, Normal ou Frequente. Raro sorteia metade das vezes do Normal (×0,5), e Frequente, o dobro (×2). Com os eventos bons em Frequente, eles caem o dobro de vezes, e as despesas seguem como estavam.
- O valor de cada tipo é em despesas mensais, de 0 a 24. Com despesa de R$ 5.000 e o conserto em 2, cada conserto tira R$ 10.000 do caixa de cada jogador.
- Cada tipo liga e desliga. Tipo desligado não é sorteado, e a frequência por ano continua a mesma: os imprevistos que sobram ficam mais frequentes.
- O lobby não cria tipos novos. Uma partida salva com tipo próprio continua abrindo e jogando, e o tipo aparece na família do efeito dele.

A lista e as frequências valem para a partida salva e entram no preset.

#### Corrigir salário e despesa pelo IPCA

O IPCA é o índice oficial de inflação: mede a alta média dos preços para o consumidor. Ligada, uma vez por ano, no aniversário da partida, o salário e a despesa sobem pela inflação dos 12 meses anteriores, e a meta do Viver de renda sobe junto. O salário ainda ganha metade do crescimento do PIB (a soma de tudo que o país produz) nos 12 meses, quando ele é positivo; na recessão, só a inflação. Com inflação de 5% e PIB de 3%, o salário de R$ 8.000 vira R$ 8.520 (alta de 6,5%) e a despesa de R$ 5.000 vira R$ 5.250. Desligada, tudo fica nos reais do início.

Sem a correção, o Autônomo some da escolha e do sorteio dos bots, e quem estava com ele volta a ser CLT.

A meta da Corrida à meta não acompanha a inflação: ela é um valor em reais do dia em que a partida começa.

### Banco

O interruptor **Ligar Banco** deixa cada jogador [fundar um banco](../como-usar/bancos.md), captar com CDB, LCI e LCA, emprestar ao público e abrir o capital na bolsa. Desligado por padrão. O capital mínimo sai do caixa inicial da sala (metade dele) e o tamanho do público, do que a sala aporta. Com a expansão desligada, a partida não tem bancos.

Com o banco ligado, há um campo:

- **Bots fundam bancos**, de 0 (padrão) a 3: quantos bots da sala abrem um banco no segundo mês. Com menos bots que o número, fundam os que houver, e o lobby avisa. Ex.: com o campo em 3 e 1 bot na sala, nasce 1 banco. Partida salva sem o campo abre com 0. O que esses bancos fazem está em [Bancos de bot](../como-usar/bancos.md#bancos-de-bot).
