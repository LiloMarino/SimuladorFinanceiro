"""As ações dos bancos como as telas as veem: o comum das ações, com a Basileia e o que o banco
pode gastar numa recompra."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import date
from decimal import ROUND_DOWN, Decimal
from typing import TYPE_CHECKING

from backend.core.dto.bank import (
    BankBuybackPreviewDTO,
    BankIssuancePreviewDTO,
    BankOfferPreviewDTO,
    BankShareRulesDTO,
    BankSharesDTO,
    BankSummaryDTO,
)
from backend.core.dto.player import PlayerDTO
from backend.features.banks.rules import BASEL_MINIMUM
from backend.features.ventures import share_views
from backend.features.ventures import views as venture_views
from backend.features.ventures.issuance import issuance_price
from backend.features.ventures.room_money import STORED

if TYPE_CHECKING:
    from backend.features.banks.book import Bank, BankBook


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
    common = share_views.shares(
        book.market,
        book.shares,
        bank,
        viewer,
        players,
        colors,
        today,
        owner=header.owner,
        frozen_until=header.frozen_until,
        buyback_room=book.buyback_room(bank),
    )
    return BankSharesDTO(
        **dict(common),
        basel=header.basel,
        minimum_basel=BASEL_MINIMUM,
        credit_paused=bank.terms.plan.credit_paused,
        rules=BankShareRulesDTO(**dict(share_views.share_rules())),
    )


def offer_preview(
    book: BankBook, bank: Bank, owner: PlayerDTO, quotas: Decimal
) -> BankOfferPreviewDTO:
    """Abrir o capital com `quotas` ações: o que entra, o controle do dono e a Basileia."""
    common = share_views.offer_preview(book.market, book.shares, bank, owner, quotas)
    return BankOfferPreviewDTO(
        **dict(common),
        basel=_basel_with(book, bank, Decimal(0)),
        basel_on_opening=_basel_with(book, bank, common.maker_raised),
        basel_after=_basel_with(book, bank, common.maker_raised + common.raised),
    )


def issuance_preview(
    book: BankBook, bank: Bank, owner: PlayerDTO, quotas: Decimal
) -> BankIssuancePreviewDTO:
    nav = share_views.required_nav(book.market, bank)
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
        book.engine,
        bank,
        owner,
        share_views.required_nav(book.market, bank),
        quantity,
        max_price,
    )
    room = book.buyback_room(bank)
    return BankBuybackPreviewDTO(
        **preview.model_dump(),
        basel=_basel_with(book, bank, Decimal(0)),
        basel_after=_basel_with(book, bank, -preview.cost),
        room=room,
        within_room=preview.cost <= room,
    )
