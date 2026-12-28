"""Resgate e venda cotados com a partida de verdade: o pregão entrega a prévia nova."""

from __future__ import annotations

from decimal import Decimal

import pytest

from tests.fakes import connect_tab
from tests.test_paused_trading import paused_match  # noqa: F401


def test_the_open_quotes_follow_the_day_and_selling_the_whole_title_leaves_nothing(
    paused_match,  # noqa: F811
    monkeypatch: pytest.MonkeyPatch,
):
    sim, users, http = paused_match
    player = users[0]
    http.cookies.set("client_id", str(player.client_id))
    title = next(
        t["asset_uuid"]
        for t in http.get("/api/treasury").json()["titles"]
        if t["name"].startswith("Tesouro Prefixado")
    )
    cdb = next(
        a["asset_uuid"]
        for a in http.get("/api/fixed-income").json()
        if a["daily_liquidity"]
    )
    for asset in (title, cdb):
        bought = http.post(f"/api/fixed-income/{asset}/buy", json={"quantity": "1000"})
        assert bought.status_code == 204, bought.text

    sale = f"treasury_sale_preview:{title}"
    whole = f"redemption_quote_preview:{cdb}/all"
    typed = f"redemption_quote_preview:{cdb}"
    sent = connect_tab(monkeypatch, player.client_id, [sale, whole, typed])
    asked = http.get(f"/api/treasury/{title}/quote")
    assert asked.status_code == 200, asked.text
    assert asked.json()["full"] is True
    for params in ({}, {"amount": "100"}):
        redemption = http.get(f"/api/fixed-income/{cdb}/redemption", params=params)
        assert redemption.status_code == 200, redemption.text
    sent.clear()

    sim.next_tick()

    notices = dict(sent)
    assert notices[sale]["amount"] is None
    assert notices[sale]["preview"]["full"] is True
    assert notices[sale]["preview"]["amount"] != asked.json()["amount"]
    assert notices[whole]["amount"] is None
    assert notices[whole]["preview"]["full"] is True
    assert Decimal(notices[typed]["amount"]) == 100
    assert Decimal(notices[typed]["preview"]["net_amount"]) == pytest.approx(
        Decimal(100), abs=Decimal("0.01")
    )
    sent.clear()

    # O preço andou desde a cotação da abertura, e o pedido sem valor leva o título todo
    assert http.post(f"/api/treasury/{title}/sell", json={}).status_code == 204
    assert http.get("/api/treasury/positions").json() == []
    [gone] = [payload for event, payload in sent if event == sale]
    assert gone["preview"] is None
    assert gone["refused"]


def _buy_liquid_cdb(http) -> str:
    cdb = next(
        a["asset_uuid"]
        for a in http.get("/api/fixed-income").json()
        if a["daily_liquidity"]
    )
    bought = http.post(f"/api/fixed-income/{cdb}/buy", json={"quantity": "1000"})
    assert bought.status_code == 204, bought.text
    return cdb


def test_redeeming_without_a_value_takes_what_the_title_pays_on_the_day(
    paused_match,  # noqa: F811
):
    sim, users, http = paused_match
    player = users[0]
    http.cookies.set("client_id", str(player.client_id))
    cdb = _buy_liquid_cdb(http)
    url = f"/api/fixed-income/{cdb}"
    opened = http.get(f"{url}/redemption").json()
    for _ in range(5):
        sim.next_tick()

    quote = http.get(f"{url}/redemption").json()
    assert quote["full"] is True
    assert quote["amount"] == quote["net_amount"] != opened["amount"]
    cash = sim.get_cash(player.client_id)
    redeemed = http.post(f"{url}/redeem", json={})

    assert redeemed.status_code == 200, redeemed.text
    assert sim.get_cash(player.client_id) - cash == Decimal(quote["net_amount"])
    assert sim.get_fixed_positions(player.client_id) == {}


def test_collateral_keeps_part_of_the_title_out_of_the_quote_and_the_redemption(
    paused_match,  # noqa: F811
    monkeypatch: pytest.MonkeyPatch,
):
    sim, users, http = paused_match
    player = users[0]
    http.cookies.set("client_id", str(player.client_id))
    cdb = _buy_liquid_cdb(http)
    url = f"/api/fixed-income/{cdb}"
    monkeypatch.setattr(
        sim._engine.fixed_broker, "blocked_source", lambda _client: Decimal(600)
    )

    quote = http.get(f"{url}/redemption").json()
    available = Decimal(quote["available_amount"])
    assert available == Decimal(quote["max_amount"]) - 600
    assert Decimal(quote["amount"]) == available
    assert Decimal(quote["net_amount"]) == available
    assert quote["full"] is False
    over = {"amount": str(available + 1)}
    assert http.get(f"{url}/redemption", params=over).json()["net_amount"] is None
    refused = http.post(f"{url}/redeem", json=over)
    assert refused.status_code == 422
    assert "bloqueado como garantia" in refused.json()["detail"]

    cash = sim.get_cash(player.client_id)
    assert http.post(f"{url}/redeem", json={}).status_code == 200
    assert sim.get_cash(player.client_id) - cash == available
    assert sim.get_fixed_positions(player.client_id) != {}

    # O que sobrou vale menos que o bloqueio: nada fica livre
    quote = http.get(f"{url}/redemption").json()
    assert Decimal(quote["available_amount"]) == 0
    assert Decimal(quote["max_amount"]) > 0
    assert quote["net_amount"] is None
    refused = http.post(f"{url}/redeem", json={})
    assert refused.status_code == 422
    assert "bloqueado como garantia" in refused.json()["detail"]
