from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from decimal import ROUND_DOWN, ROUND_HALF_EVEN, Decimal

from backend.core.dto.strategy import (
    AllocationItemDTO,
    AllocationViewDTO,
    RankingViewDTO,
    StrategyParamValue,
)
from backend.core.enum import (
    StrategyGroup,
    StrategyKey,
    StrategyParamKind,
    StrategyView,
)
from backend.core.money import CENT, round_cents
from backend.core.utils import format_money, format_percent_one_decimal, format_quantity
from backend.features.strategy.allocation import Item, distribute, whole_shares
from backend.features.strategy.base_strategy import (
    BaseStrategy,
    ParamSpec,
    param_fraction,
    param_int,
    param_targets,
)
from backend.features.strategy.buy_and_hold import DEFAULT_ASSET
from backend.features.strategy.context import StrategyContext
from backend.features.strategy.leverage import financed_debt, risk_budget
from backend.features.strategy.liquidity import liquid_offer, redeem_liquid

ZERO = Decimal(0)
TENTH = Decimal("0.1")
HUNDRED = Decimal(100)
# Abaixo disto uma movimentação não vale uma ordem
MIN_MOVE = Decimal(1)

TARGETS_KEY = "targets"
MAX_DEVIATION_KEY = "max_deviation"
MAX_IMBALANCE_KEY = "max_imbalance"
CASH_THRESHOLD_KEY = "cash_threshold"
FIXED_INCOME_LABEL = "Renda fixa"


@dataclass(frozen=True)
class _Position:
    """
    Um item da carteira da estratégia: o valor de hoje, a parte que ela não mexe e a meta
    como fração da carteira. `ticker` é nulo na renda fixa de liquidez diária.
    """

    ticker: str | None
    value: Decimal
    floor: Decimal
    target: Decimal

    @property
    def label(self) -> str:
        return self.ticker or FIXED_INCOME_LABEL


@dataclass(frozen=True)
class _Portfolio:
    """Os alvos de ações, na ordem da lista, e a renda fixa por último."""

    positions: list[_Position]

    @property
    def total(self) -> Decimal:
        return sum((p.value for p in self.positions), ZERO)

    def share(self, position: _Position) -> Decimal:
        """Fração do item na carteira; zero sem nada investido."""
        return position.value / self.total if self.total > 0 else ZERO

    def deviation(self, position: _Position) -> Decimal:
        return self.share(position) - position.target

    def imbalance_squared(self) -> Decimal:
        """A soma dos quadrados dos desvios de todos os itens, a renda fixa incluída."""
        return sum((self.deviation(p) ** 2 for p in self.positions), ZERO)

    @property
    def fixed(self) -> _Position:
        return self.positions[-1]

    @property
    def stocks(self) -> list[_Position]:
        return self.positions[:-1]


@dataclass(frozen=True)
class _Order:
    """
    Uma compra ou aplicação já calculada, à espera do motivo com que sai. `amount` é o
    que ela planeja gastar (cotas inteiras vezes o preço, ou o valor aplicado) e `target` diz
    onde ("em BOVA11", "no CDB Liquidez"), para a frase da divisão do caixa.
    """

    target: str
    amount: Decimal
    action: str
    submit: Callable[[str], None]


class TargetRebalance(BaseStrategy):
    """
    Mantém a carteira nas metas escolhidas para cada ativo de renda variável, com a renda
    fixa de liquidez diária no que sobra até 100%. Todo dia confere o desvio de cada item
    e o desbalanceamento da carteira toda contra os limites: se um deles estoura, vende e
    resgata o que passou da meta e compra o que ficou abaixo; dentro deles, o caixa parado
    que chega ao valor escolhido é aplicado de uma vez, dividido entre todos os itens o
    mais perto possível das metas, sem vender nada.
    """

    key = StrategyKey.TARGET_REBALANCE
    name = "Rebalanceamento por meta"
    bot_names = ("Equilibrista", "Mestre da Meta", "Balanceado")
    summary = "Volta às metas escolhidas quando a carteira sai delas."
    description = (
        "Mantém uma meta para cada ação ou ETF da lista, e a renda fixa de liquidez "
        "diária fica com o que sobra até 100%. Quando um item passa do desvio máximo, "
        "ou a carteira toda passa do desbalanceamento máximo, vende o que está acima e "
        "compra o que está abaixo para voltar às metas; dentro dos limites, o caixa "
        "parado é aplicado quando passa do valor escolhido, dividido entre os itens o "
        "mais perto possível das metas."
    )
    group = StrategyGroup.REFERENCE
    supports_leverage = True
    view_kind = StrategyView.ALLOCATION
    term_hint = (
        "Rebalancear é voltar às metas que você escolheu. p.p. é a diferença entre "
        "dois percentuais: 66% em um item contra a meta de 60% são 6 p.p. acima. O "
        "desbalanceamento junta os desvios de todos os itens num número só (a raiz da "
        "soma dos quadrados): desvios de +4, +3 e -5 p.p. dão √(16+9+25) ≈ 7,1 p.p. "
        "Perto de zero, a carteira está nas metas; acima do limite escolhido, ela "
        "inteira volta a elas. Dentro dos limites, o caixa parado só vira ordem quando "
        "passa do valor escolhido: aí ele é aplicado de uma vez, dividido entre os "
        "itens o mais perto das metas."
    )
    params = (
        ParamSpec(
            key=TARGETS_KEY,
            label="Alvos",
            kind=StrategyParamKind.TARGETS,
            default=[{"ticker": DEFAULT_ASSET, "target_pct": 60}],
            min=1,
            max=100,
            unit="%",
            hint=(
                "As ações ou ETFs que a estratégia compra e vende, cada um com a sua meta "
                "em % da carteira; a renda fixa de liquidez diária fica com o que sobra "
                "até 100%. Para uma classe inteira (FII, por exemplo), escolha um FII ou "
                "um ETF dela. Com BOVA11 em 40%, um FII em 20% e outra ação em 10%, a "
                "renda fixa fica com 30%. As ações fora da lista não entram na conta. O "
                "padrão é 60% no BOVA11; se a partida não tem o BOVA11, o padrão é a "
                "ação mais negociada dela."
            ),
        ),
        ParamSpec(
            key=MAX_DEVIATION_KEY,
            label="Desvio máximo de um item",
            kind=StrategyParamKind.INT,
            default=5,
            min=1,
            max=20,
            unit="p.p.",
            hint=(
                "Quanto um item (uma ação da lista ou a renda fixa) pode se afastar da "
                "meta antes de a carteira inteira voltar a ela. Com meta de 60% e limite "
                "de 5 p.p., ela age quando o item passa de 65% ou cai de 55%. Quanto "
                "menor, mais ordens (e mais custo)."
            ),
        ),
        ParamSpec(
            key=MAX_IMBALANCE_KEY,
            label="Desbalanceamento máximo",
            kind=StrategyParamKind.INT,
            default=8,
            min=1,
            max=30,
            unit="p.p.",
            hint=(
                "Junta os desvios de todos os itens, a renda fixa incluída, num número "
                "só: a raiz da soma dos quadrados. Desvios de +4, +3 e -5 p.p. dão "
                "√(16+9+25) ≈ 7,1 p.p., mesmo que nenhum passe do desvio máximo de 5. "
                "Passou do limite, a carteira inteira volta às metas: com limite 8 esse "
                "exemplo fica quieto, com 7 ela age. Quanto menor, mais ordens (e mais "
                "custo)."
            ),
        ),
        ParamSpec(
            key=CASH_THRESHOLD_KEY,
            label="Aplicar o caixa quando passar de",
            kind=StrategyParamKind.INT,
            default=1000,
            min=1,
            max=1_000_000,
            unit="R$",
            hint=(
                "Dentro dos limites, o caixa parado fica quieto até chegar a este valor; "
                "aí é aplicado de uma vez, dividido entre todos os itens o mais perto "
                "possível das metas, e vira uma ordem para cada item. Item cuja parte "
                "não paga nem 1 cota espera no caixa para a próxima vez. Com R$ 1.000, "
                "um caixa de R$ 400 espera e um de R$ 1.230 é aplicado. Quando um limite "
                "estoura, a carteira volta às metas com todo o caixa, seja qual for o "
                "valor. Quanto menor, mais ordens (e mais custo)."
            ),
        ),
    )

    def next(self, ctx: StrategyContext, params: dict[str, StrategyParamValue]) -> None:
        portfolio = _portfolio(ctx, params)
        # O motivo de voltar às metas; nulo dentro dos limites, onde só o caixa se move
        reason = _breach(portfolio, params) if portfolio.total > 0 else None
        if reason is None and ctx.cash < Decimal(param_int(params, CASH_THRESHOLD_KEY)):
            return

        # Fora dos limites a carteira volta às metas com venda e resgate; dentro deles
        # nenhum item desce do valor de hoje
        values = distribute(
            [
                Item(
                    value=p.value,
                    target=p.target,
                    floor=p.floor if reason is not None else p.value,
                )
                for p in portfolio.positions
            ],
            ctx.cash,
        )
        moves = {
            p.label: new - p.value
            for p, new in zip(portfolio.positions, values, strict=True)
        }

        # Cada ordem conta com o caixa que as anteriores deixam: o resgate e as vendas
        # entram antes das compras, e a mais abaixo da meta compra primeiro
        available = ctx.cash
        fixed_move = moves[portfolio.fixed.label]
        stocks = portfolio.stocks
        if reason is not None:
            if fixed_move <= -MIN_MOVE:
                available += redeem_liquid(ctx, -fixed_move, reason)
            for position in stocks:
                if moves[position.label] < 0:
                    available += _sell(ctx, position, moves[position.label], reason)

        # As ordens ficam calculadas antes de sair: a aplicação do caixa leva a divisão
        # inteira no motivo de todas elas
        orders: list[_Order] = []
        for position in sorted(stocks, key=portfolio.deviation):
            if moves[position.label] > 0:
                order = _plan_buy(ctx, position, moves[position.label], available)
                if order is not None:
                    available -= order.amount
                    orders.append(order)
        order = _plan_invest(ctx, fixed_move, available)
        if order is not None:
            orders.append(order)

        if not orders:
            return
        cash_reason = _cash_reason(orders)
        for order in orders:
            order.submit(cash_reason if reason is None else f"{reason}: {order.action}")

    def view(
        self, ctx: StrategyContext, params: dict[str, StrategyParamValue]
    ) -> RankingViewDTO | AllocationViewDTO | None:
        portfolio = _portfolio(ctx, params)

        def item(position: _Position) -> AllocationItemDTO:
            current = portfolio.share(position) * 100
            goal = position.target * 100
            return AllocationItemDTO(
                label=position.label,
                value=round_cents(position.value, ROUND_HALF_EVEN),
                current_pct=current.quantize(TENTH),
                target_pct=goal.quantize(TENTH),
                deviation_pp=(current - goal).quantize(TENTH),
            )

        # O que ela faria hoje sai da própria regra, sobre uma fila de intenções vazia
        self.next(ctx, params)
        return AllocationViewDTO(
            items=[item(p) for p in portfolio.positions],
            limit_pp=param_int(params, MAX_DEVIATION_KEY),
            imbalance_pp=(portfolio.imbalance_squared().sqrt() * 100).quantize(TENTH),
            imbalance_limit_pp=param_int(params, MAX_IMBALANCE_KEY),
            has_liquid_offer=liquid_offer(ctx) is not None,
            today=list(dict.fromkeys(intent.reason for intent in ctx.intents)),
        )


def _portfolio(
    ctx: StrategyContext, params: dict[str, StrategyParamValue]
) -> _Portfolio:
    """
    A carteira da estratégia a preço de hoje: cada alvo e a renda fixa de liquidez
    diária. O piso é o que ela não mexe: a parte do alvo presa em ordens abertas ou emprestada e os
    títulos sem liquidez diária. As ações fora da lista não entram na conta.
    """
    targets = param_targets(params, TARGETS_KEY)
    stock_values: list[tuple[Decimal, Decimal]] = []
    for target in targets:
        holding = ctx.holdings.get(target["ticker"])
        if holding is None:
            stock_values.append((ZERO, ZERO))
            continue
        quote = ctx.quotes.get(holding.ticker)
        price = Decimal(str(quote.close)) if quote else holding.avg_price
        stock_values.append(
            (price * holding.size, price * (holding.size - holding.free))
        )

    fixed_value = sum((h.current_value for h in ctx.fixed_holdings), ZERO)
    fixed_floor = sum(
        (h.current_value for h in ctx.fixed_holdings if not h.daily_liquidity), ZERO
    )
    held = sum((value for value, _ in stock_values), ZERO) + fixed_value
    fractions = _target_fractions(ctx, params, [t["target_pct"] for t in targets], held)

    positions = [
        _Position(target["ticker"], value, floor, fraction)
        for target, (value, floor), fraction in zip(
            targets, stock_values, fractions, strict=True
        )
    ]
    positions.append(
        _Position(None, fixed_value, fixed_floor, 1 - sum(fractions, ZERO))
    )
    return _Portfolio(positions)


def _target_fractions(
    ctx: StrategyContext,
    params: dict[str, StrategyParamValue],
    percents: list[int],
    held: Decimal,
) -> list[Decimal]:
    """
    A fração de cada alvo na carteira inteira. Com dívida, ela toda financia as ações e a
    renda fixa fica na meta sobre o patrimônio próprio: patrimônio de 100, dívida de 20 e
    metas de ações que somam 60% são 80 em ações e 40 em renda fixa, ou seja, 66,7% da
    carteira de 120. A dívida se divide entre os alvos na proporção das metas.
    """
    total = held + ctx.cash
    if total <= 0:
        return [Decimal(percent) / 100 for percent in percents]
    stock_share = Decimal(sum(percents)) / 100
    budget = risk_budget(stock_share, total, financed_debt(ctx, params))
    return [
        budget * (Decimal(percent) / Decimal(sum(percents))) / total
        for percent in percents
    ]


def _breach(portfolio: _Portfolio, params: dict[str, StrategyParamValue]) -> str | None:
    """
    O motivo de a carteira voltar às metas, ou nulo dentro dos limites: um item passou do
    desvio máximo (o que mais se afastou fala por todos) ou a carteira toda passou do
    desbalanceamento máximo.
    """
    item_limit = param_fraction(params, MAX_DEVIATION_KEY)
    imbalance_limit = param_fraction(params, MAX_IMBALANCE_KEY)
    worst = max(portfolio.positions, key=lambda p: abs(portfolio.deviation(p)))
    if abs(portfolio.deviation(worst)) > item_limit:
        return (
            f"{worst.label} estava em {format_percent_one_decimal(portfolio.share(worst))} "
            f"e a meta é {format_percent_one_decimal(worst.target)}"
        )
    # Compara os quadrados: a raiz só entra para mostrar o número
    if portfolio.imbalance_squared() > imbalance_limit**2:
        shown = portfolio.imbalance_squared().sqrt() * 100
        return (
            f"A carteira estava {shown.quantize(TENTH)} p.p. desbalanceada e o limite é "
            f"{imbalance_limit * 100:.0f} p.p."
        )
    return None


def _sell(
    ctx: StrategyContext, position: _Position, move: Decimal, why: str
) -> Decimal:
    """Vende o alvo até a meta, sem tocar na parte presa em ordens abertas ou emprestada; devolve o que entra no caixa."""
    ticker = position.ticker
    quote = ctx.quotes.get(ticker) if ticker else None
    holding = ctx.holdings.get(ticker) if ticker else None
    if ticker is None or quote is None or holding is None:
        return ZERO
    price = Decimal(str(quote.close))
    shares = min(
        whole_shares(move, price, fractional=quote.fractional),
        holding.free,
    )
    if shares <= 0:
        return ZERO
    ctx.sell(ticker, shares, f"{why}: vendeu {format_quantity(shares)} {ticker}")
    return price * shares


def _plan_buy(
    ctx: StrategyContext, position: _Position, move: Decimal, available: Decimal
) -> _Order | None:
    """A compra do alvo até a meta com o caixa disponível; nula quando a parte não paga 1 cota."""
    ticker = position.ticker
    quote = ctx.quotes.get(ticker) if ticker else None
    if ticker is None or quote is None:
        return None
    price = Decimal(str(quote.close))
    shares = min(
        whole_shares(move, price, fractional=quote.fractional),
        ctx.affordable(ticker, available),
    )
    if shares <= 0:
        return None
    return _Order(
        target=f"em {ticker}",
        amount=price * shares,
        action=f"comprou {format_quantity(shares)} {ticker}",
        submit=lambda reason: ctx.buy(ticker, shares, reason),
    )


def _plan_invest(
    ctx: StrategyContext, fixed_move: Decimal, available: Decimal
) -> _Order | None:
    """A aplicação na renda fixa de liquidez diária, limitada ao caixa que sobra das compras."""
    offer = liquid_offer(ctx)
    value = min(fixed_move, available).quantize(CENT, ROUND_DOWN)
    if offer is None or value < MIN_MOVE:
        return None
    return _Order(
        target=f"no {offer.name}",
        amount=value,
        action=f"aplicou {format_money(value)} em {offer.name}",
        submit=lambda reason: ctx.invest(offer.asset_uuid, value, reason),
    )


def _cash_reason(orders: list[_Order]) -> str:
    """O motivo das ordens de uma aplicação do caixa: o total e a divisão entre os itens."""
    total = sum((order.amount for order in orders), ZERO)
    parts = [f"{format_money(order.amount)} {order.target}" for order in orders]
    split = parts[0] if len(parts) == 1 else f"{', '.join(parts[:-1])} e {parts[-1]}"
    return f"Caixa de {format_money(total)} aplicado: {split}"
