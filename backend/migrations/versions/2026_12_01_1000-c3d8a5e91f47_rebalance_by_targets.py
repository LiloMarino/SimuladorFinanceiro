"""rebalance by targets

Revision ID: c3d8a5e91f47
Revises: 5b7e2f91c4a3
Create Date: 2026-12-01 10:00:00.000000

O rebalanceamento por meta passou de um ativo (`asset`, `stock_target`) para uma lista de
alvos (`targets`) e ganhou o limite de desbalanceamento (`max_imbalance`). Os parâmetros
gravados vivem em dois lugares, e a estratégia lê os dois sem completar com o padrão:
`strategy_log.params` (a configuração de cada troca de modo, de onde a partida retoma) e
`users.settings -> strategy_params -> target_rebalance` (os últimos ajustes do jogador).

O downgrade volta ao formato de um ativo só: com mais de um alvo, leva o primeiro da lista
e a meta dele, limitada a 10-90% como na versão antiga, e descarta os demais.
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "c3d8a5e91f47"
down_revision: str | Sequence[str] | None = "5b7e2f91c4a3"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

STRATEGY_KEY = "target_rebalance"
# Cada configuração antiga recebe max_imbalance = max(8, ceil(raiz de 2 * max_deviation)), em p.p.:
# a raiz de 2 * max_deviation é o desbalanceamento de uma carteira com um ativo e a renda fixa
# no desvio máximo (os dois desvios têm o mesmo módulo), então o rebalanceamento dispara no mesmo
# ponto de antes. Sem max_deviation gravado vale o padrão antigo, 5 p.p. (resulta em 8).
MIN_MAX_IMBALANCE = 8
DEFAULT_MAX_DEVIATION = 5
# A meta em ações da versão antiga ia de 10% a 90%
OLD_MIN_TARGET = 10
OLD_MAX_TARGET = 90


def _to_targets(params: str) -> str:
    """A expressão SQL que leva os parâmetros de um ativo à lista de alvos."""
    return f"""(
        ({params} - 'asset' - 'stock_target')
        || jsonb_build_object(
            'targets',
            jsonb_build_array(
                jsonb_build_object(
                    'ticker', {params} -> 'asset',
                    'target_pct', {params} -> 'stock_target'
                )
            ),
            'max_imbalance', GREATEST(
                CAST(:min_imbalance AS integer),
                CAST(
                    CEIL(
                        SQRT(CAST(2 AS numeric))
                        * COALESCE(
                            CAST({params} ->> 'max_deviation' AS numeric),
                            CAST(:default_deviation AS numeric)
                        )
                    ) AS integer
                )
            )
        )
    )"""


def _to_single_asset(params: str) -> str:
    """A expressão SQL que leva a lista de alvos de volta a um ativo só, o primeiro."""
    return f"""(
        ({params} - 'targets' - 'max_imbalance')
        || jsonb_build_object(
            'asset', {params} -> 'targets' -> 0 -> 'ticker',
            'stock_target', GREATEST(
                CAST(:min_target AS integer),
                LEAST(
                    CAST(:max_target AS integer),
                    CAST({params} -> 'targets' -> 0 ->> 'target_pct' AS integer)
                )
            )
        )
    )"""


def upgrade() -> None:
    bind = op.get_bind()
    values = {
        "min_imbalance": MIN_MAX_IMBALANCE,
        "default_deviation": DEFAULT_MAX_DEVIATION,
    }
    bind.execute(
        sa.text(
            f"""
            UPDATE strategy_log
            SET params = {_to_targets("params")}
            WHERE strategy_key = :key
              AND params ? 'asset'
              AND params ? 'stock_target'
            """
        ),
        {**values, "key": STRATEGY_KEY},
    )
    saved = "(settings #> '{strategy_params,target_rebalance}')"
    bind.execute(
        sa.text(
            f"""
            UPDATE users
            SET settings = jsonb_set(
                settings,
                '{{strategy_params,target_rebalance}}',
                {_to_targets(saved)}
            )
            WHERE {saved} ? 'asset'
              AND {saved} ? 'stock_target'
            """
        ),
        values,
    )


def downgrade() -> None:
    bind = op.get_bind()
    values = {"min_target": OLD_MIN_TARGET, "max_target": OLD_MAX_TARGET}
    bind.execute(
        sa.text(
            f"""
            UPDATE strategy_log
            SET params = {_to_single_asset("params")}
            WHERE strategy_key = :key
              AND params ? 'targets'
            """
        ),
        {**values, "key": STRATEGY_KEY},
    )
    saved = "(settings #> '{strategy_params,target_rebalance}')"
    bind.execute(
        sa.text(
            f"""
            UPDATE users
            SET settings = jsonb_set(
                settings,
                '{{strategy_params,target_rebalance}}',
                {_to_single_asset(saved)}
            )
            WHERE {saved} ? 'targets'
            """
        ),
        values,
    )
