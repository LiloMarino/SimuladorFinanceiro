# Multiplayer

No multiplayer você compete com amigos em tempo real, testando suas estratégias sob as mesmas condições de mercado. Todos veem as mesmas movimentações e começam com o mesmo capital, então a disputa é justa.

## Como funciona

1. Um jogador atua como host e controla a sessão: edita as regras, inicia a simulação e pode [promover](./lobby.md#quem-pode-o-quê) outros jogadores para ajudar.
2. Os outros jogadores entram na sala pelo endereço ou link compartilhado.
3. Todos começam com o mesmo capital, sem vantagem inicial.
4. A simulação acontece em tempo real, e as mesmas variações de mercado valem para todos.

:::warning[Atenção]
O host não é quem hospeda o servidor por padrão, nem é escolhido pelo sistema. Ele é um papel de administrador definido no `config.toml`, e essa configuração vale também para quem joga sozinho. Ver [Configurar o host](./lobby.md#configurar-o-host).
:::

## Entrar com a partida em andamento

Quem chega depois do início não precisa esperar a próxima partida. Ao entrar com o nickname, uma tela mostra quem já joga, as cores que sobraram e o saldo inicial; basta escolher uma cor e clicar em **Entrar na partida**.

![A tela de entrar numa partida em andamento, com o saldo inicial, quem está jogando e a escolha da cor](/demo/screens/join-in-progress.png)

- Quem entra recebe o mesmo capital inicial dos outros, no dia em que a simulação está, e passa a aparecer no ranking e nas estatísticas.
- O aporte mensal vale só dali em diante: quem chega no dia 20 não recebe os aportes dos meses anteriores. O ranking por retorno continua comparável; o ranking por patrimônio absoluto reflete a data de chegada.
- A vaga é de quem jogou, esteja online ou não. A partida comporta até 12 jogadores, e quem saiu continua dono da vaga e da cor, então uma partida com 12 jogadores, online ou não, está lotada e ninguém novo entra.
- Quem sai e volta mantém a cor e o saldo da partida.

### Continuar uma partida salva

Ao selecionar uma partida salva, as cores de quem já jogou ficam reservadas, mesmo para quem não está na sala. Quem estava na sala e nunca jogou essa partida entra ao continuar, com o saldo inicial.

Se a partida salva não comporta a sala (jogadores da partida mais os novos passam de 12), o botão vira **Indisponível** e o motivo aparece com os nomes. Com 12 jogadores salvos e um novato na sala, por exemplo, o novato precisa sair da sala ou o host escolhe outra partida. Com 10 salvos e 2 novatos, a partida carrega normalmente.

## Configuração de rede

O convite depende do lugar onde cada jogador está: a rede local (LAN) para quem está perto, o link pela internet para quem está longe e a VPN como alternativa a ele. O lobby mostra o endereço da rede local e o link pela internet ao mesmo tempo, então dá para chamar os dois grupos na mesma sala.

### Mesma rede (LAN)

Se todos estão na mesma rede local, como a mesma casa ou o mesmo escritório:

1. O host inicia o simulador e compartilha o IP local dele, por exemplo `192.168.1.100`.
2. Os outros jogadores abrem `http://<IP_DO_HOST>:8000` no navegador.
3. O próprio host abre `http://localhost:8000`: o apelido dele só entra por esse endereço.

:::tip
É a opção mais simples e a recomendada quando todos estão fisicamente próximos.
:::

### Jogadores remotos: link pela internet (recomendado)

Para chamar quem está fora da sua rede, o host gera um link no lobby ou, durante a partida, em [Configurações](./configuracoes.md#convite-da-sala). Os amigos só abrem o endereço no navegador: não instalam nada, e o host não precisa de conta nem de mexer no roteador.

1. No lobby, na faixa **Convide**, clique em **Gerar link pela internet**.
2. Na primeira vez, o jogo baixa o programa que gera o link, o [`cloudflared`](https://github.com/cloudflare/cloudflared) (cerca de 55 MB no Windows), e confere se o arquivo é o original. Das vezes seguintes, ele já está no computador.
3. Quando o link aparece, clique no ícone de copiar e mande para os amigos. Todos na sala veem e copiam o link; só o host gera e desliga.

O que saber sobre o link:

- Ele muda a cada vez que é gerado, e **quem tiver o link entra na sala**: mande só para quem vai jogar.
- Ele vale enquanto o jogo estiver aberto. Fechar o jogo ou clicar em **Desligar** encerra o acesso.
- Se o link cair, o host é avisado em qualquer tela, gera outro em **Configurações** (ou no lobby) e manda de novo. Para quem jogava por ele aparece **Sem conexão com a sala**, que some sozinho se a conexão voltar.
- Quem jogava pelo link antigo abre o novo, digita o mesmo nickname e clica em **Sou eu, entrar**: volta à partida com a carteira, as ordens abertas e a estratégia como estavam.
- O link usa o [Quick Tunnel](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/do-more-with-tunnels/trycloudflare/), um serviço gratuito da Cloudflare que não garante disponibilidade e atende até 200 pedidos ao mesmo tempo. Com o link fora do ar, use uma VPN.

### Jogadores remotos: VPN (alternativa)

A VPN cria uma rede virtual compartilhada entre os computadores, e o convite é o endereço da rede local.

#### Radmin VPN (recomendado)

O [Radmin VPN](https://www.radmin-vpn.com/) é gratuito, fácil de configurar e não limita o número de usuários.

1. Instale o Radmin VPN em todos os computadores.
2. O host abre o programa, clica em **Criar rede** e define um nome e uma senha, que compartilha com os jogadores.
3. Os jogadores clicam em **Entrar em rede** e informam o nome e a senha.
4. O IP virtual do host aparece na lista do Radmin VPN. É esse IP que se usa para entrar no simulador.

:::info
O Radmin VPN costuma criar IPs no formato `26.x.x.x`.
:::

#### Outras VPNs

O Hamachi é gratuito para até 5 usuários e serve a grupos pequenos. O Tailscale é moderno, seguro, simples de configurar e gratuito para uso pessoal.

## Amigos não conseguem entrar?

Se o endereço da rede local ou da VPN abre no seu computador mas não abre no dos amigos, o firewall do Windows costuma ser o motivo. Ele bloqueia conexões que chegam de fora, e o simulador precisa recebê-las:

- Na primeira abertura, o Windows pergunta se o app pode se comunicar na rede. Marque **Redes privadas** (e **Redes públicas** se a VPN aparecer como pública).
- Se você negou sem querer, abra o **Firewall do Windows Defender**, vá em **Permitir um aplicativo** e marque o simulador, ou libere a porta `8000` (a de `[server] port` no `config.toml`) para conexões de entrada.
- Confira também se vocês estão na mesma rede ou na mesma VPN: o terminal do host lista todas as interfaces detectadas, com o endereço de cada uma.

O jogo atende por `localhost`, por endereço IP, pelo nome do computador e pelo link pela internet. Quem chega por outro nome, como um domínio próprio, vê "Endereço não reconhecido".

O link pela internet não depende da liberação no firewall. Se a faixa mostrar que ele falhou, leia o motivo, clique em **Gerar outro** e, persistindo, use uma VPN.

## Escolher a VPN no `config.toml`

O simulador detecta sozinho a rede ativa e mostra o endereço da sala no lobby do host. Quando há mais de uma interface, a prioridade é Radmin VPN, depois Hamachi, depois Tailscale e, por fim, a rede local (LAN). Se a detecção mostrar o endereço errado, fixe a rede preferida no `config.toml`:

```toml
[server]
port = 8000
preferred_vpn = "radmin"
```

O `preferred_vpn` aceita `"radmin"`, `"hamachi"`, `"tailscale"` ou `"lan"`. Se a rede escolhida não estiver ativa, o simulador volta para a ordem de prioridade acima. Sem nenhuma interface detectada, o terminal avisa para ativar o Radmin ou o Hamachi, ou conectar-se a uma rede local.

## Link copiável na interface

![O convite da sala, com o endereço da rede local, o ícone de copiar e o botão que gera o link pela internet](/demo/screens/invite.png)

Ao abrir a sala, a interface mostra o endereço da rede local pronto para copiar e, depois que o host o gera, o [link pela internet](#jogadores-remotos-link-pela-internet-recomendado) ao lado dele.

1. Clique no ícone de copiar, ao lado do endereço da **Rede local** na faixa **Convide**.
2. O endereço completo é copiado, como `http://26.123.45.67:8000`.
3. Mande o link por Discord, WhatsApp ou onde preferir.
4. Os jogadores abrem o link no navegador para entrar na sala.

Para a tela inteira do lobby, ver [Lobby](./lobby.md).
