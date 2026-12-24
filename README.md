<div align="center">

<img src="docs/static/img/logo.svg" alt="Logo do Simulador Financeiro" width="96" height="96">

# Simulador Financeiro

**Invista no mercado brasileiro com preços reais, numa sala com seus amigos.**

[![Licença: GPL v3](https://img.shields.io/badge/licença-GPLv3-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.13+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Download](https://img.shields.io/github/v/release/LiloMarino/SimuladorFinanceiro?include_prereleases&label=download)](https://github.com/LiloMarino/SimuladorFinanceiro/releases)

[Download](#download) · [Documentação](https://lilomarino.github.io/SimuladorFinanceiro/) · [Novidades de cada versão](CHANGELOG.md)

![O jogo rodando: o tempo da simulação avança e a carteira acompanha](https://github.com/LiloMarino/SimuladorFinanceiro/raw/demo/gifs/time.gif)

</div>

O Simulador Financeiro é um jogo de investimentos inspirado em jogos de estratégia como Capitalism Lab e Victoria 3. Você recebe um capital, escolhe onde aplicar e acompanha o resultado enquanto o tempo da simulação passa, dia a dia, sobre os preços históricos da bolsa brasileira. Pode jogar sozinho, contra bots ou numa sala com amigos.

Para começar, escolha um preset (Iniciante, Clássico ou Realista) ou monte as suas regras: o período, o saldo, o aporte e o [tipo de partida](https://lilomarino.github.io/SimuladorFinanceiro/referencia/tipos-de-partida). A partida pode ser clássica, até a data final; uma corrida até uma meta de patrimônio; viver de renda, com salário e despesas; uma disputa política entre partidos; ou uma guerra pelo controle das gestoras.

Em português, voltado ao mercado brasileiro.

## O que ele faz

### Compre e venda com preços reais

Ações, FIIs, ETFs e cripto com cotações históricas. O gráfico avança com o tempo da simulação e aceita indicadores técnicos, a ordem pode ser em quantidade ou em reais, e o imposto de renda sobre as vendas é calculado como no Brasil. [Renda variável](https://lilomarino.github.io/SimuladorFinanceiro/como-usar/renda-variavel)

![Compra de uma ação pela boleta, com o gráfico de preços e um indicador ligado](https://github.com/LiloMarino/SimuladorFinanceiro/raw/demo/gifs/stocks.gif)

### Deixe uma estratégia jogar por você

Escolha uma estratégia automática, ajuste os parâmetros e ligue: ela compra e vende a cada dia, e a tela mostra o que ela fez. As mesmas estratégias movem os bots que você põe na sala. [Estratégias](https://lilomarino.github.io/SimuladorFinanceiro/como-usar/estrategias)

![Estratégia automática ligada, comprando e vendendo enquanto o tempo passa](https://github.com/LiloMarino/SimuladorFinanceiro/raw/demo/gifs/strategies.gif)

### Governe o país

Com a expansão Governo & Política, os jogadores fundam partidos e disputam a presidência. Quem vence propõe medidas, como mudar a alíquota de um imposto; o Congresso vota, e o que passa vale para a economia da partida. [Governo & Política](https://lilomarino.github.io/SimuladorFinanceiro/como-usar/governo)

![Presidente propondo uma medida, com a prévia do efeito e a votação no Congresso](https://github.com/LiloMarino/SimuladorFinanceiro/raw/demo/gifs/president.gif)

### Teste a ideia antes de arriscar

O backtest põe várias estratégias para jogar o mesmo mercado sem esperar o relógio, num período da história ou em muitos futuros gerados, e mostra qual terminou com mais dinheiro. [Backtest](https://lilomarino.github.io/SimuladorFinanceiro/como-usar/backtest)

![Backtest comparando estratégias no mesmo período](https://github.com/LiloMarino/SimuladorFinanceiro/raw/demo/gifs/backtest.gif)

### E também

- **[Multiplayer](https://lilomarino.github.io/SimuladorFinanceiro/como-usar/multiplayer)**: um jogador abre a sala, os amigos entram pelo endereço dele, e todos jogam no mesmo tempo simulado.
- **[Renda fixa](https://lilomarino.github.io/SimuladorFinanceiro/como-usar/renda-fixa) e [Tesouro](https://lilomarino.github.io/SimuladorFinanceiro/como-usar/tesouro)**: CDB, LCI, LCA e títulos públicos que rendem sobre CDI, Selic e IPCA.
- **[Crédito](https://lilomarino.github.io/SimuladorFinanceiro/como-usar/credito)**: empréstimos com juros conforme a sua nota de risco.
- **[Gestoras](https://lilomarino.github.io/SimuladorFinanceiro/como-usar/gestoras)**: funde a sua, venda cotas aos outros jogadores e defenda o controle na assembleia.
- **[Profissão](https://lilomarino.github.io/SimuladorFinanceiro/como-usar/profissao)**: um salário com regras próprias, que muda o quanto sobra para investir.
- **[Estatísticas](https://lilomarino.github.io/SimuladorFinanceiro/como-usar/estatisticas) e [correlação](https://lilomarino.github.io/SimuladorFinanceiro/como-usar/correlacao)**: o que pesou no resultado, a comparação com os índices do mercado e o quanto os ativos andam juntos.
- **[Futuro gerado](https://lilomarino.github.io/SimuladorFinanceiro/como-funciona/futuro-gerado)**: depois do último pregão real, o simulador gera um futuro plausível para a partida seguir.
- **[Bot pela API](https://lilomarino.github.io/SimuladorFinanceiro/como-usar/bot-pela-api)**: entre na partida com um programa seu.
- **[Como jogar](https://lilomarino.github.io/SimuladorFinanceiro/como-usar/como-jogar)**: explicações animadas e tutoriais dentro do jogo.

## Download

Baixe o arquivo do seu sistema na página de [Releases](https://github.com/LiloMarino/SimuladorFinanceiro/releases) e abra. O navegador abre sozinho em `http://localhost:8000`. Não precisa instalar Python nem Node.js.

| Sistema | Arquivo | O que mais precisa |
|---|---|---|
| Windows | `SimuladorFinanceiro-windows.exe` | Nada, o banco de dados já vem dentro. Se o Windows avisar que falta uma DLL do Visual C++, instale o `vc_redist.x64.exe` da mesma página. |
| Linux | `SimuladorFinanceiro-linux` | PostgreSQL instalado e um arquivo `.env` configurado. |
| macOS | `SimuladorFinanceiro-macos` | PostgreSQL instalado e um arquivo `.env` configurado. |

O passo a passo de cada sistema está na [página de instalação](https://lilomarino.github.io/SimuladorFinanceiro/primeiros-passos/instalacao).

## Documentação

O [site da documentação](https://lilomarino.github.io/SimuladorFinanceiro/) tem a primeira partida passo a passo, um guia de cada tela, a referência das regras e a documentação para quem desenvolve.

## Desenvolvimento

Precisa de [uv](https://docs.astral.sh/uv/), Node.js, pnpm e um PostgreSQL.

```bash
git clone https://github.com/LiloMarino/SimuladorFinanceiro.git
cd SimuladorFinanceiro
pnpm install     # ferramentas da raiz
pnpm run setup   # dependências do backend e do frontend
pnpm dev         # backend e frontend juntos
```

O frontend abre em `http://localhost:5173`. Configure o banco no `.env` (modelo em `example.env`) antes do primeiro `pnpm dev`. `pnpm setup`, sem o `run`, é um comando do próprio pnpm e não roda o script do projeto.

O guia completo está em [Desenvolvimento](https://lilomarino.github.io/SimuladorFinanceiro/desenvolvimento/setup).

Para contribuir, defeito vai em [Issue](../../issues/new/choose), ideia vai em [Discussion](../../discussions), e o código vem depois do combinado: pull request sem uma Issue aceita pode ser fechado sem revisão. As regras estão em [Contribuindo](https://lilomarino.github.io/SimuladorFinanceiro/desenvolvimento/contribuindo).

## Licença

[GNU General Public License v3.0](LICENSE). Você pode usar, modificar e distribuir, mantendo a mesma licença e os créditos.

---

<div align="center">

Desenvolvido por [Murilo Marino](https://github.com/LiloMarino)

</div>
