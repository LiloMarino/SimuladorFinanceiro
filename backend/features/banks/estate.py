"""O que fica de um banco quebrado até o rateio: a carteira de crédito, o caixa e o que se
deve a quem aplicou nele. A massa é o `BankDTO` encerrado cujo estado tem dia de pagamento."""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from decimal import ROUND_DOWN, Decimal
from typing import TYPE_CHECKING
from uuid import UUID

from backend.core import repository
from backend.core.dates import add_months
from backend.core.dto.bank import (
    BankClaimDTO,
    BankClaimViewDTO,
    BankDTO,
    BankStateDTO,
    BrokenBankDTO,
)
from backend.core.dto.venture import VentureDTO
from backend.core.enum import (
    BankBreakReason,
    CashflowEventType,
    CreditGrade,
)
from backend.core.money import CENT
from backend.core.runtime.user_manager import UserManager
from backend.core.utils import required
from backend.features.banks.day import Rates, accrue_day, close_month
from backend.features.banks.rules import (
    ESTATE_LOAN_PRICE,
    FGC_LIMIT,
    LINES,
    PAYDAY_MONTHS,
)
from backend.features.fixed_income.accrual import redemption_breakdown
from backend.features.ventures.room_money import STORED

if TYPE_CHECKING:
    from backend.features.simulation.simulation_engine import SimulationEngine


def _down(value: Decimal) -> Decimal:
    return value.quantize(CENT, ROUND_DOWN)


@dataclass(frozen=True)
class Payment:
    """O que uma conta recebeu no dia do FGC, líquido do IR."""

    fgc: Decimal = Decimal(0)
    share: Decimal = Decimal(0)
    tax: Decimal = Decimal(0)


@dataclass(frozen=True)
class Settlement:
    """O rateio de um banco: a fração paga e o que cada conta recebeu."""

    terms: BankDTO
    fraction: Decimal
    payments: Mapping[UUID, Payment]


class Estates:
    """As massas dos bancos quebrados e os valores a receber ainda em aberto."""

    def __init__(
        self,
        simulation_id: int,
        engine: SimulationEngine,
        closed: dict[int, VentureDTO],
        accounts: Callable[[], list[UUID]],
    ) -> None:
        self._simulation_id = simulation_id
        self._engine = engine
        # Os encerrados do mercado, o mesmo dicionário: a massa é um deles
        self._closed = closed
        # As contas de pessoas, bots e gestoras vivas
        self._accounts = accounts
        self._claims: dict[UUID, list[BankClaimDTO]] = {}
        for claim in repository.bank.pending_claims(simulation_id):
            self._claims.setdefault(claim.client_id, []).append(claim)

    def open(self) -> list[BankDTO]:
        """Os bancos quebrados que ainda esperam o rateio."""
        return [
            terms
            for terms in self._closed.values()
            if isinstance(terms, BankDTO) and terms.state.payday is not None
        ]

    def claims_of(self, client_id: UUID) -> list[BankClaimViewDTO]:
        claims = self._claims.get(client_id)
        if not claims:
            return []
        return [
            BankClaimViewDTO(
                id=required(claim.id),
                bank_name=self._closed[claim.bank_id].name,
                title_name=claim.asset_name,
                value=claim.value,
                covered=claim.covered,
                broken_on=claim.broken_on,
                payday=claim.payday,
            )
            for claim in claims
            if claim.bank_id in self._closed
        ]

    def broken(self, owners: Mapping[int, str]) -> list[BrokenBankDTO]:
        """Os bancos quebrados à espera do rateio, para a sala."""
        return [
            BrokenBankDTO(
                id=terms.id,
                name=terms.name,
                ticker=terms.ticker,
                owner_player_id=terms.manager_player_id,
                owner=owners.get(terms.manager_player_id, ""),
                reason=terms.state.break_reason or BankBreakReason.NEGATIVE_EQUITY,
                broken_on=terms.broken_on,
                payday=terms.state.payday,
            )
            for terms in self.open()
            if terms.broken_on is not None and terms.state.payday is not None
        ]

    def claim_titles(self, terms: BankDTO, asset_uuids: set[str]) -> Decimal:
        """Cada título do banco em carteira sai dela e vira valor a receber, com a cobertura do
        FGC somada por conta; devolve o total."""
        today = self._engine.current_date
        payday = add_months(today, PAYDAY_MONTHS)
        claims: list[BankClaimDTO] = []
        released: list[tuple[UUID, Decimal]] = []
        for client_id in self._accounts():
            titles = self._engine.fixed_broker.lose_titles(client_id, asset_uuids)
            if not titles:
                continue
            player_id = UserManager.get_player_id(client_id)
            total = sum((title.value for title in titles), Decimal(0))
            covered = (
                Decimal(0)
                if player_id == terms.manager_player_id
                else min(FGC_LIMIT, total)
            )
            left = covered
            for index, title in enumerate(titles):
                last = index == len(titles) - 1
                part = left if last else _down(covered * title.value / total)
                part = min(part, title.value)
                left -= part
                claims.append(
                    BankClaimDTO(
                        id=None,
                        bank_id=terms.id,
                        player_id=player_id,
                        client_id=client_id,
                        asset_id=title.asset_id,
                        asset_name=title.asset.name,
                        investment_type=title.asset.investment_type,
                        value=title.value,
                        applied=title.applied,
                        applied_since=title.applied_since,
                        covered=part,
                        broken_on=today,
                        payday=payday,
                    )
                )
            released.append(
                (
                    client_id,
                    sum(
                        (t.value for t in titles if t.asset.daily_liquidity),
                        Decimal(0),
                    ),
                )
            )
        for claim in repository.bank.add_claims(self._simulation_id, claims):
            self._claims.setdefault(claim.client_id, []).append(claim)
        # A garantia bloqueada num título perdido se solta
        for client_id, lost in released:
            self._engine.leverage.release_lost_fixed_income(client_id, lost)
        return sum((claim.value for claim in claims), Decimal(0))

    def move(self, source: UUID, target: UUID) -> None:
        """Os valores a receber de uma conta passam a outra, na incorporação de gestora."""
        claims = self._claims.pop(source, [])
        if not claims:
            return
        player_id = UserManager.get_player_id(target)
        repository.bank.move_claims(UserManager.get_player_id(source), player_id)
        self._claims.setdefault(target, []).extend(
            claim.model_copy(update={"client_id": target, "player_id": player_id})
            for claim in claims
        )

    def accrue(
        self,
        estates: Sequence[BankDTO],
        rates: Rates,
        multipliers: Mapping[CreditGrade, Decimal],
    ) -> list[BankDTO]:
        """O pregão da carteira de cada massa: juros, calote e amortização, sem crédito novo.
        O que se deve está parado desde a quebra."""
        changed: list[BankDTO] = []
        for terms in estates:
            state, flows = accrue_day(
                terms.state.model_copy(update={"deposits": []}),
                Decimal(0),
                rates,
                multipliers,
            )
            self._engine.move_bank_cash(
                terms.client_id,
                flows.interest,
                CashflowEventType.BANK_INTEREST_INCOME,
            )
            self._engine.move_bank_cash(
                terms.client_id, flows.repaid, CashflowEventType.BANK_LOAN_REPAID
            )
            changed.append(self._keep(terms, state))
        return changed

    def close_month(self) -> list[BankDTO]:
        """O atrasado de cada massa envelhece, e o que se recupera entra no caixa."""
        changed: list[BankDTO] = []
        rate = self._engine.tax_policy_on(self._engine.current_date).bank_rate
        for terms in self.open():
            close = close_month(terms.state.model_copy(update={"deposits": []}), rate)
            self._engine.move_bank_cash(
                terms.client_id, close.recovered, CashflowEventType.BANK_LOAN_REPAID
            )
            changed.append(self._keep(terms, close.state))
        return changed

    def _keep(self, terms: BankDTO, state: BankStateDTO) -> BankDTO:
        """Guarda o estado novo da massa, com o que o público tinha a receber intacto."""
        updated = terms.model_copy(
            update={
                "state": state.model_copy(update={"deposits": terms.state.deposits})
            }
        )
        self._closed[terms.id] = updated
        return updated

    def settle_due(self, today: date) -> list[Settlement]:
        """Paga o FGC e o rateio das massas cujo dia chegou."""
        return [
            self._settle(terms, today)
            for terms in self.open()
            if terms.state.payday is not None and today >= terms.state.payday
        ]

    def _settle(self, terms: BankDTO, today: date) -> Settlement:
        """Vende o crédito, divide o caixa por tudo o que o banco devia a quem aplicou e paga:
        o FGC a parte coberta de cada um, e a massa a fração do resto, inclusive ao FGC, que
        fica no lugar de quem ele pagou."""
        engine = self._engine
        sale = sum(
            (
                cell.current * ESTATE_LOAN_PRICE
                + sum(cell.overdue, Decimal(0)) * LINES[cell.line].recovery
                for cell in terms.state.cells
            ),
            Decimal(0),
        ).quantize(STORED, ROUND_DOWN)
        engine.move_bank_cash(terms.client_id, sale, CashflowEventType.BANK_LOAN_REPAID)
        claims = [
            claim
            for held in self._claims.values()
            for claim in held
            if claim.bank_id == terms.id
        ]
        public = sum((d.balance for d in terms.state.deposits), Decimal(0))
        owed = public + sum((claim.value for claim in claims), Decimal(0))
        cash = engine.get_cash(terms.client_id)
        fraction = min(Decimal(1), cash / owed) if owed > 0 else Decimal(0)

        live = set(self._accounts())
        paid_out = _down(fraction * public)
        payments: dict[UUID, Payment] = {}
        for claim in claims:
            share = _down(fraction * (claim.value - claim.covered))
            received = claim.covered + share
            breakdown = redemption_breakdown(
                received,
                claim.applied,
                claim.investment_type,
                (claim.broken_on - claim.applied_since).days,
                None,
                engine.tax_policy_on(claim.broken_on),
            )
            tax = received - breakdown.net
            if not repository.bank.pay_claim(
                required(claim.id), paid_on=today, received=received, tax=tax
            ):
                continue
            paid_out += share + _down(fraction * claim.covered)
            # A conta que já fechou fica sem o dinheiro, que segue com a liquidação
            if claim.client_id not in live:
                continue
            payment = self._pay(claim, received, tax, today)
            total = payments.get(claim.client_id, Payment())
            payments[claim.client_id] = Payment(
                total.fgc + payment.fgc,
                total.share + payment.share,
                total.tax + payment.tax,
            )
        engine.move_bank_cash(
            terms.client_id, -paid_out, CashflowEventType.BANK_DEPOSIT_PAID
        )
        # O que sobra com todos pagos fica com a liquidação
        engine.close_cash(terms.client_id)
        for client_id, held in list(self._claims.items()):
            self._claims[client_id] = [c for c in held if c.bank_id != terms.id]
        closed = terms.model_copy(
            update={"state": BankStateDTO(break_reason=terms.state.break_reason)}
        )
        self._closed[terms.id] = closed
        return Settlement(closed, fraction, payments)

    def _pay(
        self, claim: BankClaimDTO, received: Decimal, tax: Decimal, today: date
    ) -> Payment:
        """Credita a quem tinha o título o que o FGC e o rateio pagam, já sem o imposto, que
        se divide entre os dois na proporção do recebido."""
        if received <= 0:
            return Payment()
        engine = self._engine
        fgc_tax = (tax * claim.covered / received).quantize(CENT)
        fgc = claim.covered - fgc_tax
        share = received - tax - fgc
        for amount, kind in (
            (fgc, CashflowEventType.BANK_FGC_PAYMENT),
            (share, CashflowEventType.BANK_LIQUIDATION_PAYMENT),
        ):
            if amount > 0:
                engine.add_cash(claim.client_id, amount, kind)
        engine.fixed_broker.record_settlement(
            claim.client_id, claim.asset_id, received, tax, today
        )
        engine.record_realized(
            claim.client_id, "interest", received - claim.applied - tax
        )
        return Payment(fgc, share, tax)
