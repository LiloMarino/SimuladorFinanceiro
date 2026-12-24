# Escrevendo uma estratégia

Como acrescentar ao app uma estratégia de investimento própria: a classe base, o que ela recebe a cada dia, como declarar nome e parâmetros e onde registrá-la. Quem prefere não mexer no código do app pode jogar como um bot, escrito em qualquer linguagem, pelas rotas HTTP e pelo Socket.IO que a própria interface usa: veja [Bot pela API](../como-usar/bot-pela-api.md).

---

## Visão geral

Uma estratégia é uma **classe sem estado**: a cada dia da partida o motor cria uma instância nova, entrega o **contexto** do jogador (caixa, posições, cotações, histórico) e a estratégia responde enfileirando **intenções** de compra, venda ou aplicação. Depois que `next` termina, o motor executa as intenções em nome do jogador, pelas mesmas chamadas que a interface faz.

O modo automático, os bots do lobby e o backtest usam exatamente esta interface. Uma estratégia escrita uma vez aparece nos três.

```mermaid
flowchart LR
    A[Dia da partida] --> B[Motor monta o contexto]
    B --> C["Estratégia.next(ctx, params)"]
    C --> D[Fila de intenções]
    D --> E[Motor executa e registra]
```

---

## Anatomia da classe

Toda estratégia herda de `BaseStrategy` ([base_strategy.py](https://github.com/LiloMarino/SimuladorFinanceiro/blob/main/backend/features/strategy/base_strategy.py)) e declara seus dados como atributos de classe:

| Atributo | O que é |
| --- | --- |
| `key` | Identificador estável, em inglês (`moving_average_cross`). É o que fica gravado na partida salva; trocá-lo desliga a estratégia de quem já a usava. |
| `name` | Nome mostrado na página de Estratégias. |
| `summary` | Uma frase para a lista. |
| `description` | Explicação da regra para o detalhe da estratégia. |
| `group` | `StrategyGroup.REFERENCE` (régua para comparar, como "comprar e segurar") ou `StrategyGroup.TACTIC` (regra que tenta ganhar do mercado). |
| `params` | Tupla de `ParamSpec`: os parâmetros que o jogador ajusta na tela. |
| `view_kind` | O bloco do detalhe: `SIGNAL` (gráfico de um ativo), `RANKING`, `ALLOCATION`, `THERMOMETER` ou `NONE`. |
| `term_hint` | Explicação, em português claro e com um exemplo numérico, do termo técnico que a regra usa. |
| `bot_names` | Nomes sugeridos para um bot que joga esta estratégia. |

### Parâmetros

Cada parâmetro é um `ParamSpec` com `key`, `label`, `kind`, `hint` (a dica da tela), `default`, `min`, `max` e `unit`. O `kind` define o campo da tela:

| `StrategyParamKind` | Valor | Exemplo |
| --- | --- | --- |
| `INT` | Número inteiro dentro de `min` e `max`; a `unit` aparece no campo (`R$` vira prefixo e os textos escrevem o número como dinheiro) | Média curta: 50 dias; aplicar o caixa quando passar de R$ 1.000 |
| `PERCENT` | Inteiro dentro de `min` e `max`, mostrado com `%` | Parte do caixa por compra: 20% |
| `BOOLEAN` | Ligado ou desligado, mostrado como interruptor | Alavancar |
| `CHOICE` | Uma entre `options` (valor, nome, resumo e dica de cada uma), mostrada como lista de opções; `enabled_by` e `enabled_when` ligam outros parâmetros a opções dela | Como escolher as ações |
| `TICKER` | Uma ação da partida | Ativo que recebe o caixa |
| `TICKERS` | Lista de ações (até 30) | Ações que a estratégia opera |
| `TARGETS` | Lista de alvos `{target_pct, kind?, ticker?, rule?, count?}`: cada alvo com a meta em % inteira (dentro de `min` e `max`, a soma até 100). Sem `kind` o alvo é uma ação e leva `ticker`; os tipos estão em [Rebalanceamento por meta](#rebalanceamento-por-meta-os-alvos) | Alvos do rebalanceamento por meta |

`TICKER`, `TICKERS` e `TARGETS` não têm padrão fixo: o catálogo ([catalog.py](https://github.com/LiloMarino/SimuladorFinanceiro/blob/main/backend/features/strategy/catalog.py)) calcula o padrão para a partida ao ligar. Em `TICKERS` são as 10 ações de maior volume financeiro dos últimos 60 pregões; em `TICKER`, o `default` é o ativo preferido e cede à ação mais negociada quando a partida não o tem; em `TARGETS`, cada ação preferida que a partida não tem cede, com a meta dela, à ação mais negociada que a lista ainda não usa.

#### Regra que escolhe as ações

Média móvel, IFR, Bandas de Bollinger, Termômetro do mercado, rompimento por volume e momentum não guardam uma lista fixa: a chave `asset_rule` (um `CHOICE`) diz como a lista nasce e `asset_count` (3 a 15 ações, padrão 10) diz o tamanho. As regras olham ações e cotas de gestoras; fundos imobiliários, ETFs, BDRs e cripto entram apenas pela Lista própria:

| `asset_rule` | O que escolhe |
| --- | --- |
| `most_traded` (padrão) | Maior volume financeiro médio (fechamento vezes quantidade) dos últimos 60 pregões |
| `top_return` | Maior alta nos últimos 252 pregões; ação com menos de um ano de histórico fica fora |
| `low_volatility` | Menor oscilação diária (desvio-padrão dos retornos) nos últimos 252 pregões; menos de um ano de histórico fica fora |
| `top_dividends` | Maior provento dos últimos 12 meses sobre o preço de hoje; quem não pagou fica fora, e a lista pode ter menos ações que o tamanho |
| `one_per_sector` | A mais negociada de cada setor |
| `custom` | A lista do parâmetro `tickers`, sem reavaliação, aceitando qualquer ativo |

As cotas entram pela chave `include_fund_quotas` (`BOOLEAN`, ligada por padrão), que a Dividendos e o Rebalanceamento por meta também declaram. O `AssetRanking` é o mesmo para todos e mede ações e cotas; o que depende da conta (a opção, a liquidez contra a posição que a estratégia abriria e a cota que a conta já tem) é filtrado por `account_list` ([asset_rule.py](https://github.com/LiloMarino/SimuladorFinanceiro/blob/main/backend/features/strategy/asset_rule.py)). Por isso cada estratégia passa a `asset_list` a posição que abriria num ativo novo. O parâmetro é marcado com `funds_only`: a falta dele vale o padrão, o catálogo o omite em sala sem as Gestoras, no backtest e na conta de gestora, e a busca de configurações prontas não o sorteia.

A série de preço da cota e da estatal fundada ganha uma vela a cada pregão (`PriceHistory.add`), e o calendário das estratégias é lido por um ativo que não é cota (`StrategyContext.previous_session`), porque a vela da cota do dia só existe no fechamento.

Empates saem pelo código da ação. A lista é refeita no primeiro pregão de cada mês só com dados até o pregão anterior, e a ação que sai da lista é vendida pela via normal das ordens do bot (com taxas e imposto). O ranking de cada regra é calculado uma vez por mês por partida (`AssetRanking`) e compartilhado por todos os automáticos. Comprar e segurar usa as mesmas regras com `asset_count` de 1 a 15 ações (padrão 1, que é a escolhida uma vez no primeiro pregão): as N primeiras da lista do primeiro mês comprando em partes iguais, a cada pregão pondo o caixa na que está abaixo da parte, até o fim; nele a opção `custom` é o parâmetro `asset`. Parâmetros gravados sem `asset_count` abrem com 1 ação. Parâmetros gravados sem `asset_rule` mas com `tickers` (ou `asset`) abrem como `custom`, com as mesmas ações.

Os parâmetros com que o jogador liga uma estratégia ficam salvos no perfil (`strategy_params`, gravado também por `PUT /api/settings/strategy-params/{key}`) e abrem o formulário dela nas próximas partidas; o padrão completa o que não foi salvo, e as ações salvas que a partida não tem saem da lista com um aviso. Uma estratégia gravada antes de um parâmetro existir retoma a partida, e abre na tela, com o padrão dele (`StrategyRunner._resume` e `mine` completam pelo `catalog.with_defaults`).

### Métodos

| Método | Para que serve |
| --- | --- |
| `validate(params, known_tickers)` | Devolve os erros por campo, em português; vazio quando os parâmetros valem. A versão da base confere tipo e faixa de cada `ParamSpec`. |
| `needed_days(params)` | Quantos pregões de histórico a estratégia pede para ter sinal. |
| `next(ctx, params)` | Decide o dia: lê o contexto e enfileira intenções. É onde a estratégia opera. |
| `signal(history, params)` | Desenha, para um ativo, as linhas e os marcadores de compra e venda do gráfico do detalhe. Nulo quando o histórico não basta. |
| `view(ctx, params)` | Monta o ranking, a alocação ou o termômetro do jogador hoje (para `RANKING`, `ALLOCATION` e `THERMOMETER`). |

Para ler os parâmetros dentro de `next`, use `param_int`, `param_ticker` e `param_tickers`: elas devolvem o valor já com o tipo certo.

---

## O contexto do dia

`next` recebe um `StrategyContext` ([context.py](https://github.com/LiloMarino/SimuladorFinanceiro/blob/main/backend/features/strategy/context.py)): um retrato do dia em dados simples, montado da memória do motor, sem acesso ao banco.

| Campo | O que traz |
| --- | --- |
| `date` | O dia da partida. |
| `cash` | Caixa disponível. Saldo negativo (cheque especial) conta como zero. Com empréstimos, já vem sem as parcelas que vencem nos próximos 30 dias. |
| `gross_cash`, `installments_due` | O saldo da conta sem desconto e as parcelas que vencem nos próximos 30 dias: `cash` é `gross_cash` menos `installments_due`, com piso zero. |
| `debt`, `grade`, `loans` | A dívida total, a nota de crédito e os empréstimos em aberto (os mesmos `LoanDTO` da tela de Crédito). |
| `offer` | A oferta de crédito do dia (`CreditOfferDTO`): taxa, teto e se há oferta. Calculada só quando a estratégia a lê. |
| `networth` | O patrimônio líquido: ativos menos a dívida. Calculado só quando a estratégia o lê. |
| `holdings` | Posições em ações por ticker: `size`, `reserved` (parte presa em ordens abertas) e `avg_price`. |
| `fixed_holdings` | Títulos de renda fixa do jogador, com o valor atual e, quando há liquidez diária, o líquido que o resgate de hoje mandaria ao caixa. |
| `fixed_offers` | Ofertas de renda fixa do dia, com a taxa real. |
| `quotes` | Cotação do dia por ticker: fechamento, volume, setor e segmento. |
| `indicators` | CDI, Selic e IPCA do dia, como taxa anual (`0.149` é 14,9% ao ano). |
| `open_orders` | Ordens abertas do jogador. |
| `history(ticker, days)` | Os últimos `days` pregões do ativo até hoje, em OHLCV (abertura, máxima, mínima, fechamento e volume), do mais antigo ao mais novo, como `DataFrame` do pandas. |

As ações enfileiram intenções, e o segundo argumento é sempre o `reason`, a frase em português que aparece na coluna "Por quê" do registro da estratégia:

| Chamada | Intenção |
| --- | --- |
| `ctx.buy(ticker, quantity, reason, limit=None)` | Compra. Sem `limit`, a ordem é a mercado. |
| `ctx.sell(ticker, quantity, reason, limit=None)` | Venda. |
| `ctx.cancel(order_id, reason)` | Cancela uma ordem aberta. |
| `ctx.invest(asset_uuid, value, reason)` | Aplica `value` em uma oferta de renda fixa. |
| `ctx.redeem(asset_uuid, value, reason)` | Resgata de um título com liquidez diária; `value` é o líquido que a estratégia quer no caixa. |
| `ctx.take_loan(amount, term_months, reason)` | Toma um empréstimo comum, pela oferta do dia. |
| `ctx.prepay_loan(loan_id, amount, reason, mode=SHORTEN_TERM)` | Amortiza parte do empréstimo; o modo padrão é o da tela. |
| `ctx.payoff_loan(loan_id, reason)` | Quita o empréstimo, com multa e mora se houver atraso. |
| `ctx.pay_overdue(loan_id, reason)` | Paga as parcelas em atraso do empréstimo. |

As intenções só são executadas depois que `next` termina, então `ctx.cash` e `ctx.holdings` não mudam durante a chamada. Uma estratégia que compra mais de um ativo no mesmo dia desconta ela mesma do caixa que calculou. O mercado ou o caixa pode recusar uma intenção (falta de saldo ou de liquidez, por exemplo): ela vira uma linha "Recusada" no registro, com o motivo, e as demais seguem.

As operações de crédito passam pelas mesmas regras da tela de Crédito (nota, teto, prazo) e cada uma vira uma linha do registro com o `reason`. O valor fica em `price` e `quantity` fica nula; o juro (`annual_rate`) e o prazo (`term_months`) vão na contratação, e o número do empréstimo (`loan_number`) na amortização, na quitação e no pagamento do atraso. Os três ficam em `params` da linha e chegam à tela como campos próprios. As parcelas que o motor cobra sozinho não entram no registro.

---

## Alavancagem

Uma estratégia declara `supports_leverage = True` quando a regra dela continua valendo com dinheiro emprestado: comprar e segurar, rebalanceamento, cruzamento de médias, RSI, Bandas de Bollinger, Termômetro do mercado, rompimento de volume, momentum de 12 meses, dividendos, estatais e cotas de fundos. Ela recebe da base dois parâmetros: **Alavancar** (`leverage`, tipo `BOOLEAN`, desligado por padrão) e **Dívida-alvo** (`target_debt`, em % do patrimônio, de 5 a 50, padrão 20, habilitado só com Alavancar ligado). O catálogo expõe `supports_leverage`, e na conta da gestora a estratégia não toma crédito.

Com Alavancar ligado, o motor roda a política comum de [leverage.py](https://github.com/LiloMarino/SimuladorFinanceiro/blob/main/backend/features/strategy/leverage.py) antes de montar o contexto que a estratégia lê. A estratégia já vê o caixa e a dívida atualizados e não precisa conhecer a política:

- **Toma** quando o Ibovespa fecha 2% acima da média dos últimos 200 pregões, até a dívida-alvo, limitada pelo teto da nota e pela oferta, em 60 parcelas. Uma banda de 20% da meta e um valor mínimo evitam tomar e devolver por diferenças pequenas.
- **Sai** quando o Ibovespa fecha 2% abaixo da média: vende ações na mesma fração de cada uma até cobrir a dívida e quita os empréstimos.
- **Amortiza** com o caixa parado, do empréstimo de maior taxa ao de menor, e quita quando o caixa cobre o saldo.
- **Paga o atraso** quando há caixa.
- **Cobre as parcelas** quando o saldo da conta não alcança as parcelas dos próximos 30 dias mais o atraso em aberto: vende ações na mesma fração de cada uma, só pela diferença. O atraso se paga na rodada seguinte, com o caixa que a venda deixa.

Entre os 2% acima e os 2% abaixo da média vale o regime do último pregão que fechou fora dessa faixa, comparado com a média daquele pregão. O regime sai só do histórico do Ibovespa (`is_uptrend` olha até 250 pregões além da média), sem estado gravado na partida: salvar e reabrir dá o mesmo resultado. Sem nenhum fechamento fora da faixa nesse prazo, não há alta.

Uma estratégia que divide a carteira entre risco e renda fixa trata a dívida como dinheiro da parte de risco: `risk_budget` calcula a parte de risco como a meta sobre o patrimônio próprio mais toda a dívida. Com patrimônio de 100, dívida de 20 e meta de 60% em ações, são 80 em ações e 40 em renda fixa.

---

## Exemplo comentado: cruzamento de médias

A estratégia "Cruzamento de médias 50/200" ([moving_average.py](https://github.com/LiloMarino/SimuladorFinanceiro/blob/main/backend/features/strategy/moving_average.py)) usa quase tudo o que a base oferece, por isso serve de modelo. A ideia: a **média móvel** é o preço médio dos últimos N pregões. Com o fechamento em R$ 32 e a média de 50 dias em R$ 31, o preço está acima da tendência recente. Quando a média **curta** (50 dias) passa por cima da **longa** (200 dias), a alta recente ficou mais forte que a tendência de fundo: sinal de compra. Quando passa por baixo, sinal de venda.

### Declaração

```python
class MovingAverageCross(BaseStrategy):
    key = "moving_average_cross"          # identificador gravado na partida
    name = "Cruzamento de médias 50/200"  # nome na página de Estratégias
    bot_names = ("O Grafista", "Cruza-Média", "Linha do Tempo")
    summary = "Compra quando a média curta passa a longa."
    description = (
        "Compra quando a média curta passa a longa para cima; vende tudo daquele "
        "ativo quando cruza para baixo."
    )
    group = StrategyGroup.TACTIC          # tenta ganhar do mercado
    view_kind = StrategyView.SIGNAL       # o detalhe mostra o gráfico do sinal
    term_hint = (
        "Média móvel é o preço médio dos últimos N pregões. Ex.: a média de 50 dias a "
        "R$ 32 cruzando para cima a de 200 dias a R$ 31 mostra que a alta recente "
        "ficou mais forte que a tendência longa: sinal de compra."
    )
```

### Parâmetros

```python
    params = (
        ParamSpec(
            key="short_window",
            label="Média curta",
            kind=StrategyParamKind.INT,
            default=50, min=5, max=100, unit="dias",
            hint="Média dos preços de fechamento dos últimos dias. ...",
        ),
        ParamSpec(
            key="long_window",
            label="Média longa",
            kind=StrategyParamKind.INT,
            default=200, min=50, max=400, unit="dias",
            hint="Média de mais dias, que mostra a tendência de fundo. ...",
        ),
        ParamSpec(
            key="cash_pct",
            label="Quanto do caixa por compra",
            kind=StrategyParamKind.PERCENT,
            default=20, min=5, max=100, unit="%",
            hint="Parte do caixa disponível que cada compra usa. ...",
        ),
        ParamSpec(
            key="tickers",
            label="Ações que ela opera",
            kind=StrategyParamKind.TICKERS,   # sem default: o catálogo calcula
            hint="A estratégia só compra e vende estas ações. ...",
        ),
    )
```

Os quatro `ParamSpec` viram os quatro campos da tela, na ordem da tupla. O `hint` de cada um explica o parâmetro com um exemplo numérico (o `hint` da média curta, no código, traz o exemplo completo).

### Validação

```python
    @classmethod
    def validate(
        cls, params: dict[str, StrategyParamValue], known_tickers: set[str]
    ) -> dict[str, str]:
        # Tipo e faixa de cada parâmetro já vêm checados pela base
        errors = super().validate(params, known_tickers)
        short, long_ = params.get("short_window"), params.get("long_window")
        # A regra entre campos só vale quando os dois são números válidos
        if (
            "short_window" not in errors
            and "long_window" not in errors
            and isinstance(short, int)
            and isinstance(long_, int)
            and long_ <= short
        ):
            errors["long_window"] = "A média longa precisa ser maior que a curta."
        return errors
```

A faixa de cada campo sozinho a base já confere. A regra que envolve dois campos ("a longa é maior que a curta") é da estratégia: chama `super().validate`, soma o erro ao campo certo e devolve. A mensagem aparece embaixo do campo na tela.

### Histórico necessário

```python
    @classmethod
    def needed_days(cls, params: dict[str, StrategyParamValue]) -> int:
        # A média longa de hoje e a de ontem
        return _windows(params)[1] + 1
```

Para saber que a média curta *cruzou* a longa hoje, é preciso comparar com ontem: a média longa de 200 dias de hoje e a de ontem pedem 201 pregões.

### A decisão do dia

```python
    def next(self, ctx: StrategyContext, params: dict[str, StrategyParamValue]) -> None:
        short, long_ = _windows(params)
        percent = Decimal(param_int(params, "cash_pct"))
        tickers = param_tickers(params, "tickers")

        # Cada compra parte do caixa que sobrou das anteriores do dia
        cash = ctx.cash
        for ticker in tickers:
            frame = ctx.history(ticker, long_ + 1)
            quote = ctx.quotes.get(ticker)
            # Ativo sem histórico suficiente ou sem cotação hoje fica de fora
            if len(frame) < long_ + 1 or quote is None:
                continue

            _, _, up, down = _crossings(_close(frame), short, long_)
            if up.iloc[-1]:
                # Cruzou para cima hoje: compra com a fração do caixa
                price = Decimal(str(quote.close))
                quantity = int(cash * percent / 100 // price)
                if quantity > 0:
                    ctx.buy(
                        ticker,
                        quantity,
                        f"A média de {short} dias cruzou a de {long_} para cima",
                    )
                    # `ctx.cash` não muda durante o `next`: o desconto é local
                    cash -= price * quantity
            elif down.iloc[-1]:
                # Cruzou para baixo hoje: vende o que não está preso em ordens abertas
                holding = ctx.holdings.get(ticker)
                free = holding.size - holding.reserved if holding else 0
                if free > 0:
                    ctx.sell(
                        ticker,
                        free,
                        f"A média de {short} dias cruzou a de {long_} para baixo",
                    )
```

Passo a passo:

1. Lê os parâmetros já com o tipo certo. `percent` vira `Decimal`, o tipo do dinheiro no contexto.
2. Para cada ação, pede `long_ + 1` pregões ao contexto e confere se vieram todos; sem isso a média longa não existe.
3. `_crossings` calcula as duas médias e marca os dias de cruzamento. O cruzamento *para cima* é o dia em que a diferença (curta menos longa) estava em zero ou abaixo ontem e ficou positiva hoje. `iloc[-1]` olha só o último dia, hoje.
4. Na compra, a quantidade é inteira e arredonda para baixo. Exemplo: R$ 10.000 de caixa, 20% por compra e preço de R$ 32 dão R$ 2.000 ÷ R$ 32 = 62 ações. Se a ação cruzou e dá menos de uma ação, nada é enfileirado.
5. Na venda, só o que está livre: a parte da posição presa em ordens abertas (`reserved`) não pode ser vendida de novo.
6. Cada intenção leva um `reason` que diz por que a ordem existe; é o que o jogador lê no registro.

### O gráfico (`signal`)

`signal(history, params)` recebe o histórico de um ativo e devolve as linhas (preço, média curta, média longa) e os marcadores de compra e venda nos dias de cruzamento, limitados a `CHART_DAYS` (cerca de um ano de pregões). A tela chama esse método sem estar com a estratégia ligada, a cada mudança de parâmetro, para redesenhar o gráfico antes de salvar. Veja o corpo completo no [arquivo da estratégia](https://github.com/LiloMarino/SimuladorFinanceiro/blob/main/backend/features/strategy/moving_average.py).

### A menor estratégia possível

Para começar do mínimo, [buy_and_hold.py](https://github.com/LiloMarino/SimuladorFinanceiro/blob/main/backend/features/strategy/buy_and_hold.py) ("Comprar e segurar") tem um parâmetro, um `next` curto e um `signal` que só desenha o preço.

---

## Bandas de Bollinger, Termômetro e Dividendos

Três estratégias do catálogo que servem de molde para as que combinam indicadores ou revisam uma lista:

| Estratégia | Chave | Regra | Parâmetros |
| --- | --- | --- | --- |
| Bandas de Bollinger ([bollinger.py](https://github.com/LiloMarino/SimuladorFinanceiro/blob/main/backend/features/strategy/bollinger.py)) | `bollinger` | Compra no dia em que o fechamento cruza para baixo da banda inferior; vende toda a posição livre no dia em que cruza para cima da superior | `window` (10 a 60 pregões, padrão 20), `width` (10 a 30 décimos de desvio, padrão 20, ou seja, 2,0), `cash_pct`, regra de escolha das ações |
| Termômetro do mercado ([market_thermometer.py](https://github.com/LiloMarino/SimuladorFinanceiro/blob/main/backend/features/strategy/market_thermometer.py)) | `market_thermometer` | Quatro votos contínuos de -1 a +1 (IFR 14, preço contra a média de 200 dias, Bollinger 20/2 e MACD 12/26/9) e a nota é a média. Compra no dia em que a nota passa do limite de compra e vende tudo no dia em que cai abaixo do de venda; ação com menos de 200 pregões não vota | `buy_limit` (0 a 100 centésimos, padrão 30), `sell_limit` (-100 a 0, padrão -30), `cash_pct`, regra de escolha das ações |
| Dividendos ([dividends.py](https://github.com/LiloMarino/SimuladorFinanceiro/blob/main/backend/features/strategy/dividends.py)) | `dividends` | Mantém, em partes iguais, as `count` ações da lista `top_dividends` do mês da revisão; entre revisões o caixa dos proventos compra a de menor peso | `count` (3 a 10, padrão 5), `review` (`semiannual` ou `annual`, padrão `annual`, contada de `ctx.started_on`) |

O Termômetro é o único com `view_kind = THERMOMETER`: `view` devolve um `ThermometerViewDTO` (a nota, os quatro votos, o veredito e se a posição está aberta, por ação) e o front mostra a tabela. O limite de venda é o único parâmetro inteiro que aceita valor negativo. Os indicadores em fluxo (`BollingerBands`, `StreamingMacd`, `SeededEma`) ficam em [streaming.py](https://github.com/LiloMarino/SimuladorFinanceiro/blob/main/backend/features/technical_analysis/streaming.py), com teste que compara cada um, dia a dia, ao cálculo em lote de `indicators.py`.

---

## Renda fixa

A Renda fixa ([fixed_income.py](https://github.com/LiloMarino/SimuladorFinanceiro/blob/main/backend/features/strategy/fixed_income.py), chave `fixed_income`) é do grupo Referência e é a régua das rodadas de muitos futuros. Todo pregão com caixa parado acima de `MIN_INVESTMENT`, aplica o caixa inteiro numa oferta sem teto por jogador (`player_cap is None`) do indexador escolhido:

| Parâmetro | Valores | Escolhe |
| --- | --- | --- |
| `indexer` | `cdi` (padrão), `selic` (o Tesouro Selic), `ipca`, `prefixed` | O indexador da oferta |
| `term` | `any` (padrão), `daily`, `1`, `2`, `3`, `5`, `10`, `20` | `any`: a maior taxa depois do IR (empate: uuid); `daily`: só `daily_liquidity`, a maior taxa; N anos: o vencimento mais perto de hoje mais N anos (empate: vencimento, depois a maior taxa depois do IR, depois uuid) |

Só o CDI tem título de liquidez diária; `selic`, `ipca` e `prefixed` com `daily` não têm oferta nenhuma, e a validação recusa a combinação no campo `term`. Qualquer vencimento em anos tem sempre oferta do mesmo indexador (a de vencimento mais perto).

Com os padrões o resultado é o de aplicar 100% do CDI, e parâmetros `{}` abrem nos padrões. Sem oferta que sirva, o caixa fica parado; título que vence devolve o dinheiro ao caixa e o bot reaplica no pregão seguinte. `chosen_offer` é a função que a escolhe.

---

## Rebalanceamento por meta: os alvos

O rebalanceamento por meta ([rebalance.py](https://github.com/LiloMarino/SimuladorFinanceiro/blob/main/backend/features/strategy/rebalance.py), chave `target_rebalance`) mantém uma meta para cada alvo da lista, e a renda fixa de liquidez diária fica com o que sobra até 100%. O `kind` de cada alvo (`TargetKind`) escolhe o instrumento; o alvo gravado sem `kind` é uma ação, e o `extra="forbid"` do `AssetTargetDTO` recusa campo fora do tipo.

| `kind` | Campos | Compra e vende |
| --- | --- | --- |
| `stock` (ou ausente) | `ticker` | A ação |
| `rule_stocks` | `rule`, `count` (3 a 15; a Lista própria fica de fora) | Em partes iguais, as ações da lista do mês da regra (`ctx.ranking`); a que sai da lista é vendida na reavaliação. No máximo um alvo desse tipo |
| `daily_cdi` | só a meta | O CDB de liquidez diária; soma a meta à renda fixa que sobra |
| `treasury_selic`, `treasury_prefixed`, `treasury_ipca` | só a meta | Compra o título do indexador de vencimento mais longo do dia; a posição soma todos os títulos do indexador e a venda sai dos de vencimento mais curto primeiro |
| `dollar_account` | só a meta | A oferta `FED_FUNDS`; a compra aplica `meta / (1 - fx_iof_rate)` para o IOF do câmbio não tirar a posição da meta |

Regras que valem para todos os tipos:

- Instrumento ausente (sem Tesouro à venda, sem conta em dólar, regra sem lista no primeiro mês): a meta dele fica na renda fixa de liquidez diária até o instrumento aparecer.
- `max_deviation`, `max_imbalance` e `cash_threshold` contam todas as posições. O piso de cada posição é o que está preso: ações em ordem aberta ou emprestadas e títulos que só saem no vencimento.
- Com Alavancar ligado, a dívida financia só a renda variável (ação e ações pela regra); o Tesouro, a conta em dólar e a renda fixa ficam na meta sobre o patrimônio próprio.
- A validação recusa, com mensagem em português, tipo desconhecido, ticker em alvo que não é de ação, `rule`/`count` fora das ações pela regra, mais de um alvo do mesmo tipo (as ações podem se repetir como alvos diferentes, cada ticker uma vez) e soma acima de 100%.
- O parâmetro `targets` expõe ao front os tipos em `options` (nome, resumo e dica de cada um), e `rule_param` e `count_param` descrevem a regra e o tamanho da lista dos alvos de ações pela regra.

---

## Registrar a estratégia

Importe a classe e acrescente-a à tupla de `STRATEGIES` em [registry.py](https://github.com/LiloMarino/SimuladorFinanceiro/blob/main/backend/features/strategy/registry.py):

```python
STRATEGIES: dict[str, type[BaseStrategy]] = {
    strategy.key: strategy
    for strategy in (
        BuyAndHold,
        FixedIncome,
        TargetRebalance,
        MovingAverageCross,   # a ordem da tupla é a ordem da lista
        # ...
        MinhaEstrategia,
    )
}
```

É só isso. A página de Estratégias, a escolha de bots no lobby e o backtest leem o mesmo `STRATEGIES`, e o frontend não tem lista própria. A partida salva a `key` e os parâmetros de cada jogador: estratégia nova só acrescenta valor ao enum `strategy_key` (uma migração que dá `ALTER TYPE ... ADD VALUE`), e trocar o nome de uma chave pede migração que a renomeie no enum e nos JSON que a guardam (as rodadas de muitos futuros). `StrategyKey._missing_` lê a chave antiga de arquivo exportado.

---

## Testando

Uma estratégia é testada sem banco nem partida: monta-se um contexto e confere-se a fila de intenções. Os modelos estão em [test_strategy_buy_and_hold.py](https://github.com/LiloMarino/SimuladorFinanceiro/blob/main/tests/test_strategy_buy_and_hold.py), com os auxiliares `closes` (monta um histórico de fechamentos) e `context` (monta o contexto do dia) de `tests/strategy_helpers.py`:

```python
def test_puts_the_idle_cash_in_whole_shares_of_the_asset():
    ctx = context(cash="1050", history={"AAA": closes([100.0, 100.0, 30.0])})

    BuyAndHold().next(ctx, {"asset": "AAA"})

    [intent] = ctx.intents
    assert intent.action is StrategyAction.BUY
    # R$ 1.050 a R$ 30: 35 cotas, arredondando para baixo
    assert intent.quantity == 35
```

Os testes de [test_strategy_leverage.py](https://github.com/LiloMarino/SimuladorFinanceiro/blob/main/tests/test_strategy_leverage.py) cobrem a política sobre contextos montados com `context(debt=..., loans=..., credit_offer=..., networth=...)`, e os de [test_strategy_credit.py](https://github.com/LiloMarino/SimuladorFinanceiro/blob/main/tests/test_strategy_credit.py) mostram as operações de crédito, a recusa e a reserva de parcelas dentro de uma partida.

Os testes de [test_strategy_engine.py](https://github.com/LiloMarino/SimuladorFinanceiro/blob/main/tests/test_strategy_engine.py) mostram a estratégia dentro de uma partida: modo, erro, recusa e retomada. Antes de commitar, rode `pnpm run check` na raiz.

---

## Limites

- **Uma exceção em `next` devolve o jogador ao manual.** O motor cancela as ordens abertas dele, grava o erro com o traceback no registro da estratégia (em "Detalhes técnicos", na página de Estratégias) e avisa o jogador. O dia segue para os demais. Para não cair, prefira `return` a lançar quando falta um dado (cotação ausente, histórico curto).
- **O estado interno não volta na retomada.** Como a instância é nova a cada dia, nada guardado em `self` sobrevive ao dia seguinte, e uma partida retomada recomeça só com a `key`, os parâmetros e o dia em que a estratégia foi ligada. A estratégia deriva o que precisa do contexto e do histórico (`ctx.history`), como o cruzamento de médias, que recalcula as médias a cada dia.
- **Uma estratégia por jogador.** Com o automático ligado, a boleta fica travada: para operar à mão, o jogador volta ao manual.
- **As ordens seguem as regras da boleta.** Liquidez e saldo valem como numa ordem feita à mão.
