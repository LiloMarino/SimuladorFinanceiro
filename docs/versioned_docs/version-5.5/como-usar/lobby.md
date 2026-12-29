# Lobby

:::tip[Procurando outra coisa?]
O que cada campo das regras faz está em [Regras da partida](../referencia/regras-da-partida.md). Os modos de jogo e o que decide a vitória estão em [Tipos de partida](../referencia/tipos-de-partida.md). A renda e as regras de cada profissão estão em [Profissões](../como-funciona/profissoes.md).
:::

O lobby é a sala de espera da partida. Nele você vê quem entrou, convida os amigos, escolhe as regras, prepara a sua profissão e o seu partido e inicia a simulação. Também é a porta para o que não depende de uma partida em andamento: partidas salvas, comparação de resultados, importação de dados e o desafio da vela.

![O lobby, com as regras da partida e o convite para a sala](/demo/screens/lobby.png)

## Configurar o host

Antes de qualquer simulação, sozinho ou com amigos, o jogo precisa saber quem é o host. O host é o administrador da sala: ele inicia a simulação, edita as regras, adiciona bots, remove jogadores, escolhe a partida salva e pode [promover](#quem-pode-o-quê) outras pessoas para ajudar. Sem um host reconhecido, a simulação não inicia, mesmo jogando sozinho.

:::warning[Atenção]
O host não é definido automaticamente e não é necessariamente quem roda o servidor. É um papel que você declara no `config.toml`.
:::

No `config.toml`, informe o nickname do host:

```toml
[host]
nickname = "host"
```

O jogador que entra no lobby com exatamente esse nickname vira o host. O título da tela, "Sala de \{host\}", mostra quem é o host.

O apelido do host só entra pelo próprio computador que roda o jogo, pelo endereço `http://localhost:8000` (ou a porta de `[server] port`). Pelo IP da rede, da VPN ou por um link, o jogo recusa esse apelido e diz por quê, inclusive quando quem tenta está no computador do host.

## Quem pode o quê

No menu **⋯** de cada pessoa, o host escolhe **Promover**. O jogador promovido ajuda a tocar a sala: a tela dele destrava na hora e um aviso conta o que mudou, a lista mostra a etiqueta **Promovido** e o **Rebaixar**, no mesmo menu, desfaz. A promoção é da conta, vale mesmo que a pessoa saia e volte, e dura até o servidor fechar. Bots não são promovidos.

| O que | Host | Promovido | Jogador |
|---|---|---|---|
| Editar as regras e os presets | Sim | Sim | Só lê as regras |
| Adicionar, configurar e remover bots; distribuir equipes | Sim | Sim | Não |
| Remover uma pessoa da sala | Sim | Só quem não é promovido | Não |
| Escolher partida salva, iniciar, continuar e encerrar | Sim | Sim | Não |
| Importar e mudar dados na Central de dados | Sim | Sim | Só consulta |
| Mudar a velocidade e pausar a partida | Se joga a partida | Se joga a partida | Se joga a partida |
| Apagar uma partida salva | Sim | Não | Não |
| Abrir o link pela internet | Sim | Não | Não |
| Backtest e simulação de futuros | Sim | Não | Não |
| Modo debug e pastas do app | Sim | Não | Não |
| Promover e rebaixar | Sim | Não | Não |

Ninguém remove nem rebaixa o host.

## O que tem na tela

No cabeçalho ficam três botões: **Minha preparação**, **Conquistas** e **Como jogar**. Abaixo deles, a faixa **Convide** mostra os endereços da sala para você mandar aos amigos (ver [Link compartilhável](#link-compartilhável)).

O restante se divide em três áreas: **Jogadores**, com quem está na sala; **Nova partida**, com as regras e o botão de iniciar; e **Fora da partida**, com os atalhos que não dependem de uma simulação rodando.

### Jogadores

O cartão **Jogadores** lista quem está na sala, até 12 pessoas. Ao lado de cada nome aparece uma etiqueta: **Host** para o administrador, **Promovido** para quem ele promoveu, **Novo** para quem não jogou a partida salva que está escolhida e **(você)** para o seu próprio nome.

Em partida nova, o host e os promovidos têm o botão **Adicionar bot**, e cada bot tem os botões **Configurar** e **Remover da sala**. No menu **⋯** de cada jogador humano ficam **Remover da sala**, que pede confirmação antes, e, para o host, **Promover** ou **Rebaixar**.

![Adicionando quatro bots de uma vez, que aparecem no cartão Jogadores](/demo/gifs/bots.gif)

#### Adicionar bots

O botão **Adicionar bot** abre um diálogo com duas abas:

- **Em lote** cria vários bots de uma vez. Você informa a **Quantidade** e escolhe a **Estratégia** e a **Profissão**; a cor e a equipe são automáticas. Deixando **Sortear para cada bot**, cada um recebe uma combinação diferente. O botão final diz quantos serão criados, como **Adicionar 3 bots**.
- **Individual** cria um bot só, com nome, estratégia, profissão, cor e saldo inicial escolhidos por você.

As estratégias disponíveis estão no [catálogo de estratégias](../referencia/catalogo-de-estrategias.md). A profissão do bot só aparece quando a sala usa profissões; como elas funcionam está em [Profissões](../como-funciona/profissoes.md).

Com o [Banco](./bancos.md) ligado, os bots que aplicam em renda fixa também compram título dos bancos da sala, e a regra **Bots fundam bancos** põe até 3 deles para [abrir o próprio banco](./bancos.md#bancos-de-bot).

### Nova partida

O cartão **Nova partida** é onde o host ou um promovido decide como a simulação será. As regras mudadas aparecem para todos na sala.

![A aba Regras das regras da partida, com nome, período, saldo inicial e aporte](/demo/screens/match-rules.png)

- **Editar regras** (para o host e os promovidos numa partida nova) ou **Ver regras** (para os demais e para partidas salvas) abre a janela com todos os campos. Cada um está explicado em [Regras da partida](../referencia/regras-da-partida.md), que também traz os três presets prontos (Iniciante, Clássico e Realista) para começar sem preencher nada. Entre elas está **Opções e futuros**, desligada por padrão, que libera [opções e contratos futuros](./opcoes-e-futuros.md) na partida.
- A aba **Expansões** da mesma janela liga Governo & Política, Gestoras, Vida e profissão e [Banco](./bancos.md). Cada uma está em [Regras da partida](../referencia/regras-da-partida.md#expansões).
- **Iniciar nova simulação** começa a partida com as regras da tela.
- **Escolher partida salva** troca a partida nova por uma que você já jogou (ver [Simulações salvas](#simulações-salvas)). Com uma partida escolhida, o botão de iniciar vira **Continuar \{nome\}**, e ao lado fica **Trocar partida**.

![A escolha do tipo de partida, com quem vence em cada um e os tipos de expansão bloqueados](/demo/screens/match-types.png)

Nas partidas em equipes, todo jogador precisa estar numa equipe para a partida iniciar. Cada um escolhe a sua no próprio cartão, e o host e os promovidos têm o botão **Distribuir quem falta**, que põe cada um que ainda não escolheu na equipe com menos gente, bots incluídos.

Quando o host roda um backtest, uma faixa avisa "\{host\} está rodando um backtest", com o andamento em %. Ninguém inicia partida até ele terminar, mas dá para entrar e sair da sala, e o resultado aparece em **Simulações salvas**.

### Fora da partida

O cartão **Fora da partida** reúne os atalhos que não precisam de simulação rodando:

- **Simulações salvas**, para rever o resultado de partidas anteriores.
- **Comparar simulações**, para colocar partidas lado a lado.
- **Central de dados**, para importar ações e atualizar indicadores. A etiqueta mostra quantas estão desatualizadas.
- **Testar estratégias**, o backtest, só para o host e bloqueado enquanto há uma partida em andamento. Ver [Backtest](./backtest.md).
- **Tutoriais**, que jogam uma partida gravada, um objetivo de cada vez.
- **Padrões de vela**, o catálogo com o desenho de cada padrão e o que ele sugere. Ver [Padrões de vela](../referencia/indicadores-tecnicos.md#padrões-de-vela).
- **Correlação entre ativos**, para ver quais ações andam juntas.
- **Novidades**, o que mudou em cada versão. A etiqueta mostra a versão instalada.

Depois de uma atualização, uma faixa no topo do lobby conta **O que há de novo** na versão instalada, com o começo do resumo. **Ver novidades** abre a janela com o resumo, o aviso sobre o que continua valendo, as mudanças em grupos que abrem e as versões anteriores. Abrir a janela ou fechar a faixa dispensa o aviso naquele navegador, e o cartão **Novidades** continua à mão. A faixa e o cartão aparecem para todos na sala.

![O lobby de um convidado, com Ver regras, o aviso de que espera o host iniciar e Testar estratégias bloqueado](/demo/screens/lobby-guest.png)

## Minha preparação

O botão **Minha preparação**, no topo do lobby, abre o que você deixa pronto antes de a partida começar: a sua profissão, o seu partido, as suas estratégias e os seus negócios. Tudo é salvo sozinho, um instante depois de você mexer. O rodapé diz **Salvando…** e depois **Salvo automaticamente**; se algo falhar, aparece **Tentar de novo**. Não existe botão Salvar.

A janela tem quatro abas: **Profissão**, **Partido**, **Estratégias** e **Meus negócios**.

### Profissão

Com as profissões ligadas nas regras, a aba mostra a grade com as que valem para a sala. Cada cartão traz a renda em reais por mês, o que a profissão ganha e perde em relação às outras e as etiquetas **Afetado por**, que mostram como o mercado e o governo mexem naquela renda. Clicar numa profissão escolhe e salva na hora.

![A aba Profissão, com os cartões das profissões, a renda de cada uma e o Servidor escolhido](/demo/screens/preparation-profession.png)

Com as profissões desligadas nas regras, a aba fica desabilitada com a etiqueta **desligada nas regras**. Com uma partida salva escolhida, quem já jogou volta com a profissão que tinha, e a escolha fica travada. Quanto cada profissão rende e as regras próprias de cada uma estão em [Profissões](../como-funciona/profissoes.md).

### Partido

Com a expansão Governo & Política ligada numa partida nova, a aba **Partido** diz o que você faz no começo da partida, sem precisar de relógio andando. A mecânica das eleições está em [Governo](./governo.md). Aqui você escolhe entre três caminhos:

- **Fundar o meu partido** usa o cartão **Meu partido**, que fica salvo no seu perfil e é reaproveitado em toda partida nova: nome, sigla, cor e as 3 bandeiras. Nele você também escolhe o candidato (você ou alguém que entrou no seu partido) e o vice. O convite do vice sai pelo botão **Convidar**, e o cartão mostra se está aguardando, aceito ou recusado; **Retirar convite** cancela.
- **Entrar num partido** lista os partidos que outros jogadores já prepararam. Você se filia ao escolhido no primeiro dia da partida.
- **Sem partido** deixa tudo como está: as decisões ficam para dentro da partida.

![A aba Partido, com o formulário de fundação do Partido da Poupança](/demo/screens/preparation-party.png)

Quem foi convidado para vice vê "X te convidou para vice", com **Aceitar** e **Recusar**. É possível receber convites de várias chapas, e aceitar um recusa os outros. O vice vale só para aquela partida e não fica no perfil.

O fundador também pode propor uma [federação](./eleicao-e-mapa.md#federações) a outro fundador da sala, escolhendo o partido, o candidato da chapa e o nome da federação. O outro fundador vê "X propõe federação", com **Aceitar** e **Recusar**. Cada fundador envia uma proposta por vez, mas pode receber várias, e aceitar uma recusa as outras. Os dois podem desfazer o combinado até a partida começar.

Os partidos e as filiações valem no primeiro dia da partida, com contribuição zero (dá para ajustar depois). A chapa e o vice entram quando a campanha abre. Quem não estiver na sala quando a partida começa fica sem a preparação aplicada, e bots não têm preparação.

Se dois partidos preparados repetem sigla, nome ou cor, ou usam a sigla ou o nome de um partido do computador, a janela avisa na hora e o botão de iniciar fica bloqueado até alguém trocar. Com uma partida salva escolhida, ou com a expansão desligada, a aba fica travada e mostra o motivo.

### Estratégias

A aba **Estratégias** guarda os parâmetros de cada estratégia que o piloto automático usa em toda partida sua. Eles ficam no seu perfil e valem na partida seguinte. As estratégias estão em [Estratégias](./estrategias.md).

### Meus negócios

A aba **Meus negócios** deixa a sua [gestora](./gestoras.md), o seu [banco](./bancos.md) e a sua [empresa](./empresas.md) prontos. Os três cards no alto mostram o nome salvo de cada um, ou "Nada salvo ainda"; clicar num card abre o formulário dele embaixo. O que você preenche fica salvo no seu perfil e volta nas próximas salas.

- **Gestora**: nome, sigla da cota, o **capital**, as duas taxas e o [tipo de risco](./gestoras.md#alavancar-pela-gestora). O capital é a parte do caixa inicial da sala que você leva para ela, de 0% a 100%, e vira cotas suas a R$ 100,00 cada: 30% de um caixa de R$ 100 mil são R$ 30 mil, ou 300 cotas. Com 0%, ela nasce vazia e você leva dinheiro depois. A **taxa de administração** é uma parte do patrimônio da gestora que vai para você todo mês, ganhe ou perca: com R$ 100 mil na gestora e 1,5% ao ano, R$ 125,00 por mês. A **taxa de performance** é a sua parte do que a cota render acima do CDI, a taxa que os bancos pagam entre si: se a cota foi de R$ 100 a R$ 110 e o CDI levaria a R$ 104, com 20% você fica com R$ 1,20 por cota. Quem nunca escolheu as taxas entra com 1% e 10%.
- **Banco** e **empresa**: nome, sigla da ação e o **capital**, escrito como parte do caixa inicial da sala, de 50% a 100%. A tela mostra quanto isso dá em reais na sala em que você está. A empresa pede também o setor.

A chave **Fundar no 1º dia** diz quais negócios nascem com a partida, e dá para ligar os três. Ela vale só para a sala em que você está. O capital de cada um sai do seu caixa. A barra **Seu caixa no 1º dia** mostra quanto sobra para você. Quando os capitais somados passam do caixa, a chave seguinte não liga e a tela mostra a conta.

A sala ajusta o que você salvou, sem mexer no perfil: a taxa acima do teto entra no teto, o capital abaixo do mínimo entra no mínimo, e a tela mostra o valor que vale. Com a expansão do tipo desligada, o card avisa e o negócio fica guardado para outra sala. Na [aquisição hostil](../referencia/tipos-de-partida.md#aquisição-hostil), só a gestora é fundada, com a sua carteira inteira dentro dela.

Sigla repetida entre os negócios da sala, seus ou de outro jogador, ou com as letras de uma ação da partida, aparece na tela e segura o botão de iniciar até alguém trocar. Se no 1º dia um negócio não puder ser fundado por outro motivo, a partida começa sem ele e você recebe um aviso com o motivo. Com uma partida salva escolhida, a aba fica travada.

## Simulações salvas

O cartão **Simulações salvas** lista as partidas que você já jogou. Em cada uma:

- **Resultado** abre a tela de fechamento daquela partida, com o pódio e as estatísticas. Qualquer jogador pode abrir.
- **Selecionar** escolhe a partida para continuar, e depois **Continuar** retoma de onde parou. O host e os promovidos fazem isso. Se a sala não tem vaga para todos os jogadores da partida, o botão vira **Indisponível**.

Dentro da sala, eles também têm **Escolher partida salva** e, depois de escolher, **Trocar partida**. Como entrar numa partida salva com amigos está em [Multiplayer](./multiplayer.md#entrar-com-a-partida-em-andamento).

## Correlação entre ativos

O cartão **Correlação entre ativos** mede o quanto os ativos importados andam juntos, em qualquer período com dado. Ver [Correlação entre ativos](./correlacao.md).

## Comparar simulações

O cartão **Comparar simulações** coloca partidas lado a lado, com o mesmo relatório das [Estatísticas](./estatisticas.md).

## Central de dados

O cartão **Central de dados** importa ações e atualiza os indicadores. Ver [Central de dados](./central-de-dados.md).

## Desafio da vela

Um minijogo de "sobe ou desce?" para jogar com a sala enquanto a partida não começa. O cartão **Desafio da vela**, entre o cabeçalho e as colunas, deixa qualquer jogador clicar em **Começar**; os outros recebem o convite **Entrar** (ou **Agora não**).

### Como é uma rodada

Cada pergunta mostra um recorte de 30 velas de um ativo e de uma época sorteados da base, terminando num padrão de vela com lado (o doji e o pião, que só mostram indecisão, ficam de fora). O ativo, a data e a escala de preço ficam escondidos: o eixo mostra só quanto o preço andou, em %, desde a primeira vela. Passar o mouse sobre o nome do padrão abre o desenho, o que ele significa e quantas vezes acertou na base. Os padrões estão em [Padrões de vela](../referencia/indicadores-tecnicos.md#padrões-de-vela).

![A primeira pergunta do Desafio da vela, com o gráfico do padrão sorteado e os botões Sobe e Desce](/demo/screens/candle-challenge.png)

Uma rodada tem 10 perguntas, cada uma aberta por uns 8 segundos. Você responde com **▲ Sobe** ou **▼ Desce**, ou com as teclas ↑ e ↓, e pode trocar de resposta até a pergunta fechar. Enquanto está aberta, o placar mostra só quem já respondeu. Ao fechar, as 5 velas seguintes entram no gráfico, o resultado aparece em palavras, o ativo e a data são revelados e o voto de cada um surge no placar.

### Pontos e vencedor

Cada acerto vale 1 ponto. Se o preço termina igual ao do padrão, a pergunta é anulada e não conta entre as 10. Quem não responde não perde ponto, mas a pergunta entra no total dele. No fim aparecem o pódio, a tabela com o acerto de cada pergunta e as vitórias da sala; em caso de empate, a vitória é dividida. **Jogar de novo** vale para qualquer jogador.

### Detalhes de uso

- Quem entra com a pergunta aberta assiste e joga a partir da próxima.
- A janela pode ser minimizada num cartão no canto, onde ainda dá para responder. Quem vai mexer nas regras precisa minimizá-la antes.
- Sozinho na sala, o desafio vira treino, com a sequência de acertos e o recorde.
- Com um desafio rolando, quem pode iniciar vê um aviso ao lado do botão. **Iniciar mesmo assim** encerra a rodada sem vencedor, e os acertos já feitos contam para as conquistas.

## Conquistas

O botão **Conquistas** do cabeçalho abre a lista de [Conquistas](./conquistas.md), com o total já desbloqueado. **Primeira leitura** (1 acerto) e **Leitor de velas** (10 acertos) contam os acertos do desafio da vela, somando todas as rodadas do lobby e as respostas que você já tinha gravadas em partidas.

## Link compartilhável

A faixa **Convide**, no cabeçalho, mostra os dois links da sala, cada um com o ícone de copiar ao lado:

- **Rede local:** o endereço do computador do host (`http://seu-ip:8000`). Quem está na mesma rede, ou na mesma VPN, abre o endereço no navegador e cai no lobby.
- **Internet:** para quem está fora da sua rede. O host clica em **Gerar link pela internet**, e a faixa acompanha o andamento (o download na primeira vez e a geração) até o link aparecer. O host desliga o link em **Desligar**; se ele falhar ou cair, a faixa diz o motivo e oferece **Gerar outro**. O link muda a cada vez que é gerado, e quem tiver o link entra na sala. Detalhes em [link pela internet](./multiplayer.md#jogadores-remotos-link-pela-internet-recomendado).

Para amigos que não conseguem entrar, ver [Link copiável na interface](./multiplayer.md#link-copiável-na-interface) e [Amigos não conseguem entrar?](./multiplayer.md#amigos-não-conseguem-entrar).
