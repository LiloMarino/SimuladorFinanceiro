"""create simulation results and drop stored result from simulations

Revision ID: 0d2d3bb9cf29
Revises: 806903650271
Create Date: 2026-12-13 11:31:23.538662
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0d2d3bb9cf29"
down_revision: str | Sequence[str] | None = "806903650271"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "simulation_results",
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("as_of", sa.Date(), nullable=True),
        sa.Column("leader_reached_goal", sa.Boolean(), nullable=False),
        sa.Column("players_count", sa.Integer(), nullable=False),
        sa.Column("leader_name", sa.Text(), nullable=True),
        sa.Column("positions", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("last_standing", sa.Boolean(), nullable=False),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="simulation_results_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("simulation_id", name="simulation_results_pkey"),
    )
    # A classificação já guardada passa para a tabela nova com o dia que ela cobre
    op.execute(
        """
        INSERT INTO simulation_results (
            simulation_id, as_of, leader_reached_goal, players_count,
            leader_name, positions, last_standing
        )
        SELECT
            id,
            result_as_of,
            COALESCE((result ->> 'leader_reached_goal')::boolean, false),
            COALESCE((result ->> 'players_count')::integer, 0),
            result ->> 'leader_name',
            COALESCE(result -> 'positions', '{}'::jsonb),
            COALESCE((result ->> 'last_standing')::boolean, false)
        FROM simulations
        WHERE result IS NOT NULL
        """
    )
    op.drop_column("simulations", "result")
    op.drop_column("simulations", "result_as_of")


def downgrade() -> None:
    op.add_column(
        "simulations",
        sa.Column("result_as_of", sa.DATE(), autoincrement=False, nullable=True),
    )
    op.add_column(
        "simulations",
        sa.Column(
            "result",
            postgresql.JSONB(astext_type=sa.Text()),
            autoincrement=False,
            nullable=True,
        ),
    )
    op.execute(
        """
        UPDATE simulations
        SET result = jsonb_build_object(
                'leader_reached_goal', r.leader_reached_goal,
                'players_count', r.players_count,
                'leader_name', r.leader_name,
                'positions', r.positions,
                'last_standing', r.last_standing
            ),
            result_as_of = r.as_of
        FROM simulation_results r
        WHERE r.simulation_id = simulations.id
        """
    )
    op.create_check_constraint(
        "simulations_result_not_json_null_check",
        "simulations",
        "jsonb_typeof(result) <> 'null'",
    )
    op.drop_table("simulation_results")
