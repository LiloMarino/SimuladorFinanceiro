"""O que as telas mostram das opções e dos contratos futuros, montado a partir da mesa."""

from __future__ import annotations

from datetime import date
from decimal import ROUND_CEILING, ROUND_FLOOR, Decimal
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
    HeldSeriesDTO,
    OptionExpiryDTO,
    OptionOrderDTO,
    OptionPositionDTO,
    OptionPreviewDTO,
    OptionSeriesDTO,
    OptionSeriesPageDTO,
    OutcomeKind,
    PayoffDTO,
    PayoffOutcomeDTO,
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

# As pontas do vencimento ficam à mesma distância de hoje, em múltiplos do passo, e passam
# do preço combinado e do empate com folga de metade da distância deles
_END_STEP = Decimal("0.05")
_END_MINIMUM = Decimal("0.10")
_END_SLACK = Decimal("1.5")
# Finais a menos disso um do outro, em relação ao preço de hoje, são o mesmo
_SAME_PRICE = Decimal("0.005")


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
        margin_cut=closed.margin_cut,
    )


# =========================
# Resultado no vencimento
# =========================


def _break_even(kind: OptionKind, strike: Decimal, entry: Decimal) -> Decimal | None:
    """O preço da ação no vencimento em que a opção sozinha não dá lucro nem prejuízo."""
    price = cents(strike + _sign(kind) * entry)
    return price if price > 0 else None


def _option_max_loss(
    kind: OptionKind, strike: Decimal, quantity: Decimal, entry: Decimal
) -> Decimal | None:
    """`quantity` com sinal; nula quando a perda não tem limite."""
    if quantity > 0:
        loss = entry * quantity
    elif kind is OptionKind.PUT:
        loss = (strike - entry) * -quantity
    else:
        return None
    return _money(max(loss, ZERO))


def _shares_max_loss(
    spot: Decimal,
    strike: Decimal,
    quantity: Decimal,
    entry: Decimal,
) -> Decimal:
    """A perda da opção junto com tantas ações quantas ela tem, contadas de hoje."""
    worst = spot + entry - strike if quantity > 0 else spot - entry
    return _money(max(worst * abs(quantity), ZERO))


def _ends(spot: Decimal, levels: list[Decimal]) -> tuple[Decimal, Decimal]:
    """Os preços das pontas, simétricos em volta do de hoje."""
    farthest = max((abs(level - spot) for level in levels), default=ZERO) / spot
    steps = (farthest * _END_SLACK / _END_STEP).to_integral_value(ROUND_CEILING)
    distance = max(steps * _END_STEP, _END_MINIMUM)
    low = max(spot * (1 - distance), ZERO)
    high = spot * (1 + distance)
    return low.quantize(CENT, ROUND_FLOOR), high.quantize(CENT, ROUND_CEILING)


def _payoff(
    spot: Decimal,
    kind: OptionKind,
    strike: Decimal,
    quantity: Decimal,
    entry: Decimal,
    *,
    shares: Decimal | None,
    max_loss: Decimal | None,
    break_even: Decimal | None,
) -> PayoffDTO:
    """`quantity` com sinal; `shares` são as ações que entram na conta, quando entram."""

    def outcome(name: OutcomeKind, price: Decimal) -> PayoffOutcomeDTO:
        option = _money(_intrinsic(kind, price, strike) * quantity)
        premium = _money(-entry * quantity)
        stock = None if shares is None else _money((price - spot) * shares)
        return PayoffOutcomeDTO(
            kind=name,
            price=price,
            change=_rounded(price / spot - 1) or ZERO,
            option=option,
            premium=premium,
            shares=stock,
            result=option + premium + (stock or ZERO),
        )

    levels = [cents(level) for level in (strike, break_even) if level is not None]
    low, high = _ends(spot, levels)
    middle: list[tuple[OutcomeKind, Decimal]] = []
    # Na ordem de prioridade: quando dois preços se confundem, fica o primeiro
    candidates: tuple[tuple[OutcomeKind, Decimal | None], ...] = (
        ("break_even", break_even),
        ("strike", strike),
        ("today", spot),
    )
    for name, level in candidates:
        if level is not None and all(
            abs(level - other) >= spot * _SAME_PRICE for _, other in middle
        ):
            middle.append((name, cents(level)))
    ends: list[tuple[OutcomeKind, Decimal]] = [("fall", low), ("rise", high)]

    return PayoffDTO(
        outcomes=[
            outcome(name, price)
            for name, price in sorted([*ends, *middle], key=lambda item: item[1])
        ],
        line=[
            PayoffPointDTO(price=price, result=outcome("today", price).result)
            for price in sorted({low, high, *(p for p in levels if low < p < high)})
        ],
        max_loss=max_loss,
        break_even=break_even,
    )


def option_payoff(
    spot: Decimal,
    kind: OptionKind,
    strike: Decimal,
    quantity: Decimal,
    entry: Decimal,
) -> PayoffDTO:
    """A opção sozinha; `quantity` com sinal e `entry` o preço de entrada por opção."""
    return _payoff(
        spot,
        kind,
        strike,
        quantity,
        entry,
        shares=None,
        max_loss=_option_max_loss(kind, strike, quantity, entry),
        break_even=_break_even(kind, strike, entry),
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
    with_option = _payoff(
        spot,
        kind,
        strike,
        quantity,
        entry,
        shares=shares,
        max_loss=_shares_max_loss(spot, strike, quantity, entry),
        break_even=cents(spot + entry if quantity > 0 else spot - entry),
    )
    low, high = with_option.line[0].price, with_option.line[-1].price
    return SharesPayoffDTO(
        shares=shares,
        with_option=with_option,
        shares_only=[
            PayoffPointDTO(price=price, result=_money((price - spot) * shares))
            for price in (low, high)
        ],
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


def unprotected_shares(desk: DerivativesDesk, client_id: UUID, ticker: str) -> Decimal:
    """As ações à vista que nenhuma opção de venda comprada da conta protege."""
    shares, _ = desk.shares(client_id, ticker)
    bought = sum(
        (
            state.quantity
            for key, state in desk.book(client_id).positions.items()
            if key.ticker == ticker
            and key.kind is OptionKind.PUT
            and state.quantity > 0
        ),
        ZERO,
    )
    return max(shares - bought, ZERO)


def series_page(
    desk: DerivativesDesk, client_id: UUID, ticker: str, pinned: Decimal | None = None
) -> OptionSeriesPageDTO:
    """
    As séries da ação hoje, com as que a conta tem e saíram da tabela. O preço combinado
    `pinned`, que está na tela do jogador, entra nos vencimentos que já o listaram.
    """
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
        today = series.strikes(spot)
        for expiry in market.option_expiries():
            listed = today
            if (
                pinned is not None
                and all(pinned != strike for _, strike in today)
                and market.listed(ticker, expiry, pinned)
            ):
                strike = pinned.quantize(CENT)
                listed = [*today, (required(_rounded(strike / spot - 1)), strike)]
            for distance, strike in listed:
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
        unprotected_shares=unprotected_shares(desk, client_id, ticker),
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

    payoff = with_shares = held_series = None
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
        if plan.opening:
            opened = plan.sign * plan.opening
            # As contas do vencimento partem do preço de hoje que a tela mostra
            quoted = cents(spot)
            payoff = option_payoff(quoted, order.kind, order.strike, opened, price)
            shares, _ = desk.shares(client_id, order.ticker)
            protects = opened > 0 and order.kind is OptionKind.PUT
            covers = opened < 0 and order.kind is OptionKind.CALL and covered_after > 0
            if (
                protects
                and unprotected_shares(desk, client_id, order.ticker) >= plan.opening
            ) or (covers and shares >= abs(after)):
                with_shares = shares_payoff(
                    quoted, order.kind, order.strike, opened, price
                )
            if held * opened > 0:
                entry = (required(state).cost + price * opened) / after
                together = (protects or covers) and shares >= abs(after)
                held_series = HeldSeriesDTO(
                    quantity=abs(held),
                    max_loss=_option_max_loss(order.kind, order.strike, after, entry),
                    max_loss_with_shares=_shares_max_loss(
                        quoted, order.strike, after, entry
                    )
                    if together
                    else None,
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
        held_series=held_series,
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


def bearable_move(
    available: Decimal,
    guarantee: Decimal,
    pending: Decimal,
    value: Decimal,
    *,
    long: bool,
) -> Decimal:
    """
    A fração que o preço anda contra o contrato até o acerto do dia e a garantia refeita
    passarem do dinheiro dele. Cada 1% tira 1% do valor da posição (`value`) e muda a
    garantia pedida em MARGIN_SHARE disso: diminui na comprada, que perde na queda, e
    aumenta na vendida, que perde na alta. O dinheiro é o `available` (caixa e renda fixa
    que o jogo venderia), a garantia já presa e o que falta acertar (`pending`).
    """
    share = contracts.MARGIN_SHARE
    slack = available + guarantee + pending - share * value
    per_unit = value * (1 - share if long else 1 + share)
    return max(slack / per_unit, ZERO).quantize(Decimal("0.0001"), ROUND_FLOOR)


def _bearable_move(
    desk: DerivativesDesk, client_id: UUID, plan: TradePlan, after: Decimal
) -> Decimal | None:
    """A conta olha só este contrato, ao preço de hoje; as outras posições ficam de fora."""
    if not after or plan.mid <= 0 or plan.refusal is not None:
        return None
    engine = desk._engine
    # O preço já acertado da posição que fica: o do que sobra da antiga e o do que a ordem abre
    mark = plan.price * plan.sign * plan.opening
    if plan.state:
        held = abs(plan.state.quantity)
        mark += plan.state.mark * (held - plan.closing) / held
    return bearable_move(
        engine.coverable_cash(client_id) - engine.get_cash(client_id) + plan.cash_after,
        plan.guarantee_after,
        (plan.mid * after - mark) * plan.key.multiplier,
        plan.mid * plan.key.multiplier * abs(after),
        long=after > 0,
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
        bearable_move=_bearable_move(desk, client_id, plan, after),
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
    # As ações de cada ativo ainda sem proteção, repartidas entre as opções de venda
    # compradas na ordem do vencimento e do preço combinado
    unprotected: dict[str, Decimal] = {}
    for key, state in sorted(
        book.positions.items(),
        key=lambda item: (item[0].expiry, item[0].strike or ZERO),
    ):
        price = market.mid_price(key, desk._last_price(state))
        value = desk.position_value(state, price)
        total_value += value
        left = business_days_between(market.today, key.expiry)
        if key.contract is None:
            ticker = required(key.ticker)
            protected = ZERO
            if key.kind is OptionKind.PUT and state.quantity > 0:
                bare = unprotected.get(ticker, desk.shares(client_id, ticker)[0])
                protected = min(bare, state.quantity)
                unprotected[ticker] = bare - protected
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
                    protected_shares=protected,
                    spot=market.spot(ticker) or ZERO,
                    entry_price=state.entry_price,
                    price=price,
                    value=value,
                    result=_money(value - state.cost),
                    break_even=_break_even(
                        required(key.kind), required(key.strike), state.entry_price
                    ),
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
