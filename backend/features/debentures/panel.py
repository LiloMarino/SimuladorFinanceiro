"""O que as telas de debênture mostram: a oferta, o título na carteira, a simulação, a venda e o crédito
de um calote."""

from datetime import date
from decimal import ROUND_HALF_EVEN, Decimal

from backend.core.dto.debenture import (
    DebentureClaimDTO,
    DebentureClaimRecordDTO,
    DebentureHoldingDTO,
    DebentureIssuanceDTO,
    DebentureIssuerDTO,
    DebentureOfferDTO,
    DebentureQuoteDTO,
    DebentureSalePreviewDTO,
)
from backend.core.dto.fixed_income_asset import FixedIncomeAssetDTO
from backend.core.enum import CreditGrade
from backend.core.exceptions.http_exceptions import UnprocessableEntityError
from backend.core.money import CENT
from backend.core.utils import format_money, required
from backend.features.debentures.price import annual_rate
from backend.features.debentures.rules import MIN_AMOUNT, RECOVERY_MAX, RECOVERY_MIN
from backend.features.fixed_income.accrual import (
    income_tax_rate,
    index_rate_on,
    project,
    redemption_date,
)
from backend.features.fixed_income.entities.fixed_income_position import (
    FixedIncomePosition,
)
from backend.features.fixed_income.quotes import FixedIncomeQuotes
from backend.features.tax_policy import TaxPolicy


def _cents(value: Decimal) -> Decimal:
    return value.quantize(CENT, ROUND_HALF_EVEN)


def build_offer(
    issuance: DebentureIssuanceDTO,
    issuer: DebentureIssuerDTO,
    today: date,
    policy: TaxPolicy,
    *,
    show_equivalent_rate: bool,
) -> DebentureOfferDTO:
    asset = issuance.asset
    days_to_maturity = (redemption_date(asset.maturity_date) - today).days
    return DebentureOfferDTO(
        asset_uuid=asset.asset_uuid,
        name=asset.name,
        issuer=issuer,
        kind=issuance.kind,
        grade=issuance.grade,
        rate_index=asset.rate_index,
        spread=asset.interest_rate,
        effective_annual_rate=annual_rate(
            index_rate_on(asset.rate_index, today), asset.interest_rate
        )
        if show_equivalent_rate
        else None,
        maturity_date=asset.maturity_date,
        income_tax_rate_at_start=income_tax_rate(asset.investment_type, 0, policy),
        income_tax_rate_at_maturity=income_tax_rate(
            asset.investment_type, days_to_maturity, policy
        ),
        volume=_cents(issuance.volume),
        available=_cents(issuance.volume - issuance.sold),
        min_amount=MIN_AMOUNT,
        offered_until=asset.offered_until or issuance.issued_on,
    )


def build_holding(
    issuance: DebentureIssuanceDTO,
    issuer: DebentureIssuerDTO,
    grade: CreditGrade,
    position: FixedIncomePosition,
    today: date,
    quotes: FixedIncomeQuotes,
    policy: TaxPolicy,
) -> DebentureHoldingDTO:
    asset = position.asset
    return DebentureHoldingDTO(
        asset_uuid=asset.asset_uuid,
        name=asset.name,
        issuer=issuer,
        kind=issuance.kind,
        grade_at_purchase=issuance.grade,
        grade=grade,
        rate_index=asset.rate_index,
        spread=asset.interest_rate,
        maturity_date=asset.maturity_date,
        invested=_cents(position.total_applied),
        curve_value=_cents(position.current_value),
        market_value=_cents(position.market_value(today, quotes)),
        net_sale_value=position.sell_breakdown(today, None, quotes, policy).net,
    )


def build_claim(
    claim: DebentureClaimRecordDTO, issuer: DebentureIssuerDTO, today: date
) -> DebentureClaimDTO:
    """O crédito na tela: a oferta à vista aparece enquanto vale, e o que o acordo vai pagar
    aparece como faixa até o pagamento."""
    until = claim.cash_offer_until
    offered = claim.paid_on is None and until is not None and today <= until
    # Só o crédito com oferta à vista tem a recuperação sorteada dentro de uma faixa
    ranged = claim.cash_offer is not None
    return DebentureClaimDTO(
        claim_id=required(claim.id),
        issuer=issuer,
        defaulted_on=claim.defaulted_on,
        owed=_cents(claim.owed),
        cash_offer=_cents(required(claim.cash_offer)) if offered else None,
        cash_offer_until=until if offered else None,
        settles_on=claim.paid_on or redemption_date(claim.settles_on),
        min_recovery=_cents(claim.owed * RECOVERY_MIN) if ranged else None,
        max_recovery=_cents(claim.owed * RECOVERY_MAX) if ranged else None,
        paid=None
        if claim.paid_on is None
        else _cents(required(claim.received) - required(claim.tax)),
        tax=None if claim.paid_on is None else _cents(required(claim.tax)),
    )


def build_quote(
    asset: FixedIncomeAssetDTO, amount: Decimal, today: date, policy: TaxPolicy
) -> DebentureQuoteDTO:
    """O imposto de uma debênture é só o IR: o IOF dela é zero."""
    projection = project(asset, amount, today, policy)
    net = _cents(projection.net_amount)
    gross = _cents(projection.gross_amount)
    return DebentureQuoteDTO(
        amount=amount, gross=gross, income_tax=gross - net, net=net
    )


def build_sale_preview(
    position: FixedIncomePosition,
    amount: Decimal | None,
    today: date,
    quotes: FixedIncomeQuotes,
    policy: TaxPolicy,
) -> DebentureSalePreviewDTO:
    """A venda de `amount` bruto hoje, ou do título inteiro sem ele: quanto essa parte vale
    na curva, o preço do dia, o que os impostos levam e o que chega ao caixa."""
    market = position.market_value(today, quotes)
    if amount is not None and amount - market >= CENT:
        raise UnprocessableEntityError(
            f"Você pode vender até {format_money(market)} hoje."
        )
    sale = position.sell_breakdown(today, amount, quotes, policy)
    gross = _cents(sale.gross)
    return DebentureSalePreviewDTO(
        amount=_cents(market) if amount is None else amount,
        curve_value=_cents(sale.gross / market * position.current_value),
        market_value=gross,
        income_tax=gross - sale.net,
        net=sale.net,
    )
