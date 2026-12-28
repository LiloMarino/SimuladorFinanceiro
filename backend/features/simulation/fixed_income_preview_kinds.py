"""
As prévias da renda fixa: o resgate, a venda do Tesouro e a venda da debênture. O assunto do
evento é o título (no resgate, a posição e a boleta têm cada uma o seu), e a conta que opera vai
no pedido.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from backend.core.dto.debenture import DebentureSalePreviewDTO
from backend.core.dto.fixed_income_projection import FixedIncomeRedemptionQuoteDTO
from backend.core.dto.player import PlayerDTO
from backend.core.dto.treasury import TreasurySaleQuoteDTO
from backend.core.exceptions.http_exceptions import NotFoundError
from backend.features.realtime.schemas import (
    DebentureSalePreviewEventDTO,
    RedemptionQuotePreviewEventDTO,
    TreasurySalePreviewEventDTO,
)
from backend.features.simulation.preview_feed import (
    PreviewKind,
    PreviewRequest,
    Reads,
    gone_is_refusal,
)

if TYPE_CHECKING:
    from backend.features.simulation.simulation import Simulation

# O que as três leem: a data, os preços e o imposto do pregão, e a posição e o caixa da conta que
# opera (toda compra, venda ou resgate dela passa pelo caixa, e o mesmo vale para abrir ou fechar a
# operação alavancada que bloqueia parte do resgate)
_POSITION = Reads.DAY | Reads.ACCOUNT_CASH


def redemption_subject(asset_uuid: str, amount: Decimal | None) -> str:
    """A posição pede o resgate de tudo ao lado da boleta, que pede o valor digitado: cada um
    tem o seu pedido."""
    return f"{asset_uuid}/all" if amount is None else asset_uuid


def _redemption(
    sim: Simulation, player: PlayerDTO, request: PreviewRequest
) -> FixedIncomeRedemptionQuoteDTO:
    acting = sim.acting_client(player.client_id, request.account)
    asset_uuid, amount = request.params
    asset = sim.get_fixed_asset(acting, asset_uuid)
    if not asset:
        raise NotFoundError("Ativo de renda fixa não encontrado")
    return gone_is_refusal(lambda: sim.quote_fixed_redemption(acting, asset, amount))


def _treasury_sale(
    sim: Simulation, player: PlayerDTO, request: PreviewRequest
) -> TreasurySaleQuoteDTO:
    acting = sim.acting_client(player.client_id, request.account)
    return gone_is_refusal(lambda: sim.quote_treasury_sale(acting, *request.params))


def _debenture_sale(
    sim: Simulation, player: PlayerDTO, request: PreviewRequest
) -> DebentureSalePreviewDTO:
    acting = sim.acting_client(player.client_id, request.account)
    return gone_is_refusal(lambda: sim.preview_debenture_sale(acting, *request.params))


# O banco ou a empresa do título que quebra tira a posição sem mexer no caixa
REDEMPTION_QUOTE = PreviewKind[FixedIncomeRedemptionQuoteDTO](
    "redemption_quote_preview",
    _redemption,
    lambda r, preview, refused: RedemptionQuotePreviewEventDTO(
        amount=r.params[1], account=r.account, preview=preview, refused=refused
    ),
    reads=_POSITION | Reads.VENTURES,
)

TREASURY_SALE = PreviewKind[TreasurySaleQuoteDTO](
    "treasury_sale_preview",
    _treasury_sale,
    lambda r, preview, refused: TreasurySalePreviewEventDTO(
        amount=r.params[1], account=r.account, preview=preview, refused=refused
    ),
    reads=_POSITION,
)

DEBENTURE_SALE = PreviewKind[DebentureSalePreviewDTO](
    "debenture_sale_preview",
    _debenture_sale,
    lambda r, preview, refused: DebentureSalePreviewEventDTO(
        amount=r.params[1], account=r.account, preview=preview, refused=refused
    ),
    reads=_POSITION | Reads.VENTURES,
)
