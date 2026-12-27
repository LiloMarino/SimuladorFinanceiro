"""As contas do histórico patrimonial da gestora e da propagação da aquisição hostil."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from backend.core.dto.venture import (
    VentureDayDTO,
)
from backend.features.funds.eliminations import propagate_to_teams
from backend.features.funds.patrimonial_history import patrimonial_history

SIM = 1

Founders = list[tuple[int, int, str, date | None]]


def _day(
    when: int, nav: str, quotas: int, fee: str = "0", loan: str = "0"
) -> VentureDayDTO:
    return VentureDayDTO(
        day=date(2020, 1, when),
        nav=Decimal(nav),
        quotas=Decimal(quotas),
        traded_quantity=Decimal(0),
        traded_value=Decimal(0),
        ranking_price=Decimal(nav),
        payable=Decimal(fee),
        loan_debt=Decimal(loan),
    )


def test_patrimonial_history_is_nav_times_quotas_with_the_debt_summed():
    history = patrimonial_history([_day(6, "10", 100, fee="5", loan="20")])

    [point] = history
    assert point.total_networth == Decimal(1000)
    assert point.total_contribution == Decimal(1000)
    assert point.total_debt == Decimal(25)
    # A gestora não tem renda variável, renda fixa, caixa nem conta travada
    assert (point.total_equity, point.total_fixed, point.total_cash) == (0, 0, 0)
    assert point.total_locked == 0


def test_contribution_adds_the_quota_change_at_the_nav_of_the_day():
    history = patrimonial_history(
        [_day(6, "10", 100), _day(7, "12", 150), _day(8, "11", 120)]
    )

    # 1.000, depois 50 cotas a R$ 12 entram, depois 30 cotas a R$ 11 saem
    assert [p.total_contribution for p in history] == [1000, 1600, 1270]
    assert [p.total_networth for p in history] == [1000, 1800, 1320]


def test_patrimonial_history_of_no_days_is_empty():
    assert patrimonial_history([]) == []


def test_removal_spreads_to_the_whole_team_on_the_same_day():
    founders: Founders = [(SIM, 1, "Ana", date(2020, 3, 2))]
    members = [(SIM, 1, 7, "Ana"), (SIM, 2, 7, "Bia"), (SIM, 3, 8, "Caio")]

    eliminated = propagate_to_teams(founders, members)

    assert sorted(eliminated) == [
        (SIM, 1, "Ana", date(2020, 3, 2)),
        (SIM, 2, "Bia", date(2020, 3, 2)),
    ]


def test_a_member_removed_earlier_keeps_the_earliest_day():
    founders: Founders = [
        (SIM, 1, "Ana", date(2020, 3, 2)),
        (SIM, 2, "Bia", date(2020, 2, 3)),
    ]
    members = [(SIM, 1, 7, "Ana"), (SIM, 2, 7, "Bia")]

    eliminated = propagate_to_teams(founders, members)

    assert sorted(eliminated) == [
        (SIM, 1, "Ana", date(2020, 2, 3)),
        (SIM, 2, "Bia", date(2020, 2, 3)),
    ]


def test_a_founder_without_a_team_is_eliminated_alone():
    founders: Founders = [(SIM, 1, "Ana", date(2020, 3, 2)), (SIM, 9, "Zed", None)]

    assert propagate_to_teams(founders, []) == [(SIM, 1, "Ana", date(2020, 3, 2))]
