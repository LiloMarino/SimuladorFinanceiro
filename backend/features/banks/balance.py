"""O balanço de um banco num instante: o que ele tem, o que deve, o patrimônio e a Basileia."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from decimal import Decimal

from backend.core.dto.bank import BankMonthTotalsDTO, BankStateDTO
from backend.core.enum import BankCreditLine, BankProduct, CreditGrade
from backend.features.banks.rules import (
    BASEL_MINIMUM,
    LINES,
    LOSS_OFFSET_LIMIT,
    PLAYER_LOAN_WEIGHT,
    TAX_RATE,
)
from backend.features.ventures.room_money import STORED

type Cell = tuple[BankCreditLine, CreditGrade]


def month_result(totals: BankMonthTotalsDTO) -> Decimal:
    """O lucro (ou prejuízo) do mês antes do imposto."""
    return (
        totals.interest_income
        + totals.cash_interest
        - totals.operating_cost
        - totals.deposit_interest
        - totals.securities_interest
        - totals.losses
    )


def month_tax(result: Decimal, tax_loss: Decimal) -> tuple[Decimal, Decimal]:
    """O imposto sobre o resultado do mês e o prejuízo acumulado que sobra: o prejuízo de
    meses anteriores abate até `LOSS_OFFSET_LIMIT` do lucro."""
    if result <= 0:
        return Decimal(0), tax_loss - result
    offset = min(tax_loss, (result * LOSS_OFFSET_LIMIT).quantize(STORED))
    return ((result - offset) * TAX_RATE).quantize(STORED), tax_loss - offset


@dataclass(frozen=True)
class BankBalance:
    """O ativo e o passivo de um banco."""

    cash: Decimal
    # O crédito em dia e o atrasado de cada célula de linha e nota
    current: Mapping[Cell, Decimal]
    overdue: Mapping[Cell, Decimal]
    # O que o público de fora tem aplicado em cada título
    deposits: Mapping[BankProduct, Decimal]
    # Os títulos em carteira de jogador
    securities: Decimal
    # O imposto sobre o resultado do mês até agora
    tax: Decimal
    # O que jogadores devem ao banco
    player_loans: Decimal = Decimal(0)
    # A parte do caixa que as ordens de recompra seguram
    held: Decimal = Decimal(0)

    @classmethod
    def of(
        cls, cash: Decimal, state: BankStateDTO, held: Decimal = Decimal(0)
    ) -> BankBalance:
        return cls(
            cash=cash,
            held=held,
            current={(c.line, c.grade): c.current for c in state.cells},
            overdue={
                (c.line, c.grade): sum(c.overdue, Decimal(0)) for c in state.cells
            },
            deposits={d.product: d.balance for d in state.deposits},
            securities=state.securities,
            tax=month_tax(month_result(state.month), state.tax_loss)[0],
        )

    @property
    def free_cash(self) -> Decimal:
        return self.cash - self.held

    @property
    def total_current(self) -> Decimal:
        return sum(self.current.values(), Decimal(0))

    @property
    def total_overdue(self) -> Decimal:
        return sum(self.overdue.values(), Decimal(0))

    @property
    def total_deposits(self) -> Decimal:
        return sum(self.deposits.values(), Decimal(0))

    @property
    def receivables(self) -> Decimal:
        """O ativo que não é caixa: o crédito ao público, atrasado incluído, e a jogadores."""
        return self.total_current + self.total_overdue + self.player_loans

    @property
    def payable(self) -> Decimal:
        return self.total_deposits + self.securities + self.tax

    @property
    def equity(self) -> Decimal:
        return self.cash + self.receivables - self.payable

    @property
    def risk_assets(self) -> Decimal:
        """O crédito ponderado pelo risco de cada linha; o caixa pesa zero."""
        weighted = sum(
            (
                (amount + self.overdue.get(cell, Decimal(0)))
                * LINES[cell[0]].risk_weight
                for cell, amount in self.current.items()
            ),
            Decimal(0),
        )
        return weighted + self.player_loans * PLAYER_LOAN_WEIGHT

    @property
    def basel(self) -> Decimal | None:
        """O índice de Basileia: o patrimônio sobre o ativo ponderado; nulo sem ativo de risco."""
        risk = self.risk_assets
        return None if risk <= 0 else self.equity / risk

    @property
    def spare_equity(self) -> Decimal:
        """O patrimônio acima do que a Basileia mínima exige; negativo abaixo dela."""
        return self.equity - self.risk_assets * BASEL_MINIMUM

    @property
    def healthy(self) -> bool:
        """No mínimo regulatório ou acima: o banco empresta, distribui e recebe dinheiro novo."""
        return self.spare_equity >= 0
