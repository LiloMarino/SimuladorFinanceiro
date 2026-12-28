"""
As prévias das ações do banco: oferta, emissão, subscrição e recompra. O assunto do evento é o
id do banco, e o caixa dele chega pela marca de que os bancos mudaram.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from backend.core.dto.bank import (
    BankBuybackPreviewDTO,
    BankIssuancePreviewDTO,
    BankOfferPreviewDTO,
)
from backend.core.dto.fund import FundIssuanceSubscriptionPreviewDTO
from backend.features.realtime.schemas import (
    BankBuybackPreviewEventDTO,
    BankIssuancePreviewEventDTO,
    BankOfferPreviewEventDTO,
    FundSubscriptionPreviewEventDTO,
)
from backend.features.simulation.preview_feed import PreviewKind, Reads

if TYPE_CHECKING:
    from backend.features.simulation.simulation import Simulation


def _ensure_banks(sim: Simulation) -> object:
    return sim._ensure_banks()


BANK_OFFER = PreviewKind[BankOfferPreviewDTO](
    "bank_offer_preview",
    lambda sim, player, r: sim.preview_bank_offer(player, int(r.subject), r.params[0]),
    lambda r, preview, refused: BankOfferPreviewEventDTO(
        quotas=r.params[0], preview=preview, refused=refused
    ),
    reads=Reads.VENTURES | Reads.DAY,
    ensure=_ensure_banks,
)

BANK_ISSUANCE = PreviewKind[BankIssuancePreviewDTO](
    "bank_issuance_preview",
    lambda sim, player, r: sim.preview_bank_issuance(
        player, int(r.subject), r.params[0]
    ),
    lambda r, preview, refused: BankIssuancePreviewEventDTO(
        quotas=r.params[0], preview=preview, refused=refused
    ),
    reads=Reads.VENTURES | Reads.DAY,
    ensure=_ensure_banks,
)

BANK_SUBSCRIPTION = PreviewKind[FundIssuanceSubscriptionPreviewDTO](
    "bank_subscription_preview",
    lambda sim, player, r: sim.preview_bank_subscription(
        player, int(r.subject), r.params[0]
    ),
    lambda r, preview, refused: FundSubscriptionPreviewEventDTO(
        quotas=r.params[0], preview=preview, refused=refused
    ),
    reads=Reads.VENTURES | Reads.DAY | Reads.PERSONAL_CASH,
    ensure=_ensure_banks,
)

BANK_BUYBACK = PreviewKind[BankBuybackPreviewDTO](
    "bank_buyback_preview",
    lambda sim, player, r: sim.preview_bank_buyback(
        player, int(r.subject), r.params[0], r.params[1]
    ),
    lambda r, preview, refused: BankBuybackPreviewEventDTO(
        quantity=r.params[0], max_price=r.params[1], preview=preview, refused=refused
    ),
    reads=Reads.VENTURES | Reads.DAY,
    ensure=_ensure_banks,
)
