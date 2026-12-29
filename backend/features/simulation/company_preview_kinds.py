"""
As prévias das ações da empresa: plano, dívida, oferta, emissão, subscrição e recompra. O
assunto do evento é o id da empresa, e o caixa dela chega pela marca de que as empresas mudaram.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from backend.core.dto.company import (
    CompanyBuybackPreviewDTO,
    CompanyDebtPreviewDTO,
    CompanyIssuancePreviewDTO,
    CompanyOfferPreviewDTO,
    CompanyPlanPreviewDTO,
)
from backend.core.dto.fund import FundIssuanceSubscriptionPreviewDTO
from backend.features.realtime.schemas import (
    CompanyBuybackPreviewEventDTO,
    CompanyDebtPreviewEventDTO,
    CompanyIssuancePreviewEventDTO,
    CompanyOfferPreviewEventDTO,
    CompanyPlanPreviewEventDTO,
    FundSubscriptionPreviewEventDTO,
)
from backend.features.simulation.preview_feed import PreviewKind, Reads

if TYPE_CHECKING:
    from backend.features.simulation.simulation import Simulation


def _ensure_companies(sim: Simulation) -> object:
    return sim._ensure_companies()


COMPANY_PLAN = PreviewKind[CompanyPlanPreviewDTO](
    "company_plan_preview",
    lambda sim, player, r: sim.preview_company_plan(
        player, int(r.subject), r.params[0]
    ),
    lambda r, preview, refused: CompanyPlanPreviewEventDTO(
        request=r.params[0], preview=preview, refused=refused
    ),
    reads=Reads.VENTURES | Reads.DAY,
    ensure=_ensure_companies,
)

COMPANY_DEBT = PreviewKind[CompanyDebtPreviewDTO](
    "company_debt_preview",
    lambda sim, player, r: sim.preview_company_debt(
        player, int(r.subject), r.params[0]
    ),
    lambda r, preview, refused: CompanyDebtPreviewEventDTO(
        volume=r.params[0], preview=preview, refused=refused
    ),
    reads=Reads.VENTURES | Reads.DAY,
    ensure=_ensure_companies,
)

COMPANY_OFFER = PreviewKind[CompanyOfferPreviewDTO](
    "company_offer_preview",
    lambda sim, player, r: sim.preview_company_offer(
        player, int(r.subject), r.params[0]
    ),
    lambda r, preview, refused: CompanyOfferPreviewEventDTO(
        quotas=r.params[0], preview=preview, refused=refused
    ),
    reads=Reads.VENTURES | Reads.DAY,
    ensure=_ensure_companies,
)

COMPANY_ISSUANCE = PreviewKind[CompanyIssuancePreviewDTO](
    "company_issuance_preview",
    lambda sim, player, r: sim.preview_company_issuance(
        player, int(r.subject), r.params[0]
    ),
    lambda r, preview, refused: CompanyIssuancePreviewEventDTO(
        quotas=r.params[0], preview=preview, refused=refused
    ),
    reads=Reads.VENTURES | Reads.DAY,
    ensure=_ensure_companies,
)

COMPANY_SUBSCRIPTION = PreviewKind[FundIssuanceSubscriptionPreviewDTO](
    "company_subscription_preview",
    lambda sim, player, r: sim.preview_company_subscription(
        player, int(r.subject), r.params[0]
    ),
    lambda r, preview, refused: FundSubscriptionPreviewEventDTO(
        quotas=r.params[0], preview=preview, refused=refused
    ),
    reads=Reads.VENTURES | Reads.DAY | Reads.PERSONAL_CASH,
    ensure=_ensure_companies,
)

COMPANY_BUYBACK = PreviewKind[CompanyBuybackPreviewDTO](
    "company_buyback_preview",
    lambda sim, player, r: sim.preview_company_buyback(
        player, int(r.subject), r.params[0], r.params[1]
    ),
    lambda r, preview, refused: CompanyBuybackPreviewEventDTO(
        quantity=r.params[0], max_price=r.params[1], preview=preview, refused=refused
    ),
    reads=Reads.VENTURES | Reads.DAY,
    ensure=_ensure_companies,
)
