"""As prévias das estratégias com a partida de verdade: o sinal do rascunho e o salvo acompanham
o pregão, e a alocação acompanha a carteira."""

from __future__ import annotations

from typing import Any

import pytest
from fastapi import FastAPI

from backend.routes.strategy import strategy_router
from tests.fakes import connect_tab
from tests.test_paused_trading import paused_match  # noqa: F401

TICKER = "BANK_A"


def test_the_open_strategy_previews_follow_the_portfolio_and_the_day(
    paused_match,  # noqa: F811
    monkeypatch: pytest.MonkeyPatch,
):
    sim, users, http = paused_match
    player = users[0]
    assert isinstance(http.app, FastAPI)
    http.app.include_router(strategy_router)
    http.cookies.set("client_id", str(player.client_id))
    catalog = {
        strategy["key"]: {p["key"]: p["default"] for p in strategy["params"]}
        for strategy in http.get("/api/strategies").json()
    }
    draft = catalog["moving_average_cross"] | {"tickers": [TICKER]}
    saved = draft | {"short_window": 10}
    allocation = catalog["target_rebalance"] | {
        "targets": [
            {"target_pct": 40, "ticker": TICKER},
            {"target_pct": 60, "kind": "daily_cdi"},
        ]
    }
    events = [
        f"strategy_signal_preview:moving_average_cross/{TICKER}",
        f"strategy_signal_preview:moving_average_cross/{TICKER}/saved",
        "strategy_view_preview:target_rebalance",
    ]
    sent = connect_tab(monkeypatch, player.client_id, events)

    def read() -> list[Any]:
        answers = [
            http.post(
                "/api/strategies/moving_average_cross/signal",
                json={"params": params, "ticker": TICKER, "saved": is_saved},
            )
            for params, is_saved in ((draft, False), (saved, True))
        ]
        answers.append(
            http.post(
                "/api/strategies/target_rebalance/view", json={"params": allocation}
            )
        )
        assert [a.status_code for a in answers] == [200] * 3, [a.text for a in answers]
        return [a.json() for a in answers]

    opened = read()
    assert opened[2]["allocation"] is not None, opened[2]["errors"]
    sent.clear()

    # A compra muda a carteira com o jogo parado: só a alocação a lê
    bought = http.post(
        f"/api/variable-income/{TICKER}/orders",
        json={"action": "buy", "type": "market", "quantity": 100},
    )
    assert bought.status_code == 200, bought.text

    notices = {e: payload for e, payload in sent if e in events}
    assert list(notices) == [events[2]]
    assert notices[events[2]]["params"] == allocation
    assert notices[events[2]]["account"] is None
    assert notices[events[2]]["preview"] != opened[2]
    sent.clear()

    sim.next_tick()

    latest = {e: payload for e, payload in sent if e in events}
    assert latest[events[0]]["params"] == draft
    assert latest[events[1]]["params"] == saved
    on_screen = [latest[e]["preview"] for e in events if e in latest]
    fresh = read()
    assert opened[0]["errors"] == opened[1]["errors"] == {}
    assert on_screen[:2] == fresh[:2]
    assert latest.get(events[2], notices[events[2]])["preview"] == fresh[2]
