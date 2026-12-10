"""unify players

Revision ID: d7f3a2c91b58
Revises: c4a8e1b7d526
Create Date: 2026-12-10 14:00:00.000000
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

from backend.core.enum import PlayerKind

revision: str = "d7f3a2c91b58"
down_revision: str | Sequence[str] | None = "c4a8e1b7d526"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

PLAYER_KIND = postgresql.ENUM(
    *(kind.value for kind in PlayerKind), name="player_kind", create_type=False
)

# As tabelas de evento: (simulation_id, player_id) aponta para o jogador da mesma partida
EVENT_TABLES = ("event_cashflow", "event_equity", "event_fixed_income", "event_credit")

# As tabelas do jogador na partida, chaveadas por (simulation_id, user_id) antes
PLAYER_TABLES = ("profession_periods", "profession_states", "real_estate_properties")


# Os tipos com usuário, cor, equipe e partido na época desta migration
KINDS_WITH_USER = (PlayerKind.BOT, PlayerKind.HUMAN)


def _kind_in() -> str:
    values = ", ".join(f"'{kind.value}'" for kind in KINDS_WITH_USER)
    return f"kind IN ({values})"


def _require_no_simulations(message: str) -> None:
    has_simulations = op.get_bind().execute(
        sa.text("SELECT EXISTS (SELECT 1 FROM simulations)")
    )
    if has_simulations.scalar():
        raise RuntimeError(message)


def _player_fk(table: str, name: str) -> None:
    op.create_foreign_key(
        name,
        table,
        "players",
        ["simulation_id", "player_id"],
        ["simulation_id", "id"],
        onupdate="CASCADE",
        ondelete="CASCADE",
    )


def upgrade() -> None:
    # Só a estrutura muda: o jogador da partida não nasce de linhas antigas
    _require_no_simulations(
        "A migration que junta o jogador da partida numa tabela só converte a "
        "estrutura e não migra partidas gravadas: esvazie as partidas antes."
    )
    PLAYER_KIND.create(op.get_bind(), checkfirst=False)
    op.create_table(
        "players",
        sa.Column(
            "id",
            sa.BigInteger(),
            sa.Identity(
                always=True,
                start=1,
                increment=1,
                minvalue=1,
                maxvalue=9223372036854775807,
                cycle=False,
                cache=1,
            ),
            nullable=False,
        ),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("kind", PLAYER_KIND, nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=True),
        sa.Column("client_id", sa.Uuid(), nullable=False),
        sa.Column("color", sa.Text(), nullable=True),
        sa.Column("team", sa.SmallInteger(), nullable=True),
        sa.Column("party", sa.Text(), nullable=True),
        sa.Column("starting_cash", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("founding_ban_lifted_on", sa.Date(), nullable=True),
        sa.Column(
            "forced_layoff_days",
            postgresql.ARRAY(sa.Date()),
            server_default=sa.text("'{}'::date[]"),
            nullable=False,
        ),
        sa.CheckConstraint("team BETWEEN 1 AND 10", name="players_team_check"),
        sa.CheckConstraint(
            f"(user_id IS NOT NULL) = ({_kind_in()})",
            name="players_user_by_kind_check",
        ),
        sa.CheckConstraint(
            f"(color IS NOT NULL) = ({_kind_in()})",
            name="players_color_by_kind_check",
        ),
        sa.CheckConstraint(
            f"({_kind_in()}) OR (team IS NULL AND party IS NULL)",
            name="players_team_party_by_kind_check",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="players_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name="players_user_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="players_pkey"),
        sa.UniqueConstraint(
            "simulation_id", "client_id", name="players_simulation_id_client_id_key"
        ),
        sa.UniqueConstraint(
            "simulation_id", "color", name="players_simulation_id_color_key"
        ),
        sa.UniqueConstraint(
            "simulation_id", "user_id", name="players_simulation_id_user_id_key"
        ),
        sa.UniqueConstraint("simulation_id", "id", name="players_simulation_id_id_key"),
        sa.UniqueConstraint("id", "kind", name="players_id_kind_key"),
    )
    op.create_index(
        "players_sovereign_fund_key",
        "players",
        ["simulation_id"],
        unique=True,
        postgresql_where=sa.text(f"kind = '{PlayerKind.SOVEREIGN_FUND.value}'"),
    )

    # Eventos e snapshots: a carteira vira o jogador, com a chave composta pela partida
    for table in EVENT_TABLES:
        op.drop_index(f"{table}_simulation_portfolio_idx", table_name=table)
        op.drop_constraint(f"{table}_portfolio_id_fkey", table, type_="foreignkey")
        op.alter_column(table, "portfolio_id", new_column_name="player_id")
        op.create_index(
            f"{table}_simulation_player_idx",
            table,
            ["simulation_id", "player_id", "event_date"],
            unique=False,
        )
        _player_fk(table, f"{table}_player_fkey")
    op.drop_constraint("snapshots_portfolio_id_fkey", "snapshots", type_="foreignkey")
    op.alter_column("snapshots", "portfolio_id", new_column_name="player_id")
    _player_fk("snapshots", "snapshots_player_fkey")

    # A reserva da oferta estatal aponta para o jogador; a chave composta dela fica para depois
    op.drop_constraint(
        "state_offer_reservations_portfolio_id_fkey",
        "state_offer_reservations",
        type_="foreignkey",
    )
    op.alter_column(
        "state_offer_reservations", "portfolio_id", new_column_name="player_id"
    )
    op.create_foreign_key(
        "state_offer_reservations_player_id_fkey",
        "state_offer_reservations",
        "players",
        ["player_id"],
        ["id"],
        onupdate="CASCADE",
        ondelete="CASCADE",
    )

    # Profissão e imóveis: (simulation_id, user_id) vira (simulation_id, player_id)
    op.drop_index(
        "real_estate_properties_player_idx", table_name="real_estate_properties"
    )
    for table in PLAYER_TABLES:
        op.drop_constraint(f"{table}_player_fkey", table, type_="foreignkey")
        op.alter_column(
            table,
            "user_id",
            new_column_name="player_id",
            type_=sa.BigInteger(),
            existing_type=sa.Integer(),
            existing_nullable=False,
        )
        _player_fk(table, f"{table}_player_fkey")
    op.create_index(
        "real_estate_properties_player_idx",
        "real_estate_properties",
        ["simulation_id", "player_id"],
        unique=False,
    )

    # A gestora é o subtipo FUND do jogador: o id dela é o do jogador
    op.drop_constraint("funds_portfolio_id_fkey", "funds", type_="foreignkey")
    op.drop_constraint("funds_portfolio_id_key", "funds", type_="unique")
    op.drop_column("funds", "portfolio_id")
    op.drop_column("funds", "client_id")
    op.execute("ALTER TABLE funds ALTER COLUMN id DROP IDENTITY")
    op.add_column("funds", sa.Column("kind", PLAYER_KIND, nullable=False))
    op.create_check_constraint(
        "funds_kind_check", "funds", f"kind = '{PlayerKind.FUND.value}'"
    )
    op.create_foreign_key(
        "funds_player_fkey",
        "funds",
        "players",
        ["simulation_id", "id"],
        ["simulation_id", "id"],
        onupdate="CASCADE",
        ondelete="CASCADE",
    )
    op.create_foreign_key(
        "funds_player_kind_fkey",
        "funds",
        "players",
        ["id", "kind"],
        ["id", "kind"],
        onupdate="CASCADE",
        ondelete="CASCADE",
    )

    op.drop_table("sovereign_funds")
    op.drop_table("portfolios")
    op.drop_table("simulation_players")


def downgrade() -> None:
    _require_no_simulations(
        "A volta do jogador da partida para as tabelas separadas converte só a "
        "estrutura e não migra partidas gravadas: esvazie as partidas antes."
    )
    op.create_table(
        "simulation_players",
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("color", sa.Text(), nullable=False),
        sa.Column("team", sa.SmallInteger(), nullable=True),
        sa.Column("party", sa.Text(), nullable=True),
        sa.Column("founding_ban_lifted_on", sa.Date(), nullable=True),
        sa.Column(
            "forced_layoff_days",
            postgresql.ARRAY(sa.Date()),
            server_default=sa.text("'{}'::date[]"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "team BETWEEN 1 AND 10", name="simulation_players_team_check"
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="simulation_players_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name="simulation_players_user_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint(
            "simulation_id", "user_id", name="simulation_players_pkey"
        ),
        sa.UniqueConstraint(
            "simulation_id", "color", name="simulation_players_simulation_id_color_key"
        ),
    )
    op.create_table(
        "portfolios",
        sa.Column(
            "id",
            sa.BigInteger(),
            sa.Identity(
                always=True,
                start=1,
                increment=1,
                minvalue=1,
                maxvalue=9223372036854775807,
                cycle=False,
                cache=1,
            ),
            nullable=False,
        ),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("starting_cash", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="portfolios_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name="portfolios_user_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="portfolios_pkey"),
        sa.UniqueConstraint(
            "simulation_id", "user_id", name="portfolios_simulation_id_user_id_key"
        ),
    )
    op.create_table(
        "sovereign_funds",
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("portfolio_id", sa.BigInteger(), nullable=False),
        sa.Column("client_id", sa.Uuid(), nullable=False),
        sa.ForeignKeyConstraint(
            ["portfolio_id"],
            ["portfolios.id"],
            name="sovereign_funds_portfolio_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="sovereign_funds_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("simulation_id", name="sovereign_funds_pkey"),
        sa.UniqueConstraint("portfolio_id", name="sovereign_funds_portfolio_id_key"),
    )

    op.drop_constraint("funds_player_kind_fkey", "funds", type_="foreignkey")
    op.drop_constraint("funds_player_fkey", "funds", type_="foreignkey")
    op.drop_constraint("funds_kind_check", "funds", type_="check")
    op.drop_column("funds", "kind")
    op.execute(
        "ALTER TABLE funds ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY "
        "(START WITH 1 INCREMENT BY 1 MINVALUE 1 MAXVALUE 9223372036854775807 "
        "NO CYCLE CACHE 1)"
    )
    op.add_column("funds", sa.Column("portfolio_id", sa.BigInteger(), nullable=False))
    op.add_column("funds", sa.Column("client_id", sa.Uuid(), nullable=False))
    op.create_foreign_key(
        "funds_portfolio_id_fkey",
        "funds",
        "portfolios",
        ["portfolio_id"],
        ["id"],
        onupdate="CASCADE",
        ondelete="CASCADE",
    )
    op.create_unique_constraint("funds_portfolio_id_key", "funds", ["portfolio_id"])

    op.drop_index(
        "real_estate_properties_player_idx", table_name="real_estate_properties"
    )
    for table in PLAYER_TABLES:
        op.drop_constraint(f"{table}_player_fkey", table, type_="foreignkey")
        op.alter_column(
            table,
            "player_id",
            new_column_name="user_id",
            type_=sa.Integer(),
            existing_type=sa.BigInteger(),
            existing_nullable=False,
        )
        op.create_foreign_key(
            f"{table}_player_fkey",
            table,
            "simulation_players",
            ["simulation_id", "user_id"],
            ["simulation_id", "user_id"],
            onupdate="CASCADE",
            ondelete="CASCADE",
        )
    op.create_index(
        "real_estate_properties_player_idx",
        "real_estate_properties",
        ["simulation_id", "user_id"],
        unique=False,
    )

    op.drop_constraint(
        "state_offer_reservations_player_id_fkey",
        "state_offer_reservations",
        type_="foreignkey",
    )
    op.alter_column(
        "state_offer_reservations", "player_id", new_column_name="portfolio_id"
    )
    op.create_foreign_key(
        "state_offer_reservations_portfolio_id_fkey",
        "state_offer_reservations",
        "portfolios",
        ["portfolio_id"],
        ["id"],
        onupdate="CASCADE",
        ondelete="CASCADE",
    )

    op.drop_constraint("snapshots_player_fkey", "snapshots", type_="foreignkey")
    op.alter_column("snapshots", "player_id", new_column_name="portfolio_id")
    op.create_foreign_key(
        "snapshots_portfolio_id_fkey",
        "snapshots",
        "portfolios",
        ["portfolio_id"],
        ["id"],
        onupdate="CASCADE",
        ondelete="CASCADE",
    )
    for table in EVENT_TABLES:
        op.drop_index(f"{table}_simulation_player_idx", table_name=table)
        op.drop_constraint(f"{table}_player_fkey", table, type_="foreignkey")
        op.alter_column(table, "player_id", new_column_name="portfolio_id")
        op.create_index(
            f"{table}_simulation_portfolio_idx",
            table,
            ["simulation_id", "portfolio_id", "event_date"],
            unique=False,
        )
        op.create_foreign_key(
            f"{table}_portfolio_id_fkey",
            table,
            "portfolios",
            ["portfolio_id"],
            ["id"],
            onupdate="CASCADE",
            ondelete="CASCADE",
        )

    op.drop_index("players_sovereign_fund_key", table_name="players")
    op.drop_table("players")
    PLAYER_KIND.drop(op.get_bind(), checkfirst=False)
