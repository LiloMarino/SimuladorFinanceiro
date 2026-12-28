"""A ação de banco ou de empresa na bolsa: o retorno sobre o patrimônio, o prêmio que ele dá ao
preço e o dinheiro dos investidores de fora que a compra."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from datetime import date
from decimal import ROUND_CEILING, Decimal
from typing import Protocol

from backend.core.dto.fund import FundInvestorMoneyDTO
from backend.core.enum import (
    FundInvestorGroup,
    FundRiskType,
    IndicatorSeries,
    OrderAction,
)
from backend.core.fund_reference import group_weights, income_share, reached_groups
from backend.core.indicators import annual_index_rate
from backend.core.money import CENT
from backend.core.periods import MONTHS_PER_YEAR
from backend.features.ventures.investor_pool import InvestorPool
from backend.features.ventures.rules import LeftoverClaim, QuotaGrant
from backend.features.ventures.venture import Venture

# Os meses fechados que entram no retorno sobre o patrimônio
ROE_MONTHS = 12

# O preço de referência da ação passa do patrimônio por ação este múltiplo do que o ROE dos
# meses fechados passa da SELIC, até o teto para cada lado; com menos meses que o mínimo, o
# preço é o patrimônio por ação
SHARE_PREMIUM_LEVERAGE = Decimal(2)
SHARE_PREMIUM_LIMIT = Decimal("0.20")
SHARE_PREMIUM_MIN_MONTHS = 3
# Os investidores de fora da sala compram ação de banco e de empresa como compram o tipo de
# gestora de risco mais alto: os que buscam crescimento e os de renda que aceitam qualquer risco
SHARE_INVESTOR_RISK = FundRiskType.MULTIMARKET


class ClosedMonth(Protocol):
    """O que o retorno sobre o patrimônio lê de um mês fechado."""

    @property
    def profit(self) -> Decimal: ...

    @property
    def equity(self) -> Decimal: ...


def annual_roe(months: Sequence[ClosedMonth]) -> Decimal | None:
    """O lucro dos últimos meses fechados sobre o patrimônio médio deles, levado a um ano; nulo
    com menos meses que o mínimo para julgar."""
    recent = months[-ROE_MONTHS:]
    if len(recent) < SHARE_PREMIUM_MIN_MONTHS:
        return None
    equity = sum((month.equity for month in recent), Decimal(0)) / len(recent)
    if equity <= 0:
        return None
    profit = sum((month.profit for month in recent), Decimal(0))
    return profit / equity * MONTHS_PER_YEAR / len(recent)


def share_premium(roe: Decimal | None, selic: Decimal) -> Decimal:
    """Quanto o preço da ação passa do patrimônio por ação (0,16 é 16% acima), pelo que o ROE
    passa da SELIC do ano."""
    if roe is None:
        return Decimal(0)
    premium = SHARE_PREMIUM_LEVERAGE * (roe - selic)
    return max(-SHARE_PREMIUM_LIMIT, min(SHARE_PREMIUM_LIMIT, premium))


def share_price(nav: Decimal, premium: Decimal) -> Decimal:
    """O preço de referência da ação, ao centavo."""
    return (nav * (1 + premium)).quantize(CENT)


def contribution_step(quotas: Decimal, premium: Decimal) -> Decimal:
    """Quanto cada real aportado sobe o preço das ações que nascem do aporte."""
    return max(premium, Decimal(0)) / quotas


def contribution_price(
    nav: Decimal, quotas: Decimal, premium: Decimal, value: Decimal
) -> Decimal:
    """O preço da ação num aporte de `value`: o que ela passa a valer na bolsa depois dele.

    O dinheiro que entra vale mais na bolsa do que no caixa enquanto há prêmio, e o preço de
    referência sobe com o próprio aporte: cobrar esse preço final faz aportar e revender dar em
    zero. Sem prêmio, as ações saem ao patrimônio por ação.
    """
    price = nav * (1 + max(premium, Decimal(0)))
    return (price + contribution_step(quotas, premium) * value).quantize(
        CENT, ROUND_CEILING
    )


def leftover_demand(
    leftover: Decimal, premium: Decimal, income: float
) -> dict[FundInvestorGroup, Decimal]:
    """As ações da sobra, com fração, que cada grupo do público pede: a parte dele no dinheiro
    vezes o prêmio sobre o teto do prêmio. Sem prêmio, ninguém de fora compra."""
    if leftover <= 0 or premium <= 0:
        return {}
    interest = min(Decimal(1), premium / SHARE_PREMIUM_LIMIT)
    weights = group_weights(income)
    return {
        group: leftover * weights[group] * interest
        for group in reached_groups(SHARE_INVESTOR_RISK)
    }


class ShareListing[V: Venture]:
    """As ações das entidades de um livro: o preço pelo retorno de cada uma e o que os
    investidores de fora compram delas, com o bolso da partida."""

    def __init__(
        self,
        pool: InvestorPool,
        today: Callable[[], date],
        months: Callable[[int], Sequence[ClosedMonth]],
    ) -> None:
        self._pool = pool
        self._today = today
        # Os meses fechados de uma entidade, do mais antigo ao mais novo
        self._months = months
        # O retorno de cada entidade e os meses dele, até o próximo mês dela fechar
        self._roes: dict[int, tuple[Decimal | None, int]] = {}

    def roe(self, venture: V) -> Decimal | None:
        """O retorno anualizado sobre o patrimônio nos meses fechados; nulo sem meses que
        bastem."""
        return self._roe_of(venture)[0]

    def roe_months(self, venture: V) -> int:
        """Quantos meses fechados entram no retorno de hoje."""
        return self._roe_of(venture)[1]

    def forget(self, venture: V) -> None:
        """Um mês novo fechou, e o retorno se refaz na próxima leitura."""
        self._roes.pop(venture.terms.id, None)

    def premium(self, venture: V, today: date) -> Decimal:
        selic = annual_index_rate(IndicatorSeries.SELIC, today)
        return share_premium(self.roe(venture), selic)

    def reference_price(self, venture: V, nav: Decimal, today: date) -> Decimal:
        return share_price(nav, self.premium(venture, today))

    def contribution_price(
        self, venture: V, nav: Decimal, value: Decimal, today: date
    ) -> Decimal:
        """Com a ação na bolsa, o aporte paga o prêmio do dia, e os acionistas não se diluem."""
        if not venture.listed:
            return nav
        return contribution_price(
            nav, venture.account.quotas, self.premium(venture, today), value
        )

    def contribution_step(self, venture: V, today: date) -> Decimal:
        """Quanto cada real aportado sobe o preço das ações novas."""
        if not venture.listed:
            return Decimal(0)
        return contribution_step(venture.account.quotas, self.premium(venture, today))

    def investor_money(
        self, venture: V, offer_price: Decimal | None
    ) -> FundInvestorMoneyDTO:
        """O dinheiro dos investidores que a ação alcança. `offer_price` é o patrimônio por
        ação de quem ainda vai abrir a oferta; nulo com a ação na bolsa."""
        return self._pool.view(SHARE_INVESTOR_RISK, venture.account.quotas, offer_price)

    def opening_grant(self, wanted: Decimal, nav: Decimal) -> QuotaGrant:
        """O formador subscreve o que o dinheiro dos investidores paga."""
        return self._pool.draw(SHARE_INVESTOR_RISK, wanted, nav)

    def leftover_grants(self, claims: Sequence[LeftoverClaim[V]]) -> list[QuotaGrant]:
        """As sobras que fecham no mesmo dia dividem o dinheiro dos investidores."""
        today = self._today()
        selic = annual_index_rate(IndicatorSeries.SELIC, today)
        income = income_share(float(selic))
        return self._pool.allot(
            [
                (
                    claim.price,
                    {
                        group: quotas * claim.price
                        for group, quotas in leftover_demand(
                            claim.quotas,
                            self.premium(claim.venture, today),
                            income,
                        ).items()
                    },
                )
                for claim in claims
            ]
        )

    def public_demand(self, venture: V, quotas: Decimal, price: Decimal) -> Decimal:
        """Quantas de `quotas` ações da sobra o público de fora compra a `price`, se ninguém da
        sala comprar."""
        return self.leftover_grants([LeftoverClaim(venture, quotas, price)])[0].quotas

    def grant_paid(self, grant: QuotaGrant) -> None:
        self._pool.spend(grant.paid)

    def maker_traded(self, action: OrderAction, value: Decimal) -> None:
        if action == OrderAction.BUY:
            self._pool.maker_bought(SHARE_INVESTOR_RISK, value)
        else:
            self._pool.maker_sold(SHARE_INVESTOR_RISK, value)

    def maker_budget(self) -> Decimal:
        """O dinheiro livre dos investidores, dividido entre os bancos e empresas listados."""
        return self._pool.free(SHARE_INVESTOR_RISK) / max(1, self._pool.listed_shares)

    def _roe_of(self, venture: V) -> tuple[Decimal | None, int]:
        venture_id = venture.terms.id
        if venture_id not in self._roes:
            months = self._months(venture_id)
            self._roes[venture_id] = annual_roe(months), min(len(months), ROE_MONTHS)
        return self._roes[venture_id]
