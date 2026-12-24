# As fixtures do livro vêm do módulo dos testes dele e entram como parâmetro de cada teste
# ruff: noqa: F401, F811
from __future__ import annotations

from collections.abc import Mapping
from datetime import date
from decimal import Decimal

import pytest

from backend.core.dto.fund import FundDistributionDTO
from backend.core.enum import OrderAction
from backend.core.utils import next_business_day
from backend.features.funds.fund_book import FundBook
from backend.features.funds.investor_pool import InvestorPool, split_pool
from backend.features.variable_income.entities.order import MarketOrder
from tests.test_fund_book import (
    BUYER,
    MANAGER,
    MANAGER_USER,
    TICKER,
    TODAY,
    MemoryFunds,
    Setup,
    _setup,
    isolated,
    memory,
)
from tests.test_fund_estimate import NO_BOTS, estimator
from tests.test_fund_issuance import (
    ANA,
    CARLA,
    ENDS_ON,
    NAV,
    ROBOT,
    _announce_with_photo,
    _flat_performance,
    _issuable,
    _run_sessions,
)
from tests.test_fund_takeover_offer import _run_window, _takeover

SECOND = "BETA11"


def _pool(invested: Mapping[int, Decimal], economy: str = "0") -> InvestorPool:
    """O bolso de R$ 2 para cada real de `invested`, com o PIB mais o IPCA em `economy`."""
    return InvestorPool(1, lambda: invested, lambda day: Decimal(economy))


def _with_free(setup: Setup, free: int) -> InvestorPool:
    """Liga à partida um bolso com `free` reais livres."""
    pool = _pool({1: Decimal(free) / 2} if free else {})
    setup.book._investor_pool = pool
    return pool


def _until_closed(setup: Setup) -> None:
    """Os pregões até a emissão aberta fechar."""
    fund = setup.book.get(TICKER)
    while fund.issuance is not None:
        day = next_business_day(setup.engine.current_date)
        setup.tick(day)
        setup.book.on_close(day)


# =========================
# O bolso
# =========================


def test_the_pool_holds_two_reais_for_each_real_invested_by_people_and_bots(
    memory: MemoryFunds,
):
    """O aporte mensal de uma pessoa e de um bot entra pela diferença; um mês de saldo negativo também."""
    invested = {ANA.id: Decimal(10000), ROBOT.id: Decimal(10000)}
    pool = _pool(invested)
    assert pool.total == 40000

    invested[ANA.id] += 500
    invested[ROBOT.id] += 500
    assert pool.total == 42000
    pool.settle()

    invested[ANA.id] -= 100
    assert pool.total == 41800


def test_who_leaves_the_match_keeps_counting(memory: MemoryFunds):
    invested = {ANA.id: Decimal(10000), ROBOT.id: Decimal(10000)}
    pool = _pool(invested)
    pool.settle()

    del invested[ANA.id]

    assert pool.total == 40000


def test_reading_the_pool_saves_nothing(memory: MemoryFunds):
    pool = _pool({ANA.id: Decimal(10000)})

    assert (pool.total, pool.free) == (20000, 20000)
    assert memory.pools == {}


@pytest.mark.parametrize(
    ("economy", "monthly"),
    [
        ("-0.04", "0"),
        ("0", "0"),
        ("0.06", "0.005"),
        ("0.15", "0.0125"),
        ("0.40", "0.0125"),
    ],
)
def test_the_month_grows_the_pool_by_a_twelfth_of_the_economy_between_zero_and_15_percent(
    memory: MemoryFunds, economy: str, monthly: str
):
    pool = _pool({ANA.id: Decimal(60000)}, economy)
    pool.settle()

    pool.close_month(TODAY)

    assert pool.total == 120000 * (1 + Decimal(monthly))


def test_what_was_invested_in_the_month_does_not_grow(memory: MemoryFunds):
    invested = {ANA.id: Decimal(60000)}
    pool = _pool(invested, "0.12")
    pool.settle()

    invested[ANA.id] += 1000
    pool.close_month(TODAY)

    # 1% sobre os R$ 120 mil que já estavam, mais os R$ 2 mil do mês
    assert pool.total == 123200


def test_the_pool_covers_what_it_can_and_never_reads_below_zero(memory: MemoryFunds):
    invested = {ANA.id: Decimal(5000)}
    pool = _pool(invested)
    pool.spend(Decimal(9000))

    invested[ANA.id] = Decimal(4000)

    assert pool.total == 8000
    assert pool.free == 0


def test_claims_of_the_same_day_split_the_money_by_the_value_of_each():
    price = Decimal(100)

    assert split_pool(
        Decimal(15000), [(Decimal(100), price), (Decimal(200), price)]
    ) == [50, 100]
    assert split_pool(
        Decimal(30000), [(Decimal(100), price), (Decimal(200), price)]
    ) == [100, 200]
    assert split_pool(Decimal(0), [(Decimal(100), price)]) == [0]
    # Cotas inteiras, para baixo
    assert split_pool(Decimal(299), [(Decimal(10), price)]) == [2]


# =========================
# A oferta de abertura
# =========================


def test_the_opening_offer_uses_the_pool(memory: MemoryFunds):
    pool = _pool({ANA.id: Decimal(10000)})
    setup = _setup(memory, investor_pool=pool)

    setup.book.open_offer(TICKER, Decimal(200))

    account = setup.book.get(TICKER).account
    assert account.maker_quotas == 120
    assert (pool.total, pool.free) == (20000, 8000)


@pytest.mark.parametrize(("invested", "bought"), [(2500, 50), (0, 0)])
def test_the_opening_offer_opens_with_what_the_maker_cannot_pay_still_for_sale(
    memory: MemoryFunds, invested: int, bought: int
):
    pool = _pool({ANA.id: Decimal(invested)})
    setup = _setup(memory, investor_pool=pool)

    setup.book.open_offer(TICKER, Decimal(200))

    fund = setup.book.get(TICKER)
    assert fund.listed
    assert fund.account.offer_remaining == 200
    assert fund.account.maker_quotas == bought
    assert setup.engine.cash[fund.account.client_id] == 100000 + NAV * bought
    assert fund.nav == NAV
    assert pool.free == 0


def test_the_screen_says_how_big_the_opening_offer_the_pool_covers(
    memory: MemoryFunds,
):
    setup = _setup(memory, investor_pool=_pool({ANA.id: Decimal(6000)}))

    money = setup.book.investor_money(setup.book.get(TICKER))

    assert money is not None
    # R$ 12 mil pagam 120 cotas do formador: 10% de um total de até 1.209
    assert (money.total, money.free, money.offer_quotas_covered) == (12000, 12000, 209)


def test_without_the_limit_the_screen_shows_no_pool(memory: MemoryFunds):
    setup = _setup(memory)

    assert setup.book.investor_money(setup.book.get(TICKER)) is None


# =========================
# A sobra da emissão
# =========================


@pytest.mark.parametrize(("free", "bought"), [(20000, 90), (5050, 50), (0, 0)])
def test_the_maker_buys_of_the_leftover_only_what_the_pool_covers(
    memory: MemoryFunds, monkeypatch: pytest.MonkeyPatch, free: int, bought: int
):
    """Ágio de 10% pede metade das 180 cotas da sobra: 90, a R$ 100."""
    _flat_performance(monkeypatch)
    setup, _ = _announce_with_photo(memory, Decimal("110"))
    pool = _with_free(setup, free)
    fund = setup.book.get(TICKER)
    maker_before = fund.account.maker_quotas

    _run_sessions(setup, ENDS_ON.day)

    assert fund.account.maker_quotas - maker_before == bought
    assert pool.free == free - bought * NAV


@pytest.mark.parametrize("free", [20000, 5050, 0])
def test_the_estimate_is_what_the_maker_buys(
    memory: MemoryFunds, monkeypatch: pytest.MonkeyPatch, free: int
):
    _flat_performance(monkeypatch)
    setup, leftover = _announce_with_photo(memory, Decimal("110"))
    _with_free(setup, free)
    fund = setup.book.get(TICKER)
    setup.tick(date(2020, 1, 20))
    estimate = estimator(setup, NO_BOTS).estimate(fund, leftover, NAV, Decimal("110"))
    maker_before = fund.account.maker_quotas

    _run_sessions(setup, ENDS_ON.day)

    assert estimate is not None
    assert fund.account.maker_quotas - maker_before == estimate.quotas_max
    assert estimate.pool_limited is (free < 9000)


def test_two_issuances_closing_on_the_same_day_split_the_pool(
    memory: MemoryFunds, monkeypatch: pytest.MonkeyPatch
):
    """Uma venderia R$ 10 mil ao formador e a outra R$ 20 mil: com R$ 15 mil livres, cada uma leva metade."""
    _flat_performance(monkeypatch)
    setup = _issuable(memory)
    setup.book.found(
        ticker=SECOND,
        name="Beta",
        founder_player_id=CARLA.id,
        manager_player_id=CARLA.id,
        management_fee=Decimal("0.02"),
        performance_fee=Decimal("0.20"),
    )
    first, second = setup.book.get(TICKER), setup.book.get(SECOND)
    second.account.quotas = Decimal(1000)
    setup.engine.cash[second.account.client_id] = Decimal(100000)
    setup.book.open_offer(SECOND, Decimal(200))
    setup.book.close_offer(SECOND)
    first.closes, second.closes = [110.0], [120.0]
    setup.book.announce_issuance(TICKER, Decimal(200))
    setup.book.announce_issuance(SECOND, Decimal(200))
    pool = _with_free(setup, 15000)
    before = (first.account.maker_quotas, second.account.maker_quotas)

    _run_sessions(setup, ENDS_ON.day)

    assert first.account.maker_quotas - before[0] == 50
    assert second.account.maker_quotas - before[1] == 100
    assert pool.free == 0


def test_an_honest_manager_still_sells_the_first_issuances(
    memory: MemoryFunds, monkeypatch: pytest.MonkeyPatch
):
    """Quatro jogadores com R$ 10 mil formam um bolso de R$ 80 mil: a cota que rende acima do
    CDI vende ao formador na abertura e nas duas primeiras emissões."""
    monkeypatch.setattr(
        FundBook, "_performance", lambda self, fund, nav, today: Decimal("0.02")
    )
    pool = _pool({player: Decimal(10000) for player in range(1, 5)})
    setup = _setup(memory, participants=lambda: [ANA, CARLA], investor_pool=pool)
    setup.book.open_offer(TICKER, Decimal(200))
    setup.book.close_offer(TICKER)
    account = setup.book.get(TICKER).account

    for _ in range(2):
        before = account.maker_quotas
        setup.book.announce_issuance(TICKER, Decimal(200))
        _until_closed(setup)
        assert account.maker_quotas > before


def test_the_yield_paid_to_the_maker_goes_back_to_the_pool(memory: MemoryFunds):
    pool = _pool({ANA.id: Decimal(10000)})
    setup = _setup(memory, investor_pool=pool)
    setup.book.open_offer(TICKER, Decimal(200))
    fund = setup.book.get(TICKER)
    fund.distributions = [
        FundDistributionDTO(
            cum_date=TODAY,
            realized_profit=Decimal(2240),
            rate=Decimal(1),
            quotas=fund.account.quotas,
            per_quota=Decimal(2),
            paid_per_quota=None,
            paid=None,
            paid_on=None,
        )
    ]

    setup.tick(date(2020, 1, 7))

    # 120 cotas do formador a R$ 2
    assert (pool.total, pool.free) == (20240, 8240)


def test_the_book_trades_of_the_maker_leave_the_pool_as_it_is(memory: MemoryFunds):
    pool = _pool({ANA.id: Decimal(10000)})
    setup = _setup(memory, investor_pool=pool)
    setup.book.open_offer(TICKER, Decimal(200))
    setup.book.close_offer(TICKER)
    setup.tick(date(2020, 1, 7))
    account = setup.book.get(TICKER).account
    free = pool.free
    start = account.maker_quotas

    setup.buy(10)
    after_buy = account.maker_quotas
    setup.engine.matching_engine.submit(
        MarketOrder(
            client_id=BUYER,
            ticker=TICKER,
            size=Decimal(10),
            action=OrderAction.SELL,
            placed_on=setup.engine.current_date,
        )
    )

    assert after_buy < start
    assert account.maker_quotas > after_buy
    assert pool.free == free


@pytest.mark.parametrize("listed", [False, True])
def test_the_takeover_offer_stays_out_of_the_pool(memory: MemoryFunds, listed: bool):
    setup = _takeover(memory, listed=listed)
    pool = _with_free(setup, 0)
    account = setup.book.get(TICKER).account
    maker_before = account.maker_quotas

    setup.tick(TODAY)
    setup.book.on_close(TODAY)
    _run_window(setup)

    assert account.maker_quotas > maker_before
    assert pool.free == 0
    assert memory.pools == {}
