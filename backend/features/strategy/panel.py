from __future__ import annotations

from datetime import date

from backend.core import repository
from backend.core.dto.strategy import StrategyLastOrderDTO, StrategyPanelDTO
from backend.core.enum import OrderType, StrategyOrderStatus
from backend.core.repository.strategy import (
    contract_rate,
    contract_term,
    loan_number,
)
from backend.core.volatility import daily_returns
from backend.features.statistics.returns import cumulative_returns, ibov_cumulative


def build_panel(
    simulation_id: int, user_id: int, since: date, fund_id: int | None = None
) -> StrategyPanelDTO:
    """O que a estratégia fez desde `since`: ordens por situação, retorno e Ibovespa.

    A carteira de uma gestora não tem histórico de patrimônio por jogador: o painel dela traz só as ordens.
    """
    counts = repository.strategy.order_counts(simulation_id, user_id, since, fund_id)

    # O retorno parte do patrimônio do dia em que ligou e descarta os aportes
    portfolio_id = repository.portfolio.ids(simulation_id).get(user_id)
    history = (
        [
            point
            for point in repository.portfolio.get_patrimonial_history(
                simulation_id, portfolio_id
            )
            if point.snapshot_date >= since
        ]
        if fund_id is None and portfolio_id is not None
        else []
    )
    returns = cumulative_returns(history, daily_returns(history))
    ibov = ibov_cumulative([point.snapshot_date for point in history])

    last = repository.strategy.last_order(simulation_id, user_id, fund_id)
    return StrategyPanelDTO(
        orders_total=sum(counts.values()),
        executed=counts.get(StrategyOrderStatus.EXECUTED, 0),
        partial=counts.get(StrategyOrderStatus.PARTIAL, 0),
        open=counts.get(StrategyOrderStatus.OPEN, 0),
        canceled=counts.get(StrategyOrderStatus.CANCELED, 0),
        refused=counts.get(StrategyOrderStatus.REFUSED, 0),
        return_pct=returns[-1][1] if len(returns) > 1 else None,
        ibov_pct=ibov[-1][1] if len(ibov) > 1 else None,
        last_order=StrategyLastOrderDTO(
            action=last.action,
            ticker=last.ticker,
            asset_name=last.asset_name,
            quantity=last.quantity,
            price=last.price,
            annual_rate=contract_rate(last.params),
            term_months=contract_term(last.params),
            loan_number=loan_number(last.params),
            order_date=last.event_date,
            order_type=OrderType(last.order_type) if last.order_type else None,
        )
        if last and last.action
        else None,
    )
