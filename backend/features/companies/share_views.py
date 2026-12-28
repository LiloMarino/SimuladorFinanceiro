"""As ações das empresas como as telas as veem: o comum das ações, com o que a empresa pode
gastar numa recompra."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from backend.core.dto.company import (
    CompanyBuybackPreviewDTO,
    CompanyIssuancePreviewDTO,
    CompanyOfferPreviewDTO,
    CompanyShareRulesDTO,
    CompanySharesDTO,
)
from backend.core.dto.player import PlayerDTO
from backend.features.ventures import share_views
from backend.features.ventures import views as venture_views
from backend.features.ventures.issuance import issuance_price

if TYPE_CHECKING:
    from backend.features.companies.book import Company, CompanyBook


def shares(
    book: CompanyBook,
    company: Company,
    viewer: PlayerDTO,
    players: Sequence[PlayerDTO],
    colors: Mapping[int, str],
    today: date,
    *,
    owner: str,
    frozen_until: date | None,
) -> CompanySharesDTO:
    common = share_views.shares(
        book.market,
        book.shares,
        company,
        viewer,
        players,
        colors,
        today,
        owner=owner,
        frozen_until=frozen_until,
        buyback_room=book.buyback_room(company),
    )
    return CompanySharesDTO(
        **dict(common),
        rules=CompanyShareRulesDTO(**dict(share_views.share_rules())),
    )


def offer_preview(
    book: CompanyBook, company: Company, owner: PlayerDTO, quotas: Decimal
) -> CompanyOfferPreviewDTO:
    common = share_views.offer_preview(book.market, book.shares, company, owner, quotas)
    return CompanyOfferPreviewDTO(**dict(common))


def issuance_preview(
    book: CompanyBook, company: Company, owner: PlayerDTO, quotas: Decimal
) -> CompanyIssuancePreviewDTO:
    nav = share_views.required_nav(book.market, company)
    preview = venture_views.issuance_preview(book.engine, company, owner, nav, quotas)
    return CompanyIssuancePreviewDTO(
        **preview.model_dump(),
        public_quotas=book.shares.public_demand(company, quotas, issuance_price(nav)),
    )


def buyback_preview(
    book: CompanyBook,
    company: Company,
    owner: PlayerDTO,
    quantity: Decimal,
    max_price: Decimal,
) -> CompanyBuybackPreviewDTO:
    nav = share_views.required_nav(book.market, company)
    preview = venture_views.buyback_preview(
        book.engine, company, owner, nav, quantity, max_price
    )
    room = book.buyback_room(company)
    return CompanyBuybackPreviewDTO(
        **preview.model_dump(), room=room, within_room=preview.cost <= room
    )
