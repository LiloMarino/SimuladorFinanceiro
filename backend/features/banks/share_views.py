"""As ações dos bancos como as telas as veem: o preço com a conta do prêmio, quem as tem, a oferta,
a emissão e a recompra em curso e as prévias do dono."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import date
from decimal import ROUND_DOWN, Decimal
from typing import TYPE_CHECKING

from backend.core import repository
from backend.core.dto.bank import (
    BankBuybackPreviewDTO,
    BankIssuancePreviewDTO,
    BankOfferPreviewDTO,
    BankShareRulesDTO,
    BankSharesDTO,
    BankSummaryDTO,
)
from backend.core.dto.fund import FundIssuanceStatusDTO
from backend.core.dto.player import PlayerDTO
from backend.core.enum import IndicatorSeries
from backend.core.exceptions.http_exceptions import ConflictError
from backend.core.indicators import annual_index_rate
from backend.core.utils import required
from backend.features.banks.rules import (
    BASEL_MINIMUM,
    SHARE_PREMIUM_LEVERAGE,
    SHARE_PREMIUM_LIMIT,
    SHARE_PREMIUM_MIN_MONTHS,
)
from backend.features.ventures import assembly_views
from backend.features.ventures import views as venture_views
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
from backend.features.ventures.room_money import STORED

if TYPE_CHECKING:
    from backend.features.banks.book import Bank, BankBook


def _nav(book: BankBook, bank: Bank) -> Decimal:
    nav = book.market.nav(bank)
    if nav is None:
        raise ConflictError("O banco ainda não tem patrimônio por ação")
    return nav


def _basel_with(book: BankBook, bank: Bank, change: Decimal) -> Decimal | None:
    """O índice de Basileia depois de o patrimônio mudar em `change`, com o crédito de hoje."""
    balance = book.balance(bank)
    risk = balance.risk_assets
    if risk <= 0:
        return None
    return ((balance.equity + change) / risk).quantize(STORED, ROUND_DOWN)


def shares(
    book: BankBook,
    bank: Bank,
    viewer: PlayerDTO,
    header: BankSummaryDTO,
    players: Sequence[PlayerDTO],
    colors: Mapping[int, str],
    today: date,
) -> BankSharesDTO:
    engine = book.engine
    terms = bank.terms
    nav = book.market.nav(bank)
    listed = bank.listed and nav is not None
    listed_on = terms.listed_on
    sales = repository.venture.offer_sales(terms.id) if listed_on else []
    totals = offer_totals(sales)
    offering = listed_on is not None and terms.offer_closed_on is None
    return BankSharesDTO(
        id=header.id,
        ticker=header.ticker,
        name=header.name,
        owner_player_id=header.owner_player_id,
        owner=header.owner,
        frozen_until=header.frozen_until,
        basel=header.basel,
        quotas=bank.account.quotas,
        nav=nav,
        price=book.market.price(bank) if listed else None,
        reference_price=(
            book.market.reference_price(bank, required(nav), today) if listed else None
        ),
        contribution_price=(
            book.contribution_price(bank, nav, Decimal(0), today)
            if nav is not None
            else None
        ),
        contribution_step=book.contribution_step(bank, today),
        roe=book.roe(bank),
        roe_months=book.roe_months(bank),
        selic=annual_index_rate(IndicatorSeries.SELIC, today),
        premium=book.share_premium(bank, today),
        rules=BankShareRulesDTO(
            offer_sessions=OFFER_SESSIONS,
            preference_sessions=PREFERENCE_SESSIONS,
            leftover_sessions=LEFTOVER_SESSIONS,
            premium_factor=SHARE_PREMIUM_LEVERAGE,
            premium_limit=SHARE_PREMIUM_LIMIT,
            premium_min_months=SHARE_PREMIUM_MIN_MONTHS,
        ),
        holders=venture_views.holders(engine, bank, players, colors),
        my_quotas=venture_views.quotas_of(engine, bank, viewer),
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
        issuance=_issuance(bank, viewer, today),
        buyback=book.market.buyback.current(bank),
        buyback_room=book.buyback_room(bank),
        minimum_basel=BASEL_MINIMUM,
        credit_paused=terms.plan.credit_paused,
        investor_money=book.investor_money(bank),
        assembly=assembly_views.panel(
            book.market.assemblies,
            bank,
            viewer,
            today,
            {player.id: player.nickname for player in players},
            colors,
        ),
    )


def _issuance(
    bank: Bank, viewer: PlayerDTO, today: date
) -> FundIssuanceStatusDTO | None:
    issuance = bank.issuance
    phase = bank.issuance_phase(today)
    if issuance is None or phase is None:
        return None
    right = bank.issuance_rights.get(viewer.id)
    return FundIssuanceStatusDTO(
        **issuance.model_dump(),
        phase=phase,
        raised=issuance.sold * issuance.price,
        my_rights=right.rights if right else None,
        my_bought=right.bought if right else None,
        estimate=None,
    )


def offer_preview(
    book: BankBook, bank: Bank, owner: PlayerDTO, quotas: Decimal
) -> BankOfferPreviewDTO:
    """Abrir o capital com `quotas` ações: o que entra, o controle do dono e a Basileia."""
    engine = book.engine
    nav = _nav(book, bank)
    price = issuance_price(nav)
    total = bank.account.quotas
    raised = price * quotas
    commission = engine.offer_commission_on(raised)
    maker = book.opening_grant(bank, maker_stake(total + quotas), nav).quotas
    maker_raised = maker * nav
    mine = venture_views.quotas_of(engine, bank, owner)
    total_after = total + quotas + maker
    return BankOfferPreviewDTO(
        quotas=quotas,
        price=price,
        raised=raised - commission,
        commission=commission,
        maker_quotas=maker,
        maker_raised=maker_raised,
        total_after=total_after,
        share_now=venture_views.share_of(mine, total),
        share_after=venture_views.share_of(mine, total_after),
        keeps_control_after=venture_views.keeps_control(mine, total_after),
        basel=_basel_with(book, bank, Decimal(0)),
        basel_on_opening=_basel_with(book, bank, maker_raised),
        basel_after=_basel_with(book, bank, maker_raised + raised - commission),
    )


def issuance_preview(
    book: BankBook, bank: Bank, owner: PlayerDTO, quotas: Decimal
) -> BankIssuancePreviewDTO:
    nav = _nav(book, bank)
    preview = venture_views.issuance_preview(book.engine, bank, owner, nav, quotas)
    return BankIssuancePreviewDTO(
        **preview.model_dump(),
        basel=_basel_with(book, bank, Decimal(0)),
        basel_after=_basel_with(book, bank, preview.raised - preview.commission),
        public_quotas=book.public_demand(bank, quotas, issuance_price(nav)),
    )


def buyback_preview(
    book: BankBook, bank: Bank, owner: PlayerDTO, quantity: Decimal, max_price: Decimal
) -> BankBuybackPreviewDTO:
    preview = venture_views.buyback_preview(
        book.engine, bank, owner, _nav(book, bank), quantity, max_price
    )
    room = book.buyback_room(bank)
    return BankBuybackPreviewDTO(
        **preview.model_dump(),
        basel=_basel_with(book, bank, Decimal(0)),
        basel_after=_basel_with(book, bank, -preview.cost),
        room=room,
        within_room=preview.cost <= room,
    )
