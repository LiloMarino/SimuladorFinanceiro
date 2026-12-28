---
description: Como rodar estratégias automáticas sobre anos de mercado sem esperar a partida, num período só ou em muitos futuros, e como ler o resultado.
---

# Backtest

O **backtest** põe várias [estratégias](./estrategias.md) para jogar o mesmo mercado, dia a dia, sem esperar o relógio da partida. Cada estratégia vira um jogador sem pessoa, com carteira própria, e no fim você vê qual terminou com mais dinheiro. É a forma de descobrir se uma regra funciona antes de ligá-la na sua conta.

![Montando um backtest no lobby, somando estratégias, rodando e abrindo o relatório](/demo/gifs/backtest.gif)

Só o host da sala roda backtest. Os parâmetros e as configurações de cada estratégia estão no [catálogo de estratégias](../referencia/catalogo-de-estrategias.md).

## Onde abrir

No [lobby](./lobby.md), fora de uma partida, o cartão **Testar estratégias** (etiqueta **Backtest**) leva à tela **Novo backtest**. Em **Simulações salvas**, a aba **Backtests** guarda os resultados e traz o botão **Configurar** para um novo.

Para quem não é o host, o cartão fica travado com **Só o host roda backtest**. Com uma partida em andamento, o aviso é **Há uma partida em andamento**. Enquanto um backtest roda, o lobby mostra **\{host\} está rodando um backtest** com a porcentagem concluída: a sala fica parada, ninguém inicia partida e a [Central de dados](./central-de-dados.md) fica indisponível até o fim. Dá para entrar e sair da sala nesse tempo.

## Dois modos

A escolha **O que rodar** define a pergunta que o backtest responde:

- **Um período** roda um trecho do mercado, do começo ao fim. Responde: o que cada estratégia teria feito nesse trecho?
- **Muitos futuros** sorteia vários futuros e conta em quantos cada estratégia ganha do 100% CDI. Responde: essa estratégia costuma ganhar, ou teve sorte num trecho?

Um único período mostra uma história só, que pode ter favorecido uma estratégia por acaso. Muitos futuros dão uma amostra, e é dela que sai um percentual de vitórias com sentido.

## Escolher as estratégias

O cartão **Estratégias participantes** lista quem vai jogar. A mesma estratégia pode entrar mais de uma vez, por exemplo com parâmetros diferentes, e o botão **Adicionar estratégia** abre o mesmo diálogo de bot do lobby, com o seletor **Configuração** de configurações prontas. O campo **Ver estratégias como** alterna entre lista e cartões, e o contador mostra quantas vagas estão usadas.

Sem nenhuma estratégia, a tela sugere começar por **Comprar e segurar**, que serve de comparação: é o que faz quem só compra e espera.

O limite é de **12 estratégias** no modo **Um período**, o mesmo máximo de jogadores de uma sala, e de **11** no modo **Muitos futuros**, porque o 100% CDI ocupa a última vaga. **Cotas de gestoras** e **Estatais** não entram no backtest, porque dependem de gestoras e de governo, que não existem nele.

## Um período

O cartão **Período e dinheiro** pede:

- **Nome**, para achar o backtest depois em Simulações salvas.
- O **período**, com uma barra de cobertura que mostra de que data a que data o mercado tem dados. O padrão são 10 anos, até o fim dos dados reais. O mínimo é de 63 pregões (uns 3 meses), que é o que a nota precisa. A tela avisa se o início vem antes do primeiro dado, se o fim passa do que o mercado cobre ou se o fim vem antes do início.
- **Saldo inicial**, com padrão de R$ 100.000,00.
- **Aporte mensal**, com padrão de R$ 1.000,00.
- **Impacto de preço**: **Desligado**, **Realista** (padrão) ou **Forte**. Uma ordem grande move o preço dos pregões seguintes: comprar muito encarece a próxima compra, e o efeito some aos poucos; **Realista** e **Forte** são os mesmos ajustes prontos das regras da partida.

Todas jogam sem salário, despesas nem imprevistos, nas mesmas condições, e rodar de novo dá o mesmo resultado. O CDI (tracejado) e o Ibovespa (pontilhado) aparecem como **linhas de referência**, sem vaga.

Se o período passa dos dados reais, a tela avisa **\{duração\} de futuro gerado**: nessa parte o mercado é sorteado de trechos do histórico, como descreve [Futuro gerado](../como-funciona/futuro-gerado.md). O gráfico e o resultado marcam o trecho que não aconteceu de verdade. A tela explica o motivo: uma estratégia que só ganha no passado real e perde no gerado pode ter tido sorte, e não mérito.

O botão **Rodar backtest** inicia, e o rodapé da tela dá a estimativa de tempo.

## Muitos futuros

O cartão **Futuros e dinheiro** pede:

- **Anos de cada futuro**, com padrão de 5, de 1 até onde o gerador cobre (no máximo 30 anos).
- **Quantos futuros**, de 10 a 200, com padrão de 50 e atalhos de 20, 50 e 100.
- **Quais futuros**: **Futuros padrão** (sempre os mesmos, para comparar com rodadas anteriores) ou **Futuros novos** (nunca usados numa rodada salva).
- **Saldo inicial** e **Aporte mensal**, como no período.
- **Impacto de preço**, só com **Desligado** ou **Realista** (padrão).
- **Processos em paralelo**, quantos futuros o computador calcula ao mesmo tempo.

Cada futuro começa no dia útil seguinte ao último dado do gerador. Todas as estratégias jogam o mesmo futuro ao lado do **100% CDI (régua)**, uma linha extra que entra sozinha em toda rodada e deixa tudo no CDI. Cada estratégia é medida contra ele, no mesmo futuro. Rodar de novo os mesmos futuros dá o mesmo resultado.

### Quantos futuros escolher

Com poucos futuros, o percentual de vitórias é instável. A tela mostra a **margem de erro**: com N futuros, o percentual de vitórias erra até aquele número de pontos só pela sorte dos futuros sorteados.

| Futuros | Margem de erro | Um resultado de 70% pode ser, na verdade, de |
| --- | --- | --- |
| 10 | 31 pontos | 39% a 100% |
| 20 | 22 pontos | 48% a 92% |
| 50 | 14 pontos | 56% a 84% |
| 100 | 10 pontos | 60% a 80% |
| 200 | 7 pontos | 63% a 77% |

O custo é o tempo: cada futuro a mais é mais um mercado inteiro a simular. Para uma primeira olhada, 20 futuros bastam; para decidir entre duas estratégias parecidas, 100 ou mais.

### Processos em paralelo

Vazio, o campo mostra **Automático**: o jogo usa dois núcleos a menos do que o computador tem, com mínimo de 1 e máximo de 6, e nunca mais processos do que futuros. Manualmente vai de 1 ao número de núcleos. A tela estima a memória (**~X de memória com N processos**) ao lado de quanto o computador tem. Cada processo ocupa uma base de uns 345 MB, mais uns 10 MB por ano de futuro e mais uns 1,2 MB por ano e por estratégia. Acima de 80% da memória, o aviso diz **Isso passa de 80% da memória do computador, que pode travar. Use menos processos.**

O botão **Rodar muitos futuros** inicia. Se algo impede o começo, a tela diz **Não deu para começar** e oferece **Tentar de novo**.

## Enquanto roda

Para um período, a tela mostra **Rodando**, o intervalo e o número de estratégias, a barra **Simulando mm/aaaa** com o trecho gerado listrado e o andamento (**N de M pregões · faltam T**). O gráfico **Patrimônio de cada estratégia** se atualiza a cada 20 pregões, e a linha cinza é quanto foi aportado: acima dela, a estratégia ganhou dinheiro. Ao lado fica a classificação de agora.

Dois botões controlam a execução:

- **Parar e ver o resultado** encerra no ponto atual e guarda o que foi feito, com o resultado marcado como **Parado em \{data\}**.
- **Descartar** abandona sem guardar nada e volta ao lobby, depois de uma confirmação.

Se uma estratégia dá erro, aparece o aviso **\{apelido\} parou de operar**: o backtest segue com as outras, e o detalhe técnico fica no relatório, na aba **Operações**.

Para muitos futuros, a tela mostra **Futuro X de N**, a barra de progresso e **N prontos · levou T · faltam T**. O cartão **Parcial: N de M futuros** aparece depois dos 3 primeiros futuros e avisa que os números mudam até o último ficar pronto. **Cancelar a rodada** (com confirmação) descarta tudo e volta ao formulário, ainda preenchido. Uma rodada só é guardada quando termina, com todos os futuros prontos.

## Resultado de um período

Ao terminar, o jogo abre o relatório do backtest, que é a tela de [Estatísticas](./estatisticas.md) com as abas de Geral, Rentabilidade, Risco, Composição e Operações de cada estratégia, lado a lado. O cabeçalho traz a etiqueta **Backtest**, o estado (**Concluído** ou **Parado em \{data\}**) e uma linha como **mm/aaaa → mm/aaaa · N pregões · R$ X + R$ Y por mês**, com o impacto de preço usado.

![O relatório de um backtest, com o aviso de que nenhuma estratégia bateu o CDI, o gráfico e o ranking](/demo/screens/backtest-period.png)

Os botões são **Voltar ao lobby**, **Comparar com outras** (para comparar com outras simulações salvas) e **Rodar de novo**, que reabre o formulário com a mesma configuração. O resultado fica em **Simulações salvas**, na aba **Backtests**. O significado de cada número está em [Métricas das Estatísticas](../referencia/metricas.md), e o da nota em [Nota da partida](../como-funciona/nota-da-partida.md).

## Resultado de muitos futuros

Ao fim da rodada, a tela **Rodadas de futuros salvas** abre com o consolidado. Cada rodada guarda a configuração (data, anos por futuro, quantidade e tipo dos futuros, saldo, aporte e impacto de preço) e o consolidado por estratégia contra o 100% CDI. **Ver o consolidado** e **Esconder o consolidado** abrem e fecham a tabela, **Rodar de novo com esta configuração** reabre o formulário preenchido, **Nova rodada** começa do zero e **Apagar** remove. Só o host vê as rodadas.

![Rodadas de futuros salvas, com 20 futuros de 5 anos e cada estratégia contra o 100% CDI no pior, no meio e no melhor caso](/demo/screens/backtest-futures.png)

### Como ler o consolidado

A tabela tem uma linha por estratégia e uma última, **100% CDI (régua)**, e quatro números.

**Ganhou do 100% CDI** é em quantos futuros a estratégia terminou com mais dinheiro que o CDI, por exemplo **77 de 100 futuros (77%)**. O percentual sempre vem com o tamanho da amostra, porque 100% de 3 futuros não vale o mesmo que 100% de 80. Bem acima de 50% costuma indicar que a estratégia passa o CDI. Perto de 50% é cara ou coroa: ela ganha tanto quanto perde. A margem de erro da tabela anterior diz até onde esse percentual pode estar enganado.

**Razão mediana contra o CDI** é o patrimônio final da estratégia dividido pelo do CDI no mesmo futuro, tomado no futuro do meio da fila (a mediana). Acima de 1 ganhou, abaixo de 1 perdeu: 1,24 é terminar com 24% a mais que o CDI, e 0,90, com 10% a menos. A mediana ignora os extremos, então uma sorte ou azar enorme em um futuro só não distorce o número.

**Pior futuro**, **Futuro do meio** e **Melhor futuro** mostram o patrimônio final em cada um, e quanto isso equivale sobre o que foi aportado. Ex.: **+20%**, **+60%** e **+160%** dizem que no pior futuro o dinheiro aportado rendeu 20%, no do meio 60% e no melhor 160%. Uma estratégia com pior futuro muito baixo e melhor futuro muito alto é uma aposta; uma com os três valores próximos é previsível. Nota, razão e faixa de 95% de cada configuração do catálogo vêm da mesma conta, com 100 futuros de 5 anos.
