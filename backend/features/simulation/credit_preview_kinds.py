"""
As prévias do crédito: o empréstimo, o consignado e o pagamento antecipado. O assunto do evento é
o banco simulado, a conta pessoal ou o empréstimo, e a conta que opera vai no pedido.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from backend.core.dto.credit import (
    LoanQuoteDTO,
    PayrollQuoteDTO,
    PrepaymentPreviewDTO,
)
from backend.core.dto.player import PlayerDTO
from backend.core.exceptions.http_exceptions import ConflictError, NotFoundError
from backend.features.realtime.schemas import (
    LoanQuotePreviewEventDTO,
    PayrollQuotePreviewEventDTO,
    PrepaymentPreviewEventDTO,
)
from backend.features.simulation.preview_feed import (
    PreviewKind,
    PreviewRequest,
    Reads,
)

if TYPE_CHECKING:
    from backend.features.simulation.simulation import Simulation

# O que toda prévia de crédito lê: a data, o caixa e as dívidas da conta que opera
_ACCOUNT_CREDIT = Reads.DAY | Reads.ACCOUNT_CASH | Reads.CREDIT


def _prepayment(
    sim: Simulation, player: PlayerDTO, request: PreviewRequest
) -> PrepaymentPreviewDTO:
    acting = sim.acting_client(player.client_id, request.account)
    try:
        return sim.preview_prepayment(player, acting, *request.params)
    except NotFoundError as exc:
        # O empréstimo quitado com a prévia aberta é recusa: o aviso leva o motivo à tela
        raise ConflictError(exc.detail) from exc


# A oferta de cada banco lê o caixa, a taxa e a abertura dele, e a gestora lê as cotas dela
LOAN_QUOTE = PreviewKind[LoanQuoteDTO](
    "loan_quote_preview",
    lambda sim, player, r: sim.quote_loan(
        player, sim.acting_client(player.client_id, r.account), *r.params
    ),
    lambda r, preview, refused: LoanQuotePreviewEventDTO(
        amount=r.params[0],
        term_months=r.params[1],
        bank_id=r.params[2],
        account=r.account,
        preview=preview,
        refused=refused,
    ),
    reads=Reads.VENTURES | _ACCOUNT_CREDIT,
)

PAYROLL_QUOTE = PreviewKind[PayrollQuoteDTO](
    "payroll_quote_preview",
    lambda sim, player, r: sim.quote_payroll(
        player, sim.acting_client(player.client_id, r.account), *r.params
    ),
    lambda r, preview, refused: PayrollQuotePreviewEventDTO(
        amount=r.params[0],
        term_months=r.params[1],
        account=r.account,
        preview=preview,
        refused=refused,
    ),
    reads=_ACCOUNT_CREDIT,
)

PREPAYMENT = PreviewKind[PrepaymentPreviewDTO](
    "prepayment_preview",
    _prepayment,
    lambda r, preview, refused: PrepaymentPreviewEventDTO(
        amount=r.params[1], account=r.account, preview=preview, refused=refused
    ),
    reads=_ACCOUNT_CREDIT,
)
