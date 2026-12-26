"""
O quanto a gestora alavanca.

O tipo dela limita o dinheiro da própria gestora preso em operações (venda a descoberto e compra
com margem) a uma fração do patrimônio líquido de agora, e só opera alavancado quem tem um grupo
gestor com cotas. A recusa da ordem, a boleta e a tela da gestora leem as mesmas contas daqui.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_DOWN, ROUND_FLOOR, Decimal

from backend.core.dto.fund import (
    FundLeverageDTO,
    FundLeverageRulesDTO,
    FundRiskLimitDTO,
)
from backend.core.enum import FundRiskType
from backend.core.fund_reference import INCOME_APPEAL
from backend.core.money import CENT, round_cents
from backend.core.utils import (
    format_money,
    format_percent_compact,
    format_percent_one_decimal,
)
from backend.features.variable_income.leverage import OPENING_SHARE

# A fração do patrimônio líquido que cada tipo deixa prender em operações alavancadas
RISK_LIMITS: dict[FundRiskType, Decimal] = {
    FundRiskType.CONSERVATIVE: Decimal("0.20"),
    FundRiskType.STOCK: Decimal("0.40"),
    FundRiskType.MULTIMARKET: Decimal("0.70"),
}

RISK_TYPE_LABELS: dict[FundRiskType, str] = {
    FundRiskType.CONSERVATIVE: "Conservadora",
    FundRiskType.STOCK: "Ações",
    FundRiskType.MULTIMARKET: "Multimercado",
}

# A fração das cotas que o gestor principal e os co-gestores somados precisam ter para alavancar
OPERATORS_MIN_SHARE = Decimal("0.10")

MERGE_VOTING_REFUSAL = (
    "A fusão está em votação: nenhuma operação alavancada abre até ela terminar."
)

NO_NET_WORTH_REFUSAL = "A gestora não tem patrimônio para dar em garantia."


@dataclass(frozen=True)
class FundExposure:
    """A situação de alavancagem de uma gestora agora."""

    risk_type: FundRiskType
    net_worth: Decimal
    # O dinheiro da gestora preso nas operações abertas
    used: Decimal
    # O que as ordens alavancadas pendentes ainda vão prender ao executar
    pending: Decimal
    # A fração das cotas nas carteiras do principal e dos co-gestores
    operators_share: Decimal
    merging: bool

    @property
    def limit(self) -> Decimal:
        return RISK_LIMITS[self.risk_type]

    @property
    def limit_amount(self) -> Decimal:
        return round_cents(max(self.net_worth, Decimal(0)) * self.limit, ROUND_FLOOR)

    @property
    def block(self) -> str | None:
        """Por que a gestora não abre operação alavancada agora, seja qual for o tamanho; nulo quando pode."""
        if self.merging:
            return MERGE_VOTING_REFUSAL
        if self.limit_amount <= 0:
            return NO_NET_WORTH_REFUSAL
        if self.operators_share < OPERATORS_MIN_SHARE:
            share = self.operators_share.quantize(Decimal("0.001"), ROUND_DOWN)
            return (
                f"Os gestores têm {format_percent_one_decimal(share)} das cotas; "
                f"para alavancar são {format_percent_compact(OPERATORS_MIN_SHARE)}."
            )
        if self.used + self.pending >= self.limit_amount:
            return (
                f"O limite do tipo {RISK_TYPE_LABELS[self.risk_type]} já está em uso: "
                f"{format_money(self.used + self.pending)} do patrimônio presos em operações."
            )
        return None

    @property
    def headroom(self) -> Decimal:
        """O dinheiro da gestora que ainda pode ir para operações."""
        if self.block is not None:
            return Decimal(0)
        return max(self.limit_amount - self.used - self.pending, Decimal(0))

    def refusal(self, new: Decimal) -> str | None:
        """Por que a gestora não prende mais `new` em operações; nulo quando pode.

        A ordem que só reduz, recompra ou encerra não prende nada e sempre passa.
        """
        if new < CENT:
            return None
        if self.block is not None:
            return self.block
        total = self.used + self.pending + new
        if total <= self.limit_amount:
            return None
        return (
            f"Passa do limite do tipo {RISK_TYPE_LABELS[self.risk_type]}: o dinheiro da "
            f"gestora preso em operações iria a {format_money(total)}, e o máximo é "
            f"{format_money(self.limit_amount)} "
            f"({format_percent_compact(self.limit)} do patrimônio)."
        )


def leverage_rules() -> FundLeverageRulesDTO:
    """Os tipos de gestora com o limite e o custo de cada um, para quem escolhe o tipo."""
    return FundLeverageRulesDTO(
        types=[
            FundRiskLimitDTO(
                risk_type=risk_type,
                limit=limit,
                income_appeal=INCOME_APPEAL[risk_type],
            )
            for risk_type, limit in RISK_LIMITS.items()
        ],
        operators_min_share=OPERATORS_MIN_SHARE,
    )


def fund_leverage_dto(exposure: FundExposure) -> FundLeverageDTO:
    """A situação como a boleta e a tela da gestora a mostram."""
    return FundLeverageDTO(
        risk_type=exposure.risk_type,
        limit=exposure.limit,
        net_worth=exposure.net_worth,
        limit_amount=exposure.limit_amount,
        used=exposure.used,
        pending=exposure.pending,
        opening_share=OPENING_SHARE,
        operators_share=exposure.operators_share,
        operators_min_share=OPERATORS_MIN_SHARE,
        blocked=exposure.block,
    )
