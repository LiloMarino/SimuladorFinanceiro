"""create scenarios

Revision ID: 173e9beb8b68
Revises: d6b4f9a1e273
Create Date: 2026-12-16 02:58:47.753020
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "173e9beb8b68"
down_revision: str | Sequence[str] | None = "d6b4f9a1e273"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# Regras comuns aos cenários: Clássica por patrimônio, sem aporte, sem impacto de preço,
# sem rumores e sem expansões. O que não está aqui vem do padrão ao carregar.
_BASE_RULES: dict[str, object] = {
    "monthly_contribution": "0",
    "game_type": "CLASSIC",
    "victory_criterion": "NETWORTH",
    "player_grouping": "INDIVIDUAL",
    "price_impact_enabled": False,
    "rumors_enabled": False,
    "government_enabled": False,
    "funds_enabled": False,
}


def _above(value: str) -> dict[str, object]:
    return {"kind": "NETWORTH_ABOVE", "value": value}


_BEATS_CDI: dict[str, object] = {"kind": "BEATS_CDI", "value": None}


def _drawdown(value: str) -> dict[str, object]:
    return {"kind": "MAX_DRAWDOWN_BELOW", "value": value}


def _medals(
    bronze: list[dict[str, object]],
    silver: list[dict[str, object]],
    gold: list[dict[str, object]],
) -> list[dict[str, object]]:
    return [
        {"tier": "BRONZE", "conditions": bronze},
        {"tier": "SILVER", "conditions": silver},
        {"tier": "GOLD", "conditions": gold},
    ]


# Os cenários que vêm com o app, do mais fácil ao mais difícil. O bronze é alcançável
# por quem não errou feio; o ouro pede decisão boa, e nenhum é cumprido parado no caixa.
BUILT_IN_SCENARIOS: list[dict[str, object]] = [
    {
        "name": "Crise de 2008",
        "difficulty": 1,
        "opening": (
            "Setembro de 2008. A crise das hipotecas nos Estados Unidos já derrubou "
            "bancos grandes, e a bolsa brasileira vem caindo desde maio. Ninguém sabe "
            "até onde vai a queda nem quando o mercado volta. Você tem R$ 100 mil e até "
            "o fim de 2010 para atravessar a crise."
        ),
        "config": {
            **_BASE_RULES,
            "start_date": "2008-09-01",
            "end_date": "2010-12-31",
            "starting_cash": "100000",
            "goal_net_worth": "200000",
        },
        "medals": _medals(
            [_above("100000")],
            [_BEATS_CDI],
            [_BEATS_CDI, _drawdown("0.20")],
        ),
    },
    {
        "name": "Pandemia",
        "difficulty": 2,
        "opening": (
            "Janeiro de 2020. A bolsa bate recorde atrás de recorde, a SELIC está em "
            "4,5% ao ano, a menor da história, e começam a chegar notícias de um vírus "
            "novo na China. Você tem R$ 100 mil e dois anos pela frente."
        ),
        "config": {
            **_BASE_RULES,
            "start_date": "2020-01-01",
            "end_date": "2021-12-31",
            "starting_cash": "100000",
            "goal_net_worth": "200000",
        },
        "medals": _medals(
            [_above("100000")],
            [_BEATS_CDI],
            [_above("120000"), _drawdown("0.25")],
        ),
    },
    {
        "name": "Juros nas alturas",
        "difficulty": 3,
        "opening": (
            "Janeiro de 2015. A economia freia, a inflação sobe e o Banco Central vem "
            "subindo a SELIC, que já está em 11,75% ao ano. Com a renda fixa pagando "
            "tanto, a bolsa precisa se esforçar para valer a pena. Você tem R$ 50 mil e "
            "dois anos para fazer melhor que o CDI."
        ),
        "config": {
            **_BASE_RULES,
            "start_date": "2015-01-01",
            "end_date": "2016-12-31",
            "starting_cash": "50000",
            "goal_net_worth": "100000",
        },
        "medals": _medals(
            [_above("57500")],
            [_BEATS_CDI],
            [_BEATS_CDI, _drawdown("0.10")],
        ),
    },
]


def upgrade() -> None:
    scenarios = op.create_table(
        "scenarios",
        sa.Column("id", sa.Integer(), sa.Identity(always=True), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("difficulty", sa.SmallInteger(), nullable=False),
        sa.Column("opening", sa.Text(), nullable=False),
        sa.Column("config", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("medals", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.PrimaryKeyConstraint("id", name="scenarios_pkey"),
        sa.UniqueConstraint("difficulty", name="scenarios_difficulty_key"),
        sa.UniqueConstraint("name", name="scenarios_name_key"),
    )
    op.bulk_insert(scenarios, BUILT_IN_SCENARIOS)
    op.create_table(
        "scenario_medals",
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("scenario_id", sa.Integer(), nullable=False),
        sa.Column(
            "tier",
            sa.Enum("BRONZE", "SILVER", "GOLD", name="medal_tier"),
            nullable=False,
        ),
        sa.Column("simulation_id", sa.BigInteger(), nullable=True),
        sa.Column("earned_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["scenario_id"],
            ["scenarios.id"],
            name="scenario_medals_scenario_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="scenario_medals_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name="scenario_medals_user_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("user_id", "scenario_id", name="scenario_medals_pkey"),
    )


def downgrade() -> None:
    op.drop_table("scenario_medals")
    op.drop_table("scenarios")
    sa.Enum(name="medal_tier").drop(op.get_bind(), checkfirst=False)
