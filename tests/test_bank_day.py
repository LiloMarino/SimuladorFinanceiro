"""A conta do pregão e do mês de um banco, e o mercado do público que os bancos dividem."""

from __future__ import annotations

from dataclasses import replace
from decimal import ROUND_DOWN, Decimal

import pytest

from backend.core.dto.bank import (
    BankCellDTO,
    BankDepositDTO,
    BankMonthTotalsDTO,
    BankStateDTO,
)
from backend.core.enum import BankCreditLine, BankProduct, CreditGrade
from backend.core.periods import BUSINESS_DAYS_PER_YEAR
from backend.core.rates import period_rate
from backend.features.banks.balance import BankBalance, Cell
from backend.features.banks.book import default_plan
from backend.features.banks.day import (
    CreditWish,
    Rates,
    accrue_day,
    close_month,
    credit_rate,
    credit_wish,
    default_multipliers,
    deposit,
    lend,
    payout_amount,
    session_share,
)
from backend.features.banks.market import (
    DepositOffer,
    appetite,
    credit_cap,
    credit_offer,
    deposit_flows,
    price_appeal,
    share_credit,
)
from backend.features.banks.rules import (
    BASEL_MINIMUM,
    GRADES,
    ISSUANCE_FILL,
    PRODUCTS,
    SESSIONS_PER_MONTH,
)
from backend.features.credit.rules import LADDER
from backend.features.fixed_income.accrual import income_tax_rate
from backend.features.tax_policy import DEFAULT_TAX_POLICY
from backend.features.ventures.profit_tax import profit_tax
from backend.features.ventures.room_money import STORED

BANK_RATE = DEFAULT_TAX_POLICY.bank_rate
PERSONAL = BankCreditLine.PERSONAL
MORTGAGE = BankCreditLine.MORTGAGE
RURAL = BankCreditLine.RURAL
CELL: Cell = (PERSONAL, CreditGrade.A)
# Três bancos ao juro de mercado
MARKET_PRICES = [Decimal(0)] * 3
NO_RATES = Rates(selic=Decimal(0), selic_day=Decimal(0), cdi_day=Decimal(0))
NEUTRAL = dict.fromkeys(GRADES, Decimal(1))
CENT = Decimal("0.01")


def balance(
    cash: str = "0",
    current: str = "0",
    deposits: str = "0",
    tax: str = "0",
) -> BankBalance:
    return BankBalance(
        cash=Decimal(cash),
        current={CELL: Decimal(current)},
        overdue={},
        deposits={BankProduct.DAILY_CDB: Decimal(deposits)},
        securities=Decimal(0),
        tax=Decimal(tax),
    )


def only_personal_a(**changes):
    return default_plan().model_copy(
        update={
            "grades": {CreditGrade.A: Decimal(1)},
            "lines": {PERSONAL: Decimal(1)},
            "cash_reserve": Decimal(0),
            **changes,
        }
    )


@pytest.mark.parametrize(
    ("unemployment", "gdp", "recession", "relief"),
    [
        ("0.09", "0.025", "0", "0"),
        ("0.14", "-0.04", "1", "0"),
        ("0.14", "0.025", "0.6", "0"),
        ("0.09", "-0.04", "0.4", "0"),
        ("0.04", "0.20", "0", "0.2"),
    ],
)
def test_the_economy_multiplies_the_default_of_each_grade(
    unemployment, gdp, recession, relief
):
    multipliers = default_multipliers(Decimal(unemployment), Decimal(gdp))

    for grade, rule in GRADES.items():
        expected = 1 + (rule.recession_peak - 1) * Decimal(recession) - Decimal(relief)
        assert multipliers[grade] == pytest.approx(expected)


def test_the_monthly_share_split_in_sessions_takes_the_same_share():
    daily = session_share(Decimal("0.25"))

    assert (1 - daily) ** SESSIONS_PER_MONTH == pytest.approx(Decimal("0.75"))


def test_the_day_moves_the_defaulted_to_overdue_and_the_repaid_to_cash():
    state = BankStateDTO(
        cells=[BankCellDTO(line=PERSONAL, grade=CreditGrade.A, current=Decimal(10000))],
        deposits=[
            BankDepositDTO(
                product=BankProduct.DAILY_CDB, balance=Decimal(1000), rate=Decimal(1)
            )
        ],
    )
    rates = Rates(
        selic=Decimal("0.10"), selic_day=Decimal("0.0004"), cdi_day=Decimal("0.0004")
    )

    after, flows = accrue_day(state, Decimal(500), rates, NEUTRAL)

    cell = after.cells[0]
    assert cell.current + sum(cell.overdue) + flows.repaid == 10000
    assert sum(cell.overdue) > 0
    assert after.deposits[0].balance == Decimal("1000.4")
    assert after.month.deposit_interest == Decimal("0.4")
    assert after.month.cash_interest == Decimal("0.2")
    assert flows.interest == after.month.interest_income + after.month.cash_interest
    assert flows.operating_cost == after.month.operating_cost > 0


@pytest.mark.parametrize(
    ("line", "recovered"),
    [(PERSONAL, "30"), (MORTGAGE, "70"), (RURAL, "50")],
)
def test_the_overdue_turns_into_loss_after_three_months(line, recovered):
    state = BankStateDTO(
        cells=[
            BankCellDTO(
                line=line,
                grade=CreditGrade.A,
                overdue=[Decimal(0)] * 3 + [Decimal(100)],
            )
        ]
    )

    for _ in range(3):
        close = close_month(state, BANK_RATE)
        state = close.state
        assert close.recovered == 0
        assert sum(state.cells[0].overdue) == 100

    close = close_month(state, BANK_RATE)

    assert close.recovered == Decimal(recovered)
    assert close.totals.losses == 100 - Decimal(recovered)
    assert sum(close.state.cells[0].overdue) == 0


def test_a_month_of_each_term_security_matures_at_the_turn():
    state = BankStateDTO(
        deposits=[
            BankDepositDTO(product=product, balance=Decimal(2400))
            for product in PRODUCTS
        ]
    )

    close = close_month(state, BANK_RATE)

    left = {held.product: held.balance for held in close.state.deposits}
    assert left == {
        BankProduct.DAILY_CDB: 2400,
        BankProduct.TERM_CDB: 2300,
        BankProduct.LCI: 2200,
        BankProduct.LCA: 2200,
    }
    assert close.matured == 100 + 200 + 200


@pytest.mark.parametrize(
    ("result", "tax_loss", "tax", "remaining"),
    [
        ("100", "0", "45", "0"),
        # O prejuízo abate até 30% do lucro
        ("100", "500", "31.5", "470"),
        ("100", "10", "40.5", "0"),
        ("-100", "20", "0", "120"),
    ],
)
def test_the_tax_offsets_the_accumulated_loss(result, tax_loss, tax, remaining):
    assert profit_tax(Decimal(result), Decimal(tax_loss), BANK_RATE) == (
        Decimal(tax),
        Decimal(remaining),
    )


def test_the_credit_fills_up_to_exactly_the_minimum_ratio():
    # 1.000 de crédito pessoal pesam 750, e a Basileia mínima pede 78,75 de patrimônio
    plan = only_personal_a(target_basel=BASEL_MINIMUM)
    start = balance(cash="100000", current="0", deposits="99921.25")
    assert start.equity == Decimal("78.75")

    wish = credit_wish(start, plan, Decimal(0), Decimal(0))

    assert wish.total == 1000
    assert wish.limit(wish.total) == "basel"
    after = balance(cash="99000", current="1000", deposits="99921.25")
    assert after.basel == BASEL_MINIMUM
    assert after.healthy


@pytest.mark.parametrize(
    ("refused", "limit"),
    [("0", "cash"), ("100", "cash"), ("500", "cash"), ("501", "demand")],
)
def test_demand_holds_the_credit_when_the_public_refuses_most_of_it(refused, limit):
    wish = CreditWish(
        {CELL: Decimal(1000)}, by_capital=Decimal(5000), by_cash=Decimal(1000)
    )

    assert wish.limit(wish.total - Decimal(refused)) == limit


def test_the_cash_of_the_next_month_turn_is_not_lent():
    # 10 de imposto e 1/24 dos 4.800 do CDB de prazo saem na virada; a liquidez diária, não
    start = replace(
        balance(cash="6000", tax="10"),
        deposits={
            BankProduct.DAILY_CDB: Decimal(100),
            BankProduct.TERM_CDB: Decimal(4800),
        },
    )
    assert start.turn_bill == 210

    wish = credit_wish(start, only_personal_a(), Decimal(100), Decimal(0))

    assert wish.by_cash == 5790


def test_one_cent_below_the_minimum_ratio_neither_lends_nor_pays():
    at = balance(cash="5000", current="1000", deposits="5921.25")
    below = balance(cash="5000", current="1000", deposits="5921.26")
    plan = only_personal_a(target_basel=BASEL_MINIMUM, payout=Decimal(1))
    close = close_month(
        BankStateDTO(month=BankMonthTotalsDTO(interest_income=Decimal(100))), BANK_RATE
    )

    assert at.basel == BASEL_MINIMUM
    assert at.healthy
    assert not below.healthy
    assert credit_wish(below, plan, Decimal(0), Decimal(0)).total == 0
    assert payout_amount(close, below, plan, Decimal(0), Decimal(0)) == 0


def test_the_payout_is_what_fits_above_the_ratio_and_the_cash_reserve():
    close = close_month(
        BankStateDTO(month=BankMonthTotalsDTO(interest_income=Decimal(1000))), BANK_RATE
    )
    plan = only_personal_a(payout=Decimal("0.4"), cash_reserve=Decimal("0.35"))
    # O lucro sem o imposto é 550, e o dono quer 220
    assert (
        payout_amount(
            close,
            balance(cash="5000", deposits="1000"),
            plan,
            Decimal(1000),
            Decimal(0),
        )
        == 220
    )
    # Só 100 de caixa acima do guardado e dos 4550 de títulos que vencem
    assert (
        payout_amount(
            close,
            balance(cash="5000", deposits="1000"),
            plan,
            Decimal(1000),
            Decimal(4550),
        )
        == 100
    )
    # Só 50 de caixa acima do guardado
    assert (
        payout_amount(
            close,
            balance(cash="400", current="2000", deposits="1000"),
            plan,
            Decimal(1000),
            Decimal(0),
        )
        == 50
    )
    # Só 30 de patrimônio acima da Basileia mínima
    assert (
        payout_amount(
            close,
            balance(cash="5000", current="1000", deposits="5891.25"),
            plan,
            Decimal(1000),
            Decimal(0),
        )
        == 30
    )


def test_two_banks_split_the_demand_of_a_cell_without_exceeding_it():
    base = Decimal(100000)
    offered = credit_offer(base, CELL, Decimal(0))

    first, second = share_credit(
        base, {}, [{CELL: offered}, {CELL: offered * 3}], MARKET_PRICES[:2]
    )

    assert first[CELL] == pytest.approx(offered / 4)
    assert second[CELL] == pytest.approx(offered * 3 / 4)
    assert first[CELL] + second[CELL] <= offered


def test_the_cell_at_its_ceiling_takes_no_new_credit():
    base = Decimal(100000)
    ceiling = credit_offer(base, CELL, Decimal(0)) * 252

    assert credit_offer(base, CELL, ceiling - 1) == 1
    assert share_credit(
        base, {CELL: ceiling}, [{CELL: Decimal(10)}], MARKET_PRICES[:1]
    ) == [{CELL: 0}]


def test_at_the_market_price_the_split_is_the_proportional_one():
    base = Decimal("98765.43")
    other: Cell = (RURAL, CreditGrade.BB)
    outstanding = {CELL: credit_cap(base, CELL) - Decimal("7.77")}
    wishes = [
        {CELL: Decimal("3.333333"), other: Decimal("500.5")},
        {CELL: Decimal("11.000001"), other: Decimal("0")},
        {CELL: Decimal("0.7"), other: Decimal("123.456789")},
    ]
    proportional = []
    wanted = {cell: sum(wish[cell] for wish in wishes) for cell in (CELL, other)}
    for wish in wishes:
        granted = {}
        for cell, amount in wish.items():
            offered = credit_offer(base, cell, outstanding.get(cell, Decimal(0)))
            granted[cell] = (
                amount
                if wanted[cell] <= offered
                else (offered * amount / wanted[cell]).quantize(STORED, ROUND_DOWN)
            )
        proportional.append(granted)

    assert price_appeal(Decimal(0)) == 1
    assert share_credit(base, outstanding, wishes, MARKET_PRICES) == proportional


@pytest.mark.parametrize(
    ("adjustment", "demand"),
    [
        ("-0.02", "1.964"),
        ("-0.01", "1.762"),
        ("0.005", "0.538"),
        ("0.01", "0.238"),
        ("0.02", "0.036"),
    ],
)
def test_the_demand_falls_as_the_price_rises(adjustment, demand):
    assert price_appeal(Decimal(adjustment)) == pytest.approx(
        Decimal(demand), abs=Decimal("0.001")
    )


def test_the_cheaper_bank_takes_more_of_the_same_cell():
    base = Decimal(100000)
    wish = {CELL: credit_cap(base, CELL)}
    prices = [Decimal("-0.01"), Decimal("0.01")]

    cheap, dear = share_credit(base, {}, [wish, wish], prices)

    most = credit_offer(base, CELL, Decimal(0), price_appeal(prices[0]))
    assert cheap[CELL] > dear[CELL] > 0
    assert cheap[CELL] + dear[CELL] == pytest.approx(most, abs=CENT)


def test_the_expensive_bank_alone_is_asked_for_less():
    base = Decimal(100000)
    wish = {CELL: credit_cap(base, CELL)}

    [market] = share_credit(base, {}, [wish], [Decimal(0)])
    [dear] = share_credit(base, {}, [wish], [Decimal("0.02")])

    assert dear[CELL] == pytest.approx(
        market[CELL] * price_appeal(Decimal("0.02")), abs=CENT
    )


def test_what_one_bank_cannot_take_at_its_price_goes_back_to_the_others():
    base = Decimal(100000)
    ceiling = credit_offer(base, CELL, Decimal(0))
    prices = [Decimal(0), Decimal("0.02")]
    # O caro quer quase tudo, mas ao preço dele a procura é de menos de um décimo
    wishes = [{CELL: ceiling / 2}, {CELL: ceiling * 20}]

    cheap, dear = share_credit(base, {}, wishes, prices)

    limit = credit_offer(base, CELL, Decimal(0), price_appeal(prices[1]))
    assert dear[CELL] == pytest.approx(limit, abs=CENT)
    assert cheap[CELL] == pytest.approx(ceiling / 2, abs=CENT)
    assert cheap[CELL] + dear[CELL] <= ceiling


def test_above_the_cap_of_its_price_only_the_cheaper_bank_lends():
    base = Decimal(100000)
    lent = {CELL: credit_cap(base, CELL) / 2}
    wishes = [{CELL: Decimal(10)}, {CELL: Decimal(10)}]

    cheap, dear = share_credit(base, lent, wishes, [Decimal(0), Decimal("0.02")])

    assert (cheap[CELL], dear[CELL]) == (10, 0)


def test_the_public_enters_an_issuance_little_by_little():
    volume = Decimal(1000)
    sold = Decimal(0)
    entries = []
    for _ in range(SESSIONS_PER_MONTH):
        # A taxa do teto e uma procura muito maior que a emissão
        offer = DepositOffer(Decimal("1.30"), sold, volume - sold)
        [flow] = deposit_flows(Decimal(10**7), BankProduct.TERM_CDB, [offer])
        entries.append(flow)
        sold += flow

    assert entries == sorted(entries, reverse=True)
    assert entries[0] < volume / 5
    assert sold == pytest.approx(volume * ISSUANCE_FILL, abs=1)


def test_two_banks_split_the_deposit_pocket_by_what_each_rate_attracts():
    base = Decimal(100000)
    product = BankProduct.DAILY_CDB
    pocket = base * 5 * PRODUCTS[product].pool_share
    offers = [
        DepositOffer(Decimal("1.10"), Decimal(0), Decimal(10**9)),
        DepositOffer(Decimal("0.95"), Decimal(0), Decimal(10**9)),
    ]

    high, low = deposit_flows(base, product, offers)

    speed = session_share(Decimal("0.25"))
    total = pocket * appetite(product, Decimal("1.10"))
    assert high + low == pytest.approx(total * speed, abs=2 * CENT)
    assert high / low == pytest.approx(
        appetite(product, Decimal("1.10")) / appetite(product, Decimal("0.95")),
        rel=Decimal("0.001"),
    )


@pytest.mark.parametrize(
    ("product", "withdraws"),
    [(BankProduct.DAILY_CDB, True), (BankProduct.TERM_CDB, False)],
)
def test_only_the_daily_cdb_is_withdrawn(product, withdraws):
    offers = [DepositOffer(Decimal("0.5"), Decimal(1000), Decimal(0))]

    (flow,) = deposit_flows(Decimal(1000), product, offers)

    assert (flow < 0) is withdraws
    assert -1000 <= flow <= 0


def test_a_term_security_keeps_the_average_rate_and_the_daily_one_the_current():
    state = BankStateDTO()
    for product in (BankProduct.TERM_CDB, BankProduct.DAILY_CDB):
        state = deposit(state, product, Decimal("1.00"), Decimal(100))
        state = deposit(state, product, Decimal("1.20"), Decimal(300))

    rates = {held.product: held.rate for held in state.deposits}
    assert rates == {
        BankProduct.TERM_CDB: Decimal("1.15"),
        BankProduct.DAILY_CDB: Decimal("1.20"),
    }
    assert state.month.raised == 800


def test_the_loan_keeps_the_average_of_the_price_it_was_given_at():
    state = lend(BankStateDTO(), {CELL: Decimal(100)}, Decimal("0.02"))
    state = lend(state, {CELL: Decimal(300)}, Decimal("-0.02"))

    [cell] = state.cells
    assert (cell.current, cell.adjustment) == (400, Decimal("-0.01"))


def test_the_day_charges_the_contracted_price_on_top_of_the_market():
    rates = Rates(selic=Decimal("0.10"), selic_day=Decimal(0), cdi_day=Decimal(0))
    interest = []
    for adjustment in (Decimal(0), Decimal("0.02")):
        state = lend(BankStateDTO(), {CELL: Decimal(10000)}, adjustment)
        _, flows = accrue_day(state, Decimal(0), rates, NEUTRAL)
        interest.append(flows.interest)

    market = credit_rate(*CELL, rates.selic)
    extra = period_rate(market + Decimal("0.02"), BUSINESS_DAYS_PER_YEAR)
    extra -= period_rate(market, BUSINESS_DAYS_PER_YEAR)
    assert interest[1] - interest[0] == pytest.approx(10000 * extra, abs=CENT)


def test_the_loan_adds_to_the_cell_and_to_the_month():
    state = lend(
        BankStateDTO(),
        {CELL: Decimal(70), (RURAL, CreditGrade.B): Decimal(0)},
        Decimal(0),
    )
    state = lend(state, {CELL: Decimal(30)}, Decimal(0))

    assert [(cell.line, cell.current) for cell in state.cells] == [(PERSONAL, 100)]
    assert state.month.lent == 100


@pytest.mark.parametrize("percent", range(2, 46))
def test_borrowing_to_buy_the_banks_security_loses_for_the_two_together(percent):
    """Quem toma o empréstimo comum para aplicar no banco de um comparsa: somados o
    comprador e o banco, o ano termina negativo em qualquer SELIC."""
    selic = Decimal(percent) / 100
    daily = period_rate(selic, BUSINESS_DAYS_PER_YEAR)
    # O menor juro do empréstimo comum: a SELIC mais o spread da melhor nota
    loan = selic + min(tier.spread for tier in LADDER if tier.spread is not None)
    for rules in PRODUCTS.values():
        # O título no teto, com o CDI igual à SELIC, e o IR da faixa final
        earned = (1 + daily * rules.rate_cap) ** BUSINESS_DAYS_PER_YEAR - 1
        buyer = earned * (1 - income_tax_rate(rules.investment_type, 3650))
        # O banco deixa o dinheiro rendendo a SELIC, e o prejuízo abate o imposto inteiro
        owner = (selic - earned) * (1 - BANK_RATE)
        assert buyer + owner < loan
