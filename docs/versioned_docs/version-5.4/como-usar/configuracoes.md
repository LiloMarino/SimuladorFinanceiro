---
description: "A tela de Configurações: jornal, avisos, perfil, estilo do Como jogar e, para quem administra a sala, o convite da sala, encerrar a partida e abrir as pastas do app."
---

# Configurações

**Configurações** fica no grupo **Ferramentas** do menu lateral e reúne o que é seu: como o jornal e os avisos chegam até você, como você aparece para a sala e como o [Como jogar](./como-jogar.md) se oferece. O host vê, além disso, os cartões **Convite da sala**, **Partida** e **Pastas do app**, e o jogador promovido vê o cartão **Partida**. O menu mostra, embaixo, se você está como **Host**, **Promovido** ou **Jogador**.

Tudo se grava na hora que você muda; não há botão de salvar. Se o servidor não aceita a mudança, o campo volta ao valor anterior e um aviso diz qual.

## Convite da sala

Só o host vê este cartão, no alto da coluna da direita. São os mesmos links da faixa **Convide** do lobby: o endereço da rede local e o [link pela internet](./multiplayer.md#jogadores-remotos-link-pela-internet-recomendado). Durante a partida, é aqui que o host gera, copia e desliga o link. Se o link cair, um aviso aparece em qualquer tela, e o botão **Gerar outro** traz para cá.

## Jornal

O cartão **Jornal** diz, para cada tipo de manchete, como ela chega até você:

- **Janela**: a manchete abre no centro da tela, sem pausar a partida, e fecha sozinha.
- **Jornal**: vira um cartão no canto.
- **Só no histórico**: fica apenas na página do [jornal](./jornal.md).
- **Desligado**: não chega.

Os tipos que mudam a partida de forma grave, como o resultado do turno e a abertura da campanha, ficam com o selo **Janela com pausa** e não se configuram. A chave **Só ativos da minha carteira** limita as manchetes de empresas ao que você tem. **Restaurar padrão** devolve todos os tipos ao nível de fábrica. A explicação de cada tipo e dos níveis está na página [Jornal](./jornal.md).

## Posição do jornal

Escolhe onde os cartões do jornal aparecem: **Embaixo à esquerda**, **Embaixo à direita**, **Em cima à esquerda** ou **Faixa sob a topbar**. Os avisos pessoais ficam embaixo, no lado oposto ao do jornal.

## Avisos

Os avisos pessoais são os cartões curtos sobre o que acontece com você: ordem executada, parcela de crédito paga, imprevisto, resgate automático, chamada de margem, proventos, retrospectiva do ano, convites de gestora e a entrada ou saída de jogadores. Cada tipo tem uma chave própria, e o que você desliga aqui deixa de aparecer no canto da tela durante a partida.

## Perfil

Mostra o avatar e o nickname com que você aparece para a sala. O nickname não muda depois de criado. **Sair da conta** encerra a sua sessão neste navegador.

## Tutorial

Escolhe como o [Como jogar](./como-jogar.md) se oferece durante a partida. A escolha vale só para você e só neste navegador.

| Estilo | Como aparece |
|---|---|
| **Aba na borda** (padrão) | Uma aba na lateral da tela |
| **Item no menu** | Uma entrada no grupo **Ferramentas** |
| **Botão na topbar** | Um ícone de capelo na barra do topo, com um ponto azul quando há tópico novo |
| **Desligado** | Sem aviso e sem acesso na partida; o botão **Como jogar** do lobby continua |

## Partida

Só o host e os [promovidos](./lobby.md#quem-pode-o-quê) veem este cartão. **Encerrar partida** leva todos para a tela de resultado, com o pódio, depois de uma confirmação. A partida fica salva.

## Pastas do app

Só o host vê este cartão, com os arquivos que se editam à mão no computador que roda o servidor. **Abrir pasta de configurações** abre a pasta do `config.toml` e do `.env`, e **Abrir pasta de logs** abre a dos registros do servidor. O caminho de cada pasta aparece embaixo do botão, com o botão **Copiar**. As pastas do banco de dados são do próprio banco e não entram aqui.

## Zona de perigo

**Excluir conta** apaga o seu nickname e o seu histórico nas partidas, e não dá para desfazer. O jogo pede que você digite o nickname para confirmar.
