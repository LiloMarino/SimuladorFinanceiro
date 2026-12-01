"""O painel da estratégia lê o histórico da carteira do jogador na partida."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from sqlalchemy import Engine

from backend.core import repository
from backend.features.strategy.panel import build_panel
from tests.fakes import client, simulation_settings

SINCE = date(2020, 1, 6)
NEXT_DAY = date(2020, 1, 7)


def _save_curve(
    simulation_id: int, portfolio_id: int, start: Decimal, end: Decimal
) -> None:
    for day, equity in ((SINCE, start), (NEXT_DAY, end)):
        repository.snapshot.create_snapshot(
            simulation_id,
            portfolio_id,
            day,
            equity,
            Decimal(0),
            Decimal(0),
            {},
            Decimal(0),
        )


def test_panel_return_comes_from_the_portfolio_of_the_player(database: Engine):
    ana = repository.user.create_user(client("Ana"), "Ana")
    zed = repository.user.create_user(client("Zed"), "Zed")
    simulation_id = repository.simulation.create_simulation(simulation_settings())
    # Zed abre primeiro: a carteira da Ana tem id diferente do user_id dela
    repository.simulation_player.save(
        simulation_id, {zed.id: "chart-1", ana.id: "chart-2"}
    )
    repository.portfolio.create(simulation_id, [zed.id])
    repository.portfolio.create(simulation_id, [ana.id])
    portfolios = repository.portfolio.ids(simulation_id)
    assert portfolios[ana.id] != ana.id
    _save_curve(simulation_id, portfolios[zed.id], Decimal(1000), Decimal(900))
    _save_curve(simulation_id, portfolios[ana.id], Decimal(1000), Decimal(1100))

    panel = build_panel(simulation_id, ana.id, SINCE)

    assert panel.return_pct == Decimal("0.1")
