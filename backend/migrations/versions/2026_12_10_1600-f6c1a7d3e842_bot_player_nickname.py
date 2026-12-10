"""bot player nickname

Revision ID: f6c1a7d3e842
Revises: e5b9c4a8d163
Create Date: 2026-12-10 16:00:00.000000
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "f6c1a7d3e842"
down_revision: str | Sequence[str] | None = "e5b9c4a8d163"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _require_no_simulations(message: str) -> None:
    has_simulations = op.get_bind().execute(
        sa.text("SELECT EXISTS (SELECT 1 FROM simulations)")
    )
    if has_simulations.scalar():
        raise RuntimeError(message)


def _require_no_bot_users(message: str) -> None:
    has_bot_users = op.get_bind().execute(
        sa.text("SELECT EXISTS (SELECT 1 FROM users WHERE is_bot)")
    )
    if has_bot_users.scalar():
        raise RuntimeError(message)


def upgrade() -> None:
    # Só a estrutura muda: bots em users e partidas gravadas não migram
    _require_no_simulations(
        "A migration que tira o bot de users converte só a estrutura e não migra "
        "partidas gravadas: esvazie as partidas antes."
    )
    _require_no_bot_users(
        "A migration que tira o bot de users converte só a estrutura e não migra "
        "bots gravados em users: remova-os antes."
    )
    op.add_column("players", sa.Column("nickname", sa.Text(), nullable=True))
    op.drop_constraint("players_user_by_kind_check", "players", type_="check")
    op.drop_constraint("players_color_by_kind_check", "players", type_="check")
    op.drop_constraint("players_team_party_by_kind_check", "players", type_="check")
    op.create_check_constraint(
        "players_user_by_kind_check",
        "players",
        "(user_id IS NOT NULL) = (kind IN ('HUMAN'))",
    )
    op.create_check_constraint(
        "players_nickname_by_kind_check",
        "players",
        "(nickname IS NOT NULL) = (kind IN ('BOT'))",
    )
    op.create_check_constraint(
        "players_color_by_kind_check",
        "players",
        "(color IS NOT NULL) = (kind IN ('BOT', 'HUMAN'))",
    )
    op.create_check_constraint(
        "players_team_party_by_kind_check",
        "players",
        "(kind IN ('BOT', 'HUMAN')) OR (team IS NULL AND party IS NULL)",
    )
    op.drop_index(
        "users_nickname_key", table_name="users", postgresql_where=sa.text("NOT is_bot")
    )
    op.drop_column("users", "is_bot")
    op.create_unique_constraint("users_nickname_key", "users", ["nickname"])


def downgrade() -> None:
    _require_no_simulations(
        "A volta do bot para users converte só a estrutura e não migra partidas "
        "gravadas: esvazie as partidas antes."
    )
    op.drop_constraint("users_nickname_key", "users", type_="unique")
    op.add_column(
        "users",
        sa.Column(
            "is_bot", sa.Boolean(), server_default=sa.text("false"), nullable=False
        ),
    )
    op.create_index(
        "users_nickname_key",
        "users",
        ["nickname"],
        unique=True,
        postgresql_where=sa.text("NOT is_bot"),
    )
    op.drop_constraint("players_team_party_by_kind_check", "players", type_="check")
    op.drop_constraint("players_color_by_kind_check", "players", type_="check")
    op.drop_constraint("players_nickname_by_kind_check", "players", type_="check")
    op.drop_constraint("players_user_by_kind_check", "players", type_="check")
    op.drop_column("players", "nickname")
    op.create_check_constraint(
        "players_user_by_kind_check",
        "players",
        "(user_id IS NOT NULL) = (kind IN ('BOT', 'HUMAN'))",
    )
    op.create_check_constraint(
        "players_color_by_kind_check",
        "players",
        "(color IS NOT NULL) = (kind IN ('BOT', 'HUMAN'))",
    )
    op.create_check_constraint(
        "players_team_party_by_kind_check",
        "players",
        "(kind IN ('BOT', 'HUMAN')) OR (team IS NULL AND party IS NULL)",
    )
