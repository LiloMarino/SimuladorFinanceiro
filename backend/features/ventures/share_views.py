"""As ações de bancos e de empresas como as telas as veem: o preço com a conta do prêmio, quem as
tem, a oferta, a emissão e a recompra em curso e a prévia de abrir o capital."""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from backend.core import repository
from backend.core.dto.fund import (
    FundIssuanceEstimateDTO,
    FundIssuanceStatusDTO,
    VentureOfferPreviewDTO,
    VentureShareRulesDTO,
    VentureSharesDTO,
)
from backend.core.dto.player import PlayerDTO
from backend.core.dto.venture import FundIssuanceDTO
from backend.core.enum import IndicatorSeries
from backend.core.exceptions.http_exceptions import ConflictError
from backend.core.indicators import annual_index_rate
from backend.core.utils import required
from backend.features.ventures import assembly_views
from backend.features.ventures import views as venture_views
from backend.features.ventures.assembly import ASSEMBLY_SESSIONS, INVITE_SESSIONS
from backend.features.ventures.issuance import (
    LEFTOVER_SESSIONS,
    PREFERENCE_SESSIONS,
    issuance_price,
)
from backend.features.ventures.offer import (
    OFFER_SESSIONS,
    maker_stake,
    offer_ends_on,
    offer_session,
    offer_totals,
)
from backend.features.ventures.shares import (
    SHARE_PREMIUM_LEVERAGE,
    SHARE_PREMIUM_LIMIT,
    SHARE_PREMIUM_MIN_MONTHS,
    ShareListing,
)
from backend.features.ventures.venture import Venture

if TYPE_CHECKING:
    from backend.features.ventures.market import VentureMarket


def required_nav[V: Venture](market: VentureMarket[V], venture: V) -> Decimal:
    """O patrimônio por ação, de que as prévias do dono partem."""
    nav = market.nav(venture)
    if nav is None:
        raise ConflictError(
            f"{market.rules.words.venture.the.capitalize()} ainda não tem patrimônio por ação"
        )
    return nav


def share_rules() -> VentureShareRulesDTO:
    return VentureShareRulesDTO(
        offer_sessions=OFFER_SESSIONS,
        preference_sessions=PREFERENCE_SESSIONS,
        leftover_sessions=LEFTOVER_SESSIONS,
        assembly_sessions=ASSEMBLY_SESSIONS,
        invite_sessions=INVITE_SESSIONS,
        premium_factor=SHARE_PREMIUM_LEVERAGE,
        premium_limit=SHARE_PREMIUM_LIMIT,
        premium_min_months=SHARE_PREMIUM_MIN_MONTHS,
    )


def shares[V: Venture](
    market: VentureMarket[V],
    listing: ShareListing[V],
    venture: V,
    viewer: PlayerDTO,
    players: Sequence[PlayerDTO],
    colors: Mapping[int, str],
    today: date,
    *,
    owner: str,
    frozen_until: date | None,
    buyback_room: Decimal,
) -> VentureSharesDTO:
    """O que as ações de um banco e de uma empresa mostram em comum; as regras e o que é do
    tipo entram por cima."""
    engine = market.engine
    terms = venture.terms
    nav = market.nav(venture)
    listed = venture.listed and nav is not None
    listed_on = terms.listed_on
    sales = repository.venture.offer_sales(terms.id) if listed_on else []
    totals = offer_totals(sales)
    offering = listed_on is not None and terms.offer_closed_on is None
    return VentureSharesDTO(
        id=terms.id,
        ticker=venture.ticker,
        name=terms.name,
        owner_player_id=terms.manager_player_id,
        owner=owner,
        frozen_until=frozen_until,
        quotas=venture.account.quotas,
        nav=nav,
        price=market.price(venture) if listed else None,
        reference_price=(
            market.reference_price(venture, required(nav), today) if listed else None
        ),
        contribution_price=(
            listing.contribution_price(venture, nav, Decimal(0), today)
            if nav is not None
            else None
        ),
        contribution_step=listing.contribution_step(venture, today),
        roe=listing.roe(venture),
        roe_months=listing.roe_months(venture),
        selic=annual_index_rate(IndicatorSeries.SELIC, today),
        premium=listing.premium(venture, today),
        holders=venture_views.holders(engine, venture, players, colors),
        my_quotas=venture_views.quotas_of(engine, venture, viewer),
        listed_on=listed_on,
        offer_quotas=terms.offer_quotas,
        offer_sold=totals.sold if listed_on else None,
        offer_price=terms.offer_price,
        offer_raised=totals.raised if listed_on else None,
        offer_session=offer_session(required(listed_on), today) if offering else None,
        offer_ends_on=offer_ends_on(required(listed_on)) if offering else None,
        offer_closed_on=terms.offer_closed_on,
        offer_buyers=(
            venture_views.offer_buyers(sales, players, colors) if offering else None
        ),
        issuance=issuance_status(venture, viewer, today),
        buyback=market.buyback.current(venture),
        buyback_room=buyback_room,
        investor_money=listing.investor_money(venture, None if venture.listed else nav),
        assembly=assembly_views.panel(
            market.assemblies,
            venture,
            viewer,
            today,
            {player.id: player.nickname for player in players},
            colors,
        ),
    )


def offer_preview[V: Venture](
    market: VentureMarket[V],
    listing: ShareListing[V],
    venture: V,
    owner: PlayerDTO,
    quotas: Decimal,
) -> VentureOfferPreviewDTO:
    """Abrir o capital com `quotas` ações: o que entra e o controle do dono."""
    engine = market.engine
    nav = required_nav(market, venture)
    price = issuance_price(nav)
    total = venture.account.quotas
    raised = price * quotas
    commission = engine.offer_commission_on(raised)
    maker = listing.opening_grant(maker_stake(total + quotas), nav).quotas
    mine = venture_views.quotas_of(engine, venture, owner)
    total_after = total + quotas + maker
    return VentureOfferPreviewDTO(
        quotas=quotas,
        price=price,
        raised=raised - commission,
        commission=commission,
        maker_quotas=maker,
        maker_raised=maker * nav,
        total_after=total_after,
        share_now=venture_views.share_of(mine, total),
        share_after=venture_views.share_of(mine, total_after),
        keeps_control_after=venture_views.keeps_control(mine, total_after),
    )


def issuance_status(
    venture: Venture,
    viewer: PlayerDTO,
    today: date,
    estimate: Callable[[FundIssuanceDTO], FundIssuanceEstimateDTO | None] | None = None,
) -> FundIssuanceStatusDTO | None:
    """A emissão aberta com a fase de hoje e o direito de preferência de quem consulta. A
    captação é estimada só com a emissão ainda por encerrar."""
    issuance = venture.issuance
    phase = venture.issuance_phase(today)
    if issuance is None or phase is None:
        return None
    right = venture.issuance_rights.get(viewer.id)
    return FundIssuanceStatusDTO(
        **issuance.model_dump(),
        phase=phase,
        raised=issuance.sold * issuance.price,
        my_rights=right.rights if right else None,
        my_bought=right.bought if right else None,
        estimate=(
            None
            if estimate is None or issuance.closed_on is not None
            else estimate(issuance)
        ),
    )
