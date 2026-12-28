"""
As prévias de operação da gestora: emissão, subscrição, oferta dirigida, incorporação,
recompra e público das emissões. O assunto do evento é o id da gestora.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from backend.core.dto.fund import (
    FundAudiencesDTO,
    FundBuybackPreviewDTO,
    FundDirectedIssuancePreviewDTO,
    FundIssuancePreviewDTO,
    FundIssuanceSubscriptionPreviewDTO,
    FundMergePreviewDTO,
)
from backend.features.realtime.schemas import (
    FundAudiencesPreviewEventDTO,
    FundBuybackPreviewEventDTO,
    FundDirectedPreviewEventDTO,
    FundIssuancePreviewEventDTO,
    FundMergePreviewEventDTO,
    FundSubscriptionPreviewEventDTO,
)
from backend.features.simulation.preview_feed import PreviewKind, Reads

if TYPE_CHECKING:
    from backend.features.simulation.simulation import Simulation


def _ensure_funds(sim: Simulation) -> object:
    return sim._ensure_funds()


ISSUANCE = PreviewKind[FundIssuancePreviewDTO](
    "fund_issuance_preview",
    lambda sim, player, r: sim.preview_fund_issuance(
        player, int(r.subject), r.params[0]
    ),
    lambda r, preview, refused: FundIssuancePreviewEventDTO(
        quotas=r.params[0], preview=preview, refused=refused
    ),
    reads=Reads.VENTURES | Reads.DAY,
    ensure=_ensure_funds,
)

SUBSCRIPTION = PreviewKind[FundIssuanceSubscriptionPreviewDTO](
    "fund_subscription_preview",
    lambda sim, player, r: sim.preview_fund_subscription(
        player, int(r.subject), r.params[0]
    ),
    lambda r, preview, refused: FundSubscriptionPreviewEventDTO(
        quotas=r.params[0], preview=preview, refused=refused
    ),
    reads=Reads.VENTURES | Reads.DAY | Reads.PERSONAL_CASH,
    ensure=_ensure_funds,
)

DIRECTED = PreviewKind[FundDirectedIssuancePreviewDTO](
    "fund_directed_preview",
    lambda sim, player, r: sim.preview_fund_directed(
        player, int(r.subject), r.params[0]
    ),
    lambda r, preview, refused: FundDirectedPreviewEventDTO(
        quotas=r.params[0], preview=preview, refused=refused
    ),
    reads=Reads.VENTURES | Reads.DAY | Reads.PERSONAL_CASH | Reads.FUND_CASH,
    ensure=_ensure_funds,
)

MERGE = PreviewKind[FundMergePreviewDTO](
    "fund_merge_preview",
    lambda sim, player, r: sim.preview_fund_merge(player, int(r.subject), r.params[0]),
    lambda r, preview, refused: FundMergePreviewEventDTO(
        daughter_fund_id=r.params[0], preview=preview, refused=refused
    ),
    reads=Reads.VENTURES | Reads.DAY,
    ensure=_ensure_funds,
)

BUYBACK = PreviewKind[FundBuybackPreviewDTO](
    "fund_buyback_preview",
    lambda sim, player, r: sim.preview_fund_buyback(
        player, int(r.subject), r.params[0], r.params[1]
    ),
    lambda r, preview, refused: FundBuybackPreviewEventDTO(
        quantity=r.params[0], max_price=r.params[1], preview=preview, refused=refused
    ),
    reads=Reads.VENTURES | Reads.DAY | Reads.FUND_CASH,
    ensure=_ensure_funds,
)

AUDIENCES = PreviewKind[FundAudiencesDTO](
    "fund_audiences_preview",
    lambda sim, player, r: sim.preview_fund_audiences(
        player, int(r.subject), r.params[0]
    ),
    lambda r, preview, refused: FundAudiencesPreviewEventDTO(
        distribution_rate=r.params[0], preview=preview, refused=refused
    ),
    reads=Reads.VENTURES | Reads.DAY,
    ensure=_ensure_funds,
)
