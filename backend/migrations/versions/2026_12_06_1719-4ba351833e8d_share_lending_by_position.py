"""share lending by position

Revision ID: 4ba351833e8d
Revises: 9b4e7a1c5d20
Create Date: 2026-12-06 17:19:34.832013

O empréstimo das ações passou de uma preferência do jogador (`users.settings -> lend_shares`)
para um estado de cada posição, gravado em `event_equity` com os tipos `LENDING_ON`,
`LENDING_RETURN_REQUESTED` e `LENDING_RETURNED` (quantidade e preço zero).

O upgrade leva quem tinha a preferência ligada: em cada partida salva que o jogador joga,
cada posição de ação, FII, ETF ou BDR que ele tem hoje ganha um `LENDING_ON` datado do último
dia que a partida gravou, e a chave sai de `users.settings`. A quantidade de hoje é a soma dos
eventos com o sinal que cada tipo tinha ao nascer desta migration. A posição com margem aberta
(empréstimo de dinheiro em aberto no ativo, a soma dos lançamentos de empréstimo do caixa)
fica sem o evento: o empréstimo das ações não convive com a margem.

O downgrade devolve a chave ligada a quem tem algum `LENDING_ON` e apaga os eventos de
empréstimo; sem chave, a preferência vale desligada.
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "4ba351833e8d"
down_revision: str | Sequence[str] | None = "9b4e7a1c5d20"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

SETTINGS_KEY = "lend_shares"
LENDING_EVENTS = ("LENDING_ON", "LENDING_RETURN_REQUESTED", "LENDING_RETURNED")
# O sinal com que cada tipo de evento move a quantidade da posição
QUANTITY_SIGNS = {
    "BUY": 1,
    "SELL": -1,
    "SPLIT": 1,
    "FRACTION_SELL": -1,
    "TRANSFER_IN": 1,
    "TRANSFER_OUT": -1,
    "MERGE_IN": 1,
    "MERGE_OUT": -1,
}
# O sinal com que cada lançamento do caixa move o empréstimo de dinheiro da compra com margem
LOAN_SIGNS = {
    "LEVERAGE_LOAN_PROCEEDS": 1,
    "LEVERAGE_LOAN_CAPITALIZED": 1,
    "LEVERAGE_LOAN_PAYMENT": -1,
}
# O que a B3 aluga
LEASABLE_CLASSES = ("STOCK", "FII", "ETF", "BDR")


def _sign_case() -> str:
    whens = " ".join(
        f"WHEN '{kind}' THEN {sign}" for kind, sign in QUANTITY_SIGNS.items()
    )
    return f"CASE e.event_type {whens} ELSE 0 END"


def _loan_case() -> str:
    whens = " ".join(f"WHEN '{kind}' THEN {sign}" for kind, sign in LOAN_SIGNS.items())
    return f"CASE c.event_type {whens} ELSE 0 END"


def upgrade() -> None:
    bind = op.get_bind()
    classes = ", ".join(f"'{asset_class}'" for asset_class in LEASABLE_CLASSES)
    # `last_day`: o último dia gravado de cada partida, o maior entre os eventos de todas as
    # tabelas e os snapshots
    bind.execute(
        sa.text(
            f"""
            INSERT INTO event_equity (
                simulation_id, portfolio_id, stock_id, event_type,
                quantity, price, event_date, created_at
            )
            SELECT held.simulation_id, held.portfolio_id, held.stock_id, 'LENDING_ON',
                   0, 0, last_day.day, now()
            FROM (
                SELECT p.simulation_id, p.id AS portfolio_id, e.stock_id
                FROM portfolios p
                JOIN users u ON u.id = p.user_id
                JOIN event_equity e ON e.portfolio_id = p.id
                JOIN stock s ON s.id = e.stock_id
                WHERE u.settings -> CAST(:key AS text) = CAST('true' AS jsonb)
                  AND s.asset_class IN ({classes})
                GROUP BY p.simulation_id, p.id, e.stock_id
                HAVING SUM(e.quantity * ({_sign_case()})) > 0
            ) held
            JOIN LATERAL (
                SELECT max(day) AS day FROM (
                    SELECT max(event_date) AS day FROM event_cashflow
                        WHERE simulation_id = held.simulation_id
                    UNION ALL
                    SELECT max(event_date) FROM event_equity
                        WHERE simulation_id = held.simulation_id
                    UNION ALL
                    SELECT max(event_date) FROM event_fixed_income
                        WHERE simulation_id = held.simulation_id
                    UNION ALL
                    SELECT max(event_date) FROM event_credit
                        WHERE simulation_id = held.simulation_id
                    UNION ALL
                    SELECT max(event_date) FROM government_event
                        WHERE simulation_id = held.simulation_id
                    UNION ALL
                    SELECT max(snapshot_date) FROM snapshots
                        WHERE simulation_id = held.simulation_id
                ) days
            ) last_day ON true
            JOIN LATERAL (
                SELECT COALESCE(SUM(c.amount * ({_loan_case()})), 0) AS loan
                FROM event_cashflow c
                WHERE c.simulation_id = held.simulation_id
                  AND c.portfolio_id = held.portfolio_id
                  AND c.stock_id = held.stock_id
            ) margin ON true
            WHERE margin.loan <= 0
            """
        ),
        {"key": SETTINGS_KEY},
    )
    bind.execute(
        sa.text(
            "UPDATE users SET settings = settings - CAST(:key AS text) WHERE settings ? :key"
        ),
        {"key": SETTINGS_KEY},
    )


def downgrade() -> None:
    bind = op.get_bind()
    bind.execute(
        sa.text(
            """
            UPDATE users
            SET settings = settings || jsonb_build_object(CAST(:key AS text), true)
            WHERE id IN (
                SELECT p.user_id
                FROM portfolios p
                JOIN event_equity e ON e.portfolio_id = p.id
                WHERE e.event_type = 'LENDING_ON' AND p.user_id IS NOT NULL
            )
            """
        ),
        {"key": SETTINGS_KEY},
    )
    bind.execute(
        sa.text("DELETE FROM event_equity WHERE event_type IN :kinds").bindparams(
            sa.bindparam("kinds", expanding=True)
        ),
        {"kinds": list(LENDING_EVENTS)},
    )
