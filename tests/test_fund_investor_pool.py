# As fixtures do livro vêm do módulo dos testes dele e entram como parâmetro de cada teste
# ruff: noqa: F401, F811
from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from backend.core.dto.fund import FundDistributionDTO
from backend.core.enum import FundInvestorGroup, FundRiskType, OrderAction
from backend.core.fund_reference import NEUTRAL_AUDIENCES
from backend.core.utils import next_business_day
from backend.features.funds.fund_book import FundBook
from backend.features.variable_income.entities.order import MarketOrder
from backend.features.ventures.investor_pool import InvestorPool, split_pool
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
    _issuable,
    _performing,
    _run_sessions,
)
from tests.test_fund_takeover_offer import _run_window, _takeover

SECOND = "BETA11"
GROWTH = FundInvestorGroup.GROWTH
INCOME_ANY = FundInvestorGroup.INCOME_ANY
INCOME_STOCK = FundInvestorGroup.INCOME_STOCK
INCOME_CONSERVATIVE = FundInvestorGroup.INCOME_CONSERVATIVE
CONSERVATIVE = FundRiskType.CONSERVATIVE
STOCK = FundRiskType.STOCK
MULTIMARKET = FundRiskType.MULTIMARKET


def _pool(
    invested: Mapping[int, Decimal],
    economy: str = "0",
    income_share: Callable[[], float] = lambda: 0.5,
) -> InvestorPool:
    """O bolso de R$ 2 para cada real de `invested`, com o PIB mais o IPCA em `economy`."""
    return InvestorPool(1, lambda: invested, lambda day: Decimal(economy), income_share)


def _free(pool: InvestorPool) -> list[Decimal]:
    """O livre de cada grupo, na ordem deles."""
    return [money.free for money in pool.groups().values()]


def _spend_all(pool: InvestorPool, risk_type: FundRiskType) -> None:
    """Gasta em cotas novas todo o livre que o tipo alcança."""
    pool.spend(pool.draw(risk_type, Decimal(10**6), Decimal(100)).paid)


def _of_type(setup: Setup, ticker: str, risk_type: FundRiskType) -> None:
    fund = setup.book.get(ticker)
    fund.terms = fund.terms.model_copy(update={"risk_type": risk_type})


def _neutral_by_type(monkeypatch: pytest.MonkeyPatch) -> None:
    """Os dois públicos compram pela atratividade pura, cada gestora com o tipo dela."""
    _performing(monkeypatch)
    monkeypatch.setattr(
        FundBook,
        "audiences",
        lambda self, fund, nav, today: replace(
            NEUTRAL_AUDIENCES, risk_type=fund.terms.risk_type
        ),
    )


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

    assert (pool.total, pool.free(CONSERVATIVE)) == (20000, 20000)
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
    _spend_all(pool, CONSERVATIVE)

    invested[ANA.id] = Decimal(4000)

    assert pool.total == 8000
    assert _free(pool) == [0, 0, 0, 0]


def test_claims_of_the_same_day_split_the_money_of_each_group():
    """O grupo que falta se divide na proporção do que cada um pediu a ele; o que cobre dá o pedido."""
    price = Decimal(100)
    free = {GROWTH: Decimal(1000), INCOME_CONSERVATIVE: Decimal(300)}

    first, second = split_pool(
        free,
        [
            (price, {GROWTH: Decimal(1000), INCOME_CONSERVATIVE: Decimal(300)}),
            (price, {GROWTH: Decimal(1000)}),
        ],
    )

    assert (first.quotas, second.quotas) == (8, 5)
    assert first.paid == {GROWTH: 500, INCOME_CONSERVATIVE: 300}
    assert second.paid == {GROWTH: 500}


def test_the_money_of_a_group_pays_whole_quotas_and_no_more_than_it_granted():
    [grant] = split_pool(
        {GROWTH: Decimal(299)}, [(Decimal(100), {GROWTH: Decimal(1000)})]
    )

    assert (grant.quotas, grant.paid) == (2, {GROWTH: 200})


# =========================
# Os quatro grupos
# =========================


def test_the_risk_type_says_which_groups_reach_the_fund(memory: MemoryFunds):
    pool = _pool({ANA.id: Decimal(50000)})

    assert _free(pool) == [50000, 25000, 12500, 12500]
    assert [pool.free(t) for t in (CONSERVATIVE, STOCK, MULTIMARKET)] == [
        100000,
        87500,
        75000,
    ]


def test_an_emptied_group_leaves_the_others_as_they_are(memory: MemoryFunds):
    pool = _pool({ANA.id: Decimal(50000)})

    _spend_all(pool, MULTIMARKET)

    assert _free(pool) == [0, 0, 12500, 12500]
    assert [pool.free(t) for t in (CONSERVATIVE, STOCK, MULTIMARKET)] == [
        25000,
        12500,
        0,
    ]


def test_the_selic_of_the_day_moves_the_division_of_what_was_not_used(
    memory: MemoryFunds,
):
    share = [0.5]
    pool = _pool({ANA.id: Decimal(50000)}, income_share=lambda: share[0])
    _spend_all(pool, MULTIMARKET)

    share[0] = 0.65

    # Crescimento encolhe abaixo do aplicado e fica sem livre; a renda ganha parte nova
    assert _free(pool) == [0, 7500, 16250, 16250]


@pytest.mark.parametrize("risk_type", [CONSERVATIVE, STOCK, MULTIMARKET])
@pytest.mark.parametrize("amount", [1000, 74999, 250000])
def test_buying_and_selling_back_creates_no_money(
    memory: MemoryFunds, risk_type: FundRiskType, amount: int
):
    """Mesmo a compra maior que o livre: o aplicado passa da fatia e a venda o desfaz."""
    pool = _pool({ANA.id: Decimal(50000)})
    pool.spend(pool.draw(CONSERVATIVE, Decimal(100), Decimal(100)).paid)
    before = sum(_free(pool))

    for _ in range(3):
        pool.maker_bought(risk_type, Decimal(amount))
        assert sum(_free(pool)) <= before
        pool.maker_sold(risk_type, Decimal(amount))
        assert sum(_free(pool)) <= before

    assert (pool.total, sum(_free(pool))) == (100000, before)


def test_what_the_sale_brings_beyond_the_used_enters_the_pool(memory: MemoryFunds):
    pool = _pool({ANA.id: Decimal(10000)})
    pool.spend(pool.draw(CONSERVATIVE, Decimal(100), Decimal(100)).paid)

    pool.maker_sold(CONSERVATIVE, Decimal(12000))

    assert (pool.total, pool.free(CONSERVATIVE)) == (22000, 22000)


def test_the_pool_resumes_as_it_was_saved(memory: MemoryFunds):
    invested = {ANA.id: Decimal(50000)}
    pool = _pool(invested)
    pool.spend(pool.draw(STOCK, Decimal(100), Decimal(100)).paid)
    pool.maker_bought(MULTIMARKET, Decimal("1234.56"))
    pool.maker_sold(CONSERVATIVE, Decimal("333.333333"))
    pool.settle()

    resumed = _pool(invested)

    assert resumed.groups() == pool.groups()
    assert resumed.total == pool.total


# =========================
# A oferta de abertura
# =========================


def test_the_opening_offer_uses_the_pool(memory: MemoryFunds):
    pool = _pool({ANA.id: Decimal(10000)})
    setup = _setup(memory, investor_pool=pool)

    setup.book.open_offer(TICKER, Decimal(200))

    account = setup.book.get(TICKER).account
    assert account.maker_quotas == 120
    assert (pool.total, pool.free(CONSERVATIVE)) == (20000, 8000)
    assert _free(pool) == [4000, 2000, 1000, 1000]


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
    assert pool.free(CONSERVATIVE) == 0


def test_the_opening_offer_takes_only_from_the_groups_the_type_reaches(
    memory: MemoryFunds,
):
    pool = _pool({ANA.id: Decimal(6000)})
    setup = _setup(memory, investor_pool=pool)
    _of_type(setup, TICKER, MULTIMARKET)

    setup.book.open_offer(TICKER, Decimal(200))

    assert setup.book.get(TICKER).account.maker_quotas == 90
    assert _free(pool) == [0, 0, 1500, 1500]


def test_the_screen_says_how_big_the_opening_offer_the_pool_covers(
    memory: MemoryFunds,
):
    setup = _setup(memory, investor_pool=_pool({ANA.id: Decimal(6000)}))

    money = setup.book.investor_money(setup.book.get(TICKER))

    assert money is not None
    # R$ 12 mil pagam 120 cotas do formador: 10% de um total de até 1.209
    assert (money.total, money.free, money.offer_quotas_covered) == (12000, 12000, 209)


def test_the_screen_shows_the_four_groups_and_which_the_fund_reaches(
    memory: MemoryFunds,
):
    setup = _setup(memory, investor_pool=_pool({ANA.id: Decimal(6000)}))
    _of_type(setup, TICKER, STOCK)

    money = setup.book.investor_money(setup.book.get(TICKER))

    assert money is not None
    assert (money.total, money.free) == (12000, 10500)
    assert [(g.group, g.total, g.free, g.reached) for g in money.groups] == [
        (GROWTH, 6000, 6000, True),
        (INCOME_ANY, 3000, 3000, True),
        (INCOME_STOCK, 1500, 1500, True),
        (INCOME_CONSERVATIVE, 1500, 1500, False),
    ]
    assert money.groups[2].risk_types == [CONSERVATIVE, STOCK]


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
    _performing(monkeypatch)
    setup, _ = _announce_with_photo(memory, Decimal("110"))
    pool = _with_free(setup, free)
    fund = setup.book.get(TICKER)
    maker_before = fund.account.maker_quotas

    _run_sessions(setup, ENDS_ON.day)

    assert fund.account.maker_quotas - maker_before == bought
    assert pool.free(CONSERVATIVE) == free - bought * NAV


def test_without_the_limit_the_type_still_says_which_groups_buy(
    memory: MemoryFunds, monkeypatch: pytest.MonkeyPatch
):
    """Ágio de 10%: metade de 180 cotas, e a Multimercado só conta com os dois primeiros grupos."""
    _neutral_by_type(monkeypatch)
    setup, _ = _announce_with_photo(memory, Decimal("110"))
    _of_type(setup, TICKER, MULTIMARKET)
    account = setup.book.get(TICKER).account
    maker_before = account.maker_quotas

    _run_sessions(setup, ENDS_ON.day)

    assert account.maker_quotas - maker_before == 67


@pytest.mark.parametrize("free", [20000, 5050, 0])
def test_the_estimate_is_what_the_maker_buys(
    memory: MemoryFunds, monkeypatch: pytest.MonkeyPatch, free: int
):
    _performing(monkeypatch)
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


@pytest.mark.parametrize(
    ("second_type", "bought", "left"),
    [
        # Mesmo tipo: a primeira pede R$ 10 mil e a segunda R$ 20 mil, e cada uma leva metade
        (CONSERVATIVE, (50, 100), 0),
        # A Multimercado divide só os dois primeiros grupos; os outros dois ficam para a primeira
        (MULTIMARKET, (62, 75), 1300),
    ],
)
def test_two_issuances_closing_on_the_same_day_split_each_group(
    memory: MemoryFunds,
    monkeypatch: pytest.MonkeyPatch,
    second_type: FundRiskType,
    bought: tuple[int, int],
    left: int,
):
    _neutral_by_type(monkeypatch)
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
    _of_type(setup, SECOND, second_type)
    pool = _with_free(setup, 15000)
    before = (first.account.maker_quotas, second.account.maker_quotas)

    _run_sessions(setup, ENDS_ON.day)

    assert first.account.maker_quotas - before[0] == bought[0]
    assert second.account.maker_quotas - before[1] == bought[1]
    assert pool.free(CONSERVATIVE) == left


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
    assert (pool.total, pool.free(CONSERVATIVE)) == (20240, 8240)


def test_the_book_trades_of_the_maker_move_the_pool_and_are_saved_at_the_close(
    memory: MemoryFunds,
):
    pool = _pool({ANA.id: Decimal(10000)})
    setup = _setup(memory, investor_pool=pool)
    setup.book.open_offer(TICKER, Decimal(200))
    setup.book.close_offer(TICKER)
    day = date(2020, 1, 7)
    setup.tick(day)
    saved = memory.pools[1]

    cash = setup.engine.cash[BUYER]
    setup.buy(10)
    paid = cash + 100000 - setup.engine.cash[BUYER]
    assert pool.free(CONSERVATIVE) == 8000 + paid

    cash = setup.engine.cash[BUYER]
    setup.engine.matching_engine.submit(
        MarketOrder(
            client_id=BUYER,
            ticker=TICKER,
            size=Decimal(10),
            action=OrderAction.SELL,
            placed_on=setup.engine.current_date,
        )
    )
    received = setup.engine.cash[BUYER] - cash

    # O formador recompra abaixo do que vendeu: a ida e volta deixa a diferença no bolso, aplicada de menos
    assert 0 < received < paid
    assert pool.free(CONSERVATIVE) == 8000 + paid - received
    assert memory.pools[1] == saved

    setup.book.on_close(day)

    assert sum(memory.pools[1].used.values()) == 12000 - paid + received


def test_the_buyback_from_the_maker_gives_the_money_back(memory: MemoryFunds):
    pool = _pool({ANA.id: Decimal(10000)})
    setup = _setup(memory, investor_pool=pool)
    setup.book.open_offer(TICKER, Decimal(200))
    setup.book.close_offer(TICKER)
    setup.tick(date(2020, 1, 7))
    fund = setup.book.get(TICKER)
    held = fund.account.maker_quotas

    setup.book.open_buyback(TICKER, Decimal(20), Decimal(105))

    [stored] = memory.buybacks(fund.terms.id)
    assert fund.account.maker_quotas < held
    assert stored.paid > 0
    assert pool.free(CONSERVATIVE) == 8000 + stored.paid


@pytest.mark.parametrize("listed", [False, True])
def test_the_takeover_offer_spends_only_what_the_maker_buys_of_the_manager(
    memory: MemoryFunds, listed: bool
):
    """A sobra que nasce nas mãos do formador fica fora; o excesso que o gestor vende a ele é negócio."""
    setup = _takeover(memory, listed=listed)
    pool = _with_free(setup, 0)
    account = setup.book.get(TICKER).account
    maker_before = account.maker_quotas
    cash = setup.engine.cash[MANAGER]

    setup.tick(TODAY)
    setup.book.on_close(TODAY)
    _run_window(setup)

    assert account.maker_quotas > maker_before
    assert pool.free(CONSERVATIVE) == 0
    if listed:
        assert sum(memory.pools[1].used.values()) == setup.engine.cash[MANAGER] - cash
    else:
        assert memory.pools == {}
