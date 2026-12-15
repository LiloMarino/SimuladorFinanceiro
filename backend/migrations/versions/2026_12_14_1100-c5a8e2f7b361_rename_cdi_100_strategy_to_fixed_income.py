"""rename the cdi_100 strategy key to fixed_income

Revision ID: c5a8e2f7b361
Revises: b7e3d1a9c452
Create Date: 2026-12-14 11:00:00.000000
"""

from __future__ import annotations

from collections.abc import Sequence

from alembic import op

revision: str = "c5a8e2f7b361"
down_revision: str | Sequence[str] | None = "b7e3d1a9c452"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _rename_participants(old: str, new: str) -> None:
    """Troca a chave de estratégia de cada participante gravado nas rodadas de muitos futuros."""
    op.execute(
        f"""
        UPDATE monte_carlo_runs
        SET participants = (
            SELECT jsonb_agg(
                CASE
                    WHEN item ->> 'strategy_key' = '{old}'
                    THEN jsonb_set(item, '{{strategy_key}}', '"{new}"')
                    ELSE item
                END
                ORDER BY position
            )
            FROM jsonb_array_elements(participants) WITH ORDINALITY AS t(item, position)
        )
        WHERE participants @> '[{{"strategy_key": "{old}"}}]'::jsonb
        """
    )


def _rename_saved_params(old: str, new: str) -> None:
    """Troca a chave da estratégia entre os parâmetros salvos no perfil de cada jogador."""
    op.execute(
        f"""
        UPDATE users
        SET settings = jsonb_set(
            settings #- '{{strategy_params,{old}}}',
            '{{strategy_params,{new}}}',
            settings #> '{{strategy_params,{old}}}'
        )
        WHERE settings #> '{{strategy_params,{old}}}' IS NOT NULL
        """
    )


def upgrade() -> None:
    op.execute("ALTER TYPE strategy_key RENAME VALUE 'cdi_100' TO 'fixed_income'")
    _rename_participants("cdi_100", "fixed_income")
    _rename_saved_params("cdi_100", "fixed_income")


def downgrade() -> None:
    _rename_saved_params("fixed_income", "cdi_100")
    _rename_participants("fixed_income", "cdi_100")
    op.execute("ALTER TYPE strategy_key RENAME VALUE 'fixed_income' TO 'cdi_100'")
