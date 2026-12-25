"""O que as telas mostram das opções e dos contratos futuros, montado a partir da mesa."""

from __future__ import annotations

from collections.abc import Callable
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING
from uuid import UUID

from backend.core.dto.derivative import (
    ClosedDerivativeDTO,
    DerivativePositionsDTO,
    FundRoomDTO,
    FutureContractOrderDTO,
    FutureContractPositionDTO,
    FutureContractPreviewDTO,
    FutureContractQuoteDTO,
    FutureContractsPageDTO,
    OptionExpiryDTO,
    OptionOrderDTO,
    OptionPositionDTO,
    OptionPreviewDTO,
    OptionSeriesDTO,
    OptionSeriesPageDTO,
    PayoffDTO,
    PayoffPointDTO,
    SettlementDTO,
    SharesPayoffDTO,
)
from backend.core.enum import (
    DerivativeEventType,
    FutureContract,
    OptionKind,
    OrderAction,
)
from backend.core.money import CENT, cents
from backend.core.utils import business_days_between, required
from backend.features.derivatives import contracts, series
from backend.features.derivatives.book import (
    ZERO,
    ClosedDerivative,
    DerivativeState,
    SeriesKey,
)
from backend.features.derivatives.pricing import LOT, chance_above, former_quotes

if TYPE_CHECKING:
    from backend.features.derivatives.desk import DerivativesDesk, TradePlan

# Os passos dos preços redondos do gráfico, em cada ordem de grandeza, e a distância
# entre eles em relação ao preço da ação
_ROUND_STEPS = tuple(Decimal(v) for v in ("1", "2", "2.5", "3", "4", "5"))
_OUTCOME_SPACING = Decimal("0.1")
_OUTCOME_COUNT = 5


def _sign(kind: OptionKind) -> int:
    return 1 if kind is OptionKind.CALL else -1


def _intrinsic(kind: OptionKind, spot: Decimal, strike: Decimal) -> Decimal:
    return max(_sign(kind) * (spot - strike), ZERO)


def _money(value: Decimal) -> Decimal:
    """Em centavos, com o zero sempre sem sinal: a tela lê o sinal como ganho ou perda."""
    return cents(value) + ZERO


def closed_dto(closed: ClosedDerivative) -> ClosedDerivativeDTO:
    """A conta de um encerramento: o que se pôs, o que se recebeu e o resultado."""
    key = closed.key
    expired = closed.reason in (
        DerivativeEventType.OPTION_EXPIRY,
        DerivativeEventType.FUTURE_EXPIRY,
    )
    difference = None
    direction = 1 if closed.bought else -1
    if key.contract is None:
        unit = closed.price
        if expired:
            unit = difference = _intrinsic(
                required(key.kind), closed.price, required(key.strike)
            )
        amount = _money(unit * closed.quantity * direction)
        entry_amount = _money(-closed.entry_price * closed.quantity * direction)
    else:
        amount, entry_amount = closed.result, ZERO
    return ClosedDerivativeDTO(
        code=closed.code,
        ticker=key.ticker,
        kind=key.kind,
        contract=key.contract,
        expiry=key.expiry,
        strike=key.strike,
        closed_on=closed.closed_on,
        reason=closed.reason,
        bought=closed.bought,
        quantity=closed.quantity,
        price=closed.price,
        expired=expired,
        difference=difference,
        amount=amount,
        entry_amount=entry_amount,
        entry_price=closed.entry_price,
        result=closed.result,
    )


# =========================
# Resultado no vencimento
# =========================


def round_prices(spot: Decimal) -> list[Decimal]:
    """Cinco preços redondos da ação em volta do de hoje."""
    target = spot * _OUTCOME_SPACING
    magnitude = Decimal(1).scaleb(target.adjusted())
    step = max(
        (s * magnitude for s in _ROUND_STEPS if s * magnitude <= target),
        default=magnitude,
    )
    center = (spot / step).quantize(Decimal(1), ROUND_HALF_UP) * step
    half = _OUTCOME_COUNT // 2
    return [
        price.quantize(CENT)
        for offset in range(-half, half + 1)
        if (price := center + offset * step) >= 0
    ]


def _payoff(
    spot: Decimal,
    kinks: list[Decimal],
    result: Callable[[Decimal], Decimal],
    max_loss: Decimal | None,
    break_even: Decimal | None,
) -> PayoffDTO:
    outcomes = round_prices(spot)
    inner = [p.quantize(CENT) for p in (*kinks, break_even) if p is not None and p >= 0]
    low = min(outcomes[0], *inner) if inner else outcomes[0]
    high = max(outcomes[-1], *inner) if inner else outcomes[-1]

    def point(price: Decimal) -> PayoffPointDTO:
        return PayoffPointDTO(price=price, result=_money(result(price)))

    return PayoffDTO(
        outcomes=[point(p) for p in outcomes],
        line=[point(p) for p in sorted({low, high, *inner})],
        max_loss=None if max_loss is None else _money(max(max_loss, ZERO)),
        break_even=None if break_even is None else _money(break_even),
    )


def option_payoff(
    spot: Decimal,
    kind: OptionKind,
    strike: Decimal,
    quantity: Decimal,
    entry: Decimal,
) -> PayoffDTO:
    """A posição sozinha; `quantity` com sinal e `entry` o preço de entrada por opção."""
    if quantity > 0:
        max_loss = entry * quantity
    elif kind is OptionKind.PUT:
        max_loss = (strike - entry) * -quantity
    else:
        max_loss = None
    break_even = strike + _sign(kind) * entry
    return _payoff(
        spot,
        [strike],
        lambda price: (_intrinsic(kind, price, strike) - entry) * quantity,
        max_loss,
        break_even if break_even > 0 else None,
    )


def shares_payoff(
    spot: Decimal,
    kind: OptionKind,
    strike: Decimal,
    quantity: Decimal,
    entry: Decimal,
) -> SharesPayoffDTO:
    """
    A opção junto com as ações que ela protege (put comprada) ou que a cobrem (call
    vendida), contadas a partir do preço de hoje, ao lado das ações sozinhas.
    """
    shares = abs(quantity)
    if quantity > 0:
        max_loss = (spot + entry - strike) * shares
        break_even = spot + entry
    else:
        max_loss = (spot - entry) * shares
        break_even = spot - entry

    def with_option(price: Decimal) -> Decimal:
        option = (_intrinsic(kind, price, strike) - entry) * quantity
        return option + (price - spot) * shares

    return SharesPayoffDTO(
        shares=shares,
        with_option=_payoff(spot, [strike], with_option, max_loss, break_even),
        shares_only=_payoff(
            spot, [], lambda price: (price - spot) * shares, spot * shares, spot
        ),
    )


# =========================
# Opções
# =========================


def _series_dto(
    desk: DerivativesDesk,
    key: SeriesKey,
    spot: Decimal,
    distance: Decimal | None,
    state: DerivativeState | None,
) -> OptionSeriesDTO:
    market = desk.market
    ticker, kind, strike = (
        required(key.ticker),
        required(key.kind),
        required(key.strike),
    )
    mid = market.option_price(ticker, kind, strike, key.expiry, spot)
    sell, buy = former_quotes(mid)
    sigma = market.volatility(ticker) or ZERO
    today, rate = market.today, market.rate()

    def above(level: Decimal) -> Decimal:
        return chance_above(spot, level, today, key.expiry, rate, sigma)

    def ending_beyond(level: Decimal) -> Decimal:
        return above(level) if kind is OptionKind.CALL else 1 - above(level)

    return OptionSeriesDTO(
        code=state.code
        if state
        else series.option_code(ticker, kind, key.expiry, strike),
        kind=kind,
        expiry=key.expiry,
        strike=strike,
        distance=distance,
        distance_label=None if distance is None else series.distance_label(distance),
        price=mid,
        buy_price=buy,
        sell_price=sell,
        strike_gap=_money(strike - spot),
        exercise_chance=ending_beyond(strike),
        buy_gain_chance=ending_beyond(strike + _sign(kind) * buy),
        sell_gain_chance=1 - ending_beyond(strike + _sign(kind) * sell),
        guarantee_per_lot=_money(market.naked_guarantee(mid, spot) * LOT),
        held_quantity=state.quantity if state else ZERO,
        held_covered=state.covered if state else ZERO,
    )


def series_page(
    desk: DerivativesDesk, client_id: UUID, ticker: str
) -> OptionSeriesPageDTO:
    """As séries da ação hoje, com as que a conta tem e saíram da tabela."""
    market = desk.market
    spot = market.spot(ticker)
    refusal = desk._account_refusal(client_id, ZERO) or desk.stock_refusal(ticker)
    missing = market.missing_sessions(ticker) if market.has_options(ticker) else 0
    held = {
        key: state
        for key, state in desk.book(client_id).positions.items()
        if key.ticker == ticker
    }
    table: dict[SeriesKey, Decimal | None] = {}
    if spot is not None and refusal is None:
        for expiry in market.option_expiries():
            for distance, strike in series.strikes(spot):
                for kind in OptionKind:
                    table[SeriesKey.option(ticker, kind, expiry, strike)] = distance
    for key in held:
        table.setdefault(key, None)

    by_expiry: dict[date, list[OptionSeriesDTO]] = {}
    if spot is not None:
        for key in sorted(
            table, key=lambda k: (k.expiry, k.strike, required(k.kind).value)
        ):
            by_expiry.setdefault(key.expiry, []).append(
                _series_dto(desk, key, spot, table[key], held.get(key))
            )
    shares, free = desk.shares(client_id, ticker)
    return OptionSeriesPageDTO(
        ticker=ticker,
        refusal=refusal,
        missing_sessions=missing,
        spot=spot,
        volatility=None
        if missing or spot is None
        else _rounded(market.volatility(ticker)),
        rate=_rounded(market.rate()) or ZERO,
        lot=LOT,
        shares=shares,
        free_shares=free,
        expiries=[
            OptionExpiryDTO(
                expiry=expiry,
                sessions_left=business_days_between(market.today, expiry),
                series=listed,
            )
            for expiry, listed in by_expiry.items()
        ],
    )


def _rounded(value: Decimal | None) -> Decimal | None:
    return None if value is None else value.quantize(Decimal("0.0001"))


def _fund_room(
    desk: DerivativesDesk, client_id: UUID, plan: TradePlan
) -> FundRoomDTO | None:
    exposure = desk._engine.fund_exposure(client_id)
    if exposure is None:
        return None
    return FundRoomDTO(
        used=exposure.used + exposure.pending,
        limit=exposure.limit_amount,
        added=plan.fund_added,
    )


def option_preview(
    desk: DerivativesDesk, client_id: UUID, order: OptionOrderDTO
) -> OptionPreviewDTO:
    plan = desk.plan_option(client_id, order)
    market = desk.market
    state, spot, price = plan.state, plan.spot, plan.price
    held = state.quantity if state else ZERO
    after = held + plan.sign * order.quantity
    covered_after = (state.covered if state else ZERO) - plan.released + plan.covered
    naked_after = max(-after - covered_after, ZERO)

    # O preço de entrada da posição que fica: o médio dela, somado ao que a ordem abre
    entry = ZERO
    if after:
        if plan.opening and held * after > 0:
            entry = (required(state).cost + price * plan.sign * plan.opening) / after
        elif plan.opening:
            entry = price
        else:
            entry = required(state).entry_price

    payoff = with_shares = None
    exercise = gain = ZERO
    if spot > 0 and price > 0:
        sigma = market.volatility(order.ticker) or ZERO

        def ending_beyond(level: Decimal) -> Decimal:
            above = chance_above(
                spot, level, market.today, order.expiry, market.rate(), sigma
            )
            return above if order.kind is OptionKind.CALL else 1 - above

        exercise = ending_beyond(order.strike)
        gain = ending_beyond(order.strike + _sign(order.kind) * price)
        if order.action is OrderAction.SELL:
            gain = 1 - gain
        if after:
            payoff = option_payoff(spot, order.kind, order.strike, after, entry)
            protects = after > 0 and order.kind is OptionKind.PUT
            covers = after < 0 and order.kind is OptionKind.CALL and covered_after > 0
            shares, _ = desk.shares(client_id, order.ticker)
            if (protects or covers) and shares >= abs(after):
                with_shares = shares_payoff(
                    spot, order.kind, order.strike, after, entry
                )

    return OptionPreviewDTO(
        order=order,
        code=plan.code,
        refusal=plan.refusal,
        spot=spot,
        price=price,
        premium=plan.cash,
        closing=plan.closing,
        opening=plan.opening,
        realized_result=plan.realized,
        covered=covered_after,
        naked=naked_after,
        guarantee_change=plan.guarantee_change,
        guarantee=plan.guarantee_after,
        cash_after=plan.cash_after,
        exercise_chance=exercise,
        gain_chance=gain,
        quantity_after=after,
        payoff=payoff,
        with_shares=with_shares,
        fund_room=_fund_room(desk, client_id, plan),
    )


# =========================
# Contratos futuros
# =========================


def futures_page(desk: DerivativesDesk, client_id: UUID) -> FutureContractsPageDTO:
    """Os contratos à venda hoje, com os que a conta tem e saíram da lista."""
    market = desk.market
    held = {
        key: state
        for key, state in desk.book(client_id).positions.items()
        if key.contract is not None
    }
    quotes = []
    for contract in FutureContract:
        spot = market.future_spot(contract)
        if spot is None:
            continue
        expiries = set(market.future_expiries(contract))
        expiries |= {key.expiry for key in held if key.contract is contract}
        for expiry in sorted(expiries):
            key = SeriesKey.future(contract, expiry)
            state = held.get(key)
            price = required(market.future_price(contract, expiry))
            step = contracts.PRICE_STEPS[contract]
            value = price * key.multiplier
            quotes.append(
                FutureContractQuoteDTO(
                    contract=contract,
                    code=contracts.future_code(contract, expiry),
                    expiry=expiry,
                    sessions_left=business_days_between(market.today, expiry),
                    price=price,
                    buy_price=price + step,
                    sell_price=price - step,
                    unit_price=price / contracts.DOLLAR_QUOTE
                    if contract is FutureContract.DOLLAR
                    else None,
                    spot=spot,
                    contract_value=_money(value),
                    guarantee=_money(value * contracts.MARGIN_SHARE),
                    per_percent=_money(value / 100),
                    held_quantity=state.quantity if state else ZERO,
                )
            )
    return FutureContractsPageDTO(
        refusal=desk._account_refusal(client_id, ZERO), contracts=quotes
    )


def future_preview(
    desk: DerivativesDesk, client_id: UUID, order: FutureContractOrderDTO
) -> FutureContractPreviewDTO:
    plan = desk.plan_future(client_id, order)
    held = plan.state.quantity if plan.state else ZERO
    after = held + plan.sign * order.quantity
    one_percent = _money(plan.mid * plan.key.multiplier * after / 100)
    return FutureContractPreviewDTO(
        order=order,
        code=plan.code,
        refusal=plan.refusal,
        price=plan.price,
        spot=plan.spot,
        contract_value=_money(plan.mid * plan.key.multiplier * order.quantity),
        closing=plan.closing,
        opening=plan.opening,
        realized_result=plan.realized,
        guarantee_change=plan.guarantee_change,
        guarantee=plan.guarantee_after,
        cash_after=plan.cash_after,
        quantity_after=after,
        rise_result=one_percent,
        fall_result=-one_percent,
        fund_room=_fund_room(desk, client_id, plan),
    )


# =========================
# Posições
# =========================


def positions(desk: DerivativesDesk, client_id: UUID) -> DerivativePositionsDTO:
    """As posições abertas, as encerradas (as mais novas primeiro) e as chamadas."""
    market = desk.market
    book = desk.book(client_id)
    options: list[OptionPositionDTO] = []
    futures: list[FutureContractPositionDTO] = []
    total_value = ZERO
    for key, state in sorted(book.positions.items(), key=lambda item: item[0].expiry):
        price = market.mid_price(key, desk._last_price(state))
        value = desk.position_value(state, price)
        total_value += value
        left = business_days_between(market.today, key.expiry)
        if key.contract is None:
            ticker = required(key.ticker)
            shares, _ = desk.shares(client_id, ticker)
            protects = key.kind is OptionKind.PUT and state.quantity > 0
            options.append(
                OptionPositionDTO(
                    code=state.code,
                    ticker=ticker,
                    kind=required(key.kind),
                    expiry=key.expiry,
                    sessions_left=left,
                    strike=required(key.strike),
                    quantity=state.quantity,
                    covered=state.covered,
                    naked=state.naked if state.quantity < 0 else ZERO,
                    protected_shares=min(shares, state.quantity) if protects else ZERO,
                    spot=market.spot(ticker) or ZERO,
                    entry_price=state.entry_price,
                    price=price,
                    value=value,
                    result=_money(value - state.cost),
                    guarantee=state.guarantee,
                )
            )
        else:
            settlements = book.settlements(state)
            settled = sum((amount for _, amount in settlements), ZERO)
            futures.append(
                FutureContractPositionDTO(
                    code=state.code,
                    contract=key.contract,
                    expiry=key.expiry,
                    sessions_left=left,
                    opened_on=state.opened_on,
                    quantity=state.quantity,
                    entry_price=state.entry_price,
                    price=price,
                    spot=market.future_spot(key.contract) or ZERO,
                    value=value,
                    result=_money(settled + value),
                    guarantee=state.guarantee,
                    per_percent=_money(price * key.multiplier * state.quantity / 100),
                    settlements=[
                        SettlementDTO(session=day, value=_money(amount))
                        for day, amount in settlements
                    ],
                    settlements_total=_money(settled),
                )
            )
    return DerivativePositionsDTO(
        options=options,
        futures=futures,
        closed=[closed_dto(c) for c in reversed(book.closed)],
        calls=desk.calls(client_id),
        total_value=total_value,
        total_guarantee=desk.guarantee(client_id),
    )
