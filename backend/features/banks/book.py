"""Os bancos da partida: o que é deles sobre o `VentureMarket`, que toca o PL do dia, o
formador de mercado, a oferta, a emissão, a recompra e a vela da ação."""

from __future__ import annotations

import re
from collections.abc import Callable, Collection, Generator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import replace
from datetime import date
from decimal import ROUND_DOWN, Decimal
from typing import TYPE_CHECKING, cast
from uuid import UUID, uuid4

from backend.core import repository
from backend.core.dates import add_months
from backend.core.decorators.transactional_method import unit_of_work
from backend.core.dto.bank import (
    BANK_TICKER_PATTERN,
    BankCaptureDTO,
    BankCapturePreviewDTO,
    BankDTO,
    BankGuaranteeQuoteDTO,
    BankIssuanceDTO,
    BankMarketDTO,
    BankMonthDTO,
    BankPauseArea,
    BankPlanDTO,
    BankStateDTO,
    BrokenBankDTO,
)
from backend.core.dto.candle import CandleDTO
from backend.core.dto.fixed_income_asset import FixedIncomeAssetDTO
from backend.core.dto.fund import FundInvestorMoneyDTO
from backend.core.dto.player import PlayerDTO
from backend.core.dto.venture import (
    FundAssemblyBlock,
    FundBuybackDTO,
    FundIssuanceDTO,
    VentureAssemblyDTO,
)
from backend.core.enum import (
    AssetClass,
    BankBreakReason,
    BankCreditLine,
    BankProduct,
    CashflowEventType,
    CreditGrade,
    FundAssemblyAgenda,
    IndicatorSeries,
    OrderAction,
    PlayerKind,
    RateIndexType,
)
from backend.core.exceptions.http_exceptions import (
    ConflictError,
    UnprocessableEntityError,
)
from backend.core.fund_reference import income_share
from backend.core.indicators import annual_index_rate
from backend.core.money import CENT
from backend.core.runtime.realtime import notify
from backend.core.runtime.user_manager import UserManager
from backend.core.utils import (
    format_money,
    format_quantity,
    required,
    subtract_business_days,
)
from backend.core.venture_account import VentureCashEvents
from backend.features.banks import headlines
from backend.features.banks.balance import BankBalance, Cell
from backend.features.banks.banker import BankerState
from backend.features.banks.day import (
    Rates,
    accrue_day,
    close_month,
    credit_wish,
    default_multipliers,
    deposit,
    deposits_of,
    lend,
    payout_amount,
    unreserved_cash,
)
from backend.features.banks.estate import Estates, Settlement
from backend.features.banks.lending import PlayerLending
from backend.features.banks.market import (
    DepositOffer,
    credit_cap,
    deposit_flows,
    deposit_targets,
    share_credit,
)
from backend.features.banks.ranking import tops_ranking
from backend.features.banks.rules import (
    BACKING_LINE,
    BASEL_CRITICAL,
    BASEL_MINIMUM,
    CREDIT_ADJUSTMENT_STEP,
    CRITICAL_MONTHS,
    DEFAULT_CASH_RESERVE,
    DEFAULT_GRADE_SPLIT,
    DEFAULT_LINE_SPLIT,
    DEFAULT_PAYOUT,
    DEFAULT_TARGET_BASEL,
    FGC_LIMIT,
    GRADES,
    LINES,
    MATURITY_WINDOW,
    MAX_CREDIT_ADJUSTMENT,
    MIN_CAPITAL_SHARE,
    MIN_MARKET_SEATS,
    ORIGINATION_MONTHS,
    PAYDAY_MONTHS,
    PRODUCTS,
    ROE_MONTHS,
    SESSIONS_PER_MONTH,
    SHARE_INVESTOR_RISK,
)
from backend.features.banks.shares import (
    annual_roe,
    contribution_price,
    contribution_step,
    leftover_demand,
    share_premium,
    share_price,
)
from backend.features.banks.stress import ended_recessions, withstood
from backend.features.fixed_income.accrual import index_daily_rate_on
from backend.features.fixed_income.entities.fixed_income_position import (
    FixedIncomePosition,
)
from backend.features.fixed_income.factory import DAILY_LIQUIDITY_MATURITY_AFTER_END
from backend.features.notifications.news import Headline
from backend.features.realtime.schemas import BankClaimPaidEventDTO
from backend.features.ventures.assembly import block_message
from backend.features.ventures.founding import FIRST_NAV
from backend.features.ventures.investor_pool import InvestorPool
from backend.features.ventures.market import VentureMarket
from backend.features.ventures.payout import PER_QUOTA_STEP
from backend.features.ventures.room_money import (
    STORED,
    count_contributions,
    grow_for_month,
)
from backend.features.ventures.rules import (
    AgendaRules,
    AssemblyStore,
    LeftoverClaim,
    Noun,
    QuotaGrant,
    VentureHeadlines,
    VentureWords,
)
from backend.features.ventures.venture import Venture

if TYPE_CHECKING:
    from backend.features.economy.growth import MacroMonth
    from backend.features.simulation.simulation_engine import SimulationEngine

WORDS = VentureWords(
    venture=Noun("banco", feminine=False),
    manager=Noun("dono", feminine=False),
    quota="ação",
    quotas="ações",
)

type Bank = Venture[BankDTO, VentureAssemblyDTO]

# O id que guarda, no mercado do público, o caixa dos lugares vazios; nenhum jogador o tem
EMPTY_SEATS = 0


def default_plan() -> BankPlanDTO:
    """O plano de um banco novo: nenhum título à venda até o dono ligar a captação."""
    return BankPlanDTO(
        capture={
            product: BankCaptureDTO(
                enabled=False, rate=rules.rate_midpoint, monthly_volume=Decimal(0)
            )
            for product, rules in PRODUCTS.items()
        },
        grades=dict(DEFAULT_GRADE_SPLIT),
        lines=dict(DEFAULT_LINE_SPLIT),
        target_basel=DEFAULT_TARGET_BASEL,
        cash_reserve=DEFAULT_CASH_RESERVE,
        payout=DEFAULT_PAYOUT,
    )


def _ensure_rate(product: BankProduct, rate: Decimal) -> None:
    """A taxa de um título cabe no teto dele."""
    rules = PRODUCTS[product]
    if rate > rules.rate_cap:
        raise UnprocessableEntityError(
            f"A taxa de {rules.investment_type.value} vai até "
            f"{format_quantity(rules.rate_cap * 100)}% do CDI"
        )


class BankBook:
    """Os bancos dos jogadores. A ação negocia pelo patrimônio por ação, e o ativo e o
    passivo que não passam pela carteira (crédito, depósitos e títulos) entram no balanço da
    conta pelo que o banco tem a receber e a pagar."""

    kind = PlayerKind.BANK
    asset_class = AssetClass.BANK
    words = WORDS
    assembly_dto = VentureAssemblyDTO
    contributes_when_listed = True
    replacement_bans_founding = False
    capital_events: tuple[CashflowEventType, CashflowEventType] = (
        CashflowEventType.BANK_CAPITAL_OUT,
        CashflowEventType.BANK_CAPITAL_IN,
    )
    cash_events = VentureCashEvents(
        offer_proceeds=CashflowEventType.BANK_OFFER_PROCEEDS,
        maker_subscription=CashflowEventType.BANK_MAKER_SUBSCRIPTION,
        subscription=CashflowEventType.BANK_SUBSCRIPTION,
        buyback=CashflowEventType.BANK_BUYBACK,
    )

    def __init__(
        self,
        simulation_id: int,
        engine: SimulationEngine,
        *,
        starting_cash: Decimal,
        end_date: date,
        participants: Callable[[], list[PlayerDTO]],
        invested: Callable[[], Mapping[int, Decimal]],
        macro: Callable[[date], MacroMonth],
        nominal_growth: Callable[[date], Decimal],
        fund_accounts: Callable[[], list[UUID]],
        fund_operators: Callable[[UUID], list[int]],
        fund_of: Callable[[UUID], tuple[int, str] | None],
        eliminated: Callable[[], Collection[int]],
        teams: Callable[[], dict[int, int]] | None = None,
        investor_pool: InvestorPool,
        grows_investor_pool: bool,
        publish: Callable[[date, Headline], None] | None = None,
        changed: Callable[[], None] | None = None,
    ) -> None:
        self._simulation_id = simulation_id
        self._engine = engine
        self._starting_cash = starting_cash
        self._end_date = end_date
        # O aportado de cada pessoa e bot, que dá o tamanho do mercado do público
        self._invested = invested
        self._macro = macro
        # O PIB em 4 trimestres mais o IPCA em 12 meses, em fração ao ano
        self._nominal_growth = nominal_growth
        self._fund_accounts = fund_accounts
        # Quem opera a gestora dona da conta; vazio quando a conta não é de gestora
        self._fund_operators = fund_operators
        self._participants = participants
        # Avisa que um título foi comprado ou pago
        self._changed = changed
        # O dinheiro dos investidores de fora da sala, o mesmo das gestoras da partida; sem
        # gestoras que o façam crescer na virada do mês, são os bancos que fazem
        self._investor_pool = investor_pool
        self._grows_investor_pool = grows_investor_pool
        # O ROE anualizado de cada banco e os meses fechados que entram nele
        self._roes: dict[int, tuple[Decimal | None, int]] = {}
        # O balanço sem o caixa de cada banco, com o estado de que ele saiu
        self._positions: dict[int, tuple[BankStateDTO, BankBalance]] = {}
        # O que o pregão mudou e vai ao banco de dados no fim dele, pelo id
        self._unsaved_issuances: dict[int, BankIssuanceDTO] = {}
        # Os bancos a gravar no fim do fechamento; nulo fora dele, quando a gravação é na hora
        self._unsaved_banks: dict[int, Bank] | None = None
        # As massas dos quebrados que o fechamento mudou, gravadas junto
        self._unsaved_estates: dict[int, BankDTO] = {}
        # Entre a abertura e o fechamento, o fechamento é que grava os bancos
        self._in_session = False
        # O crédito dos bancos a quem joga: o contrato é do crédito, o vínculo é do banco
        self.lending = PlayerLending(
            self,
            engine,
            participants=participants,
            fund_accounts=fund_accounts,
            fund_operators=fund_operators,
            fund_of=fund_of,
            eliminated=eliminated,
            teams=teams,
        )
        engine.credit_book.lender = self.lending
        engine.fixed_broker.register_issuer(self)
        self.market: VentureMarket[Bank] = VentureMarket(
            simulation_id, engine, self, participants, publish
        )
        after = self.market.resume_date()
        repository.bank.drop_months_from(simulation_id, after)
        repository.bank.drop_issuances_from(simulation_id, after)
        repository.bank.drop_claims_from(simulation_id, after)
        self._estates = Estates(
            simulation_id, engine, self.market.closed, self._title_accounts
        )
        engine.use_bank_claims(self._estates.claims_of)
        self.public = repository.bank.market(simulation_id) or BankMarketDTO()
        # Todas as emissões da partida, pelo id do título: o encerrado segue na carteira de quem comprou
        self._issuances = {
            str(issuance.asset.asset_uuid): issuance
            for issuance in repository.bank.issuances(simulation_id)
        }
        for terms in repository.bank.of_simulation(simulation_id):
            if terms.broken_on is not None:
                self.market.retire(terms)
                continue
            self._load(terms)

    # =========================
    # Consultas
    # =========================

    @property
    def client_ids(self) -> list[UUID]:
        return self.market.client_ids

    @property
    def minimum_capital(self) -> Decimal:
        """O capital mínimo para fundar: uma parte do caixa inicial da sala, e pelo menos uma ação."""
        return max(MIN_CAPITAL_SHARE * self._starting_cash, FIRST_NAV)

    def audience_of(self, client_id: UUID) -> tuple[tuple[UUID, ...], int] | None:
        """A conta de um banco é do negócio dele, e não a carteira de alguém: o dono a
        acompanha pelo painel, e o caixa dela não tem destinatário; nulo nas demais contas."""
        bank = self.market.of_client(client_id)
        if bank is not None:
            return (), bank.terms.id
        return next(
            (
                ((), terms.id)
                for terms in self.market.closed.values()
                if terms.client_id == client_id
            ),
            None,
        )

    def of_client(self, client_id: UUID) -> Bank | None:
        return self.market.of_client(client_id)

    def closed(self, ticker: str) -> BankDTO | None:
        """O banco que quebrou e tinha este ticker."""
        return next(
            (
                terms
                for terms in self.market.closed.values()
                if isinstance(terms, BankDTO) and terms.ticker == ticker
            ),
            None,
        )

    def broken_banks(self) -> list[BrokenBankDTO]:
        """Os bancos quebrados à espera do rateio."""
        return self._estates.broken(
            {player.id: player.nickname for player in self._participants()}
        )

    def guarantee(
        self, client_id: UUID, asset: FixedIncomeAssetDTO, amount: Decimal
    ) -> BankGuaranteeQuoteDTO | None:
        """O que o FGC deixa de fora de uma aplicação de `amount` no título de um banco;
        nulo no título que não é de banco."""
        issuance = self._issuances.get(str(asset.asset_uuid))
        if issuance is None:
            return None
        bank = self.market.find_by_id(issuance.bank_id)
        if bank is None:
            return None
        owner = UserManager.get_player_id(client_id) == bank.terms.manager_player_id
        held = sum(
            (
                position.current_value
                for _, position in self._titles(bank.terms.id, [client_id])
            ),
            Decimal(0),
        )
        excess = amount if owner else min(amount, held + amount - FGC_LIMIT)
        return BankGuaranteeQuoteDTO(
            limit=FGC_LIMIT,
            excess=max(Decimal(0), excess).quantize(CENT, ROUND_DOWN),
            owner=owner,
            at_risk=not self.balance(bank).healthy,
        )

    def listed_candles(self, today: date) -> list[CandleDTO]:
        return self.market.listed_candles(today)

    def balance(self, bank: Bank) -> BankBalance:
        """O balanço de agora, com o caixa que as ordens de recompra seguram."""
        client_id = bank.account.client_id
        held = self._engine.broker.reserved_cash_of(client_id)
        return replace(
            self._position(bank),
            cash=self._engine.get_cash(client_id) + held,
            held=held,
        )

    def _position(self, bank: Bank) -> BankBalance:
        """O balanço sem o caixa, montado uma vez a cada estado do banco."""
        state = bank.terms.state
        cached = self._positions.get(bank.terms.id)
        if cached is None or cached[0] is not state:
            cached = (state, BankBalance.of(Decimal(0), state))
            self._positions[bank.terms.id] = cached
        return cached[1]

    @property
    def engine(self) -> SimulationEngine:
        return self._engine

    def founding_blocked_until(self, player_id: int) -> date | None:
        return self.market.founding.blocked_until(player_id, self._engine.current_date)

    def _market_money(self) -> dict[int, Decimal]:
        """O dinheiro que dá o tamanho do mercado do público: o aportado de cada pessoa e bot e
        um caixa inicial por lugar vazio até o mínimo. Quem saiu segue contado, porque a parte
        dele fica, e quem entra ocupa um lugar vazio."""
        invested = self._invested()
        people = (self.public.counted.keys() | invested.keys()) - {EMPTY_SEATS}
        empty = max(0, MIN_MARKET_SEATS - len(people))
        return {**invested, EMPTY_SEATS: empty * self._starting_cash}

    def market_base(self) -> Decimal:
        """A base do mercado do público agora: a contada no último fechamento e o que a sala
        aportou depois dele."""
        new, _ = count_contributions(self.public.counted, self._market_money())
        return self.public.total + new

    def tops_ranking(self, player_id: int) -> bool:
        """Se o banco do jogador é o 1º do ranking de crédito, acima do maior bancão."""
        credits = {}
        for bank in self.market.ventures.values():
            balance = self.balance(bank)
            credits[bank.terms.manager_player_id] = balance.receivables
        return tops_ranking(self.market_base(), credits, player_id)

    def passed_stress_test(self, player_id: int, months: Sequence[MacroMonth]) -> bool:
        """Se o banco do jogador atravessou inteira uma das recessões que já acabaram em
        `months`."""
        recessions = ended_recessions(months)
        if not recessions:
            return False
        for bank in self.market.ventures.values():
            since = bank.terms.manager_since
            if bank.terms.manager_player_id != player_id or since is None:
                continue
            closed = {
                month.month: month for month in repository.bank.months(bank.terms.id)
            }
            if any(withstood(recession, since, closed) for recession in recessions):
                return True
        return False

    def multipliers(self, today: date) -> dict[CreditGrade, Decimal]:
        """Quantas vezes o calote normal de cada nota vale na economia de `today`."""
        macro = self._macro(today)
        return default_multipliers(macro.unemployment, macro.growth)

    def credit_outstanding(self) -> dict[Cell, Decimal]:
        """O crédito que o público deve a todos os bancos, por célula, atrasado incluído: o
        da massa de um quebrado segue devido até a venda."""
        outstanding: dict[Cell, Decimal] = {}
        books = [bank.terms for bank in self.market.ventures.values()]
        for terms in [*books, *self._estates.open()]:
            for cell in terms.state.cells:
                key = (cell.line, cell.grade)
                outstanding[key] = (
                    outstanding.get(key, Decimal(0))
                    + cell.current
                    + sum(cell.overdue, Decimal(0))
                )
        return outstanding

    def open_issuance(self, bank: Bank, product: BankProduct) -> BankIssuanceDTO | None:
        """A emissão do título que está à venda."""
        return next(
            (
                issuance
                for issuance in self._issuances.values()
                if issuance.bank_id == bank.terms.id
                and issuance.product is product
                and issuance.closed_on is None
            ),
            None,
        )

    def _title_accounts(self) -> list[UUID]:
        """As contas que podem ter título de banco: pessoas, bots e gestoras."""
        return [
            *(player.client_id for player in self._participants()),
            *self._fund_accounts(),
        ]

    def _titles(
        self, bank_id: int, accounts: Sequence[UUID]
    ) -> Generator[tuple[BankIssuanceDTO, FixedIncomePosition]]:
        """Os títulos do banco que as contas têm em carteira."""
        for client_id in accounts:
            positions = self._engine.fixed_broker.get_fixed_positions(client_id)
            for asset_uuid, position in positions.items():
                issuance = self._issuances.get(str(asset_uuid))
                if issuance is not None and issuance.bank_id == bank_id:
                    yield issuance, position

    def held(self, bank: Bank) -> dict[BankProduct, Decimal]:
        """O que os títulos do banco em carteira de jogador e de gestora valem hoje."""
        held: dict[BankProduct, Decimal] = {}
        for issuance, position in self._titles(bank.terms.id, self._title_accounts()):
            held[issuance.product] = (
                held.get(issuance.product, Decimal(0)) + position.current_value
            )
        return held

    def maturing(self, bank: Bank) -> Decimal:
        """O que os títulos em carteira que vencem nos próximos dias vão pedir do caixa."""
        until = self._engine.current_date + MATURITY_WINDOW
        return sum(
            (
                position.current_value
                for _, position in self._titles(bank.terms.id, self._title_accounts())
                if position.redemption_date <= until
            ),
            Decimal(0),
        ).quantize(CENT)

    def outstanding(self, bank: Bank, product: BankProduct) -> Decimal:
        """O que o banco deve num título, ao público e a quem o tem em carteira."""
        public = deposits_of(bank.terms.state).get(product)
        owed = public.balance if public else Decimal(0)
        return owed + self.held(bank).get(product, Decimal(0))

    def available(self, bank: Bank, product: BankProduct) -> Decimal:
        """Quanto ainda se pode aplicar no título: o que sobra da emissão e, na LCI e na LCA, só
        até o crédito que as lastreia."""
        issuance = self.open_issuance(bank, product)
        if issuance is None:
            return Decimal(0)
        available = issuance.volume - issuance.sold
        line = BACKING_LINE.get(product)
        if line is not None:
            available = min(
                available,
                self._backing(bank, line) - self.outstanding(bank, product),
            )
        return max(Decimal(0), available).quantize(CENT, ROUND_DOWN)

    def _backing(self, bank: Bank, line: BankCreditLine) -> Decimal:
        """O crédito da linha que lastreia a LCI ou a LCA do banco."""
        return sum(
            (
                cell.current + sum(cell.overdue, Decimal(0))
                for cell in bank.terms.state.cells
                if cell.line is line
            ),
            Decimal(0),
        )

    # =========================
    # Venda dos títulos a jogadores
    # =========================

    def offered_assets(self) -> list[FixedIncomeAssetDTO]:
        """Os títulos de banco à venda, fora do catálogo do mercado: não entram no piso do juro
        do crédito, e nas estratégias automáticas só os bots os compram, pela mesa deles."""
        return [
            issuance.asset
            for bank in self.market.ventures.values()
            for product in PRODUCTS
            if (issuance := self.open_issuance(bank, product)) is not None
        ]

    def issuance_of(self, asset_uuid: str) -> BankIssuanceDTO | None:
        """A emissão de banco do título, à venda ou encerrada."""
        return self._issuances.get(asset_uuid)

    def offer_terms(self, asset: FixedIncomeAssetDTO) -> tuple[int, Decimal] | None:
        """O banco emissor e quanto ainda cabe no título; nulo no que não é de banco."""
        issuance = self._issuances.get(str(asset.asset_uuid))
        if issuance is None:
            return None
        bank = self.market.find_by_id(issuance.bank_id)
        if bank is None or issuance.closed_on is not None:
            return issuance.bank_id, Decimal(0)
        return issuance.bank_id, self.available(bank, issuance.product)

    def issues(self, asset: FixedIncomeAssetDTO) -> bool:
        return str(asset.asset_uuid) in self._issuances

    def on_sale(
        self, client_id: UUID, asset: FixedIncomeAssetDTO, value: Decimal
    ) -> None:
        issuance = self._issuances.get(str(asset.asset_uuid))
        if issuance is None:
            return
        bank = self.market.find_by_id(issuance.bank_id)
        if bank is None or issuance.closed_on is not None:
            raise ConflictError("Essa emissão saiu da venda. Escolha a oferta atual.")
        if bank.terms.manager_player_id in self._fund_operators(client_id):
            raise ConflictError("A gestora não aplica no banco de quem a gere.")
        left = issuance.volume - issuance.sold
        if left <= 0:
            raise UnprocessableEntityError("Essa emissão esgotou.")
        if value > left:
            raise UnprocessableEntityError(
                f"Restam {format_money(left)} nesta emissão."
            )
        available = self.available(bank, issuance.product)
        if value > available:
            raise UnprocessableEntityError(
                f"O banco só tem lastro para mais {format_money(available)} neste título."
            )
        with unit_of_work():
            if not repository.bank.sell_issuance(issuance.id, value):
                raise UnprocessableEntityError("Essa emissão esgotou.")
            self._issuances[str(asset.asset_uuid)] = issuance.model_copy(
                update={"sold": issuance.sold + value}
            )
            self._engine.move_bank_cash(
                bank.account.client_id, value, CashflowEventType.BANK_DEPOSIT_RECEIVED
            )
            self._recognize(bank, value)
        self.notify_change()

    def on_repayment(self, asset: FixedIncomeAssetDTO, gross: Decimal) -> bool:
        issuance = self._issuances.get(str(asset.asset_uuid))
        if issuance is None:
            return True
        bank = self.market.find_by_id(issuance.bank_id)
        if bank is None:
            self._claim_leftover(issuance.bank_id)
            return False
        if not self._pay(bank, gross, CashflowEventType.BANK_DEPOSIT_PAID):
            return False
        self._recognize(bank, -gross)
        self.notify_change()
        return True

    def on_transfer(self, source: UUID, target: UUID) -> None:
        self._estates.move(source, target)

    # =========================
    # Caixa e quebra
    # =========================

    def _alive(self, bank: Bank) -> bool:
        """A quebra acontece no meio do pregão: quem varre os bancos confere antes de mexer."""
        return self.market.ventures.get(bank.ticker) is bank

    def _pay(self, bank: Bank, amount: Decimal, kind: CashflowEventType) -> bool:
        """A porta dos pagamentos que o banco deve: sem caixa para o valor inteiro, ele quebra
        na hora, e nada sai."""
        if amount <= 0:
            return True
        client_id = bank.account.client_id
        free = self._engine.get_cash(client_id)
        if amount > free + self._engine.broker.reserved_cash_of(client_id):
            self._fail(bank, BankBreakReason.NO_CASH)
            return False
        if amount > free:
            # O dinheiro preso na recompra volta para pagar quem aplicou
            self._engine.matching_engine.cancel_all(client_id)
            self.market.buyback.sync(bank)
        self._engine.move_bank_cash(client_id, -amount, kind)
        return True

    def _fail(self, bank: Bank, reason: BankBreakReason) -> None:
        state = bank.terms.state.model_copy(update={"break_reason": reason})
        bank.terms = bank.terms.model_copy(update={"state": state})
        with unit_of_work():
            self.market.bankruptcy.fail(bank, self._engine.current_date)
        self.notify_change()

    def _claim_leftover(self, bank_id: int) -> None:
        """O título que ainda está em carteira de um banco já quebrado sem massa vira valor a
        receber no primeiro pedido de pagamento."""
        terms = cast(BankDTO, self.market.closed[bank_id])
        today = self._engine.current_date
        if terms.state.payday is None:
            state = terms.state.model_copy(
                update={"payday": add_months(today, PAYDAY_MONTHS)}
            )
            terms = terms.model_copy(update={"state": state})
        with unit_of_work():
            self._estates.claim_titles(terms, self._asset_uuids(bank_id))
            self.market.closed[bank_id] = terms
            repository.bank.save([terms])
        self.notify_change()

    def _asset_uuids(self, bank_id: int) -> set[str]:
        return {
            uuid
            for uuid, issuance in self._issuances.items()
            if issuance.bank_id == bank_id
        }

    def _watch_capital(self, bank: Bank, today: date) -> None:
        """Os dois degraus da Basileia no fechamento: a primeira vez abaixo de cada um vai ao
        jornal, e o prazo para voltar ao de baixo corre até o Banco Central liquidar."""
        basel = self.balance(bank).basel
        state = bank.terms.state
        below = basel is not None and basel < BASEL_MINIMUM
        deadline = None
        if basel is not None and basel < BASEL_CRITICAL:
            deadline = state.deadline or add_months(today, CRITICAL_MONTHS)
        name, ticker = bank.terms.name, bank.ticker
        if below and not state.minimum_reported:
            self.market.announce(today, headlines.below_minimum(name, ticker))
        if deadline is not None and not state.critical_reported:
            self.market.announce(
                today, headlines.below_critical(name, ticker, deadline)
            )
        self._set_state(
            bank,
            state.model_copy(
                update={
                    "deadline": deadline,
                    "minimum_reported": state.minimum_reported or below,
                    "critical_reported": state.critical_reported
                    or deadline is not None,
                }
            ),
        )
        self.market.save(bank)
        if deadline is not None and today >= deadline:
            self._fail(bank, BankBreakReason.DEADLINE)

    def _drop_buyback_over_minimum(self, bank: Bank) -> None:
        """A recompra em aberto cabe no capital acima da Basileia mínima; a que deixou de caber
        é cancelada, e o que já foi comprado fica."""
        self.market.buyback.sync(bank)
        balance = self.balance(bank)
        if bank.buyback is not None and balance.spare_equity < balance.held:
            self.market.buyback.cancel(bank)

    def _announce_settlement(self, today: date, settlement: Settlement) -> None:
        """O jornal conta o pagamento, e cada conta que recebeu é avisada do que entrou."""
        terms = settlement.terms
        self.market.announce(
            today, headlines.paid(terms.name, terms.ticker, settlement.fraction)
        )
        for client_id, payment in settlement.payments.items():
            audience, account = self._engine.audience(client_id)
            payload = BankClaimPaidEventDTO(
                bank_name=terms.name,
                fgc=payment.fgc,
                share=payment.share,
                tax=payment.tax,
                account=account,
            ).to_json()
            for recipient in audience:
                notify("bank_claim_paid", payload, to=recipient)

    def record(self, bank: Bank, state: BankStateDTO) -> None:
        """O balanço novo de um banco. Fora do pregão ele é gravado na hora; dentro dele, com
        os demais no fechamento."""
        self._set_state(bank, state)
        if not self._in_session:
            self.market.save(bank)

    def notify_change(self) -> None:
        if self._changed is not None:
            self._changed()

    def _recognize(self, bank: Bank, delta: Decimal) -> None:
        """A dívida com quem tem o título anda com o dinheiro, e os juros entram no fim do
        pregão."""
        state = bank.terms.state
        securities = (state.securities + delta).quantize(STORED)
        self._set_state(bank, state.model_copy(update={"securities": securities}))
        self.market.save(bank)

    def _accrue_securities(self, bank: Bank) -> None:
        """O que os títulos em carteira renderam desde a última conta vira dívida e despesa."""
        state = bank.terms.state
        value = sum(self.held(bank).values(), Decimal(0)).quantize(STORED)
        earned = value - state.securities
        if not earned:
            return
        month = state.month.model_copy(
            update={"securities_interest": state.month.securities_interest + earned}
        )
        self._set_state(
            bank, state.model_copy(update={"securities": value, "month": month})
        )

    # =========================
    # Fundação e aporte
    # =========================

    def found(
        self, *, ticker: str, name: str, founder: PlayerDTO, capital: Decimal
    ) -> Bank:
        """Funda o banco com o capital do dono numa operação só: toda recusa vem antes de o
        primeiro registro nascer."""
        if not re.fullmatch(BANK_TICKER_PATTERN, ticker):
            raise UnprocessableEntityError("O ticker de um banco é quatro letras e o 3")
        if self._runs_a_bank(founder.id):
            raise ConflictError("Você já tem um banco")
        today = self._engine.current_date
        until = self.founding_blocked_until(founder.id)
        if until is not None:
            raise ConflictError(f"Você só pode fundar outro banco em {until:%d/%m/%Y}")
        if capital < self.minimum_capital:
            raise UnprocessableEntityError(
                f"O capital mínimo de um banco é {format_money(self.minimum_capital)}"
            )
        if self._engine.get_cash(founder.client_id) < capital:
            raise UnprocessableEntityError("Caixa insuficiente para integralizar")

        with unit_of_work():
            stock = self.market.founding.claim_stock(ticker, name)
            terms = repository.bank.create(
                simulation_id=self._simulation_id,
                stock=stock,
                client_id=uuid4(),
                founder_player_id=founder.id,
                manager_since=today,
                plan=default_plan(),
                state=BankStateDTO(),
            )
            bank = self._load(terms)
            self.market.founding.contribute(bank, founder.client_id, capital, {})
        return bank

    def _runs_a_bank(self, player_id: int) -> bool:
        return any(
            bank.terms.manager_player_id == player_id
            for bank in self.market.ventures.values()
        )

    def contribute(self, ticker: str, manager: UUID, cash: Decimal) -> Decimal:
        """O aporte em caixa do dono, a qualquer momento; devolve as ações emitidas a ele."""
        return self.market.founding.contribute(
            self.market.get(ticker), manager, cash, {}
        )

    # =========================
    # Ações na bolsa
    # =========================

    def open_offer(self, ticker: str, size: Decimal) -> None:
        """Abre o capital: a oferta de `size` ações novas ao patrimônio por ação de hoje."""
        self.market.offer.open(self.market.get(ticker), size)

    def close_offer(self, ticker: str) -> None:
        self.market.offer.end(self.market.get(ticker))

    def announce_issuance(self, ticker: str, size: Decimal) -> FundIssuanceDTO:
        return self.market.issuance.announce(self.market.get(ticker), size)

    def subscribe_issuance(
        self, ticker: str, player: PlayerDTO, quotas: Decimal
    ) -> None:
        self.market.issuance.subscribe(self.market.get(ticker), player, quotas)

    def open_buyback(
        self, ticker: str, quantity: Decimal, max_price: Decimal
    ) -> FundBuybackDTO:
        return self.market.buyback.open(self.market.get(ticker), quantity, max_price)

    def cancel_buyback(self, ticker: str) -> None:
        self.market.buyback.cancel(self.market.get(ticker))

    def has_listed_bank(self) -> bool:
        return any(bank.listed for bank in self.market.ventures.values())

    def investor_money(self, bank: Bank) -> FundInvestorMoneyDTO:
        """O dinheiro dos investidores que o banco alcança."""
        return self._investor_pool.view(
            SHARE_INVESTOR_RISK,
            bank.account.quotas,
            None if bank.listed else self.market.nav(bank),
        )

    def public_demand(self, bank: Bank, quotas: Decimal, price: Decimal) -> Decimal:
        """Quantas de `quotas` ações da sobra o público de fora compra a `price`, se ninguém da
        sala comprar."""
        return self.leftover_grants([LeftoverClaim(bank, quotas, price)])[0].quotas

    # =========================
    # Plano do dono
    # =========================

    def change_capture(
        self, bank: Bank, capture: Mapping[BankProduct, BankCaptureDTO]
    ) -> None:
        """A captação nova vale a partir do próximo pregão, com emissão nova."""
        if set(capture) != set(PRODUCTS):
            raise UnprocessableEntityError("Informe a captação dos quatro títulos")
        for product, choice in capture.items():
            _ensure_rate(product, choice.rate)
        if dict(capture) != bank.terms.plan.capture:
            self._change_plan(bank, {"capture": dict(capture)}, capture_changed=True)

    def preview_capture(
        self, bank: Bank, product: BankProduct, rate: Decimal
    ) -> BankCapturePreviewDTO:
        """O que a taxa `rate` traria do público a este título em um mês de pregões, com os
        outros bancos como estão hoje e sem o teto do volume do plano."""
        _ensure_rate(product, rate)
        banks = list(self.market.ventures.values())
        index = banks.index(bank)
        offers = [self._deposit_offer(other, product) for other in banks]
        held = offers[index].balance
        offers[index] = DepositOffer(rate=rate, balance=held, room=Decimal("Infinity"))
        total = self.public.total
        target = deposit_targets(total, product, offers)[index]
        for _ in range(SESSIONS_PER_MONTH):
            flow = deposit_flows(total, product, offers)[index]
            offers[index] = replace(offers[index], balance=offers[index].balance + flow)
        return BankCapturePreviewDTO(
            target=target.quantize(CENT, ROUND_DOWN),
            held=held,
            first_month=offers[index].balance - held,
        )

    def banker_state(self, bank: Bank, owner_cash: Decimal) -> BankerState:
        """O que o banqueiro bot vê do banco dele na virada do mês."""
        today = self._engine.current_date
        months = repository.bank.months(bank.terms.id)
        balance = self.balance(bank)
        base = self.market_base()
        outstanding = self.credit_outstanding()
        demand: dict[Cell, Decimal] = {}
        for line in LINES:
            for grade in GRADES:
                cap = credit_cap(base, (line, grade))
                demand[line, grade] = max(
                    Decimal(0),
                    min(
                        cap / ORIGINATION_MONTHS,
                        cap - outstanding.get((line, grade), Decimal(0)),
                    ),
                )
        rates = {
            product: choice.rate for product, choice in bank.terms.plan.capture.items()
        }
        return BankerState(
            basel=balance.basel,
            equity=balance.equity,
            risk_assets=balance.risk_assets,
            spare_cash=unreserved_cash(
                balance,
                bank.terms.plan,
                self.outstanding(bank, BankProduct.DAILY_CDB),
                self.maturing(bank),
            ),
            daily_deposits=self.outstanding(bank, BankProduct.DAILY_CDB),
            backing_room={
                product: self._backing(bank, line) - self.outstanding(bank, product)
                for product, line in BACKING_LINE.items()
            },
            demand=demand,
            public_offer={
                product: self.preview_capture(bank, product, rate).first_month
                for product, rate in rates.items()
            },
            unemployment=self._macro(today).unemployment,
            unemployment_year_ago=self._macro(add_months(today, -12)).unemployment,
            rates=rates,
            limit=bank.terms.state.limit,
            owner_cash=owner_cash,
            minimum_capital=self.minimum_capital,
            share_price=bank.nav,
            closed_months=len(months),
            yearly_profit=sum(
                (month.profit for month in months[-ROE_MONTHS:]), Decimal(0)
            ),
            shares=bank.account.quotas,
            listed=bank.listed,
            months_since_sale=self._months_since_sale(bank, today),
            can_issue=bank.account.offer_remaining is None
            and bank.issuance is None
            and bank.buyback is None
            and FundAssemblyAgenda.REPLACE_MANAGER not in bank.assemblies,
        )

    def _months_since_sale(self, bank: Bank, today: date) -> int:
        """Os meses desde a última venda de ações novas do banco listado; zero fora da bolsa."""
        listed_on = bank.terms.listed_on
        if listed_on is None:
            return 0
        issued = repository.venture.issuances(bank.terms.id)
        last = issued[-1].announced_on if issued else listed_on
        return (today.year - last.year) * 12 + today.month - last.month

    def change_credit(
        self,
        bank: Bank,
        *,
        grades: Mapping[CreditGrade, Decimal],
        lines: Mapping[BankCreditLine, Decimal],
        target_basel: Decimal,
        cash_reserve: Decimal,
        credit_adjustment: Decimal,
    ) -> None:
        if not set(grades) <= set(GRADES):
            raise UnprocessableEntityError("Não há crédito para quem tem a nota D")
        if sum(grades.values()) != 1:
            raise UnprocessableEntityError(
                "A divisão entre as notas precisa somar 100%"
            )
        if sum(lines.values()) != 1:
            raise UnprocessableEntityError(
                "A divisão entre as linhas precisa somar 100%"
            )
        if target_basel < BASEL_MINIMUM:
            raise UnprocessableEntityError(
                f"A Basileia mirada começa em {format_quantity(BASEL_MINIMUM * 100)}%"
            )
        within = abs(credit_adjustment) <= MAX_CREDIT_ADJUSTMENT
        if not within or credit_adjustment % CREDIT_ADJUSTMENT_STEP:
            limit = format_quantity(MAX_CREDIT_ADJUSTMENT * 100)
            step = format_quantity(CREDIT_ADJUSTMENT_STEP * 100)
            raise UnprocessableEntityError(
                f"O juro do banco vai de {limit} pontos abaixo a {limit} pontos acima "
                f"do mercado, de {step} em {step} ponto"
            )
        self._change_plan(
            bank,
            {
                "grades": dict(grades),
                "lines": dict(lines),
                "target_basel": target_basel,
                "cash_reserve": cash_reserve,
                "credit_adjustment": credit_adjustment,
            },
        )

    def change_payout(self, bank: Bank, payout: Decimal) -> None:
        self._change_plan(bank, {"payout": payout})

    def change_pause(self, bank: Bank, area: BankPauseArea, paused: bool) -> None:
        """Pausa ou retoma o crédito ou a captação, sem mexer nas escolhas do plano. O crédito
        muda na hora; a captação, no próximo pregão, com a emissão."""
        if area == "credit":
            self._change_plan(bank, {"credit_paused": paused})
        elif paused != bank.terms.plan.capture_paused:
            self._change_plan(bank, {"capture_paused": paused}, capture_changed=True)

    def _change_plan(
        self,
        bank: Bank,
        changes: Mapping[str, object],
        capture_changed: bool = False,
    ) -> None:
        bank.terms = bank.terms.model_copy(
            update={
                "plan": bank.terms.plan.model_copy(update=dict(changes)),
                "capture_changed": capture_changed or bank.terms.capture_changed,
            }
        )
        self.market.save(bank)

    # =========================
    # Pregão
    # =========================

    def on_open(self, today: date) -> None:
        """A virada do mês fecha o anterior, o FGC e o rateio que venceram saem, e a captação
        nova entra à venda antes de o PL do dia ser calculado."""
        self._in_session = True
        turned = subtract_business_days(today, 1).month != today.month
        if turned:
            if self._grows_investor_pool:
                self._investor_pool.close_month(today)
            total = grow_for_month(self.public.total, self._nominal_growth(today))
            self.public = self.public.model_copy(update={"total": total})
            repository.bank.save(self._estates.close_month())
        settlements = self._estates.settle_due(today)
        repository.bank.save([settlement.terms for settlement in settlements])
        for settlement in settlements:
            self._announce_settlement(today, settlement)
        for bank in list(self.market.ventures.values()):
            if turned and self._alive(bank):
                self._close_month(bank, today)
            if not self._alive(bank):
                continue
            if turned or bank.terms.capture_changed:
                self._issue(bank, today, turned)
            self._apply_daily_rate(bank)
            self.market.open_day(bank, today)

    def on_close(self, today: date) -> list[CandleDTO]:
        """Roda o dia dos bancos, confere os degraus de cada um, fecha o pregão das ações
        listadas e grava tudo; devolve as velas do dia."""
        # A quebra por patrimônio é decidida antes de tudo: o quebrado não conclui votação hoje
        self.market.bankruptcy.close_broken(today)
        candles: list[CandleDTO] = []
        with self._writing_once():
            self._run_day(today)
            for bank in list(self.market.ventures.values()):
                if self._alive(bank):
                    self._watch_capital(bank, today)
                if self._alive(bank):
                    self._drop_buyback_over_minimum(bank)
            leftovers = self.market.issuance.leftover_purchases(today)
            for bank in list(self.market.ventures.values()):
                if bank.nav is not None and bank.listed:
                    self.market.issuance.buy_leftover(
                        bank, leftovers.get(bank.ticker, QuotaGrant(Decimal(0)))
                    )
                    candles.append(self.market.close_day(bank, bank.nav, today))
                    self.market.end_day(bank, today)
                self.market.save(bank)
        repository.bank.save_market(self._simulation_id, self.public)
        self._in_session = False
        self._investor_pool.settle()
        return candles

    @contextmanager
    def _writing_once(self) -> Generator[None]:
        """Junta numa escrita só, no fim, o que o bloco muda nos bancos e o que o pregão
        mudou nas emissões."""
        banks = self._unsaved_banks = {}
        try:
            yield
            # A massa vale mais que o registro do banco que quebrou neste mesmo pregão
            rows = {bank.terms.id: bank.terms for bank in banks.values()}
            rows.update(self._unsaved_estates)
            repository.bank.save(
                list(rows.values()), list(self._unsaved_issuances.values())
            )
            self._unsaved_issuances.clear()
            self._unsaved_estates.clear()
        finally:
            self._unsaved_banks = None

    def _count_contributions(self) -> None:
        new, counted = count_contributions(self.public.counted, self._market_money())
        self.public = BankMarketDTO(total=self.public.total + new, counted=counted)

    def _run_day(self, today: date) -> None:
        """Os juros, o calote e a amortização de cada banco e de cada massa e, depois, a
        captação e o crédito, que os bancos disputam no mesmo mercado."""
        self._count_contributions()
        banks = list(self.market.ventures.values())
        # A massa de quem quebrar no meio deste laço já rendeu hoje como banco
        estates = self._estates.open()
        if not banks and not estates:
            return
        previous = subtract_business_days(today, 1)
        rates = Rates(
            selic=annual_index_rate(IndicatorSeries.SELIC, previous),
            selic_day=index_daily_rate_on(RateIndexType.SELIC, previous) or Decimal(0),
            cdi_day=index_daily_rate_on(RateIndexType.CDI, previous) or Decimal(0),
        )
        multipliers = self.multipliers(today)
        for terms in self._estates.accrue(estates, rates, multipliers):
            self._unsaved_estates[terms.id] = terms
        self.lending.accrue(banks, today)
        for bank in banks:
            if not self._alive(bank):
                continue
            self._accrue_securities(bank)
            state, flows = accrue_day(
                bank.terms.state, self.balance(bank).cash, rates, multipliers
            )
            self._set_state(bank, state)
            client_id = bank.account.client_id
            self._engine.move_bank_cash(
                client_id, flows.interest, CashflowEventType.BANK_INTEREST_INCOME
            )
            self._engine.move_bank_cash(
                client_id, flows.repaid, CashflowEventType.BANK_LOAN_REPAID
            )
            self._pay(bank, flows.operating_cost, CashflowEventType.BANK_OPERATING_COST)
        self._capture([bank for bank in banks if self._alive(bank)])
        self._grant_credit([bank for bank in banks if self._alive(bank)])

    def _deposit_offer(self, bank: Bank, product: BankProduct) -> DepositOffer:
        """Como o banco disputa hoje o dinheiro do público num título."""
        issuance = self.open_issuance(bank, product)
        held = deposits_of(bank.terms.state).get(product)
        return DepositOffer(
            rate=issuance.rate if issuance else bank.terms.plan.capture[product].rate,
            balance=held.balance if held else Decimal(0),
            # O banco abaixo da Basileia mínima não capta do público
            room=self.available(bank, product)
            if self.balance(bank).healthy
            else Decimal(0),
        )

    def _capture(self, banks: list[Bank]) -> None:
        """O que o público aplica e saca em cada título. Da liquidez diária de um banco abaixo
        da Basileia mínima ele ainda saca por medo, até o saldo."""
        for product in PRODUCTS:
            banks = [bank for bank in banks if self._alive(bank)]
            offers = [self._deposit_offer(bank, product) for bank in banks]
            flows = deposit_flows(self.public.total, product, offers)
            for bank, offer, flow in zip(banks, offers, flows, strict=True):
                if not self._alive(bank):
                    continue
                net = flow
                if product is BankProduct.DAILY_CDB:
                    feared = self.balance(bank).run_rate * offer.balance
                    net = max(flow - feared.quantize(CENT, ROUND_DOWN), -offer.balance)
                if not net:
                    continue
                if net > 0:
                    self._engine.move_bank_cash(
                        bank.account.client_id,
                        net,
                        CashflowEventType.BANK_DEPOSIT_RECEIVED,
                    )
                elif not self._pay(bank, -net, CashflowEventType.BANK_DEPOSIT_PAID):
                    continue
                self._set_state(
                    bank, deposit(bank.terms.state, product, offer.rate, net)
                )
                issuance = self.open_issuance(bank, product)
                if net > 0 and issuance is not None:
                    self._change_issuance(
                        issuance.model_copy(update={"sold": issuance.sold + net})
                    )

    def _grant_credit(self, banks: list[Bank]) -> None:
        """O crédito novo de cada banco, até onde a Basileia, o caixa e a procura deixam. O banco
        com o crédito pausado fica fora da disputa."""
        for bank in banks:
            if bank.terms.plan.credit_paused:
                state = bank.terms.state.model_copy(update={"limit": None})
                self._set_state(bank, state)
        banks = [bank for bank in banks if not bank.terms.plan.credit_paused]
        wishes = [
            credit_wish(
                self.balance(bank),
                bank.terms.plan,
                self.outstanding(bank, BankProduct.DAILY_CDB),
                self.maturing(bank),
            )
            for bank in banks
        ]
        grants = share_credit(
            self.public.total,
            self.credit_outstanding(),
            [wish.cells for wish in wishes],
            [bank.terms.plan.credit_adjustment for bank in banks],
        )
        for bank, wish, granted in zip(banks, wishes, grants, strict=True):
            total = sum(granted.values(), Decimal(0))
            adjustment = bank.terms.plan.credit_adjustment
            state = lend(bank.terms.state, granted, adjustment)
            self._set_state(bank, state.model_copy(update={"limit": wish.limit(total)}))
            self._engine.move_bank_cash(
                bank.account.client_id, -total, CashflowEventType.BANK_LOAN_GRANTED
            )

    def _close_month(self, bank: Bank, today: date) -> None:
        """Fecha o mês que acabou: perdas, vencimentos, imposto e a retirada do dono."""
        close = close_month(bank.terms.state)
        # Até o vencimento sair, o público segue com o saldo inteiro a receber
        self._set_state(
            bank,
            close.state.model_copy(update={"deposits": bank.terms.state.deposits}),
        )
        client_id = bank.account.client_id
        self._engine.move_bank_cash(
            client_id, close.recovered, CashflowEventType.BANK_LOAN_REPAID
        )
        if not self._pay(bank, close.matured, CashflowEventType.BANK_DEPOSIT_PAID):
            return
        self._set_state(bank, close.state)
        if not self._pay(bank, close.tax, CashflowEventType.BANK_TAX):
            return
        amount = payout_amount(
            close,
            self.balance(bank),
            bank.terms.plan,
            self.outstanding(bank, BankProduct.DAILY_CDB),
            self.maturing(bank),
        )
        paid = Decimal(0)
        if amount > 0 and bank.account.quotas > 0:
            paid, maker_payment = self.market.pay_per_quota(
                bank,
                (amount / bank.account.quotas).quantize(PER_QUOTA_STEP, ROUND_DOWN),
                self._charge_dividend,
            )
            if maker_payment > 0:
                self._investor_pool.receive(maker_payment)
        after = self.balance(bank)
        self._roes.pop(bank.terms.id, None)
        repository.bank.add_month(
            bank.terms.id,
            BankMonthDTO(
                **close.totals.model_dump(),
                month=subtract_business_days(today, 1).replace(day=1),
                closed_on=today,
                tax=close.tax,
                profit=close.profit - close.tax,
                payout=paid,
                credit=after.receivables,
                deposits=after.total_deposits,
                securities=after.securities,
                equity=after.equity,
                cash=after.cash,
                basel=after.basel,
                overdue=after.total_overdue,
            ),
        )

    def _charge_dividend(self, client_id: UUID, amount: Decimal) -> None:
        self._engine.move_bank_cash(client_id, -amount, CashflowEventType.BANK_DIVIDEND)

    def _issue(self, bank: Bank, today: date, turned: bool) -> None:
        """Encerra a emissão à venda e abre a de cada título ligado, com o volume do mês que
        ainda não saiu; com a captação pausada, nenhuma abre."""
        for issuance in list(self._issuances.values()):
            if issuance.bank_id == bank.terms.id and issuance.closed_on is None:
                self._change_issuance(issuance.model_copy(update={"closed_on": today}))
        for product, choice in bank.terms.plan.capture.items():
            if bank.terms.plan.capture_paused or not choice.enabled:
                continue
            sold = Decimal(0)
            if not turned:
                sold = sum(
                    (
                        issuance.sold
                        for issuance in self._issuances.values()
                        if issuance.bank_id == bank.terms.id
                        and issuance.product is product
                        and (issuance.issued_on.year, issuance.issued_on.month)
                        == (today.year, today.month)
                    ),
                    Decimal(0),
                )
            volume = choice.monthly_volume - sold
            if volume <= 0:
                continue
            issuance = repository.bank.add_issuance(
                self._simulation_id,
                bank_id=bank.terms.id,
                product=product,
                asset=self._security(bank, product, choice.rate, today),
                issued_on=today,
                volume=volume,
            )
            self._issuances[str(issuance.asset.asset_uuid)] = issuance
        bank.terms = bank.terms.model_copy(update={"capture_changed": False})

    def _security(
        self, bank: Bank, product: BankProduct, rate: Decimal, today: date
    ) -> FixedIncomeAssetDTO:
        rules = PRODUCTS[product]
        kind = rules.investment_type
        return FixedIncomeAssetDTO(
            name=f"{kind.value} {bank.terms.name} {format_quantity(rate * 100)}% do CDI",
            issuer=bank.terms.name,
            investment_type=kind,
            rate_index=RateIndexType.CDI,
            maturity_date=self._end_date + DAILY_LIQUIDITY_MATURITY_AFTER_END
            if rules.term_months is None
            else add_months(today, rules.term_months),
            interest_rate=rate,
            daily_liquidity=rules.term_months is None,
        )

    def _change_issuance(self, issuance: BankIssuanceDTO) -> None:
        """A emissão nova vale já na memória e é gravada no fim do pregão."""
        self._issuances[str(issuance.asset.asset_uuid)] = issuance
        self._unsaved_issuances[issuance.id] = issuance

    def _apply_daily_rate(self, bank: Bank) -> None:
        """A liquidez diária paga a todos a taxa de agora."""
        state = bank.terms.state
        rate = bank.terms.plan.capture[BankProduct.DAILY_CDB].rate
        if all(
            held.rate == rate
            for held in state.deposits
            if held.product is BankProduct.DAILY_CDB
        ):
            return
        self._set_state(
            bank,
            state.model_copy(
                update={
                    "deposits": [
                        held.model_copy(update={"rate": rate})
                        if held.product is BankProduct.DAILY_CDB
                        else held
                        for held in state.deposits
                    ]
                }
            ),
        )

    def _set_state(self, bank: Bank, state: BankStateDTO) -> None:
        """Troca o balanço e leva o ativo e o passivo novos à conta do banco."""
        bank.terms = bank.terms.model_copy(update={"state": state})
        self.market.publish_balances(bank)

    # =========================
    # Regra do tipo
    # =========================

    def roe(self, bank: Bank) -> Decimal | None:
        """O retorno anualizado sobre o patrimônio nos meses fechados; nulo sem meses que
        bastem."""
        return self._roe_of(bank)[0]

    def roe_months(self, bank: Bank) -> int:
        """Quantos meses fechados entram no retorno de hoje."""
        return self._roe_of(bank)[1]

    def _roe_of(self, bank: Bank) -> tuple[Decimal | None, int]:
        bank_id = bank.terms.id
        if bank_id not in self._roes:
            months = repository.bank.months(bank_id)
            self._roes[bank_id] = annual_roe(months), min(len(months), ROE_MONTHS)
        return self._roes[bank_id]

    def share_premium(self, bank: Bank, today: date) -> Decimal:
        selic = annual_index_rate(IndicatorSeries.SELIC, today)
        return share_premium(self.roe(bank), selic)

    def reference_price(self, venture: Bank, nav: Decimal, today: date) -> Decimal:
        return share_price(nav, self.share_premium(venture, today))

    def contribution_price(
        self, venture: Bank, nav: Decimal, value: Decimal, today: date
    ) -> Decimal:
        """Com a ação na bolsa, o aporte paga o prêmio do dia, e os acionistas não se diluem."""
        if not venture.listed:
            return nav
        return contribution_price(
            nav, venture.account.quotas, self.share_premium(venture, today), value
        )

    def contribution_step(self, venture: Bank, today: date) -> Decimal:
        """Quanto cada real aportado sobe o preço das ações novas."""
        if not venture.listed:
            return Decimal(0)
        return contribution_step(
            venture.account.quotas, self.share_premium(venture, today)
        )

    def opening_grant(self, venture: Bank, wanted: Decimal, nav: Decimal) -> QuotaGrant:
        """O formador subscreve o que o dinheiro dos investidores paga."""
        return self._investor_pool.draw(SHARE_INVESTOR_RISK, wanted, nav)

    def leftover_grants(
        self, claims: Sequence[LeftoverClaim[Bank]]
    ) -> list[QuotaGrant]:
        """As sobras que fecham no mesmo dia dividem o dinheiro dos investidores."""
        today = self._engine.current_date
        selic = annual_index_rate(IndicatorSeries.SELIC, today)
        income = income_share(float(selic))
        return self._investor_pool.allot(
            [
                (
                    claim.price,
                    {
                        group: quotas * claim.price
                        for group, quotas in leftover_demand(
                            claim.quotas,
                            self.share_premium(claim.venture, today),
                            income,
                        ).items()
                    },
                )
                for claim in claims
            ]
        )

    def grant_paid(self, grant: QuotaGrant) -> None:
        self._investor_pool.spend(grant.paid)

    def on_maker_trade(
        self, venture: Bank, action: OrderAction, value: Decimal
    ) -> None:
        if action == OrderAction.BUY:
            self._investor_pool.maker_bought(SHARE_INVESTOR_RISK, value)
        else:
            self._investor_pool.maker_sold(SHARE_INVESTOR_RISK, value)

    def maker_budget(self, venture: Bank) -> Decimal:
        """O dinheiro livre dos investidores, dividido entre os bancos listados."""
        listed = sum(bank.listed for bank in self.market.ventures.values())
        return self._investor_pool.free(SHARE_INVESTOR_RISK) / max(1, listed)

    def on_listed(self, venture: Bank, nav: Decimal, today: date) -> None:
        pass

    def payable(self, venture: Bank) -> Decimal:
        return self._position(venture).payable

    def receivables(self, venture: Bank) -> Decimal:
        return self._position(venture).receivables

    def issuance_block(self, venture: Bank) -> str | None:
        return None

    def buyback_block(self, venture: Bank) -> str | None:
        return None

    def buyback_room(self, bank: Bank) -> Decimal:
        """Até quanto uma recompra gasta: o capital acima da Basileia mínima e o caixa além do
        guardado para saques, para a virada do mês e para os títulos que vencem em breve."""
        balance = self.balance(bank)
        spare_cash = unreserved_cash(
            balance,
            bank.terms.plan,
            self.outstanding(bank, BankProduct.DAILY_CDB),
            self.maturing(bank),
        )
        room = min(spare_cash, balance.spare_equity - balance.held)
        return max(Decimal(0), room).quantize(CENT, ROUND_DOWN)

    def buyback_cost_block(self, venture: Bank, cost: Decimal) -> str | None:
        room = self.buyback_room(venture)
        if cost <= room:
            return None
        return (
            f"O banco pode gastar até {format_money(room)} numa recompra agora: o resto é o "
            "capital da Basileia mínima e o caixa guardado para saques, imposto e vencimentos"
        )

    def agendas(
        self,
    ) -> Mapping[FundAssemblyAgenda, AgendaRules[Bank, VentureAssemblyDTO]]:
        return {}

    def assembly_store(self) -> AssemblyStore[VentureAssemblyDTO]:
        return repository.bank

    def block_message(self, block: FundAssemblyBlock, next_allowed: date | None) -> str:
        return block_message(WORDS, block, next_allowed)

    def candidate_block(self, player_id: int) -> str | None:
        if not self._runs_a_bank(player_id):
            return None
        return "O indicado já tem um banco, e cada jogador comanda um só"

    def before_control_change(self, venture: Bank, new_manager_id: int) -> None:
        """O plano do banco segue em vigor até o novo dono mudar."""

    def after_assembly_replacement(
        self, venture: Bank, previous_manager_id: int, today: date
    ) -> None:
        pass

    def outside_holders(self) -> Sequence[UUID]:
        """As gestoras compram ação de banco."""
        return self._fund_accounts()

    def before_liquidation(self, venture: Bank) -> None:
        pass

    def settle_debts(self, venture: Bank) -> None:
        """O banco vira massa: o crédito a jogadores é vendido na hora, os títulos em carteira
        passam a valores a receber, e o crédito ao público, o caixa e o que se deve ao público
        esperam o rateio."""
        self.lending.sell_all(venture)
        state = venture.terms.state
        claimed = self._estates.claim_titles(
            venture.terms, self._asset_uuids(venture.terms.id)
        )
        venture.terms = venture.terms.model_copy(
            update={
                "state": BankStateDTO(
                    cells=state.cells,
                    deposits=state.deposits,
                    securities=claimed,
                    break_reason=state.break_reason or BankBreakReason.NEGATIVE_EQUITY,
                    payday=add_months(self._engine.current_date, PAYDAY_MONTHS),
                )
            }
        )

    def close_account(self, venture: Bank) -> None:
        """O caixa fica na massa até o rateio."""

    def broke_headline(self, venture: Bank) -> Headline:
        state = venture.terms.state
        return headlines.broke(
            venture.terms.name,
            venture.ticker,
            required(state.break_reason),
            required(state.payday),
        )

    def after_break(self, venture: Bank, today: date) -> None:
        pass

    def on_leave(self, venture: Bank) -> None:
        pass

    def save(self, venture: Bank) -> None:
        if self._unsaved_banks is None:
            repository.bank.save([venture.terms])
        else:
            self._unsaved_banks[venture.terms.id] = venture

    def headlines(self) -> VentureHeadlines:
        return headlines

    # =========================
    # Apoio
    # =========================

    def _load(self, terms: BankDTO) -> Bank:
        """Põe o banco no motor, com o que é dele lido do banco de dados."""
        days = self.market.rewind(terms, 0)
        assemblies, assembly_votes, assembly_history = self.market.assemblies.load(
            terms.id
        )
        bank: Bank = Venture(
            terms=terms,
            account=self.market.account_of(terms),
            assemblies=assemblies,
            assembly_votes=assembly_votes,
            assembly_history=assembly_history,
        )
        self.market.register(bank, days)
        return bank
