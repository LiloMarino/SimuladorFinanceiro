"""O crédito que o banco de um jogador dá a quem joga: quem pode pedir, o juro, o limite e o
que cada contrato vale no balanço do banco até ser pago.

O contrato, as parcelas e o atraso são os do crédito comum, no `CreditBook`; o banco guarda
só o vínculo com o contrato e o valor dele no balanço. Cada mudança desse valor, somada ao
que o banco recebeu, é resultado do mês.
"""

from __future__ import annotations

from collections.abc import Callable, Collection, Sequence
from datetime import date
from decimal import ROUND_DOWN, Decimal
from typing import TYPE_CHECKING
from uuid import UUID

from backend.core.decorators.transactional_method import unit_of_work
from backend.core.dto.bank import (
    BankDebtorDTO,
    BankLendingPreviewDTO,
    BankLendingRateDTO,
    BankPlayerLoanDTO,
    BankStateDTO,
)
from backend.core.dto.credit import LoanOfferDTO
from backend.core.dto.player import PlayerDTO
from backend.core.enum import (
    BankProduct,
    CashflowEventType,
    IndicatorSeries,
    PlayerKind,
)
from backend.core.exceptions.http_exceptions import (
    ConflictError,
    UnprocessableEntityError,
)
from backend.core.indicators import annual_index_rate
from backend.core.money import CENT
from backend.core.rates import STORED_RATE_STEP
from backend.core.utils import format_quantity
from backend.features.banks.day import player_reserve_status, unreserved_cash
from backend.features.banks.rules import (
    BASEL_MINIMUM,
    ESTATE_LOAN_PRICE,
    GRADE_SPREAD,
    GRADES,
    MAX_PLAYER_DISCOUNT,
    MAX_PLAYER_RESERVE,
    PLAYER_LOAN_RECOVERY,
    PLAYER_LOAN_SHARE,
    PLAYER_LOAN_WEIGHT,
    PLAYER_LOAN_WRITE_OFF_DAYS,
    PLAYER_RESERVE_STEP,
    player_loan_floor,
)
from backend.features.credit.credit_book import (
    NO_NEW_CREDIT,
    Loan,
    Offer,
    checked_amount,
)
from backend.features.credit.loan import LoanState
from backend.features.credit.price import ZERO, total_interest
from backend.features.credit.rules import FIXED_INCOME_MARGIN
from backend.features.ventures.room_money import STORED

if TYPE_CHECKING:
    from backend.features.banks.book import Bank, BankBook
    from backend.features.simulation.simulation_engine import SimulationEngine

OVER_GRADE_LIMIT = "Passa do seu limite de dívida"
OVER_PERSON_LIMIT = "Passa do que este banco empresta a uma pessoa só"
NO_FREE_CASH = "O banco não tem caixa livre para tanto"
BELOW_BASEL = "O banco ficaria abaixo da Basileia mínima"


def ensure_player_reserve(share: Decimal) -> None:
    """A reserva vai de zero ao teto, de passo em passo."""
    if not 0 <= share <= MAX_PLAYER_RESERVE or share % PLAYER_RESERVE_STEP:
        raise UnprocessableEntityError(
            f"A reserva vai de 0% a {format_quantity(MAX_PLAYER_RESERVE * 100)}%, "
            f"de {format_quantity(PLAYER_RESERVE_STEP * 100)} em "
            f"{format_quantity(PLAYER_RESERVE_STEP * 100)} pontos"
        )


def _cents(value: Decimal) -> Decimal:
    return max(value, ZERO).quantize(CENT, ROUND_DOWN)


class PlayerLending:
    """Os empréstimos dos bancos da partida a jogadores e gestoras."""

    def __init__(
        self,
        book: BankBook,
        engine: SimulationEngine,
        *,
        participants: Callable[[], list[PlayerDTO]],
        fund_accounts: Callable[[], list[UUID]],
        fund_operators: Callable[[UUID], list[int]],
        fund_of: Callable[[UUID], tuple[int, str] | None],
        eliminated: Callable[[], Collection[int]],
        teams: Callable[[], dict[int, int]] | None,
    ) -> None:
        self._book = book
        self._engine = engine
        self._participants = participants
        self._fund_accounts = fund_accounts
        self._fund_operators = fund_operators
        # O gestor principal e o nome da gestora dona da conta; nulo na conta pessoal
        self._fund_of = fund_of
        self._eliminated = eliminated
        # Equipe de cada jogador, por id; nulo fora da partida em equipes
        self._teams = teams

    # =========================
    # Contratação
    # =========================

    def offers(
        self, account: UUID, day: date, amount: Decimal, term_months: int
    ) -> list[LoanOfferDTO]:
        """O crédito comum e o de cada banco que empresta a jogadores, para este pedido; vazio
        quando nenhum banco empresta ou a nota não dá crédito."""
        lenders = [
            bank
            for bank in self._book.market.ventures.values()
            if bank.terms.plan.lend_to_players
        ]
        offer = self._engine.credit_book.offer(account, day)
        if not lenders or offer.annual_rate is None:
            return []

        def row(
            bank: Bank | None, rate: Decimal, maximum: Decimal, reason: str | None
        ) -> LoanOfferDTO:
            state = LoanState.sign(day, amount, rate, term_months)
            interest = total_interest(state.schedule(), amount)
            return LoanOfferDTO(
                bank_id=None if bank is None else bank.terms.id,
                lender=None if bank is None else bank.terms.name,
                annual_rate=rate,
                max_amount=maximum,
                installment=state.installment,
                total_interest=interest,
                total_paid=amount + interest,
                unavailable=reason,
                cheapest=False,
            )

        common_max = _cents(offer.max_amount)
        rows = [
            row(
                None,
                offer.annual_rate,
                common_max,
                OVER_GRADE_LIMIT if amount > common_max else None,
            )
        ]
        banks: list[LoanOfferDTO] = []
        for bank in lenders:
            reason = self._refusal(bank, account)
            maximum = ZERO
            if reason is None:
                maximum, binding = self._maximum(bank, account, offer)
                if amount > maximum:
                    reason = binding
            banks.append(row(bank, self._rate(bank, offer, day), maximum, reason))
        rows += sorted(banks, key=lambda item: item.annual_rate)

        costs = [item.total_paid for item in rows if item.unavailable is None]
        # Há uma mais barata quando as ofertas abertas custam valores diferentes
        if len(set(costs)) > 1:
            lowest = min(costs)
            rows = [
                item.model_copy(
                    update={
                        "cheapest": item.unavailable is None
                        and item.total_paid == lowest
                    }
                )
                for item in rows
            ]
        return rows

    def lend(
        self, account: UUID, bank_id: int, amount: Decimal, term_months: int
    ) -> Loan:
        """O banco empresta a quem pede: o dinheiro sai do caixa dele e entra no da conta."""
        amount = checked_amount(amount, term_months)
        credit = self._engine.credit_book
        day = self._engine.current_date
        bank = self._book.market.find_by_id(bank_id)
        if bank is None or not bank.terms.plan.lend_to_players:
            raise ConflictError("Esse banco não empresta a jogadores.")
        offer = credit.offer(account, day)
        if offer.annual_rate is None:
            raise ConflictError(NO_NEW_CREDIT)
        refusal = self._refusal(bank, account)
        if refusal is not None:
            raise ConflictError(f"{refusal}.")
        maximum, binding = self._maximum(bank, account, offer)
        if amount > maximum:
            raise ConflictError(f"{binding}.")

        with unit_of_work():
            loan = credit.sign(
                account,
                amount,
                term_months,
                self._rate(bank, offer, day),
                offer.tier.grade,
            )
            self._engine.move_bank_cash(
                bank.account.client_id, -amount, CashflowEventType.BANK_LOAN_GRANTED
            )
            state = bank.terms.state
            entry = BankPlayerLoanDTO(loan_id=loan.loan_id, carried=amount)
            month = state.month.model_copy(update={"lent": state.month.lent + amount})
            self._book.record(
                bank,
                state.model_copy(
                    update={
                        "player_loans": [*state.player_loans, entry],
                        "month": month,
                    }
                ),
            )
        self._book.notify_change()
        return loan

    def _rate(self, bank: Bank, offer: Offer, day: date) -> Decimal:
        """O juro da nota menos o desconto do dono, até o mínimo do dia."""
        spread = offer.tier.spread
        if spread is None:
            raise ConflictError(NO_NEW_CREDIT)
        note = offer.selic + spread + self._engine.premium_gap_on(day)
        floor = player_loan_floor(offer.selic, offer.best_fixed_income_rate)
        rate = max(note - bank.terms.plan.player_discount, floor)
        return rate.quantize(STORED_RATE_STEP)

    def _refusal(self, bank: Bank, account: UUID) -> str | None:
        """Por que o banco não empresta a esta conta, qualquer que seja o valor."""
        owner = bank.terms.manager_player_id
        if self._fund_of(account) is None:
            player = self._player_of(account)
            if player is None:
                return "Este banco não empresta a esta conta"
            if player.id == owner:
                return "É o seu banco"
            if player.kind is PlayerKind.BOT:
                return "Banco de jogador não empresta a bot"
            if player.id in self._eliminated():
                return "Quem foi eliminado só assiste"
            people = [player.id]
        else:
            people = self._fund_operators(account)
            if owner in people:
                return "É o banco de quem gere a gestora"
        teams = self._teams() if self._teams is not None else {}
        team = teams.get(owner)
        if team is not None and any(teams.get(person) == team for person in people):
            return "É o banco da sua equipe"
        return None

    def _maximum(self, bank: Bank, account: UUID, offer: Offer) -> tuple[Decimal, str]:
        """O maior valor que o banco empresta a esta conta hoje e o que o prende."""
        limits = [
            (offer.max_amount, OVER_GRADE_LIMIT),
            (
                self.person_limit(bank) - self._owed(bank, account),
                OVER_PERSON_LIMIT,
            ),
            (self._free_cash(bank), NO_FREE_CASH),
            (self._basel_room(bank), BELOW_BASEL),
        ]
        value, reason = min(limits, key=lambda item: item[0])
        return _cents(value), reason

    def person_limit(self, bank: Bank) -> Decimal:
        """O quanto uma pessoa pode dever ao banco, somando a conta dela e as gestoras que gere."""
        return _cents(PLAYER_LOAN_SHARE * self._book.balance(bank).equity)

    def room(self, bank: Bank) -> Decimal:
        """O que o caixa e a Basileia deixam emprestar hoje a jogadores."""
        return _cents(min(self._free_cash(bank), self._basel_room(bank)))

    def _free_cash(self, bank: Bank) -> Decimal:
        return unreserved_cash(
            self._book.balance(bank),
            bank.terms.plan,
            self._book.outstanding(bank, BankProduct.DAILY_CDB),
            self._book.maturing(bank),
        )

    def _basel_room(self, bank: Bank) -> Decimal:
        balance = self._book.balance(bank)
        spare = balance.spare_equity - balance.held
        return spare / (BASEL_MINIMUM * PLAYER_LOAN_WEIGHT)

    def _owed(self, bank: Bank, account: UUID) -> Decimal:
        """O que a pessoa por trás da conta já deve ao banco."""
        fund = self._fund_of(account)
        player = self._player_of(account)
        person = fund[0] if fund is not None else player.id if player else None
        accounts = {account}
        accounts.update(
            other.client_id for other in self._participants() if other.id == person
        )
        accounts.update(
            other
            for other in self._fund_accounts()
            if (managed := self._fund_of(other)) and managed[0] == person
        )
        ids = {entry.loan_id for entry in bank.terms.state.player_loans}
        credit = self._engine.credit_book
        day = self._engine.current_date
        return sum(
            (
                loan.debt_on(day)
                for one in accounts
                for loan in credit.loans(one)
                if loan.loan_id in ids
            ),
            ZERO,
        )

    def _player_of(self, account: UUID) -> PlayerDTO | None:
        return next(
            (p for p in self._participants() if p.client_id == account),
            None,
        )

    # =========================
    # Credor
    # =========================

    def _bank_of(self, loan_id: UUID) -> Bank | None:
        return next(
            (
                bank
                for bank in self._book.market.ventures.values()
                if any(e.loan_id == loan_id for e in bank.terms.state.player_loans)
            ),
            None,
        )

    def lender_of(self, loan_id: UUID) -> str | None:
        bank = self._bank_of(loan_id)
        return None if bank is None else bank.terms.name

    def repaid(self, loan: Loan, amount: Decimal) -> None:
        """O pagamento entra no caixa do banco, e o que passa da baixa do saldo é resultado."""
        bank = self._bank_of(loan.loan_id)
        if bank is None:
            return
        self._engine.move_bank_cash(
            bank.account.client_id, amount, CashflowEventType.BANK_LOAN_REPAID
        )
        state = bank.terms.state
        entries: list[BankPlayerLoanDTO] = []
        result = amount
        for entry in state.player_loans:
            if entry.loan_id != loan.loan_id:
                entries.append(entry)
                continue
            value = (
                ZERO
                if entry.written_off
                else loan.balance_on(self._engine.current_date).quantize(STORED)
            )
            result += value - entry.carried
            if not loan.is_settled:
                entries.append(entry.model_copy(update={"carried": value}))
        self._book.record(bank, self._with_result(state, entries, result))
        self._book.notify_change()

    def accrue(self, banks: Sequence[Bank], today: date) -> None:
        """Os juros do dia de cada contrato entram no resultado, e o saldo do que venceu há
        tempo demais, ou cujo devedor foi eliminado, vira perda."""
        if not any(bank.terms.state.player_loans for bank in banks):
            return
        contracts = self._contracts()
        eliminated = self._eliminated()
        for bank in banks:
            state = bank.terms.state
            if not state.player_loans:
                continue
            entries: list[BankPlayerLoanDTO] = []
            result = ZERO
            for entry in state.player_loans:
                found = contracts.get(entry.loan_id)
                value = ZERO
                # O contrato que sumiu sem pagamento (a gestora quebrou) baixa o que valia
                if found is not None:
                    account, loan = found
                    player = self._player_of(account)
                    written_off = (
                        entry.written_off
                        or (player is not None and player.id in eliminated)
                        or any(
                            (today - late.due_date).days > PLAYER_LOAN_WRITE_OFF_DAYS
                            for late in loan.overdue
                        )
                    )
                    if not written_off:
                        value = loan.balance_on(today).quantize(STORED)
                    entries.append(
                        entry.model_copy(
                            update={"carried": value, "written_off": written_off}
                        )
                    )
                result += value - entry.carried
            if result or entries != state.player_loans:
                self._book.record(bank, self._with_result(state, entries, result))

    def sell_all(self, bank: Bank) -> None:
        """Vende os empréstimos do banco ao crédito comum, onde seguem nas mesmas condições: o
        que está em dia pelo preço da carteira de um banco quebrado, e o atrasado pelo que se
        recupera dele. O dinheiro entra no caixa do banco."""
        entries = bank.terms.state.player_loans
        if not entries:
            return
        contracts = self._contracts()
        today = self._engine.current_date
        price = ZERO
        debtors: set[UUID] = set()
        for entry in entries:
            if (found := contracts.get(entry.loan_id)) is None:
                continue
            account, loan = found
            debtors.add(account)
            late = entry.written_off or loan.overdue
            price += loan.balance_on(today) * (
                PLAYER_LOAN_RECOVERY if late else ESTATE_LOAN_PRICE
            )
        self._engine.move_bank_cash(
            bank.account.client_id,
            price.quantize(STORED, ROUND_DOWN),
            CashflowEventType.BANK_LOAN_REPAID,
        )
        self._book.record(
            bank, bank.terms.state.model_copy(update={"player_loans": []})
        )
        for account in debtors:
            self._engine.credit_book.changed(account)

    def _contracts(self) -> dict[UUID, tuple[UUID, Loan]]:
        """Cada empréstimo em aberto da partida, com a conta que o deve."""
        accounts = [
            *(player.client_id for player in self._participants()),
            *self._fund_accounts(),
        ]
        return {
            loan.loan_id: (account, loan)
            for account in accounts
            for loan in self._engine.credit_book.loans(account)
        }

    @staticmethod
    def _with_result(
        state: BankStateDTO, entries: list[BankPlayerLoanDTO], result: Decimal
    ) -> BankStateDTO:
        """Os contratos novos no balanço e o ganho ou a perda deles no mês."""
        month = state.month
        if result <= -CENT:
            month = month.model_copy(update={"losses": month.losses - result})
        else:
            month = month.model_copy(
                update={"interest_income": month.interest_income + result}
            )
        return state.model_copy(update={"player_loans": entries, "month": month})

    # =========================
    # Painel do dono
    # =========================

    def debtors(self, bank: Bank, today: date) -> list[BankDebtorDTO]:
        """Quem deve ao banco, do maior saldo para o menor."""
        entries = {entry.loan_id: entry for entry in bank.terms.state.player_loans}
        if not entries:
            return []
        contracts = self._contracts()
        rows: list[BankDebtorDTO] = []
        for loan_id, entry in entries.items():
            found = contracts.get(loan_id)
            if found is None:
                continue
            account, loan = found
            fund = self._fund_of(account)
            player = self._player_of(account)
            closed = loan.state.is_closed
            rows.append(
                BankDebtorDTO(
                    loan_id=loan_id,
                    name=fund[1] if fund else player.nickname if player else "",
                    balance=loan.balance_on(today).quantize(CENT),
                    annual_rate=loan.annual_rate,
                    next_due=None if closed else loan.state.next_due,
                    installment=None if closed else loan.state.due_amount(),
                    days_late=max(
                        ((today - late.due_date).days for late in loan.overdue),
                        default=0,
                    ),
                    written_off=entry.written_off,
                )
            )
        return sorted(rows, key=lambda row: row.balance, reverse=True)

    def preview(
        self, bank: Bank, discount: Decimal, reserve: Decimal, today: date
    ) -> BankLendingPreviewDTO:
        """O juro de cada nota hoje no crédito comum e num banco com este desconto, e o caixa
        que esta reserva separa."""
        ensure_player_reserve(reserve)
        if discount > MAX_PLAYER_DISCOUNT:
            raise UnprocessableEntityError(
                f"O desconto vai até {format_quantity(MAX_PLAYER_DISCOUNT * 100)} pontos"
            )
        selic = annual_index_rate(IndicatorSeries.SELIC, today)
        best = self._engine.credit_book.best_fixed_income_rate(today)
        gap = self._engine.premium_gap_on(today)
        floor = player_loan_floor(selic, best)
        rates: list[BankLendingRateDTO] = []
        for grade in GRADES:
            note = selic + GRADE_SPREAD[grade] + gap
            common = note if best is None else max(note, best + FIXED_INCOME_MARGIN)
            rates.append(
                BankLendingRateDTO(
                    grade=grade,
                    common_rate=common.quantize(STORED_RATE_STEP),
                    bank_rate=max(note - discount, floor).quantize(STORED_RATE_STEP),
                )
            )
        plan = bank.terms.plan.model_copy(
            update={"lend_to_players": True, "player_reserve": reserve}
        )
        return BankLendingPreviewDTO(
            rates=rates,
            minimum_rate=floor.quantize(STORED_RATE_STEP),
            reserve=player_reserve_status(
                self._book.balance(bank),
                plan,
                self._book.outstanding(bank, BankProduct.DAILY_CDB),
                self._book.maturing(bank),
            ),
        )
