# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

- **Jogador leigo em finanças.** Instala o executável, joga a primeira partida e volta à
  documentação para entender uma tela, uma regra ou um número que o jogo mostrou.
- **Quem avalia o projeto.** Chega pelo GitHub (recrutador, desenvolvedor curioso) e decide
  em poucos segundos se o projeto é sério: a entrada da documentação e o README são a
  vitrine do trabalho.
- **Quem escreve bot.** Jogador que programa e entra na partida pela API, com as mesmas rotas
  HTTP e o mesmo Socket.IO da interface. A referência da API é para ele: achar a rota, ver o
  exemplo em curl e o formato da resposta.
- **Quem contribui com o código.** Setup, estrutura, convenções; peso menor na hierarquia.

## Product Purpose

Simulador Financeiro (FinSim) é um jogo de investimentos sobre os preços históricos da bolsa
brasileira: o jogador recebe um capital, escolhe onde aplicar e acompanha o resultado
enquanto o tempo passa, sozinho ou numa sala com amigos. Existe para quem não entende de
finanças aprender jogando. A documentação é o manual do jogo e a vitrine do projeto.

## Positioning

Projeto pessoal, aberto (GPL v3), que também serve de portfólio de quem o fez. Une dado real
do mercado brasileiro (ações, renda fixa, Tesouro, cripto, indicadores) com sistemas de jogo
de estratégia (governo e eleição, gestoras, crédito, carreira, multiplayer em rede local) e
uma API aberta para bots.

## Operating Context

- O jogo roda local: no Windows, um executável com o banco embutido abre o navegador em
  `localhost:8000`; Linux e macOS usam PostgreSQL próprio.
- A documentação é um site Docusaurus em português, publicado no GitHub Pages, com guias por
  tela, referência, explicações ("Como funciona"), desenvolvimento, novidades geradas do
  changelog e a referência da API gerada do OpenAPI do backend.
- Dentro do jogo, o "Como jogar" ensina por tópicos animados e cada tópico aponta a página da
  documentação.

## Capabilities and Constraints

- Idioma único: português do Brasil.
- A referência da API tem cerca de 300 rotas, geradas do OpenAPI a cada mudança de rota.
- As versões do jogo terão a documentação congelada por versão menor.
- A documentação tem tema claro e escuro (o app tem só o claro).

## Brand Commitments

A identidade visual é a do app, descrita no `DESIGN.md` e nos tokens de
`frontend/index.css`. O tom é sóbrio e útil: fala do que o jogador decide e do que acontece
com ele.

## Evidence on Hand

- GIFs e capturas da demonstração gravada do jogo (`docs/static/demo/`, gerados por
  `pnpm demo`).
- Changelog real por versão, publicado como Novidades.
- Sem depoimentos, números de usuários ou imprensa: nada disso se inventa.

## Product Principles

- A tela mostra o mínimo para decidir; a explicação completa mora no Como jogar e na
  documentação.
- Termo, métrica ou sigla vem explicado na primeira vez, com um exemplo em números.
- A primeira tela de cada superfície diz o que o leitor ganha ali e para onde ir em seguida.
- Dado real e demonstração real são a prova; o projeto não promete o que não tem.

## Accessibility & Inclusion

Contraste AA, foco visível, texto mínimo de 12 px, controles com rótulo.
