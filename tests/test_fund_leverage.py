"""A gestora que compra com margem e vende a descoberto: o limite, quem abre, o custo, a chamada e a fusão."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_CEILING, Decimal
from uuid import UUID

import pytest

from backend.core import repository
from backend.core.dto.fund import FundFeesDTO
from backend.core.dto.order import AttachedExitDTO, ExitLegDTO
from backend.core.dto.player import PlayerDTO
from backend.core.enum import (
    CashflowEventType,
    ExitLegMode,
    FundRiskType,
    OrderAction,
    PendingType,
)
from backend.core.exceptions import LeverageLimitError
from backend.core.exceptions.http_exceptions import ConflictError
from backend.core.money import CENT
from backend.core.runtime.simulation_manager import SimulationManager
from backend.core.utils import required
from backend.features.funds.fund_book import Fund
from backend.features.funds.leverage_limit import (
    MERGE_VOTING_REFUSAL,
    NO_NET_WORTH_REFUSAL,
    FundExposure,
)
from backend.features.realtime.schemas import MarginCallEventDTO
from backend.features.simulation import simulation as simulation_module
from backend.features.simulation.simulation import Simulation
from backend.features.simulation.simulation_loader import SimulationLoader
from backend.features.variable_income.entities.order import LimitOrder, MarketOrder
from tests.fakes import move_cash
from tests.test_fund_flow import open_page
from tests.test_fund_simulation import TICKER, empty_match
from tests.test_simulation_loader import started  # noqa: F401

BUY = OrderAction.BUY
SELL = OrderAction.SELL
STOCK = "BANK_A"
OTHER_STOCK = "BANK_B"
DAUGHTER = "BORE11"


@pytest.mark.parametrize(
    ("new", "refused"), [(Decimal("20000"), False), (Decimal("20000.01"), True)]
)
def test_the_limit_of_the_type_passes_exactly_and_refuses_one_cent_above(
    new: Decimal, refused: bool
):
    """Conservadora com R$ 100 mil de patrimônio prende até R$ 20 mil, somados a aberta e a pendente."""
    exposure = FundExposure(
        risk_type=FundRiskType.CONSERVATIVE,
        net_worth=Decimal(100000),
        used=Decimal(0),
        pending=Decimal(0),
        operators_share=Decimal("0.10"),
        merging=False,
    )

    assert (exposure.refusal(new) is not None) is refused


@pytest.mark.parametrize("net_worth", [Decimal(0), Decimal(-500)])
def test_the_fund_without_net_worth_says_it_has_nothing_to_pledge(net_worth: Decimal):
    exposure = FundExposure(
        risk_type=FundRiskType.MULTIMARKET,
        net_worth=net_worth,
        used=Decimal(0),
        pending=Decimal(0),
        operators_share=Decimal(0),
        merging=False,
    )

    assert exposure.block == NO_NET_WORTH_REFUSAL
    assert exposure.refusal(CENT) == NO_NET_WORTH_REFUSAL
    assert exposure.refusal(Decimal(0)) is None


@dataclass
class Match:
    sim: Simulation
    ana: PlayerDTO
    beto: PlayerDTO

    def fund(self, ticker: str = TICKER) -> Fund:
        assert self.sim._funds is not None
        return self.sim._funds.get(ticker)

    def account(self, ticker: str = TICKER) -> UUID:
        return self.fund(ticker).account.client_id

    def exposure(self, ticker: str = TICKER) -> FundExposure:
        return required(self.sim._engine.fund_exposure(self.account(ticker)))

    def found(self, ticker: str, name: str) -> None:
        """Gestora de Ana listada, com 1.000 cotas ao PL de R$ 100 mais as do formador."""
        assert self.sim._funds is not None
        fund = self.sim._funds.found(
            ticker=ticker,
            name=name,
            founder_player_id=self.ana.id,
            manager_player_id=self.ana.id,
            management_fee=Decimal("0.02"),
            performance_fee=Decimal("0.20"),
        )
        fund.account.quotas = Decimal(1000)
        move_cash(self.sim._engine, fund.account.client_id, Decimal(100000))
        self.sim._funds.open_offer(ticker, Decimal(200))
        self.sim._funds.close_offer(ticker)

    def give(self, player: PlayerDTO, quotas: Decimal, ticker: str = TICKER) -> None:
        price = Decimal(100)
        move_cash(self.sim._engine, player.client_id, price * quotas)
        self.sim._engine.broker.buy_from_fund(player.client_id, ticker, quotas, price)

    def tenth(self, ticker: str = TICKER) -> Decimal:
        """A menor quantidade inteira de cotas que dá 10% da gestora."""
        quotas = self.fund(ticker).account.quotas
        return (quotas / 10).to_integral_value(ROUND_CEILING)

    def price(self, ticker: str) -> Decimal:
        return required(self.sim._engine.estimated_price(ticker, SELL, None))

    def position(self, client_id: UUID, ticker: str) -> Decimal:
        position = self.sim._engine.broker.get_positions(client_id).get(ticker)
        return position.size if position is not None else Decimal(0)

    def market(
        self,
        client_id: UUID,
        ticker: str,
        action: OrderAction,
        size: int,
        leveraged: bool = True,
        **kwargs,
    ) -> None:
        self.sim.create_order(
            MarketOrder(
                client_id=client_id,
                ticker=ticker,
                size=Decimal(size),
                action=action,
                placed_on=self.sim._current_date,
                leveraged=leveraged,
                **kwargs,
            )
        )

    def resting_short(
        self, client_id: UUID, ticker: str, size: int, price: Decimal
    ) -> LimitOrder:
        order = LimitOrder(
            client_id=client_id,
            ticker=ticker,
            price=float(price),
            size=Decimal(size),
            action=SELL,
            placed_on=self.sim._current_date,
            leveraged=True,
        )
        self.sim.create_order(order)
        return order


def _match(*others: str) -> Match:
    """Partida com as gestoras, Ana, Beto e os de `others`, e a gestora dela já listada, sem cota
    na carteira de ninguém."""
    sim, ana = empty_match("Beto", *others)
    beto = next(
        p
        for p in repository.player.participants(sim.settings.id)
        if p.nickname == "Beto"
    )
    match = Match(sim, ana, beto)
    match.found(TICKER, "Aura")
    sim.next_tick()
    return match


def _comanage(match: Match) -> None:
    assert match.sim._funds is not None
    match.sim._funds.seat_comanager(TICKER, match.beto.id, Decimal("0.3"))


def test_the_co_manager_opens_once_the_operators_hold_ten_percent(
    started,  # noqa: F811
):
    match = _match()
    _comanage(match)
    fund = match.fund()
    match.give(match.ana, match.tenth() - 61)
    match.give(match.beto, Decimal(60))
    account = match.sim.acting_client(match.beto.client_id, fund.terms.id)
    assert account == match.account()

    with pytest.raises(LeverageLimitError, match="para alavancar são 10%"):
        match.market(account, STOCK, SELL, 10)
    assert match.position(account, STOCK) == 0

    match.give(match.beto, Decimal(1))
    match.market(account, STOCK, SELL, 10)

    assert match.position(account, STOCK) == -10
    assert match.exposure().used > 0


def test_a_pending_entry_order_counts_toward_the_limit(started):  # noqa: F811
    match = _match()
    match.give(match.ana, match.tenth())
    account, price = match.account(), match.price(STOCK)
    # Ao dobro do preço a pendente prende 80% do limite; a ordem a mercado, 40%
    size = int(match.exposure().headroom / price * Decimal("0.8"))

    resting = match.resting_short(account, STOCK, size, price * 2)
    exposure = match.exposure()
    assert exposure.used == 0 and exposure.pending > exposure.limit_amount / 2

    with pytest.raises(LeverageLimitError, match="Passa do limite"):
        match.market(account, STOCK, SELL, size)

    match.sim.cancel_order(order_id=resting.id, client_id=account)
    match.market(account, STOCK, SELL, size)
    assert match.position(account, STOCK) == -size


def test_a_pending_order_is_dropped_when_the_operators_fall_below_ten_percent(
    started,  # noqa: F811
):
    match = _match()
    quotas = match.tenth()
    match.give(match.ana, quotas)
    account, price = match.account(), match.price(STOCK)
    resting = match.resting_short(account, STOCK, 10, price * 2)
    match.sim._engine.broker.sell_to_fund(
        match.ana.client_id, TICKER, quotas, Decimal(100)
    )

    # Uma compra que leva o book inteiro até o preço da pendente
    move_cash(match.sim._engine, match.beto.client_id, Decimal(100_000_000))
    match.sim.create_order(
        LimitOrder(
            client_id=match.beto.client_id,
            ticker=STOCK,
            price=float(price * 3),
            size=Decimal(2_000_000),
            action=BUY,
            placed_on=match.sim._current_date,
        )
    )

    assert match.position(account, STOCK) == 0
    assert resting not in match.sim._engine.matching_engine.order_book.orders_of(
        account
    )


def test_the_open_operation_stays_below_ten_percent_and_reducing_always_passes(
    started,  # noqa: F811
):
    match = _match()
    quotas = match.tenth()
    match.give(match.ana, quotas)
    account = match.account()
    match.market(account, STOCK, SELL, 100)
    match.market(account, OTHER_STOCK, BUY, 100)
    match.sim._engine.broker.sell_to_fund(
        match.ana.client_id, TICKER, quotas, Decimal(100)
    )

    match.sim.next_tick()

    assert match.position(account, STOCK) == -100
    assert match.position(account, OTHER_STOCK) == 100
    with pytest.raises(LeverageLimitError):
        match.market(account, STOCK, SELL, 1)
    match.market(account, STOCK, BUY, 40, leveraged=False)
    match.market(account, STOCK, BUY, 60)
    match.market(account, OTHER_STOCK, SELL, 100)
    assert match.position(account, STOCK) == 0
    assert match.position(account, OTHER_STOCK) == 0
    assert match.exposure().used == 0


def test_the_entry_order_of_the_fund_takes_target_and_protection(
    started,  # noqa: F811
):
    match = _match()
    match.give(match.ana, match.tenth())
    exit_pair = AttachedExitDTO(
        target=ExitLegDTO(mode=ExitLegMode.PERCENT, value=10),
        protection=ExitLegDTO(mode=ExitLegMode.PERCENT, value=-10),
    )

    match.market(match.account(), STOCK, BUY, 10, attached_exit=exit_pair)

    assert match.sim._engine.matching_engine.order_book.orders_of(match.account())


def _open_both(match: Match) -> list[UUID]:
    """A mesma venda a descoberto e a mesma compra com margem na conta pessoal de Ana e na da gestora."""
    match.give(match.ana, match.tenth())
    accounts = [match.ana.client_id, match.account()]
    move_cash(match.sim._engine, match.ana.client_id, Decimal(100000))
    for account in accounts:
        match.market(account, STOCK, SELL, 100)
        match.market(account, OTHER_STOCK, BUY, 100)
    return accounts


def test_rent_interest_and_dividends_of_the_fund_equal_the_personal_account(
    started,  # noqa: F811
):
    match = _match()
    personal, account = _open_both(match)
    desk = match.sim._engine.leverage

    match.sim.next_tick()
    match.sim.next_tick()
    for client_id in (personal, account):
        desk.charge(
            client_id, STOCK, Decimal("12.34"), CashflowEventType.SHORT_DIVIDEND_PAID
        )

    for ticker in (STOCK, OTHER_STOCK):
        mine = required(desk.state(personal, ticker))
        theirs = required(desk.state(account, ticker))
        assert theirs.charges_paid == mine.charges_paid > 0
        assert theirs.dividends_paid == mine.dividends_paid
        assert (theirs.collateral, theirs.loan) == (mine.collateral, mine.loan)
    charged = sum(
        required(desk.state(account, t)).charges_paid
        + required(desk.state(account, t)).dividends_paid
        for t in (STOCK, OTHER_STOCK)
    )
    assert match.fund().terms.month_leverage_costs == -charged


def test_the_call_and_the_cut_of_the_fund_reach_every_operator(
    started,  # noqa: F811
    monkeypatch: pytest.MonkeyPatch,
):
    notices: list[tuple[UUID, object]] = []

    def record(event: str, payload: object, to: UUID | None = None) -> None:
        if event == "margin_call":
            assert to is not None
            notices.append((to, payload))

    match = _match()
    _comanage(match)
    personal, account = _open_both(match)
    desk = match.sim._engine.leverage
    for client_id in (personal, account):
        # A operação sem folga: a parte da conta fica abaixo dos 30%
        short = required(desk.state(client_id, STOCK))
        short.collateral = match.price(STOCK) * 100 + CENT
        margin = required(desk.state(client_id, OTHER_STOCK))
        margin.loan = match.price(OTHER_STOCK) * 100

    def margin_refs(player: PlayerDTO) -> set[str]:
        return {
            item.key.removeprefix(f"{PendingType.MARGIN_CALL.value}:")
            for item in match.sim.get_pending(player)
            if item.type is PendingType.MARGIN_CALL
        }

    fund_id = match.fund().terms.id
    of_fund = {f"{STOCK}:{fund_id}", f"{OTHER_STOCK}:{fund_id}"}
    assert margin_refs(match.ana) == {STOCK, OTHER_STOCK} | of_fund
    assert margin_refs(match.beto) == of_fund

    monkeypatch.setattr(simulation_module, "notify", record)
    match.sim.next_tick()

    assert match.position(personal, STOCK) == match.position(account, STOCK) == 0
    assert match.position(account, OTHER_STOCK) == 0
    events = [(to, MarginCallEventDTO.model_validate(data)) for to, data in notices]
    of_the_fund = [to for to, event in events if event.account is not None]
    assert sorted(of_the_fund) == sorted([match.ana.client_id, match.beto.client_id])
    [mine] = [event for _, event in events if event.account is None]
    theirs = next(event for _, event in events if event.account is not None)
    assert [c.ticker for c in theirs.cuts] == [c.ticker for c in mine.cuts]
    assert len(theirs.cuts) == 2


def test_the_merge_waits_for_the_operations_of_both_funds_and_the_vote_blocks_new_ones(
    started,  # noqa: F811
):
    match = _match()
    match.found(DAUGHTER, "Boreal")
    match.give(match.ana, match.tenth())
    match.give(match.ana, match.tenth(DAUGHTER), DAUGHTER)
    assert match.sim._funds is not None
    book = match.sim._funds
    mother_id = match.fund().terms.id
    daughter_id = match.fund(DAUGHTER).terms.id

    for ticker in (TICKER, DAUGHTER):
        account = match.account(ticker)
        resting = match.resting_short(account, STOCK, 10, match.price(STOCK) * 2)
        with pytest.raises(ConflictError):
            book.propose_merge(mother_id, daughter_id, match.ana)
        match.sim.cancel_order(order_id=resting.id, client_id=account)

        match.market(account, STOCK, SELL, 10)
        with pytest.raises(ConflictError):
            book.propose_merge(mother_id, daughter_id, match.ana)
        match.market(account, STOCK, BUY, 10, leveraged=False)

    book.propose_merge(mother_id, daughter_id, match.ana)

    for ticker in (TICKER, DAUGHTER):
        with pytest.raises(LeverageLimitError, match=MERGE_VOTING_REFUSAL):
            match.market(match.account(ticker), STOCK, SELL, 10)


def test_resuming_the_match_keeps_the_type_the_operations_and_the_costs(
    started,  # noqa: F811
):
    match = _match()
    match.give(match.ana, match.tenth())
    assert match.sim._funds is not None
    fund = match.fund()
    fund.terms = fund.terms.model_copy(update={"risk_type": FundRiskType.MULTIMARKET})
    match.sim._funds.market.save(fund)
    match.market(match.account(), STOCK, SELL, 100)
    match.sim.next_tick()
    used = match.exposure().used
    costs = match.fund().terms.month_leverage_costs
    summary = required(repository.simulation.get_simulation(match.sim.settings.id))

    SimulationManager.clear_simulation()
    SimulationLoader.load(summary)

    resumed = Match(
        required(SimulationManager.get_active_simulation()), match.ana, match.beto
    )
    assert resumed.fund().terms.risk_type is FundRiskType.MULTIMARKET
    assert resumed.exposure().used == used > 0
    # A retomada já processa o pregão seguinte, que cobra mais um dia de aluguel
    assert resumed.fund().terms.month_leverage_costs < costs < 0


def test_half_a_cent_above_the_room_refuses_with_the_reason(started):  # noqa: F811
    """Com R$ 10,00 de espaço, a unidade a R$ 20,01 prende R$ 10,005: não cabe e a recusa diz o limite."""
    match = _match()
    engine, account = match.sim._engine, match.account()
    exposure = FundExposure(
        risk_type=FundRiskType.CONSERVATIVE,
        net_worth=Decimal(50),
        used=Decimal(0),
        pending=Decimal(0),
        operators_share=Decimal(1),
        merging=False,
    )
    engine.use_fund_exposure(lambda client_id, skip=None: exposure)

    def order() -> MarketOrder:
        return MarketOrder(
            client_id=account,
            ticker=STOCK,
            size=Decimal(5),
            action=BUY,
            placed_on=match.sim._current_date,
            leveraged=True,
        )

    with pytest.raises(LeverageLimitError, match="Passa do limite"):
        engine.broker.fund_room(order(), 20.01)
    with pytest.raises(LeverageLimitError, match="Passa do limite"):
        engine._cap_max_to_fund(order(), Decimal("20.01"))

    assert engine.broker.fund_room(order(), 20.0) == 1
    capped = order()
    engine._cap_max_to_fund(capped, Decimal(20))
    assert capped.size == 1


def _debts(fees: FundFeesDTO) -> Decimal:
    return fees.payable + fees.loan_debt + fees.margin_loan + fees.short_obligation


def test_the_holdings_less_the_four_debts_are_the_net_worth(started):  # noqa: F811
    match = _match()
    match.give(match.ana, match.tenth())
    account, fund_id = match.account(), match.fund().terms.id
    plain = open_page(match.sim, match.ana, fund_id)
    assert [c.asset_class for c in plain.composition] == [
        "cash",
        "stocks",
        "fixed_income",
        "treasury",
    ]

    match.market(account, STOCK, SELL, 100)
    match.market(account, OTHER_STOCK, BUY, 100)
    match.sim.next_tick()

    page = open_page(match.sim, match.ana, fund_id)
    held = {c.asset_class: c.value for c in page.composition}
    assert held["collateral"] == match.sim._engine.leverage.collateral_cash(account) > 0
    assert page.fees.margin_loan > 0 and page.fees.short_obligation > 0
    assert sum(held.values()) - _debts(page.fees) == page.leverage.net_worth
    assert [
        p.ticker for p in required(page.positions) if p.asset_class == "stocks"
    ] == [OTHER_STOCK]


def test_a_pending_order_moves_the_cash_without_moving_the_net_worth(
    started,  # noqa: F811
):
    """A ordem limitada separa o dinheiro da compra: a carteira mostra a reserva numa linha
    própria, e o valor da cota é o mesmo antes, durante e depois da espera."""
    match = _match()
    match.give(match.ana, match.tenth())
    account, fund_id = match.account(), match.fund().terms.id
    before = open_page(match.sim, match.ana, fund_id)
    order = LimitOrder(
        client_id=account,
        ticker=STOCK,
        price=float(match.price(STOCK) / 2),
        size=Decimal(10),
        action=BUY,
        placed_on=match.sim._current_date,
    )
    match.sim.create_order(order)

    waiting = open_page(match.sim, match.ana, fund_id)
    held = {c.asset_class: c.value for c in waiting.composition}
    assert held["reserved"] == order.reserved_cash > 0
    assert held["cash"] == match.sim._engine.get_cash(account)
    assert sum(held.values()) - _debts(waiting.fees) == waiting.leverage.net_worth
    assert waiting.leverage.net_worth == before.leverage.net_worth
    assert waiting.nav == before.nav

    match.sim.cancel_order(order_id=order.id, client_id=account)
    after = open_page(match.sim, match.ana, fund_id)
    assert "reserved" not in {c.asset_class for c in after.composition}
    assert after.nav == before.nav


def test_the_report_keeps_the_collateral_and_the_debts_of_its_last_session(
    started,  # noqa: F811
):
    match = _match()
    match.give(match.ana, match.tenth())
    account, fund_id = match.account(), match.fund().terms.id
    match.market(account, STOCK, SELL, 100)
    match.market(account, OTHER_STOCK, BUY, 100)
    month = match.sim._current_date.replace(day=1)

    # Anda até a virada, guardando a página do último pregão do mês
    last, day = open_page(match.sim, match.ana, fund_id), match.sim._current_date
    while match.sim._current_date.replace(day=1) == month:
        last, day = (
            open_page(match.sim, match.ana, fund_id),
            match.sim._current_date,
        )
        match.sim.next_tick()
    match.market(account, STOCK, BUY, 100)
    match.market(account, OTHER_STOCK, SELL, 100)
    assert match.sim._engine.leverage.collateral_cash(account) == 0

    report = match.sim.get_fund_report(fund_id, month).report

    assert report.day == day
    held: dict[str, Decimal] = {}
    for position in report.positions:
        held[position.asset_class] = (
            held.get(position.asset_class, Decimal(0)) + position.value
        )
        assert position.value >= 0 and position.fraction >= 0
    live = {c.asset_class: c.value for c in last.composition}
    assert held == {key: value for key, value in live.items() if value}
    assert report.margin_loan == last.fees.margin_loan > 0
    assert report.short_obligation == last.fees.short_obligation > 0
    assert report.fee_payable == last.fees.payable
    assert (
        sum(held.values())
        - report.fee_payable
        - report.margin_loan
        - report.short_obligation
        == last.leverage.net_worth
    )
