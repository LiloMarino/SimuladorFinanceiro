"""
As listas de ações e cotas de gestoras que cada regra de escolha entrega, uma vez por mês de cada partida.

O automático que opera por regra (`AssetRule`) lê a lista do mês; todo automático da
partida com a mesma regra compartilha o cálculo, que usa só os dados até o pregão
anterior ao mês.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import numpy as np

from backend.core.dates import add_months
from backend.core.enum import AssetClass, AssetRule
from backend.features.strategy.context import QuotaLiquidity
from backend.features.strategy.price_history import PriceHistory
from backend.features.variable_income.dividends import TRAILING_MONTHS, month_start

if TYPE_CHECKING:
    from backend.features.simulation.simulation_engine import SimulationEngine

# Pregões do volume financeiro médio e de um ano de mercado
TRADED_SESSIONS = 60
YEAR_SESSIONS = 252


@dataclass(frozen=True)
class _Stats:
    """O que as regras medem de um ativo com os dados até o pregão anterior ao mês."""

    # Se é cota de gestora, e os pregões negociados dela, contados até um ano
    quota: bool
    sessions: int
    # Volume financeiro médio (fechamento x volume) dos últimos 60 pregões
    traded: float
    # Retorno e oscilação diária dos últimos 252 pregões; nulos sem esse histórico
    year_return: float | None
    volatility: float | None
    # Provento por ação dos últimos 12 meses ÷ preço; nulo sem provento
    dividend_yield: float | None


class AssetRanking:
    """
    A lista ordenada de ações e cotas de cada regra em cada mês da partida.

    A lista do mês de um dia usa só os pregões anteriores ao primeiro dia do mês,
    então vale igual em todos os dias dele. A lista inteira fica guardada e cada
    estratégia corta a quantidade que pede.
    """

    def __init__(self, engine: SimulationEngine, history: PriceHistory) -> None:
        self._engine = engine
        self._history = history
        self._months: dict[date, dict[str, _Stats]] = {}
        self._lists: dict[tuple[AssetRule, date], list[str]] = {}
        self._quotas: dict[date, dict[str, QuotaLiquidity]] = {}

    def ranked(self, rule: AssetRule, day: date) -> list[str]:
        """A lista inteira da regra no mês de `day`, da primeira escolha à última."""
        month = month_start(day)
        key = (rule, month)
        cached = self._lists.get(key)
        if cached is None:
            cached = self._lists[key] = self._rank(rule, self._stats(month))
        return cached

    def quotas(self, day: date) -> Mapping[str, QuotaLiquidity]:
        """As cotas medidas no mês de `day`, com a liquidez de cada uma."""
        month = month_start(day)
        cached = self._quotas.get(month)
        if cached is None:
            cached = self._quotas[month] = {
                ticker: QuotaLiquidity(stats.sessions, stats.traded)
                for ticker, stats in self._stats(month).items()
                if stats.quota
            }
        return cached

    def _rank(self, rule: AssetRule, stats: dict[str, _Stats]) -> list[str]:
        if rule is AssetRule.MOST_TRADED:
            return _by_traded(stats)
        if rule is AssetRule.ONE_PER_SECTOR:
            return self._one_per_sector(_by_traded(stats), stats)
        if rule is AssetRule.TOP_RETURN:
            scored = {t: s.year_return for t, s in stats.items()}
            return _ordered(scored, descending=True)
        if rule is AssetRule.LOW_VOLATILITY:
            scored = {t: s.volatility for t, s in stats.items()}
            return _ordered(scored, descending=False)
        if rule is AssetRule.TOP_DIVIDENDS:
            scored = {
                t: s.dividend_yield
                for t, s in stats.items()
                if s.dividend_yield and s.dividend_yield > 0
            }
            return _ordered(scored, descending=True)
        return []

    def _one_per_sector(
        self, by_traded: list[str], stats: dict[str, _Stats]
    ) -> list[str]:
        """A mais negociada de cada setor, das mais negociadas para as menos."""
        classification = self._engine.classification
        picks: list[str] = []
        seen: set[str] = set()
        for ticker in by_traded:
            # As cotas formam um setor só: todas seguem na lista, e a conta leva a primeira que pode ter
            if stats[ticker].quota:
                picks.append(ticker)
                continue
            segment = classification.get(ticker)
            if segment is None or segment.sector in seen:
                continue
            seen.add(segment.sector)
            picks.append(ticker)
        return picks

    def _stats(self, month: date) -> dict[str, _Stats]:
        cached = self._months.get(month)
        if cached is None:
            cached = self._months[month] = self._measure(month)
        return cached

    def _measure(self, month: date) -> dict[str, _Stats]:
        """As medidas de cada ativo elegível com os pregões até o dia anterior ao mês."""
        cutoff = month - timedelta(days=1)
        paid = self._engine.dividends_per_share(cutoff)
        stats: dict[str, _Stats] = {}
        for ticker, stock in self._engine.stocks.items():
            # As regras escolhem ações e cotas de gestoras; os demais ativos entram pela Lista própria
            quota = stock.asset_class is AssetClass.FUND
            if not quota and stock.asset_class is not AssetClass.STOCK:
                continue
            close, volume = self._history.tape(ticker, cutoff, YEAR_SESSIONS + 1)
            if len(close) == 0:
                continue
            recent = slice(-TRADED_SESSIONS, None)
            traded = float(np.mean(close[recent] * volume[recent]))
            year_return = volatility = None
            if len(close) == YEAR_SESSIONS + 1 and close.min() > 0:
                year_return = float(close[-1] / close[0] - 1)
                volatility = float(np.std(close[1:] / close[:-1] - 1, ddof=1))
            per_share = paid.get(stock.id, Decimal(0))
            last = float(close[-1])
            stats[ticker] = _Stats(
                quota=quota,
                sessions=len(close),
                traded=traded,
                year_return=year_return,
                volatility=volatility,
                dividend_yield=float(per_share) / last
                if last > 0 and (not quota or self._pays_for_a_year(ticker, cutoff))
                else None,
            )
        return stats

    def _pays_for_a_year(self, ticker: str, cutoff: date) -> bool:
        """Se a cota está listada há 12 meses: antes disso o rendimento dela não se compara ao de um ano."""
        records = self._engine.quota_records
        listed_on = None if records is None else records.listed_on(ticker)
        return listed_on is not None and listed_on <= add_months(
            cutoff, -TRAILING_MONTHS
        )


def _by_traded(stats: dict[str, _Stats]) -> list[str]:
    """Do maior volume financeiro médio ao menor; o empate vai pelo ticker."""
    return sorted(stats, key=lambda t: (-stats[t].traded, t))


def _ordered(scores: Mapping[str, float | None], *, descending: bool) -> list[str]:
    """Os ativos com nota, da melhor à pior; o empate vai pelo ticker."""
    scored = {t: v for t, v in scores.items() if v is not None}
    sign = -1 if descending else 1
    return sorted(scored, key=lambda t: (sign * scored[t], t))
