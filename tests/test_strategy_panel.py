"""O painel da estratégia lê o histórico da carteira do jogador na partida."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from sqlalchemy import Engine

from backend.core import repository
from backend.core.enum import AssetClass
from backend.features.strategy.panel import build_panel
from tests.fakes import client, simulation_settings, snapshot_row, stats_for

SINCE = date(2020, 1, 6)
NEXT_DAY = date(2020, 1, 7)


def _save_curve(
    simulation_id: int, player_id: int, start: Decimal, end: Decimal
) -> None:
    for day, equity in ((SINCE, start), (NEXT_DAY, end)):
        snapshots = [
            snapshot_row(
                player_id,
                day,
                equity=equity,
                equity_by_class={AssetClass.STOCK: equity},
            )
        ]
        repository.snapshot.create_many(
            simulation_id, snapshots, stats_for(snapshots, simulation_id)
        )


def test_panel_return_comes_from_the_portfolio_of_the_player(database: Engine):
    ana = repository.user.create_user(client("Ana"), "Ana")
    zed = repository.user.create_user(client("Zed"), "Zed")
    simulation_id = repository.simulation.create_simulation(simulation_settings())
    # Zed abre primeiro: a carteira da Ana tem id diferente do user_id dela
    repository.player.create(simulation_id, {zed.id: "chart-1"})
    repository.player.create(simulation_id, {ana.id: "chart-2"})
    player_of_user = repository.player.ids(simulation_id)
    assert player_of_user[ana.id] != ana.id
    _save_curve(simulation_id, player_of_user[zed.id], Decimal(1000), Decimal(900))
    _save_curve(simulation_id, player_of_user[ana.id], Decimal(1000), Decimal(1100))

    panel = build_panel(simulation_id, player_of_user[ana.id], SINCE)

    assert panel.return_pct == Decimal("0.1")
