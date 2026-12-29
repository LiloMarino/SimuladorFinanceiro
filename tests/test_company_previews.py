"""As prévias da empresa com a partida de verdade: o dono recebe o número novo com o dia e com a
dívida que a sala compra."""

from __future__ import annotations

from typing import Any

import pytest

from tests.fakes import connect_tab
from tests.test_companies import client_of, next_month
from tests.test_company_debt import CAPITAL, D, Room, buy, found, issue, open_room
from tests.test_simulation_loader import started  # noqa: F401


@pytest.fixture
def room(started) -> Room:  # noqa: F811
    return open_room()


def test_the_open_plan_and_debt_previews_follow_the_debt_sold_and_the_day(
    room: Room, monkeypatch: pytest.MonkeyPatch
):
    sim, ana, beto, _ = room
    company = found(sim, ana, CAPITAL)
    issue(sim, company, D(150_000))
    company_id = company.terms.id
    path = f"/api/companies/{company_id}"
    plan_query = {
        "price": "100",
        "production": 500,
        "quality_budget": "0",
        "payout": "0",
    }
    api = client_of(sim)(ana)
    events = [
        f"company_plan_preview:{company_id}",
        f"company_debt_preview:{company_id}",
    ]
    sent = connect_tab(monkeypatch, ana.client_id, events)

    def read() -> tuple[Any, Any]:
        plan = api.get(f"{path}/plan-preview", params=plan_query)
        debt = api.get(
            f"{path}/debt/preview", params={"volume": "40000", "term_months": 24}
        )
        assert plan.status_code == 200, plan.text
        assert debt.status_code == 200, debt.text
        return plan.json(), debt.json()

    plan, debt = read()
    sent.clear()

    # A compra de outro jogador muda a dívida com o jogo parado
    buy(sim, beto, company, D(150_000))

    notices = dict(sent)
    sold_plan = notices[events[0]]["preview"]
    sold_debt = notices[events[1]]["preview"]
    assert D(sold_plan["profit"]) < D(plan["profit"])
    assert sold_debt["grade_after"] != debt["grade_after"]
    assert notices[events[0]]["request"]["production"] == 500
    assert D(notices[events[1]]["volume"]) == 40_000
    sent.clear()

    next_month(sim)

    latest = dict(sent)
    plan_on_screen = latest.get(events[0], notices[events[0]])["preview"]
    debt_on_screen = latest.get(events[1], notices[events[1]])["preview"]
    assert events[0] in latest
    assert (plan_on_screen, debt_on_screen) == read()
