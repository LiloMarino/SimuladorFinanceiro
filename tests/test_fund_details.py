"""Os cálculos puros da página da gestora: controle, composição e posições."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import cast

import pytest

from backend.core.dto.events.cashflow import CashflowEventDTO
from backend.core.dto.fund import (
    FundDTO,
)
from backend.core.dto.player import PlayerDTO
from backend.core.dto.venture import (
    VentureOfferSaleDTO,
)
from backend.core.enum import CashflowEventType, PlayerKind
from backend.core.venture_account import VentureAccount
from backend.features.funds import fund_details
from backend.features.funds.fund_book import Fund, FundBook
from backend.features.funds.fund_details import (
    FundDetailsBuilder,
    Line,
    composition_of,
    control_quotas,
    positions_of,
)
from backend.features.funds.fund_estimate import IssuanceEstimator
from backend.features.simulation.simulation_engine import SimulationEngine
from backend.features.ventures import share_views
from backend.features.ventures.views import holders, offer_buyers
from tests.fakes import client

LINES: list[Line] = [
    ("PETR4", "Petrobras", "stocks", Decimal(10), Decimal(300)),
    (None, "Caixa", "cash", None, Decimal(100)),
    (None, "Tesouro Selic", "treasury", None, Decimal(500)),
    ("VALE3", "Vale", "stocks", Decimal(5), Decimal(100)),
]


@pytest.mark.parametrize(
    ("total", "expected"),
    [(100, 51), (101, 51), (1, 1), (2, 2), (1000, 501)],
)
def test_control_is_more_than_half_of_the_quotas(total: int, expected: int):
    assert control_quotas(Decimal(total)) == expected


def test_share_rules_carry_each_deadline_from_its_own_rule(
    monkeypatch: pytest.MonkeyPatch,
):
    monkeypatch.setattr(share_views, "OFFER_SESSIONS", 3)
    monkeypatch.setattr(share_views, "ASSEMBLY_SESSIONS", 7)
    monkeypatch.setattr(share_views, "INVITE_SESSIONS", 9)

    rules = share_views.share_rules()

    assert rules.offer_sessions == 3
    assert rules.assembly_sessions == 7
    assert rules.invite_sessions == 9


def test_control_of_fractional_quotas_rounds_the_half_down_before_adding_one():
    assert control_quotas(Decimal("100.6")) == 51


def test_positions_put_the_cash_first_and_the_rest_by_value():
    positions = positions_of(LINES)

    assert [p.name for p in positions] == [
        "Caixa",
        "Tesouro Selic",
        "Petrobras",
        "Vale",
    ]
    assert positions[2].quantity == 10
    assert positions[2].ticker == "PETR4"


def test_positions_carry_the_fraction_of_the_whole_portfolio():
    positions = positions_of(LINES)

    assert [p.fraction for p in positions] == [
        Decimal("0.1"),
        Decimal("0.5"),
        Decimal("0.3"),
        Decimal("0.1"),
    ]


def test_composition_sums_by_class_in_a_fixed_order():
    composition = composition_of(LINES)

    assert [(c.asset_class, c.value, c.fraction) for c in composition] == [
        ("cash", Decimal(100), Decimal("0.1")),
        ("stocks", Decimal(400), Decimal("0.4")),
        ("fixed_income", Decimal(0), Decimal(0)),
        ("treasury", Decimal(500), Decimal("0.5")),
    ]


def test_composition_of_an_empty_portfolio_is_all_zero():
    composition = composition_of([])

    assert len(composition) == 4
    assert {c.fraction for c in composition} == {Decimal(0)}


# =========================
# Desempenho, taxas e quem tem as cotas
# =========================

TODAY = date(2004, 9, 1)
COLORS = {1: "chart-1", 2: "chart-2"}


def builder() -> FundDetailsBuilder:
    engine = SimpleNamespace(
        credit_book=SimpleNamespace(loan_debt=lambda *_args: Decimal(0)),
        leverage=SimpleNamespace(loans=lambda *_args: Decimal(0)),
        short_obligation=lambda *_args: Decimal(0),
        derivatives=SimpleNamespace(book=lambda *_args: SimpleNamespace(positions={})),
    )
    return FundDetailsBuilder(
        cast("FundBook", None),
        cast("SimulationEngine", engine),
        1,
        lambda: COLORS,
        cast("IssuanceEstimator", None),
    )


def fund_with(**terms: object) -> Fund:
    base: dict[str, object] = {
        "id": 1,
        "ticker": "AURA11",
        "stock_id": 1,
        "client_id": client("aura"),
        "founder_player_id": 1,
        "manager_player_id": 1,
        "name": "Aura",
        "quotas": Decimal(0),
        "maker_quotas": Decimal(0),
        "maker_cash": Decimal(0),
        "offer_remaining": None,
        "listed_on": None,
        "offer_quotas": None,
        "offer_price": None,
        "offer_closed_on": None,
        "management_fee": Decimal("0.12"),
        "performance_fee": Decimal("0.10"),
        "pending_management_fee": None,
        "pending_performance_fee": None,
        "pending_from": None,
        "high_water_mark": None,
        "high_water_mark_on": None,
        "last_performance_on": None,
    }
    base.update(terms)
    dto = FundDTO(**base)  # type: ignore[arg-type]
    return Fund(
        terms=dto,
        account=VentureAccount(
            client_id=dto.client_id,
            quotas=Decimal(110),
            maker_quotas=Decimal(10),
            cash_events=FundBook.cash_events,
        ),
    )


@pytest.fixture
def flat_cdi(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(fund_details, "cdi_growth", lambda start, end: Decimal("1.02"))


def test_fees_before_the_offer_have_no_performance_dates(flat_cdi):
    fund = fund_with()

    fees = builder()._fees(fund, None, TODAY, [])

    assert fees.management_monthly_estimate == 0
    assert fees.performance_estimate is None
    assert fees.next_performance_on is None
    assert fees.received_12m == 0


def test_fees_estimate_the_month_and_the_semester_from_the_water_mark(flat_cdi):
    fund = fund_with(
        listed_on=date(2004, 3, 2),
        high_water_mark=Decimal(100),
        high_water_mark_on=date(2004, 3, 2),
    )

    fees = builder()._fees(fund, Decimal(110), TODAY, [])

    # 12% ao ano: 1% ao mês sobre R$ 110 por cota nas 110 cotas em circulação, as do formador inclusive
    assert fees.management_monthly_estimate == Decimal("121.00")
    # Linha d'água de R$ 102 (100 corrigidos pelo CDI): 10% de R$ 8 por cota nas 110 cotas
    assert fees.performance_estimate == Decimal("88.00")
    assert fees.next_performance_on == date(2004, 9, 1)
    assert (fees.high_water_mark, fees.high_water_mark_on) == (
        Decimal(100),
        date(2004, 3, 2),
    )


def test_fees_received_in_twelve_months_are_split_by_the_quotas_in_circulation(
    flat_cdi,
):
    events = [
        CashflowEventDTO(
            player_id=1,
            simulation_id=1,
            event_date=day,
            event_type=CashflowEventType.FUND_MANAGEMENT_FEE,
            amount=Decimal(amount),
        )
        for day, amount in ((date(2003, 8, 1), "999"), (date(2004, 8, 2), "220"))
    ]

    fees = builder()._fees(fund_with(), None, TODAY, events)

    # Só a cobrada no último ano entra, dividida pelas 110 cotas
    assert (fees.received_12m, fees.received_12m_per_quota) == (220, 2)


def test_next_performance_counts_from_the_last_charge(flat_cdi):
    fund = fund_with(
        listed_on=date(2004, 3, 2),
        high_water_mark=Decimal(100),
        high_water_mark_on=date(2004, 9, 1),
        last_performance_on=date(2004, 9, 1),
    )

    fees = builder()._fees(fund, Decimal(100), date(2004, 9, 2), [])

    assert fees.next_performance_on == date(2005, 3, 1)
    assert fees.performance_estimate == 0


def user(user_id: int, nickname: str, *, bot: bool = False) -> PlayerDTO:
    return PlayerDTO(
        id=user_id,
        user_id=None if bot else user_id,
        client_id=client(nickname),
        nickname=nickname,
        kind=PlayerKind.BOT if bot else PlayerKind.HUMAN,
    )


def sale(buyer: int | None, quotas: str) -> VentureOfferSaleDTO:
    return VentureOfferSaleDTO(
        day=date(2004, 3, 2),
        buyer_player_id=buyer,
        quotas=Decimal(quotas),
        price=Decimal(100),
        issuance_id=1,
    )


def test_buyers_list_players_by_quotas_and_sum_the_bots_in_one_line():
    users = [user(1, "ana"), user(2, "bruno"), user(3, "bot-a", bot=True)]
    users.append(user(4, "bot-b", bot=True))
    sales = [sale(1, "2"), sale(2, "5"), sale(3, "3"), sale(4, "4"), sale(1, "1")]

    result = offer_buyers(sales, users, COLORS)

    assert [(b.kind, b.nickname, b.quotas, b.color) for b in result] == [
        ("player", "bruno", 5, "chart-2"),
        ("player", "ana", 3, "chart-1"),
        ("bot", "Bots", 7, None),
    ]


def test_buyers_without_bots_have_no_bot_line():
    users = [user(1, "ana")]

    result = offer_buyers([sale(1, "2")], users, COLORS)

    assert [b.kind for b in result] == ["player"]
    assert offer_buyers([], users, COLORS) == []


def test_a_sale_without_buyer_is_the_market_maker():
    users = [user(1, "ana")]

    result = offer_buyers([sale(1, "2"), sale(None, "4")], users, COLORS)

    assert [(b.kind, b.player_id, b.nickname, b.quotas) for b in result] == [
        ("player", 1, "ana", 2),
        ("maker", None, "Formador de mercado", 4),
    ]


def test_holders_include_bots_and_the_maker_and_skip_empty_positions():
    users = [user(1, "ana"), user(2, "bruno"), user(3, "bot", bot=True)]
    sizes = {users[0].client_id: 60, users[1].client_id: 0, users[2].client_id: 30}
    positions = SimpleNamespace(
        get_positions=lambda c: {"AURA11": SimpleNamespace(size=Decimal(sizes[c]))}
    )
    engine = SimpleNamespace(broker=positions)

    result = holders(
        cast("SimulationEngine", engine),
        fund_with(),
        users,
        {1: "chart-1", 3: "chart-3"},
    )

    assert [(h.kind, h.nickname, h.quotas, h.color) for h in result] == [
        ("player", "ana", 60, "chart-1"),
        ("bot", "bot", 30, "chart-3"),
        ("maker", "Formador de mercado", 10, None),
    ]
    assert [h.share for h in result] == [
        Decimal(60) / 110,
        Decimal(30) / 110,
        Decimal(10) / 110,
    ]


def test_report_months_start_after_the_first_turn_that_follows_the_offer():
    fund = fund_with(listed_on=date(2004, 3, 10))

    months = FundDetailsBuilder.report_months(fund, date(2004, 6, 1))

    # O de junho só sai na virada de julho
    assert months == [date(2004, 3, 1), date(2004, 4, 1), date(2004, 5, 1)]


def test_a_fund_listed_on_the_turn_has_no_report_for_the_month_before_it():
    fund = fund_with(listed_on=date(2004, 4, 1))

    assert FundDetailsBuilder.report_months(fund, date(2004, 4, 20)) == []


def test_a_fund_without_offer_has_no_report_months():
    assert FundDetailsBuilder.report_months(fund_with(), TODAY) == []
